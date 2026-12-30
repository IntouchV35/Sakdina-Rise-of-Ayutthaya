# build_town.py : เรือนไทย ร้านอาวุธ ร้านเกราะ โรงช้างหลวง ตาม ref S__14098458, 461, 456  หน่วยเมตร หน้าอาคารหัน +Z
KIND += [k for k in ("tile", "brick", "stone") if k not in KIND]
W1, W2, W3, W4 = "#8a5836", "#754729", "#a06a42", "#5c3520"     # ไม้: พื้น โครง อ่อน เข้ม
TL, ST_, GD = "#c0583a", "#a39c8f", "#d9a53e"


class Town(Prop):
    def bx(s, c, sz, col=W1, kind="wood", ry=0, rx=0, rz=0):
        h = np.asarray(sz, float) / 2
        V, F, U = [], [], []
        for a in range(3):
            i, j = (a + 1) % 3, (a + 2) % 3
            for sg in (1, -1):
                n = len(V)
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3)
                    p[a], p[i], p[j] = sg * h[a], u * h[i], v * h[j]
                    V.append(p)
                F.append((n, n + 1, n + 2, n + 3) if sg > 0 else (n + 3, n + 2, n + 1, n))
        V = np.array(V)
        l = int(np.argmax(sz))                               # ลายไม้ไปตามด้านยาว
        for f in range(6):
            a = f // 2
            o = [k for k in range(3) if k != a]
            p, q = (l, [k for k in o if k != l][0]) if l != a else o
            U += [(V[f * 4 + k][p], V[f * 4 + k][q] + sum(c) * .37) for k in range(4)]
        for ang, (i, j) in ((rx, (1, 2)), (rz, (0, 1)), (ry, (2, 0))):
            if ang:
                V[:, [i, j]] = np.c_[V[:, i] * math.cos(ang) - V[:, j] * math.sin(ang), V[:, i] * math.sin(ang) + V[:, j] * math.cos(ang)]
        s.add("t", V + np.asarray(c, float), F, U, col, kind)

    def beam(s, a, b, w, h, col=W2, kind="wood"):
        """คานจาก a ไป b"""
        a, b = np.asarray(a, float), np.asarray(b, float)
        T = b - a
        L = np.linalg.norm(T)
        T /= L
        S = np.cross([0, 1, 0], T)
        S = S / np.linalg.norm(S) if np.linalg.norm(S) > 1e-6 else np.array([1., 0, 0])
        N = np.cross(T, S)
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        V, F, U = [], [], []
        for k in range(4):
            (x0, y0), (x1, y1) = q[k], q[(k + 1) % 4]
            n = len(V)
            for e, x, y in ((a, x0, y0), (a, x1, y1), (b, x1, y1), (b, x0, y0)):
                V.append(e + S * x * w / 2 + N * y * h / 2)
            U += [(0, 0), (0, w), (L, w), (L, 0)]
            F.append((n + 3, n + 2, n + 1, n))
        for e, r in ((a, 1), (b, 0)):
            n = len(V)
            V += [e + S * x * w / 2 + N * y * h / 2 for x, y in q]
            U += [(x * w, y * h) for x, y in q]
            F.append((n, n + 1, n + 2, n + 3) if r == 0 else (n + 3, n + 2, n + 1, n))
        V = np.array(V)
        c = V.mean(0)
        F = [f if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ (V[list(f)].mean(0) - c) > 0 else f[::-1] for f in F]
        s.add("t", V, F, U, col, kind)

    def post(s, x, z, y0, y1, r=.15, col=W2, shoe=True, seg=12):
        if shoe:
            s.lathe("t", [(r * 1.55, 0), (r * 1.55, .30), (r * 1.3, .42), (r, .43)], (x, y0, z), ST_, "stone", "body", 4 * 3)
        n = 5
        s.lathe("t", [(r * (1.06 - .14 * i / n), .36 * shoe + (y1 - y0 - .36 * shoe) * i / n) for i in range(n + 1)], (x, y0, z), col, "wood", "body", seg)

    def rail(s, a, b, y, h=.85, gap=.17, col=W1):
        a, b = np.array([a[0], y, a[1]]), np.array([b[0], y, b[1]])
        up = np.array([0, 1., 0])
        s.beam(a + up * h, b + up * h, .085, .07, W2)
        s.beam(a + up * .14, b + up * .14, .06, .06, W2)
        L = np.linalg.norm(b - a)
        n = max(1, int(L / gap))
        for i in range(1, n):
            p = a + (b - a) * i / n
            s.bx(p + up * (h * .5 + .06), (.036, h - .18, .036), col)

    def panels(s, a, b, y, h, nx, ny=(.0, .30, .62, 1), col=W1, holes=(), th=.05, carve=None):
        """ฝาปะกน: ลูกตั้งลูกนอนกับแผ่นเว้า  holes = ช่องที่เป็นหน้าต่าง/ประตู {(i, แถวล่าง, แถวบน, ชนิด)}"""
        a, b = np.array([a[0], 0, a[1]], float), np.array([b[0], 0, b[1]], float)
        T = (b - a)
        L = np.linalg.norm(T)
        T /= L
        N = np.cross(T, [0, 1, 0])                           # ออกด้านนอก (a->b ทวนเข็มเมื่อมองบน)
        ry = math.atan2(-T[2], T[0])
        P = lambda u, v, o=0: a + T * u * L + np.array([0, y + v * h, 0]) + N * o
        skip = {}
        for i, r0, r1, kd in holes:
            for r in range(r0, r1):
                skip[(i, r)] = kd
        for i in range(nx):
            for r in range(len(ny) - 1):
                u0, u1, v0, v1 = i / nx, (i + 1) / nx, ny[r], ny[r + 1]
                if (i, r) in skip:
                    continue
                sh = 1 + .16 * math.sin(i * 7.3 + r * 3.1 + y)
                s.bx(P((u0 + u1) / 2, (v0 + v1) / 2), (L / nx, h * (v1 - v0), th * .5), srgb(col) * sh, ry=ry)
                iw, ih = L / nx - .17, h * (v1 - v0) - .16
                if iw > .1 and ih > .1:
                    s.bx(P((u0 + u1) / 2, (v0 + v1) / 2, .022), (iw, ih, .02), srgb(col) * sh * 1.12, ry=ry)
        for i in range(nx + 1):
            s.bx(P(i / nx, .5, .012), (.075 if 0 < i < nx else .12, h, .085), W2, ry=ry)
        for r, v in enumerate(ny):
            segs, st = [], 0
            for i in range(nx + 1):
                blk = i < nx and (i, r) in skip and (i, r - 1) in skip
                if blk or i == nx:
                    if i > st:
                        segs.append((st, i))
                    st = i + 1
            for p, q in segs:
                s.bx(P((p + q) / 2 / nx, v, .014), ((q - p) / nx * L, .085, .09), W2, ry=ry)
        for i, r0, r1, kd in holes:
            u, v0, v1 = (i + .5) / nx, ny[r0], ny[r1]
            w, hh = L / nx, h * (v1 - v0)
            m = P(u, (v0 + v1) / 2)
            s.bx(m - N * .10, (w, hh, .02), "#140c08", ry=ry)
            if kd == "win":
                for k in range(5):
                    s.bx(P(u, (v0 + v1) / 2, .0) + T * w * ((k + .5) / 5 - .5) * .86, (.034, hh, .034), W4, ry=ry)
                for sg in (1, -1):                            # บานเปิด
                    e = P(u, (v0 + v1) / 2, .19) + T * sg * (w * .5 + .10)
                    s.bx(e, (w * .46, hh * .94, .035), W3, ry=ry - sg * .85)
                    s.bx(e + N * .012, (w * .30, hh * .60, .036), W1, ry=ry - sg * .85)
                s.bx(P(u, v0, .07), (w + .16, .07, .16), W2, ry=ry)
            if kd == "door":
                for sg in (1, -1):
                    e = P(u, (v0 + v1) / 2, .02) + T * sg * w * .5 - N * w * .20
                    s.bx(e, (.04, hh * .97, w * .44), W3, ry=ry)
                s.bx(P(u, v1, .04), (w + .2, .13, .12), W4, ry=ry)
                s.bx(P(u, v0, .05), (w + .16, .16, .14), W4, ry=ry)

    def curve(s, W, H, c=1.5, n=9):
        """แนวจั่วอ่อนช้อย: (ระยะจากกลาง, สูง) จากยอดลงชาย"""
        return [(W / 2 * f, H * (1 - f) ** c) for f in np.linspace(0, 1, n)]

    def gable_roof(s, L, W, H, y, x0=0, ax="x", c=1.5, col=TL, th=.09, board=.24, hook=1, spire=.55, gable="panel", over=.28, ridge=True, gold=False, open_=False, zc=0):
        """หลังคาจั่วทรงไทย สันตามแกน ax ปั้นลม หางปลา หน้าจั่ว"""
        cv = s.curve(W, H, c)
        M = (lambda a, b, h: np.array([x0 + a, y + h, zc + b])) if ax == "x" else (lambda a, b, h: np.array([b + zc, y + h, x0 + a]))
        for sg in (1, -1):
            pts = [(d * sg, h) for d, h in cv]
            G = [[M(a, d, h + th) for a in np.linspace(-L / 2, L / 2, 7)] for d, h in pts]
            s.grid("t", G, col, "tile", "body", 0, out=M(0, 0, -2))
            s.grid("t", [[M(a, d * .985, h) for a in (-L / 2, L / 2)] for d, h in pts], W4, "wood", "body", 0, out=M(0, sg * W, H * 2))
            e = pts[-1]
            s.beam(M(-L / 2, e[0], e[1] + th * .4), M(L / 2, e[0], e[1] + th * .4), .05, th * 1.7, W2)
            for k in range(1, 4):                            # แป
                d, h = pts[len(pts) * k // 4]
                s.beam(M(-L / 2 + .02, d, h - .05), M(L / 2 - .02, d, h - .05), .08, .08, W2)
        if ridge:
            s.tube("t", [M(a, 0, H + th + .03) for a in np.linspace(-L / 2 - .02, L / 2 + .02, 4)], .085, "#d9d0bd", "stone", "body", 8)
        bc, bk = (GD, "gold") if gold else (W2, "wood")
        for e in (1, -1):
            a0 = e * (L / 2 + .035)
            for sg in (1, -1):                               # ปั้นลม
                rows = []
                m = 14
                for i in range(m):
                    f = i / (m - 1)
                    d, h = W / 2 * f, H * (1 - f) ** c
                    dn = -c * H * (1 - f) ** (c - 1) / (W / 2)
                    n = np.array([-dn, 1.0]) / math.hypot(dn, 1)
                    wd = board * (.75 + .5 * f)
                    o_, i_ = np.array([d, h + th + .02]) + n * .05, np.array([d, h + th + .02]) - n * (wd - .05)
                    if i_[0] < 0:
                        i_ = np.array([0, o_[1] - (o_[0] - i_[0]) * 0 - wd * 1.25])
                    rows.append((o_, i_))
                if spire:
                    rows = [(np.array([0, H + th + spire]), np.array([0, H + th + spire - .02])), (np.array([.035, H + th + spire * .45]), np.array([0, H + th + spire * .3]))] + rows[1:]
                if hook:                                     # เหงา/หางปลาตวัดขึ้น
                    o_, i_ = rows[-1]
                    b = board
                    rows += [(np.array([W / 2 + b * .55, th + .05]), np.array([W / 2 + b * .35, -b * .95])), (np.array([W / 2 + b * .95, th + b * .55]), np.array([W / 2 + b * 1.55, -b * .35])), (np.array([W / 2 + b * .98, th + b * 1.5]), np.array([W / 2 + b * 1.62, b * 1.1])), (np.array([W / 2 + b * 1.18, th + b * 2.45]), np.array([W / 2 + b * 1.22, th + b * 2.42]))]
                G = [[M(a0, sg * o_[0], o_[1]), M(a0, sg * i_[0], i_[1])] for o_, i_ in rows]
                s.grid("t", G, bc, bk, "body", .07, out=M(a0 - e, 0, H / 2))
                if gold:                                     # ใบระกา
                    for i in range(2, 13):
                        o_ = rows[i][0]
                        p, q = M(a0 - e * .02, sg * o_[0], o_[1]), M(a0 - e * .02, sg * (o_[0] + .02), o_[1] + .20)
                        s.tube("t", [p, (p + q) / 2 + (M(a0, sg * .06, 0) - M(a0, 0, 0)), q], [.05, .04, .004], GD, "metal", "body", 5, .5)
            if open_:
                continue
            ag = e * (L / 2 - over)                          # หน้าจั่ว
            rows = [[M(ag, d * .97 * u, h) for u in np.linspace(-1, 1, 9)] for d, h in cv]
            rows = [[M(ag, d * .97 * u, h - .01) for u in np.linspace(-1, 1, 9)] for d, h in cv]
            s.grid("t", rows, W1 if gable != "gold" else "#7a2018", "wood", "body", .05, out=M(ag - e, 0, 0))
            hw = lambda h: W / 2 * (1 - (max(0, h) / H) ** (1 / c)) * .95
            hs = [.02, .26, .50, .72]
            for h in hs:
                w = hw(H * h)
                s.beam(M(ag + e * .03, -w, H * h + .03), M(ag + e * .03, w, H * h + .03), .05, .075, W2)
            if gable == "panel":
                for k in range(3):
                    w = hw(H * hs[k + 1])
                    for u in (np.linspace(-1, 1, 5 - k) if k < 3 else ()):
                        s.beam(M(ag + e * .03, w * u, H * hs[k] + .05), M(ag + e * .03, w * u, H * hs[k + 1]), .05, .06, W2)
            if gable in ("carve", "gold"):                    # ลายกนกหน้าบัน
                col2, kd = (W3, "wood") if gable == "carve" else (GD, "metal")
                for sg in (1, -1):
                    for k, (d0, h0, r) in enumerate(((.10, .36, .15), (.24, .22, .15), (.42, .10, .13), (.10, .58, .10), (.24, .08, .10))):
                        o = np.array([W / 2 * d0, H * h0])
                        R_ = r * H * .62
                        P_ = [o + R_ * (1 - t * .85) * np.array([math.cos(t * 7.5 - .6), math.sin(t * 7.5 - .6)]) for t in np.linspace(0, 1, 13)]
                        P_ = [np.array([p[0], min(p[1], H * (1 - min(1, p[0] / (W / 2 * .93))) ** c * .93)]) for p in P_]
                        s.tube("t", [M(ag + e * .045, sg * p[0], max(.05, p[1])) for p in P_], [.045, .04, .03, .02, .03], col2, kd, "body", 5, .6)
                s.tube("t", [M(ag + e * .05, 0, H * .10), M(ag + e * .07, 0, H * .34), M(ag + e * .05, 0, H * .78)], [.05, .12, .01], col2, kd, "body", 8, .5, 4)

    def skirt(s, x0, x1, z0, z1, ex, ez, y1, y0, col=TL, th=.08, up=.14):
        """ปีกนกรอบ: จากกรอบใน (x0..x1, z0..z1) สูง y1 ลงถึงชายนอก ex, ez สูง y0 มุมงอน"""
        inn = [(x1, z1), (x1, z0), (x0, z0), (x0, z1)]
        out = [(x1 + ex, z1 + ez), (x1 + ex, z0 - ez), (x0 - ex, z0 - ez), (x0 - ex, z1 + ez)]
        for k in range(4):
            a, b, c, d = inn[k], inn[(k + 1) % 4], out[(k + 1) % 4], out[k]
            G = []
            for v in np.linspace(0, 1, 5):
                row = []
                for u in np.linspace(0, 1, 9):
                    p = np.array(a) * (1 - u) + np.array(b) * u
                    q = np.array(d) * (1 - u) + np.array(c) * u
                    r = p * (1 - v) + q * v
                    row.append((r[0], y1 + (y0 - y1) * v ** .82 + up * v * (abs(2 * u - 1) ** 5), r[1]))
                G.append(row)
            G = np.array(G)
            s.grid("t", G, col, "tile", "body", 0, out=((x0 + x1) / 2, y0 - 3, (z0 + z1) / 2))
            s.grid("t", G - [0, th, 0], W4, "wood", "body", 0, out=((x0 + x1) / 2, y1 + 6, (z0 + z1) / 2))
            for i in range(8):                                # เชิงชาย
                s.beam(G[-1][i] - [0, th / 2, 0], G[-1][i + 1] - [0, th / 2, 0], .05, th * 1.6, W2)
            s.tube("t", [G[v][0] + [0, .04, 0] for v in range(5)], [.06, .06, .065, .07, .05], "#d9d0bd", "stone", "body", 7)
            for i in range(1, 8):                             # จันทัน
                for v in (0, 2):
                    s.beam(G[v][i] - [0, th + .06, 0], G[v + 2][i] - [0, th + .06, 0], .055, .07, W2)

    def stairs(s, x, z, y, w, run, n=9, rails=True):
        """บันไดลงทาง +z จาก (x, y, z)"""
        s.bx((x, .07, z + run + .10), (w + .5, .16, .75), ST_, "stone")
        for sg in (1, -1):
            s.beam((x + sg * w / 2, y - .10, z - .02), (x + sg * w / 2, .16, z + run), .07, .24, W2)
            if rails:
                s.beam((x + sg * w / 2, y + .82, z), (x + sg * w / 2, .98, z + run), .08, .07, W2)
                for f in (0, 1):
                    s.post(x + sg * w / 2, z + run * f, (y - .1) * (1 - f) + .1 * f, (y + .95) * (1 - f) + 1.18 * f, .06, W2, False, 8)
                    s.lathe("t", [(.055, 0), (.075, .03), (.05, .07), (.0005, .13)], (x + sg * w / 2, (y + .95) * (1 - f) + 1.18 * f, z + run * f), W3, "wood", "body", 8)
                for i in range(1, n):
                    f = i / n
                    s.bx((x + sg * w / 2, (y - .1) * (1 - f) + .16 * f + .46, z + run * f), (.032, .74, .032), W1)
        for i in range(n):
            f = (i + .5) / n
            s.bx((x, y * (1 - f) + .16 * f, z + run * f), (w, .05, run / n + .07), W3)

    def lantern(s, x, y, z):
        s.tube("t", [(x, y + .5, z), (x, y + .22, z)], .008, "#5a4028", "straw", "body", 4)
        s.lathe("t", [(.03, .22), (.10, .19), (.16, .08), (.15, 0), (.12, -.03), (.0005, -.03)], (x, y, z), "#b98f4e", "straw", "body", 10)

    def jar(s, x, z, r=.3, y=0, col="#8a4a30"):
        s.lathe("t", [(r * .55, 0), (r * .95, r * .8), (r, r * 1.3), (r * .72, r * 1.95), (r * .55, r * 2.1), (r * .70, r * 2.25), (r * .58, r * 2.25), (r * .45, r * 1.9), (.001, r * 1.6)], (x, y, z), col, "stone", "body", 14)

    def barrel(s, x, z, r=.28, h=.62, y=0, water=False):
        s.lathe("t", [(r * .86, 0), (r, h * .5), (r * .9, h), (r * .80, h), (r * .80, h * .86)] + ([] if water else [(.001, h * .86)]), (x, y, z), W3, "wood", "body", 14)
        for f in (.18, .8):
            s.lathe("t", [(r * .97, h * f - .025), (r * 1.02, h * f), (r * .98, h * f + .025)], (x, y, z), "#4a4846", "metal", "body", 14)
        if water:
            s.lathe("t", [(r * .82, h * .84), (.001, h * .85)], (x, y, z), "#26414a", "eye", "body", 14)


def t_house():
    s = Town("house")
    L, W, F, H = 6.4, 4.2, 2.15, 2.45
    D = 2.0
    for x in (-L / 2 + .15, -L / 6, L / 6, L / 2 - .15):
        for z in (-W / 2 + .12, W / 2 - .12):
            s.post(x, z, 0, F + H, .145)
        s.post(x, W / 2 + D - .1, 0, F + (.95 if abs(x) < 2 else 1.22), .11)
        s.beam((x, F - .16, -W / 2 - .25), (x, F - .16, W / 2 + D + .12), .11, .17)
    for z in (-W / 2, W / 2, W / 2 + D - .1):
        s.beam((-L / 2 - .25, F - .30, z), (L / 2 + .25, F - .30, z), .11, .16)
    n = 16                                                     # พื้นกระดาน
    for i in range(n):
        z = -W / 2 - .1 + (W + D + .25) * (i + .5) / n
        s.bx((0, F - .04 - (.10 if z > W / 2 + .1 else 0), z), (L + .35, .06, (W + D + .25) / n - .012), srgb(W3) * (1 + .14 * math.sin(i * 5.1)))
    a, b = (-L / 2, W / 2), (L / 2, W / 2)
    s.panels(a, b, F, H, 7, holes=[(3, 0, 2, "door"), (1, 1, 2, "win"), (5, 1, 2, "win")])
    s.panels((L / 2, W / 2), (L / 2, -W / 2), F, H, 5, holes=[(2, 1, 2, "win")])
    s.panels((L / 2, -W / 2), (-L / 2, -W / 2), F, H, 7, holes=[(1, 1, 2, "win"), (5, 1, 2, "win")])
    s.panels((-L / 2, -W / 2), (-L / 2, W / 2), F, H, 5, holes=[(2, 1, 2, "win")])
    y = F + H
    s.gable_roof(L + 1.3, W + .55, 2.9, y + .30, gable="panel")
    s.skirt(-L / 2 - .35, L / 2 + .35, -W / 2 - .28, W / 2 + .28, .72, .85, y + .34, y - .36)
    # ชายคาหน้าชาน
    G = [[(x, y - .20 - 1.02 * v ** .9 + .06 * abs(x / (L / 2 + .5)) ** 5 * v, W / 2 + .35 + (D - .05) * v) for x in np.linspace(-L / 2 - .45, L / 2 + .45, 9)] for v in np.linspace(0, 1, 5)]
    G = np.array(G)
    s.grid("t", G, TL, "tile", "body", 0, out=(0, 0, 0))
    s.grid("t", G - [0, .08, 0], W4, "wood", "body", 0, out=(0, 9, 0))
    for i in range(8):
        s.beam(G[-1][i] - [0, .04, 0], G[-1][i + 1] - [0, .04, 0], .05, .12, W2)
    for i in range(0, 9):
        for v in (0, 2):
            s.beam(G[v][i] - [0, .14, 0], G[v + 2][i] - [0, .14, 0], .055, .07, W2)
    s.beam((-L / 2 - .2, F + 1.22, W / 2 + D - .1), (L / 2 + .2, F + 1.22, W / 2 + D - .1), .09, .12)
    for x in (-L / 6, L / 6):
        s.post(x, W / 2 + D - .1, F, F + 1.25, .07, W2, False, 8)
    zf = W / 2 + D - .02
    s.rail((-L / 2, zf), (-.62, zf), F - .1)
    s.rail((.62, zf), (L / 2, zf), F - .1)
    for sg in (1, -1):
        s.rail((sg * (L / 2), W / 2 + .05), (sg * (L / 2), zf), F - .1)
        for z in (-W / 2, W / 2):                              # ทวยค้ำ
            s.beam((sg * (L / 2 + .02), F + H - .75, z), (sg * (L / 2 + .75), F + H - .30, z), .07, .10)
    s.stairs(0, zf + .02, F - .08, 1.1, 1.75, 8)
    s.jar(-2.4, .6, .34)
    s.jar(-1.6, .9, .26)
    s.barrel(2.3, .7)
    for x, z in ((1.0, -1.0), (.2, -1.2)):
        s.bx((x, .25, z), (.75, .5, .6), W3, ry=.3 + x)
    s.bx((-1.0, .42, -.9), (1.9, .07, .9), W3)
    for x in (-1.8, -.2):
        for z in (-1.25, -.55):
            s.bx((x, .2, z), (.08, .4, .08), W2)
    s.lantern(-2.4, F + .95, zf - .3)
    s.lantern(2.4, F + .95, zf - .3)
    s.jar(2.55, W / 2 + .55, .20, F - .1)
    return s


def _shield(s, p, r, col, n):
    s.lathe("t", [(r, 0), (r * 1.02, r * .06), (r * .75, r * .20), (r * .32, r * .30), (r * .26, r * .40), (.001, r * .48)], p, col, "leather", "body", 18, n)
    s.lathe("t", [(r * .97, r * .05), (r * 1.05, r * .06), (r * 1.05, -.01)], p, "#a98238", "metal", "body", 18, n)
    s.lathe("t", [(r * .30, r * .29), (r * .20, r * .42), (.001, r * .5)], p, "#c99a40", "metal", "body", 12, n)


def _blade(s, p, L, ry=0, vert=False):
    p = np.asarray(p, float)
    d = np.array([0, 1., 0]) if vert else np.array([math.cos(ry), .0, -math.sin(ry)])
    u = np.array([0, 1., 0]) if not vert else np.array([1., 0, 0])
    s.grid("t", [[p + d * L * t + u * (.05 * t * t + w), ] * 1 + [p + d * L * t + u * (.05 * t * t + w * -1)] for t, w in ((0, .022), (.4, .026), (.8, .026), (1, .002))], "#c9ced2", "steel", "body", .010, out=p + np.array([0, 0, -5.]))
    s.tube("t", [p - d * .26, p], .018, "#5a3018", "leather", "body", 6)
    s.lathe("t", [(.01, -.01), (.04, 0), (.01, .01)], p, "#c99a40", "metal", "body", 8, d)


def _helm(s, p, k=1, gold=False):
    s.lathe("t", [(.165 * k, 0), (.17 * k, .01), (.115 * k, .035), (.112 * k, .08), (.09 * k, .14), (.04 * k, .19), (.018 * k, .22), (.025 * k, .24), (.001, .32 * k)], p, "#b98a3c" if gold else "#7d8184", "metal", "body", 14)


def _cuirass(s, p, col, kind, h=.55, face=0):
    G = []
    for t in np.linspace(0, 1, 7):
        w, d = np.interp(t, [0, .3, .7, 1], [.17, .15, .21, .14]), np.interp(t, [0, .3, .7, 1], [.12, .11, .14, .08])
        G.append([(p[0] + w * math.cos(a), p[1] + h * t, p[2] + d * math.sin(a)) for a in np.linspace(0, 6.283, 15)[:-1]])
    s.grid("t", G, col, kind, "body", 0, loop=True, us=1, out=(p[0], p[1] + h / 2, p[2]))
    for sg in (1, -1):
        s.lathe("t", [(.10, 0), (.105, .02), (.07, .07), (.001, .09)], (p[0] + sg * .20, p[1] + h * .82, p[2]), col, kind, "body", 10, (sg * .8, .6, 0))


def _forge(s, x, z):
    br = "#a3674a"
    s.bx((x, .32, z), (1.25, .64, .95), br, "brick")
    s.lathe("t", [(.44, 0), (.46, .12), (.38, .45), (.22, .85), (.17, 1.15), (.17, 1.75), (.20, 1.78), (.20, 1.86), (.13, 1.86)], (x, .64, z), "#a87454", "stone", "body", 14)
    s.lathe("t", [(.25, 0), (.24, .06), (.16, .10), (.001, .11)], (x, .92, z + .40), "#1a0d08", "eye", "body", 12, (0, .15, 1))
    s.lathe("t", [(.18, 0), (.10, .05), (.001, .07)], (x, .86, z + .44), "#ff7a1c", "eye", "body", 10, (0, .4, 1))


def _shop(name):
    s = Town(name)
    A, F, H = 5.4, 2.35, 2.5
    h = A / 2
    ps = [-h + .1, -.75, h - .1]
    for x in ps:
        for z in (-h + .1, -.4, h - .1):
            s.post(x, z, 0, F + H, .15)
    for z in (-h + .1, -.4, h - .1):
        s.beam((-h - .3, F - .30, z), (h + .3, F - .30, z), .13, .19)
    for i in range(9):
        x = -h + A * i / 8
        s.beam((x, F - .14, -h - .22), (x, F - .14, h + .22), .09, .13)
    for i in range(14):
        z = -h - .15 + (A + .3) * (i + .5) / 14
        hole = z > h - 2.1 and False
        s.bx((0, F - .04, z), (A + .3, .06, (A + .3) / 14 - .012), srgb(W3) * (1 + .14 * math.sin(i * 4.7)))
    # ห้องด้านหลัง โถงหน้าเปิด
    s.panels((h - .1, -.4), (h - .1, -h + .1), F, H, 3, holes=[(1, 1, 2, "win")])
    s.panels((h - .1, -h + .1), (-h + .1, -h + .1), F, H, 6, holes=[(1, 1, 2, "win"), (4, 1, 2, "win")])
    s.panels((-h + .1, -h + .1), (-h + .1, -.4), F, H, 3, holes=[(1, 1, 2, "win")])
    s.panels((-h + .1, -.4), (h - .1, -.4), F, H, 6, holes=[(4, 0, 2, "door")])
    zf = h - .06
    s.rail((-h + .1, zf), (.95, zf), F)
    s.rail((-h + .08, -.4), (-h + .08, zf), F)
    s.rail((h - .08, -.4), (h - .08, zf), F)
    for x in (-h + .1, h - .1):
        for z in (-h + .1, h - .1):
            sx, sz = np.sign(x), np.sign(z)
            s.beam((x + sx * .1, F + H - .85, z), (x + sx * .72, F + H - .32, z), .08, .11)
            s.beam((x, F + H - .85, z + sz * .1), (x, F + H - .32, z + sz * .72), .08, .11)
    y = F + H
    for z in (-h + .1, h - .1):
        s.beam((-h - .1, y - .02, z), (h + .1, y - .02, z), .13, .17)
    for x in (-h + .1, h - .1):
        s.beam((x, y - .02, -h - .1), (x, y - .02, h + .1), .13, .17)
    q = 1.55
    s.skirt(-q, q, -q - .25, q + .25, h - q + .85, h - q + .60, y + .82, y - .22)
    s.bx((0, y + .86, 0), (q * 2 + .1, .14, q * 2 + .6), W2)
    s.gable_roof(q * 2 + .85, q * 2 + .15, 3.1, y + .88, ax="z", gable="carve", board=.26, spire=.8, c=1.62)
    s.stairs(1.78, h + .02, F - .02, 1.15, 2.05, 9)
    s.lantern(0, F + H - .7, .8)
    s.lantern(-h - .45, F + H - 1.0, h + .3)
    s.barrel(.55, h - .5, .34, .5, water=True)
    s.barrel(-h + .5, h - .15, .22, .55)
    s.jar(h - .5, -1.2, .3)
    # ชั้นล่าง: เตา ทั่ง โต๊ะ
    _forge(s, -h + 1.0, -1.3)
    s.barrel(-.5, .45, .23, .42)
    s.bx((-.5, .50, .45), (.16, .16, .30), "#55585a", "metal")
    s.bx((-.5, .62, .45), (.22, .10, .50), "#6a6d70", "metal")
    s.bx((.9, .68, -.9), (1.5, .08, .7), W3)
    for a in (.28, 1.52):
        for b in (-1.15, -.65):
            s.bx((a, .33, b), (.09, .66, .09), W2)
    for i in range(4):
        s.bx((-1.6 + i * .16, .06 + (i % 2) * .05, h + .35), (.10, .08, .95), "#3e4144", "metal", ry=.5)
    s.bx((-.1, F - .72, h - .02), (1.25, .40, .06), W3)      # ป้าย
    s.bx((-.1, F - .72, h + .015), (1.08, .27, .03), GD, "gold")
    for a in (-.55, .35):
        s.tube("t", [(a, F - .30, h), (a, F - .52, h)], .012, "#5a4028", "straw", "body", 4)
    return s, F, H, h


def t_arms():
    s, F, H, h = _shop("arms")
    z = -.30
    for k in range(4):
        _blade(s, (-2.1, F + 1.0 + k * .28, z), .72)
    for k in range(3):
        y = F + 1.05 + k * .30
        s.tube("t", [(-.75, y, z), (.45, y + .04, z)], .018, "#8b9094", "steel", "body", 6)
        s.beam((-.98, y - .06, z), (.05, y - .015, z), .035, .07, W3)
    for k in range(4):
        x = -1.12 + k * .11
        s.tube("t", [(x, F + .1, z), (x, F + 1.8, z)], .014, W3, "wood", "body", 6)
        s.lathe("t", [(.01, 0), (.032, .08), (.001, .30)], (x, F + 1.8, z), "#c9ced2", "steel", "body", 6, sx=.4)
    for x, r, c in ((-1.75, .30, "#4a4a48"), (-1.12, .24, "#8a2a20"), (-.55, .25, "#8a2a20"), (.05, .27, "#5a5a34")):
        _shield(s, (x, F + .50, h + .04), r, c, (0, 0, 1))
    for k in range(2):
        x = 2.2 + k * .2
        s.tube("t", [(x, F + .5, z), (x + .12, F + .85, z), (x + .08, F + 1.2, z), (x + .12, F + 1.55, z), (x, F + 1.9, z)], [.008, .016, .02, .016, .008], "#5e331b", "wood", "body", 6, sub=3)
    for k in range(5):
        s.tube("t", [(1.95 + k * .08, 0, -1.8), (2.02 + k * .08, 2.1, -2.2)], .016, W3, "wood", "body", 5)
    return s


def t_armor():
    s, F, H, h = _shop("armor")
    z = -.12
    for k, (c, kd) in enumerate((("#7d8184", "metal"), ("#6b4025", "leather"), ("#8f6a34", "scale"), ("#7d8184", "mail"), ("#b98a3c", "metal"))):
        _cuirass(s, (-2.15 + k * .62, F + .92, z), c, kd)
        s.tube("t", [(-2.15 + k * .62, F, z), (-2.15 + k * .62, F + .95, z)], .03, W2, "wood", "body", 6)
        _helm(s, (-2.15 + k * .62, F + 1.60, z), 1, k in (2, 4))
    for k in range(5):
        _helm(s, (-2.2 + k * .62, F - .92, h + .02), .9, k == 2)
        s.tube("t", [(-2.2 + k * .62, F - .30, h + .02), (-2.2 + k * .62, F - .62, h + .02)], .008, "#5a4028", "straw", "body", 4)
    for k in range(4):                                       # ผ้าพาดราว
        x = -2.0 + k * .72
        c = ("#8c2a20", "#2f4260", "#a37a34", "#5b2a3a")[k]
        s.grid("t", [[(x + u * .22, F + .90 - v, h - .06 + d) for u in (-1, -.4, .3, 1)] for v, d in ((.45, .10), (.05, .07), (0, 0), (.05, -.07), (.35, -.09))], c, "cloth", "body", .012, out=(x, F + .5, h - .06))
    for x in (-2.35, 2.45):
        s.bx((x, .7, h + .55), (.06, 1.4, .06), W2)
        _cuirass(s, (x, 1.0, h + .55), "#7d8184" if x < 0 else "#b98a3c", "metal")
        _helm(s, (x, 1.68, h + .55), 1, x > 0)
        s.bx((x, .04, h + .55), (.5, .08, .5), W2)
    return s


def t_stable():
    """โรงช้างหลวง ยาวตามแกน x สัตว์ยืนหันหน้า +z"""
    s = Town("stable")
    L, W = 17.0, 6.4
    s.bx((0, -.14, 0), (L + 1.6, .50, W + 2.6), "#a8664a", "brick")
    s.bx((0, .095, 0), (L + 1.7, .035, W + 2.7), "#b9a48c", "stone")
    for x in (-L / 2 - .35, L / 2 + .35):
        pass
    y0 = .10
    for i in range(7):
        x = -L / 2 + L * i / 6
        for z in (-W / 2, W / 2):
            s.lathe("t", [(.40, 0), (.42, .16), (.34, .22), (.36, .34), (.28, .44), (.26, .46)], (x, y0, z), "#a8664a", "brick", "body", 16)
            s.post(x, z, y0 + .4, 3.9, .225, W2, False, 14)
            sg = np.sign(z)
            s.beam((x, 3.0, z + sg * .2), (x, 3.62, z + sg * .95), .10, .14)
            s.beam((x, 3.2, z - sg * .2), (x, 3.85, z - sg * .85), .09, .12)
        s.beam((x, 3.92, -W / 2 - .9), (x, 3.92, W / 2 + .9), .16, .24)
        for z in (-1.95, 1.95):
            s.post(x, z, 3.95, 5.05, .13, W2, False, 10)
        s.beam((x, 5.05, -2.3), (x, 5.05, 2.3), .14, .20)
    for z in (-W / 2, W / 2):
        s.beam((-L / 2 - .8, 3.80, z), (L / 2 + .8, 3.80, z), .16, .22)
        s.rail((-L / 2, z), (L / 2, z), 3.10, .60, .30)
    for z in (-1.95, 1.95):
        s.beam((-L / 2 - .4, 5.10, z), (L / 2 + .4, 5.10, z), .14, .2)
        for i in range(36):
            s.bx((-L / 2 + L * (i + .5) / 36, 4.55, z), (.05, .85, .05), W1)
    # หลังคาปีกนกยาวและจั่วสามตับ
    s.skirt(-L / 2 - .3, L / 2 + .3, -2.35, 2.35, 1.0, W / 2 - 2.35 + 1.35, 5.05, 3.72, up=.22)
    s.gable_roof(L + .9, 5.2, 2.7, 5.12, c=1.45, gable="gold", gold=True, spire=.95, board=.24)
    s.gable_roof(L - 4.2, 5.35, 2.85, 5.72, c=1.45, gable="panel", gold=True, spire=.95, board=.24)
    # คอกกั้น รางหญ้า หลักล่าม
    for i in range(1, 6):
        x = -L / 2 + L * i / 6
        for k in range(3):
            s.tube("t", [(x, y0 + .45 + k * .42, -W / 2 + .1), (x, y0 + .45 + k * .42, W / 2 - 1.1)], .075, W3, "wood", "body", 8)
        s.post(x, 0, y0, 1.6, .10, W2, False, 8)
        s.post(x, W / 2 - 1.1, y0, 1.6, .10, W2, False, 8)
    for i in range(6):
        x = -L / 2 + L * (i + .5) / 6
        s.bx((x, y0 + .42, -W / 2 + .35), (1.7, .50, .55), "#8a7a3a", "straw")
        s.bx((x, y0 + .68, -W / 2 + .35), (1.55, .08, .42), "#7d8a3a", "straw")
        for a in (-.75, .75):
            s.bx((x + a, y0 + .3, -W / 2 + .35), (.09, .6, .65), W2)
        for k in range(2):
            s.tube("t", [(x - .9, y0 + .5 + k * .5, -W / 2 - .02), (x + .9, y0 + .5 + k * .5, -W / 2 - .02)], .06, W3, "wood", "body", 7)
    for x in (-L / 2 + 1.4, L / 2 - 1.4):
        s.lathe("t", [(.13, 0), (.14, 1.0), (.17, 1.05), (.17, 1.15), (.10, 1.2), (.001, 1.32)], (x, y0, W / 2 + .7), "#3a3a3a", "metal", "body", 10)
    for x in (-L / 2 - .05, L / 2 + .05):                    # ธงแดง
        for z in (W / 2 + .95,):
            s.beam((x, 3.15, z - .7), (x, 3.15, z + .35), .05, .05, W2)
            s.grid("t", [[(x + .02 * math.sin(v * 5), 3.10 - 1.5 * v + (.28 * (abs(u) - 1) if v == 1 else 0), z + .02 + u * .30) for u in (-1, -.5, 0, .5, 1)] for v in np.linspace(0, 1, 6)], "#a3241c", "cloth", "body", .01, out=(0, 2, z))
            s.lathe("t", [(.15, 0), (.13, .015), (.001, .025)], (x + np.sign(x) * .03, 2.45, z + .02), GD, "metal", "body", 12, (np.sign(x), 0, 0))
    s.bx((L / 2 - 4.2, 2.0, W / 2 - .1), (2.4, .08, 1.1), W3)
    s.rail((L / 2 - 5.4, W / 2 + .4), (L / 2 - 3.0, W / 2 + .4), 2.04, .7)
    for k in range(7):
        s.bx((L / 2 - 2.75, .30 + k * .27, W / 2 + .1 + 0), (.06, .05, .7), W3)
    return s


TOWN = [(t_house, 3000), (t_arms, 3000), (t_armor, 3000), (t_stable, 2600)]
