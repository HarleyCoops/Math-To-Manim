"""Gemini 4 Neon-first Math-To-Manim silo.

Reimagines the legacy six-stage JSON handoff chain into an Interactions API,
tool-driven Gemini 4 Neon reasoning, verification, rendering, visual-auditing,
and RL-export pipeline.
"""

from __future__ import annotations

__version__ = "0.2.0"
DEFAULT_MODEL = "gemini-4-neon"
DEFAULT_DECISION_MODEL = "gemini-decision-1"
