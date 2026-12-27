"""Six planners, independent act coders, draft inspection and an FFmpeg join."""
import json
from dataclasses import asdict
from datetime import datetime, timezone
from uuid import uuid4

from astra.models import Artifact, StrictModel
from astra.render_worker import PROFILES
from astra.runs import digest, save

from . import acts, film_render
from .act_tools import ActSession
from .charter import CINEMATIC_CHARTER, extract_json_object
from .planning import retry_prompt, stage_prompt
from .scene_checks import validate_manim_code_report
from .stages import STAGES, validate_stage_artifact


class Reply(StrictModel):
    content: str


class Inspection(StrictModel):
    approved: bool
    feedback: str


def log(message):
    print(message, flush=True)


def session(client, request, cwd, name, prompt, schema=Reply, images=(), agent=None):
    output = cwd / 'attempts' / f'{name}-{uuid4().hex[:10]}.json'
    output.parent.mkdir(exist_ok=True)
    result = client.call(prompt, cwd=cwd, output=output, schema=schema, images=images,
                         search=False, model=request.model, effort=request.effort,
                         plain_text=schema is Reply, agent=agent)
    save(output, result.model_dump())
    return result


def plan(client, request, folder, state):
    dossier = {}
    prior = {'user_prompt': request.prompt}
    budget = acts.FilmBudget(seconds=request.seconds, acts=request.acts)
    for index, stage in enumerate(STAGES):
        path = folder / stage.artifact
        saved = state['stages'].get(stage.slug)
        if saved:
            if digest(path) != saved['sha256']:
                raise ValueError(f'{stage.artifact} changed. Start a new run.')
            prior = dossier[path.name] = json.loads(path.read_text(encoding='utf8'))
            continue
        log(f'Planner {index+1}/6: {stage.slug}')
        earlier = {s.artifact: dossier[s.artifact] for s in STAGES[:max(0, index-1)]}
        base = stage_prompt(stage, prior, user_prompt=request.prompt,
                            earlier=earlier, budget=budget.text())
        problem = None
        for attempt in range(2):
            prompt = retry_prompt(base, problem) if problem else base
            # Exactly the payload Mythos sends to its Codex backend. The model
            # returns the stage object directly. Only the local ledger wraps it.
            result = session(client, request, folder, stage.stem,
                             CINEMATIC_CHARTER + '\n\n' + prompt)
            try:
                candidate = extract_json_object(result.content)
                problem = validate_stage_artifact(stage.slug, candidate)
                if not problem and stage == STAGES[-1]:
                    problem = acts.spec_problem(candidate, budget, request.prompt)
            except (ValueError, RuntimeError, TypeError) as exc:
                problem = str(exc)
            if not problem:
                break
            log(f'{stage.slug}: {problem}')
        if problem:
            raise ValueError(f'{stage.slug}: {problem}')
        save(path, candidate)
        prior = dossier[path.name] = candidate
        state['stages'][stage.slug] = dict(artifact=path.name, sha256=digest(path))
        save(folder / 'manifest.json', state)
    return dossier, acts.plan_film(prior)


def act_runner(client, request):
    def code(builder, act, work, prompt):
        record = acts.ActRecord(act.n, act.title, act.seconds, driver='codex-sdk')
        path = builder.source_path(act)
        agent = ActSession(work) if builder.render_drafts else None
        task = acts.coder_system() + '\n\n' + prompt
        repair = builder.previous_repair(act)
        if repair:
            task += '\n\n' + repair
        for i in range(builder.max_repairs + 1):
            log(f'{act.name}: coding pass {i+1}')
            reply = session(client, request, work, 'coder', task, agent=agent)
            if agent is None:
                # Source-only mode follows the Mythos text driver.
                text = reply.content.strip()
                if text.startswith(('~~~', chr(96)*3)):
                    text = '\n'.join(text.splitlines()[1:-1])
                path.write_text(text + '\n', encoding='utf8')
            # The tool-enabled coder returns a short report. Only the file it
            # wrote through Write/Edit can enter the pipeline.
            source = path.read_text(encoding='utf8') if path.is_file() else ''
            if source:
                (work/'attempts'/f'source-{uuid4().hex}.py').write_text(source, encoding='utf8')
            record.attempts += 1
            verdict = builder.verify(act)
            save(work / 'attempts' / f'verdict-{uuid4().hex}.json', asdict(verdict))
            problem = verdict.problem
            if verdict.ok and builder.render_drafts:
                frames = [work / 'verify_frames' / name for name in verdict.frames]
                if len(frames) < 6:
                    raise RuntimeError(f'{act.name}: missing draft frames')
                evidence = work / 'attempts' / uuid4().hex
                evidence.mkdir()
                for frame in frames:
                    (evidence / frame.name).write_bytes(frame.read_bytes())
                review = session(client, request, work, 'inspection',
                    CINEMATIC_CHARTER + '\n\n' + acts.act_prompt(
                        builder.plan, act, builder.dossier, request.prompt, tools=None) +
                    '\nInspect the six attached draft frames and the actual source below. '
                    'Report approval and concrete fixes in feedback. Check geometry, captions, '
                    'camera, clipping, timing, overlaps and mathematical fidelity. Do not edit.\n'
                    + source, Inspection, images=sorted(evidence.glob('*.png')))
                if not review.approved:
                    problem = review.feedback or 'Draft inspection rejected this act.'
            if verdict.ok and not problem:
                record.ok = True
                record.draft_seconds = verdict.duration_s
                return record
            log(f'{act.name}: {problem}')
            task = acts.act_repair_prompt(act, problem or 'Invalid draft',
                                          code=None if agent else source)
            if agent is None:
                task = acts.coder_system() + '\n\n' + prompt + '\n\n' + task
        record.problem = problem
        return record
    return code


def assemble(folder, builder, request, state):
    source = acts.assemble_scene(builder.plan, builder.sources(), prompt=request.prompt)
    scene = folder / 'scene.py'
    scene.write_text(source, encoding='utf8')
    report = validate_manim_code_report(source, prompt=request.prompt)
    save(folder / 'validation.json', asdict(report))
    if not report.valid:
        raise ValueError(report.errors)
    save(folder / 'scene.json', Artifact(summary=builder.plan.scene_name, content=source,
                                        checks=[], sources=[]).model_dump())
    state['scene_sha256'] = digest(scene)


def deliver(folder, builder, request, state):
    plan = builder.plan
    for attempt in range(request.max_revisions + 1):
        assemble(folder, builder, request, state)
        save(folder / 'manifest.json', state)
        if not request.render:
            return
        segments = film_render.render_segments(folder, scene_file='scene.py',
            scene_name=plan.scene_name, acts=[a.n for a in plan.acts], quality=request.quality,
            timeout=1800, workers=builder.workers, keys=builder.keys(), log=log)
        broken = [s for s in segments if s.exit_code or not s.video]
        if not broken:
            break
        if attempt == request.max_revisions or any(s.timed_out for s in broken):
            raise RuntimeError(broken[0].output[-2000:])
        for segment in broken:
            act = plan.acts[segment.act-1]
            work = acts.act_dir(folder, act)
            prompt = acts.act_prompt(plan, act, builder.dossier, request.prompt, tools=True)
            prompt += '\n' + acts.act_repair_prompt(act, segment.output)
            record = builder._save(act, builder.agent_runner(builder, act, work, prompt))
            state['acts'][act.n-1] = record.to_dict()
            if not record.ok:
                raise RuntimeError(record.problem)
    video = folder / (plan.scene_name + '.mp4')
    fps = film_render.QUALITY_FPS[request.quality]
    code, output = film_render.join_segments([s.video for s in segments], video, fps=fps)
    (folder / 'join.log').write_text(output, encoding='utf8')
    if code:
        raise RuntimeError(output[-2000:])
    probe = film_render.probe(video)
    counts = [film_render.probe(s.video).frames - film_render.SETUP_FRAMES for s in segments]
    state['segment_seconds'] = [count / fps for count in counts]
    expected = sum(counts)
    if (probe.width, probe.height, probe.fps) != PROFILES[request.quality]:
        raise ValueError(f'Wrong film delivery profile: {probe}')
    if probe.frames != expected or expected <= 0:
        raise ValueError(f'Joined film does not match segments: {probe}, expected {expected}')
    save(folder / 'metadata.json', asdict(probe))
    state.update(video=video.name, video_sha256=digest(video), metadata=asdict(probe))
    return video


def produce(pipeline, request, folder, jev):
    manifest = folder / 'manifest.json'
    state = json.loads(manifest.read_text(encoding='utf8'))
    key = digest(folder / 'request.json')
    if state.get('request_sha256', key) != key:
        raise ValueError('Request changed. Start a new run.')
    if state['status'] == 'completed':
        if not request.render or digest(folder / state['video']) == state['video_sha256']:
            return state
        raise ValueError('Completed film changed')
    state.update(status='running', production='film', request_sha256=key, error=None)
    save(manifest, state)
    try:
        dossier, film = plan(pipeline.client, request, folder, state)
        builder = acts.ActBuilder(run_dir=folder, plan=film, dossier=dossier,
            prompt=request.prompt, agent_runner=act_runner(pipeline.client, request),
            workers=request.workers, max_repairs=request.max_revisions,
            render_drafts=request.render, log=log)
        records = builder.build()
        state['acts'] = [r.to_dict() for r in records]
        if not records or any(not r.ok or r.fallback for r in records):
            raise RuntimeError('Unfinished acts. See acts/*/state.json and resume.')
        video = deliver(folder, builder, request, state)
        if video:
            t = 0
            times = []
            for duration in state['segment_seconds']:
                times.extend(t + duration * f for f in (.25, .55, .8))
                t += duration
            frames = [p for _, p in film_render.extract_frames(video, times, folder/'frames')]
            if len(frames) != len(times):
                raise RuntimeError('Missing final frames')
            paths = [folder / name for name in dossier] + [folder/'scene.py', folder/'metadata.json']
            index = len(state['events']) + 1
            review = pipeline._judge(jev, folder, request, 'render', paths + frames, frames, index)
            state['events'].append(dict(stage='render', review=review.model_dump()))
            if request.review_mode == 'gated' and not review.approved:
                raise RuntimeError('Gated render rejected: ' + str(review))
            state['review_status'] = {'off':'astra_only','advisory':'advisory',
                                      'gated':'approved'}[request.review_mode]
        state.update(status='completed', completed_utc=datetime.now(timezone.utc).isoformat())
    except Exception as exc:
        state.update(status='failed', error=str(exc))
        raise
    finally:
        save(manifest, state)
    return state
