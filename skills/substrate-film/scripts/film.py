"""Rehearse the original operator chain or guide a new session, without a backend."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

OPERATOR = 'scripts/operate_mythos_chain.py'
SHOW = 'docs/showcase/the-sixth-expert'
SCENE = 'mythos_scene.py'
PINS = {
    'operator': 'b326e5e0cae3abfdcdf772ff22b306094e9df843d39148bd061ee133a145b91e',
    'mythos': '6d91bdc75bbbefc912a216b8bc453745c56ef8545b636256ee47c891e0415c6b',
    'showcase': 'a2f94173f2165f0d490afacba6a1f8f4e8fd92b75f54e4ffaf22220863eb2e4e',
    'CSV': '1327580702bdbcbf848149a5a3f277f2ee29a19673e64d88f5aab714de88d3b9',
    'prompts': 'd1f8d78a2d9ab0b170cd279309125cecb5c707ad0b182b784b743f71e4b35639',
    'master': '7f3930bda71f4e972fd908d04c324dabb892b5f5465407b2f3c7a784284e2701',
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def pin(label, value):
    require(value == PINS[label], f'{label} fingerprint mismatch: use the pinned sources')


def tree(path, pattern='**/*'):
    files = sorted(p for p in path.glob(pattern) if p.is_file() and '__pycache__' not in p.parts)
    data = ''.join(f'{f.relative_to(path)}:{digest(f)}\n' for f in files)
    return hashlib.sha256(data.encode()).hexdigest()


def probe(movie, env):
    raw = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_type,codec_name,width,height,r_frame_rate,duration,nb_frames',
        '-of', 'json', str(movie)], env=env)
    streams = json.loads(raw)['streams']
    require(len(streams) == 1 and streams[0]['codec_type'] == 'video', 'Expected one silent video')
    video = streams[0]
    require(int(video['nb_frames']) > 1 and float(video['duration']) > 0, 'Empty film')
    video['sha256'] = digest(movie)
    return video


def check_master(movie, env):
    pin('master', digest(movie))
    v = probe(movie, env)
    require((v['width'], v['height'], v['r_frame_rate'], v['nb_frames']) ==
            (1280, 720, '30/1', '6517'), 'Unexpected reference stream')
    return v


def operator(repo, job, stages, quality, label):
    # Copy only the pinned code to a clean cwd. Mythos reads .env at import.
    # mkdtemp normalizes '..'; use the same base for relative receipt paths.
    job = job.resolve()
    sandbox = Path(tempfile.mkdtemp(prefix='operator-', dir=job))
    (sandbox / 'scripts').mkdir()
    shutil.copyfile(repo / OPERATOR, sandbox / OPERATOR)
    shutil.copytree(repo / 'src/mythos', sandbox / 'src/mythos',
                    ignore=shutil.ignore_patterns('__pycache__'), symlinks=True)
    require(not any(p.is_symlink() for p in sandbox.rglob('*')), 'Unexpected symlink in harness')
    pin('operator', digest(sandbox / OPERATOR))
    pin('mythos', tree(sandbox / 'src/mythos'))
    require(not any(p.is_symlink() for p in stages.iterdir()), 'Unexpected stage symlink')
    env = child_env(sandbox)
    if quality:
        cfg = sandbox / '.config/manim/manim.cfg'
        cfg.parent.mkdir(parents=True)
        cfg.write_text('[CLI]\nnotify_outdated_version = False\nrenderer = cairo\n')
        subprocess.run([sys.executable, '-IB', '-c',
                        'import manim; import sys; sys.exit(0 if manim.__version__ == "0.20.1" and manim.config.renderer.value == "cairo" and not manim.config.notify_outdated_version else "Need Manim CE 0.20.1, Cairo, offline version check")'],
                       cwd=sandbox, env=env, check=True)
    runs = sandbox / 'runs'
    command = [sys.executable, '-IB', str(sandbox / OPERATOR), str(stages),
               '--runs-dir', str(runs), '--model', label]
    if quality:
        command.extend(['--render', '-q', quality])
    rc = subprocess.run(command, cwd=sandbox, env=env).returncode
    if rc:
        raise SystemExit(2 if rc == 2 and (stages / 'NEXT_PROMPT.txt').exists() else 1)
    run, = runs.glob('*')
    m = json.loads((run / 'manifest.json').read_bytes())
    validation = json.loads((run / 'validation.json').read_bytes())
    require(m['static_check']['passed'] and len(m['stages']) == 7 and
            m['status']['run'] == 'completed' and digest(run / SCENE) ==
            validation['source_sha256'] == digest(stages / SCENE), 'Incomplete run or source mismatch')
    result = {'scene': m['scene_name'], 'source_sha256': digest(run / SCENE),
              'run': str(run.relative_to(job)), 'render': None}
    if quality:
        require(m['status']['outcome'] == 'film_ready' and m['renders'][-1]['exit_code'] == 0,
                'Manifest has no finished film')
        film, = [f for f in (run / 'media').rglob(m['scene_name'] + '.mp4')
                 if 'partial_movie_files' not in f.parts]
        video = probe(film, env)
        expected = {'m': (1280, 720, '30/1'), 'l': (854, 480, '15/1')}
        require((video['width'], video['height'], video['r_frame_rate']) == expected[quality],
                'Unexpected render dimensions or frame rate')
        result['render'] = dict(video, file=str(film.relative_to(job)))
        print('Rendered:', film)
    return result, run


def child_env(root):
    return dict(HOME=str(root), TMPDIR=str(root), XDG_CONFIG_HOME=str(root / '.config'),
                LANG='C.UTF-8', PATH=os.environ.get('PATH', os.defpath),
                OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['replay', 'start', 'next'])
    p.add_argument('job', type=Path)
    p.add_argument('--repo', type=Path, default=Path('frozen'))
    p.add_argument('--csv', type=Path, default=Path('evidence/geometry.csv'))
    p.add_argument('--brief', type=Path)
    opts = p.add_mutually_exclusive_group()
    opts.add_argument('--crossing', action='store_true', help='Render only the hinge act from a copy')
    opts.add_argument('--render', choices=['l', 'm'], help='Execute reviewed scene code')
    a = p.parse_args()
    require((a.mode == 'start') == bool(a.brief), 'Use --brief only and always with start')
    require(not a.crossing or a.mode == 'replay', 'Crossing preview is reference-specific')
    job, repo = a.job.absolute(), a.repo.resolve()
    stages = job / 'stages'
    if a.mode != 'next':
        job.mkdir(parents=True, exist_ok=False)
        stages.mkdir()
    else:
        require(stages.is_dir() and not stages.is_symlink() and (job / 'new-film').is_file(),
                'Resume only a trusted new-film job created with start')
    verify = a.mode == 'replay'
    if a.mode == 'start':
        require(a.brief.read_text(encoding='utf-8').strip(), 'Empty brief')
        shutil.copyfile(a.brief, stages / 'prompt.txt')
        (job / 'new-film').touch(exist_ok=False)
    if verify:
        reference = repo / SHOW
        pin('showcase', tree(reference))
        pin('CSV', digest(a.csv))
        env = child_env(job)
        master = check_master(reference.parent / 'assets/the-sixth-expert.mp4', env)
        subprocess.run([sys.executable, '-IB', str(reference / 'verify.py'), str(a.csv.resolve())],
                       cwd=job, env=env, check=True)
        for f in [reference / 'prompt.txt', *sorted(reference.glob('0[1-6]_*.json')), reference / SCENE]:
            shutil.copyfile(f, stages / f.name)
    result, run = operator(repo, job, stages, a.render,
                           'Saved operator replies (replay)' if verify else 'Current operator session')
    result['prompt_count'] = len(list(run.glob('*.prompt.txt')))
    if verify:
        pin('prompts', tree(run, '*.prompt.txt'))
        result.update(original=master, prompt_sha256=PINS['prompts'], csv_sha256=PINS['CSV'])
        print('All seven prompts match the original operator run.')
        if a.render:
            require(abs(float(result['render']['duration']) - float(master['duration'])) < 5,
                    'Check runtime: reference render is unexpectedly short or long')
        if a.crossing:
            preview = job / 'preview'
            shutil.copytree(stages, preview)
            source = (preview / SCENE).read_text(encoding='utf-8')
            anchor = 'for idx,act in enumerate(self.acts):\n            self.station(idx)'
            require(source.count(anchor) == 1, 'Unknown act layout')
            source = source.replace(anchor, 'for idx,act in [(4,self.sheets)]:\n            self.a=idx+1')
            (preview / SCENE).write_text(source, encoding='utf-8')
            result['preview'], _ = operator(repo, job, preview, 'l', 'Act 5 only, translated to origin')
    receipt = job / 'receipt.json' if verify else run / 'receipt.json'
    with receipt.open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2)
    print('Receipt:', receipt)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
