"""Offline unit tests for the Prime Intellect Model Factory silo (`src/prime/`)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx

from prime.backends import PrimeInferenceBackend
from prime.cli import build_parser
from prime.harness import PrimeHarness
from prime.models import PrimeRequest
from prime.settings import scrubbed_env
from prime.tools import check_scene, render_scene_sandbox, verify_math


def test_verify_math_and_check_scene_guards():
    res = verify_math("round(-8 * sqrt(2) * pi, 5)")
    assert res["ok"] is True
    assert res["value"] == -35.54306

    bad = check_scene("import os\nfrom manim import *\nclass S(ThreeDScene):\n    def construct(self):\n        self.camera.animate.scale(0.8)\n")
    assert bad["passed"] is False
    assert any("banned import: os" in e for e in bad["errors"])
    assert any("self.camera.animate" in e for e in bad["errors"])


def test_scrubbed_env_strips_prime_credentials(monkeypatch):
    monkeypatch.setenv("PRIME_API_KEY", "secret-prime-token-123")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-secret")
    env = scrubbed_env()
    assert "PRIME_API_KEY" not in env
    assert "OPENAI_API_KEY" not in env
    assert env["PYTHONUTF8"] == "1"


def test_prime_inference_backend_tool_loop_and_evaluations():
    calls: list[tuple[str, dict[str, Any]]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode("utf-8"))
        calls.append((request.url.path, body))
        if request.url.path.endswith("/chat/completions"):
            if len([c for c in calls if c[0].endswith("/chat/completions")]) == 1:
                return httpx.Response(
                    200,
                    json={
                        "choices": [
                            {
                                "finish_reason": "tool_calls",
                                "message": {
                                    "role": "assistant",
                                    "content": "",
                                    "tool_calls": [
                                        {
                                            "id": "tc_1",
                                            "type": "function",
                                            "function": {
                                                "name": "verify_math",
                                                "arguments": json.dumps({"expression": "2 + 2"}),
                                            },
                                        }
                                    ],
                                },
                            }
                        ],
                        "usage": {"prompt_tokens": 20, "completion_tokens": 10, "total_tokens": 30},
                    },
                )
            payload_out = {
                "plan": {
                    "title": "Checkpoint Test",
                    "slug": "checkpoint-test",
                    "subtitle": "Sub",
                    "core_thesis": "Thesis",
                    "key_formulas": ["2 + 2 = 4"],
                    "math_checks": [{"label": "add", "expression": "2 + 2"}],
                    "acts": [
                        {
                            "act": 1,
                            "title": "Act 1",
                            "duration_seconds": 5.0,
                            "camera_move": "set_camera_orientation",
                            "geometry": "Sphere",
                            "equations": ["2+2=4"],
                            "caption": "Cap",
                        }
                    ],
                    "scene_class": "CheckpointScene",
                    "target_duration_seconds": 5.0,
                },
                "source": (
                    "from manim import *\n"
                    "class CheckpointScene(ThreeDScene):\n"
                    "    def construct(self):\n"
                    "        self.set_camera_orientation(phi=60*DEGREES, theta=-45*DEGREES)\n"
                    "        t = MathTex(r'2+2=4')\n"
                    "        self.add_fixed_in_frame_mobjects(t)\n"
                ),
            }
            return httpx.Response(
                200,
                json={
                    "choices": [{"finish_reason": "stop", "message": {"role": "assistant", "content": json.dumps(payload_out)}}],
                    "usage": {"prompt_tokens": 30, "completion_tokens": 40, "total_tokens": 70},
                },
            )
        if request.url.path.endswith("/evaluations"):
            return httpx.Response(
                200,
                json={
                    "answers": {
                        "math_verified": {"type": "boolean", "probability": 0.96},
                        "camera_discipline": {"type": "boolean", "probability": 0.94},
                        "pedagogical_clarity": {"type": "score", "score": 0.90},
                    }
                },
            )
        return httpx.Response(404)

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport)
    backend = PrimeInferenceBackend(
        model="Qwen/Qwen3-VL-4B-Instruct:adapter_step_50",
        api_key="test-key",
        team_id="team-xyz",
        inference_url="https://api.pinference.ai/api/v1",
        http_client=client,
    )
    gen = backend.generate("Show 2+2=4", slug="checkpoint-test")
    assert gen.plan.scene_class == "CheckpointScene"
    assert gen.usage["total_tokens"] == 100
    assert any(ev.tool == "verify_math" and ev.output["value"] == 4 for ev in gen.tool_events)
    assert calls[0][1]["model"] == "Qwen/Qwen3-VL-4B-Instruct:adapter_step_50"

    ev_report = backend.evaluate_telemetry("text telemetry state")
    assert ev_report.observation_modality == "text_telemetry_only"
    assert ev_report.composite_score > 0.9


def test_sandbox_renderer_always_deletes_ephemeral_microvm(tmp_path: Path):
    (tmp_path / "prime_scene.py").write_text(
        "from manim import *\nclass S(ThreeDScene):\n    def construct(self):\n        self.set_camera_orientation(phi=60*DEGREES)\n",
        encoding="utf-8",
    )

    class FakeSandboxClient:
        def __init__(self):
            self.deleted: list[str] = []

        def create(self, req):
            return {"id": "sbx-12345"}

        def wait_for_creation(self, sbx_id: str):
            assert sbx_id == "sbx-12345"

        def upload_file(self, sbx_id: str, file_path: str, local_file_path: str):
            assert Path(local_file_path).is_file()

        def execute_command(self, sbx_id: str, command: str, working_dir: str | None = None, timeout: int | None = None):
            class R:
                exit_code = 1 if "manim" in command else 0
                stdout = ""
                stderr = "simulated failure"

            return R()

        def download_file(self, sbx_id: str, file_path: str, local_file_path: str):
            pass

        def delete(self, sbx_id: str):
            self.deleted.append(sbx_id)

    fake = FakeSandboxClient()
    res = render_scene_sandbox(tmp_path, "S", quality="l", sandbox_client=fake)
    assert res["ok"] is False
    assert fake.deleted == ["sbx-12345"]


def test_offline_harness_produces_factory_exports_and_prime_traces(tmp_path: Path):
    runs_dir = tmp_path / "runs" / "prime"
    exports_dir = tmp_path / "exports"
    harness = PrimeHarness(runs_dir=runs_dir, repo_root=tmp_path, progress=lambda _: None)
    manifest = harness.run(
        PrimeRequest(
            prompt="Explain Hopf linked tori",
            backend="offline",
            render=False,
            export_factory=True,
            factory_output_dir=str(exports_dir),
            slug="hopf-smoke",
        )
    )
    assert manifest["status"]["run"] == "completed"
    assert manifest["status"]["outcome"] == "scene_ready"
    assert Path(manifest["rl_episode_path"]).is_file()
    assert Path(manifest["prime_traces_path"]).is_file()
    assert (exports_dir / "tasks.jsonl").is_file()
    assert (exports_dir / "prime_traces.jsonl").is_file()

    trace_line = json.loads((exports_dir / "prime_traces.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert trace_line["version"] == 1
    assert trace_line["info"]["environment_id"] == "harleycooper/m2m-openai-math@0.2.2"
    assert len(trace_line["nodes"]) >= 2


def test_dual_tag_parser_and_plan_coercion():
    from prime.backends import _extract_plan_and_source
    from prime.models import PrimePlan

    raw = (
        '<plan>{"title":"Pi","math_checks":{"pi_bound":{"expression":"22/7 - pi","expected":0.00126}},'
        '"acts":["Act 1: Intro","Act 2: 3D Bound"],"palette":{"rational":["#00f","#0f0"]}}</plan>\n'
        '<manim_code>\nfrom manim import *\nclass S(ThreeDScene):\n    def construct(self):\n        self.set_camera_orientation(phi=60*DEGREES, theta=-45*DEGREES)\n</manim_code>'
    )
    parsed = _extract_plan_and_source(raw)
    plan = PrimePlan.model_validate(parsed["plan"])
    assert len(plan.math_checks) == 1
    assert plan.math_checks[0].label == "pi_bound"
    assert len(plan.acts) == 2
    assert plan.acts[1].act == 2
    assert plan.palette["rational"] == "#00f, #0f0"
    assert "class S(ThreeDScene)" in parsed["source"]


def test_cli_wires_prime_commands():
    args = build_parser().parse_args(["run", "Hopf", "--backend", "offline", "--runtime", "sandbox", "-q", "l"])
    assert args.backend == "offline"
    assert args.render_runtime == "sandbox"
    assert args.quality == "l"

    mine_args = build_parser().parse_args(["traces", "mine", "--merge-env", "--threshold", "0.75"])
    assert mine_args.traces_command == "mine"
    assert mine_args.merge_env is True
    assert mine_args.threshold == 0.75


def test_mine_traces_and_idempotent_merge(tmp_path: Path):
    from prime.factory_bridge import mine_traces_to_repair_tasks

    run_dir = tmp_path / "runs" / "20261210-sample"
    run_dir.mkdir(parents=True)
    (run_dir / "rl_episode.json").write_text(
        json.dumps(
            {
                "run_id": "20261210-sample",
                "prompt": "Explain the Yamabe invariant",
                "scene_class": "YamabeScene",
                "code": "from manim import *\nclass YamabeScene(ThreeDScene):\n    def construct(self): pass\n",
                "scene_spec": {"objects": [{"kind": "math", "text": "Y(X) = -8\\sqrt{2}\\pi"}]},
                "validation": {"passed": True, "errors": []},
                "prime_eval": {"composite_score": 0.62},
            }
        ),
        encoding="utf-8",
    )
    out_jsonl = tmp_path / "mined.jsonl"
    target_jsonl = tmp_path / "repair_tasks.jsonl"

    first = mine_traces_to_repair_tasks(tmp_path / "runs", out_jsonl, max_reward_threshold=0.80, merge_into=target_jsonl)
    assert first["repair_tasks_mined"] == 1
    assert first["merge"]["merged_added"] == 1
    assert first["merge"]["target_total_rows"] == 1

    second = mine_traces_to_repair_tasks(tmp_path / "runs", out_jsonl, max_reward_threshold=0.80, merge_into=target_jsonl)
    assert second["merge"]["merged_added"] == 0
    assert second["merge"]["merged_skipped_duplicates"] == 1
    assert second["merge"]["target_total_rows"] == 1
