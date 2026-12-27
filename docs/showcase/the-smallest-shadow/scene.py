"""TheSmallestShadowJourney: an Astra film in 6 acts, 210 s.

Prompt: Make a generous, unhurried, deeply explanatory 3D mathematical film about ONE result only, Lemma 2.1

Written act by act by the Astra chain (astra.film.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'TheSmallestShadowJourney', 'palette': {'background': '#0c0c0b', 'text': '#faf9f5', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'One edge can disappear into a single point', 'seconds': 26.0}, {'n': 2, 'title': 'One arrow can carry a face’s area and direction', 'seconds': 31.0}, {'n': 3, 'title': 'Follow one ray through the solid', 'seconds': 40.0}, {'n': 4, 'title': 'Two pairs of faces measure the shadow', 'seconds': 33.0}, {'n': 5, 'title': 'The vertical part is hidden in both measurements', 'seconds': 45.0}, {'n': 6, 'title': 'Our first triangle reaches the limit', 'seconds': 35.0}]}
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
import itertools
from fractions import Fraction
from itertools import combinations


# ----------------------------------------------------------------------
# Act 1: One edge can disappear into a single point (26 s)
# ----------------------------------------------------------------------
def act_01(self):
    # OpenAI, Finite angular cylinder covers below the half-area bound,
    # September 27, 2026. Definition (1.4) and Section 2, Lemma 2.1.
    # openai/math revision 0364b3e06d1c3b91010358658966a9ae79491f15
    # This act exhibits one attainable area. The lower bound comes later.
    # Act one starts after the kit's short deck fade. Complete the entrance
    # in whole frames, excluding the setup frames trimmed by the assembler.
    fps = config.frame_rate
    spent = round(self.renderer.time * fps) - SETUP_FRAMES
    remaining = round(FLY_TIME * fps) - spent
    if remaining > 0:
        self.cam(center=self.at(), phi=0, theta=-90, zoom=0.87,
                 rate_func=there_and_back, run_time=remaining / fps)
    # The first authored beat still begins at exactly FLY_TIME.
    self._t0 = self.renderer.time - FLY_TIME
    self.deck.set_stroke(opacity=0.085)
    headline_1 = self.fixed(Text(
        "One edge can disappear\ninto a single point.", font_size=72,
        weight=BOLD, color=INK, line_spacing=0.9))
    if headline_1.width > 12.8:
        headline_1.scale_to_fit_width(12.8)
    self.play(FadeIn(headline_1), run_time=0.6)
    self.wait(1.6)
    self.play(FadeOut(headline_1), run_time=0.6)
    self.until(4.8)

    norm = np.linalg.norm

    def unit(v):
        return v / norm(v)

    def integer(x):
        assert math.isclose(x, round(x), abs_tol=1e-12)
        return str(round(x))

    H = math.sqrt(2)
    Xp, Xm, Yp, Ym = points = np.array(
        [(1, 0, 0), (-1, 0, 0), (0, 1, H), (0, -1, H)], dtype=float)
    low, high = (Xp + Xm) / 2, (Yp + Ym) / 2
    C = points.mean(axis=0)
    pairs = [(1, 0), (3, 2)] + [(i, j) for i in (0, 1) for j in (2, 3)]
    lengths = np.array([norm(points[i] - points[j]) for i, j in pairs])
    assert np.allclose(lengths, lengths[0])
    rad = r"\sqrt" + integer(norm(high - low)**2)
    foot = Yp - (high - low)
    steps = np.diff([Xp, low, foot, Yp], axis=0)
    squares = np.sum(steps**2, axis=1)
    ex = unit(Xp - Xm)
    d = 3
    initial = unit(np.array([3., 1., 1.]))
    pivot = C + d * ex / 2

    # A time window within the current camera move, in seconds.
    def ramp(t, a, b):
        return smooth(np.clip((t - a) / (b - a), 0., 1.))

    def opacity(obj, value):
        # Preserve the separate fill and outline opacities of each layer.
        for m in obj.family_members_with_points():
            if not hasattr(m, "a01_op"):
                m.a01_op = (m.get_fill_opacity(), m.get_stroke_opacity())
            f, s = m.a01_op
            m.set_fill(opacity=f * value, family=False)
            m.set_stroke(opacity=s * value, family=False)

    def caption(text):
        # Compact italic type, preserving the full cap height on long lines.
        words = Text(text, font="Liberation Sans", font_size=30, color=INK, slant=ITALIC)
        if words.width > 13:
            words.stretch_to_fit_width(13)
        back = Rectangle(width=words.width + 0.35, height=words.height + 0.24,
                         stroke_width=0, fill_color=BG, fill_opacity=0.93)
        return self.fixed(VGroup(back, words).move_to(3.27 * DOWN))

    def card(body):
        plate = RoundedRectangle(width=body.width + 0.64, height=body.height + 0.32,
                                 corner_radius=0.12, fill_color=BG, fill_opacity=0.96,
                                 stroke_color=GRAY, stroke_opacity=0.25, stroke_width=1)
        return self.fixed(VGroup(plate, body).move_to(3.12 * UP))

    # Each change retires the old line completely before lettering the next.
    # Keep the fixed layers on the very same clock as the spatial construction.
    cap, top, layer = None, None, None

    def sweep(end, phi, theta, objects, animate, words, new_top,
              replace_at=0., lettering=None, extra=(), foreground=(), ease=linear):
        nonlocal cap, top, layer
        if layer is not None:
            self.remove(layer)
        incoming = caption(words) if words is not None else cap
        overlays = [m for m in (cap, top) if m is not None]
        if incoming is not cap:
            overlays.append(incoming)
        if new_top is not None and new_top is not top:
            overlays.append(new_top)
        layer = VGroup(*objects, *overlays, *foreground)
        duration = round(end - self.now(), 8)

        def frame(group, alpha):
            t = duration * alpha
            animate(t)
            if incoming is not cap:
                if cap is not None:
                    opacity(cap, 1 - ramp(t, 0, 0.13))
                opacity(incoming, ramp(t, 0.13 if cap is not None else 0, 0.32))
            if new_top is not top:
                if top is not None:
                    opacity(top, 1 - ramp(t, replace_at, replace_at + 0.13))
                if new_top is not None:
                    opacity(new_top, ramp(t, replace_at + 0.14, replace_at + 0.37))
            if lettering is not None:
                lettering(t)

        frame(layer, 0)
        self.add(layer)
        self.cam(center=self.at(), phi=phi, theta=theta, zoom=1, run_time=duration,
                 added=[UpdateFromAlphaFunc(layer, frame), *extra], rate_func=ease)
        cap, top = incoming, new_top
        self.until(end)

    def stage(p):
        return self.at(*(1.45 * (p - C)))

    def rod(a, b, color, radius):
        return Line3D(a, b, thickness=radius, color=color, resolution=(2, 6),
                      stroke_width=0)

    def bead(p, color, radius):
        return Dot3D(point=p, radius=radius, color=color, resolution=(4, 6),
                     stroke_width=0)

    def path(coords, color, width, strength=1):
        curve = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=strength)
        return curve.set_points_as_corners(coords)

    def corner(p, v, w, size):
        v, w = size * unit(v), size * unit(w)
        return [p + v, p + v + w, p + w]

    def trace(curve, source, fraction):
        curve.pointwise_become_partial(source, 0, fraction)
        curve.set_stroke(opacity=source.get_stroke_opacity() * min(1, fraction * 8))

    vertices = VGroup(*[bead(stage(p), INK, 0.085) for p in points])
    edges = VGroup(*[rod(stage(points[i]), stage(points[j]), INK, 0.024)
                     for i, j in pairs])
    height_marker_1 = VGroup(rod(stage(low), stage(high), OLIVE, 0.036),
                             *[bead(stage(p), OLIVE, 0.071) for p in (low, high)])
    faces = VGroup()
    normals = []
    for inds, color in [([0, 2, 3], CORAL), ([1, 3, 2], GOLD),
                        ([2, 0, 1], BLUE), ([3, 1, 0], OLIVE)]:
        a, b, c = points[inds]
        N = np.cross(b - a, c - a) / 2
        if N @ ((a + b + c) / 3 - C) < 0:
            b, c, N = c, b, -N
        normals.append(N)
        assert math.isclose(norm(N), math.sqrt(3))
        faces.add(Polygon(*map(stage, (a, b, c)), fill_color=color, fill_opacity=0.25,
                          stroke_width=0.9, stroke_color=color, stroke_opacity=0.55
                          ).set_shade_in_3d(True))
    assert np.allclose(np.sum(normals, axis=0), 0)
    frame_1 = VGroup(edges, vertices, height_marker_1)
    solid_1 = VGroup(faces, frame_1)

    height_and_vertices = MathTex(
        r"H", r"=", rad, r",\qquad",
        rf"(\pm{integer(Xp[0])},{integer(Xp[1])},{integer(Xp[2])})", r",\qquad",
        rf"({integer(Yp[0])},\pm{integer(Yp[1])},H)", font_size=43, color=INK)
    for i in (0, 2):
        height_and_vertices[i].set_color(OLIVE)
    height_and_vertices[6][-2].set_color(OLIVE)
    first_card = card(height_and_vertices)
    triples = (height_and_vertices[4], height_and_vertices[6])
    signs = (triples[0][1], triples[1][3])
    sign_bars = self.fixed(VGroup(*[
        Underline(sign, buff=0.055, stroke_width=3, color=GOLD) for sign in signs]))
    dot_sizes = np.ones(len(vertices))

    def pair_focus(t):
        # The first triple describes X+ and X-, the second Y+ and Y-.
        lower = ramp(t, 1.41, 1.62) * (1 - ramp(t, 2.06, 2.25))
        upper = ramp(t, 2.25, 2.44) * (1 - ramp(t, 3.05, 3.27))
        return lower, upper

    def match_signs(t):
        focus = pair_focus(t)
        visible = ramp(t, 1.41, 1.64)
        for j, sign in enumerate(signs):
            sign.set_color(interpolate_color(ManimColor(INK), ManimColor(GOLD), focus[j]))
            opacity(triples[j], visible * (1 - 0.62 * focus[1-j]))
            opacity(sign_bars[j], visible * focus[j])

    def build(t):
        focus = pair_focus(t)
        for i, dot in enumerate(vertices):
            start = 0.07 if i < 2 else 1.12
            opacity(dot, ramp(t, start, start + 0.29))
            accent = focus[i // 2]
            dot.set_color(interpolate_color(ManimColor(INK), ManimColor(GOLD), accent))
            size = 1 + 0.65 * accent
            dot.scale(size / dot_sizes[i], about_point=stage(points[i]))
            dot_sizes[i] = size
        opacity(edges[0], ramp(t, 0.26, 0.65))
        opacity(height_marker_1, ramp(t, 0.6, 1.16))
        opacity(edges[1], ramp(t, 1.27, 1.61))

    connect = LaggedStart(*[
        FadeIn(e, rate_func=squish_rate_func(smooth, 0.55, 0.64))
        for e in edges[2:]], lag_ratio=0.15)
    sweep(8.2, 62, -69, [VGroup(*edges[:2]), vertices, height_marker_1], build,
          "Two perpendicular edges sit at different heights, each two units long.",
          first_card, replace_at=1.27, lettering=match_signs, extra=[connect],
          foreground=[sign_bars])
    self.remove(*edges[2:], connect.mobject)

    regular_edge_check = MathTex(
        "+".join(integer(x) for x in squares[:2]), r"+", r"H^2", r"=",
        integer(sum(squares)), r"=", integer(lengths[2]) + r"^2",
        font_size=48, color=INK)
    regular_edge_check[2].set_color(OLIVE)
    regular_edge_check[6].set_color(GOLD)
    check_card = card(regular_edge_check)
    details = [
        ([Xp, low, foot], GRAY, 4, 0., 0.48),
        (corner(low, Xp - low, foot - low, 0.18), INK, 3, 0.28, 0.5),
        ([Xp, foot], GOLD, 4, 0.43, 0.75),
        ([foot, Yp], OLIVE, 5, 0.66, 1.02),
        (corner(foot, Xp - foot, Yp - foot, 0.17), INK, 3, 0.87, 1.13),
        ([Xp, Yp], GOLD, 5, 1., 1.37)]
    sources = [path(list(map(stage, pts)), col, width) for pts, col, width, _, _ in details]
    edge_steps_1 = VGroup(*[line.copy() for line in sources])
    pulse = VGroup(*[path([stage(points[i]), stage(points[j])], GOLD, 7) for i, j in pairs])
    bars = VGroup(*[Underline(regular_edge_check[i], buff=0.06, stroke_width=2,
                              color=OLIVE if i == 2 else GOLD) for i in (0, 2, 6)])
    self.fixed(bars)
    bar_shapes = bars.copy()

    def check(t):
        for m, src, (_, _, _, start, end) in zip(edge_steps_1, sources, details):
            trace(m, src, ramp(t, start, end))
            m.set_stroke(opacity=m.get_stroke_opacity() * (1 - ramp(t, 1.4, 1.87)))
        opacity(pulse, 0.82 * ramp(t, 1.29, 1.55) * (1 - ramp(t, 1.55, 1.99)))
        for bar, src, start in zip(bars, bar_shapes, (0.34, 0.78, 1.22)):
            trace(bar, src, ramp(t, start, start + 0.32))
            bar.set_stroke(opacity=bar.get_stroke_opacity() * (1 - ramp(t, 1.65, 2.)))

    fill_faces = LaggedStart(*[
        FadeIn(face, rate_func=squish_rate_func(smooth, 0.6, 0.66))
        for face in faces], lag_ratio=0.06)
    sweep(11., 62, -55, [frame_1, edge_steps_1, pulse], check,
          "Adding the squared steps shows that every connecting edge also measures two.",
          check_card, extra=[fill_faces], foreground=[bars])
    self.remove(*faces, fill_faces.mobject)

    # Model coordinates stay independent of the observer. Transport the
    # receiver's first tangent instead of choosing a new axis on each frame.
    axis = unit(np.cross(ex, initial))
    angle = math.acos(initial @ ex)
    tangent = rotation_matrix(angle, axis) @ UP

    def direction(s):
        return unit((1 - s) * ex + s * initial)

    def project(u):
        return points + np.outer(d - (points - C) @ u, u)

    def basis(u, previous):
        v = previous - (previous @ u) * u
        if norm(v) < 1e-10:
            seed = np.eye(3)[np.argmin(np.abs(u))]
            v = seed - (seed @ u) * u
        v = unit(v)
        return v, np.cross(u, v)

    def corners(u, v, w):
        return np.array([C + d*u + 1.8*(i*v + j*w)
                         for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]])

    def boundary(q, v, w):
        # Monotone chain on distinct points. At exact x alignment the two
        # lower model points have exactly the same floating-point image.
        by_uv = {(p @ v, p @ w): p for p in q}
        keys = sorted(by_uv)

        def chain(seq):
            out = []
            for c in seq:
                while len(out) >= 2:
                    a, b = out[-2:]
                    if (b[0]-a[0])*(c[1]-a[1]) > (b[1]-a[1])*(c[0]-a[0]):
                        break
                    out.pop()
                out.append(c)
            return out

        cycle = chain(keys)[:-1] + chain(keys[::-1])[:-1]
        boundary_points = np.array([by_uv[k] for k in cycle])
        assert len(cycle) == len(keys)
        oriented = np.cross(boundary_points, np.roll(boundary_points, -1, axis=0))
        normal = np.cross(v, w)
        union_area = abs(np.sum(oriented, axis=0) @ normal) / 2
        assert math.isclose(union_area, sum(abs(N @ normal) for N in normals) / 2)
        return boundary_points

    # Fit one common scale to perspective bounds at the critical views.
    # A vertical translation follows the receiver tilt, never the observer.
    def lift(s, turn):
        # Rotate about one fixed display axis during the face-on approach.
        # It brings the receiver centre down from the card's lower margin.
        offset = 0.62 * ex
        return ((0.31 - 1.15*s) * OUT + offset
                - rotation_matrix(turn, UP) @ offset)

    frontal = -30 * DEGREES
    scale = 1.12
    for s, phi, theta, turn in [(1, 62, -51, 0), (1, 62, -30, 0),
                                (0.5, 61, -24, 0), (0, 60, -19, 0),
                                (0, 60, -15, 0), (0, 60, 0, frontal)]:
        u = direction(s)
        v = rotation_matrix(math.acos(np.clip(u @ ex, -1, 1)), axis) @ UP
        box = np.vstack([points, corners(u, v, np.cross(u, v))])
        offsets = (box - pivot) @ rotation_matrix(turn, UP).T
        view = rotation_matrix(-phi * DEGREES, RIGHT) @ rotation_matrix(
            -theta * DEGREES - PI/2, OUT)
        for trial in range(80):
            camera_points = (scale * offsets + lift(s, turn)) @ view.T
            xy = camera_points[:, :2] * (20 / (20 - camera_points[:, 2:]))
            if np.max(abs(xy[:, 0])) < 6.5 and -2.92 < min(xy[:, 1]) and max(xy[:, 1]) < 2.62:
                break
            scale *= 0.99

    def pose(s, turn=0):
        rot = rotation_matrix(turn, UP)

        def place(p):
            return self.at(*(scale * (rot @ (p - pivot)) + lift(s, turn)))
        return place

    place0 = pose(1)
    # All rods, faces, caps and points share the same similarity transform.
    old_scale, old_center, old_turn = 1.45, stage(C), 0.

    def move_solid(place, turn=0., fraction=1.):
        nonlocal old_scale, old_center, old_turn
        new_scale = (1 - fraction) * 1.45 + fraction * scale
        center = (1 - fraction) * stage(C) + fraction * place(C)
        if new_scale != old_scale:
            solid_1.scale(new_scale / old_scale, about_point=old_center)
        if turn != old_turn:
            solid_1.rotate(turn - old_turn, axis=UP, about_point=old_center)
        solid_1.shift(center - old_center)
        old_scale, old_center, old_turn = new_scale, center, turn

    unit_projection_direction = MathTex(
        r"u", r"=", r"(u_x,u_y,u_z)", r",\qquad", r"\lVert u\rVert",
        r"=", integer(norm(initial)), font_size=44, color=INK)
    for i in (0, 2, 4):
        unit_projection_direction[i].set_color(BLUE)
    for i in (0, 3, 6, -1):
        unit_projection_direction[2][i].set_color(INK)
    projection_card = card(unit_projection_direction)
    unit_arrow = Arrow3D(start=place0(C), end=place0(C + initial), thickness=0.036,
                         height=0.23, base_radius=0.105, color=BLUE, resolution=8)
    last_tail = place0(C)
    last_dir = initial
    last_size = 1.

    def point_arrow(tail, vec, length):
        nonlocal last_tail, last_dir, last_size
        cross = np.cross(last_dir, vec)
        if norm(cross) > 0:
            unit_arrow.rotate(math.atan2(norm(cross), last_dir @ vec),
                              axis=unit(cross), about_point=last_tail)
        if last_size != length:
            unit_arrow.scale(length / last_size, about_point=last_tail)
        unit_arrow.shift(tail - last_tail)
        last_tail, last_dir, last_size = tail, vec, length

    receiver = VMobject(fill_color=BLUE, stroke_color=GRAY, stroke_width=1.6)
    guides = VGroup(*[VMobject(stroke_color=BLUE, stroke_width=2.3) for p in points])
    normal_marks = VGroup(*[VMobject(stroke_color=BLUE, stroke_width=2.2) for _ in (2, 3)])
    hull = VMobject(stroke_color=GOLD, stroke_width=3.8, fill_color=GOLD)
    landings = VGroup(*[VMobject(fill_color=GOLD, stroke_color=INK,
                                 stroke_width=1.2) for p in points])
    # The rings follow the actual lower images, even when the separation
    # becomes smaller than a marker. Only exact coincidence retires one.
    rings = VGroup(*[VGroup(*[VMobject(stroke_color=GOLD, stroke_width=width,
                                       fill_opacity=0) for width in (14, 7, 2)])
                     for _ in range(2)])
    projection_1 = VGroup(receiver, guides, unit_arrow, normal_marks, hull, rings, landings)
    ring = np.linspace(0, TAU, 21)

    def draw_projection(s, turn=0., t=3., recess=1., focus=0.):
        nonlocal tangent
        here = pose(s, turn)
        u = direction(s)
        tangent, w = basis(u, tangent)
        v = tangent
        q = project(u)
        rim = [here(p) for p in corners(u, v, w)]
        receiver.set_points_as_corners(rim + rim[:1])
        appear = ramp(t, 0.84, 1.37)
        receiver.set_fill(opacity=0.1 * appear).set_stroke(opacity=0.68 * appear)
        growth = ramp(t, 0.63, 1.12)
        point_arrow(here(C), rotation_matrix(turn, UP) @ u, max(growth, 0.001))
        opacity(unit_arrow, growth * recess)
        for i, (a, b) in enumerate(zip(points, q)):
            travel = ramp(t, 1.1 + 0.06*i, 1.7 + 0.06*i)
            guides[i].set_points_as_corners([here(a), here(a + travel * (b-a))])
            guides[i].set_stroke(opacity=0.88 * travel * recess)
            radius = 0.068 if i < 2 else 0.055
            disk = [here(b + radius * (v * math.cos(x) + w * math.sin(x))) for x in ring]
            landings[i].set_points_as_corners(disk)
            visible = ramp(t, 1.59 + 0.06*i, 1.83 + 0.06*i)
            if i == 1 and np.array_equal(q[0], q[1]):
                visible = 0.
            landings[i].set_fill(opacity=visible).set_stroke(opacity=visible)
            if i < 2:
                landings[i].set_fill(color=interpolate_color(
                    ManimColor(GOLD), ManimColor(INK), focus))
                guides[i].set_stroke(width=2.3 + 1.4*focus)
                ring_radius = 0.14 + 0.025*focus
                border = [here(b + ring_radius*(v*math.cos(x) + w*math.sin(x)))
                          for x in ring]
                for stroke, strength in zip(rings[i], (0.08, 0.2, 1.)):
                    stroke.set_points_as_corners(border)
                    stroke.set_stroke(opacity=strength * visible * focus)
        for mark, k, sign in zip(normal_marks, (2, 3), (1, -1)):
            elbow = corner(q[k], -u, sign*v, 0.18)
            mark.set_points_as_corners(list(map(here, elbow + [q[k]])))
            mark.set_stroke(opacity=recess * ramp(t, 1.76, 2.1))
        contour = [here(p) for p in boundary(q, v, w)]
        hull.set_points_as_corners(contour + contour[:1])
        hull.set_fill(opacity=0.34 * ramp(t, 2.09, 2.4))
        hull.set_stroke(opacity=ramp(t, 1.95, 2.24))

    def cast(t):
        move_solid(place0, fraction=ramp(t, 0, 0.72))
        draw_projection(1., t=t)

    sweep(14.2, 62, -41, [solid_1, projection_1], cast,
          "Parallel rays follow one unit arrow and meet the receiving plane perpendicularly.",
          projection_card)

    def halo(outline):
        return glow(outline, GOLD, widths=((14, 0.08), (7, 0.2))).shift(0.01 * OUT)

    light = halo(hull)
    light_source = light.copy()

    def inspect(t):
        for line, src in zip(light, light_source):
            trace(line, src, ramp(t, 0, 1.4))

    sweep(16.4, 62, -30, [solid_1, light, projection_1], inspect,
          "Moving around the experiment leaves the shadow unchanged.", projection_card)

    coordinates = "(" + ",".join(map(integer, ex)) + ")"
    candidate_direction = MathTex(r"u", r"=", coordinates, font_size=48, color=INK)
    candidate_direction[0].set_color(BLUE)
    for digit in (1, 3, 5):
        candidate_direction[2][digit].set_color(BLUE)
    aligned_card = card(candidate_direction)

    def align(t):
        # Ease in, then keep the two points visibly moving up to contact.
        progress = min(t / 2.2, 1.)
        s = 1 - progress**2 * (2 - progress)
        move_solid(pose(s))
        focus = ramp(t, 0., 0.4) * (1 - ramp(t, 2.5, 3.))
        draw_projection(s, focus=focus)
        for line in light:
            line.set_points(hull.get_points().copy())
        opacity(light, 1 - ramp(t, 0, 0.23))

    sweep(19.4, 60, -15, [solid_1, light, projection_1], align,
          "Aim along the lower edge. Where will its two ends land?", aligned_card,
          replace_at=2.07)

    # The two lower vertices still exist in the model. Only their images
    # agree. Measure the triangle in its receiver plane before any display turn.
    qx = project(ex)
    assert np.array_equal(qx[0], qx[1])
    assert all(np.array_equal(qx[i], points[i] + d*ex) for i in (2, 3))
    M = (qx[2] + qx[3]) / 2
    base = norm(qx[2] - qx[3])
    height = norm(M - qx[0])
    area = base * height / 2
    assert math.isclose(area, H) and math.isclose(height, H)
    candidate_triangle = MathTex(
        "A(" + coordinates + ")", r"=", r"\frac{1}{2}", r"\cdot " + integer(base),
        r"\cdot H", r"=", r"H", r"=", r"\sqrt" + integer(area**2),
        font_size=45, color=INK)
    candidate_triangle[0].set_color(GOLD)
    candidate_triangle[2].set_color(GOLD)
    candidate_triangle[3][-1].set_color(OLIVE)
    candidate_triangle[4][-1].set_color(OLIVE)
    candidate_triangle[6].set_color(OLIVE)
    candidate_triangle[8].set_color(OLIVE)
    triangle_card = card(candidate_triangle)
    factors = (candidate_triangle[2], candidate_triangle[3][-1], candidate_triangle[4][-1])
    factor_bars = self.fixed(VGroup(*[
        Underline(term, buff=0.058, stroke_width=2.5, color=color)
        for term, color in zip(factors, (GOLD, INK, OLIVE))]))
    base_interval = (0.55, 1.31)
    height_interval = (1.02, 1.93)
    base_line = VMobject(stroke_color=INK, stroke_width=4.4)
    altitude = VMobject(stroke_color=OLIVE, stroke_width=6)
    right_angle = VMobject(stroke_color=INK, stroke_width=2.4)
    caps = VGroup(*[VMobject(stroke_color=INK, stroke_width=1, fill_color=OLIVE)
                    for _ in range(2)])
    triangle_measure_1 = VGroup(base_line, altitude, caps, right_angle)
    gleam = halo(hull)
    square = corner(M, qx[2] - M, qx[0] - M, 0.17)

    def measure(t):
        turn = frontal * ramp(t, 0, 2.4)
        here = pose(0, turn)
        move_solid(here, turn)
        recede = ramp(t, 0.05, 1.88)
        opacity(solid_1, 1 - 0.93 * recede)
        draw_projection(0, turn, recess=1 - recede)
        for line in gleam:
            line.set_points(hull.get_points().copy())
        opacity(gleam, ramp(t, 0.3, 1.1))
        progress = ramp(t, *base_interval)
        base_line.set_points_as_corners([here(qx[3]), here(qx[3] + progress*(qx[2]-qx[3]))])
        base_line.set_stroke(opacity=min(1, 8*progress))
        # Carry an actual copy of the midpoint-to-midpoint height along u.
        transfer = ramp(t, *height_interval)
        ends = [low + transfer*d*ex, high + transfer*d*ex]
        altitude.set_points_as_corners(list(map(here, ends)))
        altitude.set_stroke(opacity=ramp(t, 0.85, 1.12))
        for cap_dot, p in zip(caps, ends):
            cap_dot.set_points_as_corners([
                here(p + 0.066*(math.cos(a)*UP + math.sin(a)*OUT)) for a in ring])
            cap_dot.set_fill(opacity=ramp(t, 0.86, 1.12))
            cap_dot.set_stroke(opacity=ramp(t, 0.86, 1.12))
        right_angle.set_points_as_corners(list(map(here, square)))
        right_angle.set_stroke(opacity=ramp(t, 1.91, 2.19))

    def reveal_terms(t):
        # Build a standalone product first. No equality is visible until
        # all factors are present, including the transferred height.
        half = ramp(t, 0.14, 0.36)
        base_factor = ramp(t, base_interval[0], 0.81)
        height_factor = ramp(t, 1.15, 1.42)
        equation = ramp(t, 1.66, height_interval[1])
        opacity(candidate_triangle[2], half)
        opacity(candidate_triangle[3], base_factor)
        opacity(candidate_triangle[4], height_factor)
        opacity(factor_bars[0], half * (1 - base_factor))
        opacity(factor_bars[1], base_factor * (1 - height_factor))
        opacity(factor_bars[2], height_factor * (1 - equation))
        opacity(candidate_triangle[:2], equation)
        opacity(candidate_triangle[5:7], ramp(t, 1.93, 2.13))
        opacity(candidate_triangle[7:], ramp(t, 2.16, 2.4))

    sweep(22.8, 60, 0, [solid_1, gleam, projection_1, triangle_measure_1], measure,
          "Half the base times the height gives the square root of two.",
          triangle_card, lettering=reveal_terms, foreground=[factor_bars])

    def depart(t):
        fraction = ramp(t, 0, 0.55)
        opacity(triangle_measure_1, 1 - ramp(t, 0, 0.1))
        opacity(gleam, 1 - ramp(t, 0, 0.13))
        s = 0.4 * fraction
        move_solid(pose(s, frontal), frontal)
        opacity(solid_1, 0.07 + 0.48*fraction)
        draw_projection(s, frontal, recess=fraction)
        for line in gleam:
            line.set_points(hull.get_points().copy())

    sweep(23.35, 60, 2, [solid_1, gleam, projection_1, triangle_measure_1], depart,
          "Could another direction make the shadow even smaller?", None)
    # Separate the retiring apparatus from the last fixed lower third.
    self.remove(layer)
    apparatus = VGroup(solid_1, projection_1)
    self.add(apparatus, cap)
    self.cam(center=self.at(), phi=0, theta=-90, zoom=1,
             run_time=round(24.2 - self.now(), 8), added=[FadeOut(apparatus)])
    self.wait(0.6)
    self.until(24.8)


# ----------------------------------------------------------------------
# Act 2: One arrow can carry a face’s area and direction (31 s)
# ----------------------------------------------------------------------
def act_02(self):
    # OpenAI, "Finite angular cylinder covers below the half-area bound"
    # (September 27, 2026), definition (1.4) and Section 2, Lemma 2.1.
    # openai/math revision 0364b3e06d1c3b91010358658966a9ae79491f15
    self.set_camera_orientation(phi=0, theta=-90*DEGREES, zoom=1)
    title = "One arrow can carry\na face’s area and direction."
    headline_2 = self.fixed(VGroup(*(
        Text(row, font="Liberation Sans", font_size=68, weight=BOLD, color=INK)
        for row in title.splitlines()
    )).arrange(DOWN, buff=0.35))
    if headline_2.width > 12.6:
        headline_2.stretch_to_fit_width(12.6)
    self.play(FadeIn(headline_2), run_time=0.6)
    self.wait(1.6)
    self.play(FadeOut(headline_2), run_time=0.6)
    self.until(4.8)

    norm = np.linalg.norm

    def unit(v):
        return v / norm(v)

    H = math.sqrt(2)
    Xp, Xm, Yp, Ym = RIGHT.copy(), LEFT.copy(), UP+H*OUT, DOWN+H*OUT
    vertices = np.array([Xp, Xm, Yp, Ym])
    C = vertices.mean(axis=0)
    pairs = list(itertools.combinations(range(len(vertices)), 2))
    lengths = [norm(vertices[i]-vertices[j]) for i, j in pairs]
    assert np.allclose(lengths, lengths[0])
    M = (Yp+Ym)/2
    base, altitude = norm(Yp-Ym), norm(M-Xp)
    S = base*altitude/2
    colors = [CORAL, GOLD, BLUE, OLIVE]
    planes = [(H*RIGHT+OUT, H), (H*LEFT+OUT, H),
              (H*UP-OUT, 0), (H*DOWN-OUT, 0)]
    triangles, G, N = [], [], []
    for normal, offset in planes:
        tri = vertices[np.isclose(vertices @ normal, offset)]
        g = tri.mean(axis=0)
        a, b, c = tri
        area_vector = np.cross(b-a, c-a)/2
        if np.dot(area_vector, g-C) < 0:
            tri = tri[[0, 2, 1]]
            area_vector = -area_vector
        assert np.allclose(area_vector, normal)
        assert np.isclose(norm(area_vector), S)
        assert np.isclose(norm(a-(b+c)/2), altitude)
        triangles.append(tri)
        G.append(g)
        N.append(S*unit(area_vector))

    # Check camera-space extents including perspective for each scale change.
    def fitted(scale, points, phis, thetas):
        for phi, theta in zip(phis, thetas):
            p, q = phi*DEGREES, theta*DEGREES
            across = np.array([-math.sin(q), math.cos(q), 0])
            sight = np.array([math.sin(p)*math.cos(q),
                              math.sin(p)*math.sin(q), math.cos(p)])
            up = np.cross(sight, across)
            for v in points:
                r = v-C
                for axis, limit in [(up, 2.47), (across, 6.4)]:
                    bound = abs(r @ axis)/limit + (r @ sight)/20
                    if bound > 0:
                        scale = min(scale, 1/bound)
        return scale

    tips = [g+n for g, n in zip(G, N)]
    # A clockwise display turn subtracts its angle from the camera azimuth
    # in model coordinates. It applies equally to all points and directions.
    face_turn, vector_turn = -25, -40
    large = fitted(1.55, [*vertices, tips[0]], np.linspace(54, 63, 46),
                   np.linspace(0, 20-face_turn, 46))
    middle = fitted(large, [*vertices, *tips[2:]], np.linspace(63, 65, 13),
                    np.linspace(51, 63, 13))
    # Bound the entire sweep, including the ray preview, in camera space.
    joints = [g+n-n[2]*OUT for g, n in zip(G, N)]
    view_phi, view_theta = np.meshgrid(np.linspace(61, 63, 5),
                                       np.linspace(79, 100-vector_turn, 62))
    small = fitted(1.05, [*vertices, *tips, *joints],
                   view_phi.ravel(), view_theta.ravel())

    display_turn = 0

    def pos(v, scale=large):
        local = scale*(v-C)
        if display_turn:
            local = rotate_vector(local, display_turn*DEGREES, axis=OUT)
        return self.at(*local)

    def line(a, b, color=INK, width=3, scale=large, opacity=1):
        return Line(pos(a, scale), pos(b, scale), color=color,
                    stroke_width=width, stroke_opacity=opacity)

    def bead(v, color, radius=0.055, scale=large):
        return Dot3D(point=pos(v, scale), radius=radius, color=color,
                     resolution=(4, 6), stroke_width=0)

    def triangle(pts, color, opacity, width):
        return Polygon(*(pos(v) for v in pts), fill_color=color,
                       fill_opacity=opacity, stroke_color=color,
                       stroke_width=width).set_shade_in_3d(True)

    def square_mark(o, a, b, size, scale=large):
        h, k = size*unit(a), size*unit(b)
        return VMobject(color=INK, stroke_width=2.5).set_points_as_corners(
            [pos(o+v, scale) for v in (h, h+k, k)])

    def arrow(a, b, color, scale=large, radius=0.036):
        start, end = pos(a, scale), pos(b, scale)
        d = unit(end-start)
        height = min(0.33, norm(end-start)/3)
        shaft = Arrow3D(start=start, end=end, thickness=radius,
                        height=height, base_radius=radius*3, color=color,
                        resolution=8)
        # Give the shaft and cone a common lightweight octagonal mesh.
        # The last vertex of each cone panel is exactly the computed tip.
        side = unit(np.cross(d, OUT))
        tangent = np.cross(d, side)
        rim = [radius*(math.cos(t)*side+math.sin(t)*tangent)
               for t in np.arange(8)*TAU/8]
        neck = end-height*d

        def panel(*points):
            return Polygon(*points, fill_color=color, fill_opacity=1,
                           stroke_color=color, stroke_width=0.45
                           ).set_shade_in_3d(True)

        shaft.submobjects = []
        for v, w in zip(rim, rim[1:]+rim[:1]):
            shaft.add(panel(start+v, start+w, neck+w, neck+v),
                      panel(neck+3*v, neck+3*w, end))
        shaft.add(panel(*(neck+3*v for v in rim)))
        return shaft

    def guides(i, scale):
        g, n = G[i], N[i]
        joint = g+n-n[2]*OUT
        return VGroup(
            DashedLine(pos(g, scale), pos(joint, scale), dash_length=0.085,
                       color=colors[i], stroke_width=2.7),
            DashedLine(pos(joint, scale), pos(g+n, scale), dash_length=0.085,
                       color=INK, stroke_width=2.1, stroke_opacity=0.8),
            square_mark(joint, g-joint, g+n-joint, 0.105, scale)
        )

    # Use a single fixed plate and lower third per beat. Their nonoverlapping
    # fades run on the same animation clock as the geometry and camera.
    # Lift the olive ink for fine glyphs against the dark card.
    math_olive = interpolate_color(ManimColor(OLIVE), ManimColor(INK), 0.38)

    def formula(size, *parts):
        eq = MathTex(*parts, color=INK, font_size=size)
        if eq.width > 12.45:
            eq.scale_to_fit_width(12.45)
        return eq

    def glyphs(part, color, *indices):
        for i in indices:
            part[i].set_color(color)

    def card(body):
        plate_2 = RoundedRectangle(
            width=body.width+0.64, height=body.height+0.32,
            corner_radius=0.12, stroke_width=1.25, stroke_color=GRAY,
            stroke_opacity=0.25, fill_color=BG, fill_opacity=0.96)
        return self.fixed(VGroup(plate_2, body).move_to(3.12*UP))

    def caption(words):
        # Condense horizontally when needed, leaving the type height intact.
        label = Text(words, font="Liberation Sans", slant=ITALIC, font_size=28, color=INK)
        if label.width > 13.0:
            label.stretch_to_fit_width(13.0)
        backing = Rectangle(width=label.width+0.32, height=label.height+0.28,
                            stroke_width=0, fill_color=BG, fill_opacity=0.93)
        return self.fixed(VGroup(backing, label).move_to(3.27*DOWN))

    def during(anim, start, stop):
        anim.rate_func = squish_rate_func(anim.rate_func, start, stop)
        return anim

    cap = plate = None

    def replace(words, body=None, start=0.04, finish=0.10):
        nonlocal cap, plate
        changes = []
        if cap is not None:
            changes.append(during(FadeOut(cap), 0, 0.035))
        if plate is not None:
            changes.append(during(FadeOut(plate), 0, 0.035))
        cap = caption(words)
        changes.append(during(FadeIn(cap), 0.035 if plate is not None else 0, 0.09))
        plate = card(body) if body is not None else None
        if plate is not None:
            changes.append(during(FadeIn(plate), start, finish))
        return changes

    def sweep(phi, theta, seconds, hold, animations):
        rate = math.radians(4)
        self.cam(center=self.S, phi=phi, theta=theta-math.degrees(rate)*hold,
                 zoom=1, run_time=seconds, added=animations)
        self.orbit(rate=rate)
        self.wait(hold)
        self.stop_orbit()

    def halo(mob, color):
        return glow(mob, color, widths=((7, 0.20), (14, 0.08)))

    # 10. The altitude bisects the two-unit edge. Ticks match the two halves.
    faces = VGroup(*(triangle(tri, col, 0.48 if i == 0 else 0.11, 1.4)
                     for i, (tri, col) in enumerate(zip(triangles, colors))))
    edges = VGroup(*(line(vertices[i], vertices[j], INK, 2.9,
                          opacity=0.3 if 1 in (i, j) else 0.93) for i, j in pairs))
    corners = VGroup(*(bead(v, INK, 0.05) for v in vertices))
    solid_2 = VGroup(faces, edges, corners)
    along = unit(Xp-M)
    halves = VGroup(*(line(M, y, GOLD, 5) for y in (Yp, Ym)))
    ticks = VGroup(*(line((M+y)/2-0.065*along, (M+y)/2+0.065*along,
                          INK, 3) for y in (Yp, Ym)))
    height_line = line(Xp, M, OLIVE, 6)
    side_line = line(Xp, Yp, CORAL, 5)
    angle = square_mark(M, Xp-M, Yp-M, 0.14)
    face_altitude_2 = VGroup(halves, ticks, height_line, side_line, angle)
    equilateral_face_area = formula(
        45, r"S", r"=", r"\frac{1}{2}\cdot 2", r"\cdot",
        r"\sqrt{2^2-1^2}", r"=", r"\sqrt3")
    equilateral_face_area[0].set_color(CORAL)
    glyphs(equilateral_face_area[2], GOLD, 0, 2, -1)
    glyphs(equilateral_face_area[4], math_olive, -5, -4, -2, -1)
    glyphs(equilateral_face_area[6], CORAL, -1)
    changes = replace("Pythagoras gives the altitude. Half the base times that altitude gives each area.")
    plate = card(equilateral_face_area)
    measure_flash = halo(VGroup(halves, angle, side_line), GOLD)
    response = VGroup(*(triangle(tri, col, 0.25, 4)
                        for tri, col in zip(triangles, colors)))
    sweep(math.degrees(math.acos(1/math.sqrt(3))), 4, 2.8, 1.0, [
        *changes, during(FadeIn(solid_2), 0, 0.35),
        during(Create(height_line), 0.26, 0.58),
        during(LaggedStart(Create(halves), Create(ticks), Create(angle),
                           Create(side_line), lag_ratio=0.19), 0.34, 0.68),
        during(FadeIn(plate[0]), 0.31, 0.43),
        during(FadeIn(equilateral_face_area[:5]), 0.41, 0.63),
        during(FadeIn(equilateral_face_area[5:]), 0.73, 0.9),
        during(FadeOut(measure_flash, rate_func=lambda a: 1-there_and_back(a)),
               0.53, 0.84),
        during(FadeOut(response, rate_func=lambda a: 1-there_and_back(a)),
               0.68, 1),
        during(self.deck.animate.set_stroke(opacity=0.08).build(), 0, 0.25)
    ])
    self.until(8.6)

    # 11. Compare the two unit normals before choosing the exterior one.
    g, n = G[0], N[0]
    nhat = unit(n)
    display_turn = face_turn
    coral_unit_out = arrow(g, g+nhat, CORAL)
    coral_unit_in = arrow(g, g-nhat, CORAL)
    # This tangent lies in the face and perpendicular to the line of sight
    # at the end of the sweep. Its projected corner stays square as well.
    az = (20-face_turn)*DEGREES
    sight = math.sin(60*DEGREES)*(math.cos(az)*RIGHT+math.sin(az)*UP)
    sight += math.cos(60*DEGREES)*OUT
    tangent = unit(np.cross(sight, nhat))
    if tangent @ along < 0:
        tangent = -tangent
    mark = square_mark(g, nhat, tangent, 0.32).set_stroke(width=4)
    baseline = line(g, g+0.48*tangent, INK, 3.2)
    upright = VGroup(baseline, mark)
    origin = bead(g, CORAL, 0.075)
    face_area_vector_definition = formula(49, r"N", r"=", r"S", r"\,\widehat{n}")
    glyphs(face_area_vector_definition, CORAL, 0, 2)
    face_area_vector_definition[3].set_color(math_olive)
    shine = halo(line(g, g+n), CORAL)
    changes = replace("A face area vector points straight outward. Its length equals the face area.",
                      face_area_vector_definition, 0.08, 0.25)
    # Finish turning the face before drawing either perpendicular.
    self.cam(center=self.S, phi=59, theta=14, zoom=1, run_time=0.8, added=[
        *changes, Rotate(VGroup(solid_2, face_altitude_2), angle=face_turn*DEGREES,
                         axis=OUT, about_point=self.S)
    ])
    self.cam(center=self.S, phi=60, theta=16, zoom=1, run_time=0.8, added=[
        during(GrowFromPoint(coral_unit_out, pos(g)), 0.13, 0.75),
        during(GrowFromPoint(coral_unit_in, pos(g)), 0.13, 0.75),
        during(FadeIn(origin), 0, 0.2),
        during(Create(upright), 0.24, 0.82),
        faces[0].animate.set_fill(opacity=0.21),
        during(dim(face_altitude_2, 0.26), 0, 0.48)
    ])
    sweep(60, 20, 0.8, 0.8, [
        during(FadeOut(coral_unit_in), 0.1, 0.44),
        during(Transform(coral_unit_out, arrow(g, g+n, CORAL)), 0.28, 0.95),
        during(FadeOut(face_altitude_2), 0.5, 1),
        during(FadeIn(shine), 0.54, 0.93)
    ])
    self.until(11.8)

    def pair_bar(eq, idx, first, second):
        mid = eq[idx].get_bottom()+0.10*DOWN
        half = eq[idx].width*0.42
        return VGroup(Line(mid+half*LEFT, mid+0.035*LEFT, stroke_width=3.5, color=first),
                      Line(mid+0.035*RIGHT, mid+half*RIGHT, stroke_width=3.5, color=second))

    def paired(eq, i, j):
        return VGroup(eq, pair_bar(eq, i, CORAL, GOLD), pair_bar(eq, j, BLUE, OLIVE))

    # 12. Use the actual endpoint edges, never a rectangle of artificial width.
    tetrahedron_definition = formula(
        36, r"K=", r"\{", r"(x,y,Ht)", r":", r"0\le t\le1,",
        r"\ |x|\le1-t,", r"\ |y|\le t", r"\}.")
    for k, js in [(0, [0]), (2, [1, 3, 5, 6]), (4, [2]), (5, [1, 6]), (6, [1, 4])]:
        glyphs(tetrahedron_definition[k], math_olive, *js)

    # Keep the same family of strokes throughout the motion. This lets the
    # renderer reuse its draw list without retaining the initial edge.
    slice_2 = VGroup(*(VMobject() for _ in range(8)))

    def section(mob, t):
        ctr = H*t*OUT
        dx, dy = (1-t)*RIGHT, t*UP
        ring = [ctr+x*dx+y*dy for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        def stroke(index, pts, color, width, visible=True):
            m = mob[index]
            m.set_points_as_corners([pos(v) for v in pts])
            m.set_stroke(color, width=width, opacity=int(visible))

        if t == 0 or t == 1:
            h = dx if t == 0 else dy
            stroke(0, [ctr-h, ctr+h], INK, 4.5)
            mob[0].set_fill(opacity=0)
        else:
            stroke(0, ring+[ring[0]], INK, 3.8)
            mob[0].set_fill(GOLD, opacity=0.22)
        for index, v, col in [(1, dx, CORAL), (3, dy, BLUE)]:
            active = norm(v) > 0
            stroke(index, [ctr, ctr+v], col, 6, active)
            stroke(index+1, [ctr+v-0.055*OUT, ctr+v+0.055*OUT], col, 3.5, active)
        for index, e in enumerate((RIGHT, UP, OUT), 5):
            stroke(index, [ctr-0.024*e, ctr+0.024*e], INK, 4)

    display_turn = 0
    unturn = squish_rate_func(smooth, 0.22, 1)
    slow_middle = squish_rate_func(lambda t: t+0.65*math.sin(TAU*t)/TAU, 0.09, 1)

    def rising_slice(mob, a):
        section(mob, slow_middle(a))
        mob.rotate(face_turn*(1-unturn(a))*DEGREES, axis=OUT, about_point=self.S)

    rising_slice(slice_2, 0)
    self.add(slice_2)

    changes = replace("As the slice rises, one width shrinks while the other grows.",
                      paired(tetrahedron_definition, 5, 6))
    sweep(63, 37, 2.6, 0.8, [
        *changes, during(FadeOut(VGroup(shine, upright, origin, coral_unit_out)), 0, 0.22),
        Rotate(solid_2, angle=-face_turn*DEGREES, axis=OUT,
               about_point=self.S, rate_func=unturn),
        UpdateFromAlphaFunc(slice_2, rising_slice, rate_func=linear)
    ])
    self.until(15.2)

    # 13. Substitute t=z/H and clear the positive denominator H.
    supporting_halfspaces = formula(
        44, r"H|x|+z", r"\le", r"H", r",\qquad", r"H|y|-z", r"\le", r"0")
    for k in (0, 4):
        glyphs(supporting_halfspaces[k], math_olive, 0, 2, 5)
    supporting_halfspaces[2].set_color(math_olive)

    # Keep both widths in their own columns. The first row inserts z/H,
    # the second clears its denominator on both sides of each inequality.
    substitution = formula(39, r"t", r"=", r"z/H")
    substitution[0].set_color(math_olive)
    glyphs(substitution[2], math_olive, 0, 2)
    multiply = formula(41, r"\xrightarrow{\;\times H\;}")
    # The arrow and multiplication sign stay in the house text ink.
    label_glyphs = [m for m in multiply[0] if m.get_y() > multiply.get_y()]
    max(label_glyphs, key=lambda m: m.get_x()).set_color(math_olive)
    x_sub = formula(39, r"|x|", r"\le", r"1-", r"z/H")
    y_sub = formula(39, r"|y|", r"\le", r"z/H")
    x_clear = formula(39, r"H|x|", r"\le", r"H-z")
    y_clear = formula(39, r"H|y|", r"\le", r"z")
    for eq in (x_sub, y_sub):
        glyphs(eq[0], math_olive, 1)
        glyphs(eq[-1], math_olive, 0, 2)
    for eq in (x_clear, y_clear):
        glyphs(eq[0], math_olive, 0, 2)
    glyphs(x_clear[-1], math_olive, 0, 2)
    y_clear[-1].set_color(math_olive)

    def width_row(operation, left, right):
        operation.move_to(3.65*LEFT)
        left.move_to(0.12*LEFT)
        right.move_to(3.45*RIGHT)
        x_bar = pair_bar(left, 0, CORAL, GOLD)
        y_bar = pair_bar(right, 0, BLUE, OLIVE)
        # Keep the color keys equally prominent in both rows.
        for bar in (x_bar, y_bar):
            bar.stretch_to_fit_width(0.84)
        return VGroup(operation, left, right, x_bar, y_bar)

    working = card(VGroup(width_row(substitution, x_sub, y_sub),
                          width_row(multiply, x_clear, y_clear)).arrange(
                              DOWN, buff=0.14, aligned_edge=LEFT))
    # Keep column centers identical even though the operation widths differ.
    second = working[1][1]
    second.shift((working[1][0][1].get_x()-second[1].get_x())*RIGHT)

    def temporary(mob, start, full):
        def vanish(t):
            return 1-smooth(np.clip((t-start)/(full-start), 0, 1)) + smooth(
                np.clip((t-0.77)/0.06, 0, 1))
        return FadeOut(mob, rate_func=vanish)

    support_planes_2 = VGroup(*(triangle(c+1.22*(tri-c), col, 0.17, 2.6)
                                for c, tri, col in zip(G, triangles, colors)))
    changes = replace("Express the slice limits using actual height. Each limit gives two boundary planes.",
                      paired(supporting_halfspaces, 0, 4), 0.84, 0.93)
    mid_slice = UpdateFromAlphaFunc(slice_2, lambda m, a: section(m, 1-a/2),
                                    rate_func=smooth)
    sweep(63, 51, 2, 0.8, [
        *changes, temporary(working[0], 0.04, 0.095),
        during(faces[0].animate.set_fill(opacity=0.12).build(), 0, 0.22),
        during(edges.animate.set_stroke(opacity=0.58).build(), 0, 0.3),
        temporary(working[1][0], 0.045, 0.12),
        temporary(working[1][1], 0.35, 0.44),
        during(mid_slice, 0, 0.48),
        during(LaggedStart(*(FadeIn(f) for f in support_planes_2), lag_ratio=0.34),
               0.32, 1)
    ])
    self.until(18.0)

    # 14. Shrink everything about C together to accommodate the lower tips.
    supporting_planes_y = formula(49, r"\pm Hy", r"-z", r"=", r"0")
    glyphs(supporting_planes_y[0], math_olive, 1, 2)
    glyphs(supporting_planes_y[1], math_olive, -1)
    lower = VGroup(*support_planes_2[2:])
    upper = VGroup(*support_planes_2[:2])
    y_arrows = [arrow(G[i], tips[i], colors[i], middle) for i in (2, 3)]
    y_guides = VGroup(*(guides(i, middle) for i in (2, 3)))
    low_edge = line(Xp, Xm, INK, 5, middle)
    lower_marks = VGroup(*(bead(G[i], colors[i], 0.074, middle) for i in (2, 3)))
    changes = replace("Two faces share the lower edge. Their outward arrows point partly downward.",
                      VGroup(supporting_planes_y, pair_bar(supporting_planes_y, 0, BLUE, OLIVE)))
    moving = VGroup(solid_2, lower)
    sweep(65, 63, 1.8, 0.6, [
        *changes, during(FadeOut(upper), 0, 0.24),
        during(moving.animate.scale(middle/large, about_point=self.S).build(), 0, 0.3),
        during(slice_2.animate.scale(middle/large, about_point=self.S)
               .set_stroke(opacity=0.12).set_fill(opacity=0).build(), 0, 0.3),
        during(FadeIn(low_edge), 0.28, 0.45),
        during(FadeIn(lower_marks), 0.28, 0.47),
        during(LaggedStart(*(GrowFromPoint(a, pos(G[i], middle))
                             for i, a in zip((2, 3), y_arrows)), lag_ratio=0.22), 0.32, 0.83),
        during(FadeOut(VGroup(*(bead(G[i], colors[i], 0.124, middle) for i in (2, 3))),
                       rate_func=lambda a: 1-there_and_back(a)), 0.63, 0.99),
        during(FadeIn(y_guides), 0.58, 0.98)
    ])
    self.until(20.4)

    # 15. Positive displacements increase each plane's left side outside K.
    supporting_planes_x = formula(49, r"\pm Hx", r"+z", r"=", r"H")
    glyphs(supporting_planes_x[0], math_olive, 1, 2)
    glyphs(supporting_planes_x[1], math_olive, -1)
    supporting_planes_x[3].set_color(math_olive)
    upper.scale(middle/large, about_point=self.S)
    high_edge = line(Ym, Yp, INK, 5, middle)
    high_light = VGroup(halo(high_edge, GOLD), high_edge)
    probes, trails = VGroup(), VGroup()
    motions = []
    for i, (normal, offset) in enumerate(planes):
        s = 1/4
        outside = G[i]+s*normal
        increase = s*np.dot(normal, normal)
        assert increase > 0 and np.isclose(normal @ outside-offset, increase)
        point = bead(G[i], colors[i], 0.087, middle)
        trail = line(G[i], outside, colors[i], 5, middle)
        probes.add(point)
        trails.add(trail)
        a = (0.18, 0.37, 0.57, 0.57)[i]
        motions.extend([
            during(Create(trail), a, a+0.32),
            during(point.animate.move_to(pos(outside, middle)).build(), a, a+0.32)
        ])
    changes = replace("The plane coefficients give a perpendicular arrow pointing toward larger values outside.",
                      VGroup(supporting_planes_x, pair_bar(supporting_planes_x, 0, CORAL, GOLD)))
    probe_pulse = VGroup(*(bead(g+n/4, col, 0.14, middle)
                           for g, n, col in zip(G, N, colors)))
    sweep(63, 79, 2.4, 0.8, [
        during(FadeOut(probe_pulse, rate_func=lambda a: 1-there_and_back(a)), 0.84, 1),
        *changes, during(FadeOut(VGroup(lower, low_edge, lower_marks, *y_arrows,
                                        y_guides)), 0, 0.24),
        during(FadeIn(upper), 0.08, 0.34),
        during(FadeIn(high_light), 0.13, 0.38), *motions
    ])
    self.until(23.6)

    # 16. The same scale applies to every triangle, component and normal.
    normal_length_verification = formula(
        46, r"\sqrt{H^2+1}", r"=", r"\sqrt3", r"=", r"S")
    glyphs(normal_length_verification[0], math_olive, -4, -3)
    glyphs(normal_length_verification[2], CORAL, -1)
    normal_length_verification[4].set_color(CORAL)
    display_turn = vector_turn
    # Resize uniformly about C, turning the solid before the arrows grow.
    # Evaluate from the starting pose on every frame to avoid angular drift.
    original_solid = solid_2.copy()

    def fit_and_turn(mob, a):
        k = interpolate(middle, small, smooth(min(1, a/0.45)))
        yaw = vector_turn*squish_rate_func(smooth, 0.13, 0.58)(a)
        mob.become(original_solid)
        mob.scale(k/middle, about_point=self.S)
        mob.rotate(yaw*DEGREES, axis=OUT, about_point=self.S)

    normal_arrows_2 = VGroup(*(arrow(g, tip, col, small)
                              for g, tip, col in zip(G, tips, colors)))
    steps = VGroup(*(guides(i, small) for i in range(4)))
    tails = VGroup(*(bead(g, col, 0.064, small) for g, col in zip(G, colors)))
    changes = replace("Each perpendicular already has the required length, the square root of three.",
                      normal_length_verification)
    self.cam(center=self.S, phi=62, theta=86, zoom=1, run_time=1.4, added=[
        *changes, during(FadeOut(VGroup(probes, trails, upper, high_light, slice_2)), 0, 0.13),
        UpdateFromAlphaFunc(solid_2, fit_and_turn, rate_func=linear),
        during(FadeIn(tails), 0.58, 0.71),
        during(LaggedStart(*(GrowFromPoint(normal_arrows_2[i], pos(G[i], small))
                             for i in (2, 3, 0, 1)), lag_ratio=0.15), 0.58, 1),
        during(FadeIn(steps), 0.78, 1)
    ])
    explicit_face_vectors = formula(47, r"(0,\pm H,-1)", r",\qquad", r"(\pm H,0,1).")
    glyphs(explicit_face_vectors[0], math_olive, 4)
    glyphs(explicit_face_vectors[2], math_olive, 2)
    old, plate = plate, card(paired(explicit_face_vectors, 2, 0))
    self.cam(center=self.S, phi=61, theta=92, zoom=1, run_time=1, added=[
        during(FadeOut(old), 0.09, 0.23), during(FadeIn(plate), 0.24, 0.42),
        during(FadeOut(steps), 0.39, 0.94)
    ])
    self.cam(center=self.S, phi=61, theta=96, zoom=1, run_time=1, rate_func=linear)
    self.until(27.0)

    # 17. A single projection onto the next act's oblique ray direction.
    g, n = G[0], N[0]
    u = unit(np.array([2., 2., 1.]))
    foot = g+(n @ u)*u
    assert np.isclose((g+n-foot) @ u, 0)
    ray = line(g-2.2*u, g+2.7*u, BLUE, 3.5, small)
    drop = DashedLine(pos(g+n, small), pos(foot, small), dash_length=0.075,
                      stroke_width=2.8, color=INK)
    right_angle = square_mark(foot, -u, g+n-foot, 0.13, small)
    component = arrow(g, foot, GOLD, small, radius=0.034)
    # The directed segment covers the coincident middle of the blue line.
    component.set_shade_in_3d(False)
    component_preview_2 = VGroup(ray, drop, right_angle, component)
    last_cap = caption("How much of this arrow points along the rays?")
    self.cam(center=self.S, phi=61, theta=100, zoom=1, run_time=1, added=[
        during(FadeOut(plate), 0, 0.15),
        during(FadeOut(cap), 0.18, 0.31),
        during(FadeIn(last_cap), 0.32, 0.47),
        during(FadeOut(VGroup(normal_arrows_2[1:], tails[1:])), 0, 0.3),
        during(dim(solid_2, 0.19), 0, 0.4),
        during(Create(ray), 0.09, 0.42), during(Create(drop), 0.29, 0.59),
        during(FadeIn(right_angle), 0.48, 0.61),
        during(GrowFromPoint(component, pos(g, small)), 0.4, 0.69)
    ])
    assembly = VGroup(solid_2, normal_arrows_2[0], tails[0], component_preview_2)
    # Continue forward to the equivalent top-down heading. The kit wraps
    # the whole turn back to -90 degrees during its invisible handoff.
    frame = 1/config.frame_rate
    self.cam(center=self.S, phi=0, theta=270, zoom=1, run_time=1-frame,
             added=[during(FadeOut(assembly), 0.06, 0.49),
                    self.deck.animate.set_stroke(opacity=0.35)])
    self.wait(0.8)
    self.until(29.8-frame)


# ----------------------------------------------------------------------
# Act 3: Follow one ray through the solid (40 s)
# ----------------------------------------------------------------------
def act_03(self):
    # OpenAI, Finite angular cylinder covers below the half-area bound,
    # September 27, 2026. Definition (1.4), Section 2, Lemma 2.1.
    # openai/math 0364b3e06d1c3b91010358658966a9ae79491f15
    def headline_words(lines, size):
        # Typeset each line at the requested size. Center the lines on
        # one another, with no post-layout stretching or downscaling.
        words = VGroup(*[Text(line, font="Liberation Serif", font_size=size,
                              color=INK, weight=BOLD) for line in lines])
        words.arrange(DOWN, buff=.28)
        if words.width > 13.1:
            words = VGroup(*[Tex(r"\textbf{" + line.replace("’", "'") + "}",
                                 font_size=size, color=INK) for line in lines])
            words.arrange(DOWN, buff=.28)
        assert size >= 64 and words.width <= 13.1
        return self.fixed(words)

    title = headline_words(("A face’s shadow depends on", "how it meets the rays."), 68)
    self.play(FadeIn(title), run_time=.5)
    self.wait(1.4)
    self.play(FadeOut(title), run_time=.5)
    self.until(4.4)
    self.deck.set_stroke(opacity=0)

    norm, dot, cross = np.linalg.norm, np.dot, np.cross

    def unit(v):
        return v / norm(v)

    H = math.sqrt(2)
    V = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, H], [0, -1, H]])
    C = V.mean(axis=0)
    cols = (CORAL, GOLD, BLUE, OLIVE)
    edges = list(combinations(range(len(V)), 2))
    lengths = [norm(V[i]-V[j]) for i, j in edges]
    faces = [[0, 2, 3], [1, 3, 2], [2, 0, 1], [3, 1, 0]]
    normals, centers, areas = [], [], []
    for ids in faces:
        x, y, z = V[ids]
        h = z-x - dot(z-x, y-x) / dot(y-x, y-x) * (y-x)
        area = norm(y-x) * norm(h) / 2
        g = V[ids].mean(axis=0)
        vec = cross(y-x, z-x) / 2
        if dot(vec, g-C) < 0:
            ids[1], ids[2] = ids[2], ids[1]
            vec = -vec
        assert np.isclose(norm(vec), area) and np.isclose(area, math.sqrt(3))
        normals.append(vec)
        centers.append(g)
        areas.append(area)
    assert np.allclose(lengths, 2)
    normals = np.array(normals)
    limits = np.einsum("ij,ij->i", normals, centers)
    p, A, B = V[faces[0]]
    a, b = A-p, B-p
    D = p+a+b
    G, N = centers[0], normals[0]
    full = cross(a, b)
    foot = p + dot(a, b)/dot(a, a)*a
    assert np.isclose(norm(full), norm(a)*norm(B-foot))
    S = norm(N)
    n, w = N/S, np.array([1, 0, -H])/S
    direction = np.array([2, 2, 1])
    u0, d = unit(direction), 3
    check = Fraction(1, 8)

    def family(s):
        return math.sqrt(1-s*s)*w + s*n

    def landing(x, u):
        return x + (d-dot(x-C, u))*u

    def tangent(u, previous):
        e = previous-dot(previous, u)*u
        if norm(e) < 1e-9:
            axis = np.eye(3)[np.argmin(np.abs(u))]
            e = axis-dot(axis, u)*u
        return unit(e)

    def ramp(t, lo, hi):
        k = min(1., max(0., (t-lo)/(hi-lo)))
        return k*k*(3-2*k)

    def window(t, start, end, fade=0.15):
        return ramp(t, start, start+fade)*(1-ramp(t, end-fade, end))

    def mix(x, y, k):
        return x + k*(y-x)

    # The two experiments each have one local rigid frame. The world points
    # of a ray and its image always pass through the very same similarity.
    clock = ValueTracker(4.4)
    fixed_items = []
    world = VGroup()
    pool = []
    cursor = 0
    opacity = 1
    rotation = np.eye(3)
    scale = 1
    origin = C
    offset = np.zeros(3)

    def pos(x):
        return self.at(*(scale*(rotation @ (x-origin)) + offset))

    # Reuse small vector paths through the sweep. No rebuilt mesh, text,
    # or scene graph on moving frames. Draw translucent layers back to front.
    def path(points, color, width, alpha, fill=0, closed=False):
        nonlocal cursor
        if alpha <= 0 or opacity <= 0:
            return
        if cursor == len(pool):
            pool.append(VMobject())
            world.add(pool[-1])
        obj = pool[cursor]
        cursor += 1
        pts = [pos(q) for q in points]
        obj.set_points_as_corners(pts + [pts[0]] if closed else pts)
        obj.set_fill(color, fill*alpha*opacity)
        obj.set_stroke(color, width, alpha*opacity)

    def line(x, y, color, width=2, alpha=1):
        path([x, y], color, width, alpha)

    def patch(points, color, strength, alpha=1, border=0):
        path(points, color, border, alpha, strength, True)

    def luminous(x, y, color, width=3, alpha=1):
        for thick, power in ((14, .08), (7, .20), (width, 1)):
            line(x, y, color, thick, power*alpha)

    def dashed(x, y, color, alpha=1):
        if alpha > 0:
            count = max(2, int(norm(y-x)*6))
            for j in range(count):
                line(mix(x, y, j/count), mix(x, y, (j+.56)/count), color, 1.8, alpha)

    def marker(x, color, radius=.05, alpha=1, halo=False):
        if alpha <= 0:
            return
        # Circular point markers in the plane facing the observer.
        phi, theta = self.camera.get_phi(), self.camera.get_theta()
        right = rotation.T @ np.array([-math.sin(theta), math.cos(theta), 0])
        up = rotation.T @ np.array([-math.cos(phi)*math.cos(theta),
                                    -math.cos(phi)*math.sin(theta), math.sin(phi)])
        ring = [radius*(math.cos(q)*right + math.sin(q)*up) for q in np.arange(16)*TAU/16]
        if halo:
            patch([x+2*r for r in ring], color, .18, alpha)
        patch([x+r for r in ring], color, 1, alpha)

    def arrow(x, v, color, alpha=1, width=3.5, light=False):
        if alpha <= 0:
            return
        length = norm(v)
        if length == 0:
            marker(x, color, .035, alpha)
            return
        axis = v/length
        size = min(.18*width/3.5, .30*length)
        tip = x+v
        base = tip-size*axis
        e = tangent(axis, OUT)
        f = cross(axis, e)
        rim = [base + size*.41*(math.cos(t)*e + math.sin(t)*f) for t in np.arange(6)*TAU/6]
        if light:
            luminous(x, base, color, width, alpha)
        else:
            line(x, base, color, width, alpha)
        for j in range(6):
            patch([rim[j-1], rim[j], tip], color, 1, alpha, .55)

    def square(x, v, z, alpha=1, radius=.13):
        if alpha > 0 and norm(v)*norm(z) > 0:
            i, j = radius*unit(v), radius*unit(z)
            path([x+i, x+i+j, x+j], INK, 1.7, alpha)

    def plane(R, u, e, half_e, half_f, alpha):
        f = cross(u, e)
        i, j = half_e*e, half_f*f
        patch([R-i-j, R+i-j, R+i+j, R-i+j], BLUE, .115, alpha)
        path([R-i-j, R+i-j, R+i+j, R-i+j], GRAY, 1.4, .67*alpha, closed=True)
        for k in range(-2, 3):
            line(R-i+k*j/3, R+i+k*j/3, BLUE, .85, .28*alpha)
            line(R-j+k*i/3, R+j+k*i/3, BLUE, .85, .28*alpha)
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                corner = R+s1*i+s2*j
                path([corner-.16*s1*e, corner, corner-.16*s2*f], BLUE, 2.5, alpha)

    # Keep each caption on screen for its beat, with no overlapping text.
    def register(group, start, end, fade=.14):
        self.fixed(group)
        style = [(m, m.get_fill_opacity(), m.get_stroke_opacity())
                 for m in group.family_members_with_points()]
        fixed_items.append([group, start, end, fade, style, -1])

    def caption(txt, start, end, fade=.14):
        # Use the natural advances of the italic font, even on the longest
        # line. The unbreakable box prevents automatic paragraph wrapping.
        words = Tex(r"\mbox{\textit{" + txt.replace("’", "'") + "}}",
                    font_size=32, color=INK)
        size = min(32, 32*13.22/words.width)
        assert size >= 28 and len(txt.split()) <= 14
        words.scale(size/32)
        assert words.height >= .25 and words.width <= 13.23
        register(words.move_to(3.27*DOWN), start, end, fade)

    def card(parts, size, start, end, colors, fade=.13):
        eq = MathTex(*parts, font_size=size, color=INK)
        for j, color in colors.items():
            eq[j].set_color(color)
        # Preserve the dossier's MathTex arguments. Color individual
        # glyphs inside them without changing any part indices.
        for token, part in zip(parts, eq):
            if token == r"\sum_{N_i\cdot u>0}":
                part.set_color(INK)
                part[1:3].set_color(CORAL)
                part[-3].set_color(BLUE)
            elif token in (r"N\cdot u", r"|N\cdot u|", r"N_i\cdot u",
                           r"N_{\mathrm{in}}\cdot u", r"N_{\mathrm{out}}\cdot u"):
                first = int(token.startswith("|"))
                part[first].set_color(CORAL)
                if token.startswith("N_i"):
                    part[1].set_color(CORAL)
                part[-1-first].set_color(BLUE)
                part[-2-first].set_color(INK)
            elif token in (r"A(u)", r"A_{\mathrm{face}}(u)"):
                part[-2].set_color(BLUE)
            elif token in (r"(a\cdot u)u", r"(b\cdot u)u"):
                part.set_color(INK)
                part[1].set_color(CORAL)
                part[-3].set_color(BLUE)
                part[-1].set_color(BLUE)
            elif token == r"\cdot u":
                part[0].set_color(INK)
                part[-1].set_color(BLUE)
            elif token.startswith(r"\left|"):
                part[0].set_color(GOLD)
                part[-1].set_color(GOLD)
                part[-2].set_color(BLUE)
                part[-3].set_color(INK)
            elif token.endswith(",H)"):
                part[-2].set_color(OLIVE)
        if eq.width > 12.45:
            eq.scale_to_fit_width(12.45)
        plate = RoundedRectangle(width=eq.width+.64, height=eq.height+.32, corner_radius=.12,
                                 stroke_color=GRAY, stroke_width=1.2, stroke_opacity=.25,
                                 fill_color=BG, fill_opacity=.96)
        group = VGroup(plate, eq).move_to(3.12*UP)
        register(group, start, end, fade)
        return eq

    def update_text(t):
        for item in fixed_items:
            group, start, end, fade, style, last = item
            power = window(t, start, end, fade)
            if last != power:
                for m, fill, stroke in style:
                    m.set_fill(opacity=fill*power, family=False)
                    m.set_stroke(opacity=stroke*power, family=False)
                item[-1] = power

    def start_stage(draw, t):
        nonlocal world, pool
        world, pool = VGroup(), []
        clock.set_value(t)

        def fit_height():
            # For each vertex, y_screen = y/(1-depth/focal_distance).
            # Intersect the admissible vertical translations and use the
            # nearest to zero. This moves the whole apparatus as a unit.
            if not cursor:
                return
            phi, theta = self.camera.get_phi(), self.camera.get_theta()
            radial = np.array([math.cos(theta), math.sin(theta), 0])
            eye = math.sin(phi)*radial + math.cos(phi)*OUT
            up = math.sin(phi)*OUT - math.cos(phi)*radial
            points = np.concatenate([m.points for m in pool[:cursor]])-self.S
            y = points @ up
            depth = points @ eye
            assert np.max(np.abs(depth)) < 20
            divisor = (1-depth/self.camera.get_focal_distance())/self.camera.get_zoom()
            lo = np.max(-2.79*divisor-y)
            hi = np.min(2.23*divisor-y)
            dy = min(hi, max(lo, 0)) if lo <= hi else (lo+hi)/2
            if dy:
                for m in pool[:cursor]:
                    m.points += dy*up

        def refresh(group):
            nonlocal cursor
            cursor = 0
            draw(clock.get_value())
            fit_height()
            for old in pool[cursor:]:
                old.clear_points()
            update_text(clock.get_value())

        refresh(world)
        world.add_updater(refresh)
        self.add(clock, world, *[item[0] for item in fixed_items])

    def end_stage(keep_last=False):
        world.clear_updaters()
        self.remove(world, clock)
        for item in fixed_items[:-1] if keep_last else fixed_items:
            self.remove(item[0])
            self.camera.remove_fixed_in_frame_mobjects(item[0])
        fixed_items.clear()

    def sweep(end, phi, theta, extra=()):
        duration = end-self.now()
        self.cam(center=self.S, phi=phi, theta=theta, zoom=1, run_time=duration,
                 added=[clock.animate.set_value(end), *extra], rate_func=linear)
        self.until(end)

    def triple(v):
        return "(" + ",".join("H" if np.isclose(c, H) else str(round(c)) for c in v) + ")"

    caption("The dot product measures signed length along the rays, forward or backward.", 4.4, 7.6)
    caption("The perpendicular cross product measures the parallelogram. Our triangle occupies exactly half.", 7.6, 11.2)
    caption("Each projected edge loses only the part running along the rays.", 11.2, 14.4)
    caption("Every extra cross product involving the ray contributes nothing along that ray.", 14.4, 17.8)
    unsigned = 18.62
    half_done = 19.72
    caption("The projected arrow follows the rays. Half its absolute length gives the triangle’s area.",
            17.8, 21.2)
    caption("Only exact alignment collapses the triangle. Either side still has positive area.", 21.2, 24.4)

    signed = card([r"N\cdot u", r"=", r"N_xu_x", r"+", r"N_yu_y", r"+", r"N_zu_z"],
                  43, 4.43, 7.6, {0:GOLD, 2:GOLD, 4:GOLD, 6:GOLD})
    for term in (signed[2], signed[4], signed[6]):
        term[:2].set_color(CORAL)
        term[2:].set_color(BLUE)
    card([r"a", r"=", triple(a), r",\qquad", r"b", r"=", triple(b)],
         43, 7.6, 8.78, {0:CORAL, 2:CORAL, 4:CORAL, 6:CORAL})
    card([r"N", r"=", r"\frac{1}{2}", r"(a\times b)", r"=", triple(N)],
         45, 8.78, 11.2, {0:CORAL, 2:GOLD, 3:CORAL, 5:CORAL})
    card([r"a'", r"=", r"a", r"-", r"(a\cdot u)u", r",\qquad",
          r"b'", r"=", r"b", r"-", r"(b\cdot u)u"],
         40, 11.2, 14.4, {0:CORAL, 2:CORAL, 4:GOLD, 6:CORAL, 8:CORAL, 10:GOLD})
    card([r"(a'\times b')", r"\cdot u", r"=", r"(a\times b)", r"\cdot u"],
         45, 14.4, unsigned, {0:CORAL, 1:BLUE, 3:CORAL, 4:BLUE})
    # Bring both absolute values in with the entire area equality.
    # Before this instant the card compares only signed components.
    card([r"A_{\mathrm{face}}(u)", r"=", r"\frac{1}{2}",
          r"\left|(a'\times b')\cdot u\right|", r"=", r"|N\cdot u|"],
         42, unsigned, 21.9, {0:GOLD, 2:GOLD, 3:CORAL, 5:GOLD})
    thin = [r"|N\cdot u|", r"=", rf"\frac{{\sqrt{round(S*S)}}}{{{check.denominator}}}"]
    card(thin, 47, 21.9, 22.5, {0:GOLD, 2:CORAL}, .075)
    zero = str(round(dot(N, family(0))))
    card([r"N\cdot u", r"=", zero, r"\quad\Longrightarrow\quad",
          r"A_{\mathrm{face}}(u)", r"=", zero], 43, 22.85, 23.45, {0:GOLD, 4:GOLD}, .075)
    card(thin, 47, 23.8, 24.4, {0:GOLD, 2:CORAL}, .08)

    face_frame = rotation_matrix(-8*DEGREES, OUT) @ rotation_matrix(45*DEGREES, unit(-RIGHT-UP))
    # Bound the original and projected parallelograms along both tangents.
    # Keep the receiver edges fixed during the projection.
    e0 = unit(cross(OUT, u0))
    prev = e0.copy()
    corners = [p, A, B, D]
    basis0 = np.array([e0, cross(u0, e0)])
    bounds = (np.array(corners)-C) @ basis0.T
    extent = np.ptp(bounds, axis=0)/2 + .25
    scale = min(1.10, 4.30/norm(2*extent))
    edge_sample = float(check)

    def face_draw(t):
        nonlocal prev, origin, opacity, offset, rotation
        compare = window(t, 14.4, 18.27, .44)
        # Turn the whole apparatus around the ray so both transverse
        # directions can be seen against it without changing either angle.
        turn = window(t, 14.4, 17.8, .64)
        rotation = face_frame @ rotation_matrix(-19*DEGREES*turn, u0)
        # Keep the normal, dropped perpendicular and receiver readable
        # during the three coordinate pulses. Release the whole stage
        # back to the original frame before constructing the two edges.
        if t < 7.6:
            opening = -105*DEGREES*(1-ramp(t, 5.60, 7.60))
            rotation = rotation_matrix(opening, unit(4*RIGHT+3*UP+5*OUT)) @ rotation
        # One rigid displacement for the whole apparatus at unit zoom.
        # Turn the face toward the observer while the two halves are shown.
        close = ramp(t, 7.74, 8.52)*(1-ramp(t, 11.2, 11.97))
        eye = np.array([math.sin(60*DEGREES)*math.cos(-39*DEGREES),
                        math.sin(60*DEGREES)*math.sin(-39*DEGREES), math.cos(60*DEGREES)])
        tilt_axis = unit(cross(face_frame@n, eye))
        rotation = rotation_matrix(22*DEGREES*close, tilt_axis) @ rotation
        # Carry the solid, guides, area vectors and receiver together as
        # u turns. This keeps the ray oblique to the observer through
        # the handoff to the edge-on test without changing its length.
        stage_turn = 104*DEGREES*ramp(t, 18.93, 21.54)
        rotation = rotation_matrix(stage_turn, unit(6*RIGHT+3*UP+10*OUT)) @ rotation
        opacity = ramp(t, 4.4, 4.91)*(1-ramp(t, 24.14, 24.4))
        # Vary the signed inclination while keeping the in-face tangent fixed.
        tilt = window(t, 5.49, 6.8, .55)
        oblique_s = dot(n, u0)
        s = mix(oblique_s, -.32, tilt)
        u = math.sqrt(1-s*s)*tangent(n, u0)+s*n if tilt else u0
        if t >= half_done:
            s = mix(.48, edge_sample, ramp(t, 21.2, 21.9))
            if t >= 22.5:
                s = edge_sample*(1-ramp(t, 22.5, 22.85)-ramp(t, 23.45, 23.8))
            u = unit(mix(u0, family(s), ramp(t, half_done, 21.2)))
        # While the foot passes behind the tail, incline the entire
        # assembly toward the observer so the plate retains visible width.
        if 5.56 < t < 8.2:
            phi, theta = self.camera.get_phi(), self.camera.get_theta()
            sight = np.array([math.sin(phi)*math.cos(theta),
                              math.sin(phi)*math.sin(theta), math.cos(phi)])
            incline = 21*DEGREES*window(t, 5.56, 8.2, .60)
            rotation = rotation_matrix(incline, unit(cross(rotation @ u, sight))) @ rotation
        collapsed = t >= 21.2 and s == 0
        P, L, M, T = [landing(x, u) for x in corners]
        R = C+d*u
        prev = tangent(u, prev)
        if 6.8 <= t <= half_done:
            prev = e0.copy()
        f = cross(u, prev)
        Y = landing(G, u)
        focal_point = mix(G, (p+D)/2 + N/5, ramp(t, 8.52, 9.28))
        origin = mix((G+R)/2, focal_point, close)
        offset = (-.38+.21*ramp(t, 18.6, 19.95))*OUT + 3*close*eye
        background = 1-.96*compare
        receiver = (1-window(t, 7.6, 11.56, .36))*background
        # The disappearing half and the shortening arrow share one clock.
        halved = ramp(t, half_done-.58, half_done)
        shadow_full = ramp(t, 13.18, 13.76)*(1-halved)
        # Both rectangles contain the surviving triangle, even as u turns.
        # Keep all four corners on the plate until the complement is gone.
        wide = ramp(t, 10.9, 11.6)
        tight = ramp(t, half_done, half_done+.8)
        coords = (np.array([P, L, M, T, R])-R) @ np.array([prev, f]).T
        whole, triangle = coords[:4], coords[[0, 1, 2, 4]]
        lower = mix(whole.min(axis=0)-.25, triangle.min(axis=0)-.32, tight)
        upper = mix(whole.max(axis=0)+.25, triangle.max(axis=0)+.32, tight)
        center = wide*(lower+upper)/2
        base = R+center[0]*prev+center[1]*f
        half = mix(np.array([1.41, 1.41]), (upper-lower)/2, wide)
        if shadow_full > 0:
            assert np.all(np.abs(whole-center) < half)
        plane(base, u, prev, *half, receiver)
        guide = ramp(t, 11.23, 11.94)
        face_alpha = background*(1-.48*ramp(t, 17.8, 18.48))
        # The complement and half of the full normal recede together.
        # Keep its two outside edges through the 10.4–11.2 inspection.
        triangle_half = ramp(t, 9.88, 10.4)
        first = ramp(t, 8.36, 8.94)*(1-triangle_half)
        outline_half = triangle_half*(1-ramp(t, 11.2, 11.68))
        second = window(t, 11.2, 18.97, .48)
        extra = first + .38*second*background
        if guide > 0:
            for i, (x, y) in enumerate(zip(corners, (P, L, M, T))):
                k = ramp(t, 11.24+.21*i, 12.04+.21*i)
                weight = (.42+.44*window(t, 11.2, 14.6, .35))*background
                if i == 3:
                    weight *= second
                line(x, mix(x, y, k), BLUE, 1.85, weight)
                if 0 < k < 1:
                    marker(mix(x, y, k), BLUE, .046, weight)
        patch([p, A, B], CORAL, .56, face_alpha, 2.1)
        even = ramp(t, 8.39, 8.99)
        patch([A, B, mix((A+B)/2, D, even)], CORAL, .30, extra, 1.8)
        path([A, D, B], CORAL, 2.2, .47*outline_half)
        line(A, B, INK, 2.35, .85*face_alpha)
        for x in (p, A, B):
            marker(x, INK, .043, face_alpha)
        for j, v in enumerate((a, b)):
            k = ramp(t, 7.63+.23*j, 8.18+.23*j)
            arrow(p, k*v, CORAL, k*face_alpha, 3.2)
            tail = p+even*(b if j == 0 else a)
            arrow(tail, v, CORAL, extra, 2.6)
        altitude = window(t, 8.78, 10.38, .28)
        luminous(p, A, GOLD, 2.5, altitude)
        dashed(B, foot, INK, altitude)
        square(foot, B-foot, a, altitude)
        normal_alpha = 1-ramp(t, 7.6, 8.12)+ramp(t, 9, 9.52)-ramp(t, 11.2, 11.7)
        normal_alpha += .73*ramp(t, 20.48, 21.1)
        growth = 1+ramp(t, 9, 9.5)-triangle_half
        arrow(G, growth*N, CORAL, normal_alpha, 4.6, True)

        if t < 8.12 or t >= 19.56:
            strength = 1-ramp(t, 7.6, 8.12)+ramp(t, 20.48, 21.1)
            component = S*s if t >= 21.2 else dot(N, u)
            F = G+component*u
            line(G-1.04*u, Y, BLUE, 1.8, strength)
            arrow(Y-u, u, BLUE, strength, 3.1)
            dashed(G+N, F, INK, .82*strength)
            square(F, G+N-F, u if component <= 0 else -u, strength,
                   min(.125, abs(component)*.65) if component else .125)
            arrow(G, component*u, GOLD, strength, 4.1, True)
            marker(G, INK, .041, strength)
            marker(F, GOLD, .036, strength, True)
            if t < 5.74:
                for j in range(3):
                    pulse = window(t, 4.6+j*.31, 5.1+j*.31, .16)
                    signed[2+2*j].set_stroke(GOLD, 1.8*pulse, pulse)
                    for v, color in ((N, CORAL), (u, BLUE)):
                        tail = G+v*(np.arange(3)<j)
                        step = v[j]*np.eye(3)[j]
                        if v[j] == 0:
                            marker(tail, color, .055, pulse)
                        else:
                            line(tail, tail+step, color, 4, pulse)

        if t < 11.25:
            return
        # Differences on the very same plane cancel its common translation.
        ap, bp = L-P, M-P
        ink = ramp(t, 12.33, 13.44)*background
        if collapsed:
            x, y = max(combinations((P, L, M), 2), key=lambda pair: norm(pair[1]-pair[0]))
            luminous(x, y, CORAL, 3.4)
        else:
            patch([P, L, M], CORAL, .72, ink, 1.55)
            patch([L, M, T], CORAL, .38, shadow_full*background, 2.1)
            line(L, M, INK, 1.75, ink*shadow_full)
        marker(P, GOLD, .055, window(t, 11.97, 19.44, .25)*background, True)
        for j, v in enumerate((ap, bp)):
            k = ramp(t, 12.02+.32*j, 12.89+.32*j)
            remove = ramp(t, 12.82+.26*j, 13.48+.26*j)
            moving = v+(1-remove)*dot((a, b)[j], u)*u
            dashed(P+moving, P+v, GOLD, k*(1-remove))
            arrow(P, k*moving, CORAL, k*(1-compare)*(1-ramp(t, 18.95, 19.4)), 3.25)
        if compare > 0:
            # Common-tail comparison. In the expansion, a cross u and u cross b
            # are transverse and the remaining u cross u is exactly zero.
            tail = mix(P, p+.4*u+.25*(a+b), ramp(t, 14.4, 14.96))
            r = ramp(t, 15.26, 16.94)
            ar = a-r*dot(a, u)*u
            br = b-r*dot(b, u)*u
            W = cross(ar, br)
            component = dot(W, u)*u
            assert np.allclose(component, dot(full, u)*u)
            focus = window(t, 14.90, 17.04, .20)
            edges_alpha = compare*(1-.30*focus)
            patch([tail, tail+ar, tail+ar+br, tail+br], CORAL, .12, edges_alpha, 1.5)
            for original, slide, target in ((a, ar, ap), (b, br, bp)):
                dashed(tail+original, tail+target, BLUE, edges_alpha)
                arrow(tail, slide, CORAL, edges_alpha, 2.9)
            dashed(tail+W, tail+component, INK, compare*(1-r)*(1-.18*focus))
            arrow(tail, W, CORAL, compare, 4.6, True)
            square(tail+component, W-component, -u, edges_alpha*(1-r))
            arrow(tail, component, GOLD, compare, 4.4, True)
            # Separate demonstrations, with a single white angle at a time.
            for transverse, begin, end, along in (
                    (cross(a, u), 14.94, 15.64, .41),
                    (cross(u, b), 15.64, 17.04, -.37)):
                show = window(t, begin, end, .09)
                # Translate the free transverse vector along the gold
                # axis, keeping the angle mark clear of the edge tails.
                anchor = tail+along*component
                if along < 0:
                    line(anchor, tail, BLUE, 2.6, show)
                arrow(anchor, transverse, BLUE, show, 4.3, True)
                square(anchor, transverse, u, show, .35)
        if t >= 17.8:
            projected_cross = cross(ap, bp) if not collapsed else 0*u
            magnitude = (1-halved/2)*projected_cross
            # Compare the full vector with its half at equal camera depth.
            # The offset is tangent to the receiver and perpendicular to
            # the sight line, so it never changes the measured length.
            reference = halved*(1-ramp(t, 21.2, 21.42))
            if reference > 0:
                phi, theta = self.camera.get_phi(), self.camera.get_theta()
                sight = np.array([math.sin(phi)*math.cos(theta),
                                  math.sin(phi)*math.sin(theta), math.cos(phi)])
                across = unit(cross(rotation.T @ sight, u))
                shift = .26*halved*across
                line(Y, Y+shift, GOLD, 1.5, .48*reference)
                arrow(Y+shift, projected_cross, GOLD, .57*reference, 3.3)
            arrow(Y, magnitude, GOLD, ramp(t, 17.8, 18.32), 4, True)
            for j, (x, y) in enumerate(((P, L), (L, M), (M, P))):
                progress = ramp(t, 18.36+.28*j, 18.8+.28*j)
                luminous(x, mix(x, y, progress), GOLD, 2.3, window(t, 18.36, 20.5, .31))

    start_stage(face_draw, 4.4)
    sweep(7.6, 61, -48)
    sweep(11.2, 59, -30)
    sweep(14.4, 58, -14)
    sweep(17.8, 57, 3)
    sweep(21.2, 75, 20)
    sweep(24.4, 105, 36)
    end_stage()

    title = headline_words(("Every ray through the interior", "has one way out."), 66)
    self.cam(center=self.S, phi=55, theta=-4, zoom=1, run_time=.5, added=[FadeIn(title)])
    self.wait(1.4)
    self.play(FadeOut(title), run_time=.5)
    self.until(26.8)

    u = u0
    R = C+d*u
    Q = (C+R)/2
    E = unit(cross(OUT, u))
    F = cross(u, E)
    hits = np.array([landing(x, u) for x in V])
    xy = (hits-R) @ np.array([E, F]).T
    margin = np.abs(xy).max(axis=0)+.22
    scale = min(1.5, 3.93/(2*max(margin)))
    slopes = normals @ u
    exits = [i for i, l in enumerate(slopes) if l > 0]
    entries = [i for i, l in enumerate(slopes) if l < 0]

    def hull():
        order = sorted(range(len(xy)), key=lambda i: tuple(xy[i]))

        def chain(ordering):
            side = []
            for i in ordering:
                while len(side) > 1:
                    a0 = xy[side[-1]]-xy[side[-2]]
                    b0 = xy[i]-xy[side[-1]]
                    if a0[0]*b0[1] > a0[1]*b0[0]:
                        break
                    side.pop()
                side.append(i)
            return side[:-1]

        return chain(order)+chain(reversed(order))

    outline = hits[hull()]

    def seam_indices(which):
        i, j = which
        return sorted(set(faces[i]) & set(faces[j]))

    middle_hit = hits[seam_indices(exits)].mean(axis=0)

    def clip(q):
        lo, hi = [], []
        spans = []
        for i, (slack, slope) in enumerate(zip(limits-normals@q, slopes)):
            if slope > 0:
                hi.append((slack/slope, i))
                spans.append((-np.inf, slack/slope))
            elif slope < 0:
                lo.append((slack/slope, i))
                spans.append((slack/slope, np.inf))
            elif slack < 0:
                return None
            else:
                spans.append((-np.inf, np.inf))
        return (max(lo), min(hi), spans) if max(lo)[0] <= min(hi)[0] else None

    (low, entry), (high, leave), _ = clip(C)
    assert (entry, leave) == (3, 0)
    assert np.allclose([-low, high], 3*H/(2*(2*H+1)))
    assert np.allclose(landing(C+low*u, u), landing(C+high*u, u))
    # Rotate the entire stage toward the final face-on view. Direction,
    # receiver and solid remain locked together in model coordinates.
    reveal = [ValueTracker(0) for _ in faces]
    card([r"u", r"=", rf"\frac{{1}}{{{round(norm(direction))}}}", triple(direction)],
         47, 26.8, 30.2, {0:BLUE, 2:BLUE, 3:BLUE})
    card([r"N_{\mathrm{in}}\cdot u", r"<", r"0", r",\qquad",
          r"N_{\mathrm{out}}\cdot u", r">", r"0"],
         44, 30.2, 33.4, {0:OLIVE, 4:CORAL})
    card([r"A(u)", r"=", r"\sum_{N_i\cdot u>0}", r"N_i\cdot u"],
         44, 33.4, 36.6, {0:GOLD, 2:CORAL, 3:GOLD})
    caption("Each flat boundary restricts the ray. Together they leave one continuous segment.", 26.8, 30.2)
    caption("At entry the ray points inward. At exit its outward component is positive.", 30.2, 33.4)
    caption("Exit faces fill the shadow once. Shared edges and parallel faces add no area.", 33.4, 36.6)
    caption("The entrance faces cover that same shadow all over again.", 36.6, 40)

    def chord_draw(t):
        nonlocal origin, offset, rotation, opacity
        origin, offset = Q, np.zeros(3)
        turn = 39*(1-ramp(t, 33.4, 35.8)) + min(.8, max(0., t-36.6))
        # Once the traveller exits, roll about its line of travel while
        # the two endpoints trace to their common landing. The receiver
        # settles before the moving faces make contact with the plane.
        roll = -102*(1-ramp(t, 31.67, 33.85))
        rotation = rotation_matrix(turn*DEGREES, OUT) @ rotation_matrix(roll*DEGREES, u)
        opacity = ramp(t, 26.8, 27.23)*(1-ramp(t, 37.4, 37.91))
        deposit = ramp(t, 33.4, 34.65)
        solid = 1-deposit
        plane(R, u, E, *margin, 1)
        for i in sorted(range(4), key=lambda i: dot(centers[i], u)):
            patch(V[faces[i]], cols[i], .19, reveal[i].get_value()*solid, 1.3)
        for i, j in edges:
            line(V[i], V[j], INK, 1.9, .78*solid)
        for x, y in zip(V, hits):
            line(x, y, BLUE, 1.25, .52*solid)
            marker(x, INK, .033, solid)
        if solid > 0:
            # The full directed line already shows u. Retire the separate
            # direction key before either endpoint normal enters the shot.
            key = solid*(1-ramp(t, 30.2, 30.55))
            arrow(R-.8*margin[0]*E-.76*margin[1]*F-u, u, BLUE, key, 3.1)
        path(outline, GOLD, 1.6, .39*solid, closed=True)

        neighbor = .18*window(t, 28.98, 30.58, .38)
        probe = window(t, 34.65, 35.95, .42)
        q = C+neighbor*E+probe*(middle_hit-R)
        receiver_point = landing(q, u)
        (t0, i0), (t1, i1), ranges = clip(q)
        x, y = q+t0*u, q+t1*u
        if solid > 0:
            start = -1.88
            line(q+start*u, receiver_point, BLUE, 2.5, solid)
            arrow(q+start*u, .61*u, BLUE, solid, 3.6)
            if 27.08 <= t < 29.05:
                # Separate translated copies along a receiver tangent lying
                # in the image plane. Only their display offsets depend on
                # the observer. Every parameter bound comes from clip(q).
                phi, theta = self.camera.get_phi(), self.camera.get_theta()
                view = np.array([math.sin(phi)*math.cos(theta),
                                 math.sin(phi)*math.sin(theta), math.cos(phi)])
                across = unit(cross(rotation.T @ view, u))
                intersect = ramp(t, 28.4, 28.80)
                merge = ramp(t, 28.54, 28.98)
                for i, (lower, upper) in enumerate(ranges):
                    amount = window(t, 27.08+.09*i, 29.05, .14)
                    k = ramp(t, 27.25+.10*i, 27.78+.10*i)
                    shift = (i-1.5)*.23*(1-merge)*across
                    left = mix(mix(start, max(lower, start), k), t0, intersect)
                    right = mix(mix(d, min(upper, d), k), t1, intersect)
                    first = q+left*u+shift
                    last = q+right*u+shift
                    line(first, last, cols[i], 3.8, amount)
                    bound = last if slopes[i] > 0 else first
                    marker(bound, cols[i], .047, k*amount*(1-merge))
            for j, (x0, face) in enumerate(((x, i0), (y, i1))):
                k = window(t, 30.55+.72*j, 32.58, .29)
                patch(x0+.41*(V[faces[face]]-x0), cols[face], .65, k, 2.25)
                arrow(x0, normals[face]*k, cols[face], k, 4.5, True)
            bright = ramp(t, 28.66, 28.98)*solid
            luminous(x, y, GOLD, 5, bright)
            travel = mix(t0-.78, t1+.54, ramp(t, 30.5, 32.01))
            marker(q+travel*u, INK, .078, window(t, 30.41, 32.13, .18), True)
            # Move the endpoint dots themselves so the second trace crosses
            # the vacant exit. Both paths end at the same computed point.
            coral_arrival, olive_arrival = 32.53, 33.07
            for x0, face, depart, arrive in (
                (y, i1, 32.07, coral_arrival),
                (x, i0, coral_arrival, olive_arrival),
            ):
                k = ramp(t, depart, arrive)
                tip = mix(x0, receiver_point, k)
                if k > 0:
                    line(x0, tip, cols[face], 2.7, window(t, depart, arrive+.19))
                marker(tip, cols[face], .084, bright*(1-ramp(t, arrive, arrive+.10)), True)
            pulse = window(t, olive_arrival, 33.4, .16)
            marker(receiver_point, GOLD, .082+.067*pulse, pulse, True)

        # Exactly one subdivision is painted at any instant. Hold the same
        # computed hull while replacing the diagonal through the other pair.
        if t >= 33.4:
            which = exits if t < 36.89 else entries
            k = 1-ramp(t, 36.6, 36.89) if which is exits else ramp(t, 36.89, 37.18)
            # Both triangles and their shared edge use the very same
            # interpolated vertices, including during the flight.
            positions = mix(V, hits, deposit)
            for i in which:
                patch(positions[faces[i]], cols[i], .72, k*deposit, 1.2)
            path(outline, GOLD, 3.1, deposit, closed=True)
            m, h = positions[seam_indices(which)]
            luminous(m, h, INK, 2.3, k*deposit)
            if probe > 0:
                line(x, receiver_point, BLUE, 2.8, probe)
                luminous(x, y, GOLD, 3, probe)
                marker(y, cols[i1], .043, probe)
            # Recall the actual extremal edge-on segment by a rigid transfer
            # into the plane alongside the subdivision.
            recall = window(t, 34.89, 35.66, .18)
            if recall:
                segment = norm(landing(A, w)-landing(B, w))
                mid = R-(margin[0]-.09)*E
                luminous(mid-F*segment/2, mid+F*segment/2, CORAL, 2.6, recall)
        marker(receiver_point, GOLD, .082, 1-ramp(t, 36.46, 36.75), True)
        marker(receiver_point, INK, .041, 1-ramp(t, 36.46, 36.75))

    start_stage(chord_draw, 26.8)
    ensemble = LaggedStart(*[v.animate(run_time=.51).set_value(1) for v in reveal],
                           Wait(2.7), lag_ratio=.17)
    sweep(30.2, 64, 13, [ensemble])
    sweep(33.4, 67, 29)
    phi = math.degrees(math.acos(u[2]))
    theta = math.degrees(math.atan2(u[1], u[0]))
    sweep(36.6, phi, theta)
    # Keep the normal view through the seam change.
    sweep(37.4, phi, theta+.8)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1, run_time=38.2-self.now()-.001,
             added=[clock.animate.set_value(38.2)])
    end_stage(keep_last=True)
    self.remove(*reveal)
    self.wait(.6)
    self.until(38.8)
    # The kit starts the act clock after the cold-start frames. The join
    # strips exactly SETUP_FRAMES, so only the act and its clear-out count.
    fps = config.frame_rate
    timed_frames = round(self.now()*fps) + round(CLEAR_TIME*fps)
    assert timed_frames == round(self.act["seconds"]*fps)


# ----------------------------------------------------------------------
# Act 4: Two pairs of faces measure the shadow (33 s)
# ----------------------------------------------------------------------
def act_04(self):
    # OpenAI, "Finite angular cylinder covers below the half-area bound"
    # (September 27, 2026), definition (1.4) and Section 2, Lemma 2.1.
    # openai/math revision 0364b3e06d1c3b91010358658966a9ae79491f15.
    at = self.at
    colors = (CORAL, GOLD, BLUE, OLIVE)
    widths = ((7, 0.20), (14, 0.08))
    norm = np.linalg.norm

    def unit(v):
        return np.array(v, dtype=float) / norm(v)

    def part_time(start, end):
        return squish_rate_func(smooth, start, end)

    def formula(parts, size, y, tint, x=0, limit=12.9):
        obj = MathTex(*parts, font_size=size, color=INK)
        if obj.width > limit:
            obj.scale_to_fit_width(limit)
        for i, col in tint.items():
            obj[i].set_color(col)
        return obj.move_to(at(x, y))

    # Replace in a single frame so camera travel and reading time coincide.
    def caption(words):
        if self._cap is not None:
            self.remove(self._cap)
            self.remove_fixed_in_frame_mobjects(self._cap)
        # Measure ink at full point size. Condense only the horizontal
        # advance if the narrowest 28-point line still exceeds the margins.
        for size in (30, 29, 28):
            label = Text(words, font="Liberation Sans", font_size=size,
                         slant=ITALIC, color=INK)
            if label.width <= 12.95:
                break
        if label.width > 12.95:
            label.stretch_to_fit_width(12.95)
        back = SurroundingRectangle(label, buff=0.14, fill_opacity=0.91,
                                    fill_color=BG, stroke_width=0)
        self._cap = self.fixed(VGroup(back, label).move_to(3.27 * DOWN))
        self.add(self._cap)

    def card(body):
        body.move_to(ORIGIN)
        plate = RoundedRectangle(width=body.width+0.64, height=body.height+0.32,
                                 corner_radius=0.12, fill_opacity=0.96, fill_color=BG,
                                 stroke_color=GRAY, stroke_width=1.3, stroke_opacity=0.25)
        return self.fixed(VGroup(plate, body).move_to(3.12 * UP))

    def stroke(p, q, color, width=5, opacity=1):
        return Line(p, q, color=color, stroke_width=width, stroke_opacity=opacity)

    def bar(x, y, length, color, width=8):
        return stroke(at(x, y), at(x+length, y), color, width)

    def finish(end, hold):
        # Reserve the requested reading pause, absorbing sub-frame rounding.
        self.wait(max(0.1, min(hold, end-self.now())))
        self.until(end)

    def focus(eq, index, zoom, seconds, extra, first=0):
        others = VGroup(*(item for j, item in enumerate(eq) if first <= j != index))
        aura = glow(eq[index], GOLD, widths=widths)
        self.add(aura)
        self.bring_to_front(eq)
        self.zoom_to(eq[index].get_center(), zoom=zoom, run_time=seconds,
                     added=[dim(others, 0.24), *extra])
        return others, aura

    # 30
    # A width-only fit preserves the full 66-point cap height on both lines.
    title = VGroup(*(Text(line, font="Liberation Sans", font_size=66,
                          weight=BOLD, color=INK)
                     for line in ("Two pairs of faces are enough", "to measure the shadow.")))
    title.arrange(DOWN, buff=0.28)
    if title.width > 12.6:
        title.stretch_to_fit_width(12.6)
    self.fixed(title)
    self.play(FadeIn(title), run_time=0.5)
    self.wait(1.6)
    self.play(FadeOut(title), run_time=0.5)
    self.remove_fixed_in_frame_mobjects(title)
    self.until(4.6)

    # 31. All physical data are in the original coordinates, before staging.
    H = math.sqrt(2)
    vertices = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, H], [0, -1, H]])
    C = vertices.mean(axis=0)
    faces = [(0, 2, 3), (1, 3, 2), (2, 0, 1), (3, 1, 0)]
    N, centroids = [], []
    for ids in faces:
        p, q, r = vertices[list(ids)]
        center = (p+q+r)/3
        normal = np.cross(q-p, r-p)/2
        if normal @ (center-C) < 0:
            normal = np.cross(r-p, q-p)/2
        N.append(normal)
        centroids.append(center)
    N = np.array(N)
    centroids = np.array(centroids)
    edges = [(i, j) for i in range(4) for j in range(i)]
    side = np.array([norm(vertices[i]-vertices[j]) for i, j in edges])
    altitude = np.sqrt(side[0]**2 - (side[0]/2)**2)
    assert np.allclose(side, side[0])
    assert np.allclose(np.linalg.norm(N, axis=1), altitude*side[0]/2)
    support = np.einsum("ij,ij->i", N, centroids)
    assert np.all(vertices @ N.T <= support + 1e-12)
    pair = N.reshape(2, 2, 3).sum(axis=1)
    assert np.array_equal(pair[0], -pair[1])
    u = unit([2, 2, 1])
    d = 3
    R = C + d*u
    Q = np.array([p+(d-(p-C)@u)*u for p in vertices])
    e1 = unit(np.cross(OUT, u))
    e2 = np.cross(u, e1)
    uv = (Q-R) @ np.stack((e1, e2), axis=1)
    signed = N @ u
    sides = [np.flatnonzero(sign*signed > 0) for sign in (1, -1)]
    totals = [sum(abs(signed[i]) for i in group) for group in sides]
    assert np.isclose(*totals)

    def half_hull(order):
        chain = []
        for k in order:
            while len(chain) >= 2:
                a, b = uv[chain[-2]], uv[chain[-1]]
                if np.linalg.det(np.stack((b-a, uv[k]-a))) > 0:
                    break
                chain.pop()
            chain.append(k)
        return chain[:-1]

    order = sorted(range(len(uv)), key=lambda k: tuple(uv[k]))
    hull = half_hull(order) + half_hull(order[::-1])
    outline = uv[hull]
    assert np.isclose(sum(np.linalg.det(np.stack((p, q))) for p, q in
                          zip(outline, np.roll(outline, -1, axis=0)))/2, totals[0])
    mid = (uv.min(axis=0)+uv.max(axis=0))/2
    half = np.ptp(uv, axis=0)/2 + 0.19
    panel = [R+(mid[0]+s*half[0])*e1+(mid[1]+t*half[1])*e2
             for s, t in [(-1,-1), (1,-1), (1,1), (-1,1)]]
    # The same rigid turn opens the loop and shows both sides of the receiver.
    screen_right = unit([math.sin(35*DEGREES), math.cos(35*DEGREES), 0])
    view_axis = (math.sin(62*DEGREES)*unit([math.cos(35*DEGREES), -math.sin(35*DEGREES), 0])
                 + math.cos(62*DEGREES)*OUT)
    screen_up = np.cross(view_axis, screen_right)
    # Look across the two diagonal edges of the loop. The receiver is above
    # and behind the solid, with a clear span of visible rays between them.
    rot = rotation_matrix(5*DEGREES, screen_right) @ rotation_matrix(101*DEGREES, OUT)
    pivot = C+d*u/2
    anchor = np.array([-3.35, 0.18, -1.48])
    offset = 1.05*u
    ray_tail = C + 1.25*e2
    cloud = np.vstack((vertices, centroids+N, panel, np.array(panel)+offset,
                       ray_tail, ray_tail+u))
    local = (cloud-pivot) @ rot.T
    # Fit the perspective image at sampled poses, including the separated sheet.
    scale = 1.36
    for t in np.linspace(0, 1, 31):
        # Sample all three segments of the approach, accounting for the
        # second sheet only until it has slid back to the first.
        steps = [0, 0.2, 0.45, 1]
        phi, theta = np.deg2rad((np.interp(t, steps, [0, 48, 54, 62]),
                                  np.interp(t, steps, [-90, -60, -47, -35])))
        right = np.array([-math.sin(theta), math.cos(theta), 0])
        front = np.array([math.cos(theta), math.sin(theta), 0])
        up = OUT*math.sin(phi)-front*math.cos(phi)
        look = front*math.sin(phi)+OUT*math.cos(phi)
        bounds = local.copy()
        bounds[12:16] -= np.interp(t, steps, [0, 0, 1, 1]) * (rot @ offset)
        for _ in range(4):
            pts = anchor + scale*bounds
            factor = 20/(20-pts@look)
            fit = max(max(abs(factor*(pts@right)))/6.45,
                      max(abs(factor*(pts@up)))/2.73)
            if fit <= 1:
                break
            scale /= fit

    def world(p):
        return at(*(anchor + scale*(rot @ (p-pivot))))

    def arrow(start, end, color, weight=5):
        direction = unit(end-start)
        normal = unit(np.cross(direction, RIGHT if abs(direction[0]) < 0.9 else UP))
        other = np.cross(direction, normal)
        base = end - 0.27*scale*direction
        ring = [base+0.075*scale*(math.cos(t)*normal+math.sin(t)*other)
                for t in np.arange(8)*TAU/8]
        head = VGroup(*(Polygon(a, b, end, color=color, fill_opacity=1,
                               stroke_width=0.45) for a, b in zip(ring, ring[1:]+ring[:1])))
        return VGroup(stroke(start, base, color, weight), head)

    solid = VGroup(*(Polygon(*(world(vertices[j]) for j in f), fill_color=col,
                             fill_opacity=0.38, stroke_width=0).set_shade_in_3d(True)
                    for f, col in zip(faces, colors)),
                   *(stroke(world(vertices[i]), world(vertices[j]), INK, 2.3)
                     for i, j in edges))
    arrows = VGroup(*(arrow(world(p), world(p+n), col)
                      for p, n, col in zip(centroids, N, colors)))
    guides = VGroup(*(stroke(world(p), world(q), BLUE, 1.8, 0.62)
                      for p, q in zip(vertices, Q)),
                    arrow(world(ray_tail), world(ray_tail+u), BLUE, 4))
    receiver = Polygon(*map(world, panel), stroke_color=GRAY, stroke_opacity=0.6,
                       stroke_width=1.7, fill_color=BLUE, fill_opacity=0.10)
    experiment = VGroup(solid, guides, arrows, receiver)

    def subdivision(points, ids, opacity):
        tiles = VGroup(*(Polygon(*(points[k] for k in faces[i]), fill_color=colors[i],
                                  fill_opacity=opacity, stroke_width=0) for i in ids))
        a, b = sorted(set(faces[ids[0]]) & set(faces[ids[1]]))
        seam = stroke(points[a], points[b], INK, 2.1)
        border = Polygon(*(points[k] for k in hull), color=GOLD, stroke_width=3.4)
        return VGroup(tiles, seam, border)

    sheets = [subdivision(list(map(world, Q)), ids, 0.5) for ids in sides]
    slide = scale*(rot @ offset)
    sheets[1].shift(slide)
    second = receiver.copy().shift(slide)
    caption("The sideways parts cancel. Two upward units exactly balance two downward units.")
    self.cam(center=self.S, phi=48, theta=-60, zoom=1, run_time=0.4, added=[
        FadeIn(experiment), *(FadeIn(m, rate_func=part_time(0.45, 1))
                              for m in (sheets[0], second, sheets[1]))])
    self.cam(center=self.S, phi=54, theta=-47, zoom=1, run_time=0.6, added=[
        sheets[1].animate.shift(-slide), second.animate.shift(-slide)])
    self.remove(second)

    loop_center = at(*(1.38*screen_right - 0.10*screen_up + 3.6*view_axis))
    B = loop_center - scale*rot @ (pair[0]/2)
    tips = [B + scale*rot @ delta for delta in
            np.vstack((np.zeros(3), np.cumsum(N, axis=0)))]
    tips[-1] = B
    loop = [arrows[i].copy() for i in range(len(N))]
    shifts = [Transform(obj, arrow(tips[i], tips[i+1], colors[i]),
                        rate_func=part_time(0.01+0.085*i, 0.20+0.085*i))
              for i, obj in enumerate(loop)]
    # Translate both pair sums into separate lanes. The guides join the
    # actual endpoints at equal heights without obscuring the arrowheads.
    first_lane, second_lane = (distance*screen_right for distance in (2.08, 2.64))
    resultant = VGroup(
        *(stroke(tips[i], tips[i]+second_lane, GRAY, 1.45, 0.54) for i in (0, 2)),
        arrow(B+first_lane, B+scale*rot@pair[0]+first_lane, GOLD, 5),
        arrow(tips[2]+second_lane, tips[2]+scale*rot@pair[1]+second_lane, OLIVE, 5))

    def triple(v):
        return "(" + ",".join(str(int(round(x))) for x in v) + ")"

    area_vector_balance = formula(
        [rf"\sum_{{i=1}}^{{{len(N)}}}N_i", r"=", triple(pair[0]), r"+",
         triple(pair[1]), r"=", r"\mathbf{0}"], 42, 0, {0:CORAL, 2:GOLD, 4:OLIVE, 6:OLIVE})
    first_card = card(area_vector_balance)
    self.add(*loop)
    self.cam(center=self.S, phi=62, theta=-35, zoom=1,
             run_time=max(0.1, 8.2-self.now()-0.001), added=[
                 *shifts, dim(experiment, 0.54),
                 FadeIn(resultant, rate_func=part_time(0.38, 0.47)),
                 FadeIn(first_card, rate_func=part_time(0.37, 0.53))])
    self.until(8.2)

    # 32. Rotate the receiver coordinates isometrically into the floor.
    caption("Taking the same component of every arrow preserves their exact balance.")
    self.remove(first_card)
    signed_totals_balance = formula(
        [r"\sum_{N_i\cdot u>0}N_i\cdot u", r"=", r"-\sum_{N_i\cdot u<0}N_i\cdot u"],
        40, 0, {0:GOLD, 2:GOLD})
    second_card = card(signed_totals_balance)
    self.add(second_card)
    basis = rot @ np.column_stack((e1, e2, u))
    turn = math.acos(np.clip((np.trace(basis)-1)/2, -1, 1))
    axis = unit([basis[2,1]-basis[1,2], basis[0,2]-basis[2,0], basis[1,0]-basis[0,1]])
    flat_scale = 1.65 / np.ptp(uv[:,1])
    center3 = world(R+mid[0]*e1+mid[1]*e2)
    centers = [at(x, 2) for x in (-2.15, 2.15)]

    def unfold(index):
        def update(obj, alpha):
            axes = rotation_matrix((1-alpha)*turn, axis)[:, :2]
            loc = interpolate(center3, centers[index], alpha)
            loc += DOWN*math.sin(PI*alpha)*0.75
            factor = interpolate(scale, flat_scale, alpha)
            points = loc + factor*(uv-mid) @ axes.T
            obj.become(subdivision(points, sides[index], interpolate(0.5, 0.8, alpha)))
        return UpdateFromAlphaFunc(sheets[index], update, rate_func=part_time(0.07, 1))

    direction = rot @ u
    foot = B + (tips[2]-B) @ direction * direction/2
    spin = unit(np.cross(direction, RIGHT))
    arc = math.acos(direction @ RIGHT)
    total = totals[0]
    targets = []
    tracks = []
    for row, ids in enumerate(sides):
        start = -total/2
        for i in ids:
            end = start + abs(signed[i])
            tracks.append(stroke(tips[i], tips[i+1], colors[i], 7))
            targets.append((i, row, start, end))
            start = end

    def resolve(lines, alpha):
        drop = part_time(0, 0.33)(alpha)
        gather = part_time(0.33, 0.59)(alpha)
        # Lower the assembled components first. Rotate at their original
        # length, then expand them together only once they lie horizontally.
        lower = part_time(0.42, 0.62)(alpha)
        turn_bars = part_time(0.60, 0.81)(alpha)
        center_bars = part_time(0.64, 0.86)(alpha)
        lift = part_time(0.83, 1)(alpha)
        along = rotation_matrix(arc*turn_bars, spin) @ direction
        across = unit(np.cross(OUT, along))
        base = interpolate(foot, at(2.95, -0.77), lower)
        base = interpolate(base, at(0, -0.77), center_bars)
        base = interpolate(base, at(0, 0.7), lift)
        length_scale = interpolate(scale, 2.28, part_time(0.78, 0.96)(alpha))
        for line, (i, row, a, b) in zip(lines, targets):
            endpoints = []
            for j, value in enumerate([a, b] if row == 0 else [b, a]):
                p = tips[i+j]
                perpendicular = foot + ((p-foot)@direction)*direction
                target = base + (0.16-row*0.32)*across + along*value*length_scale
                endpoints.append(interpolate(interpolate(p, perpendicular, drop), target, gather))
            line.set_points_as_corners(endpoints)

    bars = VGroup(*tracks)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1, run_time=2, added=[
        FadeOut(experiment, rate_func=part_time(0, 0.43)),
        FadeOut(resultant, rate_func=part_time(0, 0.27)),
        *(FadeOut(a, rate_func=part_time(0, 0.32)) for a in loop),
        unfold(0), unfold(1), UpdateFromAlphaFunc(bars, resolve, rate_func=linear),
        FadeOut(second_card, rate_func=part_time(0.29, 0.46))])
    finish(11, 0.8)

    # 33. The correcting factor only appears when the two coverings meet.
    caption("All four face shadows together cover the same region twice.")
    fraction = rf"\frac{{1}}{{{len(sides)}}}"
    opening = [r"A(u)", r"=", fraction]
    half_absolute_sum = formula(opening+[rf"\sum_{{i=1}}^{{{len(N)}}}", r"|N_i\cdot u|"],
                                60, 0.25, {0:GOLD, 2:GOLD, 3:CORAL, 4:GOLD})
    eq = half_absolute_sum
    # Leave a margin at the right bar even in the fraction close-up.
    reach = eq.get_right()[0]-eq[2].get_center()[0]
    eq.scale(min(1, 6.65/(2.3*reach)))
    hull_y = max(2.32, eq.get_top()[1]-self.S[1]+0.41+flat_scale*np.ptp(uv[:,1])/2)
    united = [subdivision(at(0, hull_y)+flat_scale*np.column_stack((uv-mid, np.zeros(4))),
                          ids, opacity) for ids, opacity in zip(sides, (0.78, 0.42))]
    united[1][2].set_stroke(opacity=0)
    self.play(FadeOut(bars), run_time=0.2)
    self.play(*(Transform(sheet, dest, rate_func=part_time(0.08, 0.81))
                for sheet, dest in zip(sheets, united)),
              FadeIn(eq[3:], rate_func=part_time(0, 0.4)),
              FadeIn(eq[:3], rate_func=part_time(0.62, 1)), run_time=1.2)
    self.remove(*eq)
    self.add(eq)
    finish(13.2, 0.8)

    # 34
    caption("Every ordinary shadow point was counted at both ends of its ray.")
    # Keep the common border and the two actual seams registered just
    # above the fraction. Only the filled interiors disappear.
    inset = eq[2].get_center() + 1.12*UP
    outlines = []
    for i, sheet in enumerate(sheets):
        outline_view = sheet.copy().scale_to_fit_height(0.68).move_to(inset)
        outline_view[0].set_fill(opacity=0)
        outline_view[1].set_stroke(INK, width=1.5, opacity=0.22)
        outline_view[2].set_stroke(GOLD, width=2.5, opacity=0.40 if i == 0 else 0)
        outlines.append(Transform(sheet, outline_view, rate_func=part_time(0, 0.58)))
    rest, aura = focus(eq, 2, 2.3, 1.6, outlines)
    finish(15.8, 1)

    # 35. Read off each sign before using |-s|=|s|.
    caption("Insert the four arrows. Reversing a whole sign leaves its magnitude unchanged.")
    self.pull_back(run_time=1.2, added=[dim(rest, 1), FadeOut(aura),
                                        *(FadeOut(sheet) for sheet in sheets)])

    def products(reverse):
        parts = opening+[r"\bigl("]
        for i, vec in enumerate(N):
            if i:
                parts.append(r"+")
            axis_id = int(np.argmax(abs(vec[:2])))
            axis_name = "xy"[axis_id]
            sign = -1 if reverse and vec[axis_id] < 0 else 1
            prefix = "-" if sign*vec[axis_id] < 0 else ""
            op = "+" if sign*vec[2] > 0 else "-"
            parts.append(rf"|{prefix}Hu_{axis_name}{op}u_z|")
        parts.append(r"\bigr)")
        return formula(parts, 39, 0.5, {0:GOLD, 2:GOLD,
                       **{4+2*i:c for i, c in enumerate(colors)}})

    def underlines(groups):
        segments = VGroup()
        for i, group in enumerate(groups):
            left = group.get_left()[0] - self.S[0]
            y = group.get_bottom()[1]-self.S[1]-0.30
            for j in range(2):
                segments.add(bar(left+group.width*j/2, y, group.width/2, colors[2*i+j], 4))
        return segments

    signed_substitution = products(False)
    paired = products(True)
    braces = underlines([paired[4:7], paired[8:11]])
    self.play(ReplacementTransform(eq[:3], signed_substitution[:3],
                                        rate_func=part_time(0, 0.56)),
              FadeOut(eq[3:], rate_func=part_time(0, 0.35)),
              FadeIn(signed_substitution[3:], rate_func=part_time(0.58, 1)), run_time=0.6)
    self.remove(eq, *eq, *signed_substitution)
    self.add(signed_substitution)
    self.wait(0.4)
    self.play(ReplacementTransform(signed_substitution, paired),
              LaggedStart(*(Create(seg) for seg in braces), lag_ratio=0.16),
              run_time=0.8)
    self.remove(*braces)
    self.add(braces)
    finish(19.6, 0.8)

    # 36. For either choice of signs the unordered distances are the same.
    caption("Number-line schematic. Inside, distances span the interval. Outside, the opposite offsets cancel.")
    twice = str(len(sides))
    identity = formula([r"|a+b|", r"+", r"|a-b|", r"=", twice, r"\max(|a|,|b|)"],
                       54, 0.75, {0:CORAL, 2:BLUE, 4:GOLD, 5:GOLD})
    reference = 2.38
    baseline = -0.75
    def tick(x, y, color, height=0.18):
        return stroke(at(x, y-height/2), at(x, y+height/2), color, 3)

    number_line = VGroup(bar(-4.1, baseline, 8.2, GRAY, 2))
    for x, s, col in [(-reference, r"-|b|", GOLD), (0, r"0", GRAY), (reference, r"|b|", GOLD)]:
        number_line.add(tick(x, baseline, col, 0.24),
                        MathTex(s, font_size=35, color=col).move_to(at(x, baseline+0.36)))
    marker = MathTex(r"|a|", color=INK, font_size=35)
    def distances(value):
        y1, y2 = -1.20, -1.65
        g = VGroup(stroke(at(-reference, baseline), at(-reference, y1), CORAL, 2),
                   stroke(at(reference, baseline), at(reference, y2), BLUE, 2),
                   stroke(at(value, baseline), at(value, y2), INK, 1.8),
                   bar(-reference, y1, reference+value, CORAL, 8),
                   tick(-reference, y1, CORAL), tick(value, y1, CORAL),
                   Dot(at(value, baseline), radius=0.085, color=INK),
                   marker.copy().move_to(at(value, y2-0.37)))
        short = VMobject(color=BLUE, stroke_width=8)
        short.set_points_as_corners([at(reference, y2), at(value, y2)])
        if value == reference:
            short.set_stroke(opacity=0)
        g.add(short, tick(reference, y2, BLUE), tick(value, y2, BLUE))
        # Outside, the longer distance contains one extra B to the left
        # of zero. Its twin fits the exact gap on the short track.
        gain = min(1, max(0, (value-reference)/(reference/4)))
        g.add(stroke(at(0, y1-0.1), at(0, y1+0.1), INK, 2, gain),
              stroke(at(-reference, y1-0.10), at(0, y1-0.10), GOLD, 3, gain),
              stroke(at(0, y2-0.10), at(reference, y2-0.10), GOLD, 3, gain),
              stroke(at(0, y2-0.10), at(0, y2+0.10), GOLD, 2, gain))
        return g

    track = distances(reference/2)
    self.play(FadeOut(paired, rate_func=part_time(0, 0.46)), FadeOut(braces, rate_func=part_time(0.48, 1)),
              FadeIn(identity, rate_func=part_time(0.47, 1)), run_time=0.6)
    self.play(FadeIn(number_line, rate_func=part_time(0, 0.48)),
              FadeIn(track, rate_func=part_time(0.21, 1)), run_time=0.8)
    for start in (reference/2, reference):
        def slide_point(mob, alpha, start=start):
            mob.become(distances(start+alpha*reference/2))
        self.play(UpdateFromAlphaFunc(track, slide_point), run_time=0.6)
    finish(22.8, 0.6)

    # 37. Keep both candidates and the exact maximum on a common scale.
    caption("In both cases, the sum is twice the larger magnitude.")
    dest = identity[5].get_center()-self.S
    key_labels = [MathTex(term, color=c, font_size=26).scale_to_fit_height(0.21)
                  for term, c in [(r"|a|", CORAL), (r"|b|", BLUE)]]
    def comparison(alpha):
        move = part_time(0.14, 0.39)(alpha)
        settle = part_time(0.35, 0.59)(alpha)
        leave = part_time(0, 0.19)(alpha)
        change = part_time(0.56, 1)(alpha)
        A = interpolate(3*reference/2, reference/2, change)
        # Carry the lengths around the right end of the identity.
        x = interpolate(interpolate(0, 4.2, leave), dest[0]-0.97, settle)
        y = interpolate(-1.18, dest[1]+1.52, move)
        k = interpolate(interpolate(1, 0.35, leave), 0.64, settle)
        result = VGroup()
        for j, (a, c) in enumerate([(A, CORAL), (reference, BLUE), (max(A, reference), GOLD)]):
            level = y-interpolate(0.44*j, (0, 0.30, 0.51)[j], move)
            visible = part_time(0.11, 0.19)(alpha)
            result.add(bar(x, level, k*a, c, 5).set_stroke(opacity=visible),
                       tick(x+k*a, level, c, 0.10).set_stroke(opacity=visible))
            if j < 2:
                label = key_labels[j].copy().move_to(at(x-0.32, level))
                result.add(label.set_opacity(settle))
        return result
    compare = comparison(0)
    # Wrap the two distances onto a smaller line above the equality.
    # Raise before sliding so they do not pass through the multiplier.
    left_side = identity[:3]
    original_left = left_side.copy()
    initial = original_left.get_center()
    compact = identity[5].get_center() + 0.66*UP + 0.37*LEFT

    def reflow(mob, progress):
        rise = part_time(0, 0.21)(progress)
        slide = part_time(0.16, 0.48)(progress)
        center = interpolate(initial, compact, slide)
        center[1] = interpolate(initial[1], compact[1], rise)
        line = original_left.copy().scale(interpolate(1, 0.68, rise))
        line.move_to(center).set_opacity(interpolate(1, 0.24, part_time(0, 0.5)(progress)))
        mob.become(line)

    # A fine warm-white edge keeps the dim multiplier readable at 24%.
    identity[4].set_stroke(INK, width=1.25, opacity=1)
    rest, aura = focus(identity, 5, 2.2, 1.8, [
        UpdateFromAlphaFunc(left_side, reflow, rate_func=linear),
        FadeOut(number_line, rate_func=part_time(0, 0.11)),
        FadeOut(track, rate_func=part_time(0, 0.11)),
        UpdateFromAlphaFunc(compare, lambda m, a: m.become(comparison(a)), rate_func=linear)], first=3)
    finish(25.6, 1)

    # 38. The two factors multiply separate summands under one common half.
    caption("Each pair supplies a factor of two, cancelling the original half.")
    self.pull_back(run_time=1.0, added=[
        UpdateFromAlphaFunc(left_side, lambda m, a: reflow(m, 1-a), rate_func=linear),
        dim(rest, 1), FadeOut(aura), FadeOut(compare, rate_func=part_time(0.78, 1))])
    identity[4].set_stroke(width=0)
    maxima = [r"\max(H|u_x|,|u_z|)", r"\max(H|u_y|,|u_z|)"]
    two_maxima = formula(opening[:2]+[maxima[0], r"+", maxima[1]+r"."], 46, 0.45,
                         {0:GOLD, 2:CORAL, 4:BLUE}, limit=12.8)
    simplified = underlines([two_maxima[2], two_maxima[4]])
    # Keep the half, delimiters, central plus and underlines stationary.
    # Each replacement is already typeset inside its original pair's bounds.
    slots = [paired[4:7], paired[8:11]]
    factors = []
    for i, slot in enumerate(slots):
        term = MathTex(twice, maxima[i], font_size=40, color=INK)
        term[0].set_color(GOLD)
        term[1].set_color(colors[2*i])
        term.move_to(slot.get_center())
        factors.append(term)
    cancel = VGroup(*(stroke(m.get_corner(DL)-0.05*UR, m.get_corner(UR)+0.05*UR, INK, 3)
                      for m in (paired[2], factors[0][0], factors[1][0])))
    self.remove(identity, *identity, rest, left_side)
    # One second, independent of render rate. Each pair is replaced in
    # place on its own cue, with no crossfade of unrelated glyphs.
    substitution = VGroup(paired, braces, *factors)

    def replace_pairs(group, elapsed):
        for i, cue in enumerate((0.30, 0.40)):
            changed = elapsed >= cue
            group[0][4+4*i:7+4*i].set_opacity(0 if changed else 1)
            group[2+i].set_opacity(1 if changed else 0)

    replace_pairs(substitution, 0)
    self.add(substitution)
    self.play(UpdateFromAlphaFunc(substitution, replace_pairs, rate_func=linear),
              *(Create(mark, rate_func=part_time(0.70, 0.87)) for mark in cancel),
              run_time=1.0)
    self.remove(substitution, *cancel)
    self.add(two_maxima, simplified)
    finish(28.2, 0.6)

    # 39. This direction supplies lengths for the illustration only.
    caption("Divide by the height. Each comparison keeps the larger of two lengths.")
    sample = unit([4, 1, 3])
    h = abs(sample[2])/H
    chosen = [max(abs(sample[j]), h) for j in range(2)]
    defs = []
    for j, (symbol, component) in enumerate([(r"U", r"|u_x|"), (r"V", r"|u_y|")]):
        defs.append(formula([symbol, r"=", r"\max(", component, r",", r"|u_z|/H", r")"],
                            40, 0.65, {0:colors[2*j], 2:GOLD, 3:BLUE, 5:GOLD},
                            x=(-1)**(j+1)*3.1, limit=5.9))
    marks = underlines(defs)
    self.play(ReplacementTransform(simplified, marks),
              FadeOut(two_maxima, rate_func=part_time(0, 0.41)),
              FadeIn(defs[0], rate_func=part_time(0.42, 0.90)),
              FadeIn(defs[1], rate_func=part_time(0.52, 1)), run_time=0.8)
    k = 4.95
    lefts = [(-1)**(j+1)*3.1-k*chosen[j]/2 for j in range(2)]
    candidates = [bar(lefts[j], -0.8, k*abs(sample[j]), colors[2*j], 9) for j in range(2)]
    shared = [bar(x, -1.25, k*h, GOLD, 9) for x in lefts]
    self.play(*(Create(c) for c in candidates), Create(shared[0]), run_time=0.4)
    self.play(TransformFromCopy(shared[0], shared[1]),
              *(Indicate(f[5], color=GOLD, scale_factor=1.15) for f in defs), run_time=0.8)
    final_eq = formula(opening[:2]+[r"H", r"(", r"U", r"+", r"V", r")"],
                       60, 0.35, {0:GOLD, 2:OLIVE, 4:CORAL, 6:BLUE})
    join = -k*sum(chosen)/2
    chosen_bars = []
    final_bars = []
    unused = []
    for j in range(2):
        bars_j = (candidates[j], shared[j])
        select = int(h > abs(sample[j]))
        chosen_bars.append(bars_j[select])
        unused.append(bars_j[1-select])
        final_bars.append(bar(join, -1.15, k*chosen[j], colors[2*j], 11))
        join += k*chosen[j]
    join_tick = tick(-k*sum(chosen)/2 + k*chosen[0], -1.15, INK, 0.28)
    self.play(*(FadeOut(m, rate_func=part_time(0, 0.43)) for m in [*defs, *unused, marks]),
              *(Transform(m, dest) for m, dest in zip(chosen_bars, final_bars)),
              FadeIn(final_eq, rate_func=part_time(0.45, 1)),
              FadeIn(join_tick, rate_func=part_time(0.82, 1)), run_time=0.8)
    finish(31.8, 0.8)


# ----------------------------------------------------------------------
# Act 5: The vertical part is hidden in both measurements (45 s)
# ----------------------------------------------------------------------
def act_05(self):
    # OpenAI, "Finite angular cylinder covers below the half-area bound"
    # (September 27, 2026), definition (1.4) and Section 2, Lemma 2.1.
    # openai/math 0364b3e06d1c3b91010358658966a9ae79491f15
    at = self.at
    norm = np.linalg.norm

    def unit(v):
        return np.asarray(v, dtype=float) / norm(v)

    X = np.array([(-1, 0, 0), (1, 0, 0)])
    Y = np.array([(0, -1, math.sqrt(2)), (0, 1, math.sqrt(2))])
    height_vector = Y.mean(axis=0) - X.mean(axis=0)
    H = norm(height_vector)
    u = unit((4, 1, 3))
    x, y, z = abs(u)
    h = z / H
    U, V = max(x, h), max(y, h)
    one = str(round(u @ u))
    two = str(round(height_vector @ height_vector))
    zero = str(int(X[0, 2]))

    def window(a, b):
        return lambda t: smooth(max(0., min(1., (t-a)/(b-a))))

    def pulse(a, b):
        return lambda t: there_and_back(max(0., min(1., (t-a)/(b-a))))

    def fitted_text(content, title=False):
        # Use measured Pango outlines. Select a real point size before layout
        # so no subsequent fit-to-width operation can reduce the type size.
        style = dict(weight=BOLD, line_spacing=.9) if title else dict(slant=ITALIC)
        sizes = (72, 70, 68, 66, 64) if title else (30, 29, 28)
        max_width = 12.6 if title else 13.1
        for family in ("Nimbus Sans Narrow", "Liberation Sans Narrow", "Liberation Sans"):
            for size in sizes:
                words = Text(content, font=family, font_size=size, color=INK, **style)
                if words.width <= max_width:
                    assert words.font_size >= sizes[-1] - 1e-5
                    return words
        raise ValueError("No caption font fits at the required size")

    def caption(line):
        # A cut on the beat leaves the full camera move for the geometry.
        if self._cap is not None:
            self.remove(self._cap)
        words = fitted_text(line)
        back = Rectangle(width=words.width+.34, height=words.height+.06,
                         stroke_width=0, fill_color=BG, fill_opacity=.96)
        self._cap = self.fixed(VGroup(back, words).move_to(3.27*DOWN))
        self.add(self._cap)

    def formula(parts, size, point, limit=12.7):
        f = MathTex(*parts, font_size=size, color=INK)
        for part, tex in zip(f, parts):
            if tex in (r"U", r"U^2"):
                part.set_color(CORAL)
            elif tex in (r"V", r"V^2") or tex.startswith(r"|u_"):
                part.set_color(BLUE)
            elif tex.startswith("H") or r"\sqrt" in tex or tex in (one, one+"."):
                part.set_color(OLIVE)
            elif tex == r"A(u)" or tex.startswith(r"\max"):
                part.set_color(GOLD)
            if "U" in tex and "V" in tex:
                if "UV" in tex:
                    part.set_color(GOLD)
                part[tex.index("U")].set_color(CORAL)
                part[tex.index("V")].set_color(BLUE)
            if "u_z" in tex and "H" in tex:
                part.set_color(GOLD)
                if r"\frac" in tex:
                    n = 1 if tex.startswith(r"\frac{2") else 0
                    component_count = 5 if "|u_z|^2" in tex else 4
                    for glyph in part[n:n+component_count]:
                        glyph.set_color(BLUE)
                    for glyph in part[-(2 if "H^2" in tex else 1):]:
                        glyph.set_color(OLIVE)
                else:
                    part[-1].set_color(OLIVE)
                    if tex.endswith("H^2"):
                        part[-2].set_color(OLIVE)
                        part[1:6].set_color(BLUE)
                    else:
                        part[:4].set_color(BLUE)
        if f.width > limit:
            f.scale_to_fit_width(limit)
        return f.move_to(point)

    def line(p, q, col, width=3):
        return Line(p, q, color=col, stroke_width=width)

    def light(mob, color):
        return glow(mob, color, widths=((7, .20), (14, .08))).set_z_index(-1)

    def switch(old, new, a=0, b=1):
        mid = (a+b)/2
        return [FadeOut(old, rate_func=window(a, mid)),
                FadeIn(new, rate_func=window(mid, b))]

    # 40
    headline = self.fixed(fitted_text(
        "The vertical part is hidden\nin both measurements.", title=True))
    self.play(FadeIn(headline), run_time=.5)
    self.wait(1.6)
    self.play(FadeOut(headline), run_time=.5)
    self.until(4.6)

    # 41. The planes meet along OQ. Both right angles use actual leg vectors.
    caption("Pythagoras twice gives one total for the three squared steps, in every direction.")
    components = formula([r"|u_x|^2", r"+", r"|u_y|^2", r"+", r"|u_z|^2",
                          r"=", one], 46, ORIGIN)
    plate = RoundedRectangle(width=components.width+.64, height=components.height+.32,
                             corner_radius=.12, stroke_color=GRAY, stroke_width=1.4,
                             stroke_opacity=.25, fill_color=BG, fill_opacity=.96)
    card = self.fixed(VGroup(plate, components).move_to(3.12*UP))

    def elbow(a, b, c, length):
        d = length*unit(a-b)
        e = length*unit(c-b)
        return VMobject(color=INK, stroke_width=2).set_points_as_corners(
            [b+d, b+d+e, b+e])

    def triangles(v, k, center, planar=False):
        o = center - k*v/2
        p = o + k*v[0]*RIGHT
        q = p + k*v[1]*UP
        t = q + k*v[2]*OUT
        if planar:
            # Unfold OPQ and OQT about OQ, placing P below the diagonal.
            d = norm(q-o)
            o = center - (d*RIGHT + k*v[2]*UP)/2
            p = o + k*k*v[0]*(v[0]*RIGHT-v[1]*UP)/d
            q = o + d*RIGHT
            t = q + k*v[2]*UP
        floor = VGroup(Polygon(o, p, q, stroke_width=0, fill_color=CORAL, fill_opacity=.22),
                       line(o, p, CORAL, 5), line(p, q, BLUE, 5), line(o, q, INK),
                       elbow(o, p, q, .053*k))
        rise = VGroup(Polygon(o, q, t, stroke_width=0, fill_color=BLUE, fill_opacity=.20),
                      line(q, t, GOLD, 5), elbow(o, q, t, .065*k))
        axis = unit(t-o)
        side = unit(np.cross(axis, OUT if planar else UP))
        base = t-.081*k*axis
        arrow = VGroup(line(o, base, BLUE, 6))
        if planar:
            arrow.add(Polygon(t, base+.034*k*side, base-.034*k*side,
                              fill_color=BLUE, fill_opacity=1, stroke_width=0))
        else:
            ring = [base+.036*k*(math.cos(a)*side + math.sin(a)*np.cross(axis, side))
                    for a in np.arange(8)*TAU/8]
            for i, pt in enumerate(ring):
                arrow.add(Polygon(t, pt, ring[i-1], color=BLUE, fill_opacity=1,
                                  stroke_width=.6).set_shade_in_3d(True))
        return VGroup(floor, rise, arrow)

    tri = triangles(u, 3.7, at())
    def turn(group, alpha):
        bend = pulse(.47, 1)(alpha)
        v = unit(u + bend*np.array([-.12, .26, .10]))
        fresh = triangles(v, 3.7, at())
        for j, (a, b) in enumerate(((0, .22), (.23, .42), (.32, .49))):
            strength = window(a, b)(alpha)
            for obj in fresh[j].family_members_with_points():
                obj.set_fill(opacity=obj.get_fill_opacity()*strength)
                obj.set_stroke(opacity=obj.get_stroke_opacity()*strength)
        group.become(fresh)

    def show_card(group, alpha):
        group[0].set_fill(opacity=.96*window(0, .15)(alpha))
        for i, term in enumerate(group[1]):
            start = 0 if i < 3 else (.24 if i < 5 else .43)
            term.set_opacity(window(start, start+.17)(alpha))
            if i in (0, 2, 4):
                term.set_color(interpolate_color(ManimColor(BLUE), ManimColor(INK),
                               pulse(start+.12, start+.42)(alpha)))

    self.add(tri, card)
    self.cam(center=at(), phi=58, theta=-37, zoom=1, run_time=2.4, added=[
        UpdateFromAlphaFunc(tri, turn, rate_func=linear),
        UpdateFromAlphaFunc(card, show_card, rate_func=linear)])
    self.orbit(.085)
    self.wait(.8)
    self.stop_orbit()
    self.until(7.8)

    # 42. One ruler for the whole dissection.
    self.cam(center=at(), phi=0, theta=-90, zoom=1, run_time=.8,
             added=[FadeOut(tri), FadeOut(card, rate_func=window(0, .7))])
    caption("Area schematic. Joining both lengths builds two squares and two equal rectangles.")
    defs = VGroup(
        formula([r"U", r"=", r"\max(", r"|u_x|", r",", r"|u_z|/H", r")"],
                40, at(-3.1, 1.3), 5.9),
        formula([r"V", r"=", r"\max(", r"|u_y|", r",", r"|u_z|/H", r")"],
                40, at(3.1, 1.3), 5.9))
    pos = at(0, 1.35)
    expansion = formula([r"(U+V)^2", r"=", r"U^2", r"+", r"2UV", r"+", r"V^2"],
                        54, pos, 11.6)
    original = expansion.copy()
    centers = {i: original[i].get_center().copy() for i in (2, 4, 6)}
    M = centers[4]
    L = 3.25/(U+V)
    a, b = L*U, L*V
    B = at(-.5*(a+b), -1.05-.5*(a+b))
    joint = B + a*(RIGHT+UP)

    def box(corner, w, height, col, fill=0, stroke=2.6):
        return Rectangle(width=w, height=height, stroke_color=col, stroke_width=stroke,
                         fill_color=col, fill_opacity=fill).move_to(
                             corner+(w*RIGHT+height*UP)/2)

    def hatch(origin, w, height, side, spacing):
        # Clip lines of slope +1 to two disjoint rectangles in the complement.
        strokes = VGroup()
        for base, dx, dy in [(origin+side*RIGHT, w-side, height),
                             (origin+side*UP, side, height-side)]:
            if dx <= 0 or dy <= 0:
                continue
            for c in np.arange(-dy+spacing/2, dx, spacing):
                lo, hi = max(0, -c), min(dy, dx-c)
                if hi > lo:
                    start = base+(lo+c)*RIGHT+lo*UP
                    strokes.add(line(start, start+(hi-lo)*(RIGHT+UP), GRAY, 1.35)
                                .set_stroke(opacity=.52))
        return strokes

    corners = [box(B, a, a, CORAL, .09), box(joint, b, b, BLUE, .10)]
    guarantees = []
    for base, outer, inner, color in [(B, a, L*x, CORAL), (joint, b, L*y, BLUE)]:
        guarantees.append(VGroup(box(base, inner, inner, color, .36,
                                     0 if outer == inner else 2.7),
                                 hatch(base, outer, outer, inner, .14)))
    anchors = [B+a*UP, B+a*RIGHT]
    mixed = [box(anchors[0], a, b, GOLD), box(anchors[1], b, a, GOLD)]
    joins = VGroup(*[line(B+s*axis, B+t*axis, col, 4)
                     for axis in (RIGHT, UP)
                     for s, t, col in ((0, a, CORAL), (a, a+b, BLUE))])
    outer = box(B, a+b, a+b, GRAY, stroke=1.6)
    base_grid = VGroup(outer, joins, *corners)
    grid = VGroup(base_grid, *mixed)
    self.add(defs)
    self.play(*[Indicate(row[5], color=GOLD, scale_factor=1.12) for row in defs],
              Create(joins), run_time=max(.6, 9.4-self.now()-1e-6))
    self.play(*switch(defs, expansion, 0, .72),
              LaggedStart(Create(outer), *[FadeIn(m) for m in corners+mixed],
                          lag_ratio=.16), run_time=.8)
    self.remove(outer, joins, *corners, *mixed)
    self.add(grid)
    self.wait(.6)
    self.until(10.8)

    # 43. The inset and the main diagram never compete for the same space.
    bounds = formula([r"U^2", r"\ge", r"|u_x|^2", r",\qquad",
                      r"V^2", r"\ge", r"|u_y|^2"], 48, pos)
    def visibility(eq, cx, zoom):
        visible = [1-window(6.62, 7.07)(zoom*(abs(term.get_center()[0]-cx)+term.width/2))
                   for term in eq]
        # The equality can only be read with the complete right side.
        visible[0] = visible[1] = min(visible)
        for i in (3, 5):
            visible[i] = min(visible[i-1], visible[i], visible[i+1])
        return visible

    def focus(eq, idx, factor, reverse=False):
        # Fade out whole glyph groups as they approach a crop boundary.
        target = centers[idx]
        def shade(mob, alpha):
            t = 1-alpha if reverse else alpha
            zoom = 1+(factor-1)*t
            cx = (1-t)*self.S[0] + t*target[0]
            visible = visibility(mob, cx, zoom)
            rest = 1-.82*t
            if idx in (2, 6):
                # Leave the selected square in place as the inequality's left side.
                rest *= 1-window(.38, .78)(t)
            for i, part in enumerate(mob):
                part.set_opacity(1 if i == idx else rest*visible[i])
        return UpdateFromAlphaFunc(eq, shade, rate_func=smooth)

    for j, (idx, color, side) in enumerate(((2, CORAL, a), (6, BLUE, b))):
        caption(("The first square always contains the first horizontal step squared.",
                 "The second covers the other horizontal step. Where is the vertical one?")[j])
        term = expansion[idx]
        halo = light(term, color)
        # Align the actual dossier inequality to the square under the camera.
        start = 4*j
        bound = bounds[start:start+3].copy()
        bound.scale(term.height/bound[0].height)
        bound.shift(centers[idx]-bound[0].get_center())
        comparison = bound[1:]
        inset = VGroup(corners[j].copy(), guarantees[j].copy())
        inset.scale(.89/side).move_to(centers[idx]+1.00*DOWN)
        self.zoom_to(term, zoom=2, run_time=.9, added=[
            focus(expansion, idx, 2), FadeIn(halo),
            FadeIn(comparison, rate_func=window(.68, .96)),
            FadeOut(grid, rate_func=window(0, .28)),
            FadeIn(inset[0], rate_func=window(.4, .73)),
            FadeIn(inset[1], rate_func=window(.64, 1))])
        self.wait(.8)
        base_grid.add(guarantees[j])
        returning = [FadeOut(halo, rate_func=window(0, .19)),
                     FadeOut(comparison, rate_func=window(0, .19)),
                     FadeOut(inset[0], rate_func=window(0, .32)),
                     FadeOut(inset[1], rate_func=window(0, .32)),
                     FadeIn(grid, rate_func=window(.71, 1))]
        if j == 0:
            returning.append(focus(expansion, idx, 2, reverse=True))
        else:
            def show_bounds(mob, alpha):
                mob.move_to(pos + RIGHT*(centers[6]-pos)[0]*(1-smooth(alpha)))
                mob.set_opacity(window(.20, .32)(alpha)*(1-window(.79, .88)(alpha)))
            self.add(bounds)
            returning.extend([FadeOut(expansion, rate_func=window(0, .22)),
                              UpdateFromAlphaFunc(bounds, show_bounds, rate_func=linear)])
            expansion = original.copy()
            returning.append(FadeIn(expansion, rate_func=window(.87, 1)))
        self.pull_back(run_time=max(.7, (13.4 if j == 0 else 16)-self.now()-1e-6),
                       added=returning)
        self.remove(bounds)
    self.until(16.0)

    # 44. Transport each rectangle by a similarity at every frame.
    caption("Could these two rectangles account for the missing vertical step?")
    M = expansion[4].get_center().copy()
    # Measure the free band in screen coordinates. Reserve space for the
    # caption at every angle, including the diagonal of the turning rectangle.
    formula_bottom = min(original[i].get_bottom()[1] for i in (3, 4, 5))
    caption_top = self._cap[1].get_top()[1]
    floor_limit = caption_top + .38
    formula_gap = .18
    upper_limit = 3*(formula_bottom-M[1])-formula_gap
    close_scale = min(1.38/max(U, V), (upper_limit-floor_limit)/(3*V))
    w, ht, s = close_scale*U, close_scale*V, close_scale*h
    close_y = (upper_limit+floor_limit)/6
    close_centers = [M+d*RIGHT+close_y*UP for d in (-.90, .90)]
    close_origins = [c-(w*RIGHT+ht*UP)/2 for c in close_centers]
    source_centers = [r.get_center().copy() for r in mixed]
    outlines = [r.copy() for r in mixed]
    halo = light(expansion[4], GOLD)
    neighbors = [expansion[i] for i in (0, 1, 2, 3, 5, 6)]

    def carry(obj, j, outward):
        ref = obj.copy()
        p, q = source_centers[j], close_centers[j]
        anchor = p if outward else q
        def transport(mob, alpha):
            # Interpolate in camera coordinates, then map back to the floor.
            t = alpha if outward else 1-alpha
            zoom = 1+2*t
            camera_center = (1-t)*self.S+t*M
            angle = -j*PI*t/2
            factor = (1-t)*L+3*t*close_scale
            top = zoom*(formula_bottom-camera_center[1])-formula_gap
            bottom = floor_limit
            turning_height = U*math.cos(PI*t/2)+V*math.sin(PI*t/2)
            height = turning_height if j else V
            factor = min(factor, (top-bottom)/max(V, turning_height))
            center = (1-t)*(p-self.S)+3*t*(q-M)
            center += (.52 if j else -.52)*math.sin(PI*t)*RIGHT
            center[1] = np.clip(center[1], bottom+factor*height/2, top-factor*height/2)
            scale = factor/(zoom*(L if outward else close_scale))
            moved = ref.copy().scale(scale, about_point=anchor)
            moved.rotate(angle if outward else angle+j*PI/2, about_point=anchor)
            # At the ends the floor drawing itself determines the position.
            landing = window(0, .055)(t)
            destination = (1-landing)*p+landing*(camera_center+center/zoom)
            mob.become(moved.shift(destination-anchor))
        return UpdateFromAlphaFunc(obj, transport, rate_func=smooth)

    self.add(*outlines)
    self.zoom_to(expansion[4], zoom=3.0, run_time=3.6, added=[
        focus(expansion, 4, 3), FadeIn(halo),
        FadeOut(grid, rate_func=window(0, .18)),
        *[carry(r, j, True) for j, r in enumerate(outlines)]])
    for rect, origin in zip(outlines, close_origins):
        assert np.allclose(rect.get_corner(DL), origin)
        assert np.allclose([rect.width, rect.height], [w, ht])
        assert rect.get_top()[1] < formula_bottom
        assert 3*(rect.get_bottom()[1]-M[1]) >= floor_limit-1e-7
    self.wait(1.6)
    self.until(21.2)

    # 45. Lay a single length down four times without rescaling it.
    caption("Both measurements include the same vertical step divided by the tetrahedron’s height.")
    work = M+.34*UP
    shared = formula([r"U", r"\ge", r"|u_z|/H", r",\qquad",
                      r"V", r"\ge", r"|u_z|/H"], 33, work, 4.12)
    ruler = line(M-.5*s*RIGHT+.035*UP, M+.5*s*RIGHT+.035*UP, GOLD, 5)
    strips = [ruler.copy().set_stroke(width=8) for _ in range(4)]

    def transfer(strip, index):
        start = ruler.get_start().copy()
        end = close_origins[index//2]
        turn_angle = (index % 2)*PI/2

        def place(mob, alpha):
            origin = (1-alpha)*start + alpha*end
            angle = turn_angle*alpha
            direction = math.cos(angle)*RIGHT + math.sin(angle)*UP
            mob.put_start_and_end_on(origin, origin+s*direction)
            assert math.isclose(mob.get_length(), s, abs_tol=1e-8)

        return UpdateFromAlphaFunc(strip, place, rate_func=smooth)
    self.play(FadeOut(halo, rate_func=window(0, .24)), *[FadeOut(t, rate_func=window(0, .32)) for t in neighbors],
              *switch(expansion[4], shared, 0, .84),
              run_time=.8)
    self.remove(expansion)
    self.play(Create(ruler), run_time=.4)
    self.add(*strips)
    self.play(*[transfer(segment, i) for i, segment in enumerate(strips)],
              FadeOut(ruler, rate_func=window(.78, 1)), run_time=1.2)
    self.wait(1)
    self.until(24.6)

    # 46. The only filled areas are the products of the two side guarantees.
    caption("Nonnegative lengths let us multiply their bounds. Each rectangle contains this square.")
    product = formula([r"UV", r"\ge", r"\frac{|u_z|}{H}", r"\cdot",
                       r"\frac{|u_z|}{H}", r"=", r"\frac{|u_z|^2}{H^2}"],
                      32, work, 4.05)
    inner = [box(o, s, s, GOLD, .46, 3.5) for o in close_origins]
    excess = [hatch(o, w, ht, s, .085) for o in close_origins]
    edges = VGroup(*[line(close_origins[0]+s*axis, close_origins[0]+s*(RIGHT+UP),
                          GOLD, 3.5) for axis in (RIGHT, UP)])
    self.play(*switch(shared, product), Create(edges), run_time=.8)
    self.play(FadeIn(inner[0]), FadeIn(excess[0]),
              Indicate(product[2], color=GOLD, scale_factor=1.05),
              Indicate(product[4], color=GOLD, scale_factor=1.05), run_time=.8)
    self.remove(edges)
    # Only the boundary travels. The first square and its hatching stay put.
    destination = inner[1].get_center().copy()
    inner[1].set_fill(opacity=0).move_to(inner[0])
    self.add(inner[1])
    self.play(inner[1].animate.move_to(destination), FadeIn(excess[1]),
              FadeOut(VGroup(*strips)), run_time=.6)
    self.play(inner[1].animate.set_fill(opacity=.46), run_time=.4)
    self.wait(1)
    self.until(28.2)

    # 47. Restore the physical height on its own scale.
    def marker(center, scale):
        d = H*scale*UP/2
        cap = .095*RIGHT
        return VGroup(line(center-d, center+d, OLIVE, 4),
                      *[line(p-cap, p+cap, OLIVE, 4) for p in (center-d, center+d)])

    caption("The height squared is two. Together, these rectangles cover the missing vertical square.")
    recall = marker(M-1.89*RIGHT+(floor_limit/3+.41)*UP, .82/H)
    height_eq = formula([r"H^2", r"=", r"(\sqrt2)^2", r"=", two], 36, work, 3.8)
    height_eq[-1].set_color(OLIVE)
    vertical = formula([r"2UV", r"\ge", r"\frac{2|u_z|^2}{H^2}", r"=", r"|u_z|^2"],
                       35, work, 3.95)
    self.play(*switch(product, height_eq, 0, .48), Create(recall), run_time=.8)
    self.play(Indicate(recall, color=INK, scale_factor=1),
              Indicate(height_eq[0], color=INK, scale_factor=1.07), run_time=.8)
    self.play(*switch(height_eq, vertical), run_time=.4)
    self.play(Indicate(vertical[2][0], color=INK, scale_factor=1.22,
                       rate_func=pulse(0, .54)),
              Indicate(vertical[2][-2:], color=INK, scale_factor=1.14,
                       rate_func=pulse(.28, .82)),
              *[Indicate(sq, color=INK, scale_factor=1, rate_func=pulse(.45, 1))
                for sq in inner], run_time=1.2)
    self.wait(1.4)
    self.until(32.8)

    # 48. Restore the archived layout and reverse the similarity maps.
    caption("All three squared steps now fit inside the square of our combined length.")
    expansion = original.copy()
    # Keep the same three glyphs in view until they reach the cached position.
    working = vertical[0]
    remainder = VGroup(*vertical[1:])
    self.remove(vertical)
    self.add(working, remainder)
    inactive = (0, 1, 2, 3, 5, 6)
    neighbors = VGroup(*(expansion[i] for i in inactive)).set_opacity(0)
    blocks = [VGroup(outlines[j], inner[j], excess[j]) for j in range(2)]
    self.remove(*outlines, *inner, *excess)
    self.add(*blocks)
    def restore_terms(mob, alpha):
        t = 1-smooth(alpha)
        cx = self.S[0]+t*(M-self.S)[0]
        visible = visibility(expansion, cx, 1+2*t)
        for i, term in zip(inactive, mob):
            term.set_opacity(window(.19, .66)(alpha)*visible[i])

    # Flash overlays follow the filled squares, independent of the formula.
    flashes = [g[0].copy() for g in guarantees]+[block[1].copy() for block in blocks]
    def flash_region(i):
        def update(mob, alpha):
            if i >= 2:
                mob.become(blocks[i-2][1])
            a = (.81, .86, .91, .91)[i]
            mob.set_stroke(width=0).set_fill(INK, opacity=.55*pulse(a, a+.09)(alpha))
        return UpdateFromAlphaFunc(flashes[i], update, rate_func=linear)
    self.add(neighbors, *flashes)
    self.pull_back(run_time=2.2, added=[
        FadeOut(recall, rate_func=window(0, .18)),
        FadeOut(remainder, rate_func=window(0, .07)),
        ReplacementTransform(working, expansion[4], rate_func=window(.025, .19)),
        UpdateFromAlphaFunc(neighbors, restore_terms, rate_func=linear),
        *[carry(block, j, False) for j, block in enumerate(blocks)],
        FadeIn(base_grid, rate_func=window(.80, .89)),
        *[flash_region(i) for i in range(4)]])
    self.remove(neighbors, expansion[4], *flashes)
    self.add(expansion)
    completed = VGroup(base_grid, *blocks)
    self.remove(base_grid, *blocks)
    self.add(completed)
    self.wait(1.0)
    self.until(36.0)

    # 49. Compare the filled areas with the legs of the unfolded triangles.
    caption("Those three squares sum to one because our direction arrow has unit length.")
    small = triangles(u, 2.55, at(3.85, -.85), planar=True)
    complete = formula([r"(U+V)^2", r"\ge", r"|u_x|^2", r"+", r"|u_y|^2",
                        r"+", r"2|u_z|^2/H^2", r"=", one+r"."], 46, pos)
    self.play(*[Indicate(expansion[i], color=INK, scale_factor=1.08) for i in (2, 6)],
              *[Indicate(g[0], color=INK, scale_factor=1) for g in guarantees],
              run_time=.4)
    self.play(Indicate(expansion[4], color=INK, scale_factor=1.08),
              *[Indicate(block[1], color=INK, scale_factor=1) for block in blocks],
              run_time=.4)
    self.play(*switch(expansion, complete), FadeIn(small), run_time=.8)
    self.play(Indicate(complete[6], color=INK, scale_factor=1.06,
                       rate_func=pulse(0, .6)),
              Indicate(complete[8], color=INK, scale_factor=1.18,
                       rate_func=pulse(.42, 1)), run_time=.8)
    self.wait(1.2)
    self.until(39.6)

    # 50. Take the nonnegative root, then multiply by the positive height.
    caption("The lengths sum to at least one. Every direction obeys this area bound.")
    root = formula([r"U+V", r"\ge", zero, r",\qquad", r"(U+V)^2", r"\ge", one,
                    r"\quad\Longrightarrow\quad", r"U+V", r"\ge", one],
                   43, at(0, .85), 12.6)
    final = formula([r"A(u)", r"=", r"H", r"(U+V)", r"\ge", r"H"],
                    60, at(0, .45))
    k = 3.2
    start = at(-k*(U+V)/2, -.58)
    end = start+k*RIGHT
    split = start+k*U*RIGHT
    comparison = VGroup(line(start, split, CORAL, 7),
                        line(split, split+k*V*RIGHT, BLUE, 7),
                        line(start-.44*UP, end-.44*UP, INK, 4),
                        line(end-.60*UP, end+.18*UP, GRAY, 2),
                        line(start-.54*UP, start+.1*UP, GRAY, 2))
    reminder = marker(at(-2.65, -.8), .96/H)
    self.play(*switch(complete, root, 0, .54),
              FadeOut(completed, rate_func=window(0, .29)),
              Create(comparison, rate_func=window(.30, .95)),
              FadeIn(reminder, rate_func=window(.48, 1)), run_time=1.6)
    self.play(*switch(root, final, .24, .90), FadeOut(small),
              FadeOut(comparison, rate_func=window(.04, .44)),
              reminder.animate(rate_func=window(.50, 1)).move_to(at(0, -.85)),
              run_time=1.2)
    self.wait(1.4)
    self.until(43.8)


# ----------------------------------------------------------------------
# Act 6: Our first triangle reaches the limit (35 s)
# ----------------------------------------------------------------------
def act_06(self):
    # OpenAI, "Finite angular cylinder covers below the half-area bound"
    # (September 27, 2026), definition (1.4) and Section 2, Lemma 2.1.
    # openai/math revision 0364b3e06d1c3b91010358658966a9ae79491f15.
    # The model stays in the coordinates of (1.4) throughout.
    norm = np.linalg.norm
    ex, ey, ez = np.eye(3)
    H = math.sqrt(2)
    vertices = np.array([ex, -ex, ey + H*ez, -ey + H*ez])
    C = vertices.mean(axis=0)
    bottom, top = vertices[:2].mean(axis=0), vertices[2:].mean(axis=0)
    d = 3
    pivot = C + d*ex/2
    scale = 1.12
    colors = [CORAL, GOLD, BLUE, OLIVE]
    faces = [[0, 2, 3], [1, 3, 2], [2, 0, 1], [3, 1, 0]]
    edges = list(itertools.combinations(range(len(vertices)), 2))
    lengths = [norm(vertices[i]-vertices[j]) for i, j in edges]
    normals = []
    for ids in faces:
        a, b, c = vertices[ids]
        N = np.cross(b-a, c-a)/2
        if N @ (C-a) > 0:
            N = -N
        altitude = norm(c-(a+b)/2)
        assert np.isclose(norm(N), norm(b-a)*altitude/2)
        assert np.all(vertices @ N <= N @ a + np.finfo(float).eps*8)
        normals.append(N)
    assert np.allclose(lengths, lengths[0]) and np.allclose(sum(normals), 0)

    def unit(v):
        return v/norm(v)

    def world(p):
        return self.at(*(scale*(p-pivot)))

    def project(u):
        return vertices + (d-(vertices-C) @ u)[:, None]*u

    def hull(points, h, v):
        # Andrew's monotone chain in receiver coordinates, with duplicate
        # landings removed. Keep even the narrowest positive-area face.
        coords = {(p @ h, p @ v): p for p in points}
        pairs = sorted(coords)

        def chain(seq):
            out = []
            for p in seq:
                while len(out) >= 2:
                    a, b = out[-2:]
                    if (b[0]-a[0])*(p[1]-a[1]) > (p[0]-a[0])*(b[1]-a[1]):
                        break
                    out.pop()
                out.append(p)
            return out

        loop = chain(pairs)[:-1] + chain(reversed(pairs))[:-1]
        return [coords[k] for k in loop]

    def step(t, a, b):
        x = min(1, max(0, (t-a)/(b-a)))
        return x*x*(3-2*x)

    def opacity_control(mob):
        styles = [(m, m.get_fill_opacity(), m.get_stroke_opacity())
                  for m in mob.family_members_with_points()]

        def apply(k):
            for m, fill, stroke in styles:
                m.set_fill(opacity=k*fill).set_stroke(opacity=k*stroke)
        return apply

    def path(color, width, opacity=1, fill=0):
        return VMobject(stroke_color=color, stroke_width=width,
                        stroke_opacity=opacity, fill_color=color, fill_opacity=fill)

    def draw(mob, pts, close=False):
        mob.set_points_as_corners([*pts, pts[0]] if close else pts)
        return mob

    def halo(mob, color):
        return glow(mob, color, widths=((7, 0.20), (14, 0.08)))

    # Fixed overlays use local screen coordinates. Switch captions on a
    # frame boundary so two sentences never occupy the same baseline.
    caption_6 = None

    def caption(sentence):
        nonlocal caption_6
        if caption_6 is not None:
            self.remove(caption_6)
        words = Text(sentence, font="Liberation Serif", font_size=30, slant=ITALIC, color=INK)
        if words.width > 13.1:
            words = Text(sentence, font="Liberation Serif", font_size=28, slant=ITALIC, color=INK)
        if words.width > 13.1:
            # Tighten tracking only on the long closing sentence. Pango
            # spacing leaves the shape and size of every glyph intact.
            words = MarkupText(f'<span letter_spacing="-290">{sentence}</span>',
                               font="Liberation Serif", font_size=28, slant=ITALIC, color=INK)
        backing = Rectangle(width=words.width+0.32, height=words.height+0.22,
                            stroke_width=0, fill_color=BG, fill_opacity=0.95)
        line = VGroup(backing, words).move_to(3.27*DOWN)
        caption_6 = self.fixed(line.set_z_index(30))
        self.add(caption_6)
        return caption_6

    def formula(parts, size, colors_by_part):
        m = MathTex(*parts, font_size=size, color=INK)
        for index, color in colors_by_part.items():
            m[index].set_color(color)
        return m

    def card(body, accents=()):
        if body.width > 12.45:
            body.scale_to_fit_width(12.45)
        body.move_to(3.12*UP)
        plate_6 = RoundedRectangle(
            width=body.width+0.64, height=body.height+0.32, corner_radius=0.12,
            fill_color=BG, fill_opacity=0.96, stroke_color=GRAY,
            stroke_width=1, stroke_opacity=0.25).move_to(body)
        lights = VGroup(*(halo(body[i], color) for i, color in accents))
        group = self.fixed(VGroup(plate_6, lights, body).set_z_index(20))
        gain = opacity_control(group)
        gain(0)
        self.add(group)
        return group, gain

    def plate_motion(old, new):
        # The outgoing plate stays behind both sets of glyphs. Exchange
        # plates only after its dimensions agree with the incoming one.
        plate, other = old[0], new[0]
        w, h = plate.width, plate.height
        target_w, target_h = other.width, other.height

        def resize(k, lift=0):
            other.set_opacity(0)
            plate.set_fill(opacity=0.96).set_stroke(opacity=0.25)
            plate.stretch_to_fit_width(w+(target_w-w)*k)
            plate.stretch_to_fit_height(h+(target_h-h)*k+lift)
        return resize

    def digit_motion(source, destination, start, end, bend=0):
        # The two glyphs show the same digit. Move the destination from
        # its source in screen coordinates without morphing a fixed object.
        a, b = source.get_center(), destination.get_center()
        h0, h1 = source.height, destination.height
        c0, c1 = source.get_color(), destination.get_color()

        def move(t):
            k = step(t, start, end)
            source.set_opacity(0)
            destination.set_opacity(1).set_color(interpolate_color(c0, c1, k))
            destination.scale_to_fit_height(h0+(h1-h0)*k)
            # Drop the shared zero below the other digit before crossing.
            phase = math.sqrt(k) if bend < 0 else k
            destination.move_to(a+(b-a)*k+4*phase*(1-phase)*bend*UP)
        return move

    def sweep(seconds, phi, theta, mob, update, rate=linear):
        def frame(_, alpha):
            update(seconds*alpha)
        self.cam(center=self.at(), phi=phi, theta=theta, zoom=1,
                 run_time=seconds, rate_func=rate,
                 added=[UpdateFromAlphaFunc(mob, frame)])

    # 51. The standard headline helper has a shorter entrance.
    headline_6 = self.fixed(Text("Our first triangle\nreaches the limit.",
                                 weight=BOLD, font_size=76, line_spacing=0.9, color=INK))
    self.play(FadeIn(headline_6), run_time=0.8)
    self.wait(1.6)
    self.play(FadeOut(headline_6), run_time=0.8)
    self.until(5.2)

    # 52. An independent reconstruction of the opening experiment.
    intro = caption("Return the rays to the lower edge and watch its endpoints meet again.")
    skin = VGroup()
    for ids, color in zip(faces, colors):
        surface = Polygon(*(world(p) for p in vertices[ids]),
                          color=color, fill_opacity=0.30, stroke_width=1.3)
        surface.set_shade_in_3d(True)
        skin.add(surface)
    frame = VGroup(*(Line(world(vertices[i]), world(vertices[j]), color=INK,
                          stroke_width=2.25) for i, j in edges))
    corners = VGroup(*(Dot3D(world(p), radius=0.049, resolution=(6, 4), color=INK)
                       for p in vertices))
    center_dot = Dot3D(world(C), radius=0.048, resolution=(6, 4), color=GOLD)
    marker = VGroup(Line(world(bottom), world(top), color=OLIVE, stroke_width=4))
    cap = 0.085*ey
    for p in [bottom, top]:
        marker.add(Line(world(p-cap), world(p+cap), color=OLIVE, stroke_width=3))
    solid_6 = VGroup(skin, frame, corners, marker, center_dot)

    rays = VGroup(*(path(BLUE, 1.75, 0.78) for p in vertices))
    receiver = path(GRAY, 1.35, 0.68, 0.10).set_fill(BLUE)
    mesh = VGroup(*(path(BLUE, 0.85, 0.23) for i in range(10)))
    silhouette = path(GOLD, 2.8, 1, 0.19)
    patches = VGroup(*(path(c, 1.6) for c in colors))
    points = VGroup(*(path(BG, 1, 1, 1).set_fill(INK) for p in vertices))
    for bead in points[:2]:
        bead.set_fill(GOLD)
    rings = VGroup(*(path(GOLD, 2.2, 0.88) for _ in range(2)))
    steps = VGroup(*(path(c, 2.3) for c in (GOLD, BLUE, OLIVE)))
    shaft = path(BLUE, 3.4)
    head = path(BLUE, 1, 1, 1)
    direction_arrow = VGroup(steps, shaft, head)
    projection_6 = VGroup(rays, receiver, mesh, silhouette, patches, rings, points, direction_arrow)
    experiment = VGroup(solid_6, projection_6)
    angles = np.linspace(0, TAU, 25)
    extent = max(norm(p-C) for p in vertices)
    ru, rv = extent+0.22, extent+0.04

    def redraw(u, highlight=1):
        R = C+d*u
        side = unit(np.cross(ez, u))
        vertical = np.cross(u, side)
        q = project(u)

        def plane(s, t):
            return world(R+s*side+t*vertical)

        draw(receiver, [plane(i*ru, j*rv) for i, j in
                        [(-1, -1), (1, -1), (1, 1), (-1, 1)]], True)
        for i, k in enumerate(range(-2, 3)):
            draw(mesh[i], [plane(k/2, -rv), plane(k/2, rv)])
            draw(mesh[5+i], [plane(-ru, k/2), plane(ru, k/2)])
        # Emphasis is centered on the true projected points. Contract the
        # rings as the separation decreases, then draw one common marker.
        circle = [math.cos(a)*side+math.sin(a)*vertical for a in angles]
        gap = norm(q[0]-q[1])
        for i, (p, r, line, bead) in enumerate(zip(vertices, q, rays, points)):
            draw(line, [world(p), world(r)])
            radius = 0.078
            if i < 2:
                radius += 0.030*highlight
                outer = radius+0.064*min(1, gap/0.4)
                draw(rings[i], [world(r+outer*v) for v in circle])
                rings[i].set_stroke(opacity=0.9*highlight*min(1, gap/0.25))
                bead.set_stroke(width=1+highlight)
                if i == 1 and gap == 0:
                    bead.set_opacity(0)
            draw(bead, [world(r+radius*v) for v in circle])
        draw(silhouette, [world(p) for p in hull(q, side, vertical)], True)
        for i, (ids, N, patch) in enumerate(zip(faces, normals, patches)):
            tri = q[ids]
            if N @ u == 0:
                a, b = max(itertools.combinations(tri, 2), key=lambda pair: norm(pair[1]-pair[0]))
                draw(patch, [world(a), world(b)])
                patch.set_fill(opacity=0).set_stroke(width=4, opacity=1)
            else:
                draw(patch, [world(p) for p in tri], True)
                patch.set_fill(opacity=0.22 if N @ u > 0 else 0)
                patch.set_stroke(opacity=0.53 if N @ u > 0 else 0)
        # Put the unit arrow above the lower edge, in a parallel plane.
        tail = top + 1.17*ez + 0.56*ex
        cursor = tail
        for axis, component, line in zip((ex, ey, ez), u, steps):
            end = cursor+component*axis
            draw(line, [world(cursor), world(end)])
            line.set_stroke(opacity=int(component != 0))
            cursor = end
        tip = tail+u
        draw(shaft, [world(tail), world(tip-0.13*u)])
        draw(head, [world(tip), world(tip-0.19*u+0.082*vertical),
                    world(tip-0.19*u-0.082*vertical)], True)

    initial = unit(3*ex+ey+ez)
    redraw(initial)
    self.remove(intro)
    self.cam(center=self.at(), phi=60, theta=-32, zoom=1, run_time=1.2,
             added=[FadeIn(intro), self.deck.animate.set_stroke(opacity=0.14),
                    LaggedStart(FadeIn(solid_6), FadeIn(projection_6),
                                               lag_ratio=0.18)])
    self.add(experiment)
    direction = unit(vertices[0]-vertices[1])
    x, y, z = abs(direction)
    U, V = max(x, z/H), max(y, z/H)
    area = H*(U+V)
    assert np.isclose(area, sum(abs(n @ direction) for n in normals)/2)

    def integer(value):
        assert value == round(value)
        return str(round(value))

    vector = "(" + ",".join(integer(c) for c in direction) + ")"
    equality_direction = formula([r"u", r"=", vector], 49, {0: BLUE})
    for i in (1, 3, 5):
        equality_direction[2][i].set_color(BLUE)
    first, show_first = card(equality_direction)

    def align(t):
        k = step(t, 0, 2.2)
        redraw(unit((1-k)*initial+k*direction), 1-step(t, 2.2, 2.77))
        show_first(step(t, 2.2, 2.58))

    sweep(3.4, 62, -55, experiment, align)
    self.until(9.8)

    # 53. Each colored face is projected individually. At exact alignment
    # the two line images remain strokes and neither contributes any area.
    caption("One horizontal step remains. The other horizontal step and the vertical step vanish.")
    equality_maxima = formula([
        r"U", r"=", rf"\max({integer(x)},{integer(z/H)})", r"=", integer(U),
        r",\qquad", r"V", r"=", rf"\max({integer(y)},{integer(z/H)})", r"=", integer(V)
    ], 43, {0: CORAL, 4: CORAL, 6: BLUE, 10: BLUE})
    for i in (2, 8):
        equality_maxima[i][:3].set_color(GOLD)
        equality_maxima[i][4].set_color(BLUE)
        equality_maxima[i][6].set_color(GOLD)
    second, show_second = card(equality_maxima)
    expand_plate = plate_motion(first, second)
    # The vertical component branches into both maxima. Its left copy
    # passes below the horizontal zero while the latter goes to V.
    coords = equality_direction[2]
    entries = (
        digit_motion(coords[1], equality_maxima[2][4], 0.18, 1.00),
        digit_motion(coords[5], equality_maxima[2][6], 0.18, 1.00, -0.45),
        digit_motion(coords[3], equality_maxima[8][4], 0.18, 1.45, 0.12),
        digit_motion(coords[5], equality_maxima[8][6], 0.18, 1.45),
    )
    source_fills = opacity_control(skin)

    def compare(t):
        show_first(1-step(t, 0, 0.20))
        show_second(1)
        expand_plate(step(t, 0, 0.68), 0.64*step(t, 0, 0.34)*(1-step(t, 0.66, 1.10)))
        equality_maxima[:3].set_opacity(step(t, 0.91, 1.20))
        equality_maxima[3:5].set_opacity(step(t, 1.21, 1.52))
        equality_maxima[5:9].set_opacity(step(t, 1.39, 1.71))
        equality_maxima[9:].set_opacity(step(t, 1.73, 2.05))
        for move in entries:
            move(t)
        coral = step(t, 0, 0.62)*(1-step(t, 1.14, 1.67))
        gold = step(t, 1.45, 2.05)*(1-step(t, 2.46, 2.8))
        source_fills(1-0.52*step(t, 0, 2.8))
        for i, k in enumerate((coral, gold)):
            skin[i].set_fill(opacity=0.14+0.44*k)
            patches[i].set_fill(opacity=0.57*k).set_stroke(opacity=k, width=3)
        for i in (2, 3):
            patches[i].set_stroke(width=4+2*gold)

    sweep(3.8, 62, -36, experiment, compare)
    self.remove(first)
    show_second(1)
    self.until(13.6)

    # 54. Trace the two coincident paths, then leave just one filled hull.
    caption("The two measurements are one and zero. Their sum reaches the proven limit.")
    equality_area_prediction = formula(
        [r"A(u)", r"=", r"H", r"(", integer(U), r"+", integer(V), r")", r"=", r"H"],
        49, {0: GOLD, 2: OLIVE, 4: CORAL, 6: BLUE, 9: OLIVE})
    equality_area_prediction[0][2].set_color(BLUE)
    third, show_third = card(equality_area_prediction, [(4, CORAL), (6, BLUE), (9, OLIVE)])
    contract_plate = plate_motion(second, third)
    summands = (
        digit_motion(equality_maxima[4][0], equality_area_prediction[4][0], 0.21, 1.03),
        digit_motion(equality_maxima[10][0], equality_area_prediction[6][0], 0.21, 1.03),
    )
    outlines = [m.copy() for m in patches[:2]]
    # Occlude the faint source exactly inside the computed silhouette.
    # The measuring copy travels in front of this receiver layer.
    backing = silhouette.copy().set_stroke(width=0).set_fill(BG, opacity=0)
    projection_6.add_to_back(backing)
    source_fade = opacity_control(VGroup(skin, frame, rays, center_dot))
    corner_fade = opacity_control(corners)
    arrow_fade = opacity_control(direction_arrow)
    marker_fade = opacity_control(marker)

    def prediction(t):
        show_second(1-step(t, 0, 0.23))
        show_third(1)
        contract_plate(step(t, 0.23, 1.13))
        equality_area_prediction[:8].set_opacity(step(t, 0.98, 1.32))
        equality_area_prediction[8:].set_opacity(step(t, 1.46, 1.80))
        for move in summands:
            move(t)
        third[1].set_opacity(0)
        for j, light in enumerate(third[1]):
            gain = step(t, 1.05, 1.48) if j < 2 else step(t, 1.78, 2.55)
            for layer, alpha in zip(light, (0.20, 0.08)):
                layer.set_stroke(opacity=gain*alpha)
        for i, start in enumerate((0, 1.04)):
            k = step(t, start, start+0.87)
            fade = 1-step(t, start+0.90, start+1.54)
            patches[i].pointwise_become_partial(outlines[i], 0, k)
            patches[i].set_stroke(width=5, opacity=fade)
            patches[i].set_fill(opacity=0.40*fade if k == 1 else 0)
        silhouette.set_fill(opacity=0.19+0.18*step(t, 1.92, 2.6))
        # Keep the physical height anchored to a faint wireframe until
        # the measurement travels. Leave the receiver at full contrast.
        backing.set_fill(opacity=step(t, 0, 1.04))
        source_fade(1-0.79*step(t, 0, 1.04))
        corner_fade(1-0.95*step(t, 0, 1.04))
        marker_fade(1-0.45*step(t, 0, 1.04))
        arrow_fade(1-step(t, 0, 1.04))

    sweep(3.8, 61, -17, experiment, prediction)
    self.remove(second)
    show_third(1)
    self.until(17.4)

    # 55. The quantity measured here is intrinsic to the receiver.
    caption("The full upper edge survives. The perpendicular height is the original separation.")
    L, L2, B, A = project(direction)
    M = (A+B)/2
    base = norm(B-A)
    height = norm(M-L)
    half = Fraction(1, 2)
    assert np.array_equal(L, L2) and (B-A) @ (M-L) == 0
    assert np.isclose(float(half)*base*height, area) and np.isclose(area, H)
    assert np.isclose(height, H)
    along, up = unit(B-A), unit(M-L)
    parts = [rf"\frac{{{half.numerator}}}{{{half.denominator}}}",
             rf"\cdot {integer(base)}", r"\cdot H", r"=", r"H"]

    def triangle_equation(size):
        eq = formula(parts, size, {0: GOLD, 4: OLIVE})
        eq[2][-1].set_color(OLIVE)
        return eq

    equality_triangle_recheck = triangle_equation(49)
    fourth, show_fourth = card(equality_triangle_recheck)
    triangle = path(GOLD, 3.2, 1, 0.25)
    base_line = path(INK, 3.4)
    altitude = path(OLIVE, 4.2)
    caps = VGroup(*(path(OLIVE, 3) for _ in range(2)))
    square = path(GRAY, 1.8)
    dots = VGroup(*(path(BG, 1.1, 1, 1).set_fill(c)
                    for c in (INK, INK, GOLD, OLIVE)))
    extensions = VGroup(*(path(GRAY, 1.1, 0.55) for _ in range(3)))
    guides = VGroup(extensions, base_line, altitude, caps, square, dots)
    triangle_measure_6 = VGroup(triangle, guides)
    plate_control = opacity_control(VGroup(receiver, mesh))
    rest_control = opacity_control(VGroup(solid_6, rays, direction_arrow))
    landing_control = opacity_control(VGroup(patches, silhouette))
    points_control = opacity_control(points)

    def measured(mapping, travel=1, traced=1, radius=0.047):
        # The foot and midpoint of the base have distinct point markers.
        draw(triangle, [mapping(p) for p in (L, B, A)], True)
        draw(base_line, [mapping(A), mapping(A+traced*(B-A))])
        ends = (bottom+travel*(L-bottom), top+travel*(M-top))
        draw(altitude, [mapping(p) for p in ends])
        for p, line in zip(ends, caps):
            draw(line, [mapping(p-cap), mapping(p+cap)])
        mark = base/14
        draw(square, [mapping(M+mark*p) for p in (along, along-up, -up)])
        for p, dot in zip((A, B, L, M), dots):
            draw(dot, [mapping(p+radius*(math.cos(a)*along+math.sin(a)*up)) for a in angles])
        for line, p, v in zip(extensions, (A, B, M), (-along, along, up)):
            draw(line, [mapping(p), mapping(p+mark*v)])

    # Opacity controls capture only populated paths. Seed the receiver at
    # its current pose, including the existing corner radii, before fading.
    measured(world, travel=0, traced=0, radius=0.078)
    guide_control = opacity_control(guides)
    triangle_control = opacity_control(triangle)
    guide_control(0)
    triangle_control(0)
    self.add(triangle_measure_6)
    previous_angle = 0
    rig = VGroup(experiment, triangle_measure_6)

    def face_on(t):
        nonlocal previous_angle
        angle = -30*DEGREES*step(t, 0, 3.2)
        experiment.rotate(angle-previous_angle, axis=ey, about_point=self.at())
        previous_angle = angle
        rot = rotation_matrix(angle, ey)
        measured(lambda p: self.at(*(scale*(rot @ (p-pivot)))),
                 step(t, 0.38, 2.60), step(t, 0, 1.47),
                 0.078-(0.078-0.047)*step(t, 0.38, 1.05))
        handoff = step(t, 0, 0.38)
        points_control(1-handoff)
        guide_control(handoff)
        square.set_stroke(opacity=step(t, 2.45, 3.1))
        triangle_control(step(t, 1.75, 3.2))
        landing_control(1-step(t, 1.75, 3.2))
        rest_control(1-step(t, 0.38, 2.60))
        backing.set_fill(opacity=1-step(t, 2.60, 3.20))
        plate_control(1-0.4*step(t, 2, 3.2))
        show_third(1-step(t, 0.78, 1.12))
        show_fourth(step(t, 1.12, 1.70))

    sweep(4.4, 60, 0, rig, face_on)
    self.remove(third)
    self.until(21.8)

    # 56. Transport the receiver basis with the camera. The drawing never
    # shears, even as the normal moves from the tilted axis to the vertical.
    caption("The measured triangle reaches the bound that every direction must obey.")
    floor_scale = 1.65

    def carry(t):
        a = t/1.4
        phi, theta = (1-a)*60*DEGREES, -a*90*DEGREES
        n = np.array([math.sin(phi)*math.cos(theta),
                      math.sin(phi)*math.sin(theta), math.cos(phi)])
        h = np.array([-math.sin(theta), math.cos(theta), 0])
        v = np.cross(n, h)
        size = (1-a)*scale + a*floor_scale
        center = (1-a)*scale*d*n/2 + a*1.25*v

        def transport(p):
            horizontal = (p-L) @ along
            vertical = (p-L) @ up - height/2
            return self.at(*(center + size*(horizontal*h + vertical*v)))

        measured(transport)
        self.deck.set_stroke(opacity=0.14+0.21*step(a, 0.68, 1))
        plate_control(0.6*(1-step(a, 0, 0.27)))
        show_fourth(1-step(a, 0, 0.32))

    sweep(1.4, 0, -90, rig, carry, smooth)
    self.remove(rig, fourth)
    orthographic_triangle_6 = triangle_measure_6
    self.add(orthographic_triangle_6)
    equation_position = self.at(0, -0.75)
    universal_bound_6 = formula([r"A(u)", r"=", r"H", r"(U+V)", r"\ge", r"H"],
                                52, {0: GOLD, 2: OLIVE, 5: OLIVE}).move_to(equation_position)
    universal_bound_6[0][2].set_color(BLUE)
    universal_bound_6[3][1].set_color(CORAL)
    universal_bound_6[3][3].set_color(BLUE)
    triangle_recheck_floor_6 = triangle_equation(52).move_to(equation_position)
    self.play(FadeIn(universal_bound_6), run_time=0.2)
    self.wait(0.6)
    # Match only the rightmost H. The other terms have no glyph-wise
    # correspondence, so clear the old ones before revealing the new ones.
    old_terms, bound_h = universal_bound_6[:-1], universal_bound_6[-1]
    new_terms, measured_h = triangle_recheck_floor_6[:-1], triangle_recheck_floor_6[-1]
    self.remove(universal_bound_6)
    self.add(old_terms, bound_h)
    self.play(
        FadeOut(old_terms, rate_func=squish_rate_func(smooth, 0, 0.43)),
        Transform(bound_h, measured_h, rate_func=squish_rate_func(smooth, 0.22, 0.95)),
        FadeIn(new_terms, rate_func=squish_rate_func(smooth, 0.48, 1)),
        run_time=0.4)
    self.remove(bound_h, new_terms)
    self.add(triangle_recheck_floor_6)
    self.wait(0.6)
    self.play(FadeOut(triangle_recheck_floor_6), run_time=0.2)
    self.wait(1.2)
    self.until(26.4)

    # 57. Align the color of the directly measured height with the answer.
    caption("The minimum shadow area is exactly the square root of two square units.")
    minimum = formula([r"A_{\min}(K)", r"=", r"H"], 68,
                      {0: GOLD, 2: OLIVE}).move_to(equation_position)
    self.play(FadeIn(minimum), run_time=0.8)
    border_light = halo(triangle, GOLD)
    height_light = halo(altitude, OLIVE)
    result_light = halo(minimum[2], OLIVE)
    self.remove(orthographic_triangle_6)
    self.add(triangle, guides)
    for layer in (border_light, height_light, result_light):
        layer.set_z_index(-1)
    self.play(LaggedStart(FadeIn(border_light), FadeIn(height_light), FadeIn(result_light),
                          lag_ratio=0.33), run_time=1.4)
    self.wait(1.6)
    self.until(30.2)

    # 58. Leave the equality example in view and limit the scope explicitly.
    caption("Every orthogonal view of this edge-two tetrahedron obeys the bound.")
    self.play(FadeOut(minimum), FadeOut(result_light), run_time=0.4)
    self.wait(1.6)
    caption("This alignment achieves the minimum. Other minimizing directions remain unclassified here.")
    self.remove(guides, height_light, border_light)
    self.wait(1.6)
    self.until(33.8)


class TheSmallestShadowJourney(AstraKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06}
