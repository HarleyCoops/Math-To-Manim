# Agent guide

Math-To-Manim turns mathematical briefs into verified Manim films through
independent provider pipelines. Run the pipeline the user requests; do not
substitute another pipeline, model, or hand-authored approximation. A retained
run takes precedence over starting over. Open
`.agents/skills/render-math-film/SKILL.md` for film execution, recovery and delivery.

## Route by task

- `math-to-manim`, `m2m`, and `math-to-manim-astra` are Astra aliases
  (`src/astra/cli.py`); `src/astra/bridge.mjs` uses the pinned official Codex SDK.
  See `docs/ASTRA_PIPELINE.md` and `docs/JEV.md`.
- Mythos and Fable are separate pipelines: `math-to-manim-mythos` and
  `math-to-manim-fable`; see `docs/MYTHOS_PIPELINE.md` and
  `docs/FABLE_PIPELINE.md`. The six Mythos roles in `.codex/agents/` and the
  operator harness are existing resources, not replacement pipelines.
- Other provider entry points are declared in `pyproject.toml`. Read their own
  CLI and runbook when requested. Preserve their implementation boundaries.
- Ask one question only if the requested provider or run cannot be resolved
  from the task and existing evidence. Do not silently choose the default alias.

## Durable rules

1. Use the cached ChatGPT/Codex login for Astra, never an OpenAI API-key
   fallback. Keep API credentials out of model and renderer child environments;
   never print secrets. Respect the requested provider/model; preserve its
   native authentication and explicit fallback policy. Never silently switch.
2. Astra 6.3 authors and independent Astra audits are separate from real
   TypeSafe Jev (`jev-1.13.0`, typesafe-sdk, `TYPESAFE_API_KEY`). Jev sees text
   observations, not images. Default Jev review is advisory, without
   Jev-triggered retries or investigations; gated mode is opt-in. Off means
   Astra-only review. Render-existing uses zero model/API calls, preserves old
   verdicts and labels the new output `not_reviewed`.
3. Live model calls, paid jobs and render execution require task authorization.
   Use existing commands and reuse checkpoints. Local Manim execution is not
   an OS/container sandbox; AST screening is not a complete security boundary.
4. Preserve the run manifest, input brief, stage artifacts, source, attempts,
   review records and actual render evidence. Do not claim a completed film
   without the complete playable MP4. Sampled stills do not certify motion.
5. Use `move_camera` and `set_camera_orientation` for ThreeDScene cameras.
   Preserve `archive/` and `legacy/`. Keep the star chart and older showcase
   files; the homepage may feature new verified films from any pipeline.

## Code changes and verification

Use the applicable local environment and existing test commands;
`python -m pytest` is the offline regression suite. Astra source setup:
`npm ci` and `python -m pip install -e ".[dev,render]"` (when needed);
`math-to-manim doctor` checks the configured runtime.

Code review follows `docs/PROJECTIONS_REVIEW.md`: project the change, revise from
the review and rerun until `scripts/projection_review_loop.py` reports clean.
`film-pipelines` maps provider silos. Pass `--trust` only after reading its
extractor; it parses source using AST rather than importing this repository.
A projection is not render evidence.

For engineering skills, use the issue tracker (Linear team WAR,
Math-To-Manim Upgrade), triage labels and domain instructions in `docs/agents/`.
Consult relevant `CONTEXT.md` and ADRs when present.
