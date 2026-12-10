"""The showrunner: the state machine that takes a prompt to a film.

The showrunner is code. It writes no scene code and it makes no creative
choice. It starts the agents, runs each gate, keeps the manifest, fans the
act writers out, sends review notes back, renders, joins and publishes. Each
phase leaves files; a run that stopped continues from them (``resume``).

    claims -> math -> story -> look -> acts -> reviews -> render -> publish

The decision rule when the review rounds are used up:

- a ``fix`` that is left: the act ships and the defect goes into
  ``known_defects`` of the manifest;
- an art ``block`` that is left, or an act that no writer could finish: the
  act becomes a fallback act (its title and captions, no set piece);
- a math or honesty ``block`` that is left: the act is held back. The film
  shows a plain card in its place and never the blocked statement.
"""

from __future__ import annotations

import dataclasses
import datetime as _dt
import hashlib
import importlib.util
import json
import re
import shutil
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from fable import acts as acts_mod
from fable import crew
from fable.acts import Act, FilmPlan
from fable.contracts import (
    ClaimsLedger,
    LookBible,
    MathDossier,
    Review,
    Story,
    load_artifact,
    save_artifact,
)
from fable.runtime import AgentRecord, Runtime, RuntimeUnavailable, UsageLimit, run_gated
from fable.settings import Settings
from fable.tools import render
from fable.trace import TraceWriter

PHASES = ("claims", "math", "story", "look", "acts", "reviews", "render", "publish")
MANIFEST = "manifest.json"
SCENE_FILE = "fable_scene.py"


@dataclass
class RunRequest:
    prompt: str
    attachments: list[Path] = field(default_factory=list)
    render: bool = True
    review: bool = True
    publish: bool = True
    until: str | None = None


class PhaseFailed(RuntimeError):
    def __init__(self, phase: str, problem: str):
        super().__init__(f"{phase}: {problem}")
        self.phase, self.problem = phase, problem


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def new_run_id(prompt: str) -> str:
    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = re.sub(r"[^a-z0-9]+", "-", prompt.lower()).strip("-")[:48].strip("-")
    return f"{stamp}-{slug or 'film'}"


def read_manifest(run_dir: Path) -> dict[str, Any]:
    try:
        data = json.loads((Path(run_dir) / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def find_run(settings: Settings, run: str) -> Path:
    """A run folder from a path, a run id or a unique prefix of one."""
    direct = Path(run)
    if (direct / MANIFEST).is_file():
        return direct.resolve()
    root = Path(settings.runs_dir)
    if (root / run / MANIFEST).is_file():
        return (root / run).resolve()
    matches = sorted(p for p in root.glob(f"{run}*") if (p / MANIFEST).is_file())
    if len(matches) == 1:
        return matches[0].resolve()
    if not matches:
        raise FileNotFoundError(f"no run {run!r} in {root}")
    raise FileNotFoundError(
        f"{run!r} matches {len(matches)} runs: " + ", ".join(p.name for p in matches[:5]))


class Showrunner:
    def __init__(self, settings: Settings, runtime: Runtime, *,
                 log: Callable[[str], None] = print):
        self.settings = settings
        self.runtime = runtime
        self._log = log
        self._lock = threading.RLock()
        self.run_dir = Path()
        self.manifest: dict[str, Any] = {}
        self.trace: TraceWriter | None = None
        self.can_render = importlib.util.find_spec("manim") is not None
        self.ledger: ClaimsLedger | None = None
        self.dossier: MathDossier | None = None
        self.story: Story | None = None
        self.look: LookBible | None = None
        self.numbers: dict[str, str] = {}
        self.plan: FilmPlan | None = None

    # ------------------------------------------------------------ entry
    def start(self, request: RunRequest) -> Path:
        run_dir = Path(self.settings.runs_dir) / new_run_id(request.prompt)
        (run_dir / "source").mkdir(parents=True, exist_ok=True)
        (run_dir / "prompt.txt").write_bytes(request.prompt.encode("utf-8"))
        for path in request.attachments:
            shutil.copyfile(path, run_dir / "source" / Path(path).name)
        settings = self.settings
        self.manifest = {
            "run_id": run_dir.name, "status": "running", "outcome": None,
            "model": settings.model, "runtime": getattr(self.runtime, "name", "?"),
            "created": _now(), "updated": _now(),
            "prompt_sha": hashlib.sha256(request.prompt.encode("utf-8")).hexdigest(),
            "budget": {"seconds": settings.seconds, "acts": settings.acts,
                       "fps": settings.fps, "quality": settings.quality},
            "phases": {}, "acts": [], "film": None, "known_defects": [], "cost_usd": 0.0,
        }
        return self._run(run_dir, request)

    def resume(self, run_dir: Path, request: RunRequest | None = None) -> Path:
        run_dir = Path(run_dir)
        self.manifest = read_manifest(run_dir)
        if not self.manifest:
            raise FileNotFoundError(f"{run_dir} has no manifest")
        prompt = (run_dir / "prompt.txt").read_bytes().decode("utf-8")
        request = dataclasses.replace(request, prompt=prompt) if request else RunRequest(prompt)
        self.manifest["budget"].update(fps=self.settings.fps, quality=self.settings.quality)
        self.manifest["known_defects"] = []
        return self._run(run_dir, request)

    # ------------------------------------------------------------ plumbing
    def log(self, message: str) -> None:
        self._log(f"[fable {time.strftime('%H:%M:%S')}] {message}")

    def _save(self) -> None:
        with self._lock:
            self.manifest["updated"] = _now()
            path = self.run_dir / MANIFEST
            tmp = path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(self.manifest, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")
            tmp.replace(path)

    def _event(self, event: str, **fields: Any) -> None:
        if self.trace is not None:
            self.trace.emit("showrunner", event, **fields)

    def _count(self, record: AgentRecord | None) -> None:
        if record is None:
            return
        with self._lock:
            self.manifest["cost_usd"] = round(
                float(self.manifest.get("cost_usd") or 0.0) + record.cost_usd, 4)
        self._event("agent_done", record=record.to_dict())

    def _defect(self, text: str) -> None:
        with self._lock:
            if text not in self.manifest["known_defects"]:
                self.manifest["known_defects"].append(text)

    def _run(self, run_dir: Path, request: RunRequest) -> Path:
        self.run_dir = run_dir
        manifest = self.manifest
        self.trace = TraceWriter(run_dir / "trace" / "events.jsonl", run_id=manifest["run_id"])
        if hasattr(self.runtime, "trace"):
            self.runtime.trace = self.trace
        manifest.update(status="running", outcome=None, error=None)
        self._save()
        self.log(f"run {manifest['run_id']} ({manifest['model']}, {manifest['runtime']})")
        skip = {"reviews": not request.review, "render": not request.render,
                "publish": not (request.publish and request.render)}
        try:
            for name in PHASES:
                if skip.get(name):
                    manifest["phases"][name] = {"status": "skipped", "seconds": 0.0,
                                                "agent": None, "detail": "not asked for"}
                    continue
                self._phase(name, request)
                if request.until == name:
                    manifest.update(status="stopped", outcome=f"stopped_after_{name}")
                    break
            else:
                manifest.update(status="completed",
                                outcome="film_ready" if manifest.get("film") else "plan_ready")
        except PhaseFailed as exc:
            manifest.update(status="failed", outcome=f"{exc.phase}_failed", error=exc.problem)
            self.log(f"FAILED in {exc.phase}: {exc.problem.splitlines()[0][:200]}")
        except UsageLimit as exc:
            manifest.update(status="stopped", outcome="usage_limit", error=str(exc))
            self.log(f"STOPPED: the account's usage limit is reached ({exc}). Nothing is lost. "
                     f"Continue later with: math-to-manim-fable resume {run_dir.name}")
        except RuntimeUnavailable as exc:
            manifest.update(status="failed", outcome="runtime_unavailable", error=str(exc))
            self.log(f"FAILED: {exc}")
        except render.RenderEnvironmentError as exc:
            manifest.update(status="failed", outcome="render_environment", error=str(exc))
            self.log(f"FAILED: the render environment is broken: {exc}")
        except KeyboardInterrupt:
            manifest.update(status="stopped", outcome="interrupted")
            self.log("stopped; continue with: math-to-manim-fable resume " + run_dir.name)
        except Exception as exc:  # noqa: BLE001 - the manifest must say what happened
            manifest.update(status="failed", outcome="crashed",
                            error=f"{type(exc).__name__}: {exc}\n{traceback.format_exc()[-3000:]}")
            self.log(f"FAILED: {type(exc).__name__}: {exc}")
        self._event("run_end", status=manifest["status"], outcome=manifest["outcome"])
        self._save()
        self.log(f"{manifest['status']}: {manifest['outcome']}")
        return run_dir

    def _phase(self, name: str, request: RunRequest) -> None:
        entry = {"status": "running", "seconds": 0.0, "agent": None, "detail": ""}
        with self._lock:
            self.manifest["phases"][name] = entry
        self._save()
        self._event("phase_start", phase=name)
        self.log(f"phase {name}")
        started = time.perf_counter()
        try:
            result = getattr(self, f"_do_{name}")(request)
        except BaseException:
            entry.update(status="failed", seconds=round(time.perf_counter() - started, 1))
            self._save()
            raise
        if isinstance(result, AgentRecord):
            entry["agent"] = result.to_dict()
        elif isinstance(result, str):
            entry["detail"] = result
        entry.update(status="done", seconds=round(time.perf_counter() - started, 1))
        self._event("phase_end", phase=name, seconds=entry["seconds"], detail=entry["detail"])
        self._save()

    def _plan_agent(self, phase: str, job: crew.Job) -> AgentRecord | str:
        """A planning agent: reuse a file that passes its gate, else run the agent."""
        if job.gate() is None:
            self.log(f"{job.spec.name}: its file is on disk and passes; not run again")
            return "reused"
        record = run_gated(self.runtime, job.spec, job.prompt, job.gate,
                           max_repairs=self.settings.max_repairs, log=self.log)
        self._count(record)
        if not record.ok:
            raise PhaseFailed(phase, record.problem or "the agent's file was refused")
        self.log(f"{job.spec.name}: accepted after {record.attempts} attempt(s), "
                 f"{record.seconds:.0f} s")
        return record

    def _load(self) -> None:
        run_dir = self.run_dir
        self.ledger = load_artifact(run_dir / crew.CLAIMS, ClaimsLedger)[0] or self.ledger
        self.dossier = load_artifact(run_dir / crew.MATH, MathDossier)[0] or self.dossier
        self.story = load_artifact(run_dir / crew.STORY, Story)[0] or self.story
        self.look = load_artifact(run_dir / crew.LOOK, LookBible)[0] or self.look
        self.numbers = crew.read_numbers(run_dir) or self.numbers

    # ------------------------------------------------------------ planning
    def _do_claims(self, _request: RunRequest) -> AgentRecord | str:
        return self._plan_agent("claims", crew.source_reader_job(self.run_dir, self.settings))

    def _do_math(self, _request: RunRequest) -> AgentRecord | str:
        return self._plan_agent("math", crew.math_director_job(self.run_dir, self.settings))

    def _do_story(self, _request: RunRequest) -> AgentRecord | str:
        return self._plan_agent("story", crew.story_editor_job(self.run_dir, self.settings))

    def _do_look(self, _request: RunRequest) -> AgentRecord | str:
        return self._plan_agent("look", crew.art_director_job(
            self.run_dir, self.settings, can_render=self.can_render))

    # ------------------------------------------------------------ acts
    def _names(self) -> list[str]:
        assert self.ledger is not None
        return list(dict.fromkeys([*self.ledger.names, *self.ledger.attribution.authors]))

    def _key(self, act: Act) -> str | None:
        source = acts_mod.act_dir(self.run_dir, act) / f"{act.name}.py"
        if not source.is_file() or self.plan is None or self.look is None:
            return None
        return acts_mod.source_key(self.plan, self.look, self.numbers,
                                   source.read_text(encoding="utf-8"))

    def _state_path(self, act: Act) -> Path:
        return acts_mod.act_dir(self.run_dir, act) / "state.json"

    def _state(self, act: Act) -> dict[str, Any]:
        try:
            return json.loads(self._state_path(act).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}

    def _entry(self, act: Act, **fields: Any) -> dict[str, Any]:
        entry = {"n": act.n, "title": act.title, "seconds": act.seconds, "ok": False,
                 "fallback": False, "held": False, "attempts": 0, "review": "not_reviewed",
                 "defects": []}
        entry.update(fields)
        return entry

    def _finish(self, act: Act, entry: dict[str, Any]) -> dict[str, Any]:
        entry["key"] = self._key(act)
        self._state_path(act).write_text(json.dumps(entry, indent=2, ensure_ascii=False),
                                         encoding="utf-8")
        with self._lock:
            rows = [row for row in self.manifest["acts"] if row.get("n") != act.n] + [entry]
            self.manifest["acts"] = sorted(rows, key=lambda row: row["n"])
        self._save()
        return entry

    def _do_acts(self, request: RunRequest) -> str:
        self._load()
        assert self.story and self.dossier and self.ledger and self.look
        self.plan = plan = acts_mod.plan_film(self.story)
        acts_mod.save_plan(self.run_dir, plan)
        names = self._names()
        for act in plan.acts:
            acts_mod.prepare_workspace(
                self.run_dir, plan, act, look=self.look, numbers=self.numbers, names=names,
                brief=crew.act_brief(plan, act, story=self.story, dossier=self.dossier,
                                     ledger=self.ledger, look=self.look,
                                     numbers=self.numbers))
        with self._lock:
            self.manifest["acts"] = []
        with ThreadPoolExecutor(max_workers=max(1, self.settings.workers)) as pool:
            entries = list(pool.map(lambda act: self._make_act(act, request), plan.acts))
        good = sum(1 for e in entries if e["ok"] and not e["fallback"])
        return f"{good} of {len(entries)} acts written; {len(entries) - good} fallback"

    def _good_copy(self, act: Act) -> Path:
        return acts_mod.act_dir(self.run_dir, act) / f"{act.name}.good.py"

    def _make_act(self, act: Act, request: RunRequest) -> dict[str, Any]:
        assert self.plan is not None and self.look is not None
        work = acts_mod.act_dir(self.run_dir, act)
        source = work / f"{act.name}.py"
        state = self._state(act)
        reviewed = state.get("review") != "not_reviewed" or not request.review
        if state.get("ok") and state.get("key") and state.get("key") == self._key(act) \
                and reviewed:
            self.log(f"{act.name}: finished before; not written again")
            for text in state.get("defects") or []:
                self._defect(f"act {act.n}: {text}")
            return self._finish(act, state)
        job = crew.act_writer_job(self.run_dir, self.settings, self.plan, act,
                                  numbers=self.numbers, names=self._names(),
                                  can_render=self.can_render)
        bench: crew.ActBench = job.state
        entry = self._entry(act)
        review = request.review and self.can_render
        on_disk = source.is_file() and job.gate() is None
        if bench.environment_error is not None:
            raise bench.environment_error
        try:
            if on_disk:
                self.log(f"{act.name}: the file on disk passes; the writer is not run")
                entry.update(ok=True)
                if state.get("key") and state.get("key") == self._key(act):
                    # The same act as before: keep what is known about it.
                    entry.update({name: state[name] for name in
                                  ("fallback", "held", "defects", "attempts", "review")
                                  if name in state})
                shutil.copyfile(source, self._good_copy(act))
            if not on_disk or review:
                with self.runtime.session(job.spec) as session:
                    if not on_disk:
                        record = run_gated(self.runtime, job.spec, job.prompt, job.gate,
                                           max_repairs=self.settings.max_repairs,
                                           log=self.log, session=session)
                        self._count(record)
                        entry.update(ok=record.ok, attempts=record.attempts)
                        if bench.environment_error is not None:
                            raise bench.environment_error
                        if record.ok:
                            shutil.copyfile(source, self._good_copy(act))
                            self.log(f"{act.name}: passed the gate")
                        else:
                            entry["defects"].append("the writer's act was refused: "
                                                    f"{(record.problem or '')[:300]}")
                    if entry["ok"] and review:
                        self._art_rounds(act, job, session, entry, fresh=on_disk)
        except (RuntimeUnavailable, render.RenderEnvironmentError, PhaseFailed):
            raise
        except Exception as exc:  # noqa: BLE001 - one act must not stop the film
            self.log(f"{act.name}: the writer session failed ({type(exc).__name__}: {exc})")
            entry["defects"].append(f"writer session failed: {type(exc).__name__}: {exc}")
            if self._good_copy(act).is_file():
                shutil.copyfile(self._good_copy(act), source)
                entry["ok"] = True
        if not entry["ok"]:
            self._fallback(act, entry, reason="no writer could finish the act")
        for text in entry["defects"]:
            self._defect(f"act {act.n}: {text}")
        return self._finish(act, entry)

    def _art_rounds(self, act: Act, job: crew.Job, session: Any, entry: dict[str, Any], *,
                    fresh: bool = False) -> None:
        """Art review of one act; notes go back into the writer's open session.

        ``fresh``: the session did not write the act (a resumed run), so the
        first correction message tells it to read the act first.
        """
        assert self.look is not None
        source = acts_mod.act_dir(self.run_dir, act) / f"{act.name}.py"
        rounds = max(1, self.settings.review_rounds)
        for round_no in range(1, rounds + 1):
            review = self._review(crew.art_review_job(self.run_dir, self.settings, act,
                                                      self.look),
                                  self.run_dir / crew.REVIEWS_DIR / f"{act.name}.art.json",
                                  "art", act.name)
            if review is None:
                entry["review"] = "not_reviewed"
                return
            entry["review"] = review.verdict
            notes = [n for n in review.notes if n.severity != "low"] or review.notes
            self.log(f"{act.name}: art review round {round_no}: {review.verdict} "
                     f"({len(review.notes)} note(s))")
            if review.verdict == "pass":
                entry["defects"] = [d for d in entry["defects"] if not d.startswith("art:")]
                return
            entry["defects"] = [d for d in entry["defects"] if not d.startswith("art:")] + [
                f"art: {n.problem}" for n in notes]
            if round_no == rounds:
                break
            message = crew.review_message(notes, "The art director")
            if fresh:
                message = (f"{act.name}.py in this folder is your act. Read it, brief.json "
                           "and fable_kit.py.\n\n" + message)
                fresh = False
            fix = run_gated(self.runtime, job.spec, message, job.gate,
                            max_repairs=1, log=self.log, session=session)
            self._count(fix)
            entry["attempts"] += fix.attempts
            if not fix.ok:
                self.log(f"{act.name}: the correction was refused; the earlier act is kept")
                shutil.copyfile(self._good_copy(act), source)
                job.gate()
                return
            shutil.copyfile(source, self._good_copy(act))
        if entry["review"] == "block":
            self._fallback(act, entry, reason="the art director blocked the act")

    def _review(self, job: crew.Job | None, target: Path, role: str,
                scope: str) -> Review | None:
        """Run one reviewer and store its review. ``None``: no review was made."""
        if job is None:
            return None
        record = run_gated(self.runtime, job.spec, job.prompt, job.gate, max_repairs=1,
                           log=self.log)
        self._count(record)
        review, _ = load_artifact(Path(job.spec.workdir) / "review.json", Review)
        if not record.ok or review is None:
            self.log(f"{job.spec.name}: no usable review")
            return None
        review = review.model_copy(update={"role": role, "scope": scope})
        save_artifact(target, review)
        self._event("review", role=role, scope=scope, verdict=review.verdict,
                    notes=len(review.notes))
        return review

    def _fallback(self, act: Act, entry: dict[str, Any], *, reason: str,
                  held: bool = False) -> None:
        """Replace the act by a safe one (its captions, or the held-back card)."""
        work = acts_mod.act_dir(self.run_dir, act)
        source = work / f"{act.name}.py"
        if source.is_file():
            shutil.copyfile(source, work / f"{act.name}.rejected.py")
        shown = act
        if held:
            beat = {"seconds": act.free_seconds, "show": "", "caption": crew.HELD_CAPTION,
                    "formula_ids": [], "number_ids": [], "claim_ids": []}
            shown = dataclasses.replace(act, outline={**act.outline, "beats": [beat]})
        source.write_text(acts_mod.fallback_act_source(shown), encoding="utf-8")
        verdict = acts_mod.verify_act(work, act, numbers=self.numbers, names=self._names(),
                                      draft_timeout=self.settings.draft_timeout,
                                      render=self.can_render, layout_gate="advisory")
        if not verdict.ok:
            raise PhaseFailed("acts", f"the fallback of {act.name} was refused: "
                                      f"{verdict.problem}")
        shutil.copyfile(source, self._good_copy(act))
        entry.update(ok=True, fallback=True, held=held)
        entry["defects"].append(("held back: " if held else "fallback act: ") + reason)
        self.log(f"{act.name}: {'held back' if held else 'fallback act'} ({reason})")

    # ------------------------------------------------------------ referees
    def _do_reviews(self, _request: RunRequest) -> str:
        self._load()
        if self.plan is None:
            self.plan = acts_mod.load_plan(self.run_dir)
        assert self.plan is not None
        plan = self.plan
        acts_by_n = {act.n: act for act in plan.acts}
        entries = {row["n"]: row for row in self.manifest["acts"]}
        rounds = max(1, self.settings.review_rounds)
        verdicts: dict[str, str] = {}
        stamp = self.run_dir / crew.REVIEWS_DIR / "film.json"
        keys = {str(act.n): self._key(act) for act in plan.acts}
        try:
            old = json.loads(stamp.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            old = {}
        if old.get("keys") == keys and old.get("verdicts"):
            self.log("the referees saw these acts before; not run again")
            return ", ".join(f"{r}: {v}" for r, v in old["verdicts"].items()) + " (reused)"
        for round_no in range(1, rounds + 1):
            jobs = {role: crew.referee_job(self.run_dir, self.settings, role, plan)
                    for role in ("math", "honesty")}
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = {role: pool.submit(
                    self._review, job, self.run_dir / crew.REVIEWS_DIR / f"film.{role}.json",
                    role, "film") for role, job in jobs.items()}
                reviews = {role: future.result() for role, future in futures.items()}
            todo: dict[int, list[tuple[str, Any]]] = {}
            for role, review in reviews.items():
                verdicts[role] = review.verdict if review else "not_reviewed"
                self.log(f"{role} referee round {round_no}: {verdicts[role]}")
                if review is None or review.verdict == "pass":
                    continue
                for note in review.notes:
                    if note.severity != "low" and not entries.get(note.act, {}).get("fallback"):
                        todo.setdefault(note.act, []).append((role, note))
            if not todo:
                break
            if round_no == rounds:
                self._decide(todo, reviews, acts_by_n, entries)
                break
            with ThreadPoolExecutor(max_workers=max(1, self.settings.workers)) as pool:
                list(pool.map(lambda item: self._referee_fix(acts_by_n[item[0]], item[1],
                                                             entries[item[0]]),
                              sorted(todo.items())))
        for act in plan.acts:
            self._finish(act, entries[act.n])
        stamp.parent.mkdir(parents=True, exist_ok=True)
        stamp.write_text(json.dumps(
            {"keys": {str(act.n): self._key(act) for act in plan.acts}, "verdicts": verdicts},
            indent=2), encoding="utf-8")
        return ", ".join(f"{role}: {verdict}" for role, verdict in verdicts.items())

    def _referee_fix(self, act: Act, notes: list[tuple[str, Any]],
                     entry: dict[str, Any]) -> None:
        """A new writer session corrects one act from the referees' notes."""
        assert self.plan is not None
        job = crew.act_writer_job(self.run_dir, self.settings, self.plan, act,
                                  numbers=self.numbers, names=self._names(),
                                  can_render=self.can_render)
        source = acts_mod.act_dir(self.run_dir, act) / f"{act.name}.py"
        message = (f"{act.name}.py in this folder is your act. Read it, brief.json and "
                   "fable_kit.py.\n\n"
                   + crew.review_message([note for _, note in notes], "The referees"))
        record = run_gated(self.runtime, job.spec, message, job.gate, max_repairs=1,
                           log=self.log)
        self._count(record)
        entry["attempts"] = entry.get("attempts", 0) + record.attempts
        bench: crew.ActBench = job.state
        if bench.environment_error is not None:
            raise bench.environment_error
        if record.ok:
            shutil.copyfile(source, self._good_copy(act))
            self.log(f"{act.name}: corrected after the referees' notes")
        else:
            shutil.copyfile(self._good_copy(act), source)
            job.gate()
            self.log(f"{act.name}: the correction was refused; the earlier act is kept")

    def _decide(self, todo: dict[int, list[tuple[str, Any]]], reviews: dict[str, Any],
                acts_by_n: dict[int, Act], entries: dict[int, dict[str, Any]]) -> None:
        """The review rounds are used up: ship with defects, or hold an act back."""
        for n, notes in sorted(todo.items()):
            entry = entries[n]
            blocked = [role for role, note in notes
                       if reviews[role].verdict == "block" and note.severity == "high"]
            for role, note in notes:
                text = f"{role}: {note.problem}"
                if text not in entry["defects"]:
                    entry["defects"].append(text)
            if blocked:
                self._fallback(acts_by_n[n], entry, held=True,
                               reason=f"blocked by the {' and '.join(sorted(set(blocked)))} "
                                      "referee")
            for text in entry["defects"]:
                self._defect(f"act {n}: {text}")

    # ------------------------------------------------------------ render
    def _do_render(self, _request: RunRequest) -> str:
        self._load()
        if self.plan is None:
            self.plan = acts_mod.load_plan(self.run_dir)
        assert self.plan and self.look and self.story
        if not self.can_render:
            raise render.RenderEnvironmentError(("manim",), output="Manim is not installed")
        plan, settings = self.plan, self.settings
        entries = {row["n"]: row for row in self.manifest["acts"]}
        for attempt in (1, 2, 3):
            sources = {act.n: (acts_mod.act_dir(self.run_dir, act) / f"{act.name}.py")
                       .read_text(encoding="utf-8") for act in plan.acts}
            scene = acts_mod.assemble_scene(plan, sources, look=self.look,
                                            numbers=self.numbers, names=self._names(),
                                            title=self.story.title)
            (self.run_dir / SCENE_FILE).write_text(scene, encoding="utf-8")
            keys = {act.n: acts_mod.source_key(plan, self.look, self.numbers, sources[act.n])
                    for act in plan.acts}
            segments = render.render_segments(
                self.run_dir, scene_file=SCENE_FILE, scene_name=plan.scene_name,
                acts=[act.n for act in plan.acts], quality=settings.quality,
                timeout=settings.render_timeout, workers=settings.workers, fps=settings.fps,
                keys=keys, log=self.log)
            failed = [s for s in segments if s.exit_code != 0 or s.video is None]
            self._event("render", attempt=attempt, failed=[s.act for s in failed],
                        reused=[s.act for s in segments if s.reused])
            if not failed:
                break
            if attempt == 3:
                raise PhaseFailed("render", "act render failed three times:\n"
                                            + failed[0].output[-1500:])
            if attempt == 2:
                for segment in failed:
                    act = next(a for a in plan.acts if a.n == segment.act)
                    self._fallback(act, entries[act.n],
                                   reason="its final render failed twice")
                    self._defect(f"act {act.n}: fallback act: its final render failed twice")
                    self._finish(act, entries[act.n])
        film = self.run_dir / f"{plan.scene_name}.mp4"
        code, output = render.join_segments([s.video for s in segments], film,
                                            fps=settings.fps)
        if code != 0 or not film.is_file():
            raise PhaseFailed("render", f"the join failed:\n{output[-1500:]}")
        probe = render.probe(film)
        with self._lock:
            self.manifest["film"] = {"path": film.name, "seconds": probe.duration_s,
                                     "width": probe.width, "height": probe.height,
                                     "fps": probe.fps}
        # The first act has no flight to its station: the kit opens it in 0.5 s.
        expected = plan.seconds - (acts_mod.FLY_TIME - 0.5)
        if abs(probe.duration_s - expected) > 1.0:
            self._defect(f"the film lasts {probe.duration_s:.1f} s; the plan gives "
                         f"{expected:.1f} s")
        return f"{film.name}: {probe.duration_s:.1f} s, {probe.width}x{probe.height}"

    # ------------------------------------------------------------ publish
    def _do_publish(self, _request: RunRequest) -> str:
        from fable import publisher

        self._load()
        assert self.story and self.ledger
        film = self.manifest.get("film") or {}
        path = self.run_dir / str(film.get("path") or "")
        if not path.is_file():
            raise PhaseFailed("publish", "there is no film to publish")
        result = publisher.publish(self.run_dir, film=path, story=self.story,
                                   ledger=self.ledger, manifest=self.manifest)
        with self._lock:
            self.manifest["publish"] = {
                "folder": result.folder.relative_to(self.run_dir).as_posix(),
                "files": {name: p.name for name, p in result.files.items()},
                "problems": result.problems}
        for problem in result.problems:
            self._defect(f"publish: {problem}")
        return f"{len(result.files)} file(s) in {result.folder.name}/"
