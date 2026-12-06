"""Container health-check verifying Manim, FFmpeg, and Tesseract are operational."""

from __future__ import annotations

import shutil
import subprocess
import sys


def main() -> int:
    for binary in ("ffmpeg", "ffprobe", "tesseract"):
        if shutil.which(binary) is None:
            print(f"missing binary: {binary}", file=sys.stderr)
            return 1
    proc = subprocess.run([sys.executable, "-m", "manim", "--version"], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(f"manim check failed: {proc.stderr}", file=sys.stderr)
        return 1
    print(f"runtime OK: {proc.stdout.strip()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
