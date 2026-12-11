#!/usr/bin/env bash
# Install the authoring and rendering environment in the current Linux user's home.
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo"
mapfile -t packages < <(sed '/^[[:space:]]*#/d; /^[[:space:]]*$/d' requirements/requirements-system.txt)
packages+=(python3-venv git gh)
if ! command -v node >/dev/null || ! command -v npm >/dev/null; then
    packages+=(nodejs npm)
fi
privilege=()
if [[ "$(id -u)" != 0 ]]; then
    privilege=(sudo)
fi
"${privilege[@]}" apt-get update
"${privilege[@]}" apt-get install -y --no-install-recommends "${packages[@]}"
python3 -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ required for Model Factory"'
node -e 'if (process.platform !== "linux" || +process.versions.node.split(".")[0] < 18) throw Error("Linux Node 18+ required")'
venv="$HOME/.venvs/math-to-manim-astra63"
python3 -m venv "$venv"
"$venv/bin/python" -m pip install -e '.[astra]' -e environments/m2m_openai_math
"$venv/bin/math-to-manim" setup
# Put the project's pinned CLI on PATH whenever this environment is active.
runtime="$("$venv/bin/python" -c 'from astra.runtime import cache_directory; print(cache_directory())')"
ln -sfn "$runtime/node_modules/.bin/codex" "$venv/bin/codex"
printf 'Activate with: source "%s/bin/activate"\n' "$venv"
