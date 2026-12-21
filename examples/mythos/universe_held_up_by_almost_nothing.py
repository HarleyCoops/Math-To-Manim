"""FrontierDeSitterJourney: a Mythos film in 8 acts, 236 s.

Prompt: Make a visually stunning 3D film about the new paper "A Frontier de Sitter model in M theory" by G. 

Written act by act by the Mythos chain (mythos.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'FrontierDeSitterJourney', 'palette': {'background': '#07080f', 'text': '#e6ebf2', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'At every point of space hides a tiny seven-dimensional shape', 'seconds': 22.0}, {'n': 2, 'title': 'A torus that twists as it travels', 'seconds': 27.0}, {'n': 3, 'title': 'Three giant energies are one perfect square', 'seconds': 34.0}, {'n': 4, 'title': 'A finite space has quantum vacuum energy. Here it is negative.', 'seconds': 27.0}, {'n': 5, 'title': 'Plus, minus, plus: a well', 'seconds': 39.0}, {'n': 6, 'title': 'The landscape is a canyon', 'seconds': 30.0}, {'n': 7, 'title': 'Does it hold?', 'seconds': 25.0}, {'n': 8, 'title': 'Almost nothing. Positive. In a well.', 'seconds': 32.0}]}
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
import random


# ----------------------------------------------------------------------
# Act 1: At every point of space hides a tiny seven-dimensional shape (22 s)
# ----------------------------------------------------------------------
def act_01(self):
    rng = random.Random(1)
    S = np.array(self.S, dtype=float)

    STEEL = "#9fb3c8"
    TEAL = "#1f7f86"
    VIOLET_HAZE = "#5b3fa8"
    WARM = "#c97a4a"
    BALL_GRAY = "#aeb6c2"
    FLOOR_FILL = "#0a0d18"

    # ------------------------------------------------------------ trackers
    clock = ValueTracker(0.0)
    clock.add_updater(lambda m, dt: m.increment_value(dt))
    appear = ValueTracker(0.0)      # lattice build, 0 -> 1
    appear_on = [False]

    def appear_step(m, dt):
        if appear_on[0] and m.get_value() < 1.0:
            m.set_value(min(1.0, m.get_value() + dt / 2.6))

    appear.add_updater(appear_step)
    run = ValueTracker(0.0)         # the runaway, 0 -> 1
    stretch = ValueTracker(0.0)     # floor stretch, 0 -> 1 (3 percent)
    spin = ValueTracker(0.0)        # dial needle turns (1 = two full turns)
    kick = ValueTracker(0.0)        # parallax shift of the near stars
    mix = ValueTracker(0.0)         # curve form 1 -> form 2
    bx = ValueTracker(-4.6)         # ball x on the curve
    bop = ValueTracker(0.0)         # ball opacity
    self.add(clock, appear, run, stretch, spin, kick, mix, bx, bop)

    BREATH_T = 1.6

    def breath():
        return 1.0 + 0.08 * math.sin(TAU * clock.get_value() / BREATH_T)

    # ------------------------------------------------------------ background (frame coordinates)
    AW, AH = 16.0, 9.5

    def make_stars(n, rmin, rmax, omin, omax, tints):
        g = VGroup()
        for _ in range(n):
            col = rng.choice(tints)
            d = Dot(point=ORIGIN, radius=rng.uniform(rmin, rmax), color=col,
                    fill_opacity=rng.uniform(omin, omax))
            d.c0 = np.array([rng.uniform(-AW / 2, AW / 2), rng.uniform(-AH / 2, AH / 2), 0.0])
            d.base = d.points.copy()
            d.points = d.base + d.c0
            g.add(d)
        return g

    def star_updater(speed, use_kick):
        def upd(g):
            off = speed * clock.get_value() + (kick.get_value() if use_kick else 0.0)
            for d in g:
                x = (d.c0[0] + off + AW / 2) % AW - AW / 2
                d.points = d.base + np.array([x, d.c0[1] + 0.3 * off * 0.0, 0.0])
        return upd

    stars_far = make_stars(90, 0.012, 0.03, 0.25, 0.6, [INK])
    stars_near = make_stars(35, 0.03, 0.05, 0.5, 0.85, [INK, INK, INK, "#7fd6d0", "#f0c8a0"])

    haze = VGroup()
    for (cx, cy, w, h, col) in [(-4.6, 2.4, 11.5, 7.5, VIOLET_HAZE),
                                (4.8, -2.0, 11.5, 7.5, TEAL),
                                (0.0, 4.3, 17.0, 1.8, WARM),
                                (-6.5, -3.4, 6.0, 3.6, VIOLET_HAZE)]:
        for k in (1.0, 0.72, 0.45):
            e = Ellipse(width=w * k, height=h * k, stroke_width=0, fill_color=col, fill_opacity=0.035)
            e.move_to(np.array([cx, cy, 0.0]))
            e.base = e.points.copy()
            e.cen = np.array([cx, cy, 0.0])
            haze.add(e)

    def haze_upd(g):
        k = 1.0 + 0.02 * (1.0 - math.cos(TAU * clock.get_value() / 6.0))
        for e in g:
            e.points = e.cen + k * (e.base - e.cen)

    self.add_fixed_in_frame_mobjects(stars_far, haze, stars_near)
    stars_far.add_updater(star_updater(0.02, False))
    stars_near.add_updater(star_updater(0.07, True))
    haze.add_updater(haze_upd)

    # ------------------------------------------------------------ tilt / stretch of floor and lattice
    TIP = 8.0 * DEGREES

    def G(points):
        q = (np.asarray(points, dtype=float) - S) * (1.0 + 0.03 * stretch.get_value())
        th = TIP * run.get_value()
        c, s = math.cos(th), math.sin(th)
        out = q.copy()
        out[..., 0] = q[..., 0] * c + q[..., 2] * s
        out[..., 2] = -q[..., 0] * s + q[..., 2] * c
        return out + S

    # ------------------------------------------------------------ a1_floor
    SP = 1.9
    cols, rows = 7, 5
    centres = [np.array([(i - (cols - 1) / 2) * SP, (j - (rows - 1) / 2) * SP, 0.0])
               for j in range(rows) for i in range(cols)]

    floor = VGroup()
    slab = Rectangle(width=16.0, height=11.0, stroke_color=TEAL, stroke_width=2.5, stroke_opacity=0.5,
                     fill_color=FLOOR_FILL, fill_opacity=0.5)
    slab.move_to(S)
    floor.add(slab)
    for r in (3.4, 2.3, 1.2):
        floor.add(Circle(radius=r, stroke_width=0, fill_color=TEAL, fill_opacity=0.06).move_to(S))
    for k in range(-4, 5):
        floor.add(Line(self.at(k * SP, -5.5), self.at(k * SP, 5.5), stroke_color="#3fb6bd",
                       stroke_width=1.5, stroke_opacity=0.22))
    for k in range(-2, 3):
        floor.add(Line(self.at(-8.0, k * SP), self.at(8.0, k * SP), stroke_color="#3fb6bd",
                       stroke_width=1.5, stroke_opacity=0.22))
    for c in centres:
        floor.add(Circle(radius=0.6, stroke_width=0, fill_color=STEEL, fill_opacity=0.07).move_to(S + c))
    for m in floor:
        m.base = m.points.copy()

    def floor_upd(g):
        for m in g:
            m.points = G(m.base)

    # ------------------------------------------------------------ a1_lattice
    KR, Kr, HOVER = 0.36, 0.15, 0.45
    tt = np.linspace(0.0, TAU, 49)
    knot = np.stack([(KR + Kr * np.cos(3 * tt)) * np.cos(2 * tt),
                     (KR + Kr * np.cos(3 * tt)) * np.sin(2 * tt),
                     Kr * np.sin(3 * tt)], axis=1)
    order = sorted(range(len(centres)), key=lambda i: (np.linalg.norm(centres[i]), i))
    rank = {i: k for k, i in enumerate(order)}
    LAG = 0.05 * (len(centres) - 1)

    lattice = VGroup()
    for i, c in enumerate(centres):
        tint = interpolate_color(ManimColor('#5fd8dc'), ManimColor('#b79bff'), (c[0] + 5.7) / 11.4)
        core = VMobject(stroke_color=tint, stroke_width=5)
        core.set_points_smoothly([*knot])
        halo = core.copy().set_stroke(tint, width=14, opacity=0.25)
        pair = VGroup(halo, core)
        pair.local = core.points.copy()
        pair.c0 = S + c + np.array([0.0, 0.0, HOVER])
        pair.lag = LAG * rank[i] / (len(centres) - 1)
        pair.phase = rng.uniform(0.0, TAU)
        lattice.add(pair)

    def lattice_upd(g):
        b = breath()
        r = run.get_value()
        a = appear.get_value() * (1.0 + LAG)
        t = clock.get_value()
        for pair in g:
            ap = min(1.0, max(0.0, a - pair.lag))
            ap = ap * ap * (3 - 2 * ap)
            sc = b * (1.0 + 1.3 * r) * (0.3 + 0.7 * ap)
            op = ap * (1.0 - 0.75 * r)
            ang = 0.5 * t + pair.phase
            ca, sa = math.cos(ang), math.sin(ang)
            loc = pair.local
            rot = np.stack([loc[:, 0] * ca - loc[:, 1] * sa, loc[:, 0] * sa + loc[:, 1] * ca, loc[:, 2]], axis=1)
            pts = G(pair.c0 + sc * rot)
            pair[0].points = pts
            pair[1].points = pts.copy()
            pair[0].set_stroke(opacity=0.2 * op)
            pair[1].set_stroke(opacity=op)

    lattice_upd(lattice)
    lattice.add_updater(lattice_upd)

    # ------------------------------------------------------------ a1_dial
    DC = self.at(0.9, 0.0, 0.9)
    DR = 0.45
    arc = Arc(radius=DR, start_angle=-30 * DEGREES, angle=240 * DEGREES, stroke_color=INK, stroke_width=3)
    arc_glow = arc.copy().set_stroke(INK, width=9, opacity=0.18)
    dial_static = VGroup(arc_glow, arc)
    dial_static.rotate(90 * DEGREES, axis=RIGHT, about_point=ORIGIN).shift(DC)
    needle = Line(DC, DC + np.array([0.0, 0.0, 0.4]), stroke_color=INK, stroke_width=4)
    hub = Dot(point=ORIGIN, radius=0.05, color=INK).rotate(90 * DEGREES, axis=RIGHT, about_point=ORIGIN).shift(DC)
    dial = VGroup(dial_static, needle, hub)

    def dial_upd(g):
        a = 90 * DEGREES + 50 * DEGREES * math.sin(TAU * clock.get_value() / BREATH_T) * (1.0 - run.get_value())
        a += 2 * TAU * spin.get_value()
        needle.put_start_and_end_on(DC, DC + 0.4 * np.array([math.cos(a), 0.0, math.sin(a)]))

    dial.add_updater(dial_upd)

    # ------------------------------------------------------------ a1_curve (schematic)
    CY = 2.2
    ZERO_Z = 0.6
    DIP_X, DIP_Z = -0.5, 1.3
    BAR_X, BAR_Z = 1.4, 2.0
    FAR_Z = 0.7

    def f1(x):
        return 0.8 + 2.4 * math.exp(-0.5 * (x + 5.0))

    def f2(x):
        if x <= DIP_X:
            return DIP_Z + (3.4 - DIP_Z) * ((DIP_X - x) / (DIP_X + 5.0)) ** 2.2
        if x <= BAR_X:
            u = (x - DIP_X) / (BAR_X - DIP_X)
            return DIP_Z + (BAR_Z - DIP_Z) * u * u * (3 - 2 * u)
        u = (x - BAR_X) / (5.0 - BAR_X)
        return BAR_Z - (BAR_Z - FAR_Z) * u * u * (3 - 2 * u)

    xs = np.linspace(-5.0, 5.0, 101)

    def make_curve(f):
        core = VMobject(stroke_color=INK, stroke_width=7)
        core.set_points_as_corners([self.at(x, CY, f(x)) for x in xs])
        halo = core.copy().set_stroke(INK, width=16, opacity=0.18)
        return VGroup(halo, core)

    curve = make_curve(f1)
    curve2 = make_curve(f2)

    zero_plane = Rectangle(width=10.0, height=0.5, stroke_color="#5fd0d8", stroke_width=2.5,
                           stroke_opacity=0.9, fill_color=TEAL, fill_opacity=0.45)
    zero_plane.move_to(self.at(0.0, CY, ZERO_Z))

    bracket = VGroup(
        Line(self.at(DIP_X, CY, ZERO_Z), self.at(DIP_X, CY, DIP_Z)),
        Line(self.at(DIP_X - 0.16, CY, ZERO_Z), self.at(DIP_X + 0.16, CY, ZERO_Z)),
        Line(self.at(DIP_X - 0.16, CY, DIP_Z - 0.06), self.at(DIP_X + 0.16, CY, DIP_Z - 0.06)),
    ).set_stroke(INK, width=3)

    # ------------------------------------------------------------ a1_ball (gray)
    BR = 0.16
    ball = Sphere(radius=BR, resolution=(8, 8))
    ball.set_stroke(width=0)
    for face in ball:
        face.shade_in_3d = False
    ball_c = [np.zeros(3)]
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def ball_pos():
        x = bx.get_value()
        m = mix.get_value()
        return self.at(x, CY, (1 - m) * f1(x) + m * f2(x) + BR + 0.04)

    def ball_upd(b):
        p = ball_pos()
        b.shift(p - ball_c[0])
        ball_c[0] = p
        phi, th = self.camera.get_phi(), self.camera.get_theta()
        view = np.array([math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)])
        op = bop.get_value()
        keyed = []
        for face in b.submobjects:
            n = (face.points.mean(axis=0) - p) / BR
            k = min(1.0, max(0.0, 0.5 + 0.5 * float(np.dot(n, light))))
            face.set_fill(interpolate_color(ManimColor("#3d434d"), ManimColor("#e3e8ef"), k), opacity=op)
            keyed.append((float(np.dot(n, view)), face))
        keyed.sort(key=lambda kf: kf[0])
        b.submobjects = [kf[1] for kf in keyed]

    ball_upd(ball)
    ball.add_updater(ball_upd)

    # ============================================================ beat 1.1  HEADLINE
    head = Text("At every point of space\nhides a tiny\nseven-dimensional shape",
                font_size=66, color=INK, weight=BOLD, line_spacing=0.9)
    if head.width > 12.0:
        head.scale_to_fit_width(12.0)
    self.fixed(head)
    self.play(Write(head), run_time=1.0)
    self.wait(1.6)
    self.play(FadeOut(head), FadeIn(floor), run_time=0.8)
    floor.add_updater(floor_upd)
    self.until(5.4)

    # ============================================================ beat 1.2  TILT_3D
    self.add(lattice)
    appear_on[0] = True
    self.caption("Schematic: one hidden shape at each point. Its size is a field.", run_time=0.4)
    self.cam(center=self.at(0.0, 0.3, 0.9), phi=62, theta=-70, zoom=1.0, run_time=2.4,
             added=[kick.animate.set_value(1.0)])
    self.orbit(-0.08)
    self.until(9.0)

    # ============================================================ beat 1.3  SHOW
    self.caption("Its energy is a landscape. (schematic)", run_time=0.4, added=[FadeIn(zero_plane)])
    self.add(ball)
    self.play(Create(curve[1]), Create(curve[0]), bop.animate(rate_func=rush_into).set_value(1.0),
              run_time=1.6)
    self.remove(curve[0], curve[1])
    self.add(curve)
    self.remove(ball)
    self.add(ball)
    self.until(11.4)

    # ============================================================ beat 1.4  the runaway
    EA = 0.3

    def ease_then_linear(t):
        if t < EA:
            return t * t / (EA * (2 - EA))
        return (2 * t - EA) / (2 - EA)

    self.caption("Most landscapes slope away: the hidden dimensions grow without end.", run_time=0.4)
    self.play(run.animate.set_value(1.0), bx.animate.set_value(4.6), spin.animate.set_value(1.0),
              kick.animate.set_value(2.5), run_time=3.0, rate_func=ease_then_linear)
    self.until(15.0)

    # ============================================================ beat 1.5  the well
    self.caption("We need a well whose floor is above zero: de Sitter space.", run_time=0.3)
    self.play(Transform(curve, curve2), mix.animate.set_value(1.0), bx.animate.set_value(DIP_X),
              run.animate.set_value(0.0), stretch.animate.set_value(1.0),
              spin.animate(rate_func=rush_from).set_value(1.5), run_time=2.8)
    self.play(Create(bracket), run_time=0.4)

    # ============================================================ beat 1.6  hold
    self.until(19.4)
    self.stop_orbit()

    # ============================================================ beat 1.7  RETURN_2D
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.4,
             added=[kick.animate.set_value(3.5)] + self._caption_out())
    self.until(20.8)


# ----------------------------------------------------------------------
# Act 2: A torus that twists as it travels (27 s)
# ----------------------------------------------------------------------
def act_02(self):
    # ------------------------------------------------------------ consts
    LENGTHS = dict(X=1.68236e6, Y=8276.37, U=185.307, V=122.617,
                   F=1243.52, W=93.2368, Z=196.492)          # in l_11
    XY = LENGTHS["X"] / LENGTHS["Y"]                          # 203
    TWIST = 4
    AMBER, VIOLET, CYAN, E8C = "#f5a623", "#9b6dff", "#3fd8e8", "#ff6f59"
    STEEL, SOFT, TEAL = "#9fb3c8", "#aeb6c2", "#35c4c9"
    S = self.S
    rng = random.Random(2)

    # ------------------------------------------------------------ background
    def drift(speed):
        def f(m, dt):
            m.shift(RIGHT * speed * dt)
            for d in m:
                if d.get_x() > 8.2:
                    d.shift(LEFT * 16.4)
        return f

    haze = VGroup()
    for col, w, h, pos, op in (("#5b3fa8", 12.0, 7.0, (-4.0, 2.2, 0), 0.05),
                               ("#1f7f86", 12.0, 7.0, (4.2, -2.0, 0), 0.05),
                               ("#c97a4a", 17.0, 2.2, (0.0, -4.3, 0), 0.04)):
        for k in (1.0, 0.72, 0.45):
            e = Ellipse(width=w * k, height=h * k, stroke_width=0,
                        fill_color=col, fill_opacity=op)
            haze.add(e.move_to(np.array(pos)))
    haze.t, haze.s = 0.0, 1.0

    def breathe(m, dt):
        m.t += dt
        s = 1 + 0.02 * (1 - math.cos(TAU * m.t / 6))
        m.scale(s / m.s)
        m.s = s
    haze.add_updater(breathe)

    far = VGroup(*[Dot([rng.uniform(-8, 8), rng.uniform(-4.75, 4.75), 0],
                       radius=rng.uniform(0.012, 0.03), color=INK,
                       fill_opacity=rng.uniform(0.25, 0.6)) for _ in range(90)])
    near = VGroup(*[Dot([rng.uniform(-8, 8), rng.uniform(-4.75, 4.75), 0],
                        radius=rng.uniform(0.03, 0.05),
                        color=rng.choice([INK, INK, INK, "#7fd6d0", "#f0c9a0"]),
                        fill_opacity=rng.uniform(0.5, 0.85)) for _ in range(35)])
    far.add_updater(drift(0.02))
    near.add_updater(drift(0.07))
    self.add_fixed_in_frame_mobjects(haze, far, near)

    # ------------------------------------------------------------ ring + torus
    RR, ZL, RM, rm = 3.6, 0.6, 0.95, 0.42

    def tpt(phi, y, t):
        """Point of the (y, t) torus carried to ring angle phi."""
        scalar = np.ndim(y) == 0 and np.ndim(t) == 0
        y, t = np.broadcast_arrays(np.atleast_1d(np.asarray(y, float)),
                                   np.atleast_1d(np.asarray(t, float)))
        u, v = TAU * y, TAU * t
        er = np.array([math.cos(phi), math.sin(phi), 0.0])
        et = np.array([-math.sin(phi), math.cos(phi), 0.0])
        rad = RM + rm * np.cos(v)
        P = (S + RR * er + ZL * OUT + np.outer(rad * np.cos(u), er)
             + np.outer(rad * np.sin(u), OUT) + np.outer(rm * np.sin(v), et))
        return P[0] if scalar else P

    ring = VGroup(
        Circle(radius=RR, color=TEAL, stroke_width=16, stroke_opacity=0.06),
        Circle(radius=RR, color=TEAL, stroke_width=9, stroke_opacity=0.12),
        Circle(radius=RR, color=TEAL, stroke_width=4, stroke_opacity=0.25),
    ).move_to(S)
    self.add(ring)

    body = Surface(lambda u, v: tpt(0.0, u, v), u_range=[0, 1], v_range=[0, 1],
                   resolution=(20, 10), fill_color="#1a6b77", fill_opacity=0.45,
                   checkerboard_colors=False, stroke_color=TEAL,
                   stroke_width=0.6, stroke_opacity=0.35)
    ys = np.linspace(0, 1, 49)

    def closed(pts, color, width, opacity=1.0):
        m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity)
        m.set_points_smoothly(list(pts))
        return m

    rim_a = closed(tpt(0.0, ys, 0 * ys), "#8ff0f0", 3.5, 0.9)          # big circle
    rim_b = closed(tpt(0.0, ys, 0 * ys + 0.5), "#8ff0f0", 2.5, 0.7)
    rig = VGroup(body, rim_a, rim_b)
    ycirc = VGroup(*[closed(tpt(0.0, 0 * ys + j / 8, ys), INK, 2.5, 0.8)
                     for j in range(8)])

    xt = ValueTracker(0.0)
    yy = np.linspace(0, 1, 161)

    def line_pts(x, t0):
        # the gluing formula: t = t0 + 4 x y
        return tpt(TAU * x, yy, t0 + TWIST * x * yy)

    def make_line(t0, color, width, opacity=1.0):
        m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity)
        m.set_points_as_corners(line_pts(0.0, t0))
        return m

    amber = make_line(0.0, AMBER, 5)
    aglow = make_line(0.0, AMBER, 14, 0.25)
    whites = [make_line(k / 6, INK, 3, 0.9) for k in range(1, 6)]
    grid = VGroup(ycirc, *whites, aglow, amber)

    ghost = VGroup(*[make_line(k / 6, INK, 2, 1.0) for k in range(6)],
                   ycirc.copy(), rim_a.copy())
    ghost.set_stroke(opacity=0.18)

    def pulse(x):
        return max(math.exp(-((x - k / TWIST) / 0.03) ** 2) for k in range(1, TWIST + 1))

    # ------------------------------------------------------------ cards
    def make_card(body_tex):
        plate = RoundedRectangle(corner_radius=0.15, width=body_tex.width + 0.7,
                                 height=body_tex.height + 0.7, fill_color="#0b0e18",
                                 fill_opacity=0.82, stroke_color="#cfd8e6",
                                 stroke_width=1.5, stroke_opacity=0.7)
        edge = plate.copy().set_fill(opacity=0).set_stroke(width=5, opacity=0.12)
        g = VGroup(edge, plate, body_tex)
        g.move_to(np.array([0.0, 3.0, 0.0]))
        return self.fixed(g)

    gl = MathTex(r"(x,y,t)", r"\sim", r"(x+1,", r"\,y,", r"\,t-", r"4", r"y)",
                 color=INK, font_size=52)
    gl[5].set_color(AMBER)
    card1 = make_card(gl)
    cv = MathTex(r"R", r"=", r"-\tfrac{1}{2}", r"a^2", color=INK, font_size=56)
    cv[0].set_color(AMBER)
    cv[3].set_color(AMBER)

    # ============================================================ 2.1 HEADLINE
    self.headline("A torus that twists\nas it travels", hold=1.8, size=72, fade=0.7)
    self.until(5.0)

    # ============================================================ 2.2 TILT
    self.caption("Schematic of three of the seven dimensions: a torus on a ring.",
                 run_time=0.4,
                 added=[ring[2].animate.set_stroke(opacity=0.95), FadeIn(rig)])
    l1 = Dot(radius=0.11, color="#d8ffff")
    l2 = Dot(radius=0.11, color="#d8ffff")
    tube0 = closed(tpt(0.0, 0 * ys, ys), INK, 1)

    def runner(path):
        def f(m, a):
            p = min(a / 0.4, 1.0)
            m.move_to(path.point_from_proportion(p))
            m.set_opacity(1.0 if a < 0.4 else max(0.0, 1 - (a - 0.4) / 0.15))
        return f

    self._card = card1
    self.cam(center=self.at(0, 0, 0.85), phi=62, theta=-60, zoom=0.95, run_time=2.0,
             added=[UpdateFromAlphaFunc(l1, runner(rim_a)),
                    UpdateFromAlphaFunc(l2, runner(tube0)),
                    FadeIn(grid, rate_func=squish_rate_func(smooth, 0.4, 0.75)),
                    FadeIn(card1, rate_func=squish_rate_func(smooth, 0.6, 1.0)),
                    near.animate.shift(LEFT * 1.0)])
    self.remove(l1, l2, grid)
    self.add(ycirc, *whites, aglow, amber)
    self.orbit(0.1)
    self.until(7.6)

    # ============================================================ 2.3 THE LAP
    self.caption("Go once around: the torus shears by four cells and closes.",
                 run_time=0.3, added=[FadeIn(ghost)])

    def rot_upd(m):
        a = TAU * xt.get_value()
        m.rotate(a - m.ang, axis=OUT, about_point=S)
        m.ang = a

    for m in (rig, ycirc):
        m.ang = 0.0
        m.add_updater(rot_upd)
    for k, ln in enumerate(whites):
        ln.add_updater(lambda m, t0=(k + 1) / 6:
                       m.set_points_as_corners(line_pts(xt.get_value(), t0)))
    amber.add_updater(lambda m: m.set_points_as_corners(line_pts(xt.get_value(), 0.0)))

    def aglow_upd(m):
        x = xt.get_value()
        p = pulse(x)
        m.set_points_as_corners(line_pts(x, 0.0))
        m.set_stroke(AMBER, width=14 + 16 * p, opacity=0.25 + 0.35 * p)
    aglow.add_updater(aglow_upd)

    tracer = VGroup(Dot(radius=0.2, color=AMBER, fill_opacity=0.3),
                    Dot(radius=0.09, color=AMBER))

    def tracer_upd(m):
        x = xt.get_value()
        y = (2.0 * x) % 1.0
        m.move_to(tpt(TAU * x, y, TWIST * x * y))
    tracer.add_updater(tracer_upd)
    tracer_upd(tracer)
    self.add(tracer)

    g4 = gl[5].copy().set_fill(opacity=0).set_stroke(AMBER, width=10, opacity=0)
    self.add_fixed_in_frame_mobjects(g4)
    g4.add_updater(lambda m: m.set_stroke(AMBER, width=10,
                                          opacity=0.85 * pulse(xt.get_value())))

    counts = []
    for k in range(1, TWIST + 1):
        ang = TAU * k / TWIST
        n = Text(str(k), font_size=44, color=AMBER, weight=BOLD)
        n.move_to(S + np.array([1.6 * math.cos(ang), 1.6 * math.sin(ang), 0.5]))
        n.set_opacity(0)
        n.add_updater(lambda m, k=k: m.set_opacity(
            float(np.clip((xt.get_value() - k / TWIST + 0.035) / 0.03, 0, 1))))
        self.add_fixed_orientation_mobjects(n)
        counts.append(n)

    self.play(xt.animate.set_value(1.0), run_time=4.1, rate_func=linear)
    for m in (*whites, amber, aglow, tracer, g4, rig, ycirc, *counts):
        m.clear_updaters()
    self.play(aglow.animate.set_stroke(width=14, opacity=0.25),
              g4.animate.set_stroke(opacity=0), run_time=0.5)
    self.remove(g4)
    self.until(12.6)

    # ============================================================ 2.4 SADDLE
    self.caption("The twist gives negative curvature, which stores positive energy.",
                 run_time=0.4)
    SC = self.at(0, 0, 1.8)
    SK = 1.5      # display scale of the saddle patch z = (u^2 - v^2)/4

    def sad(u, v):
        return SC + SK * np.array([u, v, 0.25 * (u * u - v * v)])

    saddle = Surface(sad,
                     u_range=[-1, 1], v_range=[-1, 1], resolution=(12, 12),
                     fill_color=AMBER, fill_opacity=0.55, checkerboard_colors=False,
                     stroke_color=AMBER, stroke_width=0.6, stroke_opacity=0.5)
    e = np.linspace(-1, 1, 13)
    edge_uv = ([(u, -1) for u in e] + [(1, v) for v in e[1:]]
               + [(u, 1) for u in e[::-1][1:]] + [(-1, v) for v in e[::-1][1:]])
    srim = VMobject(stroke_color="#ffc860", stroke_width=5)
    srim.set_points_as_corners([sad(u, v) for u, v in edge_uv])
    card2 = make_card(cv)
    old_card, self._card = self._card, card2
    lift = amber.copy()
    self.add(lift)
    self.play(ReplacementTransform(lift, srim),
              FadeIn(saddle, shift=SC - tpt(0.0, 0.0, 0.0), scale=0.3),
              FadeOut(ghost), FadeOut(tracer), *[FadeOut(n) for n in counts],
              FadeOut(old_card, rate_func=squish_rate_func(smooth, 0.0, 0.3)),
              FadeIn(card2[0], rate_func=squish_rate_func(smooth, 0.3, 0.6)),
              FadeIn(card2[1], rate_func=squish_rate_func(smooth, 0.3, 0.6)),
              Write(cv, rate_func=squish_rate_func(smooth, 0.3, 0.75)),
              run_time=2.4)
    self.until(15.8)

    # ============================================================ 2.5 BARS
    self.caption("Two very long directions, five short ones. (log scale)", run_time=0.4)
    X0 = -5.5
    ROWS = dict(X=2.4, Y=1.6, U=0.8, V=0.0, F=-0.8, W=-1.6, Z=-2.4)

    def loglen(k):
        return 1.6 * math.log10(LENGTHS[k])

    def make_bar(L, color, y, k=1.0):
        core = RoundedRectangle(width=L, height=0.32, corner_radius=min(0.16, 0.45 * L),
                                fill_color=color, fill_opacity=0.9 * k,
                                stroke_color=color, stroke_width=1.5, stroke_opacity=k)
        g1 = core.copy().set_fill(opacity=0).set_stroke(width=8, opacity=0.22 * k)
        g2 = core.copy().set_fill(opacity=0).set_stroke(width=16, opacity=0.09 * k)
        return VGroup(g2, g1, core).move_to(self.at(X0 + L / 2, y, 0.1))

    def bar_col(k):
        return INK if k in "XY" else STEEL

    bars = {k: make_bar(loglen(k), bar_col(k), ROWS[k]) for k in LENGTHS}
    labels = {}
    for k, v in LENGTHS.items():
        txt = f"X  {v / 1e6:.2f} million" if k == "X" else f"{k}  {v:.0f}"
        t = Text(txt, font_size=24, color=bar_col(k))
        t.move_to(self.at(X0 + t.width / 2, ROWS[k] + 0.37, 0.12))
        labels[k] = t
    short = "UVFWZ"

    ruler = VGroup(Line(self.at(X0, -3.0, 0.1), self.at(X0 + 1.6 * 6.5, -3.0, 0.1),
                        color=SOFT, stroke_width=3))
    for d in range(7):
        ruler.add(Line(self.at(X0 + 1.6 * d, -3.0, 0.1), self.at(X0 + 1.6 * d, -2.82, 0.1),
                       color=SOFT, stroke_width=3))
    for d, name in ((0, "1"), (3, "1000")):
        t = Text(name, font_size=22, color=SOFT)
        ruler.add(t.move_to(self.at(X0 + 1.6 * d, -3.3, 0.1)))
    lg = Text("log scale", font_size=24, color=SOFT)
    ruler.add(lg.move_to(self.at(X0 + 1.6 * 1.5, -3.3, 0.1)))

    self.remove(rig, ycirc, *whites)
    srcY = VGroup(rim_a, rim_b, ycirc[0])
    rest = VGroup(*ycirc[1:])
    srcS = [VGroup(ln.copy().set_stroke(opacity=0), ln.copy().set_stroke(opacity=0), ln)
            for ln in whites]
    self.add(body, srcY, rest, *srcS)
    early = squish_rate_func(smooth, 0.0, 0.45)
    late = squish_rate_func(smooth, 0.5, 1.0)
    card_out = [FadeOut(self._card, rate_func=early)]
    self._card = None
    self.cam(center=self.at(-0.4, -0.5, 0), phi=40, theta=-80, zoom=1.0, run_time=2.2,
             added=[LaggedStart(ReplacementTransform(ring, bars["X"]),
                                ReplacementTransform(srcY, bars["Y"]),
                                *[ReplacementTransform(s, bars[k])
                                  for s, k in zip(srcS, short)],
                                lag_ratio=0.1),
                    FadeOut(body, rate_func=early), FadeOut(rest, rate_func=early),
                    FadeOut(amber, rate_func=early), FadeOut(aglow, rate_func=early),
                    FadeOut(saddle, scale=0.3, rate_func=early),
                    FadeOut(srim, scale=0.3, rate_func=early),
                    *[FadeIn(labels[k], rate_func=late) for k in LENGTHS],
                    FadeIn(ruler, rate_func=late),
                    near.animate.shift(RIGHT * 0.8)] + card_out)
    self.play(*[bars[k][0].animate(rate_func=there_and_back).set_stroke(width=34, opacity=0.35)
                for k in short], run_time=0.5)
    self.orbit(-0.06)
    self.until(18.3)

    # ============================================================ 2.6 TRUE SCALE
    self.caption(f"At true scale: X is about {XY:.0f} times Y.", run_time=0.3)
    LIN = 14.0
    self.play(Transform(bars["X"], make_bar(LIN, INK, ROWS["X"])),
              Transform(bars["Y"], make_bar(LIN / XY, INK, ROWS["Y"])),
              *[Transform(bars[k], make_bar(loglen(k), STEEL, ROWS[k], k=0.2)) for k in short],
              *[labels[k].animate.set_opacity(0.2) for k in short],
              FadeOut(ruler), run_time=1.8)
    self.until(20.3)

    # ============================================================ 2.7 SOURCES
    self.stop_orbit()
    zc = 1.25

    def sheet(y, z):
        c = self.at(0, y, z)

        def f(u, v):
            r = 0.52 + 0.16 * math.cos(v)
            return c + np.array([0.16 * math.sin(v), r * math.cos(u), r * math.sin(u)])
        s = Surface(f, u_range=[0, TAU], v_range=[0, TAU], resolution=(18, 6),
                    fill_color=VIOLET, fill_opacity=0.6, checkerboard_colors=False,
                    stroke_color="#c9b0ff", stroke_width=0.6, stroke_opacity=0.5)
        a = np.linspace(0, TAU, 33)
        rim = closed([c + 0.68 * np.array([0, math.cos(q), math.sin(q)]) for q in a],
                     "#c9b0ff", 4, 0.95)
        return VGroup(s, rim)

    sheets = [sheet(y, zc + z) for y in (0.95, -0.95) for z in (-0.8, 0.8)]

    def wall_at(x, op):
        w = Rectangle(width=4.4, height=3.6, fill_color=E8C, fill_opacity=0.4 * op,
                      stroke_color="#ffb3a6", stroke_width=5, stroke_opacity=op)
        w.rotate(PI / 2, axis=RIGHT).rotate(PI / 2, axis=OUT)
        return w.move_to(self.at(x, 0, zc))
    wall, image = wall_at(-3.9, 1.0), wall_at(3.9, 0.3)
    axis = Line(self.at(-3.9, 0, zc), self.at(3.9, 0, zc), color=SOFT, stroke_width=4)

    def tag(s, pos, col):
        t = Text(s, font_size=26, color=col).move_to(pos)
        self.add_fixed_orientation_mobjects(t)
        self.remove(t)
        return t
    tags = [tag("E8 wall", self.at(-3.9, 0, zc + 2.5), E8C),
            tag("four OM5 planes", self.at(0, 0, zc + 2.5), "#c9b0ff"),
            tag("mirror image", self.at(3.9, 0, zc + 2.5), SOFT)]
    self.cam(center=self.at(0, 0, 1.2), phi=70, theta=-62, zoom=0.95, run_time=1.1,
             added=[*[FadeOut(bars[k]) for k in LENGTHS], *[FadeOut(labels[k]) for k in LENGTHS],
                    *self._caption_out()])
    self.caption("Four OM5 planes with negative tension, and one E8 wall. (schematic)", run_time=1.4,
                 added=[Create(axis), FadeIn(wall), FadeIn(image),
                        LaggedStart(*[FadeIn(s, scale=0.6) for s in sheets], lag_ratio=0.15),
                        *[FadeIn(t) for t in tags]])
    self.orbit(-0.1)
    self.until(25.2)
    self.stop_orbit()

    # ============================================================ 2.8 RETURN
    self.cam(center=S, phi=0, theta=-90, zoom=1.0, run_time=1.35,
             added=self._caption_out() + [near.animate.shift(RIGHT * 0.6),
                                          *[FadeOut(t, rate_func=squish_rate_func(smooth, 0.0, 0.25)) for t in tags]])


# ----------------------------------------------------------------------
# Act 3: Three giant energies are one perfect square (34 s)
# ----------------------------------------------------------------------
def act_03(self):
    at = self.at

    # ------------------------------------------------------------ consts
    LENGTHS = dict(X=1.68236e6, Y=8276.37, U=185.307, V=122.617, F=1243.52, W=93.2368, Z=196.492)
    q = (2 * math.pi) ** 3
    a_tw = 4 * LENGTHS["F"] / (LENGTHS["X"] * LENGTHS["Y"])
    lB = 8 * q / (LENGTHS["U"] * LENGTHS["V"] * LENGTHS["F"] * LENGTHS["Z"])
    RATIO = a_tw / lB
    TIER1 = dict(curv=1236, tens=-2473.4, flux=1237.4)
    TIER2 = dict(wall=0.33547, V2=0.33549, V3=0.32922, shear=0.00045144, V1=1.8544e-05,
                 cas=-1, rem=0.00035801, net=0.0010093)
    REM_OVER_CURV = TIER2["rem"] / TIER1["curv"]
    mis = math.sqrt(REM_OVER_CURV)
    rr_ = 1.0 / (1.0 - mis)

    def curv(x):
        return x ** -9

    def tens(x):
        return -2 * rr_ * x ** -12

    def flux(x):
        return rr_ * rr_ * x ** -15

    AMBER, VIOLET, CYAN = "#f5a623", "#9b6dff", "#3fd8e8"
    EBLUE, WGOLD, GRAYC, ILLUS = "#2f7bff", "#fff1c2", "#aeb6c2", "#8a6f72"
    PLATE_FILL, PLATE_EDGE = "#0b0e18", "#cfd8e6"
    HS = 2.4                      # tower height of the curvature term at the minimum
    BAR = 1000

    def lite(c, k=0.45):
        return interpolate_color(ManimColor(c), ManimColor("#ffffff"), k)

    def zref(m, dz):
        """Depth-sort this shaded mobject as if it were dz further along z."""
        for x in m.family_members_with_points():
            x.get_z_index_reference_point = (lambda x=x, dz=dz: x.get_center() + np.array([0.0, 0.0, dz]))
        return m

    def backdrop(m, depth):
        m.set_shade_in_3d(True)
        for x in m.family_members_with_points():
            x.get_z_index_reference_point = (lambda depth=depth: np.array([0.0, 0.0, depth]))
        return m

    # ------------------------------------------------------------ sky
    rng = random.Random(3)
    haze = VGroup()
    for col, pos, w, h in (("#5b3fa8", (-4.4, 2.4), 10.0, 6.5), ("#1f7f86", (4.6, -2.3), 10.0, 6.5),
                           ("#c97a4a", (0.0, -4.5), 17.0, 2.0), ("#5b3fa8", (5.5, 3.6), 6.0, 3.0)):
        for s in (1.0, 0.72, 0.45):
            e = Ellipse(width=w * s, height=h * s, stroke_width=0, fill_color=col, fill_opacity=0.035)
            e.move_to(np.array([pos[0], pos[1], 0.0]))
            haze.add(e)
    stars_far = VGroup(*[
        Dot(np.array([rng.uniform(-8, 8), rng.uniform(-4.75, 4.75), 0.0]),
            radius=rng.uniform(0.012, 0.03), color="#e6ebf2",
            fill_opacity=rng.uniform(0.25, 0.6)) for _ in range(90)])
    stars_near = VGroup(*[
        Dot(np.array([rng.uniform(-8, 8), rng.uniform(-4.75, 4.75), 0.0]),
            radius=rng.uniform(0.03, 0.05), color=rng.choice(["#e6ebf2", "#e6ebf2", "#8fd6d0", "#f0c9a0"]),
            fill_opacity=rng.uniform(0.5, 0.85)) for _ in range(35)])
    backdrop(haze, -3.0e6)
    backdrop(stars_far, -2.0e6)
    backdrop(stars_near, -1.0e6)
    self.add_fixed_in_frame_mobjects(haze, stars_far, stars_near)

    def drifter(speed):
        def upd(m, dt):
            for d in m:
                d.shift(RIGHT * speed * dt)
                if d.get_x() > 8.0:
                    d.shift(LEFT * 16.0)
                elif d.get_x() < -8.0:
                    d.shift(RIGHT * 16.0)
        return upd

    stars_far.add_updater(drifter(0.02))
    stars_near.add_updater(drifter(0.07))
    haze.t = 0.0
    haze.s = 1.0

    def breathe(m, dt):
        m.t += dt
        s = 1.0 + 0.02 * (1 - math.cos(TAU * m.t / 6.0))
        m.scale(s / m.s)
        m.s = s

    haze.add_updater(breathe)

    # ------------------------------------------------------------ 3.1 headline
    deck = Rectangle(width=12.0, height=6.0, stroke_color=PLATE_EDGE, stroke_width=2.5,
                     stroke_opacity=0.8, fill_color="#0a0d18", fill_opacity=0.45)
    deck.move_to(at(0, 0, 0)).set_shade_in_3d(True)
    hl_plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                         stroke_width=0, fill_color=BG, fill_opacity=0.8)
    hl_words = Text("Three giant energies\nare one perfect square", font_size=68, color=INK,
                    weight=BOLD, line_spacing=0.9)
    if hl_words.width > 12.0:
        hl_words.scale_to_fit_width(12.0)
    hl = self.fixed(VGroup(hl_plate, hl_words))
    self.play(FadeIn(hl), run_time=0.6)
    self.wait(1.5)
    self.play(FadeOut(hl), FadeIn(deck), run_time=0.6)
    self.remove(hl)
    self.until(4.8)

    # ------------------------------------------------------------ 3.2 towers
    pT = ValueTracker(0.0)        # progress of the growth, 0 -> 1
    kT = ValueTracker(1.0)        # the charge knob
    self.add(pT, kT)

    def prog():
        return smooth(min(1.0, max(0.0, pT.get_value())))

    def xval():
        return 1.3 - 0.3 * prog()

    def grow():
        return 0.02 + 0.98 * prog()

    def h_amber():
        return grow() * HS * curv(xval())

    def h_violet():
        return grow() * HS * tens(xval()) * kT.get_value()

    def h_cyan():
        return grow() * HS * flux(xval()) * kT.get_value() ** 2

    TOW = ((-3.0, AMBER, h_amber, "curvature"), (0.0, VIOLET, h_violet, "OM5 tension"),
           (3.0, CYAN, h_cyan, "OM5 flux"))
    prisms, foots, words = [], VGroup(), VGroup()
    for x0, col, hf, word in TOW:
        pr = Prism(dimensions=[1.3, 1.3, 1.0], fill_color=col, fill_opacity=0.75, stroke_width=2.5)
        pr.set_stroke(lite(col), width=2.5, opacity=0.9)

        def upd(m, x0=x0, hf=hf):
            h = hf()
            m.stretch_to_fit_depth(max(abs(h), 0.01))
            m.move_to(at(x0, -0.5, h / 2.0))

        upd(pr)
        pr.add_updater(upd)
        if col == VIOLET:
            zref(pr, -20.0)
        prisms.append(pr)
        pool = Square(side_length=2.3, stroke_width=0, fill_color=col, fill_opacity=0.10)
        fp = Square(side_length=1.3, stroke_color=lite(col), stroke_width=4, fill_color=col,
                    fill_opacity=0.3)
        g = VGroup(pool, glow(fp, col, widths=((10, 0.3), (20, 0.12))), fp)
        g.move_to(at(x0, -0.5, 0.01)).set_shade_in_3d(True)
        foots.add(g)
        w = Text(word, font_size=26, color=lite(col, 0.25)).move_to(at(x0, -1.75, 0.02))
        words.add(w)

    z_sheet = HS * tens(1.0) - 0.45
    sheets, tendrils = VGroup(), VGroup()
    for sx, sy in ((-1.7, 0.45), (1.7, 0.45), (-1.7, -1.45), (1.7, -1.45)):
        sh = Rectangle(width=1.6, height=1.0, stroke_color=lite(VIOLET), stroke_width=3,
                       fill_color=VIOLET, fill_opacity=0.5)
        sh.move_to(at(sx, sy, z_sheet)).set_shade_in_3d(True)
        zref(sh, -20.0)
        sheets.add(sh)
        cx = 0.65 * (1 if sx > 0 else -1)
        cy = -0.5 + 0.65 * (1 if sy > -0.5 else -1)
        ln = Line(at(sx, sy, z_sheet), at(cx, cy, -0.1), stroke_color=lite(VIOLET, 0.3), stroke_width=4)

        def tupd(m, sx=sx, sy=sy, cx=cx, cy=cy):
            m.put_start_and_end_on(at(sx - 0.5 * (1 if sx > 0 else -1), sy, z_sheet),
                                   at(cx, cy, min(h_violet(), -0.02)))
            m.set_stroke(opacity=0.75 * prog())

        tupd(ln)
        ln.add_updater(tupd)
        tendrils.add(ln)

    self.add(*prisms, tendrils)
    pT.add_updater(lambda m, dt: m.increment_value(dt / 3.8))
    self.cam(center=at(0, 0, -1.5), phi=70, theta=-78, zoom=0.72, run_time=2.2,
             added=[FadeIn(foots), FadeIn(words), FadeIn(sheets), stars_near.animate.shift(DOWN * 0.9)])

    # scale bar (fixed in frame)
    bx, by0, by1 = 6.2, -1.3, 1.1
    bar = VGroup(Line([bx, by0, 0], [bx, by1, 0]), Line([bx - 0.14, by0, 0], [bx + 0.14, by0, 0]),
                 Line([bx - 0.14, by1, 0], [bx + 0.14, by1, 0]))
    bar.set_stroke("#e6ebf2", width=4)
    bar_num = Text(f"{BAR}", font_size=30, color=INK).move_to([bx, by1 + 0.38, 0])
    bar_line = Text("1 =\nCasimir", font_size=18, line_spacing=0.8, color=GRAYC)
    bar_line.move_to([0, by0 - 0.45, 0]).align_to(np.array([6.98, 0, 0]), RIGHT)
    stick_h = max((by1 - by0) / BAR, 0.05)
    stick = Rectangle(width=0.08, height=stick_h, stroke_width=0, fill_color=EBLUE, fill_opacity=1.0)
    stick.move_to([bx + 0.32, by0 + stick_h / 2, 0])
    scale_bar = self.fixed(VGroup(bar, bar_num, bar_line, stick))

    self.orbit(0.08)
    self.caption("Three energies, each over a thousand Casimir units. (computed for this film)",
                 added=[FadeIn(scale_bar)])
    self.until(8.65)
    pT.clear_updaters()
    pT.set_value(1.0)

    MINUS = "−"
    vtxt = (f"+{TIER1['curv']:d}", f"{MINUS}{abs(TIER1['tens']):.1f}", f"+{TIER1['flux']:.1f}")
    vlabels = []
    for (x0, col, hf, word), s in zip(TOW, vtxt):
        t = Text(s, font_size=24, color=lite(col, 0.3))
        if col == VIOLET:
            f = (lambda m, hf=hf: m.move_to(at(-2.7, -0.5, hf() + 1.2)))
        else:
            f = (lambda m, x0=x0, hf=hf: m.move_to(at(x0, -0.5, hf() + 0.4)))
        f(t)
        t.add_updater(f)
        self.add_fixed_orientation_mobjects(t)
        self.remove(t)
        vlabels.append(t)
    self.play(*[FadeIn(t) for t in vlabels], run_time=0.4)
    self.until(9.6)

    # ------------------------------------------------------------ 3.3 the charge knob
    kpos = at(1.7, -1.45, z_sheet + 0.14)
    knob = Sphere(center=kpos, radius=0.16, resolution=(8, 8), checkerboard_colors=False,
                  fill_color=lite(VIOLET, 0.55), fill_opacity=1.0, stroke_width=0)
    zref(knob, 20.0)
    cords = VGroup()
    for end, mid, col in ((at(3.0, -1.15, 0.0), at(3.3, -1.9, -2.6), CYAN),
                          (at(0.65, -0.9, -3.0), at(1.5, -1.3, -4.0), VIOLET)):
        c = VMobject().set_points_smoothly([kpos, mid, end])
        c.set_fill(opacity=0)
        c.set_stroke(lite(col, 0.3), width=5, opacity=0.95)
        cg = c.copy().set_stroke(col, width=14, opacity=0.25)
        c.add_updater(lambda m: m.set_stroke(width=5 + 45 * (kT.get_value() - 1.0)))
        cg.add_updater(lambda m: m.set_stroke(width=14 + 110 * (kT.get_value() - 1.0)))
        cords.add(cg, c)
    charge = Text("charge", font_size=24, color=INK).move_to(kpos + np.array([1.6, 0.0, 1.2]))
    self.add_fixed_orientation_mobjects(charge)
    self.remove(charge)
    knob_grp = Group(cords, knob, charge)
    self.orbit(0.1)
    self.caption("One charge sets both the flux and the tension.", added=[FadeIn(knob_grp)])
    self.play(kT.animate.set_value(1.15), rate_func=there_and_back, run_time=2.9)
    kT.set_value(1.0)
    self.until(13.0)

    # ------------------------------------------------------------ 3.4 back to the floor
    self.stop_orbit()
    for c in cords:
        c.clear_updaters()
    self.cam(center=at(0, 0, 0), phi=0, theta=-90, zoom=1.0, run_time=1.6,
             added=[FadeOut(knob_grp), FadeOut(sheets), FadeOut(tendrils),
                    *[FadeOut(t) for t in vlabels], stars_near.animate.shift(UP * 0.9)])
    tendrils.clear_updaters()

    plate = RoundedRectangle(width=11.2, height=1.7, corner_radius=0.15, stroke_color=PLATE_EDGE,
                             stroke_width=1.5, stroke_opacity=0.7, fill_color=PLATE_FILL,
                             fill_opacity=0.85).move_to(at(0, 2.7, 0.01))
    formula = MathTex(r"\frac{A}{L^9}", r"-", r"\frac{2\sqrt{AB}}{L^{12}}", r"+",
                      r"\frac{B}{L^{15}}", r"=", r"\frac{1}{L^7}",
                      r"\left(\frac{\sqrt A}{L}-\frac{\sqrt B}{L^4}\right)^2", color=INK)
    formula.scale_to_fit_width(10.2)
    if formula.height > 1.3:
        formula.scale_to_fit_height(1.3)
    formula.move_to(at(0, 2.7, 0.02))
    formula[0].set_color(AMBER)
    formula[2].set_color(VIOLET)
    formula[4].set_color(CYAN)
    formula[6].set_color(GRAYC)
    parts = [formula[i] for i in range(8)]
    f_left = VGroup(*parts[:7])
    f_right = parts[7]
    self.caption("The first balance: curvature, minus tension, plus flux.", run_time=1.6,
                 added=[FadeIn(plate, run_time=0.5),
                        LaggedStart(Write(parts[0]), Write(VGroup(parts[1], parts[2])),
                                    Write(VGroup(parts[3], parts[4])),
                                    Write(VGroup(parts[5], parts[6], parts[7])), lag_ratio=0.45)])
    self.remove(*parts)
    self.add(f_left, f_right)
    self.until(16.4)

    # ------------------------------------------------------------ 3.5 zoom into the middle term
    others = [p for i, p in enumerate(parts) if i != 2]
    g2 = glow(parts[2], VIOLET)
    self.caption("The negative term: exactly twice the geometric mean. Not tuned.",
                 added=[*[dim(p, 0.25) for p in others], FadeIn(g2)])
    self.zoom_to(parts[2], zoom=2.5, run_time=1.6)
    self.until(19.0)

    # ------------------------------------------------------------ 3.6 pull back
    self.pull_back(run_time=1.4, added=[*[dim(p, 1.0) for p in others], FadeOut(g2)])
    self.until(20.6)

    # ------------------------------------------------------------ 3.7 the square
    SQ = 3.6
    P0 = at(-SQ / 2, -0.7 - SQ / 2, 0.0)
    ratio = ValueTracker(0.8)
    self.add(ratio)

    def rect(w, h, col, fo, z):
        R = Rectangle(width=max(w, 1e-3), height=max(h, 1e-3), stroke_color=lite(col),
                      stroke_width=3, fill_color=col, fill_opacity=fo)
        R.move_to(P0 + np.array([w / 2, h / 2, z]))
        return R

    def mk_outer():
        return rect(SQ, SQ, CYAN, 0.35, 0.02)

    def mk_vh():
        return rect(SQ, ratio.get_value() * SQ, VIOLET, 0.45, -0.3)

    def mk_vv():
        return rect(ratio.get_value() * SQ, SQ, VIOLET, 0.45, -0.3)

    def mk_amb():
        return rect(ratio.get_value() * SQ, ratio.get_value() * SQ, AMBER, 0.5, 0.04)

    def corner_side():
        return SQ * (1.0 - ratio.get_value())

    def mk_corner():
        s = corner_side()
        c = Square(side_length=max(s, 1e-3), stroke_color=INK, stroke_width=3.5, fill_opacity=0)
        c.set_stroke(opacity=min(1.0, s / 0.1))
        c.move_to(P0 + np.array([SQ - s / 2, SQ - s / 2, 0.05]))
        return c

    def flat_fp(x0, col):
        return Square(side_length=1.3, stroke_color=lite(col), stroke_width=4, fill_color=col,
                      fill_opacity=0.3).move_to(at(x0, -0.5, 0.01))

    q_c, q_v, q_v2, q_a = flat_fp(3.0, CYAN), flat_fp(0.0, VIOLET), flat_fp(0.0, VIOLET), flat_fp(-3.0, AMBER)
    outer, vh, vv, amb = mk_outer(), mk_vh(), mk_vv(), mk_amb()
    self.add(q_c, q_v, q_v2, q_a)
    self.caption("Illustration: two squares, minus twice the product of their sides.",
                 added=[*[FadeOut(p) for p in prisms], FadeOut(words), FadeOut(foots)])
    for p in prisms:
        p.clear_updaters()
    self.play(ReplacementTransform(q_c, outer), ReplacementTransform(q_v, vh),
              ReplacementTransform(q_v2, vv), ReplacementTransform(q_a, amb), run_time=2.2)
    corner = mk_corner()
    rod_c = Rectangle(width=SQ, height=0.1, stroke_width=0, fill_color=CYAN, fill_opacity=1.0)
    rod_c.move_to(at(0, -2.66, 0.02))

    def mk_rod_a():
        w = ratio.get_value() * SQ
        return Rectangle(width=w, height=0.1, stroke_width=0, fill_color=AMBER,
                         fill_opacity=1.0).move_to(at(-SQ / 2 + w / 2, -2.9, 0.02))

    rod_a = mk_rod_a()
    lab_l = MathTex(r"\ell_B", font_size=30, color=CYAN).move_to(at(-SQ / 2 - 0.35, -2.6, 0.02))
    lab_a = MathTex(r"a", font_size=30, color=AMBER).move_to(at(-SQ / 2 - 0.75, -2.86, 0.02))
    rods = VGroup(rod_c, rod_a, lab_l, lab_a)
    r8 = 0.8 * SQ
    tiles = VGroup(
        MathTex(r"a^2", font_size=30, color=lite(AMBER, 0.6)).move_to(P0 + np.array([r8 / 2, r8 / 2, 0.06])),
        MathTex(r"2\,a\,\ell_B", font_size=30, color=lite(VIOLET, 0.6)).move_to(
            P0 + np.array([r8 / 2, (r8 + SQ) / 2, 0.06])),
        MathTex(r"\ell_B^2", font_size=30, color=CYAN).move_to(P0 + np.array([SQ + 0.45, SQ / 2, 0.06])))
    illus = Text("illustration", font_size=24, color=ILLUS)
    illus.move_to(P0 + np.array([0, SQ + 0.28, 0.02])).align_to(P0, LEFT)
    self.play(FadeIn(rods), FadeIn(tiles), FadeIn(illus), Create(corner), run_time=0.8)
    vh.add_updater(lambda m: m.become(mk_vh()))
    vv.add_updater(lambda m: m.become(mk_vv()))
    amb.add_updater(lambda m: m.become(mk_amb()))
    corner.add_updater(lambda m: m.become(mk_corner()))
    rod_a.add_updater(lambda m: m.become(mk_rod_a()))
    self.until(24.6)

    # ------------------------------------------------------------ 3.8 the true ratio
    EMB_OP = (0.12, 0.35, 1.0)
    ember = VGroup(*[Dot(ORIGIN, radius=r, color=WGOLD, fill_opacity=0.0, stroke_width=0)
                     for r in (0.26, 0.12, 0.05)])
    ember.move_to(P0 + np.array([SQ, SQ, 0.05]))

    def ember_upd(m):
        al = 1.0 - min(1.0, corner_side() / 0.1)
        for d, o in zip(m, EMB_OP):
            d.set_fill(opacity=o * al)

    ember.add_updater(ember_upd)
    self.add(ember)
    f3c = MathTex(r"\propto", r"(", r"a", r"-", r"\ell_B", r")^2", color=INK)
    f3c[0].set_color(GRAYC)
    f3c[2].set_color(AMBER)
    f3c[4].set_color(CYAN)
    f3c.scale_to_fit_height(0.72)
    if f3c.width > f_right.width:
        f3c.scale_to_fit_width(f_right.width)
    f3c.move_to(f_right.get_center()).align_to(formula[5], LEFT)
    self.caption(f"True ratio {RATIO:.5f}: the corner square shrinks to an ember.",
                 added=[FadeOut(tiles), FadeOut(illus)])
    self.play(ratio.animate.set_value(RATIO), ReplacementTransform(f_right, f3c),
              FadeOut(formula[5]), FadeOut(formula[6]),
              rate_func=smooth, run_time=2.5)
    for m in (vh, vv, amb, corner, rod_a, ember):
        m.clear_updaters()
    self.remove(corner)
    for d, o in zip(ember, EMB_OP):
        d.set_fill(opacity=o)
    self.play(ember.animate.move_to(at(0, 0, 0.05)), run_time=0.6)
    ember.t = 0.0
    ember.s = 1.0

    def pulse(m, dt):
        m.t += dt
        s = 1.0 + 0.075 * (1 - math.cos(TAU * m.t / 1.4))
        m.scale(s / m.s)
        m.s = s

    ember.add_updater(pulse)
    self.until(28.2)

    # ------------------------------------------------------------ 3.9 the remainder
    mant, expo = f"{REM_OVER_CURV:.1e}".split("e")
    tag_num = MathTex(mant + r"\times10^{" + str(int(expo)) + "}", font_size=34, color=INK)
    tag_txt = Text("of the curvature energy", font_size=24, color=INK)
    tag_body = VGroup(tag_num, tag_txt).arrange(RIGHT, buff=0.16, aligned_edge=DOWN)
    tag_plate = SurroundingRectangle(tag_body, buff=0.14, stroke_color=PLATE_EDGE, stroke_width=1.2,
                                     stroke_opacity=0.6, fill_color=PLATE_FILL, fill_opacity=0.8,
                                     corner_radius=0.08)
    tag = VGroup(tag_plate, tag_body)
    tag.move_to(at(0, 0, 0.06)).align_to(at(0.5, 0, 0), LEFT)
    square = VGroup(outer, vh, vv, amb)
    self.add(ember)
    self.caption(f"Less than one part in a million remains: {TIER2['rem']:.5f} Casimir units.",
                 run_time=0.6, added=[dim(square, 0.35), dim(rods, 0.35), FadeIn(tag)])
    self.until(31.2)

    # ------------------------------------------------------------ 3.10 hold
    self.until(32.75)


# ----------------------------------------------------------------------
# Act 4: A finite space has quantum vacuum energy. Here it is negative. (27 s)
# ----------------------------------------------------------------------
def act_04(self):
    # ------------------------------------------------------------ constants
    AMBER, VIOLET, CYAN = "#f5a623", "#9b6dff", "#3fd8e8"
    EBLUE, WALLC, MINT = "#2f7bff", "#ff6f59", "#7fe3b0"
    WGOLD, STEEL, GRY, EDGE = "#fff1c2", "#9fb3c8", "#aeb6c2", "#cfd8e6"
    TIER2 = dict(wall=0.33547, V2=0.33549, V3=0.32922, shear=0.00045144,
                 V1=1.8544e-05, cas=-1, rem=0.00035801, net=0.0010093)
    SHORTEST = 187
    HS = 3.0                                   # units of height for one |Casimir|

    def bright(b):
        return (SHORTEST / b) ** 11

    rng = random.Random(4)

    def win(a, b):
        return lambda t: smooth(float(np.clip((t - a) / (b - a), 0.0, 1.0)))

    def hide(mob):
        for x in mob.family_members_with_points():
            x.base_op = (x.get_fill_opacity(), x.get_stroke_opacity())
            x.set_fill(opacity=0)
            x.set_stroke(opacity=0)
        return mob

    def fo(mob):
        self.add_fixed_orientation_mobjects(mob)
        self.remove(mob)
        return mob

    def zref(mob, point):
        ref = VectorizedPoint(point)
        for x in mob.get_family():
            x.shade_in_3d = True
            x.z_index_group = ref
        return mob

    # ------------------------------------------------------------ background
    far_pt = self.at(0, 0, -1000)
    haze = VGroup()
    for col, cx, cy, w, h in (("#5b3fa8", -4.6, 2.4, 11.5, 6.8),
                              ("#1f7f86", 4.6, -2.2, 11.5, 6.8),
                              ("#c97a4a", 0.0, -4.4, 16.0, 1.8)):
        for k in (1.0, 0.72, 0.45):
            e = Ellipse(width=w * k, height=h * k, stroke_width=0,
                        fill_color=col, fill_opacity=0.034)
            e.move_to([cx, cy, 0])
            haze.add(e)
    haze.t = 0.0
    haze.w0 = haze.width

    def haze_up(m, dt):
        m.t += dt
        m.scale_to_fit_width(m.w0 * (1.02 + 0.02 * math.sin(TAU * m.t / 6.0)))

    def stars(n, r0, r1, o0, o1, tints):
        g = VGroup()
        for _ in range(n):
            d = Dot([rng.uniform(-7.6, 7.6), rng.uniform(-4.5, 4.5), 0],
                    radius=rng.uniform(r0, r1), color=rng.choice(tints),
                    fill_opacity=rng.uniform(o0, o1))
            g.add(d)
        return g

    def drift(speed, streak):
        def up(g, dt):
            t = self.now()
            k = 0.0
            if streak and 4.0 < t < 8.4:
                k = streak * 2 * math.sin(PI * (t - 4.0) / 4.4) ** 2
            for d in g:
                c = d.get_center()
                v = np.array([speed * dt + k * dt * c[0], 0.3 * speed * dt + k * dt * c[1], 0.0])
                nx, ny = c[0] + v[0], c[1] + v[1]
                if nx > 7.6:
                    v[0] -= 15.2
                elif nx < -7.6:
                    v[0] += 15.2
                if ny > 4.5:
                    v[1] -= 9.0
                elif ny < -4.5:
                    v[1] += 9.0
                d.shift(v)
        return up

    stars_far = stars(90, 0.012, 0.03, 0.25, 0.6, [INK])
    stars_near = stars(35, 0.03, 0.05, 0.5, 0.85, [INK, INK, INK, "#7fd6d0", "#f0c9a0"])
    bg = VGroup(haze, stars_far, stars_near)
    self.add_fixed_in_frame_mobjects(bg)
    zref(bg, far_pt)
    haze.add_updater(haze_up)
    stars_far.add_updater(drift(0.02, 0.0))
    stars_near.add_updater(drift(0.07, math.log(1.6) / 4.4))

    # ------------------------------------------------------------ ember
    def make_ember(point):
        g = VGroup(Dot(radius=0.26, color=WGOLD, fill_opacity=0.12),
                   Dot(radius=0.12, color=WGOLD, fill_opacity=0.35),
                   Dot(radius=0.05, color=WGOLD, fill_opacity=1.0))
        g.move_to(point)
        g.t = 0.0
        return g

    def pulse(m, dt):
        m.t += dt
        m.scale_to_fit_width(0.52 * (1.075 + 0.075 * math.sin(TAU * m.t / 1.4)))

    centre = self.at(0, 0, 0.05)
    ember = make_ember(centre)

    # ------------------------------------------------------------ scale bar
    SBX, SBY, SBH = 6.2, -0.9, 2.4
    stops = [1000, 300, 100, 30, 10, 3, 1]
    sb_bar = VGroup(Line([SBX, SBY, 0], [SBX, SBY + SBH, 0]),
                    Line([SBX - 0.12, SBY, 0], [SBX + 0.12, SBY, 0]),
                    Line([SBX - 0.12, SBY + SBH, 0], [SBX + 0.12, SBY + SBH, 0]))
    sb_bar.set_stroke(INK, width=3)
    sb_nums = VGroup()
    for s in stops:
        t = Text(str(s), font_size=30, color=INK)
        t.move_to([SBX + 0.1, SBY + SBH + 0.35, 0])
        sb_nums.add(t)
    sb_note = Text("1 = the\nCasimir energy", font_size=18, color=GRY, line_spacing=0.8)
    sb_note.move_to([6.95 - sb_note.width / 2, SBY - 0.45, 0])
    sb_stick = Rectangle(width=0.16, height=SBH, stroke_width=0, fill_color=EBLUE, fill_opacity=1)
    sb_stick.move_to([SBX + 0.32, SBY + SBH / 2, 0])
    sb = VGroup(sb_bar, sb_note, sb_stick, sb_nums)
    sb_t = ValueTracker(0.0)
    sb_vis = ValueTracker(0.0)

    def sb_up(m):
        v = sb_vis.get_value()
        t = sb_t.get_value()
        idx = min(len(stops) - 1, int(t * (len(stops) - 1) + 0.5))
        sb_bar.set_stroke(opacity=v)
        sb_note.set_fill(opacity=v)
        for i, n in enumerate(sb_nums):
            n.set_fill(opacity=v if i == idx else 0.0)
        value = 10 ** (3 * (1 - t))
        hgt = float(np.clip(SBH / value, 0.03, SBH))
        sb_stick.stretch_to_fit_height(hgt)
        sb_stick.move_to([SBX + 0.32, SBY + hgt / 2, 0])
        sb_stick.set_fill(opacity=v)

    self.add_fixed_in_frame_mobjects(sb)
    sb_up(sb)
    sb.add_updater(sb_up)

    # ------------------------------------------------------------ beat 4.1
    f3c = MathTex(r"\tfrac{1}{4}", "(", "a", "-", r"\ell_B", ")^2", font_size=48)
    f3c.scale_to_fit_width(6.0)
    for i, col in ((0, GRY), (1, INK), (2, AMBER), (3, INK), (4, CYAN), (5, INK)):
        f3c[i].set_color(col)
        if i != 3:
            f3c[i].set_opacity(0.3)
    f3c.shift(self.at(0, 0, 0.02) - f3c[3].get_center())
    f3c_plate = RoundedRectangle(width=f3c.width + 1.0, height=f3c.height + 0.8, corner_radius=0.15,
                                 fill_color="#0b0e18", fill_opacity=0.82,
                                 stroke_color=EDGE, stroke_width=1.5, stroke_opacity=0.7)
    f3c_plate.move_to(f3c.get_center() + IN * 0.01)
    f3c_glow = glow(f3c[3], WGOLD, widths=((8, 0.3), (14, 0.12)))
    f3c_group = VGroup(f3c_plate, f3c_glow, f3c)

    slabs = []
    for col, pos, out, axis in ((AMBER, (-4.7, 0), LEFT, OUT), (VIOLET, (0, 3.3), UP, None),
                                (CYAN, (4.15, 0), RIGHT, OUT)):
        r = Rectangle(width=4.0, height=3.0, fill_color=col, fill_opacity=0.3,
                      stroke_color=col, stroke_width=4)
        r.rotate(PI / 2, axis=RIGHT)
        if axis is not None:
            r.rotate(PI / 2, axis=axis)
        r.move_to(self.at(pos[0], pos[1], 1.5))
        slabs.append((r, out))

    disc = VGroup(*[Line(ORIGIN, [q * math.cos(a), q * math.sin(a), 0], stroke_color=WGOLD,
                         stroke_width=2 + 3 * (k % 2), stroke_opacity=0.10 + 0.12 * (k % 3 == 0))
                    for k in range(48) for a in [TAU * k / 48 + rng.uniform(-0.05, 0.05)]
                    for q in [rng.uniform(1.1, 2.6)]],
                  *[Circle(radius=0.16 + 1.5 * (k / 15) ** 1.6, stroke_width=0, fill_color=WGOLD,
                           fill_opacity=0.04 + 0.16 * (1 - k / 15) ** 2) for k in range(15, -1, -1)])
    disc.move_to(self.at(0, 0, 0.04))
    disc.scale(0.02)

    hide(f3c_group)
    self.add(f3c_group, disc, ember)
    ember.add_updater(pulse)
    self.caption("The leftover sits in the gap between twist and flux.", run_time=1.2,
                 added=[dim(f3c_group, 1.0), *[FadeIn(s) for s, _ in slabs],
                        sb_vis.animate.set_value(1.0)])
    self.until(4.0)

    # ------------------------------------------------------------ beat 4.2: the big zoom
    self.caption("Zoom in a thousandfold.", run_time=0.3)
    T = 8.4 - self.now()
    late = win(1 - 1.5 / T, 1.0)
    self.zoom_to(self.at(0, 0, 0), zoom=3.0, run_time=T, added=[
        sb_t.animate(rate_func=linear).set_value(1.0),
        *[s.animate.shift(o * 9.0) for s, o in slabs],
        FadeOut(f3c_group, rate_func=late),
        FadeOut(ember, rate_func=late),
        disc.animate(rate_func=late).scale(50.0),
    ])
    ember.clear_updaters()
    self.remove(*[s for s, _ in slabs], ember)

    # ------------------------------------------------------------ second tier (built once)
    deck = Circle(radius=3.2, fill_color="#0a0d18", fill_opacity=0.6,
                  stroke_color=EDGE, stroke_width=4)
    deck.move_to(self.at(0, 0, 0))
    deck_glow = Circle(radius=3.2, fill_opacity=0, stroke_color=EDGE, stroke_width=12, stroke_opacity=0.15)
    deck_glow.move_to(self.at(0, 0, 0))
    deck_all = VGroup(deck, deck_glow)
    zref(deck_all, self.at(0, 0, -50))

    tower_spec = [("wall", WALLC, -2.1, "wall"), ("V2", MINT, -0.7, "flux 2"),
                  ("V3", MINT, 0.7, "flux 3"), ("cas", EBLUE, 2.1, "Casimir")]
    towers = VGroup()
    pools = VGroup()
    for key, col, x, _ in tower_spec:
        h = TIER2[key] * HS
        p = Prism(dimensions=[0.9, 0.9, abs(h)], fill_color=col, fill_opacity=0.75, stroke_width=2)
        p.set_stroke(interpolate_color(ManimColor(col), ManimColor(WHITE), 0.45), width=2, opacity=0.9)
        p.move_to(self.at(x, 0, h / 2))
        towers.add(p)
        pool = Circle(radius=0.85, stroke_width=0, fill_color=col, fill_opacity=0.2)
        pool.move_to(self.at(x, 0, 0.005))
        pools.add(pool)
    zref(pools, self.at(0, 0, -40))
    cas = towers[3]
    for face in cas:
        zref(face, face.get_center() + np.array([0, 0, -100.0]))
    hc = ValueTracker(TIER2["cas"] * HS)

    def cas_up(m):
        h = max(0.02, -hc.get_value())
        cur = m.length_over_dim(2)
        c = m.get_center()
        if cur > 1e-6:
            m.stretch(h / cur, 2, about_point=np.array([c[0], c[1], self.S[2]]))

    g_core = Rectangle(width=0.5, height=0.1, stroke_width=0, fill_color=WGOLD, fill_opacity=1)
    g_core.move_to(self.at(0, -1.4, 0.01))
    glint_gold = VGroup(g_core, *glow(g_core, WGOLD, widths=((6, 0.35), (14, 0.14))))
    glint_gray = Rectangle(width=0.5, height=0.1, stroke_width=0, fill_color=GRY, fill_opacity=0.9)
    glint_gray.move_to(self.at(0.75, -1.4, 0.01))

    # ------------------------------------------------------------ beat 4.3
    self.caption("Inside the ember: a second set of energies.", run_time=0.3)
    self.play(FadeIn(deck_all), FadeIn(pools), FadeIn(towers),
              FadeOut(disc, scale=1.6), FadeIn(glint_gold), FadeIn(glint_gray),
              run_time=1.2)
    cas.add_updater(cas_up)
    self.until(10.0)

    # ------------------------------------------------------------ beat 4.4
    self.pull_back(run_time=1.6)
    self.until(11.8)

    # ------------------------------------------------------------ beat 4.5
    def flabel(text, point, size=24, color=INK):
        t = Text(text, font_size=size, color=color)
        t.move_to(point)
        return fo(t)

    lab_vals = [f"{TIER2['wall']:+.4f} wall", f"{TIER2['V2']:+.4f} flux 2",
                f"{TIER2['V3']:+.4f} flux 3", f"{TIER2['cas']:d} Casimir"]
    tower_labels = [
        flabel(lab_vals[0], self.at(-3.3, 0, TIER2["wall"] * HS + 0.45), color=WALLC),
        flabel(lab_vals[1], self.at(-0.7, 0, TIER2["V2"] * HS + 0.95), color=MINT),
        flabel(lab_vals[2], self.at(2.9, 0, TIER2["V3"] * HS + 0.75), color=MINT),
    ]
    cas_label = flabel(lab_vals[3], self.at(4.0, 0, -2.1), color=EBLUE)
    glint_labels = [
        flabel(f"{TIER2['rem']:.5f} remainder", self.at(-1.6, -2.1, 0.0), size=20, color=INK),
        flabel(f"{TIER2['shear']:.4f} shears, {TIER2['V1']:.5f} flux 1", self.at(1.0, -4.1, 0.0),
               size=20, color=GRY),
    ]
    self.caption("Three up near one third, Casimir down at minus one. (computed for this film)",
                 run_time=0.3)
    self.cam(center=self.at(0, 0, -0.5), phi=66, theta=-62, zoom=1.0, run_time=1.6,
             added=[FadeIn(l, rate_func=win(0.4, 1.0)) for l in tower_labels + [cas_label] + glint_labels])
    self.orbit(rate=-0.06)
    self.until(14.2)

    # ------------------------------------------------------------ beat 4.6: headline
    tier = VGroup(deck_all, pools, towers, glint_gold, glint_gray)
    hl_plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                         stroke_width=0, fill_color=BG, fill_opacity=0.6)
    hl_words = Text("A finite space has quantum vacuum energy.\nHere it is negative.",
                    font_size=64, color=INK, weight=BOLD, line_spacing=0.9)
    if hl_words.width > 12.4:
        hl_words.scale_to_fit_width(12.4)
    hl = self.fixed(VGroup(hl_plate, hl_words))
    self.play(FadeIn(hl), *self._caption_out(), dim(tier, 0.25),
              *[FadeOut(l) for l in tower_labels + [cas_label] + glint_labels],
              sb_vis.animate.set_value(0.0), run_time=0.8)
    self.wait(1.4)
    self.play(FadeOut(hl), dim(tier, 1.0), hc.animate.set_value(-0.02), run_time=0.6)
    self.remove(hl)
    self.until(17.0)

    # ------------------------------------------------------------ beat 4.7: the closed path
    WC = self.at(-4.8, 0, 1.25)
    WR, WA = 1.1, 0.15

    def wave(k):
        def f(t):
            r = WR + (WA * math.cos(k * t) if k else 0.0)
            return WC + np.array([r * math.cos(t), 0.0, r * math.sin(t)])
        return f

    w_ring = ParametricFunction(wave(0), t_range=[0, TAU, 0.05]).set_stroke(EBLUE, width=3, opacity=0.9)
    w_ring_glow = w_ring.copy().set_stroke(EBLUE, width=10, opacity=0.2)
    w_bos = ParametricFunction(wave(6), t_range=[0, TAU, 0.03]).set_stroke(INK, width=4.5)
    w_fer = ParametricFunction(wave(6.5), t_range=[0, TAU, 0.03]).set_stroke(STEEL, width=4.5)
    w_mark = Circle(radius=0.24, stroke_color=INK, stroke_width=4, fill_opacity=0)
    w_mark.rotate(PI / 2, axis=RIGHT)
    w_mark.move_to(WC + np.array([WR, 0, 0]))
    wave_loop = VGroup(w_ring_glow, w_ring, w_bos, w_fer, w_mark)

    cas_tex = MathTex(r"\rho_{\rm Cas}", "=", "-", r"\frac{256\,\Gamma(11/2)}{2\pi^{11/2}}",
                      r"\sum_{j\in(\mathbb Z+1/2)^5}", r"\frac{1}{|b_j|^{11}}", font_size=34)
    for i, col in ((0, EBLUE), (1, INK), (2, EBLUE), (3, GRY), (4, EBLUE), (5, EBLUE)):
        cas_tex[i].set_color(col)
    card_note = Text("schematic; the shortest paths wind all five short directions at once",
                     font_size=18, color=GRY)
    card_body = VGroup(cas_tex, card_note).arrange(DOWN, buff=0.12)
    cas_tex[4].set_opacity(0)
    cas_tex[5].set_opacity(0)
    card_note.set_opacity(0)

    self.caption("Bosons return unchanged, fermions flipped: the vacuum energy is negative.",
                 run_time=1.0,
                 added=[Create(w_ring_glow), Create(w_ring), Create(w_bos, rate_func=win(0.3, 1.0)),
                        sb_vis.animate.set_value(1.0)])
    self.card(card_body, run_time=1.4, added=[
        Create(w_fer, rate_func=win(0.0, 0.55)),
        FadeIn(w_mark, scale=3.0, rate_func=win(0.45, 0.8)),
        hc.animate.set_value(TIER2["cas"] * HS),
        FadeIn(cas_label, rate_func=win(0.5, 1.0)),
    ])
    self.until(20.2)

    # ------------------------------------------------------------ beat 4.8: loops
    xs = [-6.0, -3.8, -1.5, 0.9, 3.6]
    mults = [1, 1.1, 1.3, 1.6, 2]
    ZL = -0.35
    loops = VGroup()
    post_letters = []
    for x, m in zip(xs, mults):
        br = bright(SHORTEST * m)
        rad = 0.5 * m

        def f(t, x=x, rad=rad):
            return self.at(x + rad * math.cos(t), 0, ZL + rad * math.sin(t))

        loop = ParametricFunction(f, t_range=[0, TAU, 0.06])
        loop.set_stroke(EBLUE, width=2.5 + 6 * br, opacity=0.45 + 0.55 * br)
        if m == 1:
            loop = VGroup(loop.copy().set_stroke(EBLUE, width=28, opacity=0.14),
                          loop.copy().set_stroke(EBLUE, width=16, opacity=0.3), loop)
        loops.add(loop)
        txt = f"{br:.2g}" if m < 2 else f"1/{2 ** 11}"
        post_letters.append(flabel("length " + (str(SHORTEST) if m == 1 else f"x {m:g}"),
                                   self.at(x, 0, -1.75), size=22, color=INK))
        post_letters.append(flabel("energy " + txt, self.at(x, 0, -2.2), size=22,
                                   color="#7fb0ff" if m == 1 else GRY))

    self.orbit(rate=-0.03)
    self.caption("Short paths dominate: energy falls as one over length to the eleventh.",
                 run_time=0.5,
                 added=[FadeOut(wave_loop), FadeOut(tier), FadeOut(cas_label), *[FadeIn(l) for l in post_letters]])
    self.play(LaggedStart(*[Create(l) for l in loops], lag_ratio=0.25),
              cas_tex[4].animate(rate_func=win(0.0, 0.4)).set_opacity(1.0),
              cas_tex[5].animate(rate_func=win(0.3, 0.7)).set_opacity(1.0),
              run_time=2.4)
    self.play(Indicate(cas_tex[4][-1], scale_factor=1.9, color=EBLUE),
              card_note.animate.set_opacity(1.0), run_time=0.7)
    self.until(24.4)

    # ------------------------------------------------------------ beat 4.9: return
    self.stop_orbit()
    ember2 = make_ember(centre)
    T = 25.75 - self.now()
    self.cam(center=self.at(0, 0, 0), phi=0, theta=-90, zoom=1.0, run_time=max(T, 0.6), added=[
        *self._caption_out(), *self._card_out(),
        FadeOut(loops),
        *[FadeOut(l) for l in post_letters],
        FadeIn(ember2, shift=centre - g_core.get_center()),
    ])
    ember2.add_updater(pulse)


# ----------------------------------------------------------------------
# Act 5: Plus, minus, plus: a well (39 s)
# ----------------------------------------------------------------------
# ---- film palette (user art direction) ----
a05_AMBER = "#f5a623"
a05_CYAN = "#3fd8e8"
a05_EBLUE = "#2f7bff"
a05_WALL = "#ff6f59"
a05_MINT = "#7fe3b0"
a05_WGOLD = "#fff1c2"
a05_ROSE = "#f48fb1"
a05_LIME = "#c5e063"
a05_ICE = "#a9c4e8"
a05_STEEL = "#9fb3c8"
a05_GRAY = "#aeb6c2"
a05_DULL = "#8a6f72"
a05_PLATE = "#0b0e18"
a05_EDGE = "#cfd8e6"
a05_TEAL = "#35b5ae"

# ---- consts: only these are typed, everything else is computed ----
a05_LENGTHS = dict(X=1.68236e6, Y=8276.37, U=185.307, V=122.617, F=1243.52, W=93.2368, Z=196.492)
a05_TIER1 = dict(curv=1236, tens=-2473.4, flux=1237.4)
a05_TIER2 = dict(wall=0.33547, V2=0.33549, V3=0.32922, shear=0.00045144, V1=1.8544e-05,
                 cas=-1, rem=0.00035801, net=0.0010093)
a05_CALA = 333.1789
a05_CALB = 658.3576
a05_CALC = 326.1787
a05_STOPS = [1, 0.3, 0.1, 0.03, 0.01, 0.003, 0.001]
a05_EXAG = 6


def act_05(self):
    rng = random.Random(5)
    calA, calB, calC = a05_CALA, a05_CALB, a05_CALC
    TIER1, TIER2 = a05_TIER1, a05_TIER2
    NET_OVER_CURV = TIER2["net"] / TIER1["curv"]

    def Vslice(rho, C=calC):
        return calA * rho ** -18 - calB * rho ** -21 + C * rho ** -24

    RHO_MAX = (8 * calC / (6 * calA)) ** (1 / 3)
    V_MAX = Vslice(RHO_MAX)
    WINDOW = (1 / 4, 49 / 192)
    MODEL_R = calA * calC / calB ** 2
    s_term = 3.0 / calB
    s_sum = 0.75
    MAGN = round(s_sum / s_term)
    RHO_LO, RHO_SPAN = 0.94, 0.51

    def xof(rho):
        return -5.5 + 11 * (rho - RHO_LO) / RHO_SPAN

    X1 = xof(1.0)
    Z_MIN = Vslice(1.0) * s_sum
    WELL = self.at(X1, -0.1, Z_MIN + 0.1)

    # ------------------------------------------------------------ background
    haze = VGroup()
    for col, pos, w, h, op in [("#5b3fa8", (-4.2, 2.3), 12, 6.5, 0.035),
                               ("#1f7f86", (4.2, -2.0), 12, 6.5, 0.035),
                               ("#c97a4a", (0.0, -4.3), 17, 1.8, 0.03)]:
        for k in (1.0, 0.7, 0.42):
            e = Ellipse(width=w * k, height=h * k, stroke_width=0, fill_color=col, fill_opacity=op)
            e.move_to([pos[0], pos[1], 0])
            haze.add(e)
    haze.set_z_index(-20)
    haze.t = 0.0
    haze.s = 1.0

    def haze_upd(m, dt):
        m.t += dt
        s = 1.02 + 0.02 * math.sin(TAU * m.t / 6.0)
        m.scale(s / m.s)
        m.s = s

    haze.add_updater(haze_upd)

    def star_layer(n, rlo, rhi, olo, ohi, tint):
        g = VGroup()
        for _ in range(n):
            c = INK
            if tint and rng.random() < 0.3:
                c = rng.choice([a05_TEAL, "#e8b48a"])
            d = Dot([rng.uniform(-8, 8), rng.uniform(-4.75, 4.75), 0], radius=rng.uniform(rlo, rhi),
                    color=c, fill_opacity=rng.uniform(olo, ohi), stroke_width=0)
            g.add(d)
        return g

    def drift(speed):
        def f(m, dt):
            m.shift(RIGHT * speed * dt)
            for d in m:
                if d.get_x() > 8:
                    d.shift(LEFT * 16)
        return f

    far = star_layer(80, 0.012, 0.03, 0.25, 0.6, False).set_z_index(-30)
    near = star_layer(30, 0.03, 0.05, 0.5, 0.85, True).set_z_index(-10)
    far.add_updater(drift(0.02))
    near.add_updater(drift(0.07))
    self.add_fixed_in_frame_mobjects(far, haze, near)

    # ------------------------------------------------------------ scale bar
    sbt = ValueTracker(0.0)  # log10 of the bar value
    SBX, SBY0, SBH = 6.1, -0.9, 2.4
    sb_bar = VGroup(Line([SBX, SBY0, 0], [SBX, SBY0 + SBH, 0]),
                    Line([SBX - 0.14, SBY0, 0], [SBX + 0.14, SBY0, 0]),
                    Line([SBX - 0.14, SBY0 + SBH, 0], [SBX + 0.14, SBY0 + SBH, 0]))
    sb_bar.set_stroke(INK, 3.5)
    sb_note = Text("1 = the\nCasimir energy", font_size=18, color=a05_GRAY, line_spacing=0.8)
    sb_note.move_to([SBX, SBY0 + SBH + 1.05, 0])
    if sb_note.get_right()[0] > 6.55:
        sb_note.shift(LEFT * (sb_note.get_right()[0] - 6.55))
    sb_nums = VGroup()
    for i, v in enumerate(a05_STOPS):
        t = Text(f"{v:g}", font_size=30, color=INK).move_to([SBX - 0.05, SBY0 + SBH + 0.38, 0])
        t.set_opacity(1.0 if i == 0 else 0.0)
        sb_nums.add(t)
    sb_logs = [math.log10(v) for v in a05_STOPS]

    def sb_nums_upd(m):
        val = sbt.get_value()
        best = min(range(len(sb_logs)), key=lambda i: abs(sb_logs[i] - val))
        for i, t in enumerate(m):
            t.set_opacity(1.0 if i == best else 0.0)

    sb_nums.add_updater(sb_nums_upd)
    sb_stick = Rectangle(width=0.13, height=SBH, stroke_width=0, fill_color=a05_EBLUE, fill_opacity=0.95)
    sb_stick.move_to([SBX + 0.7, SBY0, 0], aligned_edge=DOWN)

    def sb_stick_upd(m):
        h = min(SBH / 10 ** sbt.get_value(), 9.0)
        m.stretch_to_fit_height(h)
        m.move_to([SBX + 0.7, SBY0, 0], aligned_edge=DOWN)

    sb_stick.add_updater(sb_stick_upd)
    scale_bar = VGroup(sb_bar, sb_note, sb_nums, sb_stick).set_z_index(55)
    self.add_fixed_in_frame_mobjects(scale_bar)

    # ------------------------------------------------------------ ember
    anchor = VectorizedPoint(self.at(0, 0, 0.05))
    e_scale = ValueTracker(1.0)
    e_level = ValueTracker(1.0)
    e_r = [0.26, 0.12, 0.05]
    e_o = [0.12, 0.35, 1.0]
    ember = VGroup(*[Dot(self.at(0, 0, 0.05), radius=r, color=a05_WGOLD, fill_opacity=o, stroke_width=0)
                     for r, o in zip(e_r, e_o)])
    ember.t = 0.0

    def ember_upd(m, dt):
        m.t += dt
        pulse = 1.075 + 0.075 * math.sin(TAU * m.t / 1.4)
        c = anchor.get_center()
        for d, r, o in zip(m, e_r, e_o):
            k = e_scale.get_value() * (pulse if r > 0.06 else 1.0)
            d.set_width(2 * r * k)
            d.move_to(c)
            d.set_fill(opacity=o * e_level.get_value())

    ember.add_updater(ember_upd)
    ember.set_z_index(40)
    self.add(anchor)
    self.add_fixed_orientation_mobjects(ember)

    # ------------------------------------------------------------ text helpers
    def cap_anims(text):
        outs = self._caption_out()
        if not text:
            return outs
        words = Text(text, slant=ITALIC, font_size=30 if len(text) <= 60 else 28, color=INK)
        if words.width > 12.4:
            words.scale_to_fit_width(12.4)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        g = VGroup(plate, words)
        g.to_edge(DOWN, buff=0.35)
        g.set_z_index(60)
        self.fixed(g)
        self._cap = g
        return [FadeIn(g)] + outs

    def card_anims(body):
        outs = self._card_out()
        plate = RoundedRectangle(width=body.width + 0.7, height=body.height + 0.5, corner_radius=0.15,
                                 fill_color=a05_PLATE, fill_opacity=0.82,
                                 stroke_color=a05_EDGE, stroke_width=1.5, stroke_opacity=0.7)
        plate.move_to(body)
        halo = plate.copy().set_fill(opacity=0).set_stroke(a05_EDGE, 5, 0.12)
        g = VGroup(halo, plate, body)
        g.to_edge(UP, buff=0.3)
        g.set_z_index(60)
        self.fixed(g)
        self._card = g
        return [FadeIn(g)] + outs

    def stand(mob, x, z, y=-0.03):
        mob.rotate(PI / 2, axis=RIGHT)
        mob.move_to(self.at(x, y, z))
        return mob

    def tube(points, color, width, glow_w=None, glow_o=0.16):
        core = VMobject().set_points_as_corners(points).set_stroke(color, width, 1.0)
        halo = VMobject().set_points_as_corners(points).set_stroke(color, glow_w or width * 2.6, glow_o)
        return VGroup(halo, core)

    # ============================================================ 5.1 breathing
    rho_t = ValueTracker(1.0)
    names = ["X", "Y", "U", "V", "F", "W", "Z"]
    bars = VGroup()
    BAR_L, BAR_H = -5.5, 0.26
    for i, nm in enumerate(names):
        y = 0.5 - 0.55 * i
        length = 1.6 * math.log10(a05_LENGTHS[nm])
        power = 2.5 if nm in ("X", "Y") else 1.0
        base = Rectangle(width=length, height=BAR_H, stroke_color=INK, stroke_width=1.5,
                         stroke_opacity=0.6, fill_color=INK, fill_opacity=0.8 if power > 1 else 0.5)
        base.move_to(self.at(BAR_L, y, 0.02), aligned_edge=LEFT)
        ext = Rectangle(width=0.01, height=BAR_H, stroke_width=0, fill_color=a05_STEEL, fill_opacity=0.95)
        end = self.at(BAR_L + length, y, 0.02)

        def ext_upd(m, end=end, power=power):
            w = 1.6 * math.log10(rho_t.get_value() ** power) * a05_EXAG
            m.stretch_to_fit_width(max(w, 0.01))
            m.move_to(end, aligned_edge=LEFT)

        ext.add_updater(ext_upd)
        ext_upd(ext)
        lab = Text(nm, font_size=28, color=INK).move_to(self.at(BAR_L - 0.4, y, 0.02))
        bars.add(base, ext, lab)
    bars_note = Text(f"schematic, log scale; change exaggerated x{a05_EXAG}", font_size=20, color=a05_GRAY)
    bars_note.move_to(self.at(2.5, -2.25, 0.02))
    bars.add(bars_note)

    ROD_L, ROD_H = 3.0, 0.24
    rod_a = Rectangle(width=ROD_L, height=ROD_H, stroke_color=a05_AMBER, stroke_width=6, stroke_opacity=0.25,
                      fill_color=a05_AMBER, fill_opacity=0.95)
    rod_b = Rectangle(width=ROD_L, height=ROD_H, stroke_color=a05_CYAN, stroke_width=6, stroke_opacity=0.25,
                      fill_color=a05_CYAN, fill_opacity=0.95)
    junction = self.at(0, 1.5, 0.02)

    def rod_upd(edge):
        def f(m):
            m.stretch_to_fit_width(ROD_L * rho_t.get_value() ** -4)
            m.move_to(junction, aligned_edge=edge)
        return f

    rod_a.add_updater(rod_upd(RIGHT))
    rod_b.add_updater(rod_upd(LEFT))
    rod_upd(RIGHT)(rod_a)
    rod_upd(LEFT)(rod_b)
    rod_la = MathTex("a", color=a05_AMBER, font_size=44).move_to(self.at(-1.3, 1.98, 0.02))
    rod_lb = MathTex(r"\ell_B", color=a05_CYAN, font_size=44).move_to(self.at(1.3, 1.98, 0.02))
    rods = VGroup(rod_a, rod_b, rod_la, rod_lb)

    f5a = MathTex(r"(X,Y)", r"\propto", r"\rho^{5/2}", r",\quad", r"(U,V,F,W,Z)", r"\propto", r"\rho",
                  color=INK)
    f5a.scale_to_fit_width(8.0)
    f5a[2].set_color(a05_STEEL)
    f5a[6].set_color(a05_STEEL)
    f5a.move_to(self.at(0, 3.0, 0.02))
    f5a_plate = RoundedRectangle(width=f5a.width + 0.8, height=f5a.height + 0.5, corner_radius=0.15,
                                 fill_color=a05_PLATE, fill_opacity=0.82,
                                 stroke_color=a05_EDGE, stroke_width=1.5, stroke_opacity=0.7)
    f5a_plate.move_to(self.at(0, 3.0, 0.01))
    f5a_group = VGroup(f5a_plate, f5a)

    self.play(FadeIn(bars), FadeIn(rods), FadeIn(f5a_group),
              anchor.animate.move_to(self.at(0, 1.5, 0.05)),
              *cap_anims("The shape can breathe and keep the first cancellation."), run_time=0.8)
    self.play(rho_t.animate(rate_func=there_and_back).set_value(1.12),
              Indicate(f5a[2], color=a05_STEEL, scale_factor=1.35, rate_func=there_and_back),
              run_time=3.2)
    self.until(6.0)

    # ============================================================ plot objects
    rail = tube([self.at(-5.5, 0, 0), self.at(5.5, 0, 0)], a05_TEAL, 5, 14, 0.22)
    wall = Rectangle(width=11, height=9, stroke_color=a05_EDGE, stroke_width=2, stroke_opacity=0.35,
                     fill_color="#7f93c8", fill_opacity=0.08)
    wall.rotate(PI / 2, axis=RIGHT).move_to(self.at(0, 0.05, 0))
    grid = VGroup()
    for gy in (-1.2, -2.4, -3.6):
        grid.add(Line(self.at(-5.5, gy, 0), self.at(5.5, gy, 0)))
    for gx in (-5.5, -2.75, 0, 2.75, 5.5):
        grid.add(Line(self.at(gx, -3.6, 0), self.at(gx, 0, 0)))
    grid.set_stroke(a05_TEAL, 2.5, 0.2)
    ticks = VGroup()
    for k in range(5):
        rho = 1.0 + 0.1 * k
        ticks.add(Line(self.at(xof(rho), -0.02, -0.16), self.at(xof(rho), -0.02, 0.16)).set_stroke(INK, 4, 0.9))
        ticks.add(stand(Text(f"{rho:.1f}", font_size=22, color=a05_GRAY), xof(rho), -0.55))
    axis_word = stand(Text("rho: size, larger to the right", font_size=20, color=a05_STEEL), 3.5, -1.05)
    plot = VGroup(wall, grid, rail, ticks, axis_word)

    def term_points(fn, zmax):
        pts = []
        n = 140
        for i in range(n + 1):
            rho = RHO_LO + RHO_SPAN * i / n
            z = fn(rho) * s_term
            if abs(z) > zmax:
                continue
            pts.append(self.at(xof(rho), 0, z))
        return pts

    termA = tube(term_points(lambda r: calA * r ** -18, 4.4), a05_ROSE, 7)
    termB = tube(term_points(lambda r: -calB * r ** -21, 4.4), a05_LIME, 7)
    termC = tube(term_points(lambda r: calC * r ** -24, 4.4), a05_ICE, 7)

    CHIP = 1.2  # chip width per unit of |Casimir|

    def strip(z, chips, words, color, size=22):
        g = VGroup()
        x = 1.2
        for col, w, overlap in chips:
            w = max(w, 0.05)
            if overlap:
                x -= w + 0.06
            c = Rectangle(width=w, height=0.3, stroke_width=0, fill_color=col, fill_opacity=1.0)
            c.rotate(PI / 2, axis=RIGHT)
            c.move_to(self.at(x, -0.06 if overlap else -0.03, z), aligned_edge=LEFT)
            g.add(c)
            x += w + 0.06
        t = Text(words, font_size=size, color=color)
        stand(t, 0, z)
        t.shift(RIGHT * (self.at(x + 0.12, 0, 0)[0] - t.get_left()[0]))
        g.add(t)
        return g

    stripA = strip(2.2, [(a05_WGOLD, TIER2["rem"] * CHIP, False), (a05_WALL, TIER2["wall"] * CHIP, False),
                         (a05_GRAY, TIER2["shear"] * CHIP, False)], "remainder + wall", a05_ROSE)
    stripB = strip(-1.75, [(a05_EBLUE, abs(TIER2["cas"]) * CHIP, False),
                           (a05_MINT, (TIER2["V1"] + TIER2["V2"]) * CHIP, True)],
                   "Casimir - fluxes 1, 2", a05_LIME)
    stripC = strip(1.6, [(a05_MINT, TIER2["V3"] * CHIP, False)], "flux 3: both long directions", a05_ICE, 20)

    f5b = MathTex(r"\frac{V}{M_4^2}", "=", r"\frac{\mathcal A}{\rho^{18}}", "-",
                  r"\frac{\mathcal B}{\rho^{21}}", "+", r"\frac{\mathcal C}{\rho^{24}}",
                  color=INK, font_size=40)
    f5b[2].set_color(a05_ROSE)
    f5b[4].set_color(a05_LIME)
    f5b[6].set_color(a05_ICE)
    for i in (3, 4, 5, 6):
        f5b[i].set_opacity(0)

    # ============================================================ 5.2 headline
    hl_plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                         stroke_width=0, fill_color=BG, fill_opacity=0.88)
    hl_words = Text("Plus, minus, plus:\ntogether they make a well", font_size=72, color=INK,
                    weight=BOLD, line_spacing=0.9)
    if hl_words.width > 12.0:
        hl_words.scale_to_fit_width(12.0)
    headline = VGroup(hl_plate, hl_words).set_z_index(100)
    self.fixed(headline)
    self.play(FadeIn(headline), FadeOut(bars), FadeOut(rods), FadeOut(f5a_group),
              *cap_anims(None), anchor.animate.move_to(self.at(0, 0, 0.05)),
              e_level.animate.set_value(0.5), run_time=0.7)
    self.wait(1.3)
    self.play(FadeOut(headline), FadeIn(plot), run_time=0.6)
    self.remove(headline)
    self.until(8.6)

    # ============================================================ 5.3 tilt, first term
    self.cam(center=self.at(0, 0, 1.2), phi=72, theta=-90, zoom=1.0, run_time=1.8,
             added=[anchor.animate.move_to(self.at(X1, -0.1, 0.05)), near.animate.shift(DOWN * 0.9)])
    self.orbit(0.011)
    self.play(Create(termA, lag_ratio=0), FadeIn(stripA), *card_anims(f5b), run_time=1.2)
    self.play(*cap_anims("First term: pushes outward. (straight slice, computed for this film)"),
              run_time=0.4)
    self.until(12.0)

    # ============================================================ 5.4 middle term
    self.play(*cap_anims("Middle term, negative: pulls back in. Casimir minus two fluxes."), run_time=0.4)
    self.move_camera(frame_center=self.at(0, 0, 0.2), run_time=0.8)
    self.play(Create(termB, lag_ratio=0), FadeIn(stripB),
              f5b[3].animate.set_opacity(1), f5b[4].animate.set_opacity(1), run_time=1.2)
    self.until(14.6)

    # ============================================================ 5.5 last term
    self.play(*cap_anims("Last term: stops the collapse."), run_time=0.4)
    self.play(Create(termC, lag_ratio=0), FadeIn(stripC),
              f5b[5].animate.set_opacity(1), f5b[6].animate.set_opacity(1), run_time=1.2)
    self.until(17.0)

    # ============================================================ 5.6 the sum
    r_t = ValueTracker(MODEL_R)

    def build_sum(r):
        C = r * calB ** 2 / calA
        pts = []
        n = 120
        for i in range(n + 1):
            rho = RHO_LO + RHO_SPAN * i / n
            z = Vslice(rho, C) * s_sum
            if z > 4.0:
                continue
            pts.append((xof(rho), max(z, -3.0)))
        segs = []
        cur = [pts[0]]
        for p, qq in zip(pts, pts[1:]):
            if (p[1] < 0) != (qq[1] < 0):
                t = p[1] / (p[1] - qq[1])
                mid = (p[0] + t * (qq[0] - p[0]), 0.0)
                cur.append(mid)
                segs.append(cur)
                cur = [mid]
            cur.append(qq)
        segs.append(cur)
        g = VGroup()
        for s in segs:
            if len(s) < 2:
                continue
            neg = sum(z for _, z in s) / len(s) < 0
            col = a05_DULL if neg else INK
            g.add(tube([self.at(x, -0.05, z) for x, z in s], col, 9, 22, 0.16))
        return g

    sum_static = build_sum(MODEL_R)
    sum_label = stand(Text(f"sum magnified x{MAGN}", font_size=20, color=INK), 3.7, 1.05)
    XM, ZM = xof(RHO_MAX), V_MAX * s_sum
    mark_dot = Dot(radius=0.09, color=INK).rotate(PI / 2, axis=RIGHT).move_to(self.at(XM, -0.08, ZM))
    mark_max = stand(Text(f"{V_MAX:.2f}", font_size=24, color=INK), XM + 0.75, ZM + 0.22, y=-0.08)
    mark_min = stand(Text("1 = the\nvacuum energy", font_size=20, color=INK, line_spacing=0.8),
                     0, 0.42, y=-0.08)
    mark_min.shift(RIGHT * (self.at(X1 + 0.45, 0, 0)[0] - mark_min.get_left()[0]))
    marks = VGroup(mark_dot, mark_max, mark_min)
    terms = VGroup(termA, termB, termC, stripA, stripB, stripC)

    self.play(*cap_anims("Each term is hundreds tall; their sum, magnified, is a well."), run_time=0.4)
    self.move_camera(frame_center=self.at(0, 0, 1.4), run_time=1.0, added_anims=[dim(terms, 0.2)])
    self.play(Create(sum_static, lag_ratio=0), FadeIn(sum_label), run_time=1.6)
    self.play(FadeIn(marks), anchor.animate.move_to(WELL), e_level.animate.set_value(1.0), run_time=0.6)
    self.until(20.6)

    # ============================================================ 5.7 the dial
    HUB = self.at(0.6, -2.4, 0.05)
    TILT = 35 * DEGREES
    D_UP = np.array([0.0, math.cos(TILT), math.sin(TILT)])
    D_R = 1.8
    R_LO, R_HI = 0.247, 0.258

    def dpt(xl, yl):
        return HUB + xl * RIGHT + yl * D_UP

    def dang(r):
        return (160 - 140 * (r - R_LO) / (R_HI - R_LO)) * DEGREES

    def dpolar(r, rad):
        a = dang(r)
        return dpt(rad * math.cos(a), rad * math.sin(a))

    def darc(r0, r1, rad, n=40):
        return [dpolar(r0 + (r1 - r0) * i / n, rad) for i in range(n + 1)]

    face_pts = darc(R_LO - 0.0006, R_HI + 0.0006, D_R + 0.32) + [dpt(2.25, -0.62), dpt(-2.25, -0.62)]
    d_face = Polygon(*face_pts, stroke_color=a05_EDGE, stroke_width=1.5, stroke_opacity=0.6,
                     fill_color=a05_PLATE, fill_opacity=0.8)
    d_track = VMobject().set_points_as_corners(darc(R_LO, R_HI, D_R)).set_stroke(a05_DULL, 8, 1.0)
    d_win = tube(darc(WINDOW[0], WINDOW[1], D_R), INK, 10, 24, 0.18)
    d_ticks = VGroup()
    n_ticks = int(round((R_HI - R_LO) / 0.001))
    for i in range(n_ticks + 1):
        r = R_LO + 0.001 * i
        d_ticks.add(Line(dpolar(r, D_R - 0.14), dpolar(r, D_R + 0.14)).set_stroke(INK, 2.5, 0.75))

    def dtext(s, size, color, pos):
        t = Text(s, font_size=size, color=color)
        t.rotate(TILT, axis=RIGHT)
        t.move_to(pos)
        return t

    d_lo = dtext(f"{WINDOW[0]:.2f}", 24, INK, dpolar(WINDOW[0], D_R * 0.56) + 0.12 * LEFT)
    d_hi = dtext(f"{WINDOW[1]:.4f}", 24, INK, dpolar(WINDOW[1], D_R * 0.56) + 0.12 * RIGHT)
    d_ill = dtext("illustration", 24, a05_DULL, dpt(0, -0.3))
    d_model = dtext(f"the paper's model: {MODEL_R:.4f}", 24, INK, dpt(0, -0.3))
    d_ill.set_opacity(0)
    needle = Line(dpolar(MODEL_R, D_R * 0.72), dpolar(MODEL_R, D_R * 1.1)).set_stroke(INK, 9, 1.0)
    needle.add_updater(lambda m: m.put_start_and_end_on(dpolar(r_t.get_value(), D_R * 0.72),
                                                        dpolar(r_t.get_value(), D_R * 1.1)))
    dial = VGroup(d_face, d_track, d_win, d_ticks, d_lo, d_hi, d_ill, d_model, needle)

    f5c = MathTex(r"\frac{1}{4}", "<", r"\frac{\mathcal A\mathcal C}{\mathcal B^2}", "<", r"\frac{49}{192}",
                  color=INK, font_size=40)
    glyphs = list(f5c[2])
    bar = min(glyphs, key=lambda g: g.height)
    upper = sorted([g for g in glyphs if g is not bar and g.get_center()[1] > bar.get_center()[1]],
                   key=lambda g: g.get_center()[0])
    lower = sorted([g for g in glyphs if g is not bar and g.get_center()[1] < bar.get_center()[1]],
                   key=lambda g: g.get_center()[0])
    if len(upper) == 2 and len(lower) == 2:
        upper[0].set_color(a05_ROSE)
        upper[1].set_color(a05_ICE)
        lower[0].set_color(a05_LIME)
        lower[1].set_color(a05_LIME)

    sum_live = always_redraw(lambda: build_sum(r_t.get_value()))
    self.play(*cap_anims("Illustration: below the window it sinks; above, the well vanishes."), run_time=0.4)
    self.remove(sum_static)
    self.add(sum_live)
    self.play(FadeIn(dial), *card_anims(f5c), run_time=0.6)
    self.play(r_t.animate.set_value(0.248), FadeOut(marks), e_level.animate.set_value(0.0),
              d_model.animate(rate_func=squish_rate_func(smooth, 0, 0.3)).set_opacity(0),
              d_ill.animate(rate_func=squish_rate_func(smooth, 0, 0.3)).set_opacity(1), run_time=1.4)
    self.play(r_t.animate.set_value(0.257), run_time=1.6)
    self.play(r_t.animate.set_value(MODEL_R), run_time=1.0)
    self.until(25.8)

    # ============================================================ 5.8 home
    self.play(r_t.animate(rate_func=there_and_back).set_value(MODEL_R - 0.0004), run_time=0.3)
    r_t.set_value(MODEL_R)
    self.play(d_ill.animate.set_opacity(0), d_model.animate.set_opacity(1), FadeIn(marks),
              e_level.animate.set_value(1.0),
              *cap_anims(f"The paper's model: {MODEL_R:.4f}. The flux integers were chosen to land here."),
              run_time=0.5)
    sum_live.clear_updaters()
    self.until(28.0)
    self.stop_orbit()
    th = self.camera.get_theta() / DEGREES

    # ============================================================ 5.9 the second dive
    mant, expo = f"{NET_OVER_CURV:.0e}".split("e")
    ratio_txt = f"{mant} x 10^{int(expo)}"
    net_label = Text(f"{TIER2['net']:+.4f}", font_size=30, color=INK)
    net_label.move_to(WELL + 0.8 * RIGHT)
    net_label.set_opacity(0)
    net_label.set_z_index(41)
    self.add_fixed_orientation_mobjects(net_label)
    self.cam(center=WELL, zoom=3.0, phi=72, theta=th, run_time=3.4,
             added=[sbt.animate.set_value(-3.0), e_scale.animate.set_value(5.0),
                    dim(dial, 0.2), dim(mark_min, 0.0), near.animate.shift(LEFT * 1.2 + UP * 0.5),
                    net_label.animate(rate_func=squish_rate_func(smooth, 0.7, 1.0)).set_opacity(1),
                    *[a.set_rate_func(squish_rate_func(smooth, 0, 0.2)) or a for a in
                      (self._card_out() + cap_anims(f"Net energy over curvature energy: {ratio_txt}."))]])
    self.orbit(0.011)
    self.until(32.2)

    # ============================================================ 5.10 hold
    self.play(e_scale.animate(rate_func=there_and_back).set_value(6.2), run_time=1.0)
    self.until(33.6)

    # ============================================================ 5.11 pull back
    self.cam(center=self.at(0, 0, 1.4), zoom=1.0, phi=72, theta=th, run_time=2.2,
             added=[sbt.animate.set_value(0.0), e_scale.animate.set_value(1.0),
                    near.animate.shift(RIGHT * 1.2 + DOWN * 0.5), dim(mark_min, 1.0),
                    net_label.animate(rate_func=squish_rate_func(smooth, 0, 0.3)).set_opacity(0),
                    *[a.set_rate_func(squish_rate_func(smooth, 0, 0.25)) or a for a in cap_anims(
                        f"Along a straight path the barrier is {V_MAX:.2f}. The true pass is lower.")]])
    self.remove(net_label)
    self.orbit(0.011)
    self.play(Indicate(mark_max, color=INK, scale_factor=1.6), Indicate(mark_dot, color=INK, scale_factor=2.2),
              run_time=0.6)
    self.until(36.4)

    # ============================================================ 5.12 return
    left = max(0.6, 37.75 - self.now())
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=left,
             added=[*cap_anims(None), FadeOut(marks), FadeOut(dial),
                    anchor.animate.move_to(self.at(0, 0, 0.05)), near.animate.shift(UP * 0.9)])


# ----------------------------------------------------------------------
# Act 6: The landscape is a canyon (30 s)
# ----------------------------------------------------------------------
def act_06(self):
    # ------------------------------------------------------------ colours
    AMBER, CYAN, EBLUE = "#f5a623", "#3fd8e8", "#2f7bff"
    WG = "#fff1c2"          # white-gold: the ball / ember only
    TEAL, VIOLET, WARM = "#1f7f86", "#5b3fa8", "#c97a4a"
    SG = "#aeb6c2"

    # ------------------------------------------------------------ consts
    LENGTHS = dict(X=1.68236e6, Y=8276.37, U=185.307, V=122.617,
                   F=1243.52, W=93.2368, Z=196.492)
    q = (2 * math.pi) ** 3
    a_tw = 4 * LENGTHS["F"] / (LENGTHS["X"] * LENGTHS["Y"])
    lB = 8 * q / (LENGTHS["U"] * LENGTHS["V"] * LENGTHS["F"] * LENGTHS["Z"])
    RATIO = a_tw / lB
    FLOOR_TABLE = [
        (0.67, 5.037), (0.705, 3.772), (0.741, 2.825), (0.779, 2.136),
        (0.819, 1.651), (0.861, 1.328), (0.905, 1.131), (0.951, 1.029),
        (1, 1), (1.051, 1.023), (1.105, 1.083), (1.162, 1.168),
        (1.221, 1.266), (1.284, 1.371), (1.35, 1.476), (1.419, 1.576),
        (1.492, 1.67), (1.649, 1.827), (1.822, 1.936), (2.014, 1.996),
        (2.226, 2.011), (2.46, 1.987), (2.718, 1.93), (3.004, 1.848),
        (3.32, 1.748), (3.669, 1.635), (4.055, 1.516), (4.482, 1.393),
        (4.953, 1.271)]
    LOGR = np.log(np.array([r for r, _ in FLOOR_TABLE], dtype=float))
    VALS = np.array([v for _, v in FLOOR_TABLE], dtype=float)
    S0, S1 = float(LOGR[0]), float(LOGR[-1])

    def Vfloor(s):
        return float(np.interp(s, LOGR, VALS))

    WALL = 1.226e6
    ONE_PCT = WALL * 0.01 ** 2
    PASS_RATIO, PASS_RISE = 2.19, 1.02

    # drawing scales of the canyon (the cross profile is a DRAWN wall)
    KX, SMID, HALF, KZ, WALLH, ZCLIP = 5.5, 0.6, 2.2, 0.9, 2.8, 3.4

    def xs(s):
        return KX * (s - SMID)

    def zsurf(s, y):
        return min(KZ * (Vfloor(s) - 1.0) + WALLH * (y / HALF) ** 2, ZCLIP)

    def zxy(x, y):
        s = min(max(x / KX + SMID, S0), S1)
        return zsurf(s, y)

    X_BASIN = xs(0.0)
    X_PASS = xs(math.log(PASS_RATIO))
    Y_BALL = math.copysign(0.05, 1.0 - RATIO)   # a hair toward the cyan side
    BALL_POS = self.at(X_BASIN, Y_BALL, 0.16)
    EMBER_POS = self.at(0, 0, 0.05)

    # ------------------------------------------------------------ background
    rng = random.Random(6)
    far_pt = VectorizedPoint(self.at(0, 0, -5000))

    def behind(mob, ref=far_pt):
        for m in mob.family_members_with_points():
            m.shade_in_3d = True
            m.z_index_group = ref
        return mob

    haze = VGroup()
    for col, (w, h), pos, op in [(VIOLET, (12.0, 7.0), (-4.2, 2.4), 0.034),
                                 (TEAL, (12.0, 7.0), (4.4, -2.3), 0.034),
                                 (WARM, (17.0, 1.8), (0.0, -4.3), 0.03),
                                 (EBLUE, (8.0, 4.0), (1.0, 0.6), 0.014)]:
        for k in (1.0, 0.72, 0.46):
            e = Ellipse(width=w * k, height=h * k, stroke_width=0,
                        fill_color=col, fill_opacity=op)
            e.move_to([pos[0], pos[1], 0])
            haze.add(e)
    BW, BH = 16.0, 9.5
    stars_far = VGroup()
    for _ in range(90):
        d = Dot([rng.uniform(-BW / 2, BW / 2), rng.uniform(-BH / 2, BH / 2), 0],
                radius=rng.uniform(0.012, 0.03), color=INK,
                fill_opacity=rng.uniform(0.25, 0.6))
        stars_far.add(d)
    stars_near = VGroup()
    for i in range(35):
        col = INK if i % 5 else (TEAL if i % 2 else WARM)
        d = Dot([rng.uniform(-BW / 2, BW / 2), rng.uniform(-BH / 2, BH / 2), 0],
                radius=rng.uniform(0.03, 0.05), color=col,
                fill_opacity=rng.uniform(0.5, 0.85))
        stars_near.add(d)
    for layer in (haze, stars_far, stars_near):
        behind(layer)
        self.add_fixed_in_frame_mobjects(layer)

    def drifter(speed, par):
        st = {"th": self.camera.get_theta(), "ph": self.camera.get_phi()}

        def up(g, dt):
            th, ph = self.camera.get_theta(), self.camera.get_phi()
            dx = speed * dt - par * (th - st["th"])
            dy = 0.6 * par * (ph - st["ph"])
            st["th"], st["ph"] = th, ph
            for d in g:
                d.shift(np.array([dx, dy, 0.0]))
                x, y = d.get_center()[:2]
                if x > BW / 2:
                    d.shift(LEFT * BW)
                elif x < -BW / 2:
                    d.shift(RIGHT * BW)
                if y > BH / 2:
                    d.shift(DOWN * BH)
                elif y < -BH / 2:
                    d.shift(UP * BH)
        return up

    stars_far.add_updater(drifter(0.02, 0.3))
    stars_near.add_updater(drifter(0.07, 1.2))
    hz = {"t": 0.0, "k": 1.0}

    def breathe(m, dt):
        hz["t"] += dt
        k = 1.02 + 0.02 * math.sin(TAU * hz["t"] / 6.0)
        m.scale(k / hz["k"])
        hz["k"] = k

    haze.add_updater(breathe)

    # ------------------------------------------------------------ ember / ball
    def orb(radius, opacity, res):
        s = Sphere(center=EMBER_POS, radius=radius, resolution=res,
                   checkerboard_colors=False, fill_color=WG,
                   fill_opacity=opacity, stroke_width=0)
        s.set_fill(WG, opacity=opacity)
        s.set_stroke(WG, width=0, opacity=0)
        return s

    core = orb(0.05, 1.0, (10, 6))
    shell1 = orb(0.12, 0.35, (8, 5))
    shell2 = orb(0.26, 0.12, (8, 5))
    ball = VGroup(shell2, shell1, core)
    self.add(ball)

    def pulser(phase):
        st = {"t": phase, "k": 1.0}

        def up(m, dt):
            st["t"] += dt
            k = 1.075 + 0.075 * math.sin(TAU * st["t"] / 1.4)
            m.scale(k / st["k"])
            st["k"] = k
        return up

    shell1.add_updater(pulser(0.0))
    shell2.add_updater(pulser(0.3))

    def resize(sph, radius, pos):
        return sph.animate.scale(2 * radius / sph.width).move_to(pos)

    # ------------------------------------------------------------ 6.1 headline
    self.headline("The landscape\nis a canyon", hold=1.5, size=72, fade=0.6)

    # ------------------------------------------------------------ build the canyon (once)
    canyon = Surface(lambda u, v: self.at(xs(u), v, zsurf(u, v)),
                     u_range=[S0, S1], v_range=[-HALF, HALF],
                     resolution=(36, 16), checkerboard_colors=False,
                     fill_opacity=0.5, stroke_width=0.6)
    for face in canyon:
        c = face.get_center() - self.S
        side = AMBER if c[1] < 0 else CYAN
        t = min(max((abs(c[1]) - 0.14) / 0.7, 0.0), 1.0)
        col = interpolate_color(ManimColor(EBLUE), ManimColor(side), t)
        rise = min(WALLH * (c[1] / HALF) ** 2 / WALLH, 1.0)
        op = 0.62 - 0.36 * rise
        op *= min(max((KX - c[0]) / 1.2, 0.0), 1.0)              # far end -> haze
        op *= 0.3 + 0.7 * min(max((c[0] + KX) / 1.1, 0.0), 1.0)  # glassy head wall
        face.set_fill(col, opacity=op)
        face.set_stroke(col, width=0.6, opacity=0.6 * op)

    def curve(y, x0, x1, lift=0.03, n=70):
        pts = [self.at(x, y, zxy(x, y) + lift) for x in np.linspace(x0, x1, n)]
        m = VMobject()
        m.set_points_as_corners(pts)
        return m

    def tube(m, color, width, op=1.0):
        m.set_fill(opacity=0)
        m.set_stroke(color, width=width, opacity=op)
        g1 = m.copy().set_stroke(color, width=width * 2.6, opacity=0.22 * op)
        g2 = m.copy().set_stroke(color, width=width * 5.0, opacity=0.08 * op)
        return VGroup(g2, g1, m)

    X_FADE = KX - 1.2
    rims = VGroup(
        tube(curve(-HALF, -KX, X_FADE), AMBER, 6),
        tube(curve(-HALF, X_FADE, KX, n=12), AMBER, 6, 0.3),
        tube(curve(HALF, -KX, X_FADE), CYAN, 6),
        tube(curve(HALF, X_FADE, KX, n=12), CYAN, 6, 0.3),
        tube(curve(0.0, -KX, X_FADE), INK, 5),
        tube(curve(0.0, X_FADE, KX, n=12), INK, 5, 0.3),
    )
    ribs = VGroup()
    for x in np.linspace(-4.4, 4.4, 9):
        for sgn, col in ((-1, AMBER), (1, CYAN)):
            pts = [self.at(x, sgn * y, zxy(x, sgn * y) + 0.02)
                   for y in np.linspace(0.0, HALF, 14)]
            r = VMobject()
            r.set_points_as_corners(pts)
            r.set_fill(opacity=0)
            r.set_stroke(col, width=2.5, opacity=0.32 * min(1.0, (KX - x) / 1.6))
            ribs.add(r)

    low_pt = VectorizedPoint(self.at(0, 0, -300))
    zero_plane = Rectangle(width=12, height=5, stroke_color=TEAL, stroke_width=2.5,
                           stroke_opacity=0.6, fill_color=TEAL, fill_opacity=0.12)
    zero_plane.move_to(self.at(0, 0, -KZ))
    behind(zero_plane, low_pt)

    def tag(text, pos, color=INK, size=24):
        t = Text(text, font_size=size, color=color)
        t.move_to(pos)
        self.add_fixed_orientation_mobjects(t)
        self.remove(t)
        return t

    lab_inf = tag("infinite size", self.at(6.2, 0, 0.9), SG)
    lab_zero = tag("zero", self.at(-4.8, -2.9, -KZ), SG)

    def drape(mob, lift=0.03):
        mob.apply_function(lambda p: np.array(
            [p[0], p[1], self.S[2] + zxy(p[0] - self.S[0], p[1] - self.S[1]) + lift]))
        return mob

    pool = VGroup()
    for wid, hei, op in ((2.0, 0.6, 0.09), (1.1, 0.36, 0.2)):
        c = Ellipse(width=wid, height=hei, stroke_width=0, fill_color=WG, fill_opacity=op)
        c.move_to(self.at(X_BASIN, Y_BALL, 0))
        pool.add(drape(c))

    # the card
    mant, expo = f"{WALL:.3e}".split("e")
    f6a = MathTex(r"\Delta V", r"\approx",
                  mant + r"\times10^{" + str(int(expo)) + "}",
                  r"\left(1-\frac{a}{\ell_B}\right)^2", font_size=44, color=INK)
    f6a[2].set_color(SG)
    part = f6a[3]
    flat = [g for g in part if g.height < 0.06 and g.width > 0.1]
    bar = max(flat, key=lambda g: g.get_center()[0])
    for g in part:
        if g is bar:
            continue
        gc, bc = g.get_center(), bar.get_center()
        if abs(gc[0] - bc[0]) < bar.width / 2 + 0.02:
            if gc[1] > bc[1] + 0.03:
                g.set_color(AMBER)
            elif gc[1] < bc[1] - 0.03:
                g.set_color(CYAN)
    note = Text("in vacuum energies; computed for this film", font_size=22, color=SG)
    card_body = VGroup(f6a, note).arrange(DOWN, buff=0.16)

    # the true-height marker
    MY = -1.6
    m_base = self.at(X_BASIN, MY, zxy(X_BASIN, MY))
    m_top = self.at(X_BASIN, MY, 6.0)
    pillar = tube(Line(m_base, m_top), AMBER, 6)
    tip = Cone(base_radius=0.16, height=0.45, direction=OUT, resolution=(2, 8),
               fill_color=AMBER, fill_opacity=0.9, stroke_width=0)
    tip.move_to(m_top)
    lab_marker = tag("true height: " + f"{ONE_PCT:.0f}" + " x the floor",
                     self.at(X_BASIN + 2.6, MY - 1.07, -0.75), INK)

    # the pass ring
    ring_c = Circle(radius=0.3).move_to(self.at(X_PASS, 0, 0))
    ring = tube(drape(ring_c), INK, 5)
    lab_pass = tag(f"{PASS_RATIO:.2f}" + " x volume",
                   self.at(X_PASS, 0, zxy(X_PASS, 0) + 1.0), INK)

    self.until(4.6)

    # ------------------------------------------------------------ 6.2 tilt into the canyon
    self.caption("Across: the first balance. Along: the second. (computed for this film)")
    self.cam(center=self.at(-1.2, 0, 0.6), phi=66, theta=-128, zoom=1.0, run_time=2.6,
             added=[FadeIn(zero_plane), FadeIn(canyon), FadeIn(ribs), FadeIn(rims),
                    FadeIn(lab_inf), FadeIn(pool),
                    resize(core, 0.16, BALL_POS), resize(shell1, 0.27, BALL_POS),
                    resize(shell2, 0.42, BALL_POS)])
    self.orbit(0.08)
    self.card(card_body, run_time=0.4)
    self.play(VGroup(*self._card).animate.shift(LEFT * 3.5), run_time=0.4)
    self.until(9.4)

    # ------------------------------------------------------------ 6.3 flight along the floor
    self.caption("A 1 percent mismatch costs about " + f"{ONE_PCT:.0f}" + " vacuum energies.")
    self.cam(center=self.at(-5.0, 0, 1.5), phi=72, theta=-160, zoom=1.0, run_time=1.1,
             added=[FadeOut(lab_inf)])
    self.cam(center=self.at(X_BASIN, 0, 0.3), phi=68, theta=-115, zoom=1.0, run_time=2.5,
             added=[Create(pillar, run_time=1.4), FadeIn(tip, run_time=1.4),
                    Indicate(f6a[2], color=INK, scale_factor=1.25, run_time=1.6)])
    self.orbit(0.1)
    self.until(13.8)

    # ------------------------------------------------------------ 6.4 zoom on the ball
    self.caption("Walls drawn far less steep than they are.")
    self.cam(center=BALL_POS, phi=64, theta=-110, zoom=2.2, run_time=2.2,
             added=self._card_out() + [dim(pillar, 0.4), dim(tip, 0.4),
                                       ])
    self.orbit(0.06)
    self.until(16.8)

    # ------------------------------------------------------------ 6.5 pull back: well, pass, slope
    self.caption("A shallow well, a pass at " + f"{PASS_RATIO:.2f}"
                 + " times the volume, then the long slope.")
    self.cam(center=self.at(0.5, 0, 0.6), phi=66, theta=-60, zoom=1.0, run_time=3.2,
             added=[FadeOut(pillar, run_time=1.2), FadeOut(tip, run_time=1.2),
                    FadeIn(ring), FadeIn(lab_pass), FadeIn(lab_inf),
                    FadeIn(lab_zero)])
    self.orbit(0.08)
    self.until(20.8)

    # ------------------------------------------------------------ 6.6 metastable
    self.caption("Metastable: quantum mechanics may let it through one day. "
                 "The paper computes no lifetime.")
    self.cam(center=self.at(-2.2, 0, 0.5), phi=62, run_time=1.2)
    self.orbit(0.1)
    jit = {"t": 0.0, "off": np.zeros(3)}

    def jitter(m, dt):
        jit["t"] += dt
        t = jit["t"]
        new = np.array([-0.03 * (0.5 - 0.5 * math.cos(9.0 * t)),
                        0.012 * math.sin(13.0 * t), 0.0])
        m.shift(new - jit["off"])
        jit["off"] = new

    ball.add_updater(jitter)
    self.until(26.0)

    # ------------------------------------------------------------ 6.7 hold
    self.until(27.2)
    self.stop_orbit()
    ball.remove_updater(jitter)
    ball.shift(-jit["off"])

    # ------------------------------------------------------------ 6.8 back to the floor plan
    left = max(0.5, 28.8 - self.now() - 0.07)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=left,
             added=self._caption_out() + [FadeOut(lab_inf), FadeOut(lab_zero),
                                          FadeOut(lab_pass), FadeOut(pool),
                                          resize(core, 0.05, EMBER_POS),
                                          resize(shell1, 0.12, EMBER_POS),
                                          resize(shell2, 0.26, EMBER_POS)])


# ----------------------------------------------------------------------
# Act 7: Does it hold? (25 s)
# ----------------------------------------------------------------------
def act_07(self):
    rng = random.Random(7)

    # ------------------------------------------------------------ consts
    HESS = [16.3, 109, 853, 2050, 2700, 5920, 7440, 2.40e6, 2.45e6, 2.51e6, 2.21e7]
    FLOOR_TABLE = [
        (0.67, 5.037), (0.705, 3.772), (0.741, 2.825), (0.779, 2.136), (0.819, 1.651),
        (0.861, 1.328), (0.905, 1.131), (0.951, 1.029), (1, 1), (1.051, 1.023),
        (1.105, 1.083), (1.162, 1.168), (1.221, 1.266), (1.284, 1.371), (1.35, 1.476),
        (1.419, 1.576), (1.492, 1.67), (1.649, 1.827), (1.822, 1.936), (2.014, 1.996),
        (2.226, 2.011), (2.46, 1.987), (2.718, 1.93), (3.004, 1.848), (3.32, 1.748),
        (3.669, 1.635), (4.055, 1.516), (4.482, 1.393), (4.953, 1.271)]
    TIER2 = dict(wall=0.33547, V2=0.33549, V3=0.32922, shear=0.00045144, V1=1.8544e-05,
                 cas=-1, rem=0.00035801, net=0.0010093)
    PPM_EST, PPM_OK = 279, 405
    KMAX = 0.12
    LOG_R = np.log(np.array([p[0] for p in FLOOR_TABLE]))
    VALS = np.array([p[1] for p in FLOOR_TABLE])

    def Vfloor(s):
        return float(np.interp(s, LOG_R, VALS))

    HW_EST = PPM_EST * 1e-6 / TIER2["net"]      # vacuum energies
    HW_OK = PPM_OK * 1e-6 / TIER2["net"]

    STEEL = "#9fb3c8"
    EMBER = "#fff1c2"
    TEAL = "#35c2b8"
    S = self.S

    # ------------------------------------------------------------ background
    def star_layer(n, rmin, rmax, omin, omax, speed, tints):
        g = VGroup()
        for _ in range(n):
            d = Dot([rng.uniform(-8, 8), rng.uniform(-4.75, 4.75), 0],
                    radius=rng.uniform(rmin, rmax), color=rng.choice(tints))
            d.set_opacity(rng.uniform(omin, omax))
            g.add(d)

        def drift(m, dt):
            m.shift(RIGHT * speed * dt)
            for d in m:
                x = d.get_center()[0]
                if x > 8:
                    d.shift(LEFT * 16)
                elif x < -8:
                    d.shift(RIGHT * 16)

        g.add_updater(drift)
        return g

    def blob(w, h, color, op, pos, angle=0.0):
        g = VGroup()
        for k, f in enumerate((1.0, 0.72, 0.46)):
            e = Ellipse(width=w * f, height=h * f, stroke_width=0,
                        fill_color=color, fill_opacity=op * (0.5 + 0.3 * k))
            e.rotate(angle).move_to(pos)
            g.add(e)
        return g

    far = star_layer(90, 0.012, 0.03, 0.25, 0.6, 0.02, [INK])
    near = star_layer(35, 0.03, 0.05, 0.5, 0.85, 0.07, [INK, INK, INK, "#7fd6d0", "#f0c9a0"])
    haze = VGroup(
        blob(11, 6.5, "#5b3fa8", 0.07, [-4.6, 2.4, 0], 0.3),
        blob(11, 6.0, "#1f7f86", 0.07, [4.6, -2.2, 0], 0.25),
        blob(15, 1.6, "#c97a4a", 0.06, [0.5, -3.9, 0]),
    )
    hz = {"t": 0.0, "f": 1.0}

    def breathe(m, dt):
        hz["t"] += dt
        f = 1 + 0.02 * (1 - math.cos(TAU * hz["t"] / 6.0))
        m.scale(f / hz["f"])
        hz["f"] = f

    haze.add_updater(breathe)
    self.add_fixed_in_frame_mobjects(far, haze, near)

    # ------------------------------------------------------------ helpers
    def bb(mob, pos, edge=None):
        """A billboard: a label that faces the camera at a world point."""
        if edge is None:
            mob.move_to(pos)
        else:
            mob.move_to(pos, aligned_edge=edge)
        self.add_fixed_orientation_mobjects(mob)
        self.remove(mob)
        return mob

    def label(text, pos, color=INK, size=24, edge=None):
        return bb(Text(text, font_size=size, color=color), pos, edge)

    # ------------------------------------------------------------ the ball (ember)
    ember = VGroup(
        Dot(radius=0.55, color=EMBER, fill_opacity=0.12),
        Dot(radius=0.30, color=EMBER, fill_opacity=0.35),
        Dot(radius=0.16, color=EMBER, fill_opacity=1.0),
    )
    ember.move_to(self.at(0, 0, 0.05))
    base_w = [ember[0].width, ember[1].width]
    est = {"t": 0.0, "k": 1.0}

    def pulse(m, dt):
        est["t"] += dt
        f = 1 + 0.075 * (1 - math.cos(TAU * est["t"] / 1.4))
        c = m[2].get_center()
        for sh, w in zip((m[0], m[1]), base_w):
            sh.scale_to_fit_width(w * est["k"] * f)
            sh.move_to(c)

    ember.add_updater(pulse)
    self.add_fixed_orientation_mobjects(ember)

    # ============================================================ 7.1 headline
    self.headline("Does it hold?", hold=1.2, size=84, fade=0.5)
    ember.set_z_index(5)
    self.until(4.2)

    # ============================================================ 7.2 the ribs
    SLOTS = [7, 8, 10, 11, 12, 0, 1, 2, 3, 5, 6]     # all 14 slots but 4, 9, 13
    FLAT_SLOTS = [4, 9, 13]
    R_OUT, Z_CLIP, R_IN = 3.2, 3.2, 0.32

    def rib_c(i):
        return 0.12 * math.log10(HESS[i])

    ribs = VGroup()
    rib_glows = VGroup()
    rib_ends = []
    for i in range(len(HESS)):
        c = rib_c(i)
        az = TAU * SLOTS[i] / 14
        rmax = min(R_OUT, math.sqrt(Z_CLIP / c))
        col = interpolate_color(ManimColor(STEEL), ManimColor(INK), i / (len(HESS) - 1))
        rib = ParametricFunction(
            lambda r, c=c, az=az: S + np.array([r * math.cos(az), r * math.sin(az), c * r * r]),
            t_range=[R_IN, rmax], color=col, stroke_width=6)
        ribs.add(rib)
        rib_glows.add(glow(rib, col))
        rib_ends.append(S + np.array([rmax * math.cos(az), rmax * math.sin(az), c * rmax * rmax]))

    flat = VGroup()
    for k in FLAT_SLOTS:
        az = TAU * k / 14
        u = np.array([math.cos(az), math.sin(az), 0.0])
        flat.add(Line(S + R_IN * u + OUT * 0.02, S + R_OUT * u + OUT * 0.02,
                      color=GRAY, stroke_width=5, stroke_opacity=0.55))

    soft_dir = rib_ends[0] - S
    soft_dir[2] = 0
    soft_dir /= np.linalg.norm(soft_dir)
    mant, expo = f"{HESS[-1]:.1e}".split("e")
    lab_soft = label(f"{HESS[0]:g}", rib_ends[0] + 0.55 * soft_dir + OUT * 0.3, STEEL, 26)
    lab_stiff = bb(MathTex(rf"{mant}\times10^{{{int(expo)}}}", font_size=34, color=INK),
                   rib_ends[-1] + OUT * 0.4)
    rib_labels = VGroup(lab_soft, lab_stiff)

    R_REF = 1.9                                    # ruler: rib height at this radius
    rz = [0.12 * k * R_REF ** 2 for k in range(1, 8)]
    ruler_lines = VGroup(Line(self.at(3.8, 0, 0), self.at(3.8, 0, rz[-1] + 0.15),
                              color=GRAY, stroke_width=4))
    for z in rz:
        ruler_lines.add(Line(self.at(3.8, 0, z), self.at(4.08, 0, z), color=GRAY, stroke_width=4))
    ruler_txt = VGroup(
        bb(MathTex(r"10^{1}", font_size=28, color=GRAY), self.at(4.55, 0, rz[0])),
        bb(MathTex(r"10^{7}", font_size=28, color=GRAY), self.at(4.55, 0, rz[-1])),
        label("log scale", self.at(3.9, 0, rz[-1] + 0.5), GRAY, 22),
    )

    self.caption("The paper finds all eleven stabilized directions curve upward. (log scale)",
                 run_time=0.4)
    self.cam(center=self.at(0, 0, 1.0), phi=60, theta=-70, zoom=1, run_time=2.0, added=[
        LaggedStart(*[AnimationGroup(Create(r), FadeIn(g)) for r, g in zip(ribs, rib_glows)],
                    lag_ratio=0.12),
        FadeIn(flat), FadeIn(ruler_lines), FadeIn(ruler_txt), FadeIn(rib_labels),
        near.animate.shift(LEFT * 0.9),
    ])
    self.orbit(0.1)
    self.until(8.8)

    # ============================================================ 7.3 three flat angles
    self.caption("Three angles stay flat at this order.", run_time=0.4)
    for ln in flat:
        self.play(ln.animate(rate_func=there_and_back).set_stroke(color=INK, width=11, opacity=1.0),
                  run_time=0.7)
    self.until(11.4)

    # ============================================================ 7.4 ripples
    self.orbit(0.08)
    MZ, AMP, GATE_X, RM = 0.8, 0.14, 2.4, 3.2
    YS = list(np.linspace(-2.8, 2.8, 9))
    lam = ValueTracker(2.4)
    wob = ValueTracker(1.0)
    mt = {"t": 0.0}

    def mem_pts(y, xa, xb, L, fac):
        n = max(6, int((xb - xa) / 0.05))
        xs = np.linspace(xa, xb, n)
        zs = MZ + AMP * np.sin(TAU * xs / L) * fac
        return [S + np.array([x, y, z]) for x, z in zip(xs, zs)]

    main, gray = [], []
    for y in YS:
        xm = math.sqrt(RM ** 2 - y ** 2)
        c = VMobject(stroke_color=STEEL, stroke_width=5)
        c.span = (y, -xm, min(xm, GATE_X))
        c.set_points_as_corners(mem_pts(*c.span, 2.4, 1.0))
        main.append(c)
        if xm > GATE_X + 0.1:
            g = VMobject(stroke_color=GRAY, stroke_width=2.5, stroke_opacity=0.35)
            g.span = (y, GATE_X, xm)
            g.set_points_as_corners(mem_pts(*g.span, 2.4, 1.0))
            gray.append(g)

    def mem_update(m, dt):
        mt["t"] += dt
        w = wob.get_value()
        fac = (1 - w) + w * math.cos(4.0 * mt["t"])
        L = lam.get_value()
        for c in main + gray:
            c.set_points_as_corners(mem_pts(*c.span, L, fac))

    disc = Circle(radius=RM, stroke_color=STEEL, stroke_width=4, stroke_opacity=0.8,
                  fill_color=STEEL, fill_opacity=0.07).move_to(self.at(0, 0, MZ))
    lab_schem = label("schematic", self.at(0, -3.9, MZ), GRAY, 22)

    movers = list(ribs) + list(flat)
    tr = []
    for i, m in enumerate(movers):
        tgt = main[i % 9].copy()
        if i >= 9:
            tgt.set_stroke(opacity=0)
        tr.append(Transform(m, tgt))
    self.caption("Ripples across the hidden space: the paper bounds them up to momentum "
                 f"{KMAX:g}.", run_time=1.0, added=tr + [
        FadeOut(rib_glows), FadeOut(ruler_lines), FadeOut(ruler_txt), FadeOut(rib_labels),
        FadeIn(disc), FadeIn(lab_schem), *[FadeIn(g) for g in gray],
        ember.animate.move_to(self.at(0, 0, MZ + 0.16)),
    ])
    self.remove(*movers)
    self.add(*main)
    main[0].add_updater(mem_update)

    cy = math.sqrt(RM ** 2 - GATE_X ** 2)
    arch = ParametricFunction(
        lambda u: S + np.array([GATE_X, cy * math.cos(u), MZ + 1.4 * math.sin(u)]),
        t_range=[0, PI], color=INK, stroke_width=7)
    arch_glow = glow(arch, INK)
    gate_tex = MathTex("k", r"\le", f"{KMAX:g}", r"/\ell_{11}", font_size=38, color=INK)
    gate_tex[3].set_color(GRAY)
    bb(gate_tex, self.at(GATE_X, 2.6, 2.0))
    lab_beyond = label("beyond: EFT estimates", self.at(3.9, 0, 0.45), GRAY, 22)

    self.play(lam.animate.set_value(0.5),
              Succession(Wait(run_time=1.0),
                         AnimationGroup(Create(arch), FadeIn(arch_glow), FadeIn(gate_tex),
                                        FadeIn(lab_beyond), run_time=0.6)),
              run_time=1.6, rate_func=linear)

    # push arrow, then spring, on one crest (x = lam/4 at lam = 0.5)
    xc, yc, zc = 0.5 / 4, float(YS[2]), MZ + AMP
    push = VGroup(
        Line(self.at(xc, yc, zc + 0.5), self.at(xc, yc, zc + 0.1)),
        Line(self.at(xc, yc - 0.13, zc + 0.26), self.at(xc, yc, zc + 0.1)),
        Line(self.at(xc, yc + 0.13, zc + 0.26), self.at(xc, yc, zc + 0.1)),
    ).set_stroke(INK, width=6)
    lab_force = label("force: bounded above", self.at(xc, yc, zc + 1.75), INK, 24)
    zz = [self.at(xc, yc, zc + 0.05)]
    NZ = 10
    for j in range(1, NZ):
        zz.append(self.at(xc, yc + (0.2 if j % 2 else -0.2), zc + 0.05 + 1.6 * j / NZ))
    zz.append(self.at(xc, yc, zc + 1.65))
    spring = VMobject(stroke_color=STEEL, stroke_width=7).set_points_as_corners(zz)
    spring_glow = glow(spring, STEEL)
    lab_stiffness = label("stiffness: bounded below", self.at(xc, yc, zc + 2.05), STEEL, 24)

    self.play(FadeIn(push), FadeIn(lab_force), wob.animate.set_value(0.12), run_time=0.4)
    self.wait(0.6)
    self.play(FadeOut(push), FadeOut(lab_force), Create(spring), FadeIn(spring_glow),
              FadeIn(lab_stiffness), run_time=0.4)
    self.until(16.2)

    # ============================================================ 7.5 the well and its band
    main[0].clear_updaters()
    ZS = 1.4
    s0, s1 = float(LOG_R[0]), float(LOG_R[-1])

    def cx(s):
        return -5 + 10 * (s - s0) / (s1 - s0)

    ss = [s for s in np.linspace(s0, s1, 240) if ZS * Vfloor(s) <= 4.2]
    ss = ss[::3] + [ss[-1]]
    cpts = [self.at(cx(s), 0, ZS * Vfloor(s)) for s in ss]
    curve = VMobject(stroke_color=INK, stroke_width=8).set_points_smoothly(cpts)
    curve_glow = glow(curve, INK)
    rail = Line(self.at(-5.6, 0, 0), self.at(5.6, 0, 0), color=TEAL, stroke_width=6)
    rail_glow = glow(rail, TEAL)
    lab_zero = label("zero", self.at(5.1, 0, -0.32), TEAL, 24)
    floor_x = cx(0.0)
    ball_rest = self.at(floor_x, 0, ZS * Vfloor(0.0) + 0.16)

    hw = ZS * HW_EST
    band = Polygon(*([p + OUT * hw for p in cpts] + [p - OUT * hw for p in reversed(cpts)]),
                   stroke_color=STEEL, stroke_width=2.5, stroke_opacity=0.7,
                   fill_color=STEEL, fill_opacity=0.22)
    lab_band = label("schematic band, true width at the floor", self.at(2.3, 0, 3.75), GRAY, 22)

    def bracket(x, half, color):
        z = ZS * Vfloor(0.0)
        b = VMobject(stroke_color=color, stroke_width=6)
        b.set_points_as_corners([self.at(x + 0.16, 0, z + half), self.at(x, 0, z + half),
                                 self.at(x, 0, z - half), self.at(x + 0.16, 0, z - half)])
        return b

    br_in = bracket(floor_x - 0.5, ZS * HW_EST, INK)
    br_out = bracket(floor_x - 0.9, ZS * HW_OK, STEEL)
    lab_in = label(f"{PPM_EST} ppm estimated", self.at(floor_x + 1.5, 0, 0.98), INK, 24, LEFT)
    lab_out = label(f"{PPM_OK} ppm still positive", self.at(floor_x + 1.5, 0, 0.6), STEEL, 24, LEFT)

    self.caption(f"The paper estimates {PPM_EST} parts per million; "
                 f"{PPM_OK} still leaves a positive well.", run_time=0.3)
    leaving = main[:4] + main[5:] + gray + [disc, lab_schem, arch, arch_glow, gate_tex,
                                            lab_beyond, spring, spring_glow, lab_stiffness]
    self.cam(center=self.at(0, 0, 1.25), phi=72, theta=-84, zoom=1, run_time=2.4, added=[
        ReplacementTransform(main[4], curve), *[FadeOut(m) for m in leaving],
        FadeIn(curve_glow), Create(rail), FadeIn(rail_glow), FadeIn(lab_zero),
        ember.animate.move_to(ball_rest), near.animate.shift(RIGHT * 0.9),
    ])
    self.play(FadeIn(band), FadeIn(lab_band), run_time=0.6)
    self.play(Create(br_in), Create(br_out), FadeIn(lab_in), FadeIn(lab_out), run_time=1.0)
    self.orbit(0.03)
    self.until(21.2)

    # ============================================================ 7.6 hold
    self.until(22.4)
    self.stop_orbit()

    # ============================================================ 7.7 return
    est["k"] = 0.05 / 0.16
    gone = [curve, curve_glow, rail, rail_glow, lab_zero, band, lab_band,
            br_in, br_out, lab_in, lab_out]
    self.cam(center=self.at(0, 0, 0), phi=0, theta=-90, zoom=1,
             run_time=max(0.8, 23.75 - self.now()), added=[
        *self._caption_out(), *[FadeOut(m) for m in gone],
        ember.animate.scale(0.05 / 0.16).move_to(self.at(0, 0, 0.05)),
        near.animate.shift(UP * 0.6),
    ])


# ----------------------------------------------------------------------
# Act 8: Almost nothing. Positive. In a well. (32 s)
# ----------------------------------------------------------------------
# (volume / volume at the minimum, V / vacuum energy): the valley floor, computed for this film
a08_FLOOR_TABLE = [
    (0.67, 5.037), (0.705, 3.772), (0.741, 2.825), (0.779, 2.136), (0.819, 1.651),
    (0.861, 1.328), (0.905, 1.131), (0.951, 1.029), (1, 1), (1.051, 1.023),
    (1.105, 1.083), (1.162, 1.168), (1.221, 1.266), (1.284, 1.371), (1.35, 1.476),
    (1.419, 1.576), (1.492, 1.67), (1.649, 1.827), (1.822, 1.936), (2.014, 1.996),
    (2.226, 2.011), (2.46, 1.987), (2.718, 1.93), (3.004, 1.848), (3.32, 1.748),
    (3.669, 1.635), (4.055, 1.516), (4.482, 1.393), (4.953, 1.271),
]
a08_V_OVER_M4 = 7.02e-35


def a08_vfloor(s):
    """Valley floor energy (vacuum-energy units) at s = ln(volume ratio)."""
    xs = np.log(np.array([p[0] for p in a08_FLOOR_TABLE], dtype=float))
    vs = np.array([p[1] for p in a08_FLOOR_TABLE], dtype=float)
    return float(np.interp(s, xs, vs))


def a08_sci(value):
    """One-digit mantissa and exponent of a positive number, as a LaTeX string."""
    e = int(math.floor(math.log10(value)))
    m = int(round(value / 10.0 ** e))
    if m >= 10:
        m, e = 1, e + 1
    return r"%d\times10^{%d}" % (m, e)


def act_08(self):
    rng = random.Random(8)
    AMBER, VIOLET, CYAN = "#f5a623", "#9b6dff", "#3fd8e8"
    EBLUE, CORALW, MINT = "#2f7bff", "#ff6f59", "#7fe3b0"
    WGOLD, STEEL, SGRAY = "#fff1c2", "#9fb3c8", "#aeb6c2"
    PLATE_FILL, PLATE_EDGE, STRIP = "#0b0e18", "#cfd8e6", "#07080f"

    H = math.sqrt(a08_V_OVER_M4 / 3.0)

    # ------------------------------------------------------------ background
    haze = VGroup()
    for (hx, hy, hw, hh, hc, ho) in [(-4.4, 2.3, 10.0, 6.4, "#5b3fa8", 0.034),
                                     (4.4, -2.2, 10.0, 6.4, "#1f7f86", 0.034),
                                     (0.0, -4.3, 17.0, 2.2, "#c97a4a", 0.022)]:
        blob = VGroup(*[Ellipse(width=hw * k, height=hh * k, stroke_width=0,
                                fill_color=hc, fill_opacity=ho) for k in (1.0, 0.72, 0.46)])
        blob.move_to(np.array([hx, hy, 0.0]))
        haze.add(blob)
    self.add_fixed_in_frame_mobjects(haze)
    haze_state = [0.0, 1.0]

    def haze_upd(m, dt):
        haze_state[0] += dt
        target = 1.0 + 0.04 * (0.5 - 0.5 * math.cos(TAU * haze_state[0] / 6.0))
        for b in m:
            b.scale(target / haze_state[1])
        haze_state[1] = target

    haze.add_updater(haze_upd)

    def star_layer(count, r0, r1, o0, o1, tints):
        layer = VGroup()
        for _ in range(count):
            col = rng.choice(tints)
            d = Dot(np.array([rng.uniform(-8, 8), rng.uniform(-4.75, 4.75), 0.0]),
                    radius=rng.uniform(r0, r1), color=col,
                    fill_opacity=rng.uniform(o0, o1), stroke_width=0)
            layer.add(d)
        return layer

    stars_far = star_layer(90, 0.012, 0.03, 0.25, 0.6, ["#dfe6f0"])
    stars_near = star_layer(35, 0.03, 0.05, 0.5, 0.85,
                            ["#dfe6f0", "#dfe6f0", "#dfe6f0", "#8fd6d2", "#e8b79a"])
    self.add_fixed_in_frame_mobjects(stars_far, stars_near)
    wind = ValueTracker(0.0)
    self.add(wind)

    def drift(speed, use_wind):
        def upd(m, dt):
            dy = -(wind.get_value() if use_wind else 0.0) * dt
            dx = speed * dt
            for d in m:
                d.shift(np.array([dx, dy, 0.0]))
                c = d.get_center()
                if c[0] > 8.0:
                    d.shift(LEFT * 16.0)
                if c[1] < -4.75:
                    d.shift(UP * 9.5)
        return upd

    stars_far.add_updater(drift(0.02, False))
    stars_near.add_updater(drift(0.07, True))

    # ------------------------------------------------------------ ember
    ember = VGroup(
        Dot(radius=0.26, color=WGOLD, fill_opacity=0.12, stroke_width=0),
        Dot(radius=0.12, color=WGOLD, fill_opacity=0.35, stroke_width=0),
        Dot(radius=0.05, color=WGOLD, fill_opacity=1.0, stroke_width=0),
    )
    ember.move_to(self.at(0, 0, 0.08))
    self.add(ember)
    self.add_fixed_orientation_mobjects(ember)
    boost = ValueTracker(0.0)
    self.add(boost)
    ember_state = [0.0, 1.0]

    def ember_upd(m, dt):
        ember_state[0] += dt
        target = (1.0 + 0.15 * (0.5 - 0.5 * math.cos(TAU * ember_state[0] / 1.4))) \
            * (1.0 + 1.2 * boost.get_value())
        m.scale(target / ember_state[1])
        ember_state[1] = target

    ember.add_updater(ember_upd)

    # ------------------------------------------------------------ 8.1 headline
    head = Text("Almost nothing. Positive. In a well.", font_size=70, color=INK, weight=BOLD)
    if head.width > 12.0:
        head.scale_to_fit_width(12.0)
    head.move_to(np.array([0.0, 1.1, 0.0]))
    self.fixed(head)
    self.play(Write(head), run_time=0.7)

    # build the world while the headline holds (no film time passes)
    xs_log = [math.log(p[0]) for p in a08_FLOOR_TABLE]
    s_min, s_max = xs_log[0], xs_log[-1]
    KX, HALF, KZ = 0.6 * 5.5, 1.3, 0.6

    def canyon_z(s, y):
        return KZ * min(0.9 * (a08_vfloor(s) - 1.0) + 2.8 * (y / HALF) ** 2, 3.4)

    surf = Surface(lambda u, v: self.at(KX * u, v, canyon_z(u, v)),
                   u_range=[s_min, s_max], v_range=[-HALF, HALF], resolution=(30, 10),
                   fill_opacity=0.5, stroke_width=0.6, stroke_color="#2a3550",
                   checkerboard_colors=False)
    for face in surf:
        yy = face.get_center()[1] - self.S[1]
        t = min(1.0, abs(yy) / HALF)
        col = interpolate_color(ManimColor("#26324f"), ManimColor(AMBER if yy > 0 else CYAN),
                                0.25 + 0.75 * t)
        face.set_fill(col, opacity=0.5)
        face.set_stroke(col, width=0.6, opacity=0.35)

    def rail(y, color, width, zfun, opacity=1.0):
        step = (s_max - s_min) / 48.0
        return ParametricFunction(lambda u: self.at(KX * u, y, zfun(u)),
                                  t_range=[s_min, s_max, step],
                                  stroke_color=color, stroke_width=width, stroke_opacity=opacity)

    rims = VGroup()
    for y, col in ((HALF, AMBER), (-HALF, CYAN)):
        zf = (lambda yy: (lambda u: canyon_z(u, yy) + 0.02))(y)
        rims.add(rail(y, col, 16, zf, 0.16), rail(y, col, 6, zf, 0.95))
    floor_line = rail(0.0, STEEL, 4, lambda u: canyon_z(u, 0.0) + 0.03, 0.8)
    canyon = VGroup(surf, rims, floor_line)

    def stub(color, width, height, radius, azimuth, sunk=False):
        p = Prism(dimensions=[width, width, height], fill_color=color, fill_opacity=0.3)
        p.set_stroke(color, width=2.0, opacity=0.8)
        a = azimuth * DEGREES
        p.move_to(self.at(radius * math.cos(a), radius * math.sin(a),
                          (-0.5 if sunk else 0.5) * height))
        return p

    rings = VGroup(
        stub(AMBER, 0.8, 1.2, 6.0, 90), stub(VIOLET, 0.8, 1.2, 6.0, 210, sunk=True),
        stub(CYAN, 0.8, 1.2, 6.0, 330),
        stub(CORALW, 0.4, 0.5, 2.6, 45), stub(MINT, 0.4, 0.5, 2.6, 135),
        stub(MINT, 0.4, 0.5, 2.6, 225), stub(EBLUE, 0.4, 0.5, 2.6, 315, sunk=True),
    )

    lat_vis = ValueTracker(0.0)
    self.add(lat_vis)
    lat_base = [np.array([1.8 * (i - 4), 1.8 * (j - 3), -0.05]) for i in range(9) for j in range(7)]
    lattice = VGroup(*[Dot(self.S + b, radius=0.07, color=STEEL, fill_opacity=0.0, stroke_width=0)
                       for b in lat_base])
    lattice.set_shade_in_3d(True)
    t_start = self.now()
    t_total = 30.8 - t_start

    def lat_upd(m):
        k = 1.0 + 0.05 * min(1.0, max(0.0, (self.now() - t_start) / t_total))
        op = 0.25 * lat_vis.get_value()
        for d, b in zip(m, lat_base):
            d.move_to(self.S + np.array([b[0] * k, b[1] * k, b[2]]))
            d.set_fill(opacity=op)

    lattice.add_updater(lat_upd)
    self.add(lattice)

    # scale bar (fixed in frame), driven by two trackers
    bar_vis = ValueTracker(0.0)
    bar_k = ValueTracker(-3.0)
    self.add(bar_vis, bar_k)
    BX, BY0, BH = 6.2, -0.9, 2.4
    bar = VGroup(
        Line(np.array([BX, BY0, 0]), np.array([BX, BY0 + BH, 0])),
        Line(np.array([BX - 0.15, BY0, 0]), np.array([BX + 0.15, BY0, 0])),
        Line(np.array([BX - 0.15, BY0 + BH, 0]), np.array([BX + 0.15, BY0 + BH, 0])),
    ).set_stroke(INK, width=4)
    stops = [-3, 0, 3]
    nums = VGroup(*[Text(("%g" % (10.0 ** e)), font_size=30, color=INK) for e in stops])
    for n in nums:
        n.move_to(np.array([BX, BY0 + BH + 0.4, 0]))
        n.align_to(np.array([6.7, 0, 0]), RIGHT)
    legend = Text("1 = the Casimir energy", font_size=18, color=SGRAY)
    legend.move_to(np.array([BX, BY0 - 0.35, 0])).align_to(np.array([6.7, 0, 0]), RIGHT)
    stick = Rectangle(width=0.16, height=1.0, stroke_width=0, fill_color=EBLUE, fill_opacity=1.0)
    note = Text("schematic; walls drawn far less steep than they are", font_size=20, color=SGRAY)
    note.move_to(np.array([-3.6, -2.75, 0]))
    scale_bar = VGroup(bar, nums, legend, stick, note)

    def bar_upd(m):
        v = bar_vis.get_value()
        k = bar_k.get_value()
        bar.set_stroke(opacity=v)
        legend.set_opacity(v)
        note.set_opacity(v)
        for n, e in zip(nums, stops):
            n.set_opacity(v * max(0.0, 1.0 - abs(k - e) / 1.3))
        h = min(8.0, max(0.04, BH / (10.0 ** k)))
        stick.stretch_to_fit_height(h)
        stick.move_to(np.array([BX - 0.38, BY0 + h / 2.0, 0]))
        stick.set_fill(opacity=v)

    bar_upd(scale_bar)
    scale_bar.add_updater(bar_upd)
    self.add_fixed_in_frame_mobjects(scale_bar)

    # plates
    def glass(width, height, y):
        body = RoundedRectangle(width=width, height=height, corner_radius=0.15,
                                fill_color=PLATE_FILL, fill_opacity=0.82,
                                stroke_color=PLATE_EDGE, stroke_width=1.5, stroke_opacity=0.7)
        halo = RoundedRectangle(width=width, height=height, corner_radius=0.15, fill_opacity=0.0,
                                stroke_color=PLATE_EDGE, stroke_width=5, stroke_opacity=0.12)
        return VGroup(halo, body).move_to(np.array([0.0, y, 0.0]))

    def text_plate(lines, size, y, min_width=11.4):
        rows = VGroup()
        ypos = 0.0
        for text, italic, gap in lines:
            ypos -= gap
            row = Text(text, font_size=size, color=INK, slant=ITALIC if italic else NORMAL)
            row.move_to(np.array([0.0, ypos, 0.0]))
            row.align_to(np.array([0.0, 0.0, 0.0]), LEFT)
            rows.add(row)
            ypos -= 0.5
        if rows.width > 12.3:
            rows.scale_to_fit_width(12.3)
        plate = glass(max(min_width, rows.width + 0.8), rows.height + 0.8, y)
        rows.move_to(plate.get_center())
        return VGroup(plate, rows)

    result = MathTex(r"\Lambda", r"/M_4^2", r"\simeq", a08_sci(a08_V_OVER_M4), r",\qquad",
                     r"H_4", r"/M_4", r"\simeq", a08_sci(H), color=INK)
    result[0].set_color(WGOLD)
    result[1].set_color(SGRAY)
    result[6].set_color(SGRAY)
    result.scale_to_fit_height(0.95)
    if result.width > 10.0:
        result.scale_to_fit_width(10.0)
    result_plate = glass(11.0, result.height + 0.8, 2.3)
    result.move_to(result_plate.get_center())
    self.fixed(result_plate)
    self.fixed(result)
    result_steps = [VGroup(result[0], result[1]), VGroup(result[2], result[3]),
                    VGroup(result[4], result[5], result[6]), VGroup(result[7], result[8])]

    plate1 = self.fixed(text_plate([
        ("arXiv preprint 2612.30255. No peer review that we know of.", False, 0.0),
        ("Conditional on: matching to the local OM5 solutions,", False, 0.0),
        ("the response of the sources, M-theory EFT power counting.", False, 0.0),
        ("\"The degree of control is numerical rather than parametric.\"", True, 0.3),
    ], 28, 1.6))
    plate2 = self.fixed(text_plate([
        ("Not claimed to be our universe: its vacuum energy is not matched to the observed one.",
         False, 0.0),
        ("Metastable; the paper computes no lifetime.", False, 0.0),
        ("Constructed by the authors together with an OpenAI model,", False, 0.0),
        ("from ingredients in many earlier papers.", False, 0.0),
        ("This film shows the mechanism and the reported numbers;", False, 0.0),
        ("it does not verify the stability analysis.", False, 0.0),
    ], 26, 1.6))

    credit_words = Text("G. Bruno De Luca, Eva Silverstein, Gonzalo Torroba - arXiv:2612.30255"
                        " - github.com/gbdl/ds-frontier", font_size=24, color=SGRAY)
    if credit_words.width > 13.0:
        credit_words.scale_to_fit_width(13.0)
    credit_strip = Rectangle(width=credit_words.width + 0.3, height=credit_words.height + 0.3,
                             stroke_width=0, fill_color=STRIP, fill_opacity=0.55)
    credit = VGroup(credit_strip, credit_words).move_to(np.array([0.0, -3.45, 0.0]))
    self.fixed(credit)

    self.until(4.0)
    self.play(FadeOut(head), run_time=0.6)
    self.until(4.6)

    # ------------------------------------------------------------ 8.2 the rise
    self.caption("Pull back through both scales: the ember stays.",
                 added=[bar_vis.animate.set_value(1.0)])
    self.cam(center=self.at(0, 0, 2.4), phi=48, theta=-100, zoom=0.85, run_time=2.8,
             added=[FadeIn(canyon), FadeIn(rings),
                    lat_vis.animate.set_value(1.0),
                    bar_k.animate(rate_func=linear).set_value(3.0),
                    wind.animate(rate_func=there_and_back).set_value(0.7)])
    self.orbit(0.08)
    self.until(8.0)

    # ------------------------------------------------------------ 8.3 the result
    self.caption("The paper finds a tiny positive vacuum energy: an expanding universe.",
                 added=[bar_vis.animate.set_value(0.0), FadeIn(result_plate)])
    scale_bar.clear_updaters()
    self.remove(scale_bar)
    self.play(Write(result_steps[0]), boost.animate(rate_func=there_and_back).set_value(1.0),
              run_time=0.5)
    for step in result_steps[1:]:
        self.play(Write(step), run_time=0.45)
    self.until(12.6)

    # ------------------------------------------------------------ 8.4 status plate 1
    old_caption = self._caption_out()
    self._cap = credit
    self.play(FadeIn(plate1), FadeIn(credit), FadeOut(result_plate),
              *[FadeOut(step) for step in result_steps], *old_caption, run_time=0.8)
    self.until(20.0)
    self.play(FadeOut(plate1), run_time=0.6)
    self.until(20.6)

    # ------------------------------------------------------------ 8.5 status plate 2
    self.caption("De Sitter constructions in string theory remain debated.",
                 run_time=0.8, added=[FadeIn(plate2)])
    self.until(28.4)
    self.play(FadeOut(plate2), run_time=0.6)
    self.until(29.0)

    # ------------------------------------------------------------ 8.6 return
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.6,
             added=[FadeOut(canyon), FadeOut(rings), lat_vis.animate.set_value(0.0),
                    wind.animate(rate_func=there_and_back).set_value(-0.7),
                    *self._caption_out()])
    self.until(30.8)


class FrontierDeSitterJourney(MythosKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06, 7: act_07, 8: act_08}
