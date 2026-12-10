"""Read the layout record of a draft render and find text that a viewer cannot read.

The kit writes the record when ``FABLE_LAYOUT`` is set (see ``kit/fable_kit.py``):
a list of snapshots, one after each ``play`` and ``wait`` of an act. A snapshot
holds one box for each text on screen, in frame units with the origin at the
frame centre. The visible frame is ``FRAME_W`` x ``FRAME_H`` at every zoom,
because a box of a world object is recorded after the camera projection.

This module is pure Python. It needs no Manim.

Keys of a box that this module reads: ``id``, ``kind`` (``text``, ``tex``,
``other``), ``fixed`` (fixed in frame), ``x0 y0 x1 y1``, ``h``, ``opacity``,
``text``. Optional keys: ``em`` (the size of the type on screen; it replaces
``h`` in the size test), ``lines`` (number of text lines), ``cover`` (a
full-screen plate hides everything else: the headline), ``plate`` (the id of a
box that is the background of this one). Optional key of a snapshot: ``zoom``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

FRAME_W = 14.222
FRAME_H = 8.0
KINDS = ("overlap", "off_frame", "too_small")

#: A box below this opacity is not on screen for a viewer.
MIN_OPACITY = 0.15
#: A box may leave the safe frame by this much before it is a problem.
EDGE_TOLERANCE = 0.05
#: A world box is tested against the frame edge only up to this zoom. In a
#: close-up, text that the frame edge cuts is normal.
REST_ZOOM = 1.05


def load_layout(path: Path) -> list[dict]:
    """The snapshots in ``path``. An empty list when the file is missing or broken."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if isinstance(data, dict):
        data = data.get("snapshots")
    if not isinstance(data, list):
        return []
    return [item for item in data if isinstance(item, dict)]


@dataclass
class _Box:
    id: str
    kind: str
    fixed: bool
    x0: float
    y0: float
    x1: float
    y1: float
    text: str
    size: float | None  # type size on screen for the size test; None: not known
    cover: bool
    plate: str

    @property
    def area(self) -> float:
        return max(0.0, self.x1 - self.x0) * max(0.0, self.y1 - self.y0)

    def clipped(self) -> "tuple[float, float, float, float]":
        return (max(self.x0, -FRAME_W / 2), max(self.y0, -FRAME_H / 2),
                min(self.x1, FRAME_W / 2), min(self.y1, FRAME_H / 2))

    @property
    def visible_area(self) -> float:
        x0, y0, x1, y1 = self.clipped()
        return max(0.0, x1 - x0) * max(0.0, y1 - y0)

    def name(self) -> str:
        return f'{self.id} "{self.text}"' if self.text else self.id


def _number(value: Any, default: float | None = None) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    return number if number == number and abs(number) != float("inf") else default


def _boxes(snapshot: dict) -> list[_Box]:
    boxes: list[_Box] = []
    raw = snapshot.get("boxes")
    for index, item in enumerate(raw if isinstance(raw, list) else []):
        if not isinstance(item, dict):
            continue
        corners = [_number(item.get(key)) for key in ("x0", "y0", "x1", "y1")]
        if any(value is None for value in corners):
            continue
        x0, y0, x1, y1 = corners  # type: ignore[misc]
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        opacity = _number(item.get("opacity"), 1.0)
        if opacity is not None and opacity < MIN_OPACITY:
            continue
        kind = str(item.get("kind") or "other")
        fixed = bool(item.get("fixed"))
        size = _number(item.get("em"))
        if size is None and fixed:
            # The height of a fixed box is the height on screen. The projected
            # box of a tilted world text is not, so a world box needs "em".
            height = _number(item.get("h"), y1 - y0) or 0.0
            lines = max(1.0, _number(item.get("lines"), 1.0) or 1.0)
            size = height / lines
        boxes.append(_Box(str(item.get("id") or f"box{index}"), kind, fixed, x0, y0, x1, y1,
                          " ".join(str(item.get("text") or "").split())[:60], size,
                          bool(item.get("cover")), str(item.get("plate") or "")))
    return boxes


def _intersection(a: _Box, b: _Box) -> float:
    ax0, ay0, ax1, ay1 = a.clipped()
    bx0, by0, bx1, by1 = b.clipped()
    return max(0.0, min(ax1, bx1) - max(ax0, bx0)) * max(0.0, min(ay1, by1) - max(ay0, by0))


def _same_thing(a: _Box, b: _Box) -> bool:
    """True for a box and its own copy (a glow, a ghost): same text, same place."""
    if a.text != b.text:
        return False
    both = max(a.x1, b.x1) - min(a.x0, b.x0), max(a.y1, b.y1) - min(a.y0, b.y0)
    union = max(1e-9, both[0] * both[1])
    shared = (max(0.0, min(a.x1, b.x1) - max(a.x0, b.x0))
              * max(0.0, min(a.y1, b.y1) - max(a.y0, b.y0)))
    return shared / union > 0.9


def analyze_layout(snapshots: list[dict], *, safe_margin: float = 0.12,
                   min_text_height: float = 0.2, overlap_share: float = 0.2) -> dict:
    """Layout problems of one act.

    Returns ``{"snapshots": n, "problems": [...], "counts": {kind: n}}``. A
    problem is ``{"t", "act", "kind", "detail", "ids", "count"}``. ``t`` is the
    act clock of the first snapshot that shows it. ``count`` is the number of
    snapshots that show it. Repeats of the same ``(kind, ids)`` are one problem.

    - ``overlap``: the visible parts of two boxes share more than
      ``overlap_share`` of the smaller one. A box and its plate, and a box and
      its own copy at the same place, are not an overlap.
    - ``off_frame``: a box leaves the frame minus ``safe_margin`` by more than
      0.05. A fixed box is always tested. A world box is tested only when the
      zoom is at most 1.05 and a part of it is on screen.
    - ``too_small``: a ``text`` or ``tex`` box whose type is smaller than
      ``min_text_height`` on screen in at least 2 snapshots.

    While a ``cover`` box (the headline) is on screen, only cover boxes are tested.
    The key ``recorder_errors`` is present when a snapshot holds an ``error``.
    """
    problems: dict[tuple[str, tuple[str, ...]], dict[str, Any]] = {}
    small: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    total = 0
    safe_x = FRAME_W / 2 - safe_margin
    safe_y = FRAME_H / 2 - safe_margin

    def note(kind: str, ids: tuple[str, ...], t: float, act: Any, detail: str) -> None:
        key = (kind, ids)
        if key in problems:
            problems[key]["count"] += 1
        else:
            problems[key] = {"t": t, "act": act, "kind": kind, "detail": detail,
                             "ids": list(ids), "count": 1}

    for snapshot in snapshots:
        if not isinstance(snapshot, dict):
            continue
        total += 1
        if snapshot.get("error"):
            errors.append(" ".join(str(snapshot["error"]).split())[:200])
        t = round(_number(snapshot.get("t"), 0.0) or 0.0, 2)
        act = snapshot.get("act")
        zoom = _number(snapshot.get("zoom"), 1.0) or 1.0
        boxes = _boxes(snapshot)
        covers = [box for box in boxes if box.cover]
        if covers:
            boxes = covers

        for box in boxes:
            if box.area <= 0:
                continue
            if not box.fixed and (zoom > REST_ZOOM or box.visible_area <= 0):
                continue
            excess = {"left": -safe_x - box.x0, "right": box.x1 - safe_x,
                      "bottom": -safe_y - box.y0, "top": box.y1 - safe_y}
            side = max(excess, key=lambda name: excess[name])
            if excess[side] > EDGE_TOLERANCE:
                where = "fixed in frame" if box.fixed else "in the scene"
                note("off_frame", (box.id,), t, act,
                     f"{box.name()} ({where}) leaves the frame at the {side} "
                     f"by {excess[side]:.2f} units")

        seen = [box for box in boxes if box.visible_area > 0]
        for i, a in enumerate(seen):
            for b in seen[i + 1:]:
                if a.id == b.id or a.plate == b.id or b.plate == a.id or _same_thing(a, b):
                    continue
                smaller = min(a.visible_area, b.visible_area)
                share = _intersection(a, b) / smaller if smaller > 0 else 0.0
                if share > overlap_share:
                    first, second = sorted((a, b), key=lambda box: box.id)
                    note("overlap", (first.id, second.id), t, act,
                         f"{first.name()} and {second.name()} overlap "
                         f"({share:.0%} of the smaller box)")

        for box in seen:
            if box.kind not in ("text", "tex") or box.size is None:
                continue
            if box.size < min_text_height:
                entry = small.setdefault(box.id, {"t": t, "act": act, "box": box,
                                                  "size": box.size, "count": 0})
                entry["count"] += 1
                entry["size"] = min(entry["size"], box.size)

    for box_id, entry in small.items():
        if entry["count"] < 2:
            continue
        problems[("too_small", (box_id,))] = {
            "t": entry["t"], "act": entry["act"], "kind": "too_small",
            "detail": (f"{entry['box'].name()} is {entry['size']:.2f} units high on screen; "
                       f"the minimum is {min_text_height:g}"),
            "ids": [box_id], "count": entry["count"]}

    ordered = sorted(problems.values(), key=lambda p: (p["t"], KINDS.index(p["kind"]), p["ids"]))
    for problem in ordered:
        if problem["count"] > 1:
            problem["detail"] += f" (in {problem['count']} snapshots)"
    counts = {kind: sum(1 for p in ordered if p["kind"] == kind) for kind in KINDS}
    report: dict[str, Any] = {"snapshots": total, "problems": ordered, "counts": counts}
    if errors:
        report["recorder_errors"] = errors[:5]
    return report


def format_layout(report: dict, limit: int = 12) -> str:
    """The report as short lines for an agent. An empty string when there is no problem."""
    problems = [p for p in (report or {}).get("problems") or [] if isinstance(p, dict)]
    if not problems:
        return ""
    counts = (report or {}).get("counts") or {}
    summary = ", ".join(f"{counts.get(kind, 0)} {kind}" for kind in KINDS if counts.get(kind))
    lines = [f"Layout: {len(problems)} problem(s) in {report.get('snapshots', 0)} snapshots"
             + (f" ({summary})" if summary else "") + ". t is the act clock in seconds."]
    for problem in problems[:max(0, limit)]:
        act = problem.get("act")
        where = f"t={problem.get('t', 0):.1f}s" + (f" act {act}" if act is not None else "")
        lines.append(f"- {where} {problem.get('kind')}: {problem.get('detail')}")
    more = len(problems) - max(0, limit)
    if more > 0:
        lines.append(f"... and {more} more")
    return "\n".join(lines)
