import json

import pytest

torch = pytest.importorskip("torch")
from experiments.prime_rl import render_grpo as trainer
from experiments.prime_rl.local_render import evaluate_deterministic


def test_numeric_edits_and_metadata_match():
    task = trainer.tasks("train")[0]
    for digits in ("101", "328", "399"):
        completion = trainer.complete(task, digits)
        det = evaluate_deterministic(completion, task)
        assert det.eligible_for_sandbox and det.scene_class == task["scene_class"]
        assert f"font_size={digits[:2]}" in det.source and f".scale(0.{digits[2]})" in det.source
        meta = json.loads(completion.split("</revision_meta>")[0].removeprefix("<revision_meta>"))
        title, formula = meta["scene_spec_patch"]["objects"][:2]
        assert title["font_size"] == int(digits[:2])
        assert formula["scale"] == int(digits[2]) / 10
    for invalid in ("000", "410", "3x2", "12\n", "12", "1234"):
        with pytest.raises(ValueError):
            trainer.complete(task, invalid)


def test_grpo_prefers_higher_reward_and_ties_are_neutral():
    logits = torch.zeros((2, 2), requires_grad=True)
    now = [logits.log_softmax(-1)]
    old = [now[0].detach()]
    actions = torch.tensor([[0], [1]])
    loss, adv = trainer.objective(now, old, old, actions, torch.tensor([0.3, 0.9]))
    assert adv[0] < 0 < adv[1]
    loss.backward()
    assert logits.grad[0, 0] > 0 and logits.grad[1, 1] < 0
    loss, adv = trainer.objective(now, old, old, actions, torch.ones(2))
    assert loss.item() == 0 and torch.count_nonzero(adv) == 0


def test_failed_sandbox_excludes_whole_group(monkeypatch, tmp_path):
    def fail(*args, sandbox):
        assert sandbox
        return {"reward": 0, "evidence": {"rendered": False}}

    monkeypatch.setattr(trainer, "score_edit", fail)
    with pytest.raises(RuntimeError, match="excluded"):
        trainer.render_group(tmp_path, trainer.tasks("train")[0], torch.tensor([[0, 1, 2]]), 1, 5)
    assert (tmp_path / "group.json").exists()
