"""Deterministic relative visual scoring and OCR-grounded content preservation."""

from __future__ import annotations

import re

from .schemas import EducationalContract, MetricScore, VisualEvidence

WEIGHT_FRAMING = 0.25
WEIGHT_LEGIBILITY = 0.25
WEIGHT_FOCUS = 0.20
WEIGHT_PAIRWISE = 0.30

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def relative_score(candidate: float, baseline: float) -> float:
    """Relative improvement score: unchanged=0.5, better>0.5, worse<0.5."""
    return clamp01(0.5 + 0.5 * (float(candidate) - float(baseline)))


def score_framing(evidence: VisualEvidence) -> tuple[float, dict[str, float]]:
    if evidence.render_status != "completed":
        return 0.0, {"clipping_ratio": 1.0, "overlap_ratio": 1.0, "density_ratio": 1.0}
    score = clamp01(
        1.0
        - 0.45 * evidence.clipping_ratio
        - 0.35 * evidence.overlap_ratio
        - 0.20 * evidence.density_ratio
    )
    return score, {
        "clipping_ratio": evidence.clipping_ratio,
        "overlap_ratio": evidence.overlap_ratio,
        "density_ratio": evidence.density_ratio,
    }


def _visible_tokens(evidence: VisualEvidence) -> set[str]:
    tokens: set[str] = set()
    for box in evidence.ocr_boxes:
        for tok in _TOKEN_RE.findall(box.text.lower()):
            if len(tok) >= 2:
                tokens.add(tok)
    return tokens


def check_content_preservation(
    evidence: VisualEvidence,
    contract: EducationalContract,
) -> tuple[bool, dict[str, float | int | list[str]]]:
    """Verify visible OCR text preserves required concepts/formulas (never checks source comments)."""
    if evidence.render_status != "completed":
        return False, {"visible_token_count": 0, "coverage": 0.0, "reason": ["render_failed"]}
    if not evidence.ocr_boxes:
        return False, {"visible_token_count": 0, "coverage": 0.0, "reason": ["no_visible_ocr_text"]}

    visible = _visible_tokens(evidence)
    if not visible:
        return False, {"visible_token_count": 0, "coverage": 0.0, "reason": ["empty_ocr_tokens"]}

    expected_tokens: set[str] = set()
    for text in (*contract.required_concepts, *contract.required_formulas):
        for tok in _TOKEN_RE.findall(text.lower()):
            if len(tok) >= 2 and tok not in {"frac", "text", "vec", "lim", "sum", "int", "cos", "sin"}:
                expected_tokens.add(tok)

    if not expected_tokens:
        # Still require at least 2 distinct visible words so a single giant title cannot game preservation
        ok = len(visible) >= 2
        return ok, {"visible_token_count": len(visible), "coverage": 1.0 if ok else 0.0}

    matched = visible & expected_tokens
    coverage = len(matched) / float(len(expected_tokens))
    # Require non-trivial visible coverage AND at least 2 distinct visible tokens
    ok = coverage >= 0.20 and len(visible) >= 2
    return ok, {
        "visible_token_count": len(visible),
        "expected_token_count": len(expected_tokens),
        "matched_token_count": len(matched),
        "coverage": coverage,
    }


def score_legibility(
    evidence: VisualEvidence,
    contract: EducationalContract,
    *,
    min_readable_height_px: int = 14,
) -> tuple[float, dict[str, float]]:
    if evidence.render_status != "completed" or not evidence.ocr_boxes:
        return 0.0, {"avg_confidence": 0.0, "height_score": 0.0, "persistence": 0.0, "text_overlap": 1.0}

    boxes = evidence.ocr_boxes
    avg_conf = sum(b.confidence for b in boxes) / float(len(boxes))
    readable_frac = sum(1 for b in boxes if b.height >= min_readable_height_px) / float(len(boxes))

    # Penalize single-frame flashes: check how many timestamps contain OCR text
    ts_with_text = len({round(b.timestamp, 3) for b in boxes})
    total_ts = max(1, len(evidence.sampled_timestamps))
    persistence = min(1.0, ts_with_text / float(total_ts))

    # Guard against oversized single-title gaming: require >1 distinct text region or >1 timestamp
    distinct_texts = len({b.text.strip().lower() for b in boxes if b.text.strip()})
    diversity_factor = 1.0 if (distinct_texts >= 2 or len(boxes) >= 2) else 0.55

    preserved, _ = check_content_preservation(evidence, contract)
    pres_factor = 1.0 if preserved else 0.25

    raw_score = (
        0.35 * avg_conf
        + 0.35 * readable_frac
        + 0.20 * persistence
        + 0.10 * (1.0 - evidence.overlap_ratio)
    )
    final_score = clamp01(raw_score * diversity_factor * pres_factor)
    return final_score, {
        "avg_confidence": avg_conf,
        "readable_fraction": readable_frac,
        "persistence": persistence,
        "diversity_factor": diversity_factor,
        "preserved": 1.0 if preserved else 0.0,
    }


def score_focus(
    evidence: VisualEvidence,
    *,
    min_occupancy: float = 0.02,
    max_occupancy: float = 0.45,
) -> tuple[float, dict[str, float]]:
    if evidence.render_status != "completed":
        return 0.0, {"beat_count": 0.0, "inside_rate": 0.0}
    beats = evidence.focus_measurements
    if not beats:
        return 0.5, {"beat_count": 0.0, "inside_rate": 1.0}

    beat_scores: list[float] = []
    inside_count = 0
    for m in beats:
        if not m.inside_frame:
            beat_scores.append(0.0)
            continue
        inside_count += 1
        dist_score = clamp01(1.0 - m.focal_distance * 1.5)
        if m.viewport_occupancy < min_occupancy:
            occ_score = m.viewport_occupancy / max(1e-6, min_occupancy)
        elif m.viewport_occupancy > max_occupancy:
            occ_score = clamp01(1.0 - (m.viewport_occupancy - max_occupancy) / (1.0 - max_occupancy))
        else:
            occ_score = 1.0
        clip_pen = clamp01(1.0 - m.clipped_ratio)
        beat_scores.append(0.45 * dist_score + 0.35 * occ_score + 0.20 * clip_pen)

    avg_focus = clamp01(sum(beat_scores) / float(len(beat_scores)))
    return avg_focus, {
        "beat_count": float(len(beats)),
        "inside_rate": inside_count / float(len(beats)),
    }


def compute_deterministic_components(
    baseline: VisualEvidence,
    candidate: VisualEvidence,
    contract: EducationalContract,
) -> dict[str, MetricScore]:
    b_frame, b_frame_raw = score_framing(baseline)
    c_frame, c_frame_raw = score_framing(candidate)

    b_leg, b_leg_raw = score_legibility(baseline, contract)
    c_leg, c_leg_raw = score_legibility(candidate, contract)

    b_foc, b_foc_raw = score_focus(baseline)
    c_foc, c_foc_raw = score_focus(candidate)

    return {
        "framing": MetricScore(
            name="framing",
            baseline=b_frame,
            candidate=c_frame,
            relative=relative_score(c_frame, b_frame),
            raw={"baseline": b_frame_raw, "candidate": c_frame_raw},
        ),
        "legibility": MetricScore(
            name="legibility",
            baseline=b_leg,
            candidate=c_leg,
            relative=relative_score(c_leg, b_leg),
            raw={"baseline": b_leg_raw, "candidate": c_leg_raw},
        ),
        "focus": MetricScore(
            name="focus",
            baseline=b_foc,
            candidate=c_foc,
            relative=relative_score(c_foc, b_foc),
            raw={"baseline": b_foc_raw, "candidate": c_foc_raw},
        ),
    }


def compose_reward(
    *,
    framing_relative: float,
    legibility_relative: float,
    focus_relative: float,
    pairwise_preference: float,
) -> float:
    return clamp01(
        WEIGHT_FRAMING * framing_relative
        + WEIGHT_LEGIBILITY * legibility_relative
        + WEIGHT_FOCUS * focus_relative
        + WEIGHT_PAIRWISE * pairwise_preference
    )


__all__ = [
    "WEIGHT_FOCUS",
    "WEIGHT_FRAMING",
    "WEIGHT_LEGIBILITY",
    "WEIGHT_PAIRWISE",
    "check_content_preservation",
    "compose_reward",
    "compute_deterministic_components",
    "relative_score",
    "score_focus",
    "score_framing",
    "score_legibility",
]
