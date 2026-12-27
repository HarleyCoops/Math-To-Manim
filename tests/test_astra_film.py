"""Offline production contract. No login, no live authors, no external service."""
from pathlib import Path
import json
import pytest

from astra.film import acts, film_render
from astra.film.production import Reply, Inspection
from astra.film.stages import STAGES, validate_stage_artifact
from astra.models import Request, Assessment
from astra.pipeline import Pipeline


class FixtureClient:
    def __init__(self):
        self.planners = []
        self.inspections = []
        self.coded = []
        self.threads = {}

    def call(self, prompt, *, output, cwd, schema, model, images=(), **kw):
        assert model == 'gpt-6.3-astra'
        if schema is Assessment:
            assert len(images) == 6
            return Assessment(mathematics=1, pedagogy=1, visual_design=1, implementation=1,
                              verified=True, defects=[], feedback='fixture', limitations=[],
                              evidence=kw['evidence_paths'], repair_stage='scene')
        if schema is Inspection:
            assert 'MATH DOSSIER' in prompt and 'Respond with exactly one fenced' not in prompt
            assert len(images) == 6 and all(p.exists() for p in images)
            self.inspections.append(cwd.name)
            reject = cwd.name == 'act_01' and self.inspections.count(cwd.name) == 1
            return Inspection(approved=not reject, feedback='correct the first act')
        assert schema is Reply
        if cwd.name.startswith('act_'):
            self.coded.append(cwd.name)
            assert (cwd/'dossier/04_math_dossier.json').exists()
            source = (f'from mythos_kit import *\ndef {cwd.name}(self):\n'
                      '    self.add(Cube().move_to(self.S))\n'
                      '    self.cam(phi=60, theta=-60, run_time=1)\n')
            agent = kw.get('agent')
            if agent is None:
                return Reply(content=source)
            assert agent.work == cwd
            if cwd.name in self.threads:
                assert agent is self.threads[cwd.name]
                assert 'correct the first act' in prompt
            else:
                assert 'call render_draft' in prompt and 'FILES IN YOUR FOLDER' in prompt
                self.threads[cwd.name] = agent
            (cwd/f'{cwd.name}.py').write_text(source)
            return Reply(content='Draft inspected.')
        stage = STAGES[len(self.planners)]
        assert output.name.startswith(stage.stem)
        assert 'CAMERA IS THE NARRATOR' in prompt
        assert '70-100' not in prompt
        self.planners.append(stage.slug)
        return Reply(content=json.dumps(dict(notes='a'*560, formulas=[{'id':'f'}],
            shots=[{'verb':'ORBIT'}]*8, scene_name='FixtureFilm',
            acts=[dict(title=f'Act {i}', seconds=10, beats=[dict(verb='ORBIT', s=6.8)])
                  for i in (1, 2)])))


def test_six_planners_and_resume(tmp_path):
    sdk = FixtureClient()
    pipe = Pipeline(sdk, tmp_path)
    request = Request(prompt='A film about cubes', review_mode='off', render=False)
    result = pipe.run(request)
    assert sdk.planners == ['intent', 'cartographer', 'curriculum', 'math-director',
                            'cinematographer', 'scene-composer']
    assert sorted(sdk.coded) == ['act_01', 'act_02']
    folder = Path(result['run_dir'])
    compile((folder/'scene.py').read_text(encoding='utf8'), 'scene.py', 'exec')
    assert result['status'] == 'completed' and 'video' not in result
    assert pipe.run(None, folder=folder) == result


def test_missing_and_short_shot_lists():
    for shots in [None, [], [{}]*7]:
        assert validate_stage_artifact('cinematographer', dict(shots=shots, note='a'*800))


def test_no_render_credentials(monkeypatch, tmp_path):
    monkeypatch.setenv('TYPESAFE_API_KEY', 'test')
    monkeypatch.setenv('OPENAI_API_KEY', 'test')
    def check(*args, **kwargs):
        assert 'TYPESAFE_API_KEY' not in kwargs['env']
        assert 'OPENAI_API_KEY' not in kwargs['env']
        raise StopIteration
    monkeypatch.setattr(film_render.subprocess, 'run', check)
    with pytest.raises(StopIteration):
        film_render.run_manim(tmp_path, scene_file='draft.py', scene_name='Draft',
                              media_subdir='media', timeout=10)


def test_draft_repair_and_join(tmp_path, monkeypatch):
    sdk = FixtureClient()
    def frames(video, times, out_dir, **kwargs):
        out_dir.mkdir(exist_ok=True)
        paths = []
        for i, t in enumerate(times):
            path = out_dir/f'{i}.png'
            path.write_bytes(b'x'*4000)
            paths.append((t, path))
        return paths

    def render(work, **kwargs):
        video = work/'draft.mp4'
        video.write_bytes(b'draft')
        return film_render.RenderRun([], 0, '', 0, video)

    def segments(folder, **kwargs):
        assert kwargs['acts'] == [1, 2]
        return [film_render.Segment(n, 0, '', 0, folder/f'{n}.mp4') for n in kwargs['acts']]

    def join(files, out, **kwargs):
        assert [p.name for p in files] == ['1.mp4', '2.mp4']
        out.write_bytes(b'test')
        return 0, ''

    def probe(path):
        return film_render.Probe(1920, 1080, 60, 10, 1200 if path.name=='FixtureFilm.mp4' else 604)
    for method, stub in [('extract_frames', frames), ('render_draft', render),
                         ('render_segments', segments), ('join_segments', join), ('probe', probe)]:
        monkeypatch.setattr(film_render, method, stub)
    state = Pipeline(sdk, tmp_path).run(Request(prompt='A film about cubes', review_mode='off'))
    assert state['status'] == 'completed'
    assert state['review_status'] == 'astra_only'
    assert sorted(sdk.inspections) == sorted(sdk.coded) == ['act_01', 'act_01', 'act_02']
    assert all(not a.get('fallback') for a in state['acts'])
    assert state['video'] == 'FixtureFilm.mp4'

def test_act_contract_checks_nested_imports():
    act = acts.Act(1, 'One', 20, [])
    errors = acts.check_act_source(act, 'def act_01(self):\n    import subprocess\n')
    assert any('subprocess' in error for error in errors)


def test_film_request_and_source_reuse(tmp_path):
    sdk = FixtureClient()
    pipe = Pipeline(sdk, tmp_path)
    state = pipe.run(Request(prompt='A film about cubes', review_mode='off', render=False))
    root = Path(state['run_dir'])
    state['status'] = 'failed'
    (root/'manifest.json').write_text(json.dumps(state))
    assert pipe.run(None, folder=root)['status'] == 'completed'
    assert len(sdk.coded) == 2
    assert len(sdk.planners) == 6
    request = root/'request.json'
    request.write_text(request.read_text().replace('cubes', 'spheres'))
    with pytest.raises(ValueError, match='Request changed'):
        pipe.run(None, folder=root)


def test_resume_preserves_rejected_source_and_feedback(tmp_path):
    sdk = FixtureClient()
    pipe = Pipeline(sdk, tmp_path)
    state = pipe.run(Request(prompt='A film about cubes', review_mode='off', render=False))
    root = Path(state['run_dir'])
    plan = acts.load_plan(root)
    for act in plan.acts:
        work = acts.act_dir(root, act)
        saved = json.loads((work/'state.json').read_text())
        source = (work/f'{act.name}.py').read_text()
        saved['sha256'] = acts.source_key(plan, source, legacy=True)
        if act.n == 2:
            saved.update(ok=False, problem='Restore the eighth star')
        (work/'state.json').write_text(json.dumps(saved))
    state['status'] = 'failed'
    (root/'manifest.json').write_text(json.dumps(state))
    call = sdk.call

    def inspect(prompt, **kwargs):
        assert kwargs['cwd'].name == 'act_02'
        assert 'Restore the eighth star' in prompt and source.strip() in prompt
        return call(prompt, **kwargs)

    sdk.call = inspect
    result = pipe.run(None, folder=root)
    assert result['acts'][0]['reused']
    assert len(sdk.coded) == 3
