"""The film-pipelines extractor reads stage tables and Mythos stop gates."""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXTRACTOR = ROOT / ".github" / "projections" / "film-pipelines" / "extract.py"


def _extractor():
    spec = importlib.util.spec_from_file_location("film_pipelines_extract", EXTRACTOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read_repo():
    files = {"pyproject.toml": (ROOT / "pyproject.toml").read_text(encoding="utf-8")}
    for path in (ROOT / "src").rglob("*.py"):
        files[path.relative_to(ROOT).as_posix()] = path.read_text(encoding="utf-8")
    return files


def _ids(extraction, kind):
    return sorted(entity["id"] for entity in extraction["entities"] if entity["kind"] == kind)


def _signature(extraction, gate_id):
    for entity in extraction["entities"]:
        if entity["id"] == gate_id:
            return entity["data"]["signature"]
    raise AssertionError(gate_id)


def test_current_tree_shows_the_silos_and_matching_mythos_stops():
    extraction = _extractor().extract_sources(_read_repo())
    pipelines = _ids(extraction, "pipeline")
    assert pipelines == [
        "pipeline:argon",
        "pipeline:astra",
        "pipeline:fable",
        "pipeline:glm",
        "pipeline:grok",
        "pipeline:mimo",
        "pipeline:mythos",
        "pipeline:neon",
        "pipeline:prime",
        "pipeline:sol",
        "pipeline:studio",
    ]
    astra = [
        entity["label"]
        for entity in extraction["entities"]
        if entity["id"].startswith("stage:astra:")
    ]
    assert astra == ["intent", "cartographer", "curriculum", "math-director",
                     "cinematographer", "scene-composer"]
    modes = {
        entity["label"]: entity["data"].get("default", False)
        for entity in extraction["entities"]
        if entity["kind"] == "review-mode"
    }
    assert modes == {"advisory": True, "gated": False, "off": False}
    harness = _signature(extraction, "gate:mythos:harness-stop")
    cli = _signature(extraction, "gate:mythos:cli-exit-3")
    assert harness == cli == "BackendAuthError,BackendLimitError,CoderUnavailable"
    sol_edges = {
        (item["from"], item["to"])
        for item in extraction["relationships"]
        if item["kind"] == "then" and item["data"]["pipeline"] == "sol"
    }
    assert ("stage:sol:intent", "stage:sol:math-director") in sol_edges
    assert ("stage:sol:curriculum", "stage:sol:cinematographer") in sol_edges
    assert ("stage:sol:math-director", "stage:sol:cinematographer") in sol_edges
    neon_edges = [item["kind"] for item in extraction["relationships"] if item["data"]["pipeline"] == "neon"]
    assert "enters" in neon_edges
    assert "then" not in neon_edges


def test_pr_121_review_commit_omits_login_failure_and_the_fix_adds_it():
    module = _extractor()
    reviewed = module.extract_sources({
        "pyproject.toml": "[project]\nscripts = {math-to-manim-mythos = 'mythos.cli:main'}\n",
        "src/mythos/harness.py": '''
def run(self):
    try:
        self._run_chain()
    except BaseException as exc:
        mark_run_failed(manifest, exc)
        if isinstance(exc, (BackendLimitError, acts_mod.CoderUnavailable)):
            manifest["stopped"] = {"reason": str(exc)[:500]}
        raise
''',
        "src/mythos/cli.py": '''
def _cmd_run(args):
    try:
        manifest = harness.run()
    except (BackendLimitError, CoderUnavailable) as exc:
        print(exc)
        return 3
    return 0
''',
        "src/mythos/stages.py": '''
STAGES = (
    Stage("intent", "mythos-intent.md", "01_intent.json", "intent"),
    Stage("scene-composer", "mythos-scene-composer.md", "06_scene_spec.json", "scene_spec"),
)
''',
    })
    fixed = module.extract_sources({
        "pyproject.toml": "[project]\nscripts = {math-to-manim-mythos = 'mythos.cli:main'}\n",
        "src/mythos/harness.py": '''
def run(self):
    try:
        self._run_chain()
    except BaseException as exc:
        mark_run_failed(manifest, exc)
        if isinstance(exc, (BackendAuthError, BackendLimitError, acts_mod.CoderUnavailable)):
            manifest["stopped"] = {"reason": str(exc)[:500]}
        raise
''',
        "src/mythos/cli.py": '''
def _cmd_run(args):
    try:
        manifest = harness.run()
    except (BackendAuthError, BackendLimitError, CoderUnavailable) as exc:
        print(exc)
        return 3
    return 0
''',
        "src/mythos/stages.py": '''
STAGES = (
    Stage("intent", "mythos-intent.md", "01_intent.json", "intent"),
    Stage("scene-composer", "mythos-scene-composer.md", "06_scene_spec.json", "scene_spec"),
)
''',
    })
    assert _signature(reviewed, "gate:mythos:harness-stop") == "BackendLimitError,CoderUnavailable"
    assert _signature(reviewed, "gate:mythos:cli-exit-3") == "BackendLimitError,CoderUnavailable"
    assert "exception:mythos:BackendAuthError" not in _ids(reviewed, "exception")
    assert _signature(fixed, "gate:mythos:harness-stop") == "BackendAuthError,BackendLimitError,CoderUnavailable"
    assert _signature(fixed, "gate:mythos:cli-exit-3") == _signature(fixed, "gate:mythos:harness-stop")
    assert "exception:mythos:BackendAuthError" in _ids(fixed, "exception")
