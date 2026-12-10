"""The Fable showrunner with scripted agents (no model, no renderer)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from fable import crew, offline
from fable.contracts import ClaimsLedger, LookBible, MathDossier, Story, load_artifact
from fable.runtime import ScriptedRuntime
from fable.settings import Settings
from fable.showrunner import RunRequest, Showrunner, find_run, new_run_id, read_manifest


def make(tmp_path: Path, runtime=None, **changes):
    settings = Settings(runs_dir=tmp_path / "runs", seconds=60, acts=4, workers=2, **changes)
    lines: list[str] = []
    runner = Showrunner(settings, runtime or offline.offline_runtime(), log=lines.append)
    runner.can_render = False
    return runner, settings, lines


def scripts(**override):
    base = dict(offline.offline_runtime().scripts)
    base.update(override)
    return ScriptedRuntime(base)


def plan_only(prompt: str = "Explain powers of two") -> RunRequest:
    return RunRequest(prompt, render=False, publish=False)


def test_offline_run_reaches_a_plan(tmp_path):
    runner, _, lines = make(tmp_path)
    run_dir = runner.start(plan_only())
    manifest = read_manifest(run_dir)
    assert manifest["status"] == "completed", lines
    assert manifest["outcome"] == "plan_ready"
    assert manifest["model"] == "claude-fable-5-2" and manifest["runtime"] == "offline"
    assert (run_dir / "prompt.txt").read_text(encoding="utf-8") == "Explain powers of two"
    for name in (crew.CLAIMS, crew.MATH, crew.NUMBERS_PY, crew.NUMBERS, crew.STORY, crew.LOOK):
        assert (run_dir / name).is_file(), name
    assert json.loads((run_dir / crew.NUMBERS).read_text())["two_to_ten"] == "1024"
    assert [a["n"] for a in manifest["acts"]] == [1, 2]
    assert all(a["ok"] and not a["fallback"] for a in manifest["acts"])
    assert manifest["phases"]["render"]["status"] == "skipped"
    assert manifest["phases"]["reviews"]["status"] == "done"
    assert (run_dir / "reviews" / "film.math.json").is_file()
    assert (run_dir / "reviews" / "film.honesty.json").is_file()
    assert (run_dir / "trace" / "events.jsonl").is_file()
    brief = json.loads((run_dir / "acts" / "act_01" / "brief.json").read_text("utf-8"))
    assert brief["act"]["n"] == 1 and brief["next_act"]["n"] == 2
    assert {n["id"] for n in brief["numbers"]} == {"exponent", "two_to_ten"}
    assert brief["look"]["set_piece"].startswith("Ten matte cubes")


def test_attachments_are_copied_and_the_prompt_is_verbatim(tmp_path):
    attached = tmp_path / "Statement.lean"
    attached.write_text("theorem statement : Statement := sorry\n", encoding="utf-8")
    runner, _, _ = make(tmp_path)
    prompt = "  Use the Fable pipeline.\nExplain é and ℕ.  "
    run_dir = runner.start(RunRequest(prompt, [attached], render=False, publish=False,
                                      until="claims"))
    assert (run_dir / "prompt.txt").read_text(encoding="utf-8") == prompt
    assert (run_dir / "source" / "Statement.lean").is_file()
    manifest = read_manifest(run_dir)
    assert manifest["status"] == "stopped" and manifest["outcome"] == "stopped_after_claims"
    assert "math" not in manifest["phases"]


def test_a_refused_file_goes_back_to_its_agent(tmp_path):
    def math(spec, message, turn):
        offline._math_director(spec, message, turn)
        if turn == 1:  # the dossier states a value that the code did not compute
            path = Path(spec.workdir) / crew.MATH
            data = json.loads(path.read_text("utf-8"))
            data["numbers"][0]["value"] = "1000"
            path.write_text(json.dumps(data), encoding="utf-8")
        return "written"

    runtime = scripts(**{"math-director": math})
    runner, _, _ = make(tmp_path, runtime)
    run_dir = runner.start(RunRequest("p", render=False, publish=False, until="math"))
    manifest = read_manifest(run_dir)
    assert manifest["phases"]["math"]["agent"]["attempts"] == 2
    second = [m for name, m in runtime.calls if name == "math-director"][1]
    assert "REFUSED" in second and "two_to_ten" in second


def test_a_failed_phase_stops_the_run_and_resume_continues(tmp_path):
    def long_story(spec, message, turn):
        offline._story_editor(spec, message, turn)
        path = Path(spec.workdir) / crew.STORY
        data = json.loads(path.read_text("utf-8"))
        data["acts"] = [dict(data["acts"][0], n=i + 1) for i in range(9)]
        path.write_text(json.dumps(data), encoding="utf-8")
        return "written"

    runtime = scripts(**{"story-editor": long_story})
    runner, settings, _ = make(tmp_path, runtime)
    run_dir = runner.start(plan_only())
    manifest = read_manifest(run_dir)
    assert manifest["status"] == "failed" and manifest["outcome"] == "story_failed"
    assert "acts" in manifest["error"]

    good = offline.offline_runtime()
    again, _, _ = make(tmp_path, good)
    again.resume(find_run(settings, run_dir.name), plan_only())
    manifest = read_manifest(run_dir)
    assert manifest["status"] == "completed"
    called = [name for name, _ in good.calls]
    assert "source-reader" not in called and "math-director" not in called
    assert "story-editor" in called


def test_an_act_no_writer_can_finish_becomes_a_fallback(tmp_path):
    def bad_writer(spec, message, turn):
        number = int(spec.name[-2:])
        text = (f"from fable_kit import *\n\n\ndef act_{number:02d}(self):\n"
                f"    self.add(Dot(color=\"#ff0000\"))\n")
        if number == 1:
            (Path(spec.workdir) / "act_01.py").write_text(text, encoding="utf-8")
            return "written"
        return offline._act_writer(spec, message, turn)

    runtime = scripts(**{"act-writer-*": bad_writer})
    runner, _, _ = make(tmp_path, runtime, max_repairs=1)
    run_dir = runner.start(plan_only())
    manifest = read_manifest(run_dir)
    first, second = manifest["acts"]
    assert first["fallback"] and first["ok"] and not second["fallback"]
    assert any("act 1" in d for d in manifest["known_defects"])
    work = run_dir / "acts" / "act_01"
    assert "#ff0000" in (work / "act_01.rejected.py").read_text("utf-8")
    assert "#ff0000" not in (work / "act_01.py").read_text("utf-8")
    assert len([1 for name, _ in runtime.calls if name == "act-writer-01"]) == 2


def _referee(verdict: str, severity: str = "high"):
    def script(spec, _message, _turn):
        review = {"role": "honesty", "scope": "film", "verdict": verdict,
                  "notes": [{"act": 1, "severity": severity,
                             "problem": "the caption says 'proved'",
                             "fix": "write 'announced'"}]}
        (Path(spec.workdir) / "review.json").write_text(json.dumps(review), encoding="utf-8")
        return "written"

    return script


def test_a_block_that_stays_holds_the_act_back(tmp_path):
    runtime = scripts(**{"honesty-referee": _referee("block")})
    runner, _, _ = make(tmp_path, runtime)
    run_dir = runner.start(plan_only())
    manifest = read_manifest(run_dir)
    first = manifest["acts"][0]
    assert first["held"] and first["fallback"]
    source = (run_dir / "acts" / "act_01" / "act_01.py").read_text("utf-8")
    assert crew.HELD_CAPTION in source
    assert any("held back" in d for d in manifest["known_defects"])
    fixes = [m for name, m in runtime.calls if name == "act-writer-01" and "referees" in m]
    assert len(fixes) == 1 and "announced" in fixes[0]
    assert manifest["status"] == "completed"

    # A resumed run keeps the defects of acts that it does not write again.
    again, _, _ = make(tmp_path, offline.offline_runtime())
    again.resume(run_dir, plan_only())
    assert any("held back" in d for d in read_manifest(run_dir)["known_defects"])


def test_a_fix_that_stays_ships_with_a_known_defect(tmp_path):
    runtime = scripts(**{"honesty-referee": _referee("fix", "medium")})
    runner, _, _ = make(tmp_path, runtime)
    run_dir = runner.start(plan_only())
    manifest = read_manifest(run_dir)
    first = manifest["acts"][0]
    assert not first["fallback"] and not first["held"]
    assert any("honesty" in d for d in manifest["known_defects"])


def test_resume_does_not_run_finished_agents_again(tmp_path):
    runner, settings, _ = make(tmp_path)
    run_dir = runner.start(plan_only())
    fresh = offline.offline_runtime()
    again, _, lines = make(tmp_path, fresh)
    again.resume(run_dir, plan_only())
    assert fresh.calls == [], fresh.calls
    assert read_manifest(run_dir)["status"] == "completed"
    assert any("not run again" in line for line in lines)


def test_find_run_and_run_ids(tmp_path):
    runner, settings, _ = make(tmp_path)
    run_dir = runner.start(RunRequest("Explain abc!", render=False, publish=False,
                                      until="claims"))
    assert "explain-abc" in run_dir.name
    assert find_run(settings, run_dir.name) == run_dir.resolve()
    assert find_run(settings, run_dir.name[:15]) == run_dir.resolve()
    assert find_run(settings, str(run_dir)) == run_dir.resolve()
    with pytest.raises(FileNotFoundError):
        find_run(settings, "nothing")
    assert new_run_id("").endswith("-film")


def _planned(tmp_path):
    runner, _, _ = make(tmp_path)
    run_dir = runner.start(RunRequest("p", render=False, publish=False, until="look"))
    story = load_artifact(run_dir / crew.STORY, Story)[0]
    dossier = load_artifact(run_dir / crew.MATH, MathDossier)[0]
    ledger = load_artifact(run_dir / crew.CLAIMS, ClaimsLedger)[0]
    look = load_artifact(run_dir / crew.LOOK, LookBible)[0]
    return story, dossier, ledger, look


def test_look_problems_are_measured(tmp_path):
    story, dossier, ledger, look = _planned(tmp_path)
    assert crew.look_problems(look, story, dossier, ledger) == []
    grey = look.model_copy(update={"palette": look.palette.model_copy(
        update={"text": "#555555", "accent2": "#d97758"})})
    problems = "\n".join(crew.look_problems(grey, story, dossier, ledger))
    assert "contrast" in problems and "too close" in problems
    bare = look.model_copy(update={"set_pieces": {"1": "x"}})
    assert any('act "2"' in p for p in crew.look_problems(bare, story, dossier, ledger))
    odd = look.model_copy(update={"symbols": [look.symbols[0].model_copy(
        update={"symbol": "\\zeta"})]})
    assert any("\\\\zeta" in p or "zeta" in p
               for p in crew.look_problems(odd, story, dossier, ledger))


def test_contrast_ratio():
    assert round(crew.contrast("#000000", "#ffffff"), 1) == 21.0
    assert crew.contrast("#777777", "#777777") == 1.0


def test_charters_exist_and_carry_the_house_rules():
    for name in ("source-reader", "math-director", "story-editor", "art-director",
                 "act-writer", "art-review", "math-referee", "honesty-referee"):
        text = crew.charter(name)
        assert text.startswith("# The Fable house rules")
        assert "Numbers come from code" in text and len(text) > 2500


def test_a_usage_limit_stops_the_run_and_resume_finishes_it(tmp_path):
    def limited(_spec, _message, _turn):
        return "You've hit your 5-hour limit · resets 2:10pm (America/Rankin_Inlet)"

    runtime = scripts(**{"story-editor": limited})
    runner, settings, lines = make(tmp_path, runtime)
    run_dir = runner.start(plan_only())
    manifest = read_manifest(run_dir)
    assert manifest["status"] == "stopped" and manifest["outcome"] == "usage_limit"
    assert "5-hour limit" in manifest["error"]
    assert "look" not in manifest["phases"]
    assert any("resume" in line for line in lines)
    # One refused turn only: the limit text does not go back to the agent as a repair.
    assert len([1 for name, _ in runtime.calls if name == "story-editor"]) == 1

    again, _, _ = make(tmp_path, offline.offline_runtime())
    again.resume(run_dir, plan_only())
    assert read_manifest(run_dir)["status"] == "completed"


def test_resolve_inside_accepts_windows_prefixed_paths(monkeypatch):
    import ntpath

    from fable.tools import render

    monkeypatch.setattr(render.os, "path", ntpath)
    monkeypatch.setattr(render.os, "sep", "\\")
    monkeypatch.setattr(ntpath, "abspath", lambda p: ntpath.normpath(p))
    assert render._plain_text("\\\\?\\C:\\runs\\r1\\media\\act_03") == "C:\\runs\\r1\\media\\act_03"
    assert render._inside("C:\\runs\\r1", "\\\\?\\C:\\Runs\\r1\\media\\act_03")
    assert not render._inside("C:\\runs\\r1", "C:\\runs\\r10\\media")
    assert not render._inside("C:\\runs\\r1", "C:\\runs\\r1\\..\\other")
