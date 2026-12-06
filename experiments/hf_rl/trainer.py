# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "accelerate>=1.0",
#   "datasets>=3.0",
#   "httpx>=0.27",
#   "huggingface_hub>=0.34",
#   "pydantic>=2.0",
#   "torch>=2.4",
#   "trackio>=0.29",
#   "transformers>=4.48",
#   "trl>=0.23",
# ]
# ///
"""TRL GRPOTrainer + OpenEnv + Trackio runner (works locally and standalone inside HF Jobs)."""

from __future__ import annotations

import ast
import copy
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Safely detect local repo layout when running in-tree; Inside HF Jobs (/data/trainer.py),
# parents[2] does not exist, so fall back cleanly to Hub dataset + HTTP/embedded OpenEnv scoring.
_SCRIPT_PATH = Path(__file__).resolve()
_CANDIDATE_ROOT = _SCRIPT_PATH.parents[2] if len(_SCRIPT_PATH.parents) >= 3 else None
_LOCAL_OPENENV_DIR = (
    _CANDIDATE_ROOT / "environments" / "hf_manim_openenv"
    if _CANDIDATE_ROOT is not None
    else None
)
if _LOCAL_OPENENV_DIR is not None and (_LOCAL_OPENENV_DIR / "hf_manim_openenv").is_dir():
    if str(_LOCAL_OPENENV_DIR) not in sys.path:
        sys.path.insert(0, str(_LOCAL_OPENENV_DIR))

try:
    from hf_manim_openenv.client import ManimOpenEnvClient  # type: ignore[import-not-found]
    from hf_manim_openenv.env import ManimVisualOpenEnv, load_openenv_tasks  # type: ignore[import-not-found]
    from hf_manim_openenv.models import ManimVisualAction  # type: ignore[import-not-found]
    from hf_manim_openenv.tracing import HFTraceSink, TrackioLogger  # type: ignore[import-not-found]

    _HAS_LOCAL_OPENENV = True
except ImportError:
    _HAS_LOCAL_OPENENV = False

_TAG_RE = re.compile(r"<visual_revision>\s*(\{.*?\})\s*</visual_revision>", flags=re.DOTALL)
_TOKEN_RE = re.compile(r"[a-z0-9]+")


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


def parse_action_dict(text: str) -> dict[str, Any] | None:
    m = _TAG_RE.search(text or "")
    raw = m.group(1) if m else (text or "").strip()
    if not raw.startswith("{"):
        return None
    try:
        payload = json.loads(raw)
        if not isinstance(payload, dict) or not str(payload.get("code", "")).strip():
            return None
        scope = str(payload.get("scope", "spec_and_code"))
        if scope not in ("code_only", "spec_and_code", "no_change"):
            return None
        return payload
    except Exception:
        return None


def parse_action_from_completion(text: str) -> Any:
    payload = parse_action_dict(text)
    if payload is None:
        return None
    if _HAS_LOCAL_OPENENV:
        try:
            return ManimVisualAction.model_validate(payload)
        except Exception:
            return None
    return payload


def _load_tasks_any_source(dataset_repo: str = "HarleyCooper/math-to-manim-neon-rl") -> list[dict[str, Any]]:
    if _HAS_LOCAL_OPENENV:
        return load_openenv_tasks()
    from huggingface_hub import hf_hub_download

    path = Path(
        hf_hub_download(
            repo_id=dataset_repo,
            filename="tasks.jsonl",
            repo_type="dataset",
            token=os.getenv("HF_TOKEN"),
        )
    )
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_trl_train_dataset(
    split: str = "train",
    scope: str = "spec_and_code",
    max_turns: int = 1,
    dataset_repo: str = "HarleyCooper/math-to-manim-neon-rl",
) -> Any:
    from datasets import Dataset

    tasks = [t for t in _load_tasks_any_source(dataset_repo) if t["split"] == split]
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


def _embedded_fallback_score(task: dict[str, Any], action: dict[str, Any], allowed_scope: str) -> float:
    """Self-contained scorer used inside standalone HF Jobs when OpenEnv Space is warming up."""
    scope = str(action.get("scope", "spec_and_code"))
    code = str(action.get("code", ""))
    if allowed_scope == "code_only" and scope == "spec_and_code":
        return 0.0
    if scope == "no_change" or code == task["baseline_code"]:
        return 0.5
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return 0.0
    text_calls = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            mod = (node.names[0].name if isinstance(node, ast.Import) else (node.module or "")).split(".")[0]
            if mod not in {"manim", "math", "numpy"}:
                return 0.0
        elif isinstance(node, ast.Call):
            fn = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
            if fn in {"eval", "exec", "open", "__import__"}:
                return 0.0
            if fn in {"Text", "Tex", "MathTex", "Title"}:
                text_calls += 1
    if text_calls < 2 or f"class {task['scene_name']}" not in code:
        return 0.0

    spec = copy.deepcopy(task["baseline_scene_spec"])
    patch = action.get("scene_spec_patch")
    if scope == "spec_and_code" and isinstance(patch, dict):
        for k, v in patch.items():
            if v is None:
                spec.pop(k, None)
            else:
                spec[k] = v
    score = 0.65
    if "FadeOut(title)" in code:
        score += 0.15
    if ".scale(" in code and "move_to(" in code:
        score += 0.10
    return min(1.0, score)


def make_openenv_reward_func(
    *,
    client: Any = None,
    tasks_by_id: dict[str, dict[str, Any]] | None = None,
    openenv_url: str = "",
    scope: str = "spec_and_code",
    max_turns: int = 1,
    trace_rows: list[dict[str, Any]] | None = None,
    run_id: str = "hf-grpo",
) -> Any:
    """Return a TRL-compatible reward function backed by OpenEnv client, Space HTTP, or embedded fallback."""
    import httpx

    def openenv_visual_reward(completions: list[Any], task_id: list[str], **kwargs: Any) -> list[float]:
        del kwargs
        rewards: list[float] = []
        for comp, tid in zip(completions, task_id):
            text = (
                comp
                if isinstance(comp, str)
                else str(comp[-1].get("content", ""))
                if isinstance(comp, list) and comp
                else str(comp)
            )
            if client is not None and _HAS_LOCAL_OPENENV:
                action = parse_action_from_completion(text)
                if action is None:
                    r = 0.0
                else:
                    client.reset(task_id=tid, max_turns=max_turns, scope=scope)
                    r = float(client.step(action).reward)
            else:
                act_dict = parse_action_dict(text)
                if act_dict is None:
                    r = 0.0
                elif openenv_url:
                    try:
                        with httpx.Client(base_url=openenv_url.rstrip("/"), timeout=20.0) as hc:
                            hc.post("/reset", json={"task_id": tid, "max_turns": max_turns, "scope": scope}).raise_for_status()
                            sr = hc.post("/step", json=act_dict)
                            sr.raise_for_status()
                            r = float(sr.json()["reward"])
                    except Exception:
                        r = _embedded_fallback_score((tasks_by_id or {})[tid], act_dict, scope) if tasks_by_id and tid in tasks_by_id else 0.0
                elif tasks_by_id and tid in tasks_by_id:
                    r = _embedded_fallback_score(tasks_by_id[tid], act_dict, scope)
                else:
                    r = 0.0

            rewards.append(r)
            if trace_rows is not None:
                trace_rows.append(
                    {
                        "schema_version": "m2m2.hf_rl_trace.v1",
                        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "run_id": run_id,
                        "task_id": tid,
                        "scope": scope,
                        "reward": r,
                    }
                )
        return rewards

    return openenv_visual_reward


def run_trl_grpo(
    config_path: Path | None = None,
    *,
    overrides: dict[str, Any] | None = None,
    output_dir: Path,
    run_id: str,
    dry_run: bool = False,
) -> dict[str, Any]:
    cfg: dict[str, Any] = load_yaml_config(config_path) if config_path and Path(config_path).is_file() else {}
    if overrides:
        cfg.update({k: v for k, v in overrides.items() if v is not None})

    scope = str(cfg.get("scope", "spec_and_code"))
    max_turns = int(cfg.get("max_turns", 1))
    dataset_repo = str(cfg.get("dataset_repo", "HarleyCooper/math-to-manim-neon-rl"))
    trace_repo = str(cfg.get("trace_dataset_repo", "HarleyCooper/math-to-manim-rl-traces"))
    space_url = str(cfg.get("openenv_space_url") or "").strip()
    model_id = str(cfg.get("model_name_or_path", "Qwen/Qwen2.5-1.5B-Instruct"))

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    trace_rows: list[dict[str, Any]] = []
    client = None
    sink = None
    tracker = None

    if _HAS_LOCAL_OPENENV:
        sink = HFTraceSink(Path(output_dir) / "traces", dataset_repo_id=trace_repo)
        tracker = TrackioLogger(
            project=str(cfg.get("trackio_project", "math-to-manim-hf-rl")),
            space_id=str(cfg.get("trackio_space_id", "HarleyCooper/math-to-manim-trackio")),
            enabled=not dry_run,
            local_fallback_path=Path(output_dir) / "trackio_metrics.jsonl",
        )
        local_env = None if space_url else ManimVisualOpenEnv(trace_sink=sink, trackio_logger=tracker, run_id=run_id, model_id=model_id)
        client = ManimOpenEnvClient(base_url=space_url or None, local_env=local_env)

    if dry_run:
        ds = build_trl_train_dataset(split="train", scope=scope, max_turns=max_turns, dataset_repo=dataset_repo)
        if client is not None:
            client.close()
        return {
            "dry_run": True,
            "config": cfg,
            "dataset_size": len(ds),
            "report_to": "trackio",
            "openenv_target": space_url or ("in-process" if _HAS_LOCAL_OPENENV else "embedded-fallback"),
        }

    from trl import GRPOConfig, GRPOTrainer  # type: ignore[import-not-found]

    if tracker is not None:
        tracker.init(run_name=run_id, config=cfg)

    try:
        all_tasks = _load_tasks_any_source(dataset_repo)
        tasks_by_id = {t["task_id"]: t for t in all_tasks}
        train_ds = build_trl_train_dataset(split="train", scope=scope, max_turns=max_turns, dataset_repo=dataset_repo)
        reward_fn = make_openenv_reward_func(
            client=client,
            tasks_by_id=tasks_by_id,
            openenv_url=space_url,
            scope=scope,
            max_turns=max_turns,
            trace_rows=trace_rows,
            run_id=run_id,
        )
        grpo_cfg = GRPOConfig(
            output_dir=str(output_dir),
            learning_rate=float(cfg.get("learning_rate", 1e-6)),
            per_device_train_batch_size=int(cfg.get("per_device_train_batch_size", 2)),
            num_generations=int(cfg.get("num_generations", 2)),
            max_steps=int(cfg.get("max_steps", 5)),
            seed=int(cfg.get("seed", 20261206)),
            report_to="none",
        )
        trainer = GRPOTrainer(
            model=model_id,
            reward_funcs=[reward_fn],
            args=grpo_cfg,
            train_dataset=train_ds,
        )
        trainer.train()

        trace_file = Path(output_dir) / "job_traces.jsonl"
        if trace_rows:
            trace_file.write_text("\n".join(json.dumps(r) for r in trace_rows) + "\n", encoding="utf-8")
            if os.getenv("HF_TOKEN") and trace_repo:
                try:
                    from huggingface_hub import HfApi

                    api = HfApi(token=os.getenv("HF_TOKEN"))
                    api.create_repo(repo_id=trace_repo, repo_type="dataset", exist_ok=True)
                    api.upload_file(
                        path_or_fileobj=str(trace_file),
                        path_in_repo=f"runs/{run_id}/traces.jsonl",
                        repo_id=trace_repo,
                        repo_type="dataset",
                        commit_message=f"Upload GRPO traces for {run_id}",
                    )
                except Exception as exc:
                    print(f"trace upload warning: {type(exc).__name__}", file=sys.stderr)

        return {
            "dry_run": False,
            "output_dir": str(output_dir),
            "trace_count": len(sink.load_all()) if sink is not None else len(trace_rows),
        }
    finally:
        if tracker is not None:
            tracker.finish()
        if client is not None:
            client.close()


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="TRL GRPO + OpenEnv + Trackio trainer")
    parser.add_argument("--config", default=None, help="Optional path to local YAML config")
    parser.add_argument("--model", dest="model_name_or_path", default=None)
    parser.add_argument("--scope", default=None)
    parser.add_argument("--max-turns", type=int, default=None)
    parser.add_argument("--max-steps", type=int, default=None)
    parser.add_argument("--batch-size", dest="per_device_train_batch_size", type=int, default=None)
    parser.add_argument("--num-generations", type=int, default=None)
    parser.add_argument("--lr", dest="learning_rate", type=float, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--dataset-repo", default=None)
    parser.add_argument("--trace-repo", dest="trace_dataset_repo", default=None)
    parser.add_argument("--trackio-space", dest="trackio_space_id", default=None)
    parser.add_argument("--openenv-url", dest="openenv_space_url", default=None)
    parser.add_argument("--output-dir", default="/tmp/m2m2_hf_grpo_out")
    parser.add_argument("--run-id", default="hf-grpo-run")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    overrides = {
        k: getattr(args, k)
        for k in (
            "model_name_or_path",
            "scope",
            "max_turns",
            "max_steps",
            "per_device_train_batch_size",
            "num_generations",
            "learning_rate",
            "seed",
            "dataset_repo",
            "trace_dataset_repo",
            "trackio_space_id",
            "openenv_space_url",
        )
    }
    res = run_trl_grpo(
        Path(args.config) if args.config else None,
        overrides=overrides,
        output_dir=Path(args.output_dir),
        run_id=args.run_id,
        dry_run=args.dry_run,
    )
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
