---
name: projections
description: Set up, explore, create, change, debug or review a Projections projection in this repository, or any of its parts - the definition in .github/projections/, its extractor (a program that turns code into an extraction of entities and relationships), its renderer (a sandboxed web page built with the renderer SDK) or its comparator. Use this whenever someone wants to visualize, diagram or map a system in this codebase (services, routes, schemas, plugins, jobs, feature flags, dependencies, events) without showing lines of code, mentions projections, extractions, renderer bundles or the `projections` CLI (explore, adopt, init, show, view, compare, check) or the Projections VS Code extension, wants them in CI, asks to open or show projections (in the viewer, or "the inspector"), or a projection, extractor or renderer here fails or looks wrong.
metadata:
  projections-version: "0.4.0"
---

# Building a custom projection

## This repository

Math-To-Manim reviews changes with the loop in `docs/PROJECTIONS_REVIEW.md`.
`film-pipelines` is the picture of the provider silos, their stage tables,
Astra's review modes, and the Mythos resumable-stop gates. `python-dependencies`
and `workspace-dependencies` are the adopted built-ins. Pass `--trust` for
`film-pipelines` only after reading `.github/projections/film-pipelines/extract.py`:
it parses source with `ast` and writes an extraction. Do not edit
`.github/workflows/` to add Projections; that step is waiting on a decision
recorded in the review doc.

Projections shows the systems in a codebase (services, routes, schemas, plugin
registries, feature flags, whatever this codebase is unusual about) without
showing lines of code, and shows how a change reshapes them. A **projection**
has three parts, each customizable on its own:

| Part | What it does | When to write your own |
|---|---|---|
| **Extractor** | Examines one revision and writes an **extraction**: JSON entities and relationships | Almost always: it is how Projections learns this codebase |
| **Renderer** | Presents an extraction, or a comparison: first as a diff (both revisions in one picture, changes marked), then side by side or animated | For the systems specific to this codebase; the renderer kit makes it straightforward. Built-ins suit standard systems (Actions workflows, database schemas, package dependencies) |
| **Comparator** | Relates two extractions: what changed, in which steps | Rarely: the default one matches by ID and groups connected changes |

**Aim for recognition.** A projection succeeds when a long-time maintainer
looks at it and thinks "yes, that's my codebase": the picture they'd draw on a
whiteboard to explain the system to a new teammate. If it could have come from
any repository in this language, it missed.

- **Find what's characteristic.** Read how maintainers describe the system in
  the README, architecture and design docs, the names they use in issues and
  pull-request titles, and the changes that drew discussion or got reverted.
  Look for what sets this codebase apart: its own registries, extension
  points, protocols, pipelines and conventions. Generic views (file maps,
  dependency lists) are the fallback, not the headline.
- **Match the picture to the system's nature.** Show direction for
  interaction, sequence for flow and layering for layers. Use the codebase's
  own vocabulary for titles, kinds and labels, and pick the renderer for what
  the system is, not because it's the nearest built-in.
- **Check before showing it.** Finish this sentence: "This shows how ___
  works, which matters here because ___." If the second blank isn't specific
  to this repository, keep looking. Watch out for a flat list of names, a few
  unconnected boxes, raw unevaluated templates, or a projection that never
  changed on the pull requests that mattered.
- **Ask.** Show it to the person and ask whether it looks like their codebase.
  If the reaction is lukewarm, treat it as a miss and rework it.

**Build the headline projections yourself.** For a codebase's characteristic
systems, expect to write both a custom extractor and a custom renderer
(`projections init <id> --renderer custom`). The
[renderer kit](#custom-renderer) provides the shell, comparison model, diff
marks and step timeline, and already meets the host's checks, leaving you to
build the picture itself. Have the extractor emit a standard schema (see
[Extractor](#extractor)) so a built-in renderer can draw it while you work on
the custom one. Built-in extractors and renderers fit standard systems such as
Actions workflows, database schemas, package dependencies and infrastructure.
[Explore](#start-by-exploring) which apply here and how they behave on real
changes; otherwise treat the [built-in renderers](#built-in-renderers) as
inspiration and starting points. Don't recommend the repository map
(`file-packing`) or `code-statistics` as a repository's projections, since
they only show what a renderer can do rather than what a codebase is. Write a
comparator only when the order of changes needs explaining.

`projections help authoring` prints this guide for the installed CLI.

**Use the Projections tools when you have them; otherwise the CLI.** In VS
Code's agent the Projections extension offers them (`#projections_compare`
and the others), and any MCP client (GitHub Copilot CLI, Claude Code, Codex)
gets the same tools from `projections mcp`, an MCP server over standard input
and output. They are the commands below as tools that answer in short text:
`list_projections`, `explore`, `sweep`, `compare`, `check`,
`run_comparator_tests` and `describe_part` read; `adopt`, `set_part` (a
definition's extractor, comparator or renderer) and `update_snapshots` write, and preview first. In VS Code the person approves the preview; over
MCP the preview returns a `confirm` token: show the person the preview, and
call again with the token only when they agree. `open_projection`,
`current_view`, `screenshot` and `refresh` are the view tools ([Show the
person](#show-the-person)).

Without the tools you work headless: every step below is a `projections`
command that prints text or JSON, and `projections view show`, `current`,
`screenshot` and `refresh` are the view tools as commands. To look at a
projection yourself, draw it to an image (`--png FILE` on `show`, `compare`
and `check`).

## Show the person

You do the work and show the person the result: a projection is for looking
at, so setting one up or changing it ends with them seeing it and the two of
you discussing it. They look at projections in the **viewer**, a page on this
machine that you drive and they watch: the projection's picture with its
comparison modes, playback and selection, following the working tree (a save
extracts and replays again). When they ask you to "open it in the inspector",
"show me" or "let me see" a projection, they mean this viewer; there is no
separate inspector to start.

- **Show** a projection on a pair or a choice (`branch`, `uncommitted`,
  `last-commit`, `now`, `release`, `bookmark:<id>`), in a mode, with an
  entity selected: `open_projection`, or without the tools `projections view
  show -p <id> --choice branch` (`--before`, `--after`, `--mode`, `--entity`;
  `--trust` when its extractor or custom renderer is repository code). Either starts the viewer
  when none runs and gives its URL.
- **Show a saved document** instead of repository revisions: pass `document`
  (the path to a comparison or extraction from `projections compare` or `show`
  with `--json`) to `open_projection` without a projection or revisions, or run
  `projections view show --document FILE`. Nothing is extracted or compared,
  and it works outside any repository. For a custom renderer, pass
  `projections` (`--projections DIR`), a folder laid out like
  `.github/projections` containing its built bundle. If you omit it, the viewer
  looks for a `projections` folder beside the document's `documents/` folder
  and reports which renderer is missing if it can't find the bundle. `refresh`
  reloads the file, and `screenshot` renders the document.
- **Open the page for them** yourself the first time (the result says when no
  page is open yet): in your own browser if you have one (Codex's built-in
  browser, for example, with `--theme chatgpt` on `projections view show` so it
  matches the app), else in the system browser by adding `--open` to
  `projections view show` (over MCP, run `projections view show --open` with
  the same options in the repository: it finds the MCP server's viewer). Give
  them the bare link only when you can open neither. Later calls change what
  the open page shows, so don't open it again. The link (with its secret
  token) stays the same when the viewer restarts; `--port N` on
  `projections view show` picks its port when it starts one. If
  `current_view` says no page is open although the person has one, it says
  what it saw instead (a page that never connected, a rewritten address, a
  link without its token); give them the URL exactly as printed.
- **In the GitHub Copilot app**, show it in the Projections canvas rather than
  a browser tab: run `projections canvas install` once in the repository (it
  writes `.github/extensions/projections/extension.mjs`), then open the
  `projections` canvas, whose input is `open_projection`'s. It shows the same
  viewer in the app's theme, which a page in a browser tab doesn't get.
- **In Claude Code's Preview pane** (the Claude app), `preview_start` takes
  only a server named in `.claude/launch.json`, not a URL. Add one entry that
  runs the viewer in the foreground on a fixed port, in Claude's colors
  (`--theme claude`; add `--trust` only if the projection runs repository
  code), keeping any other entries:
  `{"version": "0.0.1", "configurations": [{"name": "projections-viewer", "runtimeExecutable": "projections", "runtimeArgs": ["view", "--port", "47470", "--theme", "claude"], "port": 47470, "autoPort": false}]}`
  (any free port; `autoPort: false` keeps Claude from moving it). Start it with
  `preview_start`, then navigate the Preview tab to the full link that
  `projections view show --theme claude …` prints for it, path, token and
  `?theme=` included: the bare port only shows a page asking for its full
  link. The link stays the same when the viewer restarts. Whether
  `.claude/launch.json` is committed or ignored is the repository's choice; ask
  before committing it.
- **In your own app's browser pane** (a custom harness showing the page beside
  you), when the page's default whites and greys don't match the app around it,
  give it the app's colors: `projections view show --theme SEED` (inline JSON
  or a JSON file) puts a theme seed in the link it prints, as `?theme=`; over
  MCP, add `?theme=` with the seed's percent-encoded JSON to the URL yourself.
  A seed is `{"light": {...}, "dark": {...}}` (either mode may be left out);
  each mode has a `background` and optionally `text`, `muted`, `border`,
  `accent`, `focus`, `sans` and `mono` (font names), colors as `#rrggbb` or
  `rgb()`, for example
  `{"light": {"background": "#f7f6f3", "text": "#2f2e2b", "border": "#e4e2dd"}}`.
  The seed is your app's, not the repository's: take the colors from its own
  CSS or source, a screenshot of yourself, or ask the person, keep it in your
  app's own instructions (custom instructions, `AGENTS.md`) and pass it every
  time you open the page. Never in the Copilot app or VS Code, which theme the
  viewer themselves. `current_view` says whether the page took it.
- **Talk it through**: say what they're looking at and what it shows (what
  changed, in what steps, what looks wrong), and show the next projection or
  pair on the same page. `current_view` (`projections view current`) says what
  they see (the projection, its revisions, mode, selection, changes and why an
  extraction failed) and what they selected: call it when they ask about "this
  projection", "this view" or "this one's wrong" rather than asking which one
  they mean. `screenshot` (`projections view screenshot --out FILE`) returns
  what they see as an image (`--page` captures the viewer's page with its
  header, toolbar and summary bar), and `refresh` (`projections view refresh`)
  extracts it again when it says it is out of date. They can switch the page
  to another projection from its title; `current_view` then says so, and shows
  their choice.
- **Side by side**: to show several projections at once, give each its own
  named viewer (`viewer`, or `--viewer <name>` on `projections view show`,
  `current`, `screenshot` and `refresh`): each is its own page and URL, with
  its own state, so open each page for them (in the Copilot app, one
  `projections` canvas per name). Without a name, the calls use the default
  viewer.

In VS Code's agent, `open_projection` shows a projection in a projection tab
instead. People who work in VS Code can also use the Projections extension
themselves: **Projections: Explore Repository** (the sweep as a grid of
pictures, with adopting), a projection's tab (a click in the
Projections side bar: it applies their uncommitted edits and says when a save
makes it out of date, with Refresh) and **Projections: Open Renderer
Scenarios…** (a renderer's scenarios and checks). Outside its agent you can't
drive it, so when they want it, tell them which command to run.

## Start by exploring

Setting Projections up is a loop: find what applies, see it on real changes,
let the person choose, then add them to CI. Nothing is written until they
adopt.

1. **Propose.** The `explore` tool, or `projections explore --list --json`,
   lists the projections whose built-in extractors apply here, each with its
   `basis` (the files that suggested it, such as `prisma/schema.prisma`).
   Nothing runs.
2. **Sweep.** The `sweep` tool, or `projections explore --sweep --json-lines`,
   runs each candidate, and every projection already defined, on the last 20
   changes into this branch (its first-parent commits, each merge or squash
   one change; `--last N`), with the working
   tree's definitions. The tool summarizes it per projection. The command
   writes a JSON line as each part finishes, so read its output as it comes:
   a large repository's sweep can take many minutes, and if it's stopped, the
   lines already written still hold what it finished (ignore a last line
   that doesn't end in a newline: it was cut off). Each line has a `type`:
   `start` lists the `changes` (pull request `number`, `title`, `before`,
   `after`); `cell` is one projection on one change (`status` `changed`,
   `unchanged` or `failed`, with `changes`, `steps` and `counts` by kind; a
   failed cell marked `skipped` was never extracted); `projection` is a
   candidate once it has finished (`status` `ready`; `trust` when it runs
   repository code and needs `--trust`: ask before passing it; or `timedOut`
   when its extraction timed out on 3 consecutive revisions, so the sweep
   skipped the rest and says how many in `skipped`); and the last, `summary`,
   is the whole result, as `--json` prints it, with ready rows best first. A
   timed-out projection isn't quiet: it showed nothing because it never
   finished, so raise its `execution.timeoutMs` or leave it out. Each ready
   row has its `signal`: `rare` (changed on a quarter of the changes or
   fewer, likely the structural ones), `steady` (more often than that, but
   on fewer than four in five), `noisy` (on four in five or more), `quiet`
   (never, or only on bot changes), `unknown` (fewer than four judged
   changes, such as when what it describes is absent from most of them:
   sweep more with `--last N`; one swept on every change that touches its
   files, in a window of at least four, is judged however few, as long as
   one of them could be: one whose only change added what it describes is
   `unknown`, never `quiet`), `partial`
   (failed on some changes, so not judged) or `failed` (failed on every
   change); any failure is counted (`failed 13/20`).
   A cell with `presence` (`added`, `removed` or `absent`) is a change that
   added or removed what the projection describes, or lacked it on both sides:
   it isn't judged, whoever made it, and the row's `presence` counts them. Of
   the rest, a cell marked `versionOnly` changed only versions (a dependency or
   action bump, or a lockfile update that only moved transitive packages) and
   doesn't count as a change. Only a projection whose definition lists its
   version attributes in `presentation.versionAttributes` can be version-only;
   explore fills it in for the built-in dependency and GitHub Actions
   projections. A custom projection whose versions are what it shows leaves it
   out and always counts them. A change marked `bot` (Renovate, Dependabot, a
   release bot; `botChanges` counts them) counts a quarter as much. Both affect
   only the ranking, never extractions, comparisons or pictures. On a busy repository, the last 20 changes may span only hours, leaving every
   projection `quiet`. Check the changes' dates and sweep again with
   `--since 30d` (a date or duration) to spread `--last N` changes evenly across
   that window.
   `-p ID` limits it. Of the candidates proposed once per project (a .NET
   project, a Rust crate), the command tries the 5 per extractor whose files
   the swept changes touched most and lists the rest in `notSwept` with that
   count (`touched`); `--all` sweeps them all. A candidate with
   `basis.packages` shows those TypeScript packages in one picture.
3. **Report.** Tell the person, per projection, on which pull requests it
   changed and how (`#12: 3 added, 1 removed`, from the cell's `counts` of
   `entities` and `relationships`). Recommend projections that show
   something characteristic of this codebase (see "Aim for recognition" above)
   and changed on pull requests that mattered (`rare` and `steady`), not just
   the ones that change least. Note that `noisy` projections are likely noise
   and `quiet` ones showed nothing here, rather than recommending them. Don't
   add `repository-map` or `code-statistics`, which explore doesn't propose;
   they show what Projections can draw, not this codebase. Name the pull
   requests where several projections changed: the best ones to look at.
   Because built-ins rarely cover what's distinctive about a codebase, point
   out the characteristic systems they missed and offer to build projections
   for them ([Scaffold](#scaffold)) with their own renderers.
4. **Ask** which to keep. Never adopt or change CI on your own; a request to
   set projections up for them ("configure a few projections for my codebase")
   is their go-ahead to adopt the few the sweep shows are worth having, so you
   can show them, not to change CI. Say which you adopted and why.
5. **Adopt** what they chose: the `adopt` tool, or `projections adopt
   <id>... --dry-run`, previews the files, then `projections adopt <id>...`
   writes each definition (never over a file) and bookmarks the pull requests
   it changed most on, passing over any too large to read (its `skipped` says
   which and why); `projections bookmark run` replays them.
6. **Show** them each adopted projection in the viewer ([Show the
   person](#show-the-person)) on the pull request it says the most about (a
   bookmark adopt wrote, as the choice `bookmark:<id>`; `projections bookmark
   list` lists them), and talk it through. Remove the definitions of any they
   don't want.
7. **Build or tune.** Tune an adopted projection by editing its definition
   (renderer, comparator, extractor options; the `set_part` tool previews the
   diff) and comparing again on a bookmarked change: the `compare` tool, or
   `projections compare <before>..<after> -p <id>`. For characteristic systems
   the built-ins miss, build projections ([Scaffold](#scaffold)) with custom
   extractors and usually custom renderers, then sweep them too
   (`projections explore --sweep -p <id> --trust`). Show them the result.
8. **Add to CI** when they are happy, and only once they agree: where the
   Projections step goes depends on their CI, so no command writes it.
   `projections help agents ci` prints the guide. Read the workflows in
   `.github/workflows/`; the default is a step in the job that already
   installs the dependencies and builds (a single build, test and lint
   workflow's job, say), after those steps, so nothing installs twice, with
   that job's checkout changed to `persist-credentials: false`. A workflow
   of its own is the fallback. The step projects only the commit the job
   checked out (a pull request's merge commit) and uploads its extractions;
   it never compares. Reviewers compare saved extractions with
   `projections compare --ci <before>..<after>` or a viewer.
   Adapt triggers, branch, runner, matrix and permissions to theirs, explain
   `trust: true` for projections that run repository code, show the diff and
   why it goes there, and write it only when they agree.

## Scaffold

```sh
projections init <id>                      # starter extractor + built-in graph renderer
projections init <id> --renderer dag       # another built-in renderer
projections init <id> --renderer custom    # add a custom renderer (also to an existing projection)
projections init <id> --comparator custom  # add a custom comparator file
projections init <id> --extractor workspace-dependencies --renderer custom
```

The starter extractor uses this repository's toolchain (Node for
`package.json`, Python, or Go; `--language` chooses; `--command` uses an
existing program in any language). The starter extractor, which lists the
top-level directories, is a placeholder: rewrite it in place into the
projection's real extractor rather than adding another projection beside it.
Files go under `.github/projections/`:

| File | What it is |
|---|---|
| `<id>.json` | The definition: title, extractor command, renderer, comparator |
| `<id>/extract.mjs`, `.py` or `.go` | The extractor |
| `<id>/renderer/` | A custom renderer: an npm package (TypeScript, Vite, React) |
| `<id>/<id>.comparator.yaml` | A custom comparator: its comparator file |
| `<id>/<id>.comparator.test.yaml` | The comparator's tests: cases and what each comparison must be |

**Make the files the repository's own.** `projections init` writes them in
Projections' style (two-space indentation, single quotes), which may not match
the repository's. Run the repository's formatter and linter on them with the
commands its CI or `package.json` scripts use (`npm run lint`, `bun run check`,
`biome check --write`, `prettier --write`, `ruff format`, `gofmt -w`). Fix what
they report instead of excluding the files.

**Install through the repository's package registry.** The custom renderer is
its own npm package, and npm reads a project's `.npmrc` only from that package's
directory. If the repository configures a registry (in `.npmrc`, `bunfig.toml`
or `.yarnrc.yml`), add the same `registry` and scoped registry settings to
`<id>/renderer/.npmrc` before `npm install`. Copy token lines only as
environment-variable references (`${NPM_TOKEN}`), never as values. Don't install
from the public registry when the repository uses another.

## The loop

Work in small steps and verify each with the CLI. Never claim a projection
works without running it, and when you hand it over, show it to the person in
the viewer ([Show the person](#show-the-person)) and say which pairs you
compared and what you couldn't verify.

1. **Decide what to show.** Name the entities (things) and relationships
   (directed connections) that explain this system, and the edits that must
   **not** change it (reformatting, moving a file, reordering declarations):
   they decide its IDs. Prefer facts declared in code or configuration over
   runtime behavior, and ask the system's own authority (its compiler or type
   checker, the framework's registry, resolved package metadata, build output)
   before matching source text; mark a fact you had to guess
   `"confidence": "inferred"`.
2. **Write the extractor** and run it through Projections:

   ```sh
   projections show -p <id> --trust          # extracts the working tree, validates, prints a text view
   projections show -p <id> --trust --json   # the saved extraction, to check exact output
   ```

   `--trust` is needed because the extractor is repository code. Errors name
   what failed: extractor exit status and stderr, invalid JSON, or schema
   problems with the path of the offending item; with `--json`, a failure
   is a `projections.error` document (`code`, `message`, `hint`,
   `diagnostics` with JSON paths, `stderr`). Fix and rerun.
3. **Look at it** with its renderer: `projections show -p <id> --trust --png
   /tmp/<id>.png` draws it with its real renderer to an image you can open
   (any path outside the repository works; images never overwrite a file, so
   use a new name each time). Check a custom renderer's image against
   [Visual craft](#visual-craft). To see data the repository doesn't produce yet,
   write the extraction by hand and draw or check it without the extractor:
   `projections show --from made.json -p <id> --png /tmp/made.png`,
   `projections check -p <id> --from made.json` (add `--trust` for a custom
   renderer: it is repository code too).
   Show the person what you see once it draws: the viewer extracts the working
   tree with your uncommitted projection code and replays on a save
   (`refresh` when it says it is out of date). In VS
   Code, the projection's tab (a click in the Projections side bar) does the
   same with their uncommitted edits ("Your edits"), says **Out of date** with
   **Refresh** when a save changes what it shows, and puts a failing side's
   diagnostics, with the extractor's stderr, in Problems; **Uncommitted
   changes** in its Viewing view plays the change.
4. **Compare real history.** A comparison is a Before → After pair of refs
   (branches, tags, commits), and that is how a projection is used, so test
   it on pairs where the system really changed:

   ```sh
   git log --oneline -- <the paths the extractor reads>   # find revisions where it changed
   projections compare v1..v2 -p <id> --trust --definition-revision working-tree
   projections compare main...feature -p <id> --trust --definition-revision working-tree --png /tmp/change.png
   ```

   `--definition-revision working-tree` extracts both revisions with your
   uncommitted projection code; without it, `compare` uses the base
   revision's committed definition, which doesn't have your edits yet. Check
   that each change appears as the right kind (added, removed, modified,
   renamed) in a sensible order, and that a pair that only made the edits
   that must not count shows no changes. Then sweep it across recent changes
   (`projections explore --sweep -p <id> --trust`): a projection that changes
   on nearly every one (`noisy`) holds data that changes for unrelated
   reasons. Save useful pairs in `.projections-bookmarks.json`
   (`{"format": "projections.bookmarks",
   "version": 0, "bookmarks": [{"id": "v1-v2", "title": "v1 → v2",
   "projectionId": "<id>", "before": "v1", "after": "v2"}]}`), which
   `projections bookmark run` compares. Show the person a pair in the viewer
   with `open_projection` (`before`, `after`) or `projections view show -p
   <id> --before v1 --after v2`, which also use your uncommitted projection
   code. In VS Code, the person picks
   **Compare two revisions…** (or a bookmark) in the Viewing view; the tab
   applies their uncommitted projection code to both, as
   `--definition-revision working-tree` does.

5. **Check it end to end** before you say it works (the `check` tool runs
   the same checks, and `render: true` adds the renderer checks):

   ```sh
   projections check -p <id> --trust                       # every check, pass/fail/warn/skip
   projections check -p <id> --trust --png /tmp/<id>.png   # and look at the image
   ```

   `check` validates the definition, extracts the working tree, compares it
   with `HEAD`, checks that a custom renderer's bundle is built and current,
   and runs the renderer checks every renderer must pass in a headless
   browser. It exits nonzero when anything fails; `--json` gives the same
   report as data. `check` compares `HEAD` with the working tree, so with
   nothing changed its comparison checks are skipped; real comparisons come
   from history pairs (step 4), and a custom renderer's `scenarios.json`
   comparisons, which `check` also runs. `projections doctor` says what is missing (a toolchain, an
   unbuilt bundle) without running anything.
6. **Commit** the definition and every part's sources (and a custom
   renderer's built `dist/`).

## Extractor

The extractor reads one JSON request on stdin and writes one extraction on
stdout; stderr is for diagnostics. It runs as argv (no shell) from the
definition's project (the directory holding its `.github/projections`; the
repository root unless it is a nested project), with this repository's own
toolchain: Projections never installs anything. Every path in the definition
(the command, `sources`, `inputs`, the scope) is relative to that project.

```json
{"protocolVersion": 0, "projection": {"id": "...", "definition": {}},
 "repository": {"mode": "in-place", "root": "/abs/examined/revision", "project": "",
                "revision": {"kind": "commit", "ref": "..."}, "checkout": "/abs/where/dependencies/are"},
 "capabilities": {"trusted": true, "network": false}}
```

Read the examined revision under `repository.root`, the project's files in its
`repository.project` directory (empty for the root). **Be correct in place:**
the working tree is extracted in the user's own checkout (`"mode": "in-place"`),
so `root` also holds ignored files (`node_modules`, build output). Other
commits run in a workspace or in a copy (`"mode": "materialized"`) that has no
`.git`, where `git ls-files` fails, and where prepare steps may have installed
dependencies or generated files. List the revision's own files with the
helpers' `request.files()` (below), the same list in every mode, or, in another
language, read the JSON array of paths that `repository.files.file` names;
never walk `root`. Prepare output stays on disk to read by path; a generated
file that is input must be declared in `execution.buildOutputs`. Write only
ignored scratch files in `root`. Read
installed dependencies from `repository.checkout`, read-only. **Never read the
repository relative to the working directory or the extractor's own
location:** that is the definition's revision on both sides of a comparison,
which then shows no change. Declare the extractor's own files in
`extractor.sources`; `projections check` warns when it reads anything else
there.

In a Go repository, if you compile a probe against the examined revision's
packages to query its registry instead of parsing source, keep the probe outside
`root` and map it into the module with an overlay so nothing is written there.
Run `go run -overlay overlay.json ./projectionsprobe` in `root`, with
`overlay.json` containing absolute paths:
`{"Replace": {"<root>/projectionsprobe/main.go": "<temp>/main.go"}}`.

**If the extractor only reads the revision's files**, as the starters
`projections init` writes do, keep `"access": "files"` in its `extractor`: other
commits are then a quick copy, and none of the environment's prepare steps run
for it, so another projection's install or build can neither slow it down nor
fail it.

**If the extractor needs installed dependencies** (it runs `tsc`, a build, the
project's own code), leave `access` out and add
`.github/projections/environment.json` so a workspace for another commit
installs that commit's own, as CI would:

```json
{"format": "projections.environment", "version": 0,
 "prepare": [{"id": "install", "run": ["npm", "ci", "--ignore-scripts"], "key": ["package-lock.json"]}]}
```

`run` is an argv; `key` lists the lockfiles whose change makes it run again.
Without it, other commits borrow the working tree's dependencies and are
labelled approximate when the lockfiles differ, except that an extractor Node or
Bun runs (`node extract.mjs`), like the TypeScript built-ins, gets a commit's
own packages when its JavaScript lockfile differs: with `--trust`, the runner
installs them with scripts disabled (`npm ci --ignore-scripts` or the package
manager's equivalent), and a failed install is a limitation that borrows the
working tree's instead. Declare prepare steps when the install needs its
scripts or a build. When the environment declares steps other projections
need, name the ones this one does in `execution.prepare` (`["install"]`), and
only those run before it. `projections prepare --trust` runs the steps in the
working tree; `projections doctor` shows what is prepared and which steps each
projection runs.

```json
{"protocolVersion": 0, "schema": "graph/v0",
 "entities": [{"id": "service:payments", "kind": "service", "label": "Payments",
               "data": {"owner": "billing"}, "evidence": [{"kind": "file", "source": "services/payments/app.yaml"}]}],
 "relationships": [{"id": "calls:checkout->payments", "kind": "calls",
                    "from": "service:checkout", "to": "service:payments"}]}
```

`schema` is one of these. Pick the closest; domain detail goes in `data`.
An entity or relationship takes only the fields its schema names (an unknown
field is an error; put extensions in `data`), and each schema below says which
`data` fields the engine checks, which of those are required and which objects
are closed, with a link to every field.

**In Python, don't write this JSON yourself.** Projections puts its
`projections` module on the extractor's `PYTHONPATH` (nothing to install):
`request` is the request (a `dict`; `request.root` is the project's directory
in the examined revision, `request.checkout` where its dependencies are,
`request.inputs` the definition's inputs, `request.files()` the project's
files in the revision, project-relative), and
`result(entities=..., relationships=...)` writes the extraction, items as lists
with an `id` or as dicts keyed by ID, sorted, `graph/v0` unless
`schema="..."`, with optional `metadata`, `volatile`, `presence` and
`missing_inputs`:

```python
from projections import request, result

result(entities={"service:payments": {"kind": "service", "label": "Payments"}},
       relationships=[{"id": "calls:checkout->payments", "kind": "calls",
                       "from": "service:checkout", "to": "service:payments"}])
```

**In JavaScript or TypeScript, don't either.** For an extractor it runs with
`node`, Projections provides `@githubnext/projections-sdk/extractor` (nothing to
install; install the `@githubnext/projections-sdk` package only for its types):
the same `request`, with camelCase accessors (`request.root`,
`request.checkout`, `request.inputs`, `request.files()`), and
`result({entities, relationships})`, with `schema`, `metadata`, `volatile` and
`missingInputs`:

```js
import {request, result} from '@githubnext/projections-sdk/extractor'

result({entities: {'service:payments': {kind: 'service', label: 'Payments'}}})
```

When what the projection describes may not exist at a revision (a workflow,
a manifest the revision predates), check it before reading it:
`request.subject_exists("flags.yaml")` in Python,
`request.subjectExists('flags.json')` in JavaScript, or `subject_matches` /
`subjectMatches` for a glob. If none of the anchors you checked exists, return
no items. `result()` then writes `presence: "absent"` with the path in
`missingInputs`, and hosts show the subject as added or removed rather than
empty. Don't fail, and don't return a bare empty extraction.

In other languages, write the JSON above, with `"presence": "absent"` and the
missing path in `missingInputs` when the subject doesn't exist.

- `graph/v0`: entities and directed relationships between them; the general choice. Built-in extractors present it with `architecture`, `dependencies`, `file-packing`, `gallery`, `graph`, `text-diff`.
  - Fields and strictness: no typed `data`, so every `data` field is open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/graph.md).
  - With `"vocabularies": ["scenarios/v0"]`: renderer fixture scenarios: `scenarios` documents that `contains` `scenario` entities, each with its renderer and synthetic extraction or comparison. Fields and strictness: the engine checks, on entities, `data.path` (string on `scenarios`, required), `data.renderer` (string on `scenarios` and `scenario`, required on `scenario`), `data.scenarios` (array of string on `scenarios`), `data.after` (object on `scenario`), `data.before` (object on `scenario`), `data.bundle` (string on `scenario`), `data.comparator` (string on `scenario`), `data.comparison` (object on `scenario`), `data.description` (string on `scenario`), `data.extraction` (object on `scenario`), `data.group` (string on `scenario`), `data.mode` (one of its values on `scenario`, required), `data.presentation` (object on `scenario`) and `data.review` (object on `scenario`); other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/vocabularies-scenarios.md).
- `dag/v0`: like `graph/v0`, with no cycles: steps, stages, job or build order. Built-in extractors present it with `github-actions`.
  - Fields and strictness: no typed `data`, so every `data` field is open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/dag.md).
- `treemap/v0`: a containment forest (at most one parent each, no cycles) whose leaves carry a nonnegative numeric `data.value`.
  - Fields and strictness: the engine checks, on entities, `data.value` (number); other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/treemap.md).
- `metrics/v0`: measurements: every entity carries a numeric `data.value` and optionally a string `data.unit`. Built-in extractors present it with `code-statistics`.
  - Fields and strictness: the engine checks, on entities, `data.unit` (string) and `data.value` (number, required); other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/metrics.md).
- `api/v0`: public API declarations; `export`, `type`, `member`, `function`, `class`, `interface`, `method`, `property` and `enum` entities carry a string `data.signature` and optionally a `data.contract` object of compatibility facts. Built-in extractors present it with `api`.
  - Fields and strictness: the engine checks, on entities, `data.signature` (string on `export`, `type`, `member`, `function`, `class`, `interface`, `method`, `property` and `enum`, required) and `data.contract` (`contract`), a closed object: no fields beyond its schema's, and `declaration`, `term` and `visibility` required; other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/api.md).
- `database/v0`: tables, columns, keys and constraints; `column` entities carry `data.type` and optionally `data.databaseType` (a string or null), and booleans `data.nullable` and `data.primaryKey`; `constraint` and `primary-key` entities may name `data.table` and `data.columns`, and `foreign-key` and `relation` relationships `data.columns` and `data.principalColumns`. Built-in extractors present it with `database`.
  - Fields and strictness: the engine checks, on entities, `data.databaseType` (string or null on `column`), `data.nullable` (boolean on `column`), `data.primaryKey` (boolean on `column`), `data.type` (string on `column` and `constraint`, required on `column`), `data.columns` (array of string on `constraint` and `primary-key`) and `data.table` (string on `constraint` and `primary-key`); and on relationships, `data.columns` (array of string on `foreign-key` and `relation`) and `data.principalColumns` (array of string on `foreign-key` and `relation`); other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/database.md).
- `architecture/v0`: components and their connections, as `graph/v0`, for architecture and infrastructure. Built-in extractors present it with `agentic-workflows`, `architecture`, `dependency-injection`, `infrastructure`, `runtime-policy`.
  - Fields and strictness: no typed `data`, so every `data` field is open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/architecture.md).
  - With `"vocabularies": ["dependency-injection/v0"]`: `service`, `registration` and `implementation` entities and `dependsOn` relationships of a dependency-injection container, with lifetimes and keys. Fields and strictness: the engine checks, on entities, `data.key` (string on `service`), `data.module` (string on `service` and `registration`), `data.name` (string on `service`), `data.type` (string on `service` and `implementation`), `data.declaredLifetime` (string on `registration`), `data.implementation` (string on `registration`), `data.lifetime` (string on `registration`), `data.ordinal` (number on `registration`) and `data.scope` (string on `registration`); and on relationships, `data.collection` (boolean on `dependsOn`), `data.optional` (boolean on `dependsOn`) and `data.parameter` (string on `dependsOn`); other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/vocabularies-dependency-injection.md).
  - With `"vocabularies": ["infrastructure/v0"]`: resources, data sources, modules and resource groups with their `data.type`, `data.provider` and planned `data.action`. Fields and strictness: the engine checks, on entities, `data.action` (string), `data.provider` (string), `data.replaceOrder` (string) and `data.type` (string); other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/vocabularies-infrastructure.md).
  - With `"vocabularies": ["runtime-policy/v0"]`: kernel runtime policies (such as Tetragon): `policy`, `hook`, `selector` and `subject` entities. Fields and strictness: the engine checks, on entities, `data.effect` (string on `policy` and `selector`), `data.mode` (string on `policy`), `data.namespace` (string or null on `policy`), `data.nodes` (string on `policy`), `data.scope` (string on `policy`), `data.category` (string on `hook`), `data.hookType` (string on `hook`), `data.stability` (string on `hook`), `data.enforcement` (string on `selector`), `data.ordinal` (number on `selector`) and `data.subjectKind` (string on `subject`); and on relationships, `data.operator` (string on `matches` and `excludes`) and `data.parent` (boolean on `matches` and `excludes`); other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/vocabularies-runtime-policy.md).
  - With `"vocabularies": ["agentic-workflows/v0"]`: agentic workflows (such as GitHub Agentic Workflows): `workflow` and `group` entities. Fields and strictness: the engine checks, on entities, `data.group` (string on `workflow`), `data.name` (string or null on `workflow`), `data.path` (string on `workflow`, required), `data.secrets` (array of string on `workflow`), `data.strict` (boolean on `workflow`), `data.tools` (array of string on `workflow`), `data.unrecognized` (array of string on `workflow`) and `data.workflows` (array of string on `group`); other `data` fields are open JSON (https://github.com/githubnext/projections/blob/main/docs/reference/schemas/vocabularies-agentic-workflows.md).

- Every entity has `id`, `kind`, `label`; every relationship `id`, `kind`,
  `from`, `to`, and both ends must exist. Renderers draw a relationship as an
  arrow from `from` to `to` (`dag` and `graph` place `from` above), so point
  it the way the system flows: caller to callee, a step to the one after it.
  `data` holds JSON values; `evidence` says where a fact came from.
- **IDs must be stable**: the comparator matches items across revisions by
  ID. Use names (`route:GET /orders`), never positions or hashes of content;
  keep changing values in `data`. Declare a rename with `previousIds`.
- **IDs must be unique** in an extraction; duplicates fail with `duplicate-id`.
  Registries often have multiple entries with the same name (variants behind
  feature flags, per-platform or per-version entries), so check for repeats
  before using a name as an ID. Merge them into one entity with the variants in
  `data`, or add what distinguishes them to the ID
  (`tool:search@experimental`).
- **Keep only facts about the item in `data`.** The comparator marks an item
  modified whenever its `data` changes, so data that changes when something
  else does makes it modified on changes that never touched it. Counts and
  lists of things elsewhere ("files importing this module" on an edge, a
  module's line count, its callers) change whenever a file is added anywhere;
  line numbers change whenever code above moves. Leave counts out, or draw
  what they count as relationships. Say where a fact came from in `evidence`
  instead: a file in `source`, a position in
  `"location": {"line": 12, "column": 5}` (not a top-level `line`). The
  default comparator ignores evidence, so moved code isn't a change.
  `projections check` warns about count-, list- and line-like fields a custom
  extractor puts in `data`, unless the definition reads the field (`sizeBy`)
  or declares it `volatile`; a sweep that marks the projection `noisy` is the
  other sign.
- **Deterministic**: the same revision must give the same extraction. Sort
  output (`result()` does); never read the clock, the network, random numbers or the
  environment. `projections check` reruns it and warns, naming what varied.
  Declare `execution.determinism` honestly: `pure` (only the files),
  `environmental` (the default: also the toolchain and dependencies) or
  `observed` (timings and other varying data).
  When some `data` genuinely varies between runs (test durations, sample
  counts, benchmark means), declare it beside `metadata` instead of dropping
  it: `"volatile": [{"kinds": ["test"], "path": "/data/durationMs",
  "tolerance": {"absolute": 50, "relative": 0.2}}]` (pointers under
  `/data/`, `*` for any key or index; a tolerance is within when any bound
  holds, and `{"spread": "/data/stdevMs", "factor": 2}` follows a recorded
  spread). Comparisons then list variation within tolerance as `unchanged`
  with `varied`, in no step, and the rerun counts it as reproducible. CI's
  run is the official result.
- A value a language model writes (a summary of a class or package) is a
  **generated value**: declare it `{"kinds": ["class"], "path":
  "/data/summary", "generated": true, "basis": "/data/summaryBasis"}` and
  record beside it a basis of named parts, each hashed: what the model read
  (`input`, narrowly: the class, not its file), the prompt (`prompt`) and, if
  a model upgrade should count, the pinned model ID (`model`, verbatim). Never
  seeds, timestamps or credentials. Equal bases make a rewording unchanged;
  a moved part makes the item modified, saying which part. In JavaScript,
  `basis()` and `generations()` from `@githubnext/projections-sdk/extractor` hash
  the basis and reuse the generation store's text for an equal one, so reruns
  are identical. Such an extractor needs `execution.network`, its credential
  variables in `execution.environment`, `--trust`, and `environmental`
  determinism. When you describe a comparison, say a generated value is
  generated, not an extracted fact.
- Fail loudly (nonzero exit, a message on stderr). Never print an empty
  extraction to hide an error.
- Limits: 30 s by default (`execution.timeoutMs`, up to 3600000), 64 MiB of
  stdout (`execution.maxOutputBytes`, up to 134217728) and 50000 entities
  (`execution.maxEntities`, up to 250000); stderr is unlimited. Declare what it reads in `execution.scope`, so other
  revisions check out only that (`--workspace sparse`): seconds, not minutes.
- When it may read anywhere but what changes it usually lives in a few places,
  name those in the definition's `relevance`: globs relative to the project,
  such as `["db/schema.rb", "app/models/**"]`. They are hints, not a scope:
  they never limit what it reads, and nothing fails when they're wrong. A sweep
  samples the changes that touch them, plus one in ten that don't; if one of
  those changes the projection (`changedOutsideHints`), widen the hints.
  Without `relevance`, a built-in extractor uses its default for its inputs
  (`projections extractor view <id>` lists it) and a custom one is swept on
  every change.

To debug it directly, pipe a request in:
`echo '{"protocolVersion":0,"projection":{"id":"x","definition":{}},"repository":{"root":"."},"capabilities":{"trusted":true,"network":false}}' | node --require "$(projections __node-require)" .github/projections/<id>/extract.mjs`
(for Python, `PYTHONPATH="$(projections __python-path)" python3 .github/projections/<id>/extract.py`; in PowerShell,
set `$env:PYTHONPATH = projections __python-path` and run `python`). In a
definition, write `python3`: the runner runs a bare `python3` or `python` with
the machine's Python 3, including `python` or `py -3` on Windows.

## Built-in renderers

Set `"renderer"` in the definition (or `projections init <id> --renderer
NAME`) to one of the renderers this CLI includes:

- `graph`: Graph (also named `graph-horizontal`, `dag`, `architecture`, `infrastructure`, `dependencies`)
- `file-packing`: File packing (also named `treemap`)
- `dependency-injection`: Dependency injection
- `code-statistics`: Code statistics
- `api`: API
- `database`: Database (also named `schema`)
- `runtime-policy`: Runtime security policies
- `agentic-workflows`: Agentic workflows
- `github-actions`: GitHub Actions
- `text-diff`: Text diff
- `gallery`: Gallery

Each presents the schemas the extractors above pair it with;
`projections extractor list` shows every built-in extractor's schema and
renderer, and `projections show -p <id> --png FILE` shows how one draws your
extraction. A definition naming an unknown renderer shows the host's table
view, with a notice.

## Custom renderer

A custom renderer is web development: an npm package in `<id>/renderer/`
written in TypeScript and React with one dependency, `@githubnext/projections-sdk`.
Build on the renderer kit (the shell, comparison model, step timeline, layout
and status components the built-in renderers use): `@githubnext/projections-sdk/kit`
is its framework-free half, `/kit/react` its React components and hooks, and
`/kit/react.css` their styles. Use it rather than your own markup and CSS: the
kit already meets the checks the host holds every renderer to. The starter has
no stylesheet: compose views from the kit's components (`ContentView`, `Group`,
`CardGrid`, `EntityCard`, `Facts`, `ValueList`, `Fields`, `Stack`, `Inline`,
`Text`, `Chip`, `Chips`) and their props (`Facts` for properties and settings,
`ValueList` for value lists with inline change marks instead of pills, and
`Text variant` for type roles like `title`, `label` or `meta` instead of sizes;
`font="code"` on a value that is code),
and for an inline style they don't cover use `token` (`token.space(2)`). For
items with comparable properties (a row per item, a column per property), use
the kit's `DataTable` rather than hand-built table markup: sortable headings
held in the host's controls (`tableSortControls`, `useTableProps`), a frozen
first column, value-change pills and one line per boundary, as the checks
expect.
`ContentView` sets its cards and tables in from the frame by the same stage
padding on all four sides, as every host expects; don't pad or margin around it. The
checks fail on any color, font size, spacing or radius that isn't a theme
token, and name the token to use. `/renderer` is the host protocol client
underneath it (`/renderer/react` its React hooks), `/vite` the build,
`/testing` the checks and `/schemas` the document types. It needs Node and npm,
like any front end. (npm 11 may warn that esbuild's install script isn't covered by
`allowScripts`; the build doesn't need it.) `@githubnext/projections-sdk` isn't on
npm yet: `package.json` depends on the tarball attached to the CLI's GitHub
release, by URL, at `projections --version`; keep the two at one version
(`projections doctor` warns when they differ). If `npm install` can't download
it, the person can build it from a Git submodule
([Install @githubnext/projections-sdk](https://github.com/githubnext/projections/blob/main/docs/guides/develop-a-renderer.md#install-githubnextprojections-sdk));
never replace it with a `file:` link to a package directory. A local tarball
lives in the repository (`init` copies one from outside into the package's
`vendor/`); a `file:` path out of it installs only on this machine, never in
CI (`projections doctor` warns).

**Declare what it does first**, in `vite.config.ts`: `rendererConfig({view:
'src/view.tsx', name, title, comparisonModes, capabilities})` is the only
place the renderer says what it does, and the host and the checks read it from
there. `comparisonModes` lists the modes it draws, `'diff'` first. In
`capabilities`, declare `drawsRelationships: false` when it deliberately draws
no relationships, or shows them only as nesting or order; otherwise the
`relationships` check expects every relationship drawn and marked. The other
capabilities (`hover`, `filter`, `annotations`, …) are off unless declared,
and the kit declares the ones it implements.

```sh
cd .github/projections/<id>/renderer
npm install
npm run build        # writes dist/index.html and dist/renderer.json; commit dist/
npx playwright install chromium   # once
npm test             # builds, then runs the renderer checks on every scenario; keep them passing
npm run workbench    # for the person: the scenarios and checks in a browser
npm run dev          # beside it: hot updates in the workbench while it runs
```

`npm test` and the workbench run the `projections` CLI. If it isn't on `PATH`,
set `PROJECTIONS_CLI` to its path; otherwise both fail with
`spawn projections ENOENT`.

`scenarios.json` is renderer-only data: extractions (or before/after pairs)
for developing and checking the renderer, including cases the repository's
history doesn't have yet (an empty extraction, a very large one, every kind of
change). Start them from real output (`projections show v1 -p <id> --trust
--json`), and test the projection itself against real history pairs, not
scenarios. `npm test` and `projections check` run the checks the host holds
every renderer to. Show the person the renderer in the viewer, on real
extractions or on a scenario (`open_projection` with `scenario`, or
`projections view show -p <id> --scenario <id>`): the viewer builds a custom
renderer while it shows it. The workbench (`npm run workbench`, or
**Projections: Open Renderer Scenarios…** on the package in VS Code) updates
on every edit and runs the same checks (**Run checks**, ⌘E / Ctrl+E). In VS
Code, the projection's tab shows the renderer with real extractions; with the
tab open in a trusted workspace, saving a renderer source runs the package's
`npm run watch` as a background task (errors in Problems, its state on the
Definition view's Renderer row) and the tab reloads the renderer, so the
person needs no watch process of their own.

**Build diff mode first.** A comparison opens in diff when the renderer has
it, and it is the view people review changes in: one static picture of the
union of both revisions, in the renderer's own form, with everything added,
removed or changed marked where it is. Get it right, then add side by side and
animated from the same view if time allows. The starter does this:
`src/diff.tsx` is its diff, `src/view.tsx` its other modes, and
`vite.config.ts` declares `comparisonModes: ['diff', 'side-by-side',
'animated', 'swipe']` (diff first). In diff mode (`props.diff`):

- `diffModel(model)` lists every entity of either revision once (`entity`
  is After's version, or Before's for a removed one; `fields` says what
  changed) and every relationship (one rewired between other entities is two
  parts, its old one removed and its new one added). Lay the union out once,
  close to After's layout, with nothing overlapping.
- Spread `changeMark(change)` on each element that has `data-entity-id`, with
  the kit's `pk-region` class (HTML) or `pk-diff-shape` (SVG): the kit fills
  and edges it in the change's hue, and strikes a removed item's
  `pk-diff-text` through. Show changed values inline with `ValueChange`
  (old struck through, then new).
- Draw no summary line in any mode: the host's summary bar, along the bottom
  of the view, counts each kind with its changes. Name the kinds in your
  domain's words with `nouns` in `src/view.tsx`'s `options` (`false` hides a
  kind's count, such as containment drawn as boundaries;
  `{noun, distinct: item => key}` counts items that share a key once, such as
  a tool's several schemas), and state what
  counts can't say (`2 breaking changes`, `1 newly enforced`) as `facts`
  computed from the document, each with the IDs it filters to.
- A quantitative view takes its scale and order over both revisions
  (`useSharedScale`, `useSharedOrder`), marking scaled elements with
  `scaleAttributes(name)` and ordered lists with `orderAttributes`, so a value
  has one size and place in the diff and either held pane.
- Say every change in words too (`ChangeFooter`, `sr-only` text), and let the
  marks follow `emphasis(row)`, so highlighting off draws the union plain.
- `projections check` warns when a renderer has no diff mode, and its
  `diff-changes`, `diff-neutral`, `diff-clipping`, `stable-layout` and
  `status-text` checks hold the diff to these rules.

**Fold what didn't change, from the first version.** Most of a real
comparison is unchanged: drawn whole, a small change is lost in thousands of
pixels of the rest of the system, and `--focus changes` only moves the view
to it, leaving everything drawn. The host's Changes scope shows a comparison's
changes and the items around them, and comparisons open on it, but only in a
renderer that declares it honors the scope (`changesScope`); any other opens
on All, everything. Pick one way in the first version:

- Cards or a canvas: `scope: {layout: 'subset'}` in `src/view.tsx`'s
  `options`. In every mode, diff included, the kit gives `View` a `model` of
  only what the scope shows, so the layout shrinks to the change, and declares
  `changesScope` for you. The starter does this. `parts: 'whole'` keeps a
  shown item's contained parts, for a card that draws them inside it.
- A list: fold each run of items the scope leaves out into one row that opens
  in place, with `useFolds` and `Fold` from `/kit/react`, and declare
  `capabilities: {changesScope: true}` in `rendererConfig`. Fold the union
  (`diffModel`), so both revisions fold alike, and fold the same way in every
  mode the scope reaches. Without a scope (All, or one extraction) `useFolds`
  lists every item:

  ```tsx
  const diff = useMemo(() => diffModel(props.model), [props.model])
  const {entries, expand, collapse} = useFolds(diff.entities, item => item.id, props.scope)
  return (
    <ContentView>
      <Stack>
        {entries.map(entry =>
          entry.type === 'fold' ? (
            // "12 unchanged services": `Fold` adds "unchanged" to the noun itself.
            <Fold
              key={`fold:${entry.key}`}
              count={entry.items.length}
              noun="services"
              open={entry.open}
              onToggle={() => (entry.open ? collapse : expand)(entry.key)}
            />
          ) : (
            <EntityCard
              key={entry.item.id}
              id={entry.item.id}
              label={entry.item.entity.label}
              selected={props.selectedId === entry.item.id}
              onSelect={props.onSelect}
              change={entry.item.row}
              mark={entry.item.change}
              emphasis={props.emphasis(entry.item.row)}
            />
          ),
        )}
      </Stack>
    </ContentView>
  )
  ```

- A table: `DataTable` with `useTableProps(props)` folds its rows already;
  declare `capabilities: {changesScope: true}`.

The drawn comparison (`projections compare … --png`) opens on the Changes
scope; check that the change is easy to find in it, and that the viewer's All
still draws everything.

The renderer has no entry of its own: `vite.config.ts`
(`rendererConfig({view: 'src/view.tsx', …})`) declares its capabilities once
(above), and the build generates the entry that mounts `src/view.tsx`'s `View` with
them in the kit's shell, along with that module's `options` (`nouns`, `facts`,
`controls`). The shell gives `View` `RendererProps`:
`model` (rows pairing each entity across the comparison), `diff`,
`schedule`, `progress`, `emphasis(row)`, `selectedId`, `onSelect`,
`comparing`. Rules the checks enforce in every mode:

- Animated: time every change by its own step, so nothing moves while the host holds
  between steps. `const timeline = createStagedTimeline(model, schedule)`
  gives, for an entity row's `id`: `presence(id, progress)` (opacity 0-1),
  `local(id, progress)` (progress through its own step; pass it to
  `current(row, local)` for the version to draw) and `rowPresence(id,
  progress)` (`{size, opacity}` for list slots). These take entity IDs only.
  For relationships, `timeline.at(progress)` gives `{from, to, mix}`: the two
  stages the frame lies between; `timeline.relationships(timeline.stages[k])`
  lists those present in stage `k` as `{row, from, to}` (entity row IDs).
  Fade one present in only one of the two stages by `mix`. The starter's
  `src/view.tsx` does exactly this for each card's outgoing relationships.
- Look at the animation frame by frame, not at its endpoints: draw frames
  across each step's window (`projections compare v1..v2 -p <id> --trust
  --definition-revision working-tree --progress 0.42 --png /tmp/f42.png`,
  0.02 apart, finer around a bad frame), forward and backward. Nothing
  collides, flies in from an unrelated place or changes size or framing
  mid-step, and a relationship comes and goes with its cards.
- At progress 0 and 1, and whenever highlighting is 0, nothing is emphasized:
  both endpoints look like plain extractions. Use `emphasis(row)`.
- State change status in words (`ChangeFooter`, `ChangeStatus`) in space that
  is always reserved, never by color alone. A card's status belongs in a footer
  band across the bottom. Pass `change` and `emphasis` to `EntityCard` to draw
  it, rather than placing status text at the bottom of the card yourself.
- Put `data-entity-id` on every selectable element; wrap identifiers (IDs,
  paths, kinds) in `Identifier`, or pass a component `font="code"`, so they use
  the monospace font.
- Draw relationships and put the relationship's ID in `data-entity-id` on
  what draws each one, as for entities (the starter does, in each card), so
  they can be selected and the checks see them (the `relationships` check
  fails when none is marked), unless it declares `drawsRelationships: false`
  (above).
- Put `data-entity-id` on the element that draws the item's visible edge (its
  **unit**, or **item**; mark it `data-projections-unit` where entity elements
  nest). Hover, keyboard focus and selection rings are the renderer SDK's,
  drawn as styling on that element: an outline inside an HTML unit's border,
  or, in SVG, the stroke of the shape you mark `data-projections-edge` (the
  card's surface, a circle; `data-projections-edge="line"` for a
  relationship's path, which is highlighted as the line itself, never
  outlined; `data-projections-edge="fill"` for an arrowhead, and
  `data-projections-ring-with="<id>"` on a piece drawn in another layer). Draw
  the edge as a border (not an outside box-shadow), keep positioned children
  from painting over it, draw no ring, outline or selection border of your
  own, and tint parts inside a unit rather than outlining them. The `rings`
  check holds every unit to this and names the element to mark when it fails.
- Draw no title or counts: the host shows them, so content starts at the top
  of the frame (mark a content region with `data-projections-content`).
- Accent and focus colors are only for focus and selection; change colors only
  for change status. For domain meaning that isn't a change (a tool that only
  reads, a privileged write), use the kit's `tone` (`quiet` or `flag`) on
  `Text`, `Chip` and `DataTable` rows, or `toneAttributes`, rather than a change color,
  a dashed edge or opacity. No horizontal scrolling at 390 px. No network: the
  sandbox blocks it, so bundle every asset.
- Never nest change colors: only the innermost changed elements are colored. A
  modified card, row, table or boundary that shows changes inside it (added and
  removed pills, an old and a new value, changed cards) stays neutral, with at
  most a neutral edge and band; never an amber fill or edge around green and
  red. Its status words (`Added`, `Modified`) keep their change's hue. The kit's components do this when changed parts carry
  `data-change`; mark anything drawn over an item instead of inside it with
  `pk-holds-changes`. The `nested-accents` check fails any change or accent
  color drawn inside another.

### Visual craft

People scan a projection in seconds. The checks hold a renderer to the theme's
tokens, but they can't tell whether it reads well:

- **Sans by default, monospace for code.** Use monospace only for what a person
  would type or search for: identifiers, paths, versions, expressions and
  commands. Labels, prose, counts and descriptions ("each run's OS", "8 run
  steps") stay in the sans font, even beside code. Plain `Text` and the kit's
  value components are sans unless told otherwise, so say so where a value is
  code: `font="code"` on `ValueChange`, `ValueList`, `RelationshipItem`, `Fact`
  and `Tag`, `valueFont="code"` on `Facts`, `titleFont` and `subtitleFont` on
  `EntityCard`, and `Code` (or `Text variant="code"`) for code inside words.
  `Fields` sets raw data keys and values as code already.

  ```tsx
  <EntityCard
    id={id}
    label="Embed payload"
    subtitle="GET /api/embeds/{embed}"
    subtitleFont="code"
    selected={selected}
    onSelect={onSelect}
  >
    <Facts>
      <Fact label="Handler" font="code">EmbedController@getPayload</Fact>
      <Fact label="Middleware">
        <ValueList label="Middleware" font="code" items={[{key: 'throttle', label: 'throttle:60,1,embeds'}]} />
      </Fact>
      <Fact label="Cache">
        <ValueChange variant="text" before="5 minutes" after="1 hour" />
      </Fact>
    </Facts>
  </EntityCard>
  ```
- **Chips are rare.** Use chips or pills for a few distinct items to pick out
  or select, such as tools, services or tags (about five in a card at most).
  Show values, settings and versions as key-value text, and lists as
  comma-separated text. Mark a changed item inline (in its change hue, struck
  through when removed) rather than bordering every item. If most of a card is
  bordered, it's too loud. Keep the kit's spacing between chips so nothing
  touches.
- **One emphasis per line.** Beyond plain text, a line gets one treatment:
  bold, code or a color, not all three. A template placeholder is muted code,
  not colored and wrapped in brackets. Color means a change, focus or a
  category, never decoration.
- **Don't repeat what a heading says.** A cell shows only what its row and
  column headings don't, such as a mark or the values that differ. Put facts
  every item shares once, above the items, as a quiet key-value list.
- **Let the title lead.** Give each card one title, with its kind (a muted
  word like "Job" or "Service") above it and at most one muted line below.
  Everything else in the card is quieter. A count or note belongs beside a
  label, never alone on a line.
- **An icon says what kind of thing, and only that.** A projection is mostly
  text, so a small icon lets the eye land on what kind of thing changed before
  reading. Use the SDK's subjects (`subjectIconNames`: `route`, `command`,
  `package`, `table`, `schema`, `event`, `job`, `host` for a service, and the
  rest) in two places only: before a group's title (`Group` `icon`) or before
  a card's kind word (`EntityCard` `icon`), muted and beside the word, never in
  place of it. Rows, values, chips, table cells and statuses get none, and a
  card has at most one. When every card of a view is one kind, put the icon on
  its group's title rather than on each card. Pick a subject only for a kind
  you know; never guess one from a data field's name.
- **Density.** Group related facts, separated by space rather than rules. Line
  values up in a column. Prefer fewer, fuller lines to many short ones.
- **Built-ins that read well:** `database` (names and types, no pills), the
  `graph` and `dependency-injection` cards (kind over name) and
  `runtime-policy` (titled bands, tables, muted detail lines).

**Look at it before the person does.** Draw a real change in diff mode
(`projections compare <before>..<after> -p <id> --trust --definition-revision
working-tree --png /tmp/<id>-diff.png`), view it in the workbench at phone
width and in dark mode, and check:

1. Can you tell titles, labels and values apart without reading them?
2. Is anything bordered that isn't selectable or changed? Are there more than
   about five chips in a card?
3. Is all monospace text code, and all code monospace?
4. Does any line mix more than two treatments (font, color, weight)?
5. Does any cell, row or label repeat what a heading already says?
6. Does anything touch, overlap or sit alone on a line without a label?
7. In the diff, is change color only on what changed?
8. In the diff, does every modified item show its old and new value, not only
   that it changed?
9. Is every icon before a group's title or a card's kind word, never in a row?

Fix what fails, redraw and check again before showing the person.
`projections check` catches some of these: `touching`, `repeated-headers`,
`status-bands`, `unchecked-surfaces`, `changes-shown` and `subject-icons` fail, and `chip-density`, `mixed-treatments` and `code-font` (code such as a path, `Class@method`, a `--flag`, a `snake_case` or dotted name, a `key:value` expression or a version in the sans font, or several words of prose in monospace) report craft notes as warnings. Fix each note, or tell the person why you kept it.

## Comparator

Leave `comparator` out of the definition unless the default comparison
misses what a change means. Configure the default one first for order:
`{"comparator": {"options": {"order": {"by": "dependents", "direction": "descending"}}}}`.
Write a custom one when the domain knows something about change that the
extraction can't say alone, because only the comparator sees both revisions:

- **Verdicts:** summaries and metadata such as "breaking" or "scope
  broadened" (keep the baseline's changes; add `summary` and `metadata`).
- **Identity:** a removed and an added item that are the same thing (moved
  or renamed): replace the two changes with one `declared` change, or use
  `split` and `merge`.
- **Order:** reorder `baseline.steps` so the story is told in the right
  sequence.

Every renderer and view then shows it, with no renderer change. A custom
comparator is a **comparator file**, `<name>.comparator.yaml`: YAML declarations
and CEL expressions (its comparator rules) over the default comparator, run sandboxed (no files, network, clock or
randomness). `identity` passes pair items the default matching left
unmatched (by a `key`, or the IDs items `claims`); `classify` writes a
`summary` and an `annotation` per change; `steps` ranks steps (`rank`) or
gathers changes into new ones (`add`); `metadata` adds values. Expressions
see `before`, `after`, `options` and `baseline`; `change.varied` lists the
volatile values that differ (`{path, within, generated, because}`, `[]` when none;
`generated.only(change, ['model'])` finds model-only regenerations), and changes
that only varied within tolerance skip `classify` and steps; `variables` name values and
`functions` name typed expressions. Comparator files are checked when they load, with
each problem's line and column (`projections check -p <id>`). The Engine
still rejects a comparison that hides or invents a change. This comparator
file tells steps that touch the listed IDs first:

```yaml
format: projections.comparator
version: 0
variables:
  - name: first
    expression: 'has(options.first) ? options.first : []'
steps:
  rank: 'change.id in variables.first ? 0 : null'
```

Every item has `data` (`{}` when absent), and `classify` binds `item` (the
after item, or the before one when removed). Chained ternaries are a smell:
the check warns at three, and `match(kind, {'a': x, …}, default)` (a table),
`collect({cond: 'tag', …})` (what holds), `cond({c1: v1, …}, default)`
(ordered conditions), `template('{name} moved', {'name': n})` (text) or a
named function read better.

You MUST write tests beside the comparator file: `<id>.comparator.test.yaml` for
`<id>.comparator.yaml` (`projections init <id> --comparator custom` scaffolds
both). Each case gives `before` and `after` (fixture files relative to the
test file, `{extraction: {...}}` inline, or `{revision: HEAD}`) and states the
output you intend, before you write the comparator that produces it:

```yaml
format: projections.comparator-tests
version: 0
cases:
  - name: listed changes come first
    before: fixtures/before.json
    after: fixtures/after.json
    options: {first: ['service:billing']}
    expect:
      order: ['service:billing', 'service:web']
      changes:
        - {item: 'service:billing', status: modified, summary: 'Billing now retries.'}
      metadata: {verdict: breaking}
  - name: rejects bad options
    before: fixtures/before.json
    after: fixtures/after.json
    options: {first: 1}
    expect: {error: 'invalid options'}
```

Prefer partial expectations that say what the comparator is for: `order`,
`steps` (every step, with the `kind`, `summary` and `changes` you list),
`changes` (each selects one change by `item` or `id`), `count`, a subset of
`metadata`, or `error`. Add `snapshot: snapshots/<name>.json` for regression
over the whole comparison; `projections check -p <id> --update` writes it.
Run `projections check -p <id> --no-render` until the step "Comparator
tests" passes; a failure names the expectation, its line and column, and a
diff. Add `--coverage` to see the functions, expressions and decision outcomes
no case runs, by line, and add cases for the ones that matter. Never edit a snapshot or an expectation just to make a failure go away
without understanding it. In VS Code, the person sees and runs the same cases
in the Testing view.

Logic that needs a compiler or a resolver (type assignability, resolved
versions) belongs in the extractor, as facts in `data`; the comparator compares
them. Reference:
https://github.com/githubnext/projections/blob/main/docs/design/declarative-comparators.md

Examples of each kind:
https://github.com/githubnext/projections/blob/main/docs/guides/comparators.md

## Structural rules

When the person states a constraint on the system ("the UI never depends on the
database", "every route is authenticated"), write it as a rule over one
extraction, in `.github/projections/<id>.rules.yaml` beside the definition, and
the projection step enforces it. Name the sets a rule constrains as selectors,
keep shared data in tables, and prefer the fixed bodies a reviewer reads without
CEL: `never` (no such relationship, `reach: direct` or `transitive`), `only`
(every relationship in `scope` matches an `allow`ed form), `values` (`none-of`
or `subset-of` in a list field), `no-cycles` and `same-value`; `must` with a CEL
`expression` and `message` covers the rest. Select by `name` and `path`, not by
IDs that encode extractor details.

```yaml
format: projections.rules
version: 0
selectors:
  entities:
    ui: {description: The UI packages., path: 'packages/ui/**'}
rules:
  - id: ui-never-reaches-db
    description: The UI never depends on the database layer, directly or not.
    enforcement: required # or advisory: reports without failing
    never:
      select: {from: ui, to: {name: '@acme/db'}, via: {kind: dependencies}}
      reach: transitive
```

Write `<id>.rules.test.yaml` beside it (format `projections.rule-tests`): each
case is one small extraction and, per rule, its `outcome` and every violation by
its keys. Every rule needs a case where it fires and a conforming witness (an
item it judges and doesn't report). `projections check -p <id> --no-render` runs
the tests and the rules; `projections enforce -p <id>` explains each violation.
Existing violations the person accepts become exceptions under the rule, each
with a `reason` the person agrees to: `projections enforce -p <id> --record
--add` appends them with empty reasons to fill in, and `--record` alone removes
the ones that no longer apply. Never add an exception to make a failure go away
without the person's say. Reference:
https://github.com/githubnext/projections/blob/main/docs/contracts/structural-rules.md

## Definition

```json
{
  "id": "service-map",
  "title": "Service map",
  "extractor": {"command": ["node", ".github/projections/service-map/extract.mjs"],
                "sources": [".github/projections/service-map/extract.mjs"]},
  "renderer": "graph"
}
```

A custom renderer is `{"bundle": ".github/projections/<id>/renderer/dist",
"sources": [...]}`; a custom comparator is the comparator file's path,
`".github/projections/<id>/<id>.comparator.yaml"`, or `{"file": ..., "options":
{...}}` with options (an object without `file` is the default comparator).
Comparator files must end in `.comparator.yaml`.
`sources` list the files whose content belongs to each part, so a comparison
can tell you when a revision changed it. Optional: `execution` (`timeoutMs`,
`environment` allowlist, `determinism`, `scope`), `inputs`, `correspondence`
(renames), `relevance` (globs a sweep samples changes by), `presentation`
(initial viewer settings). `environment.json` in the
definition directory is the environment file, never a definition.

## When something fails

- `requires --trust`: the projection runs repository code; add `--trust`.
- Extractor errors include its exit status and stderr; run it directly as
  above.
- `Renderer bundle ... must contain index.html`: build the renderer
  (`npm run build` in its package).
- `projections validate FILE` checks a saved extraction or comparison.
- `projections doctor` lists what this checkout is missing, running nothing.
