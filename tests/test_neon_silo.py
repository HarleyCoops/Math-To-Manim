"""Unit tests for the Gemini 4 Neon-first silo (Interactions + Decisions + RL Bridge)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from PIL import Image

from neon import DEFAULT_DECISION_MODEL, DEFAULT_MODEL
from neon.backends import AntigravityNeonBackend, GenAINeonBackend
from neon.cli import build_parser
from neon.harness import NeonHarness
from neon.models import (
    PLAN_FILE,
    RL_EPISODE_FILE,
    SCENE_FILE,
    SCENE_SPEC_FILE,
    NeonPlan,
    NeonRequest,
)
from neon.rl_bridge import export_hf_dataset, export_prime_tasks
from neon.settings import SCRUBBED_ENV_VARS, map_budget_to_thinking_level, scrubbed_env
from neon.tools import check_scene, verify_math

VALID_SCENE = '''from manim import *
import numpy as np

class TinyNeonScene(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)
        title = Tex(r"Neon Test")
        self.add_fixed_in_frame_mobjects(title)
        self.play(FadeIn(title))
        self.wait(0.5)
'''


def _sample_plan() -> NeonPlan:
    return NeonPlan(
        title="Tiny Test",
        slug="tiny-test",
        subtitle="Unit test",
        core_thesis="Check Neon Interactions pipeline.",
        key_formulas=[r"e^{i\pi}+1=0"],
        math_checks=[{"label": "sqrt100", "expression": "sqrt(100)", "expected_note": "10"}],
        acts=[
            {
                "act": 1,
                "title": "Opening",
                "duration_seconds": 8.0,
                "camera_move": "orbit",
                "geometry": "Sphere",
                "equations": [r"e^{i\pi}+1=0"],
                "caption": "Euler identity",
            }
        ],
        scene_class="TinyNeonScene",
    )


def test_default_models_and_thinking_level():
    assert DEFAULT_MODEL == "gemini-4-neon"
    assert DEFAULT_DECISION_MODEL == "gemini-decision-1"
    assert map_budget_to_thinking_level(1024) == "low"
    assert map_budget_to_thinking_level(4096) == "medium"
    assert map_budget_to_thinking_level(8192) == "high"
    assert map_budget_to_thinking_level(32768) == "xhigh"

    req = NeonRequest(prompt="test", thinking_budget=32768)
    assert req.thinking_level == "xhigh"


def test_verify_math_supports_real_and_complex():
    r1 = verify_math("sqrt(100)")
    assert r1["ok"] is True
    assert r1["value"] == 10.0

    r2 = verify_math("abs(complex(0.5, 14.134725))")
    assert r2["ok"] is True
    assert r2["value"] > 14.1

    r3 = verify_math("__import__('os').system('echo nope')")
    assert r3["ok"] is False


def test_check_scene_accepts_valid_and_rejects_banned_and_camera_animate():
    ok = check_scene(VALID_SCENE)
    assert ok["passed"] is True
    assert ok["scene_class"] == "TinyNeonScene"

    bad = check_scene("import os\nclass Bad(ThreeDScene):\n    def construct(self): pass\n")
    assert bad["passed"] is False
    assert any("banned import" in e for e in bad["errors"])

    cam_anim = check_scene(
        "from manim import *\nclass BadCam(ThreeDScene):\n    def construct(self):\n"
        "        self.set_camera_orientation(phi=60*DEGREES)\n"
        "        self.play(self.camera.animate.shift(RIGHT))\n"
    )
    assert cam_anim["passed"] is False
    assert any("self.camera.animate" in e for e in cam_anim["errors"])


def test_scrubbed_env_removes_all_provider_and_rl_tokens(monkeypatch):
    for var in SCRUBBED_ENV_VARS:
        monkeypatch.setenv(var, "secret-value")
    clean = scrubbed_env()
    for var in SCRUBBED_ENV_VARS:
        assert var not in clean


def test_genai_interactions_multiturn_tool_loop_and_no_legacy_params():
    recorded_calls: list[dict] = []
    plan_json = json.dumps({"plan": _sample_plan().model_dump(mode="json"), "source": VALID_SCENE})

    class FakeInteractions:
        def create(self, **kwargs):
            recorded_calls.append(kwargs)
            if len(recorded_calls) == 1:
                return SimpleNamespace(
                    id="int_1",
                    status="requires_action",
                    steps=[
                        SimpleNamespace(
                            type="thought",
                            summary="Checking sqrt(100) before emitting scene.",
                        ),
                        SimpleNamespace(
                            type="function_call",
                            id="call_1",
                            name="verify_math",
                            arguments={"expression": "sqrt(100)"},
                        ),
                    ],
                    usage={"total_tokens": 120},
                )
            return SimpleNamespace(
                id="int_2",
                status="completed",
                steps=[
                    SimpleNamespace(
                        type="model_output",
                        content=[SimpleNamespace(type="text", text=plan_json)],
                    )
                ],
                output_text=plan_json,
                usage={"total_tokens": 340},
            )

    fake_client = SimpleNamespace(interactions=FakeInteractions())
    backend = GenAINeonBackend(
        model="gemini-4-neon",
        thinking_level="xhigh",
        max_output_tokens=65536,
        service_tier="priority",
        server_tools=["code_execution"],
        api_key="dummy-key",
        client_factory=lambda **_: fake_client,
    )
    res = backend.generate("Explain Euler's identity", slug="euler")

    assert res.interaction_ids == ["int_1", "int_2"]
    assert res.interaction_id == "int_2"
    assert res.thought_summaries == ["Checking sqrt(100) before emitting scene."]
    assert len(res.tool_events) == 1
    assert res.tool_events[0].tool == "verify_math"
    assert res.tool_events[0].output["value"] == 10.0

    # Verify Interactions API contract: no legacy temperature/thinking_budget,
    # and tools/system_instruction/generation_config re-passed on turn 2.
    first, second = recorded_calls
    for call in (first, second):
        assert "temperature" not in call
        assert "top_p" not in call
        assert "thinking_budget" not in call
        assert call["generation_config"]["thinking_level"] == "xhigh"
        assert call["service_tier"] == "priority"
        assert any(t.get("type") == "code_execution" for t in call["tools"])
        assert call["system_instruction"]

    assert second["previous_interaction_id"] == "int_1"
    assert second["input"][0]["type"] == "function_result"
    assert second["input"][0]["call_id"] == "call_1"


def test_genai_streaming_and_background_polling():
    plan_json = json.dumps({"plan": _sample_plan().model_dump(mode="json"), "source": VALID_SCENE})
    thoughts_seen: list[str] = []

    class StreamFakeInteractions:
        def create(self, **kwargs):
            assert kwargs.get("stream") is True
            final = SimpleNamespace(
                id="int_stream",
                status="completed",
                steps=[SimpleNamespace(type="model_output", content=[SimpleNamespace(type="text", text=plan_json)])],
                usage={"total_tokens": 200},
            )
            return iter(
                [
                    SimpleNamespace(
                        event_type="step.delta",
                        delta=SimpleNamespace(type="thought_summary", text="Streaming thought"),
                    ),
                    SimpleNamespace(event_type="interaction.completed", interaction=final),
                ]
            )

    backend_stream = GenAINeonBackend(
        stream=True,
        api_key="dummy-key",
        client_factory=lambda **_: SimpleNamespace(interactions=StreamFakeInteractions()),
        progress=thoughts_seen.append,
    )
    res_stream = backend_stream.generate("Stream test")
    assert res_stream.interaction_id == "int_stream"
    assert any("Streaming thought" in m for m in thoughts_seen)

    polls = {"count": 0}

    class BgFakeInteractions:
        def create(self, **kwargs):
            assert kwargs.get("background") is True
            return SimpleNamespace(id="int_bg", status="queued", steps=[])

        def get(self, iid):
            polls["count"] += 1
            if polls["count"] == 1:
                return SimpleNamespace(id=iid, status="in_progress", steps=[])
            return SimpleNamespace(
                id=iid,
                status="completed",
                steps=[
                    SimpleNamespace(type="model_output", content=[SimpleNamespace(type="text", text="{\"plan\": ")]),
                    SimpleNamespace(
                        type="model_output",
                        content=[
                            SimpleNamespace(
                                type="text",
                                text=json.dumps(_sample_plan().model_dump(mode="json"))
                                + ", \"source\": "
                                + json.dumps(VALID_SCENE)
                                + "}",
                            )
                        ],
                    ),
                ],
                usage={"total_tokens": 900},
            )

    backend_bg = GenAINeonBackend(
        max_output_tokens=131072,
        api_key="dummy-key",
        client_factory=lambda **_: SimpleNamespace(interactions=BgFakeInteractions()),
        poll_interval_seconds=0.0,
    )
    res_bg = backend_bg.generate("Long decode test")
    assert polls["count"] == 2
    assert res_bg.plan.scene_class == "TinyNeonScene"


def test_genai_decisions_api_visual_audit(tmp_path: Path):
    sheet = tmp_path / "contact-sheet.png"
    Image.new("RGB", (120, 60), "#0b0e14").save(sheet)
    captured: dict = {}

    class FakeDecisions:
        def create(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                answers={
                    "framing": SimpleNamespace(score=2.7, confidence=0.92, value=3, probabilities=[0.0, 0.05, 0.2, 0.75]),
                    "legibility": SimpleNamespace(score=2.4, confidence=0.88, value=2, probabilities=[0.0, 0.1, 0.4, 0.5]),
                    "focus": SimpleNamespace(score=2.1, confidence=0.85, value=2, probabilities=[0.0, 0.1, 0.7, 0.2]),
                    "crowding_detected": SimpleNamespace(noul=0.1, confidence=0.95),
                    "math_preserved": SimpleNamespace(noul=0.96, confidence=0.97),
                }
            )

    versions_seen: list[str | None] = []

    def factory(*, api_key: str, api_version: str | None = None):
        del api_key
        versions_seen.append(api_version)
        return SimpleNamespace(decisions=FakeDecisions())

    backend = GenAINeonBackend(api_key="secret-key", client_factory=factory)
    report = backend.audit_visuals(sheet, _sample_plan())

    assert versions_seen == ["v1beta"]
    assert captured["model"] == "gemini-decision-1"
    assert report.framing_score == 0.9
    assert report.legibility_score == 0.8
    assert report.focus_score == 0.7
    assert report.crowding_probability == 0.1
    assert report.math_preserved_probability == 0.96
    assert report.composite_score > 0.75


def test_antigravity_backend_uses_v1beta_and_remote_env():
    plan_json = json.dumps({"plan": _sample_plan().model_dump(mode="json"), "source": VALID_SCENE})
    seen: dict = {}

    class FakeInteractions:
        def create(self, **kwargs):
            seen.update(kwargs)
            return SimpleNamespace(
                id="ag_1",
                status="completed",
                steps=[SimpleNamespace(type="model_output", content=[SimpleNamespace(type="text", text=plan_json)])],
                usage={"total_tokens": 500},
            )

    backend = AntigravityNeonBackend(
        model="gemini-4-neon",
        api_key="dummy",
        client_factory=lambda **kw: seen.setdefault("_api_version", kw.get("api_version")) and SimpleNamespace(interactions=FakeInteractions()) or SimpleNamespace(interactions=FakeInteractions()),
    )
    res = backend.generate("Antigravity test")
    assert seen["_api_version"] == "v1beta"
    assert seen["agent"] == "antigravity-preview-09-2026"
    assert seen["agent_config"] == {"type": "antigravity", "model": "gemini-4-neon"}
    assert seen["environment"] == "remote"
    assert res.backend_name == "antigravity"


def test_operator_harness_emits_scene_spec_and_rl_exports(tmp_path: Path):
    ws = tmp_path / "ws"
    ws.mkdir()
    plan = _sample_plan()
    (ws / PLAN_FILE).write_text(plan.model_dump_json(indent=2), encoding="utf-8")
    (ws / SCENE_FILE).write_text(VALID_SCENE, encoding="utf-8")

    runs_dir = tmp_path / "runs"
    rl_out = tmp_path / "rl_out"
    harness = NeonHarness(runs_dir=runs_dir, repo_root=tmp_path)
    manifest = harness.run(
        NeonRequest(
            prompt="Tiny test GEMINI_API_KEY=leak123",
            backend="operator",
            workspace=str(ws),
            render=False,
            export_rl="both",
            rl_output_dir=str(rl_out),
            hf_repo_id="HarleyCooper/test-neon-rl",
        )
    )
    assert manifest["status"]["run"] == "completed"
    assert manifest["status"]["outcome"] == "scene_ready"
    assert manifest["scene_class"] == "TinyNeonScene"
    assert manifest["tool_calls_count"] == 2

    run_dir = runs_dir / manifest["run_id"]
    assert (run_dir / SCENE_SPEC_FILE).is_file()
    assert (run_dir / RL_EPISODE_FILE).is_file()

    prime_file = Path(manifest["rl_exports"]["prime"])
    hf_tasks = Path(manifest["rl_exports"]["hf"])
    hf_traces = Path(manifest["rl_exports"]["hf_traces"])
    assert prime_file.is_file()
    assert hf_tasks.is_file()
    assert hf_traces.is_file()

    prime_row = json.loads(prime_file.read_text(encoding="utf-8").splitlines()[0])
    assert prime_row["schema_version"] == "m2m2.visual_task.v1"
    assert prime_row["contract"]["provider"] == "neon"
    assert "leak123" not in prime_row["contract"]["original_request"]

    # Also test legacy repair export and standalone HF dataset export
    legacy_out = tmp_path / "legacy.jsonl"
    res_legacy = export_prime_tasks(runs_dir, legacy_out, legacy_repair_format=True)
    assert res_legacy["episode_count"] == 1
    assert "baseline_code" in json.loads(legacy_out.read_text(encoding="utf-8").splitlines()[0])

    hf_res = export_hf_dataset(runs_dir, tmp_path / "hf2", repo_id="HarleyCooper/test-ds", push=False)
    assert hf_res["episode_count"] == 1
    assert (tmp_path / "hf2" / "README.md").is_file()


def test_cli_parses_new_gemini4_and_rl_commands():
    parser = build_parser()
    args = parser.parse_args(
        [
            "run",
            "Explain Hodge cycles",
            "--thinking-level",
            "xhigh",
            "--max-output-tokens",
            "131072",
            "--service-tier",
            "priority",
            "--stream",
            "--server-tool",
            "code_execution",
            "--audit",
            "--export-rl",
            "hf",
        ]
    )
    assert args.thinking_level == "xhigh"
    assert args.max_output_tokens == 131072
    assert args.service_tier == "priority"
    assert args.stream is True
    assert args.server_tools == ["code_execution"]
    assert args.audit is True
    assert args.export_rl == "hf"

    rl_args = parser.parse_args(["rl", "export", "--target", "both", "--output", "out_dir"])
    assert rl_args.command == "rl"
    assert rl_args.rl_command == "export"
    assert rl_args.target == "both"
