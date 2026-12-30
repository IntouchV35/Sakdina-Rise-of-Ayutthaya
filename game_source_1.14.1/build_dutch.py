"""หมู่บ้านฮอลันดา: ตึกอิฐจั่วขั้นบันได ตึกปูนซุ้มโค้ง เรือนไทยชานกว้าง กระท่อมมุงจาก เรือนแพ แผงตลาด ลานหินก้อน ของเล่น"""
RB, RB2 = "#a34a30", "#8c3d28"                                   # อิฐแดง
GN, GN2 = "#355a40", "#28452f"                                   # ไม้ทาเขียว
QS, QS2 = "#cfc6b2", "#b8ae99"                                   # หินขาว
WP = "#ddd6c6"                                                   # ปูนขาว
OT_ = "#bf5f36"                                                  # กระเบื้องส้ม
LD = "#5a6a62"                                                   # รางน้ำ


class Du(Hb):
    old = .10
    bam = Life.bam

    def sub(s, f, ry=0, d=(0, 0, 0)):
        """ปั้นชิ้นย่อยแล้วหมุนมาวาง"""
        t = Du("sub")
        t.plain = s.plain
        f(t)
        t.turn(ry, d)
        s.parts += t.parts

    def tiled(s, A, B, H, y, **k):
        g = globals()
        o = g["TC"], g["TC2"]
        g["TC"], g["TC2"] = OT_, "#cf7648"
        s.troof(A, B, H, y, c=k.pop("c", 1.0), up=0, pitch=.34, row=.50, ridge_col="#b0532f", hz=None, **k)
        g["TC"], g["TC2"] = o

    def cwall(s, F, u0, u1, y0, top, th, col, kind="brick", nu=24, n0=0, us=()):
        """แผ่นผนังขอบบนตามฟังก์ชัน top(u) ลายอิฐอยู่แนวนอนเสมอ"""
        U = sorted({round(v, 4) for v in list(np.linspace(u0, u1, nu + 1)) + [q + e for q in us for e in (-.002, .002)]})
        U = [u for u in U if u0 <= u <= u1]
        T = [top(u) for u in U]
        for n, fl in ((n0, 1), (n0 - th, -1)):
            m = max(2, int((max(T) - y0) / .45) + 1)
            V = [(F(u, n)[0], y0 + (t - y0) * k / m, F(u, n)[1]) for k in range(m + 1) for u, t in zip(U, T)]
            W = [(u * fl, y0 + (t - y0) * k / m) for k in range(m + 1) for u, t in zip(U, T)]
            c = len(U)
            Q = [(k * c + i, k * c + i + 1, (k + 1) * c + i + 1, (k + 1) * c + i) for k in range(m) for i in range(c - 1)]
            V = np.array(V)
            nn = np.cross(V[Q[0][1]] - V[Q[0][0]], V[Q[0][3]] - V[Q[0][0]])
            if nn @ np.asarray(F.n, float) * fl < 0:
                Q = [q[::-1] for q in Q]
            C = srgb(col) * np.clip(1 + .16 * noise3(V, 1.6, 5) + .10 * noise3(V, .6, 6), .72, 1.18)[:, None]
            s.add("t", V, Q, W, C, kind)
        ctr = np.array([F((u0 + u1) / 2, n0 - th / 2)[0], (y0 + max(T)) / 2 - 1, F((u0 + u1) / 2, n0 - th / 2)[1]])
        s.grid("t", [[(F(u, n)[0], t, F(u, n)[1]) for u, t in zip(U, T)] for n in (n0, n0 - th)], col, kind, "body", 0, out=ctr - [0, 3, 0])
        for u, t in ((U[0], T[0]), (U[-1], T[-1])):
            s.grid("t", [[(F(u, n)[0], y, F(u, n)[1]) for n in (n0, n0 - th)] for y in (y0, t)], col, kind, "body", 0, out=ctr)

    def cope(s, F, pts, n, d, h=.12, col=QS):
        """หินทับขอบตามแนวเส้น"""
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            s.B(F, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + h * .3, n, (L + .13, h, d), srgb(col), "stone", math.atan2(b[1] - a[1], b[0] - a[0]))

    def gshut(s, F, u, y, w, h, n, col=GN):
        """บานเกล็ดทาเขียวกางแนบผนัง"""
        s.B(F, u, y, n + .03, (w, h, .05), col)
        s.fine = True
        m = max(3, int(w / .13))
        for i in range(1, m):
            s.B(F, u - w / 2 + w * i / m, y, n + .058, (.012, h * .98, .008), GN2)
        for f in (-.33, .33):
            s.B(F, u, y + h * f, n + .07, (w * .96, .085, .03), srgb(col) * 1.15)
            s.B(F, u, y + h * f, n + .09, (w * .8, .022, .012), IR, "metal")
        s.fine = False

    def dwin(s, F, u, y, w, h, n0=0, shut=True, deep=.16, arch=True, closed=False, nx=4, ny=5, lint=QS, sw=None):
        """หน้าต่างฮอลันดา วงกบเขียว กระจกช่องเล็ก ทับหลังหินโค้ง  y = ขอบล่าง"""
        s.B(F, u, y + h / 2, n0 - deep - .05, (w + .08, h + .06, .05), "#1a2226", "wood")
        for e in (-1, 1):
            s.B(F, u + e * (w / 2 - .035), y + h / 2, n0 - deep, (.08, h, .09), GN)
        for q in (.04, .5, .96):
            s.B(F, u, y + h * q, n0 - deep, (w, .075, .09), GN)
        s.B(F, u, y - .06, n0 + .07, (w + .26, .13, .24), QS, "stone")
        s.fine = True
        if not closed:
            for i in range(1, nx):
                s.B(F, u - w / 2 + w * i / nx, y + h / 2, n0 - deep + .01, (.028, h, .03), "#cfc9b4")
            for i in range(1, ny):
                s.B(F, u, y + h * i / ny, n0 - deep + .01, (w, .026, .03), "#cfc9b4")
        s.fine = False
        if arch:
            for i in range(5):
                q = (i - 2) / 2
                s.B(F, u + q * w * .46, y + h + .10 - .075 * q * q, n0 + .035, (w * .245, .19, .10), srgb(lint) * (1 - .05 * (i % 2)), "stone", -q * .16)
        else:
            s.B(F, u, y + h + .08, n0 + .03, (w + .2, .17, .10), lint, "stone")
        k = sw or w * .5
        if closed:
            for e in (-1, 1):
                s.gshut(F, u + e * w * .25, y + h / 2, w * .5 - .01, h, n0 - .05)
        elif shut:
            for e in (-1, 1):
                s.gshut(F, u + e * (w / 2 + k / 2 + .04), y + h / 2, k, h, n0 + .02)

    def quoin(s, x, z, sx, sz, y0, y1, h=.36, a=.56, b=.34):
        m = int(round((y1 - y0) / h))
        R = random.Random(int(x * 10 + z))
        for i in range(m):
            p, q = (a, b) if i % 2 else (b, a)
            s.bx((x - sx * (p / 2 - .04), y0 + (y1 - y0) * (i + .5) / m, z - sz * (q / 2 - .04)), (p, (y1 - y0) / m - .02, q), srgb(QS) * R.uniform(.86, 1.05), "stone")

    def notch(s, k0, u, hw, zc, yc):
        """เว้นชายคาตรงจั่วหน้าบ้าน: หดกระเบื้องที่ยื่นเลยแนวผนังกลับเข้าไป"""
        for p in s.parts[k0:]:
            V = np.array(p["V"], float)
            m = (np.abs(V[:, 0] - u) < hw) & (V[:, 2] > zc)
            if m.any():
                V[m, 2] = zc - .02
                V[m, 1] = np.maximum(V[m, 1], yc)
                p["V"] = V

    def gutter(s, a, b, down, y0=.3):
        s.tube("t", [a, b], .075, LD, "metal", "body", 7)
        for p in down:
            s.tube("t", [p, (p[0], y0, p[2])], .05, LD, "metal", "body", 7)
            for f in (.25, .6, .9):
                s.bx((p[0], y0 + (p[1] - y0) * f, p[2]), (.15, .05, .15), LD, "metal")

    def dormer(s, x, z, y, w=1.35, h=1.35, d=2.3, col="#cfc8b6"):
        """หน้าต่างหลังคา หน้าหันไป +z"""
        F = s.face(x, z, 0)
        top = lambda u: y + h + (w / 2 + .05 - abs(u)) * .95
        s.cwall(F, -w / 2, w / 2, y - .4, top, .10, col, "wood", 8)
        for e in (-1, 1):
            s.grid("t", [[(x + e * w / 2, q, z - v) for v in (0, d)] for q in (y - .4, y + h)], srgb(col) * .8, "wood", "body", 0, out=(x, y, z - 1))
        s.dwin(F, 0, y + .12, w * .62, h * .84, .12, False, .06, False, False, 3, 4, col)
        s.sub(lambda t: t.tiled(d / 2, w / 2 + .20, w * .56, y + h - .12, seed=int(x * 3) + 9, ridge=False), HF, (x, 0, z - d / 2 + .15))
        s.tube("t", [(x, y + h + w * .56 - .06, z + .15), (x, y + h + w * .56 - .06, z - d + .15)], .09, "#b0532f", "stone", "body", 7)
        for e in (-1, 1):
            s.beam((x, y + h + w * .56 - .12, z + .14), (x + e * (w / 2 + .20), y + h - .14, z + .14), .05, .13, "#e0dac8")

    def neckg(s, F, u, y0, w, H, col, kind, roofd, mat_y, cap=QS):
        """จั่วคอระฆังแบบดัตช์กลางหน้าบ้าน"""
        a = w / 2
        def top(v):
            q = abs(v - u) / a
            if q <= .34:
                return y0 + H
            if q <= .82:
                t = (q - .34) / .48
                return y0 + H * (.80 - .46 * math.sin(t * HF) ** .9 * t ** .3)
            return y0 + H * .30
        s.cwall(F, u - a, u + a, y0 - .2, top, .32, col, kind, 40, .10, [u - a * .34, u + a * .34, u - a * .82, u + a * .82])
        s.B(F, u, y0 + H + .09, -.06, (w * .40, .20, .52), cap, "stone")
        s.B(F, u, y0 + H + .24, -.06, (w * .28, .12, .42), QS2, "stone")
        for e in (-1, 1):
            Q = [(u + e * a * q, top(u + e * a * q)) for q in np.linspace(.36, .815, 9)]
            G = []
            for i, (a_, b_) in enumerate(Q):
                p, q = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]
                l = math.hypot(q[0] - p[0], q[1] - p[1])
                nx, ny = -(q[1] - p[1]) / l * e, (q[0] - p[0]) / l * e
                nx, ny = (nx, ny) if ny > 0 else (-nx, -ny)
                G.append([(F(a_ + nx * h, k)[0], b_ + ny * h, F(a_ + nx * h, k)[1]) for h, k in ((-.03, .17), (.12, .17), (.12, -.29), (-.03, -.29), (-.03, .17))])
            s.grid("t", G, cap, "stone", "body", 0, out=np.mean(np.asarray(G).reshape(-1, 3), 0))
            s.B(F, u + e * a * .92, y0 + H * .30 + .08, -.06, (a * .30, .16, .50), cap, "stone")
        x, z = F(u, -roofd / 2 - .28)
        s.sub(lambda t: t.tiled(roofd / 2, a * .84, H * .50, y0 + H * .10, seed=5, ridge=False), HF + F.ry, (x, 0, z))
        x0, z0 = F(u, -.1)
        x1, z1 = F(u, -roofd)
        s.tube("t", [(x0, y0 + H * .62, z0), (x1, y0 + H * .62, z1)], .10, "#b0532f", "stone", "body", 7)


def _apron(s, x0, x1, z0, z1, seed=1):
    """ลานหินขอบรอบตึก"""
    R = random.Random(seed)
    s.bx(((x0 + x1) / 2, -.12, (z0 + z1) / 2), (x1 - x0, .28, z1 - z0), "#6f685b", "stone")
    nx, nz = int((x1 - x0) / .62), int((z1 - z0) / .46)
    for j in range(nz):
        for i in range(nx):
            a, b = x0 + (x1 - x0) * (i + (.5 if j % 2 else 0)) / nx, z0 + (z1 - z0) * j / nz
            c = min(x1, a + (x1 - x0) / nx)
            d = b + (z1 - z0) / nz
            if x0 + 1.6 < a < x1 - 2 and z0 + 1.6 < b < z1 - 2.6:
                continue
            h = .035 + R.uniform(-.01, .012)
            s.grid("t", [[(p, h, q) for p in (a + .015, c - .015)] for q in (b + .015, d - .015)], srgb(("#a19a89", "#928b7b", "#aea692", "#8a8475")[R.randrange(4)]) * R.uniform(.9, 1.08), "stone", "body", 0, out=(a, -5, b))


# ================= ตึกอิฐใหญ่จั่วขั้นบันได =================
def d_manor():
    s = Du("dmanor")
    s.plain = True
    L, D, P0, G, H = 18.0, 8.4, .42, 6.7, 4.9
    _apron(s, -L / 2 - .9, L / 2 + .9, -D / 2 - .8, D / 2 + 2.1)
    s.blocks(-L / 2 - .10, L / 2 + .10, -D / 2 - .10, D / 2 + .10, -.3, P0, QS2, 3)
    fr, bk = s.face(0, D / 2, 0), s.face(0, -D / 2, math.pi)
    X = (-7.35, -4.75, 4.75, 7.35)
    lo = [(x, 1.12, 1.15, 1.55, 0) for x in X] + [(e * 2.35, .52, 1.45, .95, 0) for e in (-1, 1)]
    up = [(x, 1.12, 4.25, 1.55, 0) for x in X] + [(e * 2.35, .52, 4.45, .95, 0) for e in (-1, 1)]
    P = dict(peel=-4, st=.42, brick=RB, col=QS2)
    s.pwall(fr, -L / 2, L / 2, P0, G, [(0, 1.7, P0, 2.65, 1), (0, 1.25, 4.05, 1.85, 0)] + lo + up, .3, seed=41, **P)
    s.pwall(bk, -L / 2, L / 2, P0, G, [(x, 1.12, y, 1.55, 0) for x in (-6.4, -2.2, 2.2, 6.4) for y in (1.15, 4.25)], .3, seed=42, **P)
    for u, w, y, h, _ in lo + up:
        if w > .8:
            s.dwin(fr, u, y, w, h)
        else:
            s.dwin(fr, u, y, w, h, 0, False, arch=False, nx=2, ny=3)
    for x in (-6.4, -2.2, 2.2, 6.4):
        for y in (1.15, 4.25):
            s.dwin(bk, x, y, 1.12, 1.55)
    s.dwin(fr, 0, 4.05, 1.25, 1.85, sw=.72)
    # ประตูโค้งกรอบหิน
    s.B(fr, 0, P0 + 1.35, -.22, (1.8, 2.8, .05), "#14100c")
    s.gshut(fr, -.42, P0 + 1.28, .84, 2.55, -.20)
    s.gshut(fr, .42, P0 + 1.28, .84, 2.55, -.20)
    s.B(fr, 0, P0 + 2.42, -.15, (1.7, .1, .1), GN2)
    for e in (-1, 1):
        for i in range(5):
            s.B(fr, e * (1.04 + .05 * (i % 2)), P0 + .19 + i * .37, .06, (.40 + .10 * (i % 2), .35, .18), srgb(QS) * (.92 + .05 * (i % 3)), "stone")
    for i in range(9):
        a = math.pi * (i + .5) / 9
        s.B(fr, 1.06 * math.cos(a), P0 + 1.80 + 1.06 * math.sin(a), .06, (.40, .35, .18), srgb(QS) * (.92 + .05 * (i % 3)), "stone", a)
    s.bx((0, .24, D / 2 + .45), (2.3, .36, .8), QS2, "stone")
    s.bx((0, .12, D / 2 + .95), (2.7, .18, .5), QS2, "stone")
    # จั่วขั้นบันไดสองข้าง
    nst, hw = 6, D / 2 + .30
    st = hw / nst
    y_ = [G + H + .95 - k * (H + .75) / (nst - 1) for k in range(nst)]
    top = lambda u: y_[min(nst - 1, int(abs(u) / st + 1e-6))]
    for e in (1, -1):
        F = s.face(e * L / 2, 0, e * HF)
        s.cwall(F, -hw, hw, P0, top, .42, RB, "brick", 24, .04, [q * st * k for q in (-1, 1) for k in range(1, nst)])
        for k in range(nst):
            for q in ((1,) if not k else (-1, 1)):
                u, w = (0, 2 * st) if not k else (q * st * (k + .5), st)
                s.B(F, u, y_[k] + .08, -.17, (w + .12, .17, .62), srgb(QS) * (.95 + .04 * (k % 2)), "stone")
        for u, y, w, h in ((-2.2, 1.15, 1.05, 1.5), (2.2, 1.15, 1.05, 1.5), (-2.2, 4.25, 1.05, 1.5), (2.2, 4.25, 1.05, 1.5), (0, 7.75, .85, 1.25)):
            s.dwin(F, u, y, w, h, .22, deep=.12)
        for u, y in ((0, 5.2), (0, 2.4), (-1.7, 7.4), (1.7, 7.4), (0, 10.2)):
            s.anchor(F, u, y, .08)
        for q in (-1, 1):
            s.quoin(e * (L / 2 + .06), q * (D / 2 + .06), e, q, P0, G)
        s.B(F, 0, 3.72, .07, (2 * hw, .13, .12), QS2, "stone")
    for u in (-6.05, 6.05, -3.3, 3.3, 1.55, -1.55):
        s.anchor(fr, u, 3.5)
    s.B(fr, 0, G - .06, .10, (L, .2, .24), QS, "stone")
    s.B(bk, 0, G - .06, .10, (L, .2, .24), QS, "stone")
    k0 = len(s.parts)
    s.tiled(L / 2 - .10, D / 2 + .48, H, G - .22, seed=2)
    s.notch(k0, 0, 1.72, D / 2 - .28, G)
    s.neckg(fr, 0, G, 3.7, 3.9, RB, "brick", 4.3, 0)
    s.dwin(fr, 0, G + .45, .92, 1.35, .12, False, .08, True, True)
    s.anchor(fr, 0, G + 2.9, .14, .5)
    for x in (-5.3, 5.3):
        s.dormer(x, D / 2 - .75, G + .85)
        s.sub(lambda t: t.dormer(-x, D / 2 - .75, G + .85), math.pi)
    for z, F in ((D / 2 + .52, 1), (-D / 2 - .52, -1)):
        s.gutter((-L / 2 + .1, G - .25, z), (-1.95 if F > 0 else L / 2 - .1, G - .25, z), [])
        if F > 0:
            s.gutter((1.95, G - .25, z), (L / 2 - .1, G - .25, z), [])
    for x in (-L / 2 + .75, L / 2 - .75):
        s.gutter((x, G - .3, D / 2 + .45), (x, G - .5, D / 2 + .12), [(x, G - .5, D / 2 + .12)])
    s.bx((0, 3.4, 0), (L - 1.2, 6, D - 1.4), "#161210")
    # สินค้าหน้าตึก
    z = D / 2 + .95
    s.bar(-8.3, z - .1, .42, 1.05, .04)
    s.crate2(-7.4, .04, z, .72, .1); s.crate2(-6.4, .04, z + .05, .85, -.06)
    s.crate2(-3.4, .04, z - .1, .66, .15); s.bar(-2.5, z, .40, .98, .04)
    s.bar(2.3, z, .40, 1.05, .04); s.jar(3.1, z + .1, .24, .04, "#8a6844")
    s.sacks(4.3, z, .04, (3, 2, 1), HF, 2); s.sacks(5.5, z + .1, .04, (3, 2), HF, 4)
    s.jar(6.5, z + .1, .26, .04, "#7a5236"); s.bar(7.3, z, .38, .9, .04)
    for i, zz in enumerate((-1.6, -.7, .4)):
        (s.crate2(L / 2 + .62, .04, zz, .66, .1) if i == 2 else s.lathe("t", [(.24, 0), (.34, .22), (.32, .5), (.15, .70), (.13, .74), (.21, .86), (.001, .82)], (L / 2 + .6, .04, zz), "#b9a37a", "cloth", "body", 14))
    return s


# ================= ตึกปูนขาวซุ้มโค้งกับปีกอิฐ =================
def d_plaster():
    s = Du("dplaster")
    s.plain = True
    L, D, P0, G, H = 12.4, 8.0, .40, 6.5, 5.0
    xw, Lw, Dw, Gw, Hw = L / 2, 6.0, 6.0, 4.9, 2.9
    _apron(s, -L / 2 - .8, L / 2 + Lw + .8, -D / 2 - .7, D / 2 + 2.0, 4)
    s.blocks(-L / 2 - .10, L / 2 + .10, -D / 2 - .10, D / 2 + .10, -.3, P0 + .2, QS2, 5)
    fr, bk = s.face(0, D / 2, 0), s.face(0, -D / 2, math.pi)
    P = dict(peel=1.02, st=.36, brick="#b0674a", col=WP, base=.5)
    up = [(x, 1.05, 4.2, 1.5, 0) for x in (-5.0, -2.75, -.5, 1.75, 4.6)]
    lo = [(-5.0, 1.05, 1.2, 1.5, 0), (-2.75, 1.05, 1.2, 1.5, 0), (2.55, 1.0, 1.4, 1.2, 0), (4.75, 1.05, P0 + .02, 2.25, 0)]
    s.pwall(fr, -L / 2, L / 2, P0, G, [(-.35, 1.9, P0 + .02, 2.75, 1)] + up + lo, .34, seed=51, **P)
    s.pwall(bk, -L / 2, L / 2, P0, G, [(x, 1.05, y, 1.5, 0) for x in (-4.4, 0, 4.4) for y in (1.2, 4.2)], .34, seed=52, **P)
    for i, (u, w, y, h, _) in enumerate(up):
        s.dwin(fr, u, y, w, h, arch=False, closed=i == 3)
    for u, w, y, h, _ in lo[:3]:
        s.dwin(fr, u, y, w, h, 0, u < 0, arch=False)
    for x in (-4.4, 0, 4.4):
        for y in (1.2, 4.2):
            s.dwin(bk, x, y, 1.05, 1.5, arch=False)
    # ซุ้มโค้งลอด ประตูไม้
    s.bx((-.35, P0 + 1.35, D / 2 - 1.5), (1.9, 2.7, .08), "#1b1510")
    for e in (-1, 1):
        s.bx((-.35 + e * .98, P0 + 1.35, D / 2 - .9), (.06, 2.7, 1.3), "#8f8776", "stone")
        for i in range(5):
            s.B(fr, -.35 + e * (1.14 + .04 * (i % 2)), P0 + .2 + i * .36, .07, (.40 + .08 * (i % 2), .34, .18), srgb(QS2) * (.95 + .05 * (i % 3)), "stone")
    for i in range(11):
        a = math.pi * (i + .5) / 11
        s.B(fr, -.35 + 1.15 * math.cos(a), P0 + 1.82 + 1.15 * math.sin(a), .07, (.38, .32, .18), srgb(QS2) * (.95 + .05 * (i % 3)), "stone", a)
    s.board(fr, 4.75 - .5, P0 + 1.13, -.16, 1.0, 2.2, a=0, col="#6a4630")
    for i in range(2):
        s.bx((4.75, .30 - .15 * i, D / 2 + .35 + .38 * i), (1.7 + .3 * i, .30 - .1 * i, .42), QS2, "stone")
    # กันสาดผ้าลายทาง
    n = 13
    for i in range(n):
        x0, x1 = 1.65 + 4.3 * i / n, 1.65 + 4.3 * (i + 1) / n
        Q = [[(x, 3.45 - .85 * v - .05 * math.sin(v * 3.1) , D / 2 + .05 + 1.45 * v) for x in (x0, x1)] for v in np.linspace(0, 1, 5)]
        Q.append([(x, 2.36 - (.05 if i % 2 else 0), D / 2 + 1.53) for x in (x0, x1)])
        s.grid("t", Q, "#e2d8c2" if i % 2 else "#b8653f", "cloth", "body", .012, out=(x0, -3, D / 2))
    for x in (1.7, 5.9):
        s.tube("t", [(x, 2.58, D / 2 + 1.48), (x, 2.45, D / 2 + .05)], .022, IR, "metal", "body", 6)
    s.tube("t", [(1.6, 2.58, D / 2 + 1.5), (6.0, 2.58, D / 2 + 1.5)], .026, DW, "wood", "body", 6)
    s.B(fr, 0, 3.72, .06, (L + .1, .16, .16), QS, "stone")
    s.B(fr, 0, G - .05, .08, (L, .18, .2), QS, "stone")
    # จั่วข้างสันปูนเรียบ ปลายปล่อง
    hw = D / 2 + .28
    def gable(cx, e, hw, y0, G, H, col, kind, us, peel):
        F = s.face(cx, 0, e * HF) if us is None else s.face(cx, us, e * HF)
        yt = G + H + .55
        top = lambda u: yt + .75 if abs(u) < .52 else max(G + .35, yt - (abs(u) - .52) / (hw - .52) * (H + .2))
        s.cwall(F, -hw, hw, y0, top, .40, col, kind, 30, .04, [-.52, .52])
        s.B(F, 0, yt + .82, -.16, (1.24, .16, .60), QS, "stone")
        for q in (-1, 1):
            A = [(q * .55, yt - .02), (q * (hw - .42), G + .72)]
            s.cope(F, A if q > 0 else A[::-1], -.16, .58, .16, QS)
            s.B(F, q * (hw - .16), G + .46, -.16, (.56, .24, .60), QS, "stone")
        return F
    for e in (1, -1):
        F = gable(e * L / 2, e, hw, P0, G, H, WP, "stone", None, 1)
        R = random.Random(e + 5)
        for _ in range(9):                                      # ปูนหลุดเห็นอิฐ
            u, y = R.uniform(-3.4, 3.4), R.uniform(1.0, 8.2)
            if y > G and abs(u) > 1.8:
                continue
            w, h = R.uniform(.3, .9), R.uniform(.2, .6)
            V = [(F(u, .055)[0], y, F(u, .055)[1])] + [(F(u + w * math.cos(a) * r, .055)[0], y + h * math.sin(a) * r, F(u + w * math.cos(a) * r, .055)[1]) for a, r in [(k * .5236, R.uniform(.5, 1.05)) for k in range(12)]]
            Uv = [(u, y)] + [(u + w * math.cos(k * .5236), y + h * math.sin(k * .5236)) for k in range(12)]
            Q = [(0, k + 1, (k + 1) % 12 + 1) for k in range(12)]
            V = np.array(V)
            if np.cross(V[1] - V[0], V[2] - V[0]) @ F.n < 0:
                Q = [q[::-1] for q in Q]
            s.add("t", V, Q, Uv, "#a86247", "brick")
        s.dwin(F, .3, G + 1.0, .72, 1.05, .05, False, .02, False, True)
        for y in (1.2, 4.2):
            for u in ((-2.2, 2.2) if e < 0 else ()):
                s.dwin(F, u, y, 1.0, 1.45, .20, deep=.12, arch=False)
        for q in (-1, 1):
            s.quoin(e * (L / 2 + .06), q * (D / 2 + .06), e, q, P0, 3.65)
    k0 = len(s.parts)
    s.tiled(L / 2 - .10, D / 2 + .42, H, G - .2, seed=7)
    s.notch(k0, -.5, 1.62, D / 2 - .28, G)
    s.neckg(fr, -.5, G, 3.5, 3.7, WP, "stone", 4.2, 0)
    s.dwin(fr, -.5, G + .5, .85, 1.25, .12, False, .08, False, True)
    s.B(fr, -.5, G + 2.6, .13, (.34, .34, .05), "#8a4a34", "stone", math.pi / 4)
    for u in (-1.75, .75):
        s.anchor(fr, u, G - .6, .06, .5)
    s.gutter((-L / 2 + .1, G - .24, D / 2 + .47), (-2.35, G - .24, D / 2 + .47), [])
    s.gutter((1.4, G - .24, D / 2 + .47), (L / 2 - .1, G - .24, D / 2 + .47), [])
    for x in (-L / 2 + .62, L / 2 - .62):
        s.gutter((x, G - .3, D / 2 + .42), (x, G - .5, D / 2 + .13), [(x, G - .5, D / 2 + .13)])
    # ปีกอิฐ
    zc = -.55
    wf, wb = s.face(xw + Lw / 2, zc + Dw / 2, 0), s.face(xw + Lw / 2, zc - Dw / 2, math.pi)
    s.blocks(xw, xw + Lw + .1, zc - Dw / 2 - .1, zc + Dw / 2 + .1, -.3, P0, QS2, 6)
    B = dict(peel=-4, st=.42, brick=RB, col=QS2)
    hf = [(-1.9, .85, 1.1, 1.3, 0), (1.9, .85, 1.1, 1.3, 0), (0, 1.05, P0 + .02, 2.1, 0), (-1.9, .85, 3.25, 1.2, 0), (0, .85, 3.25, 1.2, 0), (1.9, .85, 3.25, 1.2, 0)]
    s.pwall(wf, -Lw / 2, Lw / 2, P0, Gw, hf, .3, seed=61, **B)
    s.pwall(wb, -Lw / 2, Lw / 2, P0, Gw, [], .3, seed=62, **B)
    for i, (u, w, y, h, _) in enumerate(hf):
        if i != 2:
            s.dwin(wf, u, y, w, h, 0, False, arch=False, nx=3, ny=4)
    s.gshut(wf, 0, P0 + 1.07, 1.05, 2.1, -.16)
    s.B(wf, 0, P0 + 2.22, .04, (1.45, .2, .14), QS, "stone")
    for i in range(2):
        x, z = wf(0, .3 + .36 * i)
        s.bx((x, .28 - .14 * i, z), (1.6 + .3 * i, .28 - .1 * i, .42), QS2, "stone")
    F = gable(xw + Lw, 1, Dw / 2 + .25, P0, Gw, Hw, RB, "brick", zc, 0)
    for u, y, sh in ((-1.5, 1.1, 0), (1.5, 1.1, 0), (0, 3.2, 1)):
        s.dwin(F, u, y, .85, 1.3, .18, bool(sh), .10, False, nx=3, ny=4)
    s.dwin(F, 0, Gw + .75, .55, .7, .05, False, .02, False, True)
    s.sub(lambda t: t.tiled(Lw / 2 - .05, Dw / 2 + .40, Hw, Gw - .2, seed=9), 0, (xw + Lw / 2, 0, zc))
    s.gutter((xw + .1, Gw - .24, zc + Dw / 2 + .45), (xw + Lw - .1, Gw - .24, zc + Dw / 2 + .45), [])
    s.bx((0, 3.3, 0), (L - 1.2, 5.8, D - 3.4), "#161210")
    s.bx((xw + Lw / 2, 2.6, zc), (Lw - 1.0, 4.2, Dw - 1.2), "#161210")
    s.bar(3.4, D / 2 + 1.35, .34, .85, .04); s.crate2(2.4, .04, D / 2 + .8, .66, .1); s.sacks(1.55, D / 2 + .85, .04, (2, 1), 0, 7)
    return s


# ================= เรือนไทยชานกว้าง =================
def d_thai():
    s = Du("dthai")
    L, W, F, H, D = 9.2, 4.6, 2.5, 2.7, 3.5
    R = random.Random(4)
    x0, x1, zf = -L / 2 - .2, L / 2 + 1.6, W / 2 + D
    xs = np.linspace(-L / 2 + .12, L / 2 - .12, 5)
    for x in xs:
        for z in (-W / 2 + .1, 0, W / 2 - .1):
            s.post(x, z, 0, F + (H if z else 0), .15, DW)
    for x in list(xs) + [x1 - .12]:
        s.post(x, zf - .12, 0, F + (1.05 if x > 3 else .0), .14, DW)
        if x > L / 2:
            for z in (-W / 2 + .1, W / 2 - .1):
                s.post(x, z, 0, F + 1.05, .14, DW)
    for z in (-W / 2, 0, W / 2, zf - .1):
        s.beam((x0, F - .30, z), (x1, F - .30, z), .13, .20, DW2)
    for x in list(xs) + [x1 - .1]:
        s.beam((x, F - .16, -W / 2 - .2), (x, F - .16, zf), .11, .16, DW2)
    n = 32
    for i in range(n):
        z = -W / 2 - .1 + (W + D + .1) * (i + .5) / n
        s.bx(((x0 + x1) / 2, F - .05, z), (x1 - x0, .07, (W + D + .1) / n - .012), srgb(GW if z > W / 2 else DW3) * R.uniform(.84, 1.12))
    s.panels((-L / 2, W / 2), (L / 2, W / 2), F, H, 12, col=DW3, holes=[(1, 0, 2, "win"), (4, 0, 2, "door"), (6, 0, 2, "door"), (9, 0, 2, "win")])
    s.panels((L / 2, W / 2), (L / 2, -W / 2), F, H, 6, col=DW3, holes=[(3, 0, 2, "win")])
    s.panels((L / 2, -W / 2), (-L / 2, -W / 2), F, H, 12, col=DW3, holes=[(2, 0, 2, "win"), (6, 0, 2, "win"), (9, 0, 2, "win")])
    s.panels((-L / 2, -W / 2), (-L / 2, W / 2), F, H, 6, col=DW3, holes=[(1, 0, 2, "win"), (4, 0, 2, "win")])
    y = F + H
    TX_ = "#b5552f"
    s.gable_roof(L + 1.1, W + .5, 4.6, y + .62, c=1.72, col=TX_, gable="panel", spire=1.35, board=.30, hook=1.3)
    s.kbar([np.array([a, y + .62 + 4.6 + .02 + .10 * (abs(a) / (L / 2)) ** 2.4, 0]) for a in np.linspace(-L / 2 - .3, L / 2 + .3, 13)], .24, .26, WP)
    s.skirt(-L / 2 - .3, L / 2 + .3, -W / 2 - .22, W / 2 + .22, 1.05, 1.0, y + .68, y - .25, TX_)
    # พะไลคลุมชาน
    a0, a1, b0, b1 = -L / 2 - 1.2, L / 2 + 1.2, W / 2 + 1.1, W / 2 + 2.75
    G = np.array([[(x, y - .24 - .95 * v ** .92 + .07 * abs(2 * (x - a0) / (a1 - a0) - 1) ** 6 * v, b0 + (b1 - b0) * v) for x in np.linspace(a0, a1, 15)] for v in np.linspace(0, 1, 5)])
    s.grid("t", G, TX_, "tile", "body", 0, out=(0, 0, 0))
    s.grid("t", G - [0, .08, 0], W4, "wood", "body", 0, out=(0, 9, 0))
    for i in range(14):
        s.beam(G[-1][i] - [0, .04, 0], G[-1][i + 1] - [0, .04, 0], .05, .14, DW2)
    for i in range(15):
        s.beam(G[0][i] - [0, .14, 0], G[4][i] - [0, .14, 0], .055, .07, DW2)
    for e in (0, -1):
        s.tube("t", [G[v][e] + [0, .05, 0] for v in range(5)], [.07] * 5, WP, "stone", "body", 7)
    for x in np.linspace(a0 + .5, a1 - .5, 5):
        s.post(x, b1 - .30, F - .1, y - 1.08, .10, DW2, False, 10)
        for q in (-1, 1):
            s.beam((x, y - 1.75, b1 - .30), (x + q * .45, y - 1.16, b1 - .30), .07, .09, DW2)
    s.beam((a0 + .2, y - 1.10, b1 - .30), (a1 - .2, y - 1.10, b1 - .30), .10, .15, DW2)
    for x in xs:                                               # ค้ำยัน
        s.beam((x, y - .9, -W / 2 - .06), (x, y - .22, -W / 2 - .85), .08, .14, DW2)
    # ราวระเบียง บันไดหลังคาเล็ก
    seen = set()
    def rail(a, b):
        a, b = np.array([a[0], F, a[1]], float), np.array([b[0], F, b[1]], float)
        l = np.linalg.norm(b - a)
        s.beam(a + [0, .95, 0], b + [0, .95, 0], .12, .09, DW)
        s.beam(a + [0, .14, 0], b + [0, .14, 0], .07, .09, DW)
        m = max(1, int(round(l / 1.9)))
        for i in range(m + 1):
            p = a + (b - a) * i / m
            if (round(p[0], 1), round(p[2], 1)) in seen:
                continue
            seen.add((round(p[0], 1), round(p[2], 1)))
            s.bx(p + [0, .56, 0], (.15, 1.18, .15), DW2)
            s.bx(p + [0, 1.17, 0], (.21, .07, .21), DW)
        s.fine = True
        k = int(l / .20)
        for i in range(1, k):
            p = a + (b - a) * i / k
            s.bx(p + [0, .55, 0], (.045, .74, .045), DW3)
        s.fine = False
    sx, ze = 2.4, zf - .06
    rail((x0 + .06, ze), (sx - .78, ze)); rail((sx + .78, ze), (x1 - .06, ze)); rail((x1 - .06, ze), (x1 - .06, -W / 2)); rail((x1 - .06, -W / 2), (L / 2 + .1, -W / 2)); rail((x0 + .06, W / 2 + .1), (x0 + .06, ze))
    s.stairs(sx, zf + .02, F - .02, 1.45, 2.7, 10)
    for e in (-1, 1):
        s.post(sx + e * .80, ze, F, F + 2.05, .075, DW2, False, 8)
    s.gable_roof(1.55, 2.1, .62, F + 1.98, ax="z", c=1.35, col=TX_, gable="panel", spire=.32, board=.12, hook=.5, zc=sx, x0=ze + .05)
    s.jar(-3.2, W / 2 + 1.0, .30, F, "#7a3f2a"); s.jar(5.3, 2.6, .33, F, "#7a3f2a"); s.basket(5.4, 1.5, .34, .36, F)
    s.bx((.2, F + .42, W / 2 + .7), (1.2, .06, .5), DW)
    for q in (-.5, .5):
        s.bx((.2 + q, F + .2, W / 2 + .7), (.07, .4, .42), DW2)
    s.jar(3.9, zf + .5, .36, 0, "#7a3f2a"); s.jar(-3.6, .8, .34, 0, "#6e4a2e"); s.jar(-2.9, .4, .28, 0, "#7a3f2a")
    s.bar(-.8, -.6, .34, .85); s.bar(0, -.4, .34, .85); s.sacks(3.2, -.4, 0, (3, 2), 0, 3); s.crate2(1.3, 0, .3, .8, .2)
    s.lantern(1.2, F + 1.55, b1 - .3)
    return s


# ================= กระท่อมมุงจาก กับเรือนแพ =================
def _cottage(name, raft):
    s = Du(name)
    s.step = 1.5
    L, W, F, H = 5.8, 3.9, (.98 if not raft else .62), 2.05
    BM = "#a98a52"
    R = random.Random(3 + raft)
    if raft:                                                    # ลูกบวบไม้ไผ่กับพื้นแพ
        for i in range(9):
            z = -3.2 + i * .85
            s.tube("t", [(-4.4, .12, z), (4.4, .12, z)], .27, srgb("#8f7a4a") * R.uniform(.8, 1.1), "bark", "body", 9)
        for x in np.linspace(-4.1, 4.1, 5):
            s.beam((x, .44, -3.6), (x, .44, 4.0), .14, .14, DW2)
        _planks(s, -4.4, 4.4, -3.5, 4.0, F, .26, 5, "x")
    else:
        for x in np.linspace(-L / 2 + .1, L / 2 - .1, 3):
            for z in (-W / 2 + .1, W / 2 - .1):
                s.log((x, -.3, z), (x, F, z), .14, int(x * 3), seg=9)
        for x in (-L / 2 + .2, -.9, 1.0):
            s.log((x, -.3, W / 2 + 2.0), (x, F + (.8 if x < 1 else .75), W / 2 + 2.0), .11, 2, seg=8)
        _planks(s, -L / 2 - .15, L / 2 + .15, -W / 2 - .15, W / 2 + .12, F, .24, 6)
        _planks(s, -L / 2 - .05, 1.15, W / 2 + .12, W / 2 + 2.2, F - .04, .24, 8)
        for z in (-W / 2, W / 2, W / 2 + 2.0):
            s.log((-L / 2 - .2, F - .18, z), (L / 2 + .2 if z < W else 1.2, F - .18, z), .085, 1, seg=7)
    s.bx((0, F + H * .5, 0), (L - .3, H, W - .3), "#1a120c")
    def weave(F_, u0, u1, y0, y1, hole=()):
        """ฝาไม้ไผ่สานลายสอง"""
        nx, ny = max(2, int((u1 - u0) / .085)), max(2, int((y1 - y0) / .085))
        V, Q, U, C = [], [], [], []
        for j in range(ny):
            for i in range(nx):
                a, b = u0 + (u1 - u0) * i / nx, y0 + (y1 - y0) * j / ny
                if any(h[0] < a + .04 < h[1] and h[2] < b + .04 < h[3] for h in hole):
                    continue
                k = len(V)
                d = (i + (j if (i // 8) % 2 else -j)) % 4 < 2
                for p, q in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    x, z = F_(a + p * (u1 - u0) / nx, .045 + (.012 if d else 0))
                    V.append((x, b + q * (y1 - y0) / ny, z))
                    U.append((a + p * .085, b + q * .085) if d else (b + q * .085, a + p * .085))
                    C.append(srgb("#c8a869" if d else "#a5854c") * (.94 + .1 * ((i * 7 + j * 3) % 5) / 5))
                Q.append((k, k + 1, k + 2, k + 3))
        V = np.array(V)
        if np.cross(V[1] - V[0], V[3] - V[0]) @ F_.n < 0:
            Q = [q[::-1] for q in Q]
        s.add("t", V, Q, U, np.array(C), "straw")
    def fbam(F_, a, b, r=.05):
        p, q = F_(a[0], .08), F_(b[0], .08)
        s.bam((p[0], a[1], p[1]), (q[0], b[1], q[1]), r, int(a[0] * 7), 7)
    fr = s.face(0, W / 2, 0)
    dr, wn = (-1.95, -1.05, F, F + 1.72), (1.05, 1.95, F + .70, F + 1.55)
    weave(fr, -L / 2, L / 2, F, F + H, [dr, wn])
    for u in (-L / 2, -2.0, -1.0, 0, 1.0, 2.0, L / 2):
        fbam(fr, (u, F), (u, F + H), .06)
    for y in (F + .06, F + .62, F + H - .05):
        for a, b in ((-L / 2, -2.0), (-1.0, L / 2)):
            fbam(fr, (a, y), (b, y), .045)
    s.board(fr, -1.0, F + .86, .05, .86, 1.68, a=1.25, col="#6a4a33", iron=False)
    for e in (-1, 1):
        s.B(fr, 1.5 + e * .72, F + 1.12, .10, (.44, .86, .05), "#7a5a3c")
        s.B(fr, 1.5 + e * .72, F + 1.12, .13, (.34, .7, .02), "#8d6a48")
    for e in (1, -1):
        G_ = s.face(e * L / 2, 0, e * HF)
        weave(G_, -W / 2, W / 2, F, F + H, [(-.4, .4, F + .75, F + 1.45)] if e > 0 else [])
        for u in (-W / 2, -.55, .55, W / 2):
            fbam(G_, (u, F), (u, F + H), .06)
        for y in (F + .06, F + .62, F + H - .05):
            fbam(G_, (-W / 2, y), (W / 2, y), .045)
        if e > 0:
            s.B(G_, 0, F + 1.1, .07, (.8, .7, .04), "#7a5a3c")
    G_ = s.face(0, -W / 2, math.pi)
    weave(G_, -L / 2, L / 2, F, F + H)
    for u in np.linspace(-L / 2, L / 2, 6):
        fbam(G_, (u, F), (u, F + H), .06)
    # หลังคาจากซ้อนชั้น ปลายฟู
    y0, HR, B, A = F + H - .42, 2.95, W / 2 + .95, L / 2 + .75
    def thatch(P, rows, seed, a0=-A, a1=A):
        """P(a, t) t = 0 สัน 1 ชาย"""
        Q = random.Random(seed)
        N = 34
        for k in range(rows):
            t0, t1 = max(0, k / rows - .05), (k + 1) / rows + .02
            G = []
            for v, o in ((0, .04), (.5, .09), (.86, .15), (1, .17)):
                G.append([P(a0 + (a1 - a0) * i / N, t0 + (t1 - t0) * v + (Q.uniform(-.02, .035) if v == 1 else 0)) + np.array([0, o, 0]) for i in range(N + 1)])
            c = srgb(("#bd9a58", "#a98849", "#c7a765")[k % 3]) * Q.uniform(.92, 1.08)
            s.grid("t", G, c, "straw", "body", 0, out=np.mean(np.asarray(G).reshape(-1, 3), 0) - [0, 2, 0])
            for i in range(N * 3):                              # ปอยฟางห้อย
                a = a0 + (a1 - a0) * (i + Q.random()) / (N * 3)
                L_ = Q.uniform(.10, .24)
                p, q = P(a, t1 - .10) + [0, .17, 0], P(a + Q.uniform(-.05, .05), t1 + L_ * .45) + [0, .11, 0]
                w = Q.uniform(.018, .034)
                s.add("t", [p + [-w, 0, 0], p + [w, 0, 0], q], [(0, 1, 2)] if np.cross([2 * w, 0, 0], q - p)[1] > 0 else [(0, 2, 1)], [(0, 0), (.06, 0), (.03, .3)], c * Q.uniform(.75, 1.2), "straw")
    for sg in (1, -1):
        thatch(lambda a, t, sg=sg: np.array([a, y0 + HR * max(0, 1 - t) ** 1.08, sg * B * t]), 5, 11 + sg)
        s.grid("t", [[(a, y0 + HR * max(0, 1 - t) ** 1.08 - .03, sg * B * t) for a in (-A + .04, A - .04)] for t in np.linspace(0, 1, 6)], "#5c4526", "straw", "body", 0, out=(0, y0 + 9, sg * 9))
    for e in (1, -1):                                          # จั่วสาน กับชายคาข้าง
        F_ = s.face(e * (L / 2 + .02), 0, e * HF)
        Vg = [[(F_(u * (1 - v) * (W / 2 + .1), .05)[0], F + H + v * (HR - .55), F_(u * (1 - v) * (W / 2 + .1), .05)[1]) for u in np.linspace(-1, 1, 9)] for v in np.linspace(0, .98, 7)]
        s.grid("t", Vg, "#b8965a", "straw", "body", 0, out=(0, F + H, 0))
        for q in (-1, 1):
            p = F_(q * (W / 2 + .1), .10)
            t = F_(0, .10)
            s.bam((p[0], F + H, p[1]), (t[0], F + H + HR - .55, t[1]), .05, 2, 7)
        fbam(F_, (-W / 2, F + H), (W / 2, F + H), .055)
        fbam(F_, (0, F + H), (0, F + H + HR - .6), .045)
        k0 = len(s.parts)
        thatch(lambda a, t: np.array([a, F + H + .55 - .85 * t, .05 + 1.0 * t]), 2, 21 + e, -W / 2 - .35, W / 2 + .35)
        c, n = math.cos(e * HF), math.sin(e * HF)
        for p in s.parts[k0:]:
            V = np.asarray(p["V"], float)
            p["V"] = np.c_[V[:, 0] * c + V[:, 2] * n, V[:, 1], -V[:, 0] * n + V[:, 2] * c] + [e * L / 2, 0, 0]
    for sg in (1, -1):                                         # ราวทับสัน ไม้ไขว้
        for t in (.07, .20):
            p = lambda a: (a, y0 + HR * max(0, 1 - t) ** 1.08 + .20, sg * B * t)
            s.bam(p(-A - .05), p(A + .05), .042, 3, 7)
    for i, a in enumerate(np.linspace(-A + .05, A - .05, 7)):
        for sg in (1, -1):
            f = lambda t: y0 + HR * max(0, 1 - t) ** 1.08 + .26
            s.tube("t", [(a, y0 + HR + .62, -sg * .30), (a, f(.05), sg * .10), (a, f(.34), sg * B * .34)], .044, LG[i % 4], "wood", "body", 7)
    if raft:
        z = 3.2
        s.bar(3.4, 2.9, .36, .9, F); s.bar(3.5, 2.1, .36, .9, F); s.sacks(-3.4, 2.8, F, (3, 2), 0, 2); s.jar(2.4, 3.1, .30, F, "#7a3f2a")
        s.basket(-3.5, -2.6, .32, .45, F); s.crate2(2.0, F, -2.7, .7, .1)
        for x, zz in ((-4.2, 3.8), (4.2, 3.8), (4.2, -3.3), (-4.2, -3.3)):
            s.log((x, -2.6, zz), (x, 1.75, zz), .12, 3, seg=8)
        s.tube("t", [(-4.2, 1.2, 3.8), (-3, .95, 3.85), (-1.8, 1.15, 3.8)], .02, RP, "straw", "body", 5, sub=3)
    else:
        zf = W / 2 + 2.05
        for a, b in (((-L / 2 + .1, W / 2 + .3), (-L / 2 + .1, zf)), ((-L / 2 + .1, zf), (-.9, zf)), ((1.05, W / 2 + .3), (1.05, zf - .95))):
            for y in (.40, .78):
                s.bam((a[0], F + y, a[1]), (b[0], F + y, b[1]), .042, 1, 7)
            m = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / .42))
            for i in range(m + 1):
                t = i / m
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                s.bam((p[0], F - .05, p[1]), (p[0], F + (.88 if i in (0, m) else .78), p[1]), .05 if i in (0, m) else .03, i, 6)
        for e in (-.42, .42):
            s.log((.0 + e, -.05, zf + .95), (.0 + e, F + .12, zf - .02), .06, 1, seg=7)
        for i in range(4):
            t = (i + .5) / 4
            s.bx((0, F * t, zf + .92 * (1 - t)), (.92, .05, .20), DW3)
        s.jar(-2.3, W / 2 + .7, .27, F, "#7a3f2a"); s.basket(2.2, W / 2 + .75, .33, .42); s.jar(2.7, W / 2 + .7, .28, 0, "#6e4a2e")
    return s


# ================= แผงตลาด: เครื่องเทศ ปลา ผ้ากับเครื่องลายคราม =================
class Mk(Du):
    old = .10

    def frame4(s, W, D, h, hr, col=GW2, r=.075, sq=False, up=True):
        """โครงเสาสี่ต้น ขื่อ ดั้ง อกไก่ ผูกเชือก"""
        def pole(a, b, k=1.0):
            s.beam(a, b, r * 2 * k, r * 2 * k, col) if sq else s.log(a, b, r * k, int(a[0] * 5 + a[2]), seg=8)
        for x in (-W / 2, W / 2):
            for z in (-D / 2, D / 2):
                pole((x, -.1, z), (x, h + .05, z))
                s.fine = True
                s.wrap(x, h - .16, z, r * 1.1, 3, .018)
                s.fine = False
                for q in ((-np.sign(x), 0), (0, -np.sign(z))):
                    pole((x + q[0] * .03, h - .50, z + q[1] * .03), (x + q[0] * .42, h - .04, z + q[1] * .42), .55)
            pole((x, h + .02, -D / 2 - .22), (x, h + .02, D / 2 + .22), .92)
            pole((x, h, 0), (x, hr - .06, 0), .9)
            s.fine = True
            s.wrap(x, hr - .20, 0, r, 3, .018)
            s.fine = False
        for z in (-D / 2, D / 2):
            pole((-W / 2 - .30, h + .10, z), (W / 2 + .30, h + .10, z), .85)
        pole((-W / 2 - .34, hr, 0), (W / 2 + .34, hr, 0), 1.0)

    def canopy(s, W, D, h, hr, cols, n=20, sag=.10, seed=1, drop=.26):
        """ผ้าใบพาดอกไก่สองข้าง ชายขาดรุ่ย"""
        Q = random.Random(seed)
        A, B = W / 2 + .22, D / 2 + .16
        rag = [[Q.uniform(-.05, .05) - (.10 if Q.random() < .13 else 0) for _ in range(n * 3 + 1)] for _ in range(2)]
        for k, sg in enumerate((1, -1)):
            def P(u, v):
                x = -A + 2 * A * u
                if v <= 1:
                    return np.array([x, hr + .115 + (h + .20 - hr - .115) * v - sag * math.sin(math.pi * v) * (.75 + .25 * math.sin(u * 19)) + .012 * math.sin(u * 40 + v * 5), sg * B * v])
                w = v - 1
                return np.array([x, h + .19 - (drop + rag[k][int(round(u * n * 3))]) * w, sg * (B + .05 * w + .035 * math.sin(u * 33) * w)])
            for i in range(n):
                c = srgb(cols[i % len(cols)]) * Q.uniform(.93, 1.06)
                us = [(i + t / 3) / n for t in range(4)]
                s.grid("t", [[P(u, v) for u in us] for v in (0, .18, .36, .54, .72, .88, 1, 1.5, 2)], c, "cloth", "body", .010, out=(0, 0, 0))
            s.fine = True
            for u in (.33, .67):                                # ตะเข็บ
                s.tube("t", [P(u, v) + [0, .012, 0] for v in np.linspace(.02, 1, 9)], .006, "#8a7650", "straw", "body", 4)
            s.fine = False

    def table(s, x, z, w, d, h, col=GW2, seed=1, skirt=0):
        Q = random.Random(seed)
        n = max(3, int(d / .15))
        for i in range(n):
            s.bx((x, h - .025, z - d / 2 + d * (i + .5) / n), (w + Q.uniform(-.03, .03), .05, d / n - .010), srgb(col) * Q.uniform(.85, 1.2))
        for a in (-1, 1):
            for b in (-1, 1):
                s.bx((x + a * (w / 2 - .09), h / 2 - .03, z + b * (d / 2 - .09)), (.09, h - .06, .09), DW2)
            s.bx((x + a * (w / 2 - .09), h - .11, z), (.06, .10, d - .2), DW)
        for b in (-1, 1):
            s.bx((x, h - .11, z + b * (d / 2 - .09)), (w - .2, .10, .05), DW)

    def ball(s, p, r, col, f=1.0, seg=7, kind="leather"):
        s.lathe("t", [(.001, -r * f), (r * .75, -r * .62 * f), (r, 0), (r * .72, r * .66 * f), (.001, r * f)], p, col, kind, "body", seg)

    def heap(s, x, y, z, R_, r, cols, n, seed=1, hh=.6):
        """กองผลไม้หรือเมล็ด"""
        Q = random.Random(seed)
        for i in range(n):
            a, q = i * 2.4, math.sqrt((i + .5) / n) * R_
            s.ball((x + q * math.cos(a), y + R_ * hh * (1 - (q / R_) ** 2) * .8, z + q * math.sin(a)), r * Q.uniform(.85, 1.1), srgb(cols[i % len(cols)]) * Q.uniform(.8, 1.15), 1, 6)

    def wbask(s, x, y, z, r, h, hnd=False):
        _wick(s, (x, y, z), r, r, h, 12, 4, 1.16)
        if hnd:
            for e in (-1, 1):
                s.tube("t", [(x + e * r * .98, y + h - .01, z - .05), (x + e * r * 1.12, y + h + .055, z), (x + e * r * .98, y + h - .01, z + .05)], .011, WK2, "straw", "body", 5, sub=2)

    def osack(s, x, y, z, r, h, fill, seed=1, cin=False):
        """กระสอบเปิดปาก"""
        Q = random.Random(seed)
        G = []
        for k, (q, t) in enumerate(((.82, 0), (1.0, .18), (1.04, .45), (.92, .75), (.86, .90), (.98, .98), (1.0, 1.02), (.88, .97), (.80, .86))):
            G.append([(x + r * q * (1 + .05 * math.sin(a * 5 + k + seed)) * math.cos(a), y + h * t + .012 * math.sin(a * 4 + seed) * (t > .8), z + r * q * (1 + .05 * math.sin(a * 5 + k + seed)) * math.sin(a)) for a in np.linspace(0, math.tau, 17)])
        s.grid("t", G, srgb("#b39c74") * Q.uniform(.92, 1.08), "cloth", "body", 0, out=(x, y + h * .5, z))
        s.lathe("t", [(r * .84, h * .90), (r * .5, h * 1.0), (.001, h * 1.05)], (x, y, z), fill, "straw", "body", 16)
        if cin:                                                 # แท่งอบเชย
            for i in range(11):
                a, q = i * 2.4, r * .55 * math.sqrt(i / 11)
                p = np.array([x + q * math.cos(a), y + h * .8, z + q * math.sin(a)])
                s.tube("t", [p, p + [Q.uniform(-.09, .09), .26, Q.uniform(-.09, .09)]], .019, srgb("#8a4a28") * Q.uniform(.8, 1.25), "bark", "body", 6)
        else:
            s.fine = True
            for i in range(26):
                a, q = i * 2.4, r * .78 * math.sqrt((i + .5) / 26)
                s.ball((x + q * math.cos(a), y + h * (1.05 - .14 * (q / r) ** 2), z + q * math.sin(a)), .016, srgb(fill) * Q.uniform(.7, 1.3), .8, 5)
            s.fine = False

    def hangc(s, a, b, y, L, cols, w=None, ax="x"):
        """ผ้าพาดราว  cols = (พื้น, เชิง)"""
        for k, sg in enumerate((1, -1)):
            for v0, v1, c in ((0, .72, cols[0]), (.72, .80, cols[1]), (.80, .86, cols[0]), (.86, .96, cols[1]), (.96, 1.0, cols[0])):
                G = []
                for v in np.linspace(v0, v1, 3):
                    row = []
                    for u in np.linspace(a, b, 9):
                        n = sg * (.026 + .02 * math.sin((u - a) * 23) * v)
                        q = y + .024 - (L if k == 0 else L * .82) * v
                        row.append((u, q, w + n) if ax == "x" else (w + n, q, u))
                    G.append(row)
                m = np.array(G[0][4], float)
                s.grid("t", G, c, "cloth", "body", .006, out=m - (np.array([0, 0, sg]) if ax == "x" else np.array([sg, 0, 0])))

    def folded(s, x, y, z, n, cols, w=.46, d=.30, ry=0, seed=1):
        Q = random.Random(seed)
        for i in range(n):
            c = cols[i % len(cols)]
            a = ry + Q.uniform(-.06, .06)
            s.bx((x, y + .032 + i * .062, z), (w, .056, d), srgb(c) * Q.uniform(.9, 1.1), "cloth", a)
            s.bx((x, y + .032 + i * .062, z), (w * .16, .058, d * 1.012), "#c9a45c", "cloth", a)
            s.bx((x, y + .032 + i * .062, z), (w * 1.004, .010, d * 1.006), srgb(c) * .5, "cloth", a)

    def net(s, P, n, m, r=.0055, col="#a39877"):
        """อวน ลายข้าวหลามตัด P(u, v)"""
        s.fine = True
        for k in range(-m, n):
            for d in (0, 1):
                L = []
                for j in range(m + 1):
                    u = (k + j) / n if not d else (k + m - j) / n
                    if -1e-6 <= u <= 1 + 1e-6:
                        L.append(P(u, j / m))
                if len(L) > 1:
                    s.tube("t", L, r, col, "straw", "body", 3)
        s.fine = False

    def coilh(s, x, y, z, r=.13, h=.24, ax=0):
        """เชือกขดแขวน"""
        for k in range(4):
            s.tube("t", [(x + (r + .012 * k) * math.cos(t) * math.cos(ax) , y - h + (h + .01 * k) * math.sin(t), z + (r + .012 * k) * math.cos(t) * math.sin(ax) + .022 * k * math.cos(ax)) for t in np.linspace(0, math.tau, 17)], .015, srgb(RP) * (.85 + .08 * k), "straw", "body", 5)

    def scale(s, x, y, z):
        """ตาชั่งทองเหลือง"""
        B = "#b8934a"
        s.lathe("t", [(.001, 0), (.10, 0), (.10, .02), (.04, .035), (.016, .06), (.022, .12), (.013, .16), (.013, .42), (.024, .44), (.012, .47), (.001, .49)], (x, y, z), B, "metal", "body", 12)
        s.tube("t", [(x - .24, y + .40, z), (x, y + .43, z), (x + .24, y + .40, z)], .009, B, "metal", "body", 6)
        for e in (-1, 1):
            s.lathe("t", [(.001, 0), (.05, .004), (.085, .03), (.08, .032), (.001, .012)], (x + e * .24, y + .13, z), B, "metal", "body", 12)
            for a in (0, 2.1, 4.2):
                s.tube("t", [(x + e * .24, y + .40, z), (x + e * .24 + .08 * math.cos(a), y + .16, z + .08 * math.sin(a))], .0025, B, "metal", "body", 3)

    def porc(s, x, y, z, prof, seed=1, ax=None, seg=18):
        """เครื่องลายคราม: ขาวเขียนน้ำเงิน"""
        s.lathe("t", prof, (x, y, z), "#e6e8e6", "eye", "body", seg, ax or (0, 1, 0))
        p = s.parts[-1]
        V = np.asarray(p["V"], float) - [x, y, z]
        n = noise3(V + seed * 1.7, 26, seed) + .6 * noise3(V + seed, 60, seed + 1)
        rr = np.linalg.norm(V[:, [0, 2]], axis=1) if ax is None else np.linalg.norm(V, axis=1)
        m = np.clip((n - .02) * 4, 0, 1)
        row = np.arange(len(V)) // seg
        m = np.where((row % 5) == 1, .9, m)[:, None] * .85
        p["C"] = p["C"] * (1 - m) + srgb("#2c4f92") * m

    def vase(s, x, y, z, h, seed=1):
        s.porc(x, y, z, [(.001, 0), (h * .16, 0), (h * .15, h * .05), (h * .24, h * .22), (h * .29, h * .42), (h * .25, h * .60), (h * .12, h * .74), (h * .09, h * .82), (h * .10, h * .92), (h * .15, h), (h * .12, h * .99), (.001, h * .8)], seed)

    def plate(s, x, y, z, r, seed=1, up=None):
        P = [(.001, 0), (r * .5, 0), (r * .8, r * .10), (r, r * .20), (r * .97, r * .22), (r * .78, r * .14), (r * .6, r * .06), (r * .4, r * .055), (r * .2, r * .055), (.001, r * .055)]
        s.porc(x, y, z, P, seed, up)

    def pot(s, x, y, z, r, col, lid=False, ears=False):
        s.lathe("t", [(.001, 0), (r * .6, 0), (r * .92, r * .55), (r, r * .95), (r * .84, r * 1.45), (r * .56, r * 1.68), (r * .54, r * 1.78), (r * .68, r * 1.92), (r * .56, r * 1.92), (r * .45, r * 1.6), (.001, r * 1.4)], (x, y, z), col, "eye" if ears else "stone", "body", 16)
        if lid:
            s.lathe("t", [(r * .70, r * 1.90), (r * .60, r * 2.02), (r * .15, r * 2.14), (r * .17, r * 2.26), (.001, r * 2.3)], (x, y, z), col, "stone", "body", 14)
        if ears:
            for e in (-1, 1):
                s.tube("t", [(x + e * r * .56, y + r * 1.75, z), (x + e * r * .95, y + r * 1.72, z), (x + e * r * .90, y + r * 1.35, z)], r * .09, col, "stone", "body", 6, sub=2)

    def bucket(s, x, y, z, r, h, fill=None):
        s.lathe("t", [(r * .84, 0), (r * .92, h * .5), (r, h), (r * .92, h), (r * .86, h * .75), (.001, h * .74)], (x, y, z), "#6b5440", "wood", "body", 16)
        for f in (.16, .72):
            s.lathe("t", [(r * (.86 + .16 * f), h * f - .022), (r * (.90 + .16 * f), h * f), (r * (.87 + .16 * f), h * f + .022)], (x, y, z), IR, "metal", "body", 16)
        for e in (-1, 1):
            s.bx((x + e * r * .95, y + h * 1.06, z), (.035, h * .26, .09), "#6b5440")
        if fill:
            s.lathe("t", [(r * .92, h * .86), (.001, h * .88)], (x, y, z), fill, "eye", "body", 16)

    def fish(s, x, y, z, L, a, col="#8f9ba0", seed=0):
        c, q = math.cos(a), math.sin(a)
        X = lambda t, w=0: (x + c * L * t - q * w, y + .018 + .006 * math.sin(t * 6), z + q * L * t + c * w)
        s.tube("t", [X(-.5), X(-.42), X(-.22), X(0), X(.22), X(.38)], [L * .02, L * .07, L * .115, L * .11, L * .06, L * .025], col, "scale", "body", 6, .55)
        k = [X(.36), X(.52, L * .10), X(.46), X(.52, -L * .10)]
        s.add("t", [np.array(p) + [0, .004, 0] for p in k], [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], [(0, 0), (.1, 0), (.1, .1), (0, .1)], (srgb(col) if isinstance(col, str) else col) * .7, "scale")

    def tray(s, x, y, z, r, n, cols, seed=1, L=.24):
        """กระด้งปลา"""
        s.lathe("t", [(.001, 0), (r * .9, 0), (r, .05), (r * .97, .055), (r * .87, .018), (.001, .015)], (x, y, z), WK, "straw", "body", 18)
        Q = random.Random(seed)
        for i in range(n):
            s.fish(x + Q.uniform(-.25, .25) * r, y + .015 + .012 * i / 2, z - r * .62 + r * 1.24 * (i + .5) / n, L * Q.uniform(.85, 1.1), Q.uniform(-.25, .25) + (math.pi if i % 3 == 1 else 0), srgb(cols[i % len(cols)]) * Q.uniform(.8, 1.2))

    def crateo(s, x, y, z, w, h, d, fill=None, ry=0):
        """ลังไม้เปิดฝา"""
        c, q = math.cos(ry), math.sin(ry)
        L = lambda a, b, e: (x + a * c + e * q, y + b, z - a * q + e * c)
        s.bx(L(0, h * .35, 0), (w * .95, h * .7, d * .95), DW2, "wood", ry)
        for e in (-1, 1):
            for i in range(3):
                t = srgb("#7a604a") * (.88 + .14 * ((i * 2 + (e > 0)) % 3) / 2)
                s.bx(L(0, h * (i + .5) / 3, e * d / 2), (w, h / 3 - .012, .025), t, "wood", ry)
                s.bx(L(e * w / 2, h * (i + .5) / 3, 0), (.025, h / 3 - .012, d), t, "wood", ry)
            for f in (-1, 1):
                s.bx(L(e * w * .47, h / 2, f * (d / 2 + .018)), (.06, h, .02), DW3, "wood", ry)
        if fill:
            s.bx(L(0, h * .72, 0), (w * .93, .03, d * .93), fill, "straw", ry)

    def floorp(s, x0, x1, z0, z1, seed):
        Q = random.Random(seed)
        n = int((z1 - z0) / .24)
        for i in range(n):
            a, b = Q.uniform(-.25, .1), Q.uniform(-.1, .25)
            s.bx(((x0 + x1 + a + b) / 2, .03, z0 + (z1 - z0) * (i + .5) / n), (x1 - x0 + b - a, .05, (z1 - z0) / n - .02), srgb(GW2) * Q.uniform(.75, 1.15), "wood", Q.uniform(-.01, .01))


def d_spice():
    """แผงเครื่องเทศ ผ้าใบลายทาง"""
    s = Mk("dspice")
    W, D, h, hr = 3.9, 2.9, 2.35, 3.15
    s.floorp(-1.9, 1.9, -1.4, 1.3, 1)
    s.frame4(W, D, h, hr)
    s.canopy(W, D, h, hr, ("#d8cfb8", "#b5a273"), 24, .13, 2)
    # ชั้นวางไม้ไผ่หลังร้าน
    for x in (-.55, .75):
        for z in (-1.15, -.75):
            s.log((x, 0, z), (x, 1.85, z), .038, 1, seg=6)
    for y in (.72, 1.18, 1.62):
        for i in range(5):
            s.log((-.68, y, -1.15 + i * .10), (.88, y, -1.15 + i * .10), .028, i, seg=5)
    s.folded(-.30, 1.65, -.95, 3, ("#a08a6a", "#8a6f55"), .42, .30); s.crate2(.42, 1.65, -.95, .34, 0, .26, "#5e3f2c")
    s.wbask(-.32, 1.21, -.95, .19, .13); s.heap(-.32, 1.31, -.95, .15, .05, ("#6f8a3a", "#87a048"), 9, 2); s.folded(.10, 1.21, -.95, 3, ("#7f6a52", "#9a5540"), .32, .28, 0, 4); s.pot(.55, 1.21, -.95, .14, "#5f8a72", ears=True)
    s.pot(-.22, .75, -.95, .17, "#5a8268", ears=True); s.wbask(.42, .75, -.95, .22, .14); s.heap(.42, .87, -.95, .17, .04, ("#8a5a34", "#a8703c"), 12, 3)
    # โต๊ะซ้าย ผ้าม้วน ตะกร้าถั่ว
    s.table(-1.32, -.62, .95, 1.1, .72, seed=2)
    s.wbask(-1.45, .72, -.25, .21, .26, True); s.heap(-1.45, .95, -.25, .17, .045, ("#8a6a48", "#74563a"), 13, 4)
    for i, c in enumerate(("#a5523f", "#cbbd9e", "#8b8f86", "#b5a582")):
        s.tube("t", [(-1.62 + .10 * (i % 2), .79 + .11 * (i // 2), -.66 - .13 * (i % 2)), (-1.02 + .10 * (i % 2), .79 + .11 * (i // 2), -.66 - .13 * (i % 2))], .062, c, "cloth", "body", 9)
    s.log((-1.9, 1.86, -.95), (-.55, 1.86, -.95), .03, 1, seg=6)
    s.hangc(-1.62, -1.24, 1.89, .62, ("#aaa48a", "#7d7a62"), -.95); s.hangc(-1.16, -.76, 1.89, .82, ("#8c3a2c", "#c08a4a"), -.95)
    # โต๊ะหน้า ตาชั่ง
    s.table(-.62, .38, 1.15, .72, .76, seed=3); s.scale(-.55, .77, .32)
    s.crateo(-.62, .05, .30, .8, .26, .45, "#8a3a26")
    # โต๊ะขวา ไห กล่อง ส้ม
    s.table(1.05, -.02, 1.55, .85, .80, seed=4)
    s.pot(.92, .81, -.12, .15, "#8a4a30"); s.pot(1.22, .81, -.22, .18, "#6a5f42", ears=True); s.crate2(1.55, .81, -.10, .36, .1, .22, "#5e3f2c")
    s.lathe("t", [(.10, 0), (.15, .09), (.14, .09), (.001, .03)], (.55, .80, 0), "#7a4a34", "wood", "body", 12)
    s.lathe("t", [(.12, 0), (.17, .08), (.16, .08), (.001, .03)], (1.18, .80, .20), "#a8844f", "straw", "body", 14); s.heap(1.18, .85, .20, .12, .042, ("#c8752c", "#b85f28"), 10, 5)
    s.grid("t", [[(.36 + .30 * u, y, z) for u in (0, .33, .67, 1)] for y, z in ((.815, .1), (.815, .42), (.62, .44), (.42, .44))], "#b5a582", "cloth", "body", .006, out=(.5, 0, 0))
    s.crateo(.80, .05, -.05, .60, .34, .5, "#7a5a38"); s.crateo(1.50, .05, -.05, .60, .34, .5, "#4f6a34"); s.heap(1.50, .32, .02, .20, .05, ("#5d7a3a", "#8a3a34", "#4a6a30"), 12, 6)
    # หน้าร้าน
    s.crate2(-1.62, 0, .78, .74, 0, .50, "#7d6550")
    s.osack(-1.80, .50, .72, .17, .32, "#b8431f", 1); s.osack(-1.46, .50, .86, .17, .30, "#4a332a", 2)
    s.osack(-1.10, 0, 1.38, .27, .52, "#8a4a28", 3, True); s.osack(-.46, 0, 1.62, .27, .46, "#e2ddcc", 4)
    s.crateo(.22, 0, 1.28, .88, .46, .55); s.bx((.22, .47, 1.28), (.9, .03, .57), "#7a604a")
    s.wbask(.02, .485, 1.30, .17, .18); s.heap(.02, .64, 1.30, .14, .026, ("#5a2a30", "#4a2228"), 26, 7); s.wbask(.43, .485, 1.26, .17, .18); s.heap(.43, .64, 1.26, .14, .028, ("#8a9a4a", "#748640"), 24, 8)
    s.wbask(1.10, 0, 1.12, .26, .40, True); s.heap(1.10, .36, 1.12, .20, .085, ("#7a4f34", "#d89a2c", "#c87a28"), 9, 9)
    s.wbask(1.72, 0, .95, .25, .38, True)
    for i in range(9):                                          # กล้วย
        a = -1.1 + i * .27
        s.tube("t", [(1.72 + .04 * math.sin(a), .42, .90), (1.72 + .17 * math.sin(a), .50, .98 + .05 * math.cos(a)), (1.72 + .24 * math.sin(a), .47, 1.10 + .05 * math.cos(a))], [.016, .034, .012], "#d8b43a", "leather", "body", 6)
    s.bar(2.22, .52, .29, .82)
    # ของแขวน
    s.lathe("t", [(.07, 0), (.13, .10), (.12, .10), (.001, .03)], (-1.72, 1.80, 1.02), "#a8844f", "straw", "body", 12)
    for a in (0, 2.1, 4.2):
        s.tube("t", [(-1.72, 2.36, 1.02), (-1.72 + .12 * math.cos(a), 1.90, 1.02 + .12 * math.sin(a))], .004, RP, "straw", "body", 3)
    for x in (1.30, 1.58):                                      # พริกแห้งพวง
        for i in range(12):
            a = i * 2.4
            y = 2.20 - i * .045
            s.tube("t", [(x, y, D / 2 - .02), (x + .07 * math.cos(a), y - .07, D / 2 - .02 + .06 * math.sin(a))], [.018, .006], "#8a5a34" if x < 1.4 else "#94603a", "leather", "body", 5)
    s.net(lambda u, v: np.array([.62 + .75 * u, 2.34 - .34 * math.sin(math.pi * u) * (.35 + .65 * v), D / 2 + .02]), 14, 5)
    s.net(lambda u, v: np.array([.55 + .13 * math.cos(u * math.tau) * math.sin(math.pi * (.15 + .8 * v)), 2.30 - .62 * v, D / 2 - .06 + .11 * math.sin(u * math.tau) * math.sin(math.pi * (.15 + .8 * v))]), 10, 10)
    s.heap(.55, 1.75, D / 2 - .06, .07, .045, ("#6a4f38",), 5, 3)
    s.net(lambda u, v: np.array([-W / 2 + .02, 2.1 - 1.5 * v, -.9 + 1.0 * u - .3 * v * (u - .5)]), 14, 18)
    s.coilh(W / 2 + .10, 1.98, D / 2, .10, .30, HF)
    s.log((-W / 2 - .12, 0, D / 2 - .5), (-W / 2 + .02, 1.25, D / 2 - .7), .025, 1, seg=6)
    return s


def d_fish():
    """แผงปลาหลังคาจาก"""
    s = Mk("dfish")
    W, D, h, hr = 4.0, 2.9, 2.25, 3.25
    s.frame4(W, D, h, hr, "#7d6a50", .085)
    A, B = W / 2 + .42, D / 2 + .55
    Q = random.Random(6)
    for sg in (1, -1):
        P = lambda a, t: np.array([a, hr + .10 - (hr + .10 - h + .10) * t + .05 * math.sin(math.pi * t), sg * B * t])
        for k in range(6):
            t0, t1 = max(0, k / 6 - .05), (k + 1) / 6 + .02
            c = srgb(("#a58c5c", "#94794c", "#b0986a")[k % 3]) * Q.uniform(.9, 1.08)
            N = 26
            s.grid("t", [[P(-A + 2 * A * i / N, t0 + (t1 - t0) * v + (Q.uniform(-.03, .04) if v == 1 else 0)) + np.array([0, o, 0]) for i in range(N + 1)] for v, o in ((0, .03), (.5, .08), (1, .13))], c, "straw", "body", 0, out=(0, 0, 0))
            for i in range(N * 3):
                a = -A + 2 * A * (i + Q.random()) / (N * 3)
                p, q = P(a, t1 - .09) + [0, .13, 0], P(a + Q.uniform(-.06, .06), t1 + Q.uniform(.05, .14)) + [0, .05, 0]
                w = Q.uniform(.018, .034)
                s.add("t", [p + [-w, 0, 0], p + [w, 0, 0], q], [(0, 1, 2)] if np.cross([2 * w, 0, 0], q - p)[1] > 0 else [(0, 2, 1)], [(0, 0), (.06, 0), (.03, .3)], c * Q.uniform(.7, 1.2), "straw")
        s.grid("t", [[P(a, t) for a in (-A + .05, A - .05)] for t in np.linspace(0, 1, 5)], "#5c4a2e", "straw", "body", 0, out=(0, 9, sg * 9))
        for a in np.linspace(-A + .25, A - .25, 5):              # ไม้ไขว้ทับหลังคา
            s.tube("t", [(a - .02, hr + .42, -sg * .16), P(a, .05) + [0, .20, 0], P(a, .97) + [0, .17, 0]], .030, LG[int(a * 3) % 4], "wood", "body", 6)
        s.bam(P(-A - .05, .72) + [0, .20, 0], P(A + .05, .72) + [0, .20, 0], .032, 2, 6)
        for i in range(7):
            a = -A + .2 + (2 * A - .4) * i / 6
            s.bam(P(a, .04) - [0, .05, 0], P(a, .98) - [0, .05, 0], .026, i, 5)
    P = lambda a, t: np.array([a, hr + .10 - (hr + .10 - h + .10) * t + .05 * math.sin(math.pi * t), B * t])
    for a0, a1, t0, t1 in ((.45, 1.75, -.02, .55), (-1.0, .25, .42, .80)):   # ผ้าใบปะหลังคา
        s.grid("t", [[P(a0 + (a1 - a0) * u + .04 * math.sin(v * 9), t0 + (t1 - t0) * v + .025 * math.sin(u * 13) * v) + np.array([0, .245 + .022 * math.sin(u * 17 + v * 8), 0]) for u in np.linspace(0, 1, 12)] for v in np.linspace(0, 1, 9)], "#a59478", "cloth", "body", .008, out=(0, 0, 0))
    # เคาน์เตอร์ไม้ไผ่หน้า
    y = .84
    for i in range(8):
        s.bam((-.62, y, .62 + i * .085), (1.95, y, .62 + i * .085), .045, i, 6)
    for i in range(16):
        s.bx((-.50 + i * .155, .40, 1.20), (.145, .76, .035), srgb("#8a7352") * Q.uniform(.75, 1.15))
        s.bam((-.42 + i * .155, .02, 1.23), (-.42 + i * .155, .80, 1.23), .020, i, 5)
    for x in (-.55, 1.88):
        for z in (.66, 1.18):
            s.log((x, 0, z), (x, y, z), .05, 1, seg=7)
        for i in range(4):
            s.bx((x, .40, .70 + i * .15), (.035, .76, .14), srgb("#8a7352") * Q.uniform(.75, 1.1))
    # โต๊ะซ้าย
    for i in range(9):
        s.bam((-1.95 + i * .13, .80, -.55), (-1.95 + i * .13, .80, 1.05), .055, i, 6)
    for x in (-1.88, -.98):
        for z in (-.45, .95):
            s.log((x, 0, z), (x, .78, z), .045, 1, seg=6)
    s.beam((-1.88, .15, .95), (-.98, .70, .95), .05, .05, DW)
    s.tray(-1.42, .86, .28, .30, 7, ("#b88a4a", "#a87434"), 1); s.tray(-1.30, .86, .82, .30, 8, ("#96a2a6", "#7f8b90"), 2)
    s.crateo(-1.52, .85, -.28, .62, .22, .42, "#e6e2d6"); s.heap(-1.52, 1.0, -.28, .17, .05, ("#e6e2d6", "#d8d4c8"), 14, 3)
    s.tray(-.18, .89, .90, .34, 9, ("#96a2a6", "#a8b2b4"), 4); s.tray(1.02, .89, .80, .27, 9, ("#b3734f", "#a86a4a"), 5, .15); s.tray(1.58, .89, .92, .28, 6, ("#5f7486", "#7a8b96"), 6, .32)
    for i in range(9):
        s.fish(.42 + Q.uniform(-.16, .16), .90 + .008 * i, .74 + i * .045, .19, Q.uniform(-.4, .4), "#8f9ba0")
    s.bx((.42, .89, .60), (.42, .025, .16), DW3); s.bx((.40, .91, .60), (.26, .012, .035), "#8f9498", "metal")
    s.lathe("t", [(.10, 0), (.14, .07), (.13, .07), (.001, .02)], (.78, .89, 1.08), DW2, "wood", "body", 12)
    s.bucket(1.12, .89, .42, .19, .26); s.net(lambda u, v: np.array([.42 + .42 * u, .90 - .42 * v * (1 - .5 * abs(2 * u - 1)), 1.30 + .01 * v]), 10, 6)
    # หลังร้าน
    s.table(-.62, -.80, 1.15, .6, .62, seed=5); s.pot(-.85, .62, -.80, .19, "#8a4a34"); s.pot(-.42, .62, -.72, .13, "#94543a"); s.wbask(-.12, .62, -.85, .18, .10)
    s.crate2(.75, 0, -.85, .80, 0, .62); s.crate2(.70, .62, -.85, .58, .1, .34)
    s.net(lambda u, v: np.array([-1.92 + 1.45 * u, 2.2 - (.30 + .85 * (1 - u)) * v - .18 * math.sin(math.pi * u), -D / 2 + .05]), 20, 14)
    # ของแขวน
    for x, L in ((-.52, .34), (-.28, .42)):
        s.tube("t", [(x, 2.34, D / 2), (x, 2.34 - L, D / 2), (x + .03, 2.26 - L, D / 2), (x + .08, 2.28 - L, D / 2), (x + .09, 2.35 - L, D / 2)], .010, IR, "metal", "body", 5)
    s.net(lambda u, v: np.array([.35 + 1.35 * u, 2.30 - (.10 + .42 * v) * math.sin(math.pi * u), D / 2 + .02]), 22, 7)
    for x, z, L in ((.02, D / 2, .5), (.18, D / 2 - .05, .42), (1.62, D / 2 - .1, .72), (-1.94, .55, .75)):
        s.net(lambda u, v: np.array([x + .11 * math.cos(u * math.tau) * math.sin(math.pi * (.08 + .86 * v)) , 2.3 - L * v, z + .10 * math.sin(u * math.tau) * math.sin(math.pi * (.08 + .86 * v))]), 9, 9)
    s.tube("t", [(-1.0, 2.35, 1.1), (-1.0, 1.95, 1.1)], .008, IR, "metal", "body", 4)
    s.lathe("t", [(.001, 0), (.10, .01), (.13, .05), (.12, .05), (.001, .02)], (-1.0, 1.52, 1.1), DW2, "metal", "body", 12)
    for a in (0, 2.1, 4.2):
        s.tube("t", [(-1.0, 1.95, 1.1), (-1.0 + .12 * math.cos(a), 1.56, 1.1 + .12 * math.sin(a))], .004, IR, "metal", "body", 3)
    s.lathe("t", [(.001, 0), (.075, 0), (.08, .03), (.05, .06), (.045, .08)], (-.72, 1.52, 1.25), "#7a6234", "metal", "body", 10)     # ตะเกียง
    s.lathe("t", [(.045, .08), (.062, .14), (.045, .22)], (-.72, 1.52, 1.25), "#ffdf9a", "eye", "body", 10)
    s.lathe("t", [(.05, .22), (.06, .24), (.03, .30), (.001, .31)], (-.72, 1.52, 1.25), "#7a6234", "metal", "body", 10)
    s.tube("t", [(-.79, 1.56, 1.25), (-.80, 1.75, 1.25), (-.72, 1.92, 1.25), (-.64, 1.75, 1.25), (-.65, 1.56, 1.25)], .007, "#7a6234", "metal", "body", 4)
    s.tube("t", [(-.72, 1.92, 1.25), (-.72, 2.32, 1.25)], .005, IR, "metal", "body", 4)
    s.coilh(W / 2 + .12, 2.02, D / 2 - .05, .11, .32, HF)
    # หน้าร้าน
    s.bar(-1.85, 1.38, .31, .74); s.lathe("t", [(.25, .74), (.15, .80), (.001, .83)], (-1.85, 0, 1.38), "#e6e2d6", "straw", "body", 14)
    s.crateo(-1.28, 0, 1.32, .58, .44, .46, "#b98a68"); s.heap(-1.28, .34, 1.32, .17, .045, ("#c08a68", "#a87454"), 14, 8)
    s.bucket(-.58, 0, 1.86, .33, .52, "#5a6a68")
    for i in range(5):
        s.fish(-.58 + Q.uniform(-.12, .12), .44, 1.72 + i * .07, .22, Q.uniform(-.6, .6), "#8f9ba0")
    s.bucket(1.42, 0, 1.66, .21, .36); s.wbask(1.98, 0, 1.45, .24, .36, True)
    G = lambda a, t: (-2.42 + (.24 - .06 * t ** 3) * math.cos(a), .02 + .58 * t, 1.02 + (.24 - .06 * t ** 3) * math.sin(a))      # ข้องดักปลา
    for i in range(14):
        s.tube("t", [G(math.tau * i / 14, t) for t in np.linspace(0, 1, 5)], .008, WK, "straw", "body", 4)
    for t in np.linspace(0, 1, 7):
        s.tube("t", [G(a, t) for a in np.linspace(0, math.tau, 15)], .008, WK2, "straw", "body", 4)
    for x, z, a in ((.55, 1.75, .12), (.75, 2.0, .20), (-2.1, 1.95, -.7)):
        s.bx((x, .02, z), (1.1, .035, .15), srgb(GW2) * Q.uniform(.8, 1.1), "wood", a)
    return s


def d_cloth():
    """แผงผ้ากับเครื่องลายคราม ผ้าใบแดง"""
    s = Mk("dcloth")
    W, D, h, hr = 3.9, 2.8, 2.30, 3.05
    s.frame4(W, D, h, hr, "#6e5a48", .085, True)
    s.canopy(W, D, h, hr, ("#a04a3c", "#9a4538", "#a65042"), 21, .13, 5, .20)
    # ชั้นลายคราม
    for x in (-.45, 1.05):
        s.bx((x, .85, -1.0), (.05, 1.7, .42), DW)
    for q in (.06, .56, .98, 1.40):
        s.bx((.30, q, -1.0), (1.52, .045, .44), srgb(GW2) * 1.05)
    s.vase(-.22, 1.43, -1.0, .42, 1); s.porc(.10, 1.43, -.98, [(.001, 0), (.06, 0), (.11, .07), (.13, .13), (.125, .13), (.08, .05), (.001, .03)], 2); s.porc(.10, 1.50, -.98, [(.06, 0), (.11, .07), (.13, .13), (.125, .13), (.08, .05), (.001, .03)], 3)
    s.plate(.48, 1.61, -1.08, .17, 4, (0, .25, 1)); s.vase(.82, 1.43, -1.0, .30, 5)
    s.porc(-.26, 1.0, -.98, [(.001, 0), (.08, 0), (.14, .08), (.15, .15), (.12, .22), (.08, .24), (.085, .26), (.05, .29), (.015, .31), (.018, .34), (.001, .35)], 6); s.vase(.06, 1.0, -1.02, .40, 7); s.vase(-.08, 1.0, -.86, .18, 8)
    s.plate(.42, 1.21, -1.08, .20, 9, (0, .25, 1)); s.plate(.84, 1.20, -1.08, .19, 10, (0, .25, 1))
    for i in range(4):
        s.plate(.66, 1.0 + i * .022, -.88, .15, 11 + i)
    s.porc(.26, 1.0, -.86, [(.001, 0), (.05, 0), (.10, .05), (.115, .09), (.11, .09), (.06, .035), (.001, .02)], 15)
    s.pot(-.22, .58, -.95, .16, "#5f4a36"); s.pot(.14, .58, -.92, .16, "#8f5034", True); s.pot(.50, .58, -.95, .15, "#8a6a44"); s.pot(.84, .58, -.95, .14, "#7a5a3a")
    s.crateo(.3, .08, -.95, 1.1, .34, .36, "#7a604a")
    # โต๊ะผ้าพับ
    s.table(-1.30, -.10, .95, 1.75, .76, seed=6)
    s.folded(-1.32, .77, .48, 3, ("#2f5488", "#3a5f96"), .60, .40, 0, 1); s.folded(-1.30, .77, -.02, 3, ("#c4b28c", "#b8a47c"), .56, .38, 0, 2); s.folded(-1.24, .77, -.55, 4, ("#7a2a28", "#38506e", "#8c3430"), .56, .40, 0, 3)
    s.crateo(-1.30, .02, .10, .72, .34, .55, "#5a5048")
    for i in range(3):
        s.tube("t", [(-1.55, .42, -.02 + .12 * i), (-1.05, .42, -.02 + .12 * i)], .055, ("#4a5560", "#5d5348", "#404a58")[i], "cloth", "body", 8)
    s.log((-W / 2 + .12, 1.90, -1.25), (-W / 2 + .12, 1.90, 1.2), .025, 1, seg=6)
    s.hangc(-.05, .38, 1.92, .92, ("#7d2c26", "#b98a4a"), -W / 2 + .12, "z"); s.hangc(-.52, -.10, 1.92, .88, ("#27466e", "#6f8db0"), -W / 2 + .12, "z"); s.hangc(-.96, -.58, 1.92, .72, ("#b3a68c", "#8a7a5e"), -W / 2 + .12, "z")
    s.log((W / 2 - .12, 1.86, -1.25), (W / 2 - .12, 1.86, 1.2), .025, 1, seg=6)
    s.hangc(-.10, .30, 1.88, .74, ("#2a4a72", "#7d98b8"), W / 2 - .12, "z"); s.hangc(-.62, -.18, 1.88, .82, ("#bca98a", "#8c5a44"), W / 2 - .12, "z")
    # ม้านั่ง
    s.bx((-.32, .44, .22), (.40, .05, .28), DW3)
    for a in (-1, 1):
        for b in (-1, 1):
            s.beam((-.32 + a * .20, 0, .22 + b * .13), (-.32 + a * .14, .43, .22 + b * .09), .045, .045, DW2)
    # โต๊ะขวา จานชาม
    s.table(1.28, .30, .95, 1.9, .74, seed=7)
    for i in range(6):
        s.plate(1.12, .75 + i * .022, .55, .21, 20 + i)
    s.vase(.98, .75, 1.02, .34, 30); s.plate(1.38, .75, 1.06, .17, 31); s.porc(1.42, .75, .82, [(.001, 0), (.05, 0), (.10, .05), (.12, .09), (.115, .09), (.06, .035), (.001, .02)], 32)
    s.pot(1.38, .75, .20, .15, "#8f5034", ears=False); s.pot(1.10, .75, -.10, .15, "#94573a", True); s.pot(1.46, .75, -.16, .14, "#7a5236"); s.wbask(1.28, .75, -.46, .17, .24); s.heap(1.28, .97, -.46, .13, .05, ("#a08a68",), 7, 4)
    s.wbask(1.16, .02, .55, .22, .30); s.heap(1.16, .28, .55, .17, .06, ("#a5947a",), 8, 5)
    s.crateo(1.55, 0, 1.02, .62, .40, .52, "#a08a68"); s.sack2(1.45, .34, 1.02, .28, .16, .40, 0, "#a59478"); s.sack2(1.68, .34, 1.02, .28, .16, .40, 0, "#9a8a6c")
    s.crate2(2.10, 0, .55, .52, 0, .42); s.wbask(2.10, .42, .55, .20, .14); s.heap(2.10, .54, .55, .15, .05, ("#b5a27c", "#a08a62"), 9, 6)
    s.osack(2.35, 0, 1.05, .20, .40, "#a8946c", 9)
    # หน้าร้าน
    s.pot(-1.95, 0, 1.22, .28, "#8a6034", ears=True)
    for i in range(5):
        s.lathe("t", [(.10, 0), (.20, .11), (.21, .13), (.19, .13), (.001, .04)], (-1.42, i * .075, 1.48), srgb("#a3563a") * (1 - .04 * i), "stone", "body", 16)
    for i in range(3):
        s.lathe("t", [(.09, 0), (.18, .06), (.17, .065), (.001, .03)], (-1.72, i * .035, 1.78), "#94482f", "stone", "body", 16)
    s.wbask(.72, 0, 1.52, .27, .40, True); s.coil(1.22, 0, 1.78, .25, 4)
    s.coilh(W / 2 - .02, 1.62, D / 2 + .13, .12, .26, 0)
    s.tube("t", [(-W / 2, 2.25, D / 2 + .1), (-W / 2, 1.72, D / 2 + .12)], .006, RP, "straw", "body", 4); s.wbask(-W / 2, 1.52, D / 2 + .14, .10, .17)
    for x, z, a in ((-.62, 1.38, .5), (.1, 1.62, -.3), (-.95, 1.75, -.5)):
        s.bx((x, .02, z), (.7, .03, .13), GW2, "wood", a)
    return s


# ================= ลานหินก้อน 4x4 =================
def d_cob(k=0):
    s = Du("dcob" + ("1" if k else ""))
    s.old = .05
    R = random.Random(31 + k)
    s.bx((0, -.10, 0), (4, .08, 4), "#6b6150", "stone")
    n = 11
    for j in range(n):
        z0, z1 = -2 + 4 * j / n, -2 + 4 * (j + 1) / n
        x = -2 - (.17 if j % 2 else 0)
        while x < 2:
            w = R.uniform(.30, .52)
            a, b = max(-2, x), min(2, x + w)
            x += w
            if b - a < .08:
                continue
            m = (a + b) / 2
            h = R.uniform(-.004, .016)
            c = srgb(("#a39a86", "#8f8672", "#b1a68e", "#857d6d", "#9c8f78")[R.randrange(5)]) * R.uniform(.88, 1.1)
            s.grid("t", [[(p, h - (.05 if p in (a + .012, b - .012) or q in (z0 + .012, z1 - .012) else 0), q) for p in (a + .012, a + .05, b - .05, b - .012)] for q in (z0 + .012, z0 + .05, z1 - .05, z1 - .012)], c, "stone", "body", 0, out=(m, -5, (z0 + z1) / 2))
    return s


# ================= ของเล่นกับของใช้ =================
def p_toyship():
    """เรือไม้จำลอง หัวเรือไปทาง -x"""
    s = Du("p_toyship")
    s.old = 0
    L, B = .34, .10
    G = []
    for u in np.linspace(-1, 1, 15):
        w = B / 2 * max(.02, 1 - abs(u) ** (2.2 if u < 0 else 5)) ** .7 * (1 if u < .9 else .85)
        yk = -.055 + .05 * max(0, -u) ** 3
        yt = .022 + .030 * max(0, -u) ** 2 + .026 * max(0, u) ** 2
        G.append([(u * L / 2, yt + (yk - yt) * math.sin(q) ** .8 if math.sin(q) > 0 else yt, w * math.cos(q)) for q in np.linspace(0, math.pi, 11)])
    s.grid("t", G, "#8a5f3c", "wood", "body", .004, out=(0, .04, 0))
    s.grid("t", [[(g[0][0], .010 + .02 * abs(g[0][0] / L * 2) ** 2, g[0][2] * f) for f in (-.96, 0, .96)] for g in G], "#a87c52", "wood", "body", 0, out=(0, -9, 0))
    for k in (0, -1):
        s.tube("t", [np.array(g[k]) + [0, .002, 0] for g in G], .0045, "#6b452a", "wood", "body", 5)
    s.bx((.125, .045, 0), (.07, .035, .07), "#8a5f3c"); s.bx((.125, .066, 0), (.08, .008, .08), "#6b452a")
    s.tube("t", [(-.15, .045, 0), (-.245, .085, 0)], [.006, .003], "#6b452a", "wood", "body", 6)
    for x, h in ((-.055, .235), (.055, .27)):
        s.tube("t", [(x, 0, 0), (x, h, 0)], [.0065, .004], "#7a5232", "wood", "body", 7)
        for f, w in ((.58, .075), (.84, .052)):
            s.tube("t", [(x + .005, h * f, -w), (x + .005, h * f, w)], .0036, "#6b452a", "wood", "body", 5)
        s.lathe("t", [(.012, 0), (.014, .006), (.012, .012)], (x, h * .7, 0), "#6b452a", "wood", "body", 8)
    for a, b in (((-.240, .083, 0), (-.055, .232, 0)), ((-.055, .232, 0), (.055, .265, 0)), ((.055, .265, 0), (.165, .055, 0)), ((-.055, .2, 0), (-.03, .02, .045)), ((-.055, .2, 0), (-.03, .02, -.045)), ((.055, .225, 0), (.085, .02, .045)), ((.055, .225, 0), (.085, .02, -.045))):
        s.tube("t", [a, b], .0013, "#c8b48c", "straw", "body", 4)
    return s


def p_doll():
    s = Du("p_doll")
    s.old = 0
    C, C2, SK_ = "#b7a27e", "#94805f", "#cdb795"
    ell = lambda c, r, col, k="cloth": s.lathe("t", [(max(.0004, r[0] * math.cos(a)), r[1] * math.sin(a)) for a in np.linspace(-HF, HF, 9)], c, col, k, "body", 12, sx=r[2] / r[0])
    s.lathe("t", [(.001, 0), (.058, .0), (.054, .02), (.040, .075), (.030, .10), (.028, .135), (.020, .155), (.001, .158)], (0, 0, 0), C, "cloth", "body", 14)
    s.lathe("t", [(.0325, .094), (.036, .098), (.0325, .102)], (0, 0, 0), C2, "cloth", "body", 14)
    ell((0, .200, 0), (.044, .046, .040), SK_)
    s.grid("t", [[(math.sin(a) * r, .205 + z, -math.cos(a) * r * .95 + .004) for a in np.linspace(-1.9, 1.9, 13)] for r, z in ((.050, -.035), (.051, 0), (.046, .028), (.028, .046), (.002, .052))], C2, "cloth", "body", .003, out=(0, .2, 0))
    for e in (-1, 1):
        s.tube("t", [(e * .026, .140, 0), (e * .062, .112, .012), (e * .092, .092, .022)], [.014, .013, .011], C2, "cloth", "body", 8)
        ell((e * .098, .088, .024), (.014, .014, .012), SK_)
        s.tube("t", [(e * .022, .01, 0), (e * .024, -.055, .004), (e * .026, -.085, .004)], [.015, .014, .013], SK_, "cloth", "body", 8)
        ell((e * .027, -.092, .012), (.016, .013, .024), "#6a4f38")
        s.lathe("t", [(.0055, 0), (.004, .003), (.0004, .0035)], (e * .016, .206, .0385), "#2a1f18", "leather", "body", 8, ax=(0, 0, 1))
        s.tube("t", [(e * .040, .19, .012), (e * .050, .165, .016), (e * .046, .145, .018)], [.009, .008, .004], "#8a6236", "straw", "body", 6)
    return s


def p_mapd():
    """ม้วนแผนที่เปิดปลาย"""
    s = Du("p_mapd")
    s.old = 0
    s.lathe("t", [(.026, -.17), (.028, -.168), (.028, .168), (.026, .17), (.020, .165), (.018, .02), (.001, .01)], (0, 0, 0), "#d9c79c", "cloth", "body", 16)
    s.lathe("t", [(.001, -.165), (.020, -.165), (.026, -.17)][::-1], (0, 0, 0), "#b8a274", "cloth", "body", 16)
    s.grid("t", [[(.0285 * math.cos(a) + .002, y, .0285 * math.sin(a)) for y in (-.168, 0, .168)] for a in (.0, .3, .5)], "#c7b384", "cloth", "body", .001, out=(0, 0, 0))
    return s


def d_toys():
    """ห่วงไม้ เรือเล็ก ตะกร้า เหยือก"""
    s = Du("dtoys")
    c = np.array([0, .33, 0])
    for r, w in ((.325, .012), (.300, .012)):
        s.tube("t", [c + np.array([r * math.cos(a), r * math.sin(a), .10 * (math.sin(a) + 1)]) for a in np.linspace(0, math.tau, 41)], w, "#8a6238", "wood", "body", 7)
    _wick(s, (.72, 0, .1), .22, .22, .24)
    s.tube("t", [(.72 + .21 * math.cos(a), .22 + .24 * math.sin(a), .1) for a in np.linspace(0, math.pi, 15)], .011, WK2, "straw", "body", 7)
    s.lathe("t", [(.001, 0), (.10, 0), (.15, .10), (.16, .20), (.12, .32), (.062, .37), (.058, .42), (.072, .45), (.060, .45), (.05, .38), (.001, .36)], (1.25, 0, .05), "#a88458", "stone", "body", 20)
    s.tube("t", [(1.19, .42, .05), (1.09, .42, .05), (1.06, .33, .05), (1.10, .25, .05)], .014, "#9a7850", "stone", "body", 8, sub=3)
    return s


def d_hut():
    return _cottage("dhut", 0)


def d_raft():
    return _cottage("draft", 1)


DUTCH = [d_manor, d_plaster, d_thai, d_hut, d_raft, d_spice, d_fish, d_cloth, d_cob, lambda: d_cob(1), d_toys, p_toyship, p_doll, p_mapd]
