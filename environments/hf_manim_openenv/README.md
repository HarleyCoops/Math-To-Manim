---
title: Math-To-Manim Visual RL OpenEnv
emoji: 🎬
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
license: mit
tags:
  - openenv
  - reinforcement-learning
  - trl
  - grpo
  - trackio
  - manim
---

# Math-To-Manim Visual RL OpenEnv (100% Hugging Face Silo)

Standalone OpenEnv-compatible environment server, TRL GRPO rollout target, and
Hugging Face Datasets + Trackio trace sink for Math-To-Manim visual improvement.

- **Zero Prime / Zero W&B dependencies**: everything runs inside Hugging Face
  (HF Spaces + HF Datasets + Trackio + TRL + HF Jobs).
- **Single-turn (`max_turns=1`) & Multi-turn (`max_turns=3`)**: supports direct
  parity comparisons with single-shot RL as well as iterative refinement loops.
- **Endpoints**:
  - `GET /health`
  - `GET /schema`
  - `GET /tasks`
  - `POST /reset`
  - `POST /step`
  - `GET /state`
  - `WS /ws`
