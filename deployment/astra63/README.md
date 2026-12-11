# Math-To-Manim 2.1.0 for GPT-6.3 Astra

The deployment ZIP contains the Python wheel, its pinned Codex SDK runtime manifests, the Model Factory environment source and benchmark data, and SHA-256 checksums. Python dependencies and the Node runtime packages are installed at setup time.

## Install on Linux or WSL

Use Python 3.11+, Node.js 18+, npm, FFmpeg and a working LaTeX installation. Install Manim's native dependencies for local rendering. From the extracted ZIP directory:

```bash
sha256sum -c SHA256SUMS
python3 -m venv ~/.venvs/math-to-manim-astra63
source ~/.venvs/math-to-manim-astra63/bin/activate
python -m pip install "./math_to_manim-2.1.0-py3-none-any.whl[render,e2b]" ./m2m_openai_math
math-to-manim setup
math-to-manim login
math-to-manim doctor --review-mode off
math-to-manim factory openai_math.synthesis.f028 -q l --review-mode off
```

The factory command uses the pinned Gaussian moat task and writes its run under `runs/astra/`. Codex authentication stays on the authoring machine. The included environment supports deterministic grading and Prime sandbox replay.

## Render a saved scene on E2B

With `E2B_API_KEY` available to the local Python process, supply the run directory containing the accepted `scene.json` and its `request.json`:

```bash
python -m astra.e2b_render runs/astra/YOUR_RUN_ID -q l
```

The command creates a fresh E2B sandbox, installs Manim and LaTeX, renders the full scene, checks the delivery profile and duration, and downloads the MP4, contact sheet and render record into a new `e2b-*` directory inside the run. It verifies the downloaded video hash and terminates the sandbox. To author locally and render only on E2B, add `--no-render` to the factory command.
