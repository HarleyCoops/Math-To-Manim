"""In-sandbox Manim Community v0.19.0 render & 3-keyframe visual telemetry probe.

The grader sends this file into the sandbox with every rollout, so a change here
takes effect without rebuilding the `m2m-manim` image. A copy is also baked at
`/opt/m2m/probe.py` for the image build check.

Anti-forgery rules (the scene under test is untrusted code):
  * The result block carries a per-rollout nonce read from `M2M_PROBE_NONCE`.
    The nonce is removed from the environment before Manim starts.
  * When the probe runs as root, Manim runs as an unprivileged user, so the
    scene cannot open the probe's stdout through `/proc/<pid>/fd/1` or read the
    nonce from `/proc/<pid>/environ`. The result reports `isolated`.
  * Marker text in Manim's own output is removed before it is quoted in an error.
  * Only a regular MP4 file named for the scene class counts.

Keep this file byte-identical to `m2m_openai_math/render_probe.py` (a test checks it).
"""

from __future__ import annotations

import json
import os
import pathlib
import pwd
import subprocess
import sys

import numpy as np
from PIL import Image

MARKER_PREFIX = "<<<M2M_PROBE_JSON"
END_MARK = "<<<END_M2M_PROBE_JSON>>>"
NONCE_ENV = "M2M_PROBE_NONCE"


def _start_mark(nonce: str) -> str:
    return f"{MARKER_PREFIX}:{nonce}>>>"


def _scrub(text: str) -> str:
    return (text or "").replace("<<<", "< < <").replace(">>>", "> > >")


def _unprivileged_ids() -> tuple[int, int] | None:
    """Return (uid, gid) of an unprivileged account when the probe runs as root."""
    if not hasattr(os, "geteuid") or os.geteuid() != 0:
        return None
    try:
        pw = pwd.getpwnam("nobody")
        return pw.pw_uid, pw.pw_gid
    except KeyError:
        return 65534, 65534


def main() -> None:
    nonce = os.environ.pop(NONCE_ENV, "")
    start_mark = _start_mark(nonce)

    def emit(obj: dict) -> None:
        print(start_mark + json.dumps(obj) + END_MARK, flush=True)

    if len(sys.argv) < 3:
        emit({"rendered": False, "error": "usage: probe.py <scene.py> <SceneClass> [timeout_s]"})
        return

    scene_file = sys.argv[1]
    scene_class = sys.argv[2]
    timeout_s = int(sys.argv[3]) if len(sys.argv) > 3 else 110
    work_root = pathlib.Path(scene_file).resolve().parent
    media_dir = work_root / "media"
    frames_dir = work_root / "frames"
    home_dir = work_root / "home"
    for d in (media_dir, frames_dir, home_dir):
        d.mkdir(parents=True, exist_ok=True)

    ids = _unprivileged_ids()
    isolated = ids is not None
    child_env = {k: v for k, v in os.environ.items() if k != NONCE_ENV}
    run_kwargs: dict = {}
    if ids is not None:
        uid, gid = ids
        for d in (media_dir, home_dir):
            for p in [d, *d.rglob("*")]:
                os.chown(p, uid, gid, follow_symlinks=False)
        child_env["HOME"] = str(home_dir)
        run_kwargs = {"user": uid, "group": gid, "extra_groups": []}

    cmd = [
        "manim",
        "-ql",
        "--fps",
        "12",
        "-r",
        "640,360",
        "--format",
        "mp4",
        "--media_dir",
        str(media_dir),
        scene_file,
        scene_class,
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
            env=child_env,
            stdin=subprocess.DEVNULL,
            **run_kwargs,
        )
    except subprocess.TimeoutExpired:
        emit({"rendered": False, "isolated": isolated, "error": f"manim_timeout_{timeout_s}s"})
        return

    if proc.returncode != 0:
        tail = _scrub(((proc.stderr or "") + "\n" + (proc.stdout or "")).strip()[-900:])
        emit({"rendered": False, "isolated": isolated, "returncode": proc.returncode, "error": tail})
        return

    media_root = media_dir.resolve()
    mp4s = sorted(
        p
        for p in media_dir.rglob(f"{scene_class}.mp4")
        if "partial_movie_files" not in p.parts
        and not p.is_symlink()
        and p.is_file()
        and media_root in p.resolve().parents
    )
    if not mp4s:
        emit({"rendered": False, "isolated": isolated, "error": "no_mp4_produced"})
        return
    mp4 = mp4s[0]

    dur = 0.0
    try:
        fp = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(mp4)],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        if fp.returncode == 0:
            dur = float(json.loads(fp.stdout)["format"]["duration"])
    except Exception:
        dur = 0.0

    # Sample 3 keyframes at 20%, 50%, 85%
    fracs = (0.20, 0.50, 0.85)
    arrays = []
    for idx, frac in enumerate(fracs):
        ts = max(0.05, dur * frac) if dur > 0.2 else 0.1 * (idx + 1)
        out_png = frames_dir / f"frame_{idx}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-ss", f"{ts:.3f}", "-i", str(mp4), "-frames:v", "1", str(out_png)],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        if out_png.is_file():
            img = Image.open(out_png).convert("RGB")
            arrays.append(np.asarray(img, dtype=np.float32))

    if not arrays:
        emit(
            {
                "rendered": True,
                "isolated": isolated,
                "duration_seconds": round(dur, 3),
                "telemetry_score": 0.2,
                "error": "no_frames",
            }
        )
        return

    non_blank_scores = []
    margin_scores = []
    contrast_scores = []
    for arr in arrays:
        corners = np.stack([arr[2, 2], arr[2, -3], arr[-3, 2], arr[-3, -3]], axis=0)
        bg = np.median(corners, axis=0)
        diff = np.linalg.norm(arr - bg[None, None, :], axis=2)
        fg_mask = diff > 22.0
        fg_ratio = float(fg_mask.mean())
        if 0.015 <= fg_ratio <= 0.70:
            non_blank_scores.append(1.0)
        elif fg_ratio > 0.004:
            non_blank_scores.append(0.55)
        else:
            non_blank_scores.append(0.0)

        h, w = fg_mask.shape
        mh, mw = max(2, int(h * 0.04)), max(2, int(w * 0.04))
        border = np.concatenate(
            [
                fg_mask[:mh, :].ravel(),
                fg_mask[-mh:, :].ravel(),
                fg_mask[:, :mw].ravel(),
                fg_mask[:, -mw:].ravel(),
            ]
        )
        border_ink = float(border.mean())
        margin_scores.append(max(0.0, min(1.0, 1.0 - (border_ink / 0.12))))

        gray = arr.mean(axis=2)
        std = float(gray.std())
        contrast_scores.append(min(1.0, std / 28.0))

    motion_score = 0.0
    if len(arrays) >= 2:
        diffs = [float(np.abs(arrays[i + 1] - arrays[i]).mean()) for i in range(len(arrays) - 1)]
        mean_motion = sum(diffs) / len(diffs)
        motion_score = min(1.0, mean_motion / 3.0)

    non_blank = sum(non_blank_scores) / len(non_blank_scores)
    margin = sum(margin_scores) / len(margin_scores)
    contrast = sum(contrast_scores) / len(contrast_scores)
    duration_ok = 1.0 if 2.0 <= dur <= 45.0 else (0.6 if dur > 0.5 else 0.0)

    telemetry_score = round(
        0.30 * non_blank + 0.25 * margin + 0.20 * contrast + 0.15 * motion_score + 0.10 * duration_ok,
        4,
    )
    emit(
        {
            "rendered": True,
            "isolated": isolated,
            "duration_seconds": round(dur, 3),
            "frames_sampled": len(arrays),
            "non_blank": round(non_blank, 4),
            "margin_safety": round(margin, 4),
            "contrast": round(contrast, 4),
            "temporal_motion": round(motion_score, 4),
            "telemetry_score": telemetry_score,
        }
    )


if __name__ == "__main__":
    main()
