# Render review · The Eighth Expert

The CLI used the complete [brief](brief.txt) and the Codex backend. The run includes [the scene assembled by the harness](mythos_scene.py), [per-act replies](acts/), [validation](validation.json) and the [run record](manifest.json).

## Production checks

- We compared each of the six raw planning replies to its parsed artifact. We extracted each accepted act from its model reply using the repository parser and compared it with the corresponding Python file. We checked the scene assembled from those files against the renderer source.
- The first opening render showed 1,237 replacements. The original [reply](acts/act_01/text_1.raw.txt) omitted a replacement in its copy of the grid at position 90, layer 28. After [numerical review](acts/act_01/review-feedback.txt), the harness's `ActBuilder.repair_act` requested a corrected act. The [repair reply](acts/act_01/repair_1798218596.raw.txt) restored that entry and added checks for the totals. The accepted opening matches every grid cell. The CLI resumed the run with this repair and reused the seven other segments. The earlier render entry in the manifest is retained as history.
- In act four we decoded and compared both ranks, the replacement counts and the observed exchange flags against all 4,920 CSV rows. We measured a maximum absolute difference of 0.00211 scene units in the compact height representation relative to the full-precision distances.
- In act six the first reply returned a file reference. The automatic retry supplied [inline code](acts/act_06/text_2.raw.txt) and sufficient statistics. We independently checked all 12 AUCs to six decimal places and all replacement counts.
- In act seven we checked the 256 projected gate rows, observed and reconstructed changes, and full-set recovery for every paired decision. In act eight we checked every same-device disagreement flag and replacement count.
- The production uses the text driver, which calls a model for each act and checks a draft through the harness. No caption-only fallback acts appear in the finished film.

## Visual review

The [contact sheet](frames.jpg) samples the finished movie at four times in each act. The opening flies above a field of layer-by-position counts. The next acts visit a bank of 256 scores, a two-surface crossing and an all-pairs search. Later acts follow gap closure, ranking, direction and the same-device comparison.

The headline and formula views briefly return to a frontal or overhead camera. The score surface axes are scaled independently. The camera and height exaggerate small differences for readability. The white seam marks pairwise equality in the illustrated plane. The straight path between the two measured inputs is a reconstruction. The visual inspection covers sampled frames only.

## Delivery

The 1920 × 1080 H.264 film runs 238.37 seconds at 30 frames per second. The joined movie decoded through all 7,151 expected frames. The [SHA-256 checksum](film.sha256) identifies the release MP4.
