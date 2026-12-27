"""Measure the exact probability of passing the source readability check after GRPO."""

import argparse
import json
from pathlib import Path

import torch

from experiments.prime_rl.local_render import evaluate_deterministic, save
from experiments.prime_rl.render_grpo import (
    GRAMMAR,
    MODEL,
    REVISION,
    complete,
    policy,
    tasks,
)


def source_mask(task):
    """Evaluate only the source heuristic. No render or visual credit is inferred."""
    mask = []
    for a in GRAMMAR[0]:
        for b in GRAMMAR[1]:
            scores = []
            for c in GRAMMAR[2]:
                det = evaluate_deterministic(complete(task, a + b + c), task)
                scores.append(det.details["repair_reason"] == "readability_restored")
            mask.append(scores)
    return torch.tensor(mask)


@torch.no_grad()
def distribution(model, tokenizer, task):
    # The third distribution is conditioned on the first two tokens only.
    actions = torch.tensor([[i, j, 0] for i in range(len(GRAMMAR[0])) for j in range(len(GRAMMAR[1]))])
    weights = []
    for batch in actions.split(5):
        _, (first, second, third) = policy(model, tokenizer, task, len(batch), actions=batch)
        joint = first.gather(1, batch[:, :1]) + second.gather(1, batch[:, 1:2]) + third
        weights.append(joint.double().exp())
    probs = torch.cat(weights)
    if abs(probs.sum().item() - 1) > 1e-5:
        raise ValueError("Invalid action distribution")
    return probs


def evaluate(root: Path):
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    run = json.loads((root / "manifest.json").read_text())
    task = tasks("val")[0]
    if (
        run["status"] != "completed"
        or run["model"] != MODEL
        or run["revision"] != REVISION
        or run["after"]["task_id"] != task["task_id"]
    ):
        raise ValueError("Expected a completed local SmolLM2 repair run")
    torch.set_num_threads(3)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    base = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=REVISION, dtype=torch.float32, use_safetensors=True
    )
    model = PeftModel.from_pretrained(base, root / run["checkpoint"])
    model.eval()
    mask = source_mask(task)
    with model.disable_adapter():
        before = distribution(model, tokenizer, task)
    after = distribution(model, tokenizer, task)
    summary = {
        "task_id": task["task_id"],
        "combinations": mask.numel(),
        "source_pass_count": int(mask.sum()),
        "base_pass_probability": before[mask].sum().item(),
        "adapter_pass_probability": after[mask].sum().item(),
    }
    save(root / "readability.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    evaluate(parser.parse_args().run)
