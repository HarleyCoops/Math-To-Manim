"""RL pipeline bridge for Gemini 4 Neon runs (Prime Intellect & Hugging Face silos).

Reads completed Neon run directories on disk, synthesizes ``06_scene_spec.json``
and ``rl_episode.json`` without leaking credentials or raw binary media, and
exports normalized task/trace datasets to both:
  1. Prime Intellect Verifiers / ``m2m2_visual_improvement`` JSONL format.
  2. Hugging Face OpenEnv / Datasets + Trace JSONL + Dataset Card format.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from neon.models import (
    AUDIT_FILE,
    MANIFEST_FILE,
    PLAN_FILE,
    RL_EPISODE_FILE,
    SCENE_FILE,
    SCENE_SPEC_FILE,
    VALIDATION_FILE,
    NeonManifest,
    NeonPlan,
    RlEpisodeArtifact,
    VisualAuditReport,
)
from neon.settings import default_hf_namespace

_SECRET_PATTERN = re.compile(
    r"(?i)(GEMINI_API_KEY|GOOGLE_API_KEY|NEON_API_KEY|HF_TOKEN|PRIME_API_KEY|TYPESAFE_API_KEY)\s*=\s*[^\s\"']+"
)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _sanitize_text(text: str) -> str:
    return _SECRET_PATTERN.sub(r"\1=[redacted]", text)


def synthesize_scene_spec(plan: NeonPlan) -> dict[str, Any]:
    """Build a deterministic ``06_scene_spec.json`` object from a ``NeonPlan``."""
    acts_payload = [
        {
            "act": act.act,
            "title": act.title,
            "duration_seconds": act.duration_seconds,
            "camera_move": act.camera_move,
            "geometry": act.geometry,
            "equations": list(act.equations),
            "caption": act.caption,
        }
        for act in plan.acts
    ]
    return {
        "schema_version": "m2m2.neon_scene_spec.v1",
        "scene_name": plan.scene_class,
        "title": plan.title,
        "slug": plan.slug,
        "subtitle": plan.subtitle,
        "core_thesis": plan.core_thesis,
        "target_duration_seconds": plan.target_duration_seconds,
        "palette": dict(plan.palette),
        "key_formulas": list(plan.key_formulas),
        "prerequisites": [p.model_dump(mode="json") for p in plan.prerequisites],
        "acts": acts_payload,
    }


def write_scene_spec(run_dir: Path, plan: NeonPlan) -> Path:
    spec_path = Path(run_dir) / SCENE_SPEC_FILE
    spec = synthesize_scene_spec(plan)
    spec_path.write_text(json.dumps(spec, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return spec_path


def build_rl_episode(run_dir: Path) -> RlEpisodeArtifact:
    """Build a validated, secret-free ``RlEpisodeArtifact`` from one Neon run directory."""
    run_path = Path(run_dir).resolve()
    manifest_path = run_path / MANIFEST_FILE
    plan_path = run_path / PLAN_FILE
    scene_path = run_path / SCENE_FILE
    validation_path = run_path / VALIDATION_FILE

    for required in (manifest_path, plan_path, scene_path, validation_path):
        if not required.is_file():
            raise FileNotFoundError(f"incomplete Neon run ({run_path.name}): missing {required.name}")

    manifest = NeonManifest.model_validate_json(manifest_path.read_text(encoding="utf-8"))
    if manifest.status.run != "completed":
        raise ValueError(f"run {manifest.run_id} is not completed (status={manifest.status.run})")

    plan = NeonPlan.model_validate_json(plan_path.read_text(encoding="utf-8"))
    code = _sanitize_text(scene_path.read_text(encoding="utf-8"))
    validation = json.loads(validation_path.read_text(encoding="utf-8"))

    spec_path = run_path / SCENE_SPEC_FILE
    if spec_path.is_file():
        scene_spec = json.loads(spec_path.read_text(encoding="utf-8"))
    else:
        scene_spec = synthesize_scene_spec(plan)
        spec_path.write_text(json.dumps(scene_spec, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    audit_report = manifest.visual_audit
    audit_path = run_path / AUDIT_FILE
    if audit_report is None and audit_path.is_file():
        audit_report = VisualAuditReport.model_validate_json(audit_path.read_text(encoding="utf-8"))

    hashes = {
        PLAN_FILE: _sha256_file(plan_path),
        SCENE_SPEC_FILE: _sha256_file(spec_path),
        SCENE_FILE: _sha256_file(scene_path),
        VALIDATION_FILE: _sha256_file(validation_path),
        MANIFEST_FILE: _sha256_file(manifest_path),
    }

    render_metrics: dict[str, Any] = {}
    if manifest.duration_seconds is not None:
        render_metrics["duration_seconds"] = manifest.duration_seconds
    if manifest.resolution is not None:
        render_metrics["resolution"] = manifest.resolution
    if manifest.contact_sheet_path and Path(manifest.contact_sheet_path).is_file():
        hashes["contact-sheet.png"] = _sha256_file(Path(manifest.contact_sheet_path))
        render_metrics["contact_sheet_sha256"] = hashes["contact-sheet.png"]

    episode = RlEpisodeArtifact(
        run_id=manifest.run_id,
        prompt=_sanitize_text(manifest.prompt),
        model=manifest.model,
        backend=manifest.backend,
        scene_class=manifest.scene_class or plan.scene_class,
        scene_spec=scene_spec,
        code=code,
        validation=validation,
        render_metrics=render_metrics,
        visual_audit=audit_report,
        interaction_ids=list(manifest.interaction_ids),
        tool_calls_count=manifest.tool_calls_count,
        source_hashes=hashes,
    )
    (run_path / RL_EPISODE_FILE).write_text(episode.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return episode


def collect_rl_episodes(runs_dir: Path) -> list[RlEpisodeArtifact]:
    root = Path(runs_dir)
    if not root.is_dir():
        return []
    episodes: list[RlEpisodeArtifact] = []
    for run_path in sorted(p for p in root.iterdir() if p.is_dir()):
        try:
            episodes.append(build_rl_episode(run_path))
        except (FileNotFoundError, ValueError):
            continue
    return episodes


def _episode_to_prime_visual_task(ep: RlEpisodeArtifact) -> dict[str, Any]:
    concepts = [
        p.get("concept", "")
        for p in ep.scene_spec.get("prerequisites", [])
        if isinstance(p, dict) and p.get("concept")
    ] or [ep.scene_spec.get("title", ep.scene_class)]
    formulas = [str(f) for f in ep.scene_spec.get("key_formulas", []) if str(f).strip()] or [ep.scene_class]
    beats = [
        str(a.get("title", ""))
        for a in ep.scene_spec.get("acts", [])
        if isinstance(a, dict) and str(a.get("title", "")).strip()
    ] or [ep.scene_spec.get("core_thesis", ep.prompt)]
    target_dur = float(ep.scene_spec.get("target_duration_seconds") or ep.render_metrics.get("duration_seconds") or 12.0)

    return {
        "schema_version": "m2m2.visual_task.v1",
        "task_id": f"neon.{ep.run_id}",
        "base_scene_id": ep.run_id,
        "split": "validation",
        "mutation_id": "neon_production_holdout",
        "defect_family": "production_refinement",
        "seed": 20261206,
        "contract": {
            "task_id": f"neon.{ep.run_id}",
            "source_id": ep.run_id,
            "original_request": ep.prompt,
            "audience": "mathematical film viewer",
            "required_concepts": concepts[:24],
            "required_formulas": formulas[:24],
            "required_narrative_beats": beats[:24],
            "min_duration_seconds": max(1.0, target_dur * 0.8),
            "max_duration_seconds": max(2.0, target_dur * 1.25),
            "provider": "neon",
            "source_artifact_hashes": {
                k: v for k, v in ep.source_hashes.items() if len(v) == 64
            },
        },
        "baseline_scene_spec": ep.scene_spec,
        "baseline_code": ep.code,
        "scene_name": ep.scene_class,
        "reference_id": ep.run_id,
        "focus_beats": [
            {
                "beat_id": "main",
                "timestamp": min(5.0, max(0.5, target_dur * 0.5)),
                "target_id": "focus_target",
                "intended_region": [-0.35, -0.35, 0.35, 0.35],
                "min_viewport_occupancy": 0.04,
                "max_viewport_occupancy": 0.45,
            }
        ],
        "defect_parameters": {
            "source": "gemini-4-neon",
            "audit_composite": ep.visual_audit.composite_score if ep.visual_audit else None,
        },
    }


def export_prime_tasks(
    runs_dir: Path,
    output_path: Path,
    *,
    legacy_repair_format: bool = False,
) -> dict[str, Any]:
    """Export completed Neon runs to Prime Intellect Verifiers JSONL."""
    episodes = collect_rl_episodes(runs_dir)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    lines: list[str] = []
    for ep in episodes:
        if legacy_repair_format:
            row: dict[str, Any] = {
                "task_id": f"neon.{ep.run_id}",
                "prompt": ep.prompt,
                "scene_name": ep.scene_class,
                "scene_spec": ep.scene_spec,
                "baseline_code": ep.code,
                "validation": ep.validation,
                "render_metrics": ep.render_metrics,
            }
        else:
            row = _episode_to_prime_visual_task(ep)
        lines.append(json.dumps(row, ensure_ascii=False, sort_keys=True))

    out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return {
        "target": "prime",
        "format": "legacy_repair" if legacy_repair_format else "m2m2.visual_task.v1",
        "episode_count": len(episodes),
        "output_path": str(out),
    }


def export_hf_dataset(
    runs_dir: Path,
    output_dir: Path,
    *,
    repo_id: str | None = None,
    push: bool = False,
) -> dict[str, Any]:
    """Export Neon runs into a self-contained Hugging Face Dataset + Trace bundle."""
    episodes = collect_rl_episodes(runs_dir)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    tasks_path = out_dir / "tasks.jsonl"
    traces_path = out_dir / "traces.jsonl"

    task_lines: list[str] = []
    trace_lines: list[str] = []
    for ep in episodes:
        task_lines.append(json.dumps(_episode_to_prime_visual_task(ep), ensure_ascii=False, sort_keys=True))
        trace_row = {
            "schema_version": "m2m2.hf_neon_trace.v1",
            "run_id": ep.run_id,
            "model": ep.model,
            "backend": ep.backend,
            "prompt": ep.prompt,
            "scene_class": ep.scene_class,
            "interaction_ids": ep.interaction_ids,
            "tool_calls_count": ep.tool_calls_count,
            "validation_passed": bool(ep.validation.get("passed")),
            "render_metrics": ep.render_metrics,
            "visual_audit": ep.visual_audit.model_dump(mode="json") if ep.visual_audit else None,
            "source_hashes": ep.source_hashes,
            "created_utc": ep.created_utc,
        }
        trace_lines.append(json.dumps(trace_row, ensure_ascii=False, sort_keys=True))

    tasks_path.write_text("\n".join(task_lines) + ("\n" if task_lines else ""), encoding="utf-8")
    traces_path.write_text("\n".join(trace_lines) + ("\n" if trace_lines else ""), encoding="utf-8")

    effective_repo = repo_id or f"{default_hf_namespace()}/math-to-manim-neon-rl"
    manifest = {
        "schema_version": "m2m2.hf_export_manifest.v1",
        "repo_id": effective_repo,
        "episode_count": len(episodes),
        "tasks_sha256": _sha256_file(tasks_path),
        "traces_sha256": _sha256_file(traces_path),
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    card = (
        "---\n"
        "license: mit\n"
        "task_categories:\n"
        "- reinforcement-learning\n"
        "tags:\n"
        "- math-to-manim\n"
        "- gemini-4-neon\n"
        "- openenv\n"
        "- trl\n"
        "---\n\n"
        f"# {effective_repo}\n\n"
        f"Exported Gemini 4 Neon Math-To-Manim tasks and reasoning traces ({len(episodes)} episodes).\n"
    )
    (out_dir / "README.md").write_text(card, encoding="utf-8")

    pushed_url: str | None = None
    if push:
        try:
            from huggingface_hub import HfApi
        except ImportError as exc:
            raise RuntimeError("huggingface_hub is required when push=True") from exc
        api = HfApi()
        api.create_repo(repo_id=effective_repo, repo_type="dataset", exist_ok=True)
        api.upload_folder(
            folder_path=str(out_dir),
            repo_id=effective_repo,
            repo_type="dataset",
            commit_message="Upload Gemini 4 Neon RL tasks and traces",
        )
        pushed_url = f"https://huggingface.co/datasets/{effective_repo}"

    return {
        "target": "hf",
        "repo_id": effective_repo,
        "episode_count": len(episodes),
        "output_dir": str(out_dir),
        "tasks_path": str(tasks_path),
        "traces_path": str(traces_path),
        "pushed_url": pushed_url,
    }
