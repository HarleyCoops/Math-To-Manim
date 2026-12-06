"""Tests for deterministic relative scoring and content preservation."""

from __future__ import annotations

import pytest

from m2m2_visual_improvement.dataset import BASE_SCENES, build_dataset
from m2m2_visual_improvement.schemas import (
    FocusMeasurement,
    OcrBox,
    Resolution,
    VisualEvidence,
)
from m2m2_visual_improvement.scoring import (
    WEIGHT_FOCUS,
    WEIGHT_FRAMING,
    WEIGHT_LEGIBILITY,
    WEIGHT_PAIRWISE,
    check_content_preservation,
    compose_reward,
    relative_score,
    score_focus,
    score_framing,
    score_legibility,
)


def _ev(
    *,
    clipping: float = 0.0,
    overlap: float = 0.0,
    density: float = 0.1,
    ocr: tuple[OcrBox, ...] | None = None,
    focus: tuple[FocusMeasurement, ...] | None = None,
) -> VisualEvidence:
    return VisualEvidence(
        render_status="completed",
        duration_seconds=8.0,
        resolution=Resolution(width=854, height=480),
        sampled_timestamps=(1.0, 4.0, 7.0),
        contact_sheet_sha256="a" * 64,
        frame_sha256=("b" * 64, "c" * 64, "d" * 64),
        ocr_boxes=ocr
        if ocr is not None
        else (
            OcrBox(text="Why two negatives make a positive", confidence=0.95, x=40, y=30, width=300, height=24, timestamp=1.0),
            OcrBox(text="(-2)(-3)=6 negative direction", confidence=0.92, x=120, y=200, width=220, height=24, timestamp=4.0),
        ),
        tracked_objects=(),
        focus_measurements=focus
        if focus is not None
        else (
            FocusMeasurement(
                beat_id="detail",
                target_id="focus_target",
                timestamp=5.0,
                inside_frame=True,
                focal_distance=0.05,
                viewport_occupancy=0.12,
                clipped_ratio=0.0,
            ),
        ),
        clipping_ratio=clipping,
        overlap_ratio=overlap,
        density_ratio=density,
    )


def test_relative_score_and_weights() -> None:
    assert relative_score(0.8, 0.8) == pytest.approx(0.5)
    assert relative_score(1.0, 0.0) == pytest.approx(1.0)
    assert relative_score(0.0, 1.0) == pytest.approx(0.0)
    assert (WEIGHT_FRAMING, WEIGHT_LEGIBILITY, WEIGHT_FOCUS, WEIGHT_PAIRWISE) == (0.25, 0.25, 0.20, 0.30)
    assert compose_reward(
        framing_relative=0.5,
        legibility_relative=0.5,
        focus_relative=0.5,
        pairwise_preference=0.5,
    ) == pytest.approx(0.5)


def test_component_scores_penalize_visual_defects() -> None:
    tasks, _ = build_dataset()
    contract = tasks[0].contract

    clean = _ev()
    clipped = _ev(clipping=0.7, overlap=0.6, density=0.9)
    assert score_framing(clean)[0] > score_framing(clipped)[0]

    tiny_ocr = _ev(
        ocr=(
            OcrBox(text="negative", confidence=0.3, x=10, y=10, width=20, height=8, timestamp=1.0),
        )
    )
    assert score_legibility(clean, contract)[0] > score_legibility(tiny_ocr, contract)[0]

    off_focus = _ev(
        focus=(
            FocusMeasurement(
                beat_id="detail",
                target_id="focus_target",
                timestamp=5.0,
                inside_frame=False,
                focal_distance=1.0,
                viewport_occupancy=0.0,
                clipped_ratio=1.0,
            ),
        )
    )
    assert score_focus(clean)[0] > score_focus(off_focus)[0]


def test_content_preservation_requires_visible_ocr_tokens() -> None:
    scene = BASE_SCENES[sorted(BASE_SCENES)[0]]
    tasks, _ = build_dataset()
    contract = next(t.contract for t in tasks if t.base_scene_id == scene.base_scene_id)

    empty_ev = _ev(ocr=())
    ok, _ = check_content_preservation(empty_ev, contract)
    assert ok is False

    good_ev = _ev()
    ok2, _ = check_content_preservation(good_ev, contract)
    assert ok2 is True
