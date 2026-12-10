"""fable.acts without Manim: plan, story gate, kit text, act checks, assembly, verify."""

from __future__ import annotations

import ast
import json

import pytest

from fable import acts
from fable.acts import Act, FilmPlan
from fable.contracts import (
    ActOutline,
    Beat,
    Claim,
    ClaimsLedger,
    Formula,
    LookBible,
    MathDossier,
    Number,
    Palette,
    Story,
    SymbolColour,
)
from fable.settings import Settings

NAME = "Alp\u00f6ge"  # the test name with a mark; its ASCII fold is "Alpoge"


def make_story(acts_n: int = 2, seconds: float = 20.0) -> Story:
    outlines = []
    for n in range(1, acts_n + 1):
        outlines.append(ActOutline(
            n=n, title=f"Act {n}", seconds=seconds, purpose="show a thing",
            set_piece="a cube",
            beats=[Beat(seconds=8.0, show="a cube appears", caption="A cube appears.",
                        formula_ids=["area"], number_ids=["pairs"], claim_ids=["c1"]),
                   Beat(seconds=max(0.5, seconds - 3.2 - 8.0), show="it turns",
                        caption="It turns once.")]))
    return Story(title="Two cubes", scene_name="TwoCubes", logline="Cubes.", acts=outlines)


def make_dossier() -> MathDossier:
    return MathDossier(formulas=[Formula(id="area", latex="A = s^2", plain="area")],
                       numbers=[Number(id="pairs", value="15042", meaning="pairs")])


def make_ledger() -> ClaimsLedger:
    return ClaimsLedger(subject="cubes", one_line="Cubes.", status_line="Announced.",
                        names=[NAME],
                        claims=[Claim(id="c1", text="a claim", status="ours", source="us")])


def good_act(n: int = 1) -> str:
    return (f"from fable_kit import *\nimport math\n\n\n"
            f"a{n:02d}_SIDE = 1.6\n\n\n"
            f"def act_{n:02d}(self):\n"
            f"    self.headline('Act {n}', hold=0.4)\n"
            f"    box = Cube(side_length=a{n:02d}_SIDE, fill_color=ACCENT).move_to(self.at(0, 0, 0.8))\n"
            f"    self.play(FadeIn(box), run_time=0.6)\n"
            f"    self.card(r\"a\", r\"\\le\", r\"b\")\n"
            f"    self.cam(phi=60, theta=-60, run_time=math.pi / 3)\n")


# --------------------------------------------------------------------- #
# plan                                                                   #
# --------------------------------------------------------------------- #

def test_plan_film_takes_acts_from_the_story():
    plan = acts.plan_film(make_story(acts_n=3, seconds=20.0))
    assert plan.scene_name == "TwoCubes"
    assert [(a.n, a.name, a.title, a.seconds) for a in plan.acts] == [
        (1, "act_01", "Act 1", 20.0), (2, "act_02", "Act 2", 20.0), (3, "act_03", "Act 3", 20.0)]
    assert plan.seconds == 60.0
    assert plan.acts[0].free_seconds == pytest.approx(20.0 - 3.2)
    assert plan.acts[0].outline["set_piece"] == "a cube"
    assert plan.acts[0].outline["beats"][0]["caption"] == "A cube appears."
    assert plan.kit_plan() == {"scene_name": "TwoCubes", "acts": [
        {"n": n, "title": f"Act {n}", "seconds": 20.0} for n in (1, 2, 3)]}


def test_plan_film_gives_a_short_act_the_minimum_length():
    story = make_story(acts_n=1, seconds=20.0)
    story.acts[0].seconds = 3.0
    assert acts.plan_film(story).acts[0].seconds == acts.MIN_ACT_SECONDS == 8.0


def test_plan_round_trip_and_files(tmp_path):
    plan = acts.plan_film(make_story())
    assert FilmPlan.from_dict(plan.to_dict()) == plan
    assert plan.to_dict()["seconds"] == 40.0
    assert acts.load_plan(tmp_path) is None
    acts.save_plan(tmp_path, plan)
    assert (tmp_path / "acts" / "plan.json").is_file()
    assert acts.load_plan(tmp_path) == plan
    (tmp_path / "acts" / "plan.json").write_text("{broken", encoding="utf-8")
    assert acts.load_plan(tmp_path) is None


def test_constants_of_the_spec():
    assert (acts.FLY_TIME, acts.CLEAR_TIME, acts.MIN_ACT_SECONDS, acts.OVERRUN_TOLERANCE) == (
        2.0, 1.2, 8.0, 1.0)
    assert (acts.ACTS_DIR, acts.PLAN_FILE, acts.KIT_NAME) == ("acts", "plan.json", "fable_kit")
    assert acts.ALLOWED_IMPORTS == frozenset({
        "math", "random", "itertools", "functools", "fractions", "decimal", "collections",
        "numpy", "fable_kit", "manim"})


# --------------------------------------------------------------------- #
# story gate                                                             #
# --------------------------------------------------------------------- #

def test_story_problem_accepts_a_story_inside_the_budget():
    assert acts.story_problem(make_story(), Settings(), make_dossier(), make_ledger()) is None


def test_story_problem_budget_of_acts_seconds_and_beats():
    settings = Settings(seconds=30.0, acts=1, beats_per_act=1)
    problem = acts.story_problem(make_story(), settings, make_dossier(), make_ledger())
    assert problem is not None
    assert "2 acts; the budget is 1" in problem
    assert "40 s in total; the budget is 30 s" in problem
    assert "act 1 has 2 beats; the limit is 1" in problem
    # 15 % over the seconds and 50 % over the beats are still accepted.
    roomy = Settings(seconds=35.0, acts=2, beats_per_act=2)
    assert acts.story_problem(make_story(), roomy, make_dossier(), make_ledger()) is None


def test_story_problem_beats_must_add_up_to_the_act():
    story = make_story(acts_n=1, seconds=40.0)  # beats: 8 + 8.8 = 16.8 s for a 40 s act
    story.acts[0].beats[1].seconds = 8.8
    problem = acts.story_problem(story, Settings(), make_dossier(), make_ledger())
    assert problem is not None and "its beats last 16.8 s but the act lasts 40 s" in problem
    story.acts[0].beats[1].seconds = 40.0 - 8.0 - 5.0  # 5 s free: inside 3.2 + 2
    assert acts.story_problem(story, Settings(), make_dossier(), make_ledger()) is None


def test_story_problem_unknown_ids_and_long_caption():
    story = make_story(acts_n=1)
    beat = story.acts[0].beats[0]
    beat.formula_ids, beat.number_ids, beat.claim_ids = ["nope"], ["missing"], ["c9"]
    beat.caption = " ".join(["word"] * 15)
    problem = acts.story_problem(story, Settings(), make_dossier(), make_ledger())
    assert problem is not None
    assert "act 1 beat 1: unknown formula id(s) nope" in problem
    assert "act 1 beat 1: unknown number id(s) missing" in problem
    assert "act 1 beat 1: unknown claim id(s) c9" in problem
    assert "the caption has 15 words; the limit is 14" in problem


# --------------------------------------------------------------------- #
# kit text                                                               #
# --------------------------------------------------------------------- #

def kit_blocks(text: str) -> dict:
    """Evaluate the four blocks of a kit text (they are plain literals)."""
    values = {}
    for name in ("PLAN", "LOOK", "NUMBERS", "NAMES"):
        start = text.index(f"# >>> {name}\n")
        end = text.index(f"# <<< {name}\n")
        block = text[start:end]
        values[name] = ast.literal_eval(block.split("=", 1)[1].strip())
    return values


def test_kit_template_defaults_fit_the_contracts():
    template = acts.KIT_FILE.read_text(encoding="utf-8")
    compile(template, "fable_kit.py", "exec")
    values = kit_blocks(template)
    assert values["LOOK"] == LookBible().model_dump()
    assert values["PLAN"]["scene_name"] == "FableFilm" and values["PLAN"]["acts"][0]["n"] == 1
    assert values["NUMBERS"] == {} and values["NAMES"] == []
    assert "class FableKit:" in template and "MythosKit" not in template
    assert 'os.environ.get("FABLE_ACT", "")' in template and "M2M_ACT" not in template
    for gone in ("CORAL", "OLIVE", "GOLD"):
        assert gone not in template
    # The kit is a template: it imports nothing from the pipeline.
    imported = {node.module if isinstance(node, ast.ImportFrom) else node.names[0].name
                for node in ast.walk(ast.parse(template))
                if isinstance(node, (ast.Import, ast.ImportFrom))}
    assert not any((name or "").startswith(("fable", "mythos")) for name in imported), imported


def test_kit_source_replaces_the_four_blocks():
    plan = acts.plan_film(make_story())
    look = LookBible(name="Paper", palette=Palette(background="#fafaf0", text="#101010"),
                     symbols=[SymbolColour(symbol=r"\mathrm{rad}", role="accent")])
    numbers = {"pairs": "15042", "ratio": "0.30103"}
    text = acts.kit_source(plan, look, numbers, [NAME, "O'Neil \"Q\""])
    compile(text, "fable_kit.py", "exec")
    values = kit_blocks(text)
    assert values["PLAN"] == plan.kit_plan()
    assert values["LOOK"] == look.model_dump()
    assert values["LOOK"]["symbols"][0]["symbol"] == r"\mathrm{rad}"
    assert values["NUMBERS"] == numbers
    assert values["NAMES"] == [NAME, "O'Neil \"Q\""]
    # Everything outside the blocks is the template, unchanged.
    template = acts.KIT_FILE.read_text(encoding="utf-8")
    assert text.split("# <<< NAMES\n", 1)[1] == template.split("# <<< NAMES\n", 1)[1]
    assert text.split("# >>> PLAN\n", 1)[0] == template.split("# >>> PLAN\n", 1)[0]
    for name in ("PLAN", "LOOK", "NUMBERS", "NAMES"):
        assert text.count(f"# >>> {name}\n") == 1 and text.count(f"# <<< {name}\n") == 1


def test_kit_source_keeps_a_backslash_in_a_value():
    plan = acts.plan_film(make_story(acts_n=1))
    text = acts.kit_source(plan, LookBible(), {"big": r"3.7 \times 10^{26}"}, [])
    assert kit_blocks(text)["NUMBERS"] == {"big": r"3.7 \times 10^{26}"}


def test_draft_source_and_workspace(tmp_path):
    plan = acts.plan_film(make_story())
    act = plan.acts[1]
    draft = acts.draft_source(act)
    compile(draft, "draft.py", "exec")
    assert "from fable_kit import *" in draft and "from act_02 import act_02" in draft
    assert "class Draft(FableKit, ThreeDScene):" in draft and "ACT_FUNCS = {2: act_02}" in draft

    assert acts.act_dir(tmp_path, act) == tmp_path / "acts" / "act_02"
    work = acts.act_dir(tmp_path, act)
    work.mkdir(parents=True)
    (work / "act_02.py").write_text("# the writer's file\n", encoding="utf-8")
    brief = {"act": 2, "name": NAME}
    out = acts.prepare_workspace(tmp_path, plan, act, look=LookBible(),
                                 numbers={"pairs": "15042"}, names=[NAME], brief=brief)
    assert out == work
    assert (work / "act_02.py").read_text(encoding="utf-8") == "# the writer's file\n"
    assert (work / "draft.py").read_text(encoding="utf-8") == draft
    assert json.loads((work / "brief.json").read_text(encoding="utf-8")) == brief
    kit = (work / "fable_kit.py").read_text(encoding="utf-8")
    assert kit_blocks(kit)["NAMES"] == [NAME]
    # A second call refreshes the files and still keeps the act.
    acts.prepare_workspace(tmp_path, plan, act, look=LookBible(), numbers={}, names=[],
                           brief={"act": 2})
    assert (work / "act_02.py").is_file()
    assert kit_blocks((work / "fable_kit.py").read_text(encoding="utf-8"))["NUMBERS"] == {}


# --------------------------------------------------------------------- #
# act checks                                                             #
# --------------------------------------------------------------------- #

ACT1 = Act(1, "Act 1", 20.0)


def errors_of(body: str, **kw) -> list[str]:
    source = "from fable_kit import *\n\n\ndef act_01(self):\n" + body
    return acts.check_act_source(ACT1, source, **kw)


def test_a_good_act_passes_every_check():
    assert acts.check_act_source(ACT1, good_act(1)) == []
    assert acts.check_act_source(ACT1, good_act(1), numbers={}, names=[NAME]) == []


def test_contract_syntax_and_missing_function():
    assert acts.check_act_source(ACT1, "def act_01(self:\n")[0].startswith("syntax error")
    assert "the file must define def act_01(self)" in acts.check_act_source(
        ACT1, "from fable_kit import *\n")
    wrong_args = acts.check_act_source(ACT1, "def act_01(self, x):\n    pass\n")
    assert any("the signature must be def act_01(self)" in e for e in wrong_args)


def test_contract_top_level_names():
    source = good_act(1) + "\nhelper = 3\n\n\ndef other(self):\n    pass\n\n\nprint('x')\n"
    errors = acts.check_act_source(ACT1, source)
    assert any("top-level name 'helper' must start with 'a01_'" in e for e in errors)
    assert any("top-level name 'other' must start with 'a01_'" in e for e in errors)
    assert any("only imports, act_01 and names that start with a01_" in e for e in errors)
    # The prefix belongs to the act: act 2 may not use a01_.
    assert any("'a01_SIDE' must start with 'a02_'" in e
               for e in acts.check_act_source(Act(2, "Act 2", 20.0), good_act(1)))


def test_contract_imports_and_forbidden_calls():
    source = "import os\nfrom pathlib import Path\nimport numpy as np\n" + good_act(1)
    errors = acts.check_act_source(ACT1, source)
    assert any("import of 'os' is not allowed" in e for e in errors)
    assert any("import of 'pathlib' is not allowed" in e for e in errors)
    assert not any("numpy" in e and "not allowed (" not in e for e in errors)
    errors = errors_of("    open('x')\n    eval('1')\n    exec('1')\n    __import__('os')\n"
                       "    self.clear()\n")
    for text in ("file IO is not allowed", "eval is not allowed", "exec is not allowed",
                 "dynamic imports are not allowed", "do not call self.clear()"):
        assert any(text in e for e in errors), text
    assert errors_of("    self.wait(1)\n") == []


def test_static_tex_strings_must_be_raw():
    for call in ('MathTex("\\\\frac{a}{b}")', 'Tex("\\\\textbf{x}")',
                 'self.card("a", "\\\\le", "b")', 'self.formula("\\theta")',
                 'MathTex(f"\\\\frac{{{1}}}{{2}}")', 'MathTex(r"a" "\\\\b")'):
        errors = errors_of(f"    x = {call}\n")
        assert any("is not a raw string" in e for e in errors), call
    for call in ('MathTex(r"\\frac{a}{b}")', 'MathTex("a + b")', 'Tex(R"\\textbf{x}")',
                 'self.card(r"a", r"\\le", r"b")', 'MathTex(rf"\\frac{{{1}}}{{2}}")',
                 'Text("line one\\nline two")', 'self.caption("a\\nb")'):
        assert errors_of(f"    x = {call}\n") == [], call


def test_static_camera_rules():
    assert any("self.camera.frame" in e for e in errors_of(
        "    self.play(self.camera.frame.animate.scale(2))\n"))
    assert any("never animate self.camera" in e for e in errors_of(
        "    self.play(self.camera.animate.scale(2))\n"))
    assert any("use self.cam" in e for e in errors_of(
        "    self.set_camera_orientation(phi=1.0)\n"))
    assert any("ShowCreation is not in Manim Community" in e for e in errors_of(
        "    self.play(ShowCreation(Circle()))\n"))
    assert errors_of("    self.cam(phi=60)\n    self.play(Create(Circle()))\n") == []


def test_static_config_must_not_change():
    for line in ("config.frame_rate = 30", "config['pixel_width'] = 100",
                 "config.frame_width += 1", "config.update({'a': 1})"):
        assert any("must not change config" in e for e in errors_of(f"    {line}\n")), line
    assert errors_of("    w = config.frame_width\n") == []


def test_static_no_hex_colour():
    errors = errors_of("    c = Circle(color='#FF8800')\n")
    assert any("hex colour #FF8800" in e and "ACCENT" in e for e in errors)
    assert any("hex colour" in e for e in errors_of("    c = Circle(color='#ff880080')\n"))
    assert errors_of("    c = Circle(color=ACCENT)\n    t = Text('#1 and #12345')\n") == []
    # A comment or a docstring is not on screen.
    assert errors_of('    """Uses #ff8800 no more."""\n    pass  # was #ff8800\n') == []


def test_numbers_rule():
    numbers = {"pairs": "15042", "ratio": "0.30103", "big": "1234567890"}
    assert errors_of("    t = Text('15042 pairs')\n", numbers=numbers) == []
    assert errors_of("    t = Text('30103 and 34567')\n", numbers=numbers) == []  # substrings
    errors = errors_of("    t = Text('exactly 15043 pairs')\n", numbers=numbers)
    assert errors == ["L5: number 15043 is not in numbers.json: compute it in film_numbers.py "
                      "and use N('id')"]
    # Digit groups typed by hand are one number.
    for typed in (r"MathTex(r'15\,043')", "Text('15,043')", "MathTex(r'15{,}043')"):
        assert any("number 15043" in e for e in errors_of(f"    t = {typed}\n", numbers=numbers))
    assert errors_of(r"    t = MathTex(r'15\,042')" + "\n", numbers=numbers) == []
    # f-strings are checked too; short numbers and code are not.
    assert any("number 99999" in e for e in errors_of(
        "    t = Text(f'{1} of 99999')\n", numbers=numbers))
    assert errors_of("    t = Text('1234 of 2024')\n    k = 123456\n", numbers=numbers) == []
    # With an empty numbers.json every long number is refused; without one nothing is checked.
    assert any("number 15042" in e for e in errors_of("    t = Text('15042')\n", numbers={}))
    assert errors_of("    t = Text('15042')\n") == []


def test_names_rule():
    names = [f"G\u00fcl {NAME}", "Smith"]
    assert acts.ascii_fold(NAME) == "Alpoge"
    assert errors_of(f"    t = Text('{NAME} proved it')\n", names=names) == []
    errors = errors_of("    t = Text('Alpoge proved it')\n", names=names)
    assert errors == [f"L5: the name {NAME!r} is written 'Alpoge': spell it exactly {NAME!r}"]
    assert any("'ALPOGE'" in e for e in errors_of("    self.headline('ALPOGE')\n", names=names))
    assert any("'Alpoege'" in e for e in errors_of("    t = Text('Alpoege')\n", names=names))
    assert any("'Gul'" in e for e in errors_of("    t = Text('Gul A.')\n", names=names))
    # One right and one wrong spelling in the same string is still an error.
    assert errors_of(f"    t = Text('{NAME} and Alpoge')\n", names=names) != []
    # Other words that only contain the letters are not names.
    assert errors_of("    t = Text('Alpogenic Smith')\n", names=names) == []
    assert errors_of("    t = Text('Alpoge')\n") == []
    assert errors_of("    t = Text('Alpoge')\n", names=["Smith"]) == []


# --------------------------------------------------------------------- #
# assembly                                                               #
# --------------------------------------------------------------------- #

def test_assemble_scene_is_one_self_contained_file():
    plan = acts.plan_film(make_story(acts_n=3))
    sources = {n: good_act(n) for n in (1, 2, 3)}
    look = LookBible(palette=Palette(accent="#123456"))
    text = acts.assemble_scene(plan, sources, look=look, numbers={"pairs": "15042"},
                               names=[NAME], title='The "big" \\ film')
    compile(text, "fable_scene.py", "exec")
    tree = ast.parse(text)
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    assert [c.name for c in classes] == ["FableKit", "TwoCubes"]
    assert [ast.unparse(base) for base in classes[1].bases] == ["FableKit", "ThreeDScene"]
    assert "ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03}" in text
    functions = [node.name for node in tree.body if isinstance(node, ast.FunctionDef)]
    for n in (1, 2, 3):
        assert functions.count(f"act_{n:02d}") == 1
        assert text.count(f"a{n:02d}_SIDE = 1.6") == 1
    # The kit is inside with this run's values; the kit import of the acts is gone.
    assert "import fable_kit" not in text and "from fable_kit" not in text
    assert text.count("from manim import *") == 1 and text.count("import math") == 1
    values = kit_blocks(text)
    assert values["LOOK"]["palette"]["accent"] == "#123456"
    assert values["NUMBERS"] == {"pairs": "15042"} and values["NAMES"] == [NAME]
    assert ast.get_docstring(tree).startswith("TwoCubes: a Fable film in 3 acts, 60 s.")
    assert "FABLE_ACT" in ast.get_docstring(tree)


# --------------------------------------------------------------------- #
# fallback                                                               #
# --------------------------------------------------------------------- #

@pytest.mark.parametrize("seconds", [8.0, 12.0, 20.0, 45.0])
def test_fallback_act_passes_the_checks_and_fits_the_budget(seconds):
    story = make_story(acts_n=1, seconds=seconds)
    story.acts[0].title = f"{NAME}'s \"cube\""
    story.acts[0].beats += [Beat(seconds=1.0, show="x", caption=f"Caption {k}.")
                            for k in range(8)]
    act = acts.plan_film(story).acts[0]
    source = acts.fallback_act_source(act)
    assert acts.check_act_source(act, source, numbers={}, names=[NAME]) == []
    compile(source, "act_01.py", "exec")
    assert f"self.headline({act.title!r}" in source
    untils = [float(line.split("(")[1].rstrip(")")) for line in source.splitlines()
              if "self.until(" in line]
    assert len(untils) == source.count("self.caption(") - 1 >= 1
    assert len(untils) <= 6 and untils == sorted(untils)
    # The last caption ends, and is removed, before the clear-out starts.
    assert untils[-1] + 0.4 <= seconds - acts.CLEAR_TIME + 1e-9
    assert "A cube appears." in source


def test_fallback_act_without_captions():
    act = Act(4, "Silent", 10.0, {"beats": [{"caption": ""}, {"show": "x"}]})
    source = acts.fallback_act_source(act)
    assert acts.check_act_source(act, source) == []
    assert "self.caption(" not in source and "self.words('Silent'" in source


# --------------------------------------------------------------------- #
# keys and verify                                                        #
# --------------------------------------------------------------------- #

def test_source_key_follows_plan_look_numbers_and_source():
    plan = acts.plan_film(make_story())
    look, numbers, source = LookBible(), {"pairs": "15042"}, good_act(1)
    key = acts.source_key(plan, look, numbers, source)
    assert key == acts.source_key(acts.plan_film(make_story()), LookBible(),
                                  {"pairs": "15042"}, good_act(1))
    assert len(key) == 64
    assert key != acts.source_key(plan, look, numbers, source + "\n# changed")
    assert key != acts.source_key(plan, LookBible(palette=Palette(accent="#000001")),
                                  numbers, source)
    assert key != acts.source_key(plan, look, {"pairs": "15043"}, source)
    assert key != acts.source_key(plan, look, {**numbers, "more": "1"}, source)
    longer = acts.plan_film(make_story(seconds=21.0))
    assert key != acts.source_key(longer, look, numbers, source)


def test_verify_act_without_render(tmp_path):
    act = Act(1, "Act 1", 20.0)
    missing = acts.verify_act(tmp_path, act, render=False)
    assert not missing.ok and "act_01.py does not exist" in missing.problem

    (tmp_path / "act_01.py").write_text(good_act(1), encoding="utf-8")
    verdict = acts.verify_act(tmp_path, act, render=False)
    assert verdict.ok and verdict.problem is None
    assert verdict.frames == [] and verdict.layout is None and verdict.duration_s is None

    (tmp_path / "act_01.py").write_text(
        good_act(1) + "    t = Text('Alpoge found 99999')\n", encoding="utf-8")
    assert acts.verify_act(tmp_path, act, render=False).ok  # no numbers, no names: not checked
    refused = acts.verify_act(tmp_path, act, numbers={}, names=[NAME], render=False)
    assert not refused.ok and refused.problem.startswith("Static check failed:")
    assert "number 99999" in refused.problem and "spell it exactly" in refused.problem


class FakeRun:
    def __init__(self, video, exit_code=0, timed_out=False, output="boom"):
        self.video, self.exit_code, self.timed_out, self.output = (
            video, exit_code, timed_out, output)

    def tail(self, chars=4000):
        return self.output[-chars:]


def fake_render(monkeypatch, tmp_path, *, duration, layout, blank=0.0, run=None):
    """Replace the draft render, the probe and the frame tools of verify_act."""
    calls = {}

    def render_draft(work, *, scene_file, scene_name, timeout, layout_path=None):
        calls.update(work=work, scene_file=scene_file, scene_name=scene_name,
                     timeout=timeout, layout_path=layout_path)
        layout_path.write_text(json.dumps(layout), encoding="utf-8")
        return run or FakeRun(tmp_path / "draft.mp4")

    def extract_frames(video, times, out_dir, *, prefix="t"):
        calls.update(times=times, out_dir=out_dir, prefix=prefix)
        return [(t, out_dir / f"{prefix}{t:07.2f}s.png") for t in times]

    monkeypatch.setattr(acts.render_tool, "render_draft", render_draft)
    monkeypatch.setattr(acts.render_tool, "probe",
                        lambda video: acts.render_tool.Probe(854, 480, 15.0, duration))
    monkeypatch.setattr(acts.frames_tool, "extract_frames", extract_frames)
    monkeypatch.setattr(acts.frames_tool, "blank_share", lambda frames: blank)
    return calls


def box(box_id, x0, y0, x1, y1, **extra):
    return {"id": box_id, "kind": "text", "fixed": True, "x0": x0, "y0": y0, "x1": x1,
            "y1": y1, "h": y1 - y0, "opacity": 1.0, "text": box_id, **extra}


def test_verify_act_with_a_faked_render(tmp_path, monkeypatch):
    act = Act(1, "Act 1", 20.0)
    (tmp_path / "act_01.py").write_text(good_act(1), encoding="utf-8")
    clean = [{"t": 3.0, "act": 1, "boxes": [box("caption1", -3, -3.6, 3, -3.0)]}]
    calls = fake_render(monkeypatch, tmp_path, duration=20.27, layout=clean)

    verdict = acts.verify_act(tmp_path, act, draft_timeout=77.0)
    assert verdict.ok and verdict.duration_s == 20.27
    assert calls["layout_path"] == tmp_path / "layout.json" and calls["timeout"] == 77.0
    assert (calls["scene_file"], calls["scene_name"]) == ("draft.py", "Draft")
    # Six frames inside the real length: half a second into the act function
    # (the draft starts with 4 set-up frames and the 2 s flight), before the clear-out.
    assert len(verdict.frames) == 6 and calls["out_dir"] == tmp_path / "draft_frames"
    assert calls["times"][0] == pytest.approx(0.27 + 2.0 + 0.5)
    assert calls["times"][-1] == pytest.approx(20.27 - 1.5)
    assert all(frame.name.startswith("verify_") for frame in verdict.frames)
    assert verdict.layout["snapshots"] == 1 and verdict.layout["problems"] == []


def test_verify_act_refuses_overrun_blank_and_failed_drafts(tmp_path, monkeypatch):
    act = Act(1, "Act 1", 20.0)
    (tmp_path / "act_01.py").write_text(good_act(1), encoding="utf-8")
    limit = 20.0 + 4 / 15.0 + 1.0
    fake_render(monkeypatch, tmp_path, duration=limit + 0.05, layout=[])
    over = acts.verify_act(tmp_path, act)
    assert not over.ok and "its budget is 20 s" in over.problem and over.duration_s > limit
    fake_render(monkeypatch, tmp_path, duration=limit - 0.05, layout=[])
    assert acts.verify_act(tmp_path, act).ok

    fake_render(monkeypatch, tmp_path, duration=20.0, layout=[], blank=0.67)
    blank = acts.verify_act(tmp_path, act)
    assert not blank.ok and "empty" in blank.problem and len(blank.frames) == 6
    fake_render(monkeypatch, tmp_path, duration=20.0, layout=[], blank=0.5)
    assert acts.verify_act(tmp_path, act).ok

    fake_render(monkeypatch, tmp_path, duration=20.0, layout=[],
                run=FakeRun(None, exit_code=1, output="NameError: name 'Cub' is not defined"))
    failed = acts.verify_act(tmp_path, act)
    assert not failed.ok and "failed (exit 1)" in failed.problem and "NameError" in failed.problem
    fake_render(monkeypatch, tmp_path, duration=20.0, layout=[],
                run=FakeRun(None, exit_code=124, timed_out=True))
    timed = acts.verify_act(tmp_path, act)
    assert not timed.ok and "timed out" in timed.problem and "too heavy" in timed.problem


def test_verify_act_layout_gate(tmp_path, monkeypatch):
    act = Act(1, "Act 1", 20.0)
    (tmp_path / "act_01.py").write_text(good_act(1), encoding="utf-8")
    bad = [{"t": 5.0, "act": 1, "boxes": [box("card1", -2, 2.0, 9.0, 3.0),
                                          box("tiny", 0, 0, 1, 0.1)]},
           {"t": 6.0, "act": 1, "boxes": [box("tiny", 0, 0, 1, 0.1)]}]
    fake_render(monkeypatch, tmp_path, duration=20.0, layout=bad)
    advisory = acts.verify_act(tmp_path, act)
    assert advisory.ok and advisory.layout["counts"] == {
        "overlap": 0, "off_frame": 1, "too_small": 1}
    strict = acts.verify_act(tmp_path, act, layout_gate="strict")
    assert not strict.ok and "off_frame" in strict.problem and "card1" in strict.problem
    assert "too_small" not in strict.problem and strict.layout == advisory.layout
    # Text that is only too small does not refuse the act, also when the gate is strict.
    fake_render(monkeypatch, tmp_path, duration=20.0, layout=[
        {"t": t, "act": 1, "boxes": [box("tiny", 0, 0, 1, 0.1)]} for t in (5.0, 6.0)])
    assert acts.verify_act(tmp_path, act, layout_gate="strict").ok


def test_verify_act_lets_a_missing_render_tool_through(tmp_path, monkeypatch):
    act = Act(1, "Act 1", 20.0)
    (tmp_path / "act_01.py").write_text(good_act(1), encoding="utf-8")

    def render_draft(work, **kw):
        raise acts.RenderEnvironmentError(("latex",))

    monkeypatch.setattr(acts.render_tool, "render_draft", render_draft)
    with pytest.raises(acts.RenderEnvironmentError):
        acts.verify_act(tmp_path, act)


def test_acts_module_is_a_silo():
    tree = ast.parse((acts.KIT_FILE.parent.parent / "acts.py").read_text(encoding="utf-8"))
    roots = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            roots.add((node.module or "").split(".")[0])
    assert not roots & {"mythos", "studio", "astra", "manim", "numpy"}, roots
