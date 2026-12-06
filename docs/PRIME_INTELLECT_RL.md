# Prime Intellect RL Integration

Math-To-Manim turns short educational text prompts into rendered Manim
animations. The Prime Intellect RL experiment trains a multimodal policy to
**visually improve** already-valid renders (fixing off-frame placement, text
crowding, tiny fonts, simultaneous decoy clutter, weak camera focus, and
temporal stacking) rather than treating syntax retries or prompt loops as RL.

- **Primary environment ID:** `harleycooper/math-to-manim-visual-improvement`
- **Package path:** [`environments/m2m2_visual_improvement/`](../environments/m2m2_visual_improvement/)
- **Launcher:** [`scripts/prime_visual_experiment.py`](../scripts/prime_visual_experiment.py)
- **Design & Plan:** [Design Spec](superpowers/specs/2026-07-24-prime-visual-improvement-rl-design.md) · [Implementation Plan](superpowers/plans/2026-07-24-prime-visual-improvement-rl.md)

> **Deprecated Environment Notice:** The older static code-only environment
> `harleycooper/math-to-manim` (archived under `archive/codex-pipeline/environments/math_to_manim/`)
> is deprecated and retained only for historical reproduction. All active Prime
> RL work targets `harleycooper/math-to-manim-visual-improvement`.

## Architecture & Typed Action Contract

The environment is a one-action `verifiers` (`SingleTurnEnv`) package isolated
from `src/mythos/`, `src/sol/`, and `src/neon/`:

1. **Input state:** immutable `EducationalContract`, editable baseline
   `scene_spec` + Manim code, baseline contact sheet, and `FocusBeat` targets.
2. **Policy action:** exactly one tagged JSON block:
   `<visual_revision>{"schema_version":"m2m2.visual_revision.v1","scope":"spec_and_code",...}</visual_revision>`
   where `scope` is `code_only` (`scene_spec_patch: null`), `spec_and_code`
   (RFC 7396 JSON Merge Patch + aligned code), or `no_change`.
3. **Eligibility & Anti-Reward-Hacking Gates:** AST safety validation,
   spec-code alignment, bounded sandbox Manim render, and **OCR-grounded**
   visible-content preservation (comments containing required terms score `0.0`).
4. **Candidate-vs-Baseline Reward (`RewardLedger`):**
   - `0.25 * framing_relative` (clipping, overlap, simultaneous density)
   - `0.25 * legibility_relative` (OCR confidence, height, persistence, no crowding)
   - `0.20 * focus_relative` (target inside viewport, occupancy, focal distance)
   - `0.30 * pairwise_visual_preference` (blinded A/B and B/A passes with `gemini-decision-1` at `temperature=0`, neutralizing order disagreement to `0.5`)
   - Unchanged baselines score neutral `0.5`, never `1.0`.

## Deterministic Dataset & Gemini 4 Neon Bridge

- **Laboratory dataset (`144` grouped tasks):** 18 clean 6–12s Manim scenes × 8
  deterministic corruptions across 6 defect families, split `96` train / `24`
  validation / `24` test with zero base-scene leakage across splits.
- **Filesystem-only adapters (`mythos`, `sol`, `neon`):** read completed run
  directories on disk without importing provider orchestration.
- **Export from Gemini 4 Neon CLI (`src/neon/`):**

```bash
math-to-manim-neon run "Explain Euler's identity" --render -q m --audit --export-rl prime
# or export all completed Neon runs:
math-to-manim-neon rl export --target prime --output runs/neon_rl_exports/prime/tasks.jsonl
```

## 2x2 Experiment Matrix & Predeclared Success Criteria

| Arm | Policy Weights | Scope | Config |
|---|---|---|---|
| A | Untuned | `code_only` | `configs/eval/m2m2-visual-code-only.toml` |
| B | Untuned | `spec_and_code` | `configs/eval/m2m2-visual-hierarchical.toml` |
| C | RL-trained | `code_only` | `configs/rl/m2m2-visual-code-only.toml` |
| D | RL-trained | `spec_and_code` | `configs/rl/m2m2-visual-hierarchical.toml` |

Smoke configs (`configs/rl/m2m2-visual-*-smoke.toml`) run `5` steps (`batch_size=8`, `rollouts_per_example=2`) before launching the `50`-step full matrix.

Predeclared success requires: Arm D beats A by `>= +15` percentage points in blinded held-out win rate, D beats both B and C, educational content preservation regresses by `<= 2` percentage points, and pairwise judge order consistency is `>= 90%`.

## Commands (Prepare -> Validate -> Publish -> Train -> Compare)

Prime Hosted Training performs the actual optimizer weight updates externally;
this repository owns the environment, configs, launcher, and immutable ledgers
under `experiments/prime_rl/runs/<run-id>/manifest.json`.

```bash
# 1. Local unit & anti-reward-hacking suite
uv run --project environments/m2m2_visual_improvement --extra test pytest environments/m2m2_visual_improvement/tests -m "not render" -q

# 2. Prepare & validate experiment ledger (omit --allow-dirty for publishable runs)
python scripts/prime_visual_experiment.py prepare --run-id 20261206T120000Z-prime-smoke --allow-dirty
python scripts/prime_visual_experiment.py validate --run-id 20261206T120000Z-prime-smoke --allow-dirty

# 3. Publish pinned Manim runtime image & Verifiers environment (requires `prime login`)
python scripts/prime_visual_experiment.py publish-image --run-id 20261206T120000Z-prime-smoke
python scripts/prime_visual_experiment.py publish-environment --visibility PUBLIC --run-id 20261206T120000Z-prime-smoke

# 4. Capture untuned A/B baselines, run C/D smoke training, collect, and compare
python scripts/prime_visual_experiment.py baseline --run-id 20261206T120000Z-prime-smoke
python scripts/prime_visual_experiment.py train --config configs/rl/m2m2-visual-code-only-smoke.toml --run-id 20261206T120000Z-prime-smoke
python scripts/prime_visual_experiment.py train --config configs/rl/m2m2-visual-hierarchical-smoke.toml --run-id 20261206T120000Z-prime-smoke
python scripts/prime_visual_experiment.py collect --run-id 20261206T120000Z-prime-smoke
python scripts/prime_visual_experiment.py compare --run-id 20261206T120000Z-prime-smoke
```

## Limitations

- **External optimizer:** weight updates happen on Prime Hosted Training, not inside this repo.
- **Judge dependence:** `gemini-decision-1` pairwise scores depend on contact-sheet quality and calibration consistency (`>= 90%`).
- **Ordinary retries are not RL:** Neon's stateful `previous_interaction_id` repair loop fixes syntax/render bugs at inference time and does not update model weights.
