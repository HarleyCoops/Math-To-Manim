"""Single repository-owned launcher for the Prime Visual-Improvement RL experiment.

Commands:
    prepare | validate | publish-image | publish-environment | baseline | train | collect | compare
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

from experiments.prime_rl.ledger import (  # noqa: E402
    ArmRecord,
    PrimeExperimentManifest,
    compare_four_arms,
    git_state,
    redact_text,
    sha256_file,
    sha256_tree,
    write_manifest_atomic,
)

COMMANDS = (
    "prepare",
    "validate",
    "publish-image",
    "publish-environment",
    "baseline",
    "train",
    "collect",
    "compare",
)

ENV_DIR = REPO_ROOT / "environments" / "m2m2_visual_improvement"
RUNS_DIR = REPO_ROOT / "experiments" / "prime_rl" / "runs"
CONFIG_FILES = (
    REPO_ROOT / "configs" / "eval" / "m2m2-visual-code-only.toml",
    REPO_ROOT / "configs" / "eval" / "m2m2-visual-hierarchical.toml",
    REPO_ROOT / "configs" / "rl" / "m2m2-visual-code-only-smoke.toml",
    REPO_ROOT / "configs" / "rl" / "m2m2-visual-hierarchical-smoke.toml",
    REPO_ROOT / "configs" / "rl" / "m2m2-visual-code-only.toml",
    REPO_ROOT / "configs" / "rl" / "m2m2-visual-hierarchical.toml",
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
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-prime-visual"


def _load_or_init_manifest(
    *,
    run_id: str,
    allow_dirty: bool,
    runs_dir: Path,
    repo_root: Path,
) -> PrimeExperimentManifest:
    manifest_path = runs_dir / run_id / "manifest.json"
    if manifest_path.is_file():
        return PrimeExperimentManifest.model_validate_json(manifest_path.read_text(encoding="utf-8"))

    sha, dirty = git_state(repo_root)
    if dirty and not allow_dirty:
        raise RuntimeError("refusing publishable Prime experiment from dirty git worktree (pass --allow-dirty for local dev)")

    env_root = repo_root / "environments" / "m2m2_visual_improvement"
    env_sha = sha256_tree(env_root)
    ds_path = env_root / "m2m2_visual_improvement" / "data" / "tasks.jsonl"
    ds_sha = sha256_file(ds_path) if ds_path.is_file() else "missing"
    cfg_digests = {
        cfg.relative_to(repo_root).as_posix(): sha256_file(cfg)
        for cfg in CONFIG_FILES
        if cfg.is_file()
    }
    return PrimeExperimentManifest(
        run_id=run_id,
        git_sha=sha,
        dirty=dirty,
        publishable=not dirty,
        environment_sha256=env_sha,
        dataset_sha256=ds_sha,
        config_digests=cfg_digests,
    )


def _exec(
    cmd: list[str],
    *,
    runner: CommandRunner,
    cwd: Path,
    dry_run: bool,
    manifest: PrimeExperimentManifest,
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
    visibility: str = "PUBLIC",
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
    manifest_path = runs_dir / rid / "manifest.json"

    if command == "prepare":
        manifest.status = "prepared"
        write_manifest_atomic(manifest_path, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "validate":
        cmd = [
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
        ]
        _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
        manifest.status = "validated"
        write_manifest_atomic(manifest_path, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "publish-image":
        cmd = [
            "prime",
            "images",
            "push",
            manifest.runtime_image_ref,
            "--dockerfile",
            "Dockerfile",
            "--context",
            "environments/m2m2_visual_improvement/runtime",
            "--public",
        ]
        _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
        if not dry_run and "sha256:" in out:
            for token in out.split():
                if token.startswith("sha256:"):
                    manifest.runtime_image_digest = token
                    break
        manifest.status = "image_published"
        write_manifest_atomic(manifest_path, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "publish-environment":
        cmd = [
            "prime",
            "env",
            "push",
            "--path",
            "environments/m2m2_visual_improvement",
            "--name",
            "math-to-manim-visual-improvement",
            "--visibility",
            visibility,
        ]
        _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
        manifest.status = "environment_published"
        write_manifest_atomic(manifest_path, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "baseline":
        for arm_name, cfg_rel in (
            ("A", "configs/eval/m2m2-visual-code-only.toml"),
            ("B", "configs/eval/m2m2-visual-hierarchical.toml"),
        ):
            cfg = repo_root / cfg_rel
            cmd = ["prime", "eval", "run", cfg_rel]
            _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
            manifest.arms[arm_name] = ArmRecord(
                arm=arm_name,
                config_path=cfg_rel,
                config_sha256=sha256_file(cfg) if cfg.is_file() else "missing",
                eval_id=out.strip().splitlines()[-1] if out.strip() and not dry_run else "dry-run",
            )
        manifest.status = "baseline_captured"
        write_manifest_atomic(manifest_path, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "train":
        if not config_path:
            raise ValueError("--config is required for `train`")
        cfg_file = Path(config_path)
        if not cfg_file.is_absolute():
            cfg_file = repo_root / config_path
        arm_name = "D" if "hierarchical" in cfg_file.name else "C"
        cmd = ["prime", "train", "run", config_path]
        _, out, _ = _exec(cmd, runner=active_runner, cwd=repo_root, dry_run=dry_run, manifest=manifest)
        manifest.arms[arm_name] = ArmRecord(
            arm=arm_name,
            config_path=config_path,
            config_sha256=sha256_file(cfg_file) if cfg_file.is_file() else "missing",
            prime_run_id=out.strip().splitlines()[-1] if out.strip() and not dry_run else "dry-run",
        )
        manifest.status = "trained"
        write_manifest_atomic(manifest_path, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "collect":
        for arm_name, rec in manifest.arms.items():
            if rec.prime_run_id and rec.prime_run_id != "dry-run":
                _exec(
                    ["prime", "train", "logs", rec.prime_run_id],
                    runner=active_runner,
                    cwd=repo_root,
                    dry_run=dry_run,
                    manifest=manifest,
                )
        manifest.status = "collected"
        write_manifest_atomic(manifest_path, manifest)
        return json.loads(manifest.model_dump_json())

    if command == "compare":
        comp = compare_four_arms(manifest.arms)
        manifest.comparison = comp
        manifest.status = "compared"
        write_manifest_atomic(manifest_path, manifest)
        return json.loads(manifest.model_dump_json())

    raise ValueError(f"unsupported command: {command}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Prime Intellect Visual-Improvement RL launcher")
    p.add_argument("command", choices=list(COMMANDS))
    p.add_argument("--run-id", default=None)
    p.add_argument("--allow-dirty", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--config", default=None)
    p.add_argument("--visibility", default="PUBLIC", choices=["PUBLIC", "PRIVATE"])
    return p


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = execute_command(
        args.command,
        run_id=args.run_id,
        allow_dirty=args.allow_dirty,
        dry_run=args.dry_run,
        config_path=args.config,
        visibility=args.visibility,
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
