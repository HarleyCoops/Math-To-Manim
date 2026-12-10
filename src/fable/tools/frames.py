"""Frames of a video: extract them, test them for a picture, make a contact sheet.

ffmpeg extracts the frames. Pillow reads them. Pillow is imported inside the
functions: :func:`blank_share` has a fallback without it (file size), and
:func:`contact_sheet` raises a clear error.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from fable.tools.render import RenderEnvironmentError

#: Without Pillow: a PNG smaller than this at draft size (854x480) holds no picture.
BLANK_FRAME_BYTES = 2600
#: A pixel is "ink" when one colour channel differs from the background by more than this.
#: The faint floor outline of a station stays below it with the house palette.
INK_LEVEL = 64
#: A frame with a smaller share of ink pixels than this is blank.
INK_SHARE = 0.0005


def extract_frames(video: Path, times: list[float], out_dir: Path, *,
                   prefix: str = "t") -> list[tuple[float, Path]]:
    """One PNG for each time in seconds: ``<prefix>0012.50s.png``.

    A time after the end of the video gives no file, so the result can be
    shorter than ``times``. Raises :class:`RenderEnvironmentError` when
    ffmpeg is missing.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    frames: list[tuple[float, Path]] = []
    for t in times:
        path = out_dir / f"{prefix}{t:07.2f}s.png"
        path.unlink(missing_ok=True)
        try:
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0.0):.3f}", "-i", str(video),
                 "-frames:v", "1", str(path)],
                capture_output=True, check=False, timeout=120)
        except FileNotFoundError as exc:
            raise RenderEnvironmentError(("ffmpeg",), output=str(exc)) from exc
        except subprocess.TimeoutExpired:
            continue
        if path.is_file() and path.stat().st_size > 0:
            frames.append((t, path))
    return frames


def sample_times(duration: float, count: int, *, start: float = 0.0,
                 end_margin: float = 0.2) -> list[float]:
    """``count`` times spread evenly from ``start`` to ``duration - end_margin``.

    Every time is inside the video. One time is the middle of the range. A
    range that is empty (a very short video) gives ``count`` equal times.
    """
    if count <= 0 or duration <= 0:
        return []
    low = min(max(0.0, start), max(0.0, duration - 0.05))
    high = max(low, duration - max(0.0, end_margin))
    if count == 1:
        return [round((low + high) / 2.0, 3)]
    return [round(low + (high - low) * k / (count - 1), 3) for k in range(count)]


def _is_blank(path: Path) -> bool:
    """True when the image is one flat colour (faint lines do not count)."""
    from PIL import Image, ImageChops

    with Image.open(path) as opened:
        image = opened.convert("RGB")
    width, height = image.size
    if width == 0 or height == 0:
        return True
    # The background is the most frequent colour of a coarse sample.
    sample = image.resize((min(64, width), min(36, height)), Image.NEAREST)
    colours = sample.getcolors(sample.size[0] * sample.size[1]) or [(1, (0, 0, 0))]
    background = max(colours, key=lambda item: item[0])[1]
    difference = ImageChops.difference(image, Image.new("RGB", image.size, background))
    red, green, blue = difference.split()
    strongest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    ink = sum(strongest.histogram()[INK_LEVEL + 1:])
    return ink < INK_SHARE * width * height


def blank_share(frames: list[tuple[float, Path]]) -> float:
    """Share of the frames that hold no picture (0.0 to 1.0). No frames: 1.0.

    A frame is blank when nearly all its pixels have the background colour.
    Faint lines (the station outline) do not make a picture. Without Pillow
    the test is the size of the PNG file, which is right for draft frames only.
    """
    if not frames:
        return 1.0
    try:
        import PIL  # noqa: F401
    except ImportError:
        blank = sum(1 for _, path in frames if Path(path).stat().st_size < BLANK_FRAME_BYTES)
        return blank / len(frames)
    blank = 0
    for _, path in frames:
        try:
            blank += 1 if _is_blank(Path(path)) else 0
        except (OSError, ValueError):
            blank += 1  # a frame that cannot be read shows nothing
    return blank / len(frames)


def contact_sheet(frames: list[tuple[str, Path]], out: Path, *, cols: int = 4,
                  cell_width: int = 480) -> Path:
    """One image with all ``frames`` in a grid, each with its label at the top left.

    The cells keep the shape of the first frame. ``out`` ending in ``.jpg``
    or ``.jpeg`` is a JPEG of quality 88; other endings use Pillow's format
    for that ending. A frame that cannot be read leaves its cell dark.
    """
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as exc:
        raise RuntimeError("contact_sheet needs Pillow: python -m pip install pillow") from exc
    if not frames:
        raise ValueError("contact_sheet needs at least one frame")
    cols = max(1, min(int(cols), len(frames)))
    cell_width = max(64, int(cell_width))
    cell_height = 0
    for _, path in frames:
        try:
            with Image.open(path) as first:
                cell_height = max(1, round(cell_width * first.height / first.width))
            break
        except (OSError, ValueError, ZeroDivisionError):
            continue
    if not cell_height:
        raise ValueError("contact_sheet could not read any frame")
    rows = (len(frames) + cols - 1) // cols
    gap = max(2, cell_width // 120)
    sheet = Image.new("RGB", (cols * cell_width + (cols + 1) * gap,
                              rows * cell_height + (rows + 1) * gap), (12, 12, 11))
    draw = ImageDraw.Draw(sheet)
    size = max(11, cell_width // 30)
    try:
        font = ImageFont.load_default(size=size)
    except TypeError:  # Pillow before 10.1 has one fixed size
        font = ImageFont.load_default()
    for index, (label, path) in enumerate(frames):
        x = gap + (index % cols) * (cell_width + gap)
        y = gap + (index // cols) * (cell_height + gap)
        try:
            with Image.open(path) as opened:
                cell = opened.convert("RGB").resize((cell_width, cell_height), Image.LANCZOS)
            sheet.paste(cell, (x, y))
        except (OSError, ValueError):
            pass
        text = str(label)
        if text:
            left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
            pad = max(3, size // 3)
            draw.rectangle([x, y, x + (right - left) + 2 * pad, y + (bottom - top) + 2 * pad],
                           fill=(12, 12, 11))
            draw.text((x + pad - left, y + pad - top), text, fill=(250, 249, 245), font=font)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in {".jpg", ".jpeg"}:
        sheet.save(out, format="JPEG", quality=88)
    else:
        sheet.save(out)
    return out
