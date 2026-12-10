# Projection review loop

Code review of Math-To-Manim is a loop. Project the change, revise from that
picture and from the review findings, then project the revision. Stop when the
pass is clean.

This is the review of the repository's structure: the provider silos, their
stage tables, Astra's review modes, and the Mythos resumable stops. It sits
beside Codex review comments and `python -m pytest`. It does not replace a
Jev checkpoint or a rendered film. Jev stays advisory unless someone opts into
`--review-mode gated`, and a projection is not a render.

## Projections

| Projection | What it shows | Why it is here |
|---|---|---|
| `film-pipelines` | One node per provider silo (Astra, Fable, Mythos, Sol, Grok, GLM, MiMo, Argon, Neon, Prime, Studio), the stages declared in that silo's table, Astra's `advisory` / `gated` / `off` review modes, and the two Mythos resumable-stop gates | This is the system a maintainer draws when explaining the repo. A stage added, reordered, or rewired shows up as a change. A login failure or usage limit shows up as an exception on both stop gates. |
| `python-dependencies` | Python projects and the packages their pyproject and lockfiles resolve | Dependency changes are a regular part of review, and a 90-day sweep ranked this `rare` (8 of 20 sampled changes, 4 of them version-only). |
| `workspace-dependencies` | The Node package that pins the Codex SDK (`package.json`) | The Astra runtime is that package. The same sweep ranked it `rare` (3 of 4 sampled changes). |

`film-pipelines` reads `pyproject.toml` and `src/**/*.py` with the Python
`ast` module. It does not import the packages, so a stage is whatever the
stage table assigns, not whatever a live run happens to do. Neon and Prime
have no stage table; their stage nodes are the string literals assigned to
`status.stage`, marked `confidence: inferred`, and they are not put in a
false order. Names built with an f-string, such as Prime's
`render-{runtime}`, are left out.

Two required rules judge one extraction:

- `mythos-stop-gates-match`: the harness stop record and the CLI exit 3
  handler name the same exceptions.
- `stages-do-not-cycle`: declared `then` edges do not loop.

The gate rule checks that the two sites agree. It does not decide which
exceptions belong in the set. A review finding does that. On the commit Codex
reviewed in pull request 121, both gates agreed and both omitted
`BackendAuthError`, so the rule passed and the finding is what kept the pass
open.

## The loop

1. Name the change as `BEFORE..AFTER`. For a pull request that is the base
   and the head. For a revision of a review comment, it is the reviewed
   commit and the commit that answers it.
2. Put each open finding in a findings file. A finding names the entity and
   relationship ids the picture must contain once the revision lands. Codex
   comments are findings. `docs/projections/pr-121-findings.json` is the one
   from pull request 121.
3. Project the change:

   ```bash
   python scripts/projection_review_loop.py \
     --before BEFORE --after AFTER \
     --findings path/to/findings.json
   ```

   The script compares `film-pipelines`, `python-dependencies`, and
   `workspace-dependencies`, prints every added, removed, or modified id, and
   checks the Mythos gate signatures on the after picture.
4. Revise the code from two sources: the picture (what structure actually
   moved) and the findings (what the reviewer said is missing or wrong).
   Keep the revision inside that shape. A formatting change should not move
   the picture.
5. Mark a finding `resolved` only after the revision is committed, and set
   `resolvedBy` to that commit. Project `BEFORE..AFTER` again, where `AFTER`
   is the revision.
6. Stop when the script prints `Clean`. That means every finding is
   `resolved`, the after picture contains the entities and relationships the
   finding required, and the two Mythos gates have the same signature.
   Anything else is another revision.

`projections check -p film-pipelines --trust` is the local check for the
projection itself: definition, a second identical extraction, scope, rule
tests, and the structural rules. `python -m pytest` covers the extractor and
the clean-pass rules.

To look at one pair in the viewer:

```bash
projections view show -p film-pipelines \
  --before BEFORE --after AFTER \
  --trust --definition-revision working-tree
```

Bookmarks for the pull request 121 pair and for the dependency changes the
sweep kept are in `.projections-bookmarks.json`.

## What was run

CLI: Projections 0.4.0, the `gh-projections-linux-amd64` release asset.
`sha256sum --check` reported the asset OK. `gh attestation verify` against
`githubnext/projections` succeeded; the attested subject digest for that
asset is `328d70361bf13367f77cb3648076d1244d6d60a5a9f15bf6b5e376d31247927b`,
which is the digest of the installed binary. The asset was built from
`githubnext/projections` tag `v0.4.0`. The fork
`HarleyCoops/projections` has the same tag. Nothing was installed from
source, and `--trust` was not used to run the fork.

`projections check -p film-pipelines --trust` passed: 72 entities, 67
relationships, schema `graph/v0`, a rerun matched, scope `pyproject.toml` and
`src` verified, 4 rule-test cases passed, and both structural rules passed.
The working tree at that check was the projection added on top of `7c4cd77`.

A 90-day sweep (`--since 90d`, 88 first-parent changes from 2026-09-11)
ranked `film-pipelines` `rare`: 20 sampled of 34 touching, 5 changed, 0
failed. The five changes were pull request 121 (5 entities and 8
relationships added on the merge), the Prime silo, the Studio question-to-MP4
commit, the Studio silo milestone, and the Mythos stage-table commit. No
cell failed.

The review loop was run on pull request 121, the Mythos usage-limit stop.

Reviewed commit `3ee39d46` (parent `7fc6d41`), with the Codex finding still
open. Exit 1. `film-pipelines` added the two gates and
`BackendLimitError` and `CoderUnavailable` only. Both gates had the signature
`BackendLimitError,CoderUnavailable`. `BackendAuthError` was absent.
`python-dependencies` and `workspace-dependencies` had 0 changes. The script
reported the finding open and the three expected ids missing. That matches
the Codex comment on
`src/mythos/harness.py`: include `BackendAuthError` in the manifest stop and
in the CLI handler.

Revision `ef4fa00` ("a login failure is a recorded, resumable stop"), with
the finding marked resolved. Exit 0. The picture added
`exception:mythos:BackendAuthError`, modified both gates, and added the
`includes` edge from each gate to that exception. Both signatures were
`BackendAuthError,BackendLimitError,CoderUnavailable`. The dependency
projections again had 0 changes. The script printed `Clean`.

The rest of the pull request, `ef4fa00..91f2934` (the resume follow-up and
the merge from main), was projected with the same resolved finding. Exit 0,
and all three projections reported 0 changes. The stop picture stayed put.

The renderer drew those two diffs. The reviewed commit shows the two new
gates and the two exceptions, with `BackendAuthError` not in the picture.
The revision shows `BackendAuthError` added and both gate signatures updated.

## Trust

`--trust` was used. It was limited to `film-pipelines`. The extractor that
runs is `.github/projections/film-pipelines/extract.py`. It reads the file
list Projections supplies, parses those files with `ast` and `tomllib`, and
writes entities and relationships. It does not import Math-To-Manim, start a
process, read the environment, or use the network. The review script passes
`--trust` only on that compare. The two dependency projections are built-ins
and were compared without it. The 90-day sweep of `film-pipelines` also
passed `--trust`, for the same extractor.

## CI, not applied

No workflow file was edited. A projections step would close the loop on pull
requests: CI would upload the extractions, and `projections compare --ci`
would show the structural diff next to the findings file.

The adopted projections only read files. A separate workflow keeps the
existing test job's checkout and matrix alone. `film-pipelines` runs
repository code, so the step needs `trust: true`, `contents: read`, and no
secrets. The action's `trust` input says to leave it false unless every
projection that needs the step requires it and the workflow cannot write.
This workflow would project the dependency pictures too, and they do not
require trust, so turning trust on is a decision: it is required for the
silo picture, and it also lets that same job run the extractor from the
pull request.

```yaml
name: Projections
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  project:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - uses: actions/setup-python@v6
        with:
          python-version: "3.12"
      - uses: HarleyCoops/projections@v0.4.0
        with:
          trust: true
```

`HarleyCoops/projections` carries tag `v0.4.0` and `action.yml`. The action's
default `cli-repository` is still `githubnext/projections`, so the job
installs the published CLI unless `cli-repository` is set to the fork.
`comment: true` was left off; it posts a pull request comment and needs
`pull-requests: write`.

GitHub Actions projections were swept and not adopted. `ci.yml` changed on
3 of 9 sampled changes (`rare`). The film workflows were added once each
(`paper-film`, `pi-film`, `lesson-pages`) or not swept (`quasi-riemann-film`
touched 1, `smoke` touched 1, `dependabot-automerge` touched 0). Adopt
`github-actions-jobs-ci` later if workflow shape should be part of the same
loop. That adoption is a projections definition, not a workflow edit.
