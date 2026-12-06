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
        checkpoint_step=10,
        runner=runner,
        runs_dir=tmp_path,
    )
    res = execute_factory_command("upload-traces", run_id="f1", allow_dirty=True, runner=runner, runs_dir=tmp_path)

    assert runner.calls[0][:4] == ["prime", "--plain", "env", "push"]
    assert "--name" not in runner.calls[0]
    assert runner.calls[1][:6] == ["prime", "--plain", "eval", "run", "harleycooper/m2m2-visual-improvement", "--hosted"]
    assert "--allow-sandbox-access" in runner.calls[1]
    assert runner.calls[2][:3] == ["prime", "--plain", "train"]
    assert runner.calls[3][:5] == ["prime", "--plain", "train", "deploy", "rft_abc123"]
    assert runner.calls[4][:4] == ["prime", "--plain", "traces", "upload"]
    assert res["status"] == "traces_uploaded"
