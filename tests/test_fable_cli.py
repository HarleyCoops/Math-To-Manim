"""The math-to-manim-fable command line, with fakes in place of the pipeline.

The showrunner, the offline runtime, the SDK runtime and the trace module are
written by other people. These tests put small fake modules into
``sys.modules`` that follow the interfaces of the build spec.
"""

from __future__ import annotations

import builtins
import json
import os
import subprocess
import sys
import types
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from fable import cli, preflight
from fable.runtime import RuntimeUnavailable

RUN_ID = "20261208-120000-explain-the-tower"

MANIFEST: dict[str, Any] = {
    "run_id": RUN_ID,
    "status": "completed",
    "outcome": "film made",
    "model": "claude-fable-5-2",
    "runtime": "claude-agent-sdk",
    "created": "2026-12-08T12:00:00Z",
    "updated": "2026-12-08T13:00:00Z",
    "budget": {"seconds": 180, "acts": 6, "fps": 30, "quality": "h"},
    "phases": {
        "claims": {"status": "done", "seconds": 41.2, "detail": "7 claims",
                   "agent": {"agent": "source-reader", "ok": True, "attempts": 1, "turns": 12}},
        "math": {"status": "failed", "seconds": 9.0, "detail": "film_numbers.py does not run",
                 "agent": {"agent": "math-director", "ok": False, "attempts": 3, "turns": 30}},
        "render": {"status": "pending", "seconds": None, "agent": None, "detail": ""},
    },
    "acts": [
        {"n": 1, "title": "A tower of twos", "seconds": 30, "ok": True, "fallback": False,
         "attempts": 1, "review": "pass", "defects": []},
        {"n": 2, "title": "Alpöge and the bound", "seconds": 25, "ok": True, "fallback": True,
         "attempts": 3, "review": "fix", "defects": ["the caption leaves the frame"]},
        {"n": 3, "title": "The proof", "seconds": 40, "ok": False, "fallback": False,
         "attempts": 2, "review": None, "defects": []},
    ],
    "film": {"path": "media/Tower.mp4", "seconds": 95.0, "width": 1920, "height": 1080,
             "fps": 30},
    "known_defects": ["act 2 is a fallback act"],
    "cost_usd": 12.5,
}


class Fakes:
    """What the fake pipeline saw."""

    def __init__(self) -> None:
        self.status = "completed"
        self.settings: Any = None
        self.runtime: Any = None
        self.request: Any = None
        self.resumed: Path | None = None
        self.started = 0
        self.awake: list[str] = []
        self.checks: list[preflight.Check] = [preflight.Check("python", True, "3.13.1")]
        self.check_calls: list[dict[str, Any]] = []
        self.sdk_kwargs: dict[str, Any] | None = None
        self.export: tuple[Path, Path] | None = None
        self.raise_in_start: BaseException | None = None


def _write_run(runs_dir: Path, status: str = "completed", prompt: str = "stored prompt") -> Path:
    run_dir = runs_dir / RUN_ID
    run_dir.mkdir(parents=True, exist_ok=True)
    manifest = dict(MANIFEST, status=status)
    (run_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    return run_dir


@pytest.fixture
def fakes(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Fakes:
    state = Fakes()
    for name in list(os.environ):
        if name.startswith("FABLE_") or name in {"CLAUDE_CONFIG_DIR", "ANTHROPIC_API_KEY"}:
            monkeypatch.delenv(name)
    monkeypatch.setenv("FABLE_RUNS_DIR", str(tmp_path / "runs"))

    showrunner = types.ModuleType("fable.showrunner")

    @dataclass
    class RunRequest:
        prompt: str
        attachments: list[Path] = field(default_factory=list)
        render: bool = True
        review: bool = True
        publish: bool = True
        until: str | None = None

    class Showrunner:
        def __init__(self, settings: Any, runtime: Any, *, log: Any = print) -> None:
            state.settings, state.runtime, self.log = settings, runtime, log

        def start(self, request: Any) -> Path:
            state.started += 1
            state.request = request
            self.log("claims: started")
            run_dir = _write_run(Path(state.settings.runs_dir), state.status, request.prompt)
            if state.raise_in_start is not None:
                raise state.raise_in_start
            return run_dir

        def resume(self, run_dir: Path, request: Any = None) -> Path:
            state.resumed, state.request = Path(run_dir), request
            self.log("acts: continue")
            return Path(run_dir)

    def read_manifest(run_dir: Path) -> dict[str, Any]:
        return json.loads((Path(run_dir) / "manifest.json").read_text(encoding="utf-8"))

    def find_run(settings: Any, run: str) -> Path:
        if Path(run).is_dir():
            return Path(run)
        root = Path(settings.runs_dir)
        found = [p for p in root.iterdir() if p.name.startswith(run)] if root.is_dir() else []
        if len(found) != 1:
            raise FileNotFoundError(f"no run matches {run!r}")
        return found[0]

    showrunner.RunRequest = RunRequest
    showrunner.Showrunner = Showrunner
    showrunner.read_manifest = read_manifest
    showrunner.find_run = find_run
    showrunner.new_run_id = lambda prompt: RUN_ID
    monkeypatch.setitem(sys.modules, "fable.showrunner", showrunner)

    offline = types.ModuleType("fable.offline")
    offline.offline_runtime = lambda: types.SimpleNamespace(name="scripted")
    monkeypatch.setitem(sys.modules, "fable.offline", offline)

    sdk = types.ModuleType("fable.sdk_runtime")

    class SdkRuntime:
        name = "claude-agent-sdk"

        def __init__(self, **kwargs: Any) -> None:
            state.sdk_kwargs = kwargs

        def ping(self, timeout: float = 120.0) -> tuple[bool, str]:
            return True, "OK"

    sdk.SdkRuntime = SdkRuntime
    monkeypatch.setitem(sys.modules, "fable.sdk_runtime", sdk)

    trace = types.ModuleType("fable.trace")

    def write_export(run_dir: Path, out: Path) -> int:
        state.export = (Path(run_dir), Path(out))
        Path(out).write_text("{}\n", encoding="utf-8")
        return 3

    trace.write_export = write_export
    monkeypatch.setitem(sys.modules, "fable.trace", trace)

    def run_checks(settings: Any, **kwargs: Any) -> list[preflight.Check]:
        state.check_calls.append(kwargs)
        return list(state.checks)

    monkeypatch.setattr(preflight, "run_checks", run_checks)

    from contextlib import contextmanager

    @contextmanager
    def keep_awake(reason: str = ""):
        state.awake.append(reason)
        yield True

    monkeypatch.setattr(cli, "keep_awake", keep_awake)
    return state


# --------------------------------------------------------------------- #
# run                                                                    #
# --------------------------------------------------------------------- #

def test_run_passes_the_prompt_verbatim_and_the_flags(fakes: Fakes, capsys, tmp_path: Path):
    prompt = "  Explain the tower.\n\nKeep the name Alpöge.  \n"
    code = cli.main(["run", prompt, "--seconds", "90", "--acts", "4", "--workers", "2",
                     "-q", "m", "--fps", "24", "--no-web", "--strict-layout",
                     "--model", "claude-fable-5-2", "--until", "render"])
    assert code == 0
    assert fakes.request.prompt == prompt
    assert fakes.request.attachments == []
    assert (fakes.request.render, fakes.request.review, fakes.request.publish) == (True,) * 3
    assert fakes.request.until == "render"
    settings = fakes.settings
    assert (settings.seconds, settings.acts, settings.workers) == (90.0, 4, 2)
    assert (settings.quality, settings.fps) == ("m", 24.0)
    assert settings.web is False
    assert settings.layout_gate == "strict"
    assert fakes.sdk_kwargs == {"model": "claude-fable-5-2", "config_dir": None, "trace": None}
    assert fakes.runtime.name == "claude-agent-sdk"
    assert fakes.awake == [cli.PROG]
    assert fakes.check_calls == [{"offline": False}]
    out = capsys.readouterr().out
    run_dir = tmp_path / "runs" / RUN_ID
    assert f"run folder: {run_dir}" in out
    assert f"film: {run_dir / 'media' / 'Tower.mp4'}" in out
    assert "status: completed" in out
    assert "claims: started" in out


def test_run_uses_the_defaults_of_the_settings(fakes: Fakes):
    assert cli.main(["run", "Explain it", "--no-render", "--no-review", "--no-publish"]) == 0
    settings = fakes.settings
    assert (settings.seconds, settings.acts, settings.workers) == (180.0, 6, 3)
    assert (settings.quality, settings.fps, settings.layout_gate) == ("h", 30.0, "advisory")
    assert settings.web is True
    assert (fakes.request.render, fakes.request.review, fakes.request.publish) == (False,) * 3
    assert fakes.request.until is None


def test_run_reads_the_brief_file_as_utf8_with_a_bom(fakes: Fakes, tmp_path: Path):
    text = "Explain ∀ n, f(n) ≤ 2^n.\nAuthors: Alpöge.\n"
    brief = tmp_path / "prompt.txt"
    brief.write_bytes(b"\xef\xbb\xbf" + text.encode("utf-8"))
    assert cli.main(["run", "--brief-file", str(brief)]) == 0
    assert fakes.request.prompt == text


@pytest.mark.parametrize("argv, words", [
    (["run"], "a prompt or --brief-file is required"),
    (["run", "   "], "the prompt is empty"),
    (["run", "a prompt", "--brief-file", "BRIEF"], "not both"),
    (["run", "--brief-file", "no-such-file.txt"], "does not exist"),
    (["run", "a prompt", "--attach", "no-such-file.pdf"], "is not a file"),
    (["run", "a prompt", "--model", "claude-opus-5-5"], "Fable models only"),
])
def test_run_refuses_a_wrong_command_line(fakes: Fakes, capsys, tmp_path: Path, argv, words):
    brief = tmp_path / "brief.txt"
    brief.write_text("a brief", encoding="utf-8")
    argv = [str(brief) if item == "BRIEF" else item for item in argv]
    assert cli.main(argv) == 2
    assert words in capsys.readouterr().err
    assert fakes.started == 0


def test_run_refuses_a_brief_file_that_is_not_utf8(fakes: Fakes, capsys, tmp_path: Path):
    brief = tmp_path / "latin1.txt"
    brief.write_bytes("Alpöge".encode("latin-1"))
    assert cli.main(["run", "--brief-file", str(brief)]) == 2
    assert "is not UTF-8 text" in capsys.readouterr().err


def test_run_gives_the_attachments_as_absolute_paths(fakes: Fakes, tmp_path: Path, monkeypatch):
    (tmp_path / "paper.pdf").write_bytes(b"%PDF-1.7")
    (tmp_path / "Tower.lean").write_text("theorem t : True := trivial", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    assert cli.main(["run", "Explain it", "--attach", "paper.pdf", "Tower.lean"]) == 0
    assert fakes.request.attachments == [(tmp_path / "paper.pdf").resolve(),
                                         (tmp_path / "Tower.lean").resolve()]


def test_run_does_not_start_when_a_required_check_fails(fakes: Fakes, capsys):
    fakes.checks = [preflight.Check("manim", False, "Manim is not installed")]
    assert cli.main(["run", "Explain it"]) == 1
    assert fakes.started == 0
    assert fakes.awake == []
    out = capsys.readouterr().out
    assert "FAIL" in out and "The run did not start" in out


def test_offline_run_starts_although_a_check_fails(fakes: Fakes, capsys):
    fakes.checks = [preflight.Check("manim", False, "Manim is not installed")]
    assert cli.main(["run", "Explain it", "--offline"]) == 0
    assert fakes.started == 1
    assert fakes.runtime.name == "scripted"
    assert fakes.sdk_kwargs is None
    assert fakes.check_calls == [{"offline": True}]
    assert "offline: the run starts" in capsys.readouterr().out


@pytest.mark.parametrize("status", ["failed", "stopped", "running"])
def test_exit_code_is_zero_only_for_a_completed_run(fakes: Fakes, capsys, status: str):
    fakes.status = status
    assert cli.main(["run", "Explain it"]) == 1
    out = capsys.readouterr().out
    assert f"status: {status}" in out
    assert f"Continue it: {cli.PROG} resume {RUN_ID}" in out


def test_a_stop_from_the_keyboard_tells_how_to_continue(fakes: Fakes, capsys):
    fakes.raise_in_start = KeyboardInterrupt()
    assert cli.main(["run", "Explain it"]) == 130
    assert f"Continue it: {cli.PROG} resume {RUN_ID}" in capsys.readouterr().out


def test_a_runtime_that_is_not_available_is_one_error_line(fakes: Fakes, capsys):
    fakes.raise_in_start = RuntimeUnavailable('install it: pip install -e ".[fable]"')
    assert cli.main(["run", "Explain it"]) == 1
    captured = capsys.readouterr()
    assert 'error: install it: pip install -e ".[fable]"' in captured.err
    assert "Traceback" not in captured.err


def test_a_crash_shows_the_cause_and_the_resume_line(fakes: Fakes, capsys):
    fakes.raise_in_start = ZeroDivisionError("boom")
    assert cli.main(["run", "Explain it"]) == 1
    captured = capsys.readouterr()
    assert "ZeroDivisionError: boom" in captured.err
    assert f"resume {RUN_ID}" in captured.out


def test_progress_lines_are_flushed(fakes: Fakes, monkeypatch):
    seen: list[bool] = []
    real_print = builtins.print

    def spy(*args: Any, **kwargs: Any) -> None:
        seen.append(bool(kwargs.get("flush")))
        real_print(*args, **kwargs)

    monkeypatch.setattr(builtins, "print", spy)
    assert cli.main(["run", "Explain it"]) == 0
    assert seen and all(seen)


# --------------------------------------------------------------------- #
# resume, status, preflight, export-traces                               #
# --------------------------------------------------------------------- #

def test_resume_finds_the_run_and_passes_the_flags(fakes: Fakes, capsys, tmp_path: Path):
    run_dir = _write_run(tmp_path / "runs", "stopped", "the first prompt\n")
    code = cli.main(["resume", "20261208-12", "--no-publish", "-q", "k", "--fps", "60",
                     "--workers", "5"])
    assert code == 1  # the fake manifest still says "stopped"
    assert fakes.resumed == run_dir
    assert fakes.request.prompt == "the first prompt\n"
    assert (fakes.request.render, fakes.request.review, fakes.request.publish) == (
        True, True, False)
    assert (fakes.settings.quality, fakes.settings.fps, fakes.settings.workers) == ("k", 60.0, 5)
    assert fakes.awake == [cli.PROG]
    assert "acts: continue" in capsys.readouterr().out


def test_resume_of_a_completed_run_returns_zero(fakes: Fakes, tmp_path: Path):
    run_dir = _write_run(tmp_path / "runs")
    assert cli.main(["resume", str(run_dir), "--offline"]) == 0
    assert fakes.runtime.name == "scripted"


def test_resume_of_an_unknown_run_is_a_usage_error(fakes: Fakes, capsys):
    assert cli.main(["resume", "no-such-run"]) == 2
    assert "no run matches" in capsys.readouterr().err
    assert fakes.resumed is None


def test_status_is_a_plain_table_of_phases_and_acts(fakes: Fakes, capsys, tmp_path: Path):
    _write_run(tmp_path / "runs")
    assert cli.main(["status", RUN_ID]) == 0
    out = capsys.readouterr().out
    assert "\x1b" not in out
    table = out.replace("Alpöge", "Alpoge")  # a title may hold any character
    assert table.isascii()
    lines = {line.split()[1]: line.split()[0] for line in out.splitlines()
             if line.startswith("  ") and len(line.split()) > 1}
    assert lines["claims"] == "ok"
    assert lines["math"] == "FAIL"
    assert lines["render"] == "--"
    assert lines["1"] == "ok" and lines["2"] == "warn" and lines["3"] == "FAIL"
    assert "source-reader: 1 attempt(s), 12 turn(s)" in out
    assert "math-director: 3 attempt(s), 30 turn(s), refused" in out
    assert "fallback act" in out and "1 defect(s)" in out
    assert "known defects" in out and "act 2 is a fallback act" in out
    assert "95 s, 1920x1080, 30 fps" in out
    assert "12.50 USD" in out


def test_status_of_an_empty_manifest_does_not_fail(tmp_path: Path):
    text = cli.format_status(tmp_path, {})
    assert "no phase has started" in text and "no act has been planned" in text
    assert text.isascii() or str(tmp_path) in text


def test_preflight_command_returns_one_when_a_required_check_fails(fakes: Fakes, capsys):
    fakes.checks = [preflight.Check("ffmpeg", False, "not on PATH"),
                    preflight.Check("disk", False, "1.0 GB free", required=False)]
    assert cli.main(["preflight"]) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out and "warn" in out
    assert fakes.check_calls == [{"ping": False, "runtime": None}]
    fakes.checks = [preflight.Check("disk", False, "1.0 GB free", required=False)]
    assert cli.main(["preflight"]) == 0


def test_preflight_ping_gives_the_sdk_runtime_to_the_checks(fakes: Fakes):
    assert cli.main(["preflight", "--ping"]) == 0
    (call,) = fakes.check_calls
    assert call["ping"] is True
    assert call["runtime"].name == "claude-agent-sdk"


def test_export_traces_writes_into_the_run_folder_by_default(fakes: Fakes, capsys,
                                                              tmp_path: Path):
    run_dir = _write_run(tmp_path / "runs")
    assert cli.main(["export-traces", RUN_ID]) == 0
    assert fakes.export == (run_dir, run_dir / "trace" / "export.jsonl")
    assert "3 trace row(s)" in capsys.readouterr().out
    out = tmp_path / "exports" / "rows.jsonl"
    assert cli.main(["export-traces", RUN_ID, "--out", str(out)]) == 0
    assert fakes.export == (run_dir, out)
    assert out.is_file()


def test_python_m_fable_is_the_same_command():
    src = Path(cli.__file__).resolve().parents[1]
    env = dict(os.environ, PYTHONPATH=str(src), PYTHONIOENCODING="utf-8")
    done = subprocess.run([sys.executable, "-m", "fable", "--version"], capture_output=True,
                          text=True, encoding="utf-8", env=env, timeout=120)
    assert done.returncode == 0
    assert done.stdout.startswith(cli.PROG)
