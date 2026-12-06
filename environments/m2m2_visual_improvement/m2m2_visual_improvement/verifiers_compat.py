"""Version-isolated compatibility boundary for ``verifiers==0.2.1``."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import verifiers as vf
from datasets import Dataset


def build_single_turn_environment(
    *,
    dataset: Dataset,
    eval_dataset: Dataset | None,
    system_prompt: str,
    reward_fn: Callable[..., float],
    env_id: str,
    env_args: dict[str, Any],
) -> vf.Environment:
    parser = vf.Parser()
    rubric = vf.Rubric(funcs=[reward_fn], weights=[1.0], parser=parser)
    return vf.SingleTurnEnv(
        dataset=dataset,
        eval_dataset=eval_dataset,
        system_prompt=system_prompt,
        parser=parser,
        rubric=rubric,
        env_id=env_id,
        env_args=env_args,
        message_type="chat",
    )


__all__ = ["build_single_turn_environment"]
