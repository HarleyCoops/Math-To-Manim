"""fable.tools.frames with real ffmpeg and Pillow: extract, sample, blank test, sheet.

The last part tests the parts of fable.tools.render that need no Manim: the
path rules, the missing-tool detection, the Manim command and its
environment (with a fake process), the probe and the frame-exact join.
"""

from __future__ import annotations

import shutil
import subprocess

import pytest

from fable.tools import frames, render
from fable.tools.frames import blank_share, contact_sheet, extract_frames, sample_times

needs_ffmpeg = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg and ffprobe are needed for the frame extraction tests")


def make_video(path, source, seconds=2.0):
    """A small test video from one of ffmpeg's own sources (no input file)."""
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", source, "-t", f"{seconds:g}",
         "-pix_fmt", "yuv420p", str(path)], check=True, capture_output=True, timeout=120)
    return path


def make_image(path, size=(320, 180), background=(12, 12, 11), marks=()):
    """A flat image with rectangles: ``marks`` are ``(box, colour)``."""
    Image = pytest.importorskip("PIL.Image", reason="Pillow is needed for image tests")
    from PIL import ImageDraw

    image = Image.new("RGB", size, background)
    draw = ImageDraw.Draw(image)
    for rectangle, colour in marks:
        draw.rectangle(rectangle, fill=colour)
    image.save(path)
    return path


# --------------------------------------------------------------------- #
# sample_times                                                           #
# --------------------------------------------------------------------- #

def test_sample_times_spreads_inside_the_video():
    assert sample_times(10.0, 5) == [0.0, 2.45, 4.9, 7.35, 9.8]
    assert sample_times(10.0, 3, start=1.0, end_margin=1.5) == [1.0, 4.75, 8.5]
    assert sample_times(10.0, 1) == [4.9]
    assert sample_times(10.0, 2) == [0.0, 9.8]
    times = sample_times(20.27, 6, start=1.0, end_margin=1.5)
    assert len(times) == 6 and times[0] == 1.0 and times[-1] == pytest.approx(18.77)
    assert times == sorted(times)


def test_sample_times_edge_cases():
    assert sample_times(10.0, 0) == [] and sample_times(0.0, 4) == []
    assert sample_times(-1.0, 4) == []
    # A video shorter than the margins: every time is still inside it.
    short = sample_times(0.5, 3, start=1.0, end_margin=1.5)
    assert len(short) == 3 and all(0.0 <= t < 0.5 for t in short)
    assert all(0.0 <= t <= 2.0 for t in sample_times(2.0, 4, start=-3.0))


# --------------------------------------------------------------------- #
# extract_frames                                                         #
# --------------------------------------------------------------------- #

@needs_ffmpeg
def test_extract_frames_writes_one_png_for_each_time(tmp_path):
    Image = pytest.importorskip("PIL.Image", reason="Pillow is needed to read the frames")
    video = make_video(tmp_path / "bars.mp4", "testsrc=size=320x180:rate=15", seconds=2.0)
    out = tmp_path / "frames"
    shots = extract_frames(video, [0.0, 0.5, 1.9], out)
    assert [t for t, _ in shots] == [0.0, 0.5, 1.9]
    assert [p.name for _, p in shots] == ["t0000.00s.png", "t0000.50s.png", "t0001.90s.png"]
    for _, path in shots:
        with Image.open(path) as image:
            assert image.size == (320, 180)
    # testsrc draws a running counter: frames of different times differ.
    assert shots[0][1].read_bytes() != shots[2][1].read_bytes()


@needs_ffmpeg
def test_extract_frames_after_the_end_gives_no_file_and_prefix_is_used(tmp_path):
    video = make_video(tmp_path / "bars.mp4", "testsrc=size=160x90:rate=15", seconds=1.0)
    out = tmp_path / "deep" / "frames"
    stale = out / "v0005.00s.png"
    out.mkdir(parents=True)
    stale.write_bytes(b"old")
    shots = extract_frames(video, [0.2, 5.0], out, prefix="v")
    assert [(t, p.name) for t, p in shots] == [(0.2, "v0000.20s.png")]
    assert not stale.exists()  # no frame of an older video is left for a time that fails
    assert extract_frames(video, [], out) == []
    # A negative time is the first frame.
    assert len(extract_frames(video, [-1.0], out)) == 1


def test_extract_frames_reports_a_missing_ffmpeg(tmp_path, monkeypatch):
    def no_ffmpeg(*args, **kwargs):
        raise FileNotFoundError(2, "No such file or directory", "ffmpeg")

    monkeypatch.setattr(frames.subprocess, "run", no_ffmpeg)
    with pytest.raises(frames.RenderEnvironmentError) as caught:
        extract_frames(tmp_path / "x.mp4", [0.0], tmp_path / "out")
    assert caught.value.dependencies == ("ffmpeg",)


# --------------------------------------------------------------------- #
# blank_share                                                            #
# --------------------------------------------------------------------- #

def test_blank_share_of_no_frames_is_one():
    assert blank_share([]) == 1.0


def test_blank_share_counts_flat_frames(tmp_path):
    flat = make_image(tmp_path / "flat.png")
    light = make_image(tmp_path / "light.png", background=(250, 249, 245))
    picture = make_image(tmp_path / "picture.png",
                         marks=[((100, 60, 220, 120), (217, 119, 87))])
    text = make_image(tmp_path / "text.png", marks=[((150, 80, 170, 84), (250, 249, 245))])
    assert blank_share([(0.0, flat)]) == 1.0 and blank_share([(0.0, light)]) == 1.0
    assert blank_share([(0.0, picture)]) == 0.0
    assert blank_share([(0.0, text)]) == 0.0  # a small bright mark is a picture
    assert blank_share([(0.0, flat), (1.0, picture), (2.0, light), (3.0, text)]) == 0.5
    assert blank_share([(0.0, flat), (1.0, flat), (2.0, picture)]) == pytest.approx(2 / 3)


def test_blank_share_ignores_the_faint_station_outline(tmp_path):
    # The floor outline is MUTED at 35 % opacity: about 57 levels above the dark background.
    outline = make_image(tmp_path / "outline.png", marks=[((10, 10, 310, 11), (69, 69, 67)),
                                                          ((10, 170, 310, 171), (69, 69, 67))])
    assert blank_share([(0.0, outline)]) == 1.0
    one_dot = make_image(tmp_path / "dot.png", marks=[((5, 5, 6, 6), (250, 249, 245))])
    assert blank_share([(0.0, one_dot)]) == 1.0  # 4 pixels are not a picture


def test_blank_share_counts_an_unreadable_frame_as_blank(tmp_path):
    pytest.importorskip("PIL.Image", reason="Pillow is needed for image tests")
    broken = tmp_path / "broken.png"
    broken.write_bytes(b"not a png")
    picture = make_image(tmp_path / "picture.png", marks=[((100, 60, 220, 120), (217, 119, 87))])
    assert blank_share([(0.0, broken), (1.0, tmp_path / "missing.png"), (2.0, picture)]) == (
        pytest.approx(2 / 3))


@needs_ffmpeg
def test_blank_share_on_real_video_frames(tmp_path):
    pytest.importorskip("PIL.Image", reason="Pillow is needed to read the frames")
    black = make_video(tmp_path / "black.mp4", "color=c=0x0c0c0b:size=320x180:rate=15", 1.0)
    bars = make_video(tmp_path / "bars.mp4", "testsrc=size=320x180:rate=15", 1.0)
    blank = extract_frames(black, sample_times(1.0, 2), tmp_path / "a")
    full = extract_frames(bars, sample_times(1.0, 2), tmp_path / "b")
    assert len(blank) == 2 and len(full) == 2
    assert blank_share(blank) == 1.0 and blank_share(full) == 0.0
    assert blank_share(blank + full) == 0.5


def test_blank_share_without_pillow_uses_the_file_size(tmp_path, monkeypatch):
    import builtins

    real_import = builtins.__import__

    def no_pillow(name, *args, **kwargs):
        if name == "PIL" or name.startswith("PIL."):
            raise ImportError("no Pillow here")
        return real_import(name, *args, **kwargs)

    small = tmp_path / "small.png"
    small.write_bytes(b"x" * 500)
    large = tmp_path / "large.png"
    large.write_bytes(b"x" * 5000)
    monkeypatch.setattr(builtins, "__import__", no_pillow)
    assert blank_share([(0.0, small), (1.0, large)]) == 0.5
    with pytest.raises(RuntimeError, match="needs Pillow"):
        contact_sheet([("a", small)], tmp_path / "sheet.jpg")


# --------------------------------------------------------------------- #
# contact_sheet                                                          #
# --------------------------------------------------------------------- #

def test_contact_sheet_grid_labels_and_jpeg(tmp_path):
    Image = pytest.importorskip("PIL.Image", reason="Pillow is needed for the contact sheet")
    colours = [(200, 40, 40), (40, 200, 40), (40, 40, 200), (200, 200, 40), (40, 200, 200)]
    cells = [(f"act {k + 1}  0:0{k}", make_image(tmp_path / f"f{k}.png", size=(320, 180),
                                                 background=colour))
             for k, colour in enumerate(colours)]
    out = contact_sheet(cells, tmp_path / "publish" / "contact-sheet.jpg", cols=3,
                        cell_width=240)
    assert out == tmp_path / "publish" / "contact-sheet.jpg" and out.is_file()
    with Image.open(out) as sheet:
        assert sheet.format == "JPEG"
        gap = 2
        assert sheet.size == (3 * 240 + 4 * gap, 2 * 135 + 3 * gap)
        image = sheet.convert("RGB")
    # The middle of each cell has the colour of its frame (JPEG: nearly).
    for index, colour in enumerate(colours):
        x = gap + (index % 3) * (240 + gap) + 120
        y = gap + (index // 3) * (135 + gap) + 100
        assert all(abs(a - b) < 20 for a, b in zip(image.getpixel((x, y)), colour)), index
    # The label is on a dark plate at the top left of its cell, with light text on it.
    plate = image.crop((gap, gap, gap + 40, gap + 12))
    assert plate.getpixel((1, 1))[0] < 40
    assert plate.getextrema()[0][1] > 180
    # The cell without a frame (the sixth) stays dark.
    assert max(image.getpixel((gap + 2 * (240 + gap) + 120, gap + 135 + gap + 60))) < 40


def test_contact_sheet_png_single_column_and_missing_frames(tmp_path):
    Image = pytest.importorskip("PIL.Image", reason="Pillow is needed for the contact sheet")
    good = make_image(tmp_path / "good.png", size=(200, 100), background=(200, 40, 40))
    out = contact_sheet([("", tmp_path / "missing.png"), ("two", good)], tmp_path / "sheet.png",
                        cols=1, cell_width=100)
    with Image.open(out) as sheet:
        assert sheet.format == "PNG" and sheet.size == (100 + 4, 2 * 50 + 6)
        assert max(sheet.convert("RGB").getpixel((50, 25))) < 40       # the missing frame
        assert sheet.convert("RGB").getpixel((50, 2 + 50 + 2 + 40))[0] > 180
    # More columns than frames: the sheet is as wide as the frames.
    wide = contact_sheet([("a", good)], tmp_path / "wide.png", cols=4, cell_width=100)
    with Image.open(wide) as sheet:
        assert sheet.size == (100 + 4, 50 + 4)
    with pytest.raises(ValueError, match="at least one frame"):
        contact_sheet([], tmp_path / "none.jpg")
    with pytest.raises(ValueError, match="could not read any frame"):
        contact_sheet([("a", tmp_path / "missing.png")], tmp_path / "none.jpg")


# --------------------------------------------------------------------- #
# fable.tools.render without Manim                                       #
# --------------------------------------------------------------------- #

def test_render_constants_of_the_spec():
    assert (render.DRAFT_WIDTH, render.DRAFT_HEIGHT, render.DRAFT_FPS) == (854, 480, 15.0)
    assert render.SETUP_FRAMES == 4 and render.QUALITY_FPS["l"] == 15.0
    assert render.QUALITY_FPS["h"] == 60.0


def test_scene_names_and_paths_are_checked(tmp_path):
    assert render.validate_scene_name("FableFilm_2") == "FableFilm_2"
    for bad in ("", "2Fast", "a-b", "a b", "x;rm"):
        with pytest.raises(render.RenderError):
            render.validate_scene_name(bad)
    assert render.resolve_inside(tmp_path, "a/b.py") == (tmp_path / "a" / "b.py").resolve()
    assert render.resolve_inside(tmp_path, tmp_path / "x") == (tmp_path / "x").resolve()
    for escape in ("../x.py", tmp_path.parent / "x.py", "a/../../x"):
        with pytest.raises(render.RenderError, match="escapes"):
            render.resolve_inside(tmp_path, escape)


def test_find_final_video_skips_partial_files(tmp_path):
    assert render.find_final_video(tmp_path) is None
    partial = tmp_path / "videos" / "draft" / "480p15" / "partial_movie_files" / "Draft"
    partial.mkdir(parents=True)
    (partial / "uncached_00001.mp4").write_bytes(b"x")
    assert render.find_final_video(tmp_path) is None
    final = tmp_path / "videos" / "draft" / "480p15" / "Draft.mp4"
    final.write_bytes(b"x")
    assert render.find_final_video(tmp_path) == final


def test_missing_render_dependencies_needs_a_named_tool():
    missing = render.missing_render_dependencies
    assert missing("FileNotFoundError: [Errno 2] No such file or directory: 'latex'") == ("latex",)
    assert missing("FileNotFoundError: [WinError 2] The system cannot find the file "
                   "specified: 'C:\\\\tools\\\\dvisvgm.EXE'") == ("dvisvgm",)
    assert missing("/usr/bin/python: No module named manim\n") == ("manim",)
    assert missing("LaTeX compilation error: Undefined control sequence") == ()
    assert missing("NameError: name 'Cub' is not defined") == ()
    # A scene that opens an asset named "latex" did not lose a render tool.
    asset = ("Traceback (most recent call last):\n  File \"scene.py\", line 3\n"
             "FileNotFoundError: [Errno 2] No such file or directory: 'latex'")
    assert missing(asset) == ()
    launch = asset.replace("scene.py", "/usr/lib/python3/subprocess.py")
    assert missing(launch) == ("latex",)
    error = render.RenderEnvironmentError(("latex",))
    assert "MathTex and Tex cannot render" in str(error) and "TeX distribution" in str(error)
    assert error.to_dict()["missing_dependencies"] == ["latex"]
    assert "FFmpeg" in str(render.RenderEnvironmentError(("ffprobe",)))


class FakeCompleted:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode, self.stdout, self.stderr = returncode, stdout, stderr


def fake_manim(monkeypatch, *, returncode=0, stderr="", make_video=True):
    """Replace the Manim process: record the call and write a video file."""
    calls = []

    def run(command, **kwargs):
        calls.append({"command": command, **kwargs})
        if make_video and returncode == 0:
            media = command[command.index("--media_dir") + 1]
            target = frames.Path(media) / "videos" / "x" / "480p15" / "Scene.mp4"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"video")
        return FakeCompleted(returncode, "", stderr)

    monkeypatch.setattr(render.subprocess, "run", run)
    monkeypatch.setattr(render, "resolve_manim", lambda: ["manim-test"])
    return calls


def test_render_draft_command_and_environment(tmp_path, monkeypatch):
    calls = fake_manim(monkeypatch)
    monkeypatch.setenv("FABLE_ACT", "7")                 # a stray value must not leak in
    monkeypatch.setenv("FABLE_LAYOUT", "stray.json")
    (tmp_path / "draft.py").write_text("", encoding="utf-8")
    stale = tmp_path / "draft_media" / "old.mp4"
    stale.parent.mkdir()
    stale.write_bytes(b"old")
    layout = tmp_path / "layout.json"
    layout.write_text("[]", encoding="utf-8")

    run = render.render_draft(tmp_path, timeout=55.0, layout_path=layout)
    call = calls[0]
    media = str((tmp_path / "draft_media").resolve())
    assert call["command"] == ["manim-test", "-r", "854,480", "--frame_rate", "15",
                               "--media_dir", media, "--progress_bar", "none",
                               "--disable_caching", "draft.py", "Draft"]
    assert call["cwd"] == str(tmp_path.resolve()) and call["timeout"] == 55.0
    assert call["encoding"] == "utf-8" and "shell" not in call
    assert call["env"]["FABLE_LAYOUT"] == str(layout.resolve())
    assert "FABLE_ACT" not in call["env"] and call["env"]["PYTHONIOENCODING"] == "utf-8"
    assert not stale.exists() and not layout.exists()    # old media and old record are gone
    assert run.exit_code == 0 and run.video is not None and run.video.name == "Scene.mp4"
    assert not run.timed_out

    render.render_draft(tmp_path, timeout=5.0)
    assert "FABLE_LAYOUT" not in calls[1]["env"]
    render.run_manim(tmp_path, scene_file="draft.py", scene_name="Draft", media_subdir="m",
                     timeout=5.0, quality="h", fps=30.0, act=3, env_extra={"EXTRA": "1"})
    assert calls[2]["env"]["FABLE_ACT"] == "3" and calls[2]["env"]["EXTRA"] == "1"
    assert calls[2]["command"][1:4] == ["-qh", "--frame_rate", "30"]


def test_run_manim_failures(tmp_path, monkeypatch):
    (tmp_path / "draft.py").write_text("", encoding="utf-8")
    fake_manim(monkeypatch, returncode=1, stderr="NameError: name 'Cub' is not defined")
    run = render.render_draft(tmp_path, timeout=5.0)
    assert run.exit_code == 1 and run.video is None and "NameError" in run.tail()

    fake_manim(monkeypatch, make_video=False)
    run = render.render_draft(tmp_path, timeout=5.0)
    assert run.exit_code == 1 and "wrote no video" in run.output

    fake_manim(monkeypatch, returncode=1,
               stderr="FileNotFoundError: [Errno 2] No such file or directory: 'latex'")
    with pytest.raises(render.RenderEnvironmentError) as caught:
        render.render_draft(tmp_path, timeout=5.0)
    assert caught.value.dependencies == ("latex",)

    def timeout(command, **kwargs):
        raise subprocess.TimeoutExpired(command, kwargs["timeout"], stderr=b"half a log")

    monkeypatch.setattr(render.subprocess, "run", timeout)
    run = render.render_draft(tmp_path, timeout=5.0)
    assert run.timed_out and run.exit_code == 124 and "half a log" in run.output

    def missing(command, **kwargs):
        raise FileNotFoundError(2, "No such file", command[0])

    monkeypatch.setattr(render.subprocess, "run", missing)
    with pytest.raises(render.RenderEnvironmentError) as caught:
        render.render_draft(tmp_path, timeout=5.0)
    assert caught.value.dependencies == ("manim",)
    with pytest.raises(render.RenderError, match="escapes"):
        render.run_manim(tmp_path, scene_file="../x.py", scene_name="Draft",
                         media_subdir="m", timeout=5.0)


def test_render_segments_reuses_a_segment_with_the_same_key(tmp_path, monkeypatch):
    calls = fake_manim(monkeypatch)
    (tmp_path / "fable_scene.py").write_text("", encoding="utf-8")
    logs = []

    def go(keys, quality="l"):
        return render.render_segments(
            tmp_path, scene_file="fable_scene.py", scene_name="Film", acts=[1, 2],
            quality=quality, timeout=5.0, workers=2, keys=keys, log=logs.append)

    first = go({1: "k1", 2: "k2"})
    assert [(s.act, s.exit_code, s.reused) for s in first] == [(1, 0, False), (2, 0, False)]
    assert sorted(call["env"]["FABLE_ACT"] for call in calls) == ["1", "2"]
    assert all(call["command"][1] == "-ql" for call in calls)
    assert (tmp_path / "media" / "act_02" / "segment.json").is_file()
    assert (tmp_path / "media" / "act_02" / "render.log").is_file()
    assert len(logs) == 2

    second = go({1: "k1", 2: "changed"})
    assert [(s.act, s.reused) for s in second] == [(1, True), (2, False)]
    assert len(calls) == 3 and calls[-1]["env"]["FABLE_ACT"] == "2"
    assert second[0].video == first[0].video
    # Another quality is another segment; no key means no reuse.
    assert not any(s.reused for s in go({1: "k1", 2: "changed"}, quality="h"))
    assert not any(s.reused for s in go({}))


def test_join_command_trims_the_setup_frames():
    command = render.join_command([frames.Path("a.mp4"), frames.Path("b.mp4")],
                                  frames.Path("film.mp4"), fps=30.0)
    assert command[:8] == ["ffmpeg", "-v", "error", "-y", "-i", "a.mp4", "-i", "b.mp4"]
    graph = command[command.index("-filter_complex") + 1]
    assert graph == ("[0:v]trim=start_frame=4,setpts=PTS-STARTPTS[v0];"
                     "[1:v]trim=start_frame=4,setpts=PTS-STARTPTS[v1];"
                     "[v0][v1]concat=n=2:v=1:a=0[v]")
    assert command[command.index("-r") + 1] == "30" and command[-1] == "film.mp4"
    assert "yuv420p" in command and "+faststart" in command


@needs_ffmpeg
def test_probe_and_a_frame_exact_join(tmp_path):
    first = make_video(tmp_path / "one.mp4", "testsrc=size=160x90:rate=15", seconds=2.0)
    second = make_video(tmp_path / "two.mp4", "testsrc2=size=160x90:rate=15", seconds=3.0)
    info = render.probe(first)
    assert (info.width, info.height, info.fps, info.frames) == (160, 90, 15.0, 30)
    assert info.duration_s == pytest.approx(2.0, abs=0.01)

    film = tmp_path / "media" / "Film.mp4"
    code, output = render.join_segments([first, second], film, fps=15.0)
    assert code == 0, output
    joined = render.probe(film)
    assert joined.frames == 30 + 45 - 2 * render.SETUP_FRAMES
    assert (joined.width, joined.height, joined.fps) == (160, 90, 15.0)
    assert joined.duration_s == pytest.approx((30 + 45 - 8) / 15.0, abs=0.01)

    code, output = render.join_segments([first, tmp_path / "missing.mp4"],
                                        tmp_path / "bad.mp4", fps=15.0)
    assert code != 0 and output


def test_join_reports_a_missing_ffmpeg(tmp_path, monkeypatch):
    def missing(command, **kwargs):
        raise FileNotFoundError(2, "No such file", command[0])

    monkeypatch.setattr(render.subprocess, "run", missing)
    with pytest.raises(render.RenderEnvironmentError) as caught:
        render.join_segments([tmp_path / "a.mp4"], tmp_path / "out.mp4", fps=15.0)
    assert caught.value.dependencies == ("ffmpeg",)
    with pytest.raises(render.RenderEnvironmentError) as caught:
        render.probe(tmp_path / "a.mp4")
    assert caught.value.dependencies == ("ffprobe",)
