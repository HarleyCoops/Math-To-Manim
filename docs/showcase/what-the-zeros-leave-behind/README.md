# What the Zeros Leave Behind

[Watch the film](../assets/what-the-zeros-leave-behind.mp4) · [Download the 1080p60 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/what-the-zeros-leave-behind-film-2026-12-27/what-the-zeros-leave-behind-1080p60.mp4) · [Manim source](scene.py) · [Run manifest](manifest.json)

Two products of L-functions vanish at the same point. One pairs a double zero with a nonzero value. The other squares a function with a simple zero. Divide them near the center and the shared power cancels. What can the number left over tell us about the curve?

This silent film follows the conductor-389 example in §1.1 of [OpenAI’s December 25, 2026 preprint](https://github.com/openai/math/tree/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-strong-Birch-and-Swinnerton-Dyer-conjecture-for-elliptic-curves-over-Q-December-25-2026). It explains one comparison. Independent verification of the paper’s proof is outside the scope of the film.

[![A bowl, a disk and a cone show how three functions behave near zero, followed by a count of points modulo three](../assets/what-the-zeros-leave-behind.gif)](../assets/what-the-zeros-leave-behind.mp4)

## Chapters

| Start | Act | Coding passes |
| --- | --- | ---: |
| 0:00 | What the Zeros Leave Behind | 1 |
| 0:25.5 | When Even the Slope Disappears | 1 |
| 0:56.5 | Two Ways to Make Two | 2 |
| 1:30.5 | The Square That Unlocks the Fraction | 4 |
| 2:00.5 | What the Surviving Number Means | 1 |
| 2:36.5 | One Hidden Number Revealed | 2 |

## Why the point counts matter

For the curve $E$ and its twists $F_0$ and $F_1$, the ranks in the example are 2, 0 and 1. The paper invokes the rank theorem to read these as orders of vanishing. Taking the leading terms gives

$$
U(1)=\lim_{s\to 1}\frac{L(E,s)L(F_0,s)}{L(F_1,s)^2}
=\frac{L^*(E)L^*(F_0)}{L^*(F_1)^2}.
$$

The local factors can still differ. At the prime 3, the curves have 6, 6 and 2 points respectively, including the point at infinity. The local factor of the quotient is therefore $2^2/(6\cdot 6)=1/9$. That is one local contribution. The full central value requires a separate argument.

The preprint identifies the central value with a ratio of arithmetic volumes. Independent comparisons for the two twists then isolate the original curve’s coefficient $L^*(E)=L''(E,1)/2$.

## Production record

The automated Astra film pipeline ran with GPT-6.3 Astra using the Codex SDK. It generated the [intent](01_intent.json), [knowledge map](02_knowledge_map.json), [curriculum](03_curriculum.json), [mathematics](04_math_dossier.json), [shots](05_shot_list.json) and [scene specification](06_scene_spec.json). Each act went through draft rendering and [Astra inspection](inspections.json). The separate Jev review was off. Act 4 retains brief overlaps as the exponent unfolds and recombines.

The [final Astra audit](audit.json) marked the film unverified because the first entrance lasts 0.5 seconds instead of the planned 2 seconds. The original master runs 184.5 seconds. The [contact sheet](../assets/what-the-zeros-leave-behind-contact.png) shows three frames per act.

The [request](request.json), [scene](scene.py) and [validation results](validation.json) are copied from run `20261227-152342-cc1fd0`. The published manifest omits the local workspace path. Its video hash refers to the unmodified master. The gallery copy is a 720p30 transcode.

To start a fresh production from the repository root with Astra installed and Codex logged in, run

```bash
python -m astra.cli run "$(python -c 'import json; print(json.load(open("docs/showcase/what-the-zeros-leave-behind/request.json"))["prompt"])')" --production film --review-mode off -q h
```

To render the saved scene locally with Manim CE 0.19.2, LaTeX, dvisvgm and FFmpeg installed, run

```bash
python -m manim -qh docs/showcase/what-the-zeros-leave-behind/scene.py WhatTheZerosLeaveBehindJourney
```

This renders the assembled scene in one pass. The published pipeline rendered six segments and trimmed setup frames before joining them. A fresh encoding can differ from the master.

The paper excerpts in the request and planning files come from [OpenAI’s LaTeX source](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/The-strong-Birch-and-Swinnerton-Dyer-conjecture-for-elliptic-curves-over-Q-December-25-2026/build/main.tex) under the [Apache 2.0 license](LICENSE-openai-math).
