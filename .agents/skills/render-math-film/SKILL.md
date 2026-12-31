---
name: render-math-film
description: Run, resume, or verify an actual Math-To-Manim film with the requested provider pipeline; use for delivery of rendered MP4s, not general code changes.
---

# Render a math film

## 1. Identify and preflight

Read the task, exact brief/source files, provider/model, target quality, and any
existing run ID. Inspect its manifest and checkpoints first. Use the existing
virtual environment and checkout, or report the actual missing prerequisite.
Record the revision, command, inputs and provider/model. Do not rewrite the
brief or downgrade scope, substitute providers, or start a fresh run just
because a checkpoint is available. Live calls, paid work, and render execution
must be in scope of the user's task.

`pyproject.toml` defines installed entry points. Check the requested CLI's
`--help` and relevant runbook; the following are existing command examples,
not authorization to launch them:

| Pipeline | Read | Preflight (no model ping) | New film | Continue same run |
|---|---|---|---|---|
| Astra | `docs/ASTRA_PIPELINE.md` | `math-to-manim doctor` (specify `--review-mode off` only if that is the chosen mode) | `math-to-manim-astra run --brief-file brief.txt -q h` | `math-to-manim resume runs/astra/RUN_ID` |
| Mythos | `docs/MYTHOS_PIPELINE.md` | `math-to-manim-mythos doctor` | `math-to-manim-mythos run --brief-file brief.txt --render --fallbacks "" -q h` | `math-to-manim-mythos run --resume RUN_ID --render --fallbacks "" -q h` |
| Fable | `docs/FABLE_PIPELINE.md` | `math-to-manim-fable preflight` | `math-to-manim-fable run --brief-file brief.txt --attach paper.pdf` (if source exists) | `math-to-manim-fable status RUN_ID`, then `math-to-manim-fable resume RUN_ID` |

Replace sample paths/quality with the actual task values. For Mythos resume,
match the original profile, model, backend, quality and other applicable run
options; read the persisted stop/resume instruction. Only enable Mythos fallback
models or Astra `--fallback-to-6-2` when requested/authorized. Do not invoke
`--ping` for routine checks. Fable uses its own Claude CLI subscription login;
Astra uses Codex login, never OpenAI keys. For other provider silos, consult their
existing CLI rather than guessing flags.

## 2. Execute or recover

- Astra: reuse approved plans, act sources and matching segments on resume.
  With a saved candidate and explicit render-only intent,
  `math-to-manim render-existing RUN_DIR --candidate FILE -q m` uses no model
  calls and records a new `not_reviewed` result, not approval from earlier runs.
- Mythos: when a session operator is the requested backend, use
  `python scripts/operate_mythos_chain.py STAGES`. Store the exact brief in
  `STAGES/prompt.txt`; answer each `NEXT_PROMPT.txt` in its named artifact
  and repeat, preserving earlier validated replies. Add `--render -q h`
  when authorized; see the actual example under
  `docs/showcase/every-orbit-great-circle/`. Never override a rejected stage
  or present an unrelated direct render as a chain result.
- Fable: resume through its showrunner rather than rerunning finished acts;
  inspect phase/review status and actual `publish/` output. Local publish
  packaging is not remote upload.
- Preserve logs, failed attempts and partial artifacts. If login, rate limit,
  dependency or render failures stop work, report the exact error, retained run
  and resume command. Do not claim output exists on the basis of code or
  a smoke test. No replacement clips, mock films or placeholder scenes.
- A user-requested change to the original mathematical brief is a new task/run;
  do not change the accepted plan in-place without recording the change.

## 3. Verify what actually rendered

Check the terminal manifest/outcome, original brief, stage artifacts, real
provider/model, review mode and actual generated source. Run the appropriate
film-specific mathematical assertions (if present) and independently verify
the central identities, assumptions, domains, and displayed numbers. Distinguish
a proved statement, an illustrative example, and an unverified claim.

For the final movie (replace FILE), run:
```bash
ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames:format=duration,size -of json FILE.mp4
ffmpeg -v error -xerror -i FILE.mp4 -map 0:v:0 -f null -
```

Check actual duration, resolution and frame count against the manifest and
act joins. Extract actual frames at opening, key equations/visuals, each join
(on both sides), and ending into screenshots/contact sheet. Inspect readable
labels, clipping, overlap, correct formulas, camera continuity and transitions;
watch the motion around suspect segments. Sampled stills cannot establish
continuous motion. Don't label Jev as image review or claim an audit that
didn't happen. If useful, ask the read-only `film-evidence-verifier` agent to
independently inspect the same saved run (not rerender or launch a model in it).

Return the original source, playable whole MP4, contact sheet/screenshots,
run ID/manifest, exact checks plus known defects and limits. Include SHA-256
of the delivered MP4 and corresponding source/manifest where practical.
Use the existing showcase/publish conventions only after authorization to
publish; preserve prior assets. Clearly label partial/unreviewed work as such.
