"""Generate .codex/agents/*.toml from the Mythos stage prompts in src/mythos/agents.

The Markdown prompts are the single source. Run with --check in CI/tests to fail
on drift instead of documenting "keep these in sync" in prose.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "mythos" / "agents"
TARGET = ROOT / ".codex" / "agents"
STAGES = ("intent", "cartographer", "curriculum", "math-director", "cinematographer", "scene-composer")
FRONT = re.compile(r"\A---\n(?P<front>.*?)\n---\n\n?(?P<body>.*)\Z", re.S)


def render(stage: str) -> str:
    text = (SOURCE / f"mythos-{stage}.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    match = FRONT.match(text)
    if not match:
        raise ValueError(f"mythos-{stage}.md has no front matter")
    description = re.search(r"^description: (.*)$", match["front"], re.M)
    if not description:
        raise ValueError(f"mythos-{stage}.md has no description")
    body = match["body"].rstrip("\n")
    if '"""' in body or '"' in description[1]:
        raise ValueError(f"mythos-{stage}.md contains a TOML-unsafe quote")
    return (f'name = "mythos-{stage}"\n'
            f'description = "{description[1]}"\n'
            f'developer_instructions = """\n{body}"""\n')


def expected() -> dict[Path, str]:
    return {TARGET / f"mythos-{stage}.toml": render(stage) for stage in STAGES}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if generated files are stale")
    args = parser.parse_args(argv)
    stale = []
    for path, text in expected().items():
        current = path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.exists() else None
        if current == text:
            continue
        if args.check:
            stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    if stale:
        print("stale; run python scripts/sync_codex_agents.py:", *stale, sep="\n  ")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
