"""ErrorsThatCancelStory: a Mythos film in 12 acts, 472 s.

Prompt: Make a large, visually stunning 3D film about one idea of a new OpenAI mathematics preprint. The pap

Written act by act by the Mythos chain (mythos.acts) and joined here.
Render one act alone with the environment variable M2M_ACT, e.g. M2M_ACT=3.
"""

from manim import *
from manim.utils.exceptions import EndSceneEarlyException
from manim.utils.rate_functions import squish_rate_func
import os
import numpy as np

# >>> PLAN
PLAN = {'scene_name': 'ErrorsThatCancelStory', 'palette': {'background': '#0c0c0b', 'text': '#faf9f5', 'coral': '#d97757', 'blue': '#6a9bcc', 'olive': '#788c5d', 'gold': '#d4a27f', 'gray': '#b0aea5'}, 'acts': [{'n': 1, 'title': 'Why a line?', 'seconds': 32.0}, {'n': 2, 'title': 'Every prime makes one small error', 'seconds': 42.0}, {'n': 3, 'title': 'Each error is an angle', 'seconds': 40.0}, {'n': 4, 'title': 'All the errors build one landscape', 'seconds': 38.0}, {'n': 5, 'title': 'Add the errors in a sliding window', 'seconds': 43.0}, {'n': 6, 'title': 'A stray pit would make the sum grow', 'seconds': 34.0}, {'n': 7, 'title': 'Counting points is counting crossings', 'seconds': 41.0}, {'n': 8, 'title': 'Over the rationals, the square is missing', 'seconds': 43.0}, {'n': 9, 'title': 'One bound, used twice', 'seconds': 45.0}, {'n': 10, 'title': 'The line is the cancellation', 'seconds': 32.0}, {'n': 11, 'title': 'One angle opens a whole tower', 'seconds': 40.0}, {'n': 12, 'title': 'What the paper states', 'seconds': 42.0}]}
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
import random


# ----------------------------------------------------------------------
# Act 1: Why a line? (32 s)
# ----------------------------------------------------------------------
def act_01(self):
    SLATE = ["#07090c", "#1a222b", "#3f4d5a", "#93a1ad"]
    rng = random.Random(1)
    back = np.array(ManimColor(BG).to_rgb(), dtype=float)

    # ------------------------------------------------ the computed landscape of 37a1
    coeffs = [1, -2, -3, 2, -2, 6, -1, 0, 6, 4, -5, -6, -2, 2, 6, -4, 0, -12, 0, -4,
              3, 10, 2, 0, -1, 4, -9, -2, 6, -12, -4, 8, 15, 0, 2, 12, -1, 0, 6, 0]
    n = np.arange(1, 41)
    b = np.array(coeffs) / np.sqrt(n)
    w = np.linspace(0, 3.2, 801)
    xx = np.outer(np.exp(w), n) / np.sqrt(37)
    th = (b * 2 * np.sqrt(xx) * np.exp(-2 * np.pi * xx)).sum(axis=1)
    q = np.ones(801)
    q[1:-1:2] = 4
    q[2:-1:2] = 2
    g = th * q * (w[1] - w[0]) / 3
    seen = {}

    def height(r, t):
        key = (round(r, 7), round(t, 7))
        if key not in seen:
            u = r - 0.5 + 1j * t
            lam = ((np.exp(u * w) - np.exp((1 - u) * w)) * g).sum()
            seen[key] = float(np.log1p(4 * abs(lam) * np.exp(np.pi * abs(t) / 2)))
        return seen[key]

    def ground(r, t, lift=0.0, dx=0.0):
        return self.at(4.2 * (r - 1) + dx, 1.5 * (t - 7.7), 1.05 * height(r, t) - 3.0 + lift)

    def cells(knots, counts):
        """Grid lines exactly on the knots, and dense near them."""
        out = [knots[0]]
        for a, c, m in zip(knots, knots[1:], counts):
            for i in range(1, m + 1):
                s = i / m
                out.append(a + (c - a) * (s - 0.9 * math.sin(TAU * s) / TAU))
        return out

    zeros = [5.0032, 6.8704, 8.0144, 9.9332, 10.7752]
    r_grid = cells([0, 1, 1.55, 2], [13, 10, 5])
    t_grid = cells([-1.6, 0, 2.5, 4.0] + zeros + [11.4], [11, 16, 7] + [12] * 5 + [8])
    r_cut, t_cut = 23, 34     # the grid lines Re s = 1.55 and t = 4

    everything = lit_surface(
        lambda u, v: ground(r_grid[int(round(u))], t_grid[int(round(v))]),
        (0, len(r_grid) - 1), (0, len(t_grid) - 1), colors=SLATE,
        resolution=(len(r_grid) - 1, len(t_grid) - 1))

    # Smooth light: a colour at each grid point, and in each face a linear gradient
    # that follows it on the screen (one flat colour for each face shows blocks).
    pts = np.array([[ground(r, t) for t in t_grid] for r in r_grid])
    normal = np.cross(np.gradient(pts, axis=0), np.gradient(pts, axis=1))
    normal /= np.maximum(np.linalg.norm(normal, axis=2, keepdims=True), 1e-9)
    lit = np.abs(normal @ (LIGHT_DIR / np.linalg.norm(LIGHT_DIR)))[..., None]
    level = (pts[..., 2] - pts[..., 2].min()) / np.ptp(pts[..., 2])
    stops = np.array([ManimColor(c).to_rgb() for c in SLATE], dtype=float)
    ramp = np.stack([np.interp(level, np.linspace(0, 1, len(SLATE)), stops[:, c])
                     for c in range(3)], axis=2)
    tint = np.clip(1.2 * ramp * (0.5 + 0.5 * lit) + 0.22 * lit ** 12, 0, 1)

    def per_face(a):
        """Mean, change along u and change along v of a grid quantity, for each face."""
        p00, p10, p01, p11 = a[:-1, :-1], a[1:, :-1], a[:-1, 1:], a[1:, 1:]
        return [x.reshape(-1, 3) for x in ((p00 + p10 + p01 + p11) / 4,
                                           (p10 + p11 - p00 - p01) / 2,
                                           (p01 + p11 - p00 - p10) / 2)]

    mid, edge_u, edge_v = per_face(pts)
    tone, tone_u, tone_v = per_face(tint)
    gu, gv = tone_u.mean(axis=1), tone_v.mean(axis=1)
    reach = 0.5 * (np.sign(gu)[:, None] * tone_u + np.sign(gv)[:, None] * tone_v)
    aim_now = {"key": None, "ends": None}

    def aim():
        """End points of all face gradients for the camera of this frame."""
        cam = self.camera
        key = (self.renderer.time, cam.get_phi(), cam.get_theta(), cam.get_zoom(),
               *np.ravel(cam.frame_center))
        if key != aim_now["key"]:
            s1 = (cam.project_points(mid + edge_u / 2) - cam.project_points(mid - edge_u / 2))
            s2 = (cam.project_points(mid + edge_v / 2) - cam.project_points(mid - edge_v / 2))
            det = s1[:, 0] * s2[:, 1] - s1[:, 1] * s2[:, 0]
            det = np.where(np.abs(det) < 1e-7, 1e-7, det)
            qx = (s2[:, 1] * gu - s1[:, 1] * gv) / det
            qy = (s1[:, 0] * gv - s2[:, 0] * gu) / det
            size = 0.5 * (np.abs(gu) + np.abs(gv)) / np.maximum(qx ** 2 + qy ** 2, 1e-12)
            du = (s2[:, 1] * qx - s2[:, 0] * qy) * size / det
            dv = (s1[:, 0] * qy - s1[:, 1] * qx) * size / det
            wild = np.maximum(np.abs(du), np.abs(dv)) > 6
            du = np.where(wild, 0.5 * np.sign(gu), du)[:, None]
            dv = np.where(wild, 0.5 * np.sign(gv), dv)[:, None]
            off = edge_u * du + edge_v * dv
            aim_now["ends"] = np.stack([mid - off, mid + off], axis=1)
            aim_now["key"] = key
        return aim_now["ends"]

    for k, face in enumerate(list(everything)):
        if np.abs(reach[k]).max() < 0.004:
            rows = [[*tone[k], 1.0]]
        else:
            rows = [[*np.clip(tone[k] - reach[k], 0, 1), 1.0],
                    [*np.clip(tone[k] + reach[k], 0, 1), 1.0]]
            face.get_gradient_start_and_end_points = lambda k=k: aim()[k]
        face.fill_rgbas = np.array(rows, dtype=float)
        face.stroke_rgbas = np.array(rows, dtype=float)

    terrain, near, strip = VGroup(), VGroup(), VGroup()
    for k, face in enumerate(list(everything)):
        i, j = divmod(k, len(t_grid) - 1)
        if j < t_cut:
            if i < r_cut:
                near.add(face)
        elif i < r_cut:
            terrain.add(face)
        else:
            strip.add(face)    # terrain + strip = the complete symmetric landscape

    base = {id(f): (f.fill_rgbas.copy(), f.stroke_rgbas.copy())
            for part in (terrain, near, strip) for f in part}

    def light(mob, k0, k1, a=0.0, c=1.0):
        """Bring the light on ``mob`` from k0 to k1 (opaque: no see-through faces)."""
        def step(m, alpha):
            k = k0 + (k1 - k0) * alpha
            for f in m:
                fill, stroke = base[id(f)]
                f.fill_rgbas[:, :3] = back * (1 - k) + fill[:, :3] * k
                f.stroke_rgbas[:, :3] = back * (1 - k) + stroke[:, :3] * k
        return UpdateFromAlphaFunc(mob, step, rate_func=squish_rate_func(smooth, a, c))

    def ghost(mob, k0, k1, a=0.0, c=1.0):
        """Fade by fill; the strokes follow late, so that no wire grid shows."""
        def step(m, alpha):
            k = k0 + (k1 - k0) * alpha
            for f in m:
                f.fill_rgbas[:, 3] = k
                f.stroke_rgbas[:, 3] = k ** 6
        return UpdateFromAlphaFunc(mob, step, rate_func=squish_rate_func(smooth, a, c))

    def on_top(tube):
        """Marks are drawn over the terrain: the relief must not cut them."""
        for f in tube.core:
            f.set_shade_in_3d(False)
        return tube

    def ring(t0):
        def rim(a):
            return ground(1 + 0.12 * math.cos(a), t0 + 0.16 * math.sin(a), 0.16, 0.06)
        return on_top(glow_tube(rim, (0, TAU), color=INK, radius=0.03, samples=28, sides=4,
                                halo=False))

    ring0 = ring(0.0)
    rings = [ring(t0) for t0 in zeros]

    # ------------------------------------------------ the world behind it
    def behind(mob):
        for x in mob.get_family():
            x.set_shade_in_3d(True)
            x.self_lit = True
        self.camera.add_fixed_orientation_mobjects(mob)
        return mob

    stars = VGroup()
    view_a = np.array([math.sin(1.0), -0.25, math.cos(1.0)])
    view_b = np.array([0.0, -math.sin(0.42), math.cos(0.42)])
    while len(stars) < 190:
        p = np.array([rng.uniform(-20, 11), rng.uniform(-17, 16), rng.uniform(-14, -4)])
        if p @ view_a > -6 or p @ view_b > -4 or np.linalg.norm(p) < 7:
            continue
        stars.add(Dot(self.at(*p), radius=rng.choice([0.010, 0.014, 0.018, 0.026]), color=INK,
                      fill_opacity=rng.uniform(0.15, 0.6)))
    for _ in range(70):        # a deep layer that only the view from above meets
        stars.add(Dot(self.at(rng.uniform(-3, 13), rng.uniform(-8, 8), rng.uniform(-14, -11)),
                      radius=rng.choice([0.010, 0.014, 0.018, 0.026]), color=INK,
                      fill_opacity=rng.uniform(0.15, 0.6)))
    behind(stars)
    haze = VGroup()
    for p, size in (((-9, 4, -7), 7.5), ((-8, -9, -8), 6.5), ((1, 5, -11), 8.0)):
        for k in range(14):
            haze.add(Circle(radius=size * (k + 1) / 14, stroke_width=0, fill_color="#3f4d5a",
                            fill_opacity=0.016).move_to(self.at(*p) + IN * 0.01 * k))
    behind(haze)

    # ------------------------------------------------ text that rides on a camera move
    def cap(text, a=0.0, c=0.2):
        old = self._caption_out()
        for x in old:
            x.set_rate_func(squish_rate_func(smooth, a, (a + c) / 2))
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        if words.width > 13.0:
            words.scale_to_fit_width(13.0)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        new = self.fixed(VGroup(plate, words).to_edge(DOWN, buff=0.35))
        self._cap = new
        return old + [FadeIn(new, rate_func=squish_rate_func(smooth, (a + c) / 2, c))]

    tag = Text("computed for this film", font_size=21, color=GRAY)
    tag.to_corner(UR, buff=0.28)
    tag = VGroup(Rectangle(width=tag.width + 0.3, height=tag.height + 0.25, stroke_width=0,
                           fill_color=BG, fill_opacity=0.75).move_to(tag), tag)
    self.fixed(tag)

    # ================================================= beat 1: over the near canyon
    night = Rectangle(width=16, height=10, stroke_width=0, fill_color=BG, fill_opacity=1.0)
    self.add_fixed_in_frame_mobjects(night)
    self.deck.set_stroke(opacity=0)
    self.add(haze, stars, near, terrain)
    self.cam(center=self.at(-0.6, -7.8, -1.9), phi=60, theta=-24, zoom=1.0, run_time=0.1)
    self.play(FadeOut(night), FadeIn(tag),
              *cap("This landscape was computed from one short equation.", 0.0, 1.0), run_time=0.8)
    self.cam(center=self.at(-0.8, -3.0, -0.9), phi=57, theta=-16, zoom=0.95, run_time=4.0,
             added=[FadeIn(ring0, scale=1.6, rate_func=squish_rate_func(smooth, 0.0, 0.25))])
    self.until(7.0)

    # ================================================= beat 2: five pits
    # Pose computed so that all five tips (z = -3) end above the caption plate, also at the
    # end of the drift, and the far corner of the terrain stays clear of the tag.
    self.cam(center=self.at(-1.2, 0.35, -0.25), phi=54, theta=-8, zoom=0.80, run_time=4.7,
             added=cap("The ground falls into deep pits. Each pit is a zero.", 0.0, 0.15)
             + [FadeIn(r, scale=1.6, rate_func=squish_rate_func(smooth, 0.42 + 0.1 * i, 0.58 + 0.1 * i))
                for i, r in enumerate(rings)])
    self.until(12.0)

    # ================================================= beat 3: drift
    # The drift already turns toward the climb of beat 4.
    self.orbit(-0.02)
    self.play(*cap("Height is on a log scale. In a pit it is exactly zero.", 0.0, 1.0), run_time=0.6)
    self.until(15.5)

    # ================================================= beat 4: bank and climb
    self.cam(center=self.at(0, -0.8, 0), phi=16, theta=-90, zoom=0.54, run_time=4.4,
             added=cap("From above, every pit in view stands in one row.", 0.35, 0.6)
             + [ghost(strip, 0.0, 1.0, 0.1, 0.5), ghost(near, 1.0, 0.0, 0.0, 0.35),
                FadeOut(ring0, rate_func=squish_rate_func(smooth, 0.0, 0.25))])
    self.remove(near)
    self.until(20.5)

    # ================================================= beat 5: the line
    gold = on_top(glow_tube(lambda y: self.at(0, y, 1.6), (-5.5, 5.5), color=GOLD, radius=0.03,
                            samples=44, sides=4))
    formula = MathTex(r"\Re s", "=", "1", color=GOLD, font_size=56)
    formula.move_to([4.45, -2.2, 0])
    self.fixed(formula)
    burn = [Create(line, rate_func=linear) for line in gold.halo]
    self.play(LaggedStart(*[FadeIn(f) for f in gold.core], lag_ratio=0.3, rate_func=linear), *burn,
              *cap("One straight line. Every pit in view has position one.", 0.0, 0.35),
              run_time=1.6)
    self.play(FadeIn(formula, shift=0.2 * LEFT), run_time=0.5)
    self.until(23.8)

    # ================================================= beat 6: the question
    self.play(*self._caption_out(), FadeOut(tag), FadeOut(formula), run_time=0.3)
    words = Text("Why a line?", font_size=96, color=INK, weight=BOLD)
    edge = words.copy().set_color(BG).set_stroke(BG, width=26, opacity=0.9)
    question = self.fixed(VGroup(edge, words))
    ring_group = VGroup(*rings)
    self.play(FadeIn(question), light(terrain, 1.0, 0.3), light(strip, 1.0, 0.3),
              dim(ring_group, 0.3), run_time=0.5)
    self.wait(1.8)
    self.play(FadeOut(question), run_time=0.6)
    self.until(27.0)

    # ================================================= beat 7: keep one pit
    kept = rings[1]
    spot = kept.get_center()
    point = VGroup(*[Circle(radius=0.10 + 0.42 * (k / 12) ** 1.5, stroke_width=0, fill_color=INK,
                            fill_opacity=0.035) for k in range(12, 0, -1)],
                   Dot(radius=0.10, color=INK))
    point.move_to(spot)
    self.camera.add_fixed_orientation_mobjects(point)
    others = VGroup(*[r for r in rings if r is not kept])
    self.cam(center=spot, phi=10, theta=-90, zoom=2.2, run_time=1.8,
             added=cap("Keep one pit. It becomes one point of light.", 0.0, 0.35)
             + [dim(kept, 1.0), FadeOut(others), FadeOut(gold),
                light(terrain, 0.3, 0.5), light(strip, 0.3, 0.5)])
    self.play(kept.animate.scale(0.08), FadeIn(point, scale=0.4), run_time=0.4)
    self.remove(kept)
    self.until(29.2)

    # ================================================= beat 8: back to the station
    self.pull_back(run_time=1.3,
                   added=cap("Where does it come from? From a curve.", 0.0, 0.4)
                   + [point.animate.move_to(self.S),
                      light(terrain, 0.5, 0.0, 0.0, 0.6), light(strip, 0.5, 0.0, 0.0, 0.6),
                      ghost(terrain, 1.0, 0.0, 0.4, 1.0), ghost(strip, 1.0, 0.0, 0.4, 1.0),
                      FadeOut(haze)])
    self.remove(terrain, strip)
    self.until(30.75)


# ----------------------------------------------------------------------
# Act 2: Every prime makes one small error (42 s)
# ----------------------------------------------------------------------
def act_02(self):
    rng = random.Random(2)
    at = self.at
    clip01 = lambda t: np.clip(t, 0.0, 1.0)
    ease = lambda t: clip01(t) ** 2 * (3 - 2 * clip01(t))
    rgb_of = lambda c: np.array(ManimColor(c).to_rgb(), dtype=float)
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    # ------------------------------------------------ the mathematics (37a1)
    def solutions(p):
        """Pairs (x, y) in 0..p-1 with y^2 + y = x^3 - x mod p."""
        x, y = np.meshgrid(np.arange(p), np.arange(p), indexing="ij")
        hit = (y * y + y - x ** 3 + x) % p == 0
        return [(int(a), int(b)) for a, b in zip(*np.nonzero(hit))]

    def count(p):
        return len(solutions(p)) + 1  # plus the point at infinity

    def ap(p):
        return p + 1 - count(p)

    primes = [p for p in range(2, 32) if all(p % q for q in range(2, p))]

    # ------------------------------------------------ small tools
    def cap(text, T):
        """Caption change as animations inside a play of length T."""
        out = self._caption_out()
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        if words.width > 13.0:
            words.scale_to_fit_width(13.0)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3,
                          stroke_width=0, fill_color=BG, fill_opacity=0.8)
        group = VGroup(plate, words).to_edge(DOWN, buff=0.35)
        self.fixed(group)
        self._cap = group
        a, b = min(0.45, 0.25 / T), min(1.0, 0.55 / T)
        for anim in out:
            anim.set_rate_func(squish_rate_func(smooth, 0.0, a))
        return out + [FadeIn(group, rate_func=squish_rate_func(smooth, a if out else 0.0, b))]

    # Halo discs: each opacity is chosen so that the stack follows one smooth fall-off.
    halo_k = np.linspace(3.1, 1.04, 15)
    halo_t = 0.62 * ((3.25 - halo_k) / 2.21) ** 2.4
    halo_o = 1 - (1 - halo_t) / (1 - np.concatenate([[0.0], halo_t[:-1]]))
    HALO = tuple((float(k), float(o)) for k, o in zip(halo_k, halo_o))
    BODY = 17

    def bead(pos, r=0.2, color=INK):
        """A shining ball: a halo, then discs that close in on a highlight at the upper left."""
        base = rgb_of(color)
        g = VGroup(*[Circle(radius=r * k, stroke_width=0, fill_color=color, fill_opacity=o)
                     for k, o in HALO])
        for i in range(BODY):
            t = i / (BODY - 1)
            tone = base * (0.80 + 0.20 * min(1, 2 * t)) + (1 - base) * 0.8 * max(0, 2 * t - 1)
            g.add(Circle(radius=r * (1 - 0.86 * t), stroke_width=0, fill_opacity=1,
                         fill_color=ManimColor(tuple(tone))).shift(r * 0.42 * t * np.array([-0.7, 0.7, 0])))
        return g.shift(pos)

    BEAD_OPS = [o for _, o in HALO] + [1.0] * BODY

    def level(b, k):
        for c, o in zip(b, BEAD_OPS):
            c.set_fill(opacity=o * k)
        return b

    def solid(m, ref=None):
        """Depth-sorted, but keeps its own colour; ``ref`` fixes its depth."""
        for x in m.family_members_with_points():
            x.set_shade_in_3d(True)
            x.self_lit = True
            if ref is not None:
                x.z_index_group = ref
        return m

    def mark(p):
        return VectorizedPoint(np.array(p, dtype=float))

    def view_axes(phi, theta):
        f, t = phi * DEGREES, theta * DEGREES
        right = np.array([-math.sin(t), math.cos(t), 0.0])
        out = np.array([math.sin(f) * math.cos(t), math.sin(f) * math.sin(t), math.cos(f)])
        return right, np.cross(out, right), out

    def quad_mesh(n, ref=None, width=0.8):
        g = VGroup()
        for _ in range(n):
            f = VMobject(shade_in_3d=True, stroke_width=width, stroke_opacity=1,
                         fill_color=GRAY, fill_opacity=1)
            f.self_lit = True
            if ref is not None:
                f.z_index_group = ref
            g.add(f)
        return g

    def corners(P):
        return np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], axis=2).reshape(-1, 4, 3)

    def set_mesh(g, P, fill, stroke, opacity=1.0):
        """P: corner grid (nu+1, nv+1, 3); fill, stroke: (nu*nv, 3) colours."""
        c = corners(P)
        d = np.roll(c, -1, axis=1)
        pts = np.stack([c, c + (d - c) / 3, c + 2 * (d - c) / 3, d], axis=2).reshape(-1, 16, 3)
        for f, q, a, b, o in zip(g, pts, fill, stroke, np.broadcast_to(opacity, len(pts))):
            f.points = q
            f.fill_rgbas = np.array([[*a, o]])
            f.stroke_rgbas = np.array([[*b, o]])

    FRONT = np.array([0.0, -0.8, 0.6])

    def shine(P, base, facing=FRONT, ambient=0.55):
        """Colours of the faces of P under the film light; normals look towards ``facing``."""
        c = corners(P)
        n = np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 1])
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        n = n * np.where(n @ facing < 0, -1.0, 1.0)[:, None]
        lit = np.clip(n @ light, 0, 1)[:, None]
        return np.clip(base * (ambient + 0.75 * lit) + 0.20 * lit ** 8, 0, 1)

    def lit_quads(P, base, ref=None, facing=FRONT, keep=None):
        tone = shine(P, base, facing)
        g = quad_mesh(len(tone), ref)
        set_mesh(g, P, tone, tone)
        return g if keep is None else VGroup(*[f for f, k in zip(g, keep) if k])

    def ramp(colors, t):
        stops = np.array([rgb_of(c) for c in colors])
        x = clip01(t) * (len(stops) - 1)
        i = np.minimum(x.astype(int), len(stops) - 2)
        return stops[i] + (x - i)[:, None] * (stops[i + 1] - stops[i])

    def cup(c, ri, ro, h, color=GRAY, ref=None, n=24):
        """A lit round cup with its base at ``c``: (far parts, near parts)."""
        base = rgb_of(color)
        a = np.linspace(0, TAU, n + 1)
        far = np.sin((a[:-1] + a[1:]) / 2) > 0

        def band(*profile):
            return np.array([[c + np.array([r * math.cos(t), r * math.sin(t), z])
                              for r, z in profile] for t in a])

        rim = band((ri, h - 0.05), ((ri + ro) / 2, h), (ro, h - 0.07))
        floor_ = Circle(radius=ri, stroke_width=0, fill_opacity=1,
                        fill_color=ManimColor(tuple(base * 0.22))).move_to(c + OUT * 0.01)
        back = VGroup(solid(floor_, ref),
                      *lit_quads(band((ri, 0.01), (ri, h - 0.05)), base * 0.6, ref, keep=far),
                      *lit_quads(rim, base, ref, keep=np.repeat(far, 2)))
        front = VGroup(*lit_quads(band((ro, h - 0.07), (ro, 0)), base * 0.8, ref, keep=~far),
                       *lit_quads(rim, base, ref, keep=np.repeat(~far, 2)))
        return back, front

    # ------------------------------------------------ sky: stars and haze
    # Seen from above, no star may sit on a formula, the counter or an axis number.
    TEXT_ZONES = ((0.2, 7.2, 0.9, 2.1), (-3.7, 3.8, 1.2, 2.8), (2.8, 4.4, -0.7, 0.9),
                  (-5.9, -5.2, -2.8, 3.0), (-5.9, 0.0, -2.8, -2.1))
    BAND = 17 * DEGREES  # the slope of the bright band across the sky

    def from_above(rel):
        k = 20 / (20 - rel[2])
        return rel[0] * k, rel[1] * k

    def inside(point, box):
        return box[0] < point[0] < box[1] and box[2] < point[1] < box[3]

    def seen_from(rel, phi, theta, centre=(0, 0, 0), zoom=1.0):
        q = np.array([a @ (rel - np.array(centre)) for a in view_axes(phi, theta)])
        return q[:2] * zoom * 20 / (20 - q[2])

    def disturbs(rel, big):
        """Does a star sit behind a text, in one of the poses of the act?"""
        if any(inside(from_above(rel), box) for box in TEXT_ZONES):
            return True
        if inside(seen_from(rel, 18, -90), (1.8, 6.2, 0.8, 2.2)):
            return True
        if not big:
            return False
        tag_box = (2.9, 7.0, 3.2, 3.8)
        return (inside(from_above(rel), (-5.2, 5.2, -1.6, 1.7))
                or inside(seen_from(rel, 18, -90), (-6.8, 1.6, -2.9, 3.2))
                or any(inside(seen_from(rel, 53, th, (0, 0, -0.1), 0.8), tag_box) for th in range(-80, -38, 4))
                or any(inside(seen_from(rel, 48, th, (0, -0.9, 0), 0.86), tag_box) for th in range(-92, -74, 3)))

    stars, bright = VGroup(), []
    for phi, theta, n in ((0, -90, 85), (54, -90, 55), (52, -45, 60), (48, -82, 45)):
        right, up, out = view_axes(phi, theta)
        turn_to_view = np.column_stack([right, up, out])
        for i in range(n):
            big = i % 7 == 0
            for _try in range(60):
                d = rng.uniform(8, 13)
                k = (20 + d) / 20
                u = rng.uniform(-7.6, 7.6)
                v = u * math.tan(BAND) + rng.gauss(0, 1.1) if rng.random() < 0.5 else rng.uniform(-4.3, 4.3)
                rel = u * k * right + v * k * up - d * out
                seen = from_above(rel)
                # nothing bright behind the 5 by 5 grid: a star is not a grid point
                over_grid = inside(seen, (-5.9, 0.0, -2.8, 3.0))
                if not disturbs(rel, big) and not (big and over_grid):
                    break
            else:
                continue
            r = (0.016 if over_grid else rng.uniform(0.045, 0.06) if big else rng.uniform(0.016, 0.04)) * k
            o = 0.2 if over_grid else 0.95 if big else rng.uniform(0.25, 0.75)
            layers = ((5.0, 0.04), (3.8, 0.06), (2.8, 0.10), (1.9, 0.2), (1.0, o)) if big else ((1.0, o),)
            for m, op in layers:
                s = Circle(radius=r * m, stroke_width=0, fill_color=INK, fill_opacity=op)
                s.apply_matrix(turn_to_view, about_point=ORIGIN).shift(self.S + rel)
                stars.add(solid(s))
                if big:
                    bright.append((s, op, len(bright) // 5 * 1.7))

    # Opaque discs, large to small: a slate glow without colour rounding. The
    # outer discs are round and the inner ones flatten into the bright band.
    haze, haze_local = VGroup(), []
    HAZE_N = 64
    tilt = np.array([[math.cos(BAND), math.sin(BAND), 0], [-math.sin(BAND), math.cos(BAND), 0], [0, 0, 1]])
    for i in range(HAZE_N):
        r = 1 - i / HAZE_N
        k = (math.exp(-2.9 * r * r) - math.exp(-2.9)) / (1 - math.exp(-2.9))
        tone = rgb_of(BG) * (1 - k) + rgb_of("#424e5b") * k
        c = Circle(radius=14.5 * r, stroke_width=0, fill_color=ManimColor(tuple(tone)), fill_opacity=1)
        haze.add(c)
        haze_local.append((c.points * np.array([1.4, 0.5 + 0.45 * r, 1.0])) @ tilt)
    haze_ref = mark(ORIGIN)  # one depth for all discs, so that they keep their order
    solid(haze, haze_ref)

    def haze_follow(g):
        R = self.camera.get_rotation_matrix()
        centre = np.array(self.camera.frame_center) - 16 * R[2]
        haze_ref.set_points(np.array([centre]))
        for c, q in zip(g, haze_local):
            c.points = centre + q @ R

    haze_follow(haze)
    haze.add_updater(haze_follow)

    def twinkle(_g):
        t = self.now()
        for s, op, shift in bright:
            s.fill_rgbas[:, 3] = op * (0.72 + 0.28 * math.sin(2.2 * t + shift))

    def floor_pool(centre, radius, ref):
        return solid(VGroup(*[
            Circle(radius=radius * (1 - i / 36), stroke_width=0, fill_color="#566878",
                   fill_opacity=0.03 + 0.03 * i / 33).move_to(centre) for i in range(34)]), ref)

    def soften(tube, color):
        """Many thin halo layers with round ends in place of three wide ones."""
        path = tube.halo[0]
        tube.halo.submobjects = [
            path.copy().set_stroke(color, width=w, opacity=o).set_cap_style(CapStyleType.ROUND)
            for w, o in ((52, 0.015), (42, 0.02), (34, 0.025), (28, 0.03), (23, 0.04), (18, 0.06),
                         (14, 0.10), (10, 0.16))]
        return tube

    # ================================================= beat 1: headline -> 5.0
    carried = level(bead(at(0, 0), 0.12), 0.3)
    title = VGroup(Text("Every prime makes", font_size=72, color=INK, weight=BOLD).move_to(UP * 0.95),
                   Text("one small error", font_size=72, color=INK, weight=BOLD).move_to(DOWN * 0.95))
    self.fixed(title)
    self.play(FadeIn(haze), FadeIn(stars), FadeIn(carried), FadeIn(title), run_time=0.6)
    stars.add_updater(twinkle)
    self.wait(1.8)

    # ================================================= beat 2: the curve -> 8.4
    r1, r2, r3 = sorted(np.roots([4, 0, -4, 1]).real)  # 4x^3 - 4x + 1 = 0
    # The branch turns near its left end and is almost straight far out: this
    # range gives the bend about half of the height of the picture.
    x_max = 1.38
    y_half = math.sqrt(4 * x_max ** 3 - 4 * x_max + 1) / 2
    sx, sy = 3.05, 2.85 / y_half  # the faint unit grid shows the two scales
    x_mid = (r1 + x_max) / 2

    def place(x, dy):  # dy = y + 1/2
        return at(-2.75 + sx * (x - x_mid), 0.25 + sy * dy)

    def oval(t):
        h = (r2 - r1) / 2
        x = (r1 + r2) / 2 + h * math.cos(t)
        return place(x, h * math.sin(t) * math.sqrt(r3 - x))

    def branch(q):
        x = r3 + q * q
        return place(x, q * math.sqrt((x - r1) * (x - r2)))

    q_max = math.sqrt(x_max - r3)
    runs = [(soften(glow_tube(oval, (0, TAU), INK, 0.045, samples=72, sides=5), INK), 0.0, 0.48, False),
            (soften(glow_tube(branch, (-q_max, q_max), INK, 0.045, samples=96, sides=5), INK), 0.54, 1.0, True)]
    run = ValueTracker(0.0)

    units = VGroup()
    for x in (-1, 0, 1):
        units.add(Line(place(x, -y_half), place(x, y_half)))
    for y in (-1, 0):
        units.add(Line(place(r1 - 0.12, y + 0.5), place(x_max, y + 0.5)))
    units.set_stroke(GRAY, width=1.5, opacity=0.2)

    def reveal(tube, sides, fraction, centred=False):
        """Return an updater that shows a tube from its start, or outwards from its middle."""
        full = [line.copy() for line in tube.halo]
        ops = [line.get_stroke_opacity() for line in tube.halo]
        faces = list(tube.core)
        count_ = len(faces) // sides

        def go(_m):
            f = float(clip01(fraction()))
            lo, hi = (0.5 - f / 2, 0.5 + f / 2) if centred else (0.0, f)
            for i, face in enumerate(faces):
                o = 1.0 if lo * count_ <= i // sides + 0.5 < hi * count_ else 0.0
                face.fill_rgbas[:, 3] = o
                face.stroke_rgbas[:, 3] = o
            for line, whole, o in zip(tube.halo, full, ops):
                if f > 0.001:
                    line.pointwise_become_partial(whole, lo, hi)
                line.set_stroke(opacity=o if f > 0.001 else 0)
        return go

    real_curve = VGroup()
    for tube, a, b, centred in runs:
        tube.add_updater(reveal(tube, 5, lambda a=a, b=b: (run.get_value() - a) / (b - a), centred),
                         call_updater=True)
        real_curve.add(tube)

    def spark_at(v):
        if v <= 0.48:
            return oval(TAU * v / 0.48)
        if v <= 0.54:
            return oval(0) + (branch(0) - oval(0)) * (v - 0.48) / 0.06
        return branch(q_max * (v - 0.54) / 0.46)

    curve = MathTex(r"y^2+y", r"=", r"x^3-x", font_size=60, color=INK).move_to(at(4.0, 1.5))
    self.play(FadeOut(title), ApplyFunction(lambda m: level(m.move_to(spark_at(0)), 1.0), carried),
              FadeIn(units), run_time=0.55)
    self.until(5.0)
    self.add(real_curve)
    self.bring_to_front(carried)
    carried.add_updater(lambda m: m.move_to(spark_at(run.get_value())))
    self.cam(phi=18, run_time=0.8, added=cap("A short equation. Its solutions form a curve.", 0.8) + [
        run.animate(rate_func=linear).set_value(0.25), Write(curve[0])])
    self.play(run.animate(rate_func=linear).set_value(1.0),
              Succession(Write(curve[1]), Write(curve[2])), run_time=2.4)
    self.until(8.4)

    # ================================================= beat 3: remainders -> 12.0
    carried.clear_updaters()
    for tube, *_ in runs:
        tube.clear_updaters()
    gx = lambda x: -2.8 + 1.15 * (x - 2)
    gy = lambda y: 0.3 + 1.15 * (y - 2)
    BP = np.array([[at(gx(i), gy(j), -0.02) for j in np.linspace(-0.72, 4.45, 21)]
                   for i in np.linspace(-0.72, 4.45, 21)])
    bm = corners(BP).mean(axis=1) - at(gx(2), gy(2))
    board = lit_quads(BP, ramp(("#53626f", "#35414c", "#212a33"),np.linalg.norm(bm, axis=1) / 3.6))
    grid = VGroup()
    for i in range(5):
        for a, b in (((gx(i), gy(0)), (gx(i), gy(4))), ((gx(0), gy(i)), (gx(4), gy(i)))):
            grid.add(Line(at(*a), at(*b), stroke_color=GRAY, stroke_width=2, stroke_opacity=0.5))
    for i in range(5):
        for j in range(5):
            grid.add(Dot(at(gx(i), gy(j)), radius=0.07, color=GRAY, fill_opacity=0.9))
        grid.add(MathTex(str(i), font_size=40, color=GRAY).move_to(at(gx(i), gy(0) - 0.5)),
                 MathTex(str(i), font_size=40, color=GRAY).move_to(at(gx(0) - 0.5, gy(i))))
    mod5 = MathTex(r"y^2+y", r"\equiv", r"x^3-x", r"\pmod{5}", font_size=50, color=INK)
    mod5.move_to(at(3.4, 1.5))
    self.cam(phi=0, run_time=0.8,
             added=cap("Now use only the remainders after division by five.", 0.8)
             + [FadeOut(real_curve), FadeOut(units), FadeOut(carried), FadeIn(board), FadeIn(grid)])
    self.play(*[ReplacementTransform(curve[i], mod5[i]) for i in range(3)], run_time=1.0)
    self.remove(curve)  # the group now holds the new parts: add them one by one
    self.add(*mod5[:3])
    self.play(FadeIn(mod5[3], shift=LEFT * 0.4), run_time=0.4)
    self.play(Indicate(mod5[3], scale_factor=1.15, color=INK), run_time=0.7)
    self.until(12.0)

    # ================================================= beat 4: count -> 16.2
    self.play(*[FadeOut(m) for m in mod5],
              *cap("Count: seven on the grid, plus one point at infinity.", 0.4), run_time=0.4)
    number = None
    dots5 = [bead(at(gx(x), gy(y)), 0.24) for x, y in solutions(5)]
    inf_bead = bead(at(0.95, 2.8), 0.24)

    def light_up(b, n, T, *more):
        nonlocal number
        if number is not None:
            self.remove(number)
        number = Integer(n, font_size=190, color=INK).move_to(at(3.6, 0.1))
        self.add(number)
        ring = Circle(radius=0.24, stroke_color=INK, stroke_width=4).move_to(b.get_center())
        self.play(FadeIn(b, scale=2.5), ring.animate.scale(3).set_stroke(opacity=0), *more, run_time=T)
        self.remove(ring)

    for n, b in enumerate(dots5):
        light_up(b, n + 1, 0.35)
    self.wait(0.3)
    inf_label = MathTex(r"\infty", font_size=54, color=GRAY).move_to(at(1.75, 2.8))
    light_up(inf_bead, len(dots5) + 1, 0.45, FadeIn(inf_label))
    self.play(inf_bead.animate(rate_func=there_and_back).scale(1.5), run_time=0.4)
    self.until(16.2)

    # ================================================= beat 5: expected and real -> 20.4
    beads5 = dots5 + [inf_bead]
    slot = lambda i: at(-4.2 + 1.2 * i, -0.6)
    rings = VGroup(*[VGroup(*cup(slot(i) + IN * 0.1, 0.33, 0.50, 0.16, n=40)) for i in range(5 + 1)])
    defn = MathTex(r"a_p", r"=", r"p+1", r"-", r"\#E(\mathbb{F}_p)", font_size=64, color=INK)
    defn.move_to(at(0, 1.8))
    defn[0].set_color(CORAL)
    defn[2].set_color(GRAY)
    self.play(FadeOut(grid), FadeOut(board), FadeOut(number), FadeOut(inf_label),
              *cap("Expected: p plus one. The miss is the error.", 0.5), run_time=0.5)
    self.play(LaggedStart(*[FadeIn(r) for r in rings], lag_ratio=0.25), Write(defn[2]), run_time=0.8)
    self.play(LaggedStart(*[b.animate(path_arc=-0.5).move_to(slot(i)).scale(1.2)
                            for i, b in enumerate(beads5)], lag_ratio=0.12),
              Write(defn[3]), Write(defn[4]), run_time=1.4)
    extra = list(range(len(rings), len(beads5)))
    self.play(FadeIn(defn[1]), Write(defn[0]),
              *[Transform(beads5[i], bead(slot(i), 0.24 * 1.2, BLUE)) for i in extra], run_time=0.7)
    self.until(20.4)

    # ================================================= beat 6: zoom into -2 -> 23.4
    c5, a5 = len(beads5), 5 + 1 - len(beads5)
    p5 = MathTex(r"a_5", r"=", r"5+1", r"-", str(c5), r"=", f"{a5:+d}", font_size=64, color=INK)
    p5.move_to(at(0, 1.8))
    p5[0].set_color(BLUE)
    p5[2].set_color(GRAY)
    p5[6].set_color(BLUE)
    under = p5[6].get_center() + DOWN * 0.78
    self.play(*[ReplacementTransform(defn[i], p5[i]) for i in range(5)],
              FadeIn(p5[5]), FadeIn(p5[6]),
              *[beads5[i].animate.move_to(under + RIGHT * 0.62 * (k - 0.5)) for k, i in enumerate(extra)],
              *cap("Two points too many, so the error is minus two.", 0.6), run_time=0.6)
    self.zoom_to(p5[6], zoom=2.4, run_time=1.4, added=[dim(p5[i], 0.25) for i in range(6)])
    self.play(Indicate(p5[6], scale_factor=1.15, color=BLUE), run_time=0.6)
    self.until(23.4)

    # ================================================= beat 7: prime 29 -> 26.8
    # A lit staircase with 29 + 1 cups, ten on each step. The balls are the points.
    c29, a29 = count(29), ap(29)
    p29 = MathTex(r"a_{29}", r"=", r"29+1", r"-", str(c29), r"=", f"{a29:+d}", font_size=54, color=INK)
    p29[0].set_color(CORAL)
    p29[2].set_color(GRAY)
    p29[6].set_color(CORAL)
    p29_card = VGroup(SurroundingRectangle(p29, buff=0.18, stroke_color=GRAY, stroke_width=1,
                                           fill_color=BG, fill_opacity=0.85), p29).to_edge(UP, buff=0.3)
    self.fixed(p29_card)

    STEP_Y, STEP_Z, HALF_X = 1.75, 0.8, 6.15
    row_y = lambda k: STEP_Y * (1 - k)
    row_z = lambda k: 1.0 - STEP_Z * k
    cell = lambda i: at(-5.4 + 1.2 * (i % 10), row_y(i // 10), row_z(i // 10))
    CUP = (0.35, 0.53, 0.18)
    BALL_R = 0.41
    seat = CUP[2] - 0.05 + math.sqrt(BALL_R ** 2 - CUP[0] ** 2)
    row_ref = [mark(at(0, row_y(k), 0)) for k in range(3)]
    stairs = VGroup()
    balls, spills = [], []
    for k in range(3):
        sref = mark(at(0, row_y(k) + 0.3, 0))
        y0, y1, z1 = row_y(k) - STEP_Y / 2, row_y(k) + STEP_Y / 2, row_z(k)
        z0 = z1 - STEP_Z
        xs = np.linspace(-HALF_X, HALF_X, 25)
        for side in (-1, 1):
            Q = np.array([[at(side * HALF_X, y, z) for z in (row_z(2) - STEP_Z, z1)] for y in (y0, y1)])
            stairs.add(*lit_quads(Q, rgb_of("#3f4d5a"), sref, facing=np.array([side, 0, 0.0])))
        across = np.repeat((xs[:-1] + HALF_X) / (2 * HALF_X), 3)
        top = np.array([[at(x, y, z1) for y in np.linspace(y0, y1, 4)] for x in xs])
        rise = np.array([[at(x, y0, z) for z in np.linspace(z0, z1, 4)] for x in xs])
        stairs.add(*lit_quads(top, ramp(("#8c9aa7", "#61707e", "#4b5966"), across), sref))
        stairs.add(*lit_quads(rise, ramp(("#5a6876", "#3f4d5a", "#323e49"), across)
                              * np.tile([0.6, 0.8, 1.0], 24)[:, None], sref))
        stairs.add(solid(Line(at(-HALF_X, y0, z1), at(HALF_X, y0, z1), stroke_color=INK, stroke_width=2.5,
                              stroke_opacity=0.75), sref))
        backs, ball_row, fronts = VGroup(), VGroup(), VGroup()
        for i in range(10 * k, 10 * k + 10):
            if i < c29:
                spill = VGroup(*[Circle(radius=0.54 + 0.04 * j,stroke_width=0, fill_color=INK, fill_opacity=0.0)
                                 .move_to(cell(i) + OUT * 0.01) for j in range(6)])
                spills.append(spill)
                backs.add(solid(spill, row_ref[k]))
                ball = level(solid(bead(ORIGIN, BALL_R), row_ref[k]), 0.0)
                balls.append(ball)
                ball_row.add(ball)
        for i in range(10 * k, 10 * k + 10):
            b_, f_ = cup(cell(i), *CUP, ref=row_ref[k])
            backs.add(b_)
            fronts.add(f_)
        stairs.add(backs, ball_row, fronts)
    big_local = [c.points.copy() for c in bead(ORIGIN, BALL_R)]
    fall = ValueTracker(0.0)

    def paint_balls(_g):
        R = self.camera.get_rotation_matrix()
        v = fall.get_value()
        for i, (ball, spill) in enumerate(zip(balls, spills)):
            t = float(clip01((v - 0.68 * i / (c29 - 1)) / 0.32))
            pos = cell(i) + OUT * (seat + 2.4 * (1 - t * t))
            for c, loc, o in zip(ball, big_local, BEAD_OPS):
                c.points = pos + loc @ R
                c.fill_rgbas[:, 3] = o * min(1.0, 4 * t)
            for c in spill:
                c.fill_rgbas[:, 3] = 0.075 * float(clip01((t - 0.8) / 0.2))

    paint_balls(stairs)
    stair_pool = floor_pool(at(0, 0, -1.7), 9.5, mark(at(0, 6, -3)))
    self.cam(center=at(0, 0, -0.05), phi=54, theta=-101, zoom=0.93, run_time=1.2, added=[
        *[FadeOut(m, rate_func=squish_rate_func(smooth, 0.0, 0.5)) for m in (*p5, rings, *beads5)],
        self.deck.animate.set_stroke(opacity=0),
        FadeIn(stair_pool, rate_func=squish_rate_func(smooth, 0.2, 0.9)),
        FadeIn(stairs, rate_func=squish_rate_func(smooth, 0.2, 0.9)),
        FadeIn(p29_card, rate_func=squish_rate_func(smooth, 0.4, 1.0)),
        *cap("Prime 29: six places stay empty. The error is plus six.", 1.2)])
    self._card = p29_card
    stairs.add_updater(paint_balls)
    self.orbit(0.14)
    self.play(fall.animate(rate_func=linear).set_value(1.0), run_time=1.1)
    embers = VGroup()
    for i in range(c29, 29 + 1):
        ref, c = row_ref[i // 10], cell(i)
        g = VGroup(*[Circle(radius=0.54 + 0.04 * j,stroke_width=0, fill_color=CORAL, fill_opacity=0.10)
                     .move_to(c + OUT * 0.01) for j in range(6)])
        b_, f_ = cup(c, *CUP, color=CORAL, ref=ref)
        b_[0].set_fill(CORAL, opacity=0.9)
        g.add(b_, f_)
        rim_line = Circle(radius=(CUP[0] + CUP[1]) / 2).move_to(c + OUT * CUP[2])
        g.add(*[rim_line.copy().set_fill(opacity=0).set_stroke(CORAL, width=w, opacity=o)
                for w, o in ((34, 0.05), (26, 0.07), (19, 0.10), (13, 0.16))])
        # a shaft of light over each empty place
        g.add(*[Circle(radius=0.34 + 0.012 * j, stroke_width=0, fill_color=CORAL,
                       fill_opacity=0.13 * (1 - j / 15)).move_to(c + OUT * (CUP[2] + 0.07 * j)) for j in range(15)])
        embers.add(solid(g, ref))
    self.play(LaggedStart(*[FadeIn(g) for g in embers], lag_ratio=0.15), run_time=0.6)
    self.until(26.8)

    # ================================================= beat 8: the grid closes -> 31.4
    P = 29
    mid = (P - 1) / 2
    roll = ValueTracker(0.0)
    # The camera and the roll share one play: f moves the camera, and the roll
    # reads its own time back from it, so that theta does not stop.
    f_cam = lambda t: t * t * (3 - 2 * t) + 0.35 * (t ** 3 - t ** 2)
    ts = np.linspace(0, 1, 400)
    fs = np.array([f_cam(t) for t in ts])
    ROLL = 2.7 / 4.15

    def wrapped(x, y, lift=0.0):
        """Grid position (x, y) on the sheet; at the end a torus with radii 3.0 and 1.35."""
        t = float(np.interp(roll.get_value(), fs, ts)) / ROLL
        k1 = max(float(ease(t / 0.55)), 1e-4)
        k2 = max(float(ease((t - 0.35) / 0.65)), 1e-4)
        width = 5.4 + (TAU * 3.0 - 5.4) * k2
        height = 5.4 + (TAU * 1.35 - 5.4) * k1
        rho, big = height / (TAU * k1), width / (TAU * k2)
        ph = -TAU * k1 * (y - mid) / P
        al = TAU * k2 * (x - mid) / P
        side = (rho + lift) * np.sin(ph)
        z = 1.95 * k1 - rho + (rho + lift) * np.cos(ph)
        # The half-open ring, and the ring seen from high above, stay clear of the caption.
        fit = 1 - 0.8 * k2 * (1 - k2) - 0.11 * k2 * (1 - float(ease((t * ROLL - 0.6) / 0.4)))
        return self.S + fit * np.stack([
            (big + side) * np.sin(al),
            0.4 * (1 - k2) - 3.0 * k2 + big - (big + side) * np.cos(al), z], axis=-1)

    cu, cv = np.meshgrid(np.arange(P + 1) - 0.5, np.arange(P + 1) - 0.5, indexing="ij")
    mu, mv = [m.ravel() for m in np.meshgrid(np.arange(P), np.arange(P), indexing="ij")]
    spots = solutions(29)
    spot_x, spot_y = np.array([s[0] for s in spots]), np.array([s[1] for s in spots])
    torus = quad_mesh(P * P, width=1.1)  # one face for each cell of the 29 by 29 grid

    def paint_torus(g):
        mids = wrapped(mu, mv)
        normal = wrapped(mu, mv, 1.0) - mids
        lit = np.clip(normal @ light, 0, 1)[:, None]
        far = clip01(0.5 - ((mids - self.S) @ self.camera.get_rotation_matrix()[2]) / 10)[:, None]
        base = ramp(("#33414e", "#5b6b7a", "#a9b6c1"), 0.12 + 0.75 * (mids[:, 2] + 0.75) / 2.7)
        fill = (base * (0.55 + 0.95 * lit) + 0.28 * lit ** 12) * (1 - 0.35 * far)
        # each light shines on the cells around it
        away = np.linalg.norm(mids[:, None] - wrapped(spot_x, spot_y, 0.13)[None], axis=2)
        near = clip01(np.exp(-(away / 0.48) ** 2).sum(axis=1))[:, None]
        fill = np.clip(fill + 0.5 * near * rgb_of(INK), 0, 1)
        set_mesh(g, wrapped(cu, cv), fill, fill * 0.55)

    paint_torus(torus)
    torus.add_updater(paint_torus)
    lamps = VGroup()
    for _ in range(len(spots) + 1):  # the last one is the point at infinity
        b = bead(ORIGIN, 0.16)
        b.ref = mark(ORIGIN)
        lamps.add(solid(b, b.ref))
    lamp_local = [c.points.copy() for c in lamps[0]]

    def paint_lamps(g):
        R = self.camera.get_rotation_matrix()
        pos = np.vstack([wrapped(spot_x, spot_y, 0.13), [at(5.4, 1.0, 2.4)]])
        ref = np.vstack([wrapped(spot_x, spot_y, 0.42), [at(5.4, 1.0, 2.4)]])
        for b, q, r in zip(g, pos, ref):
            b.ref.set_points(np.array([r]))
            for c, loc in zip(b, lamp_local):
                c.points = q + loc @ R

    paint_lamps(lamps)
    lamps.add_updater(paint_lamps)
    pool = floor_pool(at(0, 0, -1.25), 8.5, mark(at(-2, 3, -5)))
    tag = Text("the wrapped grid, not the curve", font_size=22, color=GRAY).to_corner(UR, buff=0.4)
    self.fixed(tag)
    stairs.clear_updaters()  # its painter would restore the opacity during the fade
    self.play(FadeOut(stairs), FadeOut(embers), FadeOut(stair_pool), *self._card_out(),
              FadeIn(pool), FadeIn(torus), FadeIn(lamps), FadeIn(tag),
              *cap("After 28 comes 0 again, so the grid closes up.", 0.4), run_time=0.4)
    self.cam(center=at(0, 0, -0.1), phi=52, theta=-40, zoom=0.77, run_time=4.15,
             added=[roll.animate.set_value(1.0)], rate_func=f_cam)
    self.until(31.4)

    # ================================================= beat 9: Hasse's walls -> 35.8
    # Seen from above: p runs to the right, the error runs across a terrace. Both
    # walls lead away from the axis: the far one rises from its foot at +2 sqrt(p),
    # the near one drops from its inner edge at -2 sqrt(p). So the edge nearest to
    # the axis is the bound, and no wall covers the space next to a post.
    UNIT = 0.28
    px = lambda p: -5.5 + 11 * (p - 2) / 29
    wall_h = lambda p: UNIT * 2 * np.sqrt(p)
    open_ = ValueTracker(0.0)
    NU, NV, NF, THICK, LIE = 26, 9, 14, 0.22, 0.13
    FLOOR, RISE, DROP = LIE - 0.16, 0.75, 0.80  # the balls (radius 0.15) rest on the floor
    ps = np.linspace(1.6, 31.6, NU + 1)
    wx = self.S[0] + px(ps)
    # Near enough that every star is sorted behind the terrace, and still behind all posts.
    ref_floor, ref_far, ref_near = mark(at(0, 4, 0)), mark(at(0, 3.2, 0)), mark(at(0, -5.5, 0))
    ground = quad_mesh(NU * NF, ref_floor)
    end_face = quad_mesh(NF, ref_floor)  # the cut side of the terrace at the right
    far_wall = VGroup(*[quad_mesh(n, ref_far) for n in (NU * NV, NU, NV)])
    near_wall = VGroup(*[quad_mesh(n, ref_near) for n in (NU * NV, NU, NV)])
    RIM = ((40, 0.025), (31, 0.035), (24, 0.05), (18, 0.08), (12, 0.16), (5, 1.0))
    # Line, not an empty VMobject: ``solid`` sets the depth of members that have points.
    rims = VGroup(*[solid(VGroup(*[Line(self.S, at(1)).set_stroke("#f0eee6", width=w, opacity=o) for w, o in RIM]), r)
                    for r in (ref_far, ref_near)])
    walls = VGroup(ground, end_face, far_wall, near_wall, rims)
    rim_op = [o for _, o in RIM]

    def sheet(xs, ys, zs):
        """Corner grid from arrays that broadcast to one (nu+1, nv+1) shape."""
        return np.stack(np.broadcast_arrays(xs, self.S[1] + ys, zs), axis=-1).astype(float)

    def paint_walls(_g):
        frac = (ps - ps[0]) / (ps[-1] - ps[0])
        up = ease((open_.get_value() * 1.35 - frac) / 0.35)
        stands = up[1:] > 0.002  # a piece of wall is not there before it opens
        seen = stands.astype(float)
        last = int(stands.sum())
        off = up * wall_h(ps)
        grown = clip01(up * 2.5)
        v = np.linspace(0, 1, NV + 1)
        high = (v[:-1] + v[1:]) / 2
        tone = ramp(("#5c5b58", "#8c8a84", "#d8d6cc"), high)
        across = np.linspace(-1, 1, NF + 1)
        F = sheet(wx[:, None], off[:, None] * across[None], np.full((1, 1), FLOOR))
        w = np.abs(across[:-1] + 1 / NF)
        col = shine(F, np.tile(ramp(("#55677a", "#3c4b59", "#2a3540"), w), (NU, 1)))
        set_mesh(ground, F, col, col, np.repeat(seen, NF))
        G = sheet(np.full((1, 1), wx[-1]), off[-1] * across[:, None], np.array([[LIE - DROP * grown[-1], FLOOR]]))
        col = shine(G, rgb_of("#3f4d5a"), facing=RIGHT)
        set_mesh(end_face, G, col, col, seen[-1])
        far_z = FLOOR + RISE * grown[:, None] * v[None]
        near_z = LIE - DROP * grown[:, None] * (1 - v[None])
        for wall, face_y, y_in, y_out, rise in ((far_wall, off, off, off + THICK, far_z),
                                                (near_wall, -off - THICK, -off, -off - THICK, near_z)):
            top = rise[:, -1]
            A = sheet(wx[:, None], face_y[:, None], rise)
            col = shine(A, np.tile(tone, (NU, 1)))
            set_mesh(wall[0], A, col, col, np.repeat(seen, NV))
            C = sheet(wx[:, None], np.stack([y_in, y_out], axis=1), top[:, None])
            col = shine(C, rgb_of("#d8d6cc"), ambient=0.7)
            set_mesh(wall[1], C, col, col, seen)
            E = sheet(np.full((1, 1), wx[-1]), np.array([[y_in[-1]], [y_out[-1]]]), rise[-1][None])
            col = shine(E, tone, facing=RIGHT)
            set_mesh(wall[2], E, col, col, seen[-1])
        # the light runs along the bound itself: the foot of the far wall, the inner edge of the near one
        for lines, s, z in zip(rims, (1, -1), (FLOOR, LIE)):
            pts = np.stack([wx, self.S[1] + s * off, np.full(NU + 1, z + 0.01)], axis=1)
            pts[last + 1:] = pts[last]
            for line, o in zip(lines, rim_op):
                line.set_points_as_corners(pts)
                line.stroke_rgbas[:, 3] = o * seen[0]

    paint_walls(walls)
    walls.add_updater(paint_walls)
    axis = solid(Line(at(px(1.6), 0, LIE), at(px(31.6), 0, LIE), stroke_color=INK, stroke_width=3,
                      stroke_opacity=0.9), mark(at(0, 2.4, 0)))
    pool2 = floor_pool(at(0, 0, LIE - DROP - 0.4), 12, mark(at(0, 9, -3)))

    def bound(text, s, p=20.0):
        """The bound, written on the face of its wall."""
        slope = math.atan2(s * (wall_h(p + 0.5) - wall_h(p - 0.5)), px(p + 0.5) - px(p - 0.5))
        y = wall_h(p) - 0.02 if s > 0 else -wall_h(p) - THICK - 0.02
        m = MathTex(text, color=BG).scale_to_fit_height(0.52).rotate(PI / 2, axis=RIGHT)
        z = FLOOR + RISE * 0.54 if s > 0 else LIE - DROP * 0.5
        return solid(m.rotate(slope, axis=OUT).move_to(at(px(p), y, z)),
                     ref_far if s > 0 else ref_near)

    bounds = VGroup(bound(r"+2\sqrt{p}", 1), bound(r"-2\sqrt{p}", -1))
    torus.clear_updaters()
    lamps.clear_updaters()
    self.add(walls)
    self.cam(center=at(0, -0.9, 0), phi=48, theta=-92, zoom=0.86, run_time=1.9, added=[
        open_.animate(rate_func=squish_rate_func(rate_functions.ease_out_sine, 0.15, 0.97)).set_value(1.0),
        *[FadeOut(m, shift=IN * 1.8, rate_func=squish_rate_func(smooth, 0.0, 0.32)) for m in (torus, lamps)],
        FadeOut(pool, rate_func=squish_rate_func(smooth, 0.0, 0.32)),
        FadeOut(tag, rate_func=squish_rate_func(smooth, 0.0, 0.3)),
        FadeIn(pool2, rate_func=squish_rate_func(smooth, 0.3, 0.9)),
        FadeIn(axis, rate_func=squish_rate_func(smooth, 0.12, 0.3)),
        *cap("Hasse proved it: every error stays between these two walls.", 1.9)])
    self.orbit(0.055)
    hasse = MathTex(r"|a_p|", r"\le", r"2\sqrt{p}", font_size=46, color=INK)
    hasse[0].set_color(CORAL)
    hasse[2].set_color(GRAY)
    hasse_word = Text("Hasse", font_size=24, color=GRAY).next_to(hasse, RIGHT, buff=0.45)
    source = Text("curve 37a1, computed for this film", font_size=20, color=GRAY).to_corner(UR, buff=0.4)
    self.fixed(source)
    walls.clear_updaters()
    self.card(VGroup(hasse, hasse_word).move_to(ORIGIN), run_time=0.5,
              added=[FadeIn(source), FadeIn(bounds)])

    v_right, v_up, v_out = view_axes(48, -84)
    face_camera = np.column_stack([v_right, v_up, v_out])
    posts, labels, shadows = {}, VGroup(), VGroup()
    for p in primes:
        a = ap(p)
        s = (a > 0) - (a < 0)
        color = CORAL if a > 0 else BLUE if a < 0 else GRAY
        r = 0.15 if a else 0.12
        tip = s * (UNIT * abs(a) - r)  # the outer end of the ball is at the value
        centre = at(px(p), tip, LIE)
        ball = bead(ORIGIN, r, color)
        ball.apply_matrix(face_camera, about_point=ORIGIN).shift(centre)
        post = VGroup()
        if a:
            post.add(glow_tube(lambda t, x=px(p), h=tip: at(x, h * t, LIE), (0, 1), color, 0.09,
                               samples=4, sides=10))
            shadows.add(solid(Line(at(px(p) + 0.17, 0.2, FLOOR + 0.01), at(px(p) + 0.17, tip + 0.2, FLOOR + 0.01))
                              .set_cap_style(CapStyleType.ROUND).set_stroke(BG, width=16, opacity=0.4), ref_floor))
        post.add(solid(ball, mark(centre + 0.4 * v_out)))
        post.err, post.x0 = a, px(p)
        posts[p] = post
        digits = MathTex(str(p), color=INK).scale_to_fit_height(0.28)
        n = VGroup(RoundedRectangle(width=digits.width + 0.12, height=0.38, corner_radius=0.07, stroke_width=0,
                                    fill_color=BG, fill_opacity=0.92), digits.move_to(ORIGIN))
        n.apply_matrix(face_camera, about_point=ORIGIN)
        n.move_to(at(px(p), 0.42 if a < 0 else -0.50, LIE))
        labels.add(solid(n, mark(n.get_center() + 0.6 * v_out)))
    self.play(LaggedStart(*[GrowFromPoint(posts[p], at(posts[p].x0, 0, LIE)) for p in primes],
                          lag_ratio=0.35),
              FadeIn(labels, lag_ratio=0.2), FadeIn(shadows, lag_ratio=0.2), run_time=1.5)
    self.until(35.8)

    # ================================================= beat 10: two colours -> 38.4
    AURA = ((62, 0.03), (54, 0.04), (46, 0.05), (41, 0.06), (36, 0.08), (31, 0.11), (26, 0.16), (21, 0.25),
            (16, 0.95))

    def aura(p):
        a = posts[p].err
        color = CORAL if a > 0 else BLUE
        end = UNIT * a - math.copysign(0.09, a)  # the round cap adds the rest
        line = Line(at(px(p), 0, LIE), at(px(p), end, LIE)).set_cap_style(CapStyleType.ROUND)
        return VGroup(*[line.copy().set_stroke(color, width=w, opacity=o) for w, o in AURA])

    blues = VGroup(*[aura(p) for p in primes if posts[p].err < 0])
    corals = VGroup(*[aura(p) for p in primes if posts[p].err > 0])
    self.play(*cap("Blue: too many points. Coral: too few.", 0.5), run_time=0.5)
    self.play(FadeIn(blues, rate_func=there_and_back), run_time=0.7)
    self.remove(blues)
    self.play(FadeIn(corals, rate_func=there_and_back), run_time=0.7)
    self.remove(corals)
    five = aura(5)
    self.play(FadeIn(five), run_time=0.45)
    self.until(38.4)

    # ================================================= beat 11: carry the error of 5 -> 40.8
    lay = ValueTracker(0.0)
    bar = VGroup(*[Line(LEFT, RIGHT).set_cap_style(CapStyleType.ROUND).set_stroke(BLUE, width=w, opacity=o)
                   for w, o in AURA])
    bar[-1].set_stroke(opacity=1.0)
    a_five = posts[5].err

    def lay_down(g):
        v = lay.get_value()
        start = (1 - v) * at(px(5), 0, LIE) + v * at(-a_five / 2, 0, 0)
        length = (1 - v) * UNIT * abs(a_five) + v * abs(a_five)
        turn = v * PI / 2
        end = start + length * np.array([-math.sin(turn), -math.cos(turn), 0])
        for line in g:
            line.set_points_as_corners([start, end])

    lay_down(bar)
    bar.add_updater(lay_down)
    self.add(bar)
    quick = squish_rate_func(smooth, 0.0, 0.35)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.9, added=[
        lay.animate.set_value(1.0),
        *[FadeOut(posts[p], rate_func=quick) for p in primes],
        *[FadeOut(m, rate_func=quick)
          for m in (walls, axis, bounds, labels, shadows, five, pool2, source)],
        *[a.set_rate_func(quick) or a for a in self._card_out()], self.deck.animate.set_stroke(opacity=0.35),
        *cap("Take the error of the prime five with us.", 1.9)])
    self.until(40.7)


# ----------------------------------------------------------------------
# Act 3: Each error is an angle (40 s)
# ----------------------------------------------------------------------
def act_03(self):
    rng = random.Random(3)

    # ------------------------------------------------------------ data
    def error_of(p):
        """a_p of 37a1, y^2 + y = x^3 - x, counted from (2y+1)^2 = 4x^3 - 4x + 1."""
        if p == 2:
            pts = sum((y * y + y - x ** 3 + x) % 2 == 0 for x in range(2) for y in range(2))
            return 2 - pts
        chi = -np.ones(p, dtype=int)
        r = np.arange(p, dtype=np.int64)
        chi[(r * r) % p] = 1
        chi[0] = 0
        return -int(chi[(4 * r * r * r - 4 * r + 1) % p].sum())

    def theta_of(p):
        return math.acos(error_of(p) / (2 * math.sqrt(p)))

    primes = [n for n in range(2, 1300) if all(n % k for k in range(2, int(n ** 0.5) + 1))]
    good = [p for p in primes if p != 37][:200]
    count = [5, 23, 41, 97, 153, 214, 292, 327, 419, 469, 489, 489,
             512, 448, 455, 407, 366, 292, 243, 157, 86, 55, 11, 6]
    total = sum(count)
    zero_errors = 26
    unit = 3.6 / max(count)
    th5, th29 = theta_of(5), theta_of(29)
    a5 = error_of(5)

    # ------------------------------------------------------------ depth keys
    def key(mob, x, y, z):
        """Draw order of ``mob`` in the depth sort: as if it stood at (x, y, z)."""
        ref = VectorizedPoint(self.at(x, y, z))
        for m in mob.family_members_with_points():
            m.shade_in_3d = True
            m.self_lit = True
            m.z_index_group = ref
        return mob

    def far(mob, d):
        return key(mob, 0, d, -d)

    # ------------------------------------------------------------ stars
    stars = VGroup()
    # (x0, x1, y0, y1) on the floor, seen from above: no star behind a formula or a label
    quiet = [(-2.8, 2.8, 2.4, 3.8), (1.0, 6.9, 0.5, 2.2), (-6.7, 1.3, -2.4, -1.7), (-3.4, -1.8, 1.7, 2.6),
             (-2.3, -1.2, -0.9, -0.2)]

    def is_quiet(x, y, z):
        k = 20 / (20 - z)
        behind = any(a < x * k < b and c < y * k < d for a, b, c, d in quiet)
        return behind or (abs(x - 5.7) < 2.7 and abs(y - 1.3) < 2.1)  # the zoom of beat 4

    while len(stars) < 75:  # behind the floor, for the view from above
        z = rng.uniform(-12, -8)
        x, y = rng.uniform(-11, 11), rng.uniform(-6.5, 6.5)
        if is_quiet(x, y, z):
            continue
        s = Dot(self.at(x, y, z),
                radius=rng.uniform(0.02, 0.05), color=INK, fill_opacity=rng.uniform(0.15, 0.6))
        stars.add(s)
    for _ in range(95):  # behind the hill, for the tilted view
        d, up, side = rng.uniform(9, 14), rng.uniform(-2.5, 7.5), rng.uniform(-14, 14)
        q = self.at(side, d * 0.866 + up * 0.5, 1.5 - d * 0.5 + up * 0.866)
        s = Dot(ORIGIN, radius=rng.uniform(0.02, 0.05), color=INK, fill_opacity=rng.uniform(0.15, 0.6))
        s.rotate(60 * DEGREES, axis=RIGHT).move_to(q)
        stars.add(s)
    far(stars, 900)

    # ------------------------------------------------------------ flat pieces
    def polar(c, r, a):
        return self.at(c[0] + r * math.cos(a), c[1] + r * math.sin(a))

    def arc_line(c, r, a0, a1, color, width, op=1.0, n=40):
        m = VMobject().set_points_smoothly([polar(c, r, a) for a in np.linspace(a0, a1, n)])
        return m.set_stroke(color, width=width, opacity=op).set_fill(opacity=0)

    def make_half(c, r):
        g = VGroup()
        for w, o in ((42, 0.035), (22, 0.08), (11, 0.2)):
            g.add(arc_line(c, r, 0, PI, INK, w, o))
        g.add(Line(polar(c, r, PI), polar(c, r, 0)).set_stroke(GRAY, 2.5, 0.8))
        for k in range(0, 25):
            a = k * PI / 24
            long = 0.26 if k % 6 == 0 else 0.13
            g.add(Line(polar(c, r - 0.09, a), polar(c, r - 0.09 - long, a)).set_stroke(GRAY, 1.8, 0.55))
        g.add(arc_line(c, r, 0, PI, INK, 4.5, 1.0))
        return far(g, 300)

    def make_theta(c, r, a, inner=0.9):
        pts = [polar(c, 0, 0)] + [polar(c, r, t) for t in np.linspace(0, a, 40)] + [polar(c, 0, 0)]
        wedge = VMobject().set_points_as_corners(pts).set_stroke(width=0).set_fill(OLIVE, 0.17)
        return VGroup(
            wedge,
            arc_line(c, r, 0, a, OLIVE, 20, 0.25),
            arc_line(c, r, 0, a, OLIVE, 8),
            Line(polar(c, 0, 0), polar(c, r, a)).set_stroke(OLIVE, 4),
            arc_line(c, inner, 0, a, OLIVE, 4),
        )

    def make_bead(c, r, a, color, size=0.13):
        p = polar(c, r, a)
        return VGroup(*[Dot(p, radius=size * k, color=color, fill_opacity=o)
                        for k, o in ((3.2, 0.08), (2.2, 0.16), (1.5, 0.3), (1.0, 1.0))],
                      Dot(p, radius=size * 0.42, color=INK, fill_opacity=0.9))

    c1, r1 = (-2.6, -1.6), 3.4
    c2, r2 = (0.0, -2.0), 4.2
    bar_len = r1 * abs(a5) / (2 * math.sqrt(5))

    # ------------------------------------------------------------ beat 1
    def make_bar(x0, y0):
        g = VGroup()
        for w, o in ((30, 0.10), (18, 0.22), (9, 1.0)):
            g.add(Line(self.at(x0, y0), self.at(x0 - bar_len, y0)).set_stroke(BLUE, w, o))
        return g

    bar = make_bar(bar_len / 2, 0)
    _scale_dim = dim(bar, 0.3)
    self.add(stars, bar)
    self.play(_scale_dim, run_time=0.1)
    self.headline("Each error is an angle", hold=1.8, size=80, fade=0.6)
    self.until(5.0)

    # ------------------------------------------------------------ beat 2
    half = make_half(c1, r1)
    self.caption("Lay the error flat. A beam lifts it to the circle.", run_time=1.0,
                 added=[Create(half, lag_ratio=0), Transform(bar, make_bar(*c1))])
    foot = self.at(c1[0] + r1 * math.cos(th5), c1[1])
    top = polar(c1, r1, th5)
    beam = VGroup(*[Line(foot, top).set_stroke(INK, w, o) for w, o in ((20, 0.10), (9, 0.22), (2.5, 0.95))])
    ends = VGroup(
        MathTex(r"-2\sqrt{5}", font_size=38, color=GRAY).move_to(self.at(c1[0] - r1, c1[1] - 0.42)),
        MathTex(r"2\sqrt{5}", font_size=38, color=GRAY).move_to(self.at(c1[0] + r1, c1[1] - 0.42)),
        MathTex(r"0", font_size=38, color=GRAY).move_to(self.at(c1[0], c1[1] - 0.40)),
    )
    a5_label = MathTex(r"a_5=%d" % a5, font_size=42, color=BLUE)
    a5_label.move_to(self.at(c1[0] - bar_len / 2 - 0.5, c1[1] - 0.44))
    self.play(Create(beam, lag_ratio=0), FadeIn(ends), FadeIn(a5_label), run_time=0.7)
    bead5 = make_bead(c1, r1, th5, BLUE)
    self.play(FadeIn(bead5, scale=0.3), run_time=0.25)
    ang5 = make_theta(c1, r1, 0.02)
    self.add(ang5, bead5)
    self.play(UpdateFromAlphaFunc(ang5, lambda m, a: m.become(make_theta(c1, r1, max(0.02, a * th5)))),
              run_time=1.0)
    lab5 = MathTex(r"\theta_5", font_size=46, color=OLIVE).move_to(polar(c1, 1.35, 0.42 * th5))
    self.play(FadeIn(lab5), run_time=0.3)
    self.until(9.0)

    # ------------------------------------------------------------ beat 3
    formula = MathTex(r"a_p", r"=", r"2\sqrt{p}", r"\cos", r"\theta_p", font_size=68, color=INK)
    formula[0].set_color(CORAL)
    formula[2].set_color(GRAY)
    formula[4].set_color(OLIVE)
    formula.move_to(self.at(3.75, 1.2))

    def flash(mob, color, k=2.0):
        """A bright copy that swells and goes."""
        c = mob.copy().set_fill(opacity=0)
        for m in c.family_members_with_points():
            m.set_stroke(color, width=m.get_stroke_width() * k, opacity=0.45)
        return FadeIn(c, rate_func=there_and_back, remover=True)

    self.caption("The error is its largest size times a cosine.")
    self.play(Write(formula[0]), FadeIn(formula[1]), flash(bar[2], INK, 2.4), run_time=1.0)
    radius = Line(polar(c1, 0, 0), polar(c1, r1, 0)).set_stroke(GRAY, 9)
    self.play(Write(formula[2]), flash(radius, GRAY, 1.6), flash(half[-1], GRAY, 3), run_time=1.05)
    self.play(Write(formula[3]), Write(formula[4]), flash(ang5[2:], INK, 1.8), run_time=1.05)
    self.until(13.6)

    # ------------------------------------------------------------ beat 4
    self.caption("The angle carries the whole error of this prime.", run_time=0.3)
    sym = formula[4].get_center() - self.S
    cs = (sym[0], sym[1])
    self.zoom_to(self.at(cs[0], cs[1] + 0.12), zoom=2.8, run_time=1.5,
                 added=[dim(formula[k], 0.2) for k in range(4)])
    mini = VGroup(arc_line(cs, 0.82, 0, th5, OLIVE, 34, 0.12), arc_line(cs, 0.82, 0, th5, OLIVE, 20, 0.25),
                  arc_line(cs, 0.82, 0, th5, OLIVE, 9))
    mini_bead = make_bead(cs, 0.82, th5, BLUE, size=0.06)
    self.play(Create(mini, lag_ratio=0), run_time=0.5)
    self.play(FadeIn(mini_bead, scale=0.3), run_time=0.2)
    self.until(16.6)

    # ------------------------------------------------------------ beat 5
    deg5, deg29 = math.degrees(th5), math.degrees(th29)
    t5 = MathTex(r"\cos\theta_5", r"=", r"\frac{%d}{2\sqrt{5}}" % a5, r",\quad", r"\theta_5", r"\approx",
                 r"%.1f^\circ" % deg5, font_size=40, color=INK)
    for k, col in ((0, OLIVE), (2, BLUE), (4, OLIVE), (6, OLIVE)):
        t5[k].set_color(col)
    t5.move_to(self.at(0, 3.1))
    self.caption(f"Prime five: {deg5:.1f} degrees. Prime 29: {deg29:.1f} degrees.", run_time=0.3)
    p5_label = MathTex(r"p=5", font_size=42, color=BLUE).move_to(polar(c2, r2 + 0.62, th5 + 0.13))
    self.pull_back(run_time=1.2, added=[
        FadeOut(formula), FadeOut(mini), FadeOut(mini_bead), FadeOut(bar), FadeOut(beam),
        FadeOut(ends), FadeOut(a5_label),
        Transform(half, make_half(c2, r2)), Transform(ang5, make_theta(c2, r2, th5, inner=1.5)),
        Transform(bead5, make_bead(c2, r2, th5, BLUE)),
        lab5.animate.move_to(polar(c2, 1.95, 0.72 * th5)),
        FadeIn(t5), FadeIn(p5_label)])
    ang29 = make_theta(c2, r2, th29, inner=1.0)
    bead29 = make_bead(c2, r2, th29, CORAL)
    p29_label = MathTex(r"p=29", r",\ ", r"\theta_{29}\approx %.1f^\circ" % deg29, font_size=42)
    p29_label[0].set_color(CORAL)
    p29_label[2].set_color(OLIVE)
    p29_label.next_to(polar(c2, r2, th29), RIGHT, buff=0.35).shift(UP * 0.25)
    self.play(FadeIn(ang29), FadeIn(bead29, shift=DOWN * 1.2), FadeIn(p29_label), run_time=0.45)
    self.until(19.2)

    # ------------------------------------------------------------ the hill
    def _rgb(color):
        return np.array(ManimColor(color).to_rgb(), dtype=float)

    r_in, r_out = 3.55, 4.85
    clock, sink = ValueTracker(0.0), ValueTracker(1.0)
    rake, pulse_c, pulse_b = ValueTracker(-1.0), ValueTracker(0.0), ValueTracker(0.0)
    CORALS = [_rgb(c) for c in ("#7a3f2c", "#d97757", "#f0b49c")]
    BLUES = [_rgb(c) for c in ("#2c4664", "#6a9bcc", "#b5cfe8")]
    GRAYS = [_rgb(c) for c in ("#4a4a4a", "#8c8a84", "#d8d6cc")]
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    lag = [rng.uniform(0.0, 0.5) for _ in count]

    def grown(i, t):
        x = min(max((t - 1.0 - lag[i]) / 3.6, 0.0), 1.0)
        return x * x * (3 - 2 * x)

    def mix(stops, x):
        x = min(max(x, 0.0), 1.0) * 2
        k = min(int(x), 1)
        return stops[k] + (x - k) * (stops[k + 1] - stops[k])

    hill = VGroup()
    specs = []  # (face, block, fraction low, fraction high, plan points, normal, stops, is_top)

    def add_block(i, low, high, stops, lift):
        a0, a1 = i * PI / 24, (i + 1) * PI / 24
        mid = (a0 + a1) / 2
        arcs = [a0, mid, a1]
        inner = [(r_in * math.cos(a), r_in * math.sin(a)) for a in arcs]
        outer = [(r_out * math.cos(a), r_out * math.sin(a)) for a in arcs]
        walls = [(inner, (-math.cos(mid), -math.sin(mid), 0)), (outer, (math.cos(mid), math.sin(mid), 0)),
                 ([inner[0], outer[0]], (math.sin(a0), -math.cos(a0), 0)),
                 ([inner[2], outer[2]], (-math.sin(a1), math.cos(a1), 0))]
        for plan, normal in walls:
            x = sum(p[0] for p in plan) / len(plan)
            y = sum(p[1] for p in plan) / len(plan)
            f = VMobject()
            f.set_points_as_corners([ORIGIN, RIGHT, UP, ORIGIN])
            key(f, x + c2[0], y + c2[1], lift)
            specs.append((f, i, low, high, plan, np.array(normal), stops, False))
            hill.add(f)
        f = VMobject()
        f.set_points_as_corners([ORIGIN, RIGHT, UP, ORIGIN])
        rm = (r_in + r_out) / 2
        key(f, rm * math.cos(mid) + c2[0], rm * math.sin(mid) + c2[1], lift)
        specs.append((f, i, high, high, inner + outer[::-1], np.array([0, 0, 1.0]), stops, True))
        hill.add(f)

    for i in range(24):
        if i == 12:  # theta = 90 degrees exactly: the errors that are zero
            cut = zero_errors / count[i]
            add_block(i, 0.0, cut, GRAYS, 0.0)
            add_block(i, cut, 1.0, BLUES, 0.02)
        else:
            add_block(i, 0.0, 1.0, CORALS if i < 12 else BLUES, 0.0)

    def _mid(plan):
        return (c2[0] + sum(q[0] for q in plan) / len(plan), c2[1] + sum(q[1] for q in plan) / len(plan))

    def draw_hill(_m):
        t, k = clock.get_value(), sink.get_value()
        op = min(1.0, t / 0.6) * min(1.0, k / 0.35)
        rk, pc, pb = rake.get_value(), pulse_c.get_value(), pulse_b.get_value()
        for f, i, lo, hi, plan, normal, stops, is_top in specs:
            h = max(unit * count[i] * grown(i, t) * k, 0.004)
            if is_top:
                pts = [self.at(c2[0] + x, c2[1] + y, h * hi) for x, y in plan]
            else:
                pts = ([self.at(c2[0] + x, c2[1] + y, h * lo) for x, y in plan]
                       + [self.at(c2[0] + x, c2[1] + y, h * hi) for x, y in plan[::-1]])
            f.set_points_as_corners(pts + [pts[0]])
            sweep = math.exp(-(((i + 0.5) / 24 - rk) / 0.075) ** 2)
            boost = pc if i < 12 else pb
            if is_top:
                shades = [0.74 + 0.2 * sweep]
            else:
                # dark at the floor, light at the rim: one gradient along the wall
                lit = max(0.0, float(np.dot(normal, light)))
                foot, rim = self.at(*_mid(plan), h * lo), self.at(*_mid(plan), h * hi + 0.001)
                f.get_gradient_start_and_end_points = lambda q=(foot, rim): q
                gain = min(1.0, 0.35 + h / 2.4)
                shades = [s + 0.26 * lit + 0.12 * sweep
                          for s in ((0.02, 0.20 * gain + 0.02, 0.36 * gain) if hi > 0.1 else (0.4, 0.45))]
            rows = []
            for s in shades:
                rgb = mix(stops, s + 0.12 * boost)
                rgb = np.clip(rgb * (1 + 0.28 * boost) + (0.16 * sweep if is_top else 0.0), 0, 1)
                rows.append([*rgb, op])
            f.fill_rgbas = np.array(rows)
            f.stroke_rgbas = np.array(rows)
            f.stroke_width = 0.8

    # rain: the first 200 good primes, each at its own angle
    rain = VGroup()
    drops = []
    for n, p in enumerate(good):
        a = theta_of(p)
        e = error_of(p)
        r = r2 + rng.uniform(-0.42, 0.42)
        x, y = c2[0] + r * math.cos(a), c2[1] + r * math.sin(a)
        color = CORAL if e > 0 else BLUE if e < 0 else GRAY
        d = Dot(ORIGIN, radius=0.075, color=color).rotate(60 * DEGREES, axis=RIGHT)
        d.set_stroke(color, width=7, opacity=0)
        key(d, x, y, 0.25)
        rain.add(d)
        drops.append((d, x, y, min(int(a / (PI / 24)), 23), 0.7 + 3.6 * n / len(good)))

    def draw_rain(_m):
        t = clock.get_value()
        for d, x, y, i, start in drops:
            u = (t - start) / 0.8
            h = unit * count[i] * grown(i, t)
            z = h + 0.08 + 6.0 * (1 - min(max(u, 0.0), 1.0) ** 2)
            o = 0.0 if u < 0 else 1.0 if u < 1 else max(0.0, 1 - (u - 1) / 0.3)
            d.move_to(self.at(x, y, z))
            d.set_fill(opacity=o)
            d.set_stroke(opacity=0.35 * o)

    # a floor that catches the light of the hill
    floor = VGroup()
    slate, back = _rgb("#27313b"), _rgb(BG)
    radii = [0, 1.0, 1.7, 2.3, 2.9, 3.5, 4.1, 4.7, 5.3, 5.9, 6.5, 7.1, 7.7, 8.3]
    for a, b in zip(radii, radii[1:]):
        for k in range(24):
            u0, u1 = k * TAU / 24, (k + 1) * TAU / 24
            um = (u0 + u1) / 2
            quad = [(a, u0), (b, u0), (b, um), (b, u1), (a, u1), (a, um), (a, u0)]
            f = VMobject().set_points_as_corners(
                [self.at(q * math.cos(u), -1.2 + q * math.sin(u), -0.03) for q, u in quad])
            x, y = (a + b) / 2 * math.cos((u0 + u1) / 2), -1.2 + (a + b) / 2 * math.sin((u0 + u1) / 2)
            fall = max(0.0, 1 - ((a + b) / 2 / 8.2) ** 2) ** 1.3
            phase = math.atan2(max(y - c2[1], 0.0), x - c2[0])
            near = math.exp(-((math.hypot(x - c2[0], y - c2[1]) - 3.4) / 1.3) ** 2) * math.sin(phase) ** 2
            side = 0.5 + 0.5 * math.tanh(x / 0.9)
            tint = side * CORALS[1] + (1 - side) * BLUES[1]
            rgb = back + (slate - back) * fall + 0.20 * near * tint
            f.set_fill(ManimColor(tuple(np.clip(rgb, 0, 1))), 1.0)
            f.set_stroke(ManimColor(tuple(np.clip(rgb, 0, 1))), 0.8, 1.0)
            floor.add(f)
    far(floor, 600)
    marks = VGroup(*[Line(polar(c2, 0.5, k * PI / 24), polar(c2, r_in, k * PI / 24)).set_stroke(GRAY, 1.2, 0.22)
                     for k in range(25)])
    for a, s in ((0, r"0^\circ"), (90, r"90^\circ"), (180, r"180^\circ")):
        q = {0: (3.05, -1.74), 90: (0, 0.85), 180: (-2.9, -1.74)}[a]
        marks.add(*MathTex(s, font_size=48, color=OLIVE).move_to(self.at(*q)).set_stroke(OLIVE, 1).family_members_with_points())
    signs = VGroup(MathTex(r"a_p>0", font_size=54, color=CORAL).move_to(self.at(1.65, -1.05)),
                   MathTex(r"a_p<0", font_size=54, color=BLUE).move_to(self.at(-1.65, -1.05)))
    ground = VGroup(marks, signs)
    far(ground, 400)

    # ------------------------------------------------------------ beat 6
    tag = Text("37a1, primes below 60000, computed for this film", font_size=20, color=GRAY)
    tag.to_corner(UR, buff=0.35)
    tag = VGroup(Rectangle(width=tag.width + 0.24, height=tag.height + 0.2, stroke_width=0,
                           fill_color=BG, fill_opacity=0.9).move_to(tag), tag)
    self.caption(f"{total} primes fall into 24 equal groups of angles.", run_time=0.3,
                 added=[FadeOut(t5), FadeOut(p5_label), FadeOut(p29_label), FadeOut(lab5)])
    hill.add_updater(draw_hill, call_updater=True)
    rain.add_updater(draw_rain, call_updater=True)
    self.add(hill, rain)
    self.fixed(tag)
    self.cam(center=self.at(0, 0, 1.85), phi=60, theta=-71, zoom=0.77, run_time=2.0, added=[
        FadeIn(floor), FadeIn(ground, rate_func=squish_rate_func(smooth, 0.4, 1.0)), FadeIn(tag),
        *[FadeOut(m, rate_func=squish_rate_func(smooth, 0.0, 0.4)) for m in (ang5, ang29, bead5, bead29)],
        self.deck.animate.set_stroke(opacity=0.0),
        clock.animate(rate_func=linear).set_value(2.0)])
    self.orbit(-0.03)
    self.play(clock.animate(rate_func=linear).set_value(5.4), run_time=3.2)
    self.until(24.8)

    # ------------------------------------------------------------ beat 7
    rain.clear_updaters()
    self.remove(rain)
    self.orbit(-0.1)
    self.caption("Few errors reach their limit. Most angles stand in the middle.")
    self.play(rake.animate(rate_func=linear).set_value(1.25), run_time=3.2)
    self.until(28.8)

    # ------------------------------------------------------------ beat 8
    r_t = 4.95

    def law(a):
        return self.at(c2[0] + r_t * math.cos(a), c2[1] + r_t * math.sin(a),
                       unit * total / 12 * math.sin(a) ** 2 + 0.02)

    tube = glow_tube(law, (0.0, PI), color=INK, radius=0.05, samples=60, sides=5)
    for f in tube.core:
        q = f.get_center() - self.S
        key(f, q[0], q[1], 0.0)
    full = [h.copy() for h in tube.halo]
    cores = list(tube.core)

    def draw_law(_m, a):
        for h, whole in zip(tube.halo, full):
            h.pointwise_become_partial(whole, 0, max(a, 0.001))
        for n, f in enumerate(cores):
            f.set_opacity(1.0 if n < a * len(cores) else 0.0)

    draw_law(None, 0.0)
    self.orbit(-0.025)
    law_tex = MathTex(r"\frac{2}{\pi}", r"\sin^2", r"\theta", font_size=46, color=INK)
    law_tex[0].set_color(GRAY)
    law_tex[2].set_color(OLIVE)
    note = Text("known before this paper", font_size=20, color=GRAY).next_to(law_tex, RIGHT, buff=0.4)
    body = VGroup(law_tex, note)
    body.move_to(ORIGIN).shift(RIGHT * (tag.get_left()[0] - 0.6 - body.get_right()[0]))
    self.caption("A smooth law, known before this paper: Sato-Tate.")
    self.card(body, run_time=0.5)
    self.add(tube)
    self.play(UpdateFromAlphaFunc(tube, draw_law), run_time=2.2)
    self.until(33.2)

    # ------------------------------------------------------------ beat 9
    self.orbit(-0.03)
    self.card(None, run_time=0.3)
    self.caption("Balanced on average. But how well do the errors cancel?")
    self.play(pulse_c.animate(rate_func=there_and_back).set_value(1.0), run_time=1.0)
    self.play(pulse_b.animate(rate_func=there_and_back).set_value(1.0), run_time=1.0)
    self.until(36.4)

    # ------------------------------------------------------------ beat 10
    self.caption("One bead and its angle travel on.", run_time=0.3)
    c3, r3 = (0.0, -1.2), 2.6
    last = VGroup(make_theta(c3, r3, th5, inner=0.8), make_bead(c3, r3, th5, BLUE),
                  MathTex(r"\theta_5", font_size=46, color=OLIVE).move_to(polar(c3, 1.25, 0.42 * th5)))
    late = squish_rate_func(smooth, 0.4, 1.0)
    self.pull_back(run_time=1.8, added=[
        sink.animate.set_value(0.0),
        FadeOut(tube, rate_func=squish_rate_func(smooth, 0, 0.4)),
        FadeOut(floor), FadeOut(ground, rate_func=squish_rate_func(smooth, 0, 0.4)), FadeOut(tag), FadeOut(half),
        self.deck.animate.set_stroke(opacity=0.35),
        FadeIn(last, scale=r2 / r3, shift=UP * 0.6, rate_func=late)])
    hill.clear_updaters()
    self.remove(hill)
    self.until(38.8)


# ----------------------------------------------------------------------
# Act 4: All the errors build one landscape (38 s)
# ----------------------------------------------------------------------
def act_04(self):
    rng = random.Random(4)
    at = self.at
    SLATE = ["#07090c", "#1a222b", "#3f4d5a", "#93a1ad"]

    # ------------------------------------------------------------ mathematics
    def ap_of(p):
        if p == 2:
            return -2
        if p == 37:
            return -1
        x = np.arange(p, dtype=np.int64)
        sq = -np.ones(p, int)
        sq[(x * x) % p] = 1
        sq[0] = 0
        return -int(sq[(4 * x ** 3 - 4 * x + 1) % p].sum())

    def power_errors(p, top=3):
        s = [2, ap_of(p)]
        while len(s) <= top:
            s.append(s[1] * s[-1] - p * s[-2])
        return s[1:top + 1]

    PRIMES = [p for p in range(2, 32) if all(p % q for q in range(2, p))]
    ZEROS = [5.0032, 6.8704, 8.0144, 9.9332, 10.7752]
    A37 = [1, -2, -3, 2, -2, 6, -1, 0, 6, 4, -5, -6, -2, 2, 6, -4, 0, -12, 0, -4,
           3, 10, 2, 0, -1, 4, -9, -2, 6, -12, -4, 8, 15, 0, 2, 12, -1, 0, 6, 0]

    n = np.arange(1, 41)
    b = np.array(A37) / np.sqrt(n)
    w = np.linspace(0, 3.2, 801)
    xx = np.outer(np.exp(w), n) / np.sqrt(37)
    th = (b * 2 * np.sqrt(xx) * np.exp(-2 * np.pi * xx)).sum(axis=1)
    q = np.ones(801)
    q[1:-1:2] = 4
    q[2:-1:2] = 2
    g = th * q * (w[1] - w[0]) / 3
    memo = {}

    def H(r, t):
        key = (round(float(r), 6), round(float(t), 6))
        if key not in memo:
            u = r - 0.5 + 1j * t
            lam = ((np.exp(u * w) - np.exp((1 - u) * w)) * g).sum()
            memo[key] = float(np.log1p(4 * abs(lam) * np.exp(np.pi * abs(t) / 2)))
        return memo[key]

    def ground(r, t, lift=0.0):
        return at(4.2 * (r - 1), 1.5 * (t - 7.7), 1.05 * H(r, t) - 3.0 + lift)

    def knot(u, K):
        k = min(int(u), len(K) - 2)
        s = u - k
        s = s - 0.9 * np.sin(2 * np.pi * s) / (2 * np.pi)
        return K[k] + (K[k + 1] - K[k]) * s

    def tone(value):
        return CORAL if value > 0 else BLUE if value < 0 else GRAY

    # ------------------------------------------------------------ helpers
    def part_rate(a, z):
        return squish_rate_func(smooth, a, z)

    def cap_in(text):
        old = self._caption_out()
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        group = VGroup(plate, words).to_edge(DOWN, buff=0.35)
        self._cap = self.fixed(group)
        return [FadeOut(m.mobject, rate_func=part_rate(0, 0.2)) for m in old] + [
            FadeIn(group, rate_func=part_rate(0.2 if old else 0.0, 0.45))]

    def card_group(body):
        if body.width > 11.5:
            body.scale_to_fit_width(11.5)
        plate = SurroundingRectangle(body, buff=0.16, stroke_color=GRAY, stroke_width=1,
                                     fill_color=BG, fill_opacity=1.0)
        return self.fixed(VGroup(plate, body).to_edge(UP, buff=0.28))

    def card_in(body, a=0.3, z=0.6):
        old = self._card_out()
        group = card_group(body)
        self._card = group
        return [FadeOut(m.mobject, rate_func=part_rate(0, a)) for m in old] + [
            FadeIn(group, rate_func=part_rate(a, z))]

    tag_now = [None]

    def tag_in(text, a=0.3, z=0.6):
        out = []
        if tag_now[0] is not None:
            out.append(FadeOut(tag_now[0], rate_func=part_rate(0, a)))
        tag_now[0] = None
        if text:
            words = Text(text, font_size=20, color=GRAY)
            plate = Rectangle(width=words.width + 0.2, height=words.height + 0.2, stroke_width=0,
                              fill_color=BG, fill_opacity=0.65)
            group = VGroup(plate, words)
            group.to_edge(RIGHT, buff=0.25)
            group.set_y(1.95)
            tag_now[0] = self.fixed(group)
            out.append(FadeIn(group, rate_func=part_rate(a, z)))
        return out

    back = np.array(ManimColor(BG).to_rgb())

    def sink(mob, k, **kw):
        """Faces stay opaque and lose light: k = 1 is the full colour."""
        for f in mob.family_members_with_points():
            if not hasattr(f, "full_rgb"):
                f.full_rgb = np.array(f.get_fill_color().to_rgb())

        def apply(m):
            for f in m.family_members_with_points():
                c = ManimColor(tuple(back + k * (f.full_rgb - back)))
                f.set_fill(c)
                f.set_stroke(c)
            return m
        return ApplyFunction(apply, mob, **kw)

    # Direction of the camera in the views of the canyon (phi 38 to 54).
    to_camera = np.array([0.12, -0.70, 0.70])

    def in_front(mob, by):
        """Depth-sort the faces of ``mob`` as if they were ``by`` units nearer to the camera."""
        for f in mob.family_members_with_points():
            if f.shade_in_3d:
                f.z_index_group = Dot(f.get_center() + by * to_camera)
        return mob

    def ball(centre, radius, color, res=(8, 5)):
        c = np.array(centre)
        return lit_surface(
            lambda u, v: c + radius * np.array([np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v)]),
            (0, TAU), (0.02, PI - 0.02), colors=(color,), resolution=res)

    # ------------------------------------------------------------ sky and floor
    ph = 38 * DEGREES
    away = np.array([0, np.sin(ph), -np.cos(ph)])
    up = np.array([0, np.cos(ph), np.sin(ph)])
    stars = VGroup()
    while len(stars) < 120:
        d, sx, sy = rng.uniform(8, 16), rng.uniform(-21, 21), rng.uniform(-13, 13)
        pos = d * away + sx * RIGHT + sy * up
        fx, fy = pos[:2] * 20 / (20 - pos[2])
        behind_text = (-2.4 < fx < 6.8 and -1.0 < fy < 1.3) or (-6.6 < fx < -3.9 and abs(fy) > 2.1)
        if pos[2] > -2.5 or behind_text:
            continue
        s = Dot(self.S + pos, radius=rng.uniform(0.02, 0.06), color=INK,
                fill_opacity=rng.uniform(0.15, 0.6))
        s.rotate(ph, axis=RIGHT)
        s.set_shade_in_3d(True)
        s.self_lit = True
        stars.add(s)

    deep = Dot(self.S + 17 * away)
    haze = VGroup()
    for k in range(8):
        e = Ellipse(width=38 - 3.6 * k, height=21 - 2.1 * k, stroke_width=0,
                    fill_color="#40506a", fill_opacity=0.042)
        e.rotate(ph, axis=RIGHT).move_to(self.S + 11 * away)
        haze.add(e)
    for k in range(8):
        e = Ellipse(width=26 - 2.4 * k, height=19 - 1.8 * k, stroke_width=0,
                    fill_color="#5b7083", fill_opacity=0.042)
        e.move_to(at(0, -1.5, -3.8))
        haze.add(e)
    for e in haze:
        e.set_shade_in_3d(True)
        e.self_lit = True
        e.z_index_group = deep

    # ============================================================ beat 1
    theta5 = math.acos(ap_of(5) / (2 * math.sqrt(5)))
    R1 = 0.95
    c1 = at(0, -0.42)
    rail = Arc(radius=R1, start_angle=0, angle=PI, arc_center=c1, color=GRAY,
               stroke_width=2, stroke_opacity=0.5)
    arc = Arc(radius=R1, start_angle=0, angle=theta5, arc_center=c1, color=OLIVE, stroke_width=6)
    p1 = c1 + R1 * np.array([math.cos(theta5), math.sin(theta5), 0])
    ray = Line(c1, p1, color=OLIVE, stroke_width=4)
    halo = VGroup(*[Dot(p1, radius=r, color=BLUE, fill_opacity=o)
                    for r, o in ((0.42, 0.07), (0.32, 0.12), (0.22, 0.22))])
    bead = VGroup(rail, arc, ray, halo, Dot(p1, radius=0.13, color=BLUE))
    rows = VGroup(Text("All the errors", font_size=72, color=INK, weight=BOLD),
                  Text("build one landscape", font_size=72, color=INK, weight=BOLD))
    rows[0].move_to(UP * 1.75)
    rows[1].move_to(DOWN * 1.55)
    self.fixed(rows)
    bead.save_state()
    _scale = 0.45
    for m in bead.family_members_with_points():
        m.set_fill(opacity=m.get_fill_opacity() * _scale)
        m.set_stroke(opacity=m.get_stroke_opacity() * _scale)
    self.play(FadeIn(stars), FadeIn(bead), FadeIn(rows), run_time=0.6)
    self.wait(1.6)
    self.play(FadeOut(rows), Restore(bead), run_time=0.6)
    self.until(4.8)

    # ============================================================ beat 2
    a5 = ap_of(5)
    root = complex(a5 / 2, math.sqrt(5 - a5 * a5 / 4))      # sqrt(5) e^{i theta_5}
    O2 = np.array([-4.0, 0.25, 0.0])
    K2 = 1.2

    def plane(zc):
        return at(*(O2 + K2 * np.array([zc.real, zc.imag, 0])))

    axes = VGroup(Line(plane(-2.1), plane(1.5)), Line(plane(-2.25j), plane(2.25j)))
    for k in (-2, -1, 1):
        axes.add(Line(plane(complex(k, -0.07)), plane(complex(k, 0.07))))
    for k in (-2, -1, 1, 2):
        axes.add(Line(plane(complex(-0.07, k)), plane(complex(0.07, k))))
    axes.set_stroke(GRAY, width=2, opacity=0.45)

    def arrow(zc):
        body = Arrow(plane(0), plane(zc), buff=0, color=OLIVE, stroke_width=8,
                     max_tip_length_to_length_ratio=0.14, max_stroke_width_to_length_ratio=10)
        shine = VGroup(*[Line(plane(0), plane(0.9 * zc), color=OLIVE, stroke_width=wd, stroke_opacity=op)
                         for wd, op in ((18, 0.2), (34, 0.09))])
        return VGroup(shine, body)

    up_arrow, down_arrow = arrow(root), arrow(root.conjugate())
    re, im = int(round(root.real)), int(round(root.imag))
    up_lab = MathTex(r"\pi_5", "=", f"{re}+{im}i", font_size=36, color=INK)
    dn_lab = MathTex(r"\bar\pi_5", "=", f"{re}-{im}i", font_size=36, color=INK)
    for lab in (up_lab, dn_lab):
        lab[0].set_color(OLIVE)
    up_lab.next_to(plane(root), UP, buff=0.16)
    dn_lab.next_to(plane(root.conjugate()), DOWN, buff=0.16)

    local = MathTex(r"1-a_pX+pX^2", "=", r"(1-\pi_pX)", r"(1-\bar\pi_pX)", font_size=48, color=INK)
    local[0].set_color(CORAL)
    local[2].set_color(OLIVE)
    local[3].set_color(OLIVE)
    local.move_to(at(2.1, 0.6))
    note = MathTex(r"\pi_p\ \text{is a complex number, not }3.14159", font_size=34, color=GRAY)
    note.next_to(local, DOWN, buff=0.6)

    shift2 = plane(0) - c1
    self.caption("The prime five becomes two arrows and one small factor.", run_time=0.7,
                 added=[bead.animate.shift(shift2), FadeIn(axes)])
    self.play(Write(local[0]), run_time=0.8)
    self.play(GrowArrow(up_arrow[1]), GrowFromPoint(up_arrow[0], plane(0)), FadeIn(up_lab),
              FadeOut(bead, scale=1.6), FadeIn(local[1]), Write(local[2]), run_time=0.75)
    self.play(GrowArrow(down_arrow[1]), GrowFromPoint(down_arrow[0], plane(0)), FadeIn(dn_lab),
              Write(local[3]), run_time=0.75)
    self.play(FadeIn(note), run_time=0.4)

    # -------- build the world while the picture rests
    def link(i, p):
        c = np.array([-5.0 + i, -6.4, -0.4])
        tilt = 0.3 if i % 2 == 0 else 1.41
        ct, st = math.cos(tilt), math.sin(tilt)

        def f(u, v):
            rad = 0.62 + 0.14 * math.cos(v)
            x, y, z = rad * math.cos(u), rad * math.sin(u), 0.14 * math.sin(v)
            return at(c[0] + x, c[1] + y * ct - z * st, c[2] + y * st + z * ct)
        return lit_surface(f, (0, TAU), (0, TAU), colors=(tone(ap_of(p)),), resolution=(18, 6))

    chain = VGroup(*[link(i, p) for i, p in enumerate(PRIMES)])

    NU, NV, NS = 30, 76, 4
    Kt = [4.0] + ZEROS + [11.4]
    full = lit_surface(lambda u, v: ground(knot(u, [0, 1, 2]), knot(v, Kt)),
                       (0, 2), (0, 6), colors=SLATE, resolution=(NU, NV))
    mist = np.array(ManimColor("#141b22").to_rgb())
    slices = [VGroup() for _ in range(NS)]
    for idx, f in enumerate(list(full)):
        far = np.clip((f.get_center()[1] - self.S[1] + 1.0) / 6.5, 0, 1)
        col = np.array(f.get_fill_color().to_rgb())
        c = ManimColor(tuple(col + 0.5 * far * (mist - col)))
        f.set_fill(c)
        f.set_stroke(c)
        slices[(idx % NV) * NS // NV].add(f)
    terrain = VGroup(*slices)

    def pit_ring(t0):
        """A closed level ring just above the highest ground along it, never cut by a saddle."""
        def on(a):
            return 1 + 0.12 * np.cos(a), t0 + 0.16 * np.sin(a)
        level = max(ground(*on(a))[2] for a in np.linspace(0, TAU, 24, endpoint=False)) + 0.08

        def f(a):
            r, t = on(a)
            return np.array([*ground(r, t)[:2], level])
        return in_front(glow_tube(f, (0, TAU), color=INK, radius=0.035, samples=24, sides=4, halo=False), 14)

    rings = VGroup(*[pit_ring(t0) for t0 in ZEROS])
    self.until(9.0)

    # ============================================================ beat 3
    euler = MathTex("L(E,s)", "=", r"\prod_{p\,\nmid N}",
                    r"\left(1-a_p\,p^{-s}+p^{1-2s}\right)^{-1}",
                    r"\prod_{p\,\mid N}", r"\left(1-a_p\,p^{-s}\right)^{-1}",
                    font_size=36, color=INK)
    third = at(-3, -6.4, -0.4)
    self.cam(center=at(0, -0.15, 0), phi=54, theta=-92, zoom=0.43, run_time=2.0, added=[
        FadeOut(dn_lab, rate_func=part_rate(0, 0.18)),
        FadeOut(VGroup(axes, up_arrow, down_arrow, up_lab, local), target_position=third,
                scale=0.08, rate_func=part_rate(0.05, 0.8)),
        FadeOut(note, rate_func=part_rate(0, 0.3)),
        self.deck.animate(rate_func=part_rate(0, 0.4)).set_stroke(opacity=0),
        FadeIn(haze),
        FadeIn(chain[2], scale=0.3, rate_func=part_rate(0.7, 0.95)),
        FadeIn(slices[0], shift=OUT * 0.8, rate_func=part_rate(0.12, 0.7)),
        FadeIn(chain[0], shift=IN * 1.3, rate_func=part_rate(0.75, 1.0)),
        FadeIn(chain[1], shift=IN * 1.3, rate_func=part_rate(0.8, 1.0)),
        *cap_in("One link for each prime. Together they make one function."),
        *card_in(euler, 0.2, 0.55),
        *tag_in("assembly is schematic", 0.2, 0.55)])
    self.orbit(0.009)
    self.play(LaggedStart(*[FadeIn(m, shift=IN * 1.3) for m in chain[3:]], lag_ratio=0.35),
              LaggedStart(*[FadeIn(s, shift=OUT * 0.8) for s in slices[1:]], lag_ratio=0.5),
              run_time=2.2)
    self.add(terrain, chain)
    self.play(LaggedStart(*[FadeIn(r) for r in rings], lag_ratio=0.2), run_time=0.5)
    self.add(rings)
    self.until(13.8)

    # ============================================================ beat 4
    self.orbit(0.012)
    completed = MathTex(r"\Lambda(E,s)", "=", r"\left(\frac{\sqrt N}{2\pi}\right)^s",
                        r"\Gamma(s)", r"\,L(E,s)", font_size=36, color=INK)
    completed[2].set_color(GRAY)
    completed[3].set_color(GRAY)
    old_card = self._card
    new_card = card_group(completed)
    plate2 = new_card[0]
    self.remove(old_card)
    plate2.set_fill(opacity=0).set_stroke(opacity=0)
    self.add(old_card[0], *euler[1:], plate2, euler[0])
    self.play(
        FadeOut(old_card[0], rate_func=part_rate(0, 0.6)),
        *[FadeOut(m, rate_func=part_rate(0, 0.4)) for m in euler[1:]],
        plate2.animate.set_fill(opacity=1.0).set_stroke(opacity=1),
        euler[0].animate.move_to(completed[4]),
        sink(chain, 0.35),
        *cap_in("The height comes from this. Two gray factors complete it."),
        *tag_in("computed for this film, log scale"),
        run_time=1.2)
    self.remove(euler[0])
    self.add(completed[4])
    self.play(FadeIn(completed[0]), FadeIn(completed[1]), run_time=0.4)
    self.play(FadeIn(completed[2], shift=DOWN * 0.3), run_time=0.4)
    self.play(FadeIn(completed[3], shift=DOWN * 0.3), run_time=0.4)
    self.add(new_card)
    self._card = new_card
    self.until(17.6)

    # ============================================================ beat 5
    line = glow_tube(lambda y: at(0, y, 1.6), (-5.5, 5.5), color=GOLD, radius=0.04,
                     samples=30, sides=6)
    in_front(line, 28)          # the line stands above the rings
    sheet = VGroup()
    TOP = 3.3
    for k in range(11):
        y0, y1 = -5.5 + k, -4.5 + k
        f = VMobject(shade_in_3d=True)
        f.set_points_as_corners([at(0, y0, 1.6), at(0, y1, 1.6), at(0, y1, TOP), at(0, y0, TOP), at(0, y0, 1.6)])
        f.set_fill(GOLD, opacity=0.25).set_stroke(GOLD, width=0, opacity=0)
        rim = Line(at(0, y0, TOP), at(0, y1, TOP)).set_stroke(GOLD, width=2.5, opacity=0.8)
        rim.set_shade_in_3d(True)
        f.self_lit = rim.self_lit = True
        sheet.add(f, rim)
    in_front(sheet, 28)
    sheet.save_state()
    sheet.stretch(0.01, 2, about_point=at(0, 0, 1.6))
    mirror = MathTex(r"\Lambda(E,s)", "=", r"\pm", r"\Lambda(E,2-s)", font_size=42, color=INK)
    mirror[2].set_color(GRAY)
    source = Text("known: Wiles; Taylor-Wiles; Breuil-Conrad-Diamond-Taylor", font_size=22, color=GRAY)
    mirror_body = VGroup(mirror, source).arrange(DOWN, buff=0.18)

    def slope(sign, t=8.97):
        c = VMobject().set_points_smoothly(
            [ground(1 + sign * r, t, 0.12) for r in np.linspace(0.04, 0.97, 24)])
        c.set_cap_style(CapStyleType.ROUND)
        return VGroup(c.copy().set_stroke(INK, width=26, opacity=0.14),
                      c.copy().set_stroke(INK, width=13, opacity=0.35),
                      c.copy().set_stroke(INK, width=5, opacity=1.0))

    # Seen from theta = -90 the sheet is edge-on and vanishes: stand a little to the right.
    self.cam(center=at(0, 0.6, 0.4), phi=42, theta=-70, zoom=0.42, run_time=1.8, added=[
        FadeOut(chain, rate_func=part_rate(0, 0.4)),
        FadeIn(line, rate_func=part_rate(0.3, 0.7)),
        Restore(sheet, rate_func=part_rate(0.5, 1.0)),
        *cap_in("Known through modularity: left and right mirror each other."),
        *card_in(mirror_body)])
    self.orbit(0.015)
    self.play(*[ShowPassingFlash(c, time_width=0.45) for s in (1, -1) for c in slope(s)],
              run_time=1.3, rate_func=linear)
    self.until(21.4)

    # ============================================================ beat 6
    def ghost(sign):
        dashes = VGroup()
        for k in range(9):
            a0 = TAU * k / 9
            dashes.add(glow_tube(
                lambda a: ground(1 + sign * (0.357 + 0.12 * np.cos(a)), 7.4 + 0.3 * np.sin(a), 0.2),
                (a0, a0 + 0.62 * TAU / 9), color=INK, radius=0.045, samples=4, sides=4, halo=False))
        for f in dashes.family_members_with_points():
            f.set_fill(opacity=0.7).set_stroke(opacity=0.7)
        return dashes

    ghost_r, ghost_l = ghost(1), ghost(-1)
    self.cam(phi=38, theta=-74, zoom=0.41, run_time=1.0, added=[
        *cap_in("A pit on the right would have a partner on the left."),
        *tag_in("hypothetical")])
    self.orbit(0.015)
    self.play(FadeIn(ghost_r, scale=0.2, rate_func=part_rate(0, 0.7)),
              FadeIn(ghost_l, scale=0.2, rate_func=part_rate(0.3, 1.0)), run_time=1.0)
    self.until(25.4)

    # ============================================================ beat 7
    self.play(*cap_in("So it is enough to exclude the right side."),
              sheet.animate(rate_func=there_and_back).set_fill(opacity=0.6), run_time=0.9)
    self.play(FadeOut(ghost_r, scale=0.2, rate_func=part_rate(0, 0.7)),
              FadeOut(ghost_l, scale=0.2, rate_func=part_rate(0.3, 1.0)),
              *tag_in("computed for this film, log scale", 0.5, 1.0), run_time=0.7)
    self.until(28.0)

    # ============================================================ beat 8
    beads, info = VGroup(), []
    for i, p in enumerate(PRIMES):
        for j, s in enumerate(power_errors(p)):
            m = ball(at(-5 + i, -6.2, 0.2 + 0.45 * j), 0.20 - 0.04 * j, tone(s),
                     ((10, 6), (9, 5), (8, 5))[j])
            beads.add(m)
            info.append((p ** (j + 1), s / p ** ((j + 1) / 2)))
    stacks = [VGroup(*beads[3 * i:3 * i + 3]) for i in range(len(PRIMES))]
    needles = VGroup(*[glow_tube(lambda z, t0=t0: at(0, 1.5 * (t0 - 7.7), z), (-1.0, 3.2), color=GOLD,
                                 radius=0.05, samples=14, sides=6) for t0 in ZEROS])
    for m in needles:
        for h in m.halo:
            h.set_cap_style(CapStyleType.ROUND)
    for f in chain.family_members_with_points():
        f.set_fill(ManimColor(tuple(f.full_rgb))).set_stroke(ManimColor(tuple(f.full_rgb)))
    needles.save_state()
    needles.stretch(0.01, 2, about_point=at(0, 0, -1.0))
    logder = MathTex(r"-\frac{L'}{L}(E,1+z)", "=", r"\sum_p\sum_{j\ge1}", r"\frac{\log p}{p^j}",
                     "a_{p,j}", r"e^{-zj\log p}", font_size=36, color=INK)
    for k, c in ((0, GOLD), (3, GRAY), (4, CORAL), (5, GRAY)):
        logder[k].set_color(c)
    self.cam(center=at(0, -0.6, 0.2), phi=54, theta=-80, zoom=0.42, run_time=1.8, added=[
        FadeOut(sheet, rate_func=part_rate(0, 0.4)), FadeOut(line, rate_func=part_rate(0, 0.4)),
        FadeOut(rings, rate_func=part_rate(0.2, 0.7)),
        sink(terrain, 0.45), FadeIn(chain, rate_func=part_rate(0.5, 1.0)),
        *cap_in("The product becomes a sum. The pits become needles."),
        *card_in(logder), *tag_in("needles cut off at the top")])
    self.orbit(0.03)
    spark = VGroup(*[Dot(at(-6.2, -6.4, 0), radius=r, color=INK, fill_opacity=o) for r, o in
                     ((1.1, 0.05), (0.85, 0.07), (0.62, 0.10), (0.42, 0.16), (0.24, 0.35), (0.12, 0.9))])
    spark.rotate(54 * DEGREES, axis=RIGHT)

    def run_spark(m, a):
        m.move_to(at(-6.2 + 12.4 * a, -6.4, 0))
        for d, o in zip(m, (0.05, 0.07, 0.10, 0.16, 0.35, 0.9)):
            d.set_fill(opacity=o * min(1, 8 * a, 8 * (1 - a)))

    self.add(needles)
    self.play(UpdateFromAlphaFunc(spark, run_spark, rate_func=linear, remover=True),
              LaggedStart(*[FadeOut(c, scale=0.6) for c in chain], lag_ratio=0.3),
              LaggedStart(*[FadeIn(s, scale=0.2) for s in stacks], lag_ratio=0.3),
              Restore(needles, rate_func=part_rate(0.25, 0.9)),
              run_time=1.6)
    self.remove(chain)
    self.add(beads)
    self.until(32.4)

    # ============================================================ beat 9
    self.orbit(0.08)
    shine = self.fixed(glow(logder[4], CORAL, widths=((3, 0.35), (8, 0.15), (16, 0.06))))
    swollen = beads.copy()
    for m in swollen:
        m.scale(1.15)
    self.play(*cap_in("Each bead is one prime power and its error."),
              *[logder[k].animate.set_opacity(0.4) for k in (0, 1, 2, 3, 5)],
              FadeIn(shine), run_time=0.8)
    self._card.add(shine)
    self.add(self._card)
    self.play(Transform(beads, swollen, rate_func=there_and_back), run_time=1.0)
    self.until(34.6)

    # ============================================================ beat 10
    order = sorted(range(len(info)), key=lambda k: info[k][0])
    axis = Line(at(-6.6, 0), at(6.6, 0)).set_stroke(GRAY, width=2, opacity=0.5)
    moves, stems = [], VGroup()
    for place, k in enumerate(order):
        x = -6.24 + 0.39 * place
        moves.append(beads[k].animate.move_to(at(x, 0)))
        size = info[k][1]
        if size:
            tip = at(x, 1.15 * size)
            for wd, op in ((14, 0.16), (5, 0.95)):
                stems.add(Line(at(x, 0), tip).set_stroke(tone(size), width=wd, opacity=op))
    for m in (axis, stems):
        m.set_shade_in_3d(True)
        for f in m.family_members_with_points():
            f.self_lit = True
    stems.save_state()
    stems.stretch(0.01, 1, about_point=at())
    stems.set_stroke(opacity=0)
    self.add(stems)
    self.pull_back(run_time=1.7, added=[
        FadeOut(terrain, rate_func=part_rate(0, 0.5)), FadeOut(needles, rate_func=part_rate(0, 0.4)),
        FadeOut(haze, rate_func=part_rate(0.2, 0.8)),
        *[FadeOut(m.mobject, rate_func=part_rate(0, 0.3)) for m in self._card_out()],
        *tag_in(None), *cap_in("A long row of errors, some up, some down."),
        *moves, FadeIn(axis, rate_func=part_rate(0.6, 1.0)),
        Restore(stems, rate_func=part_rate(0.6, 1.0)),
        self.deck.animate.set_stroke(opacity=0.35)])
    self.until(36.7)


# ----------------------------------------------------------------------
# Act 5: Add the errors in a sliding window (43 s)
# ----------------------------------------------------------------------
def act_05(self):
    H = 0.3                      # half width of the window
    D_END = 10.5                 # end of the data
    SLATE = "#3f4d5a"
    FLOOR = ("#1b222a", "#27313b")
    WALL = ("#4a4a4a", "#8c8a84", "#d8d6cc")
    rng = random.Random(5)

    # ------------------------------------------------------------ ap_fn
    def primes_to(n):
        sieve = np.ones(n + 1, dtype=bool)
        sieve[:2] = False
        for q in range(2, int(n ** 0.5) + 1):
            if sieve[q]:
                sieve[q * q::q] = False
        return [int(q) for q in np.nonzero(sieve)[0]]

    def ap_fn(p):
        """a_p of 37a1: y^2 + y = x^3 - x."""
        if p == 2:
            return -2
        if p == 37:
            return -1
        x = np.arange(p, dtype=np.int64)
        chi = -np.ones(p, dtype=np.int64)
        chi[(x * x) % p] = 1
        chi[0] = 0
        return -int(chi[(4 * x * x * x - 4 * x + 1) % p].sum())

    def power_errors(p, a, top):
        """[(j, a_{p,j})] for p^j <= top."""
        out, j, prev, cur = [], 1, 2, a
        while p ** j <= top:
            out.append((j, (-1) ** j if p == 37 else cur))
            prev, cur = cur, a * cur - p * prev
            j += 1
        return out

    TOP = int(math.exp(D_END + H))
    table = []                   # (log of the prime power, p, j, a_{p,j})
    for p in primes_to(TOP):
        for j, e in power_errors(p, ap_fn(p), TOP):
            table.append((j * math.log(p), p, j, e))
    table.sort()

    # ------------------------------------------------------------ sum_fn
    logs = np.array([r[0] for r in table])
    c_real = np.array([math.log(p) / p ** j * e for _, p, j, e in table])
    c_abs = np.array([math.log(p) / p ** j * 2 * p ** (j / 2) for _, p, j, _ in table])
    grid = np.linspace(0.0, D_END, 1051)

    def window(coeffs):
        out = np.zeros(len(grid))
        for i, d in enumerate(grid):
            a, b = np.searchsorted(logs, [d - H, d + H])
            out[i] = float((coeffs[a:b] * np.maximum(H - np.abs(d - logs[a:b]), 0)).sum())
        return out

    S_grid, U_grid = window(c_real), window(c_abs)
    s_fn = lambda d: float(np.interp(d, grid, S_grid))
    u_fn = lambda d: float(np.interp(d, grid, U_grid))
    assert abs(s_fn(D_END) - 0.255) < 0.001 and abs(u_fn(D_END) - 34.39) < 0.01
    assert abs(S_grid.min() + 0.613) < 0.001

    # ------------------------------------------------------------ small helpers
    def lit(mob):
        """Depth-sorted, in its own colour."""
        for x in mob.get_family():
            x.set_shade_in_3d(True)
            x.self_lit = True
        return mob

    def stash(mob):
        for x in mob.family_members_with_points():
            x.op0 = (x.get_fill_opacity(), x.get_stroke_opacity())
        return mob

    def level(mob, k):
        for x in mob.family_members_with_points():
            x.set_fill(opacity=x.op0[0] * k)
            x.set_stroke(opacity=x.op0[1] * k)
        return mob

    back = np.array(ManimColor(BG).to_rgb())

    def keep(mob):
        """Remember the full light of every part, for tint()."""
        for x in mob.family_members_with_points():
            x.rgb0 = (x.fill_rgbas.copy(), x.stroke_rgbas.copy())
        return mob

    def tint(mob, k):
        """Light at level k: solid parts sink into the dark (or glow, k > 1), halos thin out."""
        for x in mob.family_members_with_points():
            for name, base in zip(("fill_rgbas", "stroke_rgbas"), x.rgb0):
                c = base.copy()
                if c[0, 3] > 0.9:
                    c[:, :3] = c[:, :3] * min(k, 1.0) + back * (1 - min(k, 1.0))
                    c[:, :3] += (1 - c[:, :3]) * max(k - 1.0, 0.0)
                else:
                    c[:, 3] = np.clip(c[:, 3] * k, 0, 1)
                setattr(x, name, c)
        return mob

    def orb(point, r, color, tilt=0.0):
        """A lit bead with a soft halo; it faces a camera at the angle phi = tilt."""
        col = ManimColor(color)
        ball = VGroup()
        for s, o in ((3.0, 0.05), (2.4, 0.07), (1.9, 0.10), (1.45, 0.16)):
            ball.add(Circle(radius=s * r, stroke_width=0, fill_color=col, fill_opacity=o))
        for s in range(6):
            shade = interpolate_color(col.interpolate(ManimColor(BG), 0.1), col.interpolate(WHITE, 0.7), s / 5)
            ball.add(Circle(radius=r * (1 - 0.17 * s), stroke_width=0, fill_color=shade, fill_opacity=1.0)
                     .shift(np.array([-0.07, 0.08, 0]) * s * r))
        for s, c in enumerate(ball):
            c.shift(OUT * 0.002 * s)
        return ball.rotate(tilt * DEGREES, axis=RIGHT, about_point=ORIGIN).shift(point)

    def ground(xs, ys, z, res, middle, spread):
        """A lit slate floor: a pool of light that falls off to the dark at the edges."""
        def pool(q):
            dx, dy = (q[0] - self.S[0] - middle[0]) / spread[0], (q[1] - middle[1]) / spread[1]
            return math.exp(-dx * dx - dy * dy)
        return lit_surface(lambda u, v: self.at(u, v, z), xs, ys, colors=(*FLOOR, SLATE, "#566675"),
                           resolution=res, value=pool)

    def orient(mob):
        self.add_fixed_orientation_mobjects(mob)
        self.remove(mob)
        return mob

    def cap(text, T):
        """Caption animations that ride inside a camera move of T seconds."""
        old = self._caption_out()
        for a in old:
            a.set_rate_func(squish_rate_func(smooth, 0.0, 0.3 / T))
        words = Text(text, slant=ITALIC, font_size=30, color=INK)
        if words.width > 13.0:
            words.scale_to_fit_width(13.0)
        plate = Rectangle(width=words.width + 0.3, height=words.height + 0.3, stroke_width=0,
                          fill_color=BG, fill_opacity=0.8)
        new = self.fixed(VGroup(plate, words).to_edge(DOWN, buff=0.35))
        self._cap = new
        lo = 0.3 / T if old else 0.0
        return old + [FadeIn(new, rate_func=squish_rate_func(smooth, lo, lo + 0.4 / T))]

    tag_now = [None]

    def tag(text, T=0.6):
        anims = []
        if tag_now[0] is not None:
            anims.append(FadeOut(tag_now[0], rate_func=squish_rate_func(smooth, 0, min(0.5, 0.3 / T))))
        tag_now[0] = None
        if text:
            words = Text(text, font_size=22, color=GRAY)
            plate = Rectangle(width=words.width + 0.24, height=words.height + 0.2, stroke_width=0,
                              fill_color=BG, fill_opacity=0.7)
            new = self.fixed(VGroup(plate, words).to_corner(UR, buff=0.35))
            tag_now[0] = new
            lo = min(0.5, 0.3 / T)
            anims.append(FadeIn(new, rate_func=squish_rate_func(smooth, lo, min(1.0, lo + 0.4 / T))))
        return anims

    def sign_color(v):
        return CORAL if v > 0 else BLUE if v < 0 else GRAY

    # ------------------------------------------------------------ sky
    TILT = 66 * DEGREES
    ahead = np.array([0, math.sin(TILT), -math.cos(TILT)])      # the view axis of the set pieces
    above = np.array([0, math.cos(TILT), math.sin(TILT)])

    def star(q, r, o, tilt):
        dots = [(1.0, o)]
        if r > 0.05:             # the bright ones shine
            dots = [(4.4, 0.05), (3.4, 0.06), (2.6, 0.09), (1.8, 0.16), (1.0, 1.0)]
        for s, a in dots:
            stars.add(Dot(ORIGIN, radius=s * r, color=INK, fill_opacity=a).rotate(tilt, axis=RIGHT).shift(q))

    stars = VGroup()
    for i in range(230):         # behind the subject in the tilted views; half of them in a bright band
        x = rng.uniform(-19, 19)
        v = 1.5 + 0.22 * x + rng.gauss(0, 1.5) if i % 2 else rng.uniform(-10, 11)
        r = rng.uniform(0.055, 0.075) if i % 11 == 0 else rng.uniform(0.018, 0.045)
        star(self.S + RIGHT * x + above * v + ahead * rng.uniform(10.5, 15), r, rng.uniform(0.3, 0.95), TILT)
    for i in range(130):         # under the floor in the top-down views; quiet behind the formula
        x, y = rng.uniform(-11.5, 11.5), rng.uniform(-6.6, 6.6)
        r = rng.uniform(0.055, 0.075) if i % 10 == 0 else rng.uniform(0.018, 0.045)
        quiet = -4.4 < y < 4.2 and abs(x) < 10.2
        star(self.at(x, y, rng.uniform(-13, -10)), min(r, 0.032) if quiet else r,
             rng.uniform(0.15, 0.4) if quiet else rng.uniform(0.3, 0.9), 0.0)
    lit(stars)
    haze = VGroup()              # opaque rings, so that the soft light has no grey bands
    n_ring = 52
    for i in range(n_ring):
        w = 1.0 - i / n_ring
        shine = smooth(i / (n_ring - 1))
        far = Ellipse(width=58 * w, height=22 * w, stroke_width=0, fill_opacity=1,
                      fill_color=interpolate_color(ManimColor(BG), ManimColor("#37444f"), shine))
        haze.add(far.rotate(TILT, axis=RIGHT).shift(self.S + ahead * (17.5 - 0.01 * i) + above * 0.6))
        low = Ellipse(width=44 * w, height=22 * w, stroke_width=0, fill_opacity=1,
                      fill_color=interpolate_color(ManimColor(BG), ManimColor("#2b3640"), shine))
        haze.add(low.shift(self.at(0, 0, -14.5 + 0.01 * i)))
    lit(haze)

    # ============================================================ beat 1: headline
    small = [q for q in primes_to(31)]
    row = []
    for p in small:
        for j, e in power_errors(p, ap_fn(p), p ** 3):
            row.append((j * math.log(p), p, j, e))
    row.sort()
    beads = VGroup()
    for i, (d, p, j, e) in enumerate(row):
        r = {1: 0.20, 2: 0.16, 3: 0.12}[j]
        beads.add(orb(self.at((i - (len(row) - 1) / 2) * 0.4, 0, 0.02), r, sign_color(e)))
    keep(beads)
    tint(beads, 0.7)
    line1 = Text("Add the errors", font_size=72, color=INK, weight=BOLD).move_to(UP * 1.35)
    line2 = Text("in a sliding window", font_size=72, color=INK, weight=BOLD).move_to(DOWN * 1.35)
    head = self.fixed(VGroup(line1, line2))
    self.play(FadeIn(haze), FadeIn(stars), FadeIn(beads), FadeIn(head), run_time=0.6)
    self.wait(1.6)
    self.play(FadeOut(head), ApplyFunction(lambda m: tint(m, 1.0), beads), run_time=0.6)
    self.until(4.8)

    # ============================================================ beat 2: the posts
    XK, ZK = 2.4, 2.2            # units for one step of log p, and for one unit of height
    D_RUN = 7.2
    X = lambda d: XK * (d - D_RUN / 2)
    strip = lit_surface(lambda u, v: self.at(X(u), v, 0.0), (0, D_RUN), (-0.3, 0.3),
                        colors=(SLATE, "#93a1ad"), resolution=(36, 2), value=lambda q: q[1])
    rail = lit(VGroup(*[Line(self.at(X(0.1 * i), -0.3, 0.01), self.at(X(0.1 * i + 0.1), -0.3, 0.01),
                             stroke_width=w, color=INK, stroke_opacity=o)
                        for w, o in ((11, 0.16), (3, 1.0)) for i in range(72)]))
    shown = [(d, p, j, e, ZK * math.log(p) / p ** j * e) for d, p, j, e in table if d <= D_RUN]
    shown = [r for r in shown if abs(r[4]) >= 0.01]
    posts, pools = VGroup(), VGroup()
    post_d = []
    heights = {}
    Z_FLOOR = -2.8
    for d, p, j, e, z in shown:
        base, tip, col = self.at(X(d), 0, 0), self.at(X(d), 0, z), sign_color(e)
        if d < 4.8:              # a solid post; it is as thick as the room beside it allows
            gap = min(abs(d - r[0]) for r in shown if r[0] != d and r[4] * z > 0)
            rad = min(0.13, max(0.035, 0.45 * XK * gap), 0.42 * XK * d * math.exp(-d))
            post = VGroup(
                VGroup(*[Line(base, tip, stroke_width=w * (0.4 + 5 * rad), color=col, stroke_opacity=o)
                         for w, o in ((30, 0.15), (52, 0.07), (80, 0.035))]),
                glow_tube(lambda t, b=base, zz=z: b + OUT * zz * t, (0, 1), color=col, radius=rad,
                          samples=1, sides=8 if d < 3.2 else 6, halo=False).core,
                lit(orb(tip, 1.25 * rad, col, tilt=68)))
            post.orb = post[2]
            if j == 1:
                heights[p] = z
            for s, o in ((1.0, 0.10), (0.65, 0.12), (0.35, 0.16)):   # its light on the floor
                pools.add(Ellipse(width=8 * rad * s, height=9 * rad * s, stroke_width=0, fill_color=col,
                                  fill_opacity=o * rad / 0.13).shift(self.at(X(d), 0, Z_FLOOR) - 0.4 * ahead))
        else:
            w = 5.0 - 2.2 * (d - 4.8) / (D_RUN - 4.8)
            post = VGroup(lit(Line(base, tip, stroke_width=3.2 * w, color=col, stroke_opacity=0.16)),
                          lit(Line(base, tip, stroke_width=w, color=ManimColor(col).interpolate(WHITE, 0.12))))
            post.orb = None
        post.root = base
        posts.add(post)
        post_d.append(d)
    keep(posts)
    lit(pools)
    plain = ground((-15, 15), (-5.4, 9), Z_FLOOR, (30, 12), (0, 2.0), (11.0, 7.0))
    labels = VGroup()
    for p in (2, 3, 5, 7, 11, 13):
        n = Text(str(p), font_size=36, color=INK)
        labels.add(n.move_to(self.at(X(math.log(p)), -0.3, 0.42 if heights[p] < 0 else -0.46)))
    axis_name = VGroup(*[MathTex(r"\log p", font_size=48, color=INK).move_to(self.at(x, -0.3, -0.6))
                         for x in (X(0.2), X(D_RUN) + 0.1)])
    for m in (*labels, *axis_name):
        orient(m)

    moves = []
    for ball, (d, p, j, e) in zip(beads, row):
        if d <= D_RUN:
            moves.append(ball.animate(rate_func=squish_rate_func(smooth, 0.0, 0.7))
                         .rotate(68 * DEGREES, axis=RIGHT).scale(0.6).move_to(self.at(X(d), 0, 0.1)))
        else:
            moves.append(FadeOut(ball, shift=RIGHT * 2, rate_func=squish_rate_func(smooth, 0.0, 0.5)))
    self.cam(center=self.at(X(2.8), 0, -0.4), phi=68, theta=-101, zoom=1.12, run_time=1.7,
             added=[*moves, FadeIn(strip), FadeIn(rail), FadeIn(plain), self.deck.animate.set_stroke(opacity=0),
                    *cap("Every prime power stands on the axis log p.", 1.7), *tag("37a1, computed for this film", 1.7)])
    self.cam(center=self.at(X(2.25), 0, -0.45), theta=-98, zoom=1.3, run_time=1.8, rate_func=linear,
             added=[LaggedStart(*[GrowFromPoint(q, q.root, rate_func=smooth) for q in posts], lag_ratio=0.025),
                    FadeOut(beads, rate_func=squish_rate_func(smooth, 0.3, 1.0)), FadeIn(pools),
                    *[FadeIn(m, rate_func=squish_rate_func(smooth, 0.4, 0.8)) for m in (*labels, *axis_name)]])
    self.remove(beads, *beads, *posts)
    self.add(posts)
    self.until(8.6)

    # ============================================================ beat 3: the tent
    D = ValueTracker(1.0)
    base_level = ValueTracker(1.0)
    hw = XK * H
    TZ = 1.95
    roof = VGroup(lit(Polygon(*[self.at(X(1) + a * hw, b, 0.02) for a, b in ((-1, -1.1), (1, -1.1), (1, 1.1), (-1, 1.1))],
                              stroke_width=0, fill_color=INK, fill_opacity=0.14)))
    for s in (-1, 1):
        for i in range(4):
            y0, y1 = -1.1 + 0.55 * i, -0.55 + 0.55 * i
            face = Polygon(self.at(X(1) + s * hw, y0, 0), self.at(X(1), y0, TZ), self.at(X(1), y1, TZ),
                           self.at(X(1) + s * hw, y1, 0), stroke_width=0, fill_color=INK,
                           fill_opacity=0.36 if s < 0 else 0.24)
            roof.add(lit(face))
    ridge = VGroup(*[Line(self.at(X(1), -1.1, TZ), self.at(X(1), 1.1, TZ), color=INK, stroke_width=w, stroke_opacity=o)
                     for w, o in ((5, 1), (14, 0.28), (32, 0.12), (56, 0.05))])
    gable = VGroup(*[VMobject().set_points_as_corners(
        [self.at(X(1) - hw, y, 0), self.at(X(1), y, TZ), self.at(X(1) + hw, y, 0)])
        .set_stroke(INK, width=w, opacity=o)
        for y, w, o in ((-1.1, 5, 1.0), (-1.1, 14, 0.22), (-1.1, 32, 0.09), (1.1, 2.5, 0.5))])
    tent = stash(VGroup(roof, ridge, gable))
    tent.d_now = 1.0

    def carry(m):
        d = D.get_value()
        m.shift(RIGHT * (X(d) - X(m.d_now)))
        m.d_now = d

    def light_posts(m):
        b, d = base_level.get_value(), D.get_value()
        for q, dq in zip(m, post_d):
            k = b + (1.25 - b) * max(0.0, 1 - abs(d - dq) / H)
            if abs(k - getattr(q, "k", 1.0)) > 1e-4:
                tint(q, k)
                q.k = k

    # The total inside the tent, on a small fixed gauge.
    gx, gy, gs = -6.35, 2.9, 1.6
    gauge_line = Line([gx, gy - 0.7 * gs, 0], [gx, gy + 0.45 * gs, 0], color=GRAY, stroke_width=2.5)
    gauge_zero = Line([gx - 0.32, gy, 0], [gx + 0.32, gy, 0], color=INK, stroke_width=3)
    gauge_text = Text("total in the tent", font_size=26, color=INK).next_to([gx + 0.35, gy, 0], RIGHT, buff=0.08)
    bar = Rectangle(width=0.3, height=0.3, stroke_width=0, fill_color=BLUE, fill_opacity=1)

    def fill_bar(m):
        v = s_fn(D.get_value())
        t = v if abs(v) > 0.004 else 0.004
        m.set_points_as_corners([[gx - 0.2, gy, 0], [gx + 0.2, gy, 0], [gx + 0.2, gy + gs * t, 0],
                                 [gx - 0.2, gy + gs * t, 0], [gx - 0.2, gy, 0]])
        m.set_fill(sign_color(v))

    fill_bar(bar)
    gauge_plate = Rectangle(width=gauge_text.get_right()[0] + 0.12 + 6.85, height=1.15 * gs + 0.24, stroke_width=0,
                            fill_color=BG, fill_opacity=0.66)
    gauge_plate.move_to([(gauge_text.get_right()[0] + 0.12 - 6.85) / 2, gauge_line.get_center()[1], 0])
    meter = self.fixed(VGroup(gauge_plate, gauge_line, bar, gauge_zero, gauge_text))
    posts.add_updater(light_posts)
    self.cam(center=self.at(X(1.45), 0, -0.45), zoom=1.4, theta=-97, run_time=0.6,
             added=[FadeIn(tent), FadeIn(meter), base_level.animate.set_value(0.6),
                    *cap("A tent slides along and adds the errors inside it.", 0.6)])
    tent.add_updater(carry)
    bar.add_updater(fill_bar)
    self.cam(center=self.at(X(5.6), 0, -0.45), theta=-93, run_time=3.2,
             added=[D.animate(rate_func=lambda t: smooth(t) ** 1.25).set_value(6.0)])
    for m in (tent, bar, posts):
        m.clear_updaters()
    self.until(12.6)

    # ============================================================ beat 4: the formula
    run = VGroup(strip, rail, posts, tent)
    stash(strip)
    stash(rail)

    def lay_down(m):
        m.rotate(-PI / 2, axis=RIGHT, about_point=self.S)
        m.stretch(0.66, 0, about_point=self.S)
        m.stretch(0.48, 1, about_point=self.S)
        m.shift(DOWN * 1.5)
        for q in m[2]:
            if q.orb is not None:
                q[2].stretch(0.66 / 0.48, 1)
            tint(q, 0.55 * getattr(q, "k", 1.0) + 0.4)
        for part, k in ((m[0], 0.3), (m[1], 0.6), (m[3], 0.6)):
            level(part, k)
        return m

    self.remove(strip, rail, posts, tent)
    self.add(run)
    F = MathTex(r"S_h(d)", r"=", r"\sum_p\sum_{j\ge1}", r"\frac{\log p}{p^j}", r"a_{p,j}",
                r"(h-|d-j\log p|)_+", font_size=60, color=INK)
    F.scale_to_fit_width(11.8).move_to(self.at(0, 1.35, 0))
    F[3].set_color(GRAY)
    F[4].set_color(CORAL)
    note = Text("h = 0.3 in this film", font_size=26, color=GRAY).move_to(self.at(0, -0.12, 0))
    shine4 = glow(F[4], CORAL, widths=((7, 0.28), (16, 0.12), (28, 0.05)))
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.2,
             added=[ApplyFunction(lay_down, run), FadeOut(meter),
                    *[FadeOut(m, rate_func=squish_rate_func(smooth, 0, 0.6)) for m in (plain, pools)],
                    *[FadeOut(m, rate_func=squish_rate_func(smooth, 0, 0.4)) for m in (*labels, *axis_name)],
                    self.deck.animate.set_stroke(opacity=0.35),
                    *cap("The errors, their small weights, and the tent.", 1.2), *tag(None, 1.2)])
    self.play(Write(F[4]), run_time=0.55)
    self.play(Write(F[3]), FadeIn(shine4), run_time=0.5)
    self.play(Write(F[5]), run_time=0.65)
    self.play(Write(F[2]), FadeIn(note), run_time=0.5)
    self.play(Write(F[0]), Write(F[1]), run_time=0.5)
    self.until(17.0)

    # ============================================================ beat 5: zoom on the tent factor
    cx, top = F[5].get_center()[0], F[5].get_top()[1]
    y0 = top + 0.22
    hat_pts = [np.array([cx + a, y0 + b, 0]) for a, b in ((-1.9, 0), (-0.75, 0), (0, 0.75), (0.75, 0), (1.9, 0))]
    hat = VMobject().set_points_as_corners(hat_pts).set_stroke(INK, width=5)
    hat_glow = VGroup(*[hat.copy().set_stroke(INK, width=w, opacity=o) for w, o in ((14, 0.2), (28, 0.08))])
    hat_fill = Polygon(*hat_pts[1:4], stroke_width=0, fill_color=INK, fill_opacity=0.16)
    rest = [F[i] for i in (0, 1, 2, 3, 4)]
    self.zoom_to(np.array([cx, F[5].get_center()[1] + 0.32, 0]), zoom=2.4, run_time=1.2,
                 added=[*[dim(m, 0.2) for m in rest], dim(note, 0.0), FadeOut(shine4),
                        *cap("Full weight in the middle, nothing outside.", 1.2)])
    self.play(Create(hat), run_time=0.7)
    self.play(FadeIn(hat_glow), FadeIn(hat_fill), run_time=0.4)
    self.until(19.6)

    # ============================================================ beat 6: pull back
    halo0 = glow(F[0], INK)
    self.pull_back(run_time=1.0, added=[dim(F[0], 1.0), dim(F[1], 0.6), *[dim(m, 0.4) for m in (F[2], F[3], F[4])],
                                        dim(F[5], 0.4), dim(note, 1.0), FadeIn(halo0),
                                        FadeOut(hat), FadeOut(hat_glow), FadeOut(hat_fill),
                                        *cap("One number for each place of the window.", 1.0)])
    self.wait(0.2)
    self.play(*[FadeOut(F[i]) for i in range(6)], FadeOut(halo0), FadeOut(note), FadeOut(run), run_time=0.4)

    # ============================================================ beat 7: the cliff and the thread
    K = 4.6 / u_fn(D_END)
    X2 = lambda d: 1.12 * (d - 5.25)
    YT = -1.4
    N_U = 50
    STEP = 0.05                  # length in d of one piece of the thread
    cliff = lit_surface(
        lambda d, v: self.at(X2(d), 0.2 + 3.0 * v, K * u_fn(d) * (3 * v * v - 2 * v ** 3)),
        (0, D_END), (0, 1), colors=WALL, resolution=(N_U, 12), value=lambda q: max(q[2], 0.0) ** 0.7)
    for f in cliff:              # more light at the foot of the wall, and no burnt-out top
        for c in (f.fill_rgbas, f.stroke_rgbas):
            c[:, :3] = np.clip(0.09 + 0.84 * c[:, :3], 0, 1)

    def polyline(pts, color, w, o):
        line = VMobject(joint_type=LineJointType.ROUND).set_points_as_corners(pts)
        return line.set_fill(opacity=0).set_stroke(color, width=w, opacity=o)

    crest = VGroup()             # a bright edge along the top of the wall
    for i in range(0, N_U, 5):
        pts = [self.at(X2(D_END * k / N_U), 3.2, K * u_fn(D_END * k / N_U)) for k in range(i, i + 6)]
        crest.add(VGroup(*[polyline(pts, WALL[2], w, o) for w, o in ((30, 0.06), (18, 0.09), (9, 0.18), (3.5, 1.0))]))
        crest[-1].d1 = D_END * (i + 5) / N_U
    floor = ground((-9.5, 9.5), (-5, 5.5), -0.4, (26, 14), (0.5, -0.8), (7.5, 4.2))

    def make_thread(scale):
        # The same tube in both colours; each short piece takes the colour of its sign.
        n = int(round(D_END / STEP))
        up, down = (glow_tube(lambda d: self.at(X2(d), YT, scale * s_fn(d)), (0, D_END), color=c, radius=0.05,
                              samples=n, sides=4, halo=False).core for c in (CORAL, BLUE))
        sign = [s_fn((i + 0.5) * STEP) > 0 for i in range(n)]
        pieces = VGroup(*[VGroup(*(up if sign[i] else down)[4 * i:4 * i + 4]) for i in range(n)])
        shine, start = VGroup(), 0
        for i in range(1, n + 1):            # one halo for each stretch of one sign, just behind the tube
            if i == n or sign[i] != sign[start]:
                pts = [self.at(X2(k * STEP), YT, scale * s_fn(k * STEP)) + 0.12 * ahead for k in range(start, i + 1)]
                shine.add(lit(VGroup(*[polyline(pts, CORAL if sign[start] else BLUE, w, o)
                                       for w, o in ((40, 0.06), (28, 0.10), (17, 0.20))])))
                shine[-1].d1 = i * STEP
                start = i
        return VGroup(pieces, shine)

    thread = make_thread(K)
    axis = VGroup()
    x_a, x_b = X2(0) - 0.3, X2(D_END) + 9.0
    n_seg = 40
    for i in range(n_seg):
        a, b = x_a + (x_b - x_a) * i / n_seg, x_a + (x_b - x_a) * (i + 1) / n_seg
        fade = 1.0 if b < X2(D_END) else 1.0 - 0.8 * (b - X2(D_END)) / 9.0
        axis.add(Line(self.at(a, YT, 0), self.at(b, YT, 0), stroke_width=2, color=GRAY, stroke_opacity=0.9 * fade))
    lit(axis)
    ticks = VGroup()
    for d in (0, 2, 4, 6, 8, 10):
        ticks.add(Text(str(d), font_size=24, color=GRAY).move_to(self.at(X2(d), YT - 0.65, 0)))
    ticks.add(MathTex("d", font_size=40, color=GRAY).move_to(self.at(X2(D_END) + 0.5, YT - 0.65, 0)))
    for m in ticks:
        orient(m)
    keep(stash(cliff))
    keep(stash(crest))
    stash(thread)
    front = ValueTracker(0.0)

    def grow_cliff(m):
        g = front.get_value()
        for f in m:
            k = float(np.clip((g - (f.u_index + 0.5) * D_END / N_U) / 0.35 + 0.5, 0, 1))
            f.set_fill(opacity=k).set_stroke(opacity=k)

    def grow_thread(m):
        g = front.get_value()
        for i, piece in enumerate(m[0]):
            level(piece, 1.0 if g >= STEP * (i + 1) - 1e-6 else 0.0)
        for run_halo in m[1]:
            level(run_halo, float(np.clip((g - run_halo.d1) / 0.35, 0, 1)))

    def grow_crest(m):
        g = front.get_value()
        for piece in m:
            level(piece, float(np.clip((g - piece.d1) / 0.35, 0, 1)))

    cliff.add_updater(grow_cliff, call_updater=True)
    crest.add_updater(grow_crest, call_updater=True)
    thread.add_updater(grow_thread, call_updater=True)
    self.add(cliff, crest, thread)

    env = MathTex(r"\text{about }", r"2h^2", r"e^{d/2}", font_size=42, color=GRAY)
    env_plate = SurroundingRectangle(env, buff=0.2, stroke_color=GRAY, stroke_width=1,
                                     fill_color=BG, fill_opacity=0.85)
    env_card = self.fixed(VGroup(env_plate, env).to_corner(UL, buff=0.35))
    self.cam(center=self.at(0, 0, 1.85), phi=66, theta=-106, zoom=0.74, run_time=1.9,
             added=[FadeIn(floor), FadeIn(axis), self.deck.animate.set_stroke(opacity=0),
                    front.animate(rate_func=squish_rate_func(rate_functions.ease_in_sine, 0.15, 1.0)).set_value(5.0),
                    *[FadeIn(m, rate_func=squish_rate_func(smooth, 0.5, 1)) for m in ticks],
                    *cap("If nothing cancelled, the sum would climb like this cliff.", 1.9),
                    *tag("37a1, computed for this film", 1.9)])
    self.cam(theta=-104, run_time=2.8, rate_func=linear,
             added=[front.animate(rate_func=rate_functions.ease_out_sine).set_value(D_END + 0.4),
                    FadeIn(env_card, rate_func=squish_rate_func(smooth, 0.25, 0.5))])
    for m in (cliff, crest, thread):
        m.clear_updaters()
    level(cliff, 1.0)
    level(crest, 1.0)
    level(thread, 1.0)
    self.orbit(0.05)
    self.until(26.4)

    # ============================================================ beat 8: the two numbers
    xe = X2(D_END) + 0.62
    u_end, s_end = u_fn(D_END), s_fn(D_END)
    gauge = VGroup(
        Line(self.at(xe, 3.2, 0), self.at(xe, 3.2, K * u_end), color=GRAY, stroke_width=2.5),
        Line(self.at(xe, 3.2, 0), self.at(xe, YT, 0), color=GRAY, stroke_width=1.5, stroke_opacity=0.6),
        Line(self.at(xe - 0.55, 3.2, K * u_end), self.at(xe + 0.15, 3.2, K * u_end), color=GRAY, stroke_width=2.5))
    top_num = orient(Text(f"{u_end:.2f}", font_size=34, color=GRAY).move_to(self.at(xe + 1.15, 3.2, K * u_end)))
    foot_num = orient(Text(f"{s_end:.3f}", font_size=34, color=CORAL).move_to(self.at(xe + 0.75, YT, 0.5)))
    self.orbit(0.08)
    self.caption(f"At {D_END} the cliff stands at {u_end:.2f}. The real sum is {s_end:.3f}.", run_time=0.7,
                 added=[FadeOut(env_card), Create(gauge), FadeIn(top_num), FadeIn(foot_num)])
    self.until(29.6)

    # ============================================================ beat 9: magnified
    MAG = 12
    z_scale = MAG * K
    big, true_size = make_thread(z_scale), thread.copy()
    rx = X2(5.5) - 2.75
    ruler = VGroup(Line(self.at(rx, YT, -0.7 * z_scale), self.at(rx, YT, 0.4 * z_scale), color=GRAY, stroke_width=2.5))
    ruler_nums = []
    for v in (0.3, 0.0, -0.3, -0.6):
        ruler.add(Line(self.at(rx - 0.05, YT, v * z_scale), self.at(rx + 0.05, YT, v * z_scale),
                       color=GRAY, stroke_width=2.5))
        if v:                    # the axis itself marks zero
            t = Text(f"{v:.1f}", font_size=26, color=GRAY)
            ruler_nums.append(orient(t.move_to(self.at(rx - 0.24, YT, v * z_scale))))
    self.cam(center=self.at(X2(5.5), YT, -0.2), phi=62, theta=-92, zoom=2.2, run_time=1.6,
             added=[FadeOut(gauge), FadeOut(top_num), FadeOut(foot_num), *[FadeOut(m) for m in ticks],
                    ApplyFunction(lambda m: tint(m, 0.3), cliff), ApplyFunction(lambda m: tint(m, 0.3), crest),
                    floor.animate.shift(IN * 1.05),
                    *cap("Magnified: the real sum is small, but it is not zero.", 1.6)])
    self.play(Transform(thread, big), FadeIn(ruler), *[FadeIn(m) for m in ruler_nums],
              *tag(f"height magnified {MAG} times", 0.6), run_time=0.6)
    step = RIGHT * (X2(8.5) - X2(5.5))
    self.cam(center=self.at(X2(8.5), YT, -0.2), theta=-90, run_time=1.8,
             added=[ruler.animate.shift(step), *[m.animate.shift(step) for m in ruler_nums]])
    self.until(33.8)

    # ============================================================ beat 10: the bound, as stated
    self.play(Transform(thread, true_size), FadeOut(ruler), *[FadeOut(m) for m in ruler_nums],
              *tag(None, 0.5), run_time=0.5)
    late = tag("37a1, computed for this film", 1.5)      # it comes when the peak has left that corner
    late[-1].set_rate_func(squish_rate_func(smooth, 0.75, 1.0))
    self.cam(center=self.at(0, 0, 1.8), phi=62, theta=-100, zoom=0.76, run_time=1.5,
             added=[ApplyFunction(lambda m: tint(m, 1.0), cliff), ApplyFunction(lambda m: tint(m, 1.0), crest), *late,
                    floor.animate.shift(OUT * 1.05), *[FadeIn(m) for m in ticks],
                    *cap("The paper states: this sum stays bounded, for every d.", 1.5)])
    bound = MathTex(r"S_h(d)", r"=", r"O_{E,h}(1)", font_size=56, color=INK)
    bound[2].set_opacity(0)
    self.orbit(0.05)
    self.card(bound, run_time=0.4)
    self.play(bound[2].animate.set_opacity(1), run_time=0.4)
    self.until(37.6)

    # ============================================================ beat 11: the data stop here
    self.cam(center=self.at(1.5, 0, 1.8), theta=-97, run_time=1.5,
             added=[*self._card_out(), *cap("Our numbers stop here. A finite table proves nothing.", 1.5)])
    self.orbit(0.04)
    self.until(40.0)

    # ============================================================ beat 12: carry the flat curve
    def lay_thread(m):
        m.rotate(-PI / 2, axis=RIGHT, about_point=self.at(0, YT, 0))
        return m.shift(UP * (-YT))

    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.5,
             added=[FadeOut(cliff, rate_func=squish_rate_func(smooth, 0, 0.6)),
                    FadeOut(crest, rate_func=squish_rate_func(smooth, 0, 0.4)),
                    FadeOut(floor, rate_func=squish_rate_func(smooth, 0, 0.6)),
                    FadeOut(axis, rate_func=squish_rate_func(smooth, 0, 0.4)),
                    *[FadeOut(m, rate_func=squish_rate_func(smooth, 0, 0.4)) for m in ticks],
                    ApplyFunction(lay_thread, thread), self.deck.animate.set_stroke(opacity=0.35),
                    *cap("Keep hold of the flat curve.", 1.5), *tag(None, 1.5)])
    self.until(41.7)


# ----------------------------------------------------------------------
# Act 6: A stray pit would make the sum grow (34 s)
# ----------------------------------------------------------------------
def act_06(self):
    # ================================================================ the data
    H = 0.3          # half width of the window
    T0 = 5.0032      # height of the first pit of 37a1 above s = 1
    DMAX = 0.25      # the hypothetical shift to the right
    rng = random.Random(6)

    def prime_powers(top):
        """Sorted logs of the prime powers up to ``top`` and their terms in S_h."""
        sieve = np.ones(top + 1, dtype=bool)
        sieve[:2] = False
        for q in range(2, int(math.isqrt(top)) + 1):
            if sieve[q]:
                sieve[q * q::q] = False
        logs, terms = [], []
        for p in (int(q) for q in np.nonzero(sieve)[0]):
            if p == 2:
                a = -2
            elif p == 37:
                a = -1
            else:
                x = np.arange(p, dtype=np.int64)
                chi = -np.ones(p, dtype=np.int64)
                chi[(x * x) % p] = 1
                chi[0] = 0
                a = -int(chi[(4 * ((x * x) % p) * x - 4 * x + 1) % p].sum())
            before, now, j, q = 2, a, 1, p
            while q <= top:
                logs.append(j * math.log(p))
                terms.append(math.log(p) / q * now)
                before, now = now, (-now if p == 37 else a * now - p * before)
                j, q = j + 1, q * p
        order = np.argsort(logs)
        return np.array(logs)[order], np.array(terms)[order]

    LOGS, TERMS = prime_powers(int(math.exp(10.32)))

    def window_sum(d):
        i, k = np.searchsorted(LOGS, [d - H, d + H])
        return float((TERMS[i:k] * np.maximum(H - np.abs(d - LOGS[i:k]), 0)).sum())

    # Two rows of the supplied table: a wrong point count stops the render.
    assert abs(window_sum(5.0) - 0.045) < 0.001 and abs(window_sum(6.5) + 0.269) < 0.001

    def wave(d, delta):
        """Exact term of a zero 1 + r (with its conjugate) in S_h(d)."""
        r = delta + 1j * T0
        return -2 * np.real((2 * np.sinh(H * r / 2) / r) ** 2 * np.exp(r * d))

    # ================================================================ face tools
    LIGHT = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    THIRDS = np.array([0, 1 / 3, 2 / 3, 1.0])

    def rgb(c):
        return np.array(ManimColor(c).to_rgb(), dtype=float)

    def ramp(colors, t):
        stops = np.array([rgb(c) for c in colors])
        x = np.clip(t, 0, 1) * (len(stops) - 1)
        i = np.minimum(x.astype(int), len(stops) - 2)
        return stops[i] + (x - i)[:, None] * (stops[i + 1] - stops[i])

    def blank_faces(n):
        g = VGroup()
        for _ in range(n):
            f = VMobject(shade_in_3d=True)
            f.set_points_as_corners([ORIGIN, RIGHT, UR, UP, ORIGIN])
            f.set_fill(INK, opacity=1).set_stroke(INK, width=0.7, opacity=1)
            f.self_lit = True
            g.add(f)
        return g

    def quads(grid):
        """(m, n, 3) grid of points to (faces, 4, 3) corners."""
        return np.stack([grid[:-1, :-1], grid[1:, :-1], grid[1:, 1:], grid[:-1, 1:]],
                        axis=2).reshape(-1, 4, 3)

    def paint(group, corners, base, opacity=1.0, extra=None):
        closed = np.concatenate([corners, corners[:, :1]], axis=1)
        a, b = closed[:, :-1, None, :], closed[:, 1:, None, :]
        pts = (a + (b - a) * THIRDS[None, None, :, None]).reshape(len(corners), 16, 3)
        n = np.cross(corners[:, 2] - corners[:, 0], corners[:, 3] - corners[:, 1])
        lit = np.abs(n @ LIGHT) / np.maximum(np.linalg.norm(n, axis=1), 1e-9)
        col = base * (1.2 * (0.42 + 0.58 * lit))[:, None] + 0.2 * (lit ** 12)[:, None]
        if extra is not None:
            col = col + extra
        rgba = np.concatenate([np.clip(col, 0, 1), np.full((len(col), 1), opacity)], axis=1)
        for f, p, c in zip(group, pts, rgba):
            f.points = p.copy()
            f.fill_rgbas = c[None, :].copy()
            f.stroke_rgbas = c[None, :].copy()

    # ================================================================ the thread
    DS = np.linspace(0.0, 10.0, 201)
    SV = np.array([window_sum(d) for d in DS])
    BOUND = float(np.abs(SV).max())
    SIGN = np.where(((SV[1:] + SV[:-1]) / 2 >= 0)[:, None], rgb(CORAL), rgb(BLUE))

    def lay_thread(group, xs, ys, zs, radius, opacity=1.0):
        path = np.stack([xs, ys, zs], axis=1) + self.S
        tan = np.gradient(path, axis=0)
        tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9)
        side = np.cross(tan, OUT)
        side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
        up = np.cross(side, tan)
        angles = np.linspace(0, PI, 5)       # only the upper half is ever seen
        grid = np.stack([path + radius * (np.cos(a) * side + np.sin(a) * up) for a in angles], axis=1)
        paint(group, quads(grid), np.repeat(SIGN, 4, axis=0), opacity)

    def d_to_x(d):
        return 1.15 * (d - 5.0)

    # ================================================================ small text
    tag_now = [None]

    def tag(text, right=6.85):
        """Animations that replace the small gray tag."""
        out = []
        if tag_now[0] is not None:
            old = tag_now[0]
            out.append(FadeOut(old, rate_func=lambda t: smooth(min(1.0, 2 * t))))
        tag_now[0] = None
        if text:
            m = Text(text, font_size=22, color=GRAY)
            m.move_to([right - m.width / 2, 3.68, 0])
            m = VGroup(Rectangle(width=m.width + 0.2, height=0.36, stroke_width=0, fill_color=BG,
                                 fill_opacity=0.8).move_to(m), m)
            self.fixed(m)
            tag_now[0] = m
            delay = bool(out)
            out.append(FadeIn(m, rate_func=lambda t: smooth(max(0.0, 2 * t - 1)) if delay else smooth(t)))
        return out

    def facing(m):
        """Register a label that always faces the camera (not yet visible)."""
        self.add_fixed_orientation_mobjects(m)
        self.remove(m)
        return m

    # ================================================================ beat 1: headline (to 4.6)
    thread = blank_faces(800)
    lay_thread(thread, d_to_x(DS), -2.3 + SV, 0 * DS, 0.05, 0.45)
    words = VGroup(*[Text(row, font_size=72, color=INK, weight=BOLD)
                     for row in ("A stray pit would", "make the sum grow")]).arrange(DOWN, buff=0.35)
    if words.width > 12.6:
        words.scale_to_fit_width(12.6)
    words.move_to([0, 0.7, 0])
    self.fixed(words)
    self.play(FadeIn(words), FadeIn(thread), *tag("37a1, computed for this film"), run_time=0.5)
    self.wait(1.6)
    self.play(FadeOut(words), run_time=0.5)
    self.until(4.6)

    # ================================================================ beat 2: the steady wave (to 8.6)
    Y0, Y1 = -2.3, 3.2               # y of delta = 0 and of delta = DMAX
    YH = -1.7                        # front edge of the horn sheet

    def y_to_delta(y):
        return DMAX * (y - Y0) / (Y1 - Y0)

    ND, NV = 150, 8
    dd = np.linspace(0, 10, ND + 1)
    amp = float(np.abs(wave(dd, 0.0)).max())
    fine = np.linspace(8.5, 10, 1501)
    crest_d = float(fine[np.argmax(wave(fine, DMAX))])
    top = float(wave(crest_d, DMAX))
    low = float(wave(np.linspace(0, 10, 2001), DMAX).min())
    floor_z = low - 0.45

    ribbon = blank_faces(ND)
    ribbon_grid = np.stack([np.stack([d_to_x(dd), 0 * dd + y, wave(dd, 0.0)], axis=1)
                            for y in (-2.6, -2.0)], axis=1) + self.S
    ribbon_quads = quads(ribbon_grid)
    dmid = (dd[1:] + dd[:-1]) / 2

    def light_ribbon(at_d=None):
        base = np.tile(rgb(INK) * 0.74, (ND, 1))
        extra = None
        if at_d is not None:
            extra = 0.55 * np.exp(-((dmid - at_d) / 0.35) ** 2)[:, None]
        paint(ribbon, ribbon_quads, base, 1.0, extra)

    light_ribbon()

    # The colour depends on y only: dark near the camera, the tone of the haze far away.
    floor = lit_surface(lambda u, v: self.at(u, v, floor_z), (-13, 15), (-8, 7),
                        colors=(BG, "#141a1f", "#1b222a", "#27313b", "#222b33", "#1d242b"),
                        resolution=(22, 18), value=lambda p: p[1])
    haze = VGroup()
    def far(side, z, dist=13.0):
        """A point of a wall that faces the camera (theta = -116) behind the floor."""
        a = -116 * DEGREES
        return self.at(-dist * math.cos(a) - side * math.sin(a), -dist * math.sin(a) + side * math.cos(a), z)

    bands = np.linspace(-9.0, 5.0, 41)
    for z0, z1 in zip(bands, bands[1:]):
        fade = math.exp(-max(0.0, z0 + 5.0) / 2.6)
        plane = Polygon(far(-19, z0), far(19, z0), far(19, z1), far(-19, z1), stroke_width=0,
                        fill_color="#3f4d5a", fill_opacity=0.55 * fade)
        plane.set_shade_in_3d(True)
        plane.self_lit = True
        haze.add(plane)
    stars = VGroup()
    for _ in range(130):
        s = Dot(ORIGIN, radius=rng.uniform(0.012, 0.04), color=INK, fill_opacity=rng.uniform(0.3, 0.9))
        s.rotate(62 * DEGREES, axis=RIGHT).rotate(-26 * DEGREES, axis=OUT)
        s.scale(1.4).move_to(far(rng.uniform(-14, 16), rng.uniform(-4.5, 3.5), 12.9))
        s.set_shade_in_3d(True)
        s.self_lit = True
        stars.add(s)

    RX = -6.55
    gold_line = VGroup(*[Line(self.at(-8.3, Y0), self.at(-5.95, Y0), color=GOLD, stroke_width=w,
                              stroke_opacity=o) for w, o in ((22, 0.10), (11, 0.22), (4.5, 1.0))])
    ring = VGroup(*[Circle(radius=0.3, color=INK, stroke_width=w, stroke_opacity=o).move_to(self.at(RX, Y0))
                    for w, o in ((14, 0.18), (5, 1.0))])
    axis = VGroup(Line(self.at(d_to_x(0), -3.0), self.at(d_to_x(10), -3.0), color=GRAY, stroke_width=2),
                  *[Line(self.at(d_to_x(d), -3.1), self.at(d_to_x(d), -2.9), color=GRAY, stroke_width=2)
                    for d in (0, 5, 10)])
    ax_labels = [facing(MathTex(t, font_size=36, color=GRAY).move_to(self.at(d_to_x(d), -3.35, -0.12)))
                 for t, d in (("5", 5), ("d=10", 10))]

    self.caption("A pit on the line gives a wave of constant height.",
                 added=[thread.animate.set_opacity(0.8)])
    self.cam(center=self.at(0, 0.2, 0.1), phi=62, theta=-116, zoom=0.86, run_time=2.0,
             added=[FadeOut(thread), FadeIn(ribbon), FadeIn(floor), FadeIn(haze), FadeIn(stars),
                    FadeIn(gold_line), FadeIn(ring), FadeIn(axis), *[FadeIn(m) for m in ax_labels],
                    self.deck.animate.set_stroke(opacity=0),
                    *tag("one wave of 37a1, computed for this film")])
    self.orbit(0.02)
    pulse = VGroup(*[Dot(self.at(d_to_x(0), Y0, wave(0.0, 0.0)), radius=r, color=INK, fill_opacity=o)
                     for r, o in ((0.42, 0.10), (0.24, 0.25), (0.10, 1.0))])
    facing(pulse)
    run = ValueTracker(0.0)

    def pulse_step(m):
        d = run.get_value()
        m.move_to(self.at(d_to_x(d), Y0, float(wave(d, 0.0)) + 0.06))

    pulse.add_updater(pulse_step)
    ribbon.add_updater(lambda m: light_ribbon(run.get_value()))
    self.add(pulse)
    self.play(run.animate.set_value(10.0), Flash(self.at(RX, Y0), color=INK, line_length=0.18,
                                                 flash_radius=0.4, line_stroke_width=3),
              run_time=max(0.5, 8.6 - self.now()), rate_func=linear)
    ribbon.clear_updaters()
    light_ribbon()
    pulse.clear_updaters()
    self.remove(pulse)
    self.until(8.6)

    # ================================================================ beat 3: the pit moves (to 13.6)
    delta = ValueTracker(0.0)
    fold = ValueTracker(1.0)
    HORN = ("#3f4d5a", "#93a1ad", INK)
    horn = blank_faces(ND * NV)

    def horn_step(m):
        y_end = Y0 + (Y1 - Y0) * delta.get_value() / DMAX
        shown = y_end > YH + 0.02
        ys = np.linspace(YH, max(y_end, YH + 0.02), NV + 1)
        z = np.stack([wave(dd, y_to_delta(y)) for y in ys], axis=1)
        grid = np.empty((ND + 1, NV + 1, 3))
        grid[:, :, 0] = d_to_x(dd)[:, None]
        grid[:, :, 1] = ys[None, :]
        grid[:, :, 2] = z * fold.get_value()
        zq = (z[:-1, :-1] + z[1:, :-1] + z[1:, 1:] + z[:-1, 1:]).reshape(-1) / 4
        base = ramp(HORN, 0.5 + 0.5 * np.sign(zq) * np.abs(zq / top) ** 0.6)
        paint(m, quads(grid + self.S), base, fold.get_value() if shown else 0.0)
        if fold.get_value() < 1:
            for f in m:     # overlapping edges would show as a mesh while the sheet fades
                f.stroke_rgbas[:, 3] = 0.0

    horn_step(horn)
    horn.add_updater(horn_step)

    ghost = DashedVMobject(Circle(radius=0.3, color=INK, stroke_width=5, stroke_opacity=0.75),
                           num_dashes=14).move_to(self.at(RX, Y0))
    arm = Line(self.at(RX, Y0), self.at(RX, Y0 + 0.01), color=INK, stroke_width=3, stroke_opacity=0.6)
    dlabel = facing(MathTex(r"\delta", font_size=48, color=INK).move_to(self.at(RX - 0.4, Y0)))

    def ghost_y():
        return Y0 + (Y1 - Y0) * delta.get_value() / DMAX

    ghost.add_updater(lambda m: m.move_to(self.at(RX, ghost_y())))
    arm.add_updater(lambda m: m.put_start_and_end_on(self.at(RX, Y0),
                                                     self.at(RX, max(ghost_y() - 0.3, Y0 + 0.01))))
    dlabel.add_updater(lambda m: m.move_to(self.at(RX - 0.45, (Y0 + ghost_y()) / 2, 0.1)))

    growth = MathTex(r"e^{\delta d}", r"\cos(td)", font_size=46)
    growth[0].set_color(INK)
    growth[1].set_color(GRAY)
    body = VGroup(growth, Text("shape of the wave", font_size=22, color=GRAY)).arrange(DOWN, buff=0.14)

    self.caption("Hypothetical: move the pit to the right, and its wave grows.",
                 added=tag("hypothetical, not a zero of 37a1"))
    self.card(body, run_time=0.4, added=[FadeIn(ghost)])
    self.add(horn, arm)
    self.play(delta.animate.set_value(DMAX), FadeIn(dlabel), run_time=4.0,
              rate_func=lambda t: 0.5 * smooth(t) + 0.5 * t)
    self.until(13.6)

    # ================================================================ beat 4: 12.2 times higher (to 16.0)
    factor = math.exp(DMAX * 10)
    ridge = VGroup(*[VMobject().set_points_smoothly(
        [self.at(d_to_x(crest_d), y, float(wave(crest_d, y_to_delta(y))) + 0.02)
         for y in np.linspace(YH, Y1, 17)]).set_stroke(INK, width=w, opacity=o)
        for w, o in ((34, 0.07), (18, 0.16), (6, 1.0))])
    number = facing(MathTex(r"\times", f"{factor:.1f}", font_size=64, color=INK)
                    .move_to(self.at(d_to_x(crest_d) + 0.7, Y1, top + 0.6)))
    self.caption(f"One quarter to the right: {factor:.1f} times higher at d = 10.", added=[FadeIn(ridge)])
    self.cam(center=self.at(2.0, 0.8, 0.3), theta=-104, zoom=0.95, run_time=1.3,
             added=[FadeIn(number), FadeOut(ax_labels[0])])
    self.orbit(0.1)
    self.until(16.0)

    # ================================================================ beat 5: the bridge (to 20.4)
    bridge = MathTex(r"\int_0^\infty", r"S_h(x)", r"e^{-zx}dx", r"=", r"-",
                     r"\left(\frac{2\sinh(hz/2)}{z}\right)^2", r"\frac{L'}{L}(E,1+z)", font_size=50)
    for i, c in enumerate((GRAY, INK, GRAY, INK, GRAY, GRAY, GOLD)):
        bridge[i].set_color(c)
    bridge.scale_to_fit_width(12.2).move_to(self.at(-0.1, 0.95))
    note = MathTex(r"s=1+z", font_size=40, color=GRAY)
    note.move_to(self.at(bridge[6].get_center()[0] - self.S[0], 2.25))

    # Left panel: the real sum on 0 <= x <= 10 and the curtain +-BOUND e^{-zx}.
    Z = 0.25
    PX, PSX, PY, PSY = -6.3, 0.48, -0.7, 0.95
    stretch = ValueTracker(0.0)
    damp = ValueTracker(0.0)
    shake = ValueTracker(0.0)
    shown = ValueTracker(0.0)
    small = blank_faces(800)

    def small_step(m, dt=0):
        s = stretch.get_value()
        damped = SV * np.exp(-Z * DS * damp.get_value())
        xs = (1 - s) * (PX + PSX * DS) + s * (-6.5 + 1.3 * DS)
        ys = (1 - s) * (PY + PSY * damped) + s * (0.35 + 2.2 * damped)
        loose = np.clip((DS - 7.6) / 2.4, 0, 1) ** 2 * shake.get_value()
        clock = self.renderer.time
        ys = ys + loose * 0.28 * np.sin(17 * clock - 1.6 * DS)
        zs = 0.03 + loose * 0.5 * (1 + np.sin(11 * clock - 1.1 * DS))
        lay_thread(m, xs, ys, zs, 0.028 + 0.042 * s, shown.get_value())

    small_step(small)
    small.add_updater(small_step)

    env = BOUND * np.exp(-Z * DS)
    upper = [self.at(PX + PSX * d, PY + PSY * e) for d, e in zip(DS, env)]
    lower = [self.at(PX + PSX * d, PY - PSY * e) for d, e in zip(DS, env)]
    curtain = VGroup(
        Polygon(*upper, *lower[::-1], stroke_width=0, fill_color=GRAY, fill_opacity=0.16),
        VMobject().set_points_as_corners(upper).set_stroke(GRAY, 2.5, 0.9),
        VMobject().set_points_as_corners(lower).set_stroke(GRAY, 2.5, 0.9),
        Line(self.at(PX, PY), self.at(PX + PSX * 10, PY), color=GRAY, stroke_width=1.5, stroke_opacity=0.6))

    # Right panel: a slate tile, the line Re s = 1 and room for a needle.
    TX, TY, NX = 4.55, -0.6, 6.4
    tile = RoundedRectangle(width=4.6, height=1.15, corner_radius=0.12, stroke_color="#3f4d5a",
                            stroke_width=2, fill_color="#1a222b", fill_opacity=1).move_to(self.at(TX, TY))
    tile_line = VGroup(*[Line(self.at(TX, TY - 0.52), self.at(TX, TY + 0.52), color=GOLD, stroke_width=w,
                              stroke_opacity=o) for w, o in ((16, 0.14), (4.5, 1.0))])

    horn.clear_updaters()
    horn_step(horn)
    horn.add_updater(horn_step)
    solids = [ribbon, floor, haze, stars, gold_line, ring, axis, ghost, arm, dlabel, ridge, number,
              ax_labels[1]]
    for m in (ghost, arm, dlabel):
        m.clear_updaters()
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.2,
             added=[fold.animate.set_value(0.0), *[FadeOut(m) for m in solids], *self._card_out(),
                    *self._caption_out(), *tag("37a1, computed for this film"),
                    self.deck.animate.set_stroke(opacity=0.35)])
    horn.clear_updaters()
    self.remove(horn)
    self.add(small)
    self.caption("The bridge: the window sum on one side, zeros on the other.", run_time=1.0,
                 added=[Write(bridge[0]), Write(bridge[1]), Write(bridge[2]), FadeIn(curtain),
                        shown.animate.set_value(1.0)])
    self.play(FadeIn(bridge[3]), run_time=0.3)
    self.play(Write(bridge[4]), Write(bridge[5]), Write(bridge[6]), FadeIn(tile), FadeIn(tile_line),
              FadeIn(note), run_time=1.0)
    self.until(20.4)

    # ================================================================ beat 6: finite area (to 23.0)
    area = VMobject(stroke_width=0, fill_color=INK, fill_opacity=0.5)
    area.set_shade_in_3d(True)      # below the thread, which lies at z = 0.03
    area.self_lit = True
    reach = ValueTracker(0.001)

    def area_step(m):
        k = max(2, int(round(reach.get_value() * 200)) + 1)
        ys = PY + PSY * SV[:k] * np.exp(-Z * DS[:k])
        xs = PX + PSX * DS[:k]
        m.set_points_as_corners([self.at(xs[0], PY), *[self.at(x, y) for x, y in zip(xs, ys)],
                                 self.at(xs[-1], PY), self.at(xs[0], PY)])

    others = [bridge[i] for i in (0, 2, 3, 4, 5, 6)]
    self.caption("A bounded curve under a fading curtain has finite area.",
                 added=[*[dim(m, 0.2) for m in others], dim(note, 0.2)])
    self.zoom_to(self.at(-3.9, -0.05), zoom=2.4, run_time=1.2, added=[damp.animate.set_value(1.0)])
    area_step(area)
    area.add_updater(area_step)
    self.add(area)
    self.play(reach.animate.set_value(1.0), run_time=max(0.4, 22.9 - self.now()))
    area.clear_updaters()
    self.until(23.0)

    # ================================================================ beat 7: the needle (to 25.8)
    def dashed_ring(x):
        return DashedVMobject(Circle(radius=0.2, color=INK, stroke_width=4, stroke_opacity=0.8),
                              num_dashes=12).move_to(self.at(x, TY))

    ghost_r = dashed_ring(NX)
    ghost_l = dashed_ring(2 * TX - NX).set_stroke(opacity=0.4)
    tip = ValueTracker(0.02)
    needle = VGroup(*[Line(self.at(NX, TY), self.at(NX, TY + 0.02), color=GOLD, stroke_width=w,
                           stroke_opacity=o) for w, o in ((44, 0.05), (24, 0.10), (12, 0.22))],
                    VMobject(stroke_width=0, fill_color=GOLD, fill_opacity=1))

    def needle_step(m):
        hgt = tip.get_value()
        for line in m[:3]:
            line.put_start_and_end_on(self.at(NX, TY), self.at(NX, TY + hgt))
        ys = np.linspace(0, hgt, 30)
        w = 0.022 + 0.11 / (1 + 4 * ys)
        m[3].set_points_as_corners([*[self.at(NX - a, TY + y) for a, y in zip(w, ys)],
                                    *[self.at(NX + a, TY + y) for a, y in zip(w[::-1], ys[::-1])],
                                    self.at(NX - w[0], TY)])

    needle_step(needle)
    needle.add_updater(needle_step)
    halo = glow(bridge[6].copy().set_opacity(1), GOLD)
    self.caption("A pit on the right would be an infinite needle here.",
                 added=[dim(bridge[1], 0.2), dim(bridge[6], 1.0), *tag("hypothetical", right=4.3)])
    self.cam(center=self.at(4.4, -0.05), phi=0, theta=-90, zoom=2.4, run_time=1.3,
             added=[FadeIn(halo), FadeIn(ghost_r), FadeIn(ghost_l)])
    self.add(needle)
    self.play(tip.animate.set_value(6.0), run_time=max(0.4, 25.7 - self.now()), rate_func=rush_into)
    needle.clear_updaters()
    self.until(25.8)

    # ================================================================ beat 8: no needle (to 29.2)
    self.caption("Finite area, so no needle. The mirror clears the left.")
    self.pull_back(run_time=1.4, added=[*[dim(m, 1.0) for m in bridge], dim(note, 1.0), FadeOut(halo),
                                        area.animate.set_fill(opacity=0.85)])
    self.play(FadeOut(needle), FadeOut(ghost_r), run_time=0.5)
    flash = VGroup(*[Line(self.at(TX, TY - 0.52), self.at(TX, TY + 0.52), color=GOLD, stroke_width=w,
                          stroke_opacity=o) for w, o in ((50, 0.16), (28, 0.3), (9, 1.0))])
    self.play(FadeIn(flash, rate_func=there_and_back), FadeOut(ghost_l),
              *tag("if the sum stays bounded, as the paper states"), run_time=0.7)
    self.remove(flash)
    self.until(29.2)

    # ================================================================ beat 9: the loose thread (to 32.8)
    ground = VGroup()               # a pool of light on the slate floor, in 45 thin steps
    for k in np.linspace(1.0, 0.02, 45):
        e = Ellipse(width=19 * k, height=9.6 * k, stroke_width=0, fill_opacity=1,
                    fill_color=ManimColor(tuple(rgb(BG) + (rgb("#2b3641") - rgb(BG))
                                                * math.cos(k * PI / 2) ** 2)))
        e.move_to(self.at(0, 0.3, -0.9)).set_shade_in_3d(True)
        e.self_lit = True
        ground.add(e)
    self.caption("What could hold this ribbon down for ever?", run_time=0.5,
                 added=[*[FadeOut(m) for m in (*bridge, note, tile, tile_line, curtain, area)],
                        *tag("37a1, computed for this film")])
    self.cam(center=self.at(1.5, 0, 0), phi=22, theta=-90, zoom=1.0, run_time=1.4,
             added=[stretch.animate.set_value(1.0), damp.animate.set_value(0.0),
                    shake.animate.set_value(1.0), FadeIn(ground),
                    self.deck.animate.set_stroke(opacity=0.0)])
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.3,
             added=[self.deck.animate.set_stroke(opacity=0.35)])
    self.until(32.75)


# ----------------------------------------------------------------------
# Act 7: Counting points is counting crossings (41 s)
# ----------------------------------------------------------------------
class a07_Ref:
    """Stand-in depth reference: the camera sorts a face by this point."""

    def __init__(self, p):
        self.p = np.array(p, dtype=float)

    def get_center(self):
        return self.p


def act_07(self):
    rng = random.Random(7)
    PALE, SHADE = "#d8d6cc", "#4f4d48"
    SLATE = ["#141a21", "#27313b", "#3f4d5a"]
    P = 5

    # ------------------------------------------------------------ mathematics
    # F_25 = F_5[r], r^2 = 2; an element a + b r is the pair (a, b).
    def mul(x, y):
        return ((x[0] * y[0] + 2 * x[1] * y[1]) % P, (x[0] * y[1] + x[1] * y[0]) % P)

    def add(x, y, s=1):
        return ((x[0] + s * y[0]) % P, (x[1] + s * y[1]) % P)

    def power(x, n):
        out = (1, 0)
        for _ in range(n):
            out = mul(out, x)
        return out

    field = [(a, b) for a in range(P) for b in range(P)]
    affine = [(x, y) for x in field for y in field
              if add(mul(y, y), y) == add(power(x, 3), x, -1)]
    points = affine + ["O"]

    def frob(q):
        return q if q == "O" else (power(q[0], P), power(q[1], P))

    fixed_pts = [q for q in points if frob(q) == q]          # "O" is the last one
    movers = [q for q in points if frob(q) != q]
    fixed_places = [2, 6, 10, 14, 17, 21, 25, 29]
    assert len(points) == 32 and len(fixed_pts) == len(fixed_places)
    order = dict(zip(fixed_places, fixed_pts))
    free = [k for k in range(16) if k not in fixed_places]
    seen = []
    for q in movers:
        if q not in seen:
            k = free.pop(0)
            order[k], order[31 - k] = q, frob(q)
            seen += [q, frob(q)]
    place = {q: k for k, q in order.items()}
    F = [place[frob(order[k])] for k in range(32)]           # Frobenius on places
    k_inf = place["O"]
    n_fix = len(fixed_pts)
    a5 = P + 1 - n_fix                                       # -2

    # ------------------------------------------------------------ small helpers
    def op(m, k):
        for x in m.family_members_with_points():
            if not hasattr(x, "b0"):
                x.b0 = (x.get_fill_opacity(), x.get_stroke_opacity())
            x.set_fill(opacity=x.b0[0] * k)
            x.set_stroke(opacity=x.b0[1] * k)
        return m

    def to(m, k):
        op(m, 1.0) if not hasattr(m.family_members_with_points()[0], "b0") else None
        return ApplyFunction(lambda x: op(x, k), m)

    def solid(m, ref=None):
        for x in m.get_family():
            x.shade_in_3d = True
            x.self_lit = True
            if ref is not None:
                x.z_index_group = ref
        return m

    def part_of(rate, a, b):
        return squish_rate_func(rate, a, b)

    def bead(p, r, hi=PALE, lo=SHADE, ring=False, halo=None):
        """A lit ball: a disc that faces the camera, with a gradient and a glint."""
        g = VGroup()
        if halo:
            for w, o in ((2.3, 0.10), (1.6, 0.22)):
                g.add(Circle(radius=r * w, stroke_width=0, fill_color=halo, fill_opacity=o))
        body = Circle(radius=r, stroke_width=0)
        body.set_fill([hi, hi, lo], opacity=1).set_sheen_direction(DR)
        glint = Circle(radius=r * 0.24, stroke_width=0, fill_color=INK, fill_opacity=0.9)
        glint.shift(r * 0.36 * (UP + LEFT))
        g.add(body, glint)
        if ring:
            g.add(Circle(radius=r * 1.95, stroke_color=GRAY, stroke_width=2.5, stroke_opacity=1))
        g.move_to(p)
        solid(g, g)
        g.body = body
        self.camera.add_fixed_orientation_mobjects(g, center_func=g.get_center)
        return g

    def tag(*lines):
        rows = VGroup(*[t if isinstance(t, Mobject) else Text(t, font_size=22, color=GRAY)
                        for t in lines]).arrange(DOWN, buff=0.12, aligned_edge=RIGHT)
        rows.to_corner(UR, buff=0.4)
        return self.fixed(rows)

    # ------------------------------------------------------------ the world
    R0, RD, YC = 3.05, 3.4, 0.42
    STEP = 0.27
    HALF = 16 * STEP
    deep = a07_Ref(self.at(0, 0, -60))
    deep_line = a07_Ref(self.at(0, 0, -59))
    under_all = a07_Ref(self.at(0, 0, -900))

    def pos(k):
        return STEP * (k - 15.5)

    stars = VGroup()
    for size, o in ((0.014, 0.75), (0.022, 0.6), (0.035, 0.38)):
        s = VMobject(stroke_width=0, fill_color=INK, fill_opacity=o)
        for _ in range(60):
            c = self.at(rng.uniform(-16, 12), rng.uniform(-7, 15), rng.uniform(-8, -1.5))
            s.append_points(Circle(radius=size).move_to(c).points)
        for _ in range(28):
            c = self.at(rng.uniform(-18, 9), rng.uniform(9, 15), rng.uniform(-1, 9))
            s.append_points(Circle(radius=size).rotate(PI / 2, RIGHT).move_to(c).points)
        stars.add(s)
    solid(stars, under_all)
    haze = VGroup(*[Circle(radius=r, stroke_width=0, fill_color="#3f4d5a", fill_opacity=0.035)
                    .move_to(self.at(0, 0, -0.5)) for r in np.linspace(4.2, 9.0, 9)])
    solid(haze, a07_Ref(self.at(0, 0, -800)))

    def disc_pt(u, v):
        return self.at(RD * u * math.sqrt(1 - v * v / 2), YC + RD * v * math.sqrt(1 - u * u / 2), -0.06)

    def floor_pt(u, v):
        return self.at(HALF * u, HALF * v, -0.06)

    def glow_value(cy):
        return lambda p: -np.linalg.norm(p - self.at(-0.8, cy + 0.8, 0))

    floor = lit_surface(disc_pt, (-1, 1), (-1, 1), colors=SLATE, resolution=(16, 16),
                        value=glow_value(YC))
    square = lit_surface(floor_pt, (-1, 1), (-1, 1), colors=SLATE, resolution=(16, 16),
                         value=glow_value(0))
    solid(floor, deep)

    grid = VMobject(stroke_color="#93a1ad", stroke_width=1.0, stroke_opacity=0.28, fill_opacity=0)
    for i in range(33):
        c = STEP * (i - 16)
        for a, b in ((self.at(c, -HALF, -0.05), self.at(c, HALF, -0.05)),
                     (self.at(-HALF, c, -0.05), self.at(HALF, c, -0.05))):
            grid.start_new_path(a)
            grid.add_line_to(b)
    solid(grid, deep_line)
    edge = VGroup(*[Square(side_length=2 * HALF, stroke_color=INK, stroke_width=w,
                           stroke_opacity=o, fill_opacity=0).move_to(self.at(0, 0, -0.05))
                    for w, o in ((22, 0.07), (10, 0.18), (3, 0.95))])
    solid(edge, deep_line)

    # ================================================= beat 1: HEADLINE (to 4.8)
    line = Line(self.at(-6, 0), self.at(6, 0), stroke_color=INK, stroke_width=3, stroke_opacity=0.35)
    ring = [bead(self.at(-6 + 12 * (k + 0.5) / 32, 0), 0.115, ring=(k == k_inf)) for k in range(32)]
    for b in ring:
        op(b, 0.45)
    top = Text("Counting points", font_size=72, color=INK, weight=BOLD).move_to(UP * 0.95)
    low = Text("is counting crossings", font_size=72, color=INK, weight=BOLD).move_to(DOWN * 0.95)
    words = self.fixed(VGroup(top, low))
    self.play(FadeIn(stars), FadeIn(haze), FadeIn(words), Create(line), run_time=0.6)
    self.play(FadeOut(line), LaggedStart(*[FadeIn(b, scale=0.3) for b in ring], lag_ratio=0.04),
              run_time=0.9)
    self.wait(0.7)
    self.play(FadeOut(words), run_time=0.5)
    self.until(4.8)

    # ================================================= beat 2: the ring (to 9.4)
    def ring_pt(k):
        a = -PI / 2 - TAU * (k + 0.5) / 32
        return self.at(R0 * math.cos(a), YC + R0 * math.sin(a), 0.0)

    now_tag = tag("37a1 over the field with 25 elements", "computed for this film")
    self.caption(f"Our curve over a bigger field: {len(movers)} points move, {n_fix} stay.",
                 run_time=0.4, added=[FadeIn(now_tag)])
    self.cam(phi=14, run_time=1.0, added=[FadeIn(floor)] + [
        ApplyFunction(lambda m, k=k: op(m, 1.0).move_to(ring_pt(k)), ring[k]) for k in range(32)])
    self.wait(0.3)

    def arc(k):
        a, b = ring_pt(k), ring_pt(F[k])
        d = b - a
        perp = np.array([-d[1], d[0], 0.0])
        s = np.linspace(0, 1, 13)[:, None]
        pts = a + d * s + np.sin(PI * s) * (0.13 * perp + 0.16 * np.linalg.norm(d) * OUT)
        c = VMobject(stroke_color=OLIVE, stroke_width=3.5, stroke_opacity=0.95, fill_opacity=0)
        c.set_points_smoothly(list(pts))
        return solid(c)

    moving = [k for k in range(32) if F[k] != k]
    still = [k for k in range(32) if F[k] == k]
    arcs = VGroup(*[arc(k) for k in moving])
    halos = VGroup(*[bead(ring_pt(k), 0.15, hi=INK, lo=PALE, halo=INK, ring=(k == k_inf)) for k in still])
    self.play(*[Create(a) for a in arcs],
              *[MoveAlongPath(ring[k], a) for k, a in zip(moving, arcs)],
              FadeIn(halos), run_time=1.6)
    self.remove(*[ring[k] for k in still])
    self.play(ApplyFunction(lambda m: op(m, 0.5), arcs), run_time=0.5)
    self.until(9.4)

    # ================================================= beat 3: the square (to 14.4)
    at_place = {F[k]: ring[k] for k in moving}
    at_place.update({k: h for k, h in zip(still, halos)})
    self.remove(halos)
    self.add(*halos)
    second = {k: (bead(ring_pt(k), 0.15, hi=INK, lo=PALE, halo=INK, ring=(k == k_inf)) if F[k] == k
                  else bead(ring_pt(k), 0.115)) for k in range(32)}
    OFF = HALF + 0.27
    old_tag, now_tag = now_tag, tag("order of the points", "chosen for the picture")
    self.caption("Ivory: each point with itself. Olive: each point with its image.", run_time=0.4,
                 added=[FadeOut(arcs), FadeOut(old_tag), self.deck.animate.set_stroke(opacity=0)])
    self.play(FadeIn(now_tag), run_time=0.2)
    self.add(*second.values())
    squash = 0.72
    self.cam(center=self.at(0.0, -1.0, 0), phi=57, theta=-78, zoom=0.82, run_time=2.2, added=[
        Transform(floor, square),
        FadeIn(grid, rate_func=part_of(smooth, 0.55, 1)),
        FadeIn(edge, rate_func=part_of(smooth, 0.55, 1)),
        *[ApplyFunction(lambda m, k=k: m.scale(squash).move_to(self.at(pos(k), -OFF, 0.08)),
                        at_place[k], rate_func=part_of(smooth, 0, 0.75)) for k in range(32)],
        *[ApplyFunction(lambda m, k=k: m.scale(squash).move_to(self.at(-OFF, pos(k), 0.08)),
                        second[k], rate_func=part_of(smooth, 0, 0.75)) for k in range(32)]])
    self.orbit(0.06)
    edge_beads = VGroup(*at_place.values(), *second.values())
    for b in edge_beads:
        self.remove(b)
    self.add(edge_beads)

    # Gamma_0 = {(y, y)}, Gamma_1 = {(F y, y)}
    diag = {k: bead(self.at(pos(k), pos(k), 0.1), 0.1, hi=INK, lo="#8c8a84") for k in range(32)}
    graph = {k: bead(self.at(pos(F[k]), pos(k), 0.1), 0.1, hi="#a9bf8b", lo="#4a5839")
             for k in moving}
    both = VGroup()
    for k in still:
        rim = VGroup(Circle(radius=0.15, stroke_color=OLIVE, stroke_width=4.5, fill_opacity=0))
        if k == k_inf:
            rim.add(Circle(radius=0.23, stroke_color=GRAY, stroke_width=2.2, fill_opacity=0))
        rim.move_to(self.at(pos(k), pos(k), 0.1))
        solid(rim, diag[k])
        self.camera.add_fixed_orientation_mobjects(rim, center_func=diag[k].get_center)
        both.add(rim)
    rim_at = dict(zip(still, both))
    self.play(LaggedStart(*[FadeIn(diag[k], scale=0.2) for k in range(32)], lag_ratio=0.08), run_time=0.9)
    self.play(LaggedStart(*[FadeIn(graph[k] if k in graph else rim_at[k], scale=0.2)
                            for k in range(32)], lag_ratio=0.08), run_time=1.1)
    self.until(14.4)

    # ================================================= beat 4: eight columns (to 18.0)
    HCOL = 1.6
    prog = ValueTracker(0.0)
    T4 = 2.75

    def rise(i):
        return smooth(float(np.clip((prog.get_value() * T4 - 0.32 * i) / 0.4, 0, 1)))

    columns = VGroup()
    for i, k in enumerate(still):
        base = self.at(pos(k), pos(k), 0.1)
        col = VGroup()
        for w, o in ((36, 0.12), (17, 0.30), (6, 1.0)):
            s = Line(base, base + OUT * 0.01, stroke_width=w, stroke_color=INK)
            s.stroke_rgbas = np.array([[*ManimColor(INK).to_rgb(), 0.0]] * 2)
            s.set_sheen_direction(OUT)
            s.o = o
            col.add(s)
        solid(col)

        def grow(m, i=i, base=base):
            h = rise(i)
            for s in m:
                s.put_start_and_end_on(base, base + OUT * max(HCOL * h, 0.01))
                s.stroke_rgbas[0, 3] = s.o * min(1.0, 4 * h)
                s.stroke_rgbas[1, 3] = 0.45 * s.o * h
        col.add_updater(grow)
        columns.add(col)

    p5 = MathTex(r"\Gamma_0\cdot\Gamma_1", "=", r"\#C(\mathbb{F}_5)", "=", str(n_fix),
                 font_size=44, color=INK)
    p5[0][3:].set_color(OLIVE)
    p5[4].set_opacity(0)
    self.caption(f"The two graphs meet in exactly {n_fix} places.", run_time=0.35)
    self.card(p5, run_time=0.4)
    digits = VGroup(*[MathTex(str(i + 1), font_size=44, color=INK).move_to(p5[4]) for i in range(n_fix)])
    digits.set_opacity(0)

    def count(m):
        n = sum(1 for i in range(n_fix) if rise(i) > 0.25)
        for i, d in enumerate(m):
            d.set_opacity(1.0 if i + 1 == n else 0.0)

    self.fixed(digits)
    digits.add_updater(count)
    self.add(columns, digits)
    self.cam(center=self.at(0.65, -1.1, 0.0), phi=60, theta=-62, zoom=0.8, run_time=T4,
             added=[prog.animate(rate_func=linear).set_value(1.0)])
    self.until(18.0)

    # ================================================= beat 5: the formula (to 21.6)
    digits.clear_updaters()
    for c in columns:
        c.clear_updaters()
    self.card(None, run_time=0.3, added=[FadeOut(digits), FadeOut(now_tag)])
    others = VGroup(*[diag[k] for k in moving], *graph.values())
    bright = VGroup(*[bead(self.at(pos(k), pos(k), 0.1), 0.13, hi=INK, lo=PALE, halo=INK) for k in still])
    Z2 = 0.72
    self.remove(*[diag[k] for k in still])
    self.add(*[diag[k] for k in still])
    self.cam(center=self.S, phi=0, theta=-90, zoom=Z2, run_time=1.4, added=[
        FadeOut(columns), to(floor, 0.3), to(grid, 0.4), to(edge, 0.3), FadeOut(edge_beads),
        *[to(b, 0.2) for b in [diag[k] for k in moving] + list(graph.values())],
        FadeIn(bright)])
    cross = MathTex(r"\Gamma_0\cdot\Gamma_j", "=", r"\#C(\mathbb{F}_{p^j})", font_size=72, color=INK)
    cross[0][3:].set_color(OLIVE)
    cross.scale_to_fit_width(4.15).move_to(self.at(0, 3.32, 0))
    plate = RoundedRectangle(width=cross.width + 0.45, height=cross.height + 0.4, corner_radius=0.12,
                             stroke_color=GRAY, stroke_width=1, stroke_opacity=0.5,
                             fill_color=BG, fill_opacity=0.9).move_to(cross)
    op(plate, 0.0)
    self.add(plate)
    self.caption("Count the crossings, and you have counted the points.", run_time=0.35,
                 added=[to(plate, 1.0)])
    self.play(LaggedStart(*[Write(m) for m in cross], lag_ratio=0.6), run_time=1.2)
    self.until(21.6)

    # ================================================= beat 6: the dot (to 24.0)
    dot = cross[0][2]
    c0, gap = dot.get_center(), 0.24
    strokes = VGroup()
    for w, o in ((14, 0.16), (4, 1.0)):
        for d, c in ((np.array([0.24, 0.17, 0]), INK), (np.array([0.24, -0.17, 0]), "#93ab72")):
            strokes.add(Line(c0 - d, c0 + d, stroke_color=c, stroke_width=w, stroke_opacity=o))
    # The dot stays: it is the bright point in which the two strokes meet.
    spark = VGroup(*[Dot(c0, radius=r, color=INK, fill_opacity=o) for r, o in ((0.10, 0.3), (0.048, 1))])
    left, right = cross[0][:2], cross[0][3:]
    self.caption("This dot is no product. It counts the crossings.", run_time=0.35)
    self.zoom_to(c0, zoom=2.3, run_time=1.1, added=[to(cross[1:], 0.2)])
    self.play(left.animate.shift(gap * LEFT), right.animate.shift(gap * RIGHT),
              cross[1:].animate.shift(gap * RIGHT), plate.animate.stretch_to_fit_width(plate.width + 2 * gap),
              GrowFromCenter(strokes), GrowFromCenter(spark), run_time=0.5)
    self.until(24.0)

    # ================================================= beat 7: back (to 25.6)
    self.caption("It holds for every power of the map.", run_time=0.3)
    self.pull_back(run_time=0.9, zoom=Z2, added=[
        left.animate.shift(gap * RIGHT), right.animate.shift(gap * LEFT),
        ApplyFunction(lambda m: op(m, 1.0).shift(gap * LEFT), cross[1:]),
        plate.animate.stretch_to_fit_width(plate.width - 2 * gap),
        FadeOut(strokes, scale=0.1, rate_func=part_of(smooth, 0, 0.6)), FadeOut(spark)])
    self.play(FadeOut(cross), FadeOut(plate),
              to(floor, 1.0), to(grid, 1.0), to(edge, 0.6), run_time=0.35)
    self.remove(cross, dot)
    self.until(25.6)

    # ================================================= beat 8: the bowl (to 30.4)
    NR, NT = 14, 56
    CUT = -0.05                       # just above the floor plane z = -0.06
    form = np.array([[1.0, a5 / 2.0], [a5 / 2.0, float(P)]])
    ev, V = np.linalg.eigh(form)
    rr = np.linspace(0.001, 1.0, NR + 1)[:, None]
    tt = np.linspace(0, TAU, NT + 1)[None, :]
    U0 = math.sqrt(6 / ev[0]) * rr * np.cos(tt)
    U1 = math.sqrt(6 / ev[1]) * rr * np.sin(tt)
    N0, N1 = V[0, 0] * U0 + V[0, 1] * U1, V[1, 0] * U0 + V[1, 1] * U1
    SX, SZ = 1.25, 0.5
    aa, gg = ValueTracker(float(a5)), ValueTracker(0.0)
    ramp = np.array([ManimColor(c).to_rgb() for c in ("#1b2a3d", "#788c5d", "#faf9f5")])
    blue = np.array(ManimColor(BLUE).to_rgb())
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    faces = [VMobject(stroke_width=0.9, fill_opacity=1) for _ in range(NR * NT)]
    rims = [VMobject(stroke_color=INK, stroke_width=3.5, fill_opacity=0) for _ in range(NT // 2)]
    spare = [VMobject(stroke_width=0.9, fill_opacity=1) for _ in range(120)]
    for f in faces + rims + spare:
        solid(f, a07_Ref(self.S))
    bowl = VGroup(*faces, *spare, *rims)

    def clip(poly, sign):
        """The part of a polygon with sign * (z - CUT) >= 0, closed."""
        out = []
        for p, q in zip(poly, np.roll(poly, -1, axis=0)):
            dp, dq = sign * (p[2] - CUT), sign * (q[2] - CUT)
            if dp >= 0:
                out.append(p)
            if dp * dq < 0:
                out.append(p + (q - p) * dp / (dp - dq))
        return np.array(out + out[:1])

    def segs(c):
        """Cubic points of closed or open polylines: c has shape (n, m, 3)."""
        p, q = c[:, :-1], c[:, 1:]
        return np.stack([p, p + (q - p) / 3, p + 2 * (q - p) / 3, q], axis=2).reshape(len(c), -1, 3)

    def shape(_m):
        a, g = aa.get_value(), max(gg.get_value(), 0.002)
        n0, n1 = g * N0, g * N1
        z = SZ * (n0 ** 2 + a * n0 * n1 + P * n1 ** 2)
        G = np.stack([SX * n0, SX * n1, z], axis=-1) + self.S
        quad = np.stack([G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:], G[:-1, :-1]], axis=2)
        quad = quad.reshape(-1, 5, 3)
        mid = quad[:, :4].mean(axis=1)
        m0, m1 = (mid[:, 0] - self.S[0]) / SX, (mid[:, 1] - self.S[1]) / SX
        nor = np.stack([-SZ * (2 * m0 + a * m1) / SX, -SZ * (a * m0 + 2 * P * m1) / SX,
                        np.ones(len(mid))], axis=1)
        nor /= np.linalg.norm(nor, axis=1, keepdims=True)
        view = self.camera.get_rotation_matrix()[2]
        inside = nor @ view > 0
        lit = np.clip(np.where(inside, 1, -1) * (nor @ light), 0, 1)
        x = np.clip(mid[:, 2] / 3.0, 0, 1) * 2
        i = np.minimum(x.astype(int), 1)
        col = ramp[i] + (x - i)[:, None] * (ramp[i + 1] - ramp[i])
        zq = quad[:, :4, 2]
        low_part = zq.max(axis=1) <= CUT
        split = (zq.min(axis=1) < CUT) & ~low_part
        k = np.where(inside, 0.42 + 0.75 * lit, 0.34 + 0.5 * lit)
        col = np.clip(col * k[:, None] + (0.16 * lit ** 10 * inside)[:, None], 0, 1)
        deep_col = np.clip(blue * (0.95 + 0.4 * lit[:, None]), 0, 1)
        col = np.where(low_part[:, None], deep_col, col)
        pts = segs(quad)

        def put(f, points, color, ref):
            f.points = points
            f.fill_rgbas[:, :3] = color
            f.stroke_rgbas[:, :3] = color
            f.z_index_group.p = ref

        for j, f in enumerate(faces):
            put(f, pts[j], col[j], mid[j] + (OUT * -300 if low_part[j] else 0))
        # A face that the floor cuts is drawn in two pieces.
        cut = list(np.nonzero(split)[0])[:len(spare)]
        for j, f in zip(cut, spare):
            faces[j].points = segs(clip(quad[j, :4], 1)[None])[0]
            put(f, segs(clip(quad[j, :4], -1)[None])[0], deep_col[j], mid[j] + OUT * -300)
        for f in spare[len(cut):]:
            f.points = np.zeros((0, 3))
        edge_pts = G[-1]
        for j, r in enumerate(rims):
            c = edge_pts[2 * j:2 * j + 3]
            r.points = segs(c[None])[0]
            r.z_index_group.p = c[1] + 0.35 * view + (OUT * -300 if c[1][2] < CUT else 0)
            r.set_stroke(width=3.5 * min(1.0, 3 * g))

    shape(bowl)
    for f in faces + spare:
        f.set_stroke(opacity=1)
    bowl.add_updater(shape)
    pos_card = MathTex(r"-\tfrac12(D^\circ)^2", "=", r"\left|\sum_i n_i\pi_p^i\right|^2", r"\ge 0",
                       font_size=40, color=INK)
    pos_card[2].set_color(OLIVE)
    self.caption("A squared length is never negative: the bowl stays above the floor.", run_time=0.35)
    self.card(pos_card, run_time=0.4)
    now_tag = tag(MathTex(r"\text{floor: } n_0,\ n_1", font_size=30, color=GRAY),
                  MathTex(rf"\text{{height: half the value, }} p={P}", font_size=30, color=GRAY))
    self.add(bowl)
    beads_left = [bright, both, *diag.values(), *graph.values()]
    SMALL = 0.75
    self.cam(center=self.at(0, 0, 1.35), phi=62, theta=-65, zoom=0.8, run_time=2.2, added=[
        *[m.animate.scale(SMALL, about_point=self.S) for m in (floor, grid, edge)],
        *[FadeOut(m, rate_func=part_of(smooth, 0, 0.4)) for m in beads_left],
        FadeIn(now_tag, rate_func=part_of(smooth, 0.5, 1)),
        gg.animate(rate_func=part_of(smooth, 0.15, 1)).set_value(1.0)])
    self.orbit(0.06)
    self.until(30.4)

    # ================================================= beat 9: hypothetical (to 35.0)
    wall = -2 * math.sqrt(P)
    x0, x1, ys = -6.6, -3.7, -2.1

    def sx(a):
        return x0 + (x1 - x0) * (a + 6.0) / 6.0

    bar = Line([x0, ys, 0], [x1, ys, 0], stroke_color=GRAY, stroke_width=3)
    ticks = VGroup()
    for v, tex in ((0, "0"), (a5, str(a5)), (wall, rf"-2\sqrt{{{P}}}")):
        t = Line([sx(v), ys - 0.13, 0], [sx(v), ys + 0.13, 0], stroke_color=GRAY, stroke_width=2.5)
        ticks.add(t, MathTex(tex, font_size=30, color=GRAY).next_to(t, DOWN, buff=0.1))
    name = MathTex("a_p", font_size=44, color=CORAL).move_to([(x0 + x1) / 2, ys + 0.45, 0])
    knob = Dot([sx(a5), ys, 0], radius=0.13, color=BLUE)
    slider = self.fixed(VGroup(bar, ticks, name, knob))
    knob.add_updater(lambda m: m.move_to([sx(aa.get_value()), ys, 0]))
    gen = MathTex("n_0^2", "+", "a_p", "n_0n_1", "+", r"p\,n_1^2", font_size=44, color=INK)
    gen[2].set_color(CORAL)
    old_tag, now_tag = now_tag, tag(Text("hypothetical", font_size=26, color=GRAY))
    self.caption("Hypothetical: a larger error would break through the floor.", run_time=0.35,
                 added=[FadeOut(old_tag)])
    self.card(gen, run_time=0.4, added=[FadeIn(slider), FadeIn(now_tag)])
    self.cam(center=self.at(0, 0, 1.7), phi=70, theta=-50, zoom=0.78, run_time=1.7, added=[
        to(floor, 0.45), aa.animate(rate_func=part_of(smooth, 0.1, 1)).set_value(wall)])
    self.orbit(0.06)
    self.wait(0.35)
    self.play(aa.animate.set_value(-5.2), run_time=0.9)
    self.until(35.0)

    # ================================================= beat 10: known mathematics (to 37.6)
    # The tag "hypothetical" stays until the bowl is the true one again.
    self.caption("Known mathematics: Hasse, Weil, and the Hodge index theorem.", run_time=0.8,
                 added=[aa.animate.set_value(float(a5))])
    self.card(None, run_time=0.35, added=[FadeOut(slider), FadeOut(now_tag)])
    self.cam(center=self.at(0, 0, 1.2), phi=66, theta=-42, zoom=0.88, run_time=1.4,
             added=[to(floor, 1.0)])
    self.until(37.6)

    # ================================================= beat 11: the square alone (to 39.8)
    self.caption("Can we take this square to the rational numbers?", run_time=0.35)
    k = 5.6 / (2 * HALF * SMALL)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.6, added=[
        gg.animate(rate_func=part_of(smooth, 0, 0.7)).set_value(0.0),
        floor.animate.scale(k, about_point=self.S),
        ApplyFunction(lambda m: op(m, 1.0).scale(k, about_point=self.S), edge),
        grid.animate.scale(k, about_point=self.S),
        self.deck.animate.set_stroke(opacity=0.35)])
    self.remove(bowl)


# ----------------------------------------------------------------------
# Act 8: Over the rationals, the square is missing (43 s)
# ----------------------------------------------------------------------
def act_08(self):
    rng = random.Random(8)
    DARK_OLIVE = "#5d6e45"
    VAULT = ("#8c8a84", "#d8d6cc", "#faf9f5")
    STONE = ("#4a4a4a", "#8c8a84", "#d8d6cc")
    FLOOR = ("#1b222a", "#27313b")

    # ------------------------------------------------------------ small helpers
    def in_scene_group(*mobs):
        g = VGroup(*mobs)
        self.add(g)
        return g

    def solid(mob):
        """Depth-sorted, but with its own colour."""
        for x in mob.family_members_with_points():
            x.set_shade_in_3d(True)
            x.self_lit = True
        return mob

    def glow_dot(r=0.14, color=INK):
        g = VGroup()
        for k, op in ((3.4, 0.05), (2.5, 0.09), (1.7, 0.20)):
            g.add(Dot(self.S, radius=r * k, color=color, fill_opacity=op))
        g.add(Dot(self.S, radius=r, color=color))
        return g

    def glow_line(a, b, color=INK, width=4):
        g = VGroup()
        for w, op in ((30, 0.06), (17, 0.12), (9, 0.25), (width, 1.0)):
            g.add(Line(a, b, stroke_color=color, stroke_width=w, stroke_opacity=op))
        return g

    tag_now = [None]

    def tag(text):
        """Animations that replace the small gray tag in the upper right corner."""
        out = []
        if tag_now[0] is not None:
            out.append(FadeOut(tag_now[0], rate_func=squish_rate_func(smooth, 0.0, 0.5)))
            tag_now[0] = None
        if text:
            t = Text(text, font_size=22, color=GRAY)
            t.to_corner(UR, buff=0.4)
            self.fixed(t)
            out.append(FadeIn(t, rate_func=squish_rate_func(smooth, 0.5, 1.0)))
            tag_now[0] = t
        return out

    def note(text, y):
        return Text(text, font_size=26, color=GRAY).move_to(self.at(0, y, 0))

    def darker(mob, k):
        def f(m):
            for x in m.family_members_with_points():
                x.fill_rgbas[:, :3] *= k
                x.stroke_rgbas[:, :3] *= k
            return m
        return ApplyFunction(f, mob)

    # ------------------------------------------------------------ star field
    stars = VGroup()
    for _ in range(150):
        a = rng.uniform(-32, 116) * DEGREES       # from straight down toward +y
        rho = rng.uniform(8.5, 14.0)
        pos = np.array([rng.uniform(-11, 11), rho * math.sin(a), -rho * math.cos(a)])
        dot = Dot(ORIGIN, radius=rng.uniform(0.018, 0.045), color=INK,
                  fill_opacity=rng.uniform(0.15, 0.6))
        dot.rotate(a, axis=RIGHT, about_point=ORIGIN)
        dot.shift(self.S + pos)
        stars.add(dot)
    solid(stars)

    # ============================================================ beat 1 (-> 4.8)
    half = 2.8
    square = lit_surface(lambda u, v: self.at(u, v, -0.06), (-half, half), (-half, half),
                         colors=("#3f4d5a", "#93a1ad"), resolution=(16, 16), opacity=0.32,
                         value=lambda p: -np.linalg.norm(p - self.S))
    low_edge = glow_line(self.at(-half, -half), self.at(half, -half))
    dashes = VGroup(*[
        DashedLine(self.at(*a), self.at(*b), dash_length=0.16, dashed_ratio=0.55,
                   stroke_color=GRAY, stroke_width=3)
        for a, b in (((-half, -half), (-half, half)), ((-half, half), (half, half)),
                     ((half, half), (half, -half)))])
    head = self.fixed(Text("Over the rationals,\nthe square is missing", font_size=72,
                           color=INK, weight=BOLD, line_spacing=0.9))
    if head.width > 12.4:
        head.scale_to_fit_width(12.4)
    self.play(FadeIn(stars), FadeIn(square), FadeIn(head), run_time=0.6)
    self.wait(1.55)
    self.play(FadeOut(head), run_time=0.55)
    self.until(4.8)

    # ============================================================ beat 2 (-> 8.0)
    missing = MathTex(r"\operatorname{Spec}\mathbb{Z}", r"\times",
                      r"\operatorname{Spec}\mathbb{Z}", font_size=48)
    missing[0].set_color(INK)
    missing[1].set_color(GRAY)
    missing[2].set_color(GRAY)
    missing.move_to(self.at(0, 0.2))
    self.caption("Nobody has this square. The paper keeps one side.", run_time=0.9,
                 added=[FadeOut(square), FadeIn(dashes), FadeIn(low_edge), dim(stars, 0.4)])
    self.play(Write(missing), run_time=0.9)
    self.wait(0.35)
    self.play(missing[0].animate.move_to(self.at(0, -half + 0.45)),
              missing[1].animate.set_opacity(0), missing[2].animate.set_opacity(0),
              run_time=0.7)
    self.until(8.0)

    # ============================================================ beat 3 (-> 12.4)
    EDGE = -1.0
    RAIL = 2.9
    edge = glow_line(self.at(-4.5, EDGE), self.at(4.5, EDGE))
    rail1 = Line(self.at(0, EDGE), self.at(0, EDGE + RAIL), stroke_color=GRAY, stroke_width=4)
    rail2 = rail1.copy()
    foot1, foot2 = glow_dot(0.09), glow_dot(0.09)
    bead1, bead2 = glow_dot(0.17), glow_dot(0.17)
    lab1 = MathTex("y", font_size=48, color=INK)
    lab2 = MathTex("F^n y", font_size=48, color=INK)
    sliders = VGroup(rail1, rail2, foot1, foot2, lab1, lab2, bead1, bead2)

    def place(x1, h1, x2, h2):
        rail1.move_to(self.at(x1, EDGE + RAIL / 2))
        rail2.move_to(self.at(x2, EDGE + RAIL / 2))
        foot1.move_to(self.at(x1, EDGE))
        foot2.move_to(self.at(x2, EDGE))
        bead1.move_to(self.at(x1, EDGE + h1))
        bead2.move_to(self.at(x2, EDGE + h2))
        lab1.move_to(self.at(x1 - 0.50, EDGE - 0.62))
        lab2.move_to(self.at(x2 + 0.84, EDGE - 0.52))

    MEET, LOCK = 0.4, 1.5

    def free(a):
        s = smooth(a)
        w = 1 - smooth(max(0.0, (a - 0.93) / 0.07))
        h1 = 1.45 + 0.95 * math.sin(TAU * 1.25 * a + 0.4)
        h2 = 1.45 + 1.00 * math.sin(TAU * 0.95 * a + 2.6)
        return (-3.4 + (MEET + 3.4) * s, LOCK + (h1 - LOCK) * w,
                3.6 + (MEET - 3.6) * s, LOCK + (h2 - LOCK) * w)

    place(*free(0.0))
    self.caption("Where two marks collide, their values lock. That is a crossing.",
                 run_time=0.45,
                 added=[FadeOut(missing), *tag("schematic, one side of the finite-field square")])
    self.cam(center=self.at(0, 0.0, 0), phi=24, theta=-90, zoom=1.15, run_time=0.9,
             added=[dashes.animate.stretch(0.02, 1, about_edge=DOWN).shift(UP * (EDGE + half)).set_opacity(0),
                    ReplacementTransform(low_edge, edge),
                    FadeIn(sliders, rate_func=squish_rate_func(smooth, 0.5, 1.0))])
    self.remove(dashes)
    self.play(UpdateFromAlphaFunc(sliders, lambda m, a: place(*free(a)), rate_func=linear),
              run_time=1.6)
    place(MEET, LOCK, MEET, LOCK)
    ring = Circle(radius=0.36, stroke_color=INK, stroke_width=6).move_to(self.at(MEET, EDGE + LOCK))
    ring_glow = glow(ring, INK, widths=((14, 0.25), (28, 0.10)))
    rings = VGroup(ring_glow, ring)
    equal = MathTex("=", font_size=48, color=INK).move_to(self.at(MEET + 0.02, EDGE - 0.55))
    self.play(FadeIn(rings, scale=0.3), FadeIn(equal), run_time=0.3)

    def together(m, a):
        h1 = LOCK + 0.8 * math.sin(TAU * a)
        place(MEET, h1, MEET, h1)

    self.play(UpdateFromAlphaFunc(sliders, together, rate_func=smooth),
              rings.animate.scale(1.5).set_stroke(opacity=0), run_time=0.95)
    self.remove(rings)
    self.until(12.4)

    # ============================================================ beat 4 (-> 17.4)
    h = 0.3
    SC = 1.9 / h                      # drawing units for 1 in log frequency
    X_I = -4.0                        # centre of band I = (0, h)
    D_END = (3.8 - X_I) / SC
    LEN = 5.2

    def count_error(p):
        pts = 1 + sum((y * y + y - x ** 3 + x) % p == 0 for x in range(p) for y in range(p))
        return p + 1 - pts

    a3 = count_error(3)
    theta3 = math.acos(a3 / (2 * math.sqrt(3)))

    def profile(u, v, c):
        return (1.35 + 0.12 * math.cos(TAU * v + c)) * (1 - (2 * u - 1) ** 6)

    def vault(cx, c, res=(22, 15), opacity=1.0, lift=0.0, cap=True, u0=0.0, u1=1.0):
        """The part u0 <= u <= u1 of a band; its near end is closed by a flat cap."""
        s = lit_surface(lambda u, v: self.at(cx + SC * h * (u - 0.5), LEN * (v - 0.5),
                                             lift + profile(u, v, c)),
                        (u0, u1), (0, 1), colors=VAULT, resolution=res, opacity=opacity)
        g = VGroup(s)
        if cap:
            us = np.linspace(u0, u1, 23)
            pts = [self.at(cx + SC * h * (u - 0.5), -LEN / 2, lift + profile(u, 0, c)) for u in us]
            pts += [self.at(cx + SC * h * (u - 0.5), -LEN / 2, lift) for u in (u1, u0)]
            # the thin stroke closes the seam between the two parts of band I
            face = VMobject(fill_color="#aaa79d", fill_opacity=opacity,
                            stroke_color="#aaa79d", stroke_width=1.2)
            face.set_points_as_corners(pts + [pts[0]])
            g.add(solid(face))
        return g

    def end_label(tex, cx):
        """A letter that stands upright on the near end of a band."""
        m = MathTex(tex, font_size=72, color="#2b2a27")
        m.rotate(90 * DEGREES, axis=RIGHT)
        return m.move_to(self.at(cx, -LEN / 2 - 0.02, 0.62))

    D = ValueTracker(0.36)
    # band I is cut where the shared part will begin: (h - (d - log 3)) of its length
    U_CUT = (D_END - math.log(3)) / h
    band_I1 = vault(X_I, 0.3, res=(12, 15), u1=U_CUT)
    band_I2 = vault(X_I, 0.3, res=(12, 15), u0=U_CUT)
    band_J = vault(X_I + SC * 0.36, 1.7)
    name_I = end_label("I", X_I)
    name_J = end_label("J", X_I + SC * 0.36)
    band_J.d = name_J.d = 0.36

    def follow(m):
        d = D.get_value()
        if abs(d - m.d) > 1e-9:
            m.shift(RIGHT * SC * (d - m.d))
            m.d = d

    floor = lit_surface(lambda u, v: self.at(u, v, -0.5), (-6.5, 6.5), (-3.5, 3.5),
                        colors=FLOOR, resolution=(13, 7),
                        value=lambda p: -np.linalg.norm((p - self.S) * np.array([0.6, 1, 0])))

    ARCH_Y = (-1.95, -0.65, 0.65, 1.95)

    def overlap(p, d):
        return max(0.0, h - abs(d - math.log(p)))

    def match_x(p, d):
        """x on band I of the middle of I and (J - log p)."""
        return X_I + SC * (d - math.log(p)) / 2

    def arches(p, d):
        g = VGroup()
        span = SC * math.log(p)
        x0 = match_x(p, d)
        for y in ARCH_Y:
            g.add(glow_tube(lambda s, y=y: self.at(x0 + span * s, y, 1.72 + 1.3 * math.sin(PI * s)),
                            (0, 1), color=OLIVE, radius=0.065, samples=16, sides=5))
        g.x_now, g.k_now = x0, 1.0

        def upd(m):
            dd = D.get_value()
            x = match_x(p, dd)
            if abs(x - m.x_now) > 1e-9:
                m.shift(RIGHT * (x - m.x_now))
                m.x_now = x
            k = min(1.0, overlap(p, dd) / 0.05)
            if abs(k - m.k_now) > 1e-9:
                for tube in m:
                    tube.core.set_fill(opacity=k)
                    tube.core.set_stroke(opacity=k)
                    for line, op in zip(tube.halo, (0.22, 0.09, 0.04)):
                        line.set_stroke(opacity=op * k)
                m.k_now = k

        g.add_updater(upd)
        upd(g)
        return g

    arch2 = arches(2, 0.36)
    arch3 = arches(3, 0.36)

    self.caption("In the paper, bands of log frequency replace the graphs.", run_time=0.4,
                 added=[FadeOut(sliders), FadeOut(edge), FadeOut(equal), dim(stars, 1.0),
                        *tag("schematic; at the end only the prime 3 is drawn")])
    self.cam(center=self.at(0, 0, 1.0), phi=52, theta=-82, zoom=0.79, run_time=1.7,
             added=[self.deck.animate.set_stroke(opacity=0), FadeIn(floor),
                    *[FadeIn(m, shift=OUT * 1.2) for m in (band_I1, band_I2, band_J)],
                    *[FadeIn(m, shift=OUT * 1.2, rate_func=squish_rate_func(smooth, 0.4, 1.0))
                      for m in (name_I, name_J)]])
    band_J.add_updater(follow)
    name_J.add_updater(follow)
    self.add(arch2, arch3)
    self.orbit(0.02)
    self.play(D.animate(rate_func=smooth).set_value(D_END), run_time=2.75)
    for m in (band_J, name_J, arch2, arch3):
        m.clear_updaters()
    self.remove(arch2)
    self.until(17.4)

    # ============================================================ beat 5 (-> 22.0)
    span3 = SC * math.log(3)
    x3 = match_x(3, D_END)
    gammas = [-60 * DEGREES, -84 * DEGREES, -40 * DEGREES, -72 * DEGREES]

    def stick():
        g = VGroup()
        g.add(glow_tube(lambda s: np.array([s, 0.0, 0.0]), (0, 0.56), color=DARK_OLIVE,
                        radius=0.055, samples=2, sides=6, halo=False).core)
        r = 0.13
        g.add(lit_surface(lambda u, v: np.array([0.62 + r * math.sin(v) * math.cos(u),
                                                 r * math.sin(v) * math.sin(u), r * math.cos(v)]),
                          (0, TAU), (0.01, PI - 0.01), colors=(DARK_OLIVE,), resolution=(8, 5),
                          value=lambda p: 0.0))
        g.base = [(x, x.points.copy()) for x in g.family_members_with_points()]
        return g

    def pose(g, x, y, z, angle):
        c, s = math.cos(angle), math.sin(angle)
        rot = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        centre = self.at(x, y, z)
        for x_, pts in g.base:
            x_.set_points(pts @ rot.T + centre)

    def travel(s):
        for g, y, gam in zip(arrows_J, ARCH_Y, gammas):
            pose(g, x3 + span3 * s, y, 1.88 + 1.3 * math.sin(PI * s), gam + theta3 * s)

    arrows_I = VGroup(*[stick() for _ in ARCH_Y])
    arrows_J = VGroup(*[stick() for _ in ARCH_Y])
    for g, y, gam in zip(arrows_I, ARCH_Y, gammas):
        pose(g, x3, y, 1.88, gam)
    travel(0.0)

    phase = MathTex(r"(t,\gamma)", r"\;\longleftrightarrow\;", r"(t+j\log p,", r"\gamma h_p^j",
                    r")", r",\quad", r"2\Re(h_p^j)", r"=", r"b(p^j)", font_size=40, color=INK)
    for i in (0, 3, 6):
        phase[i].set_color(OLIVE)
    phase[8].set_color(CORAL)
    phase_note = Text(f"here p = 3, turn {math.degrees(theta3):.0f}°; in the paper the phase is a unit quaternion",
                      font_size=22, color=GRAY)
    phase_card = VGroup(phase, phase_note).arrange(DOWN, buff=0.16)
    for i in range(5, 9):
        phase[i].set_opacity(0)

    self.caption("The paper states: each match arrives turned by the prime's angle.",
                 run_time=0.5, added=[FadeIn(arrows_I), *tag("schematic")])
    self.card(phase_card, run_time=0.5)
    self.add(arrows_J)
    self.play(UpdateFromAlphaFunc(arrows_J, lambda m, a: travel(a), rate_func=smooth), run_time=1.6)
    travel(1.0)

    # the turn, drawn beside the front arrow on J
    xj, yj, g0 = x3 + span3, ARCH_Y[0], gammas[0]
    zj = 1.88
    before = DashedLine(self.at(xj, yj, zj), self.at(xj + 0.95 * math.cos(g0), yj + 0.95 * math.sin(g0), zj),
                        dash_length=0.09, stroke_color=DARK_OLIVE, stroke_width=4)
    turn = ParametricFunction(lambda s: self.at(xj + 0.8 * math.cos(g0 + s), yj + 0.8 * math.sin(g0 + s), zj),
                              t_range=[0, theta3], stroke_color=DARK_OLIVE, stroke_width=7)
    self.play(FadeIn(before), Create(turn),
              *[phase[i].animate.set_opacity(1) for i in range(5, 9)], run_time=0.7)
    self.until(22.0)

    # ============================================================ beat 6 (-> 24.6)
    shared = overlap(3, D_END)
    left = X_I - SC * h / 2 + SC * (D_END - math.log(3))      # start of I and (J - log 3)
    right = left + SC * shared                                # its end, the end of I
    mid = (left + right) / 2

    def light_up(m):
        for x in m.family_members_with_points():
            for arr in (x.fill_rgbas, x.stroke_rgbas):
                arr[:, :3] = np.clip(0.35 * arr[:, :3] / 0.42 + 0.62, 0, 1) * np.array([1.0, 0.99, 0.95])
        return m

    # one closed upright triangle over the front edge of the shared part
    y_front = -LEN / 2
    z_base = max(profile(u, 0, 0.3) for u in np.linspace(0, 1, 41)) + 0.16
    z_top = z_base + 1.45

    def triangle(**style):
        t = Polygon(self.at(left, y_front, z_base), self.at(right, y_front, z_base),
                    self.at(mid, y_front, z_top), **style)
        t.joint_type = LineJointType.ROUND
        return t

    tent = VGroup(
        triangle(fill_color="#2b2a27", fill_opacity=1, stroke_color="#2b2a27", stroke_width=15),
        triangle(fill_color=INK, fill_opacity=0.38, stroke_color=INK, stroke_width=7))

    def arches_to_lines():
        """The solid arches leave; one quiet smooth line for each stays."""
        out = []
        for tube in arch3:
            out.append(tube.core.animate.set_opacity(0))
            out.append(tube.halo[0].animate.set_stroke(width=6, opacity=0.6))
            out += [line.animate.set_stroke(opacity=0) for line in tube.halo[1:]]
        return out


    ghost = vault(3.8, 1.7, res=(12, 8), opacity=0.25, lift=0.35, cap=False)
    overlap_tex = MathTex(r"\bigl|I\cap(J-j\log p)\bigr|", r"=", r"(h-|d-j\log p|)_+",
                          font_size=40, color=INK)
    overlap_note = Text(f"here h = {h}, d = {D_END:.3f}, p = 3, j = 1: shared length {shared:.3f}",
                        font_size=22, color=GRAY)
    overlap_card = VGroup(overlap_tex, overlap_note).arrange(DOWN, buff=0.16)

    self.orbit(-0.08)
    self.caption("The shared length is exactly our sliding tent.", run_time=0.4,
                 added=[FadeOut(arrows_I), FadeOut(arrows_J), FadeOut(before), FadeOut(turn),
                        # the front face of I stays light, so its dark letter stays readable
                        *[darker(m, 0.42) for m in (band_I1[0], band_I2[0], band_J)], darker(arch3, 0.45),
                        name_J.animate.set_color(INK), FadeIn(ghost)])
    self.card(overlap_card, run_time=0.8, added=[ghost.animate.shift(LEFT * span3)])
    self.play(ApplyFunction(light_up, band_I2[0]), darker(band_I1[1], 0.42),
              band_I2[1].animate.set_fill("#dcdace").set_stroke("#dcdace"),
              name_I.animate.shift(RIGHT * (mid - X_I)),
              FadeOut(ghost), *arches_to_lines(), FadeIn(tent, shift=OUT * 0.4), run_time=0.4)
    self.until(24.6)

    # ============================================================ beat 7 (-> 28.2)
    def plate_at(y, away):
        g = VGroup()
        for i in range(12):
            op = 0.17 * (1 - i / 12) ** 1.6
            g.add(Rectangle(width=9.0, height=0.1, stroke_width=0, fill_color=GRAY, fill_opacity=op)
                  .move_to(self.at(0, y + away * (0.14 + 0.1 * i))))
        for w, hh, op in ((9.7, 0.62, 0.06), (9.35, 0.4, 0.12)):
            g.add(RoundedRectangle(width=w, height=hh, corner_radius=hh / 2.1, stroke_width=0,
                                   fill_color=GRAY, fill_opacity=op).move_to(self.at(0, y)))
        g.add(Rectangle(width=9.0, height=0.18, stroke_width=0, fill_color="#d8d6cc", fill_opacity=1)
              .move_to(self.at(0, y)))
        return g

    energy = MathTex(r"E(P,w-\mu)", r"=", r"-d(K_w(P))", r"-", r"(w-\mu)\nu", r"\ge 0",
                     font_size=64, color=INK)
    energy[0].set_color(GRAY)
    energy[4].set_color(GRAY)
    energy.move_to(self.at(0, 0.8))
    plate = plate_at(-0.6, -1)
    e_note = note("E is the energy here, not the curve", -2.35)

    self.caption("The paper states: the cost of all conditions has a floor.", run_time=0.45,
                 added=[FadeOut(m) for m in (tent, arch3)])
    self.card(None, run_time=0.25, added=tag(None))
    going = [FadeOut(m, rate_func=squish_rate_func(smooth, 0.0, 0.6))
             for m in (floor, band_I1, band_I2, band_J, name_I, name_J)]
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.2,
             added=[self.deck.animate.set_stroke(opacity=0.35), dim(stars, 0.35), *going,
                    FadeIn(plate, rate_func=squish_rate_func(smooth, 0.45, 1.0)),
                    FadeIn(energy[0], rate_func=squish_rate_func(smooth, 0.5, 0.9)),
                    FadeIn(energy[1], rate_func=squish_rate_func(smooth, 0.6, 1.0))])
    self.play(LaggedStart(*[FadeIn(energy[i], shift=RIGHT * 0.15) for i in range(2, 6)],
                          lag_ratio=0.35), run_time=1.0)
    self.play(FadeIn(e_note), run_time=0.3)
    self.until(28.2)

    # ============================================================ beat 8 (-> 32.4)
    saving = MathTex(r"\mathcal R(P)", r"{}-{}", r"\mu\nu", r"\le", r"\sum_I\xi(P_I)",
                     font_size=80, color=INK)
    saving[0].set_color(CORAL)
    saving[2].set_color(GRAY)
    saving[4].set_color(GRAY)
    saving.move_to(self.at(0, 0.45))
    s_note = note("uses the local bound for shared conditions", -1.5)
    plate_hi = plate_at(2.2, 1)
    self.caption("So the saving from shared conditions has a ceiling, it states.", run_time=0.45,
                 added=[FadeOut(e_note)])
    # (w - mu) nu has the glyphs ( w - mu ) nu : mu is glyph 3 and nu is glyph 5
    self.play(ReplacementTransform(energy[4][3], saving[2][0]),
              ReplacementTransform(energy[4][5], saving[2][1]),
              *[FadeOut(energy[4][i], rate_func=squish_rate_func(smooth, 0, 0.4)) for i in (0, 1, 2, 4)],
              *[FadeOut(energy[i], rate_func=squish_rate_func(smooth, 0, 0.4)) for i in (0, 1, 2, 3, 5)],
              *[FadeIn(saving[i], rate_func=squish_rate_func(smooth, 0.55, 1.0)) for i in (0, 1, 3, 4)],
              FadeOut(plate, shift=UP * 0.5, rate_func=squish_rate_func(smooth, 0, 0.45)),
              FadeIn(plate_hi, shift=UP * 0.6, rate_func=squish_rate_func(smooth, 0.45, 1.0)),
              run_time=1.6)
    plate = plate_hi
    self.remove(*energy.get_family(), *saving.get_family())
    self.add(saving)
    self.play(Indicate(saving[0], scale_factor=1.18, color=CORAL), FadeIn(s_note), run_time=0.75)
    self.until(32.4)

    # ============================================================ beat 9 (-> 34.8)
    sign_glow = glow(saving[3], INK, widths=((8, 0.30), (20, 0.14), (36, 0.07)))
    self.caption("But the bound works in one direction only.", run_time=0.4)
    others = [saving[0], saving[1], saving[2], saving[4], plate, s_note]
    # the frame centre is a little below the sign: the subscript I ends above the caption
    self.zoom_to(saving[3].get_center() + DOWN * 0.27, zoom=2.6, run_time=1.1,
                 added=[*[dim(m, 0.15) for m in others[:-1]], dim(s_note, 0.0), dim(stars, 0.08),
                        FadeIn(sign_glow)])
    self.until(34.8)

    # ============================================================ beat 10 (-> 36.8)
    self.caption("Most of the paper's work lies in this construction.", run_time=0.4)
    self.pull_back(run_time=1.0, added=[*[dim(m, 1.0) for m in others], dim(stars, 0.35),
                                        FadeOut(sign_glow)])
    self.until(36.8)

    # ============================================================ beat 11 (-> 40.0)
    TOP, THICK, Y0 = 2.0, 0.35, -0.75
    RAD = 0.07

    def uneven(x, y):
        return 0.035 * math.sin(2.3 * x + 0.7) * math.cos(1.9 * y) + 0.02 * math.sin(5.1 * x - 2.0 * y)

    stone_light = lambda p: 0.5 * math.sin(1.7 * p[0]) + 0.4 * math.cos(2.3 * p[1] + p[0])
    ceiling = VGroup(
        lit_surface(lambda u, v: self.at(u, v, TOP + THICK + uneven(u, v)), (-5, 5), (Y0, Y0 + 4),
                    colors=("#63625e", "#7b7973"), resolution=(28, 10), value=stone_light),
        lit_surface(lambda u, v: self.at(u, Y0, TOP + v * (THICK + uneven(u, Y0))), (-5, 5), (0, 1),
                    colors=("#a8a59c", "#d8d6cc"), resolution=(24, 1), value=stone_light),
        lit_surface(lambda u, v: self.at(5, u, TOP + v * (THICK + uneven(5, u))), (Y0, Y0 + 4), (0, 1),
                    colors=STONE[:2], resolution=(8, 1), value=stone_light),
    )

    # loose thread: middle height m, amplitude amp, phase trembles with the clock
    M, FLAT, Y_T, CLOCK = ValueTracker(-0.3), ValueTracker(0.0), ValueTracker(-0.6), [0.0]
    AMP, SIDES = 0.42, 6
    xs = np.linspace(-5, 5, 41)
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    angles = np.linspace(0, TAU, SIDES, endpoint=False)

    def shades(color):
        out = []
        for k in range(SIDES):
            a = angles[k] + PI / SIDES
            lit = max(0.0, float(np.dot([0, math.cos(a), math.sin(a)], light)))
            rgb = np.array(ManimColor(color).to_rgb()) * (0.62 + 0.55 * lit)
            out.append(ManimColor(tuple(np.clip(rgb, 0, 1))))
        return out

    warm, cold = shades(CORAL), shades(BLUE)
    thread = VGroup()
    for _ in range(len(xs) - 1):
        for _k in range(SIDES):
            f = VMobject(fill_opacity=1, stroke_width=0.7)
            f.set_points_as_corners([ORIGIN, RIGHT, UP, ORIGIN, ORIGIN])
            f.state = None
            thread.add(f)
    solid(thread)

    def shape_thread(m, dt=0.0):
        CLOCK[0] += dt
        c = CLOCK[0]
        ph = 0.30 * math.sin(5.3 * c) + 0.12 * math.sin(13.0 * c)
        wave = AMP * np.sin(1.7 * xs + ph) * np.cos(0.6 * xs + 0.4) + 0.025 * np.sin(6 * xs + 17 * c)
        fl = FLAT.get_value()
        base_z = min(M.get_value(), TOP - RAD - float(wave.max()))     # stopped by the slab
        ys = Y_T.get_value() + math.sin(fl * PI / 2) * wave
        zs = base_z + math.cos(fl * PI / 2) * wave
        pts = np.stack([xs, ys, zs], axis=1) + self.S
        tan = np.gradient(pts, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        n1 = np.array([0.0, 1.0, 0.0]) - tan * tan[:, 1:2]
        n1 /= np.linalg.norm(n1, axis=1, keepdims=True)
        n2 = np.cross(tan, n1)
        rings_ = [pts + RAD * (math.cos(a) * n1 + math.sin(a) * n2) for a in angles]
        for i in range(len(xs) - 1):
            up = wave[i] + wave[i + 1] >= 0
            for k in range(SIDES):
                j = (k + 1) % SIDES
                f = m[i * SIDES + k]
                q = rings_[k][i]
                f.set_points_as_corners([q, rings_[k][i + 1], rings_[j][i + 1], rings_[j][i], q])
                if f.state is not up:
                    col = (warm if up else cold)[k]
                    f.set_fill(col)
                    f.set_stroke(col)
                    f.state = up

    shape_thread(thread)
    self.caption("There is a ceiling. The sum can still fall.", run_time=0.4,
                 added=[FadeOut(saving), FadeOut(s_note), *tag("schematic")])
    self.cam(center=self.at(0, 0, 0.2), phi=76, theta=-80, zoom=0.95, run_time=1.35,
             added=[self.deck.animate.set_stroke(opacity=0), dim(stars, 1.0),
                    FadeOut(plate, rate_func=squish_rate_func(smooth, 0, 0.5)),
                    FadeIn(ceiling, shift=np.array([0, Y0 - 2.2, TOP])), FadeIn(thread)])
    thread.add_updater(shape_thread)
    self.orbit(0.05)
    self.play(M.animate(rate_func=rush_into).set_value(1.75), run_time=0.45)
    self.play(M.animate(rate_func=smooth).set_value(-1.6), run_time=0.85)
    self.until(40.0)

    # ============================================================ beat 12 (-> 41.8)
    self.caption("What stops it from falling?", run_time=0.3, added=[FadeOut(ceiling), *tag(None)])
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.35,
             added=[self.deck.animate.set_stroke(opacity=0.35), M.animate.set_value(0.0),
                    FLAT.animate.set_value(1.0), Y_T.animate.set_value(0.0)])
    self.until(41.75)


# ----------------------------------------------------------------------
# Act 9: One bound, used twice (45 s)
# ----------------------------------------------------------------------
def act_09(self):
    rng = random.Random(9)
    PALE = "#d8d6cc"
    RAMP = np.array([ManimColor(c).to_rgb() for c in ("#1b2a3d", OLIVE, PALE)], dtype=float)
    BACK = np.array(ManimColor(BG).to_rgb(), dtype=float)
    LIGHT = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    # ------------------------------------------------------------ state
    # Every moving thing reads its state from these trackers.
    T = {k: ValueTracker(v) for k, v in dict(
        # thread_B: middle height, amplitude, opacity, base y, lay (0 flat, 1 upright), lower stop
        m=0.0, amp=0.30, th=0.0, ty=-1.55, lay=0.0, stop=-9.0,
        # reliefs: unfolding, vertical shift, opacity, and the sign s on band J
        gp=0.0, dp=0.0, op=0.0, gm=0.0, dm=0.0, om=0.0, s=1.0,
        # sign_plus and sign_minus: position, size, opacity, glow
        px=0.0, py=0.0, pz=0.0, ps=1.0, po=0.0, pg=0.0,
        mx=0.0, my=0.0, mz=0.0, ms=1.0, mo=0.0, mg=0.0,
        # letters A and B, column_A, bracket
        lb=0.0, col=0.0, br=0.0,
    ).items()}

    def val(k):
        return T[k].get_value()

    def to(rate=smooth, **kw):
        return [T[k].animate(rate_func=rate).set_value(v) for k, v in kw.items()]

    def window(a, b, rate=smooth):
        """The part of the play between the fractions a and b."""
        return squish_rate_func(rate, a, b)

    def lerp(a, b, t):
        return a + (b - a) * t

    def polyline(pts):
        """Cubic points of a polyline."""
        p, q = pts[:-1], pts[1:]
        return np.stack([p, p + (q - p) / 3, p + 2 * (q - p) / 3, q], axis=1).reshape(-1, 3)

    # ------------------------------------------------------------ thread_B
    clock = {"phase": 0.0}
    TX = np.linspace(-5.2, 5.2, 209)

    def ceiling_z():
        return 2.7 - 0.6 * 3.0 + val("dp")      # lowest hills of the upper relief

    def thread_height():
        v = val("m") + val("amp") * np.sin(1.7 * TX + clock["phase"]) * np.cos(0.6 * TX + 0.4)
        if val("lay") > 0.5:                    # soft contact with the two reliefs
            k = 0.035
            top, low = ceiling_z() - 0.05, val("stop") + 0.05
            v = top - k * np.logaddexp(0.0, (top - v) / k)
            v = low + k * np.logaddexp(0.0, (v - low) / k)
        return v

    # (stroke width, opacity, brightness, lift)
    LAYERS = [(46, 0.035, 1.0, 0), (28, 0.08, 1.0, 0), (15, 0.20, 1.0, 0),
              (8.5, 1.0, 0.62, 0), (6.0, 1.0, 1.0, 0.004), (1.8, 0.75, 1.45, 0.018)]
    thread = VGroup()
    for w, o, bright, lift in LAYERS:
        for sign, col in ((1, CORAL), (-1, BLUE)):
            line = VMobject()
            rgb = np.clip(np.array(ManimColor(col).to_rgb()) * bright, 0, 1)
            line.set_stroke(ManimColor(tuple(rgb)), width=w, opacity=0).set_fill(opacity=0)
            line.spec9 = (sign, o, lift)
            thread.add(line)
    thread.set_z_index(6)

    def update_thread(g, dt=0.0):
        clock["phase"] += 2.4 * dt
        v = thread_height()
        lay = val("lay") * PI / 2
        e = np.array([0.0, math.cos(lay), math.sin(lay)])
        base = self.at(0, val("ty"), 0)
        pts = base + np.outer(TX, RIGHT) + np.outer(v, e)
        runs = {1: [], -1: []}
        segs = polyline(pts).reshape(-1, 4, 3)
        for i in range(len(TX) - 1):
            a, b = v[i], v[i + 1]
            if a * b < 0:
                q = pts[i] + (pts[i + 1] - pts[i]) * (a / (a - b))
                runs[1 if a > 0 else -1].append(polyline(np.array([pts[i], q])))
                runs[1 if b > 0 else -1].append(polyline(np.array([q, pts[i + 1]])))
            else:
                runs[1 if a + b > 0 else -1].append(segs[i])
        for line in g:
            sign, o, lift = line.spec9
            part = runs[sign]
            line.points = (np.concatenate(part) + lift * e) if part else np.zeros((0, 3))
            line.set_stroke(opacity=o * val("th"))

    thread.add_updater(update_thread)

    # ------------------------------------------------------------ the two reliefs
    def soft_band(x, c):
        return np.maximum(0.0, 1.0 - ((x - c) / 2.2) ** 6)

    half = np.array([0.0, 0.3, 0.52, 0.68, 0.79, 0.87, 0.93, 0.97, 1.0])
    nodes = 2.2 * np.concatenate([-half[:0:-1], half])
    GX = np.concatenate([[-5.4], nodes - 2.9, [0.0], nodes + 2.9, [5.4]])
    GY = np.linspace(-2.2, 2.2, 19)

    def bracket_value(x, y, s):
        """e_I (2 + cos phi) + e_J (2 + s cos phi): the scaled height e^{t/2} P."""
        c = np.cos(TAU * (y + 2.2) / 4.4)
        return soft_band(x, -2.9) * (2 + c) + soft_band(x, 2.9) * (2 + s * c)

    def make_relief(upper):
        faces = VGroup()
        for _ in range((len(GX) - 1) * (len(GY) - 1)):
            f = VMobject(shade_in_3d=True)
            f.set_fill(INK, opacity=0).set_stroke(INK, width=0.8, opacity=0)
            f.self_lit = True
            faces.add(f)
        rim = VMobject().set_stroke(PALE, width=2.6, opacity=0)
        group = VGroup(faces, rim)
        X, Y = np.meshgrid(GX, GY, indexing="ij")
        RX = np.linspace(-5.4, 5.4, 241)
        memo = {}

        def update(_g):
            if upper:
                g, d, o, s = val("gp"), val("dp"), val("op"), 1.0
            else:
                g, d, o, s = val("gm"), val("dm"), val("om"), val("s")
            state = (g, d, o, s)
            if memo.get("s") == state:
                return
            memo["s"] = state
            sg = -1.0 if upper else 1.0

            def height(b):
                # The upper one comes down while it unfolds; the lower one stays above the floor.
                return sg * (-2.7 + 0.6 * g * b) + (1.4 * (1 - g) if upper else 0.0) + d

            b = bracket_value(X, Y, s)
            P = np.stack([X, Y, height(b)], axis=-1) + self.S
            a, bb, c, e = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]
            n = np.cross(c - a, e - bb)
            n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
            lit = np.abs(n @ LIGHT)
            level = np.clip((b[:-1, :-1] + b[1:, :-1] + b[1:, 1:] + b[:-1, 1:]) / 12.0, 0, 1) * 2
            i = np.minimum(level.astype(int), 1)
            rgb = RAMP[i] + (level - i)[..., None] * (RAMP[i + 1] - RAMP[i])
            rgb = np.clip(rgb * (1.2 * (0.42 + 0.58 * lit))[..., None]
                          + 0.18 * (lit ** 12)[..., None], 0, 1)
            corners = np.stack([a, bb, c, e, a], axis=2)
            p, q = corners[:, :, :-1], corners[:, :, 1:]
            cubic = np.stack([p, p + (q - p) / 3, p + 2 * (q - p) / 3, q], axis=3)
            nx, ny = lit.shape
            cubic = cubic.reshape(nx * ny, 16, 3)
            rgba = np.concatenate([rgb, np.full((nx, ny, 1), o)], axis=2).reshape(-1, 1, 4)
            for k, f in enumerate(faces):
                f.points = cubic[k]
                f.fill_rgbas = rgba[k].copy()
                f.stroke_rgbas = rgba[k].copy()
            rz = height(bracket_value(RX, -2.2, s))
            rim.points = polyline(np.stack([RX, np.full_like(RX, -2.2), rz], axis=1) + self.S)
            rim.set_stroke(opacity=0.85 * o)

        group.add_updater(update, call_updater=True)
        return group

    relief_plus = make_relief(True)
    relief_minus = make_relief(False)

    # ------------------------------------------------------------ labels that face the camera
    def billboard(mob, place, size, opacity, glow_layers=None, glow_op=None):
        parts = [(x, x.points - mob.get_center(), 1.0) for x in mob.family_members_with_points()]
        group = VGroup(mob)
        if glow_layers is not None:
            group.add(glow_layers)
            parts += [(x, x.points - mob.get_center(), x.get_stroke_opacity())
                      for x in glow_layers.family_members_with_points()]
        solid = len(mob.family_members_with_points())

        def update(_g):
            turn = self.camera.generate_rotation_matrix()
            centre = place()
            k = size()
            for i, (x, base, o) in enumerate(parts):
                x.points = (base * k) @ turn + centre
                if i < solid:
                    x.set_fill(opacity=opacity())
                else:
                    x.set_stroke(opacity=o * glow_op() * opacity())

        group.set_z_index(4)
        group.add_updater(update, call_updater=True)
        return group

    HALO = ((7, 0.30), (20, 0.13), (42, 0.07))

    def sign_label(tex, k):
        glyph = MathTex(tex, font_size=96, color=INK)
        glyph_size = (glyph.width, glyph.height)
        lab = billboard(glyph, lambda: self.at(val(k + "x"), val(k + "y"), val(k + "z")),
                        lambda: val(k + "s"), lambda: val(k + "o"),
                        glow(glyph, INK, HALO), lambda: val(k + "g"))
        return lab, glyph_size

    # ------------------------------------------------------------ beat 1: headline
    self.add(thread)
    self.play(*to(th=0.3), run_time=0.2)
    self.headline("One bound, used twice", hold=1.2, size=84)
    self.until(4.6)

    thread.set_z_index(0)                       # from here on it stays under the captions

    # ------------------------------------------------------------ beat 2: the formula
    formula = MathTex(r"e^{t/2}", r"P_\pm(t,\gamma)", r"=", r"1_I(t)", r"(2+u(\gamma))",
                      r"+", r"1_J(t)", r"(2", r"\pm", r"v(\gamma))", color=INK)
    formula[0].set_color(GRAY)
    formula[4].set_color(OLIVE)
    formula[9].set_color(OLIVE)
    formula.scale_to_fit_width(12.4).move_to(self.at(0, 0.35))
    glyphs = [(i, x, x.points.copy()) for i, part in enumerate(formula)
              for x in part.family_members_with_points()]
    for i, x, _ in glyphs:
        x.set_fill(opacity=1.0 if i == 8 else 0.82)
    c8 = formula[8].get_center()
    mark_width = formula[8].width
    mark_height = formula[8].height
    mark_glow = glow(formula[8], INK, HALO)
    glow_parts = [(x, x.points.copy(), x.get_stroke_opacity())
                  for x in mark_glow.family_members_with_points()]

    GROW = 4.0                                  # at zoom 3 the mark is 60 percent of the frame height

    def set_formula(rest, mark, grow, shine, near=1.0):
        """Opacity of the rest, opacity of the mark, growth of the mark, its glow.

        ``near`` scales the two neighbours of the mark, which the large mark covers.
        """
        k = 1 + (GROW - 1) * grow
        for i, x, base in glyphs:
            if i == 8:
                x.points = c8 + (base - c8) * k
                x.set_fill(opacity=mark)
            else:
                x.set_fill(opacity=rest * (near if i in (7, 9) else 1.0))
        for x, base, o in glow_parts:
            x.points = c8 + (base - c8) * k
            x.set_stroke(opacity=o * shine)

    self.caption("Two profiles that differ in one small sign.", run_time=0.5,
                 added=to(ty=-2.4, th=0.4))
    self.play(Write(formula), run_time=3.0)
    set_formula(0.82, 1.0, 0, 0)
    self.add(mark_glow)
    self.play(UpdateFromAlphaFunc(formula, lambda _m, a: set_formula(0.82, 1.0, 0, 0.35 * a)),
              run_time=0.5)
    self.until(9.0)

    # ------------------------------------------------------------ beat 3: THE BIG ZOOM
    self.caption("One small mark: plus or minus.", run_time=0.4)
    self.zoom_to(self.S + (c8 - self.S), zoom=3.0, run_time=3.4, added=[
        UpdateFromAlphaFunc(
            formula, lambda _m, a: set_formula(lerp(0.82, 0.08, min(1, 1.6 * a)), 1.0, a,
                                               lerp(0.35, 1.0, a), 1 - smooth(min(1, a / 0.28))),
            rate_func=rate_functions.smootherstep),
        *to(window(0.0, 0.2), th=0.08)])
    self.until(14.6)

    # ------------------------------------------------------------ beat 4: the mark comes apart
    self.caption("The sign comes apart into two cases.", run_time=0.4)
    # The two signs take the place of the grown mark, bar on bar, and then part.
    sign_plus, size_p = sign_label("+", "p")
    sign_minus, size_m = sign_label("-", "m")
    at8 = c8 - self.S
    for k, (w, h) in (("p", size_p), ("m", size_m)):
        size = GROW * mark_width / w
        edge = GROW * mark_height / 2 - h * size / 2
        T[k + "x"].set_value(at8[0])
        T[k + "y"].set_value(at8[1] + (edge if k == "p" else -edge))
        T[k + "s"].set_value(size)
        T[k + "g"].set_value(1.0)
        T[k + "o"].set_value(1.0)
    self.add(sign_plus, sign_minus)
    set_formula(0.08, 0.0, 0, 0, 0.0)

    def pull(_m, a):
        back = smooth(min(1, a / 0.35))
        near = smooth(min(1, max(0, (a - 0.38) / 0.25)))    # the space between the signs is free
        set_formula(lerp(0.08, 0.6, back), 0.6 * near, 0, 0, near)

    self.pull_back(run_time=2.6, added=[
        UpdateFromAlphaFunc(formula, pull, rate_func=linear),
        *to(window(0.0, 0.5), ps=1.25, ms=1.25),
        *to(py=2.0, pz=2.7, my=-1.7, mz=-2.7),  # in step with the camera: both stay in the frame
        *to(window(0.0, 0.4), th=0.0)])
    self.until(17.8)

    # ------------------------------------------------------------ beat 5: the two reliefs
    floor = VGroup()
    fx, fy = np.linspace(-11, 11, 23), np.linspace(-6.0, 9.0, 16)
    dark, light = (np.array(ManimColor(c).to_rgb()) for c in ("#1b222a", "#33414e"))
    for x0, x1 in zip(fx, fx[1:]):
        for y0, y1 in zip(fy, fy[1:]):
            r = math.hypot((x0 + x1) / 2 / 10.5, ((y0 + y1) / 2 - 0.6) / 7.2)
            k = max(0.0, 1 - r) ** 1.1
            c = BACK + (dark + (light - dark) * k - BACK) * min(1.0, 1.5 * k)
            tile = Polygon(self.at(x0, y0, -3.2), self.at(x1, y0, -3.2), self.at(x1, y1, -3.2),
                           self.at(x0, y1, -3.2), shade_in_3d=True)
            tile.set_fill(ManimColor(tuple(c)), opacity=1)
            tile.set_stroke(ManimColor(tuple(c)), width=0.8, opacity=1)
            tile.self_lit = True
            floor.add(tile)
    sky = VGroup()
    for i in range(9):
        disc = Circle(radius=1.0, shade_in_3d=True).stretch(9.5 - 0.95 * i, 0).stretch(4.6 - 0.45 * i, 1)
        disc.rotate(PI / 2, axis=RIGHT).move_to(self.at(0, 8.5, 0.4))
        disc.set_fill("#3f4d5a", opacity=0.04).set_stroke(width=0)
        disc.self_lit = True
        sky.add(disc)
    for _ in range(90):
        star = Dot(self.at(rng.uniform(-13, 13), rng.uniform(5.5, 8.3), rng.uniform(-3.0, 7.0)),
                   radius=rng.choice([0.012, 0.018, 0.028]), shade_in_3d=True)
        star.rotate(PI / 2, axis=RIGHT)
        star.set_fill(INK, opacity=rng.uniform(0.25, 0.8)).set_stroke(width=0)
        star.self_lit = True
        sky.add(star)

    tag = Text("schematic slice, scaled height", font_size=22, color=GRAY)
    tag.to_corner(UR, buff=0.4)
    self.fixed(tag)

    self.caption("Only the second band changes: its hills become valleys.", run_time=0.4,
                 added=[UpdateFromAlphaFunc(
                     formula, lambda _m, a: set_formula(0.6 * (1 - a), 0.6 * (1 - a), 0, 0))])
    self.remove(formula, mark_glow)
    self.add(relief_plus, relief_minus)
    # Zoom and centre keep the lower relief above the caption during the whole sweep.
    self.cam(center=self.at(0, 0, -0.25), phi=70, theta=-80, zoom=0.70, run_time=2.2, added=[
        FadeIn(floor), FadeIn(sky), FadeIn(tag, rate_func=window(0.65, 1.0)),
        self.deck.animate(rate_func=window(0, 0.4)).set_stroke(opacity=0),
        *to(window(0.2, 0.98), gp=1.0, gm=1.0), *to(window(0.22, 0.45), op=1.0, om=1.0),
        *to(px=-6.75, py=0.0, pz=2.2, ps=0.95, pg=0.25, po=0.75,
            mx=-6.75, my=0.0, mz=-2.2, ms=0.95, mg=0.25, mo=0.75)])
    self.orbit(-0.03)
    self.play(*to(s=-1.0), run_time=1.5)
    self.until(22.4)

    # ------------------------------------------------------------ beat 6: B and A
    COL = (6.95, -1.0)
    sides = 20
    column = VGroup()
    for _ in range(sides + 1):
        f = VMobject(shade_in_3d=True)
        f.set_fill(GRAY, opacity=1).set_stroke(GRAY, width=0.7, opacity=1)
        f.self_lit = True
        column.add(f)
    ang = np.linspace(0, TAU, sides + 1)
    grey = np.array(ManimColor(GRAY).to_rgb())

    def column_top():
        waver = 1 + 0.035 * math.sin(1.9 * clock["phase"] / 2.4 + 0.6)
        return -1.3 + 2.6 * waver * val("col")

    def update_column(g):
        top, o = column_top(), min(1.0, 4 * val("col"))
        ring = np.stack([COL[0] + 0.25 * np.cos(ang), COL[1] + 0.25 * np.sin(ang), 0 * ang], axis=1)
        low, high = ring + self.at(0, 0, -1.3), ring + self.at(0, 0, top)
        for i in range(sides):
            f = g[i]
            f.points = polyline(np.array([low[i], low[i + 1], high[i + 1], high[i], low[i]]))
            mid = (ang[i] + ang[i + 1]) / 2
            lit = max(0.0, float(np.dot([math.cos(mid), math.sin(mid), 0], LIGHT)))
            rgb = np.clip(grey * (0.30 + 0.85 * lit), 0, 1)
            f.fill_rgbas = np.array([[*rgb, o]])
            f.stroke_rgbas = np.array([[*rgb, o]])
        g[sides].points = polyline(high)
        g[sides].fill_rgbas = np.array([[*np.clip(grey * 1.1, 0, 1), o]])
        g[sides].stroke_rgbas = np.array([[*np.clip(grey * 1.1, 0, 1), o]])

    column.add_updater(update_column, call_updater=True)
    letter_a = billboard(MathTex("A", font_size=60, color=GRAY),
                         lambda: self.at(COL[0], COL[1], column_top() + 0.5),
                         lambda: 1.0, lambda: val("col"))
    letter_b = billboard(MathTex("B", font_size=60, color=CORAL),
                         lambda: self.at(-6.1, -2.45, val("m") * 0.35),
                         lambda: 1.0, lambda: val("lb"))

    T["lay"].set_value(1.0)
    T["ty"].set_value(-2.45)
    self.add(column, letter_a, letter_b)
    self.orbit(-0.05)
    self.caption("B adds the errors. The paper bounds A by a separate argument.", run_time=0.5,
                 added=to(th=1.0, lb=1.0))
    self.play(*to(col=1.0), run_time=1.4)
    self.until(26.4)

    # ------------------------------------------------------------ beat 7: plus gives a ceiling
    plus = MathTex("A", "+", "B", r"\le", "C", font_size=46, color=INK)
    plus[0].set_color(GRAY)
    plus[2].set_color(CORAL)
    minus = MathTex("A", "-", "B", r"\le", "C", font_size=46, color=INK)
    minus[0].set_color(GRAY)
    minus[2].set_color(BLUE)
    self.orbit(-0.035)
    self.caption("The paper states: with plus, the errors meet a ceiling.", run_time=0.5)
    # One descent over both plays: 0.8 s speeding up, 2.0 s slowing down.
    self.card(plus, run_time=0.8,
              added=to(rate_functions.ease_in_quad, dp=-0.55 * 0.8 / 2.8))
    self.play(*to(rate_functions.ease_out_quad, dp=-0.55), *to(window(0.0, 0.85), m=0.2),
              *to(window(0, 0.4), po=1.0, pg=1.0),
              Indicate(plus[1], scale_factor=1.3, color=INK), run_time=2.0)
    self.until(30.4)

    # ------------------------------------------------------------ beat 8: but they can fall
    self.orbit(-0.015)
    self.caption("But they can still fall.", run_time=0.4, added=to(pg=0.35, po=0.8))
    self.play(*to(m=-0.8), run_time=0.9)
    self.until(32.0)

    # ------------------------------------------------------------ beat 9: minus gives a floor
    self.orbit(0.02)                            # the drift turns back toward the front view
    # The plate of the card grows downward and takes the second line.
    minus.next_to(plus, DOWN, buff=0.15)
    for i in range(5):
        minus[i].set_x(plus[i].get_x())
    self.fixed(minus)
    card = self._card
    plate = card[0]
    tall = plate.get_top()[1] - minus.get_bottom()[1] + 0.2
    self.caption("The paper states: with minus, they meet a floor.", run_time=0.5,
                 added=[plate.animate.stretch_to_fit_height(tall).align_to(plate, UP),
                        FadeIn(minus, rate_func=window(0.4, 1.0))])
    self.remove(minus)                          # from here on it is a part of the card
    card.add(minus)
    T["stop"].set_value(-1.35)
    self.play(*to(dm=0.55, stop=-0.35, m=0.0), *to(window(0, 0.4), mo=1.0, mg=1.0),
              Indicate(minus[1], scale_factor=1.3, color=INK), run_time=2.2)
    self.until(36.0)

    # ------------------------------------------------------------ beat 10: held, not zero
    self.orbit(0.02)
    self.play(*to(amp=0.16), run_time=1.6)
    self.until(38.4)

    # ------------------------------------------------------------ beat 11: the trap
    gap = VGroup()
    top, low = ceiling_z(), -2.7 + 1.8 + val("dm")
    for a, b in (((-5.55, low), (-5.55, top)), ((-5.55, top), (-5.33, top)),
                 ((-5.55, low), (-5.33, low)), ((-5.55, 0), (-5.41, 0))):
        gap.add(Line(self.at(a[0], -2.45, a[1]), self.at(b[0], -2.45, b[1]),
                     stroke_color=INK, stroke_width=3))
    gap.set_z_index(5)
    trap = MathTex("|B|", r"\le", "C", "-", "A", font_size=60, color=INK)
    trap[0].set_color(CORAL)
    trap[4].set_color(GRAY)
    middle = (plus.get_y() + minus.get_y()) / 2
    self.orbit(0.03)
    self.caption("The same bound holds for both signs. The errors are trapped.", run_time=0.5,
                 added=[plus.animate.set_y(middle), minus.animate.set_y(middle)])
    self.card(trap, run_time=0.8, added=[Create(gap)])
    self.until(41.6)

    # ------------------------------------------------------------ beat 12: back to the floor
    self.stop_orbit()
    self.caption("The paper states both lines. The last step is simple logic.", run_time=0.4,
                 added=[*self._card_out(), FadeOut(gap), FadeOut(tag),
                        *to(lb=0.0, po=0.0, mo=0.0, col=0.0)])
    self.remove(sign_plus, sign_minus, column, letter_a, letter_b)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.7, added=[
        FadeOut(floor, rate_func=window(0, 0.6)), FadeOut(sky, rate_func=window(0, 0.6)),
        self.deck.animate.set_stroke(opacity=0.35),
        *to(window(0, 0.55), op=0.0, om=0.0), *to(dp=1.6, dm=0.0),
        *to(lay=0.0, ty=0.0)])
    self.remove(relief_plus, relief_minus)
    self.until(43.8)


# ----------------------------------------------------------------------
# Act 10: The line is the cancellation (32 s)
# ----------------------------------------------------------------------
def act_10(self):
    rng = random.Random(10)
    SLATE = ["#07090c", "#1a222b", "#3f4d5a", "#93a1ad"]

    def rgb(c):
        return np.array(ManimColor(c).to_rgb(), dtype=float)

    C_CORAL, C_BLUE, C_GOLD, C_INK, C_OLIVE, C_BG = [
        rgb(c) for c in (CORAL, BLUE, GOLD, INK, OLIVE, BG)]
    S0 = np.array(self.S, dtype=float)
    LIGHT = np.array([-0.55, -0.65, 0.52])
    LIGHT = LIGHT / np.linalg.norm(LIGHT)

    # ------------------------------------------------------------ landscape of 37a1
    A37 = [1, -2, -3, 2, -2, 6, -1, 0, 6, 4, -5, -6, -2, 2, 6, -4, 0, -12, 0, -4,
           3, 10, 2, 0, -1, 4, -9, -2, 6, -12, -4, 8, 15, 0, 2, 12, -1, 0, 6, 0]
    n_ = np.arange(1, 41)
    w_ = np.linspace(0, 3.2, 801)
    x_ = np.outer(np.exp(w_), n_) / np.sqrt(37)
    th_ = (np.array(A37) / np.sqrt(n_) * 2 * np.sqrt(x_) * np.exp(-2 * np.pi * x_)).sum(axis=1)
    q_ = np.ones(801)
    q_[1:-1:2] = 4
    q_[2:-1:2] = 2
    g_ = th_ * q_ * (w_[1] - w_[0]) / 3

    def H(r, t):
        r, t = np.atleast_1d(np.asarray(r, float)), np.atleast_1d(np.asarray(t, float))
        u = (r - 0.5 + 1j * t)[:, None]
        lam = ((np.exp(u * w_) - np.exp((1 - u) * w_)) * g_).sum(axis=1)
        return np.log1p(4 * np.abs(lam) * np.exp(np.pi * np.abs(t) / 2))

    def knot(u, K):
        k = min(int(u), len(K) - 2)
        s = u - k
        s = s - 0.9 * np.sin(2 * np.pi * s) / (2 * np.pi)
        return K[k] + (K[k + 1] - K[k]) * s

    ZEROS = [5.0032, 6.8704, 8.0144, 9.9332, 10.7752]
    TK = [4.0] + ZEROS + [11.4]
    GX, GT = 0.357, 7.4                       # place of the hypothetical pits
    GY = 1.5 * (GT - 7.7)

    # the pit rings stand 0.22 above the terrain; the gold line runs at their mean height
    aa = np.linspace(0, TAU, 29)
    RING_Z = [1.05 * H(1 + 0.12 * np.cos(aa), z0 + 0.16 * np.sin(aa)) - 3.0 + 0.22 for z0 in ZEROS]
    LZ = float(np.mean([z[:-1].mean() for z in RING_Z]))

    def r_of(u):                             # columns 0..29: terrain_37, 30..35: the rest
        return knot(u, [0, 1, 1.55]) if u <= 2 else 1.55 + 0.45 * (u - 2) / 0.4

    def ground(u, v):
        r, t = r_of(u), knot(v, TK)
        return self.at(4.2 * (r - 1), 1.5 * (t - 7.7), 1.05 * H(r, t)[0] - 3.0)

    # ------------------------------------------------------------ window sum of 37a1
    def a_p(p):
        if p == 2:
            return -2
        x = np.arange(p, dtype=np.int64)
        sq = -np.ones(p, int)
        sq[(x * x) % p] = 1
        sq[0] = 0
        return -int(sq[(4 * x * x * x - 4 * x + 1) % p].sum())

    top = 8.3
    lim = int(math.exp(top))
    sieve = np.ones(lim + 1, bool)
    sieve[:2] = False
    for i in range(2, int(lim ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = False
    logs, wts = [], []
    for p in np.nonzero(sieve)[0]:
        p = int(p)
        ap = a_p(p)
        s0, s1, j = 2, ap, 1
        while p ** j <= lim:
            val = (-1) ** j if p == 37 else s1
            logs.append(j * math.log(p))
            wts.append(math.log(p) / p ** j * val)
            s0, s1 = s1, ap * s1 - p * s0
            j += 1
    logs, wts = np.array(logs), np.array(wts)

    def S_h(d):
        return (np.maximum(0.3 - np.abs(np.asarray(d)[:, None] - logs), 0) * wts).sum(axis=1)

    # ------------------------------------------------------------ tubes that can move
    def quads(C):
        nxt = np.roll(C, -1, axis=1)
        P = np.stack([C, C + (nxt - C) / 3, C + 2 * (nxt - C) / 3, nxt], axis=2)
        return P.reshape(len(C), 16, 3)

    def new_tube(m, sides):
        g = VGroup()
        for _ in range(m * sides):
            f = VMobject(shade_in_3d=True)
            f.self_lit = True
            f.set_points_as_corners([S0, S0 + RIGHT, S0 + UP, S0 + LEFT, S0])
            f.set_fill(INK, opacity=0)
            f.set_stroke(INK, width=0.7, opacity=0)
            g.add(f)
        g.m, g.sides = m, sides
        return g

    class Key:                                # the point by which a face is depth-sorted
        def __init__(self, p):
            self.p = p

        def get_center(self):
            return self.p

    def set_tube(g, pts, col, rad, alpha=1.0, front=0.0):
        """pts: m+1 points relative to the station; col and alpha: one or one per segment.
        front: sort the tube this much nearer to the camera, so that a marker stays visible."""
        T = np.gradient(pts, axis=0)
        T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
        n1 = np.cross(T, OUT)
        n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-9)
        n2 = np.cross(T, n1)
        a = np.linspace(0, TAU, g.sides, endpoint=False)
        ring = pts[:, None] + rad * (np.cos(a)[None, :, None] * n1[:, None]
                                     + np.sin(a)[None, :, None] * n2[:, None])
        nxt = np.roll(ring, -1, axis=1)
        C = np.stack([ring[:-1], ring[1:], nxt[1:], nxt[:-1]], axis=2).reshape(-1, 4, 3) + S0
        N = np.cross(C[:, 2] - C[:, 0], C[:, 3] - C[:, 1])
        lit = np.abs(N @ LIGHT) / np.maximum(np.linalg.norm(N, axis=1), 1e-12)
        base = np.repeat(np.broadcast_to(col, (g.m, 3)), g.sides, axis=0)
        out = np.clip(base * (1.2 * (0.6 + 0.4 * lit))[:, None] + 0.22 * lit[:, None] ** 12, 0, 1)
        al = np.repeat(np.broadcast_to(alpha, (g.m,)), g.sides)
        rgba = np.concatenate([out, al[:, None]], axis=1)
        P = quads(C)
        keys = C.mean(axis=1) + front * self.camera.get_rotation_matrix()[2]
        for i, f in enumerate(g.submobjects):
            f.z_index_group = Key(keys[i])
            f.points = P[i]
            f.fill_rgbas = rgba[i:i + 1].copy()
            f.stroke_rgbas = rgba[i:i + 1].copy()

    # ------------------------------------------------------------ dials
    V = {k: ValueTracker(v) for k, v in dict(
        one=0.0, others=0.0, base=-1.95, twist=0.0, shape=0.0, turn=0.0,
        land=0.0, rise=-1.6, rings=0.0, line=0.0, halo=0.0, right=0.0, left=0.0,
        wave=0.0, side=0.0, cut=1.0, sheet=0.0, angle=0.0, arc=0.0).items()}

    def val(k):
        return V[k].get_value()

    def to(k, v, a=0.0, b=1.0):
        return V[k].animate(rate_func=squish_rate_func(smooth, a, b)).set_value(v)

    def mix(a, b, s):
        return a + (b - a) * s

    # ------------------------------------------------------------ world: stars and a pool of light
    far = VectorizedPoint(self.at(0, 0, -100))
    pool = VGroup()
    for i in range(18):
        s = 1 - i / 18
        e = Ellipse(width=36 * s, height=32 * s, stroke_width=0, fill_color="#35424c",
                    fill_opacity=0.052).move_to(self.at(0, 0, -4.8))
        e.set_shade_in_3d(True)
        e.self_lit = True
        e.z_index_group = far
        pool.add(e)
    stars = VGroup()

    def behind_text(x, y, z):                 # keep stars away from the floor text
        for tilt in (0.0, 6 * DEGREES, 12 * DEGREES):
            f = 20 / (20 - (z * math.cos(tilt) - y * math.sin(tilt)))
            sx, sy = f * x, f * (y * math.cos(tilt) + z * math.sin(tilt))
            if tilt == 0 and abs(sx) < 6.4 and abs(sy) < 0.5:
                return True
            if tilt > 0 and abs(sx) < 5.6 and abs(sy - 1.6) < 0.5:
                return True
            if tilt > 0 and abs(sx) < 3.7 and abs(sy + 2.35) < 0.3:
                return True
            if sx > 4.2 and sy > 3.1:
                return True
        return False

    while len(stars) < 220:
        near = 9 if len(stars) < 60 else 26
        x, y, z = rng.uniform(-near, min(near, 16)), rng.uniform(-min(near, 22), near), rng.uniform(-11, -6)
        if behind_text(x, y, z):
            continue
        s = Dot(self.at(x, y, z), radius=rng.uniform(0.02, 0.055), color=INK,
                fill_opacity=rng.uniform(0.2, 0.75))
        s.set_shade_in_3d(True)
        s.self_lit = True
        s.z_index_group = far
        stars.add(s)

    # ------------------------------------------------------------ strands, thread, line
    XL, M1 = 5.25, 96
    KS = 3.3                                  # vertical magnification of the real sum
    xs = np.linspace(-XL, XL, M1 + 1)
    d_of = lambda x: 5 + 3 * x / XL           # d runs from 2 to 8
    coarse = S_h(d_of(xs))
    strands = VGroup(*[new_tube(M1, 5) for _ in range(4)])

    def sign_col(v):
        return np.where((v[:-1] + v[1:])[:, None] >= 0, C_CORAL, C_BLUE)

    def move_strands(_m, dt=0):
        tw, sh, base = val("twist"), val("shape"), val("base")
        loc = np.clip(tw * 1.7 - 0.7 * (xs + XL) / (2 * XL), 0, 1)
        loc = loc * loc * (3 - 2 * loc)
        for i, g in enumerate(strands):
            here = val("one") if i == 0 else val("others")
            R = mix(0.78, 0.13, loc) * (1 - sh)
            if i:
                R = R * (1 + 1.0 * (1 - here))
            ang = i * PI / 2 + TAU * mix(1.5, 4.5, tw) * xs / (2 * XL) + 0.35 * self.now()
            pts = np.stack([xs, base + R * np.cos(ang) + KS * coarse * sh, R * np.sin(ang)], axis=1)
            c = np.cos(ang)
            s = 0.5 + 0.5 * np.tanh(5 * (c[:-1] + c[1:]) / 2)[:, None]
            col = mix(mix(C_BLUE, C_CORAL, s), sign_col(coarse), sh)
            set_tube(g, pts, col, 0.065, here)

    strands.add_updater(move_strands)

    M2 = 240
    xf = np.linspace(-XL, XL, M2 + 1)
    fine = S_h(d_of(xf))
    thread = new_tube(M2, 5)

    def move_thread(_m, dt=0):
        tr = val("turn")
        a = tr * PI / 2
        amp = KS * fine * (1 - tr) ** 1.5
        x = xf * mix(1, 5.5 / XL, tr)
        y0 = val("base") * (1 - tr)
        pts = np.stack([x * np.cos(a) - amp * np.sin(a), x * np.sin(a) + amp * np.cos(a) + y0,
                        np.full(M2 + 1, LZ * tr)], axis=1)
        g = np.clip((tr - 0.45) / 0.5, 0, 1)
        set_tube(thread, pts, mix(sign_col(fine), C_GOLD, g), mix(0.06, 0.04, tr), front=4.0 * tr)

    thread.add_updater(move_thread)

    axis = Line(self.at(-XL - 0.3, -0.1), self.at(XL + 0.3, -0.1), color=GRAY, stroke_width=1.6,
                stroke_opacity=0.55)

    yl = np.linspace(-5.5, 5.5, 41)
    line_pts = np.stack([0 * yl, yl, 0 * yl + LZ], axis=1)
    gold_line = new_tube(40, 6)
    halo = VGroup(*[Line(self.at(0, -5.5, LZ), self.at(0, 5.5, LZ), color=GOLD, stroke_width=w,
                         stroke_opacity=0) for w in (7, 16, 30, *range(12, 133, 8))])

    # line and rings share one offset toward the camera: the ridges between two pits do not
    # hide them, and the line still threads each ring, behind its near side
    FRONT = 4.0

    def light_line(_m, dt=0):
        set_tube(gold_line, line_pts, C_GOLD, 0.04, val("line"), front=FRONT)

    def light_halo(_m, dt=0):
        for h, o in zip(halo, (0.32, 0.14, 0.07)):
            h.set_stroke(opacity=o * val("halo"))
        for h in halo[3:]:                    # the flash of the mirror, seen edge on
            h.set_stroke(opacity=0.035 * val("sheet"))

    gold_line.add_updater(light_line)
    halo.add_updater(light_halo)

    # ------------------------------------------------------------ terrain and what stands on it
    NU, NV = 36, 84
    terrain = lit_surface(ground, (0, 2.4), (0, 6), colors=SLATE, resolution=(NU, NV))
    faces = list(terrain)
    P0 = np.array([f.points for f in faces])
    centre = P0[:, ::4].mean(axis=1) - S0
    base_rgb = np.array([f.fill_rgbas[0, :3] for f in faces])
    outer = centre[:, 0] > 4.2 * 0.55
    # the deep faces get a little more slate, so that the funnels stand out from the night
    funnel_rim = 0.32 * np.clip((-0.9 - centre[:, 2]) / 1.2, 0, 1)[:, None] * rgb("#93a1ad")
    seen = {"key": None}

    def dent(x, y):
        return 1.0 * val("right") * np.exp(-((x - 4.2 * GX) / 0.40) ** 2 - ((y - GY) / 0.36) ** 2)

    def paint(_m, dt=0):
        view = self.camera.get_rotation_matrix()[2]
        L = val("land")
        depth = centre @ view
        k = 0.6 * np.clip(0.5 - depth / 10.0, 0, 1)[:, None]
        col = base_rgb * (1 - k) + C_BG * k + funnel_rim
        # the wall of a hypothetical dent is a little paler
        col = col + 0.16 * dent(centre[:, 0], centre[:, 1])[:, None] * C_INK
        col = np.clip(C_BG + (col - C_BG) * L, 0, 1)
        al = np.full(len(faces), min(1.0, 2.2 * L))
        al[outer] *= val("cut")
        rgba = np.concatenate([col, al[:, None]], axis=1)
        for i, f in enumerate(faces):
            f.fill_rgbas = rgba[i:i + 1].copy()
            f.stroke_rgbas = rgba[i:i + 1].copy()
        key = (val("rise"), val("right"))
        if key != seen["key"]:
            seen["key"] = key
            P = P0.copy()
            P[:, :, 2] += key[0] - dent(P0[:, :, 0] - S0[0], P0[:, :, 1] - S0[1])
            for i, f in enumerate(faces):
                f.points = P[i]

    terrain.add_updater(paint)

    def drape(r, t, lift):
        x, y = 4.2 * (r - 1), 1.5 * (t - 7.7)
        return np.stack([x, y, 1.05 * H(r, t) - 3.0 + lift - dent(x, y)], axis=1)

    ring_pts = [np.stack([4.2 * 0.12 * np.cos(aa), 1.5 * (z0 + 0.16 * np.sin(aa) - 7.7), z], axis=1)
                for z0, z in zip(ZEROS, RING_Z)]
    pit_rings = VGroup(*[new_tube(28, 5) for _ in ZEROS])

    def light_rings(_m, dt=0):
        for i, (g, pts) in enumerate(zip(pit_rings, ring_pts)):
            on = float(np.clip(val("rings") * 3 - 0.5 * i, 0, 1))
            sd = val("side")
            set_tube(g, pts + np.array([0.07 * sd, 0, 0]), C_INK, 0.035, on, front=FRONT)

    pit_rings.add_updater(light_rings)

    ga = np.linspace(0, TAU, 55)
    dash = np.array([1.0 if i % 6 < 4 else 0.0 for i in range(54)])
    ghosts = VGroup(new_tube(54, 4), new_tube(54, 4))

    def move_ghosts(_m, dt=0):
        beat = 1 + 0.10 * math.sin(TAU * 0.9 * self.now())
        for g, side, k in ((ghosts[0], 1, "right"), (ghosts[1], -1, "left")):
            s = val(k)
            size = max(s, 0.02) * beat if side > 0 else 1.0
            pts = drape(1 + side * GX + 0.12 * size * np.cos(ga), GT + 0.3 * size * np.sin(ga), 0.2)
            set_tube(g, pts, C_INK, 0.035, dash * ((0.85 if side > 0 else 0.45) * min(1, 2 * s)))

    ghosts.add_updater(move_ghosts)

    ra = np.linspace(0, TAU, 41)
    ripples = VGroup(*[new_tube(40, 3) for _ in range(3)])

    def move_ripples(_m, dt=0):
        W = val("wave")
        for i, g in enumerate(ripples):
            u = (0.55 * self.now() + i / 3) % 1.0
            R = 0.55 + 1.15 * u * W
            x = 4.2 * GX + R * np.cos(ra)
            y = GY + R * 1.15 * np.sin(ra)
            pts = drape(1 + x / 4.2, 7.7 + y / 1.5, 0.10 + 0.10 * W)
            xm = (x[:-1] + x[1:]) / 2
            edge = np.clip((xm - 0.65) / 0.45, 0, 1)
            set_tube(g, pts, C_INK, 0.02, 0.6 * W * math.sin(PI * u) * edge)

    ripples.add_updater(move_ripples)

    sheet = VGroup()
    for i in range(8):
        z0, z1 = LZ + 0.45 * i, LZ + 0.45 * (i + 1)
        sheet.add(Polygon(self.at(0, -5.5, z0), self.at(0, 5.5, z0), self.at(0, 5.5, z1),
                          self.at(0, -5.5, z1), stroke_width=0, fill_color=GOLD, fill_opacity=0))

    def light_sheet(_m, dt=0):
        for i, s in enumerate(sheet):
            s.set_fill(opacity=val("sheet") * (0.55 - 0.055 * i))

    sheet.add_updater(light_sheet)

    # ------------------------------------------------------------ the tag
    now_tag = {"m": None}

    def tag(text):
        out, old = [], now_tag["m"]
        if old is not None:
            out.append(FadeOut(old, rate_func=squish_rate_func(smooth, 0, 0.5)))
        now_tag["m"] = None
        if text:
            new = Text(text, font_size=22, color=GRAY).to_corner(UR, buff=0.4)
            self.fixed(new)
            out.append(FadeIn(new, rate_func=squish_rate_func(smooth, 0.5, 1)))
            now_tag["m"] = new
        return out

    # ============================================================ beat 1 (to 4.6)
    title = Text("The line is the cancellation", font_size=76, color=INK, weight=BOLD)
    if title.width > 12.6:
        title.scale_to_fit_width(12.6)
    self.fixed(title)
    self.add(strands)
    self.play(FadeIn(title), FadeIn(pool), FadeIn(stars), to("one", 0.3),
              self.deck.animate.set_stroke(opacity=0), run_time=0.5)
    self.wait(1.6)
    self.play(FadeOut(title), run_time=0.5)

    # ============================================================ beat 2 (to 8.8)
    cord = MathTex(r"B_1+B_2+B_3+B_4", r"=", r"\tfrac{1}{2}", r"S_h(d)", r"+", r"O_{E,h}(1)",
                   font_size=60, color=INK).move_to(self.at(0, 1.6))
    cord[0].set_color(CORAL)
    cord[2].set_color(GRAY)
    cord[5].set_color(GRAY)
    note = Text("one strand for each coordinate of the phase", font_size=26, color=GRAY)
    note.move_to(self.at(0, -2.35))
    self.caption("Four trapped sums make half the window sum, plus a bounded rest.",
                 added=[to("one", 1), to("others", 0.35), to("base", -1.6)] + tag("schematic"))
    self.cam(phi=12, run_time=2.0, added=[
        to("others", 1, 0, 0.5), to("base", -0.8), to("twist", 1, 0.1, 1),
        FadeIn(cord[0], rate_func=squish_rate_func(smooth, 0.3, 0.7)),
        FadeIn(note, rate_func=squish_rate_func(smooth, 0.5, 0.9))])
    self.play(LaggedStart(*[FadeIn(cord[i], shift=0.15 * DOWN) for i in range(1, 6)],
                          lag_ratio=0.35), run_time=1.0)
    self.until(8.8)

    # ============================================================ beat 3 (to 13.4)
    self.add(halo)
    self.caption("We know this thread. It leads back to the canyon.", run_time=0.7, added=[
        FadeOut(cord, rate_func=squish_rate_func(smooth, 0, 0.5)),
        FadeOut(note, rate_func=squish_rate_func(smooth, 0, 0.5)),
        FadeIn(axis), to("shape", 1), to("base", -0.1)]
        + tag("computed for this film, magnified"))
    self.remove(strands)
    strands.clear_updaters()
    self.add(thread)
    self.until(10.3)
    self.add(terrain, pit_rings)
    self.cam(center=self.at(0, -0.8, 0), phi=40, theta=-90, zoom=0.54, run_time=2.4, added=[
        FadeOut(axis, rate_func=squish_rate_func(smooth, 0, 0.2)),
        to("turn", 1, 0, 0.6), to("land", 1, 0.3, 0.95), to("rise", 0, 0.3, 1),
        to("rings", 1, 0.7, 1), to("halo", 0.6, 0.6, 1)] + tag("computed for this film"))
    V["line"].set_value(1)
    self.add(gold_line)
    self.remove(thread)
    thread.clear_updaters()
    self.orbit(0.03)
    self.until(13.4)

    # ============================================================ beat 4 (to 16.8)
    chain = MathTex(r"S_h(d)=O_{E,h}(1)", r"\;\Longrightarrow\;", r"\Re\rho\le 1",
                    r"\;\Longrightarrow\;", r"\Re\rho=1", font_size=38, color=INK)
    chain[2].set_color(GOLD)
    chain[4].set_color(GOLD)
    for i in range(1, 5):
        chain[i].set_opacity(0)
    self.add(ghosts, ripples)
    self.caption("The paper states: the sum stays bounded.", added=tag("hypothetical"))
    self.cam(center=self.at(0, 0.45, 0), phi=30, theta=-90, zoom=0.45, run_time=1.2, added=[
        to("right", 1), to("left", 1), to("wave", 1, 0.4, 1)])
    self.orbit(0.005)                         # the view stays along the canyon: 4 degrees in 8 s
    self.card(chain, run_time=0.5)
    self.until(16.8)

    # ============================================================ beat 5 (to 19.8)
    self.caption("So there is no pit on the right.", run_time=0.5, added=[
        chain[1].animate.set_opacity(1), chain[2].animate.set_opacity(1)])
    self.play(to("wave", 0, 0, 0.7), to("right", 0, 0.2, 1), run_time=1.4)
    self.remove(ripples)
    self.until(19.8)

    # ============================================================ beat 6 (to 22.8)
    self.add(sheet)
    self.caption("By the mirror, there is none on the left.", run_time=0.5, added=[
        chain[3].animate.set_opacity(1), to("sheet", 0.5)])

    def flash(t):                             # from 0.5 up to 1, then down to 0
        return -smooth(t / 0.35) if t < 0.35 else -1 + 2 * smooth((t - 0.35) / 0.65)

    self.cam(theta=-86.4, run_time=1.6, added=[
        V["sheet"].animate(rate_func=flash).set_value(0),
        to("left", 0, 0.25, 0.7), chain[4].animate.set_opacity(1), to("halo", 1.3, 0.4, 1)])
    self.remove(sheet, ghosts)
    self.orbit(0.01)
    self.play(*tag(None), run_time=0.4)       # the longer tag needs the room of the card
    self.until(22.8)

    # ============================================================ beat 7 (to 27.4)
    self.card(None, run_time=0.3)
    self.caption("A pit off the line would be errors that refuse to cancel.", run_time=0.4,
                 added=tag("computed for this film"))
    self.cam(center=self.at(-1.2, 0, 0.15), phi=54, theta=-8, zoom=0.82, run_time=3.3, added=[
        to("cut", 0, 0.05, 0.4), to("side", 1), to("halo", 1.0)])
    self.orbit(0.03)
    self.until(27.4)

    # ============================================================ beat 8 (to 30.8)
    self.caption("Known before: a positive proportion on the line (Bernard; Andersen-Thorner).",
                 run_time=0.9, added=[to("land", 0), to("rings", 0, 0, 0.8), to("line", 0),
                                      to("halo", 0, 0, 0.8), to("rise", -1.2)] + tag(None))
    self.remove(terrain, pit_rings, gold_line, halo)
    for m in (terrain, pit_rings, gold_line, halo):
        m.clear_updaters()
    theta2 = math.acos(-2 / (2 * math.sqrt(2)))          # a_2 = -2, p = 2: 135 degrees
    arc_c = np.array([-0.2, -1.0, 0.0])
    arc = new_tube(40, 6)
    rays = VGroup(new_tube(8, 6), new_tube(8, 6))
    glows = VGroup(*[VMobject(stroke_color=OLIVE, stroke_width=w, stroke_opacity=0) for w in (10, 24)])

    def move_arc(_m, dt=0):
        a, o = max(val("angle"), 0.02), val("arc")
        s = np.linspace(0, a, 41)
        pts = arc_c + 2.3 * np.stack([np.cos(s), np.sin(s), 0 * s], axis=1)
        set_tube(arc, pts, C_OLIVE, 0.06, o)
        for g, e in zip(rays, (0.0, a)):
            l = np.linspace(0, 3.3, 9)
            set_tube(g, arc_c + np.stack([l * np.cos(e), l * np.sin(e), 0 * l], axis=1),
                     C_OLIVE, 0.045, o)
        for g, k in zip(glows, (0.22, 0.09)):
            g.set_points_smoothly(list(pts[::4] + S0))
            g.set_stroke(opacity=k * o)

    theta_arc = VGroup(glows, arc, rays)
    theta_arc.add_updater(move_arc)
    self.add(theta_arc)
    self.cam(center=self.S, phi=0, theta=-90, zoom=1.0, run_time=1.6, added=[
        to("arc", 1, 0.1, 0.5),
        V["angle"].animate(rate_func=lambda t: max(0.0, (t - 0.15) / 0.85) ** 2).set_value(0.6 * theta2)])
    self.play(V["angle"].animate(rate_func=lambda t: 1 - (1 - t) ** 2).set_value(theta2),
              run_time=0.75)
    self.until(30.7)


# ----------------------------------------------------------------------
# Act 11: One angle opens a whole tower (40 s)
# ----------------------------------------------------------------------
def act_11(self):
    rng = random.Random(11)
    BRIGHT = interpolate_color(ManimColor(OLIVE), ManimColor(INK), 0.55)
    PHI = 49.0

    # ------------------------------------------------------------ mathematics
    # 11a3: y^2 + y = x^3 - x^2. Count over F_2, then the angle of the prime 2.
    P2 = 2
    count = 1 + sum(1 for x in range(P2) for y in range(P2)
                    if (y * y + y - x ** 3 + x * x) % P2 == 0)
    a2 = P2 + 1 - count
    theta2 = math.acos(a2 / (2 * math.sqrt(P2)))

    def fan_angles(m):
        return [(m - 2 * k) * theta2 for k in range(m + 1)]

    A11 = [1, -2, -1, 2, 1, 2, -2, 0, -2, -2, 1, -2, 4, 4, -1, -4, -2, 4, 0, 2,
           2, -2, -1, 0, -4, -8, 5, -4, 0, 2, 7, 8, -1, 4, -2, -4, 3, 0, -4, 0]
    n = np.arange(1, len(A11) + 1)
    b = np.array(A11) / np.sqrt(n)
    w = np.linspace(0, 3.2, 801)
    xx = np.outer(np.exp(w), n) / np.sqrt(11)
    th = (b * 2 * np.sqrt(xx) * np.exp(-2 * np.pi * xx)).sum(axis=1)
    q = np.ones(801)
    q[1:-1:2] = 4
    q[2:-1:2] = 2
    g = th * q * (w[1] - w[0]) / 3

    def H(r, t):
        u = r - 0.5 + 1j * t
        lam = ((np.exp(u * w) + np.exp((1 - u) * w)) * g).sum()
        return float(np.log1p(4 * abs(lam) * np.exp(np.pi * abs(t) / 2)))

    def knot(u, K):
        k = min(int(u), len(K) - 2)
        s = u - k
        s = s - 0.9 * np.sin(2 * np.pi * s) / (2 * np.pi)
        return K[k] + (K[k + 1] - K[k]) * s

    ZEROS = {1: [6.363, 8.604, 10.036, 11.451],
             2: [3.899, 4.735, 6.189, 7.312],
             3: [2.320, 3.592, 4.623]}
    TOP = {1: 12.0, 2: 8.0, 3: 5.0}
    AXIS = {1: -4.5, 2: 0.0, 3: 4.5}
    HALF = 1.9

    def y_of(t):
        return 0.72 * t - 4.6

    # ------------------------------------------------------------ small helpers
    tag_now = [None]

    def tag(mob):
        """Animations that replace the tag in the upper right corner."""
        out = []
        if tag_now[0] is not None:
            out.append(FadeOut(tag_now[0], rate_func=squish_rate_func(smooth, 0, 0.5)))
            tag_now[0] = None
        if mob is not None:
            if isinstance(mob, str):
                mob = Text(mob, font_size=22, color=GRAY)
            mob = VGroup(Rectangle(width=mob.width + 0.24, height=mob.height + 0.2, stroke_width=0,
                                   fill_color=BG, fill_opacity=0.8).move_to(mob), mob)
            mob.to_corner(UR, buff=0.3)
            self.fixed(mob)
            out.append(FadeIn(mob, rate_func=squish_rate_func(smooth, 0.5, 1)))
            tag_now[0] = mob
        return out

    def preset(mob, k):
        """Start dimmed; dim(mob, 1.0) lights it."""
        for x in mob.family_members_with_points():
            x.base_op = (x.get_fill_opacity(), x.get_stroke_opacity())
            x.set_fill(opacity=x.base_op[0] * k)
            x.set_stroke(opacity=x.base_op[1] * k)
        return mob

    def solid(mob):
        """Depth-sorted with the solids, in its own colour."""
        mob.set_shade_in_3d(True)
        for x in mob.get_family():
            x.self_lit = True
        return mob

    base_rgb = np.array(ManimColor(BG).to_rgb())

    def sink(k):
        """Faces of a lit solid lose the part k of their colour; they stay opaque."""
        def change(mob):
            for f in mob.family_members_with_points():
                f.fill_rgbas[:, :3] = f.fill_rgbas[:, :3] * (1 - k) + base_rgb * k
                f.stroke_rgbas[:, :3] = f.stroke_rgbas[:, :3] * (1 - k) + base_rgb * k
            return mob
        return change

    late = squish_rate_func(smooth, 0.45, 1)

    def glyphs(old, new, pairs):
        """Equal glyphs travel; the others leave early or arrive late."""
        moved = [ReplacementTransform(old[i][a], new[j][b]) for i, a, j, b in pairs]
        gone = {(i, a) for i, a, _, _ in pairs}
        come = {(j, b) for _, _, j, b in pairs}
        early = squish_rate_func(smooth, 0, 0.35)
        out = [FadeOut(x, rate_func=early) for i, part in enumerate(old)
               for a, x in enumerate(part) if (i, a) not in gone]
        into = [FadeIn(x, rate_func=late) for j, part in enumerate(new)
                for b, x in enumerate(part) if (j, b) not in come]
        return moved + out + into

    def ray(angle, c, R, width=6.0, tip=0.10):
        end = c + R * np.array([math.cos(angle), math.sin(angle), 0.0])
        return VGroup(
            Line(c, end, stroke_color=OLIVE, stroke_width=4.2 * width, stroke_opacity=0.10),
            Line(c, end, stroke_color=OLIVE, stroke_width=2.2 * width, stroke_opacity=0.25),
            Line(c, end, stroke_color=OLIVE, stroke_width=width),
            Dot(end, radius=2.4 * tip, color=OLIVE, fill_opacity=0.25),
            Dot(end, radius=tip, color=BRIGHT),
        )

    def small_fan(m, c, R=0.78):
        ring = Circle(radius=R, color=GRAY, stroke_width=1.6, stroke_opacity=0.6).move_to(c)
        rays = VGroup(*[ray(a, c, R, width=3.6, tip=0.06) for a in fan_angles(m)])
        name = MathTex(f"m={m}", font_size=38, color=INK).move_to(c + DOWN * (R + 0.42))
        fan = VGroup(ring, rays, name)
        fan.rays = rays
        return fan

    def fan_tex(parts, size):
        f = MathTex(*parts, font_size=size, color=INK)
        for i in range(2, len(parts), 2):
            f[i].set_color(OLIVE)
        return f.move_to(self.at(3.45, 0))

    # ------------------------------------------------------------ beat 1
    def arc_at(c, R, width):
        arc = Arc(radius=R, start_angle=0, angle=theta2, arc_center=c,
                  stroke_color=OLIVE, stroke_width=width)
        return VGroup(arc.copy().set_stroke(width=3.4 * width, opacity=0.2), arc)

    c0 = self.at(0, -2.75)
    arc = arc_at(c0, 1.15, 7)
    emblem = VGroup(
        Line(c0, c0 + 1.5 * RIGHT, stroke_color=GRAY, stroke_width=3),
        Line(c0, c0 + 1.5 * np.array([math.cos(theta2), math.sin(theta2), 0]),
             stroke_color=OLIVE, stroke_width=5),
        arc)
    preset(emblem, 0.55)
    emblem.set_z_index(5)
    self.add(emblem)
    self.headline("One angle opens\na whole tower", hold=1.6, size=76, fade=0.5)

    # ------------------------------------------------------------ beat 2
    C = self.at(-3.0, 0.1)
    R = 2.7
    ring = Circle(radius=R, color=GRAY, stroke_width=2, stroke_opacity=0.7).move_to(C)
    base = DashedLine(C, C + R * RIGHT, color=GRAY, stroke_width=2, stroke_opacity=0.5)
    ray_a, ray_b = [ray(a, C, R) for a in fan_angles(1)]
    big_arc = arc_at(C, 0.75, 5)
    label = MathTex(r"\theta_2", "=", rf"{math.degrees(theta2):.0f}^\circ",
                    font_size=42, color=OLIVE).move_to(C + np.array([1.15, 1.15, 0]))
    curve_tag = VGroup(Text("11a3:", font_size=22, color=GRAY),
                       MathTex("y^2+y=x^3-x^2", font_size=30, color=GRAY),
                       Text("computed for this film", font_size=22, color=GRAY))
    curve_tag.arrange(RIGHT, buff=0.18)
    self.caption("Another curve, 11a3. At the prime two: 135 degrees.",
                 added=[FadeOut(emblem), *tag(curve_tag)])
    self.play(Create(ring), FadeIn(base),
              LaggedStart(GrowFromPoint(ray_a, C), GrowFromPoint(ray_b, C), lag_ratio=0.3),
              FadeIn(big_arc, rate_func=squish_rate_func(smooth, 0.5, 1)),
              FadeIn(label, rate_func=squish_rate_func(smooth, 0.6, 1)), run_time=1.5)
    f1 = fan_tex([r"m=1", r":\quad", r"\theta_p", r",\;", r"-\theta_p"], 56)
    self.play(Write(f1), run_time=0.9)
    self.until(8.0)

    # ------------------------------------------------------------ beat 3
    f2 = fan_tex([r"m=2", r":\quad", r"2\theta_p", r",\;", "0", r",\;", r"-2\theta_p"], 56)
    self.caption("Take the angle twice: three rays.",
                 added=[FadeOut(label), FadeOut(big_arc)])
    ray_c = ray(0.0, C, R)
    self.play(Rotate(ray_a, angle=theta2, about_point=C),
              Rotate(ray_b, angle=-theta2, about_point=C),
              FadeOut(base),
              GrowFromPoint(ray_c, C, rate_func=late),
              *glyphs(f1, f2, [(0, 0, 0, 0), (0, 1, 0, 1), (1, 0, 1, 0), (2, 0, 2, 1),
                               (2, 1, 2, 2), (3, 0, 3, 0), (4, 0, 6, 0), (4, 1, 6, 2),
                               (4, 2, 6, 3)]), run_time=1.4)
    self.until(10.8)

    # ------------------------------------------------------------ beat 4
    f3 = fan_tex([r"m=3", r":\quad", r"3\theta_p", r",\;", r"\theta_p", r",\;",
                  r"-\theta_p", r",\;", r"-3\theta_p"], 50)
    self.caption("Three times: four rays, the corners of a square.")
    ray_d = ray_c.copy()
    self.add(ray_d)
    self.play(Rotate(ray_a, angle=theta2, about_point=C),
              Rotate(ray_c, angle=theta2, about_point=C),
              Rotate(ray_d, angle=-theta2, about_point=C),
              Rotate(ray_b, angle=-theta2, about_point=C),
              *glyphs(f2, f3, [(0, 0, 0, 0), (0, 1, 0, 1), (1, 0, 1, 0), (2, 1, 2, 1),
                               (2, 2, 2, 2), (3, 0, 3, 0), (5, 0, 5, 0), (6, 0, 8, 0),
                               (6, 2, 8, 2), (6, 3, 8, 3)]), run_time=1.5)
    tips = sorted(a % TAU for a in fan_angles(3))
    square = Polygon(*[C + R * np.array([math.cos(a), math.sin(a), 0]) for a in tips],
                     stroke_color=INK, stroke_width=2.5)
    self.play(Create(square), run_time=0.5)
    self.wait(0.3)
    self.play(FadeOut(square), run_time=0.3)
    self.until(14.0)

    # ------------------------------------------------------------ beat 5
    fans = [small_fan(m, self.at(x, 0.4)) for m, x in ((1, -5.4), (2, -3.45), (3, -1.5))]
    for fan in fans:
        preset(fan.rays, 0.35)
    factor = MathTex(r"\prod_{k=0}^m", r"(1-", r"\pi_p^{m-k}\bar\pi_p^{k}", r"p^{-s}",
                     r")^{-1}", font_size=60, color=INK)
    factor[2].set_color(OLIVE)
    factor[3].set_color(GRAY)
    factor.move_to(self.at(3.4, 0.4))
    self.caption("One factor for each ray, one new function for each m.",
                 added=[FadeOut(f3), *tag("good primes")])
    big = VGroup(ring, VGroup(ray_a, ray_c, ray_d, ray_b))
    self.play(ReplacementTransform(big, VGroup(fans[2][0], fans[2][1])),
              FadeIn(fans[2][2]),
              FadeIn(fans[0], shift=0.8 * LEFT), FadeIn(fans[1], shift=0.8 * LEFT),
              Write(factor), run_time=1.1)
    lights = [dim(r, 1.0) for fan in fans for r in fan.rays]
    self.play(LaggedStart(*lights, lag_ratio=0.35), run_time=0.9)
    self.play(FadeOut(factor),
              *[fan.animate.shift(self.at(AXIS[m], -1.2) - fan[0].get_center()) for m, fan in zip((1, 2, 3), fans)],
              run_time=0.6)
    self.until(17.0)

    # ------------------------------------------------------------ beat 6: three canyons
    def ground(m):
        if m == 1:
            return lambda r, t: 0.55 * H(r, t) - 1.9

        def schematic(r, t):
            D = min(math.hypot(2.2 * (r - 1), 1.4 * (t - c)) for c in ZEROS[m])
            return 0.55 * math.log(1 + 4 * (4.9 * abs(r - 1) ** 1.6 + 1.6 * min(1, D))) - 1.9
        return schematic

    FADE = 0.14     # the last part of each computed range goes to transparent

    def grid_rows(m):
        """Grid lines in t: one on every zero, close together near the zeros and in the fade."""
        Z = ZEROS[m]
        first = {1: 10, 2: 8, 3: 7}[m]
        out = [Z[0] * (1 - (1 - i / first) ** 1.5) for i in range(first + 1)]
        for i, (a, b_) in enumerate(zip(Z, Z[1:])):
            cuts = (np.linspace(0, 1, 9)[1:] if i == len(Z) - 2 else (0.12, 0.35, 0.65, 0.88, 1.0))
            out += [a + (b_ - a) * c for c in cuts]
        out += list(np.linspace(Z[-1], TOP[m], 6)[1:])
        return out

    def canyon(m):
        z, K = ground(m), grid_rows(m)
        last = len(K) - 1

        def point(u, v):
            r, t = knot(u, [0, 1, 2]), float(np.interp(v, range(last + 1), K))
            return self.at(AXIS[m] + HALF * (r - 1), y_of(t), z(r, t))

        # The ramp starts at a mid slate: low ground stays lighter than the floor plate.
        s = lit_surface(point, (0, 2), (0, last), colors=("#35424e", "#465563", "#93a1ad"),
                        resolution=(16, last))
        for f in s:
            p = f.get_center() - self.S
            r, t = 1 + (p[0] - AXIS[m]) / HALF, (p[1] + 4.6) / 0.72
            # Only the pits are dark.
            D = min(math.hypot(2.2 * (r - 1), 1.4 * (t - c)) for c in ZEROS[m])
            k = 0.65 * (1 - min(1.0, D))
            f.fill_rgbas[:, :3] = f.fill_rgbas[:, :3] * (1 - k) + base_rgb * k
            f.stroke_rgbas[:, :3] = f.stroke_rgbas[:, :3] * (1 - k) + base_rgb * k
            a = 1 - float(np.clip(1 - (TOP[m] - t) / (FADE * TOP[m]), 0, 1)) ** 2
            if a < 1:
                f.set_fill(opacity=a)
                f.set_stroke(opacity=0.4 * a)
        return s

    walls = VGroup(*[canyon(m) for m in (1, 2, 3)])
    walls.save_state()
    walls.stretch(0.03, 2, about_point=self.at(0, 0, -1.9))
    sink(1)(walls)

    rim = interpolate_color(ManimColor(BG), ManimColor("#3f4d5a"), 0.16)
    floor = lit_surface(lambda u, v: self.at(u, v, -2.5), (-13, 13), (-9, 8),
                        colors=(rim, "#1b222a", "#27313b"), resolution=(18, 12),
                        value=lambda p: -math.hypot((p[0] - self.S[0]) / 1.3, p[1] + 0.8))
    floor.save_state()
    sink(1)(floor)

    centre = self.at(0, -1.9, 0)
    ph = PHI * DEGREES
    toward = np.array([0, -math.sin(ph), math.cos(ph)])
    up = np.array([0, math.cos(ph), math.sin(ph)])

    def face_camera(mob, turn=0.0):
        mob.rotate(ph, axis=RIGHT)
        if turn:
            mob.rotate(turn * DEGREES, axis=OUT)
        return mob

    stars = VGroup()
    for _ in range(120):
        p = (centre - rng.uniform(9, 16) * toward + rng.uniform(-16, 16) * RIGHT
             + rng.uniform(-3, 10) * up)
        stars.add(face_camera(Dot(radius=rng.uniform(0.02, 0.055), color=INK,
                                  fill_opacity=rng.uniform(0.15, 0.6))).move_to(p))
    solid(stars)
    haze = VGroup(*[face_camera(Rectangle(width=60, height=hh, stroke_width=0,
                                          fill_color="#3f4d5a", fill_opacity=0.035))
                    .move_to(centre - dd * toward + 5.5 * up)
                    for hh, dd in zip(np.linspace(18, 3, 9), np.linspace(17.6, 16.6, 9))])
    solid(haze)

    def puff(m):
        """A soft volume of haze around the far edge: layers behind it and in front of it."""
        edge = sum(ground(m)(r, TOP[m]) for r in (0.0, 0.5, 1.0, 1.5, 2.0)) / 5
        c = self.at(AXIS[m], y_of(TOP[m]), edge)
        layers = VGroup()
        for near, far in ((-0.9, -0.1), (0.05, 1.1)):
            sizes = list(np.linspace(1, 0.2, 16))
            rng.shuffle(sizes)
            for s, d in zip(sizes, np.linspace(near, far, 16)):
                # Neutral gray: at low opacity the 8-bit rounding would tint any other colour.
                layers.add(face_camera(Ellipse(width=5.6 * s, height=2.5 * s, stroke_width=0,
                                               fill_color="#a4a4a4", fill_opacity=0.014))
                           .move_to(c + d * toward))
        return layers

    puffs = VGroup(*[puff(m) for m in (1, 2, 3)])
    solid(puffs)

    ZL = 0.35
    lines = VGroup(*[glow_tube(lambda y, m=m: self.at(AXIS[m], y, ZL),
                               (y_of(0), y_of(TOP[m])), color=GOLD, radius=0.04,
                               samples=int(3 * TOP[m]), sides=4) for m in (1, 2, 3)])

    def pit(m, t):
        p = self.at(AXIS[m], y_of(t), ZL)
        bottom = self.at(AXIS[m], y_of(t), ground(m)(1, t))
        ball = Sphere(center=p, radius=0.11, resolution=(8, 6))
        ball.set_fill(INK, opacity=1).set_stroke(width=0)
        for f in ball:
            f.self_lit = True
        halo = VGroup(*[Dot(p, radius=r, color=INK, fill_opacity=o)
                        for r, o in ((0.32, 0.08), (0.22, 0.16))])
        thread = VGroup(*[Line(interpolate(p, bottom, i / 5), interpolate(p, bottom, (i + 1) / 5),
                               stroke_color=INK, stroke_width=1.6, stroke_opacity=0.55)
                          for i in range(5)])
        solid(thread)
        return VGroup(thread, face_camera(halo), ball)

    pits = VGroup(*[pit(m, t) for t, m in
                    sorted((t, m) for m in ZEROS for t in ZEROS[m])])

    self.caption("Three functions, three canyons. The pits stand at computed heights.",
                 added=tag("m = 2, 3: walls schematic, pits computed"))
    self.add(floor, walls)
    self.cam(center=centre, phi=PHI, theta=-90, zoom=0.70, run_time=2.5,
             added=[FadeOut(VGroup(*fans), rate_func=squish_rate_func(smooth, 0.05, 0.6)),
                    self.deck.animate.set_stroke(opacity=0),
                    Restore(floor, rate_func=rush_from), FadeIn(haze), FadeIn(stars),
                    FadeIn(puffs),
                    Restore(walls, rate_func=squish_rate_func(smooth, 0.05, 0.85))])
    self.orbit(0.01)
    burn = []
    for tube in lines:
        core = list(tube.core)
        rows = [VGroup(*core[i:i + 4]) for i in range(0, len(core), 4)]
        burn.append(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.3))
        burn.append(Create(tube.halo, lag_ratio=0))
    self.play(*burn, run_time=1.0)
    self.play(LaggedStart(*[FadeIn(p) for p in pits], lag_ratio=0.3), run_time=1.1)
    self.until(22.2)

    # ------------------------------------------------------------ beat 7
    names = {1: ("1", 64), 2: (r"\tfrac{3}{2}", 64), 3: ("2", 64)}
    labels = VGroup()
    for m in (1, 2, 3):
        tex = MathTex(r"\Re s", "=", names[m][0], font_size=names[m][1], color=GOLD)
        face_camera(tex, 11).move_to(self.at(AXIS[m], y_of(TOP[m]) + 0.25, 1.25))
        labels.add(tex)
    self.orbit(0.06)
    self.caption("The lines: one, three halves, two. Spacing not to scale.")
    self.play(LaggedStart(*[FadeIn(x, shift=0.2 * OUT) for x in labels], lag_ratio=0.6),
              run_time=1.6)
    self.until(25.8)

    # ------------------------------------------------------------ beat 8
    self.orbit(0.04)
    self.caption("Each canyon ends in haze where our computation ends.",
                 added=[FadeOut(labels)])
    turn = math.degrees(self.camera.get_theta())
    left = 28.2 - self.now()
    self.cam(center=self.at(0, -1.6, 0), zoom=0.67, theta=turn + math.degrees(0.04 * left),
             run_time=left, rate_func=linear,
             added=[puffs.animate.set_fill(opacity=0.032)])

    # ------------------------------------------------------------ beat 9
    self.caption("The paper states this for every curve and every step m.")
    self.pull_back(run_time=1.4,
                   added=[ApplyFunction(sink(0.8), walls), dim(lines, 0.4), dim(pits, 0.35),
                          *tag(None), FadeOut(stars), FadeOut(haze), FadeOut(puffs),
                          ApplyFunction(sink(1), floor)])
    self.remove(floor)
    thm = MathTex(r"\text{For every }", r"E/\mathbb{Q}", r"\text{ and integer }", r"m\ge 1",
                  r",\text{ all zeros of }", r"\Lambda_m(s-m/2)", r"\text{ lie on }",
                  r"\Re s", "=", r"(m+1)/2", ".", font_size=58, color=INK)
    thm[9].set_color(GOLD)
    for row, y in ((VGroup(*thm[:5]), 0.55), (VGroup(*thm[5:]), -0.55)):
        row.move_to(self.at(0, y))
    plates = VGroup(*[RoundedRectangle(width=thm.width + 0.8 + d, height=2.5 + d, corner_radius=0.3,
                                       stroke_width=0, fill_color=BG, fill_opacity=o)
                      .move_to(self.S) for d, o in ((0.5, 0.3), (0.25, 0.4), (0.0, 0.7))])
    self.play(FadeIn(plates, rate_func=squish_rate_func(smooth, 0, 0.3)),
              Write(thm, rate_func=squish_rate_func(linear, 0.1, 1)), run_time=2.4)
    self.until(33.2)

    # ------------------------------------------------------------ beat 10
    rest = VGroup(*[thm[i] for i in range(len(thm)) if i != 9])
    self.caption("Every step of the tower has its own line.")
    self.zoom_to(thm[9], zoom=2.3, run_time=1.1, added=[dim(rest, 0.2), dim(lines, 1.0)])
    self.until(35.4)

    # ------------------------------------------------------------ beat 11
    self.caption("Mirror symmetry, known before: Barnet-Lamb, Geraghty, Harris, Taylor; Newton-Thorne.")
    self.pull_back(run_time=1.2, added=[dim(rest, 1.0)])
    self.until(38.2)
    self.play(FadeOut(thm), FadeOut(plates), ApplyFunction(sink(1), walls), FadeOut(pits),
              run_time=0.55)
    self.remove(walls)
    self.until(38.8)


# ----------------------------------------------------------------------
# Act 12: What the paper states (42 s)
# ----------------------------------------------------------------------
def act_12(self):
    rng = random.Random(12)
    SLATE = ["#141b22","#1a222b", "#3f4d5a", "#93a1ad"]
    PALE = "#e6e4dc"
    bg = np.array(ManimColor(BG).to_rgb(), dtype=float)

    # ------------------------------------------------------------ mathematics
    A11 = [1, -2, -1, 2, 1, 2, -2, 0, -2, -2, 1, -2, 4, 4, -1, -4, -2, 4, 0, 2, 2, -2, -1, 0,
           -4, -8, 5, -4, 0, 2, 7, 8, -1, 4, -2, -4, 3, 0, -4, 0]

    def landscape(a, N, eps):
        n = np.arange(1, len(a) + 1)
        b = np.array(a) / np.sqrt(n)
        w = np.linspace(0, 3.2, 801)
        x = np.outer(np.exp(w), n) / np.sqrt(N)
        th = (b * 2 * np.sqrt(x) * np.exp(-2 * np.pi * x)).sum(axis=1)
        q = np.ones(801)
        q[1:-1:2] = 4
        q[2:-1:2] = 2
        g = th * q * (w[1] - w[0]) / 3
        memo = {}

        def height(r, t):
            key = (round(float(r), 6), round(float(t), 6))
            if key not in memo:
                u = key[0] - 0.5 + 1j * key[1]
                lam = ((np.exp(u * w) + eps * np.exp((1 - u) * w)) * g).sum()
                memo[key] = float(np.log1p(4 * abs(lam) * np.exp(np.pi * abs(key[1]) / 2)))
            return memo[key]
        return height

    def knot(u, K):
        k = max(0, min(int(u), len(K) - 2))
        s = u - k
        s = s - 0.9 * np.sin(2 * np.pi * s) / (2 * np.pi)
        return K[k] + (K[k + 1] - K[k]) * s

    H11 = landscape(A11, 11, 1)
    ZEROS = {1: [6.363, 8.604, 10.036, 11.451],
             2: [3.899, 4.735, 6.189, 7.312],
             3: [2.320, 3.592, 4.623]}
    TOP = {1: 12.0, 2: 8.0, 3: 5.0}
    AXIS = {1: -4.5, 2: 0.0, 3: 4.5}
    LINE_Z = 0.35

    def ypos(t):
        return 0.72 * t - 4.6

    def ground(m, r, t):
        if m == 1:
            return 0.55 * H11(r, t) - 1.9
        D = min(math.hypot(2.2 * (r - 1), 1.4 * (t - c)) for c in ZEROS[m])
        return 0.55 * math.log(1 + 4 * (4.9 * abs(r - 1) ** 1.6 + 1.6 * min(1.0, D))) - 1.9

    def place(m, r, t, lift=0.0):
        return self.at(AXIS[m] + 1.95 * (r - 1), ypos(t), ground(m, r, t) + lift)

    # ------------------------------------------------------------ helpers
    def scale_op(mob, k):
        for x in mob.family_members_with_points():
            if not hasattr(x, "base_op"):
                x.base_op = (x.get_fill_opacity(), x.get_stroke_opacity())
            x.set_fill(opacity=x.base_op[0] * k)
            x.set_stroke(opacity=x.base_op[1] * k)
        return mob

    def tint(mob, k):
        for f in mob.family_members_with_points():
            f.fill_rgbas[:, :3] = bg + k * (f.base_fill - bg)
            f.stroke_rgbas[:, :3] = bg + k * (f.base_stroke - bg)
        return mob

    def shade(mob, k):
        return ApplyFunction(lambda q: tint(q, k), mob)

    def behind(mob, far):
        """Depth-sort ``mob`` as if it stood ``far`` units behind the scene."""
        anchor = Dot(self.at(0, far, -far), radius=0.01)
        for x in mob.family_members_with_points():
            x.set_shade_in_3d(True)
            x.self_lit = True
            x.z_index_group = anchor
        return mob

    def gradient_plane(corners, start, end, stops):
        """A soft plane: ``stops`` are (colour, opacity) from ``start`` to ``end``."""
        p = Polygon(*corners, stroke_width=0, fill_color=BG, fill_opacity=1)
        behind(p, 25)
        p.fill_rgbas = np.array([[*ManimColor(c).to_rgb(), o] for c, o in stops], dtype=float)
        p.get_gradient_start_and_end_points = lambda: (start, end)
        return p

    # ------------------------------------------------------------ backdrop
    def label_spot(m):
        return self.at(AXIS[m], ypos(TOP[m]) + 0.2, 1.45)

    def on_screen(point, theta):
        """Frame coordinates of a world point in the pose of beats 6 to 8."""
        ph, th = 49 * DEGREES, theta * DEGREES
        d = point - self.at(0, -1.45, 0)
        right = np.array([-math.sin(th), math.cos(th), 0])
        up = np.array([-math.cos(ph) * math.cos(th), -math.cos(ph) * math.sin(th), math.sin(ph)])
        view = np.array([math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)])
        k = 0.75 * 20.0 / (20.0 - np.dot(d, view))
        return k * np.dot(d, right), k * np.dot(d, up)

    def near_label(point):
        """A star just above an 'm' would read as a dot over the letter."""
        for theta in range(-90, -77):
            x, y = on_screen(point, theta)
            for m in (1, 2, 3):
                a, b = on_screen(label_spot(m), theta)
                if abs(x - a) < 0.75 and abs(y - b) < 0.4:
                    return True
        return False

    stars = VGroup()
    for i in range(135):
        if i < 60:
            pos = self.at(rng.uniform(-13, 13), rng.uniform(-8, 7.5), rng.uniform(-14, -8))
        else:
            pos = self.at(rng.uniform(-19, 19), rng.uniform(9.5, 13.5), rng.uniform(-14, 3))
        d = Dot(pos, radius=rng.choice([0.025, 0.035, 0.05]), color=INK,
                fill_opacity=rng.uniform(0.15, 0.6))
        d.rotate(35 * DEGREES, axis=RIGHT)
        if not near_label(pos):
            stars.add(d)
    behind(stars, 45)

    def haze_wall(y, peak, z0, z1):
        corners = [self.at(-26, y, z0), self.at(26, y, z0), self.at(26, y, z1), self.at(-26, y, z1)]
        return gradient_plane(corners, self.at(0, y, z0), self.at(0, y, z1),
                              [("#93a1ad", 0.0), ("#93a1ad", peak), ("#6d7a86", peak * 0.6),
                               ("#93a1ad", 0.0)])

    haze = VGroup(haze_wall(12.0, 0.10, -15, 4.5), haze_wall(9.5, 0.09, -11, 2.0))
    floor = gradient_plane(
        [self.at(-17, -9, -2.35), self.at(17, -9, -2.35), self.at(17, 8, -2.35), self.at(-17, 8, -2.35)],
        self.at(0, -9, -2.35), self.at(0, 8, -2.35),
        [("#151b21", 0.9), ("#27313b", 0.9), ("#1b222a", 0.6), ("#1b222a", 0.0)])

    # ------------------------------------------------------------ gold lines
    lines = VGroup()
    for m in (1, 2, 3):
        lines.add(glow_tube(lambda t, m=m: self.at(AXIS[m], ypos(t), LINE_Z), (0.0, TOP[m]),
                            color=GOLD, radius=0.035, samples=int(2 * TOP[m]), sides=5))
    # Depth order: walls, then the gold lines and the outline, then the slab.
    line_anchor = Dot(self.at(0, -2.9, 2.4), radius=0.01)
    glow_anchor = Dot(self.at(0, -3.0, 2.5), radius=0.01)

    def in_front(mob, anchor):
        for x in mob.family_members_with_points():
            x.set_shade_in_3d(True)
            x.self_lit = True
            x.z_index_group = anchor

    for ln in lines:
        in_front(ln[0], glow_anchor)
        in_front(ln[1], line_anchor)
    scale_op(lines, 0.25)

    # =========================================================== beat 1
    self.play(FadeIn(stars), FadeIn(lines), run_time=0.4)
    self.headline("What the paper states", hold=1.1, size=80, fade=0.4)
    self.until(4.4)

    # =========================================================== beat 2
    thm = MathTex(r"\text{For every elliptic curve }", r"E", r"\text{ over }", r"\mathbb{Q}",
                  r",\text{ every zero of }", r"\Lambda(E,s)", r"\text{ has }",
                  r"\text{real part }1", r".", font_size=62, color=INK)
    thm[7].set_color(GOLD)
    comma = thm[4][0]
    row1 = VGroup(*thm[0], *thm[1], *thm[2], *thm[3], comma)
    row2 = VGroup(*thm[4][1:], *thm[5], *thm[6], *thm[7], *thm[8])
    row1.move_to(self.at(0, 0.62, 0))
    row2.move_to(self.at(0, -0.62, 0))
    source = Text("The paper states: Theorem 1.1", font_size=26, color=GRAY)
    source.move_to(self.at(0, 1.72, 0))
    plate = VGroup(*[RoundedRectangle(width=11.0 + 0.35 * k, height=4.2 + 0.35 * k,
                                      corner_radius=0.35 + 0.1 * k, stroke_width=0,
                                      fill_color=BG, fill_opacity=o)
                     for k, o in ((3, 0.25), (2, 0.35), (1, 0.45), (0, 0.75))])
    plate.move_to(self.at(0, 0.2, 0))

    self.caption("The paper states: every pit of every such curve is on the line.",
                 run_time=0.5, added=[FadeIn(plate)])
    self.play(FadeIn(source, run_time=0.5), Write(thm, run_time=2.6))
    self.until(9.2)

    # =========================================================== beat 3
    rest = VGroup(thm[0], thm[1], thm[2], thm[3], thm[4], thm[5], thm[6], thm[8])
    # The critical line of Theorem 1.1, hung from the "1" of "real part 1". The
    # lines of m = 2 and m = 3 (real parts 3/2 and 2) are dark in this view.
    one = thm[7][-1]
    top = one.get_bottom() + DOWN * 0.13
    foot = np.array([top[0], self.S[1] - 3.3, 0.0])
    one_line = VGroup(*[Line(top, foot, color=GOLD, stroke_width=w, stroke_opacity=o)
                        for w, o in ((36, 0.06), (20, 0.13), (11, 0.28), (5, 1.0))])
    self.caption("Real part one: the gold line.", run_time=0.5,
                 added=[dim(lines[0], 1.0), dim(lines[1], 0.0), dim(lines[2], 0.0)])
    self.zoom_to(thm[7], zoom=2.2, run_time=1.1,
                 added=[*[dim(p, 0.2) for p in rest], dim(source, 0.2),
                        Create(one_line, lag_ratio=0)])
    self.until(11.4)

    # =========================================================== beat 4
    self.caption("This is not the classical Riemann hypothesis for zeta(s).", run_time=0.4,
                 added=[FadeOut(one_line, rate_func=squish_rate_func(smooth, 0.0, 0.6))])
    self.pull_back(run_time=1.1, added=[*[dim(p, 1.0) for p in rest], dim(source, 1.0),
                                        dim(lines[1], 0.25), dim(lines[2], 0.25)])
    self.until(14.2)

    # =========================================================== beat 5
    self.caption("The order of a possible zero at s = 1 stays open.")
    self.until(16.1)
    self.play(FadeOut(thm), FadeOut(plate), FadeOut(source), run_time=0.5)

    # ------------------------------------------------------------ canyons
    walls = VGroup()
    mist = np.array([0.11, 0.12, 0.135])
    for m, pieces in ((1, 3), (2, 2), (3, 2)):
        # Grid lines on every zero, and a few more on the long way to the first.
        K = [ZEROS[m][0] * i / pieces for i in range(pieces)] + ZEROS[m] + [TOP[m]]
        wall = lit_surface(lambda u, v, m=m, K=K: place(m, knot(u, [0.0, 1.0, 2.0]), knot(v, K)),
                           (0, 2), (0, len(K) - 1), colors=SLATE,
                           resolution=(16, 4 * (len(K) - 1)))
        for f in wall:
            t = (f.get_center()[1] - self.S[1] + 4.6) / 0.72
            far = 0.85 * (1.0 - float(np.clip((TOP[m] - t) / 0.6, 0.0, 1.0)))
            f.fill_rgbas[:, :3] = f.fill_rgbas[:, :3] * (1 - far) + mist * far
            f.stroke_rgbas[:, :3] = f.stroke_rgbas[:, :3] * (1 - far) + mist * far
            f.base_fill = f.fill_rgbas[:, :3].copy()
            f.base_stroke = f.stroke_rgbas[:, :3].copy()
        walls.add(wall)
        wall.generate_target()
        wall.stretch(0.03, 2, about_point=self.at(0, 0, -1.9))
        wall.set_opacity(0)

    pits = VGroup()
    for m in (1, 2, 3):
        row = VGroup()
        for c in ZEROS[m]:
            p = self.at(AXIS[m], ypos(c), LINE_Z)
            row.add(VGroup(*[Dot(p, radius=r, color=INK, fill_opacity=o)
                             for r, o in ((0.36, 0.08), (0.25, 0.16), (0.18, 0.35), (0.11, 1.0))]))
        pits.add(row)
    self.add_fixed_orientation_mobjects(*[d for row in pits for g in row for d in g])
    self.remove(*[d for row in pits for g in row for d in g])

    labels = VGroup()
    for m in (1, 2, 3):
        lab = MathTex("m", "=", str(m), font_size=46, color=INK)
        lab.rotate(49 * DEGREES, axis=RIGHT)
        lab.move_to(label_spot(m))
        labels.add(lab)

    edges = [
        (lambda s: place(1, 0.0, 12.0 * s, 0.06), 28),
        (lambda s: place(1, 2.0 * s, 12.0, 0.06), 10),
        (lambda s: place(1, 2.0, 12.0 * (1 - s), 0.06), 28),
        (lambda s: place(1, 2.0 * (1 - s), 0.0, 0.06), 10),
    ]
    outline_faces, outline_glow = VGroup(), VGroup()
    for fn, n in edges:
        tube = glow_tube(fn, (0.0, 1.0), color=PALE, radius=0.035, samples=n, sides=4)
        outline_faces.add(*tube.core)
        outline_glow.add(*tube.halo[:2])
    in_front(outline_faces, line_anchor)

    tag = Text("m = 2, 3: walls schematic, pits computed", font_size=21, color=GRAY)
    tag.to_corner(UR, buff=0.35)
    self.fixed(tag)

    # =========================================================== beat 6
    self.caption("The repository says: Lean, a proof checker, checks the case m = 1.", run_time=0.4)
    self.cam(center=self.at(0, -1.45, 0), phi=49, theta=-90, zoom=0.75, run_time=1.8,
             added=[*[MoveToTarget(w) for w in walls], FadeIn(floor), FadeIn(haze),
                    dim(lines, 1.0), self.deck.animate.set_stroke(opacity=0),
                    LaggedStart(*[FadeIn(g) for row in pits for g in row], lag_ratio=0.12),
                    FadeIn(tag)])
    self.play(FadeIn(labels), FadeIn(outline_faces, lag_ratio=0.3), Create(outline_glow, lag_ratio=1.0), run_time=1.4)
    self.until(20.6)

    # =========================================================== beat 7
    repo = Text("openai/math", font_size=24, color=GRAY).move_to(DOWN * 2.84)
    repo_plate = Rectangle(width=repo.width + 0.3, height=repo.height + 0.16, stroke_width=0,
                           fill_color=BG, fill_opacity=0.8).move_to(repo)
    repo = self.fixed(VGroup(repo_plate, repo))
    self.orbit(0.03)
    self.caption("“The third paper’s extension to higher symmetric powers is not part "
                 "of this formalization.”", run_time=0.6,
                 added=[FadeIn(repo), shade(walls[1], 0.6), shade(walls[2], 0.6),
                        dim(lines[1], 0.6), dim(lines[2], 0.6),
                        dim(pits[1], 0.6), dim(pits[2], 0.6)])
    self.until(25.0)

    # =========================================================== beat 8
    self.caption("We did not run the Lean files ourselves.", run_time=0.5,
                 added=[FadeOut(repo), shade(walls[1], 1.0), shade(walls[2], 1.0),
                        dim(lines[1], 1.0), dim(lines[2], 1.0),
                        dim(pits[1], 1.0), dim(pits[2], 1.0)])
    self.until(27.0)

    # ------------------------------------------------------------ slab and plates
    slab = VGroup()
    cols = 26
    # In the pose of beats 9 and 10 the front face runs from about -0.4 to -2.75
    # in the frame: under the nearest pit, above the caption, around the plates.
    half, y0, y1, z0, z1 = 5.9, -7.0, -6.4, -1.75, 2.3

    def stone(points, color):
        f = Polygon(*[self.at(*p) for p in points], fill_color=color, fill_opacity=1,
                    stroke_color=color, stroke_width=0.8)
        f.set_shade_in_3d(True)
        f.self_lit = True
        slab.add(f)

    for i in range(cols):
        xa, xb = -half + 2 * half * i / cols, -half + 2 * half * (i + 1) / cols
        s = i / (cols - 1)
        grain = rng.uniform(-0.05, 0.05)
        face = interpolate_color(ManimColor("#77756f"), ManimColor("#4b4a47"),
                                 float(np.clip(s + grain, 0, 1)))
        lid = interpolate_color(ManimColor("#d8d6cc"), ManimColor("#8b8982"),
                                float(np.clip(s + grain, 0, 1)))
        stone([(xa, y0, z0), (xb, y0, z0), (xb, y0, z1), (xa, y0, z1)], face)
        stone([(xa, y1, z0), (xb, y1, z0), (xb, y1, z1), (xa, y1, z1)], face)
        stone([(xa, y0, z1), (xb, y0, z1), (xb, y1, z1), (xa, y1, z1)], lid)
        stone([(xa, y0, z0), (xb, y0, z0), (xb, y1, z0), (xa, y1, z0)], lid)
    for x, c in ((-half, "#d8d6cc"), (half, "#4b4a47")):
        stone([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], c)

    def text_plate(rows, size, colors):
        body = VGroup(*[Text(r, font_size=size, color=c) for r, c in zip(rows, colors)])
        body.arrange(DOWN, buff=0.15)
        if body.width > 8.0:
            body.scale_to_fit_width(8.0)
        back = RoundedRectangle(width=body.width + 0.45, height=body.height + 0.3, corner_radius=0.12,
                                stroke_color=GRAY, stroke_width=1, stroke_opacity=0.5,
                                fill_color=BG, fill_opacity=0.9)
        body.move_to(back)
        return self.fixed(VGroup(back, body).move_to(DOWN * 1.58))  # centre of the front face

    plate_one = text_plate(["Preprint. Author line: OpenAI. December 19, 2026",
                            "The Riemann hypothesis for elliptic curves over Q",
                            "and their symmetric powers",
                            "Repository openai/math, family 386"], 34, [GRAY, INK, INK, GRAY])
    plate_two = text_plate(["The numbers for 37a1 and 11a3 were computed for this film.",
                            "A few curves illustrate. They do not test the statement."], 38, [INK, INK])

    # =========================================================== beat 9
    slab.shift(IN * 3.0)
    slab.set_opacity(0)
    self.cam(center=self.at(0, -3.6, 0), phi=50, theta=-90, zoom=0.72, run_time=0.9,
             added=[FadeOut(outline_faces), FadeOut(outline_glow), FadeOut(labels), FadeOut(tag),
                    slab.animate.shift(OUT * 3.0).set_opacity(1)])
    # No orbit here: the slab stays parallel to the plates. A slow push-in instead.
    self.caption("Not refereed, as far as we know.", run_time=0.5, added=[FadeIn(plate_one)])
    self.cam(zoom=0.735, run_time=31.4 - self.now(), rate_func=smooth)

    # =========================================================== beat 10
    self.caption("This film proves nothing.", run_time=0.9,
                 added=[FadeOut(plate_one, rate_func=squish_rate_func(smooth, 0.0, 0.35)),
                        Rotate(slab, angle=TAU, axis=RIGHT, about_point=self.at(0, (y0 + y1) / 2, (z0 + z1) / 2))])
    self.play(FadeIn(plate_two), run_time=0.3)
    self.cam(zoom=0.72, run_time=34.5 - self.now(), rate_func=smooth)
    self.play(FadeOut(plate_two), slab.animate.shift(IN * 3.0).set_opacity(0), run_time=0.5)
    self.remove(slab)

    # =========================================================== beat 11
    self.orbit(0.05)
    self.caption("A pit off the line would be errors that refuse to cancel.", run_time=0.5)
    self.cam(center=self.at(0, -1.1, 0), phi=30, theta=-76, zoom=0.66, run_time=3.6,
             added=[*[shade(w, 0.10) for w in walls], FadeOut(floor), FadeOut(haze)])
    self.until(39.2)

    # =========================================================== beat 12
    self.caption(None, run_time=0.2, added=[FadeOut(pits)])
    self.pull_back(run_time=1.0, added=[FadeOut(walls), FadeOut(stars),
                                        self.deck.animate.set_stroke(opacity=0.35)])
    self.play(FadeOut(lines), run_time=0.3)


class ErrorsThatCancelStory(MythosKit, ThreeDScene):
    ACT_FUNCS = {1: act_01, 2: act_02, 3: act_03, 4: act_04, 5: act_05, 6: act_06, 7: act_07, 8: act_08, 9: act_09, 10: act_10, 11: act_11, 12: act_12}
