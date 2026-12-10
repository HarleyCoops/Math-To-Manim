"""Render one act at a time and join the acts into a film.

One Manim process renders one act. The scene file plays one act when the
environment variable ``FABLE_ACT`` names it (see ``kit/fable_kit.py``). Acts
render in parallel. A frame-exact ffmpeg join makes the film.

Every process is pinned: ``cwd`` and media inside the given folder, an
argument list, no shell, a time limit. This is not an OS sandbox.

Frame extraction and the blank-frame test are in :mod:`fable.tools.frames`.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

#: Draft renders (what an act writer looks at): small and fast.
DRAFT_WIDTH, DRAFT_HEIGHT, DRAFT_FPS = 854, 480, 15.0
#: Frame rate of Manim's ``-q`` presets.
QUALITY_FPS = {"l": 15.0, "m": 30.0, "h": 60.0, "p": 60.0, "k": 60.0}
#: Set-up frames at the start of an act rendered alone (see the kit).
SETUP_FRAMES = 4
#: Environment variables that the kit reads.
ACT_ENV = "FABLE_ACT"
LAYOUT_ENV = "FABLE_LAYOUT"
#: Launcher override: the path of a ``manim`` executable. ``M2M_MANIM`` (the
#: variable of the other pipelines of this repository) is the second choice.
MANIM_ENV = "FABLE_MANIM"
_MANIM_ENV_FALLBACK = "M2M_MANIM"

_SCENE_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_TEX_BINARIES = frozenset({"latex", "pdflatex", "xelatex", "lualatex", "tectonic", "dvisvgm"})
_RENDER_BINARIES = _TEX_BINARIES | {"ffmpeg", "ffprobe"}


# --------------------------------------------------------------------- #
# Errors and path rules                                                  #
# --------------------------------------------------------------------- #

class RenderError(RuntimeError):
    """A render request that the pipeline refuses (bad path, bad scene name)."""


def render_dependency_guidance(dependencies: tuple[str, ...]) -> str:
    """Installation hints. This module never installs a tool and never changes PATH."""
    hints = ["Put the tools on PATH in the terminal that starts the pipeline. "
             "Start a new terminal after an installation."]
    if "manim" in dependencies:
        hints.append('Install Manim in the active Python environment '
                     f'(python -m pip install -e ".[fable]"), or correct {MANIM_ENV}.')
    if "ffmpeg" in dependencies or "ffprobe" in dependencies:
        hints.append("Install FFmpeg (it supplies ffmpeg and ffprobe).")
    if _TEX_BINARIES.intersection(dependencies) or "tex-toolchain" in dependencies:
        hints.append("Install a TeX distribution with dvisvgm: MiKTeX or TeX Live on Windows, "
                     "TeX Live on Linux, MacTeX on macOS. "
                     "Check with: latex --version and dvisvgm --version.")
    return "\n".join(hints)


class RenderEnvironmentError(RenderError):
    """A render tool is missing. A change of the scene code cannot correct this."""

    def __init__(self, dependencies: tuple[str, ...], *, output: str = "",
                 exit_code: int = 127):
        self.dependencies = tuple(dependencies)
        self.output = output
        self.exit_code = exit_code
        tex = bool(_TEX_BINARIES.intersection(dependencies) or "tex-toolchain" in dependencies)
        effect = "MathTex and Tex cannot render. " if tex else "Rendering cannot continue. "
        names = ["a TeX toolchain command (compiler or dvisvgm)" if tool == "tex-toolchain"
                 else tool for tool in dependencies]
        super().__init__(f"Render environment error: missing {', '.join(names)}. {effect}"
                         "No repair of the scene code is tried.\n"
                         + render_dependency_guidance(self.dependencies))

    def to_dict(self) -> dict:
        return {"type": "environment", "missing_dependencies": list(self.dependencies),
                "detail": str(self)}


def missing_render_dependencies(output: str) -> tuple[str, ...]:
    """The render tools that ``output`` (of a failed Manim process) names as missing.

    Only a named missing executable counts. A failed TeX compile, a mention
    of MathTex or an exit code is not enough. A Windows error with no name
    counts only with Manim's TeX subprocess frame and a subprocess traceback.
    """
    plain = re.sub(r"\x1b\[[0-9;]*m", "", output)
    # Rich can split a file name across boxed lines. Join those lines first.
    plain = re.sub(r"(?m)^[ \t]*[|│][ \t]*[|│][ \t]*$", "", plain)
    plain = re.sub(r"[ \t]*[|│][ \t]*\r?\n[ \t]*[|│][ \t]*", "", plain)
    # With a full traceback, require subprocess evidence: a scene can fail
    # when it opens an asset that is named "latex" or "ffmpeg".
    launch_failure = "Traceback (most recent call last)" not in plain or "subprocess.py" in plain
    missing: list[str] = []
    for match in re.finditer(
            r"FileNotFoundError:\s*\[(?:Errno|WinError)\s*2\][^\n]*?:\s*['\"]([^'\"\n]+)['\"]",
            plain):
        name = re.split(r"[\\/]", match.group(1))[-1].lower().removesuffix(".exe")
        if launch_failure and name in _RENDER_BINARIES and name not in missing:
            missing.append(name)
    if re.search(r"(?m)^.*: No module named manim\s*$", plain):
        missing.append("manim")
    if not missing and re.search(r"FileNotFoundError:\s*\[WinError 2\]", plain):
        tex_subprocess = re.search(
            r"manim[\\/]utils[\\/]tex_file_writing\.py[^\n]*\bin (?:compile_tex|convert_to_svg)\b",
            plain)
        if tex_subprocess and "subprocess.py" in plain:
            missing.append("tex-toolchain")
    return tuple(missing)


def resolve_manim() -> list[str]:
    """The command that starts Manim. The active interpreter's Manim is preferred."""
    override = os.environ.get(MANIM_ENV) or os.environ.get(_MANIM_ENV_FALLBACK)
    if override:
        return [override]
    if importlib.util.find_spec("manim") is not None:
        return [sys.executable, "-m", "manim"]
    return [shutil.which("manim") or "manim"]


def _plain_text(path: str) -> str:
    """An absolute, normalised path text without the Windows long-path prefix.

    ``Path.resolve()`` is not used: on Windows it can return a prefixed path
    when another thread creates a parent folder during the call, and then a
    path inside the run folder looks as if it were outside.
    """
    text = str(path)
    if text.startswith("\\\\?\\UNC\\"):
        text = "\\\\" + text[8:]
    elif text.startswith("\\\\?\\"):
        text = text[4:]
    return os.path.normpath(os.path.abspath(text))


def _inside(root: str, path: str) -> bool:
    base = os.path.normcase(_plain_text(root))
    inside = os.path.normcase(_plain_text(path))
    return inside == base or inside.startswith(base.rstrip("\\/") + os.sep)


def resolve_inside(run_dir: Path, path: Path | str) -> Path:
    """Make ``path`` absolute. Refuse a path that leaves ``run_dir``."""
    root = _plain_text(str(run_dir))
    candidate = Path(path)
    target = str(candidate) if candidate.is_absolute() else os.path.join(root, str(candidate))
    if not _inside(root, target):
        raise RenderError(f"path escapes run directory: {path}")
    return Path(_plain_text(target))


def validate_scene_name(scene_name: str) -> str:
    if not _SCENE_NAME.fullmatch(scene_name):
        raise RenderError(f"invalid scene class name: {scene_name!r}")
    return scene_name


def find_final_video(run_dir: Path) -> Path | None:
    """The newest finished MP4 under ``run_dir`` (Manim's partial files excluded)."""
    candidates = [path for path in Path(run_dir).glob("**/*.mp4")
                  if "partial_movie_files" not in {part.lower() for part in path.parts}]
    if not candidates:
        return None
    return max(candidates, key=lambda path: path.stat().st_mtime_ns)


# --------------------------------------------------------------------- #
# One Manim process                                                      #
# --------------------------------------------------------------------- #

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
              act: int | None = None, env_extra: dict[str, str] | None = None) -> RenderRun:
    """One Manim process in ``work_dir``.

    ``act`` sets ``FABLE_ACT`` (render that act alone). ``env_extra`` adds
    variables for the process. The media folder is emptied first.

    Raises :class:`RenderEnvironmentError` when the output names a missing
    render tool. A failure of the scene code is a non-zero ``exit_code``.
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
    env = dict(os.environ)
    env.pop(ACT_ENV, None)
    env.pop(LAYOUT_ENV, None)
    # The output is read as UTF-8 below, so the child must write UTF-8.
    env.setdefault("PYTHONIOENCODING", "utf-8")
    if act is not None:
        env[ACT_ENV] = str(act)
    if env_extra:
        env.update({str(key): str(value) for key, value in env_extra.items()})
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
    video = find_final_video(media) if completed.returncode == 0 else None
    exit_code = completed.returncode
    if exit_code == 0 and video is None:
        exit_code, output = 1, output + "\nManim exited 0 but wrote no video (no animation played?)."
    return RenderRun(command, exit_code, output, time.perf_counter() - started, video)


def render_draft(work_dir: Path, *, scene_file: str = "draft.py", scene_name: str = "Draft",
                 timeout: float, layout_path: Path | None = None) -> RenderRun:
    """A 480-line, 15 fps draft in ``<work_dir>/draft_media``.

    With ``layout_path`` the kit's layout recorder is on (``FABLE_LAYOUT``)
    and writes its snapshots to that file. An old file is removed first, so
    a file that exists after the render belongs to this render.
    """
    env_extra = None
    if layout_path is not None:
        target = Path(layout_path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.unlink(missing_ok=True)
        env_extra = {LAYOUT_ENV: str(target)}
    return run_manim(work_dir, scene_file=scene_file, scene_name=scene_name,
                     media_subdir="draft_media", timeout=timeout,
                     size=(DRAFT_WIDTH, DRAFT_HEIGHT), fps=DRAFT_FPS, env_extra=env_extra)


def probe(video: Path) -> Probe:
    """Size, frame rate, length and frame count of ``video`` (ffprobe)."""
    try:
        completed = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
             "-show_entries",
             "stream=width,height,avg_frame_rate,nb_read_packets,duration:format=duration",
             "-of", "json", str(video)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            check=True, timeout=120)
    except FileNotFoundError as exc:
        raise RenderEnvironmentError(("ffprobe",), output=str(exc)) from exc
    data = json.loads(completed.stdout)
    stream = data["streams"][0]
    num, _, den = str(stream.get("avg_frame_rate", "0/1")).partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    duration = float(data.get("format", {}).get("duration") or stream.get("duration") or 0)
    frames = stream.get("nb_read_packets")
    return Probe(int(stream["width"]), int(stream["height"]), round(fps, 3),
                 round(duration, 3), int(frames) if frames else None)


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


def _segment_dir(act: int) -> str:
    return f"media/act_{act:02d}"


def render_segments(run_dir: Path, *, scene_file: str, scene_name: str, acts: list[int],
                    quality: str, timeout: float, workers: int, fps: float | None = None,
                    keys: dict[int, str] | None = None,
                    log: Callable[[str], None] = lambda _m: None) -> list[Segment]:
    """Render each act of ``scene_file`` in its own process, ``workers`` at a time.

    ``keys`` gives a content key for each act. A finished segment with the
    same key, quality and frame rate is used again. So a repair of one act
    renders one act, and a resumed run renders only what is missing. The
    output of each process is kept in ``media/act_NN/render.log``.
    """
    run_dir = Path(run_dir).resolve()
    keys = keys or {}

    (Path(run_dir) / "media").mkdir(parents=True, exist_ok=True)

    def one(act: int) -> Segment:
        subdir = _segment_dir(act)
        stamp = run_dir / subdir / "segment.json"
        wanted = {"key": keys.get(act), "quality": quality, "fps": fps}
        if keys.get(act) and stamp.is_file():
            try:
                old = json.loads(stamp.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                old = {}
            video = run_dir / old.get("video", "") if old.get("video") else None
            if all(old.get(k) == v for k, v in wanted.items()) and video and video.is_file():
                return Segment(act, 0, "reused", 0.0, video, reused=True)
        run = run_manim(run_dir, scene_file=scene_file, scene_name=scene_name,
                        media_subdir=subdir, timeout=timeout, quality=quality, fps=fps, act=act)
        (run_dir / subdir / "render.log").write_text(run.output, encoding="utf-8")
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
    """Join the act segments into ``out``. Returns ``(exit code, ffmpeg output)``."""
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
