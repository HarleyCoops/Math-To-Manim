# What the Exponential Forgets

## Baseline

The six planners used the [December 12 family 382 catalogue](https://github.com/openai/math/blob/0a7d702ba75db81ba09de7600adeefcd637588c1/CONTENTS.md#family-382).
The film presents consequences conditionally. All seven theorem declarations
in the four Lean files supplied to the run contain proof placeholders.

The single-scene prompt prescribed 70–100 seconds. The film planner selected
239 seconds under a 240-second budget. There are seven acts and 77 planned
shots. These are planning figures. The previous film used a different brief,
so the runtime difference cannot measure a model effect.

## First inspection cycle

Run `20261212-220711-bfa9c6` stopped at the repair limit on act 6.
The counts below cover that first attempt only.

| Act | Planned seconds | Drafts | Outcome |
| --- | ---: | ---: | --- |
| A shared equation | 27 | 3 | Passed |
| Count inputs and exponentials | 31 | 2 | Passed |
| Two numbers supply the answer | 36 | 4 | Passed |
| Geometric cost | 30 | 1 | Passed |
| Winding | 41 | 3 | Passed |
| Eight papers | 43 | 4 | Rejected |
| Statement and proof | 31 | 2 | Passed |

The SDK recorded 6 planning, 19 coding and 19 inspection sessions.
Coding accounted for 19,775,915 input tokens, including 18,277,632 cached.
These totals include repeated context and tool turns. They do not measure cost.
Each inspection had six images plus source. A pass gives limited evidence
about the intervals between images.

## Proposed 6.3 experiment

Keep the six planning artifacts, kit, model, renderer and timing fixed.
Use acts 3, 5 and 6 for a paired comparison. Preserve the original branch
as the control. Change one part of the process per trial.

1. **Repair a beat in context.** Give the coder a persistent act thread,
   the rejected frames, and a cumulative list of previously fixed defects.
   Return a patch limited to the affected beats. Keep the inspector independent.
   Compare total input, uncached input, wall time, retries and regressions.
2. **Inspect the camera move.** Record projected bounds for named objects,
   including caption exclusion zones. Sample the closest approach during each
   orbit. Send adjacent frames to the reviewer along with the stills. Replay
   the five overlapping arrays at 8.74 s in act 5, then check whether the blue
   letter clears the caption throughout 18.75–20.14 s. Flag intentional
   occlusion for review instead of rejecting every intersection.
3. **Make the mathematics drive continuity.** Carry the same ordered eight
   manuscript lights across acts, with stable identities and brightness
   rules. In act 6, compare the previous orbit against a second camera path
   that keeps the input disk separate from the output markers. Check all
   eight lights at 33.61 s and the boundary through 40.8 s. Extend the shared
   state to type sizes and formula placement at every cut.

Randomize the A/B order of short clips. Have reviewers identify the active
manuscript, explain which points are inputs and distinguish a conjectural
consequence from a verified proof. Record answers before asking for a visual
preference. Keep the variant only if comprehension and legibility hold up,
recorded defects decline, and review of continuous motion finds no new errors.
No training or RL is needed for the comparison.
