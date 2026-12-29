# Errors That Cancel

A 3D Manim film about one idea of [*The Riemann hypothesis for elliptic curves over ℚ and their symmetric
powers*](https://github.com/openai/math/blob/main/preprints/The-Riemann-hypothesis-for-elliptic-curves-over-Q-and-their-symmetric-powers-December-19-2026/paper.pdf),
a preprint with the author line "OpenAI", dated 19 December 2026, in the public repository
[openai/math](https://github.com/openai/math) ([family 386](https://github.com/openai/math/blob/main/CONTENTS.md#family-386)).

> **What the preprint states.** For every elliptic curve $E$ over $\mathbb{Q}$, every zero of the completed $L$-function
> $\Lambda(E, s)$ has real part 1. For the $m$-th symmetric power, every zero lies on $\Re s = (m+1)/2$.
>
> **The idea the film follows.** Each prime $p$ makes one small counting error, $`a_p = p + 1 - \#E(\mathbb{F}_p)`$. All zeros
> stand on one line exactly when these errors cancel so well that this sliding sum stays bounded:
> ```math
> S_h(d) = \sum_p \sum_{j \ge 1} \frac{\log p}{p^j}\, a_{p,j}\, \bigl(h - |d - j \log p|\bigr)_+ = O_{E,h}(1).
> ```

- **Film:** [720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/errors-that-cancel-film-2026-12-22/errors-that-cancel-720p.mp4)
  · [1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/errors-that-cancel-film-2026-12-22/errors-that-cancel-1080p30.mp4)
  (7 min 50 s, 12 acts, no sound)
- **Status:** a preprint. We know of no peer review. The repository says that Lean checks the case $m = 1$ (elliptic curves),
  and that "The third paper's extension to higher symmetric powers is not part of this formalization." We did not run the
  Lean files, and we did not check the proof.
- **What it is not:** the classical Riemann hypothesis for $\zeta(s)$. The film says so. The film proves nothing.

![Contact sheet](../assets/errors-that-cancel-contact-sheet.jpg)

## What the film shows

1. **Why a line?** A landscape computed from $y^2 + y = x^3 - x$. The height is the size of its $L$-function on a log scale,
   so each zero is a deep pit. Every pit in view stands on one straight line.
2. **Every prime makes one small error.** Count the solutions modulo 5: seven on the grid and one at infinity, where
   $p + 1 = 6$ were expected. The error is $-2$. At 29 it is $+6$. Hasse proved that every error stays between two walls,
   $\pm 2\sqrt{p}$.
3. **Each error is an angle.** $a_p = 2\sqrt{p}\cos\theta_p$. The angles of 6056 primes pile up to the Sato–Tate hill, which
   was known before this paper.
4. **All the errors build one landscape.** One factor for each prime, multiplied together, gives the function of act 1. It
   is its own mirror image, so a pit on the right would have a partner on the left. It is enough to exclude the right side.
5. **Add the errors in a sliding window.** If nothing cancelled, the sum would climb like a cliff to 34.39 at $d = 10.5$. The
   real sum there is 0.255. The paper states that it stays bounded for every $d$.
6. **A stray pit would make the sum grow.** A pit on the line gives a wave of constant height. A pit moved to the right by
   $1/4$ gives a wave 12.2 times higher at $d = 10$. A bounded sum leaves no room for one.
7. **Counting points is counting crossings.** Over a finite field, this is known geometry. Draw each point against itself, and
   each point against its Frobenius image. The two graphs cross exactly at the points to count, and a squared length that is
   never negative bounds the error (Hasse, Weil, the Hodge index theorem).
8. **Over the rationals, the square is missing.** Nobody has the surface on which those graphs would cross. The paper keeps
   one side of it, and bands of log frequency replace the graphs. That gives a ceiling for the sum, not a floor.
9. **One bound, used twice.** The same bound holds for a profile with a plus sign and for its twin with a minus sign:
   $A + B \le C$ and $A - B \le C$. So $|B| \le C - A$, and the errors are trapped from both sides.
10. **The line is the cancellation.** The sum stays bounded, so there is no pit on the right. By the mirror, there is none on
    the left. The canyon of act 1 returns with its line.
11. **One angle opens a whole tower.** The angles $m\theta, (m-2)\theta, \dots, -m\theta$ give a new function for each $m$, each
    with its own line. Shown for $m = 1, 2, 3$.
12. **What the paper states.** The two theorems, what Lean covers and what it does not, and the status.

## The numbers on screen

They are not in the paper. They were computed for this film from the equations of the curves by
[`curve_numbers.py`](../../../papers/elliptic-riemann/anc/curve_numbers.py); the output is
[`numbers.json`](../../../papers/elliptic-riemann/anc/numbers.json).

| what | curve | values |
|---|---|---|
| errors $a_p$, $p = 2, 3, 5, \dots, 31$ | 37a1 | −2, −3, −2, −1, −5, −2, 0, 0, 2, 6, −4 |
| zeros $1 + it$ with $0 \le t \lt 11$ | 37a1 | 0, 5.003, 6.870, 8.014, 9.933, 10.775 |
| $S_h(10.5)$ with $h = 0.3$ | 37a1 | 0.255; with Hasse's bound in place of each error, 34.39 |
| zero heights, $m = 1$, $t \lt 12$ | 11a3 | 6.363, 8.604, 10.036, 11.451 |
| zero heights, $m = 2$, $t \lt 8$ | 11a3 | 3.899, 4.735, 6.189, 7.312 |
| zero heights, $m = 3$, $t \lt 5$ | 11a3 | 2.320, 3.592, 4.623 |

In each box that we searched, the number of zeros on the line equals the number of all zeros, counted by a contour integral.
Two curves illustrate the statement. They do not test it. In acts 11 and 12 the canyon walls for $m = 2, 3$ are schematic;
only the pit heights are computed.

## What is in this folder

| file | what |
|---|---|
| `prompt.txt` | the whole prompt of the run: the idea, the status rules, the formulas, the numbers and the look, then the paper's own introduction and proof sketch, copied from openai/math ([Apache-2.0](../../../papers/transcendence-382/LICENSE-openai-math); figures removed) |
| `01_intent.json` … `06_scene_spec.json` | the six planning stages, as the run wrote them |
| `mythos_scene.py` | the film: the kit and the twelve acts in one file. Scene class `ErrorsThatCancelStory`. |
| `manifest.json` | the run record, with both film checks and local paths replaced by `.` |

## The run

- Pipeline: the Mythos chain, act by act, on Claude Opus 5.6 (`math-to-manim-mythos`, see
  [docs/MYTHOS_PIPELINE.md](../../MYTHOS_PIPELINE.md)). 21–22 December 2026, budget 480 s and 12 acts.
- The run used an upgraded version of the chain that is not in this repository yet. In it, the math director can compute,
  act coders must look at their own drafts before an act can pass, and a last stage watches the joined film and sends faults
  back once.
- The prompt was written by Claude Opus 5.6 in Claude Code, from the paper's source.
- The run was resumed twice: once after it was stopped, once after `RenderError: path escapes run directory`, a race on
  Windows when several acts start to render at once.
- **Not the untouched output of one prompt.** After a look at early frames, acts 2, 4 and 5 were sent back to their coders with
  notes. Acts 2 and 5 were corrected; act 4 ran out of time. The first film check then found 16 faults, and acts 1, 2, 4 and
  8 to 12 were corrected. No person wrote scene code.
- Acts 6 and 7 were written without a look at any picture: the computer slept, their coders ran out of time, and the plain
  text fallback replaced their work.

## Known defects

The second film check found 9 faults, which are still in the film. We looked at sampled frames, not at the continuous motion.

- Dark gaps between acts: about 2.9 s at each of the eleven act changes (`ffmpeg blackdetect`).
- **Act 4, 2:12:** the pit rings stand to the right of the gold line. They belong on it. The landscape is small and coarse.
- Act 5, 2:42: a label panel covers some of the bars, and a blurred smear lies at the lower left.
- Act 8, 4:43: the ends of the four arches hang in the air for a moment.
- Act 10, 6:22: the landscape is coarser than in act 1, and the tip of one pit touches the caption.
- **Acts 11 and 12, 6:50 and 7:35:** the three canyons look like folded strips. Their pits show only as white beads.
- Act 11, 7:03: a caption lies across the third line.

## Credit

- **The mathematics of the preprint** is by its authors; the author line is "OpenAI". If the preprint says something different
  from this page, the preprint is correct and this page is wrong.
- **Known before**, as the preprint recalls: Hasse; Weil; modularity (Wiles; Taylor–Wiles; Breuil–Conrad–Diamond–Taylor); a
  positive proportion of zeros on the line (Bernard; Andersen–Thorner); symmetric powers (Barnet-Lamb, Geraghty, Harris,
  Taylor; Newton–Thorne).
- This film is not made or approved by OpenAI.
