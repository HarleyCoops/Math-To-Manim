"""The act pipeline: plan, contract, assembly, the harness path and resume."""

import ast
import json

import pytest

from mythos import acts, film_render
from mythos.acts import Act, FilmBudget
from mythos.backends import (
    BackendLimitError,
    _raise_for_failure,
    claude_cli_command,
    isolation_flags,
    limit_message,
)
from mythos.film_render import join_command
from mythos.harness import MythosHarness, stage_prompt
from mythos.scene_checks import discover_scene_classes, validate_manim_code_report
from mythos.stages import STAGES

GOOD_ACT = '''from mythos_kit import *
import math


def act_01(self):
    self.headline("Three whole numbers. One sum.")
    formula = MathTex(r"a", r"+", r"b", r"=", r"c").move_to(self.at(0, 1))
    self.play(Write(formula))
    self.caption("Add two numbers and get a third.")
    self.zoom_to(formula[4], zoom=2.5)
    self.pull_back()
    self.until(10.0)
'''


def spec(acts_count=2, seconds=20.0):
    return {
        "scene_name": "TowerJourney",
        "scene_class": "ThreeDScene",
        "palette": {"background": "#0c0c0b", "text": "#faf9f5 ivory",
                    "coral": "matter: coral #D97757"},
        "objects": [{"id": "F1", "kind": "MathTex", "spec": {"latex_parts": ["a", "+", "b"]}},
                    {"id": "UNUSED", "kind": "Dot", "spec": {}}],
        "acts": [{"act": k + 1, "title": f"Idea {k + 1}", "seconds": seconds,
                  "beats": [{"b": 1, "verb": "HEADLINE", "s": 3.0, "do": "headline"},
                            {"b": 2, "verb": "SHOW", "s": 4.0, "do": "show F1",
                             "target": "F1", "caption": "A plain line."}]}
                 for k in range(acts_count)],
        "constraints": ["no file IO"],
        "acceptance": ["every formula had a caption"],
    }


# --------------------------------------------------------------------- #
# Plan and budget                                                        #
# --------------------------------------------------------------------- #

def test_plan_reads_acts_with_beats_and_cleans_the_palette():
    plan = acts.plan_film(spec())
    assert [a.n for a in plan.acts] == [1, 2]
    assert plan.acts[0].title == "Idea 1" and plan.acts[0].seconds == 20.0
    assert plan.seconds == 40.0
    assert plan.palette["text"] == "#faf9f5" and plan.palette["coral"] == "#d97757"
    assert plan.palette["blue"] == acts.HOUSE_PALETTE["blue"]
    assert plan.scene_name == "TowerJourney"


def test_plan_groups_an_old_flat_timeline_by_act_number():
    old = {"scene_name": "Old Story!", "timeline": [
        {"b": 1, "act": 1, "verb": "HEADLINE", "s": 3.2},
        {"b": 2, "act": 1, "verb": "SHOW", "s": 4.0},
        {"beat": 3, "act_number": 2, "verb": "ZOOM_IN", "seconds": 6}]}
    plan = acts.plan_film(old)
    assert [len(a.beats) for a in plan.acts] == [2, 1]
    assert plan.acts[0].seconds == pytest.approx(3.2 + 4.0 + acts.FLY_TIME + acts.CLEAR_TIME)
    assert plan.scene_name == "OldStory"


def test_spec_outside_the_budget_is_a_problem():
    budget = FilmBudget(seconds=60, acts=3)
    assert acts.spec_problem(spec(2, 20.0), budget) is None
    assert "acts" in acts.spec_problem(spec(4, 10.0), budget)
    assert "budget is 60 s" in acts.spec_problem(spec(3, 40.0), budget)
    assert "no beats" in acts.spec_problem({"scene_name": "X"}, budget)


def test_light_art_direction_rejects_a_dark_plan():
    prompt = "Use archival off-white paper, never black."
    assert "light" in acts.spec_problem(spec(), FilmBudget(), prompt)
    light = spec()
    light["palette"]["background"] = "#f4efe4"
    assert acts.spec_problem(light, FilmBudget(), prompt) is None


# --------------------------------------------------------------------- #
# Act contract                                                           #
# --------------------------------------------------------------------- #

def test_a_good_act_obeys_the_contract():
    assert acts.check_act_source(Act(1, "t", 20.0), GOOD_ACT) == []


@pytest.mark.parametrize("bad, message", [
    (GOOD_ACT.replace("def act_01(self)", "def act_02(self)"), "must define def act_01"),
    (GOOD_ACT + "\nHELPER = 3\n", "must start with 'a01_'"),
    (GOOD_ACT.replace("import math", "import subprocess"), "import of 'subprocess'"),
    (GOOD_ACT + "\ndef a01_x():\n    return open('f')\n", "file IO"),
    (GOOD_ACT.replace("self.until(10.0)", "self.clear()"), "self.clear()"),
    (GOOD_ACT.replace('r"a"', 'r"\\frac{a"'), "LaTeX"),
    ("def act_01(self:\n", "syntax error"),
])
def test_contract_violations_are_named(bad, message):
    errors = acts.check_act_source(Act(1, "t", 20.0), bad)
    assert any(message in error for error in errors), errors


def test_prefixed_top_level_names_are_allowed():
    source = GOOD_ACT + "\nA01_SIZE = 3\n\ndef a01_helper(x):\n    return x\n"
    assert acts.check_act_source(Act(1, "t", 20.0), source) == []


def test_fallback_act_is_a_valid_act_made_of_the_beats_own_words():
    act = acts.plan_film(spec()).acts[0]
    source = acts.fallback_act_source(act)
    assert acts.check_act_source(act, source) == []
    assert "A plain line." in source and "Idea 1" in source


# --------------------------------------------------------------------- #
# Kit and assembly                                                       #
# --------------------------------------------------------------------- #

def test_kit_source_carries_the_plan_of_the_run():
    plan = acts.plan_film(spec())
    kit = acts.kit_source(plan)
    tree = ast.parse(kit)
    assigned = [node for node in tree.body if isinstance(node, ast.Assign)
                and node.targets[0].id == "PLAN"]
    assert ast.literal_eval(assigned[0].value) == plan.kit_plan()
    assert "class MythosKit" in kit


def test_assembled_scene_is_one_self_contained_scene_class():
    plan = acts.plan_film(spec())
    sources = {1: GOOD_ACT, 2: GOOD_ACT.replace("act_01", "act_02")}
    code = acts.assemble_scene(plan, sources, prompt='Explain """abc""" \\ please')
    tree = ast.parse(code)
    assert discover_scene_classes(tree) == ["TowerJourney"]
    assert "mythos_kit" not in code.split('"""', 2)[2]
    assert code.count("import math") == 1
    assert "ACT_FUNCS = {1: act_01, 2: act_02}" in code
    assert validate_manim_code_report(code).valid


def test_source_key_changes_with_the_act_and_with_the_plan():
    plan = acts.plan_film(spec())
    other = acts.plan_film(spec(seconds=25.0))
    assert acts.source_key(plan, GOOD_ACT) == acts.source_key(plan, GOOD_ACT)
    assert acts.source_key(plan, GOOD_ACT) != acts.source_key(plan, GOOD_ACT + "#")
    assert acts.source_key(plan, GOOD_ACT) != acts.source_key(other, GOOD_ACT)


def test_act_prompt_gives_the_act_its_beats_and_only_its_objects():
    plan = acts.plan_film(spec())
    dossier = {"06_scene_spec.json": spec(), "04_math_dossier.json": {"formulas": ["F1"]}}
    with_tools = acts.act_prompt(plan, plan.acts[0], dossier, "the user text", tools=True)
    assert "the user text" in with_tools and "render_draft" in with_tools
    assert '"F1"' in with_tools and "UNUSED" not in with_tools
    assert "-> act 1" in with_tools
    text_only = acts.act_prompt(plan, plan.acts[0], dossier, "the user text", tools=False)
    assert "MATH DOSSIER" in text_only and "one fenced python block" in text_only


def test_join_drops_the_setup_frames_of_each_act(tmp_path):
    command = join_command([tmp_path / "a.mp4", tmp_path / "b.mp4"], tmp_path / "film.mp4",
                           fps=30)
    graph = command[command.index("-filter_complex") + 1]
    assert graph.count("trim=start_frame=4") == 2 and "concat=n=2:v=1:a=0[v]" in graph


# --------------------------------------------------------------------- #
# Stage calls: full dossier, no tools                                    #
# --------------------------------------------------------------------- #

def test_stage_prompt_carries_the_user_prompt_the_dossier_and_the_budget():
    prompt = stage_prompt(STAGES[5], {"shots": []}, user_prompt="LEAN SOURCE HERE",
                          earlier={"04_math_dossier.json": {"formulas": ["E=mc^2"]}},
                          budget=FilmBudget(120, 5).text())
    assert "LEAN SOURCE HERE" in prompt and "E=mc^2" in prompt
    assert "at most 120 seconds" in prompt and "at most 5 acts" in prompt
    assert prompt.index("EARLIER ARTIFACTS") < prompt.index("INPUT ARTIFACT JSON")


def test_isolated_stage_call_has_no_tools_no_mcp_no_settings():
    cmd, stdin = claude_cli_command("/usr/bin/claude", model="m", system_extra="sys",
                                    prompt="p", os_name="posix", isolate=True)
    assert stdin == "p"
    assert cmd[cmd.index("--tools") + 1] == ""
    assert cmd[cmd.index("--setting-sources") + 1] == ""
    assert "--strict-mcp-config" in cmd and "--no-session-persistence" in cmd
    assert cmd[-2:] == ["--append-system-prompt", "sys"]


def test_a_cmd_shim_cannot_pass_empty_arguments():
    flags = isolation_flags(r"C:\npm\claude.cmd")
    assert "" not in flags and "--safe-mode" in flags and "--strict-mcp-config" in flags


# --------------------------------------------------------------------- #
# The harness, act by act (fake model, static checks only)               #
# --------------------------------------------------------------------- #

PAD = "x" * 600

STAGE_REPLIES = {
    "mythos-intent": {"core_claim": "c", "duration_seconds": 40, "pad": PAD},
    "mythos-cartographer": {"target": "t", "nodes": [], "pad": PAD},
    "mythos-curriculum": {"acts": [{"act_number": 1}], "pad": PAD},
    "mythos-math-director": {"formulas": [{"id": "F1", "latex_parts": ["a"]}], "pad": PAD},
    "mythos-cinematographer": {"shots": [{"beat": k, "act_number": 1} for k in range(8)],
                               "pad": PAD},
}


class FakeModel:
    """Answers stage prompts with JSON and act prompts with act code."""

    def __init__(self, composer=None, act_code=None):
        self.prompts: list[str] = []
        self.composer = composer or spec()
        self.act_code = act_code or (lambda n, attempt: GOOD_ACT.replace("act_01", f"act_{n:02d}"))
        self.act_calls: dict[int, int] = {}

    def __call__(self, prompt, *, system_extra=None, command=None, model=None, timeout=None):
        self.prompts.append(prompt)
        for n in (1, 2, 3):
            if f"act_{n:02d}.py" in prompt[:400]:
                self.act_calls[n] = self.act_calls.get(n, 0) + 1
                return f"```python\n{self.act_code(n, self.act_calls[n])}```"
        if "Scene Composer of the Mythos chain" in prompt:
            return json.dumps(self.composer)
        for key, reply in {
            "Intent agent": "mythos-intent", "Cartographer of": "mythos-cartographer",
            "Curriculum agent": "mythos-curriculum", "Math Director of": "mythos-math-director",
            "Cinematographer of": "mythos-cinematographer"}.items():
            if key in prompt[:400]:
                return json.dumps(STAGE_REPLIES[reply])
        raise AssertionError("unexpected prompt: " + prompt[:200])


def harness(tmp_path, model, **kw):
    kw.setdefault("model_fallbacks", ())
    return MythosHarness(runs_dir=tmp_path, run_model=model, draft_renders=False,
                         log=lambda _m: None, **kw)


def test_online_chain_writes_the_film_act_by_act(tmp_path):
    model = FakeModel()
    manifest = harness(tmp_path, model).run("explain abc. SOURCE: theorem statement := sorry")
    run_dir = tmp_path / manifest["run_id"]

    assert manifest["status"]["run"] == "completed"
    assert [a["act"] for a in manifest["acts"]] == [1, 2]
    assert all(a["ok"] and a["driver"] == "text" for a in manifest["acts"])
    assert manifest["film_plan"] == {"scene_name": "TowerJourney", "acts": 2, "seconds": 40.0}
    assert manifest["static_check"]["passed"] is True
    code = (run_dir / "mythos_scene.py").read_text(encoding="utf-8")
    assert "class TowerJourney(MythosKit, ThreeDScene)" in code
    assert (run_dir / "acts" / "act_02" / "act_02.py").is_file()
    assert (run_dir / "acts" / "act_01" / "dossier" / "04_math_dossier.json").is_file()

    # Every stage after the first sees the user's own text and the full dossier.
    composer_prompt = next(p for p in model.prompts if "Scene Composer of" in p)
    assert "theorem statement := sorry" in composer_prompt
    assert '"formulas"' in composer_prompt and "FILM BUDGET" in composer_prompt
    # One model call for each stage and each act: nothing writes the whole film at once.
    assert len(model.prompts) == len(STAGES) + 2


def test_a_rejected_act_is_repaired_alone(tmp_path):
    def act_code(n, attempt):
        good = GOOD_ACT.replace("act_01", f"act_{n:02d}")
        return good + "\nBAD = 1\n" if (n == 2 and attempt == 1) else good

    model = FakeModel(act_code=act_code)
    manifest = harness(tmp_path, model).run("explain abc")
    by_act = {a["act"]: a for a in manifest["acts"]}
    assert by_act[1]["attempts"] == 1 and by_act[2]["attempts"] == 2
    repair = [p for p in model.prompts if "REJECTED by the harness" in p]
    assert len(repair) == 1 and "act_02.py" in repair[0] and "'BAD'" in repair[0]
    assert "act_01" not in repair[0]


def test_an_act_no_coder_can_finish_becomes_a_fallback_act(tmp_path):
    model = FakeModel(act_code=lambda n, attempt: "def nothing(:\n" if n == 1
                      else GOOD_ACT.replace("act_01", "act_02"))
    manifest = harness(tmp_path, model).run("explain abc", max_repairs=1)
    by_act = {a["act"]: a for a in manifest["acts"]}
    assert by_act[1]["ok"] and by_act[1]["fallback"] is True
    assert "fallback" not in by_act[2]
    run_dir = tmp_path / manifest["run_id"]
    assert "self.headline('Idea 1'" in (run_dir / "mythos_scene.py").read_text(encoding="utf-8")
    assert manifest["status"]["run"] == "completed"


def test_scene_composer_over_budget_gets_one_retry_with_the_reason(tmp_path):
    model = FakeModel(composer=spec(acts_count=3, seconds=20.0))
    manifest = harness(tmp_path, model, budget=FilmBudget(seconds=30, acts=3)).run("explain abc")
    retries = [p for p in model.prompts if "PREVIOUS ATTEMPT REJECTED" in p]
    assert len(retries) == 1 and "budget is 30 s" in retries[0]
    assert "budget is 30 s" in manifest["budget_warning"]
    assert any(s.get("retried") for s in manifest["stages"] if s["stage"] == "scene-composer")


def test_resume_reuses_stages_and_finished_acts(tmp_path):
    calls = {"n": 0}

    def act_code(n, attempt):
        if n == 2 and calls["n"] == 0:
            raise RuntimeError("backend down")
        return GOOD_ACT.replace("act_01", f"act_{n:02d}")

    model = FakeModel(act_code=act_code)
    first = harness(tmp_path, model)
    with pytest.raises(acts.CoderUnavailable):
        # No model call returns code for act 2: the backend is down. That is not a
        # reason for a fallback act; the run stops and can continue.
        first.run("explain abc", max_repairs=0)
    run_id = next(p.name for p in tmp_path.iterdir() if p.is_dir() and not p.name.startswith("_"))
    failed = json.loads((tmp_path / run_id / "manifest.json").read_text(encoding="utf-8"))
    assert failed["status"]["run"] == "failed" and failed["status"]["stage"] == "codegen"

    calls["n"] = 1
    before = len(model.prompts)
    manifest = harness(tmp_path, model).run(resume=run_id)
    new_prompts = model.prompts[before:]
    assert manifest["status"]["run"] == "completed" and manifest["run_id"] == run_id
    assert len(new_prompts) == 1 and "act_02.py" in new_prompts[0]
    by_act = {a["act"]: a for a in manifest["acts"]}
    assert by_act[1]["reused"] is True and "reused" not in by_act[2]
    assert [s["stage"] for s in manifest["stages"]].count("intent") == 1
    assert len(manifest["resumes"]) == 1


def test_usage_limit_is_recognised_in_cli_output():
    class Done:
        returncode = 1
        stdout = "You've hit your 5-hour limit \u00b7 resets 9am (America/Rankin_Inlet)\n"
        stderr = ""

    with pytest.raises(BackendLimitError, match="5-hour limit"):
        _raise_for_failure(Done(), ["claude"])
    assert limit_message("Claude usage limit reached. Try again later.")
    assert limit_message("rate_limit_error: slow down")
    assert limit_message("the limit of a sequence; hit your stride") is None


def test_usage_limit_stops_the_run_with_no_fallback_act_and_resume_finishes_it(tmp_path):
    limited = {"on": True}

    def act_code(n, attempt):
        if n == 2 and limited["on"]:
            raise BackendLimitError("You've hit your 5-hour limit")
        return GOOD_ACT.replace("act_01", f"act_{n:02d}")

    model = FakeModel(act_code=act_code)
    with pytest.raises(BackendLimitError):
        harness(tmp_path, model, model_fallbacks=("claude-opus-5-5",)).run("explain abc")
    run_id = next(p.name for p in tmp_path.iterdir() if p.is_dir() and not p.name.startswith("_"))
    run_dir = tmp_path / run_id
    stopped = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert stopped["status"]["run"] == "failed"
    assert "5-hour limit" in stopped["stopped"]["reason"]
    assert stopped["stopped"]["resume"] == f"run --resume {run_id}"
    # One call for act 2: the limit is not answered with other models or repairs.
    assert model.act_calls[2] == 1
    assert not (run_dir / "mythos_scene.py").exists()
    assert not (run_dir / "acts" / "act_02" / "act_02.py").exists()

    limited["on"] = False
    manifest = harness(tmp_path, model).run(resume=run_id)
    by_act = {a["act"]: a for a in manifest["acts"]}
    assert manifest["status"]["run"] == "completed" and "stopped" not in manifest
    assert by_act[1]["reused"] is True and "fallback" not in by_act[2]


def test_a_login_failure_is_a_recorded_stop_and_exit_code_3(tmp_path, monkeypatch, capsys):
    from mythos import cli
    from mythos.backends import BackendAuthError

    def act_code(n, attempt):
        raise BackendAuthError("The 'claude' backend is not logged in.")

    model = FakeModel(act_code=act_code)
    chain = harness(tmp_path, model)
    monkeypatch.setattr("mythos.harness.MythosHarness", lambda **kwargs: chain)
    code = cli.main(["run", "explain abc", "--out", str(tmp_path)])
    assert code == 3 and "not logged in" in capsys.readouterr().err
    run_id = next(p.name for p in tmp_path.iterdir() if p.is_dir() and not p.name.startswith("_"))
    stopped = json.loads((tmp_path / run_id / "manifest.json").read_text(encoding="utf-8"))
    assert "not logged in" in stopped["stopped"]["reason"]
    assert stopped["stopped"]["resume"] == f"run --resume {run_id}"


def test_an_act_file_left_by_an_interrupted_coder_is_checked_not_written_again(tmp_path):
    model = FakeModel()
    first = harness(tmp_path, model).run("explain abc")
    run_dir = tmp_path / first["run_id"]
    # The process died after the coder wrote act 2 and before its verdict was recorded.
    (run_dir / "acts" / "act_02" / "state.json").unlink()
    before = len(model.prompts)
    second = harness(tmp_path, model).run(resume=first["run_id"])
    by_act = {a["act"]: a for a in second["acts"]}
    assert len(model.prompts) == before  # no model call at all
    assert by_act[2]["ok"] and by_act[2]["driver"] == "recovered"


def test_a_fallback_act_is_tried_again_when_the_run_is_resumed(tmp_path):
    broken = {"on": True}

    def act_code(n, attempt):
        if n == 1 and broken["on"]:
            return "def nothing(:\n"
        return GOOD_ACT.replace("act_01", f"act_{n:02d}")

    model = FakeModel(act_code=act_code)
    first = harness(tmp_path, model).run("explain abc", max_repairs=0)
    assert {a["act"]: a.get("fallback") for a in first["acts"]} == {1: True, 2: None}

    broken["on"] = False
    before = len(model.prompts)
    second = harness(tmp_path, model).run(resume=first["run_id"])
    by_act = {a["act"]: a for a in second["acts"]}
    assert "fallback" not in by_act[1] and by_act[1]["ok"] and by_act[2]["reused"] is True
    new = model.prompts[before:]
    assert len(new) == 1 and "Write act 1" in new[0]  # a fresh task, not a repair of the stand-in
    code = (tmp_path / first["run_id"] / "mythos_scene.py").read_text(encoding="utf-8")
    assert "Three whole numbers. One sum." in code


def test_missing_render_tools_do_not_stop_the_acts_from_being_written(tmp_path, monkeypatch):
    monkeypatch.setattr(film_render, "resolve_manim", lambda: ["mock-manim"])

    def no_manim(*args, **kwargs):
        raise FileNotFoundError(2, "No such file or directory", "mock-manim")

    monkeypatch.setattr(film_render.subprocess, "run", no_manim)
    model = FakeModel()
    chain = MythosHarness(runs_dir=tmp_path, run_model=model, model_fallbacks=(),
                          log=lambda _m: None)  # draft renders on
    manifest = chain.run("explain abc", render=True)
    assert manifest["render_error"]["missing_dependencies"] == ["manim"]
    assert all(a["ok"] for a in manifest["acts"]) and "renders" not in manifest
    assert manifest["status"]["outcome"] != "film_ready"


class FakeRenders:
    """Stands in for Manim and ffmpeg: act 2 fails on the first render."""

    def __init__(self, fail_first=(2,)):
        self.calls: list[dict] = []
        self.fail_first = set(fail_first)

    def render_segments(self, run_dir, *, acts, keys, **kw):
        self.calls.append({"acts": list(acts), "keys": dict(keys)})
        first = len(self.calls) == 1
        out = []
        for n in acts:
            bad = first and n in self.fail_first
            video = run_dir / f"seg{n}.mp4"
            video.write_bytes(b"0")
            out.append(film_render.Segment(n, 1 if bad else 0,
                                           "NameError: name 'Cube3' is not defined" if bad
                                           else "ok", 1.0, None if bad else video))
        return out

    def join_segments(self, segments, out, *, fps, **kw):
        out.write_bytes(b"film")
        self.joined = (list(segments), fps)
        return 0, ""


def test_a_failed_act_render_repairs_that_act_and_joins_the_film(tmp_path, monkeypatch):
    fake = FakeRenders()
    monkeypatch.setattr(film_render, "render_segments", fake.render_segments)
    monkeypatch.setattr(film_render, "join_segments", fake.join_segments)
    monkeypatch.setattr(film_render, "probe",
                        lambda video: film_render.Probe(1920, 1080, 30.0, 40.0, 1200))

    def act_code(n, attempt):
        marker = "" if attempt == 1 else "    self.wait(0.5)\n"
        return GOOD_ACT.replace("act_01", f"act_{n:02d}") + marker

    model = FakeModel(act_code=act_code)
    manifest = harness(tmp_path, model, fps=30.0).run("explain abc", render=True, quality="h")

    assert [r["exit_code"] for r in manifest["renders"]] == [1, 0]
    assert manifest["renders"][0]["acts"] == {"1": 0, "2": 1}
    assert manifest["film"] == {"file": "TowerJourney.mp4", "seconds": 40.0, "width": 1920,
                                "height": 1080, "fps": 30.0, "quality": "h"}
    assert manifest["status"]["outcome"] == "film_ready"
    repairs = [p for p in model.prompts if "final-quality render of this act FAILED" in p]
    assert len(repairs) == 1 and "Cube3" in repairs[0] and "act_02.py" in repairs[0]
    # Only the repaired act has a new content key: act 1 is not rendered again.
    first, second = fake.calls
    assert first["keys"][1] == second["keys"][1] and first["keys"][2] != second["keys"][2]
    assert fake.joined[1] == 30.0 and len(fake.joined[0]) == 2
    assert any(s["stage"] == "repair_1" and s["artifact"] == "act_02.py"
               for s in manifest["stages"])


def test_single_call_codegen_is_still_available(tmp_path):
    class Single(FakeModel):
        def __call__(self, prompt, **kw):
            if prompt.startswith("You are the Mythos scene composer's hands"):
                self.prompts.append(prompt)
                return ("```python\nfrom manim import *\nclass One(ThreeDScene):\n"
                        "    def construct(self):\n        self.wait(1)\n```")
            return super().__call__(prompt, **kw)

    manifest = harness(tmp_path, Single(), codegen="single").run("explain abc")
    assert manifest["scene_name"] == "One" and "acts" not in manifest
