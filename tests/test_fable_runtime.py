"""The SDK runtime of the Fable pipeline.

Most tests put a fake ``claude_agent_sdk`` module in ``sys.modules``: no CLI,
no login and no network are used. The last tests use the real SDK package
(when it is installed) with a transport that plays the CLI.
"""

from __future__ import annotations

import asyncio
import dataclasses
import json
import os
import sys
import threading
import time
import types
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from fable import sdk_runtime
from fable.runtime import AgentSpec, RuntimeUnavailable, ToolDef, TurnResult, run_gated
from fable.sdk_runtime import SdkRuntime, build_hooks, build_tool_server, tool_denial, wrap_tool
from fable.trace import TraceWriter, read_events

MODEL = "claude-fable-5-2"


# --------------------------------------------------------------------- #
# a fake claude_agent_sdk                                                #
# --------------------------------------------------------------------- #

def make_fake_sdk(*, with_effort: bool = True) -> types.ModuleType:
    """A module with the names that ``fable.sdk_runtime`` imports from the SDK."""
    module = types.ModuleType("claude_agent_sdk")

    @dataclass
    class ClaudeAgentOptions:
        tools: Any = None
        allowed_tools: list = field(default_factory=list)
        system_prompt: Any = None
        mcp_servers: Any = field(default_factory=dict)
        strict_mcp_config: bool = False
        permission_mode: Any = None
        max_turns: Any = None
        model: Any = None
        fallback_model: Any = None
        cwd: Any = None
        env: dict = field(default_factory=dict)
        hooks: Any = None
        setting_sources: Any = None

    if with_effort:
        ClaudeAgentOptions = dataclasses.make_dataclass(  # noqa: N806
            "ClaudeAgentOptions", [("effort", Any, None), ("stderr", Any, None)],
            bases=(ClaudeAgentOptions,))

    @dataclass
    class HookMatcher:
        matcher: Any = None
        hooks: list = field(default_factory=list)
        timeout: Any = None

    @dataclass
    class ResultMessage:
        subtype: str = "success"
        duration_ms: int = 1
        duration_api_ms: int = 1
        is_error: bool = False
        num_turns: int = 1
        session_id: str = "fake"
        total_cost_usd: float | None = None
        usage: dict | None = None
        result: str | None = None
        errors: list | None = None

    @dataclass
    class AssistantMessage:
        text: str = ""

    @dataclass
    class SdkMcpTool:
        name: str
        description: str
        input_schema: Any
        handler: Any

    def tool(name: str, description: str, input_schema: Any):
        def decorator(handler: Any) -> SdkMcpTool:
            return SdkMcpTool(name, description, input_schema, handler)
        return decorator

    def create_sdk_mcp_server(name: str, version: str = "1.0.0", tools: Any = None) -> dict:
        return {"type": "sdk", "name": name, "tools": list(tools or [])}

    class CLINotFoundError(Exception):
        pass

    async def default_script(client: Any, prompt: str):
        yield AssistantMessage(text="working")
        yield ResultMessage(result=f"echo:{prompt}", total_cost_usd=0.25 * len(client.prompts),
                            usage={"input_tokens": 10, "output_tokens": 5})

    class ClaudeSDKClient:
        instances: list[Any] = []
        script = staticmethod(default_script)
        connect_error: Exception | None = None
        connect_delay: float = 0.0

        def __init__(self, options: Any = None):
            self.options = options
            self.prompts: list[str] = []
            self.entered = self.exited = False
            self.enter_task = self.exit_task = None
            self.loop = None
            self.thread = None
            self.turn_tasks: list[Any] = []
            type(self).instances.append(self)

        async def __aenter__(self):
            self.enter_task = asyncio.current_task()
            self.loop = asyncio.get_running_loop()
            self.thread = threading.get_ident()
            if type(self).connect_delay:
                await asyncio.sleep(type(self).connect_delay)
            if type(self).connect_error is not None:
                raise type(self).connect_error
            self.entered = True
            return self

        async def __aexit__(self, exc_type, exc, tb):
            self.exit_task = asyncio.current_task()
            self.exited = True
            return False

        async def query(self, prompt: str, session_id: str = "default") -> None:
            assert self.entered and not self.exited
            self.prompts.append(prompt)

        async def receive_response(self):
            self.turn_tasks.append(asyncio.current_task())
            async for message in type(self).script(self, self.prompts[-1]):
                yield message

    module.ClaudeAgentOptions = ClaudeAgentOptions
    module.HookMatcher = HookMatcher
    module.ResultMessage = ResultMessage
    module.AssistantMessage = AssistantMessage
    module.SdkMcpTool = SdkMcpTool
    module.tool = tool
    module.create_sdk_mcp_server = create_sdk_mcp_server
    module.ClaudeSDKClient = ClaudeSDKClient
    module.CLINotFoundError = CLINotFoundError
    return module


@pytest.fixture
def fake_sdk(monkeypatch):
    module = make_fake_sdk()
    monkeypatch.setitem(sys.modules, "claude_agent_sdk", module)
    return module


def make_spec(tmp_path: Path, **changes: Any) -> AgentSpec:
    values: dict[str, Any] = dict(
        name="math-director", charter="You are the math director.", workdir=tmp_path / "work",
        writable=("02_math.json", "film_numbers.py", "notes/*.md"), max_turns=40, timeout=30.0)
    values.update(changes)
    return AgentSpec(**values)


def echo_tool(calls: list | None = None) -> ToolDef:
    def handler(args: dict[str, Any]) -> str:
        if calls is not None:
            calls.append((threading.get_ident(), dict(args)))
        return f"got {args.get('word', '')}"

    return ToolDef("echo", "Say a word back.",
                   {"type": "object", "properties": {"word": {"type": "string"}}}, handler)


# --------------------------------------------------------------------- #
# options                                                                #
# --------------------------------------------------------------------- #

def test_sdk_available_follows_the_import(monkeypatch, fake_sdk):
    assert sdk_runtime.sdk_available() is True
    monkeypatch.setitem(sys.modules, "claude_agent_sdk", None)
    assert sdk_runtime.sdk_available() is False


def test_session_without_sdk_raises_with_the_install_hint(monkeypatch, tmp_path):
    monkeypatch.setitem(sys.modules, "claude_agent_sdk", None)
    runtime = SdkRuntime(model=MODEL)
    with pytest.raises(RuntimeUnavailable) as caught:
        with runtime.session(make_spec(tmp_path)):
            pass
    assert 'pip install -e ".[fable]"' in str(caught.value)


def test_options_of_a_session(fake_sdk, tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-not-a-real-key-000000000000")
    spec = make_spec(tmp_path, tools=(echo_tool(),), builtin=("Read", "Write", "Edit"),
                     effort="high")
    runtime = SdkRuntime(model=MODEL, config_dir="/logins/personal", fallback_model="claude-x")
    with runtime.session(spec) as live:
        assert live.send("go").text == "echo:go"
        # A stray key would override the CLI login, so the session start removes it.
        assert "ANTHROPIC_API_KEY" not in os.environ
    options = fake_sdk.ClaudeSDKClient.instances[-1].options
    assert options.system_prompt == "You are the math director."
    assert options.model == MODEL
    assert options.fallback_model == "claude-x"
    assert options.cwd == str(tmp_path / "work")
    assert (tmp_path / "work").is_dir()
    assert options.tools == ["Read", "Write", "Edit"]
    assert options.allowed_tools == ["Read", "Write", "Edit", "mcp__fable__echo"]
    assert options.permission_mode == "dontAsk"
    assert options.setting_sources == []
    assert options.strict_mcp_config is True
    assert options.max_turns == 40
    assert options.env == {"CLAUDE_CONFIG_DIR": "/logins/personal"}
    assert options.effort == "high"
    assert set(options.mcp_servers) == {"fable"}
    assert [t.name for t in options.mcp_servers["fable"]["tools"]] == ["echo"]
    assert set(options.hooks) == {"PreToolUse", "PostToolUse", "PostToolUseFailure"}
    assert callable(options.stderr)


def test_options_keep_only_the_fields_the_sdk_has(monkeypatch, tmp_path):
    module = make_fake_sdk(with_effort=False)   # an SDK without `effort` and `stderr`
    monkeypatch.setitem(sys.modules, "claude_agent_sdk", module)
    runtime = SdkRuntime(model=MODEL, fallback_model=MODEL)
    with runtime.session(make_spec(tmp_path, effort="max")) as live:
        assert live.send("go").error is None
    options = module.ClaudeSDKClient.instances[-1].options
    assert not hasattr(options, "effort")
    assert options.fallback_model is None       # the same model is not a fallback
    assert options.env == {}
    assert options.mcp_servers == {}            # no pipeline tools, no server


def test_effort_is_not_sent_when_the_spec_has_none(fake_sdk, tmp_path):
    values = SdkRuntime(model=MODEL).option_values(make_spec(tmp_path))
    assert "effort" not in values


# --------------------------------------------------------------------- #
# turns                                                                  #
# --------------------------------------------------------------------- #

def test_turns_share_one_client_and_report_cost_per_turn(fake_sdk, tmp_path):
    runtime = SdkRuntime(model=MODEL)
    with runtime.session(make_spec(tmp_path)) as live:
        first = live.send("one")
        second = live.send("two")
    assert isinstance(first, TurnResult)
    assert (first.text, second.text) == ("echo:one", "echo:two")
    assert first.turns == 1 and first.error is None
    assert first.usage == {"input_tokens": 10, "output_tokens": 5}
    # The fake reports the session total (0.25, then 0.50), as the CLI does.
    assert first.cost_usd == pytest.approx(0.25)
    assert second.cost_usd == pytest.approx(0.25)
    assert len(fake_sdk.ClaudeSDKClient.instances) == 1
    client = fake_sdk.ClaudeSDKClient.instances[0]
    assert client.prompts == ["one", "two"]
    assert client.entered and client.exited
    # The SDK must be opened and closed by one task.
    assert client.enter_task is client.exit_task
    assert client.loop.is_closed()


def test_an_error_result_is_reported_and_the_session_goes_on(fake_sdk, tmp_path):
    async def script(client, prompt):
        if prompt == "bad":
            yield fake_sdk.ResultMessage(subtype="error_max_turns", is_error=True, num_turns=40,
                                         result="", errors=["turn limit reached"])
        else:
            yield fake_sdk.ResultMessage(result="fine")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    with SdkRuntime(model=MODEL).session(make_spec(tmp_path)) as live:
        bad = live.send("bad")
        good = live.send("good")
    assert bad.error == "error_max_turns: turn limit reached"
    assert bad.turns == 40
    assert good.error is None and good.text == "fine"


def test_a_login_error_keeps_only_its_text(fake_sdk, tmp_path):
    async def script(client, prompt):
        yield fake_sdk.ResultMessage(subtype="success", is_error=True,
                                     result="Not logged in · Please run /login")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    with SdkRuntime(model=MODEL).session(make_spec(tmp_path)) as live:
        result = live.send("go")
    assert result.error == "Not logged in · Please run /login"
    assert result.text == "Not logged in · Please run /login"


def test_abort_from_another_thread_ends_a_turn_in_flight(fake_sdk, tmp_path):
    started = threading.Event()

    async def script(client, prompt):
        started.set()
        await asyncio.sleep(30)
        yield fake_sdk.ResultMessage(result="too late")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    runtime = SdkRuntime(model=MODEL)
    assert runtime.abort() == 0

    def stop() -> None:
        started.wait(10)
        assert runtime.abort("stopped by the operator") == 1

    stopper = threading.Thread(target=stop)
    stopper.start()
    begun = time.perf_counter()
    with runtime.session(make_spec(tmp_path)) as live:
        result = live.send("long work")
        again = live.send("more")
    stopper.join(10)
    assert time.perf_counter() - begun < 5.0
    assert result.error == "stopped by the operator" and again.error == result.error
    client = fake_sdk.ClaudeSDKClient.instances[0]
    assert client.exited and client.loop.is_closed() and client.prompts == ["long work"]
    assert runtime.abort() == 0


def test_a_turn_over_the_timeout_returns_an_error_and_ends_the_session(fake_sdk, tmp_path):
    async def script(client, prompt):
        await asyncio.sleep(30)
        yield fake_sdk.ResultMessage(result="too late")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    spec = make_spec(tmp_path, timeout=0.2)
    started = time.perf_counter()
    with SdkRuntime(model=MODEL).session(spec) as live:
        result = live.send("slow")
        client = fake_sdk.ClaudeSDKClient.instances[0]
        assert client.exited, "the client must be closed at once after a timeout"
        again = live.send("more")
    assert time.perf_counter() - started < 5.0
    assert result.error is not None and "longer than 0.2 s" in result.error
    assert result.text == ""
    assert again.error == result.error
    assert client.prompts == ["slow"]       # the second message never reached the agent
    assert client.enter_task is client.exit_task
    assert client.loop.is_closed()


def test_an_sdk_error_inside_a_turn_returns_an_error(fake_sdk, tmp_path):
    async def script(client, prompt):
        raise ConnectionError("the CLI went away")
        yield  # pragma: no cover

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    with SdkRuntime(model=MODEL).session(make_spec(tmp_path)) as live:
        result = live.send("go")
        again = live.send("more")
    client = fake_sdk.ClaudeSDKClient.instances[0]
    assert "ConnectionError: the CLI went away" in (result.error or "")
    assert again.error == result.error
    assert client.prompts == ["go"] and client.exited


def test_a_turn_without_a_result_message_is_an_error(fake_sdk, tmp_path):
    async def script(client, prompt):
        yield fake_sdk.AssistantMessage(text="half")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    with SdkRuntime(model=MODEL).session(make_spec(tmp_path)) as live:
        result = live.send("go")
    assert "without a result message" in (result.error or "")


def test_the_session_closes_when_the_block_raises(fake_sdk, tmp_path):
    with pytest.raises(KeyError):
        with SdkRuntime(model=MODEL).session(make_spec(tmp_path)) as live:
            live.send("go")
            raise KeyError("pipeline bug")
    client = fake_sdk.ClaudeSDKClient.instances[0]
    assert client.exited and client.loop.is_closed()
    assert live.send("after").error == "the session is closed"


def test_cli_not_found_is_runtime_unavailable(fake_sdk, tmp_path):
    fake_sdk.ClaudeSDKClient.connect_error = fake_sdk.CLINotFoundError("Claude Code not found")
    with pytest.raises(RuntimeUnavailable) as caught:
        with SdkRuntime(model=MODEL).session(make_spec(tmp_path)):
            pass
    assert "claude CLI was not found" in str(caught.value)


def test_another_connect_error_is_a_runtime_error(fake_sdk, tmp_path):
    fake_sdk.ClaudeSDKClient.connect_error = OSError("spawn failed")
    with pytest.raises(RuntimeError) as caught:
        with SdkRuntime(model=MODEL).session(make_spec(tmp_path)):
            pass
    assert "could not open the agent session" in str(caught.value)
    assert not isinstance(caught.value, RuntimeUnavailable)
    assert fake_sdk.ClaudeSDKClient.instances[0].loop.is_closed()


def test_a_cli_that_does_not_start_is_given_up(fake_sdk, tmp_path, monkeypatch):
    fake_sdk.ClaudeSDKClient.connect_delay = 30.0
    monkeypatch.setattr(sdk_runtime, "CONNECT_TIMEOUT", 0.2)
    started = time.perf_counter()
    with pytest.raises(RuntimeError) as caught:
        with SdkRuntime(model=MODEL).session(make_spec(tmp_path)):
            pass
    assert "did not start" in str(caught.value)
    assert time.perf_counter() - started < 5.0
    assert fake_sdk.ClaudeSDKClient.instances[0].loop.is_closed()


def test_two_sessions_in_two_threads_run_at_the_same_time(fake_sdk, tmp_path):
    inside = {"a": threading.Event(), "b": threading.Event()}

    async def script(client, prompt):
        mine, other = (("a", "b") if prompt.startswith("a") else ("b", "a"))
        inside[mine].set()
        for _ in range(500):            # wait until the other session is in its turn too
            if inside[other].is_set():
                break
            await asyncio.sleep(0.01)
        else:
            raise AssertionError("the sessions did not overlap")
        yield fake_sdk.ResultMessage(result=f"done:{prompt}")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    runtime = SdkRuntime(model=MODEL)
    results: dict[str, list[TurnResult]] = {}
    failures: list[BaseException] = []

    def work(name: str) -> None:
        try:
            spec = make_spec(tmp_path, name=name, workdir=tmp_path / name)
            with runtime.session(spec) as live:
                results[name] = [live.send(f"{name}1"), live.send(f"{name}2")]
        except BaseException as exc:  # noqa: BLE001 - shown by the assert below
            failures.append(exc)

    threads = [threading.Thread(target=work, args=(name,)) for name in ("a", "b")]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=20)
    assert not failures and not any(thread.is_alive() for thread in threads)
    assert [r.text for r in results["a"]] == ["done:a1", "done:a2"]
    assert [r.text for r in results["b"]] == ["done:b1", "done:b2"]
    first, second = fake_sdk.ClaudeSDKClient.instances
    assert first.loop is not second.loop
    assert first.thread != second.thread
    assert first.loop.is_closed() and second.loop.is_closed()


def test_run_gated_works_with_the_sdk_runtime(fake_sdk, tmp_path):
    spec = make_spec(tmp_path)
    target = spec.workdir / "02_math.json"

    async def script(client, prompt):
        if "REFUSED" in prompt:
            target.write_text("{}", encoding="utf-8")
        yield fake_sdk.ResultMessage(result="ok", num_turns=3, total_cost_usd=0.1 * len(
            client.prompts))

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    record = run_gated(SdkRuntime(model=MODEL), spec, "write the file",
                       lambda: None if target.is_file() else "02_math.json does not exist")
    assert record.ok and record.attempts == 2
    assert record.turns == 6
    assert record.cost_usd == pytest.approx(0.2)


# --------------------------------------------------------------------- #
# ping                                                                   #
# --------------------------------------------------------------------- #

def test_ping_reports_ready(fake_sdk):
    async def script(client, prompt):
        yield fake_sdk.ResultMessage(result="READY")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    ok, text = SdkRuntime(model=MODEL).ping()
    assert (ok, text) == (True, "READY")
    client = fake_sdk.ClaudeSDKClient.instances[0]
    assert client.prompts == ["ping"]
    assert client.options.system_prompt == "Reply with the single word READY."
    assert client.options.tools == [] and client.options.allowed_tools == []
    assert client.options.mcp_servers == {}
    assert client.exited


def test_ping_reports_a_wrong_reply_an_error_and_a_missing_sdk(fake_sdk, monkeypatch):
    runtime = SdkRuntime(model=MODEL)
    ok, text = runtime.ping()               # the default script echoes the prompt
    assert ok is False and "unexpected reply" in text

    async def script(client, prompt):
        yield fake_sdk.ResultMessage(subtype="success", is_error=True,
                                     result="Invalid API key · Please run /login")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    ok, text = runtime.ping()
    assert ok is False and "Please run /login" in text

    fake_sdk.ClaudeSDKClient.connect_error = OSError("no CLI")
    ok, text = runtime.ping()
    assert ok is False and "could not open the agent session" in text

    monkeypatch.setitem(sys.modules, "claude_agent_sdk", None)
    ok, text = runtime.ping()
    assert ok is False and "pip install" in text


def test_ping_respects_its_timeout(fake_sdk):
    async def script(client, prompt):
        await asyncio.sleep(30)
        yield fake_sdk.ResultMessage(result="READY")

    fake_sdk.ClaudeSDKClient.script = staticmethod(script)
    started = time.perf_counter()
    ok, text = SdkRuntime(model=MODEL).ping(timeout=0.2)
    assert ok is False and "longer than 0.2 s" in text
    assert time.perf_counter() - started < 5.0


# --------------------------------------------------------------------- #
# the path hooks                                                         #
# --------------------------------------------------------------------- #

def run_hook(hook: Any, data: dict[str, Any], tool_use_id: str = "tu_1") -> dict[str, Any]:
    return asyncio.run(hook(data, tool_use_id, {"signal": None}))


def is_denied(output: dict[str, Any]) -> bool:
    specific = output.get("hookSpecificOutput") or {}
    if specific:
        assert specific["hookEventName"] == "PreToolUse"
        assert specific["permissionDecisionReason"]
    return specific.get("permissionDecision") == "deny"


@pytest.fixture
def hooks(fake_sdk, tmp_path):
    shared = tmp_path / "shared"
    shared.mkdir()
    spec = make_spec(tmp_path, read_roots=(shared,))
    spec.workdir.mkdir()
    events: list[tuple[str, dict[str, Any]]] = []
    built = build_hooks(spec, lambda event, **fields: events.append((event, fields)))
    pre = built["PreToolUse"][0].hooks[0]
    post = built["PostToolUse"][0].hooks[0]
    failed = built["PostToolUseFailure"][0].hooks[0]
    assert built["PreToolUse"][0].matcher is None
    return types.SimpleNamespace(spec=spec, pre=pre, post=post, failed=failed, events=events,
                                 shared=shared, outside=tmp_path / "elsewhere")


def call(name: str, **args: Any) -> dict[str, Any]:
    return {"hook_event_name": "PreToolUse", "tool_name": name, "tool_input": args,
            "tool_use_id": "tu_1"}


def test_reads_are_limited_to_the_work_folder_and_the_read_roots(hooks):
    work = hooks.spec.workdir
    assert not is_denied(run_hook(hooks.pre, call("Read", file_path=str(work / "a.json"))))
    assert not is_denied(run_hook(hooks.pre, call("Read", file_path="notes/a.md")))
    assert not is_denied(run_hook(hooks.pre, call("Read", file_path=str(hooks.shared / "s.pdf"))))
    assert is_denied(run_hook(hooks.pre, call("Read", file_path=str(hooks.outside / "x.txt"))))
    assert is_denied(run_hook(hooks.pre, call("Read", file_path="../elsewhere/x.txt")))
    assert is_denied(run_hook(hooks.pre, call("Read", file_path="~/.claude/.credentials.json")))
    assert is_denied(run_hook(hooks.pre, call("Grep", pattern="key", path=str(hooks.outside))))
    assert not is_denied(run_hook(hooks.pre, call("Grep", pattern="key")))
    assert not is_denied(run_hook(hooks.pre, call("Grep", pattern="key", path=".")))
    assert hooks.events[0][0] == "tool_denied"
    assert hooks.events[0][1]["tool"] == "Read"


def test_glob_patterns_cannot_leave_the_work_folder(hooks):
    work = hooks.spec.workdir
    assert not is_denied(run_hook(hooks.pre, call("Glob", pattern="**/*.py")))
    assert not is_denied(run_hook(hooks.pre, call("Glob", pattern="acts/*/frames/*.png")))
    assert not is_denied(run_hook(hooks.pre, call("Glob", pattern=f"{work.as_posix()}/**/*.py")))
    assert not is_denied(run_hook(hooks.pre, call("Glob", pattern="*.pdf", path=str(hooks.shared))))
    assert is_denied(run_hook(hooks.pre, call("Glob", pattern="/etc/**")))
    assert is_denied(run_hook(hooks.pre, call("Glob", pattern="../**/*.json")))
    assert is_denied(run_hook(hooks.pre, call("Glob", pattern="~/**")))
    assert is_denied(run_hook(hooks.pre, call("Glob", pattern="*.txt", path=str(hooks.outside))))
    assert is_denied(run_hook(hooks.pre, call("Glob", pattern=f"{hooks.outside.as_posix()}/*")))


def test_writes_need_a_listed_file(hooks):
    work = hooks.spec.workdir
    for tool in ("Write", "Edit", "MultiEdit"):
        assert not is_denied(run_hook(hooks.pre, call(tool, file_path=str(work / "film_numbers.py"))))
        assert not is_denied(run_hook(hooks.pre, call(tool, file_path="notes/plan.md")))
        assert is_denied(run_hook(hooks.pre, call(tool, file_path=str(work / "other.py"))))
        # A read root may be read, never written.
        assert is_denied(run_hook(hooks.pre, call(tool, file_path=str(hooks.shared / "s.pdf"))))
        assert is_denied(run_hook(hooks.pre, call(tool, file_path=str(hooks.outside / "n.py"))))
    assert is_denied(run_hook(hooks.pre, call("NotebookEdit", notebook_path="a.ipynb")))
    denied = run_hook(hooks.pre, call("Write", file_path="other.py"))
    reason = denied["hookSpecificOutput"]["permissionDecisionReason"]
    assert "02_math.json" in reason and "film_numbers.py" in reason


def test_a_spec_with_no_writable_file_refuses_every_write(fake_sdk, tmp_path):
    spec = make_spec(tmp_path, writable=())
    assert tool_denial(spec, "Write", {"file_path": "a.txt"}) is not None
    assert tool_denial(spec, "Read", {"file_path": "a.txt"}) is None


def test_web_tools_pass_only_when_the_spec_has_them(fake_sdk, tmp_path):
    plain = make_spec(tmp_path)
    web = make_spec(tmp_path, builtin=("Read", "Write", "WebSearch", "WebFetch"))
    for tool in ("WebSearch", "WebFetch"):
        assert tool_denial(plain, tool, {"query": "x"}) is not None
        assert tool_denial(web, tool, {"query": "x"}) is None
    # Other tools are left to the CLI's own permission rules.
    assert tool_denial(plain, "mcp__fable__render_draft", {}) is None


def test_a_guard_that_fails_refuses_the_call(hooks, monkeypatch):
    def broken(*_args: Any) -> None:
        raise ValueError("boom")

    monkeypatch.setattr(sdk_runtime, "tool_denial", broken)
    assert is_denied(run_hook(hooks.pre, call("Read", file_path="a.txt")))
    assert not is_denied(run_hook(hooks.pre, call("mcp__fable__echo")))


def test_tool_hooks_emit_trace_events(hooks):
    data = call("Read", file_path="a.json")
    assert run_hook(hooks.pre, data) == {}
    done = {**data, "hook_event_name": "PostToolUse",
            "tool_response": {"type": "image", "file": {"base64": "A" * 5000}}}
    assert run_hook(hooks.post, done) == {}
    event, fields = hooks.events[-1]
    assert event == "tool"
    assert fields["tool"] == "Read" and fields["args"] == {"file_path": "a.json"}
    assert isinstance(fields["seconds"], float) and fields["seconds"] >= 0
    assert fields["response"] == {"type": "image", "data": "<omitted>"}

    failure = {**call("mcp__fable__render_draft"), "hook_event_name": "PostToolUseFailure",
               "error": "the render failed", "duration_ms": 1500}
    assert run_hook(hooks.failed, failure, "tu_2") == {}
    event, fields = hooks.events[-1]
    assert event == "tool_failed"
    assert fields["tool"] == "mcp__fable__render_draft"
    assert fields["error"] == "the render failed" and fields["seconds"] == 1.5


# --------------------------------------------------------------------- #
# pipeline tools                                                         #
# --------------------------------------------------------------------- #

def test_a_tool_handler_runs_in_a_worker_thread(fake_sdk):
    calls: list = []
    result = asyncio.run(wrap_tool(echo_tool(calls))({"word": "hi"}))
    assert result == {"content": [{"type": "text", "text": "got hi"}]}
    assert calls[0][1] == {"word": "hi"}
    assert calls[0][0] != threading.get_ident()


def test_a_tool_error_becomes_text(fake_sdk):
    def handler(args: dict[str, Any]) -> str:
        raise ValueError("no draft yet")

    result = asyncio.run(wrap_tool(ToolDef("render", "d", {}, handler))({}))
    assert result["content"][0]["text"] == "tool error: ValueError: no draft yet"
    assert result["is_error"] is True


def test_a_blocking_tool_does_not_block_the_loop(fake_sdk):
    def handler(args: dict[str, Any]) -> str:
        time.sleep(0.3)
        return "done"

    async def both() -> tuple[dict, int]:
        ticks = 0
        task = asyncio.ensure_future(wrap_tool(ToolDef("slow", "d", {}, handler))({}))
        while not task.done():
            await asyncio.sleep(0.02)
            ticks += 1
        return task.result(), ticks

    result, ticks = asyncio.run(both())
    assert result["content"][0]["text"] == "done" and ticks >= 5


def test_the_tool_server_gets_json_schemas(fake_sdk):
    bare = ToolDef("bare", "no arguments", {}, lambda args: "x")
    server = build_tool_server((echo_tool(), bare))
    assert server["name"] == "fable"
    by_name = {t.name: t for t in server["tools"]}
    assert by_name["echo"].input_schema["properties"] == {"word": {"type": "string"}}
    # The SDK treats a dict without "type" and "properties" as a name -> type map.
    assert by_name["bare"].input_schema == {"type": "object", "properties": {}}
    assert by_name["echo"].description == "Say a word back."


# --------------------------------------------------------------------- #
# trace                                                                  #
# --------------------------------------------------------------------- #

def test_turns_are_traced(fake_sdk, tmp_path, monkeypatch):
    monkeypatch.setenv("FABLE_TEST_TOKEN", "abcdefghijklmnopqrstuvwxyz012345")
    run_dir = tmp_path / "run"
    trace = TraceWriter(run_dir / "trace" / "events.jsonl", run_id="r1")
    runtime = SdkRuntime(model=MODEL, trace=trace)
    with runtime.session(make_spec(tmp_path)) as live:
        live.send("hello " + "x" * 6000)
    events = read_events(run_dir)
    names = [e["event"] for e in events]
    assert names == ["session_start", "turn_start", "turn_end", "session_end"]
    assert all(e["agent"] == "math-director" and e["run_id"] == "r1" for e in events)
    start, end = events[1], events[2]
    assert start["message"].startswith("hello xxx") and len(start["message"]) < 4100
    assert end["turns"] == 1 and end["cost_usd"] == pytest.approx(0.25)
    assert end["usage"] == {"input_tokens": 10, "output_tokens": 5}
    assert end["text"].startswith("echo:hello") and end["error"] is None
    assert end["seconds"] >= 0


def test_a_trace_that_fails_does_not_stop_the_agent(fake_sdk, tmp_path):
    class Broken:
        def emit(self, agent: str, event: str, **fields: Any) -> None:
            raise OSError("disk full")

    with SdkRuntime(model=MODEL, trace=Broken()).session(make_spec(tmp_path)) as live:
        assert live.send("go").text == "echo:go"


# --------------------------------------------------------------------- #
# the real SDK package (no CLI, no login)                                #
# --------------------------------------------------------------------- #

def _real_sdk():
    return pytest.importorskip(
        "claude_agent_sdk", reason="the claude-agent-sdk package is not installed")


def test_options_fit_the_installed_sdk(tmp_path):
    sdk = _real_sdk()
    spec = make_spec(tmp_path, tools=(echo_tool(),), effort="high")
    runtime = SdkRuntime(model=MODEL, config_dir=str(tmp_path / "login"))
    options = runtime._options(spec, lambda line: None)
    assert isinstance(options, sdk.ClaudeAgentOptions)
    names = {f.name for f in dataclasses.fields(sdk.ClaudeAgentOptions)}
    # Every option that the runtime relies on exists in this SDK.
    assert {"system_prompt", "model", "fallback_model", "cwd", "tools", "allowed_tools",
            "permission_mode", "setting_sources", "strict_mcp_config", "max_turns",
            "mcp_servers", "hooks", "env"} <= names
    assert options.tools == ["Read", "Write", "Edit"]
    assert options.allowed_tools == ["Read", "Write", "Edit", "mcp__fable__echo"]
    assert options.permission_mode == "dontAsk" and options.setting_sources == []
    assert options.mcp_servers["fable"]["type"] == "sdk"
    assert isinstance(options.hooks["PreToolUse"][0], sdk.HookMatcher)
    assert options.env == {"CLAUDE_CONFIG_DIR": str(tmp_path / "login")}
    if "effort" in names:
        assert options.effort == "high"


class _CliDouble:
    """A transport that plays the ``claude`` CLI for the real SDK client.

    It answers the SDK's ``initialize`` request. For each user message it does
    what the CLI does around one tool call: a PreToolUse hook for a ``Read``
    outside the work folder, then the MCP handshake and one call of the
    pipeline tool ``echo`` with its hooks, then the result message.
    """

    def __init__(self, outside: str, *, hang: bool = False):
        self.outside = outside
        self.hang = hang
        self.queue: asyncio.Queue[dict[str, Any] | None] = asyncio.Queue()
        self.waiting: dict[str, asyncio.Future] = {}
        self.hook_ids: dict[str, str] = {}
        self.seen: dict[str, Any] = {}
        self.tasks: list[asyncio.Task] = []
        self.closed = False
        self.turn = 0
        self.counter = 0

    async def connect(self) -> None:
        self.seen["connect_task"] = asyncio.current_task()

    def is_ready(self) -> bool:
        return not self.closed

    async def end_input(self) -> None:
        return None

    async def close(self) -> None:
        self.closed = True
        for task in self.tasks:
            task.cancel()
        self.queue.put_nowait(None)

    async def read_messages(self):
        while True:
            item = await self.queue.get()
            if item is None:
                return
            yield item

    async def write(self, data: str) -> None:
        for line in data.splitlines():
            if not line.strip():
                continue
            message = json.loads(line)
            kind = message.get("type")
            if kind == "control_request":
                request = message["request"]
                if request.get("subtype") == "initialize":
                    for event, matchers in (request.get("hooks") or {}).items():
                        self.hook_ids[event] = matchers[0]["hookCallbackIds"][0]
                self.queue.put_nowait({"type": "control_response", "response": {
                    "subtype": "success", "request_id": message["request_id"], "response": {}}})
            elif kind == "control_response":
                response = message["response"]
                future = self.waiting.pop(response["request_id"], None)
                if future is not None and not future.done():
                    future.set_result(response)
            elif kind == "user":
                self.tasks.append(asyncio.ensure_future(self._turn(message)))

    async def _ask(self, request: dict[str, Any]) -> dict[str, Any]:
        self.counter += 1
        request_id = f"cli_{self.counter}"
        future = asyncio.get_running_loop().create_future()
        self.waiting[request_id] = future
        self.queue.put_nowait({"type": "control_request", "request_id": request_id,
                               "request": request})
        response = await asyncio.wait_for(future, 10)
        assert response["subtype"] == "success", response
        return response.get("response") or {}

    async def _hook(self, event: str, data: dict[str, Any], tool_use_id: str) -> dict[str, Any]:
        return await self._ask({"subtype": "hook_callback", "callback_id": self.hook_ids[event],
                                "input": {"hook_event_name": event, "session_id": "s",
                                          "transcript_path": "", "cwd": "", **data},
                                "tool_use_id": tool_use_id})

    async def _mcp(self, method: str, params: dict[str, Any] | None = None,
                   *, notify: bool = False) -> dict[str, Any]:
        self.counter += 1
        message: dict[str, Any] = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        if not notify:
            message["id"] = self.counter
        answer = await self._ask({"subtype": "mcp_message", "server_name": "fable",
                                  "message": message})
        return answer.get("mcp_response") or {}

    async def _turn(self, message: dict[str, Any]) -> None:
        self.turn += 1
        prompt = message["message"]["content"]
        if self.hang:
            await asyncio.sleep(60)
        denied = await self._hook("PreToolUse", {
            "tool_name": "Read", "tool_input": {"file_path": self.outside},
            "tool_use_id": "tu_read"}, "tu_read")
        self.seen["denied"] = denied
        if self.turn == 1:
            await self._mcp("initialize", {
                "protocolVersion": "2025-06-18", "capabilities": {},
                "clientInfo": {"name": "cli-double", "version": "0"}})
            await self._mcp("notifications/initialized", notify=True)
            self.seen["tools"] = await self._mcp("tools/list", {})
        tool_call = {"tool_name": "mcp__fable__echo", "tool_input": {"word": prompt},
                     "tool_use_id": f"tu_{self.turn}"}
        self.seen["allowed"] = await self._hook("PreToolUse", tool_call, tool_call["tool_use_id"])
        called = await self._mcp("tools/call", {"name": "echo", "arguments": {"word": prompt}})
        text = called["result"]["content"][0]["text"]
        await self._hook("PostToolUse", {**tool_call, "tool_response": called["result"]},
                         tool_call["tool_use_id"])
        self.queue.put_nowait({
            "type": "assistant", "session_id": "s", "parent_tool_use_id": None,
            "message": {"id": f"m{self.turn}", "role": "assistant", "model": MODEL,
                        "content": [{"type": "text", "text": text}]}})
        self.queue.put_nowait({
            "type": "result", "subtype": "success", "duration_ms": 5, "duration_api_ms": 4,
            "is_error": False, "num_turns": 2, "session_id": "s",
            "total_cost_usd": 0.5 * self.turn, "result": text,
            "usage": {"input_tokens": 7, "output_tokens": 3}})


def _with_cli_double(monkeypatch, sdk, double: _CliDouble) -> None:
    real = sdk.ClaudeSDKClient
    monkeypatch.setattr(sdk, "ClaudeSDKClient",
                        lambda options=None: real(options, transport=double))


def test_a_session_on_the_real_sdk_client_with_a_cli_double(tmp_path, monkeypatch):
    sdk = _real_sdk()
    calls: list = []
    spec = make_spec(tmp_path, tools=(echo_tool(calls),))
    double = _CliDouble(str(tmp_path / "elsewhere" / "secret.txt"))
    _with_cli_double(monkeypatch, sdk, double)
    run_dir = tmp_path / "run"
    runtime = SdkRuntime(model=MODEL, trace=TraceWriter(run_dir / "trace" / "events.jsonl"))
    with runtime.session(spec) as live:
        first = live.send("alpha")
        second = live.send("beta")
    assert first.error is None and second.error is None
    assert (first.text, second.text) == ("got alpha", "got beta")
    assert (first.turns, second.turns) == (2, 2)
    assert first.cost_usd == pytest.approx(0.5) and second.cost_usd == pytest.approx(0.5)
    assert first.usage == {"input_tokens": 7, "output_tokens": 3}
    assert double.closed
    # The path hook refused the Read outside the work folder, through the real SDK.
    assert double.seen["denied"]["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert "hookSpecificOutput" not in double.seen["allowed"]
    listed = double.seen["tools"]["result"]["tools"]
    assert [t["name"] for t in listed] == ["echo"]
    assert listed[0]["inputSchema"]["properties"] == {"word": {"type": "string"}}
    # The handler ran in a worker thread, not in the thread of the session's loop.
    assert [c[1] for c in calls] == [{"word": "alpha"}, {"word": "beta"}]
    assert all(c[0] != threading.get_ident() for c in calls)
    events = [e["event"] for e in read_events(run_dir)]
    assert events == ["session_start",
                      "turn_start", "tool_denied", "tool", "turn_end",
                      "turn_start", "tool_denied", "tool", "turn_end",
                      "session_end"]


def test_a_timeout_on_the_real_sdk_client_closes_the_transport(tmp_path, monkeypatch):
    sdk = _real_sdk()
    double = _CliDouble(str(tmp_path / "x"), hang=True)
    _with_cli_double(monkeypatch, sdk, double)
    started = time.perf_counter()
    with SdkRuntime(model=MODEL).session(make_spec(tmp_path, timeout=0.3)) as live:
        result = live.send("slow")
        assert double.closed, "the transport must be closed at once after a timeout"
        again = live.send("more")
    assert "longer than 0.3 s" in (result.error or "")
    assert again.error == result.error
    assert time.perf_counter() - started < 10.0
