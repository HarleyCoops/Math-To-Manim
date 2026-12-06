"""Static contract tests for the pinned Prime runtime container."""

from __future__ import annotations

from pathlib import Path

RUNTIME = Path(__file__).resolve().parents[1] / "runtime"


def test_runtime_dockerfile_and_ignore_contract() -> None:
    dockerfile = (RUNTIME / "Dockerfile").read_text(encoding="utf-8")
    ignore = (RUNTIME / ".dockerignore").read_text(encoding="utf-8")
    req = (RUNTIME / "requirements.lock").read_text(encoding="utf-8")

    assert "@sha256:" in dockerfile
    assert "USER renderer" in dockerfile
    assert "tesseract-ocr-eng" in dockerfile
    assert "ffmpeg" in dockerfile
    assert ignore.splitlines()[0].strip() == "*"
    assert "!Dockerfile" in ignore
    assert "!requirements.lock" in ignore
    assert "!smoke.py" in ignore
    assert "manim==0.19.2" in req
    assert "verifiers==0.2.1" in req
