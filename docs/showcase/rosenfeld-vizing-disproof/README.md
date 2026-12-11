# Uncolorable by Counting: Disproving Rosenfeld's Vizing Conjecture

*How a 2^192 Grid, Two-Stage Container Pruning, and 689 Lines of Lean 4 Refute Hypergraph Edge-Coloring*

- **Model:** `gemini-4-neon` (`operator` backend)
- **Run ID:** `20261211-225532-rosenfeld-vizing-disproof`
- **Duration:** `68.87s` (1280x720)
- **MP4:** [`docs/assets/rosenfeld-vizing-disproof/rosenfeld-vizing-disproof.mp4`](../../assets/rosenfeld-vizing-disproof/rosenfeld-vizing-disproof.mp4)
- **Scene source:** [`docs/assets/rosenfeld-vizing-disproof/src/rosenfeld_vizing_disproof.py`](../../assets/rosenfeld-vizing-disproof/src/rosenfeld_vizing_disproof.py)

## Core Thesis

Moshe Rosenfeld's hypergraph generalization of Vizing's theorem is false: on a 2^128-dimensional grid of side n = 2^192, two-stage container pruning and exponential-tilting counting guarantee a half-grid A (|A| >= 512nw) with every axis-aligned line capped at r = 6v = (3/4)n and every independent set capped at m = 608w, forcing (r + d - 1)*m < 457nw < 512nw <= |A| so over 10.9% of A cannot be colored.

## Verification Status

Machine-checked by the Lean 4 kernel on Dec 11, 2026 (689 lines, OMA.disproof, @bufoproover PR #198341 / @deetilya PR #252142 on Left to Solve); human review of formal-statement fidelity to the original Open Problem Garden problem is currently pending.

## Acts

1. **Vizing's Promise vs Rosenfeld's Conjecture** (~15s) — Vizing (1964) gives Delta+1 colors for graphs; Rosenfeld's r+d-1 hypergraph generalization was disproved in Lean 4 on Dec 11, 2026.
2. **The Grid-to-Hypergraph Dictionary** (~16s) — Grid points encode d-edges; shared (d-1)-facets are axis-aligned grid lines, so color classes are independent sets.
3. **The Big Zoom: Two-Stage Container Pruning** (~18s) — Two greedy pruning phases cage every independent set inside at most 4^w small containers of size <= 1056w.
4. **Counting Beats Construction** (~16s) — Since 1/8 + 1/4 = 3/8 < 1/2, complement pairing (E vs U\E) guarantees a clean half-grid A with |A| >= 512nw.
5. **The Pigeonhole Kill Shot & Lean 4 Verdict** (~16s) — Over 10.9% of A is uncolorable—verified in 689 lines of Lean 4 (OMA.disproof, Dec 11, 2026; statement review open).
