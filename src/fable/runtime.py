"""How a Fable agent is described and run.

An agent is a session with a charter (its system text), a work folder, a few
built-in file tools and the pipeline's own tools. It does its work with tools
and leaves files in its folder. The pipeline never parses an agent's chat
text for results: it checks the files (the *gate*) and sends a refusal back
into the same session, so the agent keeps its context while it repairs.

Runtimes:

- :class:`fable.sdk_runtime.SdkRuntime`: the Claude Agent SDK on this machine
  (the ``claude`` CLI login);
- :class:`ScriptedRuntime`: plain functions in place of a model, for tests and
  for ``--offline``.
"""

from __future__ import annotations

import contextlib
import fnmatch
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterator, Protocol

#: ``handler(args) -> text``. It runs in a worker thread and may block.
ToolHandler = Callable[[dict[str, Any]], str]
#: ``gate() -> problem``: ``None`` when the agent's files are accepted.
Gate = Callable[[], "str | None"]
Logger = Callable[[str], None]


@dataclass(frozen=True)
class ToolDef:
    """One pipeline tool that an agent may call."""

    name: str
    description: str
    schema: dict[str, Any]
    handler: ToolHandler


@dataclass(frozen=True)
class AgentSpec:
    """One agent session.

    ``writable`` holds file-name patterns (``fnmatch``, relative to
    ``workdir``) that the agent may create or change. Reads are limited to
    ``workdir`` and ``read_roots``. ``builtin`` are Claude Code tool names.
    """

    name: str
    charter: str
    workdir: Path
    tools: tuple[ToolDef, ...] = ()
    builtin: tuple[str, ...] = ("Read", "Write", "Edit")
    writable: tuple[str, ...] = ()
    read_roots: tuple[Path, ...] = ()
    max_turns: int = 60
    timeout: float = 1800.0
    effort: str | None = None

    def may_write(self, target: Path | str) -> bool:
        path = Path(target)
        path = path if path.is_absolute() else Path(self.workdir) / path
        try:
            relative = path.resolve().relative_to(Path(self.workdir).resolve())
        except ValueError:
            return False
        name = relative.as_posix()
        return any(fnmatch.fnmatch(name, pattern) for pattern in self.writable)

    def may_read(self, target: Path | str) -> bool:
        path = Path(target)
        path = (path if path.is_absolute() else Path(self.workdir) / path).resolve()
        for root in (Path(self.workdir), *self.read_roots):
            try:
                path.relative_to(Path(root).resolve())
                return True
            except ValueError:
                continue
        return False


@dataclass
class TurnResult:
    text: str = ""
    turns: int = 0
    cost_usd: float = 0.0
    usage: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


class Session(Protocol):
    def send(self, message: str) -> TurnResult:
        """Give the agent one message and let it work until it stops."""


class Runtime(Protocol):
    name: str

    def session(self, spec: AgentSpec) -> "contextlib.AbstractContextManager[Session]": ...


class RuntimeUnavailable(RuntimeError):
    """The runtime cannot run agents here (no SDK, no login)."""


class UsageLimit(RuntimeUnavailable):
    """The account's usage limit is reached. The run stops and can be resumed."""


_LIMIT = re.compile(r"hit your .{0,40}limit|usage limit|rate limit|limit reached|"
                    r"limit .{0,20}resets|credit balance is too low", re.IGNORECASE)


def limit_message(result: "TurnResult") -> str | None:
    """The limit text of a turn that the service refused, else ``None``."""
    for text in (result.error or "", result.text or ""):
        if text and len(text) < 400 and _LIMIT.search(text):
            return text.strip()
    return None


@dataclass
class AgentRecord:
    """What the manifest keeps about one agent's work."""

    agent: str
    ok: bool = False
    attempts: int = 0
    problem: str | None = None
    seconds: float = 0.0
    turns: int = 0
    cost_usd: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {"agent": self.agent, "ok": self.ok, "attempts": self.attempts,
                "problem": self.problem, "seconds": round(self.seconds, 1),
                "turns": self.turns, "cost_usd": round(self.cost_usd, 4)}


def refusal(problem: str) -> str:
    """The message that sends a refused artifact back to its agent."""
    return ("The pipeline checked your files and REFUSED them. This is the reason:\n\n"
            f"{problem}\n\n"
            "Correct the files with your tools, check them again, then stop. "
            "Do not explain in chat; the files are the result.")


def run_gated(runtime: Runtime, spec: AgentSpec, prompt: str, gate: Gate, *,
              max_repairs: int = 2, log: Logger = lambda _m: None,
              session: Session | None = None) -> AgentRecord:
    """Run one agent until its files pass ``gate`` or the repairs are used up.

    The gate runs after every turn. A problem goes back into the same session.
    Pass ``session`` to continue a session that is already open (reviews send
    their notes to the act writer this way).
    """
    record = AgentRecord(spec.name)
    started = time.perf_counter()

    def work(live: Session) -> None:
        message = prompt
        for _ in range(max_repairs + 1):
            record.attempts += 1
            result = live.send(message)
            limit = limit_message(result)
            if limit is not None:
                raise UsageLimit(limit)
            record.turns += result.turns
            record.cost_usd += result.cost_usd or 0.0
            problem = gate()
            if problem is None:
                record.ok, record.problem = True, None
                return
            record.problem = problem if result.error is None else (
                f"{problem}\n(session error: {result.error})")
            log(f"{spec.name}: refused ({problem.splitlines()[0][:140]})")
            message = refusal(problem)

    try:
        if session is not None:
            work(session)
        else:
            with runtime.session(spec) as live:
                work(live)
    except RuntimeUnavailable:
        raise
    except Exception as exc:  # noqa: BLE001 - one agent must not stop the film
        problem = gate()
        record.ok = problem is None
        record.problem = None if record.ok else f"{type(exc).__name__}: {exc}"
        log(f"{spec.name}: session failed ({type(exc).__name__}: {exc})")
    record.seconds = time.perf_counter() - started
    return record


# --------------------------------------------------------------------- #
# Scripted runtime (tests, --offline)                                    #
# --------------------------------------------------------------------- #

#: ``script(spec, message, turn) -> reply text``. It writes the agent's files.
Script = Callable[[AgentSpec, str, int], "str | None"]


class _ScriptedSession:
    def __init__(self, spec: AgentSpec, script: Script, calls: list[tuple[str, str]]):
        self._spec, self._script, self._calls, self._turn = spec, script, calls, 0

    def send(self, message: str) -> TurnResult:
        self._turn += 1
        self._calls.append((self._spec.name, message))
        reply = self._script(self._spec, message, self._turn)
        return TurnResult(text=reply or "", turns=1)


class ScriptedRuntime:
    """Functions in place of a model.

    ``scripts`` maps an agent name, or a name prefix that ends with ``*``
    (``"act-writer-*"``), to its script. ``calls`` records every message.
    """

    name = "scripted"

    def __init__(self, scripts: dict[str, Script]):
        self.scripts = dict(scripts)
        self.calls: list[tuple[str, str]] = []

    def _script_for(self, name: str) -> Script:
        if name in self.scripts:
            return self.scripts[name]
        for pattern, script in self.scripts.items():
            if pattern.endswith("*") and name.startswith(pattern[:-1]):
                return script
        raise RuntimeUnavailable(f"no script for agent {name!r}")

    @contextlib.contextmanager
    def session(self, spec: AgentSpec) -> Iterator[Session]:
        Path(spec.workdir).mkdir(parents=True, exist_ok=True)
        yield _ScriptedSession(spec, self._script_for(spec.name), self.calls)
