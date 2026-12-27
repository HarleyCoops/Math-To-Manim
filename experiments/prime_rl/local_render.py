"""Local contextual bandit over trusted, bundled Manim repair tasks only."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from statistics import fmean

from experiments.prime_rl.linux_render import sandbox_path
from experiments.prime_rl.render_report import write_report

ROOT = Path(__file__).resolve().parents[2]
ENV = ROOT / "environments" / "m2m_openai_math"
sys.path.insert(0, str(ENV))

from m2m_openai_math.resources import load_task_rows
from m2m_openai_math.sandbox_render import new_probe_nonce, parse_probe_stdout
from m2m_openai_math.scoring import evaluate_deterministic

ACTIONS = ("layout", "staging")
PROBE = ENV / "m2m_openai_math" / "render_probe.py"


def revision(task: dict, action: str) -> str:
    """Edit the bundled template without reading the defect label or the gold answer."""
    spec = copy.deepcopy(task["baseline_scene_spec"])
    objects = {obj["id"]: obj for obj in spec["objects"]}
    code = task["baseline_code"]
    # Identical preview meshes in both arms keep CPU render cost low.
    code = code.replace("Torus(", "Torus(resolution=(16, 8), ")
    code = code.replace("Sphere(", "Sphere(resolution=(8, 12), ")
    if action == "layout":
        objects["title"].update(x=0, y=2.9, font_size=32)
        objects["formula"].update(y=2.1, scale=1.1)
        code = code.replace("RIGHT * 8.4 + ", "").replace("UP * 0.05", "UP * 2.9")
        code = code.replace("UP * 3.1", "UP * 2.9").replace("UP * 2.2", "UP * 2.1")
        code = code.replace("move_to(ORIGIN)", "move_to(UP * 2.1)")
        for size in (12, 30):
            code = code.replace(f"font_size={size}", "font_size=32")
        for scale in (0.25, 0.9):
            code = code.replace(f".scale({scale})", ".scale(1.1)")
        code = code.replace(
            "        formula =",
            "        if title.width > 12:\n            title.scale_to_fit_width(12)\n        formula =",
        )
        rationale = "Center the title and formula, separate them and enlarge small type."
    elif action == "staging":
        for key in ("title", "formula", "lean_badge"):
            objects[key]["fixed_in_frame"] = True
        spec["staging"].update(clear_title_before_formula=True, fixed_in_frame_hud=True)
        spec["camera"]["move_to_theta_deg"] = -15.0
        code = code.replace("        self.add_fixed_in_frame_mobjects(title, formula, badge)\n", "")
        code = code.replace("        self.play(FadeOut(title), run_time=0.5)\n", "")
        code = code.replace(
            "        self.play(Write(title)",
            "        self.add_fixed_in_frame_mobjects(title)\n        self.play(Write(title)",
        )
        code = code.replace(
            "        self.play(Write(formula)",
            "        self.play(FadeOut(title), run_time=0.5)\n"
            "        self.add_fixed_in_frame_mobjects(formula, badge)\n"
            "        self.play(Write(formula)",
        )
        code = code.replace(
            "self.wait(1.8)", "self.move_camera(phi=56 * DEGREES, theta=-15 * DEGREES, run_time=1.8)"
        )
        rationale = "Pin each overlay when needed, clear the title and move the camera."
    else:
        raise ValueError(action)
    meta = {
        "schema_version": "m2m2.visual_revision.v1",
        "scope": "spec_and_code",
        "scene_spec_patch": {key: spec[key] for key in ("objects", "camera", "staging")},
        "rationale": rationale,
    }
    return f"<revision_meta>{json.dumps(meta)}</revision_meta>\n<manim_code>\n{code}</manim_code>"


def probe(folder: Path, scene: str, timeout: int, *, sandbox: bool = False) -> dict:
    """Run the repository probe with a fresh HOME and no inherited model credentials."""
    nonce = new_probe_nonce()
    env = {
        "PATH": sandbox_path(folder)
        if sandbox
        else os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]]),
        "HOME": str(folder / "home"),
        "M2M_PROBE_NONCE": nonce,
        "OPENBLAS_NUM_THREADS": "1",
    }
    try:
        proc = subprocess.run(
            [sys.executable, str(PROBE), "scene.py", scene, str(timeout)],
            cwd=folder,
            env=env,
            check=False,
            timeout=timeout + 75,
            capture_output=True,
            text=True,
        )
    except subprocess.TimeoutExpired:
        return {"rendered": False, "error": "probe_timeout"}
    (folder / "probe.log").write_text(proc.stdout + proc.stderr, encoding="utf-8")
    result = parse_probe_stdout(proc.stdout, nonce)
    if proc.returncode or result is None:
        return {"rendered": False, "error": f"probe_failed (exit {proc.returncode})"}
    if not isinstance(result.get("rendered"), bool):
        return {"rendered": False, "error": "invalid_probe_result"}
    if result["rendered"]:
        videos = [
            p
            for p in (folder / "media").rglob(f"{scene}.mp4")
            if "partial_movie_files" not in p.parts and p.is_file() and not p.is_symlink()
        ]
        if (
            len(videos) != 1
            or not videos[0].stat().st_size
            or result.get("duration_seconds", 0) <= 0
            or result.get("frames_sampled") != 3
            or not 0 <= result.get("telemetry_score", -1) <= 1
            or not all((folder / "frames" / f"frame_{i}.png").is_file() for i in range(3))
        ):
            return {**result, "rendered": False, "error": "incomplete_video_or_frames"}
        result["video"] = str(videos[0].relative_to(folder))
    return result


def rollout(task: dict, action: str, root: Path, timeout: int) -> dict:
    return score_edit(task, action, revision(task, action), root, timeout, sandbox=False)


def score_edit(task: dict, action: str, completion: str, root: Path, timeout: int, *, sandbox: bool) -> dict:
    """Grade a trusted template or a numeric edit. Free-form code belongs in the Prime VM."""
    start = time.monotonic()
    folder = root / task["split"] / task["task_id"] / action
    folder.mkdir(parents=True)
    (folder / "completion.txt").write_text(completion, encoding="utf-8")
    det = evaluate_deterministic(completion, task)
    (folder / "scene.py").write_text(det.source, encoding="utf-8")
    if det.eligible_for_sandbox and det.scene_class == task["scene_class"]:
        if sandbox:
            evidence = probe(folder, det.scene_class, timeout, sandbox=True)
            evidence["sandbox"] = "bubblewrap"
        else:
            evidence = probe(folder, det.scene_class, timeout)
    else:
        evidence = {"rendered": False, "error": "static_gate"}
    # Use the benchmark weights, but require actual video evidence for any local credit.
    reward = 0.0
    if evidence["rendered"]:
        render_score = round(0.60 + 0.40 * evidence["telemetry_score"], 4)
        reward = round(
            0.20 * det.format_and_safety
            + 0.25 * det.math_and_lean_fidelity
            + 0.20 * det.visual_staging_and_repair
            + 0.35 * render_score,
            6,
        )
    row = {k: task[k] for k in ("split", "family_id", "task_id", "defect_family")}
    row.update(
        action=action,
        reward=reward,
        path=str(folder.relative_to(root)),
        seconds=round(time.monotonic() - start, 2),
        evidence=evidence,
        source_sha256=hashlib.sha256(det.source.encode()).hexdigest(),
        static={k: v for k, v in vars(det).items() if k != "source"},
    )
    save(folder / "result.json", row)
    return row


def frame_score(row: dict) -> float:
    return row["evidence"]["telemetry_score"] if row["evidence"]["rendered"] else 0.0


def fit(train: list[dict]) -> dict:
    """Full exploration of each arm, sample-mean Q estimates, greedy policy."""
    if not train or any(r["split"] != "train" for r in train):
        raise ValueError("Expected only training rollouts")
    policy = {}
    for defect in sorted({r["defect_family"] for r in train}):
        samples = {
            a: [r for r in train if r["defect_family"] == defect and r["action"] == a] for a in ACTIONS
        }
        q = {a: fmean(r["reward"] for r in rows) for a, rows in samples.items()}
        frames = {a: fmean(map(frame_score, rows)) for a, rows in samples.items()}
        policy[defect] = {
            "q": q,
            "action": max(q, key=q.get),
            "frame_q": frames,
            "frame_action": max(frames, key=frames.get),
        }
    return policy


def passed_repair_check(row: dict) -> bool:
    reason = row["static"]["details"].get("repair_reason", "")
    return row["evidence"]["rendered"] and reason.endswith(("_restored", "_resolved"))


def compare(val: list[dict], policy: dict) -> dict:
    groups = {a: [r for r in val if r["action"] == a] for a in ACTIONS}
    groups["uniform"] = val  # Exact expectation over the two arms of every task.
    groups["frames only"] = [r for r in val if r["action"] == policy[r["defect_family"]]["frame_action"]]
    groups["combined"] = [r for r in val if r["action"] == policy[r["defect_family"]]["action"]]
    return {
        name: {
            "mean_reward": round(fmean(r["reward"] for r in rows), 6),
            "render_rate": fmean(r["evidence"]["rendered"] for r in rows),
            "mean_telemetry": round(fmean(map(frame_score, rows)), 6),
            "repair_check_rate": fmean(map(passed_repair_check, rows)),
        }
        for name, rows in groups.items()
    }


def save(path: Path, obj: dict) -> None:
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run(root: Path, *, smoke: bool, workers: int, timeout: int) -> dict:
    root = root.resolve()
    train = load_task_rows(mode="repair", split="train")
    val = load_task_rows(mode="repair", split="val")
    if smoke:
        train = [t for t in train if t["family_id"] == train[0]["family_id"]]
    if {t["family_id"] for t in train} & {t["family_id"] for t in val}:
        raise ValueError("Train/validation family overlap")
    root.mkdir(parents=True)
    manifest = {
        "status": "running",
        "review": "not_reviewed",
        "manim": version("manim"),
        "python": sys.version,
        "smoke": smoke,
        "workers": workers,
        "timeout": timeout,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "tasks": [t["task_id"] for t in train + val],
    }
    shutil.copyfile(__file__, root / "runner.py")
    save(root / "manifest.json", manifest)
    with (root / "rollouts.jsonl").open("x", encoding="utf-8") as log, ThreadPoolExecutor(workers) as pool:

        def collect(tasks):
            pending = [pool.submit(rollout, t, a, root, timeout) for t in tasks for a in ACTIONS]
            rows = []
            for future in pending:
                row = future.result()
                rows.append(row)
                print(json.dumps(row), file=log, flush=True)
                print(row["path"], row["reward"], row["evidence"].get("error", ""), flush=True)
            return rows

        training = collect(train)
        policy = fit(training)
        save(root / "policy.json", policy)
        validation = collect(val)
    rows = training + validation
    failures = sum(not r["evidence"]["rendered"] for r in rows)
    manifest.update(
        status="completed" if not failures else "failed",
        failures=failures,
        rollouts=len(rows),
        validation=compare(validation, policy),
    )
    write_report(root, manifest, policy, validation)
    save(root / "manifest.json", manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, prog="python -m experiments.prime_rl.local_render")
    parser.add_argument("--smoke", action="store_true", help="Use just the first train family")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--timeout", type=int, default=110, help="Manim seconds per scene")
    parser.add_argument("--out", type=Path, help="New run directory")
    args = parser.parse_args()
    if args.workers < 1 or args.timeout < 1:
        parser.error("workers and timeout must be positive")
    for exe in ("manim", "ffmpeg", "ffprobe", "latex", "dvisvgm"):
        if not shutil.which(exe, path=str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]):
            parser.error(f"Missing executable: {exe}")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    root = (args.out or ROOT / "runs" / "astra" / "render-rl" / stamp).resolve()
    if root.exists():
        parser.error(f"Output already exists: {root}")
    print(root, flush=True)
    result = run(root, smoke=args.smoke, workers=args.workers, timeout=args.timeout)
    print(json.dumps(result["validation"], indent=2))
    return int(bool(result["failures"]))


if __name__ == "__main__":
    raise SystemExit(main())
