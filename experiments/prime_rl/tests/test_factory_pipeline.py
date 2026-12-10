"""Tests for the Prime Intellect Model Factory (`prime >= 0.32.0`) closed-loop launcher."""

from __future__ import annotations

from pathlib import Path

from scripts.prime_factory_pipeline import execute_factory_command


class FakeRunner:
    def __init__(self) -> None:
        self.calls: list[list[str]] = []

    def run(self, args: list[str], *, cwd: Path) -> tuple[int, str, str]:
        del cwd
        self.calls.append(args)
        return 0, '{"status":"ok"}', ""


def test_model_factory_closed_loop_commands(tmp_path: Path) -> None:
    runner = FakeRunner()
    execute_factory_command("push-env", run_id="f1", allow_dirty=True, runner=runner, runs_dir=tmp_path)
    execute_factory_command("eval-hosted", run_id="f1", allow_dirty=True, runner=runner, runs_dir=tmp_path)
    execute_factory_command("train", run_id="f1", allow_dirty=True, runner=runner, runs_dir=tmp_path)
    execute_factory_command(
        "deploy-checkpoint",
        run_id="f1",
        allow_dirty=True,
        train_run_id="rft_abc123",
        checkpoint_step=30,
        team_id="cmxgh9r27002u5sguo86xlc7s",
        runner=runner,
        runs_dir=tmp_path,
    )
    res = execute_factory_command("upload-traces", run_id="f1", allow_dirty=True, runner=runner, runs_dir=tmp_path)

    assert runner.calls[0][:4] == ["prime", "--plain", "env", "push"]
    assert "--name" not in runner.calls[0]
    assert runner.calls[1][:6] == ["prime", "--plain", "eval", "run", "harleycooper/m2m-openai-math", "--hosted"]
    assert "--allow-sandbox-access" in runner.calls[1]
    assert "prime/harleycooper/m2m-manim:v0.19.0" in " ".join(runner.calls[1])
    assert runner.calls[2][:4] == [
        "prime",
        "--plain",
        "train",
        "configs/prime_factory/m2m-openai-math-rl-qwen3-30b-a3b-h100.toml",
    ]
    assert runner.calls[3][:9] == [
        "prime",
        "--plain",
        "train",
        "deploy",
        "rft_abc123",
        "--step",
        "30",
        "--team",
        "cmxgh9r27002u5sguo86xlc7s",
    ]
    assert runner.calls[4][:4] == ["prime", "--plain", "traces", "upload"]
    assert res["status"] == "traces_uploaded"


def test_model_factory_legacy_visual_env_override(tmp_path: Path) -> None:
    runner = FakeRunner()
    execute_factory_command(
        "eval-hosted",
        run_id="f-legacy",
        allow_dirty=True,
        env_name="m2m2-visual-improvement",
        env_path="environments/m2m2_visual_improvement",
        runner=runner,
        runs_dir=tmp_path,
    )
    assert runner.calls[0][:6] == [
        "prime",
        "--plain",
        "eval",
        "run",
        "harleycooper/m2m2-visual-improvement",
        "--hosted",
    ]


def test_model_factory_mine_traces_and_merge_flywheel(tmp_path: Path) -> None:
    runs_dir = tmp_path / "runs" / "prime" / "20261210-weak-run"
    runs_dir.mkdir(parents=True)
    (runs_dir / "rl_episode.json").write_text(
        '{"run_id":"20261210-weak-run","prompt":"Explain Hopf fibration","scene_class":"HopfScene",'
        '"code":"from manim import *\\nclass HopfScene(ThreeDScene):\\n    def construct(self): pass\\n",'
        '"scene_spec":{"objects":[{"kind":"math","text":"S^3 -> S^2"}]},'
        '"validation":{"passed":false,"errors":["missing add_fixed_in_frame_mobjects"]}}\n',
        encoding="utf-8",
    )
    env_repair = tmp_path / "environments" / "m2m_openai_math" / "m2m_openai_math" / "data" / "repair_tasks.jsonl"
    env_repair.parent.mkdir(parents=True)
    env_repair.write_text('{"task_id":"existing.row","task_mode":"repair"}\n', encoding="utf-8")

    r1 = execute_factory_command(
        "mine-traces",
        run_id="f-mine",
        allow_dirty=True,
        merge_env=True,
        runs_dir=tmp_path / "factory_runs",
        repo_root=tmp_path,
    )
    assert r1["status"] == "traces_mined"
    mined = r1["artifacts"]["mined_repair_tasks"]
    assert mined["repair_tasks_mined"] == 1
    assert mined["merge"]["merged_added"] == 1
    assert mined["merge"]["target_total_rows"] == 2

    # Second pass is idempotent (0 duplicate rows added)
    r2 = execute_factory_command(
        "mine-traces",
        run_id="f-mine-2",
        allow_dirty=True,
        merge_env=True,
        runs_dir=tmp_path / "factory_runs",
        repo_root=tmp_path,
    )
    assert r2["artifacts"]["mined_repair_tasks"]["merge"]["merged_added"] == 0
    assert r2["artifacts"]["mined_repair_tasks"]["merge"]["merged_skipped_duplicates"] == 1


def test_model_factory_openai_math_commands(tmp_path: Path) -> None:
    runner = FakeRunner()
    r_cmp = execute_factory_command(
        "compile-benchmark",
        run_id="f2",
        allow_dirty=True,
        env_name="m2m-openai-math",
        env_path="environments/m2m_openai_math",
        runner=runner,
        runs_dir=tmp_path,
    )
    r_ev = execute_factory_command(
        "eval-hosted",
        run_id="f2",
        allow_dirty=True,
        env_name="m2m-openai-math",
        env_path="environments/m2m_openai_math",
        model="qwen/qwen3.6-35b-a3b",
        runner=runner,
        runs_dir=tmp_path,
    )
    r_tr = execute_factory_command(
        "train-recipe",
        run_id="f2",
        allow_dirty=True,
        env_name="m2m-openai-math",
        env_path="environments/m2m_openai_math",
        recipe="recipe:qwen3.6-35b-a3b",
        runner=runner,
        runs_dir=tmp_path,
    )
    assert r_cmp["status"] == "benchmark_compiled"
    assert r_ev["status"] == "hosted_eval_submitted"
    assert r_tr["status"] == "training_submitted"
    assert "harleycooper/m2m-openai-math" in runner.calls[1]
    assert runner.calls[2][:5] == [
        "prime",
        "--plain",
        "train",
        "recipe:qwen3.6-35b-a3b",
        "configs/prime_factory/m2m-openai-math-rl-smoke.toml",
    ]
