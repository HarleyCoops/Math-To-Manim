"""Exercise the local experiment without network access or a Manim runtime."""

import copy
import json
import subprocess

import pytest

from experiments.prime_rl import local_render as rl


def test_bundled_edits_preserve_content_and_are_eligible():
    tasks = rl.load_task_rows(mode="repair", split="all")
    assert tasks
    for task in tasks:
        baseline = copy.deepcopy(task)
        for action in rl.ACTIONS:
            det = rl.evaluate_deterministic(rl.revision(task, action), task)
            assert det.eligible_for_sandbox and det.scene_class == task["scene_class"]
            assert det.details["formula_score"] == 1
            for line in task["baseline_code"].splitlines():
                if "Text(" in line or "MathTex(" in line:
                    assert line.split(", ")[0] in det.source
            if action == "staging":
                assert det.source.count("add_fixed_in_frame_mobjects") == 2
                assert det.source.index("FadeOut(title)") < det.source.index("Write(formula)")
                assert "self.move_camera(" in det.source
            else:
                assert "RIGHT * 8.4" not in det.source
                assert "UP * 2.9" in det.source and "UP * 2.1" in det.source
                assert "font_size=32" in det.source and ".scale(1.1)" in det.source
        assert task == baseline


def test_policy_uses_only_training_rewards():
    rows = [
        {"split": "train", "defect_family": "crowding", "action": action, "reward": reward}
        for action, reward in [("layout", 0.8), ("layout", 0.6), ("staging", 0.5), ("staging", 0.7)]
    ]
    for row in rows:
        row["evidence"] = {"rendered": True, "telemetry_score": 1 - row["reward"]}
    policy = rl.fit(rows)
    assert policy["crowding"]["frame_action"] == "staging"
    assert policy["crowding"]["action"] == "layout"
    assert policy["crowding"]["q"]["layout"] == pytest.approx(0.7)
    rows[0]["split"] = "val"
    with pytest.raises(ValueError):
        rl.fit(rows)


def test_probe_requires_video_and_drops_credentials(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "dummy")

    def fake_process(args, *, env, **kwargs):
        assert "OPENAI_API_KEY" not in env
        assert env["HOME"] == str(tmp_path / "home")
        nonce = env["M2M_PROBE_NONCE"]
        output = f'<<<M2M_PROBE_JSON:{nonce}>>>{{"rendered":true,"duration_seconds":2,"frames_sampled":3}}<<<END_M2M_PROBE_JSON>>>'
        return subprocess.CompletedProcess(args, 0, stdout=output, stderr="")

    monkeypatch.setattr(rl.subprocess, "run", fake_process)
    assert not rl.probe(tmp_path, "Scene", 1)["rendered"]


def test_rejected_code_is_never_executed(tmp_path, monkeypatch):
    task = rl.load_task_rows(mode="repair")[0]
    monkeypatch.setattr(rl, "revision", lambda *args: "no code")
    monkeypatch.setattr(rl, "probe", lambda *args: pytest.fail("unexpected execution"))
    row = rl.rollout(task, "layout", tmp_path, 5)
    assert row["reward"] == 0 and row["evidence"]["error"] == "static_gate"
    assert (tmp_path / row["path"] / "completion.txt").read_text() == "no code"


def test_smoke_keeps_failures_and_evaluates_frozen_policy(tmp_path, monkeypatch):
    def fake_probe(folder, scene, timeout):
        # Make the validation ranking the reverse of training.
        training = folder.parent.parent.name == "train"
        if not training:
            assert (root / "policy.json").is_file()
        if training == (folder.name == "layout"):
            return {"rendered": False, "error": "test_timeout"}
        return {"rendered": True, "telemetry_score": 0.8, "video": "clip.mp4"}

    root = tmp_path / "run"
    monkeypatch.setattr(rl, "probe", fake_probe)
    monkeypatch.setattr(rl, "version", lambda name: "test")
    result = rl.run(root, smoke=True, workers=2, timeout=5)
    rows = [json.loads(line) for line in (root / "rollouts.jsonl").read_text().splitlines()]
    assert len(rows) == result["rollouts"] == 24
    assert result["status"] == "failed" and result["failures"] == 12
    assert {r["split"] for r in rows} == {"train", "val"}
    assert result["validation"]["uniform"]["render_rate"] == 0.5
    assert result["validation"]["uniform"]["repair_check_rate"] == 0.25
    assert result["validation"]["combined"]["mean_reward"] == 0
    assert "test_timeout" in (root / "index.html").read_text()
    assert all((root / r["path"] / "result.json").exists() for r in rows)
    with pytest.raises(FileExistsError):
        rl.run(root, smoke=True, workers=2, timeout=5)
