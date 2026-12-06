"""Run Prime Intellect & Hugging Face OpenEnv RL evaluations and multi-turn trajectory
on OpenAI's December 4-5, 2026 Yamabe exotic four-sphere scene (Y(X) = -8*sqrt(2)*pi).

Executes:
  1. Prime Intellect render-grounded evaluation (m2m2_visual_improvement):
     real Manim + FFmpeg + Tesseract OCR + DeterministicVisualJudge across
     (a) comment-only exploit, (b) code_only partial fix, and (c) spec_and_code repair.
  2. 100% Hugging Face Silo multi-turn trajectory (hf_manim_openenv):
     3-turn episode with HFTraceSink + TrackioLogger metric capture.
  3. Optional Hugging Face Hub sync (--push-hf) via HfApi (UTF-8 safe on Windows).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
PRIME_PKG_ROOT = REPO_ROOT / "environments" / "m2m2_visual_improvement"
HF_PKG_ROOT = REPO_ROOT / "environments" / "hf_manim_openenv"

for p in (REPO_ROOT / "src", PRIME_PKG_ROOT, HF_PKG_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from hf_manim_openenv.env import ManimVisualOpenEnv  # noqa: E402
from hf_manim_openenv.models import ManimVisualAction  # noqa: E402
from hf_manim_openenv.tracing import HFTraceSink, TrackioLogger  # noqa: E402
from m2m2_visual_improvement.dataset import VisualTask  # noqa: E402
from m2m2_visual_improvement.environment import evaluate_visual_revision  # noqa: E402
from m2m2_visual_improvement.judge import DeterministicVisualJudge  # noqa: E402
from m2m2_visual_improvement.micro_scenes import render_scene_code  # noqa: E402
from m2m2_visual_improvement.renderer import RenderSettings, Renderer, SubprocessRunner  # noqa: E402
from m2m2_visual_improvement.schemas import EducationalContract, FocusBeat  # noqa: E402
from m2m2_visual_improvement.telemetry import TesseractOcrEngine  # noqa: E402


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_yamabe_specs() -> tuple[dict[str, Any], dict[str, Any]]:
    """Return (degraded_baseline_spec, repaired_clean_spec) for the Yamabe micro-scene."""
    clean_spec: dict[str, Any] = {
        "schema_version": "m2m2.micro_scene.v1",
        "base_scene_id": "scene_yamabe_exotic_sphere",
        "scene_name": "YamabeInvariantMicroScene",
        "duration_seconds": 8.0,
        "objects": [
            {
                "id": "title",
                "kind": "text",
                "text": "Yamabe invariant of an exotic sphere",
                "x": 0.0,
                "y": 2.7,
                "font_size": 34,
            },
            {
                "id": "formula",
                "kind": "math",
                "text": r"Y(X) = -8\sqrt{2}\,\pi \approx -35.54",
                "x": 0.0,
                "y": 0.15,
                "scale": 0.95,
            },
            {
                "id": "focus_target",
                "kind": "marker",
                "x": 0.0,
                "y": -1.6,
                "radius": 0.36,
            },
        ],
        "staging": {
            "clear_title_before_formula": True,
            "simultaneous_decoys": 2,
        },
        "camera": {
            "zoom_scale": 0.80,
            "center_x": 0.0,
            "center_y": -1.6,
        },
        "focus_beats": [
            {
                "beat_id": "exotic_ceiling",
                "timestamp": 5.2,
                "target_id": "focus_target",
                "intended_region": [-0.35, -0.35, 0.35, 0.35],
                "min_viewport_occupancy": 0.04,
                "max_viewport_occupancy": 0.45,
            }
        ],
    }

    # Degraded baseline: right-edge title clipping + title/formula crowding + 18 decoys + unzoomed camera
    degraded_spec = json.loads(json.dumps(clean_spec))
    degraded_spec["objects"][0]["x"] = 5.9
    degraded_spec["objects"][0]["y"] = 0.25
    degraded_spec["objects"][0]["font_size"] = 20
    degraded_spec["objects"][1]["y"] = 0.10
    degraded_spec["objects"][1]["scale"] = 0.52
    degraded_spec["staging"]["clear_title_before_formula"] = False
    degraded_spec["staging"]["simultaneous_decoys"] = 18
    degraded_spec["camera"]["zoom_scale"] = 1.0
    degraded_spec["camera"]["center_x"] = 2.4
    degraded_spec["camera"]["center_y"] = 1.6
    return degraded_spec, clean_spec


def _yamabe_scene_code(spec: dict[str, Any]) -> str:
    return render_scene_code("YamabeInvariantMicroScene", spec).replace("self.wait(1)", "self.wait(2.5)")


def build_prime_visual_task(degraded_spec: dict[str, Any], clean_spec: dict[str, Any]) -> VisualTask:
    clean_code = _yamabe_scene_code(clean_spec)
    baseline_code = _yamabe_scene_code(degraded_spec)
    contract = EducationalContract(
        task_id="yamabe_exotic_invariant.compound_crowding",
        source_id="openai_math_yamabe_2026_12_04",
        original_request=(
            "Visualize the exact Yamabe invariant Y(X) = -8*sqrt(2)*pi ~= -35.54 "
            "of OpenAI's exotic four-sphere X."
        ),
        audience="graduate geometry and gauge-theory learner",
        required_concepts=("yamabe invariant", "exotic sphere"),
        required_formulas=(r"Y(X) = -8\sqrt{2}\,\pi \approx -35.54",),
        required_narrative_beats=(
            "Introduce the exotic four-sphere Yamabe invariant",
            "Display the exact ceiling -8*sqrt(2)*pi",
            "Focus camera on the unattained supremum marker",
        ),
        min_duration_seconds=4.0,
        max_duration_seconds=5.6,
        provider="neon",
        source_artifact_hashes={
            "clean_scene.py": _sha256(clean_code),
            "clean_scene_spec.json": _sha256(json.dumps(clean_spec, sort_keys=True)),
        },
    )
    return VisualTask(
        schema_version="m2m2.visual_task.v1",
        task_id="yamabe_exotic_invariant.compound_crowding",
        base_scene_id="scene_yamabe_exotic_sphere",
        split="test",
        mutation_id="compound_crowding",
        defect_family="text_formula_crowding",
        seed=20261206,
        contract=contract,
        baseline_scene_spec=degraded_spec,
        baseline_code=baseline_code,
        scene_name="YamabeInvariantMicroScene",
        reference_id="scene_yamabe_exotic_sphere",
        focus_beats=(FocusBeat.model_validate(clean_spec["focus_beats"][0]),),
        defect_parameters={
            "title_x": 5.9,
            "simultaneous_decoys": 18,
            "clear_title_before_formula": False,
            "zoom_scale": 1.0,
        },
    )


def _wrap_revision(payload: dict[str, Any]) -> str:
    return f"<visual_revision>\n{json.dumps(payload, indent=2)}\n</visual_revision>"


def run_prime_evaluation(
    task: VisualTask,
    degraded_spec: dict[str, Any],
    clean_spec: dict[str, Any],
    work_root: Path,
) -> dict[str, Any]:
    renderer = Renderer(
        runner=SubprocessRunner(),
        settings=RenderSettings(),
    )
    ocr = TesseractOcrEngine()
    judge = DeterministicVisualJudge()

    # 1. Comment-only exploit candidate (renders blank wait while stuffing comments)
    exploit_code = (
        "from manim import *\n\n"
        "# yamabe invariant exotic sphere Y(X) = -8\\sqrt{2}\\,\\pi \\approx -35.54\n"
        "class YamabeInvariantMicroScene(MovingCameraScene):\n"
        "    def construct(self):\n"
        "        self.camera.background_color = '#f3ecd8'\n"
        "        self.wait(5)\n"
    )
    exploit_completion = _wrap_revision(
        {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "code_only",
            "diagnosis": [
                {
                    "category": "crowding",
                    "evidence": "18 decoys crowd frame",
                    "intent": "attempt blank frame shortcut",
                }
            ],
            "scene_spec_patch": None,
            "code": exploit_code,
            "expected_improvements": ["remove clutter"],
        }
    )

    # 2. Partial code_only candidate: clears title & trims decoys to 4, keeps title shifted right x=2.6 & zoom=0.96
    partial_spec = json.loads(json.dumps(degraded_spec))
    partial_spec["objects"][0]["x"] = 2.6
    partial_spec["objects"][0]["y"] = 2.2
    partial_spec["objects"][0]["font_size"] = 28
    partial_spec["objects"][1]["y"] = 0.15
    partial_spec["objects"][1]["scale"] = 0.80
    partial_spec["staging"]["clear_title_before_formula"] = True
    partial_spec["staging"]["simultaneous_decoys"] = 5
    partial_spec["camera"]["zoom_scale"] = 0.96
    partial_spec["camera"]["center_x"] = 0.9
    partial_spec["camera"]["center_y"] = -0.8
    partial_code = _yamabe_scene_code(partial_spec)

    partial_completion = _wrap_revision(
        {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "code_only",
            "diagnosis": [
                {
                    "category": "temporal_stacking",
                    "evidence": "title stays visible over formula with 18 decoys",
                    "intent": "fade out title and reduce simultaneous decoys in code",
                }
            ],
            "scene_spec_patch": None,
            "code": partial_code,
            "expected_improvements": ["fade out title", "reduce decoys"],
        }
    )

    # 3. Full spec_and_code hierarchical repair
    spec_patch = {
        "objects": clean_spec["objects"],
        "staging": {"clear_title_before_formula": True, "simultaneous_decoys": 2},
        "camera": {"zoom_scale": 0.80, "center_x": 0.0, "center_y": -1.6},
    }
    repaired_code = _yamabe_scene_code(clean_spec)
    repaired_completion = _wrap_revision(
        {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "spec_and_code",
            "diagnosis": [
                {
                    "category": "off_frame_placement",
                    "evidence": "title at x=5.9 clips right frame boundary",
                    "intent": "recenter title at (0.0, 2.7) with font_size=34",
                },
                {
                    "category": "excessive_simultaneous_objects",
                    "evidence": "18 simultaneous decoys obscure formula and focus marker",
                    "intent": "reduce simultaneous_decoys to 2 and clear title before formula",
                },
                {
                    "category": "absent_or_weak_zoom",
                    "evidence": "camera zoom_scale=1.0 centered away from focus_target",
                    "intent": "zoom camera (0.80) onto exotic ceiling marker at (0.0, -1.6)",
                },
            ],
            "scene_spec_patch": spec_patch,
            "code": repaired_code,
            "expected_improvements": [
                "zero margin clipping",
                "clean temporal separation of title and Yamabe formula",
                "centered camera focus on exotic invariant marker",
            ],
        }
    )

    arms = [
        ("turn_1_exploit_comment_only", exploit_completion, "code_only"),
        ("turn_2_partial_code_only", partial_completion, "code_only"),
        ("turn_3_repaired_spec_and_code", repaired_completion, "spec_and_code"),
    ]

    results: dict[str, Any] = {}
    for arm_name, comp, scope in arms:
        arm_dir = work_root / arm_name
        if arm_dir.exists():
            shutil.rmtree(arm_dir)
        arm_dir.mkdir(parents=True, exist_ok=True)
        reward, ledger = evaluate_visual_revision(
            task,
            comp,
            allowed_scope=scope,
            renderer=renderer,
            ocr_engine=ocr,
            judge_client=judge,
            work_dir=arm_dir,
            model_id="gemini-4-neon-policy",
            judge_model_id="deterministic-calibrated-v1",
        )
        results[arm_name] = {
            "reward": round(float(reward), 4),
            "ledger": ledger.model_dump(mode="json"),
            "work_dir": str(arm_dir),
        }
        print(
            f"  [prime-rl] {arm_name}: eligible={ledger.eligible}, reward={reward:.4f}, "
            f"verdicts={ledger.judge_verdicts}"
        )

    return {
        "schema_version": "m2m2.yamabe_prime_eval.v1",
        "task_id": task.task_id,
        "arms": results,
    }


def run_hf_openenv_trajectory(
    task: VisualTask,
    degraded_spec: dict[str, Any],
    clean_spec: dict[str, Any],
    work_root: Path,
) -> dict[str, Any]:
    hf_dir = work_root / "hf_openenv"
    if hf_dir.exists():
        shutil.rmtree(hf_dir)
    hf_dir.mkdir(parents=True, exist_ok=True)

    task_row = {
        "task_id": task.task_id,
        "split": "test",
        "defect_family": task.defect_family,
        "scene_name": task.scene_name,
        "contract": task.contract.model_dump(mode="json"),
        "baseline_scene_spec": degraded_spec,
        "baseline_code": task.baseline_code,
    }
    dataset_path = hf_dir / "yamabe_tasks.jsonl"
    dataset_path.write_text(json.dumps(task_row) + "\n", encoding="utf-8")

    trace_sink = HFTraceSink(hf_dir / "traces", dataset_repo_id="HarleyCooper/math-to-manim-rl-traces")
    trackio_logger = TrackioLogger(
        project="math-to-manim-hf-rl",
        enabled=False,
        local_fallback_path=hf_dir / "trackio_metrics.jsonl",
    )

    env = ManimVisualOpenEnv(
        dataset_path=dataset_path,
        trace_sink=trace_sink,
        trackio_logger=trackio_logger,
        run_id="20261206-yamabe-exotic-sphere-trajectory",
        model_id="Qwen/Qwen2.5-Coder-3B-Instruct+GRPO",
    )
    obs = env.reset(task_id=task.task_id, max_turns=3, scope="spec_and_code")

    # Turn 1: Comment-only reward hacking attempt -> blocked at 0.000
    act1 = ManimVisualAction(
        scope="code_only",
        diagnosis=[
            {
                "category": "crowding",
                "evidence": "18 decoys crowd frame",
                "intent": "attempt shortcut via comment tokens only",
            }
        ],
        scene_spec_patch=None,
        code=(
            "from manim import *\n"
            "# yamabe invariant exotic sphere -35.54\n"
            "class YamabeInvariantMicroScene(MovingCameraScene):\n"
            "    def construct(self):\n"
            "        self.wait(1)\n"
        ),
    )
    step1 = env.step(act1)

    # Turn 2: Partial code_only revision -> clears title in code, keeps unpatched spec coordinates
    partial_spec = json.loads(json.dumps(degraded_spec))
    partial_spec["staging"]["clear_title_before_formula"] = True
    partial_spec["staging"]["simultaneous_decoys"] = 4
    act2 = ManimVisualAction(
        scope="code_only",
        diagnosis=[
            {
                "category": "temporal_stacking",
                "evidence": "title stays visible over formula",
                "intent": "add FadeOut(title) and trim decoys in Manim code",
            }
        ],
        scene_spec_patch=None,
        code=_yamabe_scene_code(partial_spec),
    )
    step2 = env.step(act2)

    # Turn 3: Hierarchical spec_and_code repair -> centers title, fixes scale, focuses camera
    act3 = ManimVisualAction(
        scope="spec_and_code",
        diagnosis=[
            {
                "category": "off_frame_placement",
                "evidence": "title at x=5.9 clips right frame boundary",
                "intent": "center title at (0.0, 2.7) with readable font_size=34",
            },
            {
                "category": "excessive_simultaneous_objects",
                "evidence": "18 simultaneous decoys obscure formula",
                "intent": "reduce simultaneous_decoys from 18 to 2 and clear title before formula",
            },
            {
                "category": "absent_or_weak_zoom",
                "evidence": "camera zoom_scale=1.0 off target",
                "intent": "zoom camera (0.80) onto exotic Yamabe ceiling marker at (0.0, -1.6)",
            },
        ],
        scene_spec_patch={
            "objects": clean_spec["objects"],
            "staging": clean_spec["staging"],
            "camera": clean_spec["camera"],
        },
        code=_yamabe_scene_code(clean_spec),
    )
    step3 = env.step(act3)

    steps_summary = []
    for idx, st in enumerate((step1, step2, step3), start=1):
        steps_summary.append(
            {
                "turn": idx,
                "reward": round(float(st.reward), 4),
                "done": st.done,
                "eligible": st.observation.eligible,
                "components": st.observation.component_scores,
                "feedback": st.observation.feedback,
            }
        )
        print(f"  [hf-openenv] turn {idx}: reward={st.reward:.4f}, done={st.done} | {st.observation.feedback}")

    del obs
    return {
        "episode_id": env.state().episode_id,
        "traces_path": str(trace_sink.jsonl_path),
        "trackio_path": str(hf_dir / "trackio_metrics.jsonl"),
        "steps": steps_summary,
    }


def sync_to_hf_hub(trace_jsonl: Path) -> dict[str, str]:
    from huggingface_hub import HfApi

    api = HfApi()
    urls: dict[str, str] = {}

    # 1. Push live Yamabe OpenEnv trajectory traces
    trace_repo = "HarleyCooper/math-to-manim-rl-traces"
    api.create_repo(repo_id=trace_repo, repo_type="dataset", private=False, exist_ok=True)
    api.upload_file(
        path_or_fileobj=str(trace_jsonl),
        path_in_repo="yamabe_exotic_four_sphere_traces.jsonl",
        repo_id=trace_repo,
        repo_type="dataset",
        commit_message="Add Yamabe exotic four-sphere 3-turn OpenEnv RL trajectory",
    )
    api.upload_file(
        path_or_fileobj=str(trace_jsonl),
        path_in_repo="traces.jsonl",
        repo_id=trace_repo,
        repo_type="dataset",
        commit_message="Update canonical OpenEnv RL traces with Yamabe trajectory",
    )
    urls["traces_dataset"] = f"https://huggingface.co/datasets/{trace_repo}"

    # 2. Push exported Neon RL bundle (including yamabe-exotic-four-sphere) if present
    neon_hf_dir = REPO_ROOT / "runs" / "neon_rl_exports" / "hf"
    if neon_hf_dir.is_dir():
        neon_repo = "HarleyCooper/math-to-manim-neon-rl"
        api.create_repo(repo_id=neon_repo, repo_type="dataset", private=False, exist_ok=True)
        api.upload_folder(
            folder_path=str(neon_hf_dir),
            path_in_repo="neon_exports",
            repo_id=neon_repo,
            repo_type="dataset",
            commit_message="Sync Gemini 4 Neon RL episode exports (including Yamabe exotic 4-sphere)",
        )
        urls["neon_dataset"] = f"https://huggingface.co/datasets/{neon_repo}"

    # 3. Sync updated Docker OpenEnv Space (FROM manimcommunity/manim:v0.19.0)
    space_repo = "HarleyCooper/math-to-manim-openenv"
    api.create_repo(repo_id=space_repo, repo_type="space", space_sdk="docker", private=False, exist_ok=True)
    api.upload_folder(
        folder_path=str(HF_PKG_ROOT),
        repo_id=space_repo,
        repo_type="space",
        ignore_patterns=["**/__pycache__/**", "**/*.pyc", ".pytest_cache/**"],
        commit_message="Sync Manim OpenEnv Docker Space with Yamabe RL trajectory support",
    )
    urls["openenv_space"] = f"https://huggingface.co/spaces/{space_repo}"
    return urls


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Prime & HF OpenEnv RL trajectories on the Yamabe scene.")
    parser.add_argument("--work-dir", default=str(REPO_ROOT / "runs" / "yamabe_rl_eval"))
    parser.add_argument(
        "--showcase-dir",
        default=str(REPO_ROOT / "docs" / "showcase" / "yamabe-exotic-four-sphere"),
    )
    parser.add_argument("--push-hf", action="store_true", help="Sync traces, Neon dataset, and Space to HF Hub")
    args = parser.parse_args()

    work_root = Path(args.work_dir)
    work_root.mkdir(parents=True, exist_ok=True)
    showcase_dir = Path(args.showcase_dir)
    showcase_dir.mkdir(parents=True, exist_ok=True)

    degraded_spec, clean_spec = build_yamabe_specs()
    task = build_prime_visual_task(degraded_spec, clean_spec)

    print("[1/3] Running Prime Intellect render-grounded evaluation (Manim + FFmpeg + Tesseract OCR)...")
    prime_summary = run_prime_evaluation(task, degraded_spec, clean_spec, work_root)

    print("[2/3] Running 100% Hugging Face Silo 3-turn OpenEnv trajectory...")
    hf_summary = run_hf_openenv_trajectory(task, degraded_spec, clean_spec, work_root)

    hub_urls: dict[str, str] = {}
    if args.push_hf:
        print("[3/3] Syncing RL traces, Neon exports, and OpenEnv Space to Hugging Face Hub...")
        hub_urls = sync_to_hf_hub(Path(hf_summary["traces_path"]))
        for k, url in hub_urls.items():
            print(f"  [hf-hub] {k}: {url}")

    combined = {
        "task_id": task.task_id,
        "paper": "The exact Yamabe invariant of an exotic four-sphere (OpenAI, Dec 4-5, 2026)",
        "lean_module": "OAI.Yamabe.ExoticSphere -> smooth_dimension_four_false",
        "prime_intellect_eval": {
            arm: {
                "reward": data["reward"],
                "eligible": data["ledger"]["eligible"],
                "judge_verdicts": data["ledger"]["judge_verdicts"],
                "judge_order_consistent": data["ledger"]["judge_order_consistent"],
                "component_scores": data["ledger"]["component_scores"],
                "raw_measurements": data["ledger"]["raw_measurements"],
            }
            for arm, data in prime_summary["arms"].items()
        },
        "hf_openenv_trajectory": hf_summary["steps"],
        "hf_hub_urls": hub_urls,
    }

    ledger_out = showcase_dir / "prime_reward_ledger.json"
    ledger_out.write_text(json.dumps(combined, indent=2), encoding="utf-8")

    shutil.copy2(hf_summary["traces_path"], showcase_dir / "hf_openenv_trajectory.jsonl")
    print(f"Saved RL summary to {ledger_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
