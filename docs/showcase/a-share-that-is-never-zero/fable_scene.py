"""CollatzDensityLadder: a Fable film in 6 acts, 179 s.

Title: A Share That Is Never Zero

Written act by act by the Fable pipeline (fable.acts) and joined here.
Render one act alone with the environment variable FABLE_ACT, for example FABLE_ACT=3.
"""

from manim import *
import json as _json
import os
import re as _re
import sys as _sys
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'CollatzDensityLadder',
 'acts': [{'n': 1, 'title': 'One rule, one path', 'seconds': 25.2},
          {'n': 2, 'title': 'What the paper states', 'seconds': 34.2},
          {'n': 3, 'title': 'Impossibly small, and the ladder', 'seconds': 35.2},
          {'n': 4, 'title': 'Walk backward to a seed', 'seconds': 35.2},
          {'n': 5, 'title': 'Fewer terms weigh more', 'seconds': 26.2},
          {'n': 6, 'title': 'Status and credit', 'seconds': 23.2}]}
# <<< PLAN

# >>> LOOK
LOOK = {'name': 'Night Observatory',
 'mood': 'A dark, quiet observatory of numbers where a few warm gold lights carry the idea '
         'and everything else stays cool, dim and deep.',
 'palette': {'background': '#070a12',
             'text': '#f3f1ea',
             'accent': '#f5b942',
             'accent2': '#4fb6ec',
             'good': '#63d39a',
             'warn': '#ff6f61',
             'muted': '#8f9ab2'},
 'typography': {'text_font': 'Segoe UI',
                'mono_font': 'Cascadia Mono',
                'headline_size': 60,
                'caption_size': 32,
                'label_size': 26},
 'camera': {'max_zoom': 3.5, 'max_orbit_rate': 0.1, 'move_seconds': 2.2, 'max_phi': 72.0},
 'symbols': [{'symbol': '253',
              'role': 'accent',
              'meaning': 'the new exponent on top of the tower; the gold of the K = 8 '
                         'result'},
             {'symbol': '2560',
              'role': 'muted',
              'meaning': 'the old exponent of the first routing paper; quiet, it is what '
                         'was left behind'},
             {'symbol': 'N',
              'role': 'accent2',
              'meaning': 'the size of the window; the same blue as the two gates'},
             {'symbol': 'K',
              'role': 'warn',
              'meaning': 'the name of a rung: the top of the taller tower'},
             {'symbol': '3^{q}',
              'role': 'good',
              'meaning': 'the modulus of the remainders; the same green as the ring of '
                         'lamps'}],
 'set_pieces': {'1': 'Square columns of dim blue glass (accent2, low opacity) stand on a '
                     'dark floor with a faint muted grid; the tallest column is about half '
                     'the frame height and the ridge runs away from the camera so the last '
                     'column, 1, is deepest. Odd columns glow gold (accent), even columns '
                     'stay quiet blue, the peak flares once in warn. Camera low at first '
                     '(phi near 70), then rising to about 60 degrees; the extra ridges and '
                     'the question mark are muted and fade into the fog.',
                '2': 'A 20 by 20 field of small matte spheres on a muted floor grid '
                     'between two thin gates of blue light (accent2); threads above the '
                     'points are hair-thin and muted, the ceiling sheet is a very faint '
                     'text-coloured plane. Fast points turn gold (accent), slow ones stay '
                     'muted and small. The theorem stands behind the field as a flat lit '
                     'wall with a faint dark backing plate; the camera looks down at about '
                     '55 degrees over the field, then faces the wall almost head-on to '
                     'read it.',
                '3': 'Eight towers of stacked translucent cubes on a staircase that climbs '
                     'away into the dark, each step one cube lower and nearer; far towers '
                     'are muted and small, the nearest tower, K = 8, is gold (accent) and '
                     'the only bright one. The two certificate rungs, 94 and 72, are '
                     'wireframe outlines in muted, the rung 12 is solid muted. The digit '
                     'ribbon and digit stream are small text-coloured glyphs that fade '
                     'with depth; the camera flies down the stairs at about 60 degrees and '
                     'never looks straight down.',
                '4': 'A tree of thin glowing tubes in accent2 grows up and out from a '
                     'white root sphere, about four units tall, with small sphere nodes; '
                     'dead-end nodes are muted and half size. A flat horizontal ring of '
                     'six lamps surrounds it at mid height: unlit lamps are muted, lit '
                     'lamps and their beams are green (good), the seed node pulses gold '
                     '(accent). The camera orbits slowly at about 65 degrees and then '
                     'lifts to about 20 degrees from vertical so the ring reads as a '
                     'clock; the outer rings of the last beat are muted and fade into the '
                     'dark.',
                '5': 'Three rows of translucent slabs hang at three depths, about one unit '
                     'apart, slab length equal to the term; all slabs are accent2 and only '
                     'their opacity changes: the two-term row is bright, the six-term row '
                     'is faint but still visible. The corridor of slabs is muted with a '
                     'single gold slab nearest the camera. The two towers at the end reuse '
                     'the cubes of act 3: old tower muted with 2560 on top, new tower gold '
                     'with 253 on top; camera at about 60 degrees, moving sideways to open '
                     'the depth.',
                '6': 'A tall wall of Lean code curved gently around the camera, mono text '
                     'in muted with the theorem lines in text colour and the theorem name '
                     'in gold (accent); a faint dark backing keeps it readable. Name '
                     'plates are flat dark cards with a thin accent2 edge and '
                     'text-coloured writing, floating one unit in front of the wall, never '
                     'overlapping one another. Camera nearly level (phi 70 to 72), gliding '
                     'along the wall, then pulling straight back through the earlier set '
                     'pieces, which are all dimmed to muted except the column 1 and the '
                     'question mark.'},
 'rules': ['Use only the seven palette roles; change brightness with opacity, never with a '
           'new colour.',
           'Gold (accent) is for the result only: fast numbers, the seed, 253, the K = 8 '
           'rung. At most one gold focus per shot.',
           'Never more than one formula card on screen at a time; it sits on a faint dark '
           'backing plate, facing the camera.',
           'Captions stay fixed at the bottom of the frame in the text colour, one line '
           'when possible, never over a formula.',
           'Labels sit outside the solids, face the camera, and connect with a thin muted '
           'leader line.',
           'When the camera reads a formula, the part being read keeps its colour and the '
           'rest dims to muted; then all returns.',
           'Names are typed with their accents in the text font: Yaël Dillies, '
           'Plünnecke–Petridis. Never replace a letter.',
           'Lean code uses the mono font; a character it lacks (ℕ, ℝ, ⌊ ⌋, ∀, ∧) is set in '
           'Cambria Math or LaTeX, never left as a box.',
           "Words that mark status ('stated', 'announced', 'our own count', "
           "'illustration', 'about') are muted small tags, always visible beside their "
           'number.',
           'Every camera move is slow and eased; one move at a time, and the camera rests '
           'while a caption changes.']}
# <<< LOOK

# >>> NUMBERS
NUMBERS = {'c_ordinary': '10.42818',
 'c_syracuse': '3.47606',
 'c_ordinary_short': '10.43',
 'c_syracuse_short': '3.48',
 'orbit7_start': '7',
 'orbit7_path': '7, 22, 11, 34, 17, 52, 26, 13, 40, 20, 10, 5, 16, 8, 4, 2, 1',
 'orbit7_steps': '16',
 'orbit7_syracuse_path': '7, 11, 17, 13, 5, 1',
 'orbit7_syracuse_steps': '5',
 'orbit7_peak': '52',
 'orbit7_limit_ordinary': '20',
 'orbit7_limit_syracuse': '6',
 'orbit27_steps': '111',
 'orbit27_syracuse_steps': '41',
 'orbit27_peak': '9232',
 'orbit27_limit_ordinary': '34',
 'orbit27_limit_syracuse': '11',
 'window_n': '1000',
 'window_low': '200',
 'window_odd_total': '400',
 'window_fast_count': '236',
 'exp_new': '253',
 'exp_old': '2560',
 'two_pow_253': '14474011154664524427946373126085988481658748083205070504932198000989141204992',
 'two_pow_253_digits': '77',
 'two_pow_253_sci': '1.44 \\times 10^{76}',
 'denominator_digit_count': '4357111515129077241233214462616302249562935546119199448193043324542572611133',
 'denominator_digit_count_sci': '4.35 \\times 10^{75}',
 'denominator_digit_count_digits': '76',
 'write_rate_digits_per_second': '1000000000',
 'write_years_sci': '1.38 \\times 10^{59}',
 'first_n_with_one': '2^(2^253)',
 'k_new': '8',
 'k_old': '12',
 'two_pow_7': '128',
 'two_pow_8': '256',
 'ladder': '163, 156, 116, 94, 87, 72, 12, 8',
 'ladder_rungs': '8',
 'k_top': '163',
 'k_163': '163',
 'k_156': '156',
 'k_116': '116',
 'k_94': '94',
 'k_87': '87',
 'k_72': '72',
 'k_12': '12',
 'k_8': '8',
 'c_ordinary_old': '10.46',
 'c_syracuse_old': '3.4881',
 'q_log2': '121.58',
 'q_lau_log2': '162.11',
 'q_min_exponent': '121',
 'q_max_exponent': '122',
 'steps_per_block': '62',
 'valuation_constant': '252',
 'old_blocks_exponent': '1268',
 'halvings_log2': '251.14',
 'exponent_needed_log2': '252.73',
 'tree_modulus': '9',
 'tree_unit_classes': '6',
 'tree_depth': '3',
 'tree_a_max': '8',
 'tree_level1': '5, 21, 85',
 'tree_level2': '3, 13, 53, 113, 213, 453, 1813, 7253',
 'tree_level3_count': '20',
 'tree_class1_seed': '1',
 'tree_class1_depth': '0',
 'tree_class1_path': '1',
 'tree_class2_seed': '1109',
 'tree_class2_depth': '3',
 'tree_class2_path': '1, 5, 13, 1109',
 'tree_class4_seed': '85',
 'tree_class4_depth': '1',
 'tree_class4_path': '1, 85',
 'tree_class5_seed': '5',
 'tree_class5_depth': '1',
 'tree_class5_path': '1, 5',
 'tree_class7_seed': '277',
 'tree_class7_depth': '3',
 'tree_class7_path': '1, 5, 13, 277',
 'tree_class8_seed': '53',
 'tree_class8_depth': '2',
 'tree_class8_path': '1, 5, 53',
 'tree_units_lit_depth1': '3',
 'tree_units_lit_depth2': '4',
 'tree_units_lit_depth3': '6',
 'inv_1_a4': '5',
 'inv_5_a3': '13',
 'terms_target': '48',
 'terms_form1': '32 + 16',
 'terms_count1': '2',
 'terms_weight1': '1/4',
 'terms_form2': '16 + 16 + 8 + 8',
 'terms_count2': '4',
 'terms_weight2': '1/16',
 'terms_form3': '8 + 8 + 8 + 8 + 8 + 8',
 'terms_count3': '6',
 'terms_weight3': '1/64'}
# <<< NUMBERS

# >>> NAMES
NAMES = ['Rahil Banthia',
 'Kenny Lau',
 'Axiom Math',
 'Lech Mazur',
 'I. A. Shaik',
 'Cinna Davis',
 'Giorgis Petridis',
 'Yaël Dillies',
 'George Shakan',
 'Terence Tao',
 'J. C. Lagarias',
 'Plünnecke–Petridis inequality',
 'Collatz conjecture',
 'Syracuse map',
 'Lean 4',
 'Mathlib',
 'OpenAI GPT',
 'Codex',
 'Anthropic Claude Opus',
 'collatz-density',
 'collatz-density-local',
 'CollatzPositiveDensity']
# <<< NAMES

# Colours by role. An act uses these names and never a hex value.
_PAL = LOOK.get("palette") or {}
BG = _PAL.get("background", "#0c0c0b")
INK = _PAL.get("text", "#faf9f5")
ACCENT = _PAL.get("accent", "#d97757")
ACCENT2 = _PAL.get("accent2", "#6a9bcc")
GOOD = _PAL.get("good", "#788c5d")
WARN = _PAL.get("warn", "#d4a27f")
MUTED = _PAL.get("muted", "#b0aea5")
GRAY = MUTED
#: Role name of the look bible -> colour.
ROLE = {"background": BG, "text": INK, "accent": ACCENT, "accent2": ACCENT2,
        "good": GOOD, "warn": WARN, "muted": MUTED}

# Type.
_TYPE = LOOK.get("typography") or {}
TEXT_FONT = str(_TYPE.get("text_font") or "")
HEADLINE_SIZE = int(_TYPE.get("headline_size") or 64)
CAPTION_SIZE = int(_TYPE.get("caption_size") or 30)
LABEL_SIZE = int(_TYPE.get("label_size") or 26)

# Camera limits.
_CAM = LOOK.get("camera") or {}
MAX_ZOOM = float(_CAM.get("max_zoom", 3.0))
MAX_ORBIT_RATE = float(_CAM.get("max_orbit_rate", 0.12))
MOVE_SECONDS = float(_CAM.get("move_seconds", 2.0))
MAX_PHI = float(_CAM.get("max_phi", 75.0))

STATION_GAP = 18.0
FLY_TIME = 2.0
CLEAR_TIME = 1.2
SETUP_FRAMES = 4
LIGHT_DIR = np.array([-0.55, -0.65, 0.52])
MONO_FONTS = ["Cascadia Mono", "DejaVu Sans Mono", "Consolas", "Liberation Mono", "Courier New"]
if _TYPE.get("mono_font"):
    MONO_FONTS = [_TYPE["mono_font"]] + [f for f in MONO_FONTS if f != _TYPE["mono_font"]]

#: File of the layout record ("" = the recorder is off).
LAYOUT_PATH = os.environ.get("FABLE_LAYOUT", "").strip()

# Unicode of Lean source that monospace fonts do not always have:
# (LaTeX, height in cells or None to fit the cell width, vertical offset in cells).
LEAN_GLYPHS = {
    "∀": (r"\forall", 1.2, 0.10), "∃": (r"\exists", 1.2, 0.10),
    "ℕ": (r"\mathbb{N}", 1.2, 0.10), "ℤ": (r"\mathbb{Z}", 1.2, 0.10),
    "ℚ": (r"\mathbb{Q}", 1.35, 0.03), "ℝ": (r"\mathbb{R}", 1.2, 0.10),
    "ℂ": (r"\mathbb{C}", 1.2, 0.10), "→": (r"\to", None, -0.05),
    "←": (r"\leftarrow", None, -0.05), "↔": (r"\leftrightarrow", None, -0.05),
    "↦": (r"\mapsto", None, -0.05), "≤": (r"\le", 1.0, -0.02),
    "≥": (r"\ge", 1.0, -0.02), "≠": (r"\ne", 1.1, 0.0),
    "∏": (r"\prod", 1.45, 0.08), "∑": (r"\sum", 1.45, 0.08),
    "∈": (r"\in", 0.95, -0.03), "∉": (r"\notin", 1.2, 0.0),
    "⊆": (r"\subseteq", 1.0, -0.02), "∧": (r"\land", 0.95, -0.03),
    "∨": (r"\lor", 0.95, -0.03), "¬": (r"\neg", None, -0.05),
    "×": (r"\times", 0.8, -0.05), "·": (r"\cdot", 0.2, 0.0),
    "∞": (r"\infty", None, -0.05), "∘": (r"\circ", 0.5, -0.05),
    "↑": (r"\uparrow", 1.2, 0.05), "√": (r"\surd", 1.3, 0.05),
    "⟨": (r"\langle", 1.4, 0.05), "⟩": (r"\rangle", 1.4, 0.05),
    "‖": (r"\|", 1.4, 0.05), "∣": (r"\mid", 1.4, 0.05),
    "∥": (r"\parallel", 1.4, 0.05), "≃": (r"\simeq", None, -0.05),
    "≅": (r"\cong", None, -0.02), "≈": (r"\approx", None, -0.05),
    "≡": (r"\equiv", None, -0.05), "⊕": (r"\oplus", 1.0, -0.02),
    "⊗": (r"\otimes", 1.0, -0.02), "⊤": (r"\top", 1.1, 0.05),
    "⊥": (r"\bot", 1.1, 0.05), "∅": (r"\emptyset", 1.2, 0.05),
    "∫": (r"\int", 1.6, 0.05), "∂": (r"\partial", 1.2, 0.08),
    "⌊": (r"\lfloor", 1.4, 0.05),
    "⌋": (r"\rfloor", 1.4, 0.05), "⌈": (r"\lceil", 1.4, 0.05),
    "⌉": (r"\rceil", 1.4, 0.05), "⁻": (r"{}^{-}", 0.25, 0.55),
    "¹": (r"{}^{1}", 0.7, 0.45), "²": (r"{}^{2}", 0.7, 0.45),
    "³": (r"{}^{3}", 0.7, 0.45), "₀": (r"{}_{0}", 0.7, -0.45),
    "₁": (r"{}_{1}", 0.7, -0.45), "₂": (r"{}_{2}", 0.7, -0.45),
    "α": (r"\alpha", 0.8, -0.10), "β": (r"\beta", 1.3, 0.0),
    "γ": (r"\gamma", 1.1, -0.25), "δ": (r"\delta", 1.2, 0.08),
    "ε": (r"\varepsilon", 0.8, -0.10), "ζ": (r"\zeta", 1.3, 0.0),
    "θ": (r"\theta", 1.2, 0.08), "κ": (r"\kappa", 0.8, -0.10),
    "λ": (r"\lambda", 1.2, 0.08), "μ": (r"\mu", 1.1, -0.25),
    "ν": (r"\nu", 0.8, -0.10), "π": (r"\pi", 0.8, -0.10),
    "ρ": (r"\rho", 1.1, -0.25), "σ": (r"\sigma", 0.8, -0.10),
    "τ": (r"\tau", 0.8, -0.10), "φ": (r"\varphi", 1.1, -0.25),
    "χ": (r"\chi", 1.1, -0.25), "ψ": (r"\psi", 1.3, 0.0),
    "ω": (r"\omega", 0.8, -0.10), "Γ": (r"\Gamma", 1.2, 0.10),
    "Δ": (r"\Delta", 1.2, 0.10), "Λ": (r"\Lambda", 1.2, 0.10),
    "Σ": (r"\Sigma", 1.2, 0.10), "Ω": (r"\Omega", 1.2, 0.10),
    "ℙ": (r"\mathbb{P}", 1.2, 0.10), "\U0001d53d": (r"\mathbb{F}", 1.2, 0.10),
    "\U0001d538": (r"\mathbb{A}", 1.2, 0.10), "\U0001d4de": (r"\mathcal{O}", 1.2, 0.10),
}


def _act_order(n):
    return [a["n"] for a in PLAN["acts"]].index(n)


def station(n):
    """World centre of the station of act ``n``."""
    return np.array([STATION_GAP * _act_order(n), 0.0, 0.0])


def _chosen_acts():
    """Act numbers from ``FABLE_ACT`` ("3", "3,5" or "2-4"); empty set: all acts."""
    out = set()
    for piece in os.environ.get("FABLE_ACT", "").split(","):
        piece = piece.strip()
        if "-" in piece:
            a, b = piece.split("-", 1)
            out.update(range(int(a), int(b) + 1))
        elif piece:
            out.add(int(piece))
    return out


# ---------------------------------------------------------------- numbers
def N(id):
    """The value text of the number ``id`` of numbers.json, e.g. ``N("pairs")``.

    Use it for every computed number that an act shows. A missing id raises
    ``KeyError``: add the number to film_numbers.py; do not type the value.
    """
    try:
        return str(NUMBERS[id])
    except KeyError:
        known = ", ".join(sorted(str(key) for key in NUMBERS)) or "none"
        raise KeyError(f"number id {id!r} is not in numbers.json (known ids: {known}). "
                       "Compute it in film_numbers.py; do not type the value.") from None


def _num_tex(value):
    """LaTeX of a value text: digit groups, powers of ten, escaped specials."""
    text = str(value).strip()
    whole = _re.fullmatch(r"([+-]?)(\d+)", text)
    if whole and len(whole.group(2)) > 4:
        digits = whole.group(2)
        head = len(digits) % 3 or 3
        groups = [digits[:head]] + [digits[k:k + 3] for k in range(head, len(digits), 3)]
        return whole.group(1) + r"\,".join(groups)
    power = _re.fullmatch(r"([+-]?\d+(?:\.\d+)?)[eE]([+-]?\d+)", text)
    if power:
        return power.group(1) + r" \times 10^{" + str(int(power.group(2))) + "}"
    if "\\" not in text:
        for ch in "%#&_$":
            text = text.replace(ch, "\\" + ch)
    return text


def colour_symbols(mathtex):
    """Give each symbol of the look bible its colour. Returns ``mathtex``.

    A symbol gets its colour when it is a part of its own:
    ``MathTex(r"\\theta", "=", r"\\frac{s}{r}")`` colours ``\\theta``;
    ``MathTex(r"\\theta = \\frac{s}{r}")`` has one part and stays as it is.
    A formula with no such part is not changed. Failures are ignored.
    """
    for entry in LOOK.get("symbols") or []:
        try:
            symbol = str(entry["symbol"])
            colour = ROLE[entry["role"]]
            spellings = {symbol}
            for tex, _ in getattr(mathtex, "matched_strings_and_ids", None) or []:
                if tex.strip() == symbol.strip():
                    spellings.add(tex)
            for tex in spellings:
                mathtex.set_color_by_tex(tex, colour)
        except Exception:
            pass
    return mathtex


# ---------------------------------------------------------------- opacity, glow
def _scale_opacity(mob, k):
    for x in mob.family_members_with_points():
        if not hasattr(x, "base_op"):
            x.base_op = (x.get_fill_opacity(), x.get_stroke_opacity())
        fill, stroke = x.base_op
        x.set_fill(opacity=fill * k)
        x.set_stroke(opacity=stroke * k)
    return mob


def dim(mob, k=0.25):
    """Animation: scale every opacity of ``mob`` to ``k`` times its first value.

    ``dim(m, 1.0)`` restores it. Use it for "dim the rest" before a zoom.
    """
    for x in mob.family_members_with_points():
        if not hasattr(x, "base_op"):
            x.base_op = (x.get_fill_opacity(), x.get_stroke_opacity())
    return ApplyFunction(lambda m: _scale_opacity(m, k), mob)


def glow(mob, color=None, widths=((6, 0.25), (12, 0.10))):
    """Stroke copies behind ``mob`` (a VGroup): the emphasis layer."""
    layers = VGroup()
    for width, opacity in widths:
        copy = mob.copy()
        copy.set_fill(opacity=0)
        copy.set_stroke(color or mob.get_color(), width=width, opacity=opacity)
        layers.add(copy)
    layers.shift(IN * 0.01)
    layers.fable_kind = "skip"  # layout recorder: a glow is not text
    return layers


# ---------------------------------------------------------------- text
_FONT = []


def _text_font():
    """The look's text font when it is installed, else "" (Manim's default font)."""
    if not _FONT:
        name = TEXT_FONT
        if name:
            try:
                import manimpango

                have = {f.lower(): f for f in manimpango.list_fonts()}
                found = have.get(name.lower(), "")
                if not found:
                    print(f"fable_kit: the font {name!r} is not installed; "
                          "the default font is used", file=_sys.stderr)
                name = found
            except Exception:
                pass
        _FONT.append(name)
    return _FONT[0]


def _plain_text(text, **kw):
    """A ``Text`` in the look's font (when the look names one that is installed)."""
    font = _text_font()
    if font and "font" not in kw:
        kw["font"] = font
    return Text(text, **kw)


def _mixed_line(line, size, color, kw, cw, gap):
    """One line as ``Text`` runs and MathTex symbols on one baseline (see ``_words``).

    ``gap`` is the space between two "|" struts that touch: the two side
    bearings of the strut, which are not a part of the run.
    """
    row = VGroup()
    cursor = 0.0
    pad = 0.08 * cw
    start = None
    for i, ch in enumerate(line + "\0"):
        special = ch in LEAN_GLYPHS
        if (special or ch == "\0") and start is not None:
            # Struts at both ends keep the spaces at the ends of the run.
            piece = _plain_text("|" + line[start:i] + "|", font_size=size, color=color, **kw)
            glyphs = list(piece.submobjects)
            first, last = glyphs[0], glyphs[-1]
            left, right = first.get_right()[0], last.get_left()[0]
            if len(glyphs) > 2:
                body = VGroup(*glyphs[1:-1])
                body.shift(np.array([cursor - left - gap / 2.0, -first.get_center()[1], 0.0]))
                row.add(*body.submobjects)
            cursor += max(0.0, right - left - gap)
            start = None
        if special:
            tex, cell_height, dy = LEAN_GLYPHS[ch]
            m = MathTex(tex, color=color)
            if cell_height is None:
                m.scale_to_fit_width(0.95 * cw)
            else:
                m.scale_to_fit_height(cell_height * cw)
            m.move_to(np.array([cursor + pad + m.width / 2.0, dy * cw, 0.0]))
            row.add(m)
            cursor += m.width + 2.0 * pad
        elif ch != "\0" and start is None:
            start = i
    return row


def _mixed_text(text, size, color, kw):
    cap = _plain_text("M", font_size=size, **kw).height
    cw = 0.86 * cap  # the cell width of a monospace font with this cap height
    bars = _plain_text("||", font_size=size, **kw).submobjects
    gap = bars[1].get_left()[0] - bars[0].get_right()[0] if len(bars) == 2 else 0.0
    block = VGroup()
    for r, line in enumerate(text.split("\n")):
        row = _mixed_line(line, size, color, kw, cw, gap)
        row.shift(DOWN * 2.1 * cw * r)
        if len(row.submobjects) > 0:
            block.add(row)
    if len(block.submobjects) == 0:
        raise ValueError("no glyphs")
    block.move_to(ORIGIN)
    return block


def _words(text, size, color, **kw):
    """Text in the look's font; the characters of ``LEAN_GLYPHS`` are set with MathTex.

    Text with no such character is one plain ``Text``. If the mixed setting
    fails, the result is a plain ``Text`` as well.
    """
    text = str(text)
    made = None
    if any(ch in LEAN_GLYPHS for ch in text):
        try:
            made = _mixed_text(text, size, color, kw)
        except Exception:
            made = None
    if made is None:
        made = _plain_text(text, font_size=size, color=color, **kw)
    made.fable_kind = "text"
    made.fable_text = text
    made.fable_size_ref = (float(size), float(made.height))
    return made


_MONO = []


def _mono_metrics():
    if not _MONO:
        import manimpango

        have = set(manimpango.list_fonts())
        font = next((f for f in MONO_FONTS if f in have), None)
        kw = dict(font_size=24, disable_ligatures=True)
        if font:
            kw["font"] = font
        probe = Text("M" * 20, **kw)
        _MONO.append((font, probe.width / 20.0))
    return _MONO[0]


def _mono_run(text, cw, color):
    """``text`` (no leading space) as monospace glyphs, with a strut for alignment."""
    font, advance = _mono_metrics()
    kw = dict(font_size=24, color=color, disable_ligatures=True)
    if font:
        kw["font"] = font
    t = Text("|" + text, **kw)
    t.scale(cw / advance)
    return VGroup(*t[1:]), t[0]


def lean_line(text, cw=0.16, color=None):
    """One line of Lean source on a monospace grid, in the floor plane.

    Column ``c`` is centred at ``x = (c + 0.5) * cw`` and the line is at
    ``y = 0``; move the returned VGroup as a whole. Symbols that monospace
    fonts do not have (see ``LEAN_GLYPHS``) are set with MathTex. The group
    has ``cells``: a dict from column to the glyph mobject, and
    ``span(sub)``: the VGroup of the glyphs of the first occurrence of
    ``sub`` (empty if it is not found).
    """
    color = color or INK
    row = VGroup()
    cells = {}
    start = None
    for i, ch in enumerate(text + "\0"):
        special = ch in LEAN_GLYPHS
        if (special or ch == "\0") and start is not None:
            run = text[start:i]
            if run.strip():
                lead = len(run) - len(run.lstrip())
                body = run.strip()
                glyphs, strut = _mono_run(body, cw, color)
                glyphs.shift(np.array([(start + lead - 0.5) * cw, 0.0, 0.0]) - strut.get_center())
                visible = [j for j, c in enumerate(body) if not c.isspace()]
                if len(visible) == len(glyphs):
                    for j, g in zip(visible, glyphs):
                        cells[start + lead + j] = g
                row.add(*glyphs)
            start = None
        if special:
            tex, cell_height, dy = LEAN_GLYPHS[ch]
            m = MathTex(tex, color=color)
            if cell_height is None:
                m.scale_to_fit_width(0.95 * cw)
            else:
                m.scale_to_fit_height(cell_height * cw)
                if m.width > 1.15 * cw:
                    m.scale_to_fit_width(1.15 * cw)
            m.move_to(np.array([(i + 0.5) * cw, dy * cw, 0.0]))
            cells[i] = m
            row.add(m)
        elif ch != "\0" and start is None:
            start = i
    row.cells = cells
    row.source = text
    # Layout recorder: the line is one text box; a cell is 0.6 of the type size.
    row.fable_kind = "text"
    row.fable_size_ref = (160.0 * cw, float(row.height))

    def span(sub, _row=row):
        at = _row.source.find(sub)
        if at < 0:
            return VGroup()
        return VGroup(*[_row.cells[c] for c in range(at, at + len(sub)) if c in _row.cells])

    row.span = span
    return row


def lean_block(lines, cw=0.16, pitch=None, color=None):
    """Lines of Lean source, one ``lean_line`` each, ``pitch`` apart (default 2.1 cw).

    Returns a VGroup with ``rows`` (the list of line groups, same order).
    Empty lines keep their row.
    """
    pitch = pitch or 2.1 * cw
    block = VGroup()
    rows = []
    for r, text in enumerate(lines):
        row = lean_line(text, cw=cw, color=color)
        row.shift(DOWN * pitch * r)
        rows.append(row)
        block.add(row)
    block.rows = rows
    return block


# ---------------------------------------------------------------- layout recorder
def _layout_classes(*names):
    return tuple(c for c in (globals().get(name) for name in names) if isinstance(c, type))


_LAY_TEXT = _layout_classes("Text", "MarkupText", "Paragraph")
_LAY_TEX = _layout_classes("SingleStringMathTex", "MathTex", "Tex", "DecimalNumber")
try:  # the parts of a MathTex (Manim 0.20 and later)
    from manim.mobject.text.tex_mobject import MathTexPart as _MathTexPart

    _LAY_TEX = _LAY_TEX + (_MathTexPart,)
except Exception:
    pass


def _tag(group, tag, kind, text, body=None, box=None, cover=False):
    """Mark a group that the kit made as ONE box of the layout record."""
    group.fable_kind = kind
    group.fable_tag = tag
    group.fable_text = str(text or "")
    if body is not None:
        group.fable_body = body  # the part with the type: opacity and size come from it
    if box is not None:
        group.fable_box = box  # the part whose bounding box is recorded
    if cover:
        group.fable_cover = True  # a full-screen plate: it hides everything else
    return group


def _layout_kind(mob):
    kind = getattr(mob, "fable_kind", None)
    if kind:
        return kind
    if isinstance(mob, _LAY_TEXT):
        return "text"
    if isinstance(mob, _LAY_TEX):
        return "tex"
    return None


def _layout_targets(scene):
    """The text-like mobjects on screen: scene families, a text is never entered."""
    found = []
    seen = set()
    stack = list(reversed(scene.mobjects))
    while stack:
        mob = stack.pop()
        if id(mob) in seen:
            continue
        seen.add(id(mob))
        kind = _layout_kind(mob)
        if kind == "skip":
            continue
        if kind:
            found.append((mob, kind))
            continue
        stack.extend(reversed(mob.submobjects))
    return found


def _layout_opacity(mob):
    best = 0.0
    for part in mob.family_members_with_points():
        fill = float(part.get_fill_opacity())
        stroke = float(part.get_stroke_opacity()) if part.get_stroke_width() > 0 else 0.0
        best = max(best, fill, stroke)
        if best >= 1.0:
            break
    return best


def _layout_text(mob, body):
    for source in (mob, body):
        for name in ("fable_text", "original_text", "tex_string", "source"):
            value = getattr(source, name, None)
            if isinstance(value, str) and value:
                return value
        value = getattr(source, "number", None)
        if isinstance(value, (int, float)):
            return str(value)
    return ""


def _layout_type_size(body):
    """Type size of ``body`` in scene units (font size / 96), or None."""
    try:
        ref = getattr(body, "fable_size_ref", None)
        if ref and ref[1] > 0:
            return float(ref[0]) / 96.0 * float(body.height) / float(ref[1])
        size = getattr(body, "font_size", None)
        return float(size) / 96.0 if size else None
    except Exception:
        return None


def _layout_scale(cam, centre):
    """Scene units -> frame units at ``centre``: the zoom times the perspective factor."""
    step = 0.25
    points = np.array([centre, centre + step * RIGHT, centre + step * UP, centre + step * OUT],
                      dtype=float)
    flat = cam.project_points(points)
    total = 0.0
    for k in (1, 2, 3):
        delta = flat[k, :2] - flat[0, :2]
        total += float(delta[0] ** 2 + delta[1] ** 2)
    return (total / 2.0) ** 0.5 / step


def _layout_id(scene, mob, kind):
    entry = scene._lay_ids.get(id(mob))
    if entry is None or entry[1] is not mob:
        tag = getattr(mob, "fable_tag", None) or kind
        number = scene._lay_counts.get(tag, 0) + 1
        scene._lay_counts[tag] = number
        entry = (f"{tag}{number}", mob)
        scene._lay_ids[id(mob)] = entry
    return entry[0]


def _layout_box(scene, mob, kind):
    """The box of one text-like mobject in frame units, or None (empty, not visible).

    Frame units: origin at the frame centre, x to the right, y up; the visible
    frame is ``config.frame_width`` x ``config.frame_height`` (14.222 x 8.0) at
    every zoom. The box is found the way the Cairo ``ThreeDCamera`` of Manim
    0.22 places points (``ThreeDCamera.transform_points_pre_display``):

    - fixed in frame (``mob in camera.fixed_in_frame_mobjects``): the points
      are drawn as they are, so the box is the mobject's own bounding box;
    - fixed orientation (``mob in camera.fixed_orientation_mobjects``, a dict
      from mobject to a centre function): the points are drawn at
      ``points + (camera.project_point(c) - c)`` with ``c = centre function()``,
      so the box is the own bounding box moved by that vector;
    - any other mobject: ``camera.project_points`` (minus the frame centre,
      times the rotation matrix, times ``focal_distance / (focal_distance - z)``,
      times the zoom) of the 8 corners of the 3D bounding box, then min and max.

    This is right while the cached Cairo context has its origin at the frame
    centre, which the cold start of ``_begin_act`` makes sure of. The bounding
    box comes from ``get_critical_point`` with the directions (-1,-1,-1) and
    (1,1,1). ``em`` is the type size on screen: the larger of the font size
    (``font_size`` / 96) and the middle extent of the box, times the scale of
    the projection at the box centre (1 for the two fixed kinds).
    """
    cam = scene.camera
    target = getattr(mob, "fable_box", None) or mob
    body = getattr(mob, "fable_body", None) or mob
    if len(target.family_members_with_points()) == 0:
        return None
    opacity = _layout_opacity(body)
    if opacity < 0.15:
        return None
    low = np.array(target.get_critical_point(np.array([-1.0, -1.0, -1.0])), dtype=float)
    high = np.array(target.get_critical_point(np.array([1.0, 1.0, 1.0])), dtype=float)
    scale = 1.0
    if mob in cam.fixed_in_frame_mobjects or target in cam.fixed_in_frame_mobjects:
        mode = "frame"
        x0, y0, x1, y1 = low[0], low[1], high[0], high[1]
    elif mob in cam.fixed_orientation_mobjects or target in cam.fixed_orientation_mobjects:
        mode = "billboard"
        centre_of = cam.fixed_orientation_mobjects.get(mob)
        if centre_of is None:
            centre_of = cam.fixed_orientation_mobjects[target]
        centre = np.array(centre_of(), dtype=float)
        move = cam.project_point(centre) - centre
        x0, y0, x1, y1 = low[0] + move[0], low[1] + move[1], high[0] + move[0], high[1] + move[1]
    else:
        mode = "world"
        corners = np.array([[x, y, z] for x in (low[0], high[0]) for y in (low[1], high[1])
                            for z in (low[2], high[2])], dtype=float)
        flat = cam.project_points(corners)
        x0, y0 = flat[:, 0].min(), flat[:, 1].min()
        x1, y1 = flat[:, 0].max(), flat[:, 1].max()
        scale = _layout_scale(cam, (low + high) / 2.0)
    text = _layout_text(mob, body)
    lines = text.count("\n") + 1 if kind == "text" else 1
    if body is target:
        extents = sorted(float(v) for v in (high - low))
    else:  # a kit group: the type is the body, not the plate
        extents = sorted(float(v) for v in (
            np.array(body.get_critical_point(np.array([1.0, 1.0, 1.0])), dtype=float)
            - np.array(body.get_critical_point(np.array([-1.0, -1.0, -1.0])), dtype=float)))
    size = max(_layout_type_size(body) or 0.0, extents[1] / lines) * scale
    box = {"id": _layout_id(scene, mob, kind), "kind": kind, "fixed": mode == "frame",
           "mode": mode, "x0": round(float(x0), 3), "y0": round(float(y0), 3),
           "x1": round(float(x1), 3), "y1": round(float(y1), 3),
           "h": round(float(y1 - y0), 3), "opacity": round(float(opacity), 3),
           "text": " ".join(text.split())[:60], "em": round(float(size), 3), "lines": lines}
    if getattr(mob, "fable_cover", False):
        box["cover"] = True
    return box


def _layout_snapshot(scene):
    """Append one snapshot to the record of ``scene``. It never raises."""
    try:
        act = getattr(scene, "_lay_act", None)
        if act is None:
            return
        snap = {"t": round(float(scene.now()), 3), "act": act}
        try:
            cam = scene.camera
            cam.reset_rotation_matrix()
            snap["zoom"] = round(float(cam.get_zoom()), 3)
            snap["phi"] = round(float(cam.get_phi() / DEGREES), 1)
            snap["theta"] = round(float(cam.get_theta() / DEGREES), 1)
            boxes = []
            for mob, kind in _layout_targets(scene):
                try:
                    box = _layout_box(scene, mob, kind)
                except Exception as exc:
                    snap.setdefault("error", f"{type(exc).__name__}: {exc}"[:200])
                    continue
                if box is not None:
                    boxes.append(box)
            snap["boxes"] = boxes
        except Exception as exc:
            snap = {"t": snap["t"], "act": act, "error": f"{type(exc).__name__}: {exc}"[:200]}
        scene._lay.append(snap)
    except Exception:
        pass


def _layout_write(scene):
    """Write the record to ``LAYOUT_PATH``. It never raises."""
    if not LAYOUT_PATH:
        return
    try:
        with open(LAYOUT_PATH, "w", encoding="utf-8") as handle:
            _json.dump(getattr(scene, "_lay", []), handle, ensure_ascii=False)
    except Exception:
        pass


def _install_layout_recorder(cls):
    """Give ``cls`` a ``play`` and a ``wait`` that take a snapshot after each call."""

    def _recorded(name):
        def method(self, *args, **kwargs):
            self._lay_depth = getattr(self, "_lay_depth", 0) + 1
            try:
                return getattr(super(cls, self), name)(*args, **kwargs)
            finally:
                self._lay_depth -= 1
                if self._lay_depth == 0:
                    _layout_snapshot(self)

        method.__name__ = name
        return method

    cls.play = _recorded("play")
    cls.wait = _recorded("wait")


class FableKit:
    """Mixin for the film class: ``class Film(FableKit, ThreeDScene)``."""

    #: act number -> function(self). The assembler fills it.
    ACT_FUNCS = {}

    # ------------------------------------------------------------ film loop
    def construct(self):
        self.camera.background_color = BG
        self._cap = None
        self._card = None
        self._ambient = False
        self._deck_now = None
        self._lay = []
        self._lay_ids = {}
        self._lay_counts = {}
        self._lay_act = None
        chosen = _chosen_acts()
        previous = None
        for act in PLAN["acts"]:
            n = act["n"]
            if n not in self.ACT_FUNCS or (chosen and n not in chosen):
                continue
            order = _act_order(n)
            self._begin_act(act, cold=previous is None or order != previous + 1)
            self._lay_act = n
            self.ACT_FUNCS[n](self)
            self._end_act(act)
            self._lay_act = None
            previous = order
        _layout_write(self)

    def _make_deck(self, centre):
        deck = RoundedRectangle(width=15.0, height=8.4, corner_radius=0.3,
                                stroke_color=GRAY, stroke_width=1.5, stroke_opacity=0.35,
                                fill_opacity=0.0)
        deck.move_to(centre)
        return deck

    def _begin_act(self, act, cold):
        order = _act_order(act["n"])
        self.act = act
        self.S = station(act["n"])
        here = self._make_deck(self.S)
        if cold:
            # The Cairo context is made when the first VMobject is drawn and it
            # keeps the frame centre of that moment: draw one frame at the
            # origin, then go to the pose in which the act before this one ends.
            start = station(PLAN["acts"][order - 1]["n"]) if order > 0 else self.S
            anchor = Dot(ORIGIN, radius=0.02, color=BG, fill_opacity=0.05)
            self.add(anchor)
            self.wait(2.0 / config.frame_rate)
            self.remove(anchor)
            self.move_camera(phi=0, theta=-90 * DEGREES, gamma=0, zoom=1.0,
                             frame_center=start, run_time=2.0 / config.frame_rate)
            if self._deck_now is not None:
                self.remove(self._deck_now)
            self._deck_now = None
            if order > 0:
                self._deck_now = self._make_deck(start)
                self.add(self._deck_now)
        self._t0 = self.renderer.time
        self.camera.light_source.move_to(self.S + 30 * LIGHT_DIR)
        if order > 0:
            old = self._deck_now
            self.move_camera(frame_center=self.S, added_anims=[FadeIn(here)], run_time=FLY_TIME)
            if old is not None:
                self.remove(old)
        else:
            # The first act has no flight. The act clock still starts at
            # FLY_TIME, so every act function sees the same clock.
            self.play(FadeIn(here), run_time=0.5)
            self._t0 = self.renderer.time - FLY_TIME
        self._deck_now = here
        self.deck = here

    def _end_act(self, act):
        self.stop_orbit()
        self.until(float(act["seconds"]) - CLEAR_TIME)
        keep = {id(self.deck), id(self.camera._frame_center)}
        leaving = [m for m in self.mobjects
                   if id(m) not in keep and not isinstance(m, ValueTracker)]
        for m in list(self.mobjects):
            for x in m.get_family():
                x.clear_updaters()
        half = CLEAR_TIME / 2.0
        if leaving:
            self.play(*[FadeOut(m) for m in leaving], run_time=half)
        else:
            self.wait(half)
        self.remove(*[m for m in self.mobjects if id(m) not in keep])
        self.add(self.deck)
        self.deck.set_stroke(opacity=0.35)
        self.camera.fixed_in_frame_mobjects.clear()
        self.camera.fixed_orientation_mobjects.clear()
        self._cap = None
        self._card = None
        theta = self.camera.get_theta()
        turns = round((theta + 90 * DEGREES) / TAU)
        if turns:
            self.camera.theta_tracker.set_value(theta - turns * TAU)
        self.move_camera(phi=0, theta=-90 * DEGREES, gamma=0, zoom=1.0,
                         frame_center=self.S, run_time=half)

    # ------------------------------------------------------------ clock
    def now(self):
        """The act clock in seconds. It shows FLY_TIME when the act function starts."""
        return self.renderer.time - self._t0

    def until(self, t):
        """Wait until the act clock shows ``t`` seconds. No wait if it is later."""
        remaining = t - self.now()
        if remaining > 1.0 / config.frame_rate:
            self.wait(remaining)

    # ------------------------------------------------------------ space
    def at(self, x=0.0, y=0.0, z=0.0):
        """A point given relative to the centre of this act's station."""
        return self.S + np.array([x, y, z], dtype=float)

    def cam(self, center=None, phi=None, theta=None, zoom=None, run_time=None, added=(), **kw):
        """ONE ``move_camera``. Angles in degrees; ``None`` keeps a value.

        ``center`` is a world point or a mobject. ``added`` are animations
        that play during the move. The look bible limits the camera: ``zoom``
        is at most ``MAX_ZOOM``, ``phi`` at most ``MAX_PHI`` degrees, and the
        default ``run_time`` is ``MOVE_SECONDS``.
        """
        self.stop_orbit()
        args = {}
        if phi is not None:
            args["phi"] = max(-MAX_PHI, min(float(phi), MAX_PHI)) * DEGREES
        if theta is not None:
            args["theta"] = theta * DEGREES
        if zoom is not None:
            args["zoom"] = min(float(zoom), MAX_ZOOM)
        if center is not None:
            point = center.get_center() if isinstance(center, Mobject) else center
            args["frame_center"] = np.array(point, dtype=float)
        if run_time is None:
            run_time = MOVE_SECONDS
        self.move_camera(added_anims=list(added), run_time=run_time, **args, **kw)

    def zoom_to(self, target, zoom=2.5, run_time=None, added=()):
        """Top-down zoom into ``target`` (a mobject or a point).

        The default ``run_time`` is ``MOVE_SECONDS + 0.5``.
        """
        if run_time is None:
            run_time = MOVE_SECONDS + 0.5
        self.cam(center=target, phi=0, theta=-90, zoom=zoom, run_time=run_time, added=added)

    def pull_back(self, run_time=None, phi=0, theta=-90, zoom=1.0, added=()):
        """Back to the whole station. The default ``run_time`` is ``MOVE_SECONDS``."""
        self.cam(center=self.S, phi=phi, theta=theta, zoom=zoom, run_time=run_time, added=added)

    def orbit(self, rate=0.08):
        """Start ambient camera rotation (rate at most ``MAX_ORBIT_RATE``)."""
        self.stop_orbit()
        limited = min(abs(rate), MAX_ORBIT_RATE)
        if limited <= 0:
            return
        self.begin_ambient_camera_rotation(rate=limited * (1 if rate >= 0 else -1))
        self._ambient = True

    def stop_orbit(self):
        if self._ambient:
            self.stop_ambient_camera_rotation()
            self._ambient = False

    # ------------------------------------------------------------ numbers, words, formulas
    def num(self, id, **kw):
        """``MathTex`` of the number ``id`` of numbers.json, in INK.

        A whole number of more than 4 digits gets thin spaces between groups
        of three; ``3.7e+26`` becomes ``3.7 \\times 10^{26}``. ``kw`` goes to
        ``MathTex`` (``font_size``, ``color``). For the plain text use ``N(id)``.
        """
        kw.setdefault("color", INK)
        return MathTex(_num_tex(N(id)), **kw)

    def words(self, text, size=None, role="text", **kw):
        """A text in the look's font, in the floor plane, centred at the origin.

        ``size`` is a font size (default: the caption size of the look).
        ``role`` is a colour role: text, accent, accent2, good, warn, muted.
        ``kw`` goes to ``Text`` (``weight=BOLD``, ``slant=ITALIC``). The
        characters of ``LEAN_GLYPHS`` (Greek letters, arrows, quantifiers,
        blackboard letters) are safe: the kit sets them with LaTeX. Move the
        result as a whole, for example ``.move_to(self.at(0, 2))``.
        """
        if role not in ROLE:
            raise ValueError(f"unknown colour role {role!r}; use one of {', '.join(ROLE)}")
        size = kw.pop("font_size", size)
        colour = kw.pop("color", None) or ROLE[role]
        return _words(text, CAPTION_SIZE if size is None else size, colour, **kw)

    def label(self, text, at, role="text", size=None):
        """A label at the world point ``at`` that always faces the camera.

        ``text`` is a string (made with ``self.words`` at the label size of
        the look) or a ready mobject. ``at`` is a point or a mobject. The
        label keeps its size on screen at every zoom and tilt. It is
        registered and not yet visible: ``self.play(FadeIn(label))`` shows it.
        Returns the mobject.
        """
        if isinstance(text, Mobject):
            mob = text
        else:
            mob = self.words(text, size=LABEL_SIZE if size is None else size, role=role)
        point = at.get_center() if isinstance(at, Mobject) else at
        mob.move_to(np.array(point, dtype=float))
        try:
            mob.fable_tag = "label"
        except Exception:
            pass
        self.add_fixed_orientation_mobjects(mob)
        self.remove(mob)
        return mob

    def formula(self, *parts, **kw):
        """``MathTex(*parts)`` in INK with the symbol colours of the look bible.

        Give each symbol that has a colour as a part of its own:
        ``self.formula(r"\\theta", "=", r"\\frac{s}{r}")``. The result is in the
        floor plane at the origin; ``self.card(formula)`` shows it fixed in frame.
        """
        kw.setdefault("color", INK)
        return colour_symbols(MathTex(*parts, **kw))

    # ------------------------------------------------------------ fixed-in-frame text
    def fixed(self, mob):
        """Register ``mob`` as fixed in frame, not yet visible. FadeIn it afterwards."""
        self.add_fixed_in_frame_mobjects(mob)
        self.remove(mob)
        return mob

    def headline(self, text, hold=1.6, size=None, fade=0.6):
        """Full-screen plain statement: fade in, hold, fade out. Clears caption and card.

        The size is the headline size of the look; ``size`` can only raise it.
        """
        plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                          stroke_width=0, fill_color=BG, fill_opacity=0.92)
        words = _plain_text(text, font_size=max(size or HEADLINE_SIZE, HEADLINE_SIZE), color=INK,
                            weight=BOLD, line_spacing=0.9)
        if words.width > 12.6:
            words.scale_to_fit_width(12.6)
        group = self.fixed(VGroup(plate, words))
        _tag(group, "headline", "text", text, body=words, box=words, cover=True)
        self.play(FadeIn(group), *self._caption_out(), *self._card_out(), run_time=0.5)
        self.wait(hold)
        self.play(FadeOut(group), run_time=fade)
        self.remove(group)

    def _caption_out(self):
        if self._cap is None:
            return []
        old, self._cap = self._cap, None
        return [FadeOut(old)]

    def caption(self, text, run_time=0.4, added=()):
        """Lower-third plain line (at most 14 words). Replaces the caption on screen.

        ``caption(None)`` removes it.
        """
        anims = self._caption_out()
        if text:
            words = _plain_text(text, slant=ITALIC, font_size=CAPTION_SIZE, color=INK)
            if words.width > 13.0:
                words.scale_to_fit_width(13.0)
            plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                              fill_color=BG, fill_opacity=0.8)
            group = VGroup(plate, words)
            group.to_edge(DOWN, buff=0.35)
            new = self.fixed(group)
            _tag(new, "caption", "text", text, body=words)
            anims = [FadeIn(new)] + anims
            self._cap = new
        anims += list(added)
        if anims:
            self.play(*anims, run_time=run_time)

    def _card_out(self):
        if self._card is None:
            return []
        old, self._card = self._card, None
        return [FadeOut(old)]

    def card(self, *parts, run_time=0.6, added=(), **kw):
        """Formula card at the top of the frame, over a 3D set piece.

        ``parts`` are MathTex strings (or one ready mobject). Strings get INK
        and the symbol colours of the look bible (see ``self.formula``). A
        new card replaces the old one. Returns the formula mobject, so its
        parts can be coloured BEFORE the call by passing a ready MathTex.
        ``card(None)`` removes the card.
        """
        anims = self._card_out()
        body = None
        if parts and parts[0] is not None:
            body = parts[0] if isinstance(parts[0], Mobject) else self.formula(*parts, **kw)
            if body.width > 11.5:
                body.scale_to_fit_width(11.5)
            plate = SurroundingRectangle(body, buff=0.2, stroke_color=GRAY, stroke_width=1,
                                         fill_color=BG, fill_opacity=0.85)
            group = VGroup(plate, body)
            group.to_edge(UP, buff=0.35)
            new = self.fixed(group)
            _tag(new, "card", _layout_kind(body) or "other", _layout_text(body, body), body=body)
            anims = anims + [FadeIn(new)]
            self._card = new
        anims += list(added)
        if anims:
            self.play(*anims, run_time=run_time)
        return body


if LAYOUT_PATH:
    _install_layout_recorder(FableKit)

import math
import decimal
from fractions import Fraction


# ----------------------------------------------------------------------
# Act 1: One rule, one path (25.2 s)
# ----------------------------------------------------------------------
def act_01(self):
    # ------------------------------------------------------------ the mathematics
    vals = [int(s) for s in N("orbit7_path").split(",")]
    n = len(vals)
    peak_v = int(N("orbit7_peak"))
    pk = vals.index(peak_v)
    HS = 4.2 / peak_v                      # height of a column = value * HS
    W = 0.36
    R = 0.2
    P0 = np.array([-6.0, -2.6, 0.0])
    STEP = np.array([0.525, 0.2625, 0.0])

    def collatz(m):
        return m // 2 if m % 2 == 0 else 3 * m + 1

    def base(i):
        p = P0 + i * STEP
        return self.at(p[0], p[1], 0.0)

    def top(i):
        return base(i) + OUT * vals[i] * HS

    t = ValueTracker(-1.0)                 # steps done so far (column 0 rises from -1 to 0)
    show = ValueTracker(0.0)               # visibility of the counters
    glob = ValueTracker(0.0)               # 0: floor lit near the path only; 1: whole floor
    self.add(t, show, glob)

    def frac(i):
        return float(np.clip(t.get_value() - (i - 1), 0.0, 1.0))

    def make_col(i, f):
        odd = vals[i] % 2 == 1
        colour = ACCENT if odd else ACCENT2
        h = max(vals[i] * HS * f, 0.01)
        on = 1.0 if f > 0 else 0.0
        col = Prism(dimensions=[W, W, h], fill_color=colour,
                    fill_opacity=(0.8 if odd else 0.32) * on, stroke_width=1.0)
        col.set_stroke(colour, width=1.0, opacity=(0.9 if odd else 0.55) * on)
        col.move_to(base(i) + OUT * h / 2.0)
        return col

    def sphere_pos():
        tv = t.get_value()
        if tv <= 0:
            return base(0) + OUT * (vals[0] * HS * float(np.clip(tv + 1.0, 0, 1)) + R)
        k = min(int(tv), n - 2)
        s = min(tv - k, 1.0)
        a, b = top(k), top(k + 1)
        return a + (b - a) * s + OUT * (R + 0.6 * math.sin(math.pi * s))

    # ------------------------------------------------------------ floor with depth fog
    # The floor is lit near the part of the path that exists and fades into fog.
    def path_dist(p):
        a = P0[:2]
        b = a + STEP[:2] * float(np.clip(t.get_value(), 0.0, n - 1))
        ab = b - a
        den = float(ab @ ab)
        u = 0.0 if den < 1e-9 else float(np.clip((p - a) @ ab / den, 0.0, 1.0))
        return float(np.linalg.norm(p - (a + u * ab)))

    def fog_op(mid):
        pool = float(np.clip(1.0 - path_dist(mid) / 7.0, 0.0, 1.0))
        far = float(np.clip(1.0 - (mid[1] + 4.0) / 12.0, 0.3, 1.0))
        g = glob.get_value()
        if mid[0] < -7.0:                  # outside the station floor: fog only
            return 0.32 * pool * (1.0 - g)
        return 0.32 * max(pool, 0.6 * far * g)

    grid = VGroup()
    for gx in range(-9, -7):
        for gy in range(-4, 4, 2):
            seg = Line(self.at(gx, gy), self.at(gx, gy + 2))
            seg.mid = np.array([gx, gy + 1.0])
            grid.add(seg)
    for gy in range(-4, 5):
        seg = Line(self.at(-9, gy), self.at(-7, gy))
        seg.mid = np.array([-8.0, float(gy)])
        grid.add(seg)
    for gx in range(-7, 8):
        for gy in range(-4, 4, 2):
            seg = Line(self.at(gx, gy), self.at(gx, gy + 2))
            seg.mid = np.array([gx, gy + 1.0])
            grid.add(seg)
    for gy in range(-4, 5):
        for gx in range(-7, 7, 2):
            seg = Line(self.at(gx, gy), self.at(gx + 2, gy))
            seg.mid = np.array([gx + 1.0, float(gy)])
            grid.add(seg)
    for seg in grid:
        seg.set_stroke(MUTED, width=1.0, opacity=fog_op(seg.mid))
        seg.add_updater(lambda m: m.set_stroke(opacity=fog_op(m.mid)))

    # ------------------------------------------------------------ other paths (shown in beat 4)
    # Each is computed from the same rule and ends at the column 1.
    starts = []
    for s0 in range(2, 40):
        path = [s0]
        while path[-1] != 1:
            path.append(collatz(path[-1]))
        if s0 != vals[0] and max(path) <= peak_v and len(path) >= 8:
            starts.append(path)
    # Directions that keep clear of the main ridge, the line of sight and the caption.
    offsets = [103.0, 153.0, 178.0, 203.0, 283.0, 305.0, 328.0]
    starts = starts[:len(offsets)]

    one = base(n - 1)
    main_dir = math.degrees(math.atan2(-STEP[1], -STEP[0])) % 360.0
    ridges = VGroup()
    for r, path in enumerate(starts):
        ang = math.radians(main_dir + offsets[r])
        d = np.array([math.cos(ang), math.sin(ang), 0.0])
        rel = one - self.S
        reach = 6.0
        if d[0] > 1e-6:
            reach = min(reach, (6.5 - rel[0]) / d[0])
        if d[0] < -1e-6:
            reach = min(reach, (-7.0 - rel[0]) / d[0])
        if d[1] > 1e-6:
            reach = min(reach, (4.0 - rel[1]) / d[1])
        if d[1] < -1e-6:
            reach = min(reach, (-3.2 - rel[1]) / d[1])
        m = len(path) - 1                  # columns before the shared column 1
        gap = min(0.5, reach / m)
        ridge = VGroup()
        tops = [one + OUT * 1 * HS]
        for k in range(1, m + 1):
            v = path[m - k]
            foot = one + d * gap * k
            fog = 0.08 + 0.42 * max(0.0, 1.0 - gap * k / 6.0)
            post = Line(foot, foot + OUT * v * HS)
            post.set_stroke(MUTED, width=4.0, opacity=fog)
            ridge.add(post)
            tops.append(foot + OUT * v * HS)
        crest = VMobject()
        crest.set_points_as_corners(tops)
        crest.set_stroke(MUTED, width=1.5, opacity=0.22)
        ridge.add(crest)
        ridges.add(ridge)
    for x in ridges.family_members_with_points():
        x.base_op = (x.get_fill_opacity(), x.get_stroke_opacity())
        x.set_stroke(opacity=0.0)

    # ------------------------------------------------------------ columns, sphere, labels
    cols = []
    for i in range(n):
        col = make_col(i, 0.0)
        col.f_last = 0.0

        def col_upd(m, i=i):
            f = frac(i)
            if abs(f - m.f_last) > 1e-6:
                m.become(make_col(i, f))
                m.f_last = f

        col.add_updater(col_upd)
        cols.append(col)

    ball = Sphere(radius=R, resolution=(6, 8), fill_color=INK, fill_opacity=1.0,
                  checkerboard_colors=False, stroke_width=0)
    ball.move_to(sphere_pos())
    ball.add_updater(lambda m: m.move_to(sphere_pos()))

    labels = []
    for i in range(n):
        lab = self.label(str(vals[i]), top(i) + OUT * 0.7, size=28)
        if i == 0:
            # Twice the size while the number stands alone; normal size on its column.
            lab.cur_s = 1.0

            def lab0_upd(m):
                tv = t.get_value()
                big = float(np.clip(-tv, 0.0, 1.0))
                s = 1.0 + big
                m.scale(s / m.cur_s)
                m.cur_s = s
                if tv <= 0:
                    m.move_to(sphere_pos() + OUT * (0.5 + 0.1 * big))
                else:
                    m.move_to(top(0) + OUT * 0.7)

            lab0_upd(lab)
            lab.add_updater(lab0_upd)
        else:
            lab.set_opacity(0.0)
            lab.add_updater(lambda m, i=i: m.set_opacity(
                float(np.clip(2.0 * (t.get_value() - (i - 1)) - 1.0, 0.0, 1.0))))
        labels.append(lab)

    # ------------------------------------------------------------ beat 1 (2 -> 6)
    # Floor and faint ridges go in first, so every caption plate is drawn over them.
    self.add(grid, ridges)
    self.add(*cols)
    eye = base(0) + OUT * (R - 0.3)        # the sphere sits just above the frame centre
    self.cam(center=eye, phi=70, theta=-90, zoom=1.6, run_time=0.3,
             added=[FadeIn(ball), FadeIn(labels[0]),
                    self.deck.animate.set_stroke(opacity=0.0)])
    self.caption("Pick any whole number. One simple rule gives the next number.")
    self.add(*labels[1:])
    self.cam(center=eye, zoom=1.9, run_time=2.8)
    self.until(6.0)

    # ------------------------------------------------------------ beat 2 (6 -> 11)
    self.caption("Odd: triple it and add one. Even: cut it in half.")
    mid3 = base(1)
    self.cam(center=mid3 + OUT * 1.1, phi=68, theta=-90, zoom=1.36, run_time=1.0,
             added=[t.animate.set_value(0.0)])
    self.play(t.animate.set_value(1.0), run_time=1.2)
    self.wait(0.3)
    self.play(t.animate.set_value(2.0), run_time=1.2)
    self.until(11.0)

    # ------------------------------------------------------------ beat 3 (11 -> 17)
    def odd_jumps(s):
        return sum(1 for j in range(1, s + 1) if vals[j] % 2 == 1)

    def steps_now():
        return int(np.clip(math.floor(t.get_value() + 1e-6), 0, n - 1))

    NUM_X = -6.05
    ROW1, ROW2 = 3.45, 2.85
    w_steps = self.words("steps", size=26, role="muted")
    w_steps.move_to(np.array([NUM_X + 0.3 + w_steps.width / 2.0, ROW1, 0.0]))
    w_odd = self.words("jumps from odd to odd", size=26, role="muted")
    w_odd.move_to(np.array([NUM_X + 0.3 + w_odd.width / 2.0, ROW2, 0.0]))
    self.fixed(w_steps)
    self.fixed(w_odd)

    for k in range(n):
        txt = N("orbit7_steps") if k == n - 1 else str(k)
        m = self.words(txt, size=34)
        m.move_to(np.array([NUM_X - m.width / 2.0, ROW1, 0.0]))
        self.fixed(m)
        m.set_opacity(0.0)
        m.add_updater(lambda mm, k=k: mm.set_opacity(
            show.get_value() if steps_now() == k else 0.0))
        self.add(m)
    total_odd = odd_jumps(n - 1)
    for c in range(total_odd + 1):
        txt = N("orbit7_syracuse_steps") if c == total_odd else str(c)
        m = self.words(txt, size=34, role="accent")
        m.move_to(np.array([NUM_X - m.width / 2.0, ROW2, 0.0]))
        self.fixed(m)
        m.set_opacity(0.0)
        m.add_updater(lambda mm, c=c: mm.set_opacity(
            show.get_value() if odd_jumps(steps_now()) == c else 0.0))
        self.add(m)

    self.caption("The path climbs, falls, and at last lands on one.",
                 added=[FadeIn(w_steps), FadeIn(w_odd), show.animate.set_value(1.0)])
    self.cam(center=self.at(-3.0, -0.4, 1.6), phi=60, theta=-80, zoom=0.92, run_time=2.0,
             added=[t.animate(rate_func=linear).set_value(4.0)])
    self.play(t.animate(rate_func=linear).set_value(float(n - 1)), run_time=2.3)
    for col in cols:
        col.clear_updaters()
    self.play(cols[pk].animate(rate_func=there_and_back).set_fill(WARN, opacity=0.95),
              run_time=0.9)
    self.until(17.0)

    # ------------------------------------------------------------ beat 4 (17 -> 24)
    self.caption("Does every number reach one? The Collatz conjecture is still open.",
                 added=[FadeOut(w_steps), FadeOut(w_odd), show.animate.set_value(0.0)])
    self.cam(center=self.at(-0.3, -1.6, 0.1), phi=50, theta=-80, zoom=0.68, run_time=2.6,
             added=[LaggedStart(*[dim(r, 1.0) for r in ridges], lag_ratio=0.12),
                    glob.animate.set_value(1.0),
                    self.deck.animate.set_stroke(opacity=0.35)])
    qmark = self.label(self.words("?", size=130, role="muted"), self.at(4.2, 3.8, 1.9))
    self.play(FadeIn(qmark), run_time=0.9)
    self.orbit(0.04)
    self.until(24.0)


# ----------------------------------------------------------------------
# Act 2: What the paper states (34.2 s)
# ----------------------------------------------------------------------
def act_02(self):
    # ------------------------------------------------------------ the count
    c_ord = float(N("c_ordinary"))
    c_syr = float(N("c_syracuse"))
    n_hi = int(N("window_n"))
    n_lo = int(N("window_low"))
    odds = [n for n in range(n_lo + 1, n_hi) if n % 2 == 1]
    side = int(round(math.sqrt(len(odds))))

    def a02_steps(n):
        a = 0  # ordinary steps
        b = 0  # odd-to-odd (Syracuse) steps
        while n != 1:
            if n % 2:
                n = 3 * n + 1
                b += 1
            else:
                n //= 2
            a += 1
        return a, b

    data = {}
    for n in odds:
        a, b = a02_steps(n)
        lim_a = math.floor(c_ord * math.log(n))
        lim_b = math.floor(c_syr * math.log(n))
        data[n] = (a, a <= lim_a, a <= lim_a and b <= lim_b)
    if len(odds) != int(N("window_odd_total")) or side * side != len(odds):
        raise ValueError("act 2: the window does not hold the stated number of odd numbers")
    if sum(1 for n in odds if data[n][2]) != int(N("window_fast_count")):
        raise ValueError("act 2: the direct count differs from window_fast_count")

    # ------------------------------------------------------------ geometry
    DX, DY = 0.28, 0.17
    X0 = -DX * (side - 1) / 2.0
    Y0 = -2.6
    yg0 = Y0 - DY / 2.0
    yg1 = Y0 + DY * (side - 1) + DY / 2.0
    GX = 3.0
    GATE_H = 1.5
    KZ = 3.0 / max(v[0] for v in data.values())  # height of one step

    def n_at_y(y):
        return n_lo + (n_hi - n_lo) * (y - yg0) / (yg1 - yg0)

    def ceil_z(y):
        return KZ * c_ord * math.log(n_at_y(y))

    def discs(pts, r, color, op):
        m = VMobject()
        for p in pts:
            m.append_points(Circle(radius=r).move_to(p).points)
        m.set_fill(color, opacity=op)
        m.set_stroke(width=0)
        return m

    def sticks(pairs, color, op, width):
        m = VMobject()
        for a, b in pairs:
            m.start_new_path(np.array(a, dtype=float))
            m.add_line_to(np.array(b, dtype=float))
        m.set_fill(opacity=0)
        m.set_stroke(color, width=width, opacity=op)
        return m

    # floor grid, number line, gates
    grid_pairs = []
    for k in range(11):
        x = -GX + 2 * GX * k / 10.0
        grid_pairs.append((self.at(x, yg0), self.at(x, yg1)))
    for k in range(0, side + 1, 4):
        y = yg0 + DY * k
        grid_pairs.append((self.at(-GX, y), self.at(GX, y)))
    grid = sticks(grid_pairs, MUTED, 0.22, 1)
    axis = Line(self.at(0, yg0 - 0.25), self.at(0, yg1 + 0.25))
    axis.set_stroke(MUTED, width=2.5, opacity=0.7)

    def gate(y):
        g = Polygon(self.at(-GX, y, 0), self.at(GX, y, 0), self.at(GX, y, GATE_H),
                    self.at(-GX, y, GATE_H))
        g.set_stroke(ACCENT2, width=3, opacity=0.95)
        g.set_fill(ACCENT2, opacity=0.08)
        return g

    gate_lo, gate_hi = gate(yg0), gate(yg1)

    def gate_label(parts, num_id, y):
        top = self.formula(*parts).set_color(ACCENT2)
        val = self.num(num_id)
        g = VGroup(top, val).arrange(DOWN, buff=0.14).scale(0.72)
        g.fable_kind = "tex"
        g.fable_text = "".join(parts) + " " + N(num_id)
        return self.label(g, self.at(-3.75, y, 0.3))

    lab_lo = gate_label([r"N", r"/5"], "window_low", yg0 + 0.5)
    lab_hi = gate_label([r"N"], "window_n", yg1 - 0.5)

    # the 400 points and their threads, one row of 20 per depth
    slow_rows, fast_rows, gold_rows, threads = [], [], [], []
    for r in range(side):
        y = Y0 + r * DY
        zc = ceil_z(y)
        slow_p, fast_p, under, over = [], [], [], []
        for c in range(side):
            n = odds[r * side + c]
            steps, below, fast = data[n]
            p = self.at(X0 + c * DX, y, 0)
            (fast_p if fast else slow_p).append(p)
            top = self.at(X0 + c * DX, y, KZ * steps)
            (under if KZ * steps <= zc else over).append((p, top))
        if slow_p:
            slow_rows.append(discs(slow_p, 0.045, MUTED, 0.6))
        if fast_p:
            fast_rows.append(discs(fast_p, 0.045, MUTED, 0.6))
            gold_rows.append(discs(fast_p, 0.064, ACCENT, 1.0))
        if under:
            threads.append(sticks(under, MUTED, 0.5, 1))
        if over:
            threads.append(sticks(over, MUTED, 0.9, 1.2))
    dots = VGroup(*slow_rows, *fast_rows)

    # ------------------------------------------------------------ beat 1 (2 -> 6)
    self.add(grid, axis, gate_lo, gate_hi)
    self.caption("Choose N. Look at odd numbers between a fifth of N and N.",
                 added=[FadeIn(lab_lo), FadeIn(lab_hi)])
    self.play(FadeIn(dots), run_time=1.0)
    view = self.at(0.9, -1.0, 0.8)
    self.cam(center=view, phi=55, theta=-90, zoom=1.2, run_time=2.2)
    self.until(6.0)

    # ------------------------------------------------------------ beat 2 (6 -> 12)
    self.caption("Fast: the step count is at most about " + N("c_ordinary_short")
                 + " times the number's logarithm.")
    self.play(LaggedStart(*[Create(t) for t in threads], lag_ratio=0.06), run_time=1.8)
    sheet = Surface(lambda u, v: self.at(u, v, ceil_z(v)), u_range=[-GX, GX],
                    v_range=[yg0, yg1], resolution=(2, 8), fill_color=INK, fill_opacity=0.13,
                    checkerboard_colors=False, stroke_color=INK, stroke_width=0.5)
    sheet.set_stroke(INK, width=0.5, opacity=0.3)
    y_tag = -1.0
    sheet_lab = self.label("limit: about " + N("c_ordinary_short") + "\ntimes ln n",
                           self.at(4.45, y_tag, 1.5))
    leader = Line(self.at(GX, y_tag, ceil_z(y_tag)), self.at(3.45, y_tag, 1.5))
    leader.set_stroke(MUTED, width=1.5, opacity=0.8)
    self.play(FadeIn(sheet), FadeIn(sheet_lab), Create(leader), run_time=0.8)
    self.until(12.0)

    # ------------------------------------------------------------ beat 3 (12 -> 17)
    self.caption("For N = " + N("window_n") + " we counted directly: "
                 + N("window_fast_count") + " of " + N("window_odd_total") + " are fast.")
    self.play(LaggedStart(*[Transform(f, g) for f, g in zip(fast_rows, gold_rows)],
                          lag_ratio=0.12), run_time=1.8)
    count = VGroup(self.words(N("window_fast_count"), size=44, role="accent"),
                   self.words("of " + N("window_odd_total"), size=44)).arrange(RIGHT, buff=0.22)
    tag = self.words("our own count, by code", size=24, role="muted")
    counter = VGroup(count, tag).arrange(DOWN, buff=0.18, aligned_edge=RIGHT)
    counter.to_corner(UR, buff=0.45)
    count.fable_kind = "text"
    count.fable_text = N("window_fast_count") + " of " + N("window_odd_total")
    self.fixed(counter)
    self.play(FadeIn(counter), run_time=0.4)
    self.cam(center=view, phi=40, theta=-90, zoom=1.2, run_time=2.0)
    self.until(17.0)

    # ------------------------------------------------------------ the wall
    line1 = self.formula(r"\#\Big\{", r"n \text{ odd}", r":", r"\frac{N}{5}", r"<", r"n",
                         r"<", r"N", r",", r"C^{a}(n) = S^{b}(n) = 1", r",")
    line2 = self.formula(r"a \le \lfloor " + N("c_ordinary") + r" \ln n \rfloor", r",\quad",
                         r"b \le \lfloor " + N("c_syracuse") + r" \ln n \rfloor", r"\Big\}",
                         r"\;\ge\;",
                         r"\left\lfloor \frac{N}{2^{2^{" + N("exp_new") + r"}}} \right\rfloor")
    line1[3].set_color(ACCENT2)
    line1[7].set_color(ACCENT2)
    rhs = line2[5]
    rhs.set_color(INK)
    glyphs = sorted(rhs.family_members_with_points(), key=lambda g: g.height)
    if len(glyphs) == 9:
        bar = glyphs[0]
        inner = glyphs[1:7]  # the two floor brackets are the tallest glyphs
        below = sorted([g for g in inner if g.get_center()[1] < bar.get_center()[1]],
                       key=lambda g: g.get_center()[0])
        for g in inner:
            if g.get_center()[1] > bar.get_center()[1]:
                g.set_color(ACCENT2)
        for g in below[-3:]:
            g.set_color(ACCENT)
    k = min(1.2, 11.6 / max(line1.width, line2.width))
    line1.scale(k).move_to(self.at(0, 2.95))
    line2.scale(k).move_to(self.at(0, 1.95))
    plate = Rectangle(width=12.6, height=2.5).move_to(self.at(0, 2.57))
    plate.set_fill(BG, opacity=0.9)
    plate.set_stroke(MUTED, width=1.2, opacity=0.6)
    lit = Line(plate.get_corner(DL), plate.get_corner(DR))
    lit.set_stroke(ACCENT, width=3, opacity=0.35)
    stated = self.words("stated theorem", size=24, role="muted")
    stated.move_to(plate.get_corner(UL) + np.array([0.3 + stated.width / 2.0, -0.28, 0.0]))
    wall = VGroup(plate, lit, stated, line1, line2)
    parts = list(line1) + list(line2)

    own = {}
    for p in parts:
        own[id(p)] = [g.get_fill_color() for g in p.family_members_with_points()]

    def focus(chosen):
        # the part being read keeps its colour; the rest goes to muted
        keep = {id(p) for p in chosen}
        anims = []
        for p in parts:
            p.generate_target()
            for g, colour in zip(p.target.family_members_with_points(), own[id(p)]):
                if id(p) in keep:
                    g.set_color(colour)
                    g.set_opacity(1.0)
                else:
                    g.set_color(MUTED)
                    g.set_opacity(0.55)
            anims.append(MoveToTarget(p))
        return anims

    field = [dots, grid, axis, gate_lo, gate_hi, lab_lo, lab_hi]

    # ------------------------------------------------------------ beat 4 (17 -> 22)
    self.caption("The paper states a guarantee for every N, however large.",
                 added=[FadeOut(counter), FadeOut(sheet_lab), FadeOut(leader)])
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=2.6,
             added=[FadeIn(wall, shift=0.4 * UP), FadeOut(sheet)]
             + [FadeOut(t) for t in threads])
    self.until(22.0)

    # ------------------------------------------------------------ beat 5 (22 -> 28)
    self.caption("It states two limits: one for all steps, one for odd-to-odd jumps.",
                 added=focus(list(line1[3:8])))
    self.play(*[g.animate(rate_func=there_and_back).set_stroke(width=9).set_fill(opacity=0.5)
                for g in (gate_lo, gate_hi)], run_time=0.9)
    lim_a, lim_b = line2[0], line2[2]
    mid = np.array([self.S[0], line2.get_center()[1] - 0.3, 0.0])
    read_zoom = min(1.1, 13.0 / plate.width)
    y_lab = plate.get_bottom()[1] - 0.3

    def under(part):
        return np.array([part.get_center()[0], y_lab, 0.0])

    self.cam(center=mid, phi=0, theta=-90, zoom=read_zoom, run_time=1.6,
             added=focus([lim_a]) + [dim(m, 0.0) for m in field])
    # a label keeps its size on screen, so its world width is width / zoom:
    # the first label ends where its part ends, the second starts where its part starts
    word_a = self.words("time limit for ordinary steps", size=LABEL_SIZE)
    word_b = self.words("time limit for Syracuse steps, same n", size=LABEL_SIZE)
    at_a = np.array([lim_a.get_right()[0] - word_a.width / (2.0 * read_zoom), y_lab, 0.0])
    at_b = np.array([lim_b.get_left()[0] + word_b.width / (2.0 * read_zoom), y_lab, 0.0])
    lab_a = self.label(word_a, at_a)
    self.play(FadeIn(lab_a), run_time=0.4)
    self.until(25.8)
    lab_b = self.label(word_b, at_b)
    self.play(*focus([lim_b]), FadeIn(lab_b), run_time=0.5)
    self.until(28.0)

    # ------------------------------------------------------------ beat 6 (28 -> 33)
    self.caption("It states at least this many fast numbers. Not all numbers.")
    lab_c = self.label("the guaranteed count, rounded down", under(rhs))
    self.cam(center=rhs.get_center() + 0.25 * DOWN, phi=0, theta=-90, zoom=2.2, run_time=1.2,
             added=focus([rhs]) + [FadeOut(lab_a), FadeOut(lab_b), FadeIn(lab_c)])
    self.until(30.1)
    self.cam(center=self.at(0, -0.1), phi=0, theta=-90, zoom=0.95, run_time=1.4,
             added=focus(parts) + [FadeOut(lab_c)] + [dim(m, 1.0) for m in field])
    self.until(33.0)


# ----------------------------------------------------------------------
# Act 3: Impossibly small, and the ladder (35.2 s)
# ----------------------------------------------------------------------
def act_03(self):
    PHI, THETA = 62.0, -80.0
    SIN, COS = math.sin(PHI * DEGREES), math.cos(PHI * DEGREES)
    th = THETA * DEGREES
    away = np.array([-math.cos(th), -math.sin(th), 0.0])  # floor direction into the depth

    side = 0.6      # edge of one tower block
    unit = 0.016    # height of a step for each unit of K (step height is proportional to K)
    ks = [int(x) for x in N("ladder").split(",")]
    ids = ["k_%d" % k for k in ks]
    for kid, k in zip(ids, ks):
        if int(N(kid)) != k:
            raise ValueError("ladder and rung numbers differ")
    n_r = len(ks)
    if n_r != int(N("ladder_rungs")):
        raise ValueError("ladder length differs")
    wire = {"k_94", "k_72"}
    e = N("exp_new")

    def base(i):
        return self.at(-5.0 + 1.33 * i, 2.6 - 0.5 * i, 0.0)

    def box(center, dims, color, fill, stroke_op, width=0.8):
        b = Prism(dimensions=list(dims), fill_color=color, fill_opacity=fill,
                  stroke_color=color, stroke_width=width, stroke_opacity=stroke_op)
        b.set_fill(color, opacity=fill)
        b.set_stroke(color, width=width, opacity=stroke_op)
        b.move_to(center)
        return b

    steps_h = [unit * k for k in ks]
    counts = [3 if i >= n_r - 2 else 4 for i in range(n_r)]
    tops = [steps_h[i] + counts[i] * side for i in range(n_r)]
    cubes = []
    towers = []
    for i in range(n_r):
        is_wire = ids[i] in wire
        last = i == n_r - 1
        color = ACCENT if last else MUTED
        if is_wire:
            fill, sop, sw = 0.0, 0.6, 1.5
        elif last:
            fill, sop, sw = 0.4, 0.9, 1.2
        elif i == n_r - 2:
            fill, sop, sw = 0.45, 0.6, 0.8
        else:
            fill, sop, sw = 0.22, 0.5, 0.8
        h = steps_h[i]
        ped = box(base(i) + OUT * h / 2.0, (1.25, 0.9, h), MUTED,
                  0.0 if is_wire else 0.3, 0.6 if is_wire else 0.4, 1.5 if is_wire else 0.8)
        cg = VGroup(*[box(base(i) + OUT * (h + side * (j + 0.5)), (side, side, side),
                          color, fill, sop, sw) for j in range(counts[i])])
        cubes.append(cg)
        towers.append(VGroup(ped, cg))

    def labpt(i):
        return base(i) + OUT * (tops[i] + 0.6)

    def cam_center(xy_point, label_points, zoom, top=1.55):
        zc = 0.4
        for p in label_points:
            d = float(np.dot(p - xy_point, away))
            zc = max(zc, p[2] - (top / zoom - d * COS) / SIN)
        return np.array([xy_point[0], xy_point[1], zc])

    def focus(m, keep, hidden=(), lo=0.3):
        keep_ids = set()
        for k in keep:
            for g in k.family_members_with_points():
                keep_ids.add(id(g))
        hid = set()
        for k in hidden:
            for g in k.family_members_with_points():
                hid.add(id(g))
        return [g.animate.set_opacity(1.0 if id(g) in keep_ids else lo)
                for g in m.family_members_with_points() if id(g) not in hid]

    def frac_parts(p):
        gs = list(p.family_members_with_points())
        bar = max(gs, key=lambda g: g.width)
        den = [g for g in gs if g is not bar and g.get_center()[1] < bar.get_center()[1]]
        num = [g for g in gs if g is not bar and g.get_center()[1] > bar.get_center()[1]]
        den.sort(key=lambda g: g.get_center()[0])
        return num, den

    def right_glyphs(p, n):
        gs = sorted(p.family_members_with_points(), key=lambda g: g.get_center()[0])
        return VGroup(*gs[-n:])

    quick_in = squish_rate_func(smooth, 0.0, 0.35)
    quick_out = squish_rate_func(smooth, 0.0, 0.25)

    # ------------------------------------------------------------ beat 1
    p8 = base(n_r - 1)
    h8 = steps_h[-1]
    t8 = towers[-1]
    side_x = 1.05
    l2a = self.label(self.formula("2", font_size=34), p8 + np.array([side_x, 0, h8 + 0.5 * side]))
    l2b = self.label(self.formula("2", font_size=34), p8 + np.array([side_x, 0, h8 + 1.5 * side]))
    l253 = self.label(self.num("exp_new", color=ACCENT, font_size=34),
                      p8 + np.array([side_x, 0, h8 + 2.5 * side]))
    block_labels = [l2a, l2b, l253]

    self.caption("The top floor alone, 2^%s, is a number with %s digits."
                 % (e, N("two_pow_253_digits")), run_time=0.4, added=[FadeIn(t8)])
    self.cam(center=p8 + OUT * 0.7, phi=PHI, theta=THETA, zoom=1.4, run_time=1.3,
             added=[FadeIn(l, rate_func=squish_rate_func(smooth, 0.5, 1.0))
                    for l in block_labels])
    self.cam(center=p8 + OUT * 1.5, run_time=1.0)

    d = N("two_pow_253")
    head = len(d) % 3 or 3
    groups = [d[:head]] + [d[k:k + 3] for k in range(head, len(d), 3)]
    half = (len(groups) + 1) // 2
    line1 = self.formula(r"2^{" + e + r"} = " + r"\,".join(groups[:half]), font_size=36)
    line2 = self.formula(r"\,".join(groups[half:]), font_size=36)
    line1.set_color(INK)
    line2.set_color(INK)
    counter = VGroup(self.num("two_pow_253_digits", font_size=40),
                     self.words("digits", size=28)).arrange(RIGHT, buff=0.2)
    numcard = VGroup(line1, line2, counter).arrange(DOWN, buff=0.2)
    line2.align_to(line1, RIGHT)

    # the ribbon: the digits of 2^253 on a helix around the tower
    src = self.words(d, size=30)
    src.scale_to_fit_height(0.2)
    ribbon = list(src.submobjects)
    r_h = 0.66
    pitch = side
    z_start = tops[-1] + 0.12
    z_end = 0.3
    total = (z_start - z_end) / pitch * TAU
    a0 = th + 66 * DEGREES
    for k, g in enumerate(ribbon):
        f = k / max(1, len(ribbon) - 1)
        a = a0 + total * f
        z = z_start - (z_start - z_end) * f
        g.set_stroke(width=0)
        g.rotate(PI / 2, axis=RIGHT)
        g.rotate(a + PI / 2, axis=OUT)
        g.move_to(p8 + np.array([r_h * math.cos(a), r_h * math.sin(a), z]))
        facing = math.cos(a - th)
        g.set_fill(INK, opacity=0.1 + 0.85 * max(0.0, facing) ** 0.6)
    self.card(numcard, run_time=1.5,
              added=[LaggedStart(*[FadeIn(g) for g in ribbon], lag_ratio=0.03)])
    self.until(7.0)

    # ------------------------------------------------------------ beat 2
    def row(nid, unit_text):
        return VGroup(self.words("about", size=24, role="muted"),
                      self.num(nid, font_size=40),
                      self.words(unit_text, size=26)).arrange(RIGHT, buff=0.22)

    plate2 = VGroup(row("denominator_digit_count_sci", "digits to write"),
                    row("write_rate_digits_per_second", "digits per second"),
                    row("write_years_sci", "years")).arrange(DOWN, buff=0.2, aligned_edge=LEFT)

    # a check only (nothing of it goes on screen): the digit count of 2^(2^253)
    ctx = decimal.Context(prec=240)
    logv = ctx.multiply(decimal.Decimal(d), ctx.log10(decimal.Decimal(2)))
    whole = int(logv)
    count = str(whole + 1)
    sci = N("denominator_digit_count_sci")
    mant = sci.split("\\")[0].strip().replace(".", "")
    if not count.startswith(mant) or len(count) != int(sci.split("{")[1].split("}")[0]) + 1:
        raise ValueError("digit count of the denominator does not match")

    # the stream shows no digit of the denominator: its marks are unreadable strokes
    n_marks = 50
    stream = []
    for k in range(n_marks):
        w = 0.07 + 0.05 * abs(math.sin(2.3 * k + 0.7))
        hgt = 0.16 + 0.06 * abs(math.cos(1.7 * k))
        mark = RoundedRectangle(width=w, height=hgt, corner_radius=0.03,
                                stroke_width=0, fill_color=INK, fill_opacity=1.0)
        mark.fable_kind = "skip"
        stream.append(mark)
    dirv = np.array([-0.9, 0.44, 0.0])
    dirv = dirv / np.linalg.norm(dirv)
    perp = np.array([dirv[1], -dirv[0], 0.0])
    length = 9.6
    for k, g in enumerate(stream):
        s = 1.0 - 0.95 * k / max(1, len(stream) - 1)
        pos = (p8 + dirv * length * s + perp * 0.35 * s * math.sin(TAU * 1.2 * s)
               + OUT * (0.3 + (tops[-1] - 0.3) * math.exp(-6.0 * s)))
        g.set_stroke(width=0)
        g.rotate(PI / 2, axis=RIGHT)
        g.rotate(th + PI / 2, axis=OUT)
        g.move_to(pos)
        g.set_fill(INK, opacity=0.06 + 0.9 * (1.0 - s) ** 1.5)
    self.card(plate2, run_time=0.5, added=[FadeOut(g) for g in ribbon])
    self.caption("Writing the whole tower at a billion digits per second takes this many years.")
    follow = p8 + dirv * length * 0.45 + OUT * 0.8
    self.cam(center=follow, zoom=1.1, run_time=2.6,
             added=[LaggedStart(*[FadeIn(g, shift=dirv * 0.3) for g in reversed(stream)],
                                lag_ratio=0.05)])
    self.until(12.5)
    self.card(None, run_time=0.5)
    self.until(13.0)

    # ------------------------------------------------------------ beat 3
    tw = r"2^{2^{" + e + r"}}"
    fz = self.formula("N", "<", tw, r"\;\Longrightarrow\;", r"\Big\lfloor",
                      r"\frac{N}{" + tw + "}", r"\Big\rfloor", "=", "0")
    fz.set_color(INK)
    fz[0].set_color(ACCENT2)
    right_glyphs(fz[2], len(e)).set_color(ACCENT)
    num5, den5 = frac_parts(fz[5])
    VGroup(*num5).set_color(ACCENT2)
    VGroup(*den5[-len(e):]).set_color(ACCENT)
    fz.scale_to_fit_width(7.4)
    fz.move_to(self.at(-1.2, -1.3))
    eq0 = [fz[7], fz[8]]
    for m in eq0:
        m.set_opacity(0.0)
    self.caption("Below that size the guarantee is zero. The share itself is never zero.",
                 run_time=0.5, added=[FadeOut(g) for g in stream] + [FadeIn(fz)])
    self.zoom_to(fz, zoom=1.5, run_time=1.5,
                 added=[l.animate.set_opacity(0.0) for l in block_labels])
    self.play(*focus(fz, [fz[2], VGroup(*den5)], hidden=eq0), run_time=0.5)
    self.wait(0.3)
    self.play(*focus(fz, [fz[4], fz[5], fz[6], fz[7], fz[8]]), run_time=0.5)
    self.wait(0.3)
    self.cam(center=self.at(1.2, -0.6, 0.8), phi=PHI, theta=THETA, zoom=1.0, run_time=1.3,
             added=focus(fz, [fz]) + [l.animate.set_opacity(1.0) for l in block_labels])
    self.until(18.0)

    # ------------------------------------------------------------ beat 4
    stairs = VGroup(*towers[:-1])
    self.caption("Bounds are named by K, the top of a taller tower. Smaller is stronger.")
    # the whole staircase between the card band and the caption band
    right = np.array([-math.sin(th), math.cos(th), 0.0])
    wide_zoom = 0.53
    wide_mid = self.at(-0.345, 0.85, 3.05)

    tw_big = r"2^{2^{\scriptstyle " + e + r"}}"
    tk = self.formula(r"\underbrace{2^{7}}_{" + N("two_pow_7") + r"} <", e,
                      r"< \underbrace{2^{8}}_{" + N("two_pow_8") + r"}",
                      r"\;\Longrightarrow\;", r"\dfrac{1}{" + tw_big + "}", r"\;\ge\;",
                      r"\dfrac{1}{2^{2^{\scriptstyle 2^{\scriptstyle K}}}}",
                      r"\quad\text{with }", "K", "= " + N("k_new"), font_size=52)
    tk.set_color(INK)
    tk[1].set_color(ACCENT)
    _, den4 = frac_parts(tk[4])
    VGroup(*den4[-len(e):]).set_color(ACCENT)
    _, den6 = frac_parts(tk[6])
    k_top = VGroup(den6[-1])
    k_top.set_color(WARN)
    tk[8].set_color(WARN)
    k_side = [tk[4], tk[5], tk[6], tk[7], tk[8], tk[9]]
    left_side = [tk[0], tk[1], tk[2]]
    for m in left_side + [tk[3]]:
        m.set_opacity(0.3)
    # the K part is read first, at full colour, while the staircase opens
    self.card(tk, run_time=0.4)
    self.cam(center=wide_mid - right * 1.0, zoom=wide_zoom, run_time=1.6,
             added=[FadeOut(fz), FadeIn(stairs)])
    self.until(21.0)
    self.play(*focus(tk, left_side), run_time=0.4)
    self.until(22.1)
    tag_k8 = self.label(self.formula("K", "=", N("k_new"), font_size=38),
                        p8 + np.array([2.1, 0, 0.73]))
    leader = Line(p8 + np.array([0.36, 0, 0.73]), p8 + np.array([1.3, 0, 0.73]),
                  stroke_color=MUTED, stroke_width=1.5)
    self.play(*focus(tk, [tk]), FadeIn(tag_k8), FadeIn(leader), run_time=0.5)
    self.until(23.0)

    # ------------------------------------------------------------ beat 5
    lad_parts = ["K", r":\quad"]
    for j, kid in enumerate(ids):
        if j:
            lad_parts.append(r"\;\to\;")
        lad_parts.append(N(kid))
    lad = self.formula(*lad_parts, font_size=44)
    nums = [lad[2 + 2 * j] for j in range(n_r)]
    nums[-1].set_color(ACCENT)
    lad_back = Rectangle(width=lad.width + 0.2, height=lad.height + 0.2, stroke_width=0,
                         fill_color=BG, fill_opacity=1.0)
    lad_back.move_to(lad)
    lad_card = VGroup(lad_back, lad)

    def lad_focus(active):
        return [n.animate.set_opacity(1.0 if j in active else 0.35) for j, n in enumerate(nums)]

    def tag(k_tex, text, **kw):
        status = self.words("stated", size=24, role="muted")
        pre = self.formula("K", "=", k_tex, font_size=34)
        txt = self.words(text, size=LABEL_SIZE, **kw)
        line = VGroup(status, pre, txt).arrange(RIGHT, buff=0.3)
        if line.width > 12.4:
            line.scale_to_fit_width(12.4)
        plate = Rectangle(width=line.width + 0.4, height=line.height + 0.24, stroke_width=0,
                          fill_color=BG, fill_opacity=1.0)
        plate.move_to(line)
        g = VGroup(plate, line)
        g.move_to(UP * 2.3)
        return self.fixed(g)

    def light(i, on):
        if ids[i] in wire:
            return cubes[i].animate.set_stroke(width=3.0 if on else 1.5,
                                               opacity=1.0 if on else 0.6)
        if i == n_r - 1:
            return cubes[i].animate.set_fill(opacity=0.8 if on else 0.4)
        if i == n_r - 2:
            return cubes[i].animate.set_fill(opacity=0.85 if on else 0.5)
        return cubes[i].animate.set_fill(opacity=0.7 if on else 0.3)

    labs = [self.label(N(ids[i]), labpt(i)) for i in range(n_r - 1)]

    self.card(lad_card, run_time=0.4,
              added=[l.animate.set_opacity(0.0) for l in block_labels]
              + [tag_k8.animate.set_opacity(0.0), leader.animate.set_stroke(opacity=0.0)])
    self.caption("The repository states each rung: a better seed, block counting, "
                 "sharper estimates.")

    sequence = [
        ([0], N("k_163"), "Kenny Lau, formalized by Axiom Math: one-step seed", -0.6),
        ([1], N("k_156"), "seed built in several backward steps", -0.2),
        ([2], N("k_116"), "blocks of fixed binary length", 0.2),
        ([4], N("k_87"), "explicit Vinogradov estimates", 0.6),
        ([3, 5], N("k_94") + r",\ " + N("k_72"), "paper proof with GPU certificates", 1.0),
    ]
    seg = max(0.6, (28.9 - self.now()) / len(sequence))
    prev_group, prev_tag = [], None
    zoom = wide_zoom
    for group, k_tex, text, drift in sequence:
        new_tag = tag(k_tex, text)
        # the camera glides sideways along the stairs; every solid stays in the clear band
        centre = wide_mid + right * drift
        anims = [FadeIn(new_tag, rate_func=quick_in)]
        if prev_tag is not None:
            anims.append(FadeOut(prev_tag, rate_func=quick_out))
        for i in prev_group:
            anims += [FadeOut(labs[i], rate_func=quick_out), light(i, False)]
        for i in group:
            anims += [FadeIn(labs[i], rate_func=quick_in), light(i, True)]
        anims += lad_focus(group)
        self.cam(center=centre, zoom=zoom, run_time=seg, added=anims)
        prev_group, prev_tag = group, new_tag
    self.until(29.0)

    # ------------------------------------------------------------ beat 6
    self.caption("Then routing: the paper states K = %s, and now K = %s."
                 % (N("k_12"), N("k_8")))
    i12 = n_r - 2
    tag12 = tag(N("k_12"), "first routing paper: exponent %s" % N("exp_old"),
                t2c={N("exp_old"): MUTED})
    anims = [FadeIn(tag12, rate_func=quick_in), FadeOut(prev_tag, rate_func=quick_out)]
    for i in prev_group:
        anims.append(FadeOut(labs[i], rate_func=quick_out))
    for i in range(n_r - 2):
        # the six far towers are left behind: they fade to about 15 percent
        anims.append(towers[i].animate
                     .set_fill(opacity=0.0 if ids[i] in wire else 0.045)
                     .set_stroke(opacity=0.09))
    anims += [FadeIn(labs[i12], rate_func=quick_in), light(i12, True)] + lad_focus([i12])
    self.cam(center=cam_center(base(i12), [labpt(i12)], 1.3), zoom=1.3, run_time=1.3,
             added=anims)
    self.wait(0.5)

    tag8 = tag(N("k_8"), "weighted binary routing: exponent %s" % e, t2c={e: ACCENT})
    anims = [FadeIn(tag8, rate_func=quick_in), FadeOut(tag12, rate_func=quick_out),
             FadeOut(labs[i12], rate_func=quick_out), light(i12, False),
             cubes[-1].animate.set_fill(opacity=0.8).set_stroke(width=2.5, opacity=1.0),
             tag_k8.animate.set_opacity(1.0), leader.animate.set_stroke(opacity=1.0)]
    anims += [l.animate.set_opacity(1.0) for l in block_labels] + lad_focus([n_r - 1])
    c8 = cam_center(p8 + RIGHT * 0.5, [p8 + np.array([side_x, 0, h8 + 2.5 * side])], 1.5,
                    top=1.0)
    self.cam(center=c8, zoom=1.5, run_time=1.4, added=anims)
    self.until(34.0)


# ----------------------------------------------------------------------
# Act 4: Walk backward to a seed (35.2 s)
# ----------------------------------------------------------------------
def act_04(self):
    # ------------------------------------------------------------ the mathematics
    M = int(N("tree_modulus"))
    DEPTH = int(N("tree_depth"))
    AMAX = int(N("tree_a_max"))
    AX = 2.6                      # x of the tree axis, relative to the station
    STEP_Z = 1.2                  # height of one backward step
    LEVEL_R = [0.0, 0.65, 1.25, 1.8]
    RING_R, RING_Z = 2.6, 1.8
    THETA0 = -60.0

    level = {1: 0}
    parent = {}
    children = {1: []}
    by_level = [[1]]
    for d in range(1, DEPTH + 1):
        new = []
        for x in by_level[-1]:
            for a in range(1, AMAX + 1):
                top = (2 ** a) * x - 1
                if top % 3 == 0 and top // 3 not in level:
                    y = top // 3
                    level[y] = d
                    parent[y] = x
                    children[x].append(y)
                    children[y] = []
                    new.append(y)
        by_level.append(new)
    assert sorted(by_level[1]) == sorted(int(s) for s in N("tree_level1").split(", "))
    assert sorted(by_level[2]) == sorted(int(s) for s in N("tree_level2").split(", "))
    assert len(by_level[3]) == int(N("tree_level3_count"))

    def weight(x):
        return 1 if not children[x] else sum(weight(c) for c in children[x])

    angle = {}

    def assign(x, a0, a1):
        angle[x] = (a0 + a1) / 2.0
        total = weight(x)
        start = a0
        for c in children[x]:
            span = (a1 - a0) * weight(c) / total
            assign(c, start, start + span)
            start += span

    assign(1, THETA0, THETA0 + 360.0)

    def polar(r, deg, z):
        return self.at(AX + r * math.cos(deg * DEGREES), r * math.sin(deg * DEGREES), z)

    pos = {x: polar(LEVEL_R[level[x]], angle[x], STEP_Z * level[x]) for x in level}
    tree_mid = self.at(AX, 0, 1.8)
    C2 = self.at(0.9, -0.2, 1.5)

    # ------------------------------------------------------------ builders
    def ball(x):
        d = level[x]
        if d == 0:
            return Dot3D(point=pos[x], radius=0.25, color=INK, resolution=(10, 10))
        if d < DEPTH:
            return Dot3D(point=pos[x], radius=0.13, color=ACCENT2, resolution=(6, 8))
        return Dot3D(point=pos[x], radius=0.10, color=ACCENT2, resolution=(4, 6))

    def edge(x):
        p, q = pos[parent[x]], pos[x]
        if parent[x] == 1:
            p = p + 0.24 * (q - p) / np.linalg.norm(q - p)
        halo_line = Line(p, q, stroke_color=ACCENT2, stroke_width=9, stroke_opacity=0.22)
        core = Line(p, q, stroke_color=ACCENT2, stroke_width=3)
        g = VGroup(halo_line, core)
        g.set_shade_in_3d(True)
        return g

    def focus(formula_mob, selected):
        # the part being read keeps its colour; the rest goes to muted
        ids = set()
        for s in selected:
            ids.update(id(g) for g in s.family_members_with_points())
        anims = []
        for g in formula_mob.family_members_with_points():
            if not hasattr(g, "a04_colour"):
                g.a04_colour = g.get_fill_color()
            if id(g) in ids:
                anims.append(g.animate.set_fill(g.a04_colour, opacity=1.0))
            else:
                anims.append(g.animate.set_fill(MUTED, opacity=1.0))
        return anims

    nodes = {x: ball(x) for x in level}
    edges = {x: edge(x) for x in parent}
    texts = {1: N("tree_class1_path")}
    for s in N("tree_level1").split(", ") + N("tree_level2").split(", "):
        texts[int(s)] = s
    # Label places: outward from the node, tested on screen over the whole orbit
    # of beat 3 (phi 65 degrees, zoom 1.25), against nodes, branches and labels.
    VIEW_ZOOM, VIEW_PHI = 1.25, 65 * DEGREES
    view_thetas = [(-90.0 - 4.0 * k) * DEGREES for k in range(10)]

    def on_screen(p, th):
        c, s = math.cos(th), math.sin(th)
        xs = -s * p[0] + c * p[1]
        ys = math.cos(VIEW_PHI) * (-c * p[0] - s * p[1]) + math.sin(VIEW_PHI) * p[2]
        return VIEW_ZOOM * xs, VIEW_ZOOM * ys

    def radius_of(x):
        return 0.25 if level[x] == 0 else (0.13 if level[x] < DEPTH else 0.10)

    obstacles = [(pos[x], VIEW_ZOOM * radius_of(x) * 1.1 + 0.07, 1.0) for x in level]
    for x in parent:
        for f in (0.3, 0.5, 0.7):
            obstacles.append((pos[parent[x]] + f * (pos[x] - pos[parent[x]]), 0.04, 0.3))
    placed = []

    def half_width(s):
        return 0.08 * len(s) + 0.04

    def badness(p, s, own):
        hw, hh = half_width(s), 0.14
        total = 0.0
        for th in view_thetas:
            cx, cy = on_screen(p, th)
            for q, rad, wgt in obstacles:
                if q is own:
                    continue
                qx, qy = on_screen(q, th)
                dx = hw + rad - abs(cx - qx)
                dy = hh + rad - abs(cy - qy)
                if dx > 0 and dy > 0:
                    total += wgt * min(dx, dy)
            for q, hw2 in placed:
                qx, qy = on_screen(q, th)
                dx = hw + hw2 + 0.25 - abs(cx - qx)
                dy = 2 * hh + 0.25 - abs(cy - qy)
                if dx > 0 and dy > 0:
                    total += 2.0 * min(dx, dy)
        return total

    labels = {}
    leaders = {}
    root_label_at = pos[1] + np.array([0.42, -0.45, 0.0])
    placed.append((root_label_at, half_width(texts[1])))
    labels[1] = self.label(texts[1], root_label_at)
    for x in by_level[1] + by_level[2]:
        s = texts[x]
        best = None
        rank = 0
        options = [(out, dz) for out in (0.48, 0.65, 0.85, 1.05, 1.3)
                   for dz in (0.0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9)]
        if not children[x]:
            # a dead end has no branches above it: the label may sit there
            options += [(0.0, 0.45), (0.0, 0.6), (0.2, 0.5), (-0.2, 0.5)]
        for out, dz in options:
            p = polar(LEVEL_R[level[x]] + out, angle[x], STEP_Z * level[x] + dz)
            score = badness(p, s, pos[x]) + 0.002 * rank
            rank += 1
            if best is None or score < best[0]:
                best = (score, p)
        spot = best[1]
        placed.append((spot, half_width(s)))
        labels[x] = self.label(s, spot)
        way = spot - pos[x]
        length = np.linalg.norm(way)
        way = way / length
        stop = length - (0.14 + 0.05 * len(s))
        start = radius_of(x)
        if stop > start + 0.05:
            leaders[x] = Line(pos[x] + start * way, pos[x] + stop * way, stroke_color=MUTED,
                              stroke_width=1.5, stroke_opacity=0.8)
        else:
            leaders[x] = Line(pos[x] + start * way, pos[x] + (start + 0.05) * way,
                              stroke_color=MUTED, stroke_width=1.5, stroke_opacity=0.8)

    # ------------------------------------------------------------ beat 1: the root
    halo = Circle(radius=0.7, stroke_color=INK, stroke_width=1.5, stroke_opacity=0.35,
                  fill_color=INK, fill_opacity=0.10).move_to(pos[1])
    # The act opens on the root: the floor outline is hidden until the camera rests.
    self.deck.set_stroke(opacity=0)
    self.add(halo, nodes[1], labels[1])
    self.cam(center=self.at(AX, 0, 1.0), phi=65, theta=-90, run_time=0.15)
    self.caption("Now walk backward: start at one and ask what leads here.", run_time=0.35,
                 added=[self.deck.animate.set_stroke(opacity=0.35)])
    self.orbit(0.08)
    self.wait(0.4)

    first, second = int(N("inv_1_a4")), int(N("inv_5_a3"))
    ghost_a = Dot3D(point=pos[second], radius=0.09, color=MUTED, resolution=(4, 6))
    ghost_b = Dot3D(point=pos[first], radius=0.09, color=MUTED, resolution=(4, 6))

    def arrow(p, q, b0, b1):
        d = (q - p) / np.linalg.norm(q - p)
        return Arrow(p + b0 * d, q - b1 * d, buff=0, color=MUTED, stroke_width=4,
                     tip_length=0.22)

    arr_a = arrow(pos[second], pos[first], 0.16, 0.16)
    arr_b = arrow(pos[first], pos[1], 0.16, 0.34)
    self.play(FadeIn(ghost_a), FadeIn(ghost_b),
              LaggedStart(Create(arr_a), Create(arr_b), lag_ratio=0.7), run_time=1.5)
    self.wait(0.4)

    def flip(a):
        d = a.get_end() - a.get_start()
        d = d / np.linalg.norm(d)
        axis = UP - np.dot(UP, d) * d
        return Rotate(a, PI, axis=axis, about_point=(a.get_start() + a.get_end()) / 2.0)

    self.play(flip(arr_a), flip(arr_b), run_time=0.9)
    self.until(7.0)

    # ------------------------------------------------------------ beat 2: one backward step
    self.stop_orbit()
    f1 = self.formula(r"I_a(x)\;=\;", r"\frac{2^{a}x - 1}{3}", r",\qquad",
                      r"S\bigl(I_a(x)\bigr) = x")
    f1.scale_to_fit_width(5.0).move_to(self.at(-2.0, -0.6, 0))
    self.caption("One backward step: double a few times, subtract one, divide by three.",
                 run_time=0.9,
                 added=[FadeOut(ghost_a), FadeOut(ghost_b), FadeOut(arr_a), FadeOut(arr_b),
                        LaggedStart(
                            AnimationGroup(Create(edges[first]), FadeIn(nodes[first], scale=0.3),
                                           FadeIn(labels[first]), FadeIn(leaders[first])),
                            AnimationGroup(Create(edges[second]), FadeIn(nodes[second], scale=0.3),
                                           FadeIn(labels[second]), FadeIn(leaders[second])),
                            lag_ratio=0.5),
                        FadeIn(f1)])
    frac = f1[1]
    note_at = f1.get_bottom() + DOWN * 0.38
    note1 = self.words("x doubled a times", size=20).move_to(note_at)
    note2 = self.words("undo the triple-plus-one", size=20).move_to(note_at)
    note3 = self.words("going forward returns to x", size=20).move_to(note_at)
    self.zoom_to(self.at(-2.0, -0.85, 0), zoom=2.2, run_time=1.4,
                 added=focus(f1, [frac[0], frac[1], frac[2]]) + [FadeIn(note1)])
    self.until(9.9)
    self.play(*focus(f1, [frac]), FadeOut(note1), FadeIn(note2), run_time=0.35)
    self.until(10.85)
    self.play(*focus(f1, [f1[3]]), FadeOut(note2), FadeIn(note3), run_time=0.35)
    self.until(11.6)
    self.cam(center=self.at(AX, 0, 1.9), phi=65, theta=-90, zoom=1.25, run_time=1.4,
             added=[FadeOut(f1), FadeOut(note3)])
    self.until(13.0)

    # ------------------------------------------------------------ beat 3: the tree grows
    legend_a = self.fixed(self.words(
        f"our small tree: at most {N('tree_a_max')} doublings per step", size=26, role="muted"))
    legend_a.to_corner(UL, buff=0.4)
    legend_b = self.fixed(self.words("dim: multiples of three, dead ends", size=26,
                                     role="muted"))
    legend_b.next_to(legend_a, DOWN, buff=0.18, aligned_edge=LEFT)
    self.caption("Every number on this tree falls to one. It is built that way.",
                 added=[FadeIn(legend_a)])
    self.orbit(-0.1)

    def grow(xs, run_time):
        anims = []
        for x in xs:
            parts = [Create(edges[x]), FadeIn(nodes[x], scale=0.3)]
            if x in labels:
                parts.append(FadeIn(labels[x]))
                parts.append(FadeIn(leaders[x]))
            anims.append(AnimationGroup(*parts))
        self.play(LaggedStart(*anims, lag_ratio=0.15), run_time=run_time)

    grow([x for x in by_level[1] if x != first], 0.7)
    grow([x for x in by_level[2] if x != second], 0.9)
    grow(by_level[3], 1.0)
    dead = [x for x in level if x % 3 == 0]
    self.play(*[nodes[x].animate.set_color(MUTED).scale(0.5) for x in dead],
              *[labels[x].animate.set_color(MUTED) for x in dead if x in labels],
              *[dim(edges[x], 0.45) for x in dead],
              FadeIn(legend_b), run_time=0.7)
    self.until(19.0)

    # ------------------------------------------------------------ beat 4: the ring of lamps
    self.stop_orbit()
    units = [r for r in range(1, M) if r % 3 != 0]
    assert len(units) == int(N("tree_unit_classes"))
    ring = Circle(radius=RING_R, stroke_color=MUTED, stroke_width=1.5, stroke_opacity=0.5)
    ring.move_to(self.at(AX, 0, RING_Z))
    ticks = VGroup()
    lamps, lamp_labels = {}, {}
    for r in range(M):
        deg = 90.0 - 360.0 * r / M
        if r in units:
            lamps[r] = Dot3D(point=polar(RING_R, deg, RING_Z), radius=0.16, color=MUTED,
                             resolution=(6, 8))
            lamp_labels[r] = self.label(str(r), polar(RING_R + 0.45, deg, RING_Z), role="muted")
        else:
            ticks.add(Line(polar(RING_R - 0.1, deg, RING_Z), polar(RING_R + 0.1, deg, RING_Z),
                           stroke_color=MUTED, stroke_width=2, stroke_opacity=0.5))
    self.caption(f"Divide by {N('tree_modulus')} and keep the remainder. "
                 "Backward paths light every lamp.",
                 added=[FadeOut(legend_a), FadeOut(legend_b)]
                 + [FadeOut(labels[x]) for x in labels]
                 + [FadeOut(leaders[x]) for x in leaders])
    self.cam(center=C2, phi=15, theta=-90, zoom=1.0, run_time=1.6,
             added=[FadeIn(ring), FadeIn(ticks)] + [FadeIn(lamps[r]) for r in units]
             + [FadeIn(lamp_labels[r]) for r in units])

    state = {"readout": None, "counter": None}
    step_words = ["after one step back", "after two steps back", "after three steps back"]

    def flash(pid):
        vals = [int(s) for s in N(pid).split(", ")]
        for u, v in zip(vals, vals[1:]):
            assert parent[v] == u
        x = vals[-1]
        r = x % M
        beam = Line(pos[x], lamps[r].get_center(), stroke_color=GOOD, stroke_width=3,
                    stroke_opacity=0.8)
        anims = [Create(beam), lamps[r].animate.set_color(GOOD),
                 lamp_labels[r].animate.set_color(INK)]
        if len(vals) > 1:
            poly = VMobject(stroke_color=GOOD, stroke_width=8)
            poly.set_points_as_corners([pos[v] for v in vals])
            anims += [ShowPassingFlash(poly, time_width=0.9), nodes[x].animate.set_color(GOOD)]
        else:
            anims += [halo.animate(rate_func=there_and_back).scale(1.5)]
        readout = MathTex(N(pid).replace(", ", r" \to "), color=INK, font_size=40)
        readout.move_to(np.array([-4.4, 0.4, 0.0]))
        self.fixed(readout)
        anims.append(FadeIn(readout))
        if state["readout"] is not None:
            anims.append(FadeOut(state["readout"]))
        state["readout"] = readout
        return anims

    def counter(nid, d):
        num = self.num(nid, font_size=72, color=GOOD)
        w = self.words(f"of {N('tree_unit_classes')} lamps lit", size=28)
        top = VGroup(num, w).arrange(RIGHT, buff=0.25, aligned_edge=DOWN)
        sub = self.words(step_words[d - 1], size=26, role="muted")
        g = VGroup(top, sub).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        g.move_to(np.array([-4.4, 1.9, 0.0]))
        self.fixed(g)
        anims = [FadeIn(g)]
        if state["counter"] is not None:
            anims.append(FadeOut(state["counter"]))
        state["counter"] = g
        return anims

    self.play(*flash("tree_class1_path"), run_time=0.55)
    self.play(*flash("tree_class5_path"), run_time=0.55)
    self.play(*flash("tree_class4_path"), *counter("tree_units_lit_depth1", 1), run_time=0.55)
    self.play(*flash("tree_class8_path"), *counter("tree_units_lit_depth2", 2), run_time=0.6)
    self.play(*flash("tree_class7_path"), run_time=0.5)
    self.play(*flash("tree_class2_path"), *counter("tree_units_lit_depth3", 3), run_time=0.5)
    self.until(25.0)

    # ------------------------------------------------------------ beat 5: a seed
    seed = int(N("tree_class2_path").split(", ")[-1])
    seed_node = nodes[seed]
    tag_at = polar(RING_R + 0.65, -12.0, RING_Z)
    seed_tag = self.label("seed", tag_at, role="accent")
    leader = Line(pos[seed], polar(RING_R + 0.25, -11.0, RING_Z + 0.1), stroke_color=MUTED,
                  stroke_width=1.5, stroke_opacity=0.8)
    f2a = self.formula(r"t \equiv d \ (\mathrm{mod}\ ", r"3^{q}", r")")
    f2b = self.formula(r"S^{b}(t) = 1")
    f2 = VGroup(f2a, f2b).arrange(DOWN, buff=0.35)
    f2.scale(3.9 / f2a.width).move_to(self.at(-3.6, 0.55, 0))
    self.caption("A seed: one number on the tree with a chosen remainder.",
                 added=[FadeOut(state["readout"]), seed_node.animate.set_color(ACCENT)])
    self.play(seed_node.animate(rate_func=there_and_back).scale(1.9),
              FadeIn(seed_tag), Create(leader), FadeIn(f2), run_time=0.7)
    note_a = self.words("its remainder is chosen in advance", size=26)
    note_a.move_to(f2.get_bottom() + DOWN * 0.55)
    b1 = VGroup(self.words("q is about", size=26),
                MathTex(r"2^{" + N("q_log2") + r"}", color=INK, font_size=40))
    b1.arrange(RIGHT, buff=0.18, aligned_edge=DOWN)
    b2 = self.words("far beyond this small ring", size=26, role="muted")
    note_b = VGroup(b1, b2).arrange(DOWN, buff=0.18)
    note_b.move_to(f2.get_bottom() + DOWN * 0.7)
    self.play(*focus(f2, [f2a]), FadeIn(note_a), run_time=0.4)
    self.until(27.2)
    self.play(*focus(f2, [f2a[1]]), FadeOut(note_a), FadeIn(note_b), run_time=0.4)
    self.until(28.6)
    self.play(*focus(f2, [f2]), run_time=0.4)
    self.until(29.0)

    # ------------------------------------------------------------ beat 6: the true size
    centre = self.at(AX, 0, RING_Z)
    rings = []
    grow_rings = []
    for k in range(1, 6):
        rk = RING_R * (1 + 0.5 * k)
        op = 0.55 * (0.7 ** k)
        outline = Circle(radius=rk, stroke_color=MUTED, stroke_width=1.5, stroke_opacity=op)
        g = VGroup(outline)
        if k <= 3:
            count = 2 * 3 ** (k + 1)      # allowed remainders for the next powers of three
            dots = VMobject(stroke_width=0, fill_color=MUTED, fill_opacity=op)
            for j in range(count):
                a = TAU * j / count
                c = Circle(radius=0.06).shift(rk * np.array([math.cos(a), math.sin(a), 0.0]))
                dots.append_points(c.points)
            g.add(dots)
        g.move_to(centre)
        g.generate_target()
        g.scale(RING_R / rk, about_point=centre)
        for part in g:
            part.set_stroke(opacity=0)
            part.set_fill(opacity=0)
        rings.append(g)
        grow_rings.append(MoveToTarget(g))

    s62, s252, s121 = N("steps_per_block"), N("valuation_constant"), N("q_min_exponent")
    r1 = self.formula(r"x \;\xrightarrow{\;\;" + s62 + r"q \text{ inverse steps}\;\;}\;",
                      r"y \equiv r \ (\mathrm{mod}\ ", r"3^{q}", r")")
    r2 = self.formula(r"a_1 + a_2 + \cdots + a_{" + s62 + r"q}", r"\;\le\;",
                      s252 + r"\,q^{2}")
    r3 = self.formula(r"q \ge 2^{" + s121 + r"}")
    block = VGroup(r1, r2, r3).arrange(DOWN, buff=0.45)
    block.scale_to_fit_width(5.3).move_to(self.at(-3.75, 0.3, 0))
    stated = self.words("stated in the paper", size=26, role="muted")
    stated.next_to(block, UP, buff=0.3)
    plate = SurroundingRectangle(VGroup(block, stated), buff=0.3, stroke_color=MUTED,
                                 stroke_width=1, stroke_opacity=0.5, fill_color=BG,
                                 fill_opacity=0.9)
    self.caption("The paper states a route to every allowed remainder, at a bounded cost.",
                 run_time=0.9,
                 added=[FadeOut(f2), FadeOut(note_b), FadeOut(state["counter"]),
                        LaggedStart(*grow_rings, lag_ratio=0.12),
                        FadeIn(plate), FadeIn(block), FadeIn(stated)])
    self.zoom_to(self.at(-3.75, 0.3, 0), zoom=2.2, run_time=1.2,
                 added=focus(block, [r1]) + [dim(g, 0.4) for g in rings])
    self.until(31.6)
    self.play(*focus(block, [r2]), run_time=0.3)
    self.until(32.35)
    self.play(*focus(block, [r3]), run_time=0.3)
    self.until(33.1)
    self.cam(center=C2, phi=15, theta=-90, zoom=1.0, run_time=0.9,
             added=focus(block, [block]))
    self.until(34.0)


# ----------------------------------------------------------------------
# Act 5: Fewer terms weigh more (26.2 s)
# ----------------------------------------------------------------------
def act_05(self):
    at = self.at

    def slab(dims, pos, color, op, sop=0.7):
        p = Prism(dimensions=dims, fill_color=color, fill_opacity=op, stroke_width=1)
        p.set_stroke(color, width=1, opacity=sop)
        p.move_to(pos)
        return p

    def frame_note(text, y, role="text", size=30):
        w = self.words(text, size=size, role=role)
        w.move_to(np.array([0.0, y, 0.0]))
        return self.fixed(w)

    # The tilted view of beats 1 to 3, and the world direction that is
    # "to the right on screen" in it: labels are set out along this direction,
    # so each one sits at the height of its own row.
    view_phi, view_theta = 60, -105
    rv = np.array([-math.sin(view_theta * DEGREES), math.cos(view_theta * DEGREES), 0.0])

    # ------------------------------------------------------------ beat 1
    target = int(N("terms_target"))
    forms = [[int(t) for t in N("terms_form%d" % k).split("+")] for k in (1, 2, 3)]
    weights = [Fraction(N("terms_weight%d" % k)) for k in (1, 2, 3)]
    row_len = 4.6
    unit = row_len / target
    x0 = -2.9
    row_y = [1.7, 0.0, -1.7]
    row_z = 0.5

    rows = []
    for terms, y in zip(forms, row_y):
        row = VGroup()
        x = x0
        for term in terms:
            length = term * unit
            row.add(slab([length - 0.08, 0.6, 0.4], at(x + length / 2, y, row_z), ACCENT2, 0.5))
            x += length
        rows.append(row)

    big = self.label(self.num("terms_target", font_size=72), at(0, 0, row_z))
    self.caption("One number, written three ways as a sum of powers of two.",
                 run_time=0.3, added=[FadeIn(big)])
    big_home = at(x0, row_y[0], row_z + 1.3) - 1.3 * rv
    self.play(big.animate.move_to(big_home),
              *[FadeIn(row, shift=UP * 0.5 * y) for row, y in zip(rows, row_y)],
              run_time=0.9)
    self.cam(phi=view_phi, theta=view_theta, run_time=1.8)

    form_labels, count_labels = [], []
    right_end = []
    for k, y in zip((1, 2, 3), row_y):
        f = self.num("terms_form%d" % k, font_size=32)
        form_labels.append(self.label(f, at(x0, y, row_z) - (0.3 + f.width / 2) * rv))
        c = self.words(N("terms_count%d" % k) + " terms", size=LABEL_SIZE, role="muted")
        end = at(x0 + row_len, y, row_z)
        count_labels.append(self.label(c, end + (0.3 + c.width / 2) * rv))
        right_end.append((end, 0.3 + c.width))
    self.play(*[FadeIn(m) for m in form_labels + count_labels], run_time=0.5)
    self.until(7.0)

    # ------------------------------------------------------------ beat 2
    w_max = max(weights)
    weight_labels, tags = [], []
    for k, (end, used) in zip((1, 2, 3), right_end):
        w = self.num("terms_weight%d" % k, font_size=38)
        weight_labels.append(self.label(w, end + (used + 0.25 + w.width / 2) * rv))
        t = self.words("illustration", size=LABEL_SIZE, role="muted")
        tags.append(self.label(t, end + (used + 0.25 + w.width + 0.25 + t.width / 2) * rv))

    brighten = []
    for row, w, edge in zip(rows, weights, (0.95, 0.6, 0.4)):
        brighten.append(row.animate.set_fill(opacity=0.9 * float(w / w_max))
                        .set_stroke(opacity=edge))
    self.caption("The paper states its key idea: fewer terms, more weight.",
                 run_time=0.5,
                 added=brighten + [FadeIn(m) for m in weight_labels + tags])
    self.until(8.3)

    wf = self.formula(r"w(r)", r"=", r"e^{-\lambda r}", font_size=64)
    self.card(wf, run_time=0.4)

    def wf_colours(first, r_first, second, r_second):
        def f(g):
            body = g[1]
            body.set_color(MUTED)
            body[0].set_color(first)
            body[2].set_color(second)
            body[0][2].set_color(r_first)
            body[2][3].set_color(r_second)
            return g
        return ApplyFunction(f, self._card)

    note_r = frame_note("r: the number of terms", 2.05)
    self.play(wf_colours(MUTED, INK, MUTED, INK), FadeIn(note_r), run_time=0.3)
    self.cam(center=at(1.9, 0, row_z), zoom=1.3, run_time=1.0,
             added=[FadeOut(m) for m in form_labels + [big]])
    self.until(10.2)
    note_e = frame_note("the weight: smaller when r is larger", 2.05)
    self.play(wf_colours(MUTED, MUTED, INK, INK), FadeOut(note_r), FadeIn(note_e), run_time=0.3)
    self.until(11.2)
    self.cam(center=self.S, zoom=1.0, run_time=0.8)
    self.until(12.0)

    # ------------------------------------------------------------ beat 3
    # Corridor: the number of slabs is proportional to the logarithm of the
    # number of blocks (the tag on screen says so).
    n_short = 3
    ratio = float(N("old_blocks_exponent")) / float(N("q_log2"))
    n_long = int(round(n_short * ratio))
    pitch = 0.6
    y_near = -2.6
    slabs = []
    for i in range(n_long):
        colour = ACCENT if i == 0 else MUTED
        op = (0.75 if i == 0 else 0.45) * math.exp(-i / 6.0)
        slabs.append(slab([2.2, 0.12, 1.4], at(0, y_near + pitch * i, 0.7), colour,
                          op, sop=min(1.0, 1.6 * op)))

    one_block = self.label("one block =\n" + N("steps_per_block") + " backward steps",
                           at(3.0, y_near, 1.15))
    log_tag = self.label("length on a log scale", at(3.0, y_near, 0.2), role="muted")
    old_tag = self.label(
        MathTex(r"2^{" + N("old_blocks_exponent") + r"}\text{ blocks}", color=INK, font_size=44),
        at(-3.6, 0.6, 0.9))
    leaving = rows + count_labels + weight_labels + tags + [note_e]
    self.caption("The author states the walk shrinks: far fewer blocks of backward steps.",
                 run_time=0.7,
                 added=[FadeOut(m) for m in leaving] + [FadeIn(s) for s in slabs]
                 + [FadeIn(one_block), FadeIn(log_tag), FadeIn(old_tag)])

    drop = MathTex(r"2^{" + N("old_blocks_exponent") + r"}\text{ blocks}", r"\to",
                   r"q\text{ blocks}", r"\qquad 2^{2^{" + N("exp_old") + r"}}", r"\to",
                   r"2^{2^{" + N("exp_new") + r"}}", color=INK)
    drop[3].set_color(MUTED)
    drop[5].set_color(ACCENT)
    for i in (1, 2, 3, 4, 5):
        drop[i].set_opacity(0.0)
    read_old = frame_note("blocks in the first proof, as stated", 2.15, role="muted", size=28)
    self.card(drop, run_time=0.4, added=[FadeIn(read_old)])

    def card_ops(ops):
        def f(g):
            for i, o in enumerate(ops):
                g[1][i].set_opacity(o)
            return g
        return ApplyFunction(f, self._card)

    self.until(14.3)

    last = n_short - 1
    self.play(*[FadeOut(s, shift=DOWN * pitch * (i - last))
                for i, s in enumerate(slabs) if i > last],
              FadeOut(old_tag), run_time=1.2)
    slabs = slabs[:n_short]
    new_tag = self.label(
        MathTex(r"q\text{ blocks: }q\text{ is about }2^{" + N("q_log2") + r"}",
                color=INK, font_size=38),
        at(-4.0, -1.6, 0.9))
    read_new = frame_note("blocks now, as stated", 2.15, role="muted", size=28)
    self.play(FadeIn(new_tag), card_ops([0.35, 1, 1, 0, 0, 0]),
              FadeOut(read_old), FadeIn(read_new), run_time=0.4)
    self.until(18.0)

    # ------------------------------------------------------------ beat 4
    side = 0.8
    x_old, x_new = -1.6, 1.9

    def tower(x, colour, op):
        return [slab([side * 0.96, side * 0.96, side * 0.96], at(x, 0, side * (0.5 + k)),
                     colour, op) for k in range(3)]

    old_tower = tower(x_old, MUTED, 0.35)
    new_tower = tower(x_new, ACCENT, 0.55)
    floor_labels = []
    for k in range(2):
        floor_labels.append(self.label(MathTex("2", color=MUTED, font_size=44),
                                       at(x_old - 1.0, 0, side * (0.5 + k))))
        floor_labels.append(self.label(MathTex("2", color=INK, font_size=44),
                                       at(x_new + 1.0, 0, side * (0.5 + k))))
    top_old = self.label(self.num("exp_old", font_size=48, color=MUTED),
                         at(x_old - 1.35, 0, side * 2.5))
    top_new = self.label(self.num("exp_new", font_size=48, color=ACCENT),
                         at(x_new + 1.2, 0, side * 2.5))

    gone = slabs + [one_block, log_tag, new_tag]
    arriving = old_tower + new_tower + floor_labels + [top_old, top_new]
    self.caption("The paper states the exponent falls from " + N("exp_old") + " to "
                 + N("exp_new") + ".", run_time=0.7,
                 added=[FadeOut(m) for m in gone] + [FadeIn(m) for m in arriving]
                 + [card_ops([1, 1, 1, 1, 1, 1]), FadeOut(read_new)])
    self.cam(center=at(0, 0, 1.7), phi=62, theta=-90, zoom=1.6, run_time=1.3)

    # The old top block travels to the new tower and shrinks into its top block.
    ghost = old_tower[2].copy()
    ghost.set_fill(opacity=0.6)
    self.add(ghost)
    floors_note = frame_note("The change sits two floors up the tower.", 2.15, size=28)
    self.play(ghost.animate.move_to(new_tower[2].get_center()).scale(0.3),
              old_tower[2].animate.set_fill(opacity=0.1),
              FadeIn(floors_note), run_time=1.1)
    self.play(FadeOut(ghost), run_time=0.2)
    self.until(21.6)

    # The staircase of the rungs, far behind: one step for each rung of the
    # ladder, each step lower and nearer; the last one is K = 8.
    rungs = [r.strip() for r in N("ladder").split(",")]
    n_rungs = len(rungs)
    stairs = []
    for i in range(n_rungs):
        back = n_rungs - 1 - i
        h = 0.3 + 0.16 * back
        newest = i == n_rungs - 1
        stairs.append(slab([0.9, 0.3, h], at(5.2, 2.0 + 0.3 * back, h / 2),
                           ACCENT if newest else MUTED,
                           0.85 if newest else 0.3 * math.exp(-back / 6.0),
                           sop=1.0 if newest else 0.5))
    self.cam(center=at(1.5, 0, 1.1), phi=60, theta=-90, zoom=1.15, run_time=1.3,
             added=[FadeOut(floors_note)] + [FadeIn(s) for s in stairs])

    k_old_label = self.formula(r"K", r"=", N("k_old"), font_size=38)
    k_old_label.set_color(MUTED)
    k_old_label = self.label(k_old_label, at(6.45, 2.3, 1.0))
    k_new_label = self.formula(r"K", r"=", N("k_new"), font_size=40)
    k_new_label[2].set_color(ACCENT)
    k_new_label = self.label(k_new_label, at(6.4, 2.0, 0.2))
    self.play(FadeIn(k_old_label), FadeIn(k_new_label), run_time=0.5)
    self.until(25.0)


# ----------------------------------------------------------------------
# Act 6: Status and credit (23.2 s)
# ----------------------------------------------------------------------
def act_06(self):
    R = 3.0           # radius of the two curved wings of the wall
    FLAT = 5.4        # half width of the flat middle panel that carries the code
    Y0 = 2.0          # depth of the wall at its middle
    CW = 0.165        # cell width of the code
    PITCH = 0.38
    k8 = N("k_8")

    def wall_point(u, z, back=0.0):
        """Point of the wall at arc length u and height z."""
        if abs(u) <= FLAT:
            return self.at(u, Y0 + back, z)
        side = 1.0 if u > 0 else -1.0
        a = (abs(u) - FLAT) / R
        return self.at(side * (FLAT + R * math.sin(a)), Y0 + back - R * (1.0 - math.cos(a)), z)

    def wall_y(x):
        return Y0

    def upright(mob, x, y, z):
        mob.rotate(PI / 2, axis=RIGHT)
        mob.move_to(self.at(x, y, z))
        return mob

    def plate(lines, x, z, front=1.0, title_size=26, size=24):
        rows = VGroup()
        for i, text in enumerate(lines):
            if i == 0:
                rows.add(self.words(text, size=title_size, weight=BOLD))
            else:
                rows.add(self.words(text, size=size))
        rows.arrange(DOWN, buff=0.13, aligned_edge=LEFT)
        box = SurroundingRectangle(rows, buff=0.17, stroke_color=ACCENT2, stroke_width=1.5,
                                   fill_color=BG, fill_opacity=0.9)
        group = VGroup(box, rows)
        return upright(group, x, wall_y(x) - front, z)

    # ------------------------------------------------------------ the wall
    backing = Surface(lambda u, v: wall_point(u, v, back=0.06),
                      u_range=[-7.2, 7.2], v_range=[-0.1, 6.25], resolution=(24, 1),
                      fill_color=MUTED, fill_opacity=0.09, stroke_color=MUTED,
                      stroke_width=0.6, stroke_opacity=0.3, checkerboard_colors=False)
    source = [
        "-- Challenge.lean, in outline (our words)",
        "-- Lean 4 with Mathlib; the statement only",
        "",
        "theorem",
        "    -- for every N: the odd n near N",
        "    -- that reach 1 inside both time limits",
        "    -- number at least ⌊N / 2 ^ 2 ^ " + N("exp_new") + "⌋",
        "  sorry",
    ]
    code = lean_block(source, cw=CW, pitch=PITCH, color=MUTED)
    theorem_name = "localized_positive_density"
    name = lean_line(" " * 8 + theorem_name + " :", cw=CW, color=MUTED)
    name.shift(DOWN * PITCH * 3)
    U0, ZTOP = -5.2, 5.7

    def to_wall(p):
        return wall_point(p[0] + U0, p[1] + ZTOP)

    for piece in (code, name):
        piece.apply_function(to_wall)
    writing = VGroup(code, name)
    wall = VGroup(backing, writing)

    # ------------------------------------------------------------ beat 1
    tags = VGroup(
        plate(["collatz-density", "project hub, two papers"], 4.7, 4.9),
        plate(["collatz-density-local", "the K = " + k8 + " Lean package"], 4.7, 3.5),
        plate(["Challenge.lean", "the statement only"], 4.7, 2.1),
    )
    self.caption("The repository states: the K = " + k8 + " theorem is checked in Lean 4.",
                 run_time=0.3, added=[FadeIn(backing)])
    self.cam(center=self.at(-0.5, 0.5, 3.1), phi=70, zoom=1.0, run_time=1.2,
             added=[FadeIn(writing, rate_func=rush_from), FadeIn(tags, lag_ratio=0.2)])
    self.remove(backing, writing)
    self.add(wall)
    self.add(tags)
    rest = VGroup(*[code.rows[i] for i in (3, 4, 5, 6, 7)])
    self.cam(center=self.at(0.5, 0.5, 3.1), run_time=2.4,
             added=[rest.animate.set_color(INK), name.animate.set_color(ACCENT)])
    self.until(7.0)

    # ------------------------------------------------------------ beat 2
    self.caption("The paper states: Rahil Banthia directed; OpenAI GPT via Codex wrote the proofs.",
                 added=[FadeOut(tags)])
    stated = self.words("as the sources state", size=24, role="muted")
    stated.to_corner(UR, buff=0.45)
    self.fixed(stated)
    plates = [
        plate(["Rahil Banthia", "directed the research"], -4.55, 2.15),
        plate(["OpenAI GPT via Codex", "weighted argument,", "Lean proofs, paper draft"],
              -0.45, 2.15),
        plate(["Anthropic Claude Opus", "reviewed the paper"], 3.95, 2.15),
        plate(["Kenny Lau and Axiom Math", "Lean definitions"], -3.3, 0.3),
        plate(["Yaël Dillies and George Shakan", "Plünnecke–Petridis inequality",
               "in Mathlib, after Giorgis Petridis"], 2.6, 0.3),
    ]
    self.cam(center=self.at(0, 0.5, 2.85), zoom=1.0, run_time=0.7,
             added=[FadeIn(stated), FadeIn(plates[0], shift=DOWN * 0.6)])
    for p in plates[1:]:
        self.play(FadeIn(p, shift=DOWN * 0.6), run_time=0.35)
    plate_group = VGroup(*plates)
    self.until(12.0)

    # ------------------------------------------------------------ beat 3
    status = VGroup(
        self.words("The author states the K = " + k8 + " theorem is checked in Lean 4.", size=30),
        self.words("Paper and code are public.", size=30),
        self.words("No human review is claimed.", size=30),
    ).arrange(DOWN, buff=0.2)
    credit = VGroup(
        self.words("Additive routing in the Collatz inverse tree", size=25, slant=ITALIC),
        self.words("Rahil Banthia", size=25, role="muted"),
        self.words("https://github.com/anotb/collatz-density", size=25, role="muted"),
    ).arrange(DOWN, buff=0.14)
    body = VGroup(status, credit).arrange(DOWN, buff=0.5)
    rule = Line(LEFT * 3.0, RIGHT * 3.0, stroke_color=MUTED, stroke_width=1, stroke_opacity=0.6)
    rule.move_to((status.get_bottom() + credit.get_top()) / 2.0)
    card_plate = SurroundingRectangle(body, buff=0.35, stroke_color=ACCENT2, stroke_width=1.5,
                                      fill_color=BG, fill_opacity=0.93)
    ledger = VGroup(card_plate, rule, body)
    ledger.move_to(UP * 0.55)
    self.fixed(ledger)
    self.caption("The author states it is checked. No human review is claimed.")
    self.play(dim(wall, 0.12), dim(plate_group, 0.12), FadeOut(stated), FadeIn(ledger),
              run_time=0.8)
    self.until(17.0)

    # ------------------------------------------------------------ beat 4: the film's world
    # The tree of backward steps from 1 (two levels), computed from the rule.
    a_max = int(N("tree_a_max"))

    def kids(m):
        out = []
        for a in range(1, a_max + 1):
            top = 2 ** a * m - 1
            if top % 3 == 0 and (top // 3) % 2 == 1 and top // 3 != m:
                out.append(top // 3)
        return out

    root = 1
    level1 = kids(root)
    level2 = [(p, c) for p in level1 for c in kids(p)]
    tree_c = np.array([-8.5, -3.0, 0.0])
    pos = {root: self.at(*tree_c)}
    for i, m in enumerate(level1):
        ang = TAU * i / len(level1) + 0.5
        pos[m] = self.at(*(tree_c + np.array([1.0 * math.cos(ang), 1.0 * math.sin(ang), 1.5])))
    for i, (p, c) in enumerate(level2):
        ang = TAU * i / len(level2)
        pos[c] = self.at(*(tree_c + np.array([2.1 * math.cos(ang), 2.1 * math.sin(ang), 3.0])))
    tree = VGroup()
    for m in level1:
        tree.add(Line(pos[root], pos[m], stroke_color=MUTED, stroke_width=2.5, stroke_opacity=0.7))
    for p, c in level2:
        tree.add(Line(pos[p], pos[c], stroke_color=MUTED, stroke_width=2.0, stroke_opacity=0.7))
    for m, point in pos.items():
        tree.add(Dot3D(point, radius=0.11, color=MUTED, resolution=(6, 6)))

    # The staircase of rungs: heights proportional to K.
    ladder = [int(s) for s in N("ladder").split(",")]
    stairs = VGroup()
    for i, k in enumerate(ladder):
        h = 3.6 * k / ladder[0]
        tower = Prism(dimensions=[0.6, 0.6, h], fill_color=MUTED, fill_opacity=0.4,
                      stroke_color=MUTED, stroke_width=0.6)
        tower.move_to(self.at(5.4 + 0.75 * i, -2.6 - 0.45 * i, h / 2.0))
        stairs.add(tower)

    # The field of points.
    field = VGroup()
    for i in range(8):
        for j in range(8):
            field.add(Dot(self.at(-8.6 + 0.62 * i, -10.4 + 0.62 * j, 0.0), radius=0.09,
                          color=MUTED, fill_opacity=0.8))

    # The ridge of the first path: heights proportional to the numbers.
    path = [int(s) for s in N("orbit7_path").split(",")]
    peak = max(path)
    ridge = VGroup()
    last_top = None
    for i, v in enumerate(path):
        h = 3.2 * v / peak
        final = i == len(path) - 1
        col = Prism(dimensions=[0.42, 0.42, h], fill_color=ACCENT if final else MUTED,
                    fill_opacity=0.95 if final else 0.4,
                    stroke_color=ACCENT if final else MUTED, stroke_width=0.6)
        point = self.at(0.4 + 0.5 * i, -9.6, h / 2.0)
        col.move_to(point)
        ridge.add(col)
        if final:
            last_top = self.at(0.4 + 0.5 * i, -9.6, h + 0.9)
    one = self.label(str(path[-1]), last_top, role="accent", size=34)
    question = self.label("?", self.at(0.0, 7.0, 5.9), size=64)

    self.caption("A share that is never zero. The conjecture itself is still open.",
                 added=[FadeOut(ledger)])
    self.cam(center=self.at(0, -4.6, 1.6), phi=64, zoom=0.5, run_time=3.4,
             added=[dim(backing, 1.6), dim(writing, 0.14), FadeOut(plate_group), FadeIn(tree), FadeIn(stairs),
                    FadeIn(field), FadeIn(ridge), FadeIn(one), FadeIn(question)])
    self.until(22.0)


class CollatzDensityLadder(FableKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06}
