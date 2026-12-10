"""The Fable kit with real Manim: one act alone, two acts joined, the layout
recorder, and the kit helpers (num, words, label, formula, card, headline).

These tests need Manim, ffmpeg and ffprobe; the last one also needs LaTeX
with dvisvgm. They render 854x480 at 15 fps, acts of 9 to 10 seconds.

Clock arithmetic used below. An act rendered alone starts with 4 set-up
frames. Act 1 has no flight in: its draft lasts ``seconds - 1.5 + 4/15``,
and the act clock ``c`` is at draft time ``c - 1.5 + 4/15``. Every other act
lasts ``seconds + 4/15``.
"""

from __future__ import annotations

import importlib.util
import json
import shutil

import pytest

pytest.importorskip("manim", reason="Manim is needed for the Fable render tests")

from fable import acts  # noqa: E402
from fable.contracts import ActOutline, Beat, LookBible, Palette, Story, SymbolColour  # noqa: E402
from fable.tools import frames, render  # noqa: E402
from fable.tools.layout import FRAME_W, analyze_layout  # noqa: E402

pytestmark = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg and ffprobe are needed for the Fable render tests")

needs_latex = pytest.mark.skipif(
    shutil.which("latex") is None or shutil.which("dvisvgm") is None,
    reason="latex and dvisvgm are needed for the formula tests")
needs_pillow = pytest.mark.skipif(importlib.util.find_spec("PIL") is None,
                                  reason="Pillow is needed to look at the frames")

SETUP = render.SETUP_FRAMES / render.DRAFT_FPS
NAME = "Alpöge"

CUBE_ACT = '''from fable_kit import *


def act_NN(self):
    self.headline("Act NN", hold=0.4)
    box = Cube(side_length=1.6, fill_color=ACCENT, fill_opacity=0.9).move_to(self.at(0, 0, 0.8))
    ring = Circle(radius=2.2, color=ACCENT2).move_to(self.at(0, 0, 0))
    self.play(FadeIn(box), Create(ring), run_time=0.6)
    self.caption("A cube on the deck of station NN.")
    self.cam(phi=62, theta=-60, zoom=0.9, run_time=1.0)
    self.orbit(0.1)
    self.wait(0.6)
    self.zoom_to(ring, zoom=1.6, run_time=0.8)
    self.pull_back(run_time=0.8)
'''


def make_story(seconds: list[float], scene_name: str = "FableRenderTest") -> Story:
    return Story(title="Render test", scene_name=scene_name, logline="A test.", acts=[
        ActOutline(n=n, title=f"Act {n}", seconds=s, purpose="test", set_piece="a cube",
                   beats=[Beat(seconds=s - 3.2, show="a cube", caption=f"Caption of act {n}.")])
        for n, s in enumerate(seconds, start=1)])


def workspace(tmp_path, plan, n, source, *, look=None, numbers=None, names=None):
    act = plan.acts[n - 1]
    work = acts.prepare_workspace(tmp_path, plan, act, look=look or LookBible(),
                                  numbers=numbers or {}, names=names or [], brief={"act": n})
    (work / f"{act.name}.py").write_text(source, encoding="utf-8")
    return work, act


def boxes_with(snapshots, **wanted):
    """``(snapshot, box)`` for every box whose keys equal ``wanted`` (text: prefix)."""
    found = []
    for snapshot in snapshots:
        for box in snapshot.get("boxes", []):
            if all(str(box.get(key, "")).startswith(value) if key in ("text", "id")
                   else box.get(key) == value for key, value in wanted.items()):
                found.append((snapshot, box))
    return found


def centre(box):
    return (box["x0"] + box["x1"]) / 2.0, (box["y0"] + box["y1"]) / 2.0


def load(work):
    return json.loads((work / "layout.json").read_text(encoding="utf-8"))


# --------------------------------------------------------------------- #
# one act alone                                                          #
# --------------------------------------------------------------------- #

def test_each_act_renders_alone_and_lasts_its_budget(tmp_path):
    plan = acts.plan_film(make_story([9.0, 9.0]))
    durations = {}
    for n in (1, 2):
        work, act = workspace(tmp_path, plan, n, CUBE_ACT.replace("NN", f"{n:02d}"))
        verdict = acts.verify_act(work, act, draft_timeout=600.0)
        assert verdict.ok, verdict.problem
        durations[n] = verdict.duration_s
        assert len(verdict.frames) == 6 and all(frame.is_file() for frame in verdict.frames)
        # The last three sampled frames show the cube and the caption.
        assert frames.blank_share([(0.0, frame) for frame in verdict.frames[3:]]) == 0.0
        info = render.probe(render.find_final_video(work / "draft_media"))
        assert (info.width, info.height, info.fps) == (854, 480, 15.0)
        # The recorder was on: only snapshots of this act, on its own clock, no errors.
        snapshots = load(work)
        assert snapshots and verdict.layout["snapshots"] == len(snapshots)
        assert all(s["act"] == n and "error" not in s for s in snapshots), snapshots
        assert 2.0 <= snapshots[0]["t"] <= 3.0 and snapshots[-1]["t"] == pytest.approx(9.0, abs=0.1)
        assert boxes_with(snapshots, id="caption", fixed=True)
        assert boxes_with(snapshots, id="headline", cover=True)
        assert "recorder_errors" not in verdict.layout
        assert verdict.layout["counts"]["off_frame"] == 0
    # Each draft is the act plus the set-up frames; act 1 has no flight in.
    assert durations[2] == pytest.approx(9.0 + SETUP, abs=0.15)
    assert durations[1] == pytest.approx(9.0 - 1.5 + SETUP, abs=0.15)


def test_fallback_act_renders_and_lasts_its_budget(tmp_path):
    plan = acts.plan_film(make_story([9.0, 9.0]))
    act = plan.acts[1]
    work, _ = workspace(tmp_path, plan, 2, acts.fallback_act_source(act))
    verdict = acts.verify_act(work, act, numbers={}, names=[NAME], draft_timeout=600.0)
    assert verdict.ok, verdict.problem
    assert verdict.duration_s == pytest.approx(9.0 + SETUP, abs=0.15)
    assert boxes_with(load(work), id="caption", text="Caption of act 2.")


# --------------------------------------------------------------------- #
# two acts, rendered alone and joined                                    #
# --------------------------------------------------------------------- #

def test_two_acts_render_in_parallel_and_join_frame_exactly(tmp_path):
    plan = acts.plan_film(make_story([9.0, 10.0], scene_name="TwoActFilm"))
    look, numbers = LookBible(), {}
    sources = {n: CUBE_ACT.replace("NN", f"{n:02d}") for n in (1, 2)}
    scene = acts.assemble_scene(plan, sources, look=look, numbers=numbers, names=[],
                                title="two cubes")
    (tmp_path / "fable_scene.py").write_text(scene, encoding="utf-8")
    keys = {n: acts.source_key(plan, look, numbers, sources[n]) for n in (1, 2)}

    def render_all():
        return render.render_segments(
            tmp_path, scene_file="fable_scene.py", scene_name=plan.scene_name, acts=[1, 2],
            quality="l", timeout=900.0, workers=2, keys=keys)

    segments = render_all()
    for segment in segments:
        assert segment.exit_code == 0 and segment.video is not None, segment.output[-3000:]
        assert not segment.reused
        assert (tmp_path / "media" / f"act_{segment.act:02d}" / "render.log").is_file()
    parts = [render.probe(segment.video) for segment in segments]
    assert parts[0].duration_s == pytest.approx(9.0 - 1.5 + SETUP, abs=0.15)
    assert parts[1].duration_s == pytest.approx(10.0 + SETUP, abs=0.15)

    film = tmp_path / "media" / f"{plan.scene_name}.mp4"
    code, output = render.join_segments([s.video for s in segments], film, fps=15.0)
    assert code == 0, output
    info = render.probe(film)
    assert (info.width, info.height, info.fps) == (854, 480, 15.0)
    # Frame-exact: the film is the two segments without their set-up frames.
    assert parts[0].frames and parts[1].frames
    assert info.frames == parts[0].frames + parts[1].frames - 2 * render.SETUP_FRAMES
    assert info.duration_s == pytest.approx(9.0 - 1.5 + 10.0, abs=0.2)
    # Both acts have a picture in the film.
    shots = frames.extract_frames(film, [4.0, 7.5 + 5.5], tmp_path / "film_frames")
    assert len(shots) == 2 and frames.blank_share(shots) == 0.0

    # A second call with the same keys renders nothing.
    again = render_all()
    assert all(s.reused and s.exit_code == 0 for s in again)
    assert [s.video for s in again] == [s.video for s in segments]

    # No jump at the join: the last frame of act 1 and the first frame of act 2
    # show the same rest pose.
    if importlib.util.find_spec("PIL") is not None:
        from PIL import Image, ImageChops, ImageStat

        first = parts[0].frames - render.SETUP_FRAMES  # frames of act 1 in the film
        seam = frames.extract_frames(film, [(first - 0.5) / 15.0, (first + 0.5) / 15.0],
                                     tmp_path / "seam")
        assert len(seam) == 2
        with Image.open(seam[0][1]) as before, Image.open(seam[1][1]) as after:
            difference = ImageChops.difference(before.convert("RGB"), after.convert("RGB"))
            assert max(ImageStat.Stat(difference).mean) < 3.0


# --------------------------------------------------------------------- #
# layout recorder                                                        #
# --------------------------------------------------------------------- #

LAYOUT_ACT = '''from fable_kit import *


def act_02(self):
    a02_note = Text("Floor note", font_size=40, color=INK).move_to(self.at(3, 1))
    self.play(FadeIn(a02_note), run_time=0.4)
    self.caption("A caption in the lower third.")
    a02_tag = self.label("Tag", self.at(-3, 1))
    self.play(FadeIn(a02_tag), run_time=0.4)
    self.cam(center=a02_note, zoom=2.0, run_time=0.8)
    self.pull_back(run_time=0.8)
    a02_lost = self.fixed(Text("Off the frame", font_size=40, color=INK).move_to(RIGHT * 6.4))
    self.play(FadeIn(a02_lost), run_time=0.4)
    self.wait(0.5)
'''


def test_layout_recorder_boxes_projection_and_an_off_frame_label(tmp_path):
    # Act 2: its station is 18 units from the origin, so a projection that
    # forgets the frame centre gives boxes far outside the frame.
    plan = acts.plan_film(make_story([9.0, 9.0]))
    work, act = workspace(tmp_path, plan, 2, LAYOUT_ACT)
    verdict = acts.verify_act(work, act, draft_timeout=600.0, layout_gate="strict")
    snapshots = load(work)
    assert snapshots and all("error" not in s and s["act"] == 2 for s in snapshots), snapshots

    # A world text at self.at(3, 1), top-down at zoom 1: the box is at (3, 1).
    notes = boxes_with(snapshots, text="Floor note")
    rest = [(s, b) for s, b in notes if s["zoom"] == 1.0]
    close = [(s, b) for s, b in notes if s["zoom"] == 2.0]
    assert rest and close
    _, note = rest[0]
    assert (note["kind"], note["fixed"], note["mode"]) == ("text", False, "world")
    assert centre(note) == pytest.approx((3.0, 1.0), abs=0.06)
    width = note["x1"] - note["x0"]
    assert 1.0 < width < 5.0 and note["h"] == pytest.approx(note["y1"] - note["y0"], abs=0.002)
    assert all(b["id"] == note["id"] for _, b in notes)  # one mobject keeps one id
    # After cam(center=note, zoom=2): the box is at the frame centre and twice as wide.
    _, zoomed = close[0]
    assert centre(zoomed) == pytest.approx((0.0, 0.0), abs=0.06)
    assert zoomed["x1"] - zoomed["x0"] == pytest.approx(2.0 * width, rel=0.03)
    assert zoomed["em"] == pytest.approx(2.0 * note["em"], rel=0.03)

    # The caption: fixed in frame, centred, 0.35 above the bottom edge, one box.
    captions = boxes_with(snapshots, id="caption")
    assert captions and {b["id"] for _, b in captions} == {"caption1"}
    _, caption = captions[0]
    assert caption["fixed"] and caption["mode"] == "frame" and caption["kind"] == "text"
    assert caption["text"] == "A caption in the lower third."
    assert centre(caption)[0] == pytest.approx(0.0, abs=0.03)
    assert caption["y0"] == pytest.approx(-4.0 + 0.35, abs=0.03)
    assert caption["opacity"] == pytest.approx(1.0, abs=0.01)
    # The caption does not move when the camera zooms.
    assert {(b["x0"], b["y0"], b["x1"], b["y1"]) for _, b in captions} == {
        (caption["x0"], caption["y0"], caption["x1"], caption["y1"])}

    # The label: a billboard at self.at(-3, 1). It keeps its size when the camera zooms.
    tags = boxes_with(snapshots, text="Tag")
    assert tags and all(b["mode"] == "billboard" and not b["fixed"] for _, b in tags)
    assert all(b["id"].startswith("label") for _, b in tags)
    tag_rest = next(b for s, b in tags if s["zoom"] == 1.0)
    tag_close = next(b for s, b in tags if s["zoom"] == 2.0)
    assert centre(tag_rest) == pytest.approx((-3.0, 1.0), abs=0.06)
    assert centre(tag_close) == pytest.approx((-12.0, 0.0), abs=0.12)
    assert tag_close["x1"] - tag_close["x0"] == pytest.approx(
        tag_rest["x1"] - tag_rest["x0"], abs=0.01)

    # The fixed text at RIGHT * 6.4 leaves the frame: the strict gate refuses the act.
    lost = boxes_with(snapshots, text="Off the frame")
    assert lost and all(b["fixed"] for _, b in lost)
    assert lost[0][1]["x1"] > FRAME_W / 2
    report = verdict.layout
    assert report["counts"] == {"overlap": 0, "off_frame": 1, "too_small": 0}, report
    problem = report["problems"][0]
    assert problem["kind"] == "off_frame" and problem["ids"] == [lost[0][1]["id"]]
    assert "at the right" in problem["detail"] and problem["count"] >= 2
    assert not verdict.ok and "off_frame" in verdict.problem
    assert verdict.duration_s == pytest.approx(9.0 + SETUP, abs=0.15)
    assert len(verdict.frames) == 6
    # The same draft passes the advisory gate (the default).
    assert analyze_layout(snapshots) == report


# --------------------------------------------------------------------- #
# the kit helpers with LaTeX                                             #
# --------------------------------------------------------------------- #

HELPERS_ACT = '''from fable_kit import *


def act_01(self):
    self.headline("Alpöge", hold=0.4)
    a01_f = self.formula(r"\\theta", "=", r"\\frac{s}{r}").move_to(self.at(0, 1.5))
    a01_n = self.num("pairs", font_size=56).move_to(self.at(-3, -0.5))
    a01_w = self.words("angle θ ≤ π", size=36).move_to(self.at(3, -0.5))
    a01_l = lean_line("theorem t : ∀ n : ℕ, n ≤ 2 ^ n := sorry", cw=0.2)
    a01_l.move_to(self.at(0, -2.2))
    self.play(FadeIn(a01_f), FadeIn(a01_n), FadeIn(a01_w), FadeIn(a01_l), run_time=0.5)
    self.wait(0.5)
    self.play(FadeOut(a01_f), run_time=0.3)
    self.card(r"s", "=", r"r", r"\\theta")
    self.wait(0.6)
    self.card(r"a + b = c")
    self.wait(0.8)
    self.card(None)
    assert N("pairs") == "15042"
'''


def magenta_pixels(path) -> int:
    """Pixels of the accent colour of the test look (#ff00ff)."""
    from PIL import Image

    with Image.open(path) as image:
        pixels = image.convert("RGB")
        data = pixels.tobytes()
    count = 0
    for k in range(0, len(data), 3):
        r, g, b = data[k], data[k + 1], data[k + 2]
        if r > 150 and b > 150 and g < 110:
            count += 1
    return count


@needs_latex
@needs_pillow
def test_num_words_formula_card_headline_and_symbol_colours(tmp_path):
    plan = acts.plan_film(make_story([10.0], scene_name="HelpersFilm"))
    look = LookBible(palette=Palette(accent="#ff00ff"),
                     symbols=[SymbolColour(symbol=r"\theta", role="accent", meaning="angle")])
    numbers, names = {"pairs": "15042"}, [NAME]
    work, act = workspace(tmp_path, plan, 1, HELPERS_ACT, look=look, numbers=numbers,
                          names=names)
    verdict = acts.verify_act(work, act, numbers=numbers, names=names, draft_timeout=600.0)
    assert verdict.ok, verdict.problem
    assert verdict.duration_s == pytest.approx(10.0 - 1.5 + SETUP, abs=0.15)
    snapshots = load(work)
    assert snapshots and all("error" not in s for s in snapshots), snapshots

    # The headline with a non-ASCII name: one cover box with the true text.
    headlines = boxes_with(snapshots, id="headline")
    assert headlines and all(b["cover"] and b["fixed"] and b["text"] == NAME
                             for _, b in headlines)
    assert centre(headlines[0][1]) == pytest.approx((0.0, 0.0), abs=0.05)

    # self.num: the digits come from NUMBERS, grouped with thin spaces.
    number = boxes_with(snapshots, text=r"15\,042")
    assert number and number[0][1]["kind"] == "tex" and number[0][1]["mode"] == "world"
    assert centre(number[0][1]) == pytest.approx((-3.0, -0.5), abs=0.06)

    # self.words with Greek letters and a relation: one text box at its place.
    words = boxes_with(snapshots, text="angle θ ≤ π")
    assert words and words[0][1]["kind"] == "text"
    assert centre(words[0][1]) == pytest.approx((3.0, -0.5), abs=0.06)
    assert len({b["id"] for _, b in words}) == 1

    # lean_line: one box for the whole line.
    lean = boxes_with(snapshots, text="theorem t :")
    assert lean and lean[0][1]["kind"] == "text" and len({b["id"] for _, b in lean}) == 1
    assert centre(lean[0][1])[1] == pytest.approx(-2.2, abs=0.15)

    # self.formula in the scene, then two cards at the top of the frame.
    formula = boxes_with(snapshots, text=r"\theta = \frac{s}{r}")
    assert formula and formula[0][1]["kind"] == "tex" and not formula[0][1]["fixed"]
    cards = boxes_with(snapshots, id="card")
    assert {b["id"] for _, b in cards} == {"card1", "card2"}
    assert all(b["kind"] == "tex" and b["fixed"] for _, b in cards)
    assert all(b["y1"] == pytest.approx(4.0 - 0.35, abs=0.03) for _, b in cards)
    assert all(centre(b)[0] == pytest.approx(0.0, abs=0.03) for _, b in cards)
    assert not boxes_with(snapshots[-1:], id="card")  # card(None) removed it
    assert verdict.layout["counts"] == {"overlap": 0, "off_frame": 0, "too_small": 0}, (
        verdict.layout)

    # Symbol colours on the frames. The act clock c is at draft time c - 1.5 + 4/15.
    video = render.find_final_video(work / "draft_media")
    at = {name: clock - 1.5 + SETUP for name, clock in
          (("formula", 4.25), ("card_theta", 5.7), ("card_plain", 7.0))}
    shots = dict(zip(at, frames.extract_frames(video, list(at.values()), tmp_path / "colour")))
    assert len(shots) == 3
    assert magenta_pixels(shots["formula"][1]) >= 20     # \theta is a part: accent colour
    assert magenta_pixels(shots["card_theta"][1]) >= 20  # the card colours it as well
    assert magenta_pixels(shots["card_plain"][1]) == 0   # no \theta part: all INK
