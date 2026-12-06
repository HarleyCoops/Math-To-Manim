"""Gymnasium/OpenEnv-compatible single-turn & multi-turn Manim visual RL environment."""

from __future__ import annotations

import json
import random
import uuid
from pathlib import Path
from typing import Any

from .models import (
    ManimEpisodeState,
    ManimVisualAction,
    ManimVisualObservation,
    StepResult,
    TraceRecord,
)
from .scoring import apply_merge_patch, score_openenv_candidate
from .tracing import HFTraceSink, TrackioLogger

_PACKAGE_TASKS = Path(__file__).resolve().parent / "data" / "tasks.jsonl"


def load_openenv_tasks(dataset_path: Path | None = None) -> list[dict[str, Any]]:
    path = Path(dataset_path) if dataset_path else _PACKAGE_TASKS
    if not path.is_file():
        raise FileNotFoundError(f"tasks.jsonl not found at {path}")
    tasks: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            tasks.append(json.loads(line))
    return tasks


def _format_prompt(task: dict[str, Any], *, scope: str, turn: int, max_turns: int, feedback: str = "") -> str:
    base = (
        f"Task: {task['task_id']} (turn={turn}/{max_turns}, scope={scope}, defect={task['defect_family']})\n"
        f"Contract:\n{json.dumps(task['contract'], indent=2)}\n\n"
        f"Current scene_spec:\n{json.dumps(task['baseline_scene_spec'], indent=2)}\n\n"
        f"Current Manim code ({task['scene_name']}):\n```python\n{task['baseline_code']}\n```\n"
    )
    if feedback:
        base += f"\nPrevious turn feedback:\n{feedback}\n"
    return base


class ManimVisualOpenEnv:
    """OpenEnv environment supporting both single-turn parity and multi-turn refinement."""

    def __init__(
        self,
        *,
        dataset_path: Path | None = None,
        trace_sink: HFTraceSink | None = None,
        trackio_logger: TrackioLogger | None = None,
        run_id: str = "hf-openenv-local",
        model_id: str = "policy",
    ):
        self.tasks = load_openenv_tasks(dataset_path)
        self._by_id = {t["task_id"]: t for t in self.tasks}
        self.trace_sink = trace_sink
        self.trackio_logger = trackio_logger
        self.run_id = run_id
        self.model_id = model_id
        self._global_step = 0

        self._active_task: dict[str, Any] | None = None
        self._episode: ManimEpisodeState | None = None
        self._current_spec: dict[str, Any] = {}
        self._current_code: str = ""
        self._allowed_scope: str = "spec_and_code"

    def available_task_ids(self, *, split: str | None = None) -> list[str]:
        if split is None:
            return [t["task_id"] for t in self.tasks]
        return [t["task_id"] for t in self.tasks if t["split"] == split]

    def reset(
        self,
        *,
        task_id: str | None = None,
        split: str = "train",
        seed: int | None = None,
        max_turns: int = 3,
        scope: str = "spec_and_code",
    ) -> ManimVisualObservation:
        if task_id is not None:
            if task_id not in self._by_id:
                raise KeyError(f"unknown task_id: {task_id}")
            task = self._by_id[task_id]
        else:
            pool = [t for t in self.tasks if t["split"] == split] or self.tasks
            rng = random.Random(seed)
            task = rng.choice(pool)

        self._active_task = task
        self._allowed_scope = scope
        self._current_spec = dict(task["baseline_scene_spec"])
        self._current_code = str(task["baseline_code"])
        episode_id = f"ep-{uuid.uuid4().hex[:12]}"
        self._episode = ManimEpisodeState(
            episode_id=episode_id,
            task_id=task["task_id"],
            split=task["split"],
            turn=0,
            max_turns=max(1, int(max_turns)),
            done=False,
            best_reward=0.0,
        )
        return ManimVisualObservation(
            task_id=task["task_id"],
            split=task["split"],
            turn=0,
            max_turns=self._episode.max_turns,
            scope=scope,
            prompt_text=_format_prompt(task, scope=scope, turn=0, max_turns=self._episode.max_turns),
            contract=dict(task["contract"]),
            current_scene_spec=self._current_spec,
            current_code=self._current_code,
        )

    def step(self, action: ManimVisualAction | dict[str, Any]) -> StepResult:
        if self._active_task is None or self._episode is None:
            raise RuntimeError("call reset() before step()")
        if self._episode.done:
            raise RuntimeError("episode is already done; call reset()")

        act = action if isinstance(action, ManimVisualAction) else ManimVisualAction.model_validate(action)
        self._episode.turn += 1
        turn = self._episode.turn
        task = self._active_task

        if self._allowed_scope == "code_only" and act.scope == "spec_and_code":
            scored = {
                "eligible": False,
                "ineligible_reason": "spec_and_code not permitted in code_only scope",
                "reward": 0.0,
                "components": {"framing": 0.0, "legibility": 0.0, "focus": 0.0, "preference": 0.0},
            }
            cand_spec = self._current_spec
        else:
            if act.scope == "spec_and_code" and act.scene_spec_patch is not None:
                cand_spec = apply_merge_patch(task["baseline_scene_spec"], act.scene_spec_patch)
            else:
                cand_spec = dict(self._current_spec)

            scored = score_openenv_candidate(
                baseline_spec=task["baseline_scene_spec"],
                baseline_code=task["baseline_code"],
                candidate_spec=cand_spec,
                candidate_code=act.code,
                contract=task["contract"],
                scene_name=task["scene_name"],
                scope=act.scope,
            )

        reward = float(scored["reward"])
        if scored["eligible"]:
            self._current_spec = cand_spec
            self._current_code = act.code
            if reward > self._episode.best_reward:
                self._episode.best_reward = reward

        done = (
            turn >= self._episode.max_turns
            or act.scope == "no_change"
            or (scored["eligible"] and reward >= 0.92)
        )
        self._episode.done = done

        comps = scored["components"]
        feedback = (
            "Accepted." if scored["eligible"] else f"Ineligible: {scored['ineligible_reason']}."
        ) + f" Reward={reward:.3f} (framing={comps['framing']:.2f}, legibility={comps['legibility']:.2f}, focus={comps['focus']:.2f})."

        self._episode.history.append(
            {
                "turn": turn,
                "scope": act.scope,
                "reward": reward,
                "eligible": scored["eligible"],
                "components": comps,
            }
        )

        if self.trace_sink is not None:
            self.trace_sink.record(
                TraceRecord(
                    run_id=self.run_id,
                    episode_id=self._episode.episode_id,
                    task_id=task["task_id"],
                    split=task["split"],
                    turn=turn,
                    scope=act.scope,
                    eligible=bool(scored["eligible"]),
                    ineligible_reason=scored["ineligible_reason"],
                    reward=reward,
                    framing_score=float(comps["framing"]),
                    legibility_score=float(comps["legibility"]),
                    focus_score=float(comps["focus"]),
                    visual_preference_score=float(comps["preference"]),
                    model_id=self.model_id,
                )
            )

        if self.trackio_logger is not None:
            self._global_step += 1
            self.trackio_logger.log(
                {
                    "reward": reward,
                    "framing": float(comps["framing"]),
                    "legibility": float(comps["legibility"]),
                    "focus": float(comps["focus"]),
                    "eligible": 1.0 if scored["eligible"] else 0.0,
                },
                step=self._global_step,
            )

        obs = ManimVisualObservation(
            task_id=task["task_id"],
            split=task["split"],
            turn=turn,
            max_turns=self._episode.max_turns,
            scope=self._allowed_scope,
            prompt_text=_format_prompt(
                {**task, "baseline_scene_spec": self._current_spec, "baseline_code": self._current_code},
                scope=self._allowed_scope,
                turn=turn,
                max_turns=self._episode.max_turns,
                feedback=feedback,
            ),
            contract=dict(task["contract"]),
            current_scene_spec=self._current_spec,
            current_code=self._current_code,
            last_reward=reward,
            component_scores=comps,
            feedback=feedback,
            eligible=bool(scored["eligible"]),
        )
        return StepResult(
            observation=obs,
            reward=reward,
            done=done,
            info={"episode_id": self._episode.episode_id, "eligible": scored["eligible"], "components": comps},
        )

    def state(self) -> ManimEpisodeState | None:
        return self._episode
