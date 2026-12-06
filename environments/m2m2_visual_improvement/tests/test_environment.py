"""Tests for the one-action Verifiers environment."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

from m2m2_visual_improvement import load_environment
from m2m2_visual_improvement.dataset import BASE_SCENES, build_dataset
from m2m2_visual_improvement.environment import evaluate_visual_revision
from m2m2_visual_improvement.judge import JudgeRequest, JudgeVote
from m2m2_visual_improvement.renderer import ProcessResult, RenderSettings, Renderer
from m2m2_visual_improvement.schemas import OcrBox


class FakeManimAndFfmpegRunner:
    def run(
        self,
        args: tuple[str, ...],
        *,
        cwd: Path,
        timeout_seconds: float,
        env: dict[str, str],
    ) -> ProcessResult:
        del env, timeout_seconds
        if "manim" in " ".join(args):
            media_idx = args.index("--media_dir") + 1
            media_dir = Path(args[media_idx]) / "videos" / "scene" / "480p15"
            media_dir.mkdir(parents=True, exist_ok=True)
            (media_dir / f"{args[-1]}.mp4").write_bytes(b"mp4-bytes")
            return ProcessResult(returncode=0, stdout="ok", stderr="", timed_out=False)

        # ffmpeg frame extraction
        out_path = Path(args[-1])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        role_is_cand = "candidate" in str(cwd) or "candidate" in str(out_path)
        img = Image.new("RGB", (100, 50), "#f3ecd8")
        draw = ImageDraw.Draw(img)
        if role_is_cand:
            draw.rectangle((40, 20, 59, 29), fill="#b24c3d")
        else:
            # Degraded baseline: clipped target near edge
            draw.rectangle((0, 0, 14, 9), fill="#b24c3d")
        img.save(out_path)
        return ProcessResult(returncode=0, stdout="", stderr="", timed_out=False)


class RoleAwareOcr:
    def __init__(self, expected_text: str):
        self.expected_text = expected_text

    def extract(self, image_path: Path, *, timestamp: float) -> tuple[OcrBox, ...]:
        is_cand = "candidate" in str(image_path)
        if is_cand:
            return (
                OcrBox(text=self.expected_text, confidence=0.96, x=20, y=12, width=50, height=20, timestamp=timestamp),
                OcrBox(text="negative direction repeated reversal", confidence=0.92, x=20, y=32, width=55, height=16, timestamp=timestamp),
            )
        return (
            OcrBox(text=self.expected_text, confidence=0.45, x=0, y=0, width=25, height=10, timestamp=timestamp),
        )


class ConsistentCandWinner:
    def compare(self, request: JudgeRequest) -> JudgeVote:
        # Candidate frame has centered target at pixel (45, 25); baseline does not
        img_a = Image.open(request.image_a_path).convert("RGB")
        px = img_a.getpixel((45, 25))
        if px == (178, 76, 61):
            return JudgeVote(winner="A", confidence=0.95)
        return JudgeVote(winner="B", confidence=0.95)


def test_load_environment_exposes_grouped_splits() -> None:
    env = load_environment(split="train", scope="spec_and_code")
    assert env.max_turns == 1
    assert len(env.dataset) == 96
    assert len(env.eval_dataset) == 48


def test_evaluate_visual_revision_rewards_genuine_improvement(tmp_path: Path) -> None:
    tasks, _ = build_dataset()
    task = tasks[0]
    clean_scene = BASE_SCENES[task.base_scene_id]
    payload = {
        "schema_version": "m2m2.visual_revision.v1",
        "scope": "spec_and_code",
        "diagnosis": [
            {"category": "off_frame_placement", "evidence": "Title clipped", "intent": "Recenter title"}
        ],
        "scene_spec_patch": {"objects": clean_scene.scene_spec["objects"]},
        "code": clean_scene.code,
        "expected_improvements": ["framing", "legibility"],
    }
    completion = f"<visual_revision>{json.dumps(payload)}</visual_revision>"
    renderer = Renderer(
        runner=FakeManimAndFfmpegRunner(),
        settings=RenderSettings(width=100, height=50),
    )
    reward, ledger = evaluate_visual_revision(
        task,
        completion,
        allowed_scope="spec_and_code",
        renderer=renderer,
        ocr_engine=RoleAwareOcr(clean_scene.title),
        judge_client=ConsistentCandWinner(),
        work_dir=tmp_path,
    )
    assert ledger.eligible is True
    assert ledger.exclusion is None
    assert reward > 0.65
    assert ledger.aggregate_reward == reward
