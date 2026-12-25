# The Sixth Expert

## Related production

This is the operator-authored film. For the automatic six-stage run from the research brief, see [The Eighth Expert](../the-eighth-expert/).

**[Play the film · 3 min 37.2 s · 1280 × 720 · 30 fps](../assets/the-sixth-expert.mp4)** · [Substrate results and decision table](https://github.com/HarleyCoops/Substrate/tree/main/08-intellect4-pi5/pi/results/2026-12-25-router-boundaries) · [Render the scene](mythos_scene.py)

[![The route field and the score surfaces of experts 100 and 179](../assets/the-sixth-expert.gif)](../assets/the-sixth-expert.mp4)

At one position in a Dakota translation trial, the Raspberry Pi 5 and H200 kept five of the same routed experts. The sixth seat went to 100 on the GPU and 179 on the Pi. On the instrumented GPU, 179 ranked eighth. How did it get past seventh?

## Inside the film

| Start | Act | What to watch |
| --- | --- | --- |
| 0:00 | The field | Each ridge follows one layer through 123 shared positions. Height counts expert replacements. |
| 0:26 | Six seats | The selected set at position 16, layer 16 loses 100 and gains 179. |
| 0:47 | The score | A dot product passes through square root of softplus. Bias shifts the selection score. |
| 1:11 | The normal | The gradient difference determines how fast a pair can close its gap. Each challenger takes its own direction. |
| 1:44 | The crossing | The input displacement and the local normal span a plane. The camera flies over a tie curve. Look for the crossing at 2:16. |
| 2:28 | Every pair | A sweep over 7,380,000 pairs identifies a challenger below seventh on 252 decisions. The two distance curves nearly coincide. |
| 3:02 | Direction and control | Using both inputs recovers 4,642 of 4,680 Pi sets. The same GPU changes 876 sets across two builds. |

The plane in act five uses independent axis scales. Its coordinates follow the negative unit normal at the H200 input and the orthogonal remainder of the measured displacement. Each of the 256 projected rows has an intercept, two slopes and the selection bias. The film applies the nonlinear response before adding that bias. It solves for equality by bisection. At **t = 0.387952**, five other scores remain above the tie between 100 and 179.

The endpoints are measured and the line between them is interpolated. This example was chosen after inspecting the trace. The full ranking uses 4,920 decisions. A second Pi capture ended during position 118, leaving 117 complete positions for the directional check. This is one inference prefix with frozen weights. Different builds on the same hardware also changed routing.

## Six stages, one scene

The [operator harness](../../../scripts/operate_mythos_chain.py) ran the Mythos workflow with a Codex session answering each stage. Each response was validated before handoff. The six planning artifacts lead into code generation, static checks and a single Manim Community render on the Pi.

| Stage | Artifact | Contribution |
| --- | --- | --- |
| 1 | [Intent](01_intent.json) | Question, audience and scope |
| 2 | [Knowledge map](02_knowledge_map.json) | Dependencies from routing to local geometry |
| 3 | [Curriculum](03_curriculum.json) | Seven teaching acts |
| 4 | [Math dossier](04_math_dossier.json) | Equations, addressable terms and checks |
| 5 | [Shot list](05_shot_list.json) | 47 planned beats and camera movements |
| 6 | [Scene specification](06_scene_spec.json) | World coordinates, surfaces and animation plan |

[Original brief](prompt.txt) · [Manifest](manifest.json) · [Validation](validation.json) · [Frame review](08_review.json)

The brief includes the earlier short film’s notes and the checksum of the original CSV. The published Substrate export extends that table with the build and set-recovery flags and uses LF line endings. The final scene adjusts pacing and camera angles after preview. The planned durations in the shot list are estimates.

## Reproduce

In this directory, use Manim Community 0.20.1, NumPy, LaTeX, dvisvgm and the P052, Nimbus Sans and DejaVu Sans Mono fonts. The scene embeds the plotted measurements. It needs no model checkpoint, private traces, API credentials or network connection.

```bash
python verify.py
python -m manim -qm mythos_scene.py TheSixthExpertJourney
```

To compare each plotted row with the public export, run `python verify.py /path/to/geometry.csv`. This standard-library check also verifies the source hash, formula parts, endpoints and five higher scores at the crossing. It independently evaluates 101 points on the segment. These checks cannot regenerate the original inference.
