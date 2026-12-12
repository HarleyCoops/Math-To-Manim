#!/usr/bin/env bash
# Run from the Ubuntu checkout containing the original Family 382 source bundle.
set -euo pipefail
cd "$(dirname "$0")/.."
source "$HOME/.venvs/math-to-manim-astra63/bin/activate"
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
python -m astra.cli doctor --review-mode off
mkdir -p runs/astra
exec 9>runs/astra/family382-film.lock
flock -n 9 || exit 1
python -u - <<'PY' 2>&1 | tee -a runs/astra/family382-film.log
from pathlib import Path
from astra.models import Request
from astra.pipeline import Pipeline
from astra.runs import create_run, run_folder, digest

sources = Path('papers/transcendence-382').resolve(strict=True)
marker = Path('runs/astra/family382-film.id')
if marker.exists():
    folder = run_folder(marker.read_text().strip())
else:
    prompt = (sources/'prompt_film.txt').read_text(encoding='utf-8-sig')
    prompt += f"""
    Source files are under {sources}. Use only family-382-catalogue.md, preprints/ and lean/
    in that directory. Use the catalogue's openai/math revision. Do not use any previous
    productions, logs or other prompts. Verify the scope of each claim. A Lean statement
    containing sorry is not a checked proof. Treat the papers as preprint claims.
    """
    request = Request(prompt=prompt, production='film', quality='h', effort='high',
                      model='gpt-6.3-astra', review_mode='off', max_revisions=3)
    folder, _ = create_run(request)
    marker.write_text(folder.name)
print(folder)
result = Pipeline().run(None, folder=folder)
video = folder/result['video']
assert result['status']=='completed' and digest(video)==result['video_sha256']
print(video, result['metadata'])
PY
