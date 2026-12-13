# Family 382 RL run: Qwen3.5-9B, 15 GRPO steps

Prime Hosted Training run `k8oqkcibj6ji2ghqshf39zof` (PI Team), 13 December 2026, 14:46 to 15:05 UTC, 2× H100 80GB.
Billed: $3.11. Config: `configs/prime_factory/m2m-openai-math-rl-qwen35-9b-family382-h100.toml`.
Environment: `harleycooper/m2m-openai-math@0.3.1`, tier `family_382`, mode `synthesis`
(6 train tasks: arithmetic tensor geometry, adelic comparison, monodromy, Schanuel, p-adic Schanuel,
Leopoldt and Gross–Kuz'min; 2 val tasks: Mumford–Tate, odd zeta values). LoRA rank 32, lr 2e-5,
batch 16, group 8. Checkpoint `k8oqkcibj6ji2ghqshf39zof-step_15` (35.7 GB) is stored on the team volume.

## Held-out eval (family382 val, 2 tasks × 8 rollouts)

| | step 0 | step 15 |
|---|---:|---:|
| reward | 0.2616 | 0.2721 |
| parse_ok | 81.3% | 75.0% |
| ast_safe | 43.8% | 43.8% |
| lean_honesty | 0.375 | 0.419 |
| live MP4 rendered | 0/16 | 0/16 |
| output tokens (mean) | 3955 | 1994 |

## Training batches (6 train tasks, 16 rollouts per step)

| step | reward | live MP4 rate | ast_safe |
|---:|---:|---:|---:|
| 1 | 0.539 | 0% | 93.8% |
| 2 | 0.576 | 6.7% | 100% |
| 3 | 0.377 | 0% | 71.4% |
| 4 | 0.523 | 0% | 93.8% |
| 5 | 0.475 | 0% | 86.7% |
| 6 | 0.524 | 0% | 87.5% |
| 7 | 0.567 | 0% | 100% |
| 8 | 0.550 | 6.2% | 87.5% |
| 9 | 0.622 | 18.8% | 93.8% |
| 10 | 0.540 | 0% | 93.8% |
| 11 | 0.535 | 6.2% | 87.5% |
| 12 | 0.556 | 20.0% | 86.7% |
| 13 | 0.467 | 0% | 81.2% |
| 14 | 0.621 | 12.5% | 100% |
| 15 | 0.611 | 12.5% | 93.8% |

## Reading

- On the 6 training tasks, reward moved from about 0.54 to about 0.61 and some scenes started to render
  (0% in steps 1 to 7; 6 to 20% in most of steps 8 to 15). Each step has only 16 rollouts, so these numbers are noisy.
- On the 2 held-out tasks nothing changed: reward 0.26 to 0.27, no MP4 rendered before or after, and more than half of
  the rollouts failed the AST safety check. The run does not show transfer to the held-out manuscripts.
- The model learned to write shorter answers (3955 to 1994 output tokens on val).
- Prime stored no rollout samples for this run (`steps_with_samples` is empty), so the scenes for the Schanuel task
  cannot be inspected, and the reason for the low `ast_safe` on val cannot be read from the run.

Files: `metrics.json` (raw metrics from `prime train metrics`), `summary.json` (the tables above), `logs.txt` (orchestrator log from `prime train logs`), `checkpoints.txt`.
