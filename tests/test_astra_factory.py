"""Exercise the production handoff against the shipped benchmark and reward code."""
import asyncio
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from astra.factory import replay_submission, task_request
from astra.manager import StageManager
from astra.models import Artifact
from astra.pipeline import Pipeline
from test_astra import FakeSDK


@pytest.fixture(autouse=True)
def bundled_environment(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "environments/m2m_openai_math"))


@pytest.mark.parametrize("task_id", [
    "openai_math.synthesis.f017", "openai_math.repair.f032.hud_unfixed_3d",
])
def test_factory_handoff(tmp_path, task_id, monkeypatch):
    from m2m_openai_math.prompts import build_gold_completion
    from m2m_openai_math.scoring import parse_candidate
    from m2m_openai_math.sandbox_render import SandboxRenderResult

    request = task_request(task_id, render=False, review_mode="off")
    row = request.factory_task
    fixture = parse_candidate(build_gold_completion(row), task_mode=row["task_mode"])

    class Teacher(FakeSDK):
        def call(self, prompt, **kwargs):
            result = super().call(prompt, **kwargs)
            name = kwargs["output"].name
            if "storyboard-candidate" in name:
                assert "Stage manager assignment: plan" in prompt
                assert "nested sets" in prompt and "blue for subsets" in prompt
                if row["task_mode"] == "synthesis":
                    result.content = json.dumps(fixture.plan)
                else:
                    result.content = json.dumps(dict(schema_version="m2m2.visual_revision.v1",
                        scope="spec_and_code", scene_spec_patch=fixture.scene_spec_patch,
                        rationale=fixture.rationale))
            if "scene-candidate" in name:
                result.content = fixture.source
            return result

    result = Pipeline(Teacher(), tmp_path).run(request)
    folder = Path(result["run_dir"])
    report = result["factory"]
    assert report["components"]["parse_ok"] and report["components"]["ast_safe"]
    assert report["source_commit"] == row["source_commit"]
    assert report["split"] == row["split"]
    assert report["components"]["scene_class"] == (row.get("scene_class") or row["recommended_scene_class"])
    assert "video" not in result

    calls = []
    async def sandbox(**kwargs):
        calls.append(kwargs)
        return SandboxRenderResult(attempted=True, rendered=True, combined_score=.8)

    monkeypatch.setattr("m2m_openai_math.evaluation.render_and_probe_in_sandbox", sandbox)
    replay = asyncio.run(replay_submission(folder))
    assert replay["render_reward"] == .8 and len(calls) == 1
    accepted = Artifact.model_validate_json((folder/"scene.json").read_bytes())
    assert calls[0]["source_code"].strip() == accepted.content.strip()
    (folder/"factory-submission.txt").write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        asyncio.run(replay_submission(folder))
    assert len(calls) == 1


def test_manager_rejects_dependency_cycle():
    with pytest.raises(ValidationError, match="prerequisites"):
        StageManager(visual_direction=dict(visual_vocabulary="arrows", color_meanings="domain",
                     typography="fixed labels", camera_and_pacing="hold"), learner="student", objective="limits",
                     teaching_order=[dict(name="limit", requires=["limit"])],
                     mathematics="derive", storyboard="plan", scene="animate",
                     acceptance_checks=["show bound"], sources=[])
