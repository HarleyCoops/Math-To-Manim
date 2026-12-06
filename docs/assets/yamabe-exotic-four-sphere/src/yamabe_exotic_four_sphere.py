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


def _sheared_exotic_point(u: float, v: float, radius: float = 1.08) -> np.ndarray:
    """Smooth exotic-looking 4-lobed deformation of a sphere in R^3."""
    wobble = 1.0 + 0.16 * np.sin(2.0 * u) * np.cos(4.0 * v) + 0.08 * np.cos(3.0 * u)
    r = radius * wobble
    x = r * np.sin(u) * np.cos(v) + 0.12 * np.sin(2.0 * v)
    y = r * np.sin(u) * np.sin(v)
    z = r * np.cos(u)
    return np.array([x, y, z], dtype=np.float64)


def _hyperbolic_core_point(u: float, v: float) -> np.ndarray:
    """Octagonal flared Kahler-Einstein core profile representing S \\ D."""
    oct_mod = 1.0 + 0.14 * np.cos(8.0 * v)
    neck_flare = 0.78 + 0.42 * np.cosh(0.85 * u)
    r = neck_flare * oct_mod
    return np.array([r * np.cos(v), r * np.sin(v), 0.92 * u], dtype=np.float64)


class YamabeExoticSphereJourney(ThreeDScene):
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

        def pill(mob, border_col=SLATE, pad_x=0.22, pad_y=0.11):
            bg = RoundedRectangle(
                corner_radius=0.12,
                width=mob.width + 2 * pad_x,
                height=mob.height + 2 * pad_y,
                fill_color=CARD_BG,
                fill_opacity=0.88,
                stroke_color=border_col,
                stroke_width=1.3,
            ).move_to(mob)
            return VGroup(bg, mob)

        def show_header(title_text: str, eq_tex: str | None = None, color=CYAN):
            anims = []
            if self._hud_header is not None:
                anims.append(FadeOut(self._hud_header, shift=UP * 0.14))
                self._hud_header = None
            if self._hud_eq is not None:
                anims.append(FadeOut(self._hud_eq, shift=UP * 0.14))
                self._hud_eq = None

            hdr_txt = Tex(title_text, font_size=28, color=color)
            if hdr_txt.width > 5.8:
                hdr_txt.scale_to_fit_width(5.8)
            hdr = pill(hdr_txt, border_col=color).to_corner(UL, buff=0.34)
            fixed(hdr)
            anims.append(FadeIn(hdr, shift=DOWN * 0.12))
            self._hud_header = hdr

            if eq_tex:
                eq_txt = MathTex(eq_tex, font_size=26, color=INK)
                if eq_txt.width > 5.8:
                    eq_txt.scale_to_fit_width(5.8)
                eq = pill(eq_txt, border_col=SLATE).to_corner(UR, buff=0.34)
                fixed(eq)
                anims.append(FadeIn(eq, shift=DOWN * 0.12))
                self._hud_eq = eq
            return anims

        def show_caption(text: str, border_col=SLATE):
            anims = []
            if self._hud_caption is not None:
                anims.append(FadeOut(self._hud_caption, shift=DOWN * 0.10))
                self._hud_caption = None
            cap_txt = Tex(text, font_size=24, color=INK)
            if cap_txt.width > 12.0:
                cap_txt.scale_to_fit_width(12.0)
            cap = pill(cap_txt, border_col=border_col, pad_x=0.26, pad_y=0.10).to_edge(DOWN, buff=0.28)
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
        t1 = Tex(r"The Exact Yamabe Invariant of an Exotic Four-Sphere", font_size=44, color=INK)
        if t1.width > 12.2:
            t1.scale_to_fit_width(12.2)
        t2 = MathTex(
            r"Y(X) = -8\sqrt{2}\,\pi \approx -35.543 \;\neq\; +8\sqrt{6}\,\pi = Y(S^4)",
            font_size=32,
            color=CYAN,
        ).next_to(t1, DOWN, buff=0.34)
        rule = Line(LEFT * 4.6, RIGHT * 4.6, color=GOLD, stroke_width=2.0).next_to(t2, DOWN, buff=0.30)
        t3 = Tex(
            r"OpenAI Family 381 Preprint \& Lean 4 Module OAI.Yamabe.ExoticSphere (Dec 2026)",
            font_size=22,
            color=SLATE,
        ).next_to(rule, DOWN, buff=0.26)
        t4 = Tex(
            r"Status: Lean 4 formalizes core deductions from stated geometric axioms; peer review ongoing.",
            font_size=19,
            color=GOLD,
        ).next_to(t3, DOWN, buff=0.20)
        opening = VGroup(t1, t2, rule, t3, t4).move_to(ORIGIN)
        fixed(opening)

        self.play(FadeIn(t1, shift=UP * 0.18), run_time=0.9)
        self.play(FadeIn(t2, shift=UP * 0.14), Create(rule), FadeIn(t3), FadeIn(t4), run_time=1.0)
        self.wait(1.8)
        self.play(FadeOut(opening, shift=UP * 0.18), run_time=0.7)

        # =====================================================================
        # ACT 1: TWO SMOOTH WORLDS ON S^4 (+61.56 vs -35.54)
        # =====================================================================
        self.move_camera(phi=62 * DEGREES, theta=-52 * DEGREES, zoom=0.88, run_time=1.0)

        zero_plane = Surface(
            lambda u, v: np.array([u, v, 0.0]),
            u_range=[-3.6, 3.6],
            v_range=[-2.0, 2.0],
            resolution=(12, 8),
            fill_color=SLATE,
            fill_opacity=0.10,
            stroke_color=SLATE,
            stroke_width=0.6,
        )
        yamabe_axis = Line3D(
            start=np.array([0.0, 0.0, -1.75]),
            end=np.array([0.0, 0.0, 1.85]),
            color=INK,
            thickness=0.02,
        )

        s4_sphere = Sphere(
            center=np.array([-2.15, 0.0, 1.05]),
            radius=0.92,
            resolution=(18, 24),
        )
        s4_sphere.set_style(
            fill_color=CYAN,
            fill_opacity=0.26,
            stroke_color=CYAN,
            stroke_width=1.1,
        )

        exotic_surface = Surface(
            lambda u, v: _sheared_exotic_point(u, v, radius=0.88) + np.array([2.15, 0.0, -0.82]),
            u_range=[0.05, PI - 0.05],
            v_range=[0.0, TAU],
            resolution=(22, 30),
            fill_color=CORAL,
            fill_opacity=0.34,
            stroke_color=GOLD,
            stroke_width=1.0,
        )
        ceiling_ring = Circle(radius=1.18, color=CORAL, stroke_width=2.6).move_to(
            np.array([2.15, 0.0, -0.18])
        )

        badge_s4 = pill(
            MathTex(r"S^4:\; Y = +8\sqrt{6}\,\pi \approx +61.56", font_size=23, color=CYAN),
            border_col=CYAN,
        ).move_to(LEFT * 3.15 + UP * 1.85)
        badge_x = pill(
            MathTex(r"X:\; Y = -8\sqrt{2}\,\pi \approx -35.54", font_size=23, color=CORAL),
            border_col=CORAL,
        ).move_to(RIGHT * 3.15 + DOWN * 1.85)
        fixed(badge_s4)
        fixed(badge_x)

        self.play(
            *show_header(
                r"Act 1 $\cdot$ Two Smooth Structures",
                r"Y(M) = \sup_{[g]} \inf_{g' \in [g]} \frac{\int_M R_{g'}\,dV_{g'}}{\mathrm{Vol}(g')^{1/2}}",
                color=CYAN,
            ),
            *show_caption(
                r"Freedman: $X$ is homeomorphic to $S^4$, yet its smooth Yamabe invariant is strictly negative."
            ),
            Create(zero_plane),
            Create(yamabe_axis),
            run_time=1.3,
        )
        self.play(
            Create(s4_sphere),
            Create(exotic_surface),
            Create(ceiling_ring),
            FadeIn(badge_s4, shift=UP * 0.12),
            FadeIn(badge_x, shift=DOWN * 0.12),
            run_time=1.8,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.6)
        self.stop_ambient_camera_rotation()

        act1_group = VGroup(zero_plane, yamabe_axis, s4_sphere, exotic_surface, ceiling_ring)
        self.play(
            FadeOut(act1_group),
            FadeOut(badge_s4),
            FadeOut(badge_x),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 2: KAHLER-EINSTEIN CORE S \ D AND FOUR TORUS CAPS
        # =====================================================================
        self.move_camera(phi=58 * DEGREES, theta=-36 * DEGREES, zoom=0.90, run_time=1.0)

        ke_core = Surface(
            _hyperbolic_core_point,
            u_range=[-1.15, 1.15],
            v_range=[0.0, TAU],
            resolution=(20, 32),
            fill_color=VIOLET,
            fill_opacity=0.28,
            stroke_color=CYAN,
            stroke_width=0.9,
        )

        divisor_ribs = VGroup()
        for k in range(8):
            ang = k * TAU / 8.0
            rib = ParametricFunction(
                lambda t, a=ang: _hyperbolic_core_point(t, a),
                t_range=[-1.15, 1.15],
                color=GOLD,
                stroke_width=2.4,
            )
            divisor_ribs.add(rib)

        torus_caps = VGroup()
        cap_angles = [0.0, PI / 2.0, PI, 3.0 * PI / 2.0]
        cap_colors = [EMERALD, GOLD, EMERALD, GOLD]
        for ang, col in zip(cap_angles, cap_colors):
            anchor = np.array([1.75 * np.cos(ang), 1.75 * np.sin(ang), 0.0])
            cap = Torus(major_radius=0.42, minor_radius=0.13, resolution=(14, 20))
            cap.set_style(fill_color=col, fill_opacity=0.52, stroke_color=col, stroke_width=0.9)
            cap.rotate(PI / 2.0, axis=UP)
            cap.rotate(ang, axis=OUT)
            cap.move_to(anchor)
            torus_caps.add(cap)

        badge_ke = pill(
            MathTex(r"R_{\mathrm{KE}} = -4,\quad \mathrm{Vol}(S \setminus D) = 8\pi^2 \approx 78.96", font_size=22, color=EMERALD),
            border_col=EMERALD,
        ).move_to(UP * 2.15)
        fixed(badge_ke)

        self.play(
            *show_header(
                r"Act 2 $\cdot$ K\"ahler--Einstein Core \& Caps",
                r"(K_S + D)^2 = 4 \;\Longrightarrow\; -4\pi\sqrt{2d} = -8\sqrt{2}\,\pi",
                color=EMERALD,
            ),
            *show_caption(
                r"Blowing up $\overline{\mathcal{M}}_{0,5}$ gives 8 boundary curves; 4 torus fillings seal $X$ with $\pi_1(X)=1$."
            ),
            Create(ke_core),
            Create(divisor_ribs),
            run_time=1.8,
        )
        self.play(
            LaggedStart(*[FadeIn(c, scale=0.75) for c in torus_caps], lag_ratio=0.18),
            FadeIn(badge_ke, shift=DOWN * 0.1),
            run_time=1.8,
        )
        self.begin_ambient_camera_rotation(rate=0.16)
        self.wait(4.8)
        self.stop_ambient_camera_rotation()

        self.play(
            FadeOut(ke_core),
            FadeOut(divisor_ribs),
            FadeOut(torus_caps),
            FadeOut(badge_ke),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 3: EXHAUSTION FROM BELOW (Y(X) >= -8*sqrt(2)*pi, UNATTAINED)
        # =====================================================================
        self.move_camera(phi=64 * DEGREES, theta=-60 * DEGREES, zoom=0.88, run_time=1.0)

        axes3 = ThreeDAxes(
            x_range=[0.0, 5.0, 1.0],
            y_range=[-1.6, 1.6, 0.8],
            z_range=[-2.0, 0.6, 0.5],
            x_length=5.6,
            y_length=2.8,
            z_length=2.8,
            axis_config={"color": SLATE, "stroke_width": 1.6},
        ).shift(RIGHT * 0.8 + DOWN * 0.15)

        ceiling_line = Line3D(
            start=axes3.c2p(0.0, 0.0, -0.35),
            end=axes3.c2p(5.0, 0.0, -0.35),
            color=CORAL,
            thickness=0.025,
        )
        exhaustion_curve = ParametricFunction(
            lambda t: axes3.c2p(t, 0.0, -0.35 - 1.35 * np.exp(-0.72 * t)),
            t_range=[0.2, 4.8],
            color=CYAN,
            stroke_width=4.0,
        )
        sample_dots = VGroup()
        for j_idx, xv in enumerate([0.6, 1.6, 2.8, 4.2]):
            zv = -0.35 - 1.35 * np.exp(-0.72 * xv)
            dot = Dot3D(point=axes3.c2p(xv, 0.0, zv), radius=0.075, color=GOLD)
            sample_dots.add(dot)

        shells = VGroup()
        for rad, op, col in [(0.48, 0.36, CYAN), (0.76, 0.24, EMERALD), (1.04, 0.16, GOLD)]:
            sh = Sphere(center=np.array([-2.65, 0.0, -0.1]), radius=rad, resolution=(14, 18))
            sh.set_style(fill_color=col, fill_opacity=op, stroke_color=col, stroke_width=0.9)
            shells.add(sh)

        badge_lim = pill(
            MathTex(r"\int_{K_j} (R_g^-)^2\,dV_g \to (-4)^2 \cdot 8\pi^2 = 128\pi^2", font_size=22, color=GOLD),
            border_col=GOLD,
        ).move_to(UP * 2.15)
        fixed(badge_lim)

        self.play(
            *show_header(
                r"Act 3 $\cdot$ Exhaustion from Below",
                r"Y(X,[g_j]) \ge -\|R_{g_j}^-\|_{L^2} \longrightarrow -8\sqrt{2}\,\pi",
                color=GOLD,
            ),
            *show_caption(
                r"Compact cores $K_1 \subset K_2 \subset K_3$ drive cap volume to $0$, proving $Y(X) \ge -8\sqrt{2}\,\pi$."
            ),
            Create(axes3),
            Create(ceiling_line),
            run_time=1.4,
        )
        self.play(
            LaggedStart(*[FadeIn(s, scale=0.8) for s in shells], lag_ratio=0.25),
            Create(exhaustion_curve),
            FadeIn(sample_dots),
            FadeIn(badge_lim, shift=DOWN * 0.1),
            run_time=2.0,
        )
        self.begin_ambient_camera_rotation(rate=0.12)
        self.wait(4.4)
        self.stop_ambient_camera_rotation()

        self.play(
            FadeOut(axes3),
            FadeOut(ceiling_line),
            FadeOut(exhaustion_curve),
            FadeOut(sample_dots),
            FadeOut(shells),
            FadeOut(badge_lim),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 4: CALIBRATED DEGREE-2 MONOPOLE & SIX-TERM DEFECT FLOOR
        # =====================================================================
        self.move_camera(phi=60 * DEGREES, theta=-44 * DEGREES, zoom=0.88, run_time=1.0)

        bundle_rings = VGroup()
        ring_specs = [
            (np.array([-2.35, 0.35, 0.35]), CYAN, 0.25),
            (np.array([-2.05, -0.25, 0.0]), CORAL, -0.35),
            (np.array([-2.55, -0.15, -0.32]), GOLD, 0.45),
        ]
        for center, col, tilt in ring_specs:
            ring = Torus(major_radius=0.62, minor_radius=0.075, resolution=(14, 24))
            ring.set_style(fill_color=col, fill_opacity=0.60, stroke_color=col, stroke_width=1.0)
            ring.rotate(tilt, axis=RIGHT)
            ring.rotate(0.4, axis=UP)
            ring.move_to(center)
            bundle_rings.add(ring)

        bar_heights = [1.15, 0.92, 0.76, 0.64, 0.52, 0.84]
        bar_colors = [CYAN, EMERALD, GOLD, CORAL, VIOLET, CYAN]
        defect_bars = VGroup()
        base_floor = Prism(dimensions=[4.2, 1.1, 0.08]).move_to(np.array([1.55, 0.0, -0.95]))
        base_floor.set_fill(SLATE, opacity=0.35)
        base_floor.set_stroke(SLATE, width=1.0)

        for idx, (bh, bcol) in enumerate(zip(bar_heights, bar_colors)):
            bx = -0.05 + idx * 0.64
            bar = Prism(dimensions=[0.42, 0.48, bh])
            bar.set_fill(bcol, opacity=0.72)
            bar.set_stroke(INK, width=0.8)
            bar.move_to(np.array([bx, 0.0, -0.91 + bh / 2.0]))
            defect_bars.add(bar)

        badge_deg = pill(
            MathTex(r"\mathrm{count}(X) = 2 \not\equiv 0 \pmod{3} \;\Longrightarrow\; \int_X (R_g^-)^2\,dV_g \ge 128\pi^2", font_size=21, color=CYAN),
            border_col=CYAN,
        ).move_to(UP * 2.15)
        fixed(badge_deg)

        self.play(
            *show_header(
                r"Act 4 $\cdot$ Nonabelian Monopole Floor",
                r"\frac{3}{32}\int_X (R_g^-)^2\,dV_g - 12\pi^2 = \sum_{k=1}^6 T_k \ge 0",
                color=CORAL,
            ),
            *show_caption(
                r"Degree $2 \not\equiv 0 \pmod 3$ forces a monopole $(A,\psi)$; six nonnegative square terms lock in $128\pi^2$."
            ),
            Create(bundle_rings),
            FadeIn(base_floor),
            run_time=1.6,
        )
        self.play(
            LaggedStart(*[GrowFromCenter(b) for b in defect_bars], lag_ratio=0.12),
            FadeIn(badge_deg, shift=DOWN * 0.1),
            run_time=1.8,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.6)
        self.stop_ambient_camera_rotation()

        self.play(
            FadeOut(bundle_rings),
            FadeOut(base_floor),
            FadeOut(defect_bars),
            FadeOut(badge_deg),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 5: THE 3 <= 2 HOLONOMY CONTRADICTION (STRICT INEQUALITY)
        # =====================================================================
        self.move_camera(phi=56 * DEGREES, theta=-50 * DEGREES, zoom=0.90, run_time=1.0)

        triad_origin = np.array([-2.2, 0.0, -0.35])
        triad_dirs = [
            (np.array([1.25, 0.0, 0.0]), GOLD),
            (np.array([0.0, 1.25, 0.0]), GOLD),
            (np.array([0.0, 0.0, 1.25]), GOLD),
        ]
        triad_arrows = VGroup()
        for vec, col in triad_dirs:
            arr = Line3D(start=triad_origin, end=triad_origin + vec, color=col, thickness=0.035)
            tip = Dot3D(point=triad_origin + vec, radius=0.08, color=col)
            triad_arrows.add(VGroup(arr, tip))

        su2_gate = VGroup()
        for k in range(4):
            ang = k * PI / 4.0
            loop = Circle(radius=0.88, color=CYAN if k % 2 == 0 else VIOLET, stroke_width=3.0)
            loop.rotate(PI / 3.0, axis=RIGHT)
            loop.rotate(ang, axis=OUT)
            loop.move_to(np.array([2.15, 0.0, 0.05]))
            su2_gate.add(loop)

        slash_bar = Line3D(
            start=np.array([-0.55, -0.55, -0.65]),
            end=np.array([0.55, 0.55, 0.75]),
            color=CORAL,
            thickness=0.04,
        )

        badge_hol = pill(
            MathTex(
                r"\rho = \frac{1}{3}I_3 \implies 3 \;\le\; \prod_{i=1}^{4}\left(\int_{SU(2)}|\chi_i|^4\right)^{1/4} = 2",
                font_size=21,
                color=CORAL,
            ),
            border_col=CORAL,
        ).move_to(UP * 2.15)
        fixed(badge_hol)

        self.play(
            *show_header(
                r"Act 5 $\cdot$ Why Equality Fails ($3 \le 2$)",
                r"\mathbb{C}^2 \otimes \mathbb{C}^2 = \mathbb{C} \oplus \mathrm{Sym}^2\mathbb{C}^2 \implies \int_{SU(2)}|\chi|^4 = 2",
                color=VIOLET,
            ),
            *show_caption(
                r"A parallel triplet gives 3 invariant sections, but $SU(2)^4$ Schur--H\"older bounds allow at most 2."
            ),
            Create(triad_arrows),
            Create(su2_gate),
            run_time=1.7,
        )
        self.play(
            Create(slash_bar),
            FadeIn(badge_hol, shift=DOWN * 0.1),
            run_time=1.3,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.6)
        self.stop_ambient_camera_rotation()

        self.play(
            FadeOut(triad_arrows),
            FadeOut(su2_gate),
            FadeOut(slash_bar),
            FadeOut(badge_hol),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 6: LEAN 4 VERDICT — SMOOTH POINCARE & ROSENBERG DISPROVED
        # =====================================================================
        self.move_camera(phi=60 * DEGREES, theta=-48 * DEGREES, zoom=0.88, run_time=1.0)

        pillar_left = Prism(dimensions=[1.25, 1.05, 1.85]).move_to(np.array([-1.85, 0.0, 0.0]))
        pillar_left.set_fill(CORAL, opacity=0.60)
        pillar_left.set_stroke(GOLD, width=1.2)

        pillar_right = Prism(dimensions=[1.25, 1.05, 1.85]).move_to(np.array([1.85, 0.0, 0.0]))
        pillar_right.set_fill(VIOLET, opacity=0.60)
        pillar_right.set_stroke(CYAN, width=1.2)

        bridge_arc = ParametricFunction(
            lambda t: np.array([t, 0.0, 0.95 + 0.45 * np.cos(PI * t / 3.7)]),
            t_range=[-1.85, 1.85],
            color=EMERALD,
            stroke_width=3.6,
        )

        lean_card = pill(
            Tex(
                r"\texttt{OAI.Yamabe.ExoticSphere} $\longrightarrow$ \texttt{smooth\_dimension\_four\_false}",
                font_size=22,
                color=EMERALD,
            ),
            border_col=EMERALD,
        ).move_to(UP * 2.15)
        rosenberg_card = pill(
            MathTex(
                r"\hat{A}(X) = 0,\; \sigma(X) = 0,\; b_2(X) = 0,\; Y(X) = -8\sqrt{2}\,\pi < 0",
                font_size=21,
                color=GOLD,
            ),
            border_col=GOLD,
        ).move_to(DOWN * 2.05)
        fixed(lean_card)
        fixed(rosenberg_card)

        self.play(
            *show_header(
                r"Act 6 $\cdot$ Twin Conjectures Disproved",
                r"Y(X,[g]) < -8\sqrt{2}\,\pi \quad \forall\,g",
                color=EMERALD,
            ),
            *show_caption(
                r"Disproves 4D Smooth Poincar\'e and Rosenberg's Conjecture at $b_2=0$ (unattained Yamabe supremum)."
            ),
            GrowFromCenter(pillar_left),
            GrowFromCenter(pillar_right),
            Create(bridge_arc),
            FadeIn(lean_card, shift=DOWN * 0.1),
            FadeIn(rosenberg_card, shift=UP * 0.1),
            run_time=1.9,
        )
        self.begin_ambient_camera_rotation(rate=0.14)
        self.wait(4.8)
        self.stop_ambient_camera_rotation()

        self.play(
            *clear_hud(),
            FadeOut(pillar_left),
            FadeOut(pillar_right),
            FadeOut(bridge_arc),
            FadeOut(lean_card),
            FadeOut(rosenberg_card),
            run_time=0.9,
        )

        # =====================================================================
        # CLOSING SUMMARY CARD
        # =====================================================================
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES)
        end_title = MathTex(
            r"Y(X) = -8\sqrt{2}\,\pi \;\neq\; +8\sqrt{6}\,\pi = Y(S^4)",
            font_size=38,
            color=INK,
        )
        end_sub = Tex(
            r"Source: OpenAI Family 381 (\texttt{openai/math}, Dec 4--5, 2026) $\cdot$ Gemini 4 Neon + RL Pipeline",
            font_size=22,
            color=CYAN,
        ).next_to(end_title, DOWN, buff=0.32)
        end_note = Tex(
            r"Deductions checked in Lean 4 from stated analytical axioms; external peer review pending.",
            font_size=19,
            color=SLATE,
        ).next_to(end_sub, DOWN, buff=0.22)
        end_group = VGroup(end_title, end_sub, end_note).move_to(ORIGIN)
        fixed(end_group)

        self.play(FadeIn(end_group, shift=UP * 0.15), run_time=0.9)
        self.wait(2.0)
        self.play(FadeOut(end_group), run_time=0.7)
