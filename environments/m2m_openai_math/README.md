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
4. `render_execution_and_telemetry` (weight `0.35`): Gated **single-sandbox** Manim render inside an ephemeral `prime/harleycooper/m2m-manim:v0.19.0` Prime VM (atomic compile + `manim -ql` + `ffprobe` + 3-keyframe visual telemetry: non-blank, margin safety, contrast, temporal motion). Since `0.3.0` the grader sends its own probe (`m2m_openai_math/render_probe.py`) with each rollout instead of using the copy baked in the image.

## Required render evidence (0.3.2)

Set `env.taskset.require_render_evidence = true` alongside
`env.taskset.enable_sandbox_render = true` to gate **all four** GRPO
rewards on a parsed completion for the requested scene, a verified isolated
sandbox render, positive duration and three sampled frames with valid
telemetry. Failed renders and sandbox infrastructure errors receive zero.
Monitor `sandbox_infra_error` to separate outages from model errors.
The default remains off for compatibility with earlier experiments.

## Family 382 tier (`v0.3.1`)

`benchmark_tier = "family_382"` loads 8 synthesis tasks, one for each manuscript of openai/math family 382, *Arithmetic tensor geometry, periods and transcendence* (added 12 December 2026, commit `0a7d702`): 6 `train` (arithmetic tensor geometry, adelic comparison, monodromy, Schanuel, p-adic Schanuel, Leopoldt and Gross–Kuz'min) and 2 `val` (Mumford–Tate, odd zeta values). Each task has the family summary and the full abstract of its manuscript. The Lean status of each task follows the scope note `lean/docs/382.md`. Built by `scripts/build_family_382_tier.py`. Use it with `mode = "synthesis"`; the repair tasks belong to the other tiers. The other tiers and the grader are unchanged.

## Grader hardening (`v0.3.0`)

The scene under test is untrusted code. `0.3.0` closes the routes the `0.2.2` review found:

- **Render result cannot be forged.** The probe result carries a per-rollout nonce, Manim runs as the unprivileged `nobody` user when the sandbox runs as root, and the grader counts a render only when exactly one result block carries the nonce and the sandbox reports root (`M2M_SANDBOX_EUID=0`). A sandbox that does not run as root is reported as `probe_not_isolated` (infra error, not retried). `M2M_ALLOW_UNISOLATED_RENDER=1` accepts such renders, but it turns the forgery protection off: a scene running as the same user can read the nonce and kill the probe.
- **Wider static safety check.** `builtins`, `posix`, `io` and similar modules, `getattr`/`vars`/`globals`, interpreter internals such as `__class__`/`__globals__`, and file-writing methods such as `np.savetxt` are refused.
- **Rendered text means on-screen text.** Formula and concept grounding uses only strings passed to `Text`, `MathTex`, `Tex` and similar calls (directly or through a simple variable), not docstrings or unused variables.
- **Lean honesty is judged claim by claim.** An "unformalized" line no longer excuses a "Lean 4 verified" claim elsewhere.
- **`math_checks` must compute.** A bare constant does not pass; an optional `expected` value must match.
- **Curated `claim_gate` support.** Tasks can supply grader-only `forbidden` and `required_any` claim fragments checked against resolved on-screen constructor text (including variable bindings and f-strings); any failure zeroes all rewards and blocks sandbox rendering without leaking the contract into the prompt.

Gold completions score the same as in `0.2.2`. Scores for real rollouts may shift, so compare against `0.2.2` baselines with care.

## Quickstart

```bash
# Push to Prime Environments Hub
prime --plain env push --path environments/m2m_openai_math --visibility PUBLIC --runtime v1

# Hosted baseline benchmark on held-out val split (with null harness + custom Manim VM)
prime --plain eval run harleycooper/m2m-openai-math@0.3.0 --hosted --allow-sandbox-access \
  -m qwen/qwen3.6-35b-a3b -n 16 -r 2 -t 8192 -T 0.2 \
  -a '{"taskset":{"split":"val","mode":"unified","benchmark_tier":"core_60","enable_sandbox_render":true,"sandbox_image":"prime/harleycooper/m2m-manim:v0.19.0"},"agent":{"harness":{"id":"null"}}}'

# Hosted GRPO RL training (composable with Prime model recipes)
prime --plain train recipe:qwen3.6-35b-a3b configs/prime_factory/m2m-openai-math-rl-smoke.toml --yes --output json
```
