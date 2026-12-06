"""Tests for Prime RL experiment ledger, redaction, and 2x2 comparison."""

from __future__ import annotations

from pathlib import Path

import pytest

from experiments.prime_rl.ledger import (
    ArmRecord,
    PrimeExperimentManifest,
    compare_four_arms,
    redact_text,
    write_manifest_atomic,
)


def test_ledger_redacts_secrets_and_writes_atomically(tmp_path: Path) -> None:
    assert "xyz" not in redact_text("PRIME_API_KEY=xyz")
    m = PrimeExperimentManifest(
        run_id="test-run",
        git_sha="a" * 40,
        dirty=True,
        publishable=False,
        environment_sha256="b" * 64,
        dataset_sha256="c" * 64,
        commands_executed=[{"cmd": ["prime"], "stderr": "token=supersecret123"}],
    )
    out = tmp_path / "manifest.json"
    write_manifest_atomic(out, m)
    text = out.read_text(encoding="utf-8")
    assert "supersecret123" not in text
    assert "[REDACTED]" in text


def test_compare_four_arms_evaluates_predeclared_thresholds() -> None:
    shared_ids = ["t1", "t2", "t3"]
    arms = {
        "A": ArmRecord(arm="A", config_path="a.toml", config_sha256="1" * 64, win_rate=0.40, content_preservation_rate=0.95, judge_order_consistency=0.94, task_ids=shared_ids),
        "B": ArmRecord(arm="B", config_path="b.toml", config_sha256="2" * 64, win_rate=0.48, content_preservation_rate=0.95, judge_order_consistency=0.93, task_ids=shared_ids),
        "C": ArmRecord(arm="C", config_path="c.toml", config_sha256="3" * 64, win_rate=0.52, content_preservation_rate=0.94, judge_order_consistency=0.92, task_ids=shared_ids),
        "D": ArmRecord(arm="D", config_path="d.toml", config_sha256="4" * 64, win_rate=0.60, content_preservation_rate=0.94, judge_order_consistency=0.95, task_ids=shared_ids),
    }
    comp = compare_four_arms(arms)
    assert comp["d_minus_a_win_rate_pp"] == 20.0
    assert comp["success_criteria_met"] is True

    # Negative result still computes cleanly without throwing
    arms["D"].win_rate = 0.45
    neg = compare_four_arms(arms)
    assert neg["success_criteria_met"] is False

    # Mismatched task IDs raise
    arms["D"].task_ids = ["other"]
    with pytest.raises(ValueError, match="task_ids"):
        compare_four_arms(arms)
