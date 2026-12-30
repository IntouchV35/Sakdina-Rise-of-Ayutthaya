# build_port.py : ตลาดน้ำและท่าเรือสำเภา: สำเภาใหญ่ สำเภาสลัด เรือนแพ โกดังพ่อค้า ศาลเจ้า สะพานไม้ เรือขายของ ยอ ปั้นจั่น สินค้า
RD, PC, BL = "#9c2a1e", "#dfe5e6", "#33578f"                  # แดงชาด กระเบื้องขาว ครามลายจีน


def _lan(s, x, y, z, r=.20, col="#c8321f"):
    s.tube("t", [(x, y + r * 2.6, z), (x, y + r * 1.0, z)], .008, "#5a4028", "straw", "body", 4)
    s.lathe("t", [(r * .35, -r * .95), (r * .80, -r * .62), (r, 0), (r * .80, r * .62), (r * .35, r * .95)], (x, y, z), col, "brocade", "body", 14)
    for e in (1, -1):
        s.lathe("t", [(r * .38, -.03), (r * .42, 0), (r * .38, .03)], (x, y + e * r * .97, z), GD, "metal", "body", 10)
    s.tube("t", [(x, y - r, z), (x, y - r * 2.0, z)], [.022, .034], GD, "cloth", "body", 6)


def _porc(s, x, y, z, r=.2, k=0):
    P = [(r * .55, 0), (r * .92, r * .7), (r * 1.0, r * 1.25), (r * .78, r * 1.85), (r * .42, r * 2.15), (r * .46, r * 2.5), (r * .36, r * 2.5), (.001, r * 2.0)]
    s.lathe("t", P, (x, y, z), PC, "stone", "body", 16)
    for h, q in ((.35, .78), (1.2, 1.02), (1.95, .74)):
        s.lathe("t", [(r * (q - .03), r * (h - .10)), (r * (q + .015), r * h), (r * (q - .03), r * (h + .10))], (x, y, z), BL, "stone", "body", 16)


def _crate(s, x, y, z, k, ry=0, col=W3):
    s.bx((x, y + k / 2, z), (k, k, k), col, ry=ry)
    c, n = math.cos(ry), math.sin(ry)
    for e in (1, -1):
        for f in (1, -1):
            dx, dz = e * k * .47, f * k * .47
            s.bx((x + dx * c + dz * n, y + k / 2, z - dx * n + dz * c), (k * .12, k * 1.03, k * .12), W4, ry=ry)
        s.bx((x, y + k * (.5 + e * .46), z), (k * 1.03, k * .10, k * 1.03), W4, ry=ry)


def _bale(s, x, y, z, w=.9, h=.5, d=.55, col="#b79b66", ry=0):
    s.bx((x, y + h / 2, z), (w, h, d), col, "cloth", ry=ry)
    c, n = math.cos(ry), math.sin(ry)
    for q in (-.28, .28):
        s.bx((x + q * w * c, y + h / 2, z - q * w * n), (.04, h * 1.05, d * 1.05), "#6e532e", "straw", ry=ry)


def _ship(name, sail, trim, pirate=0):
    s = Life(name)
    s.old = .22 if pirate else .10
    L, DK = 24.0, 1.95
    P = s.hull(L, 7.4, 3.5, 1.9, 1.5, "#4a2f22" if pirate else "#7a4a2c", n=37, m=17, th=.12, p=3.6, y0=-1.5, stern=.42)
    U = np.linspace(-.98, .96, 31)
    for sg in (1, -1):
        for v, c, r in ((.95, trim, .10), (.84, W4, .12), (.70, W4, .11), (.55, trim, .06)):
            s.tube("t", [P(u, sg * v) + [sg * .05, 0, 0] for u in U], r, c, "wood", "body", 6)
        gap = lambda z: sg < 0 and abs(z) < 1.35 and not pirate
        prev = None
        for u in np.linspace(-.52, .82, 27):                  # ราวกราบ เว้นช่องสะพานลง
            p = P(u, sg)
            if gap(p[2]):
                prev = None
                continue
            s.bx(p + [0, .36, 0], (.09, .72, .09), W2)
            s.lathe("t", [(.05, 0), (.075, .05), (.001, .13)], p + [0, .74, 0], trim, "wood", "body", 7)
            if prev is not None:
                for h in (.30, .66):
                    s.beam(prev + [0, h, 0], p + [0, h, 0], .06, .07, trim)
            prev = p
        for i in range(5):                                    # ช่องปืนข้างลำ
            q = P(-.34 + i * .17, sg * .62)
            s.bx(q + [sg * .03, .1, 0], (.10, .62, .70), W4)
            s.bx(q + [sg * .07, .1, 0], (.10, .46, .54), "#120c08")
            s.lathe("t", [(.085, -.3), (.095, .28), (.12, .30), (.12, .36), (.06, .36), (.06, .1)], q + [sg * .12, .1, 0], "#4e4a44", "metal", "body", 12, (sg, 0, 0))
        e = P(.84, sg * .80)                                  # ตาเรือ
        for r, y, c in ((.36, 0, "#efe6cf"), (.19, .05, "#120c08"), (.07, .09, "#efe6cf")):
            s.lathe("t", [(r, y), (r, y + .05), (.001, y + .06)], e + [sg * .05, 0, 0], c if not (pirate and y == .05) else "#a3170e", "eye", "body", 18, (sg, .1, .42))
    G = [[(x * (abs(P(u, 1)[0]) - .10), DK - .02 + 1.5 * max(0, abs(u) - .80) ** 1.2, P(u, 1)[2]) for x in np.linspace(-1, 1, 7)] for u in np.linspace(-.97, .95, 27)]
    s.grid("t", G, srgb(W3) * (.7 if pirate else 1), "wood", "body", .07, out=(0, -8, 0))
    for i in range(34):                                       # ร่องกระดานดาดฟ้า
        z = -5.6 + i * .44
        w = abs(P(z / (L / 2), 1)[0]) - .14
        s.bx((0, DK + .045, z), (w * 2, .05, .405), srgb(W3) * ((.62 if pirate else .95) + .13 * math.sin(i * 4.3)))
    # ห้องท้ายเรือ
    for (y, h, w, z, d) in ((DK, 2.1, 5.0, -8.3, 4.6), (DK + 2.24, 1.8, 4.3, -9.1, 3.0)):
        s.bx((0, y + h / 2, z), (w, h, d), srgb(W1) * (.62 if pirate else 1))
        for sg in (1, -1):
            for k in np.linspace(-d / 2 + .1, d / 2 - .1, 5):
                s.bx((sg * (w / 2 + .03), y + h / 2, z + k), (.10, h, .12), W2)
            for k in (-.27, .27):
                s.bx((sg * (w / 2 + .03), y + h * .55, z + k * d), (.06, h * .42, .8), "#1c120c")
                for q in (-.2, 0, .2):
                    s.bx((sg * (w / 2 + .06), y + h * .55, z + k * d + q), (.05, h * .42, .05), GD, "gold")
        s.bx((0, y + h + .07, z), (w + .7, .15, d + .8), trim)
        a, b, c, e = -(w / 2 + .25), w / 2 + .25, z - d / 2 - .3, z + d / 2 + .3
        for p, q in (((a, c), (a, e)), ((b, c), (b, e)), ((a, c), (b, c)), ((a, e), (b, e))):
            s.rail(p, q, y + h + .14, .75, .32, trim)
    s.bx((0, DK + .98, -5.97), (1.3, 1.9, .08), trim)
    for sg in (1, -1):
        s.bx((sg * .33, DK + .98, -5.92), (.56, 1.7, .06), "#5c1812")
        s.lathe("t", [(.07, 0), (.05, .03), (.001, .04)], (sg * .12, DK + 1.0, -5.89), GD, "metal", "body", 10, (0, 0, 1))
        _lan(s, sg * 1.7, DK + 1.55, -5.75, .24)
        s.stairs(sg * 1.9, -5.95, DK + 2.2, .0, .0, 0, False) if False else None
    s.bx((0, DK + 2.02, -5.93), (2.2, .34, .08), GD, "gold")
    # เสาและใบสำเภามีพรวน
    for z, h, w, r in ((7.6, 10.5, 5.0, .19), (-.9, 16.0, 7.6, .27), (-9.4, 12.0, 3.6, .15)):
        y0 = DK - .1 if z > -5 else DK + 4.0
        s.tube("t", [(0, y0, z), (0, h * .5, z), (0, h + .8, z)], [r, r * .9, r * .45], W2, "wood", "body", 12)
        if z > -5:
            s.lathe("t", [(r * 1.9, 0), (r * 1.9, .22), (r * 1.3, .34)], (0, DK, z), trim, "wood", "body", 14)
        n = 9
        y1 = y0 + (3.0 if z > -5 else 1.4)
        G = []
        for i in range(n + 1):
            t = i / n
            hw = w * (1 - .36 * t ** 1.7)
            row = [(x * hw - hw * .16, y1 + (h - y1) * t + .6 * t * x * .6, z + .30 + .55 * math.sin((x + 1) * 1.45) * (1 - .2 * t)) for x in np.linspace(-.60, .60, 11)]
            G.append(row)
            s.tube("t", [np.array(p) + [0, 0, .04] for p in row], .05, BB[1], "wood", "body", 5)
        G2 = []
        R = random.Random(int(z * 10) + pirate)
        for i in range(n):
            a, b = np.array(G[i]), np.array(G[i + 1])
            G2 += [a, a * .5 + b * .5 + [0, 0, .14]]
        s.grid("t", G2 + [np.array(G[-1])], sail, "cloth", "body", .014, out=(0, h / 2, z - 14))
        for sg in (1, -1):
            for q in (-2.2, 1.6):
                a = P((z + q) / (L / 2) if abs(z + q) < 11 else .9 * math.copysign(1, z), sg)
                s.tube("t", [(0, h + .3, z), a + [0, .7 if z > -5 else 3.6, 0]], .022, "#6b5836", "straw", "body", 4)
    s.flag(0, 16.4, -.9, 2.4, 1, col="#1b1a1c" if pirate else "#a3241c")
    s.tube("t", [(0, 11.0, 7.6), (0, 16.4, -.9), (0, 12.4, -9.4)], .02, "#6b5836", "straw", "body", 4)
    R = random.Random(3)
    for x, z, k in ((1.9, 5.6, .85), (2.1, 4.6, .7), (-1.9, 6.0, .8), (1.95, 5.55, .6), (-2.1, 5.1, .6)):
        _crate(s, x, DK + (.85 if k == .6 and x > 0 else .06), z, k, R.uniform(-.2, .2))
    for i in range(3):
        _porc(s, 2.35, DK + .06, -2.6 - i * .62, .23)
        s.barrel(-2.3, -3.0 - i * .66, .28, .62, DK + .06)
    s.tube("t", [(.0 + .38 * math.cos(t) * (1 - t * .006), DK + .08 + t * .006, 9.0 + .38 * math.sin(t)) for t in np.linspace(0, 30, 60)], .035, "#b59a66", "straw", "body", 5)
    a = P(.97, 0)
    s.tube("t", [(1.9, 2.6, 10.6), (1.9, .7, 10.9)], .06, "#3a3836", "metal", "body", 7)      # สมอ
    s.tube("t", [(1.4, 1.2, 10.9), (1.9, .7, 10.95), (2.4, 1.2, 10.9)], [.02, .07, .02], "#3a3836", "metal", "body", 7, sub=3)
    if pirate:
        for i in range(7):                                    # โล่และหนามกราบเรือ
            for sg in (1, -1):
                p = P(-.42 + i * .16, sg)
                s.lathe("t", [(.36, 0), (.37, .03), (.22, .10), (.07, .15), (.001, .20)], p + [sg * .10, .28, 0], ("#6e1c16", "#2a2624")[i % 2], "leather", "body", 14, (sg, 0, 0))
    return s


def t_raft():
    s = Life("raft")                                          # เรือนแพขายของ
    s.old = .15
    for i in range(16):
        x = -3.7 + i * .49
        for y in (-.10, .10):
            s.bam((x + (.12 if y > 0 else 0), y, -2.9), (x + (.12 if y > 0 else 0), y, 3.6), .115, i + int(y * 10), 8)
    for z in (-2.6, .2, 3.2):
        s.log((-4.0, .27, z), (4.0, .27, z), .09, 1)
    for i in range(23):
        s.bx((-3.85 + i * .35, .40, .3), (.33, .06, 6.5), srgb(W3) * (1 + .15 * math.sin(i * 3.7)))
    X, Z0, Z1, H, y = 3.1, -2.6, 1.1, 2.35, .43
    for x in (-X, -1.05, 1.05, X):
        for z in (Z0, Z1):
            s.log((x, y, z), (x, y + H, z), .085, 2)
    s.panels((-X, Z0), (X, Z0), y, H, 7, holes=((2, 1, 2, 'w'), (4, 1, 2, 'w')))
    s.panels((-X, Z0), (-X, Z1), y, H, 4, holes=((1, 1, 2, 'w'),))
    s.panels((X, Z0), (X, Z1), y, H, 4, holes=((1, 1, 2, 'w'),))
    s.panels((-X, Z1), (-1.05, Z1), y, .95, 2)
    s.panels((1.05, Z1), (X, Z1), y, .95, 2)
    s.bx((0, y + .5, Z1 - 1.6), (5.6, .06, .8), W3)
    s.thatch(7.6, 5.4, 2.1, y + H - .15, zc=-.75)
    for sg in (1, -1):                                        # กันสาดหน้าร้าน
        s.bam((sg * 3.3, y, 3.1), (sg * 3.3, y + 1.95, 3.1), .05, 1)
    s.bam((-3.6, y + 1.95, 3.1), (3.6, y + 1.95, 3.1), .045, 2)
    G = [[(x * 3.6, y + 2.42 - .50 * t - .12 * math.sin(t * math.pi) + .03 * math.cos(x * 9), 1.25 + 2.1 * t) for x in np.linspace(-1, 1, 15)] for t in np.linspace(0, 1, 6)]
    s.grid("t", G, "#3a527c", "cloth", "body", .014, out=(0, 0, 0))
    s.grid("t", [G[-1], [np.array(p) - [0, .24 + .08 * (i % 2), 0] for i, p in enumerate(G[-1])]], "#e6d7b2", "cloth", "body", .01, out=(0, 2, 0))
    for i in range(4):
        s.goods((-2.6 + i * .55 + (3.0 if i > 1 else 0), y + .98, Z1), .55, i + 2, "fgps")
    s.goods((-2.2, y + .02, 2.2), .8, 3, "fg")
    for i in range(3):
        s.jar(2.0 + i * .5, 2.4 - i * .1, .20 + .03 * i, y, ("#8a4a30", "#5d6a4a", "#a5623c")[i])
    for x in (-1.6, 1.6):
        _lan(s, x, y + 1.62, 3.05, .16)
    for i in range(9):                                        # กระถางไม้หน้าแพ
        a = i * 2.4
        s.tube("t", [(-3.4, y + .30, 3.0), (-3.4 + .12 * math.cos(a), y + .62, 3.0 + .12 * math.sin(a)), (-3.4 + .34 * math.cos(a), y + .70, 3.0 + .34 * math.sin(a))], [.02, .035, .004], "#4f7a2e", "fur", "body", 5, .4)
    s.jar(-3.4, 3.0, .15, y)
    for e in (1, -1):
        s.log((e * 3.95, -1.6, 3.4), (e * 3.95, 1.5, 3.4), .09, 1)
    return s


def t_depot():
    s = Life("depot")                                         # โกดังพ่อค้าต่างชาติ ก่ออิฐฉาบปูน
    s.old = .18
    PL = "#ded3bb"
    s.bx((0, .18, 0), (14.6, .36, 8.8), "#a39c8f", "stone")
    for i in range(4):
        s.archwall(3.5, 4.0, 2.2, 3.1, .5, (-5.25 + i * 3.5, .36, 3.4), PL, "stone", 1.9)
        s.archwall(3.5, 3.3, 1.2, 2.5, .5, (-5.25 + i * 3.5, 4.36, 3.4), PL, "stone", 1.5, y0=.0)
        s.bx((-5.25 + i * 3.5, 4.36 + 1.25, 3.28), (1.3, 2.5, .10), "#5d3a26")
        for k in (-1, 1):
            s.bx((-5.25 + i * 3.5 + k * .86, 4.36 + 1.25, 3.72), (.62, 2.1, .07), "#4c6a5c", ry=0)
            for q in range(7):
                s.bx((-5.25 + i * 3.5 + k * .86, 4.55 + q * .28, 3.77), (.50, .05, .05), "#3a5348")
    for x in (-7, 7):
        s.bx((x - .0, 4.0, 0), (.5, 7.3, 7.0), PL, "stone")
        for z in (-1.6, 1.6):
            s.bx((x + math.copysign(.20, x), 5.6, z), (.2, 1.6, 1.1), "#2a1c12")
            s.bx((x + math.copysign(.28, x), 4.75, z), (.2, .14, 1.5), "#a39c8f", "stone")
    s.bx((0, 4.0, -3.4), (14.5, 7.3, .5), PL, "stone")
    s.bx((0, 4.0, 2.0), (13.6, .2, 3.0), W2)
    s.bx((0, 2.0, -.2), (13.6, 3.6, .2), "#6e5a48")
    for x in (-3.5, 3.5):
        s.bx((x, 1.65, -.05), (2.4, 2.6, .12), "#5d3a26")
        for q in (-.6, 0, .6):
            s.bx((x + q, 1.65, .03), (.08, 2.5, .06), W4)
    for y, h, e in ((4.26, .30, .32), (7.55, .34, .5)):       # บัวรอบตึก
        for z in (3.4, -3.4):
            s.bx((0, y, z), (14.6 + e, h, .5 + e), "#c9bda4", "stone")
        for x in (-7, 7):
            s.bx((x, y, 0), (.5 + e, h, 6.8), "#c9bda4", "stone")
    for i in range(5):
        s.bx((-7 + i * 3.5, 4.0, 3.68), (.52, 7.3, .22), "#d2c6ad", "stone")
    s.skirt(-4.2, 4.2, -.12, .12, 3.5, 4.0, 10.6, 7.75, col="#b0502f", up=.05)
    s.tube("t", [(-4.3, 10.68, 0), (4.3, 10.68, 0)], .14, "#d9d0bd", "stone", "body", 9)
    R = random.Random(5)
    for i in range(5):
        _crate(s, -5.6 + (i % 3) * 1.0, .36 + (.9 if i > 2 else 0), 1.6 + .3 * (i % 2), .85, .1 * i)
        _bale(s, 1.2 + (i % 3) * 1.05, .36 + (.5 if i > 2 else 0), 1.7, ry=.05 * i, col=("#b79b66", "#8c5a44", "#6f7f8c")[i % 3])
    for i in range(3):
        _porc(s, 5.0 + i * .5, .36, 2.0 + .2 * (i % 2), .24)
    s.tube("t", [(0, 7.0, 3.7), (0, 9.4, 4.6)], .05, W2, "wood", "body", 7)
    G = [[(.02 + .06 * math.sin(u * 7), 9.2 - v * 1.1 - .1 * u, 4.55 + u * 1.7) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 4)]
    s.grid("t", G, "#b98a2c", "cloth", "body", .008, out=(-4, 8, 5))
    return s


def t_shrine():
    s = Life("shrine")                                        # ศาลเจ้าจีน
    s.bx((0, .22, 0), (8.6, .44, 7.4), "#a39c8f", "stone")
    s.bx((0, .50, 0), (7.8, .16, 6.6), "#b9b1a2", "stone")
    for i in range(3):
        s.bx((0, .10 + i * .18, 4.6 - i * .34), (3.0, .20, .40), "#b9b1a2", "stone")
    y = .58
    s.bx((0, y + 1.6, -2.4), (6.6, 3.2, .3), RD)
    for sg in (1, -1):
        s.bx((sg * 3.15, y + 1.6, -.9), (.3, 3.2, 3.2), RD)
        s.bx((sg * 2.25, y + 1.6, .65), (1.8, 3.2, .22), RD)
        s.lathe("t", [(.001, -.05), (.62, -.05), (.66, 0), (.62, .05), (.001, .05)], (sg * 2.25, y + 1.85, .78), "#5a2015", "wood", "body", 22, (0, 0, 1))
        for a in np.linspace(0, math.pi, 5)[:4]:
            d = np.array([math.cos(a), math.sin(a), 0]) * .60
            s.beam(np.array([sg * 2.25, y + 1.85, .85]) - d, np.array([sg * 2.25, y + 1.85, .85]) + d, .05, .05, GD, "gold")
        for x, z in ((sg * 3.2, 2.5), (sg * 1.25, 2.5)):
            s.lathe("t", [(.34, 0), (.36, .10), (.24, .24)], (x, y, z), "#b9b1a2", "stone", "body", 16)
            s.tube("t", [(x, y + .2, z), (x, y + 3.3, z)], [.17, .15], RD, "wood", "body", 14)
            s.tube("t", [(x + .18 * math.cos(t), y + .5 + t * .20, z + .18 * math.sin(t)) for t in np.linspace(0, 12.6, 40)], [.05] * 39 + [.10], GD, "gold", "body", 6)
        _lan(s, sg * 2.2, y + 2.35, 2.6, .30)
        s.bx((sg * .62, y + 1.35, .68), (1.18, 2.6, .10), "#7c1f1a")
        for r in range(5):
            for c in range(3):
                s.lathe("t", [(.05, 0), (.04, .035), (.001, .05)], (sg * (.28 + c * .32), y + .5 + r * .42, .74), GD, "metal", "body", 8, (0, 0, 1))
        # สิงโตหิน
        x, z = sg * 2.5, 4.0
        s.bx((x, .75, z), (.75, .62, .95), "#a39c8f", "stone")
        s.lathe("t", [(.001, -.38), (.26, -.30), (.32, 0), (.24, .30), (.001, .40)], (x, 1.40, z - .08), "#b6ae9f", "stone", "body", 12, (0, 1, -.35))
        s.lathe("t", [(.001, -.26), (.20, -.18), (.27, 0), (.21, .18), (.001, .25)], (x, 1.92, z + .14), "#b6ae9f", "stone", "body", 12)
        for i in range(9):
            a = i * .7
            s.lathe("t", [(.001, -.07), (.075, 0), (.001, .07)], (x + .25 * math.cos(a), 1.92 + .23 * math.sin(a), z + .04), "#a59d8e", "stone", "body", 6)
        for e in (1, -1):
            s.tube("t", [(x + e * .16, 1.35, z + .16), (x + e * .16, 1.10, z + .34)], .085, "#b6ae9f", "stone", "body", 8)
        s.bx((x, 1.84, z + .37), (.20, .13, .16), "#a59d8e", "stone")
    s.bx((0, y + 3.0, 2.5), (7.0, .32, .22), "#2f5a4c")
    s.bx((0, y + 2.72, 2.52), (7.0, .12, .26), GD, "gold")
    s.bx((0, y + 2.55, .80), (2.2, .60, .10), "#1f1a18")
    s.bx((0, y + 2.55, .86), (1.9, .10, .04), GD, "gold")
    GR = "#4d7a52"
    s.gable_roof(8.4, 7.4, 1.8, y + 3.2, c=1.35, col=GR, spire=0, hook=0, gable="panel", board=.16, ridge=False)
    ry = y + 3.2 + 1.86
    s.tube("t", [(x, ry + .10 + .95 * abs(x / 4.6) ** 4, 0) for x in np.linspace(-4.6, 4.6, 25)], [.05] + [.16] * 23 + [.05], "#c9bda4", "stone", "body", 9)
    for sg in (1, -1):                                        # มังกรสันหลังคา
        N = 26
        pts = [(sg * (3.3 - 2.4 * t), ry + .55 + .22 * math.sin(t * 11), .10 * math.sin(t * 9)) for t in np.linspace(0, 1, N)]
        s.tube("t", pts, [.03 + .11 * min(1, i / 9) for i in range(N)], "#c98f2a", "scale", "body", 8)
        e = np.array(pts[-1])
        s.lathe("t", [(.001, -.20), (.15, -.10), (.17, .05), (.09, .24), (.001, .28)], e + [-sg * .05, .06, 0], "#c98f2a", "gold", "body", 10, (-sg, .15, 0))
        for q in (.08, -.08):
            s.tube("t", [e + [0, .15, q], e + [sg * .22, .36, q * 2]], [.03, .004], "#efe6cf", "gold", "body", 5)
    s.lathe("t", [(.001, -.24), (.20, -.12), (.24, 0), (.20, .12), (.001, .24)], (0, ry + .55, 0), "#c8321f", "gold", "body", 14)
    s.lathe("t", [(.36, 0), (.30, .25), (.50, .50), (.56, .80), (.50, .84), (.46, .72), (.001, .70)], (0, 0, 6.2), "#5a5148", "metal", "body", 18)   # กระถางธูป
    for i in range(11):
        a = i * 2.4
        s.tube("t", [(.22 * math.cos(a), .72, 6.2 + .22 * math.sin(a)), (.26 * math.cos(a), 1.15, 6.2 + .26 * math.sin(a))], .010, "#a3241c", "wood", "body", 4)
    return s


def t_deck():
    s = Life("deck4")                                         # สะพานไม้ 4x4 ม. ผิวบนอยู่ที่ y=0
    for i in range(14):
        z = -1.86 + i * .286
        s.bx((0, -.035, z), (4.0 + .10 * math.sin(i * 2.7), .07, .27), srgb(W3) * (1 + .17 * math.sin(i * 5.1)))
    for x in (-1.75, 0, 1.75):
        s.beam((x, -.15, -2), (x, -.15, 2), .13, .15, W2)
    for x in (-1.75, 1.75):
        for z in (-1.0, 1.0):
            s.log((x, -2.6, z), (x, -.05, z), .12, int(x + z) % 4)
    s.log((-1.9, -.32, 1.0), (1.9, -.32, 1.0), .08, 1)
    return s


def t_moor():
    s = Life("moor")                                          # เสาผูกเรือ
    s.log((0, -2.6, 0), (0, .95, 0), .13, 2, tip=False)
    s.lathe("t", [(.15, 0), (.17, .04), (.10, .12), (.001, .14)], (0, .93, 0), W4, "wood", "body", 10)
    s.tube("t", [(.16 * math.cos(t), .45 + t * .010, .16 * math.sin(t)) for t in np.linspace(0, 25, 50)], .026, "#b59a66", "straw", "body", 5)
    return s


def t_lamp():
    s = Life("chlamp")                                        # เสาโคมแดง
    s.log((0, -.5, 0), (0, 3.3, 0), .075, 1)
    s.beam((-.75, 3.1, 0), (.75, 3.1, 0), .07, .08, RD)
    s.lathe("t", [(.10, 0), (.14, .08), (.001, .26)], (0, 3.28, 0), GD, "metal", "body", 9)
    for sg in (1, -1):
        s.beam((0, 2.7, 0), (sg * .5, 3.08, 0), .05, .05, W2)
        _lan(s, sg * .62, 2.52, 0, .23)
    return s


def _vboat(name, k):
    s = Life(name)
    P = s.hull(4.9, 1.55, .55, .55, .42, (W1, "#6f4630", W3)[k], y0=-.24)
    for u in (-.72, .0, .66):
        a = P(u, .8, .05)
        s.bx((0, a[1], a[2]), (abs(a[0]) * 1.8, .045, .26), W3)
    for u in np.linspace(-.85, .85, 9):
        s.tube("t", [P(u, v, .055) for v in np.linspace(-.95, .95, 9)], .02, W2, "wood", "body", 5)
    for e in (1, -1):
        s.tube("t", [P(e * .94, 0) + [0, .05, 0], P(e, 0) + [0, .25, e * .04], P(e, .9) * [0, 1, 1] + [0, .14, e * .12]], [.05, .075, .055], W2, "wood", "body", 7, sub=3)
    c = ("#c8872c", "#a83a2a", "#3f6f6a")[k]                  # ร่มกระดาษ
    s.tube("t", [(.0, 0, -.25), (.0, 2.15, -.25)], .022, BB[1], "wood", "body", 6)
    s.lathe("t", [(1.18, -.02), (1.20, 0), (.62, .30), (.05, .50)], (0, 1.72, -.25), c, "cloth", "body", 20)
    s.lathe("t", [(.05, .44), (1.16, -.03)], (0, 1.70, -.25), srgb(c) * .6, "cloth", "body", 20)
    s.lathe("t", [(1.05, .055), (1.08, .075), (.98, .11)], (0, 1.735, -.25), "#e6d7b2", "cloth", "body", 20)
    if k == 0:                                                # เรือก๋วยเตี๋ยว: เตา หม้อ ชามซ้อน
        s.lathe("t", [(.24, 0), (.27, .14), (.24, .32), (.18, .32), (.001, .2)], (0, .02, -.75), "#a5623c", "stone", "body", 14)
        s.lathe("t", [(.10, .28), (.24, .34), (.27, .54), (.25, .55), (.22, .44), (.001, .44)], (0, .04, -.75), "#5a5a5c", "metal", "body", 16)
        for i in range(3):
            for j in range(4 - i):
                s.lathe("t", [(.05, 0), (.11, .06), (.10, .06), (.001, .03)], (-.42 + i * .02, .05 + j * .05, .30 + i * .28), PC, "stone", "body", 12)
        s.goods((.32, .02, .35), .55, 1, "gg")
        s.goods((.05, .02, .95), .55, 0, "fg")
        s.jar(.42, -.35, .13, .02)
    elif k == 1:
        for i in range(5):
            s.goods(((-.25, .25)[i % 2], .02, -1.35 + i * .52), .66, i * 3 + 1, "fgff")
    else:
        for i in range(6):                                    # พับผ้าและเครื่องกระเบื้อง
            s.bx((-.30, .10 + (i % 3) * .11, -1.1 + (i // 3) * .62), (.55, .10, .5), ("#8c2f3a", "#c9973e", "#39507a", "#4d7a52", "#7c4a7a", "#d8c79a")[i], "brocade")
        for i in range(4):
            _porc(s, .32, .02, -1.2 + i * .45, .13)
        s.goods((0, .02, .85), .55, 1, "p")
    a, b = np.array([.62, .50, .9]), np.array([.95, .30, -1.3])
    s.tube("t", [a, b], .022, W3, "wood", "body", 6)
    return s


def t_rowboat():
    s = Life("rowboat")
    P = s.hull(4.8, 1.45, .52, .60, .44, "#94603a", y0=-.24)
    for u in (-.62, -.12, .42):
        a = P(u, .8, .05)
        s.bx((0, a[1] - .02, a[2]), (abs(a[0]) * 1.85, .05, .30), W3)
    for u in np.linspace(-.85, .85, 11):
        s.tube("t", [P(u, v, .055) for v in np.linspace(-.95, .95, 9)], .022, W2, "wood", "body", 5)
    for e in (1, -1):
        s.tube("t", [P(e * .94, 0) + [0, .05, 0], P(e, 0) + [0, .25, e * .04], P(e, .9) * [0, 1, 1] + [0, .16, e * .16]], [.05, .075, .055], RD, "wood", "body", 7, sub=3)
        s.tube("t", [P(u, e * .84) + [e * .02, 0, 0] for u in np.linspace(-.95, .95, 19)], .022, RD, "wood", "body", 5)
    return s


def t_crane():
    s = Life("crane")                                         # ปั้นจั่นไม้ยกสินค้า
    for sg in (1, -1):
        s.beam((sg * .9, .08, -1.3), (sg * .9, .08, 1.3), .20, .18, W2)
        s.beam((sg * .9, .1, -1.0), (0, 4.4, 0), .15, .15, W1)
        s.beam((sg * .9, .1, 1.0), (0, 4.4, 0), .15, .15, W1)
        s.beam((sg * .68, 1.1, -.76), (sg * .68, 1.1, .76), .10, .10, W2)
    s.beam((0, 2.6, -1.9), (0, 6.3, 3.4), .20, .22, W1)
    s.lathe("t", [(.22, -.12), (.22, .12)], (0, 6.2, 3.35), "#4a4846", "metal", "body", 14, (1, 0, 0))
    s.lathe("t", [(.16, -.85), (.16, .85)], (0, 1.1, 0), W3, "wood", "body", 12, (1, 0, 0))
    for sg in (1, -1):
        for a in np.linspace(0, math.pi, 4)[:3]:
            d = np.array([0, math.cos(a), math.sin(a)]) * .72
            s.beam(np.array([sg * 1.0, 1.1, 0]) - d, np.array([sg * 1.0, 1.1, 0]) + d, .06, .06, W3)
    s.tube("t", [(0, 1.25, .1), (0, 6.35, 3.2), (0, 6.2, 3.57), (0, 3.4, 3.57)], .025, "#b59a66", "straw", "body", 5)
    for a in range(4):
        p = np.array([math.cos(a * 1.571 + .78) * .5, 2.3, 3.57 + math.sin(a * 1.571 + .78) * .5])
        s.tube("t", [(0, 3.4, 3.57), p], .018, "#b59a66", "straw", "body", 4)
    _crate(s, 0, 1.62, 3.57, .72)
    return s


def t_cargo():
    s = Life("cargo")
    R = random.Random(9)
    for x, z, k, y in ((-1.0, -.4, .9, 0), (-.1, -.5, .8, 0), (-.6, -.45, .7, .9), (-1.1, .6, .65, 0)):
        _crate(s, x, y, z, k, R.uniform(-.15, .15))
    for i in range(6):
        _bale(s, .95 + (i % 2) * .15, (i // 2) * .48, (-.5, .1)[i % 2] + .25, .95, .47, .56, ("#b79b66", "#8c5a44", "#6f7f8c")[i % 3], R.uniform(-.1, .1))
    for i in range(4):
        _porc(s, -.35 + i * .40, 0, 1.05 + .12 * (i % 2), .20)
    s.sack(1.55, 0, 1.0, .25)
    s.sack(1.75, 0, .5, .23)
    s.tube("t", [(.2 + .3 * math.cos(t), .03 + t * .005, .55 + .3 * math.sin(t)) for t in np.linspace(0, 20, 40)], .025, "#b59a66", "straw", "body", 5)
    return s


def t_net():
    s = Life("liftnet")                                       # ยอยักษ์: ยื่นไปทาง +z
    for sg in (1, -1):
        s.log((sg * 1.1, -2.2, 0), (sg * .9, 2.0, 0), .10, 1)
        s.bam((sg * 1.0, 1.9, 0), (sg * .25, 4.6, 5.6), .06, 2)
        s.bam((sg * 1.0, 1.9, 0), (sg * .3, 3.4, -3.0), .06, 1)
    s.log((-1.2, 1.9, 0), (1.2, 1.9, 0), .08, 2)
    s.bx((0, 3.4, -3.0), (.9, .5, .4), "#8a8378", "stone")
    top = np.array([0, 4.6, 5.7])
    C = [np.array([a * 2.7, 1.55, 5.7 + b * 2.7]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for c in C:
        m = (top + c) / 2 + [0, .55, 0]
        s.tube("t", [top, m, c], [.045, .035, .02], BB[1], "wood", "body", 6, sub=4)
    f = lambda u, v: np.array([u * 2.7, 1.55 - 1.05 * (1 - u * u) * (1 - v * v) - .12 * (2 - u * u - v * v), 5.7 + v * 2.7])
    for k in np.linspace(-1, 1, 15):
        r = .022 if abs(k) == 1 else .0085
        s.tube("t", [f(k, v) for v in np.linspace(-1, 1, 11)], r, "#d8ccb0", "cloth", "body", 3)
        s.tube("t", [f(v, k) for v in np.linspace(-1, 1, 11)], r, "#d8ccb0", "cloth", "body", 3)
    s.tube("t", [(0, 3.3, -3.0), (0, 1.2, -2.4)], .02, "#b59a66", "straw", "body", 4)
    return s


def t_plank():
    s = Life("gangway")                                       # สะพานขึ้นเรือ ยาว 1 ม. ตามแกน x ยืดได้ ผิวบน y=0
    for i in range(6):
        s.bx((-.5 + (i + .5) / 6, -.03, 0), (.155, .06, 1.9), srgb(W3) * (1 + .12 * math.sin(i * 4)))
    for z in (-.8, .8):
        s.beam((-.5, -.12, z), (.5, -.12, z), .10, .12, W2)
        s.bx((-.42, .42, z * 1.12), (.05, .95, .06), W2)
        s.beam((-.5, .88, z * 1.12), (.5, .88, z * 1.12), .05, .06, RD)
    return s


def q_paddle():
    s = Life("p_paddle")
    s.tube("t", [(0, .62, 0), (0, 0, 0), (0, -.55, 0)], [.017, .018, .020], W3, "wood", "body", 8)
    s.tube("t", [(-.07, .63, 0), (.07, .63, 0)], .018, W2, "wood", "body", 7)
    s.tube("t", [(0, -.50, 0), (0, -.62, 0), (0, -.85, 0), (0, -1.10, 0), (0, -1.20, 0)], [.02, .06, .098, .085, .02], W3, "wood", "body", 10, .22, sub=2)
    s.tube("t", [(0, -.80, 0), (0, -.86, 0)], [.099, .1], RD, "wood", "body", 10, .23)
    return s


def q_chest():
    s = Life("p_chest")
    s.bx((0, 0, 0), (.58, .30, .36), "#7a4a2c")
    s.lathe("t", [(.001, -.275), (.18, -.275), (.18, .275), (.001, .275)], (0, .145, 0), "#8a5836", "wood", "body", 16, (1, 0, 0), sx=1)
    for sg in (1, -1):
        s.grid("t", [[(sg * .285, .14, 0)] * 9, [(sg * .285, .14 + .178 * math.sin(a), .178 * math.cos(a)) for a in np.linspace(0, math.pi, 9)]], "#7a4a2c", "wood", "body", .008, out=(0, .14, 0))
    for x in (-.22, 0, .22):
        s.bx((x, 0, 0), (.045, .315, .375), GD, "metal")
        s.tube("t", [(x, .145 + .187 * math.sin(a), .187 * math.cos(a)) for a in np.linspace(0, math.pi, 11)], .014, GD, "metal", "body", 5)
    s.bx((0, .10, .19), (.09, .12, .03), "#c9ced2", "metal")
    return s


PORT = [lambda: _ship("bigjunk", "#d8c69c", RD), lambda: _ship("pjunk", "#5e2620", "#1f1a1a", 1), t_raft, t_depot, t_shrine, t_deck, t_moor, t_lamp, lambda: _vboat("vboat1", 0), lambda: _vboat("vboat2", 1), lambda: _vboat("vboat3", 2), t_rowboat, t_crane, t_cargo, t_net, t_plank, q_paddle, q_chest]
