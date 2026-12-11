"""Bundle the Astra wheel with the exact repository Model Factory taskset."""
import argparse
import hashlib
import subprocess
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def build(root, wheel_dir):
    version = tomllib.loads((root/'pyproject.toml').read_text(encoding='utf-8'))['project']['version']
    wheel = wheel_dir / f'math_to_manim-{version}-py3-none-any.whl'
    destination = root/'deployment/astra63'
    entries = {wheel.name: wheel.read_bytes(), 'README.md': (destination/'README.md').read_bytes(),
               'LICENSE': (root/'LICENSE').read_bytes()}
    env = Path('environments/m2m_openai_math')
    paths = subprocess.check_output(['git', 'ls-files', '-z', env.as_posix()], cwd=root)
    for name in paths.decode().split('\0'):
        if name:
            entries[Path(name).relative_to(env.parent).as_posix()] = (root/name).read_bytes()
    entries['SHA256SUMS'] = ''.join(f'{hashlib.sha256(data).hexdigest()}  {name}\n'
                                    for name, data in sorted(entries.items())).encode()
    archive = destination/f'math-to-manim-astra63-{version}.zip'
    with ZipFile(archive, 'w', compression=ZIP_DEFLATED) as out:
        for name, data in sorted(entries.items()):
            out.writestr(name, data)
    return archive


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('wheel_dir', type=Path)
    print(build(Path(__file__).resolve().parents[1], parser.parse_args().wheel_dir))
