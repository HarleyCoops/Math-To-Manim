"""Operator settings of the Fable pipeline (environment variables and defaults).

| Variable | Default | Meaning |
| --- | --- | --- |
| ``FABLE_MODEL`` | ``claude-fable-5-2`` | model of every agent |
| ``FABLE_CLAUDE_CONFIG_DIR`` | ``CLAUDE_CONFIG_DIR`` | login folder of the agent sessions |
| ``FABLE_RUNS_DIR`` | ``runs/fable`` | where run folders are made |
| ``FABLE_SECONDS`` / ``FABLE_ACTS`` | 180 / 6 | the film budget |
| ``FABLE_WORKERS`` | 3 | acts written, reviewed and rendered at the same time |
| ``FABLE_FPS`` / ``FABLE_QUALITY`` | 30 / ``h`` | final render |
| ``FABLE_AGENT_TIMEOUT`` | 1800 | seconds for one planning agent |
| ``FABLE_ACT_TIMEOUT`` | 2700 | seconds for one act writer |
| ``FABLE_DRAFT_TIMEOUT`` | 600 | seconds for one draft render |
| ``FABLE_RENDER_TIMEOUT`` | 2400 | seconds for one final act render |
| ``FABLE_MAX_REPAIRS`` | 2 | times a refused artifact goes back to its agent |
| ``FABLE_REVIEW_ROUNDS`` | 2 | review rounds for one act |
| ``FABLE_LAYOUT_GATE`` | ``advisory`` | ``strict``: layout problems refuse an act |
| ``FABLE_WEB`` | 1 | ``0``: the source reader has no web tools |
"""

from __future__ import annotations

import os
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

DEFAULT_MODEL = "claude-fable-5-2"
#: The pipeline is built for this model family. Other models are refused.
MODEL_PREFIX = "claude-fable-"
QUALITIES = ("l", "m", "h", "k")


def _float(name: str, default: float) -> float:
    try:
        return float(os.environ[name])
    except (KeyError, ValueError):
        return default


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ[name])
    except (KeyError, ValueError):
        return default


def repo_root() -> Path:
    """The folder that holds ``pyproject.toml`` (or the working directory)."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "pyproject.toml").is_file():
            return parent
    return Path.cwd()


@dataclass(frozen=True)
class Settings:
    model: str = DEFAULT_MODEL
    config_dir: str | None = None
    runs_dir: Path = Path("runs/fable")
    seconds: float = 180.0
    acts: int = 6
    beats_per_act: int = 8
    workers: int = 3
    fps: float = 30.0
    quality: str = "h"
    agent_timeout: float = 1800.0
    act_timeout: float = 2700.0
    draft_timeout: float = 600.0
    render_timeout: float = 2400.0
    max_repairs: int = 2
    review_rounds: int = 2
    layout_gate: str = "advisory"
    web: bool = True
    effort: str | None = None

    def with_(self, **changes: Any) -> "Settings":
        clean = {k: v for k, v in changes.items() if v is not None}
        return replace(self, **clean)

    def budget_text(self) -> str:
        return (f"FILM BUDGET (a hard limit): at most {self.seconds:.0f} seconds in total, "
                f"at most {self.acts} acts, at most {self.beats_per_act} beats in one act. "
                "Each act is 15 to 45 seconds. 3.2 seconds of each act belong to the kit "
                "(the flight to the station and the clear-out). "
                "A shorter film that is finished is better than a long one.")


def from_env(**overrides: Any) -> Settings:
    runs = os.environ.get("FABLE_RUNS_DIR")
    settings = Settings(
        model=os.environ.get("FABLE_MODEL") or DEFAULT_MODEL,
        config_dir=(os.environ.get("FABLE_CLAUDE_CONFIG_DIR")
                    or os.environ.get("CLAUDE_CONFIG_DIR") or None),
        runs_dir=Path(runs) if runs else repo_root() / "runs" / "fable",
        seconds=_float("FABLE_SECONDS", 180.0),
        acts=_int("FABLE_ACTS", 6),
        workers=max(1, _int("FABLE_WORKERS", 3)),
        fps=_float("FABLE_FPS", 30.0),
        quality=os.environ.get("FABLE_QUALITY", "h"),
        agent_timeout=_float("FABLE_AGENT_TIMEOUT", 1800.0),
        act_timeout=_float("FABLE_ACT_TIMEOUT", 2700.0),
        draft_timeout=_float("FABLE_DRAFT_TIMEOUT", 600.0),
        render_timeout=_float("FABLE_RENDER_TIMEOUT", 2400.0),
        max_repairs=_int("FABLE_MAX_REPAIRS", 2),
        review_rounds=_int("FABLE_REVIEW_ROUNDS", 2),
        layout_gate=os.environ.get("FABLE_LAYOUT_GATE", "advisory"),
        web=os.environ.get("FABLE_WEB", "1") not in {"0", "false", "no"},
        effort=os.environ.get("FABLE_EFFORT") or None,
    )
    settings = settings.with_(**overrides)
    if not settings.model.startswith(MODEL_PREFIX):
        raise ValueError(
            f"the Fable pipeline runs on Claude Fable models only; got {settings.model!r}")
    if settings.quality not in QUALITIES:
        raise ValueError(f"quality must be one of {QUALITIES}")
    return settings
