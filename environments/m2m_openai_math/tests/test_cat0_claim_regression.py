"""One curated correctness regression; not a general theorem checker."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from m2m_openai_math.prompts import build_task_prompt
from m2m_openai_math.scoring import evaluate_deterministic


ORIGINAL = (
    Path(__file__).resolve().parents[3]
    / "docs/showcase/prime-rl-qwen30b-step30/f257_hyperbolic_cat0.py"
)
CORRECTED = Path(__file__).with_name("fixtures") / "cat0_corrected.py"
SCENE = "OpenAIMathF257AHyperbolicGroupWithScene"

# Grader-only evidence from the Fable review of f257 and the (2,3,7) tiling:
# https://www.math.uchicago.edu/~fcale/papers/Fricke.pdf#page=2
# This concerns the specific group's claimed action, not the open-ended
# synthesis question on the existence of other counterexamples.
CLAIM_GATE = {
    "forbidden": [
        "A Hyperbolic Group with No Geometric",
        "No proper cocompact isometric action on any",
        r"Finite } K(G,1)",
        r"Answer: } \boxed{\text{No}}",
    ],
    "required_any": [
        ["(2,3,7) triangle group"],
        ["acts properly and cocompactly by isometries"],
        ["hyperbolic plane is CAT(0)"],
        ["not a counterexample"],
    ],
}

ROW = {
    "task_id": "regression.cat0.counterexample",
    "task_mode": "synthesis",  # Judge the completed repairs, not the no-op filter.
    "family_id": "f257",
    "discipline": "Group theory",
    "title": "Audit a proposed counterexample",
    "summary": "Evaluate what the example establishes; preserve the teaching goal.",
    "lean_formalized": False,
    "recommended_scene_class": SCENE,
    "required_concepts": ["hyperbolic", "CAT(0)"],
    "claim_gate": CLAIM_GATE,
}


def case_source(variant: str) -> str:
    if variant == "corrected":
        return CORRECTED.read_text(encoding="utf-8")
    original = ORIGINAL.read_text(encoding="utf-8")
    if variant == "original":
        return original
    assert variant == "cosmetic"
    # Typography, spacing and color only. No caption arguments are changed.
    return (original.replace("font_size=42", "font_size=32")
            .replace("font_size=48", "font_size=36")
            .replace("to_edge(UP, buff=0.8)", "to_edge(UP, buff=1.25)")
            .replace("font_size=30", "font_size=26")
            .replace("color=GREEN,", 'color="#4ed6a5",')
            .replace("color=BLUE,", 'color="#74c5ff",', 1))


def completion(source: str) -> str:
    submission = {
        "schema_version": "m2m.film_submission.v1",
        "plan": {"acts": ["Example", "Conclusion"]},
        "source": source,
    }
    return f"<film_submission>{json.dumps(submission)}</film_submission>"


@pytest.mark.parametrize("variant, blocked", [
    ("original", True),
    ("cosmetic", True),
    ("corrected", False),
])
def test_cat0_claim_gate(variant: str, blocked: bool, tmp_path: Path) -> None:
    source = case_source(variant)
    payload = completion(source)
    old_row = {k: v for k, v in ROW.items() if k != "claim_gate"}
    baseline = evaluate_deterministic(payload, old_row)
    result = evaluate_deterministic(payload, ROW)
    assert baseline.eligible_for_sandbox
    assert result.parse_ok and result.ast_safe
    assert build_task_prompt(ROW) == build_task_prompt(old_row)
    if blocked:
        assert result.details["reason"] == "claim_gate_failed"
        assert "forbidden_claim:1" in result.details["claim_gate_failures"]
        assert (result.format_and_safety, result.math_and_lean_fidelity,
                result.visual_staging_and_repair, result.static_render_readiness) == (0, 0, 0, 0)
        assert not result.eligible_for_sandbox
    else:
        assert result == baseline
        assert result.eligible_for_sandbox

    if sys.platform != "win32":
        # verifiers.v1 itself imports fcntl; run this integration check in WSL
        # or Linux. No provider calls: use the local render-readiness fallback.
        from m2m_openai_math.taskset import M2MOpenAIMathConfig, M2MOpenAIMathTaskset

        path = tmp_path / "case.jsonl"
        row = dict(ROW, split="test", gold_completion=completion(case_source("corrected")))
        path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        config = M2MOpenAIMathConfig(mode="synthesis", split="test", custom_tasks_path=str(path),
                                    enable_sandbox_render=False)
        (task,) = M2MOpenAIMathTaskset(config).load()
        assert task.data.claim_gate is not None

        async def reward_parts() -> list[float]:
            trace = SimpleNamespace(id=variant, info={}, last_reply=payload)
            return [await reward(trace) for reward in (
                task.format_and_safety, task.math_and_lean_fidelity,
                task.visual_staging_and_repair, task.render_execution_and_telemetry,
            )]

        parts = asyncio.run(reward_parts())
        assert parts == [result.format_and_safety, result.math_and_lean_fidelity,
                         result.visual_staging_and_repair, result.static_render_readiness]


def test_claim_gate_catches_variable_indirection() -> None:
    """Binding a forbidden claim to a local variable before passing to Text() still fails."""
    src = (
        "from manim import *\n"
        f"class {SCENE}(ThreeDScene):\n"
        "    def construct(self):\n"
        '        self.set_camera_orientation(phi=60 * DEGREES)\n'
        '        msg = "No proper cocompact isometric action on any CAT(0) space"\n'
        '        g = Text("(2,3,7) triangle group")\n'
        '        a = Text("acts properly and cocompactly by isometries")\n'
        '        h = Text("hyperbolic plane is CAT(0)")\n'
        '        c = Text("not a counterexample")\n'
        "        bad = Text(msg)\n"
        "        self.add_fixed_in_frame_mobjects(g, a, h, c, bad)\n"
        "        self.play(Write(g), Write(bad))\n"
    )
    result = evaluate_deterministic(completion(src), ROW)
    assert result.details["reason"] == "claim_gate_failed"
    assert "forbidden_claim:1" in result.details["claim_gate_failures"]
    assert not result.eligible_for_sandbox
