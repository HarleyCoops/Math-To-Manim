# Astra-native animation pipeline

The [Astra bundle pathway](ASTRA_BUNDLE.md) distributes the wheel, source
package, locked Codex runtime manifests and a completed film with its evidence.
`math-to-manim setup` installs the pinned runtime in a user-writable cache;
`math-to-manim login` opens Codex ChatGPT authentication. Installed packages
write `runs/astra/` in the working directory and work outside a source checkout.
An existing source install continues to use its matching `node_modules` runtime.

## Act-by-act production

The CLI, SDK request and MCP animation tool default to `production=film`.
The six planner prompts, cinematic charter and act-coder instructions are
copied from Mythos. Codex receives the same budget, original brief, prior
artifacts and retry text. Each planner returns one JSON object directly.
Web search is disabled for the six planners. The Astra implementation keeps
its own runtime, SDK, model selection and evidence ledger.

To give both pipelines the same paper excerpt, pass the same UTF-8 brief file.
The Codex command renders by default. Use the project environment to select
the installed Astra entry point.

```bash
.venv/bin/math-to-manim-astra run --brief-file brief.txt -q h --review-mode off
```

| Planner | Output |
| --- | --- |
| Intent | Audience, central claim, scope and duration |
| Cartographer | Prerequisite graph and teaching order |
| Curriculum | Act structure, pacing and payoff |
| Math director | Formula parts, symbols, numerical values |
| Cinematographer | Shot list, camera movement and captions |
| Scene composer | Resolved beats and objects for each act |

```bash
math-to-manim run "Explain the geometry of the Hopf fibration in 3D" -q h --review-mode off
math-to-manim resume runs/astra/RUN_ID
```

The default planning budget is 240 seconds and eight acts. Change the limits
with `--seconds` and `--acts`. They are budgets, not playback targets.
The dossier passes forward in full. Three workers by default (`--workers`)
code independent acts against the same kit. Each coder has a read-only Codex
thread and five scoped MCP tools. It can read the dossier and kit, write or
edit its own act, render a draft, and extract and read frames at chosen
times. The kit is named `mythos_kit.py` in the prompt and workspace. Its
implementation comes from Astra. Existing `astra_kit` imports still work.
The harness separately checks the source, renders a 480p15 draft, and sends
six frames for inspection. A rejected act returns to its original SDK thread
during the repair loop. Local Manim execution is not an OS sandbox.
If a coder cannot finish, the run fails without substituting a placeholder.
The assembler combines the validated functions into one scene, renders each
act separately and removes the four setup frames per segment in the join.
The final frame count must match the trimmed segments. The manifest retains
the actual runtime, video hash, stage hashes and act records.

Run `python -m pytest tests/test_astra_mythos_parity.py` after any Mythos
prompt change. The tests compare all six assembled messages, including
earlier stage inputs, along with the act and repair instructions. Update
the matching files under `src/astra/film/agents/` when a charter changes.

The SDK saves traces under `attempts/` and `acts/act_NN/attempts/`.
Resume reuses the checked plan, completed act sources and matching segments.
Changing the original request or a retained plan requires a new run.
Use the original quality on resume. A source-only run (`--no-render`) omits
drafts, inspection and delivery. It does not create a video.

The film path uses Jev on the final render only. Advisory is the default.
A gated rejection stops delivery. Disabled Jev still leaves draft inspection
and the final Astra evidence audit active. Sampled frames cannot certify
continuous motion. The single-scene path remains available through
`--production single`, for old requests without a production field and for
factory tasks.

The Linux launcher `bash scripts/astra_family382.sh` uses the local
`papers/transcendence-382` source bundle and the activated project's
Ubuntu environment at `~/.venvs/math-to-manim-astra63`. It records its run
ID in `runs/astra/family382-film.id` for resumption. The bundle is local
and is not distributed by the launcher.

## OpenAI math and Prime Model Factory

Install the environment from this checkout alongside the rendering engine:

```bash
python -m pip install -e ".[render]" -e environments/m2m_openai_math
math-to-manim setup
math-to-manim factory openai_math.synthesis.f017 -q l --review-mode off
```

`factory` accepts a synthesis or repair task ID. It snapshots the existing
benchmark row, including the family, source commit and split. The stage manager
uses the same production loop as an ordinary film. Benchmark films use the
task's scene class and a 6–16 second delivery profile. The accepted storyboard
and scene become a native submission in `factory-submission.txt`. The
environment's deterministic components are recorded in `factory-grade.json`.
Use `--no-render` for an authoring and static-grading run.

`math-to-manim factory-replay RUN_DIR` verifies the submission and request
hashes, then calls the same live sandbox evaluator as the hosted training task.
It requires configured Prime sandbox access and writes `factory-replay.json`.
A local MP4 and a Prime sandbox verdict are separate evidence. This teacher
workflow preserves the existing training model, splits and reward weights.
See [the Model Factory runbook](PRIME_MODEL_FACTORY.md) for training.

## Production runtime

The Codex SDK carries structured assignments and audit results through the
existing ChatGPT login. Each completed session records the requested model,
SDK version, thread ID and SDK-reported token usage. Render review uses the
actual sampled frames and contact sheet. OpenAI documents video understanding
and persistent reasoning as Responses API features. This bridge uses fixed
reasoning effort and local image attachments.

[GPT-6.3 Astra model reference](https://developers.openai.com/api/docs/models/gpt-6.3-astra)
· [Agents SDK orchestration](https://openai.github.io/openai-agents-python/multi_agent/)

The single-scene compatibility path runs `astra.pipeline.Pipeline`: brief → mathematics → storyboard
→ scene → local render. Default reviews are advisory: each checkpoint receives
an Astra audit and one Jev evaluation, without Jev-triggered retries or extra
investigations. `--review-mode gated` enables the strict [gate contract](JEV.md).

`--review-mode off` explicitly disables Jev, including credential loading and
all TypeSafe calls. Independent Astra evidence audits still run. The manifest
records `review_status: astra_only`; it does not claim Jev approval.

The same pipeline is exposed through `math-to-manim serve-mcp` (stdio by
default, or loopback streamable HTTP on port 8644). Its tools create an operator
Astra/Jev worker, inspect a durable manifest, list runs, and retrieve scene
source. Worker diagnostics go to `worker.log`, keeping MCP stdout clean.
Keep the MCP server alive until completion. The reference client waits for a
terminal manifest; Windows MCP clients terminate server descendants on shutdown.
The existing explicit Mythos/Grok MCP entry points keep their provider routing.
See [the paper-film pilot](../papers/README.md) and
`scripts/drive_astra_mcp.py` for a real MCP client example.

`render-existing RUN --candidate FILE -q m` finishes retained scene code with
zero model/API calls. Manim joins its animation segments into one MP4. This
path records `review_status: not_reviewed` and preserves earlier verdicts.

`src/astra/bridge.mjs` uses the official pinned Codex SDK and CLI 0.177.1, with
`gpt-6.3-astra`, structured outputs and cached ChatGPT login. Specialist sessions
can inspect files and execute permitted read-only tools; mathematical sessions
also have web search. Tool events, model output and session IDs are recorded.
The harness writes validated artifacts and manages bounded backward repairs.

Astra authors mathematical content and code. Astra auditors inspect evidence,
including images at the render checkpoint. TypeSafe's text-only Jev evaluates
narrow questions over that evidence and returns typed decisions. These are
separate models, services and authentication paths.

The local renderer uses Manim's Cairo backend, actual MathTex, FFmpeg metadata
and sampled frames. AST screening rejects unsupported imports and dangerous
operations, but is not a security sandbox. Local code execution is authorized
for this workflow; do not treat it as safe execution of arbitrary hostile code.

A successful manifest binds the MP4 hash and review history. A source file,
mock test, API smoke test or an interrupted run is not a completed animation.

For single-scene production, the harness executes each scene candidate
to a final still with Manim. The scene audit receives that actual image and an
execution record bound to the source hash. This supplies runtime and LaTeX
evidence without claiming a movie exists. The later render gate still requires
the full MP4 and sampled frames. `--no-render` does not execute this probe.

Single-scene renders have a two-hour execution limit; final-still probes have a
ten-minute limit. Detailed 1080p/60 fps Cairo surfaces can take longer than the
movie's playback duration by a substantial factor. These limits do not change
the Jev acceptance criteria.

Delivery quality is enforced after loading the generated scene, so hard-coded
scene defaults cannot override the user's choice. `-q m` means 1280×720 at
30 fps; `-q h` means 1920×1080 at 60 fps, and `-q l` means 854×480 at 15 fps.
Use `math-to-manim resume runs/astra/<run-id> -q m` to change an existing run.
The override is recorded in `delivery.json`; mathematical planning remains
cached, while the scene and final render receive fresh reviews at that quality.
