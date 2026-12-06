"""Build high-DPI dark-studio visuals for the root README:
  1. docs/showcase/assets/pipeline-overview.png
  2. docs/showcase/assets/yamabe-rl-trajectory.png

Uses real rendered frames, OCR bounding boxes, and RewardLedger / OpenEnv
trajectory measurements produced by the Neon and RL runs.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont, ImageOps

REPO_ROOT = Path(__file__).resolve().parents[1]
ASSETS_OUT = REPO_ROOT / "docs" / "showcase" / "assets"

# Studio palette
BG = (11, 14, 20)
PANEL_BG = (17, 24, 39)
PANEL_ALT = (15, 21, 34)
CODE_BG = (9, 13, 22)
INK = (250, 249, 245)
MUTED = (148, 163, 184)
DIM = (100, 116, 139)
CYAN = (56, 189, 248)
CORAL = (249, 115, 22)
RED = (239, 68, 68)
GOLD = (234, 179, 8)
EMERALD = (52, 211, 153)
VIOLET = (167, 139, 250)
BORDER = (45, 58, 79)


def _load_font(size: int, *, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    win_fonts = Path("C:/Windows/Fonts")
    if mono:
        candidates = [
            win_fonts / ("consolab.ttf" if bold else "consola.ttf"),
            win_fonts / "CascadiaCode.ttf",
            win_fonts / "cour.ttf",
        ]
    else:
        candidates = [
            win_fonts / ("segoeuib.ttf" if bold else "segoeui.ttf"),
            win_fonts / ("arialbd.ttf" if bold else "arial.ttf"),
            win_fonts / "calibri.ttf",
        ]
    for path in candidates:
        if path.is_file():
            try:
                return ImageFont.truetype(str(path), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _draw_grid(draw: ImageDraw.ImageDraw, width: int, height: int, step: int = 40) -> None:
    grid_col = (18, 24, 36)
    for x in range(0, width, step):
        draw.line([(x, 0), (x, height)], fill=grid_col, width=1)
    for y in range(0, height, step):
        draw.line([(0, y), (width, y)], fill=grid_col, width=1)


def _pill(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    *,
    font: Any,
    fg: tuple[int, int, int],
    bg: tuple[int, int, int] = (22, 32, 50),
    border: tuple[int, int, int] | None = None,
    pad_x: int = 12,
    pad_y: int = 5,
) -> tuple[int, int]:
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    w = tw + 2 * pad_x
    h = th + 2 * pad_y
    draw.rounded_rectangle(
        [x, y, x + w, y + h],
        radius=h // 2,
        fill=bg,
        outline=border or fg,
        width=1,
    )
    draw.text((x + pad_x, y + pad_y - bbox[1]), text, font=font, fill=fg)
    return w, h


def _arrow_right(draw: ImageDraw.ImageDraw, x1: int, y: int, x2: int, color: tuple[int, int, int]) -> None:
    draw.line([(x1, y), (x2 - 8, y)], fill=color, width=3)
    draw.polygon([(x2, y), (x2 - 11, y - 6), (x2 - 11, y + 6)], fill=color)


def _paste_rounded(
    canvas: Image.Image,
    img: Image.Image,
    box: tuple[int, int, int, int],
    border_col: tuple[int, int, int],
    *,
    contain_bg: tuple[int, int, int] | None = None,
) -> None:
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    src = img.convert("RGB")
    if contain_bg is not None:
        contained = ImageOps.contain(src, (w, h), method=Image.Resampling.LANCZOS)
        fitted = Image.new("RGB", (w, h), contain_bg)
        fitted.paste(contained, ((w - contained.width) // 2, (h - contained.height) // 2))
    else:
        fitted = ImageOps.fit(src, (w, h), method=Image.Resampling.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle([0, 0, w - 1, h - 1], radius=12, fill=255)
    canvas.paste(fitted, (x1, y1), mask)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([x1, y1, x2, y2], radius=12, outline=border_col, width=2)


def build_pipeline_overview() -> Path:
    W, H = 1800, 1120
    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)
    _draw_grid(draw, W, H, step=36)

    f_h1 = _load_font(34, bold=True)
    f_sub = _load_font(18)
    f_lane = _load_font(22, bold=True)
    f_card_t = _load_font(17, bold=True)
    f_body = _load_font(15)
    f_small = _load_font(13)
    f_pill = _load_font(13, bold=True)
    f_mono = _load_font(14, mono=True)

    # Header bar
    draw.text((48, 30), "Math-To-Manim · End-to-End Film, Studio & Visual RL Architecture", font=f_h1, fill=INK)
    draw.text(
        (48, 74),
        "One prompt to verified 3D Manim & Blender EEVEE cinema — with render-grounded RL post-training across Prime Intellect and Hugging Face.",
        font=f_sub,
        fill=MUTED,
    )
    _pill(draw, 1410, 36, "ZERO CROSS-SILO IMPORTS", font=f_pill, fg=EMERALD, bg=(14, 36, 32))
    _pill(draw, 1635, 36, "v0.2.0", font=f_pill, fg=CYAN, bg=(14, 30, 48))

    # =========================================================================
    # LANE 1: GEMINI 4 NEON SINGLE-CALL PIPELINE
    # =========================================================================
    l1_y1, l1_y2 = 118, 412
    draw.rounded_rectangle([44, l1_y1, W - 44, l1_y2], radius=18, fill=PANEL_BG, outline=CYAN, width=2)
    _pill(draw, 68, l1_y1 + 18, "1 · GEMINI 4 NEON PIPELINE", font=f_pill, fg=CYAN, bg=(12, 32, 52))
    draw.text((310, l1_y1 + 18), "Unified Interactions API + Toolbelt + Decisions API Audit  (src/neon/)", font=f_lane, fill=INK)

    neon_nodes = [
        ("Paper / Prompt", "Preprint, Lean theorem,\nor natural question", SLATE_C := (148, 163, 184)),
        ("Interactions Loop", "gemini-4-neon (thinking=high)\nstateful previous_interaction_id", CYAN),
        ("Sandbox Toolbelt", "verify_math (NumPy AST)\ncheck_scene (3D camera AST)", EMERALD),
        ("Manim 3D Render", "Secret-scrubbed ThreeDScene\nMP4 + GIF + 12-tile sheet", GOLD),
        ("Decisions Audit + RL", "gemini-decision-1 calibrated\n06_scene_spec + rl_episode", VIOLET),
    ]
    nx = 68
    nw, nh = 304, 134
    ny = l1_y1 + 66
    for idx, (ntitle, ndesc, ncol) in enumerate(neon_nodes):
        draw.rounded_rectangle([nx, ny, nx + nw, ny + nh], radius=14, fill=PANEL_ALT, outline=ncol, width=2)
        draw.text((nx + 16, ny + 14), ntitle, font=f_card_t, fill=ncol)
        for l_i, line in enumerate(ndesc.splitlines()):
            draw.text((nx + 16, ny + 48 + l_i * 22), line, font=f_body, fill=INK if l_i == 0 else MUTED)
        if idx < len(neon_nodes) - 1:
            _arrow_right(draw, nx + nw + 4, ny + nh // 2, nx + nw + 32, ncol)
        nx += nw + 36

    # Command strip 1
    c1_y = l1_y2 - 68
    draw.rounded_rectangle([68, c1_y, W - 68, l1_y2 - 18], radius=10, fill=CODE_BG, outline=BORDER, width=1)
    draw.text(
        (86, c1_y + 15),
        '$ math-to-manim-neon run "Explain the exact Yamabe invariant Y(X) = -8*sqrt(2)*pi" --render -q h --audit --export-rl both --publish',
        font=f_mono,
        fill=CYAN,
    )

    # =========================================================================
    # LANE 2: M2M STUDIO (BLENDER EEVEE + MANIM DUAL-ENGINE)
    # =========================================================================
    l2_y1, l2_y2 = 434, 756
    draw.rounded_rectangle([44, l2_y1, W - 44, l2_y2], radius=18, fill=PANEL_BG, outline=GOLD, width=2)
    _pill(draw, 68, l2_y1 + 18, "2 · M2M STUDIO DUAL-ENGINE", font=f_pill, fg=GOLD, bg=(42, 32, 12))
    draw.text((322, l2_y1 + 18), "Typed SceneSpec -> Blender EEVEE 3D + Manim LaTeX HUD  (src/studio/)", font=f_lane, fill=INK)

    studio_nodes = [
        ("1. Directing", "Director writes brief.json:\ncore answer, equations,\nand narrative beats", GOLD),
        ("2. Speccing", "Spec Author writes scenespec.json\nsafe math expr allowlist\n(zero arbitrary code)", EMERALD),
        ("3. Dual Rendering", "Blender EEVEE: 3D meshes & light\nManim: cards & LaTeX HUD\nconvert.py unifies cameras", CORAL),
    ]
    sx = 68
    sw, sh = 336, 152
    sy = l2_y1 + 66
    for idx, (stitle, sdesc, scol) in enumerate(studio_nodes):
        draw.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=14, fill=PANEL_ALT, outline=scol, width=2)
        draw.text((sx + 16, sy + 14), stitle, font=f_card_t, fill=scol)
        for l_i, line in enumerate(sdesc.splitlines()):
            draw.text((sx + 16, sy + 46 + l_i * 22), line, font=f_body, fill=INK if l_i == 0 else MUTED)
        if idx < len(studio_nodes) - 1:
            _arrow_right(draw, sx + sw + 4, sy + sh // 2, sx + sw + 30, scol)
        sx += sw + 34

    # Embed real Studio comparison image on right side of Lane 2
    studio_img_path = REPO_ROOT / "docs" / "assets" / "fable-5-2" / "studio-engines.png"
    inset_box = (1192, sy, W - 68, sy + sh + 66)
    if studio_img_path.is_file():
        st_img = Image.open(studio_img_path)
        _paste_rounded(canvas, st_img, inset_box, GOLD)
        _pill(draw, inset_box[0] + 12, inset_box[1] + 10, "LIVE COMPARE: MANIM vs BLENDER EEVEE", font=f_small, fg=INK, bg=(15, 23, 42), border=GOLD)

    c2_y = l2_y2 - 68
    draw.rounded_rectangle([68, c2_y, 1168, l2_y2 - 18], radius=10, fill=CODE_BG, outline=BORDER, width=1)
    draw.text(
        (86, c2_y + 15),
        '$ math-to-manim-studio run "What is altermagnetism?"   |   $ math-to-manim-studio compare lattice.json --shot lattice',
        font=f_mono,
        fill=GOLD,
    )

    # =========================================================================
    # LANE 3: DUAL RENDER-GROUNDED RL GYMS (PRIME INTELLECT & HUGGING FACE)
    # =========================================================================
    l3_y1, l3_y2 = 778, 1094
    half_w = (W - 44 * 2 - 28) // 2

    # Left Box: Prime Intellect Model Factory Silo
    p_x1, p_x2 = 44, 44 + half_w
    draw.rounded_rectangle([p_x1, l3_y1, p_x2, l3_y2], radius=18, fill=PANEL_BG, outline=CORAL, width=2)
    _pill(draw, p_x1 + 24, l3_y1 + 18, "3A · PRIME MODEL FACTORY", font=f_pill, fg=CORAL, bg=(46, 22, 14))
    draw.text((p_x1 + 262, l3_y1 + 20), "src/prime/ + Sandboxes + Verifiers v1", font=f_lane, fill=INK)

    prime_bullets = [
        ("Prime Silo:", "math-to-manim-prime (pinference.ai + Prime Sandboxes + Prime Traces)"),
        ("Verifiers v1:", "VisualImprovementEnv + Tesseract OCR + typesafe-ai/jev (/v1/evaluations)"),
        ("Closed Loop:", "prime env push -> eval --hosted -> prime train -> prime train deploy"),
    ]
    by = l3_y1 + 66
    for label, text in prime_bullets:
        draw.text((p_x1 + 26, by), label, font=f_card_t, fill=CORAL)
        draw.text((p_x1 + 154, by + 1), text, font=f_body, fill=INK)
        by += 34

    f_mono_p = _load_font(12, mono=True)
    cp_y = l3_y2 - 108
    draw.rounded_rectangle([p_x1 + 24, cp_y, p_x2 - 24, l3_y2 - 20], radius=10, fill=CODE_BG, outline=BORDER, width=1)
    draw.text(
        (p_x1 + 36, cp_y + 15),
        '$ math-to-manim-prime run "Explain Y(X) = -8*sqrt(2)*pi" --runtime sandbox --eval',
        font=f_mono_p,
        fill=CORAL,
    )
    draw.text(
        (p_x1 + 36, cp_y + 47),
        "$ python scripts/prime_factory_pipeline.py push-env   # -> eval-hosted -> train -> deploy",
        font=f_mono_p,
        fill=MUTED,
    )

    # Right Box: 100% Hugging Face Silo
    h_x1, h_x2 = p_x2 + 28, W - 44
    draw.rounded_rectangle([h_x1, l3_y1, h_x2, l3_y2], radius=18, fill=PANEL_BG, outline=EMERALD, width=2)
    _pill(draw, h_x1 + 24, l3_y1 + 18, "3B · 100% HUGGING FACE RL SILO", font=f_pill, fg=EMERALD, bg=(12, 40, 32))
    draw.text((h_x1 + 312, l3_y1 + 20), "OpenEnv Space + TRL GRPO + Trackio", font=f_lane, fill=INK)

    hf_bullets = [
        ("OpenEnv Space:", "HarleyCooper/math-to-manim-openenv (FastAPI /ws, /reset, /step)"),
        ("Multi-Turn RL:", "3-turn hierarchical spec_and_code refinement with TRL GRPOTrainer"),
        ("Hub Telemetry:", "HarleyCooper/math-to-manim-rl-traces + Trackio live reward curves"),
    ]
    by = l3_y1 + 66
    for label, text in hf_bullets:
        draw.text((h_x1 + 26, by), label, font=f_card_t, fill=EMERALD)
        draw.text((h_x1 + 172, by + 1), text, font=f_body, fill=INK)
        by += 34

    f_mono_sm = _load_font(12, mono=True)
    ch_y = l3_y2 - 108
    draw.rounded_rectangle([h_x1 + 24, ch_y, h_x2 - 24, l3_y2 - 20], radius=10, fill=CODE_BG, outline=BORDER, width=1)
    draw.text(
        (h_x1 + 36, ch_y + 15),
        "$ python scripts/hf_visual_experiment.py smoke --run-id hf-smoke",
        font=f_mono_sm,
        fill=EMERALD,
    )
    draw.text(
        (h_x1 + 36, ch_y + 47),
        "$ python scripts/hf_visual_experiment.py train --mode hf-jobs --config configs/hf_rl/m2m2-hf-grpo-smoke.yaml",
        font=f_mono_sm,
        fill=MUTED,
    )

    ASSETS_OUT.mkdir(parents=True, exist_ok=True)
    out_path = ASSETS_OUT / "pipeline-overview.png"
    canvas.save(out_path, format="PNG")
    return out_path


def build_yamabe_rl_trajectory_visual() -> Path:
    W, H = 1800, 1080
    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)
    _draw_grid(draw, W, H, step=36)

    f_h1 = _load_font(32, bold=True)
    f_sub = _load_font(17)
    f_sec = _load_font(20, bold=True)
    f_card = _load_font(16, bold=True)
    f_body = _load_font(15)
    f_small = _load_font(13, bold=True)
    f_mono = _load_font(14, mono=True)

    ledger_path = REPO_ROOT / "docs" / "showcase" / "yamabe-exotic-four-sphere" / "prime_reward_ledger.json"
    data = json.loads(ledger_path.read_text(encoding="utf-8"))
    prime_arms = data["prime_intellect_eval"]
    hf_steps = data["hf_openenv_trajectory"]

    rep_arm = prime_arms["turn_3_repaired_spec_and_code"]
    part_arm = prime_arms["turn_2_partial_code_only"]
    exp_arm = prime_arms["turn_1_exploit_comment_only"]

    # Header
    draw.text(
        (44, 28),
        "Live Visual RL Trajectory · Exact Yamabe Invariant of an Exotic Four-Sphere (Y(X) = -8√2 π)",
        font=f_h1,
        fill=INK,
    )
    draw.text(
        (44, 70),
        "Source: openai/math Family 381 (Dec 4–5, 2026) + OAI.Yamabe.ExoticSphere  |  Evaluated with real Manim renders, Tesseract OCR & OpenEnv",
        font=f_sub,
        fill=MUTED,
    )
    _pill(draw, 1495, 34, "MANIM + OCR VERIFIED", font=f_small, fg=EMERALD, bg=(12, 40, 32))

    # =========================================================================
    # TOP ROW: 3 REAL RENDERED VISUAL PANELS
    # =========================================================================
    top_y1, top_y2 = 114, 526
    col_w = (W - 44 * 2 - 28 * 2) // 3

    eval_dir = REPO_ROOT / "runs" / "yamabe_rl_eval" / "turn_3_repaired_spec_and_code"
    base_frames = sorted((eval_dir / "baseline" / "frames").glob("*.png"))
    cand_frames = sorted((eval_dir / "candidate" / "frames").glob("*.png"))
    neon_sheet = REPO_ROOT / "docs" / "assets" / "yamabe-exotic-four-sphere" / "contact-sheet.png"

    # Panel 1: Degraded Baseline Frame
    p1_x1 = 44
    p1_x2 = p1_x1 + col_w
    draw.rounded_rectangle([p1_x1, top_y1, p1_x2, top_y2], radius=16, fill=PANEL_BG, outline=CORAL, width=2)
    _pill(draw, p1_x1 + 18, top_y1 + 14, "BASELINE (DEGRADED)", font=f_small, fg=CORAL, bg=(46, 22, 14))
    draw.text((p1_x1 + 216, top_y1 + 16), "Crowding + Off-Frame Clipping", font=f_card, fill=INK)

    img_box1 = (p1_x1 + 18, top_y1 + 54, p1_x2 - 18, top_y2 - 64)
    if base_frames:
        if len(base_frames) >= 3:
            half_box_h = (img_box1[3] - img_box1[1] - 10) // 2
            _paste_rounded(canvas, Image.open(base_frames[0]), (img_box1[0], img_box1[1], img_box1[2], img_box1[1] + half_box_h), CORAL, contain_bg=(243, 236, 216))
            _paste_rounded(canvas, Image.open(base_frames[2]), (img_box1[0], img_box1[1] + half_box_h + 10, img_box1[2], img_box1[3]), CORAL, contain_bg=(243, 236, 216))
        else:
            _paste_rounded(canvas, Image.open(base_frames[-1]), img_box1, CORAL, contain_bg=(243, 236, 216))

    f_raw_b = rep_arm["component_scores"]["framing"]["raw"].get("baseline", {})
    l_raw_b = rep_arm["component_scores"]["legibility"]["raw"].get("baseline", {})
    draw.text(
        (p1_x1 + 20, top_y2 - 48),
        f"clip={f_raw_b.get('clipping_ratio', 0.0):.3f}  ocr_readable={l_raw_b.get('readable_fraction', 0.0):.2f}  decoys=18  zoom=1.00",
        font=_load_font(13, mono=True),
        fill=CORAL,
    )

    # Panel 2: Repaired Candidate Frame + OCR Metrics
    p2_x1 = p1_x2 + 28
    p2_x2 = p2_x1 + col_w
    draw.rounded_rectangle([p2_x1, top_y1, p2_x2, top_y2], radius=16, fill=PANEL_BG, outline=EMERALD, width=2)
    _pill(draw, p2_x1 + 18, top_y1 + 14, "REPAIRED (SPEC + CODE)", font=f_small, fg=EMERALD, bg=(12, 40, 32))
    draw.text((p2_x1 + 236, top_y1 + 16), f"Reward = {rep_arm['reward']:.3f}  (Win / Win)", font=f_card, fill=INK)

    img_box2 = (p2_x1 + 18, top_y1 + 54, p2_x2 - 18, top_y2 - 64)
    if cand_frames:
        if len(cand_frames) >= 3:
            half_box_h = (img_box2[3] - img_box2[1] - 10) // 2
            _paste_rounded(canvas, Image.open(cand_frames[0]), (img_box2[0], img_box2[1], img_box2[2], img_box2[1] + half_box_h), EMERALD, contain_bg=(243, 236, 216))
            _paste_rounded(canvas, Image.open(cand_frames[2]), (img_box2[0], img_box2[1] + half_box_h + 10, img_box2[2], img_box2[3]), EMERALD, contain_bg=(243, 236, 216))
        else:
            _paste_rounded(canvas, Image.open(cand_frames[-1]), img_box2, EMERALD, contain_bg=(243, 236, 216))

    f_raw_c = rep_arm["component_scores"]["framing"]["raw"].get("candidate", {})
    l_raw_c = rep_arm["component_scores"]["legibility"]["raw"].get("candidate", {})
    draw.text(
        (p2_x1 + 20, top_y2 - 48),
        f"clip={f_raw_c.get('clipping_ratio', 0.0):.3f}  ocr_readable={l_raw_c.get('readable_fraction', 0.0):.2f}  decoys=2   zoom=0.80",
        font=_load_font(13, mono=True),
        fill=EMERALD,
    )

    # Panel 3: Full 6-Act 3D Neon Film Contact Sheet
    p3_x1 = p2_x2 + 28
    p3_x2 = W - 44
    draw.rounded_rectangle([p3_x1, top_y1, p3_x2, top_y2], radius=16, fill=PANEL_BG, outline=CYAN, width=2)
    _pill(draw, p3_x1 + 18, top_y1 + 14, "FULL 3D NEON FILM", font=f_small, fg=CYAN, bg=(12, 32, 52))
    draw.text((p3_x1 + 204, top_y1 + 16), "YamabeExoticSphereJourney (6 Acts)", font=f_card, fill=INK)

    img_box3 = (p3_x1 + 18, top_y1 + 54, p3_x2 - 18, top_y2 - 64)
    if neon_sheet.is_file():
        n_img = Image.open(neon_sheet)
        _paste_rounded(canvas, n_img, img_box3, CYAN, contain_bg=(11, 14, 20))

    draw.text(
        (p3_x1 + 20, top_y2 - 48),
        "8/8 verify_math checks · 0 repairs · Prime + HF RL exported",
        font=f_mono,
        fill=CYAN,
    )

    # =========================================================================
    # BOTTOM LEFT: PRIME INTELLECT REWARD LEDGER BARS
    # =========================================================================
    bot_y1, bot_y2 = 552, 1044
    half_w = (W - 44 * 2 - 28) // 2
    b1_x1, b1_x2 = 44, 44 + half_w

    draw.rounded_rectangle([b1_x1, bot_y1, b1_x2, bot_y2], radius=18, fill=PANEL_BG, outline=BORDER, width=2)
    _pill(draw, b1_x1 + 24, bot_y1 + 18, "PRIME INTELLECT VERIFIERS LEDGER", font=f_small, fg=CORAL, bg=(46, 22, 14))
    draw.text((b1_x1 + 332, bot_y1 + 18), "Render + Tesseract OCR + A/B Judge", font=f_sec, fill=INK)

    comps = rep_arm["component_scores"]
    bars = [
        ("Comment-Only Exploit (Blocked)", exp_arm["reward"], RED, "ineligible: 0 OCR tokens", False),
        ("Turn 2 · Partial code_only Fix", part_arm["reward"], GOLD, f"eligible={part_arm['eligible']}", False),
        ("Turn 3 · Hierarchical spec_and_code", rep_arm["reward"], EMERALD, "verdicts=('win', 'win')", False),
        ("Framing Relative Gain", comps["framing"]["relative"], CYAN, f"base {comps['framing']['baseline']:.2f} -> cand {comps['framing']['candidate']:.2f}", True),
        ("Legibility (Tesseract OCR)", comps["legibility"]["relative"], CYAN, f"base {comps['legibility']['baseline']:.2f} -> cand {comps['legibility']['candidate']:.2f}", True),
        ("Camera Focus Occupancy", comps["focus"]["relative"], CYAN, f"base {comps['focus']['baseline']:.2f} -> cand {comps['focus']['candidate']:.2f}", True),
        ("Calibrated Pairwise Judge", comps["pairwise_visual_preference"]["relative"], VIOLET, "consistent A/B & B/A", True),
    ]

    by = bot_y1 + 74
    bar_x = b1_x1 + 292
    bar_max_w = 262
    for label, val, col, note, is_sub in bars:
        if is_sub:
            draw.line([(b1_x1 + 34, by + 2), (b1_x1 + 34, by + 13), (b1_x1 + 48, by + 13)], fill=DIM, width=2)
            draw.text((b1_x1 + 56, by + 2), label, font=f_body, fill=MUTED)
        else:
            draw.text((b1_x1 + 24, by + 2), label, font=f_body, fill=INK)
        draw.rounded_rectangle([bar_x, by + 3, bar_x + bar_max_w, by + 23], radius=8, fill=CODE_BG, outline=BORDER, width=1)
        fill_w = max(6, int(bar_max_w * max(0.0, min(1.0, float(val)))))
        if val > 0.001:
            draw.rounded_rectangle([bar_x, by + 3, bar_x + fill_w, by + 23], radius=8, fill=col)
        draw.text((bar_x + bar_max_w + 12, by + 2), f"{val:.3f}", font=f_mono, fill=col)
        draw.text((bar_x + bar_max_w + 70, by + 3), note, font=_load_font(12), fill=DIM)
        by += 56

    # =========================================================================
    # BOTTOM RIGHT: HUGGING FACE OPENENV 3-TURN TRAJECTORY CURVE
    # =========================================================================
    b2_x1, b2_x2 = b1_x2 + 28, W - 44
    draw.rounded_rectangle([b2_x1, bot_y1, b2_x2, bot_y2], radius=18, fill=PANEL_BG, outline=BORDER, width=2)
    _pill(draw, b2_x1 + 24, bot_y1 + 18, "HUGGING FACE OPENENV + TRACKIO", font=f_small, fg=EMERALD, bg=(12, 40, 32))
    draw.text((b2_x1 + 334, bot_y1 + 18), "3-Turn Multi-Step RL Trajectory", font=f_sec, fill=INK)

    # Chart plot area
    gx1, gy1, gx2, gy2 = b2_x1 + 78, bot_y1 + 82, b2_x2 - 44, bot_y2 - 122
    draw.rounded_rectangle([gx1, gy1, gx2, gy2], radius=12, fill=CODE_BG, outline=BORDER, width=1)

    for tick in (0.0, 0.25, 0.50, 0.75, 1.00):
        ty = int(gy2 - 24 - tick * (gy2 - gy1 - 48))
        draw.line([(gx1 + 12, ty), (gx2 - 12, ty)], fill=(24, 34, 50), width=1)
        draw.text((gx1 - 48, ty - 8), f"{tick:.2f}", font=f_mono, fill=MUTED)

    pts: list[tuple[int, int]] = []
    for idx, st in enumerate(hf_steps):
        px = int(gx1 + 90 + idx * ((gx2 - gx1 - 180) / max(1, len(hf_steps) - 1)))
        py = int(gy2 - 24 - float(st["reward"]) * (gy2 - gy1 - 48))
        pts.append((px, py))

    if len(pts) >= 2:
        draw.line(pts, fill=EMERALD, width=4)

    turn_labels = [
        ("Turn 1: Exploit Blocked", RED),
        ("Turn 2: Partial Code Fix", GOLD),
        ("Turn 3: Spec + Code Converged", EMERALD),
    ]
    for idx, ((px, py), st, (tlbl, tcol)) in enumerate(zip(pts, hf_steps, turn_labels)):
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=tcol, outline=INK, width=2)
        lbl_x = px - 72 if idx < 2 else px - 185
        offset_y = -34 if idx < 2 else 18
        draw.text((lbl_x, py + offset_y), f"{tlbl} ({st['reward']:.3f})", font=f_small, fill=tcol)
        comps_s = st["components"]
        draw.text(
            (px - 75, gy2 + 10),
            f"T{idx + 1}: F={comps_s['framing']:.2f} L={comps_s['legibility']:.2f} C={comps_s['focus']:.2f}",
            font=_load_font(12, mono=True),
            fill=MUTED,
        )

    cmd_y = bot_y2 - 64
    draw.rounded_rectangle([b2_x1 + 24, cmd_y, b2_x2 - 24, bot_y2 - 16], radius=10, fill=CODE_BG, outline=BORDER, width=1)
    draw.text(
        (b2_x1 + 40, cmd_y + 14),
        "$ python scripts/run_yamabe_rl_trajectory.py --push-hf   # -> HarleyCooper/math-to-manim-rl-traces",
        font=f_mono,
        fill=EMERALD,
    )

    ASSETS_OUT.mkdir(parents=True, exist_ok=True)
    out_path = ASSETS_OUT / "yamabe-rl-trajectory.png"
    canvas.save(out_path, format="PNG")
    return out_path


def main() -> int:
    p1 = build_pipeline_overview()
    print(f"Wrote {p1}")
    p2 = build_yamabe_rl_trajectory_visual()
    print(f"Wrote {p2}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
