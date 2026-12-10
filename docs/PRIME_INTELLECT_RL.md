# Prime Intellect Model Factory & RL Integration (`prime >= 0.32.0`)

> **Current Model Factory Guide (Recommended):** For the active 376-family `openai/math` Verifiers v1 environment (`harleycooper/m2m-openai-math@0.2.2`), custom Manim microVM (`prime/harleycooper/m2m-manim:v0.19.0`), verified `Qwen3-30B-A3B` RL leaderboard, and team deployment + flywheel runbook, see **[docs/PRIME_MODEL_FACTORY.md](PRIME_MODEL_FACTORY.md)**. This document covers the `src/prime/` generation silo and the multi-turn `m2m2-visual-improvement` OCR + `typesafe-ai/jev` repair gym.

Math-To-Manim ships a complete **Prime Intellect Model Factory** closed loop spanning film generation (`src/prime/`), microVM sandbox execution (`prime-sandboxes`), trace ingestion (`prime-traces`), hosted `verifiers` evaluations, hosted RL post-training (`prime train`), and one-command checkpoint deployment back to Prime Inference (`prime train deploy`).

- **Generation Silo (`math-to-manim-prime` / `m2m-prime`):** [`src/prime/`](../src/prime/)
- **Verifiers v1 Environment Package (`VisualImprovementEnv`):** [`environments/m2m2_visual_improvement/`](../environments/m2m2_visual_improvement/) (`harleycooper/m2m2-visual-improvement`)
- **Model Factory Orchestrator (`prime >= 0.32.0`):** [`scripts/prime_factory_pipeline.py`](../scripts/prime_factory_pipeline.py)
- **Model Factory Configs:** [`configs/prime_factory/m2m2-factory-rl-smoke.toml`](../configs/prime_factory/m2m2-factory-rl-smoke.toml) · [`configs/prime_factory/m2m2-factory-rl-full.toml`](../configs/prime_factory/m2m2-factory-rl-full.toml)
- **Legacy 4-Arm Experiment Launcher:** [`scripts/prime_visual_experiment.py`](../scripts/prime_visual_experiment.py)

---

## 1. Closed-Loop Model Factory Flywheel

```mermaid
flowchart LR
    GEN["1. Generate Film\nmath-to-manim-prime (src/prime/)\napi.pinference.ai + Prime Sandboxes"] --> TR["2. Prime Traces\nprime traces upload\nprime_traces.jsonl"]
    GEN --> ENV["3. Verifiers v1 Hub Env\nprime env push\nVisualImprovementEnv"]
    ENV --> EVAL["4. Hosted Eval + Sandboxes\nprime eval run --hosted\ntypesafe-ai/jev (/v1/evaluations)"]
    ENV --> RL["5. Hosted RL Post-Training\nprime train m2m2-factory-rl-full.toml\nQwen3-VL-4B-Instruct"]
    RL --> DEP["6. Deploy Checkpoint\nprime train deploy <run_id> --step 50\nOpenAI-compatible endpoint"]
    DEP --> GEN
```

1. **Generate (`src/prime/` · `math-to-manim-prime`):** Calls Prime Inference (`https://api.pinference.ai/api/v1/chat/completions`) using any catalog model (`deepseek/deepseek-v4-pro`, `Qwen/Qwen3-235B-A22B-Instruct-2507`, `anthropic/claude-fable-5.2`) **or** a deployed Model Factory RL checkpoint (`<servedModelAlias>` or `<base_model>:<adapter_id>`), verifies constants with `verify_math` and `check_scene`, renders locally or inside an ephemeral **Prime Sandboxes** microVM (`--runtime sandbox`), optionally runs structured text-telemetry evaluation via `/v1/evaluations` (`typesafe-ai/jev`, strictly text-only observations), and emits `prime_traces.jsonl`.
2. **Environment & Sandbox Runtime (`environments/m2m2_visual_improvement/`):** Exports `VisualImprovementEnv` (automatically indexed as a `v1` `env` component on `prime env push`), `PrimeSandboxRunner` (`prime-sandboxes>=0.5.0`), `PrimeEvaluationJudgeClient` (`/v1/evaluations`), `TesseractOcrEngine` anti-reward-hacking gates, and filesystem-only adapters for `prime`, `neon`, `mythos`, and `sol`.
3. **Train & Redeploy (`scripts/prime_factory_pipeline.py`):** Pushes the environment to Prime Environments Hub, runs hosted sandbox evaluations, launches `prime train`, and deploys checkpoints (`prime train deploy`) straight back to Prime Inference.

---

## 2. Quickstart: Authenticate & Run `math-to-manim-prime`

Upgrade to `prime >= 0.32.0` (works natively on Windows PowerShell and Ubuntu WSL) and authenticate once:

```bash
uv tool install --force "prime>=0.32.0"
prime login
prime --plain whoami
```

Check the Prime silo toolchain and generate a 3D film:

```bash
# Check Prime CLI 0.32+, auth validity, Manim, FFmpeg, and Tesseract
math-to-manim-prime doctor

# List live Prime Inference models
math-to-manim-prime models

# Deterministic offline 3D rehearsal (zero API calls, exports Prime Traces + RL bundle)
math-to-manim-prime run "Explain Hopf linked tori" --backend offline --render -q l

# Live Prime Inference + Prime Sandboxes microVM render + /v1/evaluations review + trace upload
math-to-manim-prime run "Explain the exact Yamabe invariant Y(X) = -8*sqrt(2)*pi" \
  --model deepseek/deepseek-v4-pro --render --runtime sandbox -q m --eval --upload-traces --publish
```

---

## 3. Model Factory End-to-End Commands (`scripts/prime_factory_pipeline.py`)

```bash
# 1. Local preflight (86 unit, anti-reward-hacking, sandbox & v1 component tests)
python scripts/prime_factory_pipeline.py preflight --run-id factory-20261206 --allow-dirty

# 2. Push VisualImprovementEnv to Prime Environments Hub (harleycooper/m2m2-visual-improvement)
python scripts/prime_factory_pipeline.py push-env --run-id factory-20261206 --allow-dirty

# 3. Run hosted evaluation with Prime Sandboxes access & typesafe-ai/jev text-telemetry judge
python scripts/prime_factory_pipeline.py eval-hosted --run-id factory-20261206 --allow-dirty

# 4. Validate RL config and launch Model Factory Hosted Training
python scripts/prime_factory_pipeline.py validate-config --config configs/prime_factory/m2m2-factory-rl-smoke.toml --run-id factory-20261206 --allow-dirty
python scripts/prime_factory_pipeline.py train --config configs/prime_factory/m2m2-factory-rl-smoke.toml --run-id factory-20261206 --allow-dirty

# 5. Deploy a trained checkpoint step to Prime Inference & re-run math-to-manim-prime on it
python scripts/prime_factory_pipeline.py deploy-checkpoint --train-run-id <RUN_ID> --step 5 --run-id factory-20261206 --allow-dirty
math-to-manim-prime run "Explain the Yamabe invariant" --model <SERVED_MODEL_ALIAS> --render -q m

# 6. Upload local generation/RL rollouts to Prime Traces & inspect dedicated cluster status
python scripts/prime_factory_pipeline.py upload-traces --traces-file runs/prime_factory_exports/prime_traces.jsonl --run-id factory-20261206 --allow-dirty
python scripts/prime_factory_pipeline.py factory-status --run-id factory-20261206 --allow-dirty
```

---

## 4. Typed Action & Anti-Reward-Hacking Contract

- **Policy output:** `<visual_revision>{"schema_version":"m2m2.visual_revision.v1","scope":"spec_and_code",...}</visual_revision>`.
- **OCR-grounded preservation:** Comments containing required keywords score `0.0` (`visible_content_not_preserved`).
- **Text-only Jev modality:** Whenever `typesafe-ai/jev` is invoked via `/v1/evaluations`, it receives structured text telemetry observations only — never raw images.
- **Reward composition (`RewardLedger`):** `0.25 * framing + 0.25 * legibility + 0.20 * focus + 0.30 * pairwise_preference` (order-swapped `(A,B)` and `(B,A)`).
