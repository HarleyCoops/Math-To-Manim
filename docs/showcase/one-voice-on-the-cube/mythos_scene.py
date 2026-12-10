"""OneVoiceOnTheCubeJourney: a Mythos film in 7 acts, 236 s.

Prompt: Use the Fable pipeline. We are going to try a new release: https://github.com/HarleyCoops/symmetric-

Written act by act by the Mythos chain (mythos.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'OneVoiceOnTheCubeJourney', 'palette': {'background': '#0c0c0b', 'text': '#faf9f5', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'Which function survives noise best?', 'seconds': 34.0}, {'n': 2, 'title': 'One function listens to a single coordinate.', 'seconds': 28.0}, {'n': 3, 'title': 'A score for what survives, with a dial called q.', 'seconds': 28.0}, {'n': 4, 'title': 'One family of tests. The inequality flips in the middle.', 'seconds': 24.0}, {'n': 5, 'title': 'Inside one small letter there is a landscape.', 'seconds': 45.0}, {'n': 6, 'title': 'The last endpoint is cut into 37 slabs.', 'seconds': 40.0}, {'n': 7, 'title': 'What you must trust is one short page.', 'seconds': 37.0}]}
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
import itertools
from fractions import Fraction
import random


# ----------------------------------------------------------------------
# Act 1: Which function survives noise best? (34 s)
# ----------------------------------------------------------------------
def act_01(self):
    # ------------------------------------------------------------ math_core
    N = 3
    CORNERS = list(itertools.product([1, -1], repeat=N))

    def expect(vals):
        return sum(vals) / 2 ** N

    def noise_kernel(rho, x, y):
        w = 1
        for i in range(N):
            w = w * ((1 + rho) / 2 if x[i] == y[i] else (1 - rho) / 2)
        return w

    def noise_op(rho, f, x):
        return sum(noise_kernel(rho, x, y) * f(y) for y in CORNERS)

    def dictator(x):
        return x[0]

    def majority(x):
        return 1 if sum(x) > 0 else -1

    RHO_DEMO = Fraction(3, 5)
    X0 = (1, 1, 1)

    # asserts (run before drawing)
    assert sum(majority(x) for x in CORNERS) == 0
    assert expect([majority(x) for x in CORNERS]) == 0
    assert all(majority(x) in (1, -1) for x in CORNERS)
    for i in range(N):
        assert any(majority(x) != x[i] for x in CORNERS)
        assert any(majority(x) != -x[i] for x in CORNERS)
    for x in CORNERS:
        assert sum(noise_kernel(RHO_DEMO, x, y) for y in CORNERS) == 1
        assert noise_op(RHO_DEMO, dictator, x) == RHO_DEMO * dictator(x)
        assert noise_op(Fraction(1), majority, x) == majority(x)
        assert noise_op(Fraction(0), majority, x) == 0
    r = RHO_DEMO
    assert noise_op(r, majority, (1, 1, 1)) == (3 * r - r ** 3) / 2
    assert noise_op(r, majority, (1, 1, -1)) == (r + r ** 3) / 2
    WEIGHTS = {y: noise_kernel(RHO_DEMO, X0, y) for y in CORNERS}
    assert sum(WEIGHTS.values()) == 1
    stay, flip = (1 + r) / 2, (1 - r) / 2
    for y in CORNERS:
        d = sum(1 for i in range(N) if y[i] != X0[i])
        assert WEIGHTS[y] == stay ** (N - d) * flip ** d
    W_MAX = max(WEIGHTS.values())

    # ------------------------------------------------------------ helpers
    def early(a=0.0, b=0.3):
        return squish_rate_func(smooth, a, b)

    def cap_anims(text, frac=0.3):
        """The kit caption, as animations to play inside a camera move."""
        anims = self._caption_out()
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        if words.width > 13.0:
            words.scale_to_fit_width(13.0)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        group = VGroup(plate, words)
        group.to_edge(DOWN, buff=0.35)
        new = self.fixed(group)
        self._cap = new
        rf = early(0.0, frac)
        out = [FadeIn(new, rate_func=rf)]
        for a in anims:
            a.rate_func = rf
            out.append(a)
        return out

    # ------------------------------------------------------------ objects
    HALF = 1.2
    C0 = self.at(0, 1.3, 1.5)

    def P(x):
        return C0 + HALF * np.array(x, dtype=float)

    edges = VGroup()
    for a, b in itertools.combinations(CORNERS, 2):
        if sum(1 for i in range(N) if a[i] != b[i]) == 1:
            edges.add(Line(P(a), P(b), color=GRAY, stroke_width=2))
    assert len(edges) == 12
    edges.set_shade_in_3d(True)

    base = {x: (1.0 if majority(x) == 1 else 0.25) for x in CORNERS}
    spheres = {}
    for x in CORNERS:
        s = Dot3D(P(x), radius=0.17, color=CORAL, resolution=(8, 8))
        s.set_stroke(width=0)
        s.set_fill(CORAL, opacity=base[x])
        s.cur = 1.0
        spheres[x] = s
    bright = [spheres[x] for x in CORNERS if majority(x) == 1]
    faint = [spheres[x] for x in CORNERS if majority(x) == -1]
    assert len(bright) == 4 and len(faint) == 4

    labels = VGroup()
    for x in CORNERS:
        txt = "(" + ",".join("+" if v == 1 else "−" for v in x) + ")"
        lab = Text(txt, font_size=18, color=GRAY)
        lab.move_to(C0 + (HALF + 0.5) * np.array(x, dtype=float))
        labels.add(lab)

    # ============================================================ 1.1 HEADLINE
    head = VGroup(Text("Which function survives", font_size=68, color=INK, weight=BOLD),
                  Text("noise best?", font_size=68, color=INK, weight=BOLD))
    head.arrange(DOWN, buff=0.35)
    head.move_to(ORIGIN)
    head = self.fixed(head)
    if head.width > 12.6:
        head.scale_to_fit_width(12.6)
    self.play(Write(head), run_time=1.0)
    self.wait(1.4)
    self.play(FadeOut(head), run_time=0.8)
    self.remove(head)
    self.until(5.2)

    # ============================================================ 1.2 TILT_3D
    tag = Tex(r"$N=3$ here; the theorem is for every $N\ge 0$", font_size=30, color=GRAY)
    tag.to_corner(UR, buff=0.35)
    tag = self.fixed(tag)
    self.add_fixed_orientation_mobjects(*labels)
    self.remove(*labels)
    self.cam(center=self.at(0, 0.8, 1.2), phi=62, theta=-55, zoom=1.0, run_time=2.2, added=[
        *cap_anims("A vote of +1 or −1 at every corner of the cube."),
        FadeIn(tag, rate_func=early(0.1, 0.4)),
        Create(edges),
        LaggedStart(*[FadeIn(spheres[x], scale=0.4) for x in CORNERS], lag_ratio=0.1),
        *[FadeIn(lab, rate_func=early(0.55, 0.8)) for lab in labels],
    ])
    self.orbit(0.08)
    self.wait(0.5)
    self.play(*[FadeOut(lab) for lab in labels], run_time=0.4)
    self.remove(*labels)
    self.until(8.4)
    self.play(FadeOut(tag), run_time=0.4)
    self.until(8.8)

    # ============================================================ 1.3 ORBIT
    bal = MathTex(r"\sum_{x}", r"f", r"(x)", r"=", r"0", font_size=44, color=INK)
    bal[1].set_color(CORAL)
    self.card(bal, run_time=0.5, added=cap_anims("Balanced: the votes sum to zero.", frac=1.0))
    self.play(*[s.animate(rate_func=there_and_back).scale(1.3) for s in bright], run_time=0.6)
    self.wait(0.2)
    self.play(*[s.animate(rate_func=there_and_back).scale(1.3) for s in faint], run_time=0.6)
    self.until(11.8)

    # ============================================================ 1.4 RETURN_2D
    kernel = MathTex(r"k_{\rho}(a,b)", r"=", r"\frac{1+\rho}{2}", r"\ \text{if } a=b,",
                     r"\qquad\frac{1-\rho}{2}", r"\ \text{otherwise}", color=INK)
    for i in (0, 2, 4):
        kernel[i].set_color(BLUE)
    kernel.scale_to_fit_width(9.0)
    kernel.move_to(self.at(0, -1.7, 0))

    coins = VGroup()
    top = P(X0) + np.array([0.0, 0.0, 0.35])
    for k in range(N):
        coin = Circle(radius=0.14, color=BLUE, stroke_width=2)
        coin.set_fill(BLUE, opacity=0.9)
        coin.move_to(top + np.array([0.4 * (k - 1), 0.0, 0.0]))
        coins.add(coin)

    kernel_cap = "Each coordinate agrees with weight (1+ρ)/2, flips with weight (1−ρ)/2."
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.6, added=[
        *cap_anims(kernel_cap),
        *[a for a in self._card_out()],
        edges.animate.set_stroke(opacity=0.3),
        *[spheres[x].animate.set_fill(opacity=0.3 * base[x]) for x in CORNERS],
        FadeIn(coins, rate_func=early(0.3, 0.7)),
        Write(kernel),
    ])
    self.play(LaggedStart(*[Rotate(c, PI, axis=RIGHT, about_point=c.get_center()) for c in coins],
                          lag_ratio=0.2), run_time=0.7)
    self.until(15.0)

    # ============================================================ 1.5 ZOOM_IN
    g2 = glow(kernel[2], BLUE)
    self.zoom_to(kernel[2], zoom=2.6, run_time=1.4, added=[
        *cap_anims("ρ = 1: no noise. ρ = 0: pure noise."),
        *[dim(kernel[i], 0.25) for i in (0, 1, 3, 4, 5)],
        FadeIn(g2),
    ])
    self.until(17.6)

    # ============================================================ 1.6 PULL_BACK
    g4 = glow(kernel[4], BLUE, widths=((7, 0.45), (14, 0.2)))
    self.pull_back(run_time=1.6, added=[
        *cap_anims(kernel_cap),
        *[dim(kernel[i], 1.0) for i in (0, 1, 3, 4, 5)],
        FadeOut(g2),
        FadeIn(g4, rate_func=there_and_back),
    ])
    self.remove(g4, g2)
    self.until(19.2)

    # ============================================================ 1.7 TILT_3D
    beams = VGroup()
    beam_of = {}
    for y in CORNERS:
        k = float(WEIGHTS[y] / W_MAX)
        if y == X0:
            halo = Circle(radius=0.2 + 0.25 * k, color=BLUE, stroke_width=5)
            halo.set_stroke(opacity=0.25 + 0.75 * k)
            halo.move_to(P(X0))
            beam_of[y] = halo
        else:
            ln = Line(P(X0), P(y), color=BLUE, stroke_width=2 + 14 * k)
            ln.set_stroke(opacity=0.25 + 0.75 * k)
            beam_of[y] = ln
    order = sorted(CORNERS, key=lambda y: -WEIGHTS[y])
    for y in order:
        beams.add(beam_of[y])

    self.cam(center=self.at(0, 1.0, 1.75), phi=60, theta=-120, zoom=1.15, run_time=2.0, added=[
        *cap_anims("Noisy copies of one corner land everywhere, with these computed weights."),
        FadeOut(kernel, rate_func=early(0.0, 0.35)),
        FadeOut(coins, rate_func=early(0.0, 0.35)),
        edges.animate.set_stroke(opacity=1.0),
        *[spheres[x].animate.set_fill(opacity=base[x]) for x in CORNERS],
        LaggedStart(*[Create(b) for b in beams], lag_ratio=0.12),
    ])
    self.orbit(0.08)
    self.until(22.6)

    # ============================================================ 1.8 ORBIT
    nop = MathTex(r"(", r"T_{\rho}", r"f", r")(x)", r"=", r"\sum_{y}", r"\prod_{i}",
                  r"k_{\rho}(x_i,y_i)", r"\,f", r"(y)", font_size=40, color=INK)
    for i in (1, 6, 7):
        nop[i].set_color(BLUE)
    for i in (2, 8):
        nop[i].set_color(CORAL)
    if nop.width > 9.0:
        nop.scale_to_fit_width(9.0)
    dots = Group()
    for y in order:
        if y != X0:
            d = Dot3D(P(y), radius=0.08, color=INK, resolution=(6, 6))
            d.set_stroke(width=0)
            dots.add(d)
    self.card(nop, run_time=0.5, added=[
        *cap_anims("Tρ f at x: the average of f over noisy copies of x.", frac=1.0),
        *[FadeIn(d) for d in dots],
    ])
    self.play(LaggedStart(*[d.animate.move_to(P(X0)) for d in dots], lag_ratio=0.1), run_time=1.6)
    v0 = abs(float(noise_op(RHO_DEMO, majority, X0)))
    s0 = spheres[X0]
    self.play(*[FadeOut(d) for d in dots],
              s0.animate.scale(v0).set_fill(opacity=base[X0] * (0.15 + 0.85 * v0)),
              run_time=0.6)
    s0.cur = v0
    self.until(26.2)

    # ============================================================ 1.9 ORBIT (dial)
    rho_t = ValueTracker(1.0)
    plate = RoundedRectangle(width=3.5, height=1.3, corner_radius=0.12, stroke_color=GRAY,
                             stroke_width=1, fill_color=BG, fill_opacity=0.85)
    plate.move_to(np.array([4.6, 3.0, 0.0]))
    pivot = np.array([3.75, 2.62, 0.0])
    arc = Arc(radius=0.6, start_angle=0, angle=PI, color=BLUE, stroke_width=4)
    arc.move_arc_center_to(pivot)

    def needle_tip(rho):
        ang = PI * (1.0 - rho)
        return pivot + 0.55 * np.array([math.cos(ang), math.sin(ang), 0.0])

    needle = Line(pivot, needle_tip(1.0), color=INK, stroke_width=4)
    hub = Dot(pivot, radius=0.05, color=INK)
    rho_lab = MathTex(r"\rho =", font_size=40, color=BLUE)
    rho_lab.move_to(np.array([4.95, 2.98, 0.0]))
    num = DecimalNumber(1.0, num_decimal_places=2, font_size=40, color=BLUE)
    num.next_to(rho_lab, RIGHT, buff=0.15)
    num.shift(UP * 0.04)
    dial = self.fixed(VGroup(plate, arc, needle, hub, rho_lab, num))

    self.play(FadeOut(beams), *self._card_out(), FadeIn(dial),
              *cap_anims("Turn ρ from 1 toward 0: every vote fades.", frac=1.0),
              s0.animate.scale(1.0 / v0).set_fill(opacity=base[X0]),
              run_time=0.5)
    s0.cur = 1.0

    def make_upd(c):
        def upd(s):
            v = abs(float(noise_op(rho_t.get_value(), majority, c)))
            tgt = max(v, 0.03)
            s.scale(tgt / s.cur)
            s.cur = tgt
            s.set_fill(opacity=base[c] * (0.15 + 0.85 * v))
        return upd

    for x in CORNERS:
        spheres[x].add_updater(make_upd(x))
    needle.add_updater(lambda m: m.put_start_and_end_on(pivot, needle_tip(rho_t.get_value())))
    left_edge = num.get_left().copy()

    def num_upd(m):
        m.set_value(rho_t.get_value())
        m.move_to(left_edge, aligned_edge=LEFT)
        self.camera.add_fixed_in_frame_mobjects(m)

    num.add_updater(num_upd)
    self.play(rho_t.animate.set_value(0.0), run_time=3.0, rate_func=smooth)
    self.until(30.2)

    # ============================================================ 1.10 RETURN_2D
    self.stop_orbit()
    for x in CORNERS:
        spheres[x].clear_updaters()
    needle.clear_updaters()
    num.clear_updaters()
    self.pull_back(run_time=1.7, added=[
        *cap_anims("Is there a function that noise blurs in the simplest way?"),
        FadeOut(dial, rate_func=early(0.0, 0.3)),
    ])
    self.remove(dial)
    self.until(32.7)


# ----------------------------------------------------------------------
# Act 2: One function listens to a single coordinate. (28 s)
# ----------------------------------------------------------------------
def act_02(self):
    # ------------------------------------------------------------ math_core
    N = 3
    CORNERS = list(itertools.product([1, -1], repeat=N))
    RHO_DEMO = Fraction(3, 5)

    def expect(vals):
        return sum(vals) / 2 ** N

    def noise_kernel(rho, x, y):
        w = 1
        for a, b in zip(x, y):
            w = w * ((1 + rho) / 2 if a == b else (1 - rho) / 2)
        return w

    def noise_op(rho, f, x):
        return sum(noise_kernel(rho, x, y) * f(y) for y in CORNERS)

    def Sq(q, t):
        return max(0.0, (1 + t) / 2) ** q + max(0.0, (1 - t) / 2) ** q

    def dictator(x):
        return x[0]

    def majority(x):
        return 1 if sum(x) > 0 else -1

    def gap(q, rho, f):
        return expect([Sq(q, float(noise_op(rho, f, x))) for x in CORNERS]) - Sq(q, float(rho))

    r = RHO_DEMO
    assert sum(majority(x) for x in CORNERS) == 0
    assert all(majority(x) in (1, -1) for x in CORNERS)
    for i in range(N):
        assert any(majority(x) != x[i] for x in CORNERS)
        assert any(majority(x) != -x[i] for x in CORNERS)
    assert all(sum(noise_kernel(r, x, y) for y in CORNERS) == 1 for x in CORNERS)
    assert all(noise_op(r, dictator, x) == r * dictator(x) for x in CORNERS)
    assert noise_op(r, majority, (1, 1, 1)) == (3 * r - r ** 3) / 2
    assert noise_op(r, majority, (1, 1, -1)) == (r + r ** 3) / 2
    assert abs(gap(2, r, majority) - float(r ** 6 - r ** 2) / 8) < 1e-12
    assert abs(gap(1, r, majority)) < 1e-12
    assert all(abs(gap(q, r, dictator)) < 1e-12 for q in (0.5, 2, 9))

    dict_after = {x: noise_op(r, dictator, x) for x in CORNERS}
    maj_after = {x: noise_op(r, majority, x) for x in CORNERS}
    maj_big = abs(maj_after[(1, 1, 1)])
    maj_small = abs(maj_after[(1, 1, -1)])
    assert sorted(set(abs(v) for v in maj_after.values())) == [maj_small, maj_big]
    assert sum(1 for v in maj_after.values() if abs(v) == maj_big) == 2
    rho_txt = f"{RHO_DEMO.numerator}/{RHO_DEMO.denominator}"

    # ------------------------------------------------------------ builders
    SIDE = 2.2
    HALF = SIDE / 2
    RAD = 0.17

    def make_cube(centre, f, color, with_face):
        edges = VGroup()
        for a, b in itertools.combinations(CORNERS, 2):
            if sum(1 for u, v in zip(a, b) if u != v) == 1:
                ln = Line(centre + HALF * np.array(a, dtype=float),
                          centre + HALF * np.array(b, dtype=float),
                          stroke_color=GRAY, stroke_width=2.2)
                ln.set_shade_in_3d(True)
                edges.add(ln)
        planes = VGroup()
        if with_face:
            face = Square(side_length=SIDE, stroke_color=OLIVE, stroke_width=1.5,
                          fill_color=OLIVE, fill_opacity=0.18)
            face.rotate(PI / 2, axis=UP).move_to(centre + HALF * RIGHT)
            cut = Square(side_length=SIDE, stroke_color=GRAY, stroke_width=1,
                         stroke_opacity=0.4, fill_color=GRAY, fill_opacity=0.08)
            cut.rotate(PI / 2, axis=UP).move_to(centre)
            for p in (face, cut):
                p.set_shade_in_3d(True)
            planes.add(face, cut)
        balls = VGroup()
        order = sorted(CORNERS, key=lambda x: (x[0], x[1], x[2]))
        for x in order:
            d = Dot3D(centre + HALF * np.array(x, dtype=float), radius=RAD, color=color,
                      resolution=(8, 8))
            if f(x) < 0:
                d.set_opacity(0.22)
            d.corner = x
            balls.add(d)
        cube = VGroup(edges, planes, balls)
        cube.edges, cube.planes, cube.balls, cube.centre = edges, planes, balls, centre
        return cube

    def build_anims(cube):
        return [
            LaggedStart(*[Create(e) for e in cube.edges], lag_ratio=0.06, run_time=1.0),
            FadeIn(cube.planes, run_time=1.2),
            LaggedStart(*[FadeIn(b, scale=0.3) for b in cube.balls], lag_ratio=0.1,
                        run_time=1.7),
        ]

    def noise_sweep(cube, after):
        shell = Sphere(center=cube.centre + 2.6 * LEFT, radius=2.0, resolution=(12, 12),
                       fill_color=BLUE, fill_opacity=0.0, stroke_width=0,
                       checkerboard_colors=False)
        start = cube.centre + 2.6 * LEFT

        def upd(m, a):
            m.move_to(start + a * 5.2 * RIGHT)
            m.set_fill(BLUE, opacity=0.16 * min(1.0, 5 * a, 5 * (1 - a)))

        self.add(shell)
        shrink = LaggedStart(
            *[b.animate.scale(float(abs(after[b.corner]))) for b in cube.balls],
            lag_ratio=0.12, run_time=1.4)
        self.play(UpdateFromAlphaFunc(shell, upd, rate_func=linear, run_time=1.4), shrink)
        self.remove(shell)

    # ------------------------------------------------------------ 2.1 HEADLINE
    self.headline("One function listens\nto a single coordinate.", hold=1.7, fade=0.8)
    self.until(5.0)

    # ------------------------------------------------------------ 2.2 TILT_3D
    a02_dict = make_cube(self.at(-3.3, 1.2, 1.4), dictator, OLIVE, True)
    self.caption("A dictator: the vote is plus or minus a single coordinate.", run_time=0.3)
    self.cam(center=self.at(-2.4, 0.9, 1.2), phi=60, theta=-65, zoom=1.2, run_time=1.8,
             added=build_anims(a02_dict))
    self.orbit(0.08)
    f_def = MathTex("f", "(x)", "=", "x_{1}", color=INK, font_size=36)
    f_def[0].set_color(CORAL)
    f_def[3].set_color(OLIVE)
    tag = Text("IsDictator", font="Consolas", font_size=22, color=OLIVE)
    card1 = VGroup(f_def, tag).arrange(RIGHT, buff=0.6)
    self.card(card1, run_time=0.5)
    self.until(8.2)

    # ------------------------------------------------------------ 2.3 ORBIT
    self.caption(f"Under noise at ρ = {rho_txt}, every corner shrinks by the same factor.",
                 run_time=0.3)
    noise_sweep(a02_dict, dict_after)
    lhs = MathTex(r"T_{\rho}", "f", r"=\ \pm", color=INK, font_size=36)
    lhs[0].set_color(BLUE)
    lhs[1].set_color(CORAL)
    num = DecimalNumber(float(abs(dict_after[(1, 1, 1)])), num_decimal_places=3,
                        color=OLIVE, font_size=36)
    tail = Text("at all 8 corners", font_size=24, color=INK)
    card2 = VGroup(lhs, num, tail).arrange(RIGHT, buff=0.18)
    num.align_to(lhs[1], DOWN)
    tail.next_to(num, RIGHT, buff=0.3)
    self.card(card2, run_time=0.5)
    self.until(11.2)

    # ------------------------------------------------------------ 2.4 RETURN_2D
    self.caption("After noise, a dictator is simply scaled by ρ.", run_time=0.3)
    self.card(None, run_time=0.3)
    a02_scaled = MathTex(r"T_{\rho}", "x_{i}", "=", r"\rho", r"\,x_{i}", color=INK)
    a02_scaled.set_width(5.0)
    a02_scaled.move_to(self.at(0, -1.8, 0))
    a02_scaled[0].set_color(BLUE)
    a02_scaled[3].set_color(BLUE)
    a02_scaled[1].set_color(OLIVE)
    a02_scaled[4].set_color(OLIVE)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.3,
             added=[dim(a02_dict, 0.3), Write(a02_scaled)])
    self.until(13.8)

    # ------------------------------------------------------------ 2.5 ZOOM_IN
    others = [a02_scaled[i] for i in (0, 1, 2, 4)]
    halo = glow(a02_scaled[3], BLUE)
    self.zoom_to(a02_scaled[3], zoom=2.6, run_time=1.2,
                 added=[dim(p, 0.25) for p in others] + [FadeIn(halo)])
    self.caption("ρ: the one number that says how much of it survives.", run_time=0.3)
    self.until(16.0)

    # ------------------------------------------------------------ 2.6 PULL_BACK
    self.pull_back(run_time=1.1, added=[dim(p, 1.0) for p in others] + [FadeOut(halo)])
    self.caption("After noise, a dictator is simply scaled by ρ.", run_time=0.3)
    self.until(17.4)

    # ------------------------------------------------------------ 2.7 TILT_3D
    a02_maj = make_cube(self.at(3.3, 1.2, 1.4), majority, CORAL, False)
    self.caption("Majority listens to all three coordinates.", run_time=0.3)
    self.cam(center=self.at(0, 0.9, 1.2), phi=58, theta=-100, zoom=0.95, run_time=1.9,
             added=[FadeOut(a02_scaled, run_time=0.6), dim(a02_dict, 1.0)]
             + build_anims(a02_maj))
    self.orbit(0.08)
    m_def = MathTex("f", "(x)", "=", r"\operatorname{sign}", "(x_{1}+x_{2}+x_{3})",
                    color=INK, font_size=36)
    for i in (0, 3, 4):
        m_def[i].set_color(CORAL)
    self.card(m_def, run_time=0.5)
    self.until(20.6)

    # ------------------------------------------------------------ 2.8 ORBIT
    self.caption("Majority listens to everyone; the noise blurs it unevenly.", run_time=0.3)
    noise_sweep(a02_maj, maj_after)
    pm1 = MathTex(r"\pm", color=CORAL, font_size=34)
    n1 = DecimalNumber(float(maj_big), num_decimal_places=3, color=CORAL, font_size=34)
    t1 = Text("at 2 corners", font_size=24, color=INK)
    sep = MathTex(r"\cdot", color=GRAY, font_size=34)
    pm2 = MathTex(r"\pm", color=CORAL, font_size=34)
    n2 = DecimalNumber(float(maj_small), num_decimal_places=3, color=CORAL, font_size=34)
    t2 = Text("at 6 corners", font_size=24, color=INK)
    line1 = VGroup(pm1, n1, t1, sep, pm2, n2, t2).arrange(RIGHT, buff=0.14)
    t1.shift(RIGHT * 0.1)
    VGroup(sep, pm2, n2, t2).shift(RIGHT * 0.3)
    t2.shift(RIGHT * 0.1)
    line2 = Text(f"one example, N = {N}, computed here", font_size=22, color=GRAY)
    card4 = VGroup(line1, line2).arrange(DOWN, buff=0.2)
    self.card(card4, run_time=0.5)
    self.until(24.2)

    # ------------------------------------------------------------ 2.9 RETURN_2D
    self.caption("One even, one uneven. Which of them kept more?", run_time=0.3)
    self.card(None, run_time=0.3)
    self.pull_back(run_time=1.8)
    self.until(26.8)


# ----------------------------------------------------------------------
# Act 3: A score for what survives, with a dial called q. (28 s)
# ----------------------------------------------------------------------
def act_03(self):
    # ------------------------------------------------------------ math_core
    N = 3
    CORNERS = list(itertools.product([1, -1], repeat=N))

    def expect(vals):
        return sum(vals) / 2 ** N

    def noise_kernel(rho, x, y):
        w = 1
        for i in range(N):
            w = w * ((1 + rho) / 2 if x[i] == y[i] else (1 - rho) / 2)
        return w

    def noise_op(rho, f, x):
        return sum(noise_kernel(rho, x, y) * f(y) for y in CORNERS)

    def Sq(q, t):
        return max(0, (1 + t) / 2) ** q + max(0, (1 - t) / 2) ** q

    def dictator(x):
        return x[0]

    RHO_DEMO = Fraction(3, 5)
    QS = (Fraction(1, 2), Fraction(1), Fraction(2), Fraction(9))

    for x in CORNERS:
        assert sum(noise_kernel(RHO_DEMO, x, y) for y in CORNERS) == 1
        assert noise_op(RHO_DEMO, dictator, x) == RHO_DEMO * dictator(x)
    for q in QS:
        lhs = expect([Sq(q, noise_op(RHO_DEMO, dictator, x)) for x in CORNERS])
        rhs = Sq(q, RHO_DEMO)
        if q.denominator == 1:
            assert lhs == rhs
        else:
            assert abs(lhs - rhs) < 1e-12
    assert Sq(Fraction(1), Fraction(1, 7)) == 1
    assert Sq(9, Fraction(0)) == Fraction(1, 256)

    # ------------------------------------------------------------ objects
    sq = MathTex("S", "_{q}", "(t)", "=", r"\Big(", r"\frac{1+t}{2}", r"\Big)", "^{q}",
                 "+", r"\Big(", r"\frac{1-t}{2}", r"\Big)", "^{q}", color=INK)
    for i in (1, 7, 12):
        sq[i].set_color(GOLD)
    for i in (5, 10):
        sq[i].set_color(GRAY)
    sq.scale_to_fit_width(10.0)
    sq.move_to(self.at(0, 1.6))

    dscore = MathTex(r"\mathbb{E}", r"\big[", "S", "_{q}", "(", r"T_{\rho}", "x_{i}", ")",
                     r"\big]", "=", "S", "_{q}", "(", r"|\rho|", ")", color=INK)
    for i in (3, 11):
        dscore[i].set_color(GOLD)
    for i in (5, 13):
        dscore[i].set_color(BLUE)
    dscore[6].set_color(OLIVE)
    dscore.scale_to_fit_width(8.0)
    dscore.move_to(self.at(0, 1.6))

    # plot: x = 3 t, y = BASE + VS * S (one vertical scale for all curves)
    BASE, VS, HX = -1.9, 1.4, 3.0
    NPTS = 81

    def P(t, s):
        return self.at(HX * t, BASE + VS * s)

    def curve_points(q):
        qf = float(q)
        return [P(-1 + 2 * k / (NPTS - 1), Sq(qf, -1 + 2 * k / (NPTS - 1)))
                for k in range(NPTS)]

    axis = Line(P(-1.12, 0), P(1.12, 0), color=GRAY, stroke_width=2)
    ticks = VGroup(*[Line(P(t, 0) + DOWN * 0.09, P(t, 0) + UP * 0.09, color=GRAY, stroke_width=2)
                     for t in (-1, 0, 1)])
    level = Line(P(-1.12, 1), P(1.12, 1), color=GRAY, stroke_width=1.5).set_stroke(opacity=0.45)
    tick_labels = VGroup()
    for t in (-1, 0, 1):
        lab = MathTex(str(t), color=GRAY, font_size=30)
        lab.move_to(P(t, 0) + DOWN * 0.36)
        tick_labels.add(lab)
    t_letter = MathTex("t", color=GRAY, font_size=34).move_to(P(1.26, 0))
    s_label = MathTex("S", "=", "1", color=GRAY, font_size=30)
    s_label.next_to(P(-1.12, 1), LEFT, buff=0.15)
    frame_parts = VGroup(axis, ticks, level, tick_labels, t_letter, s_label)

    curve = VMobject(stroke_color=INK, stroke_width=4)
    curve.set_points_as_corners(curve_points(QS[0]))

    def q_tex(q):
        if q.denominator == 1:
            return str(q.numerator)
        return r"\tfrac{%d}{%d}" % (q.numerator, q.denominator)

    dial_eq = MathTex("q", "=", color=GOLD, font_size=56)
    dial_eq.move_to(self.at(4.3, -0.9))
    dial_vals = []
    for q in QS:
        v = MathTex(q_tex(q), color=GOLD, font_size=56)
        v.next_to(dial_eq, RIGHT, buff=0.2)
        dial_vals.append(v)

    # ------------------------------------------------------------ 3.1 headline
    head = Text("A score for what survives,\nwith a dial called q.", font_size=64,
                color=INK, weight=BOLD, line_spacing=0.9)
    head[-2].set_color(GOLD)
    if head.width > 12.6:
        head.scale_to_fit_width(12.6)
    self.fixed(head)
    self.play(Write(head), run_time=1.0)
    self.wait(1.2)
    self.play(FadeOut(head), run_time=0.8)
    self.remove(head)
    self.until(5.0)

    # ------------------------------------------------------------ 3.2 show S_q
    self.caption("S turns one blurred value t into a score.", run_time=1.6,
                 added=[Write(sq)])
    self.until(8.0)

    # ------------------------------------------------------------ 3.3 term tour
    def spotlight(i):
        return [dim(p, 1.0 if j == i else 0.25) for j, p in enumerate(sq)]

    g5 = glow(sq[5], GRAY)
    self.zoom_to(sq[5], zoom=2.5, run_time=1.2, added=spotlight(5) + [FadeIn(g5)])
    self.caption("The chance of +1 when the average is t.", run_time=0.4)
    self.until(10.2)

    g10 = glow(sq[10], GRAY)
    self.cam(center=sq[10], run_time=1.2,
             added=spotlight(10) + [FadeOut(g5), FadeIn(g10)])
    self.caption("The chance of −1.", run_time=0.4)
    self.until(12.4)

    g7 = glow(sq[7], GOLD)
    self.cam(center=sq[7], run_time=1.2,
             added=spotlight(7) + [FadeOut(g10), FadeIn(g7)])
    self.caption("The dial q: how hard the score rewards certainty.", run_time=0.4)
    self.until(14.6)

    # ------------------------------------------------------------ 3.4 pull back
    self.pull_back(run_time=1.2, added=[dim(p, 1.0) for p in sq] + [FadeOut(g7)])
    self.caption("Two chances, each raised to the power q, then added.", run_time=0.35)
    self.until(16.2)

    # ------------------------------------------------------------ 3.5 the dial turns
    self.caption("q below 1: a cap. q at 1: flat. q above 1: a bowl.", run_time=0.8,
                 added=[dim(sq, 0.3), Create(axis), Create(level), FadeIn(ticks),
                        FadeIn(tick_labels), FadeIn(t_letter), FadeIn(s_label),
                        Create(curve), FadeIn(dial_eq), FadeIn(dial_vals[0])])
    for v in dial_vals[1:]:
        v.set_opacity(0)
        self.add(v)

    MORPH, HOLD, LEAD = 0.7, 0.4, 0.3
    STEPS = len(QS) - 1
    SPAN = LEAD + STEPS * (MORPH + HOLD) + 0.6
    clock = ValueTracker(0.0)

    def phase():
        tt = clock.get_value()
        for k in range(STEPS):
            start = LEAD + k * (MORPH + HOLD)
            if tt < start:
                return float(k)
            if tt < start + MORPH:
                return k + smooth((tt - start) / MORPH)
        return float(STEPS)

    def q_now():
        s = phase()
        k = min(int(math.floor(s)), STEPS)
        frac = s - k
        if frac < 1e-9:
            return QS[k]
        a, b = math.log(QS[k]), math.log(QS[k + 1])
        return math.exp(a + (b - a) * frac)

    def curve_update(m):
        m.set_points_as_corners(curve_points(q_now()))

    def make_val_update(k):
        def upd(m):
            m.set_opacity(max(0.0, 1.0 - 2.0 * abs(phase() - k)))
        return upd

    curve.add_updater(curve_update)
    for k, v in enumerate(dial_vals):
        v.add_updater(make_val_update(k))
    self.cam(center=self.S, phi=20, theta=-82, zoom=1.0, run_time=SPAN,
             added=[clock.animate(rate_func=linear).set_value(SPAN)])
    curve.clear_updaters()
    for v in dial_vals:
        v.clear_updaters()
    curve.set_points_as_corners(curve_points(QS[-1]))
    self.until(21.4)

    # ------------------------------------------------------------ 3.6 the dictator's score
    q_cur = QS[-1]
    s_dict = float(Sq(q_cur, RHO_DEMO))
    dot = Dot(P(float(RHO_DEMO), s_dict), radius=0.1, color=OLIVE)
    dline = Line(P(-1.0, s_dict), P(1.0, s_dict), color=OLIVE, stroke_width=2)
    self.caption("The dictator's score is one number: S at |ρ|.", run_time=0.3)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.6,
             added=[TransformMatchingTex(sq, dscore),
                    Create(dline), FadeIn(dot, shift=DOWN * 0.6)])
    self.until(24.8)

    # ------------------------------------------------------------ 3.7 beat
    self.caption("The dictator has a score. How does everyone else rank?", run_time=0.4)
    g13 = glow(dscore[13], BLUE, widths=((8, 0.35), (16, 0.15)))
    self.play(FadeIn(g13), run_time=0.7)
    self.play(FadeOut(g13), run_time=0.7)


# ----------------------------------------------------------------------
# Act 4: One family of tests. The inequality flips in the middle. (24 s)
# ----------------------------------------------------------------------
def act_04(self):
    # ------------------------------------------------------------ math_core
    N = 3
    CORNERS = list(itertools.product([1, -1], repeat=N))

    def expect(vals):
        return sum(vals) / 2 ** N

    def noise_kernel(rho, x, y):
        w = 1
        for a, b in zip(x, y):
            w = w * ((1 + rho) / 2 if a == b else (1 - rho) / 2)
        return w

    def noise_op(rho, f, x):
        return sum(noise_kernel(rho, x, y) * f(y) for y in CORNERS)

    def Sq(q, t):
        return max(0, (1 + t) / 2) ** q + max(0, (1 - t) / 2) ** q

    def dictator(x):
        return x[0]

    def majority(x):
        return 1 if sum(x) > 0 else -1

    RHO_DEMO = Fraction(3, 5)

    def gap(q, rho, f):
        return expect([Sq(q, noise_op(rho, f, x)) for x in CORNERS]) - Sq(q, rho)

    # asserts for what this act draws
    r = RHO_DEMO
    assert sum(majority(x) for x in CORNERS) == 0
    assert all(majority(x) in (1, -1) for x in CORNERS)
    for i in range(N):
        assert any(majority(x) != x[i] for x in CORNERS)
        assert any(majority(x) != -x[i] for x in CORNERS)
    assert all(sum(noise_kernel(r, x, y) for y in CORNERS) == 1 for x in CORNERS)
    assert all(noise_op(r, dictator, x) == r * dictator(x) for x in CORNERS)
    assert noise_op(r, majority, (1, 1, 1)) == (3 * r - r ** 3) / 2
    assert noise_op(r, majority, (1, 1, -1)) == (r + r ** 3) / 2
    assert gap(2, r, majority) == (r ** 6 - r ** 2) / 8
    assert gap(1, r, majority) == 0
    assert abs(float(gap(2, r, dictator))) < 1e-12
    # the two directions of the statement, on the example
    assert gap(0.5, float(r), majority) > 0 and gap(9, float(r), majority) < 0

    scores = [Sq(2, noise_op(r, majority, x)) for x in CORNERS]
    assert len(set(scores)) == 2
    mean_score = expect(scores)

    def scaled(mob, k):
        """Instant version of the kit's dim (same book-keeping)."""
        for m in mob.family_members_with_points():
            if not hasattr(m, "base_op"):
                m.base_op = (m.get_fill_opacity(), m.get_stroke_opacity())
            fill, stroke = m.base_op
            m.set_fill(opacity=fill * k)
            m.set_stroke(opacity=stroke * k)
        return mob

    # ------------------------------------------------------------ 4.1 headline
    self.headline("One family of tests.\nThe inequality flips\nin the middle.",
                  hold=1.9, fade=0.8)
    self.until(5.2)

    # ------------------------------------------------------------ 4.2 bars
    BAR_W, BAR_GAP, BASE_Y, UNIT = 0.5, 0.2, 0.3, 2.6
    total_w = 8 * BAR_W + 7 * BAR_GAP
    bar_list = VGroup()
    for k, s in enumerate(scores):
        h = UNIT * float(s)
        x = -total_w / 2 + BAR_W / 2 + k * (BAR_W + BAR_GAP)
        bar = Rectangle(width=BAR_W, height=h, stroke_width=0,
                        fill_color=CORAL, fill_opacity=0.85)
        bar.move_to(self.at(x, BASE_Y + h / 2))
        bar_list.add(bar)
    base = Line(self.at(-total_w / 2 - 0.2, BASE_Y), self.at(total_w / 2 + 0.2, BASE_Y),
                color=GRAY, stroke_width=2)
    tag = VGroup(Text("majority on 3 bits", font_size=22, color=GRAY),
                 Text("computed here", font_size=22, color=GRAY)).arrange(DOWN, buff=0.12)
    tag.move_to(self.at(-4.85, BASE_Y + 1.0))
    level_y = BASE_Y + UNIT * float(mean_score)
    level = Line(self.at(-total_w / 2 - 0.2, level_y), self.at(total_w / 2 + 0.2, level_y),
                 color=INK, stroke_width=3)
    level_E = MathTex(r"\mathbb{E}", color=INK, font_size=44)
    level_E.next_to(level, RIGHT, buff=0.2)
    bars = VGroup(base, bar_list, tag, level, level_E)

    expect_tex = MathTex(r"\mathbb{E}", r"f", r"=", r"2^{-N}", r"\sum_{x}", r"f", r"(x)", color=INK)
    expect_tex[1].set_color(CORAL)
    expect_tex[5].set_color(CORAL)
    expect_tex[3].set_color(GRAY)
    expect_tex.scale_to_fit_width(5.0)
    expect_tex.move_to(self.at(0, -1.2))

    self.caption("E: the plain average over all corners.", run_time=1.0, added=[
        FadeIn(base), FadeIn(tag),
        LaggedStart(*[FadeIn(b, shift=DOWN * 0.6) for b in bar_list], lag_ratio=0.1),
    ])
    self.play(
        *[b.animate.stretch_to_fit_height(UNIT * float(mean_score), about_edge=DOWN)
          for b in bar_list],
        Create(level), FadeIn(level_E),
        run_time=0.8,
    )
    self.remove(base, tag, level, level_E, *bar_list)
    self.add(bars)
    self.play(FadeIn(expect_tex), run_time=0.4)
    self.until(8.2)

    # ------------------------------------------------------------ 4.3 the statement
    def statement(rel):
        m = MathTex(r"\mathbb{E}", r"\big[", r"S", r"_{q}", r"(", r"T_{\rho}", r"f", r")",
                    r"\big]", rel, r"S", r"_{q}", r"(", r"|\rho|", r")", color=INK)
        m[3].set_color(GOLD)
        m[11].set_color(GOLD)
        m[5].set_color(BLUE)
        m[13].set_color(BLUE)
        m[6].set_color(CORAL)
        m.scale_to_fit_width(8.0)
        m.move_to(self.at(0, 1.3))
        return m

    upper = statement(r"\le")
    lower = statement(r"\ge")
    sign = upper[9]
    le_glyph = sign.copy()
    ge_glyph = lower[9].copy().move_to(sign.get_center())
    rest = VGroup(*[upper[i] for i in range(15) if i != 9])

    Q_LO, Q_MID, Q_HI = Fraction(1, 2), Fraction(1), Fraction(9)
    Q_C = (Q_LO + Q_HI) / 2
    QY = -1.0

    def qx(q):
        return 1.4 * float(q - Q_C)

    def seg(a, b):
        return Line(self.at(qx(a), QY), self.at(qx(b), QY), color=GOLD, stroke_width=4)

    short = seg(Q_LO, Q_MID)
    long = seg(Q_MID, Q_HI)
    assert abs(short.get_length() / (short.get_length() + long.get_length())
               - float((Q_MID - Q_LO) / (Q_HI - Q_LO))) < 1e-9
    ticks = VGroup()
    tick_labels = VGroup()
    for q, tex in ((Q_LO, r"\tfrac{1}{2}"), (Q_MID, r"1"), (Q_HI, r"9")):
        t = Line(self.at(qx(q), QY - 0.2), self.at(qx(q), QY + 0.2), color=GOLD, stroke_width=4)
        lab = MathTex(tex, color=GOLD, font_size=40)
        lab.next_to(t, DOWN, buff=0.15)
        ticks.add(t)
        tick_labels.add(lab)
    q_lines = VGroup(short, long, ticks)
    qcore = VGroup(q_lines, tick_labels)

    def stretch_glow(line):
        layers = glow(line, GOLD, widths=((12, 0.40), (24, 0.16)))
        for m in layers.family_members_with_points():
            if hasattr(m, "base_op"):      # copied from a dimmed line: forget it
                del m.base_op
        return layers

    def range_upper():
        m = MathTex(r"q", r"\in", r"[1,9]", color=GOLD, font_size=40)
        m.move_to(self.at(qx((Q_MID + Q_HI) / 2), QY + 0.6))
        return m

    def range_lower():
        m = MathTex(r"q", r"\in", r"[\tfrac{1}{2},1]", color=GOLD, font_size=40)
        m.move_to(self.at(-5.2, QY + 0.65))
        return m

    self.caption("For q from 1 to 9: no balanced function scores above the dictator.",
                 added=[FadeOut(bars)])
    self.play(
        ReplacementTransform(expect_tex[0], upper[0]),
        FadeOut(VGroup(*expect_tex[1:]), shift=UP * 1.0),
        FadeIn(VGroup(*upper[1:]), shift=UP * 0.6),
        Create(q_lines), FadeIn(tick_labels),
        run_time=1.4,
    )
    self.remove(expect_tex, *expect_tex, *upper, q_lines, tick_labels)
    self.add(rest, sign, qcore)
    qglow = stretch_glow(long)
    rlabel = range_upper()
    self.play(FadeIn(qglow), FadeIn(rlabel), run_time=0.4)
    self.until(11.6)

    # ------------------------------------------------------------ 4.4 the flip
    new_label = range_lower()
    self.caption("For q from 1/2 to 1: no balanced function scores below it.", run_time=1.2,
                 added=[Transform(qglow, stretch_glow(short)),
                        FadeOut(rlabel), FadeIn(new_label),
                        Transform(sign, ge_glyph.copy())])
    rlabel = new_label
    self.until(14.2)

    # ------------------------------------------------------------ 4.5 zoom into the sign
    self.caption("One sign, two directions: it turns over at q = 1.",
                 added=[dim(rest, 0.25), dim(qcore, 0.25), dim(qglow, 0.25), dim(rlabel, 0.25)])
    sign_glow = glow(sign, INK, widths=((6, 0.30), (12, 0.12)))
    self.zoom_to(sign, zoom=2.6, run_time=1.2, added=[FadeIn(sign_glow)])
    # off-screen: the q-line goes back to the long stretch
    self.remove(qglow, rlabel)
    qglow = scaled(stretch_glow(long), 0.25)
    rlabel = scaled(range_upper(), 0.25)
    self.add(qglow, rlabel)
    self.play(Transform(sign, le_glyph.copy()),
              Transform(sign_glow, glow(le_glyph, INK, widths=((6, 0.30), (12, 0.12)))),
              run_time=0.8)
    self.until(17.0)

    # ------------------------------------------------------------ 4.6 pull back
    pulse = ticks[1].copy().set_stroke(INK, width=6)
    self.pull_back(run_time=1.4, added=[
        dim(rest, 1.0), dim(qcore, 1.0), dim(qglow, 1.0), dim(rlabel, 1.0),
        FadeOut(sign_glow),
        Indicate(pulse, color=INK, scale_factor=2.4),
    ])
    self.remove(pulse)
    self.until(18.4)

    # ------------------------------------------------------------ 4.7 the paper's letters
    paper_1 = MathTex(r"\mathbb{E}", r"\big[", r"(T_{\rho}g)^{q}", r"+", r"(1-T_{\rho}g)^{q}",
                      r"\big]", r"\ge", r"d^{q}+(1-d)^{q}", color=GRAY)
    paper_1.scale_to_fit_width(7.5)
    paper_2 = MathTex(r"g=\tfrac{1+f}{2}", r",\qquad d=\tfrac{1-|\rho|}{2}", color=GRAY)
    paper_2.scale_to_fit_width(4.5)
    paper = VGroup(paper_1, paper_2).arrange(DOWN, buff=0.35)
    paper.move_to(self.at(0, 1.3))
    new_label = range_lower()
    self.caption("The paper's letters, shown once: Lei Yu's Conjecture 1.4.", added=[
        FadeOut(rest), FadeOut(sign), FadeIn(paper),
        Transform(qglow, stretch_glow(short)),
        FadeOut(rlabel), FadeIn(new_label),
    ])
    rlabel = new_label
    self.until(20.6)
    self.play(FadeOut(paper), run_time=0.4)
    self.until(21.0)

    # ------------------------------------------------------------ 4.8 the question
    rest.set_color(GRAY)
    sign.set_color(GRAY)
    upper[3].set_color(GOLD)
    self.caption("What happens as this one small letter changes?", added=[
        FadeIn(rest), FadeIn(sign),
        FadeOut(qglow), FadeOut(rlabel), dim(qcore, 0.4),
    ])
    q_glow = glow(upper[3], GOLD, widths=((6, 0.30), (12, 0.12)))
    self.play(FadeIn(q_glow), run_time=0.4)
    self.play(q_glow.animate(rate_func=there_and_back).scale(1.35), run_time=0.8)


# ----------------------------------------------------------------------
# Act 5: Inside one small letter there is a landscape. (45 s)
# ----------------------------------------------------------------------
def act_05(self):
    # ------------------------------------------------------------ math_core
    N = 3
    CORNERS = list(itertools.product([1, -1], repeat=N))

    def expect(vals):
        return sum(vals) / 2 ** N

    def noise_kernel(rho, x, y):
        w = 1
        for i in range(N):
            w = w * ((1 + rho) / 2 if x[i] == y[i] else (1 - rho) / 2)
        return w

    def noise_op(rho, f, x):
        return sum(noise_kernel(rho, x, y) * f(y) for y in CORNERS)

    def Sq(q, t):
        return max(0, (1 + t) / 2) ** q + max(0, (1 - t) / 2) ** q

    F9_COEF = [math.comb(9, 2 * k) for k in range(1, 5)]

    def F9(t):
        return sum(c * t ** (2 * k) for k, c in zip(range(1, 5), F9_COEF))

    def h2(p):
        if p <= 0 or p >= 1:
            return 0.0
        return -(p * math.log(p) + (1 - p) * math.log(1 - p))

    def dictator(x):
        return x[0]

    def majority(x):
        return 1 if sum(x) > 0 else -1

    RHO_DEMO = Fraction(3, 5)

    def gap(q, rho, f):
        return expect([Sq(q, noise_op(rho, f, x)) for x in CORNERS]) - Sq(q, rho)

    def entropy_gap(rho, f):
        return expect([h2((1 + noise_op(rho, f, x)) / 2) for x in CORNERS]) - h2((1 + rho) / 2)

    # asserts (before drawing)
    assert sum(majority(x) for x in CORNERS) == 0
    assert all(majority(x) in (1, -1) for x in CORNERS)
    for i in range(N):
        assert any(majority(x) != x[i] for x in CORNERS)
        assert any(majority(x) != -x[i] for x in CORNERS)
    assert sum(noise_kernel(RHO_DEMO, CORNERS[0], y) for y in CORNERS) == 1
    assert all(noise_op(RHO_DEMO, dictator, x) == RHO_DEMO * dictator(x) for x in CORNERS)
    r = RHO_DEMO
    assert noise_op(r, majority, (1, 1, 1)) == (3 * r - r ** 3) / 2
    assert noise_op(r, majority, (1, 1, -1)) == (r + r ** 3) / 2
    for t in (0.0, 0.3, 0.6, 1.0):
        assert abs(256 * Sq(9, t) - 1 - F9(t)) < 1e-9
    assert F9(0) == 0 and F9(1) == 255

    QS = [float(v) for v in np.linspace(0.5, 1.0, 7)] + [float(v) for v in np.linspace(1.0, 9.0, 41)[1:]]
    RS = [float(v) for v in np.linspace(0.0, 1.0, 21)]
    GRID = {(q, rr): gap(q, rr, majority) for q in QS for rr in RS}
    for (q, rr), g in GRID.items():
        if q <= 1:
            assert g >= -1e-12
        if q >= 1:
            assert g <= 1e-12
        if q == 1.0:
            assert abs(g) < 1e-12
        assert abs(gap(q, float(RHO_DEMO), dictator)) < 1e-12
    for rr in RS:
        assert abs(gap(2.0, rr, majority) - (rr ** 6 - rr ** 2) / 8) < 1e-12
        assert abs(gap(0.5, 0.0, majority)) < 1e-12 and abs(gap(9.0, 1.0, majority)) < 1e-12
    KEY_MAX = max(GRID, key=GRID.get)
    KEY_MIN = min(GRID, key=GRID.get)
    GAP_MAX, GAP_MIN = GRID[KEY_MAX], GRID[KEY_MIN]
    K = int(round(2.7 / abs(GAP_MIN)))
    RIDGE_R = [float(v) for v in np.linspace(0.0, 1.0, 61)]
    RIDGE = [entropy_gap(rr, majority) for rr in RIDGE_R]
    assert all(v >= -1e-12 for v in RIDGE)
    assert abs(RIDGE[0]) < 1e-12 and abs(RIDGE[-1]) < 1e-12

    # ------------------------------------------------------------ geometry maps
    def qx(q):
        return 1.7 * (q - 4.75)

    def ry(rr):
        return 5.0 * (rr - 0.5)

    X_LO, X_HI, X_ONE = qx(0.5), qx(9.0), qx(1.0)
    Y_LO, Y_HI = ry(0.0), ry(1.0)
    Y_AX = -2.9
    X_RHO = -7.6
    Y_PIL = 2.9
    PIL_H = 2.4
    DOWN_CORAL = "#9c6b5c"

    def surf_point(u, v):
        z = 0.0 if abs(u - 1.0) < 1e-9 else K * gap(u, v, majority)
        return self.at(qx(u), ry(v), z)

    def seg(a, b):
        return lambda t: smooth(float(np.clip((t - a) / (b - a), 0.0, 1.0)))

    def left(t, least=0.4):
        return max(t - self.now(), least)

    def stack(*mobs, buff=0.16):
        return VGroup(*mobs).arrange(DOWN, buff=buff)

    def bill(m, p):
        m.move_to(p)
        self.add_fixed_orientation_mobjects(m)
        self.remove(m)
        return m

    # ------------------------------------------------------------ objects
    dive = MathTex(r"\mathbb{E}", r"\big[", "S", "_{q}", "(", r"T_{\rho}", "f", ")", r"\big]",
                   r"\le", "S", "_{q}", "(", r"|\rho|", ")", font_size=48, color=GRAY)
    dive.scale_to_fit_width(8.0).move_to(self.at(0, 0, 0))
    dive[3].set_color(GOLD)
    dive[11].set_color(GOLD).set_opacity(0.5)
    q_glow = glow(dive[3], GOLD)
    q_center = dive[3].get_center().copy()

    q_axis = Line(self.at(X_LO, Y_AX, 0), self.at(X_HI, Y_AX, 0), color=GOLD, stroke_width=5)
    bridge = VGroup()
    q_ticks = [(0.5, r"\tfrac{1}{2}"), (1.0, "1"), (2.0, "2"), (9.0, "9")]
    labels = VGroup()
    for qv, tex in q_ticks:
        bridge.add(Line(self.at(qx(qv), Y_AX - 0.16, 0), self.at(qx(qv), Y_AX + 0.16, 0),
                        color=GOLD, stroke_width=3))
        labels.add(bill(MathTex(tex, color=GOLD, font_size=30), self.at(qx(qv), Y_AX - 0.55, 0)))
    labels.add(bill(MathTex("q", color=GOLD, font_size=36), self.at(X_HI + 0.6, Y_AX, 0)))
    bridge.add(Line(self.at(X_RHO, Y_LO, 0), self.at(X_RHO, Y_HI, 0), color=BLUE, stroke_width=4))
    for rv, tex in ((0.0, "0"), (1.0, "1")):
        bridge.add(Line(self.at(X_RHO - 0.14, ry(rv), 0), self.at(X_RHO + 0.14, ry(rv), 0),
                        color=BLUE, stroke_width=3))
        labels.add(bill(MathTex(tex, color=BLUE, font_size=30), self.at(X_RHO - 0.5, ry(rv), 0)))
    labels.add(bill(MathTex(r"\rho", color=BLUE, font_size=36), self.at(X_RHO - 0.55, 0, 0)))
    wire = VGroup()
    for qv in [0.5] + list(range(1, 10)):
        wire.add(Line(self.at(qx(qv), Y_LO, 0), self.at(qx(qv), Y_HI, 0)))
    for rv in (0.0, 0.25, 0.5, 0.75, 1.0):
        wire.add(Line(self.at(X_LO, ry(rv), 0), self.at(X_HI, ry(rv), 0)))
    wire.set_stroke(GRAY, width=1, opacity=0.28)
    bridge.add(wire)

    def patch(u0, u1, res, color, op):
        s = Surface(surf_point, u_range=[u0, u1], v_range=[0.0, 1.0], resolution=res,
                    fill_color=color, fill_opacity=op, checkerboard_colors=False,
                    stroke_color=INK, stroke_width=0.5, should_make_jagged=True)
        for face in s:
            face.set_stroke(opacity=0.35)
        return s

    surface = VGroup(patch(0.5, 1.0, (6, 20), CORAL, 0.8),
                     patch(1.0, 5.0, (20, 20), DOWN_CORAL, 0.75),
                     patch(5.0, 9.0, (20, 20), DOWN_CORAL, 0.75))

    # every drawn point of the surface is a computed value inside the grid's range
    for s in surface:
        zs = s.get_all_points()[:, 2] - self.S[2]
        assert zs.max() <= K * GAP_MAX * 1.2 + 1e-6 and zs.min() >= K * GAP_MIN * 1.05 - 1e-6

    markers = VGroup()
    for key, col in ((KEY_MAX, CORAL), (KEY_MIN, INK)):
        px, py = qx(key[0]), ry(key[1])
        markers.add(Line(self.at(px, py, K * GRID[key]), self.at(px, py, 0), color=INK, stroke_width=2.5))
        markers.add(Dot(self.at(px, py, 0), radius=0.07, color=INK))

    seam = Line(self.at(X_ONE, Y_LO, 0), self.at(X_ONE, Y_HI, 0), color=INK, stroke_width=3)
    seam_glow = glow(seam, INK)
    edges = VGroup(Line(self.at(X_LO, Y_LO, 0), self.at(X_HI, Y_LO, 0)),
                   Line(self.at(X_LO, Y_HI, 0), self.at(X_HI, Y_HI, 0)))
    edges.set_stroke(INK, width=5, opacity=0.0)

    ridge = VMobject(color=INK, stroke_width=4)
    ridge.set_points_as_corners([self.at(X_ONE, ry(rr), K * v) for rr, v in zip(RIDGE_R, RIDGE)])
    ridge_glow = glow(ridge, INK)

    y_dict = ry(float(RHO_DEMO))
    dict_line = Line(self.at(X_LO, y_dict, 0), self.at(X_HI, y_dict, 0), color=OLIVE, stroke_width=5)
    dict_glow = glow(dict_line, OLIVE)

    def pillar(x):
        p = Prism(dimensions=[0.35, 0.35, PIL_H], fill_color=CORAL, fill_opacity=0.85, stroke_width=0.5)
        p.move_to(self.at(x, Y_PIL, PIL_H / 2))
        return p

    pil_left, pil_right = pillar(X_LO), pillar(X_HI)
    blocks = VGroup(*[Cube(side_length=0.35, fill_color=GRAY, fill_opacity=0.9, stroke_width=0.5)
                      .move_to(self.at(X_LO, Y_PIL + 0.42 * (k + 1), 0.175)) for k in range(2)])
    thread = VMobject(color=GOLD, stroke_width=3)
    thread.set_points_as_corners([self.at(X_LO, Y_PIL, PIL_H), self.at(X_ONE, Y_PIL, 0),
                                  self.at(X_HI, Y_PIL, 0)])
    thread_glow = glow(thread, GOLD)

    # cards
    EXAMPLE = "one example: majority on 3 bits, N = 3, computed here"

    gap_tex = MathTex("F", "(", "q", ")", "=", r"\mathbb{E}", r"\big[", "S", "_{q}", "(", r"T_{\rho}",
                      "f", ")", r"\big]", "-", "S", "_{q}", "(", r"\rho", ")", font_size=34, color=INK)
    for i in (2, 8, 16):
        gap_tex[i].set_color(GOLD)
    for i in (10, 18):
        gap_tex[i].set_color(BLUE)
    gap_tex[11].set_color(CORAL)
    card_gap = stack(gap_tex, Text(EXAMPLE, font_size=20, color=GRAY))

    card_size = stack(
        Text(f"max gap = {GAP_MAX:+.4f}   ·   min gap = {GAP_MIN:+.4f}   ·   heights ×{K}",
             font_size=24, color=INK),
        Text(EXAMPLE, font_size=20, color=GRAY))

    s1_tex = MathTex("S", "_{1}", "(t)", "=", r"\frac{1+t}{2}", "+", r"\frac{1-t}{2}", "=", "1",
                     font_size=34, color=INK)
    s1_tex[1].set_color(GOLD)
    s1_tex[4].set_color(GRAY)
    s1_tex[6].set_color(GRAY)
    flip_ge = MathTex(r"\ge", font_size=40, color=INK)
    flip_le = MathTex(r"\le", font_size=40, color=INK)
    bar = Line(UP * 0.4, DOWN * 0.4, color=GRAY, stroke_width=1.5)
    card_s1 = VGroup(s1_tex, bar, flip_ge).arrange(RIGHT, buff=0.4)
    flip_le.move_to(flip_ge).set_opacity(0.0)
    card_s1.add(flip_le)

    ent_tex = MathTex(r"\mathbb{E}", r"\Big[", "h_{2}", r"\Big(", r"\tfrac{1}{2}\big(1+", r"T_{\rho}", "f",
                      r"\big)", r"\Big)", r"\Big]", r"\ge", "h_{2}", r"\Big(", r"\tfrac{1}{2}\big(1+",
                      r"|\rho|", r"\big)", r"\Big)", font_size=32, color=INK)
    ent_tex[5].set_color(BLUE)
    ent_tex[14].set_color(BLUE)
    ent_tex[6].set_color(CORAL)
    if ent_tex.width > 9.0:
        ent_tex.scale_to_fit_width(9.0)
    card_entropy = stack(ent_tex, Text(
        f"ridge: entropy gap of the example, natural-log units, heights ×{K}", font_size=20, color=GRAY))

    eq_tex = MathTex(r"\mathbb{E}", r"\big[", "S", "_{q}", "(", r"T_{\rho}", "f", ")", r"\big]", "=", "S",
                     "_{q}", "(", r"|\rho|", ")", r"\iff", r"\mathtt{IsDictator}", r"\,f",
                     font_size=32, color=INK)
    for i in (3, 11):
        eq_tex[i].set_color(GOLD)
    for i in (5, 13):
        eq_tex[i].set_color(BLUE)
    for i in (6, 17):
        eq_tex[i].set_color(CORAL)
    eq_tex[16].set_color(OLIVE)
    cond_tex = MathTex("0<", r"|\rho|", "<1", r",\quad", "q", r"\neq 1", font_size=28, color=GRAY)
    cond_tex[1].set_color(BLUE)
    cond_tex[4].set_color(GOLD)
    card_equality = stack(eq_tex, cond_tex)

    def cond_line(words, size):
        return VGroup(Text(words, font_size=size, color=GRAY),
                      MathTex(r"0<\rho<1", font_size=size * 1.35, color=GRAY)).arrange(RIGHT, buff=0.14)

    half_tex = MathTex("F", r"\big(", r"\tfrac{1}{2}", r"\big)", ">", "0", font_size=36, color=INK)
    half_tex[2].set_color(GOLD)
    card_half = stack(half_tex, cond_line(
        "from the libraries QStab and YuHalf  ·  balanced Boolean non-dictator,", 20))

    nine_tex = MathTex("F", "(", "9", ")", "<", "0", font_size=36, color=INK)
    nine_tex[2].set_color(GOLD)
    desc = VGroup(Text("exponential Descartes rule of signs", font_size=22, color=INK),
                  Text("(exp_descartes)", font="Consolas", font_size=22, color=INK)).arrange(RIGHT, buff=0.18)
    card_nine = stack(nine_tex, desc, cond_line(
        "schematic of the argument, not the argument  ·  balanced Boolean non-dictator,", 18))

    # ------------------------------------------------------------ 5.1 headline
    self.headline("Inside one small letter\nthere is a landscape.", hold=1.7, fade=0.8)
    self.until(5.0)

    # ------------------------------------------------------------ 5.2 the statement
    self.play(FadeIn(q_glow), FadeIn(dive), run_time=0.8)
    self.caption("What happens as this one small letter changes?")
    self.until(7.0)

    # ------------------------------------------------------------ 5.3 the dive
    self.caption("The exponent q: a dial from 1/2 to 9.")
    self.zoom_to(dive[3], zoom=3.0, run_time=2.8)
    self.play(q_glow.animate(rate_func=there_and_back).set_stroke(opacity=0.7), run_time=1.0)
    self.until(11.4)

    # ------------------------------------------------------------ 5.4 tilt into the bridge
    q_copy = dive[3].copy()
    self.add(q_copy)
    self.cam(center=self.at(0, 0, 0.3), phi=64, theta=-70, zoom=0.72, run_time=3.2, added=[
        FadeOut(dive, rate_func=seg(0.0, 0.35)), FadeOut(q_glow, rate_func=seg(0.0, 0.35)),
        ReplacementTransform(q_copy, q_axis, rate_func=seg(0.05, 0.6)),
        FadeIn(bridge, rate_func=seg(0.3, 0.7)), FadeIn(labels, rate_func=seg(0.4, 0.8)),
        Create(surface, lag_ratio=0.03, rate_func=seg(0.3, 1.0)),
    ])
    self.orbit(0.05)
    self.card(card_gap, run_time=0.5)
    self.caption("Inside q: the gap, majority's score minus the dictator's.")
    self.until(16.4)

    # ------------------------------------------------------------ 5.5 true size
    self.card(card_size, run_time=0.5)
    self.caption("Above the floor before q = 1, below it all the way to 9.")
    self.play(Create(markers), run_time=0.8)
    self.until(19.8)

    # ------------------------------------------------------------ 5.6 the seam q = 1
    self.card(card_s1, run_time=0.5)
    self.caption("At q = 1 the score is always 1: every function ties.")
    self.add(seam_glow)
    seam_glow.set_stroke(opacity=0.0)
    self.cam(center=self.at(X_ONE, 0, 1.0), phi=58, theta=-104, zoom=1.4, run_time=left(22.7), added=[
        Create(seam, rate_func=seg(0.3, 0.8)),
        seam_glow[0].animate(rate_func=seg(0.6, 1.0)).set_stroke(opacity=0.3),
        seam_glow[1].animate(rate_func=seg(0.6, 1.0)).set_stroke(opacity=0.12),
        flip_ge.animate(rate_func=seg(0.5, 0.7)).set_opacity(0.0),
        flip_le.animate(rate_func=seg(0.5, 0.7)).set_opacity(1.0),
    ])
    self.orbit(-0.05)
    self.until(23.8)

    # ------------------------------------------------------------ 5.7 the entropy ridge
    self.card(card_entropy, run_time=0.5)
    self.caption("At q = 1 the statement becomes Shannon entropy: Courtade–Kumar, balanced case.")
    self.play(Create(ridge), FadeIn(ridge_glow), run_time=1.6)
    self.until(28.0)

    # ------------------------------------------------------------ 5.8 the dictator's flat line
    self.card(card_equality, run_time=0.45)
    self.caption("Only a dictator lies flat on zero; majority touches it at edges and seam.",
                 run_time=0.35)
    self.add(edges)
    self.cam(center=self.at(0, 0, 0.9), phi=66, theta=-66, zoom=0.68, run_time=left(31.0), added=[
        Create(dict_line, rate_func=seg(0.1, 0.75)), FadeIn(dict_glow, rate_func=seg(0.5, 0.9)),
        edges.animate(rate_func=lambda t: there_and_back(float(np.clip((t - 0.55) / 0.45, 0, 1))))
        .set_stroke(opacity=1.0),
        seam.animate(rate_func=lambda t: there_and_back(float(np.clip((t - 0.55) / 0.45, 0, 1))))
        .set_stroke(width=9),
    ])
    self.orbit(0.08)
    self.until(32.0)

    # ------------------------------------------------------------ 5.9 left pillar
    self.card(card_half, run_time=0.45)
    self.caption("q = 1/2 was proved first, in its own two libraries.", run_time=0.35)
    self.play(GrowFromEdge(pil_left, IN), FadeIn(blocks), run_time=1.2)
    self.until(35.2)

    # ------------------------------------------------------------ 5.10 right pillar and thread
    self.card(card_nine, run_time=0.45)
    self.caption("Endpoint signs and a rule of signs fix everything between.", run_time=0.35)
    self.cam(center=self.at(1.0, 0, 1.1), phi=70, theta=-50, zoom=0.6, run_time=left(38.8), added=[
        GrowFromEdge(pil_right, IN, rate_func=seg(0.0, 0.45)),
        Create(thread, rate_func=seg(0.2, 0.92)), FadeIn(thread_glow, rate_func=seg(0.7, 1.0)),
    ])

    # ------------------------------------------------------------ 5.11 fold back into q
    self.orbit(0.08)
    self.card(None, run_time=0.3)
    self.caption("The whole landscape packs back into one small letter.", run_time=0.35)
    land_items = [q_axis, bridge, labels, surface, markers, seam, seam_glow, edges, ridge, ridge_glow,
                  dict_line, dict_glow, pil_left, pil_right, blocks, thread, thread_glow]
    land = VGroup(*land_items)
    self.cam(center=q_center, phi=0, theta=-90, zoom=3.0, run_time=left(41.8), added=[
        land.animate(rate_func=seg(0.0, 0.8)).scale(0.05, about_point=q_center).set_opacity(0.0),
        FadeIn(q_glow, rate_func=seg(0.55, 1.0)), FadeIn(dive, rate_func=seg(0.55, 1.0)),
    ])
    self.remove(land, *land_items)

    # ------------------------------------------------------------ 5.12 pull back
    self.caption("Everything up to 9 hangs on one sign: F(9) < 0.", run_time=0.3)
    self.pull_back(run_time=1.1)
    rest = 43.72 - self.now()
    if rest > 0.2:
        self.play(Indicate(dive[9], color=INK, scale_factor=1.5),
                  Indicate(dive[3], color=GOLD, scale_factor=1.5), run_time=min(0.5, rest))


# ----------------------------------------------------------------------
# Act 6: The last endpoint is cut into 37 slabs. (40 s)
# ----------------------------------------------------------------------
def act_06(self):
    # ------------------------------------------------------------ math_core
    N = 3
    CORNERS = list(itertools.product([1, -1], repeat=N))

    def expect(vals):
        return sum(vals) / 2 ** N

    def noise_kernel(rho, x, y):
        w = 1
        for a, b in zip(x, y):
            w = w * ((1 + rho) / 2 if a == b else (1 - rho) / 2)
        return w

    def noise_op(rho, f, x):
        return sum(noise_kernel(rho, x, y) * f(y) for y in CORNERS)

    def Sq(q, t):
        return max(0, (1 + t) / 2) ** q + max(0, (1 - t) / 2) ** q

    C9 = [math.comb(9, 2 * k) for k in range(1, 5)]

    def F9(t):
        return sum(c * t ** (2 * k) for k, c in zip(range(1, 5), C9))

    def h2(p):
        return 0 if p <= 0 or p >= 1 else -(p * math.log(p) + (1 - p) * math.log(1 - p))

    def dictator(x):
        return x[0]

    def majority(x):
        return 1 if sum(x) > 0 else -1

    RHO_DEMO = Fraction(3, 5)

    def gap(q, rho, f):
        return expect([Sq(q, noise_op(rho, f, x)) for x in CORNERS]) - Sq(q, rho)

    ENDPOINTS = [Fraction(a, b) for a, b in (
        (2, 5), (93, 200), (99, 200), (257, 500), (53, 100), (271, 500), (137, 250),
        (139, 250), (141, 250), (143, 250), (29, 50), (147, 250), (149, 250), (151, 250),
        (153, 250), (31, 50), (629, 1000), (637, 1000), (129, 200), (653, 1000),
        (661, 1000), (669, 1000), (169, 250), (687, 1000), (349, 500), (71, 100),
        (723, 1000), (369, 500), (189, 250), (389, 500))]
    ROOTS, SPLITS, LEAVES = 13772, 263006, 276778
    LEAF_KINDS = (230443, 25717, 20618)
    OUTER_LOW, OUTER_HIGH = 3, 5

    r = RHO_DEMO
    assert sum(majority(x) for x in CORNERS) == 0
    assert all(majority(x) in (1, -1) for x in CORNERS)
    assert all(any(majority(x) != s * x[i] for x in CORNERS) for i in range(N) for s in (1, -1))
    assert sum(noise_kernel(r, CORNERS[0], y) for y in CORNERS) == 1
    assert all(noise_op(r, dictator, x) == r * dictator(x) for x in CORNERS)
    assert noise_op(r, majority, (1, 1, 1)) == (3 * r - r ** 3) / 2
    assert noise_op(r, majority, (1, 1, -1)) == (r + r ** 3) / 2
    assert abs(gap(2, r, majority) - (r ** 6 - r ** 2) / 8) < 1e-12
    assert gap(1, r, majority) == 0
    assert abs(gap(0.5, float(r), dictator)) < 1e-12 and abs(gap(9, r, dictator)) < 1e-12
    assert all(abs(256 * Sq(9, t) - 1 - F9(t)) < 1e-9 for t in (0, 0.3, 0.6, 1))
    assert F9(0) == 0 and F9(1) == 255 and [str(c) for c in C9] == ["36", "126", "84", "9"]
    assert len(ENDPOINTS) == 30 and all(a < b for a, b in zip(ENDPOINTS, ENDPOINTS[1:]))
    assert ENDPOINTS[0] == Fraction(2, 5) and ENDPOINTS[-1] == Fraction(389, 500)
    assert ROOTS + SPLITS == LEAVES and sum(LEAF_KINDS) == LEAVES

    N_MID = len(ENDPOINTS) - 1
    N_SLABS = OUTER_LOW + OUTER_HIGH + N_MID
    widths = [b - a for a, b in zip(ENDPOINTS, ENDPOINTS[1:])]
    i_min = min(range(N_MID), key=lambda i: widths[i])
    THIN = widths[i_min]

    # ------------------------------------------------------------ geometry constants
    BOX_S = 7.0
    RULER_MAG = 4
    RULER_S = BOX_S * RULER_MAG
    R0, R1 = Fraction(3, 20), Fraction(15, 16)
    B1, V1 = Fraction(15, 16), Fraction(29, 32)
    W_LO, W_HI = Fraction(2, 5), Fraction(29, 32)
    RC = (R0 + R1) / 2
    assert RC == Fraction(87, 160)
    RUL_C = (ENDPOINTS[0] + ENDPOINTS[-1]) / 2
    assert RUL_C == Fraction(589, 1000)
    H = BOX_S * float(V1)
    YB0 = 0.4 - BOX_S * float(B1) / 2
    YB1 = YB0 + BOX_S * float(B1)
    XH = BOX_S * float(R1 - R0) / 2

    def P(rho, beta, v):
        return self.at(BOX_S * (float(rho) - float(RC)), YB0 + BOX_S * float(beta), BOX_S * float(v))

    def RX(e):
        return RULER_S * float(e - RUL_C)

    SLATE, DARK, DARK_L = "#8a9fb0", "#5a5955", "#8a8984"

    # ------------------------------------------------------------ helpers
    def cap_anims(text):
        anims = self._caption_out()
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        if words.width > 12.5:
            words.scale_to_fit_width(12.5)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        group = VGroup(plate, words)
        group.to_edge(DOWN, buff=0.35)
        new = self.fixed(group)
        self._cap = new
        return [FadeIn(new)] + anims

    def card_anims(body):
        anims = self._card_out()
        if body.width > 11.5:
            body.scale_to_fit_width(11.5)
        plate = SurroundingRectangle(body, buff=0.2, stroke_color=GRAY, stroke_width=1,
                                     fill_color=BG, fill_opacity=0.85)
        group = VGroup(plate, body)
        group.to_edge(UP, buff=0.3)
        new = self.fixed(group)
        self._card = new
        return anims + [FadeIn(new)]

    def tf(fr):
        return rf"\tfrac{{{fr.numerator}}}{{{fr.denominator}}}"

    def num(n):
        return f"{n:,}".replace(",", "{,}")

    def billboard(mob, point):
        mob.move_to(point)
        self.add_fixed_orientation_mobjects(mob)
        self.remove(mob)
        return mob

    # ------------------------------------------------------------ 6.1 headline
    self.headline(f"The last endpoint\nis cut into {N_SLABS} slabs.", hold=1.7, fade=0.8)
    self.until(5.0)

    # ------------------------------------------------------------ 6.2 F9
    cs = [str(c) for c in C9]
    f9 = MathTex("F", "_{9}", "(t)", "=", cs[0], r"\,t^{2}", "+", cs[1], r"\,t^{4}", "+",
                 cs[2], r"\,t^{6}", "+", cs[3], r"\,t^{8}", color=INK, font_size=48)
    f9[1].set_color(GOLD)
    for i in (2, 5, 8, 11, 14):
        f9[i].set_color(GRAY)
    s9 = min(9.5 / f9.width, 5.9 / VGroup(*f9[4:15]).width)
    f9.scale(s9).move_to(self.at(0, 1.4))
    shift = MathTex("=", "256", r"\,S", "_{9}", "(t)", "-", "1", color=INK, font_size=48)
    shift[3].set_color(GOLD)
    shift[4].set_color(GRAY)
    shift.scale(s9)
    shift.shift(np.array([f9[3].get_center()[0], f9.get_center()[1] - 0.9, 0.0]) - shift[0].get_center())

    self.caption(f"At q = {9} the score is one polynomial.", run_time=0.3)
    self.play(Write(f9), run_time=1.1)
    self.play(FadeIn(shift), run_time=0.6)
    self.remove(f9)
    self.add(*f9)
    self.until(7.8)

    # ------------------------------------------------------------ 6.3 zoom on coefficients
    gl = glow(VGroup(*[f9[i].copy() for i in (4, 7, 10, 13)]), INK)
    self.zoom_to(VGroup(*[f9[i].copy() for i in range(4, 15)]), zoom=2.2, run_time=1.3,
                 added=[dim(f9[i], 0.25) for i in range(4)] + [dim(shift, 0.25), FadeIn(gl)]
                 + cap_anims(f"{cs[0]}, {cs[1]}, {cs[2]}, {cs[3]}: binomial coefficients; the odd powers cancel."))
    self.until(10.4)

    # ------------------------------------------------------------ 6.4 pull back -> inequality
    ineq = MathTex(r"\mathbb{E}", r"\big[", "F", "_{9}", "(", r"T_{\rho}", "f", ")", r"\big]",
                   r"\le", "F", "_{9}", "(", r"|\rho|", ")", color=INK, font_size=56)
    ineq[3].set_color(GOLD)
    ineq[11].set_color(GOLD)
    ineq[5].set_color(BLUE)
    ineq[13].set_color(BLUE)
    ineq[6].set_color(CORAL)
    ineq.scale_to_fit_width(8.0).move_to(self.at(0, 0.4))
    self.pull_back(run_time=1.6, added=[
        ReplacementTransform(f9[0], ineq[2]), ReplacementTransform(f9[1], ineq[3]),
        *[FadeOut(f9[i]) for i in range(2, 15)], FadeOut(shift), FadeOut(gl),
        *[FadeIn(ineq[i]) for i in range(15) if i not in (2, 3)],
        *cap_anims(f"The whole range up to {9} rests on this one inequality.")])
    self.until(13.2)

    # ------------------------------------------------------------ 6.5 zoom into |rho|
    gl2 = glow(ineq[13].copy(), BLUE)
    self.zoom_to(ineq[13].get_center(), zoom=2.6, run_time=1.3,
                 added=[dim(ineq[i], 0.25) for i in range(15) if i != 13] + [FadeIn(gl2)]
                 + cap_anims("The correlation ρ: the proof cuts its range into slabs."))
    self.until(15.4)

    # ------------------------------------------------------------ 6.6 tilt: the box rises
    box = VGroup()
    for a in (R0, R1):
        for b in (0, B1):
            box.add(Line(P(a, b, 0), P(a, b, V1)))
    for b in (0, B1):
        for v in (0, V1):
            box.add(Line(P(R0, b, v), P(R1, b, v)))
    for a in (R0, R1):
        for v in (0, V1):
            box.add(Line(P(a, 0, v), P(a, B1, v)))
    box.set_stroke(GRAY, width=2)
    axes = VGroup(Line(P(R0, 0, 0), P(R1, 0, 0)).set_stroke(BLUE, width=5),
                  Line(P(R0, 0, 0), P(R0, B1, 0)).set_stroke(GRAY, width=4),
                  Line(P(R0, 0, 0), P(R0, 0, V1)).set_stroke(GRAY, width=4))
    box.add(axes)
    box0 = box.copy().stretch(0.002, 2, about_point=self.at(0, 0, 0))
    lab_rho = billboard(MathTex(r"\rho", color=BLUE, font_size=44), P(RC, 0, 0) + np.array([0.0, -0.7, -0.1]))
    lab_beta = billboard(MathTex(r"\beta", color=GRAY, font_size=40), P(R0, B1 / 2, 0) + np.array([-0.7, 0.0, -0.1]))
    lab_v = billboard(MathTex("v", color=GRAY, font_size=40), P(R0, 0, V1 / 2) + np.array([-0.5, -0.5, 0.0]))
    labels = [lab_rho, lab_beta, lab_v]

    card_mono = VGroup(lean_line("MonotoneQ9Strict", cw=0.2),
                       lean_line("expect (fun x => F9 (noiseOp ρ g x)) < F9 ρ", cw=0.17),
                       lean_line("balanced · Boolean · monotone · not a dictator · 0 < ρ < 1",
                                 cw=0.14, color=GRAY)).arrange(DOWN, buff=0.2)

    TH0, CZ, Z3 = -30, 3.2, 0.5
    self.cam(center=self.at(0, 0.4, CZ), phi=62, theta=TH0, zoom=Z3, run_time=2.6, added=[
        *[FadeOut(ineq[i]) for i in range(15)], FadeOut(gl2),
        Transform(box0, box), *[FadeIn(m) for m in labels],
        *cap_anims("Seven of the 13 statements reduce to this one strict inequality.")])
    self.orbit(-0.07)
    self.play(*card_anims(card_mono), run_time=0.6)
    self.until(19.4)

    # ------------------------------------------------------------ 6.7 the band
    def sheet(c, bmax):
        s = Surface(lambda u, w: P(u, w, float(c) - w * w),
                    u_range=[float(R0), float(R1)], v_range=[0.0, bmax],
                    resolution=(4, 16), fill_color=GOLD, fill_opacity=0.3,
                    stroke_width=0, checkerboard_colors=False)
        s.set_fill(GOLD, opacity=0.3)
        s.set_stroke(GOLD, width=0, opacity=0)
        return s

    b_lo = math.sqrt(W_LO)
    band = VGroup(sheet(W_LO, b_lo), sheet(W_HI, float(B1)))
    outline = [(b, float(W_HI) - b * b) for b in np.linspace(0.0, float(B1), 13)]
    outline += [(float(B1), 0.0)]
    outline += [(b, max(0.0, float(W_LO) - b * b)) for b in np.linspace(b_lo, 0.0, 9)]
    assert abs(outline[12][1] - 7 / 256) < 1e-12
    for a in (R0, R1):
        band.add(Polygon(*[P(a, b, v) for b, v in outline], fill_color=GOLD, fill_opacity=0.18,
                         stroke_color=GOLD, stroke_width=1.5, stroke_opacity=0.7))

    box_l1 = MathTex("D", "=", r"\big[\tfrac{3}{20},\tfrac{15}{16}\big]", r"\times",
                     r"\big[0,\tfrac{15}{16}\big]", r"\times", r"\big[0,\tfrac{29}{32}\big]",
                     r"\ni", "(", r"\rho", r",\beta,v", ")", color=INK, font_size=34)
    box_l1[2].set_color(BLUE)
    box_l1[9].set_color(BLUE)
    for i in (4, 6, 10):
        box_l1[i].set_color(GRAY)
    box_l2 = MathTex("W_{1}", "=", r"\beta^{2}+v", r"\in", r"\big[\tfrac{2}{5},\tfrac{29}{32}\big]",
                     color=GRAY, font_size=30)
    card_box = VGroup(box_l1, box_l2).arrange(DOWN, buff=0.18)
    self.play(*card_anims(card_box), FadeIn(band),
              *cap_anims("β and v are parameters of the paper, Section 4.7; not explained here."),
              run_time=1.4)
    self.until(22.8)

    # ------------------------------------------------------------ 6.8 the five plaques
    PW, PH = 1.7, 1.2

    def plaque(n, centre, across):
        rect = Rectangle(width=PW, height=PH, fill_color=GRAY, fill_opacity=0.22,
                         stroke_color=GRAY, stroke_width=1)
        t = Text(str(n), font_size=52, color=GRAY)
        g = VGroup(rect, t)
        g.rotate(PI / 2, axis=RIGHT)
        if across:
            g.rotate(PI / 2, axis=OUT)
        g.move_to(centre)
        return g

    ztop = H + 0.5 + PH / 2
    plaques = [plaque(1, self.at(-1.8, 0.4, ztop), False),
               plaque(2, self.at(-XH - 0.6, 0.4, H / 2), True),
               plaque(3, self.at(0.0, 0.4, ztop), False),
               plaque(4, self.at(1.8, 0.4, ztop), False),
               plaque(5, self.at(XH + 0.6, 0.4, H / 2), True)]
    cl1 = Text("exterior: Claims 1–5 · schematic placement", font_size=22, color=GRAY)
    cl2 = MathTex(r"\text{Claim 2: }", r"\rho", r"\in(0,\tfrac{3}{20}]", color=GRAY, font_size=30)
    cl5 = MathTex(r"\text{Claim 5: }", r"\rho", r"\in[\tfrac{15}{16},1]", color=GRAY, font_size=30)
    cl2[1].set_color(BLUE)
    cl5[1].set_color(BLUE)
    card_claims = VGroup(cl1, VGroup(cl2, cl5).arrange(RIGHT, buff=0.8)).arrange(DOWN, buff=0.18)
    self.play(LaggedStart(*[FadeIn(p, shift=IN * 0.5) for p in plaques], lag_ratio=0.2),
              *card_anims(card_claims),
              *cap_anims("Five exterior claims cover everything outside the box."),
              run_time=1.4)
    self.until(25.6)

    # ------------------------------------------------------------ 6.9 the walls
    wall_rects, wall_tops = [], []
    for e in ENDPOINTS:
        wall_rects.append(Polygon(P(e, 0, 0), P(e, B1, 0), P(e, B1, V1), P(e, 0, V1),
                                  fill_color=BLUE, fill_opacity=0.06, stroke_color=BLUE,
                                  stroke_width=1.2, stroke_opacity=0.55))
        wall_tops.append(Line(P(e, 0, V1), P(e, B1, V1)).set_stroke(BLUE, width=2.5))
    blocks = VGroup()
    numerals = []
    for a, b, n in ((R0, ENDPOINTS[0], OUTER_LOW), (ENDPOINTS[-1], R1, OUTER_HIGH)):
        pr = Prism(dimensions=[BOX_S * float(b - a), BOX_S * float(B1), H],
                   fill_color=GRAY, fill_opacity=0.14, stroke_width=0.5)
        pr.set_stroke(GRAY, width=0.5, opacity=0.5)
        pr.move_to(P((a + b) / 2, B1 / 2, V1 / 2))
        blocks.add(pr)
        numerals.append(billboard(Text(str(n), font_size=44, color=GRAY, weight=BOLD),
                                  P((a + b) / 2, 0, V1) + np.array([0.0, -0.3, 0.45])))
    cnt = MathTex(str(OUTER_LOW), "+", str(OUTER_HIGH), "+", str(N_MID), "=", str(N_SLABS),
                  color=INK, font_size=36)
    cnt[0].set_color(GRAY)
    cnt[2].set_color(GRAY)
    hi0 = OUTER_LOW + N_MID
    cnt2 = Text(f"outer: {OUTER_LOW} slabs (00–{OUTER_LOW - 1:02d}) and {OUTER_HIGH} slabs "
                f"({hi0}–{N_SLABS - 1});", font_size=20, color=GRAY)
    cnt3 = Text("their internal walls are not in the source, not drawn", font_size=20, color=GRAY)
    card_count = VGroup(cnt, cnt2, cnt3).arrange(DOWN, buff=0.12)
    self.play(*[dim(p, 0.15) for p in plaques], dim(band, 0.5),
              LaggedStart(*[AnimationGroup(FadeIn(wr, shift=IN * 0.8), FadeIn(wt, shift=IN * 0.8))
                            for wr, wt in zip(wall_rects, wall_tops)], lag_ratio=0.05),
              FadeIn(blocks), *[FadeIn(m) for m in numerals],
              *card_anims(card_count),
              *cap_anims(f"{N_SLABS} slabs along ρ; the {len(ENDPOINTS)} middle walls stand "
                         "at their exact fractions."),
              run_time=2.2)
    self.until(29.2)

    # ------------------------------------------------------------ 6.10 down to the ruler
    ticks = []
    for k, e in enumerate(ENDPOINTS):
        bright = k in (i_min, i_min + 1)
        ticks.append(Line(self.at(RX(e), -1.0), self.at(RX(e), -0.2))
                     .set_stroke(BLUE, width=4 if bright else 2))
    xa, xb = RX(ENDPOINTS[i_min]), RX(ENDPOINTS[i_min + 1])
    x_mid = (xa + xb) / 2
    strip = Polygon(self.at(xa, -1.0), self.at(xb, -1.0), self.at(xb, -0.2), self.at(xa, -0.2),
                    fill_color=BLUE, fill_opacity=0.35, stroke_width=0)
    baseline = Line(self.at(RX(ENDPOINTS[0]) - 0.2, -1.0), self.at(RX(ENDPOINTS[-1]) + 0.2, -1.0))
    baseline.set_stroke(GRAY, width=1.5)
    tag = MathTex(r"\rho", rf"\text{{ axis }}\times {RULER_MAG}\text{{ relative to the box}}",
                  color=GRAY, font_size=30)
    tag.scale_to_fit_height(0.17)
    tag.move_to(self.at(x_mid + 2.35 - tag.width / 2, 0.1))
    ruler_extra = VGroup(baseline, strip, glow(VGroup(ticks[i_min].copy(), ticks[i_min + 1].copy()), BLUE), tag)

    thin = MathTex(tf(ENDPOINTS[i_min + 1]), "-", tf(ENDPOINTS[i_min]), "=", tf(THIN),
                   color=INK, font_size=48)
    thin[0].set_color(BLUE)
    thin[2].set_color(BLUE)
    thin.scale_to_fit_width(2.6).move_to(self.at(x_mid, -1.7))

    self.cam(center=self.at(x_mid, -1.1, 0), phi=0, theta=-90, zoom=2.8, run_time=2.2, added=[
        *self._card_out(), FadeOut(band), *[FadeOut(p) for p in plaques], FadeOut(box0),
        *[FadeOut(m) for m in labels + numerals], FadeOut(blocks),
        *[FadeOut(wr) for wr in wall_rects],
        *[ReplacementTransform(wt, tk) for wt, tk in zip(wall_tops, ticks)],
        FadeIn(ruler_extra),
        *cap_anims(f"The thinnest slab is {THIN.numerator}/{THIN.denominator} wide; "
                   f"ruler magnified ×{RULER_MAG} along ρ.")])
    self.play(FadeIn(thin), run_time=0.4)
    self.until(33.0)

    # ------------------------------------------------------------ 6.11 the tiles
    N_TILES, COLS, ROWS, PITCH, SIDE = 400, 25, 16, 0.28, 0.24
    assert COLS * ROWS == N_TILES
    exact = [Fraction(N_TILES * k, LEAVES) for k in LEAF_KINDS]
    counts = [math.floor(x) for x in exact]
    order = sorted(range(3), key=lambda i: exact[i] - counts[i], reverse=True)
    for i in order[:N_TILES - sum(counts)]:
        counts[i] += 1
    assert sum(counts) == N_TILES
    LEAVES_PER_TILE = round(LEAVES / N_TILES)
    kinds = [GOLD] * counts[0] + [SLATE] * counts[1] + [DARK] * counts[2]
    random.Random(7).shuffle(kinds)
    cells = []
    for j in range(ROWS):
        for i in range(COLS):
            x = (i - (COLS - 1) / 2) * PITCH
            y = -0.5 + (j - (ROWS - 1) / 2) * PITCH
            sq = Square(side_length=SIDE, fill_color=kinds[j * COLS + i], fill_opacity=0.9, stroke_width=0)
            sq.move_to(self.at(x, y))
            cells.append((math.hypot(x, y + 0.5), sq))
    cells.sort(key=lambda c: c[0])
    tile_groups = [VGroup(*[c[1] for c in cells[k:k + 10]]) for k in range(0, N_TILES, 10)]

    lv1 = VGroup(Text("the repository reports:", font_size=20, color=GRAY),
                 MathTex(num(ROOTS), "+", num(SPLITS), "=", num(ROOTS + SPLITS), color=INK, font_size=32)
                 ).arrange(RIGHT, buff=0.25)
    lv2 = MathTex(num(LEAF_KINDS[0]), "+", num(LEAF_KINDS[1]), "+", num(LEAF_KINDS[2]), "=",
                  num(sum(LEAF_KINDS)), color=INK, font_size=28)
    lv2[0].set_color(GOLD)
    lv2[2].set_color(SLATE)
    lv2[4].set_color(DARK_L)
    lv3 = MathTex(r"\text{standard}", r"\ \cdot\ ", r"\text{low-}\beta", r"\ \cdot\ ", r"\text{excluded}",
                  color=GRAY, font_size=26)
    lv3[0].set_color(GOLD)
    lv3[2].set_color(SLATE)
    lv3[4].set_color(DARK_L)
    card_leaves = VGroup(lv1, lv2, lv3).arrange(DOWN, buff=0.12)

    self.pull_back(run_time=2.0, added=[
        FadeOut(thin), *[FadeOut(tk) for tk in ticks], FadeOut(ruler_extra),
        LaggedStart(*[FadeIn(g, scale=0.4) for g in tile_groups], lag_ratio=0.06),
        *card_anims(card_leaves),
        *cap_anims(f"Schematic: each tile stands for about {LEAVES_PER_TILE} leaves of the cover.")])
    self.until(37.95)

    # ------------------------------------------------------------ 6.12 shimmer
    self.play(LaggedStart(*[g.animate(rate_func=there_and_back).set_opacity(0.35) for g in tile_groups],
                          lag_ratio=0.04), run_time=0.75)


# ----------------------------------------------------------------------
# Act 7: What you must trust is one short page. (37 s)
# ----------------------------------------------------------------------
def act_07(self):
    # ------------------------------------------------------------ math_core
    N = 3
    CORNERS = list(itertools.product([1, -1], repeat=N))

    def expect(vals):
        return sum(vals) / 2 ** N

    def noise_kernel(rho, x, y):
        w = 1
        for a, b in zip(x, y):
            w = w * ((1 + rho) / 2 if a == b else (1 - rho) / 2)
        return w

    def noise_op(rho, f, x):
        return sum(noise_kernel(rho, x, y) * f(y) for y in CORNERS)

    def Sq(q, t):
        return max(0, (1 + t) / 2) ** q + max(0, (1 - t) / 2) ** q

    F9_COEFFS = [math.comb(9, 2 * k) for k in range(1, 5)]

    def F9(t):
        return sum(c * t ** (2 * k) for k, c in zip(range(1, 5), F9_COEFFS))

    def h2(p):
        if p <= 0 or p >= 1:
            return 0.0
        return -(p * math.log(p) + (1 - p) * math.log(1 - p))

    def dictator(x):
        return x[0]

    def majority(x):
        return 1 if sum(x) > 0 else -1

    RHO_DEMO = Fraction(3, 5)

    def gap(q, rho, f):
        return expect([Sq(q, noise_op(rho, f, x)) for x in CORNERS]) - Sq(q, rho)

    ENDPOINTS = [Fraction(a, b) for a, b in [
        (2, 5), (93, 200), (99, 200), (257, 500), (53, 100), (271, 500), (137, 250),
        (139, 250), (141, 250), (143, 250), (29, 50), (147, 250), (149, 250), (151, 250),
        (153, 250), (31, 50), (629, 1000), (637, 1000), (129, 200), (653, 1000),
        (661, 1000), (669, 1000), (169, 250), (687, 1000), (349, 500), (71, 100),
        (723, 1000), (369, 500), (189, 250), (389, 500)]]
    ROOTS, SPLITS, LEAVES = 13772, 263006, 276778
    LEAF_KINDS = (230443, 25717, 20618)
    FILES = (254, 579, 655388)
    LINES = (86961, 209100, 1781656575)
    BYTES = 182201996174
    KERNEL_CONSTANTS = 235382276

    r = RHO_DEMO
    assert sum(majority(x) for x in CORNERS) == 0
    assert all(majority(x) in (1, -1) for x in CORNERS)
    for i in range(N):
        assert any(majority(x) != x[i] for x in CORNERS)
        assert any(majority(x) != -x[i] for x in CORNERS)
    assert sum(noise_kernel(r, CORNERS[0], y) for y in CORNERS) == 1
    assert all(noise_op(r, dictator, x) == r * dictator(x) for x in CORNERS)
    assert noise_op(r, majority, (1, 1, 1)) == (3 * r - r ** 3) / 2
    assert noise_op(r, majority, (1, 1, -1)) == (r + r ** 3) / 2
    assert abs(gap(2, float(r), majority) - (float(r) ** 6 - float(r) ** 2) / 8) < 1e-12
    assert gap(1, r, majority) == 0
    assert abs(gap(4.5, float(r), dictator)) < 1e-12
    assert all(abs(256 * Sq(9, t) - 1 - F9(t)) < 1e-9 for t in (0.0, 0.3, 0.6, 1.0))
    assert F9(0) == 0 and F9(1) == 255
    assert len(ENDPOINTS) == 30 and ENDPOINTS[0] == Fraction(2, 5)
    assert ENDPOINTS[-1] == Fraction(389, 500)
    assert all(a < b for a, b in zip(ENDPOINTS, ENDPOINTS[1:]))
    assert ROOTS + SPLITS == LEAVES and sum(LEAF_KINDS) == LEAVES
    assert sum(FILES) == 656221 and sum(LINES) == 1781952636

    H0_NAMES = ['YuBalancedCKBounded', 'YuBalancedCKBoundedEq', 'YuQHalfToOneBounded',
                'YuQHalfToOneBoundedEq', 'YuQOneToTwoBounded', 'YuQOneToTwoBoundedEq']
    H12_NAMES = ['YuQ9AtNineBoolean', 'YuQ9AtNineBounded', 'YuQ9AtNineBoundedEq',
                 'YuQ9Interval29Boolean', 'YuQ9Interval19Boolean', 'YuQ9Interval19Bounded',
                 'YuQ9Interval19BoundedEq']
    N_PROPS = len(H0_NAMES) + len(H12_NAMES)
    N_HALF = 9
    N_SLABS_MID = len(ENDPOINTS) - 1
    N_GATES = 1 + N_SLABS_MID
    assert N_PROPS == 13 and N_SLABS_MID == 29 and N_GATES == 30

    rng = random.Random(11)

    # ------------------------------------------------------------ 7.1 headline
    self.headline("What you must trust\nis one short page.", hold=1.7, fade=0.8)
    self.until(5.0)

    # ------------------------------------------------------------ objects: pages
    page_c = self.at(-2.6, 0.2, 0)
    sheet = Rectangle(width=4.6, height=6.4, stroke_color=GRAY, stroke_width=1,
                      fill_color=INK, fill_opacity=0.92).move_to(page_c)
    bars = []
    pitch = 0.44
    top_y = pitch * (N_PROPS - 1) / 2
    for k, name in enumerate(H0_NAMES + H12_NAMES):
        bar = RoundedRectangle(width=4.0, height=0.36, corner_radius=0.08, stroke_width=0,
                               fill_color=OLIVE, fill_opacity=1.0)
        bar.move_to(page_c + UP * (top_y - pitch * k))
        label = lean_line(name, cw=0.155, color=BG)
        label.shift(bar.get_left() + RIGHT * 0.16)
        bars.append(VGroup(bar, label))
    page = VGroup(sheet, *bars)

    sheet2 = Rectangle(width=2.6, height=3.6, stroke_color=GRAY, stroke_width=1,
                       fill_color=INK, fill_opacity=0.8)
    bars2 = VGroup(*[
        RoundedRectangle(width=2.0, height=0.22, corner_radius=0.05, stroke_width=0,
                         fill_color=OLIVE, fill_opacity=1.0).shift(UP * (0.34 * ((N_HALF - 1) / 2 - k)))
        for k in range(N_HALF)])
    page2 = VGroup(sheet2, bars2).move_to(self.at(-5.4, 1.4, -0.05))
    page2.set_z_index(-1)

    # ------------------------------------------------------------ 7.2 the page
    self.caption(f"YuQ9/Spec.lean: 245 lines as verified, {N_PROPS} propositions.",
                 run_time=0.6, added=[FadeIn(sheet)])
    self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in bars], lag_ratio=0.12),
              run_time=2.2)
    self.until(9.4)

    # ------------------------------------------------------------ 7.3 zoom on names
    self.caption(f"Each headline theorem's type is literally one of these {N_PROPS} statements.",
                 run_time=0.3)
    target = VGroup(*bars[0:7]).get_center() + DOWN * 0.18
    self.zoom_to(target, zoom=2.2, run_time=1.2)
    self.until(11.6)

    # ------------------------------------------------------------ 7.4 second page
    self.caption(f"A second page, YuHalf/Spec.lean, holds {N_HALF} propositions for q = 1/2.",
                 run_time=0.3)
    self.pull_back(run_time=1.3, added=[FadeIn(page2, shift=RIGHT * 3.0)])
    self.until(13.4)

    # ------------------------------------------------------------ objects: cloud + assembly
    quota = [240 * k / LEAVES for k in LEAF_KINDS]
    counts = [int(math.floor(v)) for v in quota]
    order = sorted(range(3), key=lambda i: quota[i] - counts[i], reverse=True)
    for i in order[:240 - sum(counts)]:
        counts[i] += 1
    assert sum(counts) == 240
    kind_cols = [GOLD, "#8a9fb0", "#5a5955"]
    cols = [kind_cols[i] for i in range(3) for _ in range(counts[i])]
    rng.shuffle(cols)
    cloud = VGroup()
    for col in cols:
        p = self.at(rng.uniform(-4.0, 5.0), rng.uniform(3.0, 5.6), rng.uniform(2.4, 4.0))
        sq = Square(side_length=0.22, stroke_width=0, fill_color=col, fill_opacity=0.85)
        sq.rotate(PI / 2, axis=RIGHT).move_to(p)
        cloud.add(sq)

    ring_c = self.at(0.6, 2.2, 1.6)
    node_p = self.at(-0.6, 1.2, 0.9)
    back_top = self.at(0.5, 4.8, 3.6)
    nrm = back_top - ring_c
    nrm = nrm / np.linalg.norm(nrm)
    axis = np.cross(OUT, nrm)
    axis = axis / np.linalg.norm(axis)
    vdir = np.cross(nrm, axis)

    def make_ring(width, opacity):
        c = Circle(radius=0.45, stroke_color=INK, stroke_width=width, stroke_opacity=opacity)
        c.rotate(math.acos(nrm[2]), axis=axis, about_point=ORIGIN)
        c.move_to(ring_c)
        return c

    ring = VGroup(make_ring(16, 0.12), make_ring(10, 0.3), make_ring(5, 1.0))
    node = VGroup(Dot3D(node_p, radius=0.2, color=INK, resolution=(6, 6)).set_opacity(0.25),
                  Dot3D(node_p, radius=0.12, color=INK, resolution=(6, 6)))
    backbone = VMobject(stroke_color=OLIVE, stroke_width=8)
    backbone.set_points_as_corners([back_top, ring_c, node_p])
    threads = VGroup()
    for k in range(N_SLABS_MID):
        a = TAU * k / N_SLABS_MID
        start = self.at(-3.5 + 8.0 * k / (N_SLABS_MID - 1), rng.uniform(3.8, 5.4),
                        rng.uniform(2.8, 3.9))
        through = ring_c + 0.3 * (math.cos(a) * axis + math.sin(a) * vdir)
        th = VMobject(stroke_color=INK, stroke_width=1.5, stroke_opacity=0.7)
        th.set_points_as_corners([start, through, node_p])
        threads.add(th)
    assert len(threads) == N_SLABS_MID
    fan = VGroup(*[Line(node_p, b[0].get_right(), stroke_color=OLIVE, stroke_width=1.5)
                   for b in bars])
    assert len(fan) == N_PROPS
    assembly = VGroup(backbone, threads, ring, node, fan)

    # cards
    gate_tex = MathTex(str(1), "+", str(N_SLABS_MID), "=", str(N_GATES), font_size=36, color=INK)
    gate_tex[0].set_color(OLIVE)
    gate_words = Text("gate runs", font_size=24, color=INK)
    gate_l1 = VGroup(gate_tex, gate_words).arrange(RIGHT, buff=0.25)
    gate_l2 = lean_line("all13Headlines_of_remaining_slabs", cw=0.2, color=INK)
    gate_l3 = Text("single-term assembly not elaborated: needs more than 220 GiB"
                   " · cloud and threads: schematic", font_size=20, color=GRAY)
    card_gate = VGroup(gate_l1, gate_l2, gate_l3).arrange(DOWN, buff=0.2)

    soft_gold = interpolate_color(ManimColor(GOLD), ManimColor(INK), 0.5)
    scale_l1 = Text(f"the repository reports: {sum(FILES):,} .lean files · {sum(LINES):,} lines"
                    f" · {BYTES / 2 ** 30:.1f} GiB", font_size=22, color=INK)
    scale_l2 = Text(f"{KERNEL_CONSTANTS:,} kernel constants · no sorry · propext,"
                    " Classical.choice, Quot.sound", font_size=20, color=INK)
    scale_l3 = Text("machine-checked in Lean 4, as the authors report", font_size=24,
                    color=soft_gold)
    card_scale = VGroup(scale_l1, scale_l2, scale_l3).arrange(DOWN, buff=0.2)

    # ------------------------------------------------------------ 7.5 tilt into 3D
    self.caption(f"As reported: one backbone and {N_SLABS_MID} slab runs, each gated separately.",
                 run_time=0.3)
    self.cam(center=self.at(-0.4, 2.2, 2.6), phi=60, theta=-62, zoom=0.7, run_time=2.4, added=[
        LaggedStart(*[FadeIn(s) for s in cloud], lag_ratio=0.01),
        Create(backbone),
        LaggedStart(*[Create(t) for t in threads], lag_ratio=0.04),
        FadeIn(ring), FadeIn(node),
        LaggedStart(*[Create(l) for l in fan], lag_ratio=0.05),
    ])
    self.orbit(rate=0.08)
    self.card(card_gate, run_time=0.5)
    self.until(17.4)

    # ------------------------------------------------------------ 7.6 orbit, pulses
    self.caption(f"Assembled in {N_GATES} separately checked parts; never loaded as one Lean term.",
                 run_time=0.3)
    self.card(card_scale, run_time=0.5)
    flashes = [ShowPassingFlash(t.copy().set_stroke(INK, width=4, opacity=1.0), time_width=0.4)
               for t in threads]
    self.play(LaggedStart(*flashes, lag_ratio=0.12), run_time=3.6)
    self.until(22.2)

    # ------------------------------------------------------------ objects: final statement
    lower = MathTex("S", "_{q}", "(", r"|\rho|", ")", r"\le", r"\mathbb{E}", r"\big[", "S", "_{q}",
                    "(", r"T_{\rho}", "f", ")", r"\big]", r"\qquad q", r"\in[\tfrac{1}{2},1]",
                    font_size=48, color=INK)
    for i in (1, 9, 15, 16):
        lower[i].set_color(GOLD)
    for i in (3, 11):
        lower[i].set_color(BLUE)
    lower[12].set_color(CORAL)
    upper = MathTex(r"\mathbb{E}", r"\big[", "S", "_{q}", "(", r"T_{\rho}", "f", ")", r"\big]",
                    r"\le", "S", "_{q}", "(", r"|\rho|", ")", r"\qquad q", r"\in[1,9]",
                    font_size=48, color=INK)
    for i in (3, 11, 15, 16):
        upper[i].set_color(GOLD)
    for i in (5, 13):
        upper[i].set_color(BLUE)
    upper[6].set_color(CORAL)
    equality = MathTex(r"\text{equality}", r"\iff", "f", "=", r"\pm x_{i}", r"\qquad 0<",
                       r"|\rho|", "<1,", r"\;q", r"\neq 1", font_size=48, color=INK)
    equality[2].set_color(CORAL)
    equality[4].set_color(OLIVE)
    equality[6].set_color(BLUE)
    equality[8].set_color(GOLD)
    for i in (5, 7, 9):
        equality[i].set_color(GRAY)
    for k, line in enumerate((lower, upper, equality)):
        if line.width > 9.0:
            line.scale_to_fit_width(9.0)
        line.move_to(self.at(-0.8, 0.6 + 1.1 * (1 - k), 0))
    final = VGroup(lower, upper, equality)

    cc = self.at(5.6, 0.6, 0.6)
    h = 0.6
    wire = VGroup()
    for sx, sy in itertools.product((-1, 1), repeat=2):
        wire.add(Line(cc + h * np.array([sx, sy, -1]), cc + h * np.array([sx, sy, 1])))
        wire.add(Line(cc + h * np.array([-1, sx, sy]), cc + h * np.array([1, sx, sy])))
        wire.add(Line(cc + h * np.array([sx, -1, sy]), cc + h * np.array([sx, 1, sy])))
    wire.set_stroke(GRAY, width=2)
    lit = Polygon(*[cc + h * np.array(v) for v in ((0, -1, 1), (1, -1, 1), (1, 1, 1), (0, 1, 1))],
                  stroke_width=0, fill_color=OLIVE, fill_opacity=0.8)
    dark = Polygon(*[cc + h * np.array(v) for v in ((-1, -1, 1), (0, -1, 1), (0, 1, 1), (-1, 1, 1))],
                   stroke_width=0, fill_color=BG, fill_opacity=0.9)
    dots = VGroup()
    for x in CORNERS:
        d = Dot3D(cc + h * np.array(x, dtype=float), radius=0.08, color=OLIVE, resolution=(6, 6))
        if dictator(x) < 0:
            d.set_opacity(0.35)
        dots.add(d)
    mini = VGroup(dark, lit, wire, dots)

    # ------------------------------------------------------------ 7.7 return to the floor
    self.stop_orbit()
    self.caption("The huge part is certificates; the statement is small.", run_time=0.3)
    early = squish_rate_func(smooth, 0.0, 0.55)
    old_card, self._card = self._card, None
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=2.0, added=[
        *([FadeOut(old_card, rate_func=early)] if old_card is not None else []),
        FadeOut(cloud, rate_func=early), FadeOut(assembly, rate_func=early),
        FadeOut(page, rate_func=early), FadeOut(page2, rate_func=early),
        Write(lower, rate_func=squish_rate_func(smooth, 0.45, 0.85)),
        Write(upper, rate_func=squish_rate_func(smooth, 0.5, 0.92)),
        Write(equality, rate_func=squish_rate_func(smooth, 0.55, 1.0)),
        FadeIn(mini, rate_func=squish_rate_func(smooth, 0.5, 1.0)),
    ])
    self.until(25.2)

    # ------------------------------------------------------------ 7.8 zoom into +-x_i
    self.caption("Only a single coordinate, or its negative, ties.", run_time=0.3)
    halo = glow(equality[4], OLIVE)
    others = [lower, upper] + [equality[i] for i in range(len(equality)) if i != 4]
    self.add(halo)
    halo.set_stroke(opacity=0)
    halo_on = glow(equality[4], OLIVE)
    self.zoom_to(equality[4], zoom=2.4, run_time=1.2,
                 added=[dim(m, 0.25) for m in others] + [Transform(halo, halo_on)])
    self.until(27.4)

    # ------------------------------------------------------------ 7.9 pull back, conditions
    cap_words = Text("The conditions matter:", slant=ITALIC, font_size=30, color=INK)
    cap_tex = MathTex("0<", r"|\rho|", "<1", r"\ \text{ and }\ ", "q", r"\neq 1",
                      font_size=38, color=INK)
    cap_tex[1].set_color(BLUE)
    cap_tex[4].set_color(GOLD)
    cap_body = VGroup(cap_words, cap_tex).arrange(RIGHT, buff=0.3)
    cap_plate = Rectangle(width=cap_body.width + 0.3, height=cap_body.height + 0.3,
                          stroke_width=0, fill_color=BG, fill_opacity=0.8).move_to(cap_body)
    cap_new = VGroup(cap_plate, cap_body).to_edge(DOWN, buff=0.35)
    cap_old = self._caption_out()
    self.fixed(cap_new)
    self._cap = cap_new
    pulse = VGroup(*[glow(equality[i], equality[i].get_color(), widths=((6, 0.5), (12, 0.25)))
                     for i in range(5, 10)])
    self.pull_back(run_time=1.2, added=[dim(m, 1.0) for m in others] + cap_old + [
        FadeIn(cap_new), FadeOut(halo),
        FadeIn(pulse, rate_func=squish_rate_func(there_and_back, 0.3, 1.0)),
    ])
    self.remove(pulse)
    self.until(28.6)

    # ------------------------------------------------------------ 7.10 final card
    self.caption(None, run_time=0.5, added=[FadeOut(final), FadeOut(mini)])
    lines = VGroup(
        Text("A. Javanmard, V. Mirrokni, D. P. Woodruff · arXiv:2612.11578",
             font_size=28, color=INK),
        Text("Lean 4 + Mathlib · v1.0.0 · 9 December 2026 · Apache-2.0"
             " · Copyright Google LLC", font_size=23, color=INK),
        Text("machine-checked in Lean 4, as the authors report", font_size=36, color=INK),
        VGroup(
            Text("This film shows the statement, one computed example and the shape of the proof.",
                 font_size=23, color=GRAY),
            Text("It proves nothing and did not re-check the Lean code.",
                 font_size=23, color=GRAY),
        ).arrange(DOWN, buff=0.14),
        Text("range: q in [1/2, 9], balanced functions only", font_size=23, color=GRAY),
        Text("github.com/google-research/symmetric-q-stability-lean", font_size=20, color=GRAY),
    ).arrange(DOWN, buff=0.36)
    if lines.width > 12.5:
        lines.scale_to_fit_width(12.5)
    lines.move_to(ORIGIN)
    plate = RoundedRectangle(width=lines.width + 0.9, height=lines.height + 0.8,
                             corner_radius=0.2, stroke_color=GRAY, stroke_width=1,
                             fill_color=BG, fill_opacity=0.85).move_to(lines)
    final_card = VGroup(plate, lines)
    self.fixed(final_card)
    for k, line in enumerate(lines):
        anims = [FadeIn(line, shift=UP * 0.1)]
        if k == 0:
            anims.insert(0, FadeIn(plate))
        self.play(*anims, run_time=0.55)
    self.until(35.8)


class OneVoiceOnTheCubeJourney(MythosKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06, 7: act_07}
