"""Frame sampling, OCR, color-target tracking, and contact-sheet telemetry."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path
from typing import Protocol

from PIL import Image

from .renderer import ProcessRunner
from .schemas import (
    FocusBeat,
    FocusMeasurement,
    OcrBox,
    Resolution,
    TrackedObject,
    VisualEvidence,
)


class OcrEngine(Protocol):
    def extract(self, image_path: Path, *, timestamp: float) -> tuple[OcrBox, ...]: ...


class TesseractOcrEngine:
    """Runs pytesseract or the ``tesseract`` CLI on a sampled frame."""

    def extract(self, image_path: Path, *, timestamp: float) -> tuple[OcrBox, ...]:
        try:
            import pytesseract  # type: ignore[import-not-found]

            data = pytesseract.image_to_data(
                Image.open(image_path),
                output_type=pytesseract.Output.DICT,
            )
            boxes: list[OcrBox] = []
            for text, conf, x, y, w, h in zip(
                data.get("text", []),
                data.get("conf", []),
                data.get("left", []),
                data.get("top", []),
                data.get("width", []),
                data.get("height", []),
            ):
                clean = str(text or "").strip()
                if not clean or w <= 0 or h <= 0:
                    continue
                try:
                    cval = max(0.0, min(1.0, float(conf) / 100.0))
                except (TypeError, ValueError):
                    cval = 0.0
                boxes.append(
                    OcrBox(
                        text=clean,
                        confidence=cval,
                        x=max(0, int(x)),
                        y=max(0, int(y)),
                        width=int(w),
                        height=int(h),
                        timestamp=timestamp,
                    )
                )
            return tuple(boxes)
        except Exception:
            proc = subprocess.run(
                ["tesseract", str(image_path), "stdout", "--psm", "6"],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                return ()
            lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
            return tuple(
                OcrBox(
                    text=ln,
                    confidence=0.8,
                    x=10,
                    y=10 + idx * 24,
                    width=max(20, min(400, len(ln) * 8)),
                    height=18,
                    timestamp=timestamp,
                )
                for idx, ln in enumerate(lines)
            )


def sample_video_frames(
    video_path: Path,
    *,
    timestamps: tuple[float, ...],
    output_dir: Path,
    runner: ProcessRunner,
    ffmpeg_command: tuple[str, ...] = ("ffmpeg",),
) -> tuple[Path, ...]:
    """Sample one PNG per committed timestamp using FFmpeg."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    frames: list[Path] = []
    for index, ts in enumerate(timestamps):
        out_path = out_dir / f"frame_{index:03d}.png"
        args = (
            *ffmpeg_command,
            "-y",
            "-ss",
            f"{float(ts):.6f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            str(out_path),
        )
        res = runner.run(
            args,
            cwd=out_dir,
            timeout_seconds=30.0,
            env={},
        )
        if res.timed_out or res.returncode != 0 or not out_path.is_file():
            raise RuntimeError(
                f"ffmpeg failed sampling timestamp {ts:.3f}: {res.stderr or res.stdout}"
            )
        frames.append(out_path)
    return tuple(frames)


def _box_area(x: float, y: float, w: float, h: float) -> float:
    return max(0.0, w) * max(0.0, h)


def _intersection_area(
    ax: float,
    ay: float,
    aw: float,
    ah: float,
    bx: float,
    by: float,
    bw: float,
    bh: float,
) -> float:
    ix1 = max(ax, bx)
    iy1 = max(ay, by)
    ix2 = min(ax + aw, bx + bw)
    iy2 = min(ay + ah, by + bh)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    return (ix2 - ix1) * (iy2 - iy1)


def clipping_ratio(
    boxes: tuple[TrackedObject, ...],
    *,
    resolution: Resolution,
    safe_margin_pixels: int = 0,
) -> float:
    """Fraction of tracked object area falling outside the safe viewport margin."""
    if not boxes:
        return 0.0
    sx = float(safe_margin_pixels)
    sy = float(safe_margin_pixels)
    sw = max(0.0, float(resolution.width) - 2.0 * sx)
    sh = max(0.0, float(resolution.height) - 2.0 * sy)

    total_area = 0.0
    clipped_area = 0.0
    for box in boxes:
        if not box.visible:
            continue
        area = _box_area(box.x, box.y, box.width, box.height)
        if area <= 0.0:
            continue
        inside = _intersection_area(
            box.x,
            box.y,
            box.width,
            box.height,
            sx,
            sy,
            sw,
            sh,
        )
        total_area += area
        clipped_area += max(0.0, area - inside)
    if total_area <= 0.0:
        return 0.0
    return max(0.0, min(1.0, clipped_area / total_area))


def overlap_ratio(boxes: tuple[TrackedObject, ...]) -> float:
    """Fraction of tracked area overlapping another object at the same timestamp."""
    by_ts: dict[float, list[TrackedObject]] = {}
    for box in boxes:
        if box.visible and box.width > 0 and box.height > 0:
            by_ts.setdefault(round(box.timestamp, 4), []).append(box)

    if not by_ts:
        return 0.0

    worst = 0.0
    for group in by_ts.values():
        if len(group) < 2:
            continue
        min_area_sum = 0.0
        inter_sum = 0.0
        for idx, a in enumerate(group):
            a_area = _box_area(a.x, a.y, a.width, a.height)
            for b in group[idx + 1 :]:
                b_area = _box_area(b.x, b.y, b.width, b.height)
                denom = min(a_area, b_area)
                if denom <= 0.0:
                    continue
                inter = _intersection_area(
                    a.x,
                    a.y,
                    a.width,
                    a.height,
                    b.x,
                    b.y,
                    b.width,
                    b.height,
                )
                inter_sum += inter
                min_area_sum += denom
        if min_area_sum > 0.0:
            worst = max(worst, min(1.0, inter_sum / min_area_sum))
    return worst


def density_ratio(
    boxes: tuple[TrackedObject, ...],
    *,
    max_simultaneous: int = 12,
) -> float:
    """Peak simultaneous visible-object count normalized by ``max_simultaneous``."""
    if not boxes or max_simultaneous <= 0:
        return 0.0
    counts: dict[float, int] = {}
    for box in boxes:
        if box.visible:
            key = round(box.timestamp, 4)
            counts[key] = counts.get(key, 0) + 1
    if not counts:
        return 0.0
    peak = max(counts.values())
    return max(0.0, min(1.0, peak / float(max_simultaneous)))


def _hex_to_rgb(color_hex: str) -> tuple[int, int, int]:
    cleaned = color_hex.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"invalid hex color: {color_hex!r}")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def detect_colored_object(
    frame_path: Path,
    *,
    object_id: str,
    color_hex: str,
    timestamp: float,
    tolerance: int = 0,
) -> TrackedObject | None:
    """Detect bounding box of pixels matching ``color_hex`` within ``tolerance``."""
    tr, tg, tb = _hex_to_rgb(color_hex)
    img = Image.open(frame_path).convert("RGB")
    width, height = img.size
    pixels = img.load()
    min_x, min_y = width, height
    max_x, max_y = -1, -1

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            if (
                abs(r - tr) <= tolerance
                and abs(g - tg) <= tolerance
                and abs(b - tb) <= tolerance
            ):
                if x < min_x:
                    min_x = x
                if y < min_y:
                    min_y = y
                if x > max_x:
                    max_x = x
                if y > max_y:
                    max_y = y

    if max_x < min_x or max_y < min_y:
        return None

    return TrackedObject(
        object_id=object_id,
        timestamp=timestamp,
        x=float(min_x),
        y=float(min_y),
        width=float(max_x - min_x + 1),
        height=float(max_y - min_y + 1),
        visible=True,
    )


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _measure_focus_beats(
    focus_beats: tuple[FocusBeat, ...],
    tracked: tuple[TrackedObject, ...],
    resolution: Resolution,
) -> tuple[FocusMeasurement, ...]:
    measurements: list[FocusMeasurement] = []
    viewport_area = float(resolution.width * resolution.height)
    for beat in focus_beats:
        matches = [
            obj
            for obj in tracked
            if obj.object_id == beat.target_id
            and abs(obj.timestamp - beat.timestamp) <= 0.75
        ]
        if not matches and tracked:
            matches = [
                min(
                    (obj for obj in tracked if obj.object_id == beat.target_id),
                    key=lambda o: abs(o.timestamp - beat.timestamp),
                    default=None,
                )
            ]
            matches = [m for m in matches if m is not None]

        if not matches:
            measurements.append(
                FocusMeasurement(
                    beat_id=beat.beat_id,
                    target_id=beat.target_id,
                    timestamp=beat.timestamp,
                    inside_frame=False,
                    focal_distance=1.0,
                    viewport_occupancy=0.0,
                    clipped_ratio=1.0,
                )
            )
            continue

        obj = matches[0]
        obj_area = _box_area(obj.x, obj.y, obj.width, obj.height)
        occupancy = max(0.0, min(1.0, obj_area / max(1.0, viewport_area)))
        cx = (obj.x + obj.width / 2.0) / float(resolution.width)
        cy = (obj.y + obj.height / 2.0) / float(resolution.height)
        # Map intended_region [-1..1] or [0..1] center cleanly; default center is (0.5, 0.5)
        rx1, ry1, rx2, ry2 = beat.intended_region
        if min(rx1, ry1, rx2, ry2) < 0.0:
            tcx = 0.5 + ((rx1 + rx2) / 2.0) / 14.0
            tcy = 0.5 - ((ry1 + ry2) / 2.0) / 8.0
        else:
            tcx = (rx1 + rx2) / 2.0
            tcy = (ry1 + ry2) / 2.0
        dist = min(1.0, ((cx - tcx) ** 2 + (cy - tcy) ** 2) ** 0.5)
        inside = (
            obj.x >= 0
            and obj.y >= 0
            and (obj.x + obj.width) <= resolution.width
            and (obj.y + obj.height) <= resolution.height
        )
        clipped = clipping_ratio((obj,), resolution=resolution, safe_margin_pixels=0)
        measurements.append(
            FocusMeasurement(
                beat_id=beat.beat_id,
                target_id=beat.target_id,
                timestamp=beat.timestamp,
                inside_frame=inside,
                focal_distance=dist,
                viewport_occupancy=occupancy,
                clipped_ratio=clipped,
            )
        )
    return tuple(measurements)


def extract_visual_evidence(
    *,
    frame_paths: tuple[Path, ...],
    timestamps: tuple[float, ...],
    duration_seconds: float,
    resolution: Resolution,
    focus_beats: tuple[FocusBeat, ...],
    output_dir: Path,
    ocr_engine: OcrEngine,
    target_colors: dict[str, str] | None = None,
    safe_margin_pixels: int = 5,
) -> VisualEvidence:
    """Build contact sheet, OCR boxes, tracked objects, focus measurements, and hashes."""
    if not frame_paths or len(frame_paths) != len(timestamps):
        raise ValueError("frame_paths and timestamps must be non-empty and equal length")

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    images = [Image.open(p).convert("RGB") for p in frame_paths]
    tile_w, tile_h = images[0].size
    sheet = Image.new("RGB", (tile_w * len(images), tile_h))
    for idx, img in enumerate(images):
        sheet.paste(img, (idx * tile_w, 0))
    contact_sheet_path = out_dir / "contact_sheet.png"
    sheet.save(contact_sheet_path)

    frame_hashes = tuple(_sha256_file(Path(p)) for p in frame_paths)
    sheet_hash = _sha256_file(contact_sheet_path)

    ocr_boxes: list[OcrBox] = []
    tracked: list[TrackedObject] = []
    colors = target_colors or {}

    for frame_path, ts in zip(frame_paths, timestamps):
        ocr_boxes.extend(ocr_engine.extract(Path(frame_path), timestamp=ts))
        for obj_id, color_hex in colors.items():
            det = detect_colored_object(
                Path(frame_path),
                object_id=obj_id,
                color_hex=color_hex,
                timestamp=ts,
                tolerance=8,
            )
            if det is not None:
                tracked.append(det)

    # Also treat OCR boxes as tracked text objects for framing/overlap/density when no explicit colors exist
    tracked_for_layout: list[TrackedObject] = list(tracked)
    for idx, box in enumerate(ocr_boxes):
        tracked_for_layout.append(
            TrackedObject(
                object_id=f"ocr_{idx}",
                timestamp=box.timestamp,
                x=float(box.x),
                y=float(box.y),
                width=float(box.width),
                height=float(box.height),
                visible=True,
            )
        )

    tracked_tuple = tuple(tracked)
    layout_tuple = tuple(tracked_for_layout)
    focus_measurements = _measure_focus_beats(focus_beats, tracked_tuple, resolution)

    return VisualEvidence(
        render_status="completed",
        duration_seconds=duration_seconds,
        resolution=resolution,
        sampled_timestamps=timestamps,
        contact_sheet_sha256=sheet_hash,
        frame_sha256=frame_hashes,
        ocr_boxes=tuple(ocr_boxes),
        tracked_objects=tracked_tuple,
        focus_measurements=focus_measurements,
        clipping_ratio=clipping_ratio(
            layout_tuple,
            resolution=resolution,
            safe_margin_pixels=safe_margin_pixels,
        ),
        overlap_ratio=overlap_ratio(layout_tuple),
        density_ratio=density_ratio(layout_tuple),
    )


__all__ = [
    "OcrEngine",
    "TesseractOcrEngine",
    "clipping_ratio",
    "density_ratio",
    "detect_colored_object",
    "extract_visual_evidence",
    "overlap_ratio",
    "sample_video_frames",
]
