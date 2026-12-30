# build_nature.py : ของที่เคยวาดด้วยโค้ดในเกม ปั้นใหม่ใน Blender: หิน กล้วย ประตูวาป สะพาน คบไฟ กองไฟ ธง ขวาก แท่นตีเหล็ก รั้ว สมุนไพร ซากอิฐ ลูกศร


def _rock(name, seed, sx, sy, sz, moss=.5):
    s = Life(name)
    R = np.random.default_rng(seed)
    pl = [(v / np.linalg.norm(v), R.uniform(.62, .92)) for v in R.normal(size=(9, 3))]       # สกัดด้วยระนาบให้เป็นเหลี่ยมหินจริง
    ph = R.uniform(0, 6, 6)
    G, C = [], []
    for b in np.linspace(-.5, math.pi / 2, 11):
        row = []
        for a in np.linspace(0, 2 * math.pi, 21):
            d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            r = min([1.0] + [k / max(1e-3, d @ n) for n, k in pl if d @ n > 0])
            r *= 1 + .05 * math.sin(d[0] * 9 + ph[0]) * math.cos(d[2] * 8 + ph[1]) + .03 * math.sin(d[1] * 17 + ph[2] + d[0] * 11)
            row.append(d * r * [sx, sy, sz])
        G.append(row)
    s.grid("t", G, "#8f8a80", "stone", "body", 0, out=(0, 0, 0))
    q = s.parts[-1]
    V = np.asarray(q["V"], float)
    C = np.tile(srgb("#8f8a80"), (len(V), 1))
    h = np.clip((V[:, 1] / sy - .45) / .35, 0, 1) * np.clip(.5 + np.sin(V[:, 0] * 7 + ph[3]) * np.cos(V[:, 2] * 6 + ph[4]), 0, 1) * moss
    C = C * (1 - h[:, None]) + srgb("#66743c") * h[:, None]
    C *= (.62 + .38 * np.clip(V[:, 1] / sy * 2 + .4, 0, 1))[:, None]
    q["C"] = C
    return s


def n_banana():
    s = Life("banana")
    R = random.Random(2)
    s.tube("t", [(0, -.15, 0), (.01, .5, 0), (0, 1.1, .01), (.02, 1.5, 0)], [.13, .11, .085, .05], "#a3a25c", "bark", "body", 9)
    for k in range(3):
        a = k * 2.2
        s.tube("t", [(.12 * math.cos(a), .3 + k * .2, .12 * math.sin(a)), (.19 * math.cos(a), .12 + k * .15, .19 * math.sin(a)), (.24 * math.cos(a), -.05, .24 * math.sin(a))], [.03, .02, .006], "#8a6f42", "bark", "body", 4)
    for i in range(9):
        a, up = i * 2.4 + .3, 1.15 - i * .11
        L, w = 1.55 - i * .05, .23
        d, q = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        P = [np.array([.01, 1.32 - i * .03, 0]) + d * L * (t * .92) + [0, L * (math.sin(t * 1.75) * .62 * up - t * t * (.62 + (i % 3) * .14)), 0] for t in np.linspace(0, 1, 9)]
        s.tube("t", P[:8], [.026 - .0028 * j for j in range(8)], "#b8bd62", "cloth", "body", 4)
        for sg in (1, -1):
            G = []
            for j, p in enumerate(P):
                t = j / 8
                ww = 0 if t < .10 else w * math.sin(math.pi * min(1, (t - .10) / .9 * .90 + .08)) ** .55
                rip = .75 if (j * 7 + i * 3 + (sg > 0)) % 5 == 0 else 1
                G.append([p, p + q * sg * ww * .55 + [0, .05 * ww / w, 0], p + q * sg * ww * rip + [0, -.02 - .05 * (1 - rip) * 4, 0]])
            s.grid("t", G, ("#7fa03e", "#8fb046", "#728f38")[i % 3], "cloth", "body", 0, out=(0, -9, 0))
    return s


def n_wgate(ruin=False):
    s = Life("wgater" if ruin else "wgate")
    s.old = .55 if ruin else .14
    c, k = ("#a86a52", "brick") if ruin else (WH, "stone")
    c2 = "#b9ab94" if ruin else WH2
    s.lathe("t", [(4.3, -.3), (4.3, .02), (4.12, .05), (4.12, .12), (3.72, .14), (3.72, .22), (.001, .22)], (0, 0, 0), "#a39a88", "stone", "body", 44)
    for a in np.arange(16) * math.pi / 8:                     # กลีบบัวรอบฐาน
        s.slab([(0, .22), (.10, .26), (.22, .16), (.36, .02)], .10, (4.02 * math.cos(a), .10, 4.02 * math.sin(a)), c2, "stone", ry=math.pi / 2 - a, rx=-1.15)
    for sg in (1, -1):
        s.redent([(.86, .2), (.86, .55), (.74, .66), (.74, .90), (.62, 1.0), (.56, 3.75), (.70, 3.95), (.70, 4.15), (.82, 4.28), (.82, 4.45)], c, k, 3, .13, (sg * 2.55, 0, 0))
        for zz in (1, -1):
            s.slab([(0, .30), (.35, .26), (.65, .12), (1.0, .01)], .10, (sg * 2.55, 1.05, zz * .60), GD if not ruin else c2, "metal" if not ruin else "stone")
            s.slab([(0, .28), (.3, .22), (.55, .02)], .10, (sg * 2.55, 3.72, zz * .60), GD if not ruin else c2, "metal" if not ruin else "stone", rx=math.pi)
        if ruin and sg > 0:
            s.lathe("t", [(.50, 0), (.50, .22), (.36, .40), (.001, .44)], (sg * 2.55, 4.45, 0), c, k, "body", 14)
        else:                                                 # ยอดบัวกลุ่ม
            s.lathe("t", [(.55, 0), (.60, .12), (.42, .34), (.46, .44), (.32, .62), (.35, .72), (.22, .92), (.24, 1.0), (.12, 1.3), (.13, 1.36), (.05, 1.8), (.001, 2.3)], (sg * 2.55, 4.45, 0), GD if not ruin else c2, "metal" if not ruin else "stone", "body", 16)
    for y, h, d, e in ((4.35, .34, .95, 0), (4.62, .16, 1.2, .3), (4.77, .12, 1.0, .1)):
        s.bx((0, y, 0), (5.0 + e, h, d), c if y < 4.5 else c2, k if y < 4.5 else "stone")
    f = lambda u: 4.8 + 3.0 * (1 - abs(u)) ** 1.35
    for zz in (1, -1):                                        # หน้าบันและช่อฟ้า
        z = zz * .42
        G = [[(2.75 * u, 4.8 + (f(u) - 4.8) * v, z) for u in np.linspace(-1, 1, 19)] for v in np.linspace(0, 1, 5)]
        s.grid("t", G, "#7c1f1a" if not ruin else "#8d5a45", "cloth" if not ruin else "brick", "body", .05, out=(0, 5, 0))
        P = [(2.9 * u, f(u) + .08, z + zz * .05) for u in np.linspace(-1, 1, 25)]
        s.tube("t", P, .12, GD if not ruin else c2, "metal" if not ruin else "stone", "body", 7)
        for i in range(1, 24):
            if i == 12 or (ruin and i % 3 == 0):
                continue
            p = np.array(P[i])
            q = 1 if p[0] > 0 else -1
            s.tube("t", [p, p + [q * .10, .16, 0], p + [q * .02, .38, 0]], [.075, .055, .004], GD if not ruin else c2, "metal" if not ruin else "stone", "body", 5, .6)
        if not ruin:
            for sg in (1, -1):                                # ลายก้านขด
                for r, cx, cy in ((.42, .62, 5.45), (.30, 1.35, 5.18), (.26, .40, 6.30)):
                    s.tube("t", [(sg * cx + r * (1 - t * .85) * math.cos(t * 9 + 1), cy + r * (1 - t * .85) * math.sin(t * 9 + 1), z + zz * .07) for t in np.linspace(0, 1, 18)], [.045 * (1 - .7 * t) for t in np.linspace(0, 1, 18)], GD, "metal", "body", 5)
            s.lathe("t", [(.26, 0), (.20, .06), (.001, .12)], (0, 5.9, z + zz * .04), GD, "metal", "body", 14, (0, 0, zz))
    for sg in (1, -1):
        s.tube("t", [(sg * 2.9, 4.9, 0), (sg * 3.25, 4.95, 0), (sg * 3.45, 5.3, 0), (sg * 3.35, 5.75, 0)], [.16, .13, .08, .01], GD if not ruin else c2, "metal" if not ruin else "stone", "body", 7, sub=3)
    s.lathe("t", [(.34, 0), (.40, .16), (.20, .42), (.24, .52), (.12, .80), (.13, .88), (.05, 1.35), (.001, 2.1)], (0, 7.7, 0), GD if not ruin else c2, "metal" if not ruin else "stone", "body", 14)
    if ruin:
        R = random.Random(3)
        for i in range(9):
            a = R.uniform(0, 6.28)
            s.bx((3.3 * math.cos(a), .30, 3.3 * math.sin(a) if abs(math.sin(a)) > .5 else 2.6), (.34, .16, .20), "#a86a52", "brick", ry=R.uniform(0, 3), rx=R.uniform(-.3, .3))
        for i in range(7):
            x = -2.9 + i * .06
            s.tube("t", [(x, 4.9, .55), (x - .1 * math.sin(i), 3.6, .66), (x + .12 * math.cos(i * 2), 2.2, .68), (x + .1, 1.0 + .2 * i, .72)], [.03, .035, .028, .008], "#55603a", "bark", "body", 5, sub=2)
    return s


def n_bridge(name, L, W):
    """สะพานไม้โค้ง ตรงกับพื้นเดินในเกม"""
    s = Life(name)
    f = lambda x: .35 + .85 * math.cos(x / L * math.pi)
    n = int(L / .30)
    for i in range(n):
        x = -L / 2 + (i + .5) * L / n
        sl = math.atan2(f(x + .1) - f(x - .1), .2)
        s.bx((x, f(x) - .05 + .008 * math.sin(i * 7.1), .03 * math.sin(i * 3.3)), (L / n * .93, .085, W + .12 * math.sin(i * 2.7)), srgb(W3) * (1 + .16 * math.sin(i * 5.7)), rz=sl)
    xs = np.linspace(-L / 2, L / 2, 25)
    for z in (-W / 2 + .35, 0, W / 2 - .35):
        for a, b in zip(xs[:-1], xs[1:]):
            s.beam((a, f(a) - .24, z), (b, f(b) - .24, z), .20, .26, W2)
    m = max(5, round(L / 2.6) | 1)
    px = np.linspace(-L / 2 + .15, L / 2 - .15, m)
    for i, x in enumerate(px):
        for sg in (1, -1):
            z = sg * (W / 2 - .02)
            s.log((x, -2.4, z + sg * .10), (x, f(x) + 1.0, z), .115, i)
            s.lathe("t", [(.12, 0), (.17, .05), (.17, .12), (.09, .18), (.13, .26), (.10, .36), (.02, .50), (.001, .52)], (x, f(x) + 1.0, z), W4, "wood", "body", 10)
            if i < m - 1:
                x2 = px[i + 1]
                t = np.linspace(0, 1, 7)
                for y, r in ((.88, .055), (.48, .036)):
                    s.tube("t", [(x + (x2 - x) * q, f(x + (x2 - x) * q) + y, z) for q in t], r, W2 if y > .5 else W1, "wood", "body", 7)
                for q in np.linspace(.14, .86, 6):
                    xx = x + (x2 - x) * q
                    s.bx((xx, f(xx) + .46, z), (.045, .84, .045), W1)
        s.log((x, f(x) - .42, -W / 2 - .3), (x, f(x) - .42, W / 2 + .3), .09, 2, seg=7)
        if 0 < i < m - 1:
            s.log((x, -1.5, -W / 2), (x, f(x) - .5, W / 2), .06, 1, seg=6)
            s.log((x, -1.5, W / 2), (x, f(x) - .5, -W / 2), .06, 3, seg=6)
    return s


def n_torch():
    s = Life("torch")
    s.log((0, -.2, 0), (0, 1.86, 0), .048, 1, seg=7)
    for a in np.arange(6) * math.pi / 3:                      # ตะกร้าเหล็ก
        s.tube("t", [(.045 * math.cos(a), 1.74, .045 * math.sin(a)), (.15 * math.cos(a), 1.90, .15 * math.sin(a)), (.17 * math.cos(a), 2.10, .17 * math.sin(a)), (.20 * math.cos(a), 2.20, .20 * math.sin(a))], [.014, .013, .012, .004], "#3c3834", "metal", "body", 4)
    for y, r in ((1.92, .155), (2.08, .172)):
        s.tube("t", [(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, 6.283, 15)], .012, "#3c3834", "metal", "body", 4)
    s.lathe("t", [(.05, 1.72), (.075, 1.74), (.075, 1.80), (.05, 1.82)], (0, 0, 0), "#4a443e", "metal", "body", 9)
    for i in range(5):
        a = i * 1.26
        s.tube("t", [(.09 * math.cos(a), 1.92, .09 * math.sin(a)), (-.05 * math.cos(a), 2.12, -.05 * math.sin(a))], .032, "#241711", "wood", "body", 5)
    for i in range(3):
        a = i * 2.1
        s.log((.02 * math.cos(a), .55, .02 * math.sin(a)), (.30 * math.cos(a), -.08, .30 * math.sin(a)), .028, i, seg=5)
    return s


def n_fire():
    s = Life("campfire")
    R = random.Random(5)
    for i in range(8):
        a = i * .785 + .2
        s.tube("t", [(.62 * math.cos(a), .06, .62 * math.sin(a)), (.30 * math.cos(a), .20, .30 * math.sin(a)), (.03 * math.cos(a), .46, .03 * math.sin(a))], [.062, .060, .05], (srgb("#5b3c26"), srgb("#1a110c"))[i % 2] * 1, "bark", "body", 7)
    s.lathe("t", [(.58, 0), (.44, .06), (.20, .10), (.001, .11)], (0, 0, 0), "#2a2320", "stone", "body", 14)
    for i in range(11):
        a, r = i * 2 * math.pi / 11, R.uniform(.13, .19)
        s.lathe("t", [(r * .8, -.06), (r, r * .3), (r * .75, r * .85), (r * .3, r * 1.1), (.001, r * 1.12)], (.76 * math.cos(a), 0, .76 * math.sin(a)), srgb("#837c70") * R.uniform(.75, 1.1), "stone", "body", 7, sx=R.uniform(.8, 1.2))
    for x in (-.95, .95):                                     # ขาแขวนหม้อ
        s.log((x, -.1, -.10), (x * .96, 1.18, .03), .03, 1, seg=5)
        s.log((x, -.1, .16), (x * .97, 1.18, .0), .03, 2, seg=5)
    s.log((-1.08, 1.16, .02), (1.08, 1.16, .02), .028, 0, seg=6)
    s.lathe("t", [(.001, -.24), (.12, -.23), (.19, -.14), (.20, -.03), (.16, .05), (.19, .08), (.17, .09), (.14, .04), (.001, .02)], (0, .86, .02), "#2c2a28", "metal", "body", 14)
    s.tube("t", [(-.17, .92, .02), (0, 1.14, .02), (.17, .92, .02)], .008, "#2c2a28", "metal", "body", 4, sub=3)
    return s


def n_flagpole():
    s = Life("flagpole")                                      # สูง 1 หน่วย ยืดตามสูงเสาในเกม ส่วนยอดแยกชิ้น
    s.tube("t", [(0, -.02, 0), (0, .5, 0), (0, 1, 0)], [.062, .052, .040], "#6d4a30", "wood", "body", 9)
    return s


def n_flagtop():
    s = Life("flagtop")
    s.lathe("t", [(.045, -.05), (.075, 0), (.06, .06), (.09, .11), (.055, .18), (.07, .23), (.03, .38), (.001, .62)], (0, 0, 0), GD, "metal", "body", 12)
    s.tube("t", [(.09 * math.cos(a), -.10 + .02 * math.sin(a * 6), .09 * math.sin(a)) for a in np.linspace(0, 6.28, 17)], .03, "#8c231d", "fur", "body", 5)
    return s


def n_flagcloth():
    s = Life("flagcloth")                                     # ผืนธงหางแซงแซว ขอบทอง ปักลาย
    n, m = 22, 9
    H = lambda t: .5 * (1 - .28 * t)
    end = lambda v: 1.85 - .42 * (1 - abs(v)) ** 1.0
    G = [[(end(v) * t, H(t) * v, 0) for t in np.linspace(0, 1, n)] for v in np.linspace(-1, 1, m)]
    s.grid("t", G, "#ffffff", "cloth", "body", 0, out=(0, 0, -5))
    q = s.parts[-1]
    V = np.asarray(q["V"], float)
    e = np.abs(V[:, 1]) / np.array([H(x / 1.85) for x in V[:, 0]]) > .80
    C = np.ones((len(V), 3))
    C[e] = srgb("#e3b04a") * 1.15
    C[V[:, 0] < .06] = srgb("#c9a15a")
    q["C"] = C
    return s


def n_spikes():
    s = Life("spikes")                                        # ขวากไม้ไขว้
    s.log((-1.15, .52, 0), (1.15, .52, 0), .075, 1, seg=8)
    for i in range(7):
        x = -.96 + i * .32
        for sg in (1, -1):
            a, b = np.array([x, -.12, -sg * .52]), np.array([x + .03, 1.18, sg * .62])
            d = (b - a) / np.linalg.norm(b - a)
            s.tube("t", [a, b - d * .24], [.046, .040], LG[(i + (sg > 0)) % 4], "wood", "body", 7)
            s.tube("t", [b - d * .24, b], [.040, .002], "#c9a578", "wood", "body", 7)
        if i % 2 == 0:
            s.tie((x, .54, 0), .085)
    return s


def n_anvil():
    s = Life("anvil")
    s.tube("t", [(0, -.05, 0), (0, .2, 0), (0, .55, 0)], [.40, .34, .33], "#6e4f34", "bark", "body", 14)
    s.lathe("t", [(.33, 0), (.001, .005)], (0, .55, 0), "#b48a5c", "wood", "body", 14)
    s.lathe("t", [(.345, -.02), (.36, 0), (.345, .02)], (0, .42, 0), "#3c3834", "metal", "body", 14)
    s.bx((0, .60, 0), (.36, .10, .28), "#45474a", "steel")
    s.bx((0, .70, 0), (.22, .14, .16), "#4b4d50", "steel")
    s.bx((0, .82, 0), (.56, .12, .22), "#5b5e62", "steel")
    s.tube("t", [(.27, .82, 0), (.42, .835, 0), (.60, .86, 0)], [.085, .06, .008], "#5b5e62", "steel", "body", 10)
    s.tube("t", [(-.1, .90, -.02), (.22, .90, .10)], .016, "#7a5232", "wood", "body", 6)
    s.bx((-.13, .91, -.04), (.09, .08, .16), "#3e4043", "steel", ry=.4)
    s.tube("t", [(.02, .885, .05), (.36, .885, -.10)], .012, "#ff7a2a", "steel", "body", 5)
    s.barrel(-.85, .15, .26, .62, water=True)
    return s


def n_fence():
    s = Life("fence")                                         # รั้วไผ่ช่วงละ 2 เมตร
    for x in (-1, 0):
        s.log((x, -.35, 0), (x, 1.18, 0), .055, 1, seg=7)
    for i, y in enumerate((.28, .64, 1.0)):
        s.bam((-1.1, y, .06), (1.1, y + .015, .06), .032, i, 6)
    for i in range(9):
        x = -.88 + i * .22
        s.bam((x, -.1, .10), (x + .02 * math.sin(i * 3), 1.10 + .05 * math.sin(i * 5), .10), .020, i, 5)
    for x in (-1, 0):
        for y in (.28, 1.0):
            s.tie((x, y, .03), .06)
    return s


def n_herb():
    s = Life("herb")
    R = random.Random(9)
    for i in range(11):
        a, L = i * 2.4, R.uniform(.24, .40)
        d, q = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        G = []
        for t in np.linspace(0, 1, 6):
            w = .055 * math.sin(math.pi * min(1, t * .92 + .08))
            p = d * L * t + [0, .04 + L * (1.1 * t - .95 * t * t), 0]
            G.append([p - q * w + [0, .012, 0], p, p + q * w + [0, .012, 0]])
        s.grid("t", G, ("#5c8a36", "#6f9e40", "#4c7a30")[i % 3], "cloth", "body", 0, out=(0, -4, 0))
    for i in range(6):
        a, h = i * 1.05, .42 + (i % 3) * .09
        p = np.array([math.cos(a) * .15, h, math.sin(a) * .15])
        s.tube("t", [(0, .05, 0), p * [.6, .6, .6], p], [.010, .008, .006], "#6f8f3e", "cloth", "body", 4)
        for k in range(6):                                    # กลีบดอกทอง
            b = k * 1.047
            e = np.array([math.cos(b), .25, math.sin(b)])
            f = np.array([-math.sin(b), 0, math.cos(b)]) * .018
            s.grid("t", [[p - f * .3, p + f * .3], [p + e * .035 - f, p + e * .035 + f], [p + e * .065 - f * .2, p + e * .065 + f * .2]], "#ffc93c", "cloth", "body", 0, out=(0, -4, 0))
        s.lathe("t", [(.016, 0), (.012, .012), (.001, .018)], p, "#e8781c", "fur", "body", 6)
    return s


def n_rubble():
    s = Life("rubble")
    R = random.Random(12)
    for i in range(16):
        a, r = i * 2.4, .08 + .11 * math.sqrt(i) * 1.2
        k = R.uniform(.8, 1.3)
        s.bx((r * math.cos(a), .06 + .16 * max(0, 1 - r / .42) + R.uniform(0, .03), r * math.sin(a)), (.30 * k, .12 * k, .17 * k), srgb(R.choice(("#a0705a", "#8f624e", "#b08068", "#8c8674"))) * R.uniform(.8, 1.1), "brick" if i % 4 else "stone", ry=R.uniform(0, 3.1), rx=R.uniform(-.5, .5), rz=R.uniform(-.4, .4))
    return s


def n_arrow():
    s = Life("arrowm")                                        # ลูกศรที่ยิงออกไป ชี้ +z
    s.tube("t", [(0, 0, -.42), (0, 0, .34)], .009, "#b08a56", "wood", "body", 6)
    s.grid("t", [[(-.004, 0, .33), (.004, 0, .33)], [(-.028, 0, .36), (.028, 0, .36)], [(-.002, 0, .47), (.002, 0, .47)]], "#c4c9cc", "steel", "body", .006, out=(0, -1, .4))
    for k in range(3):
        a = k * 2.094
        d = np.array([math.cos(a), math.sin(a), 0])
        s.grid("t", [[d * .009 + [0, 0, z], d * r + [0, 0, z - .03]] for z, r in ((-.24, .010), (-.28, .045), (-.38, .050), (-.40, .012))], "#d8cdb6", "feather", "body", .002, out=(0, 0, 0))
    return s


# ---------- ภูมิประเทศ ----------
def _fbm(X, Z, seed, f0, oct=6, ridge=False, gain=.5):
    R = np.random.default_rng(seed)
    out, a, f = np.zeros_like(X), 1.0, f0
    for o in range(oct):                                      # ผลรวมคลื่นหมุนทิศ ให้สันเขาคดเคี้ยวไม่เป็นตาราง
        v = np.zeros_like(X)
        for k in range(5):
            t, p = R.uniform(0, math.pi), R.uniform(0, 6.28, 2)
            u = X * math.cos(t) + Z * math.sin(t)
            w = -X * math.sin(t) + Z * math.cos(t)
            v += np.sin(u * f + p[0] + 1.3 * np.sin(w * f * .7 + p[1]))
        v /= 3.2
        out += a * ((1 - np.abs(v)) * 2 - 1 if ridge else v)
        a *= gain
        f *= 2.05
    return out


def n_hills():
    """แผ่นเนินเขารอบโซน 340x340 เมตร กัดเซาะเป็นร่องน้ำ เกมอ่านความสูงจากจุดของเมชนี้"""
    s = Life("hills")
    n = 145
    a = np.linspace(-170, 170, n)
    X, Z = np.meshgrid(a, a)
    wx, wz = _fbm(X, Z, 1, .020, 3) * 9, _fbm(X, Z, 2, .020, 3) * 9
    H = 9 + 6.5 * _fbm(X + wx, Z + wz, 3, .021, 6, True, .52) + 5 * _fbm(X, Z, 4, .011, 2)
    H = np.maximum(H, .15 * H)
    for it in range(90):                                      # กัดเซาะ: น้ำไหลลงร่อง ดินถล่มเกินมุมพัก
        L = [np.roll(H, k, ax) for k, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
        lo, av = np.minimum.reduce(L), sum(L) / 4
        d = H - lo
        H = H - np.clip(d - 1.55, 0, None) * .22 + np.clip(av - H, 0, None) * .07 - .012 * np.clip(H - av, None, 0) * -1
    s.grid("t", [[(X[j, i], H[j, i], Z[j, i]) for i in range(n)] for j in range(n)], "#8a9058", "stone", "body", 0, out=(0, -900, 0))
    return s


def _karst(name, seed, peaks, W):
    """เขาหินปูนตั้งชัน: ร่องน้ำกัดแนวตั้ง ชั้นหินยื่นหด รอยแตก คราบน้ำ จุดปลูกพุ่มไม้เก็บใน pts ให้เกมปลูกใบจริง"""
    from mathutils import noise as mn
    s = Life(name)
    s.pts = []
    R = random.Random(seed)
    off = Vector((seed * 13.7, seed * 5.1, seed * 9.3))
    fb = lambda x, y, z, o=4: mn.fractal(Vector((x, y, z)) + off, 1.0, 2.0, o)
    for (px, pz, h, r) in peaks:
        nA, nH = 72, 38
        ph = [R.uniform(0, 6.28) for _ in range(8)]
        lean = (R.uniform(-.10, .10) * h, R.uniform(-.06, .06) * h)
        G, D = [], []
        for j in range(nH):
            t_ = j / (nH - 1)
            tt = 1 - (1 - t_) ** 1.25
            prof = max(0, 1 - tt ** 5.5) ** .5 * (1.0 + .42 * (1 - tt) ** 5)
            row, dr = [], []
            for i in range(nA):
                b = i / nA * 2 * math.pi
                cb, sb = math.cos(b), math.sin(b)
                q = 1 + .17 * math.sin(b * 2 + ph[0]) + .11 * math.sin(b * 3 + ph[1] + tt * 1.6)
                x0, z0, y0 = px + r * q * prof * cb, pz + r * q * prof * sb * .82, h * tt
                flute = 1 - abs(fb(x0 * .16, y0 * .022, z0 * .16, 3)) * 2.2                # สันแหลมแนวตั้ง
                crack = max(0, .10 - abs(mn.noise(Vector((x0 * .21 + 40, y0 * .03, z0 * .21)) + off))) / .10
                st = (y0 * .155 + 1.2 * fb(x0 * .05, y0 * .05, z0 * .05, 2)) % 1.0
                ledge = (st / .62 if st < .62 else .5 + .5 * math.cos((st - .62) / .38 * math.pi)) * .8 - .4
                big = fb(x0 * .055 + 9, y0 * .045, z0 * .055, 3)
                fine = fb(x0 * .45, y0 * .35, z0 * .45, 4)
                d = .10 * flute - .10 * crack + .062 * ledge + .17 * big + .045 * fine
                rr = r * prof * q * (1 + d * (1 if tt < .9 else (1 - tt) * 10))
                yy = h * tt + h * .05 * big * tt + .5 * fine * tt - 4
                row.append((px + lean[0] * tt ** 2 + rr * cb, yy, pz + lean[1] * tt ** 2 + rr * sb * .82))
                dr.append((flute, crack, ledge, big, fine))
            row.append(row[0]); dr.append(dr[0])
            G.append(row); D.append(dr)
        s.grid("t", G, "#a8a294", "stone", "body", 0, out=(px, h * .4, pz))
        q = s.parts[-1]
        V = np.asarray(q["V"], float)
        g, D = np.asarray(G), np.asarray(D)
        N = np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0))
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
        N *= np.sign((N * (g - np.array([px, h * .4, pz]))).sum(-1, keepdims=True))
        if len(V) == g.shape[0] * g.shape[1]:
            up, F = N[..., 1].ravel(), D.reshape(-1, 5)
        else:                                                   # ตาข่ายปิดวง: จุดสุดท้ายของแถวใช้ร่วมกัน
            from scipy.spatial import cKDTree
            k = cKDTree(g.reshape(-1, 3)).query(V)[1]
            up, F = N[..., 1].ravel()[k], D.reshape(-1, 5)[k]
        y = np.clip((V[:, 1] + 4) / h, 0, 1)
        f = np.array([[fb(v[0] * .09, v[1] * .018, v[2] * .09, 3), fb(v[0] * .05 + 30, v[1] * .05, v[2] * .05, 3)] for v in V])
        c = srgb("#b9b2a2")[None] * (.80 + .24 * np.clip(F[:, :1], -1, 1))
        L = lambda c, hexc, w: c * (1 - w[:, None]) + srgb(hexc)[None] * w[:, None]
        c = L(c, "#ddd6c6", np.clip(F[:, 2] * 1.6 + .1, 0, .55))            # หินใหม่สีอ่อนตรงชั้นยื่น
        c = L(c, "#4a4840", np.clip(f[:, 0] * 2.4 - .25, 0, .72))           # คราบน้ำดำไหลลง
        c = L(c, "#b07a4e", np.clip(f[:, 1] * 2.6 - .55, 0, .50))           # คราบสนิมเหล็ก
        c = L(c, "#38352e", np.clip(F[:, 1], 0, 1) * .75)                   # รอยแตก
        gr = np.clip(up * 2.4 - .85 + (y > .86) * .5 + F[:, 3] * .7, 0, 1)
        c = L(c, "#55702f", gr * .92)
        q["C"] = c
        q["U"] = np.stack([np.arctan2(V[:, 2] - pz, V[:, 0] - px) * r * .10, V[:, 1] * .10], 1)
        U = N[..., 1]
        n_ = 0
        for _ in range(4000):                                   # พุ่มไม้: ยอดกับชั้นหินแน่น หน้าผาห่างๆ
            jj, ii = R.randrange(nH - 1), R.randrange(nA)
            w = 1.0 if jj > nH * .86 else .9 if U[jj, ii] > .42 else .16 if U[jj, ii] > .1 else .035
            w = max(w, .7) if jj < 5 else w
            if R.random() > w * .5:
                continue
            v = g[jj, ii]
            e = R.uniform(1.2, 2.5) * (r / 12) ** .5 * (1.25 if jj > nH * .86 or jj < 5 else .75)
            if all((v[0] - a) ** 2 + (v[1] - b) ** 2 + (v[2] - c_) ** 2 > (.55 * e) ** 2 for a, b, c_, _e in s.pts):
                s.pts.append([round(float(v[0]), 2), round(float(v[1] - e * .2), 2), round(float(v[2]), 2), round(e, 2)])
                n_ += 1
            if n_ > 95:
                break
    return s


NATURE = [n_hills, lambda: _karst("karst1", 1, [(0, 0, 46, 13), (15, 5, 30, 10), (-13, 3, 25, 9)], 40), lambda: _karst("karst2", 6, [(0, 0, 36, 17), (19, -4, 44, 11)], 40), lambda: _karst("karst3", 9, [(0, 0, 58, 12), (-15, 6, 38, 12), (13, 8, 27, 11), (28, 2, 17, 8)], 50), lambda: _rock("rock1", 1, .80, .55, .70), lambda: _rock("rock2", 5, .95, .42, .62, .8), lambda: _rock("rock3", 9, .55, .75, .50, .4), n_banana, lambda: n_wgate(False), lambda: n_wgate(True), lambda: n_bridge("bridge1", 24, 4.6), lambda: n_bridge("bridge2", 13, 4), n_torch, n_fire, n_flagpole, n_flagtop, n_flagcloth, n_spikes, n_anvil, n_fence, n_herb, n_rubble, n_arrow]
