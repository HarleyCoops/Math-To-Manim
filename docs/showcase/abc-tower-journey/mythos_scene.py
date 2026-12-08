from manim import *
import math
import random
import re
import numpy as np
from fractions import Fraction
from decimal import Decimal, getcontext

C_BG = "#0c0c0b"
C_TEXT = "#faf9f5"
CORAL = "#d97757"
SKY = "#6a9bcc"
OLIVE = "#788c5d"
GOLDN = "#d4a27f"
GRAYN = "#b0aea5"
DECKC = "#141413"
config.background_color = C_BG

try:
    import manimpango
    _FONTS = set(manimpango.list_fonts())
except Exception:
    _FONTS = set()
MONO = next((f for f in ["Cascadia Mono", "DejaVu Sans Mono", "Consolas", "Courier New"] if f in _FONTS), None)
MONO_KW = {"font": MONO} if MONO else {}
SYMBOL_FONT = next((f for f in ["Cambria Math", "Segoe UI Symbol", "Lucida Sans Unicode"] if f in _FONTS), None)
SYMBOL_KW = {"font": SYMBOL_FONT} if SYMBOL_FONT else {}
MISSING = "ℕℝ∈∀"


def P(*a):
    return np.array(list(a) + [0.0] * (3 - len(a)), dtype=float)


S = {i + 1: P(x, y) for i, (x, y) in enumerate([
    (0, 0), (18, 0), (36, 0), (54, 0), (72, 0), (72, -18), (54, -18), (36, -18), (18, -18),
    (0, -18), (0, -36), (18, -36), (36, -36), (54, -36), (72, -36), (72, -54), (54, -54), (36, -54)])}


def factorise(n):
    out, p = {}, 2
    while p * p <= n:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def radical(n):
    return math.prod(factorise(n).keys())


def quality(a, b, c):
    assert a + b == c and math.gcd(a, b) == 1
    return math.log(c) / math.log(radical(a * b * c))


def eps(n):
    return Fraction(1, n + 1)


def top(n):
    return 12 * n + 90


def tower(h, x):
    return x if h == 0 else 2 ** tower(h - 1, x)


def hgt(x):
    return math.log2(math.log2(math.log2(x)))


def n_for(e):
    return math.ceil(1 / e) - 1


def frac_tex(fr):
    fr = Fraction(fr)
    return str(fr.numerator) if fr.denominator == 1 else "\\tfrac{%d}{%d}" % (fr.numerator, fr.denominator)


def sci(n_int):
    s = str(n_int)
    return s[0] + "." + s[1], len(s) - 1


def pow_tex(n):
    return "\\cdot ".join((f"{p}^{{{e}}}" if e > 1 else str(p)) for p, e in sorted(factorise(n).items()))


def num_tex(n):
    return str(n) if n < 10 ** 4 else pow_tex(n)


def tw(top_s):
    return "2^{2^{2^{" + top_s + "}}}"


T189 = (1, 8, 9)
T3 = (3, 125, 128)
TYPICAL = (4, 5, 9)
FORBID = (2, 2, 4)
HITS = [T189, (5, 27, 32), T3, (1, 2400, 2401), (2, 3 ** 10 * 109, 23 ** 5)]
for _t in HITS:
    assert _t[0] + _t[1] == _t[2] and math.gcd(_t[0], _t[1]) == 1 and 1 < quality(*_t) < 2
HITS_SORTED = sorted(HITS, key=lambda t: quality(*t))
REYSSAT = HITS_SORTED[-1]
assert 2 + 3 ** 10 * 109 == 23 ** 5 and REYSSAT[2] == 23 ** 5
assert radical(math.prod(TYPICAL)) > TYPICAL[2] and radical(math.prod(T189)) < T189[2]
assert tower(1, 10) == 2 ** 10 and tower(0, top(0)) == top(0)

P90 = 2 ** 90
S90 = str(P90)
assert len(S90) == 28
getcontext().prec = 60
_L2 = Decimal(2).log10()
D1 = int(Decimal(P90) * _L2) + 1
D2 = int(Decimal(P90) * _L2 + _L2.log10()) + 1
D1_M, D1_E = sci(D1)
assert sci(D2) == sci(D1)
DIG_STR = f"{D1_M}\\times 10^{{{D1_E}}}"
DIG_CAP = f"{D1_M} × 10^{D1_E}"

EPS_DEMO = 0.1
EPS_ASK = Fraction(2, 5)
ATOMS_EXP = 80
STARS_EXP = 24
N_FILES = 41
YEAR0 = 1985
S_Q = 2.4
S_H = 0.08
S_TETHER = 2.5
K_DEMO = 1.6
K_ROW = 0.2
K_INSET = 5 / math.log(HITS_SORTED[0][2])
CEIL_Q = 1.9
COUNTS = [10, 13, 17]
RADII = [4.0, 5.5, 7.0]
TOP_A, TOP_B = top(1) - top(0), top(0)
assert D1_E > STARS_EXP and D2 - 1 > ATOMS_EXP
assert round(100 * hgt(23 ** 5) / top(0)) == 2
assert CEIL_Q * 2 != int(CEIL_Q * 2)

W = {0: "zero", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 7: "seven", 10: "ten", 40: "forty", 50: "fifty"}
ORD = {5: "fifth"}
BIGNAME = {27: "octillion"}
FW = {Fraction(2): "2", Fraction(3, 2): "three halves", Fraction(4, 3): "four thirds", Fraction(1, 3): "one third"}

LEAN_LINES = [
    "import Mathlib",
    "",
    "set_option autoImplicit false",
    "set_option relaxedAutoImplicit false",
    "set_option maxSynthPendingDepth 3",
    "",
    "namespace AbcInequalityRationals",
    "",
    "section",
    "",
    "namespace AbcStatement",
    "",
    "open NumberField Height IsDedekindDomain Real Module",
    "",
    "def naturalRadical (m : ℕ) : ℕ := ∏ p ∈ m.primeFactors, p",
    "",
    "def NaturalInequalityAt (ε K : ℝ) : Prop :=",
    "  ∀ a b c : ℕ, 0 < a → 0 < b → a.Coprime b → a + b = c → (c : ℝ) ≤ K * (naturalRadical (a * b * c) : ℝ) ^ (1 + ε)",
    "",
    "end AbcStatement",
    "",
    "end",
    "",
    "section",
    "",
    "namespace AbcStatement",
    "",
    "def tower : ℕ → ℕ → ℕ",
    "  | 0, x => x",
    "  | h + 1, x => 2 ^ tower h x",
    "",
    "end AbcStatement",
    "",
    "end",
    "",
    "section",
    "",
    "namespace AbcStatement",
    "",
    "def AbcInequality : Prop := ∀ n : ℕ, NaturalInequalityAt (1 / (n + 1)) (tower 3 (12 * n + 90) : ℕ)",
    "",
    "end AbcStatement",
    "",
    "end",
    "",
    "def Statement : Prop :=",
    "  AbcStatement.AbcInequality",
    "",
    "theorem statement : Statement := sorry",
    "",
    "end AbcInequalityRationals",
]
assert len(LEAN_LINES) == 51

LEAN_TOKENS = {
    "15": ["def", "naturalRadical", "(m : ℕ) : ℕ :=", "∏ p ∈", "m.primeFactors", ", p"],
    "17": ["def", "NaturalInequalityAt", "(ε K : ℝ) :", "Prop", ":="],
    "18a": ["∀ a b c : ℕ,", "0 < a", "→", "0 < b", "→", "a.Coprime b", "→", "a + b = c", "→"],
    "18b": ["(c : ℝ)", "≤", "K", "*", "(naturalRadical (a * b * c) : ℝ)", "^", "(1 + ε)"],
    "28": ["def", "tower", ": ℕ → ℕ → ℕ"],
    "29": ["| 0, x => x"],
    "30": ["| h + 1, x => 2 ^", "tower", "h x"],
    "40a": ["def", "AbcInequality", ": Prop :="],
    "40b": ["∀ n : ℕ,", "NaturalInequalityAt", "(1 / (n + 1))", "(", "tower 3 (12 * n + 90)", ": ℕ)"],
    "49": ["theorem", "statement", ": Statement", ":=", "sorry"],
}
STATEMENT = {15, 17, 18, 28, 29, 30, 40}


def _ln(prefix):
    return 1 + next(i for i, s in enumerate(LEAN_LINES) if s.startswith(prefix))


L15, L28, L40, L49 = _ln("def naturalRadical"), _ln("def tower"), _ln("def AbcInequality"), _ln("theorem statement")
assert (L15, L28, L40, L49) == (15, 28, 40, 49)


def lean_rows(lo, hi):
    rows = []
    for n in range(lo, hi + 1):
        s = LEAN_LINES[n - 1]
        if n == 18:
            i = s.index("(c : ℝ)")
            rows += [("18a", n, s[:i].rstrip()), ("18b", None, " " * 6 + s[i:])]
        elif n == 40:
            j = s.index(":=") + 2
            rows += [("40a", n, s[:j]), ("40b", None, " " * 4 + s[j:].strip())]
        else:
            rows.append((str(n), n, s))
    return rows


def tk(tab, label, name, k=0):
    return [m for t, m in tab["toks"][label] if t == name][k]


def MT(*parts, fs=48, at=None, cols=None, color=C_TEXT):
    m = MathTex(*parts, font_size=fs, color=color)
    for k, col in (cols or {}).items():
        for i in (k if isinstance(k, tuple) else (k,)):
            m[i].set_color(col)
    if at is not None:
        m.move_to(np.array(at, dtype=float))
    return m


def triple(a, b, c, fs):
    return MT(str(a), "+", str(b), "=", str(c), fs=fs, cols={(0, 2, 4): CORAL})


def ineq(K, ex, fs, kcol=GOLDN):
    return MT("c", "\\le", K, "\\cdot", "\\operatorname{rad}(abc)", ex, fs=fs,
              cols={0: CORAL, 2: kcol, 4: OLIVE, 5: SKY})


def tower_mt(head, top_s, fs):
    m = MT(head, "=", tw(top_s), fs=fs)
    m[0].set_color(GOLDN)
    g = sorted(m[2].submobjects, key=lambda x: x.get_center()[0])
    assert len(g) == 3 + len(top_s)
    for x in g[:3]:
        x.set_color(GOLDN)
    for x in g[3:]:
        x.set_color(SKY)
    return m, g


def f27(fs):
    m = MT("\\operatorname{tower}\\,(h+1)\\,x", "=", "2^{\\operatorname{tower}\\,h\\,x}", fs=fs)
    m[0][:5].set_color(GOLDN)
    m[0][-1].set_color(SKY)
    m[2][:6].set_color(GOLDN)
    m[2][-1].set_color(SKY)
    return m


def f28(fs):
    m, g = tower_mt("\\operatorname{tower}\\,3\\,x", "x", fs)
    m[0].set_color(C_TEXT)
    m[0][:5].set_color(GOLDN)
    m[0][-1].set_color(SKY)
    return m, g


def rad_line(head, n, fs, joined=False):
    ps = [str(p) for p in sorted(factorise(n))]
    mid = ["\\cdot ".join(ps)] if joined else [x for p in ps for x in (p, "\\cdot")][:-1]
    m = MT(head, "=", *mid, "=", str(radical(n)), fs=fs, color=OLIVE)
    m[1].set_color(C_TEXT)
    m[-2].set_color(C_TEXT)
    return m


def disc_r(p):
    return 0.13 + 0.02 * math.log(p)


def disc(p, s=1.0):
    r = disc_r(p) * s
    cir = Circle(radius=r).set_stroke(OLIVE, 1.5).set_fill(OLIVE, 0.9)
    lab = MathTex(str(p), color=C_TEXT).scale_to_fit_height(r * 0.9)
    if lab.width > 1.5 * r:
        lab.scale_to_fit_width(1.5 * r)
    return VGroup(cir, lab.move_to(cir))


def disc_cluster(n, per_row=4):
    ps = [p for p, e in sorted(factorise(n).items()) for _ in range(e)]
    ds = [disc(p) for p in ps]
    rows = [VGroup(*ds[i:i + per_row]).arrange(RIGHT, buff=0.05) for i in range(0, len(ds), per_row)]
    if rows:
        VGroup(*rows).arrange(DOWN, buff=0.05)
    return VGroup(*ds)


def columns(n, base, dx=1.2):
    fac = sorted(factorise(n).items())
    cols = []
    for k, (p, e) in enumerate(fac):
        x = base[0] + (k - (len(fac) - 1) / 2) * dx
        r = disc_r(p)
        cols.append(VGroup(*[disc(p).move_to([x, base[1] + j * (2 * r + 0.05), 0]) for j in range(e)]))
    return cols


def blade(x, y, h=4.5):
    l = Line([x, y - h / 2, 0], [x, y + h / 2, 0], color=C_TEXT, stroke_width=2)
    return VGroup(l.copy().set_stroke(C_TEXT, 10, 0.2), l)


def glow(part, color):
    return VGroup(*[part.copy().set_fill(opacity=0).set_stroke(color, w, o) for w, o in ((12, 0.10), (6, 0.25))])


def hbar(length, color, h=0.3):
    return Rectangle(width=length, height=h).set_stroke(width=0).set_fill(color, 0.9)


def vbar(height, color, w=0.35):
    return Rectangle(width=w, height=height).set_stroke(width=0).set_fill(color, 0.9)


def prism(dims, color, at, op=0.85):
    p = Prism(dimensions=list(dims))
    p.set_fill(color, op)
    p.set_stroke(C_BG, 1, 0.6)
    p.move_to(np.array(at, dtype=float))
    return p


class AbcTowerJourney(ThreeDScene):
    def construct(self):
        self.camera.background_color = C_BG
        self.cap_mob = None
        self.card_mob = None
        self._base = {}
        self.orbiting = False
        self.set_camera_orientation(phi=0, theta=-90 * DEGREES, zoom=1, frame_center=S[1])
        for k in range(1, 19):
            getattr(self, f"act{k:02d}")()

    # ------------------------------------------------------------ stage helpers
    def fix(self, m):
        self.add_fixed_in_frame_mobjects(m)
        self.remove(m)
        return m

    def bb(self, m):
        self.add_fixed_orientation_mobjects(m)
        self.remove(m)
        return m

    def cap(self, text):
        assert len(text.split()) <= 14, text
        t = Text(text, slant=ITALIC, font_size=30, color=C_TEXT)
        if t.width > 12.4:
            t.scale_to_fit_width(12.4)
        plate = Rectangle(width=t.width + 0.4, height=t.height + 0.3).set_stroke(width=0).set_fill(C_BG, 0.8)
        g = VGroup(plate, t).to_edge(DOWN, buff=0.3).set_z_index(100)
        self.fix(g)
        anims = []
        if self.cap_mob is not None:
            anims.append(FadeOut(self.cap_mob, rate_func=squish_rate_func(smooth, 0, 0.4)))
        anims.append(FadeIn(g, rate_func=squish_rate_func(smooth, 0.4, 1)))
        self.cap_mob = g
        return anims

    def say(self, text, wait=0.0, rt=0.7):
        self.play(*self.cap(text), run_time=rt)
        if wait > 0:
            self.wait(wait)

    def card(self, mobj):
        if mobj.width > 12.4:
            mobj.scale_to_fit_width(12.4)
        mobj.to_edge(UP, buff=0.45)
        plate = SurroundingRectangle(mobj, color=GRAYN, buff=0.2, stroke_width=1).set_fill(C_BG, 0.85)
        g = VGroup(plate, mobj).set_z_index(100)
        self.fix(g)
        anims = [FadeIn(g)]
        if self.card_mob is not None:
            anims.append(FadeOut(self.card_mob))
        self.card_mob = g
        return anims

    def uncard(self):
        if self.card_mob is None:
            return []
        a = [FadeOut(self.card_mob)]
        self.card_mob = None
        return a

    def headline(self, text, size=66, hold=1.5, fade=0.7, behind=()):
        assert size >= 64
        pre = self.uncard()
        if self.cap_mob is not None:
            pre.append(FadeOut(self.cap_mob))
            self.cap_mob = None
        plate = Rectangle(width=config.frame_width + 1, height=config.frame_height + 1)
        plate.set_stroke(width=0).set_fill(C_BG, 0.92)
        t = VGroup(*[Text(l, font_size=size, weight=BOLD, color=C_TEXT) for l in text.split("\n")])
        t.arrange(DOWN, buff=0.35)
        if t.width > 13:
            t.scale_to_fit_width(13)
        g = VGroup(plate, t).set_z_index(200)
        self.fix(g)
        self.play(FadeIn(g), *pre, run_time=0.5)
        if behind:
            self.play(*[FadeOut(b) for b in behind], run_time=0.4)
            hold = max(0.6, hold - 0.4)
        self.wait(hold)
        self.play(FadeOut(g), run_time=fade)

    def deck(self, c, round_=False, r=5.0):
        d = Circle(radius=r) if round_ else RoundedRectangle(width=12, height=7.6, corner_radius=0.3)
        d.set_fill(DECKC, 0.6).set_stroke(GRAYN, 1, 0.3)
        d.move_to(np.array(c, dtype=float) + P(0, 0, -0.03))
        d.set_shade_in_3d(True)
        return d

    def cam(self, center=None, phi=None, theta=None, zoom=None, rt=2.0, anims=()):
        kw = {}
        if center is not None:
            kw["frame_center"] = np.array(center, dtype=float)
        if phi is not None:
            kw["phi"] = phi * DEGREES
        if theta is not None:
            kw["theta"] = theta * DEGREES
        if zoom is not None:
            kw["zoom"] = zoom
        self.move_camera(added_anims=list(anims), run_time=rt, **kw)

    def leaving(self, keep=()):
        skip = {id(k) for k in keep} | {id(self.cap_mob), id(self.card_mob), id(self.camera._frame_center)}
        out = []
        for m in list(self.mobjects):
            if isinstance(m, VMobject) and id(m) not in skip:
                for sm in m.get_family():
                    sm.clear_updaters()
                out.append(m)
        return out

    def fly(self, center, phi, theta, zoom, rt, new=(), keep=()):
        gone = self.leaving(keep)
        self._base = {}
        for m in new:
            self.add(m)
        self.cam(center, phi, theta, zoom, rt, [FadeOut(m) for m in gone])

    def orbit(self, rate):
        assert rate <= 0.16
        self.begin_ambient_camera_rotation(rate=rate)
        self.orbiting = True

    def halt(self):
        if self.orbiting:
            self.stop_ambient_camera_rotation()
            self.orbiting = False

    def dim(self, *mobs, to=0.25):
        out = []
        for m in mobs:
            if id(m) not in self._base:
                self._base[id(m)] = (m, m.copy())
            out.append(Transform(m, self._base[id(m)][1].copy().fade(1 - to)))
        return out

    def lit(self, *mobs):
        return [Transform(m, self._base[id(m)][1].copy()) for m in mobs if id(m) in self._base]

    def undim(self):
        out = [Transform(m, b.copy()) for m, b in self._base.values()]
        self._base = {}
        return out

    def zoom(self, target, z=2.5, rt=2.0, dim=(), to=0.25, cap=None, extra=()):
        anims = self.dim(*dim, to=to) + list(extra) + (self.cap(cap) if cap else [])
        ctr = target if isinstance(target, np.ndarray) else target.get_center()
        self.cam(ctr, 0, -90, z, rt, anims)

    def tour(self, allm, stops, to=0.25):
        for st in stops:
            tg, text, z, rt, hold = st[:5]
            extra = list(st[5]) if len(st) > 5 and st[5] else []
            lit = list(st[6]) if len(st) > 6 else list(tg)
            rest = [m for m in allm if not any(m is l for l in lit)]
            anims = self.lit(*lit) + self.dim(*rest, to=to) + extra + self.cap(text)
            self.cam(VGroup(*tg).get_center(), 0, -90, z, rt, anims)
            self.wait(hold)

    def blur(self, part):
        return VGroup(*[part.copy().set_fill(opacity=0).set_stroke(GRAYN, w, o)
                        for w, o in ((20, 0.05), (14, 0.10), (8, 0.18))])

    def pulse(self, bl):
        bl.t = 0.0

        def upd(m, dt):
            m.t += dt
            k = 0.6 + 0.4 * math.sin(1.6 * m.t)
            for sm, o in zip(m.submobjects, (0.05, 0.10, 0.18)):
                sm.set_stroke(opacity=o * k)

        bl.add_updater(upd)

    def tablet(self, rows, x0, y_top, cw, pitch, bright, ncols=80):
        kw = dict(font_size=24, **MONO_KW)
        ref = Text("|" + "M" * 20 + "|", **kw)
        s = cw / ((ref.submobjects[-1].get_center()[0] - ref.submobjects[0].get_center()[0]) / 21)

        def tok(t, col, y, color, op):
            body, j = VGroup(), 0
            for run in re.split("([" + MISSING + "])", t):
                if not run:
                    continue
                if run in MISSING:
                    g = Text(run, color=color, font_size=24, **SYMBOL_KW).scale(s)
                    g.move_to(np.array([x0 + (col + j) * cw, y, 0.0]))
                    body.add(*g.submobjects)
                elif run.strip():
                    lead = len(run) - len(run.lstrip())
                    full = Text("|" + run.strip() + "|", color=color, **kw).scale(s)
                    full.shift(np.array([x0 + (col + j + lead - 1) * cw, y, 0.0])
                               - full.submobjects[0].get_center())
                    body.add(*full.submobjects[1:-1])
                j += len(run)
            body.set_opacity(op)
            return body

        out = dict(rows={}, toks={}, y={}, rowlist=[])
        for i, (label, n, text) in enumerate(rows):
            y = y_top - i * pitch
            on = int(label.rstrip("ab")) in bright
            color, op = (C_TEXT, 1.0) if on else (GRAYN, 0.35)
            row, tl = VGroup(), []
            if n is not None:
                row.add(tok(str(n), 3 - len(str(n)), y, GRAYN, 0.35))
            names = LEAN_TOKENS.get(label) or ([text.strip()] if text.strip() else [])
            pos = 0
            for name in names:
                col = text.find(name, pos)
                assert col >= 0, (label, name)
                m = tok(name, 4 + col, y, color, op)
                row.add(m)
                tl.append((name, m))
                pos = col + len(name)
            out["rows"][label] = row
            out["toks"][label] = tl
            out["y"][label] = y
            out["rowlist"].append(row)
        slab = Rectangle(width=ncols * cw + 0.3, height=len(rows) * pitch + 0.2)
        slab.set_fill(DECKC, 0.95).set_stroke(GRAYN, 1, 0.5)
        slab.move_to([x0 + ncols * cw / 2 - cw, y_top - (len(rows) - 1) * pitch / 2, 0])
        out["slab"] = slab
        return out

    def islands(self, F, nums):
        ells, discs = [], []
        for part, n in zip([F[0], F[2], F[4]], nums):
            cl = disc_cluster(n)
            w = max(1.3, cl.width + 0.35) if len(cl) else 1.3
            h = max(0.75, cl.height + 0.3) if len(cl) else 0.75
            e = Ellipse(width=w, height=h).set_stroke(GRAYN, 1, 0.4).move_to(part.get_center() + DOWN * 0.95)
            if len(cl):
                cl.move_to(e)
            ells.append(e)
            discs.append(cl)
        return ells, discs

    def tile(self, a, b, cc, ctr, tag=None):
        n = a * b * cc
        r = radical(n)
        wins = r > cc
        box = RoundedRectangle(width=5.6, height=4.2, corner_radius=0.2)
        box.set_stroke(GRAYN, 1, 0.5).set_fill(DECKC, 0.5).move_to(ctr)
        lab = triple(a, b, cc, 44).move_to(ctr + P(0, 1.45))
        discs = VGroup(*[disc(p) for p in sorted(factorise(n))]).arrange(RIGHT, buff=0.15).move_to(ctr + P(0, 0.55))
        piv = ctr + P(0, -0.9)
        beam = Line(piv + LEFT * 1.5, piv + RIGHT * 1.5, color=GRAYN, stroke_width=3)
        panL = VGroup(Circle(radius=0.36).set_stroke(OLIVE, 2).set_fill(OLIVE, 0.25),
                      MT(str(r), fs=26, color=OLIVE)).move_to(piv + LEFT * 1.5 + UP * 0.36)
        panR = VGroup(Circle(radius=0.36).set_stroke(CORAL, 2).set_fill(CORAL, 0.25),
                      MT(str(cc), fs=26, color=CORAL)).move_to(piv + RIGHT * 1.5 + UP * 0.36)
        fulc = Triangle().scale(0.22).set_stroke(GRAYN, 1).set_fill(GRAYN, 0.6).next_to(piv, DOWN, buff=0)
        bal = VGroup(beam, panL, panR)
        F = MT(f"\\operatorname{{rad}}({a}\\cdot {b}\\cdot {cc})", "=",
               "\\cdot ".join(str(p) for p in sorted(factorise(n))), "=", str(r), ">" if wins else "<", str(cc),
               fs=36, cols={(0, 2, 4): OLIVE, 6: CORAL}).move_to(ctr + P(0, -3.1))
        g = VGroup(box, lab, discs, fulc, bal)
        if tag:
            g.add(Text(tag, font_size=20, color=GRAYN).move_to(box.get_corner(UL) + P(0.7, -0.3)))
        return dict(g=g, lab=lab, box=box, bal=bal, piv=piv, ang=(12 if wins else -12) * DEGREES, F=F, wins=wins)

    # ------------------------------------------------------------------ ACT 1
    def act01(self):
        c = S[1]
        self.add(self.deck(c))
        self.headline("Three whole numbers. One sum.", 72, 1.6, 0.8)
        F01 = MT("a", "+", "b", "=", "c", fs=96, at=c + P(0, 0.6), cols={(0, 2, 4): CORAL})
        self.play(Write(F01), *self.cap("a + b = c, with no prime in common."), run_time=1.6)
        self.wait(0.9)
        gl = glow(F01[4], CORAL)
        self.zoom(F01[4], 2.5, 2.2, dim=list(F01[:4]),
                  cap="c: the sum, and the number this whole film is about.", extra=[FadeIn(gl)])
        self.wait(1.2)
        self.cam(c, 15, -90, 1, 2.0, self.undim() + [FadeOut(gl)])
        a, b, cc = T189
        F02 = triple(a, b, cc, 72).arrange(RIGHT, buff=0.45).move_to(c + P(-2.5, 2.2))
        el2, di2 = self.islands(F02, T189)
        (pb, eb), = factorise(b).items()
        (pc, ec), = factorise(cc).items()
        self.play(*[ReplacementTransform(F01[i], F02[i]) for i in range(5)],
                  *self.cap(f"Under each number, its primes. {b} is {W[eb]} {pb}s, {cc} is {W[ec]} {pc}s."),
                  run_time=1.6)
        self.play(*[Create(e) for e in el2],
                  LaggedStart(*[FadeIn(d, scale=0.5) for cl in di2 for d in cl], lag_ratio=0.12), run_time=1.2)
        self.wait(0.8)
        assert factorise(a) == {}
        self.play(Indicate(el2[0], scale_factor=1.15, color=GRAYN),
                  *self.cap(f"{a} has no primes: its island stays empty."), run_time=1.0)
        self.wait(1.2)
        a3, b3, c3 = T3
        F03 = triple(a3, b3, c3, 72).arrange(RIGHT, buff=0.45).move_to(c + P(-2.5, -1.4))
        el3, di3 = self.islands(F03, T3)
        (p3, _e3), = factorise(c3).items()
        self.play(Write(F03), *self.cap(f"{c3} is large, yet it holds only one prime: {p3}."), run_time=1.2)
        self.play(*[Create(e) for e in el3],
                  LaggedStart(*[FadeIn(d, scale=0.5) for cl in di3 for d in cl], lag_ratio=0.12), run_time=1.2)
        self.wait(2.0)
        self.headline("The two numbers may share no prime.", 66, 1.4, 0.7)
        F04 = MT("\\gcd(a,b)", "=", str(math.gcd(a, b)), fs=30, color=OLIVE, at=c + P(-2.5, 0.4))
        gx = (el2[0].get_right()[0] + el2[1].get_left()[0]) / 2
        gap = DashedLine([gx, el2[0].get_top()[1] + 0.1, 0], [gx, el2[0].get_bottom()[1] - 0.1, 0],
                         color=OLIVE, stroke_width=2)
        self.play(FadeIn(F04), Create(gap), *self.cap("gcd = 1 means a and b share no prime."), run_time=1.0)
        self.wait(1.6)
        fa, fb, fc = FORBID
        F05 = triple(fa, fb, fc, 60).arrange(RIGHT, buff=0.4).move_to(c + P(4.2, 0.4))
        _e5, d5 = self.islands(F05, FORBID)
        d0, d1, d2 = d5[0][0], d5[1][0], d5[2][0]
        links = VGroup(Line(d0.get_right(), d1.get_left(), color=OLIVE, stroke_width=3),
                       Line(d1.get_right(), d2.get_left(), color=OLIVE, stroke_width=3),
                       ArcBetweenPoints(d0.get_bottom(), d2.get_bottom(), angle=PI / 3, color=OLIVE, stroke_width=3))
        shared = sorted(factorise(math.gcd(fa, fb)))
        self.play(Write(F05), *[FadeIn(d) for cl in d5 for d in cl],
                  *self.cap(f"{fa} + {fb} = {fc} shares the prime {shared[0]}. Not allowed."), run_time=1.2)
        self.play(Create(links), run_time=0.7)
        bad = VGroup(F05, links, *[d for cl in d5 for d in cl])
        if math.gcd(fa, fb) != 1:
            strike = Line(F05.get_corner(DL) + P(-0.2, -0.1), F05.get_corner(UR) + P(0.2, 0.1),
                          color=GRAYN, stroke_width=5)
            self.play(Create(strike), F05.animate.set_color(GRAYN), run_time=0.6)
            bad.add(strike)
        self.wait(0.9)
        self.play(FadeOut(bad, shift=RIGHT * 2), *self.cap("Without this rule the question would be easy."),
                  run_time=1.2)
        self.wait(2.0)

    # ------------------------------------------------------------------ ACT 2
    def act02(self):
        c = S[2]
        self.headline("Keep one copy of each prime.\nThrow the powers away.", 66, 1.6, 0.7)
        self.fly(c, 0, -90, 1, 3.0, [self.deck(c)])
        a, b, cc = T189
        n = a * b * cc
        fac = sorted(factorise(n).items())
        pw = [x for p, e in fac for x in (f"{p}^{{{e}}}", "\\cdot")][:-1]
        F06 = MT(f"{a}\\cdot {b}\\cdot {cc}", "=", str(n), "=", *pw, fs=64, at=c + P(0, 2.2), cols={(0, 2): CORAL})
        for i in range(4, len(F06), 2):
            F06[i].set_color(OLIVE)
        cols = columns(n, c + P(0, -1.0))
        (p0, e0), (p1, e1) = fac
        self.play(Write(F06), *self.cap(
            f"Multiply the triple together: {n} is {W[e0]} {p0}s and {W[e1]} {p1}s."), run_time=1.6)
        self.play(LaggedStart(*[FadeIn(d, shift=UP * 0.3) for col in cols for d in col], lag_ratio=0.15),
                  run_time=1.2)
        self.wait(0.8)
        bl = blade(c[0] - 4, c[1] + 0.5)
        exps = [F06[i][-1] for i in range(4, len(F06), 2)]
        uppers = [d for col in cols for d in col[1:]]
        survivors = [col[0] for col in cols]
        self.play(FadeIn(bl), run_time=0.3)
        self.play(bl.animate(rate_func=linear).shift(RIGHT * 8), *[g.animate.set_opacity(0) for g in exps],
                  *[FadeOut(d, shift=UP * 0.6) for d in uppers],
                  *self.cap(f"The blade removes the powers. One {p0} and one {p1} survive."), run_time=2.3)
        self.play(FadeOut(bl), run_time=0.3)
        self.wait(0.5)
        F07 = MT("\\operatorname{rad}(m)", "=", "\\prod_{p \\mid m} p", fs=52, color=OLIVE, at=c + P(-3.8, -2.0))
        F07[1].set_color(C_TEXT)
        self.play(Write(F07), *self.cap("rad: keep one copy of each prime, multiply."), run_time=1.4)
        self.wait(1.2)
        self.zoom(F07[0], 2.5, 2.0, dim=[F07[1], F07[2], F06, *survivors],
                  cap="rad of m: not a square root. One copy of each prime.")
        self.wait(1.0)
        self.cam(c, 10, -90, 1, 1.8, self.undim())
        F08 = rad_line(f"\\operatorname{{rad}}({n})", n, 60).move_to(c + P(2.5, -2.2))
        pidx = list(range(2, 2 + 2 * len(survivors), 2))
        self.play(*[Write(F08[i]) for i in range(len(F08) - 1) if i not in pidx],
                  *[ReplacementTransform(s, F08[i]) for s, i in zip(survivors, pidx)], F06.animate.fade(0.8),
                  *self.cap(f"rad of {n} is {radical(n)}: far smaller than {n}."), run_time=1.6)
        self.play(TransformFromCopy(VGroup(*[F08[i] for i in pidx]), F08[-1]), run_time=0.8)
        self.wait(1.8)
        a2, b2, c2 = T3
        n2 = a2 * b2 * c2
        fac2 = sorted(factorise(n2).items())
        pw2 = [x for p, e in fac2 for x in ((f"{p}^{{{e}}}" if e > 1 else str(p)), "\\cdot")][:-1]
        F09 = MT(f"{a2}\\cdot {b2}\\cdot {c2}", "=", str(n2), "=", *pw2, fs=56, at=c + P(0, 2.2),
                 cols={(0, 2): CORAL})
        for i in range(4, len(F09), 2):
            F09[i].set_color(OLIVE)
        cols2 = columns(n2, c + P(0, -1.3))
        (q0, h0), (q1, h1), (q2, h2) = fac2
        plural = lambda e: "s" if e > 1 else ""
        self.play(FadeOut(F06), FadeOut(F07), F08.animate.scale(0.6).move_to(c + P(-4.3, -0.3)), Write(F09),
                  *self.cap(f"Columns of height {h0}, {h1} and {h2}: {W[h0]} {q0}{plural(h0)}, "
                            f"{W[h1]} {q1}{plural(h1)}, {W[h2]} {q2}{plural(h2)}."), run_time=1.6)
        self.play(LaggedStart(*[LaggedStart(*[FadeIn(d, shift=UP * 0.2) for d in col], lag_ratio=0.1)
                                for col in sorted(cols2, key=len)], lag_ratio=0.4), run_time=1.6)
        self.wait(0.4)
        bl = blade(c[0] - 4, c[1] + 0.5)
        exps2 = [F09[i][-1] for i, (p, e) in zip(range(4, len(F09), 2), fac2) if e > 1]
        uppers2 = [d for col in cols2 for d in col[1:]]
        surv2 = [col[0] for col in cols2]
        self.play(FadeIn(bl), run_time=0.2)
        self.play(bl.animate(rate_func=linear).shift(RIGHT * 8), *[g.animate.set_opacity(0) for g in exps2],
                  *[FadeOut(d, shift=UP * 0.6) for d in uppers2],
                  *self.cap(f"rad sees the footprint, not the height: "
                            f"{' times '.join(str(p) for p, _ in fac2)} is {radical(n2)}."), run_time=1.4)
        F10 = rad_line(f"\\operatorname{{rad}}({n2})", n2, 56, joined=True).move_to(c + P(0, -2.4))
        self.play(FadeOut(bl), ReplacementTransform(VGroup(*surv2), F10[2]),
                  *[Write(F10[i]) for i in (0, 1, 3, 4)], run_time=1.4)
        self.wait(0.8)
        F11 = MT("\\operatorname{rad}", "(", "abc", ")", fs=96, color=OLIVE, at=c + P(0, 0.2))
        self.play(*self.dim(F08, F09, F10, to=0.2), FadeIn(F11, scale=0.8),
                  *self.cap("From now on, one symbol carries all of this."), run_time=1.2)
        self.wait(1.2)
        gl = glow(F11[0], OLIVE)
        self.zoom(F11[0], 2.5, 2.4, cap="rad: strip the powers, keep one copy of each prime.", extra=[FadeIn(gl)])
        self.wait(0.6)
        self.play(gl.animate(rate_func=there_and_back).set_stroke(opacity=0.5), run_time=1.4)
        self.cam(c, 15, -90, 1, 2.0, self.cap("One radical of one product: this olive symbol stays all film."))
        self.wait(0.8)
        F08t = rad_line(f"\\operatorname{{rad}}({a}\\cdot {b}\\cdot {cc})", n, 38).move_to(c + P(-3.6, -2.4))
        F10t = rad_line(f"\\operatorname{{rad}}({a2}\\cdot {b2}\\cdot {c2})", n2, 38, joined=True)
        F10t.move_to(c + P(3.2, -2.4))
        self._base = {}
        self.play(ReplacementTransform(F08, F08t), ReplacementTransform(F10, F10t), FadeOut(F09), FadeOut(gl),
                  *self.cap(f"Two triples, two radicals: {radical(n)} and {radical(n2)}."), run_time=1.6)
        self.wait(1.2)

    # ------------------------------------------------------------------ ACT 3
    def act03(self):
        c = S[3]
        self.headline("Usually the primes win.\nSometimes the sum does.", 68, 1.6, 0.7)
        self.fly(c, 10, -90, 1, 3.0, [self.deck(c)])
        TL = self.tile(*TYPICAL, c + P(-3.4, 0.8), tag="typical")
        TR = self.tile(*T189, c + P(3.4, 0.8))
        assert TL["wins"] and not TR["wins"]
        a, b, cc = TYPICAL
        k = len(factorise(a * b * cc))
        self.play(FadeIn(TL["g"]), *self.cap(
            f"{a} + {b} = {cc}: {W[k]} primes multiply to {radical(a * b * cc)}. The primes win."), run_time=1.0)
        self.play(Rotate(TL["bal"], TL["ang"], about_point=TL["piv"]), Write(TL["F"]), run_time=1.6)
        self.wait(1.2)
        a, b, cc = T189
        k = len(factorise(a * b * cc))
        self.play(FadeIn(TR["g"]), *self.cap(
            f"{a} + {b} = {cc}: only {W[k]} primes, and they multiply to {radical(a * b * cc)}."), run_time=1.0)
        self.play(Rotate(TR["bal"], TR["ang"], about_point=TR["piv"]), Write(TR["F"]), run_time=1.6)
        self.wait(1.0)
        arc = ArcBetweenPoints(TL["lab"][4].get_top() + UP * 0.1, TR["lab"][4].get_top() + UP * 0.1,
                               angle=-PI / 3, color=CORAL, stroke_width=2)
        self.play(Create(arc), *[Indicate(m, color=CORAL, scale_factor=1.3)
                                 for m in (TL["lab"][4], TR["lab"][4], TL["F"][6], TR["F"][6])],
                  *self.cap(f"Same sum, {cc}. Different primes underneath."), run_time=1.2)
        self.wait(1.4)
        gb = TR["box"].copy().set_fill(opacity=0).set_stroke(CORAL, 6, 0.3)
        ctr = VGroup(TR["F"][4], TR["F"][5], TR["F"][6]).get_center()
        self.zoom(ctr, 2.5, 2.2, dim=[TL["g"], TL["F"], arc], to=0.2,
                  cap=f"The sum, {cc}, beats its own primes. That is a hit.", extra=[FadeIn(gb)])
        self.wait(2.0)
        self.cam(c, 15, -90, 1, 2.0, self.undim() + self.cap("One example each: an illustration, not a statistic."))
        self.wait(1.6)

    # ------------------------------------------------------------------ ACT 4
    def act04(self):
        c = S[4]
        self.headline("How far can a sum beat its primes?", 68, 1.5, 0.7)
        self.fly(c, 0, -90, 1, 3.0, [self.deck(c)])
        ND = 10
        r1 = round(math.log10(2), 1)
        F18a = MT(f"2^{{{ND}}}", "=", str(2 ** ND), fs=54, at=c + P(0, 1.4), cols={2: CORAL})
        F18a[0][0].set_color(GOLDN)
        F18b = MT("\\log_{10} 2", "\\approx", str(r1), "\\text{ digits per doubling}", fs=54, at=c + P(0, 0.3),
                  cols={2: SKY})
        strip = Rectangle(width=10, height=0.3).set_fill(GOLDN, 0.5).set_stroke(GOLDN, 1).move_to(c + P(0, -1.2))
        ticks = VGroup(*[Line(c + P(-5 + 10 * k / ND, -1.0), c + P(-5 + 10 * k / ND, -1.4), color=C_TEXT,
                              stroke_width=2) for k in range(ND + 1)])
        br = Brace(strip, DOWN, color=GRAYN)
        brl = Text(f"{len(str(2 ** ND))} digits", font_size=26, color=GRAYN).next_to(br, DOWN, buff=0.1)
        ends = VGroup(MT(str(2 ** 0), fs=24, color=GOLDN).next_to(strip, LEFT, buff=0.15),
                      MT(str(2 ** ND), fs=24, color=GOLDN).next_to(strip, RIGHT, buff=0.15))
        ruler = VGroup(strip, ticks, br, brl, ends)
        self.play(Write(F18a), Write(F18b), *self.cap(
            f"{W[ND].capitalize()} doublings make {2 ** ND}: {len(str(2 ** ND))} digits. "
            f"Each doubling adds about {r1}."), run_time=1.6)
        self.play(FadeIn(strip), LaggedStart(*[Create(t) for t in ticks], lag_ratio=0.1), FadeIn(br), FadeIn(brl),
                  FadeIn(ends), run_time=1.4)
        self.wait(1.0)
        self.play(Indicate(strip, color=GOLDN, scale_factor=1.05), Indicate(F18b[2], color=SKY, scale_factor=1.4),
                  *self.cap("So read 'log' as length: roughly, how many digits."), run_time=1.2)
        self.wait(1.4)
        self.headline("Quality: the sum's length\nover its primes' length.", 64, 1.6, 0.7,
                      behind=[F18a, F18b, ruler])
        q = MT("q", fs=72, color=GOLDN)
        eq = MT("=", fs=72)
        num = MT("\\log", "c", fs=72, cols={1: CORAL})
        dlog = MT("\\log", fs=72)
        drad = MT("\\operatorname{rad}(abc)", fs=72, color=OLIVE)
        den = VGroup(dlog, drad).arrange(RIGHT, buff=0.15)
        fbar = Line(LEFT * (den.width / 2 + 0.15), RIGHT * (den.width / 2 + 0.15), color=C_TEXT, stroke_width=3)
        frac = VGroup(num, fbar, den).arrange(DOWN, buff=0.2)
        VGroup(q, eq, frac).arrange(RIGHT, buff=0.3).move_to(c + P(0, 1.2))
        F14 = [q, eq, num, fbar, dlog, drad]
        F14g = VGroup(*F14)
        a, b, cc = T189
        x0 = c[0] - 2.0
        cb = hbar(K_DEMO * math.log(cc), CORAL).move_to([x0, c[1] - 1.5, 0], aligned_edge=LEFT)
        ob = hbar(K_DEMO * math.log(radical(a * b * cc)), OLIVE).move_to([x0, c[1] - 1.95, 0], aligned_edge=LEFT)
        note = Text("length = log", font_size=20, color=GRAYN).next_to(cb, RIGHT, buff=0.3)
        self.play(Write(F14g), *self.cap("q compares two lengths: the sum's and the radical's."), run_time=1.6)
        self.play(GrowFromEdge(cb, LEFT), GrowFromEdge(ob, LEFT), FadeIn(note), run_time=1.0)
        self.wait(1.0)
        self.tour(F14, [
            ([q], "q, the quality: how far the sum beats its primes.", 2.5, 1.8, 1.4),
            ([num], "log c: the length of the sum, roughly its digit count.", 2.5, 1.6, 1.4,
             [Indicate(cb, color=CORAL, scale_factor=1.05)]),
            ([drad], "log rad: the length of the radical.", 2.5, 1.6, 1.4,
             [Indicate(ob, color=OLIVE, scale_factor=1.05)])])
        self.cam(c, 10, -90, 1, 2.0, self.undim() + self.cap("q is a power, not a multiple."))
        self.wait(0.8)
        F15 = MT("q", ">", "1", "\\iff", "c", ">", "\\operatorname{rad}(abc)", fs=40, at=c + P(0, -2.65),
                 cols={0: GOLDN, 4: CORAL, 6: OLIVE})
        self.play(Write(F15), *self.cap("A hit is exactly a triple with quality above 1."), run_time=1.2)
        self.wait(1.6)
        tiles = []
        for i, (a, b, cc) in enumerate(HITS_SORTED):
            x = c[0] + 2.6 * (i - 2)
            lab = MT(f"{num_tex(a)}+{num_tex(b)}={num_tex(cc)}", fs=24, color=CORAL).move_to([x, c[1] + 1.7, 0])
            if lab.width > 2.4:
                lab.scale_to_fit_width(2.4)
            tb = vbar(K_ROW * math.log(cc), CORAL).move_to([x - 0.22, c[1] - 1.9, 0], aligned_edge=DOWN)
            to = vbar(K_ROW * math.log(radical(a * b * cc)), OLIVE).move_to([x + 0.22, c[1] - 1.9, 0],
                                                                           aligned_edge=DOWN)
            qd = DecimalNumber(quality(a, b, cc), num_decimal_places=2, font_size=30, color=GOLDN)
            qd.move_to([x, c[1] - 2.3, 0])
            tiles.append(VGroup(lab, tb, to, qd))
        rnote = Text("bar height = log, one scale for this row", font_size=18, color=GRAYN).move_to(c + P(0, -2.8))
        self.play(FadeOut(F15), FadeOut(cb), FadeOut(ob), FadeOut(note),
                  F14g.animate.scale(0.55).move_to(c + P(0, 3.0)),
                  *self.cap(f"{W[len(HITS)].capitalize()} hits, sorted by us. Coral bar: sum. Olive bar: radical."),
                  run_time=1.2)
        self.play(LaggedStart(*[AnimationGroup(FadeIn(t[0]), GrowFromEdge(t[1], DOWN), GrowFromEdge(t[2], DOWN),
                                               FadeIn(t[3])) for t in tiles], lag_ratio=0.2), FadeIn(rnote),
                  run_time=2.0)
        self.wait(1.0)
        a, b, cc = HITS_SORTED[0]
        ix = c[0] - 6.4
        plate = Rectangle(width=5.4, height=1.0).set_fill(C_BG, 0.9).set_stroke(GRAYN, 1, 0.5)
        plate.move_to(c + P(-3.9, -0.4))
        ib1 = hbar(K_INSET * math.log(cc), CORAL, 0.18).move_to([ix, c[1] - 0.35, 0], aligned_edge=LEFT)
        ib2 = hbar(K_INSET * math.log(radical(a * b * cc)), OLIVE, 0.18).move_to([ix, c[1] - 0.65, 0],
                                                                                aligned_edge=LEFT)
        inote = Text("inset, enlarged: same ratio", font_size=16, color=GRAYN).move_to(plate.get_top() + DOWN * 0.17)
        inset = VGroup(plate, ib1, ib2, inote)
        self.play(FadeIn(inset), run_time=0.5)
        self.zoom((ib1.get_right() + ib2.get_right()) / 2, 3, 2.0, dim=tiles[1:], to=0.15,
                  cap=f"{a} + {b} = {cc} barely qualifies: quality {quality(a, b, cc):.2f}, drawn true.")
        self.wait(1.0)
        self.cam(c, 10, -90, 1, 1.8, self.undim() + [FadeOut(inset)])
        a, b, cc = REYSSAT
        fb, fc = sorted(factorise(b).items()), sorted(factorise(cc).items())
        F16 = MT(str(a), "+", pow_tex(b), "=", pow_tex(cc), fs=60, cols={(0, 2, 4): CORAL}).move_to(c + P(0, 1.4))
        p16 = Rectangle(width=F16.width + 0.6, height=F16.height + 0.5).set_fill(C_BG, 0.9).set_stroke(width=0)
        p16.move_to(F16)
        self.play(FadeOut(F14g), FadeOut(rnote), *[t.animate.fade(0.75) for t in tiles[:4]], FadeIn(p16),
                  TransformFromCopy(tiles[4][0], F16),
                  *self.cap(f"{a} plus {W[fb[0][1]]} {fb[0][0]}s times {fb[1][0]} equals "
                            f"{W[fc[0][1]]} {fc[0][0]}s."), run_time=1.8)
        self.wait(1.6)
        self.zoom(F16[4], 2.5, 2.0, dim=list(F16[:4]),
                  cap=f"c is {W[fc[0][1]]} {fc[0][0]}s: a pure {ORD[fc[0][1]]} power.")
        self.wait(0.8)
        n = a * b * cc
        F17 = rad_line("\\operatorname{rad}(abc)", n, 52, joined=True).move_to(c + P(0, -0.6))
        p17 = Rectangle(width=F17.width + 0.6, height=F17.height + 0.4).set_fill(C_BG, 0.9).set_stroke(width=0)
        p17.move_to(F17)
        self.cam(c + P(0, 0.4), 10, -90, 1, 2.0,
                 self.undim() + [FadeIn(p17), Write(F17)] + [FadeOut(t) for t in tiles[:4]] + self.cap(
                     f"Only {W[len(factorise(n))]} primes survive: a {W[len(str(cc))]}-digit sum over a "
                     f"{W[len(str(radical(n)))]}-digit radical."))
        self.wait(1.2)
        ql = MT("q", "=", fs=44, color=GOLDN)
        qd = DecimalNumber(1, num_decimal_places=2, font_size=44, color=GOLDN)
        VGroup(ql, qd).arrange(RIGHT, buff=0.2).move_to(c + P(0, -1.6))
        self.play(FadeIn(ql), FadeIn(qd), *self.cap(
            f"Quality {quality(a, b, cc):.2f}: the highest known. No limit is proven."), run_time=0.7)
        self.play(ChangeDecimalToValue(qd, quality(a, b, cc)), run_time=1.6)
        self.wait(0.8)
        self.play(tiles[4][1].animate.set_stroke(C_TEXT, 2, 1), tiles[4][2].animate.set_stroke(C_TEXT, 2, 1),
                  *self.cap(f"A power, not a multiple: here c is about {round(cc / radical(n))} times rad."),
                  run_time=1.0)
        self.wait(3.0)

    # ------------------------------------------------------------------ ACT 5
    def act05(self):
        c = S[5]
        self.headline("Is there a ceiling?", 80, 1.5, 0.7)
        foot = VGroup(*[Square(0.8).set_stroke(GRAYN, 1, 0.5).move_to(c + P(1.5 * (i - 2), 0.5)) for i in range(5)])
        base = c + P(0, 2.5)
        topq = 2
        ruler = Line(base, base + OUT * S_Q * topq, color=GOLDN, stroke_width=4)
        ticks = VGroup()
        one = None
        for k in range(2 * topq + 1):
            qv = k / 2
            w = 0.3 if qv == 1 else 0.15
            ticks.add(Line(base + OUT * S_Q * qv + LEFT * w, base + OUT * S_Q * qv + RIGHT * w, color=GOLDN,
                           stroke_width=3))
            if qv == 1:
                one = MT(str(int(qv)), fs=30, color=GOLDN).move_to(base + OUT * S_Q * qv + RIGHT * 0.6)
        self.fly(c + P(0, 0, 1.6), 65, -60, 0.9, 3.6, [self.deck(c, True), foot, ruler, ticks])
        self.add_fixed_orientation_mobjects(one)
        F19 = MT("q", "=", "\\dfrac{\\log c}{\\log \\operatorname{rad}(abc)}", fs=38, cols={0: GOLDN})
        self.play(*self.card(F19), *self.cap("Each spark's height is its quality, on one ruler."), run_time=0.8)
        self.wait(1.4)
        sparks, groups = [], []
        for i, t in enumerate(HITS_SORTED):
            qv = quality(*t)
            p = c + P(1.5 * (i - 2), 0.5, S_Q * qv)
            sp = Dot3D(point=p, radius=0.09, color=CORAL)
            stem = Line(c + P(1.5 * (i - 2), 0.5, 0), p, color=GRAYN, stroke_width=1.5)
            lb = self.bb(DecimalNumber(qv, num_decimal_places=2, font_size=26, color=GOLDN)
                         .move_to(p + P(0.5, 0, 0.15)))
            sparks.append(sp)
            groups.append(AnimationGroup(FadeIn(stem), FadeIn(sp), FadeIn(lb)))
        self.play(LaggedStart(*groups, lag_ratio=0.1), run_time=2.0)
        self.wait(0.6)
        self.orbit(0.08)
        self.play(Indicate(ticks[2], color=C_TEXT, scale_factor=1.6),
                  *self.cap("The tick at 1: sum equals primes. Hits sit above it."), run_time=1.2)
        self.wait(2.0)
        self.play(LaggedStart(*[Indicate(s, scale_factor=1.6, color=CORAL) for s in sparks], lag_ratio=0.2),
                  *self.cap("We sorted these five. Quality does not rise with size in general."), run_time=2.0)
        self.wait(1.4)
        cz = c + P(0, 0.5, S_Q * CEIL_Q)
        plane = Square(6).set_stroke(width=0).set_fill(GRAYN, 0.1).move_to(cz)
        plane.set_shade_in_3d(True)
        dash = DashedVMobject(Square(6).move_to(cz), num_dashes=48).set_stroke(GRAYN, 2, 0.6)
        qm = self.bb(MT("?", fs=60, color=GRAYN).move_to(cz))
        sch = self.bb(Text("schematic", font_size=20, color=GRAYN).move_to(cz + P(2.2, -2.6, 0)))
        self.play(FadeIn(plane), FadeIn(dash), FadeIn(qm), FadeIn(sch),
                  *self.cap("Schematic: nobody has seen a ceiling from below."), run_time=1.2)
        self.wait(2.0)
        self.halt()
        self.cam(sparks[-1].get_center(), 65, None, 2, 2.0,
                 self.cap(f"The record: {quality(*REYSSAT):.2f}. Simply the largest anyone has found."))
        self.orbit(0.05)
        self.wait(1.0)
        self.halt()
        self.cam(c + P(0, 0, 1.6), 65, None, 0.9, 2.0)
        self.orbit(0.08)
        self.say("Five examples show no trend and no wall.", 2.0)
        self.wait(1.2)

    # ------------------------------------------------------------------ ACT 6
    def act06(self):
        c = S[6]
        self.headline("The conjecture: a sum cannot\noutrun its primes by much.", 64, 1.6, 0.7)
        self.halt()
        self.fly(c, 0, -90, 1, 3.4, [self.deck(c)])
        F20 = ineq("K", "^{1+\\varepsilon}", 84).move_to(c + P(0, 0.8))
        self.play(Write(F20), *self.cap("The sum is at most a constant times a power of rad."), run_time=2.0)
        self.wait(1.4)
        gl5 = glow(F20[5], SKY)
        self.tour(list(F20), [
            ([F20[0]], "c: the sum.", 2.5, 1.8, 1.2),
            ([F20[4]], "rad(abc): one copy of each prime, multiplied.", 2.5, 1.8, 1.4),
            ([F20[5]], "A little more than the first power: never exactly the first.", 3, 2.2, 1.6, [FadeIn(gl5)])])
        self.cam(c, 15, -90, 1, 2.2, self.undim() + [FadeOut(gl5)] + self.cap(
            "K: a fixed number that sets how much slack is allowed."))
        self.play(Indicate(F20[2], color=GOLDN, scale_factor=1.3), run_time=1.0)
        self.play(Indicate(F20[5][-1], color=SKY, scale_factor=1.5),
                  *self.cap("Epsilon cannot be zero: every fixed multiple of rad gets beaten."), run_time=1.2)
        self.wait(2.0)
        w = c + P(-3.2, -2.6)
        Lfull = S_TETHER * (1 + EPS_DEMO) * math.log(radical(math.prod(T189)))
        winch = VGroup(Circle(radius=0.3).set_stroke(GOLDN, 3).set_fill(GOLDN, 0.25),
                       MT("K", fs=28, color=GOLDN)).move_to(w)
        tether = Line(w + RIGHT * 0.3, w + RIGHT * (0.3 + 0.25 * Lfull), color=OLIVE, stroke_width=4)
        balloon = VGroup(Circle(radius=0.3).set_stroke(CORAL, 2).set_fill(CORAL, 0.5),
                         MT("c", fs=28, color=C_TEXT)).move_to(tether.get_end() + RIGHT * 0.3)
        sch = Text("schematic", font_size=20, color=GRAYN).move_to(c + P(3.6, -1.9))
        self.cam(None, 20, None, None, 1.0, [FadeIn(winch), FadeIn(tether), FadeIn(balloon), FadeIn(sch)]
                 + self.cap("Schematic: the sum is a balloon on a tether of primes."))
        self.wait(2.2)
        dx = 0.75 * Lfull
        self.play(tether.animate.put_start_and_end_on(tether.get_start(), tether.get_end() + RIGHT * dx),
                  balloon.animate.shift(RIGHT * dx),
                  *self.cap(f"Demo tether: power 1 + {EPS_DEMO}. The gold winch K adds fixed slack."), run_time=1.8)
        self.wait(2.4)

    # ------------------------------------------------------------------ ACT 7
    def act07(self):
        c = S[7]
        self.headline(f"{YEAR0}: the ceiling is conjectured.\nIts constant is never named.", 64, 1.7, 0.7)
        self.fly(c, 0, -90, 1, 3.0, [self.deck(c)])
        F21 = ineq("K_{\\varepsilon}", "^{1+\\varepsilon}", 84).move_to(c + P(0, 0.6))
        pre = MT("\\forall\\,\\varepsilon>0", "\\ \\exists\\,K_{\\varepsilon}", "\\ :", fs=44).move_to(c + P(0, 2.4))
        pre[0][1].set_color(SKY)
        pre[1][1].set_color(GOLDN)
        pre[1][2].set_color(SKY)
        self.play(Write(F21), *self.cap("For each epsilon, a constant exists. That is all it says."), run_time=1.6)
        self.play(FadeIn(pre), run_time=0.8)
        self.wait(1.2)
        self.zoom(pre[1], 2.5, 2.0, dim=[pre[0], pre[2], *F21], cap="Some constant exists. Nobody is told what it is.")
        self.wait(1.0)
        self.cam(c, 12, -90, 1, 1.8, self.undim())
        self.play(F21[2].animate.set_color(GRAYN), pre[1][1].animate.set_color(GRAYN),
                  *self.cap("K epsilon: unnamed, and allowed to depend on epsilon."), run_time=2.0)
        bl = self.blur(F21[2])
        self.play(FadeIn(bl), run_time=0.6)
        self.pulse(bl)
        self.wait(0.6)
        years = [YEAR0 + 10 * i for i in range(4)]
        tl = Line(c + P(-5, -2.0), c + P(5, -2.0), color=GRAYN, stroke_width=3)
        marks = []
        for i, y in enumerate(years):
            p = c + P(-5 + 10 * i / (len(years) - 1), -2.0)
            marks.append(VGroup(Line(p + UP * 0.15, p + DOWN * 0.15, color=GRAYN, stroke_width=3),
                                Text(str(y), font_size=28, color=GRAYN).move_to(p + DOWN * 0.45)))
        self.play(Create(tl), LaggedStart(*[FadeIn(m) for m in marks], lag_ratio=0.5), *self.cap(
            f"Masser and Oesterlé, {YEAR0}. {W[len(years)].capitalize()} decades of an unnamed constant."),
                  run_time=3.0)
        self.wait(1.0)
        self.say("Existence is not knowledge: one constant per epsilon, none written down.", 2.5)
        self.wait(1.2)

    # ------------------------------------------------------------------ ACT 8
    def act08(self):
        c = S[8]
        self.headline(f"Now one Lean file states it.\nAbout {W[round(len(LEAN_LINES), -1)]} lines.", 66, 1.6, 0.7)
        tab = self.tablet(lean_rows(1, 40), c[0] - 6.1, c[1] + 3.95, 0.09, 0.16, STATEMENT)
        self.fly(c, 0, -90, 1, 3.0, [self.deck(c)])
        self.play(FadeIn(tab["slab"]), LaggedStart(*[FadeIn(r) for r in tab["rowlist"]], lag_ratio=0.03),
                  *self.cap("Scaffolding in gray: the statement never uses it."), run_time=2.4)
        self.wait(1.4)
        y15 = tab["y"]["15"]
        nr = tk(tab, "15", "naturalRadical")
        self.cam(P(c[0] - 2.4, y15), 0, -90, 2.0, 2.2, [nr.animate.set_color(OLIVE)] + self.cap(
            f"Line {L15} defines naturalRadical: a product over the primes of m."))
        self.wait(1.0)
        F22 = MT("\\operatorname{rad}(m)", "=", "\\prod_{p \\mid m,\\ p\\ \\mathrm{prime}} p", fs=30, color=OLIVE)
        F22[1].set_color(C_TEXT)
        F22.scale_to_fit_width(1.6).move_to(P(c[0] + 0.25, y15))
        mp = tk(tab, "15", "m.primeFactors")
        self.play(ReplacementTransform(nr.copy(), F22[0], path_arc=-PI / 3), Write(F22[1]), Write(F22[2]),
                  mp.animate.set_color(OLIVE),
                  *self.cap("m.primeFactors is a set: each prime once. This is rad."), run_time=1.8)
        self.wait(1.6)
        self.cam(c, 0, -90, 1, 1.8, [F22.animate.scale(0.6).move_to(P(c[0] + 2.3, y15))])
        yb = tab["y"]["18b"]
        cx = c[0] - 2.7
        strip = Rectangle(width=6.6, height=1.15).set_fill(C_BG, 0.93).set_stroke(width=0)
        strip.move_to(P(cx + 0.1, yb - 0.68))
        F23 = MT("a>0", "\\to", "b>0", "\\to", "\\gcd(a,b)=1", "\\to", "a+b=c", "\\to", fs=30,
                 cols={(0, 2, 6): CORAL, 4: OLIVE})
        F23.scale_to_fit_width(4.2).move_to(P(cx, yb - 0.42))
        F24 = ineq("K", "^{1+\\varepsilon}", 34)
        F24.scale_to_fit_width(2.6).move_to(P(cx, yb - 0.9))
        self.cam(P(cx, yb - 0.3), 0, -90, 2.3, 1.8, [FadeIn(strip)])
        A = lambda name, k=0: tk(tab, "18a", name, k)
        stops = [
            ([A("∀ a b c : ℕ,")], [], None, 1.2, "The upside-down A reads: for every a, b and c."),
            ([A("0 < a")], [0], CORAL, 1.0, "a is a positive whole number."),
            ([A("0 < b")], [2], CORAL, 0.8, "So is b."),
            ([A("a.Coprime b")], [4], OLIVE, 1.4, "a.Coprime b: no prime in common. The olive rule again."),
            ([A("a + b = c")], [6], CORAL, 1.0, "And they add up to c."),
            ([A("→", k) for k in range(4)], [1, 3, 5, 7], None, 1.2,
             "Each arrow reads 'if... then'. If all four hold, then..."),
        ]
        for toks, parts, col, hold, text in stops:
            anims = [Indicate(t, color=GOLDN, scale_factor=1.25) if col is None else t.animate.set_color(col)
                     for t in toks]
            anims += [Write(F23[i]) for i in parts] + self.cap(text)
            x = cx + float(np.clip(VGroup(*toks).get_center()[0] - cx, -0.6, 0.6))
            self.cam(P(x, yb - 0.3), None, None, None, 0.9, anims)
            self.wait(hold)
        B = lambda name: tk(tab, "18b", name)
        self.play(B("(c : ℝ)").animate.set_color(CORAL), B("K").animate.set_color(GOLDN),
                  B("(naturalRadical (a * b * c) : ℝ)").animate.set_color(OLIVE),
                  B("(1 + ε)").animate.set_color(SKY), Write(F24),
                  *self.cap("The inequality, for one epsilon and one K."), run_time=1.8)
        self.wait(1.6)
        self.play(Indicate(tk(tab, "17", "Prop"), color=C_TEXT, scale_factor=1.5),
                  *self.cap("A Prop is a statement. It may be true or false."), run_time=1.2)
        self.wait(1.8)
        tws = [tk(tab, "28", "tower"), tk(tab, "30", "tower")]
        self.cam(c, 0, -90, 1, 2.2, [FadeOut(F23), FadeOut(F24), FadeOut(strip)] + self.cap(
            f"Lines {L28} to {L28 + 2} define 'tower'. Hold that thought."))
        self.play(*[t.animate.set_color(GOLDN) for t in tws], run_time=0.8)
        self.wait(0.6)
        tt = tk(tab, "40b", "tower 3 (12 * n + 90)")
        gt = glow(tt, GOLDN)
        cen = tt.get_center() + DOWN * 0.25
        self.cam(cen, 0, -90, 2.5, 3.0, [tt.animate.set_color(GOLDN), FadeIn(gt)] + self.cap(
            f"Line {L40} stops us: where K belongs, something explicit is written."))
        self.wait(1.0)
        F25 = MT("\\forall\\,n\\in\\mathbb{N}", "\\ :\\ ", "\\varepsilon", "=", "\\tfrac{1}{n+1}", ",\\ ", "K", "=",
                 f"\\operatorname{{tower}}\\,3\\,({TOP_A}n+{TOP_B})", fs=26, cols={(2, 4): SKY, (6, 8): GOLDN})
        F25[0][1].set_color(SKY)
        F25.scale_to_fit_width(5.0).move_to(P(cen[0], tab["y"]["40b"] - 0.45))
        self.play(Write(F25), *self.cap("The same line in ordinary notation."), run_time=1.4)
        self.wait(1.2)
        self.tour(list(F25), [
            ([F25[0]], "For every whole number n: 0, 1, 2, and so on.", 2.8, 1.4, 1.2,
             [Indicate(tk(tab, "40b", "∀ n : ℕ,"), color=C_TEXT)]),
            ([F25[4]], "Epsilon is one over n plus one: 1, a half, a third.", 2.8, 1.4, 1.4,
             [tk(tab, "40b", "(1 / (n + 1))").animate.set_color(SKY)]),
            ([F25[8]], f"Where K belongs, the file writes: tower 3 of {TOP_A}n + {TOP_B}.", 3, 1.6, 1.6,
             [Indicate(tt, color=C_TEXT, scale_factor=1.1)])])
        self.cam(c, 12, -90, 1, 2.4, self.undim() + self.cap("A def defines the claim. It does not prove it."))
        self.play(Indicate(tk(tab, "40a", "def"), color=C_TEXT, scale_factor=1.5), run_time=1.0)
        self.wait(1.0)

    # ------------------------------------------------------------------ ACT 9
    def act09(self):
        c = S[9]
        self.headline("What is a tower?", 84, 1.4, 0.7)
        mini = self.tablet(lean_rows(28, 30), c[0] - 3.2, c[1] + 3.0, 0.2, 0.42, STATEMENT, ncols=32)
        for lab in ("28", "30"):
            tk(mini, lab, "tower").set_color(GOLDN)
        minig = VGroup(mini["slab"], *mini["rowlist"])
        self.fly(c, 0, -90, 1, 3.0, [self.deck(c)])
        F26 = MT("\\operatorname{tower}\\,0\\,x", "=", "x", fs=64).move_to(c + P(0, 0.8))
        F26[0][:5].set_color(GOLDN)
        F26[0][-1].set_color(SKY)
        F26[2].set_color(SKY)
        self.play(FadeIn(minig), Write(F26), *self.cap("A tower of height zero is just x."), run_time=1.6)
        self.wait(1.6)
        F27 = f27(64).move_to(c + P(0, -1.4))
        self.play(Write(F27), *self.cap("One storey taller: 2 to the power of the tower so far."), run_time=1.6)
        self.wait(1.6)
        self.zoom(F27[2], 2.5, 2.2, dim=[F26, F27[0], F27[1]],
                  cap="The whole previous tower sits in the exponent of a new 2.")
        self.wait(1.2)
        self.cam(c, 0, -90, 1, 1.8, self.undim())
        xb = prism([0.6, 0.6, 0.6], SKY, c + P(0, 0, 0.3))
        self.cam(c + P(0, 0, 1.8), 62, -50, 0.95, 3.0, [FadeOut(F26), FadeOut(F27), FadeOut(minig), FadeIn(xb)]
                 + self.cap("Height zero: only the blue x."))
        cnts = [self.bb(MT(f"h = {k}", fs=36, color=GOLDN).move_to(c + P(2.6, 0, 0.8))) for k in range(4)]
        vals = []
        for s in ("x", "2^{x}", "2^{2^{x}}", "2^{2^{2^{x}}}"):
            m = MT(s, fs=40, color=GOLDN)
            sorted(m[0].submobjects, key=lambda g: g.get_center()[0])[-1].set_color(SKY)
            vals.append(self.bb(m.move_to(c + P(2.8, 0, 2.0))))
        self.play(*self.card(f27(34)), FadeIn(cnts[0]), FadeIn(vals[0]), run_time=0.8)
        self.orbit(0.09)
        self.wait(0.6)
        stack = [xb]
        for k in range(1, 4):
            sl = prism([2.2, 2.2, 1.1], GOLDN, c + P(-4.5, 0, 0.55))
            anims = [sl.animate.move_to(c + P(0, 0, 0.55))] + [m.animate.shift(OUT * 1.1) for m in stack]
            anims += [FadeOut(cnts[k - 1]), FadeIn(cnts[k]), FadeOut(vals[k - 1]), FadeIn(vals[k])]
            if k == 1:
                anims += self.cap("Each new 2 slides underneath and lifts everything above.")
            self.play(FadeIn(sl), run_time=0.3)
            self.play(*anims, run_time=1.4)
            self.wait(0.9)
            stack.append(sl)
        self.say("Not doubling: each storey is an exponential of the last.", 2.3)
        self.play(*self.card(f28(36)[0]), *self.cap("tower 3: three twos, stacked, with x on top."), run_time=0.8)
        self.wait(2.2)
        self.halt()
        F28, g = f28(88)
        F28.move_to(c)
        self.cam(c, 0, -90, 1, 2.8, [FadeOut(m, shift=IN) for m in stack] + [FadeOut(cnts[3]), FadeOut(vals[3])]
                 + self.uncard() + self.cap("The same tower, written flat."))
        self.play(Write(F28), run_time=1.2)
        self.wait(0.6)
        self.tour(g + [F28[0], F28[1]], [
            ([g[2], g[3]], "Start at the top: 2 to the x.", 3, 1.8, 1.4),
            ([g[1]], "Then 2 to that.", 3, 1.0, 1.2, None, [g[1], g[2], g[3]]),
            ([g[0]], "Then 2 to that. A tower is read from the top down.", 3, 1.0, 1.4, None, g)], to=0.3)
        self.cam(c, 12, -90, 1, 2.0, self.undim() + self.cap(f"Not {(2 ** 2) ** 2} to the x. Far, far larger."))
        self.wait(1.8)

    # ------------------------------------------------------------------ ACT 10
    def act10(self):
        c = S[10]
        self.headline("The new thing:\nthe constant is written down.", 68, 1.7, 0.7)
        self.fly(c, 0, -90, 1, 3.0, [self.deck(c)])
        F21b = ineq("K_{\\varepsilon}", "^{1+\\varepsilon}", 84, kcol=GRAYN).move_to(c + P(0, 1.4))
        self.play(FadeIn(F21b), *self.cap("Until now: some constant, gray and unnamed."), run_time=1.0)
        bl = self.blur(F21b[2])
        self.play(FadeIn(bl), run_time=0.5)
        self.pulse(bl)
        self.wait(1.5)
        F29 = ineq("K_{n}", "^{1+\\frac{1}{n+1}}", 84).move_to(c + P(0, 1.4))
        bl.clear_updaters()
        self.play(*[ReplacementTransform(F21b[i], F29[i]) for i in range(6)], FadeOut(bl, scale=0.6),
                  *self.cap("The gray K condenses into gold: K sub n has a formula."), run_time=3.0)
        g29 = glow(F29[2], GOLDN)
        self.play(FadeIn(g29), run_time=0.5)
        self.wait(0.7)
        self.zoom(F29[2], 2.5, 2.0, dim=[F29[i] for i in (0, 1, 3, 4, 5)],
                  cap="K sub n: no longer 'some constant'. It has a formula.")
        self.wait(1.2)
        self.cam(c + P(0, 0.6), 0, -90, 1, 1.6, self.undim())
        self.zoom(F29[5], 3, 2.0, dim=[F29[i] for i in range(5)] + [g29],
                  cap="The power is now 1 plus one over n plus one.")
        self.wait(1.2)
        self.cam(c, 0, -90, 1, 1.8, self.undim())
        F30, g30 = tower_mt("K_{n}", f"{TOP_A}n+{TOP_B}", 84)
        F30.move_to(c + P(0, -1.6))
        link = Line(F29[2].get_bottom() + DOWN * 0.1, F30[0].get_top() + UP * 0.1, color=GOLDN, stroke_width=1.5)
        self.play(Create(link), Write(F30), *self.cap(f"Three stacked twos, with {TOP_A}n + {TOP_B} on top."),
                  run_time=1.8)
        self.wait(1.6)
        self.tour(g30 + [F30[0], F30[1]] + list(F29), [
            (g30[0:3], "Three twos: a tower of height 3.", 2.5, 2.2, 1.4),
            (g30[3:], f"{TOP_A}n + {TOP_B} is only the summit, not the constant.", 3, 1.6, 1.6)])
        self.cam(c, 15, -90, 1, 2.2, self.undim() + self.cap(
            f"The file gives no reason for the {TOP_A} or the {TOP_B}."))
        self.wait(1.0)
        self.say("This is the claim. Not yet the proof.", 2.1)
        self.wait(1.0)

    # ------------------------------------------------------------------ ACT 11
    def act11(self):
        c = S[11]
        self.headline("One dial, n, sets both\nthe power and the tower.", 66, 1.6, 0.7)
        self.fly(c, 20, -90, 1, 3.0, [self.deck(c)])
        dc = c + P(-3.6, -0.6)
        ang = lambda n: (150 - 60 * n) * DEGREES
        u = lambda n: np.array([math.cos(ang(n)), math.sin(ang(n)), 0.0])
        dial = VGroup(Circle(radius=1.1).set_stroke(SKY, 3).move_to(dc))
        for n in range(3):
            dial.add(Line(dc + u(n) * 0.95, dc + u(n) * 1.25, color=SKY, stroke_width=3),
                     MT(str(n), fs=30, color=SKY).move_to(dc + u(n) * 1.6))
        dial.add(MT("n", fs=36, color=SKY).move_to(dc + DOWN * 0.5))
        ptr = Line(dc, dc + u(0) * 0.85, color=C_TEXT, stroke_width=4)
        F31a = MT("\\varepsilon", "=", "\\tfrac{1}{n+1}", fs=44, cols={(0, 2): SKY}).move_to(c + P(-2.6, 2.4))
        F31b = tower_mt("K_{n}", f"{TOP_A}n+{TOP_B}", 44)[0].move_to(c + P(2.6, 2.4))

        def rd(n):
            return MT("\\operatorname{rad}(abc)", "^{" + frac_tex(1 + eps(n)) + "}", fs=56,
                      cols={0: OLIVE, 1: SKY}).move_to(c + P(0, 0.2))

        def schem(n):
            s = (1.6 + 0.35 * n) / 4
            base = c + P(3.8, -1.7)
            g = VGroup(*[Square(s).set_stroke(GOLDN, 2).set_fill(GOLDN, 0.35).move_to(base + UP * (s * (j + 0.5)))
                         for j in range(3)])
            g.add(MT(str(top(n)), fs=30, color=SKY).move_to(base + UP * (3 * s + 0.3)))
            return g

        read, twr = rd(0), schem(0)
        schl = Text("schematic", font_size=18, color=GRAYN).move_to(c + P(3.8, -1.95))
        self.play(FadeIn(dial), FadeIn(ptr), Write(F31a), Write(F31b), FadeIn(read), FadeIn(twr), FadeIn(schl),
                  *self.cap("Turn n up: the power tightens, the summit climbs."), run_time=1.8)
        self.wait(2.0)
        for n in range(3):
            text = f"n = {n}: power {FW[1 + eps(n)]}, summit {top(n)}."
            if n == 0:
                self.play(Indicate(read, color=SKY), Indicate(twr[-1], color=SKY), *self.cap(text), run_time=1.4)
            else:
                self.play(Rotate(ptr, -60 * DEGREES, about_point=dc), Transform(read, rd(n)),
                          Transform(twr, schem(n)), *self.cap(text), run_time=1.4)
            self.wait(1.3)
        self.say("A trade: a tighter power, paid for with a far larger constant.", 2.5)
        self.headline("Every epsilon above zero is covered.", 64, 1.5, 0.7,
                      behind=[dial, ptr, F31a, F31b, read, twr, schl])
        L = 10
        X = lambda e: P(c[0] - L / 2 + L * float(e), c[1])
        line = Line(X(0), X(1), color=SKY, stroke_width=3)
        marks = VGroup(*[Line(X(eps(n)) + DOWN * 0.18, X(eps(n)) + UP * 0.18, color=SKY, stroke_width=3)
                         for n in range(12)])
        labs = VGroup(*[MT(frac_tex(eps(n)), fs=30, color=SKY).next_to(marks[n], UP, buff=0.15) for n in range(4)],
                      MT(str(0), fs=30, color=GRAYN).next_to(X(0), DOWN, buff=0.3),
                      MT("\\cdots", fs=30, color=SKY).move_to(X(eps(11) / 2) + DOWN * 0.5))
        self.cam(None, 0, None, None, 0.8, [Create(line)] + self.cap(
            "Any epsilon > 0 is covered: pick n with 1/(n+1) below it."))
        self.play(LaggedStart(*[Create(m) for m in marks], lag_ratio=0.1), FadeIn(labs), run_time=1.6)
        self.wait(1.2)
        e = EPS_ASK
        nn = n_for(e)
        assert eps(nn) <= e and (nn == 0 or eps(nn - 1) > e)
        arr = Arrow(X(e) + UP * 1.6, X(e) + UP * 0.05, color=C_TEXT, buff=0)
        arl = MT(f"\\varepsilon={float(e)}", fs=30).next_to(arr, UP, buff=0.1)
        br = Line(X(eps(nn)) + DOWN * 0.4, X(e) + DOWN * 0.4, color=SKY, stroke_width=4)
        self.play(GrowArrow(arr), FadeIn(arl),
                  *self.cap(f"Epsilon {float(e)} is covered by the mark at {FW[eps(nn)]}."), run_time=1.0)
        self.play(marks[nn].animate.set_color(GOLDN).scale(1.8), Create(br), run_time=1.2)
        self.wait(1.2)
        self.headline("Take the simplest case: n = 0.", 68, 1.4, 0.7, behind=[line, marks, labs, arr, arl, br])
        E0 = frac_tex(1 + eps(0))
        F33 = ineq("K_{0}", "^{" + E0 + "}", 84).move_to(c + P(0, 1.0))
        g33 = glow(F33[2], GOLDN)
        self.play(Write(F33), *self.cap(f"At n = 0 the power is exactly {E0}: the radical squared."), run_time=1.6)
        self.play(FadeIn(g33), run_time=0.5)
        self.wait(1.2)
        self.zoom(F33[2], 2.5, 2.0, dim=[F33[i] for i in (0, 1, 3, 4, 5)],
                  cap="K zero: the constant when the dial sits at 0.")
        self.wait(1.0)
        self.cam(c, 0, -90, 1, 1.8, self.undim())
        F34, g34 = tower_mt("K_{0}", str(top(0)), 96)
        F34.move_to(c + P(0, -1.3))
        link = Line(F33[2].get_bottom() + DOWN * 0.1, F34[0].get_top() + UP * 0.1, color=GOLDN, stroke_width=1.5)
        self.play(Create(link), Write(F34),
                  *self.cap(f"{W[3].capitalize()} twos, and on top of them, {top(0)}."), run_time=1.6)
        self.wait(1.6)
        self.say("Even this n = 0 case has no public proof.", 2.3)
        self.wait(1.0)
        self.F34, self.g34 = F34, g34

    # ------------------------------------------------------------------ ACT 12
    def act12(self):
        c = S[12]
        F35, g = self.F34, self.g34
        self.headline("Step inside the constant.", 80, 1.6, 0.8)
        gone = self.leaving(keep=[F35])
        self._base = {}
        self.add(self.deck(c))
        self.cam(c, 0, -90, 1, 3.4, [FadeOut(m) for m in gone] + [F35.animate.scale(110 / 96).move_to(c)])
        K = F35[0]
        lp = K.get_left()
        wedge = Polygon(lp, F35[2].get_corner(UR) + P(0.3, 0.3), F35[2].get_corner(DR) + P(0.3, -0.3))
        wedge.set_stroke(width=0).set_fill(C_TEXT, 0.12)
        self.play(Rotate(K, 70 * DEGREES, axis=UP, about_point=lp), FadeIn(wedge),
                  *self.cap("K zero opens like a door onto its definition."), run_time=1.1)
        self.play(Rotate(K, -70 * DEGREES, axis=UP, about_point=lp), FadeOut(wedge), run_time=1.1)
        self.wait(1.0)
        self.say(f"{W[3].capitalize()} twos, and on top of them, {top(0)}.")
        glows = VGroup(*[glow(x, GOLDN) for x in g[:3]])
        self.cam(g[0].get_center(), 0, -90, 3, 6.5, self.dim(F35[0], F35[1], to=0.15) + [FadeIn(glows)])
        self.wait(1.6)
        summit = VGroup(*g[3:])
        glow90 = glow(summit, SKY)
        climb = [(g[0], 1.2, 1.2, f"{W[1].capitalize()} two passed: h = 1."),
                 (g[1], 2.2, 1.2, f"{W[2].capitalize()} twos: h = 2."),
                 (g[2], 2.2, 1.4, f"{W[3].capitalize()} twos: h = 3. The same counter as before."),
                 (summit, 2.6, 1.6, f"It all rests on {top(0)}.")]
        cnt = None
        for k, (tgt, rt, hold, text) in enumerate(climb):
            anims = self.cap(text)
            if cnt is not None:
                anims.append(FadeOut(cnt))
                cnt = None
            if k < 3:
                cnt = MT(f"h = {k + 1}", fs=22, color=GOLDN).next_to(tgt, DR, buff=0.08)
                anims.append(FadeIn(cnt))
            else:
                anims.append(FadeIn(glow90))
            self.cam(tgt.get_center(), 0, -90, 3, rt, anims)
            self.wait(hold)
        self.wait(1.6)
        self.say(f"The file does not tell us why {top(0)}.", 2.3)
        self.play(glow90.animate(rate_func=there_and_back).set_stroke(opacity=0.6), run_time=1.4)
        self.cam(c, 0, -90, 1, 5.0, self.undim() + self.cap(
            f"The camera climbed up. The arithmetic runs down, from the {top(0)}."))
        self.wait(0.4)
        slabs = [prism([2.4, 2.4, 2.2], GOLDN, c + P(0, 0, 1.1 + 2.2 * i)) for i in range(3)]
        blk = prism([0.6, 0.6, 0.5], SKY, c + P(0, 0, 6.85))
        sch = self.bb(Text("schematic: not to scale, nothing could be", font_size=22, color=GRAYN)
                      .move_to(c + P(0, -2.6, 0.1)))
        self.cam(c + P(0, 0, 3.2), 65, -55, 0.8, 4.0,
                 [GrowFromPoint(s, x.get_center()) for s, x in zip(slabs, g[:3])]
                 + [GrowFromPoint(blk, summit.get_center()), FadeOut(F35), FadeOut(glows), FadeOut(glow90),
                    FadeIn(sch)])
        self.play(*self.card(tower_mt("K_{0}", str(top(0)), 38)[0]),
                  *self.cap(f"Three storeys of twos, and a small blue {top(0)} on the summit."), run_time=0.8)
        self.wait(2.2)
        self.orbit(0.08)
        self.play(Indicate(slabs[2], color=GOLDN, scale_factor=1.05), Indicate(blk, color=SKY, scale_factor=1.3),
                  *self.cap(f"Storeys are numbered from the top: storey one is 2 to the {top(0)}."), run_time=1.4)
        self.wait(2.6)
        self.play(Indicate(sch, color=C_TEXT, scale_factor=1.15),
                  *self.cap("Schematic: not to scale. Nothing could be."), run_time=1.2)
        self.wait(3.2)

    # ------------------------------------------------------------------ ACT 13
    def act13(self):
        c = S[13]
        self.headline("Storey one: the last number\nwe can still write.", 66, 1.6, 0.7)
        self.halt()
        slab = prism([1.2, 1.2, 1.1], GOLDN, c + P(-6.6, -1, 0.55))
        blk = prism([0.4, 0.4, 0.35], SKY, c + P(-6.6, -1, 1.275))
        run = Rectangle(width=12.2, height=0.9).set_fill(C_BG, 0.9).set_stroke(GRAYN, 1, 0.3)
        run.move_to(c + P(0, -1, -0.01))
        run.set_shade_in_3d(True)
        self.fly(c + P(0, 0, 0.8), 60, -70, 0.9, 3.6, [self.deck(c), run, slab, blk])
        self.play(*self.card(MT("2", f"^{{{top(0)}}}", fs=44, cols={0: GOLDN, 1: SKY})),
                  *self.cap(f"Storey one: 2 multiplied by itself {top(0)} times."), run_time=0.8)
        self.wait(1.8)
        dcol = interpolate_color(ManimColor(C_TEXT), ManimColor(GOLDN), 0.15)
        pitch = 11.5 / len(S90)
        DG = VGroup(*[Text(ch, font_size=44, color=dcol).move_to(c + P((i - (len(S90) - 1) / 2) * pitch, -1))
                      for i, ch in enumerate(S90)])
        self.play(LaggedStart(*[FadeIn(d, shift=OUT * 0.3) for d in DG], lag_ratio=0.08), run_time=3.4)
        self.orbit(0.1)
        self.say("Every digit comes from exact whole-number arithmetic.", 2.9)
        self.halt()
        self.cam(c + P(0, -1), 0, -90, 1, 2.8, self.uncard())
        third = len(S90) // 3
        for (lo, hi), text, hold in [
            ((0, third + 1), f"Read it from the left: about {S90[0]}.{S90[1]} {BIGNAME[len(S90) - 1]}.", 1.4),
            ((third, 2 * third + 1), "No rounding anywhere along this row.", 1.2),
            ((2 * third, len(S90)), "The last level of K zero that can be written out.", 1.4)]:
            self.cam(DG[lo:hi].get_center(), 0, -90, 2, 2.0, self.cap(text))
            self.wait(hold)
        brc = Brace(DG, DOWN, color=GRAYN)
        brl = Text(f"{len(S90)} digits", font_size=28, color=GRAYN).next_to(brc, DOWN, buff=0.15)
        self.cam(c + P(0, -1), 0, -90, 1, 2.0, [FadeIn(brc), FadeIn(brl)] + self.cap(
            f"A {len(S90)}-digit number you can still read."))
        self.wait(1.0)
        r1 = round(math.log10(2), 1)
        chk = MT(f"{r1}", "\\times", str(top(0)), "\\approx", f"{round(r1 * top(0))}", "\\ \\Rightarrow\\ ",
                 f"{len(S90)}", "\\text{ digits}", fs=36, cols={0: SKY, 2: SKY}).move_to(c + P(0.6, -3.1))
        mini = VGroup(Rectangle(width=2, height=0.12).set_fill(GOLDN, 0.6).set_stroke(GOLDN, 1),
                      *[Line(P(-1 + 0.2 * k, -0.12), P(-1 + 0.2 * k, 0.12), color=C_TEXT, stroke_width=1.5)
                        for k in range(11)]).move_to(c + P(-4.6, -3.1))
        self.play(Write(chk), FadeIn(mini), *self.cap(
            f"Ruler check: {r1} times {top(0)} is about {round(r1 * top(0))}, so {len(S90)} digits."), run_time=1.4)
        self.wait(2.2)
        grp = VGroup(DG, brc, brl)
        self.play(grp.animate.shift(LEFT * 0.3), *self.cap("And this is only the exponent of the next storey."),
                  run_time=1.0)
        self.play(Rotate(grp, 8 * DEGREES, axis=RIGHT), run_time=1.0)
        self.wait(2.0)

    # ------------------------------------------------------------------ ACT 14
    def act14(self):
        c = S[14]
        self.headline("Storey two cannot be written.\nOnly its length can.", 66, 1.6, 0.7)
        s1 = prism([2.2, 2.2, 2.2], GOLDN, c + P(0, 0, 1.1))
        s2 = prism([2.2, 2.2, 2.2], GOLDN, c + P(0, 0, 3.3))
        blk = prism([0.6, 0.6, 0.5], SKY, c + P(0, 0, 4.65))
        NT = 120
        rib = VGroup(*[Rectangle(width=0.05, height=0.3).set_stroke(width=0).set_fill(GRAYN, 0.8 * (1 - i / NT))
                       .move_to(c + P(1.2 + 0.1 * i, 0)) for i in range(NT)])
        rng = random.Random(7)
        stars = VGroup(*[Dot(c + P(rng.uniform(-5, 7), rng.uniform(-3, 3), rng.uniform(0.5, 6)), radius=0.025,
                             color=GRAYN, fill_opacity=0.3) for _ in range(150)])
        self.fly(c + P(0, 0, 1.6), 62, -110, 0.85, 3.6, [self.deck(c, True), rib, s1, s2, blk])
        sch = Text("schematic", font_size=20, color=GRAYN).move_to(c + P(3, -0.8, 0.1))
        self.add_fixed_orientation_mobjects(sch)
        F37 = MT("\\#\\text{digits}\\left(2^{2^{" + str(top(0)) + "}}\\right)", "\\approx", DIG_STR, fs=36)
        self.play(*self.card(F37), *self.cap(f"Storey two: 2 raised to that {len(S90)}-digit number."),
                  run_time=0.8)
        self.wait(2.2)
        self.orbit(0.08)
        self.play(LaggedStart(*[Indicate(t, scale_factor=1.6, color=C_TEXT) for t in rib[::4]], lag_ratio=0.05),
                  *self.cap(f"Just writing it would take about {DIG_CAP} digits."), run_time=2.4)
        self.wait(1.2)
        self.play(Indicate(F37[2], color=GOLDN), *self.cap("That is its length, not the number itself."),
                  run_time=1.2)
        self.wait(1.8)
        assert D1_E > STARS_EXP
        self.play(FadeIn(stars), *self.cap("More digits than the estimated stars in the observable universe."),
                  run_time=1.2)
        self.wait(3.2)
        self.headline("One storey higher: K itself.", 70, 1.4, 0.7)
        s3 = prism([2.2, 2.2, 2.2], GOLDN, c + P(-5, 0, 1.1))
        self.play(FadeIn(s3), run_time=0.3)
        self.halt()
        self.cam(c + P(0, 0, 3.0), None, None, 0.7, 2.2,
                 [s3.animate.move_to(c + P(0, 0, 1.1))] + [m.animate.shift(OUT * 2.2) for m in (s1, s2, blk)]
                 + [FadeOut(rib), FadeOut(stars), FadeOut(sch)] + self.cap("We cannot write K zero."))
        self.orbit(0.08)
        self.wait(0.9)
        l1 = MT("K_{0}", "=", tw(str(top(0))), "\\text{ : cannot be written}", fs=32, cols={0: GOLDN, 2: GOLDN})
        l2 = MT("\\text{its digit count has}", "\\ \\approx " + DIG_STR + "\\ ", "\\text{digits}", fs=32)
        self.play(*self.card(VGroup(l1, l2).arrange(DOWN, buff=0.2)), *self.cap(
            f"Even its digit count is unwritable: that count has {DIG_CAP} digits."), run_time=0.9)
        self.wait(3.5)
        assert D2 - 1 > ATOMS_EXP
        self.say(f"About 10^{ATOMS_EXP} atoms exist: far too few to write K zero's digits.", 3.3)
        self.wait(1.4)

    # ------------------------------------------------------------------ ACT 15
    def act15(self):
        c = S[15]
        self.headline("Where do real triples\nsit beside K?", 68, 1.6, 0.7)
        H = S_H * top(0)
        axis = Line(c, c + OUT * H, color=GRAYN, stroke_width=3)
        ticks = VGroup(*[Line(c + OUT * S_H * v + LEFT * 0.15, c + OUT * S_H * v + RIGHT * 0.15, color=GRAYN,
                              stroke_width=2) for v in range(0, top(0) + 1, 10)])
        plane = Square(5).set_stroke(GOLDN, 2, 0.8).set_fill(GOLDN, 0.25).move_to(c + OUT * H)
        plane.set_shade_in_3d(True)
        cs = sorted(t[2] for t in HITS)
        sparks = [Dot3D(point=c + P(0.6 + 0.4 * i, 0, S_H * hgt(v)), radius=0.03, color=CORAL)
                  for i, v in enumerate(cs)]
        self.halt()
        self.fly(c + P(0, 0, 3.6), 70, -60, 0.75, 3.8, [self.deck(c, True), axis, ticks, plane, *sparks])
        tl = [self.bb(MT(str(v), fs=22, color=GRAYN).move_to(c + OUT * S_H * v + LEFT * 0.5))
              for v in range(0, top(0) + 1, 30)]
        nm = self.bb(Text("log2 log2 log2 scale", font_size=22, color=GRAYN).move_to(c + P(-2.4, 0, H / 2)))
        k90 = self.bb(MT(str(top(0)), fs=34, color=SKY).move_to(c + P(2.9, 0, H)))
        F39 = MT("h(x)", "=", "\\log_2\\log_2\\log_2", "x", ",\\quad", f"h(K_{{0}})={top(0)}", fs=36,
                 cols={(0, 2, 5): GOLDN, 3: CORAL})
        F39[5][-len(str(top(0))):].set_color(SKY)
        self.play(*[FadeIn(m) for m in tl + [nm, k90]], *self.card(F39),
                  *self.cap(f"On a log-log-log scale, K zero sits at height {top(0)} exactly."), run_time=1.0)
        self.wait(2.4)
        self.orbit(0.07)
        self.play(Indicate(F39[2], color=C_TEXT), *self.cap("Each log undoes one storey of the tower."),
                  run_time=1.2)
        self.wait(2.0)
        self.halt()
        self.cam(c + P(1.4, 0, 0.15), 70, None, 3, 3.0,
                 self.cap("Small but not zero: their true heights on this scale."))
        lo = self.bb(MT(f"{hgt(cs[0]):.1f}", fs=22, color=CORAL).move_to(sparks[0].get_center() + P(-0.3, 0, 0.1)))
        hi = self.bb(MT(f"{hgt(cs[-1]):.1f}", fs=22, color=CORAL).move_to(sparks[-1].get_center() + P(0.3, 0, 0.1)))
        self.play(FadeIn(lo), FadeIn(hi), run_time=0.6)
        self.orbit(0.05)
        self.wait(1.6)
        self.halt()
        pct = round(100 * hgt(REYSSAT[2]) / top(0))
        self.cam(c + P(0, 0, 3.6), 70, None, 0.75, 5.0, [FadeOut(lo), FadeOut(hi)] + self.cap(
            f"On a log-log-log scale, the record triple reaches about {pct} percent up."))
        self.orbit(0.07)
        self.wait(0.4)
        band = Rectangle(width=2.3, height=0.35).set_stroke(CORAL, 2)
        band.rotate(PI / 2, axis=RIGHT).move_to(c + P(1.4, 0, 0.12))
        self.play(Create(band), *self.cap(
            "Every triple ever computed lives down here. The claim is about everything above."), run_time=1.2)
        self.wait(2.8)
        F40 = MT("c", "\\le", "K_{0}", "\\ \\Longrightarrow\\ ", "c", "\\le", "K_{0}", "\\cdot",
                 "\\operatorname{rad}(abc)^{" + frac_tex(1 + eps(0)) + "}", fs=28,
                 cols={(0, 4): CORAL, (2, 6): GOLDN, 8: OLIVE})
        self.play(*self.card(F40), *self.cap(
            "Below K the inequality is automatic. No computer check can confirm or refute it."), run_time=1.0)
        self.wait(3.4)
        self.play(plane.animate(rate_func=there_and_back).set_fill(opacity=0.5),
                  *self.cap("Evidence here can only be a proof."), run_time=1.4)
        self.wait(1.4)
        assert all(quality(*t) < 1 + eps(0) for t in HITS)
        self.play(LaggedStart(*[Indicate(s, scale_factor=2, color=CORAL) for s in sparks], lag_ratio=0.2),
                  *self.cap(f"Among known examples, none has q of {frac_tex(1 + eps(0))} or more."), run_time=1.6)
        self.wait(2.6)

    # ------------------------------------------------------------------ ACT 16
    def act16(self):
        c = S[16]
        self.headline("The theorem ends\nwith one word: sorry.", 70, 1.7, 0.8)
        self.halt()
        rows = lean_rows(38, 51)
        i46 = [r[0] for r in rows].index("46")
        tab = self.tablet(rows, c[0] - 6.55, c[1] + i46 * 0.42, 0.135, 0.42, {40})
        tk(tab, "40b", "tower 3 (12 * n + 90)").set_color(GOLDN)
        self.fly(c, 0, -90, 1, 3.4, [self.deck(c)])
        self.play(FadeIn(tab["slab"]), *[FadeIn(r) for r in tab["rowlist"]],
                  *self.cap(f"Line {L49}: theorem, then the claim, then the proof slot."), run_time=1.2)
        for ln in ("46", "47", "49"):
            self.play(*[m.animate.set_color(GRAYN if t == "sorry" else C_TEXT).set_opacity(1)
                        for t, m in tab["toks"][ln]], run_time=0.5)
        self.wait(1.3)
        sorry = tk(tab, "49", "sorry")
        others = [r for lab, r in tab["rows"].items() if lab != "49"]
        others += [m for t, m in tab["toks"]["49"] if t != "sorry"]
        self.zoom(sorry, 3, 4.0, dim=others, cap="sorry: Lean's word for a proof not supplied.",
                  extra=[sorry.animate.set_color(C_TEXT)])
        self.wait(1.9)
        self.say("Not an apology, not an error: a marked gap.", 2.3)
        self.cam(c, 0, -90, 1, 2.6, self.undim() + self.cap(
            "The theorem's last word. Lean checks a statement's grammar, not its truth."))
        self.wait(1.2)
        box = Rectangle(width=4, height=2.4).set_stroke(GRAYN, 1.5).move_to(c + P(4, -1))
        blab = Text("proof goes here", font_size=20, color=GRAYN).move_to(box.get_top() + DOWN * 0.3)
        ln = Line(sorry.get_right() + RIGHT * 0.1, box.get_left(), color=GRAYN, stroke_width=1.5)
        self.cam(None, 12, None, None, 1.0, [Create(box), FadeIn(blab), Create(ln)] + self.cap(
            "The proof goes here. In this file, the frame stays empty."))
        self.wait(4.0)

    # ------------------------------------------------------------------ ACT 17
    def act17(self):
        c = S[17]
        self.headline("Stated is not proved.\nProved is not verified.", 70, 1.7, 0.7)
        self.fly(c + P(0, 0, 0.8), 58, -90, 0.8, 3.8, [self.deck(c, True, r=7.5)])
        dim_t = []
        for cnt, r in zip(COUNTS, RADII):
            for th in np.linspace(20 * DEGREES, 160 * DEGREES, cnt):
                t = prism([0.5, 0.08, 0.75], GRAYN, ORIGIN, 0.5)
                t.rotate(th + PI / 2, axis=OUT)
                t.move_to(c + P(r * math.cos(th), r * math.sin(th), 0.375))
                dim_t.append(t)
        lit = prism([0.9, 0.1, 1.3], DECKC, c + P(0, -1.6, 0.65), 0.95)
        lit.set_stroke(GOLDN, 2, 1)
        lines = VGroup(*[Line(c + P(-0.3, -1.66, 0.3 + 0.18 * j), c + P(0.3, -1.66, 0.3 + 0.18 * j), color=C_TEXT,
                              stroke_width=1.5) for j in range(5)])
        tablets = dim_t + [lit]
        assert len(tablets) == N_FILES
        self.play(LaggedStart(*[FadeIn(t) for t in tablets], lag_ratio=0.04), run_time=3.0)
        F42 = self.bb(MT("1", "\\ \\text{of}\\ ", str(len(tablets)), fs=30, cols={0: GOLDN})
                      .move_to(c + P(1.3, -1.6, 1.0)))
        self.play(FadeIn(lines), FadeIn(F42), *self.cap(
            f"One file of {len(tablets)} was read here. {W[len(tablets) - 1].capitalize()} stay closed."),
                  run_time=0.7)
        self.orbit(0.08)
        self.wait(1.2)
        prov = VGroup(
            Text(f"As reported: {N_FILES} statement files (statements_only.tar.gz),", font_size=22, color=C_TEXT),
            Text("posted Dec 7 2026 by Levent Alpoge with an unnamed colleague;", font_size=22, color=C_TEXT),
            Text("heavy use of Claude; proofs announced, not public.", font_size=22, color=C_TEXT),
        ).arrange(DOWN, buff=0.12)
        self.play(*self.card(prov), FadeOut(F42),
                  *self.cap("Reported, not checked by this film: where the files came from."), run_time=1.0)
        self.wait(4.0)
        rungs = VGroup(Text("STATED", font_size=30, color=C_TEXT),
                       Line(LEFT * 0.3, RIGHT * 0.3, color=GRAYN, stroke_width=1.5),
                       Text("PROVED", font_size=30, color=GRAYN).set_opacity(0.4),
                       Line(LEFT * 0.3, RIGHT * 0.3, color=GRAYN, stroke_width=1.5),
                       Text("VERIFIED", font_size=30, color=GRAYN).set_opacity(0.4)).arrange(RIGHT, buff=0.4)
        ann = Text("announced", font_size=18, color=GOLDN).next_to(rungs[0], DOWN, buff=0.12)
        self.play(*self.card(VGroup(rungs, ann)), *self.cap(
            "Stated: lit. Proved and verified: dark, until proofs are public and checked."), run_time=1.0)
        self.wait(3.4)
        self.play(Indicate(lit, color=GOLDN, scale_factor=1.1),
                  *self.cap("Lean can check the grammar of the claim. Not its truth."), run_time=1.2)
        self.wait(2.0)
        self.play(LaggedStart(*[Indicate(t, scale_factor=1.15, color=GRAYN) for t in dim_t], lag_ratio=0.03),
                  *self.cap("Written in Lean does not mean verified by Lean."), run_time=2.0)
        self.wait(2.2)

    # ------------------------------------------------------------------ ACT 18
    def act18(self):
        c = S[18]
        self.headline("What is claimed, in one line.", 72, 1.5, 0.7)
        self.halt()
        self.fly(c, 0, -90, 1, 3.4, [self.deck(c)])
        E0 = frac_tex(1 + eps(0))
        F43 = MT("c", "\\le", tw(str(top(0))), "\\cdot", "\\operatorname{rad}(abc)", "^{" + E0 + "}", fs=104,
                 cols={0: CORAL, 4: OLIVE, 5: SKY}).move_to(c + P(0, 0.8))
        g = sorted(F43[2].submobjects, key=lambda x: x.get_center()[0])
        assert len(g) == 3 + len(str(top(0)))
        for x in g[:3]:
            x.set_color(GOLDN)
        for x in g[3:]:
            x.set_color(SKY)
        summit = VGroup(*g[3:])
        status = VGroup(Text("Stated in Lean.", font_size=34, color=GRAYN),
                        Text("Announced, not yet public.", font_size=34, color=GRAYN)).arrange(DOWN, buff=0.15)
        status.move_to(c + P(0, -1.6))
        self.play(Write(F43), *self.cap("The shape: the sum cannot outrun its primes by much."), run_time=2.6)
        gg = VGroup(*[glow(x, GOLDN) for x in g[:3]])
        g90 = VGroup(summit.copy().set_fill(opacity=0).set_stroke(SKY, 6, 0.25))
        self.play(FadeIn(status), FadeIn(gg), FadeIn(g90), run_time=0.8)
        self.wait(1.6)
        self.say("The new thing: the constant is written down.")
        self.play(gg.animate(rate_func=there_and_back).set_stroke(opacity=0.6), run_time=1.4)
        self.wait(1.3)
        self.say("The status: stated in Lean, not yet proved in public.")
        self.play(status.animate(rate_func=there_and_back).set_color(C_TEXT), run_time=1.4)
        self.wait(1.3)
        self.zoom(summit, 2.5, 2.6, dim=[F43[i] for i in (0, 1, 3, 4, 5)] + g[:3] + [status, gg], to=0.3,
                  cap=f"It still rests on {top(0)}, and nobody has said why.")
        self.wait(1.0)
        self.cam(c, 10, -90, 1, 3.0, self.undim() + self.cap("One member of a family over n, not the whole claim."))
        self.wait(1.0)
        self.say("This film shows what is claimed. It does not show that it holds.", 3.7)
        self.wait(1.6)
        last = [FadeOut(m) for m in self.leaving()]
        if self.cap_mob is not None:
            last.append(FadeOut(self.cap_mob))
            self.cap_mob = None
        self.play(*last, run_time=1.6)
        self.wait(0.6)
