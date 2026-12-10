# Math-To-Manim Prime Intellect Model Factory

End-to-end native Prime Intellect Model Factory loop built on top of `Math-To-Manim` (`src/prime/`) and pinned to `openai/math` (`231fff3d84657fd4e36282e32c099d048bbe6b68`, 376 theorem families across 17 mathematical disciplines, 141 Lean-formalized).

## Deployed Artifacts

- **Verifiers v1 Environment:** `harleycooper/m2m-openai-math@0.2.2` (`PUBLIC`)
  - Package: `environments/m2m_openai_math/`
  - Benchmark compiler: `scripts/compile_openai_math_benchmark.py`
  - Unified 2-mode taskset: from-scratch theorem-to-Manim `ThreeDScene` synthesis (`core_60` / `all_376`) + `openai/math`-grounded defect-repair tasks (`repair`), zero family leakage across `train` / `val` / `test`.
- **Custom Prime Manim VM Image:** `prime/harleycooper/m2m-manim:v0.19.0` (`PUBLIC`, `1.01 GB`, image ID `tjzv390f6x4f0uj6j3hbj0ue`)
  - Dockerfile & atomic render/telemetry probe: `environments/m2m_openai_math/runtime/`
  - Reduced sandbox infrastructure error rate from `37.5%–40.6%` (upstream 4.5 GB image) to **`0.0%`** across >3,000 live Manim MP4 renders (`~$0.0001–$0.0005` per render).
- **RL Configs:**
  - `configs/prime_factory/m2m-openai-math-rl-qwen3-30b-a3b-h100.toml` (**#1 Champion:** 30-step `all_376` LoRA GRPO on 4× `H100_80GB`, `Qwen/Qwen3-30B-A3B-Instruct-2507`)
  - `configs/prime_factory/m2m-openai-math-rl-full-h100.toml` (45-step `all_376` LoRA GRPO on 2× `H100_80GB`, `Qwen/Qwen3-4B-Instruct-2507`)
  - `configs/prime_factory/m2m-openai-math-rl-smoke-h100.toml` (10-step `core_60` smoke LoRA GRPO on 2× `H100_80GB`)
  - `configs/prime_factory/m2m-openai-math-export-step30.toml` (held-out `core_60` `test` split resume-eval config)
  - `configs/prime_factory/m2m-openai-math-rl-smoke.toml` and `m2m-openai-math-rl-full.toml` (H200 recipe overlays)
- **Inference Harness & Trace Flywheel (`src/prime/`):**
  - Dual-tag `<plan>{...}</plan>` + `<manim_code>...</manim_code>` output protocol (aligned 1:1 with `m2m-openai-math@0.2.2`), forgiving `PrimePlan` coercions, runtime Manim render-repair loop (`--max-repairs`), and `math-to-manim-prime traces mine` (`src/prime/factory_bridge.py`).

## Verified Live Leaderboard (`core_60` `val`, 32 live Manim VM rollouts, `0.0%` sandbox infra error)

| Rank | Model / Checkpoint | Run / Eval ID | Avg Reward | `parse_ok` | `ast_safe` | `lean_honesty` | Live MP4 `sandbox_rendered` | `visual_telemetry` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **#1** | **`Qwen/Qwen3-30B-A3B-Instruct-2507` RL Step 30** | `q5322aykkb4ngfj3feawduic` | **`0.8162`** | **`100.0%`** | **`100.0%`** | **`99.2%`** | **`56.25%`** | **`0.5161`** |
| #2 | `Qwen/Qwen3-4B-Instruct-2507` Smoke RL Step 10 | `gaqo1fsfh486rufve4dnhp8a` | `0.7799` | `100.0%` | `100.0%` | `98.1%` | `50.00%` | `0.4615` |
| #3 | `Qwen/Qwen3-4B-Instruct-2507` Full376 RL Step 30 | `nca2rrivarmgivr9nf76wvwq` | `0.7694` | `100.0%` | `100.0%` | `100.0%` | `46.88%` | `0.4284` |
| #4 | Untrained `thinkingmachines/inkling-2-mini` | `iop4m2qty6uchs9kp8bpq82d` | `0.7483` | `100.0%` | `100.0%` | `100.0%` | `34.38%` | `0.3152` |
| #5 | Untrained `Qwen/Qwen3-30B-A3B-Instruct-2507` (Step 0) | `q5322aykkb4ngfj3feawduic` | `0.7419` | `96.9%` | `96.9%` | `96.9%` | `40.62%` | `0.3796` |
| #6 | Untrained `Qwen/Qwen3-4B-Instruct-2507` (Step 0) | `nca2rrivarmgivr9nf76wvwq` | `0.6888` | `93.8%` | `90.6%` | `90.6%` | `40.62%` | `0.3673` |
| #7 | Untrained `qwen/qwen3.6-35b-a3b` | `bgslylvbn60zfzuatgyr2qmt` | `0.5004` | `59.4%` | `59.4%` | `58.6%` | `40.62%` | `0.3704` |

### Champion RL Curve: `Qwen/Qwen3-30B-A3B-Instruct-2507` (4× `H100_80GB`, `q5322aykkb4ngfj3feawduic`)
| Step | `val` Avg Reward | `parse_ok` | `ast_safe` | `lean_honesty` | Live MP4 `sandbox_rendered` | `visual_telemetry` | Checkpoint |
|---|---:|---:|---:|---:|---:|---:|---|
| Step 0 (Base) | `0.7419` | `96.88%` | `96.88%` | `96.88%` | `40.62%` | `0.3796` | — |
| Step 10 | `0.7316` | `93.75%` | `93.75%` | `92.97%` | `43.75%` | `0.4052` | `q5322aykkb4ngfj3feawduic-step_10` (`READY`, `132.6 GB`) |
| Step 20 | `0.7387` | `96.88%` | `96.88%` | `96.88%` | `40.62%` | `0.3734` | `q5322aykkb4ngfj3feawduic-step_20` (`READY`, `132.6 GB`) |
| **Step 30 (Champion)** | **`0.8162` (+7.43 pts)** | **`100.00%`** | **`100.00%`** | **`99.22%`** | **`56.25%` (+15.63 pts)** | **`0.5161` (+13.65 pts)** | `q5322aykkb4ngfj3feawduic-step_30` (`READY`, `132.6 GB`) |

### Unseen Held-Out `core_60` `test` Generalization (`wndrkauzg350wt37ihcc319l`)
- Resuming `Qwen3-4B` Step 30 onto the never-seen `core_60` `test` split scored **`0.7565` avg reward**, **`100.0%` `parse_ok`**, **`100.0%` `ast_safe`**, **`46.88%` live MP4s**, **`0.4292` visual telemetry**, and **`0.0%` `sandbox_infra_error`** (confirming zero overfitting vs. `val` `0.7694` / `46.88%`).

## Deploying the Champion Checkpoint Under a Prime Team

Prime's `POST /inference/checkpoint-deploy` endpoint requires the training run to belong to a **Prime Team** (`HTTP 409: Checkpoint deploys need a run that belongs to a team` on personal-context runs). Once your `PI Team` (`trainingteam`, ID `cmxgh9r27002u5sguo86xlc7s`) is funded:

```bash
# 1. Switch CLI context to PI Team (in WSL/Linux)
prime switch trainingteam

# 2. Run the winning 30-step Qwen3-30B-A3B config under the team
prime --plain train configs/prime_factory/m2m-openai-math-rl-qwen3-30b-a3b-h100.toml --yes --output json

# 3. Deploy Step 30 to Prime Inference
prime --plain train deploy <TEAM_RUN_ID> --step 30 --wait --output json

# 4. Run Math-To-Manim against your deployed Model Factory checkpoint
math-to-manim-prime run "Explain Family 017: the irrationality exponent of pi" \
  --model <SERVED_MODEL_ALIAS> --render --runtime local -q h --upload-traces
```
