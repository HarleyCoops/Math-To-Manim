"""Preflight: check this machine before a run starts.

A run takes a long time. Each check here finds a problem that would stop the
run late: no Manim, no LaTeX, no ffmpeg, no agent SDK, no login. No check
changes the machine. No check calls a model, except the ping, and the ping
runs only when it is asked for.

    math-to-manim-fable preflight
    math-to-manim-fable preflight --ping
"""

from __future__ import annotations

import importlib.metadata
import importlib.util
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fable.runtime import Runtime
from fable.settings import Settings

MIN_PYTHON = (3, 10)
MIN_FREE_GB = 2.0
#: The mono families the kit tries, in its order.
MONO_FONTS = ("Cascadia Mono", "DejaVu Sans Mono", "Consolas", "Liberation Mono", "Courier New")
INSTALL_HINT = 'pip install -e ".[fable]"'


@dataclass
class Check:
    """One result. A check that is not ``required`` is a warning when it fails."""

    name: str
    ok: bool
    detail: str
    required: bool = True


def _which(name: str) -> str | None:
    return shutil.which(name)


def _first_line(text: str, limit: int = 160) -> str:
    for line in (text or "").splitlines():
        if line.strip():
            return line.strip()[:limit]
    return ""


def _package_version(distribution: str) -> str:
    try:
        return importlib.metadata.version(distribution)
    except Exception:  # noqa: BLE001 - a version is only information
        return "version unknown"


def _has_module(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


def _manim_version(timeout: float = 120.0) -> tuple[bool, str]:
    """Import Manim in a child process, the way a render does. Returns ``(ok, text)``."""
    if not _has_module("manim"):
        return False, f"Manim is not installed in this Python. Install it: {INSTALL_HINT}"
    try:
        done = subprocess.run(
            [sys.executable, "-m", "manim", "--version"], capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return False, f"'python -m manim --version' gave no reply in {timeout:.0f} s"
    except OSError as exc:
        return False, f"'python -m manim --version' did not start: {exc}"
    text = _first_line(done.stdout) or _first_line(done.stderr)
    if done.returncode != 0:
        tail = (done.stderr or done.stdout or "").strip().splitlines()
        return False, f"Manim does not import: {tail[-1][:160] if tail else 'no output'}"
    return True, text or _package_version("manim")


def _binary_check(name: str, purpose: str, *, required: bool = True) -> Check:
    found = _which(name)
    if found:
        return Check(name, True, found, required)
    return Check(name, False, f"not on PATH. {purpose}", required)


def _existing_parent(path: Path) -> Path:
    path = Path(path).absolute()
    for candidate in (path, *path.parents):
        if candidate.exists():
            return candidate
    return Path.cwd()


def _fonts_check() -> Check:
    name = "fonts"
    if not _has_module("PIL"):
        return Check(name, False, f"Pillow is not installed. Install it: {INSTALL_HINT}",
                     required=False)
    try:
        from fable.tools.fonts import available_fonts

        families = {family.casefold() for family in available_fonts()}
    except Exception as exc:  # noqa: BLE001 - the font check is advice only
        return Check(name, False, f"the font list is not available ({type(exc).__name__}: {exc})",
                     required=False)
    found = [family for family in MONO_FONTS if family.casefold() in families]
    if found:
        return Check(name, True, f"{len(families)} families; mono: {found[0]}", required=False)
    return Check(name, False,
                 "no mono font of the kit was found (" + ", ".join(MONO_FONTS) + "). "
                 "Source code on screen uses the default font.", required=False)


def _disk_check(runs_dir: Path) -> Check:
    name = "disk"
    try:
        where = _existing_parent(runs_dir)
        free_gb = shutil.disk_usage(where).free / 1024 ** 3
    except OSError as exc:
        return Check(name, False, f"free space of {runs_dir} is unknown ({exc})", required=False)
    if free_gb >= MIN_FREE_GB:
        return Check(name, True, f"{free_gb:.1f} GB free for {runs_dir}", required=False)
    return Check(name, False,
                 f"{free_gb:.1f} GB free for {runs_dir}; a run needs about {MIN_FREE_GB:.0f} GB",
                 required=False)


def _ping_check(runtime: Any, *, offline: bool) -> Check:
    name = "ping"
    if runtime is None:
        return Check(name, False, "there is no runtime to ping", required=not offline)
    ping = getattr(runtime, "ping", None)
    label = getattr(runtime, "name", type(runtime).__name__)
    if not callable(ping):
        return Check(name, False, f"the runtime {label!r} has no ping", required=False)
    try:
        ok, detail = ping()
    except Exception as exc:  # noqa: BLE001 - a ping problem is a result, not a crash
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    detail = _first_line(str(detail)) or ("the model answers" if ok else "no answer")
    if not ok:
        detail += ". Log in: start 'claude' and use /login"
    return Check(name, bool(ok), detail, required=not offline)


def run_checks(settings: Settings, *, ping: bool = False, runtime: Runtime | None = None,
               offline: bool = False) -> list[Check]:
    """Run every check and return the results in a fixed order.

    ``offline``: the agent SDK, the ``claude`` CLI, the login folder and the
    ping are not required, because no model is called. ``ping``: also call
    ``runtime.ping()`` (one small model call) when the runtime has it.
    """
    checks: list[Check] = []
    need_model = not offline

    version = ".".join(str(part) for part in sys.version_info[:3])
    wanted = ".".join(str(part) for part in MIN_PYTHON)
    python_ok = sys.version_info[:2] >= MIN_PYTHON
    checks.append(Check("python", python_ok,
                        version if python_ok else f"{version}; Python {wanted} or newer is needed"))

    manim_ok, manim_text = _manim_version()
    checks.append(Check("manim", manim_ok, manim_text))
    checks.append(_binary_check("latex", "Install a TeX system (MiKTeX or TeX Live)."))
    checks.append(_binary_check("dvisvgm", "Manim needs it for formulas. It comes with TeX.",
                                required=False))
    checks.append(_binary_check("ffmpeg", "Install FFmpeg and open a new terminal."))
    checks.append(_binary_check("ffprobe", "It comes with FFmpeg."))

    if _has_module("claude_agent_sdk"):
        checks.append(Check("claude-agent-sdk", True, _package_version("claude-agent-sdk"),
                            required=need_model))
    else:
        checks.append(Check("claude-agent-sdk", False, f"not installed. Install it: {INSTALL_HINT}",
                            required=need_model))
    claude = _which("claude")
    checks.append(Check("claude CLI", bool(claude),
                        claude or "not on PATH. Install Claude Code and log in with /login",
                        required=need_model))

    if settings.config_dir:
        folder = Path(settings.config_dir).expanduser()
        checks.append(Check("login folder", folder.is_dir(),
                            str(folder) if folder.is_dir() else
                            f"{folder} does not exist. Correct FABLE_CLAUDE_CONFIG_DIR",
                            required=need_model))

    if os.environ.get("ANTHROPIC_API_KEY"):
        checks.append(Check("ANTHROPIC_API_KEY", False,
                            "is set; it will be ignored (the agents use the CLI login)",
                            required=False))
    else:
        checks.append(Check("ANTHROPIC_API_KEY", True, "not set (the agents use the CLI login)",
                            required=False))

    checks.append(_fonts_check())
    checks.append(_disk_check(Path(settings.runs_dir)))
    if ping:
        checks.append(_ping_check(runtime, offline=offline))
    return checks


def mark(check: Check) -> str:
    """``ok``, ``FAIL`` (a required check failed) or ``warn``."""
    if check.ok:
        return "ok"
    return "FAIL" if check.required else "warn"


def format_checks(checks: list[Check]) -> str:
    """The checks as a plain ASCII table with one summary line."""
    width = max((len(check.name) for check in checks), default=0)
    lines = []
    for check in checks:
        detail = " ".join(str(check.detail).split())
        lines.append(f"  {mark(check):<4}  {check.name:<{width}}  {detail}".rstrip())
    failed = [check.name for check in checks if check.required and not check.ok]
    warned = sum(1 for check in checks if not check.required and not check.ok)
    if failed:
        summary = f"preflight: {len(failed)} required check(s) failed: " + ", ".join(failed)
    else:
        summary = "preflight: all required checks passed"
    if warned:
        summary += f"; {warned} warning(s)"
    lines.append(summary)
    return "\n".join(lines)


def passed(checks: list[Check]) -> bool:
    """True when every required check is ok."""
    return all(check.ok for check in checks if check.required)
