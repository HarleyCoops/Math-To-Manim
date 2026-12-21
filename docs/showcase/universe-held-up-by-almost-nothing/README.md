# A Universe Held Up by Almost Nothing

A 3D Manim film about [*A Frontier de Sitter model in M theory*](https://arxiv.org/abs/2612.30255) by G. Bruno De Luca,
Eva Silverstein and Gonzalo Torroba (arXiv:2612.30255, 18 December 2026), a model developed with an OpenAI model. The
authors' code is at [gbdl/ds-frontier](https://github.com/gbdl/ds-frontier).

> **What the paper finds.** Under its stated assumptions, a compactification of M theory on seven hidden dimensions with a
> metastable minimum of positive energy:
> ```math
> \Lambda/M_4^2 \simeq 7\times 10^{-35}, \qquad H_4/M_4 \simeq 5\times 10^{-18}.
> ```
> **The idea the film follows.** Two near-cancellations, each about a thousandfold. First a perfect square, then a
> $+,-,+$ balance in which the Casimir energy is the negative term:
> ```math
> \tfrac14 (a-\ell_B)^2, \qquad \frac{V}{M_4^2} = \frac{\mathcal A}{\rho^{18}} - \frac{\mathcal B}{\rho^{21}} + \frac{\mathcal C}{\rho^{24}}.
> ```

- **Film:** [720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/universe-held-up-by-almost-nothing-film-2026-12-21/universe-held-up-by-almost-nothing-720p.mp4)
  · [1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/universe-held-up-by-almost-nothing-film-2026-12-21/universe-held-up-by-almost-nothing-1080p30.mp4)
  (3 min 55 s, 8 acts, no sound)
- **Status:** an arXiv preprint. We know of no peer review. The result is conditional on the matching to the local OM5
  solutions, the response of the sources, and M-theory effective field theory power counting. In the paper's words, "The
  degree of control is numerical rather than parametric." The paper does not claim that this is our universe. De Sitter
  constructions in string theory remain debated.
- **What we did not check:** the stability analysis. We read the introduction and parts of sections 2 to 5, not the whole
  paper. We did not run the authors' code. The film shows the mechanism and the reported numbers. It proves nothing.

![Contact sheet](../assets/universe-held-up-by-almost-nothing-contact-sheet.jpg)

## What the film shows

1. **At every point of space hides a tiny seven-dimensional shape.** Its size is a field with an energy. Most energy
   landscapes slope away. De Sitter space needs a well whose floor is above zero.
2. **A torus that twists as it travels.** Four units of twist give negative curvature. Two very long directions, five short
   ones, four OM5 planes with negative tension and one E8 wall.
3. **Three giant energies are one perfect square.** Curvature, OM5 tension and flux leave $2.9\times10^{-7}$ of the
   curvature energy.
4. **A finite space has quantum vacuum energy. Here it is negative.** Inside the remainder: a second set of energies. The
   shortest closed paths, 187 Planck lengths, wind all five short directions at once.
5. **Plus, minus, plus: a well.** A well with positive energy exists only for
   $\tfrac14 < \mathcal{AC}/\mathcal{B}^2 < \tfrac{49}{192}$. The model has 0.2507.
6. **The landscape is a canyon.** Steep walls from the first balance, a shallow well along the floor, a pass at 2.19 times
   the volume, then a long slope to infinite size.
7. **Does it hold?** Eleven directions curve upward and three angles stay flat at this order. The paper estimates
   corrections of at most 279 parts per million of the Casimir energy; 405 still leaves a positive well.
8. **Almost nothing. Positive. In a well.** The result, its assumptions and its status.

## The numbers on screen

The energy curves were computed for this film from the paper's formulas by
[`ds_numbers.py`](../../../papers/frontier-de-sitter/anc/ds_numbers.py) and
[`ds_valley.py`](../../../papers/frontier-de-sitter/anc/ds_valley.py); the output is
[`numbers.json`](../../../papers/frontier-de-sitter/anc/numbers.json).

| energy at the minimum | in units of the Casimir energy |
|---|---|
| curvature | +1236.0 |
| OM5 tension | −2473.4 |
| OM5 flux | +1237.4 |
| **left over from the first balance** | **+0.00036** |
| E8 wall, flux 2, flux 3 | +0.3355, +0.3355, +0.3292 |
| shears, flux 1 | +0.0005, +0.00002 |
| Casimir | −1 |
| **vacuum energy** | **+0.0010** |

| check | this computation | the paper |
|---|---|---|
| vacuum energy $V/M_4^4$ | $7.02\times10^{-35}$ | $7.02\times10^{-35}$ |
| part of the curvature energy left in the square | $2.9\times10^{-7}$ | $2.9\times10^{-7}$ |
| ratio $X/Y$ of the two long directions | 203 | 203 |
| pass: volume ratio | 2.19 | 2.19 |
| pass: rise above the minimum, in vacuum energies | 1.01 | 1.02 |

The two agree on the same formulas. That is a check of the arithmetic, not of the physics.

## What is in this folder

| file | what |
|---|---|
| `prompt.txt` | the prompt of the run: the story, the status rules, the formulas, the numbers and the look. In the run, the paper's introduction followed; its arXiv licence does not clearly allow reposting, so this copy leaves it out and gives the SHA-256 of the whole prompt. |
| `01_intent.json` … `06_scene_spec.json` | the six planning stages, as the run wrote them. They predate the corrections listed below. |
| `mythos_scene.py` | the film: the kit and the eight acts in one file. Scene class `FrontierDeSitterJourney`. |
| `manifest.json` | the run record, with local paths replaced by `.` |

## The run

- Pipeline: the Mythos chain, act by act, on Claude Fable 5.2 (`math-to-manim-mythos`, see
  [docs/MYTHOS_PIPELINE.md](../../MYTHOS_PIPELINE.md)). 21 December 2026, budget 240 s and 8 acts.
- The prompt was written by Claude Opus 5.5 in Claude Code, from the paper's source.
- The run stopped once on the account's usage limit and was resumed.
- **The film was corrected after the first cut.** Claude Opus 5.5 reviewed frames of the first cut and edited the code of
  seven acts (all but act 5); only those were rendered again. So this is not the untouched output of one prompt. The
  manifest marks these acts `recovered`. The corrections of content:
  - Act 4 tied the 187-length path to one hidden direction. The shortest paths wind all five short directions.
  - Act 8 said "a slowly expanding universe". The paper does not say slowly.
  - Act 3 mixed two normalizations of the square in one formula.
  - The other edits are about the picture: the OM5 shot of act 2, the zoom of act 4, colours, labels and timing.

## Known defects

We looked at sampled frames of the final film, not at the continuous motion.

- Dark gaps between acts: about 2.8 s at each of the seven act changes (`ffmpeg blackdetect`).
- The small label of the scale bar brushes other objects in acts 4 and 5.
- In act 7 some labels lie across the drawing of the ripples.
- Captions cross over each other for a moment when one fades into the next.

## Credit

- **The model and its analysis** are by De Luca, Silverstein and Torroba with an OpenAI model. By their account, the AI
  proposed a first version from their prompt; they checked the main mechanism and supplied strategies for the stability
  analysis; further runs gave the version shown here. It builds on many earlier papers, which they cite.
- If the paper says something different from this page, the paper is correct and this page is wrong.
- This film is not made or approved by the authors or by OpenAI.
