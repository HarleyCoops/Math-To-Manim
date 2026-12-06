# The Exact Yamabe Invariant of an Exotic Four-Sphere

*How $Y(X) = -8\sqrt{2}\,\pi$ Separates an Exotic 4-Sphere from Round $S^4$ in Lean 4*

[![Highlights from YamabeExoticSphereJourney](../../assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.gif)](../../assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.mp4)

- **Model & Pipeline:** `gemini-4-neon` (`math-to-manim-neon`, `operator` session backend)
- **Run ID:** `20261206-182853-yamabe-exotic-four-sphere`
- **Duration & Resolution:** `65.6s` (`1280x720`, 30 fps, `0` repairs, `11` verified tool calls)
- **MP4:** [`docs/assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.mp4`](../../assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.mp4)
- **Contact Sheet:** [`docs/assets/yamabe-exotic-four-sphere/contact-sheet.png`](../../assets/yamabe-exotic-four-sphere/contact-sheet.png)
- **Manim `ThreeDScene` (622 lines):** [`docs/assets/yamabe-exotic-four-sphere/src/yamabe_exotic_four_sphere.py`](../../assets/yamabe-exotic-four-sphere/src/yamabe_exotic_four_sphere.py)
- **Stage & RL Artifacts:** [`01_neon_plan.json`](01_neon_plan.json) · [`06_scene_spec.json`](06_scene_spec.json) · [`rl_episode.json`](rl_episode.json) · [`prime_reward_ledger.json`](prime_reward_ledger.json) · [`hf_openenv_trajectory.jsonl`](hf_openenv_trajectory.jsonl) · [`validation.json`](validation.json) · [`tool_calls.jsonl`](tool_calls.jsonl) · [`manifest.json`](manifest.json)
- **Live Hugging Face Hub Artifacts:**
  - Traces Dataset: [`HarleyCooper/math-to-manim-rl-traces`](https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces)
  - Neon Episode Dataset: [`HarleyCooper/math-to-manim-neon-rl`](https://huggingface.co/datasets/HarleyCooper/math-to-manim-neon-rl)
  - Docker OpenEnv Space: [`HarleyCooper/math-to-manim-openenv`](https://huggingface.co/spaces/HarleyCooper/math-to-manim-openenv)

## Core Thesis

OpenAI's December 4–5, 2026 Family 381 preprint (*The exact Yamabe invariant of an exotic four-sphere*, `openai/math` commit `14ea6ca`) and accompanying Lean 4 modules (`OAI.Yamabe.ExoticSphere`, `OAI.Yamabe.CountTransfer.Calibration`, `OAI.Geometry.SmoothPoincare`) construct a closed smooth homotopy 4-sphere $X$ (homeomorphic to $S^4$ by Freedman) whose exact Yamabe invariant is

$$Y(X) = -8\sqrt{2}\,\pi \approx -35.54306, \qquad Y(X,[g]) < -8\sqrt{2}\,\pi \ \forall g,$$

strictly unattained by every smooth metric $g$ on $X$, whereas round $S^4$ has $Y(S^4) = +8\sqrt{6}\,\pi \approx +61.56239$. This simultaneously disproves the **4D Smooth Poincaré Conjecture** (`smooth_dimension_four_false`) and **Rosenberg's Conjecture** at $b_2(X) = 0$.

## Verification Status

Preprint and Lean 4 formalization released December 4–5, 2026 in [`openai/math`](https://github.com/openai/math) (Apache 2.0). The topological construction, Chern–Weil square-completion algebra, $SU(2)^4$ Schur/Hölder holonomy contradiction, and deduction of `smooth_dimension_four_false` are checked in Lean 4 from stated analytical axioms (such as Freedman's homeomorphism theorem and complete Kähler–Einstein existence); independent external peer review of the preprint and axiom boundary is ongoing.

## Six Acts

1. **Two Smooth Worlds on $S^4$** (~12s) — Homeomorphic to $S^4$, yet separated by a 97-unit gap in smooth Yamabe invariant ($+61.56$ vs $-35.54$).
2. **Kähler–Einstein Core and Four Torus Caps** (~12.5s) — Truncating 8 log-del-Pezzo ends ($(K_S+D)^2=4$, $R=-4$, $\mathrm{Vol}=8\pi^2$) and gluing 4 torus caps closes $X$ into a homotopy 4-sphere.
3. **Exhaustion from Below: Supremum Unattained** (~11.5s) — Shrinking cap errors push $Y(X, [g_j])$ arbitrarily close to $-8\sqrt{2}\,\pi$ from below.
4. **Degree-2 Monopole and the Six-Term Defect** (~12.5s) — Mod-3 calibrated degree $2 \not\equiv 0 \pmod 3$ forces a monopole on every metric $g$, locking in $\int_X (R_g^-)^2\,dV_g \ge 128\pi^2$.
5. **The $3 \le 2$ Holonomy Contradiction** (~11.5s) — Equality would force 3 parallel triplet sections where $SU(2)^4$ Schur/Hölder fourth moments allow at most $(2^4)^{1/4} = 2$.
6. **Lean 4 Verdict: Twin Conjectures Disproved** (~12s) — `OAI.Yamabe.ExoticSphere` derives `smooth_dimension_four_false` and refutes Rosenberg's Conjecture at $b_2 = 0$.

## Visual RL Evaluation & 3-Turn Trajectory

![Live Visual RL Trajectory](../../showcase/assets/yamabe-rl-trajectory.png)

Reproduce locally and sync to Hugging Face Hub:

```bash
python scripts/run_yamabe_rl_trajectory.py --push-hf
```
