# build_grand.py : พระราชวังกรุงศรีอยุธยา ตามภาพอ้างอิง 6 ภาพ  หน่วยเมตร หน้าอาคารหัน +Z
WT, WT2, ST = "#d9d2c3", "#c6beae", "#a59e90"
RT, OT, GT = "#822a18", "#b8681c", "#1c5233"                    # กระเบื้อง แดง ส้ม เขียว
GO = "#cf9434"
HF = math.pi / 2


class Grand(Royal):
    old = .10
    grime = seed = 0
    fine = False                                                # ลวดลายละเอียด แยกเมช ซ่อนตอนอยู่ไกล

    def add(s, *a, **k):
        Royal.add(s, *a, **k)
        s.parts[-1]["fine"] = s.fine

    def done(s, lim=1.8, rays=14, sharp=36):
        q = Royal.done(s, lim, rays, sharp)
        if s.grime:                                             # ปูนกะเทาะเห็นอิฐตรงโคน คราบน้ำไหลจากขอบบน
            P, N = q["P"], q["N"]
            k = q["K"] == KIND.index("stone")
            n1, n2 = noise3(P, .55, 7 + s.seed), noise3(P, 1.7, 8 + s.seed)
            st = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
            b = st(.10, .22, n1 * .55 + n2 * .55 + .34 - P[:, 1] * s.grime) * k
            q["C"] = q["C"] * (1 - b[:, None]) + q["C"] * srgb("#a8654c") * 1.15 * b[:, None]
            w = st(.05, .75, noise3(P * [1, .08, 1], 1.3, 9)) * .30 * k * (np.abs(N[:, 1]) < .5)
            q["C"] = np.clip(q["C"] * (1 - w[:, None] * [.75, .85, 1.0]), 0, 1)
        return q

    # ---------- หลังคา ----------
    def bands(s, P, a0, a1, S, out, c0=RT, c1=OT, c2=GT, n=8):
        """ผืนกระเบื้องสามสี P(a, t, ลอย): t 0 บน 1 ชาย"""
        def strip(x0, x1, t0, t1, col, o):
            m = max(2, int(math.ceil((t1 - t0) * n)) + 1)
            s.grid("t", [[P(x, t, o) for x in np.linspace(x0, x1, 3)] for t in np.linspace(t0, t1, m)], col, "tile", "body", 0, out=out)
        g = min(.62, S * .17, (a1 - a0) * .2)
        q = min(.30, S * .09, (a1 - a0) * .1)
        gt, qt = g / S, q / S
        strip(a0 + g + q, a1 - g - q, gt + qt, 1 - gt - qt, c0, 0)
        for x0, x1, t0, t1 in ((a0, a1, 0, gt), (a0, a1, 1 - gt, 1), (a0, a0 + g, gt, 1 - gt), (a1 - g, a1, gt, 1 - gt)):
            strip(x0, x1, t0, t1, c2, 0)
        for x0, x1, t0, t1 in ((a0 + g, a1 - g, gt, gt + qt), (a0 + g, a1 - g, 1 - gt - qt, 1 - gt), (a0 + g, a0 + g + q, gt + qt, 1 - gt - qt), (a1 - g - q, a1 - g, gt + qt, 1 - gt - qt)):
            strip(x0, x1, t0, t1, c1, 0)

    def chofa(s, p, d, k=1.0):
        """ช่อฟ้า โค้งเรียวหันออก d"""
        p, d = np.asarray(p, float), np.asarray(d, float)
        u = np.array([0, 1., 0])
        s.tube("t", [p - u * .25 * k, p + u * .25 * k + d * .10 * k, p + u * .62 * k + d * .30 * k, p + u * 1.05 * k + d * .22 * k, p + u * 1.55 * k + d * .02 * k, p + u * 2.05 * k + d * .16 * k], [.13 * k, .15 * k, .10 * k, .07 * k, .045 * k, .006], GO, "metal", "body", 7, .7, 3)

    def barge(s, Q, e, k=1.0, teeth=True, end=True):
        """ลำยองทองตามแนว Q (จุดบนลงล่าง) e = ทิศออกหน้าจั่ว"""
        Q = np.asarray(Q, float)
        e = np.asarray(e, float)
        m = len(Q)
        T = np.gradient(Q, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        N = np.cross(T, e)
        N *= np.sign(N[:, 1])[:, None] + (N[:, 1] == 0)[:, None]
        w = .15 * k * (1 + .25 * np.sin(np.linspace(0, 12, m)))[:, None]
        s.grid("t", [[Q[i] + N[i] * .10 * k + e * .06, Q[i] - N[i] * (w[i] + .10 * k) + e * .06] for i in range(m)], GO, "gold", "body", .11 * k, out=Q.mean(0) - e * 4)
        s.fine = True
        if teeth:
            for i in range(1, m - 1):
                p = Q[i] + N[i] * .08 * k
                s.tube("t", [p, p + N[i] * .16 * k + T[i] * .03, p + N[i] * .34 * k - T[i] * .10 * k], [.065 * k, .05 * k, .004], GO, "metal", "body", 4, .5)
        s.fine = False
        if end:                                                 # หางหงส์
            p, t, n = Q[-1], T[-1], np.array([0, 1., 0])
            h = t * [1, 0, 1]
            h /= np.linalg.norm(h) + 1e-9
            s.tube("t", [p - t * .15, p + h * .26 * k + n * .02, p + h * .50 * k + n * .26 * k, p + h * .46 * k + n * .62 * k, p + h * .58 * k + n * .92 * k], [.10 * k, .11 * k, .085 * k, .05 * k, .005], GO, "metal", "body", 6, .7, 3)

    def frame(s, ax, x0, zc):
        return (lambda a, b, h: np.array([x0 + a, h, zc + b])) if ax == "x" else (lambda a, b, h: np.array([zc + b, h, x0 + a]))

    def gab(s, L, W, H, y, ax="x", x0=0, zc=0, c=1.38, k=1.0, cols=(RT, OT, GT), ends=(1, -1), ped=True):
        """จั่วกระเบื้องสามสี หน้าบันทอง"""
        M = s.frame(ax, x0, zc)
        hh = lambda t: H * (1 - t) ** c
        S = sum(math.hypot(W / 2 / 20, hh(i / 20) - hh((i + 1) / 20)) for i in range(20))
        for sg in (1, -1):
            s.bands(lambda a, t, o, sg=sg: M(a, sg * W / 2 * t, y + hh(t) + o), -L / 2, L / 2, S, M(0, 0, y - 4), *cols)
            s.grid("t", [[M(a, sg * W / 2 * t, y + hh(t) - .13) for a in (-L / 2 + .05, L / 2 - .05)] for t in np.linspace(0, 1, 7)], "#6a2219", "wood", "body", 0, out=M(0, sg * W, y + H * 2))
            s.beam(M(-L / 2, sg * W / 2, y - .06), M(L / 2, sg * W / 2, y - .06), .08, .17, "#7c2a1c")
        s.bx(M(0, 0, y + H + .05), (L, .24, .26) if ax == "x" else (.26, .24, L), WT, "stone")
        for e in ends:
            d = M(e, 0, 0) - M(0, 0, 0)
            for sg in (1, -1):
                s.barge([M(e * L / 2, sg * W / 2 * t, y + hh(t) + .04) for t in np.linspace(.02, 1, 13)], d, k)
            s.chofa(M(e * (L / 2 + .02), 0, y + H + .12), d, k)
            if ped:
                a = e * (L / 2 - .34)
                hs = np.linspace(0, .97, 9)
                w = lambda h: W / 2 * (1 - h ** (1 / c)) * .96
                s.grid("t", [[M(a, w(h) * u, y + H * h) for u in np.linspace(-1, 1, 7)] for h in hs], "#7a1c14", "gold", "body", 0, out=M(a - e * 3, 0, y))
                for h in (.03, .30):
                    s.beam(M(a + e * .06, -w(h), y + H * h), M(a + e * .06, w(h), y + H * h), .12, .16, GO, "gold")
                s.fine = True
                for sg in (1, -1):                              # กนกม้วน
                    for d0, h0, r in ((.12, .52, .17), (.27, .42, .16), (.45, .13, .15), (.64, .06, .10), (.22, .15, .15), (.10, .78, .09), (.10, .34, .10)):
                        o = np.array([W / 2 * d0, H * h0])
                        R_ = r * min(H, W / 2) * .72
                        Q = [o + R_ * (1 - t * .86) * np.array([math.cos(t * 7.2 - .6), math.sin(t * 7.2 - .6)]) for t in np.linspace(0, 1, 9)]
                        s.tube("t", [M(a + e * .06, sg * p[0], y + max(.06, min(p[1], H * max(0, 1 - max(0, p[0]) / (W / 2 * .95)) ** c * .95))) for p in Q], [.06 * k, .055 * k, .04 * k, .025 * k, .035 * k], GO, "metal", "body", 4, .6)
                s.fine = False
                s.tube("t", [M(a + e * .08, 0, y + H * .06), M(a + e * .12, 0, y + H * .34), M(a + e * .08, 0, y + H * .84)], [.08 * k, .20 * k, .01], GO, "metal", "body", 8, .5, 4)
                s.fine = True
                for u in np.linspace(-.8, .8, max(3, int(W))):  # กระจังฐาน
                    s.slab([(0, .16 * k), (.14 * k, .17 * k), (.30 * k, .08 * k), (.44 * k, .005)], .06, M(a + e * .10, w(.03) * u, y + H * .05), GO, "metal", ry=0 if ax == "z" else HF)

                s.fine = False
    def lean(s, L, b0, y0, b1, y1, ax="x", x0=0, zc=0, k=1.0, cols=(RT, OT, GT), sides=(1, -1), cap=.95, ends=(1, -1)):
        """ตับหลังคาชั้นล่างสองข้าง จาก (b0, y0) ลงถึง (b1, y1)"""
        M = s.frame(ax, x0, zc)
        f = lambda t: (b0 + (b1 - b0) * t, y0 + (y1 - y0) * t ** .86)
        S = math.hypot(b1 - b0, y1 - y0)
        for sg in sides:
            P = lambda a, t, o, sg=sg: M(a, sg * f(t)[0], f(t)[1] + o)
            s.bands(P, -L / 2, L / 2, S, M(0, 0, y1 - 5), *cols, n=4)
            s.grid("t", [[P(a, t, -.12) for a in (-L / 2 + .04, L / 2 - .04)] for t in (0, .5, 1)], "#6a2219", "wood", "body", 0, out=M(0, sg * b1 * 1.5, y0 + 6))
            s.beam(P(-L / 2, 1, -.05), P(L / 2, 1, -.05), .08, .17, "#7c2a1c")
            for e in ends:
                d = M(e, 0, 0) - M(0, 0, 0)
                s.barge([P(e * L / 2, t, .04) for t in np.linspace(0, 1, 6)], d, k * .85)
                s.grid("t", [[P(e * (L / 2 - .08), t, -.02), P(e * (L / 2 - .08), t, -cap)] for t in (0, .5, 1)], "#8a2a1c", "wood", "body", 0, out=M(0, sg * b0, y0))

    def nave(s, Ls, W, y, ax="x", x0=0, zc=0, step=.85, k=1.0, cols=(RT, OT, GT), H=None, ped=True):
        """หลังคาซ้อนตับซ้อนชั้น Ls = ความยาวจากชั้นนอกต่ำสุดไปชั้นในสูงสุด, W = ครึ่งกว้างถึงชายคา"""
        H = H or W * .80
        for i, L in enumerate(Ls):
            u = y + i * step
            kk = k * (1 + .05 * i)
            s.lean(L, W * .73, u + W * .21, W, u, ax, x0, zc, kk, cols)
            s.lean(L, W * .50, u + W * .50, W * .76, u + W * .235, ax, x0, zc, kk, cols)
            s.gab(L, W * 1.08, H, u + W * .52, ax, x0, zc, k=kk, cols=cols, ped=ped and i == 0)
        return y + (len(Ls) - 1) * step + W * .52 + H

    # ---------- ส่วนประกอบ ----------
    def balus(s, a, b, y, h=.92, col=WT, end=True, gap=.36):
        """ลูกกรงปูน"""
        a, b = np.array([a[0], y, a[1]], float), np.array([b[0], y, b[1]], float)
        L = np.linalg.norm(b - a)
        ry = math.atan2(-(b - a)[2], (b - a)[0])
        m = (a + b) / 2
        s.bx(m + [0, .09, 0], (L, .18, .34), col, "stone", ry)
        s.bx(m + [0, h - .07, 0], (L, .15, .34), col, "stone", ry)
        n = max(1, round(L / 2.6))
        for i in range(n + 1):
            if not end and i in (0, n):
                continue
            p = a + (b - a) * i / n
            s.bx(p + [0, h * .55, 0], (.36, h * 1.1, .42), col, "stone", ry)
            s.lathe("t", [(.24, 0), (.27, .06), (.15, .13), (.19, .22), (.13, .34), (.001, .48)], p + [0, h * 1.1, 0], col, "stone", "body", 8)
        g = max(1, int(L / gap))
        s.fine = True
        for i in range(g):
            p = a + (b - a) * (i + .5) / g
            s.lathe("t", [(.055, .0), (.085, .16), (.045, .40), (.07, .56)], p + [0, .18, 0], col, "stone", "body", 5)

        s.fine = False
    def steps(s, P, F, w, ry, n=8, run=.32, col=WT2):
        """บันไดขึ้นทาง -z ท้องถิ่น P(x,y,z) จากแนว z=0 ออกไป +z"""
        for i in range(n):
            s.bx(P(0, F * (n - i - .5) / n / 1 - F / n * .5 + F / n * .5, run * (i + .5)), (w, F / n + .06, run + .04), col, "stone", ry)
        for sg in (1, -1):
            s.beam(P(sg * (w / 2 + .2), F + .30, -.1), P(sg * (w / 2 + .2), .34, run * n + .1), .34, .72, WT, "stone")
            s.bx(P(sg * (w / 2 + .2), .55, run * n + .28), (.46, 1.1, .46), WT, "stone", ry)
            s.lathe("t", [(.24, 0), (.28, .08), (.15, .16), (.20, .28), (.12, .46), (.001, .66)], P(sg * (w / 2 + .2), 1.1, run * n + .28), WT, "stone", "body", 8)

    def win(s, p, ry, h=2.1, w=1.05, spire=1):
        """หน้าต่างซุ้มทอง: spire 1 ทรงมณฑป 0 ทรงบันแถลง"""
        c, d = math.cos(ry), math.sin(ry)
        p = np.asarray(p, float)
        P = lambda x, y, z: p + [x * c + z * d, y, -x * d + z * c]
        s.bx(P(0, h / 2, .02), (w, h, .08), "#120c09", "wood", ry)
        for t in (-1, 1):
            s.bx(P(t * (w / 2 + .10), h / 2, .10), (.20, h + .1, .24), GO, "gold", ry)
            s.bx(P(t * w * .30, h / 2, .07), (w * .36, h * .96, .05), "#3a2114", "wood", ry)
        s.bx(P(0, -.12, .16), (w + .62, .24, .36), GO, "gold", ry)
        s.bx(P(0, -.32, .13), (w + .40, .18, .28), GO, "gold", ry)
        s.bx(P(0, h + .08, .13), (w + .56, .18, .30), GO, "gold", ry)
        if spire:
            y, r = h + .16, w * .62
            for i in range(4):
                s.slab([(0, r), (.10, r * 1.06), (.16, r * .92), (.30, r * .72)], .30 - i * .05, P(0, y, .12), GO, "metal", ry=ry)
                y += .30
                r *= .70
            s.slab([(0, r), (.3, r * .5), (1.0, .004)], .10, P(0, y, .12), GO, "metal", ry=ry)
        else:
            s.slab([(0, w * .80), (.08, w * .82), (.32, w * .50), (.60, w * .22), (.86, w * .08), (1.25, .004)], .20, P(0, h + .16, .12), GO, "metal", ry=ry)
            s.slab([(0, w * .52), (.2, w * .34), (.42, w * .12), (.55, .004)], .26, P(0, h + .20, .12), "#8a2a1c", "gold", ry=ry)

    def pillar(s, x, z, y, h, r=.34, gold=False, n=2):
        c, k = (GO, "gold") if gold else (WT, "stone")
        s.redent([(r * 1.5, 0), (r * 1.5, .22), (r * 1.2, .34), (r * 1.3, .46), (r, .60), (r * .9, h - .95), (r * 1.0, h - .9)], c, k, n, .22, (x, y, z), cap=False)
        s.lathe("t", [(r * .9, 0), (r * 1.1, .05), (r * .95, .14), (r * 1.55, .46), (r * 1.3, .60), (r * 1.65, .78), (r * 1.3, .95)], (x, y + h - .95, z), GO, "metal", "body", 10)

    def bracket(s, p, d, k=1.0):
        """คันทวย"""
        p, d = np.asarray(p, float), np.asarray(d, float)
        u = np.array([0, 1., 0])
        s.fine = True
        s.tube("t", [p - u * 1.15 * k, p - u * .75 * k + d * .12 * k, p - u * .45 * k + d * .50 * k, p - u * .05 + d * .95 * k], [.03, .09 * k, .075 * k, .03], GO, "metal", "body", 5, .7, 2)
        s.fine = False

    def tier(s, r, y, h, r2, col, kind, n=4, st_=.10, fix=5, k=1.0, gold=GO):
        """ชั้นยอดปราสาทย่อมุม: เชิงทอง ลาดกระเบื้อง กระจังรอบ"""
        s.redent([(r * .97, y), (r * 1.06, y + h * .10), (r * 1.06, y + h * .26), (r * .99, y + h * .32)], gold, "gold", n, st_, cap=False)
        s.redent([(r * .99, y + h * .32), (r * .90, y + h * .44), ((r * .9 + r2) / 2, y + h * .72), (r2 * .97, y + h)], col, kind, n, st_)
        for q in range(4):
            a = q * HF
            for t in np.linspace(-.62, .62, fix):
                w = r * (.15 if abs(t) > .01 else .24)
                z = r * (1.05 if abs(t) < .55 else .96)
                s.slab([(0, w), (w * .9, w * 1.05), (w * 2.0, w * .5), (w * 3.1, .004)], .09 * k, (z * math.sin(a) + t * r * math.cos(a), y + h * .28, z * math.cos(a) - t * r * math.sin(a)), gold, "metal", ry=a)
            a += HF / 2                                         # นาคปักมุม
            o = np.array([math.sin(a), 0, math.cos(a)])
            p = o * r * 1.12 + [0, y + h * .25, 0]
            s.tube("t", [p, p + o * .16 * r * .5 + [0, h * .22, 0], p + o * .05 * r + [0, h * .62, 0]], [.10 * k, .075 * k, .004], gold, "metal", "body", 5, .7, 2)

    def needle(s, r, y, H):
        """บัวกลุ่ม ปลียอด เม็ดน้ำค้าง"""
        pr = [(r * 1.15, 0), (r * 1.35, .03), (r * 1.1, .08), (r * .92, .16), (r * 1.0, .18)]
        for i in range(6):
            q, u = r * (.92 - i * .10), .19 + i * .035
            pr += [(q * .82, u), (q, u + .012), (q * .98, u + .024), (q * .80, u + .034)]
        pr += [(r * .34, .42), (r * .24, .62), (r * .12, .84), (r * .20, .855), (r * .20, .875), (r * .07, .89), (.004, 1.0)]
        s.lathe("t", [(a, b * H) for a, b in pr], (0, y, 0), GO, "metal", "body", 16)


def k_wall(v=0):
    """กำแพงวังปูนขาว 6 เมตร มีเชิงเทินเดินได้ ใบเสมาสองแนว"""
    s = Grand("kwall" + str(v or ""))
    s.seed = v * 5
    s.grime = .34
    H, D = 4.7, 2.6
    for sg in (1, -1):
        G = [[(x, y, sg * (D / 2 + .22 * (1 - y / H))) for x in np.linspace(-3, 3, 21)] for y in np.linspace(-.2, H, 16)]
        s.grid("t", G, WT, "stone", "body", 0, out=(0, 2, 0))
        s.bx((0, H + .02, sg * D / 2), (6, .20, .30), WT2, "stone")
        s.bx((0, H + .20, sg * (D / 2 - .02)), (6, .16, .46), WT, "stone")
        s.bx((0, H + .55, sg * (D / 2 - .08)), (6, .60, .42), WT, "stone")
        for k in range(5):
            s.merlon(-2.4 + k * 1.2, H + .76, sg * (D / 2 - .08), .98, .42, WT)
            s.bx((-2.4 + k * 1.2, H + .55, sg * (D / 2 + .14)), (.12, .26, .05), "#1d1714", "stone")
    s.bx((0, H + .10, 0), (6, .22, D - .3), "#a08c78", "brick")
    s.bx((0, .12, 0), (6, .5, D + .75), ST, "stone")
    return s


def k_gate():
    """ประตูพระราชวังยอดปรางค์มณฑป สูง 24 เมตร ช่องกว้าง 5"""
    s = Grand("kgate")
    s.grime = .26
    B, D, H = 11.0, 8.4, 8.6
    s.archwall(B, H, 5.0, 6.6, D, (0, 0, 0), WT, "stone", 3.9, y0=0)
    for sx in (1, -1):
        for y, h, e, c in ((.25, .5, 1.0, ST), (.66, .36, .75, WT2), (.98, .30, .45, WT), (1.2, .16, .6, WT2)):
            s.bx((sx * (B / 2 - 1.45), y, 0), (2.9 + e, h, D + e), c, "stone")
        for sz in (1, -1):
            for xx, zz in ((B / 2 - .25, D / 2 - .25), (B / 2 - 1.15, D / 2 + .02), (B / 2 + .02, D / 2 - 1.15), (B / 2 - 2.55, D / 2 + .05)):
                h0 = H - 1.3
                s.bx((sx * xx, 1.2 + h0 / 2, sz * zz), (.74, h0, .74), WT, "stone")
                s.lathe("t", [(.44, 0), (.52, .10), (.44, .22), (.60, .55), (.50, .70), (.66, .98), (.54, 1.15)], (sx * xx, H - 1.25, sz * zz), GO, "metal", "body", 8)
                s.slab([(0, .46), (.30, .42), (.62, .22), (.95, .01)], .82, (sx * xx, 1.28, sz * zz), GO, "metal")
        s.win((sx * (B / 2 + .02), 3.2, 0), sx * HF, 2.2, 1.2, 0)
    a = lambda y: 2.5 if y <= 3.9 else 2.5 * max(0, 1 - ((y - 3.9) / 2.7) ** 1.9)
    ys = list(np.linspace(.3, 3.9, 6)) + list(np.linspace(4.05, 6.6, 12))
    for zz in (1, -1):
        z = zz * (D / 2 + .10)
        for sg in (1, -1):
            for o, r, c, k in ((.14, .14, WT2, "stone"), (.40, .10, GO, "metal")):
                s.tube("t", [(sg * (a(y) + o), y + o * max(0, (y - 3.9) / 2.7), z) for y in ys], r, c, k, "body", 7)
            s.fine = True
            for i in range(7, len(ys)):                          # ลายปูนปั้นมุมซุ้ม
                y = ys[i]
                p = np.array([sg * (a(y) + .55), y + .55 * (y - 3.9) / 2.7, z])
                s.tube("t", [p, p + [sg * .16, .18, 0], p + [sg * .05, .44, 0]], [.09, .07, .004], GO, "metal", "body", 5, .6)
            s.fine = False
            for d0, h0, r in ((1.9, 6.4, .42), (1.15, 7.0, .34), (2.35, 5.6, .32), (.45, 7.25, .26), (2.45, 6.9, .28)):
                s.tube("t", [(sg * (d0 + r * (1 - t * .85) * math.cos(t * 7.4)), h0 + r * (1 - t * .85) * math.sin(t * 7.4), z - zz * .02) for t in np.linspace(0, 1, 13)], [.06, .055, .04, .025, .04], WT2, "stone", "body", 5)
            s.bx((sg * 2.42, 2.5, zz * 1.7), (.16, 4.9, 2.5), "#6b3a20", "wood")           # บานไม้เปิดค้าง
            for yy in (.7, 1.9, 3.1, 4.3):
                s.bx((sg * 2.31, yy, zz * 1.7), (.06, .16, 2.4), "#3a3430", "metal")
                for q in (-.9, -.3, .3, .9):
                    s.lathe("t", [(.07, 0), (.05, .04), (.001, .07)], (sg * 2.28, yy, zz * 1.7 + q), "#8a7a5a", "metal", "body", 6, (-sg, 0, 0))
        s.slab([(0, .34), (.35, .42), (.7, .24), (1.15, .08), (1.6, .01)], .18, (0, 6.75, z), GO, "metal")
    for y, h, e, c, k in ((H + .10, .20, .7, WT2, "stone"), (H + .32, .26, 1.1, GO, "gold"), (H + .56, .24, 1.5, WT, "stone")):
        s.bx((0, y, 0), (B + e, h, D + e), c, k)
    n = 6                                                       # ชั้นยอดขาวกรอบทอง
    y, rx, rz = H + .68, (B + 1.3) / 2, (D + 1.3) / 2
    for i in range(n):
        f = .80
        h = 1.30 - i * .06
        o = s.foot(3, .10)
        kx, kz = rx, rz
        for (r0, y0), (r1, y1), c, k in (((1.0, 0), (1.03, .10), GO, "gold"), ((1.03, .10), (1.03, .24), GO, "gold"), ((1.02, .24), (.90, .40), WT2, "stone"), ((.90, .40), (f * .98, h * .82), WT, "stone"), ((f * .98, h * .82), (f * .98, h), WT2, "stone")):
            s.redent([(r0, y + y0), (r1, y + y1)], c, k, 3, .10, sx=kx, sz=kz, cap=False)
        for q in range(4):
            aa = q * HF
            wd, dp = (kx, kz) if q % 2 == 0 else (kz, kx)
            m = 7 if i < 3 else 5
            for t in np.linspace(-.80, .80, m):
                w = (.42 if abs(t) < .01 else .22) * (1 - i * .10)
                z = dp * (1.03 if abs(t) < .75 else .95)
                s.slab([(0, w), (w * .8, w * 1.05), (w * 1.8, w * .52), (w * 2.7, .004)], .12, (z * math.sin(aa) + t * wd * math.cos(aa), y + .22, z * math.cos(aa) - t * wd * math.sin(aa)), GO, "metal", ry=aa)
        for sx in (1, -1):
            for sz in (1, -1):
                p = np.array([sx * kx * .93, y + .20, sz * kz * .93])
                d = np.array([sx * .7, 0, sz * .7])
                s.tube("t", [p, p + d * .30 + [0, .30, 0], p + d * .12 + [0, .95, 0]], [.13, .09, .004], GO, "metal", "body", 6, .7, 2)
        y += h
        rx, rz = rx * f, rz * f
        rz = rz + (rx - rz) * .28
    s.redent([(rx, y), (rx * .92, y + .25), (rx * .80, y + .35), (rx * .62, y + 1.6), (rx * .50, y + 2.3)], WT, "stone", 3, .13)
    s.needle(rx * .52, y + 2.2, 6.2)
    return s


def k_fort():
    """ป้อมแปดเหลี่ยม"""
    s = Grand("kfort")
    s.grime = .30
    pr = [(6.9, -.6), (6.9, .9), (6.55, 1.0)]
    s.lathe("t", pr, (0, 0, 0), "#8d8578", "brick", "body", 8)
    ring = lambda r, y0, y1, c, m=5: [s.grid("t", [[(r(y) * math.sin(b) , y, r(y) * math.cos(b)) for b in (0,)] * 1 for y in (y0, y1)], c, "stone") if 0 else None]
    R0 = lambda y: 6.45 - .06 * y
    for q in range(8):
        a0, a1 = q * math.pi / 4, (q + 1) * math.pi / 4
        for y0, y1 in ((1.0, 5.2), (5.5, 9.4)):
            G = [[np.array([R0(y) * (math.sin(a0) * (1 - u) + math.sin(a1) * u), y, R0(y) * (math.cos(a0) * (1 - u) + math.cos(a1) * u)]) for u in np.linspace(0, 1, 7)] for y in np.linspace(y0, y1, 7)]
            s.grid("t", G, WT, "stone", "body", 0, out=(0, 4, 0))
        am = (a0 + a1) / 2
        r = R0(6.6) * math.cos(math.pi / 8)
        p = np.array([r * math.sin(am), 6.3, r * math.cos(am)])
        s.slab([(0, .42), (1.05, .42), (1.35, .26), (1.62, .01)], .10, p, "#14100d", "stone", ry=am)
        s.slab([(-.12, .60), (.0, .60), (1.12, .58), (1.50, .36), (1.88, .01)], .05, p * [.995, 1, .995], WT2, "stone", ry=am)
    for y, h, r in ((5.35, .34, 6.42), (9.5, .24, 6.15), (9.75, .28, 6.45), (10.05, .34, 6.2)):
        s.lathe("t", [(r - .12, -h / 2), (r, -h / 4), (r, h / 4), (r - .12, h / 2)], (0, y, 0), WT2, "stone", "body", 8)
    s.lathe("t", [(6.15, 10.0), (6.15, 10.9), (5.55, 10.9), (5.55, 10.05), (.01, 10.05)], (0, 0, 0), WT, "stone", "body", 8)
    s.lathe("t", [(5.5, 10.1), (.01, 10.12)], (0, 0, 0), "#a08c78", "brick", "body", 8)
    for q in range(8):
        a0, a1 = q * math.pi / 4, (q + 1) * math.pi / 4
        for u in (.18, .5, .82):
            v = np.array([math.sin(a0) * (1 - u) + math.sin(a1) * u, 0, math.cos(a0) * (1 - u) + math.cos(a1) * u]) * 5.85
            s.bx(v + [0, 11.45, 0], (.98, 1.15, .62), WT, "stone", (a0 + a1) / 2)
            s.bx(v + [0, 12.07, 0], (1.08, .12, .72), WT2, "stone", (a0 + a1) / 2)
    return s


def k_chedi():
    """เจดีย์ทรงลังกาวัดพระศรีสรรเพชญ์ มีมุขบันไดสี่ทิศ สูง 31 เมตร"""
    s = Grand("kchedi")
    s.old = .16
    for r, h, y in ((8.3, .9, -.3), (7.9, .9, .6)):               # ฐานไพทีอิฐ
        s.redent([(r, y), (r, y + h * .8), (r + .12, y + h * .86), (r + .12, y + h)], "#a85a40", "brick", 4, .13)
    F = 1.5
    pr, y, r = [], F, 5.7
    for i in range(6):                                          # ฐานกลมซ้อน
        h = .92 - i * .05
        pr += [(r, y), (r, y + h * .62), (r + .10, y + h * .70), (r + .10, y + h * .86), (r - .10, y + h * .94), (r - .34, y + h)]
        y += h
        r -= .36
    for i in range(4):                                          # มาลัยเถา
        pr += [(r + .16, y + .10), (r + .20, y + .24), (r + .02, y + .38)]
        y += .40
        r -= .13
    bell = [(r + .22, 0), (r + .26, .14), (r + .04, .34), (r - .06, .7), (r - .10, 1.6), (r - .12, 2.6), (r - .20, 3.5), (r - .44, 4.25), (r - .86, 4.80), (r - 1.45, 5.12), (r - 1.9, 5.22)]
    s.lathe("t", pr + [(a, y + b) for a, b in bell], (0, 0, 0), WT, "stone", "body", 40)
    y += 5.1
    s.redent([(1.75, y), (1.98, y + .16), (1.98, y + .36), (1.72, y + .46), (1.72, y + 1.10), (2.0, y + 1.22), (2.0, y + 1.44), (1.5, y + 1.54)], WT2, "stone", 2, .16)
    y += 1.5
    s.lathe("t", [(.95, 0), (.95, 1.0)], (0, y, 0), WT, "stone", "body", 16)
    for i in range(12):
        a = i * math.pi / 6
        s.lathe("t", [(.12, 0), (.11, .9)], (1.22 * math.sin(a), y, 1.22 * math.cos(a)), WT, "stone", "body", 6)
    y += .9
    q = [(1.45, 0), (1.62, .12), (1.62, .28), (1.40, .38)]
    n = 24
    for i in range(n):
        k = 1.38 * (1 - i / (n + 1.5))
        u = .38 + i * .40
        q += [(k * .86, u), (k, u + .10), (k, u + .24), (k * .86, u + .36)]
    q += [(.10, .38 + n * .40), (.07, .38 + n * .4 + .7)]
    s.lathe("t", q, (0, y, 0), WT, "stone", "body", 20)
    y += .38 + n * .4 + .6
    s.lathe("t", [(.06, 0), (.19, .14), (.17, .30), (.05, .46), (.03, 1.5), (.001, 1.7)], (0, y, 0), GO, "metal", "body", 8)
    for q4 in range(4):                                         # มุขทิศ
        a = q4 * HF
        c, d = math.cos(a), math.sin(a)
        P = lambda x, yy, z: (x * c + z * d, yy, -x * d + z * c)
        zf, yb = 5.75, 5.4
        s.bx(P(0, (yb + F) / 2, 4.6), (3.3, yb - F, 2.5), WT, "stone", a)
        s.bx(P(0, yb + 1.55, 4.35), (2.9, 3.1, 2.6), WT, "stone", a)
        s.slab([(0, .62), (1.55, .62), (2.0, .42), (2.45, .01)], .12, P(0, yb + .05, zf - .08), "#1a1310", "stone", ry=a)
        for sx in (1, -1):
            s.bx(P(sx * 1.12, yb + 1.4, zf - .05), (.44, 2.8, .36), WT2, "stone", a)
        for w, h, zz, yy in ((1.95, 2.0, zf + .02, yb + 2.85), (1.55, 1.55, zf + .20, yb + 2.75)):
            s.slab([(0, w), (.14, w), (h * .32, w * .66), (h * .62, w * .32), (h * .84, w * .12), (h, .01)], .34, P(0, yy, zz), WT2, "stone", ry=a)
        s.bx(P(0, yb + 3.2, 4.2), (3.3, .28, 2.9), WT2, "stone", a)
        u = yb + 3.3                                            # เจดีย์เล็กบนมุข
        s.redent([(.95, u), (.95, u + .3), (.75, u + .4), (.70, u + .9)], WT, "stone", 2, .18, P(0, 0, 4.1))
        s.lathe("t", [(.72, 0), (.78, .1), (.62, .25), (.56, .8), (.36, 1.15), (.24, 1.2), (.30, 1.3)] + [e for i in range(7) for e in ((.27 - i * .034, 1.35 + i * .2), (.30 - i * .036, 1.42 + i * .2), (.25 - i * .034, 1.52 + i * .2))] + [(.03, 2.9), (.001, 3.5)], P(0, u + .85, 4.1), WT, "stone", "body", 14)
        n2 = 15
        for i in range(n2):
            s.bx(P(0, F + (yb - F) * (n2 - i - .5) / n2, zf + .14 + i * .22), (1.7, (yb - F) / n2 + .10, .30), WT2, "stone", a)
        for sx in (1, -1):
            s.beam(P(sx * 1.12, yb + .15, zf + .05), P(sx * 1.12, F + .25, zf + 3.5), .46, .80, WT, "stone")
            s.bx(P(sx * 1.12, F + .35, zf + 3.6), (.6, .8, .5), WT, "stone", a)
        for i in range(5):
            s.bx(P(0, F - .3 * (i + .5), 8.35 + i * .30), (2.6, .34, .34), "#a85a40", "brick", a)
    return s


def _hallwalls(s, L, W, F, H, ax, nwin, wh=2.3, spire=1, skip=0):
    """ผนังขาวเสาอิงซุ้มหน้าต่างทองสองข้าง"""
    M = s.frame(ax, 0, 0)
    for sg in (1, -1):
        for i in range(nwin):
            u = -L / 2 + L * (i + .5) / nwin
            if abs(u) < skip:
                continue
            ry = (0 if sg > 0 else math.pi) if ax == "x" else sg * HF
            s.win(M(u, sg * (W / 2 + .02), F + 1.35), ry, wh, 1.12, spire)
        for i in range(nwin + 1):
            u = -L / 2 + L * i / nwin
            if abs(u) < skip:
                continue
            sz = (.42, H, .30)
            s.bx(M(u, sg * (W / 2 + .10), F + H / 2), sz if ax == "x" else sz[::-1], WT, "stone")
            s.bracket(M(u, sg * (W / 2 + .24), F + H - .05), M(0, sg, 0) - M(0, 0, 0), 1.15)


def k_wihan():
    """พระวิหารหลวงยาว 36 เมตร หลังคาสามซ้อนสามตับ"""
    s = Grand("kwihan")
    s.old = .06
    L, W, F, H = 27.0, 10.4, 2.0, 6.4
    for e, y, h, c in ((4.6, .25, .7, ST), (4.3, .78, .40, WT2), (4.0, 1.18, .44, WT), (4.15, 1.50, .20, WT2), (4.3, 1.80, .42, WT)):
        s.bx((0, y, 0), (L + 6 + e * 2 - 2, h, W + e * 2 - 2.0), c, "stone")
    hx, hz = (L + 6 + 8.6 - 2) / 2 - .2, (W + 8.6 - 2) / 2 - .2
    s.bx((0, F + .02, 0), (hx * 2, .06, hz * 2), "#b5aa98", "brick")
    s.bx((0, F + .45, 0), (L + 2.2, .9, W + 1.2), WT2, "stone")
    s.bx((0, F + H / 2, 0), (L, H, W), WT, "stone")
    s.bx((0, F + H - .22, 0), (L + .3, .34, W + .3), GO, "gold")
    _hallwalls(s, L, W, F, H, "x", 9, 2.4, 0)
    for e in (1, -1):
        for z in (-W / 2 + .3, -W / 6, W / 6, W / 2 - .3):       # เสามุขหน้า
            s.pillar(e * (L / 2 + 5.0), z, F, H - 1.0, .40)
        for z in (-W / 2 + .3, W / 2 - .3):
            s.pillar(e * (L / 2 + 2.6), z, F, H - .6, .36)
        for z, k in ((0, 1), (-W / 3.1, 0), (W / 3.1, 0)):        # ประตูซุ้ม
            s.win((e * (L / 2 + .03), F + .28, z), e * HF, 3.6 if k else 2.9, 1.7 if k else 1.25, k)
        P = lambda x, y, z, e=e: (e * (hx + z), y, -e * x)
        s.steps(P, F, 3.4, e * HF, 9)
        for z in (-hz + .2, hz - .2):
            Pz = lambda x, y, q, e=e, z=z: (e * (L / 2 + 1.6) + (x if z > 0 else -x), y, z + (.2 + q) * np.sign(z))
            s.steps(Pz, F, 2.2, 0 if z > 0 else math.pi, 9)
        for z0, z1 in ((-hz, -2.3), (2.3, hz)):
            s.balus((e * hx, z0), (e * hx, z1), F)
        G = [[np.array([e * (L / 2 + 3.2 + 3.6 * v), F + H + 1.15 - 2.15 * v ** .86, (W / 2 + 1.0) * u]) for u in (-1, -.5, 0, .5, 1)] for v in (0, .5, 1)]
        PP = lambda a, t, o, e=e: np.array([e * (L / 2 + 3.0 + 3.7 * t), F + H + 1.2 - 2.2 * t ** .86 + o, a])
        s.bands(PP, -(W / 2 + 1.1), W / 2 + 1.1, 4.2, (e * L / 2, 0, 0), n=4)
        s.grid("t", [[PP(a, t, -.12) for a in (-W / 2 - 1.1, W / 2 + 1.1)] for t in (0, .5, 1)], "#6a2219", "wood", "body", 0, out=(e * L, 30, 0))
        s.beam(PP(-W / 2 - 1.1, 1, -.05), PP(W / 2 + 1.1, 1, -.05), .08, .17, "#7c2a1c")
        for sg in (1, -1):
            s.barge([PP(sg * (W / 2 + 1.1), t, .04) for t in np.linspace(0, 1, 7)], (0, 0, sg), .9)
    for sg in (1, -1):
        x1 = L / 2 + 1.6
        for a, b in ((-hx, -x1 - 1.5), (-x1 + 1.5, x1 - 1.5), (x1 + 1.5, hx)):
            s.balus((a, sg * hz), (b, sg * hz), F)
    s.nave([L + 7.4, L + 3.6, L - .6], W / 2 + 1.75, F + H - .55, step=1.0, k=1.15)
    return s


def k_prasat():
    """พระมหาปราสาทจัตุรมุข ยอดมณฑปสูง 45 เมตร"""
    s = Grand("kprasat")
    s.old = .06
    F, H, A, B = 2.4, 6.8, 15.5, 9.6                            # A = ครึ่งยาวแขน B = กว้างผนัง
    T1, T2 = A + 5.4, B / 2 + 4.2                               # ฐานไพทีรูปกากบาท
    for e, y, h, c in ((.6, .30, .8, ST), (.3, .90, .42, WT2), (0, 1.34, .50, WT), (.15, 1.72, .24, WT2), (.3, 2.12, .56, WT)):
        s.bx((0, y, 0), ((T1 + e) * 2, h, (T2 + e) * 2), c, "stone")
        s.bx((0, y + .004, 0), ((T2 + e) * 2, h, (T1 + e) * 2), c, "stone")
    for a, b in ((T1, T2), (T2, T1)):
        s.bx((0, F + .02 + (.004 if a > b else 0), 0), (a * 2 + .3, .06, b * 2 + .3), "#b9ae9b", "brick")
    for ax in ("x", "z"):
        M = s.frame(ax, 0, 0)
        S3 = lambda a, h, b: (a, h, b) if ax == "x" else (b, h, a)
        s.bx((0, F + .55, 0), S3(A * 2 + 1.0, 1.1, B + 1.0), WT2, "stone")
        s.bx((0, F + 1.0, 0), S3(A * 2 + .7, .5, B + .7), WT, "stone")
        s.bx((0, F + H / 2, 0), S3(A * 2, H, B), WT, "stone")
        s.bx((0, F + H - .2, 0), S3(A * 2 + .3, .36, B + .3), GO, "gold")
        n = 8
        _hallwalls(s, A * 2 - .6, B, F, H, ax, n, 2.6, 1, B / 2 + .9)
        top = s.nave([A * 2 + 3.4, A * 2 - 3.6, A * 2 - 10.0], B / 2 + 1.75, F + H - .55, ax, step=1.05, k=1.2, H=5.4)
        for e in (1, -1):                                       # มุขเด็จ
            d = M(e, 0, 0) - M(0, 0, 0)
            ry = (e * HF) if ax == "x" else (0 if e > 0 else math.pi)
            for z in (-B / 3.3, B / 3.3):
                s.win(M(e * (A + .03), z, F + 1.35), ry, 2.6, 1.05, 1)
            s.win(M(e * (A + .03), 0, F + .9), ry, 3.5, 1.7, 0)
            for a in (A + 1.2, A + 3.5):
                for z in (-2.05, 2.05):
                    s.pillar(*M(e * a, z, 0)[[0, 2]], F, 4.9, .30, True)
            s.bx(M(e * (A + 2.2), 0, F + .25), S3(3.6, .5, 5.2), WT, "stone")
            for z in (-2.05, 2.05):
                s.beam(M(e * A, z, F + 4.95), M(e * (A + 3.8), z, F + 4.95), .32, .34, "#8a2a1c")
            s.beam(M(e * (A + 3.5), -2.2, F + 4.95), M(e * (A + 3.5), 2.2, F + 4.95), .32, .34, "#8a2a1c")
            s.lean(4.6, 1.9, F + 6.35, 3.3, F + 5.0, ax, e * (A + 2.3), 0, .85, ends=(e,))
            s.gab(4.6, 4.3, 2.7, F + 6.3, ax, e * (A + 2.3), 0, k=.9, ends=(e,))
            P = lambda x, y, z, e=e, M=M: tuple(M(e * (T1 + .2 + z), x * (1 if ax == "z" else -1) * e, y))
            s.steps(P, F, 4.4, ry, 10)
            for z0, z1 in ((-T2, -2.9), (2.9, T2)):
                s.balus(M(e * T1, z0, 0)[[0, 2]], M(e * T1, z1, 0)[[0, 2]], F)
            for sg in (1, -1):
                s.balus(M(e * T2, sg * T2, 0)[[0, 2]], M(e * T1, sg * T2, 0)[[0, 2]], F, end=False)
                p = M(e * (T1 - 1.0), sg * (T2 - 1.1), F)        # ฉัตรเล็กบนไพที
                s.lathe("t", [(.36, 0), (.36, .3), (.2, .42), (.3, .6), (.06, .72), (.05, 2.4)], p, GO, "gold", "body", 10)
                for q in range(3):
                    s.lathe("t", [(.95 - q * .24, -.24), (.97 - q * .24, -.04), (.5 - q * .12, .12), (.04, .2)], p + [0, 2.0 + q * .42, 0], "#c98a3a" if q % 2 == 0 else "#b5562f", "brocade", "body", 14)
    y, r = top - 2.1, 3.7                                        # ยอดมณฑป
    s.redent([(r * .92, y - 2.5), (r * .92, y)], GO, "gold", 4, .10, cap=False)
    for i in range(8):
        h = 1.62 - i * .09
        r2 = r * (.835 - i * .006)
        s.tier(r, y, h, r2, "#3f7a50" if i % 2 == 0 else "#356b47", "tile", 4, .10, 5 if i < 6 else 3, 1.25 - i * .08)
        y += h
        r = r2
    s.redent([(r, y), (r * 1.08, y + .15), (r * .94, y + .3), (r * .80, y + 1.6), (r * .62, y + 2.6), (r * .70, y + 2.75)], "#3f7a50", "tile", 4, .10)
    for q in range(4):
        a = q * HF
        s.slab([(0, r * .5), (.5, r * .42), (1.5, r * .20), (2.6, .01)], .10, (r * .93 * math.sin(a), y + .25, r * .93 * math.cos(a)), GO, "metal", ry=a, rx=0)
    s.needle(r * .60, y + 2.7, 12.5)
    return s


def k_pond():
    """พระที่นั่งกลางสระ พื้นไพทีสูงจากฝั่ง .9 เมตร น้ำอยู่ที่ -.52"""
    s = Grand("kpond")
    s.old = .05
    R, F = 10.0, .9
    for a, b in ((R, 6.6), (6.6, R)):                           # ไพทีหินบนเสาตอม่อ
        s.bx((0, F - .16, 0), (a * 2, .32, b * 2), WT, "stone")
        s.bx((0, F - .42 + (.003 if a > b else 0), 0), (a * 2 - .5, .26, b * 2 - .5), WT2, "stone")
        s.bx((0, F + .02 + (.004 if a > b else 0), 0), (a * 2 - .5, .05, b * 2 - .5), "#aaa496", "brick")
    pts = [(-6.6, R), (6.6, R), (6.6, 6.6), (R, 6.6), (R, -6.6), (6.6, -6.6), (6.6, -R), (-6.6, -R), (-6.6, -6.6), (-R, -6.6), (-R, 6.6), (-6.6, 6.6)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(x1 - x0, z1 - z0)
        n = max(1, round(L / 3.3))
        t = np.array([x1 - x0, z1 - z0]) / L
        ry = math.atan2(-t[1], t[0])
        c = np.array([(x0 + x1) / 2, (z0 + z1) / 2])
        s.archwall(L, .55, 0.01, .02, .3, (c[0] * .985, 0, c[1] * .985), WT, "stone", .01, ry=ry, y0=.0) if 0 else None
        for i in range(n + 1):
            p = np.array([x0, z0]) + t * L * i / n
            s.bx((p[0] * .975, -.9, p[1] * .975), (.62, 3.0, .62), WT2, "stone")
            if i < n:                                           # โค้งใต้ไพที
                for q in range(6):
                    u0, u1 = q / 6, (q + 1) / 6
                    f = lambda u: .30 - .75 * abs(2 * u - 1) ** 2.2
                    e0, e1 = p + t * L / n * u0, p + t * L / n * u1
                    s.beam((e0[0] * .985, f(u0) + .1, e0[1] * .985), (e1[0] * .985, f(u1) + .1, e1[1] * .985), .34, .36, WT, "stone")
        if L > 8:                                               # ลูกกรง เว้นช่องสะพาน
            m = c
            a, b = m - t * 1.75, m + t * 1.75
            s.balus((x0, z0), a, F)
            s.balus(b, (x1, z1), F)
        else:
            s.balus((x0, z0), (x1, z1), F, end=False)
    G = F + .55
    A, B = 6.0, 2.7
    for a, b in ((A + .5, B + .5), (B + .5, A + .5)):
        s.bx((0, F + .14, 0), (a * 2 + .6, .28, b * 2 + .6), WT2, "stone")
        s.bx((0, F + .40 + (.003 if a > b else 0), 0), (a * 2, .30, b * 2), WT, "stone")
        s.bx((0, G + .01 + (.003 if a > b else 0), 0), (a * 2 - .2, .04, b * 2 - .2), "#7a4a2c", "wood")
    H = 4.3
    C = [(A, B), (B, B), (B, A), (A * .72, B), (B, A * .72)]
    for x, z in C:
        for sx in (1, -1):
            for sz in (1, -1):
                s.pillar(sx * x, sz * z, G, H, .21, True, 2)
                s.bracket((sx * (x + (.2 if x > z else .16)), G + H + .1, sz * (z + .16)), np.array([sx * (1 if x > B else .5), 0, sz * (1 if x <= B or x > B else .5)]) * .7, .7)
    cols = ("#d07a2c", "#e0a23a", GT)
    for ax in ("x", "z"):
        M = s.frame(ax, 0, 0)
        for sg in (1, -1):
            s.beam(M(-A - .2, sg * B, G + H), M(A + .2, sg * B, G + H), .26, .34, GO, "gold")
            for a0, a1 in ((B, A * .72), (A * .72, A)):
                for e in (1, -1):
                    s.rail(M(e * a0, sg * B, 0)[[0, 2]], M(e * a1, sg * B, 0)[[0, 2]], G, .8, .2, "#8a5836")
            s.beam(M(sg * A, -B - .1, G + H), M(sg * A, B + .1, G + H), .26, .34, GO, "gold")
        top = s.nave([A * 2 + 2.4, A * 2 - 1.2, A * 2 - 4.6], B + 1.25, G + H - .1, ax, step=.72, k=.80, cols=cols, H=3.1)
    y, r = top - 1.15, 1.95
    s.redent([(r * .92, y - 1.4), (r * .92, y)], GO, "gold", 4, .10, cap=False)
    for i in range(7):
        h = 1.0 - i * .06
        r2 = r * (.83 - i * .006)
        s.tier(r, y, h, r2, "#3f7a50" if i % 2 == 0 else GO, "tile" if i % 2 == 0 else "gold", 4, .10, 5 if i < 4 else 3, .85 - i * .05)
        y += h
        r = r2
    s.redent([(r, y), (r * 1.08, y + .1), (r * .9, y + .2), (r * .66, y + 1.4), (r * .74, y + 1.5)], "#3f7a50", "tile", 4, .10)
    s.needle(r * .60, y + 1.45, 7.6)
    return s


def _rampdeck(s, f, L, W, n=20, pile=True):
    """พื้นไม้ตามแนวสูง f(x) แกน x พร้อมราวและเสา"""
    X = np.linspace(-L / 2, L / 2, n + 1)
    for i in range(n * 2):
        a, b = -L / 2 + L * i / (n * 2), -L / 2 + L * (i + 1) / (n * 2)
        s.beam((a + .015, f(a) - .05, 0), (b - .015, f(b) - .05, 0), W, .09, srgb(("#8a5836", "#7a4b2e", "#94603c")[i % 3]))
    for sg in (1, -1):
        z = sg * (W / 2 - .06)
        s.tube("t", [(x, f(x) + .92, z) for x in X], .065, "#7a4a2c", "wood", "body", 6)
        s.tube("t", [(x, f(x) + .30, z) for x in X], .045, "#7a4a2c", "wood", "body", 5)
        s.tube("t", [(x, f(x) - .18, z * .96) for x in X], .13, "#5c3822", "wood", "body", 6)
        for i in range(0, n + 1):
            if i % 5 == 0:
                s.bx((X[i], f(X[i]) + .48, z), (.15, 1.15, .15), "#6b4027")
                s.lathe("t", [(.10, 0), (.13, .05), (.06, .12), (.09, .2), (.001, .32)], (X[i], f(X[i]) + 1.05, z), "#7a4a2c", "wood", "body", 7)
                if pile:
                    s.lathe("t", [(.17, -2.6), (.15, f(X[i]) - .1)], (X[i], 0, z * .96), "#5c3822", "wood", "body", 7)
            elif True:
                s.bx((X[i], f(X[i]) + .60, z), (.06, .60, .06), "#8a5836")
        for i in range(n * 2):
            x = -L / 2 + L * (i + .5) / (n * 2)
            s.bx((x, f(x) + .60, z), (.045, .58, .045), "#8a5836")


def k_bridge():
    """สะพานไม้โค้ง ยาว 10 กว้าง 2.8 ปลายสูง .9"""
    s = Grand("kbridge")
    s.old = 0
    _rampdeck(s, lambda x: .90 + .80 * math.cos(math.pi * x / 10), 10, 2.8)
    return s


def k_sala():
    """ศาลาไม้ริมสระ พื้น .9 ทางลาดลงฝั่งทาง +z ถึง z=6.4"""
    s = Grand("ksala")
    s.old = 0
    F, A = .9, 2.8
    for i in range(16):
        s.bx((0, F - .05, -A + (i + .5) * A / 8), (A * 2, .09, A / 8 - .015), srgb(("#8a5836", "#7a4b2e", "#94603c")[i % 3]))
    for sx in (1, -1):
        s.beam((sx * A, F - .2, -A), (sx * A, F - .2, A), .16, .24, "#5c3822")
        s.beam((-A, F - .2, sx * A), (A, F - .2, sx * A), .16, .24, "#5c3822")
        for z in (-A + .12, 0, A - .12):
            s.lathe("t", [(.20, -2.6), (.18, F + 3.2)], (sx * (A - .12), 0, z), "#6b4027", "wood", "body", 9)
            s.lathe("t", [(.27, -2.6), (.27, -.2), (.2, -.1)], (sx * (A - .12), 0, z), ST, "stone", "body", 9)
            s.beam((sx * (A - .05), F + 2.6, z), (sx * (A + .75), F + 3.05, z), .09, .13, "#6b4027")
        s.rail((sx * (A - .1), -A), (sx * (A - .1), A), F, .85, .2, "#8a5836")
        for z in (-A + .1, A - .1):
            s.rail((sx * 1.3, z), (sx * (A - .1), z), F, .85, .2, "#8a5836")
    y = F + 3.2
    s.skirt(-A + .2, A - .2, -A + .2, A - .2, 1.15, 1.15, y + .85, y - .25, col="#c0562f")
    s.gab(A * 2 + .5, A * 2 + .1, 2.5, y + .75, "x", k=.7, cols=("#c0562f", "#d07a3a", "#b04a28"))
    s.skirt(0, 0, 0, 0, .01, .01, 0, 0) if 0 else None
    g = lambda x: F - (F - .05) * (x + 1.8) / 3.6
    q = len(s.parts)
    _rampdeck(s, g, 3.6, 2.6, 10, False)
    for p in s.parts[q:]:                                       # หมุนทางลาดไปทาง +z
        V = p["V"]
        p["V"] = np.c_[-V[:, 2], V[:, 1], V[:, 0] + A + 1.8]
    return s


def k_gallery():
    """ระเบียงคด ช่วงละ 6 เมตร ด้านเปิดหัน +Z"""
    s = Grand("kgallery")
    s.old = .08
    W = 4.4
    for y, h, e, c in ((.2, .5, .9, ST), (.56, .26, .5, WT2), (.76, .18, .7, WT)):
        s.bx((0, y, 0), (6, h, W + e), c, "stone")
    F, H = .85, 3.3
    s.bx((0, F + H / 2, -W / 2 + .15), (6, H, .36), WT, "stone")
    s.bx((0, F + .3, -W / 2 + .12), (6, .6, .56), WT2, "stone")
    for x in (-1.5, 1.5):
        s.slab([(0, .34), (.9, .34), (1.2, .2), (1.45, .01)], .06, (x, F + 1.1, -W / 2 - .06), "#2a201a", "stone")
        s.pillar(x, W / 2 - .15, F, H, .25)
        s.bracket((x, F + H, W / 2 + .1), (0, 0, 1), .7)
        s.redent([(.42, 0), (.42, .16), (.32, .24), (.36, .5), (.42, .58)], GO, "gold", 2, .2, (x, F, -W / 2 + .75))   # พระพุทธรูปรายแบบย่อ
        s.lathe("t", [(.36, 0), (.38, .10), (.20, .20), (.22, .34), (.24, .55), (.10, .68), (.09, .74)], (x, F + .58, -W / 2 + .75), GO, "metal", "body", 12)
        s.lathe("t", [(.001, 0), (.10, .03), (.125, .13), (.11, .24), (.05, .32), (.02, .46), (.001, .52)], (x, F + 1.28, -W / 2 + .75), GO, "metal", "body", 10)
    s.beam((-3, F + H + .05, W / 2 - .15), (3, F + H + .05, W / 2 - .15), .26, .3, "#8a2a1c")
    y = F + H
    s.lean(6.02, 1.7, y + .95, 3.0, y - .15, "x", k=.7, ends=())
    s.gab(6.02, 3.7, 1.75, y + .92, "x", ends=(), k=.7)
    return s


def k_corner():
    """ศาลามุมกับซุ้มประตูระเบียง หลังคาจัตุรมุขยอดเล็ก"""
    s = Grand("kcorner")
    s.old = .08
    A = 3.1
    for y, h, e, c in ((.2, .5, .6, ST), (.56, .26, .3, WT2), (.76, .18, .5, WT)):
        s.bx((0, y, 0), (A * 2 + e, h, A * 2 + e), c, "stone")
    F, H = .85, 3.9
    for sx in (1, -1):
        for sz in (1, -1):
            s.bx((sx * (A - .5), F + H / 2, sz * (A - .5)), (1.1, H, 1.1), WT, "stone")
            s.pillar(sx * (A - .1), sz * 1.6, F, H, .26, True)
            s.pillar(sx * 1.6, sz * (A - .1), F, H, .26, True)
    for ax in ("x", "z"):
        s.nave([A * 2 + 1.6], 3.5, F + H - .1, ax, step=.7, k=.8, H=2.6)
    y, r = F + H + 3.3, 1.2
    for i in range(4):
        h = .7 - i * .05
        s.tier(r, y, h, r * .8, "#3f7a50" if i % 2 == 0 else GO, "tile" if i % 2 == 0 else "gold", 2, .16, 1, .6)
        y += h
        r *= .8
    s.needle(r * .8, y, 4.2)
    return s


def k_stbridge():
    """สะพานหินข้ามคู ยาว 20 กว้าง 8.6 แกน z"""
    s = Grand("kstbridge")
    s.grime = .5
    L, W = 20.0, 8.6
    f = lambda z: .08 + 1.3 * math.cos(math.pi * z / L)
    n = 24
    Z = np.linspace(-L / 2, L / 2, n + 1)
    s.grid("t", [[(x, f(z), z) for x in np.linspace(-W / 2, W / 2, 7)] for z in Z], "#a99f8f", "brick", "body", 0, out=(0, -8, 0))
    ar = [(-6.4, 2.1), (0, 3.0), (6.4, 2.1)]
    def under(z):
        for c, r in ar:
            if abs(z - c) < r:
                return -.75 + (f(c) - .15 + .20) * math.sqrt(1 - ((z - c) / r) ** 2)
        return -2.6
    Zs = np.linspace(-L / 2, L / 2, 97)
    for sg in (1, -1):
        x = sg * W / 2
        s.grid("t", [[(x, f(z) * (1 - v) + min(under(z), f(z) - .3) * v, z) for z in Zs] for v in (0, .15, .4, .7, 1)], WT, "stone", "body", 0, out=(0, 0, 0))
        for i in range(n):
            s.beam((x + sg * .08, f(Z[i]) - .02, Z[i]), (x + sg * .08, f(Z[i + 1]) - .02, Z[i + 1]), .34, .24, WT2, "stone")
            s.beam((x, f(Z[i]) + .92, Z[i]), (x, f(Z[i + 1]) + .92, Z[i + 1]), .32, .16, WT, "stone")
            s.beam((x, f(Z[i]) + .16, Z[i]), (x, f(Z[i + 1]) + .16, Z[i + 1]), .30, .14, WT, "stone")
            for u in (.25, .75):
                z = Z[i] + (Z[i + 1] - Z[i]) * u
                s.lathe("t", [(.055, 0), (.085, .16), (.045, .42), (.07, .62)], (x, f(z) + .2, z), WT, "stone", "body", 5)
            if i % 4 == 0 or i == n - 1:
                z = Z[i] if i % 4 == 0 else Z[-1]
                s.bx((x, f(z) + .52, z), (.46, 1.15, .46), WT, "stone")
                s.lathe("t", [(.26, 0), (.31, .08), (.17, .16), (.22, .28), (.14, .42), (.001, .62)], (x, f(z) + 1.08, z), WT, "stone", "body", 8)
        for c, r in ar:
            t = np.linspace(0, math.pi, 13)
            s.tube("t", [(x + sg * .05, -.75 + (f(c) + .05) * math.sin(q), c + r * math.cos(q)) for q in t], .13, WT2, "stone", "body", 6)
    for c, r in ar:
        t = np.linspace(0, math.pi, 11)
        s.grid("t", [[(xx, -.75 + (f(c) + .05) * math.sin(q), c + r * math.cos(q)) for xx in (-W / 2, W / 2)] for q in t], "#8f8778", "stone", "body", 0, out=(0, 9, c))
    return s


def k_quay():
    """เขื่อนหินริมน้ำ ช่วงละ 6 เมตร ด้านน้ำหัน +Z"""
    s = Grand("kquay")
    s.old = .22
    R = random.Random(3)
    s.bx((0, .06, -.15), (6, .24, 1.15), ST, "stone")
    for r in range(4):
        n = 5
        for i in range(n):
            w = 6 / n
            x = -3 + w * (i + .5) + (w / 2 if r % 2 else 0) - (w / 4 if r % 2 else 0)
            w2 = w * (1 if not (r % 2 and i in (0, n - 1)) else 1)
            s.bx((np.clip(x, -3 + w / 2, 3 - w / 2), -.26 - r * .42, .12 + R.uniform(-.03, .03) - r * .02), (w2 - .03, .39, .62), srgb(("#a39b8b", "#b2a998", "#958d7e")[(i * 2 + r) % 3]), "stone")
    return s


def k_pave():
    """ลานหินแกรนิต 4x4 เมตร"""
    s = Grand("kpave")
    s.old = .05
    R = random.Random(9)
    s.bx((0, -.09, 0), (4, .1, 4), "#6f695e", "stone")
    for i in range(4):
        for j in range(4):
            c = srgb(("#a7a093", "#9b9487", "#b1aa9d", "#968f83")[(i * 3 + j * 5 + R.randrange(3)) % 4]) * R.uniform(.92, 1.08)
            h = R.uniform(-.008, .008)
            s.grid("t", [[(-2 + i + u, h, -2 + j + v) for u in (.02, .98)] for v in (.02, .98)], c, "stone", "body", 0, out=(-1.5 + i, -5, -1.5 + j))
    return s


GRAND = [k_quay, k_pave, k_wall, lambda: k_wall(1), lambda: k_wall(2), k_gate, k_fort, k_chedi, k_wihan, k_prasat, k_pond, k_bridge, k_sala, k_gallery, k_corner, k_stbridge]
