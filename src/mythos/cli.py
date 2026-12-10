"""The math-to-manim-mythos command line.

    math-to-manim-mythos run "explain quantum field theory" --render -q m
    math-to-manim-mythos run "the heat equation" --offline
    math-to-manim-mythos run --resume <run id> --render -q h   # continue a run
    math-to-manim-mythos runs                # list on-disk runs
    math-to-manim-mythos doctor --ping       # preflight: config, auth, toolchain
    math-to-manim-mythos gif <run id>        # showcase GIF from a rendered run
    math-to-manim-mythos serve-api           # REST API on :8642
    math-to-manim-mythos serve-mcp           # Mythos MCP server on stdio

Configuration comes from the environment (or a local, gitignored .env); see
:mod:`mythos.settings` for every variable.
"""

from __future__ import annotations

import argparse
import json
import sys

from mythos import __version__
from mythos.settings import (
    DEFAULT_CODEGEN_TIMEOUT,
    DEFAULT_COMMAND,
    DEFAULT_FILM_ACTS,
    DEFAULT_FILM_SECONDS,
    DEFAULT_MODEL,
    DEFAULT_RENDER_TIMEOUT,
    DEFAULT_TIMEOUT,
    DEFAULT_WORKERS,
)


def _read_prompt(args: argparse.Namespace) -> str:
    if args.brief_file:
        if args.prompt:
            raise SystemExit("give a prompt or --brief-file, not both")
        # The brief goes into the chain exactly as written.
        with open(args.brief_file, encoding="utf-8") as handle:
            return handle.read()
    if not args.prompt:
        if getattr(args, "resume", None):
            return ""  # the prompt of the run that continues
        raise SystemExit("a prompt (or --brief-file, or --resume) is required")
    return args.prompt


def _cmd_run(args: argparse.Namespace) -> int:
    from mythos.charters import get_profile

    profile = get_profile(args.profile).name
    prompt = _read_prompt(args)
    fallbacks = (tuple(m.strip() for m in args.fallbacks.split(",") if m.strip())
                 if args.fallbacks is not None else None)
    options = dict(command=args.command, model=args.model, timeout=args.timeout,
                   render_timeout=args.render_timeout, offline=args.offline,
                   model_fallbacks=fallbacks)
    if profile == "motion":
        if args.resume:
            raise SystemExit("--resume is for the math profile")
        from pathlib import Path

        from mythos.motion import MotionHarness

        max_repairs = 4 if args.max_repairs is None else args.max_repairs
        manifest = MotionHarness(**options).run(
            prompt, render=args.render, quality=args.quality, max_repairs=max_repairs,
            task_id=args.task_id, run_dir=Path(args.out) if args.out else None)
        return 0 if manifest.get("motion_status") in {"passed", "scene_ready"} else 1
    from mythos.acts import FilmBudget
    from mythos.harness import MythosHarness

    from mythos.companions import parse_companions

    try:
        companions = parse_companions(args.companions)
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    harness = MythosHarness(
        **options, codegen=args.codegen, act_driver=args.act_driver,
        codegen_timeout=args.codegen_timeout, workers=args.workers, fps=args.fps,
        budget=FilmBudget(seconds=args.seconds, acts=args.acts))
    max_repairs = 3 if args.max_repairs is None else args.max_repairs
    from mythos.acts import CoderUnavailable
    from mythos.backends import BackendAuthError, BackendLimitError

    try:
        manifest = harness.run(prompt or None, render=args.render, quality=args.quality,
                               max_repairs=max_repairs, companions=companions,
                               resume=args.resume)
    except (BackendAuthError, BackendLimitError, CoderUnavailable) as exc:
        # The harness has logged the reason and the resume command.
        print(f"stopped: {exc}", file=sys.stderr)
        return 3
    return 1 if manifest.get("render_error") else 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    from mythos.doctor import run_doctor

    return run_doctor(command=args.command, model=args.model, ping=args.ping,
                      no_latex=args.no_latex)


def _cmd_gif(args: argparse.Namespace) -> int:
    from mythos.gifs import make_gif

    make_gif(args.target, args.output, fps=args.fps, width=args.width)
    return 0


def _cmd_runs(args: argparse.Namespace) -> int:
    from mythos.service import MythosService

    summaries = MythosService().list_runs(limit=args.limit)
    print(json.dumps(summaries, indent=2))
    return 0


def _cmd_serve_api(args: argparse.Namespace) -> int:
    try:
        import uvicorn
    except ImportError:
        print("The REST API requires the 'api' extra: pip install -e '.[api]'",
              file=sys.stderr)
        return 1
    uvicorn.run("mythos.api:app", host=args.host, port=args.port,
                reload=args.reload)
    return 0


def _cmd_serve_mcp(args: argparse.Namespace) -> int:
    from mythos.mcp_server import main as mcp_main

    mcp_main(transport=args.transport, port=args.port)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="math-to-manim-mythos",
        description="Ask a question -> get a freakin' movie.",
    )
    parser.add_argument("--version", action="version",
                        version=f"math-to-manim-mythos {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run = sub.add_parser("run", help="Run the Mythos 6-agent chain on a prompt")
    run.add_argument("prompt", nargs="?", default=None)
    run.add_argument("--brief-file", default=None,
                     help="read the prompt or brief from this file, unchanged")
    run.add_argument("--profile", default="math", choices=["math", "motion"],
                     help="prompt profile: math (explain an idea, default) or motion "
                          "(meet a motion-design brief)")
    run.add_argument("--task-id", default=None,
                     help="motion profile: task id recorded in the trace")
    run.add_argument("--out", default=None,
                     help="motion profile: run directory (default: a new one under runs/mythos)")
    run.add_argument("--render", action="store_true")
    run.add_argument("--resume", default=None, metavar="RUN_ID",
                     help="math profile: continue this run (id under runs/mythos, or a "
                          "path); finished stages, acts and rendered acts are reused")
    run.add_argument("--seconds", type=float, default=DEFAULT_FILM_SECONDS,
                     help="film budget: most seconds of film "
                          f"(default: M2M_FILM_SECONDS or {DEFAULT_FILM_SECONDS:g})")
    run.add_argument("--acts", type=int, default=DEFAULT_FILM_ACTS,
                     help=f"film budget: most acts (default: M2M_FILM_ACTS or {DEFAULT_FILM_ACTS})")
    run.add_argument("--workers", type=int, default=DEFAULT_WORKERS,
                     help="acts written and rendered at the same time "
                          f"(default: M2M_WORKERS or {DEFAULT_WORKERS})")
    run.add_argument("--codegen", default="acts", choices=["acts", "single"],
                     help="acts: one coder for each act (default); single: the old "
                          "one-call codegen")
    run.add_argument("--act-driver", default="auto", choices=["auto", "agent", "text"],
                     help="act coder: agent (Agent SDK session with render and frame "
                          "tools), text (one text call, harness-run draft), auto")
    run.add_argument("--codegen-timeout", type=float, default=DEFAULT_CODEGEN_TIMEOUT,
                     help="seconds for one act coder "
                          f"(default: M2M_CODEGEN_TIMEOUT or {DEFAULT_CODEGEN_TIMEOUT:g})")
    run.add_argument("--fps", type=float, default=None,
                     help="frame rate of the final render (default: the -q preset's)")
    run.add_argument("--companions", default="",
                     help="math profile: also write companions after the film, "
                          "comma-separated: paper (LaTeX), lean (Lean 4 + Mathlib)")
    run.add_argument("-q", "--quality", default="l", choices=list("lmhpk"))
    run.add_argument("--model", default=DEFAULT_MODEL)
    run.add_argument("--command", default=DEFAULT_COMMAND)
    run.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT)
    run.add_argument("--render-timeout", type=float, default=DEFAULT_RENDER_TIMEOUT,
                     help="render wall-clock budget in seconds, for one act "
                          "(default: M2M_RENDER_TIMEOUT or 1800)")
    run.add_argument("--fallbacks", default=None,
                     help="comma-separated Anthropic fallback models via the "
                          "same CLI login (default: M2M_MODEL_FALLBACKS or "
                          "claude-opus-5-5,claude-sonnet-5-5; '' disables)")
    run.add_argument("--offline", action="store_true")
    run.add_argument("--max-repairs", type=int, default=None,
                     help="repair attempts (default: 3 for math, 4 for motion; "
                          "motion is capped at 4)")
    run.set_defaults(func=_cmd_run)

    runs = sub.add_parser("runs", help="List on-disk runs, newest first")
    runs.add_argument("--limit", type=int, default=20)
    runs.set_defaults(func=_cmd_runs)

    doctor = sub.add_parser(
        "doctor", help="Preflight: configuration, backend auth, toolchain")
    doctor.add_argument("--command", default=DEFAULT_COMMAND)
    doctor.add_argument("--model", default=DEFAULT_MODEL)
    doctor.add_argument("--ping", action="store_true",
                        help="make one tiny model call to verify login")
    doctor.add_argument("--no-latex", action="store_true",
                        help="allow missing TeX tools for scenes that do not use LaTeX")
    doctor.set_defaults(func=_cmd_doctor)

    gif = sub.add_parser(
        "gif", help="Palette-optimized GIF from a run id or an .mp4 "
                    "(the showcase recipe)")
    gif.add_argument("target", help="run id under runs/mythos/ or a path "
                                    "to a rendered .mp4")
    gif.add_argument("-o", "--output", default=None,
                     help="output path (default: next to the source)")
    gif.add_argument("--fps", type=int, default=12)
    gif.add_argument("--width", type=int, default=640)
    gif.set_defaults(func=_cmd_gif)

    api = sub.add_parser("serve-api", help="Serve the REST API (FastAPI)")
    api.add_argument("--host", default="127.0.0.1")
    api.add_argument("--port", type=int, default=8642)
    api.add_argument("--reload", action="store_true")
    api.set_defaults(func=_cmd_serve_api)

    mcp = sub.add_parser(
        "serve-mcp",
        help="Serve the Mythos MCP server (Mythos chain on every tool)",
    )
    mcp.add_argument("--transport", default="stdio",
                     choices=["stdio", "streamable-http"])
    mcp.add_argument("--port", type=int, default=8643)
    mcp.set_defaults(func=_cmd_serve_mcp)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
