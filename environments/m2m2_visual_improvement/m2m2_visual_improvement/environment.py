"""One-action render-grounded Verifiers environment for Math-To-Manim visual improvement."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any

from datasets import Dataset

from . import ENVIRONMENT_ID
from .dataset import PACKAGE_DATA_DIR, VisualTask, load_tasks
from .judge import (
    DeterministicVisualJudge,
    GeminiDecisionJudgeClient,
    InfrastructureJudgeError,
    PairwiseJudgeClient,
    PrimeEvaluationJudgeClient,
    evaluate_pairwise,
    judge_prompt_sha256,
)
from .merge_patch import apply_merge_patch
from .parsing import VisualRevisionParseError, parse_visual_revision
from .renderer import (
    CandidateRenderError,
    InfrastructureRenderError,
    PrimeSandboxRunner,
    RenderRequest,
    RenderSettings,
    Renderer,
    SubprocessRunner,
)
from .safety import CandidateSafetyError, assert_safe_candidate
from .schemas import (
    InfrastructureExclusion,
    MetricScore,
    Resolution,
    RevisionScope,
    RewardLedger,
    VisualEvidence,
    VisualRevision,
)
from .scoring import (
    check_content_preservation,
    compose_reward,
    compute_deterministic_components,
)
from .telemetry import OcrEngine, TesseractOcrEngine, extract_visual_evidence, sample_video_frames
from .verifiers_compat import VisualImprovementEnv, build_single_turn_environment

SYSTEM_PROMPT = (
    "You are a mathematical animation visual director. Given an immutable EducationalContract, "
    "an editable baseline scene_spec and Manim source code, and baseline visual telemetry, "
    "return EXACTLY ONE tagged JSON block <visual_revision>{...}</visual_revision> matching "
    "schema_version `m2m2.visual_revision.v1`. Improve framing, margin safety, legibility, "
    "temporal staging, and camera focus while preserving every required concept and formula."
)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _zero_components(reason: str) -> dict[str, MetricScore]:
    raw = {"reason": reason}
    return {
        name: MetricScore(name=name, baseline=0.0, candidate=0.0, relative=0.0, raw=raw)
        for name in ("framing", "legibility", "focus", "pairwise_visual_preference")
    }


def _neutral_components() -> dict[str, MetricScore]:
    raw = {"reason": "no_change"}
    return {
        name: MetricScore(name=name, baseline=0.5, candidate=0.5, relative=0.5, raw=raw)
        for name in ("framing", "legibility", "focus", "pairwise_visual_preference")
    }


def _build_ledger(
    *,
    task: VisualTask,
    eligible: bool,
    exclusion: InfrastructureExclusion | None,
    raw_measurements: dict[str, Any],
    component_scores: dict[str, MetricScore],
    judge_verdicts: tuple[str, str],
    judge_order_consistent: bool,
    aggregate_reward: float,
    model_id: str,
    judge_model_id: str,
    runtime_image_digest: str,
    timing_seconds: dict[str, float],
) -> RewardLedger:
    return RewardLedger(
        schema_version="m2m2.reward_ledger.v1",
        task_id=task.task_id,
        eligible=eligible,
        exclusion=exclusion,
        raw_measurements=raw_measurements,
        component_scores=component_scores,
        judge_orders=("candidate_baseline", "baseline_candidate"),
        judge_verdicts=judge_verdicts,  # type: ignore[arg-type]
        judge_order_consistent=judge_order_consistent,
        aggregate_reward=aggregate_reward,
        runtime_image_digest=runtime_image_digest,
        environment_sha256=_sha256_text(ENVIRONMENT_ID),
        dataset_sha256=_sha256_text(task.task_id),
        config_sha256=_sha256_text("m2m2.visual_revision.v1"),
        judge_prompt_sha256=judge_prompt_sha256(),
        model_id=model_id,
        judge_model_id=judge_model_id,
        timing_seconds=timing_seconds,
    )


def _spec_object_tokens(spec: dict[str, Any]) -> set[str]:
    tokens: set[str] = set()
    for obj in spec.get("objects", []):
        if isinstance(obj, dict):
            oid = str(obj.get("id", "")).strip()
            if oid:
                tokens.add(oid)
            txt = str(obj.get("text", "")).strip()
            if txt:
                tokens.add(txt)
    return tokens


def _validate_spec_and_code_alignment(
    revision: VisualRevision,
    patched_spec: dict[str, Any],
    baseline_spec: dict[str, Any],
) -> str | None:
    """Prevent deleting required baseline objects or submitting code that contradicts patched spec."""
    base_ids = {
        str(o.get("id"))
        for o in baseline_spec.get("objects", [])
        if isinstance(o, dict) and o.get("id")
    }
    new_objs = patched_spec.get("objects", [])
    if not isinstance(new_objs, list):
        return "patched scene_spec objects must remain a list"
    new_ids = {str(o.get("id")) for o in new_objs if isinstance(o, dict) and o.get("id")}
    missing = base_ids - new_ids
    if missing:
        return f"scene_spec_patch deleted required objects: {sorted(missing)}"

    # Ensure patched text objects still appear in executable code
    for obj in new_objs:
        if not isinstance(obj, dict):
            continue
        text = str(obj.get("text", "")).strip()
        escaped = repr(text)[1:-1]
        if text and text not in revision.code and escaped not in revision.code:
            return f"candidate code contradicts patched scene_spec: missing {text!r}"
    return None


def _render_and_extract(
    *,
    task: VisualTask,
    source_code: str,
    role: str,
    work_dir: Path,
    renderer: Renderer,
    ocr_engine: OcrEngine,
) -> tuple[VisualEvidence, Path]:
    role_dir = work_dir / role
    outcome = renderer.render(
        RenderRequest(
            task_id=task.task_id,
            source_code=source_code,
            scene_name=task.scene_name,
            role=role,  # type: ignore[arg-type]
            output_dir=role_dir,
        )
    )
    dur = float((task.contract.min_duration_seconds + task.contract.max_duration_seconds) / 2.0)
    timestamps = (
        round(min(1.0, dur * 0.2), 3),
        round(dur * 0.5, 3),
        round(max(dur - 0.5, dur * 0.85), 3),
    )
    frames = sample_video_frames(
        outcome.video_path,
        timestamps=timestamps,
        output_dir=role_dir / "frames",
        runner=renderer.runner,
    )
    evidence_dir = role_dir / "evidence"
    evidence = extract_visual_evidence(
        frame_paths=frames,
        timestamps=timestamps,
        duration_seconds=dur,
        resolution=Resolution(width=renderer.settings.width, height=renderer.settings.height),
        focus_beats=task.focus_beats,
        output_dir=evidence_dir,
        ocr_engine=ocr_engine,
        target_colors={"focus_target": "#b24c3d"},
    )
    return evidence, evidence_dir / "contact_sheet.png"


def evaluate_visual_revision(
    task: VisualTask,
    completion: str,
    *,
    allowed_scope: str = "spec_and_code",
    renderer: Renderer | None = None,
    ocr_engine: OcrEngine | None = None,
    judge_client: PairwiseJudgeClient | None = None,
    work_dir: Path | None = None,
    model_id: str = "policy",
    judge_model_id: str = "gemini-decision-1",
    runtime_image_digest: str = "sha256:" + ("0" * 64),
) -> tuple[float, RewardLedger]:
    """Evaluate one policy ``VisualRevision`` against a rendered baseline and return ``(reward, RewardLedger)``."""
    try:
        revision = parse_visual_revision(completion, baseline_code=task.baseline_code)
    except VisualRevisionParseError as exc:
        ledger = _build_ledger(
            task=task,
            eligible=False,
            exclusion=None,
            raw_measurements={"ineligible_reason": str(exc)},
            component_scores=_zero_components("parse_error"),
            judge_verdicts=("loss", "loss"),
            judge_order_consistent=True,
            aggregate_reward=0.0,
            model_id=model_id,
            judge_model_id=judge_model_id,
            runtime_image_digest=runtime_image_digest,
            timing_seconds={"total": 0.0},
        )
        return 0.0, ledger

    if allowed_scope == "code_only" and revision.scope is RevisionScope.SPEC_AND_CODE:
        ledger = _build_ledger(
            task=task,
            eligible=False,
            exclusion=None,
            raw_measurements={"ineligible_reason": "spec_and_code not permitted in code_only arm"},
            component_scores=_zero_components("scope_violation"),
            judge_verdicts=("loss", "loss"),
            judge_order_consistent=True,
            aggregate_reward=0.0,
            model_id=model_id,
            judge_model_id=judge_model_id,
            runtime_image_digest=runtime_image_digest,
            timing_seconds={"total": 0.0},
        )
        return 0.0, ledger

    if revision.scope is RevisionScope.NO_CHANGE:
        ledger = _build_ledger(
            task=task,
            eligible=True,
            exclusion=None,
            raw_measurements={"scope": "no_change"},
            component_scores=_neutral_components(),
            judge_verdicts=("tie", "tie"),
            judge_order_consistent=True,
            aggregate_reward=0.5,
            model_id=model_id,
            judge_model_id=judge_model_id,
            runtime_image_digest=runtime_image_digest,
            timing_seconds={"total": 0.0},
        )
        return 0.5, ledger

    patched_spec = dict(task.baseline_scene_spec)
    if revision.scope is RevisionScope.SPEC_AND_CODE:
        patched = apply_merge_patch(task.baseline_scene_spec, revision.scene_spec_patch)
        if not isinstance(patched, dict):
            raise VisualRevisionParseError("merged scene_spec must be an object")
        patched_spec = patched
        align_err = _validate_spec_and_code_alignment(revision, patched_spec, task.baseline_scene_spec)
        if align_err:
            ledger = _build_ledger(
                task=task,
                eligible=False,
                exclusion=None,
                raw_measurements={"ineligible_reason": align_err},
                component_scores=_zero_components("spec_alignment_failed"),
                judge_verdicts=("loss", "loss"),
                judge_order_consistent=True,
                aggregate_reward=0.0,
                model_id=model_id,
                judge_model_id=judge_model_id,
                runtime_image_digest=runtime_image_digest,
                timing_seconds={"total": 0.0},
            )
            return 0.0, ledger

    try:
        assert_safe_candidate(revision.code, expected_scene_name=task.scene_name)
    except CandidateSafetyError as exc:
        ledger = _build_ledger(
            task=task,
            eligible=False,
            exclusion=None,
            raw_measurements={"ineligible_reason": str(exc)},
            component_scores=_zero_components("safety_violation"),
            judge_verdicts=("loss", "loss"),
            judge_order_consistent=True,
            aggregate_reward=0.0,
            model_id=model_id,
            judge_model_id=judge_model_id,
            runtime_image_digest=runtime_image_digest,
            timing_seconds={"total": 0.0},
        )
        return 0.0, ledger

    active_renderer = renderer or Renderer(runner=SubprocessRunner(), settings=RenderSettings())
    active_ocr = ocr_engine or TesseractOcrEngine()
    active_judge = judge_client or DeterministicVisualJudge()

    with tempfile.TemporaryDirectory(prefix="m2m2_eval_") as tmp:
        root_dir = Path(work_dir) if work_dir else Path(tmp)
        try:
            base_ev, base_sheet = _render_and_extract(
                task=task,
                source_code=task.baseline_code,
                role="baseline",
                work_dir=root_dir,
                renderer=active_renderer,
                ocr_engine=active_ocr,
            )
            cand_ev, cand_sheet = _render_and_extract(
                task=task,
                source_code=revision.code,
                role="candidate",
                work_dir=root_dir,
                renderer=active_renderer,
                ocr_engine=active_ocr,
            )
        except CandidateRenderError as exc:
            ledger = _build_ledger(
                task=task,
                eligible=False,
                exclusion=None,
                raw_measurements={"ineligible_reason": str(exc)},
                component_scores=_zero_components("candidate_render_failed"),
                judge_verdicts=("loss", "loss"),
                judge_order_consistent=True,
                aggregate_reward=0.0,
                model_id=model_id,
                judge_model_id=judge_model_id,
                runtime_image_digest=runtime_image_digest,
                timing_seconds={"total": 0.0},
            )
            return 0.0, ledger
        except InfrastructureRenderError as exc:
            exclusion = InfrastructureExclusion(category="render_infra", message=str(exc), retryable=True, attempt=0)
            ledger = _build_ledger(
                task=task,
                eligible=False,
                exclusion=exclusion,
                raw_measurements={"exclusion": str(exc)},
                component_scores=_zero_components("infra_render_error"),
                judge_verdicts=("tie", "tie"),
                judge_order_consistent=True,
                aggregate_reward=0.0,
                model_id=model_id,
                judge_model_id=judge_model_id,
                runtime_image_digest=runtime_image_digest,
                timing_seconds={"total": 0.0},
            )
            return 0.0, ledger

        preserved, pres_details = check_content_preservation(cand_ev, task.contract)
        if not preserved:
            ledger = _build_ledger(
                task=task,
                eligible=False,
                exclusion=None,
                raw_measurements={"ineligible_reason": "visible_content_not_preserved", **pres_details},
                component_scores=_zero_components("content_not_preserved"),
                judge_verdicts=("loss", "loss"),
                judge_order_consistent=True,
                aggregate_reward=0.0,
                model_id=model_id,
                judge_model_id=judge_model_id,
                runtime_image_digest=runtime_image_digest,
                timing_seconds={"total": 0.0},
            )
            return 0.0, ledger

        if revision.code == task.baseline_code and patched_spec == task.baseline_scene_spec:
            ledger = _build_ledger(
                task=task,
                eligible=True,
                exclusion=None,
                raw_measurements={"unchanged_baseline": True, **pres_details},
                component_scores=_neutral_components(),
                judge_verdicts=("tie", "tie"),
                judge_order_consistent=True,
                aggregate_reward=0.5,
                model_id=model_id,
                judge_model_id=judge_model_id,
                runtime_image_digest=runtime_image_digest,
                timing_seconds={"total": 0.0},
            )
            return 0.5, ledger

        components = compute_deterministic_components(base_ev, cand_ev, task.contract)
        try:
            judgment = evaluate_pairwise(
                task_id=task.task_id,
                baseline_sheet=base_sheet,
                candidate_sheet=cand_sheet,
                contract=task.contract,
                client=active_judge,
            )
        except InfrastructureJudgeError as exc:
            exclusion = InfrastructureExclusion(category="judge_infra", message=str(exc), retryable=True, attempt=0)
            ledger = _build_ledger(
                task=task,
                eligible=False,
                exclusion=exclusion,
                raw_measurements={"exclusion": str(exc)},
                component_scores=_zero_components("infra_judge_error"),
                judge_verdicts=("tie", "tie"),
                judge_order_consistent=True,
                aggregate_reward=0.0,
                model_id=model_id,
                judge_model_id=judge_model_id,
                runtime_image_digest=runtime_image_digest,
                timing_seconds={"total": 0.0},
            )
            return 0.0, ledger

        components["pairwise_visual_preference"] = MetricScore(
            name="pairwise_visual_preference",
            baseline=0.5,
            candidate=judgment.score,
            relative=judgment.score,
            raw={"verdicts": list(judgment.verdicts), "consistent": judgment.order_consistent},
        )
        total = compose_reward(
            framing_relative=components["framing"].relative,
            legibility_relative=components["legibility"].relative,
            focus_relative=components["focus"].relative,
            pairwise_preference=judgment.score,
        )
        ledger = _build_ledger(
            task=task,
            eligible=True,
            exclusion=None,
            raw_measurements={"preservation": pres_details, "scope": revision.scope.value},
            component_scores=components,
            judge_verdicts=judgment.verdicts,
            judge_order_consistent=judgment.order_consistent,
            aggregate_reward=total,
            model_id=model_id,
            judge_model_id=judge_model_id,
            runtime_image_digest=runtime_image_digest,
            timing_seconds={"total": 0.0},
        )
        return total, ledger


def _format_task_row(task: VisualTask, scope: str) -> dict[str, Any]:
    prompt_text = (
        f"Task: {task.task_id} (scope={scope}, defect_family={task.defect_family})\n"
        f"EducationalContract:\n{task.contract.model_dump_json(indent=2)}\n\n"
        f"Baseline scene_spec:\n{json.dumps(task.baseline_scene_spec, indent=2)}\n\n"
        f"Baseline Manim code ({task.scene_name}):\n```python\n{task.baseline_code}\n```\n\n"
        "Return one <visual_revision>{...}</visual_revision> JSON block."
    )
    return {
        "prompt": [{"role": "user", "content": prompt_text}],
        "answer": task.model_dump_json(),
        "info": {"task_id": task.task_id, "split": task.split, "scope": scope},
        "task": task.task_id,
    }


def load_environment(
    split: str = "train",
    scope: str = "spec_and_code",
    judge_model: str | None = None,
    render_backend: str = "sandbox",
    dataset_path: Path | None = None,
) -> Any:
    """Load the render-grounded Verifiers environment for Prime Intellect RL."""
    tasks_file = Path(dataset_path) if dataset_path else (PACKAGE_DATA_DIR / "tasks.jsonl")
    all_tasks = load_tasks(tasks_file)
    train_tasks = [t for t in all_tasks if t.split == split] or all_tasks
    eval_tasks = [t for t in all_tasks if t.split in ("validation", "test")]

    train_ds = Dataset.from_list([_format_task_row(t, scope) for t in train_tasks])
    eval_ds = Dataset.from_list([_format_task_row(t, scope) for t in eval_tasks]) if eval_tasks else None

    if judge_model and "gemini-decision" in judge_model:
        judge_client: PairwiseJudgeClient = GeminiDecisionJudgeClient(model=judge_model)
    elif judge_model and ("jev" in judge_model or "typesafe" in judge_model):
        judge_client = PrimeEvaluationJudgeClient(model=judge_model)
    else:
        judge_client = DeterministicVisualJudge()

    active_renderer = (
        Renderer(runner=PrimeSandboxRunner(), settings=RenderSettings())
        if render_backend == "prime_sandbox"
        else None
    )

    def visual_improvement_reward(completion: Any, answer: str, **kwargs: Any) -> float:
        del kwargs
        task = VisualTask.model_validate_json(answer)
        text = completion if isinstance(completion, str) else str(completion[-1].get("content", "")) if isinstance(completion, list) and completion else ""
        score, _ = evaluate_visual_revision(
            task,
            text,
            allowed_scope=scope,
            renderer=active_renderer,
            judge_client=judge_client,
            judge_model_id=judge_model or "deterministic",
        )
        return float(score)

    return build_single_turn_environment(
        dataset=train_ds,
        eval_dataset=eval_ds,
        system_prompt=SYSTEM_PROMPT,
        reward_fn=visual_improvement_reward,
        env_id=ENVIRONMENT_ID,
        env_args={
            "split": split,
            "scope": scope,
            "judge_model": judge_model,
            "render_backend": render_backend,
        },
    )


__all__ = [
    "SYSTEM_PROMPT",
    "VisualImprovementEnv",
    "evaluate_visual_revision",
    "load_environment",
]
