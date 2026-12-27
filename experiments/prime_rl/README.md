# Prime Visual-Improvement Experiments

This directory owns reproducible experiment configuration and evidence for the
standalone `m2m2_visual_improvement` environment. Prime Hosted Training runs
the optimizer; this repository owns the tasks, environment, reward, launcher,
and result ledgers.

## Capability Preflight

The 2026-07-24 implementation preflight pinned:

- Prime CLI `0.6.20`;
- Verifiers `0.2.1`;
- CPython `3.12`;
- environment/image authorization: login required;
- hosted-training authorization: login with training scope required;
- `Qwen/Qwen3-VL-4B-Instruct` support: not yet verified because the cached API
  key is unauthorized for Hosted Training.

An authorization failure is not evidence that a model is unavailable. The
launcher must repeat this probe after `prime login` before publishing or
training.

## Local Manim repair experiment

From the repository root, use Python 3.11+ with Manim Community, FFmpeg
(including ffprobe), LaTeX and dvisvgm. On Linux the following runs a CPU
experiment without credentials, hosted services or model downloads.

```bash
uv venv
uv pip install manim==0.19.2 pytest
.venv/bin/python -m experiments.prime_rl.local_render --smoke
.venv/bin/python -m experiments.prime_rl.local_render --workers 3
.venv/bin/python -m pytest experiments/prime_rl/tests/test_local_render.py
```

The smoke run uses the first training family and all six validation tasks
(24 attempts). The full run uses four training families and a fifth for
validation (60 attempts). Both leave the test split untouched. Use
`--timeout 180` for slower machines or `--out path/to/new-run` for an explicit
output directory. Existing runs are preserved. Each failed attempt earns zero
and the command exits nonzero if any attempt fails.

Open `index.html` in the printed directory under `runs/astra/render-rl/` to
compare held-out clips. The run includes `policy.json`, `manifest.json`,
`rollouts.jsonl` and a folder per attempt with the tagged completion, source,
scores and available render evidence. Local execution is **only for the
trusted bundled repair templates**. The AST checks and reduced environment
do not sandbox Python. Keep untrusted model completions in the existing
Prime sandbox workflow.

### What the experiment measures

Each prompt supplies a defect type. The two available actions edit layout
(position and type size) or staging (pinned overlays, transitions and camera
motion). Both use the same reduced 3D mesh resolutions for CPU previews.
The runner explores both actions for every task. It fits two tabular contextual
bandit policies by averaging training rewards for each defect and action,
then freezes the best action per defect before validation. Ties favor layout.
This trains an edit selector without updating language model weights.

* **Combined** uses the benchmark weights of 20% format and safety, 25% math
  and Lean fidelity, 20% visual repair and 35% render score. The render score
  is 0.6 plus 0.4 times the probe's frame score.
* **Frames only** learns from the probe's three sampled frames. The samples
  measure foreground coverage, margins, contrast and change, with a duration
  check. They can miss overlapping text or camera errors.
* **Uniform** averages both actions on every validation task. Layout and
  staging are also evaluated as fixed strategies.

All strategies are evaluated with the same metrics. An MP4 with positive
duration and three sampled frames is required for credit. The repair check
uses the existing grader's defect-specific source heuristics. Several
repairs yield identical scene code within a family. Interpret the six
validation cases as a template regression check, with no independent
assessment of mathematical accuracy or generalization to new defect types.

## GRPO with sandboxed Manim renders

The Linux runner trains a rank-4 LoRA adapter on a pinned SmolLM2-135M base.
It fills two digits in `font_size=NN` and one digit in `.scale(0.N)` for
the bundled readability repair tasks. The rest of each scene comes from
the layout template. This keeps the sampled Python edits bounded and gives
the optimizer a small action space to explore on CPU.

Use a non-root account with Linux user namespaces, Bubblewrap, util-linux
(`prlimit`), FFmpeg, TeX and the Manim build dependencies. The launcher
expects Debian-style paths and a virtualenv built with system Python.
From the repository root, create a dedicated environment once.

```bash
uv venv --python /usr/bin/python3 .venv-grpo
uv pip install --python .venv-grpo/bin/python -r experiments/prime_rl/requirements-grpo.txt
.venv-grpo/bin/python -m experiments.prime_rl.render_grpo --steps 2 --group-size 4 --workers 2
```

The first run downloads the base weights from Hugging Face. Set
`HF_HUB_OFFLINE=1` to reuse the cached snapshot. With the defaults, the
runner renders eight training samples and the same held-out prompt before
and after training. It saves each group's scores, scene code, MP4s and
sampled PNGs under `runs/astra/render-grpo/`. The manifest records advantages,
optimizer steps, the weight change and the final adapter path. Retain the
base model revision in the manifest when loading the adapter with PEFT.

To check how sampling changed even when the greedy edit stayed the same,
pass the printed directory to the evaluator.

```bash
.venv-grpo/bin/python -m experiments.prime_rl.evaluate_grpo "runs/astra/render-grpo/<run-id>"
```

The evaluator reloads the adapter, enumerates all 270 allowed edits and
writes `readability.json`. It sums the conditional probabilities of the
edits that pass the source check at the training temperature. This uses
the code grader only and launches no additional renders.

Each prompt gets its own group. The policy samples at temperature 1.5,
normalizes the combined rewards within the group and takes two gradient
steps using a clipped ratio (0.8 to 1.2) and a KL penalty of 0.02 against
the frozen base distribution over allowed tokens. A tied group skips the
update. Any missing render stops the run before that group can update
the adapter. A run with no parameter changes fails.

The trusted probe runs outside Bubblewrap and scores the video after Manim
exits. Each renderer has a separate network namespace, a temporary home,
read-only system files, virtualenv and scene, and one writable media directory.
The probe's `isolated` field measures the Prime VM user switch, which is
false here. The local launcher records `sandbox: bubblewrap` separately.
Only use this local path for the bundled templates and bounded numeric edits.

### Full-scene GRPO on Prime

The [repair recipe](../../configs/prime_factory/m2m-openai-math-rl-repair-grpo.toml)
uses Qwen3-4B and the full tagged Python completion from the model. It requests
two H100s and incurs hosted compute and sandbox charges if launched.
It pins [harleycooper/m2m-openai-math@0.3.2](https://app.primeintellect.ai/dashboard/environments/harleycooper/m2m-openai-math).
Earlier releases do not implement `require_render_evidence`. To check the
configuration without launching training, run
`prime --plain train validate configs/prime_factory/m2m-openai-math-rl-repair-grpo.toml`.

The local runner requires no Prime account and never submits this recipe.
