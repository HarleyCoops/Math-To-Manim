"""Recover the full codegen reply of a Mythos run from the Claude Code session transcript.

`claude -p --output-format text` prints only the last assistant message. When
the reply is longer than one message, the first parts are in the session
transcript only. This script joins the parts and writes them to the run folder.

    python recover_codegen.py RUN_DIR [CONFIG_DIR]
"""

import json
import os
import sys
from pathlib import Path

run_dir = Path(sys.argv[1]).resolve()
config = Path(sys.argv[2] if len(sys.argv) > 2
              else os.path.expandvars(r"%USERPROFILE%\.claude-personal"))
tail = (run_dir / "07_codegen.raw.txt").read_text(encoding="utf-8")
probe = tail.strip().splitlines()[-3].strip()

candidates = sorted(config.glob("projects/*/*.jsonl"), key=lambda p: p.stat().st_mtime,
                    reverse=True)[:40]
found = None
for path in candidates:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        continue
    if "MYTHOS" in text or probe[:40] in text:
        if json.dumps(probe)[1:41] in text or probe[:40] in text:
            found = path
            break
if found is None:
    raise SystemExit("no transcript holds the codegen reply")

parts = []
for line in found.read_text(encoding="utf-8", errors="replace").splitlines():
    try:
        event = json.loads(line)
    except json.JSONDecodeError:
        continue
    message = event.get("message") or {}
    if event.get("type") != "assistant" or message.get("role") != "assistant":
        continue
    text = "".join(block.get("text", "") for block in message.get("content", [])
                   if isinstance(block, dict) and block.get("type") == "text")
    if text:
        parts.append({"chars": len(text), "stop": message.get("stop_reason"),
                      "id": message.get("id"), "text": text})

# The transcript can hold one message as several lines; keep the longest per id.
by_id = {}
order = []
for part in parts:
    key = part["id"] or len(order)
    if key not in by_id:
        order.append(key)
        by_id[key] = part
    elif part["chars"] > by_id[key]["chars"]:
        by_id[key] = part
parts = [by_id[key] for key in order]

report = {"transcript": found.name, "parts": [{k: p[k] for k in ("chars", "stop")} for p in parts],
          "heads": [p["text"][:60] for p in parts], "tails": [p["text"][-60:] for p in parts]}
(run_dir / "07_codegen.parts.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
for index, part in enumerate(parts):
    (run_dir / f"07_codegen.part{index}.txt").write_text(part["text"], encoding="utf-8")
print(json.dumps(report, indent=2))
