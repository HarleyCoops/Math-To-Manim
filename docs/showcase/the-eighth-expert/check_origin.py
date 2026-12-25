"""Verify the recorded input, unedited replies, accepted acts and joined source.

Run with the Math-To-Manim package installed. This only reads local files.
"""
import ast
import csv
import hashlib
import json
from pathlib import Path
import sys

from mythos.acts import assemble_scene, plan_film
from mythos.charter import extract_python_block

base = Path(__file__).resolve().parent
run = Path(sys.argv[1]) if len(sys.argv) > 1 else base
read = lambda f: json.loads(f.read_text(encoding="utf-8"))
digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
manifest = read(run / "manifest.json")
brief = base / "brief.txt"
assert manifest["command"] == "codex" and not manifest["offline"]
assert manifest["prompt"].strip() == brief.read_text().strip()
for name in ("geometry.csv", "metrics.py", "distance.cu", "slice.json"):
    assert name + " sha256 " + digest(base / name) in manifest["prompt"]
with (base / "geometry.csv").open() as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == 4920
for k, row in enumerate(rows):
    assert int(row["position"]) == k // 40 + 1 and int(row["layer"]) == k % 40 + 3
    row["exception"] = str(int(int(row["leaving_rank"]) < 6) + 2 * int(int(row["entering_rank"]) > 7))
    if row["predicted_change"] == "":
        row["direction"] = "X"
    else:
        actual = int(row["swaps"]) > 0
        pred = int(row["predicted_change"])
        row["direction"] = (("0", "2"), ("3", "1"))[actual][pred]
for grid, col in (("A. Actual", "swaps"), ("B. Set changed", "control_change"),
                  ("C. Nearest", "exception"), ("D. Directional", "direction")):
    body = manifest["prompt"].split(grid)[1].split("\n\n", 2)[1]
    assert body.splitlines() == ["".join(row[col] for row in rows[l::40]) for l in range(40)]
print("Manifest matches brief and attachments.", digest(brief))
stages = sorted(run.glob("0[1-6]_*.json"))
assert len(stages) == 6
for stage in stages:
    raw = stage.with_suffix(".raw.txt")
    assert read(raw) == read(stage), stage
    print(stage.name, "matches", raw.name)
plan = plan_film(read(run / "06_scene_spec.json"))
assert len(plan.acts) == 8 and plan.seconds == 240
sources = {}
for act in plan.acts:
    folder = run / "acts" / act.name
    state = read(folder / "state.json")
    assert state["ok"] and not state["fallback"], act.name
    code = (folder / (act.name + ".py")).read_text()
    origin = [f.name for f in folder.glob("*.raw.txt")
              if act.name in f.read_text() and extract_python_block(f.read_text()) == code]
    assert origin, act.name
    print(act.name, "matches", origin)
    sources[act.n] = code
# Check the rendered opening against the raw export independently of totals.
tree = ast.parse(sources[1])
grids = [n.value.split() for n in ast.walk(tree) if isinstance(n, ast.Constant)
         and isinstance(n.value, str) and len(n.value.split()) == 40]
expected = ["".join(r["swaps"] for r in rows[l::40]) for l in range(40)]
assert expected in grids
print("Opening scene matches all 4,920 replacement counts.")
joined = assemble_scene(plan, sources, prompt=manifest["prompt"])
assert joined == (run / "mythos_scene.py").read_text()
assert digest(run / "mythos_scene.py") == read(run / "validation.json")["source_sha256"]
assert manifest["status"].get("outcome") == "film_ready", manifest["status"]
movie = run / manifest["film"]["file"]
if movie.is_file() and (run / "film.sha256").is_file():
    assert digest(movie) == (run / "film.sha256").read_text().split()[0]
print("All eight acts match the assembled source. The manifest records a completed film.")
