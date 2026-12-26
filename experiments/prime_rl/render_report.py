"""Build a local validation report from a completed render experiment."""

from html import escape
from pathlib import Path


def card(row: dict, selected: bool) -> str:
    evidence = row["evidence"]
    path = escape(row["path"])
    if evidence["rendered"]:
        clip = (
            f'<video controls muted loop preload="none" poster="{path}/frames/frame_0.png" '
            f'src="{path}/{escape(evidence["video"])}"></video>'
        )
        detail = f"Frame score {evidence['telemetry_score']:.3f}"
    else:
        clip = f"<pre>{escape(evidence.get('error', 'No video'))}</pre>"
        detail = "Render failed"
    status = " <strong>Policy pick</strong>" if selected else ""
    return f"""<article>
    <h3>{escape(row["action"].title())} · {row["reward"]:.3f}{status}</h3>
    {clip}<p>{detail} · <a href="{path}/scene.py">Source</a> · <a href="{path}/result.json">Metrics</a></p>
    </article>"""


def write_report(root: Path, manifest: dict, policy: dict, validation: list[dict]) -> None:
    metrics = manifest["validation"]
    scores = "".join(
        f"<tr><td>{name.title()}</td><td>{m['mean_reward']:.4f}</td>"
        f"<td>{m['mean_telemetry']:.4f}</td><td>{m['render_rate']:.0%}</td></tr>"
        for name, m in metrics.items()
    )
    sections = []
    for task in dict.fromkeys(row["task_id"] for row in validation):
        pair = [row for row in validation if row["task_id"] == task]
        defect = pair[0]["defect_family"]
        cards = "".join(card(r, r["action"] == policy[defect]["action"]) for r in pair)
        sections.append(f"<h2>{escape(defect.replace('_', ' ').capitalize())}</h2><section>{cards}</section>")
    html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Math-To-Manim repair experiment</title>
    <style>
    body{{max-width:1100px;margin:3rem auto;padding:0 4%;font:16px/1.5 system-ui;color:#182736;background:#f7f8fa}}
    section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:1.2rem}}
    h2{{margin:2em 0 .25em}} h3{{margin:.4em 0}} strong,a{{color:#05635c}} strong{{float:right}}
    video,table{{width:100%}}video{{aspect-ratio:16/9;background:#0b0e14}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}
    table{{border-collapse:collapse;font-variant-numeric:tabular-nums}}td,th{{border-bottom:1px solid #ccd4db;text-align:left;padding:.5em 0}}
    </style><main>
    <h1>Manim repairs on held-out scenes</h1>
    <p>{manifest["rollouts"]} training and validation attempts · {manifest["failures"]} failed · Manim {escape(manifest["manim"])}
    · <a href="policy.json">Policy</a> · <a href="rollouts.jsonl">Rollouts</a></p>
    <p>The policy picks one edit per defect using training rewards. Uniform averages both edits equally.
    Reward includes source checks. Frame scores sample three instants and can miss visual defects.</p>
    <table><thead><tr><th>Strategy</th><th>Reward</th><th>Frame score</th><th>Rendered</th></tr></thead><tbody>{scores}</tbody></table>
    {"".join(sections)}</main></html>"""
    (root / "index.html").write_text(html, encoding="utf-8")
