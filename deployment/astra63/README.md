# Math-To-Manim 2.1.0 for GPT-6.3 Astra

The deployment ZIP contains the Python wheel, its pinned Codex SDK runtime manifests, the Model Factory environment source and benchmark data, and SHA-256 checksums. Python dependencies and the Node runtime packages are installed at setup time.

## Install on Linux or WSL

Use Python 3.11+, Node.js 18+, npm, FFmpeg and a working LaTeX installation. Install Manim's native dependencies for local rendering. From the extracted ZIP directory:

```bash
sha256sum -c SHA256SUMS
python3 -m venv ~/.venvs/math-to-manim-astra63
source ~/.venvs/math-to-manim-astra63/bin/activate
python -m pip install "./math_to_manim-2.1.0-py3-none-any.whl[render]" ./m2m_openai_math
math-to-manim setup
math-to-manim login
math-to-manim doctor --review-mode off
math-to-manim factory openai_math.synthesis.f028 -q l --review-mode off --fallback-to-6-2
```

The factory command uses the pinned Gaussian moat task and writes its run under `runs/astra/`. The bundled Codex CLI and SDK are pinned to 0.177.1. Run setup after updating an existing checkout. The included environment supports deterministic grading and Prime sandbox replay.

## Run on Codex Cloud

Select the Math-To-Manim environment and the `astra63-production` branch. The environment needs Python 3.11+, npm, FFmpeg, LaTeX, native Manim dependencies and Codex access to an eligible Astra model. From a Codex CLI that can reach your workspace, submit the job using your saved environment ID:

```bash
codex cloud exec --env "$CODEX_CLOUD_ENV_ID" --branch astra63-production 'Use the project CLI to run math-to-manim factory openai_math.synthesis.f028 -q l --review-mode off --fallback-to-6-2. Install the project and bundled environment and run math-to-manim setup first. Return the rendered MP4, contact sheet, factory grade and manifest. Report the model in the manifest. If both model attempts fail, return the exact errors.'
```

The optional `--fallback-to-6-2` flag starts a fresh 6.2 run only when the 6.3 catalog rejects the initial brief. The manifest records the model used.

Cloud placement supplies the machine for Manim. The pipeline still needs a supported model session for authorship. A completed run records the video hash in its manifest.

## Reusable authoring environment

The repository's dev container installs Python 3.12, Node 22, the GitHub CLI,
Manim's native dependencies, the project MCP server, Family 028 and the pinned
Codex CLI/SDK. It uses the same Linux bootstrap as WSL. Run the following from
the repository root inside a Codespace or an Ubuntu/Debian WSL distribution
with Python 3.11 or later. Codespaces runs the first line during creation.

```bash
bash deployment/astra63/bootstrap.sh
source ~/.venvs/math-to-manim-astra63/bin/activate
codex login status || codex login
python deployment/astra63/check_environment.py --github --live
```

For a terminal without browser forwarding, use `codex login --device-auth`
when device authorization is enabled for your account. Each host uses its own
ChatGPT login. The Codespace uses its assigned GitHub credential. In WSL or
Windows, use `gh auth login` if the authenticated GitHub check fails after
network connectivity succeeds.

### Windows PowerShell

With Python 3.12, Node/npm, FFmpeg (including ffprobe), and MiKTeX with
latex and dvisvgm installed, run from the checkout root:

```powershell
$venv = Join-Path $env:USERPROFILE '.venvs\math-to-manim-astra63-windows'
py -3.12 -m venv $venv
$env:Path = "$venv\Scripts;$env:Path"
python -m pip install -e '.[astra]' -e environments/m2m_openai_math
math-to-manim setup
math-to-manim login
python deployment/astra63/check_environment.py --github --live
```

If MiKTeX reports Windows error 5 renaming its filename database, give this
shell writable per-environment data and config directories, then rerun the
check. These variables also apply to the subsequent factory render.

```powershell
$env:MIKTEX_USERDATA = Join-Path $venv 'miktex-data'
$env:MIKTEX_USERCONFIG = Join-Path $venv 'miktex-config'
New-Item -ItemType Directory -Force $env:MIKTEX_USERDATA,$env:MIKTEX_USERCONFIG | Out-Null
```

The project MCP configuration starts `python -m astra.cli serve-mcp` over
stdio. Launch your MCP client from the activated environment or configure that
server with the absolute path to its venv Python. User-level MCP servers and
their credentials are configured separately on each host.

### What the check exercises

The default checks execute the pinned CLI and load the SDK, inspect ChatGPT
login status, load the actual Family 028 task, call `m2m_list_runs` through
the MCP transport and render the existing short 3D MathTex scene. FFprobe
verifies the resulting video stream. The program exits nonzero on a failed check.

* `--github` reads the remote production branch with Git, then checks the
  signed-in GitHub CLI user's repository push permission via the API.
* `--live` sends a request through the production SDK with GPT-6.3. It
  verifies a recorded shell call and a random value read from a temporary
  file. This consumes model usage. The test scene and tool check are separate
  from a full factory film.
* `--offline` checks the installed CLI/SDK, benchmark, MCP call and render
  without requiring an account. The Linux environment CI job uses this mode.

For a 6.3-only film, run:

```bash
math-to-manim factory openai_math.synthesis.f028 -q l --review-mode off --model gpt-6.3-astra
```

Check the run's manifest, MP4 and `factory-grade.json` under `runs/astra/`.
Add `--fallback-to-6-2` when a separately identified 6.2 run is acceptable.

### Reuse in the cloud

Create a GitHub Codespace on the branch containing `.devcontainer/devcontainer.json`.
Resume the same Codespace to reuse its installation and login. Stop it between
sessions and retain deliverables elsewhere before deleting it.

For a saved Codex Cloud environment, select this repository and run the Linux
bootstrap in the environment's dependency setup. Run the check in the task
workspace with the activated venv. The nested SDK requires its own working
ChatGPT session and a supported read-only sandbox. A successful setup build
alone cannot establish those capabilities. A managed shell with disabled
networking requires a host policy change or a different permitted execution
environment to perform remote Git and model calls.
