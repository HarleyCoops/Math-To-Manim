from mythos_kit import *


def act_06(self):
    # Exact sufficient statistics from the supplied geometry.csv.
    # Each row contains a 123-bit change mask followed by twice the
    # within-layer comparison credit for margin67, d67 and dmin.
    rows = """
7415591681680772562944 1924 1908 1908
5316911983139668213981746329498689536 1304 1306 1306
335562642793693304867170362242146312 2968 2976 2974
332956041160048520627452792526602258 2426 2496 2494
19947324448596409648422932 2678 2700 2698
680984915523385729395431055376 3700 3794 3802
464229931255491570490728593 2592 2728 2726
664613998008514833653710152802512904 2444 2444 2444
5981525982598889290416043771078149128 2536 2552 2556
41539053259439038936610741380448256 2558 2688 2688
309485028304119049798844928 1924 1920 1924
706476892574096610654917638450808832 3556 3614 3612
1654326208210419577152957887909124 5012 5058 5054
5318534630417344727112247605262263304 4106 4152 4172
333012018216706938976672389483881728 4382 4460 4460
5649594221557583410850090572593922304 4140 4284 4288
1299381557009430009019334654040064 3420 3516 3520
5981536129820577666981471149684515848 4120 4162 4166
41538374868586793616444963233759744 3272 3320 3316
52582166709402328656948195718643712 3620 3648 3666
723788344226793630451886230462579720 5088 5424 5424
5894600050019108003609976873701376 2932 3078 3074
1344815686904142248132279721243476032 3818 4010 4010
2713698045781288488532833888305023280 5052 5108 5108
2658469683187877863599781902858290952 4582 4764 4772
88281565263987314306237918322475528 4481 4726 4716
706330160950889494986194973210043392 4836 4888 4892
136594918119785146790223669029564416 4844 5300 5298
1350721012447933455522126590982755840 4778 4882 4880
6731906723014607175195208483757785360 4864 5048 5050
5400041023487757290710861235482272768 4864 5074 5074
5394928831698373798600979467708163592 4388 4798 4792
2658466529883303722718049697234482184 4142 4276 4274
6667406739812066553939610168913027072 4794 4804 4808
62603021462461557262619267257660420 4996 5282 5290
7976275069088536688860660231851468296 5326 5346 5372
5318303554981277111266164942372705280 5268 5492 5430
6664424619350902774110391261578419752 5336 5200 5260
143245451550119024265787953577761 5380 5414 5396
1334502851489984677352042602164180496 4774 4996 5006
"""

    # Additional swaps at zero-based layer-major record indices.
    # Repetition preserves the measured replacement multiplicity.
    extra = [
        1254, 1494, 1548, 1745, 1862, 1899, 2411, 2440, 2516, 2545,
        2563, 2563, 2724, 2781, 2967, 2970, 2970, 2978, 3046, 3047,
        3055, 3055, 3093, 3097, 3101, 3111, 3129, 3131, 3131, 3178,
        3216, 3335, 3339, 3343, 3347, 3387, 3547, 3582, 3598, 3615,
        3621, 3632, 3670, 3670, 3670, 3713, 3760, 3793, 3850, 3916,
        3916, 3916, 3950, 4025, 4073, 4083, 4162, 4162, 4181, 4192,
        4192, 4196, 4196, 4197, 4205, 4211, 4254, 4257, 4285, 4285,
        4287, 4318, 4319, 4323, 4328, 4330, 4380, 4398, 4408, 4438,
        4438, 4443, 4476, 4504, 4517, 4574, 4621, 4640, 4689, 4696,
        4698, 4722, 4738, 4747, 4809, 4812, 4863, 4871, 4874
    ]

    # Stable ascending rank outcomes, packed in consecutive 123-bit words.
    # Columns are pooled gap, d67, dmin, and the concatenated prompt
    # and continuation dmin orderings. The least significant bit comes first.
    fields = """
7253635718850799159349312498884941919 7736353249702719834713775025601572303 7736353249702719834713775025601572303 435401057718267055610751839152486119
1236089312864587624731620860432398942 3784390799879307991747539890939460046 3784390799879307991747539890939460046 7018611594316744055187276123615186128
1218629668834468398296523262522151886 3310599352627844630817766318587976608 6621198710468145334943553761190026144 8510948430269627203688554339226331799
542239452043961086553034627618088261 8519348779301256775499777335308314215 5860892787731425029692162692079930574 3549234524649167348473578420558631337
6054919582976034536762881650601479630 5876247450377092449220199459096106065 1223814945734686563064390591352154275 2258983701730412375341140666413230203
8808448988048626157331980572623897824 1871114331267426728687792511152870678 1871095247182014604893847070313785434 5110394311509588785337275454625960124
5983693667230030271038929985790281093 104127389768265004140720762221004375 832674590458127432936292493245580887 3001355539649194488779668698377108562
8536317075516919395505040420861906484 2248919466979868884821359798669118812 9019066764290768869600693879135679664 10581943477609506387916544877281705996
7113453368232951895308996687404772880 522008462708600142259710069894490142 8351972420100417913146363951921799288 5344340242716623832788593798154035478
3012192995675477972134564039758110741 5822204886646634000114065271002001689 2023767762457149401996398541901599121 6656565418282140532594668142798643313
4675808190141305736290687453783163520 2828518093464172205200370548681076741 31268814954735151141892704321388564 1381825424966079489821885980619670682
4508882296342736365320117809015955585 759461000510763971230050834135126892 5693442126774165921646210358077189521 1675489306329892392267679433360560963
2747062239474740641132751491301040257 31613309602060528426165333942913636 252931811273517542274626128851849748 2897637659638562271453046643223974436
3868435473097090863186001211408008704 5418329340845096167418319461771231265 1923869593222962831939630734972944648 11211736063756377489808811616272640
11118405635334043406699986398908692 1497658210830086597905313723935097746 5389767906353359860936718136685631784 2014613897854382992453036586620227858
394806948312786775990682596494904692 373934203517640090828134454896755491 45480808158649423898056936013236428 6713639839363156876716612565216559808
23837385699638283027601130298321802 5488584991947065359130015361629504768 1413004509717576258432142559391416320 83088178708485106438553063474170912
93786022398822655723503628754896384 62497868697287994976465557526155584 97436874076718973554824707318169740 680211176451267447900629278678066208
5337929636591910880519113957848582284 416722393018446970132512634361689376 171346452560762753072996551985106945 96057499321433782591926784697041282
75613804864915897713401836081451288 47220346665971964796392476954853442 2909170701761020072685601234876371075 5274114791913508436571810284175424
426438295896970105434418982202507298 4735801319295157381888140024163088448 3491901400834432507278410292279672833 2076930172084633448745803557745721344
20758398356281567868736585809938 2700092018865856393887588145905016981 781483464133511072752729165732072992 7020069020232293663994909393363994880
2759041621490648571744932362978315 2997264136658168236142575608089593376 176538411343206844747292386477213712 325152688468343384101614678183936
2760071603914120380191553868267684 167613838071080105036085026445367104 1329397860966875838462309603590873248 321575485502670868924399680
491873271487887561494832110206976 664736407879480697561569738551762948 124949784559444329880891691374755841 5192316665575456194650216526381056
3934803567209298367746334301094016 350642693407428276132979007274877952 3676166468156990872804683332136796448 21418878174571413987041611750637568
122189633941101937985844981530692 10384599909192543287703707764916256 5316924679472537980525209629241639172 2658456031183950781876149474121745408
187328374754511563034643140111237640 94110401008724518262033146879943680 5317405183722232541804683367277395968 70368744181760
32451865505179154589854549894505480 5358635434996184619558818447383081218 3011532187931096390323095902361749056 140909287309312
501218906125591490536057221758844937 5316922134247987993101688238863024160 83077384799840523962790715707129920 3728069144428006237284896364380028928
10384674184437803024488094840652288 249230251995112390872041647098822912 182561495891345394503369682321408 1334469062107980058318458907607513402
163566541667127114706928752656384 20116544823001266202353860640 21580498750937110438855077825352704 9824603361347273773595159221799943875
2658638969166203618670950748224749568 1298074214711330806194794143940611 19884411881093478259605110784 9971539950661298245508265142477267458
2596148521145776104981463488790529 166153499785017345573586510672855040 2614529362975627560615516569600 172499517816591497549393781015104
669806294770941534326374312783650824 498460503371141425594035742674321536 40723353057061596403671974805760 1350037748041289524845232286938955968
10384593717074378776465366918893776 2535301219345929238071614636032 20769192385899472267329103340765696 355672572726284218684102655405459984
18014467228960776 16785408 154742504910674733389840384 1329314250582154965262426826847813956
2305860601437487136 1329714773616612438813596423485915136 415383748992271220103784775062388736 167451573687748191020108506617872384
37778931865156184965128 1 256 4951760160600285613417041920
0 0 0 0
"""

    # Equal adjacent values in the stable ascending gap ordering.
    equal = [
        1, 9, 12, 25, 29, 31, 42, 52, 73, 82, 85, 88, 110, 126,
        134, 142, 146, 156, 161, 186, 189, 202, 206, 207, 224, 227,
        248, 262, 273, 305, 306, 310, 316, 318, 329, 368, 389, 394,
        419, 424, 449, 458, 460, 464, 485, 518, 533, 537, 561, 589,
        614, 633, 637, 719, 729, 762, 775, 785, 804, 807, 848, 882,
        988, 1030, 1062, 1087, 1102, 1103, 1146, 1149, 1151, 1155,
        1162, 1163, 1173, 1177, 1187, 1190, 1201, 1203, 1220, 1228,
        1278, 1297, 1320, 1322, 1324, 1347, 1376, 1410, 1436, 1469,
        1529, 1538, 1550, 1574, 1604, 1669, 1727, 1742, 1757, 1839,
        1845, 1855, 1879, 1884, 1897, 1938, 1941, 2067, 2224, 2226,
        2234, 2267, 2315, 2320, 2400, 2426, 2431, 2460, 2492, 2501,
        2590, 2653, 2723, 2727, 2812, 2821, 2879, 2926, 3007, 3056,
        3066, 3080, 3120, 3220, 3260, 3290, 3309, 3431, 3632, 3853,
        3857, 3894, 3907, 4435
    ]

    # Twice the measured pair credit on each side of the seam.
    split = [
        [3666381, 3798670, 3798420],
        [353652, 363996, 364384],
    ]

    # Recorded d67 at positions 4 and 1 of learned layer 16.
    distances = np.array([0.008867468754586848, 0.03696529972708031])

    def unpack(table):
        return np.array(
            [(word >> k) & 1 for word in table for k in range(123)],
            dtype=bool,
        )

    masks, *wins = zip(*(map(int, row.split()) for row in rows.splitlines() if row))
    changed = unpack(masks)
    swaps = changed + np.bincount(extra, minlength=len(changed))
    columns = zip(*(map(int, row.split()) for row in fields.splitlines() if row))
    pool = [unpack(column) for column in columns]

    n = len(changed)
    p = np.arange(n) % 123
    layer = np.arange(n) // 123
    prompt = p < 92
    scopes = [changed, changed[prompt], changed[~prompt]]
    pre, post = np.split(pool.pop(), [prompt.sum()])

    rank = np.arange(n, dtype=float)
    gaps = np.ones(n)
    gaps[equal] = 0
    gap = np.r_[0, np.cumsum(gaps[:-1])]
    mid = (gap.searchsorted(gap) + gap.searchsorted(gap, "right") - 1) / 2

    def credit(c, x):
        u = x[~c]
        left = u.searchsorted(x[c], "left")
        right = u.searchsorted(x[c], "right")
        return 1 - (left + right) / (2 * len(u))

    counts = changed.reshape(-1, 123).sum(axis=1)
    local = (np.array(wins) / (2 * counts * (123 - counts))).T

    scores = [[
        credit(c, mid if j == 0 else rank).mean()
        for j, c in enumerate(pool)
    ]]
    for c, twice in zip(scopes[1:], split):
        scores.append(np.array(twice) / (2 * c.sum() * (~c).sum()))
    scores.append(local.mean(axis=0))

    values = [[f"{v:.6f}" for v in row] for row in scores]
    decrease = float(values[1][1]) - float(values[1][2])

    at = self.at
    colors = CORAL, BLUE, GOLD
    dx, dy = 10 / 122, 5.8 / 39
    x, y = dx * (p - 61), dy * (layer - 19.5)
    ys = y[::123]

    def line(a, b, color, w=2):
        return Line(at(*a), at(*b), color=color, stroke_width=w)

    class Strokes(VMobject):
        def gen_subpaths_from_points_2d(self, points):
            if self.get_stroke_opacity() == 0:
                return iter(())
            return iter(points.reshape(-1, 4, 3))

    def lines(a, b, color, w, opacity=1):
        m = Strokes(
            stroke_color=color,
            stroke_width=w,
            stroke_opacity=opacity,
        )
        u, v = [np.column_stack(np.broadcast_arrays(*t)) for t in (a, b)]
        vertices = np.stack(
            [u, (2 * u + v) / 3, (u + 2 * v) / 3, v],
            axis=1,
        ).reshape(-1, 3)
        m.set_points(at() + vertices)
        return m

    # The measured population begins on its original position-layer grid.
    base = Prism(
        dimensions=[10.4, 6.1, .34],
        fill_color=interpolate_color(ManimColor(BG), ManimColor(GRAY), .18),
        stroke_width=0,
    ).move_to(at(0, 0, -.27))

    seam = dx * (91.5 - 61)
    deck = VGroup(
        base,
        lines((-5.1, ys, -.06), (5.1, ys, -.06), GRAY, 3, .2),
        line((-5.1, -3, 0), (5.1, -3, 0), GOLD),
    )
    boundary = line((seam, -3, 0), (seam, 3, 0), GOLD, 3)

    relief = VGroup()
    for i in reversed(range(len(ys))):
        ids = layer == i
        a, b, r = x[ids], y[ids], swaps[ids]
        z = -.32 * r / 6
        relief.add(lines((a - .032, b, z), (a + .032, b, z), OLIVE, 5))

        a, b, r = a[r > 0], b[r > 0], r[r > 0]
        relief.add(lines((a, b, 0), (a, b, .38 * r), CORAL, 4))

        k, j = np.where(r[:, None] > np.arange(swaps.max()))
        relief.add(
            lines(
                (a[k] - .032, b[k], .38 * (j + 1)),
                (a[k] + .032, b[k], .38 * (j + 1)),
                GOLD,
                1,
            )
        )

    self.add(deck, relief, boundary)

    def plate(body, h, border=0):
        if body.width > 12.65:
            body.scale_to_fit_width(12.65)
        bg = SurroundingRectangle(
            body,
            buff=.14,
            color=GRAY,
            stroke_width=border,
            fill_color=BG,
            fill_opacity=.96,
        )
        return self.fixed(VGroup(bg, body).move_to(h * UP).set_z_index(20))

    def card(parts, palette, focus):
        f = MathTex(*parts, font_size=43, color=INK)
        terms = [m for m in f if len(m) or m.has_points()]

        for m, color in zip(terms, palette):
            m.set_color(color)

        if parts[0] == r"\mathrm{AUC}":
            for m in (terms[2], terms[4]):
                m[-6:-4].set_color(CORAL)
                m[-3:-1].set_color(OLIVE)

        if r"\sum" in parts[0]:
            terms[0].scale(.74, about_point=terms[0].get_right())

        f.scale(min(1, 11 / f.width, .96 / f.height))
        accent = GOLD if palette[focus] == INK else palette[focus]
        shine = glow(terms[focus], accent, ((3, .14), (7, .05)))
        return plate(VGroup(shine, f), 3.15, 1)

    def rule(j):
        return card(
            [
                r"\mathrm{AUC}",
                r"=",
                r"\Pr(X_C<X_U)",
                r"+",
                r"\tfrac12\Pr(X_C=X_U)",
            ],
            [GOLD, INK, INK, INK, INK],
            j,
        )

    def result(i):
        if i < 3:
            c = scopes[i]
            head = rf"\frac{{{c.sum():,}}}{{{len(c):,}}}".replace(",", "{,}")
        else:
            head = (
                rf"\frac{{1}}{{{len(ys)}}}"
                rf"\sum_{{\ell=3}}^{{{len(ys)+2}}}"
                r"\mathrm{AUC}_{\ell}"
            )
        parts = [head]
        for v in values[i]:
            parts.extend((r"\quad", v))
        return card(parts, (OLIVE, *colors), (2, 3, 0, 0)[i])

    previous = (None, None)

    def beat(end, duration, phi, theta, center, upper, text, anims, rate=.05):
        nonlocal previous

        lower = (
            plate(Text(text, font_size=30, slant=ITALIC, color=INK), -3.3)
            if text else None
        )

        for old, new in zip(previous, (upper, lower)):
            if old is new:
                continue
            if old is not None:
                anims.append(
                    FadeOut(
                        old,
                        rate_func=squish_rate_func(smooth, 0, .075 if new else .85),
                    )
                )
            if new is not None:
                anims.append(
                    FadeIn(
                        new,
                        rate_func=squish_rate_func(smooth, .075 if old else 0, .18),
                    )
                )

        previous = upper, lower
        fps = config.frame_rate
        t = round(duration * fps) / fps
        hold = max(0, end - self.now() - t)

        self.cam(
            at(*center),
            phi,
            theta - rate * hold / DEGREES,
            1,
            t,
            added=anims,
        )

        if hold > .1:
            self.orbit(rate)
            remaining = round((end - self.now()) * fps) / fps
            if remaining >= .1:
                self.wait(remaining)
            self.stop_orbit()

        self.until(end)

    # Beat 57
    title = plate(
        Text(
            "Shorter distances tend\nto reveal more changes.",
            font_size=68,
            weight=BOLD,
            color=INK,
            line_spacing=.9,
        ),
        0,
    )

    self.cam(at(-.4, -.25, .54), 55, -100, 1, .5, added=[FadeIn(title)])
    self.orbit(-.075)
    self.wait(1.2)
    self.stop_orbit()
    self.cam(
        at(-.65, -.35, .7),
        62,
        -108,
        1,
        4.2 - self.now() - 1e-8,
        added=[FadeOut(title)],
    )
    self.until(4.2)

    # Beat 58. Two measured distances share one longitudinal scale.
    tracks = VGroup()
    for k, length in enumerate(5.6 * distances / distances.max()):
        idx = (16 - 3) * 123 + (3 if k == 0 else 0)
        color = CORAL if changed[idx] else OLIVE
        h = (k - .5) * 1.3
        a, b = -2.8, -2.8 + length

        tick = line((b, h - .25, .7), (b, h + .25, .7), color, 6)
        track = VGroup(
            line((x[idx], y[idx], .38 * swaps[idx]), (a, h, .7), color),
            Prism(
                dimensions=[length, .32, .14],
                fill_color=color,
                stroke_width=0,
            ).move_to(at((a + b) / 2, h, .63)),
            line((a, h, .7), (b, h, .7), color, 9),
            line((a, h - .26, .7), (a, h + .26, .7), INK, 3),
            glow(tick, color),
            tick,
        )

        if k == distances.argmin():
            dot = Dot(at(b, h, .71), radius=.12, color=INK)
            track.add(glow(dot, color), dot)

        tracks.add(track)

    beat(
        7.4,
        2.4,
        66,
        -123,
        (-.85, 0, .7),
        rule(4),
        "The changed decision wins if its value is smaller. Ties earn half.",
        [
            dim(relief, .19),
            LaggedStart(
                *(FadeIn(t, shift=.4 * OUT) for t in tracks),
                lag_ratio=.15,
            ),
        ],
        -.05,
    )

    # Beat 59. Sweep through the three measured rank distributions.
    # Stable rank determines depth. Exact ties share a longitudinal coordinate.
    # The sweep avoids inventing individual trajectories between orderings.
    def field(c, ranks=None):
        k = np.arange(len(c))
        a = 9.8 * ((k if ranks is None else ranks) / (len(k) - 1) - .5)
        b = 5.4 * ((k % 40) / 39 - .5)
        group = VGroup()

        for band in reversed(range(10)):
            for value, color in enumerate((OLIVE, CORAL)):
                ids = (k % 40 // 4 == band) & (c == value)
                m = lines(
                    (a[ids], b[ids], .12),
                    (a[ids], b[ids], .5 if value else .34),
                    color,
                    3,
                    .9,
                )
                group.add(m)
        return group

    fields3 = [field(pool[0], mid), field(pool[1]), field(pool[2])]
    legend = card(
        [
            r"s_{(6)}-s_{(7)}",
            r"\qquad",
            r"d_{(6),(7)}",
            r"\qquad",
            r"d_{\min}",
        ],
        colors,
        2,
    )

    guide = line((-4.9, -2.78, .13), (4.9, -2.78, .13), CORAL, 4)
    fast = squish_rate_func(smooth, 0, .28)
    changes = [
        FadeOut(t, rate_func=fast)
        for t in (*tracks, relief, boundary)
    ]

    for j, m in enumerate(fields3):
        self.add(m)

        def sweep(obj, t, j=j):
            s = t * 2.2 - j * .75
            for i, strip in enumerate(obj):
                u = s - .035 * (i // 2)
                alpha = smooth(np.clip(u / .32, 0, 1))
                if j < 2:
                    alpha *= 1 - smooth(np.clip((u - .75) / .32, 0, 1))
                strip.set_stroke(opacity=.9 * alpha)

        changes.append(UpdateFromAlphaFunc(m, sweep, rate_func=linear))

    self.add(guide)
    changes.append(
        UpdateFromAlphaFunc(
            guide,
            lambda m, t: m.set_color(colors[min(2, int(2.2 * t / .75))]),
            rate_func=linear,
        )
    )

    beat(
        10.2,
        2.2,
        57,
        -135,
        (-.1, .15, .8),
        legend,
        "Compare raw score gap, sixth-to-seventh distance, then minimum distance.",
        changes,
        -.05,
    )

    self.remove(*fields3[:2])
    ranked = fields3[-1]

    # Beat 60. Accumulate the comparison credit as the section advances.
    cut = line((-4.9, -2.72, .9), (-4.9, 2.72, .9), GOLD, 4)
    plane = Polygon(
        *(
            at(-4.9, b, z)
            for b, z in [
                (-2.72, .12),
                (-2.72, .9),
                (2.72, .9),
                (2.72, .12),
            ]
        ),
        fill_color=GOLD,
        fill_opacity=.3,
        stroke_width=0,
    )

    blade = VGroup(plane, glow(cut, GOLD), cut)
    guide.set_stroke(opacity=.2)
    rail = guide.copy().set_stroke(opacity=1, width=6)
    cumulative = np.r_[0, credit(pool[2], rank).cumsum() / pool[2].sum()]

    def accumulate(m, t):
        q = np.searchsorted(rank[pool[2]], t * (n - 1), side="right")
        m.set_points_as_corners(
            [
                at(-4.9, -2.78, .13),
                at(-4.9 + 9.8 * cumulative[q], -2.78, .13),
            ]
        )

    self.add(blade, rail)
    beat(
        12.6,
        1.7,
        69,
        -145,
        (.65, .2, .7),
        rule(0),
        "AUC averages the win credit over every changed and unchanged pair.",
        [
            blade.animate.shift(9.8 * RIGHT),
            UpdateFromAlphaFunc(rail, accumulate, rate_func=smooth),
        ],
        -.073,
    )

    # Beat 61. All three arcs use the same radius and probability scale.
    radius = 2.65

    def dial(i, offset):
        group = VGroup()
        for j, color in enumerate(colors):
            z = .5 + .31 * j

            def arc(q, w, c, opacity=1):
                return Arc(
                    radius=radius,
                    start_angle=-145 * DEGREES,
                    angle=290 * q * DEGREES,
                    arc_center=at(offset, 0, z),
                    stroke_width=w,
                    color=c,
                    stroke_opacity=opacity,
                )

            trace = arc(scores[i][j], 5, color)
            end = trace.get_end()
            tick = Line(
                end - .13 * OUT,
                end + .08 * OUT,
                stroke_width=3,
                color=INK,
            )
            group.add(
                VGroup(
                    arc(1, 1.8, GRAY, .65),
                    trace.copy().shift(.07 * IN).set_stroke(width=9, opacity=.5),
                    glow(trace, color),
                    trace,
                    tick,
                )
            )

        a = 145 * DEGREES
        for sign in (-1, 1):
            u = offset + radius * np.cos(a)
            v = sign * radius * np.sin(a)
            group.add(line((u, v, .35), (u, v, 1.28), INK))

        return group

    dial0 = dial(0, 0)

    beat(
        15.8,
        2.3,
        55,
        -132,
        (0, 0, .8),
        result(0),
        "Across the full prefix, accounting for closing speed improves the ranking.",
        [
            FadeOut(blade, rate_func=fast),
            FadeOut(rail),
            FadeOut(guide),
            dim(ranked, .5),
            LaggedStart(*(Create(g) for g in dial0), lag_ratio=.21),
        ],
    )

    # Beats 62 and 63. Carry the calibrated arcs through both subsets.
    self.remove(*dial0)
    self.add(dial0)
    light = None
    offset = 0

    for i, c, end, phi, theta, center, text in (
        (
            1,
            pre,
            19,
            61,
            -119,
            (-1.05, .1, .8),
            f"On the prompt, searching every pair lowered AUC by {decrease:.6f}.",
        ),
        (
            2,
            post,
            22.2,
            63,
            -106,
            (2.35, .1, .75),
            "The shared continuation had fewer changes proportionally and higher AUCs on this prefix.",
        ),
    ):
        a, b = (-5, seam) if i == 1 else (seam, 5)
        active = lines((a, ys, .01), (b, ys, .01), OLIVE, 6, .48)
        new = field(c).set_stroke(opacity=.48)
        rings = dial(i, center[0])

        # Interpolate in polar coordinates so the angular scale stays intact.
        def polar(u, v, t):
            a = u[:, :2] - at(offset, 0)[:2]
            b = v[:, :2] - at(center[0], 0)[:2]
            angle = t * np.arctan2(
                a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0],
                (a * b).sum(axis=1),
            )
            cs, sn = np.cos(angle), np.sin(angle)
            r = 1 - t + t * np.linalg.norm(b, axis=1) / np.linalg.norm(a, axis=1)
            out = (1 - t) * u + t * v
            out[:, :2] = at((1 - t) * offset + t * center[0], 0)[:2] + np.column_stack(
                (
                    r * (cs * a[:, 0] - sn * a[:, 1]),
                    r * (sn * a[:, 0] + cs * a[:, 1]),
                )
            )
            return out

        changes = [
            FadeOut(ranked),
            FadeIn(new),
            FadeIn(active),
            Transform(dial0, rings, path_func=polar),
            FadeIn(boundary) if light is None else FadeOut(light),
        ]

        beat(end, 2.3, phi, theta, center, result(i), text, changes)
        ranked, light, offset = new, active, center[0]

    # Beat 64. Each learned layer receives equal weight.
    bars, means = VGroup(), VGroup()

    for j, color in enumerate(colors):
        z = .62 + .32 * j
        u = -4.7 + 9.4 * local[:, j]

        bars.add(
            VGroup(
                lines((-4.7, ys, z), (4.7, ys, z), GRAY, 1, .35),
                lines((-4.7, ys, z), (u, ys, z), color, 2, .55),
                lines((u, ys, z - .09), (u, ys, z + .09), color, 4),
            )
        )

        a = -4.7 + 9.4 * scores[3][j]
        mark = line((a, -2.98, z), (a, 2.98, z), color, 5)
        means.add(VGroup(glow(mark, color), mark))

    final = result(3)
    beat(
        25.4,
        2.3,
        58,
        -93,
        (0, 0, .9),
        final,
        "Compare decisions within each layer first, then give all forty layers equal weight.",
        [
            FadeOut(dial0, rate_func=fast),
            FadeOut(light),
            FadeOut(ranked),
            LaggedStart(
                *(FadeIn(row, shift=.3 * OUT) for row in bars),
                lag_ratio=.16,
            ),
            LaggedStart(*(Create(m) for m in means), lag_ratio=.12),
        ],
    )

    # Beat 65. Keep the small measured differences at their actual scale.
    relief.set_stroke(opacity=1).set_z_index(1)
    bars.set_z_index(2)
    means.set_z_index(3)
    boundary.set_z_index(2)
    emphasis = self.fixed(glow(final[1][1][-1], GOLD).set_z_index(21))

    beat(
        28.2,
        2,
        65,
        -81,
        (.2, -.15, .8),
        final,
        "Searching every pair added little discrimination across these correlated observations from one prefix.",
        [
            FadeIn(emphasis),
            FadeIn(relief),
            *(dim(m, .48) for m in bars),
        ],
        .075,
    )

    # Beat 66. Restore the overhead view with the measured population intact.
    beat(
        28.8,
        .6,
        0,
        -90,
        (0, 0, 0),
        None,
        None,
        [FadeOut(m) for m in (*bars, *means, emphasis)],
        0,
    )
