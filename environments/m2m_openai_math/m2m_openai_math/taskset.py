"""Native `verifiers.v1` (`verifiers >= 0.5.0`) Taskset for Math-To-Manim over `openai/math`."""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from typing import Annotated, Any, Literal

import verifiers.v1 as vf
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from m2m_openai_math.prompts import build_gold_completion, build_system_prompt, build_task_prompt
from m2m_openai_math.resources import BenchmarkTier, SplitName, TaskMode, load_task_rows
from m2m_openai_math.sandbox_render import (
    DEFAULT_SANDBOX_IMAGE,
    SandboxRenderResult,
    render_and_probe_in_sandbox,
)
from m2m_openai_math.scoring import DeterministicScore, evaluate_deterministic


def _safe_last_reply(trace: vf.Trace) -> str:
    try:
        reply = trace.last_reply
        return str(reply) if reply is not None else ""
    except Exception:  # noqa: BLE001
        return ""


@dataclass
class _RolloutEval:
    det: DeterministicScore
    sandbox: SandboxRenderResult
    render_reward: float


# Bounded per-trace async evaluation cache so concurrent `@vf.reward` and `@vf.metric`
# calls share ONE deterministic analysis and at most ONE Prime Sandbox execution.
_EVAL_FUTURES: dict[str, asyncio.Future[_RolloutEval]] = {}
_MAX_CACHE_ENTRIES = 2048


ClaimFragment = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
ClaimAlternatives = Annotated[list[ClaimFragment], Field(min_length=1)]


class _ClaimGate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    forbidden: list[ClaimFragment] = Field(default_factory=list)
    required_any: list[ClaimAlternatives] = Field(default_factory=list)


class M2MOpenAIMathData(vf.TaskData):
    """Immutable per-example payload serialized onto `trace.task.data`."""

    task_id: str
    task_mode: Literal["synthesis", "repair"] = "synthesis"
    family_id: str
    discipline: str
    split: str
    title: str
    summary: str
    lean_formalized: bool = False
    required_concepts: list[str] = []
    required_formulas: list[str] = []
    recommended_scene_class: str = ""
    scene_class: str = ""
    defect_family: str = ""
    mutation_id: str = ""
    baseline_code: str = ""
    baseline_scene_spec: dict[str, Any] = {}
    gold_completion: str = ""
    claim_gate: _ClaimGate | None = None


class M2MOpenAIMathTaskConfig(vf.TaskConfig):
    single_turn_only: bool = True
    enable_sandbox_render: bool = True
    sandbox_image: str = DEFAULT_SANDBOX_IMAGE
    sandbox_timeout_seconds: int = 120


class M2MOpenAIMathTask(vf.Task[M2MOpenAIMathData, vf.State, M2MOpenAIMathTaskConfig]):
    """Unified `openai/math` synthesis + visual-improvement repair RLVR task."""

    NEEDS_CONTAINER = False

    @vf.stop
    async def single_turn(self, trace: vf.Trace) -> bool:
        if not self.config.single_turn_only:
            return False
        return trace.num_turns >= 1

    def _task_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.data.task_id,
            "task_mode": self.data.task_mode,
            "family_id": self.data.family_id,
            "discipline": self.data.discipline,
            "lean_formalized": self.data.lean_formalized,
            "required_concepts": self.data.required_concepts,
            "required_formulas": self.data.required_formulas,
            "recommended_scene_class": self.data.recommended_scene_class,
            "scene_class": self.data.scene_class or self.data.recommended_scene_class,
            "defect_family": self.data.defect_family,
            "mutation_id": self.data.mutation_id,
            "baseline_code": self.data.baseline_code,
            "baseline_scene_spec": self.data.baseline_scene_spec,
            "claim_gate": self.data.claim_gate.model_dump() if self.data.claim_gate else None,
        }

    async def _compute_eval(self, completion: str) -> _RolloutEval:
        det = evaluate_deterministic(completion, self._task_dict())
        if not self.config.enable_sandbox_render:
            sb = SandboxRenderResult(attempted=False, rendered=False, combined_score=det.static_render_readiness)
            return _RolloutEval(det=det, sandbox=sb, render_reward=det.static_render_readiness)

        if not det.eligible_for_sandbox or not det.scene_class:
            sb = SandboxRenderResult(attempted=False, rendered=False, combined_score=0.0, error="gated_out_by_static_check")
            return _RolloutEval(det=det, sandbox=sb, render_reward=0.0)

        sb = await render_and_probe_in_sandbox(
            source_code=det.source,
            scene_class=det.scene_class,
            docker_image=self.config.sandbox_image,
            timeout_seconds=self.config.sandbox_timeout_seconds,
        )
        # If sandbox infrastructure itself errored (not candidate Manim failure), fall back
        # conservatively to 0.5 * static readiness while logging `sandbox_infra_error = 1.0`.
        if sb.infra_error:
            render_reward = round(0.5 * det.static_render_readiness, 4)
        else:
            render_reward = sb.combined_score
        return _RolloutEval(det=det, sandbox=sb, render_reward=render_reward)

    async def _eval_trace(self, trace: vf.Trace) -> _RolloutEval:
        reply = _safe_last_reply(trace)
        cache_key = f"{getattr(trace, 'id', id(trace))}:{self.data.task_id}:{len(reply)}"
        fut = _EVAL_FUTURES.get(cache_key)
        if fut is None:
            if len(_EVAL_FUTURES) >= _MAX_CACHE_ENTRIES:
                # Drop oldest half to keep memory bounded during long RL runs
                for old_k in list(_EVAL_FUTURES.keys())[: _MAX_CACHE_ENTRIES // 2]:
                    _EVAL_FUTURES.pop(old_k, None)
            fut = asyncio.ensure_future(self._compute_eval(reply))
            _EVAL_FUTURES[cache_key] = fut
        result = await fut
        # Attach compact structured diagnostics onto Prime Traces (`trace.info`)
        try:
            info = getattr(trace, "info", None)
            if isinstance(info, dict) and "m2m_eval" not in info:
                info["m2m_eval"] = {
                    "scene_class": result.det.scene_class,
                    "det": result.det.details,
                    "sandbox": {
                        "attempted": result.sandbox.attempted,
                        "rendered": result.sandbox.rendered,
                        "duration_seconds": result.sandbox.duration_seconds,
                        "telemetry_score": result.sandbox.visual_telemetry_score,
                        "infra_error": result.sandbox.infra_error,
                        "error": result.sandbox.error[:300] if result.sandbox.error else "",
                        "details": result.sandbox.details,
                    },
                }
        except Exception:  # noqa: BLE001
            pass
        return result

    # ---- Weighted RLVR Rewards (sum = 1.00) ----

    @vf.reward(weight=0.20)
    async def format_and_safety(self, trace: vf.Trace) -> float:
        return (await self._eval_trace(trace)).det.format_and_safety

    @vf.reward(weight=0.25)
    async def math_and_lean_fidelity(self, trace: vf.Trace) -> float:
        return (await self._eval_trace(trace)).det.math_and_lean_fidelity

    @vf.reward(weight=0.20)
    async def visual_staging_and_repair(self, trace: vf.Trace) -> float:
        return (await self._eval_trace(trace)).det.visual_staging_and_repair

    @vf.reward(weight=0.35)
    async def render_execution_and_telemetry(self, trace: vf.Trace) -> float:
        return (await self._eval_trace(trace)).render_reward

    # ---- Diagnostic Metrics (Prime Evals & Traces telemetry) ----

    @vf.metric
    async def parse_ok(self, trace: vf.Trace) -> float:
        return 1.0 if (await self._eval_trace(trace)).det.parse_ok else 0.0

    @vf.metric
    async def ast_safe(self, trace: vf.Trace) -> float:
        return 1.0 if (await self._eval_trace(trace)).det.ast_safe else 0.0

    @vf.metric
    async def lean_honesty(self, trace: vf.Trace) -> float:
        return (await self._eval_trace(trace)).det.lean_honesty

    @vf.metric
    async def sandbox_attempted(self, trace: vf.Trace) -> float:
        return 1.0 if (await self._eval_trace(trace)).sandbox.attempted else 0.0

    @vf.metric
    async def sandbox_rendered(self, trace: vf.Trace) -> float:
        return 1.0 if (await self._eval_trace(trace)).sandbox.rendered else 0.0

    @vf.metric
    async def sandbox_duration_s(self, trace: vf.Trace) -> float:
        return (await self._eval_trace(trace)).sandbox.duration_seconds

    @vf.metric
    async def sandbox_infra_error(self, trace: vf.Trace) -> float:
        return 1.0 if (await self._eval_trace(trace)).sandbox.infra_error else 0.0

    @vf.metric
    async def visual_telemetry_score(self, trace: vf.Trace) -> float:
        return (await self._eval_trace(trace)).sandbox.visual_telemetry_score

    async def validate(self) -> bool:
        """Model-free calibration check (`vf-validate`): gold >= 0.85 and empty == 0.0."""
        tdict = self._task_dict()
        gold = evaluate_deterministic(self.data.gold_completion, tdict)
        empty = evaluate_deterministic("", tdict)
        gold_total = (
            0.20 * gold.format_and_safety
            + 0.25 * gold.math_and_lean_fidelity
            + 0.20 * gold.visual_staging_and_repair
            + 0.35 * gold.static_render_readiness
        )
        empty_total = (
            0.20 * empty.format_and_safety
            + 0.25 * empty.math_and_lean_fidelity
            + 0.20 * empty.visual_staging_and_repair
            + 0.35 * empty.static_render_readiness
        )
        if self.data.task_mode == "repair":
            # Also verify no-op baseline copy scores strictly 0.0
            noop_obj = {
                "schema_version": "m2m2.visual_revision.v1",
                "scope": "spec_and_code",
                "scene_spec_patch": {},
                "code": self.data.baseline_code,
            }
            noop_payload = f"<visual_revision>{json.dumps(noop_obj)}</visual_revision>"
            noop = evaluate_deterministic(noop_payload, tdict)
            if noop.visual_staging_and_repair > 0.0:
                return False
        return gold_total >= 0.85 and empty_total == 0.0


class M2MOpenAIMathConfig(vf.TasksetConfig):
    mode: TaskMode = "unified"
    split: SplitName = "val"
    benchmark_tier: BenchmarkTier = "core_60"
    discipline: str | None = None
    lean_only: bool = False
    enable_sandbox_render: bool = True
    sandbox_image: str = DEFAULT_SANDBOX_IMAGE
    sandbox_timeout_seconds: int = 120
    custom_tasks_path: str | None = None
    task: M2MOpenAIMathTaskConfig = M2MOpenAIMathTaskConfig()


class M2MOpenAIMathTaskset(vf.Taskset[M2MOpenAIMathTask, M2MOpenAIMathConfig]):
    """Unified Math-To-Manim Model Factory taskset over the 376-family `openai/math` catalog."""

    def load(self) -> list[M2MOpenAIMathTask]:
        rows = load_task_rows(
            mode=self.config.mode,
            split=self.config.split,
            benchmark_tier=self.config.benchmark_tier,
            discipline=self.config.discipline,
            lean_only=self.config.lean_only,
            custom_tasks_path=self.config.custom_tasks_path,
        )
        sys_prompt = build_system_prompt(self.config.mode)
        task_cfg = self.config.task.model_copy(
            update={
                "enable_sandbox_render": self.config.enable_sandbox_render,
                "sandbox_image": self.config.sandbox_image,
                "sandbox_timeout_seconds": self.config.sandbox_timeout_seconds,
            }
        )

        tasks: list[M2MOpenAIMathTask] = []
        for row in rows:
            tid = str(row["task_id"])
            tmode: Literal["synthesis", "repair"] = "repair" if row.get("task_mode") == "repair" else "synthesis"
            tasks.append(
                M2MOpenAIMathTask(
                    M2MOpenAIMathData(
                        id=tid,
                        name=tid,
                        description=f"{row.get('discipline', '')} — {row.get('title', '')}",
                        prompt=build_task_prompt(row),
                        system_prompt=sys_prompt,
                        task_id=tid,
                        task_mode=tmode,
                        family_id=str(row["family_id"]),
                        discipline=str(row.get("discipline", "")),
                        split=str(row.get("split", "val")),
                        title=str(row.get("title", "")),
                        summary=str(row.get("summary", "")),
                        lean_formalized=bool(row.get("lean_formalized", False)),
                        required_concepts=list(row.get("required_concepts") or []),
                        required_formulas=list(row.get("required_formulas") or []),
                        recommended_scene_class=str(row.get("recommended_scene_class") or row.get("scene_class") or ""),
                        scene_class=str(row.get("scene_class") or row.get("recommended_scene_class") or ""),
                        defect_family=str(row.get("defect_family") or ""),
                        mutation_id=str(row.get("mutation_id") or ""),
                        baseline_code=str(row.get("baseline_code") or ""),
                        baseline_scene_spec=dict(row.get("baseline_scene_spec") or {}),
                        gold_completion=str(row.get("gold_completion") or build_gold_completion(row)),
                        claim_gate=row.get("claim_gate"),
                    ),
                    task_cfg,
                )
            )
        return tasks
