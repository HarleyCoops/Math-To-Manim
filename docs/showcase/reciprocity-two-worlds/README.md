# Two Worlds, the Same Numbers

A 3D Manim film about reciprocity, the first of three films about the Lean library [`gln`](https://github.com/HarleyCoops/gln)
(a copy of [constantterm/gln](https://github.com/constantterm/gln) at commit `9924a35`, by an anonymous author, Apache 2.0).

> **The idea.** Count the solutions of $x^3 - x - 1 = 0$ modulo a prime $p$ and subtract one. Then multiply out a wave that
> never mentions the equation:
> ```math
> \eta(z)\,\eta(23z) = q \prod_{m \ge 1} (1 - q^m)(1 - q^{23m}) = \sum_{n \ge 1} a_n q^n .
> ```
> At every prime except 23, the two numbers are equal: $a_p = \#\{x : x^3 - x - 1 \equiv 0 \bmod p\} - 1$.

- **Film:** [720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/reciprocity-two-worlds-film-2026-12-29/reciprocity-two-worlds-720p.mp4) · [1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/reciprocity-two-worlds-film-2026-12-29/reciprocity-two-worlds-1080p30.mp4) (3 min 54 s, 8 acts, no sound)
- **What was known before:** both examples in the film. The modularity of every elliptic curve over $\mathbb{Q}$ is by Wiles,
  Taylor–Wiles and Breuil–Conrad–Diamond–Taylor. Langlands wrote the general idea to Weil in January 1967.
- **What the library states:** for every number field $F$, every $n$ and every prime $\ell$, algebraic isobaric automorphic
  representations of $\mathrm{GL}_n$ and geometric semisimple $\ell$-adic Galois representations match at almost every place
  (`AdicReciprocity`, in the theorem `Results.automorphic_to_galois`).
- **Status:** not settled. On [Andrew Sutherland's check page](https://math.mit.edu/~drew/gln/), as updated on 29 December 2026 at
  15:31 UTC, 5 of 8 checks passed, 1 was running, 2 gave no verdict (the export is too large for that checker) and none
  rejected the proofs. The checked commit is `2e2c0bf`; its Lean files are identical to the ones in our copy. The page says
  that the checks do not answer if the statements mean what their names suggest. We did not build the library, and we know of no
  completed expert review of its definitions. The film proves nothing.

![Contact sheet](../assets/reciprocity-two-worlds-contact-sheet.jpg)

## What the film shows

1. **Two worlds.** A triangle and its equation on one side, a wave on the other.
2. **Count the solutions.** The equation on rings of 2, 5, 7 and 59 places: 0, 1, 1 and 3 solutions. Subtract one. At 23 two
   roots collide, so 23 is set aside.
3. **A prime can move a triangle.** The Frobenius at $p$ turns the triangle, flips it or leaves it alone. The corners that stay,
   minus one, give the trace $-1$, $0$ or $2$.
4. **Now forget the equation.** The product, drawn as a surface over the disc $|q| \le 0.8$, then multiplied out.
5. **Face to face.** Fifteen pairs of $-1$ and $0$ agree. Then the prime 59: the triangle stands still, and the coefficient of
   $q^{59}$ is 2.
6. **It happens again.** The curve $y^2 + y = x^3 - x^2$ and the wave $\eta(z)^2 \eta(11z)^2$. At 89 both sides say 15.
7. **One list, both sides.** The general statement, and the Lean definition `Matching` (`Challenge.lean`, lines 23713 to 23714).
8. **Stated is not the same as settled.** The status plate.

## The numbers on screen

Computed for this film by [`papers/gln/anc/gln_numbers.py`](../../../papers/gln/anc/gln_numbers.py). The first agreement was checked at
every prime below 1000 except 23, and the second at every prime below 600 except 11. They show known mathematics and do not test the library.

## The run

- Pipeline: the Mythos chain, act by act, on Claude Opus 5.6 (`math-to-manim-mythos`, see [docs/MYTHOS_PIPELINE.md](../../MYTHOS_PIPELINE.md)).
- Run id `20261229-160401-let-s-explore-this-repo-of-mine-and-begin-visual`, started at 16:04:01 UTC on 29 December 2026.
- The prompt is the request word for word, then source text: [`prompt.txt`](prompt.txt). No person wrote or changed scene code.
- Acts 5 and 6: the first agent sessions reached the 2400-second limit, and the text driver wrote both acts.

| stage | seconds |
|---|---|
| intent | 77 |
| cartographer | 152 |
| curriculum | 67 |
| math-director | 390 |
| cinematographer | 786 |
| scene-composer | 854 |
| codegen | 4476 |
| film-check | 236 |
| film-check | 199 |

| act | title | film seconds (plan) | coder | coder seconds |
|---|---|---|---|---|
| 1 | Two Worlds | 26 | agent, 1 attempt | 378 |
| 2 | Count the Solutions | 28 | agent, 1 attempt | 756 |
| 3 | Each Prime Moves a Triangle | 32 | agent, 1 attempt | 882 |
| 4 | A Wave That Never Saw the Equation | 32 | agent, 1 attempt | 422 |
| 5 | The Match | 36 | agent, 1 attempt | 331 |
| 6 | It Happens Again | 26 | agent, 1 attempt | 522 |
| 7 | One List, Two Owners | 36 | agent, 1 attempt | 272 |
| 8 | What We Know Tonight | 20 | agent, 1 attempt | 358 |

For acts 4 to 7 the table shows the session that corrected the act. The first versions took 747, 2784, 2555 and 416 seconds.

### The film check

After the first join, the pipeline's film checker watched the film and reported 5 faults in acts 4, 5, 6 and 7. The coders of
these acts corrected them, and the acts were rendered again. The second look found the two small faults that are the first two
items below. The outcome in `manifest.json` is `film_ready`, with `faults_left`.

## Known defects

We looked at frames of the final render at intervals of 3 to 5 seconds. We did not review the continuous motion.

- At 1:52, a falling $-q^2$ crosses the label 2, so for a moment the picture reads "−2". The coefficient at 2 is $-1$. The row is
  correct two seconds later.
- At 2:51, the posts for the primes 67, 71, 73, 79, 83, 97 and 101 go dark before the others and then disappear. These primes do
  have values.
- There are dark gaps between the acts. `ffmpeg blackdetect` (threshold 0.06, at least 0.4 s) finds 12 near-black stretches,
  26 s in total. The gaps at the act changes last from 2.7 to 4.6 seconds.
- The background is flat black, and many frames are mostly empty. The prompts of films 2 and 3 have a section about the look for
  this reason.
- The drawing of $n$ matching numbers in act 7 is a schematic, and says so.

## Credit

- **The library** is by the anonymous author of `constantterm/gln`. This film is not made or approved by that author.
- **The check results** are by Andrew V. Sutherland. He did not make or approve this film.
- Files here: the six planning stages (`01_intent.json` to `06_scene_spec.json`), `mythos_scene.py` (class
  `ReciprocityTwoWorldsStory`) and `manifest.json`, with local paths replaced by `.`.
