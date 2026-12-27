"""The independent Codex implementation must send the same text as Mythos."""
import asyncio
import json

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from astra.film import acts, film_render, production
from astra.film.act_tools import make_server
from astra.film.stages import STAGES
from astra.models import Request
from mythos import acts as mythos_acts, harness as mythos
from mythos.charter import CINEMATIC_CHARTER


def test_complete_planner_payloads_and_retry(tmp_path):
    request = Request(prompt="Explain the Hopf fibration.\nKeep π and the source verbatim.",
                      seconds=117, acts=5)
    budget = mythos_acts.FilmBudget(seconds=request.seconds, acts=request.acts)
    assert len(STAGES) == len(mythos.STAGES) == 6
    for stage, original in zip(STAGES, mythos.STAGES):
        for field in ('slug', 'artifact', 'manifest_key', 'min_bytes', 'required_list', 'min_items'):
            assert getattr(stage, field) == getattr(original, field)

    prior = {'user_prompt': request.prompt}
    earlier, messages = {}, []
    for index, role in enumerate(mythos.STAGES):
        prompt = mythos.stage_prompt(role, prior, user_prompt=request.prompt,
                                     earlier=earlier, budget=budget.text())
        if index:
            earlier[mythos.STAGES[index - 1].artifact] = prior
        if role.slug == 'math-director':
            bad = dict(formulas=[])
            messages.append((prompt, bad))
            prompt = mythos.retry_prompt(prompt, mythos.validate_stage_artifact(role.slug, bad))
        prior = dict(stage=role.slug, note='α'*540, formulas=[{'id': 'n'}],
                     shots=[{'verb': 'ORBIT'}]*8, scene_name='FixtureStory',
                     acts=[dict(title='One', seconds=20, beats=[dict(verb='ORBIT', s=16.8)])])
        messages.append((prompt, prior))

    class Client:
        def call(self, prompt, **kw):
            expected, response = messages.pop(0)
            assert prompt == CINEMATIC_CHARTER + '\n\n' + expected
            assert kw['plain_text'] and not kw['search'] and kw['agent'] is None
            return production.Reply(content=json.dumps(response))

    dossier, plan = production.plan(Client(), request, tmp_path, {'stages': {}})
    assert not messages and len(dossier) == 6
    original = mythos_acts.plan_film(prior)
    assert acts.coder_system() == mythos_acts.coder_system()
    for tools in [False, True]:
        assert acts.act_prompt(plan, plan.acts[0], dossier, request.prompt, tools=tools) == (
            mythos_acts.act_prompt(original, original.acts[0], dossier, request.prompt, tools=tools))
    for code in (None, 'def act_01(self): pass'):
        assert acts.act_repair_prompt(plan.acts[0], 'overlap', code=code) == (
            mythos_acts.act_repair_prompt(original.acts[0], 'overlap', code=code))


def test_scoped_act_tools(tmp_path, monkeypatch):
    act = acts.Act(1, 'One', 20)
    plan = acts.FilmPlan('TestStory', {}, [act])
    acts.save_plan(tmp_path, plan)
    work = acts.prepare_workspace(tmp_path, plan, act, {'04_math_dossier.json': {'numbers': [1]}})
    server = make_server(work)
    source = 'from mythos_kit import *\ndef act_01(self):\n    self.wait(1)\n'
    calls = []

    def draft(folder, **kw):
        calls.append(folder)
        return film_render.RenderRun([], 0, '', 0, folder/'draft.mp4')

    def frames(video, times, out):
        assert video == work/'draft.mp4' and times == [2, 4]
        out.mkdir(parents=True)
        path = out/'t2.png'
        path.write_bytes(b'image')
        return [(2, path)]

    monkeypatch.setattr(film_render, 'render_draft', draft)
    monkeypatch.setattr(film_render, 'probe', lambda _: film_render.Probe(854, 480, 15, 20))
    monkeypatch.setattr(film_render, 'extract_frames', frames)

    async def exercise():
        async def call(tool, error=False, **kw):
            if error:
                with pytest.raises(ToolError):
                    await server.call_tool(tool, kw)
                return
            result = await server.call_tool(tool, kw)
            assert not result.is_error, result.content
            return result.content[0]

        await call('Read', file_path='../plan.json', error=True)
        await call('Read', file_path='dossier/04_math_dossier.json')
        await call('Write', file_path='draft.py', content=source, error=True)
        await call('Write', file_path='act_01.py', content='import subprocess')
        check = await call('render_draft')
        assert 'Static check failed' in check.text and not calls
        await call('Write', file_path='act_01.py', content=source)
        await call('render_draft')
        listing = await call('extract_frames', times=[2, 4])
        image = await call('Read', file_path=listing.text.split(' -> ')[1])
        assert image.type == 'image' and image.mime_type == 'image/png'
        await call('Edit', file_path='act_01.py', old_string='wait(1)', new_string='wait(2)')
        await call('extract_frames', times=[2, 4], error=True)
        assert calls == [work]

    asyncio.run(exercise())


def test_bridge_sends_unwrapped_planning_text_and_resumes_only_its_act(tmp_path, monkeypatch):
    """Exercise the real Python and JS bridge with the network-facing SDK stubbed."""
    import shutil
    from astra import client
    from astra.film.act_tools import ActSession

    if not shutil.which('node'):
        pytest.skip('requires Node')
    monkeypatch.setenv('CODEX_HOME', str(tmp_path))
    (tmp_path/'config.toml').write_text('[mcp_servers.unrelated]\ncommand="unused"\n')
    monkeypatch.setattr(client, 'runtime_directory', lambda: tmp_path)
    sdk = tmp_path/'node_modules/@openai/codex-sdk'
    sdk.mkdir(parents=True)
    (sdk/'package.json').write_text(json.dumps({
        'version': 'fixture', 'exports': {'.': {'import': './fixture.mjs'}}}))
    (sdk/'fixture.mjs').write_text("""
      import assert from 'node:assert/strict';
      export class Codex {
        constructor({config}) {
          assert.equal(config.features.shell_tool, false);
          assert.equal(config.mcp_servers.unrelated.enabled, false);
          this.coder = Boolean(config.mcp_servers.astra_film);
        }
        startThread(options) { return this.make(options); }
        resumeThread(id, options) { return this.make(options, id); }
        make(options, id) {
          assert.equal(options.webSearchMode, 'disabled');
          assert.equal(options.sandboxMode, 'read-only');
          const coder = this.coder;
          return {id: coder ? 'act-id' : 'plan-id', async runStreamed(input, turn) {
            assert.equal(turn.outputSchema, undefined);
            const prompt = input[0].text;
            assert.equal(coder, prompt !== 'plan');
            assert.equal(id, prompt === 'repair' ? 'act-id' : undefined);
            const text = coder ? 'Draft inspected.' : '{"topic":"curve"}';
            return {events: [
              {type:'thread.started', thread_id: coder ? 'act-id' : 'plan-id'},
              {type:'item.completed', item:{type:'agent_message',text}},
              {type:'turn.completed', usage:{}},
            ]};
          }};
        }
      }
    """)
    sdk_client = client.CodexSDK()
    request = Request(prompt='Explain elliptic curves')
    result = production.session(sdk_client, request, tmp_path, 'planner', 'plan')
    assert json.loads(result.content) == {'topic': 'curve'}
    thread = ActSession(tmp_path)
    for message in ['write', 'repair']:
        report = production.session(sdk_client, request, tmp_path, 'coder', message, agent=thread)
        assert report.content == 'Draft inspected.' and thread.thread_id == 'act-id'


def test_brief_file_preserves_the_source(tmp_path, monkeypatch):
    from astra import cli

    brief = tmp_path/'paper.txt'
    text = "Explain the proof.\n\n" + r"\[x^2+y^2=1\]" + "   π\n"
    brief.write_text(text, encoding='utf8')
    requests = []
    monkeypatch.setattr(cli.Pipeline, 'run', lambda self, req: requests.append(req))
    assert cli.main(['run', '--brief-file', str(brief)]) == 0
    assert requests[0].production == 'film' and requests[0].prompt == text
    with pytest.raises(SystemExit):
        cli.main(['run', 'an extra argument', '--brief-file', str(brief)])
