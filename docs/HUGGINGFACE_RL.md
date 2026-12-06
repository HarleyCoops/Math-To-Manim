# Hugging Face Silo Visual-Improvement RL Experiment

Yes — **100% of environment serving, trajectory tracing, metric logging, RL
post-training, and compute** can stay strictly inside the **Hugging Face silo**
with zero Prime Intellect or Weights & Biases dependencies.

## Silo Architecture (OpenEnv + HF Datasets + Trackio + TRL GRPO + HF Jobs)

| Layer | Component | Location / Target |
|---|---|---|
| **Environment Server** | `ManimVisualOpenEnv` (FastAPI + WebSocket `/ws`, `reset`/`step`/`state`) | [`environments/hf_manim_openenv/`](../environments/hf_manim_openenv/) -> Space `HarleyCooper/math-to-manim-openenv` |
| **RL Tasks & Neon Exports** | `tasks.jsonl` (144 grouped tasks) + Neon `rl_bridge` | Dataset `HarleyCooper/math-to-manim-neon-rl` |
| **Trajectory Tracing** | `HFTraceSink` (`TraceRecord` JSONL with secret redaction) | Dataset `HarleyCooper/math-to-manim-rl-traces` |
| **Live Metric Dashboard** | `TrackioLogger` (`report_to="trackio"`) | Trackio Space `HarleyCooper/math-to-manim-trackio` |
| **Optimizer / Trainer** | TRL `GRPOTrainer` + `ManimOpenEnvClient` | [`experiments/hf_rl/trainer.py`](../experiments/hf_rl/trainer.py) & [`configs/hf_rl/`](../configs/hf_rl/) |
| **Launcher & Ledger** | Single CLI orchestrator + immutable JSON ledger | [`scripts/hf_visual_experiment.py`](../scripts/hf_visual_experiment.py) & `experiments/hf_rl/runs/` |

## Single-Turn Parity vs Multi-Turn Refinement

`ManimVisualOpenEnv` uses the same anti-reward-hacking rubric as the Prime gym
(AST safety, rendered mobject token checks blocking comment-only blank scenes,
neutral `0.5` for `no_change`, `0.25` framing / `0.25` legibility / `0.20` focus /
`0.30` visual preference), while adding native multi-turn statefulness:

- **Single-turn parity (`max_turns=1`):** `configs/hf_rl/m2m2-hf-grpo-code-only.yaml` and `configs/hf_rl/m2m2-hf-grpo-hierarchical.yaml` match Prime's one-action formulation.
- **Multi-turn refinement (`max_turns=3`):** `configs/hf_rl/m2m2-hf-grpo-multiturn.yaml` returns structured per-turn visual diagnostics (`feedback`, `component_scores`) across turns until `reward >= 0.92` or `turn == max_turns`.

## Export Gemini 4 Neon Runs Directly into the HF Silo

Every `math-to-manim-neon run` emits `06_scene_spec.json` and `rl_episode.json`.
Export and optionally push completed runs to Hugging Face Datasets with:

```bash
# Generate + audit + export locally to HF dataset + trace format
math-to-manim-neon run "Explain Fourier heat decay" --render -q m --audit --export-rl hf

# Or push all completed Neon runs to HarleyCooper/math-to-manim-neon-rl
math-to-manim-neon rl export --target hf --output runs/neon_rl_exports/hf --hf-repo-id HarleyCooper/math-to-manim-neon-rl --push-hf
```

## Running the HF RL Experiment

```bash
# 1. Validate OpenEnv server, client, trace redaction, and TRL reward bridge locally
pytest environments/hf_manim_openenv/tests experiments/hf_rl/tests -q

# 2. Prepare & dry-run check via the HF launcher
python scripts/hf_visual_experiment.py prepare --run-id 20261206T120000Z-hf-smoke --allow-dirty
python scripts/hf_visual_experiment.py validate --run-id 20261206T120000Z-hf-smoke --allow-dirty

# 3. Push the dataset & Docker OpenEnv Space to your authenticated HF account
python scripts/hf_visual_experiment.py push-dataset --run-id 20261206T120000Z-hf-smoke
python scripts/hf_visual_experiment.py push-space --run-id 20261206T120000Z-hf-smoke

# 4. Run baseline eval & launch TRL GRPO training (local GPU or HF Jobs)
python scripts/hf_visual_experiment.py eval --run-id 20261206T120000Z-hf-smoke
python scripts/hf_visual_experiment.py train --mode hf-jobs --config configs/hf_rl/m2m2-hf-grpo-smoke.yaml --run-id 20261206T120000Z-hf-smoke
python scripts/hf_visual_experiment.py compare --run-id 20261206T120000Z-hf-smoke
```

## Prime Intellect vs Hugging Face Silo Comparison

| Dimension | Prime Intellect Silo (`m2m2_visual_improvement`) | Hugging Face Silo (`hf_manim_openenv`) |
|---|---|---|
| **Protocol** | `verifiers==0.2.1` (`SingleTurnEnv`) | OpenEnv FastAPI + WebSocket `/ws` (`reset`/`step`/`state`) |
| **Turns** | Single-turn (`max_turns=1`) | Single-turn (`1`) or Multi-turn (`3`) |
| **Trainer** | Prime Hosted Training (`prime train run`) | TRL `GRPOTrainer` (`local` or `hf jobs uv run`) |
| **Tracing & Metrics** | Prime run logs + `RewardLedger` | `HFTraceSink` (HF Datasets) + `Trackio` Space |
| **Shared Core** | 144-task dataset, anti-reward-hacking guards, Neon `rl_bridge` | 144-task dataset, anti-reward-hacking guards, Neon `rl_bridge` |
