"""Recompute the reported aggregates from the public decision table."""
import csv
import statistics
from bisect import bisect_left, bisect_right
from pathlib import Path


def auc(records, field):
    """Smaller values predict change. Give half credit to tied scores."""
    positives = [float(r[field]) for r in records if int(r["swaps"])]
    negatives = sorted(float(r[field]) for r in records if not int(r["swaps"]))
    return statistics.mean(
        1 - (bisect_left(negatives, value) + bisect_right(negatives, value))
        / (2 * len(negatives))
        for value in positives
    )


def main():
    with Path(__file__).with_name("geometry.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert [(int(r["position"]), int(r["layer"])) for r in rows] == [
        (p, l) for p in range(1, 124) for l in range(3, 43)
    ]
    fields = ("margin67", "d67", "dmin")
    print("Subset, N, changed, score gap AUC, pair distance AUC, minimum distance AUC")
    for label, group in [("all", rows), ("prompt", rows[:92*40]), ("continuation", rows[92*40:])]:
        print(label, len(group), sum(int(r["swaps"]) > 0 for r in group),
              *(round(auc(group, f), 6) for f in fields))
    print("Mean within layer", *(round(statistics.mean(
        auc(rows[l::40], f) for l in range(40)), 6) for f in fields))
    swaps = [int(r["swaps"]) for r in rows]
    print("Replacements, single swaps, retained slots", sum(swaps), swaps.count(1),
          len(rows) * 6 - sum(swaps))
    lower = [r for r in rows if int(r["entering_rank"]) > 7]
    print("Challenger below 7, rank 8, rank 9", len(lower),
          *(sum(int(r["entering_rank"]) == k for r in lower) for k in (8, 9)))
    print("Incumbent above rank 6", sum(int(r["leaving_rank"]) < 6 for r in rows))
    print("Other pairs", sum((r["leaving_rank"], r["entering_rank"]) != ("6", "7") for r in rows))
    print("Nearest pair exchanged, including below 7",
          *(sum(int(r["observed_swap"]) for r in group) for group in (rows, lower)))
    pairs = [r for r in rows if r["predicted_change"] != ""]
    assert pairs == rows[:117*40]
    for actual in (True, False):
        print("Observed change", actual, "predicted change and no change",
              *(sum((int(r["swaps"]) > 0) == actual and int(r["predicted_change"]) == pred
                    for r in pairs) for pred in (1, 0)))
    print("Full set recovered", sum(int(r["recovered_set"]) for r in pairs), "of", len(pairs))
    print("H200 build differences", sum(int(r["control_change"]) for r in rows))


if __name__ == "__main__":
    main()
