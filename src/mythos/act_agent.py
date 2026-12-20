"""The act coder as an agent with tools (Claude Agent SDK).

The old chain gave the model that wrote the film no tools: it could not run
its code and it never saw a frame. Here each act has its own
``ClaudeSDKClient`` session, which works in the act folder with:

- ``Read``, ``Write``, ``Edit``: confined to the act folder by a PreToolUse
  hook; only ``act_NN.py`` can be written;
- ``render_draft``: renders the act alone (854x480, 15 fps), returns the
  error tail or the duration;
- ``extract_frames``: pictures of the latest draft at given times;
- ``full_still``: one 1920x1080 picture of the act at a given time.

The harness does not trust the agent's own report. After each turn
:func:`mythos.acts.verify_act` checks the act (contract, static checks, a
fresh draft, duration, non-empty frames), and an act whose last version the
agent has not looked at does not pass. A rejection goes back into the same
session, so the agent keeps its context across repairs.

The session uses the Claude CLI login (``M2M_CLAUDE_CONFIG_DIR`` or
``CLAUDE_CONFIG_DIR`` selects the login folder). User and project settings,
skills and other MCP servers are not loaded.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import io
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
from mythos.backends import BackendAuthError, BackendLimitError, limit_message
from mythos.render import RenderEnvironmentError
from mythos.settings import DEFAULT_EFFORT

TOOL_SERVER = "film"
BUILTIN_TOOLS = ("Read", "Write", "Edit")
CODER_TOOLS = BUILTIN_TOOLS + (
    f"mcp__{TOOL_SERVER}__render_draft",
    f"mcp__{TOOL_SERVER}__extract_frames",
    f"mcp__{TOOL_SERVER}__full_still",
)
_PATH_TOOLS = {"Read", "Write", "Edit", "MultiEdit", "NotebookEdit"}
#: sha256 of the act source whose draft frames a coder last looked at.
LOOKED_FILE = "looked.txt"
#: Pictures in a tool result are one JSON line on the SDK pipe (default limit 1 MB).
PIPE_BUFFER = 64 * 1024 * 1024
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
    max_turns: int = 80
    effort: str | None = DEFAULT_EFFORT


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


def text_block(value: str) -> dict:
    return {"type": "text", "text": value}


def image_block(path: Path, width: int | None = None) -> dict:
    from PIL import Image

    with Image.open(path) as picture:
        picture = picture.convert("RGB")
        if width and picture.width > width:
            picture = picture.resize((width, round(picture.height * width / picture.width)))
        buffer = io.BytesIO()
        picture.save(buffer, "JPEG", quality=88)
    return {"type": "image", "data": base64.b64encode(buffer.getvalue()).decode("ascii"),
            "mimeType": "image/jpeg"}


def session_options(config: AgentConfig, *, system: str, cwd: Path, servers: dict,
                    allowed: list[str], builtin: tuple[str, ...] = (), hooks: dict | None = None):
    """Options of every Mythos session: the given tools and nothing of the user's setup."""
    from claude_agent_sdk import ClaudeAgentOptions

    return ClaudeAgentOptions(
        system_prompt=system, model=config.model, fallback_model=config.fallback_model,
        effort=config.effort, cwd=str(cwd), tools=list(builtin), allowed_tools=allowed,
        permission_mode="dontAsk", setting_sources=[], strict_mcp_config=True,
        max_turns=config.max_turns, mcp_servers=servers, hooks=hooks,
        max_buffer_size=PIPE_BUFFER,
        env={"CLAUDE_CONFIG_DIR": config.config_dir} if config.config_dir else {})


class SessionLog:
    def __init__(self, path: Path):
        self.path = Path(path)

    def log(self, event: str, **fields: Any) -> None:
        line = json.dumps({"t": round(time.time(), 2), "event": event, **_clip(fields)})
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")


async def session_turn(client: Any, message: str, log: SessionLog) -> str:
    """Send one message; return the final reply. A dead backend raises."""
    from claude_agent_sdk import ResultMessage

    await client.query(message)
    reply = ""
    async for received in client.receive_response():
        if isinstance(received, ResultMessage):
            reply = received.result or ""
            log.log("turn", turns=received.num_turns, cost_usd=received.total_cost_usd,
                    is_error=received.is_error, subtype=received.subtype,
                    result=reply, usage=received.usage or {})
            # "You've hit your 5-hour limit": the session can do nothing more.
            # Do not send repair turns into it, and do not let a stand-in
            # act hide the stop: the run stops and is resumed after the reset.
            if received.is_error and limit_message(reply):
                raise BackendLimitError(limit_message(reply))
            if reply.strip().lower().startswith("not logged in"):
                raise BackendAuthError("The Claude CLI backend is not logged in. "
                                       "Run `claude /login`.")
    return reply


def run_session(options: Any, prompt: str, log: SessionLog, *, timeout: float) -> str:
    """A session of one message, start to end, on the CLI login."""
    from claude_agent_sdk import ClaudeSDKClient

    async def talk() -> str:
        async with ClaudeSDKClient(options) as client:
            return await session_turn(client, prompt, log)

    os.environ.pop("ANTHROPIC_API_KEY", None)
    try:
        return asyncio.run(asyncio.wait_for(talk(), timeout=timeout))
    except asyncio.TimeoutError as exc:
        log.log("timeout", seconds=timeout)
        raise RuntimeError(f"agent session exceeded {timeout:.0f}s") from exc


def source_digest(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def was_looked_at(work: Path, act: Act) -> bool:
    """A coder has seen frames of the act exactly as it is on disk."""
    mark, source = Path(work) / LOOKED_FILE, Path(work) / f"{act.name}.py"
    return (mark.is_file() and source.is_file()
            and mark.read_text(encoding="utf-8").strip() == source_digest(source))


class _ActSession:
    """State of one act's session: the draft it last rendered and its log."""

    def __init__(self, builder: ActBuilder, act: Act, work: Path):
        self.builder = builder
        self.act = act
        self.work = Path(work).resolve()
        self.last_draft: Path | None = None
        self.draft_digest: str | None = None
        self.drafts = 0
        self.environment_error: RenderEnvironmentError | None = None
        self._log = SessionLog(self.work / "session.jsonl")
        self._starts: dict[str, float] = {}

    def log(self, event: str, **fields: Any) -> None:
        self._log.log(event, **fields)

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
            return {"content": [text_block(value)]}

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
            digest = source_digest(path)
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
            self.last_draft, self.draft_digest = run.video, digest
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
              "Pictures of the latest draft at the given video times (seconds), at most 12 in "
              "one call.",
              {"type": "object",
               "properties": {"times": {"type": "array", "items": {"type": "number"}}},
               "required": ["times"]})
        async def extract_frames(args: dict) -> dict:
            if not self.last_draft:
                return text("There is no draft: call render_draft first.")
            times = [float(t) for t in (args.get("times") or [])][:12]
            out = work / "draft_frames" / f"d{self.drafts:02d}"
            frames = await asyncio.to_thread(film_render.extract_frames, self.last_draft,
                                             times, out)
            if not frames:
                return text("No frames (times after the end of the draft?).")
            (work / LOOKED_FILE).write_text(self.draft_digest or "", encoding="utf-8")
            return {"content": [block for t, p in frames
                                for block in (text_block(f"{t:.2f}s"), image_block(p))]}

        @tool("full_still",
              "One 1920x1080 picture of the act: the end of the animation that is playing at "
              "the given act-clock time. Use it to judge small text, edges and the lighting "
              "of a set piece as the film shows them.",
              {"type": "object", "properties": {"time": {"type": "number"}},
               "required": ["time"]})
        async def full_still(args: dict) -> dict:
            path = work / f"{act.name}.py"
            if not path.is_file():
                return text(f"{act.name}.py does not exist yet. Write it first.")
            errors = check_act_source(act, path.read_text(encoding="utf-8"))
            if errors:
                return text("Static check FAILED (not rendered):\n" + "\n".join(errors[:30]))
            try:
                run = await asyncio.to_thread(
                    film_render.render_still, work, scene_file="draft.py", scene_name="Draft",
                    at=float(args["time"]), timeout=self.builder.draft_timeout)
            except RenderEnvironmentError as exc:
                self.environment_error = exc
                return text(f"The render environment is broken; stop now. {exc}")
            if run.exit_code != 0 or run.video is None:
                return text(f"Still FAILED (exit {run.exit_code}).\n{run.tail(4000)}")
            return {"content": [image_block(run.video)]}

        return create_sdk_mcp_server(TOOL_SERVER,
                                     tools=[render_draft, extract_frames, full_still])

    # -- session --------------------------------------------------------- #
    def options(self, config: AgentConfig):
        return session_options(
            config, system=coder_system(), cwd=self.work, builtin=BUILTIN_TOOLS,
            servers={TOOL_SERVER: self.tool_server()}, allowed=list(CODER_TOOLS),
            hooks=self.hooks())

    async def run(self, config: AgentConfig, prompt: str) -> ActRecord:
        from claude_agent_sdk import ClaudeSDKClient

        act = self.act
        record = ActRecord(act.n, act.title, act.seconds, driver="agent")
        self.log("start", act=act.n, model=config.model)
        async with ClaudeSDKClient(self.options(config)) as client:
            message = prompt
            for _ in range(self.builder.max_repairs + 1):
                record.attempts += 1
                await session_turn(client, message, self._log)
                if self.environment_error is not None:
                    raise self.environment_error
                if ((self.work / f"{act.name}.py").is_file()
                        and not was_looked_at(self.work, act)):
                    record.problem = ("You have not looked at this version of the act. Call "
                                      "render_draft, then extract_frames over the whole act, "
                                      "and correct what the pictures show.")
                    self.log("verify", ok=False, problem=record.problem, duration_s=None)
                    message = act_repair_prompt(act, record.problem)
                    continue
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
