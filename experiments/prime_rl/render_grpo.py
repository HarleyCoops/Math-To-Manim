"""Train a small LoRA adapter on three numeric Manim code tokens with live sandbox rewards."""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import torch

from experiments.prime_rl.local_render import (
    ROOT,
    load_task_rows,
    revision,
    save,
    score_edit,
)

MODEL = "HuggingFaceTB/SmolLM2-135M"
REVISION = "93efa2f097d58c2a74874c7e644dbc9b0cee75a2"
# Two decimal digits for font_size, then one fractional digit for .scale(0.d).
GRAMMAR = ("123", "0123456789", "123456789")
TEMPERATURE = 1.5


def template(task):
    """Expose just the three trainable token positions in a fixed, reviewed template."""
    base = revision(task, "layout")
    meta, code = base.split("</revision_meta>\n<manim_code>\n")
    prefix, rest = code.split("font_size=32", 1)
    middle, tail = rest.split(".scale(1.1)", 1)
    return (
        json.loads(meta.removeprefix("<revision_meta>")),
        prefix + "font_size=",
        middle + ".scale(0.",
        ")" + tail,
    )


def complete(task, digits):
    if len(digits) != 3 or not all(d in allowed for d, allowed in zip(digits, GRAMMAR)):
        raise ValueError("Out-of-grammar edit")
    meta, prefix, middle, tail = template(task)
    objects = {o["id"]: o for o in meta["scene_spec_patch"]["objects"]}
    objects["title"]["font_size"] = int(digits[:2])
    objects["formula"]["scale"] = int(digits[2]) / 10
    meta["rationale"] = "Adjust the title font size and formula scale."
    return f"<revision_meta>{json.dumps(meta)}</revision_meta>\n<manim_code>\n{prefix}{digits[:2]}{middle}{digits[2]}{tail}"


def policy(model, tokenizer, task, count, *, actions=None, greedy=False):
    """Sample or recompute conditional distributions under exactly the same token masks."""
    _, prefix, middle, _ = template(task)
    prompt = "# Repair the tiny title and formula for readability.\n" + prefix

    def encode(text):
        return tokenizer.encode(text, add_special_tokens=False)

    ids = torch.tensor([encode(prompt)] * count)
    logits, choices = [], []
    for i, allowed in enumerate(GRAMMAR):
        if i == 2:
            ids = torch.cat((ids, torch.tensor([encode(middle)] * count)), dim=1)
        tokens = torch.tensor([encode(c)[0] for c in allowed])
        dist = model(ids, use_cache=False, logits_to_keep=1).logits[:, -1, tokens] / TEMPERATURE
        logp = dist.log_softmax(dim=-1)
        if actions is not None:
            pick = actions[:, i]
        elif greedy:
            pick = logp.argmax(-1)
        else:
            pick = torch.multinomial(logp.exp(), 1).squeeze(1)
        ids = torch.cat((ids, tokens[pick, None]), dim=1)
        choices.append(pick)
        logits.append(logp)
    return torch.stack(choices, dim=1), logits


def objective(current, old, reference, actions, rewards):
    """Token-level clipped GRPO surrogate and exact KL on each allowed vocabulary."""
    adv = (rewards - rewards.mean()) / (rewards.std(unbiased=False) + 1e-6)
    losses = []
    for i, (new, prev, ref) in enumerate(zip(current, old, reference)):
        ratio = (new - prev).gather(1, actions[:, i : i + 1]).squeeze(1).exp()
        kl = (new.exp() * (new - ref)).sum(-1)
        losses.append(-torch.minimum(ratio * adv, ratio.clamp(0.8, 1.2) * adv) + 0.02 * kl)
    return torch.stack(losses).mean(), adv


def render_group(root, task, actions, workers, timeout):
    codes = ["".join(allowed[i] for allowed, i in zip(GRAMMAR, row)) for row in actions.tolist()]

    def render(index):
        row = score_edit(task, f"sample-{index}", complete(task, codes[index]), root, timeout, sandbox=True)
        row["digits"] = codes[index]
        return row

    with ThreadPoolExecutor(workers) as pool:
        rows = list(pool.map(render, range(len(codes))))
    save(root / "group.json", rows)
    print(root.name, [(r["digits"], r["reward"]) for r in rows], flush=True)
    if any(not r["evidence"]["rendered"] for r in rows):
        raise RuntimeError(f"Sandbox render failed, group excluded from training. See {root}/group.json")
    return rows


def tasks(split):
    return [
        t
        for t in load_task_rows(mode="repair", split=split)
        if t["defect_family"] == "below_readability_threshold"
    ]


def train(args):
    root = args.out.resolve()
    root.mkdir(parents=True)
    print(root, flush=True)
    torch.manual_seed(args.seed)
    torch.set_num_threads(3)
    training, val = tasks("train"), tasks("val")
    if not training or len(val) != 1 or {t["family_id"] for t in training} & {t["family_id"] for t in val}:
        raise ValueError("Expected training tasks and one disjoint validation family")
    manifest = {
        "status": "running",
        "review": "not_reviewed",
        "model": MODEL,
        "revision": REVISION,
        "seed": args.seed,
        "temperature": TEMPERATURE,
        "sandbox": "bubblewrap",
        "group_size": args.group_size,
        "steps": args.steps,
        "updates": [],
    }
    save(root / "manifest.json", manifest)
    try:
        _optimize(args, root, training, val, manifest)
    except (Exception, KeyboardInterrupt) as error:
        manifest.update(status="failed", error_type=type(error).__name__)
        save(root / "manifest.json", manifest)
        raise


def _optimize(args, root, training, val, manifest):
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
    base = AutoModelForCausalLM.from_pretrained(
        MODEL, revision=REVISION, dtype=torch.float32, use_safetensors=True
    )
    config = LoraConfig(r=4, lora_alpha=8, target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM")
    model = get_peft_model(base, config)
    model.eval()  # Disable dropout for both sampling and differentiable rescoring.
    params = [p for p in model.parameters() if p.requires_grad]
    manifest["trainable"] = sum(p.numel() for p in params)
    optimizer = torch.optim.AdamW(params, lr=0.0003, weight_decay=0.0)
    initial = [p.detach().clone() for p in params]

    @torch.no_grad()
    def validate(label):
        actions, _ = policy(model, tokenizer, val[0], 1, greedy=True)
        result = render_group(root / label, val[0], actions, 1, args.timeout)[0]
        manifest[label] = {
            "digits": result["digits"],
            "reward": result["reward"],
            "task_id": result["task_id"],
        }

    validate("before")
    for step in range(args.steps):
        task = training[step % len(training)]
        group = root / f"step-{step + 1:03}"
        with torch.no_grad():
            actions, old = policy(model, tokenizer, task, args.group_size)
            with model.disable_adapter():
                _, ref = policy(model, tokenizer, task, args.group_size, actions=actions)
        rows = render_group(group, task, actions, args.workers, args.timeout)
        rewards = torch.tensor([r["reward"] for r in rows])
        update = {"task_id": task["task_id"], "rewards": rewards.tolist(), "optimizer_steps": 0}
        if rewards.max() > rewards.min():
            for _ in range(2):
                optimizer.zero_grad(set_to_none=True)
                _, now = policy(model, tokenizer, task, args.group_size, actions=actions)
                loss, adv = objective(now, old, ref, actions, rewards)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
                optimizer.step()
                update.update(advantages=adv.tolist(), loss=loss.item())
                update["optimizer_steps"] += 1
        manifest["updates"].append(update)
        save(root / "manifest.json", manifest)
        model.save_pretrained(group / "adapter", save_embedding_layers=False)
    delta = sum((p.detach() - start).square().sum().item() for p, start in zip(params, initial)) ** 0.5
    if not delta > 0:
        raise RuntimeError("No weight change. Inspect the recorded group rewards.")
    validate("after")
    manifest.update(status="completed", adapter_change_l2=delta, checkpoint=f"{group.name}/adapter")
    save(root / "manifest.json", manifest)
    print(json.dumps(manifest, indent=2))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--group-size", type=int, default=4)
    cli.add_argument("--steps", type=int, default=2)
    cli.add_argument("--workers", type=int, default=2)
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--timeout", type=int, default=110)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    cli.add_argument("--out", type=Path, default=ROOT / "runs/astra/render-grpo" / stamp)
    args = cli.parse_args()
    if args.group_size < 2 or min(args.steps, args.workers, args.timeout) < 1:
        cli.error("Require at least two samples per group and positive steps, workers and timeout")
    if args.out.exists():
        cli.error("Output must be a new directory")
    train(args)


if __name__ == "__main__":
    main()
