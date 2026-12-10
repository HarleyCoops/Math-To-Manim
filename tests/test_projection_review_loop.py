"""The review pass is clean only when gates match and findings are visible."""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "projection_review_loop.py"


def _loop():
    spec = importlib.util.spec_from_file_location("projection_review_loop", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _extraction():
    return {
        "entities": [
            {
                "id": "gate:mythos:harness-stop",
                "kind": "gate",
                "data": {"pipeline": "mythos", "signature": "BackendAuthError,BackendLimitError"},
            },
            {
                "id": "gate:mythos:cli-exit-3",
                "kind": "gate",
                "data": {"pipeline": "mythos", "signature": "BackendAuthError,BackendLimitError"},
            },
            {"id": "exception:mythos:BackendAuthError", "kind": "exception", "data": {}},
        ],
        "relationships": [
            {"id": "includes:gate:mythos:harness-stop->exception:mythos:BackendAuthError"},
            {"id": "includes:gate:mythos:cli-exit-3->exception:mythos:BackendAuthError"},
        ],
    }


def _finding(status):
    return {
        "id": "auth",
        "status": status,
        "expect": {
            "entities": ["exception:mythos:BackendAuthError"],
            "relationships": [
                "includes:gate:mythos:harness-stop->exception:mythos:BackendAuthError",
                "includes:gate:mythos:cli-exit-3->exception:mythos:BackendAuthError",
            ],
        },
    }


def test_a_resolved_finding_in_a_matching_picture_has_no_problems():
    module = _loop()
    extraction = _extraction()
    assert module.gates_agree(extraction)[0]
    assert module.finding_problems(_finding("resolved"), extraction) == []


def test_an_open_finding_and_a_split_gate_are_not_clean():
    module = _loop()
    extraction = _extraction()
    assert module.finding_problems(_finding("open"), extraction)
    extraction["entities"][1]["data"]["signature"] = "BackendLimitError"
    agree, detail = module.gates_agree(extraction)
    assert not agree
    assert "harness-stop" in detail and "cli-exit-3" in detail


def test_a_resolved_finding_the_picture_does_not_show_is_not_clean():
    module = _loop()
    extraction = _extraction()
    extraction["entities"] = [entity for entity in extraction["entities"] if entity["kind"] == "gate"]
    extraction["relationships"] = []
    problems = module.finding_problems(_finding("resolved"), extraction)
    assert any("exception:mythos:BackendAuthError" in problem for problem in problems)
