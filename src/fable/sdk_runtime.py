"""Fable agents on the Claude Agent SDK (the ``claude`` CLI login of this machine).

:class:`SdkRuntime` fits :class:`fable.runtime.Runtime`. A session is one
``ClaudeSDKClient`` that stays open across ``send`` calls, so an agent keeps
its context while it repairs a refused file.

The facade is synchronous. Each session owns a private event loop. One task
on that loop (the driver) opens the client, runs every turn and closes the
client, so the SDK sees one async context from start to end. The loop runs
only inside ``send`` and at open and close. Sessions in different threads do
not share anything, so many of them can run at the same time.

What an agent may touch:

- the built-in tools of its spec (``Read``, ``Write``, ``Edit``, ...);
- the pipeline tools of its spec, served in process as ``mcp__fable__<name>``;
- files: a ``PreToolUse`` hook refuses a path outside the work folder and the
  read roots, and a write to a file that the spec does not list.

User and project settings, skills and other MCP servers are not loaded.
"""

from __future__ import annotations

import asyncio
import collections
import contextlib
import dataclasses
import os
import re
import tempfile
import threading
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, Iterator

from fable.runtime import AgentSpec, RuntimeUnavailable, Session, ToolDef, TurnResult

if TYPE_CHECKING:
    from fable.trace import TraceWriter

TOOL_SERVER = "fable"
INSTALL_HINT = ('the Claude Agent SDK is not installed. Install it with: '
                'pip install -e ".[fable]"')
PATH_TOOLS = frozenset({"Read", "Write", "Edit", "MultiEdit", "NotebookEdit", "Glob", "Grep"})
EDIT_TOOLS = frozenset({"Write", "Edit", "MultiEdit", "NotebookEdit"})
WEB_TOOLS = frozenset({"WebSearch", "WebFetch"})
#: Seconds to wait for the CLI to start and answer the SDK's first request.
CONNECT_TIMEOUT = 180.0
#: Seconds to wait for the client to close before its task is cancelled.
CLOSE_TIMEOUT = 20.0
#: Seconds added to ``spec.timeout`` before the facade gives up on a turn by itself.
_GRACE = 30.0
_CLIP = 4000
_GLOB_CHARS = re.compile(r"[*?\[{]")


def sdk_available() -> bool:
    """True when ``claude_agent_sdk`` can be imported."""
    try:
        import claude_agent_sdk  # noqa: F401
    except Exception:  # noqa: BLE001 - a broken install is the same as none
        return False
    return True


def tool_name(name: str) -> str:
    """The name under which an agent sees the pipeline tool ``name``."""
    return f"mcp__{TOOL_SERVER}__{name}"


def _clip(text: Any, limit: int = _CLIP) -> str:
    text = text if isinstance(text, str) else str(text)
    return text if len(text) <= limit else text[:limit] + f"... <{len(text)} chars>"


def _scrub(text: str) -> str:
    """``text`` without secrets and personal paths (it goes into results and logs)."""
    try:
        from fable.trace import scrub_text
    except Exception:  # noqa: BLE001 - never show unscrubbed process output
        return "<details withheld>"
    return scrub_text(text)


def _brief(value: Any, depth: int = 0) -> Any:
    """A small copy of a tool response for the trace (no images, short strings)."""
    if isinstance(value, str):
        return _clip(value, 1500)
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    if depth >= 4:
        return "<...>"
    if isinstance(value, dict):
        if value.get("type") == "image":
            return {"type": "image", "data": "<omitted>"}
        return {str(key): _brief(item, depth + 1) for key, item in list(value.items())[:20]}
    if isinstance(value, (list, tuple)):
        return [_brief(item, depth + 1) for item in list(value)[:10]]
    return _clip(repr(value), 300)


def _deny(reason: str) -> dict[str, Any]:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def _glob_root(pattern: str) -> str | None:
    """The fixed folder at the start of a glob pattern that can leave the work folder.

    ``None`` for a plain relative pattern (``**/*.py``): it stays below the
    folder that is searched.
    """
    text = pattern.replace("\\", "/")
    parts = text.split("/")
    absolute = text.startswith("/") or bool(re.match(r"^[A-Za-z]:", text)) or text.startswith("~")
    if not absolute and ".." not in parts:
        return None
    match = _GLOB_CHARS.search(text)
    fixed = text if match is None else text[:match.start()]
    if match is not None:
        fixed = fixed.rsplit("/", 1)[0] + "/" if "/" in fixed else ""
    return fixed or ("/" if text.startswith("/") else ".")


def tool_denial(spec: AgentSpec, name: str, args: dict[str, Any]) -> str | None:
    """Why the agent of ``spec`` may not make this tool call (``None``: it may)."""
    if name in WEB_TOOLS:
        return None if name in spec.builtin else f"{name} is not available to this agent."
    if name not in PATH_TOOLS:
        return None
    targets: list[str] = []
    for key in ("file_path", "notebook_path", "path"):
        value = args.get(key)
        if isinstance(value, str) and value.strip():
            targets.append(value.strip())
    if name == "Glob" and isinstance(args.get("pattern"), str):
        root = _glob_root(args["pattern"])
        if root is not None:
            base = targets[0] if targets else str(spec.workdir)
            targets.append(root if Path(root).is_absolute() or root.startswith(("/", "~"))
                           else str(Path(base) / root))
    for target in targets:
        if target.startswith("~") or not spec.may_read(target):
            return (f"{name} is limited to your work folder and the folders you were given. "
                    f"This path is outside: {target}")
    if name in EDIT_TOOLS:
        for target in targets:
            if not spec.may_write(target):
                allowed = ", ".join(spec.writable) or "no file"
                return (f"You may not write {Path(target).name}. "
                        f"You may write only: {allowed} (in your work folder).")
    return None


def build_hooks(spec: AgentSpec, emit: Any) -> dict[str, list[Any]]:
    """The SDK hooks of one session: the path guard and the tool trace.

    ``emit(event, **fields)`` records one trace event.
    """
    from claude_agent_sdk import HookMatcher

    starts: dict[str, float] = {}

    def seconds(data: dict[str, Any], tool_use_id: str | None) -> float | None:
        started = starts.pop(tool_use_id or str(data.get("tool_use_id") or ""), None)
        if started is not None:
            return round(time.perf_counter() - started, 2)
        if isinstance(data.get("duration_ms"), (int, float)):
            return round(data["duration_ms"] / 1000.0, 2)
        return None

    async def pre(data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
        name = str(data.get("tool_name") or "")
        args = data.get("tool_input") or {}
        try:
            reason = tool_denial(spec, name, args if isinstance(args, dict) else {})
        except Exception as exc:  # noqa: BLE001 - a guard that fails must refuse
            guarded = name in PATH_TOOLS or name in WEB_TOOLS
            reason = f"the path check failed ({type(exc).__name__})" if guarded else None
        if reason is not None:
            emit("tool_denied", tool=name, args=args, reason=reason)
            return _deny(reason)
        starts[tool_use_id or str(data.get("tool_use_id") or "")] = time.perf_counter()
        return {}

    async def post(data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
        emit("tool", tool=data.get("tool_name"), args=data.get("tool_input") or {},
             seconds=seconds(data, tool_use_id), response=_brief(data.get("tool_response")))
        return {}

    async def post_failure(data: dict[str, Any], tool_use_id: str | None,
                           context: Any) -> dict[str, Any]:
        emit("tool_failed", tool=data.get("tool_name"), args=data.get("tool_input") or {},
             seconds=seconds(data, tool_use_id), error=_clip(data.get("error") or ""))
        return {}

    return {"PreToolUse": [HookMatcher(matcher=None, hooks=[pre])],
            "PostToolUse": [HookMatcher(matcher=None, hooks=[post])],
            "PostToolUseFailure": [HookMatcher(matcher=None, hooks=[post_failure])]}


def wrap_tool(definition: ToolDef) -> Any:
    """The async function that the SDK calls for one pipeline tool.

    The handler is synchronous and may block, so it runs in a worker thread.
    An exception of the handler becomes the text ``tool error: ...``.
    """

    async def call(args: dict[str, Any]) -> dict[str, Any]:
        try:
            text = await asyncio.to_thread(definition.handler, dict(args or {}))
        except Exception as exc:  # noqa: BLE001 - the agent must get an answer
            message = f"tool error: {type(exc).__name__}: {exc}"
            return {"content": [{"type": "text", "text": message}], "is_error": True}
        return {"content": [{"type": "text", "text": text if isinstance(text, str) else str(text)}]}

    return call


def build_tool_server(tools: tuple[ToolDef, ...]) -> Any:
    """An in-process MCP server with the pipeline tools of one session."""
    from claude_agent_sdk import create_sdk_mcp_server, tool

    wrapped = []
    for definition in tools:
        # The SDK reads a dict as JSON Schema only when it has "type" and "properties".
        schema = {"type": "object", "properties": {}, **(definition.schema or {})}
        wrapped.append(tool(definition.name, definition.description, schema)(
            wrap_tool(definition)))
    return create_sdk_mcp_server(TOOL_SERVER, tools=wrapped)


class _SdkSession:
    """One open agent session. Use it from one thread at a time."""

    def __init__(self, runtime: "SdkRuntime", spec: AgentSpec, options: Any):
        self._runtime = runtime
        self._spec = spec
        self._options = options
        self._lock = threading.Lock()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._driver: asyncio.Task[None] | None = None
        self._requests: asyncio.Queue[Any] | None = None
        self._ready: asyncio.Future[None] | None = None
        self._dead: str | None = None
        self._busy = False
        self._session_cost = 0.0
        self.stderr: collections.deque[str] = collections.deque(maxlen=12)

    # -- the driver task (the only user of the client) ------------------- #
    async def _drive(self) -> None:
        from claude_agent_sdk import ClaudeSDKClient

        assert self._requests is not None and self._ready is not None
        try:
            async with ClaudeSDKClient(self._options) as client:
                if not self._ready.done():
                    self._ready.set_result(None)
                while self._dead is None:
                    request = await self._requests.get()
                    if request is None:
                        return
                    message, reply = request
                    self._busy = True
                    try:
                        result = await self._bounded_turn(client, message)
                    finally:
                        self._busy = False
                    if not reply.done():
                        reply.set_result(result)
        except Exception as exc:  # noqa: BLE001 - reported through the session
            if not self._ready.done():
                self._ready.set_exception(exc)
            elif self._dead is None:
                self._dead = f"the session failed: {type(exc).__name__}: {_clip(exc, 300)}"

    async def _bounded_turn(self, client: Any, message: str) -> TurnResult:
        timeout = float(self._spec.timeout)
        started = time.perf_counter()
        try:
            return await asyncio.wait_for(self._turn(client, message), timeout)
        except Exception as exc:  # noqa: BLE001 - a timeout or an SDK error inside a turn
            late = time.perf_counter() - started >= timeout * 0.98
            if isinstance(exc, asyncio.TimeoutError) and late:
                self._dead = (f"the turn ran longer than {timeout:g} s and the session was "
                              "closed")
                return TurnResult(error=self._dead)
            detail = _scrub(_clip(f"{type(exc).__name__}: {exc}", 600))
            tail = _scrub(" | ".join(self.stderr)[-400:])
            self._dead = f"the session failed: {detail}" + (f" [{tail}]" if tail else "")
            return TurnResult(error=self._dead)

    async def _turn(self, client: Any, message: str) -> TurnResult:
        from claude_agent_sdk import ResultMessage

        await client.query(message)
        final: Any = None
        async for received in client.receive_response():
            if isinstance(received, ResultMessage):
                final = received
        if final is None:
            raise RuntimeError("the agent stopped without a result message")
        error: str | None = None
        if getattr(final, "is_error", False):
            errors = getattr(final, "errors", None)
            detail = "; ".join(str(e) for e in errors) if errors else (final.result or "")
            subtype = str(getattr(final, "subtype", "") or "")
            # An API or login error comes as subtype "success" with is_error set.
            label = "" if subtype == "success" else subtype
            error = _scrub(_clip(": ".join(part for part in (label, detail) if part)
                                 or "the agent reported an error", 600))
        # The CLI reports the cost of the whole session so far. A turn's cost is the growth.
        total = float(getattr(final, "total_cost_usd", None) or 0.0)
        cost = total - self._session_cost if total >= self._session_cost else total
        self._session_cost = max(total, self._session_cost)
        return TurnResult(text=final.result or "", turns=int(getattr(final, "num_turns", 0) or 0),
                          cost_usd=round(cost, 6), usage=dict(getattr(final, "usage", None) or {}),
                          error=error)

    # -- the synchronous facade ------------------------------------------ #
    def open(self) -> None:
        """Start the CLI. Raises when it cannot start."""
        with self._lock:
            loop = asyncio.new_event_loop()
            self._loop = loop
            self._requests = asyncio.Queue()
            self._ready = loop.create_future()
            self._driver = loop.create_task(self._drive())
            limit = min(CONNECT_TIMEOUT, max(5.0, float(self._spec.timeout)))

            async def connected() -> str:
                assert self._ready is not None and self._driver is not None
                await asyncio.wait({self._ready, self._driver}, timeout=limit,
                                   return_when=asyncio.FIRST_COMPLETED)
                if self._ready.done():
                    self._ready.result()   # raises what the start raised
                    return "open"
                return "stopped" if self._driver.done() else "late"

            state = loop.run_until_complete(connected())
            if state == "late":
                raise TimeoutError(f"the claude CLI did not start within {limit:g} s")
            if state == "stopped":
                raise RuntimeError(self._dead or "the session was stopped while it started")

    async def _exchange(self, message: str) -> TurnResult:
        assert self._requests is not None and self._driver is not None and self._loop is not None
        reply: asyncio.Future[TurnResult] = self._loop.create_future()
        self._requests.put_nowait((message, reply))
        await asyncio.wait({reply, self._driver}, timeout=float(self._spec.timeout) + _GRACE,
                           return_when=asyncio.FIRST_COMPLETED)
        if reply.done():
            return reply.result()
        if self._dead is None:
            self._dead = ("the session ended before the turn did" if self._driver.done() else
                          f"the turn ran longer than {float(self._spec.timeout):g} s and the "
                          "session was closed")
        return TurnResult(error=self._dead)

    def send(self, message: str) -> TurnResult:
        """One turn: give ``message`` to the agent and wait until it stops.

        A timeout or an SDK error comes back in ``TurnResult.error``; nothing
        is raised. After such an error the session is closed, and every later
        ``send`` returns an error at once.
        """
        with self._lock:
            if self._dead is not None:
                return TurnResult(error=self._dead)
            if self._loop is None or self._loop.is_closed():
                return TurnResult(error="the session is closed")
            self._runtime.emit(self._spec.name, "turn_start", message=_clip(message))
            started = time.perf_counter()
            try:
                result = self._loop.run_until_complete(self._exchange(message))
            except Exception as exc:  # noqa: BLE001 - the facade does not raise
                self._dead = f"the session failed: {type(exc).__name__}: {_clip(exc, 300)}"
                result = TurnResult(error=self._dead)
            if self._dead is not None:
                self._shutdown()   # stop the CLI now; the agent must not work on
            self._runtime.emit(
                self._spec.name, "turn_end", turns=result.turns, cost_usd=result.cost_usd,
                session_cost_usd=round(self._session_cost, 6), usage=result.usage,
                text=_clip(result.text), error=result.error,
                seconds=round(time.perf_counter() - started, 2))
            return result

    async def _finish(self) -> None:
        driver = self._driver
        if driver is None or driver.done():
            return
        connecting = self._ready is not None and not self._ready.done()
        if self._busy or connecting:
            driver.cancel()   # a turn or the start is in flight: do not wait for it
        elif self._requests is not None:
            self._requests.put_nowait(None)   # the driver leaves its loop and disconnects
        done, _ = await asyncio.wait({driver}, timeout=CLOSE_TIMEOUT)
        if not done:
            driver.cancel()
            await asyncio.wait({driver}, timeout=CLOSE_TIMEOUT / 2)

    def _shutdown(self) -> None:
        loop = self._loop
        if loop is None or loop.is_closed():
            return
        try:
            loop.run_until_complete(self._finish())
        except Exception:  # noqa: BLE001 - closing must go on
            pass
        try:
            leftover = [task for task in asyncio.all_tasks(loop) if not task.done()]
            for task in leftover:
                task.cancel()
            if leftover:
                loop.run_until_complete(asyncio.wait(leftover, timeout=CLOSE_TIMEOUT / 2))
            if self._driver is not None and self._driver.done() and not self._driver.cancelled():
                self._driver.exception()   # mark it as seen
            if self._ready is not None and self._ready.done() and not self._ready.cancelled():
                self._ready.exception()
            loop.run_until_complete(loop.shutdown_asyncgens())
        except Exception:  # noqa: BLE001 - closing must go on
            pass
        finally:
            loop.close()

    def abort(self, reason: str) -> None:
        """Stop the session from any thread. A turn in flight returns ``reason``."""
        if self._dead is None:
            self._dead = reason
        loop, driver = self._loop, self._driver
        if loop is None or driver is None or loop.is_closed():
            return
        try:
            loop.call_soon_threadsafe(driver.cancel)
        except RuntimeError:
            pass   # the loop was closed in the meantime

    def close(self) -> None:
        """Close the client and the loop. Safe to call more than once."""
        with self._lock:
            if self._dead is None:
                self._dead = "the session is closed"
            self._shutdown()


class SdkRuntime:
    """Runs Fable agents with the Claude Agent SDK and the local ``claude`` CLI."""

    name = "claude-agent-sdk"

    def __init__(self, *, model: str, config_dir: str | None = None,
                 fallback_model: str | None = None, trace: "TraceWriter | None" = None):
        self.model = model
        self.config_dir = config_dir or None
        self.fallback_model = fallback_model if fallback_model != model else None
        self.trace = trace
        self._live: set[_SdkSession] = set()
        self._live_lock = threading.Lock()

    def abort(self, reason: str = "the run was stopped") -> int:
        """Stop every open session (call it from any thread, for example on Ctrl+C).

        A ``send`` that is in flight returns a ``TurnResult`` with ``reason`` as
        its error. Returns the number of sessions that were open.
        """
        with self._live_lock:
            sessions = list(self._live)
        for live in sessions:
            live.abort(reason)
        return len(sessions)

    def emit(self, agent: str, event: str, **fields: Any) -> None:
        """Record one trace event (nothing happens without a trace writer)."""
        if self.trace is None:
            return
        try:
            self.trace.emit(agent, event, **fields)
        except Exception:  # noqa: BLE001 - the trace must never stop an agent
            pass

    def option_values(self, spec: AgentSpec) -> dict[str, Any]:
        """The SDK options of a session as plain values (without hooks and tools)."""
        builtin = list(spec.builtin)
        values: dict[str, Any] = {
            "system_prompt": spec.charter,
            "model": self.model,
            "fallback_model": self.fallback_model,
            "cwd": str(spec.workdir),
            # The base set of tools: nothing else exists for the agent.
            "tools": builtin,
            "allowed_tools": builtin + [tool_name(t.name) for t in spec.tools],
            # Refuse every tool that is not in allowed_tools; never ask.
            "permission_mode": "dontAsk",
            # No user or project settings, and no MCP server but ours.
            "setting_sources": [],
            "strict_mcp_config": True,
            "max_turns": spec.max_turns,
            "env": {"CLAUDE_CONFIG_DIR": self.config_dir} if self.config_dir else {},
        }
        if spec.effort:
            values["effort"] = spec.effort
        return values

    def _options(self, spec: AgentSpec, session_stderr: Any) -> Any:
        from claude_agent_sdk import ClaudeAgentOptions

        def emit(event: str, **fields: Any) -> None:
            self.emit(spec.name, event, **fields)

        values = self.option_values(spec)
        values["mcp_servers"] = {TOOL_SERVER: build_tool_server(spec.tools)} if spec.tools else {}
        values["hooks"] = build_hooks(spec, emit)
        values["stderr"] = session_stderr
        # A Read of a PDF comes back as one large message; the default limit of 1 MB
        # stops the session. Allow 32 MB.
        values["max_buffer_size"] = 32 * 1024 * 1024
        try:
            # Versions of the SDK differ in their options: give only those it has.
            known = {field.name for field in dataclasses.fields(ClaudeAgentOptions)}
        except TypeError:
            known = set(values) - {"effort", "stderr"}
        return ClaudeAgentOptions(**{key: value for key, value in values.items() if key in known})

    @contextlib.contextmanager
    def session(self, spec: AgentSpec) -> Iterator[Session]:
        """Open one agent session; the client and its loop are closed at exit."""
        if not sdk_available():
            raise RuntimeUnavailable(INSTALL_HINT)
        Path(spec.workdir).mkdir(parents=True, exist_ok=True)
        # The pipeline uses the login of the claude CLI (a subscription). The CLI
        # prefers ANTHROPIC_API_KEY when it is set, so a stray key would move the
        # whole run to API billing or to another account. Take it out of this process.
        os.environ.pop("ANTHROPIC_API_KEY", None)
        stderr_lines: collections.deque[str] = collections.deque(maxlen=12)
        live = _SdkSession(self, spec, self._options(spec, stderr_lines.append))
        live.stderr = stderr_lines
        with self._live_lock:
            self._live.add(live)
        self.emit(spec.name, "session_start", model=self.model, tools=[t.name for t in spec.tools],
                  builtin=list(spec.builtin), workdir=str(spec.workdir))
        try:
            try:
                live.open()
            except Exception as exc:
                tail = _scrub(" | ".join(stderr_lines)[-400:])
                detail = _scrub(_clip(f"{type(exc).__name__}: {exc}", 600))
                text = f"could not open the agent session: {detail}" + (
                    f" [{tail}]" if tail else "")
                self.emit(spec.name, "session_failed", error=text)
                if type(exc).__name__ == "CLINotFoundError":
                    raise RuntimeUnavailable(
                        "the claude CLI was not found. Install Claude Code and log in "
                        "(run: claude), then try again.") from exc
                raise RuntimeError(text) from exc
            yield live
        finally:
            with self._live_lock:
                self._live.discard(live)
            live.close()
            self.emit(spec.name, "session_end")

    def ping(self, timeout: float = 120.0) -> tuple[bool, str]:
        """Ask the model for one word to check the login. It never raises."""
        try:
            with tempfile.TemporaryDirectory(prefix="fable_ping_",
                                             ignore_cleanup_errors=True) as folder:
                spec = AgentSpec(name="ping", charter="Reply with the single word READY.",
                                 workdir=Path(folder), tools=(), builtin=(), max_turns=2,
                                 timeout=float(timeout))
                with self.session(spec) as live:
                    result = live.send("ping")
        except Exception as exc:  # noqa: BLE001 - a check reports; it does not raise
            return False, _clip(f"{type(exc).__name__}: {exc}", 600)
        if result.error:
            return False, result.error
        if "READY" in result.text.upper():
            return True, result.text.strip()
        return False, f"unexpected reply: {_clip(result.text.strip(), 200) or '(empty)'}"
