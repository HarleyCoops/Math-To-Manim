"""Bundled benchmark dataset loader for `m2m-openai-math`."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

DATA_DIR = Path(__file__).resolve().parent / "data"

TaskMode = Literal["unified", "synthesis", "repair"]
BenchmarkTier = Literal["core_60", "all_376", "family_382"]
SplitName = Literal["train", "val", "test", "all"]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for lineno, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        s = line.strip()
        if not s:
            continue
        try:
            rows.append(json.loads(s))
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSONL in {path} line {lineno}: {exc}") from exc
    return rows


def load_benchmark_manifest(data_dir: Path | None = None) -> dict[str, Any]:
    root = Path(data_dir) if data_dir else DATA_DIR
    mpath = root / "benchmark_manifest.json"
    if not mpath.is_file():
        return {}
    return json.loads(mpath.read_text(encoding="utf-8"))


def load_task_rows(
    *,
    mode: TaskMode = "unified",
    split: SplitName = "val",
    benchmark_tier: BenchmarkTier = "core_60",
    discipline: str | None = None,
    lean_only: bool = False,
    custom_tasks_path: str | None = None,
    data_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Load filtered benchmark tasks from bundled `openai/math` splits or a custom JSONL path."""
    if custom_tasks_path:
        rows = load_jsonl(Path(custom_tasks_path))
    else:
        root = Path(data_dir) if data_dir else DATA_DIR
        rows = []
        if mode in ("unified", "synthesis"):
            synth_file = root / {
                "core_60": "core_60_synthesis.jsonl",
                "all_376": "families_all.jsonl",
                "family_382": "family_382_synthesis.jsonl",
            }[benchmark_tier]
            rows.extend(load_jsonl(synth_file))
        if mode in ("unified", "repair"):
            repair_file = root / "repair_tasks.jsonl"
            if repair_file.is_file():
                rows.extend(load_jsonl(repair_file))

    if mode in ("synthesis", "repair"):
        rows = [r for r in rows if r.get("task_mode", "synthesis") == mode]

    if split != "all":
        rows = [r for r in rows if r.get("split") == split]

    if discipline:
        disc_low = discipline.strip().lower()
        rows = [r for r in rows if str(r.get("discipline", "")).lower() == disc_low]

    if lean_only:
        rows = [r for r in rows if bool(r.get("lean_formalized"))]

    return rows
