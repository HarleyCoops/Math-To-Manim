"""Acts: the film is written, checked and repaired one act at a time.

The story is cut into acts. Each act is one small Python file with one
function, ``act_NN(self)``, written against the fixed runtime in
``kit/fable_kit.py``. An act is written by its own agent, draft-rendered
alone, checked and repaired alone. :func:`assemble_scene` then joins the kit
and the acts into one self-contained ``fable_scene.py``.

Run-folder layout of this module::

    acts/plan.json              the film plan (scene name, acts, seconds)
    acts/act_03/act_03.py       the act (the only file an act writer writes)
    acts/act_03/fable_kit.py    the kit with this run's plan, look, numbers, names
    acts/act_03/draft.py        scene that plays this act alone
    acts/act_03/brief.json      what the act writer must know
    acts/act_03/layout.json     layout record of the last draft that verify_act made
    acts/act_03/draft_frames/   frames of that draft (verify_*.png)

This module imports nothing from the other pipelines of the repository.
"""

from __future__ import annotations

import ast
import hashlib
import io
import json
import pprint
import re
import subprocess
import tokenize
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from fable.contracts import ClaimsLedger, LookBible, MathDossier, Story
from fable.settings import Settings
from fable.tools import frames as frames_tool
from fable.tools import render as render_tool
from fable.tools.layout import analyze_layout, format_layout, load_layout
from fable.tools.render import RenderEnvironmentError

KIT_FILE = Path(__file__).resolve().parent / "kit" / "fable_kit.py"
ACTS_DIR = "acts"
PLAN_FILE = "plan.json"
KIT_NAME = "fable_kit"
LAYOUT_FILE = "layout.json"
FRAMES_DIR = "draft_frames"

#: Seconds that the kit uses in each act (flight in, clear-out); see the kit.
FLY_TIME = 2.0
CLEAR_TIME = 1.2
MIN_ACT_SECONDS = 8.0
#: A draft may be this much longer than the budget of its act.
OVERRUN_TOLERANCE = 1.0
#: The beats of an act may differ from the act seconds by the kit time plus this.
BEAT_SUM_TOLERANCE = 2.0
CAPTION_WORDS = 14
#: A draft with a larger share of blank frames than this is refused.
BLANK_SHARE_LIMIT = 0.6

#: Modules an act file may import.
ALLOWED_IMPORTS = frozenset({
    "math", "random", "itertools", "functools", "fractions", "decimal", "collections",
    "numpy", "fable_kit", "manim",
})
_FORBIDDEN_CALLS = {
    "open": "file IO is not allowed in a scene",
    "exec": "exec is not allowed",
    "eval": "eval is not allowed",
    "__import__": "dynamic imports are not allowed",
}
#: Callables whose string arguments are LaTeX.
_TEX_CALLS = frozenset({"Tex", "MathTex", "SingleStringMathTex", "Title", "BulletedList",
                        "card", "formula"})
_HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6})(?![0-9A-Za-z_])")
_DIGIT_RUN = re.compile(r"\d{5,}")
#: A separator between groups of three digits: 15\,042  15{,}042  15,042  15 042 (thin space).
_GROUP_SEPARATOR = re.compile(r"(?<=\d)(?:\\,|\{,\}|,|[   ])(?=\d{3}(?!\d))")
_FOLD_TABLE = str.maketrans({
    "ø": "o", "Ø": "O", "ß": "ss", "ł": "l", "Ł": "L",
    "æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE", "đ": "d",
    "Đ": "D", "ð": "d", "Ð": "D", "þ": "th", "Þ": "Th",
    "ı": "i",
})
_GERMAN_TABLE = str.maketrans({
    "ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe",
    "Ü": "Ue", "ß": "ss",
})


# --------------------------------------------------------------------- #
# The plan                                                               #
# --------------------------------------------------------------------- #

@dataclass
class Act:
    """One act of the plan. ``outline`` is the dump of its ``ActOutline``."""

    n: int
    title: str
    seconds: float
    outline: dict[str, Any] = field(default_factory=dict)

    @property
    def name(self) -> str:
        return f"act_{self.n:02d}"

    @property
    def free_seconds(self) -> float:
        """Seconds of the act that belong to the act writer."""
        return self.seconds - FLY_TIME - CLEAR_TIME


@dataclass
class FilmPlan:
    scene_name: str
    acts: list[Act]

    @property
    def seconds(self) -> float:
        return sum(act.seconds for act in self.acts)

    def kit_plan(self) -> dict[str, Any]:
        """The PLAN block of the kit."""
        return {"scene_name": self.scene_name,
                "acts": [{"n": a.n, "title": a.title, "seconds": a.seconds} for a in self.acts]}

    def to_dict(self) -> dict[str, Any]:
        return {"scene_name": self.scene_name, "seconds": round(self.seconds, 2),
                "acts": [asdict(a) for a in self.acts]}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FilmPlan":
        return cls(str(data["scene_name"]),
                   [Act(int(a["n"]), str(a["title"]), float(a["seconds"]),
                        dict(a.get("outline") or {})) for a in data["acts"]])


def plan_film(story: Story) -> FilmPlan:
    """The film plan of a story. An act lasts at least ``MIN_ACT_SECONDS``."""
    acts = [Act(outline.n, " ".join(outline.title.split())[:120],
                round(max(float(outline.seconds), MIN_ACT_SECONDS), 2), outline.model_dump())
            for outline in story.acts]
    return FilmPlan(story.scene_name, acts)


def story_problem(story: Story, settings: Settings, dossier: MathDossier,
                  ledger: ClaimsLedger) -> str | None:
    """Why the story cannot be filmed as it is (``None``: it can).

    Checks: the budget (acts, total seconds with 15 % tolerance, beats in one
    act with 50 % tolerance), each act has beats, the beats of an act and the
    act seconds agree, every formula, number and claim id exists, and a
    caption has at most 14 words. All problems are returned, one on each line.
    """
    problems: list[str] = []
    plan = plan_film(story)
    if len(plan.acts) > settings.acts:
        problems.append(f"the story has {len(plan.acts)} acts; the budget is {settings.acts}. "
                        "Merge or cut acts")
    if plan.seconds > settings.seconds * 1.15:
        problems.append(f"the acts last {plan.seconds:.0f} s in total; the budget is "
                        f"{settings.seconds:.0f} s. Cut beats and shorten holds")
    formulas, numbers = dossier.formula_ids(), dossier.number_ids()
    claims = set(ledger.by_id())
    kit_time = FLY_TIME + CLEAR_TIME
    for act in story.acts:
        where = f"act {act.n}"
        if not act.beats:
            problems.append(f"{where} has no beats")
            continue
        if len(act.beats) > settings.beats_per_act * 1.5:
            problems.append(f"{where} has {len(act.beats)} beats; the limit is "
                            f"{settings.beats_per_act}. Cut beats or merge them")
        beat_sum = sum(beat.seconds for beat in act.beats)
        if abs(act.seconds - beat_sum) > kit_time + BEAT_SUM_TOLERANCE:
            problems.append(
                f"{where}: its beats last {beat_sum:g} s but the act lasts {act.seconds:g} s. "
                f"The beats must add up to the act seconds minus {kit_time:g} s "
                "(the kit's flight in and clear-out)")
        for index, beat in enumerate(act.beats, start=1):
            spot = f"{where} beat {index}"
            for kind, ids, known in (("formula", beat.formula_ids, formulas),
                                     ("number", beat.number_ids, numbers),
                                     ("claim", beat.claim_ids, claims)):
                unknown = [i for i in ids if i not in known]
                if unknown:
                    problems.append(f"{spot}: unknown {kind} id(s) {', '.join(unknown)}")
            words = len(beat.caption.split())
            if words > CAPTION_WORDS:
                problems.append(f"{spot}: the caption has {words} words; "
                                f"the limit is {CAPTION_WORDS}")
    if not problems:
        return None
    more = len(problems) - 20
    return "\n".join(problems[:20] + ([f"... and {more} more"] if more > 0 else []))


# --------------------------------------------------------------------- #
# Kit and workspace                                                      #
# --------------------------------------------------------------------- #

KIT_BLOCKS = ("PLAN", "LOOK", "NUMBERS", "NAMES")


def _block_pattern(name: str) -> re.Pattern[str]:
    return re.compile(rf"# >>> {name}\n.*?# <<< {name}\n", flags=re.DOTALL)


def kit_source(plan: FilmPlan, look: LookBible, numbers: dict[str, str],
               names: list[str]) -> str:
    """The text of the kit with this run's plan, look, numbers and names in it."""
    text = KIT_FILE.read_text(encoding="utf-8")
    values: dict[str, Any] = {
        "PLAN": plan.kit_plan(),
        "LOOK": look.model_dump(),
        "NUMBERS": {str(key): str(value) for key, value in numbers.items()},
        "NAMES": [str(name) for name in names],
    }
    for name in KIT_BLOCKS:
        pattern = _block_pattern(name)
        if not pattern.search(text):
            raise RuntimeError(f"fable_kit.py has no {name} block")
        literal = pprint.pformat(values[name], width=92, sort_dicts=False)
        block = f"# >>> {name}\n{name} = {literal}\n# <<< {name}\n"
        text = pattern.sub(lambda _match, block=block: block, text, count=1)
    return text


def draft_source(act: Act) -> str:
    """The scene file that plays one act alone."""
    return (f"from {KIT_NAME} import *\nfrom {act.name} import {act.name}\n\n\n"
            f"class Draft(FableKit, ThreeDScene):\n"
            f"    ACT_FUNCS = {{{act.n}: {act.name}}}\n")


def act_dir(run_dir: Path, act: Act) -> Path:
    return Path(run_dir) / ACTS_DIR / act.name


def prepare_workspace(run_dir: Path, plan: FilmPlan, act: Act, *, look: LookBible,
                      numbers: dict[str, str], names: list[str],
                      brief: dict[str, Any]) -> Path:
    """Create or refresh the folder in which one act is written and drafted.

    Writes ``fable_kit.py``, ``draft.py`` and ``brief.json``. It never
    deletes or changes ``act_NN.py``.
    """
    work = act_dir(run_dir, act)
    work.mkdir(parents=True, exist_ok=True)
    (work / f"{KIT_NAME}.py").write_text(kit_source(plan, look, numbers, names),
                                         encoding="utf-8")
    (work / "draft.py").write_text(draft_source(act), encoding="utf-8")
    (work / "brief.json").write_text(
        json.dumps(brief, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    return work


def save_plan(run_dir: Path, plan: FilmPlan) -> None:
    folder = Path(run_dir) / ACTS_DIR
    folder.mkdir(parents=True, exist_ok=True)
    (folder / PLAN_FILE).write_text(
        json.dumps(plan.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_plan(run_dir: Path) -> FilmPlan | None:
    """The saved plan, or ``None`` when there is none or it cannot be read."""
    path = Path(run_dir) / ACTS_DIR / PLAN_FILE
    if not path.is_file():
        return None
    try:
        return FilmPlan.from_dict(json.loads(path.read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError):
        return None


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


def _contract_errors(act: Act, tree: ast.Module) -> list[str]:
    """Only imports, ``act_NN`` and ``aNN_`` names at top level; no forbidden calls."""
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
        if isinstance(node, (ast.Import, ast.ImportFrom)):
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
        if not isinstance(node, ast.Call):
            continue
        name = node.func.id if isinstance(node.func, ast.Name) else None
        if name in _FORBIDDEN_CALLS:
            errors.append(f"L{node.lineno}: {_FORBIDDEN_CALLS[name]}")
        if (isinstance(node.func, ast.Attribute) and node.func.attr == "clear"
                and isinstance(node.func.value, ast.Name) and node.func.value.id == "self"):
            errors.append(f"L{node.lineno}: do not call self.clear(); the kit clears the act")
    return errors


def _call_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _has_plain_backslash(segment: str) -> bool:
    """True when a string literal in ``segment`` holds a backslash and is not raw."""
    f_start = getattr(tokenize, "FSTRING_START", None)
    f_middle = getattr(tokenize, "FSTRING_MIDDLE", None)
    raw_f = True
    try:
        for token in tokenize.generate_tokens(io.StringIO("(" + segment + "\n)").readline):
            if token.type == tokenize.STRING:
                prefix = re.match(r"[A-Za-z]*", token.string).group().lower()  # type: ignore[union-attr]
                if "\\" in token.string and "r" not in prefix:
                    return True
            elif f_start is not None and token.type == f_start:
                raw_f = "r" in token.string.lower()
            elif f_middle is not None and token.type == f_middle:
                if "\\" in token.string and not raw_f:
                    return True
    except (tokenize.TokenError, SyntaxError, IndentationError):
        prefix = re.match(r"\s*([A-Za-z]*)", segment).group(1).lower()  # type: ignore[union-attr]
        return "\\" in segment and "r" not in prefix
    return False


def _literals_in(node: ast.AST) -> list[ast.AST]:
    """The string literals and f-strings under ``node``. An f-string is one literal."""
    if isinstance(node, ast.JoinedStr):
        return [node]
    if isinstance(node, ast.Constant):
        return [node] if isinstance(node.value, str) else []
    found: list[ast.AST] = []
    for child in ast.iter_child_nodes(node):
        found += _literals_in(child)
    return found


def _is_self_attr(node: ast.AST, first: str, second: str) -> bool:
    """True for the expression ``self.<first>.<second>``."""
    return (isinstance(node, ast.Attribute) and node.attr == second
            and isinstance(node.value, ast.Attribute) and node.value.attr == first
            and isinstance(node.value.value, ast.Name) and node.value.value.id == "self")


def _rooted_at(node: ast.AST, name: str) -> bool:
    while isinstance(node, (ast.Attribute, ast.Subscript)):
        node = node.value
    return isinstance(node, ast.Name) and node.id == name


def _string_literals(tree: ast.AST) -> list[tuple[int, str]]:
    """``(line, value)`` of every string literal that is not a bare statement (docstring)."""
    bare = {id(node.value) for node in ast.walk(tree)
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)}
    return [(node.lineno, node.value) for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
            and id(node) not in bare]


def _static_errors(source: str, tree: ast.Module) -> list[str]:
    """Manim and look rules that cost a render when an act breaks them."""
    errors: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = _call_name(node.func)
            if name in _TEX_CALLS:
                for arg in node.args:
                    for part in _literals_in(arg):
                        segment = ast.get_source_segment(source, part) or ""
                        if "\\" in segment and _has_plain_backslash(segment):
                            errors.append(
                                f"L{part.lineno}: a LaTeX string of {name} holds a backslash "
                                'and is not a raw string: write r"..."')
                            break
            if name == "set_camera_orientation":
                errors.append(f"L{node.lineno}: do not call set_camera_orientation in an act; "
                              "the kit owns the camera: use self.cam(...)")
            if (name == "update" and isinstance(node.func, ast.Attribute)
                    and _rooted_at(node.func.value, "config")):
                errors.append(f"L{node.lineno}: an act must not change config")
        elif isinstance(node, ast.Name) and node.id == "ShowCreation":
            errors.append(f"L{node.lineno}: ShowCreation is not in Manim Community; use Create")
        elif _is_self_attr(node, "camera", "frame"):
            errors.append(f"L{node.lineno}: self.camera.frame does not exist in a ThreeDScene; "
                          "move the camera with self.cam(...)")
        elif _is_self_attr(node, "camera", "animate"):
            errors.append(f"L{node.lineno}: never animate self.camera in a ThreeDScene; "
                          "move the camera with self.cam(...)")
        elif isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, (ast.Attribute, ast.Subscript)) and _rooted_at(
                        target, "config"):
                    errors.append(f"L{node.lineno}: an act must not change config")
    for line, value in _string_literals(tree):
        match = _HEX.search(value)
        if match:
            errors.append(f"L{line}: hex colour {match.group()} in an act: the look bible owns "
                          "the colours; use BG, INK, ACCENT, ACCENT2, GOOD, WARN, MUTED")
    return errors


def _number_errors(tree: ast.AST, numbers: dict[str, str]) -> list[str]:
    """A typed number of 5 or more digits must be a value of numbers.json."""
    values = [_GROUP_SEPARATOR.sub("", str(value)) for value in numbers.values()]
    errors: list[str] = []
    seen: set[str] = set()
    for line, text in _string_literals(tree):
        for run in _DIGIT_RUN.findall(_GROUP_SEPARATOR.sub("", text)):
            if run in seen or any(run in value for value in values):
                continue
            seen.add(run)
            errors.append(f"L{line}: number {run} is not in numbers.json: compute it in "
                          "film_numbers.py and use N('id')")
    return errors


def ascii_fold(text: str) -> str:
    """``text`` with its marks dropped: "Alpöge" -> "Alpoge"."""
    decomposed = unicodedata.normalize("NFKD", text.translate(_FOLD_TABLE))
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def _name_errors(tree: ast.AST, names: list[str]) -> list[str]:
    """A name with a mark must not appear without the mark ("Alpoge" for "Alpöge")."""
    watch: list[tuple[str, str]] = []  # (wrong spelling, true spelling)
    for name in names:
        for word in unicodedata.normalize("NFC", str(name)).split():
            true = word.strip(".,;:()[]\"'")
            for wrong in {ascii_fold(true), ascii_fold(true.translate(_GERMAN_TABLE))}:
                if wrong and wrong != true:
                    watch.append((wrong, true))
    errors: list[str] = []
    seen: set[tuple[str, int]] = set()
    for line, value in _string_literals(tree):
        text = unicodedata.normalize("NFC", value)
        for wrong, true in watch:
            for bad, good in ((wrong, true), (wrong.upper(), true.upper())):
                rest = text.replace(good, " ")
                if re.search(rf"(?<!\w){re.escape(bad)}(?!\w)", rest) and (true, line) not in seen:
                    seen.add((true, line))
                    errors.append(f"L{line}: the name {true!r} is written {bad!r}: "
                                  f"spell it exactly {true!r}")
    return errors


def check_act_source(act: Act, source: str, *, numbers: dict[str, str] | None = None,
                     names: list[str] | None = None) -> list[str]:
    """Errors of an act file (an empty list: the file is accepted).

    Contract: the acts share one module in the final film, so an act may
    define at top level only its function ``act_NN(self)`` and names that
    start with ``aNN_``; only the allowed imports; no file IO, ``exec``,
    ``eval``, ``__import__`` or ``self.clear()``.

    Static rules: LaTeX strings with a backslash are raw strings; no
    ``self.camera.frame``, ``self.camera.animate``, ``ShowCreation`` or
    ``set_camera_orientation``; no change of ``config``; no hex colour.

    Honesty rules: with ``numbers``, a typed number of 5 or more digits must
    be (part of) a value of numbers.json; with ``names``, a name with a mark
    must not be written without it.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"syntax error: {exc}"]
    errors = _contract_errors(act, tree) + _static_errors(source, tree)
    if numbers is not None:
        errors += _number_errors(tree, numbers)
    if names:
        errors += _name_errors(tree, names)
    return errors


# --------------------------------------------------------------------- #
# Assembly                                                               #
# --------------------------------------------------------------------- #

def split_imports(source: str) -> tuple[list[str], str]:
    """An act file as (its import lines without the kit and Manim imports, the rest)."""
    tree = ast.parse(source)
    lines = source.splitlines()
    imports: list[str] = []
    drop: set[int] = set()
    for node in tree.body:
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        drop.update(range(node.lineno - 1, (node.end_lineno or node.lineno)))
        module = (node.module if isinstance(node, ast.ImportFrom) else node.names[0].name) or ""
        if module.split(".")[0] in {KIT_NAME, "manim"}:
            continue
        imports.append(" ".join((ast.get_source_segment(source, node) or "").split()))
    body = "\n".join(line for index, line in enumerate(lines) if index not in drop)
    return imports, body.strip("\n") + "\n"


def assemble_scene(plan: FilmPlan, sources: dict[int, str], *, look: LookBible,
                   numbers: dict[str, str], names: list[str], title: str = "") -> str:
    """One self-contained scene file: the kit, every act, one ThreeDScene class."""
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
    first_line = " ".join(title.split())[:100].replace('"""', "'''").replace("\\", "/")
    header = (f'"""{plan.scene_name}: a Fable film in {len(plan.acts)} acts, '
              f'{plan.seconds:.0f} s.\n\n'
              + (f"Title: {first_line}\n\n" if first_line else "")
              + "Written act by act by the Fable pipeline (fable.acts) and joined here.\n"
              "Render one act alone with the environment variable FABLE_ACT, "
              "for example FABLE_ACT=3.\n"
              '"""\n')
    kit = kit_source(plan, look, numbers, names)
    kit = re.sub(r'\A""".*?"""\n', "", kit, count=1, flags=re.DOTALL)
    parts = [header, kit.strip("\n"), ""]
    if imports:
        parts += ["\n".join(imports), ""]
    parts += ["", "\n\n\n".join(body.rstrip("\n") for body in bodies), "", "",
              f"class {plan.scene_name}(FableKit, ThreeDScene):\n"
              f"    ACT_FUNCS = {{{funcs}}}\n"]
    return "\n".join(parts)


def fallback_act_source(act: Act) -> str:
    """A safe act made from the story's own words, for an act that no writer could finish.

    The film stays complete and honest: the title and the captions of the
    act are shown; the set piece is absent. Every caption ends at a fixed
    time of the act clock (``self.until``), so the act cannot overrun.
    """
    captions: list[str] = []
    for beat in act.outline.get("beats") or []:
        text = beat.get("caption") if isinstance(beat, dict) else None
        if isinstance(text, str) and text.strip():
            text = " ".join(text.split())
            if text not in captions:
                captions.append(text)
    hold = 1.8 if act.free_seconds >= 9.0 else 1.0
    start = FLY_TIME + 0.5 + hold + 0.6 + 0.8  # headline in, hold, out; title and ring
    end = act.seconds - CLEAR_TIME - 0.5
    captions = captions[:max(0, min(6, int((end - start) / 1.2)))]
    title = " ".join(act.title.split()) or f"Act {act.n}"
    lines = [f"from {KIT_NAME} import *", "", "", f"def {act.name}(self):",
             f"    self.headline({title!r}, hold={hold})",
             f"    title = self.words({title!r}, size=40, role=\"muted\")",
             "    if title.width > 11.0:",
             "        title.scale_to_fit_width(11.0)",
             "    title.move_to(self.at(0, 1.4))",
             "    ring = Circle(radius=0.9, color=ACCENT, stroke_width=6).move_to("
             "self.at(0, -0.6))",
             "    self.play(FadeIn(title), Create(ring), run_time=0.8)"]
    for index, text in enumerate(captions, start=1):
        until = start + (end - start) * index / len(captions)
        lines += [f"    self.caption({text!r})", f"    self.until({until:.2f})"]
    if captions:
        lines.append("    self.caption(None)")
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------- #
# Verify one act                                                         #
# --------------------------------------------------------------------- #

@dataclass
class Verdict:
    ok: bool
    problem: str | None = None
    duration_s: float | None = None
    frames: list[Path] = field(default_factory=list)
    layout: dict | None = None


def verify_act(work: Path, act: Act, *, numbers: dict[str, str] | None = None,
               names: list[str] | None = None, draft_timeout: float = 600.0,
               render: bool = True, layout_gate: str = "advisory") -> Verdict:
    """The gate for one act: contract, static checks, a draft render, time, picture, layout.

    ``work`` is the act folder (see :func:`prepare_workspace`). With
    ``render`` a fresh draft is made with the layout recorder on. The draft
    must render, must not last longer than the act budget (plus the set-up
    frames and ``OVERRUN_TOLERANCE``), and at most 60 % of its sampled frames
    may be blank. ``layout_gate="strict"`` refuses an act with ``off_frame``
    or ``overlap`` problems; ``"advisory"`` only reports them in
    ``Verdict.layout``. ``Verdict.frames`` are the sampled PNG files.

    :class:`RenderEnvironmentError` (a missing render tool) is not caught.
    """
    work = Path(work)
    path = work / f"{act.name}.py"
    if not path.is_file():
        return Verdict(False, f"{act.name}.py does not exist. Write it.")
    source = path.read_text(encoding="utf-8-sig")
    errors = check_act_source(act, source, numbers=numbers, names=names)
    if errors:
        return Verdict(False, "Static check failed:\n" + "\n".join(errors[:30]))
    if not render:
        return Verdict(True)
    layout_path = work / LAYOUT_FILE
    run = render_tool.render_draft(work, scene_file="draft.py", scene_name="Draft",
                                   timeout=draft_timeout, layout_path=layout_path)
    if run.exit_code != 0 or run.video is None:
        reason = "timed out" if run.timed_out else f"failed (exit {run.exit_code})"
        hint = ("\nThe act is too heavy to render: use fewer objects, a lower Surface "
                "resolution, and no always_redraw of heavy objects." if run.timed_out else "")
        return Verdict(False, f"The draft render {reason}.{hint}\n{run.tail(5000)}")
    try:
        duration = render_tool.probe(run.video).duration_s
    except RenderEnvironmentError:
        raise
    except (subprocess.SubprocessError, ValueError, KeyError, IndexError) as exc:
        return Verdict(False, f"The draft video cannot be read ({type(exc).__name__}).")
    target = act.seconds + render_tool.SETUP_FRAMES / render_tool.DRAFT_FPS
    if duration > target + OVERRUN_TOLERANCE:
        return Verdict(False, f"The act lasts {duration:.1f} s; its budget is {act.seconds:g} s "
                       "(the kit pads a short act, so only cut: shorten waits and "
                       "run_times, or drop a beat).", duration)
    # Six frames of the act's own part, inside the real length of the draft:
    # from half a second after the act function starts (after the set-up
    # frames and the flight in) to just before the clear-out.
    frames_dir = work / FRAMES_DIR
    if frames_dir.is_dir():
        for old in frames_dir.glob("verify_*.png"):
            old.unlink(missing_ok=True)
    lead = max(0.0, duration - act.seconds + FLY_TIME)
    times = frames_tool.sample_times(duration, 6, start=min(lead + 0.5, duration / 2.0),
                                     end_margin=CLEAR_TIME + 0.3)
    shots = frames_tool.extract_frames(run.video, times, frames_dir, prefix="verify_")
    paths = [shot for _, shot in shots]
    if shots and frames_tool.blank_share(shots) > BLANK_SHARE_LIMIT:
        return Verdict(False, "Most sampled frames of the draft are empty (only the "
                       "background). Objects must be at this act's station: build them "
                       "at self.S or with self.at(x, y, z).", duration, paths)
    report = analyze_layout(load_layout(layout_path))
    if layout_gate == "strict":
        blocking = [p for p in report["problems"] if p["kind"] in ("off_frame", "overlap")]
        if blocking:
            text = format_layout({**report, "problems": blocking,
                                  "counts": {**report["counts"], "too_small": 0}})
            return Verdict(False, "The layout of the draft has problems. Move or resize "
                           "the text:\n" + text, duration, paths, report)
    return Verdict(True, None, duration, paths, report)


def source_key(plan: FilmPlan, look: LookBible, numbers: dict[str, str], source: str) -> str:
    """Content key of one act: its source, the plan, the look, the numbers and the kit."""
    digest = hashlib.sha256()
    for part in (plan.kit_plan(), look.model_dump(),
                 {str(key): str(value) for key, value in numbers.items()}):
        digest.update(json.dumps(part, sort_keys=True, ensure_ascii=False).encode("utf-8"))
        digest.update(b"\0")
    digest.update(KIT_FILE.read_bytes())
    digest.update(b"\0")
    digest.update(source.encode("utf-8"))
    return digest.hexdigest()
