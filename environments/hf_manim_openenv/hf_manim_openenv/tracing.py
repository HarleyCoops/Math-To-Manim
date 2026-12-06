"""Hugging Face Silo Trace Sink (JSONL/Parquet + HF Datasets + Trackio)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from . import TRACE_DATASET_ID, TRACKIO_SPACE_ID
from .models import TraceRecord

_SECRET_RE = re.compile(
    r"(?i)(hf_token|api[_-]?key|token|secret|password|authorization)\s*[:=]\s*[^\s\"']+"
)


def _redact(text: str) -> str:
    return _SECRET_RE.sub(r"\1=[REDACTED]", text)


class TrackioLogger:
    """Thin Trackio integration that logs live RL metrics to a HF Trackio Space or local JSONL."""

    def __init__(
        self,
        *,
        project: str = "math-to-manim-hf-rl",
        space_id: str | None = TRACKIO_SPACE_ID,
        enabled: bool = True,
        local_fallback_path: Path | None = None,
    ):
        self.project = project
        self.space_id = space_id
        self.enabled = enabled
        self.local_fallback_path = Path(local_fallback_path) if local_fallback_path else None
        self._initialized = False
        self._trackio_mod: Any = None

    def init(self, *, run_name: str, config: dict[str, Any] | None = None) -> None:
        if not self.enabled:
            return
        try:
            import trackio  # type: ignore[import-not-found]

            trackio.init(
                project=self.project,
                name=run_name,
                space_id=self.space_id,
                config=config or {},
            )
            self._trackio_mod = trackio
            self._initialized = True
        except Exception:
            self._initialized = False

    def log(self, metrics: dict[str, float | int], *, step: int | None = None) -> None:
        if self._initialized and self._trackio_mod is not None:
            try:
                self._trackio_mod.log(metrics, step=step)
            except Exception:
                pass
        if self.local_fallback_path is not None:
            self.local_fallback_path.parent.mkdir(parents=True, exist_ok=True)
            row = {"step": step, **metrics}
            with self.local_fallback_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, sort_keys=True) + "\n")

    def finish(self) -> None:
        if self._initialized and self._trackio_mod is not None:
            try:
                self._trackio_mod.finish()
            except Exception:
                pass
            self._initialized = False


class HFTraceSink:
    """Persists secret-free RL trajectories locally and optionally pushes to HF Datasets."""

    def __init__(
        self,
        output_dir: Path,
        *,
        dataset_repo_id: str = TRACE_DATASET_ID,
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.dataset_repo_id = dataset_repo_id
        self.jsonl_path = self.output_dir / "traces.jsonl"

    def record(self, trace: TraceRecord) -> None:
        payload = _redact(trace.model_dump_json())
        with self.jsonl_path.open("a", encoding="utf-8") as fh:
            fh.write(payload + "\n")

    def load_all(self) -> list[TraceRecord]:
        if not self.jsonl_path.is_file():
            return []
        rows: list[TraceRecord] = []
        for line in self.jsonl_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(TraceRecord.model_validate_json(line))
        return rows

    def push_to_hub(self, *, private: bool = False, run_id: str | None = None) -> str:
        from huggingface_hub import HfApi

        rid = run_id or self.output_dir.name or "latest"
        api = HfApi()
        api.create_repo(repo_id=self.dataset_repo_id, repo_type="dataset", private=private, exist_ok=True)
        api.upload_file(
            path_or_fileobj=str(self.jsonl_path),
            path_in_repo=f"runs/{rid}/traces.jsonl",
            repo_id=self.dataset_repo_id,
            repo_type="dataset",
            commit_message=f"Upload Math-To-Manim OpenEnv RL traces ({rid})",
        )
        return f"https://huggingface.co/datasets/{self.dataset_repo_id}"
