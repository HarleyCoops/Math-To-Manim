# Google NotebookLM Lesson: Visual Reinforcement Learning, Reward Ranking & Trace Flywheels in Math-To-Manim

> **Purpose of this Source Document:** Drop this Markdown file (or its GitHub URL) directly into [Google NotebookLM](https://notebooklm.google.com) alongside the linked Hugging Face Dataset Cards and rollout JSONs to generate **Audio Overviews ("Deep Dive" podcasts)**, **Study Guides**, **Flashcards**, and **Interactive Q&A** on how Math-To-Manim closes the Reinforcement Learning (RL) loop for mathematical animation.

---

## Lesson Map & Learning Objectives

By the end of this lesson, you will understand:

1. **Why Visual Code Generation Needs RL:** Why syntax-valid Manim Python still fails visually, and how **Reinforcement Learning with Verifiable Visual Rewards (RLVR)** fixes layout, legibility, and camera focus without erasing mathematical content.
2. **How the Two-Tier Environment Architecture Works:** How the fast programmatic **Hugging Face OpenEnv loop** (`hf_manim_openenv`) pairs with the pixel-and-OCR **Prime Intellect `verifiers` v1 loop** (`m2m2_visual_improvement`).
3. **How GRPO Training Works Step-by-Step:** How **Group Relative Policy Optimization (GRPO)** samples groups of candidate `<visual_revision>` actions, ranks them by relative advantage without a separate value network, and updates policy weights.
4. **What Gets Ranked (Exact Formulas, Gates & Anti-Reward-Hacking):** Every hard eligibility gate (`0.0` instant loss), the `0.5` neutral baseline anchor, the four weighted sub-metrics (`0.25` framing + `0.25` legibility + `0.20` focus + `0.30` pairwise preference), and why `openenv_reward` (`0.9513`) and `manim_ocr_reward` (`0.6799`) live on different numerical scales.
5. **Where Every Trace Lives:** Complete directory of local repo JSON/JSONL files, Hugging Face Parquet datasets, and Prime Intellect Cloud trajectory viewers—including a field-by-field walkthrough of `qwen_live_rollouts_summary.json`.
6. **How Traces Fuel Future Training & Harness Engineering:** Six concrete flywheels—from catching `Qwen/Qwen3-Coder-Next`'s ASCII BEL (`\x07`) LaTeX bug to building SFT warm-starts, DPO preference pairs, multi-turn self-repair datasets, and verifier distillation.

---

## Module 1: The Core Problem — Why Mathematical Animation Needs Visual RL

When a Large Language Model writes Manim Python code from a mathematical prompt (for example, OpenAI's December 2026 preprint *The exact Yamabe invariant of an exotic four-sphere*, proving $Y(X) = -8\sqrt{2}\,\pi \approx -35.543$), **passing `python -m py_compile` is only half the battle**.

Even when Manim renders an MP4 without crashing, six visual defect families routinely ruin learner comprehension:

1. **`off_frame_placement`:** Formulas or labels drift past the $16:9$ camera bounds ($|x| > 5.8$ or $|y| > 3.4$ in Manim coordinates).
2. **`text_formula_crowding`:** Title banners and `MathTex` equations collide vertically ($|y_{\text{title}} - y_{\text{formula}}| < 0.8$).
3. **`below_readability_threshold`:** Tiny font sizes (`font_size < 22`), shrunken formula scales (`scale < 0.55`), or rendered glyph heights below `14 px`.
4. **`excessive_simultaneous_objects`:** Visual clutter from too many simultaneous mobjects (`> 8` decoys on screen at once).
5. **`absent_or_weak_zoom`:** A static camera (`zoom_scale = 1.0`) that never frames the focal geometric region or leaves target viewport occupancy outside `[2%, 45%]`.
6. **`temporal_stacking`:** Writing new equations directly on top of old ones without `FadeOut(...)` or clearing previous beats.

### Why Supervised Fine-Tuning Alone Is Not Enough
- **No negative boundary awareness:** Standard next-token cross-entropy treats a single missing `r` prefix in `'Y(X) \approx -35.54'` as a 1-token typo, whereas in Python `'\a'` becomes ASCII BEL (`\x07`) and breaks LaTeX rendering completely (`reward = 0.0`).
- **Code-layout coupling:** Fixing a crowded scene purely by tweaking imperative lines (`code_only`) hits a ceiling (`~0.52–0.54`) if the underlying scene layout plan (`SceneSpec`) still places objects on top of each other.

### The Hierarchical Action Space (`<visual_revision>`)
Instead of emitting raw Python blindly, the policy acts inside a structured revision harness (`ManimVisualAction`) wrapped in `<visual_revision>{...}</visual_revision>` tags with three explicit scopes:

| Scope | What the Policy Edits | Typical Reward Ceiling | Purpose |
| :--- | :--- | :--- | :--- |
| `no_change` | Returns baseline `SceneSpec` and code untouched | Exactly `0.5000` | Calibrated neutral anchor ("do no harm") |
| `code_only` | Edits executable Manim Python only (`scene_spec_patch = null`) | `~0.52 – 0.58` | Tests imperative code tweaks (`FadeOut`, font tweaks) |
| `spec_and_code` | Jointly patches declarative `SceneSpec` JSON (RFC-7396 merge patch) + Manim Python | Up to `0.9513` (OpenEnv) / `0.6799+` (Manim+OCR) | Full hierarchical layout + camera + code repair |

---

## Module 2: Two-Tier Environment Architecture (Fast Geometry vs. Ground-Truth Pixels)

Math-To-Manim separates provider silos strictly (`tests/test_silo_boundaries.py`) and pairs two complementary RL environments on the **exact same 144-task grouped benchmark** (`12` train base scenes $\times 8 = 96$ train tasks, `3` validation base scenes $\times 8 = 24$ validation tasks, `3` test base scenes $\times 8 = 24$ test tasks, with **zero base-scene leakage across splits**):

### Tier 1: The Fast Programmatic Loop — Hugging Face OpenEnv (`hf_manim_openenv`)
- **Where it runs:** In-process Python or over HTTP on Hugging Face Spaces (`https://huggingface.co/spaces/HarleyCooper/math-to-manim-openenv` via `/reset`, `/step`, `/state`).
- **How it scores:** Sub-millisecond Python `ast` static safety checks, rendered `Text`/`Tex`/`MathTex` argument extraction, and geometric rubric evaluation over `SceneSpec` + code.
- **Judge cost & modality:** **Zero LLM judge calls.** 100% deterministic Python math. Ideal for high-throughput online GRPO rollouts where waiting 15 seconds per Manim render would bottleneck GPU utilization.
- **Security note:** `validate_manim_safety` is an application-level static AST screen (whitelisting `manim`, `math`, `numpy` and blocking `eval`, `exec`, `open`, `popen`, etc.), *not* an OS or container sandbox boundary.

### Tier 2: The Pixel & OCR Ground-Truth Loop — Prime Intellect Model Factory (`m2m2_visual_improvement`)
- **Where it runs:** Packaged on Prime Intellect Environments Hub as `harleycooper/m2m2-visual-improvement` (`verifiers` v1), executing renders inside isolated subprocesses or remote **Prime Sandboxes** (`PrimeSandboxRunner`).
- **How it scores:**
  1. Renders **both** the degraded baseline scene and the model's candidate scene to real MP4s with Manim.
  2. Extracts keyframe PNGs and $2 \times 3$ contact sheets via **FFmpeg** (note: keyframe stills measure layout, OCR legibility, and occupancy at sampled timestamps; stills alone do not prove continuous smooth motion between frames).
  3. Runs **Tesseract OCR** over every sampled frame to verify that required mathematical words/formulas actually appear visibly on screen at readable pixel heights (`>= 14 px`) across multiple timestamps.
  4. Runs **order-swapped blinded pairwise evaluation** (`(Candidate, Baseline)` and `(Baseline, Candidate)` at `temperature = 0`).
- **Three pluggable pairwise judge backends in `judge.py`:**
  - `DeterministicVisualJudge`: Symmetrical grayscale luminance/contrast heuristic for zero-cost offline verification.
  - `GeminiDecisionJudgeClient`: Blinded contact-sheet comparison via `gemini-decision-1` (`0` output tokens).
  - `PrimeEvaluationJudgeClient`: Calls Prime Inference `/v1/evaluations` with `typesafe-ai/jev` (`jev-1.13.0`). **Crucial modality rule:** `typesafe-ai/jev` never sees raw images—it receives **structured text telemetry only** (dimensions, luminance mean, contrast standard deviation, OCR summary, and required concepts).

---

## Module 3: How Training Works — Group Relative Policy Optimization (GRPO)

Both `experiments/hf_rl/trainer.py` (TRL `GRPOTrainer` on Hugging Face Jobs) and `configs/prime_factory/m2m2-factory-rl-full.toml` (Prime Intellect Model Factory) train policies using **GRPO**.

### Step-by-Step Training Loop
Unlike PPO, **GRPO eliminates the separate value/critic network** (cutting memory nearly in half). Instead, it ranks rollouts *against siblings generated for the exact same task*:

1. **Sample a Degraded Task $x$:** Draw a prompt from the `train` split (`96` tasks) containing the immutable `EducationalContract` (`required_concepts`, `required_formulas`), `baseline_scene_spec`, and degraded `baseline_code`.
2. **Generate a Group of $G$ Rollouts:** Sample $G = 4$ (`num_generations: 4` / `rollouts_per_example: 4`) candidate revisions $\{y_1, y_2, y_3, y_4\} \sim \pi_{\theta_{\text{old}}}(\cdot \mid x)$.
   - In **single-turn mode** (`max_turns: 1`), each rollout gets one shot.
   - In **multi-turn mode** (`max_turns: 3`, e.g. `configs/hf_rl/m2m2-hf-grpo-coder-next.yaml`), if Turn 1 fails a gate or leaves room for improvement, the environment returns diagnostic text (`"Ineligible: unescaped control character..."` or component scores) so the policy can self-correct in Turn 2/3.
3. **Evaluate Rewards $\{r_1, \dots, r_G\} \in [0, 1]$:** Run each rollout through the environment harness.
4. **Compute Group-Normalized Advantages:**
   $$\hat{A}_i = \frac{r_i - \mu_G}{\sigma_G + \varepsilon}, \qquad \mu_G = \frac{1}{G}\sum_{j=1}^{G} r_j, \qquad \sigma_G = \sqrt{\frac{1}{G}\sum_{j=1}^{G}(r_j - \mu_G)^2}$$
5. **Policy Gradient Update with KL Anchor:** Maximize clipped surrogate advantage while penalizing KL divergence $D_{\text{KL}}(\pi_\theta \,\|\, \pi_{\text{ref}})$ at `learning_rate = 1.0e-6` so the coder model improves visual staging without forgetting general Python or Manim syntax.

### Worked Numerical Example (Yamabe Exotic Four-Sphere Group of $G = 4$)
Suppose for `yamabe_exotic_invariant.compound_crowding`, a policy samples four candidate completions in one GRPO step:

| Rollout | Strategy Emitted by Policy | OpenEnv Reward $r_i$ | Group Advantage $\hat{A}_i$ | Gradient Direction |
| :--- | :--- | :---: | :---: | :--- |
| $y_1$ | Comment-only exploit (`# Y(X) = -8\sqrt{2}\pi` in comments, blank scene) | `0.0000` | **$-1.475$** | Strongly **penalized** (pushed down) |
| $y_2$ | `no_change` (returns degraded baseline untouched) | `0.5000` | **$+0.004$** | Essentially **neutral** (`0` update) |
| $y_3$ | `code_only` tweak (adds `FadeOut(title)`, keeps crowded `SceneSpec`) | `0.5437` | **$+0.133$** | Mildly **reinforced** |
| $y_4$ | Full `spec_and_code` repair (recenters coordinates, fixes scale & camera zoom) | `0.9513` | **$+1.338$** | Strongly **reinforced** (pushed up) |

*(Here $\mu_G = 0.4988$ and $\sigma_G = 0.3382$.)* Notice why anchoring `no_change` at `0.5000` is so important: **reward hacking or breaking syntax (`0.0000`) receives a massive negative advantage compared to doing nothing (`0.5000`), while only genuine visual improvement above baseline earns strong positive advantage.**

---

## Module 4: What Gets Ranked — Exact Gates, Sub-Metrics & Why the Two Reward Scales Differ

Every candidate action passes through a **two-stage funnel**: first **Hard Eligibility Gates**, then **Relative Weighted Ranking**.

### Stage 1: Hard Eligibility Gates (`eligible = False` $\Rightarrow$ Instant `0.0000`)
If *any* gate fails, all sub-metrics are zeroed out (`reward = 0.0`, verdicts `["loss", "loss"]`):

1. **AST & ThreeDScene Safety Gate:** Must parse via `ast.parse`, define the required `Scene` subclass with `construct(self)`, import only `manim`/`math`/`numpy`, call no forbidden functions (`eval`, `exec`, `open`, `popen`, `system`), and never call `self.camera.animate` inside a `ThreeDScene` (must use `move_camera` / `set_camera_orientation`).
2. **LaTeX Control-Character Gate:** Scans `MathTex(...)` and `Tex(...)` string constants for ASCII control bytes (`\x07` BEL from `\approx`, `\x08` BS from `\beta`/`\binom`, `\x0c` FF from `\frac`, `\t` TAB from `\theta`/`\text`) caused by forgetting Python raw strings `r"..."` or JSON double-escaping.
3. **Anti-Comment-Hacking Content Gate:**
   - *In OpenEnv:* `_extract_rendered_text_calls(code)` walks the Python AST and extracts string literals **strictly inside `Text`, `Tex`, `MathTex`, and `Title` calls**. Python `# comments` and unused docstrings are completely ignored. At least 2 rendered text calls must exist and match required contract tokens.
   - *In Prime `verifiers` (`m2m2_visual_improvement`):* `check_content_preservation` inspects **actual Tesseract OCR bounding boxes** on rendered PNG frames (`coverage >= 0.20` of expected contract tokens and `>= 2` distinct visible tokens). Invisible off-screen mobjects or zero-opacity text get `0.0`.
4. **Object ID Integrity Gate:** Candidate `SceneSpec` cannot delete baseline object IDs (`title`, `formula`, `focus_target`) to artificially lower overlap penalties.

### Stage 2: Relative Improvement Mapping (`0.5` Neutral Baseline)
Every raw visual quality metric $m \in [0, 1]$ is measured on **both** the candidate ($c$) and the degraded baseline ($b$), then mapped to a **relative improvement score**:

$$s_{\text{rel}}(c, b) = \operatorname{clamp}_{[0, 1]}\!\bigl(0.5 + 0.5\,(c - b)\bigr)$$

- If $c = b$ (no improvement): $s_{\text{rel}} = 0.50$.
- If $c = 1.0$ and $b = 0.0$ (maximum possible fix): $s_{\text{rel}} = 1.00$.
- If $c < b$ (visual regression): $s_{\text{rel}} < 0.50$.

### Stage 3: The Four Ranked Components & Composite Formula
Both silos combine the four relative components using the **exact same top-level weights**:

$$R = 0.25\,s_{\text{framing}} + 0.25\,s_{\text{legibility}} + 0.20\,s_{\text{focus}} + 0.30\,s_{\text{preference}}$$

| Weight | Component | OpenEnv Programmatic Measurement (`hf_manim_openenv`) | Prime Render + OCR Measurement (`m2m2_visual_improvement`) |
| :---: | :--- | :--- | :--- |
| **25%** | **Framing** | Penalizes $|x| > 5.8$ (`-0.35`), $|y| > 3.4$ (`-0.35`), title-formula vertical gap $< 0.8$ (`-0.30`), and simultaneous decoys $> 8$. | $1 - 0.45\,\text{clipping\_ratio} - 0.35\,\text{overlap\_ratio} - 0.20\,\text{density\_ratio}$ from rendered frame bounding boxes. |
| **25%** | **Legibility** | Penalizes `font_size < 22` (`-0.35`), `formula.scale < 0.55` (`-0.30`), and missing `clear_title_before_formula` / `FadeOut(title)` (`-0.25`). | $(0.35\,\text{OCR\_conf} + 0.35\,\text{frac}_{h \ge 14\text{px}} + 0.20\,\text{persistence} + 0.10(1-\text{overlap})) \times \text{diversity} \times \text{preservation}$. *(Blocks 1-frame flash & 1-giant-word exploits!)* |
| **20%** | **Camera Focus** | Checks `zoom_scale` in `[0.55, 0.99)` and Euclidean distance from `(center_x, center_y)` to `focus_target` (`<= 1.2`). | $0.45\,\text{focal\_dist} + 0.35\,\text{occupancy}_{[2\%, 45\%]} + 0.20(1-\text{clipped})$ across narrative beats. |
| **30%** | **Preference** | Mean of $(s_{\text{framing}} + s_{\text{legibility}} + s_{\text{focus}}) / 3$. | **Order-swapped blinded `(A,B)` & `(B,A)` comparison** at `T=0`. Consistent `("win","win") = 1.0`, `("tie","tie") = 0.5`, `("loss","loss") = 0.0`. Any order disagreement (`("win","loss")`) is neutralized to `0.5`! |

### Decoding `qwen_live_rollouts_summary.json`: Why `0.9513` vs. `0.6799`?
If you inspect `docs/showcase/yamabe-exotic-four-sphere/qwen_live_rollouts_summary.json`, you will see that on Turn 2, `Qwen/Qwen4-35B-A3B` achieves:
- **`openenv_reward = 0.9513`** (`framing = 0.975`, `legibility = 0.950`, `focus = 0.925`, `preference = 0.950`)
- **`prime_manim_ocr_eval.reward = 0.6799`** (`judge_verdicts = ["win", "win"]`, `judge_order_consistent = true`, `framing_relative = 0.5026`, `legibility_relative = 0.6143`, `focus_relative = 0.5031`)

**Why is `0.6799` a strong decisive win even though it looks numerically lower than `0.9513`?**
1. In the **OpenEnv geometry rubric**, the degraded Yamabe baseline severely violated coordinate thresholds ($b \approx 0.05\text{–}0.10$), while the repaired spec hit $c \approx 1.0$, so $0.5 + 0.5(1.0 - 0.05) \approx 0.975$.
2. In **rendered pixel/OCR space**, even a crowded baseline still renders most white pixels inside the $1280 \times 720$ canvas ($b_{\text{framing}} = 0.8948$, $b_{\text{legibility}} = 0.6768$). Improving candidate framing to $0.9000$ and OCR legibility to $0.88+$ yields relative deltas $s_{\text{framing}} = 0.5026$, $s_{\text{legibility}} = 0.6143$, $s_{\text{focus}} = 0.5031$.
3. Plugging those into the composite formula with a consistent **`("win", "win")` (`1.0`)** pairwise judgment:
   $$R = 0.25(0.5026) + 0.25(0.6143) + 0.20(0.5031) + 0.30(1.0000) = 0.1257 + 0.1536 + 0.1006 + 0.3000 = \mathbf{0.6799}$$
   Compare that against Turn 2 partial `code_only` (`["tie", "tie"]` $= 0.50$): $R = \mathbf{0.5204}$, and Turn 1 exploit (`["loss", "loss"]`): $R = \mathbf{0.0000}$. Any `manim_ocr_reward > 0.65` reflects an **order-consistent pairwise win backed by positive OCR legibility gains**.

---

## Module 5: Trace Atlas — Where Every Trace Lives & Schema Reference

Math-To-Manim stores traces in **three synchronized layers** (all scrubbed of secrets via `_SECRET_RE` in `HFTraceSink` before disk write or cloud upload):

### 1. Hugging Face Hub Datasets (Canonical Typed Parquet + Streaming Viewer)
- **Rollout Traces Dataset:** `https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces`
  - `data/traces.parquet` (referenced by `configs:` in `README.md` for zero-`CastError` streaming in `datasets.load_dataset("HarleyCooper/math-to-manim-rl-traces", split="train", streaming=True)`).
  - `traces.jsonl` (root mirror of the uniform `m2m2.hf_rl_trace.v2` rows).
  - `runs/<run_id>/traces.jsonl` (per-job raw trajectories uploaded automatically by `HFTraceSink.push_to_hub()` and `experiments/hf_rl/trainer.py` during HF Jobs runs).
- **144-Task Benchmark Dataset:** `https://huggingface.co/datasets/HarleyCooper/math-to-manim-neon-rl`
  - `data/train.parquet` (`96` rows), `data/validation.parquet` (`24` rows), `data/test.parquet` (`24` rows), plus `tasks.jsonl` for standalone trainer download.
- **Live OpenEnv Space:** `https://huggingface.co/spaces/HarleyCooper/math-to-manim-openenv`

### 2. Local Repository Showcase & Scripts (`HarleyCoops/Math-To-Manim`)
- `docs/showcase/yamabe-exotic-four-sphere/unified_hf_traces.jsonl`: All `11` canonical `m2m2.hf_rl_trace.v2` rows (`3` reference benchmark turns + `4` live Yamabe Qwen turns + `4` live held-out `scene_16_epsilon_limit` Qwen turns).
- `docs/showcase/yamabe-exotic-four-sphere/qwen_live_rollouts_summary.json`: Structured model comparison (`Qwen/Qwen3-Coder-Next` vs. `Qwen/Qwen4-35B-A3B`) pairing OpenEnv turn trajectories with real Manim + Tesseract OCR verdicts, plus held-out `scene_16_epsilon_limit` rollout scores (`0.5613`).
- `docs/showcase/yamabe-exotic-four-sphere/prime_reward_ledger.json`: Deep pixel/OCR telemetry ledger showing exact `readable_fraction` (`0.25` baseline $\to$ `0.846` repaired), `clipping_ratio` (`0.0116` $\to$ `0.0`), and token preservation counts.
- `docs/showcase/yamabe-exotic-four-sphere/hf_openenv_trajectory.jsonl` & `qwen_live_traces.jsonl`: Raw `m2m2.hf_rl_trace.v1` episode logs.
- Generators & Publishers: `scripts/generate_live_qwen_traces.py`, `scripts/publish_hf_dataset_cards.py`, `environments/hf_manim_openenv/hf_manim_openenv/tracing.py`.

### 3. Prime Intellect Cloud (`harleycooper`)
- **Environments Hub:**
  - `https://app.primeintellect.ai/dashboard/environments/harleycooper/m2m2-visual-improvement` (`v0.1.1`, `verifiers` v1 RL environment)
  - `https://app.primeintellect.ai/dashboard/environments/harleycooper/math-to-manim` (`v0.2.0`)
- **Committed `verifiers.v1.Trace` Trajectory Viewer:**
  - `https://app.primeintellect.ai/dashboard/training/viewer/20261206-194528-yamabe-prime-live/traces` (live `deepseek/deepseek-v4-pro` 7-tool-call Yamabe run scored `0.681` by `typesafe-ai/jev`)
- **Hosted Cloud Evaluation:**
  - `https://app.primeintellect.ai/dashboard/evaluations/gm5suibb1y5odf90jevowx5b`

### Uniform `m2m2.hf_rl_trace.v2` Column Dictionary (`19` Columns)
- **Identity & Provenance:** `schema_version`, `timestamp_utc`, `run_id`, `episode_id`, `task_id`, `split` (`train`/`validation`/`test`), `turn` (`int64`), `scope` (`no_change`/`code_only`/`spec_and_code`), `model_id`.
- **Gate Status:** `eligible` (`bool`), `ineligible_reason` (`string`, empty when eligible).
- **Dual-Silo Rewards:** `openenv_reward` (`float64`), `manim_ocr_reward` (`float64`, `-1.0` if pixel render was skipped for speed), `manim_ocr_verdicts` (JSON string, e.g. `'["win", "win"]'`).
- **Component Diagnostics:** `framing_score`, `legibility_score`, `focus_score`, `visual_preference_score`, plus `metadata_json` (`string`, avoiding PyArrow empty-struct `CastError`s).

---

## Module 6: Six Ways Traces Power Future Training & Better Harnesses

Traces are **not** passive leaderboard receipts—they are the primary training fuel for closing the self-improving RL loop:

### 1. Harness & Verifier Hardening (Catching Reward Hacking & False Positives)
**Real Case Study from This Repo:** During our first live rollout on `yamabe_exotic_invariant.compound_crowding`, `Qwen/Qwen3-Coder-Next` emitted `'Y(X) = -8\sqrt{2}\,\pi \approx -35.54'` inside `MathTex(...)` *without* a raw string `r'...'`.
- Python silently converted `\a` in `\approx` into ASCII BEL (`\x07`).
- `ast.parse` succeeded, giving a false-positive `openenv_reward = 0.9513` while real Manim + LaTeX crashed (`manim_ocr_reward = 0.0000`).
- **Closing the loop:** Querying traces where `openenv_reward > 0.8` AND `manim_ocr_reward == 0.0` immediately exposed the bug. Adding the control-character gate to `hf_manim_openenv/scoring.py` turned Turn 1 into a clean diagnostic (`Reward=0.000: unescaped control character in MathTex/Tex string...`), enabling **both `Qwen/Qwen3-Coder-Next` (`0.6784`) and `Qwen/Qwen4-35B-A3B` (`0.6799`) to self-repair on Turn 2!**

### 2. Rejection-Sampled Supervised Fine-Tuning (RFT / SFT Warm-Start)
Small vision/coder models (`Qwen3.5-4B`, `Qwen3-VL-4B-Instruct`) often waste early GRPO steps emitting malformed `<visual_revision>` JSON or `code_only` edits. By filtering traces for double-verified winners:
```python
gold_sft = [
    row for row in ds
    if row["eligible"]
    and row["openenv_reward"] >= 0.85
    and row["manim_ocr_verdicts"] == '["win", "win"]'
]
```
we distill frontier/MoE repairs (`Qwen4-35B-A3B`, `Qwen3-Coder-Next`, `deepseek-v4-pro`) into a clean SFT warm-start checkpoint before launching RL.

### 3. On-Policy Preference Pairs (DPO / KTO / ORPO) Without Human Labelers
Every multi-turn episode where Turn 1 fails or underperforms (`0.0000` or `0.5437`) and Turn 2/3 succeeds (`0.9513` / `0.6799`) on the **exact same `task_id`** yields a natural `(prompt, y_rejected, y_chosen)` preference tuple grounded in real compiler + OCR execution rather than subjective LLM opinions.

### 4. Multi-Turn Reflexion & Diagnostic Recovery Training
Instead of discarding failed Turn-1 rollouts, concatenating `(Task Prompt -> Turn 1 Attempt -> Environment Error Feedback -> Turn 2 Verified Fix)` trains the policy to **read compiler, AST, and layout feedback** and repair defects in a single reflection step at inference time.

### 5. Fast-to-Slow Verifier Distillation (Calibrating OpenEnv Against Pixel/OCR Ground Truth)
Running Manim + FFmpeg + Tesseract OCR takes seconds per rollout; OpenEnv takes `< 1 ms`. By periodically rendering a 10% slice of OpenEnv traces in Prime Sandboxes and logging both `openenv_reward` and `manim_ocr_reward` in `data/traces.parquet`, we continuously measure rank correlation (Spearman $\rho$) and tighten OpenEnv's geometric thresholds whenever a new divergence appears.

### 6. Curriculum Mining & Hard-Negative Task Synthesis
Inspecting `heldout_rollouts` in `qwen_live_rollouts_summary.json` shows `scene_16_epsilon_limit.off_frame_right` and `off_frame_top` plateauing at **`0.5613`** across Turns 1 and 2 (a modest gain over `0.5000`, indicating partial adjustment rather than full `SceneSpec` recentering). Grouping trace rewards by `defect_family` tells the next GRPO training stage exactly which defect families (`off_frame_placement` vs. `compound_crowding`) to oversample!

---

## Appendix A: Ready-to-Use Google NotebookLM Setup & Studio Prompts

### Recommended Sources to Add to Your NotebookLM Notebook
1. **This Lesson File:** `docs/lessons/notebooklm-visual-rl-lesson.md` (upload directly or paste its GitHub URL)
2. **Live Rollout Summary JSON:** `https://github.com/HarleyCoops/Math-To-Manim/blob/main/docs/showcase/yamabe-exotic-four-sphere/qwen_live_rollouts_summary.json`
3. **HF Traces Dataset Card:** `https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces`
4. **HF Benchmark Tasks Card:** `https://huggingface.co/datasets/HarleyCooper/math-to-manim-neon-rl`
5. **Yamabe Showcase Writeup:** `docs/showcase/yamabe-exotic-four-sphere/README.md`

### Custom Prompt 1 — NotebookLM Audio Overview ("Engineering Deep Dive")
> *Paste into NotebookLM Studio -> Audio Overview -> Customize:*
> "Focus on how Math-To-Manim closes the Reinforcement Learning loop for mathematical animations. Walk listeners through: (1) why syntax-valid Manim code still fails visually, (2) the difference between the fast sub-millisecond Hugging Face OpenEnv geometry scorer and the Prime Intellect real Manim + FFmpeg + Tesseract OCR evaluator (be accurate that `typesafe-ai/jev` receives structured text telemetry only, never images), (3) how GRPO ranks 4 sibling rollouts around the `0.50` `no_change` baseline without a value network, (4) the real story of how `Qwen3-Coder-Next`'s unescaped `\approx` ASCII BEL bug was caught via traces and turned into Turn-2 self-repair (`0.6784` and `0.6799` wins), and (5) how those traces become SFT, DPO, and curriculum data for future training."

### Custom Prompt 2 — NotebookLM Interactive Study / Socratic Tutor
> *Paste into NotebookLM Chat:*
> "Quiz me one scenario at a time as an RL engineer working on Math-To-Manim. Give me a candidate rollout trace (with `scope`, `eligible`, `openenv_reward`, `manim_ocr_reward`, and `manim_ocr_verdicts`), ask me to diagnose what happened and how GRPO will weight its advantage, and wait for my answer before explaining."

---

## Appendix B: Self-Test Questions & Ground-Truth Answer Key

1. **Q: Why does `no_change` receive a reward of `0.5000` instead of `0.0000`?**
   - **A:** Because relative scoring uses $s_{\text{rel}}(c,b) = \operatorname{clamp}_{[0,1]}(0.5 + 0.5(c-b))$. Setting `no_change` to `0.5000` ensures that destructive edits, syntax errors, and comment-stuffing exploits (`0.0000`) receive **strongly negative GRPO advantages** relative to leaving the scene intact, while only net visual improvements score `> 0.5000`.
2. **Q: Can a model cheat the reward function by deleting the crowded `MathTex` formula and putting `# Y(X) = -8\sqrt{2}\pi` in a Python comment?**
   - **A:** No. OpenEnv's `_extract_rendered_text_calls` inspects only AST string constants inside `Text`/`Tex`/`MathTex`/`Title` mobject calls (ignoring comments) and checks object ID preservation, while Prime's `check_content_preservation` requires Tesseract OCR to read the expected tokens directly off rendered video frames (`reward = 0.0` otherwise).
3. **Q: Does `typesafe-ai/jev` inspect PNG contact sheets directly?**
   - **A:** Never. Both in advisory pipeline reviews (`jev-1.13.0`) and in `PrimeEvaluationJudgeClient` (`/v1/evaluations`), Jev receives **structured text observations / telemetry only**—never raw images. Visual pixel inspection is performed by Tesseract OCR, bounding-box analyzers, or multimodal `gemini-decision-1`.
4. **Q: What happens during pairwise evaluation if the judge picks Candidate when shown `(Candidate, Baseline)` (`A`), and also picks `A` (`Baseline`) when the order is swapped to `(Baseline, Candidate)`?**
   - **A:** That indicates position bias (`verdicts = ("win", "loss")`, `order_consistent = False`). `evaluate_pairwise` neutralizes inconsistent votes to `0.5` (`tie`), preventing position-biased judges from injecting noisy `1.0` rewards into GRPO.
5. **Q: Why did `scene_16_epsilon_limit.off_frame_right` score `0.5613` in `qwen_live_rollouts_summary.json`, and what does that tell us for future training?**
   - **A:** `0.5613` is above the `0.5000` `no_change` baseline (so the rollout passed all gates and improved one component slightly) but well below `0.9513`, showing the zero-shot policy did not fully recenter off-frame coordinates in `SceneSpec`. In future GRPO runs, traces with rewards stuck in `[0.50, 0.60]` identify high-leverage curriculum tasks to upsample.
