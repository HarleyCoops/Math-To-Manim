"""Codex SDK sessions for independent planners, act coders and audits."""
import json
import os
from pathlib import Path
import subprocess

from astra.models import MODEL
from astra.environment import clean_environment
from astra.runtime import runtime_directory

BRIDGE = Path(__file__).with_name("bridge.mjs")


class InitialModelUnavailable(RuntimeError):
    """Codex rejected the selected model before the first production brief."""


def film_servers(agent):
    """Disable user-configured MCP servers for film authors, apart from our act tools."""
    try:
        import tomllib
    except ImportError:  # Python 3.10
        import tomli as tomllib
    home = Path(os.environ.get("CODEX_HOME", Path.home()/".codex"))
    config = home/"config.toml"
    servers = {}
    if config.is_file():
        with config.open("rb") as stream:
            servers = {name: {"enabled": False} for name in tomllib.load(stream).get("mcp_servers", {})}
    if agent is not None:
        servers["astra_film"] = dict(enabled=True, **agent.server_config())
    return servers


class CodexSDK:
    def call(self, prompt, *, cwd, output, schema, images=(), effort="high", search=False,
             evidence_paths=None, model=MODEL, plain_text=False, agent=None):
        output = Path(output).resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        trace = output.with_suffix(".trace.jsonl")
        output_schema = schema.model_json_schema()
        if evidence_paths is not None:
            output_schema['properties']['evidence']['items']['enum'] = evidence_paths
        payload = dict(model=model, prompt=prompt, cwd=str(Path(cwd).resolve()), output=str(output),
                       trace=str(trace), schema=output_schema,
                       images=[str(Path(p).resolve()) for p in images], effort=effort,
                       sandbox="read-only", search=search, timeoutMs=1800000,
                       runtime=str(runtime_directory()))
        if plain_text:
            # Keep the wire contract identical to the six Mythos planners. Wrap
            # the returned text locally, leaving structured reviewers unchanged.
            payload.update(schema=None, filmServers=film_servers(agent),
                           threadId=agent.thread_id if agent else None)
        output.with_suffix(".prompt.txt").write_text(prompt, encoding="utf-8")
        result = subprocess.run(["node", str(BRIDGE)], input=json.dumps(payload),
                                text=True, encoding="utf-8", capture_output=True,
                                env=clean_environment(), timeout=1830)
        if result.returncode:
            message = f"Codex SDK failed: {result.stderr[-3000:]}"
            if (output.name == "001-brief-candidate.json" or output.name.startswith("01_intent-")) and "model_not_in_accessible_catalog" in result.stderr:
                raise InitialModelUnavailable(message)
            raise RuntimeError(message)
        if not output.is_file():
            raise RuntimeError("Codex SDK produced no structured result")
        output.with_suffix(".session.json").write_text(result.stdout, encoding="utf-8")
        if agent is not None:
            agent.thread_id = json.loads(result.stdout)["thread_id"]
        return schema.model_validate_json(output.read_text(encoding="utf-8"))
