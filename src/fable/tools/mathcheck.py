"""Checks of the mathematics: the numbers file and the LaTeX of the formulas.

Every number that the film shows comes from ``film_numbers.py``. The math director
writes that file; the pipeline runs it (:func:`run_numbers`) and the film reads
the values that the run printed. So a number on screen was computed, not
remembered by a model.

``film_numbers.py`` runs in a child Python process. A static screen refuses file
access, imports outside a short list and dynamic code before the run. The
screen stops mistakes; it is not a security sandbox.
"""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fable.contracts import MathDossier
from fable.runtime import ToolDef

NUMBERS_FILE = "film_numbers.py"
ALLOWED_IMPORTS = frozenset({"math", "fractions", "decimal", "itertools", "functools",
                             "statistics", "sympy", "mpmath"})
#: A value with more digits than this is refused (store the digit count).
MAX_DIGITS = 5000
_FORBIDDEN_NAMES = frozenset({
    "open", "exec", "eval", "__import__", "input", "compile", "breakpoint", "globals",
    "locals", "vars", "getattr", "setattr", "delattr", "exit", "quit", "__builtins__",
    "__loader__", "__spec__",
})
_FORBIDDEN_MODULES = frozenset({"os", "sys", "subprocess", "builtins", "importlib", "shutil",
                                "pathlib", "socket"})
_MARK = "FABLE_NUMBERS_JSON:"
_SECRET_ENV_NAME = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL)", re.I)

# The program of the child process. argv[1] is the path of film_numbers.py.
_CHILD = r'''
import json, math, runpy, sys, traceback
from decimal import Decimal
from fractions import Fraction

MARK = "FABLE_NUMBERS_JSON:"
MAX_DIGITS = 5000
path = sys.argv[1]
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def finish(payload):
    sys.stdout.flush()
    sys.stdout.write("\n" + MARK + json.dumps(payload) + "\n")
    sys.stdout.flush()
    sys.exit(0)


def digit_count(value):
    """The exact number of decimal digits; None when the integer is too big to count."""
    value = abs(value)
    bits = value.bit_length()
    if bits <= 4 * MAX_DIGITS:
        return len(str(value))
    if bits > 4000000:
        return None
    upper = int(bits * 0.3010299956639812) + 1      # the count is upper or upper - 1
    return upper if value >= 10 ** (upper - 1) else upper - 1


def where(exc):
    line, text = None, ""
    for frame in traceback.extract_tb(exc.__traceback__):
        if frame.filename == path:
            line, text = frame.lineno, (frame.line or "").strip()
    if line is None and isinstance(exc, SyntaxError):
        line, text = exc.lineno, (exc.text or "").strip()
    return line, text


try:
    names = runpy.run_path(path, run_name="__main__")
except AssertionError as exc:
    line, text = where(exc)
    detail = f" ({exc})" if str(exc) else ""
    finish({"error": f"film_numbers.py line {line}: the assert failed: {text}{detail}. "
                     "Correct the computation (or the assert, if the assert is wrong)."})
except BaseException as exc:
    line, text = where(exc)
    spot = f" line {line}" if line else ""
    shown = f" [{text}]" if text else ""
    finish({"error": f"film_numbers.py{spot}: {type(exc).__name__}: {str(exc)[:300]}{shown}"})

if "NUMBERS" not in names:
    finish({"error": "film_numbers.py must define NUMBERS = {\"id\": value, ...} at top level."})
numbers = names["NUMBERS"]
if not isinstance(numbers, dict):
    finish({"error": f"NUMBERS must be a dict; it is a {type(numbers).__name__}."})

out, problems = {}, []
for key, value in numbers.items():
    if not isinstance(key, str) or not key:
        problems.append(f"the id {key!r} must be a string")
        continue
    if isinstance(value, bool):
        problems.append(f"{key}: a bool is not a number; store 0/1 or a word as a string")
    elif isinstance(value, int):
        digits = digit_count(value)
        if digits is None:
            problems.append(
                f"{key}: the integer has more than a million digits. Do not store it. "
                "Compute its digit COUNT in film_numbers.py (for example from logarithms) and "
                "store the count")
        elif digits > MAX_DIGITS:
            problems.append(
                f"{key}: the integer has {digits} digits. Do not store it. Store the "
                f"digit COUNT (for example NUMBERS['{key}_digits'] = {digits}) and, if the "
                "film needs them, the leading digits as a string")
        else:
            out[key] = str(value)
    elif isinstance(value, float):
        if math.isfinite(value):
            out[key] = repr(value)
        else:
            problems.append(f"{key}: {value!r} is not a finite number")
    elif isinstance(value, (Fraction, Decimal)):
        text = str(value)
        if len(text) > MAX_DIGITS + 10:
            problems.append(f"{key}: the value has {len(text)} characters; store less")
        else:
            out[key] = text
    elif isinstance(value, str):
        if len(value) > MAX_DIGITS + 10:
            problems.append(f"{key}: the string has {len(value)} characters; store less")
        else:
            out[key] = value
    else:
        problems.append(
            f"{key}: the type {type(value).__name__} is not allowed. Convert it with int(), "
            "float(), str() or Fraction()")
if problems:
    finish({"error": "NUMBERS has values the film cannot use: " + "; ".join(problems[:8])})
finish({"numbers": out})
'''


@dataclass
class NumbersResult:
    ok: bool
    numbers: dict[str, str]
    error: str | None
    output: str


def _clip(text: str, limit: int = 4000) -> str:
    text = text.strip()
    return text if len(text) <= limit else "..." + text[-limit:]


def screen_numbers_source(source: str) -> list[str]:
    """The reasons why ``source`` may not run as ``film_numbers.py`` (``[]`` when it may)."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"line {exc.lineno}: syntax error: {exc.msg}"]
    allowed = ", ".join(sorted(ALLOWED_IMPORTS))
    problems: list[str] = []

    def add(node: ast.AST, text: str) -> None:
        line = f"line {getattr(node, 'lineno', '?')}: {text}"
        if line not in problems:
            problems.append(line)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] not in ALLOWED_IMPORTS:
                    add(node, f"import {alias.name} is not allowed. Allowed modules: {allowed}")
        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if node.level or root not in ALLOWED_IMPORTS:
                add(node, f"import from {node.module or '.'} is not allowed. "
                          f"Allowed modules: {allowed}")
        elif isinstance(node, ast.Name):
            if node.id in _FORBIDDEN_NAMES:
                add(node, f"{node.id} is not allowed in film_numbers.py. Compute with plain "
                          "Python and the allowed modules only")
            elif node.id in _FORBIDDEN_MODULES and isinstance(node.ctx, ast.Load):
                add(node, f"the module {node.id} is not allowed in film_numbers.py")
        elif isinstance(node, ast.Attribute):
            if node.attr in _FORBIDDEN_MODULES or node.attr in _FORBIDDEN_NAMES:
                add(node, f".{node.attr} is not allowed in film_numbers.py")
            elif node.attr.startswith("__") and node.attr.endswith("__"):
                add(node, f".{node.attr} is not allowed in film_numbers.py")
    return problems


def _child_env() -> dict[str, str]:
    """The environment of the child: this one without variables that hold secrets."""
    return {key: value for key, value in os.environ.items()
            if not _SECRET_ENV_NAME.search(key)}


def run_numbers(path: Path, *, timeout: float = 120.0) -> NumbersResult:
    """Run ``film_numbers.py`` in a child process and read its ``NUMBERS``.

    The file must define ``NUMBERS``: a dict from an id to an ``int``, ``float``,
    ``str``, ``Fraction`` or ``Decimal``. Its asserts run. The result maps each
    id to the text of the value (``str`` of an int, ``repr`` of a float). An
    integer of more than 5000 digits is refused: store the digit count. A
    ``bool`` is refused.
    """
    path = Path(path)
    if not path.is_file():
        return NumbersResult(False, {}, f"{path.name} does not exist. Write it.", "")
    try:
        source = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        return NumbersResult(False, {}, f"{path.name} cannot be read as UTF-8: {exc}", "")
    problems = screen_numbers_source(source)
    if problems:
        text = (f"{path.name} was not run. Change these lines:\n" + "\n".join(problems[:12]))
        return NumbersResult(False, {}, text, "")
    target = path.resolve()
    command = [sys.executable or "python", "-I", "-X", "utf8", "-c", _CHILD, str(target)]
    try:
        done = subprocess.run(command, cwd=str(target.parent), capture_output=True,
                              encoding="utf-8", errors="replace", timeout=timeout,
                              stdin=subprocess.DEVNULL, env=_child_env(), check=False)
    except subprocess.TimeoutExpired as exc:
        partial = exc.stdout or ""
        if isinstance(partial, bytes):
            partial = partial.decode("utf-8", errors="replace")
        return NumbersResult(
            False, {}, f"{path.name} ran longer than {timeout:g} s and was stopped. Make the "
            "computation smaller: use a closed form, a smaller bound or a faster method.",
            _clip(partial))
    except OSError as exc:
        return NumbersResult(False, {}, f"Python could not start for {path.name}: {exc}", "")

    stdout = done.stdout or ""
    head, mark, tail = stdout.rpartition(_MARK)
    output = _clip(head if mark else stdout)
    if not mark:
        stderr_lines = (done.stderr or "").strip().splitlines()[-6:]
        reason = " | ".join(line.strip() for line in stderr_lines) or "no output"
        return NumbersResult(False, {}, f"{path.name} stopped (exit {done.returncode}) before "
                             f"it gave its numbers: {reason[:400]}", output)
    try:
        payload = json.loads(tail.strip().splitlines()[0])
    except (json.JSONDecodeError, IndexError):
        return NumbersResult(False, {}, f"{path.name}: the result could not be read", output)
    if "error" in payload:
        return NumbersResult(False, {}, str(payload["error"]), output)
    numbers = {str(key): str(value) for key, value in (payload.get("numbers") or {}).items()}
    return NumbersResult(True, numbers, None, output)


# --------------------------------------------------------------------- #
# LaTeX                                                                  #
# --------------------------------------------------------------------- #

_LATEX_CACHE: dict[str, str | None] = {}
_LATEX_LOCK = threading.Lock()
_TEMPLATE = ("\\documentclass{article}\n"
             "\\usepackage{amsmath,amssymb,amsfonts}\n"
             "\\begin{document}\n"
             "\\[\n%s\n\\]\n"
             "\\end{document}\n")


def latex_available() -> bool:
    """True when a ``latex`` program is on the PATH."""
    return shutil.which("latex") is not None


def _log_error(log: str, stdout: str) -> str:
    """The first error of a LaTeX log: the ``!`` line and the line that shows the place."""
    lines = (log or stdout or "").splitlines()
    picked: list[str] = []
    for index, line in enumerate(lines):
        if not line.startswith("!"):
            continue
        picked.append(line[1:].strip())
        for follow in lines[index + 1:index + 8]:
            if follow.startswith("l."):
                picked.append("at: " + re.sub(r"^l\.\d+\s*", "", follow).strip())
                break
        break
    if not picked:
        tail = [line.strip() for line in lines if line.strip()][-3:]
        picked = tail or ["latex failed and wrote no log"]
    return " ".join(picked)[:400]


def check_latex(latex: str, *, timeout: float = 60.0) -> str | None:
    """``None`` when ``latex`` compiles as display math, else the first error.

    The formula goes between ``\\[`` and ``\\]`` in an article with amsmath,
    amssymb and amsfonts. Also ``None`` when no ``latex`` program exists: ask
    :func:`latex_available` first. Results are cached by formula.
    """
    formula = (latex or "").strip()
    if not formula:
        return "the formula is empty"
    binary = shutil.which("latex")
    if binary is None:
        return None
    with _LATEX_LOCK:
        if formula in _LATEX_CACHE:
            return _LATEX_CACHE[formula]
    with tempfile.TemporaryDirectory(prefix="fable_tex_", ignore_cleanup_errors=True) as tmp:
        folder = Path(tmp)
        (folder / "formula.tex").write_text(_TEMPLATE % formula, encoding="utf-8")
        try:
            done = subprocess.run(
                [binary, "-interaction=nonstopmode", "-halt-on-error", "formula.tex"],
                cwd=str(folder), capture_output=True, encoding="utf-8", errors="replace",
                timeout=timeout, stdin=subprocess.DEVNULL, check=False)
        except subprocess.TimeoutExpired:
            return f"latex ran longer than {timeout:g} s on this formula"
        except OSError as exc:
            return f"latex could not start: {exc}"
        if done.returncode == 0:
            result: str | None = None
        else:
            try:
                log = (folder / "formula.log").read_text(encoding="utf-8", errors="replace")
            except OSError:
                log = ""
            result = _log_error(log, done.stdout or "")
    with _LATEX_LOCK:
        _LATEX_CACHE[formula] = result
    return result


def check_dossier(dossier: MathDossier, numbers: dict[str, str], *,
                  compile_latex: bool = True) -> list[str]:
    """The problems of a math dossier against the computed numbers.

    Each ``Number.id`` must be in ``numbers`` with the same text as its value.
    ``Number.display``, each ``Formula.latex`` and each ``FormulaPart.latex``
    must compile (only when ``compile_latex`` is true and ``latex`` exists).
    """
    problems: list[str] = []
    for number in dossier.numbers:
        if number.id not in numbers:
            problems.append(f"number {number.id!r} is not in numbers.json: add "
                            f"NUMBERS[{number.id!r}] to film_numbers.py")
        elif str(numbers[number.id]) != number.value:
            problems.append(
                f"number {number.id!r}: 02_math.json has the value {number.value[:80]!r} but "
                f"film_numbers.py computed {str(numbers[number.id])[:80]!r}. Write the computed "
                "value (or correct film_numbers.py)")
    if not (compile_latex and latex_available()):
        return problems
    checks: list[tuple[str, str]] = []
    for number in dossier.numbers:
        if number.display.strip():
            checks.append((f"number {number.id!r} display", number.display))
    for formula in dossier.formulas:
        checks.append((f"formula {formula.id!r}", formula.latex))
        for index, part in enumerate(formula.parts, start=1):
            checks.append((f"formula {formula.id!r} part {index}", part.latex))
    for label, latex in checks:
        error = check_latex(latex)
        if error is not None:
            problems.append(f"{label}: the LaTeX does not compile: {error}")
    return problems


# --------------------------------------------------------------------- #
# tools                                                                  #
# --------------------------------------------------------------------- #

def numbers_tool(workdir: Path) -> ToolDef:
    """The tool ``run_numbers``: runs ``workdir/film_numbers.py`` and returns its numbers."""
    workdir = Path(workdir)

    def handler(args: dict[str, Any]) -> str:
        result = run_numbers(workdir / NUMBERS_FILE)
        printed = (f"\n\nPrinted by {NUMBERS_FILE}:\n{result.output[-1500:]}"
                   if result.output else "")
        if not result.ok:
            return f"FAILED. {result.error}{printed}"
        if not result.numbers:
            return f"{NUMBERS_FILE} ran, but NUMBERS is empty.{printed}"
        lines = [f"{key} = {value if len(value) <= 300 else value[:300] + '...'}"
                 for key, value in result.numbers.items()]
        return (f"{NUMBERS_FILE} ran and every assert held. {len(lines)} numbers (the value "
                "text is what the film shows):\n" + "\n".join(lines) + printed)

    return ToolDef(
        name="run_numbers",
        description=(f"Run {NUMBERS_FILE} in your folder. Returns each id of NUMBERS with its "
                     "computed value, or the error to correct. Takes no arguments."),
        schema={"type": "object", "properties": {}},
        handler=handler)


def latex_tool() -> ToolDef:
    """The tool ``check_latex``: compiles one formula and returns the first error."""

    def handler(args: dict[str, Any]) -> str:
        latex = args.get("latex")
        if not isinstance(latex, str) or not latex.strip():
            return "Give the formula as the string argument 'latex'."
        if not latex_available():
            return "latex is not installed on this machine: the formula was NOT checked."
        error = check_latex(latex)
        return "OK: the formula compiles." if error is None else f"DOES NOT COMPILE: {error}"

    return ToolDef(
        name="check_latex",
        description=("Compile one formula as display math (amsmath, amssymb, amsfonts). Give "
                     "the LaTeX without $ or \\[ \\]. Returns OK or the first LaTeX error."),
        schema={"type": "object",
                "properties": {"latex": {"type": "string",
                                         "description": "the formula, without math delimiters"}},
                "required": ["latex"]},
        handler=handler)
