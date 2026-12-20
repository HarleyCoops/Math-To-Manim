"""Mythos harness: the 6-agent reasoning chain, driven through Claude.

The agent charters ship with the package in ``src/mythos/agents/*.md``. This
harness reads them and drives them headlessly through the configured model
backend (see :mod:`mythos.backends`).

Chain (:data:`mythos.stages.STAGES`):
    intent -> cartographer -> curriculum -> math-director
           -> cinematographer -> scene-composer
           -> acts: one coder for each act (write -> draft render -> look -> repair)
           -> assemble -> verify -> render each act -> join
           -> watch the film -> correct the acts with faults (:mod:`mythos.film_check`)
           -> [paper] -> [lean]            (companions, :mod:`mythos.companions`)

Each reasoning stage receives the user prompt, every earlier artifact and the
film budget, and must return one JSON object. The math director, the
cinematographer and the scene composer check their work with tools
(:mod:`mythos.stage_agent`); the other stage calls have none.
Codegen is done one act at a time (:mod:`mythos.acts`); an act coder is an
agent session with tools (:mod:`mythos.act_agent`) or, on a backend with no
agent runtime, one text call. Artifacts land in
``runs/mythos/<timestamp>-<slug>/`` (see :mod:`mythos.layout`). A run that
stops can continue: ``run --resume <run id>`` reuses each finished stage, act
and rendered act.

The pure pieces an operator may drive by hand are module functions:
``load_charter``, ``stage_prompt``, ``codegen_prompt``, ``repair_prompt``,
``check_scene`` and ``record_check`` (``scripts/operate_mythos_chain.py``).

Usage: ``math-to-manim-mythos run "explain quantum field theory" --render -q m``
       ``math-to-manim-mythos run --resume <run id> --render -q h``
"""

from __future__ import annotations

import json
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from mythos import acts as acts_mod
from mythos import backends
from mythos import film_render
from mythos.backends import BackendAuthError, BackendLimitError, is_claude_cli_command
from mythos import companions as companions_mod
from mythos.charter import CINEMATIC_CHARTER, JSON_CONTRACT, extract_json_object, extract_python_block
from mythos.companions import Companion
from mythos.layout import (
    SCENE_FILE,
    VALIDATION_FILE,
    validation_template,
    create_run_dir,
    read_manifest,
    write_json,
    write_manifest,
)
from mythos.lifecycle import enter_stage, mark_run_completed, mark_run_failed, refresh_outcome
from mythos.manifest_schema import manifest_template, migrate_manifest
from mythos.prereq_cache import PrerequisiteCache
from mythos.render import RenderEnvironmentError, render_scene_file
from mythos.scene_checks import find_scene_class, validate_manim_code_report, validation_from_report
from mythos.settings import (
    DEFAULT_CODEGEN_TIMEOUT,
    DEFAULT_COMMAND,
    DEFAULT_FILM_ACTS,
    DEFAULT_FILM_SECONDS,
    DEFAULT_MODEL,
    DEFAULT_RENDER_TIMEOUT,
    DEFAULT_TIMEOUT,
    DEFAULT_WORKERS,
    agent_config_dir,
    companion_build_timeout,
    default_runs_dir,
    lean_project_dir,
    model_fallbacks_from_env,
)
from mythos.stages import OFFLINE_SCENE, STAGES, Stage, offline_artifact, validate_stage_artifact

AGENT_DIR = Path(__file__).resolve().parent / "agents"
#: Stage artifact file name -> index of its stage in the chain.
STAGES_BY_FILE = {stage.artifact: index for index, stage in enumerate(STAGES)}

#: ``run_model(prompt, *, system_extra, command, model, timeout) -> str``
ModelRunner = Callable[..., str]
Logger = Callable[[str], None]


def log_to_stderr(message: str) -> None:
    print(f"  [mythos] {message}", file=sys.stderr, flush=True)


class StageValidationError(RuntimeError):
    """A reasoning stage returned a degenerate artifact twice in a row."""


@dataclass(frozen=True)
class RenderOutcome:
    exit_code: int
    output: str
    #: Missing render tool or timeout: model repair cannot help.
    blocked: bool


# ---------------------------------------------------------------------- #
# Pure chain steps                                                        #
# ---------------------------------------------------------------------- #

def load_charter(stage: Stage) -> str:
    """The stage's charter text, without its YAML front matter."""
    path = AGENT_DIR / stage.charter_file
    if not path.exists():
        raise FileNotFoundError(f"No charter {stage.charter_file!r} in {AGENT_DIR}")
    text = path.read_text(encoding="utf-8")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4 :]
    return text.strip()


def stage_prompt(stage: Stage, prior: dict, *, user_prompt: str | None = None,
                 earlier: dict[str, Any] | None = None, budget: str | None = None) -> str:
    """The exact prompt a reasoning stage receives (system extra: the Charter).

    ``prior`` is the artifact of the stage before this one. The old chain
    sent nothing else, so the user's own words and source text reached stage
    1 only and the scene composer never saw the mathematics. ``user_prompt``,
    ``earlier`` (every artifact before ``prior``, keyed by file name) and
    ``budget`` (the film budget, in words) are now part of each prompt.
    """
    parts = [load_charter(stage)]
    if budget:
        parts.append(budget)
    if user_prompt and "user_prompt" not in prior:
        parts.append("USER PROMPT (verbatim; source text in it is law: when the film "
                     "shows it, it shows it exactly):\n" + user_prompt)
    if earlier:
        parts.append("EARLIER ARTIFACTS (every stage before the input artifact, keyed by "
                     "file name):\n" + json.dumps(earlier, indent=1))
    parts.append("INPUT ARTIFACT JSON:\n" + json.dumps(prior, indent=2))
    return "\n\n".join(parts) + JSON_CONTRACT


def retry_prompt(base_prompt: str, problem: str) -> str:
    return (
        f"{base_prompt}\n\nPREVIOUS ATTEMPT REJECTED: your last artifact "
        f"was degenerate ({problem}). The input artifact above contains "
        "real material — mine it. Return a complete, richly populated "
        "JSON object this time, inside the film budget; empty lists and "
        "placeholder text are failures."
    )


def codegen_prompt(dossier: dict) -> str:
    """The prompt that turns the six stage artifacts into a Manim file."""
    return (
        "You are the Mythos scene composer's hands: write the film.\n"
        "Using the full dossier below (intent through scene spec), write ONE\n"
        "complete, runnable Manim Community Edition Python file that\n"
        "implements the shot list with the full Cinematic Charter — headlines\n"
        "before symbols, camera zooms into terms, plain-language captions,\n"
        "Mythos palette. The file must be self-contained (inline any helpers),\n"
        "import `from manim import *`, and define exactly one ThreeDScene\n"
        "subclass. Respond with exactly one fenced python block and nothing\n"
        "else.\n\nDOSSIER JSON:\n" + json.dumps(dossier, indent=2)
    )


def repair_prompt(code: str, failure: str) -> str:
    return (
        "The Manim scene below failed. Repair it surgically: preserve the\n"
        "cinematic structure, class name, and Charter rules; fix only what is\n"
        "broken. Manim CE APIs only. Respond with exactly one fenced\n"
        "python block containing the COMPLETE corrected file.\n\n"
        f"CURRENT FILE:\n{code}\n\n"
        f"FAILURE OUTPUT (tail):\n{failure[-8000:]}"
    )


def read_dossier(run_dir: Path) -> dict[str, Any]:
    """Every stage artifact present in ``run_dir``, keyed by file name."""
    return {
        stage.artifact: json.loads((run_dir / stage.artifact).read_text(encoding="utf-8"))
        for stage in STAGES if (run_dir / stage.artifact).exists()
    }


@dataclass(frozen=True)
class SceneCheck:
    """One static pass over a scene file: the verdict and its validation.json."""

    ok: bool
    failure: str | None
    validation: dict[str, Any]


def check_scene(code_path: Path, *, prompt: str | None = None) -> SceneCheck:
    """Static checks (AST, LaTeX fragments, charter and art-direction lint)."""
    source = code_path.read_text(encoding="utf-8")
    report = validate_manim_code_report(source, prompt=prompt)
    return SceneCheck(
        ok=report.valid,
        failure=None if report.valid else "; ".join(report.errors),
        validation=validation_from_report(report, source),
    )


def record_check(run_dir: Path, manifest: dict, check: SceneCheck) -> None:
    """Write ``validation.json`` and the manifest's static-check verdict."""
    write_json(run_dir / VALIDATION_FILE, check.validation)
    manifest["static_check"] = {
        "passed": check.ok,
        "detail": check.failure[:2000] if check.failure else None,
    }
    manifest.setdefault("status", {})["validation"] = "complete" if check.ok else "failed"


def new_manifest(run_dir: Path, *, prompt: str, model: str, command: str,
                 offline: bool) -> dict:
    """A fresh manifest plus the seeded ``validation.json``, both on disk."""
    manifest = manifest_template(
        run_id=run_dir.name, prompt=prompt, model=model, command=command,
        offline=offline, created_utc=datetime.now(timezone.utc).isoformat(),
    )
    write_json(run_dir / VALIDATION_FILE, validation_template())
    write_manifest(run_dir, manifest)
    return manifest


# ---------------------------------------------------------------------- #
# The harness                                                             #
# ---------------------------------------------------------------------- #

class MythosHarness:
    """Runs the full chain: six reasoning stages, codegen, verify, render, repair."""

    def __init__(
        self,
        *,
        command: str = DEFAULT_COMMAND,
        model: str = DEFAULT_MODEL,
        timeout: float = DEFAULT_TIMEOUT,
        render_timeout: float = DEFAULT_RENDER_TIMEOUT,
        offline: bool = False,
        runs_dir: Path | None = None,
        model_fallbacks: tuple[str, ...] | None = None,
        run_model: ModelRunner = backends.run_model,
        log: Logger = log_to_stderr,
        codegen: str = "acts",
        act_driver: str = "auto",
        codegen_timeout: float = DEFAULT_CODEGEN_TIMEOUT,
        workers: int = DEFAULT_WORKERS,
        budget: acts_mod.FilmBudget | None = None,
        fps: float | None = None,
        draft_renders: bool = True,
    ):
        if codegen not in {"acts", "single"}:
            raise ValueError(f"codegen must be 'acts' or 'single', not {codegen!r}")
        if act_driver not in {"auto", "agent", "text"}:
            raise ValueError(f"act_driver must be auto, agent or text, not {act_driver!r}")
        self.command = command
        self.model = model
        self.timeout = timeout
        self.render_timeout = render_timeout
        #: "acts": one coder for each act (default). "single": the old one-call codegen.
        self.codegen = codegen
        #: "agent": Agent SDK sessions with tools; "text": one text call for each act;
        #: "auto": agent on the Claude CLI backend when the SDK is installed, else text.
        self.act_driver = act_driver
        self.codegen_timeout = codegen_timeout
        self.workers = max(1, int(workers))
        self.budget = budget or acts_mod.FilmBudget(DEFAULT_FILM_SECONDS, DEFAULT_FILM_ACTS)
        #: Frame rate of the final render (None: the rate of the -q preset).
        self.fps = fps
        #: False: act coders are checked statically only (tests, no Manim).
        self.draft_renders = draft_renders
        self.spec_warning: str | None = None
        self.offline = offline
        self.runs_dir = Path(runs_dir) if runs_dir else default_runs_dir()
        self.model_fallbacks = (tuple(model_fallbacks)
                                if model_fallbacks is not None
                                else model_fallbacks_from_env())
        self.run_model = run_model
        self.log = log
        self.fallbacks_used: list[dict] = []

    # ------------------------------------------------------------------ #
    # Model plumbing                                                      #
    # ------------------------------------------------------------------ #

    def _model(self, prompt: str, *, system_extra: str | None = None,
               timeout: float | None = None) -> str:
        """One model call, with an Anthropic fallback ladder on the Claude CLI.

        Auth failures raise immediately (a broken login is broken for every
        model). Model-specific failures walk M2M_MODEL_FALLBACKS through the
        same CLI subscription login; the first model that answers becomes the
        baseline for the rest of the run and the switch is recorded in the
        manifest.
        """
        try:
            return self._call(prompt, system_extra, self.model, timeout)
        except (BackendAuthError, BackendLimitError):
            raise
        except RuntimeError as primary_exc:
            if not is_claude_cli_command(self.command):
                raise
            candidates = [m for m in self.model_fallbacks if m != self.model]
            if not candidates:
                raise
            last_exc: RuntimeError = primary_exc
            failed = self.model
            for fallback in candidates:
                reason = str(last_exc).splitlines()[0][:200]
                self.log(f"model {failed!r} failed ({reason}); falling back to {fallback!r}")
                try:
                    output = self._call(prompt, system_extra, fallback, timeout)
                except (BackendAuthError, BackendLimitError):
                    raise
                except RuntimeError as exc:
                    last_exc = exc
                    failed = fallback
                    continue
                self.fallbacks_used.append({
                    "from": self.model,
                    "to": fallback,
                    "reason": str(primary_exc).splitlines()[0][:300],
                })
                self.model = fallback  # sticky for the rest of the run
                return output
            tried = [self.model, *candidates]
            raise RuntimeError(
                "All Anthropic models failed via the Claude CLI "
                f"(tried, in order: {', '.join(tried)}). Last error:\n"
                f"{last_exc}"
            ) from last_exc

    def _call(self, prompt: str, system_extra: str | None, model: str,
              timeout: float | None = None) -> str:
        return self.run_model(prompt, system_extra=system_extra, command=self.command,
                              model=model, timeout=timeout or self.timeout)

    # ------------------------------------------------------------------ #
    # Run                                                                 #
    # ------------------------------------------------------------------ #

    def run(
        self,
        prompt: str | None = None,
        *,
        render: bool = False,
        quality: str = "l",
        max_repairs: int = 3,
        run_dir_callback: Callable[[str], None] | None = None,
        companions: tuple[Companion, ...] = (),
        resume: str | None = None,
    ) -> dict:
        """Run the chain. ``companions`` adds the paper and/or the Lean file
        (:func:`mythos.companions.parse_companions`) after the film.

        ``resume`` names a run directory under ``runs_dir`` (or a path). The
        run continues there: a stage whose artifact is on disk and healthy is
        not run again, an act that passed its checks is not written again, and
        a rendered act with unchanged code is not rendered again.
        """
        if resume:
            run_dir = Path(resume) if Path(resume).is_dir() else self.runs_dir / resume
            if not run_dir.is_dir():
                raise FileNotFoundError(f"no run directory to resume: {run_dir}")
            manifest = migrate_manifest(read_manifest(run_dir))
            prompt = prompt or manifest.get("prompt") or ""
            for stale in ("completed_utc", "render_error", "render_timed_out", "stopped"):
                manifest.pop(stale, None)
            manifest.setdefault("resumes", []).append(datetime.now(timezone.utc).isoformat())
        elif not prompt:
            raise ValueError("a prompt is required (or resume=<run id>)")
        prompt = (prompt or "").replace(chr(0xFEFF), "").strip()
        if not resume:
            run_dir = create_run_dir(self.runs_dir, prompt)
            manifest = new_manifest(run_dir, prompt=prompt, model=self.model,
                                    command=self.command, offline=self.offline)
        if run_dir_callback is not None:
            run_dir_callback(run_dir.name)
        enter_stage(manifest, STAGES[0].slug)
        self._save(run_dir, manifest)
        try:
            return self._run_chain(prompt, run_dir, manifest, render=render,
                                   quality=quality, max_repairs=max_repairs,
                                   companions=tuple(companions), resume=bool(resume))
        except BaseException as exc:
            # Without this record a crashed run is the same on disk as a run
            # in progress. status.stage keeps the step that failed.
            mark_run_failed(manifest, exc)
            if isinstance(exc, (BackendAuthError, BackendLimitError,
                                acts_mod.CoderUnavailable)):
                manifest["stopped"] = {"reason": str(exc)[:500],
                                       "resume": f"run --resume {run_dir.name}"}
                self.log(f"stopped, nothing is lost: {str(exc)[:300]}")
                self.log(f"continue with: math-to-manim-mythos run --resume {run_dir.name}")
            try:
                self._save(run_dir, manifest)
            except Exception:  # noqa: BLE001 - never mask the original error
                pass
            raise

    def _reusable_artifact(self, stage: Stage, run_dir: Path) -> dict | None:
        """A healthy stage artifact left by an earlier attempt of this run."""
        path = run_dir / stage.artifact
        if not path.is_file():
            return None
        try:
            artifact = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None
        if validate_stage_artifact(stage.slug, artifact) is not None:
            return None
        return artifact

    def _run_chain(self, prompt: str, run_dir: Path, manifest: dict, *,
                   render: bool, quality: str, max_repairs: int,
                   companions: tuple[Companion, ...] = (), resume: bool = False) -> dict:
        prereq_cache = PrerequisiteCache.for_runs_dir(self.runs_dir)
        recorded = {record.get("stage") for record in manifest["stages"]}

        artifact: dict = {"user_prompt": prompt}
        for index, stage in enumerate(STAGES):
            started = time.time()
            retried = False
            reused = self._reusable_artifact(stage, run_dir) if resume else None
            if reused is not None:
                artifact = reused
            elif self.offline:
                artifact = offline_artifact(stage, prompt, artifact)
            else:
                artifact, retried = self._run_stage(stage, artifact, run_dir, prompt=prompt)
            if reused is None:
                (run_dir / stage.artifact).write_text(
                    json.dumps(artifact, indent=2), encoding="utf-8")
                if stage.caches_prerequisites:
                    prereq_cache.ingest_knowledge_map(prompt, artifact)
            if reused is None or stage.slug not in recorded:
                stage_record = {"stage": stage.slug, "artifact": stage.artifact,
                                "seconds": round(time.time() - started, 2)}
                if retried:
                    stage_record["retried"] = True
                if reused is not None:
                    stage_record["reused"] = True
                manifest["stages"].append(stage_record)
            enter_stage(manifest, STAGES[index + 1].slug
                        if index + 1 < len(STAGES) else "codegen")
            self._save(run_dir, manifest)
            self.log(f"{stage.slug:<16} -> {stage.artifact}"
                     + (" (reused)" if reused is not None else ""))
        if self.spec_warning:
            manifest["budget_warning"] = self.spec_warning

        if self.offline or self.codegen == "single":
            code_path, scene_name = self._single_file_film(
                run_dir, prompt, artifact, manifest, render=render, quality=quality,
                max_repairs=max_repairs)
        else:
            code_path, scene_name = self._acts_film(
                run_dir, prompt, artifact, manifest, render=render, quality=quality,
                max_repairs=max_repairs)

        for companion in companions:
            enter_stage(manifest, companion.slug)
            self._save(run_dir, manifest)
            self._companion(run_dir, prompt, companion, manifest)

        manifest["scene_file"] = str(code_path)
        manifest["scene_name"] = scene_name
        manifest["completed_utc"] = datetime.now(timezone.utc).isoformat()
        mark_run_completed(manifest)
        self._save(run_dir, manifest)
        outcome = "render blocked" if manifest.get("render_error") else "run complete"
        self.log(f"{outcome} -> {run_dir}")
        return manifest

    # ------------------------------------------------------------------ #
    # Film, one file from one call (offline rehearsal and codegen="single") #
    # ------------------------------------------------------------------ #

    def _single_file_film(self, run_dir: Path, prompt: str, scene_spec: dict, manifest: dict,
                          *, render: bool, quality: str, max_repairs: int) -> tuple[Path, str]:
        code_path, scene_name = self._codegen(run_dir, prompt, scene_spec, manifest)
        check = check_scene(code_path, prompt=prompt)
        record_check(run_dir, manifest, check)

        if render:
            attempt = 0
            while True:
                failure = check.failure
                if check.ok:
                    enter_stage(manifest, "render")
                    self._save(run_dir, manifest)
                    outcome = self._render_and_record(
                        run_dir, manifest, code_path, scene_name, quality,
                        log_name=f"render_{attempt}.log", attempt=attempt)
                    self._save(run_dir, manifest)
                    if outcome.exit_code == 0 or outcome.blocked:
                        break
                    failure = outcome.output
                if attempt >= max_repairs or self.offline:
                    break
                attempt += 1
                self.log(f"repair attempt {attempt}")
                enter_stage(manifest, "repair")
                self._save(run_dir, manifest)
                code_path, scene_name = self._repair(
                    run_dir, code_path, failure or "unknown failure", attempt, manifest)
                check = check_scene(code_path, prompt=prompt)
                record_check(run_dir, manifest, check)
        return code_path, scene_name

    # ------------------------------------------------------------------ #
    # Film, act by act                                                    #
    # ------------------------------------------------------------------ #

    def _agent_config(self) -> Any:
        """Settings of the sessions with tools, or None: this backend or install has none."""
        if self.act_driver == "text" or not self.draft_renders:
            return None
        available = (is_claude_cli_command(self.command)
                     and self.run_model is backends.run_model)
        if available:
            from mythos import act_agent

            if act_agent.sdk_available():
                fallback = next((m for m in self.model_fallbacks if m != self.model), None)
                return act_agent.AgentConfig(
                    model=self.model, fallback_model=fallback,
                    config_dir=agent_config_dir(), session_timeout=self.codegen_timeout)
        if self.act_driver == "agent":
            raise RuntimeError(
                "act_driver='agent' needs the Claude CLI backend and the "
                "claude-agent-sdk package (pip install -e '.[studio]')")
        return None

    def _agent_runner(self) -> acts_mod.AgentRunner | None:
        """The tool-using act coder, when this backend and install have one."""
        config = self._agent_config()
        if config is None:
            return None
        from mythos import act_agent

        return act_agent.make_agent_runner(config)

    def _act_builder(self, run_dir: Path, plan: acts_mod.FilmPlan, prompt: str,
                     max_repairs: int, *, drafts: bool) -> acts_mod.ActBuilder:
        return acts_mod.ActBuilder(
            run_dir=run_dir, plan=plan, dossier=read_dossier(run_dir), prompt=prompt,
            text_model=lambda request, system: self._model(
                request, system_extra=system, timeout=self.codegen_timeout),
            agent_runner=self._agent_runner() if drafts else None,
            workers=self.workers, max_repairs=max_repairs,
            draft_timeout=self.render_timeout, render_drafts=drafts, log=self.log)

    def _acts_film(self, run_dir: Path, prompt: str, scene_spec: dict, manifest: dict, *,
                   render: bool, quality: str, max_repairs: int) -> tuple[Path, str]:
        started = time.time()
        plan = acts_mod.plan_film(scene_spec)
        self.log(f"film plan: {len(plan.acts)} acts, {plan.seconds:.0f} s "
                 f"({plan.scene_name})")
        builder = self._act_builder(run_dir, plan, prompt, max_repairs,
                                    drafts=self.draft_renders)
        try:
            records = builder.build()
        except RenderEnvironmentError as exc:
            # No Manim, TeX or ffmpeg here: the acts cannot be drafted. Write
            # them with static checks only; the render is recorded as blocked.
            manifest["render_error"] = exc.to_dict()
            self.log(exc.to_dict()["detail"])
            builder = self._act_builder(run_dir, plan, prompt, max_repairs, drafts=False)
            records = builder.build()
        failed = [record.act for record in records if not record.ok]
        if failed:
            raise RuntimeError(f"acts {failed} could not be built; see "
                               f"{run_dir / acts_mod.ACTS_DIR}")
        code_path, check = self._assemble(run_dir, plan, builder, prompt, manifest)
        manifest["acts"] = [record.to_dict() for record in records]
        manifest["film_plan"] = {"scene_name": plan.scene_name, "acts": len(plan.acts),
                                 "seconds": round(plan.seconds, 2)}
        manifest["stages"].append(
            {"stage": "codegen", "artifact": SCENE_FILE, "acts": len(plan.acts),
             "seconds": round(time.time() - started, 2)})
        enter_stage(manifest, "verify")
        self._save(run_dir, manifest)
        self.log(f"{'codegen':<16} -> {SCENE_FILE} ({plan.scene_name}, {len(plan.acts)} acts)")

        if render and check.ok and not manifest.get("render_error"):
            attempt = 0
            while True:
                enter_stage(manifest, "render")
                self._save(run_dir, manifest)
                outcome, broken = self._render_acts(
                    run_dir, manifest, plan, builder, quality, attempt=attempt)
                self._save(run_dir, manifest)
                if outcome.exit_code == 0 or outcome.blocked or not broken:
                    break
                if attempt >= max_repairs:
                    break
                attempt += 1
                self.log(f"repair attempt {attempt}: acts {[s.act for s in broken]}")
                enter_stage(manifest, "repair")
                self._save(run_dir, manifest)
                by_number = {act.n: act for act in plan.acts}
                for segment in broken:
                    record = builder.repair_act(by_number[segment.act], segment.output)
                    manifest["stages"].append({
                        "stage": f"repair_{attempt}", "artifact": f"act_{segment.act:02d}.py",
                        **({"fallback": True} if record.fallback else {})})
                code_path, check = self._assemble(run_dir, plan, builder, prompt, manifest)
                if not check.ok:
                    break
            if outcome.exit_code == 0:
                code_path = self._film_check(run_dir, prompt, manifest, plan, builder,
                                             quality, code_path)
        return code_path, plan.scene_name

    def _film_check(self, run_dir: Path, prompt: str, manifest: dict, plan: acts_mod.FilmPlan,
                    builder: acts_mod.ActBuilder, quality: str, code_path: Path) -> Path:
        """Watch the joined film, correct the acts with faults, join, watch once more.

        The film on disk is good at every point: a check that cannot run is
        recorded in ``manifest["film_check"]`` and the film stays.
        """
        config = self._agent_config()
        if config is None:
            return code_path
        from mythos import film_check

        film = run_dir / manifest["film"]["file"]
        if (manifest.get("film_check") or {}).get("film_sha256") == film_check.film_key(film):
            return code_path  # a resumed run whose film did not change
        rounds: list[dict] = []
        record: dict[str, Any] = {"status": "running", "rounds": rounds}
        manifest["film_check"] = record
        starts = film_check.act_starts(plan)
        by_number = {act.n: act for act in plan.acts}
        first_film = run_dir / film_check.CHECK_DIR / "before_correction.mp4"
        in_film = builder.snapshot()
        try:
            for attempt in (1, 2):
                enter_stage(manifest, "film-check")
                self._save(run_dir, manifest)
                started = time.time()
                report = film_check.watch_film(
                    film, plan, read_dossier(run_dir), prompt,
                    work=run_dir / film_check.CHECK_DIR / f"round_{attempt}", config=config)
                rounds.append(report)
                manifest["stages"].append({"stage": "film-check", "artifact": film.name,
                                           "seconds": round(time.time() - started, 2)})
                self.log(f"{'film-check':<16} -> {len(report['faults'])} faults")
                if not report["faults"] or attempt == 2:
                    break
                faulty = sorted({fault["act"] for fault in report["faults"]})

                def correct(n: int) -> acts_mod.ActRecord:
                    mine = [f for f in report["faults"] if f["act"] == n]
                    return builder.correct_act(
                        by_number[n], film_check.fault_text(mine, starts[n]))

                with ThreadPoolExecutor(max_workers=self.workers) as pool:
                    records = list(pool.map(correct, faulty))
                fixed = {r.act: r for r in records if r.ok}
                report["corrected_acts"] = sorted(fixed)
                if not fixed:
                    break
                code_path, check = self._assemble(run_dir, plan, builder, prompt, manifest)
                outcome = None
                if check.ok:
                    shutil.copy2(film, first_film)
                    outcome, _ = self._render_acts(run_dir, manifest, plan, builder, quality,
                                                   attempt=len(manifest.get("renders", [])))
                if outcome is None or outcome.exit_code != 0:
                    report["corrected_acts"] = []
                    report["note"] = "the corrected acts did not render; the first film stays"
                    builder.restore(in_film)
                    if first_film.is_file():
                        shutil.copy2(first_film, film)
                    code_path, _ = self._assemble(run_dir, plan, builder, prompt, manifest)
                    manifest.pop("render_error", None)
                    manifest.pop("render_timed_out", None)
                    manifest["status"]["render"] = "complete"
                    break
                in_film = builder.snapshot()
                manifest["acts"] = [fixed[a["act"]].to_dict() if a["act"] in fixed else a
                                    for a in manifest["acts"]]
            left = rounds[-1]["faults"]
            record["status"] = "faults_left" if left else "passed"
            record["film_sha256"] = film_check.film_key(film)
        except Exception as exc:  # noqa: BLE001 - the film is finished; never lose it here
            record["status"] = "not_finished"
            record["problem"] = f"{type(exc).__name__}: {str(exc)[:400]}"
            self.log(f"film check not finished: {record['problem']}")
            builder.restore(in_film)
            code_path, _ = self._assemble(run_dir, plan, builder, prompt, manifest)
        self._save(run_dir, manifest)
        return code_path

    def _assemble(self, run_dir: Path, plan: acts_mod.FilmPlan, builder: acts_mod.ActBuilder,
                  prompt: str, manifest: dict) -> tuple[Path, SceneCheck]:
        code_path = run_dir / SCENE_FILE
        code_path.write_text(
            acts_mod.assemble_scene(plan, builder.sources(), prompt=prompt), encoding="utf-8")
        check = check_scene(code_path, prompt=prompt)
        record_check(run_dir, manifest, check)
        return code_path, check

    def _render_acts(self, run_dir: Path, manifest: dict, plan: acts_mod.FilmPlan,
                     builder: acts_mod.ActBuilder, quality: str, *,
                     attempt: int) -> tuple[RenderOutcome, list[film_render.Segment]]:
        """Render every act in its own process, then join. Returns the acts that failed."""
        fps = self.fps or film_render.QUALITY_FPS[quality]
        self.log(f"rendering {plan.scene_name} -q{quality}: {len(plan.acts)} acts, "
                 f"{self.workers} at a time")
        manifest.pop("render_error", None)
        log_name = f"render_{attempt}.log"
        record: dict[str, Any] = {"attempt": attempt, "log": log_name}
        lines: list[str] = []
        broken: list[film_render.Segment] = []
        blocked = False
        try:
            segments = film_render.render_segments(
                run_dir, scene_file=SCENE_FILE, scene_name=plan.scene_name,
                acts=[act.n for act in plan.acts], quality=quality, fps=self.fps,
                timeout=self.render_timeout, workers=self.workers, keys=builder.keys(),
                log=self.log)
            for segment in segments:
                lines.append(f"act {segment.act:02d}: exit {segment.exit_code} "
                             f"{'(reused)' if segment.reused else f'{segment.seconds:.0f}s'}")
            broken = [segment for segment in segments if segment.exit_code != 0]
            record["acts"] = {str(segment.act): segment.exit_code for segment in segments}
            if any(segment.timed_out for segment in broken):
                # A timeout is a budget problem, not a code problem.
                manifest["render_timed_out"] = True
                blocked = True
            if broken:
                exit_code = broken[0].exit_code
                lines += [f"\n===== act {s.act:02d} =====\n{s.output[-6000:]}" for s in broken]
            else:
                film = run_dir / f"{plan.scene_name}.mp4"
                exit_code, join_output = film_render.join_segments(
                    [segment.video for segment in segments], film, fps=fps)
                lines.append(f"join: exit {exit_code}\n{join_output}")
                if exit_code == 0:
                    info = film_render.probe(film)
                    record["film"] = film.name
                    manifest["film"] = {"file": film.name, "seconds": info.duration_s,
                                        "width": info.width, "height": info.height,
                                        "fps": info.fps, "quality": quality}
                    self.log(f"film -> {film} ({info.duration_s:.1f} s)")
                else:
                    blocked = True
        except RenderEnvironmentError as exc:
            environment_error = exc.to_dict()
            exit_code = exc.exit_code
            lines.append(exc.output + "\n" + str(exc))
            record["error"] = environment_error
            manifest["render_error"] = environment_error
            self.log(environment_error["detail"])
            blocked = True
        output = "\n".join(lines)
        (run_dir / log_name).write_text(output, encoding="utf-8")
        record["exit_code"] = exit_code
        manifest.setdefault("renders", []).append(record)
        manifest.setdefault("status", {})["render"] = "complete" if exit_code == 0 else "failed"
        return RenderOutcome(exit_code, output, blocked), broken

    def render_workspace(
        self,
        run_dir: Path,
        scene_name: str,
        quality: str = "l",
    ) -> dict:
        """Render an already-initialized run directory and update its manifest."""
        run_dir = Path(run_dir)
        manifest = migrate_manifest(read_manifest(run_dir))
        outcome = self._render_and_record(
            run_dir, manifest, run_dir / SCENE_FILE, scene_name, quality,
            log_name=f"render_workspace_{len(manifest.get('renders', []))}.log")
        refresh_outcome(manifest)
        write_manifest(run_dir, manifest)
        return {"exit_code": outcome.exit_code, "output": outcome.output,
                "manifest": manifest}

    # ------------------------------------------------------------------ #
    # Stage execution with degenerate-output retry                        #
    # ------------------------------------------------------------------ #

    def _stage_problem(self, stage: Stage, artifact: dict, prompt: str | None) -> str | None:
        problem = validate_stage_artifact(stage.slug, artifact)
        if problem is None and stage is STAGES[-1] and self.codegen == "acts":
            problem = acts_mod.spec_problem(artifact, self.budget, prompt or "")
        return problem

    def _stage_reply(self, stage: Stage, prompt: str, run_dir: Path) -> str:
        """The stage's reply: a session with tools for the stages that have them."""
        from mythos import stage_agent

        if stage.slug not in stage_agent.STAGE_TOOLS:
            return self._model(prompt, system_extra=CINEMATIC_CHARTER)
        config = self._agent_config()
        if config is not None:
            try:
                reply = stage_agent.run_stage_agent(
                    stage.slug, prompt, system=CINEMATIC_CHARTER,
                    work=run_dir / "stages" / stage.slug, config=config)
                extract_json_object(reply)
                return reply
            except (BackendAuthError, BackendLimitError):
                raise
            except Exception as exc:  # noqa: BLE001 - the text call is the fallback
                self.log(f"{stage.slug}: session with tools failed ({type(exc).__name__}: "
                         f"{str(exc)[:200]}); using one text call")
        return self._model(f"{prompt}\n\n{stage_agent.NO_TOOLS_NOTE}",
                           system_extra=CINEMATIC_CHARTER)

    def _run_stage(self, stage: Stage, prior: dict, run_dir: Path, *,
                   prompt: str | None = None) -> tuple[dict, bool]:
        """Run one reasoning stage; retry once if the artifact is degenerate
        or (scene composer) outside the film budget."""
        earlier = {name: artifact for name, artifact in read_dossier(run_dir).items()
                   if STAGES_BY_FILE[name] < STAGES.index(stage) - 1}
        base_prompt = stage_prompt(stage, prior, user_prompt=prompt, earlier=earlier,
                                   budget=self.budget.text())
        raw = self._stage_reply(stage, base_prompt, run_dir)
        (run_dir / f"{stage.stem}.raw.txt").write_text(raw, encoding="utf-8")
        artifact = extract_json_object(raw)
        problem = self._stage_problem(stage, artifact, prompt)
        if problem is None:
            return artifact, False

        self.log(f"{stage.slug}: degenerate output ({problem}); retrying")
        raw = self._stage_reply(stage, retry_prompt(base_prompt, problem), run_dir)
        (run_dir / f"{stage.stem}.retry.raw.txt").write_text(raw, encoding="utf-8")
        artifact = extract_json_object(raw)
        problem = validate_stage_artifact(stage.slug, artifact)
        if problem is None:
            # Outside the budget twice: film it (acts scale) and say so in the manifest.
            self.spec_warning = self._stage_problem(stage, artifact, prompt)
        if problem is not None:
            raise StageValidationError(
                f"Stage {stage.slug!r} returned a degenerate artifact twice "
                f"({problem}). Aborting instead of filming an empty story. "
                f"Inspect {run_dir / stage.artifact} and the .raw.txt traces."
            )
        return artifact, True

    # ------------------------------------------------------------------ #
    # Codegen / render / repair                                           #
    # ------------------------------------------------------------------ #

    def _codegen(self, run_dir: Path, prompt: str, scene_spec: dict,
                 manifest: dict) -> tuple[Path, str]:
        started = time.time()
        if self.offline:
            code = OFFLINE_SCENE
        else:
            raw = self._model(codegen_prompt(read_dossier(run_dir)),
                              system_extra=CINEMATIC_CHARTER)
            (run_dir / "07_codegen.raw.txt").write_text(raw, encoding="utf-8")
            code = extract_python_block(raw)
        code_path = run_dir / SCENE_FILE
        code_path.write_text(code, encoding="utf-8")
        scene_name = find_scene_class(code)
        manifest["stages"].append(
            {"stage": "codegen", "artifact": SCENE_FILE,
             "seconds": round(time.time() - started, 2)})
        enter_stage(manifest, "verify")
        self._save(run_dir, manifest)
        self.log(f"{'codegen':<16} -> {SCENE_FILE} ({scene_name})")
        return code_path, scene_name

    def _render_and_record(self, run_dir: Path, manifest: dict, code_path: Path,
                           scene_name: str, quality: str, *, log_name: str,
                           attempt: int | None = None) -> RenderOutcome:
        """One render; the log file, render record and status land in the manifest.

        The caller persists the manifest.
        """
        self.log(f"rendering {scene_name} -q{quality} in {run_dir}")
        manifest.pop("render_error", None)
        environment_error = None
        timed_out = False
        try:
            result = render_scene_file(
                run_dir, scene_file=code_path, scene_name=scene_name,
                quality=quality, timeout=self.render_timeout)
            exit_code, output, timed_out = result.exit_code, result.output, result.timed_out
        except RenderEnvironmentError as exc:
            environment_error = exc.to_dict()
            exit_code, output = exc.exit_code, exc.output + "\n" + str(exc)
        (run_dir / log_name).write_text(output, encoding="utf-8")
        record: dict[str, Any] = {"exit_code": exit_code, "log": log_name}
        if attempt is not None:
            record = {"attempt": attempt, **record}
        if environment_error:
            record["error"] = environment_error
            manifest["render_error"] = environment_error
            self.log(environment_error["detail"])
        if timed_out:
            # A timeout is a budget problem, not a code problem — don't burn
            # model-repair attempts on it.
            manifest["render_timed_out"] = True
        manifest.setdefault("renders", []).append(record)
        manifest.setdefault("status", {})["render"] = "complete" if exit_code == 0 else "failed"
        return RenderOutcome(exit_code, output, bool(environment_error) or timed_out)

    def _repair(self, run_dir: Path, code_path: Path, failure: str,
                attempt: int, manifest: dict) -> tuple[Path, str]:
        raw = self._model(repair_prompt(code_path.read_text(encoding="utf-8"), failure),
                          system_extra=CINEMATIC_CHARTER)
        (run_dir / f"repair_{attempt}.raw.txt").write_text(raw, encoding="utf-8")
        code = extract_python_block(raw)
        code_path.write_text(code, encoding="utf-8")
        manifest["stages"].append({"stage": f"repair_{attempt}",
                                   "artifact": code_path.name})
        enter_stage(manifest, "verify")
        self._save(run_dir, manifest)
        return code_path, find_scene_class(code)

    # ------------------------------------------------------------------ #
    # Companions: the paper and the Lean file                             #
    # ------------------------------------------------------------------ #

    def _companion(self, run_dir: Path, prompt: str, companion: Companion,
                   manifest: dict) -> dict:
        """Write one companion, check it, and allow one repair.

        A companion that still fails is recorded as failed in
        ``manifest["companions"]``; it does not fail the run or the film.
        """
        started = time.time()
        path = run_dir / companion.artifact
        if self.offline:
            path.write_text(companion.offline_text, encoding="utf-8")
        else:
            raw = self._model(companions_mod.companion_prompt(
                companion, read_dossier(run_dir), prompt=prompt))
            (run_dir / f"{companion.slug}.raw.txt").write_text(raw, encoding="utf-8")
            path.write_text(companions_mod.extract_fenced_block(raw, companion.fences),
                            encoding="utf-8")
        options = dict(lean_project=lean_project_dir(), timeout=companion_build_timeout())
        record = companions_mod.check_and_record(companion, run_dir, manifest, **options)
        repaired = False
        if not companions_mod.companion_ok(record) and not self.offline:
            problems = "\n".join(record["static"]["errors"]) or str(record["build"].get("detail"))
            self.log(f"{companion.slug}: rejected; one repair")
            raw = self._model(companions_mod.companion_repair_prompt(
                companion, path.read_text(encoding="utf-8"), problems))
            (run_dir / f"{companion.slug}.repair.raw.txt").write_text(raw, encoding="utf-8")
            path.write_text(companions_mod.extract_fenced_block(raw, companion.fences),
                            encoding="utf-8")
            record = companions_mod.check_and_record(companion, run_dir, manifest, **options)
            repaired = True
        stage_record = {"stage": companion.slug, "artifact": companion.artifact,
                        "seconds": round(time.time() - started, 2)}
        if repaired:
            stage_record["repaired"] = True
        manifest["stages"].append(stage_record)
        self._save(run_dir, manifest)
        self.log(f"{companion.slug:<16} -> {companion.artifact} "
                 f"(static {'passed' if record['static']['passed'] else 'FAILED'}, "
                 f"build {record['build']['status']})")
        return record

    # ------------------------------------------------------------------ #
    # Bookkeeping                                                         #
    # ------------------------------------------------------------------ #

    def _save(self, run_dir: Path, manifest: dict) -> None:
        """Persist the manifest, stamping the model actually in use."""
        manifest["model"] = self.model  # may have walked the fallback ladder
        if self.fallbacks_used:
            manifest["model_fallbacks"] = list(self.fallbacks_used)
        write_manifest(run_dir, manifest)
