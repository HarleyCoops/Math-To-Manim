"""Linux CPU sandbox for the bounded Manim code edits in the GRPO experiment."""

import os
import shlex
import shutil
import sys
from pathlib import Path


def sandbox_path(folder: Path) -> str:
    """Give the trusted probe a manim launcher. Only the media mount is writable on the host."""
    if sys.platform != "linux" or sys.prefix == sys.base_prefix or os.geteuid() == 0:
        raise RuntimeError("Use a non-root Linux virtualenv with system Python")
    for binary in ("bwrap", "prlimit", "ffprobe", "ffmpeg"):
        if not shutil.which(binary, path="/usr/bin"):
            raise RuntimeError(f"Missing /usr/bin/{binary}")
    if not Path(sys.executable).resolve().is_relative_to("/usr"):
        raise RuntimeError("Create the venv with /usr/bin/python3")
    media = folder / "media"
    command = [
        "/usr/bin/prlimit",
        "--as=3221225472",
        "--fsize=67108864",
        "--core=0",
        "--",
        "/usr/bin/bwrap",
        "--unshare-user",
        "--unshare-all",
        "--disable-userns",
        "--new-session",
        "--die-with-parent",
        "--cap-drop",
        "ALL",
        "--clearenv",
        "--setenv",
        "PATH",
        "/venv/bin:/usr/bin",
        "--setenv",
        "HOME",
        "/tmp",
        "--setenv",
        "OPENBLAS_NUM_THREADS",
        "1",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/bin",
        "/bin",
        "--symlink",
        "usr/lib",
        "/lib",
        "--ro-bind",
        sys.prefix,
        "/venv",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
        "--ro-bind",
        str(folder / "scene.py"),
        "/work/scene.py",
        "--bind",
        str(media),
        str(media),
        "--chdir",
        "/work",
    ]
    for path in ("/etc/fonts", "/etc/texmf", "/var/lib/texmf", "/var/cache/fontconfig"):
        if Path(path).exists():
            command.extend(["--ro-bind", path, path])
    command.extend(["--", "/venv/bin/python", "-m", "manim"])
    launcher = folder / "bin" / "manim"
    launcher.parent.mkdir()
    launcher.write_text("#!/bin/sh\nexec " + shlex.join(command) + ' "$@"\n')
    launcher.chmod(0o700)
    # Never include a host Manim in this search path.
    for binary in ("ffprobe", "ffmpeg"):
        (launcher.parent / binary).symlink_to("/usr/bin/" + binary)
    return str(launcher.parent)
