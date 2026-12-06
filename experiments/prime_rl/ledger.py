"""Immutable experiment ledger and comparison logic for Prime Intellect RL."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

_SECRET_PAT = re.compile(
    r"(?i)(api[_-]?key|token|secret|password|authorization)\s*[:=]\s*[^\s\"']+"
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


def sha256_tree(root: Path, *, suffixes: tuple[str, ...] = (".py", ".toml", ".jsonl", ".json", ".lock")) -> str:
    h = hashlib.sha256()
    base = Path(root)
    for path in sorted(p for p in base.rglob("*") if p.is_file() and p.suffix in suffixes):
        if ".venv" in path.parts or "__pycache__" in path.parts or ".pytest_cache" in path.parts:
            continue
        rel = path.relative_to(base).as_posix().encode("utf-8")
        h.update(rel)
        h.update(sha256_file(path).encode("utf-8"))
    return h.hexdigest()


def git_state(repo_root: Path) -> tuple[str, bool]:
    sha_proc = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        check=False,
    )
    sha = sha_proc.stdout.strip() if sha_proc.returncode == 0 else "unknown"
    status_proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        check=False,
    )
    dirty = bool(status_proc.stdout.strip()) if status_proc.returncode == 0 else True
    return sha, dirty


class ArmRecord(BaseModel):
    arm: str
    config_path: str
    config_sha256: str
    prime_run_id: str | None = None
    eval_id: str | None = None
    checkpoint_id: str | None = None
    win_rate: float | None = None
    mean_reward: float | None = None
    content_preservation_rate: float | None = None
    judge_order_consistency: float | None = None
    exclusion_rate: float | None = None
    task_ids: list[str] = Field(default_factory=list)


class PrimeExperimentManifest(BaseModel):
    schema_version: str = "m2m2.prime_experiment_ledger.v1"
    run_id: str
    created_utc: str = Field(default_factory=utc_now)
    updated_utc: str = Field(default_factory=utc_now)
    git_sha: str
    dirty: bool
    publishable: bool
    environment_id: str = "harleycooper/math-to-manim-visual-improvement"
    environment_version: str | None = None
    environment_sha256: str
    dataset_sha256: str
    runtime_image_ref: str = "m2m2-visual-runtime:0.1.0"
    runtime_image_digest: str = "pending"
    prime_cli_version: str | None = None
    verifiers_version: str | None = "0.2.1"
    model_id: str = "Qwen/Qwen3-VL-4B-Instruct"
    judge_model_id: str = "gemini-decision-1"
    seed: int = 20260724
    config_digests: dict[str, str] = Field(default_factory=dict)
    arms: dict[str, ArmRecord] = Field(default_factory=dict)
    commands_executed: list[dict[str, Any]] = Field(default_factory=list)
    comparison: dict[str, Any] | None = None
    status: str = "prepared"


def write_manifest_atomic(path: Path, manifest: PrimeExperimentManifest) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    manifest.updated_utc = utc_now()
    payload = redact_text(manifest.model_dump_json(indent=2)) + "\n"
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(payload, encoding="utf-8")
    tmp.replace(path)


def compare_four_arms(arms: dict[str, ArmRecord]) -> dict[str, Any]:
    """Evaluate predeclared 2x2 success criteria across arms A, B, C, D."""
    for req in ("A", "B", "C", "D"):
        if req not in arms:
            raise ValueError(f"missing required arm {req} for 2x2 comparison")
        if arms[req].win_rate is None or arms[req].content_preservation_rate is None:
            raise ValueError(f"arm {req} is missing win_rate or content_preservation_rate")

    task_sets = {k: tuple(arms[k].task_ids) for k in ("A", "B", "C", "D") if arms[k].task_ids}
    if len(set(task_sets.values())) > 1:
        raise ValueError("held-out task_ids do not match across arms A/B/C/D")

    a, b, c, d = arms["A"], arms["B"], arms["C"], arms["D"]
    d_minus_a_pp = round((d.win_rate - a.win_rate) * 100.0, 2)  # type: ignore[operator]
    pres_delta_pp = round((d.content_preservation_rate - a.content_preservation_rate) * 100.0, 2)  # type: ignore[operator]
    judge_cons = min(
        x for x in (a.judge_order_consistency, b.judge_order_consistency, c.judge_order_consistency, d.judge_order_consistency)
        if x is not None
    ) if any(x.judge_order_consistency is not None for x in (a, b, c, d)) else 1.0

    criteria = {
        "d_minus_a_ge_15pp": d_minus_a_pp >= 15.0,
        "d_beats_b": d.win_rate > b.win_rate,  # type: ignore[operator]
        "d_beats_c": d.win_rate > c.win_rate,  # type: ignore[operator]
        "preservation_regression_le_2pp": pres_delta_pp >= -2.0,
        "judge_consistency_ge_90pct": judge_cons >= 0.90,
    }
    return {
        "d_minus_a_win_rate_pp": d_minus_a_pp,
        "d_minus_b_win_rate_pp": round((d.win_rate - b.win_rate) * 100.0, 2),  # type: ignore[operator]
        "d_minus_c_win_rate_pp": round((d.win_rate - c.win_rate) * 100.0, 2),  # type: ignore[operator]
        "content_preservation_delta_pp": pres_delta_pp,
        "min_judge_order_consistency": judge_cons,
        "criteria": criteria,
        "success_criteria_met": all(criteria.values()),
    }
