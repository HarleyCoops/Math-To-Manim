"""The math checks of the Fable pipeline: film_numbers.py in a child process, and LaTeX."""

from __future__ import annotations

import subprocess
import textwrap
import time
from pathlib import Path

import pytest

from fable.contracts import Formula, FormulaPart, MathDossier, Number
from fable.tools import mathcheck
from fable.tools.mathcheck import (
    check_dossier,
    check_latex,
    latex_available,
    latex_tool,
    numbers_tool,
    run_numbers,
    screen_numbers_source,
)

needs_latex = pytest.mark.skipif(not latex_available(),
                                 reason="no latex program on this machine")


def write_numbers(tmp_path: Path, source: str) -> Path:
    path = tmp_path / "film_numbers.py"
    path.write_text(textwrap.dedent(source), encoding="utf-8")
    return path


# --------------------------------------------------------------------- #
# run_numbers (real child processes)                                     #
# --------------------------------------------------------------------- #

def test_a_good_file_gives_its_numbers_as_text(tmp_path):
    path = write_numbers(tmp_path, """
        import math
        from decimal import Decimal
        from fractions import Fraction
        from itertools import accumulate

        triangle = list(accumulate(range(1, 8)))[-1]
        assert triangle == 28, "the 7th triangular number"
        print("checked", triangle)
        NUMBERS = {
            "triangle": triangle,
            "two_to_64": 2 ** 64,
            "negative": -15042,
            "half": Fraction(3, 6),
            "tenth": Decimal("0.10"),
            "pi": math.pi,
            "ratio": 0.1 + 0.2,
            "author": "Alpöge",
        }
    """)
    result = run_numbers(path)
    assert result.ok and result.error is None
    assert result.numbers == {
        "triangle": "28", "two_to_64": "18446744073709551616", "negative": "-15042",
        "half": "1/2", "tenth": "0.10", "pi": repr(3.141592653589793),
        "ratio": "0.30000000000000004", "author": "Alpöge",
    }
    assert result.output == "checked 28"


def test_the_file_runs_in_its_own_folder_and_isolated(tmp_path, monkeypatch):
    # A module next to film_numbers.py must not be importable (python -I), and the
    # screen refuses the import before the run anyway.
    (tmp_path / "helper.py").write_text("VALUE = 1\n", encoding="utf-8")
    path = write_numbers(tmp_path, "import helper\nNUMBERS = {'a': helper.VALUE}\n")
    result = run_numbers(path)
    assert not result.ok and "import helper is not allowed" in result.error


def test_a_failing_assert_is_reported_with_its_line(tmp_path):
    path = write_numbers(tmp_path, """
        total = sum(range(10))
        assert total == 46, "the sum of 0..9"
        NUMBERS = {"total": total}
    """)
    result = run_numbers(path)
    assert not result.ok and result.numbers == {}
    assert "line 3" in result.error and "assert failed" in result.error
    assert "total == 46" in result.error and "the sum of 0..9" in result.error


def test_an_exception_is_reported_with_its_line(tmp_path):
    path = write_numbers(tmp_path, "x = 1\ny = x / 0\nNUMBERS = {'y': y}\n")
    result = run_numbers(path)
    assert not result.ok
    assert "line 2" in result.error and "ZeroDivisionError" in result.error


@pytest.mark.parametrize("source, expected", [
    ("import os\nNUMBERS = {'a': 1}\n", "import os is not allowed"),
    ("import subprocess as sp\nNUMBERS = {}\n", "import subprocess is not allowed"),
    ("from pathlib import Path\nNUMBERS = {}\n", "import from pathlib is not allowed"),
    ("from . import x\nNUMBERS = {}\n", "is not allowed"),
    ("import numpy\nNUMBERS = {}\n", "import numpy is not allowed"),
    ("NUMBERS = {'a': len(open('x').read())}\n", "open is not allowed"),
    ("NUMBERS = {'a': eval('1+1')}\n", "eval is not allowed"),
    ("exec('NUMBERS = {}')\n", "exec is not allowed"),
    ("m = __import__('os')\nNUMBERS = {}\n", "__import__ is not allowed"),
    ("NUMBERS = {'a': input()}\n", "input is not allowed"),
    ("import math\nNUMBERS = {'a': math.sys.maxsize}\n", ".sys is not allowed"),
    ("NUMBERS = {'a': os.getpid()}\n", "module os is not allowed"),
    ("NUMBERS = {'a': ().__class__.__name__}\n", ".__class__ is not allowed"),
])
def test_the_screen_refuses_a_forbidden_line(tmp_path, source, expected):
    path = write_numbers(tmp_path, source)
    result = run_numbers(path)
    assert not result.ok and result.numbers == {}
    assert "was not run" in result.error and "line " in result.error
    assert expected in result.error


def test_the_screen_passes_the_allowed_modules():
    source = ("import math, fractions, decimal, itertools, functools, statistics\n"
              "import sympy, mpmath\nfrom sympy.ntheory import isprime\n"
              "NUMBERS = {'a': math.comb(5, 2)}\n"
              "if __name__ == '__main__':\n    print(NUMBERS)\n")
    assert screen_numbers_source(source) == []


def test_a_syntax_error_is_reported_before_the_run(tmp_path):
    result = run_numbers(write_numbers(tmp_path, "NUMBERS = {'a': (1 + }\n"))
    assert not result.ok and "line 1: syntax error" in result.error


def test_a_file_without_numbers_is_refused(tmp_path):
    result = run_numbers(write_numbers(tmp_path, "answer = 42\nprint('no dict')\n"))
    assert not result.ok and "must define NUMBERS" in result.error
    assert result.output == "no dict"
    result = run_numbers(write_numbers(tmp_path, "NUMBERS = [1, 2, 3]\n"))
    assert not result.ok and "must be a dict" in result.error


def test_a_missing_file_is_refused(tmp_path):
    result = run_numbers(tmp_path / "film_numbers.py")
    assert not result.ok and "does not exist" in result.error


def test_a_bool_value_is_refused(tmp_path):
    result = run_numbers(write_numbers(tmp_path, "NUMBERS = {'is_prime': 7 > 1, 'n': 7}\n"))
    assert not result.ok and result.numbers == {}
    assert "is_prime" in result.error and "bool" in result.error


def test_other_value_types_are_refused(tmp_path):
    result = run_numbers(write_numbers(
        tmp_path, "NUMBERS = {'pair': (1, 2), 'z': 1 + 2j, 'inf': float('inf'), 7: 1}\n"))
    assert not result.ok
    for part in ("pair: the type tuple", "z: the type complex", "inf", "the id 7"):
        assert part in result.error


def test_a_huge_integer_is_refused_with_advice(tmp_path):
    result = run_numbers(write_numbers(tmp_path, "NUMBERS = {'huge': 7 ** 20000}\n"))
    assert not result.ok
    assert "huge" in result.error and "digit COUNT" in result.error
    assert "has 16902 digits" in result.error       # the exact count, to copy
    giant = run_numbers(write_numbers(tmp_path, "NUMBERS = {'giant': 1 << 5000000}\n"))
    assert not giant.ok and "more than a million digits" in giant.error
    # 5000 digits pass, 5001 do not.
    edge = run_numbers(write_numbers(
        tmp_path, "NUMBERS = {'ok': 10 ** 4999, 'count': len(str(3 ** 50000))}\n"))
    assert edge.ok and len(edge.numbers["ok"]) == 5000 and edge.numbers["count"] == "23857"
    over = run_numbers(write_numbers(tmp_path, "NUMBERS = {'over': -(10 ** 5000)}\n"))
    assert not over.ok and "5001 digits" in over.error


def test_a_file_that_runs_too_long_is_stopped(tmp_path):
    path = write_numbers(tmp_path, "n = 0\nwhile True:\n    n += 1\nNUMBERS = {'n': n}\n")
    started = time.perf_counter()
    result = run_numbers(path, timeout=1.0)
    assert time.perf_counter() - started < 15.0
    assert not result.ok and "longer than 1 s" in result.error
    assert "smaller" in result.error


def test_a_file_that_exits_is_an_error(tmp_path):
    result = run_numbers(write_numbers(tmp_path, "NUMBERS = {'a': 1}\nraise SystemExit(3)\n"))
    assert not result.ok and "SystemExit" in result.error


def test_secrets_of_the_environment_do_not_reach_the_child(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-not-real")
    monkeypatch.setenv("HF_TOKEN", "hf_not_real")
    monkeypatch.setenv("FABLE_MODEL", "claude-fable-5-2")
    env = mathcheck._child_env()
    assert "ANTHROPIC_API_KEY" not in env and "HF_TOKEN" not in env
    assert env["FABLE_MODEL"] == "claude-fable-5-2"


# --------------------------------------------------------------------- #
# LaTeX                                                                  #
# --------------------------------------------------------------------- #

@needs_latex
def test_a_good_formula_compiles():
    assert check_latex(r"\zeta(s) = \sum_{n \in \mathbb{N}} \frac{1}{n^{s}}") is None
    assert check_latex(r"\operatorname{rad}(abc) \geqslant \mathrm{C}_\varepsilon") is None


@needs_latex
def test_a_broken_formula_gives_the_first_error():
    error = check_latex(r"\frac{a}{b} + \notamacro{x}")
    assert error is not None and "Undefined control sequence" in error
    assert "notamacro" in error and len(error) <= 400
    unbalanced = check_latex(r"\frac{a}{b")
    assert unbalanced is not None and len(unbalanced) <= 400


def test_an_empty_formula_is_an_error():
    assert check_latex("   ") == "the formula is empty"


@needs_latex
def test_results_are_cached_by_formula(monkeypatch):
    formula = r"e^{i\pi} + 1 = 0 \quad \text{cache test}"
    assert check_latex(formula) is None

    def no_run(*args, **kwargs):
        raise AssertionError("latex ran again for a cached formula")

    monkeypatch.setattr(mathcheck.subprocess, "run", no_run)
    assert check_latex(formula) is None
    assert check_latex(f"  {formula}\n") is None


def test_without_latex_nothing_is_checked(monkeypatch):
    monkeypatch.setattr(mathcheck.shutil, "which", lambda name: None)
    assert latex_available() is False
    assert check_latex(r"\frac{broken") is None
    assert "NOT checked" in latex_tool().handler({"latex": r"\frac{a}{b}"})


def test_a_latex_that_hangs_is_reported(monkeypatch, tmp_path):
    monkeypatch.setattr(mathcheck.shutil, "which", lambda name: "/fake/latex")

    def hang(command, **kwargs):
        assert command[1:3] == ["-interaction=nonstopmode", "-halt-on-error"]
        assert kwargs["encoding"] == "utf-8" and "shell" not in kwargs
        raise subprocess.TimeoutExpired(command, kwargs["timeout"])

    monkeypatch.setattr(mathcheck.subprocess, "run", hang)
    assert "longer than 2 s" in check_latex(r"x^{2} \text{ hang test}", timeout=2.0)


# --------------------------------------------------------------------- #
# check_dossier                                                          #
# --------------------------------------------------------------------- #

def dossier(**changes) -> MathDossier:
    values = dict(
        formulas=[Formula(id="abc", latex=r"c < \mathrm{rad}(abc)^{1+\varepsilon}",
                          plain="c is below a power of the radical",
                          parts=[FormulaPart(latex=r"\mathrm{rad}(abc)", meaning="the radical")])],
        numbers=[Number(id="triples", value="15042", meaning="triples found",
                        display=r"15\,042"),
                 Number(id="ratio", value="1.6299", meaning="the best quality")])
    values.update(changes)
    return MathDossier(**values)


def test_a_dossier_that_matches_its_numbers_is_clean():
    numbers = {"triples": "15042", "ratio": "1.6299", "extra": "7"}
    assert check_dossier(dossier(), numbers, compile_latex=False) == []


def test_numbers_must_exist_and_be_equal_as_text():
    problems = check_dossier(dossier(), {"triples": "15043"}, compile_latex=False)
    assert len(problems) == 2
    assert "'triples'" in problems[0] and "'15042'" in problems[0] and "'15043'" in problems[0]
    assert "'ratio'" in problems[1] and "not in numbers.json" in problems[1]
    # Text equality: 1.6299 and 1.62990 are different on screen.
    problems = check_dossier(dossier(), {"triples": "15042", "ratio": "1.62990"},
                             compile_latex=False)
    assert len(problems) == 1 and "'ratio'" in problems[0]


@needs_latex
def test_every_latex_of_a_dossier_must_compile():
    numbers = {"triples": "15042", "ratio": "1.6299"}
    assert check_dossier(dossier(), numbers) == []
    broken = dossier(
        formulas=[Formula(id="abc", latex=r"c < \rad(abc)", plain="p",
                          parts=[FormulaPart(latex=r"\frac{1}{", meaning="m")])],
        numbers=[Number(id="triples", value="15042", meaning="m", display=r"15\,042}")])
    problems = check_dossier(broken, numbers)
    assert len(problems) == 3
    assert problems[0].startswith("number 'triples' display")
    assert problems[1].startswith("formula 'abc':") and "Undefined control sequence" in problems[1]
    assert problems[2].startswith("formula 'abc' part 1")
    assert check_dossier(broken, numbers, compile_latex=False) == []


@needs_latex
def test_github_unsafe_macros_are_not_an_error_here():
    safe = dossier(formulas=[Formula(id="abc", latex=r"\operatorname{rad}(n)", plain="p")],
                   numbers=[])
    assert check_dossier(safe, {}) == []


# --------------------------------------------------------------------- #
# tools                                                                  #
# --------------------------------------------------------------------- #

def test_the_numbers_tool_runs_the_file_of_its_folder(tmp_path):
    tool = numbers_tool(tmp_path)
    assert tool.name == "run_numbers"
    assert tool.schema == {"type": "object", "properties": {}}
    assert "does not exist" in tool.handler({})
    write_numbers(tmp_path, "print('note')\nNUMBERS = {'a': 6 * 7, 'b': 2 ** 0.5}\n")
    text = tool.handler({})
    assert "a = 42" in text and f"b = {2 ** 0.5!r}" in text and "note" in text
    write_numbers(tmp_path, "NUMBERS = {'a': 6 * 7}\nassert NUMBERS['a'] == 41\n")
    text = tool.handler({})
    assert text.startswith("FAILED") and "assert failed" in text


def test_the_latex_tool(monkeypatch):
    tool = latex_tool()
    assert tool.name == "check_latex"
    assert tool.schema["properties"]["latex"]["type"] == "string"
    assert tool.schema["required"] == ["latex"]
    assert "'latex'" in tool.handler({})
    monkeypatch.setattr(mathcheck, "latex_available", lambda: True)
    monkeypatch.setattr(mathcheck, "check_latex", lambda latex: None)
    assert tool.handler({"latex": "x^2"}).startswith("OK")
    monkeypatch.setattr(mathcheck, "check_latex", lambda latex: "Undefined control sequence.")
    assert tool.handler({"latex": r"\nope"}) == "DOES NOT COMPILE: Undefined control sequence."
