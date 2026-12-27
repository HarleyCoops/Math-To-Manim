"""Primary Math-To-Manim command: Astra specialists and jev at every checkpoint."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from astra.client import InitialModelUnavailable
from astra import __version__
from astra.environment import clean_environment
from astra.models import ASTRA_MODELS, CHECKPOINTS, EFFORTS, QUALITIES, REVIEW_MODES, Request
from astra.pipeline import Pipeline
from astra.runs import list_runs
from astra.runtime import setup_runtime, codex_command

def main(argv=None):
    p=argparse.ArgumentParser(prog='math-to-manim',description='Astra-native films with independent jev review at each step.')
    p.add_argument('--version',action='version',version=f'math-to-manim Astra {__version__}')
    commands=p.add_subparsers(dest='command',required=True)
    commands.add_parser('setup',help='Install the pinned Astra Codex runtime')
    commands.add_parser('login',help='Sign in to Codex with ChatGPT')
    run=commands.add_parser('run')
    brief = run.add_mutually_exclusive_group(required=True)
    brief.add_argument('prompt', nargs='?')
    brief.add_argument('--brief-file', type=Path, help='Read the complete UTF-8 brief and source text')
    run.add_argument('--production', choices=['film', 'single'], default='film')
    run.add_argument('--workers', type=int, default=3)
    run.add_argument('--seconds', type=int, default=240, help='Maximum planned film seconds')
    run.add_argument('--acts', type=int, default=8, help='Maximum planned acts')
    factory=commands.add_parser('factory',help='Produce and grade a pinned openai/math benchmark task')
    factory.add_argument('task_id')
    for cmd in (run, factory):
        cmd.add_argument('-q','--quality',choices=QUALITIES,default='h')
        cmd.add_argument('--model',choices=ASTRA_MODELS,default=ASTRA_MODELS[0])
        cmd.add_argument('--fallback-to-6-2',action='store_true',
                         help='Start a fresh Astra 6.2 run if Codex rejects 6.3 at the initial brief')
        cmd.add_argument('--effort',choices=EFFORTS,default='high')
        cmd.add_argument('--max-revisions',type=int,default=6);cmd.add_argument('--no-render',action='store_true')
        cmd.add_argument('--review-mode',choices=REVIEW_MODES,default='advisory')
    local=commands.add_parser('render-existing',help='Render saved scene code with zero model/API calls')
    local.add_argument('run_dir',type=Path)
    local.add_argument('--candidate',type=Path,required=True,help='Saved candidate JSON or scene Python file')
    local.add_argument('-q','--quality',choices=QUALITIES,default='m')
    resume=commands.add_parser('resume');resume.add_argument('run_dir',type=Path)
    resume.add_argument('-q','--quality',choices=QUALITIES,help='Override delivery quality while preserving approved mathematical planning')
    rec=commands.add_parser('recommend',help='Ask real Jev to select a focused Astra investigation')
    rec.add_argument('run_dir',type=Path)
    rec.add_argument('--stage',choices=CHECKPOINTS,required=True)
    rec.add_argument('--attempt',type=int)
    rec.add_argument('--execute',action='store_true',help='Execute a sufficiently confident selection with Astra')
    rec.add_argument('--design',action='store_true',help='Evaluate the detailed artistic and teaching decision map first')
    design_map=commands.add_parser('design-map',help='Print the complete Jev design rubric without API calls')
    design_map.add_argument('--stage',choices=CHECKPOINTS)
    doctor=commands.add_parser('doctor')
    doctor.add_argument('--review-mode',choices=REVIEW_MODES,default='advisory')
    commands.add_parser('runs')
    server=commands.add_parser('serve-mcp',help='Serve the Astra SDK / TypeSafe Jev MCP connection')
    server.add_argument('--transport',choices=['stdio','streamable-http'],default='stdio')
    server.add_argument('--port',type=int,default=8644)
    replay = commands.add_parser('factory-replay', help='Grade a saved Astra submission with the Prime sandbox')
    replay.add_argument('run_dir', type=Path)
    args=p.parse_args(argv)
    if args.command == 'factory-replay':
        import asyncio
        from astra.factory import replay_submission
        result = asyncio.run(replay_submission(args.run_dir))
        print(json.dumps(result, indent=2))
        return 0 if result['sandbox']['rendered'] else 1
    if args.command=='setup':
        print(f'Codex runtime installed: {setup_runtime()}')
        print('Authenticate with: math-to-manim login')
        return 0
    if args.command=='login':
        return subprocess.run(codex_command('login'),env=clean_environment()).returncode
    if args.command=='serve-mcp':
        from astra.mcp_server import main as serve  # needs the optional mcp extra
        serve(args.transport,args.port)
        return 0
    if args.command=='render-existing':
        from astra.local_render import render_existing
        print(json.dumps(render_existing(args.run_dir,args.candidate,args.quality),indent=2))
        return 0
    if args.command=='design-map':
        from astra.design import mapping
        print(json.dumps(mapping(args.stage),indent=2))
        return 0
    if args.command=='recommend':
        from astra.recommend import recommend
        print(json.dumps(recommend(args.run_dir,args.stage,args.attempt,args.execute,args.design),indent=2))
        return 0
    if args.command=='doctor':
        try:
            result=subprocess.run(codex_command('login','status'),env=clean_environment())
        except RuntimeError as exc:
            print(str(exc))
            return 1
        for tool in ['ffmpeg','latex']:
            print(f'{tool}: {shutil.which(tool) or "missing"}')
        if args.review_mode=='off':
            print('TypeSafe: disabled by request; no credential needed')
            return result.returncode
        from astra.jev import load_api_key
        try:
            load_api_key()
            print('TypeSafe: credential configured (not a live authentication check)')
        except RuntimeError:
            print('TypeSafe: missing TYPESAFE_API_KEY')
            return 1
        return result.returncode
    if args.command=='runs':
        for name,manifest in list_runs():print(name,manifest['status'])
        return 0
    if args.command=='resume':
        result=Pipeline().run(None,folder=args.run_dir,render_quality=args.quality)
    else:
        options = dict(model=args.model, quality=args.quality, effort=args.effort, max_revisions=args.max_revisions,
                       render=not args.no_render, review_mode=args.review_mode)
        if args.command == 'factory':
            from astra.factory import task_request
            try:
                request = task_request(args.task_id, **options)
            except ModuleNotFoundError as exc:
                if exc.name != 'm2m_openai_math':
                    raise
                p.error('Install the benchmark with pip install -e environments/m2m_openai_math')
            except ValueError as exc:
                p.error(str(exc))
        else:
            if args.brief_file:
                try:
                    args.prompt = args.brief_file.read_text(encoding='utf-8')
                except (OSError, UnicodeError) as exc:
                    p.error(str(exc))
            request = Request(prompt=args.prompt, production=args.production, workers=args.workers,
                              seconds=args.seconds, acts=args.acts, **options)
        try:
            result = Pipeline().run(request)
        except InitialModelUnavailable:
            if not args.fallback_to_6_2 or request.model != ASTRA_MODELS[0]:
                raise
            print("Codex rejected Astra 6.3 at the initial brief. Starting a new Astra 6.2 run.", file=sys.stderr)
            result = Pipeline().run(request.model_copy(update={"model": ASTRA_MODELS[1]}))
    print(json.dumps(result,indent=2));return 0

if __name__=='__main__':raise SystemExit(main())
