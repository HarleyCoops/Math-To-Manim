"""Typed OpenEnv Action, Observation, State, and HF Trace contracts."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class ManimVisualAction(BaseModel):
    """Policy action submitted to ``ManimVisualOpenEnv.step()``."""

    model_config = ConfigDict(extra="forbid")

    scope: Literal["code_only", "spec_and_code", "no_change"] = "spec_and_code"
    diagnosis: list[dict[str, str]] = Field(default_factory=list)
    scene_spec_patch: dict[str, Any] | None = None
    code: str = Field(min_length=1)
    expected_improvements: list[str] = Field(default_factory=list)


class ManimVisualObservation(BaseModel):
    """Structured environment observation returned on ``reset()`` and ``step()``."""

    task_id: str
    split: str
    turn: int
    max_turns: int
    scope: str
    prompt_text: str
    contract: dict[str, Any]
    current_scene_spec: dict[str, Any]
    current_code: str
    last_reward: float = 0.0
    component_scores: dict[str, float] = Field(default_factory=dict)
    feedback: str = ""
    eligible: bool = True


class ManimEpisodeState(BaseModel):
    episode_id: str
    task_id: str
    split: str
    turn: int
    max_turns: int
    done: bool
    best_reward: float = 0.0
    history: list[dict[str, Any]] = Field(default_factory=list)


class StepResult(BaseModel):
    observation: ManimVisualObservation
    reward: float
    done: bool
    info: dict[str, Any] = Field(default_factory=dict)


class TraceRecord(BaseModel):
    """Secret-free trajectory & reward ledger row persisted to HF Datasets & Trackio."""

    schema_version: str = "m2m2.hf_rl_trace.v1"
    timestamp_utc: str = Field(default_factory=utc_now)
    run_id: str
    episode_id: str
    task_id: str
    split: str
    turn: int
    scope: str
    eligible: bool
    ineligible_reason: str | None = None
    reward: float
    framing_score: float = 0.0
    legibility_score: float = 0.0
    focus_score: float = 0.0
    visual_preference_score: float = 0.0
    model_id: str = "unknown"
    metadata: dict[str, Any] = Field(default_factory=dict)
