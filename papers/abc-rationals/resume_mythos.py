"""Continue a Mythos run that stopped at codegen, with a longer model timeout.

The six stage files of the run are kept as they are. The harness runs its own
tail on them: codegen, static checks, render, repair and companions.

    .venv\\Scripts\\python.exe papers\\abc-rationals\\resume_mythos.py RUN_DIR
"""

import json
import sys
from pathlib import Path

from mythos.companions import parse_companions
from mythos.harness import MythosHarness
from mythos.layout import read_manifest
from mythos.lifecycle import mark_run_failed
from mythos.manifest_schema import migrate_manifest
from mythos.stages import STAGES

run_dir = Path(sys.argv[1]).resolve()
manifest = migrate_manifest(read_manifest(run_dir))
prompt = manifest["prompt"]
first_error = manifest.pop("error", None)
manifest.pop("failed_utc", None)
manifest["status"] = {"validation": "pending", "run": "running", "stage": "codegen"}
original_stages = [s for s in manifest["stages"] if s["stage"] != "codegen"][:len(STAGES)]
manifest["stages"] = []
manifest["resume_note"] = (
    "Codegen stopped at the 900 s model timeout on the first attempt. This run was "
    "continued from its six stage files with a 3600 s timeout "
    "(papers/abc-rationals/resume_mythos.py). The stage files were not changed.")
if first_error:
    manifest["first_attempt_error"] = str(first_error)[:200]

harness = MythosHarness(timeout=3600.0, render_timeout=7200.0, runs_dir=run_dir.parent)


def stage_from_disk(stage, prior, _run_dir):
    """Give the harness the stage file that is on disk; make no model call."""
    return json.loads((run_dir / stage.artifact).read_text(encoding="utf-8")), False


harness._run_stage = stage_from_disk

# The codegen reply was longer than one CLI message. recover_codegen.py joined
# its two parts from the session transcript. Give that reply to the harness for
# the codegen call; every later model call (repair, paper) goes to the model.
joined = run_dir / "07_codegen.joined.txt"
if joined.is_file():
    real_model = harness._model
    used = {"done": False}

    # Operator corrections to the generated scene, applied as exact text
    # replacements and recorded in the manifest. (old, new, count, reason)
    OPERATOR_FIXES = [
        ("D1_E > ATOMS_EXP", "D2 - 1 > ATOMS_EXP", 2,
         "The check compared the digit count of 2^(2^90) (about 3.7e26) with 10^80 atoms, "
         "which is false and stopped the render. The caption is about the digits of K_0 "
         "itself: that count has D2 digits, so it is at least 10^(D2-1), and D2 - 1 > 80. "
         "The dossier allows the atoms comparison only against the digits of K_0."),
        ("import math\nimport random\n", "import math\nimport random\nimport re\n", 1,
         "The Lean tablet correction below uses re.split."),
        ('MONO_KW = {"font": MONO} if MONO else {}\n',
         'MONO_KW = {"font": MONO} if MONO else {}\n'
         'SYMBOL_FONT = next((f for f in ["Cambria Math", "Segoe UI Symbol", "Lucida Sans Unicode"]'
         ' if f in _FONTS), None)\n'
         'SYMBOL_KW = {"font": SYMBOL_FONT} if SYMBOL_FONT else {}\n'
         'MISSING = "ℕℝ∈∀"\n', 1,
         "The monospace fonts on this PC (Cascadia Mono, Consolas) have no glyph for the "
         "symbols N, R, element-of and for-all of the Lean file. Pango drew hex boxes."),
        ('            full = Text("|" + t + "|", color=color, **kw).scale(s)\n'
         '            full.shift(np.array([x0 + (col - 1) * cw, y, 0.0]) - full.submobjects[0].get_center())\n'
         '            body = VGroup(*full.submobjects[1:-1])\n',
         '            body, j = VGroup(), 0\n'
         '            for run in re.split("([" + MISSING + "])", t):\n'
         '                if not run:\n'
         '                    continue\n'
         '                if run in MISSING:\n'
         '                    g = Text(run, color=color, font_size=24, **SYMBOL_KW).scale(s)\n'
         '                    g.move_to(np.array([x0 + (col + j) * cw, y, 0.0]))\n'
         '                    body.add(*g.submobjects)\n'
         '                elif run.strip():\n'
         '                    lead = len(run) - len(run.lstrip())\n'
         '                    full = Text("|" + run.strip() + "|", color=color, **kw).scale(s)\n'
         '                    full.shift(np.array([x0 + (col + j + lead - 1) * cw, y, 0.0])\n'
         '                               - full.submobjects[0].get_center())\n'
         '                    body.add(*full.submobjects[1:-1])\n'
         '                j += len(run)\n', 1,
         "Lean tablet: the four symbols without a monospace glyph are drawn in a math font, "
         "each centred in its own cell of the character grid. The other text is unchanged."),
    ]

    def model_once(prompt_text, *, system_extra=None):
        if not used["done"]:
            used["done"] = True
            reply = joined.read_text(encoding="utf-8")
            applied = []
            for old, new, count, reason in OPERATOR_FIXES:
                if reply.count(old) != count:
                    raise SystemExit(f"operator fix does not match: {old!r} x{reply.count(old)}")
                reply = reply.replace(old, new)
                applied.append({"old": old, "new": new, "places": count, "reason": reason})
            manifest["operator_fixes"] = applied
            return reply
        return real_model(prompt_text, system_extra=system_extra)

    harness._model = model_once
    manifest["resume_note"] += (
        " The codegen reply came in two CLI messages (the first stopped at the output "
        "token limit); the two parts were joined from the session transcript "
        "(papers/abc-rationals/recover_codegen.py). No text was changed.")


def restore_stage_records() -> None:
    kept = [s for s in manifest["stages"] if s["stage"] not in {x["stage"] for x in original_stages}]
    manifest["stages"] = original_stages + kept


try:
    # max_repairs=0: a model repair must return the whole file, which is longer
    # than one CLI message, so a render failure is corrected by the operator.
    harness._run_chain(prompt, run_dir, manifest, render=True, quality="h", max_repairs=0,
                       companions=parse_companions("paper"))
    restore_stage_records()
    harness._save(run_dir, manifest)
except BaseException as exc:
    restore_stage_records()
    mark_run_failed(manifest, exc)
    harness._save(run_dir, manifest)
    raise
