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
