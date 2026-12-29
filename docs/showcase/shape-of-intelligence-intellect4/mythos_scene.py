"""ShapeOfIntelligenceJourney: a 6-act Mythos 3D film (168 s) visualizing the
real parameter manifold, singular spectra, and 43-layer loss-gradient slopes of
PrimeIntellect/INTELLECT-4 (284.33B parameters, 11,008 routed experts).

All numbers and 3D surfaces on screen are loaded directly from:
  - papers/intellect4-landscape/anc/intellect4_surfaces.npz
  - papers/intellect4-landscape/anc/intellect4_geometry.json
  - papers/intellect4-landscape/anc/pi5_routes_compact.json

Render a single act with M2M_ACT=1..6, or all acts sequentially / in parallel.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

from manim import *
from manim.utils.exceptions import EndSceneEarlyException
from manim.utils.rate_functions import squish_rate_func
import numpy as np

# >>> PLAN
PLAN = {
    "scene_name": "ShapeOfIntelligenceJourney",
    "palette": {
        "background": "#0c0c0b",
        "text": "#faf9f5",
        "coral": "#d97757",
        "blue": "#6a9bcc",
        "olive": "#788c5d",
        "gold": "#d4a27f",
        "gray": "#b0aea5",
    },
    "acts": [
        {"n": 1, "title": "11,008 mountains: 43 layers of 256 routed experts", "seconds": 28.0},
        {"n": 2, "title": "Closing the last 14 dark valleys: Cree, Dakota, and Manim", "seconds": 28.0},
        {"n": 3, "title": "A 3.58% flashlight: 4 Sinkhorn streams across 43 rings", "seconds": 28.0},
        {"n": 4, "title": "Inside one 5.44 MB brick: singular spikes and 1.56-bit terraces", "seconds": 28.0},
        {"n": 5, "title": "The true 43-layer gradient slope: descending into 391", "seconds": 29.0},
        {"n": 6, "title": "Across the decision ridge: U versus 6 on the Wow! signal", "seconds": 27.0},
    ],
}
# <<< PLAN

_PAL = PLAN.get("palette") or {}
BG = _PAL.get("background", "#0c0c0b")
INK = _PAL.get("text", "#faf9f5")
CORAL = _PAL.get("coral", "#d97757")
BLUE = _PAL.get("blue", "#6a9bcc")
OLIVE = _PAL.get("olive", "#788c5d")
GOLD = _PAL.get("gold", "#d4a27f")
GRAY = _PAL.get("gray", "#b0aea5")
DEEP_NAVY = "#162235"
EMERALD = "#4ea885"
WGOLD = "#fff0c4"

STATION_GAP = 18.0
FLY_TIME = 2.0
CLEAR_TIME = 1.2
SETUP_FRAMES = 4
STILL_AT = float(os.environ["M2M_STILL_AT"]) if os.environ.get("M2M_STILL_AT") else None
LIGHT_DIR = np.array([-0.55, -0.65, 0.58])


# ---------------------------------------------------------------------------
# Load real H200-extracted geometry & recorded Pi 5 routes once at import
# ---------------------------------------------------------------------------

def _locate_anc_dir() -> Path:
    here = Path(__file__).resolve()
    candidates = [here.parent / "anc"]
    candidates += [p / "papers" / "intellect4-landscape" / "anc" for p in here.parents]
    if os.environ.get("INTELLECT4_ANC_DIR"):
        candidates.insert(0, Path(os.environ["INTELLECT4_ANC_DIR"]))
    for c in candidates:
        if (c / "intellect4_surfaces.npz").is_file():
            return c
    raise FileNotFoundError("Could not locate papers/intellect4-landscape/anc/intellect4_surfaces.npz")


ANC_DIR = _locate_anc_dir()
NPZ = np.load(ANC_DIR / "intellect4_surfaces.npz")
META = json.loads((ANC_DIR / "intellect4_geometry.json").read_text(encoding="utf-8"))
PI_ROUTES = json.loads((ANC_DIR / "pi5_routes_compact.json").read_text(encoding="utf-8"))


def _build_sorted_angle_grid() -> tuple[np.ndarray, np.ndarray]:
    """Bin/interpolate all 43 x 256 experts onto a smooth (43, 64) (layer, theta) elevation grid."""
    n_bins = 64
    edges = np.linspace(-math.pi, math.pi, n_bins + 1)
    centres = 0.5 * (edges[:-1] + edges[1:])
    log_e = np.log10(np.maximum(NPZ["energy_full_43x256"], 1.0))  # ~ [1.11 .. 4.47]
    thetas = NPZ["router_theta_43x256"]
    grid = np.zeros((43, n_bins), dtype=np.float64)

    for l in range(43):
        th = thetas[l]
        val = log_e[l]
        order = np.argsort(th)
        th_s = th[order]
        val_s = val[order]
        # Periodic wrap around [-pi, pi]
        th_ext = np.concatenate([th_s - TAU, th_s, th_s + TAU])
        val_ext = np.concatenate([val_s, val_s, val_s])
        interp_v = np.interp(centres, th_ext, val_ext)
        # Light 3-tap circular smoothing to prevent single-bin aliasing while preserving true ridges
        kernel = np.array([0.22, 0.56, 0.22])
        padded = np.concatenate([[interp_v[-1]], interp_v, [interp_v[0]]])
        grid[l] = np.convolve(padded, kernel, mode="valid")
    return centres, grid


THETA_BINS, LOG_ENERGY_GRID = _build_sorted_angle_grid()
LOG_E_RAW = np.log10(np.maximum(NPZ["energy_full_43x256"], 1.0))


def _bilinear_grid(grid: np.ndarray, u01: float, v01: float) -> float:
    """Bilinear sample on a 2D array with u01, v01 in [0, 1]."""
    nu, nv = grid.shape
    fu = float(np.clip(u01, 0.0, 1.0)) * (nu - 1)
    fv = float(np.clip(v01, 0.0, 1.0)) * (nv - 1)
    i0 = min(int(fu), nu - 2)
    j0 = min(int(fv), nv - 2)
    du = fu - i0
    dv = fv - j0
    v00 = grid[i0, j0]
    v10 = grid[i0 + 1, j0]
    v01_val = grid[i0, j0 + 1]
    v11 = grid[i0 + 1, j0 + 1]
    return float((1 - du) * ((1 - dv) * v00 + dv * v01_val) + du * ((1 - dv) * v10 + dv * v11))


# ---------------------------------------------------------------------------
# Mythos Kit Runtime Helpers
# ---------------------------------------------------------------------------

def _act_order(n: int) -> int:
    return [a["n"] for a in PLAN["acts"]].index(n)


def station(n: int) -> np.ndarray:
    return np.array([STATION_GAP * _act_order(n), 0.0, 0.0])


def _chosen_acts() -> set[int]:
    out: set[int] = set()
    for piece in os.environ.get("M2M_ACT", "").split(","):
        piece = piece.strip()
        if "-" in piece:
            a, b = piece.split("-", 1)
            out.update(range(int(a), int(b) + 1))
        elif piece:
            out.add(int(piece))
    return out


def _scale_opacity(mob: Mobject, k: float) -> Mobject:
    for x in mob.family_members_with_points():
        if not hasattr(x, "base_op"):
            x.base_op = (x.get_fill_opacity(), x.get_stroke_opacity())
        fill, stroke = x.base_op
        x.set_fill(opacity=fill * k)
        x.set_stroke(opacity=stroke * k)
    return mob


def dim(mob: Mobject, k: float = 0.25) -> Animation:
    for x in mob.family_members_with_points():
        if not hasattr(x, "base_op"):
            x.base_op = (x.get_fill_opacity(), x.get_stroke_opacity())
    return ApplyFunction(lambda m: _scale_opacity(m, k), mob)


def glow(mob: Mobject, color=None, widths=((6, 0.25), (12, 0.10))) -> VGroup:
    layers = VGroup()
    for width, opacity in widths:
        copy = mob.copy()
        copy.set_fill(opacity=0)
        copy.set_stroke(color or mob.get_color(), width=width, opacity=opacity)
        layers.add(copy)
    layers.shift(IN * 0.01)
    return layers


def _rgb(color) -> np.ndarray:
    return np.array(ManimColor(color).to_rgb(), dtype=float)


def _ramp(colors, t: float) -> np.ndarray:
    stops = [_rgb(c) for c in colors]
    if len(stops) == 1:
        return stops[0]
    x = float(np.clip(t, 0.0, 1.0)) * (len(stops) - 1)
    i = min(int(x), len(stops) - 2)
    return stops[i] + (x - i) * (stops[i + 1] - stops[i])


def _light_faces(faces, colors, value, opacity: float, ambient: float = 0.52) -> None:
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)
    centres = [f.get_center() for f in faces]
    values = np.array([float(value(c)) for c in centres])
    low, span = values.min(), max(float(np.ptp(values)), 1e-9)
    for face, v in zip(faces, values):
        a = face.get_anchors()
        normal = np.cross(a[2] - a[0], a[len(a) // 2 + 1] - a[1])
        size = np.linalg.norm(normal)
        lit = abs(float(np.dot(normal / size, light))) if size > 1e-12 else 0.5
        rgb = _ramp(colors, (v - low) / span) * (1.18 * (ambient + (1.0 - ambient) * lit))
        face.self_lit = True
        color = ManimColor(tuple(np.clip(rgb + 0.20 * (lit ** 10), 0.0, 1.0)))
        face.set_fill(color, opacity=opacity)
        face.set_stroke(color, width=0.65, opacity=opacity)


def lit_surface(func, u_range, v_range, colors=None, resolution=(28, 20), value=None, opacity=1.0) -> Surface:
    s = Surface(
        func,
        u_range=list(u_range),
        v_range=list(v_range),
        resolution=resolution,
        checkerboard_colors=False,
        stroke_width=0,
    )
    _light_faces(list(s), colors or (DEEP_NAVY, BLUE, GOLD, CORAL), value or (lambda p: p[2]), opacity)
    return s


def lit_orb(center: np.ndarray, radius: float = 0.10, color=GOLD, opacity: float = 1.0, resolution=(8, 6)) -> Sphere:
    orb = Sphere(
        center=center,
        radius=radius,
        resolution=resolution,
        checkerboard_colors=False,
        stroke_width=0,
    )
    _light_faces(list(orb), (color,), lambda _p: 0.0, opacity, ambient=0.58)
    return orb


def stroke_halo_curve(pts: list[np.ndarray], color=GOLD, width: float = 4.0, opacity: float = 1.0, corners: bool = False) -> VGroup:
    core = VMobject()
    if corners:
        core.set_points_as_corners(pts)
    else:
        core.set_points_smoothly(pts)
    core.set_fill(opacity=0)
    core.set_stroke(color, width=width, opacity=opacity)
    h1 = core.copy().set_stroke(color, width=width * 2.4, opacity=0.24 * opacity)
    h2 = core.copy().set_stroke(color, width=width * 4.8, opacity=0.09 * opacity)
    return VGroup(h2, h1, core)


class MythosKit:
    ACT_FUNCS: dict[int, callable] = {}

    def construct(self):
        self.camera.background_color = BG
        shade = self.camera.modified_rgbas
        self.camera.modified_rgbas = lambda m, rgbas: (
            rgbas if getattr(m, "self_lit", False) else shade(m, rgbas)
        )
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
        deck = RoundedRectangle(
            width=15.0,
            height=8.4,
            corner_radius=0.3,
            stroke_color=GRAY,
            stroke_width=1.4,
            stroke_opacity=0.28,
            fill_opacity=0.0,
        )
        deck.move_to(centre)
        return deck

    def _begin_act(self, act, cold):
        order = _act_order(act["n"])
        self.act = act
        self.S = station(act["n"])
        here = self._make_deck(self.S)
        if cold:
            start = station(PLAN["acts"][order - 1]["n"]) if order > 0 else self.S
            anchor = Dot(ORIGIN, radius=0.02, color=BG, fill_opacity=0.05)
            self.add(anchor)
            if STILL_AT is not None:
                self.renderer.update_frame(self, ignore_skipping=True)
            self.wait(2.0 / config.frame_rate)
            self.remove(anchor)
            self.move_camera(
                phi=0,
                theta=-90 * DEGREES,
                gamma=0,
                zoom=1.0,
                frame_center=start,
                run_time=2.0 / config.frame_rate,
            )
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
            self.play(FadeIn(here), run_time=0.5)
            self._t0 = self.renderer.time - FLY_TIME
        self._deck_now = here
        self.deck = here

    def _end_act(self, act):
        self.stop_orbit()
        self.until(float(act["seconds"]) - CLEAR_TIME)
        keep = {id(self.deck), id(self.camera._frame_center)}
        leaving = [
            m for m in self.mobjects if id(m) not in keep and not isinstance(m, ValueTracker)
        ]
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
        self.deck.set_stroke(opacity=0.28)
        self.camera.fixed_in_frame_mobjects.clear()
        self.camera.fixed_orientation_mobjects.clear()
        self._cap = None
        self._card = None
        theta = self.camera.get_theta()
        turns = round((theta + 90 * DEGREES) / TAU)
        if turns:
            self.camera.theta_tracker.set_value(theta - turns * TAU)
        self.move_camera(
            phi=0,
            theta=-90 * DEGREES,
            gamma=0,
            zoom=1.0,
            frame_center=self.S,
            run_time=half,
        )

    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        if STILL_AT is not None and self._t0 is not None and self.now() >= STILL_AT:
            raise EndSceneEarlyException()

    def now(self) -> float:
        return self.renderer.time - self._t0

    def until(self, t: float) -> None:
        remaining = t - self.now()
        if remaining > 1.0 / config.frame_rate:
            self.wait(remaining)

    def at(self, x=0.0, y=0.0, z=0.0) -> np.ndarray:
        return self.S + np.array([x, y, z], dtype=float)

    def cam(self, center=None, phi=None, theta=None, zoom=None, run_time=2.0, added=(), **kw):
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

    def orbit(self, rate=0.05):
        self.stop_orbit()
        self.begin_ambient_camera_rotation(rate=min(abs(rate), 0.16) * (1 if rate >= 0 else -1))
        self._ambient = True

    def stop_orbit(self):
        if self._ambient:
            self.stop_ambient_camera_rotation()
            self._ambient = False

    def depth_fade(self, mob, strength=0.52, reach=5.5):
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

    @staticmethod
    def _after(old, new):
        for a in old:
            a.set_rate_func(squish_rate_func(smooth, 0.0, 0.48))
        for a in new:
            a.set_rate_func(squish_rate_func(smooth, 0.52, 1.0) if old else smooth)
        return old + new

    def fixed(self, mob):
        self.add_fixed_in_frame_mobjects(mob)
        self.remove(mob)
        return mob

    def world_tag(self, text: str, pos: np.ndarray, color=INK, size: int = 21) -> Mobject:
        txt = Text(text, font_size=size, color=color, weight=MEDIUM)
        plate = RoundedRectangle(
            corner_radius=0.09,
            width=txt.width + 0.24,
            height=txt.height + 0.14,
            fill_color=BG,
            fill_opacity=0.84,
            stroke_color=color,
            stroke_width=1.2,
        )
        grp = VGroup(plate, txt).move_to(pos)
        self.add_fixed_orientation_mobjects(grp)
        self.remove(grp)
        return grp

    def headline(self, text: str, hold=1.5, size=60, fade=0.55):
        plate = Rectangle(
            width=config.frame_width + 0.4,
            height=config.frame_height + 0.4,
            stroke_width=0,
            fill_color=BG,
            fill_opacity=0.92,
        )
        words = Text(text, font_size=size, color=INK, weight=BOLD, line_spacing=0.95)
        if words.width > 12.4:
            words.scale_to_fit_width(12.4)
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

    def caption(self, text: str | None, run_time=0.55, added=()):
        anims = self._caption_out()
        if text:
            words = Text(text, slant=ITALIC, font_size=26, color=INK)
            if words.width > 12.8:
                words.scale_to_fit_width(12.8)
            plate = RoundedRectangle(
                corner_radius=0.10,
                width=words.width + 0.36,
                height=words.height + 0.24,
                stroke_color=GRAY,
                stroke_width=0.9,
                stroke_opacity=0.45,
                fill_color=BG,
                fill_opacity=0.86,
            )
            group = VGroup(plate, words).to_edge(DOWN, buff=0.30)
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

    def card(self, *parts, run_time=0.55, added=(), **kw):
        anims = self._card_out()
        body = None
        if parts and parts[0] is not None:
            body = parts[0] if isinstance(parts[0], Mobject) else MathTex(*parts, color=INK, **kw)
            if body.width > 11.6:
                body.scale_to_fit_width(11.6)
            plate = RoundedRectangle(
                corner_radius=0.12,
                width=body.width + 0.44,
                height=body.height + 0.30,
                stroke_color=GRAY,
                stroke_width=1.1,
                stroke_opacity=0.65,
                fill_color=BG,
                fill_opacity=0.88,
            ).move_to(body)
            group = VGroup(plate, body).to_edge(UP, buff=0.28)
            new = self.fixed(group)
            anims = self._after(anims, [FadeIn(new)])
            self._card = new
        anims += list(added)
        if anims:
            self.play(*anims, run_time=run_time)
        return body


# ---------------------------------------------------------------------------
# Act 1 (28.0 s): 11,008 mountains — 43 layers x 256 routed experts
# ---------------------------------------------------------------------------

def act_01(self: ShapeOfIntelligenceJourney):
    self.headline(
        "What does a 284-billion-parameter\nintelligence look like in 3D?",
        hold=1.5,
        size=58,
    )

    # World coordinates: x in [-5.4, 5.4] (layers 0..42), y in [-2.7, 2.7] (spectral angle -pi..pi)
    KX = 10.8 / 42.0
    KY = 2.7 / math.pi
    E_MIN, E_SPAN = 1.65, 2.45

    def terrain_xyz(l_val: float, th_val: float) -> np.ndarray:
        u01 = np.clip(l_val / 42.0, 0.0, 1.0)
        v01 = np.clip((th_val + math.pi) / TAU, 0.0, 1.0)
        le = _bilinear_grid(LOG_ENERGY_GRID, u01, v01)
        z = -0.85 + 2.55 * np.clip((le - E_MIN) / E_SPAN, -0.25, 1.25)
        return self.at(-5.4 + KX * l_val, KY * th_val, z)

    surf = lit_surface(
        terrain_xyz,
        u_range=(0.0, 42.0),
        v_range=(-math.pi, math.pi),
        colors=(DEEP_NAVY, BLUE, GOLD, CORAL),
        resolution=(36, 22),
        opacity=0.95,
    )
    self.depth_fade(surf, strength=0.45, reach=6.2)

    # Subtle floor frame & layer ribs
    floor = Rectangle(
        width=11.1,
        height=5.7,
        stroke_color=GRAY,
        stroke_width=1.2,
        stroke_opacity=0.4,
        fill_color=DEEP_NAVY,
        fill_opacity=0.14,
    ).move_to(self.at(0, 0, -0.95))

    ribs = VGroup()
    for l_mark in (0, 3, 14, 27, 41, 42):
        col = OLIVE if l_mark < 3 else (CORAL if l_mark == 27 else BLUE)
        pts = [terrain_xyz(float(l_mark), th) + OUT * 0.025 for th in np.linspace(-math.pi, math.pi, 36)]
        line = VMobject().set_points_as_corners(pts).set_fill(opacity=0)
        line.set_stroke(col, width=2.4 if l_mark == 27 else 1.5, opacity=0.65)
        ribs.add(line)

    eq1 = MathTex(
        r"43\text{ layers} \times 256\text{ experts} = 11{,}008\text{ bricks}",
        r"\quad\cdot\quad",
        r"z(l,e) = \log_{10}\|I_{l,e}\|_2",
        font_size=33,
    )
    eq1[0].set_color(INK)
    eq1[2].set_color(GOLD)

    self.play(FadeIn(floor), FadeIn(surf), Create(ribs), run_time=1.5)
    self.card(eq1, run_time=0.6)
    self.caption("Real INTELLECT-4 activation energy across all 11,008 routed experts (67.91 GB store).")
    self.cam(center=self.at(0, 0, 0.15), phi=63, theta=-56, zoom=0.98, run_time=2.4)
    self.orbit(0.032)
    self.until(12.2)

    # Highlight Layer 0..2 hash plateau vs Layer 27 Expert 172 towering habitual peak
    th_27_172 = float(NPZ["router_theta_43x256"][27, 172])
    raw_z_27 = -0.85 + 2.55 * np.clip((float(LOG_E_RAW[27, 172]) - E_MIN) / E_SPAN, -0.25, 1.25)
    p_base_27 = self.at(-5.4 + KX * 27.0, KY * th_27_172, raw_z_27)
    p_top_27 = p_base_27 + OUT * 1.15

    beacon_27 = VGroup(
        Line(p_base_27, p_top_27, stroke_color=CORAL, stroke_width=4.0),
        Line(p_base_27, p_top_27, stroke_color=CORAL, stroke_width=11.0, stroke_opacity=0.25),
        lit_orb(p_base_27 + OUT * 0.06, radius=0.11, color=WGOLD),
    )
    tag_27 = self.world_tag("L27:E172  138/149 Pi hits  (3,077 cal)", p_top_27 + OUT * 0.25, color=CORAL, size=20)

    th_41_230 = float(NPZ["router_theta_43x256"][41, 230])
    p_cove_41 = terrain_xyz(41.0, th_41_230)
    beacon_41 = VGroup(
        Line(p_cove_41, p_cove_41 + OUT * 0.85, stroke_color=BLUE, stroke_width=3.2),
        lit_orb(p_cove_41 + OUT * 0.05, radius=0.09, color=BLUE),
    )
    tag_41 = self.world_tag("L41:E230  isolated cove", p_cove_41 + OUT * 1.05, color=BLUE, size=20)

    self.caption("Angles align each layer's 4,096-D router gate vectors; L27:E172 towers over rare coves.")
    self.play(FadeIn(beacon_27), FadeIn(tag_27), FadeIn(beacon_41), FadeIn(tag_41), run_time=1.2)
    self.until(19.0)

    self.stop_orbit()
    self.cam(
        center=p_base_27 + OUT * 0.25,
        phi=58,
        theta=-38,
        zoom=1.42,
        run_time=2.4,
        added=[FadeOut(tag_41), FadeOut(beacon_41)],
    )
    self.caption("Uneven demand shapes memory: 13.80B active parameters per token out of 284.33B.")
    self.until(24.4)
    self.cam(center=self.at(0, 0, 0.1), phi=54, theta=-75, zoom=0.96, run_time=2.0)


# ---------------------------------------------------------------------------
# Act 2 (28.0 s): Closing the last 14 dark valleys — Cree, Dakota, and Manim
# ---------------------------------------------------------------------------

def act_02(self: ShapeOfIntelligenceJourney):
    KX = 10.6 / 42.0
    KY = 2.6 / math.pi

    def xy_of(layer: int, expert: int, z: float = 0.0) -> np.ndarray:
        th = float(NPZ["router_theta_43x256"][layer, expert])
        return self.at(-5.3 + KX * layer, KY * th, z)

    # Low-opacity ghost relief of the 43x256 manifold on the floor
    ghost = lit_surface(
        lambda u, v: self.at(
            -5.3 + KX * u,
            KY * v,
            -0.55 + 0.75 * np.clip((_bilinear_grid(LOG_ENERGY_GRID, u / 42.0, (v + math.pi) / TAU) - 1.7) / 2.4, 0.0, 1.0),
        ),
        u_range=(0.0, 42.0),
        v_range=(-math.pi, math.pi),
        colors=(DEEP_NAVY, "#22364f", "#345273"),
        resolution=(30, 18),
        opacity=0.62,
    )

    eq2 = MathTex(
        r"10{,}994 \;",
        r"\xrightarrow{+\text{Cree } 4}",
        r"\; 10{,}998 \;",
        r"\xrightarrow{+\text{Dakota } 1}",
        r"\; 10{,}999 \;",
        r"\xrightarrow{+\text{Manim } 1}",
        r"\; 11{,}000 \;",
        r"\xrightarrow{+8}",
        r"\; 11{,}008",
        font_size=29,
    )
    eq2[1].set_color(BLUE)
    eq2[3].set_color(GOLD)
    eq2[5].set_color(CORAL)
    eq2[7].set_color(EMERALD)

    cree_pairs = META["calibration_unlocks"]["cree_1865_unlocked"]
    dakota_pairs = META["calibration_unlocks"]["dakota_1890_unlocked"]
    manim_pairs = META["calibration_unlocks"]["manim_rosenfeld_vizing_unlocked"]
    multi_pairs = META["calibration_unlocks"]["multilingual_final_8_unlocked"]
    all_14 = cree_pairs + dakota_pairs + manim_pairs + multi_pairs

    dark_rings = VGroup()
    for l, e in all_14:
        p = xy_of(l, e, 0.02)
        ring = Circle(radius=0.17, stroke_color=GRAY, stroke_width=2.0, stroke_opacity=0.85, fill_color=BG, fill_opacity=0.9)
        ring.move_to(p)
        dark_rings.add(ring)

    self.play(FadeIn(ghost), FadeIn(dark_rings), run_time=1.1)
    self.card(eq2, run_time=0.6)
    self.caption("After six calibration passes, 14 of 11,008 experts still had zero usable samples.")
    self.cam(center=self.at(0.0, 0.0, 0.15), phi=56, theta=-70, zoom=0.94, run_time=2.0)
    self.until(7.6)

    def make_pillars(pairs, color, height=1.25):
        grp = VGroup()
        for l, e in pairs:
            base = xy_of(l, e, 0.02)
            top = base + OUT * height
            beam = Line(base, top, stroke_color=color, stroke_width=4.5)
            halo = Line(base, top, stroke_color=color, stroke_width=12.0, stroke_opacity=0.26)
            orb = lit_orb(top, radius=0.10, color=color)
            pad = Circle(radius=0.20, stroke_color=color, stroke_width=2.5, fill_color=color, fill_opacity=0.28).move_to(base)
            grp.add(VGroup(pad, halo, beam, orb))
        return grp

    # 1. Watkins Cree 1865 (+4) — anchor tag above L22:E184 in clear upper-center space
    p_cree = make_pillars(cree_pairs, BLUE, height=1.15)
    t_cree = self.world_tag("1865 Watkins Cree (+4): L17, L22, L40, L41", xy_of(22, 184, 1.50), color=BLUE, size=19)
    self.caption("1865 Watkins Cree dictionary lights 4 missing experts across layers 17, 22, 40, 41.")
    self.play(FadeIn(p_cree, shift=OUT * 0.25), FadeIn(t_cree), run_time=1.1)
    self.until(12.2)

    # 2. Riggs Dakota 1890 (+1, finishing Layer 41) — shift tag slightly inward from right edge
    p_dak = make_pillars(dakota_pairs, GOLD, height=1.55)
    t_dak = self.world_tag("1890 Riggs Dakota (+1): L41:E230", xy_of(41, 230, 1.88) + LEFT * 1.35, color=GOLD, size=19)
    self.caption("1890 Riggs Dakota lexicon unlocks L41:E230, completing all 256 experts of Layer 41.")
    self.play(FadeIn(p_dak, shift=OUT * 0.30), FadeIn(t_dak), run_time=1.1)
    self.until(16.6)

    # 3. Math-To-Manim Rosenfeld-Vizing script (+1: L20:E90!)
    p_manim = make_pillars(manim_pairs, CORAL, height=1.65)
    t_manim = self.world_tag("Math-To-Manim Rosenfeld-Vizing (+1): L20:E90", xy_of(20, 90, 1.98) + RIGHT * 0.35, color=CORAL, size=19)
    self.caption("A Math-To-Manim edge-coloring film script unlocks Layer 20, Expert 90.")
    self.play(FadeIn(p_manim, shift=OUT * 0.30), FadeIn(t_manim), run_time=1.1)
    self.until(21.0)

    # 4. Final 8 multilingual experts -> 11,008 / 11,008 (0 missing)
    p_multi = make_pillars(multi_pairs, EMERALD, height=0.95)
    self.caption("Diversified multilingual corpus closes the final 8: 11,008 / 11,008 calibrated (0 missing).")
    self.play(FadeIn(p_multi, shift=OUT * 0.2), run_time=1.0)
    self.cam(center=self.at(0.0, 0.0, 0.25), phi=58, theta=-56, zoom=0.95, run_time=2.4)
    self.until(26.4)


# ---------------------------------------------------------------------------
# Act 3 (28.0 s): 3.58% RAM flashlight & 4 Sinkhorn streams across 43 rings
# ---------------------------------------------------------------------------

def act_03(self: ShapeOfIntelligenceJourney):
    # Cylindrical 43-ring tunnel: x in [-5.4, 5.4], radius R = 1.65 + 0.42 * norm_energy
    KX = 10.8 / 42.0

    def ring_pt(layer: int, theta: float, lift: float = 0.0) -> np.ndarray:
        u01 = layer / 42.0
        v01 = ((theta + math.pi) % TAU) / TAU
        le = _bilinear_grid(LOG_ENERGY_GRID, u01, v01)
        r = 1.28 + 0.36 * np.clip((le - 1.7) / 2.3, 0.0, 1.1) + lift
        return self.at(-5.2 + KX * layer * (10.4 / 10.8), r * math.cos(theta), r * math.sin(theta))

    rings_grp = VGroup()
    for l in range(0, 43, 2):
        pts = [ring_pt(l, th) for th in np.linspace(0, TAU, 49)]
        ring = VMobject().set_points_as_corners(pts).set_fill(opacity=0)
        col = OLIVE if l < 3 else "#2d4563"
        ring.set_stroke(col, width=1.6, opacity=0.52)
        rings_grp.add(ring)

    # Mark top resident 2 GiB Pi cache slots (394 / 11,008 = 3.58%) with lightweight radial emerald pins
    flat_order = np.argsort(-NPZ["counts_full_43x256"].reshape(-1))[:180]
    cache_dots = VGroup()
    for idx in flat_order:
        l_i, e_i = int(idx // 256), int(idx % 256)
        th_i = float(NPZ["router_theta_43x256"][l_i, e_i])
        cache_dots.add(
            Line(
                ring_pt(l_i, th_i, -0.03),
                ring_pt(l_i, th_i, 0.11),
                stroke_color=EMERALD,
                stroke_width=3.2,
                stroke_opacity=0.88,
            )
        )

    eq3 = MathTex(
        r"\frac{394\text{ cached bricks}}{11{,}008\text{ total}} = 3.58\%\text{ in 2 GiB RAM}",
        r"\quad\cdot\quad",
        r"S_{l} \in \mathbb{R}_{+}^{4\times 4},\; S_l\mathbf{1}=\mathbf{1}",
        font_size=30,
    )
    eq3[0].set_color(EMERALD)
    eq3[2].set_color(GOLD)

    self.play(Create(rings_grp), FadeIn(cache_dots), run_time=1.5)
    self.card(eq3, run_time=0.6)
    self.caption("On a 16 GB Raspberry Pi 5, only 394 bricks (3.58%) sit in RAM; NVMe streams the rest.")
    self.cam(center=self.at(0, 0, 0), phi=68, theta=-58, zoom=0.96, run_time=2.0)
    self.orbit(0.03)
    self.until(10.0)

    # Real recorded Pi 5 multiply(17, 23) path (Gold) — exact layer-to-layer polyline without spline overshoot
    mult_exps = PI_ROUTES["multiply_pos102_experts_43x6"]
    mult_pts = [
        ring_pt(l, float(NPZ["router_theta_43x256"][l, mult_exps[l][0]]), 0.06)
        for l in range(43)
    ]
    mult_curve = stroke_halo_curve(mult_pts, color=GOLD, width=3.4, corners=True)

    self.caption("Gold trajectory: recorded Pi 5 top-expert path on multiply(17, 23) = 391.")
    self.play(Create(mult_curve), run_time=2.0)
    self.until(15.4)

    # Real recorded Pi 5 6EQUJ5 Wow! position-4262 4-stream Sinkhorn braid (Coral / Blue / Gold / Ink)
    wow_exps = PI_ROUTES["wow_pos4262_experts_43x6"]
    sink_mats = NPZ["sinkhorn_ffn_43x4x4"]
    braid_grp = VGroup()
    stream_cols = (CORAL, BLUE, GOLD, INK)
    stream_widths = (3.2, 2.2, 1.9, 1.6)
    stream_ops = (0.95, 0.72, 0.62, 0.50)
    for s_idx in range(4):
        s_pts = []
        for l in range(43):
            e_pick = wow_exps[l][s_idx]
            th_base = float(NPZ["router_theta_43x256"][l, e_pick])
            s_diag = float(sink_mats[l, s_idx, s_idx])
            s_pts.append(ring_pt(l, th_base, 0.06 + 0.10 * s_diag))
        braid_grp.add(
            stroke_halo_curve(
                s_pts,
                color=stream_cols[s_idx],
                width=stream_widths[s_idx],
                opacity=stream_ops[s_idx],
                corners=True,
            )
        )

    # Highlight Layer 42 final 6 selected experts: 140, 227, 153, 63, 194, 144
    l42_pads = VGroup()
    for eid in wow_exps[42]:
        th42 = float(NPZ["router_theta_43x256"][42, eid])
        l42_pads.add(lit_orb(ring_pt(42, th42, 0.10), radius=0.08, color=CORAL))
    tag_wow42 = self.world_tag(
        "Wow! pos 4,262 -> L42: 140, 227, 153, 63, 194, 144",
        self.at(1.8, 0.0, 1.95),
        color=CORAL,
        size=19,
    )

    self.caption("Four Sinkhorn hyper-connection streams braid 6EQUJ5 Wow! to Layer 42's six experts.")
    self.play(
        FadeOut(mult_curve),
        Create(braid_grp),
        FadeIn(l42_pads),
        FadeIn(tag_wow42),
        run_time=2.4,
    )
    self.stop_orbit()
    self.cam(center=self.at(0.8, 0.0, 0.10), phi=64, theta=-44, zoom=0.94, run_time=2.4)
    self.until(26.4)


# ---------------------------------------------------------------------------
# Act 4 (28.0 s): Inside one 5.44 MB brick — singular spikes & IQ1_S terraces
# ---------------------------------------------------------------------------

def act_04(self: ShapeOfIntelligenceJourney):
    surf_hab = NPZ["surf48_L27_E172_habitual"]  # [48, 48]
    surf_dak = NPZ["surf48_L41_E230_dakota"]    # [48, 48]
    sv_hab = NPZ["sv_w1_L27_E172_habitual"]     # [2048]
    sv_man = NPZ["sv_w1_L20_E090_manim"]        # [2048]
    sv_dak = NPZ["sv_w1_L41_E230_dakota"]       # [2048]
    terr_man = NPZ["terrace32_L20_E090_manim"]  # [32, 32]

    def make_weight_patch(grid48: np.ndarray, cx: float, cy: float, z_scale: float, ramp):
        def fn(u: float, v: float) -> np.ndarray:
            val = _bilinear_grid(grid48, u, v)
            return self.at(cx + (u - 0.5) * 4.2, cy + (v - 0.5) * 3.6, val * z_scale)

        return lit_surface(fn, (0.0, 1.0), (0.0, 1.0), colors=ramp, resolution=(24, 24), opacity=0.96)

    patch_left = make_weight_patch(surf_hab, cx=-3.1, cy=0.1, z_scale=155.0, ramp=(DEEP_NAVY, BLUE, GOLD))
    patch_right = make_weight_patch(surf_dak, cx=3.1, cy=0.1, z_scale=155.0, ramp=(DEEP_NAVY, GOLD, CORAL))

    tag_left = self.world_tag("Habitual L27:E172  sigma_max = 4.56  (rank 1,894)", self.at(-3.1, 0.0, 1.75), color=BLUE, size=19)
    tag_right = self.world_tag("Dakota L41:E230  sigma_max = 9.24  (2.03x spike)", self.at(3.1, 0.0, 2.15), color=CORAL, size=19)

    eq4 = MathTex(
        r"W_{\text{gate}} \in \mathbb{R}^{2048\times 4096}\text{ (IQ1\_S, }1.56\text{ bpw)}",
        r"\quad\cdot\quad",
        r"\sigma_1(\text{L41:E74}) = 9.53 \;\text{vs}\; \sigma_1(\text{L27:E172}) = 4.56",
        font_size=29,
    )
    eq4[2].set_color(GOLD)

    self.play(FadeIn(patch_left), FadeIn(patch_right), run_time=1.3)
    self.card(eq4, run_time=0.6)
    self.caption("Two real dequantized 5.44 MB expert bricks ordered by their top singular vectors u_1, v_1.")
    self.cam(center=self.at(0.0, 0.0, 0.35), phi=62, theta=-68, zoom=0.96, run_time=2.0)
    self.play(FadeIn(tag_left), FadeIn(tag_right), run_time=0.8)
    self.until(11.4)

    # Front ribbon plotting the real 2,048 singular values on a log-rank axis so top spikes fan out cleanly
    sv_curves = VGroup()
    log_denom = math.log(2048.0)
    idx = np.unique(np.geomspace(1, 2048, 84).astype(int) - 1)
    for arr, col in ((sv_hab, BLUE), (sv_man, GOLD), (sv_dak, CORAL)):
        pts = [
            self.at(-4.6 + 9.2 * (math.log(1.0 + k) / log_denom), -2.55, -0.95 + 0.30 * float(arr[k]))
            for k in idx
        ]
        sv_curves.add(stroke_halo_curve(pts, color=col, width=3.4))

    tag_sv = self.world_tag(
        "Log-rank singular spectra (2,048 values): Dakota 9.24 > Manim 6.35 > Habitual 4.56",
        self.at(0.0, -2.55, 2.05),
        color=GOLD,
        size=19,
    )
    self.caption("Rare deep specialists concentrate 2x sharper singular spikes than broad habitual bricks.")
    self.play(
        FadeOut(tag_left),
        FadeOut(tag_right),
        dim(patch_left, 0.55),
        dim(patch_right, 0.55),
        Create(sv_curves),
        FadeIn(tag_sv),
        run_time=1.6,
    )
    self.until(17.8)

    # Morph focus into the literal 12x12 stepped IQ1_S ternary-grid terrace of Manim expert L20:E90!
    terrace_bars = VGroup()
    sub = terr_man[:12, :12]
    s_min, s_ptp = float(sub.min()), max(float(np.ptp(sub)), 1e-6)
    for i in range(12):
        for j in range(12):
            val = float(sub[i, j])
            h = 0.08 + 1.55 * ((val - s_min) / s_ptp)
            col = ManimColor(tuple(_ramp((DEEP_NAVY, BLUE, GOLD, CORAL), (val - s_min) / s_ptp)))
            box = Prism(dimensions=[0.28, 0.28, h], fill_color=col, fill_opacity=0.93, stroke_width=0.6)
            box.set_stroke(INK, width=0.45, opacity=0.35)
            box.move_to(self.at((i - 5.5) * 0.31, (j - 5.5) * 0.31, -0.8 + h / 2.0))
            terrace_bars.add(box)

    tag_terr = self.world_tag("Manim brick L20:E90 raw 12x12 weights: discrete IQ1_S 1.56-bit terraces", self.at(0.0, 0.0, 1.72), color=CORAL, size=20)
    self.play(
        FadeOut(patch_left),
        FadeOut(patch_right),
        FadeOut(tag_sv),
        FadeOut(sv_curves),
        FadeIn(terrace_bars),
        FadeIn(tag_terr),
        run_time=1.5,
    )
    self.cam(center=self.at(0.0, 0.0, 0.0), phi=58, theta=-42, zoom=1.28, run_time=2.2)
    self.caption("Zooming to single weights inside L20:E90 reveals discrete 1.56-bit IQ1_S quantization steps.")
    self.orbit(0.04)
    self.until(26.4)


# ---------------------------------------------------------------------------
# Act 5 (29.0 s): True 43-layer gradient slope descending into '391'
# ---------------------------------------------------------------------------

def act_05(self: ShapeOfIntelligenceJourney):
    self.headline(
        "176,160,768 active parameters:\nthe true 43-layer loss canyon",
        hold=1.5,
        size=58,
    )

    loss_grid = NPZ["loss391_surface_41x41"]  # [41, 41], alpha in [-2.4, 2.4], beta in [-2.4, 2.4]
    # Log10 height: log10(L + 1e-5) spans [-5.0 .. +2.18] -> 7.18 orders of magnitude!
    log_loss = np.log10(loss_grid + 1e-5)  # [-5.0 .. +2.18]

    def canyon_xyz(a_val: float, b_val: float) -> np.ndarray:
        u01 = (a_val + 2.4) / 4.8
        v01 = (b_val + 2.4) / 4.8
        ll = _bilinear_grid(log_loss, u01, v01)
        # Map [-5.0 .. +2.2] -> [-1.15 .. +2.45]
        z = -1.15 + 0.50 * (ll + 5.0)
        return self.at(a_val * 1.95, b_val * 1.35, z)

    canyon = lit_surface(
        canyon_xyz,
        u_range=(-2.4, 2.4),
        v_range=(-2.4, 2.4),
        colors=(DEEP_NAVY, BLUE, GOLD, CORAL),
        resolution=(32, 24),
        opacity=0.95,
    )
    self.depth_fade(canyon, strength=0.42, reach=6.2)

    # Coordinate contour ribs along alpha and beta
    contours = VGroup()
    for b_c in (-1.8, 0.0, 1.8):
        pts = [canyon_xyz(a, b_c) + OUT * 0.025 for a in np.linspace(-2.4, 2.4, 45)]
        contours.add(
            VMobject().set_points_as_corners(pts).set_fill(opacity=0).set_stroke(INK if b_c == 0 else BLUE, width=2.2 if b_c == 0 else 1.2, opacity=0.55)
        )

    p_theta0 = canyon_xyz(0.0, 0.0)
    orb_theta0 = VGroup(
        lit_orb(p_theta0 + OUT * 0.07, radius=0.11, color=WGOLD, resolution=(10, 8)),
        lit_orb(p_theta0 + OUT * 0.07, radius=0.22, color=GOLD, opacity=0.28),
    )
    tag_t0 = self.world_tag("theta_0 (1.91 bpw): L = 1.99e-5  ('391', r = 0.99995)", p_theta0 + OUT * 0.55 + LEFT * 1.4, color=GOLD, size=19)
    tag_wall = self.world_tag("Cliff plateau (+2.4 d_1): L = 151.2", canyon_xyz(1.9, 0.0) + OUT * 0.75, color=CORAL, size=19)

    eq5 = MathTex(
        r"\mathcal{L}(\theta_0 + \alpha d_1 + \beta d_2) = -\log p_\theta(\text{``391''}\mid 17\times 23)",
        r"\quad",
        r"d_1 = \frac{\nabla_\theta\mathcal{L}}{\|\nabla_\theta\mathcal{L}\|},\; d_2 = v_{\max}(H_\perp)",
        font_size=27,
    )
    eq5[0].set_color(INK)
    eq5[2].set_color(CORAL)

    self.play(FadeIn(canyon), Create(contours), FadeIn(orb_theta0), run_time=1.5)
    self.card(eq5, run_time=0.6)
    self.caption("Exact 43-layer cross-entropy surface over 1,681 GPU perturbations of Layer 42.")
    self.cam(center=self.at(0.2, 0.0, 0.35), phi=63, theta=-62, zoom=0.96, run_time=2.2)
    self.play(FadeIn(tag_t0), FadeIn(tag_wall), run_time=0.9)
    self.orbit(0.028)
    self.until(13.2)

    # Compute true negative-gradient descent streamlines on log_loss grid (axis 0 = alpha, axis 1 = beta!)
    gx, gy = np.gradient(log_loss)
    streamlines = VGroup()
    for b_start in (-1.70, -0.85, 0.0, 0.85, 1.70):
        a_cur, b_cur = 1.65, b_start
        pts = [canyon_xyz(a_cur, b_cur) + OUT * 0.06]
        for _ in range(44):
            u01 = np.clip((a_cur + 2.4) / 4.8, 0.0, 1.0)
            v01 = np.clip((b_cur + 2.4) / 4.8, 0.0, 1.0)
            da = _bilinear_grid(gx, u01, v01)
            db = _bilinear_grid(gy, u01, v01)
            nrm = math.hypot(da, db)
            if nrm < 1e-4:
                break
            step = 0.075
            a_cur = float(np.clip(a_cur - step * (da / nrm), -2.35, 2.35))
            b_cur = float(np.clip(b_cur - step * (db / nrm), -2.35, 2.35))
            pts.append(canyon_xyz(a_cur, b_cur) + OUT * 0.06)
            if a_cur <= -0.15:
                break
        if len(pts) >= 4:
            streamlines.add(stroke_halo_curve(pts, color=WGOLD, width=3.2))

    self.caption("Negative-gradient streamlines -grad L cascade 7.5 million-fold down into the '391' ravine.")
    self.play(FadeOut(tag_wall), FadeOut(tag_t0), Create(streamlines, lag_ratio=0.12), run_time=2.4)
    self.until(19.6)

    # Show per-expert gradient norms in Layer 42: E147 and E40 dominate, shared expert < 0.5%!
    g_bars = VGroup()
    g_specs = META["landscape_391_multiply"]["per_expert_grad_norms"]
    g_max = max(x["grad_l2"] for x in g_specs)
    for idx, item in enumerate(g_specs):
        h = 0.10 + 1.50 * (item["grad_l2"] / g_max)
        is_sh = item["expert_id"] == -1
        col = GRAY if is_sh else (CORAL if item["grad_l2"] > 6e-4 else BLUE)
        bar = Prism(dimensions=[0.34, 0.34, h], fill_color=col, fill_opacity=0.92, stroke_width=0.6)
        bar.move_to(self.at(-3.9 + idx * 0.52, -2.55, -1.05 + h / 2.0))
        g_bars.add(bar)
    tag_gbars = self.world_tag("Layer 42 ||grad||_2: E147 & E40 carry 70%; shared expert < 0.5%", self.at(-2.1, -2.55, 1.05), color=CORAL, size=18)

    self.stop_orbit()
    self.cam(center=self.at(-0.4, -0.4, 0.1), phi=60, theta=-48, zoom=1.04, run_time=2.0)
    self.play(FadeIn(g_bars), FadeIn(tag_gbars), run_time=1.1)
    self.caption("Two routed experts (L42:E147 and E40) carry 70% of the slope; the shared expert barely moves.")
    self.until(27.4)


# ---------------------------------------------------------------------------
# Act 6 (27.0 s): Across the decision ridge — 'U' vs '6' on 6EQUJ5 Wow!
# ---------------------------------------------------------------------------

def act_06(self: ShapeOfIntelligenceJourney):
    margin_grid = NPZ["wow_margin_6_minus_U_41x41"]  # logit('6') - logit(' U'), [-189.4 .. +183.2]

    def margin_xyz(a_val: float, b_val: float) -> np.ndarray:
        u01 = (a_val + 2.4) / 4.8
        v01 = (b_val + 2.4) / 4.8
        m = _bilinear_grid(margin_grid, u01, v01)
        z = np.clip(m / 95.0, -2.0, 2.0)
        return self.at(a_val * 1.95, b_val * 1.35, z)

    surf_m = lit_surface(
        margin_xyz,
        u_range=(-2.4, 2.4),
        v_range=(-2.4, 2.4),
        colors=(DEEP_NAVY, BLUE, INK, GOLD, CORAL),
        resolution=(32, 24),
        opacity=0.95,
    )
    self.depth_fade(surf_m, strength=0.40, reach=6.2)

    # Exact zero-margin decision fault line: logit('6') - logit(' U') == 0 across all 41 beta columns!
    alphas = NPZ["loss391_alphas"]
    betas = NPZ["loss391_betas"]
    fault_pts = []
    for jb, b_val in enumerate(betas):
        col = margin_grid[:, jb]
        # Linear root-finding along alpha where margin crosses 0.0
        for ia in range(len(alphas) - 1):
            y0, y1 = float(col[ia]), float(col[ia + 1])
            if y0 <= 0.0 <= y1 or y1 <= 0.0 <= y0:
                t = 0.0 if abs(y1 - y0) < 1e-9 else (-y0 / (y1 - y0))
                a_zero = float(alphas[ia] + t * (alphas[ia + 1] - alphas[ia]))
                fault_pts.append(margin_xyz(a_zero, float(b_val)) + OUT * 0.05)
                break

    fault_line = stroke_halo_curve(fault_pts, color=WGOLD, width=4.8)

    # Translucent zero-margin horizontal sea-level plane
    zero_plane = Rectangle(
        width=9.6,
        height=6.6,
        stroke_color=GOLD,
        stroke_width=1.4,
        stroke_opacity=0.5,
        fill_color=GOLD,
        fill_opacity=0.10,
    ).move_to(self.at(0, 0, 0))

    p_t0 = margin_xyz(0.0, 0.0)
    orb_t0 = lit_orb(p_t0 + OUT * 0.07, radius=0.11, color=BLUE, resolution=(10, 8))
    p_flip = margin_xyz(0.32, 0.0)
    orb_flip = lit_orb(p_flip + OUT * 0.07, radius=0.11, color=CORAL, resolution=(10, 8))
    flip_arrow = Arrow3D(p_t0 + OUT * 0.10, p_flip + OUT * 0.10, color=WGOLD, thickness=0.025)

    tag_u = self.world_tag("Blue basin: peak = 'U' (30)   theta_0 = -9.00 logits", self.at(-2.3, -1.2, -1.35), color=BLUE, size=19)
    tag_6 = self.world_tag("Coral slope: flips to '6'   (ridge at +0.088 d_1)", self.at(2.1, 1.1, 1.65), color=CORAL, size=19)
    tag_e178 = self.world_tag("L42:Expert 178 carries 76.2% of ||grad||^2 (89.5 / 102.5)", self.at(0.0, -2.3, 1.95), color=GOLD, size=19)

    eq6 = MathTex(
        r"\Delta(\theta) = \mathrm{logit}_\theta(\text{``6''}) - \mathrm{logit}_\theta(\text{``U''})",
        r"\quad\cdot\quad",
        r"\Delta(\theta_0) = -9.00,\;\; \|\nabla_{\text{E178}}\Delta\|_2 = 89.47",
        font_size=28,
    )
    eq6[0].set_color(INK)
    eq6[2].set_color(GOLD)

    self.play(FadeIn(zero_plane), FadeIn(surf_m), Create(fault_line), FadeIn(orb_t0), run_time=1.6)
    self.card(eq6, run_time=0.6)
    self.caption("6EQUJ5 Wow! decision slope: the gold fault line Delta = 0 separates peak 'U' from '6'.")
    self.cam(center=self.at(0.0, 0.0, 0.1), phi=62, theta=-56, zoom=0.96, run_time=2.2)
    self.play(FadeIn(tag_u), FadeIn(tag_6), run_time=0.9)
    self.orbit(0.03)
    self.until(13.5)

    self.caption("A 0.088-norm step along Expert 178's gradient crosses the fault line from 'U' to '6'.")
    self.play(FadeOut(tag_6), Create(flip_arrow), FadeIn(orb_flip), FadeIn(tag_e178), run_time=1.4)
    self.until(19.8)

    self.stop_orbit()
    self.cam(center=self.at(0.05, 0.0, 0.05), phi=55, theta=-38, zoom=1.22, run_time=2.2)
    self.caption("To own intelligence is to trace its routes, map its slopes, and repair one brick in place.")
    self.until(25.4)


class ShapeOfIntelligenceJourney(MythosKit, ThreeDScene):
    ACT_FUNCS = {
        1: act_01,
        2: act_02,
        3: act_03,
        4: act_04,
        5: act_05,
        6: act_06,
    }
