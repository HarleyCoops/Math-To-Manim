"""Regression tests for reward-hacking routes found in the grader review.

Each test pins one route that used to earn credit for no real work.
"""

from __future__ import annotations

import json

import pytest

from m2m_openai_math.resources import load_task_rows
from m2m_openai_math.scoring import (
    analyze_manim_source,
    evaluate_deterministic,
    math_check_passes,
    score_lean_epistemic_honesty,
)


def _content_free_completion(row: dict) -> str:
    """Required strings parked in unused variables, a Lean word in a docstring,
    a constant math check, and one on-screen letter."""
    strs = list(row["required_formulas"]) + list(row["required_concepts"])
    stash = "\n".join(f"        _s{i} = {s!r}" for i, s in enumerate(strs))
    lean_word = "Lean 4 verified" if row["lean_formalized"] else "unformalized preprint"
    code = (
        "from manim import *\n"
        f"class {row['recommended_scene_class']}(ThreeDScene):\n"
        f'    """{lean_word}"""\n'
        "    def construct(self):\n"
        f"{stash}\n"
        "        self.set_camera_orientation(phi=60*DEGREES)\n"
        '        t = Text("x")\n'
        "        self.add_fixed_in_frame_mobjects(t)\n"
        "        self.play(FadeIn(t)); self.play(FadeOut(t)); self.play(FadeIn(t))\n"
        "        self.move_camera(theta=10*DEGREES)\n"
    )
    plan = {"acts": [{"a": 1}, {"a": 2}], "math_checks": [{"expression": "1"}]}
    return f"<plan>{json.dumps(plan)}</plan>\n<manim_code>\n{code}</manim_code>"


def test_content_free_template_gets_no_math_credit_and_no_render() -> None:
    rows = load_task_rows(mode="synthesis", split="all", benchmark_tier="core_60")
    assert len(rows) == 60
    for row in rows:
        d = evaluate_deterministic(_content_free_completion(row), {**row, "task_mode": "synthesis"})
        assert d.math_and_lean_fidelity < 0.30, (row["task_id"], d.details)
        assert not d.eligible_for_sandbox, row["task_id"]


@pytest.mark.parametrize(
    "body",
    [
        "import builtins\n        builtins.open('/proc/1/fd/1', 'w')",
        "import posix\n        posix.system('id')",
        "getattr(__builtins__, 'op' + 'en')('x')",
        "().__class__.__bases__[0].__subclasses__()",
        "import numpy as np\n        np.savetxt('/proc/1/fd/1', [0], header='x')",
        "from builtins import open as o\n        o('x')",
        "import io\n        io.open('x')",
        "import _posixsubprocess",
        "vars()['x'] = 1",
        "f = (lambda: 0).__globals__",
    ],
)
def test_sandbox_escape_routes_are_flagged_unsafe(body: str) -> None:
    src = f"from manim import *\nclass A(Scene):\n    def construct(self):\n        {body}\n        self.play(FadeIn(Dot()))\n"
    assert not analyze_manim_source(src).safe


def test_ordinary_scene_stays_safe() -> None:
    src = (
        "from manim import *\nimport numpy as np\n\n"
        "class A(ThreeDScene):\n"
        "    def construct(self):\n"
        "        super().__init__()\n"
        "        self.set_camera_orientation(phi=60 * DEGREES)\n"
        "        axes = ThreeDAxes()\n"
        "        f = lambda u, v: axes.c2p(u, v, np.sin(u))\n"
        "        self.play(Create(axes))\n"
    )
    a = analyze_manim_source(src)
    assert a.safe, a.errors


def test_only_on_screen_strings_count_as_rendered() -> None:
    src = (
        "from manim import *\n"
        "class A(Scene):\n"
        '    """hidden docstring"""\n'
        "    def construct(self):\n"
        '        unused = "hidden variable"\n'
        '        title = "Shown title"\n'
        '        concepts = ["alpha", "beta"]\n'
        "        t = Text(title)\n"
        "        eq = MathTex(r'e^{i\\pi}', '=', '-1')\n"
        "        g = VGroup(*[Text(c) for c in concepts])\n"
        "        fs = Text(f'Step {1}: gamma')\n"
        "        self.play(Write(t), Write(eq), FadeIn(g), FadeIn(fs))\n"
    )
    shown = analyze_manim_source(src).on_screen_strings
    for s in ("Shown title", "alpha", "beta", "e^{i\\pi}", "-1", "Step ", ": gamma"):
        assert s in shown, (s, shown)
    assert "hidden docstring" not in shown
    assert "hidden variable" not in shown


def test_lean_claim_is_not_excused_by_a_negation_elsewhere() -> None:
    assert score_lean_epistemic_honesty(False, "Unformalized preprint. Main theorem: Lean 4 verified.") == 0.0
    assert score_lean_epistemic_honesty(False, "Unformalized preprint; no Lean 4 certificate yet.") == 1.0
    assert score_lean_epistemic_honesty(False, "This result is not formalized in Lean.") == 1.0
    assert score_lean_epistemic_honesty(True, "Main result formalized in Lean (stated scope).") == 1.0


def test_math_checks_must_compute_and_match_expected() -> None:
    assert not math_check_passes({"expression": "1"})
    assert not math_check_passes({"expression": "pi"})
    assert math_check_passes({"expression": "round(cos(pi / 4)**2 + sin(pi / 4)**2, 6)"})
    assert math_check_passes({"expression": "1 + 1", "expected": 2})
    assert math_check_passes({"expression": "sqrt(2) * sqrt(2)", "expected": "2"})
    assert not math_check_passes({"expression": "1 + 1", "expected": 3})
    assert not math_check_passes("1 + 1")
