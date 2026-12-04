"""Content manifest for the frozen trees (archive/, legacy/).

`python scripts/frozen_paths.py --write` records the manifest; tests compare the
working tree against it. Re-record only when the owner explicitly changes a
frozen tree. Line endings are normalized so Windows checkouts hash the same.
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FROZEN = ("archive", "legacy")
MANIFEST = ROOT / "tests" / "fixtures" / "frozen_paths.sha256"


def tracked() -> list[str]:
    """Tracked regular files under the frozen trees (gitlinks/submodules excluded)."""
    out = subprocess.run(["git", "ls-files", "-s", "-z", "--", *FROZEN], cwd=ROOT,
                         capture_output=True, check=True).stdout.decode("utf-8")
    return sorted(entry.split("\t", 1)[1] for entry in out.split("\0")
                  if entry and not entry.startswith("160000"))


def current() -> dict[str, str]:
    digests = {}
    for rel in tracked():
        path = ROOT / rel
        data = path.read_bytes().replace(b"\r\n", b"\n") if path.is_file() else b"<deleted>"
        digests[rel] = hashlib.sha256(data).hexdigest()
    return digests


def recorded() -> dict[str, str]:
    lines = MANIFEST.read_text(encoding="utf-8").splitlines()
    return {path: digest for digest, path in (line.split("  ", 1) for line in lines if line)}


def write() -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text("".join(f"{d}  {p}\n" for p, d in current().items()), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        write()
    else:
        sys.exit("usage: python scripts/frozen_paths.py --write")
