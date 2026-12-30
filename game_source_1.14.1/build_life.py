# build_life.py : กระท่อม แผงตลาด เรือ เกวียน วัว เต็นท์ ลังไม้ และลำต้นไม้ใหญ่ ตาม ref S__14098440, 471, 486, 490-494
KIND += [k for k in ("bark",) if k not in KIND]
BB = ["#c2a05c", "#b08d4c", "#cbb06c", "#a58448"]             # ไม้ไผ่


class Life(Royal):
    def bam(s, a, b, r=.045, k=0, seg=7):
        a, b = np.asarray(a, float), np.asarray(b, float)
        L = np.linalg.norm(b - a)
        n = max(2, int(L / getattr(s, 'step', .42)))
        P, R_ = [], []
        for i in range(n + 1):
            for d, q in ((-.012, 1), (0, 1.16), (.012, 1)):
                t = i / n + d / max(L, .1)
                if 0 <= t <= 1:
                    P.append(a + (b - a) * t)
                    R_.append(r * q)
        s.tube("t", P, R_, srgb(BB[k % 4]), "wood", "body", seg)

    def hull(s, L, B, D, sheer, rock, col, n=21, m=11, th=.05, p=2.4, y0=0, kind="wood", stern=0):
        """ท้องเรือ: คืนฟังก์ชันหาจุด (u ตามยาว -1..1, v กราบซ้ายถึงขวา -1..1)"""
        def P(u, v, ins=0):
            au = abs(u)
            w = B / 2 * max(.02, 1 - au ** p) ** .62
            if stern and u < 0:
                w = B / 2 * max(stern, 1 - au ** (p + 1.5)) ** .6
            k, g = rock * au ** 2.6, D + sheer * au ** 2.3
            a = v * math.pi / 2
            return np.array([(w - ins) * math.copysign(abs(math.sin(a)) ** .82, a), y0 + k + ins + (g - k - ins) * (1 - math.cos(a)) ** .85, u * L / 2 * (1 - .02 * (1 - math.cos(a)))])
        G = [[P(u, v) for u in np.linspace(-1, 1, n)] for v in np.linspace(-1, 1, m)]
        s.grid("t", G, col, kind, "body", 0, out=(0, D * 2, 0))
        G2 = [[P(u * .985, v, th) for u in np.linspace(-1, 1, n)] for v in np.linspace(-1, 1, m)]
        s.grid("t", G2, srgb(col) * .72, kind, "body", 0, out=(0, -D * 6, 0))
        for sg in (1, -1):                                    # กราบ
            s.tube("t", [P(u, sg) + [0, .01, 0] for u in np.linspace(-1, 1, n)], th * .95, W2, "wood", "body", 7)
        if stern:                                             # แผ่นปิดท้ายเรือ คานขวาง หลักท้าย และหางเสือ
            rib = [(P(-1, -v), P(-1, v)) for v in np.linspace(.10, 1, 12)]
            top = rib[-1][1][1]
            s.grid("t", [[P(-1, 0)] * 7] + [[a + (b - a) * k + [0, 0, -.10 * math.sin(k * math.pi)] for k in np.linspace(0, 1, 7)] for a, b in rib], srgb(col) * .92, kind, "body", th, out=(0, y0 + D / 2, L))
            for i in range(3, 12, 2):                         # แนวไม้กระดาน
                a, b = rib[i]
                s.tube("t", [a + (b - a) * k + [0, -.02, -.03 - .10 * math.sin(k * math.pi)] for k in np.linspace(0, 1, 9)], th * (.95 if i == 11 else .42), W2, "wood", "body", 6)
            s.tube("t", [P(-1, v) + [0, 0, -.04] for v in np.linspace(-1, 1, 25)], th * .95, "#8c231d", "wood", "body", 7)
            z = P(-1, 0)[2] - .10
            lo = P(-1, 0)[1]
            s.tube("t", [(0, lo - .05, z - .06), (0, (lo + top) / 2, z - .16), (0, top + .10, z - .08)], th * 1.2, W2, "wood", "body", 8)
            h, w = (top - lo) * .78, B * .20
            y = lo - .22 * (top - lo)
            s.grid("t", [[(x, y + h * k, z - .24 - w * f * (1 - .45 * k)) for f in (0, .5, 1)] for x in (.05,) for k in (0, .33, .66, 1)], srgb(W2) * 1.1, "wood", "body", .10, out=(-5, y, z))
            s.tube("t", [(0, y, z - .22), (0, top + .35, z - .22)], th * .8, W2, "wood", "body", 8)
            for k in (.18, .55, .88):
                s.bx((0, y + h * k, z - .24 - w * .42 * (1 - .45 * k)), (.17, .09, w * .86 * (1 - .45 * k)), "#4e4a44", "metal")
        return P

    def goods(s, c, w, seed, kinds="fpgs"):
        """ของขายในกระจาดหรือกองบนแผง"""
        R = random.Random(seed)
        k = kinds[seed % len(kinds)]
        x, y, z = c
        s.lathe("t", [(w * .30, 0), (w * .44, .06), (w * .50, .13), (w * .47, .13), (w * .40, .05), (.001, .05)], c, "#c49a55", "straw", "body", 14)
        if k in "fg":
            cl = {"f": ("#d98a1e", "#c23a22", "#e3b02a", "#7f9e34"), "g": ("#5e8a30", "#3f6f2c", "#8aa83c", "#c7c15a")}[k][seed % 4]
            for i in range(15):
                a, r = i * 2.4, w * .36 * math.sqrt((i % 11 + .5) / 11)
                s.lathe("t", [(.0005, -.052), (.040, -.034), (.054, 0), (.040, .034), (.0005, .050)], (x + math.cos(a) * r, y + .13 + (.075 if i > 10 else 0) + R.uniform(0, .015), z + math.sin(a) * r), srgb(cl) * R.uniform(.8, 1.2), "fur", "body", 7)
        elif k == "p":
            s.lathe("t", [(w * .40, .08), (w * .30, .16), (w * .12, .24), (.001, .26)], c, "#e9dfc4", "stone", "body", 12)
        else:
            for i in range(7):
                a = i * .9
                p = np.array([x + math.cos(a) * w * .16, y + .13 + i * .012, z + math.sin(a) * w * .16])
                t = np.array([math.cos(a * 1.7), 0, math.sin(a * 1.7)]) * w * .30
                s.tube("t", [p - t, p - t * .4, p + t * .5, p + t * .8, p + t * 1.15], [.006, .030, .026, .009, .030], "#8d9696", "scale", "body", 6, .5)

    def sack(s, x, y, z, r=.24, ry=0):
        s.lathe("t", [(r * .7, 0), (r * 1.05, r * .25), (r, r * 1.0), (r * .62, r * 1.75), (r * .24, r * 2.0), (r * .34, r * 2.25), (.001, r * 2.2)], (x, y, z), "#b59a6a", "cloth", "body", 12)


def l_hut():
    s = Life("hut")
    s.step = 1.5
    L, W, F, H = 4.5, 3.5, 1.5, 2.0
    D = 1.75
    for i, x in enumerate((-L / 2, 0, L / 2)):
        for j, z in enumerate((-W / 2, W / 2)):
            s.log((x, -.2, z), (x, F + H + .1, z), .095, i + j)
        s.log((x, -.2, W / 2 + D), (x, F + (.85 if x else -.02), W / 2 + D), .075, i)
        s.log((x, F - .10, -W / 2 - .2), (x, F - .10, W / 2 + D + .15), .065, 1, seg=6)
    for i in range(24):                                       # พื้นฟากไผ่
        z = -W / 2 - .05 + (W + D + .15) * (i + .5) / 24
        s.bam((-L / 2 - .15, F, z), (L / 2 + .15, F, z), .042, i, 5)

    def mat(a, b, y, h, hole=None):                           # ฝาขัดแตะ
        a, b = np.array([a[0], y, a[1]]), np.array([b[0], y, b[1]])
        T = b - a
        w = np.linalg.norm(T)
        segs = [(0, 1, 0, 1)] if not hole else [(0, hole[0], 0, 1), (hole[1], 1, 0, 1), (hole[0], hole[1], hole[3], 1)] + ([(hole[0], hole[1], 0, hole[2])] if hole[2] > 0 else [])
        n = np.cross(T / w, [0, 1, 0])
        for u0, u1, v0, v1 in segs:
            s.grid("t", [[a + T * u + [0, h * v, 0] + n * .012 * math.sin(u * 40 + v * 9) for u in np.linspace(u0, u1, 6)] for v in np.linspace(v0, v1, 4)], "#c9a765", "straw", "body", .035, out=a + T / 2 - n * 5 + [0, h / 2, 0])
        for v in (.03, .5, .97):
            for u0, u1 in ([(0, 1)] if not hole or not (hole[2] < v < hole[3]) else [(0, hole[0]), (hole[1], 1)]):
                s.bam(a + T * u0 + [0, h * v, 0] + n * .05, a + T * u1 + [0, h * v, 0] + n * .05, .032, 1, 5)
        k = int(w / .55)
        for i in range(k + 1):
            u = i / k
            if hole and hole[0] < u < hole[1]:
                continue
            s.bam(a + T * u + n * .055, a + T * u + [0, h, 0] + n * .055, .026, i, 5)
    mat((-L / 2, W / 2), (L / 2, W / 2), F, H, (.38, .60, 0, .84))
    mat((L / 2, W / 2), (L / 2, -W / 2), F, H, (.35, .65, .38, .78))
    mat((L / 2, -W / 2), (-L / 2, -W / 2), F, H, (.35, .60, .38, .78))
    mat((-L / 2, -W / 2), (-L / 2, W / 2), F, H)
    s.bx((0, F + H * .4, 0), (L - .3, H * .8, W - .4), "#1c130c", "wood")
    for a, b in (((L / 2 + .06, F + H * .80, -.55), (L / 2 + .62, F + H * .52, -.55)),):  # บานกระทุ้ง
        s.grid("t", [[np.array(a) * (1 - t) + np.array(b) * t + [0, 0, z] for z in (0, 1.05)] for t in (0, 1)], "#c9a765", "straw", "body", .03, out=(0, 9, 0))
        s.bam(np.array(b) + [0, 0, .5], (L / 2 + .06, F + .45, 0), .022, 1, 5)
    s.thatch(L + 1.3, W + 1.7, 1.75, F + H - .30)
    for e in (1, -1):
        mat2 = [[(e * (L / 2 + .06), F + H + 1.55 * v, (1 - v * .97) * W * .52 * u) for u in (-1, -.5, 0, .5, 1)] for v in np.linspace(0, 1, 5)]
        s.grid("t", mat2, "#b8965a", "straw", "body", .03, out=(0, F + H + .5, 0))
    zf = W / 2 + D
    for a, b in (((-L / 2, zf), (-.55, zf)), ((.55, zf), (L / 2, zf)), ((-L / 2, W / 2), (-L / 2, zf)), ((L / 2, W / 2), (L / 2, zf))):
        for y in (.42, .78):
            s.bam((a[0], F + y, a[1]), (b[0], F + y, b[1]), .036, 1, 6)
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / .5))
        for i in range(n + 1):
            t = i / n
            s.bam((a[0] + (b[0] - a[0]) * t, F, a[1] + (b[1] - a[1]) * t), (a[0] + (b[0] - a[0]) * t, F + .86, a[1] + (b[1] - a[1]) * t), .032, i, 5)
    for sg in (1, -1):
        s.log((sg * .42, -.1, zf + 1.15), (sg * .42, F + .15, zf - .02), .055, 1, seg=6)
    for i in range(5):
        t = (i + .6) / 5
        s.bam((-.52, F * t, zf + 1.05 * (1 - t)), (.52, F * t, zf + 1.05 * (1 - t)), .042, i, 6)
    s.jar(-1.7, W / 2 + .5, .22, F + .05)
    s.jar(1.6, .5, .30)
    s.jar(1.05, .1, .24)
    for i in range(7):                                        # ฟืน
        s.log((-1.8 + (i % 4) * .17, .08 + (i // 4) * .15, -1.1), (-1.8 + (i % 4) * .17, .08 + (i // 4) * .15, -.1), .075, i, seg=6)
    s.goods((1.55, F + .05, W / 2 + .75), .55, 1)
    for i in range(4):                                        # ปลาตากแห้ง
        x = -1.7 + i * .28
        s.tube("t", [(x, F + 1.35, zf - .05), (x, F + 1.05, zf - .05), (x + .02, F + .92, zf - .05)], [.02, .045, .03], "#9c7a4c", "scale", "body", 5, .35)
    s.bam((-L / 2, F + 1.38, zf - .05), (-.4, F + 1.38, zf - .05), .02, 0, 5)
    s.bam((-.4, F, zf - .05), (-.4, F + 1.42, zf - .05), .025, 1, 5)
    s.bam((-L / 2, F, zf - .05), (-L / 2, F + 1.42, zf - .05), .025, 1, 5)
    return s


def _stall(name, k):
    s = Life(name)
    cl = ("#a83a2a", "#3a527c", "#c08a30")[k % 3]
    for sx in (1, -1):
        s.bam((sx * 1.45, -.1, 1.0), (sx * 1.45, 2.25, 1.0), .055, 1)
        s.bam((sx * 1.45, -.1, -1.0), (sx * 1.45, 2.95, -1.0), .055, 2)
        s.bam((sx * 1.45, 2.95, -1.05), (sx * 1.45, 2.10, 1.35), .042, 1)
        s.bam((sx * 1.45, .75, 1.0), (sx * 1.45, .75, -1.0), .04, 3)
    for z, y in ((-1.0, 2.92), (1.0, 2.24)):
        s.bam((-1.75, y, z), (1.75, y, z), .045, 2)
    if k == 1:                                                # หลังคาจาก
        for q in range(5):
            y0, y1 = 3.12 - q * .19, 3.12 - (q + 1) * .19 - .05
            z0, z1 = -1.45 + q * .60, -1.45 + (q + 1) * .60 + .12
            s.grid("t", [[(x, y0 + (y1 - y0) * t + (.07 if t else 0) + .02 * math.sin(x * 5 + q), z0 + (z1 - z0) * t) for x in np.linspace(-1.95, 1.95, 13)] for t in (0, 1)], srgb("#b99a5c") * (1 + .1 * math.sin(q * 2)), "straw", "body", .07, out=(0, 0, 0))
    else:                                                     # ผ้าใบหย่อน ชายระบาย
        G = [[(x * 1.85, 3.17 - .92 * t - .13 * math.sin(t * math.pi) * (1 - .5 * x * x) + .05 * math.cos(x * 6), -1.25 + 2.85 * t) for x in np.linspace(-1, 1, 13)] for t in np.linspace(0, 1, 8)]
        s.grid("t", G, cl, "cloth", "body", .015, out=(0, 0, 0))
        s.grid("t", [G[-1], [np.array(p) - [0, .26 + .07 * (i % 2), -.02] for i, p in enumerate(G[-1])]], srgb("#e6d7b2"), "cloth", "body", .01, out=(0, 2, 0))
        for i in range(0, 13, 4):
            s.grid("t", [[np.array(G[j][i]) + [dx, .012, 0] for dx in (-.09, .09)] for j in range(8)], "#e6d7b2", "cloth", "body", 0, out=(0, 0, 0))
    # แผงสองชั้น
    s.bx((0, .80, .45), (2.8, .07, 1.0), W3, "wood", rx=.12)
    s.bx((0, 1.18, -.35), (2.8, .06, .60), W1, "wood")
    for sx in (-1.3, 0, 1.3):
        for z, h in ((.88, .74), (.02, .80), (-.60, 1.15)):
            s.bx((sx, h / 2, z), (.07, h, .07), W2)
    s.bx((0, .50, .92), (2.75, .55, .03), W1, "wood")
    for i in range(3):
        s.goods((-.9 + i * .9, .84 + .02, .50), .80, i + k * 2, ("ffgg", "pspf", "gfps")[k])
    for i in range(3):
        if k == 1:
            s.jar(-.95 + i * .85, -.35, .15 + .03 * (i % 2), 1.21, ("#8a4a30", "#5d6a4a", "#a5623c")[i])
        else:
            s.goods((-.95 + i * .9, 1.21, -.35), .55, i * 3 + k + 1, "gfpf")
    if k == 1:
        for i in range(5):
            s.jar(-1.9 + (i % 2) * .5 + (i // 2) * 1.6, 1.55 + (i % 2) * .15, .20 + .05 * (i % 3), 0, ("#8a4a30", "#7a5236", "#a5623c")[i % 3])
    else:
        s.sack(-1.95, 0, .9, .27)
        s.sack(-2.15, 0, .35, .24)
        s.goods((1.95, 0, .95), .70, 2 + k, "gfsp")
        for i in range(6):                                    # กล้วยแขวน
            a = i * 1.05
            s.tube("t", [(1.0 + .02 * math.cos(a), 2.15, .95 + .02 * math.sin(a)), (1.0 + .10 * math.cos(a), 1.98, .95 + .10 * math.sin(a)), (1.0 + .08 * math.cos(a), 1.80, .95 + .08 * math.sin(a))], [.018, .030, .010], "#d8b02c", "fur", "body", 6, sub=2)
    s.lantern(-1.0, 1.85, 1.02)
    return s


def l_boat(canopy=True):
    s = Life("boat1" if canopy else "boat2")
    P = s.hull(6.2 if canopy else 5.2, 1.45, .55, .62, .50, W1, y0=-.24)
    L = 6.2 if canopy else 5.2
    for u in (-.62, -.30, .05, .40, .70):
        a, b = P(u, -.80, .05), P(u, .80, .05)
        s.bx(((a[0] + b[0]) / 2, a[1], a[2]), (abs(b[0] - a[0]) * .90, .045, .26), W3)
    for u in np.linspace(-.85, .85, 11):
        s.tube("t", [P(u, v, .055) for v in np.linspace(-.95, .95, 9)], .022, W2, "wood", "body", 5)
    for e in (1, -1):
        s.tube("t", [P(e * .94, 0) + [0, .05, 0], P(e, 0) + [0, .25, e * .04], P(e, .9) * [0, 1, 1] + [0, .16, e * .16]], [.05, .075, .055], W2, "wood", "body", 7, sub=3)
    if canopy:
        rows = [[(.70 * math.sin(a), .50 + .92 * math.cos(a), z + .05 * math.cos(a)) for z in np.linspace(-2.0, -.1, 7)] for a in np.linspace(-1.42, 1.42, 13)]
        s.grid("t", rows, "#b99a5c", "straw", "body", .03, out=(0, .4, -1))
        for z in (-2.0, -1.05, -.1):
            s.tube("t", [(.73 * math.sin(a), .50 + .95 * math.cos(a), z + .05 * math.cos(a)) for a in np.linspace(-1.5, 1.5, 11)], .024, BB[1], "wood", "body", 6)
            for sg in (1, -1):
                s.bam((sg * .70, .28, z), (sg * .73, .62, z), .022, 1, 5)
        s.jar(-.30, .35, .17, -.02)
        s.sack(.25, -.02, -1.4, .18)
        a, b = np.array([.50, .72, 1.35]), np.array([1.95, -.25, -.55])
    else:
        for i in range(4):
            s.goods(((-.22, .22)[i % 2], .02, -1.25 + i * .72), .62, i + 1, "fgfg")
        a, b = np.array([.35, .55, .9]), np.array([1.55, -.20, -.9])
    d = (b - a) / np.linalg.norm(b - a)
    s.tube("t", [a, b], .026, W3, "wood", "body", 7)
    s.tube("t", [b - d * .12, b + d * .10, b + d * .42, b + d * .72, b + d * .80], [.026, .06, .105, .095, .03], W3, "wood", "body", 8, .22)
    s.tube("t", [(.05 + .13 * math.cos(t), P(.60, 0)[1] + .16, P(.60, 0)[2] + .13 * math.sin(t)) for t in np.linspace(0, 12, 26)], .02, "#b59a66", "straw", "body", 5)
    return s


def l_warboat():
    s = Life("warboat")
    P = s.hull(11.5, 1.9, .75, 1.55, .85, W1, n=29, y0=-.32, p=3.0)
    for sg in (1, -1):
        s.tube("t", [P(u, sg * .86) + [sg * .03, 0, 0] for u in np.linspace(-.98, .98, 27)], .05, "#8c231d", "wood", "body", 6)
        s.tube("t", [P(u, sg * .70) + [sg * .03, 0, 0] for u in np.linspace(-.97, .97, 27)], .03, GD, "metal", "body", 6)
        for i in range(11):
            u = -.55 + i * .11
            p = P(u, sg)
            s.lathe("t", [(.27, 0), (.28, .02), (.18, .08), (.08, .11), (.07, .15), (.001, .18)], p + [sg * .05, -.02, 0], "#a98238", "leather", "body", 14, (sg, 0, 0))
        for i in range(6):
            u = -.5 + i * .19
            a = P(u, sg) + [-sg * .5, .35, .25]
            b = P(u, sg) + [sg * 1.25, -.62, -.55]
            d = (b - a) / np.linalg.norm(b - a)
            s.tube("t", [a, b], .022, W3, "wood", "body", 6)
            s.tube("t", [b - d * .1, b + d * .2, b + d * .5], [.03, .09, .05], "#8c231d", "wood", "body", 6, .25)
    for i in range(9):
        p = P(-.68 + i * .17, -.8, .05)
        s.bx((0, p[1], p[2]), (abs(p[0]) * 2, .05, .30), W3)
    for e in (1, -1):                                         # หัวท้ายเรือปิดทอง
        s.tube("t", [P(e * .93, 0) + [0, .15, 0], P(e, .5) * [0, 1, 1] + [0, .1, e * .05], P(e, .99) * [0, 1, 1] + [0, .25, e * .16], P(e, .99) * [0, 1, 1] + [0, .75, e * .06]], [.08, .12, .11, .01], GD, "gold", "body", 9, sub=4)
    s.flag(0, 1.55, -5.1, 2.6, 1)
    for i in range(5):
        x = -.4 + i * .2
        s.tube("t", [(x, .4, -3.1), (x, 1.9, -3.2)], .015, W3, "wood", "body", 5)
        s.lathe("t", [(.012, 0), (.035, .08), (.001, .30)], (x, 1.9, -3.2), "#c9ced2", "steel", "body", 6, sx=.4)
    return s


def l_junk():
    s = Life("junk")
    s.old = .10
    P = s.hull(15.5, 4.7, 1.9, 1.5, 1.0, "#7a4a2c", n=31, m=15, th=.10, p=3.2, y0=-1.0, stern=.35)
    for sg in (1, -1):
        for v, c, r in ((.93, "#8c231d", .08), (.80, W4, .10), (.62, W4, .09)):
            s.tube("t", [P(u, sg * v) + [sg * .04, 0, 0] for u in np.linspace(-.99, .97, 27)], r, c, "wood", "body", 6)
        for u in np.linspace(-.8, .75, 16):                   # ราวกราบ
            p = P(u, sg)
            s.bx(p + [0, .25, 0], (.07, .5, .07), W2)
        s.tube("t", [P(u, sg) + [0, .52, 0] for u in np.linspace(-.8, .75, 16)], .05, "#8c231d", "wood", "body", 6)
        e = P(.80, sg * .78)
        s.lathe("t", [(.24, 0), (.24, .04), (.001, .06)], e + [sg * .04, 0, 0], "#efe6cf", "eye", "body", 16, (sg, .1, .35))
        s.lathe("t", [(.12, .04), (.12, .08), (.001, .10)], e + [sg * .04, 0, 0], "#120c08", "eye", "body", 12, (sg, .1, .35))
    G = [[(x * (abs(P(u, 1)[0]) - .08), .62 + 1.2 * max(0, abs(u) - .55) ** 1.4, P(u, 1)[2]) for x in (-1, -.5, 0, .5, 1)] for u in np.linspace(-.97, .93, 21)]
    s.grid("t", G, W3, "wood", "body", .06, out=(0, -5, 0))
    # ห้องท้ายเรือสองชั้น
    s.bx((0, 1.55, -5.6), (3.5, 1.5, 3.0), W1)
    s.bx((0, 2.36, -5.6), (3.9, .14, 3.5), "#8c231d")
    s.bx((0, 2.95, -6.2), (3.1, 1.1, 1.9), W1)
    s.bx((0, 3.55, -6.2), (3.5, .12, 2.4), "#8c231d")
    for y, z0, z1, w in ((2.43, -3.95, -7.25, 1.85), (3.6, -5.05, -7.35, 1.65)):
        for sg in (1, -1):
            s.rail((sg * w, z0), (sg * w, z1), y, .55, .3, "#8c231d")
        s.rail((-w, z0), (w, z0), y, .55, .3, "#8c231d")
        s.rail((-w, z1), (w, z1), y, .55, .3, "#8c231d")
    for sg in (1, -1):
        for z in (-4.8, -5.6, -6.4):
            s.bx((sg * 1.77, 1.6, z), (.05, .5, .45), "#1c120c")
            s.bx((sg * 1.79, 1.6, z), (.05, .6, .06), GD, "gold")
    s.bx((0, 1.4, -4.08), (.9, 1.3, .06), "#8c231d")
    for z, h, w, r in ((4.6, 7.0, 3.6, .14), (-.2, 10.5, 5.4, .19), (-6.0, 7.6, 2.8, .11)):
        y0 = .5 if z > -5 else 3.4
        s.tube("t", [(0, y0, z), (0, h * .5, z), (0, h + .6, z)], [r, r * .9, r * .45], W2, "wood", "body", 10)
        n = 8
        y1, y2 = y0 + 1.5, h
        G = []
        for i in range(n + 1):                                # ใบสำเภามีพรวน
            t = i / n
            hw = w * (1 - .38 * t ** 1.6)
            yy = y1 + (y2 - y1) * t
            row = [(x * hw - hw * .18, yy + .55 * t * x * .5 + (.30 * t * (x + .2)), z + .22 + .38 * math.sin((x + 1) * 1.45) * (1 - .2 * t) + .05 * math.sin(t * 25)) for x in np.linspace(-.62, .62, 9)]
            G.append(row)
            s.tube("t", [np.array(p) + [0, 0, .03] for p in row], .035, BB[1], "wood", "body", 5)
        G2 = []
        for i in range(n):
            a, b = np.array(G[i]), np.array(G[i + 1])
            G2 += [a, a * .5 + b * .5 + [0, 0, .10]]
        s.grid("t", G2 + [np.array(G[-1])], "#d5c39a", "cloth", "body", .012, out=(0, h / 2, z - 9))
        for sg in (1, -1):
            s.tube("t", [(0, h + .3, z), (sg * 1.9, 1.3, z - 1.2)], .016, "#6b5836", "straw", "body", 4)
    s.flag(0, 10.6, -.2, 1.6, 1)
    s.tube("t", [(0, 7.4, 4.6), (0, 10.7, -.2), (0, 8.0, -6.0)], .016, "#6b5836", "straw", "body", 4)
    R = random.Random(3)
    for i in range(8):
        k = R.uniform(.5, .8)
        s.bx((R.uniform(-1.3, 1.3), .72 + k / 2, R.uniform(1.0, 3.6)), (k, k, k), W3, ry=R.uniform(0, 1))
    for i in range(3):
        s.jar(-1.0 + i * .8, -2.4, .30, .70)
    return s


def l_cart():
    s = Life("cart")
    r = .82
    for sg in (1, -1):                                        # ล้อซี่
        x = sg * .98
        for a in np.arange(12) * math.pi / 6:
            d = np.array([0, math.cos(a), math.sin(a)])
            s.beam(np.array([x, r, 0]) + d * .12, np.array([x, r, 0]) + d * (r - .10), .045, .07, W1)
        G = []
        for a in np.linspace(0, 2 * math.pi, 33)[:-1]:
            d = np.array([0, math.cos(a), math.sin(a)])
            G.append([np.array([x + sx * .055, r, 0]) + d * q for sx, q in ((-1, r - .13), (1, r - .13), (1, r - .01), (-1, r - .01), (-1, r - .13))])
        G.append(G[0])
        s.grid("t", G, W2, "wood", "body", 0, out=(x, r, 0) if False else (x * 1.0, r, 0))
        G = [[np.array([x + sx * .060, r, 0]) + np.array([0, math.cos(a), math.sin(a)]) * r for sx in (-1, 1)] for a in np.linspace(0, 2 * math.pi, 33)]
        s.grid("t", G, "#4a4642", "metal", "body", 0, out=(x, r, 0))
        s.lathe("t", [(.10, -.15), (.14, -.10), (.15, 0), (.14, .10), (.10, .15), (.05, .22), (.001, .23)], (x, r, 0), W4, "wood", "body", 12, (sg, 0, 0))
    s.log((-1.05, r, 0), (1.05, r, 0), .065, 1)
    y = 1.12
    s.bx((0, y, -.1), (1.45, .07, 2.7), W3)
    for sg in (1, -1):
        s.beam((sg * .72, y + .05, -1.5), (sg * .72, y + .05, 1.3), .09, .14, W2)
        s.beam((sg * .55, y - .08, -1.4), (sg * .10, 1.16, 3.35), .10, .12, W2)
        for k in range(8):
            z = -1.35 + k * .36
            s.beam((sg * .72, y + .1, z), (sg * .82, y + .52, z), .035, .035, W1)
        s.beam((sg * .82, y + .53, -1.45), (sg * .82, y + .53, 1.25), .06, .08, W2)
        s.slab([(0, .05), (.10, .16), (.26, .13), (.38, .05), (.5, .01)], .05, (sg * .80, y + .55, 1.32), W3, "wood", ry=math.pi / 2)
        s.log((sg * .55, 0, -1.42), (sg * .60, y, -1.35), .035, 1, seg=6)
    s.bx((0, y + .30, -1.45), (1.5, .50, .06), W1)
    rows = [[(.86 * math.sin(a), y + .58 + 1.02 * math.cos(a) + .10 * t, -1.55 + 2.75 * t) for t in np.linspace(0, 1, 8)] for a in np.linspace(-1.45, 1.45, 13)]
    s.grid("t", rows, "#b99a5c", "straw", "body", .04, out=(0, y + .5, 0))
    for t in (0, .33, .66, 1):
        s.tube("t", [(.89 * math.sin(a), y + .58 + 1.05 * math.cos(a) + .10 * t, -1.55 + 2.75 * t) for a in np.linspace(-1.5, 1.5, 11)], .03, BB[1], "wood", "body", 6)
    s.sack(-.35, y + .04, -.9, .26)
    s.sack(.30, y + .04, -1.0, .24)
    s.jar(.35, -.35, .22, y + .04)
    s.jar(-.35, -.20, .18, y + .04, "#a5623c")
    s.goods((.0, y + .04, .45), .6, 1, "fgfg")
    s.bx((0, 1.20, 3.32), (.34, .12, .16), W4)
    s.tube("t", [(-1.15, 1.34, 3.30), (-.62, 1.42, 3.30), (0, 1.32, 3.30), (.62, 1.42, 3.30), (1.15, 1.34, 3.30)], .055, W2, "wood", "body", 8, sub=4)
    for sg in (1, -1):
        for x in (.42, .82):
            s.tube("t", [(sg * x, 1.55, 3.30), (sg * x, 1.12, 3.32)], .022, W3, "wood", "body", 6)
        s.tube("t", [(sg * (.62 + .24 * math.sin(a)), 1.12 - .30 * math.cos(a) + 0, 3.34) for a in np.linspace(-1.5, 1.5, 9)], .020, "#b59a66", "straw", "body", 5)
    return s


def l_tent():
    s = Life("tent")
    L, W, H = 4.2, 3.6, 2.3
    for x in (-L / 2 + .1, L / 2 - .1):
        s.log((x, -.1, 0), (x, H + .22, 0), .055, 1, seg=6)
    s.log((-L / 2 - .1, H + .02, 0), (L / 2 + .1, H + .02, 0), .05, 2, seg=6)
    for sg in (1, -1):
        G = [[(x, H * (1 - t) + .12 * t - .15 * math.sin(t * 3.14) - .08 * math.sin((x / L + .5) * 3.14) * (1 - t) + .03 * math.sin(x * 4 + t * 5), sg * (.03 + (W / 2 + .1) * t)) for x in np.linspace(-L / 2, L / 2, 13)] for t in np.linspace(0, 1, 9)]
        s.grid("t", G, "#cdbf9d", "cloth", "body", .012, out=(0, 0, 0))
        for i in (0, 6, 12):
            p = np.array(G[-1][i])
            q = p + [(i - 6) * .07, -.14, sg * .65]
            s.tube("t", [p, q], .010, "#8a6b3a", "straw", "body", 4)
            s.tube("t", [q + [0, .16, 0], q - [0, .05, 0]], .022, LG[1], "wood", "body", 5)
    s.grid("t", [[(-L / 2 + .02, (H - .05) * (1 - abs(u)) * v + .05, u * W / 2 * (1 - 0 * v)) for u in np.linspace(-1, 1, 9)] for v in (0, .5, 1)], "#bfb08c", "cloth", "body", .01, out=(0, 1, 0))
    for sg in (1, -1):                                        # ม่านหน้าเปิด
        s.grid("t", [[(L / 2 - .02 + .12 * math.sin(v * 9 + u * 7), .05 + (H - .15) * v * (1 - u * .0) * (1 - .97 * (u * .9) * 1) if False else .05 + v * (H * (1 - (.55 + .45 * u))), sg * W / 2 * (.55 + .45 * u)) for u in (0, .33, .66, 1)] for v in (0, .5, 1)], "#bfb08c", "cloth", "body", .01, out=(0, 1, 0))
    s.sack(-.9, .02, -.7, .25)
    s.bx((-1.0, .22, .55), (.75, .44, .55), W3, ry=.3)
    s.grid("t", [[(x, .06 + .02 * math.sin(x * 9), z) for x in np.linspace(-.6, 1.4, 6)] for z in (-.5, 0, .5)], "#8a3a2c", "cloth", "body", .03, out=(0, -4, 0))
    return s


def l_crates():
    s = Life("crates")
    R = random.Random(8)
    for x, y, z, k, a in ((0, 0, 0, .80, .1), (.92, 0, .12, .70, .5), (.38, .80, .06, .58, .8), (.1, 0, .95, .55, 1.2)):
        s.bx((x, y + k / 2, z), (k * .94, k * .94, k * .94), W1, ry=a)
        for sy in (.06, .94):
            for ax in (0, 1):
                for sg in (1, -1):
                    d = np.array([math.cos(a), 0, -math.sin(a)]) if ax else np.array([math.sin(a), 0, math.cos(a)])
                    s.bx(np.array([x, y + k * sy, z]) + d * sg * k * .47, (k * 1.0, .08, .05), W2, ry=a + (0 if not ax else math.pi / 2))
        for cx in (1, -1):
            for cz in (1, -1):
                p = np.array([cx * k * .47, 0, cz * k * .47])
                s.bx((x + p[0] * math.cos(a) + p[2] * math.sin(a), y + k / 2, z - p[0] * math.sin(a) + p[2] * math.cos(a)), (.08, k, .08), W4, ry=a)
    s.barrel(-.85, .25, .30, .78)
    s.barrel(-.78, -.52, .28, .70)
    s.sack(1.0, 0, .95, .27)
    s.sack(.62, 0, 1.35, .24)
    return s


def l_pier():
    s = Life("pier")
    for i in range(20):
        x = -2.9 + i * .305
        s.bx((x, .62, 0), (.285, .06, 2.5 + .08 * math.sin(i * 2.3)), srgb(W3) * (1 + .15 * math.sin(i * 5)))
    for x in (-2.6, -.8, 1.0, 2.8):
        for z in (-1.1, 1.1):
            s.log((x, -2.2, z), (x, 1.35 if x > 0 else .9, z), .10, int(x * 3) % 4)
        s.log((x, .50, -1.35), (x, .50, 1.35), .07, 1, seg=6)
    for z in (-1.1, 1.1):
        s.tube("t", [(1.0, 1.2, z), (1.9, 1.05, z), (2.8, 1.2, z)], .025, "#b59a66", "straw", "body", 5)
    s.jar(2.2, .7, .26, .65)
    s.goods((-1.6, .65, -.7), .7, 2, "sfgs")
    return s


# ---------- ลำต้นไม้: คืนจุดพุ่มใบให้เกมปลูกใบเอง ----------
def _tree(name, seed, H, R0, spread, levels, bark="#6b5642", roots=6, lean=.1, first=.42, cl=1.0, big=0):
    s = Life(name)
    R = random.Random(seed)
    s.pts, s.br = [], []
    V3 = lambda a: np.asarray(a, float)

    def limb(p, d, L, r, lv):
        P, q, e = [p], p, d / np.linalg.norm(d)
        n = 5 if lv < 2 else 3
        for i in range(n):
            e = e + V3([R.uniform(-.22, .22), R.uniform(-.04, .20) if lv else 0, R.uniform(-.22, .22)]) * (.55 if lv else lean)
            e /= np.linalg.norm(e)
            q = q + e * L / n
            P.append(q)
        r1 = r * (.55 if lv else .62)
        s.br += [np.array(v) for v in P[1:]] if lv else []
        rr = list(np.linspace(r, r1, n + 1))
        s.tube("t", P + [q + e * r1 * .9], rr + [r1 * .35], bark, "wood", "body", (10, 6, 4, 4)[min(lv, 3)] + big * 2, sub=1 + big)
        if lv >= levels:
            s.pts.append([*[round(float(v), 2) for v in P[-1]], round(cl * R.uniform(.85, 1.2), 2)])
            return
        k = R.choice((3, 4)) if lv else R.choice((4, 5))
        a0 = R.uniform(0, 6)
        for j in range(k):
            a = a0 + j * 6.283 / k + R.uniform(-.3, .3)
            up = R.uniform(.35, .75) if lv else R.uniform(.45, .85)
            t = P[-1] if j < 2 or lv else P[-1 - R.choice((0, 1))]
            limb(t, V3([math.cos(a) * spread, up, math.sin(a) * spread]) + e * .4, L * R.uniform(.52, .70) if lv else (H - H * first) * R.uniform(.42, .56), r1 * R.uniform(.55, .72), lv + 1)
        if lv == 0:
            s.pts.append([round(float(P[-1][0]), 2), round(float(P[-1][1] + (H - H * first) * .55), 2), round(float(P[-1][2]), 2), round(cl * 1.2, 2)])
    for j in range(roots):                                    # พูพอน
        a = j * 6.283 / roots + R.uniform(-.25, .25)
        d = V3([math.cos(a), 0, math.sin(a)])
        s.tube("t", [V3([0, R0 * 3.2, 0]) + d * R0 * .55, V3([0, R0 * 1.4, 0]) + d * R0 * .95, V3([0, R0 * .4, 0]) + d * R0 * 1.7, V3([0, -.15, 0]) + d * R0 * 3.0], [R0 * .28, R0 * .42, R0 * .32, R0 * .08], bark, "wood", "body", 5 + big * 2, sub=1 + big * 2)
    limb(V3([0, -.3, 0]), V3([0, 1, 0]), H * first + .3, R0, 0)
    return s


def l_tree1():
    return _tree("tree1", 3, 8.2, .34, .95, 2, cl=1.25)


def l_tree2():
    return _tree("tree2", 11, 10.0, .30, .62, 2, "#77624c", 5, .07, .50, 1.15)


def l_banyan():
    s = _tree("banyan", 5, 11.5, .85, 1.35, 2, "#6e5c49", 11, .12, .34, 1.7, 1)
    R = random.Random(9)
    for i in range(26):                                       # รากอากาศ
        p = R.choice([b for b in s.br if math.hypot(b[0], b[2]) > 1.6])
        q, y = np.array([p[0], 0, p[2]]), p[1]
        e = 0 if i % 3 else R.uniform(1.4, 3)
        s.tube("t", [q + [0, y, 0], q + [R.uniform(-.2, .2), y * .6, R.uniform(-.2, .2)], q + [R.uniform(-.25, .25), y * .25 + e * .5, R.uniform(-.25, .25)], q + [R.uniform(-.3, .3), e - .1, R.uniform(-.3, .3)]], [.018, .028, .035, .05 if e == 0 else .006], "#7d6a53", "wood", "body", 5, sub=2)
    for i in range(9):
        a = i * .7
        s.tube("t", [(.6 * math.cos(a), 4.3, .6 * math.sin(a)), (.92 * math.cos(a + .2), 2.6, .92 * math.sin(a + .2)), (1.0 * math.cos(a - .1), 1.2, 1.0 * math.sin(a - .1)), (1.35 * math.cos(a), -.1, 1.35 * math.sin(a))], [.03, .12, .15, .20], "#6e5c49", "wood", "body", 7, sub=3)
    for k, c in ((1.55, "#c9302a"), (1.72, "#e0a93a"), (1.88, "#3f7f5a")):  # ผ้าแพรพันต้นไม้ศักดิ์สิทธิ์
        s.grid("t", [[((1.24 + .03 * math.sin(a * 9)) * math.cos(a), k + dy + .03 * math.sin(a * 5), (1.24 + .03 * math.sin(a * 9)) * math.sin(a)) for a in np.linspace(0, 6.283, 33)] for dy in (0, .14)], c, "cloth", "body", .015, out=(0, k, 0))
    return s


def l_coco():
    s = Life("coco")
    P = crom([(0, -.3, 0), (.28, 2.2, 0), (.72, 4.8, 0), (.92, 7.3, 0)], 9)
    r = np.linspace(.19, .115, len(P)) * np.where(np.arange(len(P)) % 2, 1.09, .97)
    r[0] = .30
    s.tube("t", P, r, "#8d7a62", "bark", "body", 10)
    for i in range(7):
        a = i * .9
        s.lathe("t", [(.0005, -.13), (.085, -.09), (.115, 0), (.09, .09), (.03, .14)], (.92 + .22 * math.cos(a), 7.08 + .06 * (i % 2), .22 * math.sin(a)), ("#6f8a34", "#8a7a3a")[i % 2], "fur", "body", 8)
    s.lathe("t", [(.12, -.25), (.17, 0), (.14, .28), (.04, .5)], (.92, 7.35, 0), "#8a7a4a", "straw", "body", 9)
    return s


def build_ox():
    B = Beast("ox", 0, 200, 100, [("body", None, (5, 112), [(-36, 112), (44, 108)], 30), ("neck", "body", (-54, 94), [(-58, 93), (-76, 83)], 18), ("head", "neck", (-80, 80), [(-86, 80), (-108, 100)], 11), ("tail", "body", (70, 92), [(71, 94), (75, 140)], 4)] + _legs([(-37, 74, 13, 13), (-37, 39, 12, 7), (-36, 12, 12, 6), (-39, 3)], [(46, 90, 12, 18), (41, 64, 14, 11), (56, 45, 12, 7), (53, 12, 12, 6), (50, 3)], None))
    s = _S((34, 148, -120, 88), .95)
    c = s.c
    c([(-38, 90, 0, 32, 20), (4, 87, 0, 31, 26), (44, 94, 0, 27, 21)], 14)
    c([(-30, 116, 0, 9, 7), (4, 114, 0, 7, 7), (44, 119, 0, 6, 9), (62, 112, 0, 7, 8)], 12)
    c([(-41, 124, 0, 12, 8.5), (-36, 132, 0, 8, 6)], 12)
    c([(-40, 96, 11, 24, 10), (-46, 82, 12, 17, 9)], 7)
    c([(52, 104, 12, 15, 9), (50, 88, 12, 21, 10)], 8)
    c([(-58, 106, 0, 20, 11), (-76, 117, 0, 15, 9.5)], 12)
    c([(-56, 82, 0, 15, 3.5), (-68, 92, 0, 13, 3), (-82, 104, 0, 7, 3)], 8)
    c([(-86, 121, 0, 11.5, 9.5), (-97, 111, 0, 9, 7), (-107, 101, 0, 7, 6.6)], 6)
    c([(-111, 98, 0, 5.6, 7.2)], 4)
    c([(-84, 129, 0, 5, 8)], 5)
    c([(-90, 122.5, 8, 4.4, 3)], 4)
    c([(-92, 121, 9.8, 2.2, 2)], 1.2, True)
    c([(-114.5, 99.5, 3.6, 1.8, 1.4)], 1, True)
    c([(-104, 95, 6, .6, 7)], .6, True)
    c([(-83, 122, 9, 4, 3.4), (-80, 117, 18, 4.8, 2), (-78, 113, 25, 1.4, 1)], 3)
    c([(-37, 78, 13, 15, 8), (-37, 58, 12.6, 9.5, 6.5), (-37, 40, 12, 6.6, 5.6), (-36, 24, 12, 4.4, 4.2), (-36, 12, 12, 5.4, 5)], 5)
    c([(-38, 7, 12, 5.2, 5), (-40, 2.5, 12, 6.4, 6)], 2)
    c([(43, 70, 14, 15, 8), (48, 55, 13, 9, 6), (56, 45, 12, 6.8, 5.4), (54, 27, 12, 4.8, 4.4), (53, 12, 12, 5.6, 5)], 5)
    c([(51, 7, 12, 5.2, 5), (49, 2.5, 12, 6.4, 6)], 2)
    s.ground(200)
    g = lambda px, h, x=0: B.g(px, 200 - h, x)

    def paint(V, N):
        h, px, x = V[:, 1] * 100, -V[:, 2] * 100, np.abs(V[:, 0]) * 100
        co = np.tile(srgb("#d8cdb8"), (len(V), 1)) * (1 + .06 * noise3(V, 8, 1))[:, None]
        co = MX(co, srgb("#a89a86"), ST(112, 132, h) * (px > -62) * .55)
        co = MX(co, srgb("#8f8270"), ST(40, 10, h) * .5)
        co = MX(co, srgb("#5a4d42"), ST(-104, -111, px) * .85)
        co = MX(co, srgb("#c99a8a"), ST(-112, -115, px) * .6)
        co = MX(co, srgb("#2e2620"), ST(6.5, 5, h))
        return MX(co, srgb("#1c140f"), ST(4, 2.4, np.hypot(px + 92, h - 121)) * (x > 6))
    B.skin(s, paint, "fur", (6500, 2400))
    for sd in (1, -1):
        B.lathe("body", [(.0004, .023), (.010, .021), (.018, .013), (.021, 0)], g(-91.6, 121, 8.0 * sd), "#140a05", "eye", "head", 12, (sd, .05, .35))
        B.tube("body", [g(-84, 131, 6 * sd), g(-83, 138, 12 * sd), g(-82, 148, 14.5 * sd), g(-85, 158, 11 * sd), g(-88, 163, 8 * sd)], [.030, .028, .022, .012, .002], "#4a4038", "eye", "head", 10, sub=4)
        q, n = B.near(g(-86, 112, 14 * sd))
        B.tuft("body", q + n * .015, .16, "#b3261d", "head", 7, .16)
    B.tube("body", [g(69, 110), g(74, 96), g(75, 78), g(74, 60)], [.035, .022, .016, .012], "#d8cdb8", "fur", "tail", 8, sub=4)
    B.tuft("body", g(74, 62), .24, "#2a211a", "tail", 9, .15)
    B.strap("body", [g(-68, 134, 0), g(-66, 118, 14), g(-64, 96, 13), g(-66, 82, 0), g(-64, 96, -13), g(-66, 118, -14), g(-68, 134, 0)], .035, "#9c7f4c", "straw", off=.006, n=42, thick=.018, bind="neck")
    B.bell("body", g(-68, 80, 0) + [0, 0, .04], .14, "neck")
    B.strap("body", [g(-98, 118, 0), g(-99, 111, 8), g(-101, 100, 8), g(-102, 93, 0), g(-101, 100, -8), g(-99, 111, -8), g(-98, 118, 0)], .016, "#8a2a20", "cloth", off=.003, n=36, thick=.006, bind="head")
    return B.finish(20)


def _bark(f):
    s = f()
    for q in s.parts:                                         # ลายเปลือกไม้วิ่งตามแนวลำต้น
        if q["kind"] == "wood":
            q["kind"] = "bark"
            U = np.asarray(q["U"], float)
            q["U"] = np.stack([U[:, 1] * .5, U[:, 0] * 1.5], 1)
            q["C"] = np.asarray(q["C"], float) * [.80, .95, 1.12]
    return s


# ---------- ของในมือชาวบ้าน (จุดจับอยู่ที่ 0,0,0) ----------
def p_sickle():
    s = Life("p_sickle")
    s.tube("t", [(0, -.07, 0), (0, 0, 0), (0, .10, 0)], [.016, .014, .013], "#6a4428", "wood", "body", 8)
    s.tube("t", [(0, .06, 0), (0, .12, .015), (0, .175, .045)], [.008, .007, .006], "#c4c9cc", "steel", "body", 6)
    P = [(0, .10 + .02, 0)] + [(0, .24 + .13 * math.sin(a) , .02 + .13 - .13 * math.cos(a)) for a in np.linspace(-.6, 2.7, 13)]
    P = [np.array(p) for p in P]
    G = []
    for i, p in enumerate(P):
        w = .020 * (1 - (i / 13) ** 2) + .001
        d = (np.array([0, .24, .15]) - p); d /= np.linalg.norm(d)
        G.append([p + [.0025, 0, 0], p + d * w, p - [.0025, 0, 0], p - d * .003, p + [.0025, 0, 0]])
    s.grid("t", G, "#c4c9cc", "steel", "body", 0, out=(0, 0, 0))
    return s


def p_staff():
    s = Life("p_staff")
    s.step = .26
    s.bam((0, -.86, 0), (.01, .72, 0), .014, 0, 7)
    return s


def p_scoop():
    s = Life("p_scoop")
    s.tube("t", [(0, -.35, 0), (0, .45, 0)], .012, BB[1], "wood", "body", 7)
    C = [np.array([.13 * math.cos(a), .60 + .17 * math.sin(a), 0]) for a in np.linspace(-math.pi / 2, 1.5 * math.pi, 21)]
    s.tube("t", C, .009, "#8a6234", "wood", "body", 6)
    for k in range(-3, 4):                                    # ตาข่ายหย่อน
        x = k * .035
        h = .17 * math.sqrt(1 - (x / .13) ** 2)
        s.tube("t", [(x, .60 - h + 2 * h * t, -.16 * math.sin(t * math.pi) * (1 - abs(k) * .12)) for t in np.linspace(0, 1, 7)], .0022, "#d8ccb0", "cloth", "body", 3)
        y = k * .045
        h = .13 * math.sqrt(1 - (y / .17) ** 2)
        s.tube("t", [(-h + 2 * h * t, .60 + y, -.16 * math.sin(t * math.pi) * (1 - abs(k) * .12)) for t in np.linspace(0, 1, 7)], .0022, "#d8ccb0", "cloth", "body", 3)
    return s


def p_rod():
    s = Life("p_rod")
    P = [(0, -.35, 0), (0, .5, 0), (0, 1.5, -.02), (0, 2.3, -.12), (0, 2.75, -.24)]
    s.tube("t", P, [.014, .012, .009, .006, .003], BB[0], "wood", "body", 6, sub=2)
    return s


def _basket(s, c, r, h, handle=0, veg=None, seed=1):
    x, y, z = c
    s.lathe("t", [(.001, 0), (r * .72, 0), (r * .92, h * .35), (r, h * .8), (r * 1.03, h), (r * .95, h), (r * .90, h * .75), (r * .6, h * .3), (.001, h * .25)], c, "#b98d4a", "straw", "body", 14)
    s.lathe("t", [(r * 1.0, h * .93), (r * 1.08, h * .96), (r * 1.08, h * 1.03), (r * .96, h * 1.05)], c, "#8f6830", "straw", "body", 14)
    if handle:
        s.tube("t", [(x + r * math.cos(a), y + h + (handle) * math.sin(a), z) for a in np.linspace(0, math.pi, 11)], .009, "#8f6830", "straw", "body", 6)
    R = random.Random(seed)
    if veg:
        for i in range(11):
            a, q = i * 2.4, r * .75 * math.sqrt((i % 8 + .5) / 8)
            e = r * R.uniform(.26, .36)
            s.lathe("t", [(.0005, -e), (e * .8, -e * .55), (e, 0), (e * .75, e * .6), (.0005, e)], (x + math.cos(a) * q, y + h * .92 + (e * .8 if i > 7 else 0), z + math.sin(a) * q), srgb(veg[i % len(veg)]) * R.uniform(.85, 1.15), "fur", "body", 7)


def p_basket():
    s = Life("p_basket")
    _basket(s, (0, -.36, 0), .125, .17, .185, ("#7f9e34", "#c9a03a", "#8a5a34"))
    return s


def p_herb():
    s = Life("p_herb")
    _basket(s, (0, -.36, 0), .135, .16, .195, ("#b08a5a", "#8a6a44", "#c7b07a"), 4)
    R = random.Random(2)
    for i in range(14):
        a = i * 2.4
        b = np.array([math.cos(a) * .07, -.20, math.sin(a) * .07])
        t = b + [math.cos(a) * .10, R.uniform(.06, .15), math.sin(a) * .10]
        d = np.array([-math.sin(a), 0, math.cos(a)]) * .022
        s.grid("t", [[b - d * .3, b + d * .3], [(b + t) / 2 - d, (b + t) / 2 + d], [t - d * .1, t + d * .1]], ("#4f7a2e", "#6d9440")[i % 2], "fur", "body", .002, out=(0, -1, 0))
    return s


def p_tray():
    s = Life("p_tray")                                        # กระจาดเหน็บเอว
    _basket(s, (0, 0, 0), .20, .12, 0, ("#6f9a3a", "#c8872c", "#a8b84a"), 3)
    return s


def p_creel():
    s = Life("p_creel")
    s.lathe("t", [(.001, -.25), (.075, -.25), (.105, -.20), (.112, -.12), (.085, -.04), (.050, 0), (.062, .035), (.050, .035), (.036, 0), (.001, -.02)], (0, 0, 0), "#b48a4a", "straw", "body", 14)
    for y, r in ((-.24, .088), (-.12, .116), (0, .056)):
        s.lathe("t", [(r - .01, -.008), (r, -.004), (r, .006), (r - .01, .010)], (0, y, 0), "#7d5a2a", "straw", "body", 14)
    return s


def p_mallet():
    s = Life("p_mallet")
    s.tube("t", [(0, -.10, 0), (0, .22, 0)], .012, "#7a5232", "wood", "body", 7)
    s.lathe("t", [(.001, -.07), (.036, -.068), (.040, -.05), (.040, .05), (.036, .068), (.001, .07)], (0, .24, 0), "#5a3c24", "wood", "body", 12, (0, 0, 1))
    return s


def p_hab():
    s = Life("p_hab")                                         # หาบ: คานอยู่บนบ่า
    s.tube("t", [(0, -.045, -.82), (0, -.005, -.4), (0, .010, 0), (0, -.005, .4), (0, -.045, .82)], [.010, .017, .020, .017, .010], BB[0], "wood", "body", 7, .7, sub=2)
    for k, z in enumerate((-.78, .78)):
        for a in (0, 2.1, 4.2):
            s.tube("t", [(0, -.045, z), (.17 * math.cos(a), -.68, z + .17 * math.sin(a))], .004, "#a5894f", "straw", "body", 4)
        _basket(s, (0, -.80, z), .18, .15, 0, (("#d98a1e", "#e3b02a"), ("#5e8a30", "#8aa83c"))[k], 5 + k)
    return s


def p_sheaf():
    s = Life("p_sheaf")                                       # ฟ่อนข้าว
    R = random.Random(4)
    for i in range(46):
        a, q = i * 2.4, math.sqrt((i + .5) / 46)
        b = np.array([math.cos(a) * q * .15, 0, math.sin(a) * q * .15])
        m = b * .55 + [0, .34, 0]
        t = np.array([math.cos(a) * q * .30, .74 + R.uniform(-.05, .08) - q * .10, math.sin(a) * q * .30])
        s.tube("t", [b, m, t], [.010, .008, .007], srgb("#cfae52") * R.uniform(.8, 1.15), "straw", "body", 4)
        if i % 2:
            d = np.array([math.cos(a), -.55, math.sin(a)]) * .10
            s.tube("t", [t, t + d * .5 + [0, .03, 0], t + d], [.008, .014, .004], "#e0b23c", "straw", "body", 5)
    s.lathe("t", [(.10, -.02), (.112, 0), (.10, .02)], (0, .34, 0), "#8a6a34", "straw", "body", 12)
    return s


def l_hay():
    s = Life("hay")                                           # กองฟางรอบเสา
    s.log((0, 0, 0), (0, 3.0, 0), .07, 1, seg=7)
    G = []
    for y, r in ((-.1, 1.35), (.3, 1.50), (.8, 1.48), (1.3, 1.25), (1.8, .92), (2.2, .55), (2.55, .16)):
        G.append([(r * (1 + .05 * math.sin(a * 7 + y * 5) + .03 * math.sin(a * 13)) * math.cos(a), y + .04 * math.sin(a * 5 + y), r * (1 + .05 * math.sin(a * 7 + y * 5)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)])
    s.grid("t", G, "#c9a552", "straw", "body", 0, out=(0, 1, 0))
    R = random.Random(6)
    for i in range(70):
        a, y = R.uniform(0, 6.28), R.uniform(.1, 2.1)
        r = np.interp(y, [.0, .8, 1.3, 2.2], [1.42, 1.48, 1.25, .55])
        b = np.array([r * math.cos(a), y, r * math.sin(a)])
        s.tube("t", [b, b + [.16 * math.cos(a), -.16, .16 * math.sin(a)]], [.012, .004], srgb("#d6b566") * R.uniform(.8, 1.1), "straw", "body", 3)
    return s


def p_fish():
    s = Life("p_fish")
    s.tube("t", [(0, 0, 0), (0, .06, 0), (0, .16, 0), (0, .27, 0), (0, .33, 0), (0, .40, 0)], [.008, .035, .050, .028, .010, .045], "#8fa09a", "scale", "body", 9, .42)
    return s


LIFE = [p_sheaf, l_hay, p_fish, p_sickle, p_staff, p_scoop, p_rod, p_basket, p_herb, p_tray, p_creel, p_mallet, p_hab, l_hut, lambda: _stall("stall0", 0), lambda: _stall("stall1", 1), lambda: _stall("stall2", 2), lambda: l_boat(True), lambda: l_boat(False), l_warboat, l_junk, l_cart, l_tent, l_crates, l_pier, *[(lambda f=f: _bark(f)) for f in (l_tree1, l_tree2, l_banyan)], l_coco]
