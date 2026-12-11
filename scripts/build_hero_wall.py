"""Compose the 12 most recent and most epic films into the README hero GIF wall.

Builds a widescreen 4x3 animated showcase banner placed directly beneath the
star-history chart in README.md, plus a crisp static poster frame.
Requires FFmpeg with drawtext. No rendering agents or model calls are used.

    python scripts/build_hero_wall.py --font C:/Windows/Fonts/seguisb.ttf
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT_GIF = "docs/showcase/assets/epic-hero-wall.gif"
OUT_POSTER = "docs/showcase/assets/epic-hero-wall-poster.png"
SHOWCASE = "docs/showcase/assets/"

COLUMNS = 4
TILE_W, TILE_H = 280, 158
LABEL_H = 24
GUTTER = 5
SECONDS = 7
FPS = 10
COLORS = 160

BG_OUTER = "0x060A12"
BG_LABEL = "0x0F172A"
BORDER_COL = "0x1E293B"
INK = "0xF1F5F9"
MUTED = "0x94A3B8"

# (source GIF, start second, accent hex, badge, title)
# Ordered row-by-row: newest Dec 2026 breakthroughs first, then iconic classics.
TILES = [
    # Row 1: Frontier Dec 2026 Discoveries
    ("docs/assets/rosenfeld-vizing-disproof/rosenfeld-vizing-disproof.gif", 11, "0x38BDF8", "01", "ROSENFELD-VIZING DISPROOF"),
    ("docs/assets/anthropic-rsi-pace-2026/anthropic-rsi-pace-2026.gif", 5, "0x38BDF8", "02", "ANTHROPIC RSI PACE 2026"),
    (SHOWCASE + "one-voice-on-the-cube.gif", 16, "0xF97316", "03", "ONE VOICE ON THE CUBE"),
    (SHOWCASE + "abc-tower-journey.gif", 27, "0xF97316", "04", "THE ABC TOWER"),
    # Row 2: Recent Dec/Nov 2026 Blockbusters
    ("docs/assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.gif", 6, "0x38BDF8", "05", "EXACT YAMABE INVARIANT"),
    (SHOWCASE + "exotic-four-spheres.gif", 17, "0xF97316", "06", "EXOTIC FOUR-SPHERES"),
    ("docs/assets/riemann-hypothesis-2026/riemann-hypothesis-2026.gif", 2, "0x38BDF8", "07", "THETA LIFTS - RIEMANN"),
    (SHOWCASE + "pole-survives-the-mix.gif", 27, "0xF97316", "08", "POLE SURVIVES THE MIX"),
    # Row 3: Iconic Multi-Pipeline Classics
    (SHOWCASE + "score-sde-consistency.gif", 22, "0xEAB308", "09", "SCORE SDES TO CONSISTENCY"),
    (SHOWCASE + "astra-morse-torus.gif", 8, "0x34D399", "10", "MORSE THEORY ON A TORUS"),
    (SHOWCASE + "every-orbit-great-circle.gif", 7, "0xF97316", "11", "EVERY ORBIT GREAT CIRCLE"),
    (SHOWCASE + "hopf-fibration.gif", 0, "0xA78BFA", "12", "HOPF FIBRATION"),
]


def ffmpeg_path(path: Path) -> str:
    """Escape a filesystem path for FFmpeg filter arguments."""
    return path.resolve().as_posix().replace(":", r"\:")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root")
    parser.add_argument("--out", type=Path, default=None, help=f"Output GIF (default {OUT_GIF})")
    parser.add_argument("--poster", type=Path, default=None, help=f"Output PNG poster (default {OUT_POSTER})")
    parser.add_argument(
        "--font",
        type=Path,
        default=Path("C:/Windows/Fonts/seguisb.ttf"),
        help="Path to a TrueType font for tile labels",
    )
    parser.add_argument("--seconds", type=int, default=SECONDS, help="Loop duration in seconds")
    parser.add_argument("--fps", type=int, default=FPS, help="Frames per second")
    parser.add_argument("--colors", type=int, default=COLORS, help="Palette size (max 256)")
    args = parser.parse_args()

    if not args.font.is_file():
        parser.error("Supply --font with an installed TrueType font path")

    out_gif = args.out or (args.root / OUT_GIF)
    out_poster = args.poster or (args.root / OUT_POSTER)
    font = ffmpeg_path(args.font)

    inner_w = TILE_W + 2
    inner_h = TILE_H + LABEL_H + 2
    cell_w = inner_w + 2 * GUTTER
    cell_h = inner_h + 2 * GUTTER

    with tempfile.TemporaryDirectory(prefix="m2m-hero-wall-") as scratch_str:
        scratch = Path(scratch_str)
        tile_paths: list[Path] = []

        for idx, (source, start, accent, badge, title) in enumerate(TILES):
            src_path = args.root / source
            if not src_path.is_file():
                raise FileNotFoundError(f"Missing source GIF: {src_path}")

            badge_file = scratch / f"{idx}_badge.txt"
            title_file = scratch / f"{idx}_title.txt"
            badge_file.write_text(badge, encoding="utf-8")
            title_file.write_text(title, encoding="utf-8")

            tile_mp4 = scratch / f"{idx:02d}.mp4"
            # Build crisp framed card:
            # 1) scale/crop picture to TILE_W x TILE_H
            # 2) pad top with LABEL_H dark header bar
            # 3) draw 1px slate border + 4px left accent bar + badge + title
            # 4) pad outer GUTTER in obsidian BG_OUTER
            vf = (
                f"fps={args.fps},"
                f"scale={TILE_W}:{TILE_H}:force_original_aspect_ratio=increase:flags=lanczos,"
                f"crop={TILE_W}:{TILE_H},"
                f"pad={TILE_W}:{TILE_H + LABEL_H}:0:{LABEL_H}:color={BG_LABEL},"
                f"pad={inner_w}:{inner_h}:1:1:color={BORDER_COL},"
                f"drawbox=x=1:y=1:w=4:h={LABEL_H}:color={accent}:t=fill,"
                f"drawtext=fontfile='{font}':textfile='{ffmpeg_path(badge_file)}':"
                f"x=10:y=6:fontsize=12:fontcolor={accent},"
                f"drawtext=fontfile='{font}':textfile='{ffmpeg_path(title_file)}':"
                f"x=31:y=6:fontsize=12:fontcolor={INK},"
                f"pad={cell_w}:{cell_h}:{GUTTER}:{GUTTER}:color={BG_OUTER}"
            )
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-stream_loop",
                    "-1",
                    "-ignore_loop",
                    "1",
                    "-i",
                    str(src_path),
                    "-ss",
                    str(start),
                    "-t",
                    str(args.seconds),
                    "-vf",
                    vf,
                    "-an",
                    "-c:v",
                    "libx264",
                    "-crf",
                    "14",
                    "-pix_fmt",
                    "yuv420p",
                    str(tile_mp4),
                ],
                check=True,
            )
            tile_paths.append(tile_mp4)

        cmd = ["ffmpeg", "-v", "error", "-y"]
        for tp in tile_paths:
            cmd += ["-i", str(tp)]

        layout = "|".join(
            f"{(i % COLUMNS) * cell_w}_{(i // COLUMNS) * cell_h}"
            for i in range(len(tile_paths))
        )
        grid = (
            "".join(f"[{i}:v]" for i in range(len(tile_paths)))
            + f"xstack=inputs={len(tile_paths)}:layout={layout}:fill={BG_OUTER}"
        )

        out_gif.parent.mkdir(parents=True, exist_ok=True)
        out_poster.parent.mkdir(parents=True, exist_ok=True)

        # Static poster frame at t = 2s (middle of rich motion)
        subprocess.run(
            cmd + ["-filter_complex", grid + ",trim=start=2:end=2.2", "-frames:v", "1", str(out_poster)],
            check=True,
        )

        # Animated GIF with high-quality diff palette
        subprocess.run(
            cmd
            + [
                "-filter_complex",
                grid
                + f",split[a][b];[a]palettegen=max_colors={args.colors}:stats_mode=diff[p];"
                "[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
                "-loop",
                "0",
                str(out_gif),
            ],
            check=True,
        )

    size_mb = out_gif.stat().st_size / 1e6
    print(f"GIF:    {out_gif} ({size_mb:.2f} MB)")
    print(f"Poster: {out_poster} ({out_poster.stat().st_size / 1e3:.1f} KB)")


if __name__ == "__main__":
    main()
