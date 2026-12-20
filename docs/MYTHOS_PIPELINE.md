# The Mythos chain

`src/mythos` · `math-to-manim-mythos` · model `claude-opus-5-6` at effort `high`

One prompt goes in. One 3D Manim film comes out, with the six stage artifacts,
the scene source and a manifest. This page describes the chain as it is after
the December 2026 repair. The last section lists what was wrong before.

```
prompt
  │
  ├─ 1 intent            01_intent.json          what the film claims; budget; source text
  ├─ 2 cartographer      02_knowledge_map.json   what the viewer must know first
  ├─ 3 curriculum        03_curriculum.json      the acts
  ├─ 4 math-director     04_math_dossier.json    every formula, in parts, with plain words
  ├─ 5 cinematographer   05_shot_list.json       the shots of each act
  ├─ 6 scene-composer    06_scene_spec.json      acts → beats → objects (checked against the budget)
  │
  ├─ 7 act coders        acts/act_NN/act_NN.py   one coder for each act, in parallel:
  │                                              write → render_draft → extract_frames → look → correct
  ├─ 8 assemble + verify mythos_scene.py         kit + acts in one self-contained file; static checks
  ├─ 9 render            media/act_NN/…          one Manim process for each act, in parallel
  ├─ 10 join             <SceneName>.mp4         frame-exact ffmpeg join
  ├─ 11 film check       film_check/             one session watches the film; the coders of the
  │                                              acts with faults correct them, once
  └─ companions          paper.tex, Companion.lean   (optional, `--companions paper,lean`)
```

## Run it

```bash
# Preflight: login, Manim, TeX, ffmpeg
math-to-manim-mythos doctor --ping

# A film: 1080p, 30 fps, at most 8 minutes and 12 acts (the defaults)
math-to-manim-mythos run --brief-file prompt.txt --render -q h --fps 30

# The run stopped (closed laptop, expired login, time limit)? Continue it.
math-to-manim-mythos run --resume 20261208-131500-explain-this-lean-statement --render -q h --fps 30

# No model calls: checks the plumbing
math-to-manim-mythos run "Explain why derivatives are slopes" --offline
```

The chain uses the Claude CLI login (a subscription), not an API key. To use
a second login folder, set `CLAUDE_CONFIG_DIR` (or `M2M_CLAUDE_CONFIG_DIR` for
the agent sessions only).

## The six reasoning stages

Each stage is one `claude -p` call that returns one JSON object. The charter
of each stage is in `src/mythos/agents/mythos-*.md`.

**What a stage receives.** The charter, the film budget, the user prompt
(verbatim), every earlier artifact, and the artifact of the stage before it.
The Cinematic Charter (`src/mythos/charter.py`) is the system text.

**Tools.** Three stages check their own work in a session with tools
(`mythos.stage_agent`, logged in `stages/<stage>/session.jsonl`):

| Stage | Tool | What it does |
| --- | --- | --- |
| math-director | `compute` | runs a short Python calculation |
| math-director | `check_latex` | compiles the formulas |
| cinematographer, scene-composer | `render_still` | draws one picture of a 3D set piece with the film kit |

The scripts are screened and run without API credentials and with a time limit;
that is not a sandbox. If the session fails, or the backend has no agent
sessions, the stage is one text call.

The other stages have no tools: they are functions from a prompt to JSON. A text call runs
with `--tools "" --strict-mcp-config --setting-sources "" --disable-slash-commands
--no-session-persistence`: no built-in tools, no MCP servers, no skills, no
`CLAUDE.md`, no session file. The login stays in force. Set
`M2M_CLAUDE_ISOLATE=0` to switch this off for an old CLI.

**The film budget.** `--seconds` (default 480) and `--acts` (default 12), and
at most 12 beats in an act. Each stage is told the budget. The harness checks
the scene spec against it: a spec that is over the budget goes back to the
scene composer once, with the reason. If the second spec is still over, the
film is made and `manifest["budget_warning"]` says so.

**Degenerate output.** A stage that returns an empty or tiny artifact is run
once more; a second failure stops the run (and `--resume` continues it).

## The act coders (codegen)

The scene spec is cut into acts (`mythos.acts.plan_film`). Each act is one
small file with one function:

```python
from mythos_kit import *

def act_03(self):
    self.headline("A tower of twos")
    ...
```

The fixed runtime is `src/mythos/film_kit.py`. It owns what must be the same
in every act: one station for each act (18 units apart), the flight between
stations (one `move_camera`), the act clock, headline, caption and formula
card, the Lean source grid, and the clean hand-over at the end of an act. So
acts can be written, rendered and repaired alone and still join into one
continuous world.

**Tool calling.** With the Claude CLI backend and `claude-agent-sdk`
installed (`pip install -e ".[studio]"`), each act has its own agent session
(`mythos.act_agent`) with six tools:

| Tool | What it does |
| --- | --- |
| `Read` | reads the kit and the dossier files; limited to the act folder |
| `Write`, `Edit` | writes `act_NN.py`; no other file |
| `render_draft` | renders the act alone at 854x480, 15 fps; returns the error tail or the duration |
| `extract_frames` | pictures of the latest draft at given times |
| `full_still` | one 1920x1080 picture of the act at a given time |

The agent writes the act, renders it, looks at the frames and corrects it.
User settings, skills and other MCP servers are not loaded. Each tool call is
logged in `acts/act_NN/session.jsonl`.

**The harness is the gate.** After each agent turn `verify_act` checks the
act itself: the file contract (only `act_NN` and `aNN_` names at top level,
allowed imports, no file IO), the static scene and LaTeX checks, a fresh
draft render, the duration against the budget of the act, and that the frames
are not empty. An act does not pass until its coder has looked at frames of
its last version. A rejection goes back into the same session.

**Other backends.** `--act-driver text` (and the codex and fugu backends)
use one text call for each act; the harness renders the draft and sends
act-only repairs.

**An act that no coder can finish** becomes a fallback act: its headline and
captions, no set piece. The film is complete and the manifest marks the act
(`"fallback": true`). The rejected code stays in `act_NN.rejected.py`. A
fallback act is a stand-in: `--resume` tries the act again.

**A backend that is down is not a hard act.** When the account reaches its
usage limit ("You've hit your 5-hour limit"), when the login fails, or when
no model call returns anything for an act, no fallback act is written. The
run stops, the manifest records the reason and the resume command
(`manifest["stopped"]`), the CLI exits with code 3, and `--resume` continues
after the reset. Finished stages and acts are kept. A usage limit is not
retried on the fallback models: they are on the same login.

## The film check

After the join, one session (`mythos.film_check`, charter
`mythos-film-checker.md`) watches the film with the tool `look`. It goes
through the `acceptance` list of the scene spec and names each visible fault
with its act and time. The faults go back to a coder of that act; the changed
acts are rendered again, the film is joined again and watched once more. A
correction that fails leaves the first film in place. The result is in
`manifest["film_check"]`: `passed`, `faults_left` or `not_finished`.

## Render and join

The assembled `mythos_scene.py` plays one act when `M2M_ACT` names it. The
harness renders each act in its own process (`--workers` at a time), then
joins the segments with ffmpeg and removes the four set-up frames of each
segment. A failed act render repairs that act only; unchanged acts are not
rendered again.

```bash
# Render one act of a finished run by hand
M2M_ACT=3 manim -qh --disable_caching runs/mythos/<run>/mythos_scene.py <SceneName>
```

## Resume

`run --resume <run id>` continues a run directory:

- a stage whose artifact is on disk and healthy is not run again;
- an act that passed its checks is not written again (`acts/act_NN/state.json`);
  a fallback act is written again;
- a rendered act with the same code, quality and frame rate is not rendered again.

## Settings

| Variable | Default | Meaning |
| --- | --- | --- |
| `M2M_MODEL` | `claude-opus-5-6` | model of every stage, act coder and the film check (`claude-fable-5-2` still works) |
| `M2M_EFFORT` | `high` | effort of every Claude call; empty: the CLI's default |
| `M2M_MODEL_FALLBACKS` | `claude-opus-5-5,claude-sonnet-5-5` | tried in order when the model fails; `''` disables |
| `M2M_TIMEOUT` | 900 | seconds for one stage call |
| `M2M_CODEGEN_TIMEOUT` | 2400 | seconds for one act coder |
| `M2M_RENDER_TIMEOUT` | 1800 | seconds for one act render |
| `M2M_WORKERS` | 3 | acts written and rendered at the same time |
| `M2M_FILM_SECONDS`, `M2M_FILM_ACTS` | 240, 8 | the film budget |
| `M2M_CLAUDE_CONFIG_DIR` | unset | login folder of the agent sessions |
| `M2M_CLAUDE_ISOLATE` | 1 | `0`: stage calls are not isolated |

`--codegen single` selects the old one-call codegen.

## What was wrong before (December 2026)

Two runs of long prompts failed in a row. The inspection found these defects:

| Defect | Evidence | Repair |
| --- | --- | --- |
| A stage received only the artifact of the stage before it. The user's source text reached stage 1 only. | A scene spec that said "No math dossier, act list or intent brief reached this stage". | Each stage receives the prompt and all earlier artifacts. |
| No length limit. | Specs of 221 beats / 726 s and 279 beats / 775 s. | The film budget, told to each stage and checked. |
| Codegen was one call for the whole film, with the whole dossier (about 370 KB) and the time limit of a small stage. | `TimeoutExpired` after 900 s. | One coder for each act, in parallel, with its own time limit. |
| The coder had no tools. It could not run its code or see a frame. | The first look at any frame was after the full render. | Agent sessions with `render_draft` and `extract_frames`. |
| Repair asked for the whole file again. | A 90 KB file for each attempt. | Repair of one act. |
| Render was one process with one time limit. | `render_timed_out` on a 775 s film. | One process for each act, then a join. |
| A stopped run could not continue. | An hour of stage work was lost at codegen. | `--resume`. |
| `claude -p` ran as a full Claude Code session. | 25,629 input tokens for a one-word reply; 2,557 with isolation. | Stage calls are isolated. |
| Stale fallback models. | `claude-opus-4-8`, `claude-sonnet-5`. | `claude-opus-5-5`, `claude-sonnet-5-5`. |
