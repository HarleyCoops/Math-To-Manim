"""The publisher, on a small real film that ffmpeg makes from its ``testsrc`` source.

The frame tools (``fable.tools.frames``) belong to another builder. Each film
test runs twice: with a small fake of that module, and with the real module
when it can be imported.
"""

from __future__ import annotations

import importlib
import json
import shutil
import subprocess
import sys
import types
from pathlib import Path
from typing import Any

import pytest

from fable import publisher
from fable.contracts import ClaimsLedger, MathDossier, Story, save_artifact
from fable.publisher import ActWindow

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")
needs_ffmpeg = pytest.mark.skipif(not (FFMPEG and FFPROBE),
                                  reason="ffmpeg and ffprobe are not on PATH")

STORY = Story.model_validate({
    "title": "A tower of twos",
    "scene_name": "TowerOfTwos",
    "logline": "Why the bound grows faster than any polynomial.",
    "acts": [
        {"n": n, "title": title, "seconds": 4.0, "purpose": "p", "set_piece": "s",
         "beats": [{"seconds": 0.8, "show": "x", "caption": "c"}]}
        for n, title in ((1, "The question"), (2, "The tower | the bound"), (3, "The status"))
    ],
})

LEDGER = ClaimsLedger.model_validate({
    "subject": "A bound for f",
    "one_line": "The film explains the bound $f(n) \\le \\operatorname{tow}(n)$.",
    "status_line": "The result is announced. No proof is public.",
    "attribution": {"authors": ["Levent Alpoge", "Paul Erdős"], "title": "On towers",
                    "date": "2026-11-30", "url": "https://example.org/towers",
                    "license": "CC BY 4.0"},
    "names": ["Levent Alpöge", "Paul Erdős"],
    "claims": [
        {"id": "bound", "text": "f(n) is at most $\\operatorname{tow}(n)$ | for n > 3",
         "status": "announced", "source": "source/paper.pdf, Theorem 1"},
        {"id": "tower_def", "text": "tow(n) is a tower of n twos", "status": "verified",
         "source": "Knuth 1976"},
        {"id": "example", "text": "tow(4) = 65536", "status": "ours", "source": "film_numbers.py"},
    ],
})


def manifest(**changes: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "run_id": "20261208-120000-a-tower-of-twos", "status": "running",
        "model": "claude-fable-5-2", "runtime": "claude-agent-sdk",
        "created": "2026-12-08T12:00:00+00:00",
        "phases": {
            "claims": {"status": "done", "seconds": 40.0, "detail": "",
                       "agent": {"agent": "source-reader", "ok": True, "attempts": 1,
                                 "turns": 12}},
            "acts": {"status": "done", "seconds": 900.0, "agent": None, "detail": "3 acts"},
        },
        "acts": [
            {"n": 1, "title": "The question", "seconds": 4.0, "ok": True, "fallback": False,
             "attempts": 1, "review": "pass", "defects": []},
            {"n": 2, "title": "The tower | the bound", "seconds": 4.0, "ok": True,
             "fallback": True, "attempts": 3, "review": "block",
             "defects": ["fallback act: the art director blocked the act"]},
            {"n": 3, "title": "The status", "seconds": 4.0, "ok": True, "fallback": False,
             "attempts": 2, "review": "fix", "defects": ["art: the caption is small"]},
        ],
        "film": {"path": "TowerOfTwos.mp4", "seconds": 12.0, "width": 640, "height": 360,
                 "fps": 15},
        "known_defects": ["act 3: art: the caption is small"],
        "cost_usd": 0.0,
    }
    data.update(changes)
    return data


def fake_frames_module() -> types.ModuleType:
    """A stand-in for ``fable.tools.frames`` that writes images with Pillow."""
    module = types.ModuleType("fable.tools.frames")
    module.calls = {"times": [], "labels": []}

    def extract_frames(video: Path, times: list[float], out_dir: Path, *,
                       prefix: str = "t") -> list[tuple[float, Path]]:
        from PIL import Image

        out_dir.mkdir(parents=True, exist_ok=True)
        module.calls["times"] = list(times)
        shots = []
        for index, t in enumerate(times):
            path = out_dir / f"{prefix}_{index:03d}.png"
            Image.new("RGB", (64, 36), (40 * index % 255, 80, 120)).save(path)
            shots.append((t, path))
        return shots

    def contact_sheet(frames: list[tuple[str, Path]], out: Path, *, cols: int = 4,
                      cell_width: int = 480) -> Path:
        from PIL import Image

        module.calls["labels"] = [label for label, _path in frames]
        module.calls["cols"] = cols
        rows = (len(frames) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 64, rows * 36))
        for index, (_label, path) in enumerate(frames):
            sheet.paste(Image.open(path), ((index % cols) * 64, (index // cols) * 36))
        sheet.save(out, quality=88)
        return out

    module.extract_frames = extract_frames
    module.contact_sheet = contact_sheet
    return module


@pytest.fixture(params=["fake", "real"])
def frames(request, monkeypatch: pytest.MonkeyPatch) -> types.ModuleType:
    pytest.importorskip("PIL", reason="Pillow is not installed")
    if request.param == "real":
        try:
            return importlib.import_module("fable.tools.frames")
        except Exception as exc:  # noqa: BLE001 - another builder writes it at the same time
            pytest.skip(f"fable.tools.frames cannot be imported yet ({type(exc).__name__})")
    module = fake_frames_module()
    monkeypatch.setitem(sys.modules, "fable.tools.frames", module)
    return module


@pytest.fixture(scope="session")
def film(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """12 seconds of ffmpeg's test card: 640x360, 15 fps, three acts of 4 seconds."""
    if not (FFMPEG and FFPROBE):
        pytest.skip("ffmpeg and ffprobe are not on PATH")
    path = tmp_path_factory.mktemp("film") / "TowerOfTwos.mp4"
    done = subprocess.run(
        [FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i",
         "testsrc=duration=12:size=640x360:rate=15", "-pix_fmt", "yuv420p", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if done.returncode != 0 or not path.is_file():
        pytest.skip(f"ffmpeg cannot make the test film: {done.stderr[-200:]}")
    return path


def probe(path: Path, entries: str) -> list[str]:
    done = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", entries,
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, encoding="utf-8", timeout=120, check=True)
    return done.stdout.split()


def run_folder(tmp_path: Path) -> Path:
    run_dir = tmp_path / "20261208-120000-a-tower-of-twos"
    run_dir.mkdir()
    (run_dir / "numbers.json").write_text(json.dumps(
        {"tow4": "65536", "big": "7" * 300, "rate": "0.25"}), encoding="utf-8")
    save_artifact(run_dir / "02_math.json", MathDossier.model_validate({
        "formulas": [{"id": "bound", "latex": "f(n) \\le \\operatorname{tow}(n)",
                      "plain": "f is at most the tower"}],
        "numbers": [
            {"id": "tow4", "value": "65536", "meaning": "a tower of four twos",
             "display": "\\operatorname{tow}(4) = |65536|"},
            {"id": "big", "value": "7" * 300, "meaning": "a long number"},
            {"id": "rate", "value": "0.25", "meaning": "the share | of the cases"},
        ]}))
    return run_dir


# --------------------------------------------------------------------- #
# the whole publish step                                                 #
# --------------------------------------------------------------------- #

@needs_ffmpeg
def test_publish_makes_the_four_files(tmp_path: Path, film: Path, frames):
    run_dir = run_folder(tmp_path)
    result = publisher.publish(run_dir, film=film, story=STORY, ledger=LEDGER,
                               manifest=manifest(), gif_seconds=3.0)
    assert result.problems == []
    assert result.folder == run_dir / "publish"
    assert {key: path.name for key, path in result.files.items()} == {
        "film_720p": "film-720p.mp4", "gif": "film.gif",
        "contact_sheet": "contact-sheet.jpg", "readme": "README.md"}
    assert all(path.is_file() and path.parent == result.folder
               for path in result.files.values())
    assert sorted(p.name for p in result.folder.iterdir()) == sorted(
        path.name for path in result.files.values())

    width, height = probe(result.files["film_720p"], "stream=width,height")
    assert (int(width), int(height)) == (1280, 720)
    duration = publisher.film_duration(result.files["film_720p"])
    assert duration == pytest.approx(12.0, abs=0.3)
    head = result.files["film_720p"].read_bytes()[:4096]
    assert b"moov" in head  # fast start: the index is at the front of the file

    from PIL import Image

    with Image.open(result.files["gif"]) as gif:
        assert gif.format == "GIF" and gif.size[0] == 640
        assert 30 <= gif.n_frames <= 39  # 3 seconds at 12 frames per second
    with Image.open(result.files["contact_sheet"]) as sheet:
        assert sheet.format == "JPEG" and sheet.size[0] > 0

    if hasattr(frames, "calls"):
        assert frames.calls["times"] == pytest.approx([1.4, 3.0, 5.4, 7.0, 9.4, 11.0])
        assert frames.calls["labels"] == ["act 1  0:01", "act 1  0:03", "act 2  0:05",
                                          "act 2  0:07", "act 3  0:09", "act 3  0:11"]
        assert frames.calls["cols"] == 4


@needs_ffmpeg
def test_the_readme_tells_what_the_film_claims(tmp_path: Path, film: Path, frames):
    run_dir = run_folder(tmp_path)
    result = publisher.publish(run_dir, film=film, story=STORY, ledger=LEDGER,
                               manifest=manifest(), gif_seconds=2.0)
    text = result.files["readme"].read_text(encoding="utf-8")
    lines = text.splitlines()
    assert lines[0] == "# A tower of twos"
    assert "Why the bound grows faster than any polynomial." in lines
    assert "**The result is announced. No proof is public.**" in lines
    assert "![A tower of twos](film.gif)" in lines
    assert "[film-720p.mp4](film-720p.mp4)" in text and "Length: 0:12." in text
    assert "[contact-sheet.jpg](contact-sheet.jpg)" in text
    # GitHub-safe math: no \operatorname anywhere.
    assert "\\operatorname" not in text
    assert "$f(n) \\le \\mathrm{tow}(n)$" in text
    # The claims table: text, status, source; a pipe in a cell is escaped.
    assert ("| f(n) is at most $\\mathrm{tow}(n)$ \\| for n > 3 | announced "
            "| source/paper.pdf, Theorem 1 |") in lines
    assert "| tow(n) is a tower of n twos | verified | Knuth 1976 |" in lines
    assert "| tow(4) = 65536 | ours | film_numbers.py |" in lines
    for word in ("`verified`", "`announced`", "`ours`"):
        assert word in text
    # Names are spelled as in ledger.names.
    assert "- Authors: Levent Alpöge, Paul Erdős" in lines
    assert "Levent Alpoge" not in text
    assert "- Link: <https://example.org/towers>" in lines
    assert "- Licence: CC BY 4.0" in lines
    # Acts.
    assert "| 1 | The question | 4 | pass | no |" in lines
    assert "| 2 | The tower \\| the bound | 4 | block | yes |" in lines
    assert "| 3 | The status | 4 | fix | no |" in lines
    # Numbers come from numbers.json; the meaning and the display from the dossier.
    assert ("| `tow4` | 65536 | a tower of four twos "
            "| $\\mathrm{tow}(4) = \\vert 65536\\vert$ |") in lines
    assert "The pipeline ran `film_numbers.py` and stored these values." in text
    assert "(300 characters)" in text and "7" * 100 not in text
    assert "| `rate` | 0.25 | the share \\| of the cases |" in text
    # Known defects: the manifest's, then the acts', without repeats.
    assert text.count("act 3: art: the caption is small") == 1
    assert "- act 2: fallback act: the art director blocked the act" in lines
    # How it was made.
    assert "- Model: `claude-fable-5-2`" in lines
    assert "- Run id: `20261208-120000-a-tower-of-twos`" in lines
    assert "| claims | source-reader | yes | 1 | 12 |" in lines
    assert "source reader, math director, story editor, art director" in text


def test_publish_without_a_film_still_writes_the_readme(tmp_path: Path):
    run_dir = run_folder(tmp_path)
    stale = run_dir / "publish" / "film.gif"
    stale.parent.mkdir()
    stale.write_bytes(b"GIF89a")
    result = publisher.publish(run_dir, film=run_dir / "Missing.mp4", story=STORY,
                               ledger=LEDGER, manifest=manifest(film=None))
    assert list(result.files) == ["readme"]
    assert len(result.problems) == 1 and "Missing.mp4 does not exist" in result.problems[0]
    assert not stale.exists()
    text = result.files["readme"].read_text(encoding="utf-8")
    assert "film.gif" not in text and "film-720p.mp4" not in text
    assert "- publisher: film:" in text


@needs_ffmpeg
def test_a_step_that_fails_does_not_stop_the_others(tmp_path: Path, film: Path, monkeypatch):
    pytest.importorskip("PIL", reason="Pillow is not installed")
    module = fake_frames_module()

    def no_frames(video: Path, times: list[float], out_dir: Path, *, prefix: str = "t"):
        raise RuntimeError("ffmpeg gave no frame")

    module.extract_frames = no_frames
    monkeypatch.setitem(sys.modules, "fable.tools.frames", module)
    run_dir = run_folder(tmp_path)
    result = publisher.publish(run_dir, film=film, story=STORY, ledger=LEDGER,
                               manifest=manifest(), gif_seconds=1.5)
    assert set(result.files) == {"film_720p", "gif", "readme"}
    assert result.problems == ["contact-sheet.jpg: ffmpeg gave no frame"]
    assert not (result.folder / "contact-sheet.jpg").exists()
    text = result.files["readme"].read_text(encoding="utf-8")
    assert "- publisher: contact-sheet.jpg: ffmpeg gave no frame" in text
    assert "[contact-sheet.jpg]" not in text


def test_without_ffmpeg_the_media_steps_are_problems(tmp_path: Path, monkeypatch):
    pytest.importorskip("PIL", reason="Pillow is not installed")
    monkeypatch.setitem(sys.modules, "fable.tools.frames", fake_frames_module())
    monkeypatch.setattr(publisher.shutil, "which", lambda name: None)
    run_dir = run_folder(tmp_path)
    film = run_dir / "TowerOfTwos.mp4"
    film.write_bytes(b"not a real film")
    result = publisher.publish(run_dir, film=film, story=STORY, ledger=LEDGER,
                               manifest=manifest())
    assert set(result.files) == {"contact_sheet", "readme"}
    assert result.problems == ["film-720p.mp4: ffmpeg is not on PATH",
                               "film.gif: ffmpeg is not on PATH"]


# --------------------------------------------------------------------- #
# the small functions                                                    #
# --------------------------------------------------------------------- #

def test_github_math_replaces_operatorname():
    assert publisher.github_math(r"\operatorname{rad}(n)") == r"\mathrm{rad}(n)"
    assert publisher.github_math(r"\operatorname*{argmax}_x f") == r"\mathrm{argmax}_x f"
    assert publisher.github_math(r"\mathrm{d}x + \operatorname {li}") == (
        r"\mathrm{d}x + \mathrm {li}")
    assert publisher.github_math(r"\operatornamewithlimits{lim}") == (
        r"\operatornamewithlimits{lim}")
    assert publisher.github_math("") == ""


def test_act_windows_come_from_the_manifest_in_order():
    windows = publisher.act_windows(manifest(), STORY, 12.0)
    assert windows == [ActWindow(1, "The question", 0.0, 4.0),
                       ActWindow(2, "The tower | the bound", 4.0, 8.0),
                       ActWindow(3, "The status", 8.0, 12.0)]


def test_act_windows_fit_the_real_length_of_the_film():
    acts = [{"n": 1, "title": "a", "seconds": 10.0}, {"n": 2, "title": "b", "seconds": 30.0}]
    windows = publisher.act_windows({"acts": acts}, STORY, 44.0)
    assert [(w.start, w.end) for w in windows] == [(0.0, 11.0), (11.0, 44.0)]
    planned = publisher.act_windows({"acts": acts}, STORY, None)
    assert [(w.start, w.end) for w in planned] == [(0.0, 10.0), (10.0, 40.0)]


def test_act_windows_use_the_story_when_the_manifest_has_no_acts():
    windows = publisher.act_windows({"acts": []}, STORY, None)
    assert [(w.n, w.start, w.end) for w in windows] == [(1, 0.0, 4.0), (2, 4.0, 8.0),
                                                        (3, 8.0, 12.0)]


def test_gif_slices_are_equal_and_in_the_middle_of_each_act():
    windows = [ActWindow(1, "a", 0.0, 30.0), ActWindow(2, "b", 30.0, 60.0),
               ActWindow(3, "c", 60.0, 64.0)]
    slices = publisher.gif_slices(windows, 30.0)
    assert slices == [(10.0, 20.0), (40.0, 50.0), (60.0, 64.0)]  # a short act gives less
    assert sum(end - start for start, end in slices) <= 30.0
    assert publisher.gif_slices([], 30.0) == []
    assert publisher.gif_slices(windows, 0.0) == []


def test_sheet_times_are_two_labelled_frames_for_each_act():
    windows = [ActWindow(1, "a", 0.0, 40.0), ActWindow(2, "b", 40.0, 100.0)]
    assert publisher.sheet_times(windows) == [
        ("act 1  0:14", 14.0), ("act 1  0:30", 30.0),
        ("act 2  1:01", 61.0), ("act 2  1:25", 85.0)]


def test_the_commands_are_argument_lists_with_the_spec_values(tmp_path: Path):
    film, out = tmp_path / "in.mp4", tmp_path / "out.mp4"
    command = publisher.film_720_command("ffmpeg", film, out)
    assert command[0] == "ffmpeg" and command[-1] == str(out)
    assert command[command.index("-vf") + 1] == "scale=-2:720"
    assert command[command.index("-crf") + 1] == "23"
    assert command[command.index("-movflags") + 1] == "+faststart"

    one = publisher.gif_command("ffmpeg", film, tmp_path / "a.gif", [(1.0, 3.0)])
    graph = one[one.index("-filter_complex") + 1]
    assert "concat" not in graph and "trim=start=1.000:end=3.000" in graph
    two = publisher.gif_command("ffmpeg", film, tmp_path / "a.gif", [(1.0, 3.0), (9.0, 11.0)])
    graph = two[two.index("-filter_complex") + 1]
    assert "split=2[i0][i1]" in graph and "concat=n=2:v=1:a=0" in graph
    assert "fps=12,scale=640:-1" in graph
    assert "palettegen" in graph and "paletteuse" in graph


def test_the_readme_of_a_run_without_numbers_or_acts(tmp_path: Path):
    text = publisher.readme_text(tmp_path, story=STORY, ledger=LEDGER, manifest={},
                                 files={}, problems=[])
    assert "## Numbers" not in text
    assert "| 1 | The question | 4 | -- | no |" in text
    assert "None is recorded." in text
    assert "- Model: `unknown`" in text
    assert f"- Run id: `{tmp_path.name}`" in text


def test_the_readme_of_an_offline_run_names_no_model(tmp_path: Path):
    text = publisher.readme_text(tmp_path, story=STORY, ledger=LEDGER,
                                 manifest=manifest(runtime="offline"), files={}, problems=[])
    assert "No model was called." in text
    assert "- Model: none (the setting was `claude-fable-5-2`)" in text
    assert "Agents wrote the plan" not in text


def test_a_held_act_is_marked_in_the_act_table(tmp_path: Path):
    acts = [{"n": 1, "title": "The question", "seconds": 4.0, "ok": True, "fallback": True,
             "held": True, "review": "pass", "defects": []}]
    text = publisher.readme_text(tmp_path, story=STORY, ledger=LEDGER,
                                 manifest={"acts": acts}, files={}, problems=[])
    assert "| 1 | The question | 4 | pass | yes (held back) |" in text
    assert "held back shows one plain card" in text
