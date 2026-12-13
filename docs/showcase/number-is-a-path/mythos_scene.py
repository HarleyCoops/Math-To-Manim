"""NumberIsAPathSchanuelJourney: a Mythos film in 7 acts, 231 s.

Prompt: can you research the openai math repo for the new transcendence update in family 382 and build a vis

Written act by act by the Mythos chain (mythos.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'NumberIsAPathSchanuelJourney', 'palette': {'background': '#0c0c0b', 'text': '#faf9f5', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'The Exponential Cheats', 'seconds': 24.0}, {'n': 2, 'title': 'Count the Inputs Too', 'seconds': 36.0}, {'n': 3, 'title': 'The Law, Exactly', 'seconds': 41.0}, {'n': 4, 'title': 'A Number Is a Journey', 'seconds': 45.0}, {'n': 5, 'title': 'Five Constants, One Ledger', 'seconds': 28.0}, {'n': 6, 'title': 'The Price of Sharing a Bit', 'seconds': 33.0}, {'n': 7, 'title': 'What the Repository States', 'seconds': 24.0}]}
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


# ----------------------------------------------------------------------
# Act 1: The Exponential Cheats (24 s)
# ----------------------------------------------------------------------
def act_01(self):
    R1 = 1.1
    DIM = 0.28
    centre = self.at(0, -1.0)

    def window(a, b):
        return squish_rate_func(smooth, a, b)

    # ---------------------------------------------------------------- objects
    grid = VGroup()
    for k in range(-6, 7):
        grid.add(Line(self.at(k, -3.5), self.at(k, 3.5)))
    for k in range(8):
        grid.add(Line(self.at(-6, -3.5 + k), self.at(6, -3.5 + k)))
    grid.set_stroke(GRAY, width=1, opacity=0.12)
    self.add(grid)

    euler = MathTex(r"e", r"^{i\pi}", r"=", r"-1")
    euler.scale_to_fit_width(4.2)
    euler.move_to(self.at(0, 1.5))
    euler[0].set_color(BLUE)
    euler[1].set_color(CORAL)
    euler[2].set_color(INK)
    euler[3].set_color(BLUE)

    minus_glow = euler[3].copy()
    minus_glow.set_fill(opacity=0).set_stroke(BLUE, width=8, opacity=0.25)
    exp_glow = euler[1].copy()
    exp_glow.set_fill(opacity=0).set_stroke(CORAL, width=8, opacity=0.3)

    unit_circle = Circle(radius=R1).move_to(centre)
    unit_circle.set_stroke(GRAY, width=2, opacity=0.35)

    def u_path(s):
        # u(s) = exp(i*pi*s): the paper's path for the argument i*pi
        return np.exp(1j * math.pi * s)

    def arc_point(s):
        u = u_path(s)
        return centre + R1 * np.array([u.real, u.imag, 0.0])

    half_arc = ParametricFunction(arc_point, t_range=[0, 1, 0.02])
    half_arc.set_stroke(CORAL, width=4)

    ripple = Circle(radius=0.2).move_to(euler[3].get_center())
    ripple.set_fill(opacity=0).set_stroke(GRAY, width=2, opacity=0.5)

    # ---------------------------------------------------------------- beat 1
    self.headline("Does any equation tie e to π?", hold=2.3, size=68, fade=0.8)
    self.until(5.6)

    # ---------------------------------------------------------------- beat 2
    self.caption("One famous identity seems to bind e and π.", run_time=0.4)
    self.cam(center=self.S, phi=18, theta=-90, zoom=1.0, run_time=2.0, added=[
        FadeIn(minus_glow, rate_func=window(0.4, 0.8)),
        Write(euler, rate_func=window(0.0, 0.8)),
        Create(unit_circle, rate_func=window(0.1, 0.4)),
        Create(half_arc, rate_func=window(0.45, 0.85)),
    ])
    self.until(9.2)

    # ---------------------------------------------------------------- beat 3
    rest_a = [euler[0], euler[2], euler[3], minus_glow, unit_circle, half_arc]
    self.caption("Feed it iπ, and the exponential returns plain −1.", run_time=0.3)
    self.zoom_to(euler[1], zoom=2.5, run_time=1.6,
                 added=[dim(m, DIM) for m in rest_a] + [FadeIn(exp_glow)])
    self.until(12.4)

    # ---------------------------------------------------------------- beat 4
    self.pull_back(run_time=1.7,
                   added=[dim(m, 1.0) for m in rest_a] + [FadeOut(exp_glow)])
    self.until(14.2)

    # ---------------------------------------------------------------- beat 5
    rest_b = [euler[0], euler[1], euler[2], unit_circle, half_arc]
    self.zoom_to(euler[3], zoom=2.5, run_time=1.5, added=[dim(m, DIM) for m in rest_b])
    self.caption(
        "For arbitrary complex arguments even a single exponential can be algebraic.",
        run_time=0.3,
    )
    self.add(ripple)
    self.play(
        FadeOut(minus_glow),
        euler[3].animate.set_color(GRAY),
        ripple.animate.scale(3.0 / 0.2).set_stroke(opacity=0),
        grid.animate(rate_func=there_and_back).set_stroke(opacity=0.3),
        run_time=1.0,
    )
    self.remove(ripple)
    grid.set_stroke(opacity=0.12)
    self.until(18.6)

    # ---------------------------------------------------------------- beat 6
    self.caption("An older theorem covers algebraic inputs only.", run_time=0.3)
    self.pull_back(run_time=1.5, added=[dim(m, 1.0) for m in rest_b])
    self.until(21.4)

    # ---------------------------------------------------------------- beat 7
    self.play(dim(euler[0], 0.35), dim(euler[1], 0.35), dim(euler[2], 0.35),
              dim(unit_circle, 0.5), run_time=0.6)
    self.until(22.7)


# ----------------------------------------------------------------------
# Act 2: Count the Inputs Too (36 s)
# ----------------------------------------------------------------------
def act_02(self):
    # ------------------------------------------------------------ data
    COLS_X = [-4.6, -2.8, -1.0, 0.8, 2.6]
    Y_ARG, Y_EXP = 1.9, 0.5
    LIVE = [0, 1, 2, 4]                       # columns that hold a number
    argument_row = [r"z_1", r"z_2", r"z_3", r"\dots", r"z_m"]
    exponential_row = [r"e^{z_1}", r"e^{z_2}", r"e^{z_3}", r"\dots", r"e^{z_m}"]
    ROWS = [argument_row, exponential_row]
    RATIO = Fraction(5, 3)
    ARGS_TWO = [1, 1j * math.pi]
    K = 0.45
    SELECTIONS = [
        [(0, 0), (1, 1), (0, 2), (1, 4)],
        [(1, 0), (0, 1), (1, 2), (0, 4)],
        [(0, 0), (1, 0), (0, 1), (1, 4)],
    ]

    # ------------------------------------------------------------ beat 1
    self.headline("Count the inputs too.", hold=2.0, size=72, fade=0.7)
    self.until(5.2)

    # ------------------------------------------------------------ beat 2
    args = MathTex(*argument_row, font_size=52)
    exps = MathTex(*exponential_row, font_size=52)
    for j, x in enumerate(COLS_X):
        args[j].move_to(self.at(x, Y_ARG))
        exps[j].move_to(self.at(x, Y_EXP))
        args[j].set_color(CORAL if j in LIVE else GRAY)
        exps[j].set_color(BLUE if j in LIVE else GRAY)

    arcs = VGroup()
    for j in LIVE:
        arcs.add(ArcBetweenPoints(args[j].get_bottom() + DOWN * 0.08,
                                  exps[j].get_top() + UP * 0.08,
                                  angle=-PI / 3, color=GOLD, stroke_width=2.5))
    exp_tag = Text("exp", font_size=22, color=GOLD)
    exp_tag.next_to(arcs[0], RIGHT, buff=0.14)

    count = MathTex("m", "+", "m", "=", f"{len(ROWS)}m").scale(0.9)
    count.move_to(self.at(5.0, 1.2))
    count[0].set_color(CORAL)
    count[1].set_color(INK)
    count[2].set_color(BLUE)
    count[3].set_color(INK)
    count[4].set_color(GOLD)

    self.caption("Arguments on top, exponentials below: 2m numbers in all.", run_time=1.0,
                 added=[LaggedStart(*[FadeIn(p, shift=DOWN * 0.2) for p in args], lag_ratio=0.15)])
    drops = []
    for k, j in enumerate(LIVE):
        parts = [Create(arcs[k]), TransformFromCopy(args[j], exps[j], path_arc=-PI / 3)]
        if k == 0:
            parts.append(FadeIn(exp_tag))
        drops.append(AnimationGroup(*parts))
    drops.insert(3, FadeIn(exps[3]))
    self.play(LaggedStart(*drops, lag_ratio=0.25), run_time=2.0)
    self.play(arcs.animate.set_stroke(opacity=0.3), Write(count), run_time=0.8)
    self.until(9.8)

    # ------------------------------------------------------------ beat 3
    ledger_parts = [args[j] for j in range(5)] + [exps[j] for j in range(5)]
    others = [args[j] for j in range(1, 5)] + [exps[j] for j in range(1, 5)]
    extras = [arcs[k] for k in range(4)] + [count]
    pair_box = SurroundingRectangle(VGroup(args[0], exps[0]), color=GOLD, corner_radius=0.15,
                                    stroke_width=2, buff=0.2)
    mid = (args[0].get_center() + exps[0].get_center()) / 2
    self.zoom_to(mid, zoom=2.0, run_time=1.3,
                 added=[dim(m, 0.28) for m in others + extras] + [Create(pair_box)])
    self.caption("One argument, one exponential: the pair is the unit of account.")
    self.until(12.4)

    # ------------------------------------------------------------ beat 4
    self.pull_back(run_time=1.4,
                   added=[dim(m, 1.0) for m in others + extras] + [FadeOut(pair_box)])
    self.until(13.8)

    # ------------------------------------------------------------ beat 5
    poly_parts = ["P(", "x", ",", "y", ")", "=", "0"]
    poly = MathTex(*poly_parts, color=GRAY).scale(1.1).move_to(self.at(-3.3, -1.5))
    poly_neq = MathTex("P(", "x", ",", "y", ")", r"\neq", "0", color=GRAY).scale(1.1)
    poly_neq.move_to(self.at(-3.3, -1.5))
    poly_neq.shift(poly[0].get_left() - poly_neq[0].get_left())
    poly_neq[5].set_color(GOLD)

    dimmable = ledger_parts + extras + [exp_tag]
    self.caption("Can some polynomial equation tie two numbers together?", run_time=0.8,
                 added=[dim(m, 0.35) for m in dimmable] + [FadeIn(poly)])
    fly_a = MathTex(argument_row[0], font_size=52, color=CORAL).move_to(args[0])
    fly_b = MathTex(exponential_row[1], font_size=52, color=BLUE).move_to(exps[1])
    self.add(fly_a, fly_b)
    self.play(fly_a.animate.move_to(poly[1]).scale(0.8).set_opacity(0.0),
              fly_b.animate.move_to(poly[3]).scale(0.8).set_opacity(0.0),
              poly[1].animate.set_color(CORAL),
              poly[3].animate.set_color(BLUE),
              run_time=1.0)
    self.remove(fly_a, fly_b)
    self.play(poly[5].animate(rate_func=there_and_back).set_opacity(0.4), run_time=0.7)
    self.until(16.4)

    # ------------------------------------------------------------ beat 6
    self.caption("Independent: no nonzero rational polynomial vanishes on them.", run_time=0.9,
                 added=[Transform(poly[5], poly_neq[5])])
    self.play(Indicate(poly[5], scale_factor=1.3, color=GOLD), run_time=0.5)
    self.until(19.4)

    # ------------------------------------------------------------ beat 7
    tie_zero = str(int(round(math.sqrt(2) ** 2 - 2, 12)))
    tie = MathTex("x^2", "-", "y", "=", r"(\sqrt{2})^2", "-", "2", "=", tie_zero, color=GRAY)
    tie.scale(0.85).move_to(self.at(3.2, -1.5))
    underline = Line(tie[8].get_corner(DL) + DOWN * 0.1 + LEFT * 0.05,
                     tie[8].get_corner(DR) + DOWN * 0.1 + RIGHT * 0.05,
                     color=GOLD, stroke_width=3)
    self.caption("A tie: √2 and 2 satisfy x² − y = 0.", run_time=1.2,
                 added=[Write(tie), Create(underline)])
    self.until(21.7)
    self.play(FadeOut(poly), FadeOut(tie), FadeOut(underline), run_time=0.5)
    self.until(22.2)

    # ------------------------------------------------------------ beat 8
    def arrow(a, b):
        return Arrow(a, b, buff=0, color=CORAL, stroke_width=4,
                     max_tip_length_to_length_ratio=0.22, max_stroke_width_to_length_ratio=12)

    def rk_counter(value, x, y):
        m = MathTex(r"\operatorname{rk}", "=", str(value), color=OLIVE).scale(0.85)
        m.move_to(self.at(x, y))
        return m

    def axes_cross(o, right, up):
        return VGroup(
            Line(o + LEFT * 0.3, o + RIGHT * right, color=GRAY, stroke_width=1.5, stroke_opacity=0.5),
            Line(o + DOWN * 0.3, o + UP * up, color=GRAY, stroke_width=1.5, stroke_opacity=0.5),
        )

    # left: z and (5/3) z, one fraction recipe apart
    o_left = self.at(-3.4, -2.3)
    ang = 25 * DEGREES
    u_dir = np.array([math.cos(ang), math.sin(ang), 0.0])
    n_dir = np.array([-math.sin(ang), math.cos(ang), 0.0])
    L = 0.9
    OFFSET = 0.12
    dep_short = arrow(o_left, o_left + L * u_dir)
    dep_long = arrow(o_left + OFFSET * n_dir, o_left + OFFSET * n_dir + float(RATIO) * L * u_dir)
    lab_z = MathTex("z", color=CORAL).scale(0.8).next_to(dep_short.get_end(), DOWN, buff=0.12)
    lab_rz = MathTex(rf"\tfrac{{{RATIO.numerator}}}{{{RATIO.denominator}}}z", color=CORAL).scale(0.8)
    lab_rz.next_to(dep_long.get_end(), UP, buff=0.1)
    cross_left = axes_cross(o_left, 1.7, 1.0)
    merge_formula = MathTex(str(RATIO.denominator), r"\cdot",
                            rf"\tfrac{{{RATIO.numerator}}}{{{RATIO.denominator}}}z",
                            "-", str(RATIO.numerator), r"\cdot", "z", "=", "0", color=INK)
    merge_formula.scale(0.85).move_to(self.at(-3.4, -0.65))
    merge_formula[2].set_color(CORAL)
    merge_formula[6].set_color(CORAL)
    merge_formula[8].set_color(OLIVE)
    unmerged = [dep_short, dep_long]
    merged = [dep_long]
    rk_left = rk_counter(len(unmerged), -0.7, -2.1)
    rk_left_after = rk_counter(len(merged), -0.7, -2.1)

    self.caption("Rationally independent: no fraction recipe makes one from the others.",
                 run_time=0.8,
                 added=[FadeIn(cross_left), GrowArrow(dep_short), GrowArrow(dep_long),
                        FadeIn(lab_z), FadeIn(lab_rz), FadeIn(merge_formula), FadeIn(rk_left)])
    self.play(dep_long.animate.shift(-OFFSET * n_dir),
              lab_rz.animate.shift(-OFFSET * n_dir),
              FadeOut(dep_short),
              FadeOut(rk_left), FadeIn(rk_left_after),
              run_time=1.0)

    # right: 1 and i pi, which no fraction recipe links
    o_right = self.at(3.2, -2.3)
    tips = [o_right + K * np.array([a.real, a.imag, 0.0]) for a in [complex(a) for a in ARGS_TWO]]
    free_one = arrow(o_right, tips[0])
    free_ipi = arrow(o_right, tips[1])
    lab_one = MathTex("1", color=CORAL).scale(0.8).next_to(tips[0], DOWN, buff=0.12)
    lab_ipi = MathTex(r"i\pi", color=CORAL).scale(0.8).next_to(tips[1], LEFT, buff=0.15)
    cross_right = axes_cross(o_right, 1.3, 1.7)
    rk_right = rk_counter(len(ARGS_TWO), 5.0, -2.0)
    self.play(FadeIn(cross_right), GrowArrow(free_one), GrowArrow(free_ipi),
              FadeIn(lab_one), FadeIn(lab_ipi), FadeIn(rk_right), run_time=1.0)
    self.play(Rotate(free_ipi, angle=-25 * DEGREES, about_point=o_right,
                     rate_func=there_and_back), run_time=0.8)
    self.until(26.1)
    self.play(*[FadeOut(m) for m in [cross_left, dep_long, lab_z, lab_rz, merge_formula,
                                     rk_left_after, cross_right, free_one, free_ipi,
                                     lab_one, lab_ipi, rk_right]], run_time=0.5)
    self.until(26.6)

    # ------------------------------------------------------------ beat 9
    self.play(*[dim(m, 1.0) for m in dimmable], run_time=0.6)
    brace = Brace(Line(self.at(-4.9, -0.2), self.at(2.9, -0.2)), DOWN, buff=0.0, color=OLIVE)
    at_least = Text("at least m", font_size=34, color=OLIVE).move_to(self.at(-1.0, -1.0))
    self.caption("Among these 2m numbers, at least m are algebraically independent.",
                 run_time=1.0, added=[GrowFromCenter(brace), FadeIn(at_least)])

    def rings_for(selection):
        group = VGroup()
        for row, col in selection:
            centre = self.at(COLS_X[col], Y_ARG if row == 0 else Y_EXP)
            wide = Circle(radius=0.5, color=OLIVE, stroke_width=10, stroke_opacity=0.25)
            ring = Circle(radius=0.5, color=OLIVE, stroke_width=4, stroke_opacity=0.9)
            group.add(VGroup(wide, ring).move_to(centre))
        return group

    ring_sets = [rings_for(s) for s in SELECTIONS]
    for i, rings in enumerate(ring_sets):
        self.play(FadeIn(rings), run_time=0.2)
        self.wait(0.3)
        if i < len(ring_sets) - 1:
            self.play(FadeOut(rings), run_time=0.2)
        else:
            self.play(dim(rings, 0.5), run_time=0.2)
    self.play(count[4].animate.scale(1.15, about_point=count[4].get_left()), run_time=0.5)
    self.until(30.8)

    # ------------------------------------------------------------ beat 10
    self.caption("When the m arguments are linearly independent over the rationals.",
                 run_time=0.6)
    self.play(*[Indicate(args[j], scale_factor=1.08, color=CORAL) for j in LIVE], run_time=1.0)
    self.until(33.4)

    # ------------------------------------------------------------ beat 11
    self.until(34.7)


# ----------------------------------------------------------------------
# Act 3: The Law, Exactly (41 s)
# ----------------------------------------------------------------------
def act_03(self):
    # ------------------------------------------------------------ data (rule 9)
    ROWS = ("arguments", "exponentials")            # the two ledger rows: 2m numbers
    ARGS_TWO = [1, 1j * math.pi]                    # the preprint: "Start with 1, i pi"
    EXPS_TWO = [np.exp(a) for a in ARGS_TWO]        # their exponentials: e, -1
    assert abs(EXPS_TWO[0] - math.e) < 1e-12
    assert abs(EXPS_TWO[1] + 1) < 1e-12
    minus_one = str(int(round(EXPS_TWO[1].real)))   # "-1"
    two = str(len(ARGS_TWO))                        # "2"
    ATTRIB = "The preprint states: the left side never falls below the right."

    def dims(mobs, k):
        return [dim(m, k) for m in mobs]

    # ------------------------------------------------------------ beat 1: headline
    head = Text("A claimed proof of\nSchanuel's conjecture", font_size=64, color=INK,
                weight=BOLD, line_spacing=0.9, t2c={"claimed": GOLD})
    if head.width > 12.6:
        head.scale_to_fit_width(12.6)
    self.fixed(head)
    self.play(Write(head), run_time=1.0)
    self.until(4.5)
    self.play(FadeOut(head), run_time=0.7)
    self.remove(head)
    self.until(5.2)

    # ------------------------------------------------------------ beat 2: the theorem
    setup = MathTex(r"\text{For any }", r"z", r"=", r"(z_1,\dots,z_m)", r"\in",
                    r"\mathbb{C}^m", color=INK).scale(0.9)
    setup[1].set_color(CORAL)
    setup[3].set_color(CORAL)
    setup.move_to(self.at(0, 2.0))

    thm = MathTex(r"\operatorname{td}_{\mathbb{Q}}", r"\mathbb{Q}(", r"z_1,\dots,z_m", r",",
                  r"e^{z_1},\dots,e^{z_m}", r")", r"\ge", r"\operatorname{rk}_{\mathbb{Q}}",
                  r"z", color=INK)
    thm.scale_to_fit_width(11.5)
    thm.move_to(self.at(0, 0.5))
    thm_cols = [OLIVE, INK, CORAL, GRAY, BLUE, INK, GOLD, OLIVE, CORAL]
    for part, col in zip(thm, thm_cols):
        part.set_color(col)

    ge_glow = thm[6].copy().set_fill(opacity=0).set_stroke(GOLD, width=8, opacity=0.0)
    ge_glow.shift(IN * 0.01)
    self.add(ge_glow)

    self.play(Write(setup), run_time=1.0)
    self.caption(ATTRIB, run_time=2.2,
                 added=[Write(thm), ge_glow.animate.set_stroke(opacity=0.25)])
    self.until(10.2)

    # ------------------------------------------------------------ beat 3: stop A
    self.caption(f"Arguments and exponentials, counted together: {len(ROWS)}m numbers.",
                 run_time=0.3)
    rest_a = [thm[i] for i in (0, 1, 5, 6, 7, 8)] + [ge_glow, setup]
    centre_a = VGroup(thm[2].copy(), thm[3].copy(), thm[4].copy()).get_center()
    self.zoom_to(centre_a, zoom=2.0, run_time=1.3, added=dims(rest_a, 0.28))
    self.until(13.2)
    self.pull_back(run_time=1.0, added=dims(rest_a, 1.0))
    self.until(14.2)

    # ------------------------------------------------------------ beat 4: stop B
    self.caption("td: the largest number of them no polynomial can tie.", run_time=0.3)
    rest_b = [thm[i] for i in range(1, 9)] + [ge_glow, setup]
    fence = SurroundingRectangle(VGroup(*[thm[i].copy() for i in range(1, 6)]), buff=0.06,
                                 corner_radius=0.12, color=INK, stroke_width=1.5)
    self.zoom_to(thm[0].get_center(), zoom=2.5, run_time=1.3, added=dims(rest_b, 0.28))
    self.until(17.2)
    self.pull_back(run_time=1.0, added=dims(rest_b, 1.0) + [Create(fence)])
    self.until(18.2)

    # ------------------------------------------------------------ beat 5: stop C
    self.caption("rk: how many arguments rational combinations cannot merge.", run_time=0.3)
    rest_c = [thm[i] for i in (0, 1, 2, 3, 4, 5, 6, 8)] + [ge_glow, setup, fence]
    rk_glow = thm[7].copy().set_fill(opacity=0).set_stroke(OLIVE, width=8, opacity=0.3)
    rk_glow.shift(IN * 0.01)
    self.zoom_to(thm[7].get_center(), zoom=2.5, run_time=1.3,
                 added=dims(rest_c, 0.28) + [FadeIn(rk_glow)])
    self.until(21.2)

    # ------------------------------------------------------------ beat 6: pull back, balance
    self.caption(ATTRIB, run_time=0.3)
    self.pull_back(run_time=0.8, added=dims(rest_c, 1.0) + [FadeOut(rk_glow)])
    pivot = thm[6].get_center()
    self.play(thm[6].animate(rate_func=there_and_back).scale(1.25, about_point=pivot),
              ge_glow.animate(rate_func=there_and_back).scale(1.25, about_point=pivot),
              run_time=0.45)
    self.until(22.8)

    # ------------------------------------------------------------ beat 7: second headline
    self.caption(None, run_time=0.3)
    plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                      stroke_width=0, fill_color=BG, fill_opacity=0.98)
    words = Text("If so, e and π share no equation.", font_size=64, color=INK, weight=BOLD)
    if words.width > 12.6:
        words.scale_to_fit_width(12.6)
    self.fixed(plate)
    self.fixed(words)
    self.play(FadeIn(plate), Write(words), run_time=0.8)

    old_centre = thm.get_center()
    new_centre = self.at(0, 2.6)
    thm.generate_target()
    thm.target.scale(0.6).move_to(new_centre).set_opacity(0.45)
    ge_glow.generate_target()
    ge_glow.target.scale(0.6, about_point=old_centre).shift(new_centre - old_centre)
    ge_glow.target.set_stroke(width=5, opacity=0.25 * 0.45)
    self.play(FadeOut(setup), FadeOut(fence), MoveToTarget(thm), MoveToTarget(ge_glow),
              run_time=1.0)
    self.until(25.05)
    self.play(FadeOut(plate), FadeOut(words), run_time=0.7)
    self.remove(plate, words)
    self.until(25.8)

    # ------------------------------------------------------------ beat 8: the ledger
    XL, XR, YT, YB = -1.3, 1.3, 1.0, -0.6
    grid = VGroup(
        Line(self.at(-2.6, 0.2), self.at(2.6, 0.2)),
        Line(self.at(0, -1.4), self.at(0, 1.8)),
    ).set_stroke(GRAY, width=1, opacity=0.5)

    c_one = MathTex(str(ARGS_TWO[0]), color=CORAL).scale(1.5).move_to(self.at(XL, YT))
    c_ipi = MathTex(r"i", r"\pi", color=CORAL).scale(1.5).move_to(self.at(XR, YT))
    c_e = MathTex(r"e", color=BLUE).scale(1.5).move_to(self.at(XL, YB))
    c_m1 = MathTex(minus_one, color=BLUE).scale(1.5).move_to(self.at(XR, YB))

    def arc_for(x):
        return ArcBetweenPoints(self.at(x + 0.55, YT - 0.3), self.at(x + 0.55, YB + 0.3),
                                angle=-PI / 3, color=GOLD, stroke_width=2.5)

    arcs = VGroup(arc_for(XL), arc_for(XR))
    exp_tag = Text("exp", font_size=22, color=GOLD)
    exp_tag.next_to(arcs[0], RIGHT, buff=0.08).shift(UP * 0.3)

    self.caption("Start with 1 and iπ; their exponentials are e and −1.", run_time=0.9,
                 added=[Create(grid), FadeIn(c_one), FadeIn(c_ipi)])
    self.play(Create(arcs), FadeIn(exp_tag),
              TransformFromCopy(c_one, c_e), TransformFromCopy(c_ipi, c_m1), run_time=1.5)
    self.until(30.0)

    # ------------------------------------------------------------ beat 9: worthless entries
    strike = Line(c_m1.get_corner(DL) + 0.12 * DL, c_m1.get_corner(UR) + 0.12 * UR,
                  color=GRAY, stroke_width=3)
    self.caption("−1 and 1 are rational: worthless for the count.", run_time=1.2,
                 added=[Create(strike), c_m1.animate.set_color(GRAY),
                        c_one.animate.set_color(GRAY),
                        arcs.animate.set_stroke(opacity=0.3),
                        exp_tag.animate.set_opacity(0.3)])
    rank_two = MathTex(r"\operatorname{rk}_{\mathbb{Q}}", r"(1,\,i\pi)", r"=", two,
                       color=INK).scale(0.85)
    rank_two[0].set_color(OLIVE)
    rank_two[1].set_color(CORAL)
    rank_two[3].set_color(OLIVE)
    rank_two.move_to(self.at(4.6, 0.2))
    self.play(Write(rank_two), run_time=1.0)
    self.until(33.6)

    # ------------------------------------------------------------ beat 10: peel i, two survive
    i_tag = Text("i is algebraic", font_size=24, color=GRAY).move_to(self.at(-3.6, 0.5))
    self.play(c_ipi[0].animate.move_to(self.at(-3.6, 1.0)).set_color(GRAY),
              FadeIn(i_tag), run_time=1.2)

    k = 2.0 / 1.5
    pi_t = c_ipi[1].copy().scale(k).move_to(self.at(0.5, 0.2))
    e_t = c_e[0].copy().scale(k).move_to(self.at(-0.5, 0.2))
    # same baseline for the two survivors
    pi_t.align_to(e_t, DOWN)
    glows = VGroup(
        pi_t.copy().set_fill(opacity=0).set_stroke(CORAL, width=8, opacity=0.3),
        e_t.copy().set_fill(opacity=0).set_stroke(BLUE, width=8, opacity=0.3),
    ).shift(IN * 0.01)
    self.caption("If the theorem holds, two must survive: e and π.", run_time=1.4,
                 added=[c_one.animate.set_opacity(0.25), c_m1.animate.set_opacity(0.25),
                        strike.animate.set_stroke(opacity=0.25),
                        grid.animate.set_stroke(opacity=0.12),
                        FadeOut(arcs), FadeOut(exp_tag),
                        Transform(c_ipi[1], pi_t), Transform(c_e[0], e_t),
                        FadeIn(glows)])

    td_two = MathTex(r"\operatorname{td}_{\mathbb{Q}}", r"\mathbb{Q}(", r"i\pi", r",", r"e",
                     r")", r"\ge", two, color=INK).scale(0.75)
    td_two[0].set_color(OLIVE)
    td_two[2].set_color(CORAL)
    td_two[4].set_color(BLUE)
    td_two[6].set_color(GOLD)
    td_two[7].set_color(GOLD)
    td_two.move_to(self.at(4.4, 0.2))
    self.play(FadeOut(rank_two), Write(td_two), run_time=1.0)
    self.until(38.4)

    # ------------------------------------------------------------ beat 11: what is a z?
    bright = interpolate_color(ManimColor(CORAL), ManimColor(INK), 0.25)
    thm.generate_target()
    thm.target.set_opacity(1.0)
    thm.target[2].set_color(bright)
    thm.target[8].set_color(bright)
    self.play(MoveToTarget(thm), ge_glow.animate.set_stroke(opacity=0.25),
              c_ipi[0].animate.set_opacity(0.4), i_tag.animate.set_opacity(0.4),
              td_two.animate.set_opacity(0.4), run_time=0.6)
    self.until(39.7)


# ----------------------------------------------------------------------
# Act 4: A Number Is a Journey (45 s)
# ----------------------------------------------------------------------
def act_04(self):
    # ------------------------------------------------------------ mathematics
    C = 0.4                                   # scene units per radian of angle (scale only)
    Z_EX = complex(0.3, 7 * math.pi / 3)      # the film's example z
    Z_HALF = complex(0.0, math.pi)            # i*pi, the Act 1 argument
    R_IN, R_OUT = 0.25, 2.6
    T_LO, T_HI = -math.tau, 2 * math.tau
    S0 = self.S

    def helicoid(r, t):
        return np.array([r * math.cos(t), r * math.sin(t), C * t])

    def u_path(s, z):
        return complex(np.exp(s * z))

    def lift(s, z):
        u = u_path(s, z)
        return np.array([u.real, u.imag, C * s * z.imag])

    def floor_pt(s, z):
        u = u_path(s, z)
        return np.array([u.real, u.imag, 0.0])

    END = u_path(1.0, Z_EX)
    TOP = lift(1.0, Z_EX)
    SHEET = helicoid(2.2, math.pi / 4 + math.tau)[2] - helicoid(2.2, math.pi / 4)[2]
    assert abs(SHEET - C * math.tau) < 1e-12
    assert abs(lift(1.0, Z_HALF)[2] - SHEET / 2) < 1e-12        # half a turn = half the bar
    assert abs(u_path(1.0, Z_HALF) - (-1)) < 1e-12              # exp(i pi) = -1
    for s_chk in (0.25, 0.6, 1.0):                               # the path lies on the surface
        p = lift(s_chk, Z_EX)
        q = helicoid(abs(u_path(s_chk, Z_EX)), s_chk * Z_EX.imag)
        assert np.linalg.norm(p - q) < 1e-9

    # ------------------------------------------------------------ helpers
    def sq(a, b):
        return squish_rate_func(smooth, a, b)

    def cap_anims(text, rf=None):
        """The kit caption as animations, so that it can ride a camera move."""
        anims = self._caption_out()
        if text:
            words = Text(text, slant=ITALIC, font_size=30, color=INK)
            if words.width > 13.0:
                words.scale_to_fit_width(13.0)
            plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3,
                              stroke_width=0, fill_color=BG, fill_opacity=0.8)
            group = VGroup(plate, words)
            group.to_edge(DOWN, buff=0.35)
            new = self.fixed(group)
            anims = [FadeIn(new)] + anims
            self._cap = new
        if rf is not None:
            for a in anims:
                a.set_rate_func(rf)
        return anims

    def build_theorem():
        th = MathTex(
            r"\operatorname{td}_{\mathbb{Q}}", r"\mathbb{Q}(", r"z_1,\dots,z_m", r",",
            r"e^{z_1},\dots,e^{z_m}", r")", r"\ge", r"\operatorname{rk}_{\mathbb{Q}}", r"z",
            font_size=56, color=INK,
        )
        th.scale_to_fit_width(11.5)
        th.move_to(self.at(0, 0.4, 0))
        for i, col in zip(range(9), (OLIVE, INK, CORAL, GRAY, BLUE, INK, GOLD, OLIVE, CORAL)):
            th[i].set_color(col)
        return th

    # ------------------------------------------------------------ beat 1: the law at rest
    theorem = build_theorem()
    z1 = theorem[2][0:2]
    rest = VGroup(*[g for i in range(9) for j, g in enumerate(theorem[i])
                    if not (i == 2 and j < 2)])
    ge_glow = glow(theorem[6], GOLD)
    self.play(FadeIn(ge_glow), FadeIn(rest), FadeIn(z1),
              *cap_anims("Arguments and exponentials, counted together."), run_time=1.0)
    self.until(4.6)

    # ------------------------------------------------------------ beat 2: THE BIG ZOOM
    z1_glow = z1.copy()
    z1_glow.set_fill(opacity=0)
    z1_glow.set_stroke(CORAL, width=10, opacity=0.3)
    z1_glow.shift(IN * 0.01)
    z1_point = z1.get_center().copy()
    self.zoom_to(z1_point, zoom=3.0, run_time=3.0, added=[
        dim(rest, 0.25).set_rate_func(sq(0, 0.2)),
        dim(ge_glow, 0.25).set_rate_func(sq(0, 0.2)),
        FadeIn(z1_glow, rate_func=sq(0, 0.2)),
        *cap_anims("What is one of these letters, really?", sq(0, 0.15)),
    ])
    self.until(8.8)

    # ------------------------------------------------------------ beat 3: headline
    head = self.fixed(Text("A number is a journey.", font_size=72, color=INK, weight=BOLD))
    self.play(Write(head), dim(z1, 0.15), dim(z1_glow, 0.5), *cap_anims(None), run_time=0.9)
    self.wait(1.4)
    self.play(FadeOut(head), dim(z1, 1.0), dim(z1_glow, 1.0), run_time=0.7)
    self.remove(head)
    self.until(11.8)

    # ------------------------------------------------------------ beat 4: the letter is an integral
    # The sign and its two limits are ONE part: split parts detach the limits.
    integral = MathTex(r"z", r"=", r"\int_{1}^{e^{z}}", r"\frac{du}{u}",
                       font_size=56, color=INK)
    integral[0].set_color(CORAL)
    integral[2].set_color(BLUE)          # both limits
    integral[2][0].set_color(GOLD)       # the integral sign
    integral.scale_to_fit_width(3.4)
    if integral.height > 1.5:
        integral.scale_to_fit_height(1.5)
    integral.move_to(z1_point + np.array([0.0, 0.08, 0.0]))
    self.play(ReplacementTransform(z1, integral), FadeOut(z1_glow), FadeOut(rest),
              FadeOut(ge_glow),
              *cap_anims("z is what you collect walking from 1 to exp(z).", sq(0.4, 1.0)),
              run_time=1.4)
    self.remove(rest, ge_glow, z1_glow)
    self.until(15.4)

    # ------------------------------------------------------------ set piece objects
    axes = VGroup(
        Line(self.at(-3.2, 0), self.at(3.2, 0)),
        Line(self.at(0, -3.2), self.at(0, 3.2)),
    ).set_stroke(GRAY, width=1.5, opacity=0.5)
    unit_circle = Circle(radius=1.0).set_stroke(GRAY, width=1.5, opacity=0.4).move_to(self.S)
    one_dot = Dot(S0 + floor_pt(0.0, Z_EX), radius=0.08, color=BLUE)
    puncture = Dot(self.S, radius=0.2, color=BG).set_stroke(GOLD, width=2)
    uplane = VGroup(axes, unit_circle, one_dot, puncture)
    re_lab = Text("Re u", font_size=26, color=GRAY).move_to(self.at(3.9, 0, 0))
    im_lab = Text("Im u", font_size=26, color=GRAY).move_to(self.at(0, 3.9, 0))
    self.add_fixed_orientation_mobjects(re_lab, im_lab)
    self.remove(re_lab, im_lab)

    surf = Surface(
        lambda u, v: S0 + helicoid(u, v),
        u_range=[R_IN, R_OUT], v_range=[T_LO, T_HI], resolution=(5, 72),
        checkerboard_colors=[BLUE, interpolate_color(ManimColor(BLUE), ManimColor(BG), 0.14)],
        fill_opacity=0.28, stroke_color=BLUE, stroke_width=0.5,
    )
    surf.set_stroke(BLUE, width=0.5, opacity=0.5)
    surf.submobjects.sort(key=lambda f: f.get_center()[2])

    n_rungs = int(round((T_HI - T_LO) / (math.pi / 6)))
    rungs = VGroup(*[
        Line(S0 + helicoid(R_IN, T_LO + k * math.pi / 6), S0 + helicoid(R_OUT, T_LO + k * math.pi / 6))
        for k in range(n_rungs + 1)
    ]).set_stroke(BLUE, width=1.5, opacity=0.6)

    card_tex = MathTex(
        r"z_j", r"=", r"\int_{1}^{e^{z_j}}", r"\frac{du}{u}", r",\quad",
        r"u", r"=", r"\exp(s\,z_j)", r",\quad", r"0\le s\le 1", color=INK,
    ).scale(0.7)
    card_tex[0].set_color(CORAL)
    card_tex[2].set_color(BLUE)
    card_tex[2][0].set_color(GOLD)
    card_tex[7].set_color(BLUE)
    card_tex[7][5:7].set_color(CORAL)
    card_tex[9].set_color(GRAY)
    card_plate = SurroundingRectangle(card_tex, buff=0.16, stroke_color=GRAY, stroke_width=1,
                                      fill_color=BG, fill_opacity=0.85)
    card = VGroup(card_plate, card_tex).to_edge(UP, buff=0.3)
    self.fixed(card)
    self._card = card

    s_tracker = ValueTracker(0.0)
    s_label = MathTex(r"s\,=", color=GRAY).scale(0.7)
    s_num = DecimalNumber(0.0, num_decimal_places=2, color=GRAY).scale(0.7)
    s_num.next_to(s_label, RIGHT, buff=0.12)
    readout = VGroup(s_label, s_num)
    readout.next_to(card_plate, DOWN, buff=0.14, aligned_edge=RIGHT)
    self.fixed(readout)

    def readout_update(m):
        m.set_value(s_tracker.get_value())
        m.set_color(GRAY)
        self.camera.add_fixed_in_frame_mobjects(m)

    # ------------------------------------------------------------ beat 5: SET PIECE 1
    view_c = self.at(0, 0, 1.4)
    self.cam(center=view_c, phi=65, theta=-50, zoom=0.68, run_time=4.2, added=[
        FadeOut(integral, rate_func=sq(0, 0.24)),
        FadeIn(uplane, rate_func=sq(0.08, 0.44)),
        FadeIn(re_lab, rate_func=sq(0.3, 0.6)),
        FadeIn(im_lab, rate_func=sq(0.3, 0.6)),
        Create(surf, lag_ratio=0.04, rate_func=sq(0.12, 0.95)),
        Create(rungs, lag_ratio=0.25, rate_func=sq(0.12, 0.95)),
        FadeIn(card, rate_func=sq(0.76, 1.0)),
        FadeIn(readout, rate_func=sq(0.76, 1.0)),
        *cap_anims("The floor is the plane of u; the logarithm spirals above it.", sq(0, 0.12)),
    ])
    self.orbit(0.1)
    self.until(20.4)

    # ------------------------------------------------------------ beat 6: the example path
    path = ParametricFunction(lambda s: S0 + lift(s, Z_EX), t_range=[0, 1, 0.01])
    path.set_stroke(CORAL, width=5)
    shadow = ParametricFunction(lambda s: S0 + floor_pt(s, Z_EX), t_range=[0, 1, 0.01])
    shadow.set_stroke(CORAL, width=2.5, opacity=0.4)
    path_dot = Dot3D(S0 + lift(0.0, Z_EX), radius=0.09, color=CORAL)
    path_dot.add_updater(lambda m: m.move_to(S0 + lift(s_tracker.get_value(), Z_EX)))
    s_num.add_updater(readout_update)
    self.play(FadeIn(path_dot), *cap_anims("An example z, chosen by the film."), run_time=0.4)
    self.play(s_tracker.animate.set_value(1.0), Create(path), Create(shadow),
              run_time=4.6, rate_func=linear)
    self.until(25.8)

    # ------------------------------------------------------------ beat 7: height is the angle
    foot = S0 + floor_pt(1.0, Z_EX)
    plumb = DashedLine(S0 + TOP, foot, dash_length=0.12).set_stroke(GRAY, width=2.5)
    endpoint_dot = Dot3D(foot, radius=0.09, color=BLUE)
    radial = np.array([END.real, END.imag, 0.0]) / abs(END)
    b0 = foot + 0.15 * radial
    b1 = b0 + np.array([0.0, 0.0, C * Z_EX.imag])
    bracket = VGroup(
        Line(b0, b1),
        Line(b0, b0 + 0.16 * radial),
        Line(b1, b1 + 0.16 * radial),
    ).set_stroke(CORAL, width=3)
    self.play(Create(plumb), FadeIn(endpoint_dot, rate_func=sq(0.6, 1.0)),
              FadeIn(bracket, rate_func=sq(0.5, 1.0)),
              *cap_anims("Height is the angle turned: the imaginary part of z.", sq(0, 0.35)),
              run_time=1.2)
    self.until(29.0)

    # ------------------------------------------------------------ beat 8: THE GASP
    T_BAR = -math.pi / 3                      # azimuth clear of the example path
    bar_lo = S0 + helicoid(2.45, T_BAR)
    bar_hi = S0 + helicoid(2.45, T_BAR + math.tau)
    assert abs((bar_hi - bar_lo)[2] - SHEET) < 1e-12
    tau_bar = Line(bar_lo, bar_hi).set_stroke(GOLD, width=7)
    tau_glow = Line(bar_lo, bar_hi).set_stroke(GOLD, width=16, opacity=0.25)
    bar_radial = np.array([math.cos(T_BAR), math.sin(T_BAR), 0.0])
    tau_label = MathTex(r"2\pi", color=GOLD).scale(1.25)
    tau_label.move_to((bar_lo + bar_hi) / 2 + 0.75 * bar_radial)
    self.add_fixed_orientation_mobjects(tau_label)
    self.remove(tau_label)
    self.play(Create(tau_glow), Create(tau_bar), FadeIn(tau_label, rate_func=sq(0.5, 1.0)),
              *cap_anims("One full loop around zero adds 2πi.", sq(0, 0.35)),
              run_time=1.2)
    self.play(tau_glow.animate.set_stroke(opacity=0.6), rate_func=there_and_back, run_time=0.6)
    self.until(32.6)

    # ------------------------------------------------------------ beat 9: the Act 1 payoff
    minus_dot = Dot(S0 + floor_pt(1.0, Z_HALF), radius=0.08, color=GRAY)
    minus_label = MathTex(r"-1", color=GRAY).scale(1.15).move_to(self.at(-1.7, 0.7, 0))
    self.add_fixed_orientation_mobjects(minus_label)
    self.remove(minus_label)
    half_path = ParametricFunction(lambda s: S0 + lift(s, Z_HALF), t_range=[0, 1, 0.01])
    half_path.set_stroke(CORAL, width=5)
    half_plumb = DashedLine(S0 + lift(1.0, Z_HALF), S0 + floor_pt(1.0, Z_HALF),
                            dash_length=0.12).set_stroke(GRAY, width=2.5)
    self.play(
        dim(path, 0.4).set_rate_func(sq(0, 0.25)),
        dim(shadow, 0.4).set_rate_func(sq(0, 0.25)),
        dim(path_dot, 0.4).set_rate_func(sq(0, 0.25)),
        dim(bracket, 0.4).set_rate_func(sq(0, 0.25)),
        FadeIn(minus_dot, rate_func=sq(0, 0.2)),
        FadeIn(minus_label, rate_func=sq(0, 0.2)),
        Create(half_path),
        *cap_anims("exp(iπ) lands on plain −1; the path remembers half a turn.",
                   sq(0, 0.2)),
        run_time=2.0,
    )
    self.play(Create(half_plumb), run_time=0.9)
    self.until(37.0)

    # ------------------------------------------------------------ beat 10: ghost endpoints
    up = np.array([0.0, 0.0, SHEET])
    plumb_ext = DashedLine(S0 + TOP - up, S0 + TOP + up, dash_length=0.12)
    plumb_ext.set_stroke(GRAY, width=2, opacity=0.4)
    ghosts = VGroup(*[
        Circle(radius=0.14).set_stroke(GOLD, width=3).move_to(S0 + TOP + k * up)
        for k in (1, -1)
    ])
    self.add_fixed_orientation_mobjects(*ghosts)
    self.remove(*ghosts)
    self.play(dim(path, 1.0), dim(path_dot, 1.0), FadeIn(plumb_ext),
              FadeIn(ghosts[0]), FadeIn(ghosts[1]),
              *cap_anims("Same endpoint, different journeys: whole turns apart."),
              run_time=0.6)
    self.play(ghosts[0].animate.scale(1.5), ghosts[1].animate.scale(1.5),
              rate_func=there_and_back, run_time=0.8)
    self.until(39.4)

    # ------------------------------------------------------------ beat 11: back to the law
    path_dot.clear_updaters()
    s_num.clear_updaters()
    theorem2 = build_theorem()
    ge_glow2 = glow(theorem2[6], GOLD)

    def spiral_at(target):
        sp = ParametricFunction(
            lambda t: np.array([(0.02 + 0.14 * t / (3.5 * math.pi)) * math.cos(t),
                                (0.02 + 0.14 * t / (3.5 * math.pi)) * math.sin(t), 0.0]),
            t_range=[0, 3.5 * math.pi, 0.05],
        ).set_stroke(CORAL, width=2.5)
        sp.move_to(np.array([target.get_center()[0], target.get_top()[1] + 0.42, 0.0]))
        return sp

    spirals = VGroup(spiral_at(theorem2[2][0:2]), spiral_at(theorem2[2][7:9]),
                     spiral_at(theorem2[8]))
    leaving = [surf, rungs, uplane, re_lab, im_lab, path, shadow, path_dot, plumb, plumb_ext,
               endpoint_dot, bracket, tau_bar, tau_glow, tau_label, half_path, half_plumb,
               minus_dot, minus_label, ghosts[0], ghosts[1], readout]
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=2.6, added=[
        *[FadeOut(m, rate_func=sq(0, 0.55)) for m in leaving],
        *[a.set_rate_func(sq(0, 0.4)) for a in self._card_out()],
        FadeIn(ge_glow2, rate_func=sq(0.5, 1.0)),
        FadeIn(theorem2, rate_func=sq(0.5, 1.0)),
        FadeIn(spirals, rate_func=sq(0.6, 1.0)),
        *cap_anims("The preprint reads each number as a path integral.", sq(0, 0.2)),
    ])
    self.until(43.0)

    # ------------------------------------------------------------ beat 12: rest
    self.until(43.7)


# ----------------------------------------------------------------------
# Act 5: Five Constants, One Ledger (28 s)
# ----------------------------------------------------------------------
def act_05(self):
    # ------------------------------------------------------------ the mathematics
    ARGS_FIVE = [1, 1j * math.pi, math.pi, math.log(math.pi), math.e * math.log(math.pi)]
    EXPS_FIVE = [complex(np.exp(complex(a))) for a in ARGS_FIVE]
    assert abs(EXPS_FIVE[0] - math.e) < 1e-12
    assert abs(EXPS_FIVE[1] + 1) < 1e-12
    assert abs(EXPS_FIVE[2] - math.exp(math.pi)) < 1e-9
    assert abs(EXPS_FIVE[3] - math.pi) < 1e-12
    assert abs(EXPS_FIVE[4] - math.pi ** math.e) < 1e-9
    NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
    CONSTANTS = [math.e, math.pi, math.log(math.pi), math.exp(math.pi), math.pi ** math.e]
    E_PI, PI_E = CONSTANTS[3], CONSTANTS[4]
    GAP = E_PI - PI_E
    W0, W1 = 22, 24                      # labelled window of the number line
    X0, X1 = -5.0, 5.0
    K5 = (X1 - X0) / (W1 - W0)           # scene units per 1, one scale for all ticks
    assert W0 < PI_E < E_PI < W1

    def xpos(v):
        return X0 + K5 * (v - W0)

    COLS = [-4.8, -2.4, 0.0, 2.4, 4.8]
    Y_ARGS, Y_EXPS, Y_HARV, Y_TOP, Y_LINE = 2.0, 0.7, -1.3, 1.7, -1.0
    TILE_W, TILE_H = 1.9, 0.72

    def tile_row(parts, y, colors, size=48):
        row = MathTex(*parts, font_size=size, color=INK)
        row.move_to(self.at(0, y))
        for k in range(5):
            part = row[2 * k]
            part.shift(RIGHT * (self.at(COLS[k], 0)[0] - part.get_center()[0]))
            part.set_color(colors[k])
        for k in range(4):
            comma = row[2 * k + 1]
            mid = self.at((COLS[k] + COLS[k + 1]) / 2, 0)[0]
            comma.shift(RIGHT * (mid - comma.get_center()[0]))
            comma.set_color(GRAY)
        return row

    def outlines(y, colors):
        boxes = VGroup()
        for k in range(5):
            box = RoundedRectangle(width=TILE_W, height=TILE_H, corner_radius=0.14,
                                   stroke_color=colors[k], stroke_width=2,
                                   stroke_opacity=0.75, fill_opacity=0.0)
            box.move_to(self.at(COLS[k], y))
            boxes.add(box)
        return boxes

    # ------------------------------------------------------------ beat 1: headline
    self.headline("Five constants,\nno equation among them.", hold=1.7, fade=0.7)
    self.until(5.0)

    # ------------------------------------------------------------ beat 2: the ledger
    exp_colors = [BLUE, GRAY, BLUE, BLUE, BLUE]
    a5_args = tile_row([r"1", r",\ {}", r"i\pi", r",\ {}", r"\pi", r",\ {}",
                        r"\log\pi", r",\ {}", r"e\log\pi"], Y_ARGS, [CORAL] * 5)
    a5_exps = tile_row([r"e", r",\ {}", r"-1", r",\ {}", r"e^{\pi}", r",\ {}",
                        r"\pi", r",\ {}", r"\pi^{e}"], Y_EXPS, exp_colors)
    arg_boxes = outlines(Y_ARGS, [CORAL] * 5)
    exp_boxes = outlines(Y_EXPS, exp_colors)
    arcs = VGroup()
    for k in range(5):
        arc = CurvedArrow(self.at(COLS[k] - 0.15, Y_ARGS - TILE_H / 2 - 0.04),
                          self.at(COLS[k] - 0.15, Y_EXPS + TILE_H / 2 + 0.04),
                          angle=0.9, color=GOLD, stroke_width=3, tip_length=0.14)
        arcs.add(arc)
    exp_tag = MathTex(r"\exp", color=GOLD).scale(0.6)
    exp_tag.move_to(self.at(COLS[0] + 0.42, (Y_ARGS + Y_EXPS) / 2))
    exp_commas = VGroup(*[a5_exps[2 * k + 1] for k in range(4)])
    a5_counter = Text("at least " + NUMBER_WORDS[len(ARGS_FIVE)], font_size=34, color=OLIVE)
    a5_counter.move_to(self.at(0, -0.2))

    self.caption("Five independent arguments in, at least five independent numbers out.",
                 run_time=1.0, added=[FadeIn(a5_args), FadeIn(arg_boxes)])
    columns = []
    for k in range(5):
        group = [Create(arcs[k]),
                 ReplacementTransform(a5_args[2 * k].copy(), a5_exps[2 * k]),
                 Create(exp_boxes[k])]
        if k == 0:
            group.append(FadeIn(exp_tag))
        columns.append(AnimationGroup(*group))
    self.play(LaggedStart(*columns, lag_ratio=0.2), FadeIn(exp_commas, run_time=2.2),
              run_time=2.2)
    self.play(FadeIn(a5_counter, shift=UP * 0.15), run_time=0.7)
    self.until(9.8)

    # ------------------------------------------------------------ beat 3: the paper's check
    arg_values = VGroup(*[a5_args[2 * k] for k in range(5)])
    self.caption("The paper checks that the five arguments are rationally independent.",
                 run_time=0.6)
    self.play(*[Indicate(m, scale_factor=1.06, color=CORAL) for m in arg_values],
              *[Indicate(b, scale_factor=1.06, color=CORAL) for b in arg_boxes],
              run_time=1.0)
    self.until(12.2)

    # ------------------------------------------------------------ beat 4: the harvest
    a5_constants = tile_row([r"e", r",\ {}", r"\pi", r",\ {}", r"\log\pi", r",\ {}",
                             r"e^{\pi}", r",\ {}", r"\pi^{e}"], Y_HARV, [INK] * 5, size=42)
    const_commas = VGroup(*[a5_constants[2 * k + 1] for k in range(4)])
    a5_rings = VGroup(*[Circle(radius=0.62, stroke_color=GOLD, stroke_width=3)
                        .move_to(self.at(COLS[k], Y_HARV)) for k in range(5)])
    a5_values = VGroup()
    for k, v in enumerate(CONSTANTS):
        label = MathTex(rf"\approx {v:.4f}", color=GRAY).scale(0.55)
        label.move_to(self.at(COLS[k], Y_HARV - 0.85))
        a5_values.add(label)
    # paper's order e, pi, log pi, e^pi, pi^e and where each one sits in the ledger
    sources = [a5_exps[0], a5_exps[6], a5_args[6], a5_exps[4], a5_exps[8]]
    pulse = [Indicate(m, scale_factor=1.15, color=GOLD) for m in sources + [a5_args[4]]]
    self.caption("The preprint's corollary: no rational polynomial ties these five.",
                 run_time=1.0, added=pulse)
    ledger = VGroup(a5_args, a5_exps, arg_boxes, exp_boxes, arcs, exp_tag, a5_counter)
    flights = [AnimationGroup(ReplacementTransform(sources[k].copy(), a5_constants[2 * k]),
                              Create(a5_rings[k])) for k in range(5)]
    self.play(LaggedStart(*flights, lag_ratio=0.2), FadeIn(const_commas, run_time=1.6),
              dim(ledger, 0.3), run_time=1.6)
    self.play(FadeIn(a5_values, shift=DOWN * 0.1), run_time=0.8)
    self.until(16.8)

    # ------------------------------------------------------------ beat 5: true-scale line
    harvest = VGroup(a5_constants, a5_rings, a5_values)
    self.caption("Two of the five sit close together on a true-scale line.", run_time=0.8,
                 added=[FadeOut(ledger), harvest.animate.shift(UP * (Y_TOP - Y_HARV))])
    self.remove(ledger, *ledger.get_family())

    axis = Line(self.at(X0, Y_LINE), self.at(X1, Y_LINE), color=GRAY, stroke_width=2.5)
    a5_numberline = VGroup(axis)
    for w in (W0, W1):
        end_tick = Line(self.at(xpos(w), Y_LINE - 0.125), self.at(xpos(w), Y_LINE + 0.125),
                        color=GRAY, stroke_width=2.5)
        end_label = MathTex(f"{w}", color=GRAY).scale(0.7)
        end_label.move_to(self.at(xpos(w), Y_LINE - 0.45))
        a5_numberline.add(end_tick, end_label)
    a5_ticks = VGroup()
    tick_tops = []
    for v, tex in ((E_PI, r"e^{\pi}"), (PI_E, r"\pi^{e}")):
        tick = Line(self.at(xpos(v), Y_LINE - 0.2), self.at(xpos(v), Y_LINE + 0.2),
                    color=BLUE, stroke_width=4)
        label = MathTex(tex, color=BLUE).scale(0.7)
        label.move_to(self.at(xpos(v), Y_LINE - 0.45))
        a5_ticks.add(tick, label)
        tick_tops.append(tick.get_end())
    a5_guides = VGroup()
    for col, level, top in ((COLS[3], 0.20, tick_tops[0]), (COLS[4], 0.38, tick_tops[1])):
        x_tick = top[0] - self.S[0]
        y_from = Y_TOP - 1.15
        path = VMobject()
        path.set_points_as_corners([self.at(col, y_from), self.at(col, level),
                                    self.at(x_tick, level), top])
        length = (y_from - level) + abs(col - x_tick) + (level - (Y_LINE + 0.2))
        guide = DashedVMobject(path, num_dashes=max(8, int(round(length / 0.16))),
                               dashed_ratio=0.55)
        guide.set_stroke(GRAY, width=1.5, opacity=0.4)
        a5_guides.add(guide)
    self.play(Create(a5_numberline), run_time=0.8)
    self.play(Create(a5_ticks), Create(a5_guides), run_time=0.8)
    self.until(20.0)

    # ------------------------------------------------------------ beat 6: the gap
    mid_x = (xpos(E_PI) + xpos(PI_E)) / 2
    a5_gap_arrow = DoubleArrow(self.at(xpos(PI_E), -0.6), self.at(xpos(E_PI), -0.6),
                               buff=0, color=GOLD, stroke_width=3, tip_length=0.15)
    assert abs(a5_gap_arrow.get_length() - K5 * GAP) < 1e-6
    a5_gap_formula = MathTex(r"e^{\pi}", r"-", r"\pi^{e}", r"\approx", f"{GAP:.4f}",
                             color=INK).scale(0.6)
    a5_gap_formula[0].set_color(BLUE)
    a5_gap_formula[2].set_color(BLUE)
    a5_gap_formula[4].set_color(GOLD)
    a5_gap_formula.move_to(self.at(mid_x, -0.15))
    self.zoom_to(self.at(mid_x, Y_LINE + 0.25), zoom=2.5, run_time=1.5,
                 added=[dim(a5_values, 0.0)])
    self.caption(f"Close is not a relation: the gap is ≈ {GAP:.2f}.", run_time=0.8,
                 added=[GrowFromCenter(a5_gap_arrow), Write(a5_gap_formula)])
    self.until(23.4)

    # ------------------------------------------------------------ beat 7: pull back
    self.caption("The proof needs arithmetic estimates for periods. From where?",
                 run_time=0.3)
    self.pull_back(run_time=1.4, added=[dim(a5_values, 1.0)])
    self.until(25.6)

    # ------------------------------------------------------------ beat 8: rest
    self.until(26.8)


# ----------------------------------------------------------------------
# Act 6: The Price of Sharing a Bit (33 s)
# ----------------------------------------------------------------------
def act_06(self):
    # ------------------------------------------------------------ mathematics
    J_VALUES = (1, 2)                       # j takes the values 1, 2: one bit
    BITS = math.log2(len(J_VALUES))
    UNIT_SEG = [(0.0, 0.0), (1.0, 0.0)]
    UNIT_TRI = [(0.0, 0.0), (1.0, 0.0), (0.5, math.sqrt(3) / 2)]

    def hull(points):
        pts = sorted(set(points))
        if len(pts) <= 2:
            return pts

        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

        lower, upper = [], []
        for p in pts:
            while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
                lower.pop()
            lower.append(p)
        for p in reversed(pts):
            while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
                upper.pop()
            upper.append(p)
        return lower[:-1] + upper[:-1]

    def half_perimeter(points):
        h = hull(points)
        if len(h) < 2:
            return 0.0
        total = sum(math.dist(h[i], h[(i + 1) % len(h)]) for i in range(len(h)))
        return total / 2.0          # two points: out and back, so half is the distance

    def cost(points, bits):
        return half_perimeter(points) * bits

    for i in range(3):
        assert abs(math.dist(UNIT_TRI[i], UNIT_TRI[(i + 1) % 3]) - 1.0) < 1e-12
    COST_SEG = cost(UNIT_SEG, BITS)
    COST_TRI = cost(UNIT_TRI, BITS)
    GAP = COST_TRI - COST_SEG
    N = 8            # tensor copies in the towers
    S = 2.4          # scene units per unit length (scale only)
    H = 0.4          # scene units of height per unit of cost (scale only)

    SEG_O = (-4.2, -0.4)
    TRI_O = (1.8, -0.4)

    def seg_pt(i, z=0.0):
        return self.at(SEG_O[0] + S * UNIT_SEG[i][0], SEG_O[1] + S * UNIT_SEG[i][1], z)

    def tri_pt(i, z=0.0):
        return self.at(TRI_O[0] + S * UNIT_TRI[i][0], TRI_O[1] + S * UNIT_TRI[i][1], z)

    def win(a, b):
        return squish_rate_func(smooth, max(0.0, a), min(1.0, b))

    def gold_subscripts(form, idx):
        for part in (form[0], form[2]):
            for k in idx:
                part[k].set_color(GOLD)

    # ------------------------------------------------------------ beat 1: headline
    head = Text("Sharing one bit has a price.", font_size=68, color=INK, weight=BOLD)
    if head.width > 12.6:
        head.scale_to_fit_width(12.6)
    self.fixed(head)
    self.play(Write(head), run_time=0.9)
    self.wait(1.4)
    self.play(FadeOut(head), run_time=0.7)
    self.until(5.0)

    # ------------------------------------------------------------ beat 2: the wire
    tag = Text("schematic of the cost function", font_size=22, color=GRAY)
    tag.to_corner(UL, buff=0.35)
    self.fixed(tag)

    seg_dots = VGroup()
    for i, name in enumerate(("x", "y")):
        seg_dots.add(Dot(seg_pt(i), radius=0.09, color=INK))
        seg_dots.add(MathTex(name, color=INK).scale(0.7).move_to(seg_pt(i) + DOWN * 0.45))
    form_seg = MathTex(r"x_1y_1", r"+", r"x_2y_2", color=INK, font_size=48)
    form_seg.move_to(self.at(-3.0, 1.4))
    gold_subscripts(form_seg, (1, 3))
    wire = Line(seg_pt(0), seg_pt(1), color=GOLD, stroke_width=4)
    mid = (seg_pt(0) + seg_pt(1)) / 2
    j_seg = MathTex("j", color=GOLD).scale(0.7).move_to(mid + UP * 0.5 + LEFT * 0.18)
    vals = [MathTex("=" + str(v), color=GOLD).scale(0.6) for v in J_VALUES]
    for v in vals:
        v.next_to(j_seg, RIGHT, buff=0.1)
    hull_seg = RoundedRectangle(width=S * math.dist(*UNIT_SEG) + 0.36, height=0.36,
                                corner_radius=0.18, stroke_color=OLIVE, stroke_width=2,
                                fill_opacity=0.0).move_to(mid)
    read_seg = MathTex(r"\text{cost} = ", str(Fraction(COST_SEG).limit_denominator(8)),
                       color=GOLD, font_size=48).move_to(self.at(-3.0, -1.6))

    self.caption("One shared bit between two points costs their distance: 1.", run_time=1.0,
                 added=[FadeIn(tag), FadeIn(seg_dots), Write(form_seg)])
    cur = vals[0].copy()
    self.play(Create(wire), FadeIn(j_seg), FadeIn(cur), run_time=0.8)
    for k in (1, 0, 1):
        nxt = vals[k].copy()
        self.play(FadeOut(cur), FadeIn(nxt), run_time=0.26)
        cur = nxt
    self.play(FadeIn(hull_seg, scale=1.4), run_time=0.6)
    self.play(FadeIn(read_seg), run_time=0.6)
    self.until(9.4)

    # ------------------------------------------------------------ beat 3: the triangle
    tri_xy = VGroup()
    for i, name in ((0, "x"), (1, "y")):
        tri_xy.add(Dot(tri_pt(i), radius=0.09, color=INK))
        tri_xy.add(MathTex(name, color=INK).scale(0.7).move_to(tri_pt(i) + DOWN * 0.45))
    tri_w = VGroup(Dot(tri_pt(2), radius=0.09, color=INK),
                   MathTex("w", color=INK).scale(0.7).move_to(tri_pt(2) + UP * 0.38))
    form_tri = MathTex(r"x_1w_1y_1", r"+", r"x_2w_2y_2", color=INK, font_size=48)
    form_tri.move_to(self.at(3.0, 2.7))
    gold_subscripts(form_tri, (1, 3, 5))
    hull_tri = DashedVMobject(
        Polygon(*[tri_pt(i) for i in range(3)], color=OLIVE, stroke_width=3),
        num_dashes=45, dashed_ratio=0.35)
    centroid = sum(tri_pt(i) for i in range(3)) / 3
    j_tri = MathTex("j", color=GOLD).scale(0.7).move_to(centroid)
    frac = Fraction(round(2 * COST_TRI), 2)
    read_tri = MathTex(r"\text{cost} = ",
                       r"\tfrac{" + str(frac.numerator) + "}{" + str(frac.denominator) + "}",
                       color=GOLD, font_size=48).move_to(self.at(3.0, -1.6))

    self.play(FadeIn(tri_xy), run_time=0.6)
    self.caption("Shared by three corners: half the perimeter, " + str(frac) + ".",
                 run_time=0.9, added=[FadeIn(tri_w), Write(form_tri)])
    self.play(Create(hull_tri), FadeIn(j_tri), run_time=0.9)
    self.play(FadeIn(read_tri), run_time=0.6)
    self.until(13.4)

    # ------------------------------------------------------------ beat 4: zoom on 3/2
    seg_side = [seg_dots, form_seg, wire, j_seg, cur, hull_seg, read_seg]
    read_glow = read_tri.copy().set_fill(opacity=0).set_stroke(GOLD, width=8, opacity=0.3)
    self.cam(center=self.at(3.0, -1.0), phi=0, theta=-90, zoom=2.0, run_time=1.2,
             added=[dim(m, 0.3) for m in seg_side] + [FadeIn(read_glow)])
    self.until(15.8)

    # ------------------------------------------------------------ beat 5: pull back
    self.pull_back(run_time=1.4,
                   added=[dim(m, 1.0) for m in seg_side] + [FadeOut(read_glow)])
    self.until(17.2)

    # ------------------------------------------------------------ beat 6: the towers
    n_tracker = ValueTracker(0.0)

    def shown_n():
        return max(1, min(N, math.ceil(n_tracker.get_value() - 1e-6)))

    legend = [r"n\cdot 1", r"\quad\text{vs}\quad", r"\tfrac{3n}{2}", r":\quad\text{gap}",
              r"\tfrac{n}{2}"]
    leg = [MathTex(s, color=INK) for s in legend]
    leg[0].set_color(GOLD)
    leg[2].set_color(OLIVE)
    leg[4].set_color(GOLD)
    eqs = [MathTex("=", color=c) for c in (GOLD, OLIVE, GOLD)]
    texts = [
        [str(int(round(n * COST_SEG))) for n in range(1, N + 1)],
        ["%.1f" % (n * COST_TRI) for n in range(1, N + 1)],
        ["%.1f" % (n * GAP) for n in range(1, N + 1)],
    ]
    slots = [VGroup(*[MathTex(t, color=c) for t in row])
             for row, c in zip(texts, (GOLD, OLIVE, GOLD))]
    widest = [max(slot, key=lambda m: m.width) for slot in slots]
    word = Text("schematic", font_size=30, color=GRAY)
    row = [word, leg[0], eqs[0], widest[0], leg[1], leg[2], eqs[1], widest[1],
           leg[3], leg[4], eqs[2], widest[2]]
    buffs = [0.55, 0.15, 0.15, 0.5, 0.5, 0.15, 0.15, 0.3, 0.2, 0.15, 0.15]
    for k in range(1, len(row)):
        row[k].next_to(row[k - 1], RIGHT, buff=buffs[k - 1])
        row[k].set_y(row[0].get_y())
    for slot, wide in zip(slots, widest):
        base = wide.get_bottom()[1]
        for m in slot:
            if m is not wide:
                m.move_to(wide.get_left(), aligned_edge=LEFT)
                m.shift(UP * (base - m.get_bottom()[1]))
    numbers = VGroup(*slots)

    def show_numbers(group):
        n = shown_n()
        for slot in group:
            for k, m in enumerate(slot):
                m.set_opacity(1.0 if k + 1 == n else 0.0)

    counters = VGroup(word, *leg, *eqs, numbers)
    counters.scale(0.75)
    counters.move_to(ORIGIN)
    show_numbers(numbers)

    seg_layers, tri_layers, edges = [], [], []
    for n in range(1, N + 1):
        zs, zt = n * H * COST_SEG, n * H * COST_TRI
        layer = VGroup(Line(seg_pt(0, zs), seg_pt(1, zs), color=GOLD, stroke_width=4),
                       Dot(seg_pt(0, zs), radius=0.06, color=GOLD),
                       Dot(seg_pt(1, zs), radius=0.06, color=GOLD))
        layer.set_opacity(0.8)
        seg_layers.append(layer)
        corners = [tri_pt(i, zt) for i in range(3)]
        plate = Polygon(*corners, stroke_width=0, fill_color=OLIVE, fill_opacity=0.18)
        rim = DashedVMobject(Polygon(*corners, color=OLIVE, stroke_width=2.5),
                             num_dashes=15, dashed_ratio=0.45)
        dots = VGroup(*[Dot(c, radius=0.06, color=GOLD) for c in corners])
        tri_layers.append(VGroup(plate, rim, dots))
        zs0, zt0 = (n - 1) * H * COST_SEG, (n - 1) * H * COST_TRI
        posts = VGroup(*[Line(seg_pt(i, zs0), seg_pt(i, zs)) for i in range(2)],
                       *[Line(tri_pt(i, zt0), tri_pt(i, zt)) for i in range(3)])
        posts.set_stroke(GRAY, width=1.5, opacity=0.6)
        edges.append(posts)

    def rise(first, last):
        count = last - first
        out = []
        for k in range(first, last):
            a = (k - first) / count
            b = (k - first + 1.25) / count
            zs, zt = (k + 1) * H * COST_SEG, (k + 1) * H * COST_TRI
            out.append(FadeIn(seg_layers[k], shift=OUT * zs, rate_func=win(a, b)))
            out.append(FadeIn(tri_layers[k], shift=OUT * zt, rate_func=win(a, b)))
            out.append(FadeIn(edges[k], rate_func=win(a + 0.4 / count, b)))
        out.append(n_tracker.animate(rate_func=linear).set_value(float(last)))
        return out

    self.caption("The gap grows by 1/2 with each additional tensor copy."
                 if Fraction(GAP).limit_denominator(8) == Fraction(1, 2) else
                 "The gap grows with each additional tensor copy.",
                 run_time=0.3,
                 added=[FadeOut(m) for m in (tag, form_seg, form_tri, j_seg, cur, j_tri,
                                             read_seg, read_tri)])
    self.card(counters, run_time=0.3)
    numbers.add_updater(show_numbers)
    SPLIT = 5
    self.cam(center=self.at(0, 0, 2.2), phi=65, theta=-60, zoom=0.8, run_time=2.6,
             added=rise(0, SPLIT))
    self.orbit(rate=-0.1)
    self.play(*rise(SPLIT, N), run_time=1.8)
    self.until(23.2)

    # ------------------------------------------------------------ beat 7: the gap
    numbers.clear_updaters()
    z_lo, z_hi = N * H * COST_SEG, N * H * COST_TRI
    bar = Line(self.at(0, -0.4, z_lo), self.at(0, -0.4, z_hi), color=GOLD, stroke_width=7)
    bar_glow = bar.copy().set_stroke(GOLD, width=16, opacity=0.25)
    leaders = VGroup(
        DashedLine(seg_pt(1, z_lo), self.at(0, -0.4, z_lo), dash_length=0.12),
        DashedLine(tri_pt(0, z_hi), self.at(0, -0.4, z_hi), dash_length=0.12))
    leaders.set_stroke(GRAY, width=2, opacity=0.9)
    self.play(Create(leaders), Create(bar_glow), Create(bar), run_time=1.0)
    self.caption("Schematic of the cost, not of the proof.", run_time=0.4)
    bound = MathTex(r"\text{at least }", r"3n/2", r"-", r"o(n)",
                    r"\text{ bits of wire capacity in some summand}", color=INK).scale(0.8)
    bound[1].set_color(OLIVE)
    bound[3].set_color(GRAY)
    self.card(bound, run_time=0.6)
    self.until(27.4)

    # ------------------------------------------------------------ beat 8: return, broken arc
    self.caption("The film does not show how this yields period estimates.", run_time=0.3)
    self.card(None, run_time=0.3, added=[FadeOut(bar), FadeOut(bar_glow), FadeOut(leaders)])

    spiral = ParametricFunction(
        lambda t: (0.1 + 0.35 * t / (2 * math.tau)) * np.array([math.cos(t), math.sin(t), 0.0]),
        t_range=[0, 2 * math.tau, 0.1], color=BLUE, stroke_width=3)
    spiral.move_to(np.array([-4.2, 0.6, 0.0]))
    side = 0.9
    ghost_tri = Polygon(*[np.array([side * p[0], side * p[1], 0.0]) for p in UNIT_TRI],
                        color=OLIVE, stroke_width=3, fill_opacity=0.0)
    ghost_tri.move_to(np.array([4.2, 0.6, 0.0]))
    ghosts = self.fixed(VGroup(spiral, ghost_tri))

    P_L, P_R = np.array([-3.6, 0.8, 0.0]), np.array([3.6, 0.8, 0.0])
    ANG = PI / 3
    BREAK_X = 1.0
    radius = (P_R[0] - P_L[0]) / 2 / math.sin(ANG / 2)
    stop = (ANG / 2 - math.asin(BREAK_X / radius)) / ANG   # arc fraction where |x| = BREAK_X
    pieces = VGroup()
    for full in (ArcBetweenPoints(P_L, P_R, angle=-ANG), ArcBetweenPoints(P_R, P_L, angle=ANG)):
        part = VMobject().pointwise_become_partial(full, 0.0, stop)
        part.set_stroke(GRAY, width=3)
        pieces.add(DashedVMobject(part, num_dashes=10, dashed_ratio=0.55))
    assert pieces[0].get_right()[0] < 0 < pieces[1].get_left()[0]     # the arc does not close
    self.fixed(pieces)
    break_words = Text("arithmetic estimates for periods: not shown", font_size=24, color=GRAY)
    break_plate = Rectangle(width=break_words.width + 0.3, height=break_words.height + 0.24,
                            stroke_width=0, fill_color=BG, fill_opacity=0.8)
    break_tag = VGroup(break_plate, break_words).move_to(np.array([0.0, 0.55, 0.0]))
    self.fixed(break_tag)

    floor = [seg_dots, wire, hull_seg, tri_xy, tri_w, hull_tri]
    towers = seg_layers + tri_layers + edges
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=2.0,
             added=[dim(m, 0.25) for m in floor] + [dim(m, 0.15) for m in towers]
             + [FadeIn(ghosts, rate_func=win(0.6, 1.0))])
    self.play(Create(pieces[0]), Create(pieces[1]), FadeIn(break_tag), run_time=0.6)
    self.until(31.0)

    # ------------------------------------------------------------ beat 9: rest
    self.until(31.7)


# ----------------------------------------------------------------------
# Act 7: What the Repository States (24 s)
# ----------------------------------------------------------------------
# The Lean statement, character for character (lean/ComparatorChallenges/Schanuel.lean).
a07_LEAN = (
    "theorem schanuel (n : ℕ) (z : Fin n → ℂ) (h : LinearIndependent ℚ z) :",
    "    n ≤ Algebra.trdeg ℚ (adjoin ℚ (Set.range z ∪ Set.range (cexp ∘ z))) := by",
    "  sorry",
)
# String constants copied from the source: the 12th is the repository entry,
# the 11th is on the preprints.
a07_PROVENANCE = ("openai/math · family 382 · added December 12, 2026 "
                  "· preprints dated December 11, 2026")
a07_PLATE_FILL = "#1a1a18"


def act_07(self):
    cw = 12.4 / max(len(t) for t in a07_LEAN)
    left = -6.3
    ys = (1.5, 0.7, -0.1)

    def make_row(text, y):
        # The union sign is not in the kit's glyph table: set it with LaTeX.
        row = lean_line(text.replace("∪", " "), cw=cw, color=INK)
        at = text.find("∪")
        if at >= 0:
            cup = MathTex(r"\cup", color=INK)
            cup.scale_to_fit_height(0.95 * cw)
            cup.move_to(np.array([(at + 0.5) * cw, -0.02 * cw, 0.0]))
            row.cells[at] = cup
            row.add(cup)
        row.shift(self.at(left, y))
        return row

    def cols(row, text, sub, nth=0, inner=None):
        """Glyphs of the nth occurrence of ``sub`` (or of ``inner`` inside it)."""
        at = -1
        for _ in range(nth + 1):
            at = text.find(sub, at + 1)
        assert at >= 0, sub
        if inner is not None:
            at += sub.find(inner)
            sub = inner
        # Look the glyphs up by their place on the monospace grid.
        x0 = self.at(left, 0)[0] + at * cw
        x1 = x0 + len(sub) * cw
        found = VGroup(*[g for g in row.submobjects if x0 <= g.get_center()[0] <= x1])
        assert len(found) > 0, sub
        return found

    t1, t2, t3 = a07_LEAN
    row1, row2, row3 = (make_row(t, y) for t, y in zip(a07_LEAN, ys))

    # Colour by role: arguments coral, exponentials blue, verdict gold, structure olive.
    cols(row1, t1, "(z :", inner="z").set_color(CORAL)
    cols(row1, t1, "LinearIndependent ℚ").set_color(OLIVE)
    cols(row1, t1, " z)", inner="z").set_color(CORAL)
    focus = cols(row2, t2, "n ≤ Algebra.trdeg")
    cols(row2, t2, "n ≤", inner="n").set_color(OLIVE)
    cols(row2, t2, "≤").set_color(GOLD)
    cols(row2, t2, "Algebra.trdeg ℚ").set_color(OLIVE)
    cols(row2, t2, "Set.range z", inner="z").set_color(CORAL)
    cols(row2, t2, "cexp ∘ z").set_color(BLUE)
    row3.set_color(GRAY)
    # The LaTeX symbols are thinner than the monospace letters: give them weight.
    for row in (row1, row2):
        for g in row.submobjects:
            if isinstance(g, MathTex):
                g.set_stroke(g.get_color(), width=1.0)

    focus_ids = {id(g) for g in focus}
    rest2 = VGroup(*[g for g in row2.submobjects if id(g) not in focus_ids])
    line1 = row1
    line2a, line2b = focus, rest2          # top-level groups; row2 itself is never added

    underline = Line(row3.get_corner(DL) + DOWN * 0.1, row3.get_corner(DR) + DOWN * 0.1,
                     color=GOLD, stroke_width=1.5)
    line3 = VGroup(row3, underline)

    plate = RoundedRectangle(width=13.4, height=3.0, corner_radius=0.15,
                             fill_color=a07_PLATE_FILL, fill_opacity=1.0,
                             stroke_color=GRAY, stroke_width=1)
    plate.move_to(self.at(0, 0.7))

    # ---------------------------------------------------------------- beat 1
    self.headline("What the repository states.", hold=1.6, size=68, fade=0.7)
    self.until(4.8)

    # ---------------------------------------------------------------- beat 2
    self.play(FadeIn(plate), run_time=0.5)
    self.caption("The formal statement, from ComparatorChallenges/Schanuel.lean.",
                 run_time=0.65, added=[FadeIn(line1)])
    self.play(FadeIn(line2a), FadeIn(line2b), run_time=0.6)
    self.play(FadeIn(line3), run_time=0.65)
    self.until(8.2)

    # ---------------------------------------------------------------- beat 3
    self.caption("The same inequality: n independent inputs, degree at least n.")
    self.zoom_to(focus, zoom=2.2, run_time=1.2,
                 added=[dim(line1, 0.3), dim(line2b, 0.3), dim(line3, 0.3)])
    self.until(11.0)

    # ---------------------------------------------------------------- beat 4
    self.pull_back(run_time=1.2,
                   added=[dim(line1, 1.0), dim(line2b, 1.0), dim(line3, 1.0)])
    self.until(12.2)

    # ---------------------------------------------------------------- beat 5
    self.caption("A statement file: the proof body here is sorry.")
    self.zoom_to(row3, zoom=2.5, run_time=1.2,
                 added=[dim(line1, 0.3), dim(line2a, 0.3), dim(line2b, 0.3)])
    self.until(15.0)

    # ---------------------------------------------------------------- beat 6
    self.caption("The repository's scope note says Lean proves it; not shown here.")
    self.pull_back(run_time=1.2,
                   added=[dim(line1, 1.0), dim(line2a, 1.0), dim(line2b, 1.0)])
    self.until(17.6)

    # ---------------------------------------------------------------- beat 7
    provenance = Text(a07_PROVENANCE, font_size=26, color=GRAY)
    if provenance.width > 12.5:
        provenance.scale_to_fit_width(12.5)
    provenance.move_to(self.at(0, -1.6))

    # The number that is a path: u = exp(s z), three quarters of a turn (as in Act 4).
    z_glyph = MathTex("z", color=CORAL).scale(0.9)
    z_glyph.move_to(np.array([row3.get_right()[0] + 0.8 + z_glyph.width / 2,
                              row3.get_center()[1], 0.0]))
    z_turn = complex(0.3, 0.75 * math.tau)

    def u_path(s):
        u = np.exp(s * z_turn)
        return np.array([u.real, u.imag, 0.0])

    spiral = ParametricFunction(u_path, t_range=[0, 1, 0.02], color=CORAL, stroke_width=2)
    spiral.scale_to_fit_width(0.18)
    spiral.next_to(z_glyph, UP, buff=0.14)   # closer than 0.3: keeps clear of line 2
    final_z = VGroup(z_glyph, spiral)

    self.play(dim(line1, 0.55), dim(line2a, 0.55), dim(line2b, 0.55), run_time=0.6)
    self.caption("This film shows the statement and one idea. It does not check the proof.",
                 run_time=1.0, added=[FadeIn(provenance)])
    self.play(FadeIn(final_z), run_time=0.6)
    self.until(21.6)

    # ---------------------------------------------------------------- beat 8
    self.until(22.7)


class NumberIsAPathSchanuelJourney(MythosKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06, 7: act_07}
