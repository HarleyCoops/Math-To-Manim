"""Command line for the Gemini 4 Neon-first Math-To-Manim pipeline.

Examples:
    math-to-manim-neon doctor
    math-to-manim-neon run "Explain the Nov 2026 Riemann Hypothesis proof" --render -q m --audit --export-rl both --publish --slug riemann-hypothesis-2026
    math-to-manim-neon audit <run-id>
    math-to-manim-neon rl export --target hf --output runs/neon_rl_exports/hf
    math-to-manim-neon runs
    math-to-manim-neon status <run-id>
"""

from __future__ import annotations

import argparse
import importlib.metadata
import importlib.util
import json
import shutil
from pathlib import Path

from neon import __version__
from neon.backends import GenAINeonBackend
from neon.harness import NeonHarness, default_runs_dir
from neon.models import AUDIT_FILE, MANIFEST_FILE, PLAN_FILE, RL_EPISODE_FILE, NeonManifest, NeonPlan, NeonRequest
from neon.rl_bridge import build_rl_episode, export_hf_dataset, export_prime_tasks
from neon.settings import (
    VALID_SERVICE_TIERS,
    VALID_THINKING_LEVELS,
    default_backend,
    default_decision_model,
    default_max_output_tokens,
    default_model,
    default_service_tier,
    default_thinking_level,
    has_gemini_api_cli,
    resolve_api_key,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="math-to-manim-neon",
        description="Gemini 4 Neon-first single-CLI mathematical film & RL pipeline.",
    )
    parser.add_argument("--version", action="version", version=f"math-to-manim-neon {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Plan, verify, codegen, render, audit, export RL, and optionally publish a film")
    run.add_argument("prompt", help="Mathematical topic or film brief")
    run.add_argument("--model", default=default_model(), help="Gemini model ID (default: gemini-4-neon)")
    run.add_argument(
        "--backend",
        default=default_backend(),
        choices=["auto", "genai", "gemini-api", "antigravity", "operator"],
        help="Execution backend (default: auto)",
    )
    run.add_argument("--workspace", help="Operator workspace directory containing 01_neon_plan.json & neon_scene.py")
    run.add_argument("--render", action="store_true", help="Render the validated ThreeDScene with Manim")
    run.add_argument("-q", "--quality", default="m", choices=["l", "m", "h", "p", "k"], help="Manim quality (default: m = 720p30)")
    run.add_argument("--max-repairs", default=3, type=int, choices=range(6))
    run.add_argument("--publish", action="store_true", help="Publish MP4, GIF, contact sheet, and showcase docs")
    run.add_argument("--slug", help="Output slug for run folder and docs/assets/<slug>/")
    run.add_argument(
        "--thinking-level",
        default=default_thinking_level(),
        choices=list(VALID_THINKING_LEVELS),
        help="Gemini 4 Neon thinking level (default: high)",
    )
    run.add_argument("--thinking-budget", type=int, default=None, help="Deprecated legacy flag mapped to --thinking-level")
    run.add_argument(
        "--max-output-tokens",
        type=int,
        default=default_max_output_tokens(),
        help="1M unified window output cap (>=32768, >65536 enables long decode)",
    )
    run.add_argument(
        "--service-tier",
        default=default_service_tier(),
        choices=list(VALID_SERVICE_TIERS),
        help="Interactions API service tier",
    )
    run.add_argument("--stream", action="store_true", help="Stream step.delta events from Interactions API")
    run.add_argument("--background", action="store_true", help="Run long-decode background execution with polling")
    run.add_argument(
        "--server-tool",
        action="append",
        dest="server_tools",
        default=[],
        choices=["code_execution", "google_search", "url_context"],
        help="Enable built-in Gemini server tool(s) alongside verify_math & check_scene",
    )
    run.add_argument("--audit", action="store_true", help="Run Decisions API visual audit on contact sheet")
    run.add_argument(
        "--export-rl",
        default="none",
        choices=["none", "prime", "hf", "both"],
        help="Export completed run to Prime Intellect and/or Hugging Face RL silo",
    )
    run.add_argument("--rl-output-dir", help="Destination directory for exported RL artifacts")
    run.add_argument("--hf-repo-id", help="Target Hugging Face dataset repo (e.g. HarleyCooper/math-to-manim-neon-rl)")
    run.add_argument("--push-hf", action="store_true", help="Push exported HF RL bundle to Hugging Face Hub")

    audit = sub.add_parser("audit", help="Run Gemini Decisions API (gemini-decision-1) visual audit on a rendered run")
    audit.add_argument("run_id")
    audit.add_argument("--decision-model", default=default_decision_model())

    rl = sub.add_parser("rl", help="Export and inspect Neon RL episodes for Prime Intellect or Hugging Face")
    rl_sub = rl.add_subparsers(dest="rl_command", required=True)
    rl_export = rl_sub.add_parser("export", help="Export Neon runs to Prime and/or Hugging Face RL formats")
    rl_export.add_argument("--target", default="both", choices=["prime", "hf", "both"])
    rl_export.add_argument("--runs-dir", default=str(default_runs_dir()))
    rl_export.add_argument("--output", required=True, help="Output file (for prime) or directory (for hf / both)")
    rl_export.add_argument("--legacy-repair", action="store_true", help="Write legacy repair JSONL schema for Prime")
    rl_export.add_argument("--hf-repo-id", help="Hugging Face Dataset repo ID")
    rl_export.add_argument("--push-hf", action="store_true", help="Push exported HF dataset to Hugging Face Hub")

    rl_inspect = rl_sub.add_parser("inspect", help="Inspect or generate rl_episode.json for a Neon run")
    rl_inspect.add_argument("run_id")

    runs = sub.add_parser("runs", help="List recent Neon runs")
    runs.add_argument("--limit", type=int, default=20)

    status = sub.add_parser("status", help="Inspect one Neon run manifest")
    status.add_argument("run_id")

    sub.add_parser("doctor", help="Check Gemini 4 SDK, Interactions/Decisions APIs, RL silos, Manim, and FFmpeg")
    return parser


def _pkg_version(name: str) -> str | None:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _doctor() -> int:
    key, key_source = resolve_api_key()
    genai_ver = _pkg_version("google-genai")
    interactions_ok = False
    decisions_ok = False
    if importlib.util.find_spec("google.genai") is not None:
        try:
            from google import genai

            dummy_v1 = genai.Client(api_key="doctor-check")
            dummy_beta = genai.Client(api_key="doctor-check", http_options={"api_version": "v1beta"})
            interactions_ok = hasattr(dummy_v1, "interactions")
            decisions_ok = hasattr(dummy_beta, "decisions")
        except Exception:
            pass

    hf_user = None
    if importlib.util.find_spec("huggingface_hub") is not None:
        try:
            import huggingface_hub

            hf_user = huggingface_hub.whoami().get("name")
        except Exception:
            hf_user = None

    checks = {
        "model": default_model(),
        "decision_model": default_decision_model(),
        "thinking_level": default_thinking_level(),
        "google_genai_installed": importlib.util.find_spec("google.genai") is not None,
        "google_genai_version": genai_ver,
        "interactions_api_available": interactions_ok,
        "decisions_api_available": decisions_ok,
        "gemini_api_cli": has_gemini_api_cli(),
        "api_key_configured": bool(key),
        "api_key_source": key_source if key else None,
        "prime_cli": shutil.which("prime"),
        "hf_cli": shutil.which("hf"),
        "hf_authenticated_user": hf_user,
        "verifiers_version": _pkg_version("verifiers"),
        "openenv_version": _pkg_version("openenv"),
        "trl_version": _pkg_version("trl"),
        "trackio_version": _pkg_version("trackio"),
        "manim": shutil.which("manim"),
        "ffmpeg": shutil.which("ffmpeg"),
        "ffprobe": shutil.which("ffprobe"),
        "tesseract": shutil.which("tesseract"),
        "pdflatex": shutil.which("pdflatex"),
    }
    print(json.dumps(checks, indent=2))
    ready = bool(checks["manim"] and checks["ffmpeg"] and checks["interactions_api_available"])
    return 0 if ready else 1


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    runs_dir = default_runs_dir()

    if args.command == "doctor":
        return _doctor()

    if args.command == "runs":
        if not runs_dir.is_dir():
            return 0
        manifests = sorted(runs_dir.glob(f"*/{MANIFEST_FILE}"), reverse=True)[: max(1, args.limit)]
        for mf in manifests:
            data = json.loads(mf.read_text(encoding="utf-8"))
            st = data.get("status", {})
            print(f"{data.get('run_id')}\t{st.get('run')}/{st.get('outcome')}\t{data.get('model')}\t{data.get('prompt', '')[:60]}")
        return 0

    if args.command == "status":
        mf = runs_dir / args.run_id / MANIFEST_FILE
        if not mf.is_file():
            raise SystemExit(f"run not found: {args.run_id}")
        print(NeonManifest.model_validate_json(mf.read_text(encoding="utf-8")).model_dump_json(indent=2))
        return 0

    if args.command == "audit":
        run_dir = runs_dir / args.run_id
        mf = run_dir / MANIFEST_FILE
        pf = run_dir / PLAN_FILE
        if not mf.is_file() or not pf.is_file():
            raise SystemExit(f"run not found or missing plan: {args.run_id}")
        manifest = NeonManifest.model_validate_json(mf.read_text(encoding="utf-8"))
        plan = NeonPlan.model_validate_json(pf.read_text(encoding="utf-8"))
        sheet = Path(manifest.contact_sheet_path) if manifest.contact_sheet_path else (run_dir / "contact-sheet.png")
        backend = GenAINeonBackend(decision_model=args.decision_model)
        report = backend.audit_visuals(sheet, plan)
        (run_dir / AUDIT_FILE).write_text(report.model_dump_json(indent=2), encoding="utf-8")
        manifest.visual_audit = report
        mf.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
        print(report.model_dump_json(indent=2))
        return 0

    if args.command == "rl":
        if args.rl_command == "inspect":
            run_dir = runs_dir / args.run_id
            ep_path = run_dir / RL_EPISODE_FILE
            ep = build_rl_episode(run_dir) if not ep_path.is_file() else build_rl_episode(run_dir)
            print(ep.model_dump_json(indent=2))
            return 0
        out = Path(args.output)
        summary: dict[str, object] = {}
        if args.target == "prime":
            prime_path = out / "repair_tasks.jsonl" if out.suffix != ".jsonl" else out
            summary["prime"] = export_prime_tasks(
                Path(args.runs_dir),
                prime_path,
                legacy_repair_format=args.legacy_repair,
            )
        elif args.target == "hf":
            summary["hf"] = export_hf_dataset(
                Path(args.runs_dir),
                out,
                repo_id=args.hf_repo_id,
                push=args.push_hf,
            )
        else:
            summary["prime"] = export_prime_tasks(
                Path(args.runs_dir),
                out / "prime" / "tasks.jsonl",
                legacy_repair_format=args.legacy_repair,
            )
            summary["hf"] = export_hf_dataset(
                Path(args.runs_dir),
                out / "hf",
                repo_id=args.hf_repo_id,
                push=args.push_hf,
            )
        print(json.dumps(summary, indent=2))
        return 0

    req = NeonRequest(
        prompt=args.prompt,
        model=args.model,
        backend=args.backend,
        render=args.render,
        quality=args.quality,
        max_repairs=args.max_repairs,
        publish=args.publish,
        slug=args.slug,
        workspace=args.workspace,
        thinking_level=args.thinking_level,
        thinking_budget=args.thinking_budget,
        max_output_tokens=args.max_output_tokens,
        service_tier=args.service_tier,
        stream=args.stream,
        background=args.background,
        server_tools=args.server_tools,
        audit_visuals=args.audit,
        export_rl=args.export_rl,
        rl_output_dir=args.rl_output_dir,
        hf_repo_id=args.hf_repo_id,
        push_hf=args.push_hf,
    )
    result = NeonHarness(runs_dir=runs_dir).run(req)
    print(json.dumps(result, indent=2))
    return 0 if result.get("status", {}).get("run") == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
