"""The publisher: the last phase of a run.

It makes a small folder that a person can copy into a repository:

    publish/film-720p.mp4      the film at 720 lines (H.264, fast start)
    publish/film.gif           a short GIF: one slice from the middle of each act
    publish/contact-sheet.jpg  two frames from each act
    publish/README.md          what the film claims, the status of each claim, the
                               acts, the numbers, the known defects, how it was made

Each step is independent. A step that fails adds one line to
``Published.problems`` and the other steps still run. Nothing is uploaded and
nothing is pushed: the folder stays on this machine.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from fable.contracts import ClaimsLedger, MathDossier, Story, load_artifact

PUBLISH_DIR = "publish"
FILM_NAME = "film-720p.mp4"
GIF_NAME = "film.gif"
SHEET_NAME = "contact-sheet.jpg"
README_NAME = "README.md"

GIF_WIDTH = 640
GIF_FPS = 12
#: Where the two contact-sheet frames of an act are, as shares of the act. The
#: first seconds of an act are the flight to its station and the last are the
#: clear-out, so the frames are taken between them.
FRAME_SHARES = (0.35, 0.75)
ENCODE_TIMEOUT = 3600.0
GIF_TIMEOUT = 1800.0

STATUS_WORDS = (
    ("verified", "the source in hand proves the claim, or it is established mathematics "
                 "with a citation"),
    ("announced", "someone says so; no proof is public"),
    ("ours", "an illustration, an analogy or a computation of this film"),
)
AGENT_ROLES = ("source reader", "math director", "story editor", "art director",
               "one act writer for each act", "math referee", "honesty referee")
#: Runtime names that call no model (``--offline`` and tests).
OFFLINE_RUNTIMES = frozenset({"offline", "scripted"})


@dataclass
class Published:
    """The result. ``files`` has the keys ``film_720p``, ``gif``, ``contact_sheet``, ``readme``."""

    folder: Path
    files: dict[str, Path] = field(default_factory=dict)
    problems: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ActWindow:
    """Where one act is in the film, in seconds."""

    n: int
    title: str
    start: float
    end: float

    @property
    def seconds(self) -> float:
        return self.end - self.start


# --------------------------------------------------------------------- #
# text helpers                                                           #
# --------------------------------------------------------------------- #

_OPERATORNAME = re.compile(r"\\operatorname\*?(?![A-Za-z])")


def github_math(latex: str) -> str:
    """Make LaTeX safe for GitHub's renderer: ``\\operatorname`` becomes ``\\mathrm``."""
    return _OPERATORNAME.sub(lambda _m: r"\mathrm", latex or "")


def _math_cell(latex: str) -> str:
    """Inline math for a table cell. A ``|`` would end the cell, so it becomes ``\\vert``."""
    safe = github_math(latex).replace(r"\|", r"\Vert ").replace("|", r"\vert ")
    return f"${' '.join(safe.split())}$" if safe.strip() else ""


def _cell(text: Any) -> str:
    """Plain text for a table cell."""
    return " ".join(str(text if text is not None else "").split()).replace("|", r"\|")


def _clock(seconds: float) -> str:
    whole = max(0, int(seconds))
    return f"{whole // 60}:{whole % 60:02d}"


def _fold(name: str) -> str:
    """The ASCII fold of a name: ``Alpöge`` gives ``alpoge``."""
    plain = unicodedata.normalize("NFKD", name)
    return "".join(ch for ch in plain if not unicodedata.combining(ch)).casefold().strip()


def _true_spelling(name: str, names: list[str]) -> str:
    """``name`` as the ledger spells it, when the ledger has the same name."""
    folded = _fold(name)
    for known in names:
        if _fold(known) == folded:
            return known
    return name


def _short_value(value: str, limit: int = 80) -> str:
    value = str(value)
    if len(value) <= limit:
        return value
    return f"{value[:40]}...{value[-20:]} ({len(value)} characters)"


def _number(value: Any) -> str:
    try:
        return f"{float(value):g}"
    except (TypeError, ValueError):
        return "--"


# --------------------------------------------------------------------- #
# where the acts are                                                     #
# --------------------------------------------------------------------- #

def act_windows(manifest: dict[str, Any], story: Story,
                duration: float | None = None) -> list[ActWindow]:
    """The start and the end of each act in the film.

    The acts and their lengths come from ``manifest["acts"]`` (``seconds`` of
    each act, in order). The story is used when the manifest has no acts.
    When ``duration`` (the real length of the film) differs from the planned
    total, all windows are scaled so that they fit the real film.
    """
    rows: list[tuple[int, str, float]] = []
    for index, act in enumerate(manifest.get("acts") or [], start=1):
        try:
            seconds = float(act.get("seconds") or 0.0)
        except (TypeError, ValueError, AttributeError):
            continue
        if seconds > 0:
            rows.append((int(act.get("n") or index), str(act.get("title") or ""), seconds))
    if not rows:
        rows = [(act.n, act.title, float(act.seconds)) for act in story.acts]
    total = sum(seconds for _n, _title, seconds in rows)
    if total <= 0:
        return [ActWindow(1, story.title, 0.0, float(duration))] if duration else []
    scale = 1.0
    if duration and duration > 0 and abs(duration - total) > 0.25:
        scale = duration / total
    windows: list[ActWindow] = []
    clock = 0.0
    for n, title, seconds in rows:
        windows.append(ActWindow(n, title, clock * scale, (clock + seconds) * scale))
        clock += seconds
    return windows


def gif_slices(windows: list[ActWindow], gif_seconds: float) -> list[tuple[float, float]]:
    """One ``(start, end)`` slice from the middle of each act; equal lengths.

    The slices add up to at most ``gif_seconds``. A short act gives a short slice.
    """
    if not windows or gif_seconds <= 0:
        return []
    each = gif_seconds / len(windows)
    slices = []
    for window in windows:
        length = min(each, window.seconds)
        if length < 1.0 / GIF_FPS:
            continue
        middle = (window.start + window.end) / 2.0
        slices.append((round(middle - length / 2.0, 3), round(middle + length / 2.0, 3)))
    return slices


def sheet_times(windows: list[ActWindow]) -> list[tuple[str, float]]:
    """Two labelled frame times for each act: ``("act 3  1:12", 72.4)``."""
    times = []
    for window in windows:
        for share in FRAME_SHARES:
            t = round(window.start + share * window.seconds, 3)
            times.append((f"act {window.n}  {_clock(t)}", t))
    return times


# --------------------------------------------------------------------- #
# ffmpeg steps                                                           #
# --------------------------------------------------------------------- #

def _run(args: list[str], timeout: float) -> str:
    """Run one command (an argument list, no shell). Raises with the error tail."""
    try:
        done = subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{Path(args[0]).name} did not finish in {timeout:.0f} s") from None
    if done.returncode != 0:
        tail = " | ".join((done.stderr or done.stdout or "").strip().splitlines()[-3:])
        raise RuntimeError(f"{Path(args[0]).name} failed ({done.returncode}): {tail[:400]}")
    return done.stdout


def _need(binary: str) -> str:
    found = shutil.which(binary)
    if not found:
        raise RuntimeError(f"{binary} is not on PATH")
    return found


def film_duration(film: Path) -> float | None:
    """The length of ``film`` in seconds from ffprobe, or ``None``."""
    try:
        text = _run([_need("ffprobe"), "-v", "error", "-show_entries", "format=duration",
                     "-of", "default=noprint_wrappers=1:nokey=1", str(film)], 120.0)
        return float(text.strip().splitlines()[0])
    except (RuntimeError, ValueError, IndexError, OSError):
        return None


def film_720_command(ffmpeg: str, film: Path, out: Path) -> list[str]:
    return [ffmpeg, "-v", "error", "-y", "-i", str(film),
            "-vf", "scale=-2:720", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]


def gif_command(ffmpeg: str, film: Path, out: Path,
                slices: list[tuple[float, float]]) -> list[str]:
    """One ffmpeg call: cut the slices, join them, make a palette and use it."""
    count = len(slices)
    parts: list[str] = []
    if count == 1:
        sources = ["[0:v]"]
    else:
        sources = [f"[i{k}]" for k in range(count)]
        parts.append(f"[0:v]split={count}" + "".join(sources))
    for k, (start, end) in enumerate(slices):
        parts.append(f"{sources[k]}trim=start={start:.3f}:end={end:.3f},setpts=PTS-STARTPTS[s{k}]")
    if count == 1:
        joined = "[s0]"
    else:
        parts.append("".join(f"[s{k}]" for k in range(count)) + f"concat=n={count}:v=1:a=0[cat]")
        joined = "[cat]"
    parts.append(f"{joined}fps={GIF_FPS},scale={GIF_WIDTH}:-1:flags=lanczos,split[a][b]")
    parts.append("[a]palettegen=max_colors=128:stats_mode=diff[p]")
    parts.append("[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle[out]")
    return [ffmpeg, "-v", "error", "-y", "-i", str(film),
            "-filter_complex", ";".join(parts), "-map", "[out]", str(out)]


def _make_sheet(film: Path, out: Path, windows: list[ActWindow]) -> None:
    from fable.tools.frames import contact_sheet, extract_frames

    wanted = sheet_times(windows)
    if not wanted:
        raise RuntimeError("the film has no acts to take frames from")
    with tempfile.TemporaryDirectory(prefix="fable-sheet-", ignore_cleanup_errors=True) as tmp:
        found = extract_frames(film, [t for _label, t in wanted], Path(tmp), prefix="sheet")
        labelled: list[tuple[str, Path]] = []
        for t, path in found:
            label = min(wanted, key=lambda item: abs(item[1] - float(t)))[0]
            if Path(path).is_file():
                labelled.append((label, Path(path)))
        if not labelled:
            raise RuntimeError("no frame could be read from the film")
        contact_sheet(labelled, out, cols=4, cell_width=480)
    if not out.is_file():
        raise RuntimeError("the contact sheet was not written")


# --------------------------------------------------------------------- #
# README.md                                                              #
# --------------------------------------------------------------------- #

def _load_numbers(run_dir: Path) -> dict[str, str]:
    path = run_dir / "numbers.json"
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}


def _film_line(manifest: dict[str, Any], files: dict[str, Path],
               duration: float | None) -> str | None:
    facts = manifest.get("film") or {}
    seconds = duration or facts.get("seconds")
    bits = []
    if "film_720p" in files:
        bits.append(f"Film: [{FILM_NAME}]({FILM_NAME}).")
    if seconds:
        length = f"Length: {_clock(float(seconds))}."
        if facts.get("width") and facts.get("height"):
            length = (f"Length: {_clock(float(seconds))}. The full-quality render is "
                      f"{facts['width']}x{facts['height']}"
                      + (f" at {_number(facts.get('fps'))} frames per second." if facts.get("fps")
                         else "."))
        bits.append(length)
    if "contact_sheet" in files:
        bits.append(f"Frames: [{SHEET_NAME}]({SHEET_NAME}).")
    return " ".join(bits) if bits else None


def readme_text(run_dir: Path, *, story: Story, ledger: ClaimsLedger, manifest: dict[str, Any],
                files: dict[str, Path], problems: list[str],
                duration: float | None = None) -> str:
    """The text of ``publish/README.md``."""
    names = list(ledger.names)
    out: list[str] = [f"# {github_math(story.title)}", "", github_math(story.logline), "",
                      f"**{github_math(ledger.status_line)}**", ""]
    if "gif" in files:
        out += [f"![{_cell(story.title)}]({GIF_NAME})", ""]
    film_line = _film_line(manifest, files, duration)
    if film_line:
        out += [film_line, ""]

    out += ["## What the film claims", "", github_math(ledger.one_line), "",
            "| Claim | Status | Source |", "| --- | --- | --- |"]
    for claim in ledger.claims:
        out.append(f"| {_cell(github_math(claim.text))} | {claim.status} | {_cell(claim.source)} |")
    out += ["", "The status words:", ""]
    out += [f"- `{word}`: {meaning}." for word, meaning in STATUS_WORDS]
    out.append("")

    out += ["## Attribution", ""]
    source = ledger.attribution
    authors = [_true_spelling(author, names) for author in source.authors]
    lines = []
    if authors:
        lines.append(f"- Authors: {', '.join(authors)}")
    if source.title:
        lines.append(f"- Source: {source.title}")
    if source.date:
        lines.append(f"- Date: {source.date}")
    if source.url:
        lines.append(f"- Link: <{source.url}>")
    if source.license:
        lines.append(f"- Licence: {source.license}")
    if names:
        lines.append(f"- Names in the film, spelled as in the source: {', '.join(names)}")
    out += lines or ["The claims ledger names no source."]
    out.append("")

    out += ["## Acts", "", "| Act | Title | Seconds | Review | Fallback |",
            "| --- | --- | --- | --- | --- |"]
    acts = [act for act in (manifest.get("acts") or []) if isinstance(act, dict)]
    if acts:
        for index, act in enumerate(acts, start=1):
            fallback = "no"
            if act.get("fallback"):
                fallback = "yes (held back)" if act.get("held") else "yes"
            out.append(f"| {act.get('n') or index} | {_cell(act.get('title'))} "
                       f"| {_number(act.get('seconds'))} | {_cell(act.get('review') or '--')} "
                       f"| {fallback} |")
    else:
        for outline in story.acts:
            out.append(f"| {outline.n} | {_cell(outline.title)} | {_number(outline.seconds)} "
                       "| -- | no |")
    out.append("")
    if any(act.get("fallback") for act in acts):
        out += ["A fallback act shows its headline and its captions only; it has no set "
                "piece. An act that is held back shows one plain card: a referee blocked a "
                "statement of the act.", ""]

    numbers = _load_numbers(run_dir)
    if numbers:
        dossier, _problem = load_artifact(run_dir / "02_math.json", MathDossier)
        known = {n.id: n for n in dossier.numbers} if dossier else {}
        with_display = any(n.display for n in known.values())
        out += ["## Numbers", "",
                "The pipeline ran `film_numbers.py` and stored these values. "
                "The film takes its numbers from them.", ""]
        head = "| Id | Value | Meaning |" + (" On screen |" if with_display else "")
        out += [head, "| --- | --- | --- |" + (" --- |" if with_display else "")]
        for key, value in numbers.items():
            entry = known.get(key)
            meaning = _cell(github_math(entry.meaning)) if entry else ""
            row = f"| `{_cell(key)}` | {_cell(_short_value(value))} | {meaning} |"
            if with_display:
                row += f" {_math_cell(entry.display) if entry else ''} |"
            out.append(row)
        out.append("")

    out += ["## Known defects", ""]
    defects = [str(item) for item in (manifest.get("known_defects") or [])]
    for index, act in enumerate(acts, start=1):
        for item in act.get("defects") or []:
            line = f"act {act.get('n') or index}: {item}"
            if line not in defects and str(item) not in defects:
                defects.append(line)
    defects += [f"publisher: {problem}" for problem in problems]
    out += [f"- {' '.join(item.split())}" for item in defects] or ["None is recorded."]
    out.append("")

    out += ["## How it was made", ""]
    if manifest.get("runtime") in OFFLINE_RUNTIMES:
        out += ["The Fable pipeline of Math-To-Manim (`math-to-manim-fable`) made this film "
                "in an offline run. No model was called. Fixed scripts did the work of the "
                "agents. Code checked each file.", "",
                f"- Model: none (the setting was `{manifest.get('model') or 'unknown'}`)"]
    else:
        out += ["The Fable pipeline of Math-To-Manim (`math-to-manim-fable`) made this film. "
                "Agents wrote the plan and the Manim code. Code checked each file that an "
                "agent wrote.", "",
                f"- Model: `{manifest.get('model') or 'unknown'}`"]
    out += [f"- Runtime: `{manifest.get('runtime') or 'unknown'}`",
            f"- Run id: `{manifest.get('run_id') or run_dir.name}`"]
    if manifest.get("created"):
        out.append(f"- Started: {manifest['created']}")
    out.append(f"- Agents: {', '.join(AGENT_ROLES)}")
    rows = []
    for phase, record in (manifest.get("phases") or {}).items():
        agent = record.get("agent") if isinstance(record, dict) else None
        if isinstance(agent, dict):
            rows.append(f"| {_cell(phase)} | {_cell(agent.get('agent'))} "
                        f"| {'yes' if agent.get('ok') else 'no'} | {agent.get('attempts', '--')} "
                        f"| {agent.get('turns', '--')} |")
    if rows:
        out += ["", "| Phase | Agent | Accepted | Attempts | Turns |",
                "| --- | --- | --- | --- | --- |", *rows]
    out.append("")
    return "\n".join(out)


# --------------------------------------------------------------------- #
# publish                                                                #
# --------------------------------------------------------------------- #

def publish(run_dir: Path, *, film: Path, story: Story, ledger: ClaimsLedger,
            manifest: dict[str, Any], gif_seconds: float = 30.0) -> Published:
    """Make ``<run_dir>/publish`` from the finished film.

    The steps are the 720-line film, the GIF, the contact sheet and
    ``README.md``. A step that fails adds one line to ``problems``; the other
    steps still run. ``README.md`` is written last and lists the problems.
    Nothing is uploaded.
    """
    run_dir, film = Path(run_dir), Path(film)
    folder = run_dir / PUBLISH_DIR
    folder.mkdir(parents=True, exist_ok=True)
    result = Published(folder=folder)

    def step(key: str, name: str, work: Callable[[Path], None]) -> None:
        out = folder / name
        try:
            out.unlink(missing_ok=True)
            work(out)
            if not out.is_file() or out.stat().st_size == 0:
                raise RuntimeError("no file was written")
            result.files[key] = out
        except Exception as exc:  # noqa: BLE001 - one failed step must not stop the others
            try:
                out.unlink(missing_ok=True)
            except OSError:
                pass
            text = " ".join(str(exc).split())[:400] or type(exc).__name__
            result.problems.append(f"{name}: {text}")

    duration: float | None = None
    if film.is_file():
        duration = film_duration(film)
        if duration is None:
            planned = (manifest.get("film") or {}).get("seconds")
            duration = float(planned) if planned else None
        windows = act_windows(manifest, story, duration)

        def make_film(out: Path) -> None:
            _run(film_720_command(_need("ffmpeg"), film, out), ENCODE_TIMEOUT)

        def make_gif(out: Path) -> None:
            slices = gif_slices(windows, gif_seconds)
            if not slices:
                raise RuntimeError("the film has no acts to take slices from")
            _run(gif_command(_need("ffmpeg"), film, out, slices), GIF_TIMEOUT)

        step("film_720p", FILM_NAME, make_film)
        step("gif", GIF_NAME, make_gif)
        step("contact_sheet", SHEET_NAME, lambda out: _make_sheet(film, out, windows))
    else:
        result.problems.append(f"film: {film} does not exist; no film, GIF or contact sheet")
        for name in (FILM_NAME, GIF_NAME, SHEET_NAME):
            try:
                (folder / name).unlink(missing_ok=True)
            except OSError:
                pass

    media_problems = list(result.problems)

    def make_readme(out: Path) -> None:
        text = readme_text(run_dir, story=story, ledger=ledger, manifest=manifest,
                           files=result.files, problems=media_problems, duration=duration)
        out.write_text(text, encoding="utf-8", newline="\n")

    step("readme", README_NAME, make_readme)
    return result
