"""One pass of the Projections review-and-revise loop.

Compare two revisions, read the film-pipeline picture, and say whether the
review is clean. A pass is clean when every finding is resolved, the after
picture still contains what that finding required, and the two Mythos
resumable-stop gates name the same exceptions.

film-pipelines runs repository code. This script passes ``--trust`` only for
that projection, and only because ``.github/projections/film-pipelines/extract.py``
parses source with ``ast`` and writes an extraction. It does not import the
repository or start another program. The dependency projections do not run
repository code and are compared without ``--trust``.

Usage:
  python scripts/projection_review_loop.py --before <rev> --after <rev> \\
      --findings docs/projections/pr-121-findings.json
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


PROJECTIONS = ("film-pipelines", "python-dependencies", "workspace-dependencies")
TRUSTED = {"film-pipelines"}


def gate_signatures(extraction: dict) -> dict[str, str]:
    """Map each Mythos gate id to its exception signature."""
    signatures = {}
    for entity in extraction.get("entities", []):
        data = entity.get("data") or {}
        if entity.get("kind") == "gate" and data.get("pipeline") == "mythos":
            signatures[entity["id"]] = data.get("signature", "")
    return signatures


def gates_agree(extraction: dict) -> tuple[bool, str]:
    signatures = gate_signatures(extraction)
    if len(signatures) < 2:
        return False, "Mythos stop gates are missing from the picture"
    values = set(signatures.values())
    if len(values) == 1:
        return True, next(iter(values))
    detail = ", ".join(f"{gate}={signature}" for gate, signature in sorted(signatures.items()))
    return False, detail


def finding_problems(finding: dict, extraction: dict) -> list[str]:
    """Return why this finding keeps the pass from being clean."""
    problems = []
    status = finding.get("status")
    if status != "resolved":
        problems.append(f"{finding.get('id')}: status is {status or 'missing'}, not resolved")
    expect = finding.get("expect") or {}
    entities = {entity.get("id") for entity in extraction.get("entities", [])}
    relationships = {item.get("id") for item in extraction.get("relationships", [])}
    for entity_id in expect.get("entities") or []:
        if entity_id not in entities:
            problems.append(f"{finding.get('id')}: after picture has no {entity_id}")
    for relationship_id in expect.get("relationships") or []:
        if relationship_id not in relationships:
            problems.append(f"{finding.get('id')}: after picture has no {relationship_id}")
    return problems


def summarize_changes(document: dict) -> list[str]:
    lines = []
    for change in document.get("comparison", {}).get("changes", []):
        lines.append(f"{change.get('status')} {change.get('id')}")
    return lines


def compare_projection(projection: str, before: str, after: str, root: Path) -> dict:
    binary = shutil.which("projections")
    if binary is None:
        raise SystemExit("projections is not on PATH. Install it from the verified release, then rerun this pass.")
    with tempfile.TemporaryDirectory(prefix="projection-review-") as temporary:
        output = Path(temporary) / "comparison.json"
        command = [
            binary,
            "compare",
            f"{before}..{after}",
            "-p",
            projection,
            "--definition-revision",
            "working-tree",
            "--json",
            "--output",
            str(output),
        ]
        if projection in TRUSTED:
            command.append("--trust")
        completed = subprocess.run(command, cwd=root, capture_output=True, text=True)
        if completed.returncode != 0 or not output.is_file():
            sys.stderr.write(completed.stderr)
            sys.stderr.write(completed.stdout)
            raise SystemExit(f"projections compare failed for {projection} ({completed.returncode})")
        return json.loads(output.read_text(encoding="utf-8"))


def pass_report(before: str, after: str, findings: dict, root: Path) -> tuple[list[str], list[str]]:
    """Return (report lines, problems). Problems empty means the pass is clean."""
    lines = [f"Compare {before}..{after}"]
    problems = []
    film = None
    for projection in PROJECTIONS:
        document = compare_projection(projection, before, after, root)
        changes = summarize_changes(document)
        lines.append(f"{projection}: {len(changes)} change(s)")
        lines.extend(f"  {change}" for change in changes)
        if projection == "film-pipelines":
            film = document["after"]["extraction"]
            agree, detail = gates_agree(film)
            lines.append(f"Mythos stop gates: {detail}")
            if not agree:
                problems.append(f"Mythos stop gates differ: {detail}")
    if film is None:
        problems.append("film-pipelines produced no extraction")
        return lines, problems
    for finding in findings.get("findings") or []:
        found = finding_problems(finding, film)
        if found:
            problems.extend(found)
        else:
            lines.append(f"finding {finding.get('id')}: resolved and visible")
    if not findings.get("findings"):
        problems.append("no findings file entries; a pass with nothing to resolve is not a review")
    return lines, problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run one Projections review pass.")
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--findings", required=True, type=Path)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    findings = json.loads(args.findings.read_text(encoding="utf-8"))
    lines, problems = pass_report(args.before, args.after, findings, args.root)
    print("\n".join(lines))
    if problems:
        print("Not clean:")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("Clean: gates match and every finding is resolved in the after picture.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
