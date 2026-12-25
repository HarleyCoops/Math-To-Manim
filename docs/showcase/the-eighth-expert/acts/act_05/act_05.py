from mythos_kit import *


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
