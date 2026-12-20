"""Acts: the film is written, checked and repaired one act at a time.

The old codegen was one model call that had to return the whole film (a
90 KB file) inside the time limit of one call. It failed on every long spec.
Here the scene spec is cut into acts. Each act is one small Python file with
one function, ``act_NN(self)``, written against the fixed runtime in
``film_kit.py``. An act is written by its own coder (an agent session with
tools, or one text call), draft-rendered alone, checked, and repaired alone.
The assembler then joins kit + acts into one self-contained ``mythos_scene.py``.

Run-directory layout added by this module::

    acts/plan.json                 the film plan (acts, seconds, palette)
    acts/act_03/act_03.py          the act (the only file a coder writes)
    acts/act_03/mythos_kit.py      the kit with this run's plan
    acts/act_03/draft.py           scene that plays this act alone
    acts/act_03/dossier/*.json     the six stage artifacts, for the coder to read
    acts/act_03/state.json         status of the act (resume reads it)
    acts/act_03/session.jsonl      tool calls of the agent session
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable

from mythos import film_render
from mythos.backends import BackendAuthError, BackendLimitError
from mythos.charter import CINEMATIC_CHARTER, extract_python_block
from mythos.render import RenderEnvironmentError
from mythos.scene_checks import _requires_light_art_direction, validate_manim_code_report

AGENT_DIR = Path(__file__).resolve().parent / "agents"
KIT_FILE = Path(__file__).resolve().parent / "film_kit.py"
ACT_CODER_CHARTER = "mythos-act-coder.md"
ACTS_DIR = "acts"
PLAN_FILE = "plan.json"

#: Seconds the kit uses in each act (flight in, clear-out); see film_kit.py.
FLY_TIME = 2.0
CLEAR_TIME = 1.2
MIN_ACT_SECONDS = 8.0
#: A draft may be this much longer than the budget of its act.
OVERRUN_TOLERANCE = 1.0

HOUSE_PALETTE = {
    "background": "#0c0c0b", "text": "#faf9f5", "coral": "#d97757", "blue": "#6a9bcc",
    "olive": "#788c5d", "gold": "#d4a27f", "gray": "#b0aea5",
}
#: Modules an act file may import.
ALLOWED_IMPORTS = frozenset({
    "math", "random", "itertools", "functools", "fractions", "decimal", "collections",
    "numpy", "mythos_kit", "manim",
})
_FORBIDDEN_CALLS = {
    "open": "file IO is not allowed in a scene",
    "exec": "exec is not allowed",
    "eval": "eval is not allowed",
    "__import__": "dynamic imports are not allowed",
}
_HEX = re.compile(r"#[0-9a-fA-F]{6}\b")

Logger = Callable[[str], None]

#: Failures of the backend itself. No act can be written while they last, so
#: they stop the run; they never turn into a fallback act.
_BACKEND_DOWN = (BackendAuthError, BackendLimitError)


class CoderUnavailable(RuntimeError):
    """No coder returned any code for an act: the backend is down, not the act hard.

    A fallback act is for an act whose code kept failing its checks. An act
    for which no model call succeeded is not written at all: the run stops
    and ``run --resume`` writes it later.
    """


# --------------------------------------------------------------------- #
# The plan                                                               #
# --------------------------------------------------------------------- #

@dataclass(frozen=True)
class FilmBudget:
    """Operator limits for one film. The stages are told; the harness checks."""

    seconds: float = 480.0
    acts: int = 12
    beats_per_act: int = 12

    def text(self) -> str:
        return (f"FILM BUDGET (a hard limit): at most {self.seconds:.0f} seconds in total, "
                f"at most {self.acts} acts, at most {self.beats_per_act} beats in one act. "
                f"Each act is 15 to 45 seconds; {FLY_TIME + CLEAR_TIME:.1f} s of each act "
                "are used by the flight to its station and the clear-out.")


@dataclass
class Act:
    n: int
    title: str
    seconds: float
    beats: list[dict[str, Any]] = field(default_factory=list)

    @property
    def name(self) -> str:
        return f"act_{self.n:02d}"

    @property
    def free_seconds(self) -> float:
        return self.seconds - FLY_TIME - CLEAR_TIME


@dataclass
class FilmPlan:
    scene_name: str
    palette: dict[str, str]
    acts: list[Act]

    @property
    def seconds(self) -> float:
        return sum(act.seconds for act in self.acts)

    def kit_plan(self) -> dict[str, Any]:
        return {"scene_name": self.scene_name, "palette": dict(self.palette),
                "acts": [{"n": a.n, "title": a.title, "seconds": a.seconds} for a in self.acts]}

    def to_dict(self) -> dict[str, Any]:
        return {"scene_name": self.scene_name, "palette": dict(self.palette),
                "seconds": round(self.seconds, 2), "acts": [asdict(a) for a in self.acts]}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FilmPlan":
        return cls(data["scene_name"], dict(data["palette"]),
                   [Act(int(a["n"]), a["title"], float(a["seconds"]), list(a.get("beats") or []))
                    for a in data["acts"]])


def _first(mapping: dict, keys: tuple[str, ...], default: Any = None) -> Any:
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return default


def _number(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        match = re.search(r"-?\d+(?:\.\d+)?", str(value))
        return float(match.group()) if match else default


_ACT_KEYS = ("act", "act_number", "n", "number")
_SECONDS_KEYS = ("seconds", "s", "duration", "duration_s", "estimated_seconds")
_BEAT_LIST_KEYS = ("beats", "timeline", "shots")


def beat_seconds(beat: dict) -> float:
    return max(0.0, _number(_first(beat, _SECONDS_KEYS, 0.0)))


def plan_palette(spec_palette: Any) -> dict[str, str]:
    """The seven kit colours: the spec's hex values where it gives them."""
    palette = dict(HOUSE_PALETTE)
    if isinstance(spec_palette, dict):
        for key in palette:
            match = _HEX.search(str(spec_palette.get(key, "")))
            if match:
                palette[key] = match.group().lower()
    return palette


def _scene_name(raw: Any) -> str:
    name = re.sub(r"[^A-Za-z0-9_]", "", str(raw or ""))
    if not name or not name[0].isalpha():
        name = "MythosJourney"
    return name if name not in {"MythosKit", "Draft"} else name + "Film"


def plan_film(spec: dict[str, Any]) -> FilmPlan:
    """Cut a scene spec into acts.

    Reads ``spec["acts"]`` (each with its ``beats``) or, for specs of the
    older shape, a flat ``timeline`` whose beats carry an act number. Beats
    with no act number are cut into groups of ten.
    """
    groups: list[tuple[str, float | None, list[dict]]] = []
    raw_acts = spec.get("acts")
    if isinstance(raw_acts, list) and any(isinstance(a, dict) for a in raw_acts):
        for index, raw in enumerate(a for a in raw_acts if isinstance(a, dict)):
            beats = [b for b in (_first(raw, _BEAT_LIST_KEYS, []) or []) if isinstance(b, dict)]
            seconds = _first(raw, _SECONDS_KEYS)
            title = str(_first(raw, ("title", "name", "headline"), f"Act {index + 1}"))
            groups.append((title, _number(seconds) if seconds is not None else None, beats))
    else:
        timeline = [b for b in (_first(spec, ("timeline", "beats", "shots"), []) or [])
                    if isinstance(b, dict)]
        keyed: dict[Any, list[dict]] = {}
        for index, beat in enumerate(timeline):
            key = _first(beat, _ACT_KEYS)
            keyed.setdefault(key if key is not None else f"chunk{index // 10}", []).append(beat)
        for index, beats in enumerate(keyed.values()):
            groups.append((f"Act {index + 1}", None, beats))
    acts = []
    for index, (title, seconds, beats) in enumerate(groups):
        if seconds is None or seconds <= 0:
            seconds = sum(beat_seconds(b) for b in beats) + FLY_TIME + CLEAR_TIME
        acts.append(Act(index + 1, title.strip()[:120], round(max(seconds, MIN_ACT_SECONDS), 2),
                        beats))
    if not acts:
        acts = [Act(1, "Act 1", 20.0, [])]
    return FilmPlan(_scene_name(spec.get("scene_name")), plan_palette(spec.get("palette")), acts)


def _luminance(hex_colour: str) -> float:
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def spec_problem(spec: dict[str, Any], budget: FilmBudget, prompt: str = "") -> str | None:
    """Why a scene spec cannot be filmed inside the budget (``None``: it can)."""
    plan = plan_film(spec)
    if not any(act.beats for act in plan.acts):
        return "the spec has no beats: give 'acts', each with its 'beats'"
    if len(plan.acts) > budget.acts:
        return (f"the spec has {len(plan.acts)} acts; the budget is {budget.acts}. "
                "Merge or cut acts")
    if plan.seconds > budget.seconds * 1.15:
        return (f"the acts last {plan.seconds:.0f} s in total; the budget is "
                f"{budget.seconds:.0f} s. Cut beats and shorten holds")
    longest = max(plan.acts, key=lambda act: len(act.beats))
    if len(longest.beats) > budget.beats_per_act * 1.5:
        return (f"act {longest.n} has {len(longest.beats)} beats; the limit is "
                f"{budget.beats_per_act}. Cut beats or merge them")
    if _requires_light_art_direction(prompt) and _luminance(plan.palette["background"]) < 0.5:
        return ("the prompt asks for a light (off-white, paper) background; "
                "palette.background must be a light hex colour and palette.text a dark one")
    return None


# --------------------------------------------------------------------- #
# Kit and workspace                                                      #
# --------------------------------------------------------------------- #

_PLAN_BLOCK = re.compile(r"# >>> PLAN\n.*?# <<< PLAN\n", flags=re.DOTALL)


def kit_source(plan: FilmPlan) -> str:
    """The text of ``film_kit.py`` with this run's plan in it."""
    text = KIT_FILE.read_text(encoding="utf-8")
    block = f"# >>> PLAN\nPLAN = {plan.kit_plan()!r}\n# <<< PLAN\n"
    if not _PLAN_BLOCK.search(text):
        raise RuntimeError("film_kit.py has no PLAN block")
    return _PLAN_BLOCK.sub(lambda _m: block, text, count=1)


def draft_source(act: Act) -> str:
    return (f"from mythos_kit import *\nfrom {act.name} import {act.name}\n\n\n"
            f"class Draft(MythosKit, ThreeDScene):\n"
            f"    ACT_FUNCS = {{{act.n}: {act.name}}}\n")


def act_dir(run_dir: Path, act: Act) -> Path:
    return Path(run_dir) / ACTS_DIR / act.name


def prepare_workspace(run_dir: Path, plan: FilmPlan, act: Act, dossier: dict[str, Any]) -> Path:
    """Create (or refresh) the folder in which one act is written and drafted."""
    work = act_dir(run_dir, act)
    (work / "dossier").mkdir(parents=True, exist_ok=True)
    (work / "mythos_kit.py").write_text(kit_source(plan), encoding="utf-8")
    (work / "draft.py").write_text(draft_source(act), encoding="utf-8")
    for name, artifact in dossier.items():
        (work / "dossier" / name).write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    return work


def save_plan(run_dir: Path, plan: FilmPlan) -> None:
    folder = Path(run_dir) / ACTS_DIR
    folder.mkdir(parents=True, exist_ok=True)
    (folder / PLAN_FILE).write_text(json.dumps(plan.to_dict(), indent=2), encoding="utf-8")


def load_plan(run_dir: Path) -> FilmPlan | None:
    path = Path(run_dir) / ACTS_DIR / PLAN_FILE
    if not path.is_file():
        return None
    return FilmPlan.from_dict(json.loads(path.read_text(encoding="utf-8")))


# --------------------------------------------------------------------- #
# Checks                                                                 #
# --------------------------------------------------------------------- #

def _top_level_names(node: ast.stmt) -> list[str]:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [node.name]
    targets: list[ast.expr] = []
    if isinstance(node, ast.Assign):
        targets = list(node.targets)
    elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
        targets = [node.target]
    names = []
    for target in targets:
        names += [n.id for n in ast.walk(target) if isinstance(n, ast.Name)]
    return names


def check_act_source(act: Act, source: str) -> list[str]:
    """Contract errors of an act file (empty list: the file obeys the contract).

    The acts share one module in the final film, so an act may define at top
    level only its function ``act_NN`` and names that start with ``aNN_``.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"syntax error: {exc}"]
    errors: list[str] = []
    prefixes = (f"a{act.n:02d}_", f"A{act.n:02d}_")
    found = False
    for node in tree.body:
        if isinstance(node, ast.Import):
            modules = [alias.name.split(".")[0] for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [(node.module or "").split(".")[0]]
        else:
            modules = []
        for module in modules:
            if module not in ALLOWED_IMPORTS:
                errors.append(f"L{node.lineno}: import of {module!r} is not allowed "
                              f"(allowed: {', '.join(sorted(ALLOWED_IMPORTS - {'manim'}))})")
        if modules:
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            continue  # docstring
        names = _top_level_names(node)
        if not names:
            errors.append(f"L{node.lineno}: only imports, {act.name} and names that start "
                          f"with {prefixes[0]} may be at top level")
        for name in names:
            if name == act.name and isinstance(node, ast.FunctionDef):
                found = True
                args = [a.arg for a in node.args.args]
                if args != ["self"]:
                    errors.append(f"L{node.lineno}: the signature must be def {act.name}(self)")
            elif not name.startswith(prefixes):
                errors.append(f"L{node.lineno}: top-level name {name!r} must start with "
                              f"{prefixes[0]!r} (acts share one module in the final film)")
    if not found:
        errors.append(f"the file must define def {act.name}(self)")
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else None
            if name in _FORBIDDEN_CALLS:
                errors.append(f"L{node.lineno}: {_FORBIDDEN_CALLS[name]}")
            if (isinstance(node.func, ast.Attribute) and node.func.attr == "clear"
                    and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"):
                errors.append(f"L{node.lineno}: do not call self.clear(); the kit clears the act")
    report = validate_manim_code_report(source + "\n\nclass _Check(ThreeDScene):\n    pass\n")
    errors += report.errors
    return errors


def split_imports(source: str) -> tuple[list[str], str]:
    """An act file as (import lines without the kit import, the rest)."""
    tree = ast.parse(source)
    lines = source.splitlines()
    imports: list[str] = []
    drop: set[int] = set()
    for node in tree.body:
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        drop.update(range(node.lineno - 1, (node.end_lineno or node.lineno)))
        module = (node.module if isinstance(node, ast.ImportFrom) else node.names[0].name) or ""
        if module.split(".")[0] in {"mythos_kit", "manim"}:
            continue
        imports.append(" ".join(ast.get_source_segment(source, node).split()))
    body = "\n".join(line for index, line in enumerate(lines) if index not in drop)
    return imports, body.strip("\n") + "\n"


def assemble_scene(plan: FilmPlan, sources: dict[int, str], *, prompt: str = "") -> str:
    """One self-contained scene file: kit, every act, one ThreeDScene class."""
    imports: list[str] = []
    bodies: list[str] = []
    for act in plan.acts:
        act_imports, body = split_imports(sources[act.n])
        for line in act_imports:
            if line not in imports:
                imports.append(line)
        bodies.append(f"# {'-' * 70}\n# Act {act.n}: {act.title} ({act.seconds:g} s)\n"
                      f"# {'-' * 70}\n{body}")
    funcs = ", ".join(f"{act.n}: {act.name}" for act in plan.acts)
    first_line = " ".join(prompt.split())[:100].replace('"""', "'''").replace("\\", "/")
    header = (f'"""{plan.scene_name}: a Mythos film in {len(plan.acts)} acts, '
              f'{plan.seconds:.0f} s.\n\nPrompt: {first_line}\n\n'
              "Written act by act by the Mythos chain (mythos.acts) and joined here.\n"
              "Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.\n"
              '"""\n')
    kit = kit_source(plan)
    kit = re.sub(r'\A""".*?"""\n', "", kit, count=1, flags=re.DOTALL)
    parts = [header, kit.strip("\n"), ""]
    if imports:
        parts += ["\n".join(imports), ""]
    parts += ["", "\n\n\n".join(body.rstrip("\n") for body in bodies), "", "",
              f"class {plan.scene_name}(MythosKit, ThreeDScene):\n"
              f"    ACT_FUNCS = {{{funcs}}}\n"]
    return "\n".join(parts)


def fallback_act_source(act: Act) -> str:
    """A safe act made from the beats' own words, for an act no coder could finish.

    The film stays complete and honest: the headline and the captions of the
    act are shown; the set piece is absent. The manifest records the fallback.
    """
    captions: list[str] = []
    for beat in act.beats:
        text = _first(beat, ("caption", "caption_text", "text", "headline"))
        if isinstance(text, str) and text.strip() and text.strip() not in captions:
            captions.append(" ".join(text.split()))
    captions = captions[:6]
    hold = max(1.5, (act.free_seconds - 4.0) / max(1, len(captions)) - 0.5)
    lines = ["from mythos_kit import *", "", "", f"def {act.name}(self):",
             f"    self.headline({act.title!r}, hold=1.8)",
             f"    a{act.n:02d}_mark = Dot(self.S, radius=0.12, color=CORAL)",
             f"    self.play(FadeIn(a{act.n:02d}_mark, scale=3.0), run_time=0.8)"]
    for text in captions:
        lines += [f"    self.caption({text!r})", f"    self.wait({hold:.2f})"]
    lines += ["    self.caption(None)", ""]
    return "\n".join(lines)


# --------------------------------------------------------------------- #
# Prompts                                                                #
# --------------------------------------------------------------------- #

def load_act_coder_charter() -> str:
    text = (AGENT_DIR / ACT_CODER_CHARTER).read_text(encoding="utf-8")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4:]
    return text.strip()


def coder_system() -> str:
    return CINEMATIC_CHARTER + "\n\n" + load_act_coder_charter()


def _objects_for(act: Act, spec: dict[str, Any]) -> list[Any]:
    """Objects of the spec that this act's beats name (all, if none can be matched)."""
    objects = [o for o in (spec.get("objects") or []) if isinstance(o, dict)]
    text = json.dumps(act.beats)
    named = [o for o in objects if o.get("id") and str(o["id"]) in text]
    general = [o for o in objects
               if str(o.get("kind", "")).lower() in {"constants", "notes", "palette"}]
    return (general + [o for o in named if o not in general]) if named else objects


def act_prompt(plan: FilmPlan, act: Act, dossier: dict[str, Any], prompt: str, *,
               tools: bool) -> str:
    """The task of one act coder. ``tools``: the coder can read files and render."""
    spec = dossier.get("06_scene_spec.json") or {}
    film = "\n".join(
        f"  {'->' if other.n == act.n else '  '} act {other.n}: {other.title} "
        f"({other.seconds:g} s)" for other in plan.acts)
    parts = [
        f"Write act {act.n} of {len(plan.acts)}: \"{act.title}\".",
        f"TIME: the act lasts {act.seconds:g} s. The kit uses {FLY_TIME:g} s for the flight in "
        f"and {CLEAR_TIME:g} s for the clear-out. Your code has {act.free_seconds:.1f} s: "
        f"it must end before self.now() == {act.seconds - CLEAR_TIME:.1f}.",
        f"FILE: write {act.name}.py. It defines def {act.name}(self).",
        "USER PROMPT (verbatim; it can hold source text that the film must show exactly):\n"
        + prompt,
        "THE FILM:\n" + film,
        "YOUR BEATS (from the scene spec; do them in this order; the seconds are the "
        "length of each beat):\n" + json.dumps(act.beats, indent=1),
        "OBJECTS OF THE SPEC FOR YOUR BEATS:\n" + json.dumps(_objects_for(act, spec), indent=1),
        "PALETTE AND COLOUR IDENTITY:\n" + json.dumps(spec.get("palette"), indent=1),
        "CONSTRAINTS AND ACCEPTANCE OF THE SPEC:\n"
        + json.dumps({"constraints": spec.get("constraints"),
                      "acceptance": spec.get("acceptance")}, indent=1),
    ]
    if tools:
        parts.append(
            "FILES IN YOUR FOLDER: mythos_kit.py (the kit: read it), draft.py (plays your "
            "act alone; do not edit), dossier/ (the six stage artifacts). Read "
            "dossier/04_math_dossier.json before you write a formula or a number.\n"
            "WORK LOOP: write the file, call render_draft, call extract_frames with at "
            "least six times spread over the act, look at the frames, correct what is wrong "
            "(error, empty frame, text outside the frame, overlap, text too small to "
            "read, wrong mathematics), and render again. Stop when a draft renders, lasts "
            "the budget, and its frames are clean. The harness does not accept a version "
            "whose frames you have not looked at. Then answer with a three-line report.")
    else:
        parts.append("MATH DOSSIER (the formulas and numbers are law):\n"
                     + json.dumps(dossier.get("04_math_dossier.json"), indent=1))
        parts.append("Respond with exactly one fenced python block: the complete "
                     f"{act.name}.py. Nothing else.")
    return "\n\n".join(parts)


CONTINUE_NOTE = ("{name}.py ALREADY EXISTS: a coder wrote it before you. Read it, keep what "
                 "works, and call render_draft and extract_frames before you change it.")


def act_repair_prompt(act: Act, problem: str, *, code: str | None = None) -> str:
    """Ask for a repair of one act. With ``code`` (text driver) the file is included."""
    head = (f"{act.name}.py was REJECTED by the harness. Correct this problem and keep "
            f"everything that works:\n\n{problem[-6000:]}")
    if code is None:
        return (head + "\n\nEdit the file, call render_draft, look at the frames, and stop "
                "when the draft is clean.")
    return (coder_system_reminder(act) + "\n\n" + head + f"\n\nCURRENT {act.name}.py:\n"
            f"```python\n{code}\n```\n\nRespond with exactly one fenced python block: the "
            f"complete corrected {act.name}.py. Nothing else.")


def coder_system_reminder(act: Act) -> str:
    return (f"You repair one act file of a Mythos film: {act.name}.py, which defines "
            f"def {act.name}(self) against the Mythos film kit.")


# --------------------------------------------------------------------- #
# Verify one act                                                         #
# --------------------------------------------------------------------- #

@dataclass
class Verdict:
    ok: bool
    problem: str | None = None
    duration_s: float | None = None
    frames: list[str] = field(default_factory=list)


def verify_act(work: Path, act: Act, *, draft_timeout: float, render: bool = True) -> Verdict:
    """Gate for one act: contract, static checks, a draft render, time, picture."""
    path = work / f"{act.name}.py"
    if not path.is_file():
        return Verdict(False, f"{act.name}.py does not exist. Write it.")
    source = path.read_text(encoding="utf-8")
    errors = check_act_source(act, source)
    if errors:
        return Verdict(False, "Static check failed:\n" + "\n".join(errors[:30]))
    if not render:
        return Verdict(True)
    run = film_render.render_draft(work, scene_file="draft.py", scene_name="Draft",
                                   timeout=draft_timeout)
    if run.exit_code != 0 or run.video is None:
        reason = "timed out" if run.timed_out else f"failed (exit {run.exit_code})"
        hint = ("\nThe act is too heavy to render: use fewer objects, a lower Surface "
                "resolution, and no always_redraw of heavy objects." if run.timed_out else "")
        return Verdict(False, f"The draft render {reason}.{hint}\n{run.tail(5000)}")
    duration = film_render.probe(run.video).duration_s
    target = act.seconds + film_render.SETUP_FRAMES / film_render.DRAFT_FPS
    if duration > target + OVERRUN_TOLERANCE:
        return Verdict(False, f"The act lasts {duration:.1f} s; its budget is {act.seconds:g} s "
                       "(the kit pads a short act, so only cut: shorten waits and "
                       "run_times, or drop a beat).", duration)
    # Six frames of the act's own part: after the set-up and the flight in
    # (the first act has no flight), before the clear-out.
    first = min(1.0, duration / 4.0)
    last = max(first, duration - CLEAR_TIME - 0.3)
    times = [first + (last - first) * k / 5.0 for k in range(6)]
    frames = film_render.extract_frames(run.video, times, work / "verify_frames")
    if frames and film_render.blank_share(frames) >= 0.99:
        return Verdict(False, "Every sampled frame of the draft is empty (only the "
                       "background). Objects must be at this act's station: build them "
                       "at self.S or with self.at(x, y, z).", duration)
    return Verdict(True, None, duration, [p.name for _, p in frames])


# --------------------------------------------------------------------- #
# Build all acts                                                         #
# --------------------------------------------------------------------- #

@dataclass
class ActRecord:
    act: int
    title: str
    seconds: float
    ok: bool = False
    driver: str = ""
    attempts: int = 0
    fallback: bool = False
    reused: bool = False
    draft_seconds: float | None = None
    build_seconds: float = 0.0
    problem: str | None = None
    sha256: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v not in (None, "", False) or k == "ok"}


def source_key(plan: FilmPlan, source: str) -> str:
    """Content key of one act: its source plus the plan (palette, order, seconds)."""
    digest = hashlib.sha256()
    digest.update(json.dumps(plan.kit_plan(), sort_keys=True).encode("utf-8"))
    digest.update(KIT_FILE.read_bytes())
    digest.update(source.encode("utf-8"))
    return digest.hexdigest()


#: ``text_model(prompt, system) -> str``: one model call with no tools.
TextModel = Callable[[str, str], str]
#: ``agent_runner(builder, act, work, prompt) -> ActRecord`` (see act_agent.py).
AgentRunner = Callable[["ActBuilder", Act, Path, str], "ActRecord"]


class ActBuilder:
    """Writes every act of a plan, ``workers`` acts at a time."""

    def __init__(self, *, run_dir: Path, plan: FilmPlan, dossier: dict[str, Any], prompt: str,
                 text_model: TextModel, agent_runner: AgentRunner | None = None,
                 workers: int = 3, max_repairs: int = 3, draft_timeout: float = 900.0,
                 render_drafts: bool = True, log: Logger = lambda _m: None):
        self.run_dir = Path(run_dir)
        self.plan = plan
        self.dossier = dossier
        self.prompt = prompt
        self.text_model = text_model
        self.agent_runner = agent_runner
        self.workers = max(1, workers)
        self.max_repairs = max_repairs
        self.draft_timeout = draft_timeout
        self.render_drafts = render_drafts
        self.log = log

    # -- state ---------------------------------------------------------- #
    def source_path(self, act: Act) -> Path:
        return act_dir(self.run_dir, act) / f"{act.name}.py"

    def sources(self) -> dict[int, str]:
        return {act.n: self.source_path(act).read_text(encoding="utf-8")
                for act in self.plan.acts}

    def keys(self) -> dict[int, str]:
        return {n: source_key(self.plan, source) for n, source in self.sources().items()}

    def _state_path(self, act: Act) -> Path:
        return act_dir(self.run_dir, act) / "state.json"

    def _finished(self, act: Act) -> ActRecord | None:
        """The record of an act that an earlier (interrupted) run finished."""
        path, source = self._state_path(act), self.source_path(act)
        if not (path.is_file() and source.is_file()):
            return None
        try:
            state = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None
        text = source.read_text(encoding="utf-8")
        if not state.get("ok") or state.get("sha256") != source_key(self.plan, text):
            return None
        if state.get("fallback"):
            return None  # a fallback act is a stand-in: a resumed run tries the act again
        known = {k: v for k, v in state.items() if k in ActRecord.__dataclass_fields__}
        return ActRecord(**{**known, "reused": True})

    def _save(self, act: Act, record: ActRecord) -> ActRecord:
        source = self.source_path(act)
        if source.is_file():
            record.sha256 = source_key(self.plan, source.read_text(encoding="utf-8"))
        self._state_path(act).write_text(json.dumps(asdict(record), indent=2), encoding="utf-8")
        return record

    # -- one act --------------------------------------------------------- #
    def verify(self, act: Act) -> Verdict:
        return verify_act(act_dir(self.run_dir, act), act, draft_timeout=self.draft_timeout,
                          render=self.render_drafts)

    def build_act(self, act: Act) -> ActRecord:
        started = time.time()
        work = prepare_workspace(self.run_dir, self.plan, act, self.dossier)
        done = self._finished(act)
        if done is not None:
            self.log(f"{act.name}: reused")
            return done
        if (work / f"{act.name}.py").is_file() and self._state_path(act).is_file():
            # State with no reusable act: a fallback act or a changed plan. The
            # file on disk is not the work of a coder of this attempt.
            (work / f"{act.name}.py").unlink()
            self._state_path(act).unlink()
        record = ActRecord(act.n, act.title, act.seconds)
        task = act_prompt(self.plan, act, self.dossier, self.prompt, tools=True)
        if (self.source_path(act).is_file() and self.agent_runner is not None
                and not self._looked(act)):
            # An interrupted coder wrote this file and never looked at it.
            task += "\n\n" + CONTINUE_NOTE.format(name=act.name)
        elif self.source_path(act).is_file():
            # A coder wrote the act and the run was interrupted before the
            # harness recorded its verdict. Check that file before any coder
            # writes the act again.
            verdict = self.verify(act)
            if verdict.ok:
                record.ok, record.driver, record.draft_seconds = (
                    True, "recovered", verdict.duration_s)
                record.build_seconds = round(time.time() - started, 1)
                self.log(f"{act.name}: ok (file of an interrupted coder, checked again)")
                return self._save(act, record)
        if self.agent_runner is not None:
            try:
                record = self.agent_runner(self, act, work, task)
            except (RenderEnvironmentError, *_BACKEND_DOWN):
                raise
            except Exception as exc:  # noqa: BLE001 - the text driver is the fallback
                self.log(f"{act.name}: agent session failed ({type(exc).__name__}: "
                         f"{str(exc)[:200]}); using the text driver")
                record = ActRecord(act.n, act.title, act.seconds,
                                   problem=f"agent session: {exc}"[:500])
        if not record.ok:
            record = self._text_driver(act, work, record)
        if not record.ok:
            self.log(f"{act.name}: no coder finished it; using the fallback act")
            (work / f"{act.name}.rejected.py").write_text(
                self.source_path(act).read_text(encoding="utf-8")
                if self.source_path(act).is_file() else "", encoding="utf-8")
            self.source_path(act).write_text(fallback_act_source(act), encoding="utf-8")
            verdict = self.verify(act)
            record.ok, record.fallback = verdict.ok, True
            record.draft_seconds = verdict.duration_s
            if not verdict.ok:
                record.problem = verdict.problem
        record.build_seconds = round(time.time() - started, 1)
        self.log(f"{act.name}: {'ok' if record.ok else 'FAILED'} via {record.driver or '-'} "
                 f"in {record.build_seconds:.0f}s"
                 + (" (fallback act)" if record.fallback else ""))
        return self._save(act, record)

    def _looked(self, act: Act) -> bool:
        from mythos.act_agent import was_looked_at

        return was_looked_at(act_dir(self.run_dir, act), act)

    def snapshot(self) -> dict[Path, bytes]:
        """The source and the state of every act, to put back with :meth:`restore`."""
        paths = [p for act in self.plan.acts for p in (self.source_path(act), self._state_path(act))]
        return {path: path.read_bytes() for path in paths if path.is_file()}

    @staticmethod
    def restore(files: dict[Path, bytes]) -> None:
        for path, data in files.items():
            path.write_bytes(data)

    def correct_act(self, act: Act, faults: str) -> ActRecord:
        """Send the faults seen in the joined film to a coder of this act.

        The act that was in the film stays if the corrected one does not pass.
        """
        started = time.time()
        work = prepare_workspace(self.run_dir, self.plan, act, self.dossier)
        before = {p: p.read_bytes() for p in (self.source_path(act), self._state_path(act))}
        record = ActRecord(act.n, act.title, act.seconds)
        try:
            record = self.agent_runner(
                self, act, work, act_prompt(self.plan, act, self.dossier, self.prompt, tools=True)
                + "\n\n" + CONTINUE_NOTE.format(name=act.name) + "\n\n" + faults)
        except (RenderEnvironmentError, *_BACKEND_DOWN):
            raise
        except Exception as exc:  # noqa: BLE001 - the film keeps the act it has
            record.problem = f"agent session: {exc}"[:500]
        finally:
            if not record.ok:
                self.restore(before)
        record.build_seconds = round(time.time() - started, 1)
        return self._save(act, record) if record.ok else record

    def _text_driver(self, act: Act, work: Path, record: ActRecord) -> ActRecord:
        """One text call for the act, then harness-run draft and act-only repairs."""
        record.driver = "text" if not record.driver else record.driver + "+text"
        path = self.source_path(act)
        system = coder_system()
        problem: str | None = None
        produced = path.is_file()  # some coder returned code for this act
        if produced:  # left by an agent session that did not pass
            verdict = self.verify(act)
            if verdict.ok:
                record.ok, record.draft_seconds, record.problem = True, verdict.duration_s, None
                return record
            problem = verdict.problem
        for _ in range(self.max_repairs + 1):
            if problem is not None and path.is_file():
                request = act_repair_prompt(act, problem, code=path.read_text(encoding="utf-8"))
            else:
                request = act_prompt(self.plan, act, self.dossier, self.prompt, tools=False)
            record.attempts += 1
            try:
                raw = self.text_model(request, system)
            except _BACKEND_DOWN:
                raise
            except RuntimeError as exc:
                problem = record.problem = f"model call failed: {exc}"[:2000]
                continue
            produced = True  # the backend answers; what follows is the coder's work
            (work / f"text_{record.attempts}.raw.txt").write_text(raw, encoding="utf-8")
            try:
                path.write_text(extract_python_block(raw), encoding="utf-8")
            except RuntimeError as exc:
                problem = record.problem = f"the reply held no python block: {exc}"[:1500]
                continue
            verdict = self.verify(act)
            if verdict.ok:
                record.ok, record.draft_seconds, record.problem = True, verdict.duration_s, None
                return record
            problem = record.problem = verdict.problem
        if not produced:
            raise CoderUnavailable(f"{act.name}: no model call returned code. {problem or ''}"[:800])
        return record

    def repair_act(self, act: Act, failure: str) -> ActRecord:
        """Repair one act after its final-quality render failed."""
        work = act_dir(self.run_dir, act)
        path = self.source_path(act)
        record = ActRecord(act.n, act.title, act.seconds, driver="repair")
        problem = "The final-quality render of this act FAILED:\n" + failure[-5000:]
        for _ in range(max(1, self.max_repairs)):
            record.attempts += 1
            try:
                raw = self.text_model(
                    act_repair_prompt(act, problem, code=path.read_text(encoding="utf-8")),
                    coder_system())
                (work / f"repair_{int(time.time())}.raw.txt").write_text(raw, encoding="utf-8")
                path.write_text(extract_python_block(raw), encoding="utf-8")
            except _BACKEND_DOWN:
                raise
            except RuntimeError as exc:
                problem = f"model call failed: {exc}"[:2000]
                continue
            verdict = self.verify(act)
            if verdict.ok:
                record.ok, record.draft_seconds = True, verdict.duration_s
                break
            problem = verdict.problem or problem
        if not record.ok:
            path.write_text(fallback_act_source(act), encoding="utf-8")
            record.ok, record.fallback = self.verify(act).ok, True
        return self._save(act, record)

    # -- all acts -------------------------------------------------------- #
    def build(self) -> list[ActRecord]:
        save_plan(self.run_dir, self.plan)
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            return list(pool.map(self.build_act, self.plan.acts))
