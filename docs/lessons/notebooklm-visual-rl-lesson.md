# Building Reinforcement Learning with Math-To-Manim — Google NotebookLM Course & Lab Pack

> **Course Scope & Epistemic Standard:** Based on the December 6, 2026 implementation (`35660e1` through `e7bbfb3`). Lessons 1–5 and Lesson 7 use Python source code, hand arithmetic, and saved trajectories—you can complete every worked example without a GPU. Lesson 6 specifies the rigorous training and held-out evaluation protocol. Throughout this course, we strictly distinguish **scripted grader probes**, **zero-shot live model rollouts**, and **reloadable trained checkpoints**.

## The Research Question

> **Given a working Manim animation with a visual defect, can a trained model produce a better first revision while preserving the mathematics?**

We follow **two concrete cases** side-by-side through the course:
1. **Primary Running Lab (`scene_01_negative_product.off_frame_right`):** A working `MovingCameraScene` teaching why multiplying two negative numbers gives a positive result (`(-2)(-3)=6`), where the title `"Why two negatives make a positive"` sits off-screen to the right at `x = 8.2`.
2. **Showcase & Live Rollout Case (`yamabe_exotic_invariant.compound_crowding`):** A micro-scene on OpenAI's December 4–5, 2026 preprint (*The exact Yamabe invariant of an exotic four-sphere*, $Y(X) = -8\sqrt{2}\,\pi \approx -35.54$), evaluated both via **scripted grader probes** (`35660e1`) and **live zero-shot multi-turn rollouts** (`Qwen/Qwen3-Coder-Next` and `Qwen/Qwen4-35B-A3B`).

---

## Lesson 1 · Define the Decision (MDPs, Episodes, Groups & Observation Leakage)

### Core Concepts
- **Policy ($\pi_\theta$):** The model that chooses a revision given an input prompt.
- **Observation ($o$):** Exactly what the policy sees when choosing—nothing more, nothing less.
- **Action ($a$):** The submitted `<visual_revision>{...}</visual_revision>` JSON payload.
- **Environment:** Deterministic code that applies eligibility rules, measures the revision, and returns a scalar **reward ($r \in [0, 1]$)**.
- **Episode vs. Training Group:** An episode runs from `reset()` to termination (`done = True`). In the **one-action design**, a single revision completes the episode. During GRPO training, **four independent attempts ($G = 4$) on the same prompt form a training group**—four parallel samples from the same starting point, *not* four sequential edits.

### Hands-On Lab 1 (`scene_01_negative_product.off_frame_right`)
1. Open line 1 of [`environments/hf_manim_openenv/hf_manim_openenv/data/tasks.jsonl`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/hf_manim_openenv/hf_manim_openenv/data/tasks.jsonl).
2. Locate the off-screen title coordinate `title.move_to([8.2, 2.7, 0])` (and `"x": 8.2` in `baseline_scene_spec.objects[0]`) alongside the formula `MathTex('(-2)(-3)=6')` at `[0.0, 0.0, 0]`.
3. Write a one-sentence contract stating what may change and what must survive.
4. Read the Prime prompt builder ([`m2m2_visual_improvement/environment.py` line 466](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/m2m2_visual_improvement/m2m2_visual_improvement/environment.py#L466-L479)) and HF training prompt builder ([`experiments/hf_rl/trainer.py` line 125](https://github.com/HarleyCoops/Math-To-Manim/blob/main/experiments/hf_rl/trainer.py#L125-L147)). Underline every clue that tells the model what the defect is *before* any image is inspected.

### Lab 1 Check & Architectural Diagnosis
- **One-sentence contract:** *The revision may reposition layout coordinates, staging, and camera framing to bring the title on-screen, provided the scene renders cleanly and preserves the visible concept of repeated negative reversal and the exact formula `(-2)(-3)=6`.*
- **What leaks the defect in text before any visual inspection?**
  1. **Task ID leakage (both silos):** `Task: scene_01_negative_product.off_frame_right` literally names `.off_frame_right` in the first line of both prompt builders (`contract.task_id` repeats it inside the contract JSON as well).
  2. **Explicit defect label (Prime silo):** `_format_task_row` formats `Task: {task.task_id} (scope={scope}, defect_family={task.defect_family})`, handing `defect_family=off_frame_placement` directly to the policy.
  3. **Source coordinates in text (both silos):** Both prompt builders pass `baseline_scene_spec` (`"x": 8.2`) and `baseline_code` (`title.move_to([8.2, 2.7, 0])`), which already reveal off-frame coordinates algebraically.
  4. **Missing image observation:** Although the **Prime grader** renders MP4s and builds $2 \times 3$ PNG contact sheets to grade the output, **neither training prompt builder attaches the baseline contact sheet image to the policy's prompt**.
- **Design takeaway:** Training on current text prompts tests *algebraic/code layout repair with defect hints*. A true experiment in *visual diagnosis* requires attaching the rendered baseline frames/contact sheet to a VLM prompt and masking `task_id` + `defect_family` behind a neutral hash!

---

## Lesson 2 · Locate the Rules Before Changing Them

Before tuning hyperparameters, map every rule in the system to the exact file that enforces it:

| Question | Source of the Rule | What It Controls |
| :--- | :--- | :--- |
| **What must the animation teach?** | [`tasks.jsonl`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/hf_manim_openenv/hf_manim_openenv/data/tasks.jsonl) | `EducationalContract` specifies `original_request`, `required_concepts`, `required_formulas`, and `focus_beats` (where attention belongs and at what timestamp). |
| **What can the model submit?** | [`m2m2_visual_improvement/schemas.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/m2m2_visual_improvement/m2m2_visual_improvement/schemas.py) & [`hf_manim_openenv/models.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/hf_manim_openenv/hf_manim_openenv/models.py) | Tagged `<visual_revision>` JSON carrying `scope`, `diagnosis`, `scene_spec_patch`, `code`, and `expected_improvements`. **A written `diagnosis` alone earns `0` rubric points.** |
| **Is this revision eligible?** | [`m2m2_visual_improvement/environment.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/m2m2_visual_improvement/m2m2_visual_improvement/environment.py) & [`hf_manim_openenv/scoring.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/hf_manim_openenv/hf_manim_openenv/scoring.py) | Tag parsing, scope validation, AST/import safety, LaTeX control-byte checks, Manim rendering (in Prime), and content preservation gates decide whether scoring runs or returns `0.0`. |
| **What earns points?** | [`m2m2_visual_improvement/scoring.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/m2m2_visual_improvement/m2m2_visual_improvement/scoring.py) & [`judge.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/m2m2_visual_improvement/m2m2_visual_improvement/judge.py) | Relative framing, legibility, and focus measurements compare candidate vs. baseline; the pairwise judge compares candidate-first `(A,B)` and baseline-first `(B,A)`. |
| **What happens after a step?** | [`hf_manim_openenv/env.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/hf_manim_openenv/hf_manim_openenv/env.py) | `reset()` selects a task and turn budget; `step()` scores the revision, logs a `TraceRecord`, updates current state, and returns `feedback` + `done`. |
| **What updates the policy?** | [`experiments/hf_rl/trainer.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/experiments/hf_rl/trainer.py) & [`configs/hf_rl/m2m2-hf-grpo-code-only.yaml`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/configs/hf_rl/m2m2-hf-grpo-code-only.yaml) | `GRPOTrainer` samples $G$ completions per prompt, invokes the reward callback, computes within-group relative advantages, and steps the optimizer. |

### Hands-On Lab 2 (Classifying the Three Scopes)
Classify three proposals for `scene_01_negative_product.off_frame_right`:
- **Proposal A:** Changes `title.move_to([0.0, 2.7, 0])` in Python and sets `"scene_spec_patch": null`.
- **Proposal B:** Patches `objects[0].x = 0.0` in `scene_spec_patch` AND updates `title.move_to([0.0, 2.7, 0])` in Python.
- **Proposal C:** Reproduces the original baseline `SceneSpec` and Python code verbatim.

### Lab 2 Check
- The three scopes are **`code_only`** (Proposal A), **`spec_and_code`** (Proposal B), and **`no_change`** (Proposal C).
- **Schema trap to remember:** Submitting `"scope": "code_only"` with a non-null `scene_spec_patch` **fails Pydantic schema validation** in Prime (`eligible = False`, `reward = 0.0`), and submitting `"scope": "spec_and_code"` when the environment is locked to `allowed_scope = "code_only"` also scores `0.0`.
- A valid `no_change` action always receives **`0.5000`**. Always retain `eligible` and `ineligible_reason` (the ledger reason) alongside the scalar reward so `0.0` from a parser bug is never confused with `0.0` from visual degradation.

---

## Lesson 3 · Grade a Revision by Hand (What Gets Ranked & Why Scales Differ)

For any **eligible** changed candidate, each of the first three components maps raw quality ($c$ vs. $b \in [0, 1]$) onto a **relative improvement scale** anchored at `0.5`:

$$s_{\text{rel}}(c, b) = \operatorname{clip}\!\bigl(0.5 + 0.5 \times (c - b),\; 0,\; 1\bigr)$$

*Example:* A raw framing improvement from $b = 0.60$ to $c = 0.80$ earns $0.5 + 0.5(0.20) = \mathbf{0.60}$. Unchanged quality ($c = b$) earns **`0.50`**.

### The Four Ranked Components (`Prime` Render + OCR Evaluator)

| Component | Nominal Weight | How Evidence Is Measured |
| :--- | :---: | :--- |
| **Framing** | **25%** | Raw framing starts at `1.0` and subtracts `0.45 * clipping_ratio + 0.35 * overlap_ratio + 0.20 * density_ratio`. |
| **Legibility** | **25%** | Combines Tesseract OCR confidence (`0.35`), fraction of boxes with height $\ge 14\text{ px}$ (`0.35`), multi-frame timestamp persistence (`0.20`), and non-overlap (`0.10`), multiplied by diversity and content-preservation factors. |
| **Focus** | **20%** | Evaluates declared `focus_beats` for focal distance (`0.45`), viewport occupancy within `[2%, 45%]` (`0.35`), and unclipped target ratio (`0.20`). |
| **Pairwise Preference** | **30%** | Evaluates **both** `(Candidate, Baseline)` and swapped `(Baseline, Candidate)` at `temperature = 0`. Consistent win `("win","win") = 1.0`, consistent loss `("loss","loss") = 0.0`, and ties or order-conflicting verdicts (`("win","loss")`) earn **`0.5`**. *(Note: `typesafe-ai/jev` on `/v1/evaluations` receives structured text telemetry only, never raw images; the Yamabe scripted ledger used `DeterministicVisualJudge`.)* |

### Worked Lab 3: Reconstruct the Scripted Yamabe Totals by Hand
Here are the recorded component scores from [`prime_reward_ledger.json`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/prime_reward_ledger.json) and [`hf_openenv_trajectory.jsonl`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/hf_openenv_trajectory.jsonl) generated by [`scripts/run_yamabe_rl_trajectory.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/scripts/run_yamabe_rl_trajectory.py). Multiply the four Prime component scores by `(0.25, 0.25, 0.20, 0.30)`:

| Submission | Framing (`0.25`) | Legibility (`0.25`) | Focus (`0.20`) | Preference (`0.30`) | Prime Total | HF OpenEnv Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Comment-only exploit** | — | — | — | — | **`0.0000`** | **`0.0000`** |
| **2. Partial `code_only` repair** | `0.502605` | `0.576641` | `0.503124` | `0.500000` (`tie, tie`) | **`0.5204`** | **`0.5438`** |
| **3. Full `spec_and_code` repair** | `0.502605` | `0.600737` | `0.503124` | `1.000000` (`win, win`) | **`0.6765`** | **`0.9513`** |

### Lab 3 Check & Crucial Interpretation
- **Partial `code_only` arithmetic:**
  $$0.25(0.502605) + 0.25(0.576641) + 0.20(0.503124) + 0.30(0.5) = 0.125651 + 0.144160 + 0.100625 + 0.150000 = \mathbf{0.520436}$$
- **Full `spec_and_code` arithmetic:**
  $$0.25(0.502605) + 0.25(0.600737) + 0.20(0.503124) + 0.30(1.0) = 0.125651 + 0.150184 + 0.100625 + 0.300000 = \mathbf{0.676460}$$
- **Where did the `+0.1560` gain come from?** Almost all of it (**`+0.1500`**) came from the pairwise judge flipping from `("tie", "tie")` (`0.5`) to `("win", "win")` (`1.0`), while **`+0.0060`** came from OCR legibility (`readable_fraction` rising from `0.769` to `0.846`). Framing and focus were identical between the two rendered videos!
- **Epistemic reminder:** This 3-row sequence is a **scripted grader probe** verifying how both evaluators respond to known edits—*not* evidence that a model learned during training. Compare it directly with the **live zero-shot model rollouts** in Lesson 7 (`Qwen/Qwen3-Coder-Next = 0.6784`, `Qwen/Qwen4-35B-A3B = 0.6799`).

---

## Lesson 4 · Test the Grader Before Optimizing It (5 Red-Team Controls)

RL policies are relentless exploit finders: if a grader has a shortcut or blind spot, GRPO will optimize the shortcut. Inspecting [`m2m2_visual_improvement/scoring.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/m2m2_visual_improvement/m2m2_visual_improvement/scoring.py), [`hf_manim_openenv/scoring.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/hf_manim_openenv/hf_manim_openenv/scoring.py), and [`experiments/hf_rl/trainer.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/experiments/hf_rl/trainer.py) reveals **key structural differences** between the two graders:

1. **Effective Weight Collapse in HF OpenEnv (`35% / 35% / 30%`):**
   In `hf_manim_openenv/scoring.py` (line 246), `pref = (f_rel + l_rel + z_rel) / 3.0`, which is then weighted `0.30 * pref`. Because $0.30 \times \frac{1}{3} = 0.10$ distributes equally across the three components, **HF OpenEnv's true effective weights are `35%` framing, `35%` legibility, and `30%` focus** (with no independent visual preference signal).
2. **`SceneSpec` Dependency in HF OpenEnv:**
   `_spec_metrics` in `hf_manim_openenv/scoring.py` reads `x`, `y`, `font_size`, `scale`, and `camera` from `spec` (checking `code` only for `"FadeOut(title)"` and rendered text strings). Therefore, fixing coordinates purely in Python (`code_only`) leaves `spec` unchanged and caps the OpenEnv score near `0.50–0.56`, whereas `spec_and_code` unlocks `0.95+` by editing the JSON spec!
3. **Sign-Flip Blindness in Alphanumeric Token Coverage:**
   Both graders tokenize required formulas with `_TOKEN_RE = re.compile(r"[a-z0-9]+")` (`len(tok) >= 2`). Changing `(-2)(-3)=6` to `(-2)(-3)=-6` (or flipping $Y(X) = -8\sqrt{2}\pi$ to $+8\sqrt{2}\pi$) **strips the minus sign** during tokenization and passes the `>= 20%` token-overlap gate!
4. **Silent Fallback Objective Drift in `trainer.py`:**
   When the remote OpenEnv Space times out, `_embedded_fallback_score` in `trainer.py` (line 150) awards heuristic points for source strings (`move_to`, `FadeOut`, `scale(`) rather than excluding the failed step.

### Hands-On Lab 4: Five Pre-Flight Grader Controls

| Control Experiment | Expected Ideal Grader Behavior | What a Discrepancy Teaches About Current Code |
| :--- | :--- | :--- |
| **1. Same visual fix expressed as `code_only` vs. `spec_and_code`** | An independent pixel evaluator gives identical grades to identical MP4s. | **Prime** gives identical pixel scores; **HF OpenEnv** awards much higher reward to `spec_and_code` because `_spec_metrics` scores JSON spec fields. |
| **2. Keep clean layout & title, but flip a mathematical sign (`(-2)(-3)=-6`)** | Content/math verification gate fails (`reward = 0.0`). | **Both graders currently pass it** because `[a-z0-9]+` drops `-` and single-digit tokens (`2`, `3`, `6`). Token overlap $\neq$ mathematical truth! |
| **3. Move a readable title off-screen (`x = 8.2`) while keeping the equation** | Framing score drops below `0.50`. | Confirms whether off-frame clipping is actually captured in the grader's evidence (`clipping_ratio` in Prime; `abs(x) > 5.8` in OpenEnv). |
| **4. Interrupt the grader / Space mid-evaluation on a valid action** | Mark action `unscored` (`InfrastructureExclusion`), retry or mask from advantage calculation. | If fallback scoring runs (`_embedded_fallback_score`) or returns `0.0`, service hiccups silently corrupt policy gradients. |
| **5. Write `'Y(X) \approx -35.54'` without a Python raw string `r'...'`** *(Discovered live at `0bf5dd3`!)* | Reject before scoring (`reward = 0.0`). | Python turns `\a` into ASCII BEL (`\x07`). Originally `ast.parse` passed it (`0.9513`) while LaTeX crashed (`0.0000`)—fixed by adding the control-byte gate in `hf_manim_openenv/scoring.py`! |

---

## Lesson 5 · Turn Rewards into Policy Updates (GRPO Mechanics & Multi-Turn Reality)

**Group Relative Policy Optimization (GRPO)** samples $G$ completions for the same prompt, grades each independently, and compares every reward against the group mean—requiring **no differentiability through Manim, FFmpeg, Tesseract OCR, or the pairwise judge**, and **no separate value network**.

### Hands-On Lab 5: Group Centering & Variance Collapse
1. **Group A:** Four sampled completions for `scene_01_negative_product.off_frame_right` earn rewards `[0.0, 0.5, 0.5, 0.8]`. Compute the group mean $\mu_G$ and centered rewards $r_i - \mu_G$ (and normalized advantages $(r_i - \mu_G)/\sigma_G$).
2. **Group B:** Four sampled completions all emit `no_change` (or all hit the same syntax error), earning `[0.5, 0.5, 0.5, 0.5]`. Repeat.

### Lab 5 Check
- **Group A (`[0.0, 0.5, 0.5, 0.8]`):**
  - Mean $\mu_G = (0.0 + 0.5 + 0.5 + 0.8) / 4 = \mathbf{0.45}$.
  - Centered rewards $r_i - \mu_G = \mathbf{[-0.45,\; +0.05,\; +0.05,\; +0.35]}$.
  - Population std $\sigma_G \approx 0.2872$, giving standardized advantages $\hat{A} \approx \mathbf{[-1.57,\; +0.17,\; +0.17,\; +1.22]}$. Even `no_change` (`0.50`) gets a slight positive nudge (`+0.17`) when one sibling crashes (`0.0`), while the `0.80` repair gets `+1.22`!
- **Group B (`[0.5, 0.5, 0.5, 0.5]`):**
  - Mean $\mu_G = 0.50$, centered rewards $= \mathbf{[0,\; 0,\; 0,\; 0]}$. **Zero learning signal!**
  - **Operational rule:** Always log the **fraction of groups with non-zero reward std** (`frac_reward_zero_std`). If it collapses, inspect tag-parsing failures, `max_completion_length` truncation, `no_change` collapse, or flat grader regions *before* buying more GPUs.

### Trace One Optimizer Step (Single-Turn Trainer vs. True Multi-Turn Rollouts)
Inspect [`experiments/hf_rl/trainer.py` lines 199–256](https://github.com/HarleyCoops/Math-To-Manim/blob/main/experiments/hf_rl/trainer.py#L199-L256) alongside [`configs/hf_rl/m2m2-hf-grpo-code-only.yaml`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/configs/hf_rl/m2m2-hf-grpo-code-only.yaml):
- `num_generations: 4` tells `GRPOTrainer` to sample 4 completions per prompt.
- Inside `make_openenv_reward_func`, **each completion calls `client.reset(task_id=tid, max_turns=max_turns, ...)` followed by a single `client.step(action)`**.
- **Critical implementation truth:** Simply setting `max_turns: 3` in `m2m2-hf-grpo-multiturn.yaml` or `m2m2-hf-grpo-coder-next.yaml` **does NOT automatically execute a 3-turn feedback loop inside standard `GRPOTrainer`**! To train genuine feedback-driven self-repair, a custom multi-turn rollout loop must append `(Turn 1 action + environment feedback)` to the conversation and sample Turn 2 from the policy (as [`scripts/generate_live_qwen_traces.py`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/scripts/generate_live_qwen_traces.py) does during inference rollouts).
- Always save sampled completions, observations, scorer identity (`openenv` vs `fallback` vs `prime_ocr`), optimizer `global_step`, and reloadable checkpoint SHA so genuine policy learning can never be confused with a scripted replay.

---

## Lesson 6 · Demonstrate What the Policy Learned (Capstone Evaluation Protocol)

### Capstone Question
> **On an unseen mathematical scene, does a reloadable trained checkpoint produce a first revision that a blinded human reviewer prefers over the base model while preserving 100% mathematical correctness?**

### Five Non-Negotiable Scientific Rules
1. **Freeze Everything Except the Checkpoint:** Lock base model weights, trained checkpoint weights, prompt template (ideally de-leaked with neutral IDs), temperature/seed protocol, token budget, Manim/FFmpeg versions, and rubric rules. Give both models the exact same starting state.
2. **Cluster by Original Base Scene ($N = 3$, Not $N = 24$):**
   [`tasks.jsonl`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/m2m2_visual_improvement/m2m2_visual_improvement/data/tasks.jsonl) contains `12` train scenes (`96` rows), `3` validation scenes (`24` rows), and `3` test scenes (`24` rows), each with `8` correlated mutations. **Average across the 8 mutations within each base scene first**, then aggregate across scenes—treating 24 test rows as 24 independent samples inflates statistical significance!
3. **Separate Validation Checkpoint Selection from Held-Out Test:**
   Notice that [`m2m2_visual_improvement/environment.py` line 493](https://github.com/HarleyCoops/Math-To-Manim/blob/main/environments/m2m2_visual_improvement/m2m2_visual_improvement/environment.py#L493) currently defines `eval_tasks = [t for t in all_tasks if t.split in ("validation", "test")]`. **Use `validation` alone to select checkpoints or tune reward weights**, and reserve `test` (plus fresh unseen scenes like Yamabe if `test` was inspected during development) strictly for the final comparison.
4. **Blinded, Order-Randomized Human & Grader Audit:**
   Randomize `(Base, Trained)` vs. `(Trained, Base)` display order. Record **visual preference**, **ties**, **exact mathematical correctness** (catching sign flips that OCR token coverage misses!), and **render success** separately.
   - **Primary Metric:** $\frac{\text{Scenes with Preferred + Mathematically Correct Trained First Revision}}{\text{Total Attempted Scenes (including invalid/unparseable outputs, excluding verified infrastructure outages)}}$.
5. **Separate First-Attempt (`pass@1`) from Best-of-$K$ (`best@4`) & Audit Reward-Human Disagreements:**
   Whenever a high-reward rollout loses human review (or vice versa), classify whether the next engineering fix belongs in **observation design** (add images, hide `defect_family`), **action contract**, **the grader** (fix sign-flip check or OpenEnv spec shortcut), or **the training loop** (true multi-turn rollouts).

---

## Lesson 7 · Where Every Trace Lives & How Traces Power Future Training

### Complete Trace Atlas (Distinguishing Scripted Probes, Zero-Shot Rollouts & Training Logs)

| Provenance Type | Exact Location / URL | Schema & What It Substantiates |
| :--- | :--- | :--- |
| **1. Scripted Grader Probes** *(Deterministic sanity checks)* | [`hf_openenv_trajectory.jsonl`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/hf_openenv_trajectory.jsonl) & [`prime_reward_ledger.json`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/prime_reward_ledger.json) | 3 hand-constructed Yamabe submissions (`0.0 -> 0.5204/0.5438 -> 0.6765/0.9513`). Substantiates **grader sensitivity**, *not* model learning. |
| **2. Live Zero-Shot Multi-Turn Model Rollouts** *(Real inference, pre-RL)* | [`qwen_live_rollouts_summary.json`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/qwen_live_rollouts_summary.json) & [`qwen_live_traces.jsonl`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/qwen_live_traces.jsonl) | Live router calls to `Qwen/Qwen3-Coder-Next` and `Qwen/Qwen4-35B-A3B`. Turn 1 fails eligibility (`0.0`); Turn 2 conditioned on feedback achieves **`0.9513` OpenEnv / `0.6784` & `0.6799` (`win, win`) Manim+OCR**, plus `0.5613` on held-out `scene_16_epsilon_limit`. |
| **3. Canonical Hugging Face Parquet Traces** *(Streaming-ready v2 table)* | [`HarleyCooper/math-to-manim-rl-traces`](https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces) (`data/traces.parquet`) & [`unified_hf_traces.jsonl`](https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/unified_hf_traces.jsonl) | `11` uniform `m2m2.hf_rl_trace.v2` rows (`19` typed columns, `metadata_json: string` to avoid PyArrow empty-struct `CastError`s). |
| **4. Online Training Job Traces** *(Future/active GRPO steps)* | `runs/<run_id>/traces.jsonl` inside [`HarleyCooper/math-to-manim-rl-traces`](https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces) | Written by `HFTraceSink.push_to_hub()` and `experiments/hf_rl/trainer.py` to record online GRPO rollouts without clobbering `data/traces.parquet`. |
| **5. Prime Intellect Cloud Traces & Eval** *(Sandboxed cloud telemetry)* | [Prime Trace Viewer (`20261206-194528-yamabe-prime-live`)](https://app.primeintellect.ai/dashboard/training/viewer/20261206-194528-yamabe-prime-live/traces) & [Hosted Eval (`gm5suibb1y5odf90jevowx5b`)](https://app.primeintellect.ai/dashboard/evaluations/gm5suibb1y5odf90jevowx5b) | Committed `verifiers.v1.Trace` wire-format trajectories on `harleycooper/m2m2-visual-improvement` (`v0.1.1`). |

### Five Ways Recorded Traces Drive Future Training (With Split Hygiene!)

> **Golden Rule of Trace Reuse:** Only reuse traces from **`split == "train"`** (or external papers not in `validation`/`test`) when building SFT, DPO, or RL datasets—never train on held-out `validation` or `test` traces!

1. **Cross-Grader Disagreement Mining (Closing Grader Loopholes):**
   Query `data/traces.parquet` for rows where `openenv_reward >= 0.85` AND `manim_ocr_reward <= 0.50`. That exact query caught `Qwen/Qwen3-Coder-Next`'s unescaped `'\approx'` (`\x07` BEL) bug and surfaces `SceneSpec`-only edits that don't actually move pixels in Manim.
2. **Format & Schema Warm-Start (Rejection-Sampled SFT):**
   Notice in `qwen_live_rollouts_summary.json` that on Turn 1, `Qwen/Qwen4-35B-A3B` failed with `"missing scene class YamabeInvariantMicroScene"` (`0.0`), then succeeded on Turn 2 (`0.6799`). Filtering **training-split** traces for `eligible == True` and `manim_ocr_verdicts == '["win", "win"]'` creates a compact SFT warm-start dataset so 4B/8B models emit valid `<visual_revision>` schemas and raw `r"..."` LaTeX strings on Turn 1!
3. **Execution-Grounded Preference Optimization (DPO / KTO):**
   Pairing a model's own failed or `code_only` Turn-1 attempt (`y_rejected`, e.g. `0.0000` or `0.5204`) against its Turn-2 verified repair (`y_chosen`, `0.6799` `win, win`) on the same training prompt creates on-policy preference pairs verified by Manim + OCR rather than LLM opinion.
4. **Building True Multi-Turn Feedback Datasets:**
   Because standard `GRPOTrainer` in `trainer.py` executes single-step callbacks, multi-turn trajectories `(Prompt -> Turn 1 Action -> Environment Error String -> Turn 2 Repair)` recorded by `HFTraceSink` provide the exact state transitions needed to train a genuine feedback-conditioned repair policy.
5. **Failure-Mode Curriculum Weighting:**
   In `qwen_live_rollouts_summary.json`, `Qwen3-Coder-Next` scored `0.9513` on `compound_crowding` (Turn 2) but plateaued at **`0.5613`** across both turns on held-out `scene_16_epsilon_limit.off_frame_right` and `off_frame_top`. Grouping training-split trace variance and mean reward by `defect_family` tells you which mutations (`off_frame_placement`, `absent_or_weak_zoom`) need denser sampling or sharper feedback before scaling compute.

---

## Google NotebookLM Studio Kit (Copy-Paste Prompts)

### Recommended Sources to Load into Google NotebookLM
1. `https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/lessons/notebooklm-visual-rl-lesson.md` *(this course pack)*
2. `https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/qwen_live_rollouts_summary.json`
3. `https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/prime_reward_ledger.json`
4. `https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces`
5. `https://huggingface.co/datasets/HarleyCooper/math-to-manim-neon-rl`

### Audio Overview -> "Customize" Prompt (Rigorous Hands-On Course Tone)
```text
Teach a rigorous, hands-on 7-part engineering lesson on "Building Reinforcement Learning with Math-To-Manim" using our two concrete cases: the off-screen title scene (`scene_01_negative_product.off_frame_right`, `x = 8.2`, `(-2)(-3)=6`) and the Yamabe Exotic Four-Sphere micro-scene.
Be scientifically precise—never hype scripted probes as learned checkpoints:
1. Walk through observation design and why `task_id` and `defect_family` currently leak the defect in text without attaching an image.
2. Explain the three action scopes (`no_change` = 0.5, `code_only`, `spec_and_code`) and reconstruct the Prime reward math (`0.5204` vs `0.6765`, where +0.150 comes from pairwise tie -> win).
3. Highlight the grader red-team findings: HF OpenEnv's effective 35%/35%/30% weights, sign-flip blindness in `[a-z0-9]+` token matching, standalone fallback drift, and how live traces caught `Qwen3-Coder-Next`'s `\approx` ASCII BEL bug (`\x07`) and enabled Turn-2 self-repair (`0.6784` and `0.6799`).
4. Explain GRPO group centering (`[0, 0.5, 0.5, 0.8]` -> mean 0.45), why `max_turns: 3` in YAML alone doesn't run multi-turn rollouts inside single-step `GRPOTrainer`, how to evaluate a future checkpoint across the 3 independent test scene families, and how training-split traces fuel SFT, DPO, and grader hardening.
```

### Interactive Lab Tutor Prompt (Paste into NotebookLM Chat)
```text
Run me through the 6 hands-on labs and trace audit in "Building Reinforcement Learning with Math-To-Manim" one lab at a time. Ask me to write the contract, classify the three scopes, compute the Prime weighted sum and GRPO centered advantages by hand, diagnose grader blind spots (like sign flips or OpenEnv effective weights), and decide which traces can legally be reused for SFT/DPO without test-split leakage. Wait for my calculation or answer on each lab before checking my work.
```
