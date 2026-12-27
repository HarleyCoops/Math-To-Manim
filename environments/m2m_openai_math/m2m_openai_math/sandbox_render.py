"""Gated single-sandbox Manim renderer & frame-level visual telemetry probe (v0.3.0).

Runs inside ONE ephemeral Prime Sandbox VM (`prime/harleycooper/m2m-manim:v0.19.0`)
per syntactically valid rollout using ONE atomic `execute_command`:
  1. Writes `/tmp/m2m_work/scene.py` and the probe (`render_probe.py`) from base64
  2. Renders `manim -ql --fps 12 -r 640,360 --format mp4`, as an unprivileged
     user when the sandbox runs as root
  3. Probes MP4 duration via `ffprobe`
  4. Samples 3 keyframes (20%, 50%, 85%) via `ffmpeg`
  5. Computes deterministic visual telemetry (non-blank ratio, margin safety,
     contrast, temporal motion across keyframes) and returns JSON on stdout,
     inside a marker that carries a per-rollout nonce.

The scene is untrusted code. A result counts only when exactly one marker block
with this rollout's nonce is found and the probe reports that Manim ran isolated.
`M2M_ALLOW_UNISOLATED_RENDER=1` accepts renders from a sandbox that does not run
as root. That turns the forgery protection off: a scene running as the same user
can read the nonce from the probe's environment and kill the probe.
"""

from __future__ import annotations

import asyncio
import base64
import json
import os
import re
import secrets
from dataclasses import dataclass, field
from importlib import resources
from typing import Any

DEFAULT_SANDBOX_IMAGE = "prime/harleycooper/m2m-manim:v0.19.0"

_PROBE_MARKER_PREFIX = "<<<M2M_PROBE_JSON"
_PROBE_MARKER_END = "<<<END_M2M_PROBE_JSON>>>"
_NONCE_ENV = "M2M_PROBE_NONCE"
_ALLOW_UNISOLATED_ENV = "M2M_ALLOW_UNISOLATED_RENDER"

TAMPERED_ERROR = "probe_output_tampered"
UNISOLATED_ERROR = "probe_not_isolated"


def load_probe_script() -> str:
    """Return the source of the in-sandbox probe shipped with this package."""
    return resources.files("m2m_openai_math").joinpath("render_probe.py").read_text(encoding="utf-8")


@dataclass
class SandboxRenderResult:
    attempted: bool
    rendered: bool
    duration_seconds: float = 0.0
    visual_telemetry_score: float = 0.0
    combined_score: float = 0.0
    infra_error: bool = False
    retryable: bool = True
    error: str = ""
    details: dict[str, Any] = field(default_factory=dict)
    isolated: bool = False


def parse_probe_stdout(stdout: str, nonce: str) -> dict[str, Any] | None:
    """Return the probe result for this rollout's nonce.

    Returns None when no block with the nonce is present (infra failure). Returns a
    `{"rendered": False, "error": "probe_output_tampered"}` result when more than one
    block carries the nonce, or the block is not valid JSON.
    """
    if not nonce:
        return None
    start = f"{_PROBE_MARKER_PREFIX}:{nonce}>>>"
    pattern = re.escape(start) + r"(.*?)" + re.escape(_PROBE_MARKER_END)
    blocks = re.findall(pattern, stdout or "", flags=re.DOTALL)
    if not blocks:
        return None
    if len(blocks) != 1:
        return {"rendered": False, "error": TAMPERED_ERROR}
    try:
        obj = json.loads(blocks[0])
    except json.JSONDecodeError:
        return {"rendered": False, "error": TAMPERED_ERROR}
    if not isinstance(obj, dict):
        return {"rendered": False, "error": TAMPERED_ERROR}
    return obj


def new_probe_nonce() -> str:
    return secrets.token_hex(16)


def _build_atomic_command(source_code: str, scene_class: str, probe_timeout: int, nonce: str) -> str:
    """Build ONE atomic shell command that writes `scene.py` and the probe, then runs the probe.

    The probe always comes from this package (not the copy baked in the image), so
    a grader fix takes effect without an image rebuild.
    """
    safe_cls = re.sub(r"[^A-Za-z0-9_]", "", scene_class) or "Scene"
    safe_nonce = re.sub(r"[^A-Za-z0-9]", "", nonce)
    src_b64 = base64.b64encode(source_code.encode("utf-8")).decode("ascii")
    probe_b64 = base64.b64encode(load_probe_script().encode("utf-8")).decode("ascii")
    return (
        # First line of stdout, printed before any untrusted code runs: the user the probe
        # runs as. Only a root probe can drop the scene to an unprivileged user.
        "printf 'M2M_SANDBOX_EUID=%s\\n' \"$(id -u)\" && "
        "mkdir -p /tmp/m2m_work/media /tmp/m2m_work/frames && "
        f"printf '%s' '{src_b64}' | base64 -d > /tmp/m2m_work/scene.py && "
        f"printf '%s' '{probe_b64}' | base64 -d > /tmp/m2m_work/m2m_probe.py && "
        "chmod 0644 /tmp/m2m_work/scene.py /tmp/m2m_work/m2m_probe.py && "
        f"{_NONCE_ENV}={safe_nonce} python3 /tmp/m2m_work/m2m_probe.py /tmp/m2m_work/scene.py {safe_cls} {probe_timeout}"
    )


def sandbox_euid(stdout: str) -> int | None:
    """Read the euid line that the command prints before the scene runs."""
    first = (stdout or "").lstrip("\n").split("\n", 1)[0].strip()
    m = re.fullmatch(r"M2M_SANDBOX_EUID=(\d+)", first)
    return int(m.group(1)) if m else None


def _allow_unisolated() -> bool:
    return os.environ.get(_ALLOW_UNISOLATED_ENV, "").strip().lower() in {"1", "true", "yes"}


async def _run_single_attempt(
    *,
    client: Any,
    req_cls: Any | None,
    source_code: str,
    scene_class: str,
    docker_image: str,
    timeout_seconds: int,
) -> SandboxRenderResult:
    sandbox_id: str | None = None
    try:
        if req_cls is not None:
            req = req_cls(
                name="m2m-openai-math-render",
                docker_image=docker_image,
                cpu_cores=2,
                memory_gb=4,
                disk_size_gb=15,
                timeout_minutes=5,
            )
            sb = await client.create(req)
        else:
            sb = await client.create({"name": "m2m-openai-math-render", "docker_image": docker_image})
        sandbox_id = str(getattr(sb, "id", None) or sb["id"])
        try:
            await client.wait_for_creation(sandbox_id, max_attempts=35)
        except TypeError:
            await client.wait_for_creation(sandbox_id)

        probe_timeout = max(30, int(timeout_seconds) - 10)
        nonce = new_probe_nonce()
        cmd = _build_atomic_command(source_code, scene_class, probe_timeout, nonce)
        res = await client.execute_command(
            sandbox_id,
            command=cmd,
            working_dir="/tmp/m2m_work",
            timeout=int(timeout_seconds) + 15,
        )
        stdout = str(getattr(res, "stdout", "") or "")
        stderr = str(getattr(res, "stderr", "") or "")
        parsed = parse_probe_stdout(stdout, nonce)
        if not parsed:
            return SandboxRenderResult(
                attempted=True,
                rendered=False,
                infra_error=True,
                error=f"probe_no_json:{(stderr or stdout)[-450:]}",
            )

        if parsed.get("error") == TAMPERED_ERROR:
            return SandboxRenderResult(
                attempted=True,
                rendered=False,
                combined_score=0.0,
                error=TAMPERED_ERROR,
                details=parsed,
            )

        isolated = sandbox_euid(stdout) == 0 and parsed.get("isolated") is True
        if parsed.get("rendered") and not isolated and not _allow_unisolated():
            # Without isolation the scene can forge the probe's output, so the result
            # cannot be trusted. Report it as a sandbox setup problem, not a render.
            return SandboxRenderResult(
                attempted=True,
                rendered=False,
                infra_error=True,
                retryable=False,
                error=UNISOLATED_ERROR,
                details=parsed,
            )

        if not parsed.get("rendered"):
            return SandboxRenderResult(
                attempted=True,
                rendered=False,
                combined_score=0.0,
                error=str(parsed.get("error", "manim_render_failed"))[:450],
                details=parsed,
            )

        tele = float(parsed.get("telemetry_score", 0.0))
        dur = float(parsed.get("duration_seconds", 0.0))
        # 60% credit for verified Manim MP4 render + 40% credit for 3-frame visual telemetry
        combined = round(0.60 + 0.40 * max(0.0, min(1.0, tele)), 4)
        return SandboxRenderResult(
            attempted=True,
            rendered=True,
            isolated=isolated,
            duration_seconds=dur,
            visual_telemetry_score=round(tele, 4),
            combined_score=combined,
            details=parsed,
        )
    except Exception as exc:  # noqa: BLE001
        return SandboxRenderResult(
            attempted=True,
            rendered=False,
            infra_error=True,
            error=f"sandbox_infra:{type(exc).__name__}:{exc}"[:450],
        )
    finally:
        if sandbox_id is not None:
            try:
                await client.delete(sandbox_id)
            except Exception:  # noqa: BLE001
                pass


async def render_and_probe_in_sandbox(
    *,
    source_code: str,
    scene_class: str,
    docker_image: str = DEFAULT_SANDBOX_IMAGE,
    timeout_seconds: int = 120,
    max_infra_retries: int = 1,
    sandbox_client: Any | None = None,
) -> SandboxRenderResult:
    """Execute Manim render + 3-frame visual telemetry inside ONE ephemeral Prime Sandbox."""
    client = sandbox_client
    owns_client = False
    if client is None:
        try:
            from prime_sandboxes import AsyncSandboxClient, CreateSandboxRequest  # type: ignore[import-not-found]
        except ImportError as exc:
            return SandboxRenderResult(
                attempted=False,
                rendered=False,
                infra_error=True,
                error=f"prime_sandboxes_unavailable:{exc}",
            )
        api_key = os.environ.get("PRIME_API_KEY", "").strip() or None
        client = AsyncSandboxClient(api_key=api_key)
        owns_client = True
    else:
        CreateSandboxRequest = None  # type: ignore[assignment]

    try:
        last_res: SandboxRenderResult | None = None
        for attempt in range(max(1, max_infra_retries + 1)):
            res = await _run_single_attempt(
                client=client,
                req_cls=CreateSandboxRequest,
                source_code=source_code,
                scene_class=scene_class,
                docker_image=docker_image,
                timeout_seconds=timeout_seconds,
            )
            last_res = res
            if not res.infra_error or not res.retryable or attempt >= max_infra_retries:
                return res
            await asyncio.sleep(2.0 * (attempt + 1))
        return last_res or SandboxRenderResult(attempted=True, rendered=False, infra_error=True, error="no_attempts")
    finally:
        if owns_client and hasattr(client, "aclose"):
            try:
                await client.aclose()
            except Exception:  # noqa: BLE001
                pass
