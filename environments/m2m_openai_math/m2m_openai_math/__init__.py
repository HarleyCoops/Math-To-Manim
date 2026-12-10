"""m2m-openai-math: Unified verifiers.v1 Model Factory taskset for Math-To-Manim over openai/math."""

from __future__ import annotations

from typing import TYPE_CHECKING

__version__ = "0.2.2"

# Canonical `verifiers.v1` single-Taskset export required by `prime-rl` hosted eval & RL runners.
__all__ = ["M2MOpenAIMathTaskset"]

if TYPE_CHECKING:
    from m2m_openai_math.taskset import M2MOpenAIMathTaskset


def __getattr__(name: str):
    if name in (
        "M2MOpenAIMathTaskset",
        "M2MOpenAIMathConfig",
        "M2MOpenAIMathData",
        "M2MOpenAIMathTask",
        "M2MOpenAIMathTaskConfig",
    ):
        from m2m_openai_math import taskset

        return getattr(taskset, name)
    raise AttributeError(f"module 'm2m_openai_math' has no attribute {name!r}")
