"""Render one act at a time, look at the result, and join the acts into a film.

A long film in one Manim process was the render defect of the old chain: one
process, one core, one wall-clock limit (a 775 s film timed out). An
act-built scene (:mod:`mythos.acts`) plays one act when ``M2M_ACT`` names it,
so each act is its own process. Acts render in parallel and a frame-exact
ffmpeg join makes the film.

Everything here is pinned the same way as :mod:`mythos.render`: ``cwd`` and
media inside the run directory, an argument vector, no shell, a time limit.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from mythos.render import (
    RenderEnvironmentError,
    child_environment,
    find_final_video,
    missing_render_dependencies,
    resolve_inside,
    resolve_manim,
    validate_scene_name,
)

#: Draft renders (what the act coder looks at): small and fast.
DRAFT_WIDTH, DRAFT_HEIGHT, DRAFT_FPS = 854, 480, 15.0
#: Frame rate of Manim's ``-q`` presets.
QUALITY_FPS = {"l": 15.0, "m": 30.0, "h": 60.0, "p": 60.0, "k": 60.0}
#: Set-up frames at the start of an act rendered alone (see film_kit.py).
SETUP_FRAMES = 4
#: A PNG frame smaller than this many bytes at draft size holds no picture.
BLANK_FRAME_BYTES = 2600


@dataclass
class RenderRun:
    command: list[str]
    exit_code: int
    output: str
    seconds: float
    video: Path | None
    timed_out: bool = False

    def tail(self, chars: int = 4000) -> str:
        return self.output[-chars:]


@dataclass
class Probe:
    width: int
    height: int
    fps: float
    duration_s: float
    frames: int | None = None


def run_manim(work_dir: Path, *, scene_file: str, scene_name: str, media_subdir: str,
              timeout: float, quality: str | None = None,
              size: tuple[int, int] | None = None, fps: float | None = None,
              act: int | None = None, still_at: float | None = None) -> RenderRun:
    """One Manim process. ``act`` sets ``M2M_ACT`` (render that act alone).
    ``still_at`` renders one PNG at that act time; it is returned as ``video``.

    Raises :class:`RenderEnvironmentError` when the output names a missing
    render tool: no code repair can help then.
    """
    root = Path(work_dir).resolve()
    scene_path = resolve_inside(root, scene_file)
    media = resolve_inside(root, root / media_subdir)
    if media.exists():
        shutil.rmtree(media, ignore_errors=True)
    media.mkdir(parents=True, exist_ok=True)
    command = resolve_manim()
    if quality:
        command += [f"-q{quality}"]
    if size:
        command += ["-r", f"{size[0]},{size[1]}"]
    if fps:
        command += ["--frame_rate", f"{fps:g}"]
    command += ["--media_dir", str(media), "--progress_bar", "none", "--disable_caching",
                scene_path.name, validate_scene_name(scene_name)]
    env = child_environment()
    env.pop("M2M_ACT", None)
    env.pop("M2M_STILL_AT", None)
    if still_at is not None:
        command.insert(len(command) - 2, "-s")
        env["M2M_STILL_AT"] = f"{still_at:g}"
    if act is not None:
        env["M2M_ACT"] = str(act)
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            command, cwd=str(root), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=timeout, check=False, env=env)
    except FileNotFoundError as exc:
        raise RenderEnvironmentError(("manim",), output=str(exc)) from exc
    except subprocess.TimeoutExpired as exc:
        partial = exc.stderr or exc.stdout or ""
        if isinstance(partial, bytes):
            partial = partial.decode("utf-8", errors="replace")
        return RenderRun(command, 124, f"render timed out after {timeout:.0f}s\n{partial}",
                         time.perf_counter() - started, None, timed_out=True)
    output = (completed.stderr or "") + (completed.stdout or "")
    if completed.returncode != 0:
        missing = missing_render_dependencies(output)
        if missing:
            raise RenderEnvironmentError(missing, output=output, exit_code=completed.returncode)
    if still_at is not None:
        video = next(iter(media.glob("images/**/*.png")), None)
    else:
        video = find_final_video(media) if completed.returncode == 0 else None
    exit_code = completed.returncode
    if exit_code == 0 and video is None:
        exit_code, output = 1, output + "\nManim exited 0 but wrote no video (no animation played?)."
    return RenderRun(command, exit_code, output, time.perf_counter() - started, video)


def render_draft(work_dir: Path, *, scene_file: str, scene_name: str, timeout: float,
                 act: int | None = None) -> RenderRun:
    """A 480-line, 15 fps draft in ``<work_dir>/draft_media``."""
    return run_manim(work_dir, scene_file=scene_file, scene_name=scene_name,
                     media_subdir="draft_media", timeout=timeout,
                     size=(DRAFT_WIDTH, DRAFT_HEIGHT), fps=DRAFT_FPS, act=act)


def render_still(work_dir: Path, *, scene_file: str, scene_name: str, at: float,
                 timeout: float, size: tuple[int, int] = (1920, 1080)) -> RenderRun:
    """One full-resolution PNG at act time ``at``; the animations are skipped."""
    return run_manim(work_dir, scene_file=scene_file, scene_name=scene_name,
                     media_subdir="still_media", timeout=timeout, size=size,
                     fps=DRAFT_FPS, still_at=at)


def probe(video: Path) -> Probe:
    completed = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
         "-show_entries",
         "stream=width,height,avg_frame_rate,nb_read_packets,duration:format=duration",
         "-of", "json", str(video)],
        capture_output=True, text=True, check=True, timeout=120)
    data = json.loads(completed.stdout)
    stream = data["streams"][0]
    num, _, den = str(stream.get("avg_frame_rate", "0/1")).partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    duration = float(data.get("format", {}).get("duration") or stream.get("duration") or 0)
    frames = stream.get("nb_read_packets")
    return Probe(int(stream["width"]), int(stream["height"]), round(fps, 3),
                 round(duration, 3), int(frames) if frames else None)


def extract_frames(video: Path, times: list[float], out_dir: Path, *,
                   prefix: str = "t") -> list[tuple[float, Path]]:
    """One PNG for each time (seconds). Times after the end give no file."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    frames: list[tuple[float, Path]] = []
    for t in times:
        path = out_dir / f"{prefix}{t:07.2f}s.png"
        path.unlink(missing_ok=True)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0.0):.3f}", "-i", str(video),
             "-frames:v", "1", str(path)],
            capture_output=True, check=False, timeout=120)
        if path.is_file():
            frames.append((t, path))
    return frames


def blank_share(frames: list[tuple[float, Path]]) -> float:
    """Share of draft frames that hold no picture (a flat background)."""
    if not frames:
        return 1.0
    blank = sum(1 for _, path in frames if path.stat().st_size < BLANK_FRAME_BYTES)
    return blank / len(frames)


# --------------------------------------------------------------------- #
# The film: parallel act segments, then a frame-exact join               #
# --------------------------------------------------------------------- #

@dataclass
class Segment:
    act: int
    exit_code: int
    output: str
    seconds: float
    video: Path | None
    timed_out: bool = False
    reused: bool = False


def _segment_dir(run_dir: Path, act: int) -> str:
    return f"media/act_{act:02d}"


def render_segments(run_dir: Path, *, scene_file: str, scene_name: str, acts: list[int],
                    quality: str, timeout: float, workers: int, fps: float | None = None,
                    keys: dict[int, str] | None = None,
                    log: Callable[[str], None] = lambda _m: None) -> list[Segment]:
    """Render each act of ``scene_file`` in its own process, ``workers`` at a time.

    ``keys`` gives a content key for each act. A finished segment with the
    same key (and quality) is used again, so a repair of one act renders one
    act and a resumed run renders only what is missing.
    """
    run_dir = Path(run_dir).resolve()
    keys = keys or {}

    def one(act: int) -> Segment:
        subdir = _segment_dir(run_dir, act)
        stamp = run_dir / subdir / "segment.json"
        wanted = {"key": keys.get(act), "quality": quality, "fps": fps}
        if keys.get(act) and stamp.is_file():
            try:
                old = json.loads(stamp.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                old = {}
            video = run_dir / old.get("video", "") if old.get("video") else None
            if all(old.get(k) == v for k, v in wanted.items()) and video and video.is_file():
                return Segment(act, 0, "reused", 0.0, video, reused=True)
        run = run_manim(run_dir, scene_file=scene_file, scene_name=scene_name,
                        media_subdir=subdir, timeout=timeout, quality=quality, fps=fps, act=act)
        (run_dir / f"render_act_{act:02d}.log").write_text(run.output, encoding="utf-8")
        if run.exit_code == 0 and run.video:
            stamp.write_text(json.dumps(
                {**wanted, "video": run.video.relative_to(run_dir).as_posix()}), encoding="utf-8")
        log(f"act {act:02d} render: exit {run.exit_code} in {run.seconds:.0f}s")
        return Segment(act, run.exit_code, run.output, run.seconds, run.video, run.timed_out)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        return list(pool.map(one, acts))


def join_command(segments: list[Path], out: Path, *, fps: float,
                 trim_frames: int = SETUP_FRAMES) -> list[str]:
    """ffmpeg: drop the set-up frames of each segment, then concatenate."""
    command = ["ffmpeg", "-v", "error", "-y"]
    for path in segments:
        command += ["-i", str(path)]
    chains = [f"[{i}:v]trim=start_frame={trim_frames},setpts=PTS-STARTPTS[v{i}]"
              for i in range(len(segments))]
    inputs = "".join(f"[v{i}]" for i in range(len(segments)))
    graph = ";".join(chains) + f";{inputs}concat=n={len(segments)}:v=1:a=0[v]"
    command += ["-filter_complex", graph, "-map", "[v]", "-r", f"{fps:g}",
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", str(out)]
    return command


def join_segments(segments: list[Path], out: Path, *, fps: float,
                  timeout: float = 1800.0) -> tuple[int, str]:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        completed = subprocess.run(
            join_command(segments, out, fps=fps), capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout, check=False)
    except FileNotFoundError as exc:
        raise RenderEnvironmentError(("ffmpeg",), output=str(exc)) from exc
    except subprocess.TimeoutExpired:
        return 124, f"join timed out after {timeout:.0f}s"
    return completed.returncode, (completed.stderr or "") + (completed.stdout or "")
