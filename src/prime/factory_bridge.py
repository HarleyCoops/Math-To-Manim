"""Model Factory RL & Prime Traces bridge (`src/prime/factory_bridge.py`).

Synthesizes:
  1. `06_scene_spec.json` — compatible with filesystem-only RL adapters
  2. `rl_episode.json` — secret-free episode bundle
  3. `prime_traces.jsonl` — native `prime traces upload` JSONL trace record
  4. `tasks.jsonl` — exported Verifiers v1 task rows for `harleycooper/math-to-manim-visual-improvement`
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path
from typing import Any

from prime import DEFAULT_ENVIRONMENT_ID
from prime.models import (
    PLAN_FILE,
    PRIME_TRACES_FILE,
    RL_EPISODE_FILE,
    SCENE_FILE,
    SCENE_SPEC_FILE,
    VALIDATION_FILE,
    PrimeManifest,
    PrimePlan,
    PrimeTraceDocument,
)
from prime.settings import scrubbed_env

_SECRET_RE = re.compile(
    r"(?i)(prime[_-]?api[_-]?key|api[_-]?key|token|secret|password|authorization)\s*[:=]\s*[^\s\"']+"
)


def _redact(text: str) -> str:
    return _SECRET_RE.sub(r"\1=[REDACTED]", text)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def synthesize_scene_spec(plan: PrimePlan) -> dict[str, Any]:
    objects: list[dict[str, Any]] = [
        {
            "id": "title",
            "kind": "text",
            "text": plan.title,
            "x": 0.0,
            "y": 2.8,
            "font_size": 34,
        }
    ]
    if plan.key_formulas:
        objects.append(
            {
                "id": "formula",
                "kind": "math",
                "text": plan.key_formulas[0],
                "x": 0.0,
                "y": 0.2,
                "scale": 0.9,
            }
        )
    objects.append(
        {
            "id": "focus_target",
            "kind": "marker",
            "x": 0.0,
            "y": -1.5,
            "radius": 0.35,
        }
    )
    return {
        "schema_version": "m2m2.prime_scene_spec.v1",
        "slug": plan.slug,
        "scene_class": plan.scene_class,
        "duration_seconds": plan.target_duration_seconds,
        "palette": plan.palette,
        "objects": objects,
        "acts": [a.model_dump(mode="json") for a in plan.acts],
        "staging": {"clear_title_before_formula": True, "simultaneous_decoys": 2},
        "camera": {"zoom_scale": 0.85, "center_x": 0.0, "center_y": -1.5},
    }


def write_scene_spec(run_dir: Path, plan: PrimePlan) -> Path:
    spec_path = run_dir / SCENE_SPEC_FILE
    spec_path.write_text(json.dumps(synthesize_scene_spec(plan), indent=2), encoding="utf-8")
    return spec_path


def write_factory_artifacts(
    run_dir: Path,
    *,
    plan: PrimePlan,
    manifest: PrimeManifest,
    messages: list[dict[str, Any]] | None = None,
    calls: list[dict[str, Any]] | None = None,
    duration_ms: int = 0,
) -> tuple[Path, Path]:
    """Write `rl_episode.json` and `prime_traces.jsonl` inside `run_dir`."""
    code = (run_dir / SCENE_FILE).read_text(encoding="utf-8") if (run_dir / SCENE_FILE).is_file() else ""
    spec = (
        json.loads((run_dir / SCENE_SPEC_FILE).read_text(encoding="utf-8"))
        if (run_dir / SCENE_SPEC_FILE).is_file()
        else synthesize_scene_spec(plan)
    )
    validation = (
        json.loads((run_dir / VALIDATION_FILE).read_text(encoding="utf-8"))
        if (run_dir / VALIDATION_FILE).is_file()
        else {}
    )

    reward_est: float | None = None
    if manifest.prime_eval is not None:
        reward_est = manifest.prime_eval.composite_score
    elif validation.get("passed"):
        reward_est = 0.85 if manifest.video_path else 0.70

    episode_payload = {
        "schema_version": "m2m2.prime_rl_episode.v1",
        "run_id": manifest.run_id,
        "environment_id": DEFAULT_ENVIRONMENT_ID,
        "prompt": _redact(manifest.prompt),
        "model": manifest.model,
        "backend": manifest.backend,
        "render_runtime": manifest.render_runtime,
        "scene_class": manifest.scene_class or plan.scene_class,
        "scene_spec": spec,
        "code": _redact(code),
        "validation": validation,
        "duration_seconds": manifest.duration_seconds,
        "resolution": manifest.resolution,
        "prime_eval": manifest.prime_eval.model_dump(mode="json") if manifest.prime_eval else None,
        "source_hashes": {
            PLAN_FILE: _sha256_text(plan.model_dump_json()),
            SCENE_FILE: _sha256_text(code),
        },
    }
    ep_path = run_dir / RL_EPISODE_FILE
    ep_path.write_text(json.dumps(episode_payload, indent=2), encoding="utf-8")

    import time

    now_ts = time.time()
    dur_s = max(0.01, float(duration_ms) / 1000.0)
    nodes: list[dict[str, Any]] = []
    raw_msgs = messages or [
        {"role": "user", "content": _redact(manifest.prompt)},
        {"role": "assistant", "content": _redact(code)},
    ]
    for idx, msg in enumerate(raw_msgs):
        nodes.append(
            {
                "parent": idx - 1 if idx > 0 else None,
                "message": {
                    "role": msg.get("role", "assistant"),
                    "content": _redact(str(msg.get("content") or "")),
                },
                "token_ids": [],
                "mask": [],
            }
        )

    wire_calls = [
        {
            "node": c.get("node_idx", 1),
            "model": c.get("model", manifest.model),
            "endpoint": "/chat/completions",
            "finish_reason": c.get("finish_reason") or "stop",
            "time": {
                "start": float(c.get("time_start", now_ts - dur_s)),
                "end": float(c.get("time_end", now_ts)),
            },
        }
        for c in (calls or [{"node_idx": len(nodes) - 1, "model": manifest.model, "finish_reason": "stop"}])
    ]

    trace_doc = PrimeTraceDocument(
        version=1,
        id=_sha256_text(manifest.run_id)[:32],
        attempt=1,
        task={
            "type": "VisualTask",
            "data": {"prompt": _redact(manifest.prompt), "slug": plan.slug},
            "key": plan.slug,
        },
        run={"type": "eval", "id": manifest.run_id, "name": f"math-to-manim-prime:{plan.slug}"},
        agent={
            "config": {"model": manifest.model},
            "name": "math-to-manim-prime",
            "trainable": True,
        },
        nodes=nodes,
        calls=wire_calls,
        rewards={"visual_improvement": {"score": float(reward_est), "weight": 1.0}} if reward_est is not None else {},
        metrics={"duration_seconds": manifest.duration_seconds},
        info={"environment_id": DEFAULT_ENVIRONMENT_ID, "backend": manifest.backend, "runtime": manifest.render_runtime},
        is_completed=manifest.status.run == "completed",
        ok=manifest.status.run == "completed",
        timing={
            "start": now_ts - dur_s,
            "boot": {"start": 0.0, "end": 0.0},
            "setup": {"start": 0.0, "end": 0.0},
            "agent": {
                "start": now_ts - dur_s,
                "end": now_ts,
                "model": {"duration": dur_s * 0.5},
                "harness": {"duration": dur_s * 0.5},
                "checkpoint": {"duration": 0.0},
            },
            "finalize": {"start": 0.0, "end": 0.0},
            "scoring": {"start": 0.0, "end": 0.0},
        },
    )
    traces_path = run_dir / PRIME_TRACES_FILE
    traces_path.write_text(json.dumps(trace_doc.to_record()) + "\n", encoding="utf-8")
    return ep_path, traces_path


def export_factory_dataset(runs_dir: Path, output_dir: Path) -> dict[str, Any]:
    """Aggregate completed Prime runs into Model Factory `tasks.jsonl` and `prime_traces.jsonl`."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    tasks_file = output_dir / "tasks.jsonl"
    traces_file = output_dir / "prime_traces.jsonl"

    tasks_written = 0
    traces_written = 0
    with tasks_file.open("w", encoding="utf-8") as tf, traces_file.open("w", encoding="utf-8") as trf:
        if Path(runs_dir).is_dir():
            for child in sorted(Path(runs_dir).iterdir()):
                ep_f = child / RL_EPISODE_FILE
                tr_f = child / PRIME_TRACES_FILE
                if ep_f.is_file():
                    ep = json.loads(ep_f.read_text(encoding="utf-8"))
                    tf.write(
                        json.dumps(
                            {
                                "task_id": f"prime.{ep['run_id']}",
                                "environment_id": DEFAULT_ENVIRONMENT_ID,
                                "prompt": ep["prompt"],
                                "scene_name": ep["scene_class"],
                                "baseline_scene_spec": ep["scene_spec"],
                                "baseline_code": ep["code"],
                                "source_hashes": ep["source_hashes"],
                            }
                        )
                        + "\n"
                    )
                    tasks_written += 1
                if tr_f.is_file():
                    for line in tr_f.read_text(encoding="utf-8").splitlines():
                        if line.strip():
                            trf.write(line.strip() + "\n")
                            traces_written += 1

    return {
        "tasks_path": str(tasks_file),
        "traces_path": str(traces_file),
        "tasks_count": tasks_written,
        "traces_count": traces_written,
    }


def upload_prime_traces(traces_jsonl: Path, *, context_tags: dict[str, str] | None = None) -> dict[str, Any]:
    """Upload a JSONL file of traces to Prime Traces via `prime --plain traces upload`."""
    cmd = ["prime", "--plain", "traces", "upload", str(traces_jsonl), "--output", "json"]
    for k, v in (context_tags or {"source": "math_to_manim_prime"}).items():
        cmd.extend(["-c", f"{k}={v}"])
    env = scrubbed_env()
    # Keep PRIME_API_KEY / ~/.prime/config.json accessible ONLY to the trusted `prime` CLI upload
    import os

    if "PRIME_API_KEY" in os.environ:
        env["PRIME_API_KEY"] = os.environ["PRIME_API_KEY"]
    proc = subprocess.run(
        cmd,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"`prime traces upload` failed ({proc.returncode}): {proc.stderr or proc.stdout}")
    return json.loads(proc.stdout.lstrip("\ufeff"))
