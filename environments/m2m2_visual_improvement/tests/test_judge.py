"""Tests for blinded A/B + B/A pairwise vision judge and calibration."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from m2m2_visual_improvement.dataset import build_dataset
from m2m2_visual_improvement.judge import (
    DeterministicVisualJudge,
    InfrastructureJudgeError,
    JudgeRequest,
    JudgeVote,
    evaluate_pairwise,
    run_calibration,
)


class ScriptedJudge:
    def __init__(self, votes: list[JudgeVote]):
        self.votes = list(votes)
        self.requests: list[JudgeRequest] = []

    def compare(self, request: JudgeRequest) -> JudgeVote:
        self.requests.append(request)
        return self.votes.pop(0)


class FailingJudge:
    def compare(self, request: JudgeRequest) -> JudgeVote:
        raise RuntimeError("upstream 503")


def test_evaluate_pairwise_blinds_both_orders_and_neutralizes_disagreement(tmp_path: Path) -> None:
    tasks, _ = build_dataset()
    contract = tasks[0].contract
    base_img = tmp_path / "base.png"
    cand_img = tmp_path / "cand.png"
    Image.new("RGB", (64, 64), "#000000").save(base_img)
    Image.new("RGB", (64, 64), "#ffffff").save(cand_img)

    # Consistent win: A wins when candidate is A, B wins when candidate is B
    win_judge = ScriptedJudge([JudgeVote(winner="A"), JudgeVote(winner="B")])
    j_win = evaluate_pairwise(
        task_id=tasks[0].task_id,
        baseline_sheet=base_img,
        candidate_sheet=cand_img,
        contract=contract,
        client=win_judge,
    )
    assert j_win.order_consistent is True
    assert j_win.verdicts == ("win", "win")
    assert j_win.score == 1.0
    assert win_judge.requests[0].image_a_path == cand_img
    assert win_judge.requests[1].image_a_path == base_img
    assert win_judge.requests[0].temperature == 0.0

    # Disagreement: both say A wins -> maps to win then loss -> neutralized to 0.5
    inconsistent = ScriptedJudge([JudgeVote(winner="A"), JudgeVote(winner="A")])
    j_inc = evaluate_pairwise(
        task_id=tasks[0].task_id,
        baseline_sheet=base_img,
        candidate_sheet=cand_img,
        contract=contract,
        client=inconsistent,
    )
    assert j_inc.order_consistent is False
    assert j_inc.score == 0.5


def test_judge_failure_raises_infrastructure_exclusion(tmp_path: Path) -> None:
    tasks, _ = build_dataset()
    img = tmp_path / "x.png"
    Image.new("RGB", (32, 32), "#000000").save(img)
    with pytest.raises(InfrastructureJudgeError):
        evaluate_pairwise(
            task_id=tasks[0].task_id,
            baseline_sheet=img,
            candidate_sheet=img,
            contract=tasks[0].contract,
            client=FailingJudge(),
        )


def test_deterministic_judge_calibration(tmp_path: Path) -> None:
    tasks, _ = build_dataset()
    blank = tmp_path / "blank.png"
    rich = tmp_path / "rich.png"
    Image.new("RGB", (100, 50), "#f3ecd8").save(blank)
    r = Image.new("RGB", (100, 50), "#f3ecd8")
    ImageDraw.Draw(r).rectangle((10, 10, 90, 40), fill="#241a12")
    r.save(rich)

    cal = run_calibration(
        [(tasks[0].task_id, blank, rich, tasks[0].contract, "win")],
        DeterministicVisualJudge(),
    )
    assert cal["order_consistency"] == 1.0
    assert cal["passed"] is True
