# Substrate · The Eighth Expert

**[Watch the full movie](https://github.com/HarleyCoops/Math-To-Manim/releases/download/the-eighth-expert-film-2026-12-25/SubstrateTheEighthExpertJourney.mp4)** · [Read the experiment](https://github.com/HarleyCoops/Substrate/tree/main/08-intellect4-pi5/pi/results/2026-12-25-router-boundaries) · [Inspect the exact prompt](brief.txt) · [View the run record](manifest.json)

[![Camera views of expert routing across a shared prefix, the crossing and the same-GPU control](../assets/the-eighth-expert.gif)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/the-eighth-expert-film-2026-12-25/SubstrateTheEighthExpertJourney.mp4)

The H200 ranked expert 30 seventh, just below the six selected experts. The Pi gave the last place to expert 179, which the instrumented GPU ranked eighth. What made that possible?

This film follows one INTELLECT-4 replay, Single-04 / 01-C1-t04. The exchange at position 16, layer 16 happened before the Dakota sentence itself. The experiment compares routing on the shared prefix. It cannot establish a translation ability or a feature specific to Dakota.

## Watch by chapter

| Start | Question |
| --- | --- |
| 0:00 | Where did the devices disagree across 123 positions and 40 learned layers? |
| 0:24 | How does the router turn 256 scores into six choices? |
| 0:54 | Where do experts 100 and 179 tie along the interpolated segment? |
| 1:26 | Which of the 1,500 possible exchanges is closest at each decision? |
| 2:02 | How can the larger gap close first? |
| 2:40 | How well do three measures separate changed from unchanged sets? |
| 3:10 | What does the measured displacement add to the reconstruction? |
| 3:34 | What changed when two builds ran on the same H200? |

Chapter times are rounded to the nearest second from the rendered segments. See [frame review](review.md) for the measured duration and sampled frames.

## What the pipeline received

The [brief](brief.txt) contains the research report, controls, numerical checks, projected rows for the example, per-layer statistics and four complete 40 × 123 grids. They encode replacement counts, same-device disagreements, nearest-pair categories and the directional confusion matrix. Four files accompany the prompt, each identified by its SHA-256 digest.

- [geometry.csv](geometry.csv) has all 4,920 rows at the exported precision. Empty directional fields mark the final six positions where the second Pi capture was incomplete.
- [slice.json](slice.json) has the projected score functions for all 256 experts in the illustrated plane and the two displacement scales. The measured endpoints bound a reconstructed path within one layer.
- [metrics.py](metrics.py) reproduces the aggregate comparisons with Python's standard library.
- [distance.cu](distance.cu) records the GPU method. Repeating the sweep requires the original model tensors and captures, which remain private.

The kernel evaluated 7,380,000 pairs. The minimum-distance challenger ranked below seventh 252 times. The three descriptive AUCs were 0.736425 for score gap, 0.758187 for normalized sixth/seventh distance and 0.758290 for minimum distance. Only 117 positions supplied both inputs. Using both recovered 4,642 of 4,680 Pi sets. The same-device control changed 876 sets across builds, limiting attribution to hardware.

## Six automatic planning stages

The Mythos CLI used the Codex backend with GPT-6.3 Astra and the text act driver. Each planning call received the original prompt and prior stage data. The model chose the story, shots, visual design and act code. The harness ran draft checks, requested repairs, assembled one scene, rendered the acts and joined the film. The operator prepared the brief and verified the output. The earlier [The Sixth Expert](../the-sixth-expert/) used a separate operator-authored workflow.

| Stage | Original response | Validated result |
| --- | --- | --- |
| Intent | [Raw](01_intent.raw.txt) | [Audience and claim](01_intent.json) |
| Cartographer | [Raw](02_knowledge_map.raw.txt) | [46 concepts and 106 connections](02_knowledge_map.json) |
| Curriculum | [Raw](03_curriculum.raw.txt) | [Eight acts](03_curriculum.json) |
| Math director | [Raw](04_math_dossier.raw.txt) | [35 formulas](04_math_dossier.json) |
| Cinematographer | [Raw](05_shot_list.raw.txt) | [85 beats](05_shot_list.json) |
| Scene composer | [Raw](06_scene_spec.raw.txt) | [Scene specification](06_scene_spec.json) |

[Act replies and sources](acts/) · [Assembled Manim scene](mythos_scene.py) · [Static validation](validation.json) · [Origin check](check_origin.py)

The first opening render showed one fewer replacement than the CSV. A post-render check isolated the error at position 90, layer 28. We sent [the exact discrepancy](acts/act_01/review-feedback.txt) to the native Mythos act-repair function. The model corrected the row, added assertions for the totals and passed another draft render. We resumed the same run to render the corrected act and join it with the seven unchanged segments. Both the original and the corrected replies are preserved in [act one](acts/act_01/).

The first reply for act six supplied a file reference to a large working draft. The harness requested a repair. The second reply encoded sufficient statistics and reproduced all twelve reported AUC values. The accepted act-four mesh compresses heights. Across all 4,920 entries its maximum height error was 0.00211 scene units. The ranks, replacement counts and exchange flags were exact. No fallback acts were used.

## Verify or reproduce

From the Math-To-Manim repository root, after installing the project, run the following checks. The verifier compares the brief, attachment hashes, grids, six response pairs and accepted source of each act. It rebuilds the joined source in memory for a byte comparison. It makes no model calls. These are consistency checks on recorded evidence.

```bash
D=docs/showcase/the-eighth-expert
python "$D/metrics.py"
python "$D/check_origin.py"
```

To render the saved scene without new model calls, install Manim Community 0.20.1, FFmpeg, LaTeX and dvisvgm. The pipeline rendered the acts separately at 1080p30. The following renders the assembled scene in one pass.

```bash
python -m manim -qh --fps 30 "$D/mythos_scene.py" SubstrateTheEighthExpertJourney
```

To start a fresh automatic production, use a logged-in Codex CLI. This uses model quota and creates a new interpretation. The attachment directory below matches the paths in the original prompt. Run from the repository root.

```bash
D=docs/showcase/the-eighth-expert
INPUT=runs/inputs/boundary-automatic
mkdir -p "$INPUT"
cp "$D"/{brief.txt,geometry.csv,metrics.py,distance.cu,slice.json} "$INPUT/"
math-to-manim-mythos run --brief-file "$INPUT/brief.txt" \
  --command codex --model gpt-6.3-astra --fallbacks '' \
  --codegen acts --act-driver text --workers 2 --seconds 240 --acts 8 \
  --render -q h --fps 30 --render-timeout 5400 --timeout 1800 --codegen-timeout 2700
```

The production used [this repository revision](https://github.com/HarleyCoops/Math-To-Manim/tree/77910aabf684c38151e286f79343418382f44743). The published manifest uses relative paths. Local caches, user credentials and the original model inputs are excluded.
