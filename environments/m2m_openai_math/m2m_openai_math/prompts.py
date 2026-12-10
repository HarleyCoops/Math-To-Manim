"""System & task prompt builders and gold reference completions for `m2m-openai-math` (v0.2.0)."""

from __future__ import annotations

import json
import re
from typing import Any

_SHARED_MANIM_RULES = """MANDATORY MANIM & EPISTEMIC RULES:
- DO NOT call any tools or bash commands. Output your complete answer directly in your first reply.
- Use ONLY `from manim import *` (plus optional `import numpy as np` or `import math`).
- NEVER import `os`, `sys`, `subprocess`, `pathlib`, `socket`, `urllib`, `requests`, or call `open`/`eval`/`exec`.
- Subclass `ThreeDScene` and implement `def construct(self):`.
- Use `self.set_camera_orientation(...)` and `self.move_camera(...)` (or `self.begin_ambient_camera_rotation(...)`). NEVER use `self.camera.frame` on a `ThreeDScene`.
- Pin ALL 2D HUD mobjects (`Text`, `Tex`, `MathTex` titles/captions/formulas) with `self.add_fixed_in_frame_mobjects(...)`.
- Keep all text/formulas inside safe margins (`|x| <= 5.5`, `|y| <= 3.3`), readable (`font_size >= 22`, `.scale(...) >= 0.55`), and clear previous act overlays with `FadeOut` so text never overlaps.
- Keep `MathTex(r"...")` strings valid standard LaTeX (always use raw Python strings `r"..."`).
- Keep total animation runtime concise (6–16 seconds of Manim animations) so it renders cleanly at `-ql`.
- Lean 4 Epistemic Honesty:
  * If `lean_formalized: true`, state clearly that the main result has an accompanying Lean 4 formalization in `openai/math` (noting stated scope/axioms).
  * If `lean_formalized: false`, explicitly label it as an **unformalized preprint** in `openai/math` (pending formalization/peer review) and NEVER claim it is Lean-verified."""

SYNTHESIS_SYSTEM_PROMPT = (
    "You are a mathematical film director and Manim Community v0.19.0 engineer for Math-To-Manim.\n"
    "Transform the given `openai/math` research result family into a self-contained, mathematically faithful, "
    "visually legible 3D Manim film (`ThreeDScene`).\n\n"
    "REQUIRED OUTPUT FORMAT (two XML blocks, raw Python inside <manim_code> with NO JSON escaping):\n"
    "<plan>\n"
    '{"schema_version": "m2m.film_submission.v1", "title": "...", "core_thesis": "...", '
    '"verification_status": "...", "acts": [{"act": 1, "title": "...", "goal": "..."}, '
    '{"act": 2, "title": "...", "goal": "..."}], "math_checks": [{"label": "...", "expression": "round(1+1, 4)"}], '
    '"scene_class": "<RecommendedSceneClass>"}\n'
    "</plan>\n"
    "<manim_code>\n"
    "from manim import *\n\n"
    "class <RecommendedSceneClass>(ThreeDScene):\n"
    "    def construct(self):\n"
    "        ...\n"
    "</manim_code>\n\n"
    + _SHARED_MANIM_RULES
)

REPAIR_SYSTEM_PROMPT = (
    "You are a mathematical animation visual director for Math-To-Manim.\n"
    "Fix the documented visual/3D-HUD/staging defect in the given `openai/math` baseline Manim scene while "
    "preserving the exact `scene_class`, required mathematical concepts, required formulas, and Lean epistemic badge.\n\n"
    "REQUIRED OUTPUT FORMAT (two XML blocks, raw Python inside <manim_code> with NO JSON escaping):\n"
    "<revision_meta>\n"
    '{"schema_version": "m2m2.visual_revision.v1", "scope": "spec_and_code", '
    '"scene_spec_patch": {"staging": {...}, "objects": [...], "camera": {...}}, '
    '"rationale": "Concise explanation of the exact visual fix."}\n'
    "</revision_meta>\n"
    "<manim_code>\n"
    "from manim import *\n\n"
    "class <SceneClass>(ThreeDScene):\n"
    "    def construct(self):\n"
    "        ...\n"
    "</manim_code>\n\n"
    "Never return an unchanged baseline (no-op scores 0.0).\n\n"
    + _SHARED_MANIM_RULES
)

UNIFIED_SYSTEM_PROMPT = (
    "You are a Math-To-Manim Prime Model Factory specialist working on the `openai/math` research catalog.\n"
    "DO NOT call any tools or bash commands. Respond directly in your first turn using the exact XML blocks below:\n\n"
    "1) For `TASK MODE: SYNTHESIS`, output:\n"
    "<plan>\n"
    '{"schema_version": "m2m.film_submission.v1", "title": "...", "core_thesis": "...", '
    '"verification_status": "...", "acts": [{"act": 1, "title": "...", "goal": "..."}, '
    '{"act": 2, "title": "...", "goal": "..."}], "math_checks": [{"label": "...", "expression": "round(1+1, 4)"}], '
    '"scene_class": "<RecommendedSceneClass>"}\n'
    "</plan>\n"
    "<manim_code>\n"
    "from manim import *\n\n"
    "class <RecommendedSceneClass>(ThreeDScene):\n"
    "    def construct(self):\n"
    "        ...\n"
    "</manim_code>\n\n"
    "2) For `TASK MODE: REPAIR`, output:\n"
    "<revision_meta>\n"
    '{"schema_version": "m2m2.visual_revision.v1", "scope": "spec_and_code", '
    '"scene_spec_patch": {"staging": {...}, "objects": [...], "camera": {...}}, '
    '"rationale": "Concise explanation of the visual fix."}\n'
    "</revision_meta>\n"
    "<manim_code>\n"
    "from manim import *\n\n"
    "class <SceneClass>(ThreeDScene):\n"
    "    def construct(self):\n"
    "        ...\n"
    "</manim_code>\n\n"
    + _SHARED_MANIM_RULES
)


def build_system_prompt(mode: str = "unified") -> str:
    if mode == "synthesis":
        return SYNTHESIS_SYSTEM_PROMPT
    if mode == "repair":
        return REPAIR_SYSTEM_PROMPT
    return UNIFIED_SYSTEM_PROMPT


def build_task_prompt(row: dict[str, Any]) -> str:
    task_mode = row.get("task_mode", "synthesis")
    if task_mode == "repair":
        return (
            f"TASK MODE: REPAIR (`{row['task_id']}`)\n"
            f"OpenAI/Math Family {row['family_id']} — {row['discipline']}\n"
            f"Title: {row['title']}\n"
            f"Lean 4 Formalized: {row['lean_formalized']}\n"
            f"Required Concepts: {', '.join(row.get('required_concepts') or [])}\n"
            f"Required Formulas: {', '.join(row.get('required_formulas') or [])}\n"
            f"Scene Class: {row['scene_class']}\n"
            f"Defect Family: {row['defect_family']} ({row['mutation_id']})\n"
            f"Defect Description: {row['defect_description']}\n\n"
            f"Baseline scene_spec:\n```json\n{json.dumps(row['baseline_scene_spec'], indent=2)}\n```\n\n"
            f"Baseline Manim code:\n```python\n{row['baseline_code']}\n```\n\n"
            "Respond directly (no tool calls) with `<revision_meta>{...}</revision_meta>` followed by "
            "`<manim_code>...complete repaired Python file...</manim_code>`."
        )

    abstract = str(row.get("primary_abstract") or "").strip()
    if len(abstract) > 950:
        abstract = abstract[:947].rstrip() + "..."
    formulas = row.get("required_formulas") or []
    concepts = row.get("required_concepts") or []

    return (
        f"TASK MODE: SYNTHESIS (`{row['task_id']}`)\n"
        f"OpenAI/Math Family {row['family_id']} — Discipline: {row['discipline']}\n"
        f"Title: {row['title']}\n"
        f"Lean 4 Formalized: {row['lean_formalized']}\n"
        f"Epistemic Requirement: {row.get('lean_epistemic_status', '')}\n"
        f"Recommended Scene Class: {row['recommended_scene_class']}\n"
        f"Key Concepts to ground visually: {', '.join(concepts)}\n"
        f"Key Formulas from manuscript: {', '.join(formulas) if formulas else '(extract core theorem equation cleanly)'}\n\n"
        f"Result Summary:\n{row['summary']}\n\n"
        + (f"Primary Manuscript Abstract:\n{abstract}\n\n" if abstract else "")
        + "Respond directly (no tool calls) with `<plan>{...}</plan>` followed by "
        "`<manim_code>...complete renderable ThreeDScene Python file...</manim_code>`."
    )


def _safe_tex_formula(raw: str) -> str:
    """Make a minimal pdflatex-safe MathTex formula string for deterministic gold validation."""
    cleaned = re.sub(r"[^A-Za-z0-9\\_\^\{\}\(\)\[\]=+\-*/.,:<>| ]", "", raw).strip()
    if not cleaned or len(cleaned) > 72:
        return r"f(x) = \sum_{n=1}^{\infty} a_n x^n"
    diff = cleaned.count("{") - cleaned.count("}")
    if diff > 0:
        cleaned += "}" * diff
    elif diff < 0:
        cleaned = ("{" * (-diff)) + cleaned
    return cleaned


def build_gold_completion(row: dict[str, Any]) -> str:
    """Build a deterministic gold completion for model-free `vf-validate` sanity checks."""
    task_mode = row.get("task_mode", "synthesis")
    title = str(row.get("title", "OpenAI Math Result")).replace("'", "").replace("\\", "")[:58]
    formulas = list(row.get("required_formulas") or [])
    primary_formula = _safe_tex_formula(formulas[0]) if formulas else r"f(x) = \sum_{n=1}^{\infty} a_n x^n"
    concepts = list(row.get("required_concepts") or ["theorem"])
    concept_line = " | ".join(concepts[:4]).replace("'", "")
    lean_flag = bool(row.get("lean_formalized"))
    epistemic_badge = (
        "Lean 4 main result formalized in openai/math (stated scope)"
        if lean_flag
        else "Unformalized openai/math preprint (pending formalization and peer review)"
    )

    if task_mode == "repair":
        scene_cls = str(row["scene_class"])
        base_objs = (row.get("baseline_scene_spec") or {}).get("objects") or []
        base_formula = primary_formula
        base_title = title
        base_badge = epistemic_badge
        for obj in base_objs:
            if isinstance(obj, dict):
                if obj.get("id") == "formula" and obj.get("text"):
                    base_formula = str(obj["text"])
                elif obj.get("id") == "title" and obj.get("text"):
                    base_title = str(obj["text"])
                elif obj.get("id") == "lean_badge" and obj.get("text"):
                    base_badge = str(obj["text"])

        code = (
            "from manim import *\n\n"
            f"class {scene_cls}(ThreeDScene):\n"
            "    def construct(self):\n"
            "        self.camera.background_color = '#0b0e14'\n"
            "        self.set_camera_orientation(phi=62 * DEGREES, theta=-45 * DEGREES)\n"
            f"        title = Text('{base_title}', font_size=30, color='#faf9f5').move_to(UP * 3.1)\n"
            f"        formula = MathTex(r'{base_formula}', color='#38bdf8').scale(0.9).move_to(UP * 2.1)\n"
            f"        badge = Text('{base_badge}', font_size=20, color='#94a3b8').to_edge(DOWN, buff=0.35)\n"
            "        self.add_fixed_in_frame_mobjects(title, formula, badge)\n"
            "        surface = Torus(major_radius=1.15, minor_radius=0.18).set_color('#38bdf8')\n"
            "        accent = Sphere(radius=0.32).set_color('#f97316').shift(RIGHT * 1.15)\n"
            "        self.play(Write(title), run_time=0.9)\n"
            "        self.play(FadeOut(title), run_time=0.4)\n"
            "        self.play(Write(formula), FadeIn(badge), Create(surface), FadeIn(accent), run_time=1.4)\n"
            "        self.move_camera(phi=56 * DEGREES, theta=-15 * DEGREES, run_time=1.5)\n"
            "        self.wait(0.8)\n"
        )
        meta = {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "spec_and_code",
            "scene_spec_patch": {
                "objects": [
                    {"id": "title", "kind": "text", "text": base_title, "x": 0.0, "y": 3.1, "font_size": 30, "fixed_in_frame": True},
                    {"id": "formula", "kind": "math", "text": base_formula, "x": 0.0, "y": 2.1, "font_size": 34, "scale": 0.9, "fixed_in_frame": True},
                    {"id": "lean_badge", "kind": "text", "text": base_badge, "x": 0.0, "y": -3.2, "font_size": 20, "fixed_in_frame": True},
                    {"id": "focus_surface", "kind": "surface", "radius": 1.15, "x": 0.0, "y": -0.2},
                ],
                "staging": {"clear_title_before_formula": True, "fixed_in_frame_hud": True},
                "camera": {"phi_deg": 62.0, "theta_deg": -45.0, "move_to_theta_deg": -15.0},
            },
            "rationale": f"Fixed {row.get('defect_family', 'visual defect')} with safe framing, fixed-in-frame HUD, FadeOut transition, and 3D camera motion.",
        }
        return f"<revision_meta>\n{json.dumps(meta, indent=2)}\n</revision_meta>\n<manim_code>\n{code}</manim_code>"

    scene_cls = str(row["recommended_scene_class"])
    extra_formula_lines = ""
    if len(formulas) >= 2:
        f2 = _safe_tex_formula(formulas[1])
        extra_formula_lines = (
            f"        formula2 = MathTex(r'{f2}', color='#f97316').scale(0.8).move_to(UP * 1.1)\n"
            "        self.add_fixed_in_frame_mobjects(formula2)\n"
            "        self.play(Transform(formula, formula2), run_time=0.8)\n"
        )

    code = (
        "from manim import *\n"
        "import numpy as np\n\n"
        f"class {scene_cls}(ThreeDScene):\n"
        "    def construct(self):\n"
        "        self.camera.background_color = '#0b0e14'\n"
        "        self.set_camera_orientation(phi=64 * DEGREES, theta=-45 * DEGREES)\n"
        f"        title = Text('{title}', font_size=30, color='#faf9f5').to_edge(UP, buff=0.4)\n"
        f"        concepts = Text('{concept_line}', font_size=22, color='#94a3b8').next_to(title, DOWN, buff=0.25)\n"
        f"        badge = Text('{epistemic_badge}', font_size=20, color='#38bdf8').to_edge(DOWN, buff=0.35)\n"
        "        self.add_fixed_in_frame_mobjects(title, concepts, badge)\n"
        "        axes = ThreeDAxes(x_range=[-3, 3, 1], y_range=[-3, 3, 1], z_range=[-2, 2, 1])\n"
        "        surf = Surface(\n"
        "            lambda u, v: axes.c2p(u, v, 0.55 * np.sin(u) * np.cos(v)),\n"
        "            u_range=[-2.2, 2.2], v_range=[-2.2, 2.2], resolution=(12, 12)\n"
        "        ).set_color('#38bdf8')\n"
        "        self.play(Write(title), FadeIn(concepts), FadeIn(badge), Create(axes), run_time=1.0)\n"
        "        self.play(FadeOut(concepts), Create(surf), run_time=1.1)\n"
        f"        formula = MathTex(r'{primary_formula}', color='#faf9f5').scale(0.85).move_to(UP * 2.15)\n"
        "        self.add_fixed_in_frame_mobjects(formula)\n"
        "        self.play(Write(formula), run_time=1.0)\n"
        f"{extra_formula_lines}"
        "        self.move_camera(phi=56 * DEGREES, theta=-10 * DEGREES, run_time=1.4)\n"
        "        self.play(FadeOut(title), FadeOut(formula), run_time=0.6)\n"
        "        self.wait(0.6)\n"
    )
    plan = {
        "schema_version": "m2m.film_submission.v1",
        "title": row["title"],
        "core_thesis": row["summary"],
        "verification_status": epistemic_badge,
        "acts": [
            {"act": 1, "title": "Theorem & Domain Setup", "goal": f"Introduce {', '.join(concepts[:3])} in {row['discipline']}"},
            {"act": 2, "title": "Core Mathematical Relation", "goal": f"Visualize {primary_formula} with 3D camera sweep"},
            {"act": 3, "title": "Epistemic Scope & Synthesis", "goal": epistemic_badge},
        ],
        "math_checks": [
            {"label": "unit_circle_identity", "expression": "round(cos(pi / 4)**2 + sin(pi / 4)**2, 6)"},
        ],
        "scene_class": scene_cls,
    }
    return f"<plan>\n{json.dumps(plan, indent=2)}\n</plan>\n<manim_code>\n{code}</manim_code>"
