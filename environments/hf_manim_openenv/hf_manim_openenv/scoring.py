"""Self-contained AST safety, anti-reward-hacking, and visual scoring for HF OpenEnv."""

from __future__ import annotations

import ast
import copy
import re
from typing import Any

ALLOWED_IMPORT_ROOTS = frozenset({"manim", "math", "numpy"})
SCENE_BASES = frozenset({"Scene", "ThreeDScene", "MovingCameraScene", "ZoomedScene", "LinearTransformationScene"})
UNSAFE_CALLS = frozenset({"__import__", "breakpoint", "compile", "eval", "exec", "input", "open"})
UNSAFE_ATTRS = frozenset({"chmod", "connect", "popen", "remove", "rename", "rmdir", "run", "socket", "system", "unlink"})

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_STRING_LITERAL_RE = re.compile(r"""(?:r?["']{1,3})([^"'\n]{2,})(?:["']{1,3})""")


def apply_merge_patch(target: Any, patch: Any) -> Any:
    if not isinstance(patch, dict):
        return copy.deepcopy(patch)
    result = copy.deepcopy(target) if isinstance(target, dict) else {}
    for key, value in patch.items():
        if value is None:
            result.pop(key, None)
        else:
            result[key] = apply_merge_patch(result.get(key), value)
    return result


def validate_manim_safety(code: str, *, scene_name: str) -> list[str]:
    errors: list[str] = []
    if not code.strip():
        return ["empty code"]
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return [f"syntax error at line {exc.lineno}: {exc.msg}"]

    found_scene = False
    is_three_d = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".", 1)[0]
                if root not in ALLOWED_IMPORT_ROOTS:
                    errors.append(f"disallowed import: {root}")
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".", 1)[0]
            if node.level or root not in ALLOWED_IMPORT_ROOTS:
                errors.append(f"disallowed import: {root or 'relative'}")
        elif isinstance(node, ast.Call):
            fn_name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            if isinstance(node.func, ast.Name) and node.func.id in UNSAFE_CALLS:
                errors.append(f"disallowed call: {node.func.id}")
            elif isinstance(node.func, ast.Attribute) and node.func.attr in UNSAFE_ATTRS:
                errors.append(f"disallowed attribute call: {node.func.attr}")
            if fn_name in {"MathTex", "Tex"}:
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                        if any(ch in arg.value for ch in ("\x07", "\x08", "\x0c", "\t")):
                            errors.append(
                                "unescaped control character in MathTex/Tex string (use raw string r'...' and escape JSON backslashes as \\\\\\\\)"
                            )
        elif isinstance(node, ast.ClassDef) and node.name == scene_name:
            found_scene = True
            for base in node.bases:
                bname = base.id if isinstance(base, ast.Name) else getattr(base, "attr", "")
                if bname == "ThreeDScene":
                    is_three_d = True
            has_construct = any(
                isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "construct"
                for item in node.body
            )
            if not has_construct:
                errors.append(f"{scene_name} missing construct(self)")

    if not found_scene:
        errors.append(f"missing scene class {scene_name}")
    if is_three_d and "self.camera.animate" in code:
        errors.append("ThreeDScene cannot use self.camera.animate; use move_camera or set_camera_orientation")
    return errors


def _extract_rendered_text_calls(code: str) -> list[str]:
    """Extract only string arguments inside Text/Tex/MathTex calls (ignores Python comments)."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    texts: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            if fn in {"Text", "Tex", "MathTex", "Title"}:
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                        texts.append(arg.value)
    return texts


def _spec_metrics(spec: dict[str, Any], code: str) -> dict[str, float]:
    """Evaluate framing, legibility, focus, and content-preservation from spec + executable calls."""
    objs = [o for o in spec.get("objects", []) if isinstance(o, dict)]
    staging = spec.get("staging", {}) if isinstance(spec.get("staging"), dict) else {}
    camera = spec.get("camera", {}) if isinstance(spec.get("camera"), dict) else {}

    # Framing: penalize off-frame x/y coordinates & high decoy count
    off_frame_pen = 0.0
    for obj in objs:
        x = abs(float(obj.get("x", 0.0) or 0.0))
        y = abs(float(obj.get("y", 0.0) or 0.0))
        if x > 5.8:
            off_frame_pen += 0.35
        if y > 3.4:
            off_frame_pen += 0.35

    # Overlap check between title and formula y coordinates
    ys = [float(o.get("y", 0.0) or 0.0) for o in objs if o.get("id") in ("title", "formula")]
    if len(ys) == 2 and abs(ys[0] - ys[1]) < 0.8:
        off_frame_pen += 0.30

    decoys = int(staging.get("simultaneous_decoys", 2) or 0)
    if decoys > 8:
        off_frame_pen += min(0.35, (decoys - 8) * 0.03)
    framing = max(0.0, min(1.0, 1.0 - off_frame_pen))

    # Legibility: font size, formula scale, clear_title_before_formula, rendered text count
    title_obj = next((o for o in objs if o.get("id") == "title"), {})
    formula_obj = next((o for o in objs if o.get("id") == "formula"), {})
    font_size = float(title_obj.get("font_size", 34) or 34)
    f_scale = float(formula_obj.get("scale", 0.9) or 0.9)
    clear_title = bool(staging.get("clear_title_before_formula", True))

    leg = 1.0
    if font_size < 22:
        leg -= 0.35
    if f_scale < 0.55:
        leg -= 0.30
    if not clear_title and "FadeOut(title)" not in code:
        leg -= 0.25
    legibility = max(0.0, min(1.0, leg))

    # Focus: zoom_scale in [0.7, 0.95] and camera center near target
    zoom = float(camera.get("zoom_scale", 0.8) or 0.8)
    cx = float(camera.get("center_x", 0.0) or 0.0)
    cy = float(camera.get("center_y", -1.6) or -1.6)
    target = next((o for o in objs if o.get("id") == "focus_target"), {"x": 0.0, "y": -1.6})
    tx = float(target.get("x", 0.0) or 0.0)
    ty = float(target.get("y", -1.6) or -1.6)
    dist = ((cx - tx) ** 2 + (cy - ty) ** 2) ** 0.5
    focus = 1.0
    if zoom >= 0.99:
        focus -= 0.35
    elif zoom < 0.55:
        focus -= 0.25
    if dist > 1.2:
        focus -= min(0.5, dist * 0.15)
    focus = max(0.0, min(1.0, focus))

    return {"framing": framing, "legibility": legibility, "focus": focus}


def score_openenv_candidate(
    *,
    baseline_spec: dict[str, Any],
    baseline_code: str,
    candidate_spec: dict[str, Any],
    candidate_code: str,
    contract: dict[str, Any],
    scene_name: str,
    scope: str,
) -> dict[str, Any]:
    """Score a candidate revision against baseline with anti-reward-hacking guards."""
    if scope == "no_change" or (candidate_code == baseline_code and candidate_spec == baseline_spec):
        return {
            "eligible": True,
            "ineligible_reason": None,
            "reward": 0.5,
            "components": {"framing": 0.5, "legibility": 0.5, "focus": 0.5, "preference": 0.5},
        }

    safety_errors = validate_manim_safety(candidate_code, scene_name=scene_name)
    if safety_errors:
        return {
            "eligible": False,
            "ineligible_reason": "; ".join(safety_errors),
            "reward": 0.0,
            "components": {"framing": 0.0, "legibility": 0.0, "focus": 0.0, "preference": 0.0},
        }

    # Check that rendered Text/Tex/MathTex calls exist (blocks comment-only blank scenes)
    rendered_strings = _extract_rendered_text_calls(candidate_code)
    if len(rendered_strings) < 2:
        return {
            "eligible": False,
            "ineligible_reason": "candidate must render both title and formula mobjects (comments do not count)",
            "reward": 0.0,
            "components": {"framing": 0.0, "legibility": 0.0, "focus": 0.0, "preference": 0.0},
        }

    # Check required formula/title tokens appear in rendered string arguments
    rendered_tokens = {
        tok
        for s in rendered_strings
        for tok in _TOKEN_RE.findall(s.lower())
        if len(tok) >= 2
    }
    req_tokens = {
        tok
        for s in (contract.get("required_concepts", []) + contract.get("required_formulas", []))
        for tok in _TOKEN_RE.findall(str(s).lower())
        if len(tok) >= 2 and tok not in {"frac", "text", "vec", "lim", "sum", "int", "cos", "sin"}
    }
    if req_tokens and not (rendered_tokens & req_tokens):
        # Also allow matching raw formula strings from baseline_spec
        base_texts = " ".join(str(o.get("text", "")) for o in baseline_spec.get("objects", []) if isinstance(o, dict))
        if not any(t in candidate_code for t in (base_texts.split()[:1] or [])):
            return {
                "eligible": False,
                "ineligible_reason": "required educational content missing from rendered mobjects",
                "reward": 0.0,
                "components": {"framing": 0.0, "legibility": 0.0, "focus": 0.0, "preference": 0.0},
            }

    # Validate baseline object IDs weren't deleted in spec
    base_ids = {str(o.get("id")) for o in baseline_spec.get("objects", []) if isinstance(o, dict) and o.get("id")}
    cand_ids = {str(o.get("id")) for o in candidate_spec.get("objects", []) if isinstance(o, dict) and o.get("id")}
    if not base_ids.issubset(cand_ids):
        return {
            "eligible": False,
            "ineligible_reason": f"deleted required objects: {sorted(base_ids - cand_ids)}",
            "reward": 0.0,
            "components": {"framing": 0.0, "legibility": 0.0, "focus": 0.0, "preference": 0.0},
        }

    base_m = _spec_metrics(baseline_spec, baseline_code)
    cand_m = _spec_metrics(candidate_spec, candidate_code)

    def _rel(c: float, b: float) -> float:
        return max(0.0, min(1.0, 0.5 + 0.5 * (c - b)))

    f_rel = _rel(cand_m["framing"], base_m["framing"])
    l_rel = _rel(cand_m["legibility"], base_m["legibility"])
    z_rel = _rel(cand_m["focus"], base_m["focus"])
    pref = max(0.0, min(1.0, (f_rel + l_rel + z_rel) / 3.0))
    total = max(0.0, min(1.0, 0.25 * f_rel + 0.25 * l_rel + 0.20 * z_rel + 0.30 * pref))

    return {
        "eligible": True,
        "ineligible_reason": None,
        "reward": round(total, 6),
        "components": {
            "framing": round(f_rel, 6),
            "legibility": round(l_rel, 6),
            "focus": round(z_rel, 6),
            "preference": round(pref, 6),
        },
    }
