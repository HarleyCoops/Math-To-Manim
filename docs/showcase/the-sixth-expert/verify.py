"""Check the film's numerical inputs with Python 3.10+. No Manim or model needed.

Optionally pass the path to the public Substrate geometry.csv to check all 4,920 rows.
"""
import ast
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def read_scene():
    source = (HERE / "mythos_scene.py").read_bytes()
    validation = json.loads((HERE / "validation.json").read_text())
    assert hashlib.sha256(source).hexdigest() == validation["source_sha256"]
    values = {}
    for stmt in ast.parse(source).body:
        if isinstance(stmt, ast.Assign) and isinstance(stmt.targets[0], ast.Name):
            key = stmt.targets[0].id
            if key in ("RECORDS", "SLICE", "FORMULAS"):
                values[key] = ast.literal_eval(stmt.value)
    formulas = json.loads((HERE / "04_math_dossier.json").read_text())["formulas"]
    assert values["FORMULAS"] == {f["id"]: f["latex_parts"] for f in formulas}
    return values["SLICE"], values["RECORDS"]


def check_slice(data):
    dx, dy = data["step"]
    plane = data["plane"]
    assert len(plane) == 256

    def scores(t):
        return [math.sqrt(math.log1p(math.exp(z + t * (a*dx + b*dy)))) + bias
                for z, a, b, bias in plane]

    def top(s):
        return frozenset(sorted(range(len(s)), key=s.__getitem__, reverse=True)[:6])

    left, right = (frozenset(data[k]) for k in ("h200", "pi"))
    drop, = left - right
    enter, = right - left
    assert top(scores(0)) == top(data["raw_scores"]) == left
    assert top(scores(1)) == right
    assert {top(scores(k / 100)) for k in range(101)} == {left, right}
    lo, hi = 0.0, 1.0
    for _ in range(52):
        t = (lo + hi) / 2
        s = scores(t)
        if s[drop] > s[enter]:
            lo = t
        else:
            hi = t
    assert abs(s[drop] - s[enter]) < 1e-12
    assert sum(v > max(s[drop], s[enter]) for v in s) == 5
    print(f"At t = {t:.9f}, E{drop} and E{enter} tie with five higher scores.")


def check_table(data, records, path):
    assert len(records) == 123 * 40
    assert sum(row[0] for row in records) == 1238
    assert sum(row[0] > 0 for row in records) == 1139
    assert sum(row[2] > 7 for row in records) == 252
    assert sum(row[-1] for row in records) == 876
    if path:
        with Path(path).open(newline="") as f:
            rows = list(csv.DictReader(f))
        for index, (record, row) in enumerate(zip(records, rows, strict=True)):
            pos, layer = divmod(index, 40)
            assert int(row["position"]) == pos + 1 and int(row["layer"]) == layer + 3
            for column, value in zip(data["columns"], record, strict=True):
                field = "control_change" if column == "control" else column
                assert float(row[field] or -1) == value, (pos, layer, field)
        assert sum(int(r["recovered_set"] or 0) for r in rows) == data["exact_sets"]
        print("All 4,920 rows agree with the supplied CSV.")
    print("Source hash, math dossier, grid and control counts verified.")


if __name__ == "__main__":
    data, records = read_scene()
    check_slice(data)
    check_table(data, records, sys.argv[1] if len(sys.argv) > 1 else None)
