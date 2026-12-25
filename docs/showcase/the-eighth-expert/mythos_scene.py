"""SubstrateTheEighthExpertJourney: a Mythos film in 8 acts, 240 s.

Prompt: Substrate — The geometry of expert routing. Create a new, ambitious, immersive mathematical 3D Manim

Written act by act by the Mythos chain (mythos.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'SubstrateTheEighthExpertJourney', 'palette': {'background': '#0c0c0b', 'text': '#faf9f5', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'One passage contains thousands of choices.', 'seconds': 26.0}, {'n': 2, 'title': 'Six places go to the highest scores.', 'seconds': 30.0}, {'n': 3, 'title': 'Two recorded inputs surround a crossing.', 'seconds': 32.0}, {'n': 4, 'title': 'Every selected expert faces competition.', 'seconds': 36.0}, {'n': 5, 'title': 'A larger gap can close sooner.', 'seconds': 38.0}, {'n': 6, 'title': 'Shorter distances tend to reveal more changes.', 'seconds': 30.0}, {'n': 7, 'title': 'Direction brings the choices into focus.', 'seconds': 24.0}, {'n': 8, 'title': 'Changing the executable changes the choices.', 'seconds': 24.0}]}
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


# ----------------------------------------------------------------------
# Act 1: One passage contains thousands of choices. (26 s)
# ----------------------------------------------------------------------
def act_01(self):
    # Grid A, one measured layer per row, positions increasing left to right.
    rows = """
000000000000000001010000001000000000000010000000010000000000000001001001100000000000000000000000000000000000000000000000000
000000000000010000100000000000000001000000000100000000000000000000000000100000000000000000000000000000000000000000000000001
000100000000010100001000000010000000000000000000000100000000000011000000000000000000010100000000001000010000010100000010000
010010000000000000000000101010000001000010000000000100000000000001000000000000000000000100001000000000000000010000000010000
001010000000010000110000001001000001000000000000000100000000010101000000000000010000100000000000000000000000000000000000000
000010000000010000100010100011000010001010001000000000000010000001000000101000011000011000011001000100000000000000000000000
100010010000011100000000001000010001001000000000000000000000000011000001000000000000000110000000000000000000000000000000000
000100000000110000000001101000001000000100000000000000001000000010000000000000000000011000000000000000000000000000000001000
000100000010000100010000100000000000000000000000000100111000000000000000000000000000100010100000000000000000000000000001001
000000000000000000100000101100000100101010000000000000110000000000000000001000000000000000001001000100000000000000010000000
000000000100000100000011201000010100000010000000000000010000000010000000000000000000000010000000000000000000000000000000000
000000000001000111100010110000000100100100000000100000001000000001001100000000000100100000100000000000000000100000010001000
001000001011000110200111110000000110000000000000100000101000110000000100201000100110001000010001000010011000101000000000000
000100000010010111100001110001101000000000000000000000101000001000000100001110001000010000001101000000000000101000000000001
000000001010011001100012011000011010100000000000100000101000100001000000001000000000010000011001010000110100010000000010000
000000001000000102100111111010101010000010000000000101211001100001000100001100000000010000001100000000010100100000000010001
000000000001100001000011000010110000100000000000000000101000100010100110001000100000001000000001000010000000001000000000000
000100000010011010100000111110100011100000000000010000010000000110010010101100001000000100011000000000010000000000000001001
000000000100000100100100001000000010111000010001100100111000100001000010100000100000000000000000000000000000000000010000000
000000000000001100100000011001000000000000000000111000111000010100000001002100000010000000000010000000020000010001010000000
000100000010001100101010101010101001100001000000000000112000001000100011010000100000120010000010101000031010011011010001000
000000000000101000100010110010000100010010000000000000000000000001000010100001000000000000001010000001010100010010000000000
000000100000000100201010100000100001100010000000000000111000000000000000010200100000111001001010000100010000000011000000100
000011001001000001101010001101000000000000000000100001000000000101000000010010101000100000000011001001011100010101010000010
000100001110000211310011102000100100000010000000001001111000010001001001000000001000000000001022001101030000000000000000010
000100000100001110200121002011110011200000110000100001213101000101000001001011000000000001000000011110020000000010001000000
000000000010011110210000001011100001101011110000100001100101000000001000100100000000010100000000001000110001000000010001000
000000000000112100200020002001110001010001000000110001101001000100211010001011111001000100000010011001010111001001011000000
000000000110100000110100011110100100100000000000000000010000000100100110101101110000011001000000000011021100010000100000100
000010001000000201000010001111021010000001000001201001201010000102100110100010001001000100000001000001040010000100001000101
000000000010010000110112011100100000010010000100100000101001000101000121001010000010100000000000001010020100000000001000001
000100000110011000100111001000011111021000000001001000101100000111001100000000100010000110001000111000040110000011110000001
000100000010112100100100100000000000000001000100100000000001000100001011111010010000010012000000101000010000000000000000010
000000000000012111010101200100100011000001001000111000101000001000001100011101111001000101000010000100030001100000100000102
001000000030113200100012000112100100100001000010100010101000100001000010201211110001000000011100100010030211000000110000000
000100000110022111210002120110100010101011010001100000100000100101001010100210000010000000100200100111020011010000000000011
000000000030100210100010011010000000000011001110201010001001000010100001110120100000010012011000001110010010001000000000001
000101000111101000010012010010000000100011000000100001100001000001101120000101000010010112011001000000011010000111000000101
100001001111111201100120201100010000000010000100201000100111001020001011120110100010000011000000000010001110000000000000000
000010000110201200000010110100100000011001011110001010100000001110200110112112001010000001010000010010000010000010000000100
""".split()
    r = np.array([list(row) for row in rows], dtype=int)
    layers, positions = r.shape
    first, prompt, k, experts = 3, 92, 6, 256
    last = first + layers - 1
    p, ell = 16, 16
    decisions = r.size
    slots, swaps = k * decisions, int(r.sum())
    kept = slots - swaps
    percent = 100 * kept / slots
    changed, singles = np.count_nonzero(r), np.count_nonzero(r == 1)
    assert r.shape == (40, 123)
    assert swaps == 1238
    assert kept == 28282
    assert changed == 1139
    assert singles == 1053
    assert r[ell - first, p - 1] == 1

    at = self.at
    dx, dy = 10 / (positions - 1), 5.8 / (layers - 1)
    w, d, step = .88 * dx, .82 * dy, .38

    def P(i, j, z=0):
        return at(
            dx * (i - (positions + 1) / 2),
            dy * (j - (first + last) / 2),
            z,
        )

    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def lit(color, normal):
        factor = .28 + .72 * max(
            0, np.dot(normal / np.linalg.norm(normal), light)
        )
        rgb = ManimColor(color).to_rgb()
        return ManimColor((rgb**2.2 * factor)**(1 / 2.2))

    # Each batch is a Cairo path with disjoint closed polygon subpaths.
    class Quads(VMobject):
        def gen_subpaths_from_points_2d(self, points):
            # Four straight cubic segments per face, no continuity search.
            return points.reshape(-1, 16, 3).tolist()

    def batch(vertices, color, normal=OUT, opacity=1):
        a = np.asarray(vertices).reshape(-1, 4, 3)
        b = np.roll(a, -1, axis=1)
        path = Quads(
            stroke_width=0,
            fill_color=lit(color, normal),
            fill_opacity=opacity,
        )
        path.set_points(
            np.stack(
                [a, (2 * a + b) / 3, (a + 2 * b) / 3, b],
                axis=2,
            ).reshape(-1, 3)
        )
        return path

    def corners(centers, width=w, depth=d):
        return np.array(centers).reshape(-1, 1, 3) + np.array([
            [-width, -depth, 0],
            [width, -depth, 0],
            [width, depth, 0],
            [-width, depth, 0],
        ]) / 2

    def wall(bottom, top, side, color):
        a, b = side, (side + 1) % 4
        return batch(
            np.stack(
                [bottom[:, a], bottom[:, b], top[:, b], top[:, a]],
                axis=1,
            ),
            color,
            [DOWN, RIGHT, UP, LEFT][side],
        )

    def tint(base, amount):
        return interpolate_color(
            ManimColor(BG), ManimColor(base), amount
        )

    # Recessed bed and beveled perimeter.
    # The camera remains on the negative-y side throughout the oblique views.
    span, depth = positions * dx, layers * dy
    foot = corners(at(0, 0, -.45), span + .42, depth + .42)
    lip = corners(at(0, 0, -.09), span + .42, depth + .42)
    edge = corners(at(), span + .24, depth + .24)
    stage = VGroup(batch(edge, tint(OLIVE, .16)))

    for side in (2, 3, 1, 0):
        stage.add(
            wall(foot, lip, side, tint(OLIVE, .32)),
            wall(lip, edge, side, tint(GRAY, .49)),
        )

    teeth = corners(
        [P(i, first - 1.5, -.43) for i in range(1, positions + 1)],
        w,
        dy,
    )
    ends = teeth + .39 * OUT
    stage.add(
        wall(teeth, ends, 0, tint(OLIVE, .64)),
        batch(ends, tint(OLIVE, .8)),
    )

    for sign in (-1, 1):
        feet = corners(
            [
                P(.5 if sign < 0 else positions + .5, j, -.42)
                + sign * .16 * RIGHT
                for j in range(first, last + 1)
            ],
            .31,
            d,
        )
        caps = feet + (.42 + d) * OUT
        stage.add(
            wall(feet, caps, 0, OLIVE),
            wall(feet, caps, 3 if sign < 0 else 1, OLIVE),
            batch(caps, tint(OLIVE, .87)),
        )

    bed, towers, rims, glints = VGroup(), [], [], []

    # Draw far rows first. Every positive cell has its own measured roof.
    for j in range(last, first - 1, -1):
        row = r[j - first]

        # Merge identical neighbors, then cut back the position seams.
        starts = np.r_[0, np.flatnonzero(np.diff(row)) + 1]
        stops = np.r_[starts[1:], positions]
        base = np.concatenate([
            corners(
                P((a + b + 1) / 2, j, -.32),
                w + (b - a - 1) * dx,
            )
            for a, b in zip(starts, stops)
        ])
        top = base + (.32 * (k - row[starts]) / k)[:, None, None] * OUT
        bed.add(
            wall(base, top, 0, tint(OLIVE, .37)),
            batch(top, tint(OLIVE, .72)),
        )

        ids = np.flatnonzero(row)
        bottom = corners([P(i + 1, j) for i in ids])
        roof = bottom + step * row[ids, None, None] * OUT

        # Darker side material keeps the tops distinct in dense clusters.
        sides = VGroup(
            wall(bottom, roof, 1, tint(CORAL, .42)),
            wall(bottom, roof, 3, tint(CORAL, .76)),
            wall(bottom, roof, 0, tint(CORAL, .54)),
        )

        # Segment the actual multiplicities at integer replacement heights.
        if row.max() > 1:
            cuts = np.concatenate([
                bottom[row[ids] > n] + n * step * OUT
                for n in range(1, int(row.max()))
            ])
            for face in (0, 3):
                sides.add(
                    wall(
                        cuts - .017 * OUT,
                        cuts,
                        face,
                        tint(CORAL, .17),
                    )
                )

        sides.add(batch(roof, CORAL))
        sides.set_z_index(10 + 2 * (last - j)).save_state()

        # The geometry is present from the opening.
        # Its full coral illumination arrives in beat six.
        for part in sides:
            strength = .68 if part is sides[-1] else .42
            part.set_fill(
                interpolate_color(
                    ManimColor(BG), part.get_fill_color(), strength
                )
            )

        towers.append(sides)

        rim = batch(roof, CORAL, opacity=0).set_stroke(GOLD, .95, .96)
        rims.append(rim.set_z_index(11 + 2 * (last - j)))

        glints.append(
            batch(roof[row[ids] == 1], INK)
            .set_z_index(11 + 2 * (last - j))
        )

    seam = Line(
        P(prompt + .5, first - .5),
        P(prompt + .5, last + .5),
        color=GOLD,
        stroke_width=2,
    )
    rail = Line(
        P(.5, first - .8),
        P(positions + .5, first - .8),
        color=GOLD,
        stroke_width=2,
    )
    cuts = batch(
        corners(
            [
                P(i + .5, (last + first) / 2)
                for i in range(1, positions)
            ],
            dx - w,
            depth,
        ),
        BG,
    )

    self.add(stage, bed, cuts, seam, glow(rail, GOLD), rail, *towers)

    def fixed_plate(words, y, limit, pad=.17):
        words.scale(min(
            1,
            (limit - 2 * pad) / words.width,
            .91 / words.height if y else 1,
        ))
        words.move_to(y * UP)

        plate = SurroundingRectangle(
            words,
            buff=pad,
            corner_radius=.07,
            stroke_width=.85 if y > 0 else 0,
            stroke_color=GRAY,
            stroke_opacity=.6,
            fill_color=BG,
            fill_opacity=1 if y > 0 else .90,
        )
        return self.fixed(VGroup(plate, words).set_z_index(200))

    def texnum(n):
        return f"{n:,}".replace(",", "{,}")

    def formula(parts, colors):
        m = MathTex(*parts, font_size=48, color=INK)

        # Preserve logical indices while excluding empty spacing objects
        # from the fixed plate's bounding box.
        visible = [part for part in m if part.width > 0]
        indices = [
            i for i, s in enumerate(parts) if s != r"\qquad"
        ]
        for i, part in zip(indices, visible):
            part.set_color(colors.get(i, INK))

        return VGroup(*visible)

    pop = formula(
        [
            f"({prompt}+{positions-prompt})",
            r"\times",
            str(layers),
            "=",
            texnum(decisions),
        ],
        {0: CORAL, 2: OLIVE, 4: GOLD},
    )

    account = formula(
        [
            rf"{k}\times{texnum(decisions)}",
            "-",
            texnum(swaps),
            "=",
            texnum(kept),
        ],
        {0: OLIVE, 2: CORAL, 4: OLIVE},
    )

    ratios = formula(
        [
            rf"\frac{{{texnum(kept)}}}{{{texnum(slots)}}}",
            r"\approx",
            rf"{percent:.2f}\%",
            r"\qquad",
            rf"\frac{{{texnum(changed)}}}{{{texnum(decisions)}}}",
            r"\;\text{sets changed}",
        ],
        {0: OLIVE, 2: OLIVE, 4: CORAL},
    )

    title = Text(
        "Substrate — The Eighth Expert",
        font_size=42,
        color=INK,
        t2c={"—": GOLD},
    )
    extent = Text(
        f"Positions 1–{positions} · Learned layers {first}–{last}",
        font_size=34,
        color=INK,
    )
    example = Text(
        f"Prompt position {p} · Layer {ell}",
        font_size=34,
        color=INK,
    )

    # Round cumulative endpoints so half-frames do not accumulate.
    fps = config.frame_rate

    def remaining(end):
        return max(
            1, round(end * fps) - round(self.now() * fps)
        ) / fps

    def sweep(tiles, lag=.12):
        return LaggedStart(
            *(
                FadeIn(
                    tile,
                    rate_func=there_and_back,
                    remover=True,
                )
                for tile in tiles
            ),
            lag_ratio=lag,
        )

    def flash(term, color, start, end):
        halo = self.fixed(
            glow(
                term,
                color,
                ((3, .35), (7, .19), (12, .08)),
            ).set_z_index(201)
        )
        return FadeIn(
            halo,
            remover=True,
            rate_func=squish_rate_func(there_and_back, start, end),
        )

    upper = lower = None

    def beat(end, hold, phi, theta, center, body, caption,
             *actions, rate=.05):
        nonlocal upper, lower

        out = squish_rate_func(smooth, 0, .075)
        enter = squish_rate_func(smooth, .075, .19)
        anims = list(actions)

        if body is not None:
            if upper is not None:
                anims.append(FadeOut(upper, rate_func=out))
            upper = fixed_plate(body, 3.15, 11.5)
            anims.append(FadeIn(upper, rate_func=enter))

        if lower is not None:
            anims.append(FadeOut(lower, rate_func=out))

        lower = fixed_plate(
            Text(caption, slant=ITALIC, font_size=30, color=INK),
            -3.30,
            13.3,
            .15,
        )
        anims.append(FadeIn(lower, rate_func=enter))

        move = remaining(end - hold)
        pause = remaining(end) - move

        self.cam(
            at(*center),
            phi,
            theta - rate * pause / DEGREES,
            1,
            run_time=move,
            added=anims,
        )
        self.orbit(rate)
        self.wait(round(pause * fps) / fps)
        self.stop_orbit()
        self.until(end)

    # Beat 1. Descend through the opening headline.
    headline = fixed_plate(
        Text(
            "One passage contains\nthousands of choices.",
            font_size=72,
            weight=BOLD,
            color=INK,
            line_spacing=.85,
        ),
        0,
        13.3,
        .27,
    )

    self.cam(
        at(0, -.8, .65),
        62,
        -99,
        1,
        run_time=remaining(2.5),
        added=[FadeIn(headline)],
    )
    self.orbit(-.05)
    self.wait(remaining(3.7))
    self.stop_orbit()
    self.cam(
        at(0, -.8, .65),
        62,
        -105,
        1,
        run_time=remaining(4.2),
        added=[FadeOut(headline)],
    )
    self.until(4.2)

    # Beat 2. Establish the frozen inference experiment.
    beat(
        6.8, .7, 65, -113, (-1.1, -.45, .7),
        title,
        "INTELLECT-4 makes these choices during inference with frozen weights.",
        ShowPassingFlash(
            rail.copy().set_stroke(INK, 5),
            time_width=.24,
        ),
        rate=-.055,
    )

    # Beat 3. Count the prompt and continuation separately.
    strips = []
    for a, b in ((1, prompt + 1), (prompt + 1, positions + 1)):
        for i in range(a, b, 5):
            count = min(5, b - i)
            cells = [
                P(i + (count - 1) / 2, y)
                for y in range(first, last + 1)
            ]
            strips.append(
                batch(
                    corners(cells, w + (count - 1) * dx),
                    GOLD,
                    opacity=.65,
                )
            )

    beat(
        9.6, .7, 54, -123, (-.5, 0, .5),
        pop,
        f"Each of {positions} token positions passes through forty learned routing layers.",
        sweep(strips, .28),
        rate=-.05,
    )

    # Beat 4. Trace the measured position and learned layer.
    tracks = [
        Line(P(p, first), P(p, last)),
        Line(P(1, ell), P(positions, ell)),
    ]

    beat(
        12, .6, 68, -132, (1.25, .45, .6),
        extent,
        "We exclude three token-ID layers and the always-active shared expert.",
        LaggedStart(
            *(
                ShowPassingFlash(
                    line.set_stroke(GOLD, 5).set_z_index(93),
                    time_width=.45,
                )
                for line in tracks
            ),
            lag_ratio=.85,
        ),
        rate=-.065,
    )

    # Beat 5. Enlarged membership counter.
    # The six wedges have no ID or rank labels.
    origin = P(p, ell, 1.15)
    anchor = P(p, ell, step)
    stem = Line(
        anchor,
        origin,
        color=GOLD,
        stroke_width=2,
    ).set_z_index(95)

    def wedge(i, color):
        a = i * TAU / k
        angles = np.linspace(
            a - PI / k + .045,
            a + PI / k - .045,
            7,
        )
        unit = np.array([
            [np.cos(t), np.sin(t), 0] for t in angles
        ])

        low = origin + .92 * unit - .18 * OUT
        high = origin + .92 * unit - .035 * OUT
        inset = origin + .885 * unit
        group = VGroup()

        for j in range(len(unit) - 1):
            n = unit[j] + unit[j + 1]

            if n[1] < 0:
                group.add(
                    batch(
                        [low[j], low[j + 1], high[j + 1], high[j]],
                        tint(color, .52),
                        n,
                    )
                )

            group.add(
                batch(
                    [high[j], high[j + 1], inset[j + 1], inset[j]],
                    color,
                    n + 2 * OUT,
                )
            )

        group.add(
            Polygon(
                origin + .12 * unit[0],
                *inset,
                origin + .12 * unit[-1],
                fill_color=lit(color, OUT),
                fill_opacity=1,
                stroke_width=1.3,
                stroke_color=interpolate_color(
                    ManimColor(color), ManimColor(INK), .37
                ),
            )
        )
        return group.set_z_index(100)

    wedges = [wedge(i, OLIVE) for i in range(k)]

    beat(
        14.5, .7, 64, -120, (-1.55, -.3, .75),
        account,
        f"Each decision selects six of {experts} experts, filling {slots:,} places overall.",
        Create(stem),
        LaggedStart(
            *(FadeIn(s, shift=.45 * OUT) for s in wedges),
            lag_ratio=.17,
        ),
    )

    # Beat 6. Illuminate every measured replacement by layer.
    reveals = [Restore(row) for row in towers]

    beat(
        16.9, .7, 58, -108, (-.5, .35, .8),
        None,
        f"The instrumented H200 and Pi differed in {swaps:,} individual places.",
        LaggedStart(*reveals, lag_ratio=.08),
        flash(account[2], CORAL, .12, .56),
        flash(account[4], OLIVE, .54, 1),
    )

    # Beat 7. A single exchange changes the enclosing set.
    lift = .93 * OUT
    ring = Circle(
        radius=.96,
        color=CORAL,
        stroke_width=3,
    ).move_to(origin + lift)
    rim = VGroup(glow(ring, CORAL), ring).set_z_index(105)
    raise_up = squish_rate_func(smooth, 0, .55)

    beat(
        19.5, .8, 61, -98, (-2.65, -.85, .85),
        ratios,
        "Five places can agree while the whole selection changes.",
        Transform(
            stem,
            Line(anchor, origin + lift, color=GOLD, stroke_width=2),
            rate_func=raise_up,
        ),
        *(s.animate(rate_func=raise_up).shift(lift) for s in wedges[:-1]),
        Succession(
            ApplyMethod(wedges[-1].shift, lift),
            Transform(
                wedges[-1],
                wedge(k - 1, CORAL).shift(lift),
            ),
        ),
        FadeIn(
            rim,
            rate_func=squish_rate_func(smooth, .78, 1),
        ),
    )

    # Beat 8. Count each positive cell once, regardless of its height.
    counter = VGroup(*wedges, rim)

    beat(
        22.1, .8, 53, -87, (-.65, 0, .7),
        None,
        f"{percent:.2f}% of places survived, yet {changed:,} complete selections changed.",
        FadeOut(counter, target_position=anchor, scale=.05),
        FadeOut(stem, target_position=anchor, scale=.05),
        LaggedStart(
            *(FadeIn(m) for m in rims),
            lag_ratio=.07,
        ),
        flash(ratios[0], OLIVE, .1, .82),
        flash(ratios[2], OLIVE, .28, 1),
        rate=.074,
    )

    # Beat 9. Sweep only single exchanges and finish at the worked case.
    marker = batch(
        corners(anchor), CORAL, opacity=0
    ).set_stroke(INK, 2)

    focus = Circle(
        radius=2 * dy,
        color=GOLD,
        stroke_width=2,
    ).move_to(anchor)

    pin = VGroup(
        glow(focus, GOLD),
        focus,
        marker,
    ).set_z_index(110)

    beat(
        24.2, .6, 60, -78, (-2.8, -.75, .6),
        example,
        f"Among {changed:,} changed sets, {singles:,} exchanged just one expert.",
        sweep(glints, .18),
        FadeIn(
            pin,
            scale=2,
            rate_func=squish_rate_func(smooth, .66, 1),
        ),
    )

    # Beat 10. Return overhead one frame before the kit's clearance clock.
    self.pull_back(
        run_time=remaining(24.8 - 1 / fps),
        added=[FadeOut(upper), FadeOut(lower)],
    )
    self.until(24.8 - 1 / fps)


# ----------------------------------------------------------------------
# Act 2: Six places go to the highest scores. (30 s)
# ----------------------------------------------------------------------
def act_02(self):
    # slice.json, zero-based expert order: z0, normal and tangent slopes, bias.
    plane = np.fromstring("""
-4.130348123460756 0.026560799038729443 -0.036529995572521824 9.802431106567383
-6.338913480023804 0.11534735207195335 -0.07062240387403892 9.865456581115723
-0.6793567738565107 0.17896472706339997 -0.0021415761615581046 9.827441215515137
-3.8831597476978974 0.13882871160981902 -0.005555737169702021 9.84945011138916
-5.04027641110729 0.03819217105975763 -0.05611230092560007 9.806232452392578
-4.18682658564661 0.087470523704843 0.01119462616022664 9.856252670288086
-4.227292585552316 0.042920920765140674 -0.014671071376396679 9.793227195739746
-4.711397324231677 0.07204773193417997 -0.07154461327510458 9.824440002441406
-2.997393715128835 0.12833844321911944 0.02835819775680781 9.84644889831543
-3.9748983219332072 0.029621235502253356 -0.058394117854392594 9.786224365234375
-3.5574420204819166 0.16342707199655265 0.03345511254999227 9.855252265930176
-3.6402383037487533 0.12124096376811358 0.014380647600836266 9.849249839782715
-2.675801086830378 0.053426936374874195 0.0117122451985297 9.854452133178711
-4.429165292109694 -0.03237807173625644 -0.015864552888596097 9.828241348266602
-3.1271580137292716 0.03459886652127907 -0.03688197138160853 9.794427871704102
-1.1035942984063967 0.12316812108317951 -0.004720153616795536 9.854452133178711
-2.686756445360145 0.1381714090575769 -0.006937573645483225 9.811234474182129
-3.1367291160911934 0.26479976426564505 -0.03352658718157249 9.705391883850098
-6.305248637945166 0.46290871731008065 -0.03321056799765059 9.568136215209961
-3.3601671061337344 0.10131148538838974 -0.039823598591931894 9.84644889831543
-3.2742704458258807 0.09566991651107122 0.02331223254566973 9.85145092010498
-4.676191932091408 0.06258265728608654 0.032624661957686915 9.859454154968262
-4.723498462459297 0.14430406450334915 -0.018857211360316727 9.822439193725586
-3.8175202809728295 0.02970228847090304 -0.023187547690462405 9.855452537536621
-2.221938940700574 0.014122412696108335 -0.06537090819502894 9.842247009277344
-4.766438341988465 0.02770775397551001 0.010437447353790007 9.800230026245117
-2.512724746317565 0.19160391406421995 -0.032605950117880235 9.855452537536621
-3.0762559554397497 0.0758199992273424 -0.0851668436749531 9.84744930267334
-5.245199163956997 0.06426149983202259 -0.05405837710900114 9.830442428588867
-2.8676802731841793 0.03410865244027701 -0.06118543479850905 9.81923770904541
-1.6316233171479686 -0.08334074057864282 -0.07721950848162312 9.857453346252441
-3.64647705585927 0.32099827474816767 -0.020345077606843495 9.805432319641113
-4.621804575965317 0.15459008265176358 -0.005173979019280177 9.826440811157227
-3.4244931019671583 0.5047518686371659 -0.0528041268132281 9.714195251464844
-5.042709697110717 0.06970786246307975 -0.03590861068636892 9.84744930267334
-2.6161125498960187 0.01911451310175549 0.0017855855148743438 9.852251052856445
-2.8473465489028578 0.08366163504527953 -0.037485067792542556 9.864456176757812
-0.5714119610866222 0.07278658211135042 -0.00032579496057166465 9.840246200561523
-2.3908277234796875 0.051438687439437254 -0.027206045765000658 9.831242561340332
-4.350762692640142 0.06269380686401436 -0.022886439545500174 9.859253883361816
-5.018894817088215 0.05151191980711996 -0.026629844800080776 9.854251861572266
-3.8227466445443934 0.04428238719354077 -0.05718961223546901 9.851250648498535
-3.630321783195672 0.04509176623065882 -0.03848313372115475 9.843247413635254
-3.422127812787477 0.1124648798677789 -0.05081142517278184 9.847249031066895
-5.71721551593556 0.11193992321193855 -0.0054902219287497 9.871459007263184
-5.249251035876898 0.03635451620126226 -0.06041811990546497 9.82123851776123
-5.38872077909812 0.10509542329494706 0.026428879541186577 9.831442832946777
-4.367507875444337 -0.009478934946185225 -0.04378872373038898 9.810234069824219
-4.131400943906714 0.05422715204231335 0.028542922318957942 9.831242561340332
-3.0099995321486346 0.39562250292721735 0.01687340696128404 9.720197677612305
-4.36144160449996 0.03454815690980849 -0.02626770105845085 9.838245391845703
-2.708146688367542 0.16715077513544524 -0.050562751186145935 9.81723690032959
-4.743148528802069 0.043919371377408124 -0.07017335222691426 9.806232452392578
-4.309583132878286 0.12839054966178332 -0.018093986309865633 9.78942584991455
-3.870057875820665 -0.005857259179798395 0.0014687998512525127 9.84744930267334
-5.567094287646442 0.27419517082159256 -0.004928613058230086 9.747208595275879
-3.208781004249099 0.08326792541053808 0.04775617556933061 9.848249435424805
-2.711656458491492 0.2338678525648332 -0.03443373851449167 9.809433937072754
-3.5942792212427523 0.11682813569831946 -0.025708028470340077 9.839446067810059
-4.341519685609608 0.08667879525272532 0.014568620985472212 9.849249839782715
-5.012514769318878 0.06123482286146018 -0.018295815365265936 9.807433128356934
-4.630786741086554 0.16321444304135718 0.02878587909731374 9.858453750610352
-5.247510715780601 0.10759643221944674 -0.017795901965716215 9.767216682434082
-3.760966002255383 0.261347004100867 -0.035968994931354026 9.767216682434082
-2.496651070830998 0.04498094137338536 -0.07487568585905736 9.835444450378418
-3.9618677339928894 0.5359247084858472 -0.05089050713523665 9.62916088104248
-5.010961379647104 0.2539408828126909 -0.05592622740640016 9.761414527893066
-2.998625284589629 0.10307839982523742 -0.0386241975372293 9.8434476852417
-4.756191217983414 0.037661868720313775 -0.004703010246579799 9.849249839782715
-3.58279727636692 0.032720106732320266 -0.03982043095965626 9.844247817993164
-3.833984394573685 0.0882532566414289 0.03484229979190164 9.837244987487793
-4.01719081089248 0.12261096175998884 0.014002958905277446 9.853251457214355
-3.0789610882216483 0.05670357231874783 -0.013067124230346365 9.852251052856445
-6.911782902669026 0.12387820637273278 -0.05901923423579685 9.808433532714844
-3.178287956809676 0.04652929737272786 -0.03360841886237706 9.812435150146484
-5.8191491848288095 0.04684051650145319 -0.036652096624693604 9.826240539550781
-3.40129330618385 0.12330102397277411 -0.08653322283463438 9.8534517288208
-2.8262224071868425 0.14139282775199202 -0.007612480103750725 9.848249435424805
-2.6206014388714776 0.11890134216453768 -0.07414891403522937 9.803231239318848
-3.80853869333421 0.27795601736249315 -0.015424521900302184 9.738405227661133
-2.806773111531823 -0.018963555208090038 0.017637493854979387 9.831442832946777
-2.905168589721435 0.1555728933713853 0.05895288467634497 9.84644889831543
-4.414600146325671 0.19233626557400182 -0.05889511542397169 9.82123851776123
-3.803717649514314 0.050627350462195485 -0.061988763347278944 9.84544849395752
-3.31515283305966 0.15156823021631072 -0.027586835935275885 9.763415336608887
-2.2280470275831155 0.011220418451468608 0.0002443022691395024 9.863455772399902
-3.4859821945356493 -0.06674349043011502 -0.051491167920880127 9.833243370056152
-3.6852838825311114 0.04192472505597038 -0.03398233757590892 9.81723690032959
-4.513807174486584 0.03587891046512579 -0.011258531320866787 9.786224365234375
-3.6298853249687766 0.11569609351061062 -0.015319875546512023 9.863455772399902
-3.816551538132428 0.07547575034142553 -0.061757169836200915 9.764215469360352
-2.2183108241735194 0.05340544359972703 0.037293587896944626 9.863455772399902
-4.052669644049425 0.061106963934410535 -0.039690546461621005 9.859454154968262
-4.9823900500305305 0.0877863499788897 -0.06646642006401914 9.763215065002441
-2.6204261877266894 0.37889702493718563 -0.06555904517322575 9.671378135681152
-5.052371585452444 0.2765637151180892 -0.005387033706366888 9.736404418945312
-5.592116259401553 0.3657139508425441 0.05286329817203243 9.856452941894531
-2.4914047410965714 0.013400497509846792 -0.0009164699927346476 9.863455772399902
-3.1653324494284147 0.13266177749242106 -0.01008211255205425 9.839245796203613
-4.912425016467519 0.264045149843788 -0.037886501860918916 9.768217086791992
-1.2494195943303399 -1.2229309577596905 -0.0631267839765771 9.8434476852417
-3.958768247384695 0.09993549304241169 -0.03961149904627753 9.842247009277344
-4.813573241687021 0.005809063679585169 0.017508423156767396 9.837244987487793
-3.5261832539126385 0.12932814189454156 0.06824035881292712 9.834243774414062
-3.5148571684007424 0.11070119351812971 0.015787357667678456 9.803231239318848
-5.160852120035953 0.35011895184983244 0.00267631317220726 9.636363983154297
-5.266828304333979 0.037625095783965876 0.04812323287586104 9.871459007263184
-6.013163792235618 0.08218775548597719 -0.02162347476515676 9.818437576293945
-3.2887504818112845 -0.2313809897205954 0.029454640663009284 9.762414932250977
-3.1017953849619393 0.15540785295219783 -0.033938689713335295 9.85045051574707
-4.076147170123055 -0.04035572561527509 0.013421945540379123 9.848249435424805
-3.8965576998850384 0.09898942014157719 0.040938565538447505 9.810234069824219
-5.335263142036805 0.08958833681703565 -0.020560607463193332 9.84844970703125
-3.805971771254936 -0.0014983222870475765 -0.04653830982673502 9.842447280883789
-5.2945830070691375 0.03876990931233616 -0.03248501849983207 9.815436363220215
-3.7215576172346263 0.09984213850647515 -0.06647218283174108 9.840246200561523
-3.1500921230042955 0.10467907777636405 -0.024524776283140717 9.828441619873047
-3.818678104568466 0.05001686966123454 -0.029151893068423026 9.831242561340332
-4.046894665517311 0.08655395209828833 -0.04475811955685129 9.854251861572266
-3.814819238355856 0.06572125972863141 -0.02429276789895424 9.832242965698242
-2.3593183228307577 0.055197913109764296 -0.060445318918343725 9.843247413635254
-2.4783549411549157 0.022768320744676288 0.0224730178143977 9.857253074645996
-4.597813730213031 0.08899599579210318 -0.025087014694705027 9.81323528289795
-3.867760267435122 0.06477857378617709 -0.016742137549768825 9.852251052856445
-4.402476349654572 0.06682037929831067 -0.004688194454575467 9.824239730834961
-6.514141928256464 0.05145833914288619 -0.04274268753082376 9.813435554504395
-5.189941347671706 0.04172403495845732 -0.0655009711875297 9.834444046020508
-3.0689403715921415 0.1495986076978934 0.005608292249855741 9.835244178771973
-2.4934191596647723 0.27228111065841604 0.03249908995968298 9.743407249450684
-2.277010199504235 0.09237540926837579 -0.06304014405580474 9.777420997619629
-3.215348231408489 0.0425187312688857 -0.013703977765498341 9.843247413635254
-3.0787614513080968 0.007416507827184164 0.017258250856072643 9.863255500793457
-5.075346490163566 0.03789152170096986 -0.009738044649422597 9.833443641662598
-3.835326009165385 0.05302518749674944 -0.0031994586154736673 9.84945011138916
-4.88865984682093 0.07714663291576779 -0.018266877631958417 9.8434476852417
-3.125653579212549 0.03061108475395021 -0.048333839065942505 9.835444450378418
-2.182424755867595 0.06825336975113713 -0.026831264009745753 9.82223892211914
-3.8236124065324075 0.13923926752733176 -0.053256735685325574 9.807232856750488
-3.7766990045447293 0.10878128321041713 -0.013387589651106143 9.84844970703125
-4.6153009050198115 0.031380383275550636 -0.016199722606639835 9.836244583129883
-4.607281920779795 0.031627261952701935 0.02884212074033521 9.829442024230957
-2.7678677849783275 0.08711834255926003 -0.03198726422270954 9.84744930267334
-2.6188785272445063 0.0555270212334339 -0.02865932666685363 9.826440811157227
-6.0248928923682925 0.024593709744369432 0.003921733961346749 9.865256309509277
-3.0547397330050625 0.17089507070681687 -0.10278843652131361 9.85245132446289
-3.168064394777675 0.14180121956540137 -0.062230199805780505 9.81523609161377
-5.779457900568036 0.0651917961559477 0.0309263107729916 9.806432723999023
-3.8981189255539785 0.08240443468867123 -0.03082142156598683 9.846248626708984
-3.2882222642623478 -0.07122544821136403 -0.05538096147966387 9.8534517288208
-2.062354247430183 0.10551287363538549 -0.04555324455635541 9.851250648498535
-4.2407911535326015 0.12420846612600003 0.01534953975182329 9.847249031066895
-2.8379572747602495 0.06439330468238516 -0.025498347890333728 9.85145092010498
-3.304463851211429 0.051370830394842144 0.0006079211582280773 9.838245391845703
-3.899302415160311 0.3162440758956605 -0.018373546137864242 9.847249031066895
-2.8764784538235926 0.1819060372122295 -0.0311528652299857 9.846248626708984
-1.8919689675160258 0.11606771478436917 -0.055404600292926244 9.864456176757812
-3.293725393728349 0.05745759082877245 -0.09546467229406053 9.834243774414062
-5.621739221947221 0.08105296284395327 0.04484665410326385 9.839446067810059
-2.9934018661377024 0.060857169676403824 0.050430074846308015 9.853251457214355
-3.9220260431340517 0.07666340031718048 0.028830765420004303 9.788225173950195
-4.492945193500866 0.10752801860654534 -0.0012595650933633906 9.837244987487793
-4.7873603503827935 0.15127818937642384 0.07629782884153946 9.854452133178711
-4.740003514586635 0.06155232575152651 -0.00940309378580183 9.844247817993164
-5.322115219318705 0.2907557634811581 -0.025521448027017293 9.766416549682617
-3.891580680774544 0.0700712927861607 -0.04565494360112138 9.862255096435547
-3.080085455690285 0.1277667170349869 -0.01782330980299003 9.842447280883789
-6.890462919180193 0.06928362672638202 -0.024700980388447206 9.729201316833496
-3.4181614225786006 0.10966394675510427 0.019410237881706274 9.855252265930176
-2.2674041804652347 0.1860380016832325 -0.037299505580861717 9.849249839782715
-3.5656600284247606 0.06735619548310756 -0.13124650858782247 9.8434476852417
-4.539455591499015 0.07118070119950175 -0.029022743595451917 9.798229217529297
-1.7949805361352067 0.03195727897703614 -0.03615714788720072 9.815436363220215
-3.096238169822075 0.08486438883752455 0.06339382792215885 9.852251052856445
-2.962696279566143 0.014897968610978727 -0.06937029009918134 9.830442428588867
-3.7793097083777187 0.06057667975944221 0.007910526612974622 9.837445259094238
-2.1551145171729713 0.019995332446771957 -0.04232843949101658 9.85145092010498
-3.319689058173353 0.057603484718585514 -0.06596583734141014 9.860454559326172
-1.8521887365311596 0.05726926708517491 -0.05825408924220689 9.827240943908691
-2.905635047145882 0.018555044843557595 -0.034764531103177676 9.834243774414062
-1.0022561672732637 2.541022170165786 -0.058340658849211906 9.711394309997559
-4.624864107849936 0.08894013608903999 -0.05467460097408316 9.858453750610352
-2.42338363223797 0.04569397129738646 -0.020012911473452917 9.85145092010498
-3.7251572780196898 0.20219232944264198 -0.04462965915023268 9.840446472167969
-3.855248582120688 0.0713753468459271 -0.014703345492852966 9.849249839782715
-3.62422140812359 0.07711961375977429 0.02938456097488612 9.85245132446289
-5.921733085964431 0.24347511087964327 0.03492504004198875 9.81923770904541
-4.131917564015632 0.039745733518110185 0.004870313418130778 9.861254692077637
-5.825991517363284 0.18897732142719237 -0.01862742905003764 9.75121021270752
-2.8646206000150514 0.11336115840703016 0.02446785033887054 9.84644889831543
-6.2771132088201895 0.16197184500823195 -0.0005487064004944184 9.7592134475708
-0.40725887482210554 0.11952028861808454 -0.012784440688924904 9.81523609161377
-3.676546884119741 0.07412774687725668 0.020104025964696112 9.849249839782715
-4.895076971741009 0.09208873753461705 0.045387529299978344 9.805232048034668
-5.665605188172952 0.02757713893031361 -0.03671681173611804 9.828441619873047
-3.1145993007362778 0.050235701794830945 -0.06079328955256596 9.82023811340332
-3.0136748760724315 0.013620381910252066 -0.016137790068960493 9.846248626708984
-4.507002612553503 0.09530500858126528 -0.11954771383494531 9.859454154968262
-4.086911473438597 0.24688235740963177 -0.06873313849371154 9.792226791381836
-2.1023060643918523 0.04725742016097711 0.0718117603897467 9.82323932647705
-9.196832372597324 0.04766889342517687 0.05712765413358158 9.69318675994873
-3.6234196781347747 0.07786954900810979 0.04111670984370014 9.837244987487793
-3.5588645218627395 -0.03253117620312245 -0.02595054614830921 9.811234474182129
-3.5903748882841695 0.17317519117833963 -0.021323350310193116 9.84744930267334
-2.4290110842196575 0.04165970552553435 -0.08763713926694003 9.847249031066895
-4.034396043622781 0.14451993478763975 0.0049926989010632625 9.842247009277344
-0.2627978566049509 0.1533341599552471 -0.05142645798235641 9.859454154968262
-3.276741641114263 0.44066407796596163 0.03377783077872857 9.696187973022461
-4.3848847701086875 0.11804010319140423 -0.013643398758069063 9.861254692077637
-5.4010103866541845 0.24048269919295814 0.04218378159099066 9.763215065002441
-3.4714611923353207 0.02932594133505191 -0.07649295245347051 9.824440002441406
-3.754845375650689 0.08504946502206281 -0.0373895494703995 9.81623649597168
-5.171197794092885 0.05366573196401704 -0.04697541683160009 9.823439598083496
-4.491117233583142 0.01576978650821085 -0.13637161718329988 9.841246604919434
-3.2387035545625067 0.09065349308971482 0.01964924781867004 9.855452537536621
-4.402864733422047 0.25259519187533774 0.02040537750165639 9.763215065002441
-3.0787750777789733 0.0034157449988347563 -0.006701919304789535 9.85145092010498
-3.3096444188600245 0.10192470575629174 0.04616732529171175 9.844247817993164
-4.24773783790961 0.08986504479973775 -0.0053257838838688225 9.867457389831543
-5.378869460212475 0.09732157412462311 -0.013321953075029133 9.696388244628906
-5.374023091947664 0.0426407172713567 -0.004554637524857508 9.842247009277344
-3.2533310958737123 0.10140878728943373 0.01700784443322273 9.830442428588867
-2.5163752593817668 0.21088051045553186 0.05176156300623898 9.764415740966797
-4.597058528018204 0.2979827684137801 0.0658293973717911 9.7153959274292
-4.1204137256364115 0.01691024248081265 0.0324261041174355 9.82123851776123
-3.537147621284518 0.03754374340476799 -0.04082556221069927 9.84444808959961
-2.8376617278755525 0.0817456383453483 -0.03083461753287386 9.85045051574707
-3.827899113705529 0.2724445178841553 -0.06189232334205513 9.734403610229492
-1.9006082234685155 0.13261299639350904 -0.034203742951080536 9.820438385009766
-3.891465691603911 0.028500282754364455 -0.023434474108869403 9.84744930267334
-5.84025134143714 0.0005891527863161362 -0.030447578886868866 9.81723690032959
-2.576982665265563 0.06694787568531063 -0.05476625857746485 9.84844970703125
-4.27785211232169 0.024794570086489907 0.04800036291463656 9.841446876525879
-4.172876637727325 0.09347631559940606 -0.012338087187475227 9.827441215515137
-5.948466035928668 0.24341116177948385 -0.0216355241352828 9.716196060180664
-4.730791192975611 0.06414366387008322 -0.035830697440561186 9.856452941894531
-5.034529787555623 0.06664981809972007 -0.043519110294455376 9.84544849395752
-6.967989473604235 -0.020612397036310067 0.010259560131486465 9.809233665466309
-4.305246660823959 0.049504210297744544 0.061008667676648407 9.856452941894531
-3.8516283941325895 0.04869625538051639 -0.06674986779196679 9.833443641662598
-3.110076012265367 0.2564017090425877 -0.002155157470464235 9.778421401977539
-4.713169841379561 0.21743110417700529 0.03106936352629244 9.862455368041992
-4.069997356325301 0.009502296533121577 0.00825809664198221 9.82123851776123
-4.763241477871197 0.04040127403137838 -0.031405357841897595 9.860454559326172
-4.286363942608808 0.0603634476623791 0.005574738966213921 9.832443237304688
-2.6820108139936725 0.060451767316754 -0.04560015012330065 9.84844970703125
-3.957903836233278 0.09146662133598452 -0.04198157013818585 9.823439598083496
-3.152702498409368 0.027817659347162772 -0.07869330271546857 9.854251861572266
-2.8445088174500643 0.05329626080409382 -0.025155787005909817 9.831442832946777
-3.058544673939099 0.08092577570037789 0.02610582485446572 9.803231239318848
-4.929232485737371 -0.007363108754919193 -0.0001433319779992788 9.832242965698242
-2.191512933534905 0.0918632289503224 -0.03179294014990995 9.84945011138916
-3.618421662754626 0.05440489931044537 -0.0028451059879755925 9.839245796203613
-3.057439733912789 -0.03673886341965525 -0.051143821809667867 9.842447280883789
-3.0235047582010495 0.12464308904895821 -0.0333974534419202 9.849249839782715
-3.6573162032073214 0.21131991004484743 -0.0029862865651807333 9.852251052856445
-3.9471488984548837 0.04429034154403292 -0.01894509209670787 9.84844970703125
""", sep=" ").reshape(-1, 4)

    h200 = [205, 190, 37, 2, 15, 100]
    pi = [205, 190, 37, 2, 15, 179]
    pos, layer = 16, 16

    recorded = {
        100: 10.345538139343262,
        30: 10.280179023742676,
        179: 10.270722389221191,
    }
    sixth, seventh, eighth = sorted(recorded, key=recorded.get, reverse=True)
    gaps = [recorded[sixth] - recorded[i] for i in (seventh, eighth)]

    z, bias = plane[:, 0], plane[:, 3]
    q = np.sqrt(np.logaddexp(0, z))
    scores = q + bias
    winners = np.argsort(-scores)[:len(h200)]
    retained = [i for i in h200 if i in pi]
    colors = {sixth: CORAL, seventh: GOLD, eighth: BLUE}
    side = math.isqrt(len(z))
    cell = lambda i: (
        .52 * (i % side - (side-1)/2),
        .31 * (i // side - (side-1)/2),
    )

    at = self.at
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    fps = config.frame_rate

    def tint(c, k):
        return interpolate_color(ManimColor(BG), ManimColor(c), k)

    def shade(c, n):
        v = color_to_rgb(c)
        linear = np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
        linear *= .28 + .72 * max(0, n @ light / np.linalg.norm(n))
        return rgb_to_color(np.where(
            linear <= .0031308,
            12.92*linear,
            1.055*linear**(1/2.4)-.055,
        ))

    def face(points, c, edge=.5):
        a, b, d = points[:3]
        normal = np.cross(b-a, d-a)
        return Polygon(
            *points,
            fill_color=shade(c, normal),
            fill_opacity=1,
            stroke_color=tint(c, .48),
            stroke_width=edge,
        )

    # Horizontal cut-corner profiles, wound counterclockwise.
    def profile(x, y, h, w, d):
        a, b = w/2, d/2
        r = min(a, b)*.42
        return [
            at(x+u, y+v, h)
            for u, v in [
                (-a+r, -b), (a-r, -b), (a, -b+r), (a, b-r),
                (a-r, b), (-a+r, b), (-a, b-r), (-a, -b+r),
            ]
        ]

    def block(x, y, h, w, d, depth, c):
        top = profile(x, y, h, w, d)
        base = [p-depth*OUT for p in top]
        return VGroup(
            *(face([base[i-1], base[i], top[i], top[i-1]], c)
              for i in (4, 5, 6, 3, 7, 0, 2, 1)),
            face(top, c),
        )

    def rim(x, y, h, w, d, c, lit=False):
        line = Polygon(
            *profile(x, y, h, w, d),
            stroke_color=c,
            stroke_width=2,
            fill_opacity=0,
        )
        return VGroup(glow(line, c), line) if lit else line

    def plate(body, y, limit, upper=True):
        if body.width > limit-.4:
            body.scale_to_fit_width(limit-.4)
        if body.height > .88:
            body.scale_to_fit_height(.88)
        back = Rectangle(
            width=body.width+.4,
            height=body.height+.32,
            stroke_color=GRAY,
            stroke_opacity=.46,
            stroke_width=int(upper),
            fill_color=BG,
            fill_opacity=1,
        )
        return self.fixed(VGroup(back, body).move_to(y*UP).set_z_index(100))

    def formula(parts, inks, focus, start=0):
        eq = MathTex(*parts, color=INK, font_size=48)
        logical = [k+start for k, p in enumerate(parts) if p != r"\qquad"]
        terms = dict(zip(
            logical,
            [m for m in eq if m.family_members_with_points()],
        ))
        for k, c in enumerate(inks, start):
            if k in terms:
                terms[k].set_color(c)
        term = terms[focus]
        return VGroup(
            glow(term, inks[focus-start], ((4, .18), (8, .07))),
            eq,
        )

    def membership(ids, name, start):
        key = ids[-1]
        ordered = sorted(ids)
        j = ordered.index(key)
        csv = lambda items: ",".join(map(str, items))
        return formula(
            [
                rf"A_{{\mathrm{{{name}}}}}",
                "=",
                r"\{"+csv(ordered[:j])+",",
                str(key),
                ","+csv(ordered[j+1:])+r"\}",
            ],
            [OLIVE, INK, OLIVE, colors[key], OLIVE],
            start+3,
            start,
        )

    def window(a, b):
        return squish_rate_func(smooth, a, b)

    upper = lower = None

    def beat(end, pose, hold, body, caption, *anims, rate=.05):
        nonlocal upper, lower
        phi, theta, x, y, h = pose

        # Allocate integral render frames without accumulating rounding drift.
        motion = round((end-self.now())*fps) - math.ceil(hold*fps)
        duration = (motion-.001)/fps
        fades = []

        words = Text(
            caption,
            font="Liberation Sans",
            font_size=30,
            slant=ITALIC,
            color=INK,
        )
        new = [
            plate(body, 3.23, 11.5),
            plate(words, -3.3, 13, False),
        ]

        for old, fresh in zip((upper, lower), new):
            if old is not None:
                fades.append(FadeOut(old, rate_func=window(0, .065)))
            fades.append(FadeIn(fresh, rate_func=window(.065, .15)))

        upper, lower = new
        self.cam(
            at(x, y, h),
            phi,
            theta-rate*hold/DEGREES,
            1,
            duration,
            added=[*anims, *fades],
        )
        self.orbit(rate)
        self.wait(hold)
        self.stop_orbit()
        self.until(end)

    # The zero plane is a removable insert. The bezel stays in place.
    dark = tint(GRAY, .24)
    floor = block(0, 0, 0, 9.4, 6.3, .34, dark).set_z_index(-2)
    bezel = VGroup(
        rim(0, 0, 0, 9.4, 6.3, tint(GRAY, .52)),
        Line(
            at(-3.6, -3.15),
            at(3.6, -3.15),
            color=GOLD,
            stroke_width=1.4,
        ),
    )
    for sign in (-1, 1):
        for j in range(4):
            bezel.add(block(
                sign*4.48, (j-1.5)*1.32, .13, .25, 1.19, .36, dark,
            ))

    slots = VGroup(*(
        rim(k-2.5, -2.65, .05, .74, .46, tint(BLUE, .66))
        for k in range(len(h200))
    ))

    # One Cairo path per row and face direction, sixteen separate subpaths.
    def batch(polys, c, normal, edge):
        points = np.asarray(polys)
        ends = np.roll(points, -1, axis=1)
        curves = (
            points[:, :, None, :]
            + (ends-points)[:, :, None, :]
            * np.linspace(0, 1, 4)[None, None, :, None]
        )
        return VMobject(
            fill_color=shade(c, normal),
            fill_opacity=1,
            stroke_color=edge,
            stroke_width=.58,
        ).set_points(curves.reshape(-1, 3))

    def square(i, h):
        x, y = cell(i)
        return np.array([
            at(x+dx, y+dy, h)
            for dx, dy in [
                (-.202, -.113), (.202, -.113),
                (.202, .113), (-.202, .113),
            ]
        ])

    def field(values, extra=None, base=BLUE):
        rows = VGroup()
        for r in reversed(range(side)):
            ids = range(r*side, (r+1)*side)
            low = np.array([square(i, 0) for i in ids])
            middle = np.array([square(i, values[i]) for i in ids])
            high = middle if extra is None else np.array([
                square(i, values[i]+extra[i]) for i in ids
            ])

            row = VGroup()
            for p, t, c in [
                (low, middle, base),
                (middle, high, tint(OLIVE, .60)),
            ]:
                for a, b, n, k in [(3, 0, LEFT, .58), (0, 1, DOWN, .91)]:
                    row.add(batch(
                        np.stack((p[:, a], p[:, b], t[:, b], t[:, a]), 1),
                        tint(c, k),
                        n,
                        tint(c, .32),
                    ))

            cap = np.where(
                (values[r*side:(r+1)*side] < 0)[:, None, None],
                low,
                high,
            )
            row.add(batch(
                cap,
                base if extra is None else tint(OLIVE, .69),
                OUT,
                tint(GRAY, .35),
            ))
            rows.add(row.set_z_index(side-r))
        return rows

    def seat(x, y, h, c):
        return VGroup(
            block(x, y, .09, 1.22, .95, .19, dark),
            block(x, y, h-.09, .91, .67, h-.18, tint(c, .67)),
            block(x, y, h, 1.06, .81, .12, c),
            rim(x, y, h, 1.06, .81, c, True),
            rim(x, y, h+.01, .9, .66, GOLD),
        )

    common = VGroup(*(
        seat(1.5*(j-2), 1.45, 1.08, OLIVE)
        for j in range(len(retained))
    ))
    incumbent = seat(0, -.65, .5, CORAL)
    outsider = seat(-2, -1.45, .25, GOLD)
    idle = field(np.zeros_like(z), base=tint(GRAY, .34))
    rest = VGroup(common.copy(), incumbent.copy()).fade(.52).set_z_index(21)
    self.add(floor, bezel, slots, idle, rest)

    # 11. The camera descends behind the title.
    title = Text(
        "Six places go to\nthe highest scores.",
        font="Liberation Sans",
        font_size=72,
        weight=BOLD,
        color=INK,
        line_spacing=.9,
    )
    if title.width > 12.6:
        title.scale_to_fit_width(12.6)

    headline = self.fixed(VGroup(
        SurroundingRectangle(
            title,
            buff=.23,
            stroke_width=0,
            fill_color=BG,
            fill_opacity=.79,
        ),
        title,
    ).set_z_index(100))

    self.cam(
        at(-.45, -.25, .42), 49, -99, 1, .5,
        added=[FadeIn(headline)],
    )
    self.cam(at(-.64, -.36, .59), 58, -104, 1, 1.2)
    self.cam(
        at(-.7, -.4, .65), 61, -106, 1, 4.2-self.now()-.0001,
        added=[FadeOut(headline)],
    )
    self.until(4.2)

    # 12. Sixty-four schematic bundles of sixty-four coordinates.
    hub = at(-2.45, 0, .85)
    channels = VGroup(*(
        VGroup(*(
            Line(
                at(-4.3, (j-3.5)*.29, 1.1+(k-3.5)*.29),
                hub,
                color=CORAL,
                stroke_width=1.55,
                stroke_opacity=.82,
            )
            for j in range(8)
        ))
        for k in range(8)
    ))
    marker = VGroup(*(
        face([hub+.2*a, hub+.2*b, hub+.2*c], CORAL)
        for a, b in [(RIGHT, UP), (UP, LEFT), (LEFT, DOWN), (DOWN, RIGHT)]
        for c in (IN, OUT)
    ))
    channels.set_z_index(23)
    marker.set_z_index(24)

    loc = Text(
        f"Position {pos} · Layer {layer} · Chosen after inspection",
        font_size=32,
        color=INK,
    )
    beat(
        7, (65, -119, -1.5, -.3, .7), .7, loc,
        f"Schematic bundles represent {len(channels)*len(channels[0])*64:,} input coordinates after feed-forward RMS normalization.",
        FadeOut(rest),
        LaggedStart(*(Create(ch) for ch in channels), lag_ratio=.1),
        FadeIn(marker, rate_func=window(.55, .85)),
        rate=-.05,
    )

    # 13-15. Morph in row order, with a common origin and scale at each stage.
    projection = field(2.4*z/max(abs(z)), base=GRAY)
    activation = field(2.5*q/max(q))
    scale = 2.8/max(abs(scores))
    selection = field(scale*q, scale*bias)
    zero = idle.copy()

    def sweep(new, through_zero=False):
        return LaggedStart(*(
            Succession(Transform(a, m), Transform(a, b))
            if through_zero else Transform(a, b)
            for a, m, b in zip(idle, zero, new)
        ), lag_ratio=.068)

    beat(
        9.8, (57, -132, -.45, .1, .35), .7,
        formula(
            [r"z_i", "=", r"w_i", r"\cdot", "h"],
            [BLUE, INK, OLIVE, GOLD, CORAL],
            3,
        ),
        "Each expert multiplies the shared coordinates by its weights and adds the results.",
        FadeOut(floor),
        FadeOut(channels),
        FadeOut(marker),
        sweep(projection),
        rate=-.05,
    )

    def score_card(k):
        return formula(
            [r"s_i", "=", r"\sqrt{\operatorname{softplus}(z_i)}", "+", r"b_i"],
            [GOLD, INK, BLUE, INK, OLIVE],
            k,
        )

    def crown(i, h, lit):
        c = colors.get(i, OLIVE)
        band = rim(*cell(i), h, .42, .25, c, lit)
        if lit:
            band[-1].set_fill(c, 1).set_stroke(
                interpolate_color(ManimColor(c), ManimColor(INK), .45), 2,
            )
        return band.set_z_index(22)

    accents = VGroup(*(
        crown(i, 2.5*q[i]/max(q), False) for i in colors
    ))
    beat(
        12.4, (62, -143, .65, .2, .7), .7, score_card(2),
        "A smooth transformation turns each projection into a positive activation.",
        sweep(activation, True),
        FadeIn(floor, rate_func=window(.74, 1)),
        FadeIn(accents, rate_func=window(.78, 1)),
        rate=-.05,
    )

    caps = VGroup(*(
        crown(i, scale*scores[i], True) for i in winners
    ))
    beat(
        14.8, (54, -131, .8, .1, 1.1), .6, score_card(4),
        "A learned bias shifts each score and can change who gets selected.",
        sweep(selection),
        FadeOut(accents),
        FadeIn(caps, rate_func=window(.78, 1)),
    )

    # 16. Take only the blue sections, expanding them back to activation scale.
    def transfer(j, i):
        x, y = cell(i)
        h = scale*q[i]
        body = block(x, y, h, .404, .226, h, BLUE).set_z_index(25)
        height = 2.5*q[i]/max(q)
        dest = block(j-2.5, -2.65, .05+height, .55, .34, height, BLUE)
        return body, Transform(body, dest, path_arc=0)

    copies, moves = zip(*(transfer(j, i) for j, i in enumerate(winners)))
    self.add(*copies)

    beat(
        17.2, (68, -119, -.1, -.25, 1.2), .7,
        formula(
            [
                "A(h)",
                "=",
                r"\operatorname{TopSix}",
                rf"\bigl(s_1,\ldots,s_{{{len(z)}}}\bigr)",
            ],
            [OLIVE, INK, GOLD, BLUE],
            2,
        ),
        "The six winners contribute according to their activations, without the selection bias.",
        dim(idle, .32),
        LaggedStart(*moves, lag_ratio=.11),
    )

    # 17. Return to the measured builds. The card lists IDs in ascending order.
    common.set_z_index(24)
    incumbent.set_z_index(25)
    outsider.set_z_index(26)

    beat(
        20, (59, -107, -.45, 0, .9), .8, membership(h200, "H200", 0),
        f"Both H200 builds selected these six. Expert {sixth} ranked sixth under full capture.",
        FadeOut(idle, shift=1.5*IN),
        FadeOut(caps),
        FadeOut(VGroup(*copies)),
        LaggedStart(*(
            FadeIn(m, shift=.6*OUT) for m in [*common, incumbent]
        ), lag_ratio=.14),
    )

    # 18-19. Both hanging intervals start at the same recorded score.
    def deficits(k):
        diff = lambda i: rf"s_{{{sixth}}}-s_{{{i}}}"
        return formula(
            [
                diff(seventh), r"\approx", f"{gaps[0]:.5f}", r"\qquad",
                diff(eighth), r"\approx", f"{gaps[1]:.5f}",
            ],
            [GOLD, INK, GOLD, INK, BLUE, INK, BLUE],
            k,
        )

    datum = 2.35
    rail = VGroup(
        block(0, -.65, datum, 5.4, .26, .12, dark),
        Line(
            at(-2.7, -.78, datum),
            at(2.7, -.78, datum),
            color=GOLD,
        ),
        block(0, -.65, datum, .88, .64, .23, CORAL),
        rim(0, -.65, datum, .88, .64, CORAL, True),
    ).set_z_index(30)

    def bridge(x, g, c):
        h = datum-22*g
        return VGroup(
            block(x, -.65, datum, .54, .36, datum-h, tint(c, .76)),
            block(x, -.65, h, .9, .68, .13, c),
            rim(x, -.65, h, .9, .68, c, True),
            Line(
                at(x, -.84, datum),
                at(x, -.84, h),
                color=c,
                stroke_width=3,
            ),
        ).set_z_index(29)

    left, right = [
        bridge(x, g, c)
        for x, g, c in zip((-1.5, 1.5), gaps, (GOLD, BLUE))
    ]

    common.save_state()
    beat(
        23, (67, -94, .3, 0, .85), 1, deficits(2),
        f"Relative to sixth-place {sixth}, expert {seventh} ranked seventh and {eighth} ranked eighth.",
        common.animate.shift(UP).fade(.64),
        FadeIn(rail, rate_func=window(0, .32)),
        GrowFromPoint(
            left,
            at(-1.5, -.65, datum),
            rate_func=window(.25, .75),
        ),
        GrowFromPoint(
            right,
            at(1.5, -.65, datum),
            rate_func=window(.41, 1),
        ),
    )

    beat(
        25.6, (62, -83, .65, -.2, .7), 1, deficits(6),
        f"Expert {seventh} had the smaller score gap. Would it take the place?",
        rate=.074,
    )

    # 20-21. A shutter reveals the other measured occupant in the sixth recess.
    entrant = seat(0, -.05, .5, BLUE).set_z_index(25)
    trace = rim(0, -.65, .5, 1.06, .81, CORAL, True).set_z_index(27)

    beat(
        28.2, (56, -72, 0, 0, .75), .9, membership(pi, "Pi", 6),
        f"The Pi kept five experts. Eighth-ranked {eighth} replaced {sixth}.",
        FadeOut(VGroup(left, right, rail), rate_func=window(0, .4)),
        FadeIn(outsider),
        FadeIn(trace),
        FadeOut(incumbent, shift=.45*IN, rate_func=window(.25, .61)),
        FadeIn(entrant, shift=.46*OUT, rate_func=window(.61, 1)),
        Restore(common),
    )

    self.pull_back(
        run_time=28.8-self.now()-1.001/fps,
        added=[FadeOut(upper), FadeOut(lower)],
    )
    self.until(28.8-1/fps)


# ----------------------------------------------------------------------
# Act 3: Two recorded inputs surround a crossing. (32 s)
# ----------------------------------------------------------------------
def act_03(self):
    # slice.json in expert ID order. Three signed float64 bit patterns
    # offset by 5*10**18, then the exact integer (bias - 9)*2**20.
    data = """
039296434014004416895833128505062469470362053311363362789841410
039545096366925435095929760733321156880366381264316727206907497
038092228451768421695956159041154569490343712524092364092867635
039255448034161778095941698517615298800349683314155800176890713
039398882831433886995856648929510966630364875418982280500845396
039302792923535783695909673361505734579577606884399133274897846
039307348990088196495863463776042515880356238881769012484831759
039361854338106312995898560068822315250366447716507367156864488
039055991255451004495937919000110069119583830915414853279887566
039276105724598860195841949612593168590365204263458128106824416
039182102922415885295950561010949028309584982210873035494896797
039200746987939294695934007528111347869579443500715641936890503
038983575033402502995878604540197762129577905271459360030895958
039330077836238898403614549560788227740356857830600206906868474
039085211577792150495851470431917199980362104036423287471833018
038427692918894235695935396191305910300348719951908758496895958
038986041960832121495941461699412951020351276463144578464850641
039087366798443684295984418283966041370361620474598232522739657
039541306042669414096020106420250428540361574931434106039595734
039137680560878484295919646825486609840362527969581952278887566
039118338352510743295915581646687621579582376514963998499892811
039357890563333204295891739763757005259584862530329737702901203
039363216805146629695943671221395380740357720405677204550862390
039240667340267587395842183231869589700358968540146505862897007
038881374363793115095792946384281914700366002854172997172883160
039368051405782802095836434377591042739577170400534746604839102
038946853506084180595960712788183942200361487796814648909897007
039073749453254896395901278273874447760367429301655410561888615
039421955082268228895892949497303291860364579417365157865870782
039026782385010659695850763958972389540365606534624508772859033
038665496048098770803672977170598252320366856635802366252899105
039202151830023303695994542107600756000358149253925104396844557
039351767091413626095947377149995406770349243176974619896866586
039152165487421766496027216202002942200364398660847888336748888
039399156795082344995896874015177812440361963760363627369888615
038970134369767709495811666047096997439565877382652594432893650
039022203637355838995906928767978069650362190951775977102906448
037995000408055012095899092466483529240331273443047594944881062
038919404736752668695875739171505040970360126793358094952871621
039321250488294999695891819855468643350358881751632621054900993
039396475477962464695875844710469459300359960714737237115895748
039241844212719257295865425855946394320365030675904318509892601
039198513986025911195866592294067983540362334788234991152884209
039151632871648354695927683693202016740364111482276196356888405
039475099398940314895927305422066076220349607780225626746913791
039422411282489944395854000589755460920365495952894384320861131
039438114179579958295922373440101964189583274827299848422871831
039323135828270930203532458188963907780363099404337025325849592
039296552551048619495879757772511904529583884158644886272871621
039058829833092657996007985213449555169580520649843835746755182
039322452826881814695851397351665256620359856333910366133878964
038990858615353995295951902616394528700364075644577842750856935
039365429205933107595864902695020229650366348906735436634845396
039316614082045030295937937773434530280357500421033824622827773
039252497754896570003500309453653525689564416466636831392888615
039458197251245732995986110809944615750348960289281626720783505
039103591441276648495906645070287779459587043211259752106889454
038991648945325114195975939976798547910361751208883189433848753
039190397922596878895930827750375223880359695019269773163880223
039320209818219537295909102861031824849579551859994362194890503
039395757148443549895889856890492654850357558594298380996846655
039352778393300950695950484403294357389583954186168500372900154
039422215339866514695924175606959632510357414504071185499804485
039227932448839682395983796289990381600361972462650450216804485
038943234036137591695866432578616489100366687745583332497876027
039273171497049238496030024001801474220364122879188088939659723
039395582252314875795982462121787433980364848602962065068798401
039056268580239240095920920021518511080362355117673375434884419
039366897682186532895855884683297106450348700186948575336890503
039187812418463664495848762853713848450362527513078031120885258
039244374729061477295910237380027580799585182125623299691877915
039283693633236498495934994715702661109579225778006063600894699
039074358595004323695883326670250836700355314269190545391893650
039609595729884359495935907861681179640365294352223003479847704
039096725017422369695868663994777025340361632267786302236851900
039486576109771418495869112508809715890362070907979460785866376
039146941357839527595935491957930559050367527759650200760894909
039017446903517800595942622337815492800352054577313913108889454
038971145177703568695932321653074219480366635376154292895842249
039238644866530463295986788303827823650356673216424846460774274
039013067311484572303577510572044496729580740882896618149871831
039035224003430056295947731244874659909588656827098540129887566
039328437946610760395960976645622866830365276464817093544861131
039237559263972922295874569911694360030365722306469401450886517
039127544247706346495946288412915224840360236548652108255800499
038882749782683523095776217526427462489553142205079643872905399
039166011600140706703661017591464766760364209443530181740873719
039210890350530240495862028106722641500361686155152027962856935
039339607664987210995853315169654328290354271686361336156824416
039198415704370510795930012028011266570356612891909014774905399
039240449198772834895901030216409753700365688930326995292801338
038880557384581150095878573565844436069585535393469586069905399
039287688194731127495889672626359465480362508794749168631901203
039392365406579508795909900938320152260366081794122516599800289
038971105714654050496004972219191815150366016410870995600703991
039400244627000732395986537488953060260349488812305019448772176
039461014474812542896002597367688606149587779225194166934898056
038942052667705740395788784826568198750338220130120400896905399
039093807696511637495939476645439848250353593527112842614880013
039384488044102425195984282344716878020362248804522241217805534
038493366793732661903848143737235374900365841147981093287884419
039272473554712553295918655318507952010362497402816039496883160
039373358323700766195733474165915072649580703680800722343877915
039175064073942212195938275576636936329589581656735509368874768
039172513666217665095926412823252084189580207617447420508842249
039412458449378913495999788022422509369568317580544913084667276
039424390306981781895855831687910727669587096109792517356913791
039508420212611961895905866725828619570358517726818916308858194
039121598966744152003741323621484499369584146943566136606799450
039079500421518865795947671782797031600361679864832104055891762
039290331529173046903626046571680016289578890846604635969889454
039258464984785654895917973601137765849586060690107923546849592
039432095384721222095911199406680600360358211376176672034889664
039238066847064477803411805779864416000363495661454430993883370
039427515208704177895857481538080256340361470368731769580855047
039219058469434944795918588049475430870366082209373693642881062
039090375880091404095922073431538388530359353970046774356868684
039240928058963280895873690116139888170360687645658294175871621
039287037989951994895909012902058416490363239108998875891895748
039240059119541421695894001365163518720359287098182929937872670
038912309450501609295881156786650028640365499872685240819884209
038939114113998015395822197430610048049582134627786331904898895
039349065962313868595910772579989534420359516024235626478852739
039251980379483121395893322088354052370357110777157201694893650
039327072928456503495894793364281029620348683105503365760864278
039564825336279568095875767492594426510362948654633390830852949
039415733605247435295861738881811160940366012226199310150874978
039072102130220392095945578781616024469573115942892661544875817
038942506274441396295985766003519109899584844433497628304779519
038893775308824464695913207704033129960365834904916854794815185
039105070249366042795862884159893566690355681390258526194884209
039074313640767849695752006735167285689580631573544390355905189
039402831371308129495856215648122100780353395185470848110873929
039244676833810240095878025559046459990346151834953295120890713
039381812323873305895902234214192023720357550253564624792884419
039084872809255704695844802658814669340363754424488435078876027
038872476560388632395895825942724129580360018769871803032862180
039242039164987587895941846435973468810364463888660615464846445
039231475206002068395925029382076660320355499004928083806889664
039351034843162458095846832108734428540356954436694113316876866
039350131985801577395847187898404324329583970396718423840869733
039004306610776119895909419588245572270361398634780506505888615
038970757212495507695881631081441428010360545673059090133866586
039509740791886634495827458756190095569571171473573066608907287
039068904430687932495953251641045728240368699071239035262893860
039094422875914483795942769476472988120365757101130026771854837
039482107268446251595893619846451735589584571123595508040845606
039258816541552698895906022859648861460361168854485142992887356
039121480022726323903664247182407730500364770021860482112894909
038845439085535786695922674244773587250363353698587723242892601
039308868793731347695936145838913459629580002029013900798888405
039020089360779342495893044472707288420359634582957326224892811
039125137302972913395875641379197600019558746306282984672878964
039259083039720202695993685667273532140357580998668205569888405
039028763559163119695957218759817789470361264386617090488887356
038782745305497282095930279809360070080364773428572501309906448
039122719217316946695884413325444685450368171338409518360874768
039464349723889599895905049021553457709586623905026459155880223
039055092370969555295889312634894736429587428560756949600894699
039264199945843954895901886008407874759583967123770173540826514
039337258814742373695924126309756181340340079504774529280877915
039370407014513015595946183914689749909590162258639803888895958
039365075108811889995890314460379820220353202099444020601885258
039430615060224873795989094101101841910359641241118411684803646
039257344259715082995897135894324628840363368354964686824904140
039074611780049962695937713014043683730357422403842432436883370
039607195313141963095896568321112898980359404757422326321764623
039150739719975019595925665408190411769581251841574262340896797
038891612225636236895958707456909942850362164209442940946890503
039183953453291341295895179460532260080370524637253117983884419
039342495420019706695897935307335336750360650420857119917837004
038739065599154691495847663503059625900361999578349069091855047
039078249047917210295907795443422961359589232427380090111893650
039048178087557461895797417159743310260366291040010649221870782
039232063084242539695888908406323373389575713729903485043878125
038866326841348207095814204836008355440362888955199223963892811
039128565714792931395884623580698380730366045723335908439902252
038764829882153266495884141922327408360365184083208346962867425
039035329040304202495810053489631944210361798881119322016874768
038382054281933275696129042920493668090365196559203542143745951
039352111564080013495910732328831470350364668224583370991900154
038926735675680294095867460163032500420358053513555532370892811
039219869040983458395964527666868158640363220595903215749881272
039249162998417128295898075564305050430356257486530464804890503
039197140303680838795902214744838285459584126744471268272893860
039498126030244633395979401356395878379585194049750002438859033
039296610717301869895858887848969697309572265111227621196903091
039487346487927733595959766458454232480357654175435479800787701
039026093407863441695928329529953279499582709599115220379887566
039538138274966335295950036710171241050334828109687559104796093
037763610673069876095932767650997028430355151313223593780854837
039208922953390751295900058877545925709581451812374392076890503
039382534827908277295913001135278996609586701853357159230844347
039469288592618311095836057905354962410362080234409915067868684
039082383607034375495874005486480791040365550020538636631860082
039059657446968941495790052373836972860356936585855481969887356
039338841539422554895915318702812949800369906704440069990901203
039291543481983066495980628946332103620366245128398921664830710
038854435434934854095869713330302733919589839003340478249863229
039799493755575987095870306325771317269588393783655587987726859
039196959770136894795902755130135078379586086363407979672877915
039182423241250315603614770207578604230359764920231317646850641
039189518744974008695954073141022201020358431221834369809888615
038928002865212682795861646173327915870367607305212331638888405
039285630770229323695943748996861932069572406212082745752883160
037503372837944940095946924656156363750364200117845221018901203
039118894816219739196016099182271981929585028719471265333730006
039325092292679310895931701064991262560355646468838329718903091
039439497866380208795978323226463310839586240144653530878800289
039162741761135784495841098485104289800366804281923043822864488
039226554206254873795907928804868676820362177186135016765855886
039413623268724605895878948680910172180363558655212646397863439
039337053004752265995802025529055177380370709288750404586882111
039110329400598720395911966932663437049581320731498297403897007
039327116656581265395982219703659273209581538671041244033800289
039074316709176307795700225942531322080351004772187538761892811
039126303863099502495920088697329870559586814233803168688885258
039309650920860641595911398795795446380349418196067508076909595
039437005019678395795916771791425691320355461168018059832730216
039436459367120608195863059960250453990348529124847004660883160
039113623230078644995919716938895455309580559398806941520870782
038947675528547963095967657913969932909587620448423538826801548
039348980934105788295990396002570704359589407928654742891750147
039295315500245920195805312669594852219584833915129245934861131
039177533029982729695855714446776442440362672367757316104885468
039020022809537352895905548146854253110361172657963642527891762
039243004445628963695985795440347947850365708407999910584770078
038786636080486121195939459070196737620361718063029311825860292
039257318366455782295838718686271445460359039711840965106888615
039488952001387368295585731986063147840361061101669119258856935
038961323103075670995894885235109987080364681433836120926889664
039313041486736160995828037696709729029587078402364946617882321
039301222299029505395914000990647881600354894007948354832867635
039501135892832069695979378316304386480358521199813400127750986
039364037893607524295892864587544206900361952531881554187898056
039398235819141738895894670461984962980363060548945997976886517
039615924027182348903582263035048122079577067855532752338848543
039316125838696830995872951296134006089588953096652272006898056
039248347804553417695871786910385474600366102218683828024873929
039081365053020771295982905424831113450343743840458561264816234
039362053905795480995970018014085379569584612355744401479904350
039289639121694847895766313227891469179575914090383884880861131
039367691470881619995859832582413307190361314773232993251902252
039313999833628893595888601106485652789573077258590400716872880
038984973339649437295888728388521663120363360458392325360889664
039272278906625582495912552853314141780362838966057203012863439
039090963684376483195836751158257168420366962833868964126895748
039021564637040170095878416216853162780359535846504753857871831
039069761227216567195904957373557871719583181713125977296842249
039386380396910943803517670717232124200326048003793517184872670
038874523036066431095912838639218804880361370629730207326890713
039195834317126713295880013933321672680345334753424382180880013
039069512416842029203620834123924354220364159385680036968883370
039061870939643518495936459017734880600361601864465055594890503
039204592589021188595967816224356069570345660293671367408893650
039269857109937023995865437319373566290357745735574911059889664""".split()
    bits = np.array([[int(r[j:j+19])-5*10**18 for j in (0, 19, 38)] for r in data], dtype=np.int64)
    z0, u, v = bits.view(np.float64).T
    bias = 9 + np.array([int(r[57:]) for r in data]) / 2**20
    a, b = 0.22531891987992142, 5.945512483482283
    H, P = {2, 15, 37, 100, 190, 205}, {2, 15, 37, 179, 190, 205}
    i, j, k = 100, 179, 30

    def scores(x, y):
        return np.sqrt(np.logaddexp(0, z0 + u*a*x + v*b*y)) + bias

    def root(section):
        def gap(x):
            s = scores(x, section(x))
            return s[i] - s[j]

        lo, hi = 0., 1.
        assert gap(lo) > 0 > gap(hi)
        for _ in range(56):
            mid = (lo + hi)/2
            if gap(mid) > 0:
                lo = mid
            else:
                hi = mid
        assert abs(gap(mid)) < 1e-12
        return mid

    # The intersection and the finite grid are independent calculations.
    t = root(lambda x: x)
    s = scores(t, t)
    higher = [e for e in np.argsort(s) if e not in (i, j) and s[e] > s[i]]
    assert len(s) == 256 and set(higher) == H & P and s[k] < s[i]
    grid = np.arange(101)/100
    n = len(grid)-1
    picks = [set(np.argsort(scores(x, x))[-6:]) for x in grid]
    assert picks.count(H) == 39 and picks.count(P) == 62 and grid[38] < t < grid[39]

    corners = np.array([scores(x, y) for x in (0, 1) for y in (0, 1)])
    m = corners[:, [i, j, k]].min()
    M = corners[:, list(H | P | {k})].max()
    at = self.at

    def B(x, y, z=0):
        return at(8*(x-.5), 4.6*(y-.5), z)

    def point(e, x, y):
        return B(x, y, .25 + 2.85*(scores(x, y)[e]-m)/(M-m))

    def part(parts, colors, focus):
        eq = MathTex(*parts, font_size=48, color=INK)
        keys = range(len(parts)) if len(eq) == len(parts) else [
            q for q, p in enumerate(parts) if p != r"\qquad"]
        terms = dict(zip(keys, eq))
        for q, color in colors.items():
            terms[q].set_color(color)
        return VGroup(glow(terms[focus], colors[focus], ((4,.09),(8,.04))), eq)

    def plate(body, y, w, h):
        body.scale(min(1, (w-.4)/body.width, (h-.24)/body.height))
        box = RoundedRectangle(
            width=body.width+.4, height=body.height+.24,
            corner_radius=.09, fill_color=BG, fill_opacity=1,
            stroke_color=GRAY, stroke_opacity=.45, stroke_width=1
        )
        return self.fixed(VGroup(box, body).move_to(y*UP).set_z_index(30))

    def window(start, end):
        return squish_rate_func(smooth, start, end)

    upper = lower = None
    fps = config.frame_rate

    def duration(end):
        return (round((end-self.now())*fps)-1e-6)/fps

    def beat(end, hold, pose, body, caption, *animations, rate=.05):
        nonlocal upper, lower
        phi, theta, x, y, z = pose
        changes = list(animations)
        for old in (upper if body is not None else None, lower):
            if old is not None:
                changes.append(FadeOut(old, rate_func=window(0,.07)))

        # Clear the near measured point at the low corners of the sweep.
        y_cap = {10:-2.89, 13:-3.61}.get(end,-3.3)
        lower = plate(Text(caption, slant=ITALIC, font_size=30, color=INK),
                      y_cap, 13, .85)
        if body is not None:
            upper = plate(body, 3.15, 11.5, 1.25)
            changes.append(FadeIn(upper, rate_func=window(.07,.19)))
        changes.append(FadeIn(lower, rate_func=window(.07,.19)))

        # Cairo's first ambient frame has dt=0.
        sweep = (round(end*fps)-round((end-hold)*fps)-1)/fps
        self.cam(at(x,y,z), phi, theta-rate*sweep/DEGREES, 1,
                 duration(end-hold), added=changes)
        self.orbit(rate)
        self.wait(duration(end))
        self.stop_orbit()
        self.until(end)

    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def lit(color, p, q, r):
        normal = np.cross(q-p, r-p)
        factor = .28 + .72*max(0, normal @ light/np.linalg.norm(normal))
        return rgb_to_color(color_to_rgb(color)*factor**(1/2.2))

    def face(color, *pts):
        return Polygon(*pts, stroke_width=0, fill_opacity=1,
                       fill_color=lit(color,*pts[:3]))

    def stage(w, d):
        xy = [at(x*w/2,y*d/2) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        slab = VGroup()
        for p,q in zip(xy, xy[1:]+xy[:1]):
            out = np.cross(q-p,OUT)/np.linalg.norm(q-p)
            r,l = p+.08*out-.08*OUT, q+.08*out-.08*OUT
            slab.add(
                face(GRAY,p,r,l,q),
                face(interpolate_color(ManimColor(BG),ManimColor(BLUE),.36),
                     r,r-.29*OUT,l-.29*OUT,l)
            )
            for f in np.linspace(.05,.95,10):
                c = r+f*(l-r)
                slab.add(Line(c,c-.29*OUT,color=BG,stroke_width=2))
        slab.add(face(interpolate_color(ManimColor(BG),ManimColor(BLUE),.22), *xy))

        grid_style = dict(color=GRAY, stroke_width=.8, stroke_opacity=.25)
        for f in np.arange(1,10)/10:
            x,y = (f-.5)*w,(f-.5)*d
            slab.add(Line(at(x,-d/2),at(x,d/2),**grid_style),
                     Line(at(-w/2,y),at(w/2,y),**grid_style))
        slab.add(Line(xy[3],xy[2],color=GOLD,stroke_width=2))
        for p,c in zip(xy[::2],(CORAL,BLUE)):
            slab.add(Circle(.14,color=c,stroke_width=2).move_to(p),
                     Dot(p,radius=.075,color=c))
        return slab

    def triangle(w,d):
        p,q,r = at(-w/2,-d/2),at(w/2,-d/2),at(w/2,d/2)
        return VGroup(
            Line(p,q,color=BLUE,stroke_width=6),
            Line(q,r,color=OLIVE,stroke_width=5),
            Arrow(p,r,buff=0,color=GOLD,stroke_width=3,tip_length=.19)
        )

    # Beat 22. Begin with the physical ratio of the measured components.
    slab = stage(a,b)
    self.add(slab)
    title = Text("Two recorded inputs\nsurround a crossing.", font_size=68,
                 weight=BOLD, color=INK, line_spacing=.85)
    veil = SurroundingRectangle(title,buff=.18,stroke_width=0,
                                fill_color=BG,fill_opacity=.69)
    head = self.fixed(VGroup(veil,title))
    self.cam(at(-.4,-.45,.25),56,-99,1,duration(2.5),added=[FadeIn(head)])
    self.cam(at(-.6,-.6,.4),62,-108,1,duration(3.7))
    self.cam(at(-.7,-.65,.45),64,-111,1,duration(4.2),added=[FadeOut(head)])
    self.until(4.2)

    # Beat 23. Resolve the measured displacement into orthogonal legs.
    legs = triangle(a,b)
    beat(
        7.2,.8,(54,-126,-.25,0,.35),
        part([r"\Delta h","=",r"h_{\mathrm{Pi}}-h_{\mathrm{H200}}",
              "=",r"a\,u","+",r"b\,v"],
             {0:GOLD,2:CORAL,4:BLUE,6:OLIVE},4),
        "Only part of the measured movement points toward fastest local gap closure.",
        LaggedStart(*(Create(l) for l in legs), lag_ratio=.38),rate=-.05
    )

    # Beat 24. Engage the scale marks before changing the displayed spans.
    def ticks(w,d):
        return VGroup(*(Line(at(x-.04,-d/2-.12),at(x+.04,-d/2+.12),
                             color=INK,stroke_width=2.5) for x in (-.06,.06)))

    marks = ticks(a,b)
    self.add(marks)
    lengths = Text(f"Normal {a:.6f} · Perpendicular {b:.6f}",font_size=34,color=INK,
                   t2c={f"{a:.6f}":BLUE,f"{b:.6f}":OLIVE})
    beat(
        10,.8,(60,-139,0,.1,.6),lengths,
        "The axes use different scales. Both spans measure normalized input distance.",
        Transform(slab,stage(8,4.6),rate_func=window(.23,1)),
        Transform(legs,triangle(8,4.6),rate_func=window(.23,1)),
        Transform(marks,ticks(8,4.6),rate_func=window(.23,1)),rate=-.05
    )

    # Both meshes share the exact seam, including a section through the root.
    ys = np.linspace(0,1,13)
    ys[5] = t
    seam = [root(lambda x: y) for y in ys]
    xs = [np.r_[np.linspace(0,c,9),np.linspace(c,1,13)[1:]] for c in seam]

    def curve(pts, color, width, alpha=1):
        line = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=alpha)
        return line.set_points_as_corners(pts)

    def sheet(e, color):
        nodes = np.array([[point(e,x,y) for x in row] for y,row in zip(ys,xs)])
        group = VGroup()
        for r in range(0,12,2):
            for c in range(0,20,2):
                # Batch eight triangles, keeping the two halves in depth order.
                top = (c < 8) == (e == i)
                p,q,l = nodes[r,c], nodes[r,c+2], nodes[r+2,c]
                tile = VMobject(
                    fill_color=lit(color,p,q,l),fill_opacity=.72 if top else .38,
                    stroke_color=color,stroke_width=.45,stroke_opacity=.5
                )
                for h in (r,r+1):
                    for w in (c,c+1):
                        A,D = nodes[h:h+2,w]
                        C,E = nodes[h:h+2,w+1]
                        for tri in ([A,C,E,A],[A,E,D,A]):
                            tile.start_new_path(A)
                            tile.add_points_as_corners(tri[1:])
                group.add(tile.set_z_index(4 if top else 3))

        for edge in (nodes[0],nodes[-1],nodes[:,0],nodes[:,-1]):
            group.add(curve(edge,color,2.6).set_z_index(5))
        for edge in (nodes[0],nodes[:,0]):
            for p in edge[::2]:
                group.add(Line(at(*(p-self.S)[:2]),p,color=color,
                               stroke_width=1.3,stroke_opacity=.48).set_z_index(2))
        return group

    def trace(e, start, end, color, width):
        return ParametricFunction(
            lambda x: point(e,x,x),
            t_range=(start,end,(end-start)/40),
            color=color,stroke_width=width
        ).set_z_index(6)

    # Beat 25. Raise the nonlinear scores from the common input plane.
    coral, blue = sheet(i,CORAL), sheet(j,BLUE)
    gold = trace(k,0,1,GOLD,3.4)
    lifts = []
    for obj in (coral,blue,gold):
        target = obj.copy()
        obj.stretch(0,2,about_point=self.S).set_opacity(0)
        lifts.append(Transform(obj,target))
    beat(
        13,.7,(66,-151,-.25,0,.95),
        part([r"z_i(x,y)","=",r"z_i^{0}","+",r"\alpha_i a x","+",r"\beta_i b y"],
             {0:BLUE,2:BLUE,4:BLUE,6:OLIVE},0),
        "The floor represents input directions. Height measures each expert's recomputed selection score.",
        FadeOut(legs,rate_func=window(0,.3)),
        LaggedStart(*lifts,lag_ratio=.23),rate=-.05
    )

    # Beat 26. This contour encodes pair equality only.
    line = curve([point(i,x,y) for x,y in zip(seam,ys)],INK,3)
    contour = VGroup(glow(line,GOLD),line).set_z_index(7)
    beat(
        15.8,.8,(69,-140,-.6,-.25,.95),
        Text(f"Equal scores for experts {i} and {j}",font_size=36,color=INK,
             t2c={str(i):CORAL,str(j):BLUE}),
        "This curve marks a tie between two experts. Others may still outrank them.",
        Create(contour,lag_ratio=0),rate=.069
    )

    # Beat 27. The open evaluator follows the constructed diagonal.
    path = DashedLine(B(0,0), B(1,1),dash_length=.2,dashed_ratio=.62,
                      color=GOLD,stroke_width=3).set_z_index(8)
    tracker = ValueTracker(0)
    evaluator = VGroup(Circle(.13,color=GOLD,stroke_width=3))
    for color,width in [(CORAL,5),(BLUE,3),(GOLD,1.5)]:
        evaluator.add(Line(ORIGIN,OUT,color=color,stroke_width=width),
                      Circle(.075,color=color,stroke_width=3).rotate(PI/2,RIGHT))
    evaluator.set_z_index(9)

    def follow(g):
        x = tracker.get_value()
        p = B(x,x)
        g[0].move_to(p)
        for h,e in enumerate((i,j,k)):
            q = point(e,x,x)
            g[2*h+1].put_start_and_end_on(p,q)
            g[2*h+2].move_to(q)

    evaluator.add_updater(follow,call_updater=True)
    self.add(evaluator)
    beat(
        18.8,.7,(57,-126,-1.2,-.65,.9),
        part([r"h(t)","=",r"h_{\mathrm{H200}}","+","t",
              r"\bigl(h_{\mathrm{Pi}}-h_{\mathrm{H200}}\bigr)"],
             {0:CORAL,2:CORAL,4:GOLD,5:GOLD},4),
        "We construct intermediate inputs within one layer. Neither machine traveled this path.",
        Create(path,lag_ratio=.06),dim(coral,.68),dim(blue,.68),
        tracker.animate.set_value(.75*t)
    )

    # Beat 28. Arrive at the independently bisected diagonal crossing.
    rim = Circle(.18,color=INK,stroke_width=3).move_to(point(i,t,t))
    ring = VGroup(glow(rim,GOLD),rim).set_z_index(10)
    beat(
        22,1,(64,-112,-.88,-.52,1.1),
        part([rf"s_{{{i}}}(h(t_*))","=",rf"s_{{{j}}}(h(t_*))",
              r"\qquad",r"t_*",r"\approx",f"{t:.6f}"],
             {0:CORAL,2:BLUE,4:GOLD,6:GOLD},6),
        f"Experts {i} and {j} meet about {100*t:.0f} percent along the constructed path.",
        tracker.animate(rate_func=window(0,.78)).set_value(t),
        FadeIn(ring,rate_func=window(.78,1))
    )
    evaluator.clear_updaters()

    # Beat 29. Grow the higher traces outward from their computed heights.
    traces = []
    for e in higher:
        pair = VGroup(
            trace(e,t-.29,t,OLIVE,2.5).reverse_points(),
            trace(e,t,t+.29,OLIVE,2.5),
            Dot(point(e,t,t),radius=.045,color=OLIVE).rotate(PI/2,RIGHT)
        ).set_z_index(8)
        traces.append(pair)
    beat(
        24.8,.9,(68,-99,-.8,-.4,1.4),None,
        "Exactly five experts score higher here, placing the tie at the sixth seat.",
        LaggedStart(*(Create(g,lag_ratio=0) for g in traces),lag_ratio=.18)
    )

    # Beat 30. Each separated mark represents one complete top-six evaluation.
    samples = VGroup()
    for x, pick in zip(grid,picks):
        p = B(x,x,.025)
        samples.add(Line(p-.08*UP,p+.08*UP,color=CORAL if pick == H else BLUE,
                         stroke_width=2.6))
    samples.set_z_index(11)
    beat(
        27.6,.7,(55,-87,.65,.35,.9),
        part([r"t_k","=",rf"\frac{{k}}{{{n}}}",r"\qquad",rf"k=0,1,\ldots,{n}"],
             {0:GOLD,2:OLIVE,4:OLIVE},4),
        f"Across {len(grid)} sampled inputs, only the two recorded selections appeared.",
        FadeOut(path),Create(samples,lag_ratio=.08),FadeOut(VGroup(*traces))
    )

    # Beat 31. Preserve the visible gaps between sampled inputs.
    beat(
        30.2,.8,(62,-76,.1,.1,.85),None,
        "The sampled points leave open what happens between them.",rate=.074
    )

    # Beat 32. Return the camera with the mathematical geometry still present.
    self.cam(at(),0,-90,1,duration(30.8),added=[FadeOut(upper),FadeOut(lower)])
    self.until(30.8)


# ----------------------------------------------------------------------
# Act 4: Every selected expert faces competition. (36 s)
# ----------------------------------------------------------------------
def act_04(self):
    # Layer-major data keyed by the CSV's (layer, position) columns.
    # Ranks, replacement counts and exchange flags are lossless.
    # The compact mesh encodes sqrt(dmin/max(dmin)) at subpixel precision.
    # Maximum height error is 0.00211 world units. The exact zero is preserved.
    # The full-precision version with all IDs is in review/act_04.py
    # in the act workspace and has been rendered and inspected.
    packets = '''
00000000000000000101000000100300000000041000000401000003900000000100200110000000030000000000000004000000000000044000084000002202069462 07912305709917105014912216213925915917013010715328407015608621815107216523209102200914429113721412804708613914506521326501505574118248 09418211412313419908121405321605704916605218619107711709019414121201607003416003303513613401802514123206111724426409220822905191112145 34708021009718818510220521810316219316005917807112908522607222307915305127620108409716633020407004416112021211127309504203206094120676
00000008040002000020003090000000090103000000010000000000030000900000000010000000000000000000000000000000000000000000000000203072033253 06014818012817411723709718140216612119109607109915507403608401815219111320717508704907217209907712436504201903917307912816205360105719 21509705618800035014321821815119712316418938110019905306308420420717126114523405915515729012905209009007216637320419117015206761142749 24626619312219520626611116621913313612203808509258910520103628609019517432937620924202502315013612629512622415521718122505907370151497
00010000033001310000200000001300330300000000000000020000000000001200000003000000004031310300000003100031000007410000001000302090042833 03514822903513009211031620536436730209013631802113717016209407114611013519221813020110032133811609437012219617821013012341907381162873 28139518409915433618328131806203300419617003723229834018321717012718800810519611203016706218709516310515913821332505412806506800128034 21005218502326309228515311233930231013517415915509526813931012202110015419229710307616300428004939415417518306316519514732307121149649
02002000004000000403003010202000000100001000003000010300000000000200000000000000000000420000100000000000000001000000002800000655011979 03803506615603628911515615404311222123035426809618044536320635210415511914220409308206609920808313212223308131422814713805306718143219 16412932808923030914806322905006632918704016442217405618422223117033728408522822515315420619207516827210203618920621607822107411153298 23814404821536300611516847012711622336515013615820713413822810630820807704022309706313214818207825212926110213431418011528607184148474
00102000000001040011000000200230000100000000000000010000000082010103000000040009003010000000004030000000000000000000000000002857056293 10809306618107819707019712416431931815907224723620804502510706529219431017527020222620304935409920216634819828211619332918407471171510 23716708127713733218912711515409825713117717614119120911631506507806020208519520012428732223131725616936814235835609330112007956178476 29518008424328816411729126724227322316216333012632511024623420624130511007211921527616414516924713518013615515914225919802708023157446
00002000000001000010001010049100041040101000200000000000002008000200003013200302100001100001103100020000030090000400000000003299076476 06908526811515713507442525619104619811403329512533614005237838619709912313234215627514322916250105633702019543509711239325808140184578 07513206505010232414532014018133016511311909713012809314920328507214625415927014810632611719309021911106422532309312401531806719144963 04213824101907018917006418601008111319204333461836202713741517928423826627719041228609623442541422926536619713803119244119308804208746
10001001043001110030000300100002000100200004000000000000000000341100000103000000000000311000000000000000000000000000000000001586018782 02817214712404810411404122427519535914612904119917825231026916128821344422145011826426549237810619409219211011721614428417508279188381 10126529019126014215116615606014219311819913023914818125514321419534112615729918416418327904613515316813820643517337705112207676164011 16707413612823609311611212917721816036031607011821007416008108326212610614732006819208617519114513127330126220907829415220806944154338
00010400000012000000008210209000100300020000000003000000100000001000400000000000000001100003000000030000000400000003000130001423032073 01817522005221749913506209210110422205906218617630714812123016413830608411612802519233624921617804208429827008516424509906506670141793 32209029422416519246219843818428840916214304008005122517508915829217522822421314540917717327420512215514206234011719519603608269160509 20427211414208610619111223718923820112511731218612947433933713615853514217035107019211612819506510228409904232704138014037608160174343
00013000001000010031000420004000030000000000000000010091700000000300000000000000000023001020000000000000000000000000000100102556041442 03906323416634043913814114724306202632415725410823506821208822729126424011929116725421713738108419423214043213435925512723208261183605 13520433522811535517707509423206435314709304816711727918402719722418739828515919505003530522315426015207310715514113247629507632163141 28519212526018331713818404034209820715024521225619841712703820309318815514913114219420315212526715822426412218513109917807907456147503
00000030000000400010004010210000020810202004003000000311000000000000000000200030300030000404100100010000300040000001000000002323048233 06716512915015126831624208417808402834128234730813537519168317919536104220522917714830723530529609609614337213018111628404908670183191 22106421912127629123244504403913823913206005730818010418417520520912315323623429108712308733224921606217519918728319038450608060181071 15218817828812522711924813037911722723402720133409208933434902924019208926715125330531714118832417608037912225918821414013608228174726
03000000010030028000001160900001010000342000000000000002300000002000300330000000000003002000000000000000000000000000000000002262026396 04910144811815536223926408509827127122309739610035226316905728720621116306117126146424923425712513302031607705509924728615008190167106 23122126308917220618707519216810516318222826342228131611608925521511509405717914627233115021022015507923318825131526833406208098173653 19410030227822418505921912514126605814612514310813030523907814917913130630938921141929218852742431425816310613107116923557408970206716
00000300040200011120002021000009020024310000000010000000100000000200120300000000010023300020000000000000000323000301000200002667045296 07203530620223013404819914230825108710515533105512510523512625803026815310504028910822735320736038218124712204045542205325307804179327 21317316318834633020206834609213022311019028613512712536521911411422515516425009808500912618324234724832124048609531023306508141174178 17720312830638620723316219428313428209432641015439426504019009624927014723534003325913308334446404904310517819910241006911308489167885
00103330101240371050021221000000022000400000000010008010200011400000020050200013011000100001000104001001200420130000000000004523069915 02811304020348518930316408014108409135516113022614320608120836613905517915218637126209831721518023415902725324117819311332007669167697 17938520331709024908506004724011538905413010109020925223305508540423026917539414305901432905302632815328928218804321825713307555158114 06529416909014044716706014114517025421917214223323722802829516408207612831327911924704952023013622608036822318925113308719607792167965
30010000001001091190000221000199100000000000040000000420200000100000010000111000100001000000920100000300330014104080000000105762096802 17613828908822817014616208506810417710007624127409717228816926114120706018609542802418710916640712215821220634012410219626207241159903 24036509520732525214539325516922607218309228012210718717912717504518914413325705326815918616103926807112005507620030524640007571151484 12837914708119035124912803433422307728514016629426813537034816819448923517622903026907720723627258615208936922225020019507809050193591
00000000102002100220001692209001207010000000000010000010100010000200000990240000000001000002100201400012070001000000002400003969084324 08828845725427939729514005923832811860615511507514809011424322014114009850321009520533813529706910041419931719436021721511909073185537 31416915908716921213810515824222715926513623112933130308811527613508939317316920721232211151935330112142830915815615317325008745195182 04722915431527330332014828402313916012909913904650319813211909109029011318937306413429211013216122928914510305843926009121307626159651
00000030100000020520099122202020101000007300000000010152100110000100020000120000030002000000220000000002013010000000002000204142066300 17713129916803131219923116330315624923213617908922617311444638821129214508623004810516836909917414021809119434444215702613008071167697 31125220526905822314408120028710717314713215108609317005919322711813814308816023612913828223343618713305008907622716015956307313157453 52416231510413022616327029923615113019102817516110728920312127423503313329428120703330316013802809824307315510637311212014307527144725
00000000080110000100002100002012000020300000000000000020200010009020311900200310000300100000000100801000004000100000000004002189030174 10710639816709616327516341012016610405418826443215617722037906316512917412228047319711315502724221821825128011827814118711308089169870 16910306917608514119316322231223926218019318702116222112212715639712216418903921932710503030112322614011418634218311533622407385162269 39436717223104431707421206806609915429113420521426726420446931523534233633506906921601129739027322727213825608910839631844509383206259
03020000001001102070000022211020002210000000000001008001000000311002037020120000104000410002200000000002000000000400000100102822042133 03631413718125734314530709010824012429512016510316839329933324212811640121032407719622405302756625626123614306706413237513108387176166 29505444422413831238435801721439743424424417729022038922511621220406410709914309215541220221015718903401502846424123009517108700164405 30343514909335709222516712503005725420433424232222515926241440223522505125201615824720017725247920317619111816520217108108408534171304
00000000010000010020010000200000001011100002003110010371200010000200001990000010000000000000000000000000000000000001000000002720050849 10405812021310609125235320908827919313728437121525633718824707613521420722053618948326828137231413817825722416417112132613509110202760 27029203027421816905016033304510316922521316417736813927805414517222515420516236219120719360123007526920212752203011104019508149174285 43622758930237536613822824117512224533029724509823125434230521344823416726120518608009310224225609605309147012112334825522109811185061
04003003000000290090000002200100400000000000030011100021200001020000030100590000001000000000091000000035000041000102000000005669115864 02928229237044506113028011737060032030523608822724326837632615915746438626719435113641513526725048308732904338528144726625411121238188 25729042929229833927918512902943326822303126409137610241226604436418920713809629434422042914651012904915330521914618231724509719197395 10316843512635035639835322239331527312705836526807223924815857908922422019333425702237216202816717010630018030124029313504909448182797
00010000002000210010201020901410140110000100000404400012600300140010001101000010000095001000001010200009101002102202000100003196066057 04714711601109829619431718732513819628311817425415736014741414322704532506314024739414448318247010727426201209328112409418708276179850 12932518321512138514012433229341211317313605815436232141823844713016914608631136317442510906527107116641833735409113530106909270193270 04135920415825716414020624424329725802712409822905713628415331806612520513030016811911814608813932908712408832006918415916807129143013
40040000004014104320042021001000010001001030000000000300000000000100002020000100000000000300201000000201010001002000000000002666026245 12530727808213625412112724018218415111936325312732821127410814438719934821001413727002310226311530620729721520611224239708108245175668 44054330322031223815727237237216710519924008229717023931512727634931724108539018760439422446625518025246029909824821612605610893219098 32414327636144921718723554318221128505907303205414809726805438412818209009013141923315628717913705521508214417738902616518008047152923
00004010000000010063102010000020000120002000000000000011100000000000000001050410000022200100101300010002000000002100000010002615045625 02409146725224010201618315715816511749125618521016532307524210306010828613012215306229719106215313819922520109610514837016307291150710 37308512209435613021238027043916316424406410216751711325146720439321320326520220520016512435926212724014204144111330213203509081183784 41109310421914925313407731237408027204015308818607408303925423629135401624411627517709715204008630128645626413036811928806907760167476
00001100100100000220202000110100000300000000000010000100000000010100000001002010100010000000001100100102220001020231000001001542041942 04423326910516402708722609235618109435412006715604905912447003834010739132615603112120103415618236922221342326337529535609907975186333 20430929420826030321408551021339935010423928945730050130041557453916306913026339555746218649607128334117504427711823613412011587232755 19620720823017736221438319615805810404907618019612716116405939321115210208119036601127712525504212611338320031013935804914007528155938
00010000111000061291001120500420020000001000000000100222230001000100900100000000100000003000206904210109000900000000040001003663056033 13107128427419116455009409212218736919111030409007714804507647135010803009734713009531320714510223125216122304216417517919507587154744 36712915629912325122713224313315516312613113110811025429118703837941723115921920416431033718202938624533318217226418412124108513184387 30514525714422617119725716030104619004219813333712904408018608209819625805042335004717210918929325318508944843621410311420507862169912
00010000010000221060015200601221001250000012000010000162910103493100000200201209000000000140000041221006000000002000100030305333106427 10805213808147111419705923814836938011521817802314617517510724226512602320111514718610520114122909028921609701425613329125307112150385 17307718422221019817511322824713715907914710908107530210309927342122327808418808516903708114028439320713609812616431723531407371162303 17224747300809229312318320131007204407624132310120022610430405607610924711612430735725840003017927804608610620806218324026707528156368
00094000009002222051000300201220040124102122004020000720010200000040100010010000000001020000000000208022300100400007000200404628065509 07113829428531135934206246221423425823121006220808319920022317521811440733126525920404210110025614032929619325424417007514208761175897 05607613720329127811213127625315903629113138830817022914014126720623822452727739003021423348312147043202844328524929324921709682224632 37023822807513312541526119920928620221607420318513131252509210920425337735208914315924724007725719216519817434108612012141608799180842
00000300000012620069006000600122000102000100000012000110700100310052201000101112200100010000001001280202021100200102200000003507072419 24329427013825528337427224320630922718011611514635523914362333239315530333461006006402933716219724028114215219725514711510309639189674 06932016413511626224006706025510125419025926836438023807016918012627918317401208708324016512631920018709224715604005410618907226143929 22202326925324219013311124341211317920110020513808924418307624623916405519607224022309113427210209202809317228022032527613407280150883
00000000012310000022010031221020010020000300000000430001004040010090022023110112000001200240000000002105120001003010000020005020105078 05932706127123701210320912709617420306217124111821629926710526914819731125800829013218860113443442122432327112509134416216408453194894 46643932241616126955029831147952435928758024921634630821928236018906137813624824023418211914201626121436721009408909216121411088191348 25921430119912514718408220619834832320932739341218733711803104523314811719629106022837127130022412445215412627010505445518809012188754
00001000200000060100002040111105102000000104000250100260202800020620012010002000900104020000000100000239001000010000100010103893075062 04112142136005309812022007730525422611625435309306119225625733114619314336138817004330328627908208109209218330222141818005308225174469 02922924517909119612912920712131918710014036632620703535930313523814313505716940523820716032419930205328820822514014111933808121177657 35406728031410715133720354738914431821902405313016418812914938611521313510545318910128103510423108940609810324520312620504208132156300
00030300002041000022011502210020300002001000010010000020100200020203015204102000001010000000000000702006020000000000100000102670039984 09617710335509431508620220419709134532413830534636120515419929011705113444108811514425615011429830220214407935704923034213108331174999 21012128520217938020716726320329617835115534510238433525720138135005724901727941607320205624522452309128410124019657132869510399233250 09134510315712910353834615516121051841145813915316114517117933906314133413525221755834539515941134928213228562216310518303210175218540
00013000012001200020327203240002222246200000000200204010270000021200120000000020001000022000100012200009011000007221000300204174078383 07925822127237012413124819812714706312017532805421407406814717524533710622728122029525232317515326313714812152717203329142508324185382 11125119917242522716119317116518825237918720725724110723030637828415213725114023617927117924511742140302436136314232316449209691214036 18526709215819622216210811222317334125336406508504839622720516314307413403330121633025504013210807409139320620016716430812007534157689
00020000041021520020010023000030000000000100020093000000004100010000101222101002000001001500303310130002000000000008000001003963060217 04315916722636420526708312836424318700621012310538312015430221614501338324764614615918134234513220743828729040324217203342709293212098 09015634811808516476715229549232710222319712613401130308818512615311323024933638222134709610307613918413704730921712520103608190158574 37619429403915404411318223437848917429323307321311741419815721031532837636421904833922825533727905038927719819519618808341809661207632
00000003000002522101020250010010001130000100100022100020200000200000210032910111100100010100002000010009000110000020000010603288063949 11014810130024335302328921831837029325622606441506619825922218208350216409619331519336727809930143509602610136049615353619509643212458 04014950005929506637730231908962534228036046914629708621115420114422837320221623404416607728143822125312415925119917218220009531190125 15506631617139503423621305845119018019315112524510103023129006228321349817221005937348919323004223422408608127615008236210208252173257
30100000009022960070002544021510023010000100001020002010200010034100001060262122000233000001110090002009062130003011400000007775160365 09318905415530626626815332920323319006400714919728622541922929046520521830829821934207115409513413804054730425327334119027909179204275 09047820003743314554605925739024517517928015016644514109208513934623124920346023019910823515012725427818012711211007219522208820171108 31116030836534022721417117912513613825415312810726921113330224322917208003807532820510121730710813716021813435322015908423008029159722
00020400011005592262000525072090001024201131000910300020000010020200202020052000001080300020090010012209002201000000000001207984140559 09114646708826937923006453212216226734409811624700214217113633614411526521714329216305634224510624737140717903118313429319108533176989 24919412810822816418807242337431814324833029020635524712706223431516811702208031522028902340516232511516716518544321129735509067195238 12322341828643832833410905408323108118925604415415820623714117305705313506407610924312223917039403135224523418626824810107607669153185
83000000009010052010002001101000000300001100112050131000200100932010000292026010003001301602200000112001002000200000004000104616073463 09914842518021623722329922143208509526135125914818240008533740131815444514333121648403844014624716330535426710926439931021110428226802 08648229206515315139901944120223116833037746533460313721941036941024317421914723435134726612008819238306504409820710523325410113199407 53148207909350935712317821104312411218813208266712814318640431328017921308720717657712712421536722439845721848513219832815710234217917
00010200011170100002002901001000040010032100000020000220000200000113126000020200301001012502100100004002101000021900000010103363057114 03611021721112710429441122309426512813727902623128426655019731338833623437212808635011433628336109824519109433011745946113409620216571 14121827123124218109104832815829223902910410425536620821316507709917922414807236203506116927908550144912527314516010658154408558195976 13626914517145829219219737712020812810818540318741027432226820518107019309925255142033505112524916622730033927414810216513309435194557
10000200122122260120025050210001003000032000020090200070421100205000202125022029041904301100008044001300122400030000003000006972128727 02625607721212316120911220913714813817905610904842921400347227306604122603518519729226125358013932532040310702012922028503207707175063 20928442706625107726018519024022913509914838441615705612617816714730305812814122512758711908028408626406832029223765052333609259210324 21026316962258436506112929542024115627113424338314311115627346023110818309736599905518831640140316420816213612661117207235211038226958
90002000022050260000002011020010040002100102222000202010030000722360011012697530101004004201000001001000001004001000000070006982122131 28724328120410320710118013402041618412311705809134640347818042420519413217418209615342310318220514855318319453708511014809208679184624 09349107011202308641716443912914303222312707929853117013022848516619021614818500522009021825035508113707726723028611820114808058167722 13621219551422838035218626220614319121625227509305920031413814934717320603916817635305545603628124318520019415721419042716208963182548
'''.split()

    def unpack(block):
        # Each block contains 41 triplets and two integer check sums.
        values = [int(block[j:j+3]) for j in range(0, len(block)-11, 3)]
        diff = int(block[-11:-6]) - sum(values)
        moment = int(block[-6:]) - sum((i+1)*v for i, v in enumerate(values))
        if len(values) == 40:
            for j in range(41):
                if moment == (j+1)*diff + sum(values[j:]):
                    values.insert(j, diff)
                    break
        elif len(values) == 42:
            for j, v in enumerate(values):
                if v == -diff and moment == (j+1)*diff - sum(values[j+1:]):
                    values.pop(j)
                    break
        elif diff and 1 <= moment//diff <= 41:
            values[moment//diff-1] += diff
        return values

    rows = [unpack(s) for s in packets]
    key = ''.join(f'{x:03}' for row in rows[::4] for x in row)
    codes = np.array(list(key), int)
    entries = np.array([
        607, 11607, 10607, 608, 507, 21607, 20607, 10608, 609, 0
    ])[codes]
    entries[codes == 9] = [
        508, 407, 407, 407, 11507, 11608, 610, 407, 10507, 11608,
        408, 11608, 11608, 10609, 508, 10609, 408, 407, 611, 407,
        11507, 11507, 11507, 508, 511, 10507, 11608, 11610, 11608, 610,
        11507, 11507, 30607, 31607, 11608, 21507, 30607, 407, 30607, 11608,
        610, 508, 10609, 509, 11507, 11608, 41607, 40608, 11608, 10508,
        30607, 31608, 30608, 11608, 31607, 10507, 10507, 11608, 21507, 20608,
        30607, 508, 10507, 21407, 10507, 21507, 614, 407, 637, 10507
    ]
    a = entries.reshape(40, 123)
    swaps, observed_swap = a//10000, a//1000 % 10
    leaving_rank, entering_rank = a//100 % 10, a % 100
    dist = 1.130710319836035 * (
        np.array([r for i, r in enumerate(rows) if i % 4],
                 dtype=np.float64).reshape(40, 123)/999
    )**2
    dist[13, 15] = .08486532691730221
    dist[13, 31] = .18754677815100057

    at = self.at
    k, experts = 6, 256
    layers, n = swaps.shape
    total = swaps.size
    pairs = k * (experts-k)
    changed = swaps > 0
    hit = changed & (observed_swap == 1)
    deep, high = entering_rank > k+1, leaving_rank < k
    joint, either = high & deep, high | deep
    rare = hit & deep
    count = np.count_nonzero
    words = {6: "six", 8: "eight", 10: "ten", 14: "fourteen"}

    assert count(changed) == 1139 and swaps.sum() == 1238
    assert (count(deep), count(high), count(joint), count(either)) == (252, 152, 10, 394)
    assert count(hit) == 635 and count(rare) == 14
    assert np.argwhere(dist == 0).tolist() == [[1, 45]]
    assert sorted((j+1, i+3) for i, j in np.argwhere(rare)) == [
        (11, 37), (16, 16), (16, 22), (19, 16), (19, 22),
        (27, 13), (29, 8), (48, 38), (49, 35), (64, 28),
        (69, 27), (76, 22), (81, 32), (97, 37)
    ]

    dx, dy = 10/(n-1), 5.8/(layers-1)
    w, h = .44*dx, .41*dy

    def P(p, l, z=0):
        return at(dx*(p-62), dy*(l-22.5), z)

    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def lit(c, normal):
        a = .28 + .72*max(0, np.dot(normal, light)/np.linalg.norm(normal))
        return rgb_to_color(color_to_rgb(c)*a**(1/2.2))

    def mix(c, f):
        return interpolate_color(ManimColor(BG), ManimColor(c), f)

    class Facets(VMobject):
        # Path boundaries are known in advance, including under projection.
        def gen_subpaths_from_points_2d(self, points):
            return points.reshape(-1, self.stride, 3)

    def paths(rows, c, stroke=0, opacity=1):
        v = np.array(rows, float)
        if not stroke:
            v = v[:, :-1]
        a, b = v[:, :-1], v[:, 1:]
        m = Facets()
        m.stride = 4*a.shape[1]
        m.set_points(
            np.stack([a, (2*a+b)/3, (a+2*b)/3, b], axis=2).reshape(-1, 3)
        )
        m.set_fill(c, 0 if stroke else opacity)
        return m.set_stroke(c, stroke, opacity)

    def rect(o, x, y):
        a, b = RIGHT*x, UP*y
        return [o-a-b, o+a-b, o+a+b, o-a+b, o-a-b]

    def line(a, b, c, s=2):
        return Line(a, b, color=c, stroke_width=s)

    def rim(o, x, y, c, s=2):
        return paths([rect(o, x, y)], c, s)

    def halo(m, c):
        return VGroup(glow(m, c, ((5, .26), (10, .11))), m)

    def box(o, x, y, t, c):
        low, top = rect(o-t*OUT, x, y), rect(o, x, y)
        parts = VGroup()
        for i, norm in [(3, LEFT), (1, RIGHT), (0, DOWN)]:
            parts.add(paths(
                [[low[i], low[i+1], top[i+1], top[i], low[i]]],
                lit(c, norm)
            ))
        parts.add(paths([top], lit(c, OUT)))
        return parts

    # Receiving floor, recessed perimeter and directional registration edge.
    floor = box(at(), 5.29, 3.19, .43, mix(GRAY, .22))
    floor.add(
        rim(at(), 5.22, 3.12, mix(GRAY, .62), 1),
        line(at(-5.12, -3.04), at(5.12, -3.04), GOLD, 1.6)
    )
    for x in (-5.18, 5.18):
        floor.add(box(at(x, 0, .09), .055, 3, .12, mix(OLIVE, .57)))
    self.add(floor)
    self.deck.set_stroke(opacity=.085)

    banks, faces = VGroup(), VGroup()
    for j in (3, 4, 5, 0, 1, 2):
        o = at(3.15*(j % 3-1), 2.45*(j//3-.5), .25)
        base = box(o, 1.415, .925, .2, mix(BLUE, .44))
        tiles = [
            rect(o+(u-12)*.108*RIGHT+(v-4.5)*.17*UP, .044, .069)
            for u in range(25) for v in range((experts-k)//25)
        ]
        base.add(paths(tiles, BG), rim(o, 1.41, .92, GRAY, 1))
        lip = o+.885*UP+.11*OUT
        base.add(box(lip, 1.39, .041, .11, CORAL))
        active = VGroup(
            paths(tiles, lit(BLUE, OUT-.22*UP)),
            paths(tiles, INK, .62),
            halo(line(lip-1.37*RIGHT, lip+1.37*RIGHT, CORAL, 3), CORAL)
        )
        for obj in (base, active):
            obj.apply_matrix(
                [[1, 0, 0], [0, 1, 0], [0, .22, 1]],
                about_point=o
            )
        banks.add(base)
        faces.add(active)
    self.add(banks)

    # Concurrent animation windows use fractions of the camera move.
    def window(a, b):
        return squish_rate_func(smooth, a, b)

    def show(m, a=0, b=.13, **kw):
        return FadeIn(m, rate_func=window(a, b), **kw)

    def hide(m, a=0, b=.08, **kw):
        return FadeOut(m, rate_func=window(a, b), **kw)

    def run(end, pose, hold, events, rate=.05):
        phi, theta, x, y, z = pose
        fps = config.frame_rate
        frames = round(hold*fps)
        duration = (round((end-self.now())*fps)-frames)/fps
        theta -= rate*max(0, frames-1)/fps/DEGREES
        self.cam(
            center=at(x, y, z), phi=phi, theta=theta, zoom=1,
            run_time=duration-1e-7, added=events
        )
        if frames:
            self.orbit(rate)
            self.wait(frames/fps-1e-7)
            self.stop_orbit()
        self.until(end)

    def fixed(body, top=True):
        width = 11.05 if top else 12.65
        body.scale(min(1, width/body.width, (1.01 if top else .56)/body.height))
        plate = SurroundingRectangle(
            body, buff=.11, stroke_color=GRAY,
            stroke_width=1 if top else 0, stroke_opacity=.62,
            fill_color=BG, fill_opacity=1
        )
        return self.fixed(
            VGroup(plate, body).move_to((3.15 if top else -3.3)*UP).set_z_index(80)
        )

    def formula(parts, colors):
        m = MathTex(*parts, font_size=42, color=INK)
        terms = [x for x in m if x.family_members_with_points()]
        keys = [i for i, x in enumerate(parts) if x != r"\qquad"]
        for i, obj in zip(keys, terms):
            obj.set_color(colors.get(i, INK))
        return m

    def label(s):
        return Text(s, font_size=32, color=INK)

    card = cap = None

    def replace(body, text):
        nonlocal card, cap
        events = [hide(cap, 0, .05)] if cap is not None else []
        if body is not None:
            if card is not None:
                events.append(hide(card, 0, .05))
            card = fixed(body)
            events.append(show(card, .05, .13))
        cap = fixed(Text(text, font_size=30, color=INK, slant=ITALIC), False)
        return events + [show(cap, .05, .13)]

    def texnum(x):
        return f"{x:,}".replace(",", "{,}")

    # 33. Headline during the dive into the six pitched banks.
    title = Text(
        "Every selected expert\nfaces competition.",
        weight=BOLD, color=INK, font_size=68, line_spacing=.85
    )
    title.scale(min(1, 13/title.width))
    title = self.fixed(VGroup(
        SurroundingRectangle(
            title, buff=.22, stroke_width=0, fill_color=BG, fill_opacity=.86
        ),
        title
    ).set_z_index(90))
    run(
        4.2, (63, -106, -.6, -.45, .8), 0,
        [FadeIn(title, rate_func=lambda t: smooth(min(1, min(t, 1-t)*2.2/.5)))]
    )
    self.remove(title)

    # 34. Six selected experts, each facing 250 excluded experts.
    f14 = formula(
        [
            str(k), r"\times", f"({experts}-{k})", "=",
            texnum(pairs), r"\qquad",
            texnum(pairs)+r"\times"+texnum(total), "=", texnum(pairs*total)
        ],
        {0: CORAL, 2: BLUE, 4: GOLD, 8: GOLD}
    )
    events = replace(
        f14,
        f"This schematic shows {pairs:,} possible exchanges at each of {total:,} decisions."
    )
    ext = VGroup(*f14[-3:])
    f14.remove(*ext)
    self.fixed(ext.set_z_index(81))
    run(
        7.2, (57, -120, -.4, 0, .8), .7,
        events + [
            LaggedStart(
                *(FadeIn(m) for m in faces),
                lag_ratio=.52, rate_func=window(.04, .84)
            ),
            show(ext, .56, .82)
        ], -.05
    )

    # 35. Each wedge follows its own negative normal with shared scales.
    wedges = VGroup()
    ends = []
    for x, g, s, c in [
        (-1.8, .06535911560058594, .6637369487824942, GOLD),
        (1.8, .07481575012207031, .8815820646631716, BLUE)
    ]:
        r = g/s
        a = at(x-15*r, 0, .4)
        b = a+28*g*OUT
        end = a+30*r*RIGHT
        ends.append((a, b, end))
        wedges.add(VGroup(
            paths([[a, b, end, end, a]], c, 0, .62),
            line(a, b, CORAL, 4),
            line(a, end, INK),
            halo(line(b, end, c, 4), c),
            Circle(radius=.078, color=c, stroke_width=3)
            .rotate(PI/2, RIGHT).move_to(end)
        ))

    z = 2.8*dist/dist.max()
    ze = .38*swaps
    ribs = paths(
        [rect(P(62, i), 5+w, h) for i in range(3, 43)],
        mix(OLIVE, .3)
    )
    seam = line(P(92.5, 3), P(92.5, 42), GOLD, 1.5)
    bed = VGroup(ribs, seam)

    def mesh(heights, exchange=False):
        result = VGroup()
        for i in reversed(range(layers)):
            fronts, sides, tops, joins, kept = [], [], [], [], []
            for j, t in enumerate(heights[i]):
                p = P(j+1, i+3)
                a, b, c, d, _ = rect(p, w, h)
                if exchange:
                    v = .32*(k-swaps[i, j])/k
                    u = .32*IN
                    kept.append([
                        a+u, b+u, b+u+v*OUT, a+u+v*OUT, a+u
                    ])
                if t:
                    up = t*OUT
                    fronts.append([a, b, b+up, a+up, a])
                    u, v = (b, c) if exchange else (d, a)
                    sides.append([u, v, v+up, u+up, u])
                    tops.append(rect(p+up, w, h))
                    if exchange:
                        for level in range(1, swaps[i, j]):
                            joins.append([
                                a+.38*level*OUT, b+.38*level*OUT
                            ])
            base = CORAL if exchange else mix(GOLD, .56)
            row = VGroup()
            if kept:
                row.add(paths(kept, mix(OLIVE, .35), 0, .68).set_z_index(1))
            row.add(
                paths(sides, lit(mix(base, .58), RIGHT if exchange else LEFT)),
                paths(fronts, lit(base, DOWN)),
                paths(tops, lit(GOLD if not exchange else CORAL, OUT))
            )
            if joins:
                row.add(paths(joins, BG, 1.3))
            if exchange:
                for surface in row[1:]:
                    surface.set_z_index(2)
            result.add(row)
        return result

    def tiles(mask, height, scale=1):
        return [
            rect(P(j+1, i+3, height[i, j]), w*scale, h*scale)
            for i, j in np.argwhere(mask)
        ]

    minima = mesh(z)
    f15 = formula(
        [
            r"d_{\min}", "=",
            r"\min_{\substack{i\in A(h)\\j\notin A(h)}}", r"d_{ij}"
        ],
        {0: GOLD, 2: OLIVE, 3: GOLD}
    )
    events = replace(
        f15,
        "Extend each pair's local slopes. Keep the smallest estimated movement to a tie."
    )
    pivot = P(16, 16)
    self.remove(*faces)
    self.add(faces)
    original = wedges.copy()

    def extend(m, t):
        u, f = window(.01, .36)(t), window(.48, .78)(t)
        m.become(original)
        for obj, (a, b, q) in zip(m, ends):
            x, y = a+u*(q-a), b+u*(q-b)
            obj[0].set_points_as_corners([a, b, y, x])
            obj[1].set_stroke(opacity=min(1, 8*u))
            obj[2].set_points_as_corners([a, x])
            for edge in obj[3].family_members_with_points():
                edge.set_points_as_corners([b, y])
            obj[4].set_stroke(opacity=window(.27, .36)(t))
        m.scale(1-.999*f, about_point=pivot)

    self.add(wedges)
    run(
        10.6, (65, -136, -.8, -.25, .85), .8,
        events + [
            hide(ext, 0, .05),
            UpdateFromAlphaFunc(wedges, extend, rate_func=linear),
            hide(banks, .39, .76, scale=.02, target_position=pivot),
            hide(faces, .39, .76, scale=.02, target_position=pivot),
            show(bed, .63, .8),
            LaggedStart(
                *(FadeIn(r, shift=.25*OUT) for r in minima),
                lag_ratio=.08, rate_func=window(.64, 1)
            )
        ], -.05
    )
    self.remove(wedges)

    # 36. Two verification reflections follow the same measured coordinates.
    events = replace(
        None,
        "NumPy independently verified every minimizing pair and distance from the GPU Gram-matrix calculation."
    )
    for a, c in [(0, GOLD), (.43, INK)]:
        rays = [
            paths([p[:2] for p in tiles(np.indices(z.shape)[0] == i, z)], c, 4)
            for i in reversed(range(layers))
        ]
        events.append(LaggedStart(
            *(ShowPassingFlash(m, time_width=1.5) for m in rays),
            lag_ratio=.16, rate_func=window(a, a+.57)
        ))
    run(13.8, (63, -148, .15, -.15, .75), .8, events, -.065)

    # 37. Coincident score edges share a datum independent of their support.
    i, j = np.argwhere(dist == 0)[0]
    origin = P(j+1, i+3)

    def detail(o, p, tie):
        a, b = (1.26, .67) if tie else (.95, .86)
        g = VGroup(
            line(o, p, GOLD),
            rim(o, w, h, GOLD, 3),
            box(p, a, b, .12, mix(GRAY, .33))
        )
        if tie:
            g.add(halo(rim(p, a, b, OLIVE, 4), OLIVE))
            for c, s in [(CORAL, 12), (BLUE, 5)]:
                g.add(line(p-a*RIGHT, p+a*RIGHT, c, s))
        else:
            g.add(
                halo(rim(p, a, b, BLUE, 5), BLUE),
                halo(rim(p, .66*a, .66*b, CORAL, 5), CORAL),
                line(p+b*UP, p+.83*b*UP, BLUE, 5)
            )
        return g.set_z_index(15)

    tie = detail(origin, origin+2*OUT+.17*DOWN, True)
    events = replace(
        label(f"Position {j+1} · Layer {i+3} · Recorded gap = {dist[i,j]:g}"),
        "The engine's recorded order resolved this exact tie for sixth place."
    )
    run(
        16.6, (68, -136, -1.3, -1.75, .45), .8,
        events + [
            show(tie, .14, .79, scale=.04, target_position=origin),
            dim(minima, .38)
        ]
    )

    # 38. Three challenger categories at their measured locations.
    ranks = [
        entering_rank == k+2,
        entering_rank == k+3,
        entering_rank > k+3
    ]

    def marks(height):
        result = []
        for num, mask in enumerate(ranks, 1):
            loops = tiles(mask, height)
            for i, j in np.argwhere(mask):
                v = P(j+1, i+3, height[i, j])+h*UP
                for t in range(num):
                    a = v+(t-(num-1)/2)*w*.65*RIGHT
                    loops.append([a, a+.45*h*DOWN, a, a, a])
            result.append(paths(loops, BLUE, 2.55))
        return result + [paths(tiles(high, height, .62), CORAL, 2.4)]

    rims = marks(z)
    D, H, J, U = map(count, (deep, high, joint, either))
    e, f, g = map(count, ranks)
    events = replace(
        label(f"Challenger below seventh · {D} / {total:,} ≈ {D/total:.2%}"),
        f"Among {D} deeper challengers, {e} ranked eighth, {f} ninth and {words[g]} lower."
    )
    run(
        20, (55, -121, -.3, .1, .8), .8,
        events + [
            hide(tie, 0, .28, scale=.04, target_position=origin),
            dim(minima, .86),
            LaggedStart(
                *(FadeIn(m) for m in rims[:3]),
                lag_ratio=.78, rate_func=window(.19, .96)
            )
        ]
    )

    # 39. The double-rimmed cell at position 32, layer 16.
    corner = P(32, 16, z[13, 31])
    twin = detail(corner, corner+1.6*OUT+.9*DOWN, False)
    union = formula(
        [str(D), "+", str(H), "-", str(J), "=", str(U)],
        {0: BLUE, 2: CORAL, 4: GOLD, 6: GOLD}
    )
    events = replace(
        union,
        f"An incumbent above sixth appeared {H} times. {words[J].title()} decisions belong to both groups."
    )

    def flash(m, c, a, b):
        halo_m = self.fixed(glow(m, c).set_z_index(82))
        return ShowPassingFlash(
            halo_m, rate_func=window(a, b), time_width=1
        )

    events += [
        flash(union[j], c, a, a+.36)
        for j, c, a in [(0, BLUE, .1), (2, CORAL, .22), (4, GOLD, .61)]
    ]
    result = VGroup(*union[-2:])
    union.remove(*result)
    self.fixed(result.set_z_index(81))
    run(
        23, (62, -108, .2, .45, .85), .8,
        events + [
            show(rims[-1], .06, .5),
            show(twin, .36, .78, scale=.04, target_position=corner)
        ]
    )

    # 40. Illuminate each union member once, starting with the intersection.
    events = replace(
        None,
        f"The closest estimated contest differed from sixth against seventh on {U} of {total:,} decisions."
    )
    union_light = [
        paths(tiles(mask, z), GOLD, 2, .97).set_fill(INK, .85)
        for mask in [joint, either & ~joint]
    ]
    run(
        26, (52, -95, 0, .05, .7), .8,
        events + [
            hide(twin, 0, .29, scale=.04, target_position=corner),
            show(union_light[0], .12, .36),
            show(union_light[1], .36, .78),
            show(result, .56, .79)
        ], .076
    )

    # 41. Sweep the population in physical layer order.
    exchange = mesh(ze, True)
    new_rims = marks(ze)

    def layer(l):
        return f"Layer {l} · {count(changed[l-3])} of {n} sets changed"

    events = replace(
        label(layer(4)),
        f"Layer 4 changed {words[count(changed[1])]} of {n} sets. Layer 38 changed {count(changed[35])} of {n}."
    )
    early = card
    events[-2] = FadeIn(
        early,
        rate_func=lambda t: window(.05, .13)(t)*(1-window(.59, .65)(t))
    )
    events.append(hide(result, 0, .05))
    card = fixed(label(layer(38)))
    events.append(show(card, .65, .72))
    for i in reversed(range(layers)):
        a = .02+.70*i/(layers-1)
        events.extend([
            hide(minima[-i-1], a, a+.24),
            show(exchange[-i-1], a, a+.24)
        ])
    for old, new in zip(rims, new_rims):
        events.append(Transform(old.set_z_index(3), new.set_z_index(3)))
    for m in union_light:
        events.append(hide(m, 0, .2))
    run(28.8, (66, -82, .55, .65, .75), .7, events)
    self.remove(early)

    # 42. One enclosing rim per changed selection, one segment per replacement.
    l = 37
    idx = l-3
    sets, slots = count(changed[idx]), swaps[idx].sum()
    events = replace(
        label(f"Layer {l} · {sets} changed sets · {slots} replacements"),
        f"Layer {l} had {sets} changed sets across {n} positions, containing {slots} replacements."
    )
    focus = changed & (np.arange(layers)[:, None] == idx)
    edges = paths(tiles(changed, ze), GOLD, 1, .62).set_z_index(3)
    strip = VGroup(
        exchange[-idx-1].copy(),
        rim(P(62, l), 5+w, dy*.49, GOLD, 2),
        paths(tiles(focus, ze), INK, 2.2)
    )
    strip.set_z_index(4)
    other = VGroup(*exchange)
    run(
        31.4, (69, -71, .3, 1.85, .65), .7,
        events + [
            dim(other, .3),
            show(edges, .05, .46),
            show(strip, .15, .62)
        ]
    )

    # 43. Measured exchanges of the minimizing pair.
    success, subset = count(hit), count(rare)
    audit = formula(
        [
            r"\frac{"+str(success)+"}{"+texnum(count(changed))+"}",
            r"\;\text{changed sets}",
            r"\qquad",
            str(subset),
            r"\;\text{with entering rank}>"+str(k+1)
        ],
        {0: GOLD, 3: BLUE}
    )
    events = replace(
        audit,
        f"The closest estimated pair exchanged {success} times, including {words[subset]} entrants below seventh."
    )
    events += [hide(m, 0, .26) for m in [*rims, edges, strip]]
    events.append(dim(other, .74))
    events.append(show(
        paths(tiles(hit, ze, .83), INK, 1.9).set_fill(GOLD, 1).set_z_index(4),
        .21, .65
    ))
    selected = P(16, 16, ze[13, 15])
    markers = []
    for i, j in sorted(
        np.argwhere(rare),
        key=lambda ij: (ij[0] == 13 and ij[1] == 15, -ij[0])
    ):
        v = P(j+1, i+3, ze[i, j])
        markers.append(halo(rim(v, w, h, BLUE, 4), BLUE).set_z_index(5))
    last = rim(selected, 3*w, 3*h, BLUE, 2).set_z_index(5)
    run(
        34.2, (58, -83, -1.25, -.3, .8), .8,
        events + [
            LaggedStart(
                *(FadeIn(m) for m in markers),
                lag_ratio=.29, rate_func=window(.55, .98)
            ),
            show(last, .91, 1)
        ], -.05
    )

    # 44. Return overhead with one frame of clearance before the kit handoff.
    self.cam(
        center=at(), phi=0, theta=-90, zoom=1,
        run_time=34.8-self.now()-1/config.frame_rate-1e-7,
        added=[FadeOut(card), FadeOut(cap)]
    )
    self.until(34.8-1/config.frame_rate)


# ----------------------------------------------------------------------
# Act 5: A larger gap can close sooner. (38 s)
# ----------------------------------------------------------------------
def act_05(self):
    at = self.at
    ids = (30, 179)
    colors = (GOLD, BLUE)
    gaps = np.array([0.06535911560058594, 0.07481575012207031])
    norms = np.array([0.6637369487824942, 0.8815820646631716])
    distances = gaps / norms

    # Independent FP64 line searches from recorded inputs and FP32 weights.
    # Columns give gap, norm, tangent estimate and nonlinear tie.
    check = np.array([
        [0.06536893747050776, 0.6636882921623444,
         0.09849343169446464, 0.09786288222750095],
        [0.07495154180430319, 0.8814347708810426,
         0.08503356604526163, 0.08364258638766872],
    ])
    tangent_checks = check[:, 0] / check[:, 1]

    rows = np.array([
        [-1.2494195943303399, -1.2229309577596905,
         -0.0631267839765771, 9.8434476852417],
        [-1.0022561672732637, 2.541022170165786,
         -0.058340658849211906, 9.711394309997559],
    ])
    z = rows[:, 0]
    slopes = rows[:, 1:3]
    activation = np.sqrt(np.logaddexp(0, z))
    scores = activation + rows[:, 3]
    gradients = slopes / (2 * activation * (1 + np.exp(-z)))[:, None]
    G = gradients[0] - gradients[1]
    gap = scores[0] - scores[1]
    normal = -G / np.linalg.norm(G)
    side = np.array([-normal[1], normal[0]])
    foot = -gap * G / (G @ G)

    def window(a, b):
        return lambda t: smooth(np.clip((t - a) / (b - a), 0, 1))

    def sweep(end, move, phi, theta, center, *animations, rate=0.05):
        hold = end - self.now() - move
        self.cam(
            at(*center), phi, theta - rate * hold / DEGREES,
            1, move, animations
        )
        self.orbit(rate)
        # Absorb fractional frames on the draft clock.
        self.wait(end - self.now() - 1e-7)
        self.stop_orbit()
        self.until(end)

    def formula(parts, tint):
        f = MathTex(*parts, font_size=48, color=INK)
        logical = list(f)
        if len(logical) < len(parts):
            logical.insert(parts.index(r"\qquad"), None)
        for i, color in tint.items():
            logical[i].set_color(color)
        return f

    caption = card = None

    def titles(line="", body=None, delay=0.08, finish=0.21):
        nonlocal caption, card
        changes = []
        keep = body is not None and card is not None and card[1] is body

        if caption is not None:
            changes.append(FadeOut(caption, rate_func=window(0, delay)))
            caption = None

        if card is not None and not keep:
            changes.append(FadeOut(card, rate_func=window(0, delay)))
            card = None

        if line:
            text = Text(line, font_size=30, slant=ITALIC, color=INK)
            if text.width > 12.65:
                text.scale_to_fit_width(12.65)
            text.move_to(3.3 * DOWN)
            group = VGroup(
                SurroundingRectangle(
                    text, buff=0.15, stroke_width=0,
                    fill_color=BG, fill_opacity=0.94
                ),
                text,
            )
            caption = self.fixed(group.set_z_index(20))
            changes.append(FadeIn(caption, rate_func=window(delay, finish)))

        if body is not None and not keep:
            body.scale(min(1, 11.1 / body.width, 0.98 / body.height))
            plate = Rectangle(
                width=body.width + 0.26,
                height=body.height + 0.26,
                stroke_color=GRAY,
                stroke_width=1,
                stroke_opacity=0.55,
                fill_color=BG,
                fill_opacity=1,
            )
            body.move_to(3.15 * UP)
            plate.move_to(3.15 * UP)
            card = self.fixed(VGroup(plate, body).set_z_index(20))
            changes.append(FadeIn(card, rate_func=window(delay, finish)))

        return changes

    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def face(points, color, opacity=1, edge=0):
        a, b, c = points[:3]
        n = np.cross(b - a, c - a)
        gain = 0.28 + 0.72 * max(0, n @ light / np.linalg.norm(n))
        rgb = ManimColor(color).to_rgb()
        lit = ManimColor(np.power(rgb ** 2.2 * gain, 1 / 2.2))
        return Polygon(
            *points,
            fill_color=lit,
            fill_opacity=opacity,
            stroke_width=edge,
            stroke_color=color,
            stroke_opacity=0.5,
        )

    def line(a, b, color=GRAY, width=2, alpha=1):
        return Line(
            a, b, color=color,
            stroke_width=width, stroke_opacity=alpha
        )

    def rim(a, b, color):
        return VGroup(
            line(a, b, color, 12, 0.1),
            line(a, b, color, 5, 0.25),
            line(a, b, color, 2.4),
        )

    def solid(front, depth, color):
        back = [p + depth * UP for p in front]
        faces = VGroup()
        # Only the upper, left and front faces can turn toward these shots.
        for i in range(len(front) - 2, len(front)):
            j = (i + 1) % len(front)
            faces.add(face([front[i], back[i], back[j], front[j]], color))
        faces.add(face(front, color))
        return faces

    # 45. Recessed bevels around the common zero plane.
    def boundary(x, y, h):
        return [
            at(s * x, t * y, h)
            for s, t in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]

    inner = boundary(5.55, 2.7, 0)
    outer = boundary(5.81, 2.96, -0.4)
    stage = VGroup(face(inner, GRAY, 0.075))

    for k in range(4):
        stage.add(face(
            [outer[k - 1], outer[k], inner[k], inner[k - 1]],
            GRAY, 0.26
        ))

    stage.add(line(inner[0], inner[1], GOLD, 1.5, 0.65))
    rib = interpolate_color(ManimColor(BG), ManimColor(GRAY), 0.29)

    for x in (-5.55, 5.55):
        for y in np.linspace(-2.25, 2.25, 7):
            h = 0.46 * (1 - abs(y) / 3)
            stage.add(solid([
                at(x - 0.31, y, 0),
                at(x + 0.31, y, 0),
                at(x + 0.31, y, h),
                at(x - 0.31, y, h),
            ], 0.14, rib))

    bridges = VGroup()
    for x, g, color in zip((-1.6, 1.6), gaps, colors):
        lo = 2.3 - 22 * g
        a, b = at(x, -2.2, lo), at(x, -2.2, 2.3)
        bridges.add(
            solid([
                a - 0.13 * RIGHT,
                a + 0.13 * RIGHT,
                b + 0.13 * RIGHT,
                b - 0.13 * RIGHT,
            ], 4.4, color),
            rim(a, b, color),
            rim(b, b + 4.4 * UP, GOLD),
        )

    self.add(stage, bridges)

    words = Text(
        "A larger gap\ncan close sooner.",
        weight=BOLD, color=INK, font_size=76
    )
    head = self.fixed(VGroup(
        SurroundingRectangle(
            words, buff=0.26, stroke_width=0,
            fill_color=BG, fill_opacity=0.79
        ),
        words,
    ))

    self.cam(at(-0.4, -0.4, 0.8), 63, -100, 1, 0.5, [FadeIn(head)])
    self.orbit(-0.05)
    self.wait(1.2)
    self.stop_orbit()
    self.cam(
        at(-0.35, -0.35, 0.8), 63, -106, 1,
        4.2 - self.now() - 1e-7, [FadeOut(head)]
    )
    self.until(4.2)

    # 46–47. A common datum and the same physical step for both tangent planes.
    def score(i, p, tangent):
        if tangent:
            return scores[i] + gradients[i] @ p
        return np.sqrt(
            np.logaddexp(0, z[i] + slopes[i] @ p)
        ) + rows[i, 3]

    rs = np.linspace(-0.055, 0.135, 15)
    qs = np.linspace(-0.09, 0.09, 11)
    corners = [
        np.array([rs[u], qs[v]])
        for u, v in [(0, 0), (-1, 0), (-1, -1), (0, -1)]
    ]
    heights = [
        score(i, p, t)
        for i in range(2)
        for p in corners
        for t in (True, False)
    ]

    def point(i, p, tangent=True):
        h = 0.25 + 2.6 * (score(i, p, tangent) - min(heights)) / np.ptp(heights)
        return at(25 * (p[0] - 0.04), 25 * p[1], h)

    # Painter order of the small translucent facets along the oblique view.
    view = np.array([
        np.cos(-131 * DEGREES),
        np.sin(-131 * DEGREES),
        1 / np.tan(62 * DEGREES),
    ])

    def patch(i, color):
        grid = [[point(i, (r, q), False) for q in qs] for r in rs]
        tiles = VGroup(*(
            face(
                [a[j], b[j], b[j + 1], a[j + 1]],
                color, 0.68, 0.75
            )
            for a, b in zip(grid, grid[1:])
            for j in range(10)
        ))

        for tile in tiles:
            tile.set_z_index(6 + (tile.get_center() - self.S) @ view)

        plane = Polygon(
            *(point(i, p) for p in corners),
            color=color, stroke_width=2.5
        )
        plane.add(
            line(point(i, (rs[0], 0)), point(i, (rs[-1], 0)), INK, 1.6),
            line(point(i, (0, qs[0])), point(i, (0, qs[-1])), INK, 1.6),
            Dot(point(i, (0, 0)), radius=0.09, color=INK),
        )
        return tiles, plane.set_z_index(11)

    coral, ct = patch(0, CORAL)
    blue, bt = patch(1, BLUE)
    step = np.array([0.022, -0.024])
    marker = Circle(
        radius=0.18, color=INK, stroke_width=3
    ).move_to(point(0, step)).set_z_index(14)

    f18 = formula([
        r"g_i",
        r"=",
        r"\operatorname{sigmoid}(z_i)",
        r"\,w_i",
        r"\,/\,",
        r"\bigl(2\sqrt{\operatorname{softplus}(z_i)}\bigr)",
    ], {0: BLUE, 2: BLUE, 3: OLIVE, 5: BLUE})

    changes = titles(
        "A gradient measures local score response. The fixed bias contributes no slope.",
        f18,
    )
    lights = [
        self.fixed(glow(f18[i], BLUE).set_z_index(21))
        for i in (2, 5)
    ]

    sweep(
        7.8, 2.7, 66, -123, (-0.85, 0, 1),
        FadeOut(bridges, shift=DOWN, rate_func=window(0, 0.27)),
        FadeIn(coral, shift=1.2 * OUT, rate_func=window(0.1, 0.5)),
        FadeIn(ct, rate_func=window(0.32, 0.55)),
        FadeIn(
            marker,
            shift=point(0, step) - point(0, (0, 0)),
            rate_func=window(0.4, 0.9),
        ),
        *changes,
        *(
            FadeIn(
                m,
                rate_func=lambda t, a=a: there_and_back(window(a, a + 0.42)(t)),
            )
            for m, a in zip(lights, (0.12, 0.56))
        ),
        rate=-0.05,
    )
    self.remove(*lights)

    f19 = formula([
        r"\Delta s_{ij}(h+\delta)",
        r"\approx",
        r"(s_i-s_j)",
        r"+",
        r"(g_i-g_j)",
        r"\cdot\delta",
    ], {0: GOLD, 2: CORAL, 4: GOLD, 5: CORAL})

    origin = at(-1.35, -2.63, 0.56)
    tips = [origin + 3.1 * np.r_[v, 0] for v in gradients]

    def arrow(a, b, c):
        return Arrow(
            a, b, buff=0, color=c,
            stroke_width=4, tip_length=0.18
        )

    arrows = VGroup(
        arrow(origin, tips[0], CORAL),
        arrow(origin, tips[1], BLUE),
        arrow(tips[1], tips[0], GOLD),
    )
    for a in arrows[:2]:
        a.set_stroke(width=8, family=False)
    arrows[2].set_stroke(width=2, family=False)
    arrows.set_z_index(12)

    interval = rim(
        point(1, step), point(0, step), GOLD
    ).set_z_index(13)
    target = np.array([0.061, -0.042])
    move = window(0.27, 0.96)

    def measure(m, t):
        p = step + move(t) * (target - step)
        for stroke, opacity in zip(m, (0.1, 0.25, 1)):
            stroke.put_start_and_end_on(point(1, p), point(0, p))
            stroke.set_stroke(opacity=opacity * window(0.18, 0.38)(t))

    self.add(interval)
    sweep(
        11, 2.4, 59, -139, (-0.2, 0.2, 0.9),
        FadeIn(blue, shift=OUT, rate_func=window(0, 0.4)),
        FadeIn(bt, rate_func=window(0.2, 0.48)),
        marker.animate(rate_func=move).move_to(point(0, target)),
        UpdateFromAlphaFunc(interval, measure, rate_func=linear),
        LaggedStart(*(GrowArrow(a) for a in arrows), lag_ratio=0.6),
        *titles(
            "Both scores respond to one movement. Subtract their responses to track the gap.",
            f19,
        ),
        rate=-0.05,
    )

    # 48. Signed tangent height above zero. The circle is a trial construction.
    def base(p):
        return at(25 * (p[0] - 0.04), 25 * p[1], 0.42)

    def panel(p):
        return base(p) + 18 * (gap + G @ p) * OUT

    start = np.zeros(2)
    zero = [base(foot + s * side) for s in (-0.09, 0.09)]
    field = VGroup(
        face([panel(p) for p in corners], GOLD, 0.37, 2),
        rim(*zero, BLUE),
        line(base(start), panel(start), CORAL, 4),
    )

    def trial(angle):
        return 0.045 * (
            np.cos(angle) * normal + np.sin(angle) * side
        )

    angles = np.linspace(0, TAU, 65)
    contour = VMobject(color=GOLD, stroke_width=1.5, stroke_opacity=0.72)
    contour.set_points_as_corners([panel(trial(a)) for a in angles])
    field.add(
        contour,
        Circle(
            radius=25 * 0.045, color=GRAY, stroke_width=2
        ).move_to(base(start)),
    )

    rays = VGroup(*(
        line(base(start), base(trial(a)), GRAY, 1.4, 0.7)
        for a in np.arange(12) * PI / 6
    ))

    def pointer(t):
        p = trial((1 - window(0.26, 0.77)(t)) * PI / 2)
        return VGroup(
            arrow(base(start), base(p), BLUE),
            line(base(p), panel(p), GOLD, 3),
            line(panel(start), panel(p), INK, 3),
            Dot(panel(p), radius=0.085, color=INK),
        ).set_z_index(2).set_opacity(window(0.13, 0.27)(t))

    hand = pointer(0)
    square = VMobject(color=INK, stroke_width=2).set_points_as_corners([
        base(foot + 0.012 * v)
        for v in (-normal, side - normal, side)
    ])
    path = VGroup(
        rim(base(trial(0)), base(foot), BLUE),
        square,
        line(panel(trial(0)), base(foot), INK, 3),
    )

    f20 = formula([
        r"u_{ij}",
        r"=",
        r"-",
        r"\frac{g_i-g_j}{\lVert g_i-g_j\rVert_2}",
    ], {0: BLUE, 2: GOLD, 3: OLIVE})

    self.add(hand)
    sweep(
        14.6, 2.7, 64, -121, (0.15, 0, 0.8),
        FadeOut(
            VGroup(coral, blue, ct, bt, marker, interval, arrows),
            rate_func=window(0, 0.28),
        ),
        FadeIn(field, rate_func=window(0.05, 0.32)),
        LaggedStart(
            *(Create(ray) for ray in rays),
            lag_ratio=0.12,
            rate_func=window(0.12, 0.52),
        ),
        UpdateFromAlphaFunc(
            hand, lambda m, t: m.become(pointer(t)), rate_func=linear
        ),
        FadeIn(path, rate_func=window(0.77, 1)),
        *titles(
            "Equal steps close the gap fastest against its gradient, perpendicular to local equality.",
            f20,
        ),
    )

    # 49–51. Only the floor expression participates in the optical zoom.
    self.cam(self.S, 0, -90, 1, 1, [
        FadeOut(field, shift=2 * UP),
        FadeOut(VGroup(rays, hand, path), shift=2 * DOWN),
        *titles(delay=0.35),
    ])

    f21 = formula([
        r"d_{ij}",
        r"\approx",
        r"(s_i-s_j)",
        r"\,/\,",
        r"\lVert",
        r"g_i-g_j",
        r"\rVert_2",
    ], {0: GOLD, 2: CORAL, 5: GOLD}).scale_to_fit_width(8.7).move_to(self.S)

    focus = f21[5]
    halo = glow(
        focus, GOLD, ((5, 0.30), (10, 0.15), (17, 0.065))
    ).shift(0.01 * OUT)
    f21.set_z_index(3)

    self.play(
        FadeIn(f21),
        *titles(
            "Divide the score gap by its fastest local closing rate to estimate input distance.",
            delay=0, finish=0.7,
        ),
        run_time=1.1,
    )
    self.until(17.4)

    rest = [f21[i] for i in range(7) if i != 5]

    self.zoom_to(
        focus, zoom=3.0, run_time=3.6,
        added=[
            *(dim(m, 0.20) for m in rest),
            FadeIn(halo),
            *titles(
                "The gap closes according to how differently the two scores respond."
            ),
        ],
    )
    self.wait(1.4)
    self.until(22.4)

    self.pull_back(
        run_time=1.2,
        added=[
            *(dim(m, 1) for m in rest),
            FadeOut(halo),
            *titles(
                "The shortest local estimate is a Euclidean distance in normalized input space."
            ),
        ],
    )
    self.wait(0.6)
    self.until(24.2)

    # 52–53. Equal distances along separate pair normals.
    def track(i, r=0, y=0):
        return at(-3.85 + 72 * r, (2 * i - 1) * 1.05 + y, 0.32)

    def top(i, r, y=0):
        return track(i, r, y) + 25 * (gaps[i] - r * norms[i]) * OUT

    rails, wedges, rings, diamonds, ticks = [VGroup() for _ in range(5)]
    parts, tint = [], {}

    for i, (expert, c, d) in enumerate(zip(ids, colors, distances)):
        a, b = track(i, 0, -0.19), track(i, d, -0.19)
        high = top(i, 0, -0.19)

        rails.add(line(
            track(i), track(i, max(distances) * 1.09),
            c, 3, 0.65
        ))
        for r in np.arange(0, max(distances) * 1.09, 0.01):
            rails.add(line(
                track(i, r, -0.34), track(i, r, 0.34),
                GRAY, 1, 0.48
            ))

        wedges.add(VGroup(
            solid([a, b, high], 0.38, c),
            rim(high, b, c),
            line(a, high, INK, 2),
            line(high, high + 0.38 * UP, c, 3),
        ))

        # The gold track is nearer throughout the camera sweep.
        for r in np.arange(0.01, d, 0.01):
            wedges[i].add(
                line(
                    track(i, r, -0.19), top(i, r, -0.19),
                    BG, 1.2, 0.33
                ),
                line(
                    top(i, r, -0.19), top(i, r, 0.19),
                    INK, 1.1, 0.58
                ),
            )
        wedges[i].set_z_index(3 - i)

        ring = Circle(radius=0.155, color=c, stroke_width=3.5)
        diamond = Square(
            side_length=0.22, color=c, stroke_width=3
        ).rotate(PI / 4)

        for m in (ring, diamond):
            m.rotate(PI / 3, RIGHT).rotate(-PI / 5, OUT)

        rings.add(ring.move_to(track(i, d)))
        diamonds.add(diamond.move_to(track(i, tangent_checks[i], 0.54)))
        toe = track(i, check[i, 3], -0.54)
        ticks.add(rim(toe, toe + 0.54 * OUT, INK))

        if i:
            parts.append(r"\qquad")
        parts.extend([
            rf"d_{{100,{expert}}}",
            r"\approx",
            rf"\frac{{{gaps[i]:.5f}}}{{{norms[i]:.5f}}}",
            r"\approx",
            f"{d:.5f}",
        ])
        tint.update({6 * i + j: c for j in (0, 2, 4)})

    for markers in (rings, diamonds, ticks):
        markers.set_z_index(5)

    self.cam(at(-0.24, 0, 0.55), 66, -98, 1, 0.6, [
        FadeOut(f21, rate_func=window(0, 0.35)),
        FadeIn(rails, rate_func=window(0.36, 1)),
        *titles(
            f"Expert {ids[0]} starts closer in score. Its gap closes more slowly.",
            formula(parts[:5], {j: GOLD for j in (0, 2, 4)}),
            0.36, 0.98,
        ),
    ])

    rings[0].move_to(top(0, 0))
    self.add(rings[0])

    sweep(
        27.4, 1.9, 66, -109, (-0.45, 0, 0.7),
        FadeIn(wedges[0], shift=OUT, rate_func=window(0, 0.55)),
        rings[0].animate(
            rate_func=window(0.33, 1)
        ).move_to(track(0, distances[0])),
        rate=-0.05,
    )

    def cursor(t):
        r = window(0.24, 0.99)(t) * max(distances)
        bars = VGroup(line(
            track(0, r, -0.32), track(1, r, 0.32),
            INK, 1.4, 0.75
        ))
        for i, d in enumerate(distances):
            p = top(i, min(r, d), -0.19)
            bars.add(line(p, p + 0.38 * UP, INK, 4))
        return bars.set_z_index(6)

    bar = cursor(0)
    self.add(bar)

    sweep(
        30.6, 2.3, 56, -124, (0.65, 0.15, 0.75),
        FadeIn(wedges[1], shift=OUT, rate_func=window(0, 0.3)),
        UpdateFromAlphaFunc(
            bar, lambda m, t: m.become(cursor(t)), rate_func=linear
        ),
        FadeIn(
            rings[1],
            rate_func=lambda t: window(distances[1], distances[0])(
                window(0.24, 0.99)(t) * max(distances)
            ),
        ),
        *titles(
            f"Expert {ids[1]} starts farther behind yet reaches its estimated tie sooner.",
            formula(parts, tint),
        ),
        rate=-0.05,
    )

    # 54–56. Only the supplied nonlinear crossings are known on both lines.
    f23 = formula([
        rf"r_{{100,{ids[0]}}}",
        r"\approx",
        f"{check[0, 3]:.5f}",
        r"\qquad",
        rf"r_{{100,{ids[1]}}}",
        r"\approx",
        f"{check[1, 3]:.5f}",
    ], {0: GOLD, 2: GOLD, 4: BLUE, 6: BLUE})

    sweep(
        34, 2.5, 68, -138, (1.25, 0, 0.6),
        FadeOut(bar, rate_func=window(0, 0.14)),
        FadeIn(diamonds, rate_func=window(0.15, 0.47)),
        FadeIn(ticks, shift=0.3 * IN, rate_func=window(0.53, 0.88)),
        *titles(
            "Recomputed float64 scores confirm the ordering along each pair's own tested direction.",
            f23,
        ),
        rate=-0.05,
    )

    sweep(
        36.2, 1.5, 58, -128, (0.3, 0.1, 0.6),
        *titles(
            "A tie along one line leaves the globally shortest nonlinear journey unproven.",
            f23,
        ),
        rate=0.079,
    )

    self.cam(
        self.S, 0, -90, 1,
        36.8 - self.now() - 1e-7,
        titles(delay=0.75),
    )
    self.until(36.8)


# ----------------------------------------------------------------------
# Act 6: Shorter distances tend to reveal more changes. (30 s)
# ----------------------------------------------------------------------
def act_06(self):
    # Exact sufficient statistics from the supplied geometry.csv.
    # Each row contains a 123-bit change mask followed by twice the
    # within-layer comparison credit for margin67, d67 and dmin.
    rows = """
7415591681680772562944 1924 1908 1908
5316911983139668213981746329498689536 1304 1306 1306
335562642793693304867170362242146312 2968 2976 2974
332956041160048520627452792526602258 2426 2496 2494
19947324448596409648422932 2678 2700 2698
680984915523385729395431055376 3700 3794 3802
464229931255491570490728593 2592 2728 2726
664613998008514833653710152802512904 2444 2444 2444
5981525982598889290416043771078149128 2536 2552 2556
41539053259439038936610741380448256 2558 2688 2688
309485028304119049798844928 1924 1920 1924
706476892574096610654917638450808832 3556 3614 3612
1654326208210419577152957887909124 5012 5058 5054
5318534630417344727112247605262263304 4106 4152 4172
333012018216706938976672389483881728 4382 4460 4460
5649594221557583410850090572593922304 4140 4284 4288
1299381557009430009019334654040064 3420 3516 3520
5981536129820577666981471149684515848 4120 4162 4166
41538374868586793616444963233759744 3272 3320 3316
52582166709402328656948195718643712 3620 3648 3666
723788344226793630451886230462579720 5088 5424 5424
5894600050019108003609976873701376 2932 3078 3074
1344815686904142248132279721243476032 3818 4010 4010
2713698045781288488532833888305023280 5052 5108 5108
2658469683187877863599781902858290952 4582 4764 4772
88281565263987314306237918322475528 4481 4726 4716
706330160950889494986194973210043392 4836 4888 4892
136594918119785146790223669029564416 4844 5300 5298
1350721012447933455522126590982755840 4778 4882 4880
6731906723014607175195208483757785360 4864 5048 5050
5400041023487757290710861235482272768 4864 5074 5074
5394928831698373798600979467708163592 4388 4798 4792
2658466529883303722718049697234482184 4142 4276 4274
6667406739812066553939610168913027072 4794 4804 4808
62603021462461557262619267257660420 4996 5282 5290
7976275069088536688860660231851468296 5326 5346 5372
5318303554981277111266164942372705280 5268 5492 5430
6664424619350902774110391261578419752 5336 5200 5260
143245451550119024265787953577761 5380 5414 5396
1334502851489984677352042602164180496 4774 4996 5006
"""

    # Additional swaps at zero-based layer-major record indices.
    # Repetition preserves the measured replacement multiplicity.
    extra = [
        1254, 1494, 1548, 1745, 1862, 1899, 2411, 2440, 2516, 2545,
        2563, 2563, 2724, 2781, 2967, 2970, 2970, 2978, 3046, 3047,
        3055, 3055, 3093, 3097, 3101, 3111, 3129, 3131, 3131, 3178,
        3216, 3335, 3339, 3343, 3347, 3387, 3547, 3582, 3598, 3615,
        3621, 3632, 3670, 3670, 3670, 3713, 3760, 3793, 3850, 3916,
        3916, 3916, 3950, 4025, 4073, 4083, 4162, 4162, 4181, 4192,
        4192, 4196, 4196, 4197, 4205, 4211, 4254, 4257, 4285, 4285,
        4287, 4318, 4319, 4323, 4328, 4330, 4380, 4398, 4408, 4438,
        4438, 4443, 4476, 4504, 4517, 4574, 4621, 4640, 4689, 4696,
        4698, 4722, 4738, 4747, 4809, 4812, 4863, 4871, 4874
    ]

    # Stable ascending rank outcomes, packed in consecutive 123-bit words.
    # Columns are pooled gap, d67, dmin, and the concatenated prompt
    # and continuation dmin orderings. The least significant bit comes first.
    fields = """
7253635718850799159349312498884941919 7736353249702719834713775025601572303 7736353249702719834713775025601572303 435401057718267055610751839152486119
1236089312864587624731620860432398942 3784390799879307991747539890939460046 3784390799879307991747539890939460046 7018611594316744055187276123615186128
1218629668834468398296523262522151886 3310599352627844630817766318587976608 6621198710468145334943553761190026144 8510948430269627203688554339226331799
542239452043961086553034627618088261 8519348779301256775499777335308314215 5860892787731425029692162692079930574 3549234524649167348473578420558631337
6054919582976034536762881650601479630 5876247450377092449220199459096106065 1223814945734686563064390591352154275 2258983701730412375341140666413230203
8808448988048626157331980572623897824 1871114331267426728687792511152870678 1871095247182014604893847070313785434 5110394311509588785337275454625960124
5983693667230030271038929985790281093 104127389768265004140720762221004375 832674590458127432936292493245580887 3001355539649194488779668698377108562
8536317075516919395505040420861906484 2248919466979868884821359798669118812 9019066764290768869600693879135679664 10581943477609506387916544877281705996
7113453368232951895308996687404772880 522008462708600142259710069894490142 8351972420100417913146363951921799288 5344340242716623832788593798154035478
3012192995675477972134564039758110741 5822204886646634000114065271002001689 2023767762457149401996398541901599121 6656565418282140532594668142798643313
4675808190141305736290687453783163520 2828518093464172205200370548681076741 31268814954735151141892704321388564 1381825424966079489821885980619670682
4508882296342736365320117809015955585 759461000510763971230050834135126892 5693442126774165921646210358077189521 1675489306329892392267679433360560963
2747062239474740641132751491301040257 31613309602060528426165333942913636 252931811273517542274626128851849748 2897637659638562271453046643223974436
3868435473097090863186001211408008704 5418329340845096167418319461771231265 1923869593222962831939630734972944648 11211736063756377489808811616272640
11118405635334043406699986398908692 1497658210830086597905313723935097746 5389767906353359860936718136685631784 2014613897854382992453036586620227858
394806948312786775990682596494904692 373934203517640090828134454896755491 45480808158649423898056936013236428 6713639839363156876716612565216559808
23837385699638283027601130298321802 5488584991947065359130015361629504768 1413004509717576258432142559391416320 83088178708485106438553063474170912
93786022398822655723503628754896384 62497868697287994976465557526155584 97436874076718973554824707318169740 680211176451267447900629278678066208
5337929636591910880519113957848582284 416722393018446970132512634361689376 171346452560762753072996551985106945 96057499321433782591926784697041282
75613804864915897713401836081451288 47220346665971964796392476954853442 2909170701761020072685601234876371075 5274114791913508436571810284175424
426438295896970105434418982202507298 4735801319295157381888140024163088448 3491901400834432507278410292279672833 2076930172084633448745803557745721344
20758398356281567868736585809938 2700092018865856393887588145905016981 781483464133511072752729165732072992 7020069020232293663994909393363994880
2759041621490648571744932362978315 2997264136658168236142575608089593376 176538411343206844747292386477213712 325152688468343384101614678183936
2760071603914120380191553868267684 167613838071080105036085026445367104 1329397860966875838462309603590873248 321575485502670868924399680
491873271487887561494832110206976 664736407879480697561569738551762948 124949784559444329880891691374755841 5192316665575456194650216526381056
3934803567209298367746334301094016 350642693407428276132979007274877952 3676166468156990872804683332136796448 21418878174571413987041611750637568
122189633941101937985844981530692 10384599909192543287703707764916256 5316924679472537980525209629241639172 2658456031183950781876149474121745408
187328374754511563034643140111237640 94110401008724518262033146879943680 5317405183722232541804683367277395968 70368744181760
32451865505179154589854549894505480 5358635434996184619558818447383081218 3011532187931096390323095902361749056 140909287309312
501218906125591490536057221758844937 5316922134247987993101688238863024160 83077384799840523962790715707129920 3728069144428006237284896364380028928
10384674184437803024488094840652288 249230251995112390872041647098822912 182561495891345394503369682321408 1334469062107980058318458907607513402
163566541667127114706928752656384 20116544823001266202353860640 21580498750937110438855077825352704 9824603361347273773595159221799943875
2658638969166203618670950748224749568 1298074214711330806194794143940611 19884411881093478259605110784 9971539950661298245508265142477267458
2596148521145776104981463488790529 166153499785017345573586510672855040 2614529362975627560615516569600 172499517816591497549393781015104
669806294770941534326374312783650824 498460503371141425594035742674321536 40723353057061596403671974805760 1350037748041289524845232286938955968
10384593717074378776465366918893776 2535301219345929238071614636032 20769192385899472267329103340765696 355672572726284218684102655405459984
18014467228960776 16785408 154742504910674733389840384 1329314250582154965262426826847813956
2305860601437487136 1329714773616612438813596423485915136 415383748992271220103784775062388736 167451573687748191020108506617872384
37778931865156184965128 1 256 4951760160600285613417041920
0 0 0 0
"""

    # Equal adjacent values in the stable ascending gap ordering.
    equal = [
        1, 9, 12, 25, 29, 31, 42, 52, 73, 82, 85, 88, 110, 126,
        134, 142, 146, 156, 161, 186, 189, 202, 206, 207, 224, 227,
        248, 262, 273, 305, 306, 310, 316, 318, 329, 368, 389, 394,
        419, 424, 449, 458, 460, 464, 485, 518, 533, 537, 561, 589,
        614, 633, 637, 719, 729, 762, 775, 785, 804, 807, 848, 882,
        988, 1030, 1062, 1087, 1102, 1103, 1146, 1149, 1151, 1155,
        1162, 1163, 1173, 1177, 1187, 1190, 1201, 1203, 1220, 1228,
        1278, 1297, 1320, 1322, 1324, 1347, 1376, 1410, 1436, 1469,
        1529, 1538, 1550, 1574, 1604, 1669, 1727, 1742, 1757, 1839,
        1845, 1855, 1879, 1884, 1897, 1938, 1941, 2067, 2224, 2226,
        2234, 2267, 2315, 2320, 2400, 2426, 2431, 2460, 2492, 2501,
        2590, 2653, 2723, 2727, 2812, 2821, 2879, 2926, 3007, 3056,
        3066, 3080, 3120, 3220, 3260, 3290, 3309, 3431, 3632, 3853,
        3857, 3894, 3907, 4435
    ]

    # Twice the measured pair credit on each side of the seam.
    split = [
        [3666381, 3798670, 3798420],
        [353652, 363996, 364384],
    ]

    # Recorded d67 at positions 4 and 1 of learned layer 16.
    distances = np.array([0.008867468754586848, 0.03696529972708031])

    def unpack(table):
        return np.array(
            [(word >> k) & 1 for word in table for k in range(123)],
            dtype=bool,
        )

    masks, *wins = zip(*(map(int, row.split()) for row in rows.splitlines() if row))
    changed = unpack(masks)
    swaps = changed + np.bincount(extra, minlength=len(changed))
    columns = zip(*(map(int, row.split()) for row in fields.splitlines() if row))
    pool = [unpack(column) for column in columns]

    n = len(changed)
    p = np.arange(n) % 123
    layer = np.arange(n) // 123
    prompt = p < 92
    scopes = [changed, changed[prompt], changed[~prompt]]
    pre, post = np.split(pool.pop(), [prompt.sum()])

    rank = np.arange(n, dtype=float)
    gaps = np.ones(n)
    gaps[equal] = 0
    gap = np.r_[0, np.cumsum(gaps[:-1])]
    mid = (gap.searchsorted(gap) + gap.searchsorted(gap, "right") - 1) / 2

    def credit(c, x):
        u = x[~c]
        left = u.searchsorted(x[c], "left")
        right = u.searchsorted(x[c], "right")
        return 1 - (left + right) / (2 * len(u))

    counts = changed.reshape(-1, 123).sum(axis=1)
    local = (np.array(wins) / (2 * counts * (123 - counts))).T

    scores = [[
        credit(c, mid if j == 0 else rank).mean()
        for j, c in enumerate(pool)
    ]]
    for c, twice in zip(scopes[1:], split):
        scores.append(np.array(twice) / (2 * c.sum() * (~c).sum()))
    scores.append(local.mean(axis=0))

    values = [[f"{v:.6f}" for v in row] for row in scores]
    decrease = float(values[1][1]) - float(values[1][2])

    at = self.at
    colors = CORAL, BLUE, GOLD
    dx, dy = 10 / 122, 5.8 / 39
    x, y = dx * (p - 61), dy * (layer - 19.5)
    ys = y[::123]

    def line(a, b, color, w=2):
        return Line(at(*a), at(*b), color=color, stroke_width=w)

    class Strokes(VMobject):
        def gen_subpaths_from_points_2d(self, points):
            if self.get_stroke_opacity() == 0:
                return iter(())
            return iter(points.reshape(-1, 4, 3))

    def lines(a, b, color, w, opacity=1):
        m = Strokes(
            stroke_color=color,
            stroke_width=w,
            stroke_opacity=opacity,
        )
        u, v = [np.column_stack(np.broadcast_arrays(*t)) for t in (a, b)]
        vertices = np.stack(
            [u, (2 * u + v) / 3, (u + 2 * v) / 3, v],
            axis=1,
        ).reshape(-1, 3)
        m.set_points(at() + vertices)
        return m

    # The measured population begins on its original position-layer grid.
    base = Prism(
        dimensions=[10.4, 6.1, .34],
        fill_color=interpolate_color(ManimColor(BG), ManimColor(GRAY), .18),
        stroke_width=0,
    ).move_to(at(0, 0, -.27))

    seam = dx * (91.5 - 61)
    deck = VGroup(
        base,
        lines((-5.1, ys, -.06), (5.1, ys, -.06), GRAY, 3, .2),
        line((-5.1, -3, 0), (5.1, -3, 0), GOLD),
    )
    boundary = line((seam, -3, 0), (seam, 3, 0), GOLD, 3)

    relief = VGroup()
    for i in reversed(range(len(ys))):
        ids = layer == i
        a, b, r = x[ids], y[ids], swaps[ids]
        z = -.32 * r / 6
        relief.add(lines((a - .032, b, z), (a + .032, b, z), OLIVE, 5))

        a, b, r = a[r > 0], b[r > 0], r[r > 0]
        relief.add(lines((a, b, 0), (a, b, .38 * r), CORAL, 4))

        k, j = np.where(r[:, None] > np.arange(swaps.max()))
        relief.add(
            lines(
                (a[k] - .032, b[k], .38 * (j + 1)),
                (a[k] + .032, b[k], .38 * (j + 1)),
                GOLD,
                1,
            )
        )

    self.add(deck, relief, boundary)

    def plate(body, h, border=0):
        if body.width > 12.65:
            body.scale_to_fit_width(12.65)
        bg = SurroundingRectangle(
            body,
            buff=.14,
            color=GRAY,
            stroke_width=border,
            fill_color=BG,
            fill_opacity=.96,
        )
        return self.fixed(VGroup(bg, body).move_to(h * UP).set_z_index(20))

    def card(parts, palette, focus):
        f = MathTex(*parts, font_size=43, color=INK)
        terms = [m for m in f if len(m) or m.has_points()]

        for m, color in zip(terms, palette):
            m.set_color(color)

        if parts[0] == r"\mathrm{AUC}":
            for m in (terms[2], terms[4]):
                m[-6:-4].set_color(CORAL)
                m[-3:-1].set_color(OLIVE)

        if r"\sum" in parts[0]:
            terms[0].scale(.74, about_point=terms[0].get_right())

        f.scale(min(1, 11 / f.width, .96 / f.height))
        accent = GOLD if palette[focus] == INK else palette[focus]
        shine = glow(terms[focus], accent, ((3, .14), (7, .05)))
        return plate(VGroup(shine, f), 3.15, 1)

    def rule(j):
        return card(
            [
                r"\mathrm{AUC}",
                r"=",
                r"\Pr(X_C<X_U)",
                r"+",
                r"\tfrac12\Pr(X_C=X_U)",
            ],
            [GOLD, INK, INK, INK, INK],
            j,
        )

    def result(i):
        if i < 3:
            c = scopes[i]
            head = rf"\frac{{{c.sum():,}}}{{{len(c):,}}}".replace(",", "{,}")
        else:
            head = (
                rf"\frac{{1}}{{{len(ys)}}}"
                rf"\sum_{{\ell=3}}^{{{len(ys)+2}}}"
                r"\mathrm{AUC}_{\ell}"
            )
        parts = [head]
        for v in values[i]:
            parts.extend((r"\quad", v))
        return card(parts, (OLIVE, *colors), (2, 3, 0, 0)[i])

    previous = (None, None)

    def beat(end, duration, phi, theta, center, upper, text, anims, rate=.05):
        nonlocal previous

        lower = (
            plate(Text(text, font_size=30, slant=ITALIC, color=INK), -3.3)
            if text else None
        )

        for old, new in zip(previous, (upper, lower)):
            if old is new:
                continue
            if old is not None:
                anims.append(
                    FadeOut(
                        old,
                        rate_func=squish_rate_func(smooth, 0, .075 if new else .85),
                    )
                )
            if new is not None:
                anims.append(
                    FadeIn(
                        new,
                        rate_func=squish_rate_func(smooth, .075 if old else 0, .18),
                    )
                )

        previous = upper, lower
        fps = config.frame_rate
        t = round(duration * fps) / fps
        hold = max(0, end - self.now() - t)

        self.cam(
            at(*center),
            phi,
            theta - rate * hold / DEGREES,
            1,
            t,
            added=anims,
        )

        if hold > .1:
            self.orbit(rate)
            remaining = round((end - self.now()) * fps) / fps
            if remaining >= .1:
                self.wait(remaining)
            self.stop_orbit()

        self.until(end)

    # Beat 57
    title = plate(
        Text(
            "Shorter distances tend\nto reveal more changes.",
            font_size=68,
            weight=BOLD,
            color=INK,
            line_spacing=.9,
        ),
        0,
    )

    self.cam(at(-.4, -.25, .54), 55, -100, 1, .5, added=[FadeIn(title)])
    self.orbit(-.075)
    self.wait(1.2)
    self.stop_orbit()
    self.cam(
        at(-.65, -.35, .7),
        62,
        -108,
        1,
        4.2 - self.now() - 1e-8,
        added=[FadeOut(title)],
    )
    self.until(4.2)

    # Beat 58. Two measured distances share one longitudinal scale.
    tracks = VGroup()
    for k, length in enumerate(5.6 * distances / distances.max()):
        idx = (16 - 3) * 123 + (3 if k == 0 else 0)
        color = CORAL if changed[idx] else OLIVE
        h = (k - .5) * 1.3
        a, b = -2.8, -2.8 + length

        tick = line((b, h - .25, .7), (b, h + .25, .7), color, 6)
        track = VGroup(
            line((x[idx], y[idx], .38 * swaps[idx]), (a, h, .7), color),
            Prism(
                dimensions=[length, .32, .14],
                fill_color=color,
                stroke_width=0,
            ).move_to(at((a + b) / 2, h, .63)),
            line((a, h, .7), (b, h, .7), color, 9),
            line((a, h - .26, .7), (a, h + .26, .7), INK, 3),
            glow(tick, color),
            tick,
        )

        if k == distances.argmin():
            dot = Dot(at(b, h, .71), radius=.12, color=INK)
            track.add(glow(dot, color), dot)

        tracks.add(track)

    beat(
        7.4,
        2.4,
        66,
        -123,
        (-.85, 0, .7),
        rule(4),
        "The changed decision wins if its value is smaller. Ties earn half.",
        [
            dim(relief, .19),
            LaggedStart(
                *(FadeIn(t, shift=.4 * OUT) for t in tracks),
                lag_ratio=.15,
            ),
        ],
        -.05,
    )

    # Beat 59. Sweep through the three measured rank distributions.
    # Stable rank determines depth. Exact ties share a longitudinal coordinate.
    # The sweep avoids inventing individual trajectories between orderings.
    def field(c, ranks=None):
        k = np.arange(len(c))
        a = 9.8 * ((k if ranks is None else ranks) / (len(k) - 1) - .5)
        b = 5.4 * ((k % 40) / 39 - .5)
        group = VGroup()

        for band in reversed(range(10)):
            for value, color in enumerate((OLIVE, CORAL)):
                ids = (k % 40 // 4 == band) & (c == value)
                m = lines(
                    (a[ids], b[ids], .12),
                    (a[ids], b[ids], .5 if value else .34),
                    color,
                    3,
                    .9,
                )
                group.add(m)
        return group

    fields3 = [field(pool[0], mid), field(pool[1]), field(pool[2])]
    legend = card(
        [
            r"s_{(6)}-s_{(7)}",
            r"\qquad",
            r"d_{(6),(7)}",
            r"\qquad",
            r"d_{\min}",
        ],
        colors,
        2,
    )

    guide = line((-4.9, -2.78, .13), (4.9, -2.78, .13), CORAL, 4)
    fast = squish_rate_func(smooth, 0, .28)
    changes = [
        FadeOut(t, rate_func=fast)
        for t in (*tracks, relief, boundary)
    ]

    for j, m in enumerate(fields3):
        self.add(m)

        def sweep(obj, t, j=j):
            s = t * 2.2 - j * .75
            for i, strip in enumerate(obj):
                u = s - .035 * (i // 2)
                alpha = smooth(np.clip(u / .32, 0, 1))
                if j < 2:
                    alpha *= 1 - smooth(np.clip((u - .75) / .32, 0, 1))
                strip.set_stroke(opacity=.9 * alpha)

        changes.append(UpdateFromAlphaFunc(m, sweep, rate_func=linear))

    self.add(guide)
    changes.append(
        UpdateFromAlphaFunc(
            guide,
            lambda m, t: m.set_color(colors[min(2, int(2.2 * t / .75))]),
            rate_func=linear,
        )
    )

    beat(
        10.2,
        2.2,
        57,
        -135,
        (-.1, .15, .8),
        legend,
        "Compare raw score gap, sixth-to-seventh distance, then minimum distance.",
        changes,
        -.05,
    )

    self.remove(*fields3[:2])
    ranked = fields3[-1]

    # Beat 60. Accumulate the comparison credit as the section advances.
    cut = line((-4.9, -2.72, .9), (-4.9, 2.72, .9), GOLD, 4)
    plane = Polygon(
        *(
            at(-4.9, b, z)
            for b, z in [
                (-2.72, .12),
                (-2.72, .9),
                (2.72, .9),
                (2.72, .12),
            ]
        ),
        fill_color=GOLD,
        fill_opacity=.3,
        stroke_width=0,
    )

    blade = VGroup(plane, glow(cut, GOLD), cut)
    guide.set_stroke(opacity=.2)
    rail = guide.copy().set_stroke(opacity=1, width=6)
    cumulative = np.r_[0, credit(pool[2], rank).cumsum() / pool[2].sum()]

    def accumulate(m, t):
        q = np.searchsorted(rank[pool[2]], t * (n - 1), side="right")
        m.set_points_as_corners(
            [
                at(-4.9, -2.78, .13),
                at(-4.9 + 9.8 * cumulative[q], -2.78, .13),
            ]
        )

    self.add(blade, rail)
    beat(
        12.6,
        1.7,
        69,
        -145,
        (.65, .2, .7),
        rule(0),
        "AUC averages the win credit over every changed and unchanged pair.",
        [
            blade.animate.shift(9.8 * RIGHT),
            UpdateFromAlphaFunc(rail, accumulate, rate_func=smooth),
        ],
        -.073,
    )

    # Beat 61. All three arcs use the same radius and probability scale.
    radius = 2.65

    def dial(i, offset):
        group = VGroup()
        for j, color in enumerate(colors):
            z = .5 + .31 * j

            def arc(q, w, c, opacity=1):
                return Arc(
                    radius=radius,
                    start_angle=-145 * DEGREES,
                    angle=290 * q * DEGREES,
                    arc_center=at(offset, 0, z),
                    stroke_width=w,
                    color=c,
                    stroke_opacity=opacity,
                )

            trace = arc(scores[i][j], 5, color)
            end = trace.get_end()
            tick = Line(
                end - .13 * OUT,
                end + .08 * OUT,
                stroke_width=3,
                color=INK,
            )
            group.add(
                VGroup(
                    arc(1, 1.8, GRAY, .65),
                    trace.copy().shift(.07 * IN).set_stroke(width=9, opacity=.5),
                    glow(trace, color),
                    trace,
                    tick,
                )
            )

        a = 145 * DEGREES
        for sign in (-1, 1):
            u = offset + radius * np.cos(a)
            v = sign * radius * np.sin(a)
            group.add(line((u, v, .35), (u, v, 1.28), INK))

        return group

    dial0 = dial(0, 0)

    beat(
        15.8,
        2.3,
        55,
        -132,
        (0, 0, .8),
        result(0),
        "Across the full prefix, accounting for closing speed improves the ranking.",
        [
            FadeOut(blade, rate_func=fast),
            FadeOut(rail),
            FadeOut(guide),
            dim(ranked, .5),
            LaggedStart(*(Create(g) for g in dial0), lag_ratio=.21),
        ],
    )

    # Beats 62 and 63. Carry the calibrated arcs through both subsets.
    self.remove(*dial0)
    self.add(dial0)
    light = None
    offset = 0

    for i, c, end, phi, theta, center, text in (
        (
            1,
            pre,
            19,
            61,
            -119,
            (-1.05, .1, .8),
            f"On the prompt, searching every pair lowered AUC by {decrease:.6f}.",
        ),
        (
            2,
            post,
            22.2,
            63,
            -106,
            (2.35, .1, .75),
            "The shared continuation had fewer changes proportionally and higher AUCs on this prefix.",
        ),
    ):
        a, b = (-5, seam) if i == 1 else (seam, 5)
        active = lines((a, ys, .01), (b, ys, .01), OLIVE, 6, .48)
        new = field(c).set_stroke(opacity=.48)
        rings = dial(i, center[0])

        # Interpolate in polar coordinates so the angular scale stays intact.
        def polar(u, v, t):
            a = u[:, :2] - at(offset, 0)[:2]
            b = v[:, :2] - at(center[0], 0)[:2]
            angle = t * np.arctan2(
                a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0],
                (a * b).sum(axis=1),
            )
            cs, sn = np.cos(angle), np.sin(angle)
            r = 1 - t + t * np.linalg.norm(b, axis=1) / np.linalg.norm(a, axis=1)
            out = (1 - t) * u + t * v
            out[:, :2] = at((1 - t) * offset + t * center[0], 0)[:2] + np.column_stack(
                (
                    r * (cs * a[:, 0] - sn * a[:, 1]),
                    r * (sn * a[:, 0] + cs * a[:, 1]),
                )
            )
            return out

        changes = [
            FadeOut(ranked),
            FadeIn(new),
            FadeIn(active),
            Transform(dial0, rings, path_func=polar),
            FadeIn(boundary) if light is None else FadeOut(light),
        ]

        beat(end, 2.3, phi, theta, center, result(i), text, changes)
        ranked, light, offset = new, active, center[0]

    # Beat 64. Each learned layer receives equal weight.
    bars, means = VGroup(), VGroup()

    for j, color in enumerate(colors):
        z = .62 + .32 * j
        u = -4.7 + 9.4 * local[:, j]

        bars.add(
            VGroup(
                lines((-4.7, ys, z), (4.7, ys, z), GRAY, 1, .35),
                lines((-4.7, ys, z), (u, ys, z), color, 2, .55),
                lines((u, ys, z - .09), (u, ys, z + .09), color, 4),
            )
        )

        a = -4.7 + 9.4 * scores[3][j]
        mark = line((a, -2.98, z), (a, 2.98, z), color, 5)
        means.add(VGroup(glow(mark, color), mark))

    final = result(3)
    beat(
        25.4,
        2.3,
        58,
        -93,
        (0, 0, .9),
        final,
        "Compare decisions within each layer first, then give all forty layers equal weight.",
        [
            FadeOut(dial0, rate_func=fast),
            FadeOut(light),
            FadeOut(ranked),
            LaggedStart(
                *(FadeIn(row, shift=.3 * OUT) for row in bars),
                lag_ratio=.16,
            ),
            LaggedStart(*(Create(m) for m in means), lag_ratio=.12),
        ],
    )

    # Beat 65. Keep the small measured differences at their actual scale.
    relief.set_stroke(opacity=1).set_z_index(1)
    bars.set_z_index(2)
    means.set_z_index(3)
    boundary.set_z_index(2)
    emphasis = self.fixed(glow(final[1][1][-1], GOLD).set_z_index(21))

    beat(
        28.2,
        2,
        65,
        -81,
        (.2, -.15, .8),
        final,
        "Searching every pair added little discrimination across these correlated observations from one prefix.",
        [
            FadeIn(emphasis),
            FadeIn(relief),
            *(dim(m, .48) for m in bars),
        ],
        .075,
    )

    # Beat 66. Restore the overhead view with the measured population intact.
    beat(
        28.8,
        .6,
        0,
        -90,
        (0, 0, 0),
        None,
        None,
        [FadeOut(m) for m in (*bars, *means, emphasis)],
        0,
    )


# ----------------------------------------------------------------------
# Act 7: Direction brings the choices into focus. (24 s)
# ----------------------------------------------------------------------
def act_07(self):
    at = self.at
    unit = 1 << 52

    def unpack(word):
        # The negative z0 has a known sign. Alpha and beta have one sign
        # bit each. Preserve the full 52 fraction bits of all three inputs.
        n, b = divmod(int(word), 1 << 19)
        n, k = divmod(n, 1 << 57)
        z, j = divmod(n, 1 << 57)

        def value(code, low):
            e, f = divmod(code, unit)
            return math.ldexp((1 if e % 2 else -1) * (unit + f), e // 2 + low - 53)

        e, f = divmod(z, unit)
        return -math.ldexp(unit + f, e - 54), value(j, -10), value(k, -12), 9.5 + b / 2**20

    z, alpha, beta, bias = np.array([unpack(w) for w in a07_plane.split()]).T
    a, b = 0.22531891987992142, 5.945512483482283
    dz = alpha * a + beta * b
    q = np.sqrt(np.logaddexp(0, z))
    start = q + bias
    slope = dz / ((1 + np.exp(-z)) * 2 * q)
    estimates = start + slope
    winners = sorted(np.argsort(-estimates)[:6])
    focal = np.argsort(-start)[:8]
    colors = {100: CORAL, 30: GOLD, 179: BLUE}

    # The paired part of geometry.csv ends just before the signal at 118.
    rows = list(map(int, a07_changed.split()))
    paired, layers = 118 - 1, len(rows)
    total = paired * layers
    observed = np.array([[(mask >> p) & 1 for p in range(paired)] for mask in rows], bool)

    def mask(sites):
        out = np.zeros_like(observed)
        for p, layer in sites:
            out[layer - 3, p - 1] = True
        return out

    errors = mask(a07_miss + a07_alarm)
    predicted = observed ^ errors
    extra = mask(a07_additional)
    recovered = ~(errors | extra)
    hits = observed & predicted
    quiet = ~observed & ~predicted
    tp, tn, fn, fp, exact = map(np.count_nonzero, (
        hits, quiet, observed & ~predicted, predicted & ~observed, recovered))
    words = {6: "six", 8: "eight", 11: "eleven"}

    # Frame-aligned clock for both the 15 fps draft and the 30 fps master.
    fps = config.frame_rate

    def seconds(t):
        return (round(t * fps) - 1e-6) / fps

    def beat(end, hold, phi, theta, center, *animations, rate=0.05):
        h = seconds(hold)
        self.cam(at(*center), phi, theta - rate * h / DEGREES, 1,
                 seconds(end - self.now() - h), added=animations)
        self.orbit(rate)
        self.wait(h)
        self.stop_orbit()
        self.until(end)

    def fade(mob, lo=0, hi=0.16, remove=False, **kw):
        return (FadeOut if remove else FadeIn)(
            mob, rate_func=squish_rate_func(smooth, lo, hi), **kw)

    def panel(body, y, border=False):
        body.scale(min(1, (11 if border else 12.6) / body.width,
                       (0.95 if border else 0.53) / body.height))
        plate = SurroundingRectangle(body, buff=0.09 if abs(y)>3.4 else 0.14, color=GRAY,
                                     stroke_width=0.95 if border else 0,
                                     stroke_opacity=0.65, fill_color=BG, fill_opacity=1)
        return self.fixed(VGroup(plate, body).move_to(y * UP).set_z_index(500))

    def formula(parts, shades, focus, offset=0):
        body = MathTex(*parts, font_size=50, color=INK)
        visible = [i + offset for i, p in enumerate(parts) if p != r"\qquad"]
        terms = dict(zip(visible, [m for m in body if m.width > 0]))
        for i, color in shades.items():
            terms[i].set_color(color)
        halo = glow(terms[focus], shades[focus], ((4, 0.21), (9, 0.1)))
        # The replay needs extra clearance above its high score endpoints.
        return panel(VGroup(halo, body), 3.56 if len(parts)==7 else 3.15, True)

    def caption(line, y=-3.3):
        return panel(Text(line, font="Liberation Sans", font_size=30,
                          slant=ITALIC, color=INK), y)

    def switch(old, new, t=0):
        return [fade(old, t, t + 0.055, True), fade(new, t + 0.055, t + 0.13)]

    def num(n):
        return f"{n:,}".replace(",", "{,}")

    # Multiple independent paths in one Cairo VMobject per face orientation.
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def batch(paths, color, fill=0, width=1, opacity=1, order=1):
        p = np.asarray(paths, float)
        u, v = p[:, :-1], p[:, 1:]
        m = VMobject(fill_color=color, fill_opacity=fill, stroke_color=color,
                      stroke_width=width, stroke_opacity=opacity)
        m.set_points(np.stack([u, (2*u+v)/3, (u+2*v)/3, v], axis=2).reshape(-1, 3))
        return m.set_z_index(order)

    def faces(paths, color, order, opacity=1):
        p = np.asarray(paths)
        normal = np.cross(p[0, 1] - p[0, 0], p[0, 2] - p[0, 0])
        k = 0.28 + 0.72 * max(0, normal @ light / np.linalg.norm(normal))
        rgb = color_to_rgb(color)
        shaded = rgb_to_color(rgb * k ** (1 / 2.2))
        return batch(np.concatenate([p, p[:, :1]], axis=1), shaded, opacity, 0, order=order)

    def box(x, y, w, d, bottom, top, color, order=1):
        base = np.array([at(x+i*w/2, y+j*d/2, bottom)
                         for i, j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        lid = base + (top-bottom)*OUT
        return VGroup(*(faces([[base[i-1],base[i],lid[i],lid[i-1]]], color, order)
                        for i in (0,1,2)), faces([lid], color, order+1))

    def line(p, q, color, width, order=5, opacity=1):
        return batch([[p,q]], color, width=width, opacity=opacity, order=order)

    def lit(m, c):
        return VGroup(glow(m, c), m)

    # Bevel and side registrations share the envelope of the layer field.
    dx, dy = 10/122, 5.8/39
    w, d = 0.88*dx, 0.82*dy
    dark = interpolate_color(ManimColor(BG), ManimColor(BLUE), 0.14)
    rim = interpolate_color(ManimColor(BG), ManimColor(GRAY), 0.35)
    stage = box(0, 0, 10.5, 6.3, -0.44, 0, dark)
    for sign in (-1, 1):
        x = sign*5.25
        stage.add(faces([[at(x,-3.15), at(x,3.15), at(x+sign*0.13,3.15,-0.16),
                          at(x+sign*0.13,-3.15,-0.16)]], rim, 3))
        stage.add(batch([[at(x, y), at(x+sign*0.13,y,-0.16),
                          at(x+sign*0.13,y,-0.41)] for y in np.linspace(-2.9,2.9,layers)],
                        GRAY, width=1.35, opacity=0.58, order=4))
    stage.add(line(at(-5.25,-3.15), at(5.25,-3.15), GOLD, 2.6))
    self.add(stage)

    # Replay07. Shared score scale for the nonlinear and first-order paths.
    def plane(t, s, h=0.025):
        return at(6.8*(t-0.5), 3.6*(s-0.5), h)

    def nonlinear(t):
        return np.sqrt(np.logaddexp(0, z + t*dz)) + bias

    values = np.r_[start[focal], estimates[focal], nonlinear(1)[focal]]

    def point(t, score):
        return plane(t, t, 0.25 + 2.55*(score-values.min())/np.ptp(values))

    replay, tangents, receivers = VGroup(), VGroup(), VGroup()
    for axis, col, span in [(0, BLUE, a), (1, OLIVE, b)]:
        def tick(t, side):
            return plane(t, side) if axis == 0 else plane(1-side, t)
        step = 10**math.floor(math.log10(span/3))
        stamps = np.arange(step, span, step)/span
        replay.add(line(tick(0,0), tick(1,0), col, 2))
        replay.add(batch([[tick(t,0), tick(t,-0.036)] for t in stamps],
                         col, width=1.3, order=6))
        for t in (0.48, 0.52):
            replay.add(line(tick(t,-0.045), tick(t+0.016,0.045), col, 3))
    for t in (0,1):
        p = plane(t,t)
        replay.add(line(p, point(t, nonlinear(t)[focal[0]]), GRAY, 1.5))
        replay.add(Circle(radius=0.24,color=CORAL,stroke_width=2).move_to(p).set_z_index(8))
        replay.add(box(p[0]-self.S[0],p[1],0.23,0.23,0,0.27,CORAL,9))
    across = np.array([-3.6,6.8,0])/np.hypot(3.6,6.8)
    for i in focal:
        c = colors.get(i, OLIVE)
        curve = [point(t, nonlinear(t)[i]) for t in np.linspace(0,1,37)]
        replay.add(batch([curve[j:j+3] for j in range(0,36,3)], c,
                         width=3, opacity=0.58, order=11))
        p, r = point(0,start[i]), point(1,estimates[i])
        side = across * 0.085
        strip = [p-side, r-side, r+side, p+side]
        replay.add(faces([strip], c, 10, 0.22))
        ribbon = VGroup(faces([strip], c, 13, 0.85),
                        faces([[p-side,r-side,r-side-0.036*OUT,p-side-0.036*OUT]], c, 12),
                        line(p,r,c,2.8,14))
        ring = Circle(radius=0.065,stroke_width=2.2,color=c).rotate(PI/2,RIGHT).move_to(r)
        tangents.add(VGroup(ribbon,ring.set_z_index(15)))
    p, r = plane(0,0,0.09), plane(1,1,0.09)
    direction = VGroup(lit(line(p, r, GOLD, 3.4, 7), GOLD),
                       faces([[r,r-0.32*(r-p)/np.linalg.norm(r-p)+0.14*across,
                               r-0.32*(r-p)/np.linalg.norm(r-p)-0.14*across]], GOLD, 8),
                       lit(line(p,plane(1,0,0.09),BLUE,3,7), BLUE),
                       line(plane(1,0,0.09),r,OLIVE,3,7))
    for k,i in enumerate(winners):
        x = k-2.5
        c = colors.get(i, OLIVE)
        replay.add(box(x,1.95,0.86,0.56,0,0.2,rim,6))
        top = point(1,estimates[i])
        landing = at(x,1.95,0.43)
        path = [top, at(x,2.55,0.7*top[2]), landing]
        receivers.add(VGroup(batch([path], c, width=2, opacity=0.86, order=12),
                             box(x,1.95,0.73,0.44,0.2,0.43,c,16),
                             lit(line(landing-0.35*RIGHT,landing+0.35*RIGHT,c,4,18),c)))

    # 67
    self.add(replay)
    title = Text("Direction brings the\nchoices into focus.", font_size=70,
                 weight=BOLD, color=INK, line_spacing=0.9)
    shade = SurroundingRectangle(title,buff=0.32,fill_color=BG,fill_opacity=0.77,stroke_width=0)
    title = self.fixed(VGroup(shade,title).set_z_index(500))
    self.cam(at(-0.5,-0.2,0.62),57,-100,1,seconds(0.5),added=[FadeIn(title)])
    self.orbit(-0.075)
    self.wait(seconds(1.2))
    self.stop_orbit()
    self.cam(at(-0.65,-0.25,0.75),64,-108,1,seconds(4.2-self.now()),added=[FadeOut(title)])
    self.until(4.2)

    # 68-69
    f30 = [r"\widehat{s}_i","=",r"s_i(\mathrm{H200})","+",r"g_i(\mathrm{H200})",
           r"\cdot",r"(h_{\mathrm{Pi}}-h_{\mathrm{H200}})"]
    palette = {0:GOLD,2:CORAL,4:BLUE,5:GOLD,6:CORAL}
    card = formula(f30,palette,5)
    cap = caption("Start at each H200 score. Apply its local slope along the measured movement.", -3.59)
    beat(7,0.7,67,-121,(-0.4,0,0.9),fade(card),fade(cap),fade(direction,0,0.5),
         LaggedStart(*(FadeIn(m,scale=0.01,shift=0.99*(m.get_center()-point(0,start[i])))
                       for i,m in zip(focal,tangents)),lag_ratio=0.075),rate=-0.05)
    cap2 = caption(f"Rank all {len(z)} estimated scores again. The highest {words[len(winners)]} form the reconstructed selection.", -3.59)
    card2 = formula(f30,palette,6)
    beat(9.2,0.6,56,-131,(0.4,0,0.8),*switch(card,card2),*switch(cap,cap2),
         LaggedStart(*(FadeIn(m,shift=0.2*OUT) for m in receivers),lag_ratio=0.18),rate=-0.05)

    # 70. Coordinates always use the full 123-position pitch.
    def cell(p,l,h=0):
        return at((p-62)*dx,(l-22.5)*dy,h)

    def centers(field,h=0):
        return np.array([cell(p+1,l+3,h) for l,p in zip(*np.nonzero(field))])

    quad = np.array([[-w,-d,0],[w,-d,0],[w,d,0],[-w,d,0]])/2

    def tiles(field,h):
        return centers(field,h)[:,None,:] + quad

    boundary = paired+0.5
    grid = VGroup(batch([[cell(0.5,l),cell(boundary,l)] for l in range(3,43)],
                        rim,width=4,order=6),
                  line(cell(92.5,2.5),cell(92.5,42.5),GRAY,1.6,110))
    holes = [cell(p,l) for p in range(paired+1,124) for l in range(3,43)]
    grid.add(batch(np.array(holes)[:,None,:]+quad[[0,1,2,3,0]],GRAY,
                   width=0.72,opacity=0.65,order=8))
    grid.add(line(cell(boundary,2.5),cell(boundary,42.5),GOLD,2.3,111))

    def front(p, color):
        left, right = cell(p,2.5), cell(p,42.5)
        return VGroup(faces([[left,right,right+0.85*OUT,left+0.85*OUT]],color,150,0.23),
                      lit(line(left,right,color,3,151),color),
                      line(left+0.85*OUT,right+0.85*OUT,color,1.4,151))

    scan = front(0.5,GOLD)
    self.add(scan)
    card = formula([num(paired),r"\times",num(layers),"=",num(total)],
                   {0:CORAL,2:OLIVE,4:GOLD},4)
    cap = caption(f"A signal interrupted the second Pi capture during position {paired+1}, leaving {paired} complete positions.")
    fold = VGroup(replay,tangents,direction,receivers)
    beat(11.8,0.7,60,-119,(2.25,0,0.65),*switch(card2,card),*switch(cap2,cap),
         fade(fold,0,0.39,True,scale=0.2,shift=IN),fade(grid,0.1,0.5),
         scan.animate.shift(paired*dx*RIGHT))

    # 71-72. Constant heights distinguish categories only. Draw rows back to front.
    def relief(field,h,c):
        parts = VGroup()
        for l in range(layers-1,-1,-1):
            ps = np.flatnonzero(field[l])
            if len(ps):
                t = np.array([cell(p+1,l+3,h) for p in ps])[:,None,:]+quad
                foot = t-h*OUT
                order = 10+2*(layers-l)
                parts.add(faces(np.stack([foot[:,0],foot[:,1],t[:,1],t[:,0]],1),c,order),
                          faces(np.stack([foot[:,3],foot[:,0],t[:,0],t[:,3]],1),c,order),
                          faces(t,c,order+1))
        return parts

    def markers(field,h,color):
        roots = centers(field,h)
        tips = roots + (0.85-h)*OUT
        s = 0.085
        open_rim = np.array([s*RIGHT,s*OUT,-s*RIGHT,-s*OUT,0.6*s*RIGHT-0.4*s*OUT])
        return VGroup(batch(np.stack([roots,tips],1),color,width=1.35,order=121),
                      lit(batch(tips[:,None,:]+open_rim,color,width=2.6,order=122),color))

    raised = relief(hits,0.24,BLUE)
    miss = mask(a07_miss)
    pits = VGroup(relief(miss,-0.14,CORAL),markers(miss,0,CORAL),
                  batch(tiles(miss,0)[:,[0,1,2,3,0]],CORAL,width=2.7,order=120))
    f32 = [num(tp),"+",num(fn),"=",num(tp+fn),r"\qquad",num(tn),"+",num(fp),"=",num(tn+fp)]
    card2 = formula(f32[:5],{0:BLUE,2:CORAL,4:GOLD},2)
    cap2 = caption(f"The reconstruction detected {tp:,} of {tp+fn:,} actual changes and missed {words[fn]}.")
    beat(14.2,0.7,66,-108,(0.3,-0.25,0.7),*switch(card,card2),*switch(cap,cap2),
         fade(scan,0,0.22,True),fade(raised,0,0.65,shift=0.24*OUT),fade(pits,0.46,0.87))
    level = faces(tiles(quiet,0.01),OLIVE,9)
    alarms = VGroup(relief(mask(a07_alarm),0.58,GOLD),markers(mask(a07_alarm),0.58,GOLD))
    card = formula(f32[6:],{6:OLIVE,8:GOLD,10:OLIVE},8,6)
    cap = caption(f"Among {tn+fp:,} unchanged decisions, {tn:,} were recognized correctly and {words[fp]} raised false alarms.")
    beat(16.8,0.7,61,-96,(-0.45,0.3,0.7),*switch(card2,card),*switch(cap2,cap),
         fade(level,0,0.48),fade(alarms,0.27,0.82,shift=0.52*OUT))

    # 73. The exact-set test exposes a second group of sites.
    def incomplete(field):
        return VGroup(markers(field,0,CORAL),
                      batch(tiles(field,0)[:,[0,1,2,3]],CORAL,width=2.7,order=119))

    binary = panel(Text(f"Change status matched · {tp+tn:,} / {total:,}",
                        font_size=36,color=INK),3.15,True)
    final = formula([r"\widehat{A}","=",r"A_{\mathrm{Pi}}",r"\qquad",
                     rf"\frac{{{num(exact)}}}{{{num(total)}}}"],{0:GOLD,2:OLIVE,4:OLIVE},2)
    cap2 = caption(f"Detecting a change is easier than recovering all {words[len(winners)]} expert identities.")
    cut = 0.9/1.7

    def brief(t):
        return smooth(np.clip(min(t-0.05,cut-t)/0.065,0,1))

    beat(19.2,0.7,55,-85,(0,0,0.8),*switch(cap,cap2),fade(card,0,0.05,True),
         FadeIn(binary,rate_func=brief),fade(final,cut,cut+0.075),fade(VGroup(pits,alarms),0.12,0.35,True),
         fade(incomplete(errors),0.16,0.43),fade(incomplete(extra),cut,0.96),
         fade(VGroup(raised,level),cut,1,True,shift=0.16*IN))

    self.remove(binary)

    # 74. Two fronts approach the midpoint. Close only recovered hexagons.
    angles = np.arange(6)*TAU/6
    hexagon = np.stack([w*np.cos(angles)/2,d*np.sin(angles)/2,np.zeros(6)],1)
    bands = []
    for left in np.arange(0,paired/2,3):
        distance = np.minimum(np.arange(paired),np.arange(paired)[::-1])
        sites = recovered & (distance>=left) & (distance<left+3)
        rings = centers(sites,0.065)[:,None,:]+hexagon
        bands.append(VGroup(faces(rings,OLIVE,9),
                            batch(rings[:,[0,1,2,3,4,5,0]],OLIVE,width=0.8,order=10)))
    f,g = front(0.5,GOLD),front(boundary,CORAL)
    self.add(f,g)
    cap = caption("Both inputs were required. An H200 run alone cannot predict the Pi input.")
    half = paired*dx*RIGHT/2
    emphasis = self.fixed(glow(final[1][1][-1],OLIVE).set_z_index(501))
    beat(22.2,1,64,-73,(0.25,0,0.8),*switch(cap2,cap),fade(emphasis,0,0.32),
         f.animate(rate_func=linear).shift(half),g.animate(rate_func=linear).shift(-half),
         LaggedStart(*(FadeIn(band) for band in bands),lag_ratio=0.72,rate_func=linear),
         rate=0.07)
    self.remove(f,g)

    # 75. Reserve the last frame for the kit's handover.
    self.pull_back(run_time=seconds(22.8-self.now()-1/fps),
                   added=[FadeOut(cap),FadeOut(final),FadeOut(emphasis)])
    self.until(22.8-1/fps)


# Two slice.json rows per line, in expert ID order. Lossless decimal packing.
a07_plane = """
197757492574544536882451462171226070350074595520994399938 224834425059694557315654615577914277205881169395756423401
066631118501896885328791893373226396100890157567908855091 193294514580487897492519529642884919531405742475772794713
208913180921152915084094758931825220567504142347595474516 198449916506182813434482650671579206725176836231682962230
198946028221480203952378757552132594502930727636140601615 204881135048185537337994719157003394156463397224990453992
171575594657886972788252937258799967287984104344947362574 195543937875544002218495663337114524051686178797760320608
185307939147856496829826052270801937161041376760519044893 187338098106363637508302554873541586659074767623859574407
163690166356403342399450888689377669979469667081917934550 201420980402453879584096510391066161116604756413929308282
174757406001387111867363854508787323327297364575674742266 103159964227158753150775752844223026369257748804753796054
163958790965930629959392333899789696083994639056452778705 174992088748440172640966562731662894477292834825507653961
224421695296738823951794799302427228236979673415185667862 180470772322843865488463635859318458796916111642696452878
178364592340490940910745829757743777497444767296797908875 204449518196430358323183291091020881812731620319619825747
205029494571171372376868423016979830212124007799484393654 191685039539512191855745095820439473302664902250704777199
152561498914615392892865316267208903323830657444410128856 205555935962401520669677539495518357720788274165479427518
159691546121897536222851982590625954977486828972370931695 173509291163793707255802759881771957243095605308721827623
211425526560866022584082314791483765361467743178559670654 168395030315958151397122140189922046135820358752827415449
129054431960574747538513362256521690360349205386643224609 187491071863002591092829618207992820551533271853954294541
203782731150488607903466288834468233475463829904897161498 182048041151267545535149280818452335947022257908342811992
208943012920752142657296073774835018771411692400069676839 162226607689319912363899317732584414023060355201055957714
167896448847313005303663947888565791276115764765133231312 056043922071211607821937605270209069894541049206185226662
156702639818795539655035611619480126960525217182645570757 200459767329818820375964289837372470750403826704679550849
208651043341226221457567043475431926901840451051154418436 191813189601406042397345093740052931804463973039680102073
187094945729907597683802464941226923692268503692868943345 181990044429336025826799480033213929634942291348577160789
217212430197849483827117265401978491429474396203264635263 211475202366061288269539546478736449898955509309605487563
213185096442639160096956819499581586020261875984312389015 200665062673646123576024559993153152678001296531014874808
197770400115654640818159583070023876361797921435229179077 171884688391836000366390840547370770929235821972447004142
200590690408270590755856241560302559356026602663051094388 164483278198360600544463807394609494915264923300143633255
205270403683555513693009697002350255535808326942690960980 199954907396139902758323246950367078760454409633827955069
192973257616826215361591746288875582330858580846580174631 215371949294310409035249451782245685037245513448181462161
176758795905447498864005417974283381408471289211380929134 164569337511391287519220549327201760916643582934325719921
186211184682319893191633867299308612438827736373862952543 200346448393350936629332729586529219869855632949553501831
208572824183170059265895576425379179832123159032856111935 203892852174453544600292487901628667238845336992723876922
211453866103763255076299422313640086636379964657754719877 190298332660290215673362904209917107329141275148465489541
159297420745761703273925855974091347598592297153353047547 195224428788929638143535737381501734616386242633904296203
208553779681208290822311247977764691353313460003344232129 171605792653197902878821951295237863987463225452268977859
205430306587645994569742486556831852298418435935711893127 185929648213156991296569528916798782273247799029551956490
192088738430354118956051538312524409476605032823527400795 196370187959126529777406082214260192376378844896228124395
173575620826605061293718957210990401005712096828088754898 231857783745312317318865399810308700599493276934592065368
176011108557794255637869812531728124611398103650498052028 218462133342193516275150515390433299817784029708987217992
181479183813876840992569209486344810727014630175178860477 167378486399562405368755551470378617761066882550206927470
162336674926733237708487701222037828100242998647202830857 191464811651414906424845132359984315425046238587653443714
166901591057733610287949134315418524542418157853366635927 169314241162804766070081795699383468813224776407299492622
201242412234725263767849361668734662647133153421678683083 191346600000913952308650323718331567863035752367049246453
179367025558662446337254721987782566422865017123525900019 152711268769186850400026869869935971291311761379780055223
183555749314037180315145355371866161574948258936154051831 188442612484278625347557552533414699015714025636197897063
202458686860958514155112437995410726403469850505480803424 187084243805323740536532399344493886720727050888450265271
191661286034181616284173882752617287820071533510320732730 152472537756224145167822400648542927495177740087183921335
196805157187991680370611719818124975247122771077228249171 208203496199336222519233842722464931669751505308023010849
162332377781166528123185210040743311921473757377479228919 209061467327152467097583503217402906444824107544993843280
215678717775417456003682077549950603934004607681666855944 159168781114978969925842792111417835429428486525384249527
175693440441131248582969572089441125906654140483474124173 207345727383721441591060749214292137038675309680533457566
110311215931123288546786996566342772164921550539151212227 195148429598433133754389503341121995025520239479280204248
206133808151259107270097588345245360081951686475548288347 184541476421770315144535735329584473908485087849049577744
184263761613091168462624737138524030401960710898761128457 210391434811312272093208673713634786337739703592029400716
211690699050309919311277081124863174081675567755109462399 220840745507903757975824814545025938102270177744741800018
178719641789758284646841188279677661588778955632301847258 174135516153537934461839612553212923307308003339624356722
197092990820138881532655788731258576498153199109262905966 193623031412224344802866928383521274993703113099685721784
212529707719265614542142618093850867132867191069058896704 191401870905171096370259754028928346628745733950004886186
212030970715747432366825692560997988199950655090046864391 189332041871217647749709426669203196435646704890385101222
175319748724550395834340230385753861687547739259971912012 191713429291470952135152076604068903440144042156967677125
196734356157199185770317072066886838711167962438512257796 191618810167252981291021273399619521181929422053213819102
155930031562958072605914321843474007049395257521387437553 158848800951462502482184660877383645126174276332923762511
203488604237392765427730208973727941203261350879293670147 192916920423138210978927715090200529838609186738379530962
201093774920030674567370223925514352644763918576380096534 226982719584089768036655416528964559650657983224561861589
210748067704424462042008020176065762626703425895958665698 173329913569789066015482935119935240509739812000232725801
159218174514550259548885833318328415583407974734956324095 153911842251359104686003168508229213933989240402169065553
176919823846849393604440655160029659502774886937564380657 173570725743728100463702949373923710248409941211378208741
209343138839325376713609378711433787828528088042865776073 192121634724423577905156461979018646684221019825975433049
207054367251630895914005293881269545185786514353814863555 174720517374372673387041400437050969327583729756648332795
151592613921695536272619044739488180858291350066031831012 191834418023583369249133703062647779464965058264383679085
190684104753935915548072809342070026395137233182149415744 203702996376702633700711134042621017811748708318452212034
203604683915981841220073878586879056259228910158533182821 165947635226387001123354363293115334222431203191306424103
162294429256563006126025421290791591835849885334675208474 220984543857117301807296664037889791607729845172703713303
172981714924794720159391983309978182585414995151164908452 175760427546181344119003864052575426324950447462312381237
217975519613066510099694294671697575138014924958001850150 193661312554239322406958687624827629261265022625249593916
178706689933144641429689274726686406183877765796121126845 148648493621378196579211703674385382109160701716218617529
199111520183383102654192514251941219363678864456516210261 167666224515224772356384605860236259346536937477407874955
179104932486361484305243696430815745790013255162324674932 193690331634949175202968886173066071709704543123006131797
168610761077520288242094164632928288533700326877743647292 141821745505306827085556184818816983600272910979412382928
178841626275023910361365528675647843148248505951623403792 216041894239485240645952323111338001926481155646717521503
171477714805427440803473979980334841542003686801599211243 194247513371622019613425503498225570974114830808860892306
202202919718284575105808545347293174011747422855531685211 205812439038963658887661411186155570159063524749177367510
205231845921466612960992354338768257878537114579523961354 212368514655768513202887983405868991641143268335455322942
193500995258726155227958381558651517715473359030611987404 173603190236716750304823825548809575532933821355990022826
231596401508288542426969291370593464009012265205417880271 181892788824401029117620927603656284375797948319101464349
153676303349875250765692822524369538956554001143607694983 185509444116291838173470115684127296624785090533893439171
202773135538573071108794686706994683955716835317205747084 137065446669892983695111006877068887073529439832418094087
173999253634794345615831265544230794389322131675797103314 170724816013418055522496908960035154476939282000621947262
190748119025657159927693343265023104424043413666698978861 150922968817383636244436894084498245079771356327567007627
179478253474808027578306507657020819954511094103706289260 139870928654141302314859976061600550192538119564015516769
169325678665572266621256555196074699999139687514828527888 098190356736560070034141135697883772235504259463250665951
203820240902251126093559911554648692170526374664739863610 157500908378810009194224416244394792614841073600164110219
189420305296845481431531438405517575966487135484556178040 192610134791888812999618015126218192194882016096756799111
186945364968378400974374494767648106000725940676910752676 219719808310633252768931853685399877533933973040618871705
197776733859760550690019777539157720007325338708094601139 218546020094979146743105662774241897084991669437206889717
168320007348147023711278727579004458147650099032956439310 224076755939343828307833281895896622707881453086920943037
030847811126587364905121032456305508698652315360438848309 188228381906582987989236900234384473716060555509871515271
207133040974232494872204265309316472851547671151343100475 216579689420578888546494510581305275810493124913257070924
174449467254814671416822820321321020336136222433680891826 171974807562625872896189504304907123614441686651686980156
202375263174398573144786816131873735665043738227782303827 197224960794791657202642060977258585996863711125757537526
149628109322870169361272040069958655448314163586940087293 252535847635219587559416660086742041579314655347926046539
186925706606252996314115967436104729572894983177984370011 185342818780224281504804586765007225034818513574695336657
186115450716734551033630027545085168768409912112363441959 157638893099903981645827670959685687120898439671107128917
196581123498636503958590311999215146508527294172635691480 002510420247005234250428441235807291130628079422237163603
178425185872651815685018857837447482794683367775225455510 200878102782343829907030545251672899950228809607139411891
213335766592868440837078299379099002587094814373790889505 183199695376102662321853758022582642366910460254091555048
190148255332626245564045733170723724207917943050088550222 210518272406188272949294210193802493917649420192343469263
202180508994902230114876909380927827998921499639777949119 177492494704273619883116438570602777350352323226229387247
201098536491165073806328504304551442625556155118826305057 173571059863821796530651264895857478968801567815737646987
179231959635491510116825849762522324113560385278626333194 199196686286035648757785893304611861640123541627905368347
213064319624527965618678308660985281157243625959445439592 213004903322486227694443900478707249520297268756867283416
177851160973605686069595662821056075218961496684670306686 159781056441781725239847303937228749842041958095190768396
203479345485424571334139613109459571401834291992934969923 197635697211608571225463417214814934481646169075110716363
184810321927463447711106438769442246926330514830430405340 167658977726698132696001110525878802500580155728211057522
191939527777628271934228516723845628157763260245159952414 142245413384461693697183504637146101120376581926746398852
193498175732466269370040696658353065100293418972947517223 218720845029432875694013661179886769719321651991025095527
161267145709947597336731115014340692182390946122356331328 199565886216059041187705731048778829527774893827936843409
198278890642329882171838041100236141593028896108319161651 220047553323548326133492258276812992538763504907064145290
205118903187147270823955546029214257223212157549722579976 208842727521409204608754938865068567385036412902504236789
232546874299916874269688913032992887887289142427333751455 199901742403449129835556756965033702233124811717114967048
192521368040707094735408191461212985085889732871721407945 174338556544227134402324893614094683322335024862644696170
204902866045187467553400395675878312786511557278180428958 197017594322361169175494310325865006949660841699711460299
205516742522365777481250916435418236289787753218136982636 199670240951735962257012975473655868853588122003390681520
163842428423407226590202671833202976498695792125047837504 195127234298672795626026572355711416814798672261777009871
175383754943242550099584557612637893419961805252446235396 167826867874551711905232554737176264257635209503761583511
173075011805029426444378622265710629390120286452743199241 207551786357395750626704224395756727456285619950956400862
151815455389691527912827761991859200165217919183722223449 186803155625720881921901725837516545086949839144151772557
173047918754417508002919020658026569193924023848758770346 172215835571095385471828130801751992141879533695332095623
187756846982645423065450563127187457417421433259466007250 194863523991669922215959614944267280190918342108046529344
"""

# Each layer mask has one bit per complete position, position 1 at bit 0.
a07_changed = """
7415591681680772562944 4722366518088377311232 3255643847464336641218597172060168
649042213819552401501027456516114 19947324448596409648422932 680984915523385729395431055376
464229931255491570490728593 116056897201806622662340616 1566767862348911999816598536
41539053259439038936610741380448256 309485028304119049798844928 41862894681638674203014108310636544
1654326208210419577152957887909124 1622647277681235497019364140885000 705019270477970750720624413795584
375239471690951008910566402457856 1299381557009430009019334654040064 10148788456238914339378422965256
41538374868586793616444963233759744 52582166709402328656948195718643712 59174346334335693999982700322407432
5894600050019108003609976873701376 15587691119226375228472660963131456 55242054211456742725219767744334128
13691618046117792167782297601800 88281565263987314306237918322475528 41716163058431558534291443069871104
136594918119785146790223669029564416 21493016663017582618319530702411264 85766744090027810676173182356062480
83129040348093799095632994360894464 78016848558710306985751226586785288 10538313471976910435576673793032
21266760887487189420574867511304192 62603021462461557262619267257660420 907094379041451437817870169400840
1391571841613619650936701251326976 18284640426323409591355960176696872 143245451550119024265787953577761
5274855705068804448235541883835920
"""

# Sparse recovered_set exceptions, partitioned by observed and estimated change.
a07_miss = [(19, 24), (27, 22), (57, 34), (57, 39), (71, 24), (73, 31), (87, 25), (87, 31)]
a07_alarm = [(9, 22), (38, 22), (39, 25), (39, 30), (52, 34), (56, 15), (64, 11), (81, 37), (101, 30), (102, 40), (110, 29)]
a07_additional = [(11, 23), (14, 30), (14, 38), (15, 41), (19, 30), (19, 31), (19, 37), (25, 24), (27, 10), (31, 28), (36, 28), (49, 41), (55, 28), (57, 23), (67, 42), (73, 35), (89, 11), (104, 28), (104, 30)]


# ----------------------------------------------------------------------
# Act 8: Changing the executable changes the choices. (24 s)
# ----------------------------------------------------------------------
def act_08(self):
    # The final draft was checked in two rendered segments, joined at beat 83.
    # Its 364 frames include the kit's four setup frames at 15 fps.

    # geometry.csv keyed by (position, layer), then packed in layer order.
    # Two bits per position, low bit = control change, high bit = Pi change.
    packed = (
        55928809827126079682558216240423213306216448,
        56539106072908298546665520023817993996876545948778760536190697286569820160,
        220984785548189292167493786994506483580904688148367943605668686849900672,
        220964565382300041302332232357939578914343647224177661263045267315229192,
        749019589134990779537394540238617483721351849050656,
        441711766195404326690526678890037262418368229228160158876017767558939136,
        239452428277024095841058899733175718538564679013270018,
        1352742283970950502353680355164733054161694439068187819945848219759542400,
        57891848356879249053794025610209523216580108042834683467453593891079454848,
        445162639394509031143035635648460529460908720241738470753992275560235008,
        469318751581758337832912158553741897218395620396362353649022877104078848,
        8395974746807596272990484715670319275544366568896710770200485328538566656,
        5371960139440347849919252547765628163779921774466408347278837415984,
        84808664480289326324689377210856297226219794354324100113541654481729486976,
        7315852394996514296721055236370611698457126263933138431454075452098019328,
        85057122297691858284654494467666773648061762693371504818602683814924910848,
        552143183052087210784978170016841511029028108449534467305422241256177920,
        85692082747372463849962569301486999450670864911429715938979564674697134464,
        115604251308741974185224229104368862952648998460798885461653953450606848,
        7071056075916403150794761131428476860961390013131298833580231455261328384,
        1328886957957723976426400980197639758110346380924097344217669141658599552,
        1766901839016833195294978555990734011105943988082477600122275070222532608,
        31803544146881924334371416005621938946082665571037010039289307972985954304,
        21207571516373293698288292652794336803189047305029612264715098039330671104,
        21202164784142188760750247557869477437650509195020920340236457800318451840,
        490104871213626616751399618562778923197534200801500533023447717012587712,
        1328613212623125708170307748281900106481406053966557295950102232488214528,
        28321966640594746829862236540260118519931005971511498346380164649717858304,
        32280762590406813086443434068364359395210343343158099657344463346204147728,
        88797888739481958829570338549119891381192706144045429520791130138589987584,
        86596211425424766125558647580661632958190126934362739881114075876683677696,
        86582380985534058502525542030437481100234839387750420989883339571954712704,
        14604095271666673151479443394763111120608542056303350896537293453891993728,
        88785359451458308866410383160096876983085785030354285379476085790373576720,
        7099848138881341393416053172650703723561893565212000357003049735812022320,
        77741704804689755715079351169797114153975500771758369517808374712377032896,
        85250374260571940561124818195800950026552551273761989465567778720621527296,
        90551768070618881724927226553644742588608229180375040785025569951067146624,
        1766848775285299191276018498620726800414906643448226596084713255350437890,
        5300595135649548951290885738758999760630702860612514510468367939142418944,
    )
    flags = np.array([[(row >> (2*j)) & 3 for j in range(123)] for row in packed])
    swaps, control = np.divmod(flags, 2)

    # Restore multiplicities at the 86 sites with more than one replacement.
    swaps.flat[[
        1254, 1494, 1548, 1745, 1862, 1899, 2411, 2440, 2516, 2545,
        2724, 2781, 2967, 2978, 3046, 3047, 3093, 3097, 3101, 3111,
        3129, 3178, 3216, 3335, 3339, 3343, 3347, 3387, 3547, 3582,
        3598, 3615, 3621, 3632, 3713, 3760, 3793, 3850, 3950, 4025,
        4073, 4083, 4181, 4197, 4205, 4211, 4254, 4257, 4287, 4318,
        4319, 4323, 4328, 4330, 4380, 4398, 4408, 4443, 4476, 4504,
        4517, 4574, 4621, 4640, 4689, 4696, 4698, 4722, 4738, 4747,
        4809, 4812, 4863, 4871, 4874
    ]] = 2
    swaps.flat[[2563, 2970, 3055, 3131, 4162, 4192, 4196, 4285, 4438]] = 3
    swaps.flat[[3670, 3916]] = 4

    original = 1147
    capture = int(np.count_nonzero(swaps))
    direct = int(control.sum())
    total = control.size
    first, second = 64, 28
    prompt = first + second
    dx, dy = 10 / 122, 5.8 / 39
    w, d = .88 * dx, .82 * dy
    base, ref, joint, split = .15, 1.35, .65, .28
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def P(p, layer, z=0):
        return self.at(dx * (p - 62), dy * (layer - 22.5), z)

    def tint(color, k):
        return rgb_to_color(color_to_rgb(color) * k)

    def lit(color, normal):
        n = normal / np.linalg.norm(normal)
        k = .28 + .72 * max(0, np.dot(n, light))
        return tint(color, k ** (1 / 2.2))

    # Independent cubic subpaths, with manual painter order for Cairo.
    def batch(centres, offsets, color, level, opacity=1, edge=None, width=0):
        v = np.asarray(offsets)
        n = np.cross(v[1] - v[0], v[2] - v[0])
        q = np.asarray(centres).reshape(-1, 1, 3) + v
        a = q[:, :, None, :]
        b = np.roll(a, -1, axis=1)
        points = np.concatenate([a, (2*a+b)/3, (a+2*b)/3, b], axis=2)
        m = VMobject(
            fill_color=lit(color, n), fill_opacity=opacity,
            stroke_color=edge or color, stroke_width=width
        )
        m.set_points(points.reshape(-1, 3))
        return m.set_z_index(level)

    def top(centres, x, y, color, level, **kw):
        a, b = x / 2, y / 2
        return batch(
            centres, [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)],
            color, level, **kw
        )

    def line(a, b, color, width, level, opacity=1):
        return Line(
            a, b, color=color, stroke_width=width,
            stroke_opacity=opacity
        ).set_z_index(level)

    def rim(z, color, level, width=1.6):
        return Rectangle(
            width=10+w, height=5.8+d, stroke_color=color,
            stroke_width=width
        ).move_to(self.at(0, 0, z)).set_z_index(level)

    def slab(x, y, length, depth, z, h, color, level):
        a, b = length / 2, depth / 2
        c = self.at(x, y, z)
        return VGroup(
            batch(c, [
                (-a, -b, -h), (a, -b, -h), (a, -b, 0), (-a, -b, 0)
            ], color, level),
            batch(c, [
                (-a, b, -h), (-a, -b, -h), (-a, -b, 0), (-a, b, 0)
            ], color, level),
            batch(c, [
                (a, -b, -h), (a, b, -h), (a, b, 0), (a, -b, 0)
            ], color, level),
            top(c, length, depth, color, level+1)
        )

    stage = slab(0, 0, 10.52, 6.4, -.07, .33, tint(GRAY, .22), 0)
    stage.add(slab(0, 0, 10.36, 6.24, 0, .07, tint(BLUE, .19), 2))
    for side in (-1, 1):
        feet = [P(62, l, 0) + side * 5.15 * RIGHT for l in range(3, 43)]
        stage.add(batch(feet, [
            (-.1, -d/2, -.3), (.1, -d/2, -.3),
            (.1, -d/2, 0), (-.1, -d/2, 0)
        ], tint(GRAY, .44), 4))
    stage.add(line(
        self.at(-5.2, -3.19, -.12), self.at(5.2, -3.19, -.12),
        GOLD, 1, 5
    ))

    def deck(z, color, level):
        rows = [P(62, l, z) for l in range(3, 43)]
        a = 5 + w/2
        # Orthogonal slots cut forty continuous ribs into all 123 columns.
        slots = [P(p+.5, 22.5, z) for p in range(1, 123)]
        edge = rim(z, color, level+4)
        return VGroup(
            batch(rows, [
                (-a, -d/2, -.075), (a, -d/2, -.075),
                (a, -d/2, 0), (-a, -d/2, 0)
            ], tint(color, .31), level),
            top(rows, 2*a, d, tint(GRAY, .42), level+1),
            top(slots, dx-w, 5.8+d, BG, level+2, opacity=.86),
            top(P(prompt+.5, 22.5, z), dx-w, 5.8+d, GOLD, level+3),
            glow(edge, color, widths=((5, .15),)),
            edge
        )

    lower, upper = deck(base, GRAY, 10), deck(ref, GOLD, 20)
    self.add(stage, lower, upper)

    # Fixed inscriptions use disjoint fade windows during camera moves.
    def plate(body, y, limit, height, upper=False):
        body.scale(min(1, (limit-.38)/body.width, (height-.22)/body.height))
        if isinstance(body, Text):
            body = VMobject(
                fill_color=INK, fill_opacity=1, stroke_width=0
            ).set_points(body.get_all_points())
        bg = RoundedRectangle(
            width=body.width+.38, height=body.height+.22,
            corner_radius=.08, stroke_color=GRAY,
            stroke_width=.7 if upper else 0, stroke_opacity=.55,
            fill_color=BG, fill_opacity=1 if upper else .78
        )
        return VGroup(bg, body.move_to(ORIGIN)).move_to(y*UP)

    def fixed(group):
        return self.fixed(group.set_z_index(500))

    def window(start, end):
        return squish_rate_func(smooth, start, end)

    previous = [None, None]

    def text_change(note, caption, keep=False):
        anims = []
        words = Text(
            caption, font_size=30, slant=ITALIC, color=INK,
            font="Liberation Sans Narrow"
        )
        if isinstance(note, str):
            note = Text(note, font_size=32, color=INK, font="Liberation Sans")
        for slot, body in enumerate((note, words)):
            if keep and slot == 0:
                continue
            old = previous[slot]
            if old is not None:
                anims.append(FadeOut(old, rate_func=window(0, .08)))
            previous[slot] = None
            if body is not None:
                panel = (
                    plate(body, -3.3, 13, .78)
                    if slot else plate(body, 3.15, 11.5, 1.25, True)
                )
                previous[slot] = fixed(panel)
                anims.append(FadeIn(panel, rate_func=window(.08, .19)))
        return anims

    def fraction(n):
        def digits(k):
            return f"{k:,}".replace(",", "{,}")
        return rf"\frac{{{digits(n)}}}{{{digits(total)}}}"

    f34 = (
        r"\text{Original H200 vs Pi}", r"\quad", fraction(original),
        r"\qquad", r"\text{Full capture vs Pi}", r"\quad", fraction(capture)
    )
    f35 = (
        r"A_{\mathrm{original}}", r"\ne", r"A_{\mathrm{capture}}",
        r"\qquad", fraction(direct)
    )

    def card(parts, start, colors):
        terms = parts[start:start+len(colors)]
        formula = MathTex(*terms, font_size=44, color=INK)
        glyphs = [g for g in formula if g.width > 0]
        logical = dict(zip(
            (start+i for i, c in enumerate(colors) if c), glyphs
        ))
        for i, g in logical.items():
            g.set_color(colors[i-start])
        last = logical[max(logical)]
        return VGroup(
            glow(last, last.get_color(), widths=((4, .13),)), formula
        )

    fps = config.frame_rate

    def beat(end, hold, phi, theta, center, rate, *animations):
        # Round at frame boundaries to prevent cumulative drift at 15 fps.
        h = round(hold*fps) / fps
        move = round((end-self.now()-h)*fps) / fps
        self.cam(
            center=self.at(*center), phi=phi,
            theta=theta-rate*h/DEGREES,
            zoom=1, run_time=move-1e-6, added=animations
        )
        self.orbit(rate)
        self.wait(h-1e-6)
        self.stop_orbit()
        self.until(end)

    # 76 — Descend immediately into the two complete population decks.
    title = VGroup(*(
        Text(s, font_size=68, weight=BOLD, color=INK, font="Liberation Sans")
        for s in ("Changing the executable", "changes the choices.")
    )).arrange(DOWN, buff=.22)
    head = fixed(plate(title, 0, 13.4, 2.7))
    fade = round(.45*fps)/fps
    self.cam(
        center=self.at(-.45, -.24, .65), phi=56, theta=-99, zoom=1,
        run_time=fade-1e-6, added=[FadeIn(head)]
    )
    self.orbit(-.075)
    self.wait(2-2*fade-1e-6)
    self.stop_orbit()
    self.cam(
        center=self.at(-.6, -.35, .8), phi=63, theta=-106, zoom=1,
        run_time=fade-1e-6, added=[FadeOut(head)]
    )
    self.until(4)

    # 77 — Matched replay batches, registered across the two depths.
    def reflection(start, count):
        return VGroup(*(
            top(
                [P(p, 22.5, z) for p in range(start, start+count)],
                w, 5.8+d, GOLD, level, opacity=.64
            )
            for z, level in ((base, 16), (ref, 26))
        ))

    flashes = VGroup(
        reflection(1, first),
        reflection(first+1, second),
        *(reflection(p, 1) for p in range(prompt+1, 124))
    )
    pulse = LaggedStart(*(
        FadeIn(
            m, rate_func=there_and_back,
            run_time=.46 if i < 2 else .13
        )
        for i, m in enumerate(flashes)
    ), lag_ratio=.32)
    beat(
        6.4, .7, 58, -118, (-.65, 0, .65), -.05, pulse,
        *text_change(
            "Original quantized GGUF · FP32 KV",
            f"The H200 replay matched input IDs in batches of {first}, then {second}, then singles."
        )
    )
    self.remove(*flashes)

    # 78 — Only the aggregate is available for the original executable.
    track = slab(0, -3.05, 9.6, .16, base, .12, tint(GRAY, .46), 30)

    def extent(n):
        length = 9.6*n/total
        return slab(
            -4.8+length/2, -3.05, length, .16,
            base, .12, CORAL, 32
        )

    bar = extent(original)
    beat(
        8.4, .6, 65, -128, (-.15, .1, .85), -.05,
        FadeIn(track),
        FadeIn(bar, scale=.01, shift=RIGHT*4.8*original/total),
        *text_change(
            card(f34, 0, [OLIVE, None, CORAL]),
            f"The original H200 executable disagreed with the Pi on {original:,} selections."
        )
    )

    def relief(field, z, unit, half=0):
        result = VGroup()
        for row in range(39, -1, -1):
            for k in range(1, int(field[row].max())+1):
                at = [
                    P(p+1, row+3, z+k*unit)
                    for p in np.flatnonzero(field[row] >= k)
                ]
                a, b, h = w/2, d/2, unit+half
                level = 40 + 9*(39-row) + k
                result.add(
                    batch(at, [
                        (-a, b, -h), (-a, -b, -h),
                        (-a, -b, 0), (-a, b, 0)
                    ], tint(CORAL, .62), level),
                    batch(at, [
                        (-a, -b, -h), (a, -b, -h),
                        (a, -b, 0), (-a, -b, 0)
                    ], CORAL, level),
                    top(
                        at, w, d, GOLD if half else CORAL, level,
                        edge=INK if half else GOLD, width=.65
                    )
                )
                if half:
                    low = np.array(at)-h*OUT
                    result.add(
                        top(low, w, d, OLIVE, level-1),
                        batch(low, [
                            (-a, -b, 0), (a, -b, 0),
                            (a, -b, .04), (-a, -b, .04)
                        ], GRAY, level)
                    )
        return result

    # 79 — The instrumented comparison carries measured replacement counts.
    pi = relief(swaps, ref, .38)
    beat(
        10.4, .6, 65, -138, (.2, .15, .85), -.05,
        Transform(bar, extent(capture)),
        FadeIn(pi, rate_func=window(.15, .9)),
        *text_change(
            card(f34, 4, [GOLD, None, GOLD]),
            f"Full capture differed on {capture:,} selections. All our geometry uses this reference."
        )
    )

    # 80 — Remove the Pi mask before opening the direct control contacts.
    contacts = relief(control, joint, split, split)
    criterion = card(f35, 0, [OLIVE, GOLD, GOLD, None, CORAL])
    beat(
        12.4, .6, 68, -128, (.5, -.15, .8), .05,
        *(FadeOut(m, rate_func=window(0, .17)) for m in (pi, track, bar)),
        *(
            ApplyMethod(
                m.shift, (joint-z)*OUT, rate_func=window(.17, .8)
            )
            for m, z in ((lower, base), (upper, ref))
        ),
        FadeIn(contacts, rate_func=window(.62, 1)),
        *text_change(
            criterion,
            "Compare the two executables directly on the very same H200."
        )
    )
    self.remove(lower)

    # 81 — Preserve the direct comparison formula throughout the orbit.
    beat(
        14.8, .7, 57, -116, (0, .45, .85), .087,
        *text_change(
            None,
            f"Those nearly equal totals conceal {direct:,} different selections across {total:,} decisions.",
            keep=True
        )
    )

    # 82 — Coincident reflections represent the repeated captures.
    outline = rim(joint, INK, 410, 2)

    def sweep():
        glint = line(
            self.at(-5, -2.9-d/2, joint),
            self.at(-4.5, -2.9-d/2, joint),
            GOLD, 5, 411
        )
        return VGroup(glow(glint, GOLD), glint)

    echoes = [sweep(), sweep()]
    self.add(*echoes)
    beat(
        17.2, .7, 62, -104, (-.45, .25, .75), .05,
        FadeIn(outline, shift=.35*OUT, rate_func=window(0, .65)),
        *(e.animate.shift(9.5*RIGHT) for e in echoes),
        *text_change(
            "FP32 router matrices and biases matched byte for byte",
            "Original routes repeated exactly. Both full-capture runs produced identical route and state file hashes."
        )
    )
    self.remove(outline, *echoes)

    # 83 — Reconstruct the H200-to-Pi slice at one closed control contact.
    plane = {
        100: (-1.2494195943303399, -1.2229309577596905,
              -0.0631267839765771, 9.8434476852417),
        179: (-1.0022561672732637, 2.541022170165786,
              -0.058340658849211906, 9.711394309997559),
        30: (-1.6316233171479686, -0.08334074057864282,
             -0.07721950848162312, 9.857453346252441),
        205: (-0.2627978566049509, 0.1533341599552471,
              -0.05142645798235641, 9.859454154968262),
        190: (-0.40725887482210554, 0.11952028861808454,
              -0.012784440688924904, 9.81523609161377),
        37: (-0.5714119610866222, 0.07278658211135042,
             -0.00032579496057166465, 9.840246200561523),
        2: (-0.6793567738565107, 0.17896472706339997,
            -0.0021415761615581046, 9.827441215515137),
        15: (-1.1035942984063967, 0.12316812108317951,
             -0.004720153616795536, 9.854452133178711),
    }
    step = (.22531891987992142, 5.945512483482283)
    site = P(16, 16, joint)
    center = P(16, 16) + np.array([.65, .25, 1.05])

    def score(i, x, y):
        z, u, v, bias = plane[i]
        return np.sqrt(
            np.logaddexp(0, z+u*step[0]*x+v*step[1]*y)
        ) + bias

    corners = [
        score(i, x, y)
        for i in plane for x in (0, 1) for y in (0, 1)
    ]
    lo, hi = min(corners), max(corners)

    def point(i, x, y):
        height = 0 if i is None else 1.4*(score(i, x, y)-lo)/(hi-lo)
        return center + np.array([2.8*(x-.5), 1.65*(y-.5), height])

    left, right = 0., 1.
    for _ in range(60):
        t = (left+right)/2
        if score(100, t, t) > score(179, t, t):
            left = t
        else:
            right = t
    cross = point(100, t, t)

    # Preserve the control heights while dimming the surrounding relief.
    shade = top(
        self.at(0, 0, joint+split), 10.4, 6.3, BG, 415, opacity=.64
    )
    section = VGroup(
        line(site, center, GOLD, 3, 417),
        batch(center, [
            (-1.4, .825, 0), (1.4, .825, 0),
            (1.4, .825, 1.4), (-1.4, .825, 1.4)
        ], BG, 417, opacity=.93),
        top(center, 2.8, 1.65, BG, 418, opacity=.94, edge=GRAY, width=1)
    )
    for k in (.46, .54):
        section.add(
            line(point(None, k, 0), point(None, k, .07), BLUE, 2, 419),
            line(point(None, 0, k), point(None, .04, k), OLIVE, 2, 419)
        )

    # Both surfaces share the same fitted score datum and vertical scale.
    for y in reversed(range(7)):
        for x in range(10):
            ids = sorted(
                (100, 179),
                key=lambda i: score(i, (x+.5)/10, (y+.5)/7)
            )
            for i in ids:
                c = CORAL if i == 100 else BLUE
                q = [
                    point(i, (x+j)/10, (y+k)/7)
                    for j, k in ((0, 0), (1, 0), (1, 1), (0, 1))
                ]
                n = np.cross(q[1]-q[0], q[3]-q[0])
                section.add(Polygon(
                    *q, fill_color=lit(c, n), fill_opacity=.86,
                    stroke_color=c, stroke_width=.65
                ).set_z_index(420))

    # Segmented paths distinguish mathematical interpolation from endpoints.
    for i in plane:
        c = {100: CORAL, 179: BLUE, 30: GOLD}.get(i, OLIVE)
        path = VMobject(
            stroke_color=c,
            stroke_width=3 if i in (100, 179, 30) else 2
        )
        path.set_points_as_corners([
            point(i, s, s) for s in np.linspace(0, 1, 51)
        ])
        dash = DashedVMobject(path, num_dashes=16, dashed_ratio=.76)
        section.add(path.set_points(dash.get_all_points()).set_z_index(421))
        if i in (100, 179):
            for u in (0, 1):
                end = point(i, u, u)
                section.add(Dot(end, radius=.047, color=c).rotate(
                    60*DEGREES, RIGHT, about_point=end
                ).set_z_index(422))

    star = Dot(cross, radius=.073, color=INK).rotate(
        60*DEGREES, RIGHT, about_point=cross
    ).set_z_index(425)
    section.add(glow(star, GOLD), star)
    beat(
        19.6, .7, 67, -92, (-2.35, -.7, .85), .05,
        FadeIn(shade, rate_func=window(0, .4)),
        FadeIn(
            section, scale=.05, target_position=site,
            rate_func=window(.03, .69)
        ),
        *text_change(
            None,
            "Different closing speeds explain the local reversal. Measured direction helps reconstruct the exchange."
        )
    )

    # 84 — Return the reconstruction to its measured location.
    beat(
        22.2, .8, 60, -80, (-.35, .15, .75), .081,
        FadeOut(shade, rate_func=window(.25, .75)),
        FadeOut(
            section, scale=.03, target_position=site,
            rate_func=window(0, .63)
        ),
        *text_change(
            "Independent prompts and stable capture are needed.",
            "The comparison leaves the cause unresolved, including any role of hardware or instrumentation."
        )
    )

    # 85 — Sweep the measured contacts during the uninterrupted return.
    flash = sweep()
    glints = VGroup()
    for start in range(0, 123, 8):
        hits = [
            P(p+start+1, r+3, joint+split)
            for r, p in np.argwhere(control[:, start:start+8])
        ]
        if hits:
            glints.add(top(hits, w, d, INK, 412, edge=INK, width=1))
    ripple = LaggedStart(*(
        FadeIn(m, rate_func=there_and_back) for m in glints
    ), lag_ratio=.24)
    self.add(flash)
    self.pull_back(
        run_time=.6,
        added=[
            *(FadeOut(m) for m in previous),
            flash.animate.shift(9.5*RIGHT),
            ripple
        ]
    )
    self.remove(flash, *glints)
    self.until(22.8)


class SubstrateTheEighthExpertJourney(MythosKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06, 7: act_07, 8: act_08}
