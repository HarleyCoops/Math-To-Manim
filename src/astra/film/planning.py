"""Assemble the same inputs for each of the six planning roles."""
import json
from pathlib import Path
from typing import Any

from .charter import JSON_CONTRACT
from .stages import Stage

AGENT_DIR = Path(__file__).parent / "agents"


def load_charter(stage: Stage) -> str:
    """The stage's charter text, without its YAML front matter."""
    path = AGENT_DIR / stage.charter_file
    if not path.exists():
        raise FileNotFoundError(f"No charter {stage.charter_file!r} in {AGENT_DIR}")
    text = path.read_text(encoding="utf-8")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            text = text[end + 4 :]
    return text.strip()


def stage_prompt(stage: Stage, prior: dict, *, user_prompt: str | None = None,
                 earlier: dict[str, Any] | None = None, budget: str | None = None) -> str:
    """The exact prompt a reasoning stage receives (system extra: the Charter).

    ``prior`` is the artifact of the stage before this one. The old chain
    sent nothing else, so the user's own words and source text reached stage
    1 only and the scene composer never saw the mathematics. ``user_prompt``,
    ``earlier`` (every artifact before ``prior``, keyed by file name) and
    ``budget`` (the film budget, in words) are now part of each prompt.
    """
    parts = [load_charter(stage)]
    if budget:
        parts.append(budget)
    if user_prompt and "user_prompt" not in prior:
        parts.append("USER PROMPT (verbatim; source text in it is law: when the film "
                     "shows it, it shows it exactly):\n" + user_prompt)
    if earlier:
        parts.append("EARLIER ARTIFACTS (every stage before the input artifact, keyed by "
                     "file name):\n" + json.dumps(earlier, indent=1))
    parts.append("INPUT ARTIFACT JSON:\n" + json.dumps(prior, indent=2))
    return "\n\n".join(parts) + JSON_CONTRACT


def retry_prompt(base_prompt: str, problem: str) -> str:
    return (
        f"{base_prompt}\n\nPREVIOUS ATTEMPT REJECTED: your last artifact "
        f"was degenerate ({problem}). The input artifact above contains "
        "real material — mine it. Return a complete, richly populated "
        "JSON object this time, inside the film budget; empty lists and "
        "placeholder text are failures."
    )
