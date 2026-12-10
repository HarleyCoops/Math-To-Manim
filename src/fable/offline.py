"""The offline runtime: fixed scripts in place of the model.

``math-to-manim-fable run "..." --offline`` makes a small two-act film with no
model call. It checks the machinery: the gates, the kit, the draft and final
renders, the join and the publisher. The film it makes says so on screen.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from fable.runtime import AgentSpec, Runtime, ScriptedRuntime

_ACT_SECONDS = 12.0


def _write(spec: AgentSpec, name: str, data: object) -> None:
    text = data if isinstance(data, str) else json.dumps(data, indent=2, ensure_ascii=False)
    (Path(spec.workdir) / name).write_text(text, encoding="utf-8")


def _source_reader(spec: AgentSpec, _message: str, _turn: int) -> str:
    _write(spec, "01_claims.json", {
        "subject": "Offline check of the Fable pipeline",
        "one_line": "A sum of two powers of two, shown as stacked cubes.",
        "status_line": "Offline run. No model wrote this film. It checks the machinery.",
        "attribution": {"authors": [], "title": "", "date": "", "url": "", "license": ""},
        "names": [],
        "claims": [
            {"id": "power_def", "text": "Two to the power n is n factors of two.",
             "status": "verified", "source": "definition", "evidence": "definition"},
            {"id": "sum_fact", "text": "Two to the tenth is 1024.", "status": "verified",
             "source": "arithmetic", "evidence": "computed in film_numbers.py"},
            {"id": "stack_picture", "text": "A stack of cubes shows the exponent as height.",
             "status": "ours", "source": "this film", "evidence": ""},
            {"id": "offline_note", "text": "This film was made without a model.",
             "status": "ours", "source": "this film", "evidence": ""},
        ],
    })
    return "written"


def _math_director(spec: AgentSpec, _message: str, _turn: int) -> str:
    _write(spec, "film_numbers.py",
           "NUMBERS = {}\n"
           "NUMBERS[\"two_to_ten\"] = 2 ** 10\n"
           "assert NUMBERS[\"two_to_ten\"] == 1024\n"
           "NUMBERS[\"exponent\"] = 10\n")
    _write(spec, "02_math.json", {
        "formulas": [
            {"id": "power", "latex": "2^{n} = 2 \\cdot 2 \\cdots 2",
             "plain": "Two to the n is n twos multiplied.",
             "parts": [{"latex": "2^{n}", "meaning": "n factors of two"}],
             "common_misreading": "It is not two times n.", "claim_ids": ["power_def"]},
            {"id": "ten", "latex": "2^{10} = 1024", "plain": "Two to the tenth is 1024.",
             "parts": [], "common_misreading": "", "claim_ids": ["sum_fact"]},
        ],
        "numbers": [
            {"id": "two_to_ten", "value": "1024", "meaning": "two to the tenth", "display": ""},
            {"id": "exponent", "value": "10", "meaning": "the exponent", "display": ""},
        ],
        "notes": "offline",
    })
    return "written"


def _story_editor(spec: AgentSpec, _message: str, _turn: int) -> str:
    free = _ACT_SECONDS - 3.2
    _write(spec, "03_story.json", {
        "title": "Offline check", "scene_name": "FableOfflineCheck",
        "logline": "Two short acts that prove the pipeline runs.",
        "acts": [
            {"n": 1, "title": "A stack of twos", "seconds": _ACT_SECONDS,
             "purpose": "The viewer sees an exponent as a height.",
             "set_piece": "a column of ten cubes",
             "beats": [
                 {"seconds": free / 2, "show": "ten cubes rise in a column",
                  "caption": "Each cube is one factor of two.",
                  "formula_ids": ["power"], "number_ids": ["exponent"],
                  "claim_ids": ["power_def", "stack_picture"]},
                 {"seconds": free / 2, "show": "the camera tilts; the formula card appears",
                  "caption": "Ten factors give 1024.", "formula_ids": ["ten"],
                  "number_ids": ["two_to_ten"], "claim_ids": ["sum_fact"]},
             ]},
            {"n": 2, "title": "What this run is", "seconds": _ACT_SECONDS,
             "purpose": "The viewer learns that no model wrote this film.",
             "set_piece": "one large cube",
             "beats": [
                 {"seconds": free / 2, "show": "a cube turns slowly",
                  "caption": "This is an offline run of the pipeline.",
                  "formula_ids": [], "number_ids": [], "claim_ids": ["offline_note"]},
                 {"seconds": free / 2, "show": "the status line",
                  "caption": "No model wrote this film.", "formula_ids": [],
                  "number_ids": [], "claim_ids": ["offline_note"]},
             ]},
        ],
    })
    return "written"


def _art_director(spec: AgentSpec, _message: str, _turn: int) -> str:
    _write(spec, "04_look.json", {
        "name": "House", "mood": "quiet, dark stage, warm accent",
        "symbols": [{"symbol": "2^{n}", "role": "accent", "meaning": "the power"}],
        "set_pieces": {"1": "Ten matte cubes in a column, accent colour, camera tilt 60.",
                       "2": "One cube in the second accent, slow orbit."},
        "rules": ["One formula card at a time."],
    })
    return "written"


_ACT_ONE = '''from fable_kit import *


def act_01(self):
    self.headline("A stack of twos", hold=1.0)
    cubes = VGroup()
    for k in range(int(N("exponent"))):
        cube = Cube(side_length=0.3, fill_color=ACCENT, fill_opacity=0.9,
                    stroke_color=INK, stroke_width=1)
        cube.move_to(self.at(0.0, 0.0, 0.15 + 0.3 * k))
        cubes.add(cube)
    self.caption("Each cube is one factor of two.")
    self.cam(phi=62, theta=-55, run_time=2.0, added=[FadeIn(cubes, lag_ratio=0.1)])
    self.until(2.0 + {half:.2f})
    self.card(r"2^{{10}}", r"=", N("two_to_ten"))
    self.caption("Ten factors give 1024.")
    self.until(2.0 + {full:.2f})
'''

_ACT_TWO = '''from fable_kit import *


def act_02(self):
    self.headline("What this run is", hold=1.0)
    cube = Cube(side_length=1.8, fill_color=ACCENT2, fill_opacity=0.9,
                stroke_color=INK, stroke_width=1)
    cube.move_to(self.at(0.0, 0.0, 0.9))
    self.caption("This is an offline run of the pipeline.")
    self.cam(phi=60, theta=-60, run_time=2.0, added=[FadeIn(cube)])
    self.orbit(0.08)
    self.until(2.0 + {half:.2f})
    self.caption("No model wrote this film.")
    self.until(2.0 + {full:.2f})
'''


def _act_writer(spec: AgentSpec, _message: str, _turn: int) -> str:
    number = int(re.search(r"(\d+)$", spec.name).group(1))
    free = _ACT_SECONDS - 3.2
    template = _ACT_ONE if number == 1 else _ACT_TWO
    _write(spec, f"act_{number:02d}.py", template.format(half=free / 2, full=free))
    return "written"


def _reviewer(role: str):
    def script(spec: AgentSpec, _message: str, _turn: int) -> str:
        scope = "film"
        match = re.search(r"art-review-(\d+)$", spec.name)
        if match:
            scope = f"act_{int(match.group(1)):02d}"
        _write(spec, "review.json", {"role": role, "scope": scope, "verdict": "pass",
                                     "notes": []})
        return "written"

    return script


def offline_runtime() -> Runtime:
    runtime = ScriptedRuntime({
        "source-reader": _source_reader,
        "math-director": _math_director,
        "story-editor": _story_editor,
        "art-director": _art_director,
        "act-writer-*": _act_writer,
        "art-review-*": _reviewer("art"),
        "math-referee": _reviewer("math"),
        "honesty-referee": _reviewer("honesty"),
    })
    runtime.name = "offline"
    return runtime
