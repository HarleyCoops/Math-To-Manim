"""Compatibility boundary bridging `verifiers` 0.2.x and `verifiers.v1` (Model Factory)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import verifiers as vf
from datasets import Dataset

if not hasattr(vf, "SingleTurnEnv"):  # pragma: no cover - Linux Model Factory `verifiers>=0.5.0`
    import verifiers.v1 as _vf_v1  # type: ignore[import-not-found]

    setattr(vf, "SingleTurnEnv", _vf_v1.SingleAgentEnv)


class VisualImprovementEnv(vf.SingleTurnEnv):  # type: ignore[misc]
    """Declared Prime Environments Hub v1 component (`env VisualImprovementEnv`)."""


def build_single_turn_environment(
    *,
    dataset: Dataset,
    eval_dataset: Dataset | None,
    system_prompt: str,
    reward_fn: Callable[..., float],
    env_id: str,
    env_args: dict[str, Any],
) -> Any:
    if hasattr(vf, "Parser") and hasattr(vf, "Rubric"):
        parser = vf.Parser()
        rubric = vf.Rubric(funcs=[reward_fn], weights=[1.0], parser=parser)
        return VisualImprovementEnv(
            dataset=dataset,
            eval_dataset=eval_dataset,
            system_prompt=system_prompt,
            parser=parser,
            rubric=rubric,
            env_id=env_id,
            env_args=env_args,
            message_type="chat",
        )
    # Fallback wrapper if loaded directly under verifiers.v1 without legacy shim
    return {
        "env_id": env_id,
        "max_turns": 1,
        "dataset": dataset,
        "eval_dataset": eval_dataset,
        "system_prompt": system_prompt,
        "reward_fn": reward_fn,
        "env_args": env_args,
    }


__all__ = ["VisualImprovementEnv", "build_single_turn_environment"]
