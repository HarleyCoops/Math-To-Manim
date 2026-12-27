"""Render-required GRPO must not reward a static proxy, even during an outage."""

import asyncio
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
import tomllib
from m2m_openai_math import __version__, evaluation
from m2m_openai_math.prompts import build_gold_completion
from m2m_openai_math.resources import load_task_rows
from m2m_openai_math.sandbox_render import SandboxRenderResult
from m2m_openai_math.scoring import evaluate_deterministic

TASK = load_task_rows(mode="repair", split="train")[0]
GOOD = SandboxRenderResult(
    attempted=True,
    rendered=True,
    isolated=True,
    duration_seconds=6,
    visual_telemetry_score=0.8,
    combined_score=0.92,
    details={"frames_sampled": 3, "telemetry_score": 0.8},
)


@pytest.mark.parametrize(
    "changes",
    [
        {"attempted": False},
        {"isolated": False},
        {"rendered": False},
        {"duration_seconds": 0},
        {"duration_seconds": float("inf")},
        {"details": {"frames_sampled": 2, "telemetry_score": 1}},
        {"details": {"frames_sampled": 3}},
        {"infra_error": True},
        {"error": "no_frames"},
    ],
)
def test_no_partial_rewards(changes):
    det = evaluate_deterministic(build_gold_completion(TASK), TASK)
    raw = evaluation.RolloutEval(det, replace(GOOD, **changes), 0.92)
    gated = raw.require_evidence(TASK["scene_class"])
    assert gated.det.format_and_safety == gated.det.math_and_lean_fidelity == 0
    assert gated.det.visual_staging_and_repair == gated.render_reward == 0
    assert raw.det.format_and_safety > 0  # Unchanged legacy behavior.


def test_strict_recipe_grades_each_completion_once(monkeypatch):
    from m2m_openai_math.taskset import M2MOpenAIMathConfig, M2MOpenAIMathTaskset

    recipe = Path(__file__).resolve().parents[3] / "configs/prime_factory/m2m-openai-math-rl-repair-grpo.toml"
    config = tomllib.loads(recipe.read_text())["orchestrator"]
    assert config["train"]["algo"]["type"] == "grpo"
    for stage, split in [("eval", "val"), ("train", "train")]:
        options = config[stage]["source"][0]["env"]["taskset"]
        assert options.pop("id").endswith("@" + __version__)
        task = M2MOpenAIMathTaskset(M2MOpenAIMathConfig(**options)).load()[0]
        assert task.config.require_render_evidence and task.config.enable_sandbox_render
        assert task.data.split == split
    calls = []

    async def sandbox(**kwargs):
        calls.append(kwargs)
        return GOOD if len(calls) == 1 else replace(GOOD, infra_error=True)

    async def check():
        trace = SimpleNamespace(id="group1", info={}, last_reply=task.data.gold_completion)
        rewards = [
            task.format_and_safety,
            task.math_and_lean_fidelity,
            task.visual_staging_and_repair,
            task.render_execution_and_telemetry,
        ]
        parts = await asyncio.gather(*(fn(trace) for fn in rewards))
        assert min(parts) > 0 and parts[-1] == 0.92
        assert len(calls) == 1
        trace.last_reply = trace.last_reply.replace("font_size=30", "font_size=31")
        assert await asyncio.gather(*(fn(trace) for fn in rewards)) == [0, 0, 0, 0]
        assert len(calls) == 2

    monkeypatch.setattr(evaluation, "render_and_probe_in_sandbox", sandbox)
    asyncio.run(check())
