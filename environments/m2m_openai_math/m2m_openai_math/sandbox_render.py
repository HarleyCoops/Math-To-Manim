"""Gated single-sandbox Manim renderer & frame-level visual telemetry probe (v0.2.2).

Runs inside ONE ephemeral Prime Sandbox VM (`prime/harleycooper/m2m-manim:v0.19.0`)
per syntactically valid rollout using ONE atomic `execute_command` (zero file-upload
round-trips; `/opt/m2m/probe.py` is pre-baked inside the Prime VM image):
  1. Writes `/tmp/m2m_work/scene.py` from base64
  2. Renders `manim -ql --fps 12 -r 640,360 --format mp4`
  3. Probes MP4 duration via `ffprobe`
  4. Samples 3 keyframes (20%, 50%, 85%) via `ffmpeg`
  5. Computes deterministic visual telemetry (non-blank ratio, margin safety,
     contrast, temporal motion across keyframes) and returns JSON on stdout.
"""

from __future__ import annotations

import asyncio
import base64
import json
import os
import re
from dataclasses import dataclass, field
from typing import Any

DEFAULT_SANDBOX_IMAGE = "prime/harleycooper/m2m-manim:v0.19.0"

_PROBE_MARKER_START = "<<<M2M_PROBE_JSON>>>"
_PROBE_MARKER_END = "<<<END_M2M_PROBE_JSON>>>"

_FALLBACK_PROBE_SCRIPT = r'''
import json, pathlib, subprocess, sys
import numpy as np
from PIL import Image

START_MARK = "<<<M2M_PROBE_JSON>>>"
END_MARK = "<<<END_M2M_PROBE_JSON>>>"

def emit(obj):
    print(START_MARK + json.dumps(obj) + END_MARK, flush=True)

def main():
    scene_file = sys.argv[1]
    scene_class = sys.argv[2]
    timeout_s = int(sys.argv[3]) if len(sys.argv) > 3 else 110
    work_root = pathlib.Path(scene_file).resolve().parent
    media_dir = work_root / "media"
    frames_dir = work_root / "frames"
    media_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        "manim", "-ql", "--fps", "12", "-r", "640,360",
        "--format", "mp4", "--media_dir", str(media_dir),
        scene_file, scene_class,
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s, check=False)
    except subprocess.TimeoutExpired:
        emit({"rendered": False, "error": f"manim_timeout_{timeout_s}s"})
        return

    if proc.returncode != 0:
        tail = ((proc.stderr or "") + "\n" + (proc.stdout or "")).strip()[-900:]
        emit({"rendered": False, "returncode": proc.returncode, "error": tail})
        return

    mp4s = sorted(p for p in media_dir.rglob("*.mp4") if "partial_movie_files" not in p.parts)
    if not mp4s:
        emit({"rendered": False, "error": "no_mp4_produced"})
        return
    mp4 = mp4s[0]

    dur = 0.0
    try:
        fp = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(mp4)],
            capture_output=True, text=True, timeout=15, check=False,
        )
        if fp.returncode == 0:
            dur = float(json.loads(fp.stdout)["format"]["duration"])
    except Exception:
        dur = 0.0

    fracs = (0.20, 0.50, 0.85)
    arrays = []
    for idx, frac in enumerate(fracs):
        ts = max(0.05, dur * frac) if dur > 0.2 else 0.1 * (idx + 1)
        out_png = frames_dir / f"frame_{idx}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", str(mp4), "-frames:v", "1", str(out_png)],
            capture_output=True, text=True, timeout=15, check=False,
        )
        if out_png.is_file():
            img = Image.open(out_png).convert("RGB")
            arrays.append(np.asarray(img, dtype=np.float32))

    if not arrays:
        emit({"rendered": True, "duration_seconds": round(dur, 3), "telemetry_score": 0.2, "error": "no_frames"})
        return

    non_blank_scores, margin_scores, contrast_scores = [], [], []
    for arr in arrays:
        corners = np.stack([arr[2, 2], arr[2, -3], arr[-3, 2], arr[-3, -3]], axis=0)
        bg = np.median(corners, axis=0)
        diff = np.linalg.norm(arr - bg[None, None, :], axis=2)
        fg_mask = diff > 22.0
        fg_ratio = float(fg_mask.mean())
        non_blank_scores.append(1.0 if 0.015 <= fg_ratio <= 0.70 else (0.55 if fg_ratio > 0.004 else 0.0))

        h, w = fg_mask.shape
        mh, mw = max(2, int(h * 0.04)), max(2, int(w * 0.04))
        border = np.concatenate([fg_mask[:mh, :].ravel(), fg_mask[-mh:, :].ravel(), fg_mask[:, :mw].ravel(), fg_mask[:, -mw:].ravel()])
        margin_scores.append(max(0.0, min(1.0, 1.0 - (float(border.mean()) / 0.12))))
        contrast_scores.append(min(1.0, float(arr.mean(axis=2).std()) / 28.0))

    motion_score = 0.0
    if len(arrays) >= 2:
        diffs = [float(np.abs(arrays[i + 1] - arrays[i]).mean()) for i in range(len(arrays) - 1)]
        motion_score = min(1.0, (sum(diffs) / len(diffs)) / 3.0)

    non_blank = sum(non_blank_scores) / len(non_blank_scores)
    margin = sum(margin_scores) / len(margin_scores)
    contrast = sum(contrast_scores) / len(contrast_scores)
    duration_ok = 1.0 if 2.0 <= dur <= 45.0 else (0.6 if dur > 0.5 else 0.0)
    telemetry_score = round(0.30 * non_blank + 0.25 * margin + 0.20 * contrast + 0.15 * motion_score + 0.10 * duration_ok, 4)
    emit({
        "rendered": True,
        "duration_seconds": round(dur, 3),
        "frames_sampled": len(arrays),
        "non_blank": round(non_blank, 4),
        "margin_safety": round(margin, 4),
        "contrast": round(contrast, 4),
        "temporal_motion": round(motion_score, 4),
        "telemetry_score": telemetry_score,
    })

if __name__ == "__main__":
    main()
'''


@dataclass
class SandboxRenderResult:
    attempted: bool
    rendered: bool
    duration_seconds: float = 0.0
    visual_telemetry_score: float = 0.0
    combined_score: float = 0.0
    infra_error: bool = False
    error: str = ""
    details: dict[str, Any] = field(default_factory=dict)


def parse_probe_stdout(stdout: str) -> dict[str, Any] | None:
    pattern = re.escape(_PROBE_MARKER_START) + r"(.*?)" + re.escape(_PROBE_MARKER_END)
    m = re.search(pattern, stdout or "", flags=re.DOTALL)
    if not m:
        return None
    try:
        obj = json.loads(m.group(1))
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


def _build_atomic_command(source_code: str, scene_class: str, probe_timeout: int) -> str:
    """Build ONE atomic shell command that writes `scene.py` and runs baked `/opt/m2m/probe.py`."""
    safe_cls = re.sub(r"[^A-Za-z0-9_]", "", scene_class) or "Scene"
    src_b64 = base64.b64encode(source_code.encode("utf-8")).decode("ascii")
    probe_b64 = base64.b64encode(_FALLBACK_PROBE_SCRIPT.encode("utf-8")).decode("ascii")
    return (
        "mkdir -p /tmp/m2m_work/media /tmp/m2m_work/frames && "
        f"printf '%s' '{src_b64}' | base64 -d > /tmp/m2m_work/scene.py && "
        f"if [ -f /opt/m2m/probe.py ]; then PROBE=/opt/m2m/probe.py; "
        f"else printf '%s' '{probe_b64}' | base64 -d > /tmp/m2m_work/probe.py && PROBE=/tmp/m2m_work/probe.py; fi && "
        f"python3 \"$PROBE\" /tmp/m2m_work/scene.py {safe_cls} {probe_timeout}"
    )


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
        cmd = _build_atomic_command(source_code, scene_class, probe_timeout)
        res = await client.execute_command(
            sandbox_id,
            command=cmd,
            working_dir="/tmp/m2m_work",
            timeout=int(timeout_seconds) + 15,
        )
        stdout = str(getattr(res, "stdout", "") or "")
        stderr = str(getattr(res, "stderr", "") or "")
        parsed = parse_probe_stdout(stdout)
        if not parsed:
            return SandboxRenderResult(
                attempted=True,
                rendered=False,
                infra_error=True,
                error=f"probe_no_json:{(stderr or stdout)[-450:]}",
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
            if not res.infra_error or attempt >= max_infra_retries:
                return res
            await asyncio.sleep(2.0 * (attempt + 1))
        return last_res or SandboxRenderResult(attempted=True, rendered=False, infra_error=True, error="no_attempts")
    finally:
        if owns_client and hasattr(client, "aclose"):
            try:
                await client.aclose()
            except Exception:  # noqa: BLE001
                pass
