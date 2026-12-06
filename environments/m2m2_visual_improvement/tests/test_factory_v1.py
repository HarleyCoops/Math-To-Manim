"""Tests for Prime Model Factory integration (Prime adapter, SandboxRunner, /v1/evaluations judge)."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

from m2m2_visual_improvement import VisualImprovementEnv, load_environment
from m2m2_visual_improvement.adapters import detect_provider, export_prime_run, export_run
from m2m2_visual_improvement.judge import JudgeRequest, PrimeEvaluationJudgeClient
from m2m2_visual_improvement.renderer import PrimeSandboxRunner


def test_export_prime_run_normalizes_bundle(tmp_path: Path) -> None:
    run_dir = tmp_path / "20261206-prime-test"
    run_dir.mkdir(parents=True)
    (run_dir / "manifest.json").write_text(
        json.dumps(
            {
                "run_id": "20261206-prime-test",
                "prompt": "Explain Hopf fibration",
                "status": {"run": "completed", "outcome": "film_ready"},
                "scene_file": "prime_scene.py",
            }
        ),
        encoding="utf-8",
    )
    (run_dir / "01_prime_plan.json").write_text(
        json.dumps(
            {
                "title": "Hopf Fibration",
                "slug": "hopf",
                "subtitle": "Sub",
                "core_thesis": "Linked circles on S^3",
                "key_formulas": ["S^3 -> S^2"],
                "acts": [{"act": 1, "title": "Linked Fibers"}],
                "scene_class": "HopfScene",
                "target_duration_seconds": 10.0,
            }
        ),
        encoding="utf-8",
    )
    (run_dir / "validation.json").write_text(json.dumps({"passed": True}), encoding="utf-8")
    (run_dir / "prime_scene.py").write_text(
        "from manim import *\nclass HopfScene(ThreeDScene):\n    def construct(self):\n        pass\n",
        encoding="utf-8",
    )

    assert detect_provider(run_dir) == "prime"
    bundle = export_run(run_dir)
    assert bundle.provider == "prime"
    assert bundle.contract.provider == "prime"
    assert export_prime_run(run_dir).run_id == "20261206-prime-test"


def test_prime_sandbox_runner_cleans_up_microvm(tmp_path: Path) -> None:
    (tmp_path / "scene.py").write_text("print('ok')\n", encoding="utf-8")
    deleted: list[str] = []

    class FakeSandbox:
        def create(self, req):
            return {"id": "sbx-99"}

        def wait_for_creation(self, sid: str):
            assert sid == "sbx-99"

        def upload_file(self, sid: str, file_path: str, local_file_path: str):
            assert Path(local_file_path).is_file()

        def execute_command(self, sid: str, command: str, working_dir: str | None = None, env=None, timeout=None):
            class R:
                exit_code = 0
                stdout = "/workspace/media/videos/scene/480p15/HopfScene.mp4\n" if "find " in command else "done"
                stderr = ""

            return R()

        def download_file(self, sid: str, file_path: str, local_file_path: str):
            Path(local_file_path).write_bytes(b"mp4-content")

        def delete(self, sid: str):
            deleted.append(sid)

    runner = PrimeSandboxRunner(sandbox_client=FakeSandbox())
    res = runner.run(("python", "-m", "manim", "scene.py", "HopfScene"), cwd=tmp_path, timeout_seconds=30.0, env={})
    assert res.returncode == 0
    assert (tmp_path / "media" / "videos" / "scene" / "480p15" / "HopfScene.mp4").is_file()
    assert deleted == ["sbx-99"]


def test_prime_evaluation_judge_sends_text_telemetry_only(tmp_path: Path) -> None:
    img_a = tmp_path / "a.png"
    img_b = tmp_path / "b.png"
    Image.new("RGB", (64, 64), "#101828").save(img_a)
    Image.new("RGB", (64, 64), "#f8fafc").save(img_b)

    captured: list[dict[str, object]] = []

    class FakeHttpClient:
        def post(self, url: str, json: dict[str, object]):
            captured.append({"url": url, "json": json})

            class Resp:
                status_code = 200
                text = ""

                @staticmethod
                def json():
                    return {"answers": {"preferred": {"type": "choice", "choice": "A", "probabilities": {"A": 0.91}}}}

            return Resp()

    judge = PrimeEvaluationJudgeClient(http_client=FakeHttpClient())
    vote = judge.compare(
        JudgeRequest(
            task_id="t1",
            image_a_path=img_a,
            image_b_path=img_b,
            original_request="Test",
            required_concepts=("hopf",),
            required_formulas=("S^3",),
        )
    )
    assert vote.winner == "A"
    assert vote.confidence == 0.91
    sent_state = str(captured[0]["json"]["state"])  # type: ignore[index]
    assert "text_telemetry_only" in sent_state
    assert "base64" not in sent_state


def test_visual_improvement_env_class_is_exported() -> None:
    env = load_environment(split="train", scope="spec_and_code", judge_model="typesafe-ai/jev")
    assert isinstance(env, VisualImprovementEnv)
