"""The whole Fable machinery with real Manim and no model.

The offline runtime writes the plan and two small acts. Everything else is
real: the gates, the swatch, the draft renders, the layout record, the review
sheets, the per-act final renders, the join and the publisher.
"""

from __future__ import annotations

import json
import shutil

import pytest

pytest.importorskip("manim")
pytestmark = pytest.mark.skipif(
    not (shutil.which("ffmpeg") and shutil.which("ffprobe") and shutil.which("latex")),
    reason="needs ffmpeg, ffprobe and latex")


def test_offline_film_end_to_end(tmp_path):
    from fable import offline
    from fable.settings import Settings
    from fable.showrunner import RunRequest, Showrunner, read_manifest

    settings = Settings(runs_dir=tmp_path / "runs", seconds=60, acts=4, workers=2,
                        quality="l", fps=15.0)
    lines: list[str] = []
    runner = Showrunner(settings, offline.offline_runtime(), log=lines.append)
    run_dir = runner.start(RunRequest("Explain powers of two"))
    manifest = read_manifest(run_dir)
    assert manifest["status"] == "completed", "\n".join(lines[-30:]) + str(manifest.get("error"))
    assert manifest["outcome"] == "film_ready"

    film = run_dir / manifest["film"]["path"]
    assert film.is_file() and film.stat().st_size > 20_000
    # Two acts of 12 s; the first one has no flight in (1.5 s less).
    assert abs(manifest["film"]["seconds"] - 22.5) < 1.0
    assert manifest["known_defects"] == [], manifest["known_defects"]
    assert all(act["ok"] and not act["fallback"] for act in manifest["acts"])
    assert all(act["review"] == "pass" for act in manifest["acts"])

    # The swatch, the drafts, the layout record and the review sheets are real files.
    assert list((run_dir / "swatch" / "frames").glob("*.png"))
    for name in ("act_01", "act_02"):
        work = run_dir / "acts" / name
        boxes = json.loads((work / "layout.json").read_text(encoding="utf-8"))
        assert any(snapshot.get("boxes") for snapshot in boxes), "the layout record is empty"
        assert (run_dir / "reviews" / name / "sheet.jpg").is_file()
        assert (run_dir / "media" / name / "segment.json").is_file()

    published = run_dir / "publish"
    for name in ("film-720p.mp4", "film.gif", "contact-sheet.jpg", "README.md"):
        assert (published / name).is_file(), (name, manifest.get("publish"))
    readme = (published / "README.md").read_text(encoding="utf-8")
    assert "No model wrote this film" in readme

    # A second pass renders nothing and calls no agent.
    fresh = offline.offline_runtime()
    again = Showrunner(settings, fresh, log=lines.append)
    again.resume(run_dir, RunRequest(""))
    assert fresh.calls == []
    assert any("reused" in line or "not run again" in line for line in lines)
