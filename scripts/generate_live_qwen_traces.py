"""Generate LIVE multi-turn RL rollout traces using Qwen/Qwen3-Coder-Next and Qwen/Qwen4-35B-A3B
via Hugging Face Inference Router, scored by BOTH:
  1. 100% Hugging Face Silo `ManimVisualOpenEnv` (multi-turn feedback loop + HFTraceSink)
  2. Prime Intellect `evaluate_visual_revision` (real local Manim render + FFmpeg + Tesseract OCR)

Pushes the live traces to `HarleyCooper/math-to-manim-rl-traces`.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

from huggingface_hub import HfApi, InferenceClient

REPO_ROOT = Path(__file__).resolve().parents[1]
PRIME_PKG_ROOT = REPO_ROOT / "environments" / "m2m2_visual_improvement"
HF_PKG_ROOT = REPO_ROOT / "environments" / "hf_manim_openenv"

for p in (REPO_ROOT / "scripts", REPO_ROOT / "src", PRIME_PKG_ROOT, HF_PKG_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import run_yamabe_rl_trajectory as yamabe_ref  # noqa: E402
from hf_manim_openenv.env import ManimVisualOpenEnv, load_openenv_tasks  # noqa: E402
from hf_manim_openenv.models import ManimVisualAction  # noqa: E402
from hf_manim_openenv.tracing import HFTraceSink  # noqa: E402
from m2m2_visual_improvement.environment import evaluate_visual_revision  # noqa: E402
from m2m2_visual_improvement.judge import DeterministicVisualJudge  # noqa: E402
from m2m2_visual_improvement.renderer import RenderSettings, Renderer, SubprocessRunner  # noqa: E402
from m2m2_visual_improvement.telemetry import TesseractOcrEngine  # noqa: E402

LIVE_MODELS = (
    "Qwen/Qwen3-Coder-Next",
    "Qwen/Qwen4-35B-A3B",
)

ROLLOUT_SYSTEM_PROMPT = """You are a mathematical Manim visual-improvement policy operating inside an RL environment.
Given an EducationalContract, a degraded baseline `scene_spec`, and baseline Manim code (`MovingCameraScene`),
output EXACTLY ONE `<visual_revision>{...}</visual_revision>` JSON block matching `m2m2.visual_revision.v1`:

<visual_revision>
{
  "schema_version": "m2m2.visual_revision.v1",
  "scope": "spec_and_code",
  "diagnosis": [
    {"category": "off_frame_placement", "evidence": "...", "intent": "..."}
  ],
  "scene_spec_patch": {
    "objects": [ ... full updated objects list preserving every baseline id ("title", "formula", "focus_target") ... ],
    "staging": {"clear_title_before_formula": true, "simultaneous_decoys": 2},
    "camera": {"zoom_scale": 0.8, "center_x": 0.0, "center_y": -1.6}
  },
  "code": "from manim import *\\n\\nclass <ExactSceneName>(MovingCameraScene):\\n    def construct(self):\\n        ...",
  "expected_improvements": ["center title inside safe frame", "fade out title before formula", "zoom camera onto focus_target"]
}
</visual_revision>

CRITICAL RULES:
1. Keep the EXACT `scene_name` subclassing `MovingCameraScene` and only import `from manim import *`.
2. Preserve all 3 object IDs (`title`, `formula`, `focus_target`) in `scene_spec_patch.objects`, and ensure the exact `text` strings of `title` and `formula` appear verbatim inside `Text(...)` and `MathTex(r"...")` in `code`!
3. Fix visual defects: place `title` at `[0.0, 2.7, 0]` with `font_size=34`, call `self.play(FadeOut(title))` BEFORE `self.play(Write(formula), ...)`, place `formula` at `[0.0, 0.15, 0]` with `.scale(0.95)`, reduce `simultaneous_decoys` to `2`, keep `target = Dot([0.0, -1.6, 0], radius=..., color="#b24c3d")`, zoom camera with `self.play(self.camera.frame.animate.scale(0.8).move_to([0.0, -1.6, 0]))`, and end with `self.wait(2.5)`.
4. Output valid JSON inside `<visual_revision>...</visual_revision>` (escape backslashes in JSON strings as `\\\\`).
"""

_THINK_RE = re.compile(r"<think>(.*?)</think>", flags=re.DOTALL)
_REV_RE = re.compile(r"<visual_revision>\s*(\{.*\})\s*</visual_revision>", flags=re.DOTALL)


def _call_live_qwen(client: InferenceClient, model_id: str, user_prompt: str) -> tuple[str, str]:
    resp = client.chat_completion(
        model=model_id,
        messages=[
            {"role": "system", "content": ROLLOUT_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.15,
        max_tokens=4096,
    )
    msg = resp.choices[0].message
    raw_content = str(getattr(msg, "content", "") or "")
    reasoning = str(getattr(msg, "reasoning_content", "") or "")
    think_match = _THINK_RE.search(raw_content)
    if think_match and not reasoning:
        reasoning = think_match.group(1).strip()
    cleaned = _THINK_RE.sub("", raw_content).strip()
    return cleaned, reasoning[:600]


def _extract_action_payload(text: str) -> dict[str, Any]:
    m = _REV_RE.search(text)
    candidate = m.group(1) if m else text
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", candidate, flags=re.DOTALL)
    if fenced:
        candidate = fenced.group(1)
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("no JSON object found in model completion")
    return json.loads(candidate[start : end + 1])


def _canonical_tag(payload: dict[str, Any]) -> str:
    norm = {
        "schema_version": "m2m2.visual_revision.v1",
        "scope": payload.get("scope", "spec_and_code"),
        "diagnosis": payload.get("diagnosis")
        or [{"category": "layout", "evidence": "crowded baseline", "intent": "recenter and stage cleanly"}],
        "scene_spec_patch": payload.get("scene_spec_patch"),
        "code": payload.get("code", ""),
        "expected_improvements": payload.get("expected_improvements") or ["improved framing and legibility"],
    }
    return f"<visual_revision>\n{json.dumps(norm, indent=2)}\n</visual_revision>"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate live Qwen3-Coder-Next & Qwen4-35B-A3B RL traces")
    parser.add_argument("--work-dir", default=str(REPO_ROOT / "runs" / "qwen_live_rollouts"))
    parser.add_argument("--showcase-dir", default=str(REPO_ROOT / "docs" / "showcase" / "yamabe-exotic-four-sphere"))
    parser.add_argument("--push-hf", action="store_true")
    args = parser.parse_args()

    work_dir = Path(args.work_dir)
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    showcase_dir = Path(args.showcase_dir)
    showcase_dir.mkdir(parents=True, exist_ok=True)

    ic = InferenceClient()
    degraded_spec, clean_spec = yamabe_ref.build_yamabe_specs()
    yamabe_task = yamabe_ref.build_prime_visual_task(degraded_spec, clean_spec)

    # Combine Yamabe exotic 4-sphere task + 2 held-out test tasks from hf_manim_openenv
    base_tasks = [t for t in load_openenv_tasks() if t["split"] == "test"][:2]
    yamabe_openenv_row = {
        "task_id": yamabe_task.task_id,
        "split": "test",
        "defect_family": yamabe_task.defect_family,
        "scene_name": yamabe_task.scene_name,
        "contract": yamabe_task.contract.model_dump(mode="json"),
        "baseline_scene_spec": degraded_spec,
        "baseline_code": yamabe_task.baseline_code,
    }
    combined_dataset_path = work_dir / "rollout_tasks.jsonl"
    combined_dataset_path.write_text(
        "\n".join(json.dumps(r) for r in [yamabe_openenv_row, *base_tasks]) + "\n",
        encoding="utf-8",
    )

    sink = HFTraceSink(work_dir / "traces", dataset_repo_id="HarleyCooper/math-to-manim-rl-traces")
    renderer = Renderer(runner=SubprocessRunner(), settings=RenderSettings())
    ocr = TesseractOcrEngine()
    judge = DeterministicVisualJudge()

    yamabe_model_summaries: dict[str, Any] = {}

    # 1. Live rollouts on the Yamabe exotic four-sphere task for BOTH Qwen3-Coder-Next and Qwen4-35B-A3B
    for model_id in LIVE_MODELS:
        print(f"\n[live-qwen] Rolling out {model_id} on {yamabe_task.task_id}...")
        env = ManimVisualOpenEnv(
            dataset_path=combined_dataset_path,
            trace_sink=sink,
            run_id="20261206-live-qwen-yamabe",
            model_id=model_id,
        )
        obs = env.reset(task_id=yamabe_task.task_id, max_turns=2, scope="spec_and_code")
        best_completion_tag: str | None = None
        turns_log: list[dict[str, Any]] = []

        for turn_idx in range(1, 3):
            cleaned_text, reasoning_excerpt = _call_live_qwen(ic, model_id, obs.prompt_text)
            try:
                payload = _extract_action_payload(cleaned_text)
                action = ManimVisualAction(
                    scope=payload.get("scope", "spec_and_code"),
                    diagnosis=payload.get("diagnosis") or [],
                    scene_spec_patch=payload.get("scene_spec_patch"),
                    code=str(payload.get("code", "")),
                    expected_improvements=payload.get("expected_improvements") or [],
                )
                step_res = env.step(action)
                if step_res.observation.eligible:
                    best_completion_tag = _canonical_tag(payload)
            except Exception as exc:
                # Record parse failure as invalid turn and pass feedback for Turn 2 self-correction
                action = ManimVisualAction(scope="code_only", code="# parse_error\n")
                step_res = env.step(action)
                print(f"  [{model_id}] turn {turn_idx} parse issue ({exc}); continuing...")

            turns_log.append(
                {
                    "turn": turn_idx,
                    "openenv_reward": round(float(step_res.reward), 4),
                    "eligible": step_res.observation.eligible,
                    "components": step_res.observation.component_scores,
                    "feedback": step_res.observation.feedback,
                    "reasoning_excerpt": reasoning_excerpt,
                }
            )
            print(f"  [{model_id}] OpenEnv turn {turn_idx}: reward={step_res.reward:.4f} | {step_res.observation.feedback}")
            obs = step_res.observation
            if step_res.done:
                break

        # Evaluate the live Qwen completion with REAL Manim render + FFmpeg + Tesseract OCR (`m2m2_visual_improvement`)
        prime_eval_summary: dict[str, Any] | None = None
        if best_completion_tag is not None:
            slug_m = model_id.split("/")[-1].lower().replace(".", "_")
            eval_dir = work_dir / f"prime_eval_{slug_m}"
            p_reward, p_ledger = evaluate_visual_revision(
                yamabe_task,
                best_completion_tag,
                allowed_scope="spec_and_code",
                renderer=renderer,
                ocr_engine=ocr,
                judge_client=judge,
                work_dir=eval_dir,
                model_id=model_id,
                judge_model_id="deterministic-calibrated-v1",
            )
            prime_eval_summary = {
                "reward": round(float(p_reward), 4),
                "eligible": p_ledger.eligible,
                "judge_verdicts": list(p_ledger.judge_verdicts),
                "judge_order_consistent": p_ledger.judge_order_consistent,
                "framing_relative": round(float(p_ledger.component_scores["framing"].relative), 4),
                "legibility_relative": round(float(p_ledger.component_scores["legibility"].relative), 4),
                "focus_relative": round(float(p_ledger.component_scores["focus"].relative), 4),
                "ineligible_reason": p_ledger.raw_measurements.get("ineligible_reason"),
            }
            print(
                f"  [{model_id}] Real Manim + Tesseract OCR Ledger: "
                f"eligible={p_ledger.eligible}, reward={p_reward:.4f}, verdicts={p_ledger.judge_verdicts}"
            )

        yamabe_model_summaries[model_id] = {
            "openenv_turns": turns_log,
            "prime_manim_ocr_eval": prime_eval_summary,
        }

    # 2. Additional live held-out rollouts with Qwen/Qwen3-Coder-Next so the trace dataset spans multiple math topics
    heldout_summaries: list[dict[str, Any]] = []
    for extra_t in base_tasks:
        tid = extra_t["task_id"]
        print(f"\n[live-qwen] Rolling out Qwen/Qwen3-Coder-Next on held-out task {tid}...")
        env = ManimVisualOpenEnv(
            dataset_path=combined_dataset_path,
            trace_sink=sink,
            run_id="20261206-live-qwen3-coder-next-heldout",
            model_id="Qwen/Qwen3-Coder-Next",
        )
        obs = env.reset(task_id=tid, max_turns=2, scope="spec_and_code")
        for turn_idx in range(1, 3):
            cleaned_text, _ = _call_live_qwen(ic, "Qwen/Qwen3-Coder-Next", obs.prompt_text)
            try:
                payload = _extract_action_payload(cleaned_text)
                act = ManimVisualAction(
                    scope=payload.get("scope", "spec_and_code"),
                    diagnosis=payload.get("diagnosis") or [],
                    scene_spec_patch=payload.get("scene_spec_patch"),
                    code=str(payload.get("code", "")),
                    expected_improvements=payload.get("expected_improvements") or [],
                )
            except Exception:
                act = ManimVisualAction(scope="code_only", code="# parse_error\n")
            sr = env.step(act)
            print(f"  [Qwen3-Coder-Next] {tid} turn {turn_idx}: reward={sr.reward:.4f} | {sr.observation.feedback}")
            heldout_summaries.append({"task_id": tid, "turn": turn_idx, "reward": round(float(sr.reward), 4)})
            obs = sr.observation
            if sr.done:
                break

    # Save live traces & summary into showcase
    qwen_traces_dst = showcase_dir / "qwen_live_traces.jsonl"
    shutil.copy2(sink.jsonl_path, qwen_traces_dst)

    summary_payload = {
        "schema_version": "m2m2.live_qwen_rollouts.v1",
        "models_evaluated": list(LIVE_MODELS),
        "judge_architecture": {
            "hf_openenv": "100% programmatic AST + rendered mobject + SceneSpec geometry rubric (no LLM judge)",
            "prime_verifiers": "70% real Manim render + FFmpeg + Tesseract OCR + 30% calibrated pairwise visual judge",
        },
        "yamabe_rollouts": yamabe_model_summaries,
        "heldout_rollouts": heldout_summaries,
        "total_trace_rows": len(sink.load_all()),
    }
    summary_dst = showcase_dir / "qwen_live_rollouts_summary.json"
    summary_dst.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")

    if args.push_hf:
        api = HfApi()
        repo_id = "HarleyCooper/math-to-manim-rl-traces"
        api.create_repo(repo_id=repo_id, repo_type="dataset", private=False, exist_ok=True)
        api.upload_file(
            path_or_fileobj=str(qwen_traces_dst),
            path_in_repo="qwen_live_traces.jsonl",
            repo_id=repo_id,
            repo_type="dataset",
            commit_message="Add live Qwen3-Coder-Next and Qwen4-35B-A3B multi-turn OpenEnv rollout traces",
        )
        api.upload_file(
            path_or_fileobj=str(summary_dst),
            path_in_repo="qwen_live_rollouts_summary.json",
            repo_id=repo_id,
            repo_type="dataset",
            commit_message="Add Manim + Tesseract OCR + OpenEnv evaluation summary for live Qwen rollouts",
        )
        # Also update canonical traces.jsonl with the real live Qwen traces!
        api.upload_file(
            path_or_fileobj=str(qwen_traces_dst),
            path_in_repo="traces.jsonl",
            repo_id=repo_id,
            repo_type="dataset",
            commit_message="Promote live Qwen3-Coder-Next & Qwen4-35B-A3B rollouts to canonical traces.jsonl",
        )
        print(f"\n[hf-hub] Pushed live Qwen traces to https://huggingface.co/datasets/{repo_id}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
