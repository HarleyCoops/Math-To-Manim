"""Immutable ledger and comparison helpers for the 100% HF-silo RL experiment."""

from __future__ import annotations

import hashlib
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

_SECRET_PAT = re.compile(
    r"(?i)(hf_token|api[_-]?key|token|secret|password|authorization)\s*[:=]\s*[^\s\"']+"
)


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def redact_text(text: str) -> str:
    return _SECRET_PAT.sub(r"\1=[REDACTED]", text)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def git_state(repo_root: Path) -> tuple[str, bool]:
    sha_p = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_root), capture_output=True, text=True, check=False)
    sha = sha_p.stdout.strip() if sha_p.returncode == 0 else "unknown"
    st_p = subprocess.run(["git", "status", "--porcelain"], cwd=str(repo_root), capture_output=True, text=True, check=False)
    dirty = bool(st_p.stdout.strip()) if st_p.returncode == 0 else True
    return sha, dirty


class HFArmRecord(BaseModel):
    arm: str
    config_path: str
    config_sha256: str
    scope: str
    max_turns: int
    hf_job_id: str | None = None
    hub_model_repo: str | None = None
    mean_reward: float | None = None
    win_rate: float | None = None
    eligibility_rate: float | None = None
    trace_count: int = 0


class HFExperimentManifest(BaseModel):
    schema_version: str = "m2m2.hf_experiment_ledger.v1"
    run_id: str
    created_utc: str = Field(default_factory=utc_now)
    updated_utc: str = Field(default_factory=utc_now)
    git_sha: str
    dirty: bool
    publishable: bool
    openenv_space_id: str = "HarleyCooper/math-to-manim-openenv"
    trace_dataset_repo: str = "HarleyCooper/math-to-manim-rl-traces"
    trackio_space_id: str = "HarleyCooper/math-to-manim-trackio"
    dataset_sha256: str
    model_id: str = "Qwen/Qwen3-VL-4B-Instruct"
    seed: int = 20261206
    config_digests: dict[str, str] = Field(default_factory=dict)
    arms: dict[str, HFArmRecord] = Field(default_factory=dict)
    commands_executed: list[dict[str, Any]] = Field(default_factory=list)
    comparison: dict[str, Any] | None = None
    status: str = "prepared"


def write_hf_manifest_atomic(path: Path, manifest: HFExperimentManifest) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    manifest.updated_utc = utc_now()
    payload = redact_text(manifest.model_dump_json(indent=2)) + "\n"
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(payload, encoding="utf-8")
    tmp.replace(path)


def compare_hf_arms(arms: dict[str, HFArmRecord]) -> dict[str, Any]:
    if not arms:
        raise ValueError("no HF experiment arms recorded")
    summary = {
        name: {
            "scope": rec.scope,
            "max_turns": rec.max_turns,
            "mean_reward": rec.mean_reward,
            "win_rate": rec.win_rate,
            "eligibility_rate": rec.eligibility_rate,
            "trace_count": rec.trace_count,
        }
        for name, rec in sorted(arms.items())
    }
    best_arm = max(
        (name for name, rec in arms.items() if rec.mean_reward is not None),
        key=lambda n: float(arms[n].mean_reward or 0.0),
        default=None,
    )
    return {
        "arms": summary,
        "best_arm": best_arm,
    }
