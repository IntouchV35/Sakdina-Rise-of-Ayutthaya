# build_duel.py : ของประจำทุ่งยุทธหัตถี: พลับพลาแม่ทัพ กลองศึก เกยช้าง ธงชัย ซากเกวียน กองอาวุธ


def d_pavilion():
    s = Life("pavilion")
    s.old = .10
    L, W = 7.2, 5.2
    for i, (e, h, y) in enumerate(((1.2, .22, .11), (.6, .22, .33), (0, .24, .56))):
        s.bx((0, y, 0), (L + e, h, W + e), (W2, W1, W3)[i])
    for i in range(22):
        s.bx((-L / 2 + (i + .5) * L / 22, .70, 0), (L / 22 * .94, .05, W - .1), srgb(W3) * (1 + .12 * math.sin(i * 4.1)))
    for sg in (1, -1):
        s.stairs(sg * .0, sg * (W / 2 + .32), .0, 2.2, .9, 4, False) if False else None
        for k in range(3):
            s.bx((0, .12 + k * .2, sg * (W / 2 + 1.15 - k * .30)), (2.4, .22, .34), W1)
    H = 3.5
    for x in (-L / 2 + .35, 0, L / 2 - .35):
        for z in (-W / 2 + .35, W / 2 - .35):
            s.tube("t", [(x, .7, z), (x, .7 + H, z)], [.15, .12], "#7c1f1a", "wood", "body", 12)
            for y, r in ((.8, .20), (1.15, .165), (3.55, .16), (3.95, .19)):
                s.lathe("t", [(r - .03, -.06), (r, 0), (r - .03, .06)], (x, y, z), GD, "metal", "body", 14)
            s.lathe("t", [(.13, 0), (.24, .16), (.18, .30)], (x, 3.95, z), GD, "metal", "body", 10)
    for z in (-W / 2 + .35, W / 2 - .35):
        s.bx((0, 4.2, z), (L, .22, .16), "#7c1f1a")
        G = [[(x, 4.08 - .55 * v - .20 * abs(math.sin((x / L + .5) * 4 * math.pi)) * v, z + (.10 if z > 0 else -.10) + .03 * math.sin(x * 9)) for x in np.linspace(-L / 2, L / 2, 41)] for v in (0, .5, 1)]
        s.grid("t", G, "#a82a20", "cloth", "body", .012, out=(0, 4, 0))
        s.tube("t", [g + np.array([0, -.02, 0]) for g in np.array(G[-1])], .028, GD, "gold", "body", 4)
    for x in (-L / 2 + .35, L / 2 - .35):
        s.bx((x, 4.2, 0), (.16, .22, W), "#7c1f1a")
        s.rail((x, -W / 2 + .4), (x, W / 2 - .4), .72, .8, .22, "#8c231d")
    s.skirt(-L / 2 + .3, L / 2 - .3, -W / 2 + .4, W / 2 - .4, 1.0, 1.0, 5.2, 4.3, col="#a8432a", up=.22)
    s.gable_roof(L + .3, W - .6, 2.3, 5.15, c=1.45, gable="gold", gold=True, spire=.8, col="#b8502f", board=.2)
    s.gable_roof(L * .62, W - .3, 2.4, 5.65, c=1.45, gable="gold", gold=True, spire=.8, col="#b8502f", board=.2)
    s.bx((0, .95, -1.3), (1.9, .46, 1.1), "#7c1f1a")          # ตั่งแม่ทัพและฉัตร
    s.bx((0, 1.22, -1.3), (2.05, .09, 1.25), GD, "gold")
    s.bx((0, 1.31, -1.3), (1.6, .12, .9), "#a82a20", "brocade")
    for sg in (1, -1):
        s.tube("t", [(sg * 1.5, .7, -1.7), (sg * 1.5, 3.3, -1.7)], .03, GD, "metal", "body", 7)
        for k in range(3):
            r = .52 - k * .13
            s.lathe("t", [(r, -.16), (r * 1.02, 0), (r * .45, .15), (.03, .19)], (sg * 1.5, 2.55 + k * .30, -1.7), ("#e8dcc0", "#a82a20", "#e8dcc0")[k], "brocade", "body", 16)
    s.bx((2.2, 1.02, .9), (1.3, .08, .85), W3)                # โต๊ะแผนที่
    for a in (-.5, .5):
        for b in (-.3, .3):
            s.bx((2.2 + a, .85, .9 + b), (.07, .34, .07), W2)
    s.grid("t", [[(2.2 + x, 1.075 + .01 * math.sin(x * 9), .9 + z) for x in np.linspace(-.5, .5, 5)] for z in (-.3, 0, .3)], "#d8c79a", "cloth", "body", .006, out=(0, -4, 0))
    return s


def d_drum():
    s = Life("wardrum")
    for sg in (1, -1):
        s.beam((sg * .95, 0, -.55), (sg * .95, 0, .55), .16, .14, W2)
        s.beam((sg * .95, .05, -.05), (sg * .95, 2.5, -.05), .14, .14, "#7c1f1a")
        s.beam((sg * .95, .1, .5), (sg * .95, .95, 0), .08, .08, W1)
        s.beam((sg * .95, .1, -.6), (sg * .95, .95, -.1), .08, .08, W1)
    s.beam((-1.25, 2.5, -.05), (1.25, 2.5, -.05), .14, .16, "#7c1f1a")
    for sg in (1, -1):
        s.tube("t", [(sg * 1.25, 2.5, -.05), (sg * 1.45, 2.62, -.05), (sg * 1.5, 2.85, -.05)], [.08, .06, .005], GD, "metal", "body", 6, sub=3)
    s.lathe("t", [(.001, -.52), (.60, -.52), (.64, -.50), (.70, -.25), (.74, 0), (.70, .25), (.64, .50), (.60, .52), (.001, .52)], (0, 1.42, -.05), "#8c231d", "wood", "body", 26, (0, 0, 1))
    for z in (-.54, .47):
        s.lathe("t", [(.001, .02), (.60, .01), (.63, -.02)] if z > 0 else [(.63, .02), (.60, -.01), (.001, -.02)], (0, 1.42, z), "#d9c7a0", "leather", "body", 26, (0, 0, 1))
    for z in (-.44, .34):
        for i in range(22):
            a = i * 2 * math.pi / 22
            s.lathe("t", [(.022, 0), (.014, .014), (.001, .018)], (.675 * math.cos(a), 1.42 + .675 * math.sin(a), z), GD, "metal", "body", 5, (math.cos(a), math.sin(a), 0))
    for x in (-.45, .45):
        s.tube("t", [(x, 2.45, -.05), (x * 1.05, 2.02, -.05)], .022, "#b59a66", "straw", "body", 5)
    s.gable_roof(2.7, 1.5, .62, 2.72, c=1.3, gable="panel", col="#a8432a", spire=.35, board=.10, hook=0, zc=-.05)
    for sg in (1, -1):
        s.tube("t", [(sg * .18, .35, .85), (sg * .10, .95, .62)], .022, W1, "wood", "body", 6)
        s.lathe("t", [(.001, -.07), (.055, -.04), (.06, .02), (.001, .07)], (sg * .10, .97, .61), "#a82a20", "leather", "body", 9)
    return s


def d_stand():
    s = Life("mountstand")                                    # เกยช้าง
    s.old = .25
    s.bx((0, 1.18, 0), (3.0, 2.36, 2.6), "#a86a52", "brick")
    s.bx((0, .16, 0), (3.4, .32, 3.0), BR, "brick")
    s.bx((0, 2.40, 0), (3.3, .16, 2.9), WH2, "stone")
    for i in range(9):
        s.bx((0, .13 + i * .26, 1.45 + (8 - i) * .30), (1.6, .27, .34), "#9c6450", "brick")
    for sg in (1, -1):
        s.beam((sg * .92, .05, 4.1), (sg * .92, 2.65, 1.35), .20, .34, WH2, "stone")
        for z in (-1.25, 1.15):
            s.tube("t", [(sg * 1.45, 2.4, z), (sg * 1.45, 4.6, z)], .07, "#7c1f1a", "wood", "body", 9)
        s.rail((sg * 1.45, -1.25), (sg * 1.45, 1.15), 2.46, .75, .24, "#8c231d")
    s.gable_roof(3.6, 2.9, 1.3, 4.6, c=1.4, gable="panel", col="#a8432a", spire=.5, board=.14)
    for i in range(3):
        s.sack(-.9 + i * .35, 2.48, -.8, .2)
    s.jar(.9, -.8, .24, 2.48)
    return s


def _standard(name, c1, c2):
    s = Life(name)                                            # ธงชัยผืนยาวใต้ฉัตร
    s.lathe("t", [(.55, 0), (.55, .16), (.40, .20), (.40, .36), (.22, .42), (.16, .60)], (0, 0, 0), "#a39a88", "stone", "body", 16)
    s.tube("t", [(0, .3, 0), (0, 7.0, 0)], [.075, .05], "#7c1f1a", "wood", "body", 9)
    for k in range(3):
        r = .62 - k * .16
        s.lathe("t", [(r, -.24), (r * 1.03, 0), (r * .5, .18), (.05, .24)], (0, 6.1 + k * .40, 0), (c1, "#e2c069", c1)[k], "brocade", "body", 18)
        s.lathe("t", [(r * 1.01, -.27), (r * 1.05, -.24), (r * 1.01, -.20)], (0, 6.1 + k * .40, 0), GD, "gold", "body", 18)
    s.lathe("t", [(.06, 0), (.10, .10), (.05, .22), (.07, .30), (.001, .85)], (0, 7.1, 0), GD, "metal", "body", 10)
    s.tube("t", [(-.75, 5.55, .05), (.75, 5.55, .05)], .035, GD, "metal", "body", 7)
    G = [[(x * (.62 + .05 * math.sin(v * 9)), 5.5 - 3.7 * v - (.42 * (1 - abs(x)) if v == 1 else 0), .06 + .16 * math.sin(v * 5 + x) * v) for x in np.linspace(-1, 1, 7)] for v in np.linspace(0, 1, 13)]
    s.grid("t", G, c1, "cloth", "body", .012, out=(0, 3.5, -5))
    for j in (0, 6):
        s.tube("t", [np.array(g[j]) + [0, 0, .02] for g in G], .035, c2, "gold", "body", 4)
    for y in (4.5, 3.4):
        s.lathe("t", [(.30, .02), (.24, .06), (.001, .08)], (0, y, .14 + .10 * math.sin((5.5 - y) / 3.7 * 5)), GD, "metal", "body", 14, (0, 0, 1))
    return s


def d_wreck():
    s = Life("wreck")
    R = random.Random(4)
    for x, z, tl in ((.9, .3, .16), (-1.1, -.5, 1.25)):       # ล้อหักสองข้าง
        c = np.array([x, .16 if tl < .5 else .55, z])
        u, v = np.array([1, 0, 0]), np.array([0, math.sin(tl), math.cos(tl)])
        s.tube("t", [c + (u * math.cos(a) + v * math.sin(a)) * .74 for a in np.linspace(0, 5.6, 23)], .055, W2, "wood", "body", 6)
        for k in range(9):
            a = k * math.pi / 5
            s.tube("t", [c, c + (u * math.cos(a) + v * math.sin(a)) * (.70 if k % 4 else .42)], .026, W1, "wood", "body", 5)
        s.lathe("t", [(.13, -.12), (.15, 0), (.13, .12)], c, W4, "wood", "body", 10, np.cross(u, v))
    s.bx((0, .42, 0), (1.5, .08, 2.3), W3, rz=.34, rx=.10)
    for i in range(9):
        s.bx((R.uniform(-1.4, 1.4), R.uniform(.05, .16), R.uniform(-1.4, 1.4)), (R.uniform(.7, 1.5), .06, .16), srgb(W1) * R.uniform(.6, 1.1), ry=R.uniform(0, 3), rz=R.uniform(-.2, .2))
    s.log((.4, .1, -1.2), (1.4, .75, 1.6), .07, 2)
    s.sack(-.5, 0, 1.3, .25)
    for i in range(5):
        p = np.array([R.uniform(-1, 1), .5, R.uniform(-1, 1)])
        s.tube("t", [p, p + [R.uniform(-.2, .2), .55, R.uniform(-.2, .2)]], .010, "#b08a56", "wood", "body", 4)
        s.lathe("t", [(.03, 0), (.028, .14), (.001, .16)], p + [0, .5, 0], "#d8cdb6", "feather", "body", 5)
    return s


def d_pile():
    s = Life("warpile")
    R = random.Random(8)
    for i in range(6):
        a = R.uniform(0, 6.28)
        p = np.array([R.uniform(-.9, .9), 0, R.uniform(-.9, .9)])
        t = p + [math.cos(a) * .45, 1.9 + R.uniform(-.2, .3), math.sin(a) * .45]
        s.tube("t", [p - [0, .1, 0], t], .018, LG[i % 4], "wood", "body", 6)
        d = (t - p) / np.linalg.norm(t - p)
        s.tube("t", [t, t + d * .10, t + d * .32], [.018, .038, .001], "#b9bec2", "steel", "body", 6, .35)
        s.tube("t", [t - d * .10, t - d * .02], [.05, .02], "#8c231d", "fur", "body", 6)
    for i, (x, z, n) in enumerate(((-.5, .5, (.2, 1, .3)), (.6, .2, (-.4, .8, .5)), (.1, -.7, (.1, .9, -.4)))):
        s.lathe("t", [(.42, 0), (.44, .02), (.30, .09), (.10, .15), (.08, .20), (.001, .24)], (x, .10 + .06 * i, z), ("#a98238", "#7c1f1a", "#5a6b48")[i], "leather", "body", 18, n)
    s.lathe("t", [(.17, 0), (.27, -.02), (.17, .02), (.15, .12), (.07, .19), (.02, .28), (.001, .33)], (-.75, .05, -.35), "#77797b", "steel", "body", 14, (.4, .9, 0))
    s.slab([(0, .02), (.35, .035), (.7, .045), (.95, .005)], .008, (.5, .05, -.35), "#b9bec2", "steel", ry=.7, rx=1.45)
    return s


def _tint(q, f):
    """ลงสีต่อจุด: f(จุดทั้งหมด) -> สีเชิงเส้น"""
    q["C"] = np.asarray(f(np.asarray(q["V"], float)), float)


def d_plume(name="plume", wrap="#8a1f19", seed=4):
    """พู่หางนกยูงของคนให้สัญญาณบนสัปคับ ด้ามอยู่ที่จุดกำเนิด ปลายชี้ +Y"""
    s = Life(name)
    R = random.Random(seed)
    s.lathe("t", [(.0005, -.150), (.012, -.142), (.017, -.128), (.011, -.112), (.015, -.106), (.0135, -.09), (.0125, 0), (.0145, .085), (.021, .098), (.024, .110), (.017, .122), (.026, .150), (.031, .175), (.027, .190), (.018, .196)], (0, 0, 0), GD, "gold", "body", 16)
    for k in range(9):                                          # เชือกแดงพันด้าม
        y = -.078 + k * .018
        s.lathe("t", [(.0135, -.008), (.0162, 0), (.0135, .008)], (0, y, 0), wrap, "cloth", "body", 12)
    for k in range(10):                                         # ขนสั้นคอพู่
        a = k * .628
        d = np.array([math.cos(a), 0, math.sin(a)])
        s.tube("t", [d * .022 + [0, .17, 0], d * .045 + [0, .24, 0], d * .058 + [0, .31, 0]], [.010, .013, .001], ("#1c5a7a", "#1f7a63")[k % 2], "feather", "body", 5, .35)
    cols = {k: srgb(v) for k, v in dict(g="#4f8f2e", d="#1f5c37", b="#a87c2c", c="#1aa0a4", n="#141f6e", y="#c9c052").items()}
    lin = lambda a, b, w: cols[a] * (1 - w) + cols[b] * w
    n = 24
    for i in range(n):
        az, u = i * 2.39996, math.sqrt((i + .5) / n)            # กระจายแบบเมล็ดทานตะวัน
        ln = .80 - .30 * u * u + R.uniform(-.04, .04)
        d = np.array([math.cos(az), 0, math.sin(az) * .62])
        P = np.array([d * (.012 * u + .24 * u * w ** 1.5) + [.02 * math.sin(i) * w * w, .16 + ln * w - .05 * u * w ** 3, 0] for w in np.linspace(0, 1, 9)])
        s.tube("t", P, [.0028, .0022, .0012], "#d8cfa4", "feather", "body", 4)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        side = np.cross(T[5], [math.sin(az * 1.7), 0, math.cos(az * 1.7)])
        side /= np.linalg.norm(side)
        nm = np.cross(side, T[5])
        nb = 18
        for j in range(nb):                                     # ขนข้างแยกเป็นเส้น
            w = .20 + .74 * j / (nb - 1)
            c = np.array([np.interp(w * 8, range(9), P[:, k]) for k in range(3)])
            t = np.array([np.interp(w * 8, range(9), T[:, k]) for k in range(3)])
            L = .030 + .034 * math.sin(math.pi * min(1, w * .92)) + R.uniform(-.006, .006)
            for sg in (1, -1):
                e = c + side * sg * L + t * L * .85 + nm * R.uniform(-.008, .008)
                m = c + side * sg * L * .55 + t * L * .34
                h = t * .0092
                s.grid("t", [[c - h, c + h], [m - h * .9, m + h * .9], [e - h * .25, e + h * .25]], "#4f8f2e", "feather", "body", .0008, out=c - nm)
                f = .25 + .75 * R.random()
                _tint(s.parts[-1], lambda V, c=c, L=L, f=f: lin("d", "g" if j % 3 else "b", np.clip(np.linalg.norm(V - c, axis=1) / L, 0, 1)[:, None] * f))
        o, t = P[-1] - T[-1] * .012, T[-1]                      # แววนกยูง
        rx, ry = .036, .047
        G = [[o + (side * math.cos(a) * rx * r + t * (math.sin(a) * ry * r + .004 * r)) + nm * (.006 * (1 - r * r)) for a in (2 * math.pi * k / 18 for k in range(18))] for r in (.02, .26, .44, .50, .70, .76, .93, 1.0)]
        s.grid("t", G, "#4f8f2e", "feather", "body", .0012, loop=True, out=o - nm)

        def eye(V, o=o, side=side, t=t):
            v = V - o
            r = np.hypot(v @ side / rx, (v @ t) / ry)
            q = np.interp(r, [0, .40, .50, .68, .78, .92, 1.0], [0, 0, 1, 1, 2, 2, 3])[:, None]
            return np.where(q < 1, lin("n", "c", np.clip(q, 0, 1)), np.where(q < 2, lin("c", "b", np.clip(q - 1, 0, 1)), lin("b", "y", np.clip(q - 2, 0, 1))))
        _tint(s.parts[-1], eye)
    return s


def d_hseat():
    """ตั่งเตี้ยบนสัปคับ ให้คนกลางนั่งงอเข่า"""
    s = Life("hseat")
    s.bx((0, .185, 0), (.60, .05, .40), "#7c2018", "wood")
    s.bx((0, .150, 0), (.56, .025, .36), GD, "gold")
    for x in (-.25, .25):
        for z in (-.15, .15):
            s.lathe("t", [(.030, 0), (.036, .02), (.022, .05), (.034, .10), (.026, .15)], (x, 0, z), GD, "gold", "body", 10)
    s.lathe("t", [(.20, 0), (.30, .012), (.315, .032), (.30, .052), (.18, .066), (.001, .066)], (0, .205, 0), "#a5281f", "brocade", "body", 28, sx=.66)
    for x in (-.31, .31):
        s.lathe("t", [(.001, -.02), (.018, -.012), (.022, 0), (.018, .012), (.001, .02)], (x, .237, 0), GD, "gold", "body", 8, (1, 0, 0))
    return s


DUEL = [d_pavilion, d_drum, d_stand, lambda: _standard("banner1", "#a3241c", GD), lambda: _standard("banner2", "#2f5a42", "#c98246"), d_wreck, d_pile, d_plume, d_hseat]
