"""Command line for the Prime Intellect Model Factory pipeline (`math-to-manim-prime`).

Examples:
    math-to-manim-prime doctor
    math-to-manim-prime models
    math-to-manim-prime run "Explain Hopf fibration" --backend offline --render -q l
    math-to-manim-prime run "Explain Y(X) = -8*sqrt(2)*pi" --model deepseek/deepseek-v4-pro --render --runtime sandbox --eval --upload-traces
    math-to-manim-prime traces export --output runs/prime_factory_exports
    math-to-manim-prime traces upload runs/prime_factory_exports/prime_traces.jsonl
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import shutil
import subprocess
from pathlib import Path

import httpx

from prime import __version__
from prime.factory_bridge import (
    export_factory_dataset,
    mine_traces_to_repair_tasks,
    upload_prime_traces,
)
from prime.harness import PrimeHarness, default_runs_dir
from prime.models import MANIFEST_FILE, PrimeManifest, PrimeRequest
from prime.settings import (
    default_api_url,
    default_eval_model,
    default_inference_url,
    default_model,
    default_sandbox_image,
    has_prime_cli,
    resolve_prime_api_key,
    resolve_team_id,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="math-to-manim-prime",
        description="Prime Intellect Model Factory mathematical film, sandbox & RL pipeline.",
    )
    parser.add_argument("--version", action="version", version=f"math-to-manim-prime {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Plan, verify, codegen, render (local or Prime Sandbox), evaluate, and export traces")
    run.add_argument("prompt", help="Mathematical topic or film brief")
    run.add_argument(
        "--model",
        default=default_model(),
        help="Prime Inference model ID or deployed Model Factory checkpoint (<base>:<adapter>)",
    )
    run.add_argument(
        "--backend",
        default="auto",
        choices=["auto", "pinference", "prime-cli", "operator", "offline"],
        help="Execution backend (default: auto)",
    )
    run.add_argument("--workspace", help="Operator workspace containing 01_prime_plan.json & prime_scene.py")
    run.add_argument("--render", action="store_true", help="Render the validated ThreeDScene")
    run.add_argument(
        "--runtime",
        dest="render_runtime",
        default="local",
        choices=["local", "sandbox"],
        help="Render locally or inside an ephemeral Prime Sandboxes microVM (default: local)",
    )
    run.add_argument("--sandbox-image", default=default_sandbox_image(), help="Docker image for Prime Sandboxes runtime")
    run.add_argument("-q", "--quality", default="m", choices=["l", "m", "h", "p", "k"], help="Manim quality (default: m)")
    run.add_argument("--max-repairs", default=3, type=int, choices=range(6))
    run.add_argument("--temperature", default=0.2, type=float)
    run.add_argument("--max-tokens", default=16384, type=int)
    run.add_argument("--eval", dest="evaluate", action="store_true", help="Run /v1/evaluations text-state review")
    run.add_argument("--eval-model", default=default_eval_model(), help="Evaluation model on /v1/evaluations")
    run.add_argument("--no-export", dest="export_factory", action="store_false", help="Skip Model Factory export")
    run.add_argument("--factory-output-dir", help="Destination directory for Model Factory tasks & traces")
    run.add_argument("--upload-traces", action="store_true", help="Upload run traces via `prime traces upload`")
    run.add_argument("--publish", action="store_true", help="Publish MP4, GIF, contact sheet, and showcase docs")
    run.add_argument("--slug", help="Output slug for run directory and showcase")

    sub.add_parser("doctor", help="Check Prime CLI 0.32+, auth validity, Prime Inference, Sandboxes, Verifiers, and Manim")
    models_p = sub.add_parser("models", help="List available Prime Inference catalog models")
    models_p.add_argument("--limit", type=int, default=25)

    traces = sub.add_parser("traces", help="Export or upload Prime Traces JSONL")
    tr_sub = traces.add_subparsers(dest="traces_command", required=True)
    tr_exp = tr_sub.add_parser("export", help="Aggregate runs/prime into tasks.jsonl + prime_traces.jsonl")
    tr_exp.add_argument("--runs-dir", default=str(default_runs_dir()))
    tr_exp.add_argument("--output", required=True)

    tr_up = tr_sub.add_parser("upload", help="Upload a traces JSONL file via `prime --plain traces upload`")
    tr_up.add_argument("file")

    tr_mine = tr_sub.add_parser(
        "mine",
        help="Harvest low-scoring/failed runs/prime episodes into m2m-openai-math repair tasks",
    )
    tr_mine.add_argument("--runs-dir", default=str(default_runs_dir()))
    tr_mine.add_argument("--output", default="runs/prime_factory_exports/mined_repair_tasks.jsonl")
    tr_mine.add_argument("--threshold", type=float, default=0.80)
    tr_mine.add_argument("--split", default="train", choices=["train", "val", "test"])
    tr_mine.add_argument(
        "--merge-env",
        action="store_true",
        help="Idempotently append mined tasks into environments/m2m_openai_math/.../repair_tasks.jsonl",
    )
    tr_mine.add_argument(
        "--env-repair-jsonl",
        default="environments/m2m_openai_math/m2m_openai_math/data/repair_tasks.jsonl",
        help="Destination repair_tasks.jsonl when --merge-env is set",
    )

    runs = sub.add_parser("runs", help="List recent Prime silo runs")
    runs.add_argument("--limit", type=int, default=20)

    status = sub.add_parser("status", help="Inspect one Prime run manifest")
    status.add_argument("run_id")

    return parser


def _pkg_version(name: str) -> str | None:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _prime_cli_version() -> str | None:
    if not has_prime_cli():
        return None
    proc = subprocess.run(["prime", "--version"], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return None
    return proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else None


def _check_prime_auth_valid(key: str | None) -> tuple[bool, str | None]:
    if not key:
        return False, None
    try:
        resp = httpx.get(
            f"{default_api_url()}/user/whoami",
            headers={"Authorization": f"Bearer {key}"},
            timeout=8.0,
        )
        if resp.status_code == 200:
            data = (resp.json() or {}).get("data") or {}
            return True, data.get("slug") or data.get("name")
        return False, f"http_{resp.status_code}"
    except Exception:
        return False, "unreachable"


def _doctor() -> int:
    key, key_source = resolve_prime_api_key()
    auth_valid, auth_identity = _check_prime_auth_valid(key)
    checks = {
        "silo_version": __version__,
        "default_model": default_model(),
        "default_eval_model": default_eval_model(),
        "inference_url": default_inference_url(),
        "prime_cli": shutil.which("prime"),
        "prime_cli_version": _prime_cli_version(),
        "api_key_configured": bool(key),
        "api_key_source": key_source if key else None,
        "api_key_valid": auth_valid,
        "prime_authenticated_user": auth_identity if auth_valid else None,
        "team_id_configured": bool(resolve_team_id()),
        "verifiers_version": _pkg_version("verifiers"),
        "manim": shutil.which("manim"),
        "ffmpeg": shutil.which("ffmpeg"),
        "ffprobe": shutil.which("ffprobe"),
        "tesseract": shutil.which("tesseract"),
    }
    print(json.dumps(checks, indent=2))
    ready = bool(checks["prime_cli"] and checks["manim"] and checks["ffmpeg"])
    return 0 if ready else 1


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    runs_dir = default_runs_dir()

    if args.command == "doctor":
        return _doctor()

    if args.command == "models":
        resp = httpx.get(f"{default_inference_url()}/models", timeout=10.0)
        resp.raise_for_status()
        models = (resp.json().get("data") or [])[: args.limit]
        print(json.dumps([{"id": m.get("id"), "pricing": m.get("pricing")} for m in models], indent=2))
        return 0

    if args.command == "traces":
        if args.traces_command == "export":
            res = export_factory_dataset(Path(args.runs_dir), Path(args.output))
            print(json.dumps(res, indent=2))
            return 0
        if args.traces_command == "upload":
            res = upload_prime_traces(Path(args.file))
            print(json.dumps(res, indent=2))
            return 0
        if args.traces_command == "mine":
            res = mine_traces_to_repair_tasks(
                Path(args.runs_dir),
                Path(args.output),
                max_reward_threshold=args.threshold,
                split=args.split,
                merge_into=Path(args.env_repair_jsonl) if args.merge_env else None,
            )
            print(json.dumps(res, indent=2))
            return 0

    if args.command == "runs":
        if not runs_dir.is_dir():
            return 0
        items = sorted((p for p in runs_dir.iterdir() if (p / MANIFEST_FILE).is_file()), reverse=True)[: args.limit]
        rows = []
        for item in items:
            m = PrimeManifest.model_validate_json((item / MANIFEST_FILE).read_text(encoding="utf-8"))
            rows.append(
                {
                    "run_id": m.run_id,
                    "model": m.model,
                    "backend": m.backend,
                    "runtime": m.render_runtime,
                    "run": m.status.run,
                    "outcome": m.status.outcome,
                }
            )
        print(json.dumps(rows, indent=2))
        return 0

    if args.command == "status":
        mp = runs_dir / args.run_id / MANIFEST_FILE
        if not mp.is_file():
            print(json.dumps({"error": f"run not found: {args.run_id}"}))
            return 1
        print(mp.read_text(encoding="utf-8"))
        return 0

    if args.command == "run":
        req = PrimeRequest(
            prompt=args.prompt,
            model=args.model,
            backend=args.backend,
            workspace=args.workspace,
            render=args.render,
            render_runtime=args.render_runtime,
            sandbox_image=args.sandbox_image,
            quality=args.quality,
            max_repairs=args.max_repairs,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            evaluate=args.evaluate,
            eval_model=args.eval_model,
            export_factory=args.export_factory,
            factory_output_dir=args.factory_output_dir,
            upload_traces=args.upload_traces,
            publish=args.publish,
            slug=args.slug,
        )
        manifest_dict = PrimeHarness().run(req)
        print(json.dumps(manifest_dict, indent=2))
        return 0 if manifest_dict.get("status", {}).get("run") == "completed" else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
