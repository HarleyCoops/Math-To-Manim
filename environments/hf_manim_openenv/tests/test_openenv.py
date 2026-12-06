"""Tests for the 100% Hugging Face-silo OpenEnv server, client, and trace sink."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

ENV_PKG_ROOT = Path(__file__).resolve().parents[1]
if str(ENV_PKG_ROOT) not in sys.path:
    sys.path.insert(0, str(ENV_PKG_ROOT))

from hf_manim_openenv.client import ManimOpenEnvClient  # noqa: E402
from hf_manim_openenv.env import ManimVisualOpenEnv  # noqa: E402
from hf_manim_openenv.models import ManimVisualAction, TraceRecord  # noqa: E402
from hf_manim_openenv.server import create_app  # noqa: E402
from hf_manim_openenv.tracing import HFTraceSink, TrackioLogger  # noqa: E402


def _good_clean_code(task_spec: dict, contract: dict, scene_name: str) -> str:
    title = task_spec["objects"][0]["text"]
    formula = contract["required_formulas"][0]
    return (
        "from manim import *\n\n"
        f"class {scene_name}(MovingCameraScene):\n"
        "    def construct(self):\n"
        f"        title = Text({title!r}, font_size=34)\n"
        "        title.move_to([0.0, 2.7, 0])\n"
        f"        formula = MathTex({formula!r}).scale(0.9)\n"
        "        target = Dot([0.0, -1.6, 0], radius=0.35)\n"
        "        self.play(Write(title))\n"
        "        self.play(FadeOut(title))\n"
        "        self.play(Write(formula), FadeIn(target))\n"
        "        self.play(self.camera.frame.animate.scale(0.8).move_to([0.0, -1.6, 0]))\n"
        "        self.wait(1)\n"
    )


def test_openenv_reset_step_state_and_multiturn_refinement(tmp_path: Path) -> None:
    sink = HFTraceSink(tmp_path / "traces")
    tracker = TrackioLogger(enabled=False, local_fallback_path=tmp_path / "trackio.jsonl")
    env = ManimVisualOpenEnv(trace_sink=sink, trackio_logger=tracker, run_id="r-test")

    obs = env.reset(split="train", seed=42, max_turns=3, scope="spec_and_code")
    assert obs.turn == 0
    assert obs.max_turns == 3

    # Turn 1: comment-only blank scene -> rejected with 0.0
    t_info = next(t for t in env.tasks if t["task_id"] == obs.task_id)
    blank = (
        "from manim import *\n"
        f"class {t_info['scene_name']}(MovingCameraScene):\n"
        "    def construct(self):\n"
        "        # negative direction\n"
        "        self.wait(1)\n"
    )
    res1 = env.step(ManimVisualAction(scope="code_only", code=blank))
    assert res1.reward == 0.0
    assert res1.done is False
    assert res1.observation.eligible is False

    # Turn 2: genuine visual repair patching off-frame / density / zoom
    clean_patch = {
        "objects": [
            {"id": "title", "kind": "text", "text": obs.current_scene_spec["objects"][0]["text"], "x": 0.0, "y": 2.7, "font_size": 34},
            {"id": "formula", "kind": "math", "text": obs.current_scene_spec["objects"][1]["text"], "x": 0.0, "y": 0.0, "scale": 0.9},
            {"id": "focus_target", "kind": "marker", "x": 0.0, "y": -1.6, "radius": 0.35},
        ],
        "staging": {"clear_title_before_formula": True, "simultaneous_decoys": 2},
        "camera": {"zoom_scale": 0.8, "center_x": 0.0, "center_y": -1.6},
    }
    good_code = _good_clean_code(obs.current_scene_spec, obs.contract, t_info["scene_name"])
    res2 = env.step(
        ManimVisualAction(
            scope="spec_and_code",
            scene_spec_patch=clean_patch,
            code=good_code,
        )
    )
    assert res2.observation.eligible is True
    assert res2.reward > 0.5
    assert env.state() is not None
    assert len(sink.load_all()) == 2
    assert (tmp_path / "trackio.jsonl").is_file()


def test_fastapi_server_and_inprocess_client(tmp_path: Path) -> None:
    app = create_app(trace_dir=tmp_path / "srv_traces")
    tc = TestClient(app)
    assert tc.get("/health").json()["tasks"] == 144
    r = tc.post("/reset", json={"split": "validation", "seed": 1, "max_turns": 1, "scope": "code_only"})
    assert r.status_code == 200
    obs = r.json()
    s = tc.post("/step", json={"scope": "no_change", "code": obs["current_code"]})
    assert s.status_code == 200
    assert s.json()["reward"] == 0.5
    assert s.json()["done"] is True

    with ManimOpenEnvClient(local_env=ManimVisualOpenEnv()) as client:
        c_obs = client.reset(split="test", seed=7, max_turns=1)
        assert c_obs.split == "test"
        c_res = client.step(ManimVisualAction(scope="no_change", code=c_obs.current_code))
        assert c_res.reward == 0.5


def test_trace_sink_redacts_secrets(tmp_path: Path) -> None:
    sink = HFTraceSink(tmp_path)
    sink.record(
        TraceRecord(
            run_id="r1",
            episode_id="ep1",
            task_id="t1",
            split="train",
            turn=1,
            scope="code_only",
            eligible=False,
            ineligible_reason="failed HF_TOKEN=hf_supersecret_value",
            reward=0.0,
        )
    )
    raw = sink.jsonl_path.read_text(encoding="utf-8")
    assert "hf_supersecret_value" not in raw
    assert "[REDACTED]" in raw


def test_unescaped_latex_control_chars_rejected_by_harness() -> None:
    env = ManimVisualOpenEnv()
    obs = env.reset(split="test", seed=1, max_turns=2, scope="code_only")
    t_info = next(t for t in env.tasks if t["task_id"] == obs.task_id)
    # Unescaped \approx -> \x07 (ASCII BEL) discovered from live Qwen3-Coder-Next rollout trace
    bad_latex = (
        "from manim import *\n"
        f"class {t_info['scene_name']}(MovingCameraScene):\n"
        "    def construct(self):\n"
        "        title = Text('Yamabe invariant')\n"
        "        formula = MathTex('Y(X) = \x07pprox -35.54')\n"
        "        self.play(Write(title), Write(formula))\n"
    )
    step = env.step(ManimVisualAction(scope="code_only", code=bad_latex))
    assert step.reward == 0.0
    assert step.observation.eligible is False
    assert "unescaped control character" in step.observation.feedback
