"""Fable film kit: the fixed runtime of every act-built scene.

This file is a template. The pipeline never imports it. :mod:`fable.acts`
copies its text into each act folder (as ``fable_kit.py``) and to the top of
the final ``fable_scene.py``, with the four blocks below (PLAN, LOOK, NUMBERS,
NAMES) replaced by the values of the run. The generated file is then
self-contained: Manim and this text, nothing else.

The kit owns the things that must be the same in every act, so that acts can
be written, rendered and repaired one at a time and then joined:

- the stations (one for each act, ``STATION_GAP`` apart) and the flight
  between them (ONE ``move_camera`` call);
- the act clock (``self.until(t)``), so an act lasts exactly its budget;
- the look: colours by role (``BG INK ACCENT ACCENT2 GOOD WARN MUTED``), the
  type (font and sizes) and the camera limits of the look bible;
- headline, caption and formula card (fixed in frame, one of each at a time);
- the numbers of ``numbers.json`` (``N(id)``, ``self.num(id)``): an act never
  types a computed number;
- the clean hand-over: at the end of an act the kit removes all objects and
  puts the camera back in the rest pose (top-down, zoom 1, at the station).

An act rendered alone (``FABLE_ACT=3``) starts where the act before it ends.
The first ``SETUP_FRAMES`` frames of such a render are set-up frames; the
join removes them.

Layout recorder. When the environment variable ``FABLE_LAYOUT`` holds a file
path, the kit records where the text is after each ``play`` and ``wait`` of an
act, and writes the list as JSON at the end of ``construct``. It is off when
the variable is not set: the class then has no ``play`` or ``wait`` of its own.
See ``_layout_box`` for the projection and the Manim internals it relies on.
"""

from manim import *
import json as _json
import os
import re as _re
import sys as _sys
import numpy as np

# >>> PLAN
PLAN = {
    "scene_name": "FableFilm",
    "acts": [{"n": 1, "title": "Act 1", "seconds": 20.0}],
}
# <<< PLAN

# >>> LOOK
LOOK = {
    "name": "House",
    "mood": "",
    "palette": {"background": "#0c0c0b", "text": "#faf9f5", "accent": "#d97757",
                "accent2": "#6a9bcc", "good": "#788c5d", "warn": "#d4a27f",
                "muted": "#b0aea5"},
    "typography": {"text_font": "", "mono_font": "", "headline_size": 64,
                   "caption_size": 30, "label_size": 26},
    "camera": {"max_zoom": 3.0, "max_orbit_rate": 0.12, "move_seconds": 2.0,
               "max_phi": 75.0},
    "symbols": [],
    "set_pieces": {},
    "rules": [],
}
# <<< LOOK

# >>> NUMBERS
NUMBERS = {}
# <<< NUMBERS

# >>> NAMES
NAMES = []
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
