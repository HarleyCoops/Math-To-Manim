"""The act pipeline with real Manim: write two acts with a fake coder, draft
each alone, assemble, render the acts in parallel, join.

No LaTeX is used, so the test needs Manim and ffmpeg only.
"""

from __future__ import annotations

import importlib.util
import json
import shutil

import pytest

from mythos import film_render
from mythos.harness import MythosHarness

pytestmark = pytest.mark.skipif(
    importlib.util.find_spec("manim") is None or shutil.which("ffmpeg") is None
    or shutil.which("ffprobe") is None,
    reason="manim, ffmpeg and ffprobe are needed for the act render test",
)

ACT = '''from mythos_kit import *


def act_NN(self):
    self.headline("Act NN", hold=0.4)
    box = Cube(side_length=1.6, fill_color=CORAL, fill_opacity=0.9).move_to(self.at(0, 0, 0.8))
    ring = Circle(radius=2.2, color=BLUE).move_to(self.at(0, 0, 0))
    self.play(FadeIn(box), Create(ring), run_time=0.6)
    self.caption("A cube on the deck of station NN.")
    self.cam(phi=62, theta=-60, zoom=0.9, run_time=1.0)
    self.orbit(0.1)
    self.wait(0.6)
    self.zoom_to(ring, zoom=1.6, run_time=0.8)
    self.pull_back(run_time=0.8)
'''

SPEC = {
    "scene_name": "TwoActJourney",
    "palette": {"background": "#0c0c0b", "text": "#faf9f5"},
    "objects": [],
    "acts": [{"act": n, "title": f"Act {n}", "seconds": 9.0,
              "beats": [{"b": 1, "verb": "SHOW", "s": 5.0, "do": "show a cube",
                         "caption": "A cube."}]} for n in (1, 2)],
}
PAD = "x" * 600


def fake_model(prompt, *, system_extra=None, command=None, model=None, timeout=None):
    for n in (1, 2):
        if f"act_{n:02d}.py" in prompt[:400]:
            return "```python\n" + ACT.replace("NN", f"{n:02d}") + "```"
    if "Scene Composer of the Mythos chain" in prompt:
        return json.dumps(SPEC)
    if "Math Director of" in prompt[:400]:
        return json.dumps({"formulas": [{"id": "F"}], "pad": PAD})
    if "Cinematographer of" in prompt[:400]:
        return json.dumps({"shots": [{"beat": k} for k in range(8)], "pad": PAD})
    return json.dumps({"pad": PAD})


def test_two_acts_are_drafted_rendered_alone_and_joined(tmp_path):
    harness = MythosHarness(runs_dir=tmp_path, run_model=fake_model, model_fallbacks=(),
                            workers=2, log=lambda _m: None)
    manifest = harness.run("two cubes", render=True, quality="l")
    run_dir = tmp_path / manifest["run_id"]

    assert manifest["status"]["outcome"] == "film_ready", (run_dir / "render_0.log").read_text()
    assert all(act["ok"] and "fallback" not in act for act in manifest["acts"]), manifest["acts"]
    # Each draft is the act plus the set-up frames; act 1 has no flight in.
    drafts = {act["act"]: act["draft_seconds"] for act in manifest["acts"]}
    setup = film_render.SETUP_FRAMES / film_render.DRAFT_FPS
    assert drafts[2] == pytest.approx(9.0 + setup, abs=0.15)
    assert drafts[1] == pytest.approx(9.0 - 1.5 + setup, abs=0.15)

    film = run_dir / manifest["film"]["file"]
    info = film_render.probe(film)
    assert info.duration_s == pytest.approx(9.0 - 1.5 + 9.0, abs=0.2)
    assert (info.width, info.height) == (854, 480)
    # The film has a picture: the middle frame of each act is not a flat background.
    frames = film_render.extract_frames(film, [4.0, 13.0], tmp_path / "frames")
    assert len(frames) == 2 and film_render.blank_share(frames) == 0.0


TEX_ACT = '''from mythos_kit import *


def act_01(self):
    formula = MathTex(r"a", r"+", r"b", r"=", r"c", font_size=56, color=INK)
    formula.move_to(self.at(0, 2.2))
    formula[4].set_color(CORAL)
    lean = lean_block(["theorem statement : \\u2200 n : \\u2115, n \\u2264 2 ^ n := sorry",
                       "  -- announced, not proved here"], cw=0.2)
    lean.move_to(self.at(0, -0.6))
    self.play(Write(formula), FadeIn(lean), run_time=0.8)
    self.caption("A statement with sorry is announced, not proved.")
    halo = glow(lean.rows[0].span("sorry"), GOLD)
    self.add(halo)
    self.zoom_to(lean.rows[0].span("sorry"), zoom=2.4, run_time=0.8,
                 added=[dim(formula, 0.25)])
    self.pull_back(run_time=0.6, added=[dim(formula, 1.0), FadeOut(halo)])
    self.cam(phi=60, theta=-70, run_time=0.8)
    self.card(r"n", r"\\le", r"2^{n}")
    self.wait(0.4)
    self.card(None)
'''


@pytest.mark.skipif(shutil.which("latex") is None or shutil.which("dvisvgm") is None,
                    reason="latex and dvisvgm are needed for the formula and Lean grid test")
def test_formula_card_and_lean_grid_render_in_a_draft(tmp_path):
    spec = dict(SPEC, scene_name="LeanGridJourney", acts=[dict(SPEC["acts"][0], seconds=10.0)])

    def model(prompt, **kw):
        if "act_01.py" in prompt[:400]:
            return "```python\n" + TEX_ACT + "```"
        if "Scene Composer of the Mythos chain" in prompt:
            return json.dumps(spec)
        return fake_model(prompt, **kw)

    harness = MythosHarness(runs_dir=tmp_path, run_model=model, model_fallbacks=(),
                            log=lambda _m: None)
    manifest = harness.run("a lean statement", max_repairs=0)
    run_dir = tmp_path / manifest["run_id"]
    act = manifest["acts"][0]
    assert act["ok"] and "fallback" not in act, (
        run_dir / "acts" / "act_01" / "state.json").read_text()
    row = (run_dir / "acts" / "act_01" / "verify_frames")
    assert len(list(row.glob("*.png"))) == 6


KIT_ACT = '''from mythos_kit import *


def act_01(self):
    def height(u, v):
        return self.at(u, v, 1.0 + np.cos(u) * np.cos(v))
    hill = lit_surface(height, (-3, 3), (-2, 2), resolution=(10, 8))
    self.add(hill, glow_tube(lambda u: height(u, 0) + 0.15 * OUT, (-3, 3), samples=12))
    self.depth_fade(hill)
    self.caption("First line.")
    self.caption("Second line.")
    self.cam(phi=60, theta=-60, run_time=0.4)
'''


def test_a_still_of_the_3d_helpers_has_a_lit_picture(tmp_path):
    from PIL import Image

    from mythos import stage_agent

    message, picture = stage_agent.render_still(tmp_path / "still", KIT_ACT)
    assert picture is not None, message
    with Image.open(picture) as image:
        assert image.size == stage_agent.STILL_SIZE
        middle = image.convert("RGB").crop((320, 180, 960, 540))
        assert len(set(middle.getdata())) > 100
