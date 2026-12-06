"""100% Hugging Face-silo Visual-Improvement RL launcher.

Commands:
    prepare | validate | push-dataset | push-space | eval | train | compare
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
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
OPENENV_PKG_DIR = REPO_ROOT / "environments" / "hf_manim_openenv"
if str(OPENENV_PKG_DIR) not in sys.path:
    sys.path.insert(0, str(OPENENV_PKG_DIR))

from experiments.hf_rl.ledger import (  # noqa: E402
    HFArmRecord,
    HFExperimentManifest,
    compare_hf_arms,
    git_state,
    redact_text,
    sha256_file,
    write_hf_manifest_atomic,
)
from experiments.hf_rl.trainer import load_yaml_config, run_trl_grpo  # noqa: E402
from hf_manim_openenv.env import ManimVisualOpenEnv  # noqa: E402
from hf_manim_openenv.models import ManimVisualAction  # noqa: E402

COMMANDS = ("prepare", "validate", "push-dataset", "push-space", "eval", "train", "compare")
RUNS_DIR = REPO_ROOT / "experiments" / "hf_rl" / "runs"
CONFIG_FILES = (
    REPO_ROOT / "configs" / "hf_rl" / "m2m2-hf-grpo-smoke.yaml",
    REPO_ROOT / "configs" / "hf_rl" / "m2m2-hf-grpo-code-only.yaml",
    REPO_ROOT / "configs" / "hf_rl" / "m2m2-hf-grpo-hierarchical.yaml",
    REPO_ROOT / "configs" / "hf_rl" / "m2m2-hf-grpo-multiturn.yaml",
)


class CommandRunner(Protocol):
    def run(self, args: list[str], *, cwd: Path) -> tuple[int, str, str]: ...


class SubprocessCommandRunner:
    def run(self, args: list[str], *, cwd: Path) -> tuple[int, str, str]:
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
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
        return proc.returncode, proc.stdout, proc.stderr


def _default_run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-hf-visual"


def _load_or_init_manifest(
    *,
    run_id: str,
    allow_dirty: bool,
    runs_dir: Path,
    repo_root: Path,
) -> HFExperimentManifest:
    mf = runs_dir / run_id / "manifest.json"
    if mf.is_file():
        return HFExperimentManifest.model_validate_json(mf.read_text(encoding="utf-8"))

    sha, dirty = git_state(repo_root)
    if dirty and not allow_dirty:
        raise RuntimeError("refusing publishable HF experiment from dirty git worktree (pass --allow-dirty for local dev)")

    ds_path = repo_root / "environments" / "hf_manim_openenv" / "hf_manim_openenv" / "data" / "tasks.jsonl"
    ds_sha = sha256_file(ds_path) if ds_path.is_file() else "missing"
    cfg_digests = {
        cfg.relative_to(repo_root).as_posix(): sha256_file(cfg)
        for cfg in CONFIG_FILES
        if cfg.is_file()
    }
    return HFExperimentManifest(
        run_id=run_id,
        git_sha=sha,
        dirty=dirty,
        publishable=not dirty,
        dataset_sha256=ds_sha,
        config_digests=cfg_digests,
    )


def _exec(
    cmd: list[str],
    *,
    runner: CommandRunner,
    cwd: Path,
    dry_run: bool,
    manifest: HFExperimentManifest,
) -> tuple[int, str, str]:
    if dry_run:
        manifest.commands_executed.append({"cmd": cmd, "dry_run": True, "returncode": 0})
        return 0, "[dry-run]", ""
    rc, out, err = runner.run(cmd, cwd=cwd)
    manifest.commands_executed.append(
        {
            "cmd": cmd,
            "dry_run": False,
            "returncode": rc,
            "stdout_tail": redact_text(out[-500:]),
            "stderr_tail": redact_text(err[-500:]),
        }
    )
    if rc != 0:
        raise RuntimeError(f"command failed ({rc}): {' '.join(cmd)}\n{redact_text(err or out)}")
    return rc, out, err


def execute_command(
    command: str,
    *,
    run_id: str | None = None,
    allow_dirty: bool = False,
    dry_run: bool = False,
    config_path: str | None = None,
    mode: str = "local",
    namespace: str = "HarleyCooper",
    runner: CommandRunner | None = None,
    runs_dir: Path = RUNS_DIR,
    repo_root: Path = REPO_ROOT,
) -> dict[str, Any]:
    rid = run_id or _default_run_id()
    active_runner = runner or SubprocessCommandRunner()
    manifest = _load_or_init_manifest(
        run_id=rid,
        allow_dirty=allow_dirty,
        runs_dir=runs_dir,
        repo_root=repo_root,
    )
    mf = runs_dir / rid / "manifest.json"

    if command == "prepare":
        manifest.status = "prepared"
        write_hf_manifest_atomic(mf, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "validate":
        cmd = [
            sys.executable,
            "-m",
            "pytest",
            "environments/hf_manim_openenv/tests",
            "experiments/hf_rl/tests",
            "-q",
        ]
        _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
        manifest.status = "validated"
        write_hf_manifest_atomic(mf, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "push-dataset":
        cmd = [
            "hf",
            "upload",
            f"{namespace}/math-to-manim-neon-rl",
            "environments/hf_manim_openenv/hf_manim_openenv/data",
            "--repo-type",
            "dataset",
        ]
        _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
        manifest.status = "dataset_pushed"
        write_hf_manifest_atomic(mf, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "push-space":
        cmd = [
            "hf",
            "upload",
            f"{namespace}/math-to-manim-openenv",
            "environments/hf_manim_openenv",
            "--repo-type",
            "space",
            "--exclude",
            "**/__pycache__/**",
            "--exclude",
            "**/.pytest_cache/**",
        ]
        _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
        manifest.status = "space_pushed"
        write_hf_manifest_atomic(mf, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "eval":
        env = ManimVisualOpenEnv()
        test_ids = env.available_task_ids(split="test")
        rewards = []
        for tid in test_ids[:6]:
            obs = env.reset(task_id=tid, max_turns=1, scope="code_only")
            res = env.step(ManimVisualAction(scope="no_change", code=obs.current_code))
            rewards.append(res.reward)
        manifest.arms["baseline_no_change"] = HFArmRecord(
            arm="baseline_no_change",
            config_path="in-process",
            config_sha256="0" * 64,
            scope="no_change",
            max_turns=1,
            mean_reward=sum(rewards) / max(1, len(rewards)),
            win_rate=0.0,
            eligibility_rate=1.0,
            trace_count=len(rewards),
        )
        manifest.status = "evaluated"
        write_hf_manifest_atomic(mf, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "train":
        if not config_path:
            raise ValueError("--config is required for `train`")
        cfg_file = Path(config_path)
        if not cfg_file.is_absolute():
            cfg_file = repo_root / config_path
        cfg = load_yaml_config(cfg_file)
        arm_name = str(cfg.get("experiment_name", cfg_file.stem))
        if mode == "hf-jobs":
            flavor = str(cfg.get("hf_jobs_flavor", "a10g-small"))
            cmd = [
                "hf",
                "jobs",
                "uv",
                "run",
                "--flavor",
                flavor,
                "--secrets",
                "HF_TOKEN",
                "experiments/hf_rl/trainer.py",
                "--model",
                str(cfg.get("model_name_or_path", "Qwen/Qwen2.5-1.5B-Instruct")),
                "--scope",
                str(cfg.get("scope", "spec_and_code")),
                "--max-turns",
                str(cfg.get("max_turns", 1)),
                "--max-steps",
                str(cfg.get("max_steps", 5)),
                "--batch-size",
                str(cfg.get("per_device_train_batch_size", 2)),
                "--num-generations",
                str(cfg.get("num_generations", 2)),
                "--lr",
                str(cfg.get("learning_rate", 1e-6)),
                "--seed",
                str(cfg.get("seed", 20261206)),
                "--dataset-repo",
                f"{namespace}/math-to-manim-neon-rl",
                "--trace-repo",
                str(cfg.get("trace_dataset_repo", f"{namespace}/math-to-manim-rl-traces")),
                "--trackio-space",
                str(cfg.get("trackio_space_id", f"{namespace}/math-to-manim-trackio")),
                "--run-id",
                rid,
            ]
            openenv_url = str(cfg.get("openenv_space_url", "")).strip()
            if openenv_url:
                cmd.extend(["--openenv-url", openenv_url])
            _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
            manifest.arms[arm_name] = HFArmRecord(
                arm=arm_name,
                config_path=config_path,
                config_sha256=sha256_file(cfg_file),
                scope=str(cfg.get("scope", "spec_and_code")),
                max_turns=int(cfg.get("max_turns", 1)),
                hf_job_id=out.strip().splitlines()[-1] if out.strip() and not dry_run else "dry-run",
            )
        else:
            out_dir = runs_dir / rid / arm_name
            res = run_trl_grpo(cfg_file, output_dir=out_dir, run_id=rid, dry_run=dry_run)
            manifest.arms[arm_name] = HFArmRecord(
                arm=arm_name,
                config_path=config_path,
                config_sha256=sha256_file(cfg_file),
                scope=str(cfg.get("scope", "spec_and_code")),
                max_turns=int(cfg.get("max_turns", 1)),
                trace_count=int(res.get("trace_count", 0)),
            )
        manifest.status = "trained"
        write_hf_manifest_atomic(mf, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "compare":
        manifest.comparison = compare_hf_arms(manifest.arms)
        manifest.status = "compared"
        write_hf_manifest_atomic(mf, manifest)
        return json.loads(manifest.model_dump_json())

    raise ValueError(f"unsupported command: {command}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="100% Hugging Face Silo Visual-Improvement RL launcher")
    p.add_argument("command", choices=list(COMMANDS))
    p.add_argument("--run-id", default=None)
    p.add_argument("--allow-dirty", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--config", default=None)
    p.add_argument("--mode", default="local", choices=["local", "hf-jobs"])
    p.add_argument("--namespace", default="HarleyCooper")
    return p


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    res = execute_command(
        args.command,
        run_id=args.run_id,
        allow_dirty=args.allow_dirty,
        dry_run=args.dry_run,
        config_path=args.config,
        mode=args.mode,
        namespace=args.namespace,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
