# build_royal.py : กำแพง ประตู ป้อมไม้ ปรางค์ เจดีย์ วิหาร ปราสาท ตาม ref S__14098439, 443, 486-500  หน้าหัน +Z
WH, WH2, BR, RED = "#e4dccb", "#d3c8b2", "#a9583c", "#7a1f18"
LG = ["#7a5636", "#6d4b2e", "#84603c", "#745033"]             # ซุงดิบ


class Royal(Town):
    old = 0                                                   # ระดับความเก่า: ตะไคร่ คราบน้ำ

    def done(s, lim=1.6, rays=18, sharp=36):
        q = Prop.done(s, lim, rays, sharp)
        if s.old:
            P, N = q["P"], q["N"] / (np.linalg.norm(q["N"], axis=1)[:, None] + 1e-9)
            n1, n2 = noise3(P, 1.1, 3), noise3(P, 4.0, 4)
            st = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
            top = P[:, 1] / max(1, P[:, 1].max())
            m = st(.15, .9, N[:, 1] * .75 + n1 * .45 + n2 * .25 + .25 * (1 - top)) * s.old
            q["C"] = q["C"] * (1 - m[:, None] * .82) + srgb("#4d5f2c") * m[:, None] * .82 * (.7 + .3 * n2)[:, None]
            d = st(.1, .9, n1 * .7 - n2 * .3) * .45 * s.old
            q["C"] = np.clip(q["C"] * (1 - d[:, None]), 0, 1)
        return q

    def foot(s, n=3, st=.13):
        q = []
        for i in range(n):
            q.append((1 - i * st, 1 - (n - 1 - i) * st))
            if i < n - 1:
                q.append((1 - (i + 1) * st, 1 - (n - 1 - i) * st))
        return np.array([(x * c - y * d, x * d + y * c) for c, d in ((1, 0), (0, 1), (-1, 0), (0, -1)) for x, y in q])

    def redent(s, prof, col, kind="stone", n=3, st=.13, at=(0, 0, 0), sx=1, sz=1, cap=True, sub=0):
        """ปริซึมย่อมุมไม้ตามเส้นหน้าตัด (รัศมี, สูง)"""
        o = s.foot(n, st)
        if sub:
            o = np.concatenate([a + (b - a) * np.linspace(0, 1, sub + 1)[:-1, None] for a, b in zip(o, np.roll(o, -1, 0))])
        if sub:
            pr = [prof[0]]
            for a, b in zip(prof, prof[1:]):
                k = max(1, int((b[1] - a[1]) / .55))
                pr += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
            prof = pr
        c = np.asarray(at, float)
        N = len(o)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(o, -1, 0) - o, axis=1))]
        V, F, U = [], [], []
        dv = 0
        for i, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
            h = math.hypot(r1 - r0, y1 - y0)
            for j in range(N):
                a, b = o[j], o[(j + 1) % N]
                k = len(V)
                R = max(r0, r1)
                V += [c + [a[0] * r0 * sx, y0, -a[1] * r0 * sz], c + [b[0] * r0 * sx, y0, -b[1] * r0 * sz], c + [b[0] * r1 * sx, y1, -b[1] * r1 * sz], c + [a[0] * r1 * sx, y1, -a[1] * r1 * sz]]
                U += [(L[j] * R, dv), (L[j + 1] * R, dv), (L[j + 1] * R, dv + h), (L[j] * R, dv + h)]
                F.append((k, k + 1, k + 2, k + 3))
            dv += h
        if cap:
            r, y = prof[-1]
            k = len(V)
            V += [c + [a[0] * r * sx, y, -a[1] * r * sz] for a in o] + [c + [0, y, 0]]
            U += [(a[0] * r, a[1] * r) for a in o] + [(0, 0)]
            F += [(k + j, k + (j + 1) % N, k + N) for j in range(N)]
        s.add("t", V, F, U, col, kind)
        return len(s.parts) - 1

    def slab(s, rows, d, c, col, kind="stone", ry=0, rx=0):
        """แผ่นสมมาตร rows=[(สูง, ครึ่งกว้าง)] หนา d"""
        n = len(rows)
        P = [[(-w, y, z) for y, w in rows] + [(w, y, z) for y, w in rows] for z in (d / 2, -d / 2)]
        V, F, U = [], [], []

        def quad(a, b, e, f):
            k = len(V)
            V.extend([a, b, e, f])
            t = np.array([a, b, e, f], float)
            ax = int(np.argmin(np.ptp(t, axis=0)))
            i, j = [(2, 1), (0, 2), (0, 1)][ax]
            U.extend([(p[i], p[j]) for p in t])
            F.append((k, k + 1, k + 2, k + 3))
        for i in range(n - 1):
            quad(P[0][i], P[0][n + i], P[0][n + i + 1], P[0][i + 1])
            quad(P[1][n + i], P[1][i], P[1][i + 1], P[1][n + i + 1])
            quad(P[0][n + i], P[1][n + i], P[1][n + i + 1], P[0][n + i + 1])
            quad(P[1][i], P[0][i], P[0][i + 1], P[1][i + 1])
        if rows[-1][1] > .01:
            quad(P[0][n - 1], P[0][2 * n - 1], P[1][2 * n - 1], P[1][n - 1])
        V = np.array(V, float)
        for ang, (i, j) in ((rx, (1, 2)), (ry, (2, 0))):
            if ang:
                V[:, [i, j]] = np.c_[V[:, i] * math.cos(ang) - V[:, j] * math.sin(ang), V[:, i] * math.sin(ang) + V[:, j] * math.cos(ang)]
        s.add("t", V + np.asarray(c, float), F, U, col, kind)

    def archwall(s, W, H, w, h, d, c, col, kind, h0=None, ry=0, y0=0, sub=9):
        """ผนังมีช่องโค้งแหลมทะลุ"""
        h0 = h * .55 if h0 is None else h0
        a = lambda y: w / 2 if y <= h0 else w / 2 * max(0, 1 - ((y - h0) / (h - h0)) ** 1.9)
        ys = sorted(set([y0, h0, h, H] + list(np.linspace(h0, h, sub)) + list(np.arange(y0, h0, .8)) + list(np.arange(h, H, .8))))
        V, F, U = [], [], []

        def quad(*p):
            k = len(V)
            V.extend(p)
            t = np.array(p, float)
            ax = int(np.argmin(np.ptp(t, axis=0)))
            i, j = [(2, 1), (0, 2), (0, 1)][ax]
            U.extend([(q[i], q[j]) for q in t])
            F.append((k, k + 1, k + 2, k + 3))
        for y1, y2 in zip(ys, ys[1:]):
            for sg in (1, -1):
                a1, a2 = (a(y1), a(y2)) if y1 < h else (0, 0)
                m = max(1, int((W / 2 - a1) / .9))
                for k in range(m):
                    f, g = k / m, (k + 1) / m
                    x = lambda aa, t: sg * (aa + (W / 2 - aa) * t)
                    for z, fl in ((d / 2, 1), (-d / 2, -1)):
                        q = [(x(a1, f), y1, z), (x(a1, g), y1, z), (x(a2, g), y2, z), (x(a2, f), y2, z)]
                        quad(*(q if fl * sg > 0 else q[::-1]))
                if y1 < h:
                    q = [(sg * a1, y1, -d / 2), (sg * a1, y1, d / 2), (sg * a2, y2, d / 2), (sg * a2, y2, -d / 2)]
                    quad(*(q[::-1] if sg > 0 else q))
                q = [(sg * W / 2, y1, d / 2), (sg * W / 2, y1, -d / 2), (sg * W / 2, y2, -d / 2), (sg * W / 2, y2, d / 2)]
                quad(*(q if sg > 0 else q[::-1]))
        quad((-W / 2, H, d / 2), (W / 2, H, d / 2), (W / 2, H, -d / 2), (-W / 2, H, -d / 2))
        V = np.array(V, float)
        if ry:
            V[:, [2, 0]] = np.c_[V[:, 2] * math.cos(ry) - V[:, 0] * math.sin(ry), V[:, 2] * math.sin(ry) + V[:, 0] * math.cos(ry)]
        s.add("t", V + np.asarray(c, float), F, U, col, kind)
        return len(s.parts) - 1, a

    def plaster(s, i, thr=.1, f=.9, seed=1, col=WH2, off=.03):
        """ปูนฉาบที่เหลือเป็นหย่อมบนอิฐ"""
        p = s.parts[i]
        V, F = p["V"], p["F"]
        c = np.array([V[list(q)].mean(0) for q in F])
        nz = noise3(c, f, seed) + .35 * noise3(c, f * 3.1, seed + 1)
        ks = [F[k] for k in np.where(nz > thr)[0]]
        if not ks:
            return
        n = np.zeros_like(V)
        for q in F:
            w = np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])
            for k in q:
                n[k] += w
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        us = sorted({k for q in ks for k in q})
        mp = {k: j for j, k in enumerate(us)}
        s.add("t", V[us] + n[us] * off, [tuple(mp[k] for k in q) for q in ks], p["U"][us], col, "stone", "body", off)

    def log(s, a, b, r=.10, k=0, tip=False, seg=8):
        a, b = np.asarray(a, float), np.asarray(b, float)
        m = [(a + (b - a) * t) for t in np.linspace(0, 1, 4)]
        s.tube("t", m, [r * 1.04, r, r * .97, r * .95], LG[k % 4], "wood", "body", seg)
        if tip:
            d = (b - a) / np.linalg.norm(b - a)
            s.lathe("t", [(r * .95, 0), (r * .55, r * 1.6), (.004, r * 3.2)], b, "#a98256", "wood", "body", seg, d)

    def tie(s, p, r, ax=(1, 0, 0)):
        """เชือกมัดข้อไม้"""
        ax = np.asarray(ax, float)
        for sg in (1, -1):
            u = np.array([0, 1., 0]) * .72 + ax * sg * .70
            w = np.cross(u, np.cross(ax, [0, 1, 0]))
            f = np.cross(ax, [0, 1, 0])
            s.tube("t", [np.asarray(p) + (u * math.cos(t) + f * math.sin(t)) * r for t in np.linspace(0, 6.283, 11)], .022, "#b59a66", "straw", "body", 5)

    def thatch(s, L, W, H, y, zc=0, xc=0, ax="x", c=1.12):
        cv = s.curve(W, H, c, 6)
        M = (lambda a, d, h: np.array([xc + a, y + h, zc + d])) if ax == "x" else (lambda a, d, h: np.array([xc + d, y + h, zc + a]))
        R = random.Random(int(L * 31 + W * 7))
        for sg in (1, -1):
            for k in range(5):                                # ตับจากซ้อน
                (d0, h0), (d1, h1) = cv[k], cv[k + 1]
                G = []
                for v, o in ((-.12, .05), (.5, .10), (1.0, .17), (1.06, .03)):
                    G.append([M(a, sg * (d0 + (d1 - d0) * v), h0 + (h1 - h0) * v + o + (R.uniform(-.03, .03) if v >= 1 else .02 * math.sin(a * 3))) for a in np.linspace(-L / 2, L / 2, 15)])
                s.grid("t", G, srgb("#b99a5c") * R.uniform(.82, 1.1), "straw", "body", 0, us=1, out=M(0, 0, -2))
            s.grid("t", [[M(a, sg * d, h - .02) for a in (-L / 2 + .05, L / 2 - .05)] for d, h in cv], "#5c4526", "straw", "body", 0, out=M(0, sg * W, H * 2))
        s.tube("t", [M(a, 0, H + .16 + .05 * abs(a / L * 2) ** 2) for a in np.linspace(-L / 2 - .1, L / 2 + .1, 7)], .13, "#8a6b3a", "straw", "body", 8)
        for a in np.linspace(-L / 2 + .3, L / 2 - .3, 5):
            for sg in (1, -1):
                s.tube("t", [M(a, -sg * .18, H + .42), M(a, sg * .55, H - .62)], .03, LG[1], "wood", "body", 5)
        for e in (1, -1):
            for sg in (1, -1):
                s.tube("t", [M(e * (L / 2 - .02), sg * d, h - .03) for d, h in cv], .055, LG[1], "wood", "body", 6)

    def flag(s, x, y, z, h=2.6, d=1, tilt=.10, col="#a3241c"):
        a, b = np.array([x, y, z]), np.array([x + d * h * tilt, y + h, z])
        s.tube("t", [a, b], .035, LG[0], "wood", "body", 6)
        s.lathe("t", [(.02, 0), (.05, .06), (.03, .16), (.001, .32)], b, GD, "metal", "body", 8)
        G = []
        for u in np.linspace(0, 1, 8):
            f = max(0, (u - .5) / .5)
            G.append([b + np.array([d * 1.25 * u * (1 - .28 * f * (1 - abs(v))), -.10 - .36 * (1 - v) - .22 * u * u + .05 * math.sin(u * 8), .10 * math.sin(u * 7 + v)]) for v in np.linspace(-1, 1, 5)])
        s.grid("t", G, col, "cloth", "body", .006, out=b + [0, 0, -5])
        for j in (0, 4):
            s.tube("t", [g[j] for g in G], .014, GD, "cloth", "body", 4)

    def torch(s, x, y, z, d=(0, 0, 1)):
        d = np.asarray(d, float)
        p = np.array([x, y, z])
        s.tube("t", [p, p + d * .22 + [0, .10, 0], p + d * .30 + [0, .42, 0]], .03, "#3a3836", "metal", "body", 6)
        s.lathe("t", [(.03, 0), (.10, .06), (.13, .20), (.10, .20), (.001, .10)], p + d * .30 + [0, .40, 0], "#3a3836", "metal", "body", 9)

    def merlon(s, x, y, z, k=1, d=.42, col=WH, kind="stone", br=1):
        r = [(0, .40), (.30, .40), (.40, .30), (.48, .30), (.62, .43), (.80, .47), (.98, .41), (1.14, .27), (1.30, .10), (1.42, .02)]
        r = [q for q in r if q[0] <= 1.45 * br]
        s.slab([(a * k, w * k) for a, w in r], d, (x, y, z), col, kind)


def r_wall():
    """กำแพงเมืองปูนขาว 5 เมตร"""
    s = Royal("wall")
    s.old = .22
    H = 4.6
    s.bx((0, .25, 0), (5, .5, 2.5), BR, "brick")
    for y, h, d in ((.62, .28, 2.25), (.86, .22, 2.0), (1.02, .12, 2.12)):
        s.bx((0, y, 0), (5, h, d), WH2, "stone")
    for sg in (1, -1):
        rows = [[(x, y, sg * (.86 - .13 * (y - 1.05) / 3)) for x in np.linspace(-2.5, 2.5, 9)] for y in np.linspace(1.05, 4.05, 6)]
        s.grid("t", rows, WH, "stone", "body", 0, out=(0, 2.5, 0))
    for y, h, d in ((4.12, .16, 1.75), (4.28, .18, 1.98), (4.46, .16, 1.72)):
        s.bx((0, y, 0), (5, h, d), WH2, "stone")
    for k in range(10):                                       # เฟื่องอุบะ
        x = -2.25 + k * .5
        for sg in (1, -1):
            s.tube("t", [(x - .25, 3.98, sg * .80), (x, 3.80, sg * .83), (x + .25, 3.98, sg * .80)], .022, GD, "metal", "body", 5, sub=2)
            s.lathe("t", [(.03, 0), (.045, -.05), (.001, -.13)], (x, 3.82, sg * .83), GD, "metal", "body", 6)
    for k in range(4):
        s.merlon(-1.875 + k * 1.25, 4.52, .42, 1.12)
        s.bx((-1.875 + k * 1.25, 3.35, .80), (.16, .34, .12), "#2a2420", "stone")
    s.bx((0, 4.72, .42), (5, .40, .40), WH, "stone")
    return s


def _ruinwall(name, seed):
    s = Royal(name)
    s.old = .95
    R = random.Random(seed)
    n = 29
    top = [2.5 + .75 * math.sin(i * .30 + seed * 2) + .35 * math.sin(i * .83 + seed) + round(R.uniform(-.32, .32) / .16) * .16 for i in range(n)]
    for sg in (1, -1):
        G = [[(-2.6 + 5.2 * i / (n - 1), top[i] * v, sg * (.52 - .10 * v) + R.uniform(-.02, .02)) for i in range(n)] for v in np.linspace(0, 1, 15)]
        s.grid("t", G, BR, "brick", "body", 0, out=(0, 1, 0))
        s.plaster(len(s.parts) - 1, .30, 1.7, seed + sg)
    s.grid("t", [[(-2.6 + 5.2 * i / (n - 1), top[i] + (.08 if z == 0 else 0), z) for i in range(n)] for z in (-.42, 0, .42)], "#8a4a34", "brick", "body", 0, out=(0, -3, 0))
    for e in (0, n - 1):
        x = -2.6 + 5.2 * e / (n - 1)
        s.grid("t", [[(x, top[e] * v, z * (.52 - .10 * v)) for z in (-1, 0, 1)] for v in (0, .5, 1)], BR, "brick", "body", 0, out=(0, 1, 0))
    s.bx((0, .16, 0), (5.2, .34, 1.5), "#93503a", "brick")
    for i in range(20):
        a = R.uniform(-2.6, 2.6)
        k = R.uniform(.14, .34)
        s.bx((a, k * .3, R.choice((-1, 1)) * R.uniform(.8, 1.6)), (k * 1.6, k, k * 1.1), BR, "brick", R.uniform(0, 3), R.uniform(-.5, .5), R.uniform(-.4, .4))
    return s


def r_gate():
    """ประตูวังยอดมงกุฎ ช่องกว้าง 4 เมตร"""
    s = Royal("rgate")
    s.old = .12
    D = 2.9
    for sg in (1, -1):
        x = sg * 3.25
        for y, h, w, d, c, k in ((.22, .44, 2.7, D + 1.0, BR, "brick"), (.60, .32, 2.45, D + .75, WH2, "stone"), (.90, .30, 2.15, D + .45, WH, "stone"), (1.12, .16, 2.3, D + .6, WH2, "stone")):
            s.bx((x, y, 0), (w, h, d), c, k)
        for zz in (1, -1):                                    # เสาอิงปิดทอง
            for xx in (-.78, .78):
                s.bx((x + xx, 3.55, zz * (D / 2 + .06)), (.34, 4.7, .24), WH, "stone")
                s.lathe("t", [(.17, 0), (.30, .16), (.22, .34), (.34, .52), (.24, .60)], (x + xx, 5.55, zz * (D / 2 + .08)), GD, "metal", "body", 10)
                s.slab([(0, .24), (.25, .20), (.45, .10), (.65, .01)], .12, (x + xx, 1.2, zz * (D / 2 + .20)), GD, "metal")
            s.torch(x, 2.6, zz * (D / 2 + .02), (0, 0, zz))
    s.archwall(8.4, 6.3, 4.0, 4.9, D, (0, 0, 0), WH, "stone", 3.1, y0=1.0)
    for x in (-2, 2):
        s.bx((x * 1.02, .6, 0), (.10, 1.2, D), WH, "stone")
    for zz in (1, -1):                                        # ซุ้มทองรอบช่อง
        z = zz * (D / 2 + .10)
        a = lambda y: 2.0 if y <= 3.1 else 2.0 * max(0, 1 - ((y - 3.1) / 1.8) ** 1.9)
        ys = list(np.linspace(.2, 3.1, 5)) + list(np.linspace(3.2, 4.9, 12))
        for o, r, k in ((.10, .10, "metal"), (.36, .07, "metal")):
            P = [(a(y) + o + (.0 if y < 4.7 else 0), y + o * (1 if y > 3.1 else 0) * (y - 3.1) / 1.8, z) for y in ys]
            for sg in (1, -1):
                s.tube("t", [(sg * p[0], p[1], p[2]) for p in P], r, GD, k, "body", 7)
        G = [[(sg * (a(y) + .10 + .26 * f), y + (.10 + .26 * f) * max(0, (y - 3.1) / 1.8), z - zz * .03) for f in (0, 1)] for sg in (1,) for y in ys]
        for sg in (1, -1):
            s.grid("t", [[(sg * p[0], p[1], p[2]) for p in r] for r in G], RED, "cloth", "body", .03, out=(0, 2, 0))
        for i in range(7, len(ys) - 1):                       # กระหนกซุ้ม
            y = ys[i]
            for sg in (1, -1):
                p = np.array([sg * (a(y) + .42), y + .40 * (y - 3.1) / 1.8, z])
                s.tube("t", [p, p + [sg * .12, .14, 0], p + [sg * .06, .36, 0]], [.07, .055, .004], GD, "metal", "body", 6, .6)
        s.slab([(0, .22), (.25, .30), (.5, .20), (.85, .08), (1.25, .01)], .14, (0, 5.15, z), GD, "metal")
        s.lathe("t", [(.16, 0), (.12, .05), (.001, .08)], (0, 5.5, z + zz * .05), "#a3241c", "eye", "body", 12, (0, 0, zz))
        for sg in (1, -1):                                    # บานประตูแดงเปิดค้าง
            s.bx((sg * 1.92, 1.75, zz * .9 - .2), (.10, 3.3, 1.5), RED, "wood")
            for yy in (.7, 1.75, 2.8):
                s.lathe("t", [(.20, 0), (.16, .03), (.001, .05)], (sg * 1.86, yy, zz * .9 - .2), GD, "metal", "body", 8, (-sg, 0, 0))
    for y, h, e, c, k in ((6.36, .18, .35, WH2, "stone"), (6.54, .20, .55, GD, "gold"), (6.72, .16, .40, WH2, "stone")):
        s.bx((0, y, 0), (8.4 + e, h, D + e), c, k)
    # หลังคาซ้อน + จั่วขวาง + ยอดปราสาท
    s.skirt(-3.4, 3.4, -1.0, 1.0, 1.35, 1.15, 7.7, 6.75, col="#b8502f", up=.2)
    s.gable_roof(7.6, 3.5, 2.0, 7.65, c=1.45, gable="gold", gold=True, spire=.8, board=.18, col="#b8502f")
    s.gable_roof(5.4, 3.7, 2.15, 8.1, c=1.45, gable="gold", gold=True, spire=.8, board=.18, col="#b8502f")
    s.gable_roof(5.2, 3.3, 2.5, 7.3, ax="z", c=1.45, gable="gold", gold=True, spire=.9, board=.18, col="#b8502f")
    prof, r, y = [], 1.35, 9.4
    for i in range(7):
        prof += [(r, y), (r + .13, y + .08), (r + .13, y + .18), (r - .10, y + .30), (r - .16, y + .52)]
        for q in range(4):
            a = q * math.pi / 2
            s.slab([(0, .20 * r), (.18 * r, .22 * r), (.45 * r, .08 * r), (.62 * r, .005)], .06, ((r + .06) * math.sin(a), y + .20, (r + .06) * math.cos(a)), GD, "metal", ry=a)
        y += .52
        r *= .77
    s.redent(prof, GD, "gold", 3, .15)
    s.lathe("t", [(r * 1.1, 0), (r * 1.4, .1), (r * .9, .4), (r * .5, .8), (r * .7, .9), (r * .4, 1.1), (r * .22, 2.4), (r * .32, 2.5), (r * .12, 2.8), (.004, 4.0)], (0, y, 0), GD, "metal", "body", 14)
    return s


def r_bgate():
    """ซุ้มประตูอิฐร้าง"""
    s = Royal("bgate")
    s.old = .95
    i, _ = s.archwall(8.6, 6.0, 3.7, 4.7, 1.9, (0, 0, 0), BR, "brick", 2.7)
    s.plaster(i, .38, 1.1, 5)
    for sg in (1, -1):
        for zz in (1, -1):
            j = s.redent([(.85, 0), (.85, .5), (.70, .65), (.66, 4.9), (.80, 5.1), (.80, 5.4)], BR, "brick", 3, .16, (sg * 3.55, 0, zz * .75), sub=2)
            s.plaster(j, .45, 1.2, 7 + sg + zz)
        s.torch(sg * 2.6, 2.4, .95)
    for zz in (1, -1):                                        # วงโค้งอิฐนูน
        a = lambda y: 1.85 if y <= 2.7 else 1.85 * max(0, 1 - ((y - 2.7) / 2.0) ** 1.9)
        ys = np.linspace(2.4, 4.7, 11)
        for sg in (1, -1):
            s.tube("t", [(sg * (a(y) + .24), y + .24 * max(0, (y - 2.7) / 2), zz * .98) for y in ys], .17, "#93503a", "brick", "body", 6)
    s.bx((0, 6.1, 0), (8.9, .25, 2.2), "#93503a", "brick")
    R = random.Random(4)
    for k in range(6):
        if k in (1, 4):
            continue
        s.merlon(-3.4 + k * 1.36, 6.2, 0, 1.2, .8, BR, "brick", (1, 0, .55, .8, 0, 1)[k])
    for k in range(12):                                       # รากไทรเลื้อย
        x = R.uniform(1.6, 4.1)
        P = [(x, 6.3, .3)]
        for t in range(1, 8):
            P.append((P[-1][0] + R.uniform(-.28, .28), 6.3 - t * .88, 1.02 + .06 * math.sin(t)))
        s.tube("t", P, [R.uniform(.05, .10), .06, .045, .03], "#6b5a45", "wood", "body", 6, sub=2)
    for k in range(18):
        q = R.uniform(.16, .4)
        s.bx((R.choice((-1, 1)) * R.uniform(2.2, 5.2), q * .3, R.uniform(-2, 2.4)), (q * 1.6, q, q), BR, "brick", R.uniform(0, 3), R.uniform(-.4, .4))
    return s


def _prang(name, ruin):
    s = Royal(name)
    s.old = .85 if ruin else .28
    c1, k1 = (BR, "brick") if ruin else (WH, "stone")
    c2 = "#93503a" if ruin else WH2
    r, h = 7.0, 0
    ids = []
    for i in range(4):
        ids.append(s.redent([(r, h), (r, h + .30), (r - .12, h + .36), (r - .26, h + .52), (r - .34, h + .60), (r - .34, h + .98), (r - .22, h + 1.06), (r - .08, h + 1.18), (r - .08, h + 1.40)], c1 if i % 2 == 0 or ruin else c2, k1, 5, .08, sub=2 if ruin else 0))
        r -= 1.05
        h += 1.4
    ids.append(s.redent([(2.75, 5.6), (2.8, 5.9), (2.45, 6.15), (2.38, 6.4), (2.34, 8.4), (2.5, 8.6), (2.75, 8.8), (2.75, 9.05), (2.5, 9.2), (2.5, 9.4)], c1, k1, 5, .1, sub=2 if ruin else 0))
    y = 9.4
    for i in range(8):                                        # ชั้นรัดประคดกับกลีบขนุน
        f = i / 8
        q = 2.42 * math.sqrt(max(0, 1 - (f * .95) ** 2.4)) * (1 + .07 * math.sin(f * 3.1))
        q2 = 2.42 * math.sqrt(max(0, 1 - ((i + 1) / 8 * .95) ** 2.4)) * (1 + .07 * math.sin((i + 1) / 8 * 3.1))
        dh = 1.28 - f * .30
        s.redent([(q, y), (q * 1.07, y + .10), (q * 1.07, y + .24), (q * .95, y + .36), (q * .93, y + dh * .75), (max(q2, .3), y + dh)], c2 if i % 2 else c1, k1, 5, .1)
        o = s.foot(5, .1)
        for j in range(0, len(o)):
            a = o[j]
            if ruin and (j * 7 + i * 5) % 6 == 0:
                continue
            if abs(abs(a[0]) - abs(a[1])) > .75 and j % 2:
                continue
            an = math.atan2(a[0], -a[1])
            w = .26 * (1 - f * .45)
            s.slab([(0, w), (.35 * w * 3, w * .95), (.7 * w * 3, w * .55), (w * 3.1, .01)], .10, (a[0] * q * 1.02, y + .26, -a[1] * q * 1.02), WH if not ruin else "#b0664a", k1, ry=an)
        y += dh
    s.lathe("t", [(.75, -.3), (.72, .1), (.45, .5), (.20, .72)], (0, y, 0), c1, k1, "body", 16)
    if not ruin:                                              # นภศูล
        s.lathe("t", [(.16, .6), (.20, .75), (.09, .95), (.07, 2.5), (.001, 3.2)], (0, y, 0), GD, "metal", "body", 10)
        for yy, w in ((1.35, .62), (1.95, .42)):
            for a in (0, math.pi / 2):
                c, d = math.cos(a), math.sin(a)
                s.tube("t", [(-w * c, y + yy + .55, -w * d), (-w * .8 * c, y + yy + .10, -w * .8 * d), (0, y + yy, 0), (w * .8 * c, y + yy + .10, w * .8 * d), (w * c, y + yy + .55, w * d)], [.004, .045, .055, .045, .004], GD, "metal", "body", 7, sub=4)
    for a4 in range(4):
        a = a4 * math.pi / 2
        c, d = math.cos(a), math.sin(a)
        P = lambda x, yy, z: (x * c + z * d, yy, -x * d + z * c)
        n = 20
        for i in range(n):                                    # บันได
            if ruin and (i * 5 + a4) % 9 == 0:
                continue
            s.bx(P(0, 5.6 * (i + .5) / n - .06, 7.75 - i * .262), (1.9, 5.6 / n + .10, .40), c2, k1, ry=a)
        for sg in (1, -1):
            s.beam(P(sg * 1.12, .35, 7.85), P(sg * 1.12, 5.9, 2.65), .34, .62, c1, k1)
            s.lathe("t", [(.24, 0), (.30, .12), (.20, .3), (.26, .4), (.10, .75), (.002, 1.0)], P(sg * 1.12, .75, 7.95), GD if not ruin else c1, "metal" if not ruin else k1, "body", 10)
        k = len(s.parts)
        s.archwall(2.5, 8.2, 1.15, 7.75, 1.0, P(0, 0, 2.55), c1, k1, 7.0, ry=-a if False else a, y0=5.55)
        s.bx(P(0, 6.7, 2.25), (1.2, 2.4, .1), "#120c0a", "stone", ry=a)
        gc, gk = (GD, "metal") if not ruin else ("#b0664a", "brick")
        for w, h_, yy, zz in ((1.55, 1.55, 8.2, 3.05), (1.15, 1.10, 8.15, 3.18)):
            s.slab([(0, w), (.10, w), (h_ * .35, w * .58), (h_ * .65, w * .28), (h_, .02)], .16, P(0, yy, zz), gc, "gold" if not ruin else gk, ry=a)
        s.lathe("t", [(.06, 0), (.04, .3), (.001, .7)], P(0, 9.7, 3.05), gc, gk, "body", 7)
    if ruin:
        for q, i in enumerate(ids):
            s.plaster(i, .55, .55, 11 + q)
    return s


def _chedi(name, ruin):
    s = Royal(name)
    s.old = .85 if ruin else .22
    c1, k1, c2 = (BR, "brick", "#93503a") if ruin else (WH, "stone", WH2)
    b = 2 if ruin else 0
    ids = [s.redent([(3.5, 0), (3.5, .35), (3.3, .45), (3.2, .55), (3.2, .95), (3.32, 1.05), (3.42, 1.15), (3.42, 1.35), (2.95, 1.45)], c2, k1, 3, .12, sub=b), s.redent([(2.9, 1.42), (2.9, 1.7), (2.75, 1.8), (2.7, 2.2), (2.82, 2.3), (2.9, 2.42), (2.9, 2.55), (2.45, 2.62)], c1, k1, 3, .12, sub=b)]
    bell = [(2.42, 2.6), (2.50, 2.70), (2.42, 2.86), (2.24, 2.92), (2.34, 3.02), (2.26, 3.18), (2.08, 3.24), (2.18, 3.34), (2.08, 3.52), (1.92, 3.56), (1.98, 3.64), (1.90, 3.72), (1.76, 3.98), (1.68, 4.4), (1.62, 4.85), (1.52, 5.25), (1.34, 5.62), (1.06, 5.92), (.78, 6.08)]
    s.lathe("t", bell, (0, 0, 0), c1, k1, "body", 40)
    ids.append(len(s.parts) - 1)
    s.redent([(.74, 6.02), (.84, 6.14), (.84, 6.26), (.72, 6.32), (.72, 6.62), (.86, 6.70), (.86, 6.84), (.60, 6.92)], c2, k1, 2, .18)
    s.lathe("t", [(.42, 6.9), (.42, 7.22), (.60, 7.26)], (0, 0, 0), c1, k1, "body", 20)
    for i in range(8):
        a = i * .785
        s.lathe("t", [(.055, 0), (.055, .30)], (.52 * math.sin(a), 6.92, .52 * math.cos(a)), c2, k1, "body", 6)
    pr, n = [], 15 if not ruin else 10
    for i in range(n):
        r, y = .62 - i * .036, 7.26 + i * .185
        pr += [(r * .84, y), (r, y + .05), (r, y + .11), (r * .84, y + .165)]
    gc, gk = (GD, "metal") if not ruin else (c1, k1)
    s.lathe("t", pr + ([(.001, pr[-1][1] + .02)] if ruin else []), (0, 0, 0), gc, gk, "body", 22)
    if not ruin:
        s.lathe("t", [(.085, 0), (.13, .14), (.10, .42), (.05, 1.05), (.09, 1.12), (.09, 1.2), (.03, 1.35), (.002, 1.95)], (0, 7.26 + n * .185, 0), GD, "metal", "body", 14)
    for a4 in range(4):                                       # ซุ้มทิศ
        a = a4 * math.pi / 2
        c, d = math.cos(a), math.sin(a)
        P = lambda x, y, z: (x * c + z * d, y, -x * d + z * c)
        s.bx(P(0, 3.3, 2.05), (1.15, 1.5, .9), c1, k1, ry=a)
        s.slab([(0, .32), (.7, .32), (.95, .2), (1.12, .01)], .05, P(0, 2.75, 2.52), "#1c1512", "stone", ry=a)
        s.slab([(0, .75), (.08, .75), (.45, .40), (.75, .18), (1.1, .01)], 1.0, P(0, 4.02, 2.05), gc if not ruin else c2, "gold" if not ruin else k1, ry=a)
        for i in range(9):
            s.bx(P(0, 2.5 * (i + .5) / 9 - .05, 4.35 - i * .19), (1.1, 2.5 / 9 + .12, .26), c2, k1, ry=a)
        for sg in (1, -1):
            s.beam(P(sg * .68, .30, 4.45), P(sg * .68, 2.75, 2.75), .24, .45, c1, k1)
    if ruin:
        for q, i in enumerate(ids):
            s.plaster(i, .25, .8, 21 + q)
        R = random.Random(6)
        for k in range(9):
            a = R.uniform(0, 6.28)
            P = [(r * math.sin(a + .15 * math.sin(i * 1.3 + k)), y, r * math.cos(a + .15 * math.sin(i * 1.3 + k))) for i, (r, y) in enumerate(((1.1, 5.95), (1.66, 5.1), (1.76, 4.3), (2.02, 3.75), (2.4, 3.1), (2.55, 2.6), (3.0, 2.4), (3.05, 1.6), (3.5, 1.2), (3.6, .1)))]
            s.tube("t", P, [.05, .09, .07, .05, .03], "#6b5a45", "wood", "body", 6, sub=2)
    return s


def _hall(name, L, W, royal):
    s = Royal(name)
    s.old = .10
    T1, T2 = ("#c26a2c", "#3f6b46") if not royal else ("#c9802c", "#2f5f46")
    for e, y, h, c in ((1.55, .14, .28, WH2), (1.35, .40, .26, WH), (1.15, .62, .20, WH2), (1.0, .90, .40, WH), (1.12, 1.16, .14, WH2), (1.25, 1.32, .18, WH)):
        s.bx((0, y, 0), (L + e * 2, h, W + e * 2), c, "stone")
    F, H = 1.41, 4.3
    iw, il = W - 2.5, L - 2.8
    s.bx((0, F + H / 2, 0), (il, H, iw), WH, "stone")
    s.bx((0, F + .25, 0), (il + .2, .5, iw + .2), WH2, "stone")
    s.bx((0, F + H - .3, 0), (il + .16, .22, iw + .16), GD, "gold")
    n = max(4, round(L / 2.2))

    def col(x, z, h=H):
        s.redent([(.34, 0), (.34, .16), (.27, .24), (.30, .32), (.23, .42), (.205, h - .85), (.23, h - .80)], WH, "stone", 2, .25, (x, F, z), cap=False)
        s.lathe("t", [(.20, 0), (.24, .04), (.21, .12), (.36, .40), (.30, .52), (.38, .66), (.30, .80)], (x, F + h - .84, z), GD, "metal", "body", 12)
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        for sg in (1, -1):
            col(x, sg * W / 2)
        if 0 < i < n - 0 and abs(x + L / n / 2) < il / 2 - .7:
            for sg in (1, -1):                                # หน้าต่างซุ้มทอง
                X0, z = x + L / n / 2, sg * (iw / 2 + .03)
                s.bx((X0, F + 1.95, z), (.98, 1.9, .06), "#150d0a", "wood")
                for t in (-1, 1):
                    s.bx((X0 + t * .62, F + 1.95, z + sg * .16), (.05, 1.85, .46), RED, "wood", ry=t * sg * .55)
                    s.bx((X0 + t * .56, F + 1.95, z + sg * .06), (.14, 2.1, .14), GD, "gold")
                s.bx((X0, F + .92, z + sg * .09), (1.42, .20, .26), GD, "gold")
                s.bx((X0, F + 2.98, z + sg * .08), (1.36, .16, .22), GD, "gold")
                s.slab([(0, .72), (.06, .72), (.30, .46), (.52, .22), (.72, .10), (1.12, .01)], .12, (X0, F + 3.04, z + sg * .08), GD, "metal")
    for e in (1, -1):
        for z in ((-W / 4, W / 4) if W < 8 else (-W / 3.6, 0 - 1.05, 1.05, W / 3.6)):
            col(e * L / 2, z)
        x = e * (il / 2 + .03)
        s.bx((x, F + 1.5, 0), (.06, 2.9, 1.5), "#150d0a", "wood")
        for t in (-1, 1):
            s.bx((x + e * .30, F + 1.45, t * .92), (.68, 2.8, .07), RED, "wood", ry=t * e * .35)
            s.bx((x + e * .05, F + 1.55, t * .84), (.18, 3.1, .20), GD, "gold")
        s.slab([(0, 1.05), (.10, 1.05), (.45, .66), (.80, .32), (1.10, .14), (1.7, .01)], .18, (x + e * .08, F + 3.08, 0), GD, "metal", ry=math.pi / 2)
        for i in range(7):                                    # บันไดหน้า
            s.bx((e * (L / 2 + 1.35 + 2.0 - i * .30), F * (i + .5) / 7, 0), (.40, F / 7 + .06, 2.6), WH2, "stone")
        for t in (-1, 1):
            s.beam((e * (L / 2 + 3.45), .35, t * 1.5), (e * (L / 2 + 1.3), F + .35, t * 1.5), .28, .5, WH, "stone")
            s.lathe("t", [(.2, 0), (.26, .1), (.17, .28), (.22, .36), (.08, .7), (.001, .95)], (e * (L / 2 + 3.45), .55, t * 1.5), GD, "metal", "body", 10)
    y = F + H
    for sg in (1, -1):
        s.beam((-L / 2 - .3, y + .06, sg * W / 2), (L / 2 + .3, y + .06, sg * W / 2), .30, .26, RED, "wood")
        for i in range(n + 1):                                # คันทวย
            x = -L / 2 + L * i / n
            s.tube("t", [(x, y - .85, sg * (W / 2 + .22)), (x, y - .45, sg * (W / 2 + .30)), (x, y - .25, sg * (W / 2 + .62)), (x, y - .02, sg * (W / 2 + .95))], [.03, .07, .06, .03], GD, "metal", "body", 6, sub=3)

    def tile2(L_, W_, H_, y_, sp=.95, ax="x", x0=0, zc=0):
        s.gable_roof(L_, W_, H_, y_, x0=x0, zc=zc, ax=ax, c=1.42, gable="gold", gold=True, spire=sp, board=.22, col=T1)
        cv = s.curve(W_, H_, 1.42)
        M = (lambda a, b, h: np.array([x0 + a, y_ + h, zc + b])) if ax == "x" else (lambda a, b, h: np.array([b + zc, y_ + h, x0 + a]))
        for sg in (1, -1):                                    # ขอบกระเบื้องเขียว
            a = lambda k, dx: M(dx, sg * cv[k][0], cv[k][1] + .115)
            s.grid("t", [[a(k, dx) for dx in np.linspace(-L_ / 2 + .1, L_ / 2 - .1, 5)] for k in (7, 8)], T2, "tile", "body", 0, out=M(0, 0, -3))
            for e in (1, -1):
                s.grid("t", [[a(k, e * (L_ / 2 - .1)), a(k, e * (L_ / 2 - .62))] for k in range(1, 9)], T2, "tile", "body", 0, out=M(0, 0, -3))
    s.skirt(-L / 2 + .3, L / 2 - .3, -W * .30, W * .30, 1.55, W * .20 + 1.35, y + 1.35, y - .05, col=T1, up=.24)
    tile2(L + 1.5, W * .74, W * .40, y + 1.42)
    tile2(L * .74, W * .76, W * .42, y + 2.0)
    if royal:
        tile2(L * .48, W * .78, W * .44, y + 2.55)
        tile2(W + 3.0, W * .60, W * .46, y + 1.30, ax="z")
        for sg in (1, -1):                                    # มุขขวาง
            for x in (-W * .24, W * .24):
                col(x, sg * (W / 2 + 1.15))
        top = y + 2.55 + W * .44
        prof, r, yy = [], 1.75, top - .55
        for i in range(8):
            prof += [(r, yy), (r + .16, yy + .10), (r + .16, yy + .24), (r - .12, yy + .38), (r - .20, yy + .66)]
            for q in range(4):
                a = q * math.pi / 2
                for t in (-.52, 0, .52):
                    s.slab([(0, .15 * r), (.16 * r, .17 * r), (.36 * r, .07 * r), (.52 * r, .004)], .06, ((r + .08) * math.sin(a) + t * r * math.cos(a), yy + .24, (r + .08) * math.cos(a) - t * r * math.sin(a)), GD, "metal", ry=a)
            yy += .66
            r *= .78
        s.redent(prof, GD, "gold", 3, .15)
        s.lathe("t", [(r * 1.1, 0), (r * 1.45, .15), (r * .95, .55), (r * .55, 1.0), (r * .8, 1.15), (r * .45, 1.4), (r * .26, 3.0), (r * .4, 3.15), (r * .15, 3.5), (.004, 5.2)], (0, yy, 0), GD, "metal", "body", 16)
    return s


def r_tower():
    """หอคอยไม้ ref 495"""
    s = Royal("tower")
    t, b, h = 1.15, 1.62, 5.0
    P = lambda sx, sz, y: np.array([sx * (b + (t - b) * y / h), y, sz * (b + (t - b) * y / h)])
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, -1), (-1, 1))):
        s.log(P(sx, sz, -.2), P(sx, sz, h), .155, i)
        s.log((sx * 1.12, h, sz * 1.12), (sx * 1.12, h + 2.75, sz * 1.12), .10, i + 1)
        nx, nz = ((1, -1), (-1, -1), (-1, 1), (1, 1))[i]
        for y in (.75, 2.45, 4.2):
            A, B_ = P(sx, sz, y), P(nx, nz, y)
            d = (B_ - A) / np.linalg.norm(B_ - A)
            s.log(A - d * .3, B_ + d * .3, .095, i)
            s.tie(A, .20, d)
        for y0, y1 in ((.8, 2.4), (2.5, 4.15)):
            s.log(P(sx, sz, y0), P(nx, nz, y1), .065, i + 1, seg=6)
            s.log(P(nx, nz, y0), P(sx, sz, y1), .065, i + 2, seg=6)
    for k in range(9):
        s.log((-1.95, h + .10, -1.75 + k * .4375), (1.95, h + .10, -1.75 + k * .4375), .10, k, seg=6)
    for z in (-1.3, 1.3):
        s.log((-1.95, h - .08, z), (1.95, h - .08, z), .13, 1)
    for e in (1, -1):
        for k in range(3):
            s.log((-1.95, h + .42 + k * .32, e * 1.75), (1.95, h + .42 + k * .32, e * 1.75), .07, k, seg=6)
            if e > 0 or k == 2:
                s.log((e * 1.85, h + .42 + k * .32, -1.75), (e * 1.85, h + .42 + k * .32, 1.75), .07, k, seg=6)
        for x in (-1.85, 0, 1.85):
            s.log((x, h + .1, e * 1.75), (x, h + 1.25, e * 1.75), .075, 2, seg=6)
        for k in range(4):
            s.lathe("t", [(.36, 0), (.37, .02), (.24, .08), (.10, .12), (.09, .17), (.001, .21)], (-1.32 + k * .88, h + .72, e * 1.84), "#b98f4e", "straw", "body", 16, (0, 0, e))
    for z in np.linspace(0, 1, 13):
        s.log((-2.35 + .40 * z, .1 + (h + .3) * z, -.32), (-2.35 + .40 * z, .1 + (h + .3) * z, .32), .035, 2, seg=5)
    for sz in (1, -1):
        s.log((-2.40, -.1, sz * .32), (-1.92, h + .75, sz * .32), .055, 1, seg=6)
    s.thatch(3.9, 3.9, 1.0, h + 2.55, c=1.0)
    s.thatch(2.6, 2.3, 1.35, h + 3.35, c=1.1)
    s.flag(1.9, h + .4, 1.7, 3.0, 1)
    s.lathe("t", [(.02, .5), (.02, .2), (.16, .16), (.18, 0), (.08, -.1), (.001, -.1)], (2.1, h - 1.0, 1.0), "#3a3836", "metal", "body", 8)
    return s


def r_pali():
    """รั้วซุง 4 เมตร ref 496"""
    s = Royal("pali")
    R = random.Random(5)
    for k in range(15):
        x = -1.86 + k * .266
        s.log((x, -.3, R.uniform(-.03, .03)), (x + R.uniform(-.02, .02), 2.75 + R.uniform(-.28, .28), R.uniform(-.03, .03)), .128, k, True, 7)
    for y in (.65, 1.55, 2.35):
        for z in (.17, -.17):
            s.log((-2.05, y, z), (2.05, y, z), .075, int(y * 3), seg=6)
        for x in (-1.6, 0, 1.6):
            s.tie((x, y, .16), .17)
    for x in (-1.3, 1.3):
        s.log((x, -.2, -1.35), (x, 1.9, -.2), .09, 1, seg=6)
    for x in (-1.5, -.6, .4, 1.3):
        s.log((x, -.1, .35), (x + R.uniform(-.2, .2), 1.05, 1.15), .045, 2, True, 5)
    s.lathe("t", [(.42, 0), (.43, .02), (.28, .09), (.12, .14), (.10, .2), (.001, .24)], (.95, 1.95, .27), "#b98f4e", "straw", "body", 16, (0, 0, 1))
    return s


def r_cgate():
    """ประตูค่ายไม้ ref 497 ช่องกว้าง 5.4 เมตร"""
    s = Royal("cgate")
    for sx in (1, -1):
        for sz in (1, -1):
            s.log((sx * 3.1, -.3, sz * .95), (sx * 3.0, 6.9, sz * .9), .19, sx + sz + 2)
            s.log((sx * 4.0, -.2, sz * 1.5), (sx * 3.1, 3.2, sz * .95), .11, 1, seg=6)
        for y in (.7, 2.2, 3.9):
            s.log((sx * 3.1, y, -1.15), (sx * 3.1, y, 1.15), .10, 2, seg=6)
        for k in range(4):
            s.log((sx * (3.55 + k * .27), -.3, .1), (sx * (3.55 + k * .27), 2.9 + .2 * math.sin(k * 2.2), .1), .128, k, True, 7)
        s.torch(sx * 3.0, 2.7, 1.12)
        # บานประตูเปิดเข้าใน
        for k in range(5):
            s.bx((sx * 2.72, 1.75, -1.1 - k * .46), (.10, 3.3, .44), srgb(LG[k % 4]) * .9, "wood")
        for y in (.5, 1.75, 3.0):
            s.bx((sx * 2.64, y, -2.02), (.08, .20, 2.3), LG[1], "wood")
        s.flag(sx * 3.6, 4.1, 1.1, 3.0, sx)
    for z in (-1.0, 1.0):
        for y, r in ((3.95, .17), (4.25, .15)):
            s.log((-3.9, y, z), (3.9, y, z), r, 1)
        for x in (-3, 3):
            s.tie((x, 4.0, z + .1 * np.sign(z)), .28)
        for k in range(2):
            s.log((-3.7, 4.95 + k * .42, z * 1.35), (3.7, 4.95 + k * .42, z * 1.35), .07, k, seg=6)
        for x in np.linspace(-3.6, 3.6, 7):
            s.log((x, 4.3, z * 1.35), (x, 5.5, z * 1.35), .07, 2, seg=6)
    for k in range(17):
        s.log((-3.8 + k * .475, 4.42, -1.5), (-3.8 + k * .475, 4.42, 1.5), .10, k, seg=6)
    for x in (-2.3, 2.3):
        s.lathe("t", [(.46, 0), (.47, .02), (.30, .1), (.12, .15), (.1, .22), (.001, .26)], (x, 5.1, 1.44), "#b98f4e", "straw", "body", 16, (0, 0, 1))
    s.thatch(7.2, 4.0, 1.6, 6.75)
    return s


def r_column(name="rcol"):
    s = Royal(name)
    s.old = .95
    i = s.redent([(.55, 0), (.55, .4), (.42, .55), (.38, 1.4), (.37, 2.4), (.36, 3.4), (.44, 3.52), (.46, 3.8), (.30, 3.9)], BR, "brick", 2, .22, sub=4)
    s.plaster(i, .75, 2.2, 3)
    R = random.Random(2)
    for k in range(5):
        q = R.uniform(.12, .26)
        s.bx((R.uniform(-1, 1), q * .3, R.uniform(-1, 1)), (q * 1.6, q, q), BR, "brick", R.uniform(0, 3))
    return s


ROYAL = [(r_wall, 9000), (lambda: _ruinwall("bwall1", 1), 9000), (lambda: _ruinwall("bwall2", 4), 9000), (r_gate, 2200), (r_bgate, 3600), (lambda: _prang("prang", 0), 1300), (lambda: _prang("prangr", 1), 1300), (lambda: _chedi("chedi", 0), 2600), (lambda: _chedi("chedir", 1), 2800),
         (lambda: _hall("viharn", 16, 9, 0), 2200), (lambda: _hall("palace", 19, 9.5, 1), 1400), (r_tower, 3300), (r_pali, 7000), (r_cgate, 3600), (r_column, 7000)]
