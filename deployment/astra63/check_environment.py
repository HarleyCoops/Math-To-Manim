"""Run Astra host checks with the Python interpreter used for production."""
import argparse
import asyncio
import json
import os
import platform
import secrets
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = "HarleyCoops/Math-To-Manim"
PIN = json.loads((ROOT / "src/astra/node/package.json").read_text())["dependencies"]["@openai/codex"]


def run(args, *, cwd=None, timeout=60, env=None):
    result = subprocess.run(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if result.returncode:
        # Do not echo credentials, MCP configuration, or user-supplied URLs.
        raise RuntimeError(f"{Path(args[0]).name} exited {result.returncode}")
    return result.stdout.strip()


def runtime():
    from astra.client import BRIDGE
    from astra.environment import clean_environment
    from astra.runtime import CODEX_VERSION, codex_command, runtime_directory

    if CODEX_VERSION != PIN:
        raise ValueError(f"Active Python package pins {CODEX_VERSION}, checkout requires {PIN}")
    folder = runtime_directory()
    version = run(codex_command("--version"), env=clean_environment())
    info = json.loads(run(["node", str(BRIDGE), "--check-runtime", str(folder)],
                          env=clean_environment()))
    if version != f"codex-cli {CODEX_VERSION}" or info["sdk_version"] != CODEX_VERSION:
        raise ValueError("CLI or SDK differs from the project pin")
    return f"{version}, SDK {info['sdk_version']}, {folder}"


def login():
    from astra.runtime import codex_command
    from astra.environment import clean_environment

    runtime()
    result = subprocess.run(codex_command("login", "status"), env=clean_environment(),
                            capture_output=True, text=True, timeout=30)
    if result.returncode or "chatgpt" not in (result.stdout + result.stderr).lower():
        raise RuntimeError("Run math-to-manim login in this environment")
    return "ChatGPT login recorded by the pinned CLI"


def benchmark():
    from astra.factory import task_request

    return task_request("openai_math.synthesis.f028").factory_task["title"]


async def project_mcp():
    from astra.environment import clean_environment
    from mcp import Client, StdioServerParameters

    params = StdioServerParameters(command=sys.executable, args=["-m", "astra.cli", "serve-mcp"],
                                   cwd=str(ROOT), env=clean_environment())
    async with Client(params, read_timeout_seconds=15) as client:
        tools = await client.list_tools()
        if "m2m_list_runs" not in {tool.name for tool in tools.tools}:
            raise ValueError("m2m_list_runs is missing")
        result = await client.call_tool("m2m_list_runs", {})
        if result.is_error or not isinstance(json.loads(result.content[0].text), list):
            raise ValueError("m2m_list_runs returned an invalid response")
        return f"{len(tools.tools)} tools discovered, m2m_list_runs succeeded"


def mcp_registration():
    from astra.environment import clean_environment
    from astra.runtime import codex_command

    data = json.loads(run(codex_command("mcp", "list", "--json"), cwd=ROOT, env=clean_environment()))
    enabled = {server["name"] for server in data if server.get("enabled")}
    if "math-to-manim-astra" not in enabled:
        raise RuntimeError("Project MCP absent from Codex registry; check project trust and interpreter")
    return f"Project server enabled among {len(enabled)} configured servers"


def render():
    scene = ROOT / "environments/m2m_openai_math/runtime/smoke_scene.py"
    with tempfile.TemporaryDirectory() as tmp:
        run([sys.executable, "-m", "manim", "-ql", "--media_dir", "media",
             str(scene), "M2MBuildSmokeScene"], cwd=tmp, timeout=180)
        movie, = Path(tmp).rglob("M2MBuildSmokeScene.mp4")
        data = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                               "-show_entries", "stream=width,height,duration", "-of", "json", str(movie)]))
        stream, = data["streams"]
        if float(stream["duration"]) <= 0:
            raise ValueError("rendered stream has no duration")
        return f"{stream['width']}x{stream['height']}, {stream['duration']}s, 3D scene with MathTex"


def live_model():
    from astra.client import CodexSDK
    from astra.models import MODEL, StrictModel

    runtime()
    if MODEL != "gpt-6.3-astra":
        raise ValueError(f"Unexpected default model {MODEL}")

    class Proof(StrictModel):
        proof: str

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        nonce = secrets.token_hex(16)
        (folder / "check-token.txt").write_text(nonce, encoding="ascii")
        output = folder / "check.json"
        try:
            result = CodexSDK().call(
                "Use the shell tool to read check-token.txt in the working directory. "
                "Return its contents in the proof field.", cwd=folder, output=output,
                schema=Proof, model=MODEL)
        except RuntimeError as exc:
            message = str(exc).lower()
            for detail in ("model_not_in_accessible_catalog", "failed to initialize",
                           "unable to locate codex cli binaries", "access is denied",
                           "unauthorized", "connection refused", "sandbox"):
                if detail in message:
                    raise RuntimeError(detail) from None
            raise RuntimeError("SDK call failed before returning a verified proof") from None
        events = [json.loads(line) for line in output.with_suffix(".trace.jsonl").read_text().splitlines()]
        shell_used = any(e.get("type") == "item.completed"
                         and e.get("item", {}).get("type") == "command_execution"
                         and e["item"].get("exit_code") == 0 for e in events)
        if result.proof.strip() != nonce or not shell_used:
            raise ValueError("Missing a successful shell event or matching file contents")
        return f"{MODEL} returned the matching nonce through a recorded shell call"


def github_access():
    login_name = run(["gh", "api", "user", "--jq", ".login"])
    push = run(["gh", "api", f"repos/{REPO}", "--jq", ".permissions.push"])
    if push.lower() != "true":
        raise RuntimeError("Authenticated GitHub user lacks reported push permission")
    return f"{login_name} has reported push permission on {REPO}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Check installed components without account configuration")
    parser.add_argument("--github", action="store_true", help="Check Git transport and authenticated GitHub CLI access")
    parser.add_argument("--live", action="store_true", help="Make one GPT-6.3 request through the production SDK")
    args = parser.parse_args()
    print(f"{platform.platform()} | {sys.executable}", flush=True)
    if args.offline and (args.github or args.live):
        parser.error("Use --offline separately from --github and --live")
    checks = [("Pinned CLI/SDK", runtime), ("Family 028", benchmark),
              ("Project MCP over stdio", lambda: run([sys.executable, __file__, "--probe-mcp"], timeout=40)),
              ("Manim/LaTeX/FFmpeg", render)]
    if not args.offline:
        checks.extend([("Pinned CLI login", login), ("Codex MCP registration", mcp_registration)])
    if args.github:
        checks.extend([("Git remote branch", lambda: run(["git", "ls-remote", "--exit-code",
                        f"https://github.com/{REPO}.git", "refs/heads/astra63-production"],
                        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"}).split()[0]),
                       ("GitHub CLI", github_access)])
    if args.live:
        checks.append(("GPT-6.3 shell tool call", live_model))
    failures = 0
    for name, check in checks:
        try:
            detail = check()
            print(f"PASS  {name}: {detail}", flush=True)
        except Exception as exc:
            print(f"FAIL  {name}: {type(exc).__name__}: {exc}", flush=True)
            failures += 1
    return int(bool(failures))


if __name__ == "__main__":
    if sys.argv[1:] == ["--probe-mcp"]:
        print(asyncio.run(asyncio.wait_for(project_mcp(), 25)))
    else:
        sys.exit(main())
