# Math-To-Manim · Train a model to write and repair 3D mathematical scenes

**Prime environment** `harleycooper/m2m-openai-math@0.3.2` · **Runtime** `verifiers.v1` · **Python** 3.11+ · **License** MIT

A model can write a convincing explanation of a theorem and still produce a scene that crashes, hides the formula behind a surface, or leaves the previous title on screen. We want to train coding models to catch those mistakes. This environment gives a model one mathematical brief or one defective scene, asks for a complete Manim Community program, and scores the answer using both the source code and the rendered video.

**The question behind this release is whether requiring a real render changes what a model learns.** With `require_render_evidence = true`, a submission must produce a verified MP4 of the requested scene with three sampled frames before it can earn any of the four rewards. The switch is opt-in so researchers can reproduce earlier runs. Our [Qwen3-4B repair recipe](https://github.com/HarleyCoops/Math-To-Manim/blob/362515b325447516e413974831c2ee1e287f26d2/configs/prime_factory/m2m-openai-math-rl-repair-grpo.toml) enables it for training and validation.

[Project on GitHub](https://github.com/HarleyCoops/Math-To-Manim) · [Grader source](https://github.com/HarleyCoops/Math-To-Manim/tree/362515b325447516e413974831c2ee1e287f26d2/environments/m2m_openai_math/m2m_openai_math) · [Local experiments](https://github.com/HarleyCoops/Math-To-Manim/blob/362515b325447516e413974831c2ee1e287f26d2/experiments/prime_rl/README.md) · [Measured results](https://github.com/HarleyCoops/Math-To-Manim/blob/362515b325447516e413974831c2ee1e287f26d2/docs/prime_rl_runs/manim-repair-cpu/summary.json)

## Why start with repair?

In our [earlier Family 382 synthesis run](https://github.com/HarleyCoops/Math-To-Manim/blob/362515b325447516e413974831c2ee1e287f26d2/docs/prime_rl_runs/family382-qwen35-9b/README.md), Qwen3.5-9B's mean validation reward moved from 0.2616 to 0.2721 after 15 GRPO steps. Zero of 16 validation attempts rendered at either checkpoint. The score had moved, but we still had no held-out film to watch.

Repair lets us start from a program with a known defect. Consider a scene in which the camera orbits a torus. The theorem title and formula rotate away with the geometry. The model must keep the mathematics and class name intact, pin the overlays with `self.add_fixed_in_frame_mobjects(...)`, and preserve the camera move. The grader can check for the relevant calls, render the program and measure the resulting frames. A reviewer can then ask whether the change actually makes the explanation easier to follow.

The six repair categories cover missing fixed overlays, off-screen placement, crowded titles and formulas, tiny text, old overlays left on screen, and missing camera motion. Each validation case uses a different defect on the same held-out mathematical family.

## What happens during a rollout

1. **Choose a task.** The exported `M2MOpenAIMathTaskset` provides the prompt, required formulas and concepts, scene name, and the scope of any Lean 4 formalization. Repair tasks also include the baseline Python, scene specification and defect description.
2. **Generate one answer.** The model returns structured metadata followed by a complete Python scene. It has one turn. A trainer can sample several independent answers to the same prompt.
3. **Screen the source.** The grader parses the answer, inspects the Python syntax tree, checks imports and calls, and looks for the Manim class and `construct` method. It rejects unchanged repairs. Optional task-specific claim checks can block known false statements before rendering.
4. **Render eligible code.** The grader sends its own probe and scene to an ephemeral Prime sandbox using `prime/harleycooper/m2m-manim:v0.19.0`. Manim renders at 640 × 360 and 12 fps. The probe uses FFprobe to measure duration and FFmpeg to extract frames at 20%, 50% and 85% of the clip.
5. **Return evidence and scores.** The reward functions and diagnostic metrics share one evaluation per trace and completion. The cache distinguishes different replies of equal length. When the trace supports metadata, `trace.info["m2m_eval"]` records the detected scene, grading details, render status and telemetry.
6. **Compare completions.** In Group Relative Policy Optimization (GRPO), the trainer compares rewards within one prompt group. Better samples receive positive relative advantages and weaker samples receive negative ones. A group with identical rewards provides no ranking signal. The hosted recipe filters groups with zero advantage range.

The environment supplies tasks and rewards. The trainer owns sampling, optimization and checkpoints. The wheel does not include a trained language model.

## Choose a curriculum

The main catalog comes from a [pinned openai/math revision](https://github.com/openai/math/tree/231fff3d84657fd4e36282e32c099d048bbe6b68). It covers 376 result families across 17 disciplines. The catalog marks 141 families as having a Lean formalization. Always read the supplied scope before claiming what was proved.

| Tier | Mode | Train | Validation | Test | What the model receives |
|---|---|---:|---:|---:|---|
| `core_60` | `repair` | 24 | 6 | 6 | A baseline scene and one specific defect |
| `core_60` | `synthesis` | 40 | 10 | 10 | A mathematical result card |
| `core_60` | `unified` | 64 | 16 | 16 | Both kinds of prompt |
| `all_376` | `synthesis` | 256 | 59 | 61 | The full main catalog |
| `all_376` | `unified` | 280 | 65 | 67 | The full catalog plus the same 36 repair tasks |
| `family_382` | `synthesis` | 6 | 2 | 0 | Eight manuscripts on arithmetic tensor geometry, periods and transcendence |

Defaults are `benchmark_tier="core_60"`, `mode="unified"` and `split="val"`. Set `split="train"` explicitly when training. The repair set is shared across tiers. Use `mode="synthesis"` for Family 382 to keep the manuscript experiment separate. Its validation split holds out the Mumford–Tate and odd zeta manuscripts within that family.

### What the model should return

For synthesis, put a JSON plan in `<plan>` and raw Python in `<manim_code>`. Include the thesis, verification status, acts, numerical checks and the requested scene class. For repair, use `<revision_meta>` and `<manim_code>`. The following excerpt shows the repair metadata format.

```json
{
  "schema_version": "m2m2.visual_revision.v1",
  "scope": "spec_and_code",
  "scene_spec_patch": {
    "staging": {"fixed_in_frame_hud": true, "clear_title_before_formula": true}
  },
  "rationale": "Keep text fixed during the camera move and fade out the title before writing the formula."
}
```

Include the entire Python program after the metadata. Keep the requested `ThreeDScene` class, use `set_camera_orientation` and `move_camera` for 3D camera work, and preserve the formula and Lean status. Use raw strings for LaTeX. The parser also accepts the older `<film_submission>` and `<visual_revision>` JSON formats.

## How the reward works

| Component | Weight | What contributes |
|---|---:|---|
| `format_and_safety` | 0.20 | Parsed response, valid source, Manim imports, scene structure, camera and overlay handling |
| `math_and_lean_fidelity` | 0.25 | Required expressions and concepts, claims about formalization, bounded numerical checks |
| `visual_staging_and_repair` | 0.20 | Viewport and typography heuristics, transitions, camera use and the requested repair or synthesis acts |
| `render_execution_and_telemetry` | 0.35 | Successful MP4 production and measurements from the sampled frames |

For a successful render, the render component is `0.60 + 0.40 × telemetry`. Telemetry combines foreground coverage (30%), clear margins (25%), contrast (20%), change between sampled frames (15%) and duration (10%). Thus a successful render contributes 0.21 to the total before frame quality contributes up to another 0.14.

**Worked example.** A local training sample chose a 32-point title and formula scale 0.4. Its three source scores were 1.0, 0.8625 and 1.0. The six-second MP4 yielded telemetry 0.9201. After rounding the render component to 0.9680, the combined reward was `0.20 × 1 + 0.25 × 0.8625 + 0.20 × 1 + 0.35 × 0.9680 = 0.954425`.

### When a failed render earns zero

| Configuration | Behavior |
|---|---|
| Rendering enabled, evidence required | All four rewards are zero unless the answer parses, passes eligibility checks, matches the requested scene, and has an isolated successful render with positive finite duration, three frames and valid telemetry. Infrastructure failures also receive zero. |
| Rendering enabled, evidence optional (default) | Eligible answers use live rendering. Source scores can survive a failed render. An infrastructure failure can substitute half the static readiness score for the render component. |
| Rendering disabled, evidence optional | Static readiness substitutes for rendering. Useful for checking a prompt or the grader offline. |
| Rendering disabled, evidence required | Invalid configuration. |

A strict zero can mean a bad submission or a failed service. Separate those cases before interpreting a training curve. The grader screens source code before execution, but static analysis cannot isolate untrusted Python. The Prime probe checks the sandbox user, runs Manim under an unprivileged account when possible, and validates a per-rollout result marker. Strict scoring requires verified isolation.

## Try it

### Inspect and calibrate without a GPU

With the Prime CLI installed, inspect the release and install the pinned wheel into a fresh Python 3.11+ Linux environment.

```bash
prime --plain env inspect harleycooper/m2m-openai-math@0.3.2 README.md
uv venv --python 3.12
source .venv/bin/activate
uv pip install "m2m-openai-math==0.3.2" \
  --extra-index-url https://hub.primeintellect.ai/harleycooper/m2m-openai-math/install/simple/
```

This example loads the six validation repairs and checks a reference answer, an empty answer and an unchanged repair. It makes no model calls and creates no sandbox.

```python
import asyncio
from m2m_openai_math.taskset import M2MOpenAIMathConfig, M2MOpenAIMathTaskset

config = M2MOpenAIMathConfig(
    benchmark_tier="core_60",
    mode="repair",
    split="val",
    enable_sandbox_render=False,
)
tasks = M2MOpenAIMathTaskset(config).load()
assert len(tasks) == 6
assert asyncio.run(tasks[0].validate())
print(tasks[0].data.task_id, tasks[0].data.defect_family)
```

### Evaluate full scenes on Prime

The following hosted commands require Prime access and can incur inference, sandbox or GPU charges. After signing in with `prime login`, start with a small validation sample. Set `MODEL_ID` to an inference model available to your account.

```bash
prime --plain eval run harleycooper/m2m-openai-math@0.3.2 \
  --hosted --allow-sandbox-access \
  -m "${MODEL_ID:?Set MODEL_ID first}" -n 2 -r 2 -t 6144 -T 0.85 \
  -a '{"taskset":{"mode":"repair","benchmark_tier":"core_60","split":"val","enable_sandbox_render":true,"require_render_evidence":true,"sandbox_image":"prime/harleycooper/m2m-manim:v0.19.0"},"agent":{"harness":{"id":"null"}}}'
```

### Train full repairs with GRPO

The example recipe uses `Qwen/Qwen3-4B-Instruct-2507`, LoRA rank 16, a batch of 16, four completions per training prompt and a ten-step budget. It requests two H100 80 GB GPUs, one for inference and one for training. It evaluates every five steps with two completions per validation prompt. Both splits use the same strict evidence requirement.

Download the pinned recipe and validate it without creating a run.

```bash
curl -fL https://raw.githubusercontent.com/HarleyCoops/Math-To-Manim/362515b325447516e413974831c2ee1e287f26d2/configs/prime_factory/m2m-openai-math-rl-repair-grpo.toml -o repair-grpo.toml
prime --plain train validate repair-grpo.toml
```

Only run the next command when ready to start paid hosted training.

```bash
prime --plain train repair-grpo.toml
```

## What we measured locally

These experiments used Manim Community 0.19.2 on CPU. They answer two narrower questions than the full-scene Prime recipe.

**Can source checks catch defects that sparse frames miss?** A contextual bandit tried a layout edit and a staging edit on each of 24 training and six validation tasks. All 60 attempts rendered. The frame-only policy chose edits that left the camera stationary in one case and the previous title visible in another. The combined policy selected the expected repair in all six validation cases.

| Selection rule | Mean validation reward | Passed repair checks |
|---|---:|---:|
| Equal probability for both edits | 0.9263 | 50% expected |
| Frame telemetry alone | 0.9502 | 4/6 |
| Source checks and video evidence | 0.9779 | 6/6 |

**Can a language model update its weights using actual renders?** We trained a rank-4 LoRA adapter on SmolLM2-135M. The model filled three numeric tokens controlling title size and formula scale in a fixed program. Bubblewrap isolated each local Manim render. Two groups of four training samples produced four optimizer updates. All eight training clips and both validation clips rendered.

On the single held-out prompt, greedy decoding chose a 12-point title and scale 0.5 before and after training. Both clips scored 0.86835. At temperature 1.5, the probability of passing the source readability check rose from 48.2% to 50.2%. We calculated that probability over 270 possible edits, of which 144 passed the source heuristic. We rendered eight sampled training clips and two greedy validation clips. The result establishes that the training loop updated the adapter. It does not establish better held-out video quality.

## Reading failures and planning the next run

| Symptom | Check first |
|---|---|
| Most samples never reach Manim | Compare `parse_ok`, `ast_safe` and `sandbox_attempted`. Inspect the response tags, class name, imports and 3D camera calls. |
| Many attempts fail together | Check `sandbox_infra_error`, image access, timeout and isolation. The default sandbox timeout setting is 120 seconds. |
| A clip rendered but the strict reward is zero | Look for `render_evidence_rejected` in the grading details. Compare the requested class, duration, frame count and isolation status. |
| Reward rises without clearer explanations | Compare `sandbox_rendered`, `visual_telemetry_score`, `lean_honesty` and per-defect results. Watch representative clips across the entire camera move. |

The mathematical checks inspect source strings, plans and numerical expressions. They cannot certify a theorem or confirm that a viewer could read every formula. Three frames can miss a short overlap or a broken transition. Our next comparison is to hold the prompts, model, sampling budget and sandbox image fixed while changing only the evidence requirement. We would report render rate, infrastructure failures, within-group reward variation and held-out repair quality together.

## Release history

- **0.3.2** adds the optional evidence requirement across all four rewards and distinguishes equal-length completions in the evaluation cache.
- **0.3.1** adds the separate Family 382 synthesis tier.
- **0.3.0** adds the packaged render probe, isolation and result-marker checks, stronger source screening, per-claim Lean checks and optional curated claim constraints.
