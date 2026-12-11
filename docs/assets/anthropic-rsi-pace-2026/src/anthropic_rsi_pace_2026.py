from manim import *
import numpy as np

BG = "#0b0e14"
CARD_BG = "#0f172a"
INK = "#faf9f5"
CYAN = "#38bdf8"
CORAL = "#f97316"
GOLD = "#eab308"
EMERALD = "#34d399"
VIOLET = "#a78bfa"
SLATE = "#94a3b8"


def _solve_rising_aeci(lam: float, rising: bool = True, c: float = 6.0, sk0: float = 0.75, sigma: float = 1.1):
    """Integrate Eq. (25) from t=2026.92 (AECI=186) to t=2030.2 in small steps."""
    g_k = np.log(5.0)
    g_l = np.log(2.0)
    g_kap0 = sk0 * g_k + (1.0 - sk0) * g_l
    # Calibrate beta from sample average 0.48 = lam*g_kap + b_tilde * 24 (avg slope ~24)
    b_tilde0 = (0.48 - lam * g_kap0) / 24.0
    beta = max(0.02, lam * sk0 - c * b_tilde0)
    rho = 1.0 - 1.0 / sigma

    dt = 0.01
    t = 2026.92
    aeci = 186.0
    slope = 32.3
    sk = sk0
    pts = [(t, aeci)]
    while t < 2030.2 and aeci < 380.0:
        g_kap = sk * g_k + (1.0 - sk) * g_l
        dln_slope = lam * g_kap + ((lam * sk - beta) / c) * slope
        slope = min(1400.0, slope * np.exp(np.clip(dln_slope * dt, -0.5, 0.5)))
        aeci = min(380.0, aeci + slope * dt)
        if rising:
            dln_odds = rho * (slope / c + g_k - g_l)
            odds = (sk / max(1e-5, 1.0 - sk)) * np.exp(np.clip(dln_odds * dt, -0.5, 0.5))
            sk = float(odds / (1.0 + odds))
        t += dt
        pts.append((t, aeci))
    return pts


def _solve_policy_path(policy: str):
    """Integrate Section 6 baseline, freeze, shrink, and waiting-period (Eq. 20) paths."""
    lam = 0.5
    c = 6.0
    sk0 = 0.75
    sigma = 1.1
    rho = 1.0 - 1.0 / sigma
    g_k_base = np.log(5.0)
    g_l_base = np.log(2.0)
    # Baseline calibrated so AECI hits 300 in Jan 2028 (t ~ 2028.05) from Dec 2026 (186)
    # Using Table D2 (lam=0.5, c=6, sk0=0.75): b_tilde0 = -0.005 -> beta = 0.5*0.75 - 6*(-0.005) = 0.405
    beta = 0.405

    dt = 0.005
    t_start = 2026.92
    t_pol = 2027.0
    t_end = 2031.0
    steps = int((t_end - t_start) / dt)

    aeci = 186.0
    slope = 36.0
    sk = sk0
    # History buffer of slope for lagged feedback g_{Q, t-tau}
    slope_hist = [slope] * 250
    aeci_hist = [aeci] * 250

    tau_map = {
        "wait_1m": 1.0 / 12.0,
        "wait_3m": 3.0 / 12.0,
        "wait_1y": 1.0,
    }
    tau = tau_map.get(policy, 0.0)
    lag_steps = int(round(tau / dt))

    pts = [(t_start, aeci)]
    cut_applied = False
    for idx in range(steps):
        t = t_start + (idx + 1) * dt
        if t < t_pol:
            g_k, g_l = g_k_base, g_l_base
            eff_slope_fb = slope
        else:
            if policy == "baseline":
                g_k, g_l = g_k_base, g_l_base
                eff_slope_fb = slope
            elif policy == "freeze":
                g_k, g_l = 0.0, 0.0
                eff_slope_fb = slope
            elif policy == "shrink75":
                if not cut_applied:
                    slope *= 2.0 ** (-lam)
                    cut_applied = True
                g_k, g_l = -1.386, -1.386  # 75% per year decline: ln(0.25) = -1.386
                eff_slope_fb = slope
            else:
                g_k, g_l = g_k_base, g_l_base
                # Model frozen at Jan 2027 until waiting period elapses, then lagged by tau
                pol_idx = int(round((t_pol - t_start) / dt))
                cur_idx = len(slope_hist) - 1
                ref_idx = max(pol_idx, cur_idx - lag_steps)
                if t - t_pol < tau:
                    eff_slope_fb = 0.0
                else:
                    eff_slope_fb = slope_hist[ref_idx]

        g_kap = sk * g_k + (1.0 - sk) * g_l
        dln_slope = lam * g_kap + (lam * sk * eff_slope_fb - beta * slope) / c
        slope = float(np.clip(slope * np.exp(np.clip(dln_slope * dt, -0.35, 0.35)), 0.2, 1800.0))
        aeci = min(380.0, aeci + slope * dt)

        # Rising compute elasticity
        if t >= t_pol and policy in tau_map and (t - t_pol < tau):
            dln_odds = rho * (g_k - g_l)
        else:
            dln_odds = rho * (eff_slope_fb / c + g_k - g_l)
        odds = (sk / max(1e-5, 1.0 - sk)) * np.exp(np.clip(dln_odds * dt, -0.35, 0.35))
        sk = float(np.clip(odds / (1.0 + odds), 0.1, 0.999))

        slope_hist.append(slope)
        aeci_hist.append(aeci)
        if idx % 6 == 0:
            pts.append((t, aeci))
        if aeci >= 379.5:
            break
    return pts


class AnthropicRSIPaceJourney(ThreeDScene):
    def construct(self):
        self.camera.background_color = BG
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)

        self._hud_header = None
        self._hud_eq = None
        self._hud_caption = None

        def fixed(mob):
            self.add_fixed_in_frame_mobjects(mob)
            self.remove(mob)
            return mob

        def pill(mob, border_col=SLATE, pad_x=0.20, pad_y=0.10):
            bg = RoundedRectangle(
                corner_radius=0.12,
                width=mob.width + 2 * pad_x,
                height=mob.height + 2 * pad_y,
                fill_color=CARD_BG,
                fill_opacity=0.90,
                stroke_color=border_col,
                stroke_width=1.35,
            ).move_to(mob)
            return VGroup(bg, mob)

        def show_header(title_text: str, eq_tex: str | None = None, color=CYAN):
            anims = []
            if self._hud_header is not None:
                anims.append(FadeOut(self._hud_header, shift=UP * 0.12))
                self._hud_header = None
            if self._hud_eq is not None:
                anims.append(FadeOut(self._hud_eq, shift=UP * 0.12))
                self._hud_eq = None

            hdr_txt = Tex(title_text, font_size=26, color=color)
            if hdr_txt.width > 5.4:
                hdr_txt.scale_to_fit_width(5.4)
            hdr = pill(hdr_txt, border_col=color).to_corner(UL, buff=0.30)
            fixed(hdr)
            anims.append(FadeIn(hdr, shift=DOWN * 0.10))
            self._hud_header = hdr

            if eq_tex:
                eq_txt = MathTex(eq_tex, font_size=24, color=INK)
                if eq_txt.width > 6.1:
                    eq_txt.scale_to_fit_width(6.1)
                eq = pill(eq_txt, border_col=SLATE).to_corner(UR, buff=0.30)
                fixed(eq)
                anims.append(FadeIn(eq, shift=DOWN * 0.10))
                self._hud_eq = eq
            return anims

        def show_caption(text: str, border_col=SLATE):
            anims = []
            if self._hud_caption is not None:
                anims.append(FadeOut(self._hud_caption, shift=DOWN * 0.10))
                self._hud_caption = None
            cap_txt = Tex(text, font_size=23, color=INK)
            if cap_txt.width > 12.0:
                cap_txt.scale_to_fit_width(12.0)
            cap = pill(cap_txt, border_col=border_col, pad_x=0.24, pad_y=0.09).to_edge(DOWN, buff=0.24)
            fixed(cap)
            anims.append(FadeIn(cap, shift=UP * 0.10))
            self._hud_caption = cap
            return anims

        def clear_hud():
            anims = []
            for mob in (self._hud_header, self._hud_eq, self._hud_caption):
                if mob is not None:
                    anims.append(FadeOut(mob))
            self._hud_header = None
            self._hud_eq = None
            self._hud_caption = None
            return anims

        # =====================================================================
        # OPENING TITLE CARD
        # =====================================================================
        t1 = Tex(r"Recursive Self-Improvement and the Pace of AI Progress", font_size=42, color=INK)
        if t1.width > 12.2:
            t1.scale_to_fit_width(12.2)
        t2 = MathTex(
            r"\text{Net Feedback Ratio:} \quad \Phi \;=\; \frac{\lambda\, s_K\, \underline{\theta}}{\beta} \;\gtrless\; 1",
            font_size=33,
            color=CYAN,
        ).next_to(t1, DOWN, buff=0.34)
        rule = Line(LEFT * 4.8, RIGHT * 4.8, color=GOLD, stroke_width=2.2).next_to(t2, DOWN, buff=0.28)
        t3 = Tex(
            r"The Anthropic Institute Working Paper 2026-04 $\cdot$ Jones, Hermle, Jones, Korinek, Tonetti \& McCrory (Dec 2026)",
            font_size=20,
            color=SLATE,
        ).next_to(rule, DOWN, buff=0.24)
        if t3.width > 12.2:
            t3.scale_to_fit_width(12.2)
        t4 = Tex(
            r"Note: Parametric economic model calibrated to Dec 2026 AECI; scenario bands reflect parameter grids, not probabilities.",
            font_size=18,
            color=GOLD,
        ).next_to(t3, DOWN, buff=0.18)
        if t4.width > 12.0:
            t4.scale_to_fit_width(12.0)
        opening = VGroup(t1, t2, rule, t3, t4).move_to(ORIGIN)
        fixed(opening)

        self.play(FadeIn(t1, shift=UP * 0.16), run_time=0.9)
        self.play(FadeIn(t2, shift=UP * 0.12), Create(rule), FadeIn(t3), FadeIn(t4), run_time=1.0)
        self.wait(2.0)
        self.play(FadeOut(opening, shift=UP * 0.16), run_time=0.7)

        # =====================================================================
        # ACT 1: THE OCTOBER 2025 KINK & THE CLIFF TO AECI 300
        # =====================================================================
        self.move_camera(phi=64 * DEGREES, theta=-54 * DEGREES, zoom=0.86, run_time=1.0)

        # Coordinate mapping for Act 1:
        # x = (year - 2025.5) * 1.65  (2024 -> -2.475, 2027 -> +2.475)
        # y = horizon depth shift
        # z = (aeci - 180) / 55.0     (110 -> -1.27, 186 -> +0.11, 300 -> +2.18)
        def map_act1(year: float, aeci: float, depth: float = 0.0) -> np.ndarray:
            return np.array([(year - 2025.5) * 1.65, depth, (aeci - 190.0) / 62.0], dtype=np.float64)

        base_grid = Surface(
            lambda u, v: np.array([u, v, (110.0 - 190.0) / 62.0]),
            u_range=[-2.8, 2.9],
            v_range=[-1.4, 1.4],
            resolution=(10, 6),
            fill_color=SLATE,
            fill_opacity=0.08,
            stroke_color=SLATE,
            stroke_width=0.5,
        )
        plane_300 = Surface(
            lambda u, v: np.array([u, v, (300.0 - 190.0) / 62.0]),
            u_range=[-2.8, 2.9],
            v_range=[-1.4, 1.4],
            resolution=(10, 6),
            fill_color=CORAL,
            fill_opacity=0.14,
            stroke_color=CORAL,
            stroke_width=0.8,
        )
        oct_kink_x = (2025.755 - 2025.5) * 1.65
        kink_pillar = Line3D(
            start=np.array([oct_kink_x, 0.0, (110.0 - 190.0) / 62.0]),
            end=np.array([oct_kink_x, 0.0, (300.0 - 190.0) / 62.0]),
            color=GOLD,
            thickness=0.025,
        )

        # Actual AECI frontier points from Figure 1 (Dec 4, 2026)
        frontier_pre = [
            (2024.17, 124.0),
            (2024.47, 130.0),
            (2024.81, 133.0),
            (2025.15, 141.0),
            (2025.39, 144.0),
            (2025.74, 148.0),
        ]
        frontier_post = [
            (2025.90, 152.0),
            (2026.09, 158.0),
            (2026.18, 164.0),
            (2026.28, 168.0),
            (2026.42, 170.0),
            (2026.52, 172.0),
            (2026.62, 176.0),
            (2026.70, 178.0),
            (2026.76, 179.0),
            (2026.82, 182.0),
            (2026.88, 184.0),
            (2026.92, 186.0),
        ]

        pre_trend = Line3D(
            start=map_act1(2024.15, 124.0),
            end=map_act1(2025.755, 148.5),
            color=GOLD,
            thickness=0.032,
        )
        post_trend = Line3D(
            start=map_act1(2025.755, 148.5),
            end=map_act1(2026.95, 187.1),
            color=CYAN,
            thickness=0.038,
        )
        # Vertical glowing cliff from Model 7 (186) straight up to AECI 300 plane
        cliff_arrow = Line3D(
            start=map_act1(2026.92, 186.0),
            end=map_act1(2026.92, 300.0),
            color=CORAL,
            thickness=0.030,
        )

        dots_pre = VGroup(
            *[
                Sphere(center=map_act1(yr, sc), radius=0.068, resolution=(10, 12)).set_style(
                    fill_color=GOLD, fill_opacity=0.95, stroke_width=0
                )
                for yr, sc in frontier_pre
            ]
        )
        dots_post = VGroup(
            *[
                Sphere(center=map_act1(yr, sc), radius=0.072, resolution=(10, 12)).set_style(
                    fill_color=CYAN, fill_opacity=0.95, stroke_width=0
                )
                for yr, sc in frontier_post
            ]
        )
        model7_glow = Sphere(center=map_act1(2026.92, 186.0), radius=0.115, resolution=(14, 16)).set_style(
            fill_color=CORAL, fill_opacity=0.90, stroke_color=INK, stroke_width=0.6
        )

        b_pre = pill(
            Tex(r"Pre-Oct 2025: 15.3 pts/yr", font_size=20, color=GOLD),
            border_col=GOLD,
        ).move_to(LEFT * 4.35 + DOWN * 1.45)
        b_post = pill(
            Tex(r"Post-Oct 2025: 32.3 pts/yr ($2.1\times$)", font_size=20, color=CYAN),
            border_col=CYAN,
        ).move_to(RIGHT * 4.15 + DOWN * 1.05)
        b_300 = pill(
            Tex(r"AECI 300: $+114$ pts ($>100\text{k yr}$ horizon)", font_size=20, color=CORAL),
            border_col=CORAL,
        ).move_to(RIGHT * 3.85 + UP * 1.65)
        fixed(b_pre)
        fixed(b_post)
        fixed(b_300)

        self.play(
            *show_header(
                r"Act 1 $\cdot$ The October 2025 Kink",
                r"\mathrm{AECI}_t = c_0 + c\ln Q_t, \quad 15.3 \to 32.3\;\text{pts/yr}",
                color=CYAN,
            ),
            *show_caption(
                r"After Oct 2025, Anthropic's frontier slope doubled to 32.3 pts/yr; Model 7 sits at 186."
            ),
            Create(base_grid),
            Create(plane_300),
            Create(kink_pillar),
            run_time=1.3,
        )
        self.play(
            Create(pre_trend),
            FadeIn(dots_pre),
            FadeIn(b_pre, shift=UP * 0.10),
            run_time=1.4,
        )
        self.play(
            Create(post_trend),
            FadeIn(dots_post),
            FadeIn(model7_glow),
            Create(cliff_arrow),
            FadeIn(b_post, shift=UP * 0.10),
            FadeIn(b_300, shift=DOWN * 0.10),
            run_time=1.6,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.5)
        self.stop_ambient_camera_rotation()

        act1_3d = VGroup(base_grid, plane_300, kink_pillar, pre_trend, post_trend, cliff_arrow, dots_pre, dots_post, model7_glow)
        self.play(FadeOut(act1_3d), FadeOut(b_pre), FadeOut(b_post), FadeOut(b_300), run_time=0.9)

        # =====================================================================
        # ACT 2: THE FEEDBACK ENGINE & BIFURCATION SURFACE
        # =====================================================================
        self.move_camera(phi=60 * DEGREES, theta=-44 * DEGREES, zoom=0.88, run_time=1.0)

        # Surface z = 3.2 * (lam * sk - beta) with beta = 0.28 over lam in [0.1, 1], sk in [0.2, 1]
        beta_ref = 0.28

        def bif_surface_pt(u: float, v: float) -> np.ndarray:
            # u in [-2.0, 2.0] maps lam in [0.1, 1.0]
            # v in [-1.6, 1.6] maps sk in [0.2, 1.0]
            lam_v = 0.1 + (u + 2.0) / 4.0 * 0.9
            sk_v = 0.2 + (v + 1.6) / 3.2 * 0.8
            b_val = lam_v * sk_v - beta_ref
            return np.array([u, v, 2.4 * b_val], dtype=np.float64)

        bif_surface = Surface(
            bif_surface_pt,
            u_range=[-2.0, 2.0],
            v_range=[-1.6, 1.6],
            resolution=(22, 18),
            fill_opacity=0.42,
            stroke_width=0.7,
        )
        bif_surface.set_fill_by_value(
            axes=ThreeDAxes(x_range=[-2.2, 2.2], y_range=[-1.8, 1.8], z_range=[-1.5, 2.0]),
            colorscale=[(EMERALD, -0.65), (GOLD, 0.0), (CORAL, 0.85), (CYAN, 1.6)],
            axis=2,
        )
        zero_bif_plane = Surface(
            lambda u, v: np.array([u, v, 0.0]),
            u_range=[-2.1, 2.1],
            v_range=[-1.7, 1.7],
            resolution=(10, 8),
            fill_color=SLATE,
            fill_opacity=0.14,
            stroke_color=GOLD,
            stroke_width=0.9,
        )
        # Hyperbola ridge where lam * sk = beta_ref (Phi = 1)
        phi_one_curve = ParametricFunction(
            lambda lam_v: np.array([
                -2.0 + (lam_v - 0.1) / 0.9 * 4.0,
                -1.6 + (beta_ref / lam_v - 0.2) / 0.8 * 3.2,
                0.02,
            ]),
            t_range=[0.285, 0.99],
            color=GOLD,
            stroke_width=4.5,
        )

        # Two animated trajectories hovering in front of the bifurcation sheet:
        # Explosive (b > 0) vs Semi-endogenous (b < 0)
        exp_traj = ParametricFunction(
            lambda s: np.array([
                -2.0 + s * 2.55,
                -1.95,
                -0.75 + 0.36 / max(0.14, 1.08 - s) - 0.33,
            ]),
            t_range=[0.0, 0.92],
            color=CORAL,
            stroke_width=4.2,
        )
        semi_traj = ParametricFunction(
            lambda s: np.array([
                -2.0 + s * 3.8,
                -1.95,
                -0.75 + 0.85 * (1.0 - np.exp(-2.1 * s)),
            ]),
            t_range=[0.0, 1.0],
            color=EMERALD,
            stroke_width=4.2,
        )
        t_inf_line = Line3D(
            start=np.array([-2.0 + 1.08 * 2.55, -1.95, -0.85]),
            end=np.array([-2.0 + 1.08 * 2.55, -1.95, 2.05]),
            color=CORAL,
            thickness=0.020,
        )

        b_exp = pill(
            MathTex(r"b = \lambda s_K - \beta > 0:\; Q_t \to \infty\text{ in finite }t_\infty", font_size=20, color=CORAL),
            border_col=CORAL,
        ).move_to(RIGHT * 3.55 + UP * 1.55)
        b_semi = pill(
            MathTex(r"b < 0:\; g_Q \to g_Q^* = \frac{\lambda g_\kappa}{\beta - \lambda s_K}", font_size=20, color=EMERALD),
            border_col=EMERALD,
        ).move_to(LEFT * 3.75 + DOWN * 1.55)
        fixed(b_exp)
        fixed(b_semi)

        self.play(
            *show_header(
                r"Act 2 $\cdot$ The Feedback Engine",
                r"\frac{d\ln g_{Qt}}{dt} = \lambda g_{\kappa t} + (\lambda s_{Kt} - \beta)\,g_{Qt}",
                color=GOLD,
            ),
            *show_caption(
                r"Sample identity $0.48 = \lambda g_\kappa + \tilde{b}\,\overline{\Delta\mathrm{AECI}}$: at $s_K=0.75$, $\lambda < 0.35$ triggers explosion."
            ),
            Create(zero_bif_plane),
            Create(bif_surface),
            run_time=1.5,
        )
        self.play(
            Create(phi_one_curve),
            Create(exp_traj),
            Create(semi_traj),
            Create(t_inf_line),
            FadeIn(b_exp, shift=DOWN * 0.10),
            FadeIn(b_semi, shift=UP * 0.10),
            run_time=1.8,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.6)
        self.stop_ambient_camera_rotation()

        act2_3d = VGroup(zero_bif_plane, bif_surface, phi_one_curve, exp_traj, semi_traj, t_inf_line)
        self.play(FadeOut(act2_3d), FadeOut(b_exp), FadeOut(b_semi), run_time=0.9)

        # =====================================================================
        # ACT 3: CONSTANT VS RISING COMPUTE ELASTICITY — 69% TO 300 BY 2028
        # =====================================================================
        self.move_camera(phi=62 * DEGREES, theta=-58 * DEGREES, zoom=0.84, run_time=1.0)

        # Map (year in [2026.9, 2030.2], lam in [0.15, 0.95], aeci in [180, 360]) -> R^3
        def map_act3(yr: float, lam_v: float, aeci: float) -> np.ndarray:
            x = (yr - 2028.4) * 1.55
            y = (lam_v - 0.55) * 3.4
            z = (aeci - 255.0) / 58.0
            return np.array([x, y, z], dtype=np.float64)

        # Precompute exact ODE curves across a lambda grid for both constant and rising s_K
        lams = np.linspace(0.15, 0.95, 9)
        const_curves = VGroup()
        rising_curves = VGroup()
        for lv in lams:
            pts_c = _solve_rising_aeci(float(lv), rising=False, c=6.0, sk0=0.75)
            pts_r = _solve_rising_aeci(float(lv), rising=True, c=6.0, sk0=0.75)

            vc = [map_act3(t, float(lv), a) for t, a in pts_c[::8] if a <= 355.0]
            vr = [map_act3(t, float(lv), a) for t, a in pts_r[::6] if a <= 355.0]
            if len(vc) >= 2:
                m_c = VMobject(color=CORAL, stroke_width=2.6, stroke_opacity=0.88)
                m_c.set_points_smoothly(vc)
                const_curves.add(m_c)
            if len(vr) >= 2:
                m_r = VMobject(color=CYAN, stroke_width=3.2, stroke_opacity=0.92)
                m_r.set_points_smoothly(vr)
                rising_curves.add(m_r)

        # Translucent AECI 300 ceiling and End-of-2028 vertical curtain
        ceil_300 = Surface(
            lambda u, v: np.array([u, v, (300.0 - 255.0) / 58.0]),
            u_range=[-2.5, 2.7],
            v_range=[-1.6, 1.6],
            resolution=(8, 6),
            fill_color=INK,
            fill_opacity=0.10,
            stroke_color=SLATE,
            stroke_width=0.8,
        )
        wall_2028_x = (2028.99 - 2028.4) * 1.55
        wall_2028 = Surface(
            lambda u, v: np.array([wall_2028_x, u, v]),
            u_range=[-1.6, 1.6],
            v_range=[-1.3, 1.8],
            resolution=(6, 6),
            fill_color=GOLD,
            fill_opacity=0.14,
            stroke_color=GOLD,
            stroke_width=1.0,
        )
        intersect_line = Line3D(
            start=np.array([wall_2028_x, -1.6, (300.0 - 255.0) / 58.0]),
            end=np.array([wall_2028_x, 1.6, (300.0 - 255.0) / 58.0]),
            color=GOLD,
            thickness=0.032,
        )

        b_const = pill(
            Tex(r"Constant $s_K$: 44\% hit 300 by 2028 (Med: Feb 2029)", font_size=19, color=CORAL),
            border_col=CORAL,
        ).move_to(LEFT * 3.35 + DOWN * 1.65)
        b_rising = pill(
            Tex(r"Rising $s_{Kt}\to 1$: 94\% hit 300 by 2028 (Med: Jan 2028)", font_size=19, color=CYAN),
            border_col=CYAN,
        ).move_to(RIGHT * 3.35 + UP * 1.65)
        b_69 = pill(
            Tex(r"Combined 216 cases: 69\% reach 300 by end-2028", font_size=20, color=GOLD),
            border_col=GOLD,
        ).move_to(LEFT * 3.55 + UP * 1.65)
        fixed(b_const)
        fixed(b_rising)
        fixed(b_69)

        self.play(
            *show_header(
                r"Act 3 $\cdot$ Constant vs. Rising Elasticity",
                r"\frac{s_{Kt}}{1-s_{Kt}} = \left(\frac{Q_t K_t}{L_t}\right)^{1-1/\sigma}\!,\;\; \sigma = 1.1",
                color=CYAN,
            ),
            *show_caption(
                r"As AI automates more research tasks, $s_{Kt}\to 1$: 82\% of rising-elasticity paths explode, 94\% pass 300 by 2028."
            ),
            Create(ceil_300),
            Create(wall_2028),
            Create(intersect_line),
            run_time=1.3,
        )
        self.play(
            LaggedStart(*[Create(c) for c in const_curves], lag_ratio=0.08),
            FadeIn(b_const, shift=UP * 0.10),
            run_time=1.6,
        )
        self.play(
            LaggedStart(*[Create(c) for c in rising_curves], lag_ratio=0.08),
            FadeIn(b_rising, shift=DOWN * 0.10),
            FadeIn(b_69, shift=DOWN * 0.10),
            run_time=1.7,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.6)
        self.stop_ambient_camera_rotation()

        act3_3d = VGroup(ceil_300, wall_2028, intersect_line, const_curves, rising_curves)
        self.play(FadeOut(act3_3d), FadeOut(b_const), FadeOut(b_rising), FadeOut(b_69), run_time=0.9)

        # =====================================================================
        # ACT 4: WEAK LINKS & BAUMOL'S BOTTLENECK (theta_min < 1)
        # =====================================================================
        self.move_camera(phi=58 * DEGREES, theta=-46 * DEGREES, zoom=0.88, run_time=1.0)

        # Foreground: 12 3D compute allocation bars across task continuum i in [0, 1]
        # Left 9 bars = fast verifiable tasks (coding/math, high theta, CYAN)
        # Right 3 bars = slow "research taste" tasks (theta_min = 0.5, CORAL/GOLD)
        bar_xs = np.linspace(-2.45, 2.45, 12)
        bars_initial = VGroup()
        bars_baumol = VGroup()
        for idx, bx in enumerate(bar_xs):
            is_slow = idx >= 9
            h0 = 0.85 if not is_slow else 0.42
            h1 = 0.22 if not is_slow else 2.05
            col = CORAL if is_slow else CYAN
            p0 = Prism(dimensions=[0.30, 0.34, h0]).move_to(np.array([bx, -1.15, -1.15 + h0 / 2.0]))
            p0.set_style(fill_color=col, fill_opacity=0.82, stroke_color=INK, stroke_width=0.5)
            p1 = Prism(dimensions=[0.30, 0.34, h1]).move_to(np.array([bx, -1.15, -1.15 + h1 / 2.0]))
            p1.set_style(fill_color=col, fill_opacity=0.90, stroke_color=GOLD if is_slow else INK, stroke_width=0.7)
            bars_initial.add(p0)
            bars_baumol.add(p1)

        task_floor = Surface(
            lambda u, v: np.array([u, v, -1.15]),
            u_range=[-2.85, 2.85],
            v_range=[-1.65, 1.55],
            resolution=(10, 6),
            fill_color=SLATE,
            fill_opacity=0.09,
            stroke_color=SLATE,
            stroke_width=0.5,
        )

        # Background ridge (y = +0.85): No slow tasks (explodes) vs 2% slow tasks (surge to 335, then slows to 2.1x)
        no_slow_ridge = ParametricFunction(
            lambda u: np.array([
                -2.4 + u * 2.6,
                0.85,
                -1.05 + 0.35 / max(0.11, 1.05 - u) - 0.32,
            ]),
            t_range=[0.0, 0.92],
            color=CYAN,
            stroke_width=3.6,
        )
        surge_2pct_ridge = ParametricFunction(
            lambda u: np.array([
                -2.4 + u * 4.8,
                0.85,
                -1.05 + 2.35 * (1.0 - np.exp(-2.3 * u)) * (0.65 + 0.35 * u),
            ]),
            t_range=[0.0, 1.0],
            color=EMERALD,
            stroke_width=4.4,
        )
        surge_10pct_ridge = ParametricFunction(
            lambda u: np.array([
                -2.4 + u * 4.8,
                0.85,
                -1.05 + 1.82 * (1.0 - np.exp(-2.0 * u)) * (0.68 + 0.32 * u),
            ]),
            t_range=[0.0, 1.0],
            color=GOLD,
            stroke_width=3.4,
        )

        b_fast = pill(
            Tex(r"Fast tasks: coding \& math ($\theta_i \ge 1$)", font_size=19, color=CYAN),
            border_col=CYAN,
        ).move_to(LEFT * 3.85 + DOWN * 1.55)
        b_slow = pill(
            Tex(r"Weak links: research taste ($\underline{\theta} = 0.5$)", font_size=19, color=CORAL),
            border_col=CORAL,
        ).move_to(RIGHT * 3.75 + DOWN * 1.55)
        b_surge = pill(
            Tex(r"2\% slow tasks: surges to 335 in 2028, then settles at $2.1\times$", font_size=19, color=EMERALD),
            border_col=EMERALD,
        ).move_to(RIGHT * 3.10 + UP * 1.65)
        fixed(b_fast)
        fixed(b_slow)
        fixed(b_surge)

        self.play(
            *show_header(
                r"Act 4 $\cdot$ Weak Links \& Baumol",
                r"\frac{d\ln g_{Qt}}{dt} = \lambda g_{\kappa t} + (\lambda s_{Kt}\bar{\theta}_t - \beta)\,g_{Qt}",
                color=EMERALD,
            ),
            *show_caption(
                r"With complementary tasks ($\sigma_\tau < 1$), compute shifts onto the slowest tasks: explosion requires $\lambda\underline{\theta} > \beta$."
            ),
            Create(task_floor),
            Create(bars_initial),
            Create(no_slow_ridge),
            FadeIn(b_fast, shift=UP * 0.10),
            FadeIn(b_slow, shift=UP * 0.10),
            run_time=1.5,
        )
        self.wait(0.8)
        # Animate Baumol reallocation!
        self.play(
            Transform(bars_initial, bars_baumol),
            Create(surge_2pct_ridge),
            Create(surge_10pct_ridge),
            FadeIn(b_surge, shift=DOWN * 0.10),
            run_time=2.2,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.5)
        self.stop_ambient_camera_rotation()

        act4_3d = VGroup(task_floor, bars_initial, no_slow_ridge, surge_2pct_ridge, surge_10pct_ridge)
        self.play(FadeOut(act4_3d), FadeOut(b_fast), FadeOut(b_slow), FadeOut(b_surge), run_time=0.9)

        # =====================================================================
        # ACT 5: PACING THE FRONTIER — FREEZES VS WAITING PERIODS (tau)
        # =====================================================================
        self.move_camera(phi=62 * DEGREES, theta=-50 * DEGREES, zoom=0.84, run_time=1.0)

        def map_act5(yr: float, aeci: float, lane_y: float) -> np.ndarray:
            return np.array([(yr - 2028.7) * 1.45, lane_y, (aeci - 255.0) / 58.0], dtype=np.float64)

        policies = [
            ("baseline", -1.45, CORAL, 4.0),
            ("freeze", -0.72, GOLD, 3.6),
            ("wait_1m", 0.0, CYAN, 3.6),
            ("wait_3m", 0.72, EMERALD, 4.0),
            ("wait_1y", 1.38, EMERALD, 3.2),
            ("shrink75", 1.95, VIOLET, 3.8),
        ]
        policy_mobs = VGroup()
        hit_dots = VGroup()
        for pname, ly, col, sw in policies:
            pts = _solve_policy_path(pname)
            vpts = [map_act5(t, a, ly) for t, a in pts if a <= 360.0]
            if len(vpts) >= 2:
                curve = VMobject(color=col, stroke_width=sw)
                curve.set_points_smoothly(vpts)
                policy_mobs.add(curve)
            # Mark crossing of AECI 300 if it occurs
            for t, a in pts:
                if a >= 300.0:
                    d300 = Sphere(center=map_act5(t, 300.0, ly), radius=0.085, resolution=(10, 12)).set_style(
                        fill_color=col, fill_opacity=0.95, stroke_color=INK, stroke_width=0.5
                    )
                    hit_dots.add(d300)
                    break

        p5_ceil = Surface(
            lambda u, v: np.array([u, v, (300.0 - 255.0) / 58.0]),
            u_range=[-2.7, 3.3],
            v_range=[-1.7, 2.2],
            resolution=(10, 6),
            fill_color=INK,
            fill_opacity=0.09,
            stroke_color=SLATE,
            stroke_width=0.7,
        )
        p5_floor = Surface(
            lambda u, v: np.array([u, v, (180.0 - 255.0) / 58.0]),
            u_range=[-2.7, 3.3],
            v_range=[-1.7, 2.2],
            resolution=(10, 6),
            fill_color=SLATE,
            fill_opacity=0.07,
            stroke_color=SLATE,
            stroke_width=0.5,
        )

        b_p_freeze = pill(
            Tex(r"Freeze inputs: $+3.4$ mo explosive ($+12.6$ mo all)", font_size=18, color=GOLD),
            border_col=GOLD,
        ).move_to(LEFT * 3.70 + UP * 1.65)
        b_p_wait = pill(
            Tex(r"Wait $\tau>0$: kills finite-time singularity; 3-mo wait $\Rightarrow +9.0$ mo", font_size=18, color=EMERALD),
            border_col=EMERALD,
        ).move_to(RIGHT * 3.25 + UP * 1.65)
        b_p_combo = pill(
            Tex(r"Freeze + 3-mo wait: 2028-300 drops $69\% \to 20\%$ ($+30.7$ mo)", font_size=19, color=CYAN),
            border_col=CYAN,
        ).move_to(LEFT * 3.35 + DOWN * 1.65)
        b_p_shrink = pill(
            Tex(r"50\% cut + 75\%/yr shrink: levels off at 246", font_size=18, color=VIOLET),
            border_col=VIOLET,
        ).move_to(RIGHT * 3.75 + DOWN * 1.65)
        fixed(b_p_freeze)
        fixed(b_p_wait)
        fixed(b_p_combo)
        fixed(b_p_shrink)

        self.play(
            *show_header(
                r"Act 5 $\cdot$ Pacing the Frontier",
                r"\frac{d\ln g_{Qt}}{dt} = \lambda g_{\kappa t} + \lambda s_{Kt}\,g_{Q,t-\tau} - \beta\,g_{Qt}",
                color=VIOLET,
            ),
            *show_caption(
                r"A 1-month wait matches a permanent input freeze in explosive cases; any $\tau>0$ removes the singularity."
            ),
            Create(p5_floor),
            Create(p5_ceil),
            run_time=1.2,
        )
        self.play(
            LaggedStart(*[Create(c) for c in policy_mobs], lag_ratio=0.16),
            FadeIn(hit_dots),
            run_time=2.2,
        )
        self.play(
            FadeIn(b_p_freeze, shift=DOWN * 0.08),
            FadeIn(b_p_wait, shift=DOWN * 0.08),
            FadeIn(b_p_combo, shift=UP * 0.08),
            FadeIn(b_p_shrink, shift=UP * 0.08),
            run_time=1.0,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.8)
        self.stop_ambient_camera_rotation()

        act5_3d = VGroup(p5_floor, p5_ceil, policy_mobs, hit_dots)
        self.play(
            FadeOut(act5_3d),
            FadeOut(b_p_freeze),
            FadeOut(b_p_wait),
            FadeOut(b_p_combo),
            FadeOut(b_p_shrink),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 6: SYNTHESIS — THE FOUR-PARAMETER COMPASS
        # =====================================================================
        self.move_camera(phi=56 * DEGREES, theta=-48 * DEGREES, zoom=0.90, run_time=1.0)

        horizon_ring = Torus(major_radius=2.35, minor_radius=0.045, resolution=(14, 42)).set_style(
            fill_color=SLATE, fill_opacity=0.65, stroke_color=CYAN, stroke_width=0.6
        )
        core_orb = Sphere(center=ORIGIN, radius=0.58, resolution=(20, 28)).set_style(
            fill_color=CYAN, fill_opacity=0.35, stroke_color=GOLD, stroke_width=1.0
        )

        node_specs = [
            (np.array([2.35, 0.0, 0.35]), CYAN, r"\lambda:\;\text{Research Returns}"),
            (np.array([0.0, 2.35, 0.35]), GOLD, r"s_{Kt}:\;\text{Compute Elasticity}"),
            (np.array([-2.35, 0.0, 0.35]), EMERALD, r"\underline{\theta}:\;\text{Weakest Link}"),
            (np.array([0.0, -2.35, -0.35]), CORAL, r"\beta:\;\text{Harder Ideas}"),
        ]
        orbs = VGroup()
        spokes = VGroup()
        for pos, col, _ in node_specs:
            orb = Sphere(center=pos, radius=0.28, resolution=(14, 18)).set_style(
                fill_color=col, fill_opacity=0.88, stroke_color=INK, stroke_width=0.5
            )
            spoke = Line3D(start=ORIGIN, end=pos, color=col, thickness=0.024)
            orbs.add(orb)
            spokes.add(spoke)

        c_lam = pill(MathTex(r"\lambda \in (0, 1]\;\text{Diminishing Returns}", font_size=19, color=CYAN), border_col=CYAN).move_to(LEFT * 3.85 + UP * 1.55)
        c_sk = pill(MathTex(r"s_{Kt} \to 1\;\text{Rising Automation}", font_size=19, color=GOLD), border_col=GOLD).move_to(RIGHT * 3.85 + UP * 1.55)
        c_th = pill(MathTex(r"\underline{\theta} \le 1\;\text{Weakest Research Link}", font_size=19, color=EMERALD), border_col=EMERALD).move_to(LEFT * 3.85 + DOWN * 1.55)
        c_be = pill(MathTex(r"\beta > 0\;\text{Ideas Get Harder}", font_size=19, color=CORAL), border_col=CORAL).move_to(RIGHT * 3.85 + DOWN * 1.55)
        c_center = pill(
            MathTex(r"\Phi = \frac{\lambda\, s_K\, \underline{\theta}}{\beta}", font_size=30, color=INK),
            border_col=GOLD,
            pad_x=0.26,
            pad_y=0.14,
        ).move_to(ORIGIN)
        for badge in (c_lam, c_sk, c_th, c_be, c_center):
            fixed(badge)

        self.play(
            *show_header(
                r"Act 6 $\cdot$ The Four-Parameter Compass",
                r"\text{Explosive if } \Phi > 1, \quad \text{Transition if } \Phi < 1",
                color=GOLD,
            ),
            *show_caption(
                r"Acceleration is a choice, not a law of nature: safety pacing and weak links decide the path to 300.",
                border_col=GOLD,
            ),
            Create(horizon_ring),
            Create(core_orb),
            Create(spokes),
            FadeIn(orbs),
            run_time=1.5,
        )
        self.play(
            FadeIn(c_center, scale=0.92),
            FadeIn(c_lam, shift=RIGHT * 0.12),
            FadeIn(c_sk, shift=LEFT * 0.12),
            FadeIn(c_th, shift=RIGHT * 0.12),
            FadeIn(c_be, shift=LEFT * 0.12),
            run_time=1.2,
        )
        self.begin_ambient_camera_rotation(rate=0.16)
        self.wait(4.8)
        self.stop_ambient_camera_rotation()

        act6_3d = VGroup(horizon_ring, core_orb, spokes, orbs)
        self.play(
            FadeOut(act6_3d),
            FadeOut(c_center),
            FadeOut(c_lam),
            FadeOut(c_sk),
            FadeOut(c_th),
            FadeOut(c_be),
            *clear_hud(),
            run_time=1.1,
        )
        self.wait(0.4)
