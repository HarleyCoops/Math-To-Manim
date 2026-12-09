"""Baked in-sandbox Manim Community v0.19.0 render & 3-keyframe visual telemetry probe.

Installed at `/opt/m2m/probe.py` inside the `m2m-manim` Prime VM image so every
rollout executes in ONE atomic command with zero file-upload overhead.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image

START_MARK = "<<<M2M_PROBE_JSON>>>"
END_MARK = "<<<END_M2M_PROBE_JSON>>>"


def emit(obj: dict) -> None:
    print(START_MARK + json.dumps(obj) + END_MARK, flush=True)


def main() -> None:
    if len(sys.argv) < 3:
        emit({"rendered": False, "error": "usage: probe.py <scene.py> <SceneClass> [timeout_s]"})
        return

    scene_file = sys.argv[1]
    scene_class = sys.argv[2]
    timeout_s = int(sys.argv[3]) if len(sys.argv) > 3 else 110
    work_root = pathlib.Path(scene_file).resolve().parent
    media_dir = work_root / "media"
    frames_dir = work_root / "frames"
    media_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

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
        emit({"rendered": True, "duration_seconds": round(dur, 3), "telemetry_score": 0.2, "error": "no_frames"})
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
