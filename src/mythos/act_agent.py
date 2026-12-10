"""The act coder as an agent with tools (Claude Agent SDK).

The old chain gave the model that wrote the film no tools: it could not run
its code and it never saw a frame. Here each act has its own
``ClaudeSDKClient`` session, which works in the act folder with:

- ``Read``, ``Write``, ``Edit``: confined to the act folder by a PreToolUse
  hook; only ``act_NN.py`` can be written;
- ``render_draft``: renders the act alone (854x480, 15 fps), returns the
  error tail or the duration;
- ``extract_frames``: PNG frames of the latest draft, which the agent opens
  with ``Read`` and looks at.

The harness does not trust the agent's own report. After each turn
:func:`mythos.acts.verify_act` checks the act (contract, static checks, a
fresh draft, duration, non-empty frames). A rejection goes back into the same
session, so the agent keeps its context across repairs.

The session uses the Claude CLI login (``M2M_CLAUDE_CONFIG_DIR`` or
``CLAUDE_CONFIG_DIR`` selects the login folder). User and project settings,
skills and other MCP servers are not loaded.
"""

from __future__ import annotations

import asyncio
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mythos import film_render
from mythos.acts import (
    Act,
    ActBuilder,
    ActRecord,
    AgentRunner,
    act_repair_prompt,
    check_act_source,
    coder_system,
)
from mythos.backends import BackendLimitError, limit_message
from mythos.render import RenderEnvironmentError

TOOL_SERVER = "film"
BUILTIN_TOOLS = ("Read", "Write", "Edit")
CODER_TOOLS = BUILTIN_TOOLS + (
    f"mcp__{TOOL_SERVER}__render_draft",
    f"mcp__{TOOL_SERVER}__extract_frames",
)
_PATH_TOOLS = {"Read", "Write", "Edit", "MultiEdit", "NotebookEdit"}
_EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}


def sdk_available() -> bool:
    try:
        import claude_agent_sdk  # noqa: F401
    except ImportError:
        return False
    return True


@dataclass(frozen=True)
class AgentConfig:
    model: str
    fallback_model: str | None = None
    config_dir: str | None = None
    session_timeout: float = 2400.0
    max_turns: int = 60


def _clip(value: Any, limit: int = 4000) -> Any:
    if isinstance(value, str):
        return value if len(value) <= limit else value[:limit] + f"... <{len(value)} chars>"
    if isinstance(value, dict):
        if value.get("type") == "image":
            return {"type": "image", "data": "<omitted>"}
        return {k: _clip(v, limit) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clip(v, limit) for v in value]
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return _clip(str(value), limit)


class _ActSession:
    """State of one act's session: the draft it last rendered and its log."""

    def __init__(self, builder: ActBuilder, act: Act, work: Path):
        self.builder = builder
        self.act = act
        self.work = Path(work).resolve()
        self.last_draft: Path | None = None
        self.drafts = 0
        self.environment_error: RenderEnvironmentError | None = None
        self._log = self.work / "session.jsonl"
        self._starts: dict[str, float] = {}

    def log(self, event: str, **fields: Any) -> None:
        line = json.dumps({"t": round(time.time(), 2), "event": event, **_clip(fields)})
        with self._log.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")

    def _inside(self, raw: str) -> bool:
        path = Path(raw)
        path = path if path.is_absolute() else self.work / path
        try:
            path.resolve().relative_to(self.work)
            return True
        except ValueError:
            return False

    # -- hooks ----------------------------------------------------------- #
    def hooks(self) -> dict:
        from claude_agent_sdk import HookMatcher

        def deny(reason: str) -> dict:
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                           "permissionDecision": "deny",
                                           "permissionDecisionReason": reason}}

        async def pre(data: dict, tool_use_id: str | None, context: Any) -> dict:
            self._starts[tool_use_id or ""] = time.perf_counter()
            name = data.get("tool_name", "")
            args = data.get("tool_input") or {}
            target = args.get("file_path") or args.get("notebook_path") or args.get("path")
            if name in _PATH_TOOLS and target:
                if not self._inside(str(target)):
                    return deny(f"{name} is limited to the act folder")
                if name in _EDIT_TOOLS and Path(str(target)).name != f"{self.act.name}.py":
                    return deny(f"you may write {self.act.name}.py only")
            return {}

        async def post(data: dict, tool_use_id: str | None, context: Any) -> dict:
            started = self._starts.pop(tool_use_id or "", None)
            self.log("tool", tool=data.get("tool_name"), args=data.get("tool_input") or {},
                     seconds=round(time.perf_counter() - started, 2) if started else None)
            return {}

        async def post_failure(data: dict, tool_use_id: str | None, context: Any) -> dict:
            self._starts.pop(tool_use_id or "", None)
            self.log("tool_failed", tool=data.get("tool_name"), error=str(data.get("error")))
            return {}

        return {"PreToolUse": [HookMatcher(matcher=None, hooks=[pre])],
                "PostToolUse": [HookMatcher(matcher=None, hooks=[post])],
                "PostToolUseFailure": [HookMatcher(matcher=None, hooks=[post_failure])]}

    # -- tools ----------------------------------------------------------- #
    def tool_server(self):
        from claude_agent_sdk import create_sdk_mcp_server, tool

        act, work = self.act, self.work
        offset = film_render.SETUP_FRAMES / film_render.DRAFT_FPS

        def text(value: str) -> dict:
            return {"content": [{"type": "text", "text": value}]}

        @tool("render_draft",
              f"Render {act.name}.py alone as a {film_render.DRAFT_WIDTH}x"
              f"{film_render.DRAFT_HEIGHT}, {film_render.DRAFT_FPS:g} fps draft. Returns the "
              "static-check errors or the render error tail, or the duration of the draft.",
              {"type": "object", "properties": {}})
        async def render_draft(args: dict) -> dict:
            path = work / f"{act.name}.py"
            if not path.is_file():
                return text(f"{act.name}.py does not exist yet. Write it first.")
            errors = check_act_source(act, path.read_text(encoding="utf-8"))
            if errors:
                return text("Static check FAILED (not rendered):\n" + "\n".join(errors[:30]))
            self.drafts += 1
            try:
                run = await asyncio.to_thread(
                    film_render.render_draft, work, scene_file="draft.py", scene_name="Draft",
                    timeout=self.builder.draft_timeout)
            except RenderEnvironmentError as exc:
                self.environment_error = exc
                return text(f"The render environment is broken; stop now. {exc}")
            self.log("draft", n=self.drafts, exit_code=run.exit_code,
                     seconds=round(run.seconds, 1), timed_out=run.timed_out)
            if run.exit_code != 0 or run.video is None:
                self.last_draft = None
                reason = "TIMED OUT (the act is too heavy)" if run.timed_out else "FAILED"
                return text(f"Draft render {reason} (exit {run.exit_code}).\n{run.tail(6000)}")
            self.last_draft = run.video
            duration = (await asyncio.to_thread(film_render.probe, run.video)).duration_s
            target = act.seconds + offset
            verdict = ("on budget" if duration <= target + 0.3 else
                       f"TOO LONG by {duration - target:.1f} s: cut waits or beats")
            return text(
                f"Draft rendered in {run.seconds:.0f} s: {duration:.2f} s of video; the "
                f"budget is {target:.2f} s ({verdict}). Video time = act clock + "
                f"{offset:.2f} s; the first {offset + 2.0:.1f} s are set-up and the flight in. "
                "Call extract_frames and look at the frames.")

        @tool("extract_frames",
              "PNG frames of the latest draft at the given video times (seconds). Returns "
              "the file paths; open each with Read and look at it.",
              {"type": "object",
               "properties": {"times": {"type": "array", "items": {"type": "number"}}},
               "required": ["times"]})
        async def extract_frames(args: dict) -> dict:
            if not self.last_draft:
                return text("There is no draft: call render_draft first.")
            times = [float(t) for t in (args.get("times") or [])][:16]
            out = work / "draft_frames" / f"d{self.drafts:02d}"
            frames = await asyncio.to_thread(film_render.extract_frames, self.last_draft,
                                             times, out)
            listing = "\n".join(f"{t:.2f}s -> {p.relative_to(work).as_posix()}"
                                for t, p in frames)
            return text(listing or "No frames (times after the end of the draft?).")

        return create_sdk_mcp_server(TOOL_SERVER, tools=[render_draft, extract_frames])

    # -- session --------------------------------------------------------- #
    def options(self, config: AgentConfig):
        from claude_agent_sdk import ClaudeAgentOptions

        env = {"CLAUDE_CONFIG_DIR": config.config_dir} if config.config_dir else {}
        return ClaudeAgentOptions(
            system_prompt=coder_system(), model=config.model,
            fallback_model=config.fallback_model, cwd=str(self.work),
            tools=list(BUILTIN_TOOLS), allowed_tools=list(CODER_TOOLS),
            permission_mode="dontAsk", setting_sources=[], strict_mcp_config=True,
            max_turns=config.max_turns, mcp_servers={TOOL_SERVER: self.tool_server()},
            hooks=self.hooks(), env=env)

    async def _turn(self, client: Any, message: str) -> None:
        from claude_agent_sdk import ResultMessage

        await client.query(message)
        async for received in client.receive_response():
            if isinstance(received, ResultMessage):
                self.log("turn", turns=received.num_turns, cost_usd=received.total_cost_usd,
                         is_error=received.is_error, subtype=received.subtype,
                         result=received.result or "", usage=received.usage or {})
                # "You've hit your 5-hour limit": the session can do nothing more.
                # Do not send repair turns into it, and do not let a stand-in
                # act hide the stop: the run stops and is resumed after the reset.
                if received.is_error and limit_message(received.result):
                    raise BackendLimitError(limit_message(received.result))

    async def run(self, config: AgentConfig, prompt: str) -> ActRecord:
        from claude_agent_sdk import ClaudeSDKClient

        act = self.act
        record = ActRecord(act.n, act.title, act.seconds, driver="agent")
        self.log("start", act=act.n, model=config.model)
        async with ClaudeSDKClient(self.options(config)) as client:
            message = prompt
            for _ in range(self.builder.max_repairs + 1):
                record.attempts += 1
                await self._turn(client, message)
                if self.environment_error is not None:
                    raise self.environment_error
                verdict = await asyncio.to_thread(self.builder.verify, act)
                self.log("verify", ok=verdict.ok, problem=verdict.problem,
                         duration_s=verdict.duration_s)
                if verdict.ok:
                    record.ok, record.draft_seconds, record.problem = (
                        True, verdict.duration_s, None)
                    break
                record.problem = verdict.problem
                message = act_repair_prompt(act, verdict.problem or "unknown problem")
        return record


def make_agent_runner(config: AgentConfig) -> AgentRunner:
    """An :data:`mythos.acts.AgentRunner` that opens one SDK session for an act."""

    def runner(builder: ActBuilder, act: Act, work: Path, prompt: str) -> ActRecord:
        session = _ActSession(builder, act, work)

        async def bounded() -> ActRecord:
            return await asyncio.wait_for(session.run(config, prompt),
                                          timeout=config.session_timeout)

        # A stray ANTHROPIC_API_KEY would override the CLI login for the session.
        os.environ.pop("ANTHROPIC_API_KEY", None)
        try:
            return asyncio.run(bounded())
        except asyncio.TimeoutError as exc:
            session.log("timeout", seconds=config.session_timeout)
            raise RuntimeError(
                f"agent session exceeded {config.session_timeout:.0f}s") from exc

    return runner
