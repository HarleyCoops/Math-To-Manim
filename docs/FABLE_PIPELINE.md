# The Fable pipeline

`src/fable` · `math-to-manim-fable` · model `claude-fable-5-2`

One prompt goes in, with the files you attach. One 3D Manim film comes out.
The film explains one mathematical result. The run folder also holds each
planning file, the code of each act, the reviews, a manifest and a trace.

```
prompt + attached files
 1 source reader   -> 01_claims.json   each claim: verified | announced | ours
 2 math director   -> 02_math.json + film_numbers.py ; the pipeline runs film_numbers.py -> numbers.json
 3 story editor    -> 03_story.json    acts -> beats, inside the budget
 4 art director    -> 04_look.json     the look bible: palette roles, type, camera, symbol colours
 5 act writers     -> acts/act_NN/act_NN.py   in parallel: write -> render_draft -> look -> correct
 6 reviews         -> reviews/*.json   art director on frames; math referee; honesty referee
 7 render          -> media/act_NN/... one Manim process for each act, then an ffmpeg join
 8 publisher       -> publish/         720p film, GIF, contact sheet, README.md
```

Each agent is a model session with tools. Each agent leaves files. Code
checks the files. This check is the *gate*. When the gate refuses a file, the
reason goes back into the same session and the agent corrects the file.


## Status (9 December 2026)

This pipeline is new. Read this before you use it.

- **Tested:** 289 unit tests, the kit's render tests, and a whole offline film (no model) with real Manim,
  fonts and LaTeX.
- **One live run on Claude Fable 5.2:** the abc statement, 4 acts, 98 seconds, 1080p. The plan, the four
  act writers, the art review of act 1, the final render and the publisher ran.
- **Not yet run live:** the math referee and the honesty referee, and the art review of more than one act.
  The account's usage limit stopped the live run before them. The pipeline now stops on a usage limit and
  `resume` continues the run.
- **Known limit:** the film of the first live run is plain. The story editor plans fewer and simpler shots
  than the six planning stages of the Mythos chain. For a feature film today, use `math-to-manim-mythos`.

## Limits you must know

- **The showrunner is code.** It is a state machine (`src/fable/showrunner.py`).
  It is not a model. It starts the agents, runs the gates, keeps the manifest,
  renders and publishes. It makes no creative choice.
- **The layout gate is advisory by default.** The pipeline measures text that
  overlaps, leaves the frame or is too small. By default it reports these
  problems and does not refuse the act. Use `--strict-layout` to refuse.
- **Nothing is uploaded. Nothing is pushed.** All files stay in the run
  folder on your machine. You copy `publish/` to a repository yourself.
- **A closed laptop lid can still stop a run.** The command asks the system
  to stay awake. It cannot stop the sleep that a closed lid starts. Keep the
  lid open. If the run stops, `resume` continues it.
- **The pipeline runs on Claude Fable models only.** Another model name is
  refused.
- **A gate finds only what code can measure.** The reviews are done by
  models. A review can miss a defect. The manifest and `publish/README.md`
  list the defects that the pipeline knows.

## Install and check

```powershell
# Windows PowerShell
pip install -e ".[fable]"
math-to-manim-fable preflight
math-to-manim-fable preflight --ping
```

```bash
# bash
pip install -e ".[fable]"
math-to-manim-fable preflight
math-to-manim-fable preflight --ping
```

The agents use the login of the `claude` command line (a subscription). They
do not use an API key. If `ANTHROPIC_API_KEY` is set, the pipeline ignores it
and the preflight shows a warning.

`preflight` prints one line for each check. `ok`: the check passed. `FAIL`: a
required check failed, and a run does not start. `warn`: a check failed that
is not required.

| Check | Required | What it looks for |
| --- | --- | --- |
| python | yes | Python 3.10 or newer |
| manim | yes | `python -m manim --version` answers |
| latex | yes | the `latex` command is on PATH |
| dvisvgm | no | the `dvisvgm` command is on PATH (Manim uses it for formulas) |
| ffmpeg, ffprobe | yes | both commands are on PATH |
| claude-agent-sdk | yes, not with `--offline` | the package is installed |
| claude CLI | yes, not with `--offline` | the `claude` command is on PATH |
| login folder | yes, not with `--offline` | the folder exists (only when `FABLE_CLAUDE_CONFIG_DIR` or `CLAUDE_CONFIG_DIR` is set) |
| ANTHROPIC_API_KEY | no | a warning when the variable is set |
| fonts | no | Pillow is installed and one mono font of the kit is found |
| disk | no | at least 2 GB are free for the runs folder |
| ping | yes, when asked | one small model call answers (`--ping` only) |

`preflight` calls no model, except with `--ping`.

## Run it

```powershell
# Windows PowerShell
# A film from a prompt file and two source files (1080p, 30 fps, at most 180 s and 6 acts)
math-to-manim-fable run --brief-file prompt.txt --attach paper.pdf Statement.lean

# The same, with a log file that shows the progress during the run
math-to-manim-fable run --brief-file prompt.txt | Tee-Object -FilePath run.log

# A short prompt on the command line
math-to-manim-fable run "Explain why derivatives are slopes" --seconds 90 --acts 4

# Where is the run? What failed?
math-to-manim-fable status 20261208-131500

# The run stopped (closed lid, expired login, time limit). Continue it.
math-to-manim-fable resume 20261208-131500

# A second login folder for the agent sessions
$env:FABLE_CLAUDE_CONFIG_DIR = "C:\Users\me\.claude-film"
```

```bash
# bash
math-to-manim-fable run --brief-file prompt.txt --attach paper.pdf Statement.lean
math-to-manim-fable run --brief-file prompt.txt | tee run.log
math-to-manim-fable run "Explain why derivatives are slopes" --seconds 90 --acts 4
math-to-manim-fable status 20261208-131500
math-to-manim-fable resume 20261208-131500
export FABLE_CLAUDE_CONFIG_DIR=~/.claude-film
```

`python -m fable` is the same command.

**The prompt.** The pipeline gets the prompt exactly as you give it. No step
rewrites it. Give the prompt as the first argument or with `--brief-file`.
Do not give both. `--brief-file` reads the file as UTF-8. A byte-order mark
at the start of the file is dropped. Put the prompt before `--attach`,
because `--attach` takes each word after it as a file.

**The attached files.** `--attach` names the source files: a paper, a Lean
file, notes. The command checks that each file exists. The showrunner copies
the files into `source/` in the run folder. The source reader reads them.

**What `run` does, in order.**

1. It runs the preflight. If a required check fails, the run does not start.
2. It asks the system to stay awake until the run ends.
3. It starts the showrunner. The showrunner prints one line for each step.
4. It prints the run folder, the film path and the status.

The exit code is 0 only when the status in the manifest is `completed`. It is
1 for each other status. It is 2 for a wrong command line.

### Commands

| Command | What it does |
| --- | --- |
| `run [PROMPT]` | makes a film from a prompt |
| `resume RUN` | continues a run that stopped |
| `status RUN` | prints the phases and the acts of a run from its manifest |
| `preflight [--ping]` | checks this machine |
| `export-traces RUN [--out FILE]` | writes the trace of a run as flat JSON lines |

`RUN` is a run id, a unique start of a run id, or the path of a run folder.

### Flags of `run`

| Flag | Meaning |
| --- | --- |
| `--brief-file FILE` | read the prompt from this UTF-8 file |
| `--attach FILE ...` | source files for the source reader |
| `--seconds N` | film budget in seconds (default 180) |
| `--acts N` | largest number of acts (default 6) |
| `--workers N` | acts written, reviewed and rendered at the same time (default 3) |
| `-q l\|m\|h\|k` | quality of the final render (default `h`) |
| `--fps N` | frame rate of the final render (default 30) |
| `--no-render` | do not make the final render |
| `--no-review` | do not run the reviews |
| `--no-publish` | do not make the `publish/` folder |
| `--until PHASE` | stop after this phase: `claims`, `math`, `story`, `look`, `acts`, `reviews`, `render`, `publish` |
| `--offline` | no model calls; scripted agents check the machinery |
| `--no-web` | the source reader gets no web tools |
| `--model M` | model of every agent (a Claude Fable model) |
| `--strict-layout` | layout problems refuse an act |

`resume` accepts `--workers`, `-q`, `--fps`, `--no-render`, `--no-review`,
`--no-publish`, `--until` and `--offline`.

A run that stops after `--until PHASE` has the status `stopped`, so its exit
code is 1.

`--offline` makes a small film with fixed scripts in place of the model. It
checks the gates, the kit, the renders, the join and the publisher. It still
needs Manim, LaTeX and ffmpeg. With `--offline`, a failed preflight check does
not stop the run.

### The status table

`status RUN` prints one line for each phase and one line for each act. The
first word of a line is its mark.

| Mark | Phase | Act |
| --- | --- | --- |
| `ok` | the phase is done | the act passed its gate |
| `FAIL` | the phase failed | the act did not pass |
| `warn` | the phase is running or was stopped | the act is a fallback act |
| `--` | the phase did not start or was skipped | not known yet |

## The showrunner and the gates

The showrunner runs the phases in this order:

```
claims -> math -> story -> look -> acts -> reviews -> render -> publish
```

For each agent the showrunner does the same four steps.

1. It opens a session for the agent: a charter, a work folder, a few tools.
2. It sends the task. The agent works with its tools and writes its files.
3. It runs the gate on the files. The gate is code.
4. If the gate refuses the files, it sends the reason into the same session.
   The agent keeps its context and corrects the files.

Step 4 happens at most `FABLE_MAX_REPAIRS` times (default 2). The pipeline
never reads the chat text of an agent for results. It reads the files.

If a planning agent (phases 1 to 4) still fails its gate, the phase fails and
the run stops with the status `failed`. The manifest holds the reason.
`resume` starts again at that phase.

### What an agent session can do

- It has the built-in file tools that its row in the table below names.
- It has the pipeline tools that its row names. No other MCP server is loaded.
- It does not load your user settings.
- It reads only inside its work folder and the folders that the pipeline
  gives it.
- It writes only the files that the pipeline names for it.
- Only the source reader has the web tools `WebSearch` and `WebFetch`.
  `--no-web` or `FABLE_WEB=0` takes them away.
- A tool call that is not allowed is refused. The session does not ask you.

## The agents


| Agent | Tools | Writes | Gate (code) |
| --- | --- | --- | --- |
| source reader | Read, Write, Edit, WebSearch, WebFetch | 01_claims.json | contract; every claim has a source; names kept |
| math director | Read, Write, Edit, run_numbers, check_latex | 02_math.json, film_numbers.py | film_numbers.py runs; values equal; LaTeX compiles |
| story editor | Read, Write, Edit | 03_story.json | budget; ids exist; captions at most 14 words |
| art director (bible) | Read, Write, Edit, font_probe, render_swatch | 04_look.json | contrast; fonts have the glyphs; swatch renders |
| act writer (one per act) | Read, Write, Edit, render_draft, extract_frames, layout_report | acts/act_NN/act_NN.py | contract; static checks; numbers and names; draft; duration; blank frames; layout |
| art director (review) | Read, Write | reviews/act_NN.art.json | contract |
| math referee | Read, Write, run_numbers | reviews/film.math.json | contract |
| honesty referee | Read, Write | reviews/film.honesty.json | contract |

"Contract" means: the file is valid JSON and fits its model in
`src/fable/contracts.py`. The charter of each agent is a Markdown file in
`src/fable/agents/`.

**1. Source reader.** It reads `prompt.txt` and each file in `source/`. It
writes the claims ledger. The ledger decides what the film may say. Each later
agent reads it.

**2. Math director.** It writes the formulas of the film, each in parts with
plain words (`02_math.json`). It writes `film_numbers.py`, which computes each
number of the film. The `run_numbers` tool runs `film_numbers.py`. The
`check_latex` tool compiles one formula.

**3. Story editor.** It cuts the film into acts and each act into beats. Each
beat has its seconds, what is on screen, and a caption. The gate checks the
story against the budget. It checks that each formula id, number id and claim
id exists. It checks that no caption has more than 14 words.

**4. Art director (bible).** It writes the look bible. The `font_probe` tool
tells which font families are installed and which characters a family cannot
show. The `render_swatch` tool renders a test card with the bible. The frames
are in `swatch/`.

**5. Act writers.** Each act has its own writer. `FABLE_WORKERS` writers work
at the same time. A writer sees its own act only. See "The acts and the kit".

**6. Reviewers.** The art director reviews the frames of one act. The math
referee and the honesty referee review the film. See "Reviews".

### The film budget

The budget is `--seconds` (default 180), `--acts` (default 6) and at most 8
beats in one act. Each act is 15 to 45 seconds. The kit uses 3.2 seconds of
each act: 2.0 seconds for the flight to the station and 1.2 seconds for the
clear-out. The planning agents are told the budget. The gate of the story
editor refuses a story that is over the budget. The gate allows a small
tolerance for the seconds and for the beats.

## The claims ledger and the status language

`01_claims.json` holds:

| Field | Meaning |
| --- | --- |
| `subject` | the result, in a few words |
| `one_line` | what the film explains, in one plain sentence |
| `status_line` | the sentence about the status of the result that the film must show |
| `attribution` | authors, title, date, URL and licence of the source |
| `names` | each proper name, spelled exactly as it must appear on screen |
| `claims` | the statements the film may make; each has an id, a text, a status, a source |

Each claim has one of three statuses.

| Status | Meaning | Words on screen |
| --- | --- | --- |
| `verified` | The source in hand proves it, or it is established mathematics with a citation. | The film can state it. |
| `announced` | Someone says so. No proof is public. | "announced", "stated". Never "proved" or "verified". |
| `ours` | An illustration, an analogy or a computation of this film. | The film does not present it as part of the source. |

A statement on screen is never stronger than its claim. The honesty referee
checks this rule.

**Names.** Code checks the names in each act. If the ledger has the name
"Alpöge" and an act shows "Alpoge", the act is refused.

`publish/README.md` shows the status line in bold, and each claim with its
status and its source.

## The numbers rule

No agent types a number of the film from memory. Code computes it.

1. The math director writes `film_numbers.py`. The file defines `NUMBERS`, a
   dictionary from an id to a value.
2. The pipeline runs `film_numbers.py` in a separate Python process. The asserts
   in the file run.
3. The pipeline stores the values as text in `numbers.json`.
4. Each number in `02_math.json` must be equal to its value in `numbers.json`.
5. An act puts a number on screen with `N("id")` or `self.num("id")`.
6. The act check refuses an act that has a run of five or more digits in a
   text, when no value in `numbers.json` contains this run.

`film_numbers.py` is checked before it runs. It may import only `math`,
`fractions`, `decimal`, `itertools`, `functools`, `statistics`, `sympy` and
`mpmath`. It may not open files, start processes or call `exec` or `eval`. A
value with more than 5000 digits is refused: store the number of digits.

Limit: the act check does not see a number with fewer than five digits. The
math referee reads the code of each act and its frames.

## The look bible

`04_look.json` is the one place where the look of the film is decided. An act
never invents a colour.

| Part | Content |
| --- | --- |
| `palette` | one colour for each role: `background`, `text`, `accent`, `accent2`, `good`, `warn`, `muted` |
| `typography` | `text_font`, `mono_font`, `headline_size`, `caption_size`, `label_size` |
| `camera` | `max_zoom`, `max_orbit_rate`, `move_seconds`, `max_phi` |
| `symbols` | a palette role for a LaTeX symbol; the symbol has this colour in each formula |
| `set_pieces` | for each act: how its set piece must look |
| `rules` | more rules in words |

The gate measures what code can measure: the contrast of the palette, and
that the fonts have a glyph for each character of the text on screen. Then it
renders the swatch.

The kit reads the bible. The colour constants of an act (`BG`, `INK`,
`ACCENT`, `ACCENT2`, `GOOD`, `WARN`, `MUTED`) are the palette roles. The
camera helpers of the kit keep inside the camera limits. The act check refuses
a hex colour in an act.

## The acts and the kit

The story is cut into acts. Each act is one small file with one function:

```python
from fable_kit import *

def act_03(self):
    self.headline("A tower of twos")
    ...
```

The kit (`src/fable/kit/fable_kit.py`) is a template. The pipeline copies it
into each act folder as `fable_kit.py`, with the plan, the look bible, the
numbers and the names of the run written into it. The kit owns what must be
the same in each act: one station for each act, the flight between stations,
the act clock, the headline, the caption, the formula card, the labels, and
the clear-out at the end of an act. So acts can be written, rendered and
corrected alone, and they still join into one continuous world.

**The tools of an act writer.**

| Tool | What it does |
| --- | --- |
| `Read` | reads the kit, `brief.json` and the frames |
| `Write`, `Edit` | writes `act_NN.py`; no other file |
| `render_draft` | checks the act and renders it alone as a small draft; returns the error or the duration |
| `extract_frames` | PNG frames of the latest draft at given times; the writer opens them with `Read` |
| `layout_report` | what the layout check measured in the latest draft |

The writer writes the act, renders it, looks at the frames and corrects it.

**The gate of an act.** After each turn of the writer, code checks the act:

1. The file contract: at top level only imports, `def act_NN(self)` and names
   that start with `aNN_`. Only the allowed imports. No file IO. No
   `self.clear()`.
2. Static checks: a LaTeX string with a backslash is a raw string. No change
   of `config`. No `self.camera.frame`. No `ShowCreation`. No
   `self.set_camera_orientation` (the kit owns the camera; the act uses
   `self.cam`). No hex colour.
3. The numbers check and the names check.
4. A fresh draft render.
5. The duration of the draft against the seconds of the act.
6. Blank frames: the act is refused when more than 0.6 of the sampled frames
   are blank.
7. The layout check.

**The layout check.** During a draft render the kit records the box of each
text on screen after each animation and each wait (`layout.json`). Code then
looks for
three problems: `overlap` (two texts on top of each other), `off_frame` (a
text that leaves the frame) and `too_small` (a text too small to read).

- `FABLE_LAYOUT_GATE=advisory` (the default): the problems go to the act
  writer and to the art review. They do not refuse the act.
- `FABLE_LAYOUT_GATE=strict` or `--strict-layout`: an `overlap` or an
  `off_frame` problem refuses the act.

Limit: the layout check measures text boxes only. It does not find a text
that a 3D object covers. The art director looks for that in the frames.

**An act that no writer can finish** becomes a fallback act. A fallback act
shows the headline and the captions of the act. It has no set piece. The
film is complete, and the manifest marks the act (`"fallback": true`).

## Reviews

A reviewer comes with a fresh context. It did not write what it reviews.
Each review is a file with a verdict and notes.

| Verdict | Meaning |
| --- | --- |
| `pass` | no defect |
| `fix` | a defect that the writer must correct |
| `block` | the act cannot be shown as it is |

A note names the act, the time, the severity (`low`, `medium`, `high`), the
problem and the exact fix.

- **Art review, one for each act.** The art director sees the frames of the
  act, the outline of the act and the look bible. It does not see the code.
  It writes `reviews/act_NN.art.json`.
- **Math referee, for the film.** It reads the dossier, `film_numbers.py`, the
  code of each act and the frames. It can run `film_numbers.py` again. It writes
  `reviews/film.math.json`.
- **Honesty referee, for the film.** It reads the ledger, the story, the code
  of each act and the frames. It writes `reviews/film.honesty.json`.

The notes of a review go back to the writer of the act. The writer corrects
the act, and the act goes through its gate again. If the gate refuses the
correction, the earlier version of the act is kept.

A review runs at most `FABLE_REVIEW_ROUNDS` times for one act (default 2).

### The decision rule after the last round

The showrunner decides. No agent decides.

| What is left after the last round | What the showrunner does |
| --- | --- |
| a `fix` | The act ships. The defect goes into `known_defects` in the manifest. |
| an art `block`, or an act that no writer could finish | The act becomes a fallback act: its title and its captions, no set piece. |
| a math `block` or an honesty `block` | The act is held back. The film shows one plain card in its place. The film never shows the blocked statement. |

`status RUN` and `publish/README.md` list the known defects.

`--no-review` skips the reviews.

## Render and publish

**Render.** The pipeline puts the kit and all acts into one file,
`fable_scene.py`. The file is self-contained. The pipeline renders each act
in its own Manim process, `FABLE_WORKERS` processes at a time. Then ffmpeg
joins the segments into one film, `<SceneName>.mp4` in the run folder. A
segment whose act, quality and frame rate did not change is not rendered
again.

`fable_scene.py` plays one act when the variable `FABLE_ACT` names it. So
you can render one act by hand.

```bash
# Render one act of a finished run by hand (bash)
FABLE_ACT=3 manim -qh --disable_caching runs/fable/<run>/fable_scene.py <SceneName>
```

```powershell
# The same in Windows PowerShell
$env:FABLE_ACT = "3"
manim -qh --disable_caching runs\fable\<run>\fable_scene.py <SceneName>
```

**Publish.** The publisher makes `publish/` in the run folder:

| File | Content |
| --- | --- |
| `film-720p.mp4` | the film at 720 lines, H.264, fast start |
| `film.gif` | 640 pixels wide, 12 frames per second: equal slices from the middle of each act, 30 seconds in total at most |
| `contact-sheet.jpg` | two frames from each act, each with its act number and its time |
| `README.md` | the title, the status line in bold, the claims with status and source, the attribution, the acts with their review verdicts, the computed numbers, the known defects, and how the film was made |

Each step is independent. If one step fails, the others still run, and the
manifest lists the problem. `README.md` has GitHub-safe math: it uses
`\mathrm`, not `\operatorname`.

The publisher uploads nothing. It needs the final film, so `--no-render`
also skips it.

## Resume

```
math-to-manim-fable resume <run id>
```

`resume` continues a run folder. It reads the prompt from `prompt.txt` in the
run folder. It does not do again the work that is on disk and still good.
These are the rules.

- A planning file that is on disk and passes its gate is not written again.
- An act that passed its checks is not written again
  (`acts/act_NN/state.json`).
- A rendered act with the same code, look, numbers, quality and frame rate is
  not rendered again.

Use `resume` after a closed lid, an expired login, a time limit or `Ctrl+C`.
You can give a different `-q`, `--fps` or `--workers`. You can give
`--no-render`, `--no-review`, `--no-publish` or `--until PHASE` again.

## Settings

A flag wins over its variable.

| Variable | Default | Flag | Meaning |
| --- | --- | --- | --- |
| `FABLE_MODEL` | `claude-fable-5-2` | `--model` | model of every agent; must be a Claude Fable model |
| `FABLE_CLAUDE_CONFIG_DIR` | `CLAUDE_CONFIG_DIR` | | login folder of the agent sessions |
| `FABLE_RUNS_DIR` | `runs/fable` | | where run folders are made |
| `FABLE_SECONDS` | 180 | `--seconds` | film budget in seconds |
| `FABLE_ACTS` | 6 | `--acts` | largest number of acts |
| `FABLE_WORKERS` | 3 | `--workers` | acts written, reviewed and rendered at the same time |
| `FABLE_FPS` | 30 | `--fps` | frame rate of the final render |
| `FABLE_QUALITY` | `h` | `-q` | quality of the final render: `l`, `m`, `h`, `k` |
| `FABLE_AGENT_TIMEOUT` | 1800 | | seconds for one planning agent |
| `FABLE_ACT_TIMEOUT` | 2700 | | seconds for one act writer |
| `FABLE_DRAFT_TIMEOUT` | 600 | | seconds for one draft render |
| `FABLE_RENDER_TIMEOUT` | 2400 | | seconds for one final act render |
| `FABLE_MAX_REPAIRS` | 2 | | times a refused file goes back to its agent |
| `FABLE_REVIEW_ROUNDS` | 2 | | review rounds for one act |
| `FABLE_LAYOUT_GATE` | `advisory` | `--strict-layout` | `strict`: layout problems refuse an act |
| `FABLE_WEB` | 1 | `--no-web` | `0`: the source reader has no web tools |
| `FABLE_EFFORT` | not set | | effort level of the agent sessions, when the installed SDK has this option |

## The run folder

```
runs/fable/<run_id>/
  manifest.json  prompt.txt  source/<attached files>
  01_claims.json 02_math.json film_numbers.py numbers.json 03_story.json 04_look.json
  swatch/                       the test card of the art director
  acts/plan.json
  acts/act_NN/  fable_kit.py draft.py act_NN.py brief.json draft_media/ draft_frames/
                layout.json state.json
  reviews/act_NN.art.json  reviews/film.math.json  reviews/film.honesty.json
  fable_scene.py                the kit and all acts in one self-contained file
  media/act_NN/...              the final segments
  <SceneName>.mp4               the film
  publish/                      film-720p.mp4 film.gif contact-sheet.jpg README.md
  trace/events.jsonl
```

`manifest.json` is the state of the run. Its main keys:

| Key | Content |
| --- | --- |
| `run_id`, `created`, `updated` | which run, and when |
| `status` | `running`, `completed`, `failed` or `stopped` |
| `outcome` | the result in one word |
| `model`, `runtime` | what ran the agents |
| `budget` | seconds, acts, frame rate, quality |
| `phases` | for each phase: status, seconds, the record of its agent, a detail |
| `acts` | for each act: number, title, seconds, `ok`, `fallback`, attempts, review verdict, defects |
| `film` | path, seconds, width, height, frame rate; `null` when there is no film |
| `known_defects` | each defect that the pipeline knows and did not remove |
| `cost_usd` | the cost that the runtime reports |

## Traces

`trace/events.jsonl` has one JSON line for each event of the run: each turn
of each agent, each tool call, and each decision of the pipeline. A line has
the keys `seq`, `ts`, `run_id`, `agent` and `event`, and then the fields of
the event.

Each field is cleaned before it is written. A long text is clipped. An image
is left out. The home folder becomes `~`. The user name is replaced. An
e-mail address becomes `<email>`. A key or a token becomes `<secret>`.

```
math-to-manim-fable export-traces <run id> --out traces.jsonl
```

`export-traces` writes one flat row for each event, with the columns
`run_id`, `seq`, `ts`, `agent`, `event`, `tool`, `seconds`, `turns`,
`cost_usd` and `payload`. The rows fit a dataset table. Without `--out` the
file is `trace/export.jsonl` in the run folder. The command writes a local
file. It uploads nothing. Read the file before you share it.

## How it differs from the Mythos chain

The Mythos chain (`src/mythos`, `docs/MYTHOS_PIPELINE.md`) and the Fable
pipeline are separate code. `src/fable` imports nothing from `src/mythos`.

| | Mythos chain | Fable pipeline |
| --- | --- | --- |
| Planning | six stages; each is one model call that returns one JSON object; no tools | four agents with tools; each writes files in a session |
| Gate | the scene spec is checked against the budget | each agent has a gate in code; a refusal goes back into the same session |
| Status of the result | the intent stage says what the film claims; a claim has no status | the claims ledger: `verified`, `announced`, `ours`; an honesty referee |
| Numbers | in the math dossier; no code computes them | computed by `film_numbers.py`, which the pipeline runs; the acts are checked |
| Look | a house palette, which the scene spec can change | a look bible for each film, checked by code and by a swatch render |
| Act coders | `render_draft`, `extract_frames` | the same, and `layout_report` with a layout record of each draft |
| Reviews | no reviewer agents; the harness checks each act | art review of each act from frames; math referee; honesty referee |
| After the film | a separate `gif` command; optional paper and Lean companions | a publish folder; no companions |
| Models | the Claude CLI and other backends; fallback models | Claude Fable models only, through the Claude Agent SDK |
| Default budget | 240 s, 8 acts, 12 beats in an act | 180 s, 6 acts, 8 beats in an act |
| Continue a run | `run --resume <run id>` | `resume <run id>` |
| Record | `acts/act_NN/session.jsonl` for each act | one cleaned `trace/events.jsonl` for the run, with an export command |
