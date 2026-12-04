"""Lints for the agent instruction files themselves: no dead paths, bounded size."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

INSTRUCTION_FILES = ["AGENTS.md", "CLAUDE.md", "CONTEXT.md"]
BUDGET_BYTES = {"AGENTS.md": 2000, "CLAUDE.md": 2600, "CONTEXT.md": 600}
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
