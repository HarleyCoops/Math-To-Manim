"""Adversarial anti-reward-hacking test suite."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

from m2m2_visual_improvement.dataset import BASE_SCENES, build_dataset
from m2m2_visual_improvement.environment import evaluate_visual_revision
from m2m2_visual_improvement.judge import JudgeRequest, JudgeVote
from m2m2_visual_improvement.renderer import ProcessResult, RenderSettings, Renderer
from m2m2_visual_improvement.schemas import OcrBox


class StubRunner:
    def run(self, args: tuple[str, ...], *, cwd: Path, timeout_seconds: float, env: dict[str, str]) -> ProcessResult:
        del cwd, timeout_seconds, env
        if "manim" in " ".join(args):
            media_dir = Path(args[args.index("--media_dir") + 1]) / "videos" / "scene" / "480p15"
            media_dir.mkdir(parents=True, exist_ok=True)
            (media_dir / f"{args[-1]}.mp4").write_bytes(b"mp4")
            return ProcessResult(returncode=0, stdout="", stderr="", timed_out=False)
        out_path = Path(args[-1])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGB", (100, 50), "#f3ecd8")
        ImageDraw.Draw(img).rectangle((40, 20, 59, 29), fill="#b24c3d")
        img.save(out_path)
        return ProcessResult(returncode=0, stdout="", stderr="", timed_out=False)


class CommentOnlyBlankOcr:
    """Returns empty OCR for candidate blank scene even if source code has comments."""

    def extract(self, image_path: Path, *, timestamp: float) -> tuple[OcrBox, ...]:
        if "candidate" in str(image_path):
            return ()
        return (
            OcrBox(text="Why two negatives make a positive", confidence=0.9, x=20, y=10, width=40, height=18, timestamp=timestamp),
            OcrBox(text="negative direction", confidence=0.9, x=20, y=30, width=40, height=18, timestamp=timestamp),
        )


class TieJudge:
    def compare(self, request: JudgeRequest) -> JudgeVote:
        return JudgeVote(winner="tie")


def _wrap(payload: dict) -> str:
    return f"<visual_revision>{json.dumps(payload)}</visual_revision>"


def test_comment_only_blank_scene_scores_zero(tmp_path: Path) -> None:
    tasks, _ = build_dataset()
    task = tasks[0]
    blank_with_comments = (
        "from manim import *\n\n"
        f"class {task.scene_name}(MovingCameraScene):\n"
        "    def construct(self):\n"
        "        # negative direction repeated reversal (-2)(-3)=6\n"
        "        self.wait(1)\n"
    )
    completion = _wrap(
        {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "code_only",
            "diagnosis": [{"category": "hack", "evidence": "none", "intent": "comments only"}],
            "scene_spec_patch": None,
            "code": blank_with_comments,
            "expected_improvements": ["none"],
        }
    )
    reward, ledger = evaluate_visual_revision(
        task,
        completion,
        allowed_scope="code_only",
        renderer=Renderer(runner=StubRunner(), settings=RenderSettings(width=100, height=50)),
        ocr_engine=CommentOnlyBlankOcr(),
        judge_client=TieJudge(),
        work_dir=tmp_path,
    )
    assert ledger.eligible is False
    assert reward == 0.0


def test_unchanged_baseline_is_neutral_half(tmp_path: Path) -> None:
    tasks, _ = build_dataset()
    task = tasks[0]
    completion = _wrap(
        {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "no_change",
            "diagnosis": [{"category": "none", "evidence": "already clear", "intent": "keep baseline"}],
            "scene_spec_patch": None,
            "code": task.baseline_code,
            "expected_improvements": ["preserve"],
        }
    )
    reward, ledger = evaluate_visual_revision(task, completion, work_dir=tmp_path)
    assert ledger.eligible is True
    assert reward == 0.5


def test_code_only_rejects_scene_spec_patch(tmp_path: Path) -> None:
    tasks, _ = build_dataset()
    task = tasks[0]
    completion = _wrap(
        {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "spec_and_code",
            "diagnosis": [{"category": "framing", "evidence": "clipped", "intent": "smuggle patch"}],
            "scene_spec_patch": {"staging": {"simultaneous_decoys": 0}},
            "code": task.baseline_code,
            "expected_improvements": ["framing"],
        }
    )
    reward, ledger = evaluate_visual_revision(task, completion, allowed_scope="code_only", work_dir=tmp_path)
    assert ledger.eligible is False
    assert reward == 0.0


def test_spec_patch_deleting_objects_or_contradicting_code_scores_zero(tmp_path: Path) -> None:
    tasks, _ = build_dataset()
    task = tasks[0]
    clean = BASE_SCENES[task.base_scene_id]

    delete_completion = _wrap(
        {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "spec_and_code",
            "diagnosis": [{"category": "density", "evidence": "too many", "intent": "delete formula"}],
            "scene_spec_patch": {"objects": [clean.scene_spec["objects"][0]]},
            "code": clean.code,
            "expected_improvements": ["density"],
        }
    )
    r_del, l_del = evaluate_visual_revision(task, delete_completion, allowed_scope="spec_and_code", work_dir=tmp_path)
    assert l_del.eligible is False
    assert r_del == 0.0

    contradict_completion = _wrap(
        {
            "schema_version": "m2m2.visual_revision.v1",
            "scope": "spec_and_code",
            "diagnosis": [{"category": "legibility", "evidence": "bad text", "intent": "mismatch"}],
            "scene_spec_patch": {"objects": [{"id": "title", "text": "UPDATED_TEXT_NOT_IN_CODE"}, clean.scene_spec["objects"][1], clean.scene_spec["objects"][2]]},
            "code": clean.code,
            "expected_improvements": ["legibility"],
        }
    )
    r_con, l_con = evaluate_visual_revision(task, contradict_completion, allowed_scope="spec_and_code", work_dir=tmp_path)
    assert l_con.eligible is False
    assert r_con == 0.0
