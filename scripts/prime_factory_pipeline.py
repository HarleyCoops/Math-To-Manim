"""Prime Intellect Model Factory (`prime >= 0.32.0`) closed-loop orchestrator.

Bridges:
  1. `src/prime/` (`math-to-manim-prime`) film generation + Prime Sandboxes + Prime Traces
  2. `environments/m2m2_visual_improvement` (`VisualImprovementEnv` v1 Hub package)
  3. Prime Model Factory (`prime env push`, `prime eval run --hosted`, `prime train`,
     `prime train deploy`, `prime traces upload`, and `prime factory status`)
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

REPO_ROOT = Path(__file__).resolve().parents[1]
for p in (REPO_ROOT, REPO_ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from experiments.prime_rl.ledger import git_state, redact_text, sha256_file, sha256_tree  # noqa: E402

FACTORY_COMMANDS = (
    "preflight",
    "push-env",
    "eval-hosted",
    "validate-config",
    "train",
    "deploy-checkpoint",
    "upload-traces",
    "factory-status",
)

ENV_DIR = REPO_ROOT / "environments" / "m2m2_visual_improvement"
FACTORY_RUNS_DIR = REPO_ROOT / "experiments" / "prime_rl" / "factory_runs"
DEFAULT_SMOKE_CONFIG = "configs/prime_factory/m2m2-factory-rl-smoke.toml"


class CommandRunner(Protocol):
    def run(self, args: list[str], *, cwd: Path) -> tuple[int, str, str]: ...


class SubprocessRunner:
    def run(self, args: list[str], *, cwd: Path) -> tuple[int, str, str]:
        env = {
            **os.environ,
            "PYTHONUTF8": "1",
            "PYTHONIOENCODING": "utf-8",
            "PRIME_DISABLE_VERSION_CHECK": "1",
        }
        proc = subprocess.run(
            args,
            cwd=str(cwd),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        return proc.returncode, proc.stdout.lstrip("\ufeff"), proc.stderr


def _utc_run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-prime-factory"


def _write_ledger(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def _exec(
    cmd: list[str],
    *,
    runner: CommandRunner,
    cwd: Path,
    dry_run: bool,
    ledger: dict[str, Any],
) -> tuple[int, str, str]:
    if dry_run:
        ledger["commands"].append({"cmd": cmd, "dry_run": True, "returncode": 0})
        return 0, '{"dry_run": true}', ""
    rc, out, err = runner.run(cmd, cwd=cwd)
    ledger["commands"].append(
        {
            "cmd": cmd,
            "dry_run": False,
            "returncode": rc,
            "stdout_tail": redact_text(out[-600:]),
            "stderr_tail": redact_text(err[-600:]),
        }
    )
    if rc != 0:
        raise RuntimeError(f"Model Factory command failed ({rc}): {' '.join(cmd)}\n{redact_text(err or out)}")
    return rc, out, err


def execute_factory_command(
    command: str,
    *,
    run_id: str | None = None,
    allow_dirty: bool = False,
    dry_run: bool = False,
    owner: str = "harleycooper",
    visibility: str = "PUBLIC",
    model: str = "Qwen/Qwen3-235B-A22B-Instruct-2507",
    config_path: str = DEFAULT_SMOKE_CONFIG,
    train_run_id: str | None = None,
    checkpoint_step: int = 5,
    traces_file: str = "runs/prime_factory_exports/prime_traces.jsonl",
    num_examples: int = 8,
    rollouts_per_example: int = 2,
    runner: CommandRunner | None = None,
    runs_dir: Path = FACTORY_RUNS_DIR,
    repo_root: Path = REPO_ROOT,
) -> dict[str, Any]:
    rid = run_id or _utc_run_id()
    active_runner = runner or SubprocessRunner()
    ledger_path = runs_dir / rid / "factory_manifest.json"

    if ledger_path.is_file():
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    else:
        sha, dirty = git_state(repo_root)
        if dirty and not allow_dirty:
            raise RuntimeError("dirty git worktree; pass --allow-dirty for local development")
        env_root = repo_root / "environments" / "m2m2_visual_improvement"
        ds_file = env_root / "m2m2_visual_improvement" / "data" / "tasks.jsonl"
        ledger = {
            "schema_version": "m2m2.prime_model_factory.v1",
            "run_id": rid,
            "git_sha": sha,
            "dirty": dirty,
            "environment_slug": f"{owner}/m2m2-visual-improvement",
            "environment_sha256": sha256_tree(env_root) if env_root.is_dir() else "missing",
            "dataset_sha256": sha256_file(ds_file) if ds_file.is_file() else "missing",
            "status": "initialized",
            "commands": [],
            "artifacts": {},
        }

    if command == "preflight":
        _exec(["prime", "--version"], runner=active_runner, cwd=repo_root, dry_run=dry_run, ledger=ledger)
        _exec(
            [
                "uv",
                "run",
                "--project",
                "environments/m2m2_visual_improvement",
                "--extra",
                "test",
                "pytest",
                "environments/m2m2_visual_improvement/tests",
                "-m",
                "not render",
                "-q",
            ],
            runner=active_runner,
            cwd=repo_root,
            dry_run=dry_run,
            ledger=ledger,
        )
        ledger["status"] = "preflight_passed"
        _write_ledger(ledger_path, ledger)
        return ledger

    if command == "push-env":
        cmd = [
            "prime",
            "--plain",
            "env",
            "push",
            "--path",
            "environments/m2m2_visual_improvement",
            "--visibility",
            visibility,
            "--auto-bump",
        ]
        _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, ledger=ledger)
        ledger["status"] = "env_pushed"
        ledger["artifacts"]["env_push_output"] = redact_text(out.strip()[-400:])
        _write_ledger(ledger_path, ledger)
        return ledger

    if command == "eval-hosted":
        env_args = json.dumps(
            {
                "split": "validation",
                "scope": "spec_and_code",
                "render_backend": "prime_sandbox",
                "judge_model": "typesafe-ai/jev",
            }
        )
        cmd = [
            "prime",
            "--plain",
            "eval",
            "run",
            f"{owner}/m2m2-visual-improvement",
            "--hosted",
            "--allow-sandbox-access",
            "-m",
            model,
            "-n",
            str(num_examples),
            "-r",
            str(rollouts_per_example),
            "-a",
            env_args,
        ]
        _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, ledger=ledger)
        ledger["status"] = "hosted_eval_submitted"
        ledger["artifacts"]["hosted_eval"] = redact_text(out.strip()[-400:])
        _write_ledger(ledger_path, ledger)
        return ledger

    if command == "validate-config":
        cmd = ["prime", "--plain", "train", "validate", config_path, "--output", "json"]
        _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, ledger=ledger)
        ledger["status"] = "config_validated"
        ledger["artifacts"]["validated_config"] = config_path
        ledger["artifacts"]["validation_output"] = redact_text(out.strip()[-400:])
        _write_ledger(ledger_path, ledger)
        return ledger

    if command == "train":
        cmd = ["prime", "--plain", "train", config_path, "--yes", "--output", "json"]
        _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, ledger=ledger)
        ledger["status"] = "training_submitted"
        ledger["artifacts"]["train_config"] = config_path
        ledger["artifacts"]["train_response"] = redact_text(out.strip()[-500:])
        _write_ledger(ledger_path, ledger)
        return ledger

    if command == "deploy-checkpoint":
        if not train_run_id:
            raise ValueError("--train-run-id is required for deploy-checkpoint")
        cmd = [
            "prime",
            "--plain",
            "train",
            "deploy",
            train_run_id,
            "--step",
            str(checkpoint_step),
            "--wait",
            "--output",
            "json",
        ]
        _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, ledger=ledger)
        ledger["status"] = "checkpoint_deployed"
        ledger["artifacts"]["deployment"] = redact_text(out.strip()[-500:])
        _write_ledger(ledger_path, ledger)
        return ledger

    if command == "upload-traces":
        cmd = [
            "prime",
            "--plain",
            "traces",
            "upload",
            traces_file,
            "-c",
            "source=math_to_manim_factory",
            "--output",
            "json",
        ]
        _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, ledger=ledger)
        ledger["status"] = "traces_uploaded"
        ledger["artifacts"]["traces_receipt"] = redact_text(out.strip()[-500:])
        _write_ledger(ledger_path, ledger)
        return ledger

    if command == "factory-status":
        _, out, _ = _exec(
            ["prime", "--plain", "factory", "status"],
            runner=active_runner,
            cwd=repo_root,
            dry_run=dry_run,
            ledger=ledger,
        )
        ledger["status"] = "factory_inspected"
        ledger["artifacts"]["factory_status"] = redact_text(out.strip()[-500:])
        _write_ledger(ledger_path, ledger)
        return ledger

    raise ValueError(f"unknown command: {command}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Prime Intellect Model Factory closed-loop orchestrator (`prime >= 0.32.0`)")
    p.add_argument("command", choices=list(FACTORY_COMMANDS))
    p.add_argument("--run-id", default=None)
    p.add_argument("--allow-dirty", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--owner", default="harleycooper")
    p.add_argument("--visibility", default="PUBLIC", choices=["PUBLIC", "PRIVATE"])
    p.add_argument("--model", default="Qwen/Qwen3-235B-A22B-Instruct-2507")
    p.add_argument("--config", dest="config_path", default=DEFAULT_SMOKE_CONFIG)
    p.add_argument("--train-run-id", default=None)
    p.add_argument("--step", dest="checkpoint_step", type=int, default=5)
    p.add_argument("--traces-file", default="runs/prime_factory_exports/prime_traces.jsonl")
    p.add_argument("--num-examples", type=int, default=8)
    p.add_argument("--rollouts-per-example", type=int, default=2)
    return p


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    res = execute_factory_command(
        args.command,
        run_id=args.run_id,
        allow_dirty=args.allow_dirty,
        dry_run=args.dry_run,
        owner=args.owner,
        visibility=args.visibility,
        model=args.model,
        config_path=args.config_path,
        train_run_id=args.train_run_id,
        checkpoint_step=args.checkpoint_step,
        traces_file=args.traces_file,
        num_examples=args.num_examples,
        rollouts_per_example=args.rollouts_per_example,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
