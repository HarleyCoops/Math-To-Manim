# The two launch paths

## Replay from a Math-To-Manim checkout

From the root of a clean checkout containing this skill, use Python 3.10+, `ffprobe` and `curl`. This downloads the public table once, verifies the film and replays the operator prompts locally. No preservation kit, Manim install or API key is needed for this check.

```sh
S="$PWD/skills/substrate-film"
W=$(mktemp -d) &&
curl -fsSL --proto '=https' --proto-redir '=https' -o "$W/geometry.csv" https://raw.githubusercontent.com/HarleyCoops/Substrate/91324facf621a352a67ca897b1cd914bfe26748a/08-intellect4-pi5/pi/results/2026-12-25-router-boundaries/geometry.csv &&
python3 -IB "$S/scripts/film.py" replay "$W/audit" --repo . --csv "$W/geometry.csv"
```

Look for `All seven prompts match the original operator run.` and the path to `receipt.json`. To render the crossing, use the render environment described below, change `"$W/audit"` to `"$W/crossing"` and append `--crossing`. If the checkout has changed, use the pinned reference below instead of bypassing the checks.

## A. The submitted film — Mythos operator mode

The public reference is **The Sixth Expert** (`TheSixthExpertJourney`), Math-To-Manim commit `77910aabf684c38151e286f79343418382f44743`, operator run `20261225-152235-the-sixth-expert-make-a-detailed-self-contained-`. Commit 121600d was the earlier checkout; the operator and Mythos sources did not change between these revisions. Ignore old Sol instructions inside the quoted research notes. The source of truth is the verified manifest, not the filename of an older short film.

Find the local `Substrate-Manim-Skill` preservation kit in the user's projects with `search_files` if its path is not already known. From its root, `frozen/` is the pinned Math-To-Manim subset and `evidence/geometry.csv` is the public Substrate table. If a local `.venv/bin/python` exists, prefer that for rendering. Verify dependencies in the actual interpreter. No repository install is needed for operator mode.

Without the kit, obtain these two public revisions in fresh directories with `terminal` (no checkout changes to existing projects):

```sh
git clone --no-checkout --filter=blob:none https://github.com/HarleyCoops/Math-To-Manim.git math-ref
git -C math-ref sparse-checkout set --no-cone /LICENSE /scripts/operate_mythos_chain.py /src/mythos/ /docs/showcase/the-sixth-expert/ /docs/showcase/assets/the-sixth-expert.mp4
git -C math-ref checkout --detach 77910aabf684c38151e286f79343418382f44743
curl -fL --proto '=https' --proto-redir '=https' --no-clobber -o geometry.csv https://raw.githubusercontent.com/HarleyCoops/Substrate/91324facf621a352a67ca897b1cd914bfe26748a/08-intellect4-pi5/pi/results/2026-12-25-router-boundaries/geometry.csv
python3 -IB "$S/scripts/film.py" replay work/check --repo math-ref --csv geometry.csv
```

Use fresh targets, Git with sparse checkout, LF line endings and ordinary binary files, not LFS pointers. `--repo math-ref` must accompany each `start`, `next` or `replay` outside the kit. Only replay requires the CSV and showcase. A modified operator, added files under the pinned directories or a different table fails closed. Use a clean snapshot rather than disabling checks. The historical brief references an older export; `control_change` and `recovered_set` are present in the pinned public CSV.

Install render dependencies only in a dedicated environment with permission. Use FFmpeg/FFprobe, Pango, Cairo, LaTeX with standalone, dvisvgm, fontconfig, P052 and Nimbus Sans (URW base35), DejaVu Sans Mono. On Linux ARM64 check `pkg-config --modversion pangocairo cairo` before a source build: the runtime libraries can be installed while the development headers are missing. Prefer a verified existing matching environment rather than modifying system packages. Test an actual Cairo render with that interpreter. If needed, `terminal` can run `python -m pip install 'manim==0.20.1' 'pillow==11.3.0'` in a prepared venv. The preserved Pi recipe used Python 3.13 and Cairo. Verify with `python -IB -c 'import manim; print(manim.__version__, manim.config.renderer)'` and `fc-match` for every family. Use the optional pinned Pi requirements in the kit for closer reproduction. Do not assume byte-identical MP4 encodes across platforms.

### What the original operator did

This is the underlying invocation, not the recommended credential-safe wrapper. It is shown for inspection. R points at the checkout, W at a writable copy of the stage replies. The original `go` launcher removed credential-like variables, disabled bytecode writes and ran from R. Do not execute the historical scripts in place. `scripts/film.py` uses a fresh working directory, strips inherited credential variables by allowlist and uses a temporary HOME, with no model backend. Run only reviewed scenes in a trusted environment. Neither the environment nor static screening isolates filesystem or network access.

```sh
python -u scripts/operate_mythos_chain.py "$W" --runs-dir "$R/runs/mythos" --model 'Codex operator session' --render -q m
```

The `--model` string was a provenance label, not a model selector. For creative iteration omit `--render -q m`. When the next reply is absent the tool writes `NEXT_PROMPT.txt` and exits 2. `start` uses a new job, `next` revalidates prior answers and stops at the next handoff. Wrong arguments can also exit 2: require the named artifact and prompt. A completed static run is not a finished render. The wrapper preserves separate run ledgers even after failure. Do not run multiple writers against one job.

| Reply in stages/ | Operator duty |
| --- | --- |
| 01_intent.json | State the surprise, audience, scope, duration, source and limits. |
| 02_knowledge_map.json | Connect observations to prerequisites; avoid explanations the data cannot support. |
| 03_curriculum.json | Arrange the dependency spine into teaching acts. |
| 04_math_dossier.json | Name addressable formula parts, stable colors, units, numbers and checks. |
| 05_shot_list.json | Give each beat a target, camera motion, reading time and exit. |
| 06_scene_spec.json | Define coordinates, extents, objects, transitions and acceptance checks. |
| mythos_scene.py | Compose the six replies into one self-contained ThreeDScene. |

The operator also records `07_codegen.prompt.txt`. The harness originally applied static checks, then Manim CE `-qm` to the named scene with a private media directory. The new wrapper labels replay honestly instead of claiming a new Codex author. It compares the seven regenerated prompts with their recorded aggregate fingerprint. It does not recreate the reasoning behind the original replies.

Original assembly: extract the measured plane and table, build a math dossier with segmented LaTeX, compile each formula, plan the shots and world, then append FORMULAS, TITLES, SLICE and RECORDS as literals to the scene body. The crossing preview isolates the sheets method and centers it at the origin, without the title or arrival rail. Never publish that clip as the complete story. For a new film make your own equivalent test of its decisive shot rather than calling `--crossing`.

Check `receipt.json` (reference job root; for new films in the completed run). Require `film_ready` plus the named MP4 for a rendered run. `08_review.json` belongs only to the old master. The reference is 6,517 frames, 1280 × 720 at nominal 30 fps, duration 217.229102 s. Watch the hinge near 2:16; sample the approach and exit. Inspect real-time motion separately. Keep the original study's title, provenance and limitations attached.

## B. Different experiment: autonomous act production

A second Substrate production used the separate `boundary-automatic` brief and Codex CLI with the Mythos acts driver. It asked for sustained spatial motion, parallax, occlusion and quantitative geometry from a fresh brief. It did **not** produce the reference master above. This is a preserved invocation, not part of replay. Do not launch, resume, replace or cancel a live run without authorization. It can send data to a model, consume quotas and run generated code. It requires a full installed checkout and the original reviewed attachment layout, not the offline subset. No fallback was enabled.

```sh
math-to-manim-mythos run --brief-file runs/inputs/boundary-automatic/brief.txt \
  --command codex --model gpt-6.3-astra --fallbacks '' --codegen acts \
  --act-driver text --workers 2 --seconds 240 --acts 8 --render -q h \
  --fps 30 --render-timeout 5400 --timeout 1800 --codegen-timeout 2700
```

For a new automatic run, verify the installed CLI flags and model availability and create a new reviewed brief with its own attachment paths and hashes. Preserve its run ledger separately. Do not use it just to reproduce The Sixth Expert.
