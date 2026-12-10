"""The math-to-manim-fable command line.

    math-to-manim-fable preflight --ping
    math-to-manim-fable run --brief-file prompt.txt --attach paper.pdf
    math-to-manim-fable run "Explain why derivatives are slopes" --offline
    math-to-manim-fable status <run id>
    math-to-manim-fable resume <run id>
    math-to-manim-fable export-traces <run id> --out traces.jsonl

The prompt goes to the pipeline exactly as it is given. The settings come from
the environment (see :mod:`fable.settings`); a command-line flag wins over its
variable. The output is plain text without colour, so it is safe in a Windows
PowerShell window and in a log file.
"""

from __future__ import annotations

import argparse
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Callable

from fable import __version__, preflight
from fable.keepawake import keep_awake
from fable.runtime import RuntimeUnavailable
from fable.settings import QUALITIES, Settings, from_env

PROG = "math-to-manim-fable"
PHASES = ("claims", "math", "story", "look", "acts", "reviews", "render", "publish")

_OK_WORDS = {"ok", "done", "completed", "complete", "passed", "pass", "success"}
_FAIL_WORDS = {"failed", "fail", "error", "blocked", "block"}
_WARN_WORDS = {"running", "stopped", "partial", "interrupted", "warn", "warning", "fix"}


class _Usage(Exception):
    """A wrong command line. The text goes to the user; the exit code is 2."""


def _say(message: str = "") -> None:
    """One progress line. It is flushed, so a log file shows it at once."""
    print(message, flush=True)


def _error(message: str) -> None:
    print(f"error: {message}", file=sys.stderr, flush=True)


def _utf8_streams() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa: BLE001 - a stream that cannot change stays as it is
            pass


# --------------------------------------------------------------------- #
# arguments                                                              #
# --------------------------------------------------------------------- #

def _positive_float(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if value <= 0:
        raise argparse.ArgumentTypeError("the value must be more than 0")
    return value


def _positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number") from None
    if value < 1:
        raise argparse.ArgumentTypeError("the value must be 1 or more")
    return value


def _add_output_flags(parser: argparse.ArgumentParser) -> None:
    """The flags that ``run`` and ``resume`` share."""
    parser.add_argument("--workers", type=_positive_int, default=None,
                        help="acts written, reviewed and rendered at the same time "
                             "(default: FABLE_WORKERS or 3)")
    parser.add_argument("-q", "--quality", choices=list(QUALITIES), default=None,
                        help="final render quality: l, m, h (1080p) or k (4K) "
                             "(default: FABLE_QUALITY or h)")
    parser.add_argument("--fps", type=_positive_float, default=None,
                        help="final render frame rate (default: FABLE_FPS or 30)")
    parser.add_argument("--no-render", action="store_true",
                        help="do not make the final render")
    parser.add_argument("--no-review", action="store_true", help="do not run the reviews")
    parser.add_argument("--no-publish", action="store_true",
                        help="do not make the publish folder")
    parser.add_argument("--until", choices=list(PHASES), default=None, metavar="PHASE",
                        help="stop after this phase: " + ", ".join(PHASES))
    parser.add_argument("--offline", action="store_true",
                        help="no model calls: scripted agents check the plumbing")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROG,
        description="Make a 3D Manim film that explains one mathematical result.")
    parser.add_argument("--version", action="version", version=f"{PROG} {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run = sub.add_parser("run", help="make a film from a prompt")
    run.add_argument("prompt", nargs="?", default=None,
                     help="the prompt; it goes to the pipeline unchanged")
    run.add_argument("--brief-file", default=None, metavar="FILE",
                     help="read the prompt from this UTF-8 file, unchanged")
    run.add_argument("--attach", action="extend", nargs="+", default=None, metavar="FILE",
                     help="source files for the source reader (a paper, a Lean file)")
    run.add_argument("--seconds", type=_positive_float, default=None,
                     help="film budget in seconds (default: FABLE_SECONDS or 180)")
    run.add_argument("--acts", type=_positive_int, default=None,
                     help="largest number of acts (default: FABLE_ACTS or 6)")
    _add_output_flags(run)
    run.add_argument("--no-web", action="store_true",
                     help="the source reader gets no web tools")
    run.add_argument("--model", default=None,
                     help="model of every agent (default: FABLE_MODEL or claude-fable-5-2)")
    run.add_argument("--strict-layout", action="store_true",
                     help="layout problems refuse an act (default: they are advice)")
    run.set_defaults(func=_cmd_run)

    resume = sub.add_parser("resume", help="continue a run that stopped")
    resume.add_argument("run", help="run id, a unique start of a run id, or a run folder")
    _add_output_flags(resume)
    resume.set_defaults(func=_cmd_resume)

    status = sub.add_parser("status", help="show the phases and the acts of a run")
    status.add_argument("run", help="run id, a unique start of a run id, or a run folder")
    status.set_defaults(func=_cmd_status)

    check = sub.add_parser("preflight", help="check this machine before a run")
    check.add_argument("--ping", action="store_true",
                       help="make one small model call to check the login")
    check.set_defaults(func=_cmd_preflight)

    export = sub.add_parser("export-traces", help="write the trace of a run as flat JSONL rows")
    export.add_argument("run", help="run id, a unique start of a run id, or a run folder")
    export.add_argument("--out", default=None, metavar="FILE",
                        help="output file (default: <run folder>/trace/export.jsonl)")
    export.set_defaults(func=_cmd_export)
    return parser


def _read_prompt(args: argparse.Namespace) -> str:
    """The prompt, unchanged. A file is read as UTF-8; a byte-order mark is dropped."""
    if args.brief_file is not None:
        if args.prompt is not None:
            raise _Usage("give a prompt or --brief-file, not both")
        path = Path(args.brief_file).expanduser()
        try:
            prompt = path.read_text(encoding="utf-8-sig")
        except FileNotFoundError:
            raise _Usage(f"--brief-file: {path} does not exist") from None
        except UnicodeDecodeError:
            raise _Usage(f"--brief-file: {path} is not UTF-8 text. Save it as UTF-8") from None
        except OSError as exc:
            raise _Usage(f"--brief-file: {path} cannot be read ({exc})") from None
    else:
        prompt = args.prompt
    if prompt is None:
        raise _Usage("a prompt or --brief-file is required")
    if not prompt.strip():
        raise _Usage("the prompt is empty")
    return prompt


def _attachments(values: list[str] | None) -> list[Path]:
    paths = []
    for value in values or []:
        path = Path(value).expanduser()
        if not path.is_file():
            raise _Usage(f"--attach: {path} is not a file")
        paths.append(path.resolve())
    return paths


def _settings(args: argparse.Namespace) -> Settings:
    """Environment settings with the flags of this command on top."""
    try:
        return from_env(
            seconds=getattr(args, "seconds", None),
            acts=getattr(args, "acts", None),
            workers=getattr(args, "workers", None),
            quality=getattr(args, "quality", None),
            fps=getattr(args, "fps", None),
            model=getattr(args, "model", None),
            layout_gate="strict" if getattr(args, "strict_layout", False) else None,
            web=False if getattr(args, "no_web", False) else None,
        )
    except ValueError as exc:
        raise _Usage(str(exc)) from None


def _runtime(settings: Settings, *, offline: bool) -> Any:
    if offline:
        from fable.offline import offline_runtime

        return offline_runtime()
    from fable.sdk_runtime import SdkRuntime

    return SdkRuntime(model=settings.model, config_dir=settings.config_dir, trace=None)


def _find(settings: Settings, run: str) -> Path:
    from fable.showrunner import find_run

    try:
        return Path(find_run(settings, run))
    except (OSError, ValueError, LookupError) as exc:
        raise _Usage(str(exc) or f"no run matches {run!r}") from None


# --------------------------------------------------------------------- #
# run and resume                                                         #
# --------------------------------------------------------------------- #

def _preflight_gate(settings: Settings, *, offline: bool) -> bool:
    checks = preflight.run_checks(settings, offline=offline)
    _say("preflight")
    _say(preflight.format_checks(checks))
    if preflight.passed(checks):
        return True
    if offline:
        _say("offline: the run starts although a required check failed")
        return True
    _say("The run did not start. Correct the FAIL lines, then start it again.")
    return False


def _newest_run(settings: Settings, since: float) -> str | None:
    """The id of the run folder that was made after ``since``, if there is one."""
    try:
        folders = [p for p in Path(settings.runs_dir).iterdir()
                   if (p / "manifest.json").is_file() and p.stat().st_mtime >= since - 2.0]
    except OSError:
        return None
    if not folders:
        return None
    return max(folders, key=lambda p: p.stat().st_mtime).name


def _film_path(run_dir: Path, manifest: dict[str, Any]) -> Path | None:
    film = manifest.get("film")
    if not isinstance(film, dict) or not film.get("path"):
        return None
    path = Path(str(film["path"]))
    return path if path.is_absolute() else run_dir / path


def _report(run_dir: Path) -> int:
    """Print the end of a run. Returns the exit code."""
    from fable.showrunner import read_manifest

    _say("")
    _say(f"run folder: {run_dir}")
    try:
        manifest = read_manifest(run_dir)
    except (OSError, ValueError) as exc:
        _error(f"the manifest of the run cannot be read ({exc})")
        return 1
    status = str(manifest.get("status") or "unknown")
    outcome = manifest.get("outcome")
    film = _film_path(run_dir, manifest)
    _say(f"film: {film}" if film else "film: none")
    if (run_dir / "publish").is_dir():
        _say(f"publish folder: {run_dir / 'publish'}")
    run = manifest.get("run_id") or run_dir
    defects = manifest.get("known_defects") or []
    if defects:
        _say(f"known defects: {len(defects)} (see: {PROG} status {run})")
    _say(f"status: {status}" + (f" ({outcome})" if outcome else ""))
    if status != "completed":
        _say(f"Continue it: {PROG} resume {run}")
    return 0 if status == "completed" else 1


def _drive(settings: Settings, runtime: Any, work: Callable[[Any], Path],
           run_hint: str | None) -> int:
    """Run ``work(showrunner)`` with the PC kept awake, then print the result."""
    from fable.showrunner import Showrunner

    started = time.time()

    def hint() -> None:
        run = run_hint or _newest_run(settings, started)
        if run:
            _say(f"Continue it: {PROG} resume {run}")

    try:
        with keep_awake(PROG) as awake:
            _say("keep-awake: on (a closed laptop lid can still stop the run)" if awake
                 else "keep-awake: not available on this system")
            run_dir = Path(work(Showrunner(settings, runtime, log=_say)))
    except KeyboardInterrupt:
        _say("")
        _say("The run was stopped from the keyboard.")
        hint()
        return 130
    except RuntimeUnavailable as exc:
        _error(str(exc))
        hint()
        return 1
    except Exception:  # noqa: BLE001 - show the cause, then tell how to continue
        traceback.print_exc()
        sys.stderr.flush()
        _say("The run stopped with an error.")
        hint()
        return 1
    return _report(run_dir)


def _cmd_run(args: argparse.Namespace) -> int:
    prompt = _read_prompt(args)
    attachments = _attachments(args.attach)
    settings = _settings(args)
    if not _preflight_gate(settings, offline=args.offline):
        return 1
    runtime = _runtime(settings, offline=args.offline)
    from fable.showrunner import RunRequest

    request = RunRequest(prompt=prompt, attachments=attachments, render=not args.no_render,
                         review=not args.no_review, publish=not args.no_publish,
                         until=args.until)
    return _drive(settings, runtime, lambda runner: runner.start(request), None)


def _stored_prompt(run_dir: Path) -> str:
    try:
        return (run_dir / "prompt.txt").read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return ""


def _cmd_resume(args: argparse.Namespace) -> int:
    settings = _settings(args)
    run_dir = _find(settings, args.run)
    if not _preflight_gate(settings, offline=args.offline):
        return 1
    runtime = _runtime(settings, offline=args.offline)
    from fable.showrunner import RunRequest

    request = RunRequest(prompt=_stored_prompt(run_dir), render=not args.no_render,
                         review=not args.no_review, publish=not args.no_publish,
                         until=args.until)
    _say(f"resume: {run_dir}")
    return _drive(settings, runtime, lambda runner: runner.resume(run_dir, request),
                  run_dir.name)


# --------------------------------------------------------------------- #
# status                                                                 #
# --------------------------------------------------------------------- #

def _word_mark(word: Any) -> str:
    text = str(word or "").strip().lower()
    if text in _OK_WORDS:
        return "ok"
    if text in _FAIL_WORDS:
        return "FAIL"
    if text in _WARN_WORDS:
        return "warn"
    return "--"


def _act_mark(act: dict[str, Any]) -> str:
    if act.get("fallback"):
        return "warn"
    if act.get("ok") is True:
        return "ok"
    if act.get("ok") is False:
        return "FAIL"
    return "--"


def _clip(text: Any, limit: int) -> str:
    flat = " ".join(str(text if text is not None else "").split())
    return flat if len(flat) <= limit else flat[: limit - 3] + "..."


def _seconds(value: Any) -> str:
    try:
        return f"{float(value):.0f} s"
    except (TypeError, ValueError):
        return "--"


def _table(rows: list[list[str]]) -> list[str]:
    """Rows as aligned plain text. The last column is not padded."""
    if not rows:
        return []
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    lines = []
    for row in rows:
        cells = [cell.ljust(widths[i]) for i, cell in enumerate(row[:-1])] + [row[-1]]
        lines.append(("  " + "  ".join(cells)).rstrip())
    return lines


def format_status(run_dir: Path, manifest: dict[str, Any]) -> str:
    """The manifest as a compact plain-text table of phases and acts."""
    lines: list[str] = []
    status = str(manifest.get("status") or "unknown")
    outcome = manifest.get("outcome")
    head = [["run", str(manifest.get("run_id") or run_dir.name)],
            ["folder", str(run_dir)],
            ["status", f"{_word_mark(status)}  {status}" + (f" ({outcome})" if outcome else "")],
            ["model", f"{manifest.get('model') or '--'} on {manifest.get('runtime') or '--'}"]]
    budget = manifest.get("budget")
    if isinstance(budget, dict):
        head.append(["budget", f"{_seconds(budget.get('seconds'))}, "
                               f"{budget.get('acts', '--')} acts, {budget.get('fps', '--')} fps, "
                               f"quality {budget.get('quality', '--')}"])
    film = manifest.get("film")
    if isinstance(film, dict) and film.get("path"):
        facts = (f"{_seconds(film.get('seconds'))}, {film.get('width', '--')}x"
                 f"{film.get('height', '--')}, {film.get('fps', '--')} fps")
        head.append(["film", f"{_film_path(run_dir, manifest)} ({facts})"])
    else:
        head.append(["film", "none"])
    if manifest.get("error"):
        head.append(["error", _clip(manifest["error"], 160)])
    if manifest.get("cost_usd") is not None:
        try:
            head.append(["cost", f"{float(manifest['cost_usd']):.2f} USD, "
                                 "as the runtime reports it"])
        except (TypeError, ValueError):
            pass
    lines += [line[2:] for line in _table(head)]

    phases = manifest.get("phases") if isinstance(manifest.get("phases"), dict) else {}
    names = [name for name in PHASES if name in phases]
    names += [name for name in phases if name not in PHASES]
    rows = []
    for name in names:
        phase = phases.get(name) if isinstance(phases.get(name), dict) else {}
        word = str(phase.get("status") or "--")
        agent = phase.get("agent") if isinstance(phase.get("agent"), dict) else None
        who = "--"
        if agent:
            who = (f"{agent.get('agent', 'agent')}: {agent.get('attempts', 0)} attempt(s), "
                   f"{agent.get('turns', 0)} turn(s)")
            if agent.get("ok") is False:
                who += ", refused"
        rows.append([_word_mark(word), name, word, _seconds(phase.get("seconds")), who,
                     _clip(phase.get("detail"), 70)])
    lines += ["", "phases"]
    lines += _table(rows) or ["  no phase has started"]

    acts = [act for act in (manifest.get("acts") or []) if isinstance(act, dict)]
    rows = []
    for index, act in enumerate(acts, start=1):
        notes = [f"attempts {act.get('attempts', '--')}", f"review {act.get('review') or '--'}"]
        if act.get("held"):
            notes.append("held back")
        elif act.get("fallback"):
            notes.append("fallback act")
        if act.get("defects"):
            notes.append(f"{len(act['defects'])} defect(s)")
        rows.append([_act_mark(act), str(act.get("n") or index), _clip(act.get("title"), 40),
                     _seconds(act.get("seconds")), ", ".join(notes)])
    lines += ["", "acts"]
    lines += _table(rows) or ["  no act has been planned"]

    defects = [str(item) for item in (manifest.get("known_defects") or [])]
    if defects:
        lines += ["", "known defects"]
        lines += [f"  - {_clip(item, 110)}" for item in defects]
    return "\n".join(lines)


def _cmd_status(args: argparse.Namespace) -> int:
    from fable.showrunner import read_manifest

    run_dir = _find(_settings(args), args.run)
    _say(format_status(run_dir, read_manifest(run_dir)))
    return 0


# --------------------------------------------------------------------- #
# preflight and export-traces                                            #
# --------------------------------------------------------------------- #

def _cmd_preflight(args: argparse.Namespace) -> int:
    settings = _settings(args)
    runtime = None
    if args.ping:
        try:
            runtime = _runtime(settings, offline=False)
        except Exception as exc:  # noqa: BLE001 - the ping check then reports "no runtime"
            _say(f"the agent runtime did not load ({type(exc).__name__}: {exc})")
    _say(f"{PROG} preflight (model {settings.model})")
    checks = preflight.run_checks(settings, ping=args.ping, runtime=runtime)
    _say(preflight.format_checks(checks))
    return 0 if preflight.passed(checks) else 1


def _cmd_export(args: argparse.Namespace) -> int:
    from fable.trace import write_export

    run_dir = _find(_settings(args), args.run)
    out = Path(args.out).expanduser() if args.out else run_dir / "trace" / "export.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    count = write_export(run_dir, out)
    _say(f"{count} trace row(s) written to {out}")
    if not count:
        _say("The run has no trace events.")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run one command. Returns the exit code (0: done; 1: not done; 2: wrong command line)."""
    _utf8_streams()
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except _Usage as exc:
        _error(str(exc))
        return 2
    except KeyboardInterrupt:
        _say("")
        _say("Stopped from the keyboard.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
