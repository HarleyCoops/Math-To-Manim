"""Tests for the 100% Hugging Face-silo RL ledger, TRL reward bridge, and launcher."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.hf_rl.ledger import HFArmRecord, compare_hf_arms
from experiments.hf_rl.trainer import make_openenv_reward_func, parse_action_from_completion
from hf_manim_openenv.client import ManimOpenEnvClient
from hf_manim_openenv.env import ManimVisualOpenEnv
from scripts.hf_visual_experiment import execute_command


class RecordingRunner:
    def __init__(self, rc: int = 0, stdout: str = "job_abc\n", stderr: str = ""):
        self.calls: list[list[str]] = []
        self.rc = rc
        self.stdout = stdout
        self.stderr = stderr

    def run(self, args: list[str], *, cwd: Path) -> tuple[int, str, str]:
        del cwd
        self.calls.append(args)
        return self.rc, self.stdout, self.stderr


def test_hf_reward_func_scores_tagged_completions() -> None:
    env = ManimVisualOpenEnv()
    tid = env.available_task_ids(split="train")[0]
    task = next(t for t in env.tasks if t["task_id"] == tid)

    with ManimOpenEnvClient(local_env=env) as client:
        reward_fn = make_openenv_reward_func(client=client, scope="spec_and_code", max_turns=1)
        no_change_payload = json.dumps({"scope": "no_change", "code": task["baseline_code"]})
        scores = reward_fn(
            completions=[f"<visual_revision>{no_change_payload}</visual_revision>", "not json"],
            task_id=[tid, tid],
        )
        assert scores == [0.5, 0.0]

    assert parse_action_from_completion("bad") is None


def test_hf_launcher_dry_run_and_hf_jobs_commands(tmp_path: Path) -> None:
    runner = RecordingRunner()
    res_val = execute_command(
        "validate",
        run_id="hf-dry",
        allow_dirty=True,
        dry_run=True,
        runner=runner,
        runs_dir=tmp_path,
    )
    assert runner.calls == []
    assert res_val["status"] == "validated"

    execute_command(
        "push-space",
        run_id="hf-dry",
        allow_dirty=True,
        runner=runner,
        runs_dir=tmp_path,
    )
    execute_command(
        "train",
        run_id="hf-dry",
        allow_dirty=True,
        mode="hf-jobs",
        config_path="configs/hf_rl/m2m2-hf-grpo-smoke.yaml",
        runner=runner,
        runs_dir=tmp_path,
    )
    assert runner.calls[0][:3] == ["hf", "upload", "HarleyCooper/math-to-manim-openenv"]
    assert runner.calls[1][:4] == ["hf", "jobs", "uv", "run"]

    res_eval = execute_command("eval", run_id="hf-dry", allow_dirty=True, runs_dir=tmp_path)
    assert res_eval["arms"]["baseline_no_change"]["mean_reward"] == 0.5

    comp = compare_hf_arms(
        {
            "smoke": HFArmRecord(
                arm="smoke",
                config_path="smoke.yaml",
                config_sha256="1" * 64,
                scope="spec_and_code",
                max_turns=1,
                mean_reward=0.68,
            )
        }
    )
    assert comp["best_arm"] == "smoke"


def test_hf_dataset_card_and_uniform_parquet_schemas() -> None:
    from scripts.publish_hf_dataset_cards import (
        TRACE_FEATURES,
        _build_unified_trace_rows,
        publish_tasks_repo,
        publish_traces_repo,
    )

    rows = _build_unified_trace_rows()
    assert len(rows) >= 11
    expected_cols = set(TRACE_FEATURES.keys())
    for row in rows:
        assert set(row.keys()) == expected_cols
        assert row["schema_version"] == "m2m2.hf_rl_trace.v2"
        assert isinstance(row["metadata_json"], str)

    assert publish_traces_repo(None, dry_run=True) == len(rows)  # type: ignore[arg-type]
    assert publish_tasks_repo(None, dry_run=True) == 144  # type: ignore[arg-type]
