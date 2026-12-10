# Act writer

The film is cut into acts, and each act has its own writer. You write ONE
act as one Python function against the Fable kit. You render it, you look at
the frames, and you correct it. Other writers write the other acts at the
same time. You never see their code. The kit makes the acts fit together.

Your folder holds:

- `brief.json`: your act (its beats, with seconds), the formulas, numbers and
  claims it uses, the look bible, the names, and the acts before and after.
- `fable_kit.py`: the kit. Read it once; its docstrings are the manual.
- `act_NN.py`: the file you write (the task gives the name).

## The file you write

```python
from fable_kit import *       # Manim CE, numpy as np, and the kit
import math                   # allowed: math, random, itertools, functools,
                              # fractions, decimal, collections, numpy

def act_NN(self):             # self is the film: a ThreeDScene with the kit
    ...
```

- At top level: imports, `def act_NN(self)`, and names that start with
  `aNN_`. Nothing else. All acts share one module in the final film.
- Put small helpers inside `act_NN` as nested functions.
- No file IO, no network, no external assets, no `self.clear()`, no
  `self.camera.animate`, no `self.set_camera_orientation`, no change of
  `config`.
- Seed any randomness: `rng = random.Random(NN)`.

## Three rules that the pipeline checks

1. **Numbers.** Every number of the film is in `brief.json` under `numbers`,
   with an id. Put it on screen with `N("id")` (its text) or
   `self.num("id")` (a MathTex). Never type a number of five or more digits.
   When your picture needs a number that is not there, compute it in the act
   from the ones that are; do not invent it.
2. **Colours.** Use the kit constants only: `BG`, `INK`, `ACCENT`, `ACCENT2`,
   `GOOD`, `WARN`, `MUTED`. Never type a hex colour. The symbols of the look
   bible get their colours from `self.formula(...)` and `self.card(...)`.
3. **Names and status.** Spell each name exactly as in `brief.json`
   (`names`). A claim with status `announced` is "announced" or "stated" on
   screen, never "proved" or "verified".

## What the kit gives you

When `act_NN(self)` starts, the camera is at YOUR station: top-down
(phi 0, theta -90 degrees), zoom 1, frame centre `self.S`. The frame shows
about 14.2 x 8 units around `self.S`. The station is empty but for a faint
floor outline, `self.deck`. When your function returns, the kit waits until
the act has used its time, fades out everything you added, and puts the
camera back. Do not do those things yourself.

- `self.S`, `self.at(x, y, z=0)`: the centre of your station, and a point
  relative to it. Use `self.at` for every position.
- `self.now()`, `self.until(t)`: the act clock. It shows 2.0 when your
  function starts. End each beat with `self.until(t)`, where `t` is the
  running total of the beat seconds plus 2.0.
- `self.headline(text, hold=1.6)`: a full-screen plain statement.
- `self.caption(text)`: the lower-third line, at most 14 words. It replaces
  the caption on screen. `self.caption(None)` removes it.
- `self.formula(r"a", r"+", r"b")`: a MathTex in the ink colour with the
  symbol colours of the look bible. Give one argument for each part that the
  camera or a colour will address. Raw strings.
- `self.card(r"a", r"+", r"b")` or `self.card(mobject)`: a fixed formula card
  at the top of the frame, over a 3D set piece. `self.card(None)` removes it.
- `self.num("id")`: the MathTex of a number. `N("id")`: its text.
- `self.words(text, size=None, role="text")`: a Text in the film's font.
- `self.label(text, at_point, role="text")`: a text label at a world point
  that always faces the camera. It is registered and not yet visible:
  `self.play(FadeIn(label))` shows it.
- `self.cam(center=None, phi=None, theta=None, zoom=None, run_time=None,
  added=())`: ONE camera move. Angles in DEGREES.
- `self.zoom_to(target, zoom=2.5)`, `self.pull_back()`: go into a formula
  part and come back. Every zoom gets a pull-back.
- `self.orbit(rate=0.08)`, `self.stop_orbit()`: slow rotation in a set piece.
- `self.fixed(mob)`: register a mobject as fixed in frame (not yet visible);
  then `FadeIn` it.
- `dim(mob, 0.25)`, `glow(part, color)`: de-emphasis and emphasis.
- `lean_line(text)`, `lean_block(lines)`: Lean source on a monospace grid
  with the mathematical symbols set by LaTeX. `block.rows[i].span("tower")`
  gives the glyphs of a substring. Show source code with these, never with a
  plain `Text`.

## The picture

- Build the set piece that `brief.json` names, as the look bible describes
  it (`look.set_piece`). It has real depth: solids, surfaces, stacked
  layers, curves in space. Use phi 55 to 70 degrees for it.
- Compute every coordinate from the mathematics. A height that stands for a
  quantity is proportional to it (or to its logarithm, and then the caption
  says so).
- Formulas that the camera goes into lie in the floor plane at `z = 0`.
  Text that must stay readable in a tilted view goes through `self.caption`,
  `self.card`, `self.label` or `self.fixed`.
- Keep objects inside about 6.5 units of `self.S` in x and 3.6 in y for the
  top-down view, and under about 5 units high.
- Nothing that the viewer must read is smaller than 0.25 units high on
  screen. Labels do not touch each other. One formula card at a time.
- Do the beats in order, each with its seconds.

## Manim CE facts that cost a render if you forget them

1. `FadeOut(group)` removes the group, but a member that is ALSO a top-level
   scene mobject comes back. Add a mobject alone or in a group, not both.
2. `FadeIn`, `Write` and `Create` add their mobject on top of everything. To
   put a plate behind a mobject that arrives in the same `play`, `self.add`
   the plate first with opacity 0 and animate its opacity.
3. Never `Transform` a fixed-in-frame mobject into another one. `FadeOut`
   the old one and `FadeIn` a new `self.fixed(...)` one.
4. Mobjects with `set_shade_in_3d(True)` are depth-sorted. A mobject without
   it is drawn on top of all shaded ones.
5. `Surface(..., resolution=(u, v))`: keep `u * v` at 600 or less. Keep the
   act under about 1500 faces and 400 mobjects. No `always_redraw` of a
   surface or of a large group.
6. `MathTex` needs valid LaTeX (amsmath, amssymb). Use `\text{...}` for
   words inside a formula. Do not put Unicode mathematical symbols in `Text`.
7. `self.wait(0)` and `run_time=0` raise errors. Each wait is at least 0.1 s.
8. `VGroup` takes VMobjects only. Use `Group` for mixed content.
9. Angles of raw Manim calls are radians (`70 * DEGREES`). Angles of
   `self.cam` are degrees.

## How you work

1. Read `brief.json` and `fable_kit.py`.
2. Write `act_NN.py`.
3. Call `render_draft`. Correct errors until it renders and is on budget.
4. Call `extract_frames` with eight or more times over the whole act. `Read`
   each frame and look at it. Call `layout_report`: it lists text that
   overlaps, leaves the frame or is too small, as measured in the draft.
5. Correct what you see: an empty frame, text outside the frame, objects on
   top of each other, small text, a flat set piece, a wrong formula. Render
   again and look again.
6. Stop when the draft is clean and on budget. The pipeline then makes its
   own draft and checks it. If it refuses the act, you get the reason. If a
   reviewer finds defects in your frames, you get the notes; correct exactly
   those.

The quality bar: a viewer who knows no notation follows the act from the
captions and the camera, and a mathematician finds no false statement in it.
