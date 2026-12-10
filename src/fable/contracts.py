"""The typed artifacts that the Fable agents hand to each other.

Each agent writes one JSON file. The showrunner loads it with the model here
and refuses a file that does not fit; the refusal goes back to the agent.
Nothing in a film is passed along as free text.

    01_claims.json   ClaimsLedger   source reader
    02_math.json     MathDossier    math director   (film_numbers.py -> numbers.json)
    03_story.json    Story          story editor
    04_look.json     LookBible      art director
    reviews/*.json   Review         art director, math referee, honesty referee
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

ClaimStatus = Literal["verified", "announced", "ours"]
Verdict = Literal["pass", "fix", "block"]
Severity = Literal["low", "medium", "high"]

_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
_ID = re.compile(r"^[a-z][a-z0-9_]{0,47}$")


class _Model(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)


def _check_id(value: str) -> str:
    if not _ID.match(value):
        raise ValueError(
            f"id {value!r} must be lower-case letters, digits and '_' (start with a letter)")
    return value


# --------------------------------------------------------------------- #
# 01 claims ledger                                                       #
# --------------------------------------------------------------------- #

class Claim(_Model):
    """One statement the film may make.

    ``verified``: the source material in hand proves it, or it is established
    mathematics with a citation. ``announced``: someone says so; no proof is
    public. ``ours``: an illustration, analogy or computation of this film.
    """

    id: str
    text: str
    status: ClaimStatus
    source: str = Field(description="file name, URL or citation the claim rests on")
    evidence: str = ""

    _id = field_validator("id")(_check_id)


class Attribution(_Model):
    authors: list[str] = Field(default_factory=list)
    title: str = ""
    date: str = ""
    url: str = ""
    license: str = ""


class ClaimsLedger(_Model):
    subject: str
    one_line: str = Field(description="what the film explains, in one plain sentence")
    status_line: str = Field(
        description="the sentence about the status of the result that the film must show")
    attribution: Attribution = Field(default_factory=Attribution)
    names: list[str] = Field(
        default_factory=list,
        description="proper names, spelled exactly as they must appear on screen")
    claims: list[Claim]

    @field_validator("claims")
    @classmethod
    def _unique(cls, claims: list[Claim]) -> list[Claim]:
        if not claims:
            raise ValueError("the ledger has no claims")
        ids = [c.id for c in claims]
        if len(set(ids)) != len(ids):
            raise ValueError("claim ids must be unique")
        return claims

    def by_id(self) -> dict[str, Claim]:
        return {c.id: c for c in self.claims}


# --------------------------------------------------------------------- #
# 02 math dossier                                                        #
# --------------------------------------------------------------------- #

class FormulaPart(_Model):
    latex: str
    meaning: str


class Formula(_Model):
    id: str
    latex: str
    plain: str = Field(description="the formula in plain words")
    parts: list[FormulaPart] = Field(default_factory=list)
    common_misreading: str = ""
    claim_ids: list[str] = Field(default_factory=list)

    _id = field_validator("id")(_check_id)


class Number(_Model):
    """A number that appears on screen. ``value`` must equal ``str(NUMBERS[id])``
    as computed by ``film_numbers.py``; the film reads it from there."""

    id: str
    value: str
    meaning: str
    display: str = Field(default="", description="LaTeX for the screen, e.g. 3.7 \\times 10^{26}")

    _id = field_validator("id")(_check_id)

    @field_validator("value", mode="before")
    @classmethod
    def _as_text(cls, value: Any) -> str:
        return str(value)


class MathDossier(_Model):
    formulas: list[Formula]
    numbers: list[Number] = Field(default_factory=list)
    notes: str = ""

    @field_validator("formulas")
    @classmethod
    def _unique(cls, formulas: list[Formula]) -> list[Formula]:
        ids = [f.id for f in formulas]
        if len(set(ids)) != len(ids):
            raise ValueError("formula ids must be unique")
        return formulas

    def formula_ids(self) -> set[str]:
        return {f.id for f in self.formulas}

    def number_ids(self) -> set[str]:
        return {n.id for n in self.numbers}


# --------------------------------------------------------------------- #
# 03 story                                                               #
# --------------------------------------------------------------------- #

class Beat(_Model):
    seconds: float = Field(gt=0)
    show: str = Field(description="what is on screen and how it moves")
    caption: str = Field(default="", description="the plain line at the bottom, at most 14 words")
    formula_ids: list[str] = Field(default_factory=list)
    number_ids: list[str] = Field(default_factory=list)
    claim_ids: list[str] = Field(default_factory=list)


class ActOutline(_Model):
    n: int = Field(ge=1)
    title: str
    seconds: float = Field(gt=0)
    purpose: str
    set_piece: str = Field(description="the one 3D object or construction this act is built on")
    beats: list[Beat]


class Story(_Model):
    title: str
    scene_name: str
    logline: str
    acts: list[ActOutline]

    @field_validator("scene_name")
    @classmethod
    def _class_name(cls, value: str) -> str:
        name = re.sub(r"[^A-Za-z0-9_]", "", value or "")
        if not name or not name[0].isalpha():
            name = "FableFilm"
        return name if name not in {"FableKit", "Draft"} else name + "Film"

    @field_validator("acts")
    @classmethod
    def _numbered(cls, acts: list[ActOutline]) -> list[ActOutline]:
        if not acts:
            raise ValueError("the story has no acts")
        if [a.n for a in acts] != list(range(1, len(acts) + 1)):
            raise ValueError("acts must be numbered 1, 2, 3, ... in order")
        return acts

    @property
    def seconds(self) -> float:
        return sum(a.seconds for a in self.acts)


# --------------------------------------------------------------------- #
# 04 look bible                                                          #
# --------------------------------------------------------------------- #

PALETTE_ROLES = ("background", "text", "accent", "accent2", "good", "warn", "muted")


class Palette(_Model):
    """One role for each colour. An act never invents a colour."""

    background: str = "#0c0c0b"
    text: str = "#faf9f5"
    accent: str = "#d97757"
    accent2: str = "#6a9bcc"
    good: str = "#788c5d"
    warn: str = "#d4a27f"
    muted: str = "#b0aea5"

    @field_validator(*PALETTE_ROLES)
    @classmethod
    def _hex(cls, value: str) -> str:
        if not _HEX.match(value):
            raise ValueError(f"{value!r} is not a #rrggbb colour")
        return value.lower()


class Typography(_Model):
    text_font: str = Field(default="", description="family for captions and headlines; '' = Manim default")
    mono_font: str = Field(default="", description="family for source code; '' = the kit picks one")
    headline_size: int = Field(default=64, ge=40, le=96)
    caption_size: int = Field(default=30, ge=24, le=44)
    label_size: int = Field(default=26, ge=20, le=44)


class CameraGrammar(_Model):
    max_zoom: float = Field(default=3.0, ge=1.0, le=6.0)
    max_orbit_rate: float = Field(default=0.12, ge=0.0, le=0.16)
    move_seconds: float = Field(default=2.0, ge=0.8, le=5.0)
    max_phi: float = Field(default=75.0, ge=0.0, le=85.0)


class SymbolColour(_Model):
    symbol: str = Field(description="LaTeX of the symbol, e.g. \\mathrm{rad}")
    role: str
    meaning: str = ""

    @field_validator("role")
    @classmethod
    def _role(cls, value: str) -> str:
        if value not in PALETTE_ROLES or value == "background":
            raise ValueError(f"role must be one of {PALETTE_ROLES[1:]}")
        return value


class LookBible(_Model):
    name: str = "House"
    mood: str = ""
    palette: Palette = Field(default_factory=Palette)
    typography: Typography = Field(default_factory=Typography)
    camera: CameraGrammar = Field(default_factory=CameraGrammar)
    symbols: list[SymbolColour] = Field(default_factory=list)
    set_pieces: dict[str, str] = Field(
        default_factory=dict, description="act number (as text) -> how its set piece must look")
    rules: list[str] = Field(default_factory=list)


# --------------------------------------------------------------------- #
# reviews                                                                #
# --------------------------------------------------------------------- #

class ReviewNote(_Model):
    act: int = Field(ge=1)
    t: float | None = Field(default=None, description="seconds on the act clock, if known")
    severity: Severity = "medium"
    problem: str
    fix: str


class Review(_Model):
    role: Literal["art", "math", "honesty"]
    scope: str = Field(description="'act_03' or 'film'")
    verdict: Verdict
    notes: list[ReviewNote] = Field(default_factory=list)

    def notes_for(self, act: int) -> list[ReviewNote]:
        return [n for n in self.notes if n.act == act]


# --------------------------------------------------------------------- #
# loading                                                                #
# --------------------------------------------------------------------- #

M = TypeVar("M", bound=BaseModel)


def problem_text(error: ValidationError, limit: int = 12) -> str:
    """A validation error as short lines an agent can act on."""
    lines = []
    for item in error.errors()[:limit]:
        where = ".".join(str(part) for part in item.get("loc", ())) or "(root)"
        lines.append(f"{where}: {item.get('msg', 'invalid')}")
    more = len(error.errors()) - limit
    if more > 0:
        lines.append(f"... and {more} more")
    return "\n".join(lines)


def load_artifact(path: Path, model: type[M]) -> tuple[M | None, str | None]:
    """Read ``path`` as ``model``. Returns ``(object, None)`` or ``(None, problem)``."""
    path = Path(path)
    if not path.is_file():
        return None, f"{path.name} does not exist. Write it."
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        return None, f"{path.name} is not valid JSON: {exc}"
    if not isinstance(data, dict):
        return None, f"{path.name} must hold one JSON object"
    try:
        return model.model_validate(data), None
    except ValidationError as exc:
        return None, f"{path.name} does not fit the contract:\n{problem_text(exc)}"


def save_artifact(path: Path, obj: BaseModel) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj.model_dump(), indent=2, ensure_ascii=False) + "\n",
                    encoding="utf-8")


def schema_text(model: type[BaseModel]) -> str:
    """The JSON schema of ``model`` as compact text for a charter."""
    return json.dumps(model.model_json_schema(), indent=1, ensure_ascii=False)
