"""Lints for the agent instruction files themselves: no dead paths, bounded size."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# Budgets come from the 2026-12-04 ablation: an 18-run blinded eval found no
# measurable gain from longer root text. Grow a budget only with new eval evidence.
INSTRUCTION_FILES = ["AGENTS.md", "CLAUDE.md"]
BUDGET_BYTES = {"AGENTS.md": 200, "CLAUDE.md": 400}
REPO_PATH = re.compile(r"`((?:src|scripts|tests|docs|examples|papers)/[^`\s<>*{}]+)`")
MD_LINK = re.compile(r"\]\((?!https?:|#|mailto:)([^)#\s]+)")


@pytest.mark.parametrize("name", INSTRUCTION_FILES)
def test_instruction_file_references_exist(name):
    path = ROOT / name
    if not path.exists():
        pytest.skip(f"{name} absent")
    text = path.read_text(encoding="utf-8")
    refs = set(REPO_PATH.findall(text)) | set(MD_LINK.findall(text))
    missing = sorted(r for r in refs if not (ROOT / r.rstrip("/")).exists())
    assert missing == [], f"{name} points at paths that do not exist: {missing}"


@pytest.mark.parametrize("name", INSTRUCTION_FILES)
def test_instruction_file_stays_small(name):
    path = ROOT / name
    if not path.exists():
        pytest.skip(f"{name} absent")
    size = len(path.read_bytes())
    assert size <= BUDGET_BYTES[name], (
        f"{name} is {size} bytes (budget {BUDGET_BYTES[name]}). Turn the new rule into a "
        "test, lint, or type instead of prose; keep only judgment calls that no check can catch.")


# Pre-existing: the MP4 is git-ignored (*.mp4), so the link is dead on GitHub.
KNOWN_DEAD = {"../../assets/riemann-hypothesis-2026/riemann-hypothesis-2026.mp4"}
DOCS = sorted(p for p in (ROOT / "docs").rglob("*.md"))


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_docs_have_no_dead_relative_links(doc):
    text = doc.read_text(encoding="utf-8")
    missing = sorted({link for link in MD_LINK.findall(text)
                      if link not in KNOWN_DEAD
                      and not (doc.parent / link).exists() and not (ROOT / link).exists()})
    assert missing == [], f"{doc.relative_to(ROOT)} links to missing files: {missing}"

