# Agent guide

Math-To-Manim's primary product is the Astra-native Codex SDK chain in `src/astra/`.
The user's September 24, 2026 direction supersedes the former multi-provider
homepage and requirement to preserve its featured GIF block. Keep the star
chart and older showcase files; feature new verified films on the homepage from
any pipeline (Astra, Mythos or another provider). The user corrected this on
September 25, 2026: the homepage is not limited to Astra films.

## Architecture

- `src/astra/cli.py`: primary `math-to-manim`, `m2m`, `math-to-manim-astra` commands.
- `src/astra/pipeline.py`: brief -> mathematics -> storyboard -> scene -> render,
  with advisory Jev reviews by default; strict gates are explicitly opt-in.
- `src/astra/bridge.mjs`: official Codex SDK, GPT-6 Astra, cached ChatGPT login.
- `src/astra/prompts.py`: specialist and evaluator charters.
- `src/astra/rendering.py`: static source checks, local Manim and frame extraction.
- `docs/JEV.md`, `docs/ASTRA_PIPELINE.md`: evaluation and architecture contracts.
- `src/mythos/`, `src/sol/`, `src/grok/`, `src/glm/`, `src/mimo/`: compatibility pipelines, accessed
  by explicit provider commands; do not route Astra through their orchestration.
- `scripts/operate_mythos_chain.py`: runs the Mythos chain with a session as the
  model backend; the harness validates every reply (see
  `docs/showcase/every-orbit-great-circle/`).

## Working rules

1. Use Codex login, never an API-key fallback, for the Astra chain. Remove API
   credentials from model and renderer child environments; never print secrets.
2. Authors and evidence auditors use `gpt-6.3-astra`. Real TypeSafe Jev uses
   `jev-1.13.0` through typesafe-sdk with TYPESAFE_API_KEY. Never substitute
   Astra for Jev or claim that Jev sees images; it receives text observations.
3. Keep failed attempts, review feedback and actual render evidence in
   `runs/astra/`. Do not claim success without a completed manifest and MP4.
4. Use `move_camera` and `set_camera_orientation` for ThreeDScene cameras.
5. Jev approval is scoped to evidence. Stills do not prove continuous motion.
6. The user's later instruction removes Jev blockers to control costs. Default
   reviews are advisory, without Jev-triggered retries or investigations. Use
   render-existing for saved scenes with zero model calls. Preserve old verdicts
   and label such output not_reviewed, never Jev-approved. Gated mode is opt-in.
7. Local Manim execution is not an OS/container sandbox. Do not describe static
   source screening as a complete security boundary.
8. Test offline with `python -m pytest`. Live model/render runs need explicit
   task authorization; the current full-film request provides it.
9. Do not modify `archive/` or `legacy/`. Preserve other providers' implementation
   boundaries and their existing explicit commands.

## Projection review

Code review of a change is the loop in `docs/PROJECTIONS_REVIEW.md`. Project
the change, revise from that picture and from the review findings, then
project the revision. Stop when `scripts/projection_review_loop.py` reports
the pass clean. `film-pipelines` is the picture of the provider silos. Pass
`--trust` for it only after reading its extractor: the extractor parses
source with `ast` and does not import this repository.

## Verification

```bash
npm ci
pip install -e ".[dev,render]"
python -m pytest
math-to-manim doctor
math-to-manim run "Explain a new mathematical idea" -q h
```

## Agent skills

The engineering skills read their configuration from `docs/agents/`:

- `docs/agents/issue-tracker.md`: issues live in Linear, team `WAR` (Warreandvavasour), project `Math-To-Manim Upgrade`.
- `docs/agents/triage-labels.md`: the five triage labels (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`).
- `docs/agents/domain.md`: single-context layout. Read `CONTEXT.md` and `docs/adr/` at the repo root when they exist.
