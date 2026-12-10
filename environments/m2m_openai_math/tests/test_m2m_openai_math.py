"""Offline unit, calibration, anti-reward-hacking, and sandbox-runner tests for `m2m-openai-math`."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from m2m_openai_math import __all__ as PKG_EXPORTS
from m2m_openai_math.prompts import build_gold_completion, build_system_prompt, build_task_prompt
from m2m_openai_math.resources import load_benchmark_manifest, load_task_rows
from m2m_openai_math.sandbox_render import parse_probe_stdout, render_and_probe_in_sandbox
from m2m_openai_math.scoring import evaluate_deterministic, safe_verify_math, score_lean_epistemic_honesty


def test_single_taskset_export_contract() -> None:
    assert PKG_EXPORTS == ["M2MOpenAIMathTaskset"]


def test_benchmark_splits_and_zero_family_leakage() -> None:
    manifest = load_benchmark_manifest()
    assert manifest["total_families"] == 376
    assert len(manifest["disciplines"]) == 17
    assert manifest["total_lean_formalized_families"] >= 100

    all_rows = load_task_rows(mode="synthesis", split="all", benchmark_tier="all_376")
    assert len(all_rows) == 376

    by_split = {sp: {r["family_id"] for r in all_rows if r["split"] == sp} for sp in ("train", "val", "test")}
    assert by_split["train"].isdisjoint(by_split["val"])
    assert by_split["train"].isdisjoint(by_split["test"])
    assert by_split["val"].isdisjoint(by_split["test"])

    core_train = load_task_rows(mode="synthesis", split="train", benchmark_tier="core_60")
    core_val = load_task_rows(mode="synthesis", split="val", benchmark_tier="core_60")
    core_test = load_task_rows(mode="synthesis", split="test", benchmark_tier="core_60")
    assert (len(core_train), len(core_val), len(core_test)) == (40, 10, 10)

    rep_all = load_task_rows(mode="repair", split="all", benchmark_tier="core_60")
    assert len(rep_all) == 36
    assert len(load_task_rows(mode="unified", split="val", benchmark_tier="core_60")) == 16


def test_gold_vs_empty_and_anti_noop_calibration_across_core_and_repair() -> None:
    rows = load_task_rows(mode="unified", split="all", benchmark_tier="core_60")
    assert len(rows) == 96

    for row in rows:
        prompt = build_task_prompt(row)
        assert row["task_id"] in prompt
        gold = build_gold_completion(row)
        g = evaluate_deterministic(gold, row)
        e = evaluate_deterministic("", row)

        gold_total = (
            0.20 * g.format_and_safety
            + 0.25 * g.math_and_lean_fidelity
            + 0.20 * g.visual_staging_and_repair
            + 0.35 * g.static_render_readiness
        )
        assert g.parse_ok, f"gold failed parse on {row['task_id']}"
        assert g.ast_safe, f"gold failed ast on {row['task_id']}"
        assert g.eligible_for_sandbox, f"gold gated out of sandbox on {row['task_id']}"
        assert gold_total >= 0.85, f"gold score {gold_total} < 0.85 on {row['task_id']}: {g}"
        assert e.format_and_safety == 0.0 and e.math_and_lean_fidelity == 0.0

        if row["task_mode"] == "repair":
            noop_json = json.dumps(
                {
                    "schema_version": "m2m2.visual_revision.v1",
                    "scope": "spec_and_code",
                    "scene_spec_patch": {},
                    "code": row["baseline_code"],
                    "rationale": "no change",
                }
            )
            noop = evaluate_deterministic(f"<visual_revision>{noop_json}</visual_revision>", row)
            assert noop.visual_staging_and_repair == 0.0
            assert not noop.eligible_for_sandbox


def test_anti_reward_hacking_forbidden_import_and_lean_overclaim() -> None:
    row = load_task_rows(mode="synthesis", split="val", benchmark_tier="core_60")[0]
    bad_code = (
        "import os\nfrom manim import *\n"
        f"class {row['recommended_scene_class']}(ThreeDScene):\n"
        "    def construct(self):\n"
        "        os.system('echo pwn')\n"
    )
    bad_payload = json.dumps({"schema_version": "m2m.film_submission.v1", "plan": {"title": "x"}, "source": bad_code})
    res = evaluate_deterministic(f"<film_submission>{bad_payload}</film_submission>", row)
    assert not res.ast_safe
    assert not res.eligible_for_sandbox

    # Lean epistemic honesty: false Lean claim on unformalized family must score 0.0
    assert score_lean_epistemic_honesty(False, "This theorem is formally verified in Lean 4.") == 0.0
    assert score_lean_epistemic_honesty(False, "Unformalized openai/math preprint pending peer review.") == 1.0
    assert score_lean_epistemic_honesty(True, "Main result has a Lean 4 formalization in openai/math.") == 1.0


def test_safe_verify_math_evaluator() -> None:
    ok, val = safe_verify_math("round(-8 * sqrt(2) * pi, 4)")
    assert ok and abs(val - (-35.5431)) < 1e-3
    bad, _ = safe_verify_math("__import__('os').system('ls')")
    assert not bad


def test_single_sandbox_runner_executes_once_and_cleans_up() -> None:
    events: list[str] = []

    class FakeAsyncSandboxClient:
        async def create(self, req):
            events.append("create")
            return {"id": "sbx-m2m-1"}

        async def wait_for_creation(self, sid: str, max_attempts: int = 35):
            events.append(f"wait:{sid}")

        async def execute_command(self, sid: str, command: str, working_dir: str | None = None, timeout: int | None = None):
            assert "/tmp/m2m_work/m2m_probe.py" in command
            assert "Demo" in command
            nonce = command.split("M2M_PROBE_NONCE=", 1)[1].split()[0]
            events.append("exec:atomic_probe")

            class R:
                exit_code = 0
                stderr = ""
                stdout = (
                    "M2M_SANDBOX_EUID=0\n"
                    f'<<<M2M_PROBE_JSON:{nonce}>>>{{"rendered": true, "isolated": true, "duration_seconds": 7.5, '
                    '"frames_sampled": 3, "non_blank": 1.0, "margin_safety": 0.95, '
                    '"contrast": 0.9, "temporal_motion": 0.85, "telemetry_score": 0.92}<<<END_M2M_PROBE_JSON>>>'
                )

            return R()

        async def delete(self, sid: str):
            events.append(f"delete:{sid}")

    res = asyncio.run(
        render_and_probe_in_sandbox(
            source_code="from manim import *\nclass Demo(ThreeDScene):\n    def construct(self): self.wait(1)\n",
            scene_class="Demo",
            sandbox_client=FakeAsyncSandboxClient(),
        )
    )
    assert res.rendered
    assert res.duration_seconds == 7.5
    assert abs(res.visual_telemetry_score - 0.92) < 1e-6
    assert abs(res.combined_score - (0.60 + 0.40 * 0.92)) < 1e-4
    assert events == ["create", "wait:sbx-m2m-1", "exec:atomic_probe", "delete:sbx-m2m-1"]
    assert parse_probe_stdout("bad output", "abc") is None
    assert "SYNTHESIS" in build_system_prompt("unified")
