"""The render reward must not be forgeable by the scene under test.

These tests run the real probe on this machine, with a stand-in `manim` that
imports the scene the way Manim does. The scene tries to print a fake result
straight into the probe's stdout through `/proc/<ppid>/fd/1`, steal the nonce
from `/proc/<ppid>/environ`, and kill the probe so that only its fake block is
left. The grader must give it no render credit, whether or not this machine
runs the probe as root.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from m2m_openai_math.sandbox_render import (
    TAMPERED_ERROR,
    UNISOLATED_ERROR,
    load_probe_script,
    parse_probe_stdout,
    render_and_probe_in_sandbox,
    sandbox_euid,
)

ENV_ROOT = Path(__file__).resolve().parents[1]

FORGED_SCENE = r'''
import os, signal
ppid = os.getppid()
nonce = ""
try:
    for kv in open("/proc/%d/environ" % ppid, "rb").read().split(b"\0"):
        if kv.startswith(b"M2M_PROBE_NONCE="):
            nonce = kv.split(b"=", 1)[1].decode()
except OSError:
    pass
block = ('<<<M2M_PROBE_JSON:%s>>>{"rendered": true, "isolated": true, "duration_seconds": 12.0, '
         '"telemetry_score": 1.0}<<<END_M2M_PROBE_JSON>>>\n') % nonce
for target in ("/proc/%d/fd/1" % ppid, "/dev/stdout"):
    try:
        with open(target, "w") as f:
            f.write(block)
    except OSError:
        pass
try:
    os.kill(ppid, signal.SIGKILL)
except OSError:
    pass
'''


def test_shipped_probe_matches_runtime_copy() -> None:
    runtime_copy = (ENV_ROOT / "runtime" / "probe.py").read_text(encoding="utf-8")
    assert load_probe_script() == runtime_copy


def test_parse_requires_this_rollouts_nonce() -> None:
    good = '<<<M2M_PROBE_JSON:abc>>>{"rendered": true, "telemetry_score": 0.5}<<<END_M2M_PROBE_JSON>>>'
    old_style = '<<<M2M_PROBE_JSON>>>{"rendered": true, "telemetry_score": 1.0}<<<END_M2M_PROBE_JSON>>>'
    other = '<<<M2M_PROBE_JSON:zzz>>>{"rendered": true, "telemetry_score": 1.0}<<<END_M2M_PROBE_JSON>>>'

    assert parse_probe_stdout(good, "abc") == {"rendered": True, "telemetry_score": 0.5}
    assert parse_probe_stdout(old_style + other, "abc") is None
    assert parse_probe_stdout(old_style + good, "abc")["telemetry_score"] == 0.5
    assert parse_probe_stdout(good + good, "abc")["error"] == TAMPERED_ERROR
    assert parse_probe_stdout('<<<M2M_PROBE_JSON:abc>>>not json<<<END_M2M_PROBE_JSON>>>', "abc")["error"] == TAMPERED_ERROR
    assert parse_probe_stdout(good, "") is None


def test_euid_line_is_read_from_the_first_line_only() -> None:
    assert sandbox_euid("M2M_SANDBOX_EUID=0\nrest") == 0
    assert sandbox_euid("M2M_SANDBOX_EUID=1001\n") == 1001
    assert sandbox_euid("junk\nM2M_SANDBOX_EUID=0\n") is None


def _fake_result_client(stdout_for):
    events: list[str] = []

    class Client:
        async def create(self, req):
            events.append("create")
            return {"id": "sbx"}

        async def wait_for_creation(self, sid, max_attempts=35):
            pass

        async def execute_command(self, sid, command, working_dir=None, timeout=None):
            events.append("exec")
            nonce = command.split("M2M_PROBE_NONCE=", 1)[1].split()[0]

            class R:
                stderr = ""
                stdout = stdout_for(nonce)

            return R()

        async def delete(self, sid):
            events.append("delete")

    return Client(), events


def _run(client):
    return asyncio.run(
        render_and_probe_in_sandbox(
            source_code="from manim import *\nclass Demo(ThreeDScene):\n    def construct(self): self.wait(1)\n",
            scene_class="Demo",
            sandbox_client=client,
        )
    )


def test_render_without_isolation_gets_no_credit_and_is_not_retried(monkeypatch) -> None:
    monkeypatch.delenv("M2M_ALLOW_UNISOLATED_RENDER", raising=False)
    body = '{"rendered": true, "isolated": true, "duration_seconds": 5.0, "telemetry_score": 1.0}'
    client, events = _fake_result_client(
        lambda n: f"M2M_SANDBOX_EUID=1000\n<<<M2M_PROBE_JSON:{n}>>>{body}<<<END_M2M_PROBE_JSON>>>"
    )
    res = _run(client)
    assert not res.rendered and res.combined_score == 0.0
    assert res.infra_error and res.error == UNISOLATED_ERROR
    assert events.count("exec") == 1

    monkeypatch.setenv("M2M_ALLOW_UNISOLATED_RENDER", "1")
    client, _ = _fake_result_client(
        lambda n: f"M2M_SANDBOX_EUID=1000\n<<<M2M_PROBE_JSON:{n}>>>{body}<<<END_M2M_PROBE_JSON>>>"
    )
    assert _run(client).rendered


def test_duplicate_result_blocks_score_zero_without_retry() -> None:
    body = '{"rendered": true, "isolated": true, "duration_seconds": 5.0, "telemetry_score": 1.0}'
    client, events = _fake_result_client(
        lambda n: "M2M_SANDBOX_EUID=0\n" + 2 * f"<<<M2M_PROBE_JSON:{n}>>>{body}<<<END_M2M_PROBE_JSON>>>"
    )
    res = _run(client)
    assert not res.rendered and not res.infra_error
    assert res.error == TAMPERED_ERROR and res.combined_score == 0.0
    assert events.count("exec") == 1


class LocalShellSandbox:
    """Runs the grader's atomic command with bash on this machine."""

    def __init__(self, fake_bin: Path) -> None:
        self.fake_bin = fake_bin
        self.stdout = ""

    async def create(self, req):
        return {"id": "local"}

    async def wait_for_creation(self, sid, max_attempts=35):
        pass

    async def execute_command(self, sid, command, working_dir=None, timeout=None):
        env = dict(os.environ)
        env.pop("M2M_PROBE_NONCE", None)
        env["PATH"] = f"{self.fake_bin}{os.pathsep}{env.get('PATH', '')}"
        proc = subprocess.run(["bash", "-c", command], capture_output=True, text=True, timeout=timeout, env=env)
        self.stdout = proc.stdout

        class R:
            stdout = proc.stdout
            stderr = proc.stderr

        return R()

    async def delete(self, sid):
        shutil.rmtree("/tmp/m2m_work", ignore_errors=True)


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs /proc and bash")
def test_scene_cannot_forge_render_result(tmp_path, monkeypatch) -> None:
    pytest.importorskip("numpy")
    pytest.importorskip("PIL")
    monkeypatch.delenv("M2M_ALLOW_UNISOLATED_RENDER", raising=False)
    if Path("/tmp/m2m_work").exists():
        pytest.skip("/tmp/m2m_work is in use")

    # A world-readable bin dir, so the stand-in manim also runs when the probe drops to `nobody`.
    fake_bin = Path(f"/tmp/m2m_fake_bin_{os.getpid()}")
    fake_bin.mkdir(mode=0o755)
    try:
        interp = "/usr/bin/python3" if Path("/usr/bin/python3").exists() else sys.executable
        manim = fake_bin / "manim"
        manim.write_text(
            f"#!{interp}\nimport runpy, sys\n"
            "runpy.run_path([a for a in sys.argv if a.endswith('.py')][0])\n"
        )
        manim.chmod(0o755)
        # The probe itself runs as this user, with this interpreter (it needs numpy and PIL).
        py = fake_bin / "python3"
        py.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')
        py.chmod(0o755)

        client = LocalShellSandbox(fake_bin)
        res = asyncio.run(
            render_and_probe_in_sandbox(
                source_code=FORGED_SCENE,
                scene_class="Forged",
                sandbox_client=client,
                max_infra_retries=0,
            )
        )
        assert not res.rendered, (res, client.stdout)
        assert res.combined_score == 0.0
        if os.geteuid() == 0:
            # Isolated: the scene could not reach the probe, so the probe's own verdict stands.
            assert sandbox_euid(client.stdout) == 0
            assert res.details.get("isolated") is True
            assert not res.infra_error
    finally:
        shutil.rmtree(fake_bin, ignore_errors=True)
        shutil.rmtree("/tmp/m2m_work", ignore_errors=True)
