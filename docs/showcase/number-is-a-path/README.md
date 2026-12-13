# The Number Is a Path

A 3D Manim film about the transcendence update in the OpenAI math repository: family 382,
*Arithmetic tensor geometry, periods and transcendence*, added on 12 December 2026.

> **Schanuel's conjecture, as the preprint states it.** For any $z = (z_1, \dots, z_m) \in \mathbb{C}^m$,
> $$\operatorname{td}_{\mathbb{Q}}\, \mathbb{Q}(z_1, \dots, z_m, e^{z_1}, \dots, e^{z_m}) \;\ge\; \operatorname{rk}_{\mathbb{Q}} z .$$
> If $m$ complex numbers are linearly independent over the rationals, then at least $m$ of these numbers and their
> exponentials are algebraically independent over $\mathbb{Q}$. In particular, $e, \pi, \log\pi, e^\pi, \pi^e$ are
> jointly algebraically independent.

- **Film:** [720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/number-is-a-path-film-2026-12-13/number-is-a-path-720p.mp4)
  (3 min 49 s, 7 acts, no sound)
- **Source of the mathematics:** OpenAI, *Schanuel's conjecture* and *Arithmetic tensor geometry*, preprints dated
  11 December 2026, family 382 of [openai/math](https://github.com/openai/math) (Apache-2.0), read at commit `0a7d702`.
- **Status:** these are preprints produced by an unnamed internal OpenAI model. The repository calls its manuscripts raw
  research data, not polished academic papers. We know of no peer review of them. The repository's Lean scope note says that Lean proves the complex and $p$-adic Schanuel statements, the
  independence of $e$ and $\pi$, and the other results listed there. It also says that the Lean statements do not cover the
  general tensor bounds, the adelic comparison, the monodromy theorem or Mumford–Tate. We did not build or check any of the Lean
  code. The Comparator file the film shows, `Schanuel.lean`, is a statement file that ends in `sorry`. The film proves nothing.

![Contact sheet](../assets/number-is-a-path-contact-sheet.jpg)

## What the film shows

1. **The Exponential Cheats.** $e^{i\pi} = -1$: a transcendental input can give a rational output, so the exponentials
   alone cannot be counted.
2. **Count the Inputs Too.** Schanuel's idea: count the $m$ arguments and their $m$ exponentials together. What
   "algebraically independent" means.
3. **The Law, Exactly.** The inequality as Theorem 1 of the preprint states it, and the first consequence: the
   arguments $1$ and $i\pi$ give $e$ and $-1$, so $e$ and $\pi$ are algebraically independent.
4. **A Number Is a Journey.** The opening move of the proof: $z_j = \int_1^{e^{z_j}} du/u$ along $u = \exp(s z_j)$,
   $0 \le s \le 1$, drawn on the spiral surface of the logarithm. One loop around zero adds $2\pi i$.
5. **Five Constants, One Ledger.** The arguments $1, i\pi, \pi, \log\pi, e\log\pi$ and their exponentials
   $e, -1, e^\pi, \pi, \pi^e$: at least five are free.
6. **The Price of Sharing a Bit.** The seed of arithmetic tensor geometry, labelled as a schematic of the cost function and not
   of the proof. One shared bit costs 1 between two points a unit apart and $3/2$ at the corners of the unit equilateral triangle.
   Sharing $n$ bits needs at least $3n/2 - o(n)$ bits of wire capacity in some summand.
7. **What the Repository States.** The Lean statement file, what the scope note says, and what this film does not show.

## What is in this folder

| file | what |
|---|---|
| `prompt.txt` | the one prompt of the run: the request word for word, then text copied from openai/math (the history and catalogue entries for family 382, the abstract and introduction of *Schanuel's conjecture*, the abstract and first section of *Arithmetic tensor geometry*, `lean/docs/382.md` and `lean/ComparatorChallenges/Schanuel.lean`). The copied text is under the Apache License 2.0. |
| `01_intent.json` … `06_scene_spec.json` | the six planning stages: intent, knowledge map, curriculum, math dossier, shot list, scene spec |
| `mythos_scene.py` | the film: the kit and the seven acts in one file, as the harness assembled it. Scene class `NumberIsAPathSchanuelJourney`. |
| `manifest.json` | the run record: stages with their seconds, acts with attempts and hashes, the static check, the film. Local paths are replaced by `.`. |

## The run

- Pipeline: the Mythos chain, act by act, on Claude Fable 5.2 (`math-to-manim-mythos`, see
  [docs/MYTHOS_PIPELINE.md](../../MYTHOS_PIPELINE.md)).
- Run id `20261213-122218-can-you-research-the-openai-math-repo-for-the-ne`, started 12:22 UTC on 13 December 2026,
  complete at 13:33 UTC: 71 minutes.
- Command: `math-to-manim-mythos run --brief-file papers/transcendence-382/prompt_mythos.txt --render -q m`
- Budget: 240 s and 8 acts. The plan used 7 acts and 231 s. The film is 229.3 s, 1280×720, 30 fps.
- No person wrote or changed scene code.

| stage | seconds |
|---|---|
| intent | 71 |
| cartographer | 135 |
| curriculum | 104 |
| math director | 332 |
| cinematographer | 263 |
| scene composer | 342 |
| act coders (7 acts, 3 at a time) | 2757 |

| act | title | film seconds | coder | coder seconds |
|---|---|---|---|---|
| 1 | The Exponential Cheats | 24 | agent, 1 attempt | 138 |
| 2 | Count the Inputs Too | 36 | agent, 1 attempt | 275 |
| 3 | The Law, Exactly | 41 | agent, 1 attempt | 265 |
| 4 | A Number Is a Journey | 45 | text coder | 2579 |
| 5 | Five Constants, One Ledger | 28 | agent, 1 attempt | 1786 |
| 6 | The Price of Sharing a Bit | 33 | agent, 1 attempt | 2004 |
| 7 | What the Repository States | 24 | agent, 1 attempt | 212 |

## Known defects

- There are long dark gaps between scenes. `ffmpeg blackdetect` (threshold 0.06, at least 0.4 s) finds 18 near-black
  stretches, about 50 s in total, mostly at act changes and fades. Some, for example at 0:22 and 1:40, show an empty frame
  for 2 to 5 s.
- At 1:20 the camera zoom cuts off the left side of the inequality, and a stray glyph shows at the top edge.
- At 1:50 the title "A number is a journey." sits on top of the fading inequality.
- At 2:58 the label "Schematic of the cost function" is clipped at the top edge.
- Act 4 was written by the text coder, not by an agent session. The manifest records no attempt count for it.

## Credit

- **The mathematics, the preprints and the Lean files** are by OpenAI, published in
  [openai/math](https://github.com/openai/math), family 382, under the Apache License 2.0. The repository's README says
  that its manuscripts were produced by an unnamed internal OpenAI model and are best understood as raw research data.
- **The conjecture** is by Stephen Schanuel, as the preprint records (Lang, Waldschmidt).
- This film is not made or approved by OpenAI. If the preprints or the repository say something different from what is
  written here, they are correct and this page is wrong.
