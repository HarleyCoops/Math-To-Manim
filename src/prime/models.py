"""Typed contracts for the Prime Intellect Model Factory pipeline (`src/prime/`)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal, Mapping

from pydantic import BaseModel, Field, model_validator

from prime import DEFAULT_ENVIRONMENT_ID, DEFAULT_EVAL_MODEL, DEFAULT_MODEL

SCENE_FILE = "prime_scene.py"
PLAN_FILE = "01_prime_plan.json"
SCENE_SPEC_FILE = "06_scene_spec.json"
MANIFEST_FILE = "manifest.json"
VALIDATION_FILE = "validation.json"
TOOL_LOG_FILE = "tool_calls.jsonl"
EVAL_FILE = "prime_eval.json"
RL_EPISODE_FILE = "rl_episode.json"
PRIME_TRACES_FILE = "prime_traces.jsonl"

Quality = Literal["l", "m", "h", "p", "k"]
BackendName = Literal["auto", "pinference", "prime-cli", "operator", "offline"]
RenderRuntime = Literal["local", "sandbox"]
RunState = Literal["running", "completed", "failed"]
OutcomeState = Literal[
    "film_published",
    "film_ready",
    "scene_ready",
    "validation_failed",
    "render_failed",
    "pipeline_failed",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class PrerequisiteNode(BaseModel):
    concept: str
    why_needed: str = ""
    depends_on: list[str] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def _coerce_str(cls, val: Any) -> Any:
        if isinstance(val, str):
            return {"concept": val, "why_needed": ""}
        return val


class MathCheck(BaseModel):
    label: str = "check"
    expression: str = ""
    expected_note: str = ""

    @model_validator(mode="before")
    @classmethod
    def _coerce_math_check(cls, val: Any) -> Any:
        if isinstance(val, str):
            return {"label": "check", "expression": val, "expected_note": ""}
        if isinstance(val, Mapping):
            out = dict(val)
            if not out.get("expected_note"):
                for alt in ("expected", "value", "result", "note"):
                    if alt in out and out[alt] is not None:
                        out["expected_note"] = str(out[alt])
                        break
            return out
        return val


class VisualAct(BaseModel):
    act: int = 1
    title: str = "Act"
    duration_seconds: float = 8.0
    camera_move: str = "set_camera_orientation"
    geometry: str = "ThreeDScene geometry"
    equations: list[str] = Field(default_factory=list)
    caption: str = ""

    @model_validator(mode="before")
    @classmethod
    def _coerce_act(cls, val: Any) -> Any:
        if isinstance(val, str):
            return {"title": val}
        return val


class PrimePlan(BaseModel):
    title: str = "Prime Mathematical Film"
    slug: str = "prime-math-film"
    subtitle: str = ""
    core_thesis: str = ""
    verification_status: str = ""
    prerequisites: list[PrerequisiteNode] = Field(default_factory=list)
    key_formulas: list[str] = Field(default_factory=list)
    math_checks: list[MathCheck] = Field(default_factory=list)
    palette: dict[str, str] = Field(default_factory=dict)
    acts: list[VisualAct] = Field(default_factory=list)
    scene_class: str = "PrimeMathJourney"
    target_duration_seconds: float = 60.0

    @model_validator(mode="before")
    @classmethod
    def _coerce_plan_collections(cls, val: Any) -> Any:
        if not isinstance(val, Mapping):
            return val
        out = dict(val)
        mc = out.get("math_checks")
        if isinstance(mc, Mapping):
            coerced = []
            for k, v in mc.items():
                if isinstance(v, Mapping):
                    item = dict(v)
                    item.setdefault("label", str(k))
                    coerced.append(item)
                else:
                    coerced.append({"label": str(k), "expression": str(v)})
            out["math_checks"] = coerced
        acts = out.get("acts")
        if isinstance(acts, list):
            fixed_acts = []
            for idx, item in enumerate(acts, start=1):
                if isinstance(item, str):
                    fixed_acts.append({"act": idx, "title": item})
                elif isinstance(item, Mapping):
                    d = dict(item)
                    d.setdefault("act", idx)
                    fixed_acts.append(d)
                else:
                    fixed_acts.append(item)
            out["acts"] = fixed_acts
        pal = out.get("palette")
        if isinstance(pal, list):
            out["palette"] = {f"color_{i + 1}": str(c) for i, c in enumerate(pal)}
        elif isinstance(pal, Mapping):
            out["palette"] = {
                str(k): (", ".join(str(x) for x in v) if isinstance(v, list) else str(v))
                for k, v in pal.items()
            }
        kf = out.get("key_formulas")
        if isinstance(kf, Mapping):
            out["key_formulas"] = [f"{k}: {v}" for k, v in kf.items()]
        return out


class ToolEvent(BaseModel):
    timestamp_utc: str = Field(default_factory=utc_now)
    tool: str
    ok: bool
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)


class RunStatus(BaseModel):
    run: RunState = "running"
    stage: str = "init"
    outcome: OutcomeState | None = None
    error: str | None = None
    updated_utc: str = Field(default_factory=utc_now)


class PrimeEvalAnswer(BaseModel):
    question_id: str
    kind: Literal["boolean", "choice", "score"]
    score: float = Field(ge=0.0, le=1.0)
    raw: dict[str, Any] = Field(default_factory=dict)


class PrimeEvalReport(BaseModel):
    """Structured text-observation evaluation via Prime Inference `/v1/evaluations`.

    Note: Evaluation models on `/v1/evaluations` (such as `typesafe-ai/jev`) evaluate
    shared text state and telemetry observations, never raw images.
    """

    model: str = DEFAULT_EVAL_MODEL
    observation_modality: Literal["text_telemetry_only"] = "text_telemetry_only"
    state_sha256: str
    math_verified_probability: float = Field(ge=0.0, le=1.0)
    camera_discipline_probability: float = Field(ge=0.0, le=1.0)
    pedagogical_clarity_score: float = Field(ge=0.0, le=1.0)
    composite_score: float = Field(ge=0.0, le=1.0)
    answers: list[PrimeEvalAnswer] = Field(default_factory=list)
    created_utc: str = Field(default_factory=utc_now)


class PrimeTraceDocument(BaseModel):
    """Secret-free `verifiers.v1.Trace` wire document accepted by `prime traces upload`."""

    version: int = 1
    id: str
    attempt: int = 1
    verifiers: dict[str, str | None] = Field(default_factory=lambda: {"version": "0.5.0", "commit": None})
    task: dict[str, Any]
    run: dict[str, Any]
    agent: dict[str, Any]
    tools: list[dict[str, Any]] = Field(default_factory=list)
    nodes: list[dict[str, Any]] = Field(default_factory=list)
    calls: list[dict[str, Any]] = Field(default_factory=list)
    rewards: dict[str, dict[str, float] | None] = Field(default_factory=dict)
    metrics: dict[str, float | None] = Field(default_factory=dict)
    info: dict[str, Any] = Field(default_factory=dict)
    is_completed: bool = True
    ok: bool = True
    timing: dict[str, Any] = Field(default_factory=dict)

    def to_record(self) -> Mapping[str, Any]:
        return self.model_dump(mode="json")


class PrimeRequest(BaseModel):
    prompt: str
    model: str = DEFAULT_MODEL
    backend: BackendName = "auto"
    render: bool = False
    render_runtime: RenderRuntime = "local"
    sandbox_image: str | None = None
    quality: Quality = "m"
    max_repairs: int = Field(default=3, ge=0, le=5)
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    max_tokens: int = Field(default=16384, ge=1024, le=131072)
    evaluate: bool = False
    eval_model: str = DEFAULT_EVAL_MODEL
    export_factory: bool = True
    factory_output_dir: str | None = None
    upload_traces: bool = False
    publish: bool = False
    slug: str | None = None
    workspace: str | None = None


class PrimeManifest(BaseModel):
    run_id: str
    created_utc: str = Field(default_factory=utc_now)
    model: str = DEFAULT_MODEL
    backend: str = "operator"
    render_runtime: RenderRuntime = "local"
    prompt: str
    status: RunStatus = Field(default_factory=RunStatus)
    scene_class: str | None = None
    scene_file: str | None = None
    video_path: str | None = None
    duration_seconds: float | None = None
    resolution: str | None = None
    contact_sheet_path: str | None = None
    gif_path: str | None = None
    sandbox_id: str | None = None
    published_assets: dict[str, str] = Field(default_factory=dict)
    usage: dict[str, Any] = Field(default_factory=dict)
    prime_eval: PrimeEvalReport | None = None
    rl_episode_path: str | None = None
    prime_traces_path: str | None = None
    factory_exports: dict[str, str] = Field(default_factory=dict)
    tool_calls_count: int = 0
    repairs: int = 0
