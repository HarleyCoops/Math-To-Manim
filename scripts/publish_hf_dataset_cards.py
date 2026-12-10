"""Build clean, schema-validated Parquet splits and rich Dataset Cards (`README.md`)
for both Hugging Face datasets:
  1. `HarleyCooper/math-to-manim-rl-traces`
  2. `HarleyCooper/math-to-manim-neon-rl`

Eliminates Hugging Face Dataset Viewer `StreamingRowsError` / `CastError` caused by
mixing summary `.json` files with row-level `.jsonl` files or empty `metadata: {}` structs.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

# Use standard HTTPS LFS upload instead of Rust hf_xet on Windows TLS stores
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
try:
    import truststore  # type: ignore[import-not-found]

    truststore.inject_into_ssl()
except Exception:
    pass

from datasets import Dataset, Features, Value
from huggingface_hub import CommitOperationAdd, CommitOperationDelete, HfApi

REPO_ROOT = Path(__file__).resolve().parents[1]

TRACE_FEATURES = Features(
    {
        "schema_version": Value("string"),
        "timestamp_utc": Value("string"),
        "run_id": Value("string"),
        "episode_id": Value("string"),
        "task_id": Value("string"),
        "split": Value("string"),
        "turn": Value("int64"),
        "scope": Value("string"),
        "model_id": Value("string"),
        "eligible": Value("bool"),
        "ineligible_reason": Value("string"),
        "openenv_reward": Value("float64"),
        "manim_ocr_reward": Value("float64"),
        "manim_ocr_verdicts": Value("string"),
        "framing_score": Value("float64"),
        "legibility_score": Value("float64"),
        "focus_score": Value("float64"),
        "visual_preference_score": Value("float64"),
        "metadata_json": Value("string"),
    }
)

TASK_FEATURES = Features(
    {
        "task_id": Value("string"),
        "split": Value("string"),
        "defect_family": Value("string"),
        "scene_name": Value("string"),
        "baseline_code": Value("string"),
        "contract_json": Value("string"),
        "baseline_scene_spec_json": Value("string"),
    }
)


def _build_unified_trace_rows() -> list[dict[str, Any]]:
    sc_dir = REPO_ROOT / "docs" / "showcase" / "yamabe-exotic-four-sphere"
    ref_jsonl = sc_dir / "hf_openenv_trajectory.jsonl"
    qwen_jsonl = sc_dir / "qwen_live_traces.jsonl"
    prime_ledger = json.loads((sc_dir / "prime_reward_ledger.json").read_text(encoding="utf-8"))
    qwen_summary = json.loads((sc_dir / "qwen_live_rollouts_summary.json").read_text(encoding="utf-8"))

    prime_arms = prime_ledger.get("prime_intellect_eval", {})
    turn_to_arm = {
        1: prime_arms.get("turn_1_exploit_comment_only", {}),
        2: prime_arms.get("turn_2_partial_code_only", {}),
        3: prime_arms.get("turn_3_repaired_spec_and_code", {}),
    }

    rows: list[dict[str, Any]] = []

    # 1. Reference 3-turn benchmark trajectory (exploit -> partial -> full repair)
    if ref_jsonl.is_file():
        for line in ref_jsonl.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            t_num = int(r.get("turn", 1))
            arm = turn_to_arm.get(t_num, {})
            rows.append(
                {
                    "schema_version": "m2m2.hf_rl_trace.v2",
                    "timestamp_utc": str(r.get("timestamp_utc", "")),
                    "run_id": str(r.get("run_id", "")),
                    "episode_id": str(r.get("episode_id", "")),
                    "task_id": str(r.get("task_id", "")),
                    "split": str(r.get("split", "test")),
                    "turn": t_num,
                    "scope": str(r.get("scope", "")),
                    "model_id": str(r.get("model_id", "reference-benchmark-policy")),
                    "eligible": bool(r.get("eligible", False)),
                    "ineligible_reason": str(r.get("ineligible_reason") or ""),
                    "openenv_reward": round(float(r.get("reward", 0.0)), 4),
                    "manim_ocr_reward": round(float(arm.get("reward", 0.0)), 4),
                    "manim_ocr_verdicts": json.dumps(arm.get("judge_verdicts", [])),
                    "framing_score": round(float(r.get("framing_score", 0.0)), 4),
                    "legibility_score": round(float(r.get("legibility_score", 0.0)), 4),
                    "focus_score": round(float(r.get("focus_score", 0.0)), 4),
                    "visual_preference_score": round(float(r.get("visual_preference_score", 0.0)), 4),
                    "metadata_json": json.dumps({"role": "reference_3_turn_trajectory"}),
                }
            )

    # 2. Live Qwen/Qwen3-Coder-Next & Qwen/Qwen4-35B-A3B rollouts
    yamabe_qwen = qwen_summary.get("yamabe_rollouts", {})
    if qwen_jsonl.is_file():
        for line in qwen_jsonl.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            mid = str(r.get("model_id", ""))
            tid = str(r.get("task_id", ""))
            t_num = int(r.get("turn", 1))
            elig = bool(r.get("eligible", False))

            m_ocr_reward = -1.0
            m_verdicts: list[str] = []
            if tid == "yamabe_exotic_invariant.compound_crowding" and mid in yamabe_qwen:
                p_eval = yamabe_qwen[mid].get("prime_manim_ocr_eval") or {}
                if elig and p_eval:
                    m_ocr_reward = round(float(p_eval.get("reward", 0.0)), 4)
                    m_verdicts = list(p_eval.get("judge_verdicts") or [])
                elif not elig:
                    m_ocr_reward = 0.0
                    m_verdicts = ["loss", "loss"]

            rows.append(
                {
                    "schema_version": "m2m2.hf_rl_trace.v2",
                    "timestamp_utc": str(r.get("timestamp_utc", "")),
                    "run_id": str(r.get("run_id", "")),
                    "episode_id": str(r.get("episode_id", "")),
                    "task_id": tid,
                    "split": str(r.get("split", "test")),
                    "turn": t_num,
                    "scope": str(r.get("scope", "")),
                    "model_id": mid,
                    "eligible": elig,
                    "ineligible_reason": str(r.get("ineligible_reason") or ""),
                    "openenv_reward": round(float(r.get("reward", 0.0)), 4),
                    "manim_ocr_reward": m_ocr_reward,
                    "manim_ocr_verdicts": json.dumps(m_verdicts),
                    "framing_score": round(float(r.get("framing_score", 0.0)), 4),
                    "legibility_score": round(float(r.get("legibility_score", 0.0)), 4),
                    "focus_score": round(float(r.get("focus_score", 0.0)), 4),
                    "visual_preference_score": round(float(r.get("visual_preference_score", 0.0)), 4),
                    "metadata_json": json.dumps(
                        {
                            "live_router": True,
                            "manim_ocr_evaluated": m_ocr_reward >= 0.0,
                        }
                    ),
                }
            )
    return rows


TRACES_CARD_MD = """---
license: mit
task_categories:
  - reinforcement-learning
  - text-generation
language:
  - en
tags:
  - math-to-manim
  - manim
  - openenv
  - trl
  - grpo
  - qwen4
  - qwen3-coder
  - gemini-4
pretty_name: Math-To-Manim Visual Improvement RL Traces
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files:
      - split: train
        path: data/traces.parquet
---

# Math-To-Manim Visual Improvement RL Traces

Live multi-turn reinforcement learning rollout traces from **[Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim)** across the **100% Hugging Face OpenEnv Silo** ([`HarleyCooper/math-to-manim-openenv`](https://huggingface.co/spaces/HarleyCooper/math-to-manim-openenv)) and the render-grounded **Manim + FFmpeg + Tesseract OCR** visual improvement evaluator.

![Live Visual RL Trajectory on the Exact Yamabe Invariant of an Exotic Four-Sphere](assets/yamabe-rl-trajectory.png)

## Highlighted Result: Using Traces to Build a Better Harness

Evaluating **`Qwen/Qwen3-Coder-Next`** and **`Qwen/Qwen4-35B-A3B`** on the December 4–5, 2026 OpenAI preprint task (`yamabe_exotic_invariant.compound_crowding`, $Y(X) = -8\\sqrt{2}\\,\\pi \\approx -35.54$) uncovered a real reward-hacking / false-positive gap:

1. **Initial false positive caught by real Manim rendering:** On its first unguarded run, `Qwen/Qwen3-Coder-Next` wrote `'Y(X) = -8\\sqrt{2}\\,\\pi \\approx -35.54'` without a Python raw string `r'...'`, turning `\\a` in `\\approx` into ASCII BEL (`\\x07`). Static `ast.parse` accepted it (`0.9513`), while the real Manim + LaTeX render gate rejected it (`0.0000`).
2. **Harness hardened from the trace:** Inspecting the trace led directly to a control-character `MathTex`/`Tex` guard in `hf_manim_openenv/scoring.py`.
3. **Turn-2 self-repair into verified Manim + OCR wins:**
   - **`Qwen/Qwen3-Coder-Next`:** Turn 1 caught (`0.0000`, `unescaped control character in MathTex/Tex string`) $\\rightarrow$ Turn 2 fixed raw strings (`0.9513` OpenEnv, **`0.6784` `["win","win"]`** real Manim + Tesseract OCR).
   - **`Qwen/Qwen4-35B-A3B`** *(Dec 3, 2026 MoE)*: Turn 1 (`0.0000`) $\\rightarrow$ Turn 2 **`0.9513`** OpenEnv and **`0.6799` `["win","win"]`** real Manim + Tesseract OCR.

## Scoring & Judge Architecture

- **`openenv_reward` (`[0, 1]`):** 100% programmatic AST safety + rendered `Text`/`Tex`/`MathTex` mobject gate (blocks `# comment` reward hacking and unescaped LaTeX control characters) + `SceneSpec` framing, legibility, and camera-focus geometry rubric.
- **`manim_ocr_reward` (`[0, 1]`, `-1.0` when not rendered locally):** 70% real Manim video render + FFmpeg frame extraction + **Tesseract OCR** (`0.25` framing + `0.25` OCR legibility + `0.20` camera focus occupancy) + 30% order-swapped `(A,B)` / `(B,A)` pairwise visual comparison (`manim_ocr_verdicts`).

## Load with `datasets`

```python
from datasets import load_dataset

ds = load_dataset("HarleyCooper/math-to-manim-rl-traces", split="train")
for row in ds:
    print(row["model_id"], row["task_id"], f"turn={row['turn']}", row["openenv_reward"], row["manim_ocr_reward"])
```

## Related Links

- **GitHub Repository:** [HarleyCoops/Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim)
- **Live OpenEnv Space:** [HarleyCooper/math-to-manim-openenv](https://huggingface.co/spaces/HarleyCooper/math-to-manim-openenv)
- **Task Dataset (`144` grouped tasks):** [HarleyCooper/math-to-manim-neon-rl](https://huggingface.co/datasets/HarleyCooper/math-to-manim-neon-rl)
"""


TASKS_CARD_MD = """---
license: mit
task_categories:
  - reinforcement-learning
  - text-generation
language:
  - en
tags:
  - math-to-manim
  - manim
  - openenv
  - trl
  - grpo
  - gemini-4-neon
pretty_name: Math-To-Manim Visual Improvement RL Tasks (144 Grouped Scenes)
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files:
      - split: train
        path: data/train.parquet
      - split: validation
        path: data/validation.parquet
      - split: test
        path: data/test.parquet
---

# Math-To-Manim Visual Improvement RL Tasks

Grouped visual-improvement reinforcement learning benchmark (`144` tasks: `96` train / `24` validation / `24` test with zero base-scene leakage across splits) for **[Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim)**.

![Math-To-Manim End-to-End Architecture](assets/pipeline-overview.png)

## Dataset Structure

Each row provides a controlled degraded Manim scene (`off_frame_placement`, `text_formula_crowding`, `below_readability_threshold`, `excessive_simultaneous_objects`, `absent_or_weak_zoom`, or `temporal_stacking`) paired with an immutable `EducationalContract` (`contract_json`) and editable `baseline_scene_spec_json` + `baseline_code`.

- **`train`:** 96 tasks (12 base mathematical scenes $\\times$ 8 visual corruptions)
- **`validation`:** 24 tasks (3 held-out base scenes $\\times$ 8 visual corruptions)
- **`test`:** 24 tasks (3 held-out base scenes $\\times$ 8 visual corruptions)

## Load with `datasets`

```python
from datasets import load_dataset

ds = load_dataset("HarleyCooper/math-to-manim-neon-rl")
print(ds)
```

## Related Links

- **GitHub Repository:** [HarleyCoops/Math-To-Manim](https://github.com/HarleyCoops/Math-To-Manim)
- **Rollout Traces Dataset:** [HarleyCooper/math-to-manim-rl-traces](https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces)
- **Live OpenEnv Space:** [HarleyCooper/math-to-manim-openenv](https://huggingface.co/spaces/HarleyCooper/math-to-manim-openenv)
"""


def publish_traces_repo(api: HfApi, *, dry_run: bool = False) -> int:
    repo_id = "HarleyCooper/math-to-manim-rl-traces"
    rows = _build_unified_trace_rows()
    ds = Dataset.from_list(rows, features=TRACE_FEATURES)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        pq_path = tmp_dir / "traces.parquet"
        jsonl_path = tmp_dir / "traces.jsonl"
        readme_path = tmp_dir / "README.md"

        ds.to_parquet(str(pq_path))
        jsonl_path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        readme_path.write_text(TRACES_CARD_MD, encoding="utf-8")

        # Also update local showcase copy with uniform v2 schema
        local_canonical = REPO_ROOT / "docs" / "showcase" / "yamabe-exotic-four-sphere" / "unified_hf_traces.jsonl"
        shutil.copy2(jsonl_path, local_canonical)

        if dry_run:
            return len(rows)

        existing = set(api.list_repo_files(repo_id=repo_id, repo_type="dataset"))
        ops: list[Any] = [
            CommitOperationAdd(path_in_repo="README.md", path_or_fileobj=str(readme_path)),
            CommitOperationAdd(path_in_repo="data/traces.parquet", path_or_fileobj=str(pq_path)),
            CommitOperationAdd(path_in_repo="traces.jsonl", path_or_fileobj=str(jsonl_path)),
        ]
        traj_img = REPO_ROOT / "docs" / "showcase" / "assets" / "yamabe-rl-trajectory.png"
        if traj_img.is_file():
            ops.append(CommitOperationAdd(path_in_repo="assets/yamabe-rl-trajectory.png", path_or_fileobj=str(traj_img)))

        for stale in ("qwen_live_rollouts_summary.json", "qwen_live_traces.jsonl", "yamabe_exotic_four_sphere_traces.jsonl"):
            if stale in existing:
                ops.append(CommitOperationDelete(path_in_repo=stale))

        api.create_commit(
            repo_id=repo_id,
            repo_type="dataset",
            operations=ops,
            commit_message="Fix Dataset Viewer schema (typed Parquet + uniform TraceRecord v2) and add Dataset Card",
        )
    return len(rows)


def publish_tasks_repo(api: HfApi, *, dry_run: bool = False) -> int:
    repo_id = "HarleyCooper/math-to-manim-neon-rl"
    tasks_jsonl = REPO_ROOT / "environments" / "hf_manim_openenv" / "hf_manim_openenv" / "data" / "tasks.jsonl"
    raw_tasks = [json.loads(ln) for ln in tasks_jsonl.read_text(encoding="utf-8").splitlines() if ln.strip()]

    by_split: dict[str, list[dict[str, Any]]] = {"train": [], "validation": [], "test": []}
    for t in raw_tasks:
        sp = str(t.get("split", "train"))
        by_split.setdefault(sp, []).append(
            {
                "task_id": str(t["task_id"]),
                "split": sp,
                "defect_family": str(t["defect_family"]),
                "scene_name": str(t["scene_name"]),
                "baseline_code": str(t["baseline_code"]),
                "contract_json": json.dumps(t["contract"], sort_keys=True),
                "baseline_scene_spec_json": json.dumps(t["baseline_scene_spec"], sort_keys=True),
            }
        )

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        readme_path = tmp_dir / "README.md"
        readme_path.write_text(TASKS_CARD_MD, encoding="utf-8")

        ops: list[Any] = [
            CommitOperationAdd(path_in_repo="README.md", path_or_fileobj=str(readme_path)),
            CommitOperationAdd(path_in_repo="tasks.jsonl", path_or_fileobj=str(tasks_jsonl)),
        ]
        for sp_name, sp_rows in by_split.items():
            pq_file = tmp_dir / f"{sp_name}.parquet"
            Dataset.from_list(sp_rows, features=TASK_FEATURES).to_parquet(str(pq_file))
            ops.append(CommitOperationAdd(path_in_repo=f"data/{sp_name}.parquet", path_or_fileobj=str(pq_file)))

        arch_img = REPO_ROOT / "docs" / "showcase" / "assets" / "pipeline-overview.png"
        if arch_img.is_file():
            ops.append(CommitOperationAdd(path_in_repo="assets/pipeline-overview.png", path_or_fileobj=str(arch_img)))

        if dry_run:
            return len(raw_tasks)

        existing = set(api.list_repo_files(repo_id=repo_id, repo_type="dataset"))
        for stale in ("neon_exports/manifest.json", "neon_exports/traces.jsonl", "neon_exports/tasks.jsonl", "neon_exports/README.md"):
            if stale in existing:
                ops.append(CommitOperationDelete(path_in_repo=stale))

        api.create_commit(
            repo_id=repo_id,
            repo_type="dataset",
            operations=ops,
            commit_message="Add typed train/validation/test Parquet splits and Dataset Card for HF Dataset Viewer",
        )
    return len(raw_tasks)


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish clean Parquet splits and Dataset Cards to HF Hub")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    api = HfApi()
    n_traces = publish_traces_repo(api, dry_run=args.dry_run)
    print(f"[hf-cards] HarleyCooper/math-to-manim-rl-traces: {n_traces} uniform trace rows ready")
    n_tasks = publish_tasks_repo(api, dry_run=args.dry_run)
    print(f"[hf-cards] HarleyCooper/math-to-manim-neon-rl: {n_tasks} uniform task rows ready")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
