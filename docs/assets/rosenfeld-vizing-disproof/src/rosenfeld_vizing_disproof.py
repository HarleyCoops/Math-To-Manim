from manim import *
import numpy as np

BG = "#0b0e14"
CARD_BG = "#0f172a"
INK = "#faf9f5"
CYAN = "#38bdf8"
CORAL = "#d97757"
GOLD = "#eab308"
EMERALD = "#34d399"
DANGER = "#f43f5e"
VIOLET = "#a78bfa"
SLATE = "#94a3b8"


class RosenfeldVizingDisproofJourney(ThreeDScene):
    """3D Manim film explaining the Dec 11, 2026 Lean 4 disproof of
    Rosenfeld's generalization of Vizing's theorem (OMA.disproof, 689 lines).
    """

    def construct(self):
        self.camera.background_color = BG
        self.set_camera_orientation(phi=64 * DEGREES, theta=-42 * DEGREES)

        self._hud_header = None
        self._hud_eq = None
        self._hud_caption = None

        def fixed(mob):
            self.add_fixed_in_frame_mobjects(mob)
            self.remove(mob)
            return mob

        def pill(mob, border_col=SLATE, pad_x=0.22, pad_y=0.11, fill_op=0.90):
            bg = RoundedRectangle(
                corner_radius=0.12,
                width=mob.width + 2 * pad_x,
                height=mob.height + 2 * pad_y,
                fill_color=CARD_BG,
                fill_opacity=fill_op,
                stroke_color=border_col,
                stroke_width=1.4,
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
            if hdr_txt.width > 5.5:
                hdr_txt.scale_to_fit_width(5.5)
            hdr = pill(hdr_txt, border_col=color).to_corner(UL, buff=0.28)
            fixed(hdr)
            anims.append(FadeIn(hdr, shift=DOWN * 0.10))
            self._hud_header = hdr

            if eq_tex:
                eq_txt = MathTex(eq_tex, font_size=24, color=INK)
                if eq_txt.width > 6.2:
                    eq_txt.scale_to_fit_width(6.2)
                eq = pill(eq_txt, border_col=SLATE).to_corner(UR, buff=0.28)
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
            if cap_txt.width > 12.1:
                cap_txt.scale_to_fit_width(12.1)
            cap = pill(cap_txt, border_col=border_col, pad_x=0.24, pad_y=0.09).to_edge(DOWN, buff=0.22)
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
        bg_lattice = VGroup()
        for xi in range(-1, 2):
            for yi in range(-1, 2):
                for zi in range(-1, 2):
                    pt = np.array([xi * 1.15, yi * 1.15, zi * 1.15])
                    bg_lattice.add(Dot3D(pt, radius=0.055, resolution=(5, 5), color=CYAN).set_opacity(0.35))
        for a in range(-1, 2):
            for b in range(-1, 2):
                bg_lattice.add(
                    Line(
                        np.array([-1.15, a * 1.15, b * 1.15]),
                        np.array([1.15, a * 1.15, b * 1.15]),
                        stroke_width=1.4,
                        color=SLATE,
                    ).set_opacity(0.28)
                )
                bg_lattice.add(
                    Line(
                        np.array([a * 1.15, -1.15, b * 1.15]),
                        np.array([a * 1.15, 1.15, b * 1.15]),
                        stroke_width=1.4,
                        color=SLATE,
                    ).set_opacity(0.28)
                )
                bg_lattice.add(
                    Line(
                        np.array([a * 1.15, b * 1.15, -1.15]),
                        np.array([a * 1.15, b * 1.15, 1.15]),
                        stroke_width=1.4,
                        color=SLATE,
                    ).set_opacity(0.28)
                )

        title_kicker = Tex(r"LEFT TO SOLVE $\cdot$ LEAN 4 DISPROOF $\cdot$ DEC 11, 2026", font_size=21, color=GOLD)
        title_main = Tex(r"Uncolorable by Counting", font_size=50, color=INK)
        title_sub = Tex(
            r"Disproving Rosenfeld's Generalization of Vizing's Theorem on a $2^{192}$ Grid",
            font_size=26,
            color=CYAN,
        )
        title_meta = Tex(
            r"689-line Lean 4 proof (\texttt{OMA.disproof}) by \texttt{@bufoproover} $\cdot$ statement review open",
            font_size=18,
            color=SLATE,
        )
        title_stack = VGroup(title_kicker, title_main, title_sub, title_meta).arrange(DOWN, buff=0.26)
        if title_stack.width > 12.2:
            title_stack.scale_to_fit_width(12.2)
        title_card = pill(title_stack, border_col=CYAN, pad_x=0.45, pad_y=0.35, fill_op=0.88).move_to(ORIGIN)
        fixed(title_card)

        self.begin_ambient_camera_rotation(rate=0.16)
        self.play(FadeIn(bg_lattice, run_time=1.0), FadeIn(title_card, shift=UP * 0.15, run_time=1.2))
        self.wait(3.2)
        self.stop_ambient_camera_rotation()
        self.play(FadeOut(title_card, run_time=0.8), FadeOut(bg_lattice, run_time=0.8))

        # =====================================================================
        # ACT 1: VIZING'S PROMISE (d = 2) vs ROSENFELD'S CONJECTURE
        # =====================================================================
        self.set_camera_orientation(phi=66 * DEGREES, theta=-42 * DEGREES)

        # Left: 3D triangular prism graph (d = 2, Delta = 3 -> 4 colors)
        p_center = np.array([-2.3, 0.0, 0.0])
        r_pr = 0.95
        z_bot, z_top = -0.85, 0.85
        angles = [0, 2 * PI / 3, 4 * PI / 3]
        bot_pts = [p_center + np.array([r_pr * np.cos(a), r_pr * np.sin(a), z_bot]) for a in angles]
        top_pts = [p_center + np.array([r_pr * np.cos(a), r_pr * np.sin(a), z_top]) for a in angles]

        prism_nodes = VGroup(*[Sphere(radius=0.11, resolution=(8, 8)).move_to(p).set_color(INK) for p in bot_pts + top_pts])
        # Proper 4-edge-coloring of triangular prism (Delta=3, chromatic index 3 or 4)
        prism_edges_spec = [
            (bot_pts[0], bot_pts[1], CYAN),
            (bot_pts[1], bot_pts[2], CORAL),
            (bot_pts[2], bot_pts[0], GOLD),
            (top_pts[0], top_pts[1], CORAL),
            (top_pts[1], top_pts[2], GOLD),
            (top_pts[2], top_pts[0], CYAN),
            (bot_pts[0], top_pts[0], EMERALD),
            (bot_pts[1], top_pts[1], EMERALD),
            (bot_pts[2], top_pts[2], EMERALD),
        ]
        prism_edges = VGroup(
            *[Line(u, v, stroke_width=5.5, color=col) for u, v, col in prism_edges_spec]
        )
        prism_group = VGroup(prism_edges, prism_nodes)

        # Right: 3D triangular 3-edges hinging around a shared (d-1)-vertex facet spine
        h_center = np.array([2.25, 0.0, 0.0])
        spine_a = h_center + np.array([0.0, 0.0, -1.05])
        spine_b = h_center + np.array([0.0, 0.0, 1.05])
        spine_line = Line(spine_a, spine_b, stroke_width=7.0, color=INK)
        spine_dots = VGroup(
            Sphere(radius=0.12, resolution=(8, 8)).move_to(spine_a).set_color(INK),
            Sphere(radius=0.12, resolution=(8, 8)).move_to(spine_b).set_color(INK),
        )
        petal_angles = [0.2, 1.75, 3.3, 4.85]
        petal_colors = [CYAN, CORAL, GOLD, EMERALD]
        petals = VGroup()
        for ang, col in zip(petal_angles, petal_colors):
            tip = h_center + np.array([1.28 * np.cos(ang), 1.28 * np.sin(ang), 0.12 * np.sin(2 * ang)])
            tri = Polygon(
                spine_a,
                spine_b,
                tip,
                fill_color=col,
                fill_opacity=0.38,
                stroke_color=col,
                stroke_width=2.6,
            )
            tip_dot = Sphere(radius=0.10, resolution=(8, 8)).move_to(tip).set_color(col)
            petals.add(VGroup(tri, tip_dot))
        hyper_group = VGroup(petals, spine_line, spine_dots)

        lbl_left = pill(Tex(r"Graphs ($d=2$): $\chi' \le \Delta + 1$", font_size=22, color=EMERALD), border_col=EMERALD).move_to(np.array([-3.3, -2.05, 0]))
        lbl_right = pill(Tex(r"$d$-Hypergraphs: $\chi'_{(d-1)} \stackrel{?}{\le} r + d - 1$", font_size=22, color=CORAL), border_col=CORAL).move_to(np.array([3.2, -2.05, 0]))
        fixed(lbl_left)
        fixed(lbl_right)

        self.play(
            *show_header(
                r"Act 1 $\cdot$ Vizing ($d=2$) vs Rosenfeld ($d \ge 3$)",
                r"\deg_H(T) \le r \;\stackrel{?}{\Longrightarrow}\; \chi'_{(d-1)}(H) \le r + d - 1",
                color=CYAN,
            ),
            *show_caption(
                r"Vizing (1964) guarantees $\Delta + 1$ colors for graphs. Does $r + d - 1$ hold for $d$-hypergraphs?",
                border_col=CYAN,
            ),
            Create(prism_edges, run_time=1.5),
            FadeIn(prism_nodes, run_time=1.0),
            FadeIn(lbl_left, run_time=1.0),
        )
        self.wait(1.6)

        self.play(
            Create(spine_line, run_time=0.8),
            FadeIn(spine_dots, run_time=0.8),
            LaggedStart(*[FadeIn(p, run_time=0.7) for p in petals], lag_ratio=0.22),
            FadeIn(lbl_right, run_time=0.9),
            *show_caption(
                r"Two $d$-edges conflict whenever they share a $(d-1)$-vertex facet (here, the glowing vertical spine).",
                border_col=GOLD,
            ),
        )
        self.move_camera(phi=62 * DEGREES, theta=-18 * DEGREES, run_time=2.4)

        # Stamp DISPROVED badge
        disproved_badge = pill(
            Tex(r"\textbf{DISPROVED!} $\quad d = 2^{128},\; n = 2^{192}$", font_size=26, color=DANGER),
            border_col=DANGER,
            pad_x=0.30,
            pad_y=0.13,
            fill_op=0.94,
        ).move_to(np.array([3.2, 1.55, 0]))
        fixed(disproved_badge)
        self.play(
            FadeIn(disproved_badge, scale=1.25, run_time=0.8),
            *show_caption(
                r"Dec 11, 2026: Disproved in 689 lines of Lean 4 by counting on a grid of side $n = 2^{192}$.",
                border_col=DANGER,
            ),
        )
        self.wait(2.5)

        self.play(
            FadeOut(prism_group),
            FadeOut(hyper_group),
            FadeOut(lbl_left),
            FadeOut(lbl_right),
            FadeOut(disproved_badge),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 2: THE GRID-TO-HYPERGRAPH DICTIONARY (U = [n]^{D+1})
        # =====================================================================
        self.set_camera_orientation(phi=68 * DEGREES, theta=-48 * DEGREES)

        grid_n = 4
        spacing = 0.92
        offset = -0.5 * (grid_n - 1) * spacing

        def gpos(i, j, k):
            return np.array([offset + i * spacing, offset + j * spacing, offset + k * spacing])

        lattice_dots = {}
        dots_group = VGroup()
        for i in range(grid_n):
            for j in range(grid_n):
                for k in range(grid_n):
                    d = Dot3D(gpos(i, j, k), radius=0.068, resolution=(5, 5), color=SLATE).set_opacity(0.65)
                    lattice_dots[(i, j, k)] = d
                    dots_group.add(d)

        # Outer wireframe cube for crisp 3D spatial depth
        cube_frame = Cube(
            side_length=(grid_n - 1) * spacing + 0.25,
            fill_opacity=0.0,
            stroke_color=SLATE,
            stroke_width=1.1,
            stroke_opacity=0.35,
        )

        self.play(
            *show_header(
                r"Act 2 $\cdot$ The Grid-to-Hypergraph Dictionary",
                r"U = [n]^{D+1},\quad d = D+1 = 2^{128},\quad n = 2^{192}",
                color=CYAN,
            ),
            *show_caption(
                r"Each lattice point $x \in [n]^{D+1}$ encodes one $d$-hyperedge $e(x) = \{(i, x_i)\}$.",
                border_col=CYAN,
            ),
            FadeIn(cube_frame, run_time=1.0),
            FadeIn(dots_group, run_time=1.2),
        )
        self.wait(1.4)

        # Focal point x = (1, 2, 1) and its 3 orthogonal conflict lines
        fx, fy, fz = 1, 2, 1
        focal_sphere = Sphere(radius=0.145, resolution=(8, 8)).move_to(gpos(fx, fy, fz)).set_color(INK)
        line_x = Line(gpos(0, fy, fz), gpos(grid_n - 1, fy, fz), stroke_width=6.0, color=CYAN)
        line_y = Line(gpos(fx, 0, fz), gpos(fx, grid_n - 1, fz), stroke_width=6.0, color=CORAL)
        line_z = Line(gpos(fx, fy, 0), gpos(fx, fy, grid_n - 1), stroke_width=6.0, color=EMERALD)
        conflict_lines = VGroup(line_x, line_y, line_z)

        neighbor_spheres = VGroup()
        for t in range(grid_n):
            if t != fx:
                neighbor_spheres.add(Sphere(radius=0.095, resolution=(6, 6)).move_to(gpos(t, fy, fz)).set_color(CYAN))
            if t != fy:
                neighbor_spheres.add(Sphere(radius=0.095, resolution=(6, 6)).move_to(gpos(fx, t, fz)).set_color(CORAL))
            if t != fz:
                neighbor_spheres.add(Sphere(radius=0.095, resolution=(6, 6)).move_to(gpos(fx, fy, t)).set_color(EMERALD))

        self.play(
            FadeIn(focal_sphere, scale=1.3),
            Create(conflict_lines, run_time=1.2),
            FadeIn(neighbor_spheres, run_time=0.9),
            *show_header(
                r"Act 2 $\cdot$ Axis-Aligned Lines = Shared Facets",
                r"|e(x) \cap e(y)| = d - 1 \;\Longleftrightarrow\; \exists i,\;\mathrm{proj}_i(x)=\mathrm{proj}_i(y)",
                color=CORAL,
            ),
            *show_caption(
                r"Two points share a $(d-1)$-facet iff they agree on $D$ coordinates—sitting on one axis-aligned line.",
                border_col=CORAL,
            ),
        )
        self.move_camera(phi=64 * DEGREES, theta=-14 * DEGREES, run_time=2.6)

        # Highlight an independent set S (rook-independent: no two share an axis-aligned line!)
        ind_coords = [(0, 0, 0), (1, 1, 2), (2, 3, 1), (3, 2, 3), (0, 2, 1), (2, 0, 3)]
        ind_spheres = VGroup(
            *[Sphere(radius=0.135, resolution=(8, 8)).move_to(gpos(*c)).set_color(GOLD) for c in ind_coords]
        )
        self.play(
            FadeOut(conflict_lines, run_time=0.7),
            FadeOut(neighbor_spheres, run_time=0.7),
            FadeOut(focal_sphere, run_time=0.7),
            LaggedStart(*[FadeIn(s, scale=1.4, run_time=0.45) for s in ind_spheres], lag_ratio=0.15),
            *show_caption(
                r"One color class = an independent set $S$: at most one point on every axis-aligned grid line.",
                border_col=GOLD,
            ),
        )
        self.move_camera(phi=60 * DEGREES, theta=16 * DEGREES, run_time=2.4)
        self.wait(0.8)

        # =====================================================================
        # ACT 3: THE BIG ZOOM — TWO-STAGE CONTAINER PRUNING
        # =====================================================================
        self.play(
            FadeOut(ind_spheres, run_time=0.7),
            *show_header(
                r"Act 3 $\cdot$ The Big Zoom: Container Pruning",
                r"\mathrm{cost}(s) = b_2 s + b_1 \min(s, M_1)",
                color=GOLD,
            ),
            *show_caption(
                r"The Big Zoom: Cauchy-Schwarz guarantees a dense hub; greedy pruning deletes its line neighbors.",
                border_col=GOLD,
            ),
        )

        # Zoom straight into the lattice!
        self.move_camera(phi=58 * DEGREES, theta=-28 * DEGREES, zoom=1.46, run_time=2.2)

        # Hub x1 fires orthogonal pruning rays, dropping neighbors in Phase 1 & Phase 2
        hub1 = (1, 1, 1)
        hub1_mob = Sphere(radius=0.15, resolution=(8, 8)).move_to(gpos(*hub1)).set_color(DANGER)
        ray1 = VGroup(
            Line(gpos(0, 1, 1), gpos(3, 1, 1), stroke_width=6.5, color=DANGER),
            Line(gpos(1, 0, 1), gpos(1, 3, 1), stroke_width=6.5, color=DANGER),
            Line(gpos(1, 1, 0), gpos(1, 1, 3), stroke_width=6.5, color=DANGER),
        )
        pruned_1 = VGroup(
            *[
                lattice_dots[c]
                for c in lattice_dots
                if c != hub1
                and ((c[1] == 1 and c[2] == 1) or (c[0] == 1 and c[2] == 1) or (c[0] == 1 and c[1] == 1))
            ]
        )

        self.play(FadeIn(hub1_mob, scale=1.3), Create(ray1, run_time=0.9))
        self.play(
            pruned_1.animate.set_opacity(0.08),
            FadeOut(ray1, run_time=0.7),
            run_time=1.0,
        )

        # Second fingerprint hub x2 = (2, 2, 2)
        hub2 = (2, 2, 2)
        hub2_mob = Sphere(radius=0.15, resolution=(8, 8)).move_to(gpos(*hub2)).set_color(DANGER)
        ray2 = VGroup(
            Line(gpos(0, 2, 2), gpos(3, 2, 2), stroke_width=6.5, color=DANGER),
            Line(gpos(2, 0, 2), gpos(2, 3, 2), stroke_width=6.5, color=DANGER),
            Line(gpos(2, 2, 0), gpos(2, 2, 3), stroke_width=6.5, color=DANGER),
        )
        pruned_2 = VGroup(
            *[
                lattice_dots[c]
                for c in lattice_dots
                if c != hub2
                and ((c[1] == 2 and c[2] == 2) or (c[0] == 2 and c[2] == 2) or (c[0] == 2 and c[1] == 2))
            ]
        )
        self.play(FadeIn(hub2_mob, scale=1.3), Create(ray2, run_time=0.8))
        self.play(
            pruned_2.animate.set_opacity(0.08),
            FadeOut(ray2, run_time=0.7),
            run_time=0.9,
        )

        # Gold translucent container C(F) locks around the remaining core
        container_center = 0.5 * (gpos(1, 1, 1) + gpos(2, 2, 2))
        container_box = Cube(
            side_length=1.65,
            fill_color=GOLD,
            fill_opacity=0.20,
            stroke_color=GOLD,
            stroke_width=2.6,
        ).move_to(container_center)

        fp_tex = MathTex(r"F \subseteq S,\; 384|F| \le w \implies |C(F)| \le 1056w", font_size=19, color=GOLD)
        if fp_tex.width > 4.0:
            fp_tex.scale_to_fit_width(4.0)
        fp_label = pill(fp_tex, border_col=GOLD, pad_x=0.16, pad_y=0.08).to_edge(LEFT, buff=0.25).shift(UP * 1.95)
        fixed(fp_label)

        self.play(
            Create(container_box, run_time=1.2),
            FadeIn(fp_label, run_time=0.9),
            *show_header(
                r"Act 3 $\cdot$ Fingerprint $F$ + Container $C(F)$",
                r"S \subseteq F \cup C(F),\quad |\{F : 384|F| \le w\}| \le 4^w",
                color=GOLD,
            ),
            *show_caption(
                r"Two cost phases ($b_1 = 2^{223}$, $b_2 = 2^{123}$) cage every independent set inside $\le 4^w$ small containers.",
                border_col=GOLD,
            ),
        )
        self.move_camera(phi=62 * DEGREES, theta=-6 * DEGREES, zoom=1.36, run_time=2.2)

        # PULL BACK to survey the global 4^w container family
        ghost_containers = VGroup(
            Cube(side_length=1.1, fill_color=GOLD, fill_opacity=0.11, stroke_color=GOLD, stroke_width=1.4).move_to(np.array([-2.3, 1.3, 0.4])),
            Cube(side_length=1.1, fill_color=GOLD, fill_opacity=0.11, stroke_color=GOLD, stroke_width=1.4).move_to(np.array([2.4, -1.1, 0.5])),
            Cube(side_length=1.1, fill_color=GOLD, fill_opacity=0.11, stroke_color=GOLD, stroke_width=1.4).move_to(np.array([1.9, 1.6, -0.7])),
        )
        self.move_camera(phi=68 * DEGREES, theta=-44 * DEGREES, zoom=1.0, run_time=2.0)
        self.play(
            FadeIn(ghost_containers, run_time=1.0),
            *show_caption(
                r"At most $4^w$ fingerprints cover ALL independent sets—making a union bound over $2^{|U|}$ subsets possible.",
                border_col=CYAN,
            ),
        )
        self.wait(2.2)

        self.play(
            FadeOut(cube_frame),
            FadeOut(dots_group),
            FadeOut(hub1_mob),
            FadeOut(hub2_mob),
            FadeOut(container_box),
            FadeOut(ghost_containers),
            FadeOut(fp_label),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 4: COUNTING BEATS CONSTRUCTION (select_half & pair_avoid)
        # =====================================================================
        self.set_camera_orientation(phi=64 * DEGREES, theta=-38 * DEGREES)

        # 3D probability-mass slab of width 8.0 split into 1 (coral), 2 (gold), 5 (emerald)
        # Centered at x = 0, elevated slightly (+0.45 in z) for clean separation above bottom HUD
        slab_z = 0.45
        slab_h = 1.35
        slab_d = 1.55
        slab_lines = Prism(dimensions=[0.96, slab_d, slab_h]).move_to(np.array([-3.5, 0.0, slab_z]))
        slab_lines.set_fill(CORAL, opacity=0.72).set_stroke(CORAL, width=1.8)

        slab_cont = Prism(dimensions=[1.96, slab_d, slab_h]).move_to(np.array([-2.0, 0.0, slab_z]))
        slab_cont.set_fill(GOLD, opacity=0.72).set_stroke(GOLD, width=1.8)

        slab_good = Prism(dimensions=[4.96, slab_d, slab_h]).move_to(np.array([1.5, 0.0, slab_z]))
        slab_good.set_fill(EMERALD, opacity=0.62).set_stroke(EMERALD, width=2.0)

        # Midpoint plane marking N/2 threshold at x = 0
        mid_plane = Polygon(
            np.array([0.0, -1.15, slab_z - 0.95]),
            np.array([0.0, 1.15, slab_z - 0.95]),
            np.array([0.0, 1.15, slab_z + 0.95]),
            np.array([0.0, -1.15, slab_z + 0.95]),
            fill_color=CYAN,
            fill_opacity=0.22,
            stroke_color=CYAN,
            stroke_width=2.5,
        )

        b1_lbl = pill(Tex(r"Bad lines $B_G \le \frac{1}{8}N$", font_size=20, color=CORAL), border_col=CORAL).move_to(np.array([-4.1, 2.05, 0]))
        b2_lbl = pill(Tex(r"Bad containers $B_C \le \frac{1}{4}N$", font_size=20, color=GOLD), border_col=GOLD).move_to(np.array([-0.5, 2.05, 0]))
        b3_lbl = pill(Tex(r"Clean survivors $\ge \frac{5}{8}N$", font_size=20, color=EMERALD), border_col=EMERALD).move_to(np.array([3.6, 2.05, 0]))
        for m in (b1_lbl, b2_lbl, b3_lbl):
            fixed(m)

        self.play(
            *show_header(
                r"Act 4 $\cdot$ Counting Beats Construction",
                r"|B_G| + |B_C| \le \frac{1}{8}N + \frac{1}{4}N = \frac{3}{8}N < \frac{1}{2}N",
                color=EMERALD,
            ),
            *show_caption(
                r"Exponential tilting (\texttt{tail\_count}): bad lines take $\le \frac{1}{8}$ ($z=2$), bad containers take $\le \frac{1}{4}$ ($z=\frac{5}{4}$).",
                border_col=EMERALD,
            ),
            FadeIn(slab_lines, run_time=0.9),
            FadeIn(slab_cont, run_time=1.0),
            FadeIn(slab_good, run_time=1.1),
            FadeIn(b1_lbl),
            FadeIn(b2_lbl),
            FadeIn(b3_lbl),
        )
        self.wait(2.2)

        # Complement pairing: mirror plane + E <-> U\E link inside the 5/8 emerald region
        pt_e = Sphere(radius=0.15, resolution=(8, 8)).move_to(np.array([0.8, 0.0, slab_z + 1.0])).set_color(INK)
        pt_comp = Sphere(radius=0.15, resolution=(8, 8)).move_to(np.array([2.6, 0.0, slab_z + 1.0])).set_color(CYAN)
        arc_pair = ParametricFunction(
            lambda t: np.array([0.8 + 1.8 * t, 0.0, slab_z + 1.0 + 0.65 * np.sin(PI * t)]),
            t_range=[0, 1],
            color=CYAN,
            stroke_width=4.0,
        )
        pair_card = pill(
            MathTex(r"\texttt{pair\_avoid}:\;\; E \leftrightarrow U \setminus E \implies |A| \ge 512nw,\; \text{line} \le \tfrac{3}{4}n,\; \alpha(A) \le 608w", font_size=20, color=CYAN),
            border_col=CYAN,
        ).move_to(np.array([0.0, -2.25, 0]))
        fixed(pair_card)

        self.play(
            Create(mid_plane, run_time=0.9),
            FadeIn(pt_e, scale=1.3),
            FadeIn(pt_comp, scale=1.3),
            Create(arc_pair, run_time=1.0),
            FadeIn(pair_card, run_time=0.9),
            *show_caption(
                r"Because $\frac{3}{8} < \frac{1}{2}$, complement pairing guarantees a clean pair $(E, U \setminus E)$; take the larger half $A$!",
                border_col=CYAN,
            ),
        )
        self.move_camera(phi=60 * DEGREES, theta=-12 * DEGREES, run_time=2.6)
        self.wait(2.0)

        self.play(
            FadeOut(slab_lines),
            FadeOut(slab_cont),
            FadeOut(slab_good),
            FadeOut(mid_plane),
            FadeOut(pt_e),
            FadeOut(pt_comp),
            FadeOut(arc_pair),
            FadeOut(b1_lbl),
            FadeOut(b2_lbl),
            FadeOut(b3_lbl),
            FadeOut(pair_card),
            run_time=0.9,
        )

        # =====================================================================
        # ACT 5: THE PIGEONHOLE KILL SHOT & LEAN 4 VERDICT
        # =====================================================================
        self.set_camera_orientation(phi=68 * DEGREES, theta=-40 * DEGREES)

        # Floor grid plane (raised so towers stay completely clear of bottom caption)
        base_z = -1.10
        floor_plate = Polygon(
            np.array([-3.4, -1.45, base_z]),
            np.array([3.4, -1.45, base_z]),
            np.array([3.4, 1.45, base_z]),
            np.array([-3.4, 1.45, base_z]),
            fill_color=CARD_BG,
            fill_opacity=0.65,
            stroke_color=SLATE,
            stroke_width=1.2,
        )

        # Scale: 512nw -> height 2.80 units (so 456nw -> 2.49375, 56nw gap -> 0.30625)
        h_full = 2.80
        h_color = h_full * (456.0 / 512.0)
        h_gap = h_full - h_color

        tower_A = Prism(dimensions=[1.28, 1.28, h_full]).move_to(np.array([-1.55, 0.0, base_z + h_full / 2]))
        tower_A.set_fill(EMERALD, opacity=0.78).set_stroke(EMERALD, width=2.2)

        tower_col = Prism(dimensions=[1.28, 1.28, h_color]).move_to(np.array([1.55, 0.0, base_z + h_color / 2]))
        tower_col.set_fill(GOLD, opacity=0.80).set_stroke(GOLD, width=2.2)

        # Hairline cyan sliver representing (d-1)*608w (scaled visibly thin, true size is 2^-64 smaller!)
        sliver_d = Prism(dimensions=[1.30, 1.30, 0.04]).move_to(np.array([1.55, 0.0, base_z + h_color + 0.02]))
        sliver_d.set_fill(CYAN, opacity=0.95).set_stroke(CYAN, width=1.5)

        # Glowing crimson uncolorable deficit box (56nw = 7/64 = 10.94%)
        gap_box = Prism(dimensions=[1.28, 1.28, h_gap - 0.04]).move_to(
            np.array([1.55, 0.0, base_z + h_color + 0.04 + (h_gap - 0.04) / 2])
        )
        gap_box.set_fill(DANGER, opacity=0.48).set_stroke(DANGER, width=2.8)

        ceil_line = Line(
            np.array([-2.5, 0.0, base_z + h_full]),
            np.array([2.5, 0.0, base_z + h_full]),
            stroke_width=3.5,
            color=INK,
        )

        lbl_A = pill(MathTex(r"|A| \ge 512nw\;(100\%)", font_size=21, color=EMERALD), border_col=EMERALD).move_to(np.array([-4.05, 1.25, 0]))
        lbl_C = pill(MathTex(r"r \cdot m = 456nw\;(\tfrac{57}{64} = 89.1\%)", font_size=21, color=GOLD), border_col=GOLD).move_to(np.array([3.95, 0.25, 0]))
        lbl_G = pill(MathTex(r"\text{UNCOLORABLE GAP } \approx 56nw\;(10.9\%)", font_size=21, color=DANGER), border_col=DANGER).move_to(np.array([3.65, 1.68, 0]))
        for m in (lbl_A, lbl_C, lbl_G):
            fixed(m)

        self.play(
            *show_header(
                r"Act 5 $\cdot$ The Pigeonhole Kill Shot",
                r"(r + d - 1)\,m = \left(\tfrac{3}{4}n + 2^{128} - 1\right)\cdot 608w < 512nw \le |A|",
                color=DANGER,
            ),
            *show_caption(
                r"Every color class holds $\le 608w$ points, so $r + d - 1$ colors cover at most $\frac{57}{64}$ (89.1\%) of $A$.",
                border_col=GOLD,
            ),
            FadeIn(floor_plate, run_time=0.7),
            FadeIn(tower_A, shift=OUT * 0.4, run_time=1.3),
            FadeIn(tower_col, shift=OUT * 0.4, run_time=1.3),
            FadeIn(lbl_A),
            FadeIn(lbl_C),
        )
        self.wait(1.6)

        self.play(
            Create(ceil_line, run_time=0.8),
            FadeIn(sliver_d, run_time=0.6),
            FadeIn(gap_box, run_time=1.0),
            FadeIn(lbl_G, scale=1.15, run_time=0.8),
            *show_caption(
                r"The extra $d - 1 = 2^{128} - 1$ colors are $2^{64}\times$ smaller than $n = 2^{192}$—leaving $> 10.9\%$ uncolorable!",
                border_col=DANGER,
            ),
        )
        self.move_camera(phi=62 * DEGREES, theta=-16 * DEGREES, zoom=1.12, run_time=2.4)
        self.wait(1.8)

        # Transition cleanly to 2D Lean 4 Kernel Verdict Card
        self.play(
            FadeOut(floor_plate),
            FadeOut(tower_A),
            FadeOut(tower_col),
            FadeOut(sliver_d),
            FadeOut(gap_box),
            FadeOut(ceil_line),
            FadeOut(lbl_A),
            FadeOut(lbl_C),
            FadeOut(lbl_G),
            *clear_hud(),
            run_time=0.9,
        )

        self.move_camera(phi=0 * DEGREES, theta=-90 * DEGREES, zoom=1.0, run_time=0.9)

        v_kicker = Tex(r"MACHINE-CHECKED REFUTATION $\cdot$ LEAN 4 KERNEL", font_size=22, color=EMERALD)
        v_thm = MathTex(r"\texttt{theorem OMA.disproof} : \neg\,\mathrm{RosenfeldVizing}", font_size=34, color=INK)
        v_stats = Tex(
            r"Grid: $[2^{192}]^{2^{128}}$ $\cdot$ Line cap: $r = \tfrac{3}{4}n$ $\cdot$ Indep. cap: $m = 608w$ $\cdot$ Ratio: $\tfrac{57}{64} < 1$",
            font_size=22,
            color=GOLD,
        )
        v_credit = Tex(
            r"689 lines of Lean 4 $\cdot$ Proof: \texttt{@bufoproover} (PR \#198341) $\cdot$ Merged: \texttt{@deetilya} (PR \#252142)",
            font_size=18,
            color=CYAN,
        )
        v_honest = Tex(
            r"Status: Lean 4 kernel accepted Dec 11, 2026; human statement-fidelity review pending on lefttosolve.com",
            font_size=17,
            color=SLATE,
        )
        v_stack = VGroup(v_kicker, v_thm, v_stats, v_credit, v_honest).arrange(DOWN, buff=0.28)
        if v_stack.width > 12.2:
            v_stack.scale_to_fit_width(12.2)
        verdict_card = pill(v_stack, border_col=EMERALD, pad_x=0.45, pad_y=0.38, fill_op=0.94).move_to(ORIGIN)
        fixed(verdict_card)

        self.play(FadeIn(verdict_card, shift=UP * 0.12, run_time=1.1))
        self.wait(3.8)
        self.play(FadeOut(verdict_card, run_time=0.8))
