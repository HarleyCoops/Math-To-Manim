# `harleycooper/m2m-openai-math` — Prime Intellect Model Factory Environment

Unified `verifiers.v1` (`verifiers>=0.5.0`) benchmark and RL environment extending **Math-To-Manim** over the pinned `openai/math` catalog (**376 result families**, **17 mathematical disciplines**, **141 Lean 4–formalized families**, pinned at commit `231fff3d84657fd4e36282e32c099d048bbe6b68`).

## Two Modes in One Taskset (`v0.2.0`)

- **`synthesis`**: Given an `openai/math` result family card (discipline, summary, primary abstract, extracted LaTeX formulas, and Lean 4 epistemic status), produce `<plan>{...}</plan>` + `<manim_code>...</manim_code>` (or backward-compatible `<film_submission>{...}</film_submission>`) containing a structured mathematical plan and complete Manim `ThreeDScene` Python code.
- **`repair`**: Given an `openai/math`-grounded baseline Manim `ThreeDScene` with a documented visual/3D-HUD/staging defect (or a mined weak production trace from `runs/prime/`), return `<revision_meta>{...}</revision_meta>` + `<manim_code>...</manim_code>` (or `<visual_revision>{...}</visual_revision>`) that repairs the visual defect while preserving all required mathematical content.
- **`unified`** *(default)*: Combines both synthesis and repair tasks in one stratified split (`core_60`: 40 train / 10 val / 10 test synthesis + 24 train / 6 val / 6 test repair; or `all_376`: 256 train / 59 val / 61 test across all 376 families).

## Verifiable Reward Rubric (RLVR)

1. `format_and_safety` (weight `0.20`): Schema parsing, AST validity, forbidden-import/call safety boundary, `ThreeDScene` camera & `add_fixed_in_frame_mobjects` discipline.
2. `math_and_lean_fidelity` (weight `0.25`): Required theorem formulas & concepts grounded in actual rendered text/MathTex, safe numerical `verify_math` checks, and Lean epistemic honesty (no overclaiming unformalized preprints).
3. `visual_staging_and_repair` (weight `0.20`): Multi-act pacing, `FadeOut` transitions, safe viewport geometry, readable typography, and verified defect resolution (with strict no-op rejection in repair mode).
4. `render_execution_and_telemetry` (weight `0.35`): Gated **single-sandbox** Manim render inside an ephemeral `prime/harleycooper/m2m-manim:v0.19.0` Prime VM (1.01 GB pre-cached VM with baked `/opt/m2m/probe.py` — atomic compile + `manim -ql` + `ffprobe` + 3-keyframe visual telemetry: non-blank, margin safety, contrast, temporal motion; `0.0%` infra error).

## Quickstart

```bash
# Push to Prime Environments Hub
prime --plain env push --path environments/m2m_openai_math --visibility PUBLIC --runtime v1

# Hosted baseline benchmark on held-out val split (with null harness + custom Manim VM)
prime --plain eval run harleycooper/m2m-openai-math@0.2.2 --hosted --allow-sandbox-access \
  -m qwen/qwen3.6-35b-a3b -n 16 -r 2 -t 8192 -T 0.2 \
  -a '{"taskset":{"split":"val","mode":"unified","benchmark_tier":"core_60","enable_sandbox_render":true,"sandbox_image":"prime/harleycooper/m2m-manim:v0.19.0"},"agent":{"harness":{"id":"null"}}}'

# Hosted GRPO RL training (composable with Prime model recipes)
prime --plain train recipe:qwen3.6-35b-a3b configs/prime_factory/m2m-openai-math-rl-smoke.toml --yes --output json
```
