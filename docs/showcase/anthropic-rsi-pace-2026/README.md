# Recursive Self-Improvement and the Pace of AI Progress

*An Economic Model of AI R&D Feedback, Weak Links, and Pacing the Frontier*

- **Model:** `gemini-4-neon` (`operator` backend)
- **Run ID:** `20261211-003305-anthropic-rsi-pace-2026`
- **Duration:** `68.2s` (1280x720)
- **MP4:** [`docs/assets/anthropic-rsi-pace-2026/anthropic-rsi-pace-2026.mp4`](../../assets/anthropic-rsi-pace-2026/anthropic-rsi-pace-2026.mp4)
- **Scene source:** [`docs/assets/anthropic-rsi-pace-2026/src/anthropic_rsi_pace_2026.py`](../../assets/anthropic-rsi-pace-2026/src/anthropic_rsi_pace_2026.py)

## Core Thesis

Anthropic Institute Working Paper 2026-04 (Jones, Hermle, Jones, Korinek, Tonetti & McCrory, Dec 10, 2026) models the 2.1x acceleration in Anthropic's Epoch Capabilities Index (AECI: 15.3 to 32.3 points/yr after Oct 2025, reaching 186 today) via the master acceleration equation d(ln g_Q)/dt = lambda*g_kappa + (lambda*s_K*theta_bar - beta)*g_Q. Progress explodes in finite time when net feedback Phi = lambda*s_K*theta_min / beta > 1, or transitions to semi-endogenous growth when Phi < 1. Across 216 constant- and rising-compute-elasticity scenarios with no pacing, 69% exceed AECI 300 (114 points above today, >100,000-year task horizon) by end of 2028 (44% constant s_K; 94% rising s_K). Uneven task progress bottlenecks the long run at the weakest link theta_min via Baumol reallocation, yet still allows dramatic near-term surges. Finally, while freezing inputs delays explosive cases by only 3.4 months, imposing a waiting period tau on using new models for AI R&D eliminates the finite-time singularity for any tau > 0, and combining an input freeze with a 3-month wait cuts 2028-300 cases from 69% to 20%.

## Verification Status

Published as The Anthropic Institute Working Paper 2026-04 on December 10, 2026, calibrated to AECI frontier scores as of December 4, 2026. The authors explicitly emphasize that scenario bands and percentages (e.g. 69% reaching AECI 300 by end-2028; 95% measurement CI 39%-96%) reflect parametric grids rather than formal probabilities, depend on AECI benchmark scaling and idea-production stability, and assume no deliberate pacing interventions.

## Acts

1. **The October 2025 Kink & The Cliff to 300** (~12s) — After Oct 2025, Anthropic's AECI slope doubled to 32.3 pts/yr; AECI 300 lies 114 points above today.
2. **The Feedback Engine & Bifurcation Surface** (~13s) — When automation feedback lambda*s_K beats harder ideas beta, growth explodes in finite time.
3. **Constant vs. Rising Elasticity: 69% to 300** (~13s) — Across 216 unpaced scenarios, 69% pass AECI 300 by end-2028 (44% constant s_K, 94% rising s_K).
4. **Weak Links & Baumol's Bottleneck** (~13s) — Compute shifts to the slowest research tasks, creating a near-term surge (AECI 335) before moderating.
5. **Pacing the Frontier: Freezes vs. Waiting Periods** (~14s) — Any waiting period tau > 0 removes the singularity; freeze + 3-mo wait cuts 2028-300 cases from 69% to 20%.
6. **The Four-Parameter Compass** (~10s) — Acceleration is a choice, not a law of nature: policy and bottlenecks jointly shape the frontier.
