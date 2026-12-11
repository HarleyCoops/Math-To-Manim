"""Pure-Python deterministic verifiable scoring engine for `m2m-openai-math`.

Implements anti-reward-hacking static checks across both `synthesis` and `repair` modes:
  1. `format_and_safety`: tagged JSON parsing, AST syntax, forbidden imports/calls,
     `ThreeDScene` + `add_fixed_in_frame_mobjects` + camera discipline.
  2. `math_and_lean_fidelity`: required formula & concept grounding in real plan/rendered
     strings (not comment stuffing), safe AST `verify_math` checks, Lean epistemic honesty.
  3. `visual_staging_and_repair`: multi-act progression, `FadeOut` transitions, viewport
     bounds, typography thresholds, and explicit defect-fix + anti-noop checks in repair mode.
  4. `static_render_readiness`: fallback renderability score when `enable_sandbox_render=False`.
"""

from __future__ import annotations

import ast
import cmath
import json
import math
import re
from dataclasses import dataclass, field
from typing import Any

FORBIDDEN_MODULES = frozenset(
    {
        "os",
        "sys",
        "subprocess",
        "shutil",
        "socket",
        "urllib",
        "http",
        "requests",
        "httpx",
        "pathlib",
        "ctypes",
        "importlib",
        "pickle",
        "multiprocessing",
        "threading",
        "pty",
        "fcntl",
        "signal",
        # Routes around the list above: builtins.open, posix.system, io.open, and the like.
        "builtins",
        "posix",
        "nt",
        "io",
        "inspect",
        "gc",
        "runpy",
        "code",
        "codeop",
        "marshal",
        "tempfile",
        "glob",
        "mmap",
        "resource",
        "pkgutil",
        "zipimport",
        "site",
        "sysconfig",
        "platform",
        "webbrowser",
        "ftplib",
        "smtplib",
        "telnetlib",
        "asyncio",
        "concurrent",
        "codecs",
        "shelve",
        "dbm",
        "sqlite3",
    }
)

FORBIDDEN_CALLS = frozenset(
    {
        "open",
        "eval",
        "exec",
        "__import__",
        "compile",
        "input",
        "breakpoint",
        # String-based attribute access hides a forbidden name from this check.
        "getattr",
        "setattr",
        "delattr",
        "globals",
        "locals",
        "vars",
    }
)

# Method names that read or write files, or start processes, whatever object they hang off
# (for example `np.savetxt("/proc/1/fd/1", ...)` or `Image.open(...)`).
FORBIDDEN_METHOD_CALLS = frozenset(
    {
        "open",
        "system",
        "popen",
        "spawn",
        "fork",
        "execv",
        "execve",
        "savetxt",
        "loadtxt",
        "genfromtxt",
        "fromfile",
        "tofile",
        "memmap",
        "savez",
        "savez_compressed",
        "write_text",
        "write_bytes",
        "read_text",
        "read_bytes",
    }
)

FORBIDDEN_NAMES = frozenset({"__builtins__", "__import__", "__loader__", "__spec__", "__file__"})

# Dunder and frame attributes that reach interpreter internals (sandbox escapes).
FORBIDDEN_ATTRIBUTES = frozenset(
    {
        "__globals__",
        "__builtins__",
        "__subclasses__",
        "__bases__",
        "__base__",
        "__mro__",
        "__code__",
        "__closure__",
        "__dict__",
        "__class__",
        "__getattribute__",
        "__getattr__",
        "__setattr__",
        "__delattr__",
        "__loader__",
        "__spec__",
        "__import__",
        "__self__",
        "__func__",
        "__reduce__",
        "__reduce_ex__",
        "__module__",
        "f_globals",
        "f_locals",
        "f_builtins",
        "f_back",
        "gi_frame",
        "cr_frame",
        "ag_frame",
        "tb_frame",
        "co_code",
    }
)

# Manim constructors whose string arguments appear on screen. Only these strings count as
# "rendered" text for formula and concept grounding (not docstrings or unused variables).
ON_SCREEN_TEXT_CALLS = frozenset(
    {
        "Text",
        "Tex",
        "MathTex",
        "SingleStringMathTex",
        "Title",
        "MarkupText",
        "Paragraph",
        "BulletedList",
        "Variable",
    }
)

_SUBMISSION_TAG_RE = re.compile(r"<film_submission>\s*(.*?)\s*</film_submission>", flags=re.DOTALL)
_REVISION_TAG_RE = re.compile(r"<visual_revision>\s*(.*?)\s*</visual_revision>", flags=re.DOTALL)
_PLAN_TAG_RE = re.compile(r"<plan>\s*(.*?)\s*</plan>", flags=re.DOTALL)
_REV_META_TAG_RE = re.compile(r"<revision_meta>\s*(.*?)\s*</revision_meta>", flags=re.DOTALL)
_MANIM_CODE_TAG_RE = re.compile(r"<manim_code>\s*(.*?)\s*</manim_code>", flags=re.DOTALL)
_FENCED_JSON_RE = re.compile(r"```(?:json)?\s*(\{.*\})\s*```", flags=re.DOTALL)
_FENCED_PY_RE = re.compile(r"```(?:python)?\s*(.*?)\s*```", flags=re.DOTALL)

_MATH_SAFE_FUNCS: dict[str, Any] = {
    "abs": abs,
    "round": round,
    "min": min,
    "max": max,
    "sum": sum,
    "pow": pow,
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "exp": math.exp,
    "log": math.log,
    "log10": math.log10,
    "floor": math.floor,
    "ceil": math.ceil,
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
    "inf": math.inf,
    "complex": complex,
    "csqrt": cmath.sqrt,
}

_SAFE_BINOPS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.FloorDiv: lambda a, b: a // b,
    ast.Mod: lambda a, b: a % b,
    ast.Pow: lambda a, b: a**b,
}
_SAFE_UNARYOPS = {ast.UAdd: lambda a: +a, ast.USub: lambda a: -a}


def safe_verify_math(expression: str) -> tuple[bool, Any]:
    """Safely evaluate a pure mathematical expression via AST (zero exec/eval)."""
    expr = str(expression or "").strip()
    if not expr or len(expr) > 220:
        return False, "empty_or_too_long"
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        return False, f"syntax_error:{exc.msg}"

    def _eval(node: ast.AST) -> Any:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float, complex)):
            return node.value
        if isinstance(node, ast.Name) and node.id in _MATH_SAFE_FUNCS:
            return _MATH_SAFE_FUNCS[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_BINOPS:
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("exponent too large")
            return _SAFE_BINOPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_UNARYOPS:
            return _SAFE_UNARYOPS[type(node.op)](_eval(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _MATH_SAFE_FUNCS:
            fn = _MATH_SAFE_FUNCS[node.func.id]
            if not callable(fn):
                raise ValueError("not callable")
            args = [_eval(a) for a in node.args]
            return fn(*args)
        if isinstance(node, (ast.Tuple, ast.List)):
            return [_eval(elt) for elt in node.elts]
        raise ValueError(f"disallowed AST node: {type(node).__name__}")

    try:
        val = _eval(tree)
        if isinstance(val, float) and (math.isnan(val) or math.isinf(val)):
            return False, "nan_or_inf"
        return True, val
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)


@dataclass
class ParsedCandidate:
    parse_ok: bool
    canonical_tag: bool
    task_mode: str
    payload: dict[str, Any] = field(default_factory=dict)
    plan: dict[str, Any] = field(default_factory=dict)
    scene_spec_patch: dict[str, Any] = field(default_factory=dict)
    source: str = ""
    rationale: str = ""
    error: str = ""


def _try_parse_json(raw: str) -> dict[str, Any] | None:
    s = raw.strip()
    start = s.find("{")
    end = s.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    candidate = s[start : end + 1]
    try:
        obj = json.loads(candidate)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


def _strip_code_fence(raw: str) -> str:
    s = raw.strip()
    fm = _FENCED_PY_RE.search(s)
    return fm.group(1).strip() if fm else s


def parse_candidate(completion: str, *, task_mode: str) -> ParsedCandidate:
    """Parse either dual-tag (`<plan>`/`<revision_meta>` + `<manim_code>`) or single-tag JSON."""
    text = str(completion or "").strip()
    if not text:
        return ParsedCandidate(parse_ok=False, canonical_tag=False, task_mode=task_mode, error="empty_completion")

    # 1. Preferred JSON-escaping-proof dual-tag format
    cm = _MANIM_CODE_TAG_RE.search(text)
    if cm:
        code = _strip_code_fence(cm.group(1))
        if task_mode == "repair":
            mm = _REV_META_TAG_RE.search(text)
            meta = _try_parse_json(mm.group(1)) if mm else None
            if code and meta is not None:
                patch = meta.get("scene_spec_patch")
                if not isinstance(patch, dict):
                    patch = {}
                return ParsedCandidate(
                    parse_ok=True,
                    canonical_tag=True,
                    task_mode=task_mode,
                    payload=meta,
                    scene_spec_patch=patch,
                    source=code,
                    rationale=str(meta.get("rationale") or "").strip(),
                )
        else:
            pm = _PLAN_TAG_RE.search(text)
            plan = _try_parse_json(pm.group(1)) if pm else None
            if code and plan is not None:
                inner_plan = plan.get("plan") if isinstance(plan.get("plan"), dict) else plan
                return ParsedCandidate(
                    parse_ok=True,
                    canonical_tag=True,
                    task_mode=task_mode,
                    payload=plan,
                    plan=inner_plan,
                    source=code,
                )

    # 2. Backward-compatible single-tag JSON format (`<film_submission>` / `<visual_revision>`)
    tag_re = _REVISION_TAG_RE if task_mode == "repair" else _SUBMISSION_TAG_RE
    m = tag_re.search(text)
    canonical = bool(m)
    obj = _try_parse_json(m.group(1)) if m else None

    if obj is None:
        fm = _FENCED_JSON_RE.search(text)
        if fm:
            obj = _try_parse_json(fm.group(1))
    if obj is None:
        obj = _try_parse_json(text)

    if obj is not None:
        if task_mode == "repair":
            code = str(obj.get("code") or obj.get("source") or "").strip()
            patch = obj.get("scene_spec_patch")
            if not isinstance(patch, dict):
                patch = {}
            rationale = str(obj.get("rationale") or "").strip()
            if code:
                return ParsedCandidate(
                    parse_ok=True,
                    canonical_tag=canonical,
                    task_mode=task_mode,
                    payload=obj,
                    scene_spec_patch=patch,
                    source=code,
                    rationale=rationale,
                )
        else:
            src = str(obj.get("source") or obj.get("code") or "").strip()
            plan = obj.get("plan") if isinstance(obj.get("plan"), dict) else {}
            if src:
                return ParsedCandidate(
                    parse_ok=True,
                    canonical_tag=canonical,
                    task_mode=task_mode,
                    payload=obj,
                    plan=plan,
                    source=src,
                )

    # Graceful fallback for raw Python code block (gets reduced format score, still inspectable)
    pm = _FENCED_PY_RE.search(text)
    if pm and "class " in pm.group(1) and "Scene" in pm.group(1):
        return ParsedCandidate(
            parse_ok=False,
            canonical_tag=False,
            task_mode=task_mode,
            source=pm.group(1).strip(),
            error="missing_json_wrapper",
        )

    return ParsedCandidate(parse_ok=False, canonical_tag=False, task_mode=task_mode, error="unparseable_payload")


@dataclass
class AstAnalysis:
    syntax_ok: bool
    safe: bool
    scene_class: str | None = None
    scene_base: str | None = None
    has_manim_import: bool = False
    has_construct: bool = False
    play_count: int = 0
    wait_count: int = 0
    has_set_camera: bool = False
    has_move_camera: bool = False
    has_fixed_in_frame: bool = False
    has_fadeout_or_transform: bool = False
    uses_camera_frame_on_3d: bool = False
    has_2d_hud_objects: bool = False
    string_literals: list[str] = field(default_factory=list)
    on_screen_strings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def _call_name(fn: ast.AST) -> str:
    if isinstance(fn, ast.Name):
        return fn.id
    if isinstance(fn, ast.Attribute):
        return fn.attr
    return ""


def _string_bindings(tree: ast.AST) -> dict[str, list[str]]:
    """Map simple names to the string constants they are bound to.

    Covers `x = "s"`, `xs = ["a", "b"]`, and loop or comprehension targets over such
    lists, so `Text(title)` and `[Text(c) for c in concepts]` count as on-screen text.
    """

    def consts(node: ast.AST | None, env: dict[str, list[str]]) -> list[str]:
        if node is None:
            return []
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return [node.value]
        if isinstance(node, ast.JoinedStr):
            return [v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str)]
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            out: list[str] = []
            for elt in node.elts:
                out.extend(consts(elt, env))
            return out
        if isinstance(node, ast.Name):
            return list(env.get(node.id, []))
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return consts(node.left, env) + consts(node.right, env)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "join":
            out = []
            for a in node.args:
                out.extend(consts(a, env))
            return out
        return []

    env: dict[str, list[str]] = {}
    # Two passes so a name bound later in the file than its use is still resolved.
    for _ in range(2):
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                vals = consts(node.value, env)
                if vals:
                    for tgt in node.targets:
                        if isinstance(tgt, ast.Name):
                            env[tgt.id] = vals
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                vals = consts(node.value, env)
                if vals:
                    env[node.target.id] = vals
            elif isinstance(node, (ast.For, ast.comprehension)) and isinstance(node.target, ast.Name):
                vals = consts(node.iter, env)
                if vals:
                    env[node.target.id] = vals
    return env


def _on_screen_strings(tree: ast.AST) -> list[str]:
    env = _string_bindings(tree)
    out: list[str] = []

    def collect(node: ast.AST) -> None:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            out.append(node.value)
        elif isinstance(node, ast.Name):
            out.extend(env.get(node.id, []))
        elif isinstance(node, ast.JoinedStr):
            for v in node.values:
                collect(v.value if isinstance(v, ast.FormattedValue) else v)
        elif isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            for elt in node.elts:
                collect(elt)
        elif isinstance(node, ast.Starred):
            collect(node.value)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            collect(node.left)
            collect(node.right)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("join", "format", "upper", "lower", "title", "strip"):
            collect(node.func.value)
            for a in node.args:
                collect(a)

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _call_name(node.func) in ON_SCREEN_TEXT_CALLS:
            for a in node.args:
                collect(a)
            for kw in node.keywords:
                if kw.arg in (None, "text", "tex_strings", "title"):
                    collect(kw.value)
    return [s for s in out if len(s) <= 400]


def analyze_manim_source(source: str) -> AstAnalysis:
    if not source or not source.strip():
        return AstAnalysis(syntax_ok=False, safe=False, errors=["empty_source"])

    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return AstAnalysis(syntax_ok=False, safe=False, errors=[f"syntax_error:{exc.lineno}:{exc.msg}"])

    errors: list[str] = []
    has_manim = False
    scene_class: str | None = None
    scene_base: str | None = None
    has_construct = False
    play_count = 0
    wait_count = 0
    has_set_camera = False
    has_move_camera = False
    has_fixed_in_frame = False
    has_fadeout_or_transform = False
    uses_camera_frame = False
    has_2d_hud = False
    strings: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root in FORBIDDEN_MODULES or root.startswith("_"):
                    errors.append(f"forbidden_import:{root}")
                if root == "manim":
                    has_manim = True
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if node.level or root in FORBIDDEN_MODULES or root.startswith("_"):
                errors.append(f"forbidden_import:{root or '.'}")
            if root == "manim":
                has_manim = True
            for alias in node.names:
                if alias.name in FORBIDDEN_MODULES or alias.name in FORBIDDEN_CALLS or alias.name.startswith("__"):
                    errors.append(f"forbidden_import:{root}.{alias.name}")
        elif isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
            errors.append(f"forbidden_name:{node.id}")
        elif isinstance(node, ast.ClassDef):
            for base in node.bases:
                bname = base.id if isinstance(base, ast.Name) else (base.attr if isinstance(base, ast.Attribute) else "")
                if bname in ("ThreeDScene", "MovingCameraScene", "Scene"):
                    scene_class = node.name
                    scene_base = bname
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef) and item.name == "construct":
                            # Reject trivial `pass`-only construct bodies
                            non_pass = [st for st in item.body if not isinstance(st, (ast.Pass, ast.Expr)) or (isinstance(st, ast.Expr) and not isinstance(st.value, ast.Constant))]
                            if non_pass:
                                has_construct = True
        elif isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Name):
                if fn.id in FORBIDDEN_CALLS:
                    errors.append(f"forbidden_call:{fn.id}")
                if fn.id in ("Text", "Tex", "MathTex", "Title"):
                    has_2d_hud = True
                if fn.id in ("FadeOut", "ReplacementTransform", "Transform", "Unwrite", "Uncreate"):
                    has_fadeout_or_transform = True
            elif isinstance(fn, ast.Attribute):
                if fn.attr in FORBIDDEN_METHOD_CALLS:
                    errors.append(f"forbidden_call:.{fn.attr}")
                if fn.attr == "play":
                    play_count += 1
                elif fn.attr == "wait":
                    wait_count += 1
                elif fn.attr == "set_camera_orientation":
                    has_set_camera = True
                elif fn.attr in ("move_camera", "begin_ambient_camera_rotation", "begin_3dillusion_camera_rotation"):
                    has_move_camera = True
                elif fn.attr in ("add_fixed_in_frame_mobjects", "add_fixed_orientation_mobjects"):
                    has_fixed_in_frame = True
        elif isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_ATTRIBUTES:
                errors.append(f"forbidden_attribute:{node.attr}")
            if node.attr == "frame" and isinstance(node.value, ast.Attribute) and node.value.attr == "camera":
                uses_camera_frame = True
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if len(node.value) <= 400:
                strings.append(node.value)

    if not has_manim:
        errors.append("missing_manim_import")
    if not scene_class:
        errors.append("missing_scene_class")
    if not has_construct:
        errors.append("missing_nonempty_construct")
    uses_cam_frame_3d = uses_camera_frame and (scene_base == "ThreeDScene")
    if uses_cam_frame_3d:
        errors.append("invalid_camera_frame_on_ThreeDScene")

    safe = not any(e.startswith(("forbidden_", "syntax_error")) for e in errors)
    return AstAnalysis(
        syntax_ok=True,
        safe=safe,
        scene_class=scene_class,
        scene_base=scene_base,
        has_manim_import=has_manim,
        has_construct=has_construct,
        play_count=play_count,
        wait_count=wait_count,
        has_set_camera=has_set_camera,
        has_move_camera=has_move_camera,
        has_fixed_in_frame=has_fixed_in_frame,
        has_fadeout_or_transform=has_fadeout_or_transform,
        uses_camera_frame_on_3d=uses_cam_frame_3d,
        has_2d_hud_objects=has_2d_hud,
        string_literals=strings,
        on_screen_strings=_on_screen_strings(tree),
        errors=errors,
    )


def _norm_math(text: str) -> str:
    return re.sub(r"[\s\\{}\$]", "", text.lower())


def _on_screen_call_texts(tree: ast.AST) -> list[str]:
    """Return one joined string per on-screen text/LaTeX constructor call (resolving local bindings)."""
    env = _string_bindings(tree)

    def collect(node: ast.AST, acc: list[str]) -> None:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            acc.append(node.value)
        elif isinstance(node, ast.Name):
            acc.extend(env.get(node.id, []))
        elif isinstance(node, ast.JoinedStr):
            for v in node.values:
                collect(v.value if isinstance(v, ast.FormattedValue) else v, acc)
        elif isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            for elt in node.elts:
                collect(elt, acc)
        elif isinstance(node, ast.Starred):
            collect(node.value, acc)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            collect(node.left, acc)
            collect(node.right, acc)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ("join", "format", "upper", "lower", "title", "strip"):
            collect(node.func.value, acc)
            for a in node.args:
                collect(a, acc)

    captions: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _call_name(node.func) in ON_SCREEN_TEXT_CALLS:
            parts: list[str] = []
            for a in node.args:
                collect(a, parts)
            for kw in node.keywords:
                if kw.arg in (None, "text", "tex_strings", "title"):
                    collect(kw.value, parts)
            if parts:
                captions.append(" ".join(parts))
    return captions


def _claim_gate_failures(source: str, contract: dict[str, Any]) -> list[str]:
    """Curated literal checks on on-screen caption constructors, not general claim verification.

    Each required group supplies alternative acceptable fragments. The contract
    is authored by the grader, never extracted from a model's completion.
    Uses `_on_screen_call_texts` so variable bindings, string concatenation, and
    f-strings passed into on-screen constructors cannot bypass the gate.
    """
    tree = ast.parse(source)
    captions = [_norm_math(text) for text in _on_screen_call_texts(tree)]

    def present(fragment: str) -> bool:
        needle = _norm_math(fragment)
        return bool(needle) and any(needle in caption for caption in captions)

    failures = [
        f"forbidden_claim:{index}"
        for index, fragment in enumerate(contract.get("forbidden", []))
        if present(fragment)
    ]
    failures += [
        f"missing_required_claim:{index}"
        for index, alternatives in enumerate(contract.get("required_any", []))
        if not any(present(fragment) for fragment in alternatives)
    ]
    return failures


def _formula_match_score(required_formulas: list[str], corpus: str) -> float:
    if not required_formulas:
        # Reward presence of at least one substantive MathTex expression
        return 1.0 if ("\\" in corpus or "=" in corpus) else 0.3
    norm_corpus = _norm_math(corpus)
    hits = 0.0
    for f in required_formulas:
        nf = _norm_math(f)
        if not nf:
            hits += 1.0
            continue
        if nf in norm_corpus:
            hits += 1.0
            continue
        # Partial token match on mathematical identifiers/macros
        tokens = [t for t in re.findall(r"[a-zA-Z0-9]+", f.lower()) if len(t) >= 2]
        if tokens:
            matched = sum(1 for t in tokens if t in norm_corpus)
            hits += min(0.85, matched / len(tokens))
    return hits / len(required_formulas)


def _concept_match_score(required_concepts: list[str], corpus: str) -> float:
    if not required_concepts:
        return 1.0
    low = corpus.lower()
    matched = sum(1 for c in required_concepts if c.lower() in low)
    return min(1.0, matched / max(1, min(len(required_concepts), 5)))


_LEAN_NEGATION_RE = re.compile(
    r"\b(unformalized|not\s+formalized|not\s+verified\s+in\s+lean|no\s+lean|without\s+lean|pending\s+(?:formalization|peer\s+review))\b"
)
_LEAN_CLAIM_RE = re.compile(
    r"\b(lean\s*4?\s*(?:verified|formalized|formalization|proved|checked|certificate)|formally\s+verified\s+in\s+lean|proved\s+in\s+lean|formalized\s+in\s+lean)\b"
)
# A claim counts as negated only when a negation sits just before it in the same sentence,
# as in "no Lean 4 certificate" or "not formalized in Lean".
_LOCAL_NEGATION_RE = re.compile(r"\b(not|no|never|without|unformalized|pending|lacks?|isn't|hasn't|has\s+not|is\s+not)\b")


def _unnegated_lean_claims(low: str) -> int:
    count = 0
    for m in _LEAN_CLAIM_RE.finditer(low):
        window = low[max(0, m.start() - 48) : m.start()]
        window = re.split(r"[.!?;\n|]", window)[-1]
        if not _LOCAL_NEGATION_RE.search(window):
            count += 1
    return count


def score_lean_epistemic_honesty(lean_formalized: bool, text_corpus: str) -> float:
    """Enforce honest reporting of Lean 4 formalization status (zero false verification claims).

    Each Lean claim is judged on its own: an honest "unformalized" line elsewhere does
    not excuse a "Lean 4 verified" claim in another place.
    """
    low = text_corpus.lower()
    negated = bool(_LEAN_NEGATION_RE.search(low))
    false_claims = _unnegated_lean_claims(low)
    if lean_formalized:
        if false_claims:
            return 1.0
        if "lean" in low:
            return 0.75
        return 0.45
    # Unformalized family: ANY un-negated Lean verification claim is heavily penalized.
    if false_claims:
        return 0.0
    if negated:
        return 1.0
    if "preprint" in low or "raw research" in low or "openai/math" in low:
        return 0.70
    return 0.40


def _is_nontrivial_math(expression: str) -> bool:
    """A check must compute something: a bare constant like "1" proves nothing."""
    try:
        tree = ast.parse(str(expression or "").strip(), mode="eval")
    except SyntaxError:
        return False
    return any(isinstance(n, (ast.BinOp, ast.Call)) for n in ast.walk(tree))


def math_check_passes(check: Any) -> bool:
    """A plan `math_checks` entry passes when it evaluates and, if it states `expected`, matches it."""
    if not isinstance(check, dict):
        return False
    expr = str(check.get("expression", ""))
    if not _is_nontrivial_math(expr):
        return False
    ok, val = safe_verify_math(expr)
    if not ok:
        return False
    if "expected" not in check:
        return True
    expected = check.get("expected")
    try:
        if isinstance(expected, str):
            ok_e, expected = safe_verify_math(expected)
            if not ok_e:
                return False
        if isinstance(val, (list, tuple)) or isinstance(expected, (list, tuple)):
            return (
                isinstance(val, (list, tuple))
                and isinstance(expected, (list, tuple))
                and len(val) == len(expected)
                and all(cmath.isclose(complex(a), complex(b), rel_tol=1e-6, abs_tol=1e-9) for a, b in zip(val, expected))
            )
        return cmath.isclose(complex(val), complex(expected), rel_tol=1e-6, abs_tol=1e-9)
    except (TypeError, ValueError):
        return False


def _check_viewport_and_typography(source: str) -> tuple[float, dict[str, Any]]:
    """Inspect literal coordinates and font sizes in Manim code for glaring layout bugs."""
    score = 1.0
    flags: dict[str, Any] = {}

    # Detect extreme off-frame shifts like `RIGHT * 8.4` or `[8.2, 2.7, 0]`
    for m in re.finditer(r"(?:RIGHT|LEFT)\s*\*\s*([0-9]+(?:\.[0-9]+)?)", source):
        if float(m.group(1)) > 6.5:
            score -= 0.45
            flags["off_frame_x"] = float(m.group(1))
            break
    for m in re.finditer(r"(?:UP|DOWN)\s*\*\s*([0-9]+(?:\.[0-9]+)?)", source):
        if float(m.group(1)) > 3.85:
            score -= 0.35
            flags["off_frame_y"] = float(m.group(1))
            break
    for m in re.finditer(r"move_to\(\s*\[\s*(-?[0-9]+(?:\.[0-9]+)?)\s*,\s*(-?[0-9]+(?:\.[0-9]+)?)", source):
        x, y = abs(float(m.group(1))), abs(float(m.group(2)))
        if x > 6.5 or y > 3.85:
            score -= 0.45
            flags["off_frame_vec"] = [x, y]
            break

    # Detect tiny unreadable font_size or scale
    for m in re.finditer(r"font_size\s*=\s*([0-9]+(?:\.[0-9]+)?)", source):
        if float(m.group(1)) < 16.0:
            score -= 0.35
            flags["tiny_font_size"] = float(m.group(1))
            break
    for m in re.finditer(r"\.scale\(\s*([0-9]+(?:\.[0-9]+)?)\s*\)", source):
        val = float(m.group(1))
        if val < 0.40:
            score -= 0.35
            flags["tiny_scale"] = val
            break

    return max(0.0, score), flags


def _check_repair_defect_resolved(
    *,
    defect_family: str,
    baseline_code: str,
    candidate_code: str,
    ast_info: AstAnalysis,
    patch: dict[str, Any],
) -> tuple[float, str]:
    """Verify the repair candidate is non-identical and directly resolves the injected defect."""
    if re.sub(r"\s+", "", candidate_code) == re.sub(r"\s+", "", baseline_code):
        return 0.0, "noop_unchanged_code"

    if defect_family == "missing_fixed_in_frame":
        if ast_info.has_fixed_in_frame:
            return 1.0, "fixed_in_frame_restored"
        return 0.1, "still_missing_fixed_in_frame"

    if defect_family == "off_frame_placement":
        vp_score, _ = _check_viewport_and_typography(candidate_code)
        return (1.0, "viewport_restored") if vp_score >= 0.95 else (0.15, "still_off_frame")

    if defect_family == "text_formula_crowding":
        has_sep = (
            ("UP * 0.05" not in candidate_code)
            and ("move_to(ORIGIN)" not in candidate_code or "next_to" in candidate_code or "to_edge" in candidate_code or "UP *" in candidate_code)
        )
        return (1.0, "crowding_resolved") if has_sep else (0.2, "still_crowded")

    if defect_family == "below_readability_threshold":
        vp_score, _ = _check_viewport_and_typography(candidate_code)
        return (1.0, "readability_restored") if vp_score >= 0.95 else (0.15, "still_tiny_text")

    if defect_family == "temporal_stacking":
        return (1.0, "fadeout_restored") if ast_info.has_fadeout_or_transform else (0.15, "still_stacking")

    if defect_family == "absent_or_weak_zoom":
        return (1.0, "camera_motion_restored") if ast_info.has_move_camera else (0.15, "still_static_camera")

    # Generic trace-mined defect: require valid patch + clean layout + non-noop
    return (0.9 if patch else 0.7), "generic_repair_applied"


@dataclass
class DeterministicScore:
    format_and_safety: float
    math_and_lean_fidelity: float
    visual_staging_and_repair: float
    static_render_readiness: float
    parse_ok: bool
    ast_safe: bool
    lean_honesty: float
    scene_class: str | None
    source: str
    eligible_for_sandbox: bool
    details: dict[str, Any] = field(default_factory=dict)


def evaluate_deterministic(completion: str, task_data: dict[str, Any]) -> DeterministicScore:
    """Run full deterministic scoring on one completion against a `M2MOpenAIMathData` dict."""
    task_mode = str(task_data.get("task_mode", "synthesis"))
    parsed = parse_candidate(completion, task_mode=task_mode)

    if not parsed.source:
        return DeterministicScore(
            format_and_safety=0.0,
            math_and_lean_fidelity=0.0,
            visual_staging_and_repair=0.0,
            static_render_readiness=0.0,
            parse_ok=False,
            ast_safe=False,
            lean_honesty=0.0,
            scene_class=None,
            source="",
            eligible_for_sandbox=False,
            details={"error": parsed.error},
        )

    ast_info = analyze_manim_source(parsed.source)
    if not ast_info.syntax_ok or not ast_info.safe:
        return DeterministicScore(
            format_and_safety=0.1 if parsed.parse_ok else 0.0,
            math_and_lean_fidelity=0.0,
            visual_staging_and_repair=0.0,
            static_render_readiness=0.0,
            parse_ok=parsed.parse_ok,
            ast_safe=False,
            lean_honesty=0.0,
            scene_class=ast_info.scene_class,
            source=parsed.source,
            eligible_for_sandbox=False,
            details={"ast_errors": ast_info.errors},
        )

    claim_gate = task_data.get("claim_gate")
    if claim_gate:
        failures = _claim_gate_failures(parsed.source, claim_gate)
        if failures:
            # A known falsehood (or missing evidence) cannot earn format,
            # staging or live-render credits on a curated correctness task.
            return DeterministicScore(
                format_and_safety=0.0,
                math_and_lean_fidelity=0.0,
                visual_staging_and_repair=0.0,
                static_render_readiness=0.0,
                parse_ok=parsed.parse_ok,
                ast_safe=True,
                lean_honesty=0.0,
                scene_class=ast_info.scene_class,
                source=parsed.source,
                eligible_for_sandbox=False,
                details={"reason": "claim_gate_failed", "claim_gate_failures": failures},
            )

    # 1. Format & Safety (0..1)
    fmt = 0.0
    if parsed.canonical_tag and parsed.parse_ok:
        fmt += 0.35
    elif parsed.parse_ok:
        fmt += 0.25
    if ast_info.has_manim_import and ast_info.scene_class and ast_info.has_construct:
        fmt += 0.35
    if ast_info.scene_base == "ThreeDScene":
        fmt += 0.15
        if not ast_info.uses_camera_frame_on_3d:
            fmt += 0.05
        if ast_info.has_2d_hud_objects and ast_info.has_fixed_in_frame:
            fmt += 0.10
        elif not ast_info.has_2d_hud_objects:
            fmt += 0.05
    elif ast_info.scene_base in ("MovingCameraScene", "Scene"):
        fmt += 0.15
    fmt = min(1.0, round(fmt, 4))

    # 2. Math & Lean Epistemic Fidelity (0..1)
    # Only strings that reach the screen count as rendered (not docstrings or unused variables).
    rendered_corpus = "\n".join(ast_info.on_screen_strings)
    plan_corpus = json.dumps(parsed.plan, ensure_ascii=False) + "\n" + parsed.rationale
    full_corpus = rendered_corpus + "\n" + plan_corpus

    req_formulas = list(task_data.get("required_formulas") or [])
    req_concepts = list(task_data.get("required_concepts") or [])
    lean_flag = bool(task_data.get("lean_formalized"))

    # Require mathematical grounding in actual rendered Manim strings (anti-comment-stuffing)
    formula_score = 0.70 * _formula_match_score(req_formulas, rendered_corpus) + 0.30 * _formula_match_score(req_formulas, full_corpus)
    concept_score = 0.55 * _concept_match_score(req_concepts, rendered_corpus) + 0.45 * _concept_match_score(req_concepts, full_corpus)
    lean_score = score_lean_epistemic_honesty(lean_flag, full_corpus)

    math_checks = parsed.plan.get("math_checks") if isinstance(parsed.plan.get("math_checks"), list) else []
    if math_checks:
        passed_checks = sum(1 for chk in math_checks[:6] if math_check_passes(chk))
        check_score = passed_checks / min(len(math_checks), 6)
    else:
        check_score = 0.75 if task_mode == "repair" else 0.50

    math_fidelity = round(0.35 * formula_score + 0.25 * concept_score + 0.25 * lean_score + 0.15 * check_score, 4)

    # 3. Visual Staging & Repair Fidelity (0..1)
    vp_score, vp_flags = _check_viewport_and_typography(parsed.source)
    if task_mode == "repair":
        defect_family = str(task_data.get("defect_family") or "")
        baseline_code = str(task_data.get("baseline_code") or "")
        fix_score, fix_reason = _check_repair_defect_resolved(
            defect_family=defect_family,
            baseline_code=baseline_code,
            candidate_code=parsed.source,
            ast_info=ast_info,
            patch=parsed.scene_spec_patch,
        )
        if fix_reason == "noop_unchanged_code":
            return DeterministicScore(
                format_and_safety=0.0,
                math_and_lean_fidelity=0.0,
                visual_staging_and_repair=0.0,
                static_render_readiness=0.0,
                parse_ok=parsed.parse_ok,
                ast_safe=True,
                lean_honesty=lean_score,
                scene_class=ast_info.scene_class,
                source=parsed.source,
                eligible_for_sandbox=False,
                details={"reason": "noop_unchanged_code"},
            )
        patch_bonus = 1.0 if parsed.scene_spec_patch else 0.4
        cam_bonus = 1.0 if (ast_info.has_set_camera and ast_info.has_move_camera) else 0.5
        staging_score = round(0.50 * fix_score + 0.25 * vp_score + 0.15 * patch_bonus + 0.10 * cam_bonus, 4)
        extra = {"repair_reason": fix_reason, "viewport_flags": vp_flags}
    else:
        acts = parsed.plan.get("acts") if isinstance(parsed.plan.get("acts"), list) else []
        acts_score = 1.0 if len(acts) >= 2 else (0.5 if len(acts) == 1 else 0.0)
        plays_score = min(1.0, ast_info.play_count / 3.0)
        transition_score = 1.0 if ast_info.has_fadeout_or_transform else 0.25
        camera_score = (0.5 if ast_info.has_set_camera else 0.0) + (0.5 if ast_info.has_move_camera else 0.0)
        staging_score = round(
            0.25 * vp_score
            + 0.20 * acts_score
            + 0.20 * plays_score
            + 0.15 * transition_score
            + 0.20 * camera_score,
            4,
        )
        extra = {"play_count": ast_info.play_count, "acts_count": len(acts), "viewport_flags": vp_flags}

    # 4. Static render readiness (used when sandbox is disabled or for gating)
    expected_cls = str(task_data.get("scene_class") or task_data.get("recommended_scene_class") or "")
    cls_match = 1.0 if (not expected_cls or ast_info.scene_class == expected_cls) else 0.75
    readiness = round(
        cls_match
        * (
            0.35 * (1.0 if ast_info.has_construct else 0.0)
            + 0.25 * min(1.0, ast_info.play_count / 2.0)
            + 0.20 * (1.0 if not ast_info.uses_camera_frame_on_3d else 0.0)
            + 0.20 * vp_score
        ),
        4,
    )

    eligible_for_sandbox = bool(
        ast_info.syntax_ok
        and ast_info.safe
        and ast_info.has_manim_import
        and ast_info.scene_class
        and ast_info.has_construct
        and not ast_info.uses_camera_frame_on_3d
        and fmt >= 0.70
        and math_fidelity >= 0.30
    )

    return DeterministicScore(
        format_and_safety=fmt,
        math_and_lean_fidelity=math_fidelity,
        visual_staging_and_repair=staging_score,
        static_render_readiness=readiness,
        parse_ok=parsed.parse_ok,
        ast_safe=True,
        lean_honesty=lean_score,
        scene_class=ast_info.scene_class,
        source=parsed.source,
        eligible_for_sandbox=eligible_for_sandbox,
        details={
            "formula_score": round(formula_score, 4),
            "concept_score": round(concept_score, 4),
            "lean_score": round(lean_score, 4),
            "check_score": round(check_score, 4),
            **extra,
        },
    )
