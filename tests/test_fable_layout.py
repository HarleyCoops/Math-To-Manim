"""fable.tools.layout: read a layout record and find text that cannot be read."""

from __future__ import annotations

import json

from fable.tools import layout
from fable.tools.layout import analyze_layout, format_layout, load_layout


def box(box_id, x0, y0, x1, y1, *, kind="text", fixed=True, **extra):
    return {"id": box_id, "kind": kind, "fixed": fixed, "x0": x0, "y0": y0, "x1": x1,
            "y1": y1, "h": y1 - y0, "opacity": 1.0, "text": f"text of {box_id}", **extra}


def snap(t, *boxes, act=1, **extra):
    return {"t": t, "act": act, "boxes": list(boxes), **extra}


def kinds(report):
    return [(p["kind"], p["ids"]) for p in report["problems"]]


# --------------------------------------------------------------------- #
# load                                                                   #
# --------------------------------------------------------------------- #

def test_frame_constants():
    assert (layout.FRAME_W, layout.FRAME_H) == (14.222, 8.0)


def test_load_layout_reads_a_list_and_survives_bad_files(tmp_path):
    path = tmp_path / "layout.json"
    assert load_layout(path) == []
    assert load_layout(tmp_path) == []  # a folder
    path.write_text("{not json", encoding="utf-8")
    assert load_layout(path) == []
    path.write_text(json.dumps({"snapshots": [snap(1.0)]}), encoding="utf-8")
    assert load_layout(path) == [snap(1.0)]
    path.write_text(json.dumps({"other": 1}), encoding="utf-8")
    assert load_layout(path) == []
    path.write_text(json.dumps([snap(1.0), "junk", 3, snap(2.0)]), encoding="utf-8")
    assert load_layout(path) == [snap(1.0), snap(2.0)]


# --------------------------------------------------------------------- #
# analyze                                                                #
# --------------------------------------------------------------------- #

def test_a_clean_layout_has_no_problem():
    snapshots = [snap(3.0, box("caption1", -4.0, -3.65, 4.0, -3.0),
                      box("card1", -3.0, 2.9, 3.0, 3.65, kind="tex"),
                      box("tex1", -2.0, -0.5, 2.0, 0.5, kind="tex", fixed=False, em=0.5))]
    report = analyze_layout(snapshots)
    assert report == {"snapshots": 1, "problems": [],
                      "counts": {"overlap": 0, "off_frame": 0, "too_small": 0}}
    assert format_layout(report) == ""
    assert analyze_layout([]) == {"snapshots": 0, "problems": [],
                                  "counts": {"overlap": 0, "off_frame": 0, "too_small": 0}}


def test_overlap_uses_the_share_of_the_smaller_box():
    big = box("card1", -3.0, 0.0, 3.0, 2.0)
    quarter = box("label1", 2.5, 0.0, 3.5, 1.0)      # half of it is inside the card
    touch = box("label2", -3.9, 0.0, -2.9, 1.0)      # a tenth of it is inside
    report = analyze_layout([snap(4.0, big, quarter, touch)])
    assert kinds(report) == [("overlap", ["card1", "label1"])]
    problem = report["problems"][0]
    assert problem["t"] == 4.0 and problem["act"] == 1 and problem["count"] == 1
    assert '"text of card1"' in problem["detail"] and "50% of the smaller box" in problem["detail"]
    # The share is a parameter.
    assert ("overlap", ["card1", "label2"]) in kinds(
        analyze_layout([snap(4.0, big, quarter, touch)], overlap_share=0.05))
    assert kinds(analyze_layout([snap(4.0, big, quarter)], overlap_share=0.6)) == []


def test_overlap_ignores_plates_copies_and_invisible_parts():
    words = box("caption1", -3.0, -3.6, 3.0, -3.0, plate="plate1")
    plate = box("plate1", -3.2, -3.7, 3.2, -2.9, kind="other")
    assert kinds(analyze_layout([snap(1.0, words, plate)])) == []
    # A glow or ghost copy: same text at the same place.
    original = box("tex1", 0.0, 0.0, 2.0, 1.0, kind="tex", text="a+b")
    ghost = box("tex2", 0.01, 0.0, 2.0, 1.0, kind="tex", text="a+b")
    assert kinds(analyze_layout([snap(1.0, original, ghost)])) == []
    other = box("tex3", 0.01, 0.0, 2.0, 1.0, kind="tex", text="c+d")
    assert kinds(analyze_layout([snap(1.0, original, other)])) == [("overlap", ["tex1", "tex3"])]
    # Two world boxes that overlap outside the frame: nobody sees it.
    far_a = box("t1", 20.0, 0.0, 22.0, 1.0, fixed=False)
    far_b = box("t2", 20.5, 0.0, 22.5, 1.0, fixed=False)
    assert kinds(analyze_layout([snap(1.0, far_a, far_b)])) == []
    # A box below the opacity limit is not on screen.
    faint = box("t3", 0.0, 0.0, 2.0, 1.0, opacity=0.1)
    assert kinds(analyze_layout([snap(1.0, original, faint)])) == []


def test_off_frame_uses_the_safe_margin_and_a_tolerance():
    edge = layout.FRAME_W / 2 - 0.12                 # the safe frame on the right
    inside = box("a", 0.0, 0.0, edge + 0.04, 1.0)    # inside the 0.05 tolerance
    outside = box("b", 0.0, -2.0, edge + 0.06, -1.0)
    report = analyze_layout([snap(2.0, inside, outside)])
    assert kinds(report) == [("off_frame", ["b"])]
    detail = report["problems"][0]["detail"]
    assert "leaves the frame at the right by 0.06 units" in detail and "fixed in frame" in detail
    for name, coords in (("left", (-7.5, 0.0, -6.0, 1.0)), ("top", (0.0, 3.5, 1.0, 4.2)),
                         ("bottom", (0.0, -4.5, 1.0, -3.0))):
        found = analyze_layout([snap(2.0, box("x", *coords))])["problems"]
        assert len(found) == 1 and f"at the {name}" in found[0]["detail"], name
    # A wider margin makes the safe frame smaller.
    assert kinds(analyze_layout([snap(2.0, inside)], safe_margin=0.5)) == [("off_frame", ["a"])]


def test_off_frame_for_world_boxes_only_at_rest_and_when_partly_visible():
    cut = box("tex1", 5.0, 0.0, 9.0, 1.0, kind="tex", fixed=False, em=0.5)
    assert kinds(analyze_layout([snap(2.0, cut)])) == [("off_frame", ["tex1"])]
    assert kinds(analyze_layout([snap(2.0, cut, zoom=1.0)])) == [("off_frame", ["tex1"])]
    # In a close-up the frame edge may cut world text.
    assert kinds(analyze_layout([snap(2.0, cut, zoom=2.4)])) == []
    # A world box that is not on screen at all is not a problem; a fixed one is.
    away = box("tex2", 9.0, 0.0, 12.0, 1.0, kind="tex", fixed=False, em=0.5)
    assert kinds(analyze_layout([snap(2.0, away)])) == []
    lost = box("caption1", 9.0, 0.0, 12.0, 1.0)
    assert kinds(analyze_layout([snap(2.0, lost)])) == [("off_frame", ["caption1"])]


def test_too_small_needs_two_snapshots():
    tiny = box("label1", 0.0, 0.0, 1.0, 0.15)
    assert kinds(analyze_layout([snap(1.0, tiny)])) == []
    report = analyze_layout([snap(1.0, tiny), snap(2.0, tiny), snap(3.0, tiny)])
    assert kinds(report) == [("too_small", ["label1"])]
    problem = report["problems"][0]
    assert problem["t"] == 1.0 and problem["count"] == 3
    assert "0.15 units high" in problem["detail"] and "(in 3 snapshots)" in problem["detail"]
    assert report["counts"] == {"overlap": 0, "off_frame": 0, "too_small": 1}
    # The limit is a parameter; boxes that are not text are not tested.
    assert kinds(analyze_layout([snap(1.0, tiny), snap(2.0, tiny)], min_text_height=0.1)) == []
    plate = box("plate", 0.0, 0.0, 1.0, 0.15, kind="other")
    assert kinds(analyze_layout([snap(1.0, plate), snap(2.0, plate)])) == []


def test_too_small_prefers_the_type_size_and_knows_lines():
    # "em" (the type size on screen) decides when the recorder gives it.
    low_box = box("tex1", 0.0, 0.0, 0.3, 0.12, kind="tex", em=0.5)   # a single "x"
    assert kinds(analyze_layout([snap(1.0, low_box), snap(2.0, low_box)])) == []
    small_type = box("tex2", 0.0, 0.0, 3.0, 1.0, kind="tex", em=0.12)
    assert kinds(analyze_layout([snap(1.0, small_type), snap(2.0, small_type)])) == [
        ("too_small", ["tex2"])]
    # Without "em": a fixed box of three lines is tested by the height of one line.
    three = box("text1", 0.0, 0.0, 3.0, 0.45, lines=3)
    assert kinds(analyze_layout([snap(1.0, three), snap(2.0, three)])) == [
        ("too_small", ["text1"])]
    # Without "em" the projected box of a world text says nothing about its type.
    world = box("text2", 0.0, 0.0, 3.0, 0.1, fixed=False)
    assert kinds(analyze_layout([snap(1.0, world), snap(2.0, world)])) == []


def test_repeats_merge_into_one_problem_with_the_first_time():
    a = box("caption1", -3.0, -3.6, 3.0, -3.0)
    b = box("tex1", -1.0, -3.4, 1.0, -2.8, kind="tex", fixed=False, em=0.5)
    report = analyze_layout([snap(5.0, a, b), snap(6.5, a, b), snap(8.0, a),
                             snap(9.0, a, b, act=1)])
    assert kinds(report) == [("overlap", ["caption1", "tex1"])]
    problem = report["problems"][0]
    assert problem["t"] == 5.0 and problem["count"] == 3
    assert problem["detail"].endswith("(in 3 snapshots)")
    assert report["snapshots"] == 4 and report["counts"]["overlap"] == 1


def test_problems_are_sorted_by_time():
    late = snap(9.0, box("a", 0.0, 0.0, 9.0, 1.0))
    early = snap(2.0, box("b", 0.0, 0.0, 9.0, 1.0), box("c", 0.5, 0.0, 9.0, 1.0, text="other"))
    report = analyze_layout([late, early])
    assert [p["t"] for p in report["problems"]] == [2.0, 2.0, 2.0, 9.0]
    assert [p["kind"] for p in report["problems"][:3]] == ["overlap", "off_frame", "off_frame"]


def test_a_cover_hides_the_rest():
    headline = box("headline1", -4.0, -0.5, 4.0, 0.5, cover=True)
    under = box("tex1", -1.0, -0.3, 1.0, 0.3, kind="tex", fixed=False, em=0.5)
    cut = box("text9", 0.0, 2.0, 9.0, 3.0)
    assert kinds(analyze_layout([snap(1.0, headline, under, cut)])) == []
    assert len(analyze_layout([snap(1.0, under, cut)])["problems"]) == 1
    wide = box("headline2", -8.0, -0.5, 8.0, 0.5, cover=True)
    assert kinds(analyze_layout([snap(1.0, wide, under)])) == [("off_frame", ["headline2"])]


def test_broken_snapshots_and_boxes_do_no_harm():
    snapshots = [
        {"t": 1.0, "error": "ValueError: bad  projection"},
        {"t": 2.0, "act": 2, "boxes": "junk"},
        {"t": 3.0, "act": 2, "boxes": [None, {"id": "x"}, {"id": "y", "x0": "a", "y0": 0,
                                                             "x1": 1, "y1": 1},
                                      box("ok", 3.0, 0.0, 1.0, 1.0),          # x0 > x1
                                      {"x0": 0, "y0": 0, "x1": float("nan"), "y1": 1}]},
        "junk", None,
        {"boxes": [box("late", 0.0, 0.0, 9.0, 1.0)]},
    ]
    report = analyze_layout(snapshots)
    assert report["snapshots"] == 4
    assert report["recorder_errors"] == ["ValueError: bad projection"]
    assert kinds(report) == [("off_frame", ["late"])]
    assert report["problems"][0]["t"] == 0.0 and report["problems"][0]["act"] is None


# --------------------------------------------------------------------- #
# format                                                                 #
# --------------------------------------------------------------------- #

def test_format_layout_gives_short_lines_and_a_limit():
    snapshots = [snap(float(k), box(f"text{k}", 0.0, 0.0, 9.0, 1.0), act=3) for k in range(1, 6)]
    report = analyze_layout(snapshots)
    text = format_layout(report)
    lines = text.splitlines()
    assert lines[0] == ("Layout: 5 problem(s) in 5 snapshots (5 off_frame). "
                        "t is the act clock in seconds.")
    assert lines[1].startswith('- t=1.0s act 3 off_frame: text1 "text of text1" (fixed in frame)')
    assert len(lines) == 6 and all(len(line) < 160 for line in lines)
    short = format_layout(report, limit=2).splitlines()
    assert len(short) == 4 and short[-1] == "... and 3 more"
    assert format_layout({}) == "" and format_layout({"problems": []}) == ""
