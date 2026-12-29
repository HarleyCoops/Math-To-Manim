"""ReciprocityTwoWorldsStory: a Mythos film in 8 acts, 236 s.

Prompt: Let’s explore this repo of mine and begin visually telling this story https://github.com/HarleyCoops

Written act by act by the Mythos chain (mythos.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
from manim.utils.exceptions import EndSceneEarlyException
from manim.utils.rate_functions import squish_rate_func
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'ReciprocityTwoWorldsStory', 'palette': {'background': '#0c0c0b', 'text': '#faf9f5', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'Two Worlds', 'seconds': 26.0}, {'n': 2, 'title': 'Count the Solutions', 'seconds': 28.0}, {'n': 3, 'title': 'Each Prime Moves a Triangle', 'seconds': 32.0}, {'n': 4, 'title': 'A Wave That Never Saw the Equation', 'seconds': 32.0}, {'n': 5, 'title': 'The Match', 'seconds': 36.0}, {'n': 6, 'title': 'It Happens Again', 'seconds': 26.0}, {'n': 7, 'title': 'One List, Two Owners', 'seconds': 36.0}, {'n': 8, 'title': 'What We Know Tonight', 'seconds': 20.0}]}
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
#: ``M2M_STILL_AT``: stop at the first animation that ends at or after this act time.
STILL_AT = float(os.environ["M2M_STILL_AT"]) if os.environ.get("M2M_STILL_AT") else None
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



def _rgb(color):
    return np.array(ManimColor(color).to_rgb(), dtype=float)


def _ramp(colors, t):
    stops = [_rgb(c) for c in colors]
    if len(stops) == 1:
        return stops[0]
    x = float(np.clip(t, 0.0, 1.0)) * (len(stops) - 1)
    i = min(int(x), len(stops) - 2)
    return stops[i] + (x - i) * (stops[i + 1] - stops[i])


def _light_faces(faces, colors, value, opacity, ambient=0.5):
    """Colour each face by ``value`` and light it by the angle to LIGHT_DIR."""
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    centres = [f.get_center() for f in faces]
    values = np.array([float(value(c)) for c in centres])
    low, span = values.min(), max(float(np.ptp(values)), 1e-9)
    for face, v in zip(faces, values):
        a = face.get_anchors()
        normal = np.cross(a[2] - a[0], a[len(a) // 2 + 1] - a[1])
        size = np.linalg.norm(normal)
        lit = abs(float(np.dot(normal / size, light))) if size > 1e-12 else 0.5
        rgb = _ramp(colors, (v - low) / span) * (1.2 * (ambient + (1.0 - ambient) * lit))
        face.self_lit = True  # Manim's own shading would wash the colour out
        color = ManimColor(tuple(np.clip(rgb + 0.22 * lit ** 12, 0.0, 1.0)))
        face.set_fill(color, opacity=opacity)
        # A stroke in the colour of the face closes the hairline between faces.
        face.set_stroke(color, width=0.7, opacity=opacity)


def lit_surface(func, u_range, v_range, colors=None, resolution=(28, 20), value=None, opacity=1.0):
    """A smooth, lit surface: ``func(u, v)`` gives a world point (use ``self.at``).

    ``colors`` is a ramp from the lowest to the highest ``value(point)``; the
    default value is the height z. Keep ``resolution`` at 600 faces or fewer.
    """
    s = Surface(func, u_range=list(u_range), v_range=list(v_range), resolution=resolution,
                checkerboard_colors=False, stroke_width=0)
    _light_faces(list(s), colors or (BLUE, GOLD, CORAL), value or (lambda p: p[2]), opacity)
    return s


def glow_tube(func, t_range, color=None, radius=0.05, samples=48, sides=6, halo=True):
    """A lit tube along the space curve ``func(t)``, in a soft halo.

    The tube is depth-sorted with other solids: lift a curve on a surface about
    0.15 above it. The halo is not: it shines
    through them. ``tube.core`` is the solid part, ``tube.halo`` the glow.
    """
    color = color or GOLD
    ts = np.linspace(t_range[0], t_range[1], samples + 1)
    pts = np.array([func(t) for t in ts], dtype=float)
    tangents = np.gradient(pts, axis=0)
    tangents /= np.maximum(np.linalg.norm(tangents, axis=1, keepdims=True), 1e-9)
    normal = np.cross(tangents[0], OUT if abs(tangents[0][2]) < 0.9 else RIGHT)
    rings = []
    for p, tangent in zip(pts, tangents):
        normal = normal - np.dot(normal, tangent) * tangent
        normal = normal / max(np.linalg.norm(normal), 1e-9)
        other = np.cross(tangent, normal)
        rings.append([p + radius * (np.cos(a) * normal + np.sin(a) * other)
                      for a in np.linspace(0, TAU, sides, endpoint=False)])
    core = VGroup()
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            m = (k + 1) % sides
            face = VMobject(shade_in_3d=True)
            face.set_points_as_corners([a[k], b[k], b[m], a[m], a[k]])
            core.add(face)
    _light_faces(list(core), (color,), lambda p: 0.0, 1.0, ambient=0.6)
    glow_lines = VGroup()
    if halo:
        for width, opacity in ((9, 0.22), (20, 0.09), (36, 0.04)):
            line = VMobject().set_points_smoothly(list(pts))
            glow_lines.add(line.set_stroke(color, width=width, opacity=opacity))
    tube = VGroup(glow_lines, core)
    tube.core, tube.halo = core, glow_lines
    return tube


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
        shade = self.camera.modified_rgbas
        self.camera.modified_rgbas = lambda m, rgbas: (
            rgbas if getattr(m, "self_lit", False) else shade(m, rgbas))
        self._t0 = None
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
            if STILL_AT is not None:
                raise EndSceneEarlyException()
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
            if STILL_AT is not None:
                self.renderer.update_frame(self, ignore_skipping=True)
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
    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        if STILL_AT is not None and self._t0 is not None and self.now() >= STILL_AT:
            raise EndSceneEarlyException()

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

    def depth_fade(self, mob, strength=0.6, reach=5.0):
        """Aerial perspective: faces far from the camera sink toward the background.

        ``strength`` is the most colour a face loses and ``reach`` the distance
        behind and before the station centre over which it is lost. It follows
        the camera. Use it on one large lit surface, not on text.
        """
        faces = [f for f in mob.family_members_with_points() if f.shade_in_3d]
        base = [(f.fill_rgbas.copy(), f.stroke_rgbas.copy()) for f in faces]
        back = _rgb(BG)

        def fade(_m):
            view = self.camera.get_rotation_matrix()[2]
            for f, (fill, stroke) in zip(faces, base):
                depth = float(np.dot(f.get_center() - self.S, view))
                k = strength * float(np.clip(0.5 - depth / (2.0 * reach), 0.0, 1.0))
                f.fill_rgbas[:, :3] = fill[:, :3] * (1 - k) + back * k
                f.stroke_rgbas[:, :3] = stroke[:, :3] * (1 - k) + back * k

        mob.add_updater(fade, call_updater=True)
        return mob

    # ------------------------------------------------------------ fixed-in-frame text
    @staticmethod
    def _after(old, new):
        """Old text leaves in the first half, new text comes in the second."""
        for a in old:
            a.set_rate_func(squish_rate_func(smooth, 0.0, 0.5))
        for a in new:
            a.set_rate_func(squish_rate_func(smooth, 0.5, 1.0) if old else smooth)
        return old + new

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
            anims = self._after(anims, [FadeIn(new)])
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
            anims = self._after(anims, [FadeIn(new)])
            self._card = new
        anims += list(added)
        if anims:
            self.play(*anims, run_time=run_time)
        return body

import math
from collections import Counter


# ----------------------------------------------------------------------
# Act 1: Two Worlds (26 s)
# ----------------------------------------------------------------------
def act_01(self):
    back = np.array(ManimColor(BG).to_rgb(), dtype=float)
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    # ------------------------------------------------------------ helpers
    class Ref:
        """Depth-sorting point of a face, computed when the camera asks for it."""

        def __init__(self, func):
            self.func = func

        def get_center(self):
            return self.func()

        def __deepcopy__(self, memo):
            return self

    def rgb(color):
        return np.array(ManimColor(color).to_rgb(), dtype=float)

    def rot(axis, angle):
        return rotation_matrix(angle, np.array(axis, dtype=float))

    def window(a, b, total):
        """Rate function: the change runs from second a to second b of a play."""
        return squish_rate_func(smooth, a / total, min(b / total, 1.0))

    def keep_base(mob):
        for f in mob.family_members_with_points():
            f.base_rgb = (f.fill_rgbas[:, :3].copy(), f.stroke_rgbas[:, :3].copy())
        mob.lit = 1.0
        return mob

    def paint(mob, k):
        """Light level k: 0 is the background colour, 1 is full light. Stays solid."""
        mob.lit = k
        for f in mob.family_members_with_points():
            fill, stroke = f.base_rgb
            f.fill_rgbas[:, :3] = fill * k + back * (1 - k)
            f.stroke_rgbas[:, :3] = stroke * k + back * (1 - k)

    def relight(mob, k1, a, b, total):
        k0 = mob.lit
        return UpdateFromAlphaFunc(mob, lambda m, s: paint(m, k0 + (k1 - k0) * s),
                                   rate_func=window(a, b, total))

    def caption_with(text, a, b, total, gone=0.4):
        """Caption change that plays inside a camera move of ``total`` seconds."""
        out = self._caption_out()
        for x in out:
            x.set_rate_func(window(0.0, gone, total))
        if text is None:
            return out
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        if words.width > 13.0:
            words.scale_to_fit_width(13.0)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3,
                          stroke_width=0, fill_color=BG, fill_opacity=0.8)
        new = self.fixed(VGroup(plate, words).to_edge(DOWN, buff=0.35))
        self._cap = new
        return out + [FadeIn(new, rate_func=window(a, b, total))]

    # The floor outline must lie behind the solids of the two lands.
    floor_ref = Ref(lambda: self.at(0, 0, -60))
    deck_ref = Ref(lambda: self.at(0, 0, -40))
    self.deck.set_shade_in_3d(True)
    self.deck.self_lit = True
    self.deck.z_index_group = floor_ref

    # ------------------------------------------------------------ the two decks
    def make_deck(cx, colors):
        # Nested discs, largest first: a smooth fall of light with no pie slices.
        dark, bright = rgb(colors[0]), rgb(colors[1])
        top = VGroup()
        for i in range(16):
            s = i / 15
            tone = ManimColor(tuple(dark + (bright - dark) * s))
            disc = Circle(radius=2.8 * (1 - 0.94 * s), stroke_width=0,
                          fill_color=tone, fill_opacity=1.0)
            disc.move_to(self.at(cx, 0, -0.4)).set_shade_in_3d(True)
            disc.self_lit = True
            top.add(disc)
        rim = lit_surface(
            lambda h, t: self.at(cx + 2.8 * math.cos(t), 2.8 * math.sin(t), -0.4 - h),
            (0.0, 0.24), (0, TAU), colors=(colors[1], colors[1]), resolution=(1, 36))
        deck = VGroup(rim, top)
        for f in deck.family_members_with_points():
            f.z_index_group = deck_ref
        return keep_base(deck)

    a1_coral_deck = make_deck(-4.4, ("#2a1a14", "#4a2a1e"))
    a1_blue_deck = make_deck(4.4, ("#121a24", "#1d2c3e"))

    # ------------------------------------------------------------ the prism
    centre = self.at(-4.4, 0, 1.3)
    lean = rot(RIGHT, 40 * DEGREES)
    R, H, BALL = 1.9, 0.18, 0.27
    corners = [R * np.array([math.cos(a), math.sin(a), 0.0])
               for a in (PI / 2, PI / 2 + TAU / 3, PI / 2 + 2 * TAU / 3)]
    normal = np.array([0.0, 0.0, 1.0])            # own normal axis
    spine = corners[0] / np.linalg.norm(corners[0])  # in-plane axis: centre to a corner
    pose = {"q": np.eye(3)}                       # motion of the triangle in its own frame

    def world(p):
        return centre + lean @ (pose["q"] @ p)

    a1_prism = VGroup()
    a1_prism.lit = 1.0
    slabs = []

    def add_face(points, face_normal, color, edge, width):
        f = Polygon(*points, stroke_width=width, stroke_color=edge,
                    fill_color=color, fill_opacity=1.0)
        f.set_shade_in_3d(True)
        f.self_lit = True
        f.joint_type = LineJointType.ROUND
        mid = np.mean(points, axis=0)
        f.z_index_group = Ref(lambda: world(mid))
        slabs.append((f, f.points.copy(), np.array(face_normal, dtype=float),
                      rgb(color), rgb(edge)))
        a1_prism.add(f)

    up = H * normal
    add_face([c + up for c in corners], normal, "#d97757", "#f3b79f", 2)
    add_face([c - up for c in corners], -normal, "#8f4630", "#d97757", 2)
    for i in range(3):
        c, d = corners[i], corners[(i + 1) % 3]
        out = (c + d) / np.linalg.norm(c + d)
        add_face([c + up, d + up, d - up, c - up], out, "#8f4630", "#8f4630", 0.7)

    balls = []
    for c in corners:
        ball = lit_surface(
            lambda u, v: BALL * np.array([math.sin(u) * math.cos(v),
                                          math.sin(u) * math.sin(v), math.cos(u)]),
            (0.001, PI - 0.001), (0, TAU), colors=(CORAL, CORAL), resolution=(8, 14))

        def ball_ref(f, c=c):
            def where():
                view = self.camera.get_rotation_matrix()[2]
                # Seen almost edge-on, a far ball goes behind the slab.
                edge_on = abs(float(np.dot(lean @ (pose["q"] @ normal), view))) < 0.15
                far = float(np.dot(world(c) - centre, view)) < 0
                return f.get_center() + view * (-4.0 if edge_on and far else 4.0)
            return Ref(where)

        for f in ball.family_members_with_points():
            f.z_index_group = ball_ref(f)
            balls.append((f, f.points.copy(), c, f.fill_rgbas[:, :3].copy()))
        a1_prism.add(ball)

    def place(k=None):
        """Put every face where the pose says, and light it there."""
        k = a1_prism.lit if k is None else k
        a1_prism.lit = k
        m = lean @ pose["q"]
        for f, pts, nrm, col, edge in slabs:
            f.points = centre + pts @ m.T
            level = 0.62 + 0.46 * max(0.0, float(np.dot(m @ nrm, light)))
            f.fill_rgbas[:, :3] = np.clip(col * level, 0, 1) * k + back * (1 - k)
            f.stroke_rgbas[:, :3] = np.clip(edge * level, 0, 1) * k + back * (1 - k)
        for f, pts, c, col in balls:
            f.points = pts + world(c)
            f.fill_rgbas[:, :3] = col * k + back * (1 - k)
            f.stroke_rgbas[:, :3] = col * k + back * (1 - k)

    def light_prism(k1, a, b, total):
        k0 = a1_prism.lit
        return UpdateFromAlphaFunc(a1_prism, lambda m, s: place(k0 + (k1 - k0) * s),
                                   rate_func=window(a, b, total))

    def move_prism(axis, angle):
        q0 = pose["q"].copy()

        def step(m, s):
            pose["q"] = rot(axis, s * angle) @ q0
            place()

        return UpdateFromAlphaFunc(a1_prism, step, rate_func=smooth)

    # ------------------------------------------------------------ the equation
    a1_cubic = MathTex("x^3", "-", "x", "-", "1", "=", "0", font_size=52, color=CORAL)
    a1_cubic.move_to(self.at(-4.4, -2.0, -0.3))

    # ------------------------------------------------------------ the wave
    r_max = 0.8

    def f_q(q):
        value = q
        for m in range(1, 61):
            value *= (1 - q ** m) * (1 - q ** (23 * m))
        return value

    def wave_point(r, t):
        q = complex(r * math.cos(t), r * math.sin(t))
        s = 2.5 * r / r_max
        return self.at(4.4 + s * math.cos(t), s * math.sin(t), 0.9 + 0.75 * f_q(q).real)

    a1_wave = VGroup(*[
        lit_surface(wave_point, (0.001, r_max), (k * TAU / 12, (k + 1) * TAU / 12),
                    colors=(BLUE, BLUE), resolution=(14, 6))
        for k in range(12)])
    for f in a1_wave.family_members_with_points():
        # One blue everywhere; stronger light contrast than the default, for the relief.
        a = f.get_anchors()
        nrm = np.cross(a[2] - a[0], a[len(a) // 2 + 1] - a[1])
        nrm = nrm / max(np.linalg.norm(nrm), 1e-12)
        lit = max(0.0, float(np.dot(nrm if nrm[2] > 0 else -nrm, light)))
        tone = ManimColor(tuple(np.clip(rgb(BLUE) * (0.42 + 0.78 * lit), 0, 1)))
        f.set_fill(tone, opacity=1.0).set_stroke(tone, width=0.7, opacity=1.0)
    keep_base(a1_wave)

    # ============================================================ beat 1: headline
    lines = VGroup(Text("Two worlds.", font_size=72, color=INK, weight=BOLD),
                   Text("The same numbers.", font_size=72, color=INK, weight=BOLD))
    lines.arrange(DOWN, buff=0.45)
    plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                      stroke_width=0, fill_color=BG, fill_opacity=0.92)
    a1_headline = self.fixed(VGroup(plate, lines))
    self.play(FadeIn(a1_headline), run_time=0.8)
    self.wait(1.8)
    self.play(FadeOut(a1_headline), run_time=0.6)
    self.remove(a1_headline)
    self.until(5.2)

    # ============================================================ beat 2: the coral land
    paint(a1_coral_deck, 0.0)
    place(0.0)
    self.add(a1_coral_deck, a1_prism)
    self.cam(center=self.at(-4.4, -0.5, 0.1), phi=62, theta=-100, zoom=1.0, run_time=2.4,
             added=[relight(a1_coral_deck, 1.0, 0, 0.8, 2.4),
                    light_prism(1.0, 0, 0.8, 2.4),
                    FadeIn(a1_cubic, rate_func=window(0, 0.8, 2.4)),
                    *caption_with("One small equation. Which numbers solve it?", 0.5, 1.1, 2.4)])
    self.orbit(0.06)
    self.play(move_prism(normal, TAU / 3), run_time=1.6)
    self.until(10.2)

    # ============================================================ beat 3: the flip
    self.orbit(0.08)
    self.caption("A triangle can be turned, flipped, or left alone.", run_time=0.4,
                 added=[dim(a1_cubic, 0.35)])
    self.play(move_prism(spine, PI), run_time=2.0)
    self.until(14.2)

    # ============================================================ beat 4: the blue land
    paint(a1_blue_deck, 0.0)
    paint(a1_wave, 0.0)
    self.cam(center=self.at(4.4, 0, 0.3), phi=60, theta=-76, zoom=1.0, run_time=2.8,
             added=[relight(a1_coral_deck, 0.25, 0, 0.8, 2.8),
                    light_prism(0.25, 0, 0.8, 2.8),
                    FadeOut(a1_cubic, rate_func=window(0, 0.8, 2.8)),
                    relight(a1_blue_deck, 1.0, 1.8, 2.8, 2.8),
                    relight(a1_wave, 1.0, 1.8, 2.8, 2.8),
                    *caption_with("Far away, a wave. It was built only by multiplying.",
                                  1.4, 2.0, 2.8)])
    self.orbit(0.08)
    self.until(18.8)

    # ============================================================ beat 5: both lands
    a1_schematic_note = self.fixed(
        Text("schematic", font_size=28, color=GRAY).to_corner(UR, buff=0.45))
    self.cam(center=self.at(0, 0, 0), phi=66, theta=-84, zoom=0.85, run_time=2.4,
             added=[relight(a1_coral_deck, 1.0, 0, 1.8, 2.4),
                    light_prism(1.0, 0, 1.8, 2.4),
                    FadeIn(a1_schematic_note, rate_func=window(0.8, 1.6, 2.4)),
                    *caption_with("Neither one was built from the other. Yet they share a list.",
                                  0.4, 0.9, 2.4)])
    self.orbit(0.06)
    self.play(move_prism(normal, TAU / 3), run_time=2.0)
    self.until(23.3)

    # ============================================================ beat 6: back to rest
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.4,
             added=[FadeOut(a1_schematic_note, rate_func=window(0, 0.4, 1.4)),
                    *caption_with(None, 0, 0, 1.4)])
    self.deck.set_shade_in_3d(False)


# ----------------------------------------------------------------------
# Act 2: Count the Solutions (28 s)
# ----------------------------------------------------------------------
def act_02(self):
    # ------------------------------------------------------------ mathematics
    def cubic(x):
        return x ** 3 - x - 1

    def roots(p):
        return [x for x in range(p) if cubic(x) % p == 0]

    PRIMES = [2, 5, 7, 59]
    SOL = {p: roots(p) for p in PRIMES}
    COUNT = {p: len(SOL[p]) for p in PRIMES}
    BAD = 23
    BAD_ROOTS = roots(BAD)
    # a root is double when the derivative 3x^2 - 1 vanishes there as well
    DOUBLE = [x for x in BAD_ROOTS if (3 * x * x - 1) % BAD == 0]
    DISC = -4 * (-1) ** 3 - 27 * (-1) ** 2

    TUBE = 0.12
    RINGS = {2: ((-5.8, 0.2), 0.65), 5: ((-3.5, 0.2), 0.95),
             7: ((-0.7, 0.2), 1.15), 59: ((3.7, 0.2), 2.5)}
    BIG_C, BIG_R = (0.0, 0.8), 1.7

    def spot(c, R, x, p, z=0.0):
        a = PI / 2 - TAU * x / p
        return self.at(c[0] + R * math.cos(a), c[1] + R * math.sin(a), z)

    def rgb(color):
        return np.array(ManimColor(color).to_rgb(), dtype=float)

    # ------------------------------------------------------------ lit solids
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def shape(solid, grid, keep=None):
        """Put the faces of ``solid`` on a grid of points and light them."""
        a, b = grid[:-1, :-1], grid[1:, :-1]
        c, d = grid[1:, 1:], grid[:-1, 1:]
        quads = np.stack([a, b, c, d, a], axis=2)
        if keep is not None:
            quads = quads[:, keep]
        quads = quads.reshape(-1, 5, 3)
        if len(solid) == 0:
            for _ in quads:
                f = VMobject(shade_in_3d=True)
                f.self_lit = True
                f.set_fill(solid.hue, opacity=1.0)
                f.set_stroke(solid.hue, width=0.8, opacity=1.0)
                solid.add(f)
        n = np.cross(quads[:, 2] - quads[:, 0], quads[:, 3] - quads[:, 1])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        lit = np.clip(n @ light * solid.side, 0.0, 1.0)
        base = rgb(solid.hue)
        for f, q, k in zip(solid, quads, lit):
            col = np.clip(base * (0.56 + 0.52 * k) + 0.10 * k ** 10, 0, 1)
            f.set_points_as_corners(q)
            f.fill_rgbas[:, :3] = col
            f.stroke_rgbas[:, :3] = col
        return solid

    def new_solid(hue, side):
        s = VGroup()
        s.hue, s.side = hue, side
        return s

    SIDES = 8
    UPPER = [0, 1, 2, 3, 4, 7]  # the two lowest faces are never seen

    def tube_grid(pts, headings):
        ang = np.linspace(0, TAU, SIDES + 1)
        left = np.stack([-np.sin(headings), np.cos(headings), 0 * headings], axis=1)
        up = np.array([0.0, 0.0, 1.0])
        return (pts[:, None, :] + TUBE * (np.cos(ang)[None, :, None] * left[:, None, :]
                                          + np.sin(ang)[None, :, None] * up))

    def ring_grid(c, R, n):
        a = np.linspace(PI / 2, PI / 2 - TAU, n + 1)
        pts = np.stack([c[0] + R * np.cos(a), c[1] + R * np.sin(a), 0 * a], axis=1) + self.S
        return tube_grid(pts, a - PI / 2)

    def ring_tube(c, R, n, hue=OLIVE):
        return shape(new_solid(hue, -1), ring_grid(c, R, n), UPPER)

    def set_post(post, base, r, h):
        cap = min(r, h)
        prof = [(r, 0.0), (r, h - cap)] + [
            (r * math.cos(t), h - cap + cap * math.sin(t)) for t in np.linspace(0, PI / 2, 5)[1:]]
        ang = np.linspace(0, TAU, 21)
        grid = np.array([[base + np.array([q * math.cos(t), q * math.sin(t), z])
                          for q, z in prof] for t in ang])
        return shape(post, grid)

    def make_post(base, r, h, hue=CORAL):
        post = set_post(new_solid(hue, 1), base, r, h)
        post.spec = (base, r, h)
        return post

    def rise(post, start, end):
        base, r, h = post.spec
        return UpdateFromAlphaFunc(
            post, lambda m, a: set_post(m, base, 0.03 + (r - 0.03) * min(1.0, 3 * a), 0.05 + (h - 0.05) * a),
            rate_func=squish_rate_func(smooth, start, end))

    # ------------------------------------------------------------ balls that face the camera
    CIRCLE = Circle(radius=1.0).points.copy()

    def view_axes(phi=None, theta=None):
        phi = self.camera.get_phi() if phi is None else phi * DEGREES
        theta = self.camera.get_theta() if theta is None else theta * DEGREES
        right = np.array([-math.sin(theta), math.cos(theta), 0.0])
        view = np.array([math.sin(phi) * math.cos(theta), math.sin(phi) * math.sin(theta), math.cos(phi)])
        return right, np.cross(view, right)

    def face_ball(ball, axes):
        right, up = axes
        for i, disc in enumerate(ball):
            t = i / (len(ball) - 1)
            k, off = 1.0 - 0.72 * t, 0.36 * t
            q = CIRCLE * k + np.array([-0.7, 0.75, 0.0]) * off
            disc.points = ball.pos + ball.r * (q[:, :1] * right + q[:, 1:2] * up)
            disc.z_index_group.move_to(ball.pos + OUT * 0.35)
        return ball

    def tint(ball, hue):
        for i, disc in enumerate(ball):
            t = i / (len(ball) - 1)
            disc.set_fill(ManimColor(tuple(rgb(hue) * (0.55 + 0.45 * math.sqrt(t)))), opacity=1.0)
        return ball

    def make_ball(pos, r=0.14, hue=INK, axes=None):
        ball = VGroup()
        for _ in range(7 if r > 0.1 else 3):
            disc = VMobject(shade_in_3d=True, stroke_width=0)
            disc.self_lit = True
            disc.z_index_group = Dot(pos)
            ball.add(disc)
        ball.pos, ball.r = np.array(pos, dtype=float), r
        tint(ball, hue)
        return face_ball(ball, axes or view_axes())

    def follow(balls):
        def turn(group):
            axes = view_axes()
            for b in group:
                face_ball(b, axes)
        balls.add_updater(turn)
        return balls

    # ------------------------------------------------------------ small helpers
    unit = MathTex("0", font_size=100).height

    def num(value, height, color=INK):
        """A number whose digits are ``height`` units high."""
        return MathTex(str(value), font_size=100, color=color).scale(height / unit)

    def sink(mob, k):
        """Dim an opaque solid: its colour goes towards the background."""
        back = rgb(BG)
        for x in mob.family_members_with_points():
            if not hasattr(x, "full_rgb"):
                x.full_rgb = (x.fill_rgbas[:, :3].copy(), x.stroke_rgbas[:, :3].copy())

        def go(m):
            for x in m.family_members_with_points():
                fill, stroke = x.full_rgb
                x.fill_rgbas[:, :3] = back + k * (fill - back)
                x.stroke_rgbas[:, :3] = back + k * (stroke - back)
            return m
        return go

    def sunk(mob, k, **kw):
        return ApplyFunction(sink(mob, k), mob, **kw)

    first_half = squish_rate_func(smooth, 0.0, 0.5)
    second_half = squish_rate_func(smooth, 0.45, 1.0)

    # ============================================================ beat 1 (to 5.0)
    plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                      stroke_width=0, fill_color=BG, fill_opacity=0.92)
    words = VGroup(Text("Try every number.", font_size=68, weight=BOLD, color=INK),
                   Text("Count the solutions.", font_size=68, weight=BOLD, color=INK))
    words.arrange(DOWN, buff=0.45)
    head = self.fixed(VGroup(plate, words))
    self.play(FadeIn(head), run_time=0.7)
    self.until(4.5)
    self.play(FadeOut(head), run_time=0.5)
    self.until(5.0)

    # ============================================================ beat 2 (to 8.4)
    P = 5
    STEP = TAU * BIG_R / P
    EXTRA = 0.25
    path_l = np.linspace(-EXTRA, 6 * STEP + EXTRA, 67)

    def raw(l, s):
        """A line of constant curvature s/R; s = 1 is the ring, 0 at the top."""
        k = max(s, 1e-4) / BIG_R
        h0 = (6 * STEP / BIG_R / 2) * s + (TAU - 6 * STEP / BIG_R / 2) * s * s
        h = h0 - k * l
        return np.stack([(np.sin(h0) - np.sin(h)) / k, (np.cos(h) - np.cos(h0)) / k, 0 * l], axis=1), h

    inner = np.linspace(0, 6 * STEP, 61)
    end_shift = raw(inner, 1.0)[0].mean(axis=0) - np.array([0.0, -BIG_R, 0.0])

    def curve(l, s):
        pts, h = raw(l, s)
        mid = raw(inner, s)[0].mean(axis=0)
        return pts - mid + self.at(*BIG_C) + s * end_shift, h

    pts0, h0 = curve(path_l, 0.0)
    strip = shape(new_solid(OLIVE, -1), tube_grid(pts0, h0), UPPER)
    marks = np.arange(7) * STEP
    balls = VGroup(*[make_ball(q + OUT * 0.12) for q in curve(marks, 0.0)[0]])
    labels = VGroup(*[num(k, 0.32) for k in range(7)])

    def roll(_m, s):
        pts, h = curve(path_l, s)
        shape(strip, tube_grid(pts, h), UPPER)
        q, hq = curve(marks, s)
        axes = view_axes()
        for k in range(7):
            balls[k].pos = q[k] + OUT * 0.12
            face_ball(balls[k], axes)
            off = 0.50 + (0.46 * s if k >= P else 0.0)
            labels[k].move_to(q[k] + off * np.array([-math.sin(hq[k]), math.cos(hq[k]), 0.0]))

    roll(None, 0.0)
    line = VGroup(strip, balls, labels)
    self.caption("Count around a ring: after p steps you are back at zero.",
                 run_time=0.5, added=[FadeIn(line)])
    self.play(UpdateFromAlphaFunc(line, roll, rate_func=smooth), run_time=1.6)

    tube5 = ring_tube(BIG_C, BIG_R, 40)
    balls5 = VGroup(*[make_ball(spot(BIG_C, BIG_R, x, P, 0.12)) for x in range(P)])
    labels5 = VGroup(*[labels[k].copy() for k in range(P)])
    extra = VGroup(labels[5].copy(), labels[6].copy())
    self.remove(line)
    self.add(tube5, balls5, labels5, extra)
    rings = [Circle(radius=0.16, stroke_color=INK, stroke_width=5).move_to(balls5[k].pos) for k in (0, 1)]
    self.play(*[r.animate.scale(2.6).set_stroke(opacity=0) for r in rings], run_time=0.35)
    self.remove(*rings)
    self.wait(0.15)
    self.play(FadeOut(extra), run_time=0.3)
    self.until(8.4)

    # ============================================================ beat 3 (to 11.6)
    good = [x for x in range(P) if cubic(x) % P == 0][0]
    probe = VGroup(*[Circle(radius=r, stroke_width=0, fill_color=INK, fill_opacity=o)
                     for r, o in ((0.46, 0.08), (0.36, 0.12), (0.28, 0.20))],
                   Circle(radius=0.25, stroke_color=INK, stroke_width=4))
    probe.move_to(balls5[0].pos)

    def scan(m, a):
        t = min(a * 4.35, 4.0)
        k = int(t)
        x = k + smooth(min(1.0, (t - k) / 0.7))
        m.move_to(spot(BIG_C, BIG_R, x, P, 0.12))
        if x >= good and cubic(good) % P == 0:
            tint(balls5[good], CORAL)

    self.caption("Put in 2: eight minus two minus one is five.", run_time=0.35,
                 added=[FadeIn(probe)])
    self.play(UpdateFromAlphaFunc(probe, scan, rate_func=linear), run_time=1.15)

    value = cubic(good)
    test = MathTex(r"%d^3" % good, "-", str(good), "-", "1", "=", str(value), r"\equiv",
                   str(value % P), r"\pmod{%d}" % P, font_size=50, color=INK)
    for k in (0, 2, 4, 6):
        test[k].set_color(CORAL)
    for k in (7, 9):
        test[k].set_color(OLIVE)
    parts = [test[k] for k in range(10)]
    # the nine visible parts are centred; the tenth joins during the zoom
    test.shift(self.at(0, -2.2) - VGroup(*parts[:9]).get_center())
    self.play(FadeOut(probe, rate_func=squish_rate_func(smooth, 0, 0.3)),
              LaggedStart(*[FadeIn(q, shift=UP * 0.12) for q in parts[:9]], lag_ratio=0.45),
              run_time=1.1)
    self.until(11.6)

    # ============================================================ beat 4 (to 14.0)
    self.caption("On this ring, 5 and 0 are the same place.", run_time=0.35,
                 added=[dim(q, 0.3) for q in parts[:6]])
    focus = VGroup(*parts[6:9]).get_center()
    self.cam(center=focus, phi=0, theta=-90, zoom=2.2, run_time=1.2,
             added=[FadeIn(parts[9], rate_func=second_half)])
    self.play(Indicate(parts[7], color=OLIVE, scale_factor=1.45), run_time=0.55)
    self.until(14.0)

    # ============================================================ beat 5 (to 15.4)
    small_c, small_R = RINGS[5]

    def glide(_m, a):
        c = tuple((1 - a) * u + a * w for u, w in zip(BIG_C, small_c))
        R = (1 - a) * BIG_R + a * small_R
        shape(tube5, ring_grid(c, R, 40), UPPER)
        axes = view_axes()
        for x, b in enumerate(balls5):
            b.pos = spot(c, R, x, P, 0.12)
            face_ball(b, axes)

    ring5 = VGroup(tube5, balls5)
    self.remove(tube5, balls5)
    self.add(ring5)
    self.caption("So 2 solves the equation on this ring.", run_time=0.3)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.05,
             added=[UpdateFromAlphaFunc(ring5, glide, rate_func=smooth),
                    FadeOut(labels5, rate_func=first_half),
                    *[FadeOut(q, rate_func=first_half) for q in parts]])
    self.until(15.4)

    # ============================================================ beat 6 (to 20.0)
    tilt = view_axes(56, -84)
    follow(balls5)
    ring, names = {5: ring5}, {}
    for p in PRIMES:
        c, R = RINGS[p]
        names[p] = num(p, 0.44).move_to(self.at(c[0], c[1] - R - 0.50))
        if p != 5:
            r = min(0.14, 1.7 * R / p)
            group = VGroup(*[make_ball(spot(c, R, x, p, 0.12), r, axes=tilt) for x in range(p)])
            ring[p] = VGroup(ring_tube(c, R, {2: 24, 7: 32, 59: 59}[p]), follow(group))

    self.cam(center=self.S, phi=56, theta=-84, zoom=0.9, run_time=2.0,
             added=[FadeIn(m, rate_func=squish_rate_func(smooth, 0.05, 0.6))
                    for m in [ring[2], ring[7], ring[59], *names.values()]])
    self.orbit(-0.05)
    self.caption("Primes 2, 5, 7, 59: none, one, one, three solutions.", run_time=0.35)

    posts, counts = {}, {}
    for p in PRIMES:
        c, R = RINGS[p]
        posts[p] = [make_post(spot(c, R, x, p), 0.17, 1.1 if p == 5 else 1.5) for x in SOL[p]]
        counts[p] = num(COUNT[p], 0.50, CORAL).move_to(self.at(c[0] - (0.3 if p == 5 else 0.0), c[1]))
    moves = []
    windows = {2: (0.0, 0.0), 5: (0.10, 0.32), 7: (0.32, 0.54), 59: (0.54, 0.90)}
    for p in PRIMES:
        a, b = windows[p]
        n = len(posts[p])
        for k, post in enumerate(posts[p]):
            start = a + (b - a) * 0.6 * k / max(n, 1)
            moves.append(rise(post, start, start + 0.22))
        moves.append(FadeIn(counts[p], rate_func=squish_rate_func(smooth, max(b - 0.05, 0.0), b + 0.10)))
    self.play(*moves, run_time=1.75)
    self.until(20.0)

    # ============================================================ beat 7 (to 22.8)
    gate = VGroup()
    x0, x1, cells = -6.7, 6.7, 90
    for k in range(cells):
        u, w = (x0 + (x1 - x0) * (k + t) / cells for t in (0, 1))
        f = VMobject(shade_in_3d=True, stroke_width=0)
        f.self_lit = True
        f.set_points_as_corners([self.at(u, -0.27), self.at(w, -0.27), self.at(w, -0.23),
                                 self.at(u, -0.23), self.at(u, -0.27)])
        f.set_fill(CORAL, opacity=0.9)
        gate.add(f)
    formula = MathTex(r"\#\{\text{solutions mod } p\}", "-", "1", font_size=40, color=CORAL)
    formula[1].set_color(INK)
    self.caption("Now subtract one. The reason comes in a moment.", run_time=0.35, added=[FadeIn(gate)])
    self.card(formula, run_time=0.4)

    pairs, after = {}, {}
    dips = []
    for p in PRIMES:
        old = counts[p]
        new = num(COUNT[p] - 1, 0.50, CORAL).move_to(old)
        after[p] = new
        new.set_opacity(0)
        pair = VGroup(old, new)
        self.remove(old)
        self.add(pair)
        pairs[p] = pair
        home = old.get_center()

        def dip(m, a, home=home):
            down = home + DOWN * 0.85 * math.sin(PI * a)
            show = min(1.0, 1.5 * abs(math.cos(PI * a)))
            m[0].move_to(down).set_fill(opacity=show if a < 0.5 else 0.0)
            m[1].move_to(down).set_fill(opacity=show if a >= 0.5 else 0.0)

        dips.append(UpdateFromAlphaFunc(pair, dip, rate_func=smooth))
    self.play(Indicate(VGroup(formula[1], formula[2]), color=INK, scale_factor=1.35,
                       rate_func=squish_rate_func(there_and_back, 0.0, 0.4)),
              LaggedStart(*dips, lag_ratio=0.22), run_time=1.4)
    for p in PRIMES:
        self.remove(pairs[p])
        self.add(after[p])
    self.play(FadeOut(gate), run_time=0.25)
    self.until(22.8)

    # ============================================================ beat 8 (to 25.8)
    c23, R23 = RINGS[59][0], 2.0
    low = view_axes(50, -84)
    r23 = min(0.14, 1.7 * R23 / BAD)
    gray_ring = VGroup(
        ring_tube(c23, R23, 46, GRAY),
        follow(VGroup(*[make_ball(spot(c23, R23, x, BAD, 0.12), r23, GRAY, low) for x in range(BAD)])))
    gray_name = num(BAD, 0.44, GRAY).move_to(self.at(c23[0], c23[1] - R23 - 0.50))
    single = [x for x in BAD_ROOTS if x not in DOUBLE][0]
    double = DOUBLE[0]
    gap = 0.35 / R23 / TAU * BAD  # 0.35 units along the ring, in positions
    post3 = make_post(spot(c23, R23, single, BAD), 0.17, 1.5, GRAY)
    twins = VGroup(*[make_post(spot(c23, R23, double + e * gap / 2, BAD), 0.11, 1.5, GRAY) for e in (-1, 1)])
    note = Text("discriminant %d" % DISC, font_size=26, color=GRAY)
    note.to_corner(UR, buff=0.5)
    note = self.fixed(note)

    def merge(m, a):
        for e, post in zip((-1, 1), m):
            set_post(post, spot(c23, R23, double + e * (1 - a) * gap / 2, BAD), 0.11 + 0.11 * a, 1.5)

    self.caption("At 23 two roots collide, so we set it aside.", run_time=0.35,
                 added=self._card_out())
    rest = [ring[2], ring[5], ring[7], *posts[5], *posts[7], names[2], names[5], names[7],
            after[2], after[5], after[7]]
    old59 = [ring[59], *posts[59], names[59], after[59]]
    self.cam(center=self.at(2.6, 0.2), phi=50, theta=-84, zoom=1.0, run_time=1.2,
             added=[*[sunk(m, 0.3) for m in rest],
                    *[FadeOut(m, rate_func=squish_rate_func(smooth, 0, 0.45)) for m in old59],
                    *[FadeIn(m, rate_func=second_half) for m in (gray_ring, gray_name, post3, twins, note)]])
    self.orbit(0.04)
    self.play(UpdateFromAlphaFunc(twins, merge, rate_func=smooth), run_time=0.8)
    self.until(25.8)

    # ============================================================ beat 9 (to 26.8)
    flat = view_axes(0, -90)
    for b in ring[59][1]:
        face_ball(b, flat)
    # from above the posts are gone: a dim coral ball keeps the place of each solution
    for p in (7, 59):
        for x in SOL[p]:
            ball = tint(ring[p][1][x], CORAL)
            for disc in ball:
                if hasattr(disc, "full_rgb"):
                    del disc.full_rgb
    ghosts = [ring[59], names[59]]
    for m in ghosts:
        sink(m, 0.3)(m)
    for p in (5, 7, 59):
        for x in SOL[p]:
            sink(ring[p][1][x], 0.5)(ring[p][1][x])
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=26.75 - self.now(),
             added=[*self._caption_out(),
                    *[FadeOut(m, rate_func=first_half) for m in (gray_ring, gray_name, post3, twins, note,
                                                                 *posts[5], *posts[7])],
                    *[FadeIn(m, rate_func=second_half) for m in (*ghosts, after[59])],
                    *[sunk(after[p], 1.0) for p in (2, 5, 7)]])


# ----------------------------------------------------------------------
# Act 3: Each Prime Moves a Triangle (32 s)
# ----------------------------------------------------------------------
def act_03(self):
    # ------------------------------------------------------------ mathematics
    def roots_mod(p):
        return [x for x in range(p) if (x ** 3 - x - 1) % p == 0]

    def rot(axis, angle):
        """Rotation matrix about the x axis or the z axis."""
        c, s = math.cos(angle), math.sin(angle)
        if axis == "z":
            return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])

    RAD = 2.2
    corners = np.array([[RAD * math.cos(k * TAU / 3), RAD * math.sin(k * TAU / 3), 0.0]
                        for k in range(3)])
    # number of roots modulo p -> motion of the triangle
    motion_of = {0: rot("z", TAU / 3), 1: rot("x", PI), 3: np.eye(3)}
    primes = (2, 5, 59)
    motions, stays, traces = [], [], []
    for p in primes:
        m = motion_of[len(roots_mod(p))]
        fixed_corners = [k for k in range(3) if np.allclose(m @ corners[k], corners[k])]
        trace = int(round(m[0, 0] + m[1, 1]))
        assert len(fixed_corners) == len(roots_mod(p)) and trace == len(fixed_corners) - 1
        motions.append(m)
        stays.append(fixed_corners)
        traces.append(trace)

    cubic_roots = sorted(np.roots([1, 0, -1, -1]), key=lambda z: (-z.real, -z.imag))
    root_points = np.array([[1.6 * z.real, 1.6 * z.imag, 0.0] for z in cubic_roots])

    # ------------------------------------------------------------ small tools
    def rgb(color):
        return np.array(ManimColor(color).to_rgb(), dtype=float)

    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    SIDE, FACE, EDGE = rgb("#8f4630"), rgb(CORAL), rgb("#f3b79f")

    def solid_look(mob, anchor=None):
        """Depth-sorted, with its own colour. ``anchor`` fixes the depth."""
        for x in mob.get_family():
            x.shade_in_3d = True
            x.self_lit = True
            if anchor is not None:
                x.z_index_group = anchor
        return mob

    def flat_face(pts, anchor=None):
        f = VMobject()
        f.set_points_as_corners(np.array(list(pts) + [pts[0]], dtype=float))
        f.set_fill(CORAL, opacity=1).set_stroke(CORAL, width=0.8, opacity=1)
        return solid_look(f, anchor)

    def paint(f, color, op):
        c = np.append(np.clip(color, 0, 1), op)[None, :]
        f.fill_rgbas = c.copy()
        f.stroke_rgbas = c.copy()

    def part(t, a, b):
        return float(np.clip((t - a) / (b - a), 0.0, 1.0))

    def cap_anims(text, out_end, in_end):
        """The caption change of the kit as animations that ride on a camera move."""
        old = self._caption_out()
        for a in old:
            a.set_rate_func(squish_rate_func(smooth, 0.0, out_end))
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        new = self.fixed(VGroup(plate, words).to_edge(DOWN, buff=0.35))
        self._cap = new
        return old + [FadeIn(new, rate_func=squish_rate_func(smooth, out_end, in_end))]

    # ------------------------------------------------------------ the solid triangle
    # The prism is convex, so the drawing order is exact: faces turned away are not
    # drawn, and a piece of a ball lies in front of the prism only if it is outside
    # one of the prism planes that face the camera. The anchors carry this order.
    HALF, BALL = 0.2, 0.32
    mid, behind, before = (VectorizedPoint(self.S) for _ in range(3))
    ball_back = [VectorizedPoint(self.S) for _ in range(3)]
    ball_front = [VectorizedPoint(self.S) for _ in range(3)]

    hz = np.array([0, 0, HALF])
    planes = [(np.array([0, 0, 1.0]), HALF, True), (np.array([0, 0, -1.0]), HALF, True)]
    body = VGroup(flat_face([c + hz for c in corners], mid), flat_face([c - hz for c in corners], mid))
    edges, edge_data = VGroup(), []
    for k in range(3):
        a, b = corners[k], corners[(k + 1) % 3]
        planes.append(((a + b) / np.linalg.norm(a + b), np.linalg.norm(a + b) / 2, False))
        body.add(flat_face([a - hz, b - hz, b + hz, a + hz], mid))
        for cap, s in ((0, 1), (1, -1)):
            line = solid_look(Line(a + s * hz, b + s * hz, stroke_width=3), mid)
            edges.add(line)
            edge_data.append((line, line.points.copy(), cap, 2 + k))
    body_data = [(f, f.points.copy()) for f in body]

    half_way = light + np.array([0.2, -0.75, 0.6])
    half_way = half_way / np.linalg.norm(half_way)

    # The mesh lines of a ball run along the curves where it meets the prism:
    # latitudes at the heights +-HALF, meridians at multiples of 15 degrees.
    cut = math.acos(HALF / BALL)
    lat = [*np.linspace(0, cut, 6)[:-1], *np.linspace(cut, PI - cut, 7)[:-1],
           *np.linspace(PI - cut, PI, 6)]

    def on_ball(u, v):
        return np.array([math.sin(v) * math.cos(u), math.sin(v) * math.sin(u), math.cos(v)])

    balls, ball_data = VGroup(), []
    for _ in range(3):
        group, pts, normals = VGroup(), [], []
        for i in range(24):
            u0, u1 = i * TAU / 24, (i + 1) * TAU / 24
            for v0, v1 in zip(lat, lat[1:]):
                f = flat_face([BALL * on_ball(u0, v0), BALL * on_ball(u0, v1),
                               BALL * on_ball(u1, v1), BALL * on_ball(u1, v0)])
                group.add(f)
                pts.append(f.points.copy())
                normals.append(on_ball((u0 + u1) / 2, (v0 + v1) / 2))
        balls.add(group)
        ball_data.append((list(group), np.array(pts), np.array(normals)))
    links = VGroup(*[solid_look(Line(LEFT, RIGHT, color=CORAL, stroke_width=4), mid)
                     for _ in range(3)])
    solid = VGroup(links, body, edges, balls)

    DECK_Z = -1.4       # low enough that the flipping corner clears the deck
    under = VectorizedPoint(self.at(0, 0, -60))
    shadow = solid_look(Polygon(*[self.at(*c[:2], DECK_Z) for c in corners], stroke_width=0,
                                fill_color="#0c0c0b", fill_opacity=0.42), under)

    st = {"V": root_points.copy(), "R": np.eye(3), "z": 0.0, "white": np.zeros(3),
          "body": 0.0, "links": 1.0, "thick": 0.05, "balls": 1.0}

    def pose(_m=None):
        c, R = self.at(0, 0, st["z"]), st["R"]
        where = st["V"] @ R.T
        eye = (self.camera._frame_center.get_center() - c
               + self.camera.get_focal_distance() * self.camera.get_rotation_matrix()[2])
        view = eye / np.linalg.norm(eye)
        mid.points = np.array([c])
        behind.points, before.points = np.array([c - 2 * view]), np.array([c + 2 * view])

        # planes of the prism: normal, distance from the centre, does it face the camera?
        faces = [(R @ n, d * (st["thick"] if flat else 1.0)) for n, d, flat in planes]
        front = [float(eye @ n) > d for n, d in faces]

        squash = np.array([1, 1, st["thick"]])
        for (f, pts), (n, _d), seen in zip(body_data, faces, front):
            f.points = (pts * squash) @ R.T + c
            u = smooth(max(float(n[2]), 0.0))
            color = (SIDE + (FACE - SIDE) * u) * (0.8 + 0.38 * max(float(n @ light), 0.0))
            paint(f, color, st["body"] if seen else 0.0)
        for f, pts, cap, side in edge_data:
            f.points = (pts * squash) @ R.T + c
            u = smooth(max(float(faces[cap][0][2]), 0.0))
            paint(f, SIDE + (EDGE - SIDE) * (0.35 + 0.65 * u),
                  st["body"] if front[cap] or front[side] else 0.0)

        for k in range(3):
            links[k].put_start_and_end_on(where[k] + c, where[(k + 1) % 3] + c)
            links[k].set_stroke(CORAL, opacity=st["links"])
            far = 0.05 * float(where[k] @ view)
            ball_back[k].points = np.array([c + (far - 1) * view])
            ball_front[k].points = np.array([c + (far + 1) * view])
            mobs, pts, normals = ball_data[k]
            n = normals @ R.T
            centre = BALL * n + where[k]
            seen = np.einsum("ij,ij->i", eye - centre, n) > -1.2
            outside = np.zeros(len(mobs), dtype=bool)
            for (m, d), faces_us in zip(faces, front):
                if faces_us:
                    outside |= centre @ m > d
            if st["body"] <= 0:
                outside[:] = True
            lit = np.maximum(n @ light, 0.0)[:, None]
            spot = np.maximum(n @ half_way, 0.0)[:, None] ** 12
            coral = FACE * (0.55 + 0.55 * lit) + 0.28 * spot
            white = rgb(INK) * (0.52 + 0.45 * lit) + 0.06 * spot
            color = coral + (white - coral) * st["white"][k]
            points = pts @ R.T + where[k] + c
            for i, f in enumerate(mobs):
                f.points = points[i]
                paint(f, color[i], st["balls"] if seen[i] else 0.0)
                f.z_index_group = ball_front[k] if outside[i] else ball_back[k]

    def drop_shadow():
        where = corners @ st["R"].T
        shadow.set_points_as_corners([self.at(w[0], w[1], DECK_Z)
                                      for w in list(where) + [where[0]]])

    def motion(step, rate_func=linear, with_shadow=False):
        def f(_m, a):
            step(a)
            pose()
            if with_shadow:
                drop_shadow()
        return UpdateFromAlphaFunc(solid, f, rate_func=rate_func)

    pose()

    # ------------------------------------------------------------ deck
    R_DECK = 3.2
    deck = VGroup()
    for i in range(5):
        deck.add(Circle(radius=R_DECK, stroke_width=0, fill_opacity=1, fill_color="#1a100c")
                 .move_to(self.at(0, 0, DECK_Z - 0.18 + 0.036 * i)))
    for i in range(16):
        c = interpolate_color(ManimColor("#2a1a14"), ManimColor("#4a2a1e"), i / 15)
        deck.add(Circle(radius=R_DECK * (1 - i / 16), stroke_width=0, fill_opacity=1, fill_color=c)
                 .move_to(self.at(0, 0, DECK_Z)))
    deck.add(shadow)
    for w in corners:   # the three places of the corners, marked on the deck
        deck.add(Circle(radius=0.36, stroke_color=CORAL, stroke_width=2.5, stroke_opacity=0.6)
                 .move_to(self.at(w[0], w[1], DECK_Z)))
    for width, op in ((16, 0.10), (8, 0.22), (3, 0.95)):
        for k in range(6):
            deck.add(Arc(radius=R_DECK, start_angle=k * TAU / 6, angle=TAU / 6, arc_center=self.at(
                0, 0, DECK_Z), stroke_color=CORAL, stroke_width=width, stroke_opacity=op))
    solid_look(deck, under)

    # ------------------------------------------------------------ prime stone
    STONE = np.array([0.0, -2.5])
    near = VectorizedPoint(self.at(STONE[0], STONE[1] - 1.0, 2.0))

    def make_stone(p):
        base = VGroup()
        h, r = 0.2, 0.6
        for i in range(8):
            base.add(Circle(radius=r, stroke_width=0, fill_opacity=1, fill_color="#5b5a55")
                     .move_to(self.at(*STONE, DECK_Z + 0.02 + h * i / 8)))
        base.add(Circle(radius=r, stroke_color="#cfcdc4", stroke_width=1.2, fill_opacity=1,
                        fill_color="#8b8982").move_to(self.at(*STONE, DECK_Z + 0.02 + h)))
        solid_look(base, near)
        number = VGroup()
        for i in range(4, -1, -1):
            c = INK if i == 0 else "#4a4944"
            t = Text(str(p), font_size=72, color=c, weight=BOLD)
            t.rotate(68 * DEGREES, axis=RIGHT, about_point=t.get_center())  # leans back a little
            t.move_to(self.at(STONE[0], STONE[1] + 0.014 * i, 0))
            t.shift(OUT * (DECK_Z + 0.04 + h - t.get_zenith()[2] + t.depth))
            number.add(t)
        number.rotate(15 * DEGREES, axis=OUT, about_point=self.at(*STONE, 0))
        return VGroup(base, number)

    def drop(stone):
        items = [(x, x.points.copy(), x.get_fill_opacity(), x.get_stroke_opacity())
                 for x in stone.family_members_with_points()]

        def f(_m, a):
            for x, pts, fo, so in items:
                x.points = pts + OUT * (2.0 - DECK_Z) * (1 - a * a)
                x.set_fill(opacity=fo * min(1.0, 3 * a))
                x.set_stroke(opacity=so * min(1.0, 3 * a))
        return UpdateFromAlphaFunc(stone, f, rate_func=linear)

    def ring_of_light(share):
        """A ring that runs from the stone over the deck in ``share`` of the play."""
        ring = VGroup(*[VMobject(stroke_color=CORAL, stroke_width=w) for w in (14, 4)])
        solid_look(ring, under)
        angles = np.linspace(0, TAU, 97)

        def f(_m, a):
            t = min(1.0, a / share)
            r = 0.45 + 5.4 * t
            pts = []
            for g in angles:
                q = STONE + r * np.array([math.cos(g), math.sin(g)])
                far = np.linalg.norm(q)
                if far > R_DECK:
                    q = q * R_DECK / far
                pts.append(self.at(q[0], q[1], DECK_Z + 0.01))
            for x, op in zip(ring, (0.3, 1.0)):
                x.set_points_as_corners(pts)
                x.set_stroke(opacity=op * (1 - t) ** 0.6 if t < 1 else 0.0)
        f(None, 0.0)
        return ring, UpdateFromAlphaFunc(ring, f, rate_func=linear)

    # ============================================================ beat 1 (to 4.8)
    plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                      stroke_width=0, fill_color=BG, fill_opacity=0.92)
    words = VGroup(*[Text(s, font_size=72, color=INK, weight=BOLD)
                     for s in ("A prime can", "move a triangle.")]).arrange(DOWN, buff=0.35)
    head = self.fixed(VGroup(plate, words))
    self.play(FadeIn(head), run_time=0.7)
    self.wait(1.6)
    self.play(FadeOut(head), run_time=0.5)
    self.remove(head)
    self.until(4.8)

    # ============================================================ beat 2 (to 7.6)
    self.caption("Name the corners after the three roots.", run_time=0.5, added=[FadeIn(solid)])
    solid.add_updater(pose)         # the drawing order follows the camera
    self.wait(0.4)

    def glide(a):
        st["V"] = root_points * (1 - a) + corners * a

    self.play(motion(glide, smooth), run_time=1.4)
    self.until(7.6)

    # ============================================================ beat 3 (to 11.6)
    def rise(a):
        st["z"] = 0.9 * a
        st["body"] = part(a, 0.02, 0.35)
        st["links"] = 1 - part(a, 0.1, 0.4)
        st["thick"] = 0.05 + 0.95 * a

    self.cam(center=self.at(0, 0, -0.3), phi=62, theta=-60, zoom=0.95, run_time=1.5, added=[
        motion(rise, smooth),
        FadeIn(deck, rate_func=squish_rate_func(smooth, 0.3, 1.0)),
        self.deck.animate.set_stroke(opacity=0.0),
        *cap_anims("At 2: a third of a turn. No corner stays.", 0.25, 0.55)])
    self.orbit(-0.08)

    def turn_by(axis, angle):
        start = st["R"].copy()

        def f(a):
            st["R"] = rot(axis, angle * a) @ start
        return motion(f, smooth, with_shadow=True)

    stone = make_stone(primes[0])
    self.play(drop(stone), run_time=0.4)
    ring, ring_anim = ring_of_light(0.45)
    self.play(turn_by("z", TAU / 3), ring_anim, run_time=1.4)
    self.remove(ring)
    self.until(11.6)

    # ============================================================ beat 4 (to 15.2)
    keeper = int(np.argmax((corners @ st["R"].T)[:, 0]))     # the corner on the x axis

    def whiten(ks, up=True):
        def f(a):
            for k in ks:
                st["white"][k] = a if up else 1 - a
        return motion(f, smooth)

    rod = VGroup()
    for x0, x1, anchor in ((-3.2, -1.15, behind), (2.5, 3.4, before)):
        rod.add(solid_look(Line(self.at(x0, 0, 0.9), self.at(x1, 0, 0.9),
                                stroke_color=GRAY, stroke_width=5), anchor))
    note = self.fixed(Text("which flip: not determined", font_size=28, color=GRAY)
                      .to_corner(UR, buff=0.55))
    old, stone = stone, make_stone(primes[1])
    self.caption("At 5: a flip. One corner stays.", run_time=0.4, added=[
        FadeOut(old, rate_func=squish_rate_func(smooth, 0, 0.4)), drop(stone),
        FadeIn(rod), FadeIn(note), whiten([keeper])])
    ring, ring_anim = ring_of_light(0.4)
    self.play(turn_by("x", PI), ring_anim, run_time=1.6)
    self.remove(ring)
    self.until(15.2)

    # ============================================================ beat 5 (to 17.8)
    self.caption("At 59: nothing moves. All three corners stay.", run_time=0.3, added=[
        FadeOut(rod), FadeOut(note), FadeOut(stone), whiten([keeper], up=False)])
    self.orbit(-0.03)
    stone = make_stone(primes[2])
    self.play(drop(stone), run_time=0.4)
    ring, ring_anim = ring_of_light(1.0)
    self.play(whiten([0, 1, 2]), ring_anim, run_time=0.5)
    self.remove(ring)
    self.until(17.8)

    # ============================================================ beat 6 (to 20.4)
    X = (-4.5, 0.0, 4.5)
    exact = {0: "0", 1: "1", -1: "-1", 0.5: r"\tfrac12", -0.5: r"-\tfrac12",
             round(math.sqrt(3) / 2, 6): r"\tfrac{\sqrt3}{2}",
             -round(math.sqrt(3) / 2, 6): r"-\tfrac{\sqrt3}{2}"}

    def tex_of(value):
        return next(t for v, t in exact.items() if abs(v - value) < 1e-5)

    cols, entries, sources = [], [], []
    for p, m, x in zip(primes, motions, X):
        label = MathTex(r"\rho(\mathrm{Frob}_{%d})" % p,
                        "=" if np.allclose(m, np.eye(3)) else r"\sim", font_size=30, color=INK)
        label[0].set_color(CORAL)
        mat = Matrix([[tex_of(m[i, j]) for j in range(2)] for i in range(2)],
                     left_bracket="(", right_bracket=")", h_buff=1.1, v_buff=0.85,
                     element_to_mobject_config={"font_size": 36})
        mat.set_color(INK)
        mat.get_entries().set_color(CORAL)
        mat.scale(0.85)
        col = VGroup(label, mat).arrange(RIGHT, buff=0.15).move_to(self.at(x, 0.7))
        cols.append(col)
        pair = (mat.get_entries()[0], mat.get_entries()[3])
        entries.append(VGroup(*pair))
        sources.append([e.copy() for e in pair])

    tris, tri_data, white_dots = VGroup(), [], []
    for x, stay in zip(X, stays):
        tri = VGroup(Polygon(*[c * 0.6 / RAD for c in corners], stroke_color=CORAL, stroke_width=3,
                             fill_color=CORAL, fill_opacity=0.5))
        for k in range(3):
            tri.add(Dot(corners[k] * 0.6 / RAD, radius=0.1, color=INK if k in stay else CORAL))
        white_dots.append([tri[1 + k] for k in stay])
        for g in tri:
            local = g.points.copy()
            tri_data.append((g, local * RAD / 0.6 + self.at(0, 0, 0.9), local + self.at(x, 2.5),
                             g.get_fill_opacity(), g.get_stroke_opacity()))
        tris.add(tri)

    def split(_m, a):
        for g, p0, p1, fo, so in tri_data:
            g.points = p0 * (1 - a) + p1 * a
            k = part(a, 0.0, 0.3)
            g.set_fill(opacity=fo * k)
            g.set_stroke(opacity=so * k)

    def vanish(a):
        st["body"] = st["balls"] = 1 - smooth(part(a, 0.05, 0.45))

    late = squish_rate_func(smooth, 0.57, 1.0)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.4, added=[
        FadeOut(deck, rate_func=squish_rate_func(smooth, 0, 0.6)),
        FadeOut(stone, rate_func=squish_rate_func(smooth, 0, 0.4)),
        motion(vanish),
        UpdateFromAlphaFunc(tris, split, rate_func=smooth),
        self.deck.animate.set_stroke(opacity=0.35),
        *[FadeIn(c, rate_func=late) for c in cols],
        *cap_anims("A matrix is a motion, written down as four numbers.", 0.25, 0.55)])
    self.remove(solid)
    self.until(20.4)

    # ============================================================ beats 7, 8, 9
    values = [MathTex(str(t), font_size=64, color=CORAL).move_to(self.at(x, -0.9))
              for t, x in zip(traces, X)]
    halo = glow(values[2], CORAL, widths=((5, 0.16), (10, 0.10), (16, 0.07), (24, 0.04)))

    def place(mob, src, pos, scale, op):
        centre = src.get_center()
        for a, b in zip(mob.family_members_with_points(), src.family_members_with_points()):
            a.points = (b.points - centre) * scale + pos
            a.set_fill(opacity=op)

    def join(i):
        """Copies of the diagonal slide down and join into the trace (0.4 s to 1.0 s)."""
        x = X[i]
        plus_src = MathTex("+", font_size=40, color=INK).move_to(self.at(x, -0.9))
        movers = [s.copy() for s in sources[i]]
        plus, value, value_src = plus_src.copy(), values[i], values[i].copy()
        group = VGroup(*movers, plus, value)
        ends = [self.at(x - 0.62, -0.9), self.at(x + 0.62, -0.9)]
        middle = self.at(x, -0.9)

        def f(t):
            g = part(t, 0.4, 1.0)
            fall, meet = smooth(part(g, 0, 0.65)), smooth(part(g, 0.65, 1))
            for m, s, e in zip(movers, sources[i], ends):
                pos = s.get_center() * (1 - fall) + e * fall
                pos = pos * (1 - meet) + middle * meet
                place(m, s, pos, 1 + 0.35 * fall, 0.0 if g <= 0 else 1 - meet)
            place(plus, plus_src, middle, 1.0, part(g, 0.35, 0.6) * (1 - part(g, 0.65, 0.8)))
            place(value, value_src, middle, 0.6 + 0.4 * meet, meet)
        return group, f

    def visit(i, text, end):
        group, f = join(i)
        lit = glow(entries[i].copy().set_opacity(1), CORAL, widths=((4, 0.22), (8, 0.13), (13, 0.08), (19, 0.05)))
        anims = [FadeIn(lit, rate_func=squish_rate_func(smooth, 0.3, 0.9))]
        if i == 0:
            anims += [dim(m, 0.25) for m in (cols[1], cols[2], tris[1], tris[2])]
        else:
            anims += [dim(m, 0.25) for m in (cols[i - 1], tris[i - 1], values[i - 1])]
            anims += [dim(m, 1.0) for m in (cols[i], tris[i])]
            anims += [FadeOut(visit.lit)]
        self.cam(center=self.at(X[i], -0.1), phi=0, theta=-90, zoom=2.2, run_time=0.7, added=[
            *anims, UpdateFromAlphaFunc(group, lambda _m, a: f(0.7 * a), rate_func=linear),
            *cap_anims(text, 0.35, 0.85)])
        self.play(UpdateFromAlphaFunc(group, lambda _m, a: f(0.7 + 0.3 * a), rate_func=linear),
                  *([FadeIn(halo, rate_func=squish_rate_func(smooth, 0.75, 1.0))]
                    if i == 2 else []), run_time=0.3)
        self.remove(group)
        self.add(values[i])
        visit.lit = lit
        self.until(end)

    visit(0, "A third-turn gives minus one.", 22.0)
    visit(1, "A flip gives zero.", 23.6)
    visit(2, "Standing still gives two. Remember it.", 25.2)

    # ============================================================ beat 10 (to 28.6)
    rule = MathTex(r"\operatorname{tr}\rho(\mathrm{Frob}_p)", "=",
                   r"\#\{\text{corners that stay}\}", "-", "1", font_size=42, color=INK)
    for k in (0, 2, 4):
        rule[k].set_color(CORAL)
    rule.move_to(self.at(0, -2.1))
    self.pull_back(run_time=1.2, added=[
        *[dim(m, 1.0) for i in (0, 1) for m in (cols[i], tris[i], values[i])],
        FadeOut(visit.lit), FadeIn(rule, rate_func=squish_rate_func(smooth, 0.55, 1.0)),
        *cap_anims("Corners that stay, minus one: that is the trace.", 0.25, 0.55)])
    counts = VGroup()
    for x, stay, dots in zip(X, stays, white_dots):
        digit = MathTex(str(len(stay)), font_size=48, color=INK).move_to(self.at(x + 1.05, 2.5))
        counts.add(digit)
        self.play(FadeIn(digit, scale=0.5),
                  *[d.animate(rate_func=there_and_back).scale(2.0) for d in dots], run_time=0.27)
    self.play(rule[3:].animate(rate_func=there_and_back).scale(1.5), run_time=0.5)
    self.until(28.6)

    # ============================================================ beat 11 (to 30.8)
    self.caption("A Galois representation turns primes into matrices.", run_time=0.4,
                 added=[FadeOut(rule), FadeOut(counts)])
    self.until(30.13)
    self.play(*[FadeOut(m) for m in (*cols, *values, halo, tris)], run_time=0.6)


# ----------------------------------------------------------------------
# Act 4: A Wave That Never Saw the Equation (32 s)
# ----------------------------------------------------------------------
a04_R_MAX = 0.8        # radius of the disc |q| <= R_MAX that is drawn
a04_RADIUS = 4.4       # world radius of the drawn disc
a04_HEIGHT = 1.15      # one linear height scale, no clipping
a04_TILE = "#121a24"


def a04_coefficients(n_max):
    """Exact integers a_0..a_n_max of q * prod (1 - q^m)(1 - q^(23 m))."""
    poly = [0] * (n_max + 1)
    poly[1] = 1
    for step in (1, 23):
        m = 1
        while step * m <= n_max:
            e = step * m
            for k in range(n_max, e - 1, -1):
                poly[k] -= poly[k - e]
            m += 1
    return poly


def a04_partial(q, factors):
    """The product with the factors m = 1..factors."""
    out = q
    for m in range(1, factors + 1):
        out *= (1 - q ** m) * (1 - q ** (23 * m))
    return out


def act_04(self):
    a = a04_coefficients(64)
    back = np.array(ManimColor(BG).to_rgb(), dtype=float)
    blue = np.array(ManimColor(BLUE).to_rgb(), dtype=float)

    def ease(x):
        x = min(max(x, 0.0), 1.0)
        return x * x * (3 - 2 * x)

    # ------------------------------------------------------------ rigs
    def rig(versions):
        """One mobject that can stand between several shapes of equal structure."""
        mob = versions[0]
        parts = mob.family_members_with_points()
        cuts = np.cumsum([len(f.points) for f in parts])[:-1]
        shapes, fills, strokes = [], [], []
        for v in versions:
            fam = v.family_members_with_points()
            shapes.append(np.concatenate([f.points for f in fam]) - self.S)
            fills.append([np.array(f.fill_rgbas, dtype=float) for f in fam])
            strokes.append([np.array(f.stroke_rgbas, dtype=float) for f in fam])

        def pose(stage=0.0, size=1.0, z=0.0, tall=1.0, alpha=1.0, light=1.0):
            i = min(int(stage), len(shapes) - 1)
            j = min(i + 1, len(shapes) - 1)
            w = stage - i
            pts = ((1 - w) * shapes[i] + w * shapes[j]) * size
            pts[:, 2] = pts[:, 2] * tall + z
            for n, (f, p) in enumerate(zip(parts, np.split(pts + self.S, cuts))):
                f.points = p
                for name, bank in (("fill_rgbas", fills), ("stroke_rgbas", strokes)):
                    c = (1 - w) * bank[i][n] + w * bank[j][n]
                    if f.shade_in_3d:
                        # Sinking into the dark is a mix with the background, so
                        # the edges of the faces do not show as a mesh.
                        c[:, :3] = back + light * (c[:, :3] - back)
                        c[:, 3] *= alpha
                    else:
                        c[:, 3] *= alpha * light
                    setattr(f, name, c)

        mob.pose = pose
        return mob

    def disc(height, radius, around, rings, patches, rim_sides,
             halos=((9, 0.22), (20, 0.09), (36, 0.04))):
        """A lit disc over angular patches, with a glow rim cut into 6 arcs."""
        group = VGroup()
        per = around // patches

        def point(u, t):
            # Rings closer together near the rim. The slope at u = 0 stays finite,
            # because Manim extrapolates the edge handles from it.
            r = 0.001 + (radius - 0.001) * u * (1.35 - 0.35 * u)
            return self.at(r * math.cos(t), r * math.sin(t), height(r, t))

        for k in range(patches):
            group.add(lit_surface(point, (0, 1), (TAU * k / patches, TAU * (k + 1) / patches),
                                  colors=(BLUE,), resolution=(rings, per)))
        for face in group.family_members_with_points():
            # More contrast between lit and unlit slopes, in the same single hue.
            for bank in (face.fill_rgbas, face.stroke_rgbas):
                light = bank[:, 2:3] / blue[2]
                bank[:, :3] = np.clip(blue * 0.80 * light ** 2.2, 0.0, 1.0)
        for k in range(6):
            group.add(glow_tube(lambda t: point(1.0, t), (TAU * k / 6, TAU * (k + 1) / 6),
                                color=BLUE, radius=0.035, samples=around // 6, sides=rim_sides,
                                halo=False))
        for face in group.family_members_with_points():
            # Round joints for the thin faces at the centre.
            face.joint_type = LineJointType.ROUND
        rim = [point(1.0, TAU * k / around) for k in range(around)]
        for width, opacity in halos:
            halo = VMobject().set_points_smoothly(rim + rim[:1])
            group.add(halo.set_stroke(BLUE, width=width, opacity=opacity))
        return group

    def wave_height(factors):
        def height(r, t):
            rq = r * a04_R_MAX / a04_RADIUS
            q = complex(rq * math.cos(t), rq * math.sin(t))
            return a04_HEIGHT * a04_partial(q, factors).real
        return height

    # ------------------------------------------------------------ beat 1
    lines = VGroup(*[Text(s, font_size=76, color=INK, weight=BOLD)
                     for s in ("Now forget", "the equation.")]).arrange(DOWN, buff=0.35)
    plate = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4,
                      stroke_width=0, fill_color=BG, fill_opacity=0.92)
    head = self.fixed(VGroup(plate, lines))
    self.play(FadeIn(head), run_time=0.6)
    self.wait(1.3)
    self.play(FadeOut(head), run_time=0.5)
    self.remove(head)
    self.until(4.4)

    # ------------------------------------------------------------ beat 2
    def tile_row(strings, y, gap=0.62):
        row = MathTex(*strings, font_size=48, color=BLUE)
        row.move_to(self.at(0, y))
        x = 0.0
        for part in row:
            part.shift(RIGHT * (x - part.get_left()[0]))
            x += part.width + gap
        row.shift(RIGHT * (self.S[0] - row.get_center()[0]))
        out = []
        for part, s in zip(row, strings):
            if "cdots" in s:
                out.append(VGroup(part))
                continue
            box = RoundedRectangle(width=part.width + 0.4, height=0.95, corner_radius=0.12,
                                   fill_color=a04_TILE, fill_opacity=1.0,
                                   stroke_color=BLUE, stroke_width=1.5, stroke_opacity=0.7)
            box.move_to(np.array([part.get_center()[0], self.S[1] + y, 0.0]))
            out.append(VGroup(box, part))
        return out

    tiles = (tile_row(["q", "(1-q)", "(1-q^2)", "(1-q^3)", r"\cdots"], 0.8)
             + tile_row(["(1-q^{23})", "(1-q^{46})", r"\cdots"], -0.8))
    self.caption("A wave made only by multiplying.",
                 added=[FadeIn(tiles[0], shift=UP * 0.3)])
    self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.3) for t in tiles[1:]], lag_ratio=0.45),
              run_time=1.8)
    self.until(7.6)

    # ------------------------------------------------------------ beat 3
    steps = (1, 2, 5, 60)
    wave = rig([disc(wave_height(m), a04_RADIUS, 96, 8, 12, 4) for m in steps])
    wave.pose(alpha=0.0, tall=0.0)

    def grow(_m, t):
        x = 4 * t
        stage = sum(ease((x - k) / 0.8) for k in (1, 2, 3))
        wave.pose(stage=min(stage, 3.0), size=0.6 + 0.4 * ease(t), tall=ease(x), alpha=ease(x))

    self.caption("Height: the real part of the product, on a disc.",
                 added=[FadeOut(t, target_position=self.at(0, 0, 0), scale=0.4) for t in tiles])
    self.add(wave)
    low = self.at(0, 0, -0.5)
    self.cam(center=low, phi=60, theta=-20, zoom=0.85, run_time=2.2,
             added=[UpdateFromAlphaFunc(wave, grow, rate_func=linear)])
    self.orbit(0.1)
    height = MathTex(r"\operatorname{Re}\Bigl(", "q", r"\prod_{m\ge 1}", "(1-q^m)",
                     "(1-q^{23m})", r"\Bigr)", r"\qquad |q|\le " + str(a04_R_MAX),
                     font_size=34, color=BLUE)
    height[6].set_color(GRAY)
    self.card(height, run_time=0.5)
    self.until(13.0)

    # ------------------------------------------------------------ beat 4
    # Flat discs of radius R, 1.3 apart, clear each other on screen only if
    # 2 R cos(phi) < 1.3 sin(phi). These three values leave a dark gap between
    # all neighbours, ripples included, over the whole sweep.
    small, ripple, low_phi = 2.4, 0.266, 82
    heard = [n for n in range(1, 24) if a[n] != 0][:5]
    mesh = {1: (36, 3), 2: (36, 3), 3: (36, 3), 6: (48, 4), 8: (72, 4)}

    def layer_height(n):
        return lambda r, t: ripple * a[n] * (r / small) ** n * math.cos(n * t)

    layers = [rig([disc(layer_height(n), small, *mesh.get(n, (72, 4)), 6, 3,
                        halos=((7, 0.22), (13, 0.08)))]) for n in heard]
    tower = VGroup(*layers)
    levels = [-2.6 + 1.3 * j for j in range(len(layers))]

    def lift(t):
        """Pose of the wave and of the layers, t seconds into beat 4."""
        wave.pose(stage=3.0, size=1 + (small / a04_RADIUS - 1) * ease((t - 0.4) / 1.4),
                  alpha=1 - ease((t - 0.9) / 1.1))
        for j, layer in enumerate(layers):
            s = ease((t - 0.8 - 0.35 * j) / 0.8)
            layer.pose(z=levels[j] * s, alpha=min(1.0, 2.0 * s))

    everything = VGroup(wave, tower)

    def moving(func, start, end):
        return UpdateFromAlphaFunc(everything, lambda _m, x: func(start + (end - start) * x),
                                   rate_func=linear)

    note = Text("each layer rescaled", font_size=26, color=GRAY).to_corner(UR, buff=0.45)
    self.fixed(note)
    self.caption("Like a chord: one sound made of pure tones.",
                 added=[*self._card_out(), FadeIn(note)])
    lift(0.4)
    self.remove(wave)
    self.add(everything)
    self.cam(center=low, phi=low_phi, theta=-35, zoom=0.76, run_time=1.6, added=[moving(lift, 0.4, 2.0)])
    self.orbit(-0.08)
    self.play(moving(lift, 2.0, 3.0), run_time=1.0)
    self.until(18.0)

    # ------------------------------------------------------------ beat 5
    rest = 2.8

    def merge(t):
        """Pose t seconds into beat 5: the layers fall into the full product."""
        s = ease(t / 1.0)
        size = (small + (rest - small) * ease((t - 0.8) / 1.1)) / a04_RADIUS
        wave.pose(stage=3.0, size=size, alpha=ease((t - 0.4) / 0.5),
                  light=1 - 0.88 * ease((t - 1.3) / 0.65))
        for j, layer in enumerate(layers):
            layer.pose(z=levels[j] * (1 - s), alpha=1 - ease((t - 0.7) / 0.3))

    self.caption("Put all the layers back: the same wave.", added=[moving(merge, 0.0, 0.4)])
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.6,
             added=[moving(merge, 0.4, 2.0),
                    FadeOut(note, rate_func=squish_rate_func(smooth, 0.45, 0.8))])
    self.remove(everything, note)
    self.add(wave)
    self.until(20.0)

    # ------------------------------------------------------------ beat 6
    eta = MathTex(r"\eta(z)\,\eta(23z)", "=", "q", r"\prod_{m\ge 1}", "(1-q^m)", "(1-q^{23m})",
                  font_size=44, color=BLUE)
    eta[1].set_color(INK)
    eta.move_to(self.at(0, 1.6))

    def term(n, first):
        c = a[n]
        sign = "-" if c < 0 else ("" if first else "+")
        size = "" if abs(c) == 1 else str(abs(c))
        power = "" if n == 1 else ("^" + str(n) if n < 10 else "^{%d}" % n)
        return sign + size + "q" + power

    shown = [n for n in range(1, 24) if a[n] != 0]
    after = next(n for n in range(24, 65) if a[n] != 0)
    strings = [term(n, n == shown[0]) for n in shown]
    strings.append(("-" if a[after] < 0 else "+") + r"\cdots")
    line = MathTex(*strings, font_size=50, color=BLUE)
    if line.width > 12.5:
        line.scale_to_fit_width(12.5)
    line.move_to(self.at(0, 0.2))
    terms = list(line)

    self.caption("Multiply it out, and whole numbers appear.", added=[FadeIn(eta)])
    self.wait(0.5)
    falling = eta[2:].copy()
    self.play(FadeOut(falling, shift=DOWN * 1.2, scale=0.9,
                      rate_func=squish_rate_func(smooth, 0.0, 0.6)),
              LaggedStart(*[FadeIn(t, shift=DOWN * 0.8) for t in terms], lag_ratio=0.35),
              run_time=1.4)
    self.play(dim(eta, 0.3), run_time=0.3)
    self.until(23.0)

    # ------------------------------------------------------------ beat 7
    focus = terms[1]
    minus = MathTex(str(a[shown[1]]), font_size=40, color=BLUE)
    minus.move_to(focus.get_center() + DOWN * 0.6)
    others = [t for t in terms if t is not focus]
    self.caption("The number in front says how strong that vibration is.",
                 added=[dim(t, 0.3) for t in others] + [dim(eta, 0.0)])
    self.zoom_to(focus, zoom=2.6, run_time=1.2,
                 added=[FadeIn(minus, rate_func=squish_rate_func(smooth, 0.65, 1.0))])
    self.until(26.0)

    # ------------------------------------------------------------ beat 8
    self.caption("An automorphic form: a wave with exact symmetry, and a list.",
                 added=[FadeOut(minus)])
    self.pull_back(run_time=1.1, added=[dim(t, 1.0) for t in others] + [dim(eta, 0.3)])
    primes = [p for p in range(2, 14) if all(p % d for d in range(2, p))]
    arrive = []
    for j, p in enumerate(primes):
        x = -4.0 + 1.6 * j
        label = MathTex(str(p), font_size=36, color=INK).move_to(self.at(x, -1.3))
        value = MathTex(str(a[p]), font_size=48, color=BLUE).move_to(self.at(x, -2.0))
        if a[p] != 0:
            come = TransformFromCopy(terms[shown.index(p)], value)
        else:
            left = max(i for i, n in enumerate(shown) if n < p)
            gap = (terms[left].get_right() + terms[left + 1].get_left()) / 2
            come = FadeIn(value, target_position=gap, scale=0.5)
        arrive.append(AnimationGroup(FadeIn(label), come))
    self.play(LaggedStart(*arrive, lag_ratio=0.2), run_time=1.2)
    self.until(29.2)

    # ------------------------------------------------------------ beat 9
    def sink(_m, x):
        wave.pose(stage=3.0, size=rest / a04_RADIUS, light=0.12 * (1 - x))

    self.caption("Here is the wave's own list of numbers.",
                 added=[FadeOut(t) for t in terms] + [FadeOut(eta), UpdateFromAlphaFunc(wave, sink)])
    self.remove(wave)
    self.until(30.8)


# ----------------------------------------------------------------------
# Act 5: The Match (36 s)
# ----------------------------------------------------------------------
def act_05(self):
    # ================================================================ numbers
    limit = 1000
    primes = [n for n in range(2, limit) if all(n % d for d in range(2, math.isqrt(n) + 1))]

    # Coral side: brute-force root counts. It never reads the coefficient list.
    def coral_value(p):
        return sum(1 for x in range(p) if (x ** 3 - x - 1) % p == 0) - 1

    # Blue side: q * prod (1 - q^m)(1 - q^(23m)), exact integers up to q^limit.
    # It never reads the root counts.
    def wave_coefficients(top):
        c = [0] * (top + 1)
        c[1] = 1
        steps = list(range(1, top + 1)) + list(range(23, top + 1, 23))
        for k in steps:
            for n in range(top, k - 1, -1):
                c[n] -= c[n - k]
        return c

    coral = {p: coral_value(p) for p in primes}
    a = wave_coefficients(limit)
    street_primes = [p for p in primes if p <= 59]
    bad = 23
    good_before = [p for p in street_primes if p not in (bad, 59) and coral[p] == a[p]]
    assert len(street_primes) == 17 and len(good_before) == 15
    assert {a[p] for p in good_before} == {-1, 0}
    assert all(coral[p] == a[p] for p in primes if p != bad)

    # ================================================================ helpers
    def clip01(x):
        return min(1.0, max(0.0, x))

    def ramp(t, t0, t1):
        return clip01((t - t0) / (t1 - t0))

    def reg(mob):
        """Remember the full opacities and the points of every part."""
        for x in mob.family_members_with_points():
            x.b0 = (x.get_fill_opacity(), x.get_stroke_opacity())
            x.p0 = x.points.copy()
        return mob

    def op(mob, k):
        for x in mob.family_members_with_points():
            x.set_fill(opacity=x.b0[0] * k, family=False)
            x.set_stroke(opacity=x.b0[1] * k, family=False)

    def tl(mob, f, t0, t1):
        """Play f(t) on ``mob`` while the time t runs from t0 to t1."""
        return UpdateFromAlphaFunc(mob, lambda _m, u: f(t0 + u * (t1 - t0)), rate_func=linear)

    def flat(mob, depth=None):
        """A flat floor object that solids can cover."""
        for x in mob.family_members_with_points():
            x.set_shade_in_3d(True)
            x.self_lit = True
            if depth is not None:
                x.z_index_group = VectorizedPoint(self.at(0, 0, depth))
        return mob

    def cap(text, total, t0, t1):
        """Caption change as animations inside a longer play of ``total`` seconds."""
        old = self._caption_out()
        mid = (t0 + t1) / 2 if old else t0
        for an in old:
            an.set_rate_func(squish_rate_func(smooth, t0 / total, (mid if text else t1) / total))
        if not text:
            return old
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        if words.width > 13.0:
            words.scale_to_fit_width(13.0)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        group = self.fixed(VGroup(plate, words).to_edge(DOWN, buff=0.35))
        self._cap = group
        return old + [FadeIn(group, rate_func=squish_rate_func(smooth, mid / total, t1 / total))]

    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def solid_face(pts, color, normal):
        lit = abs(float(np.dot(normal, light)))
        rgb = np.array(ManimColor(color).to_rgb()) * (0.62 + 0.5 * lit)
        f = VMobject(shade_in_3d=True)
        f.set_points_as_corners([*pts, pts[0]])
        c = ManimColor(tuple(np.clip(rgb, 0, 1)))
        f.set_fill(c, 1.0).set_stroke(c, 0.7, 1.0)
        f.self_lit = True
        return f

    # ================================================================ street
    y_coral, y_blue, y_line, y_prime = -0.9, -1.65, -1.3, -2.25
    xs = {p: (i - 8) * 0.78 for i, p in enumerate(street_primes)}
    side = 0.56

    lanes = VGroup(
        RoundedRectangle(width=13.8,height=0.86, corner_radius=0.12).move_to(self.at(0, -0.87))
        .set_fill("#2a1a14", 0.9).set_stroke("#4a2a1e", 1.5, 1.0),
        RoundedRectangle(width=13.8,height=0.66, corner_radius=0.12).move_to(self.at(0, -1.65))
        .set_fill("#121a24", 0.9).set_stroke("#1d2c3e", 1.5, 1.0),
    )
    flat(lanes, -40)
    contact = flat(Line(self.at(-6.72, y_line), self.at(6.72, y_line))
                   .set_stroke(GRAY, 1.5, 0.5), -39)
    labels = VGroup(*[
        MathTex(str(p), font_size=38, color=GRAY if p == bad else INK)
        .move_to(self.at(xs[p], y_prime)) for p in street_primes if p != 59])
    street = reg(VGroup(lanes, contact, labels))
    label59 = reg(MathTex("59", font_size=38, color=INK).move_to(self.at(xs[59], y_prime)))

    def slot(x, y, color, s=side):
        r = RoundedRectangle(width=s, height=s, corner_radius=0.09)
        return r.set_fill(opacity=0).set_stroke(color, 2, 0.55).move_to(self.at(x, y))

    # ------------------------------------------------------------- discs
    def disc(p, value, color, height):
        sides, r = 24, 0.34
        base = self.at(xs[p], y_line)
        ring = [np.array([r * math.cos(TAU * k / sides), r * math.sin(TAU * k / sides), 0])
                for k in range(sides)]
        up = height * OUT
        body = VGroup()
        for k in range(sides):
            u, v = ring[k], ring[(k + 1) % sides]
            n = (u + v) / np.linalg.norm(u + v)
            if n[1] < 0.35:        # the camera stays on the side y < 0
                body.add(solid_face([base + u, base + v, base + v + up, base + u + up],
                                    ManimColor(color).interpolate(ManimColor(BG), 0.32), n))
        top = solid_face([base + u + up for u in ring], color, OUT)
        top.set_fill(color, 1.0)
        top.set_stroke(ManimColor(color).interpolate(ManimColor(WHITE), 0.35), 1.4, 1.0)
        body.add(top)
        num = MathTex(str(value), font_size=38, color=BG).move_to(base + up + 0.01 * OUT)
        return VGroup(body, num)

    def pose_disc(d, p, s):
        """s = 0: a flat small tile; s = 1: the finished disc."""
        base = self.at(xs[p], y_line)
        k = np.array([0.7 + 0.3 * s, 0.7 + 0.3 * s, max(0.05, s)])
        for x in d.family_members_with_points():
            x.points = base + (x.p0 - base) * k

    prism_c = (-3.7, 2.0, 0.9)
    wave_c = (3.7, 2.0, 0.9)
    src_c = self.at(prism_c[0], prism_c[1], prism_c[2] + 0.35)
    src_b = self.at(wave_c[0], wave_c[1], wave_c[2] + 0.6)

    # ------------------------------------------------------------- pairs
    class Pair:
        pass

    pairs = {}
    for p in street_primes:
        if p == bad:
            continue
        q = Pair()
        q.p, x = p, xs[p]
        q.c = MathTex(str(coral[p]), font_size=40, color=CORAL).move_to(self.at(x, y_coral, 0.02))
        q.b = MathTex(str(a[p]), font_size=40, color=BLUE).move_to(self.at(x, y_blue, 0.02))
        q.sc = slot(x, y_coral, CORAL)
        q.sb = slot(x, y_blue, BLUE)
        q.parts = [q.sc, q.sb, q.c, q.b]
        q.disc = q.ring = None
        if coral[p] == a[p]:                     # gold only if the two values are equal
            q.disc = disc(p, coral[p], GOLD, 0.5 if p == 59 else 0.22)
            q.ring = VGroup(*[Circle(radius=0.36).move_to(self.at(x, y_line, 0.03))
                              .set_fill(opacity=0).set_stroke(GOLD, w, o)
                              for w, o in ((3, 0.9), (9, 0.35), (20, 0.14))])
            q.parts += [q.ring, q.disc]
        q.g = reg(VGroup(*q.parts))
        q.vis = {id(m): 0.0 for m in q.parts}
        q.vis[id(q.sc)] = 1.0
        q.vis[id(q.sb)] = 0.0 if p == 59 else 1.0
        pairs[p] = q

    def show(q, k=1.0):
        for m in q.parts:
            op(m, q.vis[id(m)] * k)

    def set_vis(q, m, v):
        q.vis[id(m)] = v
        op(m, v)

    def gold(q, u, reach=1.0):
        """The disc u seconds after contact."""
        if q.disc is None:
            return
        if u < 0:
            set_vis(q, q.disc, 0.0)
            set_vis(q, q.ring, 0.0)
            return
        w = ramp(u, 0, 0.2)
        pose_disc(q.disc, q.p, w + 0.35 * math.sin(PI * w) * (1 - w * 0.5))
        set_vis(q, q.disc, 1.0 if u > 0.05 else 0.6 + 8 * u)
        f = ramp(u, 0, 0.5 * reach)
        at = self.at(xs[q.p], y_line)
        for x in q.ring.family_members_with_points():
            x.points = at + (x.p0 - at) * (1 + 0.9 * reach * f)
        set_vis(q, q.ring, (1 - f) ** 1.5)

    def travel(q, m, src, dst, u):
        k = smooth(clip01(u))
        m.move_to(src + (dst - src) * k + OUT * 0.6 * math.sin(PI * k))
        set_vis(q, m, clip01(u / 0.18))

    def pair_time(q, t0, trav, lag, ts, tlock, reach=1.0):
        """The life of one pair as a function of the time in the beat."""
        x = xs[q.p]
        sc, sb = self.at(x, y_coral, 0.02), self.at(x, y_blue, 0.02)

        def f(t):
            if t < ts:
                travel(q, q.c, src_c, sc, (t - t0) / trav)
                travel(q, q.b, src_b, sb, (t - t0 - lag) / trav)
            elif t < tlock:
                k = rate_functions.ease_in_quad(ramp(t, ts, tlock))
                q.c.move_to(sc + (self.at(x, y_line + 0.16, 0.02) - sc) * k)
                q.b.move_to(sb + (self.at(x, y_line - 0.16, 0.02) - sb) * k)
                for m in (q.c, q.b):
                    set_vis(q, m, 1.0)
                set_vis(q, q.sc, 1 - k)
                set_vis(q, q.sb, 1 - k)
            else:
                for m in (q.c, q.b, q.sc, q.sb):
                    set_vis(q, m, 0.0)
            gold(q, t - tlock, reach)
        return f

    def quick(p, t0, tlock):
        d = tlock - t0
        return pair_time(pairs[p], t0, 0.55 * d, 0.12 * d, 0.76 * d + t0, tlock, 0.7)

    # ------------------------------------------------------------- 23
    gray23 = reg(disc(bad, a[bad], GRAY, 0.22))
    op(gray23, 0)

    # ------------------------------------------------------------- prism
    R3, half, rb = 1.4, 0.18, 0.23
    pc = self.at(*prism_c)
    corners = [np.array([R3 * math.cos(t), R3 * math.sin(t), 0])
               for t in (0, TAU / 3, 2 * TAU / 3)]
    slab = VGroup()
    up = half * OUT
    for i in range(3):
        u, v = corners[i], corners[(i + 1) % 3]
        n = (u + v) / np.linalg.norm(u + v)
        slab.add(solid_face([pc + u - up, pc + v - up, pc + v + up, pc + u + up], "#8f4630", n))
    lid = solid_face([pc + u + up for u in corners], CORAL, OUT)
    lid.set_fill(CORAL, 1.0).set_stroke("#f3b79f", 2.0, 1.0)
    slab.add(lid)

    def ball(c):
        s = lit_surface(lambda u, v: c + rb * np.array([math.sin(u) * math.cos(v),
                                                        math.sin(u) * math.sin(v), math.cos(u)]),
                        (0.001, 0.8 * PI), (0, TAU),
                        colors=(ManimColor(INK).interpolate(ManimColor(BG), 0.2),),
                        resolution=(10, 16))
        for f in s:                # painter's order: the ball lies in front of the slab
            f.z_index_group = VectorizedPoint(f.get_center() + np.array([0, -2.0, 2.0]))
        s.c0 = c
        return s

    balls = VGroup(*[ball(pc + c) for c in corners])
    prism = reg(VGroup(slab, balls))

    def pulse(t):
        k = 1 + 0.4 * math.sin(PI * ramp(t, 0.0, 0.7))
        for s in balls:
            for x in s.family_members_with_points():
                x.points = s.c0 + (x.p0 - s.c0) * k

    # ------------------------------------------------------------- wave
    ms = np.arange(1, 61)

    def wave_point(r, t):
        z = r * np.exp(1j * t)
        f = z * np.prod((1 - z ** ms) * (1 - z ** (23 * ms)))
        s = 1.6 * r / 0.8
        return self.at(wave_c[0] + s * math.cos(t), wave_c[1] + s * math.sin(t),
                       wave_c[2] + 0.55 * f.real)

    wave = reg(VGroup(*[
        lit_surface(wave_point, (0.001, 0.8), (TAU * k / 8, TAU * (k + 1) / 8),
                    colors=(BLUE,), resolution=(11, 10))for k in range(8)]))

    # ------------------------------------------------------------- the long line
    n_end = max(n for n in range(60, 66) if a[n] != 0 and n <= 62)
    parts, digit_at, power_at = [], None, None
    for n in range(1, n_end + 1):
        if a[n] == 0:
            continue
        sign = "-" if a[n] < 0 else ("+" if parts else "")
        power = "q" if n == 1 else "q^{%d}" % n
        if abs(a[n]) > 1:
            parts += [sign, str(abs(a[n])), power]
            if n == 59:
                digit_at, power_at = len(parts) - 2, len(parts) - 1
        else:
            parts.append(sign + power)
    nxt = next(a[n] for n in range(n_end + 1, limit) if a[n] != 0)
    parts.append(("-" if nxt < 0 else "+") + r"\cdots")
    line = MathTex(*parts, font_size=24, color=BLUE)
    line.shift(self.at(6.1, y_blue) - line.get_left())
    digit = line[digit_at]
    line.shift(UP * (self.at(0, y_blue)[1] - digit.get_center()[1]))
    reg(line)
    op(line, 0)
    others = VGroup(*[m for i, m in enumerate(line) if i not in (digit_at, power_at)])
    digit_c = digit.get_center().copy()
    digit_h = digit.height

    empty_slot = reg(slot(xs[59], y_blue, BLUE, 0.62).set_stroke(BLUE, 3, 1.0))
    op(empty_slot, 0)

    # ------------------------------------------------------------- beads
    beads = VGroup()
    for i, p in enumerate(primes):
        row, col = divmod(i, 42)
        ok = p != bad and coral[p] == a[p]
        beads.add(Circle(radius=0.09).set_stroke(width=0)
                  .set_fill(GOLD if ok else GRAY, 1.0 if ok else 0.8)
                  .move_to(self.at(-6.15 + 0.3 * col, 2.6 - 0.4 * row)))
    edge = Line(self.at(6.45, 2.8), self.at(6.45, 1.2)).set_stroke(GRAY, 2, 0.8)
    note = Text("below %d" % limit, font_size=28, color=GRAY)
    note.move_to(self.at(6.45, 0.85), aligned_edge=RIGHT)
    beyond = VGroup(*[Circle(radius=0.09).set_fill(opacity=0).set_stroke(GRAY, 1.5, 0.45)
                      .move_to(self.at(6.75, 2.6 - 0.4 * r)) for r in range(4)])
    tail = VGroup(edge, note, beyond)
    field = reg(VGroup(beads, tail))
    op(field, 0)

    def fill_beads(t):
        for i, m in enumerate(beads):
            op(m, ramp(t, 0.4 + 0.92 * i / len(beads), 0.48 + 0.92 * i / len(beads)))
        op(tail, ramp(t, 1.4, 1.7))

    def fader(mob, k0, k1, t0, t1):
        return lambda t: op(mob, k0 + (k1 - k0) * smooth(ramp(t, t0, t1)))

    def fader_pair(q, k0, k1, t0, t1):
        return lambda t: show(q, k0 + (k1 - k0) * smooth(ramp(t, t0, t1)))

    # ================================================================ beat 1
    self.headline("Put the two lists\n    face to face.", hold=1.6, size=68, fade=0.6)
    self.until(4.8)

    # ================================================================ beat 2
    flat(self.deck, -41)          # the solids cover the floor outline during this act
    for m in (street, label59, prism, wave):
        op(m, 0)
    early = [pairs[p] for p in good_before]
    everyone = early + [pairs[59]]
    for q in everyone:
        show(q, 0.0)
    self.add(street, label59, wave, prism, *[q.g for q in everyone])
    self.cam(center=self.S, phi=20, theta=-90, zoom=0.95, run_time=1.0, added=[
        *[tl(m, fader(m, 0, 1, 0, 1), 0, 1) for m in (street, label59, prism, wave)],
        *[tl(q.g, fader_pair(q, 0, 1, 0, 1), 0, 1) for q in everyone],
        *cap("From the triangle, minus one. From the wave, minus one.", 1.0, 0.3, 0.9)])
    self.play(tl(pairs[2].g, pair_time(pairs[2], 0, 0.6, 0.3, 1.3, 1.7, 1.5), 0, 2.45),
              run_time=2.45)
    self.until(8.4)

    # ================================================================ beat 3
    self.play(tl(pairs[3].g, pair_time(pairs[3], 0, 0.55, 0.2, 0.9, 1.2), 0, 1.3),
              *cap("Gold means that two numbers have met.", 1.3, 0, 0.45), run_time=1.3)
    self.play(tl(pairs[3].g, pair_time(pairs[3], 0, 0.55, 0.2, 0.9, 1.2), 1.3, 3.0),
              tl(pairs[5].g, pair_time(pairs[5], 1.3, 0.5, 0.15, 2.1, 2.35), 1.3, 3.0),
              run_time=1.7)
    self.until(11.4)

    # ================================================================ beat 4
    first = [p for p in good_before if 5 < p < bad]
    locks = [0.62, 1.02, 1.32, 1.55, 1.72]
    starts = [0.0, 0.42, 0.78, 1.06, 1.27]
    later = [p for p in good_before if p > bad]
    fs = [(pairs[p], quick(p, s, k)) for p, s, k in zip(first, starts, locks)]
    self.play(*[tl(q.g, f, 0, 1.8) for q, f in fs],
              *cap("Twenty-three is set aside. Every other pair here locks.", 1.8, 0, 0.45),
              run_time=1.8)
    self.add(gray23)
    self.play(*[tl(q.g, f, 1.8, 2.5) for q, f in fs],
              tl(gray23, fader(gray23, 0, 1, 1.85, 2.15), 1.8, 2.5), run_time=0.7)
    ls = [(pairs[p], quick(p, 0.19 * i, 0.19 * i + 0.62)) for i, p in enumerate(later)]
    self.play(*[tl(q.g, f, 0, 2.1) for q, f in ls], run_time=2.1)
    self.until(16.2)

    # ================================================================ beat 5
    word = {15: "Fifteen"}[len(good_before)]
    self.play(*cap(word + " pairs, all minus one or zero. Only luck?", 0.4, 0, 0.4), run_time=0.4)
    self.until(17.8)

    # ================================================================ beat 6
    q59 = pairs[59]
    slot59 = self.at(xs[59], y_coral, 0.02)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.2, added=[
        tl(prism, pulse, 0, 1.2),
        tl(q59.g, lambda t: travel(q59, q59.c, src_c, slot59, (t - 0.3) / 0.85), 0, 1.2),
        *cap("At 59 the triangle stands still. Its number is two.", 1.2, 0, 0.45)])
    self.add(empty_slot)
    low = 0.12
    rest = [street, prism, wave, gray23]
    self.play(*[tl(m, fader(m, 1, low, 0, 0.5), 0, 0.5) for m in rest],
              *[tl(q.g, fader_pair(q, 1, low, 0, 0.5), 0, 0.5) for q in early],
              tl(empty_slot, fader(empty_slot, 0, 1, 0, 0.4), 0, 0.5), run_time=0.5)
    self.until(20.0)

    # ================================================================ beat 7
    iris_c = self.at(xs[59], y_blue)

    def iris(t):
        k = smooth(ramp(t, 0.3, 1.3))
        # It opens a little and is gone before its lower edge nears the caption.
        empty_slot.points = iris_c + (empty_slot.p0 - iris_c) * (1 + k)
        op(empty_slot, 1 - smooth(ramp(t, 0.3, 0.8)))

    def dawn(t):
        for i, m in enumerate(line):
            op(m, smooth(ramp(t, 0.25 + 0.08 * min(i, 6), 0.6 + 0.08 * min(i, 6))))

    def deck_op(k0, k1, t0, t1):
        return lambda t: self.deck.set_stroke(
            opacity=0.35 * (k0 + (k1 - k0) * smooth(ramp(t, t0, t1))))

    self.add(line)
    self.cam(center=iris_c, phi=0, theta=-90, zoom=3.0, run_time=1.4, added=[
        # The engraved primes go first: the zoom carries them toward the caption.
        tl(street, fader(street, low, 0, 0, 0.3), 0, 1.4),
        *[tl(m, fader(m, low, 0, 0.3, 1.1), 0, 1.4) for m in rest if m is not street],
        *[tl(q.g, fader_pair(q, low, 0, 0.3, 1.1), 0, 1.4) for q in early],
        tl(q59.g, fader_pair(q59, 1, 0, 0.6, 1.25), 0, 1.4),
        tl(label59, fader(label59, 1, 0, 0, 0.3), 0, 1.4),
        tl(self.deck, deck_op(1, 0, 0, 0.8), 0, 1.4),
        tl(empty_slot, iris, 0, 1.4), tl(line, dawn, 0, 1.4),
        *cap("The same wave, multiplied out further. Small terms pass by.", 1.4, 0, 0.5)])
    hidden = [*rest, label59, empty_slot, *[q.g for q in everyone]]
    self.remove(*hidden)
    self.cam(center=digit_c, zoom=3.0, run_time=3.4, rate_func=rate_functions.ease_in_out_sine)
    self.until(24.8)

    # ================================================================ beat 8
    self.play(tl(line, fader(others, 1, 0.25, 0, 0.5), 0, 1.1),
              *cap("This is vibration number 59.", 1.1, 0, 0.45), run_time=1.1)
    big = 1.4 / digit_h

    def pose_digit(centre, s):
        for x in digit.family_members_with_points():
            x.points = centre + (x.p0 - digit_c) * s

    def grow(t):
        op(others, 0.25 * (1 - smooth(ramp(t, 0, 0.5))))
        op(line[power_at], 1 - smooth(ramp(t, 0, 0.5)))
        pose_digit(digit_c, 1 + (big - 1) * smooth(ramp(t, 0.1, 1.2)))

    self.play(tl(line, grow, 0, 1.2), *cap(None, 1.2, 0, 0.4), run_time=1.2)
    self.until(28.2)

    # ================================================================ beat 9
    T = 2.8
    land = smooth(1.5 / T)
    small = q59.c.height / digit_h
    blue_slot = self.at(xs[59], y_blue, 0.02)

    def come_home(t):
        # The digit follows the progress of the camera, so it stays in the frame.
        k = 1 - (1 - clip01(smooth(clip01(t / T)) / land)) ** 1.05
        if t < 1.5:
            pose_digit(digit_c + (blue_slot - digit_c) * k, big * (small / big) ** k)
        elif t < 1.8:
            m = rate_functions.ease_in_quad(ramp(t, 1.5, 1.8))
            pose_digit(blue_slot + (self.at(xs[59], y_line - 0.16, 0.02) - blue_slot) * m, small)
        else:
            op(digit, 0)

    def lock59(t):
        k = smooth(ramp(t, 0.8, 1.4))
        q59.vis[id(q59.b)] = q59.vis[id(q59.sb)] = 0.0
        if t < 1.8:
            m = rate_functions.ease_in_quad(ramp(t, 1.5, 1.8))
            q59.c.move_to(slot59 + (self.at(xs[59], y_line + 0.16, 0.02) - slot59) * m)
            set_vis(q59, q59.c, k)
            set_vis(q59, q59.sc, k * (1 - m))
        else:
            set_vis(q59, q59.c, 0.0)
            set_vis(q59, q59.sc, 0.0)
        gold(q59, t - 1.8, 1.8)

    self.remove(line)
    self.add(street, label59, wave, prism, gray23, *[q.g for q in everyone], line)
    self.cam(center=self.S, phi=52, theta=-90, zoom=0.88, run_time=T, added=[
        *[tl(m, fader(m, 0, 1, 0.7, 2.0), 0, T) for m in (*rest, label59)],
        *[tl(q.g, fader_pair(q, 0, 1, 0.7, 2.0), 0, T) for q in early],
        tl(self.deck, deck_op(0, 1, 1.0, 2.6), 0, T),
        tl(q59.g, lock59, 0, T), tl(line, come_home, 0, T),
        *cap("The wave never saw the equation. At 59, both say two.", T, 1.8, 2.2)])
    self.remove(line, empty_slot)
    self.orbit(0.03)
    self.until(32.2)
    self.stop_orbit()

    # ================================================================ beat 10
    self.add(field)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.2, added=[
        tl(prism, fader(prism, 1, 0, 0, 0.6), 0, 1.2),
        tl(wave, fader(wave, 1, 0, 0, 0.6), 0, 1.2),
        tl(field, fill_beads, 0, 1.2),
        *cap("Checked at every prime below 1000, except 23.", 1.2, 0, 0.5)])
    self.remove(prism, wave)
    self.deck.set_shade_in_3d(False)
    del self.deck.z_index_group
    self.play(tl(field, fill_beads, 1.2, 1.7), run_time=0.5)
    self.until(34.8)


# ----------------------------------------------------------------------
# Act 6: It Happens Again (26 s)
# ----------------------------------------------------------------------
def act_06(self):
    PALE = "#f3b79f"

    # ------------------------------------------------------------ mathematics
    def primes_below(n):
        return [p for p in range(2, n) if all(p % d for d in range(2, int(p ** 0.5) + 1))]

    def solutions(p):
        """All (X, Y) modulo p with Y^2 + Y = X^3 - X^2: every pair is tried."""
        return [(X, Y) for X in range(p) for Y in range(p)
                if (Y * Y + Y - X ** 3 + X * X) % p == 0]

    def curve_points(p):
        """The same count for larger p, with a table of the left side, plus infinity."""
        left = Counter((Y * Y + Y) % p for Y in range(p))
        return 1 + sum(left[(X ** 3 - X * X) % p] for X in range(p))

    def wave_coefficients(top):
        """Integer coefficients of q prod (1-q^m)^2 (1-q^(11m))^2 up to q^top."""
        c = [0] * (top + 1)
        c[1] = 1
        for step in (1, 11):
            for k in range(step, top + 1, step):
                for _ in range(2):
                    for j in range(top, k - 1, -1):
                        c[j] -= c[j - k]
        return c

    primes600 = primes_below(600)
    primes = primes_below(102)
    a = wave_coefficients(600)
    count = {p: curve_points(p) for p in primes600}
    coral_value = {p: p + 1 - count[p] for p in primes600}
    agree = {p: p != 11 and coral_value[p] == a[p] for p in primes600}
    pegs7 = solutions(7)
    points7 = len(pegs7) + 1

    ms = np.arange(1, 61)

    def g(q):
        return q * np.prod((1 - q ** ms) ** 2) * np.prod((1 - q ** (11 * ms)) ** 2)

    # ------------------------------------------------------------ solids
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def view(phi, theta):
        f, t = phi * DEGREES, theta * DEGREES
        return np.array([math.sin(f) * math.cos(t), math.sin(f) * math.sin(t), math.cos(f)])

    views = [view(*w) for w in ((0, -90), (30, -84), (58, -86), (58, -70), (58, -52),
                                (66, -68), (66, -60), (70, -50))]

    def shade(face, normal, color):
        lit = max(0.0, float(np.dot(normal, light)))
        rgb = np.array(ManimColor(color).to_rgb(), dtype=float) * (0.52 + 0.62 * lit)
        tone = ManimColor(tuple(np.clip(rgb + 0.16 * lit ** 12, 0.0, 1.0)))
        face.self_lit = True
        face.set_fill(tone, opacity=1.0)
        face.set_stroke(tone, width=0.8, opacity=1.0)
        return face

    def flat_face(points, normal, color):
        face = VMobject(shade_in_3d=True)
        face.set_points_as_corners([*points, points[0]])
        return shade(face, np.array(normal, dtype=float), color)

    def solid(x, y, profile, color, n=12):
        """Solid of revolution; ``profile`` is (radius, z) from the lowest point up.

        Faces that no camera pose of this act can see are left out.
        """
        out = VGroup()
        for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
            dr, dz = r1 - r0, z1 - z0
            size = math.hypot(dr, dz)
            if dz == 0:  # a flat lid is one face
                out.add(flat_face([self.at(x + r0 * math.cos(TAU * k / n),
                                           y + r0 * math.sin(TAU * k / n), z0)
                                   for k in range(n)], OUT, color))
                continue
            for k in range(n):
                b0, b1 = TAU * k / n, TAU * (k + 1) / n
                mid = (b0 + b1) / 2
                normal = np.array([dz * math.cos(mid), dz * math.sin(mid), -dr]) / size
                if max(float(np.dot(normal, w)) for w in views) < 0.0:
                    continue
                ring = [(r0, z0, b0), (r0, z0, b1), (r1, z1, b1), (r1, z1, b0)]
                out.add(flat_face([self.at(x + r * math.cos(b), y + r * math.sin(b), z)
                                   for r, z, b in ring], normal, color))
        return out

    def dome(r, z, up=True, bands=3):
        """Profile of a half sphere of radius r on the level z."""
        angles = [90 * DEGREES * k / bands for k in range(1, bands + 1)]
        if up:
            return [(r * math.cos(t), z + r * math.sin(t)) for t in angles]
        return [(r * math.cos(t), z - r * math.sin(t)) for t in reversed(angles)]

    def ball(x, y, z, r, color, bands=4, n=16):
        return solid(x, y, dome(r, z, False, bands) + [(r, z)] + dome(r, z, True, bands), color, n)

    def sunk(mob, k, level=None, show=None):
        """Animation: colours sink to ``k`` of their strength over the background.

        The solids stay opaque, so no hidden faces shine through. ``level`` flattens
        the heights, for the view from straight above. ``show`` = 0 also takes the
        solid out of the picture and ``show`` = 1 brings it back.
        """
        for x in mob.family_members_with_points():
            if not hasattr(x, "tone"):
                x.tone = x.get_stroke_color()
            if not hasattr(x, "filled"):
                x.filled = x.get_fill_opacity() > 0

        def work(m):
            for x in m.family_members_with_points():
                tone = interpolate_color(ManimColor(BG), x.tone, k)
                x.set_stroke(tone, opacity=show)
                if x.filled:
                    x.set_fill(tone, opacity=show)
                if level is not None:
                    x.points[:, 2] = level(x.points[:, 2])
            return m
        return ApplyFunction(work, mob)

    # ------------------------------------------------------------ fixed text
    def win(anim, start, end):
        anim.set_rate_func(squish_rate_func(smooth, start, end))
        return anim

    def new_caption(text, start=0.0, end=0.5):
        """The kit's caption as animations, so that it can change during a move."""
        middle = (start + end) / 2
        out = [win(m, start, middle) for m in self._caption_out()]
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        if words.width > 13.0:
            words.scale_to_fit_width(13.0)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        self._cap = self.fixed(VGroup(plate, words).to_edge(DOWN, buff=0.35))
        return out + [win(FadeIn(self._cap), middle, end)]

    def new_card(body, start=0.0, end=0.5):
        middle = (start + end) / 2
        out = [win(m, start, middle) for m in self._card_out()]
        plate = SurroundingRectangle(body, buff=0.2, stroke_color=GRAY, stroke_width=1,
                                     fill_color=BG, fill_opacity=0.85)
        self._card = self.fixed(VGroup(plate, body).to_edge(UP, buff=0.35))
        return out + [win(FadeIn(self._card), middle, end)]

    def formula(parts, colors, size):
        f = MathTex(*parts, color=INK, font_size=size)
        for i, c in colors.items():
            f[i].set_color(c)
        return f

    # ============================================================ beat 1 (to 4.0)
    self.headline("It happens again.", hold=1.1, size=80, fade=0.4)

    # ============================================================ beat 2 (to 8.6)
    cell = 0.8

    def peg_at(X, Y):
        return -2.6 + (X - 3) * cell, (Y - 3) * cell

    def peg(X, Y, r, h, color):
        x, y = peg_at(X, Y)
        return solid(x, y, [(r, -0.74), (r, -0.74 + h)] + dome(r, -0.74 + h), color,
                     18 if (X, Y) in pegs7 else 10)

    # The plate is cut into one tile for each pair, so each tile sorts under its peg.
    plate = VGroup()
    half = cell / 2
    for X in range(7):
        for Y in range(7):
            x, y = peg_at(X, Y)
            tile = flat_face([self.at(x - half, y - half, -0.8), self.at(x + half, y - half, -0.8),
                              self.at(x + half, y + half, -0.8), self.at(x - half, y + half, -0.8)],
                             OUT, "#30302c" if (X + Y) % 2 else "#24241f")
            plate.add(tile)
    for k in range(7):
        x, y = peg_at(k, k)
        plate.add(flat_face([self.at(x - half, -2.8, -0.8), self.at(x + half, -2.8, -0.8),
                             self.at(x + half, -2.8, -1.0), self.at(x - half, -2.8, -1.0)],
                            DOWN, "#30302c"))
        plate.add(flat_face([self.at(0.2, y - half, -0.8), self.at(0.2, y + half, -0.8),
                             self.at(0.2, y + half, -1.0), self.at(0.2, y - half, -1.0)],
                            RIGHT, "#30302c"))

    def stand(mob, phi, theta):
        """Turn a flat label so that it faces the camera pose (phi, theta)."""
        c = mob.get_center()
        mob.rotate(phi * DEGREES, axis=RIGHT, about_point=c)
        return mob.rotate((theta + 90) * DEGREES, axis=OUT, about_point=c)

    grid_digits = VGroup()
    for k in range(7):
        x, y = peg_at(k, k)
        for spot in ((x, -3.12), (0.55, y)):
            digit = Text(str(k), font_size=26, color=GRAY).move_to(self.at(*spot, -0.8))
            grid_digits.add(stand(digit, 50, -78))

    low = {(X, Y): peg(X, Y, 0.11, 0.16, GRAY) for X in range(7) for Y in range(7)}
    high = {s: peg(*s, 0.2, 1.3, CORAL) for s in pegs7}
    field = VGroup(plate, grid_digits, *low.values())
    far = (-0.6, 2.6, 1.15)  # under the cards; covers no peg from theta -84 to -54
    infinity = ball(*far, 0.34, PALE, n=20)

    # The still disc on which the second wave will rise.
    wave_z = 0.45
    still_tone = interpolate_color(ManimColor(BG), ManimColor(BLUE), 0.13)
    disc = Circle(radius=2.3, stroke_color=BLUE, stroke_width=2, stroke_opacity=0.45,
                  fill_color=still_tone, fill_opacity=1).move_to(self.at(4.0, 0, wave_z))
    disc.set_shade_in_3d(True)
    disc.self_lit = True

    curve = formula(["y^2", "+", "y", "=", "x^3", "-", "x^2"],
                    {i: CORAL for i in (0, 1, 2, 4, 5, 6)}, 40)
    # Zoom 0.82 keeps the back pegs clear of the tall product card in beat 4.
    self.cam(center=self.S, phi=58, theta=-84, zoom=0.82, run_time=1.6,
             added=[win(FadeIn(field), 0.0, 0.7), win(FadeIn(disc), 0.3, 1.0), *new_card(curve, 0.4, 0.9),
                    *new_caption("Nine pegs solve it, and one point stands at infinity.", 0.4, 0.9)])
    self.orbit(0.05)

    sweep = VGroup(*[Line(self.at(-5.4, -2.8, -0.6), self.at(-5.4, 2.8, -0.6))
                     .set_stroke(INK, width=w, opacity=0.0) for w in (3, 10, 24)])
    strengths = (0.95, 0.28, 0.10)
    sweep_start = sweep.get_center().copy()
    travel = 0.8

    def run_light(mob, alpha):
        s = min(alpha / travel, 1.0)
        mob.move_to(sweep_start + RIGHT * 5.6 * s)
        level = min(1.0, 8 * s) if s < 1.0 else max(0.0, 1 - (alpha - travel) / (1 - travel))
        for line, k in zip(mob, strengths):
            line.set_stroke(opacity=k * level)

    rises = []
    for (X, Y), tall in high.items():
        t = travel * (X + 0.5) / 7
        rises.append(win(Transform(low[(X, Y)], tall), t, min(t + 0.25, 1.0)))
    self.add(sweep)
    self.play(UpdateFromAlphaFunc(sweep, run_light, rate_func=linear), *rises, run_time=1.4)
    self.remove(sweep)
    self.play(FadeIn(infinity, scale=0.3), run_time=0.4)
    self.until(8.6)

    # ============================================================ beat 3 (to 11.8)
    diff7 = 7 + 1 - points7
    tally = formula(["7", "+", "1", "-", str(points7), "=", str(diff7)],
                    {0: OLIVE, 4: CORAL, 6: CORAL}, 44)
    late = [tally[4], tally[5], tally[6]]
    for part in late:
        part.set_opacity(0)
    self.play(*new_card(tally, 0.0, 1.0),
              *new_caption("Count the points; compare with p + 1.", 0.0, 1.0), run_time=0.6)

    def pulse(mob, base):
        bright = mob.copy().scale(1.22, about_point=base)
        for face in bright.family_members_with_points():
            tone = interpolate_color(face.get_fill_color(), ManimColor(INK), 0.45)
            face.set_fill(tone).set_stroke(tone)
        return Transform(mob, bright, rate_func=there_and_back)

    beats = [pulse(low[s], self.at(*peg_at(*s), -0.74)) for s in pegs7]
    beats.append(pulse(infinity, self.at(*far)))
    self.play(*beats, win(tally[4].animate.set_opacity(1), 0.0, 0.45), run_time=0.8)
    self.play(tally[5].animate.set_opacity(1), tally[6].animate.set_opacity(1), run_time=0.4)
    self.until(11.8)

    # ============================================================ beat 4 (to 14.6)
    def wave_point(u, v):
        r = 0.001 + 0.799 * u
        t = v
        q = r * complex(math.cos(t), math.sin(t))
        return self.at(4.0 + 2.3 * (r / 0.8) * math.cos(t), 2.3 * (r / 0.8) * math.sin(t),
                       wave_z + 0.4 * g(q).real)

    wave = VGroup(*[lit_surface(wave_point, (0, 1), (TAU * k / 12, TAU * (k + 1) / 12),
                                colors=(BLUE,), resolution=(12, 6)) for k in range(12)])
    calm = wave.copy()
    for face in calm.family_members_with_points():
        face.points[:, 2] = wave_z
        face.set_fill(still_tone).set_stroke(still_tone)
    eta = formula([r"\eta(z)^2\,\eta(11z)^2", "=", "q", r"\prod_{m\ge 1}",
                   "(1-q^m)^2", "(1-q^{11m})^2"], {i: BLUE for i in (0, 2, 3, 4, 5)}, 36)
    self.orbit(0.06)
    self.remove(disc)
    self.add(calm)
    self.play(Transform(calm, wave), *new_card(eta, 0.0, 0.6),
              *new_caption("A second wave, again made only by multiplying.", 0.0, 0.6),
              run_time=1.2)
    self.until(14.6)

    # ============================================================ beat 5 (to 18.4)
    unit, rad = 0.2, 0.17

    def post_x(i):
        return (i - 12.5) * 0.5

    def post(i, y, value, color, n):
        h = unit * value
        if value > 0:
            profile = [(rad, 0.0), (rad, h)] + dome(rad, h)
        elif value < 0:
            profile = dome(rad, h, False) + [(rad, h), (rad, 0.0), (0.0, 0.0)]
        else:
            profile = dome(rad, 0.0, False) + [(rad, 0.0)] + dome(rad, 0.0)
        full = solid(post_x(i), y, profile, color, n)
        for face in full:
            z = face.points[:, 2].copy()
            face.z_full = z
            face.z_seed = (np.maximum(z - h, 0) if value > 0
                           else np.minimum(z - h, 0) if value < 0 else z)
            face.tone = face.get_fill_color()
        raise_post(full, 0.0)
        return full

    def raise_post(mob, s):
        """The post at the fraction ``s`` of its height: opaque from the start."""
        for face in mob:
            face.points[:, 2] = face.z_seed + s * (face.z_full - face.z_seed)
            tone = interpolate_color(ManimColor(BG), face.tone, min(1.0, 3 * s))
            level = 1.0 if s > 0 else 0.0
            face.set_fill(tone, opacity=level).set_stroke(tone, opacity=level)

    posts, grow, bars, bar_of = VGroup(), [], VGroup(), {}
    for i, p in enumerate(primes):
        n = 24 if p == 89 else 14
        for y, value, color in ((-0.55, coral_value[p], CORAL), (0.55, a[p], BLUE)):
            one = post(i, y, value, GRAY if p == 11 else color, n)
            posts.add(one)
            t = 0.4 + 0.3 * i / 25
            grow.append(UpdateFromAlphaFunc(
                one, raise_post, rate_func=squish_rate_func(smooth, t, t + 0.3)))
        if agree[p]:
            v = coral_value[p]
            tip = unit * v + (rad if v >= 0 else -rad)
            bar = Line(self.at(post_x(i), -0.55, tip), self.at(post_x(i), 0.55, tip))
            bar.set_stroke(GOLD, width=7).set_shade_in_3d(True)
            bar.self_lit = True
            bars.add(bar)
            bar_of[p] = bar

    # Zero lines: pieces between the posts, so that each piece sorts by depth.
    zero = VGroup()
    ends = [-6.6] + [post_x(i) for i in range(26)] + [6.6]
    for y, color in ((-0.55, CORAL), (0.55, BLUE)):
        for x0, x1 in zip(ends, ends[1:]):
            for width, opacity in ((2.5, 0.9), (9, 0.18)):
                piece = Line(self.at(x0, y), self.at(x1, y)).set_stroke(color, width, opacity)
                piece.set_shade_in_3d(True)
                piece.self_lit = True
                zero.add(piece)

    shown = (2, 11, 23, 89)
    signs = {}
    for p in shown:  # upright, just under the foot of the coral post
        label = Text(str(p), font_size=32, color=GRAY if p == 11 else INK)
        # 11 hangs lower, clear of the gold bar at 7; 89 moves right, clear of the post at 83.
        foot = -0.45 if p == 11 else min(0.0, unit * coral_value[p] - rad)
        aside = 0.08 if p == 89 else 0.0
        label.move_to(self.at(post_x(primes.index(p)) + aside, -0.75, foot - 0.27))
        signs[p] = stand(label, 66, -60)

    self.stop_orbit()
    self.add(posts)
    # The centre is a little low, so that the hanging posts stay above the caption.
    self.cam(center=self.at(0, 0, -0.6), phi=66, theta=-68, zoom=0.95, run_time=1.4,
             added=[win(FadeOut(m), 0.0, 0.4) for m in (field, infinity, calm)]
             + [win(m, 0.0, 0.3) for m in self._card_out()]
             + [win(FadeIn(zero), 0.25, 0.6)] + grow
             + [win(FadeIn(s), 0.6, 1.0) for s in signs.values()]
             + new_caption("New equation, new wave. The numbers agree again.", 0.0, 0.6))
    self.orbit(0.08)
    self.play(LaggedStart(*[Create(b) for b in bars], lag_ratio=0.12), run_time=0.9)
    self.until(18.4)

    # ============================================================ beat 6 (to 20.8)
    k89 = primes.index(89)
    pair = [posts[2 * k89], posts[2 * k89 + 1], bar_of[89]]
    # The neighbours from 67 on would hang into the caption: they leave for this beat.
    near = [m for i, p in enumerate(primes) if p >= 67 and p != 89
            for m in (posts[2 * i], posts[2 * i + 1], bar_of[p])]
    away = {id(m) for m in pair + near}
    rest = [m for m in [*posts, *bars] if id(m) not in away] + [zero]
    others = [signs[p] for p in shown if p != 89]
    peak = formula(["89", "+", "1", "-", str(count[89]), "=", str(coral_value[89]), "=", "a_{89}"],
                   {0: OLIVE, 4: CORAL, 6: GOLD, 7: GOLD, 8: BLUE}, 44)
    self.cam(center=self.at(5.0, 0, 1.32), phi=70, theta=-55, zoom=1.45, run_time=1.1,
             added=[sunk(m, 0.25) for m in rest] + [dim(m, 0.25) for m in others]
             + [win(sunk(m, 0.0, show=0), 0.0, 0.45) for m in near]
             # The label steps to the left of the post's foot, clear of the caption.
             + [win(signs[89].animate.shift(self.at(-0.7, 0, 0.06) - self.S), 0.2, 1.0)]
             + new_card(peak, 0.3, 1.0)
             + new_caption("At 89: fifteen on both sides.", 0.0, 0.9))
    self.orbit(0.05)
    self.until(20.8)

    # ============================================================ beat 7 (to 24.8)
    beads = []
    for k, p in enumerate(primes600):
        spot = self.at(-6.15 + 0.3 * (k % 37), 2.2 - 0.35 * (k // 37))
        bead = Circle(radius=0.09, stroke_width=0, fill_opacity=1,
                      fill_color=GOLD if agree[p] else GRAY).move_to(spot)
        t = 0.38 + 0.47 * k / len(primes600)
        beads.append(win(FadeIn(bead), t, t + 0.15))
    beyond = VGroup(Line(self.at(4.95, 2.4), self.at(4.95, 1.3)).set_stroke(GRAY, 2, 0.9))
    for row in range(3):
        for col in range(5):
            beyond.add(Circle(radius=0.09, stroke_color=GRAY, stroke_width=1.5, stroke_opacity=0.45)
                       .move_to(self.at(5.25 + 0.3 * col, 2.2 - 0.35 * row)))
    floor_labels = VGroup(*[
        Text(str(p), font_size=22, color=GRAY if p == 11 else INK).move_to(self.at(post_x(i), -1.35))
        for i, p in enumerate(primes)])
    credit = Text("Wiles, Taylor–Wiles, Breuil–Conrad–Diamond–Taylor", font_size=28, color=INK)
    credit.move_to(self.at(0, -2.2))

    hidden = {id(m) for m in near}

    def when(m):
        """The hidden neighbours come back late, when the camera is almost overhead."""
        return (0.45, 1.0) if id(m) in hidden else (0.0, 1.0)

    # Seen from above a height says nothing and perspective would bend the rows:
    # the posts settle to the floor, each pair over its own prime.
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.3,
             added=[win(sunk(m, 0.35, lambda z: 0.01 * z, show=1), *when(m)) for m in posts]
             + [win(sunk(b, 0.45, lambda z: 0.04 + 0 * z, show=1), *when(b)) for b in bars]
             + [sunk(zero, 0.35)]
             + [win(FadeOut(s), 0.0, 0.4) for s in signs.values()]
             + [win(FadeIn(floor_labels), 0.55, 1.0)] + beads
             + [win(m, 0.0, 0.3) for m in self._card_out()]
             + new_caption("We checked below 600, except 11. The theorem covers all good primes.",
                           0.1, 0.8))
    self.play(FadeIn(beyond), FadeIn(credit), run_time=0.4)
    self.until(24.75)


# ----------------------------------------------------------------------
# Act 7: One List, Two Owners (36 s)
# ----------------------------------------------------------------------
def a07_wave_coefficients(top):
    """Exact integer coefficients of q prod (1-q^m)(1-q^(23m)), up to q^top."""
    poly = [0] * (top + 1)
    poly[1] = 1
    for m in range(1, top + 1):
        for step in (m, 23 * m):
            if step <= top:
                for n in range(top, step - 1, -1):
                    poly[n] -= poly[n - step]
    return poly


def act_07(self):
    def part_of(lo, hi, rate=smooth):
        return squish_rate_func(rate, lo, hi)

    # ------------------------------------------------------------ beat 1 (-> 4.6)
    self.headline("One list.\nBoth sides carry it.", hold=1.5, size=72, fade=0.6)
    self.until(4.6)

    # ------------------------------------------------------------ beat 2 (-> 8.6)
    # Coral list: eigenvalues of the third-turn matrix (the motion of the prime 2).
    turn = 2 * math.pi / 3
    matrix = np.array([[math.cos(turn), -math.sin(turn)], [math.sin(turn), math.cos(turn)]])
    coral_list = sorted(np.linalg.eigvals(matrix), key=lambda z: -z.imag)
    # Blue list: from the coefficients a_2 and a_4 of the wave alone.
    a = a07_wave_coefficients(8)
    blue_list = sorted(np.roots([1, -a[2], a[2] ** 2 - a[4]]).astype(complex), key=lambda z: -z.imag)
    total = int(round(sum(coral_list).real))

    unit, cy = 1.8, 0.5

    def plane(z):
        return self.at(unit * z.real, cy + unit * z.imag)

    centre = plane(0j)
    ring = Circle(radius=unit, color=INK, stroke_width=2.5, stroke_opacity=0.8).move_to(centre)
    axes = VGroup(Line(centre + LEFT * 2.4, centre + RIGHT * 2.4),
                  Line(centre + DOWN * 2.1, centre + UP * 2.1))
    axes.set_stroke(GRAY, width=1.5, opacity=0.45)
    seed_disc = Circle(radius=0.34, stroke_width=0, fill_color=GOLD, fill_opacity=1).move_to(centre)
    seed_num = MathTex(str(total), color=BG, font_size=38).move_to(centre)

    points = [Dot(plane(z), radius=0.12, color=CORAL) for z in coral_list]
    arrows = [Arrow(centre, plane(z), buff=0, color=CORAL, stroke_width=6, tip_length=0.24,
                    max_stroke_width_to_length_ratio=10, max_tip_length_to_length_ratio=0.3)
              for z in coral_list]
    halves = [Sector(radius=0.34, angle=PI, start_angle=s, color=GOLD, fill_opacity=1,
                     stroke_width=0, arc_center=centre) for s in (0, PI)]
    blue_rings = VGroup(*[Circle(radius=0.23, color=BLUE, stroke_width=5).move_to(plane(z))
                          for z in blue_list])

    self.caption("Each number was the sum of two hidden numbers.",
                 added=[FadeIn(axes), FadeIn(ring), FadeIn(seed_disc), FadeIn(seed_num)])
    self.wait(0.2)
    self.remove(seed_disc)
    self.add(*halves)
    self.play(FadeOut(seed_num, rate_func=part_of(0, 0.35)),
              *[h.animate.scale(0.35).move_to(p.get_center()).set_fill(CORAL) for h, p in zip(halves, points)],
              *[GrowArrow(w) for w in arrows],
              *[FadeIn(p, rate_func=part_of(0.85, 1)) for p in points], run_time=0.95)
    self.remove(*halves)

    ghost = arrows[1].copy().set_opacity(0.25)
    self.add(ghost)
    self.bring_to_front(points[1], arrows[1])
    end = plane(sum(coral_list))
    end_dot = Dot(end, radius=0.13, color=GOLD)
    end_num = MathTex(str(total), color=GOLD, font_size=44).next_to(end, UL, buff=0.12)
    seed = MathTex(str(total), "=", r"e^{2\pi i/3}", "+", r"e^{-2\pi i/3}", font_size=40, color=INK)
    seed[0].set_color(GOLD)
    seed[2].set_color(CORAL)
    seed[4].set_color(CORAL)
    seed.move_to(self.at(0, -2.2))
    self.play(arrows[1].animate(rate_func=part_of(0, 0.8)).shift(plane(coral_list[0]) - centre),
              FadeIn(seed, rate_func=part_of(0.1, 0.6)),
              FadeIn(end_dot, scale=0.4, rate_func=part_of(0.72, 1)),
              FadeIn(end_num, rate_func=part_of(0.72, 1)),
              Create(blue_rings, lag_ratio=0, rate_func=part_of(0.55, 1)), run_time=1.25)
    self.until(8.6)

    # ------------------------------------------------------------ beat 3 (-> 12.6)
    face_phi, face_theta = 64 * DEGREES, -67 * DEGREES
    heights = [0.0, -0.95, -1.9]

    def upright(mob):
        """Turn a flat mobject so that it faces the camera of the set piece."""
        mob.rotate(face_phi, axis=RIGHT, about_point=ORIGIN)
        mob.rotate(face_theta + 90 * DEGREES, axis=OUT, about_point=ORIGIN)
        return mob

    def ball(colour, pos, layers=22, radius=0.34):
        """A lit ball: nested discs, darker at the rim, bright toward the light."""
        colour = ManimColor(colour)
        rim = interpolate_color(ManimColor(BG), colour, 0.38)
        shine = interpolate_color(colour, ManimColor(INK), 0.55)
        g = VGroup()
        for i in range(layers):
            f = i / (layers - 1)
            tint = (interpolate_color(rim, colour, f / 0.6) if f < 0.6
                    else interpolate_color(colour, shine, (f - 0.6) / 0.4))
            disc = Circle(radius=radius * (1 - 0.88 * f), stroke_width=0, fill_color=tint, fill_opacity=1)
            disc.shift(radius * 0.42 * f * np.array([-0.6, 0.75, 0]))
            g.add(disc)
        upright(g)
        for d in g:
            d.set_shade_in_3d(True)
            d.self_lit = True
            d.z_index_group = g[0]
        return g.shift(pos)

    def tints(colour):
        """Three members of one list: pale, plain, deep."""
        c = ManimColor(colour)
        return [interpolate_color(c, ManimColor(INK), 0.55), c, interpolate_color(c, ManimColor(BG), 0.45)]

    def frame_of(k):
        f = RoundedRectangle(width=4.3, height=3.0, corner_radius=0.3, stroke_color=GOLD,
                             stroke_width=5, stroke_opacity=1 - 0.1 * k)
        f.rotate(90 * DEGREES, axis=RIGHT).move_to(self.at(0, -4.5 + 2.0 * k, -0.95))
        f.set_shade_in_3d(True)
        f.self_lit = True
        return f

    def tile_of(k):
        t = RoundedRectangle(width=4.3, height=1.3, corner_radius=0.2, stroke_color=GRAY,
                             stroke_width=1.2, stroke_opacity=0.35, fill_color="#1c1c1a", fill_opacity=1)
        t.move_to(self.at(0, -4.5 + 2.0 * k, -2.5))
        t.set_shade_in_3d(True)
        t.self_lit = True
        # Sort the tile behind the balls that float above it.
        t.z_index_group = VectorizedPoint(t.get_center() + np.array([-1.6, 0, 0]))
        return t

    y0 = -4.5
    reds = VGroup(*[ball(c, self.at(-1.5, y0, z)) for c, z in zip(tints(CORAL), heights)])
    start_slot = [2, 0, 1]     # the blue list arrives in another order
    blues = VGroup(*[ball(c, self.at(1.5, y0, heights[s])) for c, s in zip(tints(BLUE), start_slot)])
    tile0 = tile_of(0)
    letter = upright(MathTex("p", color=OLIVE, font_size=80)).move_to(self.at(-3.1, y0, -0.95))
    letter_v = upright(MathTex("v", color=OLIVE, font_size=80)).move_to(self.at(-3.1, y0, -0.95))
    note = self.fixed(Text("schematic", font_size=24, color=GRAY).to_corner(UR, buff=0.5))

    circle_scene = [axes, ring, *points, *arrows, ghost, blue_rings, seed, end_dot, end_num]
    self.caption("Now n numbers each side: the same list, in any order.")
    late = part_of(0.25, 0.85)
    self.cam(center=self.at(0, -4.5, -1.3), phi=62, theta=-72, zoom=1.2, run_time=1.5,
             added=[*[FadeOut(m, rate_func=part_of(0, 0.4)) for m in circle_scene],
                    self.deck.animate(rate_func=part_of(0, 0.4)).set_stroke(opacity=0.0),
                    *[FadeIn(m, shift=OUT * 1.3, rate_func=late) for m in (tile0, reds, blues, letter)],
                    FadeIn(note, rate_func=late)])
    self.orbit(0.05)

    def hop(i):
        z0, z1 = heights[start_slot[i]], heights[i]
        side = 0.95 if i == 0 else -0.55     # the long jump passes outside, the others inside

        def step(m, t):
            m.move_to(self.at(1.5 + side * math.sin(math.pi * t), y0, z0 + (z1 - z0) * t))
        return UpdateFromAlphaFunc(blues[i], step, rate_func=smooth)

    self.play(*[hop(i) for i in range(3)], run_time=0.9)
    frame0 = frame_of(0)
    self.play(Create(frame0), run_time=0.6)
    self.until(12.6)

    # ------------------------------------------------------------ beat 4 (-> 16.2)
    pairs = []
    for k in range(1, 7):
        y = -4.5 + 2.0 * k
        skipped = k in (1, 2)
        left = [GRAY] * 3 if skipped else tints(CORAL)
        right = [GRAY] * 3 if skipped else tints(BLUE)
        g = VGroup(tile_of(k))
        for z, cl, cr in zip(heights, left, right):
            g.add(ball(cl, self.at(-1.5, y, z), layers=15), ball(cr, self.at(1.5, y, z), layers=15))
        if not skipped:
            g.add(frame_of(k))
        pairs.append(g)
    self.caption("Almost every means: all except finitely many.")
    self.cam(center=self.at(0, -0.6, -1.7), phi=66, theta=-66, zoom=0.74, run_time=1.5,
             added=[FadeIn(g, rate_func=part_of(0.12 * i, 0.12 * i + 0.4)) for i, g in enumerate(pairs)])
    self.orbit(0.05)
    self.play(Transform(letter, letter_v), run_time=0.5)
    self.until(16.2)

    # ------------------------------------------------------------ beat 5 (-> 19.2)
    template = TexTemplate()
    template.add_to_preamble(r"\AtBeginDocument{\frenchspacing}")
    line1 = MathTex(
        r"\texttt{def }", r"\texttt{Matching}",
        r"\texttt{ (}\rho\texttt{ : Gal(AlgebraicClosure F/F) }{\to}\texttt{* GL (Fin r) (PadicAlgCl }\ell\texttt{))}",
        r"\texttt{ (}\psi\texttt{ : Fam F r)}", r"\texttt{ : Prop :=}",
        tex_template=template, color=INK)
    line2 = MathTex(
        r"\exists", r"\texttt{ b}", r"\texttt{, CompletedLFunctionResults.}",
        r"\texttt{HasFrobeniusEigenvalues }\psi", r"\texttt{ b}", r"\texttt{ }{\land}\texttt{ }",
        r"\forall^{\texttt{f}}\texttt{ v in cofinite}", r"\texttt{, }",
        r"\texttt{Eigenvalues }\iota\texttt{ }\rho\texttt{ v.asIdeal}", r"\texttt{ (b v)}",
        tex_template=template, color=INK)
    factor = 12.6 / line2.width
    line1.scale(factor)
    line2.scale(factor)
    line1.move_to(self.at(0, 0.7)).shift(RIGHT * (self.at(-6.5)[0] - line1.get_left()[0]))
    line2.move_to(self.at(0, -0.1)).shift(RIGHT * (self.at(-6.27)[0] - line2.get_left()[0]))
    code = VGroup(line1, line2)
    label = Text("Challenge.lean, lines 23713 to 23714", font_size=22, color=GRAY).move_to(self.at(0, 2.05))

    def paint(base, *lit):
        """Animation: all code at ``base`` opacity; each (getter, colour) of ``lit`` at 1."""
        def recolour(m):
            m.set_fill(INK, opacity=base)
            m[0][1].set_fill(GOLD, opacity=base)
            for get, colour in lit:
                get(m).set_fill(colour, opacity=1.0)
            return m
        return ApplyFunction(recolour, code)

    code.set_fill(INK, opacity=0.45)
    matching = (lambda m: m[0][1], GOLD)
    b_glyphs = [(lambda m: m[1][1], GOLD), (lambda m: m[1][4], GOLD), (lambda m: m[1][9][1], GOLD)]

    corridor = [tile0, reds, blues, frame0, letter, note, *pairs]
    self.caption("The library gives this meeting a name: Matching.")
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.2,
             added=[*[FadeOut(m, rate_func=part_of(0, 0.45)) for m in corridor],
                    FadeIn(code, rate_func=part_of(0.2, 0.7)), FadeIn(label, rate_func=part_of(0.2, 0.7)),
                    self.deck.animate(rate_func=part_of(0.5, 1)).set_stroke(opacity=0.35)])
    self.play(paint(0.45, matching), run_time=0.4)
    self.until(19.2)

    # ------------------------------------------------------------ beat 6 (-> 21.2)
    self.caption("There is one list, called b.",
                 added=[paint(0.3, (lambda m: m[1][0], GOLD), b_glyphs[0]),
                        self.deck.animate.set_stroke(opacity=0.0)])
    self.zoom_to(VGroup(line2[0], line2[1]), zoom=2.8, run_time=0.9)
    self.until(21.2)

    # ------------------------------------------------------------ beat 7 (-> 23.2)
    self.caption("The wave has this list.", added=[paint(0.3, (lambda m: m[1][3], BLUE), b_glyphs[1])])
    self.zoom_to(VGroup(line2[3], line2[4]), zoom=2.6, run_time=0.9)
    self.until(23.2)

    # ------------------------------------------------------------ beat 8 (-> 25.8)
    self.caption("At almost every v, the Galois side has it too.",
                 added=[paint(0.3, (lambda m: m[1][6], CORAL), (lambda m: m[1][8], CORAL),
                              (lambda m: m[1][9], INK), b_glyphs[2])])
    self.zoom_to(VGroup(*line2[6:10]), zoom=2.1, run_time=0.9)
    self.until(25.8)

    # ------------------------------------------------------------ beat 9 (-> 28.0)
    # In part 2 of line 1 the glyphs are "(", rho, ...; in part 3 "(", psi, ...
    rho_at = len("Eigenvalues") + 1
    self.caption("One list, two owners.", added=[paint(
        0.45, matching, (lambda m: m[0][2][1], CORAL), (lambda m: m[0][3][1], BLUE),
        (lambda m: m[1][3][-1], BLUE), (lambda m: m[1][8][rho_at], CORAL), *b_glyphs)])
    self.pull_back(run_time=0.8, added=[self.deck.animate.set_stroke(opacity=0.35)])
    three = [line2[1], line2[4], line2[9][1]]     # part 9 is "(", b, v, ")"
    # One group, one animation: each b has the same halo, the same ring and the same swell.
    pulse = VGroup()
    for g in three:
        halo = VGroup(*[Circle(radius=r, stroke_width=0, fill_color=GOLD, fill_opacity=0)
                        for r in (0.14, 0.20, 0.26)])
        rim = Circle(radius=0.26, stroke_color=GOLD, stroke_width=3, stroke_opacity=0)
        VGroup(halo, rim).move_to(g.get_center())
        pulse.add(VGroup(halo, rim, g.copy()))

    def swell(group):
        for halo, rim, letter_b in group:
            halo.set_fill(opacity=0.05)
            rim.set_stroke(opacity=0.9)
            letter_b.scale(1.45)
        return group

    foot = [np.array([g.get_center()[0], line2.get_bottom()[1] - 0.16, 0]) for g in three]
    links = VGroup(*[ArcBetweenPoints(p, q, angle=0.5, color=GOLD, stroke_width=3)
                     for p, q in zip(foot, foot[1:])])
    for g in three:
        g.set_fill(opacity=0)
    self.add(pulse, code)     # the halos lie behind the code
    # The links come in whole, so no b gets its mark before another.
    self.play(ApplyFunction(swell, pulse, rate_func=there_and_back_with_pause),
              FadeIn(links), run_time=0.5)
    self.remove(pulse)
    for g in three:
        g.set_fill(opacity=1)
    self.until(28.0)

    # ------------------------------------------------------------ beat 10 (-> 31.6)
    rows = [2.0, 0.7, -0.6]

    def token(x, y, colour, tex=None):
        rim = interpolate_color(ManimColor(BG), ManimColor(colour), 0.45)
        t = VGroup(Circle(radius=0.4, stroke_color=rim, stroke_width=5, fill_color=colour, fill_opacity=1))
        if tex:
            t.add(MathTex(tex, color=BG, font_size=40))
        return t.move_to(self.at(x, y))

    left = [token(-4.0, y, CORAL, r"\rho" if i == 0 else None) for i, y in enumerate(rows)]
    right = [token(4.0, y, BLUE, r"\pi" if i == 0 else None) for i, y in enumerate(rows)]
    note1 = Text("schematic, excerpt of AdicReciprocity", font_size=24, color=GRAY).move_to(self.at(0, 3.0))

    def send(x0, x1, y, seconds):
        """A gold thread that travels from x0 to x1 with a bright head and leaves an arrow tip."""
        way = 1 if x1 > x0 else -1
        p, q = self.at(x0 + 0.5 * way, y), self.at(x1 - 0.6 * way, y)
        thread = Line(p, q, color=GOLD, stroke_width=5)
        halo = glow(thread, GOLD, widths=((12, 0.2), (22, 0.08)))
        tip = Triangle(color=GOLD, fill_opacity=1, stroke_width=0).scale(0.17)
        tip.rotate(-way * 90 * DEGREES).move_to(p)
        self.play(Create(halo, lag_ratio=0), Create(thread), tip.animate.move_to(q), run_time=seconds)

    self.caption("The library states: every algebraic wave of this kind has a Galois partner.",
                 added=[FadeOut(code), FadeOut(label), FadeOut(links)])
    self.play(LaggedStart(*[FadeIn(t, scale=0.7) for t in right + left], lag_ratio=0.08),
              FadeIn(note1), run_time=0.5)
    send(4.0, -4.0, rows[0], 1.5)
    self.until(31.6)

    # ------------------------------------------------------------ beat 11 (-> 34.8)
    words = Text("schematic: every number field, every n, every prime", font_size=24, color=GRAY)
    ell = MathTex(r"\ell", color=GRAY, font_size=34)
    ell.next_to(words, RIGHT, buff=0.12).shift(UP * 0.02)
    note2 = VGroup(words, ell).move_to(self.at(0, 3.0))
    self.caption("And every geometric semisimple representation has a wave. Each determines the other.",
                 added=[FadeOut(note1, rate_func=part_of(0, 0.5)), FadeIn(note2, rate_func=part_of(0.5, 1))])
    send(-4.0, 4.0, rows[1], 1.2)
    p, q = self.at(-3.5, rows[2]), self.at(3.5, rows[2])
    mid = (p + q) / 2
    third = VGroup(Line(p, mid), Line(q, mid)).set_stroke(GOLD, width=5)
    third_halo = glow(third, GOLD, widths=((12, 0.2), (22, 0.08)))
    self.play(Create(third, lag_ratio=0), FadeIn(third_halo), run_time=0.4)
    self.until(34.75)


# ----------------------------------------------------------------------
# Act 8: What We Know Tonight (20 s)
# ----------------------------------------------------------------------
a08_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19]


class a08_Depth:
    """Stand-in for a face in the depth sort: only its centre is used."""

    def __init__(self, point):
        self.point = np.array(point, dtype=float)

    def get_center(self):
        return self.point


def act_08(self):
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    back = np.array(ManimColor(BG).to_rgb(), dtype=float)

    def rgb_of(c):
        return np.array(ManimColor(c).to_rgb(), dtype=float)

    # ---------------------------------------------------------- the numbers
    # Coral side: brute-force root count of x^3 - x - 1 modulo p, minus one.
    coral_values = [sum((x**3 - x - 1) % p == 0 for x in range(p)) - 1 for p in a08_PRIMES]

    # Blue side: exact integer coefficients of q prod (1-q^m)(1-q^(23m)).
    top = max(a08_PRIMES)
    coeff = [0] * (top + 1)
    coeff[1] = 1
    for m in range(1, top + 1):
        for step in (m, 23 * m):
            for k in range(top, step - 1, -1):
                coeff[k] -= coeff[k - step]
    blue_values = [coeff[p] for p in a08_PRIMES]

    ms = np.arange(1, 61)

    def wave(q):
        return q * np.prod((1 - q**ms) * (1 - q ** (23 * ms)))

    # ---------------------------------------------------------- the lands
    lum = ValueTracker(0.0)    # 0: background colour, 1: full light
    turn = ValueTracker(0.0)   # angle of the prism about its own normal
    self.add(lum, turn)

    def deck_of(cx, dark, bright):
        discs = VGroup()
        layers = [(2.8, -0.62, 0.0), (2.8, -0.56, 0.0), (2.8, -0.50, 0.15), (2.8, -0.44, 0.15),
                  (2.8, -0.40, 0.75), (2.72, -0.40, 0.35), (2.2, -0.40, 0.55),
                  (1.6, -0.40, 0.75), (1.0, -0.40, 1.0)]
        for i, (radius, z, t) in enumerate(layers):
            c = (1 - t) * rgb_of(dark) + t * rgb_of(bright)
            d = VMobject(shade_in_3d=True)
            d.set_points_as_corners([self.at(cx + radius * math.cos(a), radius * math.sin(a), z)
                                     for a in np.linspace(0, TAU, 73)])
            d.set_fill(ManimColor(tuple(c)), opacity=1).set_stroke(width=0, opacity=0)
            d.self_lit = True
            d.z_index_group = a08_Depth(self.S + OUT * (-60 + 0.1 * i))  # always under the solids
            discs.add(d)
        return discs

    r_max = 0.8
    blue_x = 4.0   # keeps the crest of the wave inside the frame in the top-down pose

    def wave_point(u, t):
        r = max(0.001, r_max * u**0.8)
        h = wave(r * complex(math.cos(t), math.sin(t))).real
        s = 2.4 * r / r_max
        return self.at(blue_x + s * math.cos(t), s * math.sin(t), 0.9 + 0.75 * h)

    sea = VGroup(*[
        lit_surface(wave_point, (0.0, 1.0), (k * TAU / 12, (k + 1) * TAU / 12),
                    colors=(BLUE,), resolution=(14, 6))
        for k in range(12)])
    coral_deck = deck_of(-4.4, "#2a1a14", "#4a2a1e")
    blue_deck = deck_of(blue_x,"#121a24", "#1d2c3e")
    ground = VGroup(coral_deck, blue_deck, sea)
    faces = [f for f in ground.family_members_with_points()]
    base = [(f.fill_rgbas.copy(), f.stroke_rgbas.copy()) for f in faces]
    shown = [None]

    def light_ground(_m):
        k = lum.get_value()
        if shown[0] == k:
            return
        shown[0] = k
        for f, (fill, stroke) in zip(faces, base):
            f.fill_rgbas[:, :3] = fill[:, :3] * k + back * (1 - k)
            f.stroke_rgbas[:, :3] = stroke[:, :3] * k + back * (1 - k)

    ground.add_updater(light_ground, call_updater=True)

    # The prism: it turns about its own normal, and the light stays where it is.
    centre = self.at(-4.4, 0, 1.3)
    lean = rotation_matrix(40 * DEGREES, RIGHT)
    half = 0.18
    flat = [1.9 * np.array([math.cos(a), math.sin(a), 0.0])
            for a in (PI / 2, 7 * PI / 6, 11 * PI / 6)]
    up = np.array([0.0, 0.0, half])
    slabs = [([v - up for v in flat], -OUT, "#8f4630")]
    for i in range(3):
        a, b = flat[i], flat[(i + 1) % 3]
        slabs.append(([a - up, b - up, b + up, a + up], normalize(a + b), "#8f4630"))
    slabs.append(([v + up for v in flat], OUT, CORAL))
    rows, cols, rad = 10, 15, 0.27

    def on_ball(i, j):
        th, ph = PI * i / rows, TAU * j / cols
        return np.array([math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)])

    quads = [[on_ball(i, j), on_ball(i + 1, j), on_ball(i + 1, j + 1), on_ball(i, j + 1)]
             for i in range(rows) for j in range(cols)]

    prism = VGroup()
    for _ in range(len(slabs) + 3 * len(quads)):
        f = VMobject(shade_in_3d=True)
        f.self_lit = True
        f.z_index_group = a08_Depth(centre)
        prism.add(f)
    members = list(prism)

    def paint(f, color, normal, k, edge=None, shine=0.0):
        lit = max(0.0, float(np.dot(normal, light)))
        c = np.clip(rgb_of(color) * (0.55 + 0.6 * lit) + shine * lit**14, 0, 1)
        c = ManimColor(tuple(c * k + back * (1 - k)))
        f.set_fill(c, opacity=1)
        if edge is None:
            f.set_stroke(c, width=0.7, opacity=1)
        else:
            f.set_stroke(ManimColor(tuple(rgb_of(edge) * k + back * (1 - k))), width=3, opacity=1)

    def pose(_m):
        k = lum.get_value()
        spin = lean @ rotation_matrix(turn.get_value(), OUT)
        view = self.camera.get_rotation_matrix()[2]
        for f, (corners, normal, color) in zip(members, slabs):
            pts = [centre + spin @ c for c in corners]
            f.set_points_as_corners(pts + [pts[0]])
            n = spin @ normal
            paint(f, color, n, k, edge="#f3b79f" if color == CORAL else None, shine=0.1)
            f.z_index_group.point = centre + 0.1 * n
        at = len(slabs)
        for v in flat:
            c = centre + spin @ v
            for quad in quads:
                f = members[at]
                at += 1
                pts = [c + rad * p for p in quad]
                f.set_points_as_corners(pts + [pts[0]])
                n = normalize(sum(quad))
                paint(f, CORAL, n, k, shine=0.25)
                f.z_index_group.point = centre + 1.0 * view + 0.3 * (c + rad * n - centre)

    prism.add_updater(pose, call_updater=True)

    # The file of matched values, upright, receding between the lands.
    digits = []
    for i, (c_val, b_val) in enumerate(zip(coral_values, blue_values)):
        d = MathTex(str(c_val), font_size=50, color=GOLD if c_val == b_val else GRAY)
        d.set_stroke(GOLD if c_val == b_val else GRAY, width=1.0)
        d.rotate(PI / 2, axis=RIGHT)
        d.move_to(self.at(0, -3.2 + 1.1 * i, 0.1))
        d.set_opacity(1 - 0.9 * i / 7)
        digits.append(d)

    note = Text("schematic", font_size=26, color=GRAY)
    note.to_corner(UR, buff=0.45)

    # ---------------------------------------------------------- beat 1 (2.4 s)
    words = VGroup(*[Text(t, font_size=66, color=INK, weight=BOLD)
                     for t in ("Stated is not the same", "as settled.")])
    words.arrange(DOWN, buff=0.4)
    self.fixed(words)
    self.play(FadeIn(words), run_time=0.6)
    self.wait(1.4)
    self.play(FadeOut(words), run_time=0.4)
    self.until(4.4)

    # ---------------------------------------------------------- beat 2 (4.4 s)
    # The floor outline is sorted under the solids while they stand on it.
    self.deck.z_index_group = a08_Depth(self.S + OUT * -80)
    self.deck.self_lit = True
    self.deck.set_shade_in_3d(True)
    self.add(ground, prism)
    self.fixed(note)
    self.caption("An equation and a wave: the same numbers at almost every prime.",
                 added=[lum.animate.set_value(1.0), FadeIn(note)])
    arrive = [FadeIn(d, rate_func=squish_rate_func(smooth, 0.36 + 0.055 * i, 0.61 + 0.055 * i))
              for i, d in enumerate(digits)]
    self.cam(center=self.S, phi=66, theta=-84, zoom=0.85, run_time=2.2, added=arrive)
    self.orbit(0.04)
    self.play(turn.animate.set_value(TAU / 3), run_time=1.8)
    self.until(8.8)

    # ---------------------------------------------------------- beat 3 (2.8 s)
    self.caption("January 1967: Langlands writes the idea to Weil.")
    self.until(11.6)

    # ---------------------------------------------------------- beat 4 (1.2 s)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.2,
             added=[lum.animate.set_value(0.24), FadeOut(note),
                    *self._caption_out(), *[FadeOut(d) for d in digits]])
    self.until(12.8)

    # ---------------------------------------------------------- beat 5 (6.0 s)
    lines = VGroup(*[Text(t, font_size=48, color=INK) for t in (
        "Anonymous Lean library.",
        "Checks in progress on 29 December 2026.",
        "This film proves nothing.")])
    if lines.width > 11.3:
        lines.scale(11.3 / lines.width)
    for line, y in zip(lines, (1.0, 0.0, -1.0)):
        line.move_to([0, y, 0])
    # The lands stay at 0.24 and the plate at 0.5, so the prism is seen at 0.12 behind it.
    slab = Rectangle(width=12, height=4, stroke_color=GRAY, stroke_width=1, stroke_opacity=0.6,
                     fill_color=BG, fill_opacity=0.5)
    plate = self.fixed(VGroup(slab, lines))
    self.play(FadeIn(plate), run_time=0.7)
    self.play(turn.animate.set_value(2 * TAU / 3), run_time=4.0)
    self.until(18.8)


class ReciprocityTwoWorldsStory(MythosKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06, 7: act_07, 8: act_08}
