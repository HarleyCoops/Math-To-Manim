"""The Astra reasoning chain: one table describing every stage.

Each stage names its charter (``src/astra/film/agents/*.md``), the artifact it
writes into the run directory, its key in the manifest's ``artifacts`` map,
and what a healthy reply must contain. The harness and the operator script
loop over ``STAGES`` without knowing stage names.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Stage:
    slug: str
    charter_file: str
    artifact: str
    manifest_key: str
    #: Replies smaller than this (JSON bytes) are degenerate.
    min_bytes: int = 200
    #: A list field the reply must populate, with the minimum length.
    required_list: str | None = None
    min_items: int = 1

    @property
    def stem(self) -> str:
        return self.artifact.split(".")[0]


STAGES: tuple[Stage, ...] = (
    Stage("intent", "astra-intent.md", "01_intent.json", "intent"),
    Stage("cartographer", "astra-cartographer.md", "02_knowledge_map.json",
          "knowledge_map"),
    Stage("curriculum", "astra-curriculum.md", "03_curriculum.json", "curriculum"),
    # A real failure mode: the math-director once returned
    # {"formulas": [], "color_identity": {}, "numbers": []} (48 bytes) and
    # every downstream agent faithfully storyboarded an empty film.
    Stage("math-director", "astra-math-director.md", "04_math_dossier.json",
          "math_dossier", min_bytes=500, required_list="formulas"),
    Stage("cinematographer", "astra-cinematographer.md", "05_shot_list.json",
          "shot_list", min_bytes=500, required_list="shots", min_items=8),
    Stage("scene-composer", "astra-scene-composer.md", "06_scene_spec.json",
          "scene_spec"),
)

STAGES_BY_SLUG: dict[str, Stage] = {stage.slug: stage for stage in STAGES}


def validate_stage_artifact(slug: str, artifact: Any) -> str | None:
    """Reject degenerate stage output before it poisons the chain.

    Returns a human-readable problem description, or None when healthy.
    """
    stage = STAGES_BY_SLUG[slug]
    if not isinstance(artifact, dict) or not artifact:
        return "artifact is not a non-empty JSON object"
    if stage.required_list:
        items = artifact.get(stage.required_list)
        if not isinstance(items, list):
            return f"Missing list {stage.required_list}"
        if len(items) < stage.min_items:
            if not items:
                return f"'{stage.required_list}' list is empty"
            return (f"'{stage.required_list}' has only {len(items)} entries "
                    f"(need at least {stage.min_items})")
    size = len(json.dumps(artifact))
    if size < stage.min_bytes:
        return f"artifact is only {size} bytes"
    return None
