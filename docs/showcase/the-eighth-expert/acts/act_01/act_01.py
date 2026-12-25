from mythos_kit import *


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
