"""Copy the paper and the manifest of the abc run into the showcase folder.

Two operator corrections are made in the copies, and both are recorded:

- the paper spells the author's name in ASCII ("Alpoge"), because the prompt
  did; the copy spells it "Alp\\"oge" (three places);
- the stage timings in the manifest were set to zero when the run was
  continued from its stage files; the copy has the timings of the first pass.

    python papers/abc-rationals/finish_showcase.py RUN_DIR
"""

import json
import sys
from pathlib import Path

run_dir = Path(sys.argv[1]).resolve()
showcase = Path(__file__).resolve().parents[2] / "docs" / "showcase" / "abc-tower-journey"

tex = (run_dir / "paper.tex").read_text(encoding="utf-8")
assert tex.count("L.~Alpoge") == 3, tex.count("L.~Alpoge")
tex = tex.replace("L.~Alpoge", 'L.~Alp\\"oge')
(showcase / "paper.tex").write_text(tex, encoding="utf-8", newline="\n")

manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
first_pass = {"intent": 83.13, "cartographer": 130.77, "curriculum": 129.09,
              "math-director": 412.04, "cinematographer": 471.53, "scene-composer": 511.87}
for stage in manifest["stages"]:
    if stage["stage"] in first_pass:
        stage["seconds"] = first_pass[stage["stage"]]
manifest["showcase_note"] = (
    "This copy has two operator corrections. (1) Stage seconds for the six stages are the "
    "timings of the first pass, read from the manifest before the run was continued; the "
    "continued run wrote zeros there. (2) The codegen seconds are not the model time: the "
    "codegen reply was joined from the session transcript (see resume_note). The paper in "
    "this folder spells the author's name with the umlaut; the run's paper.tex had 'Alpoge'.")
(showcase / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8",
                                        newline="\n")
print("paper.tex and manifest.json written to", showcase)
