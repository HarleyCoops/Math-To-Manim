"""Rules that used to live as prose in AGENTS.md / docs, now enforced.

Each test names the prose it replaced. If a rule changes, change the code and
this test; do not add the rule back to an instruction file.
"""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# --- was AGENTS.md rule 9: "Do not modify archive/ or legacy/" ----------------

def test_frozen_trees_are_unchanged():
    frozen = _script("frozen_paths")
    recorded, current = frozen.recorded(), frozen.current()
    changed = sorted(p for p in recorded.keys() & current.keys() if recorded[p] != current[p])
    added, removed = sorted(current.keys() - recorded.keys()), sorted(recorded.keys() - current.keys())
    assert not (changed or added or removed), (
        "archive/ and legacy/ are frozen. Revert these paths "
        f"(changed={changed[:10]}, added={added[:10]}, removed={removed[:10]}). "
        "Only the owner re-records with: python scripts/frozen_paths.py --write")


# --- was AGENTS.md rule 2 + docs/JEV.md header: model and SDK pins -------------

def test_astra_and_jev_model_pins():
    from astra.client import MODEL
    from astra.jev import JEV_MODEL

    assert MODEL == "gpt-6-astra"
    assert JEV_MODEL == "jev-1.13.0"
    deps = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["dependencies"]
    assert "typesafe-sdk==0.7.5" in deps


# --- was AGENTS.md rules 1/6 + docs/ASTRA_PIPELINE.md: review defaults ---------

@pytest.mark.parametrize("argv", [["run", "x"], ["doctor"]])
def test_review_mode_defaults_to_advisory(argv, monkeypatch):
    import argparse

    from astra import cli
    from astra.models import Request

    class Parsed(Exception):
        pass

    real = argparse.ArgumentParser.parse_args

    def capture(self, args=None, namespace=None):
        raise Parsed(real(self, args, namespace))

    monkeypatch.setattr(argparse.ArgumentParser, "parse_args", capture)
    with pytest.raises(Parsed) as parsed:
        cli.main(argv)
    assert parsed.value.args[0].review_mode == "advisory"
    assert Request.model_fields["review_mode"].default == "advisory"


def test_bridge_strips_api_key_credentials():
    bridge = (ROOT / "src/astra/bridge.mjs").read_text(encoding="utf-8")
    assert "OPENAI_API_KEY|CODEX_API_KEY|OPENAI_BASE_URL" in bridge


# --- was AGENTS.md rule 4: ThreeDScene camera API ----------------------------

def test_scene_validator_rejects_camera_animate():
    from astra.rendering import SCENE_CLASS, validate_source

    good = f"from manim import *\nclass {SCENE_CLASS}(ThreeDScene):\n    def construct(self):\n        self.move_camera(phi=1)\n"
    validate_source(good)
    with pytest.raises(ValueError, match="move_camera"):
        validate_source(good.replace("self.move_camera(phi=1)", "self.play(self.camera.animate.set(phi=1))"))


# --- was docs/JEV.md gate numbers: doc and code cannot drift ------------------

def test_jev_gate_numbers_match_docs():
    from astra import jev

    doc = (ROOT / "docs/JEV.md").read_text(encoding="utf-8")
    assert f"at least {jev.SCORE_FLOOR} on a 0–4 rubric, with confidence at least {jev.CONFIDENCE_FLOOR}" in doc
    assert f"sufficiency must be at least {jev.EVIDENCE_FLOOR}" in doc
    assert f"probability must be at most {jev.BLOCKER_CEILING}" in doc


# --- was "keep .codex/agents in step with src/mythos/agents" (implicit) --------

def test_codex_agents_are_generated_from_mythos_prompts():
    assert _script("sync_codex_agents").main(["--check"]) == 0


# --- was AGENTS.md rule 9: "preserve ... their existing explicit commands" ----

PROVIDER_COMMANDS = {
    "math-to-manim": "astra.cli:main", "math-to-manim-astra": "astra.cli:main", "m2m": "astra.cli:main",
    "math-to-manim-mythos": "mythos.cli:main",
    "math-to-manim-sol": "sol.cli:main", "m2m-sol": "sol.cli:main",
    "math-to-manim-grok": "grok.cli:main", "m2m-grok": "grok.cli:main",
    "math-to-manim-glm": "glm.cli:main", "m2m-glm": "glm.cli:main",
    "math-to-manim-mimo": "mimo.cli:main", "m2m-mimo": "mimo.cli:main",
    "math-to-manim-argon": "argon.cli:main", "m2m-argon": "argon.cli:main",
    "math-to-manim-studio": "studio.cli:main", "m2m-studio": "studio.cli:main",
    "math-to-manim-neon": "neon.cli:main", "m2m-neon": "neon.cli:main",
}


def test_provider_commands_are_kept():
    scripts = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["scripts"]
    missing = {k: v for k, v in PROVIDER_COMMANDS.items() if scripts.get(k) != v}
    assert missing == {}, f"provider entry points removed or rerouted: {missing}"
