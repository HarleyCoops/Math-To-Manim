"""Tests for scripts/prime_visual_experiment.py CLI and dry-run command construction."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts.prime_visual_experiment import execute_command


class RecordingRunner:
    def __init__(self, rc: int = 0, stdout: str = "run_123\n", stderr: str = ""):
        self.calls: list[list[str]] = []
        self.rc = rc
        self.stdout = stdout
        self.stderr = stderr

    def run(self, args: list[str], *, cwd: Path) -> tuple[int, str, str]:
        del cwd
        self.calls.append(args)
        return self.rc, self.stdout, self.stderr


def test_dry_run_records_commands_without_executing(tmp_path: Path) -> None:
    runner = RecordingRunner()
    res = execute_command(
        "validate",
        run_id="dry-1",
        allow_dirty=True,
        dry_run=True,
        runner=runner,
        runs_dir=tmp_path,
    )
    assert runner.calls == []
    assert res["status"] == "validated"
    assert res["commands_executed"][0]["dry_run"] is True
    assert res["commands_executed"][0]["cmd"][:2] == ["uv", "run"]


def test_launcher_constructs_exact_prime_argument_arrays(tmp_path: Path) -> None:
    runner = RecordingRunner()
    execute_command(
        "publish-image",
        run_id="r1",
        allow_dirty=True,
        runner=runner,
        runs_dir=tmp_path,
    )
    execute_command(
        "publish-environment",
        run_id="r1",
        allow_dirty=True,
        runner=runner,
        runs_dir=tmp_path,
    )
    res = execute_command(
        "train",
        run_id="r1",
        allow_dirty=True,
        config_path="configs/rl/m2m2-visual-hierarchical-smoke.toml",
        runner=runner,
        runs_dir=tmp_path,
    )
    assert runner.calls[0][:4] == ["prime", "images", "push", "m2m2-visual-runtime:0.1.0"]
    assert runner.calls[1][:4] == ["prime", "env", "push", "--path"]
    assert runner.calls[2] == ["prime", "train", "run", "configs/rl/m2m2-visual-hierarchical-smoke.toml"]
    assert res["arms"]["D"]["prime_run_id"] == "run_123"


def test_nonzero_exit_propagates_with_redacted_secrets(tmp_path: Path) -> None:
    runner = RecordingRunner(rc=2, stdout="", stderr="auth failed api_key=leak999")
    with pytest.raises(RuntimeError, match=r"\[REDACTED\]"):
        execute_command(
            "baseline",
            run_id="fail-1",
            allow_dirty=True,
            runner=runner,
            runs_dir=tmp_path,
        )
