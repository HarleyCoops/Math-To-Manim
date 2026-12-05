from manim import *
import numpy as np
import math
import random
import itertools
from fractions import Fraction

# ----------------------------------------------------------------------------
# PALETTE
# ----------------------------------------------------------------------------
C_BG = "#0c0c0b"
C_TEXT = "#faf9f5"
C_CORAL = "#d97757"
C_BLUE = "#6a9bcc"
C_OLIVE = "#788c5d"
C_GOLD = "#d4a27f"
C_GRAY = "#b0aea5"
config.background_color = C_BG

# ----------------------------------------------------------------------------
# CONSTANTS
# ----------------------------------------------------------------------------
STN = {
    "S1": (0, 0, 0), "S2": (18, 0, 0), "S3": (36, 0, 0), "S4": (54, 0, 0),
    "S5": (72, 0, 0), "S6": (90, 0, 0), "S7": (108, 0, 0), "S8": (126, 0, 0),
    "S9": (144, 0, 0), "S10": (162, 0, 0), "S11": (180, 0, 0), "S12": (198, 0, 0),
    "S13": (198, 16, 0), "S14": (214, 16, 0), "S15": (214, 0, 0),
    "S17": (198, -18, 0), "S18": (216, -18, 0), "S19": (234, -18, 0),
}
AMBIENT_RATE = 0.05
FSCALE = 2.2
BAR_UNIT = 2.4
N_BARS = 24
PILE_UNIT = 1.0
STAIR_D = 5
STEP_H = 0.45
STEP_T = 0.12
K_V = 2
N_DRAWN = 7
PLANE_R = 2.6
COEF_UNIT = 1.6
SKYLINE_MAX_DEG = 8
SPLIT_CONST = 24
L0 = 1
MU0 = 1
LEVEL_H = 1.6
TREE_DEPTH = 3
TREE_LEVEL_H = 4 / TREE_DEPTH
TREE_SPREAD = 6
N_BASE = 1
N_TOP = N_BASE + TREE_DEPTH
MU_LEN = 6.0
ZERO_H = 3.0
COUNTER_W_TARGET = 1.7
ZERO_ZOOM = 2.4
BIG_ZOOM = 3.0
SLAB_TILT_DEG = 35
GEAR_RATIO = 3
BAR_SCALE = 5
NUM_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
             6: "six", 7: "seven", 8: "eight", 9: "nine"}


def word(n):
    return NUM_WORDS.get(n, str(n))


# ----------------------------------------------------------------------------
# MATHEMATICS (every number on screen comes from here)
# ----------------------------------------------------------------------------
def x_k(k):
    return 1.0 / (k + 1)


def slot_count(d, nu):
    return nu * (d - 1) + (2 * d - 1) + 2


def g_coeffs(d, nu):
    c = [Fraction(0)] * d
    h = Fraction(1)
    k = 0
    while 2 * k < d:
        c[2 * k] = h
        h = h * (Fraction(1, nu) + k) / (k + 1)
        k += 1
    return c


def whispers(d, nu):
    g = [float(c) for c in g_coeffs(d, nu)]
    roots = np.roots(list(reversed(g)))
    return [1.0 / r for r in roots if abs(r) > 1e-12]


def product_coeffs(d, nu, max_deg):
    g = np.array([float(c) for c in g_coeffs(d, nu)])
    out = np.zeros(max_deg + 1)
    out[0] = 1.0
    for _ in range(nu):
        out = np.convolve(out, g)[: max_deg + 1]
    one_minus_z2 = np.array([1.0, 0.0, -1.0])
    return np.convolve(out, one_minus_z2)[: max_deg + 1]


def tau_bound(m):
    return 2.0 ** (-m)


def gamma_bound(m, n):
    # in units of mu_n, valid for m > n
    return 2.0 ** (-m - 2)


def tail_schematic(N):
    # declared SCHEMATIC decreasing rate, never zero
    return float(Fraction(3, 5)) * float(Fraction(7, 10)) ** N


def tfrac(fr):
    return "\\tfrac{%d}{%d}" % (fr.numerator, fr.denominator)


SC_D = 5
SC_TAU = Fraction(1, 2)
SC_NU = math.ceil(SC_D * SC_TAU ** (-SC_D))
SC_BIGD = slot_count(SC_D, SC_NU)
WH = whispers(SC_D, SC_NU)
RADIUS = max(abs(l) for l in WH)
COEFFS = product_coeffs(SC_D, SC_NU, SKYLINE_MAX_DEG)
CHOP_K = next(k for k in range(SC_D, SKYLINE_MAX_DEG + 1) if abs(COEFFS[k]) > 1e-9)
CHOP_C = float(COEFFS[CHOP_K])

FIRST_GAMMA = Fraction(1, 2 ** 3) * MU0
TAU1_BOUND = FIRST_GAMMA / (SPLIT_CONST * L0)
TAU2_BOUND = TAU1_BOUND / 2
D1_STEPS = 1 * slot_count(1, 1)
NU2 = D1_STEPS * TAU2_BOUND.denominator ** D1_STEPS
D2 = slot_count(D1_STEPS, NU2)
D2_STEPS = D1_STEPS * D2
AMP = 1 / math.sqrt(2)
CHEB_BAD = Fraction(1, 8) ** 2 / Fraction(1, 4) ** 2
INCOME = 1 - 2 * CHEB_BAD
PART10 = sum(x_k(k) ** 2 for k in range(10))
PARTALL = sum(x_k(k) ** 2 for k in range(N_BARS))
SLAB_ALPHA = math.radians(-10) - math.acos(
    -(1 / math.tan(math.radians(62))) * (1 / math.tan(math.radians(SLAB_TILT_DEG))))
_rng = random.Random(11)
_order = list(range(2 ** TREE_DEPTH))
_rng.shuffle(_order)
GOOD = sorted(_order[: math.ceil(2 ** TREE_DEPTH / 2)])

assert SC_NU == 160 and SC_BIGD == 651
assert len(WH) == 4
assert round(RADIUS, 3) == 0.237
assert CHOP_K == 6 and round(CHOP_C, 3) == -0.336
assert max(abs(c) for c in COEFFS[1:SC_D]) < 1e-9
assert TAU1_BOUND == Fraction(1, 192) and TAU2_BOUND == Fraction(1, 384)
assert NU2 == 169869312 and D2 == 339738631 and D2_STEPS == 1019215893
assert INCOME == Fraction(1, 2)
assert 2 * 2 <= SPLIT_CONST
assert tail_schematic(2) > 0.25 > tail_schematic(8)


# ----------------------------------------------------------------------------
# STAGE BUILDERS
# ----------------------------------------------------------------------------
def st(name, dx=0.0, dy=0.0, dz=0.0):
    return np.array(STN[name], dtype=float) + np.array([dx, dy, dz], dtype=float)


def V3(x, y, z=0.0):
    return np.array([x, y, z], dtype=float)


def box(base, sx, sy, h, color, op=0.85):
    hh = max(abs(h), 0.01)
    p = Prism(dimensions=[sx, sy, hh], fill_color=color, fill_opacity=op, stroke_width=0.5)
    p.set_stroke(C_TEXT, width=0.5, opacity=0.4)
    zc = h / 2 if abs(h) >= 0.01 else hh / 2
    p.move_to(np.array(base, dtype=float) + V3(0, 0, zc))
    return p


def staircase(origin, d, tile, axis):
    origin = np.array(origin, dtype=float)
    axis = np.array(axis, dtype=float)
    steps = VGroup()
    tops = []
    for i in range(d):
        c = origin + axis * tile * (i - (d - 1) / 2)
        h = (d - 1 - i) * STEP_H * tile / 0.9 + STEP_T
        steps.add(box(c, tile * 0.9, tile * 0.9, h, C_OLIVE, 0.85))
        tops.append(c + V3(0, 0, h))
    return steps, tops


def end_ring(center, color):
    return Circle(radius=0.42, color=color, stroke_width=5).move_to(center)


def slot_row(center, n=N_DRAWN, tile=0.9):
    center = np.array(center, dtype=float)
    tiles = VGroup(*[
        Square(side_length=tile, stroke_color=C_OLIVE, stroke_width=1.5,
               fill_color=C_OLIVE, fill_opacity=0.35).move_to(center + RIGHT * 1.15 * (j - (n - 1) / 2))
        for j in range(n)])
    r0 = end_ring(tiles[0].get_center(), C_CORAL)
    r1 = end_ring(tiles[-1].get_center(), C_BLUE)
    gap = VGroup()
    if n >= 5:
        mid = (tiles[3].get_center() + tiles[4].get_center()) / 2
        gap = VGroup(*[Dot(mid + UP * (0.62 + 0.12 * k), radius=0.025, color=C_GRAY) for k in range(3)])
    return tiles, r0, r1, gap


def stair_row(S):
    stairs, tops = [], []
    for j in range(N_DRAWN):
        s, t = staircase(S + V3((j - 3) * 1.6, 1.2), STAIR_D, 0.5, DOWN)
        stairs.append(s)
        tops.append(t)
    marks = VGroup(*[
        Elbow(width=0.15, color=C_GRAY).move_to(S + V3((j - 2.5) * 1.6, 1.2, 0)) for j in range(N_DRAWN - 1)])
    r0 = end_ring(S + V3(-3 * 1.6, 1.2), C_CORAL).scale(1.5)
    r1 = end_ring(S + V3(3 * 1.6, 1.2), C_BLUE).scale(1.5)
    gap = VGroup(*[Dot(S + V3(0.8, -0.35 - 0.12 * k, 0), radius=0.03, color=C_GRAY) for k in range(3)])
    return stairs, tops, marks, r0, r1, gap


def gear(center, r):
    g = VGroup(Circle(radius=r, color=C_OLIVE, stroke_width=3))
    for k in range(8):
        a = k * TAU / 8
        d = V3(math.cos(a), math.sin(a))
        g.add(Line(r * d, (r + 0.1) * d, color=C_OLIVE, stroke_width=4))
    g.move_to(center)
    return g


def _inner(zero):
    g = zero.family_members_with_points()[0]
    subs = g.get_subpaths()
    best = None
    for s in subs:
        w = s[:, 0].max() - s[:, 0].min()
        h = s[:, 1].max() - s[:, 1].min()
        if best is None or w * h < best[0]:
            best = (w * h, s)
    s = best[1]
    return s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max(), len(subs)


def make_zero():
    z = MathTex("0", color=C_TEXT)
    z.scale_to_fit_height(ZERO_H)
    x0, x1, y0, y1, n = _inner(z)
    w = (x1 - x0) if n > 1 else 0.45 * z.width
    z.stretch(max(1.0, COUNTER_W_TARGET / w), 0)
    return z


def counter_box(zero):
    x0, x1, y0, y1, n = _inner(zero)
    if n < 2:
        return zero.get_center(), 0.45 * zero.width - 0.16, 0.75 * zero.height - 0.16
    return V3((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) - 0.16, (y1 - y0) - 0.16


def frame_from(polar, az):
    n = V3(math.sin(polar) * math.cos(az), math.sin(polar) * math.sin(az), math.cos(polar))
    e1 = V3(math.cos(polar) * math.cos(az), math.cos(polar) * math.sin(az), -math.sin(polar))
    e2 = np.cross(n, e1)
    return n, e1, e2


def build_tower(origin):
    o = np.array(origin, dtype=float)
    n1 = slot_count(1, 1)
    seed = Dot3D(o + V3(0, 1, 0), radius=0.12, color=C_OLIVE, resolution=(6, 6))
    p1 = [o + V3((j - (n1 - 1) / 2) * 1.2, 1, LEVEL_H) for j in range(n1)]
    l1 = VGroup(*[Dot3D(p, radius=0.1, color=C_GRAY, resolution=(6, 6)) for p in p1])
    rings = VGroup(Circle(radius=0.26, color=C_CORAL, stroke_width=4).move_to(p1[0]),
                   Circle(radius=0.26, color=C_BLUE, stroke_width=4).move_to(p1[-1]))
    z2 = 2 * LEVEL_H

    def triple(x, op):
        return VGroup(*[Dot(o + V3(x + dx, 1, z2), radius=0.07, color=C_GRAY, fill_opacity=op)
                        for dx in (-0.25, 0, 0.25)])
    endL, endR, inL, inR = triple(-2.6, 0.85), triple(2.6, 0.85), triple(-1.7, 0.4), triple(1.7, 0.4)
    dash = DashedLine(o + V3(-1.2, 1, z2), o + V3(1.2, 1, z2), color=C_GRAY, stroke_width=2)
    c1 = o + V3(0, 1, LEVEL_H)
    s01 = VGroup(Line(seed.get_center(), p1[0]), Line(seed.get_center(), p1[-1])).set_stroke(C_OLIVE, 1.5)
    sL = Line(c1, o + V3(-2.6, 1, z2)).set_stroke(C_OLIVE, 1.5)
    sR = Line(c1, o + V3(2.6, 1, z2)).set_stroke(C_OLIVE, 1.5)
    return dict(seed=seed, p1=p1, l1=l1, rings=rings, endL=endL, endR=endR, inL=inL, inR=inR,
                dash=dash, s01=s01, sL=sL, sR=sR, z2=z2, o=o)


def tree_pos(origin, bits):
    x = sum((1 if b else -1) * TREE_SPREAD / 2 ** (i + 1) for i, b in enumerate(bits))
    return np.array(origin, dtype=float) + V3(x, 0, (TREE_DEPTH - len(bits)) * TREE_LEVEL_H)


def build_tree(origin, colored=True):
    edges = VGroup()
    for k in range(1, TREE_DEPTH + 1):
        for bits in itertools.product((0, 1), repeat=k):
            col = (C_BLUE if bits[-1] else C_CORAL) if colored else C_GRAY
            edges.add(Line(tree_pos(origin, bits[:-1]), tree_pos(origin, bits), color=col, stroke_width=3))
    lb = list(itertools.product((0, 1), repeat=TREE_DEPTH))
    leaves = VGroup(*[
        Circle(radius=0.16, stroke_width=1, color=C_GRAY, fill_color=C_GRAY, fill_opacity=0.8)
        .move_to(tree_pos(origin, b)) for b in lb])
    return edges, leaves, lb


# ----------------------------------------------------------------------------
# THE FILM
# ----------------------------------------------------------------------------
class NoRoomLeftJourney(ThreeDScene):
    # ------------------------------------------------------------ helpers
    def fix_in(self, mob):
        self.add_fixed_in_frame_mobjects(mob)
        self.remove(mob)
        return mob

    def amb_on(self, rate=AMBIENT_RATE):
        if self.ambient:
            self.stop_ambient_camera_rotation()
        self.begin_ambient_camera_rotation(rate=rate)
        self.ambient = True
        self.amb_rate = rate

    def amb_off(self):
        if self.ambient:
            self.stop_ambient_camera_rotation()
            self.ambient = False

    def orbit(self, rate):
        self.amb_on(rate)

    def cam(self, center=None, phi=None, theta=None, zoom=None, rt=1.5, added=(), dtheta=None, **kw):
        was = self.ambient
        rate = self.amb_rate
        self.amb_off()
        args = {}
        if phi is not None:
            args["phi"] = phi * DEGREES
        if dtheta is not None:
            args["theta"] = self.camera.get_theta() + dtheta * DEGREES
        elif theta is not None:
            args["theta"] = theta * DEGREES
        if zoom is not None:
            args["zoom"] = zoom
        if center is not None:
            args["frame_center"] = np.array(center, dtype=float)
        self.move_camera(added_anims=list(added), run_time=rt, **args, **kw)
        if was:
            self.amb_on(rate)

    def world_mobs(self):
        fixed = self.camera.fixed_in_frame_mobjects
        out = []
        for m in self.mobjects:
            if isinstance(m, ValueTracker) or m in fixed or m is self.camera._frame_center:
                continue
            out.append(m)
        return out

    def make_headline(self, text, fs):
        t = Text(text, font_size=fs, color=C_TEXT)
        if t.width > 12.6:
            words = text.split(" ")
            best = min(range(1, len(words)),
                       key=lambda k: abs(len(" ".join(words[:k])) - len(text) / 2))
            t = VGroup(Text(" ".join(words[:best]), font_size=fs, color=C_TEXT),
                       Text(" ".join(words[best:]), font_size=fs, color=C_TEXT)).arrange(DOWN, buff=0.35)
            if t.width > 12.6:
                t.scale_to_fit_width(12.6)
        return t

    def headline(self, text, fs, fin=0.8, hold=3.2):
        outs = self.cap_clear_anims() + self.card_out_anims()
        used = 0.0
        if outs:
            self.play(*outs, run_time=0.4)
            used = 0.4
        h = self.fix_in(self.make_headline(text, fs))
        self.play(FadeIn(h), run_time=fin)
        self.wait(max(0.2, hold - used))
        self.head = h

    def _cap_mob(self, text):
        t = Text(text, slant=ITALIC, font_size=30, color=C_TEXT)
        if t.width > 13.2:
            t.scale_to_fit_width(13.2)
        plate = Rectangle(width=t.width + 0.5, height=t.height + 0.3, stroke_width=0,
                          fill_color=C_BG, fill_opacity=0.6)
        g = VGroup(plate, t)
        g.to_edge(DOWN, buff=0.45)
        return g

    def cap_anims(self, text):
        new = self.fix_in(self._cap_mob(text))
        ans = [FadeIn(new)]
        if self.caption is not None:
            ans.append(FadeOut(self.caption))
        self.caption = new
        return ans

    def cap_clear_anims(self):
        if self.caption is None:
            return []
        a = [FadeOut(self.caption)]
        self.caption = None
        return a

    def cap(self, text, total=3.0, side=None, side_time=1.2):
        self.play(*self.cap_anims(text), run_time=0.5)
        rest = total - 0.5
        if side:
            t = min(side_time, max(rest, 0.2))
            self.play(*side, run_time=t)
            rest -= t
        if rest > 0.01:
            self.wait(rest)

    def make_card(self, parts, colors=None, readout=None):
        m = MathTex(*parts, color=C_TEXT)
        for i, c in (colors or {}).items():
            m[i].set_color(c)
        m.scale(1.2)
        if m.width > 11:
            m.scale_to_fit_width(11)
        if m.height > 1.0:
            m.scale_to_fit_height(1.0)
        items = VGroup(m)
        if readout:
            r = Text(readout, font_size=24, color=C_GRAY)
            if r.width > 11:
                r.scale_to_fit_width(11)
            items.add(r)
            items.arrange(DOWN, buff=0.18)
        plate = RoundedRectangle(corner_radius=0.15, width=items.width + 0.7, height=items.height + 0.4,
                                 stroke_color=C_GRAY, stroke_width=1, fill_color=C_BG, fill_opacity=0.85)
        plate.move_to(items)
        g = VGroup(plate, items)
        g.to_edge(UP, buff=0.35)
        g.formula = m
        return g

    def card_out_anims(self):
        if self.cardm is None:
            return []
        a = [FadeOut(self.cardm)]
        self.cardm = None
        return a

    def show_card(self, card, total=1.5):
        self.fix_in(card)
        if self.cardm is not None:
            self.play(FadeOut(self.cardm), run_time=0.4)
            self.play(FadeIn(card), run_time=0.6)
            used = 1.0
        else:
            self.play(FadeIn(card), run_time=0.8)
            used = 0.8
        self.cardm = card
        if total - used > 0.01:
            self.wait(total - used)

    def nilpotent_card(self):
        return self.make_card(["e,\\ te,\\ \\ldots,\\ t^{d-1}e", ";\\qquad", "t^{d}", "=", "0"],
                              {0: C_CORAL, 2: C_OLIVE})

    def ff(self, parts, colors, center, max_w=11.5):
        m = MathTex(*parts, color=C_TEXT)
        for i, c in colors.items():
            m[i].set_color(c)
        m.scale(FSCALE)
        if m.width > max_w:
            m.scale_to_fit_width(max_w)
        m.move_to(center)
        return m

    def planted(self, parts, colors, center):
        m = MathTex(*parts, color=C_TEXT).scale(FSCALE)
        for i, c in colors.items():
            m[i].set_color(c)
        z = make_zero()
        avail = 12 - z.width - 0.5
        if m.width > avail:
            m.scale_to_fit_width(avail)
        z.next_to(m, RIGHT, buff=0.5)
        z.set_y(m[-1].get_center()[1])
        g = VGroup(m, z)
        g.move_to(center)
        return g, m, z

    def glow(self, part, color, widths=((8, 0.25), (16, 0.12))):
        g = VGroup()
        for w, o in widths:
            c = part.copy()
            c.set_fill(opacity=0)
            c.set_stroke(color, width=w, opacity=o)
            g.add(c)
        return g

    def tour(self, parts, stops, dim=0.25):
        parts = list(parts)
        for stp in stops:
            i, zoom, move, hold, color, text = stp[:6]
            side = stp[6] if len(stp) > 6 else None
            anims = []
            if text:
                anims += self.cap_anims(text)
            for j, p in enumerate(parts):
                anims.append(p.animate.set_opacity(1.0 if j == i else dim))
            if self.glows is not None:
                anims.append(FadeOut(self.glows))
            g = self.glow(parts[i], color)
            anims.append(FadeIn(g))
            self.cam(parts[i].get_center(), 0, -90, zoom, move, added=anims)
            self.glows = g
            used = 0.0
            if side:
                used = min(1.0, hold)
                self.play(*side(), run_time=used)
            if hold - used > 0.01:
                self.wait(hold - used)

    def pull(self, parts, center, phi=18, zoom=1.0, rt=1.5, added=()):
        anims = [p.animate.set_opacity(1.0) for p in list(parts)]
        if self.glows is not None:
            anims.append(FadeOut(self.glows))
            self.glows = None
        self.cam(center, phi, -90, zoom, rt, added=anims + list(added))

    def fly(self, center, phi=18, theta=-90, zoom=1.0, rt=2.5, arriving=()):
        self.amb_off()
        leaving = self.world_mobs()
        for m in leaving:
            m.clear_updaters()
        anims = [FadeOut(m) for m in leaving]
        if self.head is not None:
            anims.append(FadeOut(self.head, rate_func=squish_rate_func(smooth, 1 - 0.6 / rt, 1)))
            self.head = None
        anims += self.cap_clear_anims() + self.card_out_anims()
        self.glows = None
        self.move_camera(phi=phi * DEGREES, theta=theta * DEGREES, zoom=zoom,
                         frame_center=np.array(center, dtype=float),
                         added_anims=anims + list(arriving), run_time=rt)

    def ret2d(self, center, rt=2.2, out=(), added=(), wait=0.3):
        self.amb_off()
        for m in out:
            m.clear_updaters()
        anims = [FadeOut(m) for m in out] + self.cap_clear_anims() + self.card_out_anims() + list(added)
        self.cam(center, 18, -90, 1.0, rt, added=anims)
        if wait:
            self.wait(wait)

    # ------------------------------------------------------------ construct
    def construct(self):
        random.seed(7)
        np.random.seed(7)
        self.camera.background_color = C_BG
        self.caption = None
        self.cardm = None
        self.head = None
        self.glows = None
        self.ambient = False
        self.amb_rate = AMBIENT_RATE
        self.set_camera_orientation(phi=0, theta=-90 * DEGREES, zoom=1.0, frame_center=st("S1"))
        for k in range(1, 20):
            getattr(self, "act%d" % k)()

    # ------------------------------------------------------------ ACT 1
    def act1(self):
        S = st("S1")
        h = self.fix_in(self.make_headline("Does every machine keep a room it never leaves?", 72))
        self.play(FadeIn(h), run_time=0.8)
        self.wait(2.4)
        self.play(FadeOut(h), run_time=0.8)
        f = self.ff(["B", "\\varphi", "=", "\\lambda", "\\varphi"],
                    {0: C_OLIVE, 1: C_CORAL, 3: C_GRAY, 4: C_CORAL}, st("S1", 0, 0.4))
        self.play(Write(f), run_time=1.2)
        self.wait(0.3)
        self.cap("In a finite space, some line always stays put.", 3.0)
        bars = [box(st("S1", -1.5 + 0.36 * k, 0, 0), 0.28, 0.28, BAR_UNIT * x_k(k), C_CORAL,
                    1.0 - 0.65 * k / (N_BARS - 1)) for k in range(N_BARS)]
        xe = -1.5 + 0.36 * N_BARS
        dots = DashedLine(st("S1", xe, 0, 0.02), st("S1", xe + 1.5, 0, 0.02), color=C_GRAY, stroke_width=2)
        self.cam(st("S1", 2.5, 0, 1.2), 62, -60, 0.9, 3.0,
                 added=[FadeOut(f)] + self.cap_clear_anims()
                 + [LaggedStart(*[GrowFromEdge(b, IN) for b in bars], lag_ratio=0.04), FadeIn(dots)])
        self.wait(0.5)
        self.amb_on(AMBIENT_RATE)
        l2 = ["\\ell^{2}", "=", "\\Bigl\\lbrace", "x = (x_0, x_1, x_2, \\ldots)", "\\;:\\;",
              "\\sum_{k} |x_k|^{2} < \\infty", "\\Bigr\\rbrace"]
        l2c = {0: C_OLIVE, 3: C_CORAL, 5: C_GRAY}
        lim = math.pi ** 2 / 6
        self.show_card(self.make_card(l2, l2c, f"sum of squares so far: {0.0:.3f}   (limit {lim:.3f})"), 1.5)
        self.cap("Hilbert space: infinitely many directions, squared lengths with a finite total.", 3.0)
        self.cap("Only the squares must add up. Here they total pi squared over six.", 0.5)
        self.orbit(0.08)
        sq = [Square(side_length=BAR_UNIT * x_k(k), stroke_color=C_GRAY, stroke_width=1.5,
                     fill_color=C_GRAY, fill_opacity=0.25)
              .move_to(st("S1", -1.5 + 0.36 * k, 0, BAR_UNIT * x_k(k) + 0.02)) for k in range(10)]
        self.play(LaggedStart(*[FadeIn(s) for s in sq], lag_ratio=0.1), run_time=1.0)
        pile = box(st("S1", -3, 1.5, 0), 0.6, 0.6, PILE_UNIT * PART10, C_GRAY, 0.7)
        self.play(*[FadeOut(s, target_position=pile.get_center()) for s in sq],
                  GrowFromEdge(pile, IN), run_time=1.0)
        self.show_card(self.make_card(
            l2, l2c, f"sum of squares, first ten bars: {PART10:.3f}   (limit {lim:.3f})"), 1.0)
        self.ret2d(S, 2.2, out=bars + [dots, pile])
        f = self.ff(["\\forall\\,T \\in \\mathcal{B}(H)", "\\;\\;\\exists\\;", "M", "\\neq \\{0\\},", "\\;M",
                     "\\neq", "H", ":\\quad", "T(M) \\subseteq M", "\\;?"],
                    {0: C_OLIVE, 2: C_OLIVE, 4: C_OLIVE, 8: C_OLIVE}, S)
        self.play(LaggedStart(*[Write(p) for p in f], lag_ratio=0.15), run_time=1.3)
        self.wait(0.2)
        self.cap("Must every operator keep a closed room, neither nothing nor everything?", 3.0)
        self.tour(f, [
            (2, 2.6, 1.4, 2.1, C_OLIVE, "The room: a closed subspace that contains its own limits."),
            (8, 2.6, 1.4, 2.1, C_OLIVE, "Whatever starts inside the room lands inside the room.")])
        self.pull(f, S)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 2
    def act2(self):
        S = st("S2")
        self.headline("We start from nothing.", 76, 0.7, 2.8)
        self.fly(S, rt=2.5)
        g, m, z = self.planted(["K_{0}", "=", "\\mathbb{C}", ",\\qquad", "T_{0}", "="],
                               {0: C_OLIVE, 2: C_GRAY, 4: C_OLIVE}, S)
        parts = list(m) + [z]
        p0 = st("S2", -4.2, 1.9)
        seed = VGroup(Circle(radius=0.3, stroke_width=0, fill_color=C_OLIVE, fill_opacity=0.12).move_to(p0),
                      Circle(radius=0.18, stroke_width=0, fill_color=C_OLIVE, fill_opacity=0.25).move_to(p0),
                      Dot(p0, radius=0.09, color=C_OLIVE))
        self.play(FadeIn(seed), Write(m), run_time=0.8)
        self.play(DrawBorderThenFill(z), run_time=1.2)
        self.cap("Level zero: one point of light, and the machine that sends everything to nothing.", 3.0)
        self.tour(parts, [(6, ZERO_ZOOM, 2.4, 0.6, C_TEXT, None)])
        self.cap("Remember this zero. The whole proof is built on it.", 3.0)
        self.wait(0.6)
        self.pull(parts, S, rt=2.0)

    # ------------------------------------------------------------ ACT 3
    def act3(self):
        S = st("S3")
        self.headline("A block is a staircase that ends in nothing.", 68, 0.7, 2.8)
        steps, tops = staircase(st("S3", 0, 1.5), STAIR_D, 0.9, RIGHT)
        e = Arrow3D(start=tops[0], end=tops[0] + OUT * 0.8, color=C_CORAL, resolution=8)
        self.fly(st("S3", 0, 1.5, 1.2), 60, -50, 0.95, 3.0,
                 arriving=[LaggedStart(*[FadeIn(s) for s in steps], lag_ratio=0.15), FadeIn(e)])
        self.amb_on(AMBIENT_RATE)
        self.show_card(self.nilpotent_card(), 1.5)
        self.cap("Each turn of the block moves the vector one step down.", 2.5)
        self.cap("After d turns it has fallen off the bottom. Nothing is left.", 0.5)
        self.orbit(0.08)
        for i in range(STAIR_D - 1):
            self.play(e.animate.shift(tops[i + 1] - tops[i]),
                      Indicate(steps[i], color=C_OLIVE, scale_factor=1.05), run_time=0.8)
        self.play(FadeOut(e, shift=RIGHT * 0.9 + IN * 0.3, scale=0.2),
                  Indicate(steps[-1], color=C_OLIVE, scale_factor=1.05), run_time=0.8)
        ed = Dot(tops[0] + OUT * 0.02, radius=0.12, color=C_CORAL)
        self.ret2d(S, 2.2, added=[FadeIn(ed)])
        desc = self.ff(["e", "\\to", "te", "\\to", "t^{2}e", "\\to", "\\cdots", "\\to", "t^{d-1}e", "\\to", "0"],
                       {0: C_CORAL, 2: C_CORAL, 4: C_CORAL, 8: C_CORAL, 10: C_GRAY}, st("S3", 0, -2.2))
        self.play(Write(desc), ed.animate.move_to(tops[-1] + OUT * 0.02), run_time=1.3)
        self.wait(0.2)
        self.cap("The staircase shows the order of the basis, not right angles.", 3.0)
        shel = self.ff(["K", "\\supset", "tK", "\\supset", "t^{2}K", "\\supset", "\\cdots", "\\supset",
                        "t^{d-1}K", "\\supset", "\\{0\\}"],
                       {0: C_OLIVE, 2: C_OLIVE, 4: C_OLIVE, 8: C_OLIVE, 10: C_GRAY}, st("S3", 0, -2.2))
        tile = 0.9
        xr = tops[-1][0] + tile / 2
        yc = tops[0][1]
        brs = []
        for k in range(STAIR_D):
            pad = 0.1 * (STAIR_D - k)
            xl = tops[k][0] - tile / 2 - pad
            brs.append(Rectangle(width=(xr + pad) - xl, height=tile + 2 * pad, stroke_color=C_OLIVE,
                                 stroke_width=3).move_to(V3((xl + xr + pad) / 2, yc, 0)))
        self.play(*[ReplacementTransform(desc[i], shel[i]) for i in range(len(desc))],
                  LaggedStart(*[Create(b) for b in brs], lag_ratio=0.15), FadeOut(ed), run_time=1.6)
        self.add(shel)
        self.wait(0.4)
        self.cap("A block has exactly d plus one rooms, nested like shelves.", 3.0)
        fb = self.ff(["\\mathbb{C}[t]", "\\,v", "=", "t^{k}K", ",\\quad", "k = \\text{first non-zero step of } v"],
                     {0: C_GOLD, 1: C_CORAL, 3: C_OLIVE, 5: C_GRAY}, st("S3", 0, -2.2))
        vd = Dot(tops[K_V] + OUT * 0.02, radius=0.12, color=C_CORAL)
        self.play(FadeTransform(shel, fb), *[FadeOut(b) for k, b in enumerate(brs) if k != K_V],
                  FadeIn(vd), run_time=1.3)
        self.wait(0.2)
        self.cap("Any vector, cranked through every recipe, fills one whole shelf.", 3.0)
        fill = Rectangle(width=brs[K_V].width, height=brs[K_V].height, stroke_width=0,
                         fill_color=C_OLIVE, fill_opacity=0.35).move_to(brs[K_V])
        self.tour(fb, [
            (0, 2.6, 1.4, 2.1, C_GOLD, "All polynomials in t: every recipe made from turns of the crank."),
            (3, 2.6, 1.4, 2.1, C_OLIVE, "Only the first non-zero step matters. Size is irrelevant.",
             lambda: [GrowFromEdge(fill, LEFT)])])
        self.pull(fb, S)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 4
    def act4(self):
        S = st("S4")
        self.headline("Lay many copies side by side.", 76, 0.7, 2.8)
        stairs, tops, marks, r0, r1, gap = stair_row(S)
        toks = [Dot3D(tops[j][0] + OUT * 0.1, radius=0.1, color=C_CORAL, resolution=(6, 6))
                for j in range(N_DRAWN)]
        self.fly(st("S4", 0, 1.2, 1.0), 58, -65, 0.85, 3.0,
                 arriving=[LaggedStart(*[FadeIn(s) for s in stairs], lag_ratio=0.12),
                           FadeIn(marks), FadeIn(r0), FadeIn(r1), FadeIn(gap)] + [FadeIn(t) for t in toks])
        self.amb_on(AMBIENT_RATE)
        self.show_card(self.make_card(
            ["K^{D}", "=", "\\underbrace{K \\oplus K \\oplus \\cdots \\oplus K}_{D \\text{ copies}}"],
            {0: C_OLIVE, 2: C_OLIVE}), 1.5)
        self.cap("D copies of the old space, side by side and mutually perpendicular.", 3.0)
        self.show_card(self.make_card(["t \\otimes 1", "=", "t \\oplus t \\oplus \\cdots \\oplus t"],
                                      {0: C_OLIVE, 2: C_OLIVE}), 1.5)
        self.cap("The same block runs in every slot. Nothing is coupled yet.", 0.5)
        self.orbit(0.07)
        for i in (1, 2):
            self.play(*[toks[j].animate.move_to(tops[j][i] + OUT * 0.1) for j in range(N_DRAWN)], run_time=1.2)
            self.wait(0.3)
        self.ret2d(S, 2.2, out=toks)
        f = self.ff(["v", "=", "(", "v_{0}", ",", "v_{1}", ",", "\\ldots", ",", "v_{D-1}", ")"],
                    {0: C_CORAL, 3: C_CORAL, 9: C_BLUE}, st("S4", 0, -2.4))
        self.play(Write(f), run_time=1.2)
        self.wait(0.3)
        self.cap("One vector is a row of pieces, one per slot.", 2.5)
        self.tour(f, [
            (3, 2.6, 1.3, 1.7, C_CORAL, "Its piece in the first slot. Coral marks this end.",
             lambda: [Indicate(r0, color=C_CORAL)]),
            (9, 2.6, 1.5, 1.5, C_BLUE, "Its piece in the last slot. Blue marks that end.",
             lambda: [Indicate(r1, color=C_BLUE)])])
        self.pull(f, S)
        self.cap("Each piece is itself a vector: one staircase's worth.", 2.5)
        self.play(Indicate(r0, color=C_CORAL), Indicate(r1, color=C_BLUE), run_time=0.6)

    # ------------------------------------------------------------ ACT 5
    def act5(self):
        S = st("S5")
        P = st("S5", 0, -0.7)
        self.headline("Give every copy a weight: two shouts, many whispers.", 66)
        self.fly(S, rt=2.5)
        wts = self.ff(["u_{0} = -1", ",\\quad", "u_{D-1} = +1", ",\\quad",
                       "|u_{j}| \\le \\tau \\ \\ (0 < j < D-1)"],
                      {0: C_CORAL, 2: C_BLUE, 4: C_GOLD}, st("S5", 0, 2.7))
        axes = VGroup(Line(P + LEFT * 3.1, P + RIGHT * 3.1), Line(P + DOWN * 2.8, P + UP * 2.8))
        axes.set_stroke(C_GRAY, 1, opacity=0.4)
        unit = Circle(radius=PLANE_R, color=C_GRAY, stroke_width=1.5).move_to(P)
        pc = Dot(P + LEFT * PLANE_R, radius=0.11, color=C_CORAL)
        pb = Dot(P + RIGHT * PLANE_R, radius=0.11, color=C_BLUE)
        wd = VGroup(*[Dot(P + PLANE_R * V3(l.real, l.imag), radius=0.07, color=C_GOLD) for l in WH])
        zd = Dot(P, radius=0.06, color=C_GRAY)
        tc = DashedVMobject(Circle(radius=PLANE_R * float(SC_TAU), color=C_GOLD, stroke_width=1.5).move_to(P),
                            num_dashes=40)
        rr = Circle(radius=PLANE_R * RADIUS, color=C_GOLD, stroke_width=3).move_to(P)
        self.play(Write(wts), Create(axes), Create(unit), run_time=1.0)
        self.play(FadeIn(pc, scale=2), FadeIn(pb, scale=2), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(d, scale=2) for d in wd], lag_ratio=0.2), FadeIn(zd), Create(tc),
                  run_time=1.0)
        self.cap(f"Illustration only: block size {word(SC_D)}, not a level of the real tower.", 3.0)
        self.tour(wts, [
            (0, 2.5, 1.3, 1.7, C_CORAL, "The first slot gets weight minus one: a loud pole.",
             lambda: [Indicate(pc, color=C_CORAL, scale_factor=1.8)]),
            (2, 2.5, 1.3, 1.7, C_BLUE, "The last slot gets plus one: the opposite pole.",
             lambda: [Indicate(pb, color=C_BLUE, scale_factor=1.8)]),
            (4, 2.5, 1.3, 1.7, C_GOLD, "Every middle slot gets a whisper, no larger than tau.",
             lambda: [Indicate(wd, color=C_GOLD, scale_factor=1.3)])])
        self.pull(wts, S)
        self.cap(f"{word(len(WH)).capitalize()} points, each repeated {SC_NU} times. "
                 f"Radius {RADIUS:.3f}, below tau {float(SC_TAU)}.", 3.0,
                 side=[Indicate(wd, color=C_GOLD, scale_factor=1.3),
                       FadeIn(rr, rate_func=there_and_back)], side_time=1.4)
        self.remove(rr)
        cnt = self.ff(["D", "=", "\\nu\\,(d-1)", "+", "(2d-1)", "+", "2"],
                      {0: C_OLIVE, 2: C_GOLD, 4: C_GRAY}, st("S5", 0, 2.7))
        self.play(ReplacementTransform(wts, cnt), run_time=1.3)
        self.wait(0.2)
        self.cap(f"Whispers, silent zeros, two loud ends: {SC_BIGD} slots in this small case.", 3.0)
        rec = self.ff(["(1 - z^{2})", "\\,g(z)^{\\nu}", "\\equiv", "1", "\\pmod{z^{d}}"],
                      {0: C_CORAL, 1: C_GOLD, 4: C_OLIVE}, st("S5", 0, 2.7))
        self.play(FadeTransform(cnt, rec), run_time=1.3)
        self.wait(0.2)
        self.cap("The two poles and the whispers cancel, as far as the block sees.", 3.0)
        cols = []
        for k in range(SKYLINE_MAX_DEG + 1):
            col = C_TEXT if k == 0 else (C_GOLD if k < SC_D else C_GRAY)
            cols.append(box(P + V3((k - 4) * 0.8, 0, 0), 0.5, 0.5, COEF_UNIT * float(COEFFS[k]), col, 0.85))
        bx = (SC_D - 0.5 - 4) * 0.8
        blade = box(P + V3(bx, 0, 2.0), 0.02, 1.2, 3.0, C_GRAY, 0.7)
        old = [rec, axes, unit, pc, pb, wd, zd, tc]
        self.cam(st("S5", 0, -0.7, 1.0), 60, -75, 0.9, 2.8,
                 added=[FadeOut(m) for m in old] + self.cap_clear_anims()
                 + [LaggedStart(*[GrowFromEdge(c, IN) for c in cols], lag_ratio=0.08), FadeIn(blade)])
        self.wait(0.2)
        self.amb_on(AMBIENT_RATE)
        ident = ["\\prod_{j=0}^{D-1}", "(1 - u_{j} z)", "=", "1", "+", "O(z^{d})"]
        idc = {1: C_GOLD, 5: C_GRAY}
        r1 = "computed sizes, degrees 1 to %d: " % (SC_D - 1) + ", ".join(
            f"{abs(c):.1e}" for c in COEFFS[1:SC_D])
        self.show_card(self.make_card(ident, idc, r1), 1.5)
        self.cap("Below degree d the product is exactly one. Printed leftovers are rounding error.", 3.0)
        self.cap(f"The chopped term is not small: {CHOP_C:.3f}. The block just cannot see it.", 0.5)
        self.orbit(0.08)
        self.play(blade.animate.shift(IN * 3.5), run_time=0.8)
        self.play(*[c.animate.set_fill(opacity=0.3) for c in cols[SC_D:]], run_time=0.6)
        self.play(Indicate(cols[CHOP_K], color=C_TEXT, scale_factor=1.15), run_time=0.8)
        self.show_card(self.make_card(
            ident, idc, f"first chopped coefficient (degree {CHOP_K}): {CHOP_C:.3f}"), 1.3)
        self.show_card(self.nilpotent_card(), 1.5)
        self.cap("Since t to the d is zero, the block is blind beyond it.", 2.5)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 6
    def act6(self):
        S = st("S6")
        self.headline("Now tie the copies together with a whisper-thin thread.", 66)
        stairs, tops, marks, r0, r1, gap = stair_row(S)
        threads = [Line(tops[j][-1], tops[j + 1][0], color=C_GOLD, stroke_width=1.0)
                   for j in range(N_DRAWN - 1)]
        tok = Dot3D(tops[0][0] + OUT * 0.11, radius=0.11, color=C_CORAL, resolution=(6, 6))
        self.fly(st("S6", 0, 1.2, 1.0), 60, -70, 0.85, 3.0,
                 arriving=[LaggedStart(*[FadeIn(s) for s in stairs], lag_ratio=0.1), FadeIn(marks),
                           FadeIn(r0), FadeIn(r1), FadeIn(gap),
                           LaggedStart(*[Create(t) for t in threads], lag_ratio=0.15), FadeIn(tok)])
        self.amb_on(AMBIENT_RATE)
        self.show_card(self.make_card(["S", "=", "t \\otimes 1", "+", "\\varepsilon", "R"],
                                      {0: C_OLIVE, 2: C_OLIVE, 4: C_GOLD, 5: C_GOLD}), 1.5)
        self.cap("The new operator: the old block everywhere, plus one small link.", 3.0)
        self.cap("Schematic: down a column, then across the thread to the next.", 0.5)
        self.orbit(0.09)
        seq = [(0, i) for i in range(1, STAIR_D)] + [(1, 0)] + [(1, i) for i in range(1, STAIR_D)] + [(2, 0)]
        op = 1.0
        for c, i in seq:
            if i == 0:
                op *= 0.8
                self.play(tok.animate.move_to(tops[c][0] + OUT * 0.11).set_opacity(op),
                          threads[c - 1].animate.set_stroke(width=2.5), run_time=0.45)
            else:
                self.play(tok.animate.move_to(tops[c][i] + OUT * 0.11), run_time=0.45)
        self.show_card(self.make_card(["S^{d}", "=", "\\varepsilon", "\\,y"],
                                      {0: C_OLIVE, 2: C_GOLD, 3: C_OLIVE}), 1.5)
        self.cap("Run the new operator d times and you have moved one column over.", 3.0)
        self.ret2d(S, 2.2, out=[tok])
        fy = self.ff(["(y\\,v)_{j}", "=", "u_{j}", "\\,t\\,v_{j}", "+", "\\tau\\,v_{j-1}"],
                     {0: C_OLIVE, 2: C_GOLD, 3: C_OLIVE, 5: C_GOLD}, st("S6", 0, -2.4))
        self.play(Write(fy), run_time=1.2)
        self.wait(0.3)
        self.cap("The slot-mover y: each slot's weighted block, plus a hand-off.", 3.0)
        self.tour(fy, [
            (2, 2.7, 1.3, 1.7, C_OLIVE, "That slot's own weight from the last act."),
            (5, 2.7, 1.3, 1.7, C_GOLD, "The thread: a hand-off of true size tau.")])
        self.pull(fy, S)
        ga = self.ff(["\\lVert", "S", "-", "t \\otimes 1", "\\rVert", "\\le", "\\tau"],
                     {1: C_OLIVE, 3: C_OLIVE, 6: C_GOLD}, st("S6", 0, -2.4))
        self.play(FadeTransform(fy, ga), run_time=1.3)
        self.wait(0.2)
        self.cap("The wired machine differs from the unwired one by at most tau.", 3.0)
        self.cap("Tiny in size. Yet D short ladders become one long ladder.", 0.5)
        self.play(LaggedStart(*[Indicate(t, color=C_TEXT, scale_factor=1.0) for t in threads],
                              lag_ratio=0.15), run_time=1.3)
        self.play(*[Indicate(s, color=C_GOLD, scale_factor=1.05) for s in stairs], run_time=0.9)
        self.wait(0.9)

    # ------------------------------------------------------------ ACT 7
    def act7(self):
        S = st("S7")
        R = st("S7", 0, -0.8)
        self.headline("Reach: one tool can always carry the first end to the last.", 64)
        self.fly(S, rt=2.5)
        fa = self.ff(["I_{1}(S)", "=", "\\lbrace\\,", "A \\in S^{2}\\,\\mathbb{C}[S]", "\\;:\\;",
                      "\\lVert A \\rVert \\le 1", "\\,\\rbrace"],
                     {0: C_GOLD, 3: C_GOLD, 5: C_GOLD}, st("S7", 0, 2.5))
        ball = Circle(radius=1.6, color=C_GOLD, stroke_width=3).move_to(R)
        rng = random.Random(3)
        tools = []
        while len(tools) < 9:
            x, y = rng.uniform(-1.3, 1.3), rng.uniform(-1.3, 1.3)
            if x * x + y * y < 1.3 ** 2:
                tools.append(Dot(R + V3(x, y), radius=0.08, color=C_GOLD))
        bad = VGroup(Dot(R + V3(-2.4, 0.5), radius=0.08, color=C_GRAY),
                     Dot(R + V3(-2.4, -0.5), radius=0.08, color=C_GRAY))
        self.play(Write(fa), Create(ball), run_time=1.1)
        self.play(LaggedStart(*[FadeIn(d, scale=2) for d in tools], lag_ratio=0.1), FadeIn(bad), run_time=0.9)
        self.cap("Allowed tools: polynomials in S starting at the second power, size at most one.", 3.0)
        g3 = self.glow(fa[3], C_GOLD)
        self.cap("No constant term, no first power. The gold sphere is a schematic.", 2.5,
                 side=[Indicate(bad, color=C_TEXT, scale_factor=1.6), FadeIn(g3)], side_time=1.0)
        fr = self.ff(["\\exists\\,A \\in I_{1}(S):", "\\;\\operatorname{Re}", "\\langle A", "v", ",", "w",
                      "\\rangle", "\\ge", "\\mu", "> 0"],
                     {0: C_GOLD, 2: C_GOLD, 3: C_CORAL, 5: C_BLUE, 8: C_GOLD}, st("S7", 0, 2.5))
        tiles, r0, r1, gap = slot_row(R)
        va = Arrow(tiles[0].get_center() + DOWN * 0.3, tiles[0].get_center() + UP * 0.75, buff=0,
                   color=C_CORAL, stroke_width=6)
        wa = Arrow(tiles[-1].get_center() + DOWN * 0.3, tiles[-1].get_center() + UP * 0.75, buff=0,
                   color=C_BLUE, stroke_width=6)
        a0, a1 = va.get_end(), wa.get_end()
        arc = ArcBetweenPoints(a0, a1, angle=-PI / 3, color=C_GOLD, stroke_width=4)
        kept = tools[0]
        self.play(FadeTransform(fa, fr), FadeOut(g3), FadeOut(ball, shift=LEFT * 2), FadeOut(bad, shift=LEFT * 2),
                  *[FadeOut(d, shift=LEFT * 2) for d in tools[1:]],
                  FadeIn(tiles), FadeIn(r0), FadeIn(r1), FadeIn(gap), FadeIn(va), FadeIn(wa),
                  ReplacementTransform(kept, arc), run_time=1.6)
        self.wait(0.4)
        self.cap("Reach: some allowed tool carries v onto w by a definite amount.", 3.0)
        mc = st("S7", 0, -2.0)
        mu_bar = VGroup(Line(mc + LEFT * MU_LEN / 4, mc + RIGHT * MU_LEN / 4),
                        Line(mc + LEFT * MU_LEN / 4 + DOWN * 0.12, mc + LEFT * MU_LEN / 4 + UP * 0.12),
                        Line(mc + RIGHT * MU_LEN / 4 + DOWN * 0.12, mc + RIGHT * MU_LEN / 4 + UP * 0.12))
        mu_bar.set_stroke(C_GOLD, 5)
        self.tour(fr, [
            (3, 2.6, 1.3, 1.7, C_CORAL, "A vector with real weight in the first slot."),
            (5, 2.6, 1.3, 1.7, C_BLUE, "A vector with real weight in the last slot."),
            (8, 2.8, 1.3, 1.7, C_GOLD, "A definite positive amount. It exists; it has no formula.",
             lambda: [Create(mu_bar)])])
        self.pull(fr, S)
        self.cap("The tool depends on the pair. Mu is a length, never a number.", 0.5)
        for da, db, ang in ((0.5, -0.4, -PI / 5), (-0.8, 0.7, -PI / 2)):
            self.play(Rotate(va, da, about_point=va.get_start()), Rotate(wa, db, about_point=wa.get_start()),
                      Transform(arc, ArcBetweenPoints(a0, a1, angle=ang, color=C_GOLD, stroke_width=4)),
                      run_time=1.0)
        self.wait(1.1)

    # ------------------------------------------------------------ ACT 8
    def act8(self):
        S = st("S8")
        R = st("S8", 0, -0.8)
        self.headline("Split: one tool can work on both ends and nothing between.", 64)
        self.fly(S, rt=2.5)
        iso = self.ff(["W_{\\pm}", "=", "\\tfrac{1}{2}", "\\bigl(", "y^{2}", "\\pm", "S\\,y", "\\bigr)",
                       "\\approx", "(t^{2} \\otimes 1)\\,E_{\\pm}"],
                      {0: C_GOLD, 2: C_GRAY, 4: C_OLIVE, 6: C_OLIVE, 9: C_GOLD}, st("S8", 0, 2.5))
        tiles, r0, r1, gap = slot_row(R)
        mids = list(tiles[1:-1])
        self.play(Write(iso), FadeIn(tiles), FadeIn(r0), FadeIn(r1), FadeIn(gap), run_time=1.5)
        self.wait(0.5)
        self.cap("Two tools, built from S alone, each nearly isolates one end.", 3.0)
        self.tour(iso, [
            (4, 2.5, 1.3, 1.6, C_OLIVE, "The slot-mover twice: both ends count plus one.",
             lambda: [tiles[0].animate.set_fill(C_GOLD, opacity=0.9),
                      tiles[-1].animate.set_fill(C_GOLD, opacity=0.9)]),
            (6, 2.5, 1.3, 1.6, C_OLIVE, "Once more with S: the ends count plus one and minus one.",
             lambda: [tiles[0].animate.set_fill(C_BG, opacity=0.9)]),
            (9, 2.5, 1.3, 1.6, C_GOLD, "What survives: the old block squared, on one end only.",
             lambda: [tiles[-1].animate.set_fill(C_GOLD, opacity=1.0),
                      tiles[0].animate.set_fill(C_OLIVE, opacity=0.08)]
             + [t.animate.set_fill(C_GOLD, opacity=0.12) for t in mids])])
        self.pull(iso, S)
        self.cap("Plus keeps the last slot. Minus keeps the first. Nearly, not exactly.", 0.5)
        self.play(tiles[-1].animate.set_fill(C_BLUE, opacity=0.9), run_time=0.8)
        self.wait(0.4)
        self.play(tiles[-1].animate.set_fill(C_GOLD, opacity=0.12),
                  tiles[0].animate.set_fill(C_CORAL, opacity=0.9), run_time=0.8)
        self.wait(0.5)
        Lm = self.ff(["\\lVert p_{A}(X) - p_{A}(Y) \\rVert", "\\le", "L", "\\,\\lVert X - Y \\rVert"],
                     {0: C_GOLD, 2: C_OLIVE}, st("S8", 0, 2.5))
        base = R + UP * 1.0
        dot = Dot(base, radius=0.12, color=C_GOLD)
        gr = gear(base + RIGHT * 0.9, 0.35)
        self.play(FadeTransform(iso, Lm), FadeIn(dot), FadeIn(gr),
                  *[t.animate.set_fill(C_OLIVE, opacity=0.35) for t in tiles], run_time=1.3)
        self.wait(0.2)
        tt, ph = ValueTracker(0.0), ValueTracker(0.0)
        dot.add_updater(lambda m: m.move_to(
            base + UP * 0.5 * GEAR_RATIO * tt.get_value() * math.sin(ph.get_value())))
        self.cap("Nudge the operator by tau; a tool wobbles by at most L tau.", 0.5)
        self.play(tt.animate.set_value(0.3), ph.animate.set_value(3 * PI), Rotate(gr, PI),
                  run_time=1.2, rate_func=linear)
        self.play(tt.animate.set_value(0.1), ph.animate.set_value(6 * PI), Rotate(gr, PI / 2),
                  run_time=1.2, rate_func=linear)
        dot.clear_updaters()
        self.tour(Lm, [(2, 2.8, 1.8, 0.2, C_OLIVE, None)])
        self.cap("The stiffness of the block. It exists; the film shows no number.", 2.5)
        self.pull(Lm, S)
        sp = self.ff(["\\bigl\\lVert", "G", "-", "A_{-} \\oplus 0 \\oplus \\cdots \\oplus 0 \\oplus A_{+}",
                      "\\bigr\\rVert", "\\le", str(SPLIT_CONST), "\\,L", "\\,\\tau"],
                     {1: C_GOLD, 3: C_GOLD, 7: C_OLIVE, 8: C_GOLD}, st("S8", 0, 2.5))
        e0 = Square(side_length=0.35, color=C_GOLD, fill_color=C_GOLD, fill_opacity=1).move_to(tiles[0])
        e1 = Square(side_length=0.35, color=C_GOLD, fill_color=C_GOLD, fill_opacity=1).move_to(tiles[-1])
        G = Dot(st("S8", 0, 0.45), radius=0.12, color=C_GOLD)
        halo = Circle(radius=0.5, color=C_OLIVE, stroke_width=3).move_to(G)
        self.play(FadeTransform(Lm, sp), FadeOut(dot), FadeOut(gr), FadeIn(e0), FadeIn(e1), FadeIn(G),
                  Create(halo), run_time=1.7)
        halo.t = 0.0

        def breathe(m, dt):
            m.t += dt
            m.scale_to_fit_width(1.0 * (1 + 0.05 * math.sin(2.5 * m.t)))
            m.move_to(G)
        halo.add_updater(breathe)
        self.wait(0.3)
        self.cap("Split: one allowed tool nearly equals any chosen pair of end tools.", 3.0)
        self.tour(sp, [(3, 2.2, 1.8, 0.2, C_GOLD, None)])
        self.cap("The wish: one chosen tool on each end, nothing between.", 2.5)
        self.pull(sp, S)
        t0 = Triangle(color=C_GOLD, fill_color=C_GOLD, fill_opacity=1).scale(0.22).move_to(tiles[0])
        t1 = Triangle(color=C_GOLD, fill_color=C_GOLD, fill_opacity=1).scale(0.22).rotate(PI).move_to(tiles[-1])
        self.cap(f"One uniform price for every choice: {SPLIT_CONST} L tau. The olive halo.", 3.0,
                 side=[ReplacementTransform(e0, t0), ReplacementTransform(e1, t1)], side_time=1.0)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 9
    def act9(self):
        S = st("S9")
        self.headline("Repeat the step forever and a tower grows.", 70)
        tw = build_tower(S)
        o, z2 = tw["o"], tw["z2"]
        self.fly(st("S9", 0, 1.0, 2.2), 65, -60, 0.8, 3.0, arriving=[LaggedStart(
            FadeIn(tw["seed"]), Create(tw["s01"]), AnimationGroup(FadeIn(tw["l1"]), FadeIn(tw["rings"])),
            AnimationGroup(Create(tw["sL"]), Create(tw["sR"])),
            AnimationGroup(FadeIn(tw["endL"]), FadeIn(tw["endR"]), FadeIn(tw["inL"]), FadeIn(tw["inR"]),
                           Create(tw["dash"])), lag_ratio=0.5)])
        self.amb_on(AMBIENT_RATE)
        self.show_card(self.make_card(
            ["K_{0} = \\mathbb{C}", ",\\qquad", "K_{n+1}", "=", "K_{n}^{\\,D_{n+1}}"],
            {0: C_OLIVE, 2: C_OLIVE, 4: C_OLIVE}), 1.5)
        self.cap("One point, then exactly three, then a level far too big to draw.", 3.0)
        emb = self.make_card(["b", "\\;\\longmapsto\\;", "\\tfrac{1}{\\sqrt{2}}", "\\bigl(", "[b]_{0}", "+",
                              "[b]_{D-1}", "\\bigr)"], {0: C_CORAL, 2: C_GRAY, 4: C_CORAL, 6: C_BLUE})
        self.show_card(emb, 1.5)
        self.cap("A lower vector splits equally between the first and last slots.", 0.5)
        self.orbit(0.08)
        p0 = tw["seed"].get_center()
        s1 = Dot3D(p0, radius=0.14, color=C_CORAL, resolution=(6, 6))
        s2 = s1.copy()
        self.play(s1.animate.move_to(tw["p1"][0]).set_opacity(AMP),
                  s2.animate.move_to(tw["p1"][-1]).set_opacity(AMP), run_time=1.6)
        s3, s4 = s1.copy(), s2.copy()
        self.play(s3.animate.move_to(o + V3(-2.6, 1, z2)).set_opacity(AMP * AMP),
                  s4.animate.move_to(o + V3(2.6, 1, z2)).set_opacity(AMP * AMP), run_time=1.6)
        self.wait(0.8)
        self.cap("Amplitude one over root two in each, so length is kept.", 2.5,
                 side=[Indicate(emb.formula[2], color=C_TEXT, scale_factor=1.15)], side_time=0.9)
        self.show_card(self.make_card(
            ["\\tau_{2} \\le \\tfrac{1}{2}\\tau_{1}", ",\\quad", "\\nu \\ge d\\,\\tau^{-d}", ",\\quad",
             "D = \\nu(d-1) + 2d + 1"], {0: C_GOLD, 2: C_GOLD, 4: C_OLIVE},
            f"tau_2 at most {TAU2_BOUND}, so nu at least {NU2:,}"), 1.5)
        c1 = o + V3(0, 1, LEVEL_H)
        self.cap(f"The paper's recipe: level two needs at least {D2:,} copies. Schematic.", 3.5, side=[
            tw["endL"].animate.shift(LEFT * 2.9), tw["inL"].animate.shift(LEFT * 2.9), s3.animate.shift(LEFT * 2.9),
            tw["endR"].animate.shift(RIGHT * 2.9), tw["inR"].animate.shift(RIGHT * 2.9),
            s4.animate.shift(RIGHT * 2.9),
            Transform(tw["dash"], DashedLine(o + V3(-4.1, 1, z2), o + V3(4.1, 1, z2), color=C_GRAY,
                                             stroke_width=2, stroke_opacity=0.5)),
            Transform(tw["sL"], Line(c1, o + V3(-5.5, 1, z2)).set_stroke(C_OLIVE, 1.5)),
            Transform(tw["sR"], Line(c1, o + V3(5.5, 1, z2)).set_stroke(C_OLIVE, 1.5))], side_time=1.6)
        tiles, r0, r1, _ = slot_row(st("S9", 0, 1.0), n=slot_count(1, 1))
        pt = Dot(st("S9", 0, -0.4), radius=0.12, color=C_OLIVE)
        self.ret2d(S, 2.2, out=self.world_mobs(), added=[FadeIn(tiles), FadeIn(r0), FadeIn(r1), FadeIn(pt)])
        fv = self.ff(["V_{-}\\,v = \\sqrt{2}\\,v_{0}", ",\\qquad", "V_{+}\\,v = \\sqrt{2}\\,v_{D-1}"],
                     {0: C_CORAL, 2: C_BLUE}, st("S9", 0, -2.3))
        self.play(Write(fv), run_time=1.2)
        self.wait(0.3)
        self.cap("Two ways back down: read the first slot, or read the last.", 3.0)
        self.tour(fv, [
            (0, 2.4, 1.4, 1.8, C_CORAL, "V minus reads the first slot, rescaled by root two.",
             lambda: [FadeOut(Dot(tiles[0].get_center(), radius=0.12, color=C_CORAL),
                              target_position=pt.get_center())]),
            (2, 2.4, 1.5, 1.8, C_BLUE, "V plus reads the last slot. Not a sum, not a difference.",
             lambda: [FadeOut(Dot(tiles[-1].get_center(), radius=0.12, color=C_BLUE),
                              target_position=pt.get_center())])])
        self.pull(fv, S)
        en = self.ff(["\\tfrac{1}{2}", "\\bigl(", "\\lVert V_{-}v \\rVert^{2}", "+", "\\lVert V_{+}v \\rVert^{2}",
                      "\\bigr)", "\\le", "\\lVert v \\rVert^{2}"],
                     {0: C_GRAY, 2: C_CORAL, 4: C_BLUE}, st("S9", 0, -2.3))
        xl = S[0] - 2.0
        up = Rectangle(width=4, height=0.18, stroke_width=0, fill_color=C_TEXT, fill_opacity=1)
        up.move_to(V3(xl + 2, S[1] - 0.6))
        et = ValueTracker(0.0)

        def low():
            t = et.get_value()
            w0 = 1 + 0.6 * math.sin(t)
            w1 = 1.2 + 0.8 * math.cos(1.7 * t)
            w2 = 0.8 + 0.5 * math.sin(2.3 * t + 1)
            tot = w0 + w1 + w2
            a, b = 4 * w0 / tot, 4 * w2 / tot
            ra = Rectangle(width=a, height=0.18, stroke_width=0, fill_color=C_CORAL, fill_opacity=1)
            rb = Rectangle(width=b, height=0.18, stroke_width=0, fill_color=C_BLUE, fill_opacity=1)
            ra.move_to(V3(xl + a / 2, S[1] - 0.95))
            rb.move_to(V3(xl + a + b / 2, S[1] - 0.95))
            return VGroup(ra, rb)
        lo = always_redraw(low)
        self.play(FadeTransform(fv, en), FadeOut(pt), FadeIn(up), run_time=1.3)
        self.add(lo)
        self.wait(0.2)
        self.play(*self.cap_anims("Averaged over the two branches, energy never grows."), run_time=0.5)
        self.play(et.animate.set_value(6.0), run_time=3.1, rate_func=linear)

    # ------------------------------------------------------------ ACT 10
    def act10(self):
        S = st("S10")
        self.headline("Every level has a cost. Budget them all in advance.", 66)
        self.fly(S, rt=2.5)
        D0 = st("S10", -4, -0.8)
        fh = self.ff(["\\tau_{m+1}", "\\le", "\\tfrac{1}{2}", "\\tau_{m}"],
                     {0: C_GOLD, 2: C_GRAY, 3: C_GOLD}, st("S10", 0, 2.5))
        dial = VGroup(Circle(radius=0.8, color=C_GOLD, stroke_width=3).move_to(D0))
        for k in range(8):
            a = k * TAU / 8
            d = V3(math.cos(a), math.sin(a))
            dial.add(Line(D0 + 0.68 * d, D0 + 0.8 * d, color=C_GOLD, stroke_width=2))
        mt = ValueTracker(0.0)

        def nd():
            a = -PI * tau_bound(mt.get_value()) + PI / 2
            return Line(D0, D0 + 0.62 * V3(math.cos(a), math.sin(a)), color=C_GOLD, stroke_width=5)
        needle = always_redraw(nd)
        self.play(Write(fh), FadeIn(dial), run_time=0.9)
        self.add(needle)
        self.play(mt.animate.set_value(1.0), run_time=0.3)
        self.play(mt.animate.set_value(2.0), run_time=0.3)
        self.cap("Each level's dial is at most half the one below.", 2.5)
        gm = self.ff(["\\gamma_{m+1}", "=", str(SPLIT_CONST), "\\,L_{m}", "\\,\\tau_{m+1}", "\\le", "2^{-m-3}",
                      "\\min_{k \\le m}\\mu_{k}"],
                     {0: C_OLIVE, 3: C_OLIVE, 4: C_GOLD, 6: C_GRAY, 7: C_GOLD}, st("S10", 0, 2.5))
        gr = gear(D0 + RIGHT * 1.38, 0.45)

        def sl():
            L = 3.0 * tau_bound(mt.get_value())
            return Rectangle(width=L, height=0.22, stroke_width=0, fill_color=C_OLIVE,
                             fill_opacity=1).move_to(D0 + RIGHT * (2.1 + L / 2))
        slc = always_redraw(sl)
        self.play(FadeTransform(fh, gm), FadeIn(gr), run_time=1.3)
        self.add(slc)
        self.wait(0.2)
        self.cap("Cost of a level: constant, times stiffness, times the dial.", 3.0)
        self.tour(gm, [
            (4, 2.5, 1.4, 1.8, C_GOLD, "The dial. Turn it down and the slice shrinks in lockstep.",
             lambda: [mt.animate.set_value(3.0), Rotate(gr, PI / 2)]),
            (7, 2.3, 1.4, 1.7, C_GOLD, "The weakest Reach strength found so far. Already fixed.")])
        self.pull(gm, S)
        cs = self.ff(["\\sum_{m > n}", "\\gamma_{m}", "\\le", "\\tfrac{1}{4}", "\\,\\mu_{n}"],
                     {1: C_OLIVE, 3: C_GRAY, 4: C_GOLD}, st("S10", 0, 2.5))
        needle.clear_updaters()
        slc.clear_updaters()
        B = st("S10", 0, -0.8)
        xl = B[0] - MU_LEN / 2
        bar = Rectangle(width=MU_LEN, height=0.22, stroke_color=C_GOLD, stroke_width=2, fill_color=C_GOLD,
                        fill_opacity=0.3).move_to(B)
        xb = xl + MU_LEN / 4
        br = VGroup(Line(V3(xb, B[1] - 0.35), V3(xb, B[1] + 0.35)),
                    Line(V3(xb - 0.12, B[1] + 0.35), V3(xb, B[1] + 0.35)),
                    Line(V3(xb - 0.12, B[1] - 0.35), V3(xb, B[1] - 0.35))).set_stroke(C_GRAY, 2.5)
        sls, x = [], xl
        for m in range(N_BASE + 1, N_BASE + 9):
            L = gamma_bound(m, N_BASE) * MU_LEN
            sls.append(Rectangle(width=L, height=0.22, stroke_color=C_BG, stroke_width=1, fill_color=C_OLIVE,
                                 fill_opacity=1).move_to(V3(x + L / 2, B[1])))
            x += L
        etc = VGroup(*[Dot(V3(x + 0.1 + 0.09 * k, B[1]), radius=0.02, color=C_GRAY) for k in range(3)])
        self.play(FadeTransform(gm, cs), FadeOut(dial, shift=LEFT), FadeOut(needle, shift=LEFT),
                  FadeOut(gr, shift=LEFT), FadeOut(slc, shift=LEFT), FadeIn(bar), FadeIn(br),
                  LaggedStart(*[GrowFromEdge(s, LEFT) for s in sls], lag_ratio=0.15), FadeIn(etc), run_time=1.5)
        self.cap("All the costs above a level, added forever, never exceed a quarter.", 3.5)
        self.tour(cs, [(3, 2.6, 1.8, 0.2, C_GRAY, None)])
        self.cap("The bracket is a fence, not a target. Slices are upper bounds.", 2.5)
        self.pull(cs, S)
        fd = self.ff([str(SPLIT_CONST), "\\,\\tau_{1}", "\\le", tfrac(FIRST_GAMMA), "\\;\\Longrightarrow\\;",
                      "\\tau_{1}", "\\le", tfrac(TAU1_BOUND)],
                     {1: C_GOLD, 3: C_GRAY, 5: C_GOLD, 7: C_GOLD}, st("S10", 0, 2.5))
        self.play(FadeTransform(cs, fd), run_time=1.3)
        self.wait(0.2)
        self.cap(f"The one dial this film can compute: at most one over {TAU1_BOUND.denominator}.", 3.0)
        self.cap("Later dials have no formula. Only upper bounds are known.", 2.5,
                 side=[FadeIn(self.glow(fd[7], C_GOLD))], side_time=0.8)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 11
    def act11(self):
        S = st("S11")
        self.headline("The corrections shrink so fast that a limit exists.", 66)
        self.fly(S, rt=2.5)
        fl = self.ff(["\\lVert", "T", "-", "\\hat{T}_{n}", "\\rVert", "\\le",
                      "\\textstyle\\sum_{m>n}\\tau_{m}", "\\le 2\\,\\tau_{n+1}"],
                     {1: C_OLIVE, 3: C_OLIVE, 6: C_GOLD, 7: C_GOLD}, st("S11", 0, 2.5))
        y = S[1] - 0.9
        x0 = S[0] - 3.5
        lens = [tau_bound(m) * BAR_SCALE for m in range(1, 7)]
        cum = [0.0] + [float(v) for v in np.cumsum(lens)]
        bars = [Rectangle(width=L, height=0.2, stroke_color=C_BG, stroke_width=1, fill_color=C_GOLD,
                          fill_opacity=0.95 if k % 2 == 0 else 0.6).move_to(V3(x0 + cum[k] + L / 2, y))
                for k, L in enumerate(lens)]
        total = BAR_SCALE * sum(tau_bound(m) for m in range(1, 60))
        etc = VGroup(*[Dot(V3(x0 + cum[-1] + 0.04 + 0.03 * k, y), radius=0.012, color=C_GRAY) for k in range(3)])
        tick = Line(V3(x0 + total, y - 0.5), V3(x0 + total, y + 0.7), color=C_OLIVE, stroke_width=2,
                    stroke_opacity=0.6)
        sv = ValueTracker(0.0)

        def mx():
            v = sv.get_value()
            k = min(int(v), 5)
            return x0 + cum[k] + (v - k) * lens[k]
        mk = Triangle(color=C_OLIVE, fill_color=C_OLIVE, fill_opacity=1).scale(0.18).rotate(PI)
        mk.move_to(V3(x0, y + 0.4))
        mk.add_updater(lambda m: m.move_to(V3(mx(), y + 0.4)))
        self.play(Write(fl), LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.15),
                  FadeIn(etc), FadeIn(tick), FadeIn(mk), run_time=1.5)
        self.play(*self.cap_anims("Each level changes the operator less; the changes add to a finite gap."),
                  run_time=0.5)
        self.play(sv.animate.set_value(6.0), run_time=2.5, rate_func=linear)
        mk.clear_updaters()
        self.tour(fl, [
            (1, 2.6, 1.3, 1.8, C_OLIVE, "The final operator: the limit of all the levels."),
            (7, 2.6, 1.4, 1.8, C_GOLD, "The gap above level n is at most twice the next dial.")])
        self.pull(fl, S)
        fc = self.ff(["\\lVert", "T", "\\rVert", "\\le", "1"], {1: C_OLIVE}, st("S11", 0, 2.5))
        self.play(TransformMatchingTex(fl, fc), run_time=1.3)
        self.wait(0.2)
        self.cap("The limit never stretches a vector. The film claims nothing more.", 3.0)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 12
    def act12(self):
        S = st("S12")
        C = st("S12", 0, 6, 1.3)
        self.headline("Suppose the limit operator did keep a room.", 70)
        tilt = math.radians(SLAB_TILT_DEG)
        n, e1, e2 = frame_from(tilt, SLAB_ALPHA)
        slab = Prism(dimensions=[6, 4, 0.15], fill_color=C_OLIVE, fill_opacity=0.3, stroke_width=0.5)
        slab.set_stroke(C_OLIVE, width=0.8, opacity=0.7)
        slab.rotate(tilt, axis=UP).rotate(SLAB_ALPHA, axis=OUT).move_to(C)
        xi = Arrow3D(start=C, end=C + 1.6 * e1, color=C_CORAL, resolution=8)
        ze = Arrow3D(start=C, end=C + 1.6 * n, color=C_BLUE, resolution=8)
        ra = VMobject(stroke_color=C_TEXT, stroke_width=2).set_points_as_corners(
            [C + 0.3 * e1, C + 0.3 * e1 + 0.3 * n, C + 0.3 * n])
        self.fly(C, 62, -55, 0.9, 3.0,
                 arriving=[FadeIn(slab), GrowFromPoint(xi, C), GrowFromPoint(ze, C), FadeIn(ra)])
        self.amb_on(AMBIENT_RATE)
        self.show_card(self.make_card(
            ["\\xi", "\\in", "M", ",\\qquad", "\\zeta", "\\perp", "M", ",\\qquad",
             "\\lVert\\xi\\rVert = \\lVert\\zeta\\rVert = 1"],
            {0: C_CORAL, 2: C_OLIVE, 4: C_BLUE, 6: C_OLIVE}), 1.5)
        self.cap("A coral arrow inside the room, a blue arrow perpendicular to it.", 3.0)
        self.cap("Only a closed room guarantees the blue arrow. The slab is a schematic.", 0.5)
        self.cam(phi=62, theta=-6, rt=3.5, rate_func=linear)
        self.show_card(self.make_card(
            ["T(M) \\subseteq M", "\\;\\Longrightarrow\\;", "q(T)\\,\\xi", "\\in", "M"],
            {0: C_OLIVE, 2: C_GOLD, 4: C_OLIVE}), 1.5)
        self.cap("If T cannot leave the room, neither can any polynomial in T.", 0.5)
        self.orbit(0.09)
        dirs = [math.cos(a) * e1 + math.sin(a) * e2 for a in np.linspace(-50, 50, 5) * DEGREES]
        fan = [Arrow3D(start=C, end=C + L * d, color=C_GOLD, resolution=8)
               for d, L in zip(dirs, np.linspace(0.9, 1.3, 5))]
        mean = dirs[0] + dirs[2] + dirs[3]
        mean = mean / np.linalg.norm(mean)
        mix = Arrow3D(start=C, end=C + 1.5 * mean, color=C_GOLD, thickness=0.04, resolution=8)
        self.play(LaggedStart(*[GrowFromPoint(a, C) for a in fan], lag_ratio=0.4), run_time=2.4)
        self.play(GrowFromPoint(mix, C), run_time=0.8)
        self.wait(0.8)
        self.ret2d(S, 2.8, out=self.world_mobs(), wait=0.2)
        g, m, z = self.planted(["\\forall q:", "\\bigl\\langle", "q(T)", "\\xi", ",", "\\zeta",
                                "\\bigr\\rangle", "="], {2: C_GOLD, 3: C_CORAL, 5: C_BLUE}, S)
        self.wall_group, self.wall_m, self.wall_zero = g, m, z
        self.wall_parts = list(m) + [z]
        self.counter = counter_box(z)
        self.play(Write(m), run_time=0.7)
        self.play(DrawBorderThenFill(z), run_time=1.2)
        self.cap("So no polynomial ever moves coral toward blue. The overlap is zero.", 3.0)
        wp = self.wall_parts
        self.tour(wp, [
            (2, 2.6, 1.3, 1.6, C_GOLD, "Any polynomial in T, the only tool allowed."),
            (3, 2.8, 1.2, 1.5, C_CORAL, "The arrow inside the room."),
            (5, 2.8, 1.3, 1.6, C_BLUE, "The arrow perpendicular to the room.")])
        self.pull(wp, S)
        self.tour(wp, [(8, ZERO_ZOOM, 2.3, 0.2, C_TEXT, None)])
        self.cap("Exactly zero: nothing ever crosses the wall. You have seen this zero.", 3.0)
        self.wait(1.2)
        self.pull(wp, S, rt=2.0)

    # ------------------------------------------------------------ ACT 13
    def act13(self):
        O = st("S13")
        self.headline("Descend the tower along every path at once.", 70)
        edges, leaves, lb = build_tree(O, True)
        self.fly(st("S13", 0, 0, 2.0), 60, -70, 0.85, 3.0,
                 arriving=[LaggedStart(*[Create(e) for e in edges], lag_ratio=0.08), FadeIn(leaves)])
        self.amb_on(AMBIENT_RATE)
        self.show_card(self.make_card(
            ["s \\in \\{\\pm\\}^{N-n}", ",\\quad", "V^{s}", "=", "V_{n+1}^{s_{n+1}} \\cdots V_{N}^{s_{N}}",
             "\\colon K_{N} \\to K_{n}"], {0: C_GRAY, 5: C_OLIVE}), 1.5)
        self.cap("At each level choose a branch: first slot or last slot. Schematic tree.", 3.0)
        self.cap(f"Coral branches read the first slot, blue branches the last: {2 ** TREE_DEPTH} paths.", 0.5)
        self.orbit(0.09)
        moves, pairs = [], []
        for b in lb:
            pts = [tree_pos(O, b[:k]) for k in range(TREE_DEPTH + 1)]
            path = VMobject().set_points_as_corners(pts)
            dc = Dot(pts[0], radius=0.08, color=C_CORAL)
            db = Dot(pts[0], radius=0.08, color=C_BLUE)
            moves += [MoveAlongPath(dc, path.copy().shift(LEFT * 0.1)),
                      MoveAlongPath(db, path.copy().shift(RIGHT * 0.1))]
            pairs.append((dc, db))
        self.play(*moves, run_time=3.2)
        self.wait(0.8)
        self.show_card(self.make_card(
            ["\\mathbb{E}_{s}", "\\lVert V^{s}v - a \\rVert^{2}", "\\le", tfrac(Fraction(1, 8) ** 2),
             "\\;\\Longrightarrow\\;",
             "\\Pr_{s}\\bigl[\\,\\lVert V^{s}v - a \\rVert \\ge %s\\,\\bigr] \\le %s"
             % (tfrac(Fraction(1, 4)), tfrac(CHEB_BAD))],
            {1: C_CORAL, 3: C_GRAY, 5: C_GRAY}, f"good paths: at least {INCOME}"), 1.5)
        self.cap("A fixed small total of drift cannot overload most paths.", 3.0)
        self.cap("At least half the paths are good. A guaranteed bound, not a count.", 3.0,
                 side=[LaggedStart(*[leaves[i].animate.set_fill(C_GOLD, opacity=1).set_stroke(C_GOLD)
                                     for i in GOOD], lag_ratio=0.2)], side_time=1.2)
        inc = self.make_card(
            ["\\mathbb{E}_{s}", "\\operatorname{Re}", "\\bigl\\langle", "A_{s}", "V^{s}v", ",", "V^{s}w",
             "\\bigr\\rangle", "\\ge", tfrac(INCOME), "\\mu"],
            {3: C_GOLD, 4: C_CORAL, 6: C_BLUE, 9: C_GOLD, 10: C_GOLD})
        self.show_card(inc, 1.5)
        arcs = []
        for i in GOOD:
            p = tree_pos(O, lb[i])
            arcs.append(ArcBetweenPoints(p + LEFT * 0.1, p + RIGHT * 0.1, angle=-PI * 0.9, color=C_GOLD,
                                         stroke_width=4))
        F0 = st("S13", 0, -2.6)
        outl = Rectangle(width=MU_LEN, height=0.22, stroke_color=C_GOLD, stroke_width=1.5,
                         stroke_opacity=0.4).move_to(F0)
        gseg = Rectangle(width=float(INCOME) * MU_LEN, height=0.22, stroke_width=0, fill_color=C_GOLD,
                         fill_opacity=1).move_to(F0 + LEFT * (1 - float(INCOME)) * MU_LEN / 2)
        self.cap("On each good path, Reach earns mu. Average income: at least half mu.", 3.0,
                 side=[Create(a) for a in arcs] + [FadeIn(outl), GrowFromEdge(gseg, LEFT)], side_time=1.4)
        rng = random.Random(5)
        morph = []
        for a, i in zip(arcs, GOOD):
            p = tree_pos(O, lb[i])
            morph.append(Transform(a, ArcBetweenPoints(p + LEFT * 0.1, p + RIGHT * 0.1,
                                                       angle=-PI * rng.uniform(0.3, 1.5), color=C_GOLD,
                                                       stroke_width=4)))
        self.cap("The catch: every path used its own separate tool.", 3.0,
                 side=morph + [Indicate(inc.formula[3], color=C_GOLD, scale_factor=1.3)], side_time=1.2)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 14
    def act14(self):
        O = st("S14")
        S = st("S14")
        self.headline("Climb back up, gluing the tools into one.", 70)
        edges, leaves, lb = build_tree(O, False)
        for i in GOOD:
            leaves[i].set_fill(C_GOLD, opacity=1).set_stroke(C_GOLD)
        strands = {}
        for i in GOOD:
            p = tree_pos(O, lb[i])
            strands[lb[i]] = Line(p, p + OUT * 0.6, color=C_GOLD, stroke_width=5)
        G0 = st("S14", 4.5, 0, 0)
        gh = MU_LEN / 4
        gout = Rectangle(width=0.3, height=gh, stroke_color=C_GRAY, stroke_width=1.5)
        gout.rotate(PI / 2, axis=RIGHT).move_to(G0 + OUT * gh / 2)
        fence = Line(G0 + V3(-0.3, 0, gh), G0 + V3(0.3, 0, gh), color=C_GRAY, stroke_width=3)
        self.fly(st("S14", 0, 0, 2.0), 58, -110, 0.85, 3.0,
                 arriving=[FadeIn(edges), FadeIn(leaves), FadeIn(gout), FadeIn(fence)]
                 + [Create(s) for s in strands.values()])
        self.amb_on(AMBIENT_RATE)
        self.show_card(self.make_card(["C", "=", "\\mathbb{E}_{s}", "(V^{s})^{*}", "A_{s}", "V^{s}"],
                                      {0: C_GOLD, 4: C_GOLD}), 1.5)
        self.cap("The target: all the per-path tools, averaged into one operator.", 3.0)
        self.show_card(self.make_card(
            ["\\lVert", "A", "-", "C", "\\rVert", "\\le", "\\rho_{N}", "=",
             "\\textstyle\\sum_{n<m\\le N}\\gamma_{m}"],
            {1: C_GOLD, 3: C_GOLD, 6: C_OLIVE, 8: C_OLIVE}), 1.5)
        self.cap("Split glues each level for one olive slice. One per level, not per path.", 0.5)
        self.orbit(0.09)
        gz = 0.0
        rho = 0.0
        for lvl, m in zip(range(TREE_DEPTH, 0, -1), range(N_TOP, N_BASE, -1)):
            anims, new, dead = [], {}, []
            for b, s in strands.items():
                pb = b[:-1]
                anims.append(s.animate.move_to(tree_pos(O, pb) + OUT * 0.3))
                if pb in new:
                    dead.append(s)
                else:
                    new[pb] = s
            zl = (TREE_DEPTH - lvl + 1) * TREE_LEVEL_H
            flash = Line(O + V3(-5.6, 0, zl), O + V3(5.6, 0, zl), color=C_OLIVE, stroke_width=8)
            L = gamma_bound(m, N_BASE) * MU_LEN
            rho += gamma_bound(m, N_BASE)
            sl = box(G0 + V3(0, 0, gz), 0.26, 0.1, L, C_OLIVE, 1.0)
            gz += L
            self.play(*anims, ShowPassingFlash(flash, time_width=0.6), FadeIn(sl, shift=IN * 0.4), run_time=1.3)
            if dead:
                self.remove(*dead)
            strands = new
            self.wait(0.2)
        assert gz < gh
        one = Line(st("S14", -3, 1.2), st("S14", 3, 1.2), color=C_GOLD, stroke_width=6)
        flat = Rectangle(width=rho * MU_LEN, height=0.22, stroke_width=0, fill_color=C_OLIVE,
                         fill_opacity=1).move_to(st("S14", 4.2, 1.2))
        self.ret2d(S, 2.2, out=self.world_mobs(), added=[FadeIn(one), FadeIn(flat)])
        f = self.ff(["A", "=", "p_{A}(T_{N})\\,T_{N}^{2}", "=", "q(T_{N})"],
                    {0: C_GOLD, 2: C_GOLD, 4: C_GOLD}, st("S14", 0, -1.6))
        self.play(Write(f), run_time=1.2)
        self.wait(0.3)
        self.cap("One gold strand: a single polynomial in the level-N operator.", 3.0)
        self.tour(f, [(2, 2.6, 1.8, 0.2, C_GOLD, None)])
        self.cap("Not yet a polynomial in T itself. One more toll is due.", 2.5)
        self.pull(f, S)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 15
    def act15(self):
        S = st("S15")
        self.headline("Two last tolls: the limit, and the tail.", 72, 0.7, 2.8)
        self.fly(S, rt=2.5)
        B = st("S15", 0, -0.8)
        inc = float(INCOME) * MU_LEN
        xr = B[0] + inc / 2
        bar = Rectangle(width=inc, height=0.24, stroke_width=0, fill_color=C_GOLD, fill_opacity=1).move_to(B)
        sls, x = [], xr
        for m in range(N_BASE + 1, N_TOP + 1):
            L = gamma_bound(m, N_BASE) * MU_LEN
            sls.append(Rectangle(width=L, height=0.24, stroke_color=C_BG, stroke_width=1, fill_color=C_OLIVE,
                                 fill_opacity=1).move_to(V3(x - L / 2, B[1])))
            x -= L
        Ln = gamma_bound(N_TOP + 1, N_BASE) * MU_LEN
        new = Rectangle(width=Ln, height=0.24, stroke_color=C_BG, stroke_width=1, fill_color=C_OLIVE,
                        fill_opacity=1).move_to(V3(x - Ln / 2, B[1]))
        fl = self.ff(["\\lVert", "q(T)", "-", "\\hat{A}", "\\rVert", "\\le", str(2 * 2), "\\,L_{N}",
                      "\\,\\tau_{N+1}", "\\le", "\\gamma_{N+1}"],
                     {1: C_GOLD, 3: C_GOLD, 7: C_OLIVE, 8: C_GOLD, 10: C_OLIVE}, st("S15", 0, 2.5))
        self.play(FadeIn(bar), *[FadeIn(s) for s in sls], run_time=0.5)
        self.play(Write(fl), FadeIn(new, shift=LEFT * 0.8), run_time=1.0)
        self.cap("Feeding the polynomial the true operator costs one more olive slice.", 3.0)
        xb = xr - MU_LEN / 4
        br = VGroup(Line(V3(xb, B[1] - 0.4), V3(xb, B[1] + 0.4)),
                    Line(V3(xb, B[1] + 0.4), V3(xb + 0.12, B[1] + 0.4)),
                    Line(V3(xb, B[1] - 0.4), V3(xb + 0.12, B[1] - 0.4))).set_stroke(C_GRAY, 2.5)
        g10 = self.glow(fl[10], C_OLIVE)
        self.cap("Already inside the budget set aside in advance.", 2.5,
                 side=[FadeIn(g10), FadeIn(br)], side_time=0.9)
        ft = self.ff(["\\delta_{N}", "=", "\\lVert \\xi - P_{N}\\xi \\rVert", "+",
                      "\\lVert \\zeta - P_{N}\\zeta \\rVert", "\\;\\longrightarrow\\;", "0"],
                     {0: C_GRAY, 2: C_CORAL, 4: C_BLUE, 6: C_GRAY}, st("S15", 0, 2.5))
        N15 = ValueTracker(2.0)

        def sliver():
            L = tail_schematic(N15.get_value()) * MU_LEN
            return Rectangle(width=L, height=0.14, stroke_width=0, fill_color=C_GRAY,
                             fill_opacity=0.95).move_to(V3(xb - L / 2, B[1] - 0.26))
        sv = sliver()
        rng = random.Random(9)
        mist = VGroup(*[Dot(B + V3(rng.uniform(-1.8, 1.8), rng.uniform(0.35, 1.2)), radius=0.035, color=C_GRAY)
                        for _ in range(40)])
        mist.set_opacity(min(1.0, 2.5 * tail_schematic(2)))
        self.play(FadeTransform(fl, ft), FadeOut(g10), FadeIn(sv), FadeIn(mist), run_time=1.3)
        sv.add_updater(lambda m: m.become(sliver()))
        mist.add_updater(lambda m: m.set_opacity(min(1.0, 2.5 * tail_schematic(N15.get_value()))))
        self.wait(0.2)
        self.cap("The tail: what level N cannot see of the two arrows. Schematic rate.", 3.0)
        self.tour(ft, [(0, 2.6, 1.8, 0.2, C_GRAY, None)])
        self.cap("Never claimed to be zero. It only thins as N grows.", 2.5,
                 side=[N15.animate.set_value(4.0)], side_time=1.5)
        self.pull(ft, S)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 16
    def build_budget(self):
        c, cw, ch = self.counter
        cx, cy = c[0], c[1]
        H = 0.62 * ch
        MU_IN = H / float(INCOME)
        top = cy + H / 2
        bx = cx - cw / 2 + 0.3
        bw = 0.12

        def seg(y_top, length, color, op=1.0):
            r = Rectangle(width=bw, height=max(length, 1e-3), stroke_width=0, fill_color=color, fill_opacity=op)
            r.move_to(V3(bx, y_top - length / 2))
            return r
        outline = Rectangle(width=bw + 0.03, height=H, stroke_color=C_TEXT, stroke_width=1,
                            stroke_opacity=0.35).move_to(V3(bx, cy))
        gold = seg(top, H, C_GOLD)
        slices, y = [], top
        for m in range(N_BASE + 1, N_TOP + 1):
            L = gamma_bound(m, N_BASE) * MU_IN
            slices.append(seg(y, L, C_OLIVE))
            y -= L
        last = seg(y, gamma_bound(N_TOP + 1, N_BASE) * MU_IN, C_OLIVE)
        y_olive = y - gamma_bound(N_TOP + 1, N_BASE) * MU_IN
        yb = top - MU_IN / 4
        assert y_olive > yb
        bracket = VGroup(Line(V3(bx - 0.13, yb), V3(bx + 0.13, yb)),
                         Line(V3(bx - 0.13, yb), V3(bx - 0.13, yb + 0.06))).set_stroke(C_GRAY, 2)
        m = MathTex("\\tfrac{1}{2}\\mu", "-", "\\rho_{N}", "-", "\\gamma_{N+1}", "-", "\\delta_{N}", "\\ge",
                    "\\tfrac{1}{4}\\mu", "-", "\\delta_{N}", ">", "0", color=C_TEXT)
        for i, col in {0: C_GOLD, 2: C_OLIVE, 4: C_OLIVE, 6: C_GRAY, 8: C_GOLD, 10: C_GRAY}.items():
            m[i].set_color(col)
        ridx = [[0], [1, 2], [3, 4], [5, 6], [7, 8, 9, 10], [11, 12]]
        rows = [VGroup(*[m[i] for i in idx]) for idx in ridx]
        for r in rows:
            r.arrange(RIGHT, buff=0.1)
        x_left = bx + 0.24
        target = (cx + 0.6 * cw / 2) - x_left
        fac = target / max(r.width for r in rows)
        m.scale(fac)
        ys = []
        for k, r in enumerate(rows):
            r.arrange(RIGHT, buff=0.1 * fac)
            yk = top - (k + 0.5) * H / 6
            r.move_to(V3(x_left, yk), aligned_edge=LEFT)
            ys.append(yk)
        seg_y = {1: (top + y) / 2, 2: (y + y_olive) / 2, 3: yb - 0.04}
        leaders = VGroup(*[Line(V3(bx + bw / 2 + 0.01, seg_y[k]), V3(x_left - 0.03, ys[k])) for k in (1, 2, 3)])
        leaders.set_stroke(C_GRAY, 0.8, opacity=0.6)
        return dict(m=m, rows=rows, ridx=ridx, ys=ys, outline=outline, gold=gold, slices=slices, last=last,
                    bracket=bracket, leaders=leaders, seg=seg, yb=yb, MU_IN=MU_IN, cx=cx, cy=cy,
                    foot=top - H, bx=bx, bw=bw)

    def act16(self):
        S = st("S12")
        wp = self.wall_parts
        self.headline("Now go inside the zero.", 80)
        self.fly(S, 0, -90, 1.0, 3.5,
                 arriving=[FadeIn(self.wall_group, rate_func=squish_rate_func(smooth, 0.7, 1))])
        self.wait(1.5)
        self.cap("The room demands this overlap be exactly zero, for every polynomial.", 3.0)
        self.wait(1.5)
        # THE BIG ZOOM
        c, cw, ch = self.counter
        zglow = self.glow(wp[8], C_TEXT)
        outs = self.cap_clear_anims()
        for a in outs:
            a.rate_func = squish_rate_func(smooth, 0, 0.12)
        self.cam(c, 0, -90, BIG_ZOOM, 9.0,
                 added=outs + [p.animate.set_opacity(0.2) for p in wp[:8]] + [FadeIn(zglow)])
        self.wait(3.0)
        self.wait(1.6)
        bd = self.build_budget()
        m, rows, ys = bd["m"], bd["rows"], bd["ys"]
        self.play(Create(bd["outline"]), run_time=0.6)
        self.play(LaggedStart(*[Write(r) for r in rows], lag_ratio=0.4), FadeIn(bd["leaders"]), run_time=2.4)
        self.cap("Inside the zero: the proof's whole budget, in units of mu.", 3.5)
        N_in = ValueTracker(2.0)

        def sliver():
            return bd["seg"](bd["yb"], tail_schematic(N_in.get_value()) * bd["MU_IN"], C_GRAY, 0.95)
        sv = sliver()
        y_rem_top = bd["yb"] - tail_schematic(8) * bd["MU_IN"]
        rem = Rectangle(width=bd["bw"] + 0.05, height=y_rem_top - bd["foot"], stroke_color=C_GOLD, stroke_width=5,
                        stroke_opacity=0.45, fill_color=C_GOLD, fill_opacity=1)
        rem.move_to(V3(bd["bx"], (y_rem_top + bd["foot"]) / 2))
        ign = VGroup(self.glow(m[11], C_GOLD, ((6, 0.4), (12, 0.25), (20, 0.12))),
                     self.glow(m[12], C_GOLD, ((6, 0.4), (12, 0.25), (20, 0.12))))
        stops = [
            (0, 0, C_GOLD, "Income: Reach on at least half the paths."),
            (2, 1, C_OLIVE, "Expense: gluing the paths back into one."),
            (4, 2, C_OLIVE, "Expense: the last slice, for passing to the limit."),
            (6, 3, C_GRAY, "Expense: the tail. Watch it shrink as N grows."),
            (8, 4, C_GOLD, "What is left for certain: a quarter of mu, less the tail."),
            (11, 5, C_GOLD, "Strictly positive, once N is large."),
        ]
        for k, (pi, row, color, text) in enumerate(stops):
            anims = self.cap_anims(text)
            for j in range(13):
                anims.append(m[j].animate.set_opacity(1.0 if j in bd["ridx"][row] else 0.35))
            if self.glows is not None:
                anims.append(FadeOut(self.glows))
            g = self.glow(m[pi], color, ((5, 0.3), (10, 0.15)))
            anims.append(FadeIn(g))
            dy = max(-0.7, min(0.7, ys[row] - bd["cy"]))
            self.cam(V3(bd["cx"], bd["cy"] + dy), 0, -90, BIG_ZOOM, 1.5, added=anims)
            self.glows = g
            if k == 0:
                self.play(GrowFromEdge(bd["gold"], UP), run_time=1.5)
                self.wait(2.5)
            elif k == 1:
                self.play(LaggedStart(*[GrowFromEdge(s, UP) for s in bd["slices"]], lag_ratio=0.4), run_time=1.8)
                self.wait(2.2)
            elif k == 2:
                self.play(GrowFromEdge(bd["last"], UP), Create(bd["bracket"]), run_time=1.5)
                self.wait(2.5)
            elif k == 3:
                self.play(FadeIn(sv), run_time=0.6)
                sv.add_updater(lambda mob: mob.become(sliver()))
                self.play(N_in.animate.set_value(8.0), run_time=3.0)
                sv.clear_updaters()
                self.wait(0.4)
            elif k == 4:
                self.play(FadeIn(rem), run_time=0.8)
                self.play(Indicate(rem, color=C_TEXT, scale_factor=1.15), run_time=1.0)
                self.wait(2.2)
            else:
                assert tail_schematic(N_in.get_value()) < 0.25
                self.play(FadeIn(ign), run_time=1.2)
                self.wait(2.8)
        an = self.cap_anims("This gap never closes. The zero is beaten, not met.")
        an += [m[j].animate.set_opacity(1.0) for j in range(13)] + [FadeOut(self.glows)]
        self.glows = None
        self.cam(c, 0, -90, BIG_ZOOM, 2.0, added=an)
        self.wait(1.5)
        self.wait(1.6)
        self.cam(S, 0, -90, 1.0, 7.0,
                 added=[p.animate.set_opacity(1.0) for p in wp[:8]] + [FadeOut(zglow)] + self.cap_clear_anims())
        self.wait(1.0)
        a = wp[7].get_left() + LEFT * 0.15
        b = wp[8].get_right() + RIGHT * 0.2
        ymid = wp[8].get_center()[1]
        dy = math.tan(12 * DEGREES) * (b[0] - a[0]) / 2
        strike = Line(V3(a[0], ymid - dy), V3(b[0], ymid + dy), color=C_TEXT, stroke_width=6)
        self.play(Create(strike), wp[7].animate.set_opacity(0.45), wp[8].animate.set_opacity(0.45), run_time=1.2)
        self.wait(0.8)
        self.cap("The room demanded zero. The zero cannot hold.", 3.0)
        ct = MathTex("\\operatorname{Re}", "\\bigl\\langle", "q(T)", "\\xi", ",", "\\zeta", "\\bigr\\rangle",
                     "\\ge", "\\tfrac{1}{4}\\mu", "-", "\\delta_{N}", ">", "0", color=C_TEXT)
        for i, col in {2: C_GOLD, 3: C_CORAL, 5: C_BLUE, 8: C_GOLD, 10: C_GRAY}.items():
            ct[i].set_color(col)
        ct.scale(wp[2].height / ct[2].height)
        ct.shift(wp[2].get_center() - ct[2].get_center())
        if ct.get_right()[0] > S[0] + 6.8:
            ct.scale((S[0] + 6.8 - ct[1].get_left()[0]) / (ct.get_right()[0] - ct[1].get_left()[0]),
                     about_point=ct[1].get_left())
        self.remove(self.wall_group)
        self.add(*wp)
        keep = wp[:7]
        others = [mm for mm in self.world_mobs() if not any(mm is k for k in keep)]
        for mm in others:
            mm.clear_updaters()
        self.play(*[ReplacementTransform(wp[i], ct[i]) for i in range(7)],
                  *[FadeOut(mm) for mm in others],
                  LaggedStart(*[Write(ct[j]) for j in range(7, 13)], lag_ratio=0.2), run_time=2.4)
        self.wait(0.6)
        self.cap("We built one polynomial with strictly positive overlap. Contradiction.", 4.0)
        self.tour(ct, [
            (2, 2.6, 1.5, 2.0, C_GOLD, "The one polynomial we built."),
            (8, 2.6, 1.5, 2.0, C_GOLD, "It moves xi toward zeta: a quarter of mu, minus the tail.")])
        self.pull(ct, S, rt=2.0)
        self.cap("So no such room exists.", 3.0)
        self.wait(1.6)

    # ------------------------------------------------------------ ACT 17
    def act17(self):
        S = st("S17")
        self.headline("Every finite level still has rooms. Only the limit has none.", 64, 0.8, 3.7)
        n_st = slot_count(1, 1)
        tile = 0.8
        stairs, tops, shelves = [], [], []
        for j in range(n_st):
            base = st("S17", (j - (n_st - 1) / 2) * 2.2, 0, 0)
            s, t = staircase(base, D1_STEPS, tile, DOWN)
            stairs.append(s)
            tops.append(t)
            grp = []
            for cnt in range(1, D1_STEPS + 1):
                k = D1_STEPS - cnt
                pad = 0.07 * cnt
                yc = (t[k][1] + t[-1][1]) / 2
                hh = t[k][2] + 0.1 + pad
                b = box(V3(base[0], yc, 0), tile + 2 * pad, cnt * tile + 2 * pad, hh, C_OLIVE, 0.18)
                b.set_stroke(C_OLIVE, width=1, opacity=0.8)
                grp.append(b)
            shelves.append(grp)
        allsh = [b for g in shelves for b in g]
        self.fly(st("S17", 0, 0, 1.0), 60, -60, 0.85, 3.0,
                 arriving=[LaggedStart(*[FadeIn(s) for s in stairs], lag_ratio=0.2)] + [FadeIn(b) for b in allsh])
        self.amb_on(AMBIENT_RATE)
        self.show_card(self.make_card(["T_{n}^{\\,d_{n}}", "=", "0", "\\quad \\text{for every finite } n"],
                                      {0: C_OLIVE, 2: C_GRAY, 3: C_GRAY}), 1.5)
        self.cap("Every finite level is still a staircase ending in zero, with shelves.", 3.0)
        target = shelves[n_st // 2][1]
        self.cam(target.get_center(), phi=60, dtheta=8, zoom=2.2, rt=1.8)
        self.wait(0.2)
        self.cap("An old shelf: a room of the level below.", 2.5)
        self.cam(st("S17", 0, 0, 1.0), phi=60, dtheta=6, zoom=0.85, rt=1.5)
        self.cap("The next coupling cracks every old shelf. Mechanism, not proof.", 0.5)
        self.orbit(0.09)
        threads = [Line(tops[j][-1], tops[j + 1][0], color=C_GOLD, stroke_width=2) for j in range(n_st - 1)]
        self.play(*[Create(t) for t in threads], run_time=1.0)
        rng = random.Random(4)
        shards = []
        for b in allsh:
            cc = b.get_center()
            for _ in range(6):
                tr = Triangle(color=C_OLIVE, fill_color=C_OLIVE, fill_opacity=0.5, stroke_width=1).scale(0.12)
                tr.rotate(rng.uniform(0, PI), axis=V3(rng.random(), rng.random(), rng.random() + 0.1))
                tr.move_to(cc + V3(rng.uniform(-0.3, 0.3), rng.uniform(-0.4, 0.4), rng.uniform(-0.3, 0.3)))
                shards.append(FadeOut(tr, shift=V3(rng.uniform(-0.8, 0.8), rng.uniform(-0.8, 0.8),
                                                   rng.uniform(0.2, 1.0))))
        self.play(*[FadeOut(b) for b in allsh], *shards, run_time=1.5)
        pts = [p + OUT * 0.11 for t in tops for p in t]
        tok = Dot3D(pts[0], radius=0.11, color=C_CORAL, resolution=(6, 6))
        self.add(tok)
        self.play(MoveAlongPath(tok, VMobject().set_points_as_corners(pts)), run_time=2.5, rate_func=linear)
        self.show_card(self.make_card(["d_{n+1}", "=", "d_{n}", "\\cdot", "D_{n+1}"],
                                      {0: C_OLIVE, 2: C_OLIVE, 4: C_OLIVE}), 1.5)
        news = []
        x_hi = tops[-1][0][0] + tile / 2
        for cnt in range(1, n_st + 1):
            x_lo = tops[n_st - cnt][0][0] - tile / 2
            pad = 0.08 * cnt
            b = box(V3((x_lo + x_hi) / 2, S[1], 0), (x_hi - x_lo) + 2 * pad, D1_STEPS * tile + 2 * pad,
                    tops[0][0][2] + 0.15 + pad, "#9aae80", 0.1)
            b.set_stroke("#9aae80", width=1, opacity=0.8)
            news.append(b)
        self.cap("One longer ladder replaces them: old length times the copies.", 3.0,
                 side=[LaggedStart(*[FadeIn(b) for b in news], lag_ratio=0.3)], side_time=1.4)
        self.cap(f"Level one has {D1_STEPS} steps. Level two: at least {D2_STEPS:,}.", 3.5)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 18
    def act18(self):
        self.headline("One operator, built from zero, keeps no room at all.", 66, 0.8, 3.7)
        tw = build_tower(st("S18"))
        C = st("S18", 0, 1, 2 * LEVEL_H + 2.2)
        sph = Sphere(center=C, radius=2.0, resolution=(12, 16))
        sph.set_fill(C_OLIVE, opacity=0.03)
        sph.set_stroke(C_OLIVE, width=0.6, opacity=0.35)
        rng = random.Random(21)
        slabs, frames = [], []
        for k in range(6):
            pol = rng.uniform(25, 85) * DEGREES
            az = k * TAU / 6 + rng.uniform(-0.3, 0.3)
            d = Circle(radius=1.9, stroke_color=C_OLIVE, stroke_width=1.5, stroke_opacity=0.6,
                       fill_color=C_OLIVE, fill_opacity=0.22)
            d.rotate(pol, axis=UP).rotate(az, axis=OUT).move_to(C)
            slabs.append(d)
            frames.append(frame_from(pol, az))
        tower = [tw[k] for k in ("seed", "s01", "l1", "rings", "sL", "sR", "endL", "endR", "inL", "inR", "dash")]
        self.fly(st("S18", 0, 0, 2.4), 65, -45, 0.8, 3.5,
                 arriving=[FadeIn(t) for t in tower] + [FadeIn(sph)]
                 + [LaggedStart(*[FadeIn(s) for s in slabs], lag_ratio=0.2)])
        self.amb_on(AMBIENT_RATE)
        th = self.make_card(
            ["\\exists\\,T \\in \\mathcal{B}(\\ell^{2})", ":\\quad", "T(M) \\subseteq M", "\\;\\Longrightarrow\\;",
             "M = \\{0\\}", "\\ \\text{or}\\ ", "M = \\ell^{2}"], {0: C_OLIVE, 2: C_OLIVE, 4: C_OLIVE, 6: C_OLIVE})
        if th.width > 0.9 * config.frame_width:
            th.scale_to_fit_width(0.9 * config.frame_width).to_edge(UP, buff=0.35)
        self.show_card(th, 2.0)
        self.cap("For every closed subspace M: if T keeps it, it is trivial.", 4.0)
        self.cap("Candidate rooms dissolve one by one. Schematic, not a proof by listing.", 0.5)
        self.orbit(0.10)
        prev = None
        for d, (n, e1, e2) in zip(slabs, frames):
            ar = Arrow3D(start=C, end=C + 1.5 * e1, color=C_GOLD, resolution=8)
            dust = VGroup()
            for _ in range(24):
                r, a = 1.8 * math.sqrt(rng.random()), rng.uniform(0, TAU)
                dust.add(Dot(C + r * (math.cos(a) * e1 + math.sin(a) * e2), radius=0.035, color=C_OLIVE))
            first = [GrowFromPoint(ar, C)] + ([FadeOut(prev)] if prev is not None else [])
            self.play(*first, run_time=0.4)
            self.play(Rotate(ar, angle=-35 * DEGREES, axis=e2, about_point=C), FadeOut(d),
                      FadeOut(dust, scale=1.5), run_time=0.65)
            prev = ar
        od = Dot3D(C, radius=0.1, color=C_TEXT, resolution=(6, 6))
        self.play(FadeOut(prev), sph.animate.set_stroke(opacity=0.7), FadeIn(od), run_time=1.2)
        self.cap("Only the origin and the whole space remain.", 3.5)
        self.cap("One such operator is enough. The answer to the problem is no.", 4.0)
        self.cap(f"The paper's recipe: level two alone needs at least {D2:,} copies.", 3.5)
        self.cam(tw["seed"].get_center(), phi=65, dtheta=12, zoom=2.5, rt=3.0)
        self.cap("All of it grew from one point and the zero machine.", 3.0)
        self.cam(st("S18", 0, 0, 2.4), phi=65, dtheta=10, zoom=0.8, rt=2.5)
        self.wait(0.6)

    # ------------------------------------------------------------ ACT 19
    def act19(self):
        S = st("S19")
        self.headline("A map of the argument, not the proof.", 72)
        self.fly(S, rt=3.0)
        f = self.ff(["\\texttt{theorem}", "\\;\\texttt{not\\_ISP}\\;:", "\\neg", "\\,\\texttt{ISP}"],
                    {0: C_GRAY, 2: C_CORAL, 3: C_OLIVE}, S, max_w=9.0)
        self.play(Write(f), run_time=1.6, rate_func=linear)
        self.wait(0.4)
        self.cap("The paper reports a machine-checked Lean proof.", 3.5)
        g = VGroup(self.glow(f[2], C_CORAL), self.glow(f[3], C_OLIVE))
        self.cam((f[2].get_center() + f[3].get_center()) / 2, 0, -90, 2.2, 2.2,
                 added=[f[0].animate.set_opacity(0.25), f[1].animate.set_opacity(0.25), FadeIn(g)])
        self.glows = g
        self.wait(0.3)
        self.cap("Not ISP: the invariant subspace problem, as usually posed, answered no.", 3.5)
        self.pull(f, S, rt=2.0)
        self.cap("Reported: Lean 4 with Mathlib, no sorry, two external kernel checkers.", 3.5)
        self.cap("A second theorem, onL2, states existence on the sequence space.", 3.0)
        self.cap("This film verified nothing. Its pictures are schematics.", 3.5)
        self.cap("Mu and L were never numbers here. The tail's rate was sketched.", 3.5)
        self.cap("The Lean proof differs in details: its limit, its tail, its slot count.", 3.5)
        self.play(FadeOut(f), *self.cap_clear_anims(), run_time=0.6)
        h = self.fix_in(self.make_headline("The answer is no.", 84))
        self.play(FadeIn(h), run_time=1.0)
        self.wait(1.9)
        self.play(FadeOut(h), run_time=1.0)
        self.wait(1.0)
