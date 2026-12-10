# One Voice on the Cube

A 3D Manim film about the symmetric q-stability conjecture on [1/2, 9]: on the discrete cube,
the balanced function that keeps the most of itself under noise is a dictator, $f = \pm x_i$.

> For every $n$, every balanced $f : \{-1,1\}^n \to [-1, 1]$ and every $\rho \in [-1, 1]$:
> $\mathbb{E}[S_q(T_\rho f)] \ge S_q(|\rho|)$ for $q \in [\frac{1}{2}, 1]$ and
> $\mathbb{E}[S_q(T_\rho f)] \le S_q(|\rho|)$ for $q \in [1, 9]$, where
> $S_q(t) = \left(\frac{1+t}{2}\right)^q + \left(\frac{1-t}{2}\right)^q$.
> For $0 < |\rho| < 1$ and $q \ne 1$, equality holds only for a dictator.

- **Film:** [720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/one-voice-on-the-cube-film-2026-12-09/one-voice-on-the-cube-720p.mp4) ·
  [1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/one-voice-on-the-cube-film-2026-12-09/one-voice-on-the-cube-1080p30.mp4)
  (3 min 54 s, 7 acts, no sound)
- **Source of the mathematics:** A. Javanmard, V. Mirrokni and D. P. Woodruff, *A Proof of the Symmetric
  q-Stability Conjecture for Boolean Functions on [1/2, 9]*, [arXiv:2612.11578](https://arxiv.org/abs/2612.11578),
  and the Lean 4 repository [google-research/symmetric-q-stability-lean](https://github.com/google-research/symmetric-q-stability-lean)
  (v1.0.0, 9 December 2026, Apache-2.0, Copyright 2026 Google LLC).
- **Status:** machine-checked in Lean 4, as the authors report. We did not rebuild the proof. The film proves
  nothing.

![Contact sheet](../assets/one-voice-on-the-cube-contact-sheet.jpg)

## What is in this folder

| file | what |
|---|---|
| `prompt.txt` | the one prompt of the run: the request, the facts about the source, and text copied from the repository (`README.md`, `REVIEW_GUIDE.md` section 3, `YuQ9/Spec.lean`). The copied text is under the Apache License 2.0, Copyright 2026 Google LLC. |
| `01_intent.json` … `06_scene_spec.json` | the six planning stages: intent, knowledge map, curriculum, math dossier, shot list, scene spec |
| `mythos_scene.py` | the film: the kit and the seven acts in one file, as the harness assembled it. Scene class `OneVoiceOnTheCubeJourney`. |
| `manifest.json` | the run record: stages with their seconds, acts with attempts and hashes, the static check, the film. Local paths are replaced by `.`. |

## The run

- Pipeline: the Mythos chain, act by act, on Claude Fable 5.2 (`math-to-manim-mythos`, see
  [docs/MYTHOS_PIPELINE.md](../../MYTHOS_PIPELINE.md)), from the branch of pull request #121.
- Run id `20261209-224905-use-the-fable-pipeline-we-are-going-to-try-a-new`, started 22:49 UTC on
  9 December 2026, complete at 00:07 UTC: 78 minutes.
- Command: `math-to-manim-mythos run --brief-file papers/symmetric-q-stability/prompt_mythos.txt --render -q h --fps 30`
- Budget: 240 s and 8 acts. The plan used 7 acts and 236 s. The film is 234.3 s, 1920×1080, 30 fps.
- Each act passed on the first attempt of its coder (an agent session on `claude-fable-5-2` with the tools
  Read, Write, Edit, `render_draft` and `extract_frames`). There is no fallback act.

| stage | seconds |
|---|---|
| intent | 146 |
| cartographer | 145 |
| curriculum | 116 |
| math director | 400 |
| cinematographer | 398 |
| scene composer | 446 |
| act coders (7 acts, 3 at a time) | 2344 |

| act | title | film seconds | coder seconds |
|---|---|---|---|
| 1 | Which function survives noise best? | 34 | 706 |
| 2 | One function listens to a single coordinate. | 28 | 469 |
| 3 | A score for what survives, with a dial called q. | 28 | 269 |
| 4 | One family of tests. The inequality flips in the middle. | 24 | 300 |
| 5 | Inside one small letter there is a landscape. | 45 | 1762 |
| 6 | The last endpoint is cut into 37 slabs. | 40 | 773 |
| 7 | What you must trust is one short page. | 37 | 650 |

## What a person checked after the run

- Frames of each act in the final film (six for each act).
- The majority example by hand: for majority on 3 bits and $\rho = \frac{3}{5}$, the values after the noise are
  $\frac{3\rho - \rho^3}{2} = 0.792$ at the 2 corners with equal coordinates and
  $\frac{\rho + \rho^3}{2} = 0.408$ at the other 6 corners.
- The numbers of the proof against `README.md` and `REVIEW_GUIDE.md`: 656,221 files, 1,781,952,636 lines,
  169.7 GiB, 235,382,276 kernel constants, 30 gate runs, 37 slabs, and
  276,778 leaves = 230,443 standard + 25,717 low-β + 20,618 excluded.
- No art review and no referee ran in the pipeline for this film.

## Known defects

- When a caption changes, the old and the new caption are on top of each other for about half a second
  (for example at 0:56, 1:40 and 2:57).
- 3:29: the caption is on top of the list of Lean statements.
- 2:57: two formula cards are on top of each other during a change.
- 1:49: the formula with ≤ is almost dark while the caption speaks about it.
- 0:27: the cube is empty when ρ is near 0.
- 2:14: the caption is on top of the bright surface.

## Render it again

```bash
manim -qh --fps 30 docs/showcase/one-voice-on-the-cube/mythos_scene.py OneVoiceOnTheCubeJourney
```
