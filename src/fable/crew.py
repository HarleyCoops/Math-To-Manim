"""The crew: for each agent its session, its task message and its gate.

A *job* is what the showrunner needs to run one agent: the
:class:`~fable.runtime.AgentSpec` (charter, folder, tools, what it may
write), the first message, and the gate. The gate is code. It reads the
agent's files and returns ``None`` (accepted) or the reason for the refusal,
in words the agent can act on.

| Agent | Tools | Writes | Gate |
| --- | --- | --- | --- |
| source reader | Read, Write, Edit, WebSearch, WebFetch | 01_claims.json | contract; sources; status line |
| math director | Read, Write, Edit, run_numbers, check_latex | film_numbers.py, 02_math.json | film_numbers.py runs; values equal; LaTeX compiles |
| story editor | Read, Write, Edit | 03_story.json | budget; ids exist; captions |
| art director | Read, Write, Edit, font_probe, render_swatch | 04_look.json | contrast; fonts; symbols; swatch renders |
| act writer | Read, Write, Edit, render_draft, extract_frames, layout_report | acts/act_NN/act_NN.py | contract; numbers; names; draft; duration; frames; layout |
| art review | Read, Write | review.json | contract |
| math referee | Read, Write, run_numbers | review.json | contract |
| honesty referee | Read, Write | review.json | contract |
"""

from __future__ import annotations

import hashlib
import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fable import acts as acts_mod
from fable.acts import Act, FilmPlan
from fable.contracts import (
    ClaimsLedger,
    LookBible,
    MathDossier,
    Review,
    ReviewNote,
    Story,
    load_artifact,
    save_artifact,
    schema_text,
)
from fable.runtime import AgentSpec, Gate, ToolDef
from fable.settings import Settings
from fable.tools import fonts, frames, layout, mathcheck, render

AGENT_DIR = Path(__file__).resolve().parent / "agents"

CLAIMS, MATH, NUMBERS_PY, NUMBERS, STORY, LOOK = (
    "01_claims.json", "02_math.json", "film_numbers.py", "numbers.json", "03_story.json",
    "04_look.json")
REVIEWS_DIR = "reviews"
FILE_TOOLS = ("Read", "Write", "Edit")
WEB_TOOLS = ("WebSearch", "WebFetch")
#: The words a held-back act shows in place of a statement that a referee blocked.
HELD_CAPTION = "This act is held back. A referee found a statement without support."


@dataclass
class Job:
    spec: AgentSpec
    prompt: str
    gate: Gate
    state: Any = None


def charter(name: str) -> str:
    """The house rules, then the agent's own charter."""
    house = (AGENT_DIR / "house.md").read_text(encoding="utf-8")
    own = (AGENT_DIR / f"{name}.md").read_text(encoding="utf-8")
    return house.rstrip() + "\n\n" + own


def read_numbers(run_dir: Path) -> dict[str, str]:
    path = Path(run_dir) / NUMBERS
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}


def _contract(model: type) -> str:
    return "The contract of the file (JSON schema):\n" + schema_text(model)


# --------------------------------------------------------------------- #
# 1 source reader                                                        #
# --------------------------------------------------------------------- #

def source_reader_job(run_dir: Path, settings: Settings) -> Job:
    run_dir = Path(run_dir)
    sources = sorted(p.name for p in (run_dir / "source").glob("*") if p.is_file())
    listing = ("\n".join(f"- source/{name}" for name in sources)
               if sources else "(no files were attached)")

    def gate() -> str | None:
        ledger, problem = load_artifact(run_dir / CLAIMS, ClaimsLedger)
        if problem:
            return problem
        errors = []
        if len(ledger.claims) < 4:
            errors.append("the ledger needs at least 4 claims (definitions, the result, examples)")
        for claim in ledger.claims:
            if not claim.source.strip():
                errors.append(f"claim {claim.id}: 'source' is empty")
        if len(ledger.status_line.split()) < 4:
            errors.append("status_line must be a full sentence about the status of the result")
        if not any(c.status == "ours" for c in ledger.claims):
            errors.append("give two to four examples the film can show (status 'ours')")
        return "\n".join(errors) or None

    builtin = FILE_TOOLS + (WEB_TOOLS if settings.web else ())
    spec = AgentSpec("source-reader", charter("source-reader"), run_dir, builtin=builtin,
                     writable=(CLAIMS,), timeout=settings.agent_timeout,
                     effort=settings.effort)
    prompt = (f"Write {CLAIMS} in this folder.\n\n"
              "prompt.txt holds the user's request, word for word. The attached files:\n"
              f"{listing}\n\n"
              + ("You have web tools.\n\n" if settings.web else
                 "You have no web tools: judge from the files alone.\n\n")
              + _contract(ClaimsLedger))
    return Job(spec, prompt, gate)


# --------------------------------------------------------------------- #
# 2 math director                                                        #
# --------------------------------------------------------------------- #

def math_gate(run_dir: Path) -> str | None:
    """Run film_numbers.py, compare it with the dossier, and store numbers.json."""
    run_dir = Path(run_dir)
    dossier, problem = load_artifact(run_dir / MATH, MathDossier)
    if problem:
        return problem
    if not (run_dir / NUMBERS_PY).is_file():
        return f"{NUMBERS_PY} does not exist. Write it and call run_numbers."
    result = mathcheck.run_numbers(run_dir / NUMBERS_PY)
    if not result.ok:
        return f"{NUMBERS_PY} failed when the pipeline ran it:\n{result.error}"
    errors = mathcheck.check_dossier(dossier, result.numbers)
    ledger, _ = load_artifact(run_dir / CLAIMS, ClaimsLedger)
    if ledger is not None:
        known = set(ledger.by_id())
        for formula in dossier.formulas:
            for claim_id in formula.claim_ids:
                if claim_id not in known:
                    errors.append(f"formula {formula.id}: claim id {claim_id!r} is not in "
                                  f"{CLAIMS}")
    if not dossier.formulas:
        errors.append("the dossier has no formulas")
    if errors:
        return "\n".join(errors[:20])
    (run_dir / NUMBERS).write_text(
        json.dumps(result.numbers, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return None


def math_director_job(run_dir: Path, settings: Settings) -> Job:
    run_dir = Path(run_dir)
    spec = AgentSpec("math-director", charter("math-director"), run_dir,
                     tools=(mathcheck.numbers_tool(run_dir), mathcheck.latex_tool()),
                     writable=(NUMBERS_PY, MATH), timeout=settings.agent_timeout,
                     effort=settings.effort)
    prompt = (f"Write {NUMBERS_PY} and {MATH} in this folder. Read {CLAIMS}, prompt.txt and "
              "the files in source/ first.\n\n" + settings.budget_text() + "\n\n"
              + _contract(MathDossier))
    return Job(spec, prompt, lambda: math_gate(run_dir))


# --------------------------------------------------------------------- #
# 3 story editor                                                         #
# --------------------------------------------------------------------- #

def story_editor_job(run_dir: Path, settings: Settings) -> Job:
    run_dir = Path(run_dir)

    def gate() -> str | None:
        story, problem = load_artifact(run_dir / STORY, Story)
        if problem:
            return problem
        dossier, problem = load_artifact(run_dir / MATH, MathDossier)
        if problem:
            return problem
        ledger, problem = load_artifact(run_dir / CLAIMS, ClaimsLedger)
        if problem:
            return problem
        return acts_mod.story_problem(story, settings, dossier, ledger)

    spec = AgentSpec("story-editor", charter("story-editor"), run_dir, writable=(STORY,),
                     timeout=settings.agent_timeout, effort=settings.effort)
    prompt = (f"Write {STORY} in this folder. Read prompt.txt, {CLAIMS}, {MATH} and "
              f"{NUMBERS} first.\n\n" + settings.budget_text() + "\n\n" + _contract(Story))
    return Job(spec, prompt, gate)


# --------------------------------------------------------------------- #
# 4 art director                                                         #
# --------------------------------------------------------------------- #

def _luminance(colour: str) -> float:
    def channel(value: int) -> float:
        c = value / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio of two #rrggbb colours (1 to 21)."""
    high, low = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def _distance(a: str, b: str) -> float:
    pa, pb = ([int(c[i:i + 2], 16) / 255.0 for i in (1, 3, 5)] for c in (a, b))
    return sum((x - y) ** 2 for x, y in zip(pa, pb)) ** 0.5


def screen_text(story: Story, ledger: ClaimsLedger | None) -> str:
    """Every plain text the film is known to show (for the font check)."""
    parts = [story.title]
    for act in story.acts:
        parts.append(act.title)
        parts += [beat.caption for beat in act.beats if beat.caption]
    if ledger is not None:
        parts += [ledger.status_line, *ledger.names, *ledger.attribution.authors]
    return "\n".join(parts)


def look_problems(look: LookBible, story: Story, dossier: MathDossier | None,
                  ledger: ClaimsLedger | None) -> list[str]:
    """What code can measure about a look bible."""
    errors: list[str] = []
    palette = look.palette
    ratio = contrast(palette.text, palette.background)
    if ratio < 7.0:
        errors.append(f"palette.text on palette.background has contrast {ratio:.1f}; "
                      "it must be at least 7")
    for role, floor in (("accent", 3.0), ("accent2", 3.0), ("good", 3.0), ("warn", 3.0),
                        ("muted", 2.0)):
        ratio = contrast(getattr(palette, role), palette.background)
        if ratio < floor:
            errors.append(f"palette.{role} on the background has contrast {ratio:.1f}; "
                          f"it must be at least {floor:g}")
    if _distance(palette.accent, palette.accent2) < 0.25:
        errors.append("palette.accent and palette.accent2 are too close to tell apart")
    for act in story.acts:
        if not look.set_pieces.get(str(act.n), "").strip():
            errors.append(f"set_pieces has no entry for act \"{act.n}\"")
    if dossier is not None:
        latex = " ".join(f.latex + " " + " ".join(p.latex for p in f.parts)
                         for f in dossier.formulas)
        for symbol in look.symbols:
            if symbol.symbol not in latex:
                errors.append(f"symbols: {symbol.symbol!r} is not in any formula of {MATH}; "
                              "write the symbol exactly as the formulas write it")
    installed = fonts.available_fonts()
    if installed:
        text = screen_text(story, ledger)
        lookup = {name.lower(): name for name in installed}
        for label, family in (("text_font", look.typography.text_font),
                              ("mono_font", look.typography.mono_font)):
            if not family:
                continue
            if family.lower() not in lookup:
                errors.append(f"typography.{label}: {family!r} is not installed; "
                              "call font_probe and choose a family from its answer")
                continue
            if label == "text_font":
                missing = fonts.missing_glyphs(lookup[family.lower()], text)
                if missing:
                    errors.append(f"typography.text_font: {family!r} has no glyph for "
                                  f"{' '.join(missing[:12])}; choose another family")
    return errors


_SWATCH_ACT = '''from fable_kit import *


def act_01(self):
    self.headline({headline!r}, hold=1.0)
    a01_roles = ["text", "accent", "accent2", "good", "warn", "muted"]
    a01_chips = VGroup()
    for i, role in enumerate(a01_roles):
        chip = Square(side_length=1.2, stroke_color=INK, stroke_width=1,
                      fill_color=ROLE[role], fill_opacity=1.0)
        chip.move_to(self.at(-5.0 + 2.0 * i, 1.3))
        a01_chips.add(chip)
    self.play(FadeIn(a01_chips), run_time=0.6)
    a01_names = VGroup()
    for role, chip in zip(a01_roles, a01_chips):
        word = self.words(role, size=22)
        word.next_to(chip, DOWN, buff=0.2)
        a01_names.add(word)
    self.play(FadeIn(a01_names), run_time=0.4)
    self.caption({caption!r})
    self.card({formula})
    a01_solid = Cube(side_length=1.3, fill_color=ACCENT, fill_opacity=0.9,
                     stroke_color=INK, stroke_width=1)
    a01_solid.move_to(self.at(4.6, -1.7, 0.65))
    self.play(FadeIn(a01_solid), run_time=0.5)
    self.cam(phi=58, theta=-62, run_time=2.0)
    self.until(9.6)
'''


def render_swatch(run_dir: Path, look: LookBible, *, caption: str, headline: str,
                  timeout: float) -> tuple[str | None, list[Path]]:
    """Render the look bible's test card. Returns ``(problem, frames)``.

    The result is kept for an unchanged bible, so a resumed run does not
    render it again.
    """
    folder = Path(run_dir) / "swatch"
    folder.mkdir(parents=True, exist_ok=True)
    parts = [s.symbol for s in look.symbols[:4]] or ["a", "b"]
    formula = ", ".join(repr(p) for part in parts for p in (part, r"\quad"))
    source = _SWATCH_ACT.format(headline=headline[:60] or "Look bible",
                                caption=" ".join(caption.split()[:14]) or "A caption line.",
                                formula=formula)
    key = hashlib.sha256((json.dumps(look.model_dump(), sort_keys=True) + source)
                         .encode("utf-8")).hexdigest()[:16]
    stamp = folder / "swatch.json"
    old_frames = sorted((folder / "frames").glob("*.png"))
    try:
        if json.loads(stamp.read_text(encoding="utf-8")).get("key") == key and old_frames:
            return None, old_frames
    except (OSError, json.JSONDecodeError):
        pass
    act = Act(1, "Swatch", 12.0, {})
    plan = FilmPlan("Swatch", [act])
    (folder / "fable_kit.py").write_text(
        acts_mod.kit_source(plan, look, {}, []), encoding="utf-8")
    (folder / "act_01.py").write_text(source, encoding="utf-8")
    (folder / "draft.py").write_text(acts_mod.draft_source(act), encoding="utf-8")
    run = render.render_draft(folder, timeout=timeout)
    if run.exit_code != 0 or run.video is None:
        return ("the swatch did not render with this look bible:\n" + run.tail(1500)), []
    shots = frames.extract_frames(run.video, [3.4, 6.0, 9.4], folder / "frames")
    if not shots:
        return "the swatch rendered but gave no frames", []
    stamp.write_text(json.dumps({"key": key}), encoding="utf-8")
    return None, [path for _, path in shots]


def art_director_job(run_dir: Path, settings: Settings, *, can_render: bool) -> Job:
    run_dir = Path(run_dir)

    def loaded() -> tuple[Story | None, MathDossier | None, ClaimsLedger | None]:
        return (load_artifact(run_dir / STORY, Story)[0],
                load_artifact(run_dir / MATH, MathDossier)[0],
                load_artifact(run_dir / CLAIMS, ClaimsLedger)[0])

    def swatch(look: LookBible, story: Story) -> tuple[str | None, list[Path]]:
        caption = next((b.caption for a in story.acts for b in a.beats if b.caption), "")
        return render_swatch(run_dir, look, caption=caption, headline=story.title,
                             timeout=settings.draft_timeout)

    def gate() -> str | None:
        look, problem = load_artifact(run_dir / LOOK, LookBible)
        if problem:
            return problem
        story, dossier, ledger = loaded()
        if story is None:
            return f"{STORY} is missing or broken; the look bible needs it"
        errors = look_problems(look, story, dossier, ledger)
        if errors:
            return "\n".join(errors[:20])
        if can_render:
            problem, _ = swatch(look, story)
            return problem
        return None

    def swatch_tool(_args: dict[str, Any]) -> str:
        look, problem = load_artifact(run_dir / LOOK, LookBible)
        if problem:
            return problem
        story, dossier, ledger = loaded()
        if story is None:
            return f"{STORY} is missing"
        errors = look_problems(look, story, dossier, ledger)
        if errors:
            return "Not rendered. Correct these first:\n" + "\n".join(errors[:20])
        if not can_render:
            return "The checks pass. This machine has no renderer, so there is no swatch."
        problem, shots = swatch(look, story)
        if problem:
            return problem
        listing = "\n".join(p.relative_to(run_dir).as_posix() for p in shots)
        return ("The swatch rendered. Open each frame with Read and look at it:\n" + listing)

    tools = (fonts.fonts_tool(),
             ToolDef("render_swatch",
                     "Check 04_look.json and render its test card (palette, headline, caption, "
                     "formula with the symbol colours, a solid). Returns the frame paths.",
                     {"type": "object", "properties": {}}, swatch_tool))
    spec = AgentSpec("art-director", charter("art-director"), run_dir, tools=tools,
                     writable=(LOOK,), timeout=settings.agent_timeout, effort=settings.effort)
    prompt = (f"Write {LOOK} in this folder. Read prompt.txt, {STORY}, {MATH} and {CLAIMS} "
              "first.\n\n" + _contract(LookBible))
    return Job(spec, prompt, gate)


# --------------------------------------------------------------------- #
# 5 act writers                                                          #
# --------------------------------------------------------------------- #

def act_brief(plan: FilmPlan, act: Act, *, story: Story, dossier: MathDossier,
              ledger: ClaimsLedger, look: LookBible, numbers: dict[str, str]) -> dict[str, Any]:
    """Everything one act writer needs, and nothing of the other acts' detail."""
    outline = act.outline
    beats = outline.get("beats") or []
    used = {key: {i for beat in beats for i in beat.get(key) or []}
            for key in ("formula_ids", "number_ids", "claim_ids")}
    formulas = [f.model_dump() for f in dossier.formulas if f.id in used["formula_ids"]]
    for formula in formulas:
        used["claim_ids"].update(formula.get("claim_ids") or [])
    wanted = [n.model_dump() for n in dossier.numbers if n.id in used["number_ids"]]
    others = [{"id": n.id, "value": numbers.get(n.id, n.value), "meaning": n.meaning}
              for n in dossier.numbers if n.id not in used["number_ids"]]
    index = act.n - 1

    def neighbour(i: int) -> dict[str, Any] | None:
        if 0 <= i < len(story.acts):
            other = story.acts[i]
            return {"n": other.n, "title": other.title, "purpose": other.purpose,
                    "set_piece": other.set_piece}
        return None

    return {
        "film": {"title": story.title, "logline": story.logline,
                 "status_line": ledger.status_line, "acts": len(plan.acts)},
        "act": outline,
        "clock": {"seconds": act.seconds, "your_function_starts_at": acts_mod.FLY_TIME,
                  "your_last_beat_ends_at": round(act.seconds - acts_mod.CLEAR_TIME, 2)},
        "previous_act": neighbour(index - 1),
        "next_act": neighbour(index + 1),
        "formulas": formulas,
        "numbers": wanted,
        "other_numbers": others,
        "claims": [c.model_dump() for c in ledger.claims if c.id in used["claim_ids"]],
        "names": ledger.names,
        "attribution": ledger.attribution.model_dump(),
        "look": {"mood": look.mood, "palette_roles": look.palette.model_dump(),
                 "symbols": [s.model_dump() for s in look.symbols],
                 "set_piece": look.set_pieces.get(str(act.n), ""),
                 "rules": look.rules, "typography": look.typography.model_dump(),
                 "camera": look.camera.model_dump()},
    }


@dataclass
class ActBench:
    """The tools of one act writer and what they last produced."""

    work: Path
    act: Act
    numbers: dict[str, str]
    names: list[str]
    settings: Settings
    drafts: int = 0
    last_draft: Path | None = None
    environment_error: Exception | None = None
    verdict: Any = None
    events: list[str] = field(default_factory=list)

    @property
    def source(self) -> Path:
        return self.work / f"{self.act.name}.py"

    def render_draft(self, _args: dict[str, Any]) -> str:
        if not self.source.is_file():
            return f"{self.act.name}.py does not exist yet. Write it first."
        errors = acts_mod.check_act_source(self.act, self.source.read_text(encoding="utf-8"),
                                           numbers=self.numbers, names=self.names)
        if errors:
            return "Static check FAILED (not rendered):\n" + "\n".join(errors[:30])
        self.drafts += 1
        try:
            run = render.render_draft(self.work, timeout=self.settings.draft_timeout,
                                      layout_path=self.work / "layout.json")
        except render.RenderEnvironmentError as exc:
            self.environment_error = exc
            return f"The render environment is broken; stop now. {exc}"
        if run.exit_code != 0 or run.video is None:
            self.last_draft = None
            reason = "TIMED OUT (the act is too heavy)" if run.timed_out else "FAILED"
            return f"Draft render {reason} (exit {run.exit_code}).\n{run.tail(6000)}"
        self.last_draft = run.video
        offset = render.SETUP_FRAMES / render.DRAFT_FPS
        duration = render.probe(run.video).duration_s
        target = self.act.seconds + offset
        verdict = ("on budget" if duration <= target + 0.3 else
                   f"TOO LONG by {duration - target:.1f} s: cut waits or shorten beats")
        return (f"Draft {self.drafts} rendered in {run.seconds:.0f} s: {duration:.2f} s of "
                f"video; the budget is {target:.2f} s ({verdict}). Video time = act clock + "
                f"{offset:.2f} s; the first {offset + acts_mod.FLY_TIME:.1f} s are set-up and "
                "the flight in. Call extract_frames and look at the frames, then call "
                "layout_report.")

    def extract_frames(self, args: dict[str, Any]) -> str:
        if not self.last_draft:
            return "There is no draft: call render_draft first."
        times = [float(t) for t in (args.get("times") or [])][:16]
        out = self.work / "draft_frames" / f"d{self.drafts:02d}"
        shots = frames.extract_frames(self.last_draft, times, out)
        listing = "\n".join(f"{t:.2f}s -> {p.relative_to(self.work).as_posix()}"
                            for t, p in shots)
        return listing or "No frames (are the times after the end of the draft?)."

    def layout_report(self, _args: dict[str, Any]) -> str:
        snapshots = layout.load_layout(self.work / "layout.json")
        if not snapshots:
            return "There is no layout record: call render_draft first."
        text = layout.format_layout(layout.analyze_layout(snapshots))
        return text or "No layout problems were measured in the latest draft."

    def tools(self) -> tuple[ToolDef, ...]:
        name = self.act.name
        return (
            ToolDef("render_draft",
                    f"Check {name}.py and render it alone as a {render.DRAFT_WIDTH}x"
                    f"{render.DRAFT_HEIGHT}, {render.DRAFT_FPS:g} fps draft. Returns the "
                    "check errors or the render error, or the duration of the draft.",
                    {"type": "object", "properties": {}}, self.render_draft),
            ToolDef("extract_frames",
                    "PNG frames of the latest draft at the given video times (seconds). "
                    "Returns the file paths; open each with Read and look at it.",
                    {"type": "object",
                     "properties": {"times": {"type": "array", "items": {"type": "number"}}},
                     "required": ["times"]}, self.extract_frames),
            ToolDef("layout_report",
                    "What the layout checker measured in the latest draft: text that overlaps "
                    "other text, leaves the frame or is too small.",
                    {"type": "object", "properties": {}}, self.layout_report),
        )

    def gate(self, *, render_draft: bool) -> str | None:
        """The pipeline's own check of the act (a fresh draft when possible)."""
        verdict = acts_mod.verify_act(
            self.work, self.act, numbers=self.numbers, names=self.names,
            draft_timeout=self.settings.draft_timeout, render=render_draft,
            layout_gate=self.settings.layout_gate)
        self.verdict = verdict
        return None if verdict.ok else (verdict.problem or "the act was refused")


def act_writer_job(run_dir: Path, settings: Settings, plan: FilmPlan, act: Act, *,
                   numbers: dict[str, str], names: list[str], can_render: bool) -> Job:
    work = acts_mod.act_dir(run_dir, act)
    bench = ActBench(work, act, numbers, names, settings)
    spec = AgentSpec(f"act-writer-{act.n:02d}", charter("act-writer"), work,
                     tools=bench.tools() if can_render else (),
                     writable=(f"{act.name}.py",), max_turns=90,
                     timeout=settings.act_timeout, effort=settings.effort)
    prompt = (f"Write {act.name}.py in this folder: act {act.n} of {len(plan.acts)}, "
              f"\"{act.title}\". The act lasts {act.seconds:g} s. Your function starts when "
              f"the act clock shows {acts_mod.FLY_TIME:g} and your last beat ends at "
              f"{act.seconds - acts_mod.CLEAR_TIME:g}.\n\n"
              "Read brief.json and fable_kit.py first. Then write, render, look and correct, "
              "as your charter says."
              + ("" if can_render else
                 "\n\nThis machine has no renderer: write the file with care and stop."))
    return Job(spec, prompt, lambda: bench.gate(render_draft=can_render), state=bench)


def review_message(notes: list[ReviewNote], who: str) -> str:
    """Review notes as a task for the act writer."""
    lines = [f"{who} looked at your act and found these defects. Correct exactly these, "
             "render a draft, look at the frames again, then stop.", ""]
    for index, note in enumerate(notes, 1):
        when = f" (at {note.t:g} s)" if note.t is not None else ""
        lines.append(f"{index}. [{note.severity}]{when} {note.problem}\n   Fix: {note.fix}")
    return "\n".join(lines)


# --------------------------------------------------------------------- #
# 6 reviews                                                              #
# --------------------------------------------------------------------- #

def review_frame_times(act: Act, duration: float, limit: int = 12) -> list[float]:
    """Video times for a review: late in each beat, then the end of the act."""
    offset = render.SETUP_FRAMES / render.DRAFT_FPS
    clock = acts_mod.FLY_TIME
    times = [offset + 1.0]
    for beat in act.outline.get("beats") or []:
        seconds = float(beat.get("seconds") or 0.0)
        times.append(offset + clock + 0.75 * seconds)
        clock += seconds
    last = max(0.5, duration - 0.3)
    times = sorted({round(min(t, last), 2) for t in times if t > 0})
    if len(times) > limit:
        step = len(times) / limit
        times = [times[int(i * step)] for i in range(limit)]
    return times


def act_sheet(run_dir: Path, act: Act) -> tuple[Path | None, list[tuple[float, Path]]]:
    """Frames and a contact sheet of the act's latest draft (for the reviewers)."""
    work = acts_mod.act_dir(run_dir, act)
    video = render.find_final_video(work / "draft_media")
    if video is None:
        return None, []
    folder = Path(run_dir) / REVIEWS_DIR / act.name
    shutil.rmtree(folder / "frames", ignore_errors=True)
    duration = render.probe(video).duration_s
    shots = frames.extract_frames(video, review_frame_times(act, duration), folder / "frames")
    if not shots:
        return None, []
    offset = render.SETUP_FRAMES / render.DRAFT_FPS
    sheet = frames.contact_sheet(
        [(f"act {act.n}  t={max(0.0, t - offset):.1f}s", path) for t, path in shots],
        folder / "sheet.jpg")
    return sheet, shots


def _review_gate(path: Path, role: str, scope: str, act_numbers: set[int]) -> Gate:
    def gate() -> str | None:
        review, problem = load_artifact(path, Review)
        if problem:
            return problem
        errors = []
        if review.role != role:
            errors.append(f"role must be {role!r}")
        if review.scope != scope:
            errors.append(f"scope must be {scope!r}")
        if review.verdict != "pass" and not review.notes:
            errors.append("a 'fix' or 'block' verdict needs at least one note")
        for note in review.notes:
            if note.act not in act_numbers:
                errors.append(f"note about act {note.act}: there is no such act here")
        return "\n".join(errors) or None

    return gate


def art_review_job(run_dir: Path, settings: Settings, act: Act, look: LookBible) -> Job | None:
    """The art director's review of one act, from frames only. ``None``: no frames."""
    sheet, shots = act_sheet(run_dir, act)
    if sheet is None:
        return None
    folder = sheet.parent
    (folder / "review.json").unlink(missing_ok=True)
    (folder / "outline.json").write_text(
        json.dumps(act.outline, indent=2, ensure_ascii=False), encoding="utf-8")
    save_artifact(folder / "look.json", look)
    report = layout.format_layout(layout.analyze_layout(
        layout.load_layout(acts_mod.act_dir(run_dir, act) / "layout.json")))
    if report:
        (folder / "layout.txt").write_text(report, encoding="utf-8")
    else:
        (folder / "layout.txt").unlink(missing_ok=True)
    listing = "\n".join(f"- frames/{path.name}" for _, path in shots)
    spec = AgentSpec(f"art-review-{act.n:02d}", charter("art-review"), folder,
                     builtin=("Read", "Write"), writable=("review.json",), max_turns=40,
                     timeout=settings.agent_timeout, effort=settings.effort)
    prompt = (f"Review {act.name} (act {act.n}, \"{act.title}\") and write review.json in "
              "this folder. The frames:\n" + listing + "\n\n"
              f"Use scope \"{act.name}\" and act number {act.n} in each note.\n\n"
              + _contract(Review))
    return Job(spec, prompt, _review_gate(folder / "review.json", "art", act.name, {act.n}))


def referee_job(run_dir: Path, settings: Settings, role: str, plan: FilmPlan) -> Job:
    """The math or the honesty referee, in a folder that holds only what it may see."""
    run_dir = Path(run_dir)
    folder = run_dir / REVIEWS_DIR / f"film_{role}"
    shutil.rmtree(folder, ignore_errors=True)
    (folder / "acts").mkdir(parents=True)
    (folder / "sheets").mkdir()
    shutil.copyfile(run_dir / CLAIMS, folder / "claims.json")
    if role == "math":
        for name, target in ((MATH, "math.json"), (NUMBERS_PY, NUMBERS_PY),
                             (NUMBERS, NUMBERS)):
            shutil.copyfile(run_dir / name, folder / target)
    else:
        shutil.copyfile(run_dir / STORY, folder / "story.json")
    listing = []
    for act in plan.acts:
        source = acts_mod.act_dir(run_dir, act) / f"{act.name}.py"
        if source.is_file():
            shutil.copyfile(source, folder / "acts" / source.name)
            listing.append(f"- acts/{source.name}")
        sheet = run_dir / REVIEWS_DIR / act.name / "sheet.jpg"
        if not sheet.is_file():
            sheet, _ = act_sheet(run_dir, act)
        if sheet is not None and sheet.is_file():
            shutil.copyfile(sheet, folder / "sheets" / f"{act.name}.jpg")
            listing.append(f"- sheets/{act.name}.jpg")
    tools = (mathcheck.numbers_tool(folder),) if role == "math" else ()
    spec = AgentSpec(f"{role}-referee", charter(f"{role}-referee"), folder, tools=tools,
                     builtin=("Read", "Write"), writable=("review.json",), max_turns=60,
                     timeout=settings.agent_timeout, effort=settings.effort)
    prompt = ("Check the film and write review.json in this folder. The acts:\n"
              + "\n".join(listing) + "\n\n" + _contract(Review))
    return Job(spec, prompt, _review_gate(folder / "review.json", role, "film",
                                          {act.n for act in plan.acts}))
