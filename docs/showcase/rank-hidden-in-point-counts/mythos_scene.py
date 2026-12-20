"""RankHiddenInPointCountsJourney: a Mythos film in 8 acts, 238 s.

Prompt: lets use the latest and greates manim pipeline to build a stunning animation of an interesting aspec

Written act by act by the Mythos chain (mythos.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'RankHiddenInPointCountsJourney', 'palette': {'background': '#0c0c0b', 'text': '#faf9f5', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'A curve. Some of its points are fractions.', 'seconds': 25.0}, {'n': 2, 'title': 'The rank is the number of directions.', 'seconds': 28.0}, {'n': 3, 'title': 'Now solve the same equation modulo p.', 'seconds': 30.0}, {'n': 4, 'title': 'The counts carry a signal.', 'seconds': 29.0}, {'n': 5, 'title': 'Weigh every prime power with a triangle.', 'seconds': 34.0}, {'n': 6, 'title': 'The paper states: the sum grows like (rank / 2) T².', 'seconds': 34.0}, {'n': 7, 'title': 'The paper traps one sum between two ranks.', 'seconds': 30.0}, {'n': 8, 'title': 'A preprint states: the two ranks are equal.', 'seconds': 28.4}]}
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
    """Stroke copies behind ``mob`` (a VGroup): the Mythos emphasis layer."""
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


class MythosKit:
    """Mixin for the film class: ``class Film(MythosKit, ThreeDScene)``."""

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
import random
import itertools


# ----------------------------------------------------------------------
# Act 1: A curve. Some of its points are fractions. (25 s)
# ----------------------------------------------------------------------
def act_01(self):
    CYAN = "#35d6e6"
    SPARK = "#ffe9b0"
    PLATE = "#14161f"
    K = 0.95

    def w(x, y, z=0.05):
        return self.at(K * (float(x) - 0.4), K * (float(y) + 0.5), z)

    # ------------------------------------------------------------ world
    rs = np.random.RandomState(7)
    haze = VGroup(
        Circle(radius=9, stroke_width=0, fill_color="#1b1f4a", fill_opacity=0.10).move_to(self.at(-4, 2, -2.2)),
        Circle(radius=8, stroke_width=0, fill_color="#12403f", fill_opacity=0.09).move_to(self.at(5, -2, -2.2)),
        Annulus(inner_radius=10.5, outer_radius=12, stroke_width=0, fill_color="#d4a27f",
                fill_opacity=0.05).move_to(self.at(0, 0, -2.2)),
    )
    floor = Rectangle(width=30, height=20, stroke_width=0, fill_color="#11131c",
                      fill_opacity=0.55).move_to(self.at(0, 0, -0.02))
    grid = VGroup()
    for i in range(15):
        x = -14 + 2 * i
        grid.add(Line(self.at(x, -10, -0.02), self.at(x, 10, -0.02)))
    for i in range(11):
        y = -10 + 2 * i
        grid.add(Line(self.at(-15, y, -0.02), self.at(15, y, -0.02)))
    grid.set_stroke(GRAY, width=1, opacity=0.06)
    stars = VGroup()
    star_cols = [INK, "#c8d4e6", "#d4a27f"]
    for i in range(140):
        p = self.at(rs.uniform(-14, 14), rs.uniform(-9, 9), rs.uniform(-7, -2.5))
        stars.add(Dot(p, radius=rs.uniform(0.02, 0.05), color=star_cols[i % 3],
                      fill_opacity=rs.uniform(0.25, 0.8)))
    stars.add_updater(lambda m, dt: m.shift(RIGHT * 0.03 * dt))
    world = VGroup(haze, floor, grid, stars)
    self.add(world)

    # ------------------------------------------------------------ data: the curve
    def f(x):
        return x ** 3 - x

    def y_up(x):
        return (-1 + math.sqrt(max(1 + 4 * f(x), 0.0))) / 2

    def y_dn(x):
        return (-1 - math.sqrt(max(1 + 4 * f(x), 0.0))) / 2

    roots = sorted(float(r.real) for r in np.roots([4, 0, -4, 1]))
    x1, x2, x3 = roots

    n = 60
    xs = [x1 + (x2 - x1) * (1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]
    oval_pts = [w(x, y_up(x)) for x in xs] + [w(x, y_dn(x)) for x in reversed(xs[1:-1])]
    oval = VMobject().set_points_smoothly(oval_pts + [oval_pts[0]])

    us = [i / n for i in range(n + 1)]
    bx = [x3 + (2.4 - x3) * u * u for u in us]
    cut = int(round(0.92 * n))
    main_pts = [w(x, y_dn(x)) for x in reversed(bx[1:cut + 1])] + [w(x3, -0.5)] + \
               [w(x, y_up(x)) for x in bx[1:cut + 1]]
    branch = VMobject().set_points_smoothly(main_pts)
    tail_lo = VMobject().set_points_smoothly([w(x, y_dn(x)) for x in bx[cut:]])
    tail_hi = VMobject().set_points_smoothly([w(x, y_up(x)) for x in bx[cut:]])
    for m in (oval, branch):
        m.set_stroke(CYAN, width=9, opacity=1.0).set_fill(opacity=0)
    tails = VGroup(tail_lo, tail_hi).set_stroke(CYAN, width=9, opacity=0.3).set_fill(opacity=0)

    def glows(m):
        g = VGroup()
        for width, op in ((20, 0.18), (34, 0.07)):
            g.add(m.copy().set_stroke(CYAN, width=width, opacity=op))
        return g

    oval_glow, branch_glow = glows(oval), glows(branch)
    reflection = VGroup(oval.copy(), branch.copy()).set_stroke(CYAN, width=9, opacity=0.12)
    reflection.shift(np.array([0.06, -0.06, -0.03]))

    axes = VGroup(Line(w(-1.6, 0, 0.01), w(2.5, 0, 0.01)), Line(w(0, -3.3, 0.01), w(0, 2.5, 0.01)))
    for i in range(-1, 3):
        axes.add(Line(w(i, -0.08, 0.01), w(i, 0.08, 0.01)))
    for j in range(-3, 3):
        axes.add(Line(w(-0.08, j, 0.01), w(0.08, j, 0.01)))
    axes.set_stroke(GRAY, width=2.5, opacity=0.25)
    mirror = DashedLine(w(-1.6, -0.5, 0.02), w(2.5, -0.5, 0.02), dash_length=0.12)
    mirror.set_stroke(GRAY, width=3, opacity=0.4)
    mirror_tag = MathTex(r"\text{mirror: } y = -\tfrac{1}{2}", font_size=22, color=GRAY)
    mirror_tag.next_to(w(-1.6, -0.5, 0.02), LEFT, buff=0.15)

    # ------------------------------------------------------------ data: multiples of P
    def add_pts(A, B):
        (xa, ya), (xb, yb) = A, B
        if xa == xb and ya == yb:
            s = (3 * xa * xa - 1) / (2 * ya + 1)
        else:
            s = (yb - ya) / (xb - xa)
        xc = s * s - xa - xb
        yc = ya + s * (xc - xa)
        return (xc, yc), (xc, -1 - yc), s

    P = (Fraction(0), Fraction(0))
    mult = [P]
    thirds = [None]
    for _ in range(7):
        third, new, _s = add_pts(mult[-1], P)
        thirds.append(third)
        mult.append(new)
    expected = [(0, 0), (1, 0), (-1, -1), (2, -3), (Fraction(1, 4), Fraction(-5, 8)), (6, 14),
                (Fraction(-5, 9), Fraction(8, 27)), (Fraction(21, 25), Fraction(-69, 125))]
    assert mult == [(Fraction(a), Fraction(b)) for a, b in expected]
    for (qx, qy) in mult:
        assert qy * qy + qy == qx ** 3 - qx

    def ftex(q):
        if q.denominator == 1:
            return str(q.numerator)
        sign = "-" if q < 0 else ""
        return sign + r"\tfrac{%d}{%d}" % (abs(q.numerator), q.denominator)

    def tag_tex(k):
        qx, qy = mult[k - 1]
        name = "P" if k == 1 else "%dP" % k
        if qx.denominator == 1 and qy.denominator == 1:
            return r"%s = (%s,\ %s)" % (name, ftex(qx), ftex(qy))
        return r"%s = \left(%s,\ %s\right)" % (name, ftex(qx), ftex(qy))

    SMALL = 0.65
    # tag centre (station units), and the side of the tag that faces the spark
    layout = {
        1: ((0.25, 1.85), DOWN),
        2: ((3.45, 1.25), LEFT),
        3: ((-3.0, -0.85), RIGHT),
        4: ((3.55, -2.25), LEFT),
        5: ((-1.25, -1.9), UP),
        7: ((-3.2, 1.2), RIGHT),
        8: ((3.9, -0.25), LEFT),
    }
    sparks, tags, leaders = {}, {}, {}
    for k, (pos, side) in layout.items():
        qx, qy = mult[k - 1]
        c = w(qx, qy, 0.08)
        core = Dot(c, radius=0.09, color=SPARK)
        gl = VGroup(Dot(c, radius=0.2, color=SPARK, fill_opacity=0.25),
                    Dot(c, radius=0.34, color=SPARK, fill_opacity=0.1))
        pillar = Line(c, c + OUT * 0.7).set_stroke(SPARK, width=5, opacity=0.4)
        sp = VGroup(gl, pillar, core)
        sp.gl = gl
        sparks[k] = sp
        t = MathTex(tag_tex(k), font_size=34, color=SPARK)
        t.move_to(self.at(pos[0], pos[1], 0.06))
        t.anchor = t.get_critical_point(side) + side * 0.08
        t.big = True
        tags[k] = t
        leaders[k] = Line(c, t.anchor).set_stroke(GRAY, width=2.5, opacity=0.4)

    def shrink(k):
        t = tags[k]
        t.big = False
        return t.animate.scale(SMALL, about_point=t.anchor).set_color(GRAY)

    def grow(k):
        t = tags[k]
        t.big = True
        return t.animate.scale(1 / SMALL, about_point=t.anchor).set_color(SPARK)

    def ignite(k):
        c = sparks[k][2].get_center()
        return [FadeIn(sparks[k], scale=2.2), Flash(c, color=SPARK, line_length=0.22, flash_radius=0.25),
                Create(leaders[k]), FadeIn(tags[k])]

    def beam(a, b):
        core = Line(a, b).set_stroke(INK, width=6, opacity=1.0)
        halo = Line(a, b).set_stroke(INK, width=16, opacity=0.2)
        return VGroup(halo, core)

    def drop(a, b):
        core = Line(a, b).set_stroke(SPARK, width=7, opacity=1.0)
        halo = Line(a, b).set_stroke(SPARK, width=18, opacity=0.25)
        return VGroup(halo, core)

    # tangent at P and chord through P, 2P: all from the formulas
    third2, two_p, slope_t = add_pts(P, P)
    assert slope_t == -1 and third2 == (1, -1) and two_p == mult[1]
    third3, three_p, slope_c = add_pts(mult[1], P)
    assert slope_c == 0 and third3 == (-1, 0) and three_p == mult[2]
    st = float(slope_t)
    beam_t = beam(w(-1.3, st * -1.3, 0.1), w(1.9, st * 1.9, 0.1))
    dot_t = Dot(w(third2[0], third2[1], 0.1), radius=0.07, color=GRAY)
    drop_t = drop(w(third2[0], third2[1], 0.1), w(two_p[0], two_p[1], 0.1))
    beam_c = beam(w(-1.6, 0, 0.1), w(2.4, 0, 0.1))
    dot_c = Dot(w(third3[0], third3[1], 0.1), radius=0.07, color=GRAY)
    drop_c = drop(w(third3[0], third3[1], 0.1), w(three_p[0], three_p[1], 0.1))

    # 6P is beyond the frame
    a6, b6 = w(2.0, y_up(2.0), 0.1), w(2.35, y_up(2.35), 0.1)
    arrow6 = VGroup(
        Arrow(a6, b6, buff=0, stroke_width=16, max_tip_length_to_length_ratio=0.45).set_color(SPARK).set_opacity(0.2),
        Arrow(a6, b6, buff=0, stroke_width=6, max_tip_length_to_length_ratio=0.45).set_color(SPARK),
    )
    tag6 = MathTex(tag_tex(6), font_size=34, color=SPARK)
    tag6.next_to(b6, RIGHT, buff=0.5)
    off6 = Text("off frame", font_size=20, color=GRAY).next_to(tag6, DOWN, buff=0.12)

    # ------------------------------------------------------------ beat 1: headline
    self.headline("A curve. Some of its points are fractions.", hold=1.4, size=68, fade=0.8)
    self.until(5.0)

    # ------------------------------------------------------------ beat 2: the curve
    eq = MathTex("y^2", "+", "y", "=", "x^3", "-", "x", font_size=46, color=CYAN)
    header = Text("37a1 (table curve, LMFDB)", font_size=18, color=GRAY)
    body = VGroup(header, eq).arrange(DOWN, buff=0.16)
    plate = RoundedRectangle(width=body.width + 0.6, height=body.height + 0.4, corner_radius=0.12,
                             fill_color=PLATE, fill_opacity=0.85, stroke_color=INK,
                             stroke_width=1.5, stroke_opacity=0.5)
    eq_card = VGroup(plate, body)
    eq_card.move_to(np.array([-4.2, 3.1, 0.0]))
    self.fixed(eq_card)

    self.caption("A cubic curve: y² + y = x³ − x.", run_time=0.4,
                 added=[FadeIn(axes), FadeIn(mirror), FadeIn(mirror_tag)])
    self.play(Create(oval), FadeIn(eq_card, shift=DOWN * 0.2), run_time=0.8)
    self.add(oval_glow, oval)
    self.play(Create(branch), FadeIn(oval_glow), run_time=0.9)
    self.add(reflection, branch_glow, oval_glow, tails, oval, branch)
    self.play(FadeIn(branch_glow), FadeIn(tails), FadeIn(reflection), run_time=0.4)
    curve = VGroup(reflection, oval_glow, branch_glow, tails, oval, branch)
    self.until(8.0)

    # ------------------------------------------------------------ beat 3: P
    self.caption("The sparks are points with rational coordinates.", run_time=0.35)
    self.play(*ignite(1), run_time=0.6)
    gl1 = sparks[1].gl
    gl1.t = 0.0
    radii = [0.2, 0.34]

    def pulse(m, dt):
        m.t += dt
        s = 1 + 0.15 * math.sin(2.5 * m.t)
        for d, r in zip(m, radii):
            d.scale_to_fit_width(2 * r * s)

    gl1.add_updater(pulse)
    self.until(9.6)

    # ------------------------------------------------------------ beat 4: tangent gives 2P
    self.caption("Two rational points give a third. Here the tangent at P gives 2P.", run_time=0.3,
                 added=[FadeOut(eq_card)])
    self.cam(center=w(0.5, -0.95, 0), phi=55, theta=-105, zoom=1.3, run_time=2.0,
             added=[Create(beam_t, lag_ratio=0, run_time=1.2)])
    self.play(FadeIn(dot_t, scale=2.0), Flash(dot_t.get_center(), color=GRAY, line_length=0.18,
                                              flash_radius=0.2), run_time=0.25)
    self.play(Create(drop_t), run_time=0.3)
    self.play(*ignite(2), shrink(1), run_time=0.35)
    self.until(12.8)

    # ------------------------------------------------------------ beat 5: chord gives 3P
    self.orbit(0.1)
    self.caption("The line through P and 2P gives 3P.", run_time=0.3,
                 added=[dim(VGroup(beam_t, drop_t, dot_t), 0.25)])
    self.play(Create(beam_c, lag_ratio=0), run_time=1.0)
    self.play(FadeIn(dot_c, scale=2.0), Flash(dot_c.get_center(), color=GRAY, line_length=0.18,
                                              flash_radius=0.2), run_time=0.3)
    self.play(Create(drop_c), run_time=0.35)
    self.play(*ignite(3), shrink(2), run_time=0.4)
    self.until(15.6)

    # ------------------------------------------------------------ beat 6: 4P, 5P, 7P, 8P and 6P
    self.caption("From P = (0, 0): 2P, 3P, ... The multiples never repeat.", run_time=0.3,
                 added=[dim(VGroup(beam_t, drop_t, dot_t), 0.1), dim(VGroup(beam_c, drop_c, dot_c), 0.12)])
    prev = 3
    for k in (4, 5, 7, 8):
        self.play(*ignite(k), shrink(prev), run_time=0.6)
        prev = k
    self.play(GrowArrow(arrow6[0]), GrowArrow(arrow6[1]), FadeIn(tag6), FadeIn(off6),
              shrink(8), run_time=0.6)
    self.until(19.2)

    # ------------------------------------------------------------ beat 7: back to the plan view
    self.stop_orbit()
    self.caption("The fractions grow, and the list never ends.", run_time=0.3)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=2.0,
             added=[grow(5), grow(7), grow(8)])
    self.until(21.8)

    # ------------------------------------------------------------ beat 8: the carried spark
    gl1.clear_updaters()
    sp1 = sparks[1]
    self.caption("Does this endless list have a shape?", run_time=0.35,
                 added=[dim(curve, 0.5)])
    centre1 = sp1[2].get_center()
    self.play(sp1.animate.scale(1.6, about_point=centre1).shift(OUT * 0.6), run_time=0.8)
    sp1.t = 0.0

    def hover(m, dt):
        m.t += dt
        m.shift(OUT * 0.12 * math.cos(3.0 * m.t) * dt)
        m.gl.set_opacity(0.2 + 0.08 * math.sin(3.0 * m.t))

    sp1.add_updater(hover)
    self.until(23.7)


# ----------------------------------------------------------------------
# Act 2: The rank is the number of directions. (28 s)
# ----------------------------------------------------------------------
# Lattice vectors: Cholesky rows of the canonical height pairing matrices
# (computed for this film; table curves 37a1, 389a1, 5077a1).
a02_LATTICES = {
    "37a1": [[0.2261]],
    "389a1": [[0.5718, 0.0], [-0.4695, 0.6828]],
    "5077a1": [[1.1699, 0.0, 0.0], [-0.5931, 0.9237, 0.0], [-0.0341, -0.7953, 0.5977]],
}
a02_PAIRINGS = {
    "37a1": [[0.0511]],
    "389a1": [[0.3270, -0.2685], [-0.2685, 0.6867]],
    "5077a1": [[1.3686, -0.6939, -0.0398], [-0.6939, 1.2051, -0.7145], [-0.0398, -0.7145, 0.9909]],
}
a02_TORSION_11A3 = ["O", (0, 0), (0, -1), (1, 0), (1, -1)]


def act_02(self):
    rng = random.Random(2)
    C0, C1, C2, C3 = "#c8d4e6", "#35d6e6", "#f0c64a", CORAL
    SPARK, STRUCT, ARROW3 = "#ffe9b0", "#9fb37a", "#ffb59c"
    PLATE = "#14161f"

    # ---------------------------------------------------------------- data
    for key, rows in a02_LATTICES.items():
        m = np.array(rows)
        assert np.allclose(m @ m.T, np.array(a02_PAIRINGS[key]), atol=2e-3)
    v1d = np.array(a02_LATTICES["37a1"])
    v2d = np.array(a02_LATTICES["389a1"])
    v3d = np.array(a02_LATTICES["5077a1"])
    ranks = {"11a3": 0, "37a1": v1d.shape[0], "389a1": v2d.shape[0], "5077a1": v3d.shape[0]}
    assert len(a02_TORSION_11A3) == 5
    W3 = 2 * 2 * float(np.sum(np.abs(v3d[:, 0])))
    SC = 4.0 / W3                      # one common scale for all four lattices
    step1 = float(v1d[0, 0]) * SC

    def vec3(row):
        out = np.zeros(3)
        out[:len(row)] = row
        return out * SC

    # ---------------------------------------------------------------- world
    stars = VGroup()
    for _ in range(80):
        s = Dot(self.at(rng.uniform(-11, 11), rng.uniform(-6.5, 6.5), rng.uniform(-5.0, -1.5)),
                radius=rng.uniform(0.015, 0.045), color=rng.choice([INK, "#cfd8ff", "#ffe9d0"]),
                fill_opacity=rng.uniform(0.45, 1.0))
        stars.add(s)
    floor = Rectangle(width=32, height=22, stroke_width=0, fill_color="#11131c",
                      fill_opacity=0.6).move_to(self.at(0, 0, -0.03))
    haze = VGroup()
    for (x, y, col, rad, op) in [(-4.0, 1.2, "#1b1f4a", 7.6, 0.95), (4.2, -0.8, "#12403f", 7.0, 0.85),
                                 (0.0, 8.0, "#d4a27f", 5.5, 0.28)]:
        n_ring = 12
        for i in range(n_ring):
            haze.add(Circle(radius=rad * (1 - i / (n_ring + 2.0)), stroke_width=0, fill_color=col,
                            fill_opacity=op / n_ring).move_to(self.at(x, y, -0.02)))
    world = VGroup(stars, floor, haze)
    stars.add_updater(lambda m, dt: m.shift(RIGHT * 0.07 * dt))

    def add_pulse(g, ph, amp=0.22):
        g.base_w = g.width
        g.add_updater(lambda m, dt: m.scale_to_fit_width(
            m.base_w * (1 + amp * math.sin(4.0 * self.renderer.time + ph))))

    # ---------------------------------------------------------------- spark P
    sp_core = Dot(self.at(0, 0, 0.08), radius=0.1, color=SPARK)
    sp_g1 = Dot(self.at(0, 0, 0.08), radius=0.2, color=SPARK, fill_opacity=0.3)
    sp_g2 = Dot(self.at(0, 0, 0.08), radius=0.36, color=SPARK, fill_opacity=0.12)
    spark = VGroup(sp_g2, sp_g1, sp_core)
    add_pulse(sp_g2, 0.0, 0.3)

    # ---------------------------------------------------------------- rank 1: beads
    BX = -4.2
    bead_targets = {}
    beads = VGroup()
    bead_of = {}
    for n in range(-12, 13):
        bead_targets[n] = self.at(BX, n * step1, 0.05)
        if n == 0:
            continue
        b = VGroup(Dot(radius=0.11, color=C1, fill_opacity=0.2), Dot(radius=0.05, color=C1))
        b.move_to(self.at(0, 0, 0.05))
        bead_of[n] = b
        beads.add(b)
    axis1 = Line(self.at(BX, -13.5 * step1, 0.04), self.at(BX, 13.5 * step1, 0.04),
                 color=C1, stroke_width=3, stroke_opacity=0.3)
    arrow1 = Arrow(self.at(BX + 0.28, 0, 0.05), self.at(BX + 0.28, step1, 0.05), buff=0, color=C1,
                   stroke_width=6, max_tip_length_to_length_ratio=0.5,
                   max_stroke_width_to_length_ratio=60)
    tick1 = VGroup(*[Line(self.at(BX + 0.14, yy, 0.05), self.at(BX + 0.42, yy, 0.05), color=C1,
                          stroke_width=2, stroke_opacity=0.7) for yy in (0.0, step1)])
    pool1 = Ellipse(width=1.3, height=27 * step1 + 0.6, stroke_width=0, fill_color=C1,
                    fill_opacity=0.06).move_to(self.at(BX, 0, 0.0))

    space_words = Text("height space (abstract):", font_size=24, color=GRAY)
    space_math = MathTex(r"E(\mathbb{Q})\otimes\mathbb{R}", font_size=30, color=GRAY)
    space_tag = VGroup(space_words, space_math).arrange(RIGHT, buff=0.15)
    space_tag.move_to(self.at(-4.3, 3.3, 0.0))

    # ---------------------------------------------------------------- rank 0
    R0 = self.at(-5.9, 0, 0.05)
    ring0 = VGroup(*[Dot(R0 + 0.5 * np.array([math.cos(PI / 2 + k * TAU / 5),
                                              math.sin(PI / 2 + k * TAU / 5), 0.0]),
                         radius=0.08, color=C0) for k in range(len(a02_TORSION_11A3))])
    glow0 = Dot(R0, radius=0.2, color=C0, fill_opacity=0.25)
    pool0 = Circle(radius=0.5, stroke_width=0, fill_color=C0, fill_opacity=0.08).move_to(
        self.at(-5.9, 0, 0.0))

    # ---------------------------------------------------------------- rank 2: grid
    G0 = self.at(-1.2, 0, 0.05)
    g1, g2 = vec3(v2d[0]), vec3(v2d[1])
    grid_dots = []
    for n1 in range(-3, 4):
        for n2 in range(-3, 4):
            p = G0 + n1 * g1 + n2 * g2
            d = Dot(p, radius=0.06, color=C2)
            if (n1, n2) == (0, 0):
                d = Dot(p, radius=0.085, color=SPARK)
            grid_dots.append((float(np.linalg.norm(p - G0)), d))
    grid_dots.sort(key=lambda t: t[0])
    grid_pts = VGroup(*[d for _, d in grid_dots])
    grid_lines = VGroup()
    for k in range(-3, 4):
        grid_lines.add(Line(G0 + k * g2 - 3 * g1, G0 + k * g2 + 3 * g1, color=C2,
                            stroke_width=2, stroke_opacity=0.3))
        grid_lines.add(Line(G0 + k * g1 - 3 * g2, G0 + k * g1 + 3 * g2, color=C2,
                            stroke_width=2, stroke_opacity=0.3))
    grid_glow = VGroup(*[Dot(p, radius=0.15, color=C2, fill_opacity=0.25)
                         for p in (G0, G0 + g1, G0 + g2)])
    grid_arrows = VGroup(*[Arrow(G0, G0 + g, buff=0, color=C2, stroke_width=6,
                                 max_tip_length_to_length_ratio=0.38,
                                 max_stroke_width_to_length_ratio=40) for g in (g1, g2)])
    pool2 = Circle(radius=2.0, stroke_width=0, fill_color=C2, fill_opacity=0.06).move_to(
        self.at(-1.2, 0, 0.0))

    # ---------------------------------------------------------------- rank 3: crystal
    K0 = self.at(3.6, 0, 1.0)
    k1, k2, k3 = vec3(v3d[0]), vec3(v3d[1]), vec3(v3d[2])
    layers = VGroup()
    for n3 in range(-2, 3):
        layer = VGroup()
        for n1 in range(-2, 3):
            for n2 in range(-2, 3):
                if (n1, n2, n3) == (0, 0, 0):
                    continue
                d = Dot(K0 + n1 * k1 + n2 * k2 + n3 * k3, radius=0.06, color=C3,
                        fill_opacity=0.7 + 0.075 * (n3 + 2))
                d.set_stroke(ARROW3, width=4, opacity=0.22)
                layer.add(d)
        layers.add(layer)
    k_origin = Dot(K0, radius=0.1, color=SPARK)
    k_glow = Dot(K0, radius=0.22, color=SPARK, fill_opacity=0.28)
    layers[2].add(k_glow, k_origin)
    for layer in layers:
        self.camera.add_fixed_orientation_mobjects(*list(layer))
    bonds = VGroup(*[Line(K0 + n1 * k1 + n2 * k2 - 2 * k3, K0 + n1 * k1 + n2 * k2 + 2 * k3,
                          color=C3, stroke_width=2, stroke_opacity=0.28)
                     for n1 in range(-2, 3) for n2 in range(-2, 3)])
    k_arrows = VGroup()
    k_arrow_glow = VGroup()
    for kv in (k1, k2, k3):
        k_arrows.add(Line(K0, K0 + kv, color=ARROW3, stroke_width=8))
        k_arrow_glow.add(Line(K0, K0 + kv, color=ARROW3, stroke_width=18, stroke_opacity=0.2))
    pool3 = Circle(radius=2.2, stroke_width=0, fill_color=C3, fill_opacity=0.08).move_to(
        self.at(3.6, 0, 0.0))

    # ---------------------------------------------------------------- tags
    def tag(name, x, col):
        return Text(f"{name} · rank {ranks[name]}", font_size=20, color=col).move_to(
            self.at(x, -2.62, 0.0))
    tags = VGroup(tag("11a3", -5.75, C0), tag("37a1", -3.9, C1), tag("389a1", -1.2, C2),
                  tag("5077a1", 3.6, C3))

    # ---------------------------------------------------------------- card
    header = Text("Mordell–Weil (known before the paper)", font_size=20, color=GRAY)
    mw = MathTex(r"E(\mathbb{Q})", r"\simeq", r"E(\mathbb{Q})_{\mathrm{tors}}", r"\oplus",
                 r"\mathbb{Z}", r"^{r_{\mathrm{alg}}}", font_size=44, color=INK)
    mw[0].set_color(SPARK)
    mw[2].set_color(SPARK)
    mw[4].set_color(STRUCT)
    rank_lab = Text("rank", font_size=20, color=GRAY)
    slot = Integer(0, font_size=40)
    counter = VGroup(rank_lab, slot).arrange(RIGHT, buff=0.2)
    row = VGroup(mw, counter).arrange(RIGHT, buff=0.9)
    content = VGroup(header, row).arrange(DOWN, buff=0.16)
    if content.width > 12.1:
        content.scale_to_fit_width(12.1)
    plate = RoundedRectangle(corner_radius=0.15, width=content.width + 0.6,
                             height=content.height + 0.4, fill_color=PLATE, fill_opacity=0.85,
                             stroke_color=INK, stroke_opacity=0.45, stroke_width=1.5)
    plate_glow = plate.copy().set_fill(opacity=0).set_stroke(INK, width=5, opacity=0.08)
    plate.move_to(content)
    plate_glow.move_to(content)
    card = VGroup(plate_glow, plate, content)
    card.move_to(UP * 3.05)
    slot_at = slot.get_center().copy()
    counter.remove(slot)
    for part in mw:
        part.save_state()
        part.set_opacity(0)
    rank_lab.set_opacity(0)
    self.fixed(card)

    def digit(k, col):
        d = Integer(k, font_size=40, color=col).move_to(slot_at)
        return self.fixed(d)
    d0 = digit(ranks["11a3"], C0)
    d1 = digit(ranks["37a1"], C1)
    d2 = digit(ranks["389a1"], C2)
    d3 = digit(ranks["5077a1"], C3)
    steps3 = [digit(k, C3) for k in range(1, ranks["5077a1"] + 1)]
    shown = {"d": None}

    def swap(new):
        anims = []
        if shown["d"] is not None:
            anims.append(FadeOut(shown["d"]))
        anims.append(FadeIn(new))
        shown["d"] = new
        return anims

    # ================================================================ beat 1
    self.play(FadeIn(world), FadeIn(spark), run_time=0.25)
    self.headline("The rank is the number of directions.", hold=1.3, size=68, fade=0.8)
    self.until(5.0)

    # ================================================================ beat 2
    self.caption("Size of the fractions becomes distance (the canonical height).",
                 run_time=0.35, added=[FadeIn(space_tag), FadeIn(pool1)])
    sp_g2.clear_updaters()
    self.add(beads)
    self.add(spark)
    order =sorted(bead_of.keys(), key=lambda n: (abs(n), n))
    self.play(
        spark.animate.move_to(bead_targets[0]).scale(0.62),
        LaggedStart(*[bead_of[n].animate.move_to(bead_targets[n]) for n in order],
                    lag_ratio=0.05, run_time=2.2),
        Create(axis1, run_time=2.0),
        Succession(Wait(1.4), AnimationGroup(GrowArrow(arrow1), FadeIn(tick1), run_time=0.8)),
        run_time=2.2,
    )
    add_pulse(sp_g2, 0.0, 0.3)
    self.until(8.0)

    # ================================================================ beat 3
    self._card = card
    self.caption("Finitely many generators. The rank counts the independent ones. "
                 "(Known since the 1920s.)",
                 run_time=0.4, added=[FadeOut(space_tag), FadeIn(card)])
    self.play(
        LaggedStart(*[Restore(part) for part in mw], lag_ratio=0.5, run_time=1.6),
        Succession(
            AnimationGroup(LaggedStart(*[FadeIn(d, scale=0.4) for d in ring0], lag_ratio=0.15),
                           FadeIn(pool0), run_time=0.5),
            AnimationGroup(*[d.animate.move_to(R0) for d in ring0], run_time=0.8),
        ),
        run_time=1.6,
    )
    self.remove(*ring0[1:])
    dot0 = ring0[0]
    self.play(mw[5].animate.set_color(C0), rank_lab.animate.set_opacity(1), *swap(d0),
              FadeIn(glow0), dot0.animate.scale(1.15), run_time=0.5)
    add_pulse(glow0, 1.0)
    self.until(11.2)

    # ================================================================ beat 4
    self.caption("One direction: a row of beads. Two directions: a skew grid.", run_time=0.8,
                 added=[LaggedStart(*[bead_of[n].animate(rate_func=there_and_back).scale(1.9)
                                      for n in order], lag_ratio=0.03),
                        arrow1.animate(rate_func=there_and_back).set_stroke(width=10),
                        mw[5].animate.set_color(C1), *swap(d1)])
    self.play(
        FadeIn(pool2, run_time=0.8),
        Create(grid_lines, lag_ratio=0.1, run_time=1.6),
        LaggedStart(*[FadeIn(d, scale=0.3) for d in grid_pts], lag_ratio=0.04, run_time=1.6),
        Succession(Wait(0.7), AnimationGroup(*[GrowArrow(a) for a in grid_arrows],
                                             FadeIn(grid_glow), run_time=0.9)),
        run_time=1.6,
    )
    self.play(mw[5].animate.set_color(C2), *swap(d2), run_time=0.4)
    add_pulse(grid_glow[0], 2.0)
    self.until(14.6)

    # ================================================================ beat 5
    self.caption("Three directions: a crystal.", run_time=0.3, added=[FadeIn(pool3)])
    self.play(
        FadeIn(bonds, run_time=1.4),
        LaggedStart(*[FadeIn(layer, shift=OUT * 0.3) for layer in layers],
                    lag_ratio=0.3, run_time=1.4),
        run_time=1.4,
    )
    self.add(k_arrow_glow)
    self.play(Create(k_arrows), FadeIn(k_arrow_glow), mw[5].animate.set_color(C3), *swap(d3),
              run_time=0.45)
    add_pulse(k_glow, 3.0)
    self.until(17.0)

    # ================================================================ beat 6
    self.cam(center=K0, phi=62, theta=-110, zoom=2.0, run_time=2.4)
    self.until(19.4)

    # ================================================================ beat 7
    self.orbit(0.1)
    self.caption("Rank = number of independent directions. Curves and ranks: "
                 "table values (LMFDB).", run_time=0.4)
    for i in range(ranks["5077a1"]):
        self.play(Indicate(k_arrows[i], color=INK, scale_factor=1.25),
                  k_arrow_glow[i].animate(rate_func=there_and_back).set_stroke(opacity=0.6),
                  *swap(steps3[i]), run_time=0.9)
    self.until(23.4)

    # ================================================================ beat 8
    self.caption("A point, a row, a grid, a crystal: rank 0, 1, 2, 3.", run_time=0.3)
    self.stop_orbit()
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.85,
             added=[FadeIn(tags), mw[5].animate.set_color(INK)])
    self.until(25.6)

    # ================================================================ beat 9
    self._card = None
    self.caption("Is there another place where the rank leaves a trace?", run_time=0.9,
                 added=[FadeOut(card), FadeOut(shown["d"]),
                        dot0.animate(rate_func=there_and_back).scale(1.5),
                        beads.animate(rate_func=there_and_back).scale(1.05),
                        grid_pts.animate(rate_func=there_and_back).scale(1.06),
                        layers.animate(rate_func=there_and_back).scale(1.06)])
    self.until(26.7)


# ----------------------------------------------------------------------
# Act 3: Now solve the same equation modulo p. (30 s)
# ----------------------------------------------------------------------
def act_03(self):
    rng = random.Random(3)
    CYAN = "#35d6e6"
    CORAL3 = "#d97757"
    STRUCT = "#9fb37a"
    PLATE = "#14161f"
    at = self.at

    # ------------------------------------------------------------ data
    curves = {
        "37a1": dict(a2=0, a4=-1, a6=0, N=37),
        "5077a1": dict(a2=0, a4=-7, a6=6, N=5077),
    }

    def affine(name, p):
        c = curves[name]
        assert p != c["N"]
        return [(x, y) for x in range(p) for y in range(p)
                if (y * y + y - (x ** 3 + c["a2"] * x * x + c["a4"] * x + c["a6"])) % p == 0]

    def count(name, p):
        return 1 + len(affine(name, p))

    wall_primes = [2, 3, 5, 7, 11, 13, 17, 19]
    wall_pts = {p: affine("37a1", p) for p in wall_primes}
    wall_counts = [len(wall_pts[p]) + 1 for p in wall_primes]
    assert wall_counts == [5, 7, 8, 9, 17, 16, 18, 20]

    P7 = 7
    pts7 = sorted(wall_pts[P7])
    assert len(pts7) == 8
    n7 = len(pts7) + 1
    a7 = P7 + 1 - n7
    assert n7 == 9 and a7 == -1

    primes100 = [p for p in range(2, 100) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
    assert len(primes100) == 25
    row37 = [-0.71, -0.87, -0.45, -0.19, -0.75, -0.28, 0.0, 0.0, 0.21, 0.56, -0.36, -0.08, -0.7,
             0.15, -0.66, 0.07, 0.52, -0.51, 0.49, 0.53, -0.06, 0.23, -0.82, 0.21, 0.2]
    row5077 = [-0.71, -0.87, -0.89, -0.76, -0.9, -0.55, -0.49, -0.8, -0.63, -0.56, -0.18, 0.0, 0.0,
               -0.61, -0.66, -0.62, -0.72, -0.13, -0.73, -0.47, -0.82, 0.51, -0.11, 0.58, 0.3]

    def hasse(name, row):
        out = []
        for i, p in enumerate(primes100):
            if p == curves[name]["N"]:
                out.append(None)
                continue
            v = (p + 1 - count(name, p)) / (2 * math.sqrt(p))
            assert abs(v - row[i]) < 0.006 and abs(v) <= 1.0
            out.append(v)
        return out

    h37 = hasse("37a1", row37)
    h5077 = hasse("5077a1", row5077)
    assert sum(v is not None for v in h37) == 24 and sum(v is not None for v in h5077) == 25

    # ------------------------------------------------------------ world
    far = VectorizedPoint(at(0, 40, -40))
    floor = Rectangle(width=32.0, height=22.0, stroke_width=0, fill_color="#11131c",
                      fill_opacity=0.92).move_to(at(0, 4.0, -0.06))
    haze1 = Ellipse(width=13, height=7.5, stroke_width=0, fill_color="#1b1f4a",
                    fill_opacity=0.33).move_to(at(-2.2, 0.8, -0.05))
    haze2 = Ellipse(width=11, height=6.5, stroke_width=0, fill_color="#12403f",
                    fill_opacity=0.30).move_to(at(3.0, -1.0, -0.05))
    warm = VGroup(*[Line(at(-16, y, -0.04), at(16, y, -0.04), stroke_color="#d4a27f",
                         stroke_width=w, stroke_opacity=o)
                    for y in (14.8,) for w, o in ((14, 0.12), (4, 0.4))])
    stars = VGroup(*[Dot(at(rng.uniform(-9.5, 8.2), rng.uniform(-5.6, 5.6), -0.03),
                         radius=rng.uniform(0.015, 0.045), color=INK,
                         fill_opacity=rng.uniform(0.25, 0.8)) for _ in range(90)],
                   *[Dot(at(rng.uniform(-15, 15), rng.uniform(5.6, 14.5), -0.03),
                         radius=rng.uniform(0.03, 0.07), color=INK,
                         fill_opacity=rng.uniform(0.25, 0.8)) for _ in range(70)])
    world = VGroup(floor, haze1, haze2, warm, stars)
    for m in world.get_family():
        m.shade_in_3d = True
        m.z_index_group = far
    stars.add_updater(lambda m, dt: m.shift(RIGHT * 0.05 * dt))
    self.add(world)

    # ------------------------------------------------------------ curve ghost
    def w(x, y):
        return at(0.95 * (x - 0.4), 0.95 * (y + 0.5), 0.0)

    def fx(x):
        return x ** 3 - x

    def yb(x, s):
        return (-1 + s * math.sqrt(max(0.0, 1 + 4 * fx(x)))) / 2

    r1, r2, r3 = sorted(float(r.real) for r in np.roots([4, 0, -4, 1]))
    cc, hh = (r1 + r2) / 2, (r2 - r1) / 2
    oval_pts = [w(cc - hh * math.cos(a), yb(cc - hh * math.cos(a), 1 if math.sin(a) >= 0 else -1))
                for a in np.linspace(0, TAU, 61)]
    oval_pts[-1] = oval_pts[0]
    tt = math.sqrt(2.3 - r3)
    branch_pts = [w(r3 + t * t, yb(r3 + t * t, 1 if t >= 0 else -1)) for t in np.linspace(-tt, tt, 61)]

    def tube(pts):
        main = VMobject().set_points_smoothly(pts).set_stroke(CYAN, width=9, opacity=1.0)
        halo = main.copy().set_stroke(CYAN, width=22, opacity=0.22)
        return VGroup(halo, main)

    curve = VGroup(tube(oval_pts), tube(branch_pts))
    for m in curve.family_members_with_points():
        m.base_op = (m.get_fill_opacity(), m.get_stroke_opacity())
        m.set_stroke(opacity=m.base_op[1] * 0.35)
    self.add(curve)

    # ============================================================ beat 1
    self.headline("Now solve the same equation modulo p.", hold=1.5, size=68, fade=0.8)
    self.until(4.8)

    # ------------------------------------------------------------ grid p = 7
    CELL = 0.7

    def F(x, y, z=0.03):
        return at((x - 3) * CELL, (y - 3) * CELL - 0.25, z)

    def G(x, y):
        rad = 2.0 + 0.9 * math.cos(TAU * y / P7)
        return at(rad * math.cos(TAU * x / P7), rad * math.sin(TAU * x / P7),
                  1.6 + 0.9 * math.sin(TAU * y / P7))

    ts = np.linspace(0, P7, 29)
    lines = VGroup()
    twins = VGroup()
    for k in range(P7):
        for flat, tor in (([F(k, t) for t in ts], [G(k, t) for t in ts]),
                          ([F(t, k) for t in ts], [G(t, k) for t in ts])):
            lines.add(VMobject().set_points_smoothly(flat).set_stroke(BLUE, width=2.5, opacity=0.4))
            twins.add(VMobject().set_points_smoothly(tor).set_stroke(BLUE, width=3, opacity=0.7))
    dots = VGroup(*[Dot(F(x, y), radius=0.045, color=GRAY, fill_opacity=0.45)
                    for x in range(P7) for y in range(P7)])
    ticks = VGroup()
    for k in range(P7):
        ticks.add(Text(str(k), font_size=22, color=GRAY).move_to(F(k, -0.6)))
        ticks.add(Text(str(k), font_size=22, color=GRAY).move_to(F(-0.6, k)))
    gridrest = VGroup(dots, ticks)

    def spark(pos, col, r=0.11):
        return VGroup(Dot(pos, radius=r * 2.3, color=col, fill_opacity=0.25),
                      Dot(pos, radius=r, color=col, fill_opacity=1.0))

    sparks = [spark(F(x, y, 0.08), CYAN) for (x, y) in pts7]

    def frag(pts, i):
        return VMobject().set_points_smoothly(pts[i:i + 5]).set_stroke(CYAN, width=9)

    frags = [frag(oval_pts, i) for i in (4, 24, 44)] + [frag(branch_pts, i) for i in (3, 15, 27, 39, 52)]
    frags.sort(key=lambda m: (m.get_center()[0], m.get_center()[1]))

    o_pos = at(-4.3, 2.0, 0.08)
    o_tag = Text("O", font_size=26, color=INK).next_to(o_pos, RIGHT, buff=0.3)
    o_grp = VGroup(*spark(o_pos, INK), o_tag)
    o_note = Text("the point at infinity", font_size=20, color=GRAY).next_to(o_pos, DOWN, buff=0.35)

    # ============================================================ beat 2
    self.caption(f"Modulo {P7} the curve becomes a finite set of points.", run_time=0.4,
                 added=[dim(curve, 1.0)])
    self.add(*frags)
    self.play(FadeOut(curve), FadeIn(lines), FadeIn(gridrest),
              *[ReplacementTransform(f, s) for f, s in zip(frags, sparks)],
              FadeIn(o_grp), FadeIn(o_note), run_time=2.1)
    self.until(8.0)

    # ============================================================ beat 3
    walker = Dot(F(4, 5, 0.08), radius=0.09, color=INK)
    counter = Integer(0, font_size=72, color=CYAN).move_to(at(5.4, 0.2))
    c_label = Text("points", font_size=24, color=GRAY).move_to(at(5.4, -0.55))
    self.caption("Count the points. Compare with p + 1.", run_time=0.4, added=[FadeIn(walker)])
    self.play(walker.animate.move_to(F(6.6, 5, 0.08)).set_opacity(0.0), run_time=0.4, rate_func=linear)
    walker.move_to(F(-0.6, 5, 0.08))
    self.play(walker.animate.move_to(F(1, 5, 0.08)).set_opacity(1.0), run_time=0.4, rate_func=linear)

    def card_body(header, tex, extra=None):
        head = Text(header, font_size=22, color=GRAY)
        core = VGroup(extra, tex) if extra is not None else tex
        return VGroup(head, core).arrange(DOWN, buff=0.14)

    ap = MathTex("a_p", "=", "p", "+", "1", "-", r"\#E(\mathbb{F}_p)", color=INK, font_size=44)
    ap[0].set_color(BLUE)
    ap[2].set_color(BLUE)
    ap[6].set_color(CYAN)
    self.card(card_body("at a good prime p", ap), run_time=0.6,
              added=[FadeIn(counter), FadeIn(c_label)])
    for k, s in enumerate(sparks, start=1):
        counter.set_value(k)
        self.play(s.animate.scale(1.9), run_time=0.13, rate_func=there_and_back)
    counter.set_value(len(sparks) + 1)
    assert counter.get_value() == n7
    self.play(o_grp[0].animate.scale(2.2), o_grp[1].animate.scale(1.8), run_time=0.25,
              rate_func=there_and_back)
    self.until(11.2)

    # ============================================================ beat 4
    parts = [f"a_{P7}", "=", str(P7), "+", "1", "-", str(n7), "=", str(a7)]
    a7tex = MathTex(*parts, color=INK, font_size=44)
    a7tex[0].set_color(BLUE)
    a7tex[2].set_color(BLUE)
    a7tex[6].set_color(CYAN)
    a7tex[8].set_color(BLUE)
    self.caption("Nine points, one more than p + 1: the error is −1.", run_time=0.4,
                 added=[FadeOut(walker)])
    self.card(card_body(f"at the good prime p = {P7}", a7tex, glow(a7tex[8], BLUE)), run_time=0.8)
    self.play(counter.animate.scale(1.15), run_time=0.6, rate_func=there_and_back)
    self.until(13.4)

    # ============================================================ beat 5
    torus = Surface(lambda u, v: G(P7 * u / TAU, P7 * v / TAU), u_range=[0, TAU], v_range=[0, TAU],
                    resolution=(28, 14), fill_color="#2a3180", fill_opacity=0.4,
                    checkerboard_colors=False, stroke_color=BLUE, stroke_width=0.5)
    torus.set_stroke(BLUE, width=0.6, opacity=0.3)
    self.caption("Modulo p the grid wraps around. (A picture of the grid, not the group.)",
                 run_time=0.4)
    self.cam(center=at(0, 0, 1.6), phi=60, theta=-105, zoom=1.2, run_time=2.6, added=[
        *[Transform(a, b) for a, b in zip(lines, twins)],
        *[s.animate.move_to(G(x, y)) for s, (x, y) in zip(sparks, pts7)],
        o_grp.animate.move_to(at(0, 0, 3.55)),
        FadeOut(o_note), FadeOut(gridrest), FadeOut(counter), FadeOut(c_label),
        FadeIn(torus, rate_func=squish_rate_func(smooth, 0.55, 1.0)),
    ])
    self.until(16.4)

    # ============================================================ beat 6
    self.orbit(rate=0.1)
    self.play(LaggedStart(*[s.animate(rate_func=there_and_back).scale(1.9) for s in sparks],
                          lag_ratio=0.15), run_time=2.4)
    self.until(19.0)

    # ============================================================ beat 7
    self.stop_orbit()
    xs = [-4.8, -1.6, 1.6, 4.8]
    row_y = [1.75, -1.15]
    centres = {p: at(xs[i % 4], row_y[i // 4]) for i, p in enumerate(wall_primes)}
    slot7 = centres[P7]
    self.caption("One prime, one count. Now many primes.", run_time=0.4)
    leaving = [torus, lines, o_grp] + sparks
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.6,
             added=[FadeOut(m, scale=0.3, target_position=slot7) for m in leaving] + self._card_out())
    self.until(21.0)

    # ============================================================ beat 8
    def tile(p):
        c = centres[p]
        sq = Square(side_length=2.2, stroke_color=BLUE, stroke_width=1.5, stroke_opacity=0.6,
                    fill_color=PLATE, fill_opacity=0.7).move_to(c)
        rad = min(0.09, 0.7 / p)
        ds = VGroup(*[VGroup(Dot(c + np.array([((x + 0.5) / p - 0.5) * 2.0, ((y + 0.5) / p - 0.5) * 2.0, 0.03]),
                                 radius=rad * 2.0, color=CYAN, fill_opacity=0.22),
                             Dot(c + np.array([((x + 0.5) / p - 0.5) * 2.0, ((y + 0.5) / p - 0.5) * 2.0, 0.04]),
                                 radius=rad, color=CYAN))
                      for (x, y) in wall_pts[p]])
        o = Dot(c + np.array([0, 1.1 + 0.14, 0.03]), radius=0.06, color=INK)
        n = len(wall_pts[p]) + 1
        tag = VGroup(MathTex(f"p = {p}", color=BLUE, font_size=32),
                     Text(f"{n} points", font_size=24, color=CYAN)).arrange(RIGHT, buff=0.3)
        tag.move_to(c + np.array([0, -1.1 - 0.27, 0]))
        return VGroup(sq, ds, o, tag)

    tiles = {p: tile(p) for p in wall_primes}
    order = [P7] + [p for p in wall_primes if p != P7]
    self.caption("Eight primes, eight counts. Computed for this film.", run_time=0.4)
    self.play(LaggedStart(*[FadeIn(tiles[p], scale=0.6) for p in order], lag_ratio=0.2), run_time=2.4)
    self.until(24.2)

    # ============================================================ beat 9
    BY, BH = -0.45, 2.2

    def vy(v):
        return BY + BH * v

    def slot(i):
        return -5.6 + 11.2 * i / 24

    rect = Rectangle(width=12.0, height=2 * BH, stroke_width=0, fill_color="#a8c4e6",
                     fill_opacity=0.08).move_to(at(0, BY, 0.02))
    edges = VGroup()
    for v in (1, -1):
        edges.add(Line(at(-6, vy(v), 0.02), at(6, vy(v), 0.02), stroke_color=INK, stroke_width=10,
                       stroke_opacity=0.12))
        edges.add(Line(at(-6, vy(v), 0.02), at(6, vy(v), 0.02), stroke_color=INK, stroke_width=3,
                       stroke_opacity=0.75))
    zero = DashedLine(at(-6, vy(0), 0.02), at(6, vy(0), 0.02), stroke_color=GRAY, stroke_width=1.5,
                      stroke_opacity=0.5, dash_length=0.12)
    etags = VGroup(MathTex("1", color=INK, font_size=34).move_to(at(-6.35, vy(1))),
                   MathTex("-1", color=INK, font_size=34).move_to(at(-6.4, vy(-1))),
                   MathTex("0", color=GRAY, font_size=28).move_to(at(-6.35, vy(0))))
    bad_i = primes100.index(curves["37a1"]["N"])
    bad_tag = Text(f"{primes100[bad_i]}: bad prime, no light", font_size=20, color=GRAY)
    bad_tag.move_to(at(slot(bad_i), vy(0.83)))
    bad_line = DashedLine(at(slot(bad_i), vy(0.76)), at(slot(bad_i), vy(0.05)), stroke_color=GRAY,
                          stroke_width=1.5, stroke_opacity=0.6, dash_length=0.08)
    legend = Text("cyan: 37a1 (rank 1)  ·  coral: 5077a1 (rank 3)  ·  computed for this film",
                  font_size=20, color=GRAY)
    legend.move_to(at(0, vy(1) + 0.27, 0)).align_to(at(6.0, 0, 0), RIGHT)
    band = VGroup(rect, zero, edges, etags, bad_tag, bad_line, legend)

    lights = VGroup()
    cyan_pos = {}
    values = []
    for i in range(25):
        if h37[i] is not None:
            pos = at(slot(i), vy(h37[i]), 0.05)
            cyan_pos[i] = pos
            lights.add(spark(pos, CYAN, r=0.08))
            values.append(("c", h37[i]))
        pos = at(slot(i) + 0.12, vy(h5077[i]), 0.05)
        lights.add(spark(pos, CORAL3, r=0.08))
        values.append(("r", h5077[i]))
    assert len(lights) == 49

    self.caption("The error a_p never leaves this band (Hasse). It looks like noise.", run_time=0.4)
    self.play(*[FadeOut(tiles[p], scale=0.05, target_position=cyan_pos[i])
                for i, p in enumerate(wall_primes)], FadeIn(band), run_time=0.8)
    hs = MathTex("|a_p|", r"\le", r"2\sqrt{p}", color=INK, font_size=44)
    hs[0].set_color(BLUE)
    hs[2].set_color(STRUCT)
    if len(hs[2]) == 3:
        max(hs[2], key=lambda g: g.get_center()[0]).set_color(BLUE)
    self.card(card_body("Hasse (known before the paper)", hs), run_time=1.6,
              added=[LaggedStart(*[FadeIn(l, scale=2.5) for l in lights], lag_ratio=0.04)])
    self.add(lights)
    phases = [rng.uniform(0, TAU) for _ in lights]
    clock = [0.0]

    def twinkle(m, dt):
        clock[0] += dt
        for ph, l in zip(phases, m):
            k = 0.5 + 0.5 * math.sin(5.0 * clock[0] + ph)
            l[1].set_fill(opacity=0.6 + 0.4 * k)
            l[0].set_fill(opacity=0.12 + 0.2 * k)

    lights.add_updater(twinkle)
    self.until(27.6)

    # ============================================================ beat 10
    self.caption("What could this noise know about the crystal?", run_time=0.4)
    low = [l for l, (kind, v) in zip(lights, values) if kind == "r" and v < -0.6]
    self.play(*[l.animate.scale(1.9) for l in low], run_time=0.7, rate_func=there_and_back)
    self.until(28.8)


# ----------------------------------------------------------------------
# Act 4: The counts carry a signal. (29 s)
# ----------------------------------------------------------------------
def act_04(self):
    rng = random.Random(4)
    at = self.at
    C0, C1, C2, C3 = "#c8d4e6", "#35d6e6", "#f0c64a", CORAL
    COLS = [C0, C1, C2, C3]
    NAMES = ["11a3", "37a1", "389a1", "5077a1"]
    PLATE = "#14161f"
    SPARK = "#ffe9b0"

    def regroup(group, *parts):
        self.remove(*parts)
        self.add(group)

    # ------------------------------------------------------------ data (computed for this film)
    XG = [10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000, 300000]
    PROD = [
        [5.95, 6.38, 6.49, 6.1, 5.73, 6.75, 6.24, 6.49, 6.12, 6.14],
        [12.0, 20.14, 30.57, 46.48, 45.68, 60.29, 74.75, 89.79, 92.32, 100.31],
        [16.71, 53.55, 151.43, 186.21, 328.63, 375.51, 637.89, 665.9, 827.97, 825.34],
        [20.0, 134.93, 435.74, 623.11, 1829.64, 2086.8, 3096.49, 5244.28, 6800.69, 9819.88],
    ]
    TG = [k / 10 for k in range(-8, 17)]
    LG = [
        [0.036, 0.0577, 0.0817, 0.1074, 0.1347, 0.1633, 0.1929, 0.2231, 0.2538, 0.2848, 0.3158,
         0.3466, 0.377, 0.407, 0.4364, 0.4651, 0.4929, 0.52, 0.546, 0.5712, 0.5953, 0.6185,
         0.6406, 0.6618, 0.6819],
        [-0.0586, -0.0768, -0.0869, -0.089, -0.0836, -0.0712, -0.0526, -0.0286, 0.0, 0.0323,
         0.0676, 0.1051, 0.1441, 0.184, 0.2243, 0.2645, 0.3044, 0.3435, 0.3816, 0.4185, 0.4541,
         0.4882, 0.5208, 0.5518, 0.5812],
        [0.3417, 0.3374, 0.2831, 0.21, 0.1376, 0.077, 0.0333, 0.008, 0.0, 0.0071, 0.0267, 0.056,
         0.0925, 0.1338, 0.1781, 0.2239, 0.2701, 0.3157, 0.3601, 0.4028, 0.4436, 0.4823, 0.5188,
         0.553, 0.585],
        [-2.1155, -1.5384, -0.936, -0.4921, -0.2206, -0.0797, -0.0199, -0.0021, 0.0, 0.0014,
         0.0096, 0.0268, 0.0531, 0.0868, 0.1261, 0.1691, 0.2142, 0.26, 0.3056, 0.3503, 0.3934,
         0.4346, 0.4738, 0.5109, 0.5457],
    ]
    LMIN, LMAX = -0.45, 0.75
    assert all(len(r) == 10 for r in PROD) and all(len(r) == 25 for r in LG)
    assert TG[8] == 0.0 and LG[1][8] == 0.0 and LG[2][8] == 0.0 and LG[3][8] == 0.0

    # ------------------------------------------------------------ world
    floor = Rectangle(width=44, height=22, stroke_width=0, fill_color="#11131c",
                      fill_opacity=0.92).move_to(at(0, 2, -0.03))
    haze1 = Ellipse(width=18, height=9, stroke_width=0, fill_color="#1b1f4a",
                    fill_opacity=0.30).move_to(at(-3, 1, -0.02))
    haze2 = Ellipse(width=15, height=7, stroke_width=0, fill_color="#12403f",
                    fill_opacity=0.26).move_to(at(4.5, -1, -0.02))
    sky = Rectangle(width=44, height=11, stroke_width=0).set_fill(
        color=["#12403f", "#1b1f4a"], opacity=0.4).move_to(at(0, 18.5, 0))
    sky.rotate(PI / 2, axis=RIGHT, about_point=at(0, 13, 0))
    warm = VGroup(
        Line(at(-22, 12.9, 0.03), at(22, 12.9, 0.03), stroke_color="#d4a27f", stroke_width=12,
             stroke_opacity=0.12),
        Line(at(-22, 12.9, 0.03), at(22, 12.9, 0.03), stroke_color="#d4a27f", stroke_width=3,
             stroke_opacity=0.5))
    stars = VGroup()
    for _ in range(55):
        stars.add(Dot(at(rng.uniform(-20, 20), 12.8, rng.uniform(0.6, 10.5)),
                      radius=rng.uniform(0.025, 0.06), color=INK,
                      fill_opacity=rng.uniform(0.35, 0.9)))
    for _ in range(45):
        stars.add(Dot(at(rng.uniform(-8, 8), rng.uniform(-4.5, 9), -0.01),
                      radius=rng.uniform(0.015, 0.03), color=INK,
                      fill_opacity=rng.uniform(0.15, 0.4)))
    stars.add_updater(lambda m, dt: m.shift(RIGHT * 0.07 * dt))
    self.add(floor, haze1, haze2, sky, warm, stars)

    # ------------------------------------------------------------ prime lights (carried object)
    primes = [p for p in range(2, 100) if all(p % q for q in range(2, int(math.isqrt(p)) + 1))]
    assert len(primes) == 25

    def lx(p):
        return -6 + 12 * math.log(p) / math.log(100)

    LY = -2.85
    laxis = Line(at(-6.2, LY, 0.03), at(6.2, LY, 0.03), stroke_color=BLUE, stroke_width=2,
                 stroke_opacity=0.45)
    lglow = VGroup(*[Dot(at(lx(p), LY, 0.04), radius=0.17, color=BLUE, fill_opacity=0.22)
                     for p in primes])
    lights = VGroup(*[Dot(at(lx(p), LY, 0.05), radius=0.07, color=BLUE) for p in primes])
    ltags = VGroup(*[Text(str(p), font_size=18, color=BLUE).move_to(at(lx(p), LY + 0.23, 0.05))
                     for p in primes[:5]])
    self.add(laxis, lglow, lights, ltags)

    # ============================================================ beat 1: headline (2.0 -> 4.8)
    self.headline("The counts carry a signal.", hold=1.5, size=68, fade=0.8)
    self.until(4.8)

    # ------------------------------------------------------------ the experiment plot
    X0, X1, Y0, YH = -5.7, 4.4, -2.5, 4.2

    def px(x):
        return X0 + (X1 - X0) * (math.log(x) - math.log(10)) / (math.log(300000) - math.log(10))

    def py(v):
        return Y0 + YH * (math.log(v) - math.log(4)) / (math.log(12000) - math.log(4))

    axes = VGroup(
        Line(at(X0, Y0, 0.03), at(X1 + 0.1, Y0, 0.03), stroke_color=GRAY, stroke_width=2),
        Line(at(X0, Y0, 0.03), at(X0, Y0 + YH, 0.03), stroke_color=GRAY, stroke_width=2))
    for k in range(1, 5):
        v = 10 ** k
        axes.add(Line(at(X0, py(v), 0.03), at(X1, py(v), 0.03), stroke_color=GRAY,
                      stroke_width=1.5, stroke_opacity=0.25))
        axes.add(Text(str(v), font_size=16, color=GRAY).next_to(at(X0, py(v), 0.03), LEFT,
                                                                 buff=0.1))
    axes.add(Text("log x", font_size=18, color=GRAY).move_to(at(X1 + 0.55, Y0 - 0.01, 0.03)))
    axes.add(Text("product (log scale)", font_size=22, color=GRAY).move_to(
        at(X0 + 1.45, 1.45, 0.03)))
    axes.add(Text("computed for this film", font_size=22, color=GRAY).move_to(
        at(X0 + 1.6, 1.08, 0.03)))

    lines, lglows, pdots, etags = VGroup(), VGroup(), VGroup(), VGroup()
    for i in range(4):
        pts = [at(px(x), py(v), 0.04) for x, v in zip(XG, PROD[i])]
        ln = VMobject().set_points_as_corners(pts).set_stroke(COLS[i], width=7)
        gl = VMobject().set_points_as_corners(pts).set_stroke(COLS[i], width=16, opacity=0.18)
        lines.add(ln)
        lglows.add(gl)
        pdots.add(VGroup(*[Dot(q, radius=0.065, color=COLS[i]) for q in pts]))
        tag = Text(f"{NAMES[i]}  {PROD[i][-1]:.2f}", font_size=22, color=COLS[i])
        tag.next_to(pts[-1], RIGHT, buff=0.18)
        etags.add(tag)
    plot = VGroup(axes, lglows, lines, pdots, etags)

    fplate = RoundedRectangle(width=11.8, height=1.95, corner_radius=0.15, fill_color=PLATE,
                              fill_opacity=0.8, stroke_color=INK, stroke_width=1.5,
                              stroke_opacity=0.45).move_to(at(0, 2.825, 0.02))
    FY, HY = 2.65, 3.56

    def fit(m, w, h=1.25):
        m.scale_to_fit_width(w)
        if m.height > h:
            m.scale_to_fit_height(h)
        return m

    f08 = MathTex(r"\prod_{p \le x,\ p \nmid N}", r"\frac{\#E(\mathbb{F}_p)}{p}", r"\sim", r"C",
                  r"(\log x)", r"^{r_{\mathrm{alg}}}", r"\quad (C > 0)", color=INK)
    fit(f08, 8.0).move_to(at(0, FY, 0.04))
    f08[0].set_color(BLUE)
    f08[1].set_color(BLUE)
    f08[3].set_color(GRAY)
    f08[6].set_color(GRAY)
    head08 = Text("conjectured from experiment (Birch and Swinnerton-Dyer)", font_size=22,
                  color=GRAY).move_to(at(0, HY, 0.04))

    # ============================================================ beat 2: the experiment (-> 8.4)
    self.caption("An experiment: higher rank, more points modulo p. Computed for this film.",
                 run_time=0.4, added=[FadeIn(axes), FadeIn(fplate)])
    self.play(*[Create(l, run_time=2.2, rate_func=linear) for l in lines],
              *[Create(g, run_time=2.2, rate_func=linear) for g in lglows],
              Write(f08, run_time=1.6), FadeIn(head08, run_time=1.0))
    self.play(LaggedStart(*[FadeIn(d, scale=1.6) for d in pdots], lag_ratio=0.15),
              LaggedStart(*[FadeIn(t, shift=RIGHT * 0.2) for t in etags], lag_ratio=0.15),
              run_time=0.6)
    self.until(8.4)

    # ============================================================ beat 3: zoom into the exponent (-> 10.2)
    rest08 = VGroup(f08[0], f08[1], f08[2], f08[3], f08[4], f08[6], head08)
    expo = f08[5]
    eglow = glow(expo, INK)
    self.caption("Conjectured from experiment: that power is the rank.", run_time=0.4,
                 added=[dim(rest08, 0.3), FadeIn(eglow)])

    def flick(m, a):
        k = min(3, int(a * 4))
        m.set_color(COLS[k])
        for i, l in enumerate(lines):
            l.set_stroke(width=13 if i == k else 7)

    self.zoom_to(expo.get_center(), zoom=2.0, run_time=1.4,
                 added=[UpdateFromAlphaFunc(expo, flick, rate_func=linear)])
    self.until(10.2)

    # ============================================================ beat 4: pull back (-> 11.6)
    self.pull_back(run_time=1.2, added=[dim(rest08, 1.0), expo.animate.set_color(INK),
                                        FadeOut(eglow),
                                        *[l.animate.set_stroke(width=7) for l in lines]])
    self.until(11.6)

    # ============================================================ beat 5: the Euler product (-> 14.0)
    f09 = MathTex(r"L(E, s)", r"=", r"\prod_{p \nmid N}",
                  r"\left(1 - a_p p^{-s} + p^{1-2s}\right)^{-1}", r"\prod_{p \mid N}",
                  r"\left(1 - a_p p^{-s}\right)^{-1}", color=BLUE)
    f09[1].set_color(INK)
    fit(f09, 11.0).move_to(at(0, FY, 0.04))
    head09 = Text("for Re s > 3/2", font_size=22, color=GRAY).move_to(at(0, HY, 0.04))
    g09 = glow(f09[3], BLUE)
    regroup(plot, axes, *lines, *lglows, *pdots, *etags)
    self.caption("One function built from all the point counts.", run_time=0.8,
                 added=[FadeOut(f08), FadeOut(head08), FadeIn(f09), FadeIn(head09),
                        dim(plot, 0.4)])
    part = f09[3]
    xa, xb, yb = part.get_left()[0] + 0.2, part.get_right()[0] - 0.2, part.get_bottom()[1] - 0.06
    threads = VGroup()
    for k, d in enumerate(lights):
        end = np.array([xa + (xb - xa) * k / (len(lights) - 1), yb, d.get_center()[2]])
        threads.add(Line(d.get_center(), end, stroke_color=BLUE, stroke_width=2,
                         stroke_opacity=0.4))
    self.play(LaggedStart(*[Create(t) for t in threads], lag_ratio=0.04), FadeIn(g09),
              run_time=0.9)
    self.until(14.0)

    # ============================================================ beat 6: the factor at s = 1 (-> 16.2)
    f10 = MathTex(r"1", r"-", r"a_p/p", r"+", r"1/p", r"=", r"\#E(\mathbb{F}_p)/p", color=BLUE)
    f10[5].set_color(INK)
    f10[6].set_color(C1)
    fit(f10, 7.0, 0.8).move_to(at(0, FY, 0.04))
    head10 = Text("the reciprocal factor at s = 1", font_size=22, color=GRAY).move_to(
        at(0, HY, 0.04))
    g10 = glow(f10[6], C1)
    lit = f09[3].copy()
    self.caption("At s = 1 each factor is a point count over p.", run_time=1.4,
                 added=[ReplacementTransform(lit, f10), FadeOut(f09), FadeOut(g09),
                        FadeOut(threads), FadeOut(head09), FadeIn(head10)])
    self.play(FadeIn(g10), run_time=0.3)
    self.until(16.2)

    # ------------------------------------------------------------ the L plane (flat, then stood up)
    BASE = at(0, -2.5, 0)

    def fx(t):
        return -5.5 + 11 * (t + 0.8) / 2.4

    def fy(v):
        return -2.5 + 4.5 * (v - LMIN) / (LMAX - LMIN)

    glass = Rectangle(width=11, height=4.5, fill_color="#a8c4e6", fill_opacity=0.07,
                      stroke_color="#a8c4e6", stroke_width=3, stroke_opacity=0.7).move_to(
        at(0, -0.25, 0))
    zero = Line(at(-5.5, fy(0), 0), at(5.5, fy(0), 0), stroke_color=GRAY, stroke_width=2.5)
    th_a, th_b = at(fx(0), -2.5, 0), at(fx(0), 2.0, 0)
    thread1 = VGroup(Line(th_a, th_b, stroke_color=INK, stroke_width=9, stroke_opacity=0.15),
                     Line(th_a, th_b, stroke_color=INK, stroke_width=3))
    tag_s1 = Text("s = 1", font_size=22, color=INK).move_to(at(fx(0) - 0.55, -2.26, 0))
    tag_zero = Text("L = 0", font_size=20, color=GRAY).move_to(at(4.9, fy(0) - 0.22, 0))
    tag_real = Text("real s only · computed for this film", font_size=20, color=GRAY)
    tag_real.move_to(at(5.5 - tag_real.width / 2 - 0.2, -2.26, 0))
    static = VGroup(glass, zero, thread1, tag_s1, tag_zero, tag_real)

    curves, cglows = VGroup(), VGroup()
    for i in range(4):
        pts, prev_in = [], True
        for k, (t, v) in enumerate(zip(TG, LG[i])):
            inside = LMIN <= v <= LMAX
            if k > 0 and inside != prev_in:
                v0, t0 = LG[i][k - 1], TG[k - 1]
                edge = LMIN if min(v, v0) < LMIN else LMAX
                tc = t0 + (t - t0) * (edge - v0) / (v - v0)
                pts.append(at(fx(tc), fy(edge), 0))
            if inside:
                pts.append(at(fx(t), fy(v), 0))
            prev_in = inside
        c = VMobject().set_points_smoothly(pts).set_stroke(COLS[i], width=8)
        g = VMobject().set_points_smoothly(pts).set_stroke(COLS[i], width=18, opacity=0.18)
        curves.add(c)
        cglows.add(g)

    ref = Text("order 0", font_size=48)
    k_txt = 0.17 / ref.height
    row_txt = [f"order 0 · L(E,1) = {LG[0][8]:.4f}", "order 1", "order 2", "order 3"]
    legend = VGroup()
    for i in range(4):
        r = Text(row_txt[i], font_size=48, color=COLS[i]).scale(k_txt)
        r.move_to(at(0, fy(-0.115 - 0.07 * i), 0))
        r.align_to(at(fx(0) + 0.35, 0, 0), LEFT)
        legend.add(r)
    inflect = curves[3].copy().set_stroke(C3, width=26, opacity=0.28)
    mirror = VGroup(*[c.copy().set_stroke(opacity=0.16) for c in curves])
    Lall = VGroup(static, cglows, curves, legend)
    for m in (Lall, inflect):
        m.rotate(PI / 2, axis=RIGHT, about_point=BASE)
    mirror.rotate(-PI / 2, axis=RIGHT, about_point=BASE)

    def stand(t, v):
        return at(fx(t), -2.5, 4.5 * (v - LMIN) / (LMAX - LMIN))

    CEN = at(0, -2.5, 2.2)
    K = stand(0.08, 0.02)

    ran_tex = MathTex(r"r_{\mathrm{an}}", r"=", r"\mathrm{ord}_{s=1}", r"L(E, s)", color=INK,
                      font_size=44)
    ran_tex[3].set_color(BLUE)
    card_ran = VGroup(Text("the analytic rank", font_size=20, color=GRAY),
                      VGroup(glow(ran_tex[2], INK), ran_tex)).arrange(DOWN, buff=0.14)

    # ============================================================ beat 7: tilt to the L graphs (-> 19.2)
    regroup(plot, plot)
    self.caption("Four real graphs of L(E, s) near s = 1. Computed for this film.", run_time=0.3,
                 added=[FadeOut(plot), FadeOut(f10), FadeOut(g10), FadeOut(fplate),
                        FadeOut(head10)])
    self.card(card_ran, run_time=0.3)
    self.cam(center=CEN, phi=58, theta=-72, zoom=1.1, run_time=2.4,
             added=[FadeIn(static), FadeIn(mirror),
                    *[Create(c, rate_func=linear) for c in curves],
                    *[Create(g, rate_func=linear) for g in cglows]])
    self.until(19.2)

    # ============================================================ beat 8: into s = 1 (-> 21.8)
    self.orbit(0.08)
    self.caption("Order 0, 1, 2, 3: each touches zero flatter than the last.", run_time=0.3)
    self.cam(center=K, phi=58, theta=-100, zoom=2.2, run_time=2.3,
             added=[LaggedStart(*[
                 AnimationGroup(FadeIn(legend[i], shift=RIGHT * 0.25),
                                curves[i].animate(rate_func=there_and_back).set_stroke(width=17))
                 for i in range(4)], lag_ratio=0.45)])
    regroup(Lall, static, *curves, *cglows, *legend)
    self.until(21.8)

    # ============================================================ beat 9: orbit on the contacts (-> 23.0)
    self.orbit(0.08)
    self.caption("The order of the zero at s = 1 is the analytic rank.", run_time=0.35,
                 added=[FadeIn(inflect)])
    self.until(23.0)

    # ============================================================ beat 10: pull back in 3D (-> 24.6)
    self.cam(center=CEN, phi=58, theta=-80, zoom=1.1, run_time=1.4)
    self.orbit(0.08)
    self.until(24.6)

    # ============================================================ beat 11: fold down, the conjecture (-> 27.8)
    conj = MathTex(r"r_{\mathrm{alg}}", r"=", r"r_{\mathrm{an}}", color=INK, font_size=56)
    conj[0].set_color(SPARK)
    conj[2].set_color(BLUE)
    card_conj = VGroup(Text("rank conjecture (Birch and Swinnerton-Dyer)", font_size=20,
                            color=GRAY), conj).arrange(DOWN, buff=0.14)
    self.caption("Birch and Swinnerton-Dyer conjectured: the two ranks are equal.", run_time=0.3,
                 added=[FadeOut(inflect), FadeOut(mirror)])
    self.pull_back(run_time=2.0,
                   added=[Rotate(Lall, -PI / 2, axis=RIGHT, about_point=BASE)])
    wave = LaggedStart(*[
        AnimationGroup(d.animate(rate_func=there_and_back).scale(2.2),
                       g.animate(rate_func=there_and_back).scale(1.8))
        for d, g in zip(lights, lglow)], lag_ratio=0.06)
    self.card(card_conj, run_time=0.8, added=[dim(Lall, 0.4), wave])
    self.until(27.8)


# ----------------------------------------------------------------------
# Act 5: Weigh every prime power with a triangle. (34 s)
# ----------------------------------------------------------------------
def act_05(self):
    rng = random.Random(5)
    GREEN_W = "#a8e6a1"      # the triangle weight
    OVER = "#d8ffd0"         # the overlap
    ORANGE = "#ff8c1a"       # A > 0
    VIOLET = "#9a6bff"       # A < 0
    PLATE = "#14161f"
    k = 1.2                  # world units per unit of u
    L = 4.5                  # the window for the whole act
    BASE_Y = -2.0

    def at(x, y, z=0.0):
        return self.at(x, y, z)

    def pl(x, h):
        """Point of the upright plane: x along u, h above the base line."""
        return at(x, BASE_Y, h)

    def stand(mob, x, h):
        mob.rotate(PI / 2, axis=RIGHT)
        mob.move_to(pl(x, h))
        return mob

    def quad(x0, x1, h0, h1):
        return [pl(x0, h0), pl(x1, h0), pl(x1, h1), pl(x0, h1), pl(x0, h0)]

    # ------------------------------------------------------------ data
    def count_points(p):
        n = 1  # the point O
        for x in range(p):
            for y in range(p):
                if (y * y + y - (x ** 3 - x)) % p == 0:
                    n += 1
        return n

    N_COND = 37
    bound = float(np.exp(L))
    primes = [p for p in range(2, int(bound) + 1)
              if all(p % d for d in range(2, int(math.isqrt(p)) + 1))]
    good = [p for p in primes if p != N_COND]
    counts = {p: count_points(p) for p in good}
    assert [counts[p] for p in (2, 3, 5, 7, 11, 13, 17, 19)] == [5, 7, 8, 9, 17, 16, 18, 20]
    ap = {p: p + 1 - counts[p] for p in good}
    A = {}
    for p in good:
        prev2, prev1 = 2, ap[p]
        j = 1
        while p ** j < bound:
            A[(p, j)] = prev1
            prev2, prev1 = prev1, ap[p] * prev1 - p * prev2
            j += 1
    assert A[(2, 1)] == -2 and A[(2, 2)] == 0 and A[(2, 3)] == 4
    assert A[(3, 2)] == 3 and A[(5, 2)] == -6 and A[(7, 2)] == -13
    items = sorted(
        [dict(p=p, j=j, u=j * float(np.log(p)), A=a,
              h=abs(a) * float(np.log(p)) / p ** j) for (p, j), a in A.items()],
        key=lambda d: d["u"])
    NI = len(items)
    c_scale = 2.2 / max(d["h"] for d in items)
    partial = []
    s = 0.0
    for d in items:
        s += -(2.0 / L ** 2) * (L - d["u"]) * d["A"] * float(np.log(d["p"])) / d["p"] ** d["j"]
        partial.append(s)
    s_final = partial[-1]
    L_grid = np.arange(4, 27) / 2
    TL_37a1 = [1.081, 1.08, 1.149, 1.147, 1.143, 1.143, 1.133, 1.128, 1.124, 1.111, 1.11,
               1.102, 1.101, 1.096, 1.091, 1.09, 1.082, 1.083, 1.077, 1.076, 1.073, 1.07, 1.069]
    assert abs(s_final - TL_37a1[int(np.where(L_grid == L)[0][0])]) < 0.003
    s_max = max(partial)

    # ------------------------------------------------------------ world
    floor = Rectangle(width=34, height=26, stroke_width=0, fill_color="#11131c",
                      fill_opacity=1.0).move_to(at(0, 3, -0.08))
    haze1 = Ellipse(width=17, height=10, stroke_width=0, fill_color="#1b1f4a",
                    fill_opacity=0.45).move_to(at(-4, 1.5, -0.07))
    haze2 = Ellipse(width=15, height=9, stroke_width=0, fill_color="#12403f",
                    fill_opacity=0.40).move_to(at(5, -0.5, -0.06))
    warm = VGroup(*[Line(at(-8.5, 3.95, -0.05), at(8.5, 3.95, -0.05), color=GOLD,
                         stroke_width=wd, stroke_opacity=op) for wd, op in ((14, 0.06), (3, 0.3))])
    stars = VGroup()
    for _ in range(70):
        stars.add(Dot(at(rng.uniform(-9, 9), rng.uniform(-5, 12), -0.04),
                      radius=rng.uniform(0.015, 0.04), color=INK,
                      fill_opacity=rng.uniform(0.3, 0.85)))
    far = VGroup()
    for _ in range(36):
        d = Dot(radius=rng.uniform(0.03, 0.06), color=INK, fill_opacity=rng.uniform(0.3, 0.8))
        d.rotate(PI / 2, axis=RIGHT)
        d.move_to(at(rng.uniform(-11, 11), rng.uniform(7, 11), rng.uniform(0.5, 9)))
        far.add(d)
    stars.add_updater(lambda m, dt: m.shift(RIGHT * 0.05 * dt))
    far.add_updater(lambda m, dt: m.shift(LEFT * 0.03 * dt))
    world = [floor, haze1, haze2, warm, stars, far]

    # carried object: the prime lights on the log axis
    light_axis = Line(at(0, -2.6, 0.04), at(5.6, -2.6, 0.04), color=BLUE,
                      stroke_width=3, stroke_opacity=0.6)
    light_tag = MathTex(r"u = \log p", color=BLUE).scale_to_fit_height(0.3)
    light_tag.next_to(light_axis, RIGHT, buff=0.15)
    light_dots = VGroup()
    for p in good:
        x = k * float(np.log(p))
        halo = Dot(at(x, -2.6, 0.045), radius=0.16, color=BLUE, fill_opacity=0.2)
        core = Dot(at(x, -2.6, 0.05), radius=0.07, color=BLUE)
        light_dots.add(VGroup(halo, core))
    lights = VGroup(light_axis, light_tag, light_dots)

    # ------------------------------------------------------------ beat 1
    self.play(*[FadeIn(m) for m in world], FadeIn(lights), run_time=0.3)
    self.headline("Weigh every prime power with a triangle.", hold=1.2, size=66, fade=0.6)
    self.until(4.8)

    # ------------------------------------------------------------ beat 2
    f = MathTex(
        r"T_L", r":=", r"-\frac{2}{L^2}",
        r"\sum_{p \nmid N,\ j \ge 1,\ p^j < e^L}",
        r"(L - j \log p)", r"\,\frac{A(p^j) \log p}{p^j}",
        r"=", r"r_{\mathrm{an}}", r"+", r"O_E(L^{-1})",
        font_size=48, color=INK)
    f.scale_to_fit_width(12.5)
    f.move_to(at(0, 1.0, 0.04))
    f[0].set_color(GREEN_W)
    f[2].set_color(GRAY)
    f[3].set_color(BLUE)
    f[4].set_color(GREEN_W)
    f[5].set_color(BLUE)
    f[9].set_color(GRAY)
    fplate = RoundedRectangle(width=13.3, height=2.7, corner_radius=0.15, fill_color=PLATE,
                              fill_opacity=0.85, stroke_color=INK, stroke_width=1.5,
                              stroke_opacity=0.45).move_to(at(0, 1.2, 0.02))
    fplate_glow = fplate.copy().set_fill(opacity=0).set_stroke(INK, width=6, opacity=0.08)
    fhead = Text("the paper's sum (section 1.3.1)", font_size=22, color=GRAY)
    fhead.scale_to_fit_height(0.3)
    fhead.move_to(at(0, 2.2, 0.04)).align_to(fplate, LEFT).shift(RIGHT * 0.35)
    fback = VGroup(fplate_glow, fplate, fhead)

    self.caption("The paper's sum: point counts at prime powers, each with a weight.",
                 run_time=0.5, added=[FadeIn(fback), Write(f[0]), Write(f[1])])
    self.play(Write(f[3]),
              LaggedStart(*[Indicate(d, color=INK, scale_factor=1.7) for d in light_dots],
                          lag_ratio=0.05), run_time=0.6)
    self.play(Write(f[5]), run_time=0.6)
    apj = f[5][0:5] if len(f[5]) >= 12 else f[5]

    def pulse(m):
        a = 0.5 + 0.5 * math.sin(5.0 * self.renderer.time)
        m.set_color(interpolate_color(ManimColor(ORANGE), ManimColor(VIOLET), a))

    apj.add_updater(pulse)
    self.play(Write(f[4]), run_time=0.5)
    self.play(Write(f[2]), run_time=0.4)
    self.play(LaggedStart(*[Write(f[i]) for i in (6, 7, 8, 9)], lag_ratio=0.2), run_time=0.6)
    self.until(8.8)

    # ------------------------------------------------------------ beat 3
    rest = VGroup(*[f[i] for i in range(10) if i != 4])
    g4 = glow(f[4], GREEN_W)
    self.caption("Where does this weight come from?", run_time=0.35)
    self.zoom_to(f[4], zoom=2.0, run_time=1.5, added=[dim(rest, 0.25), FadeIn(g4)])
    self.play(g4.animate.set_stroke(opacity=0.6), rate_func=there_and_back, run_time=0.7)
    self.until(11.4)

    # ------------------------------------------------------------ beat 4
    self.caption("The paper states: its limit is the analytic rank.", run_time=0.3)
    self.pull_back(run_time=1.05, added=[dim(rest, 1.0), FadeOut(g4)])
    self.until(12.8)

    # ------------------------------------------------------------ beat 5
    u = ValueTracker(0.0)
    half = k * L / 2.0
    bar_y = -2.75
    bar_glow = Line(at(-half, bar_y, 0.05), at(half, bar_y, 0.05), color=GREEN_W,
                    stroke_width=26, stroke_opacity=0.2)
    bar = Line(at(-half, bar_y, 0.06), at(half, bar_y, 0.06), color=GREEN_W, stroke_width=12)
    bar_tag = MathTex(r"I,\ \text{length } L", color=GREEN_W).scale_to_fit_height(0.3)
    bar_tag.rotate(PI / 2, axis=RIGHT)
    bar_tag.move_to(at(-half - 0.95, bar_y, 0.22))
    ghost = Line(at(-half, bar_y, 0.12), at(half, bar_y, 0.12), color=INK,
                 stroke_width=12, stroke_opacity=0.35)
    overlap = Line(at(-half, bar_y, 0.14), at(half, bar_y, 0.14), color=OVER, stroke_width=14)

    def overlap_ends(uv):
        lo = max(-half, -half + k * uv)
        hi = min(half, half + k * uv)
        return lo, hi

    def ghost_upd(m):
        m.move_to(at(k * u.get_value(), bar_y, 0.12))

    def overlap_upd(m):
        lo, hi = overlap_ends(u.get_value())
        if hi - lo > 0.03:
            m.put_start_and_end_on(at(lo, bar_y, 0.14), at(hi, bar_y, 0.14))
            m.set_stroke(opacity=1.0)
        else:
            m.set_stroke(opacity=0.0)

    ghost.add_updater(ghost_upd)
    overlap.add_updater(overlap_upd)
    bar_group = VGroup(bar_glow, bar, bar_tag, ghost, overlap)

    plane = Group()
    glass = Polygon(*quad(-k * L, 6.6, 0, k * L)[:4], color=GREEN_W, stroke_width=2,
                    stroke_opacity=0.5, fill_color=GREEN_W, fill_opacity=0.04)
    axis = Line(pl(-k * L, 0), pl(k * L, 0), color=GREEN_W, stroke_width=4, stroke_opacity=0.9)
    ticks = VGroup()
    for xv, name in ((-k * L, r"-L"), (0.0, r"0"), (k * L, r"L")):
        ticks.add(Line(pl(xv, -0.1), pl(xv, 0.14), color=GREEN_W, stroke_width=4))
        lab = MathTex(name, color=GREEN_W).scale_to_fit_height(0.28)
        ticks.add(stand(lab, xv, -0.34))
    axis_name = stand(MathTex(r"u", color=GREEN_W).scale_to_fit_height(0.22), -1.4, -0.34)
    axis_group = VGroup(axis, ticks, axis_name)
    plane.add(glass, axis_group)

    def tri_card():
        head = Text("the triangular weight", font_size=24, color=GRAY)
        tex = MathTex(r"|I \cap (I - u)|", r"=", r"\int_I 1_I(x + u)\, dx", r"=",
                      r"(L - |u|)_+", font_size=40, color=INK)
        for i in (0, 2, 4):
            tex[i].set_color(GREEN_W)
        return VGroup(head, tex).arrange(RIGHT, buff=0.45)

    apj.clear_updaters()
    self.caption("The weight is the overlap of an interval with its own shift.", run_time=0.35,
                 added=[FadeOut(VGroup(fback, f)), FadeOut(lights)])
    self.cam(center=at(0, -1.6, 2.6), phi=55, theta=-107, zoom=0.88, run_time=2.2,
             added=[FadeIn(bar_group), FadeIn(glass), FadeIn(axis_group)])
    self.card(tri_card(), run_time=0.4)
    self.until(15.8)

    # ------------------------------------------------------------ beat 6
    def weight_h(uv):
        return k * max(L - abs(uv), 0.0)

    dot = Dot(radius=0.1, color=OVER)
    stand(dot, 0.0, weight_h(0.0))
    trace_glow = VMobject(stroke_color=GREEN_W, stroke_width=16, stroke_opacity=0.2)
    trace = VMobject(stroke_color=GREEN_W, stroke_width=6)

    def trace_points():
        uv = min(max(u.get_value(), -L), L)
        pts = [pl(-k * L, 0)]
        if uv > 0:
            pts.append(pl(0, k * L))
        pts.append(pl(k * uv, weight_h(uv)))
        if np.linalg.norm(pts[-1] - pts[-2]) < 1e-3:
            pts[-1] = pts[-1] + RIGHT * 2e-3
        return pts

    def trace_upd(m):
        m.set_points_as_corners(trace_points())

    self.orbit(0.04)
    self.play(u.animate.set_value(-1.15 * L), FadeIn(dot), run_time=0.3)
    dot.add_updater(lambda m: m.move_to(pl(k * u.get_value(), weight_h(u.get_value()))))
    trace_upd(trace)
    trace_upd(trace_glow)
    trace.add_updater(trace_upd)
    trace_glow.add_updater(trace_upd)
    self.add(trace_glow, trace, dot)
    self.play(u.animate.set_value(1.15 * L), run_time=3.0, rate_func=linear)
    trace.clear_updaters()
    trace_glow.clear_updaters()
    face = Polygon(pl(-k * L, 0), pl(0, k * L), pl(k * L, 0), stroke_width=0,
                   fill_color=GREEN_W, fill_opacity=0.16)
    plane.add(trace_glow, trace, face)
    self.play(FadeIn(face), run_time=0.25)
    self.until(19.4)

    # ------------------------------------------------------------ beat 7
    def foot_light(uv, n):
        halo = Dot(radius=0.17, color=BLUE, fill_opacity=0.25)
        core = Dot(radius=0.08, color=BLUE)
        stand(halo, k * uv, 0.0)
        stand(core, k * uv, 0.0)
        tag = MathTex(str(n), color=BLUE).scale_to_fit_height(0.27)
        stand(tag, k * uv, -0.34)
        return VGroup(halo, core), tag

    posts = VGroup()
    tags = VGroup()
    feet = {}
    self.caption("At shift j log p the overlap is exactly L − j log p.", run_time=0.35)
    for p, j in [(2, 1), (3, 1), (2, 2), (5, 1)]:
        uv = j * float(np.log(p))
        self.play(u.animate.set_value(uv), run_time=0.25)
        lo, hi = overlap_ends(uv)
        src = Line(at(lo, bar_y, 0.14), at(hi, bar_y, 0.14), color=OVER, stroke_width=14)
        post = Line(pl(k * uv, 0), pl(k * uv, k * (L - uv)), color=GREEN_W, stroke_width=7)
        post_glow = post.copy().set_stroke(width=16, opacity=0.2)
        light, tag = foot_light(uv, p ** j)
        feet[(p, j)] = light
        self.play(Transform(src, post), FadeIn(post_glow), FadeIn(light), FadeIn(tag),
                  run_time=0.33)
        posts.add(post_glow, src, light)
        tags.add(tag)
    plane.add(posts, tags)
    self.until(22.2)

    # ------------------------------------------------------------ beat 8
    for m in (ghost, overlap, dot):
        m.clear_updaters()
    self.caption("One count per prime fixes the counts at all its powers.", run_time=0.35,
                 added=[FadeOut(bar_group), FadeOut(dot)])
    lg2 = float(np.log(2))
    ladder = VGroup()
    movers = []
    for j in (2, 3):
        ring = Dot(radius=0.12, color=INK, fill_opacity=0.0, stroke_width=3, stroke_color=INK)
        stand(ring, k * lg2, 0.0)
        movers.append(ring.animate.move_to(pl(k * j * lg2, 0.0)))
        ladder.add(ring)
    ring0 = Dot(radius=0.12, color=INK, fill_opacity=0.0, stroke_width=3, stroke_color=INK)
    stand(ring0, k * lg2, 0.0)
    ladder.add(ring0)
    arcs = VGroup()
    for j in (1, 2):
        x0, x1 = k * j * lg2, k * (j + 1) * lg2
        arc = VMobject(stroke_color=INK, stroke_width=3, stroke_opacity=0.8)
        arc.set_points_smoothly([pl(x0 + (x1 - x0) * t, 0.55 * math.sin(math.pi * t))
                                 for t in np.linspace(0, 1, 9)])
        arcs.add(arc)
    ladder.add(arcs)
    tag8 = stand(MathTex(str(2 ** 3), color=BLUE).scale_to_fit_height(0.27), k * 3 * lg2, -0.34)
    tags.add(tag8)
    self.add(ladder[0], ladder[1], ring0)
    self.play(*movers, LaggedStart(*[Create(a) for a in arcs], lag_ratio=0.5),
              FadeIn(tag8), run_time=1.0)
    plane.add(ladder)

    def ap2_card():
        head = Text("one count per prime fixes all its powers", font_size=24, color=GRAY)
        tex = MathTex(r"A(p^2)", r"=", r"a_p^2", r"-", r"2p", font_size=44, color=INK)
        for i in (0, 2, 4):
            tex[i].set_color(BLUE)
        return VGroup(head, tex).arrange(RIGHT, buff=0.45)

    self.card(ap2_card(), run_time=0.6)
    self.until(24.4)

    # ------------------------------------------------------------ beat 9
    col_w = 0.07
    cols = VGroup()
    col_feet = VGroup()
    for d in items:
        x = k * d["u"]
        if d["A"] == 0:
            d["H"] = 0.05
            d["Hw"] = 0.05
            colr, op = GRAY, 0.4
        else:
            d["H"] = c_scale * d["h"]
            d["Hw"] = c_scale * d["h"] * (L - d["u"]) / L
            colr, op = (VIOLET if d["A"] < 0 else ORANGE), 1.0
        assert d["Hw"] <= k * (L - d["u"]) + 0.05
        d["color"] = colr
        rect = Polygon(*quad(x - col_w / 2, x + col_w / 2, 0, d["H"])[:4], stroke_color=colr,
                       stroke_width=2, stroke_opacity=op, fill_color=colr, fill_opacity=op)
        halo = rect.copy().set_fill(opacity=0).set_stroke(colr, width=8, opacity=0.25 * op)
        d["rect"], d["halo"] = rect, halo
        cols.add(VGroup(halo, rect))
        col_feet.add(stand(Dot(radius=0.045, color=BLUE, fill_opacity=0.9), x, 0.0))

    vx0, vx1, vh = 5.8, 6.5, 2.6
    vessel = Polygon(*quad(vx0, vx1, 0, vh)[:4], color=GREEN_W, stroke_width=3,
                     fill_color=GREEN_W, fill_opacity=0.05)
    level = Polygon(*quad(vx0 + 0.04, vx1 - 0.04, 0, 0.02)[:4], stroke_width=0,
                    fill_color=GREEN_W, fill_opacity=0.55)

    rd_tex = MathTex(r"T_L", r"=", font_size=44, color=GREEN_W)
    rd_num = DecimalNumber(0.0, num_decimal_places=3, font_size=44, color=GREEN_W)
    rd_tag = Text(f"L = {L:g} · 37a1 · computed for this film", font_size=24, color=GRAY)
    readout = VGroup(VGroup(rd_tex, rd_num).arrange(RIGHT, buff=0.2), rd_tag).arrange(RIGHT, buff=0.6)

    self.caption("Each prime power adds one column. The triangle sets its weight.", run_time=0.35,
                 added=[dim(posts, 0.2), dim(ladder, 0.2), FadeIn(vessel), FadeIn(col_feet)])
    self.card(readout, run_time=0.35)
    self.add(level)
    self.play(LaggedStart(*[GrowFromEdge(c, IN) for c in cols], lag_ratio=0.06), run_time=2.4)
    plane.add(col_feet, cols, vessel, level)
    self.until(27.6)

    # ------------------------------------------------------------ beat 10
    win = 3.0
    prog = ValueTracker(0.0)
    idx = np.arange(NI + 1)
    sums = np.array([0.0] + partial)
    us = np.array([d["u"] for d in items])

    def frac(i):
        return min(max((prog.get_value() - i) / win, 0.0), 1.0)

    def make_col_upd(i, d, which):
        x = k * d["u"]

        def upd(m):
            a = frac(i)
            hgt = d["H"] * (1 - a) + d["Hw"] * a
            m.set_points_as_corners(quad(x - col_w / 2, x + col_w / 2, 0, hgt))
        return upd

    drops = VGroup()

    def make_drop_upd(i, d):
        p0 = pl(k * d["u"], d["H"])
        p1 = pl((vx0 + vx1) / 2, vh - 0.1)

        def upd(m):
            a = frac(i)
            if 0.0 < a < 1.0:
                m.move_to(p0 + (p1 - p0) * a + OUT * 1.0 * math.sin(math.pi * a))
                m.set_fill(opacity=1.0)
            else:
                m.set_fill(opacity=0.0)
        return upd

    for i, d in enumerate(items):
        if d["A"] == 0:
            continue
        d["rect"].add_updater(make_col_upd(i, d, 0))
        d["halo"].add_updater(make_col_upd(i, d, 1))
        drop = Dot(radius=0.08, color=d["color"], fill_opacity=0.0)
        stand(drop, k * d["u"], d["H"])
        drop.add_updater(make_drop_upd(i, d))
        drops.add(drop)

    def running():
        return float(np.interp(prog.get_value() - win, idx, sums))

    def level_upd(m):
        hgt = max(2.4 * running() / s_max, 0.02)
        m.set_points_as_corners(quad(vx0 + 0.04, vx1 - 0.04, 0, hgt))

    def num_upd(m):
        m.set_value(running())
        self.camera.add_fixed_in_frame_mobjects(m)

    tick = Line(pl(-0.22, 0), pl(0.22, 0), color=OVER, stroke_width=7)

    def tick_upd(m):
        uv = float(np.interp(min(prog.get_value(), NI - 1), np.arange(NI), us))
        m.move_to(pl(k * uv, k * (L - uv)))

    tick_upd(tick)
    tick.add_updater(tick_upd)
    level.add_updater(level_upd)
    rd_num.add_updater(num_upd)
    self.caption("Violet: more points than expected. Those columns raise the level.",
                 run_time=0.35, added=[FadeIn(tick)])
    self.add(drops)
    self.play(prog.animate.set_value(NI + win), run_time=2.4, rate_func=linear)
    for d in items:
        d["rect"].clear_updaters()
        d["halo"].clear_updaters()
    for m in (tick, level, rd_num):
        m.clear_updaters()
    for dr in drops:
        dr.clear_updaters()
    self.remove(drops)
    rd_num.set_value(s_final)
    self.camera.add_fixed_in_frame_mobjects(rd_num)
    self.until(30.6)

    # ------------------------------------------------------------ beat 11
    self.stop_orbit()
    final = VGroup(MathTex(r"T_L", color=GREEN_W).scale_to_fit_height(0.36),
                   MathTex(f"{s_final:.3f}", color=GREEN_W).scale_to_fit_height(0.3))
    final.arrange(DOWN, buff=0.14)
    stand(final, 6.1, vh + 0.6)
    plane.add(final)
    self.caption("If the triangle grows, how fast does the level rise?", run_time=0.35,
                 added=[*self._card_out(), FadeIn(final), FadeOut(tick)])
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.8,
             added=[Rotate(plane, -PI / 2, axis=RIGHT, about_point=at(0, BASE_Y, 0))])


# ----------------------------------------------------------------------
# Act 6: The paper states: the sum grows like (rank / 2) T². (34 s)
# ----------------------------------------------------------------------
def act_06(self):
    rng = random.Random(6)
    GREEN = "#a8e6a1"
    SPARK = "#ffe9b0"
    PLATE = "#14161f"
    curves = [("11a3", 0, 11, "#c8d4e6"), ("37a1", 1, 37, "#35d6e6"),
              ("389a1", 2, 389, "#f0c64a"), ("5077a1", 3, 5077, CORAL)]

    # ------------------------------------------------------------ data (computed for this film)
    grid = np.arange(4, 27) / 2.0
    data_TL = {
        "11a3": [0.57, 0.584, 0.532, 0.524, 0.479, 0.453, 0.415, 0.398, 0.37, 0.353, 0.331, 0.317,
                 0.299, 0.289, 0.274, 0.262, 0.25, 0.241, 0.23, 0.223, 0.214, 0.207, 0.199],
        "37a1": [1.081, 1.08, 1.149, 1.147, 1.143, 1.143, 1.133, 1.128, 1.124, 1.111, 1.11, 1.102,
                 1.101, 1.096, 1.091, 1.09, 1.082, 1.083, 1.077, 1.076, 1.073, 1.07, 1.069],
        "389a1": [1.009, 1.256, 1.48, 1.585, 1.604, 1.633, 1.723, 1.749, 1.766, 1.775, 1.802, 1.829,
                  1.839, 1.834, 1.851, 1.868, 1.873, 1.879, 1.878, 1.89, 1.9, 1.9, 1.901],
        "5077a1": [1.23, 1.418, 1.649, 1.885, 2.033, 2.226, 2.288, 2.291, 2.342, 2.411, 2.477, 2.51,
                   2.538, 2.56, 2.579, 2.591, 2.629, 2.654, 2.67, 2.671, 2.684, 2.698, 2.712],
    }
    data_S = {
        "11a3": [1.14, 1.8, 2.26, 2.97, 3.48, 4.13, 4.62, 5.32, 5.85, 6.54, 7.06, 7.75, 8.28, 9.05,
                 9.57, 10.16, 10.74, 11.4, 11.94, 12.61, 13.19, 13.78, 14.36],
        "37a1": [2.16, 3.37, 5.17, 7.03, 9.18, 11.66, 14.29, 17.24, 20.47, 23.76, 27.52, 31.37,
                 35.65, 40.05, 44.72, 49.74, 54.69, 60.38, 65.88, 71.9, 78.09, 84.41, 91.25],
        "389a1": [2.02, 3.93, 6.66, 9.71, 12.83, 16.53, 21.54, 26.45, 31.79, 37.5, 44.12, 51.4,
                  58.82, 66.22, 74.92, 84.23, 93.59, 103.52, 113.56, 124.87, 136.68, 148.33, 160.49],
        "5077a1": [2.46, 4.43, 7.42, 11.55, 16.26, 22.53, 28.6, 34.66, 42.16, 50.93, 60.69, 70.6,
                   81.22, 92.46, 104.46, 116.9, 131.45, 146.28, 161.51, 176.63, 193.25, 210.76, 229.21],
    }
    assert all(len(data_TL[n]) == len(grid) == len(data_S[n]) for n, _, _, _ in curves)

    def ghost_fn(r, N, T):
        return (r / 2.0) * T ** 2 + (np.log(2 * np.pi / np.sqrt(N)) + np.euler_gamma) * T

    rem = np.concatenate([np.array(data_S[n]) - ghost_fn(r, N, grid) for n, r, N, _ in curves])
    rem_min, rem_max = float(rem.min()), float(rem.max())
    max_S = max(max(data_S[n]) for n, _, _, _ in curves)

    # ------------------------------------------------------------ world
    floor = Rectangle(width=46, height=42, stroke_width=0, fill_color="#11131c", fill_opacity=1.0)
    floor.move_to(self.at(0, 0, -0.02))
    haze = VGroup()
    for (hx, hy, col) in [(-4.0, 1.5, "#1b1f4a"), (5.0, -1.5, "#12403f")]:
        for k in range(7):
            e = Ellipse(width=21 - 2.6 * k, height=11.5 - 1.5 * k, stroke_width=0,
                        fill_color=col, fill_opacity=0.09)
            e.move_to(self.at(hx, hy, -0.015))
            haze.add(e)
    for k in range(5):
        edge = Ellipse(width=44, height=9 - 1.6 * k, stroke_width=0, fill_color=GOLD, fill_opacity=0.035)
        edge.move_to(self.at(0, 15, -0.015))
        haze.add(edge)
    stars = VGroup()
    for i in range(80):
        deep = i % 2
        d = Dot(self.at(rng.uniform(-13, 11), rng.uniform(-7.5, 9.5), -3.0 if deep else -0.01),
                radius=rng.uniform(0.018, 0.045),
                color=rng.choice([INK, "#cfd8ff", SPARK]),
                fill_opacity=rng.uniform(0.35, 0.9))
        d.speed = 0.05 if deep else 0.11
        stars.add(d)

    def drift(m, dt):
        for s in m:
            s.shift(RIGHT * s.speed * dt)

    stars.add_updater(drift)
    tri = Polygon(self.at(-5, -1.6), self.at(0, 2.2), self.at(5, -1.6),
                  fill_color=GREEN, fill_opacity=0.12, stroke_color=GREEN, stroke_width=5,
                  stroke_opacity=0.3)
    world = VGroup(floor, haze, stars)

    # ------------------------------------------------------------ f17 on its floor plate
    f17 = MathTex(
        r"-", r"\sum_{p^j < e^T}", r"\frac{A(p^j) \log p}{p^j}", r"(T - j \log p)", r"=",
        r"\frac{r_{\mathrm{alg}}}{2}", r"T^2", r"+",
        r"\left(\log \frac{2\pi}{\sqrt{N_E}} + \gamma_{\mathrm{Euler}}\right)", r"T", r"+",
        r"O_E(1)", font_size=48, color=INK)
    f17.scale_to_fit_width(12.8)
    f17.move_to(self.at(0, 0.3, 0.04))
    f17[1].set_color(BLUE)
    f17[2].set_color(BLUE)
    f17[3].set_color(GREEN)
    f17[8].set_color(GRAY)
    f17[11].set_color(GRAY)
    plate = RoundedRectangle(width=13.6, height=2.9, corner_radius=0.2, fill_color=PLATE,
                             fill_opacity=0.88, stroke_color=INK, stroke_width=2, stroke_opacity=0.5)
    plate.move_to(self.at(0, 0.6, 0.02))
    plate_glow = plate.copy().set_fill(opacity=0).set_stroke(INK, width=7, opacity=0.1)
    plate_g = VGroup(plate_glow, plate)
    heading = Text("Corollary 16.1, as the paper states it", font_size=24, color=GRAY)
    heading.move_to(self.at(0, 1.7, 0.04)).align_to(plate, LEFT).shift(RIGHT * 0.35)

    # the numerator r_alg of part 5: glyphs above the fraction bar
    frac = list(f17[5])
    bar = min(frac, key=lambda g: g.height)
    numer_list = [g for g in frac if g is not bar and g.get_center()[1] > bar.get_center()[1]]
    if 1 <= len(numer_list) < len(frac) - 1:
        rest_frac = [g for g in frac if g not in numer_list]
    else:                                   # guard failed: colour the whole part
        numer_list, rest_frac = frac, []
    numer = VGroup(*numer_list)
    R = min(numer_list, key=lambda g: g.get_center()[0])
    glowL = glow(numer, INK, widths=((6, 0.35), (14, 0.12)))
    for layer in glowL:
        layer.set_stroke(opacity=0)
    rest = VGroup(*[f17[i] for i in range(12) if i != 5], *rest_frac, heading)

    stamps = []
    for name, rank, N, col in curves:
        st = MathTex(f"r = {rank}", color=col)
        st.scale_to_fit_height(0.3)
        nm = Text(name, font_size=20, color=GRAY)
        nm.scale_to_fit_height(0.2)
        nm.next_to(st, RIGHT, buff=0.18)
        g = VGroup(st, nm)
        g.move_to(R.get_center() + UP * 0.66 + OUT * 0.01)
        stamps.append(g)

    # ------------------------------------------------------------ crystal (rank 3, 5077a1)
    vecs = np.array([[1.1699, 0.0, 0.0], [-0.5931, 0.9237, 0.0], [-0.0341, -0.7953, 0.5977]])
    cells = [np.array(n) for n in np.ndindex(5, 5, 5)]
    cloud = np.array([(n - 2) @ vecs for n in cells])
    W3 = float((cloud.max(axis=0) - cloud.min(axis=0)).max())
    S6 = 3.4 / W3
    origin = self.at(-4.4, -0.3, 1.25)
    dots = Group()
    for p in cloud:
        is_o = float(np.abs(p).max()) < 1e-9
        d = Dot3D(origin + S6 * p, radius=0.09 if is_o else 0.055,
                  color=SPARK if is_o else CORAL, resolution=(4, 3))
        for m in d.get_family():
            m.shade_in_3d = False
        dots.add(d)
    arrows = VGroup()
    for v in vecs:
        ln = Line(origin, origin + S6 * v, stroke_color="#ffb59c", stroke_width=7)
        arrows.add(ln.copy().set_stroke(width=16, opacity=0.2), ln,
                   Dot(origin + S6 * v, radius=0.08, color="#ffb59c"))
    pool = VGroup(*[Ellipse(width=4.6 - 1.0 * k, height=3.9 - 0.9 * k, stroke_width=0,
                            fill_color=CORAL, fill_opacity=0.07).move_to(self.at(-4.4, -0.3, 0))
                    for k in range(3)])

    # ------------------------------------------------------------ sum plane (built flat, then stood up)
    X0, XW, YB, Y0, YH = -1.4, 7.0, -1.2, -0.75, 2.95

    def sp(T, v):
        return self.at(X0 + XW * T / 13.0, Y0 + YH * v / max_S, 0.0)

    glass = Rectangle(width=7.95, height=3.5, fill_color=PLATE, fill_opacity=0.4,
                      stroke_color=INK, stroke_width=2.5, stroke_opacity=0.55)
    glass.move_to(self.at(X0 + 7.95 / 2, YB + 1.75, 0))
    ax_T = Line(sp(0, 0), sp(13.6, 0), stroke_color=GRAY, stroke_width=3, stroke_opacity=0.8)
    ax_S = Line(sp(0, 0), sp(0, max_S * 1.02), stroke_color=GRAY, stroke_width=3, stroke_opacity=0.8)
    tag_T = MathTex("T", color=GRAY).scale_to_fit_height(0.2).move_to(self.at(6.3, Y0 - 0.22, 0))
    tag_S = MathTex("S(T)", color=GRAY).scale_to_fit_height(0.26)
    tag_S.move_to(sp(0, max_S * 0.86)).shift(RIGHT * 0.5)
    glass_g = VGroup(glass, ax_T, ax_S, tag_T, tag_S)

    s_curves, s_glows, s_ghosts, s_labels = VGroup(), VGroup(), VGroup(), VGroup()
    for name, rank, N, col in curves:
        c = VMobject(stroke_color=col, stroke_width=8)
        c.set_points_smoothly([sp(T, v) for T, v in zip(grid, data_S[name])])
        s_curves.add(c)
        s_glows.add(c.copy().set_stroke(width=18, opacity=0.2))
        gh = VMobject()
        gh.set_points_smoothly([sp(T, ghost_fn(rank, N, T)) for T in grid])
        gh = DashedVMobject(gh, num_dashes=26)
        gh.set_stroke(interpolate_color(ManimColor(col), ManimColor(INK), 0.75), width=2, opacity=0.75)
        s_ghosts.add(gh)
        half = Fraction(rank, 2)
        if half == 0:
            parts = ["0"]
        elif half == 1:
            parts = ["T^2"]
        else:
            parts = [rf"\frac{{{half.numerator}}}{{{half.denominator}}}", "T^2"]
        lab = MathTex(*parts, color=col)
        lab.scale_to_fit_height(0.52 if len(parts) == 2 else 0.3)
        lab.move_to(sp(13.0, data_S[name][-1]) + RIGHT * 0.55 + (DOWN * 0.36 if rank == 3 else ORIGIN))
        s_labels.add(lab)
    bend = Text("bend", font_size=20, color=GRAY).scale_to_fit_height(0.2)
    bend.move_to(self.at(6.15, 2.55, 0))
    rem_tag = VGroup(
        Text(f"remainder between {rem_min:.1f} and {rem_max:.1f} on this grid", font_size=20, color=GRAY),
        Text("computed for this film", font_size=20, color=GRAY),
    ).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
    rem_tag.scale_to_fit_width(4.3)
    rem_tag.move_to(self.at(X0 + 1.1, 1.75, 0), aligned_edge=LEFT)
    tag_S.set_y(rem_tag.get_y())
    s_text = VGroup(s_labels, bend, rem_tag)
    sum_all = VGroup(glass_g, s_glows, s_curves, s_ghosts, s_text)
    sum_base = self.at(0, YB, 0)
    sum_all.rotate(PI / 2, axis=RIGHT, about_point=sum_base)

    # ------------------------------------------------------------ dials (built flat, then stood up)
    DB, DR = -2.3, 0.7
    dial_base = self.at(0, DB, 0)
    tracker = ValueTracker(0.0)
    idx = np.arange(len(grid))

    def ang(v):
        return PI * (1 - (v + 0.2) / 3.4)

    def stand(p):
        return np.array([p[0], dial_base[1], p[2] + (p[1] - dial_base[1])])

    def number(v, pos, places, col, h):
        d = DecimalNumber(v, num_decimal_places=places, color=col)
        d.scale_to_fit_height(h)
        d.rotate(PI / 2, axis=RIGHT)
        d.move_to(pos)
        return d

    dials = VGroup()
    needles, readouts = [], []
    for k, (name, rank, N, col) in enumerate(curves):
        hub = self.at(-0.6 + 2.0 * k, DB, 0)
        row = np.array(data_TL[name])
        arc = Arc(radius=DR, start_angle=0, angle=PI, arc_center=hub, stroke_color=col, stroke_width=5)
        arc_glow = arc.copy().set_stroke(width=12, opacity=0.2)
        base = Line(hub + LEFT * DR, hub + RIGHT * DR, stroke_color=col, stroke_width=2, stroke_opacity=0.5)
        ticks = VGroup()
        for v in range(4):
            u = np.array([math.cos(ang(v)), math.sin(ang(v)), 0.0])
            own = v == rank
            ticks.add(Line(hub + (0.42 if own else 0.58) * DR / 0.7 * u, hub + (0.78 if own else 0.7) * DR / 0.7 * u,
                           stroke_color="#ffffff" if own else GRAY, stroke_width=6 if own else 2.5))
            if own or v in (1, 2):          # end numerals of neighbours would read as one number
                num = MathTex(str(v), color=col if own else GRAY).scale_to_fit_height(0.17)
                num.move_to(hub + 0.94 * u)
                ticks.add(num)
        v0 = float(row[0])
        tip0 = hub + 0.63 * np.array([math.cos(ang(v0)), math.sin(ang(v0)), 0.0])
        needle = Line(hub, tip0, stroke_color=INK, stroke_width=4)
        needle_glow = Line(hub, tip0, stroke_color=INK, stroke_width=11, stroke_opacity=0.22)
        hubdot = Dot(hub, radius=0.05, color=INK)
        read_pos = hub + DOWN * 0.24
        read = DecimalNumber(v0, num_decimal_places=3, color=col).scale_to_fit_height(0.2).move_to(read_pos)
        tag = Text(name, font_size=20, color=GRAY).scale_to_fit_height(0.16).move_to(hub + DOWN * 0.52)
        dials.add(VGroup(arc_glow, arc, base, ticks, needle_glow, needle, hubdot, read, tag))
        needles.append((needle, needle_glow, stand(hub), row))
        readouts.append((read, stand(read_pos), row, col))
    L_pos = self.at(-2.45, DB + 0.42, 0)
    L_lab = MathTex("L", "=", color=INK).scale_to_fit_height(0.2).move_to(L_pos + LEFT * 0.3)
    L_num_pos = L_pos + RIGHT * 0.38
    L_num = DecimalNumber(float(grid[0]), num_decimal_places=1, color=INK).scale_to_fit_height(0.2)
    L_num.move_to(L_num_pos)
    leg_tick = Line(L_pos + LEFT * 0.62 + DOWN * 0.62, L_pos + LEFT * 0.62 + DOWN * 0.3,
                    stroke_color="#ffffff", stroke_width=6)
    legend = VGroup(Text("bright tick:", font_size=20, color=GRAY),
                    Text("stated limit", font_size=20, color=GRAY)).arrange(DOWN, buff=0.07, aligned_edge=LEFT)
    legend.scale_to_fit_height(0.4).next_to(leg_tick, RIGHT, buff=0.14)
    dials.add(VGroup(L_lab, L_num, leg_tick, legend))
    dials.rotate(PI / 2, axis=RIGHT, about_point=dial_base)

    def needle_updater(hub3, row):
        def upd(m):
            a = ang(float(np.interp(tracker.get_value(), idx, row)))
            m.put_start_and_end_on(hub3, hub3 + 0.63 * (math.cos(a) * RIGHT + math.sin(a) * OUT))
        return upd

    def read_updater(pos, row, col):
        def upd(m):
            m.become(number(float(np.interp(tracker.get_value(), idx, row)), pos, 3, col, 0.2))
        return upd

    def L_updater(m):
        m.become(number(float(np.interp(tracker.get_value(), idx, grid)), stand(L_num_pos), 1, INK, 0.2))

    card_TL = MathTex(r"T_L", r"=", r"r_{\mathrm{an}}", r"+", r"O_E(L^{-1})", font_size=44, color=INK)
    card_TL[0].set_color(GREEN)
    card_TL[4].set_color(GRAY)
    card_body = VGroup(Text("the paper states (section 1.3.1)", font_size=20, color=GRAY),
                       card_TL).arrange(DOWN, buff=0.14)

    # ============================================================ beat 1: headline
    self.add(tri)
    self.play(FadeIn(world), FadeIn(tri), run_time=0.3)
    self.headline("The paper states: the sum grows\nlike (rank / 2) T².", hold=1.4, size=64, fade=0.8)
    self.until(5.0)

    # ============================================================ beat 2: the corollary writes itself
    self.caption("The paper states: the weighted count is a parabola in T.",
                 added=[FadeIn(plate_g), FadeIn(heading)])
    self.add(self._cap)                     # the caption stays above the floor plate
    w01 = VGroup(f17[0], f17[1])
    self.play(Write(w01), run_time=0.6)
    self.play(Write(f17[2]), run_time=0.6)
    self.play(Write(f17[3]), FadeOut(tri), run_time=0.6)
    self.play(Write(f17[4]), run_time=0.2)
    self.play(LaggedStart(*[Write(f17[i]) for i in range(5, 12)], lag_ratio=0.25), run_time=1.0)
    self.remove(heading, w01, *f17, f17)
    self.add(rest, glowL, numer)
    self.until(8.6)

    # ============================================================ beat 3: the big zoom into r
    early = squish_rate_func(smooth, 0.0, 0.14)
    self.zoom_to(R.get_center(), zoom=3.0, run_time=3.4, added=[
        dim(rest, 0.25).set_rate_func(early),
        glowL[0].animate(rate_func=early).set_stroke(opacity=0.35),
        glowL[1].animate(rate_func=early).set_stroke(opacity=0.12),
    ])
    self.until(12.2)

    # ============================================================ beat 4: r takes the four colours
    for k, (name, rank, N, col) in enumerate(curves):
        anims = [numer.animate.set_color(col), glowL.animate.set_stroke(color=col),
                 FadeIn(stamps[k], shift=UP * 0.08)]
        if k:
            anims.append(FadeOut(stamps[k - 1]))
            self.play(*anims, run_time=0.5)
        else:
            self.caption("This r counts independent rational points.", run_time=0.5, added=anims)
        self.until(12.2 + 0.9 * (k + 1))

    # ============================================================ beat 5: hold, the glow breathes
    self.play(glowL.animate(rate_func=there_and_back).scale(1.22),
              stamps[3].animate(rate_func=there_and_back).scale(1.08), run_time=1.1)
    self.until(17.2)

    # ============================================================ beat 6: pull back
    self.pull_back(run_time=2.0, added=[dim(rest, 1.0), FadeOut(stamps[3], scale=0.3),
                                        glowL[0].animate.set_stroke(width=3, opacity=0.3),
                                        glowL[1].animate.set_stroke(width=7, opacity=0.1)])
    self.caption("The same r: the directions of the crystal, the bend of the sum.")
    self.until(19.6)

    # ============================================================ beat 7: tilt into 3D
    self.cam(center=self.at(0.6, -1.2, 1.55), phi=62, theta=-105, zoom=1.0, run_time=2.6, added=[
        FadeOut(rest), FadeOut(numer), FadeOut(glowL), FadeOut(plate_g),
        FadeIn(pool), FadeIn(arrows), FadeIn(dots), FadeIn(glass_g)])
    self.until(22.2)

    # ============================================================ beat 8: four sums rise
    self.orbit(rate=0.06)
    self.caption("Four sums, bends 0, ½, 1, 3/2. Remainder bounded here. Computed for this film.")
    self.play(*[Create(c) for c in s_glows], *[Create(c) for c in s_curves],
              run_time=2.2, rate_func=smooth)
    self.play(LaggedStart(*[Create(g) for g in s_ghosts], lag_ratio=0.1), run_time=0.5)
    self.play(FadeIn(s_text), run_time=0.4)
    self.until(25.8)

    # ============================================================ beat 9: the dials
    self.caption("Computed for this film. The paper states the limit; needles show true values.")
    self.card(card_body, run_time=0.8, added=[FadeIn(dials, shift=OUT * 0.4)])
    self.add(self._cap)
    for needle, needle_glow, hub3, row in needles:
        needle.add_updater(needle_updater(hub3, row))
        needle_glow.add_updater(needle_updater(hub3, row))
    for read, pos, row, col in readouts:
        read.add_updater(read_updater(pos, row, col))
    L_num.add_updater(L_updater)
    self.play(tracker.animate.set_value(float(len(grid) - 1)), run_time=3.0, rate_func=linear)
    for needle, needle_glow, hub3, row in needles:
        needle.clear_updaters()
        needle_glow.clear_updaters()
    for read, pos, row, col in readouts:
        read.clear_updaters()
    L_num.clear_updaters()
    self.until(30.4)

    # ============================================================ beat 10: fold down, back to the rest pose
    self.caption("At L = 13 the needles stop short of 0, 1, 2, 3.")
    self.remove(glass_g, *s_glows, *s_curves, *s_ghosts, s_text)
    self.add(sum_all)
    self.add(dials)
    self.add(self._card, self._cap)
    self.pull_back(run_time=1.9, added=[
        Rotate(sum_all, angle=-PI / 2, axis=RIGHT, about_point=sum_base),
        Rotate(dials, angle=-PI / 2, axis=RIGHT, about_point=dial_base)])


# ----------------------------------------------------------------------
# Act 7: The paper traps one sum between two ranks. (30 s)
# ----------------------------------------------------------------------
# L(E, 1 + t) for 5077a1, t = -0.8 ... 1.6 in steps of 0.1 (computed for this film)
a07_L5077 = [-2.1155, -1.5384, -0.9360, -0.4921, -0.2206, -0.0797, -0.0199, -0.0021, 0.0000,
             0.0014, 0.0096, 0.0268, 0.0531, 0.0868, 0.1261, 0.1691, 0.2142, 0.2600, 0.3056,
             0.3503, 0.3934, 0.4346, 0.4738, 0.5109, 0.5457]
# 389a1: generators as vectors of a Euclidean lattice (rows)
a07_V389 = [(0.5718, 0.0000), (-0.4695, 0.6828)]


def act_07(self):
    rng = random.Random(7)
    at = self.at
    SPARK, TRI, STRUCT = "#ffe9b0", "#a8e6a1", "#9fb37a"
    GOLD389, APOS, ANEG = "#f0c64a", "#ff8c1a", "#9a6bff"
    GLASS, FLOOR, TILE = "#14161f", "#11131c", "#a8c4e6"
    INDIGO, TEAL = "#1b1f4a", "#12403f"
    ends = [4.8, 7.8, 10.2, 12.8, 15.4, 17.2, 21.2, 25.2, 27.8, 28.8]

    # ------------------------------------------------------------ helpers
    def scale_op(m, k):
        for x in m.family_members_with_points():
            x.set_fill(opacity=x.get_fill_opacity() * k)
            x.set_stroke(opacity=x.get_stroke_opacity() * k)
        return m

    def morph(mob, src, about, ang0, ang1, k0, k1):
        def f(m, a):
            m.become(src)
            ang = interpolate(ang0, ang1, a)
            if abs(ang) > 1e-6:
                m.rotate(ang, axis=RIGHT, about_point=about)
            scale_op(m, interpolate(k0, k1, a))
        return UpdateFromAlphaFunc(mob, f)

    def resample(pts, step=0.08):
        out = [np.array(pts[0], dtype=float)]
        for a, b in zip(pts[:-1], pts[1:]):
            a, b = np.array(a, dtype=float), np.array(b, dtype=float)
            n = max(1, int(np.linalg.norm(b - a) / step))
            for i in range(1, n + 1):
                out.append(a + (b - a) * i / n)
        return out

    def poly(pts, color, width, opacity=1.0):
        m = VMobject()
        m.set_points_as_corners(pts)
        m.set_stroke(color, width=width, opacity=opacity)
        m.set_fill(opacity=0)
        return m

    def upright(m, p):
        m.rotate(PI / 2, axis=RIGHT)
        m.move_to(p)
        return m

    def cap(text, **kw):
        self.caption(text, **kw)
        if self._cap is not None:
            self._cap.set_z_index(100)

    def sm(a, lo, hi):
        x = min(1.0, max(0.0, (a - lo) / (hi - lo)))
        return x * x * (3 - 2 * x)

    # ------------------------------------------------------------ world
    far = VectorizedPoint(at(0, 0, -30))

    def far_shade(m):
        m.set_shade_in_3d(True)
        for x in m.get_family():
            x.z_index_group = far
        return m

    floor = Rectangle(width=30, height=28, stroke_width=0, fill_color=FLOOR, fill_opacity=1.0)
    floor.move_to(at(0, 4, -0.03))
    haze = VGroup()
    for (hx, hy, w, h, col) in [(-5.5, 9.0, 18, 10, INDIGO), (5.5, 9.5, 18, 10, TEAL),
                                (-3.0, -1.0, 13, 7.5, INDIGO), (4.0, 0.8, 11, 6.5, TEAL)]:
        for k in (1.0, 0.72, 0.45):
            e = Ellipse(width=w * k, height=h * k, stroke_width=0, fill_color=col, fill_opacity=0.2)
            e.move_to(at(hx, hy, -0.02))
            haze.add(e)
    edge = Line(at(-15, 18, -0.02), at(15, 18, -0.02)).set_stroke(GOLD, width=8, opacity=0.4)
    stars = VGroup()
    for _ in range(70):
        d = Dot(at(rng.uniform(-14.5, 12.5), rng.uniform(-9.5, 14.0), -0.01),
                radius=rng.uniform(0.02, 0.05), color=INK)
        d.set_fill(opacity=rng.uniform(0.25, 0.75))
        stars.add(d)
    world = [far_shade(floor), far_shade(haze), far_shade(edge), far_shade(stars)]

    # ------------------------------------------------------------ carried
    tri_base = at(4.6, 0.7, 0)
    tri = Polygon(at(3.1, 0.7), at(6.1, 0.7), at(4.6, 2.2), color=TRI)
    tri.set_fill(TRI, opacity=0.2).set_stroke(TRI, width=5)
    tri_tag = MathTex("T_L", color=TRI).scale_to_fit_height(0.4).move_to(at(4.6, 1.2))
    tri_grp = VGroup(glow(tri, TRI), tri, tri_tag)

    dial_c = at(4.6, -2.0, 0)
    arc = Arc(radius=0.8, start_angle=0, angle=PI, arc_center=dial_c).set_stroke(INK, width=5)
    dbase = Line(dial_c + LEFT * 0.9, dial_c + RIGHT * 0.9).set_stroke(INK, width=4)
    ticks = VGroup()
    for k in range(5):
        a = (30 + 30 * k) * DEGREES
        u = np.array([math.cos(a), math.sin(a), 0])
        ticks.add(Line(dial_c + 0.66 * u, dial_c + 0.8 * u).set_stroke(INK, width=3))
    a0 = 160 * DEGREES
    needle = Line(dial_c, dial_c + 0.62 * np.array([math.cos(a0), math.sin(a0), 0]))
    needle.set_stroke(SPARK, width=6)
    hub = Dot(dial_c, radius=0.07, color=INK)
    dial_tag = MathTex(r"r_{\mathrm{an}}", color=INK).scale_to_fit_height(0.3).move_to(at(4.6, -0.8))
    dial_grp = VGroup(glow(arc, INK), arc, dbase, ticks, needle, hub, dial_tag)
    tri_src, dial_src = tri_grp.copy(), dial_grp.copy()
    scale_op(tri_grp, 0.35)
    scale_op(dial_grp, 0.35)

    # ------------------------------------------------------------ card system
    plate = RoundedRectangle(corner_radius=0.15, width=12.4, height=1.6)
    plate.set_fill(GLASS, opacity=0.85).set_stroke(INK, width=1.5, opacity=0.45)
    plate_glow = plate.copy().set_fill(opacity=0).set_stroke(INK, width=5, opacity=0.08)
    header = Text("schematic of the paper's sketch, errors suppressed", font_size=22, color=GOLD)
    header.move_to(UP * 3.62)
    plate.move_to(UP * 3.05)
    plate_glow.move_to(UP * 3.05)
    card_base = VGroup(plate_glow, plate, header)
    card_base.set_z_index(100)
    self.fixed(card_base)

    def mk(parts, colors, font=44, label=None, extra=None):
        m = MathTex(*parts, font_size=font, color=INK)
        for i, c in colors.items():
            m[i].set_color(c)
        max_h = 0.55 if label else 0.95
        if m.width > 11.5:
            m.scale_to_fit_width(11.5)
        if m.height > max_h:
            m.scale_to_fit_height(max_h)
        m.move_to(UP * (3.02 if label else 2.9))
        g = VGroup(m)
        if label:
            g.add(Text(label, font_size=18, color=GRAY).move_to(UP * 2.47))
        if extra is not None:
            g.add(extra)
        g.set_z_index(101)
        self.fixed(g)
        return g, m

    g_mt2, f_mt2 = mk([r"\sum_{i=1}^{m}", r"\| t e_i \|^2", "=", "m", "t^2"],
                      {1: STRUCT, 4: STRUCT, 3: SPARK})
    g_two, f_two = mk(["2m", r"\le", "W", r"\le", "m", "+", "Q"], {0: SPARK, 4: SPARK, 6: BLUE})
    g_Qm, f_Qm = mk(["Q", r"\ge", "m"], {0: BLUE, 2: SPARK}, font=52)
    note = Text("E Q: the mean of Q", font_size=17, color=GRAY).move_to(RIGHT * 4.75 + UP * 3.62)
    g_chain, f_chain = mk(["m", r"\le", r"\liminf_{L \to \infty} \inf Q", r"\le",
                           r"\lim_{L \to \infty} \mathbb{E} Q", "=", r"\lim_{L \to \infty} T_L",
                           "=", r"r_{\mathrm{an}}"], {0: SPARK, 2: BLUE, 4: BLUE}, extra=note)
    f_chain.shift(DOWN * 0.08)
    glow8 = glow(f_chain[8], INK).set_z_index(101)
    self.fixed(glow8)
    g_13, f_13 = mk([r"r_{\mathrm{an}}", r"\le", r"r_{\mathrm{alg}}"], {0: BLUE, 2: SPARK},
                    font=52, label="Theorem 1.3, as the paper states it")
    g_12, f_12 = mk([r"r_{\mathrm{alg}}", r"\le", r"r_{\mathrm{an}}"], {0: SPARK, 2: BLUE},
                    font=52, label="Theorem 1.2, as the paper states it")
    g_eq, f_eq = mk([r"r_{\mathrm{alg}}", "=", r"r_{\mathrm{an}}"], {0: SPARK, 2: BLUE},
                    font=56, label="the paper states (Theorems 1.2 and 1.3 together)")
    eq_glow = glow(f_eq[1], INK, widths=((5, 0.4), (10, 0.2))).set_z_index(101)
    self.fixed(eq_glow)

    # ------------------------------------------------------------ beat 1: headline
    self.add(*world)
    self.play(*[FadeIn(w) for w in world], FadeIn(tri_grp), FadeIn(dial_grp), run_time=0.3)
    stars.add_updater(lambda m, dt: m.shift(RIGHT * 0.05 * dt))
    self.headline("The paper traps one sum between two ranks.", hold=1.2, size=66, fade=0.8)
    self.until(ends[0])

    # ------------------------------------------------------------ beat 2: m t^2 on the gold patch
    o2 = at(-2.6, -0.1, 0.04)
    v1 = 0.8 * np.array([a07_V389[0][0], a07_V389[0][1], 0.0])
    v2 = 0.8 * np.array([a07_V389[1][0], a07_V389[1][1], 0.0])
    lat = VGroup(Line(o2, o2 + v1).set_stroke(GOLD389, width=3, opacity=0.4),
                 Line(o2, o2 + v2).set_stroke(GOLD389, width=3, opacity=0.4))
    for n1 in range(-3, 4):
        for n2 in range(-3, 4):
            lat.add(Dot(o2 + n1 * v1 + n2 * v2, radius=0.06, color=GOLD389))
    t_len = 0.9
    ang = 20 * DEGREES
    dirs = [np.array([math.cos(ang), math.sin(ang), 0.0]),
            np.array([-math.sin(ang), math.cos(ang), 0.0])]
    assert abs(float(np.dot(dirs[0], dirs[1]))) < 1e-12
    arrows = VGroup(*[Arrow(o2, o2 + t_len * d, buff=0, stroke_width=6, color=STRUCT,
                            max_tip_length_to_length_ratio=0.25) for d in dirs])
    etags2 = VGroup(
        MathTex("t e_1", color=STRUCT).scale_to_fit_height(0.27).move_to(o2 + 1.3 * dirs[0] + UP * 0.1),
        MathTex("t e_2", color=STRUCT).scale_to_fit_height(0.27).move_to(o2 + 1.2 * dirs[1] + LEFT * 0.1))
    squares = VGroup()
    for i, d in enumerate(dirs):
        other = dirs[1 - i]
        sq = Square(side_length=t_len).rotate(ang)
        sq.set_fill(STRUCT, opacity=0.3).set_stroke(TRI, width=3)
        sq.move_to(o2 + 0.5 * t_len * d - 0.5 * t_len * other)
        squares.add(sq)
    strip_pos = [at(-3.05, -2.3, 0.04), at(-2.15, -2.3, 0.04)]
    strip_tag = MathTex(rf"m = {len(dirs)}", color=SPARK, font_size=40).move_to(at(-0.9, -2.3))

    cap("Each independent direction contributes one unit.", run_time=0.6, added=[FadeIn(lat)])
    self.play(GrowArrow(arrows[0]), GrowArrow(arrows[1]), FadeIn(etags2),
              FadeIn(card_base), FadeIn(g_mt2), run_time=0.5)
    self.play(*[GrowFromPoint(sq, o2 + 0.5 * t_len * d) for sq, d in zip(squares, dirs)],
              run_time=0.5)
    self.play(*[sq.animate.rotate(-ang).move_to(p) for sq, p in zip(squares, strip_pos)],
              FadeIn(strip_tag), run_time=0.8)
    self.until(ends[1])

    # ------------------------------------------------------------ beat 3: tilt, the grid
    col_x = [-3.2, -2.2, -1.2, -0.2, 0.8]
    row_y = [2.0, 1.2, 0.4, -0.4, -1.2, -2.0]
    tiles = []
    cells = VGroup()
    for y in row_y:
        row = []
        for x in col_x:
            r = Rectangle(width=0.9, height=0.7)
            r.set_fill(TILE, opacity=0.08).set_stroke(INK, width=1.5, opacity=0.5)
            r.move_to(at(x, y, 0.03))
            row.append(r)
            cells.add(r)
        tiles.append(row)
    cell_tags = VGroup(
        Text("rows: short intervals", font_size=18, color=GRAY).rotate(-PI / 2).move_to(at(1.6, 0, 0.03)),
        Text("columns: rounds of translation", font_size=18, color=GRAY).move_to(at(-1.2, 2.72, 0.03)))
    ch_pts = resample([at(-4.5, -0.4, 0.04), at(-4.5, -2.7, 0.04), at(2.6, -2.7, 0.04),
                       at(2.6, 0.7, 0.04), at(3.1, 0.7, 0.04)])
    leg2_pts = resample([at(4.6, 0.7, 0.04), at(4.6, -1.9, 0.04)])
    grooves = VGroup(poly(ch_pts, GRAY, 8, 0.25), poly(leg2_pts, GRAY, 8, 0.25))

    cap("Schematic: rows are short intervals, columns are rounds of translation.", run_time=0.3,
        added=[FadeOut(lat), FadeOut(arrows), FadeOut(etags2), FadeOut(squares),
               FadeOut(strip_tag), FadeOut(g_mt2)])
    self.cam(center=at(0, 0, 1.2), phi=60, theta=-110, zoom=1.0, run_time=2.1,
             added=[FadeIn(cells), FadeIn(cell_tags), FadeIn(grooves),
                    morph(tri_grp, tri_src, tri_base, 0, PI / 2, 0.35, 1.0),
                    morph(dial_grp, dial_src, dial_c, 0, PI / 2, 0.35, 1.0)])
    self.until(ends[2])

    # ------------------------------------------------------------ beat 4: rows -> 2m
    def bar(x, z0, h, color):
        p = Prism(dimensions=[0.5, 0.5, h], fill_color=color, fill_opacity=0.6, stroke_width=1)
        p.set_stroke(INK, width=1, opacity=0.5)
        p.move_to(at(x, 0, z0 + h / 2))
        p.save_state()
        p.stretch(0.02, 2, about_point=at(x, 0, 0))
        return p

    m_h, q_h = 1.2, 1.8
    assert 2 * m_h <= m_h + q_h and m_h <= q_h
    b2_lo, b2_hi = bar(-5.4, 0, m_h, SPARK), bar(-5.4, m_h, m_h, SPARK)
    seg_m, seg_q = bar(-4.5, 0, m_h, SPARK), bar(-4.5, m_h, q_h, BLUE)
    tag_2m = upright(MathTex("2m", color=SPARK, font_size=40), at(-5.4, 0, 2 * m_h + 0.3))
    tag_m = upright(MathTex("m", color=SPARK, font_size=40), at(-3.98, -0.26, m_h / 2))
    tag_q = upright(MathTex("Q", color=BLUE, font_size=40), at(-3.98, -0.26, m_h + q_h / 2))
    tag_m1 = upright(MathTex("m", color=SPARK, font_size=40), at(-5.4, 0, m_h + 0.3))
    flecks = VGroup()
    for k in range(6):
        d = Dot(radius=0.055, color=APOS if k % 2 == 0 else ANEG)
        upright(d, at(-4.5 + rng.uniform(-0.17, 0.17), -0.262, m_h + 0.2 + (q_h - 0.4) * (k + 0.5) / 6))
        flecks.add(d)

    self.orbit(0.04)
    cap("The paper states: two estimates of one change of height.", run_time=0.35)
    self.play(LaggedStart(*[LaggedStart(*[t.animate.set_fill(SPARK, opacity=0.45) for t in row],
                                        lag_ratio=0.2) for row in tiles], lag_ratio=0.15),
              FadeIn(f_two[0:3]), run_time=1.35)
    self.add(b2_lo, b2_hi)
    self.play(Restore(b2_lo), Restore(b2_hi), FadeIn(tag_2m), run_time=0.8)
    self.until(ends[3])

    # ------------------------------------------------------------ beat 5: columns -> m + Q
    self.play(*[t.animate.set_fill(SPARK, opacity=0.09) for t in cells], run_time=0.3)
    columns = [[tiles[r][c] for r in reversed(range(len(row_y)))] for c in range(len(col_x))]
    self.play(LaggedStart(*[LaggedStart(*[t.animate.set_fill(SPARK, opacity=0.45) for t in col],
                                        lag_ratio=0.2) for col in columns], lag_ratio=0.15),
              FadeIn(f_two[3:7]), run_time=1.35)
    self.add(seg_m)
    self.play(Restore(seg_m), FadeIn(tag_m), run_time=0.4)
    self.add(seg_q)
    self.play(Restore(seg_q), FadeIn(flecks), FadeIn(tag_q), run_time=0.4)
    self.until(ends[4])

    # ------------------------------------------------------------ beat 6: Q >= m
    cap("So Q is at least m.", run_time=0.5, added=[FadeOut(g_two), FadeIn(g_Qm)])
    drop = IN * m_h
    self.play(FadeOut(b2_lo), FadeOut(seg_m), FadeOut(tag_m), FadeOut(tag_2m),
              b2_hi.animate.shift(drop), seg_q.animate.shift(drop), flecks.animate.shift(drop),
              tag_q.animate.shift(drop), FadeIn(tag_m1), run_time=1.2)
    self.until(ends[5])

    # ------------------------------------------------------------ beat 7: the chain, Q flows
    cut = int(0.75 * len(ch_pts))
    liq_blue = poly(ch_pts[:cut + 1], BLUE, 7)
    liq_green = poly(ch_pts[cut:], TRI, 7)
    liq2 = poly(leg2_pts, TRI, 7)
    cap("The paper states: m independent points push the sum's limit to at least m.",
        run_time=0.35, added=[FadeOut(g_Qm), FadeIn(f_chain[0:3]), FadeIn(note)])
    self.play(Create(liq_blue, rate_func=linear), seg_q.animate.stretch(0.03, 2, about_edge=IN),
              FadeOut(flecks), FadeOut(tag_q), FadeIn(f_chain[3:5]), run_time=1.05)
    self.play(Create(liq_green, rate_func=linear), tri.animate.set_fill(TRI, opacity=0.55),
              FadeIn(f_chain[5:7]), run_time=0.45)
    self.play(Create(liq2, rate_func=linear), f_chain[6].animate.set_color(TRI), run_time=0.8)
    self.play(Rotate(needle, angle=-100 * DEGREES, axis=DOWN, about_point=dial_c),
              FadeIn(f_chain[7:9]), run_time=0.4)
    self.play(FadeIn(glow8), run_time=0.2)
    self.until(ends[6])

    # ------------------------------------------------------------ beat 8: the other direction
    tgrid = [-0.8 + 0.1 * i for i in range(len(a07_L5077))]
    assert a07_L5077[8] == 0.0 and abs(tgrid[8]) < 1e-12
    v_lo, v_hi, gy = -0.45, 0.75, 1.0

    def gp(t, v):
        return at(-4.6 + (t + 0.8) / 2.4 * 6.2, gy, 3.6 * (v - v_lo) / (v_hi - v_lo))

    first = next(i for i, v in enumerate(a07_L5077) if v >= v_lo)
    t_clip = tgrid[first - 1] + 0.1 * (v_lo - a07_L5077[first - 1]) / (a07_L5077[first] - a07_L5077[first - 1])
    gpts = [gp(t_clip, v_lo)] + [gp(tgrid[i], a07_L5077[i]) for i in range(first, len(tgrid))]
    graph = VMobject().set_points_smoothly(gpts)
    graph.set_stroke(CORAL, width=8).set_fill(opacity=0)
    graph_glow = glow(graph, CORAL)
    K7 = gp(0.0, 0.0)
    frame = Polygon(at(-4.6, gy, 0), at(1.6, gy, 0), at(1.6, gy, 3.6), at(-4.6, gy, 3.6))
    frame.set_fill(TILE, opacity=0.07).set_stroke(INK, width=1.5, opacity=0.35)
    zero_line = Line(gp(-0.8, 0.0), gp(1.6, 0.0)).set_stroke(GRAY, width=2.5, opacity=0.8)
    thread = Line(gp(0.0, v_lo), gp(0.0, v_hi)).set_stroke(INK, width=2, opacity=0.5)
    s1_tag = upright(MathTex("s = 1", color=INK, font_size=30), gp(0.0, v_lo) + RIGHT * 0.55 + OUT * 0.3)
    g_tag = upright(Text("order 3 at s = 1 (5077a1, computed for this film)", font_size=17, color=GRAY),
                    at(-0.35, gy, 0.75))
    plane = VGroup(frame, zero_line, thread, s1_tag, g_tag)

    Mq = np.array([[1, 0.4, 0.3], [-0.5, -1, 0.4], [0.2, -0.3, 1]], dtype=float)
    Qm, _ = np.linalg.qr(Mq)
    evec = []
    for j in range(3):
        q = Qm[:, j]
        evec.append(-q if q[1] > 0 else q)
    assert np.allclose(np.array(evec) @ np.array(evec).T, np.eye(3), atol=1e-9)
    e_len = 1.4
    e_arrows, e_tags = [], []
    for j, q in enumerate(evec):
        tip = K7 + e_len * q
        ln = Line(K7, tip).set_stroke(STRUCT, width=6)
        hd = Dot(tip, radius=0.09, color=STRUCT).rotate(PI / 2, axis=RIGHT)
        e_arrows.append(VGroup(ln, hd))
        e_tags.append(upright(MathTex(rf"e_{j + 1}", color=STRUCT).scale_to_fit_height(0.28),
                              tip + 0.42 * q + OUT * 0.12))

    def fcub(x):
        return x ** 3 - 7 * x + 6

    def cw(x, sign):
        disc = max(0.0, 1 + 4 * fcub(x))
        y = (-1 + sign * math.sqrt(disc)) / 2
        return at(-1.5 + 0.4 * x, -1.2 + 0.4 * (y + 0.5), 0.04)

    r1, r2, r3 = sorted(float(r.real) for r in np.roots([4, 0, -28, 25]))
    us = np.linspace(0, PI, 40)
    oval_x = [r1 + (r2 - r1) * (1 - math.cos(u)) / 2 for u in us]
    oval_pts = [cw(x, 1) for x in oval_x] + [cw(x, -1) for x in reversed(oval_x)][1:]
    br_x = [r3 + (2.8 - r3) * (k / 30) ** 2 for k in range(31)]
    br_pts = [cw(x, -1) for x in reversed(br_x)] + [cw(x, 1) for x in br_x][1:]
    cubic = VGroup(poly(oval_pts, GRAY, 4), poly(br_pts, GRAY, 4))
    cubic_all = VGroup(glow(cubic, GRAY), cubic)
    sparks, p_tags, beams = [], [], []
    for j, x in enumerate([-2.5, -0.5, 2.6]):
        assert 1 + 4 * fcub(x) > 0
        p = cw(x, 1)
        d = Dot(p + OUT * 0.02, radius=0.1, color=SPARK)
        sparks.append(VGroup(glow(d, SPARK, widths=((8, 0.4), (16, 0.2))), d))
        p_tags.append(MathTex(rf"P_{j + 1}", color=SPARK).scale_to_fit_height(0.3).move_to(p + UP * 0.42))
        beams.append(Line(K7 + e_len * evec[j], p).set_stroke(SPARK, width=3, opacity=0.7))

    trap = [cells, cell_tags, grooves, b2_hi, seg_q, tag_m1, liq_blue, liq_green, liq2]
    cap("The paper states: a zero of order r gives r independent rational points.", run_time=0.35,
        added=[FadeOut(g_chain), FadeOut(glow8), FadeIn(g_13)])
    self.play(*[FadeOut(o, shift=IN * 0.5) for o in trap], FadeIn(plane, shift=OUT * 0.5),
              run_time=0.6)
    self.play(Create(graph), *[Create(l) for l in graph_glow], run_time=0.9)
    self.play(LaggedStart(*[AnimationGroup(Create(a), FadeIn(t)) for a, t in zip(e_arrows, e_tags)],
                          lag_ratio=0.4), run_time=0.9)
    self.play(FadeIn(cubic_all),
              LaggedStart(*[AnimationGroup(Create(b), FadeIn(s, scale=2.0), FadeIn(t))
                            for b, s, t in zip(beams, sparks, p_tags)], lag_ratio=0.3),
              run_time=1.0)
    self.until(ends[7])

    # ------------------------------------------------------------ beat 9: back to the floor
    self.stop_orbit()
    cap("The paper states both inequalities. Together: the two ranks are equal.", run_time=0.35)
    conv_up = VGroup(plane, graph_glow, graph, *e_arrows, *e_tags, *beams)
    conv_src = conv_up.copy()
    y13, y12, yeq = g_13.get_center()[1], g_12.get_center()[1], g_eq.get_center()[1]
    g_12.set_opacity(0)
    g_eq.set_opacity(0)
    self.add(g_12, g_eq)

    def move13(m, a):
        x = 2.6 * sm(a, 0.0, 0.4) - 1.9 * sm(a, 0.45, 0.85)
        m.move_to(np.array([x, y13, 0.0]))
        m.set_opacity(1 - sm(a, 0.55, 0.85))

    def move12(m, a):
        x = -5.0 + 2.4 * sm(a, 0.0, 0.4) + 1.9 * sm(a, 0.45, 0.85)
        m.move_to(np.array([x, y12, 0.0]))
        m.set_opacity(sm(a, 0.0, 0.35) * (1 - sm(a, 0.55, 0.85)))

    def show_eq(m, a):
        m.set_opacity(sm(a, 0.6, 0.9))

    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=2.0,
             added=[morph(conv_up, conv_src, at(0, gy, 0), 0, -PI / 2, 1.0, 0.0),
                    Rotate(tri_grp, angle=-PI / 2, axis=RIGHT, about_point=tri_base),
                    Rotate(dial_grp, angle=-PI / 2, axis=RIGHT, about_point=dial_c),
                    UpdateFromAlphaFunc(g_13, move13, rate_func=linear),
                    UpdateFromAlphaFunc(g_12, move12, rate_func=linear),
                    UpdateFromAlphaFunc(g_eq, show_eq, rate_func=linear)])
    self.remove(conv_up, g_13, g_12)
    self.until(ends[8])

    # ------------------------------------------------------------ beat 10: the equals sign
    self.play(FadeIn(eq_glow, rate_func=there_and_back),
              *[s.animate(rate_func=there_and_back).scale(1.8) for s in sparks], run_time=0.8)
    self.until(ends[9])


# ----------------------------------------------------------------------
# Act 8: A preprint states: the two ranks are equal. (28.4 s)
# ----------------------------------------------------------------------
# Data of this act (computed for this film; rows of the data section, verbatim).
a08_V3 = np.array([[1.1699, 0.0000, 0.0000],
                   [-0.5931, 0.9237, 0.0000],
                   [-0.0341, -0.7953, 0.5977]])
a08_PAIRING3 = np.array([[1.3686, -0.6939, -0.0398],
                         [-0.6939, 1.2051, -0.7145],
                         [-0.0398, -0.7145, 0.9909]])
a08_TL13 = {"11a3": 0.199, "37a1": 1.069, "389a1": 1.901, "5077a1": 2.712}
a08_RANK = {"11a3": 0, "37a1": 1, "389a1": 2, "5077a1": 3}
a08_COL = {"11a3": "#c8d4e6", "37a1": "#35d6e6", "389a1": "#f0c64a", "5077a1": CORAL}
a08_SPARK = "#ffe9b0"
a08_ARROW = "#ffb59c"


def act_08(self):
    rng = random.Random(8)
    C = self.S

    # ---------------------------------------------------------------- checks
    assert np.allclose(a08_V3 @ a08_V3.T, a08_PAIRING3, atol=3e-3)
    gaps = {k: abs(a08_TL13[k] - a08_RANK[k]) for k in a08_TL13}
    assert all(g > 0.05 for g in gaps.values())      # needles stop short of the ticks

    # ---------------------------------------------------------------- world
    floor = Rectangle(width=46, height=34, stroke_width=0,
                      fill_color="#11131c", fill_opacity=0.92).move_to(self.at(0, 3, -0.03))
    haze = VGroup(
        Ellipse(width=20, height=11, stroke_width=0, fill_color="#1b1f4a",
                fill_opacity=0.35).move_to(self.at(-3.5, 1.5, -0.02)),
        Ellipse(width=18, height=10, stroke_width=0, fill_color="#12403f",
                fill_opacity=0.30).move_to(self.at(4.5, -0.5, -0.02)),
        Ellipse(width=30, height=5, stroke_width=0, fill_color="#d4a27f",
                fill_opacity=0.06).move_to(self.at(0, 9.5, -0.02)),
    )
    stars = VGroup()
    for _ in range(44):
        x, y = rng.uniform(-10.5, 10.5), rng.uniform(-4.5, 9.5)
        if abs(x) < 6.0 and -3.2 < y < 0.6:
            y += 4.5
        stars.add(Dot(self.at(x, y, -0.01), radius=rng.uniform(0.018, 0.045),
                      color=INK, fill_opacity=rng.uniform(0.25, 0.7)))
    stars.add_updater(lambda m, dt: m.shift(RIGHT * 0.06 * dt))
    pool = Circle(radius=2.4, stroke_width=0, fill_color=CORAL,
                  fill_opacity=0.07).move_to(self.at(0, 0.9, 0))
    pool2 = Circle(radius=1.3, stroke_width=0, fill_color=CORAL,
                   fill_opacity=0.08).move_to(self.at(0, 0.9, 0))
    self.add(floor, haze, stars, pool, pool2)

    # ---------------------------------------------------------------- a8_crystal
    idx = list(itertools.product(range(-2, 3), repeat=3))
    raw = {n: n[0] * a08_V3[0] + n[1] * a08_V3[1] + n[2] * a08_V3[2] for n in idx}
    W3 = max(p[0] for p in raw.values()) - min(p[0] for p in raw.values())
    S8 = 4.2 / W3
    O3 = self.at(0, 0.9, 1.1)

    def lat(n):
        return O3 + S8 * raw[tuple(n)]

    edges = VGroup()
    for a, b in itertools.product(range(-2, 3), repeat=2):
        for ends in (((-2, a, b), (2, a, b)), ((a, -2, b), (a, 2, b)), ((a, b, -2), (a, b, 2))):
            edges.add(Line(lat(ends[0]), lat(ends[1]), color=CORAL,
                           stroke_width=2.2, stroke_opacity=0.22))
    layers = []
    all_dots = []
    for k in range(-2, 3):
        layer = VGroup()
        for n in idx:
            if n[2] != k or n == (0, 0, 0):
                continue
            d = Dot(lat(n), radius=0.07, color=CORAL, fill_opacity=1.0)
            d.set_stroke(CORAL, width=5, opacity=0.3)
            layer.add(d)
            all_dots.append(d)
        layers.append(layer)
    origin = Dot(O3, radius=0.11, color=a08_SPARK)
    origin.set_stroke(a08_SPARK, width=9, opacity=0.35)
    arrows = VGroup()
    tips = VGroup()
    for i in range(3):
        n = [0, 0, 0]
        n[i] = 1
        arrows.add(Line(O3, lat(n), color=a08_ARROW, stroke_width=14, stroke_opacity=0.12))
        arrows.add(Line(O3, lat(n), color=a08_ARROW, stroke_width=7, stroke_opacity=0.5))
        t = Dot(lat(n), radius=0.1, color=a08_ARROW)
        tips.add(t)
        all_dots.append(t)
    all_dots.append(origin)

    lvl = ValueTracker(0.5)

    def twinkle(k):
        def upd(m, dt):
            m.tt += dt
            a = lvl.get_value() * (0.76 + 0.24 * math.sin(2.4 * m.tt + 1.3 * k))
            m.set_fill(opacity=a)
            m.set_stroke(opacity=0.3 * a)
        return upd

    for k, layer in enumerate(layers):
        layer.tt = 0.0
        layer.add_updater(twinkle(k))
    self.add(lvl, edges, *layers, arrows, tips, origin)
    self.camera.add_fixed_orientation_mobjects(*all_dots)

    # ---------------------------------------------------------------- a8_dials
    base_y = -2.6
    base_pt = self.at(0, base_y, 0)

    def dial_angle(v):
        return PI * (1 - (v + 0.2) / 3.4)

    def unit(a):
        return np.array([math.cos(a), math.sin(a), 0.0])

    R = 0.75
    dial = {}
    dials = VGroup()
    for name, x in zip(("11a3", "37a1", "389a1", "5077a1"), (-3.6, -1.2, 1.2, 3.6)):
        col = a08_COL[name]
        c = self.at(x, base_y + 0.74, 0)
        arc = Arc(radius=R, start_angle=0, angle=PI, arc_center=c, color=col, stroke_width=7)
        arc_glow = Arc(radius=R, start_angle=0, angle=PI, arc_center=c, color=col,
                       stroke_width=16, stroke_opacity=0.18)
        ticks = VGroup()
        for k in range(4):
            u = unit(dial_angle(k))
            if k == a08_RANK[name]:
                ticks.add(Line(c + 0.72 * R * u, c + 1.2 * R * u, color=INK, stroke_width=6))
            else:
                ticks.add(Line(c + 0.84 * R * u, c + 1.0 * R * u, color=GRAY, stroke_width=3))
        u = unit(dial_angle(a08_TL13[name]))
        needle = VGroup(Line(c, c + 0.9 * R * u, color=col, stroke_width=5),
                        Dot(c, radius=0.06, color=col))
        readout = DecimalNumber(a08_TL13[name], num_decimal_places=3, font_size=30, color=col)
        label = Text(name, font_size=19, color=GRAY)
        row = VGroup(label, readout).arrange(RIGHT, buff=0.14).move_to(c + DOWN * 0.27)
        d = VGroup(arc_glow, arc, ticks, needle, readout, label)
        dial[name] = d
        dials.add(d)
    tag = VGroup(MathTex(r"T_L", font_size=28, color=GRAY),
                 Text("at L = 13 · computed for this film · bright tick: stated limit",
                      font_size=19, color=GRAY)).arrange(RIGHT, buff=0.12)
    tag.move_to(self.at(0, base_y + 0.15, 0))
    dials.add(tag)
    dials.rotate(PI / 2, axis=RIGHT, about_point=base_pt)

    # ---------------------------------------------------------------- plates
    PW = 10.9

    def fit(m, w=PW - 0.4):
        if m.width > w:
            m.scale_to_fit_width(w)
        return m

    def body_of(content, h):
        strut = Rectangle(width=PW, height=h, stroke_width=0, fill_opacity=0)
        content.move_to(strut)
        return VGroup(strut, content)

    # a8_plate_thm
    thm_head = Text("Theorem 1.1, as the paper states it. For every elliptic curve E/Q:",
                    font_size=24, color=GRAY)
    thm = MathTex(r"\mathrm{rank}\,", r"E(\mathbb{Q})", r"=", r"\mathrm{ord}_{s=1}",
                  r"L(E, s)", font_size=64)
    thm[0].set_color(CORAL)
    thm[1].set_color(CORAL)
    thm[2].set_color(INK)
    thm[3].set_color(BLUE)
    thm[4].set_color(BLUE)
    thm_rows = VGroup(thm_head, thm).arrange(DOWN, buff=0.4)
    eq_glow = glow(thm[2], INK, widths=((7, 0.35), (14, 0.15)))
    glow_ops = [0.35, 0.15]
    for g in eq_glow:
        g.set_stroke(opacity=0)
    for part in thm:
        part.set_fill(opacity=0)
    thm_body = body_of(VGroup(eq_glow, thm_rows), 1.9)

    # a8_known1
    k1_title = Text("Known before the paper", font_size=22, color=GOLD)
    k1_a = Text("Mordell–Weil: the rational points are finitely generated.", font_size=26, color=INK)
    k1_b = VGroup(Text("Hasse:", font_size=26, color=INK),
                  MathTex(r"|a_p| \le 2\sqrt{p}", font_size=36, color=INK),
                  Text(".", font_size=26, color=INK)).arrange(RIGHT, buff=0.14)
    k1_b[2].align_to(k1_b[0], DOWN).shift(LEFT * 0.08)
    k1_c = Text("Modularity: Wiles; Taylor–Wiles; Breuil–Conrad–Diamond–Taylor.",
                font_size=26, color=INK)
    for m in (k1_a, k1_c):
        fit(m)
    k1 = VGroup(k1_title, k1_a, k1_b, k1_c).arrange(DOWN, buff=0.17)
    if k1.height > 1.8:
        k1.scale_to_fit_height(1.8)
    k1_body = body_of(k1, 1.9)

    # a8_known2
    k2_title = Text("Known before the paper", font_size=22, color=GOLD)
    k2_a = VGroup(
        Text("Gross–Zagier, Kolyvagin: the two ranks are equal when the analytic rank is",
             font_size=23, color=INK),
        MathTex(r"\le 1.", font_size=32, color=INK)).arrange(RIGHT, buff=0.14)
    k2_b = Text("Bhargava–Skinner–Zhang: equal for a majority of curves ordered by height.",
                font_size=23, color=INK)
    k2_c = Text("Goldfeld: the product asymptotic implies rank equality",
                font_size=23, color=INK)
    k2_d = Text("and the Riemann hypothesis for L(E, s).", font_size=23, color=INK)
    for m in (k2_a, k2_b, k2_c, k2_d):
        fit(m)
    k2 = VGroup(k2_title, k2_a, k2_b, k2_c, k2_d).arrange(DOWN, buff=0.13)
    if k2.height > 1.8:
        k2.scale_to_fit_height(1.8)
    k2_body = body_of(k2, 1.9)

    # a8_status
    s1 = Text("Preprint. Author line: OpenAI.", font_size=26, color=INK)
    s2 = Text("Not refereed, as far as we know.", font_size=26, color=INK)
    s3 = Text("The paper states only the rank equality:", font_size=26, color=INK)
    s4 = VGroup(Text("“We do not determine", font_size=26, color=INK),
                MathTex(r"c_{r_{\mathrm{alg}}}", font_size=36, color=GRAY),
                Text("in general.”", font_size=26, color=INK)).arrange(RIGHT, buff=0.12)
    s4[1].shift(DOWN * 0.06)
    s5 = Text("This film proves nothing.", font_size=34, color=INK, weight=BOLD)
    status = VGroup(s1, s2, s3, s4, s5).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    if status.height > 2.5:
        status.scale_to_fit_height(2.5)
    s5.set_fill(opacity=0)
    status_body = body_of(status, 2.6)

    # ================================================================ beat 1
    self.headline("A preprint states: the two ranks are equal.", hold=1.7, size=66, fade=0.8)
    self.until(5.0)

    # ================================================================ beat 2
    self.cam(center=self.at(0, -0.4, 1.3), phi=62, theta=-110, zoom=1.0, run_time=2.4,
             added=[lvl.animate.set_value(1.0), FadeIn(dials)])
    self.orbit(0.04)
    self.caption("Four table curves, computed for this film.", run_time=0.2)
    self.until(7.6)

    # ================================================================ beat 3
    self.caption("The lattice's dimension equals the order of the zero.", run_time=0.35)
    self.card(thm_body, run_time=0.6)
    writes = [thm[i].animate.set_fill(opacity=1) for i in range(5)]
    glows = [g.animate.set_stroke(opacity=o) for g, o in zip(eq_glow, glow_ops)]
    self.play(LaggedStart(writes[0], writes[1], AnimationGroup(writes[2], *glows),
                          writes[3], writes[4], lag_ratio=0.55), run_time=2.0)
    self.until(11.4)

    # ================================================================ beat 4
    self.card(k1_body, run_time=0.8)
    self.caption("Known before the paper, as the paper itself recalls.", run_time=0.35)
    self.until(14.4)

    # ================================================================ beat 5
    self.card(k2_body, run_time=0.8)
    self.caption("Before: equality known for analytic rank 0 or 1. The paper states: every curve.",
                 run_time=0.35)
    for _ in range(2):
        self.play(*[VGroup(*dial[n][0:4]).animate(rate_func=there_and_back).scale(
            1.18, about_point=dial[n][1].get_bottom()) for n in ("389a1", "5077a1")],
            run_time=0.6)
    self.until(17.8)

    # ================================================================ beat 6
    self.card(status_body, run_time=0.8)
    self.caption("Four table curves, ranks known before. These numbers cannot test the theorem.",
                 run_time=0.35)
    self.until(20.4)
    self.play(s5.animate.set_fill(opacity=1), run_time=0.8)
    self.until(24.8)

    # ================================================================ beat 7
    self.stop_orbit()
    self.pull_back(run_time=2.2,
                   added=[Rotate(dials, angle=-PI / 2, axis=RIGHT, about_point=base_pt)])
    self.until(27.0)


class RankHiddenInPointCountsJourney(MythosKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06, 7: act_07, 8: act_08}
