"""Preflight checks and the keep-awake helper. No model, no Manim, no network."""

from __future__ import annotations

import ctypes
import shutil
import subprocess
import sys
import threading
import time
import types
from pathlib import Path
from typing import Any

import pytest

from fable import keepawake, preflight
from fable.preflight import Check
from fable.settings import Settings

ALL_BINARIES = {"latex": "/usr/bin/latex", "dvisvgm": "/usr/bin/dvisvgm",
                "ffmpeg": "/usr/bin/ffmpeg", "ffprobe": "/usr/bin/ffprobe",
                "claude": "/usr/bin/claude"}


@pytest.fixture
def machine(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """A machine where every check passes. A test then breaks one thing."""
    state = types.SimpleNamespace(
        binaries=dict(ALL_BINARIES), modules={"manim", "claude_agent_sdk", "PIL"},
        manim=(True, "Manim Community v0.22.1"),
        fonts={"Consolas": Path("consola.ttf"), "Arial": Path("arial.ttf")},
        free_gb=50.0, settings=Settings(runs_dir=tmp_path / "runs" / "fable"))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setattr(preflight, "_which", lambda name: state.binaries.get(name))
    monkeypatch.setattr(preflight, "_has_module", lambda name: name in state.modules)
    monkeypatch.setattr(preflight, "_manim_version", lambda timeout=120.0: state.manim)
    monkeypatch.setattr(preflight, "_package_version", lambda name: "0.2.180")
    monkeypatch.setattr(shutil, "disk_usage", lambda path: types.SimpleNamespace(
        total=0, used=0, free=int(state.free_gb * 1024 ** 3)))

    def available_fonts() -> dict[str, Path]:
        if state.fonts is None:
            raise RuntimeError("no font folder")
        return state.fonts

    fonts = types.ModuleType("fable.tools.fonts")
    fonts.available_fonts = available_fonts
    monkeypatch.setitem(sys.modules, "fable.tools.fonts", fonts)
    return state


def by_name(checks: list[Check]) -> dict[str, Check]:
    return {check.name: check for check in checks}


def test_a_good_machine_passes_every_check(machine):
    checks = preflight.run_checks(machine.settings)
    assert [c.name for c in checks] == [
        "python", "manim", "latex", "dvisvgm", "ffmpeg", "ffprobe", "claude-agent-sdk",
        "claude CLI", "ANTHROPIC_API_KEY", "fonts", "disk"]
    assert all(c.ok for c in checks)
    assert preflight.passed(checks)
    found = by_name(checks)
    assert found["manim"].detail == "Manim Community v0.22.1"
    assert found["fonts"].detail.endswith("mono: Consolas")
    assert found["claude-agent-sdk"].detail == "0.2.180"
    assert "all required checks passed" in preflight.format_checks(checks)


@pytest.mark.parametrize("binary, name", [("latex", "latex"), ("ffmpeg", "ffmpeg"),
                                           ("ffprobe", "ffprobe"), ("claude", "claude CLI")])
def test_a_missing_required_binary_fails_the_preflight(machine, binary: str, name: str):
    del machine.binaries[binary]
    checks = preflight.run_checks(machine.settings)
    check = by_name(checks)[name]
    assert (check.ok, check.required) == (False, True)
    assert "not on PATH" in check.detail
    assert not preflight.passed(checks)


def test_missing_manim_fails_and_tells_what_to_install(machine):
    machine.manim = (False, 'Manim is not installed in this Python. Install it: '
                            'pip install -e ".[fable]"')
    checks = preflight.run_checks(machine.settings)
    assert not preflight.passed(checks)
    assert "FAIL  manim" in preflight.format_checks(checks)


def test_offline_does_not_need_the_sdk_the_cli_or_the_login(machine, tmp_path: Path):
    machine.modules.discard("claude_agent_sdk")
    del machine.binaries["claude"]
    settings = Settings(runs_dir=machine.settings.runs_dir, config_dir=str(tmp_path / "none"))
    online = preflight.run_checks(settings)
    assert not preflight.passed(online)
    assert {c.name for c in online if c.required and not c.ok} == {
        "claude-agent-sdk", "claude CLI", "login folder"}
    offline = preflight.run_checks(settings, offline=True)
    assert preflight.passed(offline)
    found = by_name(offline)
    for name in ("claude-agent-sdk", "claude CLI", "login folder"):
        assert (found[name].ok, found[name].required) == (False, False)
    assert 'pip install -e ".[fable]"' in found["claude-agent-sdk"].detail


def test_the_login_folder_is_checked_only_when_it_is_set(machine, tmp_path: Path):
    assert "login folder" not in by_name(preflight.run_checks(machine.settings))
    login = tmp_path / "login"
    login.mkdir()
    settings = Settings(runs_dir=machine.settings.runs_dir, config_dir=str(login))
    check = by_name(preflight.run_checks(settings))["login folder"]
    assert check.ok and check.detail == str(login)


def test_an_api_key_is_a_warning_that_does_not_stop_a_run(machine, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-not-a-real-key")
    checks = preflight.run_checks(machine.settings)
    check = by_name(checks)["ANTHROPIC_API_KEY"]
    assert (check.ok, check.required) == (False, False)
    assert "it will be ignored" in check.detail
    assert "sk-not-a-real-key" not in preflight.format_checks(checks)
    assert preflight.passed(checks)


def test_fonts_and_disk_are_warnings(machine):
    machine.fonts = {"Arial": Path("arial.ttf")}
    machine.free_gb = 0.5
    checks = preflight.run_checks(machine.settings)
    found = by_name(checks)
    assert (found["fonts"].ok, found["fonts"].required) == (False, False)
    assert "no mono font" in found["fonts"].detail
    assert (found["disk"].ok, found["disk"].required) == (False, False)
    assert "0.5 GB free" in found["disk"].detail
    assert preflight.passed(checks)
    text = preflight.format_checks(checks)
    assert "warn  fonts" in text and "2 warning(s)" in text


def test_a_font_list_that_fails_is_a_warning(machine):
    machine.fonts = None
    check = by_name(preflight.run_checks(machine.settings))["fonts"]
    assert (check.ok, check.required) == (False, False)
    assert "not available" in check.detail
    machine.modules.discard("PIL")
    check = by_name(preflight.run_checks(machine.settings))["fonts"]
    assert "Pillow is not installed" in check.detail


def test_the_mono_font_is_found_without_regard_to_case(machine):
    machine.fonts = {"dejavu sans mono": Path("DejaVuSansMono.ttf")}
    assert by_name(preflight.run_checks(machine.settings))["fonts"].ok


def test_ping_runs_only_when_it_is_asked_for(machine):
    calls: list[int] = []

    class Runtime:
        name = "claude-agent-sdk"

        def ping(self) -> tuple[bool, str]:
            calls.append(1)
            return True, "OK"

    assert "ping" not in by_name(preflight.run_checks(machine.settings, runtime=Runtime()))
    assert calls == []
    check = by_name(preflight.run_checks(machine.settings, ping=True, runtime=Runtime()))["ping"]
    assert (check.ok, check.required, check.detail) == (True, True, "OK")
    assert calls == [1]


def test_a_ping_that_fails_stops_the_preflight(machine):
    class NoLogin:
        name = "claude-agent-sdk"

        def ping(self) -> tuple[bool, str]:
            return False, "401 the login has expired\nmore lines"

    class Broken:
        name = "claude-agent-sdk"

        def ping(self) -> tuple[bool, str]:
            raise TimeoutError("no reply in 120 s")

    checks = preflight.run_checks(machine.settings, ping=True, runtime=NoLogin())
    check = by_name(checks)["ping"]
    assert not check.ok and check.detail.startswith("401 the login has expired.")
    assert "/login" in check.detail
    assert not preflight.passed(checks)
    check = by_name(preflight.run_checks(machine.settings, ping=True, runtime=Broken()))["ping"]
    assert not check.ok and "TimeoutError: no reply in 120 s" in check.detail
    check = by_name(preflight.run_checks(machine.settings, ping=True, runtime=None))["ping"]
    assert (check.ok, check.required) == (False, True)


def test_a_runtime_without_ping_is_a_warning(machine):
    runtime = types.SimpleNamespace(name="scripted")
    checks = preflight.run_checks(machine.settings, ping=True, runtime=runtime, offline=True)
    check = by_name(checks)["ping"]
    assert (check.ok, check.required) == (False, False)
    assert "'scripted' has no ping" in check.detail


def test_an_old_python_fails(machine, monkeypatch):
    monkeypatch.setattr(preflight, "MIN_PYTHON", (99, 0))
    check = by_name(preflight.run_checks(machine.settings))["python"]
    assert not check.ok and "Python 99.0 or newer is needed" in check.detail


def test_the_table_is_plain_ascii_with_the_four_words():
    checks = [Check("python", True, "3.13.1"),
              Check("manim", False, "not installed\nin this Python"),
              Check("disk", False, "1.0 GB free", required=False),
              Check("fonts", True, "12 families", required=False)]
    text = preflight.format_checks(checks)
    lines = text.splitlines()
    assert lines[0] == "  ok    python  3.13.1"
    assert lines[1] == "  FAIL  manim   not installed in this Python"
    assert lines[2] == "  warn  disk    1.0 GB free"
    assert lines[-1] == "preflight: 1 required check(s) failed: manim; 1 warning(s)"
    assert text.isascii() and "\x1b" not in text
    assert not preflight.passed(checks)
    assert preflight.passed([c for c in checks if c.name != "manim"])
    assert preflight.passed([])


def test_the_manim_probe_reads_the_version_from_a_child_process(monkeypatch):
    seen: list[list[str]] = []

    def fake_run(args: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        seen.append(args)
        assert kwargs.get("encoding") == "utf-8" and "shell" not in kwargs
        return subprocess.CompletedProcess(args, 0, "\nManim Community v0.22.1\n", "")

    monkeypatch.setattr(preflight, "_has_module", lambda name: True)
    monkeypatch.setattr(subprocess, "run", fake_run)
    assert preflight._manim_version() == (True, "Manim Community v0.22.1")
    assert seen == [[sys.executable, "-m", "manim", "--version"]]

    def broken(args: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        return subprocess.CompletedProcess(args, 1, "", "Traceback\nImportError: DLL load failed")

    monkeypatch.setattr(subprocess, "run", broken)
    ok, text = preflight._manim_version()
    assert not ok and "ImportError: DLL load failed" in text

    def slow(args: list[str], **kwargs: Any) -> subprocess.CompletedProcess:
        raise subprocess.TimeoutExpired(args, 120)

    monkeypatch.setattr(subprocess, "run", slow)
    assert preflight._manim_version()[0] is False
    monkeypatch.setattr(preflight, "_has_module", lambda name: False)
    ok, text = preflight._manim_version()
    assert not ok and 'pip install -e ".[fable]"' in text


def test_the_real_checks_run_on_this_machine(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    checks = preflight.run_checks(Settings(runs_dir=tmp_path / "runs"), offline=True)
    found = by_name(checks)
    assert found["python"].ok
    assert found["disk"].name == "disk" and "GB free" in found["disk"].detail
    assert isinstance(preflight.format_checks(checks), str)


# --------------------------------------------------------------------- #
# keep-awake                                                             #
# --------------------------------------------------------------------- #

class FakeKernel32:
    """Records each SetThreadExecutionState call and the thread that made it."""

    def __init__(self, refuse_away_mode: bool = False) -> None:
        self.calls: list[tuple[int, int]] = []
        self.refuse_away_mode = refuse_away_mode

    def SetThreadExecutionState(self, flags: int) -> int:  # noqa: N802 - the Windows name
        self.calls.append((flags, threading.get_ident()))
        if self.refuse_away_mode and flags & keepawake.ES_AWAYMODE_REQUIRED:
            return 0
        return keepawake.ES_CONTINUOUS


def _windows(monkeypatch: pytest.MonkeyPatch, kernel32: Any) -> None:
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(ctypes, "windll", types.SimpleNamespace(kernel32=kernel32),
                        raising=False)


def test_keep_awake_does_nothing_on_linux(monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    started = threading.active_count()
    with keepawake.keep_awake("test") as active:
        assert active is False
        assert threading.active_count() == started


def test_keep_awake_sets_renews_and_clears_the_windows_state(monkeypatch):
    kernel32 = FakeKernel32()
    _windows(monkeypatch, kernel32)
    monkeypatch.setattr(keepawake, "RENEW_SECONDS", 0.02)
    wanted = (keepawake.ES_CONTINUOUS | keepawake.ES_SYSTEM_REQUIRED
              | keepawake.ES_AWAYMODE_REQUIRED)
    with keepawake.keep_awake("render") as active:
        assert active is True
        deadline = time.time() + 5.0
        while len(kernel32.calls) < 3 and time.time() < deadline:
            time.sleep(0.01)
    flags = [call[0] for call in kernel32.calls]
    assert wanted == 0x80000041
    assert len(flags) >= 4
    assert set(flags[:-1]) == {wanted}
    assert flags[-1] == keepawake.ES_CONTINUOUS
    threads = {call[1] for call in kernel32.calls}
    assert len(threads) == 1 and threading.get_ident() not in threads
    count = len(kernel32.calls)
    time.sleep(0.08)
    assert len(kernel32.calls) == count  # the helper thread has ended


def test_keep_awake_falls_back_when_away_mode_is_refused(monkeypatch):
    kernel32 = FakeKernel32(refuse_away_mode=True)
    _windows(monkeypatch, kernel32)
    with keepawake.keep_awake() as active:
        assert active is True
    flags = [call[0] for call in kernel32.calls]
    assert flags[1] == keepawake.ES_CONTINUOUS | keepawake.ES_SYSTEM_REQUIRED
    assert flags[-1] == keepawake.ES_CONTINUOUS


def test_keep_awake_never_raises_when_windows_refuses(monkeypatch):
    class Broken:
        def SetThreadExecutionState(self, flags: int) -> int:  # noqa: N802
            raise OSError("access denied")

    _windows(monkeypatch, Broken())
    with keepawake.keep_awake() as active:
        assert active is False
    monkeypatch.setattr(ctypes, "windll", None, raising=False)
    with keepawake.keep_awake() as active:
        assert active is False


def test_an_error_in_the_block_passes_through_and_the_state_is_cleared(monkeypatch):
    kernel32 = FakeKernel32()
    _windows(monkeypatch, kernel32)
    with pytest.raises(ValueError, match="from the run"):
        with keepawake.keep_awake():
            raise ValueError("from the run")
    assert kernel32.calls[-1][0] == keepawake.ES_CONTINUOUS


def test_keep_awake_starts_and_stops_caffeinate_on_macos(monkeypatch):
    events: list[Any] = []

    class FakeProcess:
        def __init__(self, args: list[str], **kwargs: Any) -> None:
            events.append(args)

        def terminate(self) -> None:
            events.append("terminate")

        def wait(self, timeout: float | None = None) -> int:
            events.append("wait")
            return 0

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(keepawake.shutil, "which", lambda name: "/usr/bin/caffeinate")
    monkeypatch.setattr(keepawake.subprocess, "Popen", FakeProcess)
    with keepawake.keep_awake() as active:
        assert active is True
        assert events[0][:2] == ["/usr/bin/caffeinate", "-i"]
    assert events[1:] == ["terminate", "wait"]

    monkeypatch.setattr(keepawake.shutil, "which", lambda name: None)
    with keepawake.keep_awake() as active:
        assert active is False
