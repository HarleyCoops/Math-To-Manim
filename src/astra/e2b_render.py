"""Render an accepted Astra scene in an ephemeral E2B sandbox."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import uuid

from astra.models import Artifact, Request
from astra.rendering import check_delivery, validate_source


REMOTE_RENDER = """
import hashlib, json, shutil
from pathlib import Path
from astra.rendering import render
root = Path.cwd()
config = json.loads((root/'config.json').read_text())
video, frames, sheet = render(root, (root/'candidate.py').read_text(), config['quality'], 1,
    scene_class=config['scene_class'], duration_range=config['duration_range'])
shutil.copyfile(video, root/'film.mp4')
shutil.copyfile(sheet, root/'contact_sheet.png')
print(json.dumps(dict(probe=json.loads((sheet.parent/'metadata.json').read_text()),
    frame_count=len(frames), video_sha256=hashlib.sha256(video.read_bytes()).hexdigest())))
"""


def run(folder, quality):
    from e2b import Sandbox

    folder = Path(folder).resolve()
    request = Request.model_validate_json((folder/'request.json').read_bytes())
    artifact = Artifact.model_validate_json((folder/'scene.json').read_bytes())
    task = request.factory_task
    scene_class = (task.get('scene_class') or task['recommended_scene_class']) if task else 'AstraFilm'
    validate_source(artifact.content, scene_class)
    duration_range = (6, 16) if task else (20, 240)
    config = dict(scene_class=scene_class, quality=quality or request.quality, duration_range=duration_range)
    sandbox = Sandbox.create(timeout=2400)
    try:
        # Install native deps before uploading the scene. Credentials stay on the host.
        sandbox.commands.run(
            'apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq '
            'ffmpeg pkg-config build-essential libcairo2-dev libpango1.0-dev python3-dev '
            'python3-venv texlive-latex-extra texlive-fonts-recommended texlive-science dvisvgm',
            user='root', timeout=900)
        cwd = '/home/user/astra-render'
        sandbox.commands.run(f'mkdir -p {cwd}/astra && python3 -m venv {cwd}/venv && '
                             f'{cwd}/venv/bin/pip install manim==0.19.0', timeout=600)
        for name in ('rendering.py', 'render_worker.py', 'environment.py'):
            sandbox.files.write(f'{cwd}/astra/{name}', Path(__file__).with_name(name).read_bytes())
        sandbox.files.write(f'{cwd}/candidate.py', artifact.content)
        sandbox.files.write(f'{cwd}/config.json', json.dumps(config))
        sandbox.files.write(f'{cwd}/render.py', REMOTE_RENDER)
        result = sandbox.commands.run('venv/bin/python render.py', cwd=cwd, timeout=840)
        evidence = json.loads(result.stdout.strip().splitlines()[-1])
        check_delivery(evidence['probe'], config['quality'])
        duration = float(evidence['probe']['format']['duration'])
        if not duration_range[0] <= duration <= duration_range[1] or evidence['frame_count'] != 12:
            raise ValueError('Unexpected duration or frame count')
        dest = folder / ('e2b-' + uuid.uuid4().hex[:12])
        with tempfile.TemporaryDirectory(dir=folder) as staging:
            output = Path(staging)/'delivery'
            output.mkdir()
            for name in ('film.mp4', 'contact_sheet.png'):
                data = sandbox.files.read(f'{cwd}/{name}', format='bytes')
                (output/name).write_bytes(data)
            if hashlib.sha256((output/'film.mp4').read_bytes()).hexdigest() != evidence['video_sha256']:
                raise ValueError('Downloaded video hash mismatch')
            evidence.update(sandbox_id=sandbox.sandbox_id, source_sha256=hashlib.sha256(
                artifact.content.encode()).hexdigest(), scene_class=scene_class, review_status='not_reviewed')
            (output/'render.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
            output.rename(dest)
        return dest
    finally:
        sandbox.kill()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_dir', type=Path)
    parser.add_argument('-q', '--quality', choices=('l', 'm', 'h'))
    args = parser.parse_args()
    print(run(args.run_dir, args.quality))


if __name__ == '__main__':
    main()
