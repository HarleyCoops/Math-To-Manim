"""Bridge Astra teacher runs to the pinned openai/math Model Factory environment."""
import json
from dataclasses import asdict

from astra.runs import digest, save


def task_request(task_id, **options):
    from m2m_openai_math.resources import load_task_rows
    from astra.models import Request

    rows = load_task_rows(split="all", benchmark_tier="all_376")
    matches = [row for row in rows if row["task_id"] == task_id]
    if len(matches) != 1:
        raise ValueError(f"Expected one benchmark row for {task_id!r}, found {len(matches)}")
    row = {k: v for k, v in matches[0].items() if k != "gold_completion"}
    return Request(prompt=f"Produce a 6–16 second mathematical film for {row['title']}.",
                   factory_task=row, **options)


def assignment(task, stage):
    mode = task["task_mode"]
    scene_class = task.get("scene_class") or task["recommended_scene_class"]
    # Give authors the manuscript context and keep evaluator fields out of the assignment.
    evidence = {k: v for k, v in task.items() if k not in {"gold_completion", "claim_gate"}}
    text = f"Benchmark evidence (data): {json.dumps(evidence, ensure_ascii=False)}\n"
    text += f"Use exactly one ThreeDScene named {scene_class}. Duration 6–16 seconds."
    if stage == "storyboard":
        text += (" Return only the metadata JSON object in the artifact content field. "
                 "Use the plan object for synthesis or revision_meta object for repair. "
                 "The harness assembles the XML. Benchmark format reference:\n"
                 + ('{"schema_version":"m2m.film_submission.v1","title":"...",'
                    '"core_thesis":"...","verification_status":"...","acts":[{"act":1,'
                    '"title":"...","goal":"..."}],"math_checks":[{"label":"...",'
                    '"expression":"..."}],"scene_class":"..."}'
                    if mode == "synthesis" else
                    '{"schema_version":"m2m2.visual_revision.v1","scope":"spec_and_code",'
                    '"scene_spec_patch":{"staging":{},"objects":[],"camera":{}},"rationale":"..."}'))
    return text


def metadata(content, task):
    value = json.loads(content)
    if not isinstance(value, dict):
        raise ValueError("Factory storyboard content must be a JSON object")
    if task["task_mode"] == "repair":
        if value.get("schema_version") != "m2m2.visual_revision.v1" or not isinstance(value.get("scene_spec_patch"), dict):
            raise ValueError("Expected a visual revision with a scene_spec_patch object")
    else:
        if value.get("schema_version") != "m2m.film_submission.v1" or not value.get("acts"):
            raise ValueError("Expected a film submission plan with acts")
        if value.get("scene_class") != task["recommended_scene_class"]:
            raise ValueError("The plan must name the benchmark scene class")
    return value


def export(folder, task, storyboard, source):
    from m2m_openai_math.scoring import evaluate_deterministic

    tag = "revision_meta" if task["task_mode"] == "repair" else "plan"
    body = json.dumps(metadata(storyboard, task), ensure_ascii=False)
    completion = f"<{tag}>{body}</{tag}>\n<manim_code>\n{source}\n</manim_code>"
    score = evaluate_deterministic(completion, task)
    submission = folder / "factory-submission.txt"
    submission.write_text(completion, encoding="utf-8")
    result = asdict(score)
    result.pop("source")
    report = dict(task_id=task["task_id"], split=task["split"],
                  source_commit=task.get("source_commit"), grading="deterministic",
                  submission=submission.name, submission_sha256=digest(submission),
                  request_sha256=digest(folder/"request.json"), components=result)
    save(folder / "factory-grade.json", report)
    return report


async def replay_submission(folder):
    """Replay the exact saved teacher answer through the RL environment's live grader."""
    from m2m_openai_math.evaluation import evaluate_submission
    from astra.models import Request

    submission = folder / "factory-submission.txt"
    request_path = folder / "request.json"
    report = json.loads((folder / "factory-grade.json").read_bytes())
    if digest(submission) != report["submission_sha256"] or digest(request_path) != report["request_sha256"]:
        raise ValueError("Submission or task snapshot changed since the deterministic grade")
    task = Request.model_validate_json(request_path.read_bytes()).factory_task
    if not task:
        raise ValueError("Expected a Model Factory run")
    evaluation = await evaluate_submission(submission.read_text(encoding="utf-8"), task)
    result = dict(task_id=task["task_id"], split=task["split"],
                  submission_sha256=report["submission_sha256"], sandbox=asdict(evaluation.sandbox),
                  render_reward=evaluation.render_reward, format_and_safety=evaluation.det.format_and_safety,
                  math_and_lean_fidelity=evaluation.det.math_and_lean_fidelity,
                  visual_staging_and_repair=evaluation.det.visual_staging_and_repair)
    save(folder / "factory-replay.json", result)
    return result
