"""Typed contracts for the unified Gemini 4 Neon-first pipeline."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from neon import DEFAULT_DECISION_MODEL, DEFAULT_MODEL
from neon.settings import map_budget_to_thinking_level

SCENE_FILE = "neon_scene.py"
PLAN_FILE = "01_neon_plan.json"
SCENE_SPEC_FILE = "06_scene_spec.json"
MANIFEST_FILE = "manifest.json"
VALIDATION_FILE = "validation.json"
TOOL_LOG_FILE = "tool_calls.jsonl"
AUDIT_FILE = "visual_audit.json"
RL_EPISODE_FILE = "rl_episode.json"

Quality = Literal["l", "m", "h", "p", "k"]
BackendName = Literal["auto", "genai", "gemini-api", "antigravity", "operator"]
ThinkingLevel = Literal["low", "medium", "high", "xhigh"]
ServiceTier = Literal["flex", "standard", "priority"]
ServerToolName = Literal["code_execution", "google_search", "url_context"]
RlExportTarget = Literal["none", "prime", "hf", "both"]
RunState = Literal["running", "completed", "failed"]
OutcomeState = Literal[
    "film_published",
    "film_ready",
    "scene_ready",
    "needs_operator_input",
    "validation_failed",
    "render_failed",
    "pipeline_failed",
]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class PrerequisiteNode(BaseModel):
    concept: str
    why_needed: str
    depends_on: list[str] = Field(default_factory=list)


class MathCheck(BaseModel):
    label: str
    expression: str
    expected_note: str = ""


class VisualAct(BaseModel):
    act: int
    title: str
    duration_seconds: float
    camera_move: str
    geometry: str
    equations: list[str] = Field(default_factory=list)
    caption: str


class NeonPlan(BaseModel):
    """Unified single-artifact reasoning plan replacing the 6 legacy JSON stages."""

    title: str
    slug: str
    subtitle: str
    core_thesis: str
    verification_status: str = ""
    prerequisites: list[PrerequisiteNode] = Field(default_factory=list)
    key_formulas: list[str] = Field(default_factory=list)
    math_checks: list[MathCheck] = Field(default_factory=list)
    palette: dict[str, str] = Field(default_factory=dict)
    acts: list[VisualAct] = Field(default_factory=list)
    scene_class: str = "NeonMathJourney"
    target_duration_seconds: float = 80.0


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


class VisualAuditCriterion(BaseModel):
    name: str
    kind: Literal["noul", "choice", "score"]
    score: float
    confidence: float
    value: Any = None
    probabilities: dict[str, float] | list[float] | None = None


class VisualAuditReport(BaseModel):
    """Calibrated zero-output-token Decisions API visual audit over contact sheet."""

    model: str = DEFAULT_DECISION_MODEL
    contact_sheet_sha256: str
    framing_score: float = Field(ge=0.0, le=1.0)
    legibility_score: float = Field(ge=0.0, le=1.0)
    focus_score: float = Field(ge=0.0, le=1.0)
    crowding_probability: float = Field(ge=0.0, le=1.0)
    math_preserved_probability: float = Field(ge=0.0, le=1.0)
    composite_score: float = Field(ge=0.0, le=1.0)
    criteria: list[VisualAuditCriterion] = Field(default_factory=list)
    created_utc: str = Field(default_factory=utc_now)


class RlEpisodeArtifact(BaseModel):
    """Secret-free RL episode payload exportable to Prime Intellect or Hugging Face."""

    schema_version: Literal["m2m2.neon_rl_episode.v1"] = "m2m2.neon_rl_episode.v1"
    run_id: str
    prompt: str
    model: str
    backend: str
    scene_class: str
    scene_spec: dict[str, Any]
    code: str
    validation: dict[str, Any]
    render_metrics: dict[str, Any] = Field(default_factory=dict)
    visual_audit: VisualAuditReport | None = None
    interaction_ids: list[str] = Field(default_factory=list)
    tool_calls_count: int = 0
    source_hashes: dict[str, str] = Field(default_factory=dict)
    created_utc: str = Field(default_factory=utc_now)


class NeonRequest(BaseModel):
    prompt: str
    model: str = DEFAULT_MODEL
    backend: BackendName = "auto"
    render: bool = False
    quality: Quality = "m"
    max_repairs: int = Field(default=3, ge=0, le=5)
    publish: bool = False
    slug: str | None = None
    workspace: str | None = None
    thinking_level: ThinkingLevel = "high"
    thinking_budget: int | None = None
    max_output_tokens: int = Field(default=65536, ge=32768, le=1048576)
    service_tier: ServiceTier = "standard"
    stream: bool = False
    background: bool = False
    server_tools: list[ServerToolName] = Field(default_factory=list)
    audit_visuals: bool = False
    export_rl: RlExportTarget = "none"
    rl_output_dir: str | None = None
    hf_repo_id: str | None = None
    push_hf: bool = False

    @model_validator(mode="after")
    def _reconcile_legacy_thinking_budget(self) -> "NeonRequest":
        # If an external caller explicitly supplied legacy thinking_budget without
        # changing thinking_level from default, map it cleanly to Gemini 4 thinking_level.
        if (
            self.thinking_budget is not None
            and "thinking_level" not in self.model_fields_set
        ):
            mapped = map_budget_to_thinking_level(self.thinking_budget)
            object.__setattr__(self, "thinking_level", mapped)
        if self.max_output_tokens > 65536 and "background" not in self.model_fields_set:
            object.__setattr__(self, "background", True)
        return self


class NeonManifest(BaseModel):
    run_id: str
    created_utc: str = Field(default_factory=utc_now)
    model: str = DEFAULT_MODEL
    backend: str = "operator"
    thinking_level: str = "high"
    prompt: str
    status: RunStatus = Field(default_factory=RunStatus)
    scene_class: str | None = None
    scene_file: str | None = None
    video_path: str | None = None
    duration_seconds: float | None = None
    resolution: str | None = None
    contact_sheet_path: str | None = None
    gif_path: str | None = None
    published_assets: dict[str, str] = Field(default_factory=dict)
    interaction_ids: list[str] = Field(default_factory=list)
    usage: dict[str, Any] = Field(default_factory=dict)
    visual_audit: VisualAuditReport | None = None
    rl_episode_path: str | None = None
    rl_exports: dict[str, str] = Field(default_factory=dict)
    tool_calls_count: int = 0
    repairs: int = 0
