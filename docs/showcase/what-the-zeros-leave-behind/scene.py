"""WhatTheZerosLeaveBehindJourney: an Astra film in 6 acts, 186 s.

Prompt: Make a visually stunning 3D mathematical film on the new OpenAI preprint "The strong Birch and Swinn

Written act by act by the Astra chain (astra.film.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'WhatTheZerosLeaveBehindJourney', 'palette': {'background': '#0c0c0b', 'text': '#faf9f5', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'What the Zeros Leave Behind', 'seconds': 27.0}, {'n': 2, 'title': 'When Even the Slope Disappears', 'seconds': 31.0}, {'n': 3, 'title': 'Two Ways to Make Two', 'seconds': 34.0}, {'n': 4, 'title': 'The Square That Unlocks the Fraction', 'seconds': 30.0}, {'n': 5, 'title': 'What the Surviving Number Means', 'seconds': 36.0}, {'n': 6, 'title': 'One Hidden Number Revealed', 'seconds': 28.0}]}
# <<< PLAN

_PAL = PLAN.get("palette") or {}
BG = _PAL.get("background", "#0c0c0b")
INK = _PAL.get("text", "#faf9f5")
CORAL = _PAL.get("coral", "#d97757")
BLUE = _PAL.get("blue", "#6a9bcc")
OLIVE = _PAL.get("olive", "#788c5d")
GOLD = _PAL.get("gold", "#d4a27f")
GRAY = _PAL.get("gray", "#b0aea5")

STATION_GAP = 18.0
FLY_TIME = 2.0
CLEAR_TIME = 1.2
SETUP_FRAMES = 4
LIGHT_DIR = np.array([-0.55, -0.65, 0.52])
MONO_FONTS = ["Cascadia Mono", "DejaVu Sans Mono", "Consolas", "Liberation Mono", "Courier New"]

# Unicode of Lean source that monospace fonts do not always have:
# (LaTeX, height in cells or None to fit the cell width, vertical offset in cells).
LEAN_GLYPHS = {
    "\u2200": (r"\forall", 1.2, 0.10), "\u2203": (r"\exists", 1.2, 0.10),
    "\u2115": (r"\mathbb{N}", 1.2, 0.10), "\u2124": (r"\mathbb{Z}", 1.2, 0.10),
    "\u211a": (r"\mathbb{Q}", 1.35, 0.03), "\u211d": (r"\mathbb{R}", 1.2, 0.10),
    "\u2102": (r"\mathbb{C}", 1.2, 0.10), "\u2192": (r"\to", None, -0.05),
    "\u2190": (r"\leftarrow", None, -0.05), "\u2194": (r"\leftrightarrow", None, -0.05),
    "\u21a6": (r"\mapsto", None, -0.05), "\u2264": (r"\le", 1.0, -0.02),
    "\u2265": (r"\ge", 1.0, -0.02), "\u2260": (r"\ne", 1.1, 0.0),
    "\u220f": (r"\prod", 1.45, 0.08), "\u2211": (r"\sum", 1.45, 0.08),
    "\u2208": (r"\in", 0.95, -0.03), "\u2209": (r"\notin", 1.2, 0.0),
    "\u2286": (r"\subseteq", 1.0, -0.02), "\u2227": (r"\land", 0.95, -0.03),
    "\u2228": (r"\lor", 0.95, -0.03), "\u00ac": (r"\neg", None, -0.05),
    "\u00d7": (r"\times", 0.8, -0.05), "\u00b7": (r"\cdot", 0.2, 0.0),
    "\u221e": (r"\infty", None, -0.05), "\u2218": (r"\circ", 0.5, -0.05),
    "\u2191": (r"\uparrow", 1.2, 0.05), "\u221a": (r"\surd", 1.3, 0.05),
    "\u27e8": (r"\langle", 1.4, 0.05), "\u27e9": (r"\rangle", 1.4, 0.05),
    "\u2016": (r"\|", 1.4, 0.05), "\u2223": (r"\mid", 1.4, 0.05),
    "\u2225": (r"\parallel", 1.4, 0.05), "\u2243": (r"\simeq", None, -0.05),
    "\u2245": (r"\cong", None, -0.02), "\u2248": (r"\approx", None, -0.05),
    "\u2261": (r"\equiv", None, -0.05), "\u2295": (r"\oplus", 1.0, -0.02),
    "\u2297": (r"\otimes", 1.0, -0.02), "\u22a4": (r"\top", 1.1, 0.05),
    "\u22a5": (r"\bot", 1.1, 0.05), "\u2205": (r"\emptyset", 1.2, 0.05),
    "\u222b": (r"\int", 1.6, 0.05), "\u2202": (r"\partial", 1.2, 0.08),
    "\u230a": (r"\lfloor", 1.4, 0.05),
    "\u230b": (r"\rfloor", 1.4, 0.05), "\u2308": (r"\lceil", 1.4, 0.05),
    "\u2309": (r"\rceil", 1.4, 0.05), "\u207b": (r"{}^{-}", 0.25, 0.55),
    "\u00b9": (r"{}^{1}", 0.7, 0.45), "\u00b2": (r"{}^{2}", 0.7, 0.45),
    "\u00b3": (r"{}^{3}", 0.7, 0.45), "\u2080": (r"{}_{0}", 0.7, -0.45),
    "\u2081": (r"{}_{1}", 0.7, -0.45), "\u2082": (r"{}_{2}", 0.7, -0.45),
    "\u03b1": (r"\alpha", 0.8, -0.10), "\u03b2": (r"\beta", 1.3, 0.0),
    "\u03b3": (r"\gamma", 1.1, -0.25), "\u03b4": (r"\delta", 1.2, 0.08),
    "\u03b5": (r"\varepsilon", 0.8, -0.10), "\u03b6": (r"\zeta", 1.3, 0.0),
    "\u03b8": (r"\theta", 1.2, 0.08), "\u03ba": (r"\kappa", 0.8, -0.10),
    "\u03bb": (r"\lambda", 1.2, 0.08), "\u03bc": (r"\mu", 1.1, -0.25),
    "\u03bd": (r"\nu", 0.8, -0.10), "\u03c0": (r"\pi", 0.8, -0.10),
    "\u03c1": (r"\rho", 1.1, -0.25), "\u03c3": (r"\sigma", 0.8, -0.10),
    "\u03c4": (r"\tau", 0.8, -0.10), "\u03c6": (r"\varphi", 1.1, -0.25),
    "\u03c7": (r"\chi", 1.1, -0.25), "\u03c8": (r"\psi", 1.3, 0.0),
    "\u03c9": (r"\omega", 0.8, -0.10), "\u0393": (r"\Gamma", 1.2, 0.10),
    "\u0394": (r"\Delta", 1.2, 0.10), "\u039b": (r"\Lambda", 1.2, 0.10),
    "\u03a3": (r"\Sigma", 1.2, 0.10), "\u03a9": (r"\Omega", 1.2, 0.10),
    "\u2119": (r"\mathbb{P}", 1.2, 0.10), "\U0001d53d": (r"\mathbb{F}", 1.2, 0.10),
    "\U0001d538": (r"\mathbb{A}", 1.2, 0.10), "\U0001d4de": (r"\mathcal{O}", 1.2, 0.10),
}


def _act_order(n):
    return [a["n"] for a in PLAN["acts"]].index(n)


def station(n):
    """World centre of the station of act ``n``."""
    return np.array([STATION_GAP * _act_order(n), 0.0, 0.0])


def _chosen_acts():
    """Act numbers from ``M2M_ACT`` ("3", "3,5" or "2-4"); empty set: all acts."""
    out = set()
    for piece in os.environ.get("M2M_ACT", "").split(","):
        piece = piece.strip()
        if "-" in piece:
            a, b = piece.split("-", 1)
            out.update(range(int(a), int(b) + 1))
        elif piece:
            out.add(int(piece))
    return out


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
    """Stroke copies behind ``mob`` (a VGroup): the Astra emphasis layer."""
    layers = VGroup()
    for width, opacity in widths:
        copy = mob.copy()
        copy.set_fill(opacity=0)
        copy.set_stroke(color or mob.get_color(), width=width, opacity=opacity)
        layers.add(copy)
    layers.shift(IN * 0.01)
    return layers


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


class AstraKit:
    """Mixin for the film class: ``class Film(AstraKit, ThreeDScene)``."""

    #: act number -> function(self). The assembler fills it.
    ACT_FUNCS = {}

    # ------------------------------------------------------------ film loop
    def construct(self):
        self.camera.background_color = BG
        self._cap = None
        self._card = None
        self._ambient = False
        self._deck_now = None
        chosen = _chosen_acts()
        previous = None
        for act in PLAN["acts"]:
            n = act["n"]
            if n not in self.ACT_FUNCS or (chosen and n not in chosen):
                continue
            order = _act_order(n)
            self._begin_act(act, cold=previous is None or order != previous + 1)
            self.ACT_FUNCS[n](self)
            self._end_act(act)
            previous = order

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

    def cam(self, center=None, phi=None, theta=None, zoom=None, run_time=2.0, added=(), **kw):
        """ONE ``move_camera``. Angles in degrees; ``None`` keeps a value.

        ``center`` is a world point or a mobject. ``added`` are animations
        that play during the move.
        """
        self.stop_orbit()
        args = {}
        if phi is not None:
            args["phi"] = phi * DEGREES
        if theta is not None:
            args["theta"] = theta * DEGREES
        if zoom is not None:
            args["zoom"] = zoom
        if center is not None:
            point = center.get_center() if isinstance(center, Mobject) else center
            args["frame_center"] = np.array(point, dtype=float)
        self.move_camera(added_anims=list(added), run_time=run_time, **args, **kw)

    def zoom_to(self, target, zoom=2.5, run_time=2.5, added=()):
        """Top-down zoom into ``target`` (a mobject or a point)."""
        self.cam(center=target, phi=0, theta=-90, zoom=zoom, run_time=run_time, added=added)

    def pull_back(self, run_time=2.0, phi=0, theta=-90, zoom=1.0, added=()):
        """Back to the whole station."""
        self.cam(center=self.S, phi=phi, theta=theta, zoom=zoom, run_time=run_time, added=added)

    def orbit(self, rate=0.08):
        """Start ambient camera rotation (rate at most 0.16)."""
        self.stop_orbit()
        self.begin_ambient_camera_rotation(rate=min(abs(rate), 0.16) * (1 if rate >= 0 else -1))
        self._ambient = True

    def stop_orbit(self):
        if self._ambient:
            self.stop_ambient_camera_rotation()
            self._ambient = False

    # ------------------------------------------------------------ fixed-in-frame text
    def fixed(self, mob):
        """Register ``mob`` as fixed in frame, not yet visible. FadeIn it afterwards."""
        self.add_fixed_in_frame_mobjects(mob)
        self.remove(mob)
        return mob

    def headline(self, text, hold=1.6, size=64, fade=0.6):
        """Full-screen plain statement: fade in, hold, fade out. Clears caption and card."""
        plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                          stroke_width=0, fill_color=BG, fill_opacity=0.92)
        words = Text(text, font_size=max(size, 64), color=INK, weight=BOLD, line_spacing=0.9)
        if words.width > 12.6:
            words.scale_to_fit_width(12.6)
        group = self.fixed(VGroup(plate, words))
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
            words = Text(text, slant=ITALIC, font_size=30, color=INK)
            if words.width > 13.0:
                words.scale_to_fit_width(13.0)
            plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                              fill_color=BG, fill_opacity=0.8)
            group = VGroup(plate, words)
            group.to_edge(DOWN, buff=0.35)
            new = self.fixed(group)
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

        ``parts`` are MathTex strings (or one ready mobject). A new card
        replaces the old one. Returns the formula mobject, so its parts can be
        coloured BEFORE the call by passing a ready MathTex. ``card(None)``
        removes the card.
        """
        anims = self._card_out()
        body = None
        if parts and parts[0] is not None:
            body = parts[0] if isinstance(parts[0], Mobject) else MathTex(*parts, color=INK, **kw)
            if body.width > 11.5:
                body.scale_to_fit_width(11.5)
            plate = SurroundingRectangle(body, buff=0.2, stroke_color=GRAY, stroke_width=1,
                                         fill_color=BG, fill_opacity=0.85)
            group = VGroup(plate, body)
            group.to_edge(UP, buff=0.35)
            new = self.fixed(group)
            anims = anims + [FadeIn(new)]
            self._card = new
        anims += list(added)
        if anims:
            self.play(*anims, run_time=run_time)
        return body

import math
from fractions import Fraction
from itertools import product


# ----------------------------------------------------------------------
# Act 1: What the Zeros Leave Behind (27 s)
# ----------------------------------------------------------------------
def act_01(self):
    # Source inputs for the example in section 1.1.
    cubic = np.array([1, 1, -2, 0], dtype=int)
    conductor = 389
    central_input = 1
    lift = 0.9

    def screen(x=0, y=0):
        return self.at(x, y) - self.S

    def remaining(end):
        return max(0.1, end - self.now() - 1e-7)

    def fitted_text(words, size, color=INK, width=12.8, **kwargs):
        line = Text(words, font_size=size, color=color, **kwargs)
        if line.width > width:
            line.scale_to_fit_width(width)
        return line

    def headline_pair(first, second, size):
        rows = VGroup(*[
            fitted_text(line, size, font='Liberation Serif', weight=BOLD,
                        disable_ligatures=True)
            for line in (first, second)
        ])
        rows.arrange(DOWN, buff=0.34).move_to(screen())
        return self.fixed(rows)

    def lower_third(words):
        line = fitted_text(words, 30, font='Liberation Sans', slant=ITALIC,
                           width=13.0)
        plate = RoundedRectangle(
            width=line.width + 0.42, height=line.height + 0.28,
            corner_radius=0.12, stroke_width=0,
            fill_color=BG, fill_opacity=0.92,
        )
        return self.fixed(VGroup(plate, line).move_to(screen(0, -3.15)))

    def replace_line(old, words):
        new = lower_third(words)
        self.remove(old)
        self.add(new)
        return new

    def window(start, stop, duration, easing=smooth):
        return squish_rate_func(easing, start / duration, stop / duration)

    # b1. The underline is measured on the actual five title glyphs.
    title = headline_pair('What the Zeros', 'Leave Behind', 78)
    zeros = title[0][-5:]
    baseline = zeros.get_bottom()[1] - 0.105
    rule = Line(
        screen(zeros.get_left()[0], baseline),
        screen(zeros.get_right()[0], baseline),
        color=GOLD, stroke_width=2.5,
    )
    illumination = self.fixed(VGroup(
        rule.copy().set_stroke(GOLD, width=10, opacity=0.08),
        rule.copy().set_stroke(GOLD, width=5, opacity=0.19),
        rule,
    ))
    self.play(FadeIn(title), run_time=0.5)
    self.play(Create(illumination, lag_ratio=0,
                     rate_func=window(0, 0.82, 1.2)),
              run_time=remaining(3.7))
    self.play(FadeOut(title), FadeOut(illumination), run_time=remaining(4.2))
    self.until(4.2)

    # b2. A question before any notation.
    question = headline_pair('Can a curve reveal', 'a hidden number?', 68)
    self.play(FadeIn(question), run_time=0.5)
    self.until(6.0)
    self.play(FadeOut(question), run_time=remaining(6.5))
    self.until(6.5)

    # b3. Keep the article and the final punctuation in warm white.
    statement = headline_pair('A curve can predict', 'a hidden number.', 66)
    statement[1][2:-1].set_color(GOLD)
    self.play(FadeIn(statement), run_time=0.5)
    self.until(8.3)
    self.play(FadeOut(statement), run_time=remaining(8.8))
    self.until(8.8)

    # b4. The source title is one two-line bibliographic unit.
    edition = fitted_text('OpenAI preprint · December 25, 2026', 30, GRAY,
                          font='Liberation Sans')
    paper = VGroup(*[
        fitted_text(line, 40, font='Liberation Serif')
        for line in (
            'The strong Birch and Swinnerton-Dyer',
            'conjecture for elliptic curves over Q',
        )
    ]).arrange(DOWN, buff=0.18)
    section = fitted_text('§1.1 · A quotient in rank two', 30, GRAY,
                          font='Liberation Sans')
    source = VGroup(edition, paper, section).arrange(DOWN, buff=0.56)
    source.move_to(screen(0, 0.45))
    for component in source:
        self.fixed(component)
    caption = lower_third(
        'The preprint announces a proof of the leading-coefficient formula.'
    )
    self.play(
        LaggedStart(FadeIn(edition), FadeIn(paper), FadeIn(section),
                    lag_ratio=0.58),
        FadeIn(caption, rate_func=window(0, 0.65, 2.1)),
        run_time=remaining(10.9),
    )
    self.until(12.5)
    self.play(*[FadeOut(component) for component in source], FadeOut(caption),
              run_time=remaining(13.4))
    self.until(13.4)

    # Completing the square gives (2y+1)^2 = 1+4g(x).
    discriminant = 4 * cubic
    discriminant[-1] += 1
    roots = np.roots(discriminant)
    real_roots = sorted(float(root.real) for root in roots
                        if abs(root.imag) < 1e-10)
    if len(real_roots) != 3:
        raise ValueError('Expected three real branch meetings for this cubic')
    left, middle, right = real_roots
    clip_x = 2

    def g(x):
        return np.polyval(cubic, x)

    def branch_pair(lo, hi, closed):
        angles = np.linspace(0, math.pi / 2, 121)
        xs = lo + (hi - lo) * np.sin(angles) ** 2
        xs[0], xs[-1] = lo, hi
        ds = 1 + 4 * g(xs)
        for index in ((0, -1) if closed else (0,)):
            if abs(ds[index]) > 1e-9:
                raise ValueError('A branch endpoint is not a discriminant root')
            ds[index] = 0
        if np.any(ds < 0):
            raise ValueError('A sampled point lies outside the real locus')
        radical = np.sqrt(ds)
        upper = np.column_stack((xs, (-1 + radical) / 2))
        lower = np.column_stack((xs, (-1 - radical) / 2))
        return upper, lower

    oval_upper, oval_lower = branch_pair(left, middle, True)
    open_upper, open_lower = branch_pair(right, clip_x, False)
    # Join only at genuine branch meetings. The gap between components stays empty.
    oval_xy = np.vstack((oval_upper, oval_lower[-2::-1]))
    open_xy = np.vstack((open_lower[::-1], open_upper[1:]))
    all_xy = np.vstack((oval_xy, open_xy))
    minimum = all_xy.min(axis=0)
    maximum = all_xy.max(axis=0)
    midpoint = (minimum + maximum) / 2
    scale = min(7.8 / (maximum[0] - minimum[0]),
                4.4 / (maximum[1] - minimum[1]))

    def locus_point(x, y, height=0):
        return self.at(scale * (x - midpoint[0]),
                       scale * (y - midpoint[1]), height)

    def locus_path(samples, height, color, width, opacity):
        path = VMobject()
        path.set_points_smoothly([locus_point(x, y, height) for x, y in samples])
        path.set_fill(opacity=0)
        path.set_stroke(color=color, width=width, opacity=opacity)
        return path

    # The lift is a display convention. Both planes use the same uniform scale.
    paths = VGroup(*[
        locus_path(samples, lift, CORAL, 3.2, 1)
        for samples in (oval_xy, open_xy)
    ])
    projection = VGroup(*[
        locus_path(samples, 0, GRAY, 1.8, 0.53)
        for samples in (oval_xy, open_xy)
    ])
    halo = glow(paths, CORAL, widths=((12, 0.08), (7, 0.18)))
    grid = VGroup()
    for x in range(math.floor(minimum[0]), math.ceil(maximum[0]) + 2):
        grid.add(Line(locus_point(x, minimum[1] - 0.35),
                      locus_point(x, maximum[1] + 0.35),
                      color=GRAY, stroke_width=1.15 if x == 0 else 0.8,
                      stroke_opacity=0.30 if x == 0 else 0.14))
    for y in range(math.ceil(minimum[1]), math.floor(maximum[1]) + 1):
        grid.add(Line(locus_point(minimum[0] - 1.2, y),
                      locus_point(maximum[0] + 1.2, y),
                      color=GRAY, stroke_width=1.15 if y == 0 else 0.8,
                      stroke_opacity=0.30 if y == 0 else 0.14))
    meeting_points = [(root, -1 / 2) for root in real_roots]
    meeting_points.extend([tuple(open_lower[-1]), tuple(open_upper[-1])])
    guides = VGroup(*[
        Line(locus_point(x, y), locus_point(x, y, lift),
             color=GRAY, stroke_width=1.3, stroke_opacity=0.42)
        for x, y in meeting_points
    ])

    equation = MathTex(r'y^2+y', r'=', r'x^3+x^2-2x',
                       font_size=44, color=INK)
    equation[0].set_color(CORAL)
    equation[2].set_color(CORAL)
    card_plate = RoundedRectangle(
        width=equation.width + 0.6, height=equation.height + 0.32,
        corner_radius=0.14, stroke_color=GRAY, stroke_width=1,
        stroke_opacity=0.36, fill_color=BG, fill_opacity=1,
    )
    card = self.fixed(VGroup(card_plate, equation).move_to(screen(0, 3.05)))
    caption = lower_third(
        f'The preprint studies this elliptic curve of conductor {conductor}.'
    )

    # b5. Projection, guides and lifted paths appear during one continuous tilt.
    view_center = self.at(0, 0, lift / 2)
    reveal = LaggedStart(
        FadeIn(grid, run_time=0.75),
        Create(projection, lag_ratio=0.08, run_time=1.15),
        Create(guides, lag_ratio=0.09, run_time=0.75),
        Create(paths, lag_ratio=0.08, run_time=1.35),
        FadeIn(halo, run_time=0.85),
        lag_ratio=0.32,
    )
    self.cam(
        center=view_center, phi=58, theta=-96.2, zoom=1,
        run_time=remaining(15.5),
        added=[reveal,
               FadeIn(caption, rate_func=window(0, 0.42, 2.1)),
               FadeIn(card, rate_func=window(0.12, 0.72, 2.1))],
    )
    self.until(15.5)

    # b6. The narrow moving highlights are copies. The base paths stay intact.
    caption = replace_line(
        caption, 'This is the real shape of the curve in the example.'
    )
    highlights = AnimationGroup(*[
        ShowPassingFlash(
            path.copy().set_stroke(INK, width=2.2, opacity=0.95),
            time_width=0.105,
            rate_func=window(0, 2.3, 3.1, linear),
        )
        for path in paths
    ])
    self.cam(center=view_center, phi=58, theta=-83.8, zoom=1,
             run_time=remaining(18.6), rate_func=linear, added=[highlights])
    self.until(18.6)

    # The parameter axis has its own coordinate map, independent of the cubic.
    axis_y = -0.65

    def input_x(s):
        return 2.5 * (s - central_input)

    center_x = input_x(central_input)
    axis = Line(self.at(-4.8, axis_y), self.at(4.8, axis_y),
                stroke_color=GRAY, stroke_width=1.6, stroke_opacity=0.58)
    center_dot = Dot(self.at(center_x, axis_y), radius=0.085, color=GOLD)
    center_dot.set_z_index(3)
    new_caption = lower_third(
        'The curve has an associated function called an L-function.'
    )

    # b7. Clear the real locus before introducing the independent input axis.
    first_phase = window(0, 0.95, 1.6)
    second_phase = window(0.95, 1.6, 1.6)
    self.cam(
        center=self.at(0, 0), phi=0, theta=-90, zoom=1,
        run_time=remaining(20.2),
        added=[
            *[FadeOut(mob, rate_func=first_phase)
              for mob in (grid, projection, guides, paths, halo, card)],
            FadeOut(caption, rate_func=window(0.77, 0.95, 1.6)),
            FadeIn(axis, rate_func=second_phase),
            FadeIn(center_dot, rate_func=second_phase),
            FadeIn(new_caption, rate_func=window(0.95, 1.38, 1.6)),
        ],
    )
    caption = new_caption
    self.until(20.2)

    # b8. The gold marker is the input one, not a measured function value.
    associated = MathTex(r'L(', r'E', r',s)', r'\qquad s', r'=',
                         str(central_input), font_size=58, color=INK)
    associated[1].set_color(CORAL)
    associated[2][1].set_color(GOLD)
    associated[3].set_color(GOLD)
    associated[5].set_color(GOLD)
    associated.move_to(self.at(0, 0.85))
    inward = VGroup(*[
        Line(self.at(center_x + direction * 4.8, axis_y),
             self.at(center_x + direction * 0.11, axis_y),
             color=GRAY, stroke_width=2.6, stroke_opacity=0.94)
        for direction in (-1, 1)
    ])
    caption = replace_line(
        caption, 'We want the first nonzero term near the central input, one.'
    )
    self.play(Write(associated), Create(inward, lag_ratio=0),
              run_time=remaining(21.4))
    self.until(22.3)
    self.play(FadeOut(associated), FadeOut(axis), FadeOut(inward),
              run_time=remaining(23.0))
    self.until(23.0)

    # b9. Illustrative scales only. No numerical coefficient of E is assigned.
    scales = (Fraction(1, 2), Fraction(1, 1), Fraction(2, 1))
    tones = (GRAY, interpolate_color(ManimColor(GRAY), ManimColor(INK), 0.5), INK)

    def model_point(t, a):
        return self.at(center_x + 2.1 * t, axis_y + 0.8 * float(a) * t ** 2)

    profiles = VGroup(*[
        ParametricFunction(
            lambda t, a=a: model_point(t, a),
            t_range=[-1.1, 1.1, 0.02], color=tone, stroke_width=3,
        )
        for a, tone in zip(scales, tones)
    ])
    schematic = self.fixed(
        fitted_text('Schematic', 30, GRAY, font='Liberation Sans')
        .move_to(screen(0, 2.25))
    )
    tracker = ValueTracker(0.9)
    probes = VGroup(*[
        Dot(model_point(tracker.get_value(), a), radius=0.068,
            color=GOLD, stroke_color=BG, stroke_width=1.1)
        for a in scales
    ])
    probes.set_z_index(4)
    caption = replace_line(
        caption, 'The coefficient tells us how strongly the function rises or falls.'
    )
    self.play(
        FadeIn(schematic, rate_func=window(0, 0.28, 0.8)),
        LaggedStart(*[Create(profile) for profile in profiles], lag_ratio=0.17),
        FadeIn(probes, rate_func=window(0.58, 0.8, 0.8)),
        run_time=remaining(23.8),
    )
    for probe, a in zip(probes, scales):
        probe.add_updater(lambda mob, a=a: mob.move_to(model_point(tracker.get_value(), a)))
    self.play(tracker.animate.set_value(0), run_time=remaining(24.45))
    self.play(tracker.animate.set_value(0.65), run_time=remaining(25.0))
    for probe, a in zip(probes, scales):
        probe.clear_updaters()
        probe.move_to(model_point(tracker.get_value(), a))
    self.remove(tracker)
    # The kit finishes the last frame of the hold and owns the clear-out.
    self.until(25.8 - 1 / config.frame_rate)


# ----------------------------------------------------------------------
# Act 2: When Even the Slope Disappears (31 s)
# ----------------------------------------------------------------------
def act_02(self):
    # Source inputs from §1.1. The theorem invoked there supplies the order.
    central = 1
    twists = (("E", 1, 2), ("F_0", -2, 0), ("F_1", -1, 1))
    rank = twists[0][2]
    order = rank
    normalization = Fraction(1, math.factorial(order))
    assert normalization == Fraction(1, 2)
    rank_word = ("zero", "one", "two")[rank]
    face = "Liberation Sans"
    current_caption = None

    def screen(x, y):
        return self.at(x, y) - self.S

    def headline(first, second, accent, color, size, fade, hold):
        upper = Text(first, font=face, font_size=size, weight=BOLD, color=INK)
        lower = Text(second, font=face, font_size=size, weight=BOLD,
                     color=INK, t2c={accent: color}, disable_ligatures=True)
        words = VGroup(upper, lower).arrange(DOWN, buff=0.28)
        if words.width > 12.6:
            words.scale_to_fit_width(12.6)
        words.move_to(screen(0, 0))
        plate = Rectangle(width=15, height=8.5, stroke_width=0,
                          fill_color=BG, fill_opacity=0.96)
        plate.move_to(screen(0, 0))
        title = self.fixed(VGroup(plate, words))
        self.play(FadeIn(title), run_time=fade)
        self.wait(hold)
        self.play(FadeOut(title), run_time=fade)

    def caption(text):
        # Replace the line at a cut so camera moves use their entire envelope.
        nonlocal current_caption
        if current_caption is not None:
            self.remove(current_caption)
            current_caption = None
        if text is None:
            return
        words = Text(text, font=face, slant=ITALIC, font_size=30, color=INK)
        if words.width > 13.0:
            words = Text(text, font=face, slant=ITALIC, font_size=28, color=INK)
        if words.width > 13.0:
            words.scale_to_fit_width(13.0)
        words.move_to(screen(0, -3.15))
        plate = SurroundingRectangle(words, buff=0.13, stroke_width=0,
                                     fill_color=BG, fill_opacity=0.94)
        current_caption = self.fixed(VGroup(plate, words))
        self.add(current_caption)

    def floor_formula(parts, y, size, max_width):
        formula = MathTex(*parts, font_size=size, color=INK)
        if formula.width > max_width:
            formula.scale_to_fit_width(max_width)
        return formula.move_to(self.at(0, y))

    def round_line(start, end, color, width, opacity=1):
        return Line(start, end, color=color, stroke_width=width,
                    stroke_opacity=opacity, cap_style=CapStyleType.ROUND)

    # 10 — A2_open
    headline("At the center,", "even the slope is zero.",
             "slope", CORAL, 68, 0.6, 1.4)
    self.until(4.6)

    # 11 — A2_theorem_head
    headline("A theorem connects", "two counts.",
             "two counts", GOLD, 68, 0.6, 1.2)
    self.until(7.0)

    # 12 — A2_lattice. These basis vectors are illustrative display data.
    basis = np.array([[0.78, 0.12], [0.16, 0.68]])[:rank]
    origin = self.at(0, 0.1)

    def lattice_point(i, j):
        x, y = np.array([i, j]) @ basis
        return self.at(x, 0.1 + y)

    indices = [(i, j) for i in range(-2, 3) for j in range(-2, 3)]
    indices.sort(key=lambda ij: np.linalg.norm(lattice_point(*ij) - origin))
    dots = VGroup()
    for i, j in indices:
        point = lattice_point(i, j)
        offset = point - origin
        distances = []
        for bx, by in basis:
            vector = self.at(2 * bx, 0.1 + 2 * by) - origin
            t = np.clip(np.dot(offset, vector) / np.dot(vector, vector), 0, 1)
            distances.append(np.linalg.norm(offset - t * vector))
        proximity = math.exp(-min(distances) ** 2 / 0.48)
        dot = Dot(point, radius=0.054 + 0.022 * proximity,
                  color=interpolate_color(ManimColor(GRAY), ManimColor(INK),
                                          0.65 * proximity),
                  fill_opacity=0.55 + 0.45 * proximity, stroke_width=0)
        dots.add(dot)

    arrows = []
    for bx, by in basis:
        arrows.append(Arrow(origin, self.at(2 * bx, 0.1 + 2 * by),
                            buff=0, color=CORAL, stroke_width=6,
                            max_tip_length_to_length_ratio=0.19,
                            max_stroke_width_to_length_ratio=5))
    lattice_label = Text("Schematic · Rank " + rank_word, font=face,
                         font_size=30, color=GRAY,
                         t2c={"Rank " + rank_word: CORAL})
    lattice_label.move_to(screen(0, 2.55))
    self.fixed(lattice_label)
    caption("Rank counts independent rational-point directions after setting torsion aside.")
    self.play(LaggedStart(*[FadeIn(dot, scale=0.45) for dot in dots],
                          lag_ratio=0.095), run_time=1.3)
    self.remove(*list(dots))
    self.add(dots)
    self.play(LaggedStart(*[GrowArrow(arrow) for arrow in arrows],
                          lag_ratio=0.24), FadeIn(lattice_label), run_time=0.8)
    self.until(9.9)

    # 13 — A2_rank_and_order. Credit the theorem before moving either count.
    caption("The preprint invokes a theorem equating rank and vanishing order.")
    emblems = []
    for k, (bx, by) in enumerate(basis):
        direction = np.array([bx, by, 0.0]) / math.hypot(bx, by)
        center = self.at(-2.5 + 0.82 * (k - (rank - 1) / 2), -0.95)
        emblem = Arrow(center - 0.32 * direction, center + 0.32 * direction,
                       buff=0, color=CORAL, stroke_width=4,
                       max_tip_length_to_length_ratio=0.32,
                       max_stroke_width_to_length_ratio=7)
        emblems.append(emblem)
    self.play(FadeOut(dots), FadeOut(lattice_label),
              *[Transform(arrow, emblem) for arrow, emblem in zip(arrows, emblems)],
              run_time=0.65)

    rank_and_order = floor_formula(
        (r"\operatorname{rank}(E)", r"=",
         rf"\operatorname{{ord}}_{{s={central}}}L(E,s)", r"=", str(rank)),
        1.05, 54, 11.4)
    rank_and_order[0][-2].set_color(CORAL)
    rank_and_order[1].set_color(GOLD)
    rank_and_order[2][-4].set_color(CORAL)
    rank_and_order[4].set_color(CORAL)
    slot_x = rank_and_order[2].get_center()[0] - self.S[0]
    slots = VGroup()
    strokes = []
    for k in range(order):
        x = slot_x + (k - (order - 1) / 2) * 1.04
        slot = RoundedRectangle(width=0.86, height=0.46, corner_radius=0.15,
                                stroke_color=GRAY, stroke_width=1.7,
                                stroke_opacity=0.68, fill_opacity=0)
        slot.move_to(self.at(x, -0.95))
        slots.add(slot)
        strokes.append(round_line(self.at(x - 0.26, -0.95),
                                  self.at(x + 0.26, -0.95), CORAL, 6))
    self.play(LaggedStart(*[FadeIn(part, shift=0.07 * UP)
                            for part in rank_and_order],
                          FadeIn(slots), lag_ratio=0.35), run_time=1.35)
    self.remove(*list(rank_and_order))
    self.add(rank_and_order)
    self.until(13.0)

    # 14 — The arrowheads become the two matching power strokes.
    caption("The order counts powers of displacement in the first surviving term.")
    tips = []
    for arrow in arrows:
        tip = arrow.get_tip()
        arrow.remove(tip)
        self.add(tip)
        tips.append(tip)
    self.play(
        LaggedStart(*[ReplacementTransform(tip, stroke, path_arc=-0.28)
                      for tip, stroke in zip(tips, strokes)], lag_ratio=0.28),
        *[FadeOut(arrow, rate_func=lambda t: smooth(min(1, 2.5 * t)))
          for arrow in arrows], run_time=1.1)
    self.until(14.8)
    self.play(FadeOut(rank_and_order), FadeOut(slots),
              *[FadeOut(stroke) for stroke in strokes], run_time=0.5)
    self.until(15.3)

    # 15 — Signed real displacement. The axis is independent of the cubic.
    caption("Subtracting one measures how far we are from the center, with direction.")
    displacement = floor_formula((r"z", r"=", rf"s-{central}"), 1.65, 58, 10)
    displacement[0].set_color(GOLD)
    displacement[2][0].set_color(GOLD)
    z = ValueTracker(0.9)
    x_scale = 2.1
    y_scale = 0.85
    axis_y = -0.65
    profile_y = -1.35
    extent = 3.65
    baseline = round_line(self.at(-extent, axis_y), self.at(extent, axis_y),
                          GRAY, 2.1, 0.72)
    ring = Circle(radius=0.105, color=GOLD, stroke_width=2.8,
                  fill_color=BG, fill_opacity=1).move_to(self.at(0, axis_y))
    signed = round_line(self.at(0, axis_y), self.at(x_scale * z.get_value(), axis_y),
                        GOLD, 4.2)
    probe = Dot(self.at(x_scale * z.get_value(), axis_y), radius=0.085,
                color=GOLD, stroke_width=0)
    axis = VGroup(baseline, signed, ring, probe)

    def update_axis(group):
        value = z.get_value()
        y = group[0].get_center()[1] - self.S[1]
        center = self.at(0, y)
        endpoint = self.at(x_scale * value, y)
        group[1].set_points_as_corners([center, endpoint])
        group[1].set_stroke(opacity=0 if abs(value) < 1e-9 else 1)
        group[3].move_to(endpoint)

    self.play(Write(displacement), FadeIn(axis), run_time=0.65)
    axis.add_updater(update_axis)
    self.play(z.animate.set_value(-0.35), run_time=0.95)
    axis.clear_updaters()
    self.until(17.5)

    # 16 — A2_profiles. Only the illustrative leading quadratics are drawn.
    caption("These curves share zero height and slope, yet rise at different rates.")
    schematic = floor_formula(
        (r"\text{Schematic}", r"\qquad a", rf"z^{order}"), 2.25, 50, 11.4)
    schematic[0].set_color(GRAY)
    schematic[1].set_color(GOLD)
    schematic[2].set_color(CORAL)
    scales = (normalization, Fraction(1, 1), Fraction(order, 1))

    def profile_point(a, value):
        return self.at(x_scale * value,
                       profile_y + y_scale * float(a) * value ** order)

    def tangent_ends(a, value):
        point = profile_point(a, value)
        slope = order * float(a) * value ** (order - 1)
        direction = np.array([x_scale, y_scale * slope, 0.0])
        direction /= np.linalg.norm(direction)
        half_length = 0.43 + 0.28 * math.exp(-12 * value ** 2)
        return point - half_length * direction, point + half_length * direction

    profiles = VGroup()
    marks = VGroup()
    for k, a in enumerate(scales):
        tone = interpolate_color(ManimColor(GRAY), ManimColor(INK),
                                 k / (len(scales) - 1))
        trace = ParametricFunction(
            lambda t, a=a: profile_point(a, t), t_range=[-1.15, 1.15, 0.025],
            color=tone, stroke_width=2.6, stroke_opacity=0.92,
            use_smoothing=True)
        profiles.add(trace)
        ends = tangent_ends(a, z.get_value())
        tangent = round_line(ends[0], ends[1], GOLD, 3.8)
        marker = Dot(profile_point(a, z.get_value()), radius=0.068,
                     color=GOLD, stroke_width=0)
        marks.add(VGroup(tangent, marker))

    def update_marks(group):
        value = z.get_value()
        for k, a in enumerate(scales):
            tangent, marker = group[k]
            start, end = tangent_ends(a, value)
            tangent.set_points_as_corners([start, end])
            marker.move_to(profile_point(a, value))
            visible = 0 if k and abs(value) < 1e-9 else 1
            tangent.set_stroke(opacity=visible)
            marker.set_fill(opacity=visible)

    def early(t):
        return smooth(min(1, t / 0.4))

    def late(t):
        return smooth(max(0, (t - 0.4) / 0.6))

    self.play(FadeOut(displacement, rate_func=early),
              FadeIn(schematic, rate_func=late),
              axis.animate.shift(self.at(0, profile_y) - self.at(0, axis_y)),
              FadeIn(profiles, rate_func=late), FadeIn(marks, rate_func=late),
              run_time=0.8)
    axis.add_updater(update_axis)
    marks.add_updater(update_marks)
    self.play(z.animate.set_value(0), run_time=0.65)
    self.until(19.65)
    self.play(z.animate.set_value(0.95), run_time=0.7)
    marks.clear_updaters()
    axis.clear_updaters()
    self.remove(z)
    self.play(FadeOut(profiles), FadeOut(marks), FadeOut(axis),
              FadeOut(schematic), FadeOut(current_caption), run_time=0.45)
    current_caption = None
    self.until(20.8)

    # 17 — A2_derivative_head
    headline("The second derivative", "reveals the scale.",
             "scale", GOLD, 64, 0.5, 1.1)
    self.until(22.9)

    # 18 — Preserve the half as its own addressable MathTex part.
    caption("The star names the first nonzero coefficient we want to recover.")
    half_tex = rf"\tfrac{normalization.numerator}{normalization.denominator}"
    assert half_tex == r"\tfrac12"
    derivative = "L" + "'" * order + rf"(E,{central})"
    hidden = floor_formula((r"L^*(E)", r"=", half_tex, derivative),
                           0.25, 68, 9.8)
    hidden[0].set_color(CORAL)
    hidden[2].set_color(GOLD)
    hidden[3].set_color(CORAL)
    half = hidden[2]
    star = hidden[0][1]
    half_glow = glow(half, GOLD, widths=((7, 0.22), (13, 0.09)))
    half_glow.set_z_index(-1)
    star_glow = glow(star, GOLD, widths=((5, 0.14), (10, 0.055)))
    star_glow.set_z_index(-1)
    self.play(LaggedStart(*[FadeIn(part, shift=0.075 * UP) for part in hidden],
                          lag_ratio=0.42), run_time=1.6)
    self.remove(*list(hidden))
    self.add(hidden)
    self.until(25.4)

    # 19 — Two differentiations, one reciprocal factorial.
    caption("Twice differentiating a quadratic doubles its coefficient.")
    half_x = half.get_center()[0] - self.S[0]
    bar_y = half.get_bottom()[1] - self.S[1] - 0.25
    meeting = self.at(half_x, bar_y)
    bars = []
    for k in range(order):
        x = half_x + 0.46 * (k - (order - 1) / 2)
        bars.append(round_line(self.at(x - 0.16, bar_y), self.at(x + 0.16, bar_y),
                               GOLD, 3.5))
    surrounding = (0, 1, 3)
    self.zoom_to(half.get_center(), zoom=2.1, run_time=1.5,
                 added=[*[dim(hidden[k], 0.25) for k in surrounding],
                        FadeIn(half_glow), *[FadeIn(bar) for bar in bars]])
    self.play(*[bar.animate.move_to(meeting) for bar in bars], run_time=0.68)
    self.remove(*bars[1:])
    self.until(27.7)

    # 20 — Restore the full identity, leaving the accent at the star.
    caption("Half the second derivative gives the hidden coefficient.")
    self.pull_back(run_time=1.4,
                   added=[*[dim(hidden[k], 1.0) for k in surrounding],
                          FadeOut(half_glow),
                          FadeOut(bars[0], shift=star.get_center() - meeting,
                                  scale=0.35),
                          FadeIn(star_glow, rate_func=late)])
    self.until(29.8 - 1.0 / config.frame_rate)


# ----------------------------------------------------------------------
# Act 3: Two Ways to Make Two (34 s)
# ----------------------------------------------------------------------
def act_03(self):
    # Section 1.1 supplies the twist parameters and arithmetic ranks.
    records = ((r"E", 1, 2), (r"F_0", -2, 0), (r"F_1", -1, 1))
    colors = (CORAL, OLIVE, BLUE)
    central_input = 1
    ranks = tuple(record[2] for record in records)
    factors = (0, 1, 2, 2)
    counts = tuple(ranks[i] for i in factors)
    assert sum(counts[:2]) == sum(counts[2:])

    # Swap fixed captions between frames so the mathematics stays captioned.
    current_caption = None

    def subtitle(text):
        nonlocal current_caption
        words = Text(text, font="Liberation Sans", font_size=30,
                     slant=ITALIC, color=INK)
        if words.width > 13.0:
            words = Text(text, font="Liberation Sans", font_size=28,
                         slant=ITALIC, color=INK)
        if words.width > 13.0:
            words.stretch_to_fit_width(13.0)
        plate = RoundedRectangle(
            width=words.width + 0.38, height=words.height + 0.26,
            corner_radius=0.12, stroke_width=0,
            fill_color=BG, fill_opacity=0.94,
        )
        replacement = self.fixed(
            VGroup(plate, words).move_to(3.15 * DOWN)
        )
        if current_caption is not None:
            self.remove(current_caption)
        current_caption = replacement
        self.add(current_caption)

    def headline(lines, size, fade, hold, opening=False):
        rows = VGroup(*[
            Text(line, font="Liberation Sans", font_size=size,
                 weight=BOLD, color=INK, disable_ligatures=True)
            for line in lines
        ]).arrange(DOWN, buff=0.26)
        if opening:
            start = lines[0].index("relatives")
            rows[0][start:start + len("relatives")].set_color_by_gradient(
                OLIVE, BLUE
            )
        else:
            start = lines[-1].rindex("two")
            rows[-1][start:start + 3].set_color(GOLD)
        if rows.width > 12.9:
            rows.stretch_to_fit_width(12.9)
        backing = Rectangle(width=14.6, height=8.3, stroke_width=0,
                            fill_color=BG, fill_opacity=0.96)
        title = self.fixed(VGroup(backing, rows.move_to(ORIGIN)))
        self.play(FadeIn(title), run_time=fade)
        self.wait(hold)
        self.play(FadeOut(title), run_time=fade)

    def occupied(index, x, y):
        color = colors[index]
        p = self.at(x, y)
        rim = Circle(radius=0.30, stroke_width=2.5, color=color,
                     fill_color=color, fill_opacity=0.22).move_to(p)
        core = Dot(p, radius=0.083, color=color, stroke_width=0)
        return VGroup(glow(rim, color, widths=((7, 0.09),)), rim, core)

    def power_strokes(index, x, y):
        n = ranks[index]
        strokes = VGroup()
        for j in range(n):
            dx = (j - (n - 1) / 2) * 0.19
            strokes.add(Line(
                self.at(x + dx, y - 0.19), self.at(x + dx, y + 0.19),
                color=colors[index], stroke_width=5.4,
            ))
        return strokes

    # 21. The two relatives enter before any notation.
    headline(("Two relatives can help us", "read the hidden number."),
             66, 0.7, 1.5, opening=True)
    self.until(4.9)

    # 22. Keep the twist parameter and the rank in separate visual columns.
    data_parts = []
    for i, (name, twist, rank) in enumerate(records):
        data_parts.append((r"\qquad " if i else "") + name)
        parameter = rf"d={twist},\ " if i else ""
        data_parts.append(r"\; (" + parameter + rf"\text{{rank }}{rank})")
    data = MathTex(*data_parts, font_size=43, color=INK)
    rows = []
    emblems = []
    ticks = []
    for i, y in enumerate((1.55, 0.35, -0.85)):
        name, detail = data[2 * i], data[2 * i + 1]
        name.set_color(colors[i]).move_to(self.at(-2.90, y), aligned_edge=LEFT)
        detail.move_to(self.at(-1.51, y), aligned_edge=LEFT)
        detail[1:-1].set_color(colors[i])
        if i:
            # The comma and the equality remain warm white.
            detail[1].set_color(OLIVE)
            detail[2].set_color(INK)
            detail[5].set_color(INK)
            detail[6:].shift(0.50 * RIGHT)
        detail[-2:].shift(0.10 * RIGHT)
        emblem = occupied(i, -4.5, y)
        emblems.append(emblem)
        ticks.append(power_strokes(i, -3.86, y))
        rows.append(VGroup(emblem, name, detail))
    subtitle("A quadratic twist is a related curve whose arithmetic can change.")
    self.play(
        LaggedStart(*[FadeIn(row, shift=0.10 * UP) for row in rows],
                    lag_ratio=0.48),
        run_time=2.4,
    )
    self.until(8.1)

    # 23. Rank zero has an occupied emblem and no vanishing stroke.
    visible_ticks = [tick for tick in ticks if len(tick)]
    subtitle("The preprint gives these ranks. Its cited theorem gives matching vanishing orders.")
    self.play(
        LaggedStart(*[Create(line) for tick in visible_ticks for line in tick],
                    lag_ratio=0.23),
        run_time=0.9,
    )
    self.until(10.1)
    self.play(*[FadeOut(row) for row in rows],
              *[FadeOut(line) for tick in visible_ticks for line in tick],
              run_time=0.5)
    self.until(10.6)

    # 24. These are magnitudes of normalized leading powers, not L-values.
    scale = 1.35
    offsets = (-3.45, 0.0, 3.45)
    radial_steps, angular_steps = 18, 48
    radii = np.linspace(0, 1, radial_steps + 1)
    angles = np.linspace(0, TAU, angular_steps + 1)

    def height(k, rho):
        return 1 if k == 0 else rho ** k

    def surface_point(i, rho, angle):
        return self.at(
            offsets[i] + scale * rho * math.cos(angle),
            scale * rho * math.sin(angle),
            scale * height(ranks[i], rho),
        )

    def contour(i, rho, color, width, opacity, floor=False):
        z = 0 if floor else scale * height(ranks[i], rho)
        return Circle(
            radius=scale * rho, color=color, stroke_width=width,
            stroke_opacity=opacity, fill_opacity=0,
        ).move_to(self.at(offsets[i], 0, z))

    def model(i):
        color = colors[i]
        # Sample all 18 by 48 intervals. Each shaded drawing patch joins
        # three radial by four angular cells, retaining their sampled edges.
        grid = np.array([[surface_point(i, r, a) for a in angles]
                         for r in radii])
        surface = Surface(
            lambda u, v: surface_point(i, u, v),
            u_range=(0, 1), v_range=(0, TAU),
            resolution=(radial_steps // 3, angular_steps // 4),
            checkerboard_colors=False, fill_color=color,
            fill_opacity=0.54, stroke_color=color,
            stroke_width=0.32, stroke_opacity=0.34,
        )
        for face in surface:
            a, b = 3 * face.u_index, 4 * face.v_index
            boundary = np.vstack((
                grid[a:a + 4, b],
                grid[a + 3, b + 1:b + 5],
                grid[a:a + 3, b + 4][::-1],
                grid[a, b:b + 4][::-1],
            ))
            face.set_points_as_corners(boundary)
            face.set_fill(color, opacity=0.43 + 0.18 * (a + 3) / radial_steps)
        base = contour(i, 1, GRAY, 1.25, 0.48, floor=True)
        base.set_shade_in_3d(True)
        guides = VGroup(base)
        if ranks[i] == 0:
            guides.add(DashedLine(
                self.at(offsets[i], 0, 0), surface_point(i, 0, 0),
                dash_length=0.085, dashed_ratio=0.46,
                color=GRAY, stroke_width=1.5, stroke_opacity=0.64,
            ))
            guides.add(contour(i, 1 / 12, GRAY, 1.2, 0.65, floor=True))
        mesh = VGroup()
        for j in range(0, angular_steps, 4):
            meridian = VMobject(color=color, stroke_width=0.95,
                                stroke_opacity=0.49)
            meridian.set_points_as_corners(grid[1:, j])
            mesh.add(meridian)
        for j in (3, 6, 9, 12, 15, 18):
            mesh.add(contour(i, radii[j], color,
                             2.15 if j == radial_steps else 1.05,
                             0.96 if j == radial_steps else 0.62))
        return surface, guides, mesh

    models = [model(i) for i in range(len(records))]
    power_parts = [r"\text{Leading powers (schematic)}"]
    for k in ranks:
        power = str(height(k, 0)) if k == 0 else r"|z|" + (f"^{k}" if k > 1 else "")
        power_parts.append(r"\qquad " + power)
    powers = MathTex(*power_parts, font_size=37, color=INK)
    for part, color in zip(powers[1:], colors):
        part.set_color(color)
    if powers.width > 12.2:
        powers.scale_to_fit_width(12.2)
    card_plate = RoundedRectangle(
        width=powers.width + 0.52, height=powers.height + 0.32,
        corner_radius=0.14, stroke_color=GRAY, stroke_width=1,
        stroke_opacity=0.65, fill_color=BG, fill_opacity=1,
    )
    card = self.fixed(VGroup(card_plate, powers).move_to(3.04 * UP))

    sweep_duration = 4.1
    contraction_duration = 3.2
    half_sweep = 4 * sweep_duration / 2
    theta_start, theta_end = -90 - half_sweep, -90 + half_sweep
    focus = self.at(0, 0, 0.55)
    unit_ring = Circle(radius=1).get_points().copy()
    probes = VGroup()
    for i, color in enumerate(colors):
        center = self.at(offsets[i], 0, scale * height(ranks[i], 1))
        ring = contour(i, 1, color, 3.1, 1)
        halo = contour(i, 1, color, 9, 0.17)
        point = surface_point(i, 1, theta_start * DEGREES)
        light = Dot(point, radius=0.16, color=color, fill_opacity=0.27,
                    stroke_width=0)
        core = Dot(point, radius=0.075, color=INK, stroke_color=color,
                   stroke_width=2.2)
        marker = VGroup(light, core)
        marker.rotate(62 * DEGREES, axis=RIGHT, about_point=point)
        probes.add(VGroup(halo, ring, marker))

    def contract(group, alpha):
        elapsed = alpha * sweep_duration
        rho = 1 - smooth(min(1, elapsed / contraction_duration))
        angle = (theta_start + (theta_end - theta_start) * alpha) * DEGREES
        for i, probe in enumerate(group):
            k = ranks[i]
            center = self.at(offsets[i], 0, scale * height(k, rho))
            if rho > 0:
                points = unit_ring * (scale * rho) + center
                probe[0].set_points(points)
                probe[1].set_points(points)
                probe[0].set_stroke(opacity=0.17)
                probe[1].set_stroke(opacity=1)
            else:
                # Do not draw a degenerate circle at the limiting radius.
                probe[0].set_stroke(opacity=0)
                probe[1].set_stroke(opacity=0)
            probe[2].move_to(surface_point(i, rho, angle))

    reveals = []
    for surface, guides, mesh in models:
        reveals.append(LaggedStart(
            FadeIn(guides), FadeIn(surface), FadeIn(mesh), lag_ratio=0.27
        ))
    subtitle("These models show vanishing orders with the unknown scales removed.")
    self.cam(
        center=focus, phi=62, theta=theta_start, zoom=1, run_time=2,
        added=[
            LaggedStart(*reveals, lag_ratio=0.15),
            FadeIn(probes, rate_func=squish_rate_func(smooth, 0.63, 1)),
            FadeIn(card, rate_func=squish_rate_func(smooth, 0.04, 0.31)),
        ],
    )
    self.until(12.6)

    # 25. The last 0.9 seconds retain all three computed center points.
    subtitle("The bowl falls quadratically, the disk stays level, and the cone falls linearly.")
    self.cam(
        center=focus, phi=62, theta=theta_end, zoom=1,
        run_time=sweep_duration, rate_func=linear,
        added=[
            UpdateFromAlphaFunc(probes, contract, rate_func=linear),
        ],
    )
    self.until(16.7)

    # 26. A floor emblem retains the nonzero contribution without a scale.
    olive = occupied(1, 1.7, -0.75)
    subtitle("The rank-zero relative contributes a nonzero central value.")
    self.cam(
        center=self.at(), phi=0, theta=-90, zoom=1, run_time=1.6,
        added=[
            *[FadeOut(item) for model_parts in models for item in model_parts],
            FadeOut(probes), FadeOut(card),
            FadeIn(olive, rate_func=squish_rate_func(smooth, 0.52, 1)),
        ],
    )
    self.until(18.3)

    def coefficient(index):
        name, _, order = records[index]
        assert math.factorial(order) == 1
        primes = "'" * order
        equation = MathTex(
            rf"L^*({name})", r"=", rf"L{primes}({name},{central_input})",
            font_size=62, color=INK,
        ).move_to(self.at(0, 0.3))
        equation[0].set_color(colors[index])
        equation[2].set_color(colors[index])
        return equation

    # 27. The constant term is already the leading coefficient.
    zero = coefficient(1)
    value_x = zero[2].get_center()[0] - self.S[0]
    olive_target = self.at(value_x, -0.75)
    pulse = Circle(radius=0.30, color=OLIVE, stroke_width=3,
                   fill_opacity=0).move_to(olive_target)
    subtitle("Here the central value already gives the coefficient.")
    self.play(
        FadeIn(zero, shift=0.12 * UP),
        olive.animate(rate_func=squish_rate_func(smooth, 0, 0.48)).move_to(olive_target),
        Succession(Wait(0.72), ShowPassingFlash(
            pulse, time_width=0.78, run_time=0.78
        )),
        run_time=1.5,
    )
    self.until(21.0)

    # 28. Align the stars and the equality, then insert the signed derivative.
    one = coefficient(2)
    one.shift(zero[1].get_center() - one[1].get_center())
    one[0].shift(zero[0][1].get_center() - one[0][1].get_center())
    prime = one[2][1]
    remaining = VGroup(one[2][0], *one[2][2:])
    slope_tick = power_strokes(2, one[2].get_center()[0] - self.S[0], -0.75)
    subtitle("For the rank-one relative, the slope at the center gives the coefficient.")
    self.play(
        Transform(zero[0], one[0]),
        Transform(zero[2], remaining),
        FadeIn(prime, shift=0.08 * UP),
        FadeOut(olive), Create(slope_tick),
        run_time=1.1,
    )
    self.until(23.2)
    self.play(FadeOut(zero), FadeOut(prime), FadeOut(slope_tick),
              FadeOut(current_caption), run_time=0.5)
    current_caption = None
    self.until(23.7)

    # 29. The comparison begins with a clean overhead headline.
    headline(("There are two ways", "to make two."), 70, 0.6, 1.3)
    self.until(26.2)

    # 30. The names refer to two products. No equality of surfaces is asserted.
    pairs = MathTex(
        records[0][0], r"\times", records[1][0],
        r"\qquad " + records[2][0], r"{}^" + str(factors.count(2)),
        font_size=56, color=INK,
    )
    for j, color in ((0, CORAL), (2, OLIVE), (3, BLUE), (4, BLUE)):
        pairs[j].set_color(color)
    pairs[4].set_x(pairs[3][0].get_right()[0] + 0.04 + pairs[4].width / 2)
    VGroup(*pairs[:3]).move_to(self.at(-2.75, 0.9))
    VGroup(pairs[3], pairs[4]).move_to(self.at(2.75, 0.9))
    positions = (-3.45, -2.05, 2.05, 3.45)
    badges = [occupied(i, x, -0.75) for i, x in zip(factors, positions)]
    marks = [power_strokes(i, x, -1.36) for i, x in zip(factors, positions)]
    # The final blue factor is an independent, identical copy.
    badges[3] = badges[2].copy().shift((positions[3] - positions[2]) * RIGHT)
    marks[3] = marks[2].copy().shift((positions[3] - positions[2]) * RIGHT)
    vacancy = Circle(radius=0.30, color=BLUE, stroke_width=1.6,
                     stroke_opacity=0.31).move_to(self.at(positions[3], -0.75))
    first_factors = []
    for j in range(3):
        first_factors.append(FadeIn(badges[j]))
        if len(marks[j]):
            first_factors.append(FadeIn(marks[j]))
    subtitle("The preprint compares two abelian surfaces assembled from these curves.")
    self.play(
        LaggedStart(*[FadeIn(pairs[j]) for j in range(4)], lag_ratio=0.14),
        LaggedStart(*first_factors, FadeIn(vacancy), lag_ratio=0.11),
        run_time=1.1,
    )
    self.until(28.1)
    self.play(
        FadeOut(vacancy), FadeIn(badges[3]), FadeIn(marks[3]),
        FadeIn(pairs[4], shift=0.09 * UP), run_time=0.6,
    )
    self.until(29.3)

    # 31. Orders add under multiplication. The equality concerns counts alone.
    balance = MathTex(
        str(counts[0]), r"+", str(counts[1]), r"=",
        str(counts[2]), r"+", str(counts[3]),
        font_size=70, color=INK,
    )
    columns = (positions[0], -2.75, positions[1], 0,
               positions[2], 2.75, positions[3])
    for part, x in zip(balance, columns):
        part.move_to(self.at(x, 0.65))
    numeral_indices = (0, 2, 4, 6)
    for j, i in enumerate(factors):
        balance[numeral_indices[j]].set_color(colors[i])
    balance[3].set_color(GOLD).set_opacity(0.25)

    # Clear every product glyph before introducing any arithmetic glyph.
    # All timing windows share the original 1.3-second transition.
    departures = [
        FadeOut(part, shift=0.14 * UP,
                rate_func=squish_rate_func(smooth, 0.0, 0.28))
        for part in pairs
    ]
    arrivals = []
    for j, term in enumerate(numeral_indices):
        start = 0.32 + 0.06 * j
        finish = 0.82 + 0.06 * j
        arrivals.append(FadeIn(
            balance[term],
            shift=balance[term].get_center() - badges[j].get_center(),
            scale=0.62,
            rate_func=squish_rate_func(smooth, start, finish),
        ))
    operators = [
        FadeIn(balance[j], rate_func=squish_rate_func(smooth, 0.48, 0.84))
        for j in (1, 3, 5)
    ]
    subtitle("Multiplication adds vanishing powers. Both products lose exactly two.")
    self.play(
        *departures, *arrivals, *operators,
        run_time=1.3,
    )
    left_strokes = [line for group in marks[:2] for line in group]
    right_strokes = [line for group in marks[2:] for line in group]
    assert len(left_strokes) == len(right_strokes) == sum(counts[:2])
    alignments = []
    for center_x, group in ((-2.75, left_strokes), (2.75, right_strokes)):
        for j, line in enumerate(group):
            x = center_x + (j - (len(group) - 1) / 2) * 0.32
            alignments.append(line.animate.move_to(self.at(x, -1.48)))
    equality_glow = glow(balance[3], GOLD, widths=((5, 0.18), (10, 0.08)))
    self.play(
        *alignments,
        FadeIn(equality_glow), balance[3].animate.set_opacity(1),
        run_time=1,
    )
    self.until(32.8 - 1 / config.frame_rate)


# ----------------------------------------------------------------------
# Act 4: The Square That Unlocks the Fraction (30 s)
# ----------------------------------------------------------------------
def act_04(self):
    # Section 1.1 supplies the ranks. The invoked rank theorem supplies
    # their interpretation as orders of vanishing at the central input.
    central = 1
    twists = (("E", 1, 2), ("F_0", -2, 0), ("F_1", -1, 1))
    r_e, r_0, r_1 = (entry[2] for entry in twists)
    above_order = r_e + r_0
    below_order = r_1 + r_1
    copies = below_order // r_1
    floor_center = self.at(0, 0.4)
    lower_third = None

    def fit(mob, width, height=None):
        factor = min(1.0, width / mob.width)
        if height is not None:
            factor = min(factor, height / mob.height)
        return mob.scale(factor)

    def headline(lines, accents, entrance, hold_until, exit_time):
        rows = VGroup()
        for line in lines:
            colors = {word: color for word, color in accents.items() if word in line}
            row = Text(
                line, font="Liberation Sans Narrow", font_size=68,
                weight=BOLD, color=INK, t2c=colors,
            )
            rows.add(row)
        rows.arrange(DOWN, buff=0.23).move_to(ORIGIN)
        fit(rows, 12.65)
        plate = Rectangle(
            width=14.8, height=8.5, stroke_width=0,
            fill_color=BG, fill_opacity=0.96,
        )
        display = self.fixed(VGroup(plate, rows).set_z_index(30))
        self.play(FadeIn(display), run_time=entrance)
        self.until(hold_until)
        self.play(FadeOut(display), run_time=exit_time)

    def caption(words):
        # Replace the fixed caption in a single cut so the full camera
        # move and each specified reading hold retain their entire budget.
        nonlocal lower_third
        if lower_third is not None:
            self.remove(lower_third)
        text = Text(
            words, font="Liberation Sans Narrow", font_size=30,
            slant=ITALIC, color=INK,
        )
        if text.width > 13.05:
            text = Text(
                words, font="Liberation Sans Narrow", font_size=28,
                slant=ITALIC, color=INK,
            )
        fit(text, 13.05)
        plate = Rectangle(
            width=text.width + 0.36, height=text.height + 0.28,
            stroke_width=0, fill_color=BG, fill_opacity=0.96,
        )
        lower_third = self.fixed(
            VGroup(plate, text).move_to(3.15 * DOWN).set_z_index(20)
        )
        self.add(lower_third)
        return lower_third

    def fraction_rows(fraction):
        # The longest glyph is the fraction rule. Measure the two rows
        # without splitting a balanced LaTeX fraction into invalid strings.
        glyphs = fraction.family_members_with_points()
        rule = max(glyphs, key=lambda glyph: glyph.width)
        middle = rule.get_y()
        top = VGroup(*[
            glyph for glyph in glyphs
            if glyph is not rule and glyph.get_y() > middle
        ])
        bottom = VGroup(*[
            glyph for glyph in glyphs
            if glyph is not rule and glyph.get_y() <= middle
        ])
        return rule, top, bottom

    def occupied(point, color, radius=0.085):
        return VGroup(
            Circle(radius=radius, color=color, stroke_width=2.2),
            Dot(radius=radius * 0.52, color=color),
        ).move_to(point)

    def strokes(count, point, color):
        group = VGroup()
        for index in range(count):
            center = point + RIGHT * (index - (count - 1) / 2) * 0.145
            group.add(Line(
                center + 0.084 * DOWN + 0.025 * LEFT,
                center + 0.084 * UP + 0.025 * RIGHT,
                color=color, stroke_width=3.5,
            ))
        return group

    def registered_change(before, after, old_bar, new_bar):
        # Move both complete typesettings along the same bar trajectory.
        # A match cut keeps precisely one opaque version on every frame.
        # Parentheses, inputs and exponents stay attached to their bases.
        delta = new_bar.get_center() - old_bar.get_center()
        start = before.get_center().copy()
        finish = after.get_center().copy()
        after.shift(-delta).set_opacity(0)
        layouts = VGroup(before, after)
        self.add(layouts)

        def update(pair, alpha):
            progress = smooth(alpha)
            pair[0].move_to(start + progress * delta)
            pair[1].move_to(finish - (1 - progress) * delta)
            pair[0].set_opacity(1 if alpha < 0.5 else 0)
            pair[1].set_opacity(0 if alpha < 0.5 else 1)

        return UpdateFromAlphaFunc(layouts, update, rate_func=linear)

    # b32 — Headline before the quotient.
    headline(
        ("Two simple zeros balance", "one double zero."),
        {"simple zeros": BLUE, "double zero": CORAL},
        0.6, 3.8, 0.6,
    )
    self.until(4.4)

    # b33 — Measure the complete quotation once. The original first
    # fraction contributes its rule and layout, with no duplicate ink.
    A4_euler_quotient = MathTex(
        r"U(s)", r"=",
        r"\frac{L(E,s)L(F_0,s)}{L(F_1,s)^2}",
        r"=", r"\frac{L(E\times F_0,s)}{L(F_1^2,s)}",
        font_size=56, color=INK,
    )
    fit(A4_euler_quotient, 12.5).move_to(floor_center)
    A4_euler_quotient[0].set_color(GOLD)
    rule, top_layout, bottom_layout = fraction_rows(A4_euler_quotient[2])
    rule.set_color(INK)
    bar_center = rule.get_center().copy()
    bar_x = bar_center[0] - self.S[0]

    A4_numerator = MathTex(
        r"L(E,s)", r"L(F_0,s)", font_size=56, color=INK,
    )
    A4_numerator.scale_to_fit_width(top_layout.width).move_to(top_layout)
    A4_numerator[0].set_color(CORAL)
    A4_numerator[1].set_color(OLIVE)

    A4_denominator_square = MathTex(
        r"L(F_1,s)", r"{}^2", font_size=56, color=BLUE,
    )
    base_layout = VGroup(*bottom_layout[:-1])
    A4_denominator_square[0].scale_to_fit_width(base_layout.width).move_to(base_layout)
    A4_denominator_square[1].scale_to_fit_height(bottom_layout[-1].height)
    A4_denominator_square[1].move_to(bottom_layout[-1])
    base, exponent = A4_denominator_square[0], A4_denominator_square[1]
    square_center = exponent.get_center().copy()

    surface_rule, surface_top, surface_bottom = fraction_rows(A4_euler_quotient[4])
    surface_rule.set_color(INK)
    surface_top[2].set_color(CORAL)
    surface_top[4:6].set_color(OLIVE)
    surface_top[-2].set_color(GOLD)
    surface_bottom[2:5].set_color(BLUE)
    surface_bottom[-2].set_color(GOLD)
    prefix = VGroup(A4_euler_quotient[0], A4_euler_quotient[1])
    surfaces = VGroup(A4_euler_quotient[3], A4_euler_quotient[4])
    quotation = VGroup(prefix, rule, A4_numerator, A4_denominator_square, surfaces)
    preview = quotation.copy()
    caption("This fraction compares two products that vanish at the same center.")
    self.play(
        LaggedStart(
            FadeIn(preview[0], shift=0.10 * RIGHT),
            FadeIn(preview[1]),
            FadeIn(preview[2], shift=0.12 * DOWN),
            FadeIn(preview[3], shift=0.12 * UP),
            FadeIn(preview[4], shift=0.12 * LEFT),
            lag_ratio=0.24,
        ),
        run_time=1.7,
    )
    self.add(preview)
    self.until(6.8)

    # b34 — The rail represents input displacement only. Its two halves
    # leave a genuine hole around the central input.
    track_y = -1.8
    hole_radius = 0.095
    origin = self.at(bar_x + (central - central), track_y)
    rail = VGroup(
        Line(self.at(bar_x - 1.8, track_y), self.at(bar_x - hole_radius, track_y),
             color=GRAY, stroke_width=1.65, stroke_opacity=0.78),
        Line(self.at(bar_x + hole_radius, track_y), self.at(bar_x + 1.8, track_y),
             color=GRAY, stroke_width=1.65, stroke_opacity=0.78),
    )
    hole = Circle(
        radius=hole_radius, stroke_color=GOLD, stroke_width=2.5,
        fill_opacity=0,
    ).move_to(origin)
    A4_track = VGroup(rail, hole)
    probe_radius = 0.067
    probe = Dot(self.at(bar_x + 0.17, track_y), radius=probe_radius, color=GOLD)
    filled_center = Dot(origin, radius=hole_radius * 0.79, color=GOLD)
    mark_x = A4_numerator[0].get_x() - self.S[0]
    upper_y = A4_numerator.get_top()[1] - self.S[1] + 0.22
    lower_y = A4_denominator_square.get_bottom()[1] - self.S[1] - 0.22
    coral_marks = strokes(above_order, self.at(mark_x, upper_y), CORAL)
    olive_mark = occupied(
        self.at(A4_numerator[1].get_x() - self.S[0], upper_y), OLIVE,
    )
    blue_marks = strokes(below_order, self.at(mark_x, lower_y), BLUE)
    A4_power_marks = VGroup(coral_marks, olive_mark, blue_marks)
    closing_marks = A4_power_marks.copy()
    for i in (0, 2):
        closing_marks[i].scale(1.65)
    small_marks = closing_marks.copy()
    for i in (0, 2):
        small_marks[i].scale(0.31)
    temporary_track = A4_track.copy()
    caption("At the center, direct division gives no answer.")
    self.add(closing_marks)
    self.play(
        FadeIn(temporary_track),
        Transform(closing_marks, small_marks),
        dim(preview[2][0], 0.25), dim(preview[3], 0.25),
        dim(preview[4], 0.32),
        run_time=0.55,
    )
    self.until(8.45)
    self.play(
        FadeOut(preview), FadeOut(temporary_track), FadeOut(closing_marks),
        FadeOut(lower_third), run_time=0.45,
    )
    lower_third = None
    self.until(8.9)

    # b35 — Change the strategy before returning to notation.
    headline(
        ("Step away from", "the center first."),
        {"away": GOLD}, 0.5, 10.5, 0.5,
    )
    self.until(11.0)

    # b36 — Only the input probe moves away from the center.
    caption("Above, one factor supplies both powers. Its partner stays nonzero.")
    self.play(FadeIn(quotation), FadeIn(A4_track), run_time=0.75)
    active_marks = A4_power_marks.copy()
    self.add(probe)
    self.play(
        probe.animate.move_to(self.at(bar_x + 0.85, track_y)),
        LaggedStart(
            FadeIn(active_marks[0], shift=0.08 * UP),
            FadeIn(active_marks[1], scale=0.5),
            FadeIn(active_marks[2], shift=0.08 * DOWN),
            lag_ratio=0.16,
        ), run_time=0.65,
    )
    self.add(active_marks)
    self.until(13.0)
    self.play(dim(active_marks, 0.52), run_time=0.4)
    self.until(13.4)

    # b37 — Isolate the exponent of the first denominator in world space.
    # A detached copy of the context keeps the saved layout pristine.
    context = VGroup(
        prefix, rule, A4_numerator, base, surfaces, A4_track, probe, active_marks,
    ).copy()
    self.remove(quotation, A4_track, probe, active_marks)
    A4_square_glow = glow(
        exponent, BLUE, widths=((6, 0.26), (12, 0.10)),
    ).set_z_index(-1)
    self.add(context, exponent)
    caption("Using the same simple zero twice supplies both powers.")
    self.zoom_to(
        A4_denominator_square[1], zoom=3.0, run_time=4.7,
        added=[
            dim(context, 0.18),
            FadeIn(A4_square_glow, rate_func=squish_rate_func(smooth, 0.10, 0.82)),
        ],
    )
    self.until(18.1)

    # b38 — Locked close-up for the entire reading beat.
    caption("Two simple zeros balance one double zero.")
    self.until(19.6)

    # b39 — The isolated equality concerns powers of z alone. The two
    # occupied blue emblems retain the two nonvanishing analytic factors.
    caption("Each copy contributes one displacement factor. Together they supply a square.")
    A4_unfold = VGroup(*[base.copy() for _ in range(copies)])
    A4_unfold.arrange(RIGHT, buff=0.29)
    fit(A4_unfold, 3.5, 0.58).move_to(square_center)
    A4_repeated_power = MathTex(
        r"z", r"\cdot", r"z", r"=", r"z^2",
        font_size=56, color=INK,
    )
    A4_repeated_power[0].set_color(BLUE)
    A4_repeated_power[2].set_color(BLUE)
    A4_repeated_power[4].set_color(GOLD)
    fit(A4_repeated_power, 3.55, 0.58).move_to(square_center)
    residuals = VGroup(*[
        occupied(factor.get_center() + 0.52 * UP, BLUE, radius=0.057)
        for factor in A4_unfold
    ])
    seed = exponent.copy()
    self.remove(exponent)
    self.add(seed)
    self.play(
        FadeOut(context, rate_func=squish_rate_func(smooth, 0, 0.53)),
        FadeOut(A4_square_glow, rate_func=squish_rate_func(smooth, 0, 0.53)),
        ReplacementTransform(seed, A4_unfold,
                             rate_func=squish_rate_func(smooth, 0, 0.82)),
        run_time=0.6,
    )
    starts = [factor.get_center().copy() for factor in A4_unfold]
    self.play(
        FadeOut(A4_unfold, rate_func=squish_rate_func(smooth, 0, 0.43)),
        *[
            FadeIn(residuals[i], target_position=starts[i], scale=0.5,
                   rate_func=squish_rate_func(smooth, 0.03, 0.65))
            for i in range(copies)
        ],
        *[
            FadeIn(A4_repeated_power[2 * i], target_position=starts[i], scale=0.65,
                   rate_func=squish_rate_func(smooth, 0.17, 0.85))
            for i in range(copies)
        ],
        FadeIn(A4_repeated_power[1], rate_func=squish_rate_func(smooth, 0.43, 0.78)),
        FadeIn(A4_repeated_power[3], rate_func=squish_rate_func(smooth, 0.53, 0.92)),
        FadeIn(A4_repeated_power[4], rate_func=squish_rate_func(smooth, 0.57, 1)),
        run_time=0.6,
    )
    micro = VGroup(A4_repeated_power, residuals)
    self.add(micro)
    self.until(21.4)

    # b40 — Reassemble during the first 0.65 seconds of the pullback.
    caption("The same quadratic power now appears above and below.")
    rest = VGroup(prefix, rule, A4_numerator, surfaces)
    track_and_probe = VGroup(A4_track, probe)
    fold_end = 0.65 / 1.6
    self.pull_back(
        run_time=1.6,
        added=[
            FadeOut(micro, target_position=square_center, scale=0.12,
                    rate_func=squish_rate_func(smooth, 0, fold_end)),
            FadeIn(A4_denominator_square, target_position=square_center, scale=0.16,
                   rate_func=squish_rate_func(smooth, 0.10, fold_end)),
            FadeIn(rest, rate_func=squish_rate_func(smooth, 0.21, 0.80)),
            FadeIn(track_and_probe, rate_func=squish_rate_func(smooth, 0.22, 0.77)),
            FadeIn(A4_power_marks, rate_func=squish_rate_func(smooth, 0.32, 0.88)),
        ],
    )
    self.remove(track_and_probe)
    self.add(A4_track, probe)
    self.until(23.0)

    # b41 — Exact local identities, with holomorphic residuals nonzero
    # at zero: L(E,1+z)=z^2 A_E(z), L(F_0,1+z)=A_0(z),
    # L(F_1,1+z)=z A_1(z). The bar is the common registration point.
    A4_factored_quotient = MathTex(
        r"U(1+z)", r"=",
        r"\frac{z^2 A_E(z)\,A_0(z)}{z^2 A_1(z)^2}",
        r"\qquad z\ne0", font_size=56, color=INK,
    )
    A4_reduced_quotient = MathTex(
        r"U(1+z)", r"=",
        r"\frac{A_E(z)\,A_0(z)}{A_1(z)^2}",
        r"\qquad z\ne0", font_size=56, color=INK,
    )

    def local_parts(formula, with_powers):
        fit(formula, 11.5).move_to(floor_center)
        local_rule, top, bottom = fraction_rows(formula[2])
        formula.shift(bar_center - local_rule.get_center())
        formula[0].set_color(GOLD)
        formula[3].set_color(GOLD)
        local_rule.set_color(INK)
        offset = 2 if with_powers else 0
        red = VGroup(*top[offset:offset + 5]).set_color(CORAL)
        green = VGroup(*top[offset + 5:]).set_color(OLIVE)
        blue = VGroup(*bottom[offset:]).set_color(BLUE)
        powers = VGroup()
        if with_powers:
            upper_power = VGroup(*top[:offset]).set_color(CORAL)
            lower_power = VGroup(*bottom[:offset]).set_color(BLUE)
            lower_power.set_x(upper_power.get_x())
            blue.set_x(VGroup(red, green).get_x())
            powers.add(upper_power, lower_power)
        start = VGroup(formula[0], formula[1])
        pieces = VGroup(start, local_rule, red, green, blue)
        return pieces, powers, formula[3]

    factored, common_powers, condition = local_parts(A4_factored_quotient, True)
    reduced, _, reduced_condition = local_parts(A4_reduced_quotient, False)
    # Keep the comparison, rule and punctured-neighborhood condition
    # stationary while the residuals move into the vacated space.
    full_width = max(rule.width, factored[1].width, reduced[1].width)
    for parts in (factored, reduced):
        parts[1].stretch_to_fit_width(full_width).move_to(bar_center)
        parts[0].next_to(parts[1], LEFT, buff=0.25)
        parts[0].shift(UP * (bar_center[1] - parts[0][1].get_y()))
    condition.set_x(2 * self.S[0] - factored[0].get_left()[0] - condition.width / 2)
    condition.set_y(bar_center[1])
    reduced_condition.move_to(condition)
    caption("Nearby, each function splits into its vanishing power and a nonzero remainder.")

    # Guide the matching tallies into the common column. Both rows and
    # the entire input change together at the stationary fraction rule.
    self.remove(rest, A4_denominator_square, A4_power_marks)
    previous = VGroup(prefix, rule, A4_numerator, A4_denominator_square)
    following = VGroup(factored, common_powers)
    change = registered_change(previous, following, rule, factored[1])
    self.add(condition, coral_marks, blue_marks, olive_mark)
    self.play(
        change,
        *[
            marks.animate(rate_func=squish_rate_func(smooth, 0, 0.50))
            .set_x(power.get_x())
            for marks, power in zip((coral_marks, blue_marks), common_powers)
        ],
        FadeOut(olive_mark, scale=0.45,
                rate_func=squish_rate_func(smooth, 0.22, 0.50)),
        run_time=1.3,
    )
    self.remove(change.mobject, coral_marks, blue_marks)
    self.add(factored, common_powers)
    self.until(24.9)

    # b42 — Ordinary cancellation is restricted to nonzero displacement.
    # Withdraw the two quadratic groups together, preserving A_1(z)^2.
    caption("Cancel away from the center. The remaining denominator stays nonzero nearby.")
    self.remove(factored, common_powers)
    self.add(*factored, *common_powers)
    self.play(
        FadeOut(common_powers[0], shift=0.12 * LEFT, scale=0.45,
                rate_func=squish_rate_func(smooth, 0, 0.67)),
        FadeOut(common_powers[1], shift=0.12 * LEFT, scale=0.45,
                rate_func=squish_rate_func(smooth, 0, 0.67)),
        *[
            ReplacementTransform(
                factored[i], reduced[i],
                rate_func=squish_rate_func(smooth, 0.30, 1),
            )
            for i in (2, 3, 4)
        ],
        run_time=0.75,
    )
    # The unchanged prefix and bar stay registered throughout cancellation.
    self.remove(factored[0], factored[1], reduced[2], reduced[3], reduced[4])
    self.add(reduced)
    self.play(probe.animate.move_to(self.at(bar_x + 0.40, track_y)), run_time=0.35)
    self.until(26.6)

    # b43 — Only the reduced expression is continued to the center.
    # A_E(0), A_0(0), A_1(0) are the three leading coefficients.
    A4_surviving_ratio = MathTex(
        r"U(1)", r"=", r"\frac{L^*(E)\,L^*(F_0)}{L^*(F_1)^2}",
        font_size=62, color=INK,
    )
    fit(A4_surviving_ratio, 10.2).move_to(floor_center)
    A4_surviving_ratio[0].set_color(GOLD)
    final_rule, final_top, final_bottom = fraction_rows(A4_surviving_ratio[2])
    final_rule.set_color(INK)
    final_red = VGroup(*final_top[:5]).set_color(CORAL)
    final_olive = VGroup(*final_top[5:]).set_color(OLIVE)
    final_bottom.set_color(BLUE)
    final_core = VGroup(
        VGroup(A4_surviving_ratio[0], A4_surviving_ratio[1]),
        final_rule, final_red, final_olive, final_bottom,
    )
    final_glow = glow(
        A4_surviving_ratio[0], GOLD, widths=((5, 0.18), (10, 0.07)),
    ).set_z_index(-1)
    caption("The limit is finite and nonzero. The leading coefficients remain.")

    # Keep the punctured formula intact throughout the approach. Taper
    # the moving dot as it reaches the hollow center.
    self.play(
        probe.animate(rate_func=rate_functions.ease_in_cubic)
        .scale(0.35).move_to(origin),
        run_time=0.65,
    )

    # On the arrival frame exchange the probe, condition and residuals
    # together. The complete starred ratio starts on the old rule.
    offset = reduced[1].get_center() - final_rule.get_center()
    result = VGroup(final_glow, final_core).shift(offset)
    self.remove(probe, condition, reduced)
    self.add(filled_center, result)

    # Settle before the last frame of the move to absorb frame rounding.
    # The kit holds the stationary result through 28.8 seconds.
    self.play(
        result.animate(rate_func=squish_rate_func(smooth, 0, 0.85)).shift(-offset),
        run_time=0.45,
    )
    self.until(28.6)


# ----------------------------------------------------------------------
# Act 5: What the Surviving Number Means (36 s)
# ----------------------------------------------------------------------
def act_05(self):
    # The supplied curve, twists, ranks and good prime from section 1.1.
    cubic = (1, 1, -2, 0)
    curves = ((r"E", 1, 2), (r"F_0", -2, 0), (r"F_1", -1, 1))
    colors = (CORAL, OLIVE, BLUE)
    p = 3
    central_input = 1
    residues = range(p)
    centers = (-3.7, 0, 3.7)
    pitch = 0.74
    midpoint = (p - 1) / 2
    focus = self.at(0, 0, 0.45)

    def polynomial(x):
        a, b, c, e = cubic
        return ((a * x + b) * x + c) * x + e

    def discriminant(x):
        return 4 * polynomial(x) + 1

    def residual(d, x, y):
        return (d * (2 * y + 1) ** 2 - discriminant(x)) % p

    def fit(mob, width):
        if mob.width > width:
            mob.scale_to_fit_width(width)
        return mob

    def headline(first, second, size, accent, fade_start):
        upper = Text(first, font="Liberation Sans", weight=BOLD,
                     font_size=size, color=INK)
        lower = Text(second, font="Liberation Sans", weight=BOLD,
                     font_size=size, color=INK, t2c={accent: GOLD})
        words = VGroup(upper, lower).arrange(DOWN, buff=0.32)
        fit(words, 12.6).move_to(ORIGIN)
        title = self.fixed(words)
        self.play(FadeIn(title), run_time=0.6)
        self.until(fade_start)
        self.play(FadeOut(title), run_time=0.6)

    # Fixed screen furniture is scheduled inside the camera moves. The kit's
    # ordinary caption and card helpers would each start a separate play.
    current_caption = None

    def caption(sentence):
        nonlocal current_caption
        if current_caption is not None:
            self.remove(current_caption)
        current_caption = None
        if sentence is None:
            return None
        words = Text(sentence, font="Liberation Sans", slant=ITALIC,
                     font_size=30, color=INK)
        if words.width > 13.0:
            words = Text(sentence, font="Liberation Sans Narrow", slant=ITALIC,
                         font_size=30, color=INK)
        fit(words, 13.0)
        plate = Rectangle(width=words.width + 0.38, height=words.height + 0.28,
                          stroke_width=0, fill_color=BG, fill_opacity=0.94)
        current_caption = self.fixed(
            VGroup(plate, words).move_to(3.15 * DOWN).set_z_index(20)
        )
        self.add(current_caption)
        return current_caption

    def card(body):
        fit(body, 12.2)
        if body.height > 1.30:
            body.scale_to_fit_height(1.30)
        body.move_to(3.04 * UP)
        plate = RoundedRectangle(
            width=body.width + 0.66, height=body.height + 0.38,
            corner_radius=0.11, stroke_color=GRAY, stroke_width=1.05,
            stroke_opacity=0.65, fill_color=BG, fill_opacity=1,
        ).move_to(body)
        plate.set_z_index(10)
        body.set_z_index(11)
        return self.fixed(VGroup(plate, body))

    def cue(animation, start, end, duration):
        # The outer group receives the camera's run time and rate function.
        # The inner animation retains its precise interval within the move.
        animation.rate_func = squish_rate_func(
            animation.rate_func, start / duration, end / duration
        )
        return AnimationGroup(animation, rate_func=linear)

    def bead(point, color, radius=0.103):
        return Dot3D(point=point, radius=radius, color=color,
                     resolution=(6, 4), stroke_width=0.15,
                     fill_opacity=1, checkerboard_colors=False)

    def grid_point(center, x, y, height=0):
        return self.at(center + pitch * (x - midpoint),
                       pitch * (y - midpoint), pitch * height)

    # 44 | Two products can agree in order and differ at a good prime.
    headline("The zeros match.", "The arithmetic can differ.", 66,
             "The arithmetic can differ.", 4.0)
    self.until(4.6)

    # 45 | Compute all 27 tests. A guide records the actual residue height.
    a, b, c, e = cubic
    rhs = rf"{4*a}x^3{4*b:+d}x^2{4*c:+d}x{4*e+1:+d}"
    residue_test = MathTex(
        r"d(2y+1)^2", r"\equiv", rhs, rf"\pmod{{{p}}}",
        font_size=40, color=INK,
    )
    residue_test[0][0].set_color(OLIVE)
    residue_test[2].set_color(CORAL)
    residue_test[3].set_color(GOLD)
    test_card = card(residue_test)

    bases = []
    candidate_groups = []
    accepted = []
    rejected = []
    affine = []
    illumination = []
    for (name, d, rank), center, color in zip(curves, centers, colors):
        base = VGroup()
        for k in residues:
            for start, finish in (
                (grid_point(center, k, 0), grid_point(center, k, p - 1)),
                (grid_point(center, 0, k), grid_point(center, p - 1, k)),
            ):
                base.add(Line(start, finish, stroke_color=GRAY,
                              stroke_width=1.55, stroke_opacity=0.52))
        base.set_shade_in_3d(True)
        bases.append(base)
        candidates = VGroup()
        solutions = []
        for x, y in product(residues, repeat=2):
            height = residual(d, x, y)
            ground = grid_point(center, x, y)
            point = grid_point(center, x, y, height)
            if height:
                guide = Line(ground, point, stroke_color=GRAY,
                             stroke_width=1.45, stroke_opacity=0.56)
                guide.set_shade_in_3d(True)
                shade = interpolate_color(ManimColor(GRAY), ManimColor(BG),
                                          0.13 if height == 1 else 0.32)
                dot = bead(point, shade, 0.092)
                candidates.add(guide, dot)
                rejected.extend((guide, dot))
            else:
                solutions.append((x, y))
                dot = bead(point, GRAY)
                candidates.add(dot)
                accepted.append(dot)
                illumination.append(dot.animate.set_color(color).scale(1.32))
        candidate_groups.append(candidates)
        affine.append(tuple(solutions))

    expected = {(0, 0), (0, 2), (1, 0), (1, 2), (2, 1)}
    assert set(affine[0]) == set(affine[1]) == expected
    assert set(affine[2]) == {(2, 1)}
    assert tuple(map(len, affine)) == (5, 5, 1)

    caption("At the good prime three, test every pair of possible remainders.")
    self.cam(
        center=focus, phi=58, theta=-102.4, zoom=1, run_time=2.4,
        rate_func=linear,
        added=(
            cue(FadeIn(test_card), 0, 0.48, 2.4),
            cue(LaggedStart(*[Create(base) for base in bases], lag_ratio=0.19),
                0, 0.93, 2.4),
            cue(LaggedStart(*[FadeIn(group) for group in candidate_groups],
                             lag_ratio=0.22), 0.72, 2.23, 2.4),
        ),
    )
    self.until(7.0)

    # 46 | Only the zero-height beads acquire their curve's color.
    caption("Only points on the floor satisfy the equation modulo three.")
    rejected_group = VGroup(*rejected)
    self.cam(
        center=focus, phi=58, theta=-89.6, zoom=1, run_time=3.2,
        rate_func=linear,
        added=(
            cue(LaggedStart(*illumination, lag_ratio=0.13), 0, 1.65, 3.2),
            cue(FadeOut(rejected_group), 1.65, 2.40, 3.2),
        ),
    )
    self.remove(rejected_group, *rejected)
    self.until(10.2)

    # 47 | At Z=0 the homogeneous equation forces X=0. Normalize Y to one.
    infinity = (0, 1, 0)
    projective = [tuple((x, y, 1) for x, y in points) + (infinity,)
                  for points in affine]
    counts = tuple(len(points) for points in projective)
    assert counts == (6, 6, 2)
    infinity_markers = []
    for center, color in zip(centers, colors):
        position = self.at(center, -1.52)
        ring = Circle(radius=0.235, stroke_color=color, stroke_width=2.0,
                      stroke_opacity=0.95).move_to(position)
        ring.set_shade_in_3d(True)
        infinity_markers.append(VGroup(ring, bead(position, color, 0.136)))

    count_parts = []
    for j, ((name, d, rank), count) in enumerate(zip(curves, counts)):
        gap = r"\qquad " if j else ""
        count_parts.extend((gap + rf"\#{name}(\mathbf F_{p})", r"=", str(count)))
    projective_counts = MathTex(*count_parts, font_size=40, color=INK)
    for j, color in enumerate(colors):
        projective_counts[3*j].set_color(color)
        projective_counts[3*j + 2].set_color(color)
    counts_card = card(projective_counts)
    count_groups = [VGroup(*projective_counts[3*j:3*j+3]) for j in range(3)]
    caption("Include each point at infinity. The counts are six, six and two.")
    self.cam(
        center=focus, phi=58, theta=-77.6, zoom=1, run_time=3.0,
        rate_func=linear,
        added=(
            cue(LaggedStart(*[FadeIn(marker, scale=0.53)
                              for marker in infinity_markers], lag_ratio=0.22),
                0, 0.90, 3.0),
            cue(FadeOut(test_card), 0.90, 1.18, 3.0),
            cue(FadeIn(counts_card[0]), 1.18, 1.37, 3.0),
            cue(LaggedStart(*[FadeIn(group) for group in count_groups],
                             lag_ratio=0.45), 1.32, 2.10, 3.0),
        ),
    )
    self.remove(test_card, counts_card[0], *count_groups)
    self.add(counts_card)
    self.until(13.2)

    # 48 | The ordinary local factor is the reciprocal of the inverse factor.
    local_factors = [Fraction(p, count) for count in counts]
    local_quotient = local_factors[0] * local_factors[1] / local_factors[2] ** 2
    factor = MathTex(
        rf"L_p(C,{central_input})", r"=", r"\frac{p}{\#C(\mathbf F_p)}",
        font_size=43, color=INK,
    )
    factor[0].set_color(GOLD)
    factor[0][3].set_color(OLIVE)
    factor[2][0].set_color(GOLD)
    factor[2][3].set_color(OLIVE)
    factor[2][-2].set_color(GOLD)
    factor_card = card(factor)

    def factor_envelope(alpha):
        t = 2.4 * alpha
        if t <= 0.20:
            return 0.0
        if t < 0.50:
            return smooth((t - 0.20) / 0.30)
        if t <= 1.90:
            return 1.0
        return smooth(max(0.0, (2.4 - t) / 0.50))

    caption("For each curve, divide the prime by its point count.")
    self.cam(
        center=self.at(), phi=0, theta=-90, zoom=1, run_time=2.4,
        rate_func=linear,
        added=(
            cue(FadeOut(counts_card), 0, 0.20, 2.4),
            AnimationGroup(FadeIn(factor_card, rate_func=factor_envelope),
                           rate_func=linear),
        ),
    )
    self.remove(counts_card, factor_card)
    self.until(15.6)

    # 49 | One position per ordered pair. Only cardinalities are compared.
    ne, n0, n1 = counts
    large_pairs = tuple(product(projective[0], projective[1]))
    small_pairs = tuple(product(projective[2], repeat=2))
    assert Fraction(len(small_pairs), len(large_pairs)) == local_quotient
    assert ne % n1 == 0 and n0 % n1 == 0
    spacing = 0.47
    left_x, right_x, array_y = -1.7, 2.35, -0.55

    def array_position(cx, nx, ny, i, j):
        return self.at(cx + spacing * (i - (nx - 1) / 2),
                       array_y + spacing * (j - (ny - 1) / 2))

    large_dots = VGroup()
    small_dots = VGroup()
    for first, second in large_pairs:
        i = projective[0].index(first)
        j = projective[1].index(second)
        large_dots.add(Dot(array_position(left_x, ne, n0, i, j),
                           radius=0.079, color=INK, fill_opacity=0.91))
    for first, second in small_pairs:
        i = projective[2].index(first)
        j = projective[2].index(second)
        small_dots.add(Dot(array_position(right_x, n1, n1, i, j),
                           radius=0.105, color=BLUE))

    half_w = spacing * ne / 2
    half_h = spacing * n0 / 2
    accents = VGroup(
        Line(self.at(left_x - half_w, array_y - half_h - 0.13),
             self.at(left_x + half_w, array_y - half_h - 0.13),
             color=CORAL, stroke_width=3.1, stroke_opacity=0.85),
        Line(self.at(left_x - half_w - 0.13, array_y - half_h),
             self.at(left_x - half_w - 0.13, array_y + half_h),
             color=OLIVE, stroke_width=3.1, stroke_opacity=0.85),
    )
    side = n1 * spacing
    blocks = VGroup()
    for i, j in product(range(0, ne, n1), range(0, n0, n1)):
        center = array_position(left_x, ne, n0,
                                i + (n1 - 1) / 2, j + (n1 - 1) / 2)
        blocks.add(Square(side_length=side, stroke_color=GRAY,
                          stroke_width=1.25, stroke_opacity=0.67).move_to(center))
    chosen = (ne // n1 - 1) * (n0 // n1) + (n0 // n1) // 2
    gold_block = Square(side_length=side, stroke_color=GOLD, stroke_width=3.3,
                        fill_color=GOLD, fill_opacity=0.17).move_to(blocks[chosen])
    blue_block = Square(side_length=side, stroke_color=BLUE, stroke_width=2.4,
                        fill_color=BLUE, fill_opacity=0.08).move_to(
                            self.at(right_x, array_y))
    assert len(blocks) == local_quotient.denominator

    one_ninth = MathTex(
        rf"{n1}^2", r"/", rf"({ne}\cdot{n0})", r"=",
        rf"{local_quotient.numerator}/{local_quotient.denominator}",
        font_size=56, color=INK,
    ).move_to(self.at(0, 1.95))
    one_ninth[0].set_color(BLUE)
    one_ninth[2][1].set_color(CORAL)
    one_ninth[2][-2].set_color(OLIVE)
    one_ninth[4].set_color(GOLD)
    floor_groups = VGroup(*bases, *accepted, *infinity_markers)
    caption("One ninth is the contribution from this prime alone.")
    self.play(
        FadeOut(floor_groups),
        LaggedStart(FadeIn(accents), FadeIn(large_dots), FadeIn(small_dots),
                    lag_ratio=0.17),
        FadeIn(one_ninth), run_time=1.25,
    )
    self.remove(floor_groups, *bases, *accepted, *infinity_markers)
    self.play(
        LaggedStart(*[Create(block) for block in blocks], lag_ratio=0.055),
        FadeIn(gold_block), Create(blue_block), run_time=0.6,
    )
    self.until(18.55)
    arrays = VGroup(accents, large_dots, small_dots, blocks, gold_block, blue_block)
    self.play(FadeOut(arrays), FadeOut(one_ninth), FadeOut(current_caption),
              run_time=0.45)
    self.remove(arrays, one_ninth, *blocks, gold_block, blue_block,
                accents, large_dots, small_dots)
    caption(None)
    self.until(19.0)

    # 50 | Clear visual boundary between the local example and the global claim.
    headline("What does the whole", "comparison measure?", 68,
             "comparison", 21.0)
    self.until(21.6)

    # 51 | B abbreviates the arithmetic expression in the preprint.
    arithmetic_number = MathTex(r"\mathcal B", r"(E)", font_size=78,
                                color=INK).move_to(self.at(0, 0.35))
    arithmetic_number[0].set_color(GOLD)
    arithmetic_number[1][1].set_color(CORAL)
    b_glow = glow(arithmetic_number[0], GOLD, widths=((3, 0.25), (7, 0.09)))
    b_glow.set_z_index(-1)
    caption("The Birch and Swinnerton-Dyer prediction combines the curve’s geometry and arithmetic.")
    self.play(FadeIn(b_glow), Write(arithmetic_number[0]),
              FadeIn(arithmetic_number[1]), run_time=1.0)
    self.until(23.7)
    self.play(FadeOut(arithmetic_number), FadeOut(b_glow), run_time=0.5)
    self.remove(arithmetic_number, *arithmetic_number, b_glow)
    self.until(24.2)

    # 52 | Typeset both sides once, retaining the exact two balanced fractions.
    comparison = MathTex(
        rf"U({central_input})", r"=",
        r"\frac{L^*(E)\,L^*(F_0)}{L^*(F_1)^2}", r"=",
        r"\frac{\mathcal B(E)\,\mathcal B(F_0)}{\mathcal B(F_1)^2}",
        font_size=54, color=INK,
    )
    fit(comparison, 12.6).move_to(self.at(0, 0.35))
    comparison[0].set_color(GOLD)
    comparison[1].set_color(INK)
    comparison[3].set_color(GOLD).set_z_index(2)

    def color_fraction(term, first_source, arithmetic=False):
        # Use the measured rule and a matching TeX factor to split the existing
        # ink. No fragment of either original fraction is typeset on screen twice.
        glyphs = list(term)
        rule = max(glyphs, key=lambda glyph: glyph.width)
        above = [glyph for glyph in glyphs
                 if glyph is not rule and glyph.get_y() > rule.get_y()]
        below = [glyph for glyph in glyphs
                 if glyph is not rule and glyph.get_y() < rule.get_y()]
        first_length = len(MathTex(first_source, font_size=54)[0])
        factors = (above[:first_length], above[first_length:], below)
        for glyph_group, color in zip(factors, colors):
            for glyph in glyph_group:
                glyph.set_color(color)
            if arithmetic and glyph_group:
                glyph_group[0].set_stroke(GOLD, width=0.46, opacity=0.65)
        rule.set_color(INK)

    color_fraction(comparison[2], r"L^*(E)")
    color_fraction(comparison[4], r"\mathcal B(E)", arithmetic=True)
    caption("Canceling the shared powers gave us this ratio of leading coefficients.")
    self.play(LaggedStart(FadeIn(comparison[0]), FadeIn(comparison[1]),
                          FadeIn(comparison[2]), lag_ratio=0.23), run_time=1.2)
    self.until(26.6)

    # 53 | Attribute the substantive identification before its gold equality.
    caption("The preprint identifies this ratio with one built from arithmetic.")
    self.play(FadeIn(comparison[4]), run_time=1.05)
    self.play(FadeIn(comparison[3]), run_time=0.55)
    self.until(29.3)

    # 54 | The second equality is the only target of this overhead approach.
    surroundings = VGroup(comparison[0], comparison[1], comparison[2], comparison[4])
    equality_glow = glow(comparison[3], GOLD, widths=((7, 0.24), (12, 0.09)))
    equality_glow.set_z_index(1)
    caption("Matching zeros alone cannot establish this arithmetic equality.")
    self.zoom_to(
        comparison[3].get_center(), zoom=2.4, run_time=2.1,
        added=(cue(dim(surroundings, 0.28), 0, 0.63, 2.1),
               cue(FadeIn(equality_glow), 0, 0.68, 2.1)),
    )
    self.until(32.4)

    # 55 | Restore all factors. The kit supplies the last fraction of the hold
    # and owns the clear-out, leaving the complete comparison visible until then.
    caption("The preprint supplies the deeper argument. Can we now isolate one coefficient?")
    self.pull_back(run_time=1.5,
                   added=(dim(surroundings, 1.0), dim(equality_glow, 0.32)))
    self.until(34.8 - 0.1)


# ----------------------------------------------------------------------
# Act 6: One Hidden Number Revealed (28 s)
# ----------------------------------------------------------------------
def act_06(self):
    # Section 1.1, A quotient in rank two. The ranks and catalog label
    # are source inputs. No numerical global L-value is assumed.
    curves = ((r"E", 1, 2), (r"F_0", -2, 0), (r"F_1", -1, 1))
    central_input = 1
    conductor = 389
    catalog = f"{conductor}A1"
    cubic = np.array([1, 1, -2, 0], dtype=int)
    rank_e = curves[0][2]
    normalization = Fraction(1, math.factorial(rank_e))
    half_tex = rf"\tfrac{normalization.numerator}{normalization.denominator}"
    floor_center = self.at(0, 0.35)
    fps = float(config.frame_rate)

    # Fixed text uses screen coordinates. All mathematical ink is on the
    # station floor. An instantaneous caption exchange avoids double text.
    def screen(x, y):
        return self.at(x, y) - self.S

    def headline(lines, size, colors, fade_in, fade_out, end, final=False):
        rows = VGroup()
        for i, line in enumerate(lines):
            accents = {"the first.": CORAL} if line == "reveals the first." else {}
            row = Text(
                line, font="Liberation Sans Narrow", weight=BOLD,
                font_size=size, color=colors[i], t2c=accents,
                disable_ligatures=True,
            )
            rows.add(row)
        rows.arrange(DOWN, buff=0.28 if len(lines) == 2 else 0.22)
        if rows.width > 12.7:
            rows.scale_to_fit_width(12.7)
        rows.move_to(screen(0, 0))
        self.fixed(rows)
        self.play(FadeIn(rows), run_time=fade_in)
        self.until(end - fade_out)
        # Leave the last frame to the runtime's clear-out clock.
        available = end - self.now() - (1 / fps if final else 0)
        frames = max(1, math.floor(available * fps + 1e-6))
        self.play(FadeOut(rows), run_time=min(fade_out, (frames - 0.001) / fps))
        self.remove(rows)
        if not final:
            self.until(end)

    def lower_third(words):
        line = Text(
            words, font="Liberation Sans", slant=ITALIC,
            font_size=30, color=INK,
        )
        if line.width > 13.0:
            line = Text(
                words, font="Liberation Sans", slant=ITALIC,
                font_size=28, color=INK,
            )
        if line.width > 13.0:
            line.scale_to_fit_width(13.0)
        line.move_to(screen(0, -3.15))
        return self.fixed(line)

    def exchange(old, words):
        new = lower_third(words)
        self.remove(old)
        self.add(new)
        return new

    def arithmetic_edge(part):
        # Only the calligraphic B receives the fine gold outline.
        part.family_members_with_points()[0].set_stroke(
            GOLD, width=0.65, opacity=0.86,
        )
        return part

    def auxiliary(index, color):
        name = curves[index][0]
        identity = MathTex(
            rf"L^*({name})", r"=", rf"\mathcal B({name})",
            font_size=60, color=INK,
        ).move_to(self.at(0, 0.3))
        identity[0].set_color(color)
        arithmetic_edge(identity[2].set_color(color))
        return identity

    def split_fraction(part, arithmetic):
        # Measure the actual SVG rule and use its height to separate the two
        # rows. The original balanced MathTex arguments remain intact.
        glyphs = part.family_members_with_points()
        rule = max(glyphs, key=lambda glyph: glyph.width)
        upper = [g for g in glyphs if g is not rule and g.get_y() > rule.get_y()]
        lower = [g for g in glyphs if g is not rule and g.get_y() < rule.get_y()]
        # E contributes L, star, (, E, ) or B, (, E, ). Grouping the head
        # separately keeps the argument and the exponent aligned in transit.
        head_count = 1 if arithmetic else 2
        split = head_count + 3
        original = VGroup(*upper[:split]).set_color(CORAL)

        def factor(glyph_list, color):
            head = VGroup(*glyph_list[:head_count])
            tail = VGroup(*glyph_list[head_count:])
            group = VGroup(head, tail).set_color(color)
            if arithmetic:
                arithmetic_edge(head)
            return group

        if arithmetic:
            arithmetic_edge(original)
        olive = factor(upper[split:], OLIVE)
        square = factor(lower, BLUE)
        rule.set_color(INK)
        return original, olive, rule, square

    def substitute(left, right, color):
        # Anchor the copied argument at the old opening parenthesis. The
        # denominator tail includes the superscript in both source and target.
        target = right.copy()
        target.shift(left[1][0].get_center() - target[1][0].get_center())
        light = glow(
            VGroup(left, right), color,
            widths=((3.5, 0.25), (8, 0.12)),
        ).set_z_index(-1)
        self.play(
            FadeIn(light, rate_func=there_and_back),
            ReplacementTransform(left, target),
            run_time=0.9,
        )
        self.remove(light)
        return target

    def real_locus():
        # Completing the square gives (2y+1)^2 = 1 + 4g(x).
        discriminant = 4 * cubic.copy()
        discriminant[-1] += 1
        roots = np.roots(discriminant)
        a, b, c = sorted(float(root.real) for root in roots if abs(root.imag) < 1e-10)
        t = np.linspace(0, PI / 2, 241)
        sampled = []
        for left, right, closed in ((a, b, True), (c, 2, False)):
            x = left + (right - left) * np.sin(t) ** 2
            x[0], x[-1] = left, right
            radicand = np.polyval(discriminant, x)
            radicand[0] = 0
            if closed:
                radicand[-1] = 0
            radical = np.sqrt(np.maximum(radicand, 0))
            for sign in (1, -1):
                y = (-1 + sign * radical) / 2
                y[0] = -1 / 2
                if closed:
                    y[-1] = -1 / 2
                sampled.append(np.column_stack((x, y)))

        points = np.vstack(sampled)
        low = points.min(axis=0)
        high = points.max(axis=0)
        midpoint = (low + high) / 2
        scale = min(7.8 / (high[0] - low[0]), 4.4 / (high[1] - low[1]))
        paths = VGroup()
        for branch in sampled:
            xy = (branch - midpoint) * scale
            coords = [self.at(x, y + 0.15) for x, y in xy]
            path = VMobject(stroke_color=CORAL, stroke_width=3.8, fill_opacity=0)
            path.set_points_as_corners(coords)
            aura = glow(path, CORAL, widths=((12, 0.09), (7, 0.20)))
            paths.add(VGroup(*aura, path))
        return paths

    # b56 — The incoming flight has already established the overhead pose.
    headline(
        ["Knowing the other two", "reveals the first."],
        66, [INK, INK], 0.6, 0.6, 4.3,
    )

    # b57 — The rank-zero twist has an occupied center.
    zero = auxiliary(1, OLIVE)
    emblem_center = self.at(0, -0.92)
    ring = Circle(
        radius=0.29, stroke_color=OLIVE, stroke_width=1.8,
        stroke_opacity=0.85, fill_color=OLIVE, fill_opacity=0.12,
    ).move_to(emblem_center)
    seed = Dot(emblem_center, radius=0.085, color=OLIVE)
    emblem = VGroup(glow(seed, OLIVE, widths=((5, 0.19), (10, 0.08))), ring, seed)
    cap = lower_third("The preprint obtains the two twist formulas through separate comparisons.")
    self.play(
        FadeIn(cap, rate_func=lambda u: smooth(min(1, 3 * u))),
        LaggedStart(
            FadeIn(zero[0], shift=UP * 0.08),
            FadeIn(zero[1]),
            FadeIn(zero[2], shift=UP * 0.08),
            FadeIn(emblem),
            lag_ratio=0.22,
        ),
        run_time=1.5,
    )
    self.until(6.8)

    # b58 — Preserve the white equality while the twist changes.
    one = auxiliary(2, BLUE)
    one.shift(zero[1].get_center() - one[1].get_center())
    cap = exchange(cap, "Those comparisons use curves with complex multiplication.")
    self.play(
        ReplacementTransform(zero[0], one[0]),
        ReplacementTransform(zero[2], one[2]),
        FadeOut(emblem, scale=0.75),
        run_time=1.5,
    )
    self.until(9.4)

    # b59 — The preprint's arithmetic comparison, with both squares intact.
    self.play(FadeOut(one[0]), FadeOut(zero[1]), FadeOut(one[2]), run_time=0.35)
    cap = exchange(cap, "Now combine the preprint’s comparison with both separate twist formulas.")
    ratios = MathTex(
        r"\frac{L^*(E)\,L^*(F_0)}{L^*(F_1)^2}",
        r"=",
        r"\frac{\mathcal B(E)\,\mathcal B(F_0)}{\mathcal B(F_1)^2}",
        font_size=56, color=INK,
    )
    if ratios.width > 11.8:
        ratios.scale_to_fit_width(11.8)
    ratios.move_to(floor_center)
    left_e, left_zero, left_rule, left_square = split_fraction(ratios[0], False)
    right_e, right_zero, right_rule, right_square = split_fraction(ratios[2], True)
    equals = ratios[1].set_color(GOLD)
    # Keep the two rules exactly level even under a different TeX renderer.
    right_side = VGroup(right_e, right_zero, right_rule, right_square)
    right_side.shift(UP * (left_rule.get_y() - right_rule.get_y()))
    self.play(
        LaggedStart(
            FadeIn(left_rule), FadeIn(right_rule),
            FadeIn(left_e), FadeIn(right_e),
            FadeIn(left_zero), FadeIn(right_zero),
            FadeIn(left_square), FadeIn(right_square),
            FadeIn(equals), lag_ratio=0.075,
        ),
        run_time=1.05,
    )
    self.until(11.7)

    # b60 — Each replacement is licensed by a separate twist identity.
    cap = exchange(cap, "Both twist coefficients are nonzero and equal their arithmetic predictions.")
    left_zero = substitute(left_zero, right_zero, OLIVE)
    left_square = substitute(left_square, right_square, BLUE)
    self.until(14.2)

    # b61 — Multiply by the common nonzero square, then divide by the
    # common nonzero olive factor. The original E factors stay in view.
    cap = exchange(cap, "The preprint’s comparison determines the missing coefficient for this curve.")
    recovered = MathTex(
        r"L^*(E)", r"=", r"\mathcal B(E)", font_size=68, color=INK,
    ).move_to(floor_center)
    recovered[0].set_color(CORAL)
    recovered[1].set_color(GOLD)
    arithmetic_edge(recovered[2].set_color(CORAL))
    left_drop = UP * (equals.get_y() - left_e[-1].get_y())
    right_drop = UP * (equals.get_y() - right_e[-1].get_y())
    # Clear both complete denominators and rules before either numerator moves.
    self.play(
        FadeOut(left_square), FadeOut(right_square),
        FadeOut(left_rule), FadeOut(right_rule),
        run_time=0.25,
    )
    self.play(
        left_e.animate.shift(left_drop), left_zero.animate.shift(left_drop),
        right_e.animate.shift(right_drop), right_zero.animate.shift(right_drop),
        run_time=0.30,
    )
    self.play(
        FadeOut(left_zero, scale=0.85), FadeOut(right_zero, scale=0.85),
        run_time=0.45,
    )
    halo = glow(recovered[1], GOLD, widths=((4, 0.23), (9, 0.10))).set_z_index(-1)
    self.play(
        ReplacementTransform(left_e, recovered[0]),
        ReplacementTransform(equals, recovered[1]),
        ReplacementTransform(right_e, recovered[2]),
        FadeIn(halo), run_time=0.5,
    )
    self.until(16.6)

    # b62 — Compute the exact Taylor normalization from the supplied rank.
    cap = exchange(cap, "This is half the second derivative, hidden behind the double zero.")
    recall = MathTex(
        r"L^*(E)", r"=", half_tex, rf"L''(E,{central_input})",
        font_size=64, color=INK,
    ).move_to(floor_center)
    recall[0].set_color(CORAL)
    recall[1].set_color(GOLD)
    recall[2].set_color(GOLD)
    recall[3].set_color(CORAL)
    self.play(
        ReplacementTransform(recovered[0], recall[0]),
        ReplacementTransform(recovered[1], recall[1]),
        FadeOut(halo),
        FadeOut(recovered[2], rate_func=lambda u: smooth(min(1, 2 * u))),
        FadeIn(recall[2], rate_func=lambda u: smooth(max(0, 2 * u - 1))),
        FadeIn(recall[3], rate_func=lambda u: smooth(max(0, 2 * u - 1))),
        run_time=0.8,
    )
    self.until(18.2)
    self.play(*[FadeOut(part) for part in recall], FadeOut(cap), run_time=0.4)
    self.until(18.6)

    # b63 — Reconstruct both disconnected pieces of the real locus.
    locus = real_locus()
    label = self.fixed(Text(
        catalog, font="Liberation Sans", font_size=42, color=INK,
    ).move_to(screen(0, 2.85)))
    cap = lower_third(f"The preprint identifies this curve as {catalog} in Cremona’s table.")
    self.play(
        LaggedStart(*[Create(branch, lag_ratio=0) for branch in locus], lag_ratio=0.09),
        FadeIn(label), FadeIn(cap), run_time=0.95,
    )
    self.until(20.35)
    self.play(
        *[FadeOut(branch) for branch in locus], FadeOut(label), FadeOut(cap),
        run_time=0.45,
    )
    self.until(20.8)

    # b64 — Separate the illustrated deduction from the arithmetic input.
    headline(
        ["We have explained", "the comparison.",
         "The preprint supplies the", "deeper arithmetic argument."],
        64, [INK, INK, GOLD, GOLD], 0.65, 0.65, 23.7,
    )

    # b65 — Leave the empty overhead station to the kit without another card.
    headline(
        ["This film does not prove", "the general conjecture",
         "or independently verify", "the preprint."],
        64, [INK, INK, INK, INK], 0.7, 0.8, 26.8, final=True,
    )


class WhatTheZerosLeaveBehindJourney(AstraKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06}
