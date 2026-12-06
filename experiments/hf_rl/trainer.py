"""TRL GRPOTrainer + OpenEnv + Trackio runner for the 100% Hugging Face RL silo."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
OPENENV_PKG_DIR = REPO_ROOT / "environments" / "hf_manim_openenv"
if str(OPENENV_PKG_DIR) not in sys.path:
    sys.path.insert(0, str(OPENENV_PKG_DIR))

from hf_manim_openenv.client import ManimOpenEnvClient  # noqa: E402
from hf_manim_openenv.env import ManimVisualOpenEnv, load_openenv_tasks  # noqa: E402
from hf_manim_openenv.models import ManimVisualAction  # noqa: E402
from hf_manim_openenv.tracing import HFTraceSink, TrackioLogger  # noqa: E402

_TAG_RE = re.compile(r"<visual_revision>\s*(\{.*?\})\s*</visual_revision>", flags=re.DOTALL)


def load_yaml_config(path: Path) -> dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore[import-not-found]

        return dict(yaml.safe_load(text) or {})
    except ImportError:
        out: dict[str, Any] = {}
        for line in text.splitlines():
            clean = line.strip()
            if not clean or clean.startswith("#") or ":" not in clean:
                continue
            k, v = clean.split(":", 1)
            v = v.strip().strip('"').strip("'")
            if v.isdigit():
                out[k.strip()] = int(v)
            else:
                try:
                    out[k.strip()] = float(v)
                except ValueError:
                    out[k.strip()] = v
        return out


def parse_action_from_completion(text: str) -> ManimVisualAction | None:
    m = _TAG_RE.search(text or "")
    raw = m.group(1) if m else (text or "").strip()
    if not raw.startswith("{"):
        return None
    try:
        payload = json.loads(raw)
        return ManimVisualAction.model_validate(payload)
    except Exception:
        return None


def build_trl_train_dataset(split: str = "train", scope: str = "spec_and_code", max_turns: int = 1) -> Any:
    from datasets import Dataset

    tasks = [t for t in load_openenv_tasks() if t["split"] == split]
    rows = [
        {
            "prompt": (
                f"Task: {t['task_id']} (scope={scope}, max_turns={max_turns})\n"
                f"Contract: {json.dumps(t['contract'])}\n"
                f"Baseline scene_spec: {json.dumps(t['baseline_scene_spec'])}\n"
                f"Baseline code:\n```python\n{t['baseline_code']}\n```\n"
                "Respond with <visual_revision>{...}</visual_revision>."
            ),
            "task_id": t["task_id"],
        }
        for t in tasks
    ]
    return Dataset.from_list(rows)


def make_openenv_reward_func(
    *,
    client: ManimOpenEnvClient,
    scope: str = "spec_and_code",
    max_turns: int = 1,
) -> Any:
    """Return a TRL-compatible reward function backed by ``ManimOpenEnvClient``."""

    def openenv_visual_reward(completions: list[Any], task_id: list[str], **kwargs: Any) -> list[float]:
        del kwargs
        rewards: list[float] = []
        for comp, tid in zip(completions, task_id):
            text = comp if isinstance(comp, str) else str(comp[-1].get("content", "")) if isinstance(comp, list) and comp else str(comp)
            action = parse_action_from_completion(text)
            if action is None:
                rewards.append(0.0)
                continue
            client.reset(task_id=tid, max_turns=max_turns, scope=scope)
            res = client.step(action)
            rewards.append(float(res.reward))
        return rewards

    return openenv_visual_reward


def run_trl_grpo(
    config_path: Path,
    *,
    output_dir: Path,
    run_id: str,
    dry_run: bool = False,
) -> dict[str, Any]:
    cfg = load_yaml_config(config_path)
    scope = str(cfg.get("scope", "spec_and_code"))
    max_turns = int(cfg.get("max_turns", 1))
    trace_dir = Path(output_dir) / "traces"
    sink = HFTraceSink(trace_dir, dataset_repo_id=str(cfg.get("trace_dataset_repo", "HarleyCooper/math-to-manim-rl-traces")))
    tracker = TrackioLogger(
        project=str(cfg.get("trackio_project", "math-to-manim-hf-rl")),
        space_id=str(cfg.get("trackio_space_id", "HarleyCooper/math-to-manim-trackio")),
        enabled=not dry_run,
        local_fallback_path=Path(output_dir) / "trackio_metrics.jsonl",
    )

    space_url = str(cfg.get("openenv_space_url") or "").strip()
    local_env = None if space_url else ManimVisualOpenEnv(trace_sink=sink, trackio_logger=tracker, run_id=run_id, model_id=str(cfg.get("model_name_or_path", "unknown")))
    client = ManimOpenEnvClient(base_url=space_url or None, local_env=local_env)

    if dry_run:
        ds = build_trl_train_dataset(split="train", scope=scope, max_turns=max_turns)
        client.close()
        return {
            "dry_run": True,
            "config": cfg,
            "dataset_size": len(ds),
            "report_to": "trackio",
            "openenv_target": space_url or "in-process",
        }

    from trl import GRPOConfig, GRPOTrainer  # type: ignore[import-not-found]

    tracker.init(run_name=run_id, config=cfg)
    try:
        train_ds = build_trl_train_dataset(split="train", scope=scope, max_turns=max_turns)
        reward_fn = make_openenv_reward_func(client=client, scope=scope, max_turns=max_turns)
        grpo_cfg = GRPOConfig(
            output_dir=str(output_dir),
            learning_rate=float(cfg.get("learning_rate", 1e-6)),
            per_device_train_batch_size=int(cfg.get("per_device_train_batch_size", 2)),
            num_generations=int(cfg.get("num_generations", 2)),
            max_steps=int(cfg.get("max_steps", 5)),
            seed=int(cfg.get("seed", 20261206)),
            report_to="trackio",
        )
        trainer = GRPOTrainer(
            model=str(cfg.get("model_name_or_path", "Qwen/Qwen2.5-1.5B-Instruct")),
            reward_funcs=[reward_fn],
            args=grpo_cfg,
            train_dataset=train_ds,
        )
        trainer.train()
        return {
            "dry_run": False,
            "output_dir": str(output_dir),
            "trace_count": len(sink.load_all()),
        }
    finally:
        tracker.finish()
        client.close()


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="TRL GRPO + OpenEnv + Trackio trainer")
    parser.add_argument("--config", required=True, help="Path to YAML config under configs/hf_rl/")
    parser.add_argument("--output-dir", default="experiments/hf_rl/runs/latest")
    parser.add_argument("--run-id", default="hf-grpo-run")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    res = run_trl_grpo(
        Path(args.config),
        output_dir=Path(args.output_dir),
        run_id=args.run_id,
        dry_run=args.dry_run,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
