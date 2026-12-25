from mythos_kit import *


def act_08(self):
    # The final draft was checked in two rendered segments, joined at beat 83.
    # Its 364 frames include the kit's four setup frames at 15 fps.

    # geometry.csv keyed by (position, layer), then packed in layer order.
    # Two bits per position, low bit = control change, high bit = Pi change.
    packed = (
        55928809827126079682558216240423213306216448,
        56539106072908298546665520023817993996876545948778760536190697286569820160,
        220984785548189292167493786994506483580904688148367943605668686849900672,
        220964565382300041302332232357939578914343647224177661263045267315229192,
        749019589134990779537394540238617483721351849050656,
        441711766195404326690526678890037262418368229228160158876017767558939136,
        239452428277024095841058899733175718538564679013270018,
        1352742283970950502353680355164733054161694439068187819945848219759542400,
        57891848356879249053794025610209523216580108042834683467453593891079454848,
        445162639394509031143035635648460529460908720241738470753992275560235008,
        469318751581758337832912158553741897218395620396362353649022877104078848,
        8395974746807596272990484715670319275544366568896710770200485328538566656,
        5371960139440347849919252547765628163779921774466408347278837415984,
        84808664480289326324689377210856297226219794354324100113541654481729486976,
        7315852394996514296721055236370611698457126263933138431454075452098019328,
        85057122297691858284654494467666773648061762693371504818602683814924910848,
        552143183052087210784978170016841511029028108449534467305422241256177920,
        85692082747372463849962569301486999450670864911429715938979564674697134464,
        115604251308741974185224229104368862952648998460798885461653953450606848,
        7071056075916403150794761131428476860961390013131298833580231455261328384,
        1328886957957723976426400980197639758110346380924097344217669141658599552,
        1766901839016833195294978555990734011105943988082477600122275070222532608,
        31803544146881924334371416005621938946082665571037010039289307972985954304,
        21207571516373293698288292652794336803189047305029612264715098039330671104,
        21202164784142188760750247557869477437650509195020920340236457800318451840,
        490104871213626616751399618562778923197534200801500533023447717012587712,
        1328613212623125708170307748281900106481406053966557295950102232488214528,
        28321966640594746829862236540260118519931005971511498346380164649717858304,
        32280762590406813086443434068364359395210343343158099657344463346204147728,
        88797888739481958829570338549119891381192706144045429520791130138589987584,
        86596211425424766125558647580661632958190126934362739881114075876683677696,
        86582380985534058502525542030437481100234839387750420989883339571954712704,
        14604095271666673151479443394763111120608542056303350896537293453891993728,
        88785359451458308866410383160096876983085785030354285379476085790373576720,
        7099848138881341393416053172650703723561893565212000357003049735812022320,
        77741704804689755715079351169797114153975500771758369517808374712377032896,
        85250374260571940561124818195800950026552551273761989465567778720621527296,
        90551768070618881724927226553644742588608229180375040785025569951067146624,
        1766848775285299191276018498620726800414906643448226596084713255350437890,
        5300595135649548951290885738758999760630702860612514510468367939142418944,
    )
    flags = np.array([[(row >> (2*j)) & 3 for j in range(123)] for row in packed])
    swaps, control = np.divmod(flags, 2)

    # Restore multiplicities at the 86 sites with more than one replacement.
    swaps.flat[[
        1254, 1494, 1548, 1745, 1862, 1899, 2411, 2440, 2516, 2545,
        2724, 2781, 2967, 2978, 3046, 3047, 3093, 3097, 3101, 3111,
        3129, 3178, 3216, 3335, 3339, 3343, 3347, 3387, 3547, 3582,
        3598, 3615, 3621, 3632, 3713, 3760, 3793, 3850, 3950, 4025,
        4073, 4083, 4181, 4197, 4205, 4211, 4254, 4257, 4287, 4318,
        4319, 4323, 4328, 4330, 4380, 4398, 4408, 4443, 4476, 4504,
        4517, 4574, 4621, 4640, 4689, 4696, 4698, 4722, 4738, 4747,
        4809, 4812, 4863, 4871, 4874
    ]] = 2
    swaps.flat[[2563, 2970, 3055, 3131, 4162, 4192, 4196, 4285, 4438]] = 3
    swaps.flat[[3670, 3916]] = 4

    original = 1147
    capture = int(np.count_nonzero(swaps))
    direct = int(control.sum())
    total = control.size
    first, second = 64, 28
    prompt = first + second
    dx, dy = 10 / 122, 5.8 / 39
    w, d = .88 * dx, .82 * dy
    base, ref, joint, split = .15, 1.35, .65, .28
    light = LIGHT_DIR / np.linalg.norm(LIGHT_DIR)

    def P(p, layer, z=0):
        return self.at(dx * (p - 62), dy * (layer - 22.5), z)

    def tint(color, k):
        return rgb_to_color(color_to_rgb(color) * k)

    def lit(color, normal):
        n = normal / np.linalg.norm(normal)
        k = .28 + .72 * max(0, np.dot(n, light))
        return tint(color, k ** (1 / 2.2))

    # Independent cubic subpaths, with manual painter order for Cairo.
    def batch(centres, offsets, color, level, opacity=1, edge=None, width=0):
        v = np.asarray(offsets)
        n = np.cross(v[1] - v[0], v[2] - v[0])
        q = np.asarray(centres).reshape(-1, 1, 3) + v
        a = q[:, :, None, :]
        b = np.roll(a, -1, axis=1)
        points = np.concatenate([a, (2*a+b)/3, (a+2*b)/3, b], axis=2)
        m = VMobject(
            fill_color=lit(color, n), fill_opacity=opacity,
            stroke_color=edge or color, stroke_width=width
        )
        m.set_points(points.reshape(-1, 3))
        return m.set_z_index(level)

    def top(centres, x, y, color, level, **kw):
        a, b = x / 2, y / 2
        return batch(
            centres, [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)],
            color, level, **kw
        )

    def line(a, b, color, width, level, opacity=1):
        return Line(
            a, b, color=color, stroke_width=width,
            stroke_opacity=opacity
        ).set_z_index(level)

    def rim(z, color, level, width=1.6):
        return Rectangle(
            width=10+w, height=5.8+d, stroke_color=color,
            stroke_width=width
        ).move_to(self.at(0, 0, z)).set_z_index(level)

    def slab(x, y, length, depth, z, h, color, level):
        a, b = length / 2, depth / 2
        c = self.at(x, y, z)
        return VGroup(
            batch(c, [
                (-a, -b, -h), (a, -b, -h), (a, -b, 0), (-a, -b, 0)
            ], color, level),
            batch(c, [
                (-a, b, -h), (-a, -b, -h), (-a, -b, 0), (-a, b, 0)
            ], color, level),
            batch(c, [
                (a, -b, -h), (a, b, -h), (a, b, 0), (a, -b, 0)
            ], color, level),
            top(c, length, depth, color, level+1)
        )

    stage = slab(0, 0, 10.52, 6.4, -.07, .33, tint(GRAY, .22), 0)
    stage.add(slab(0, 0, 10.36, 6.24, 0, .07, tint(BLUE, .19), 2))
    for side in (-1, 1):
        feet = [P(62, l, 0) + side * 5.15 * RIGHT for l in range(3, 43)]
        stage.add(batch(feet, [
            (-.1, -d/2, -.3), (.1, -d/2, -.3),
            (.1, -d/2, 0), (-.1, -d/2, 0)
        ], tint(GRAY, .44), 4))
    stage.add(line(
        self.at(-5.2, -3.19, -.12), self.at(5.2, -3.19, -.12),
        GOLD, 1, 5
    ))

    def deck(z, color, level):
        rows = [P(62, l, z) for l in range(3, 43)]
        a = 5 + w/2
        # Orthogonal slots cut forty continuous ribs into all 123 columns.
        slots = [P(p+.5, 22.5, z) for p in range(1, 123)]
        edge = rim(z, color, level+4)
        return VGroup(
            batch(rows, [
                (-a, -d/2, -.075), (a, -d/2, -.075),
                (a, -d/2, 0), (-a, -d/2, 0)
            ], tint(color, .31), level),
            top(rows, 2*a, d, tint(GRAY, .42), level+1),
            top(slots, dx-w, 5.8+d, BG, level+2, opacity=.86),
            top(P(prompt+.5, 22.5, z), dx-w, 5.8+d, GOLD, level+3),
            glow(edge, color, widths=((5, .15),)),
            edge
        )

    lower, upper = deck(base, GRAY, 10), deck(ref, GOLD, 20)
    self.add(stage, lower, upper)

    # Fixed inscriptions use disjoint fade windows during camera moves.
    def plate(body, y, limit, height, upper=False):
        body.scale(min(1, (limit-.38)/body.width, (height-.22)/body.height))
        if isinstance(body, Text):
            body = VMobject(
                fill_color=INK, fill_opacity=1, stroke_width=0
            ).set_points(body.get_all_points())
        bg = RoundedRectangle(
            width=body.width+.38, height=body.height+.22,
            corner_radius=.08, stroke_color=GRAY,
            stroke_width=.7 if upper else 0, stroke_opacity=.55,
            fill_color=BG, fill_opacity=1 if upper else .78
        )
        return VGroup(bg, body.move_to(ORIGIN)).move_to(y*UP)

    def fixed(group):
        return self.fixed(group.set_z_index(500))

    def window(start, end):
        return squish_rate_func(smooth, start, end)

    previous = [None, None]

    def text_change(note, caption, keep=False):
        anims = []
        words = Text(
            caption, font_size=30, slant=ITALIC, color=INK,
            font="Liberation Sans Narrow"
        )
        if isinstance(note, str):
            note = Text(note, font_size=32, color=INK, font="Liberation Sans")
        for slot, body in enumerate((note, words)):
            if keep and slot == 0:
                continue
            old = previous[slot]
            if old is not None:
                anims.append(FadeOut(old, rate_func=window(0, .08)))
            previous[slot] = None
            if body is not None:
                panel = (
                    plate(body, -3.3, 13, .78)
                    if slot else plate(body, 3.15, 11.5, 1.25, True)
                )
                previous[slot] = fixed(panel)
                anims.append(FadeIn(panel, rate_func=window(.08, .19)))
        return anims

    def fraction(n):
        def digits(k):
            return f"{k:,}".replace(",", "{,}")
        return rf"\frac{{{digits(n)}}}{{{digits(total)}}}"

    f34 = (
        r"\text{Original H200 vs Pi}", r"\quad", fraction(original),
        r"\qquad", r"\text{Full capture vs Pi}", r"\quad", fraction(capture)
    )
    f35 = (
        r"A_{\mathrm{original}}", r"\ne", r"A_{\mathrm{capture}}",
        r"\qquad", fraction(direct)
    )

    def card(parts, start, colors):
        terms = parts[start:start+len(colors)]
        formula = MathTex(*terms, font_size=44, color=INK)
        glyphs = [g for g in formula if g.width > 0]
        logical = dict(zip(
            (start+i for i, c in enumerate(colors) if c), glyphs
        ))
        for i, g in logical.items():
            g.set_color(colors[i-start])
        last = logical[max(logical)]
        return VGroup(
            glow(last, last.get_color(), widths=((4, .13),)), formula
        )

    fps = config.frame_rate

    def beat(end, hold, phi, theta, center, rate, *animations):
        # Round at frame boundaries to prevent cumulative drift at 15 fps.
        h = round(hold*fps) / fps
        move = round((end-self.now()-h)*fps) / fps
        self.cam(
            center=self.at(*center), phi=phi,
            theta=theta-rate*h/DEGREES,
            zoom=1, run_time=move-1e-6, added=animations
        )
        self.orbit(rate)
        self.wait(h-1e-6)
        self.stop_orbit()
        self.until(end)

    # 76 — Descend immediately into the two complete population decks.
    title = VGroup(*(
        Text(s, font_size=68, weight=BOLD, color=INK, font="Liberation Sans")
        for s in ("Changing the executable", "changes the choices.")
    )).arrange(DOWN, buff=.22)
    head = fixed(plate(title, 0, 13.4, 2.7))
    fade = round(.45*fps)/fps
    self.cam(
        center=self.at(-.45, -.24, .65), phi=56, theta=-99, zoom=1,
        run_time=fade-1e-6, added=[FadeIn(head)]
    )
    self.orbit(-.075)
    self.wait(2-2*fade-1e-6)
    self.stop_orbit()
    self.cam(
        center=self.at(-.6, -.35, .8), phi=63, theta=-106, zoom=1,
        run_time=fade-1e-6, added=[FadeOut(head)]
    )
    self.until(4)

    # 77 — Matched replay batches, registered across the two depths.
    def reflection(start, count):
        return VGroup(*(
            top(
                [P(p, 22.5, z) for p in range(start, start+count)],
                w, 5.8+d, GOLD, level, opacity=.64
            )
            for z, level in ((base, 16), (ref, 26))
        ))

    flashes = VGroup(
        reflection(1, first),
        reflection(first+1, second),
        *(reflection(p, 1) for p in range(prompt+1, 124))
    )
    pulse = LaggedStart(*(
        FadeIn(
            m, rate_func=there_and_back,
            run_time=.46 if i < 2 else .13
        )
        for i, m in enumerate(flashes)
    ), lag_ratio=.32)
    beat(
        6.4, .7, 58, -118, (-.65, 0, .65), -.05, pulse,
        *text_change(
            "Original quantized GGUF · FP32 KV",
            f"The H200 replay matched input IDs in batches of {first}, then {second}, then singles."
        )
    )
    self.remove(*flashes)

    # 78 — Only the aggregate is available for the original executable.
    track = slab(0, -3.05, 9.6, .16, base, .12, tint(GRAY, .46), 30)

    def extent(n):
        length = 9.6*n/total
        return slab(
            -4.8+length/2, -3.05, length, .16,
            base, .12, CORAL, 32
        )

    bar = extent(original)
    beat(
        8.4, .6, 65, -128, (-.15, .1, .85), -.05,
        FadeIn(track),
        FadeIn(bar, scale=.01, shift=RIGHT*4.8*original/total),
        *text_change(
            card(f34, 0, [OLIVE, None, CORAL]),
            f"The original H200 executable disagreed with the Pi on {original:,} selections."
        )
    )

    def relief(field, z, unit, half=0):
        result = VGroup()
        for row in range(39, -1, -1):
            for k in range(1, int(field[row].max())+1):
                at = [
                    P(p+1, row+3, z+k*unit)
                    for p in np.flatnonzero(field[row] >= k)
                ]
                a, b, h = w/2, d/2, unit+half
                level = 40 + 9*(39-row) + k
                result.add(
                    batch(at, [
                        (-a, b, -h), (-a, -b, -h),
                        (-a, -b, 0), (-a, b, 0)
                    ], tint(CORAL, .62), level),
                    batch(at, [
                        (-a, -b, -h), (a, -b, -h),
                        (a, -b, 0), (-a, -b, 0)
                    ], CORAL, level),
                    top(
                        at, w, d, GOLD if half else CORAL, level,
                        edge=INK if half else GOLD, width=.65
                    )
                )
                if half:
                    low = np.array(at)-h*OUT
                    result.add(
                        top(low, w, d, OLIVE, level-1),
                        batch(low, [
                            (-a, -b, 0), (a, -b, 0),
                            (a, -b, .04), (-a, -b, .04)
                        ], GRAY, level)
                    )
        return result

    # 79 — The instrumented comparison carries measured replacement counts.
    pi = relief(swaps, ref, .38)
    beat(
        10.4, .6, 65, -138, (.2, .15, .85), -.05,
        Transform(bar, extent(capture)),
        FadeIn(pi, rate_func=window(.15, .9)),
        *text_change(
            card(f34, 4, [GOLD, None, GOLD]),
            f"Full capture differed on {capture:,} selections. All our geometry uses this reference."
        )
    )

    # 80 — Remove the Pi mask before opening the direct control contacts.
    contacts = relief(control, joint, split, split)
    criterion = card(f35, 0, [OLIVE, GOLD, GOLD, None, CORAL])
    beat(
        12.4, .6, 68, -128, (.5, -.15, .8), .05,
        *(FadeOut(m, rate_func=window(0, .17)) for m in (pi, track, bar)),
        *(
            ApplyMethod(
                m.shift, (joint-z)*OUT, rate_func=window(.17, .8)
            )
            for m, z in ((lower, base), (upper, ref))
        ),
        FadeIn(contacts, rate_func=window(.62, 1)),
        *text_change(
            criterion,
            "Compare the two executables directly on the very same H200."
        )
    )
    self.remove(lower)

    # 81 — Preserve the direct comparison formula throughout the orbit.
    beat(
        14.8, .7, 57, -116, (0, .45, .85), .087,
        *text_change(
            None,
            f"Those nearly equal totals conceal {direct:,} different selections across {total:,} decisions.",
            keep=True
        )
    )

    # 82 — Coincident reflections represent the repeated captures.
    outline = rim(joint, INK, 410, 2)

    def sweep():
        glint = line(
            self.at(-5, -2.9-d/2, joint),
            self.at(-4.5, -2.9-d/2, joint),
            GOLD, 5, 411
        )
        return VGroup(glow(glint, GOLD), glint)

    echoes = [sweep(), sweep()]
    self.add(*echoes)
    beat(
        17.2, .7, 62, -104, (-.45, .25, .75), .05,
        FadeIn(outline, shift=.35*OUT, rate_func=window(0, .65)),
        *(e.animate.shift(9.5*RIGHT) for e in echoes),
        *text_change(
            "FP32 router matrices and biases matched byte for byte",
            "Original routes repeated exactly. Both full-capture runs produced identical route and state file hashes."
        )
    )
    self.remove(outline, *echoes)

    # 83 — Reconstruct the H200-to-Pi slice at one closed control contact.
    plane = {
        100: (-1.2494195943303399, -1.2229309577596905,
              -0.0631267839765771, 9.8434476852417),
        179: (-1.0022561672732637, 2.541022170165786,
              -0.058340658849211906, 9.711394309997559),
        30: (-1.6316233171479686, -0.08334074057864282,
             -0.07721950848162312, 9.857453346252441),
        205: (-0.2627978566049509, 0.1533341599552471,
              -0.05142645798235641, 9.859454154968262),
        190: (-0.40725887482210554, 0.11952028861808454,
              -0.012784440688924904, 9.81523609161377),
        37: (-0.5714119610866222, 0.07278658211135042,
             -0.00032579496057166465, 9.840246200561523),
        2: (-0.6793567738565107, 0.17896472706339997,
            -0.0021415761615581046, 9.827441215515137),
        15: (-1.1035942984063967, 0.12316812108317951,
             -0.004720153616795536, 9.854452133178711),
    }
    step = (.22531891987992142, 5.945512483482283)
    site = P(16, 16, joint)
    center = P(16, 16) + np.array([.65, .25, 1.05])

    def score(i, x, y):
        z, u, v, bias = plane[i]
        return np.sqrt(
            np.logaddexp(0, z+u*step[0]*x+v*step[1]*y)
        ) + bias

    corners = [
        score(i, x, y)
        for i in plane for x in (0, 1) for y in (0, 1)
    ]
    lo, hi = min(corners), max(corners)

    def point(i, x, y):
        height = 0 if i is None else 1.4*(score(i, x, y)-lo)/(hi-lo)
        return center + np.array([2.8*(x-.5), 1.65*(y-.5), height])

    left, right = 0., 1.
    for _ in range(60):
        t = (left+right)/2
        if score(100, t, t) > score(179, t, t):
            left = t
        else:
            right = t
    cross = point(100, t, t)

    # Preserve the control heights while dimming the surrounding relief.
    shade = top(
        self.at(0, 0, joint+split), 10.4, 6.3, BG, 415, opacity=.64
    )
    section = VGroup(
        line(site, center, GOLD, 3, 417),
        batch(center, [
            (-1.4, .825, 0), (1.4, .825, 0),
            (1.4, .825, 1.4), (-1.4, .825, 1.4)
        ], BG, 417, opacity=.93),
        top(center, 2.8, 1.65, BG, 418, opacity=.94, edge=GRAY, width=1)
    )
    for k in (.46, .54):
        section.add(
            line(point(None, k, 0), point(None, k, .07), BLUE, 2, 419),
            line(point(None, 0, k), point(None, .04, k), OLIVE, 2, 419)
        )

    # Both surfaces share the same fitted score datum and vertical scale.
    for y in reversed(range(7)):
        for x in range(10):
            ids = sorted(
                (100, 179),
                key=lambda i: score(i, (x+.5)/10, (y+.5)/7)
            )
            for i in ids:
                c = CORAL if i == 100 else BLUE
                q = [
                    point(i, (x+j)/10, (y+k)/7)
                    for j, k in ((0, 0), (1, 0), (1, 1), (0, 1))
                ]
                n = np.cross(q[1]-q[0], q[3]-q[0])
                section.add(Polygon(
                    *q, fill_color=lit(c, n), fill_opacity=.86,
                    stroke_color=c, stroke_width=.65
                ).set_z_index(420))

    # Segmented paths distinguish mathematical interpolation from endpoints.
    for i in plane:
        c = {100: CORAL, 179: BLUE, 30: GOLD}.get(i, OLIVE)
        path = VMobject(
            stroke_color=c,
            stroke_width=3 if i in (100, 179, 30) else 2
        )
        path.set_points_as_corners([
            point(i, s, s) for s in np.linspace(0, 1, 51)
        ])
        dash = DashedVMobject(path, num_dashes=16, dashed_ratio=.76)
        section.add(path.set_points(dash.get_all_points()).set_z_index(421))
        if i in (100, 179):
            for u in (0, 1):
                end = point(i, u, u)
                section.add(Dot(end, radius=.047, color=c).rotate(
                    60*DEGREES, RIGHT, about_point=end
                ).set_z_index(422))

    star = Dot(cross, radius=.073, color=INK).rotate(
        60*DEGREES, RIGHT, about_point=cross
    ).set_z_index(425)
    section.add(glow(star, GOLD), star)
    beat(
        19.6, .7, 67, -92, (-2.35, -.7, .85), .05,
        FadeIn(shade, rate_func=window(0, .4)),
        FadeIn(
            section, scale=.05, target_position=site,
            rate_func=window(.03, .69)
        ),
        *text_change(
            None,
            "Different closing speeds explain the local reversal. Measured direction helps reconstruct the exchange."
        )
    )

    # 84 — Return the reconstruction to its measured location.
    beat(
        22.2, .8, 60, -80, (-.35, .15, .75), .081,
        FadeOut(shade, rate_func=window(.25, .75)),
        FadeOut(
            section, scale=.03, target_position=site,
            rate_func=window(0, .63)
        ),
        *text_change(
            "Independent prompts and stable capture are needed.",
            "The comparison leaves the cause unresolved, including any role of hardware or instrumentation."
        )
    )

    # 85 — Sweep the measured contacts during the uninterrupted return.
    flash = sweep()
    glints = VGroup()
    for start in range(0, 123, 8):
        hits = [
            P(p+start+1, r+3, joint+split)
            for r, p in np.argwhere(control[:, start:start+8])
        ]
        if hits:
            glints.add(top(hits, w, d, INK, 412, edge=INK, width=1))
    ripple = LaggedStart(*(
        FadeIn(m, rate_func=there_and_back) for m in glints
    ), lag_ratio=.24)
    self.add(flash)
    self.pull_back(
        run_time=.6,
        added=[
            *(FadeOut(m) for m in previous),
            flash.animate.shift(9.5*RIGHT),
            ripple
        ]
    )
    self.remove(flash, *glints)
    self.until(22.8)
