"""Render-grounded visual-improvement environment for Math-To-Manim."""

from __future__ import annotations

ENVIRONMENT_ID = "harleycooper/math-to-manim-visual-improvement"
SCHEMA_VERSION = "m2m2.visual_revision.v1"


def load_environment(*args, **kwargs):
    from .environment import load_environment as _load_environment

    return _load_environment(*args, **kwargs)


__all__ = ["ENVIRONMENT_ID", "SCHEMA_VERSION", "load_environment"]
