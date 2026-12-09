# Math-To-Manim Prime Intellect Model Factory

End-to-end native Prime Intellect Model Factory loop built on top of `Math-To-Manim` (`src/prime/`) and pinned to `openai/math` (`231fff3d84657fd4e36282e32c099d048bbe6b68`, 376 theorem families across 17 mathematical disciplines, 141 Lean-formalized).

## Deployed Artifacts

- **Verifiers v1 Environment:** `harleycooper/m2m-openai-math@0.2.2` (`PUBLIC`)
  - Package: `environments/m2m_openai_math/`
  - Benchmark compiler: `scripts/compile_openai_math_benchmark.py`
  - Unified 2-mode taskset: from-scratch theorem-to-Manim `ThreeDScene` synthesis (`core_60` / `all_376`) + `openai/math`-grounded defect-repair tasks (`repair`), zero family leakage across `train` / `val` / `test`.
- **Custom Prime Manim VM Image:** `prime/harleycooper/m2m-manim:v0.19.0` (`PUBLIC`, `1.01 GB`, image ID `tjzv390f6x4f0uj6j3hbj0ue`)
  - Dockerfile & atomic render/telemetry probe: `environments/m2m_openai_math/runtime/`
  - Reduced sandbox infrastructure error rate from `37.5%–40.6%` (upstream 4.5 GB image) to **`0.0%`** across >1,800 live Manim MP4 renders (`~$0.0001–$0.0005` per render).
- **RL Configs:**
  - `configs/prime_factory/m2m-openai-math-rl-smoke-h100.toml` (10-step `core_60` LoRA GRPO on 2× `H100_80GB`)
  - `configs/prime_factory/m2m-openai-math-rl-full-h100.toml` (45-step `all_376` LoRA GRPO on 2× `H100_80GB`)
  - `configs/prime_factory/m2m-openai-math-rl-smoke.toml` and `m2m-openai-math-rl-full.toml` (H200 recipe overlays)
- **Trace Flywheel & CLI:**
  - `math-to-manim-prime run ... --render --runtime sandbox --sandbox-image prime/harleycooper/m2m-manim:v0.19.0 --upload-traces`
  - `math-to-manim-prime traces mine --out-dir ...` (`src/prime/factory_bridge.py`)
  - `scripts/prime_factory_pipeline.py`

## Verified Live Results (`core_60` `val`, 32 rollouts, `0.0%` sandbox infra error)

### Frontier Baselines (`harleycooper/m2m-openai-math@0.2.2`)
| Model | Eval ID | Avg Reward | `parse_ok` | `ast_safe` | `lean_honesty` | Live MP4 `sandbox_rendered` | `visual_telemetry` |
|---|---|---:|---:|---:|---:|---:|---:|
| `qwen/qwen3.6-35b-a3b` | `bgslylvbn60zfzuatgyr2qmt` | `0.5004` | `59.38%` | `59.38%` | `58.59%` | `40.62%` | `0.3704` |
| `thinkingmachines/inkling-2-mini` | `iop4m2qty6uchs9kp8bpq82d` | `0.7483` | `100.00%` | `100.00%` | `100.00%` | `34.38%` | `0.3152` |

### 10-Step Smoke RL (`gaqo1fsfh486rufve4dnhp8a`, `Qwen/Qwen3-4B-Instruct-2507`, LoRA `r=16`, `core_60`)
| Step | Avg Reward | `parse_ok` | `ast_safe` | `lean_honesty` | Live MP4 `sandbox_rendered` | `visual_telemetry` | Checkpoint |
|---|---:|---:|---:|---:|---:|---:|---|
| Step 0 | `0.7390` | `96.88%` | `96.88%` | `96.88%` | `43.75%` | `0.4051` | — |
| Step 5 | `0.7400` | `100.00%` | `96.88%` | `95.00%` | `43.75%` | `0.4004` | `gaqo1fsfh486rufve4dnhp8a-step_5` (`READY`) |
| **Step 10** | **`0.7799`** | **`100.00%`** | **`100.00%`** | **`98.12%`** | **`50.00%`** | **`0.4615`** | `gaqo1fsfh486rufve4dnhp8a-step_10` (`READY`) |

### Full 376-Family RL (`nca2rrivarmgivr9nf76wvwq`, `Qwen/Qwen3-4B-Instruct-2507`, LoRA `r=32`, `all_376`, 280 tasks)
| Step | Avg Reward | `parse_ok` | `ast_safe` | `lean_honesty` | Live MP4 `sandbox_rendered` | `visual_telemetry` | Checkpoint |
|---|---:|---:|---:|---:|---:|---:|---|
| Step 0 | `0.6888` | `93.75%` | `90.62%` | `90.62%` | `40.62%` | `0.3673` | — |
| Step 15 | `0.7552` | `100.00%` | `100.00%` | `100.00%` | `43.75%` | `0.4006` | `nca2rrivarmgivr9nf76wvwq-step_15` (`READY`) |
| **Step 30 (Peak)** | **`0.7694` (+8.06 pts)** | **`100.00%`** | **`100.00%`** | **`100.00%`** | **`46.88%` (+6.26 pts)** | **`0.4284` (+6.11 pts)** | `nca2rrivarmgivr9nf76wvwq-step_30` (`READY`) |
| Step 45 | `0.7373` | `96.88%` | `96.88%` | `96.88%` | `43.75%` | `0.4062` | `nca2rrivarmgivr9nf76wvwq-step_45` (`READY`) |

## Checkpoint Deployment Requirement

Prime's `POST /inference/checkpoint-deploy` endpoint (`prime train deploy <RUN_ID> --step <STEP> --wait`) requires the training run to belong to a **Prime Team** (`HTTP 409: Checkpoint deploys need a run that belongs to a team` on personal-context runs where `team_id` is null).

To deploy a winning checkpoint to Prime Inference:
1. Create a team in the Prime Dashboard (`https://app.primeintellect.ai/dashboard/teams`).
2. Switch CLI context to that team: `prime switch`.
3. Launch (or initialize) a team-owned run from WSL/Linux:
   ```bash
   prime --plain train configs/prime_factory/m2m-openai-math-rl-full-h100.toml --yes --output json
   ```
4. Deploy the winning checkpoint:
   ```bash
   prime --plain train deploy <TEAM_RUN_ID> --step 30 --wait --output json
   ```
5. Point `math-to-manim-prime` at the returned `servedModelAlias`:
   ```bash
   math-to-manim-prime run "Explain Family 017: the irrationality exponent of pi is 2" \
     --model <SERVED_MODEL_ALIAS> --render --runtime sandbox \
     --sandbox-image prime/harleycooper/m2m-manim:v0.19.0 --upload-traces
   ```
