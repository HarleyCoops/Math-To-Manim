"""Prime Intellect Model Factory pipeline harness (`src/prime/harness.py`)."""

from __future__ import annotations

import json
import re
import sys
import time
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from prime.backends import PrimeBackendError, PrimeInferenceBackend, select_backend
from prime.factory_bridge import (
    export_factory_dataset,
    upload_prime_traces,
    write_factory_artifacts,
    write_scene_spec,
)
from prime.models import (
    EVAL_FILE,
    MANIFEST_FILE,
    PLAN_FILE,
    SCENE_FILE,
    TOOL_LOG_FILE,
    VALIDATION_FILE,
    PrimeManifest,
    PrimePlan,
    PrimeRequest,
    ToolEvent,
    utc_now,
)
from prime.settings import resolve_prime_api_key
from prime.tools import check_scene, publish_film, render_scene_local, render_scene_sandbox


def _stderr_progress(msg: str) -> None:
    print(msg, file=sys.stderr)


def _slugify(text: str, max_len: int = 40) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (slug[:max_len].strip("-")) or "prime-film"


def default_repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def default_runs_dir() -> Path:
    return default_repo_root() / "runs" / "prime"


class PrimeHarness:
    """Orchestrates a complete Prime Intellect Model Factory Math-To-Manim run."""

    def __init__(
        self,
        *,
        runs_dir: Path | None = None,
        repo_root: Path | None = None,
        progress: Callable[[str], None] = _stderr_progress,
    ):
        self.repo_root = Path(repo_root) if repo_root else default_repo_root()
        self.runs_dir = Path(runs_dir) if runs_dir else (self.repo_root / "runs" / "prime")
        self.progress = progress

    def _write_manifest(self, run_dir: Path, manifest: PrimeManifest) -> None:
        manifest.status.updated_utc = utc_now()
        (run_dir / MANIFEST_FILE).write_text(manifest.model_dump_json(indent=2), encoding="utf-8")

    def _append_tool_events(self, run_dir: Path, manifest: PrimeManifest, events: list[ToolEvent]) -> None:
        if not events:
            return
        log_path = run_dir / TOOL_LOG_FILE
        with log_path.open("a", encoding="utf-8") as fh:
            for ev in events:
                fh.write(ev.model_dump_json() + "\n")
        manifest.tool_calls_count += len(events)

    def _maybe_evaluate_telemetry(
        self,
        run_dir: Path,
        plan: PrimePlan,
        validation: dict[str, Any],
        manifest: PrimeManifest,
        request: PrimeRequest,
    ) -> None:
        if not request.evaluate:
            return
        key, _ = resolve_prime_api_key()
        if not key:
            return
        state_summary = json.dumps(
            {
                "title": plan.title,
                "core_thesis": plan.core_thesis,
                "verification_status": plan.verification_status,
                "math_checks": [m.model_dump(mode="json") for m in plan.math_checks],
                "acts": [a.model_dump(mode="json") for a in plan.acts],
                "validation": validation,
                "duration_seconds": manifest.duration_seconds,
                "resolution": manifest.resolution,
            },
            indent=2,
        )
        try:
            eval_client = PrimeInferenceBackend(model=request.model, api_key=key)
            report = eval_client.evaluate_telemetry(state_summary, eval_model=request.eval_model)
            (run_dir / EVAL_FILE).write_text(report.model_dump_json(indent=2), encoding="utf-8")
            manifest.prime_eval = report
        except Exception as exc:  # noqa: BLE001
            self.progress(f"  [prime] advisory /v1/evaluations skipped: {exc}")

    def _export_factory(
        self,
        run_dir: Path,
        plan: PrimePlan,
        manifest: PrimeManifest,
        request: PrimeRequest,
        *,
        messages: list[dict[str, Any]],
        calls: list[dict[str, Any]],
        duration_ms: int,
    ) -> None:
        ep_path, traces_path = write_factory_artifacts(
            run_dir,
            plan=plan,
            manifest=manifest,
            messages=messages,
            calls=calls,
            duration_ms=duration_ms,
        )
        manifest.rl_episode_path = str(ep_path)
        manifest.prime_traces_path = str(traces_path)

        if request.export_factory:
            out_dir = (
                Path(request.factory_output_dir)
                if request.factory_output_dir
                else (self.repo_root / "runs" / "prime_factory_exports")
            )
            res = export_factory_dataset(self.runs_dir, out_dir)
            manifest.factory_exports["tasks"] = res["tasks_path"]
            manifest.factory_exports["traces"] = res["traces_path"]

        if request.upload_traces:
            receipt = upload_prime_traces(traces_path)
            manifest.factory_exports["uploaded_receipt"] = json.dumps(receipt)

    def run(self, request: PrimeRequest) -> dict[str, Any]:
        t_start = time.time()
        ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        slug = _slugify(request.slug or request.prompt)
        run_id = f"{ts}-{slug}"
        run_dir = self.runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "request.json").write_text(request.model_dump_json(indent=2), encoding="utf-8")

        manifest = PrimeManifest(
            run_id=run_id,
            model=request.model,
            backend=request.backend,
            render_runtime=request.render_runtime,
            prompt=request.prompt,
        )
        self._write_manifest(run_dir, manifest)

        try:
            workspace = Path(request.workspace) if request.workspace else None
            backend = select_backend(
                request.backend,
                model=request.model,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                workspace=workspace,
            )
            manifest.backend = backend.name
            manifest.status.stage = "prime-reason-and-codegen"
            self._write_manifest(run_dir, manifest)
            self.progress(f"  [prime:{backend.name}] generating ThreeDScene ({request.model})...")

            gen = backend.generate(request.prompt, slug=slug)
            plan = gen.plan
            source = gen.source
            if gen.usage:
                manifest.usage = dict(gen.usage)
            self._append_tool_events(run_dir, manifest, gen.tool_events)

            (run_dir / PLAN_FILE).write_text(plan.model_dump_json(indent=2), encoding="utf-8")
            write_scene_spec(run_dir, plan)
            (run_dir / SCENE_FILE).write_text(source, encoding="utf-8")
            manifest.scene_file = str(run_dir / SCENE_FILE)

            # Static check + repair loop
            manifest.status.stage = "validate"
            self._write_manifest(run_dir, manifest)
            validation = check_scene(source)
            repairs = 0
            while not validation["passed"] and repairs < request.max_repairs and hasattr(backend, "repair"):
                repairs += 1
                manifest.status.stage = f"repair-{repairs}"
                manifest.repairs = repairs
                self._write_manifest(run_dir, manifest)
                source, repair_events = backend.repair(source, validation["errors"])
                self._append_tool_events(run_dir, manifest, repair_events)
                (run_dir / SCENE_FILE).write_text(source, encoding="utf-8")
                validation = check_scene(source)

            (run_dir / VALIDATION_FILE).write_text(json.dumps(validation, indent=2), encoding="utf-8")
            if not validation["passed"]:
                manifest.status.run = "failed"
                manifest.status.outcome = "validation_failed"
                manifest.status.error = "; ".join(validation["errors"])
                self._write_manifest(run_dir, manifest)
                return json.loads(manifest.model_dump_json())

            scene_class = validation["scene_class"]
            manifest.scene_class = scene_class
            self.progress(f"  [prime] validated {scene_class} ({validation['line_count']} lines)")

            if not request.render:
                self._maybe_evaluate_telemetry(run_dir, plan, validation, manifest, request)
                manifest.status.run = "completed"
                manifest.status.stage = "done"
                manifest.status.outcome = "scene_ready"
                self._export_factory(
                    run_dir,
                    plan,
                    manifest,
                    request,
                    messages=gen.messages,
                    calls=gen.calls,
                    duration_ms=int((time.time() - t_start) * 1000),
                )
                self._write_manifest(run_dir, manifest)
                return json.loads(manifest.model_dump_json())

            # Render via local Manim or Prime Sandboxes microVM (with runtime render-repair loop)
            def _do_render() -> dict[str, Any]:
                if request.render_runtime == "sandbox":
                    return render_scene_sandbox(
                        run_dir,
                        scene_class,
                        quality=request.quality,
                        docker_image=request.sandbox_image,
                    )
                return render_scene_local(run_dir, scene_class, quality=request.quality)

            manifest.status.stage = f"render-{request.render_runtime}"
            self._write_manifest(run_dir, manifest)
            self.progress(f"  [prime] rendering {scene_class} (-q{request.quality}, runtime={request.render_runtime})...")
            render_res = _do_render()
            self._append_tool_events(
                run_dir,
                manifest,
                [
                    ToolEvent(
                        tool=f"render_scene_{request.render_runtime}",
                        ok=bool(render_res.get("ok")),
                        input={"scene_class": scene_class, "quality": request.quality},
                        output=render_res,
                    )
                ],
            )
            if render_res.get("sandbox_id"):
                manifest.sandbox_id = str(render_res["sandbox_id"])

            while not render_res.get("ok") and repairs < request.max_repairs and hasattr(backend, "repair"):
                repairs += 1
                manifest.status.stage = f"render-repair-{repairs}"
                manifest.repairs = repairs
                self._write_manifest(run_dir, manifest)
                self.progress(f"  [prime] render failed ({render_res.get('error')}); running repair {repairs}/{request.max_repairs}...")
                source, repair_events = backend.repair(
                    source,
                    [str(render_res.get("error", "manim render failed"))],
                    render_log_tail=str(render_res.get("log_tail") or ""),
                )
                self._append_tool_events(run_dir, manifest, repair_events)
                (run_dir / SCENE_FILE).write_text(source, encoding="utf-8")
                validation = check_scene(source)
                (run_dir / VALIDATION_FILE).write_text(json.dumps(validation, indent=2), encoding="utf-8")
                if not validation["passed"]:
                    continue
                scene_class = validation["scene_class"]
                manifest.scene_class = scene_class
                render_res = _do_render()
                self._append_tool_events(
                    run_dir,
                    manifest,
                    [
                        ToolEvent(
                            tool=f"render_scene_{request.render_runtime}",
                            ok=bool(render_res.get("ok")),
                            input={"scene_class": scene_class, "quality": request.quality, "repair": repairs},
                            output=render_res,
                        )
                    ],
                )
                if render_res.get("sandbox_id"):
                    manifest.sandbox_id = str(render_res["sandbox_id"])

            if not render_res.get("ok"):
                manifest.status.run = "failed"
                manifest.status.outcome = "render_failed"
                manifest.status.error = str(render_res.get("error", "render failed"))
                self._write_manifest(run_dir, manifest)
                return json.loads(manifest.model_dump_json())

            manifest.video_path = render_res.get("video_path")
            manifest.duration_seconds = render_res.get("duration_seconds")
            manifest.resolution = render_res.get("resolution")
            manifest.contact_sheet_path = render_res.get("contact_sheet_path")
            manifest.gif_path = render_res.get("gif_path")

            self._maybe_evaluate_telemetry(run_dir, plan, validation, manifest, request)

            manifest.status.run = "completed"
            manifest.status.stage = "done"
            manifest.status.outcome = "film_ready"

            if request.publish:
                pub = publish_film(run_dir, self.repo_root, slug, plan, manifest)
                manifest.published_assets = pub
                manifest.status.outcome = "film_published"

            self._export_factory(
                run_dir,
                plan,
                manifest,
                request,
                messages=gen.messages,
                calls=gen.calls,
                duration_ms=int((time.time() - t_start) * 1000),
            )
            self._write_manifest(run_dir, manifest)
            return json.loads(manifest.model_dump_json())

        except PrimeBackendError as exc:
            manifest.status.run = "failed"
            manifest.status.outcome = "pipeline_failed"
            manifest.status.error = str(exc)
            self._write_manifest(run_dir, manifest)
            return json.loads(manifest.model_dump_json())
        except Exception as exc:  # noqa: BLE001
            manifest.status.run = "failed"
            manifest.status.outcome = "pipeline_failed"
            manifest.status.error = f"{type(exc).__name__}: {exc}"
            self._write_manifest(run_dir, manifest)
            return json.loads(manifest.model_dump_json())
