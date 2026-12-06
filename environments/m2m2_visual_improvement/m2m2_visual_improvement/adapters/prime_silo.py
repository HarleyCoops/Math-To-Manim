"""Filesystem-only adapter for Prime Model Factory run bundles (zero imports of ``prime``)."""

from __future__ import annotations

import hashlib
from pathlib import Path

from ..schemas import EducationalContract
from .common import (
    AdapterError,
    TaskBundle,
    _read_json,
    _read_text,
    _safe_path,
    _strings,
    _unique,
    normalize_relative_path,
)


def _sha256_rel(run_dir: Path, relative: str) -> str:
    return hashlib.sha256(_safe_path(run_dir, relative).read_bytes()).hexdigest()


def export_prime_run(run_dir: Path) -> TaskBundle:
    """Normalize a completed `src/prime/` run directory into a `TaskBundle`."""
    run_dir = Path(run_dir)
    if not run_dir.is_dir():
        raise AdapterError(f"run directory does not exist: {run_dir}")

    manifest = _read_json(run_dir, "manifest.json")
    status_block = manifest.get("status")
    run_state = status_block.get("run") if isinstance(status_block, dict) else status_block
    if run_state != "completed":
        raise AdapterError("Prime manifest is not completed")

    plan = _read_json(run_dir, "01_prime_plan.json")
    _read_json(run_dir, "validation.json")
    scene_spec_path = _safe_path(run_dir, "06_scene_spec.json")
    if scene_spec_path.is_file():
        scene_spec = _read_json(run_dir, "06_scene_spec.json")
        spec_name = "06_scene_spec.json"
    else:
        scene_spec = {
            "schema_version": "m2m2.prime_scene_spec.v1",
            "scene_name": plan.get("scene_class", "PrimeMathJourney"),
            "title": plan.get("title", ""),
            "acts": plan.get("acts", []),
            "palette": plan.get("palette", {}),
            "key_formulas": plan.get("key_formulas", []),
        }
        spec_name = "01_prime_plan.json"

    scene_ref = manifest.get("scene_file")
    if isinstance(scene_ref, str) and scene_ref.strip():
        candidate = Path(scene_ref).name if ("/" in scene_ref or "\\" in scene_ref) else scene_ref
    else:
        candidate = "prime_scene.py"
    normalized_scene = normalize_relative_path(candidate)
    code = _read_text(run_dir, normalized_scene)
    if not code.strip():
        raise AdapterError("Prime scene source is empty")

    run_id = manifest.get("run_id")
    prompt = manifest.get("prompt")
    if not isinstance(run_id, str) or not run_id.strip():
        raise AdapterError("Prime manifest run_id is missing")
    if not isinstance(prompt, str) or not prompt.strip():
        raise AdapterError("Prime manifest prompt is missing")

    prereq_concepts = _unique(_strings(plan.get("prerequisites") or plan.get("title", "")))
    formulas = _unique(_strings(plan.get("key_formulas") or plan.get("math_checks") or plan.get("core_thesis", "")))
    beats = _unique(
        _strings(
            [act.get("title", "") for act in plan.get("acts", []) if isinstance(act, dict)]
            or [plan.get("core_thesis", prompt)]
        )
    )
    if not prereq_concepts:
        prereq_concepts = (str(plan.get("title") or "mathematical concept"),)
    if not formulas:
        formulas = (str(plan.get("scene_class") or "PrimeMathJourney"),)
    if not beats:
        beats = (prompt.strip(),)

    dur = plan.get("target_duration_seconds")
    target_duration = float(dur) if isinstance(dur, (int, float)) and dur > 0 else 12.0

    source_names = ["01_prime_plan.json", "manifest.json", "validation.json", normalized_scene]
    if spec_name == "06_scene_spec.json":
        source_names.append("06_scene_spec.json")
    hashes = {name: _sha256_rel(run_dir, name) for name in source_names}

    contract = EducationalContract(
        task_id=f"prime.{run_id}",
        source_id=run_id,
        original_request=prompt.strip(),
        audience="mathematical film viewer",
        required_concepts=prereq_concepts,
        required_formulas=formulas,
        required_narrative_beats=beats,
        min_duration_seconds=max(1.0, target_duration * 0.8),
        max_duration_seconds=max(2.0, target_duration * 1.25),
        provider="prime",
        source_artifact_hashes=hashes,
    )

    review = _read_json(run_dir, "prime_eval.json") if _safe_path(run_dir, "prime_eval.json").is_file() else None
    return TaskBundle(
        provider="prime",
        run_id=run_id,
        contract=contract,
        scene_spec=scene_spec,
        code=code,
        manifest=manifest,
        review=review,
        source_artifact_hashes=hashes,
    )
