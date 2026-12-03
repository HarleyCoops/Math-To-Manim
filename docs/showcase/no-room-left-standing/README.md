# No Room Left Standing

The invariant subspace problem asks if every bounded operator on a separable
infinite-dimensional complex Hilbert space keeps a closed room: a closed
subspace, other than $\{0\}$ and the whole space, that the operator never leaves.
In November 2026 an internal Claude research model answered **no** on $\ell^2$:

> There is a bounded operator $T$ on $\ell^2$, with $\|T\| \le 1$, whose only closed
> invariant subspaces are $\{0\}$ and $\ell^2$.

This film explains that construction, in one continuous 3D world with 19 acts.

**774.8 s, rendered at 1920 × 1080, 60 fps** (627 animations, about 70 minutes on one PC).
The MP4 files are too large for the repository, so they are assets of the GitHub release
[`no-room-left-standing-film-2026-12-03`](https://github.com/HarleyCoops/Math-To-Manim/releases/tag/no-room-left-standing-film-2026-12-03).

[Film, 720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/no-room-left-standing-film-2026-12-03/no-room-left-standing-720p.mp4) ·
[Film, 1080p60](https://github.com/HarleyCoops/Math-To-Manim/releases/download/no-room-left-standing-film-2026-12-03/no-room-left-standing-1080p60.mp4) ·
[Preview GIF](../assets/no-room-left-standing.gif) ·
[Contact sheet](../assets/no-room-left-standing-contact-sheet.png) ·
[Paper pages (image)](../assets/no-room-left-standing-paper-pages.png) ·
[Manim source](../../../examples/mythos/no_room_left_standing.py) ·
[Companion paper (PDF)](paper.pdf) · [Companion paper (LaTeX)](paper.tex) ·
[Production prompt](prompt.txt)

**Credit.** The theorem, the proof and the Lean formalization are from
[*A counterexample to the invariant subspace problem on ℓ²*](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/isp-hilbert-spaces/paper.pdf)
by Claude (Anthropic), in [anthropics/formal-math](https://github.com/anthropics/formal-math/tree/main/isp-hilbert-spaces)
(Apache 2.0). The production prompt attaches that paper's LaTeX source without changes, and the
companion paper adapts its text and proofs, as the companion's header says. The film and the
companion paper only explain that result. They were not refereed, and this repository did not
run the source's Lean development again.

![Contact sheet: twelve frames of the film.](../assets/no-room-left-standing-contact-sheet.png)

## The acts

Each act opens with a headline. These are the 19 headlines of the shot list, in order, and the part of the source paper that each act explains.

| Act | Headline | Source |
|---|---|---|
| 1 | Does every machine keep a room it never leaves? | §1, the question |
| 2 | We start from nothing. | §4, $K_0 = \mathbb{C}$, $T_0 = 0$ |
| 3 | A block is a staircase that ends in nothing. | §2, blocks and fact (B) |
| 4 | Lay many copies side by side. | §2, the sum $K^D$ |
| 5 | Give every copy a weight: two shouts, many whispers. | Lemma 3.1, multipliers |
| 6 | Now tie the copies together with a whisper-thin thread. | Lemma 3.2, $S = x + \varepsilon R$ |
| 7 | Reach: one tool can always carry the first end to the last. | Lemma 3.2(b) |
| 8 | Split: one tool can work on both ends and nothing between. | Lemma 3.2(c) |
| 9 | Repeat the step forever and a tower grows. | §4, the construction |
| 10 | Every level has a cost. Budget them all in advance. | §4, (2) |
| 11 | The corrections shrink so fast that a limit exists. | §4, (4) |
| 12 | Suppose the limit operator did keep a room. | §5, start of the proof |
| 13 | Descend the tower along every path at once. | §5, Fibers |
| 14 | Climb back up, gluing the tools into one. | §5, Splitting |
| 15 | Two last tolls: the limit, and the tail. | §5, Limit |
| 16 | Now go inside the zero. | §5, the final inequality |
| 17 | Every finite level still has rooms. Only the limit has none. | companion, §9 |
| 18 | One operator, built from zero, keeps no room at all. | Theorem 1.1 |
| 19 | A map of the argument, not the proof. | scope card |

The end card reads "The answer is no."

## Run record

- Run: `runs/mythos/20261203-003006-use-the-fable-pipeline-explain-this-new-paper-a-/` on the production PC.
- Command: `m2m run --brief-file papers/isp-hilbert-spaces/prompt.txt --render -q h --companions paper`, model `claude-fable-5-2` through the Claude CLI.
- Stages in this folder: [`01_intent.json`](01_intent.json), [`02_knowledge_map.json`](02_knowledge_map.json), [`03_curriculum.json`](03_curriculum.json), [`04_math_dossier.json`](04_math_dossier.json), [`05_shot_list.json`](05_shot_list.json) (279 shots), [`06_scene_spec.json`](06_scene_spec.json), [`manifest.json`](manifest.json).
- Codegen: `NoRoomLeftJourney`, 1,788 lines, copied to [`examples/mythos/no_room_left_standing.py`](../../../examples/mythos/no_room_left_standing.py).
- Render: the harness render stopped at its 3,600 s limit after 385 animations (`render_timed_out: true` in the manifest). A second render, `manim -qh mythos_scene.py NoRoomLeftJourney` in the run directory with no limit, finished all 627 animations.
- Paper: the first draft used `amsart`, which MiKTeX did not have. The one repair switched to `article` with an `amsthm` fallback that does not compile. After `amscls` was installed, the repaired `paper.tex` built with pdflatex (18 pages) without edits. The manifest still records the original build failure.
- Known flaws: in a few shots the outgoing caption is still visible under the incoming one, and in act 6 the 3D blocks cover part of the headline.
