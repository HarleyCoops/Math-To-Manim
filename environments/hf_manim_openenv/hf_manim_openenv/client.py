"""OpenEnv HTTP/in-process client for Math-To-Manim HF Spaces & TRL rollouts."""

from __future__ import annotations

from typing import Any

import httpx

from .env import ManimVisualOpenEnv
from .models import ManimEpisodeState, ManimVisualAction, ManimVisualObservation, StepResult


class ManimOpenEnvClient:
    """Connects to either a remote HF Space OpenEnv URL or an in-process ``ManimVisualOpenEnv``."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        local_env: ManimVisualOpenEnv | None = None,
        timeout: float = 30.0,
    ):
        if base_url is None and local_env is None:
            local_env = ManimVisualOpenEnv()
        self.base_url = base_url.rstrip("/") if base_url else None
        self.local_env = local_env
        self._http = httpx.Client(base_url=self.base_url, timeout=timeout) if self.base_url else None

    def close(self) -> None:
        if self._http is not None:
            self._http.close()

    def __enter__(self) -> "ManimOpenEnvClient":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def reset(
        self,
        *,
        task_id: str | None = None,
        split: str = "train",
        seed: int | None = None,
        max_turns: int = 3,
        scope: str = "spec_and_code",
    ) -> ManimVisualObservation:
        if self.local_env is not None:
            return self.local_env.reset(
                task_id=task_id,
                split=split,
                seed=seed,
                max_turns=max_turns,
                scope=scope,
            )
        assert self._http is not None
        resp = self._http.post(
            "/reset",
            json={
                "task_id": task_id,
                "split": split,
                "seed": seed,
                "max_turns": max_turns,
                "scope": scope,
            },
        )
        resp.raise_for_status()
        return ManimVisualObservation.model_validate(resp.json())

    def step(self, action: ManimVisualAction | dict[str, Any]) -> StepResult:
        if self.local_env is not None:
            return self.local_env.step(action)
        assert self._http is not None
        payload = action.model_dump(mode="json") if isinstance(action, ManimVisualAction) else action
        resp = self._http.post("/step", json=payload)
        resp.raise_for_status()
        return StepResult.model_validate(resp.json())

    def state(self) -> ManimEpisodeState | None:
        if self.local_env is not None:
            return self.local_env.state()
        assert self._http is not None
        resp = self._http.get("/state")
        resp.raise_for_status()
        data = resp.json()
        if not data.get("active"):
            return None
        data.pop("active", None)
        return ManimEpisodeState.model_validate(data)
