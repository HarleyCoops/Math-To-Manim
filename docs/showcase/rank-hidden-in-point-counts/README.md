# The Rank Is Hidden in the Point Counts

A 3D Manim film about one idea of the preprint *On the Birch and Swinnerton-Dyer Conjecture for elliptic curves over Q*
(author line "OpenAI", about 895 pages), read on
[alphaXiv](https://www.alphaxiv.org/pdf/2612.birch-and-swinnerton-dyer-rank-conjecture) on 19 December 2026.

> **Theorem 1.1, as the preprint states it.** For every elliptic curve $E/\mathbb{Q}$,
> ```math
> \mathrm{rank}\, E(\mathbb{Q}) \;=\; \mathrm{ord}_{s=1} L(E, s).
> ```
>
> **The idea the film follows (section 1.3.1 of the preprint).** Count the points of $E$ over the finite fields, put
> $`A(p^j) = 1 + p^j - \#E(\mathbb{F}_{p^j})`$, and weigh the prime powers with a triangle. The preprint states that
> ```math
> T_L := -\frac{2}{L^2} \sum_{p \nmid N,\ j \ge 1,\ p^j < e^L} (L - j \log p)\, \frac{A(p^j) \log p}{p^j} \;=\; r_{\mathrm{an}} + O_E(L^{-1}),
> ```
> and that the same sum is trapped between the two ranks.

- **Film:** [720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/rank-hidden-in-point-counts-film-2026-12-19/rank-hidden-in-point-counts-720p.mp4)
  · [1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/rank-hidden-in-point-counts-film-2026-12-19/rank-hidden-in-point-counts-1080p30.mp4)
  (3 min 57 s, 8 acts, no sound)
- **Source of the mathematics:** the preprint named above. Every statement about the proof is the preprint's.
- **Status:** a preprint. We know of no peer review. We read the abstract, the introduction (pages 1 to 12) and
  section 16.1. We did not read the other 880 pages and we did not check the proof. The preprint states only the rank equality; it
  says "We do not determine $c_{r_{\mathrm{alg}}}$ in general", so the refined conjecture (the value of the leading
  coefficient) is not claimed. The film says "the paper states" on each claim of the preprint. The film proves nothing.

![Contact sheet](../assets/rank-hidden-in-point-counts-contact-sheet.jpg)

## What the film shows

1. **A curve. Some of its points are fractions.** The curve $y^2 + y = x^3 - x$ (37a1). The chord and tangent law. The
   multiples $P, 2P, \dots, 8P$ of $P = (0, 0)$, which never repeat.
2. **The rank is the number of directions.** Mordell–Weil: $E(\mathbb{Q}) \simeq E(\mathbb{Q})_{\mathrm{tors}} \oplus \mathbb{Z}^{r}$.
   The canonical height makes the points a Euclidean lattice: a point (rank 0), a row of beads (rank 1), a skew grid
   (rank 2), a crystal (rank 3), drawn from the height pairing of the generators.
3. **Now solve the same equation modulo p.** The nine points of 37a1 over $\mathbb{F}_7$ on a 7 by 7 grid, the grid
   wrapped into a torus (a picture of the grid, not of the group), $`a_p = p + 1 - \#E(\mathbb{F}_p)`$, and Hasse's band
   $|a_p| \le 2\sqrt{p}$ for the 25 primes below 100.
4. **The counts carry a signal.** The product of $`\#E(\mathbb{F}_p)/p`$ over $p \le x$ for four curves, which Birch and
   Swinnerton-Dyer conjectured grows like $C (\log x)^{r}$. The Euler product of $L(E, s)$. Four real graphs of
   $L(E, s)$ near $s = 1$, which vanish to order 0, 1, 2, 3. The rank conjecture $r_{\mathrm{alg}} = r_{\mathrm{an}}$.
5. **Weigh every prime power with a triangle.** The weight $L - j \log p$ is the overlap of an interval of length $L$
   with its own shift by $j \log p$. Each prime power is a column under the triangle.
6. **The paper states: the sum grows like (rank / 2) T².** Corollary 16.1 of the preprint. Four sums with bends
   $0, \tfrac12, 1, \tfrac32$, and four dials for $T_L$ that stop short of 0, 1, 2, 3 at $L = 13$.
7. **The paper traps one sum between two ranks.** A schematic of the sketch in section 1.3.2, errors suppressed:
   $2m \le W \le m + Q$, so $m \le \liminf \inf Q \le \lim \mathbb{E} Q = \lim T_L = r_{\mathrm{an}}$. Then the other
   direction in one shot: Theorem 1.3 as the preprint states it.
8. **A preprint states: the two ranks are equal.** Theorem 1.1, what was known before the preprint, and the status.

## The numbers on screen

The preprint has no numerical tables. The numbers were computed for this film from four Weierstrass equations by
[`papers/bsd-rank/anc/bsd_numbers.py`](../../../papers/bsd-rank/anc/bsd_numbers.py); the output is
[`numbers.json`](../../../papers/bsd-rank/anc/numbers.json).

| curve | equation | conductor | rank | $T_L$ at $L = 13$ | $`\prod \#E(\mathbb{F}_p)/p`$, $p \le 300000$ |
|---|---|---|---|---|---|
| 11a3 | $y^2 + y = x^3 - x^2$ | 11 | 0 | 0.199 | 6.14 |
| 37a1 | $y^2 + y = x^3 - x$ | 37 | 1 | 1.069 | 100.31 |
| 389a1 | $y^2 + y = x^3 + x^2 - 2x$ | 389 | 2 | 1.901 | 825.34 |
| 5077a1 | $y^2 + y = x^3 - 7x + 6$ | 5077 | 3 | 2.712 | 9819.88 |

- Point counts for every prime below $e^{13} = 442413$; $L(E, s)$ from the $a_n$ series with the functional equation;
  heights by repeated doubling.
- Checks against table values we know for these curves: the leading Taylor coefficients at $s = 1$ are 0.2538418609,
  0.3059997738, 0.7593165003, 1.7318499001, and the regulators agree to five digits.
- The remainder $S(T) - \tfrac{r}{2} T^2 - \left(\log\tfrac{2\pi}{\sqrt{N}} + \gamma\right) T$ of Corollary 16.1 stays
  between $-1.51$ and $0.61$ on these four curves for $1 \le T \le 13$ in steps of 0.25, and between $-1.5$ and $0.5$
  on the grid $T = 2, 2.5, \dots, 13$ that the film uses.
- The four curves and their ranks are table values (Cremona's tables, LMFDB), known before the preprint. These numbers
  show what the statement says. They cannot test the theorem.

## What is in this folder

| file | what |
|---|---|
| `prompt.txt` | the one prompt of the run: the request word for word, the aspect to film, the status rules, the formulas of the preprint in LaTeX, the computed numbers and the look. In the run, 37,860 characters of text extracted from the preprint followed (abstract, introduction, section 16.1). We do not know the licence of the preprint, so this copy leaves that text out and gives the SHA-256 of the whole prompt. |
| `01_intent.json` … `06_scene_spec.json` | the six planning stages: intent, knowledge map, curriculum, math dossier, shot list, scene spec |
| `mythos_scene.py` | the film: the kit and the eight acts in one file, as the harness assembled it. Scene class `RankHiddenInPointCountsJourney`. |
| `manifest.json` | the run record: stages with their seconds, acts with attempts and hashes, the static check, the film. Local paths are replaced by `.`; the prompt in it is the copy without the preprint's text. |

## The run

- Pipeline: the Mythos chain, act by act, on Claude Fable 5.2 (`math-to-manim-mythos`, see
  [docs/MYTHOS_PIPELINE.md](../../MYTHOS_PIPELINE.md)).
- Run id `20261220-022135-lets-use-the-latest-and-greates-manim-pipeline-t`.
- Command: `math-to-manim-mythos run --brief-file papers/bsd-rank/prompt_mythos.txt --render -q h --fps 30`
- Budget: 240 s and 8 acts. The plan used 8 acts and 238 s. The film is 236.9 s, 1920×1080, 30 fps.
- No person wrote or changed scene code. All eight acts passed the harness check on the first attempt; there is no
  fallback act.
- The run stopped twice and was resumed twice:
  - 02:21 UTC, 20 December 2026: started, and stopped at once on the account's usage limit, before any stage.
  - 02:45 UTC: resumed. The six stages and the eight act coders ran. At 03:45 UTC the render of act 3 stopped the run with
    `RenderError: path escapes run directory` while six other acts rendered. We think this is a race in the harness
    (three renders start before the `media` folder exists); we did not confirm it.
  - 03:46 UTC: resumed. Acts 3 and 8 were rendered, with no model call, and the film was joined at 03:52 UTC.

| stage | seconds |
|---|---|
| intent | 86 |
| cartographer | 108 |
| curriculum | 109 |
| math director | 293 |
| cinematographer | 281 |
| scene composer | 664 |
| act coders (8 acts, 3 at a time) | 1798 |

| act | title | film seconds | coder | coder seconds |
|---|---|---|---|---|
| 1 | A curve. Some of its points are fractions. | 23.5 | agent, 1 attempt | 368 |
| 2 | The rank is the number of directions. | 28.0 | agent, 1 attempt | 483 |
| 3 | Now solve the same equation modulo p. | 30.0 | agent, 1 attempt | 578 |
| 4 | The counts carry a signal. | 29.0 | agent, 1 attempt | 441 |
| 5 | Weigh every prime power with a triangle. | 34.0 | agent, 1 attempt | 626 |
| 6 | The paper states: the sum grows like (rank / 2) T². | 34.0 | agent, 1 attempt | 881 |
| 7 | The paper traps one sum between two ranks. | 30.0 | agent, 1 attempt | 720 |
| 8 | A preprint states: the two ranks are equal. | 28.4 | agent, 1 attempt | 648 |

## Known defects

We looked at about 60 frames of the final render. We did not review the continuous motion.

- There are dark gaps between acts. `ffmpeg blackdetect` (threshold 0.06, at least 0.4 s) finds 9 near-black stretches,
  20.2 s in total: about 2.7 s at each of the seven act changes, and half a second at each end.
- Act 1 is sparse: the curve is small in a large dark field.
- Text crosses over itself for a moment at about 0:43, 1:30, 1:36, 2:14 and 2:15, where one caption or card fades into
  the next.
- At 2:20 the readout shows $T_L = 1.012$ with the label $L = 4.5$ while the columns are still being added. The value
  for $L = 4.5$ is 1.143, which the film shows three seconds later.
- At 1:44 the card "the analytic rank" lies across the vertical line $s = 1$ of the graph.

## Credit

- **The mathematics of the preprint** is by its authors; the author line is "OpenAI". If the preprint says something
  different from what is written here, the preprint is correct and this page is wrong.
- **The conjecture** is by Bryan Birch and Peter Swinnerton-Dyer. The preprint's introduction recalls the earlier
  results: Mordell–Weil, Hasse, modularity (Wiles; Taylor–Wiles; Breuil–Conrad–Diamond–Taylor), Gross–Zagier and
  Kolyvagin for $r_{\mathrm{an}} \le 1$, Bhargava–Skinner–Zhang for a majority of curves, Goldfeld on the product.
- **The four curves** are from Cremona's tables and the LMFDB.
- This film is not made or approved by OpenAI or by the authors of the preprint.
