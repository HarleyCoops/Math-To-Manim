"""A typed production brief, dispatched through the existing checkpoint loop."""
from pydantic import Field, model_validator

from astra.models import Artifact, StrictModel


class Concept(StrictModel):
    name: str = Field(min_length=1)
    requires: list[str]


class VisualDirection(StrictModel):
    visual_vocabulary: str = Field(min_length=1)
    color_meanings: str = Field(min_length=1)
    typography: str = Field(min_length=1)
    camera_and_pacing: str = Field(min_length=1)


class StageManager(StrictModel):
    visual_direction: VisualDirection
    learner: str
    objective: str
    teaching_order: list[Concept] = Field(min_length=1)
    mathematics: str = Field(min_length=1)
    storyboard: str = Field(min_length=1)
    scene: str = Field(min_length=1)
    acceptance_checks: list[str] = Field(min_length=1)
    sources: list[str]

    @model_validator(mode="after")
    def check_order(self):
        seen = set()
        for node in self.teaching_order:
            if node.name in seen or not set(node.requires) <= seen:
                raise ValueError("Each concept must be unique and follow its prerequisites")
            seen.add(node.name)
        return self

    def artifact(self):
        return Artifact(summary=self.objective, content=self.model_dump_json(indent=2),
                        checks=self.acceptance_checks, sources=self.sources)


MANAGER_CHARTER = """You are the Astra production stage manager. Work backward from
the requested mathematical conclusion. Recursively ask what the learner must know
first, stopping at their assumed knowledge. Return the resulting concepts in
teaching order, foundations first. Give the mathematics, storyboard and scene
specialists separate concrete assignments and observable acceptance checks.
Keep hypotheses, proof status and the limits of each visualization explicit.
Invent a visual direction for this mathematical argument. Explain which relationships
the shapes and colors encode, how type stays readable and where camera movement or
stillness helps the learner. Follow the user's explicit design constraints.
Respect the exact source, requested titles, duration and any repair feedback."""
