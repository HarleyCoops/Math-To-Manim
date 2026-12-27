# The Smallest Shadow

[Watch the film](../assets/the-smallest-shadow.mp4) · [Download the 1080p60 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/the-smallest-shadow-film-2026-12-27/the-smallest-shadow-1080p60.mp4) · [Manim source](scene.py) · [Run manifest](manifest.json)

A regular tetrahedron has six edges of length two. Look straight along one of them. Its endpoints line up, and the opposite edge becomes the base of a triangle. The triangle has base 2 and height √2, so its area is √2. The challenge is to show that every other direction gives at least that much area.

This silent, captioned film follows the proof of [Section 2, Lemma 2.1](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Finite-angular-cylinder-covers-below-the-half-area-bound-September-27-2026/build/sections/construction.tex#L9-L37) in OpenAI’s *Finite angular cylinder covers below the half-area bound*. The lemma sets the area scale for the paper’s covering problem. The film stops at the lemma.

[![A tetrahedron casts a triangular shadow as the viewing direction changes, then a ray crosses two faces](../assets/the-smallest-shadow.gif)](../assets/the-smallest-shadow.mp4)

## Chapters

| Start | What to watch |
| --- | --- |
| 0:00 | Align two vertices and measure the triangular shadow. |
| 0:26 | Give each face an arrow whose length equals its area. |
| 0:57 | Follow a ray through the solid and locate both crossings on the screen. |
| 1:37 | Pair the four face contributions to get two lengths. |
| 2:10 | Find the vertical contribution inside both lengths. |
| 2:55 | Return to the first triangle and check equality. |

## Two moments worth pausing

**1:29 · Why divide by two?** Pick a point inside the shadow and trace its ray back through the tetrahedron. Apart from the edges, the ray passes through one face on the way in and one on the way out. Each of those faces contributes that same point to the shadow. Adding the four projected face areas therefore counts almost every point twice.

**2:46 · Where did the vertical component go?** The film writes the shadow area as $A=H(U+V)$, where $H=\sqrt{2}$ and $u$ is the unit direction of the rays. The film takes the larger of two measurements in each direction, $U=\max(|u_x|, |u_z|/H)$ and $V=\max(|u_y|, |u_z|/H)$. That means each of the two rectangles with sides $U$ and $V$ contains a square of side $|u_z|/H$. Each gold square therefore contributes $u_z^2/2$. Together they account for the full vertical term. The other two squares cover the horizontal terms. That gives

$$
(U+V)^2 = U^2 + 2UV + V^2 \ge u_x^2 + u_z^2 + u_y^2 = 1.
$$

Both lengths are nonnegative, so $U+V$ is at least one. The opening triangle reaches the resulting lower bound $A \ge \sqrt{2}$.

## Production record

GPT-6.3 Astra generated this film through the [Codex SDK pipeline](../../ASTRA_PIPELINE.md) on a Raspberry Pi. The six planner prompts and six initial act assignments matched the Mythos prompt builders byte for byte for this [brief](brief.txt). The planners produced the [intent](01_intent.json), [knowledge map](02_knowledge_map.json), [curriculum](03_curriculum.json), [math dossier](04_math_dossier.json), [shot list](05_shot_list.json) and [scene specification](06_scene_spec.json).

Each coder rendered its own draft, read frames and revised its act. After a session interruption and a later retry limit, the pipeline resumed the same run. All six acts passed [draft inspection](inspections.json). These records include earlier attempts. The manifest reports the final build of each act.

The [Astra audit](audit.json) checked the proof against the source and 18 sampled frames. It flagged the fast introduction of the area vector and the short reading time for the projection equations. Still frames cannot verify every transition. The optional Jev review was off.

Run `20261227-164838-ee8e33` produced [12,600 frames](metadata.json) in 210 seconds. The public manifest omits the local workspace path. Its video hash covers the original 1080p60 master. The gallery uses a 720p30 copy. The [request](request.json), [scene](scene.py) and [validation report](validation.json) are unchanged.

## Reproduce the film

For a fresh generation, follow the [Astra setup instructions](../../ASTRA_PIPELINE.md), sign in to Codex and run this from the repository root. A new model run can produce a different film.

```bash
math-to-manim-astra run --production film --brief-file docs/showcase/the-smallest-shadow/brief.txt --seconds 210 --acts 6 -q h --review-mode off
```

To render the saved scene without model calls, use Manim CE 0.19.2 with FFmpeg, LaTeX and dvisvgm.

```bash
python -m manim -qh docs/showcase/the-smallest-shadow/scene.py TheSmallestShadowJourney
```

This command renders in one pass. The pipeline rendered the acts separately and trimmed four setup frames per act before joining them.

The paper excerpts come from [definition (1.4)](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Finite-angular-cylinder-covers-below-the-half-area-bound-September-27-2026/build/sections/introduction.tex) and [Lemma 2.1](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Finite-angular-cylinder-covers-below-the-half-area-bound-September-27-2026/build/sections/construction.tex#L9-L37) under the [Apache 2.0 license](LICENSE-openai-math).
