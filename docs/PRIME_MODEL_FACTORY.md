# Math-To-Manim × Prime Intellect Model Factory

> The [public 0.3.2 release](https://app.primeintellect.ai/dashboard/environments/harleycooper/m2m-openai-math)
> supports mandatory render evidence. The [Qwen3-4B repair recipe](../configs/prime_factory/m2m-openai-math-rl-repair-grpo.toml)
> enables it for training and validation. Read the [environment guide](../environments/m2m_openai_math/README.md)
> for the reward calculation, offline calibration and how to interpret failed renders.
>
> The Qwen3-30B-A3B workflow and historical benchmarks below retain their original versions and settings.

---

## 1. The Closed Loop and How It Works

```mermaid
flowchart LR
    CAT["1. Curriculum\n376 openai/math families\n(synthesis + repair JSONL)"] --> ENV["2. Published Verifiers v1 Wheel\nharleycooper/m2m-openai-math@0.3.0\n(AST + isolated Manim VM grader)"]
    ENV --> RL["3. Hosted GRPO RL\n4x H100 LoRA on Qwen3-30B-A3B\n960+ rollouts graded by real MP4s"]
    RL --> DEP["4. Deploy Checkpoint\nprime train deploy <TEAM_RUN_ID>\nOpenAI-compatible endpoint"]
    DEP --> PROD["5. Production Films\nmath-to-manim-prime run\n--model <ALIAS> --upload-traces"]
    PROD --> MINE["6. Flywheel Mining\ntraces mine --merge-env\nweak runs -> new repair tasks"]
    MINE --> ENV
```

Walk through the 5 stages:

1. **Curriculum (`environments/m2m_openai_math/`):** [`scripts/compile_openai_math_benchmark.py`](../scripts/compile_openai_math_benchmark.py) compiles all **376 theorem families** across **17 mathematical disciplines** from pinned `openai/math` (`231fff3d84657fd4e36282e32c099d048bbe6b68`; 141 Lean 4–formalized) into three zero-leakage JSONL splits:
   - `families_all.jsonl` — 376 from-scratch **synthesis** tasks (`256 train / 59 val / 61 test`)
   - `core_60_synthesis.jsonl` — 60-family stratified subset (`40 train / 10 val / 10 test`)
   - `repair_tasks.jsonl` — 36+ broken-scene **repair** tasks (`24 train / 6 val / 6 test`, plus mined production failures)
2. **What "Published `verifiers.v1` Environment" Means:** `verifiers` (`>=0.5.0`) is Prime Intellect's RL environment SDK (`import verifiers.v1 as vf`). Our package exports one class (`M2MOpenAIMathTaskset`) containing the baked JSONL tasks and deterministic `@vf.reward` / `@vf.metric` grading methods. Running `prime env push` builds a Python wheel and publishes it to Prime Environments Hub (`harleycooper/m2m-openai-math@0.3.0`), so any hosted eval or training config just cites `env.taskset.id = "harleycooper/m2m-openai-math@0.3.0"`.
3. **Verifiable Grading Without Human Labelers (RLVR, Total = `1.00`):**
   - `0.20` **`format_and_safety`:** parses `<plan>{...}</plan>` + `<manim_code>...</manim_code>`, verifies Python AST syntax, blocks dangerous imports/calls (`os`, `subprocess`, `socket`, `open`, `eval`, `exec`), and checks `ThreeDScene` camera & `add_fixed_in_frame_mobjects` rules.
   - `0.25` **`math_and_lean_fidelity`:** verifies required formulas/concepts appear in actual rendered `Text`/`MathTex` strings (not `# comments`), evaluates numerical `verify_math` expressions safely via AST, and enforces Lean epistemic honesty (no claiming an unformalized preprint is Lean-verified).
   - `0.20` **`visual_staging_and_repair`:** checks multi-act `FadeOut` transitions, viewport safety, typography, and rejects no-op edits in repair mode (`0.0`).
   - `0.35` **`render_execution_and_telemetry`:** if static checks pass, spins up an ephemeral microVM from our custom 1.01 GB image `prime/harleycooper/m2m-manim:v0.19.0`, runs baked `/opt/m2m/probe.py` (`manim -ql --fps 12 -r 640,360`), measures MP4 duration via `ffprobe`, and inspects 3 keyframes (20%, 50%, 85%) for non-blank foreground, edge clipping, contrast, and motion.
4. **RL Post-Training & Checkpoint Deployment:** GRPO samples 8 competing Manim scripts per theorem, rewards the ones that actually compile and render clean MP4s, updates a LoRA adapter (`rank=32`, `alpha=64`), and serves the winning checkpoint on Prime Inference via `prime train deploy`.
5. **Production Flywheel:** [`src/prime/`](../src/prime/) (`math-to-manim-prime`) runs the deployed model on real prompts, uploads traces to Prime Traces, and mines any failed or sub-`0.80` runs straight back into `repair_tasks.jsonl` via `traces mine --merge-env` for the next `prime env push` + RL cycle.

---

## 2. Deployed Hub Artifacts

- **Verifiers v1 Environment:** [`harleycooper/m2m-openai-math@0.3.0`](https://app.primeintellect.ai/dashboard/environments/harleycooper/m2m-openai-math) (`PUBLIC`, ID `fw050n4z6qea8id4rad7qls3`, hardened grader with per-rollout nonce + `nobody` render isolation, on-screen-only corpus, claim-by-claim Lean checks, non-trivial `math_checks`, and curated `claim_gate`, package [`environments/m2m_openai_math/`](../environments/m2m_openai_math/README.md))
  - Direct wheel index: `https://hub.primeintellect.ai/harleycooper/m2m-openai-math/install/simple/`
- **Custom Prime Manim VM Image:** `prime/harleycooper/m2m-manim:v0.19.0` (`PUBLIC`, `966.7 MB`, ID `tjzv390f6x4f0uj6j3hbj0ue`, Dockerfile & probe in [`environments/m2m_openai_math/runtime/`](../environments/m2m_openai_math/runtime/))
  - Cut sandbox infrastructure errors from `37.5%–40.6%` (upstream 4.5 GB image) down to **`0.0%`** across >3,000 live Manim MP4 renders (`~$0.0001–$0.0005` per render).
- **RL Configs (`configs/prime_factory/`):**
  - [`m2m-openai-math-rl-qwen3-30b-a3b-h100.toml`](../configs/prime_factory/m2m-openai-math-rl-qwen3-30b-a3b-h100.toml) — **Champion:** 30-step `all_376` LoRA GRPO on 4× `H100_80GB` (`Qwen/Qwen3-30B-A3B-Instruct-2507`)
  - [`m2m-openai-math-rl-full-h100.toml`](../configs/prime_factory/m2m-openai-math-rl-full-h100.toml) — 45-step `all_376` LoRA GRPO on 2× `H100_80GB` (`Qwen/Qwen3-4B-Instruct-2507`)
  - [`m2m-openai-math-rl-smoke-h100.toml`](../configs/prime_factory/m2m-openai-math-rl-smoke-h100.toml) — 10-step `core_60` smoke run on 2× `H100_80GB`
  - [`m2m-openai-math-export-step30.toml`](../configs/prime_factory/m2m-openai-math-export-step30.toml) — held-out `core_60` `test` split resume-eval config
  - [`m2m-openai-math-rl-smoke.toml`](../configs/prime_factory/m2m-openai-math-rl-smoke.toml) & [`m2m-openai-math-rl-full.toml`](../configs/prime_factory/m2m-openai-math-rl-full.toml) — H200 recipe overlays
- **Older Visual-Repair Environment:** [`harleycooper/m2m2-visual-improvement@0.1.1`](https://app.primeintellect.ai/dashboard/environments/harleycooper/m2m2-visual-improvement) (multi-turn OCR + `typesafe-ai/jev` text-telemetry gym, documented in [`docs/PRIME_INTELLECT_RL.md`](PRIME_INTELLECT_RL.md)).

---

## 3. Verified Live Leaderboard (`core_60` `val`, 32 live Manim VM rollouts, `0.0%` infra error)

![Prime Intellect Model Factory Qwen3-30B-A3B RL Curve and Live Leaderboard](showcase/assets/prime-model-factory-qwen30b-metrics.png)

| Rank | Model / Checkpoint | Run / Eval ID | Avg Reward | `parse_ok` | `ast_safe` | `lean_honesty` | Live MP4 `sandbox_rendered` | `visual_telemetry` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| **#1 (MP4)** | **`Qwen/Qwen3-30B-A3B-Instruct-2507` PI Team RL Step 30** | `ebhotlmdtt9bs19c59c4dlsc` | **`0.8027`** | **`100.0%`** | `96.9%` | `96.1%` | **`59.38%`** | **`0.5402`** |
| **#1 (Reward)** | **`Qwen/Qwen3-30B-A3B-Instruct-2507` Personal RL Step 30** | `q5322aykkb4ngfj3feawduic` | **`0.8162`** | **`100.0%`** | **`100.0%`** | **`99.2%`** | **`56.25%`** | **`0.5161`** |
| #3 | `Qwen/Qwen3-4B-Instruct-2507` Smoke RL Step 10 | `gaqo1fsfh486rufve4dnhp8a` | `0.7799` | `100.0%` | `100.0%` | `98.1%` | `50.00%` | `0.4615` |
| #4 | `Qwen/Qwen3-4B-Instruct-2507` Full376 RL Step 30 | `nca2rrivarmgivr9nf76wvwq` | `0.7694` | `100.0%` | `100.0%` | `100.0%` | `46.88%` | `0.4284` |
| #5 | Untrained `thinkingmachines/inkling-2-mini` | `iop4m2qty6uchs9kp8bpq82d` | `0.7483` | `100.0%` | `100.0%` | `100.0%` | `34.38%` | `0.3152` |
| #6 | Untrained `Qwen/Qwen3-30B-A3B-Instruct-2507` (Step 0) | `q5322aykkb4ngfj3feawduic` | `0.7419` | `96.9%` | `96.9%` | `96.9%` | `40.62%` | `0.3796` |
| #7 | Untrained `Qwen/Qwen3-4B-Instruct-2507` (Step 0) | `nca2rrivarmgivr9nf76wvwq` | `0.6888` | `93.8%` | `90.6%` | `90.6%` | `40.62%` | `0.3673` |
| #8 | Untrained `qwen/qwen3.6-35b-a3b` | `bgslylvbn60zfzuatgyr2qmt` | `0.5004` | `59.4%` | `59.4%` | `58.6%` | `40.62%` | `0.3704` |

### PI Team Replicated Run Breakdown (`ebhotlmdtt9bs19c59c4dlsc` — 4× H100, 73 min, \$23.31)

| Step | Total (`val`) | Format (`/0.20`) | Math & Lean (`/0.25`) | Staging (`/0.20`) | Live Render (`/0.35`) | Live MP4s | Avg Clip Duration |
|---|---:|---:|---:|---:|---:|---:|---:|
| Step 0 (Base) | `0.7219` | `0.1875` | `0.2109` | `0.1859` | `0.1377` | `40.62%` (13/32) | `3.26 s` |
| Step 10 | `0.7017` | `0.1813` | `0.2048` | `0.1787` | `0.1370` | `40.62%` (13/32) | `3.78 s` |
| Step 20 | `0.6859` | `0.1709` | `0.1937` | `0.1637` | `0.1577` | `46.88%` (15/32) | `5.30 s` |
| **Step 30** | **`0.8027`** | **`0.1944`** | **`0.2167`** | **`0.1913`** | **`0.2003`** | **`59.38%` (19/32)** | **`7.32 s`** |

- **Unmodified Step 30 open-weights renders (early baseline vs. frontier):** [`docs/showcase/prime-rl-qwen30b-step30/`](showcase/prime-rl-qwen30b-step30/) contains two raw 720p30 MP4s, GIFs, 6-frame contact sheets, unmodified Step 30 Python scenes, and Prime Trace metadata (`f324_lipschitz_equivalence.py`, 23.7 s, reward `0.958`, telemetry `0.9949`; `f257_hyperbolic_cat0.py`, 19.0 s, reward `0.956`, telemetry `0.9070`). These are intentionally shown **unpolished** as our Step 30 open-weights baseline (~3B active params, single-shot, $23.31 of RL)—much simpler visually than our frontier Claude Fable 5.2 / Gemini 4 Neon films, with visible layout flaws (such as tilted 3D LaTeX and sparse staging). Over the coming months of tinkering and training, the loop closes that gap via richer visual/OCR/HUD rewards (`v0.3+`), multi-turn render-inspect-repair rollouts inside the microVM, frontier-trajectory SFT warm-starts + longer RL runs (100–300+ steps), and continuous trace mining (`traces mine --merge-env`).
- **Quick 15-step `Qwen/Qwen3.5-9B` run (`d2m9p5f79rq1cv0s3s5plvpe`, 2× H100, \$2.71):** live MP4 render rate moved `18.75%` → `25.00%` (`vis: 0.1766 → 0.2335`).
- **Prime `checkpoint-deploy` GPU-catalog status (as of Dec 10, 2026):** Both `ebhotlmdtt9bs19c59c4dlsc-step_30` and `d2m9p5f79rq1cv0s3s5plvpe-step_15` trained cleanly under `PI Team` (`cmxgh9r27002u5sguo86xlc7s`), but Prime's on-demand inference catalog currently defines serving profiles only for `NVIDIA-RTX-PRO-6000-Blackwell-Server-Edition` (11 models) and `NVIDIA-H200` (13 models), with **0 `H100_80GB` profiles**—so deploying an `H100_80GB` on-demand run returns `"This model isn't configured for this cluster's GPUs"` (`$0.00` billed) until `RTX_PRO_6000B_96GB` or `H200_141GB` training capacity opens (or Prime adds H100 inference).

### Earlier Personal Run Breakdown (`q5322aykkb4ngfj3feawduic` — 4× H100, 73 min, \$23.31)

| Step | Total (`val`) | Format (`/0.20`) | Math & Lean (`/0.25`) | Staging (`/0.20`) | Live Render (`/0.35`) | Live MP4s | Avg Clip Duration |
|---|---:|---:|---:|---:|---:|---:|---:|
| Step 0 (Base) | `0.7419` | `0.1934` | `0.2187` | `0.1913` | `0.1385` | `40.62%` (13/32) | `3.44 s` |
| Step 10 | `0.7316` | `0.1869` | `0.2123` | `0.1838` | `0.1486` | `43.75%` (14/32) | `4.03 s` |
| Step 20 | `0.7387` | `0.1928` | `0.2168` | `0.1915` | `0.1376` | `40.62%` (13/32) | `3.02 s` |
| **Step 30** | **`0.8162`** | **`0.2000`** | **`0.2265`** | **`0.1994`** | **`0.1904`** | **`56.25%` (18/32)** | **`7.07 s`** |

- **Empirical caveats:** `core_60` `val` has 32 rollouts (so ±5 MP4s still carries sample variance), and mean mismatch KL at Step 30 is only `0.0029` (`lr = 1e-5`), meaning the LoRA has substantial headroom if trained longer (60–100 steps).
- **Held-out `core_60` `test` generalization (`wndrkauzg350wt37ihcc319l`):** Resuming `Qwen3-4B` Step 30 onto the never-seen `test` split scored **`0.7565` avg reward**, **`100.0%` `parse_ok`**, **`100.0%` `ast_safe`**, **`46.88%` live MP4s**, **`0.4292` visual telemetry**, and **`0.0%` infra error** (confirming zero overfitting vs. `val` `0.7694` / `46.88%`).

---

## 4. Operator Runbook: Team Deployment & Continuous Flywheel

Prime's `POST /inference/checkpoint-deploy` endpoint requires the training run to belong to a **Prime Team** (`HTTP 409: Checkpoint deploys need a run that belongs to a team` on personal-context runs). Once your `PI Team` (`trainingteam`, ID `cmxgh9r27002u5sguo86xlc7s`) wallet is funded:

```bash
# 1. Switch CLI context to your Prime Team
prime switch trainingteam
prime --plain wallet

# 2. Launch the winning Qwen3-30B-A3B config under the team
python scripts/prime_factory_pipeline.py train \
  --config configs/prime_factory/m2m-openai-math-rl-qwen3-30b-a3b-h100.toml \
  --run-id team-qwen30b-v1 --allow-dirty

# 3. Deploy Step 30 to Prime Inference as an OpenAI-compatible endpoint
python scripts/prime_factory_pipeline.py deploy-checkpoint \
  --train-run-id <TEAM_RUN_ID> --step 30 --team cmxgh9r27002u5sguo86xlc7s \
  --run-id team-qwen30b-v1 --allow-dirty

# 4. Generate a film against the deployed Model Factory checkpoint & upload traces
math-to-manim-prime run "Explain Family 017: the irrationality exponent of pi" \
  --model <SERVED_MODEL_ALIAS> --render --runtime local -q h --upload-traces

# 5. Close the flywheel: mine weak/failed production runs into repair_tasks.jsonl & push next env version
python scripts/prime_factory_pipeline.py mine-traces --merge-env --run-id team-qwen30b-v1 --allow-dirty
python scripts/prime_factory_pipeline.py preflight --run-id team-qwen30b-v1 --allow-dirty
python scripts/prime_factory_pipeline.py push-env --run-id team-qwen30b-v1 --allow-dirty
```

Or invoke trace mining directly through the `math-to-manim-prime` CLI:

```bash
math-to-manim-prime traces mine --threshold 0.80 --merge-env
```

---

## 5. Experiment Log: Looking for a Real Learning Signal

We keep running the loop and record every run here, the weak ones too, until a run shows a learning signal that also holds on tasks the model did not train on. A signal comes either from better data (tasks, rewards, samples we can inspect) or from longer runs. Each entry links its full record.

| Date | Run | Model, steps, GPUs | Tasks | Held-out result | Train result | Cost | Record |
|---|---|---|---|---|---|---:|---|
| 2026-12-13 | `k8oqkcibj6ji2ghqshf39zof` | Qwen3.5-9B LoRA, 15 GRPO steps, 2× H100 | `family_382` tier of `m2m-openai-math@0.3.1` (6 train, 2 val) | reward `0.262 → 0.272`, MP4s `0/16 → 0/16`, `ast_safe` `43.8%` both | reward `~0.54 → ~0.61`, MP4 rate `0%` (steps 1–7) → `0–20%` (steps 8–15) | \$3.11 | [family382-qwen35-9b](prime_rl_runs/family382-qwen35-9b/README.md) |

### 2026-12-13: family 382 (transcendence), Qwen3.5-9B, 15 steps

- **Why:** the film [The Number Is a Path](showcase/number-is-a-path/README.md) explained family 382 of openai/math (added 12 December 2026). This run asks whether the Model Factory loop can learn to make scenes for the same material.
- **Data:** family 382 is newer than the pinned 376-family curriculum, so `m2m-openai-math@0.3.1` adds a `family_382` tier: one synthesis task for each of its 8 manuscripts, from openai/math at `0a7d702`, built by [`scripts/build_family_382_tier.py`](../scripts/build_family_382_tier.py). The required formulas are set by hand from each abstract. The Lean status follows the scope note `lean/docs/382.md`. Train: arithmetic tensor geometry, adelic comparison, monodromy, Schanuel, p-adic Schanuel, Leopoldt and Gross–Kuz'min. Val: Mumford–Tate, odd zeta values.
- **Config:** [`m2m-openai-math-rl-qwen35-9b-family382-h100.toml`](../configs/prime_factory/m2m-openai-math-rl-qwen35-9b-family382-h100.toml), the recipe of the 9 December 9B run (LoRA rank 32, lr `2e-5`, batch 16, group 8) with eval `group_size = 8`.
- **Result:** some learning on the 6 training tasks, none on the 2 held-out tasks. No held-out scene rendered before or after training, and more than half of the held-out rollouts failed the AST safety check. Output length fell from 3955 to 1994 tokens.
- **What we could not see:** Prime stored no rollout samples for this run, so the scenes (for example for the Schanuel task) cannot be inspected.
- **Next:** turn on sample logging so failures can be read; find out why `ast_safe` is low on the held-out tasks; more tasks per family or more families in each split; longer runs once the wallet allows (the 30-step 30B recipe costs about \$23).
