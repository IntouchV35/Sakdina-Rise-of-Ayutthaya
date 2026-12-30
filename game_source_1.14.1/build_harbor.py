"""ท่าเรือสำเภา: สถานีการค้าฮอลันดา ตึกร้านจีน โกดัง เรือนไทย เรือกำปั่นสามเสา สำเภาจีน เขื่อนหิน สะพานท่า และของบนท่า ตามภาพอ้างอิง 8 ภาพ  หน่วยเมตร หน้าอาคารหัน +Z"""
TC, TC2 = "#b05a3c", "#c97a55"                                  # กระเบื้องดินเผา
GR1, GR2, GR3 = "#565a59", "#43474a", "#6d7170"                 # สันปูนเทาแบบจีน
LM, LM2 = "#dcd4c2", "#c9bfa9"                                  # ปูนขาวเก่า
BK = "#a3624a"                                                  # อิฐ
DW, DW2, DW3, DW4 = "#5a4030", "#432e21", "#6f523c", "#33231a"  # ไม้เก่า
GW, GW2 = "#7d6a56", "#66543f"                                  # ไม้ตากแดดฝน
RP, IR = "#a88d5e", "#35322f"                                   # เชือก เหล็ก


class Hb(Jp):
    old = .12
    vr = None
    rcol = None                                                 # สีสันหลังคา
    plain = False                                               # จั่วก่ออิฐ ไม่มีปั้นลมกับหน้าสัน

    def kbar(s, pts, w, h, col=None, kind="stone"):
        Jp.kbar(s, pts, w, h, s.rcol or KT2 if col is None else col, kind)

    def kbar2(s, pts, w, h, col):
        if not (s.plain and h == .30):
            Jp.kbar2(s, pts, w, h, col)

    def oni(s, p, d, k=1.0):
        if s.plain:
            return
        g = globals()
        o = g["KT"], g["KT3"]
        if s.rcol:
            g["KT"], g["KT3"] = s.rcol, GR3
        Jp.oni(s, p, d, k * .8)
        g["KT"], g["KT3"] = o

    def slab(s, rows, *a, **k):
        if not (s.plain and rows[0][0] == -.62):
            Jp.slab(s, rows, *a, **k)

    def grid(s, piece, G, col, kind, *a, **k):
        if s.vr is not None and kind == "stone" and isinstance(col, str) and col == TC:
            c = srgb(TC) * s.vr.uniform(.78, 1.16)              # กระเบื้องแต่ละแถวเผาสุกไม่เท่ากัน
            col = np.clip(c * [1, s.vr.uniform(.86, 1.08), s.vr.uniform(.82, 1.05)], 0, 1)
        return super().grid(piece, G, col, kind, *a, **k)

    def troof(s, *a, ridge_col=GR1, seed=1, **k):
        """หลังคากระเบื้องกาบดินเผา ใช้โครงเดียวกับหลังคาจั่วปั้นหยา"""
        g = globals()
        o = g["KT"], g["KT2"], g["KT3"], g["JW"], g["JW2"], g["JW3"], g["PL"]
        g["KT"], g["KT2"], g["KT3"], g["JW"], g["JW2"], g["JW3"], g["PL"] = TC, ridge_col, TC2, DW, DW2, DW3, LM
        k.setdefault("eave", DW)
        s.vr, s.rcol = random.Random(seed), ridge_col
        f = s.roof(*a, wall=k.pop("wall", LM), **k)
        s.vr = None
        g["KT"], g["KT2"], g["KT3"], g["JW"], g["JW2"], g["JW3"], g["PL"] = o
        return f

    def turn(s, a, d=(0, 0, 0)):
        c, n = math.cos(a), math.sin(a)
        for p in s.parts:
            V = np.asarray(p["V"], float)
            p["V"] = np.c_[V[:, 0] * c + V[:, 2] * n, V[:, 1], -V[:, 0] * n + V[:, 2] * c] + d

    def bx(s, c, sz, col=W1, kind="wood", ry=0, rx=0, rz=0):
        super().bx(c, sz, col, kind, ry, rx, rz)
        if kind == "brick":                                     # แนวอิฐนอนเสมอ
            p = s.parts[-1]
            V = p["V"]
            U = np.zeros((len(V), 2))
            for f in p["F"]:
                n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
                n = n / (np.linalg.norm(n) + 1e-9)
                for k in f:
                    U[k] = (V[k][0], V[k][2]) if abs(n[1]) > .7 else (V[k][0] * n[2] - V[k][2] * n[0], V[k][1])
            p["U"] = U
            p["C"] = p["C"] * np.clip(1 + .12 * noise3(V, 1.3, 4), .75, 1.2)[:, None]

    # ---------- ผนังอิฐฉาบปูนกะเทาะ ----------
    def pwall(s, F, u0, u1, y0, y1, holes=(), th=.34, peel=.5, seed=1, top=None, st=.34, base=1.1, n0=0, col=LM, brick=BK):
        """ผนังอิฐ มีปูนฉาบเหลือเป็นหย่อม  holes = (กลาง, กว้าง, ล่าง, สูงถึงยอด, โค้ง 0/1)  top(u) = ขอบบน"""
        U = sorted({round(v, 4) for v in list(np.linspace(u0, u1, max(2, int((u1 - u0) / st) + 1))) + [c + e * w / 2 for c, w, *_ in holes for e in (-1, 1)]})
        Y = sorted({round(v, 4) for v in list(np.linspace(y0, y1, max(2, int((y1 - y0) / st) + 1))) + [v for _, _, b, h, *_ in holes for v in (b, b + h)] + list(getattr(top, "ys", ()))})
        U = [U[0]] + [b for a, b in zip(U, U[1:]) if b - a > .012]
        Y = [Y[0]] + [b for a, b in zip(Y, Y[1:]) if b - a > .012]
        P = lambda u, y, n: np.array([F(u, n0 + n)[0], y, F(u, n0 + n)[1]])
        off = np.array([seed * 7.3, seed * 3.1, seed * 5.7])

        def fld(Q):
            Q = np.asarray(Q, float)
            v = noise3(Q + off, 1.15, seed) * .42 + noise3(Q + off, 3.4, seed + 3) * .30 + noise3(Q + off, 9.0, seed + 5) * .14
            v = v + peel * .62
            v = v - np.clip(1 - (Q[:, 1] - y0) / base, 0, 1) * .42        # โคนผนังกะเทาะมาก
            return v
        Vb, Fb, Ub = [], [], []
        cells = []
        for a, b in zip(U, U[1:]):
            for c, d in zip(Y, Y[1:]):
                m, q = (a + b) / 2, (c + d) / 2
                if any(abs(m - h[0]) < h[1] / 2 and h[2] < q < h[2] + h[3] for h in holes) or (top and q > top(m)):
                    continue
                cells.append((a, b, c, d))
                k = len(Vb)
                for u, y in ((a, c), (b, c), (b, d), (a, d)):
                    Vb.append(P(u, y, 0))
                    Ub.append((u, y))
                Fb.append((k, k + 1, k + 2, k + 3))
        Vb = np.array(Vb)
        bc = srgb(brick) if isinstance(brick, str) else np.asarray(brick, float)
        s.add("t", Vb, Fb, Ub, bc * np.clip(.98 + .20 * noise3(Vb + off, 2.6, seed + 8) + .10 * noise3(Vb + off, .7, seed + 9), .66, 1.2)[:, None], "brick")
        # ปูนฉาบ: ตัดขอบตามเส้นระดับของสนามสุ่ม ได้ขอบกะเทาะเป็นธรรมชาติ
        pts = np.array([[P(u, y, 0) for u, y in ((a, c), (b, c), (b, d), (a, d))] for a, b, c, d in cells])
        f = fld(pts.reshape(-1, 3)).reshape(-1, 4)
        V, G, W, E = [], [], [], []
        nrm = np.asarray(F.n, float)
        o = nrm * .035
        for (a, b, c, d), p, v in zip(cells, pts, f):
            uv = np.array(((a, c), (b, c), (b, d), (a, d)))
            if v.min() > 0:
                k = len(V)
                V += list(p + o)
                W += list(uv)
                G.append((k, k + 1, k + 2, k + 3))
                continue
            if v.max() <= 0:
                continue
            q, w, cut = [], [], []
            for i in range(4):
                j = (i + 1) % 4
                if v[i] > 0:
                    q.append(p[i]); w.append(uv[i])
                if (v[i] > 0) != (v[j] > 0):
                    t = v[i] / (v[i] - v[j])
                    q.append(p[i] + (p[j] - p[i]) * t); w.append(uv[i] + (uv[j] - uv[i]) * t)
                    cut.append(len(q) - 1)
            if len(q) < 3:
                continue
            k = len(V)
            V += [x + o for x in q]
            W += w
            G += [(k, k + i, k + i + 1) for i in range(1, len(q) - 1)]
            if len(cut) == 2:                                  # สันความหนาปูน
                x, y = q[cut[0]], q[cut[1]]
                e = len(V)
                V += [x + o, y + o, y, x]
                W += [(0, 0), (1, 0), (1, .03), (0, .03)]
                G += [(e, e + 1, e + 2, e + 3), (e + 3, e + 2, e + 1, e)]
        if G:
            V = np.array(V)
            pc = srgb(col) if isinstance(col, str) else np.asarray(col, float)
            yt = V[:, 1].max()
            run_ = np.clip(noise3((V + off) * [1, .10, 1], 5.0, seed + 11), 0, 1) * np.clip(1 - (yt - V[:, 1]) / 2.2, 0, 1)     # คราบน้ำไหล
            wet_ = np.clip(1 - (V[:, 1] - y0) / 1.5, 0, 1) * np.clip(.55 + .6 * noise3(V + off, 1.9, seed + 12), 0, 1)
            k = np.clip(.30 * run_ + .42 * wet_ + .10 * np.clip(noise3(V + off, .9, seed + 13), 0, 1), 0, .6)[:, None]
            s.add("t", V, G, W, pc * (1 - k * [.80, .88, 1.0]), "stone")
        for c, w, b, h, *r in holes:
            s.reveal(F, c, w, b, h, bool(r and r[0]), th, n0, col, brick)

    def reveal(s, F, c, w, b, h, arc, th, n0, col, brick):
        P = lambda u, y, n: np.array([F(u, n0 + n)[0], y, F(u, n0 + n)[1]])
        R = w / 2
        ya = b + h - (R if arc else 0)
        ctr = P(c, b + h / 2, 0)
        for e in (-1, 1):
            s.grid("t", [[P(c + e * R, y, n) for y in (b, ya)] for n in (.035, -th)], col, "stone", "body", 0, out=P(c + e * w * 9, b + h / 2, 0))
            T = s.parts[-1]
            m = np.array([np.mean([T["V"][k] for k in f], 0) for f in T["F"]])
            n = np.cross(T["V"][T["F"][0][1]] - T["V"][T["F"][0][0]], T["V"][T["F"][0][2]] - T["V"][T["F"][0][0]])
            if n @ (ctr - m[0]) < 0:
                T["F"] = [f[::-1] for f in T["F"]]
        s.grid("t", [[P(c + x, b, n) for x in (-R, R)] for n in (.035, -th)], col, "stone", "body", 0, out=P(c, b - 5, 0))
        if not arc:
            s.grid("t", [[P(c + x, b + h, n) for x in (-R, R)] for n in (.035, -th)], col, "stone", "body", 0, out=P(c, b + h + 5, 0))
            return
        A = np.linspace(0, math.pi, 13)
        C = [(c + R * math.cos(a), ya + R * math.sin(a)) for a in A]
        s.grid("t", [[P(u, y, n) for u, y in C] for n in (.02, -th)], col, "stone", "body", 0, out=P(c, b + h + 9, 0))
        s.grid("t", [[P(u, y, .0) for u, y in C], [P(u, b + h, .0) for u, _ in C]], brick, "brick", "body", 0, out=P(c, ya, -9))
        m = max(9, int(R * math.pi / .13)) | 1                 # อิฐเรียงรอบวงโค้ง
        for i in range(m):
            a = math.pi * (i + .5) / m
            x, z = F(c + (R + .13) * math.cos(a), n0 + .035)
            s.bx((x, ya + (R + .13) * math.sin(a), z), (.27, (R + .2) * math.pi / m * .88, .11), srgb(BK) * (.82 + .3 * ((i * 7) % 5) / 5), "stone", F.ry, 0, a)

    def B(s, F, u, y, n, sz, col=DW, k="wood", rz=0):
        x, z = F(u, n)
        s.bx((x, y, z), sz, col, k, F.ry, 0, rz)

    def board(s, F, u, y, n, w, h, col=DW, d=.055, seed=0, a=0, iron=True):
        """บานไม้กระดานตีคาด  a = มุมกางจากขอบ (บานหน้าต่าง/ประตู), u = ขอบบานพับ, w มีเครื่องหมายบอกทิศ"""
        c, q = math.cos(a), math.sin(a)
        x0, z0 = F(u, n)
        t = np.array([F(u + 1, n)[0] - x0, 0, F(u + 1, n)[1] - z0])
        nn = np.asarray(F.n, float)
        D = t * math.copysign(1, w) * c + nn * q
        N = np.cross([0, 1, 0], D)
        ry = math.atan2(-D[2], D[0])
        W = abs(w)
        m = max(2, int(W / .17))
        R = random.Random(seed + int(W * 100))
        for i in range(m):
            p = np.array([x0, y, z0]) + D * W * (i + .5) / m
            s.bx(p, (W / m - .008, h, d), srgb(col) * R.uniform(.82, 1.12), "wood", ry)
        s.fine = True
        for f in ((-.34, .34) if h < 1.9 else (-.38, 0, .38)):
            for e in (-1, 1):
                p = np.array([x0, y + h * f, z0]) + D * W * .5 + N * e * (d / 2 + .015)
                s.bx(p, (W * .94, .075 + .02 * (h > 1.9), .03), DW2, "wood", ry)
                if iron:
                    s.bx(p + N * e * .02 - D * W * .16, (W * .55, .03, .012), IR, "metal", ry)
        s.fine = False

    def swin(s, F, u, y, w, h, arc=1, n0=0, seed=0, a=2.6, bars="grid", deep=.2, shut=True, dark=True):
        """หน้าต่าง: วงกบ ลูกกรง บานกระดานสองข้าง  y = ขอบล่าง"""
        R = w / 2
        ya = h - (R if arc else 0)
        if dark:
            s.B(F, u, y + h / 2, n0 - deep - .08, (w + .1, h, .04), "#17100b")
        for e in (-1, 1):
            s.B(F, u + e * (R - .04), y + ya / 2, n0 - deep, (.09, ya, .09), DW2)
        s.B(F, u, y + .04, n0 - deep, (w, .09, .10), DW2)
        s.B(F, u, y + ya, n0 - deep, (w, .08, .10), DW2)
        s.B(F, u, y - .07, n0 + .06, (w + .34, .13, .26), LM2, "stone")
        s.fine = True
        for i in range(1, 5 if bars == "grid" else 7):
            q = i / (5 if bars == "grid" else 7)
            s.B(F, u - R + w * q, y + h * .47, n0 - deep, (.032, h * .92, .032), DW if bars == "grid" else IR, "wood" if bars == "grid" else "metal")
        if bars == "grid":
            for i in range(1, 5):
                s.B(F, u, y + ya * i / 5, n0 - deep, (w, .03, .03), DW)
        s.fine = False
        if shut:
            for e in (-1, 1):
                s.board(F, u + e * (R + .02), y + ya / 2, n0 + .09, e * w * .5, ya, seed=seed + e, a=math.pi - a, iron=False)

    def anchor(s, F, u, y, n=.06, h=.62):
        """เหล็กยึดผนัง"""
        s.B(F, u, y, n, (.05, h, .04), IR, "metal")
        for e in (-1, 1):
            s.B(F, u + .05 * e, y + h * .44 * e, n, (.13, .045, .04), IR, "metal", .5)

    def glyph(s, F, t, u, y, n, h, col, d=.03, kind="gold", serif=False, step=0, rz=0):
        """ตัวอักษรนูน"""
        cu = bpy.data.curves.new("g", "FONT")
        cu.font = bpy.data.fonts.load("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc" if not serif else "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", check_existing=True)
        cu.resolution_u = 2
        cu.extrude = d / 2
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        cu.size = h
        cu.body = t
        o = bpy.data.objects.new("g", cu)
        bpy.context.scene.collection.objects.link(o)
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        V = np.array([v.co[:] for v in me.vertices])
        c, q = math.cos(rz), math.sin(rz)
        Q = []
        for x, yy, z in V:
            X, Z = F(u + x * c - yy * q, n + z)
            Q.append((X, y + x * q + yy * c, Z))
        s.add("t", np.array(Q), [tuple(p.vertices) for p in me.polygons], [(x, yy) for x, yy, _ in V], col, kind)
        bpy.data.objects.remove(o)

    def peg(s, a, b, r, col=GW2, seg=9):
        s.tube("t", [np.asarray(a, float), (np.asarray(a, float) + b) / 2, np.asarray(b, float)], [r * 1.05, r, r * .96], col, "wood", "body", seg)

    def wrap(s, x, y, z, r, n=5, R_=.026):
        """เชือกพันเสา"""
        s.tube("t", [(x + (r + R_ * .7) * math.cos(t), y + t * R_ * 1.9 / 6.283, z + (r + R_ * .7) * math.sin(t)) for t in np.linspace(0, 6.283 * n, 9 * n)], R_, RP, "straw", "body", 5)

    def coil(s, x, y, z, r=.42, n=4):
        for k in range(n):
            s.tube("t", [(x + (r - .02 * k) * math.cos(t), y + .035 + k * .055, z + (r - .02 * k) * math.sin(t)) for t in np.linspace(0, 6.283, 19)], .036, srgb(RP) * (.85 + .1 * k), "straw", "body", 5)

    def sack2(s, x, y, z, w=.72, h=.30, d=.46, ry=0, col="#b9a37a"):
        """กระสอบนอน"""
        U = np.linspace(-1, 1, 9)
        A = np.linspace(0, 6.283, 11)
        c, q = math.cos(ry), math.sin(ry)
        G = []
        for u in U:
            k = max(1e-5, 1 - abs(u) ** 3.2) ** .5
            row = []
            for a in A:
                X, Y, Z = u * w / 2, h / 2 + h / 2 * k * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)), d / 2 * k * math.copysign(abs(math.cos(a)) ** .75, math.cos(a))
                row.append((x + X * c + Z * q, y + Y, z - X * q + Z * c))
            G.append(row)
        s.grid("t", G, col, "cloth", "body", 0, out=(x, y + h / 2, z))

    def sacks(s, x, z, y=0, n=(3, 2, 1), ry=0, seed=1, col="#b9a37a"):
        R = random.Random(seed)
        for k, m in enumerate(n):
            for i in range(m):
                o = (i - (m - 1) / 2) * .50
                s.sack2(x + math.sin(ry) * o, y + k * .26, z + math.cos(ry) * o, .78, .30, .52, ry + R.uniform(-.12, .12), srgb(col) * R.uniform(.88, 1.1))

    def basket(s, x, z, r=.30, h=.5, y=0, lid=False, col="#a8844f"):
        s.lathe("t", [(r * .8, 0), (r, h * .6), (r * 1.04, h), (r * .97, h), (r * .9, h * .7), (.001, h * .66)] if not lid else [(r * .8, 0), (r, h * .6), (r * 1.0, h), (r * 1.08, h), (r * 1.08, h + .06), (.001, h + .10)], (x, y, z), col, "straw", "body", 14)
        for f in (.15, .5, .85, .98):
            s.lathe("t", [(r * (.8 + .22 * f), h * f - .018), (r * (.84 + .22 * f), h * f), (r * (.8 + .22 * f), h * f + .018)], (x, y, z), srgb(col) * .72, "straw", "body", 14)

    def bar(s, x, z, r=.32, h=.8, y=0, lay=None, col="#7b5636"):
        """ถังไม้โอ๊กรัดเหล็ก"""
        ax, o = ((0, 1, 0), (x, y, z)) if lay is None else ((math.cos(lay), 0, -math.sin(lay)), (x - math.cos(lay) * h / 2, y + r, z + math.sin(lay) * h / 2))
        s.lathe("t", [(.001, h * .04), (r * .78, h * .04), (r * .80, 0), (r * .93, h * .22), (r, h * .5), (r * .93, h * .78), (r * .80, h), (r * .78, h * .96), (.001, h * .96)], o, col, "wood", "body", 16, ax)
        for f, k in ((.08, .855), (.27, .965), (.73, .965), (.92, .855)):
            s.lathe("t", [(r * k * .99, h * f - .028), (r * k * 1.03, h * f), (r * k * .99, h * f + .028)], o, IR, "metal", "body", 16, ax)

    def crate2(s, x, y, z, k=.8, ry=0, h=None, col="#83603f"):
        h = h or k
        c, q = math.cos(ry), math.sin(ry)
        L = lambda a, b, d: (x + a * c + d * q, y + b, z - a * q + d * c)
        s.bx(L(0, h / 2, 0), (k * .96, h * .97, k * .96), col, "wood", ry)
        s.fine = True
        m = max(3, int(h / .2))
        for i in range(m):                                    # ร่องกระดาน
            s.bx(L(0, h * (i + .5) / m, 0), (k * .975, h / m - .02, k * .975), srgb(col) * (.9 + .18 * ((i * 3) % 4) / 4), "wood", ry)
        s.fine = False
        for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            s.bx(L(a * k * .46, h / 2, d * k * .46), (k * .11, h, k * .11), DW3, "wood", ry)
        for f in (.06, .94):
            for e in (-1, 1):
                s.bx(L(0, h * f, e * k * .48), (k * .84, h * .11, k * .06), DW3, "wood", ry)
                s.bx(L(e * k * .48, h * f, 0), (k * .06, h * .11, k * .84), DW3, "wood", ry)
        s.fine = True
        an = math.atan2(h * .8, k * .84)
        for e in (-1, 1):
            s.bx(L(0, h / 2, e * k * .487), (k * 1.12, k * .09, k * .03), DW3, "wood", ry, 0, an * e)
        s.fine = False

    def post4(s, x, z, y0, y1, w=.2, col=DW, k="wood"):
        s.bx((x, (y0 + y1) / 2, z), (w, y1 - y0, w), col, k)

    def nlflag(s, x, y, z, w=2.0, h=1.3, d=1, cols=("#a5261f", "#e6e0d2", "#27407e"), voc=True, ax=(1, 0)):
        """ธงสามสี แดง ขาว น้ำเงิน ผูกข้างเสา (x, z)"""
        U = np.linspace(0, 1, 13)
        P = lambda u, v: np.array([x + ax[0] * d * (.04 + w * u), y - h * v - .10 * u * u, z + ax[1] * d * (.04 + w * u)]) + np.array([-ax[1], 0, ax[0]]) * .10 * math.sin(u * 8 + v) * u
        for i, c in enumerate(cols):
            s.grid("t", [[P(u, (i + v) / 3) for u in U] for v in np.linspace(0, 1, 4)], c, "cloth", "body", .006, out=(x - ax[1] * 0 + ax[1] * 5, y, z - ax[0] * 5))


Hb.hull = Life.hull
HARBOR = []


# ================= สถานีการค้าฮอลันดา =================
def h_voc():
    s = Hb("vochouse")
    s.plain = True
    L, W, G1, G2, H = 13.0, 8.4, 3.9, 7.3, 4.9                  # สร้างสันตาม x หน้าจั่วอยู่ +x แล้วหมุนตอนท้าย
    s.blocks(-L / 2 - .35, L / 2 + .35, -W / 2 - .35, W / 2 + .35, -.4, .42, seed=3)
    fr, bk = s.face(L / 2, 0, math.pi / 2), s.face(-L / 2, 0, -math.pi / 2)
    rt, lf = s.face(0, -W / 2, math.pi), s.face(0, W / 2, 0)
    # หน้าจั่วขั้นบันได
    nst = 7
    def top(u):
        k = min(nst - 1, int(abs(u) / (W / 2 + .32) * nst))
        return G2 + H + .85 - k * (H + .55) / (nst - 1) if abs(u) < W / 2 + .32 else 0
    top.ys = [G2 + H + .85 - k * (H + .55) / (nst - 1) for k in range(nst)]
    hw = W / 2 + .30
    st = [(W / 2 + .32) * k / nst for k in range(1, nst + 1)]
    for F, side in ((fr, 1), (bk, 0)):
        H_ = [(0, 1.75, .42, 2.75, 1)] if side else []
        H_ += [(-2.75, .72, 1.5, 1.35, 1), (2.75, .72, 1.5, 1.35, 1)] if side else [(-2.2, 1.0, 1.4, 1.6, 1), (2.2, 1.0, 1.4, 1.6, 1)]
        H_ += [(-1.95, 1.15, 4.75, 1.75, 1), (1.95, 1.15, 4.75, 1.75, 1), (0, .95, 8.35, 1.6, 1)]
        s.pwall(F, -hw, hw, .4, G2 + H + .85, H_, .42, .34 if side else .2, 11 + side, top, .36, 1.6)
        for k in range(nst):                                    # หัวขั้นบันได ปูนทับ
            for e in (-1, 1):
                a, b = (W / 2 + .32) * k / nst, (W / 2 + .32) * (k + 1) / nst
                if k == 0 and e < 0:
                    continue
                u, w = ((a + b) / 2 * e, b - a) if k else (0, 2 * b)
                s.B(F, u, top.ys[k] + .06, -.16, (w + .10, .13, .60), LM2, "stone")
                if k:
                    s.B(F, a * e, (top.ys[k] + top.ys[k - 1]) / 2, -.2, (.035, top.ys[k - 1] - top.ys[k], .42), BK, "stone")
        s.B(F, 0, G2 + H * .5, -.42, (.1, .1, .1), LM, "stone")
        G = [[(F(u, -.42)[0], y, F(u, -.42)[1]) for u in (-hw, hw)] for y in (.4, G2)]
        for y, h, d in ((4.25, .20, .20), (G2 + .05, .16, .16)):
            s.B(F, 0, y, .07, (2 * hw + .06, h, d), LM2, "stone")
        for i, (u, w, y, h, _) in enumerate(H_):
            if side and i == 0:
                continue
            s.swin(F, u, y, w, h, 1, 0, i, 2.55 if y > 3 else 0, "grid" if y > 3 else "bar", .2, y > 3)
        for u, y in ((-3.6, 5.7), (0, 5.7), (3.6, 5.7), (-1.9, 8.9), (1.9, 8.9), (0, 11.2), (-3.0, 7.7), (3.0, 7.7)):
            s.anchor(F, u, y)
    # ประตูหน้า
    s.B(fr, 0, 1.75, -.75, (2.0, 2.9, .05), "#120c08")
    for e in (-1, 1):
        s.board(fr, e * .90, 1.62, .10, e * .86, 2.35, seed=e, a=.75, col="#6a4a33")
        s.B(fr, e * 1.12, 1.65, .05, (.26, 2.45, .16), LM2, "stone")
    s.B(fr, 0, 3.76, .09, (2.3, .90, .10), LM2, "stone")
    s.B(fr, 0, 3.76, .13, (2.06, .70, .06), LM, "stone")
    for t, u, y, h in (("V", 0, 3.77, .80), ("O", -.27, 3.88, .40), ("C", .27, 3.88, .40)):
        s.glyph(fr, t, u, y, .17, h, "#4f463a", .03, "stone", True)
    # ผนังข้างกับช่องหน้าต่าง
    X = [-4.4, -1.5, 1.5, 4.4]
    for F, sd in ((rt, 1), (lf, 0)):
        up = [(x, 1.05, 4.85, 1.45, 0) for x in X]
        lo = [(x, 1.15, .42, 2.35, 1) if i in (1,) else (x, 1.0, 1.25, 1.6, 1) for i, x in enumerate(X)]
        s.pwall(F, -L / 2, L / 2, .4, G2, up + lo, .4, .42, 21 + sd, None, .38, 1.4)
        for i, (u, w, y, h, _) in enumerate(up):
            s.swin(F, u, y, w, h, 0, 0, i, 2.5)
        for i, (u, w, y, h, _) in enumerate(lo):
            if y < 1:
                s.B(F, u, y + h / 2, -.25, (w, h, .06), DW2)
                s.board(F, u - w / 2 + .03, y + 1.0, -.16, w * .94, 1.95, a=0, col="#6a4a33")
            else:
                s.swin(F, u, y, w, h, 1, 0, i, 0, "bar", .2, False)
        s.B(F, 0, 4.25, .06, (L + .1, .18, .18), LM2, "stone")
        s.B(F, 0, G2 - .06, .10, (L, .2, .26), LM2, "stone")
    s.bx((0, 3.7, 0), (L - 1.6, 6.4, W - 1.6), "#1a120d")
    # หลังคา
    s.troof(L / 2 - .05, W / 2 + .62, H - .15, G2 - .28, c=1.03, up=0, pitch=.36, row=.52, ridge_col="#a5533a", seed=2, hz=None)
    for F, sd in ((rt, 1), (lf, 0)):                            # กันสาดแคบใต้ชายคา ตามภาพ
        for x in np.linspace(-L / 2 + .6, L / 2 - .6, 8):
            a, b = F(x, .05), F(x, .62)
            s.beam((a[0], G2 - .75, a[1]), (b[0], G2 - .22, b[1]), .09, .10, DW2)
    # ปล่องและยอดจั่ว
    for e in (-1, 1):
        s.bx((e * (L / 2 - .16), G2 + H + 1.15, 0), (.62, .55, .95), LM, "stone")
        s.bx((e * (L / 2 - .16), G2 + H + 1.46, 0), (.76, .12, 1.1), LM2, "stone")
    # ระเบียงโค้งด้านขวา (-z)
    D, zc = 2.9, -W / 2 - 2.9
    s.blocks(-L / 2 - .1, L / 2 + .1, zc - .3, -W / 2, -.4, .40, seed=6)
    s.bx((0, .41, -W / 2 - D / 2), (L, .05, D), "#a4664a", "brick")
    ar = s.face(0, zc, math.pi)
    n = 5
    ho = [(-L / 2 + L * (i + .5) / n, 1.75, .42, 2.45, 1) for i in range(n)]
    s.pwall(ar, -L / 2, L / 2, .4, 3.45, ho, .42, -.55, 31, None, .32, 1)
    for i in range(n + 1):
        u = -L / 2 + L * i / n
        s.B(ar, max(-L / 2 + .2, min(L / 2 - .2, u)), 1.0, -.18, (.62, 1.1, .62), BK, "brick")
        s.B(ar, max(-L / 2 + .2, min(L / 2 - .2, u)), 2.0, .04, (.78, .13, .22), LM2, "stone")
    for e, F in ((1, s.face(L / 2 - .2, -W / 2 - D / 2, math.pi / 2)), (-1, s.face(-L / 2 + .2, -W / 2 - D / 2, -math.pi / 2))):
        s.pwall(F, -D / 2, D / 2, .4, 3.45, [(0, 1.5, .42, 2.45, 1)], .4, -.55, 33 + e, None, .32, 1)
        q = [[(F(u, .0)[0], 3.45, F(u, 0)[1]), (F(u, 0)[0], 3.45 + 1.0 * (1 - (-u * e * -1 + D / 2) / D if e > 0 else 1 - (u + D / 2) / D), F(u, 0)[1])] for u in (-D / 2, D / 2)]
    nA = int(L / .36)
    for i in range(nA + 1):                                     # หลังคาเพิงระเบียง
        pass
    s.vr = random.Random(8)
    P = [(0, 0), (.20, 0), (.235, .062), (.28, .082), (.325, .062), (.36, 0)]
    y0, y1, z0, z1 = 4.72, 3.38, -W / 2 - .02, zc - .55
    m = int(round((L + .7) / .36))
    for i in range(m):
        a = -(L + .7) / 2 + i * (L + .7) / m
        R = []
        for k in range(6):
            for q, o in ((k / 6, 0), ((k + 1) / 6, .038)):
                R.append([(a + x, y0 + (y1 - y0) * q + h + o, z0 + (z1 - z0) * q) for x, h in P])
        s.grid("t", R, TC, "stone", "body", 0, out=(a, -4, z0 + 2))
        s.lathe("t", [(.001, .035), (.045, .03), (.062, .0), (.055, -.05)], (a + .28, y1 + .05, z1), TC2, "stone", "body", 7, ax=(0, -.3, -1))
    s.vr = None
    s.grid("t", [[(x, y0 - .10, z0), (x, y1 - .10, z1)] for x in (-(L + .6) / 2, (L + .6) / 2)], DW, "wood", "body", 0, out=(0, 9, 0))
    for i in range(14):
        x = -(L + .4) / 2 + (L + .4) * i / 13
        s.beam((x, y0 - .17, z0), (x, y1 - .17, z1 + .05), .08, .11, DW2)
    s.bx((0, 3.42, zc + .1), (L + .3, .16, .24), DW2)
    for x in (-L / 2 - .33, L / 2 + .33):
        s.beam((x, y0, z0), (x, y1 + .02, z1), .06, .2, DW2)
    # บันได ของหน้าบ้าน ธง
    for i in range(3):
        s.bx((L / 2 + .55 + i * .36, .42 - .14 * (i + .5) - .17, 0), (.40, .42 - .14 * i, 2.7), srgb("#a09a8c") * (1 - .05 * i), "stone")
    for i in range(2):
        s.bx((L / 2 + .3 + i * .34, .15 - .1 * i, -W / 2 - D / 2), (.38, .34, 1.9), "#a09a8c", "stone")
    s.bar(L / 2 + .75, 3.5, .36, .92)
    s.bar(L / 2 + .85, 2.7, .36, .92)
    s.bar(L / 2 + .75, 3.1, .34, .86, .92)
    s.crate2(L / 2 + .9, 0, 1.95, .7, .1)
    for i in range(3):
        _bale(s, L / 2 + .9, (0, 0, .5)[i], -2.0 - (0, 1.0, .5)[i], .95, .5, .62, ("#b79b66", "#a98a55", "#c0a878")[i], HF)
    for i, x in enumerate((-3.9, -1.3, 1.4, 3.9)):
        if i % 2:
            s.jar(x, zc + 1.0, .34, .42)
            s.jar(x + .75, zc + .9, .28, .42)
        else:
            s.crate2(x, .42, zc + 1.1, .72, .2)
            s.sacks(x + 1.0, zc + 1.0, .42, (2, 1), 0, i)
    s.tube("t", [(L / 2 - .25, G2 + H + 1.3, 0), (L / 2 - .25, G2 + H + 5.0, 0)], [.075, .045], "#6f5a44", "wood", "body", 8)
    s.lathe("t", [(.05, 0), (.10, .07), (.05, .16), (.001, .2)], (L / 2 - .25, G2 + H + 5.0, 0), GO, "metal", "body", 9)
    s.nlflag(L / 2 - .25, G2 + H + 4.9, 0, 2.7, 1.7, 1, ax=(0, -1))
    s.turn(-HF)
    return s


def h_yard():
    """กำแพงลานสถานี 4 ม."""
    s = Hb("vocwall")
    F, K = s.face(0, .17, 0), s.face(0, -.17, math.pi)
    s.pwall(F, -2, 2, -.3, 2.45, (), .3, .22, 41, None, .3, 1.3)
    s.pwall(K, -2, 2, -.3, 2.45, (), .3, .22, 42, None, .3, 1.3)
    s.bx((0, 2.52, 0), (4.0, .14, .56), LM2, "stone")
    s.bx((-2, 1.3, 0), (.62, 3.2, .62), LM, "stone")
    s.bx((-2, 2.98, 0), (.78, .16, .78), LM2, "stone")
    for e in (.28, -.28):
        s.bx((e, .06, .34 * (1 if e > 0 else -1)), (3.6, .3, .06), BK, "brick")
    return s


def h_ygate():
    """ซุ้มประตูลาน กว้าง 4 ม."""
    s = Hb("vocgate")
    F, K = s.face(0, .24, 0), s.face(0, -.24, math.pi)
    def top(u):
        return 3.9 if abs(u) < .75 else 3.5 if abs(u) < 1.45 else 3.05
    top.ys = [3.9, 3.5, 3.05]
    for f, q in ((F, 1), (K, 2)):
        s.pwall(f, -2, 2, -.3, 3.9, [(0, 1.9, -.29, 3.0, 1)], .24, .25, 44 + q, top, .3, 1.2)
        for u in (-1.18, 1.18):
            s.B(f, u, .95, .07, (.34, 2.5, .14), LM2, "stone")
            s.B(f, u, 2.2, .09, (.46, .14, .2), LM, "stone")
    for u, w, y in ((0, 1.6, 3.9), (1.1, .8, 3.5), (-1.1, .8, 3.5), (1.73, .62, 3.05), (-1.73, .62, 3.05)):
        s.bx((u, y + .06, 0), (w, .13, .74), LM2, "stone")
    s.lathe("t", [(.16, 0), (.26, .12), (.26, .3), (.10, .46), (.001, .5)], (0, 3.95, 0), LM2, "stone", "body", 12)
    s.board(F, -.93, 1.15, -.3, .9, 2.35, a=-1.1, col="#6a4a33")
    s.board(F, .93, 1.15, -.3, -.9, 2.35, a=-1.1, col="#6a4a33")
    return s


# ================= ตึกร้านจีน =================
def _ridge(s, g, y, z0=0, k=1.0):
    """สันหลังคาจีนปูนเทา ปลายหางตวัดลายกนก"""
    s.bx((0, y + .30 * k, z0), (g * 2 - .3, .50 * k, .26), GR1, "stone")
    s.bx((0, y + .58 * k, z0), (g * 2 - .1, .09, .36), GR2, "stone")
    s.bx((0, y + .09 * k, z0), (g * 2 - .1, .09, .36), GR2, "stone")
    s.fine = True
    n = int(g * 2 / .55)
    for i in range(n):
        x = -g + .35 + (2 * g - .7) * (i + .5) / n
        for e in (1, -1):
            s.lathe("t", [(.001, .03), (.10, .02), (.15, 0)], (x, y + .33 * k, z0 + e * .13), GR3 if i % 2 else GR2, "stone", "body", 8, ax=(0, 0, e), sx=1.3)
    s.fine = False
    for e in (1, -1):
        a = np.array([e * (g - .25), y + .55 * k, z0])
        s.tube("t", [a, a + [e * .30 * k, .10 * k, 0], a + [e * .52 * k, .50 * k, 0], a + [e * .30 * k, .95 * k, 0], a + [e * .02, .92 * k, 0], a + [e * .08, .62 * k, 0]], [.20 * k, .22 * k, .20 * k, .13 * k, .10 * k, .03], GR2, "stone", "body", 7, .8, 3)
        for t in ((.55, .75), (.62, .45), (.40, 1.02)):
            s.tube("t", [a + [e * t[0] * k * .9, t[1] * k, 0], a + [e * (t[0] + .22) * k, (t[1] + .22) * k, 0]], [.07 * k, .004], GR3, "stone", "body", 5)


def h_cshop():
    s = Hb("cshop")
    L, D, Y1, Y2 = 12.0, 8.0, 3.7, 6.75
    s.blocks(-L / 2 - .2, L / 2 + .2, -D / 2 - .2, D / 2 + 1.0, -.4, .45, seed=9)
    s.bx((0, .455, .4), (L, .04, D + .9), "#a4664a", "brick")
    R_, Lf, Bk = s.face(L / 2, 0, HF), s.face(-L / 2, 0, -HF), s.face(0, -D / 2, math.pi)
    lo = lambda q: [(q, 1.0, 1.6, 1.3, 0)]
    for F, q in ((R_, 1), (Lf, 2)):
        s.pwall(F, -D / 2 + .2, D / 2 - .1, .45, Y1, lo(-.6 if q == 1 else .6), .3, .35, 51 + q, None, .34, 1.3)
        s.pwall(F, -D / 2 + .2, D / 2 - 1.6 if q == 1 else D / 2 - .2, Y1, Y2, [(-1.9, .85, 4.6, 1.3, 0), (.6, .85, 4.6, 1.3, 0)] if q == 1 else [(1.9, .85, 4.6, 1.3, 0), (-.6, .85, 4.6, 1.3, 0)], .3, .5, 53 + q, None, .34, .5)
        for u in ((-1.9, .6) if q == 1 else (1.9, -.6)):
            s.swin(F, u, 4.6, .85, 1.3, 0, 0, 1, 2.5, "bar")
        u = -.6 if q == 1 else .6
        s.swin(F, u, 1.6, 1.0, 1.3, 0, 0, 1, 0, "bar", .2, False)
        x0, z0 = F(u, .05)
        s.bx((x0 + F.n[0] * .32, 3.12, z0), (.85, .05, 1.5), DW2, "wood", 0, 0, -.45 * F.n[0])
        for i in range(5):
            s.bx((x0 + F.n[0] * .32, 3.17, z0 - .6 + i * .3), (.85, .05, .07), DW, "wood", 0, 0, -.45 * F.n[0])
        for u in (-D / 2 + .15, -D / 4, 0, D / 4 + .1, D / 2 - .15):   # โครงไม้ในผนัง
            s.B(F, u, (Y1 + Y2) / 2, .05, (.17, Y2 - Y1, .16), DW)
        for y in (Y1 - .05, Y1 + .95, Y2 - .1):
            s.B(F, 0, y, .05, (D, .19, .17), DW)
    s.pwall(Bk, -L / 2, L / 2, .45, Y2, [(-3.5, .9, 4.6, 1.3, 0), (0, .9, 4.6, 1.3, 0), (3.5, .9, 4.6, 1.3, 0), (0, 1.3, .46, 2.3, 0)], .3, .4, 57, None, .4, 1.4)
    for u in (-3.5, 0, 3.5):
        s.swin(Bk, u, 4.6, .9, 1.3, 0, 0, 3, 2.5, "bar")
    s.board(Bk, -.63, 1.6, -.1, 1.26, 2.25, a=0)
    s.B(Bk, 0, Y1, .04, (L, .18, .14), DW)
    # หน้าร้านเปิดโล่ง เสา คาน
    zf = D / 2
    xs = [-L / 2 + .15, -3.0, 0, 3.0, L / 2 - .15]
    for e in (-1, 1):
        s.pwall(s.face(e * (L / 2 - .42), zf, 0), -.42, .42, .45, Y1 - .3, (), .3, .3, 61 + e, None, .3, 1.2)
        s.bx((e * (L / 2 - .42), 2.0, zf - .35), (.80, 3.0, .60), LM, "stone")
    for x in xs[1:-1]:
        s.bx((x, .55, zf - .12), (.46, .22, .46), "#8f8b7e", "stone")
        s.post4(x, zf - .12, .6, Y1, .27, DW)
    s.bx((0, Y1 - .32, zf - .10), (L, .30, .26), DW2)
    s.bx((0, 1.9, -.9), (L - .8, 2.9, .12), "#4a3526")
    s.bx((0, Y1 - .1, .2), (L - .5, .1, D - .6), DW2)
    for x in (-3.0, 3.0):
        s.bx((x, 2.0, 1.2), (.10, 2.9, 4.2), "#6b5340")
    # เคาน์เตอร์ ชั้นวาง สินค้า
    for x, w in ((-3.7, 3.1), (1.0, 2.4)):
        s.bx((x, .98, 2.2), (w, 1.05, .7), DW3)
        s.bx((x, 1.52, 2.2), (w + .16, .09, .86), DW)
        s.fine = True
        for i in range(int(w / .5)):
            s.bx((x - w / 2 + .25 + i * .5, .98, 2.57), (.36, .7, .05), DW2)
        s.fine = False
    for x0, x1 in ((-5.4, -3.2), (-2.8, 2.8), (3.2, 5.4)):
        for y in (1.15, 1.85, 2.55):
            s.bx(((x0 + x1) / 2, y, -.62), (x1 - x0, .06, .44), DW)
            n = int((x1 - x0) / .42)
            for i in range(n):
                x = x0 + (x1 - x0) * (i + .5) / n
                if (i + int(y * 10)) % 3 == 0:
                    s.bx((x, y + .15, -.6), (.32, .24, .3), ("#8d3a2c", "#4d6a78", "#b58a3c", "#7a5a78")[i % 4], "cloth")
                else:
                    s.lathe("t", [(.08, 0), (.13, .12), (.10, .24), (.06, .28), (.001, .27)], (x, y + .03, -.6), (PC, "#7a4a30", PC, "#5f7a6a")[(i + int(y)) % 4], "stone", "body", 9)
    for i in range(4):
        _porc(s, -4.8 + i * .62, 1.57, 2.2, .13)
    for i, c in enumerate(("#9c3a2a", "#c79a3a", "#46627a", "#7f4a64", "#9c3a2a", "#5f7a5a")):   # พับผ้า
        s.bx((4.35, .62 + (i // 2) * .26, 2.2 + (i % 2) * .75), (1.5, .24, .66), c, "cloth", .04 * i)
    s.bx((4.35, .53, 2.6), (1.8, .14, 1.7), DW3)
    # ชั้นบน ระเบียงลูกกรงลายประแจจีน
    s.bx((0, Y1 + .02, zf - .55), (L + .2, .16, 1.7), DW2)
    n = 26
    for i in range(n):
        s.bx((-L / 2 + L * (i + .5) / n, Y1 + .12, zf - .55), (L / n - .02, .06, 1.72), srgb(DW3) * (.88 + .22 * ((i * 5) % 7) / 7))
    zw = zf - 1.35
    s.bx((0, (Y1 + Y2) / 2, zw), (L - .3, Y2 - Y1, .10), DW)
    for i, x in enumerate((-4.5, -1.5, 1.5, 4.5)):
        if i in (1, 2):
            for e in (-1, 1):
                s.bx((x + e * .52, 5.05, zw + .08), (.98, 2.45, .06), DW3)
                s.bx((x + e * .52, 5.55, zw + .12), (.74, 1.2, .03), "#241810")
                s.fine = True
                for q in range(5):
                    s.bx((x + e * .52 - .3 + q * .15, 5.55, zw + .145), (.035, 1.2, .03), DW)
                for q in range(6):
                    s.bx((x + e * .52, 5.05 + q * .2, zw + .145), (.74, .03, .03), DW)
                s.fine = False
                s.bx((x + e * .52, 4.42, zw + .12), (.74, .7, .03), DW2)
        else:
            s.bx((x, 5.2, zw + .08), (2.2, 1.5, .05), "#241810")
            s.fine = True
            for q in range(15):
                s.bx((x - 1.05 + q * .15, 5.2, zw + .12), (.035, 1.5, .035), DW3)
            for y in (4.75, 5.2, 5.65):
                s.bx((x, y, zw + .125), (2.2, .04, .035), DW3)
            s.fine = False
            for e in (-1, 1):
                s.bx((x, 5.2 + e * .8, zw + .12), (2.4, .12, .10), DW2)
                s.bx((x + e * 1.15, 5.2, zw + .12), (.12, 1.7, .10), DW2)
    zr = zf + .22
    for x in xs:
        s.post4(x, zr, Y1 - .1, Y2 + .05, .20, DW)
        for e in (-1, 1):
            if abs(x + e * .6) < L / 2:
                s.beam((x + e * .08, Y2 - .75, zr), (x + e * .62, Y2 - .20, zr), .07, .12, DW3)
        if x:
            s.tube("t", [(x, Y2 - .9, zr + .08), (x, Y2 - .45, zr + .4), (x, Y2 + .05, zr + .75)], [.07, .06, .05], DW3, "wood", "body", 6)
    s.bx((0, Y2 - .12, zr), (L + .2, .24, .20), DW2)
    def fret(a, b, z, ry=0):
        w = b - a
        F = s.face((a + b) / 2, z, 0) if not ry else s.face(z, (a + b) / 2, ry)
        for y, h in ((Y1 + 1.12, .11), (Y1 + .92, .05), (Y1 + .22, .07)):
            s.B(F, 0, y, 0, (w, h, .09), DW2)
        s.fine = True
        m = max(2, int(w / .62))
        for i in range(m + 1):
            s.B(F, -w / 2 + w * i / m, Y1 + .66, 0, (.045, .95, .055), DW3)
        for i in range(m):
            u, q = -w / 2 + w * (i + .5) / m, w / m
            for dx, dy, ww, hh in ((0, .14, q * .62, .04), (0, -.14, q * .62, .04), (-q * .30, 0, .04, .30), (q * .30, 0, .04, .30), (-q * .4, .22, .04, .26), (q * .4, -.22, .04, .26), (-q * .2, .28, q * .4, .04), (q * .2, -.28, q * .4, .04), (0, 0, q * .3, .04)):
                s.B(F, u + dx, Y1 + .57 + dy, 0, (ww, hh, .04), DW3)
        s.fine = False
    for a, b in zip(xs, xs[1:]):
        fret(a + .1, b - .1, zr)
    for e in (-1, 1):
        fret(zf - 1.3, zr - .1, e * (L / 2 - .05), HF * e)
    # หัวเสาค้ำชายคาและหลังคา
    for x in np.linspace(-L / 2, L / 2, 13):
        for z in (zr, -D / 2):
            s.bx((x, Y2 + .18, z), (.22, .16, .5), DW3)
            s.bx((x, Y2 + .33, z + (.18 if z > 0 else -.18)), (.12, .14, .9), DW)
    s.troof(L / 2 + 1.5, D / 2 + 1.55, 3.75, Y2 + .15, G=L / 2 - .75, c=1.55, up=1.0, pitch=.34, row=.50, seed=4)
    _ridge(s, L / 2 - .75, Y2 + 3.95)
    # ป้ายร้าน โคม
    F = s.face(0, zr + .305, 0)
    s.bx((0, Y2 - .55, zr + .22), (2.9, .92, .10), "#3a281c")
    s.bx((0, Y2 - .55, zr + .28), (2.66, .70, .04), "#a58350")
    for i, c in enumerate("福興號"):
        s.glyph(F, c, -.84 + i * .84, Y2 - .55, .03, .86, "#231710", .04, "wood")
    for x, y, z, r in ((-3, Y2 - .75, zr + .45, .26), (3, Y2 - .75, zr + .45, .26), (-1.5, Y1 - .75, zf + .2, .26), (1.5, Y1 - .75, zf + .2, .26), (-L / 2 - 1.1, Y2 + .25, D / 2 + 1.1, .28), (L / 2 + 1.1, Y2 + .25, D / 2 + 1.1, .28)):
        _lan(s, x, y, z, r)
    # บันไดหน้า ของหน้าร้าน
    for i in range(3):
        s.bx((0, .30 - .15 * i, zf + 1.15 + i * .34), (3.4 - .0 * i, .3, .38), srgb("#a29c8e") * (1 - .05 * i), "stone")
    for e in (-1, 1):
        s.beam((e * 1.82, .46, zf + .95), (e * 1.82, .02, zf + 2.1), .24, .2, "#8f8b7e", "stone")
    s.sacks(-4.9, zf + .55, .46, (3, 2, 1), HF, 3)
    s.jar(-2.4, zf + .5, .36, .46, "#6e4a2e")
    s.jar(-3.25, zf + .62, .30, .46, "#8a6a34")
    s.jar(2.5, zf + .55, .34, .46, "#7a3f2a")
    s.basket(3.3, zf + .6, .32, .52, .46, True)
    s.crate2(4.2, .46, zf + .5, .62, .1, .45, "#7d3427")
    for i in range(4):
        _bale(s, 5.05 + .0 * i, .46 + (i // 2) * .42, zf + .35 + (i % 2) * .52, .72, .42, .5, "#c0a878", .05 * i)
    for i in range(3):
        s.jar(L / 2 + .75, 1.9 - i * .85, .34 - .03 * i, 0, "#7a3f2a")
    s.crate2(L / 2 + .75, 0, -1.0, .85, .1)
    s.basket(L / 2 + .7, -2.0, .36, .6, 0, True)
    s.basket(L / 2 + .75, -2.9, .32, .55)
    # ธงร้านแขวนข้าง
    for x, t in ((-L / 2 - .1, "茶"), (L / 2 - .85, "綢")):
        s.tube("t", [(x, 3.35, zf + .1), (x, 3.45, zf + 1.0)], .025, DW2, "wood", "body", 5)
        s.bx((x, 2.75, zf + .62), (.02, 1.15, .52), "#a03425" if x < 0 else "#d8cba8", "cloth")
        for e in (1, -1):
            s.glyph(s.face(x, zf + .62, HF * e), t, 0, 2.75, .02, .42, "#e8d8a8" if x < 0 else "#2a1a12", .01, "cloth")
    return s


def h_chouse():
    """เรือนแถวจีนชั้นเดียว จั่วปูนขาว ประตูแดง"""
    s = Hb("chouse")
    s.plain = True
    L, D, H = 10.6, 6.0, 3.35
    s.blocks(-L / 2 - .15, L / 2 + .15, -D / 2 - .15, D / 2 + .55, -.4, .3, seed=13)
    F, B_ = s.face(0, D / 2, 0), s.face(0, -D / 2, math.pi)
    s.pwall(F, -L / 2, L / 2, .3, H, [(0, 1.7, .31, 2.4, 0), (-3.2, 1.25, 1.35, 1.2, 0), (3.2, 1.25, 1.35, 1.2, 0)], .3, .55, 71, None, .34, 1.2)
    s.pwall(B_, -L / 2, L / 2, .3, H, [(-3.0, .9, 1.5, 1.0, 0), (3.0, .9, 1.5, 1.0, 0)], .3, .45, 72, None, .4, 1.2)
    for u in (-3.2, 3.2):
        s.swin(F, u, 1.35, 1.25, 1.2, 0, 0, 1, 2.5)
    for u in (-3.0, 3.0):
        s.swin(B_, u, 1.5, .9, 1.0, 0, 0, 1, 0, "bar", .2, False)
    def top(u):
        t = 1 - abs(u) / (D / 2 + .2)
        return H + 2.55 * max(0, t) ** 1.18 + .10
    for e in (1, -1):
        G = s.face(e * L / 2, 0, e * HF)
        s.pwall(G, -D / 2, D / 2, .3, H, [(0, .8, 1.7, .9, 0)], .3, .5, 73 + e, None, .36, 1.2)
        s.swin(G, 0, 1.7, .8, .9, 0, 0, 1, 0, "bar", .2, False)
        us = np.linspace(-D / 2 - .2, D / 2 + .2, 25)            # ผนังจั่วต่อขึ้นไปเป็นสันลอนแบบจีน
        for o, q in ((0, 1), (-.34, -1)):
            s.grid("t", [[(G(u, o)[0], H - .02, G(u, o)[1]) for u in us], [(G(u, o)[0], (H + top(u)) / 2 + .2, G(u, o)[1]) for u in us], [(G(u, o)[0], top(u) + .42, G(u, o)[1]) for u in us]], LM, "stone", "body", 0, out=(e * (L / 2 - 9 * q if q > 0 else L / 2 + 9), 3, 0))
        s.kbar([np.array([e * (L / 2 - .17), top(u) + .38 + .10 * (abs(u) / 3) ** 4, G(u, 0)[1]]) for u in us], .52, .20, GR2)
        s.kbar([np.array([e * (L / 2 + .03), top(u) + .20, G(u, 0)[1]]) for u in us], .10, .14, GR1)
        for sg in (1, -1):
            a = np.array([e * (L / 2 - .17), top(us[-1]) + .50, sg * (D / 2 + .2)])
            s.tube("t", [a, a + [0, .06, sg * .35], a + [0, .38, sg * .62]], [.16, .13, .02], GR2, "stone", "body", 6, 1, 3)
        s.fine = True
        s.lathe("t", [(.001, .05), (.22, .04), (.30, 0)], (e * (L / 2 + .02), H + 1.55, 0), GR3, "stone", "body", 14, ax=(e, 0, 0))
        s.fine = False
    s.bx((0, 1.7, -.4), (L - .8, 2.8, D - 1.6), "#1a120d")
    s.troof(L / 2 - .1, D / 2 + .75, 2.65, H - .12, c=1.2, up=0, pitch=.34, row=.52, seed=5, ridge=False)
    s.bx((0, H + 2.72, 0), (L - .5, .42, .26), GR1, "stone")
    s.bx((0, H + 2.96, 0), (L - .4, .10, .36), GR2, "stone")
    # ประตูแดง กลอนคู่
    for e in (-1, 1):
        s.B(F, e * .42, 1.5, -.12, (.82, 2.35, .07), "#8a2a1e")
        s.B(F, e * .97, 1.52, .05, (.20, 2.5, .16), DW2)
        s.B(F, e * 1.32, 1.65, .06, (.34, 1.9, .03), "#b03424", "cloth")
        for i, c in enumerate("生意興隆" if e < 0 else "財源廣進"):
            s.glyph(F, c, e * 1.32, 2.4 - i * .46, .085, .30, "#2a1510", .012, "cloth")
        s.lathe("t", [(.09, 0), (.07, .03), (.001, .06)], (e * .12, 1.5, D / 2 - .07), GO, "metal", "body", 10, ax=(0, 0, 1))
        _lan(s, e * 1.55, 3.0, D / 2 + .55, .25)
    s.B(F, 0, 2.86, .06, (2.3, .30, .18), DW2)
    s.B(F, 0, 2.86, .16, (1.5, .34, .05), "#8a2a1e")
    for i, c in enumerate("福祿壽"):
        s.glyph(F, c, -.45 + i * .45, 2.86, .195, .28, GO, .02)
    for i in range(2):
        s.bx((0, .13 - i * .12, D / 2 + .75 + i * .34), (2.4, .28, .36), srgb("#a29c8e") * (1 - .05 * i), "stone")
    for i, x in enumerate((-4.6, -3.9, -4.3, 2.4, 3.1, 3.8, 4.6)):
        s.jar(x, D / 2 + .85 + .25 * (i % 2), .30 + .05 * (i % 3), 0, ("#7a3f2a", "#6e4a2e", "#8a6a34")[i % 3])
    s.basket(-2.2, D / 2 + .9, .3, .5)
    return s


# ================= โกดังยาว =================
def h_ware():
    s = Hb("whouse")
    L, D, P0, H = 18.0, 7.2, .92, 4.75
    zp = D / 2 + 2.2
    s.blocks(-L / 2 - .2, L / 2 + .2, -D / 2 - .2, zp, -.5, P0 - .06, seed=15, step=.62)
    n = 48
    R = random.Random(4)
    for i in range(n):
        s.bx((-L / 2 + L * (i + .5) / n, P0 - .03, D / 2 + 1.05), (L / n - .016, .07, 2.45), srgb(GW) * R.uniform(.78, 1.12))
    s.bx((0, P0 - .05, 0), (L, .06, D), DW3)
    F, B_ = s.face(0, D / 2, 0), s.face(0, -D / 2, math.pi)
    T = P0 + H
    ds = (-5.3, 0, 5.3)
    dw = (2.5, 2.1, 2.5)
    ho = [(x, w, P0 + .01, 2.85, 0) for x, w in zip(ds, dw)]
    wins = [(x, 1.15, T - 1.32, .82) for x in (-7.8, -4.0, -1.35, 1.35, 4.0, 7.8)]
    s.pwall(F, -L / 2, L / 2, P0, T, ho, .4, .42, 81, None, .34, 1.7)
    s.pwall(B_, -L / 2, L / 2, P0, T, (), .4, .42, 82, None, .4, 1.7)
    def bw(F, u, y, w, h):
        """ช่องลมโค้งลูกกรงเหล็ก (ปูนล้อมกรอบอิฐ)"""
        for a in np.linspace(.25, math.pi - .25, 9):
            s.B(F, u + (w / 2 + .10) * math.cos(a), y + h * .38 + (h * .62 + .08) * math.sin(a), .06, (.24, .15, .10), srgb(BK) * (.85 + .2 * math.sin(a * 9)), "stone", a)
        A = np.linspace(0, math.pi, 11)
        C = [(u + w / 2 * math.cos(a), y + h * .38 + h * .62 * math.sin(a)) for a in A]
        s.grid("t", [[(F(p, .045)[0], q, F(p, .045)[1]) for p, q in C], [(F(p, .045)[0], y, F(p, .045)[1]) for p, _ in C]], "#140e0a", "wood", "body", 0, out=np.array([F(u, -9)[0], y, F(u, -9)[1]]))
        s.fine = True
        for i in range(6):
            x = -w / 2 + w * (i + .7) / 6.4
            hh = h * .38 + h * .62 * math.sqrt(max(0, 1 - (2 * x / w) ** 2))
            s.B(F, u + x, y + hh / 2, .075, (.035, hh, .035), IR, "metal")
        s.fine = False
        s.B(F, u, y - .05, .08, (w + .3, .11, .16), LM2, "stone")
    for u, w, y, h in wins:
        bw(F, u, y, w, h)
    for e in (1, -1):
        G = s.face(e * L / 2, 0, e * HF)
        s.pwall(G, -D / 2, D / 2, P0, T, (), .4, .36, 83 + e, None, .34, 1.9)
        for u in (-1.75, 1.75):
            bw(G, u, T - 1.45, 1.15, .85)
        for u in (-D / 2 + .22, 0, D / 2 - .22):
            s.B(G, u, (P0 + T) / 2, .08, (.55, H, .22), LM, "stone")
        s.B(G, 0, T + .05, .05, (D + .1, .24, .22), DW2)
        for z in (-1.6, 0, 1.6):                                 # จั่วไม้
            s.B(G, z, T + 1.0 + (.5 if not z else 0), .02, (.16, 1.9 + (1.1 if not z else 0), .14), DW2)
        for sg in (-1, 1):
            a, b = G(sg * .2, .03), G(sg * 1.55, .03)
            s.beam((a[0], T + .2, a[1]), (b[0], T + 1.4, b[1]), .12, .12, DW2)
        for i in range(17):
            z = -D / 2 + .2 + (D - .4) * i / 16
            h = 3.0 * (1 - abs(z) / (D / 2 + .5)) ** 1.1
            s.B(G, z, T + h / 2, -.12, ((D - .4) / 16 - .012, h, .06), srgb(DW) * (.85 + .25 * ((i * 5) % 7) / 7))
    for i in range(8):                                          # เสาไม้ครึ่งต้นหน้าโกดัง
        x = -L / 2 + .2 + (L - .4) * i / 7
        if all(abs(x - d) > w / 2 + .1 for d, w in zip(ds, dw)):
            s.B(F, x, (P0 + T) / 2, .06, (.26, H, .2), DW)
        a, b = F(x, .1), F(x, 1.15)
        s.beam((a[0], T - 1.0, a[1]), (b[0], T - .12, b[1]), .14, .16, DW)
    s.B(F, 0, T - 1.72, .07, (L, .20, .18), DW)
    s.B(F, 0, T - .10, .07, (L + .2, .24, .24), GW)
    # ประตูกระดานกาง และของข้างใน
    for i, (x, w) in enumerate(zip(ds, dw)):
        for e in (-1, 1):
            s.B(F, x + e * (w / 2 + .06), P0 + 1.45, .04, (.20, 2.95, .24), DW2)
            if i != 1:
                s.board(F, x + e * (w / 2 + .10), P0 + 1.36, .14, e * w * .48, 2.6, seed=i, a=.42, col=GW)
        s.B(F, x, P0 + 2.92, .04, (w + .4, .2, .24), DW2)
    s.bx((0, P0 + 1.9, -1.3), (L - .7, 3.8, .1), "#3a2b20")
    s.bx((0, T - .9, .5), (L - .7, .08, D - 1.4), "#2a1f18")
    for x in (-2.6, 2.6):
        s.bx((x, P0 + 1.8, 1.2), (.12, 3.6, 4.6), "#4a392c")
    for k, x in enumerate((-5.3, 0, 5.3)):
        for y in (.02, 1.0, 1.95):
            if y > 1 or k == 1:
                s.bx((x, P0 + y + .45, -.6), (4.2, .07, .9), DW)
            for i in range(5):
                q = x - 1.7 + i * .85
                c = (i + k + int(y * 3)) % 4
                if c == 0:
                    s.sack2(q, P0 + y + .5 * (y > 1 or k == 1), -.5, .7, .34, .6, .1 * i)
                elif c == 1:
                    s.basket(q, -.5, .28, .42, P0 + y + .5 * (y > 1 or k == 1), True)
                elif c == 2:
                    s.bx((q, P0 + y + .25 + .5 * (y > 1 or k == 1), -.5), (.6, .46, .6), "#83603f", "wood", .1)
                else:
                    s.bar(q, -.5, .24, .5, P0 + y + .5 * (y > 1 or k == 1))
        s.sacks(x - .5, 1.6, P0, (3, 2), 0, k)
    # หลังคา ผุๆ
    s.troof(L / 2 + .95, D / 2 + 1.35, 3.65, T - .38, c=1.22, up=.22, pitch=.36, row=.55, ridge_col="#8d8373", seed=6)
    # บันไดหน้าสองชุด
    for x in (-2.7, 5.4):
        for i in range(3):
            y = P0 - .06 - (i + 1) * .22
            s.bx((x, y, zp + .16 + i * .36), (3.0, .08, .36), srgb(GW) * (1 - .06 * i))
        for e in (-1.3, 0, 1.3):
            s.beam((x + e, P0 - .16, zp), (x + e, .02, zp + 1.25), .10, .16, GW2)
    s.sacks(-7.6, zp - .8, P0, (4, 3, 2), HF, 5)
    s.bar(-6.6, zp - 1.1, .34, .85, P0)
    s.jar(-3.6, zp - 1.5, .33, P0, "#7a3f2a")
    s.crate2(-2.7, P0, zp - 1.5, .75, .15)
    s.basket(1.5, zp - 1.6, .32, .5, P0)
    s.bar(2.4, zp - 1.4, .36, .92, P0)
    s.crate2(3.3, P0, zp - 1.5, .8, -.1)
    s.crate2(3.3, P0 + .8, zp - 1.5, .6, .2)
    for i in range(3):
        s.basket(7.4 + .62 * (i % 2), zp - 1.4 + .6 * (i // 2), .33, .55, P0, i == 0)
    s.bar(8.5, zp - .9, .34, .82, P0)
    s.jar(8.3, zp + .9, .36, 0, "#7a3f2a")
    s.sacks(-6.3, zp + 1.0, .12, (3, 2, 1), HF, 6)
    s.bx((-6.3, .06, zp + 1.0), (1.7, .12, 1.1), GW2)
    s.crate2(.6, 0, zp + .8, .72, .2)
    s.crate2(1.4, 0, zp + .75, .6, -.1)
    s.coil(-4.6, .02, zp + 1.3, .34)
    return s


# ================= เรือนไทยใต้ถุนสูง =================
def h_thai():
    s = Hb("thouse")
    L, W, F, H = 8.6, 4.8, 2.35, 2.65
    X1, D = 3.6, 2.7                                            # ชานขวา, ระเบียงหน้า
    xs = np.linspace(-L / 2 + .15, L / 2 - .15, 5)
    for x in xs:
        for z in (-W / 2 + .12, W / 2 - .12):
            s.post(x, z, 0, F + H, .15, DW2)
    for x in list(xs[2:]) + [L / 2 + X1 - .1]:
        for z in (W / 2 + D - .1, -W / 2 + .12) if x > L / 2 else (W / 2 + D - .1,):
            s.post(x, z, 0, F + 1.05, .12, DW2)
    for z in (-W / 2, W / 2, W / 2 + D - .1):
        a, b = (-L / 2 - .25, L / 2 + X1) if z <= W / 2 else (xs[2] - .2, L / 2 + X1)
        s.beam((a, F - .30, z), (b, F - .30, z), .12, .18, DW2)
    for x in xs:
        s.beam((x, F - .15, -W / 2 - .25), (x, F - .15, W / 2 + (D if x > -.5 else .25)), .11, .17, DW2)
    R = random.Random(2)
    for i in range(17):                                         # พื้นเรือน
        z = -W / 2 - .1 + (W + .2) * (i + .5) / 17
        s.bx((0, F - .04, z), (L + .35, .06, (W + .2) / 17 - .012), srgb(DW3) * R.uniform(.88, 1.1))
    for i in range(24):                                         # ชานลดระดับ
        x = -.1 + (L / 2 + X1) * (i + .5) / 24
        s.bx((x, F - .16, W / 2 + .1 + D / 2), ((L / 2 + X1) / 24 - .014, .06, D), srgb(GW) * R.uniform(.80, 1.08))
    for i in range(11):
        x = L / 2 + .2 + X1 * (i + .5) / 11
        s.bx((x, F - .16, 0), (X1 / 11 - .014, .06, W + .15), srgb(GW) * R.uniform(.80, 1.08))
    hs = [(1, 0, 2, "win"), (3, 0, 2, "win"), (6, 0, 2, "door"), (8, 0, 2, "win")]
    s.panels((-L / 2, W / 2), (L / 2, W / 2), F, H, 10, col=DW3, holes=hs)
    s.panels((L / 2, W / 2), (L / 2, -W / 2), F, H, 6, col=DW3, holes=[(2, 0, 2, "door")])
    s.panels((L / 2, -W / 2), (-L / 2, -W / 2), F, H, 10, col=DW3, holes=[(2, 0, 2, "win"), (7, 0, 2, "win")])
    s.panels((-L / 2, -W / 2), (-L / 2, W / 2), F, H, 6, col=DW3, holes=[(1, 0, 2, "win"), (4, 0, 2, "win")])
    y = F + H
    s.gable_roof(L + 1.0, W + .5, 3.7, y + .55, c=1.62, col=TL, gable="panel", spire=1.25, board=.27, hook=1.25)
    s.skirt(-L / 2 - .3, L / 2 + .3, -W / 2 - .22, W / 2 + .22, .95, 1.05, y + .62, y - .30, TL)
    # หลังคาพะไลคลุมชานหน้าขวา
    x0, x1 = .6, L / 2 + 1.6
    G = np.array([[(x, y - .30 - .95 * v ** .9 + .05 * abs(2 * (x - x0) / (x1 - x0) - 1) ** 5 * v, W / 2 + 1.0 + (D - .75) * v) for x in np.linspace(x0, x1, 9)] for v in np.linspace(0, 1, 5)])
    s.grid("t", G, TL, "tile", "body", 0, out=(0, 0, 0))
    s.grid("t", G - [0, .08, 0], W4, "wood", "body", 0, out=(0, 9, 0))
    for i in range(8):
        s.beam(G[-1][i] - [0, .04, 0], G[-1][i + 1] - [0, .04, 0], .05, .13, W2)
    for i in range(9):
        for v in (0, 2):
            s.beam(G[v][i] - [0, .14, 0], G[v + 2][i] - [0, .14, 0], .055, .07, W2)
    for x in (x0 + .3, (x0 + x1) / 2, x1 - .3):
        s.post(x, W / 2 + D - .22, F - .1, y - 1.25, .085, DW2, False, 8)
    s.beam((x0, y - 1.28, W / 2 + D - .22), (x1, y - 1.28, W / 2 + D - .22), .09, .13, DW2)
    # ราวลูกกรง
    zf, xe = W / 2 + D - .05, L / 2 + X1 - .1
    def rail(a, b):
        a, b = np.array([a[0], F - .13, a[1]], float), np.array([b[0], F - .13, b[1]], float)
        l = np.linalg.norm(b - a)
        s.beam(a + [0, .95, 0], b + [0, .95, 0], .11, .09, DW)
        s.beam(a + [0, .16, 0], b + [0, .16, 0], .07, .09, DW)
        m = max(1, int(round(l / 1.7)))
        for i in range(m + 1):
            p = a + (b - a) * i / m
            s.bx(p + [0, .55, 0], (.13, 1.15, .13), DW2)
            s.lathe("t", [(.05, 0), (.08, .04), (.06, .10), (.001, .17)], p + [0, 1.12, 0], DW3, "wood", "body", 8)
        s.fine = True
        k = int(l / .19)
        for i in range(1, k):
            s.lathe("t", [(.022, 0), (.034, .2), (.02, .36), (.034, .54), (.022, .74)], a + (b - a) * i / k + [0, .18, 0], DW3, "wood", "body", 6)
        s.fine = False
    sx = 1.05
    rail((sx + .72, zf), (xe, zf))
    rail((xe, zf), (xe, -W / 2 + .1))
    rail((xe, -W / 2 + .1), (L / 2 + .2, -W / 2 + .1))
    rail((-.05, zf), (-.05, W / 2 + .1))
    s.stairs(sx - .22, zf + .02, F - .16, 1.35, 2.2, 9)
    # คันทวยค้ำชายคา
    for x in xs:
        for sg in (1, -1):
            if sg > 0 and x > .3:
                continue
            s.beam((x, y - .95, sg * (W / 2 + .06)), (x, y - .28, sg * (W / 2 + .85)), .08, .14, DW2)
    for sg in (1, -1):
        for z in (-W / 2 + .1, 0, W / 2 - .1):
            s.beam((sg * (L / 2 + .06), y - .95, z), (sg * (L / 2 + .8), y - .28, z), .08, .14, DW2)
    # ใต้ถุน
    for i in range(18):
        s.bx((-L / 2 + .3 + (L - .6) * (i + .5) / 18, .06, .1), ((L - .6) / 18 - .02, .08, W + 1.2), srgb(GW2) * R.uniform(.8, 1.1))
    for x, z, r, h, l in ((-3.5, .9, .42, .75, 0), (-3.4, -.1, .42, .75, 1), (-3.5, .9, .36, .6, 0), (-2.5, .3, .36, .62, 1)):
        s.basket(x, z, r, h, .1 + (.75 if r == .36 and x < -3 else 0), l)
    s.jar(-1.5, .9, .42, .1, "#7a3f2a")
    s.jar(-.6, .7, .36, .1, "#6e4a2e")
    s.jar(3.0, W / 2 + D + 1.1, .36, 0, "#7a3f2a")
    for i in range(12):                                         # กองฟืน
        s.tube("t", [(1.7, .2 + .17 * (i // 4), -1.5 + .2 * (i % 4) + .08 * (i // 4)), (2.7, .2 + .17 * (i // 4), -1.5 + .2 * (i % 4) + .08 * (i // 4))], .085, LG[i % 4], "bark", "body", 7)
    s.bx((3.0, .55, .6), (2.0, .07, .5), DW3)
    for x in (2.15, 3.85):
        s.bx((x, .3, .6), (.08, .5, .42), DW2)
    s.coil(.6, .1, 1.6, .34)
    s.jar(5.2, -1.6, .30, F - .13, "#7a3f2a")
    s.basket(6.6, 1.4, .28, .4, F - .13)
    s.lantern(L / 2 + .2, F + 1.4, W / 2 + D - .6)
    s.lantern(1.0, F + 1.4, W / 2 + D - .6)
    return s


# ================= กำแพงเมืองอิฐ =================
def _wall6(name, seed, W=6.0, H=6.4, moss=1):
    s = Hb(name)
    s.old = .20
    F, K = s.face(0, 1.05, 0), s.face(0, -1.05, math.pi)
    for f, q in ((F, 0), (K, 1)):
        s.pwall(f, -W / 2, W / 2, -.5, H, (), .3, -4, seed + q, None, .5, 1)
        s.B(f, 0, .25, .12, (W, 1.5, .28), srgb(BK) * .82, "brick")
        s.B(f, 0, H - .25, .08, (W, .18, .2), srgb(BK) * .9, "brick")
        s.B(f, 0, H - .05, .14, (W, .16, .3), srgb(BK) * 1.02, "brick")
    s.bx((0, H + .02, 0), (W, .10, 2.5), srgb(BK) * .75, "brick")
    n = 4
    for i in range(n):                                          # ใบเสมาอิฐสี่เหลี่ยม
        x = -W / 2 + W * (i + .5) / n
        s.bx((x, H + .55, .96), (.98, 1.05, .52), srgb(BK) * (.9 + .06 * ((i * 3 + seed) % 3)), "brick")
        s.bx((x, H + 1.12, .96), (1.10, .12, .62), srgb(BK) * .8, "brick")
        s.bx((x + W / n / 2, H + .26, .96), (W / n - .9, .45, .46), srgb(BK) * .86, "brick")
    s.bx((0, H + .28, -.95), (W, .5, .42), srgb(BK) * .85, "brick")
    return s


def h_wall():
    return _wall6("hwall", 91)


def h_tower():
    s = Hb("htower")
    s.old = .20
    H, A = 8.2, 3.4
    for k in range(4):
        F = s.face(A * (0, 1, 0, -1)[k], A * (1, 0, -1, 0)[k], (0, HF, math.pi, -HF)[k])
        s.pwall(F, -A, A, -.5, H, [(0, .55, 4.6, 1.2, 1)], .4, -4, 95 + k, None, .5, 1)
        s.B(F, 0, 5.2, -.3, (.7, 1.3, .1), "#120c08")
        s.B(F, 0, .3, .12, (2 * A + .5, 1.7, .3), srgb(BK) * .82, "brick")
        s.B(F, 0, H - .5, .10, (2 * A + .4, .2, .24), srgb(BK) * .9, "brick")
        s.B(F, 0, H - .1, .2, (2 * A + .7, .24, .5), srgb(BK) * 1.02, "brick")
        for i in range(5):
            u = -A + .35 + (2 * A - .7) * i / 4
            s.B(F, u, H + .62, .10, (.92, 1.2, .5), srgb(BK) * (.88 + .07 * (i % 3)), "brick")
            s.B(F, u, H + 1.27, .10, (1.04, .12, .6), srgb(BK) * .8, "brick")
            if i < 4:
                s.B(F, u + (2 * A - .7) / 8, H + .3, .08, (.8, .5, .44), srgb(BK) * .86, "brick")
    s.bx((0, H - .05, 0), (2 * A, .1, 2 * A), srgb(BK) * .7, "brick")
    return s


def h_gate():
    """ประตูเมืองอิฐ กว้าง 11 ช่องผ่าน 4.4"""
    s = Hb("hgate")
    s.old = .18
    H, W, D = 8.0, 11.0, 2.3
    for F, q in ((s.face(0, D, 0), 0), (s.face(0, -D, math.pi), 1)):
        s.pwall(F, -W / 2, W / 2, -.5, H, [(0, 4.6, -.49, 5.4, 1)], D, -4, 101 + q, None, .5, 1)
        for e in (-1, 1):
            s.B(F, e * 4.1, 3.7, .16, (1.7, 8.4, .36), srgb(BK) * .95, "brick")
            s.B(F, e * 4.1, .4, .26, (2.1, 1.8, .5), srgb(BK) * .82, "brick")
        s.B(F, 0, H - .7, .10, (W, .2, .3), srgb(BK) * .9, "brick")
        s.B(F, 0, H - .1, .24, (W + .5, .26, .6), srgb(BK) * 1.02, "brick")
        for i in range(8):
            u = -W / 2 + .3 + (W - .6) * i / 7
            s.B(F, u, H + .62, .10, (.96, 1.25, .55), srgb(BK) * (.88 + .07 * (i % 3)), "brick")
            s.B(F, u, H + 1.3, .10, (1.08, .12, .66), srgb(BK) * .8, "brick")
        s.B(F, 0, 6.4, .10, (2.6, .75, .10), LM2, "stone")
    for e in (-1, 1):
        G = s.face(e * W / 2, 0, e * HF)
        s.pwall(G, -D, D, -.5, H, (), .3, -4, 105 + e, None, .5, 1)
        s.board(s.face(0, .3, 0), e * 2.28, 2.1, 0, -e * 2.1, 4.2, a=-1.42, col=DW, d=.1)
    s.bx((0, H + .02, 0), (W, .1, D * 2), srgb(BK) * .75, "brick")
    return s


HARBOR += [h_voc, h_yard, h_ygate, h_cshop, h_chouse, h_ware, h_thai, h_wall, h_tower, h_gate]


# ================= เรือกำปั่นสามเสา =================
RG = "#4a4234"                                                  # เชือกเสา


def _line(s, a, b, r=.018, sag=0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    s.tube("t", [a, (a + b) / 2 - [0, sag, 0], b] if sag else [a, b], r, RG, "straw", "body", 4)


def _win(s, c, w, h, d, ry=0, col="#d3a648"):
    c = np.asarray(c, float)
    q, n = math.cos(ry), math.sin(ry)
    L = lambda x, y, z: c + [x * q + z * n, y, -x * n + z * q]
    s.bx(L(0, 0, 0), (w, h, .05), "#22303a", "eye", ry)
    for e in (-1, 1):
        s.bx(L(e * w / 2, 0, .02), (.07, h + .07, .09), col, "gold", ry)
        s.bx(L(0, e * h / 2, .02), (w + .07, .07, .09), col, "gold", ry)
    s.fine = True
    for i in range(1, 4):
        s.bx(L(-w / 2 + w * i / 4, 0, .03), (.025, h, .03), "#8e7a4c", "wood", ry)
    for i in range(1, 5):
        s.bx(L(0, -h / 2 + h * i / 5, .03), (w, .022, .03), "#8e7a4c", "wood", ry)
    s.fine = False


def _scroll(s, c, r, u, v, col="#d0a044", d=1, w=.05):
    """ลายก้นหอยทอง บนระนาบ u, v"""
    c, u, v = (np.asarray(k, float) for k in (c, u, v))
    s.tube("t", [c + (u * math.cos(t * d) + v * math.sin(t)) * r * (1 - t / 8.2) for t in np.linspace(0, 7.4, 15)], [w * (1 - .6 * i / 14) for i in range(15)], col, "gold", "body", 5)


def _wid(P, u, y):
    """ครึ่งกว้างของลำเรือที่ระดับ y"""
    V = np.linspace(0, 1, 41)
    Q = np.array([P(u, v) for v in V])
    return float(np.interp(y, Q[:, 1], np.abs(Q[:, 0])))


def h_vship():
    s = Hb("vship")
    s.old = .05
    L, DK = 27.0, 2.4
    BR1, BR2, BKH, BLU, YL = "#6b472c", "#55371f", "#1d1a18", "#2f506c", "#c99a3e"
    k0 = len(s.parts)
    P = s.hull(L, 7.6, 4.4, 1.7, 1.5, BR1, n=45, m=33, th=.12, p=3.0, y0=-1.8, stern=.52)
    for p in s.parts[k0:k0 + 2]:                                # ท้องเรือดำ เหนือน้ำสีไม้ เห็นแนวกระดาน
        V = np.asarray(p["V"])
        y = V[:, 1] - .9 * (np.abs(V[:, 2]) / (L / 2)) ** 2.3
        t = np.clip((y - .42) / .10, 0, 1)[:, None]
        pl = 1 + .14 * np.sin(np.floor(y / .24) * 2.4)[:, None]
        p["C"] = srgb(BKH) * (1 - t) + p["C"] * t * pl
    U = np.linspace(-.985, .995, 47)
    G_ = lambda u, sg: P(u, sg)                                 # แนวกราบบน
    def yt(u):
        """ขอบบนของกราบ"""
        g = P(u, 1)[1]
        k = lambda a, b: np.clip((u - a) / (b - a), 0, 1)
        return g + .80 + 1.55 * (1 - k(-.36, -.30)) + 1.55 * (1 - k(-.70, -.64)) + .95 * k(.52, .57)
    def Q(u, sg, y):
        """จุดบนกราบส่วนบน สอบเข้าเล็กน้อย"""
        p = P(u, sg)
        return np.array([p[0] - sg * .085 * max(0, y - p[1]), y, p[2]])
    gap = (.14, .27)                                            # ช่องสะพานลงด้านขวา (+x)
    for sg in (1, -1):
        Us = sorted(set(list(np.linspace(-.985, .985, 60)) + [-.36, -.30, -.70, -.64, .52, .57] + list(gap)))
        runs = [Us] if sg < 0 else [[u for u in Us if u <= gap[0]], [u for u in Us if u >= gap[1]]]
        for W in runs:
            row = lambda f, o=0: [Q(u, sg, P(u, sg)[1] + (yt(u) - P(u, sg)[1]) * f) + [sg * o, 0, 0] for u in W]
            for f0, f1 in ((0, .5), (.5, 1)):
                a, b = np.array(row(f0)), np.array(row(f1))
                cc = np.array([srgb(BLU) if (u < -.10 and f1 > .4) or (u > .5 and f1 > .6) else srgb(BR1) * .92 for u in W])
                s.grid("t", [a, a * .5 + b * .5, b], BR1, "wood", "body", .10, out=(0, 2, 0))
                C = np.tile(cc, (3, 1))
                s.parts[-1]["C"] = np.r_[C, C * .75]
            s.tube("t", row(1), .085, YL if sg else BR2, "wood", "body", 6)
            s.tube("t", row(.5, .05), .05, YL, "gold", "body", 5)
            s.tube("t", row(.0, .05), .10, BKH, "wood", "body", 6)
        for v, c, r in ((.80, BKH, .10), (.68, BR2, .06), (.55, BKH, .11)):
            s.tube("t", [P(u, sg * v) + [sg * .05, 0, 0] for u in U], r, c, "wood", "body", 6)
        for u, v, big in [(-.74 + i * .185, .74, 1) for i in range(9)] + [(-.82 + i * .15, 0, 0) for i in range(3)]:
            if v:
                q = P(u, sg * v)
            else:
                y = P(u, sg)[1] + .35
                q = Q(u, sg, y)
            t = P(u + .01, sg * (v or 1)) - P(u - .01, sg * (v or 1))
            ry = math.atan2(-t[2], t[0]) if sg < 0 else math.atan2(t[2], -t[0])
            n = np.array([math.sin(ry), 0, math.cos(ry)])
            w = .56 if big else .42
            s.bx(q + n * .05, (w, w * .92, .10), "#120d0a", "wood", ry)
            s.bx(q + n * .30 + [0, w * .62, 0], (w * 1.04, .06, w * .9), "#8a2119", "wood", ry, -.45)
            s.lathe("t", [(.10, -.3), (.105, .34), (.125, .37), (.125, .45), (.055, .45), (.05, .1)], q + n * .16 - [0, .03, 0], "#3a3734", "metal", "body", 11, n)
        for i in range(12):                                     # ลายทองบนแถบฟ้าท้ายเรือ
            u = -.95 + i * .055
            y0, y1 = P(u, sg)[1], yt(u)
            p = Q(u, sg, y0 + (y1 - y0) * .76)
            s.fine = True
            _scroll(s, p + [sg * .07, 0, 0], .20, (0, 0, 1), (0, 1, 0), YL, 1 if i % 2 else -1, .032)
            s.fine = False
        for i in range(7):                                      # บันไดข้างลำ
            q = P(-.03, sg * (.62 + .06 * i))
            s.bx(q + [sg * .09, 0, 0], (.16, .07, .62), BR2)
    # ดาดฟ้าสามระดับ
    def deck(u0, u1, y, col=GW, w0=.16):
        n = int((u1 - u0) * L / 2 / .30)
        for i in range(n):
            u = u0 + (u1 - u0) * (i + .5) / n
            g = P(u, 1)
            w = (g[0] - .085 * max(0, y - g[1]) if y > g[1] else _wid(P, u, y - .1) - .10) - w0
            s.bx((0, y - .04, u * L / 2), (w * 2, .08, (u1 - u0) * L / 2 / n - .022), srgb(col) * (.94 + .12 * math.sin(i * 4.3)))
    deck(-.36, .56, DK + .04)
    deck(-.67, -.33, 4.35)
    deck(-.985, -.67, 6.0)
    deck(.54, .965, 3.45)
    def bulk(u, y0, y1, doors=True, face=1):
        w = P(u, 1)[0] - .2
        z = u * L / 2
        s.bx((0, (y0 + y1) / 2, z), (w * 2, y1 - y0, .12), BR1)
        s.bx((0, y1 - .06, z + face * .06), (w * 2, .16, .12), "#8a2119")
        n = 6
        for i in range(n + 1):
            s.bx((-w + 2 * w * i / n, (y0 + y1) / 2, z + face * .08), (.13, y1 - y0, .08), BR2)
        if doors:
            for e in (-1, 1):
                s.bx((e * w * .5, y0 + .85, z + face * .09), (.8, 1.55, .06), "#3a2417")
                s.bx((e * w * .5, y0 + .85, z + face * .12), (.64, 1.4, .04), "#70452a")
        G = [(-w, z), (w, z)]                                   # ราวหน้าดาดฟ้า
        s.beam((-w, y1 + .78, z), (w, y1 + .78, z), .11, .11, YL, "wood")
        for i in range(int(w * 2 / .34) + 1):
            s.lathe("t", [(.03, 0), (.055, .22), (.03, .42), (.05, .6), (.03, .78)], (-w + .05 + i * .34, y1, z), "#8a2119", "wood", "body", 7)
    bulk(-.345, DK, 4.35)
    bulk(-.67, 4.35, 6.0)
    bulk(.545, DK, 3.45, True, -1)
    for e in (-1, 1):                                           # บันไดขึ้นดาดฟ้าท้าย
        for i in range(7):
            s.bx((e * 2.35, DK + .24 + i * .25, -.345 * L / 2 + 1.75 - i * .21), (.8, .05, .24), GW)
        for q in (-.42, .42):
            s.beam((e * 2.35 + q, DK + .05, -.345 * L / 2 + 1.95), (e * 2.35 + q, 4.4, -.345 * L / 2 + .06), .06, .22, BR2)
    # ท้ายเรือ: ระเบียงหน้าต่างฟ้าทอง
    zs = -L / 2
    g = P(-1, 1)
    w0 = g[0]
    yb = g[1]
    rake = lambda y: zs - .10 - .16 * (y - yb)
    hw = lambda y: w0 - .085 * max(0, y - yb)
    ys = [yb - .1, 3.9, 5.15, 6.5, 7.5]
    for a, b, c in ((ys[0], ys[1], BR1), (ys[1], ys[2], BLU), (ys[2], ys[3], BLU), (ys[3], ys[4], BLU)):
        k = .62 if b == ys[4] else 1
        s.grid("t", [[(x * hw(y) * (k if y == ys[4] else 1), y, rake(y)) for x in np.linspace(-1, 1, 9)] for y in (a, b)], c, "wood", "body", .22, out=(0, a, 9))
    for y in ys[:4]:
        s.tube("t", [(x * (hw(y) + .10), y, rake(y) - .08) for x in (-1, 0, 1)], .10, YL, "gold", "body", 7)
    for y, m in ((4.52, 5), (5.82, 4)):
        for i in range(m):
            x = (i - (m - 1) / 2) * (2 * hw(y) - .3) / m
            _win(s, (x, y, rake(y) - .06), .62, .86, .1, math.pi)
        for i in range(m + 1):
            x = (i - m / 2) * (2 * hw(y) - .3) / m
            s.lathe("t", [(.07, -.55), (.10, -.4), (.06, -.1), (.10, .2), (.07, .52)], (x, y, rake(y) - .14), YL, "gold", "body", 8)
    top_ = [(x * hw(7.5) * .66, 7.45 + .75 * (1 - x * x), rake(7.5)) for x in np.linspace(-1, 1, 13)]
    s.grid("t", [[(p[0], 7.4, p[2]) for p in top_], top_], BLU, "wood", "body", .2, out=(0, 7, 9))
    s.tube("t", top_, .13, YL, "gold", "body", 8)
    for e in (-1, 1):
        s.tube("t", [(e * hw(6.5), 6.5, rake(6.5)), (e * hw(6.8) * .92, 7.0, rake(7)), (e * hw(7.5) * .66, 7.45, rake(7.5))], .13, YL, "gold", "body", 8, sub=2)
        _scroll(s, (e * 1.25, 6.95, rake(7) - .14), .36, (e, 0, 0), (0, 1, 0), YL, 1, .06)
        _scroll(s, (e * .62, 7.35, rake(7.3) - .14), .28, (e, 0, 0), (0, 1, 0), YL, -1, .05)
        _scroll(s, (e * hw(3.4) * .55, 3.35, rake(3.4) - .16), .42, (e, 0, 0), (0, 1, 0), YL, 1, .07)
    s.lathe("t", [(.001, .16), (.26, .14), (.40, .05), (.42, 0)], (0, 7.25, rake(7.3) - .05), "#9a2a1c", "wood", "body", 16, ax=(0, 0, -1), sx=.85)
    s.lathe("t", [(.44, .08), (.50, .04), (.44, 0)], (0, 7.25, rake(7.3) - .05), YL, "gold", "body", 18, ax=(0, 0, -1), sx=.87)
    s.lathe("t", [(.001, .24), (.10, .2), (.15, .1)], (0, 7.28, rake(7.3) - .05), YL, "gold", "body", 10, ax=(0, 0, -1))
    for e in (-1, 1):                                           # ระเบียงมุมท้าย
        z = zs + 1.35
        x = hw(4.6)
        s.lathe("t", [(.05, -1.5), (.5, -.95), (.95, -.55), (1.02, -.42), (.95, -.35), (.95, .55), (1.05, .62), (.92, .72), (.55, 1.05), (.18, 1.3), (.10, 1.5), (.001, 1.75)], (e * (x - .35), 4.6, z), BLU, "wood", "body", 8)
        for y, r in ((-.42, 1.04), (.60, 1.06), (-.95, .53), (1.05, .57)):
            s.lathe("t", [(r - .03, -.06), (r + .04, 0), (r - .03, .06)], (e * (x - .35), 4.6 + y, z), YL, "gold", "body", 8)
        s.lathe("t", [(.13, 0), (.17, .1), (.10, .24), (.001, .42)], (e * (x - .35), 6.2, z), YL, "gold", "body", 9)
        for k in (-1, 0, 1):
            a = math.pi / 2 * e + k * .785 * 1.0
            _win(s, (e * (x - .35) + math.sin(a) * .90, 4.70, z + math.cos(a) * .90), .52, .78, .1, a)
    for x, h in ((-1.5, .0), (0, .42), (1.5, 0)):               # โคมท้าย
        o = np.array([x, 8.05 + h if x == 0 else 7.55, rake(8) + (-.1 if x == 0 else .05)])
        s.tube("t", [o - [0, .5, -.1], o], .05, IR, "metal", "body", 6)
        s.lathe("t", [(.08, 0), (.26, .10), (.30, .5), (.34, .56), (.20, .72), (.07, .86), (.09, .94), (.001, 1.08)], o, YL, "gold", "body", 8)
        s.lathe("t", [(.27, .12), (.305, .48)], o + [0, .005, 0], "#ffd98a", "eye", "body", 8)
    # หางเสือ
    s.bx((0, .6, zs - .48), (.18, 4.2, .85), BKH)
    for y in (-.6, .6, 1.8):
        s.bx((0, y, zs - .42), (.24, .10, .9), IR, "metal")
    V_ = np.linspace(.02, 1, 14)                                # ปิดทวนหัว
    s.grid("t", [[P(1, -v) + [0, 0, .02], P(1, 0) * [0, 0, 1] + [0, P(1, v)[1], .16], P(1, v) + [0, 0, .02]] for v in V_], BKH, "wood", "body", 0, out=(0, 1, 0))
    s.tube("t", [P(1, 0) + [0, 0, .12], (0, P(1, 1)[1] + .9, L / 2 + .12)], .20, BKH, "wood", "body", 8)
    # หัวเรือ จะงอย สิงห์ทอง
    b = P(1, 0)
    top = P(1, 1)
    for e in (-1, 1):
        for y, q in ((2.7, .30), (3.35, .55)):
            s.tube("t", [P(.90, e) + [0, y - P(.90, 1)[1], 0], (e * q * .9, y + .02, L / 2 + .6), (e * .12, y + .35 + .2 * q, L / 2 + 2.6)], [.10, .09, .07], YL, "gold", "body", 7, sub=4)
        for i in range(5):
            t = i / 4
            s.beam((e * (.62 - .46 * t), 2.75 + .28 * t, L / 2 + .25 + 2.0 * t), (e * (.78 - .58 * t), 3.42 + .34 * t, L / 2 + .25 + 2.0 * t), .07, .07, BR2)
        _scroll(s, (e * .30, 2.55, L / 2 + 1.5), .34, (0, 0, 1), (0, 1, 0), YL, 1, .06)
    s.tube("t", [(0, .2, L / 2 - .35), (0, 1.7, L / 2 + .55), (0, 2.75, L / 2 + 2.35)], [.26, .24, .16], BKH, "wood", "body", 8, .55, 4)
    s.bx((0, 2.72, L / 2 + .9), (.9, .06, 2.0), GW2, "wood", 0, -.13)
    o = np.array([0, 2.95, L / 2 + 2.75])
    s.tube("t", [o + [0, -.55, -.35], o + [0, -.10, .10], o + [0, .42, .22]], [.20, .30, .26], YL, "gold", "body", 10, 1, 4)     # ตัวสิงห์
    s.lathe("t", [(.001, -.30), (.28, -.18), (.40, .02), (.34, .20), (.18, .30)], o + [0, .62, .12], "#b98630", "gold", "body", 14, ax=(0, .25, 1))
    s.lathe("t", [(.24, 0), (.25, .16), (.17, .30), (.13, .42), (.001, .46)], o + [0, .66, .30], YL, "gold", "body", 12, ax=(0, .1, 1))
    for i in range(11):
        a = i * .571
        s.tube("t", [o + [.28 * math.cos(a), .62 + .28 * math.sin(a), .14], o + [.46 * math.cos(a), .62 + .46 * math.sin(a), .02]], [.09, .01], "#b98630", "gold", "body", 5)
    for e in (-1, 1):
        s.tube("t", [o + [e * .2, .15, .2], o + [e * .28, .10, .55], o + [e * .22, .34, .75]], [.11, .09, .08], YL, "gold", "body", 7, sub=3)
        s.lathe("t", [(.05, 0), (.045, .03), (.001, .04)], o + [e * .10, .78, .60], "#1a120d", "eye", "body", 7, ax=(e * .3, .2, 1))
    s.tube("t", [o + [0, -.5, -.3], o + [.25, -.7, -.6], o + [.15, -.35, -.95], o + [0, -.05, -.8]], [.07, .06, .05, .09], YL, "gold", "body", 6, sub=3)
    # เสา ใบม้วน เชือก
    MW = "#6f5136"
    masts = [(7.6, 2.0, 19.0, 1.0, 5), (-.4, 1.6, 23.0, 1.15, 6), (-8.0, 5.8, 17.5, .78, 4)]
    tips = []
    for mi, (z, y0, h, k, ns) in enumerate(masts):
        t1 = y0 + (h - y0) * .46
        s.tube("t", [(0, y0 - .4, z), (0, (y0 + t1) / 2, z), (0, t1 + 1.0, z)], [.30 * k, .28 * k, .22 * k], MW, "wood", "body", 12)
        for q in np.arange(y0 + 1.4, t1 - .3, 1.25):            # ปลอกเชือกรัดเสา
            s.lathe("t", [(.27 * k, -.10), (.33 * k, -.08), (.33 * k, .08), (.27 * k, .10)], (0, q, z), BKH if mi < 2 else RP, "straw", "body", 12)
        t2 = t1 + (h - t1) * .60
        s.tube("t", [(0, t1 - .3, z + .28 * k), (0, t2 + .5, z + .28 * k)], [.19 * k, .13 * k], MW, "wood", "body", 9)
        s.tube("t", [(0, t2 - .1, z + .45 * k), (0, h, z + .45 * k)], [.11 * k, .05 * k], MW, "wood", "body", 7)
        s.lathe("t", [(.25, -.42), (.62 * k, -.28), (1.15 * k, 0), (1.22 * k, .05), (1.22 * k, .30), (1.12 * k, .30), (1.08 * k, .08), (.2, .08)], (0, t1, z + .1), BR2, "wood", "body", 14)
        s.lathe("t", [(1.20 * k, .26), (1.27 * k, .32), (1.20 * k, .38)], (0, t1, z + .1), YL, "wood", "body", 14)
        s.lathe("t", [(.14, -.2), (.5 * k, 0), (.52 * k, .12), (.1, .12)], (0, t2, z + .3 * k), BR2, "wood", "body", 10)
        s.lathe("t", [(.05, 0), (.12, .05), (.12, .12), (.001, .18)], (0, h, z + .45 * k), YL, "gold", "body", 8)
        tips.append((h, z + .45 * k, t1, t2))
        yards = [(t1 - 1.0, 4.3 * k, .16), (t2 - .8, 3.1 * k, .12), (t2 + (h - t2) * .62, 2.0 * k, .09)]
        if mi == 2:                                             # เสาหลังใช้ใบสามเหลี่ยม
            a, b = np.array([.25, t1 - 4.0, z + 4.2]), np.array([.25, t1 + 3.8, z - 3.6])
            s.tube("t", [a, (a + b) / 2, b], [.07, .13, .05], MW, "wood", "body", 8)
            T = np.linspace(.06, .92, 26)
            s.tube("t", [a + (b - a) * t + [.06, -.20 - .10 * abs(math.sin(t * 22)), 0] for t in T], [.10 + .10 * abs(math.sin(t * 22)) for t in T], "#d2c6ab", "cloth", "body", 8)
            yards = [(t2 - .6, 2.6 * k, .11)]
        for yy, w, r in yards:
            zz = z + .48 * k
            s.tube("t", [(-w, yy, zz), (-w * .5, yy, zz), (0, yy, zz), (w * .5, yy, zz), (w, yy, zz)], [r * .45, r * .85, r, r * .85, r * .45], MW, "wood", "body", 8)
            T = np.linspace(-.90, .90, 41)
            sw = lambda t: abs(math.sin(t * 10.5))
            s.tube("t", [(t * w, yy - r - .06 - (.16 + .34 * sw(t) ** .7) * r * 4 * (1 - .3 * abs(t)), zz + .10) for t in T], [r * (.7 + 1.35 * sw(t) ** .8) for t in T], "#d2c6ab", "cloth", "body", 9, .8)
            for t in np.linspace(-.84, .84, 9):
                s.tube("t", [(t * w + .02 * math.cos(q), yy + .02 - r * 1.2 + r * 2.0 * math.sin(q), zz + .05 + r * 1.9 * math.cos(q)) for q in np.linspace(0, 6.283, 9)], .02, RP, "straw", "body", 4)
            for e in (-1, 1):
                _line(s, (e * w * .96, yy, zz), (0, yy + w * .42, z + .3 * k), .014)
        # เชือกข้างเสากับบันไดเชือก
        for e in (-1, 1):
            ft = []
            for i in range(ns):
                zz = z + .3 - i * .52
                u = zz / (L / 2)
                y = yt(u) if mi == 2 else P(u, 1)[1] + .55
                p = Q(u, e, y) + [e * .26, 0, 0]
                ft.append(p)
                _line(s, p, (e * .55 * k, t1 - .1, z + .15 - i * .05), .022)
                s.lathe("t", [(.001, -.05), (.10, -.03), (.10, .03), (.001, .05)], p + [0, .12, 0], BR2, "wood", "body", 8, ax=(e, 0, 0))
            s.beam(ft[0] + [0, -.05, .2], ft[-1] + [0, -.05, -.2], .34, .08, BR2)
            s.fine = True
            hd = [np.array([e * .55 * k, t1 - .1, z + .15 - i * .05]) for i in (0, ns - 1)]
            m = int((t1 - ft[0][1]) / .42)
            for i in range(1, m):
                f = i / m
                _line(s, ft[0] + (hd[0] - ft[0]) * f, ft[-1] + (hd[1] - ft[-1]) * f, .012)
            for i in range(3):
                _line(s, (e * 1.12 * k, t1 + .3, z + .3 - i * .3), (e * .2, t2 - .2, z + .3 * k), .014)
            for i in range(1, 9):
                f = i / 9
                a = np.array([e * 1.12 * k, t1 + .3, z + .3]) * (1 - f) + np.array([e * .2, t2 - .2, z + .3 * k]) * f
                b_ = np.array([e * 1.12 * k, t1 + .3, z - .3]) * (1 - f) + np.array([e * .2, t2 - .2, z + .3 * k]) * f
                _line(s, a, b_, .009)
            s.fine = False
    bs, bt = np.array([0, 3.3, L / 2 - 1.2]), np.array([0, 6.8, L / 2 + 7.0])      # เสาชี้หัวเรือ
    s.tube("t", [bs, (bs + bt) / 2, bt], [.26, .21, .11], MW, "wood", "body", 10)
    p = bs + (bt - bs) * .74
    s.tube("t", [p + [-2.5, -.3, .1], p + [0, -.3, .1], p + [2.5, -.3, .1]], [.05, .10, .05], MW, "wood", "body", 7)
    T = np.linspace(-.9, .9, 31)
    s.tube("t", [p + [t * 2.5, -.50 - .14 * abs(math.sin(t * 9)), .16] for t in T], [.07 + .11 * abs(math.sin(t * 9)) for t in T], "#d2c6ab", "cloth", "body", 8)
    q = bt - (bt - bs) * .04
    s.lathe("t", [(.12, -.12), (.38, 0), (.40, .1), (.1, .1)], q + [0, .15, 0], BR2, "wood", "body", 10)
    s.tube("t", [q, q + [0, 2.6, 0]], [.08, .04], MW, "wood", "body", 7)
    (h1, z1, a1, b1), (h2, z2, a2, b2), (h3, z3, a3, b3) = tips
    for a, b in (((0, a1, z1), bs + (bt - bs) * .55), ((0, b1, z1), bs + (bt - bs) * .92), ((0, h1 - .5, z1), q + [0, 1.6, 0]), ((0, a2, z2), (0, 3.6, 8.8)), ((0, b2, z2), (0, a1 + .4, z1)), ((0, h2 - .6, z2), (0, b1 + .4, z1)), ((0, a3, z3), (0, 2.3, -1.4)), ((0, b3, z3), (0, a2 + .4, z2)), ((0, h3 - .5, z3), (0, b2, z2)), ((0, h2 - 1, z2), (.9, 6.6, -9.5)), ((0, h2 - 1, z2), (-.9, 6.6, -9.5)), ((0, h1 - 1, z1), (0, a2 + .5, z2))):
        _line(s, a, b, .026, .12)
    # ของบนดาดฟ้า
    s.bx((0, DK + .14, 4.6), (2.0, .20, 1.7), BR2)
    s.fine = True
    for i in range(8):
        s.bx((-.84 + i * .24, DK + .27, 4.6), (.07, .06, 1.5), GW)
        s.bx((0, DK + .28, 3.94 + i * .19), (1.8, .06, .06), GW)
    s.fine = False
    for e in (-1, 1):                                           # ปืนใหญ่บนดาดฟ้า
        for z in (-3.0, 5.6):
            if e > 0 and z > 3:
                continue
            s.bx((e * 2.45, DK + .30, z), (1.0, .28, .46), "#7a2a1c")
            for a in (-.32, .32):
                for b in (-.26, .26):
                    s.lathe("t", [(.001, -.05), (.15, -.05), (.15, .05), (.001, .05)], (e * 2.45 + a, DK + .20, z + b), BR2, "wood", "body", 9, ax=(0, 0, 1))
            s.lathe("t", [(.001, -.72), (.07, -.70), (.05, -.62), (.17, -.55), (.15, .2), (.11, .55), (.14, .60), (.14, .68), (.06, .68)], (e * 2.5, DK + .55, z), "#3a3734", "metal", "body", 12, ax=(e, 0, 0))
    s.lathe("t", [(.42, 0), (.42, .1), (.22, .18), (.20, .7), (.40, .8), (.40, 1.0), (.001, 1.05)], (0, DK, 2.2), BR2, "wood", "body", 12)
    for i in range(4):
        a = i * .785
        s.beam((-math.cos(a) * 1.0, DK + .9, 2.2 - math.sin(a) * 1.0), (math.cos(a) * 1.0, DK + .9, 2.2 + math.sin(a) * 1.0), .07, .07, GW)
    s.bar(-2.2, 2.9, .33, .85, DK + .04)
    s.bar(-2.3, 3.7, .33, .85, DK + .04)
    s.crate2(-2.1, DK + .04, 1.7, .75, .1)
    s.coil(1.5, DK + .05, -2.6, .36)
    s.coil(-1.4, DK + .05, 6.4, .36)
    for e in (-1, 1):                                           # สมอ
        a = P(.82, e) + [e * .16, -.4, 0]
        s.tube("t", [a + [0, 1.0, 0], a + [0, -.9, 0]], .06, IR, "metal", "body", 7)
        s.tube("t", [a + [0, -.35, -.62], a + [e * .05, -.85, 0], a + [0, -.35, .62]], [.03, .08, .03], IR, "metal", "body", 7, sub=4)
        s.bx(a + [0, .9, 0], (.12, .14, 1.2), BR2)
    s.nlflag(0, h2 + .0, z2, 2.4, 1.5, 1, ax=(.6, -.8))
    s.nlflag(0, h3 - .1, z3, 1.7, .8, 1, ax=(.6, -.8))
    s.nlflag(0, q[1] + 2.6, q[2], 1.4, .8, 1, ax=(.6, -.8))
    f = np.array([0, 7.9, rake(8) - .3])
    s.tube("t", [f, f + [0, 4.0, -1.1]], [.07, .05], MW, "wood", "body", 7)
    s.nlflag(0, 11.8, f[2] - 1.1, 3.0, 1.9, 1, ax=(.35, -.94))
    s.fl = dict(h2=h2, z2=z2, h3=h3, z3=z3, q=q, f=f)
    print("FLAGV", {k: np.round(v, 2).tolist() for k, v in s.fl.items()})
    return s


# ================= สำเภาจีน =================
def h_cjunk():
    s = Hb("cjunk")
    s.old = .06
    L, DK = 24.0, 1.95
    HU, HU2, RR, SL = "#7a4e2f", "#4f311d", "#96291c", "#a8603f"
    k0 = len(s.parts)
    P = s.hull(L, 7.4, 3.5, 2.1, 1.5, HU, n=41, m=29, th=.12, p=3.4, y0=-1.5, stern=.46)
    for p in s.parts[k0:k0 + 2]:
        V = np.asarray(p["V"])
        y = V[:, 1] - 1.0 * (np.abs(V[:, 2]) / (L / 2)) ** 2.4
        t = np.clip((y - .30) / .10, 0, 1)[:, None]
        pl = 1 + .15 * np.sin(np.floor(y / .23) * 2.4)[:, None]
        p["C"] = srgb("#241d19") * (1 - t) + p["C"] * t * pl
    for p, m, e in zip(s.parts[k0:k0 + 2], (29, 29), (0, .12)):   # หัวเรือสำเภาตัดตรง
        g = p["V"].reshape(m, 41, 3)
        g[:, -1] = [P(.952, v, e) for v in np.linspace(-1, 1, m)]
    for p in s.parts[k0 + 2:]:
        if p["V"][:, 2].max() > L / 2 - .3:
            p["V"][:, 2] = np.minimum(p["V"][:, 2], P(.95, 1)[2])
    U = np.linspace(-.985, .955, 41)
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    yt = lambda u: P(u, 1)[1] + .62 + 1.9 * sm(-.42, -.72, u) + .35 * sm(.55, .95, u)
    Q = lambda u, sg, y: P(u, sg) * [1, 0, 1] + [-sg * .05 * max(0, y - P(u, 1)[1]), y, 0]
    for sg in (1, -1):
        Us = sorted(set(list(np.linspace(-.985, .955, 50)) + [-.113, .113]))
        for W in ([Us] if sg > 0 else [[u for u in Us if u <= -.113], [u for u in Us if u >= .113]]):
            row = lambda f, o=0: [Q(u, sg, P(u, sg)[1] + (yt(u) - P(u, sg)[1]) * f) + [sg * o, 0, 0] for u in W]
            a, b = np.array(row(0)), np.array(row(1))
            s.grid("t", [a, a * .5 + b * .5, b], HU, "wood", "body", .10, out=(0, 2, 0))
            s.tube("t", row(1), .11, RR, "wood", "body", 7)
            s.tube("t", row(.5, .05), .045, RR, "wood", "body", 5)
            s.tube("t", row(0, .06), .10, RR, "wood", "body", 6)
            for u in W[::2]:
                a, b = Q(u, sg, P(u, sg)[1]), Q(u, sg, yt(u))
                s.beam(a + [sg * .06, 0, 0], b + [sg * .06, 0, 0], .11, .10, HU2)
        for v, c, r in ((.84, HU2, .10), (.70, "#241d19", .12), (.58, HU2, .07)):
            s.tube("t", [P(u, sg * v) + [sg * .05, 0, 0] for u in U], r, c, "wood", "body", 6)
        for i in range(6):                                      # ช่องแดงข้างลำ
            q = P(-.40 + i * .16, sg * .90)
            s.bx(q + [sg * .06, .0, 0], (.10, .42, .46), RR)
            s.bx(q + [sg * .09, .0, 0], (.10, .27, .31), "#120c08")
        for i in range(9):                                      # ลายทองบนกราบท้าย
            u = -.94 + i * .055
            y = P(u, sg)[1] + (yt(u) - P(u, sg)[1]) * .5
            r = min(.34, (yt(u) - P(u, sg)[1]) * .34)
            p = Q(u, sg, y) + [sg * .10, 0, 0]
            _scroll(s, p, r, (0, 0, 1), (0, 1, 0), ("#d0a044", "#c9563a", "#4f8f8a")[i % 3], 1 if i % 2 else -1, .05)
        s.fine = True
        for i in range(14):                                     # ลายประแจจีนกลางลำ
            u = -.40 + i * .021
            p = P(u, sg * .97) + [sg * .07, -.02, 0]
            for dz, dy, w, h in ((0, .10, .20, .035), (0, -.10, .20, .035), (.09, 0, .035, .20), (-.02, 0, .10, .035)):
                s.bx(p + [0, dy, dz], (.03, h, w), "#d0a044", "gold")
        s.fine = False
        e = P(.80, sg * .86)                                    # ตาเรือ
        n = np.cross(P(.83, sg * .86) - P(.77, sg * .86), P(.80, sg * .92) - P(.80, sg * .80))
        n = n / np.linalg.norm(n) * (1 if n[0] * sg > 0 else -1)
        fw = np.array([0, 0, 1.0]) - n * n[2]
        fw /= np.linalg.norm(fw)
        up = np.cross(n, fw) * (1 if np.cross(n, fw)[1] > 0 else -1)
        def lens(a, b, o, c, q=e):                              # ทรงเมล็ดอัลมอนด์
            T = np.linspace(0, 6.283, 29)
            R = [q + n * o + fw * a * math.cos(t) + up * b * math.copysign(abs(math.sin(t)) ** 1.35, math.sin(t)) + up * .10 * math.cos(t) * a for t in T]
            s.grid("t", [R, [p + n * .05 for p in R], [q + n * (o + .06)] * 29], c, "wood", "body", 0, out=q - n)
        lens(.98, .56, .14, RR)
        lens(.74, .37, .20, "#efe8d6")
        for r, y, c, d in ((.30, .27, "#17100c", (0, 0)), (.075, .32, "#efe8d6", (.10, .10))):
            s.lathe("t", [(r, y - .05), (r, y + .02), (.001, y + .03)], e + n * .02 + fw * d[0] + up * d[1], c, "eye", "body", 20, n)
    for i in range(38):                                         # ดาดฟ้า
        z = -6.2 + i * .44
        w = _wid(P, z / (L / 2), DK - .05) - .24
        s.bx((0, DK + .04, z), (w * 2, .06, .415), srgb(GW) * (.94 + .12 * math.sin(i * 4.3)))
    n = 13
    for i in range(6):
        z = 10.6 + i * .2 - .1
        if z > 11.25:
            break
        w = _wid(P, z / (L / 2), DK + .1 + i * .13) - .28
        s.bx((0, DK + .18 + i * .13, z), (max(.3, w * 2), .06, .22), GW)
    # หัวเรือตัด แผ่นปิด คานแดง
    a, b = P(.955, -1), P(.955, 1)
    zb = P(.955, 1)[2] + .05
    s.grid("t", [[(x * abs(P(.952, v)[0]) * 1.02, P(.952, v)[1], zb) for x in np.linspace(-1, 1, 7)] for v in np.linspace(.03, 1, 13)], HU2, "wood", "body", .1, out=(0, 1, 0))
    s.grid("t", [[(x * abs(a[0]) * 1.02, y, zb) for x in np.linspace(-1, 1, 7)] for y in (P(.952, 1)[1], yt(.955))], HU2, "wood", "body", .1, out=(0, 1, 0))
    s.bx((0, yt(.955) + .05, P(.955, 1)[2] + .06), (abs(a[0]) * 2 + .9, .24, .22), RR)
    # ห้องท้าย
    for (y, h, w, z, d) in ((DK, 2.15, 5.3, -8.3, 4.6), (DK + 2.3, 1.55, 4.4, -9.6, 2.6)):
        s.bx((0, y + h / 2, z), (w, h, d), HU)
        s.bx((0, y + h + .06, z), (w + .5, .14, d + .4), RR)
        for sg in (1, -1):
            for k in np.linspace(-d / 2 + .1, d / 2 - .1, 4):
                s.bx((sg * (w / 2 + .02), y + h / 2, z + k), (.10, h, .12), HU2)
        zf = z + d / 2
        for x in np.linspace(-w / 2 + .08, w / 2 - .08, 5):
            s.bx((x, y + h / 2, zf + .03), (.13, h, .12), RR)
        for i, x in enumerate(np.linspace(-w / 2, w / 2, 5)[:-1] + w / 8):
            if i in (1, 2):
                s.bx((x, y + h * .46, zf + .03), (w / 4 - .16, h * .86, .06), "#6c1d14")
                s.fine = True
                for q in range(5):
                    s.bx((x - w * .09 + q * w * .045, y + h * .62, zf + .07), (.03, h * .42, .03), "#d0a044", "wood")
                s.fine = False
            else:
                s.bx((x, y + h * .58, zf + .03), (w / 4 - .2, h * .5, .05), "#1a110b")
                s.fine = True
                for q in range(6):
                    s.bx((x - w * .10 + q * w * .04, y + h * .58, zf + .07), (.03, h * .5, .03), "#a3462c")
                for q in range(4):
                    s.bx((x, y + h * (.38 + q * .13), zf + .07), (w / 4 - .2, .03, .03), "#a3462c")
                s.fine = False
        # ราวแดงบนหลังคาห้อง
        a, b, c, e = -(w / 2 + .1), w / 2 + .1, z - d / 2 - .1, z + d / 2 + .1
        for p, q in (((a, e), (b, e)),) if h > 2 else (((a, e), (b, e)), ((a, c), (a, e)), ((b, c), (b, e)), ((a, c), (b, c))):
            s.rail(p, q, y + h + .12, .72, .30, RR)
    for sg in (1, -1):
        _lan(s, sg * 1.75, DK + 1.6, -5.65, .24)
        for i in range(7):                                      # บันไดขึ้นห้องท้าย
            s.bx((sg * 2.15, DK + .3 + i * .29, -4.55 - i * .20), (.72, .05, .22), GW)
        for q in (-.38, .38):
            s.beam((sg * 2.15 + q, DK, -4.35), (sg * 2.15 + q, DK + 2.35, -5.95), .06, .2, HU2)
    # แผ่นท้ายวาดลาย
    z = -L / 2
    g = P(-1, 1)
    yy = [g[1] - .1, yt(-.985) + .15]
    s.grid("t", [[(x * (g[0] + .1 + .10 * j), yy[0] + (yy[1] - yy[0]) * j / 3, z - .16 - .12 * j) for x in np.linspace(-1, 1, 7)] for j in range(4)], "#2f6a66", "wood", "body", .12, out=(0, 3, 0))
    for x, k, c in ((-1.0, 1, "#d0a044"), (1.0, -1, "#d0a044"), (0, 1, "#c9563a"), (-1.6, -1, "#c9563a"), (1.6, 1, "#c9563a")):
        _scroll(s, (x * g[0] / 2, sum(yy) / 2 + (.25 if x == 0 else -.1), z - .46), .42 if abs(x) < 1.5 else .26, (k, 0, 0), (0, 1, 0), c, 1, .07)
    for y in yy:
        s.tube("t", [(-g[0] - .2, y, z - (.18 if y == yy[0] else .55)), (0, y + .12, z - (.18 if y == yy[0] else .55)), (g[0] + .2, y, z - (.18 if y == yy[0] else .55))], .13, RR, "wood", "body", 7, sub=4)
    # เสา ใบมีพรวน
    for z, h, w, r, ang in ((7.6, 11.4, 5.2, .20, .95), (-.9, 17.6, 7.6, .30, .85), (-9.6, 12.8, 3.6, .15, .95)):
        y0 = DK - .1 if z > -5 else DK + 3.8
        s.tube("t", [(0, y0, z), (0, h * .5, z), (0, h + .9, z)], [r, r * .92, r * .5], "#5f4129", "wood", "body", 12)
        s.lathe("t", [(r * 2.0, 0), (r * 2.0, .22), (r * 1.3, .36)], (0, y0 + .08, z), HU2, "wood", "body", 12)
        for q in np.arange(y0 + 1.5, h, 2.0):
            s.lathe("t", [(r * .95, -.09), (r * 1.18, -.06), (r * 1.18, .06), (r * .95, .09)], (0, q, z), RP, "straw", "body", 10)
        d = np.array([math.sin(ang), 0, -math.cos(ang)])        # ทิศไปขอบท้ายใบ
        nn = np.array([math.cos(ang), 0, math.sin(ang)])
        y1 = y0 + (2.7 if z > -5 else 1.2)
        n = 10
        G = []
        for i in range(n + 1):
            t = i / n
            xl, yl = -.24 * w * (1 - .15 * t), y1 + (h - y1) * .80 * t
            xr, yr = w * (.74 + .10 * math.sin(t * math.pi) - .40 * t ** 1.8), y1 - .15 + (h - y1) * (1.03 * t ** .96)
            row = []
            for x in np.linspace(0, 1, 11):
                p = np.array([0, yl + (yr - yl) * x - .05 * math.sin(x * math.pi), z]) + d * (xl + (xr - xl) * x) + nn * (r + .12 + .50 * math.sin(x * math.pi) * (1 - .35 * t))
                row.append(p)
            G.append(row)
            e = (row[-1] - row[-2]) * .55
            s.tube("t", [row[0] - e * .7] + row + [row[-1] + e], .055 if 0 < i < n else .085, BB[1], "wood", "body", 5)
        S = []
        for i in range(n):
            a, b = np.array(G[i]), np.array(G[i + 1])
            m = a * .5 + b * .5 + nn * .10
            m[-1] = m[-1] - d * .10
            S += [a, m]
        S.append(np.array(G[-1]))
        s.grid("t", S, SL, "cloth", "body", .014, out=np.array([0, h / 2, z]) - nn * 9)
        p = s.parts[-1]
        V = p["V"]
        k = 1 + .16 * noise3(V, .9, int(h)) + .10 * noise3(V, 3.0, 5)
        p["C"] = p["C"] * np.clip(k, .7, 1.25)[:, None]
        s.fine = True
        for i in range(0, n, 1):                                # เชือกคุมพรวน
            _line(s, G[i][-1], np.array([0, y0 + .3, z]) + d * w * .8, .010)
        for e in (-1, 1):
            for q in (-2.0, 0, 1.6):
                u = np.clip((z + q) / (L / 2), -.93, .93)
                _line(s, (0, h + .3, z), Q(u, e, yt(u)), .018)
        s.fine = False
    _line(s, (0, 12.0, 7.6), (0, 17.8, -.9), .022, .2)
    _line(s, (0, 17.8, -.9), (0, 13.4, -9.6), .022, .2)
    _line(s, (0, 12.0, 7.6), (0, 4.6, 11.6), .022, .1)
    s.tube("t", [(0, 18.4, -.9), (0, 19.8, -.9)], .03, IR, "metal", "body", 6)
    s.tube("t", [(-.55, 19.0, -.9), (.55, 19.0, -.9)], .025, YL_, "metal", "body", 5)
    s.slab([(-.16, .02), (0, .22), (.16, .02)], .03, (.62, 19.0, -.9), YL_, "metal", 0)
    T = np.linspace(0, 1, 15)                                   # ธงหางยาว
    s.grid("t", [[np.array([.04 + 2.6 * u * .6, 18.5 - .25 * u - v * .62 * (1 - .72 * u) - .10 * math.sin(u * 9), -.9 - 2.6 * u * .8]) for u in T] for v in (0, .5, 1)], "#a8281c", "cloth", "body", .006, out=(5, 18, 3))
    s.tube("t", [(0, 5.9, -11.6), (0, 8.6, -12.0)], .04, "#5f4129", "wood", "body", 6)
    s.grid("t", [[np.array([.04 + 1.1 * u, 8.5 - v * .95 - .08 * u * u, -12.0 - .5 * u + .06 * math.sin(u * 8)]) for u in np.linspace(0, 1, 9)] for v in (0, .5, 1)], "#a8281c", "cloth", "body", .006, out=(2, 8, 3))
    # กว้านสมอ สมอ
    for e in (-1, 1):
        s.bx((e * 1.15, DK + .55, 9.6), (.18, 1.1, .4), HU2)
    s.lathe("t", [(.20, -1.35), (.20, 1.35)], (0, DK + .85, 9.6), HU, "wood", "body", 12, ax=(1, 0, 0))
    s.tube("t", [(-.5 + i * .03, DK + .85 + .24 * math.sin(i * .7), 9.6 + .24 * math.cos(i * .7)) for i in range(36)], .035, RP, "straw", "body", 5)
    for e in (-1, 1):
        for a in (0, 1.57):
            s.beam(np.array([e * 1.42, DK + .85, 9.6]) - np.array([0, math.cos(a), math.sin(a)]) * .55, np.array([e * 1.42, DK + .85, 9.6]) + np.array([0, math.cos(a), math.sin(a)]) * .55, .06, .06, GW)
    q = P(.93, 1)
    s.tube("t", [(q[0] + .2, 3.6, q[2] + .3), (q[0] + .2, 1.4, q[2] + .35)], .07, IR, "metal", "body", 7)
    s.tube("t", [(q[0] - .45, 2.0, q[2] + .35), (q[0] + .2, 1.35, q[2] + .4), (q[0] + .85, 2.0, q[2] + .35)], [.03, .09, .03], IR, "metal", "body", 7, sub=4)
    s.bx((q[0] + .2, 3.4, q[2] + .3), (1.0, .10, .10), HU2)
    # ของบนดาดฟ้า (ตำแหน่งเดียวกับจุดกันชน)
    R = random.Random(3)
    for x, z, k, y in ((1.9, 5.6, .85, 0), (2.1, 4.6, .7, 0), (-1.9, 6.0, .8, 0), (1.95, 5.55, .6, .85), (-2.1, 5.1, .6, 0)):
        s.crate2(x, DK + .07 + y, z, k, R.uniform(-.2, .2))
    for i in range(3):
        _porc(s, 2.45, DK + .07, -2.6 - i * .62, .23)
        s.bar(-2.45, -3.0 - i * .70, .30, .68, DK + .07)
    s.basket(-2.4, -2.2, .30, .5, DK + .07, True)
    s.bx((0, DK + .14, 2.6), (1.9, .16, 1.6), HU2)
    s.fine = True
    for i in range(7):
        s.bx((0, DK + .24, 1.92 + i * .225), (1.8, .05, .19), GW)
    s.fine = False
    s.coil(-.9, DK + .07, 4.6, .36)
    s.coil(.2, DK + .07, 8.7, .36)
    return s


YL_ = "#c99a3e"
HARBOR += [h_vship, h_cjunk]


# ================= ชุดสะพานท่า เขื่อนหิน และของบนท่า =================
MOS = "#4c5a30"


def _pile(s, x, z, y0, y1, r=.17, rope=0, cap=True, seed=1):
    """เสาเข็มไม้ โคนเขียวตะไคร่ หัวบาน"""
    R = random.Random(seed)
    ys = [y0, -1.0, -.45, -.2, (y1 - .2) / 2, y1 - .10, y1 - .04, y1]
    rr = [r * 1.05, r * 1.04, r * 1.0, r * .98, r * .97, r * 1.0, r * 1.06, r * .96]
    A = np.linspace(0, 6.283, 12)
    G = [[(x + q * math.cos(a) * (1 + .05 * math.sin(a * 3 + seed)), y, z + q * math.sin(a) * (1 + .05 * math.sin(a * 3 + seed))) for a in A] for y, q in zip(ys, rr)]
    s.grid("t", G, GW2, "wood", "body", 0, out=(x, 0, z))
    p = s.parts[-1]
    t = np.clip((-.42 - p["V"][:, 1]) / .40, 0, 1)[:, None]
    p["C"] = p["C"] * (1 - t) + srgb(MOS) * .8 * t
    s.lathe("t", [(r * .96, 0), (r * .6, .03), (.001, .035)], (x, y1, z), srgb(GW) * 1.1, "wood", "body", 12)
    if rope:
        s.wrap(x, y1 - .22 - .045 * rope, z, r * 1.0, rope, .028)


def _planks(s, x0, x1, z0, z1, y=0, w=.27, seed=1, along="x", th=.07):
    R = random.Random(seed)
    L = (z1 - z0) if along == "x" else (x1 - x0)
    n = max(1, int(round(L / w)))
    for i in range(n):
        c = srgb(GW) * R.uniform(.72, 1.14) * [1, R.uniform(.96, 1.02), R.uniform(.92, 1.03)]
        a, b = R.uniform(-.05, .05), R.uniform(-.05, .05)
        o = (i + .5) / n
        if along == "x":
            s.bx(((x0 + x1 + a + b) / 2, y - th / 2 + R.uniform(-.008, .004), z0 + L * o), (x1 - x0 + b - a, th, L / n - .022), c, "wood", R.uniform(-.004, .004))
        else:
            s.bx((x0 + L * o, y - th / 2 + R.uniform(-.008, .004), (z0 + z1 + a + b) / 2), (L / n - .022, th, z1 - z0 + b - a), c, "wood", R.uniform(-.004, .004))


def h_deck():
    """สะพาน 4x4 ม. เดินตามแกน z ผิวบน y=0"""
    s = Hb("pdeck")
    s.old = .14
    _planks(s, -2, 2, -2, 2, 0, .29, 3)
    for x in (-1.72, 0, 1.72):
        s.beam((x, -.17, -2), (x, -.17, 2), .16, .20, GW2)
    for z in (-1.0, 1.0):
        s.beam((-2.12, -.36, z), (2.12, -.36, z), .17, .20, GW2)
    s.fine = True
    for z in np.linspace(-1.86, 1.86, 14):
        for x in (-1.72, 1.72):
            s.bx((x, .002, z), (.03, .008, .03), IR, "metal")
    s.fine = False
    return s


def h_ppost():
    """คู่เสาเข็มข้างสะพานพร้อมค้ำยัน กว้าง 4 ม."""
    s = Hb("ppost")
    s.old = .10
    for e in (-1, 1):
        _pile(s, e * 2.02, 0, -3.3, .52, .16, 0, seed=3 + e)
        s.beam((e * 1.95, -1.45, 0), (e * .95, -.42, 0), .13, .15, GW2)
    s.beam((-2.1, -1.5, .12), (2.1, -1.5, .12), .12, .14, srgb(MOS) * .8)
    return s


def h_pbig():
    s = Hb("pbig")                                            # เสาผูกเรือใหญ่พันเชือก
    s.old = .10
    _pile(s, 0, 0, -3.3, .95, .24, 6, seed=7)
    s.tube("t", [(.24, .45, .1), (.42, .2, .2), (.40, .04, .3), (.62, .03, .5)], .028, RP, "straw", "body", 5, sub=3)
    return s


def h_pclust():
    s = Hb("pclust")                                          # กลุ่มเสากันเรือ
    s.old = .12
    for i, (x, z, h) in enumerate(((0, 0, 1.95), (.42, .16, 1.55), (.06, .46, 1.25), (-.36, .25, 1.6))):
        _pile(s, x, z, -3.3, h, .21, 0, seed=i)
    for k in range(5):
        s.tube("t", [(.02 + .66 * math.cos(t), .72 + k * .06, .22 + .60 * math.sin(t)) for t in np.linspace(0, 6.283, 17)], .032, srgb(RP) * (.85 + .06 * k), "straw", "body", 5)
    s.tube("t", [(.60, .85, .3), (.72, .3, .5), (.7, -.4, .52)], .028, RP, "straw", "body", 5, sub=3)
    return s


def h_pstair():
    """บันไดลงน้ำ กว้าง 3 ลงทาง +z"""
    s = Hb("pstair")
    s.old = .14
    for i in range(7):
        y = -.20 - i * .22
        c = srgb(GW) * (.85 + .1 * (i % 2))
        if i > 2:
            c = c * .45 + srgb(MOS) * .5
        s.bx((0, y, .2 + i * .34), (3.0, .08, .36), c)
    for e in (-1.4, 0, 1.4):
        s.beam((e, -.25, 0), (e, -1.85, 2.5), .13, .20, GW2)
    for e in (-1, 1):
        _pile(s, e * 1.62, 1.3, -3.3, .55, .15, 0, seed=9 + e)
        _pile(s, e * 1.62, 2.6, -3.3, .15, .15, 3, seed=5 + e)
    return s


def h_pcrane():
    """ปั้นจั่นไม้แขนเดียว กว้านหมุน"""
    s = Hb("pcrane")
    s.old = .08
    for a in (0, 1.571):
        c, n = math.cos(a), math.sin(a)
        s.beam((-1.25 * c, .14, -1.25 * n), (1.25 * c, .14, 1.25 * n), .30, .28, DW2)
    for i in range(4):
        a = i * 1.571
        s.beam((1.15 * math.cos(a), .25, 1.15 * math.sin(a)), (.12 * math.cos(a), 1.7, .12 * math.sin(a)), .16, .18, DW)
    s.bx((0, 2.6, 0), (.38, 5.0, .38), GW2)
    s.lathe("t", [(.24, 0), (.27, .06), (.24, .12)], (0, 3.6, 0), IR, "metal", "body", 12)
    s.beam((0, 4.95, -1.1), (0, 5.75, 4.3), .26, .32, GW2)
    s.beam((0, 3.2, .1), (0, 5.25, 2.2), .17, .20, DW)
    s.beam((0, 4.1, -.1), (0, 4.92, -.9), .14, .16, DW)
    for q in (.4, 2.6):
        s.lathe("t", [(.22, -.05), (.24, 0), (.22, .05)], (0, 5.2 + q * .15, q), IR, "metal", "body", 10, ax=(0, .15, 1))
    s.lathe("t", [(.10, -.12), (.26, -.10), (.20, 0), (.26, .10), (.10, .12)], (0, 5.42, 4.1), IR, "metal", "body", 14, ax=(1, 0, 0))
    for e in (-1, 1):
        s.bx((e * .55, 1.0, -.75), (.10, 1.4, .30), DW)
        for k in range(3):
            a = k * 1.047
            d = np.array([0, math.cos(a), math.sin(a)]) * .62
            s.beam(np.array([e * .78, 1.3, -.75]) - d, np.array([e * .78, 1.3, -.75]) + d, .06, .07, GW)
        s.lathe("t", [(.42, -.03), (.47, 0), (.42, .03)], (e * .78, 1.3, -.75), DW2, "wood", "body", 16, ax=(1, 0, 0))
    s.lathe("t", [(.17, -.75), (.17, .75)], (0, 1.3, -.75), GW2, "wood", "body", 12, ax=(1, 0, 0))
    s.tube("t", [(-.35 + i * .018, 1.3 + .20 * math.sin(i * .8), -.75 + .20 * math.cos(i * .8)) for i in range(40)], .03, RP, "straw", "body", 4)
    s.tube("t", [(.35, 1.45, -.65), (.1, 5.1, .05), (0, 5.72, 3.95), (0, 5.42, 4.37), (0, 3.55, 4.37)], .028, RP, "straw", "body", 5)
    s.lathe("t", [(.001, -.16), (.12, -.13), (.13, .13), (.001, .16)], (0, 3.45, 4.37), DW2, "wood", "body", 10)
    s.tube("t", [(0, 3.3, 4.37), (0, 3.02, 4.37), (.10, 2.88, 4.37), (0, 2.80, 4.37), (-.10, 2.90, 4.37)], .03, IR, "metal", "body", 6, sub=3)
    o = np.array([0, 1.75, 4.37])                               # สินค้าแขวนตะขอ
    _bale(s, 0, 1.55, 4.37, 1.0, .62, .75, "#b79b66", .4)
    for e in (-1, 1):
        for f in (-1, 1):
            s.tube("t", [(0, 2.86, 4.37), (e * .42, 2.18, 4.37 + f * .34)], .018, RP, "straw", "body", 4)
    return s


def h_bollard():
    s = Hb("bollard")
    _pile(s, 0, 0, -.6, .72, .17, 3, seed=4)
    s.coil(.55, .0, .35, .26, 3)
    s.tube("t", [(.17, .45, .05), (.35, .18, .15), (.45, .06, .25)], .026, RP, "straw", "body", 5, sub=3)
    return s


def h_quay():
    """เขื่อนหิน 6 ม. หน้าหัน +z ผิวบน y=0"""
    s = Hb("quay")
    s.old = .22
    R = random.Random(12)
    s.bx((0, -1.7, -.62), (6, 3.3, .9), SG2, "stone")
    ys = [-3.3, -2.8, -2.35, -1.9, -1.48, -1.1, -.72, -.36]
    for r, (a, b) in enumerate(zip(ys, ys[1:])):
        x = -3.0
        while x < 2.99:
            w = min(R.uniform(.62, 1.25), 3.0 - x)
            if 3.0 - x - w < .4:
                w = 3.0 - x
            c = srgb("#8d8878") * R.uniform(.72, 1.14) * [1, R.uniform(.96, 1.01), R.uniform(.88, 1.02)]
            t = np.clip((-.95 - (a + b) / 2) / .8, 0, 1)
            c = c * (1 - .55 * t) + srgb(MOS) * .42 * t
            d = R.uniform(-.05, .05)
            s.bx((x + w / 2, (a + b) / 2, -.16 + d / 2), (w - .035, b - a - .03, .46 + d), c, "stone", R.uniform(-.012, .012))
            x += w
    x = -3.0
    while x < 2.99:                                             # หินทับหลัง
        w = min(R.uniform(.9, 1.5), 3.0 - x)
        if 3.0 - x - w < .5:
            w = 3.0 - x
        s.bx((x + w / 2, -.18 + R.uniform(-.012, .012), -.28), (w - .03, .36, .95), srgb("#9a9484") * R.uniform(.82, 1.10), "stone", R.uniform(-.01, .01))
        x += w
    for x in (-1.6, 1.9):                                       # ห่วงเหล็กผูกเรือ
        s.tube("t", [(x + .15 * math.cos(t), -.62 + .15 * math.sin(t), .13) for t in np.linspace(0, 6.283, 15)], .026, IR, "metal", "body", 5)
    s.fine = True
    for i in range(16):                                         # หญ้าตามร่อง
        x, y = R.uniform(-2.9, 2.9), R.choice(ys[4:])
        for k in range(4):
            s.tube("t", [(x + k * .03, y, .06), (x + k * .05 - .06, y + .12, .16), (x + k * .08 - .12, y + .10 * (k % 2), .24)], [.012, .012, .002], "#66793a", "straw", "body", 3, .4)
    s.fine = False
    return s


def h_goods(k):
    s = Hb("pgoods%d" % k)
    R = random.Random(20 + k)
    if k == 0:                                                  # ลังกับถัง
        for x, y, z, q in ((-1.1, 0, -.4, .95), (-.05, 0, -.5, .85), (-.65, .95, -.45, .75), (-1.2, 0, .65, .7)):
            s.crate2(x, y, z, q, R.uniform(-.15, .15))
        for x, z in ((1.0, -.6), (1.72, -.45), (1.35, .1)):
            s.bar(x, z, .35, .92)
        s.bar(1.36, -.3, .34, .88, .92)
        s.bar(.35, .75, .33, .88, 0, .3)
        s.coil(-.3, 0, .75, .32)
        s.basket(1.95, .75, .28, .42)
    elif k == 1:                                                # มัดสินค้าห่อผ้า
        for i in range(9):
            _bale(s, -1.0 + (i % 3) * 1.0, (.0, .56, 1.12)[i // 3], .15 * math.sin(i * 3), .96, .54, .74, ("#b79b66", "#c4ad80", "#a98d5c", "#93795a")[i % 4], R.uniform(-.08, .08))
        for i in range(3):
            _bale(s, -.9 + i * 1.02, 0, 1.0, .95, .5, .62, ("#c4ad80", "#8f5846", "#b79b66")[i], R.uniform(-.1, .1))
        for i in range(4):
            s.jar(1.95 + .1 * (i % 2), -.7 + i * .55, .24 + .03 * (i % 2), 0, ("#7a3f2a", "#6e4a2e")[i % 2])
    elif k == 2:                                                # กระสอบบนแคร่
        s.bx((-.9, .06, 0), (1.9, .12, 1.8), GW2)
        s.sacks(-1.3, 0, .12, (3, 3, 2), HF * 0, 5)
        s.sacks(-.5, 0, .12, (3, 2, 1), 0, 7, "#a8926a")
        for i in range(4):
            s.basket(.75 + .62 * (i % 2), -.45 + .66 * (i // 2), .29, .48, 0, i % 3 == 0)
        s.basket(1.05, -.1, .27, .42, .56, True)
        s.crate2(2.05, 0, .1, .7, .15)
    else:                                                       # ไม้กระดานกับไหและโอ่ง
        for i in range(9):
            s.bx((-.6 + R.uniform(-.1, .1), .06 + .09 * (i // 3), -.45 + .32 * (i % 3)), (3.0, .08, .28), srgb(GW) * R.uniform(.75, 1.1), "wood", R.uniform(-.06, .06))
        for x, z, r, c in ((1.5, -.6, .42, "#7a3f2a"), (2.0, .1, .36, "#6e4a2e"), (1.3, .3, .33, "#8a6a34"), (1.75, .85, .28, "#7a3f2a")):
            s.jar(x, z, r, 0, c)
        s.bar(-.4, .95, .33, .88, 0, .05)
        s.bar(.75, 1.0, .33, .88)
    return s


def h_barrow():
    s = Hb("wbarrow")                                           # รถเข็นล้อเดียว
    _planks(s, -.42, .42, -.55, .5, .56, .17, 4)
    for e in (-1, 1):
        s.beam((e * .34, .50, 1.05), (e * .40, .62, -1.35), .07, .09, DW)
        s.bx((e * .43, .76, -.02), (.05, .34, 1.05), GW2, "wood", 0, 0, e * -.16)
        s.beam((e * .36, .55, -.45), (e * .38, .02, -.55), .06, .07, DW)
    s.bx((0, .74, .52), (.84, .34, .05), GW2)
    s.lathe("t", [(.33, -.04), (.37, -.04), (.37, .04), (.33, .04), (.33, -.04)], (0, .37, .92), DW2, "wood", "body", 18, ax=(1, 0, 0))
    for k in range(4):
        a = k * .785
        s.beam((0, .37 + .34 * math.cos(a), .92 + .34 * math.sin(a)), (0, .37 - .34 * math.cos(a), .92 - .34 * math.sin(a)), .05, .05, DW)
    s.sack2(0, .56, -.1, .8, .30, .5, HF)
    s.basket(.05, .25, .2, .34, .56)
    return s


def h_scale():
    s = Hb("pscale")                                            # คานชั่งใหญ่
    s.beam((-.8, .10, 0), (.8, .10, 0), .22, .20, DW2)
    s.beam((0, .10, -.8), (0, .10, .8), .22, .20, DW2)
    s.bx((0, 1.75, 0), (.24, 3.3, .24), DW)
    for i in range(4):
        a = i * 1.571
        s.beam((.7 * math.cos(a), .2, .7 * math.sin(a)), (.08 * math.cos(a), 1.1, .08 * math.sin(a)), .12, .13, DW2)
    s.beam((-1.85, 3.3, 0), (1.85, 3.3, 0), .15, .2, DW)
    for e in (-1, 1):
        s.beam((e * .1, 2.6, 0), (e * .9, 3.22, 0), .10, .11, DW2)
        y = .95 if e < 0 else 1.25
        s.bx((e * 1.7, y, 0), (1.0, .07, 1.0), GW)
        for a in (-.45, .45):
            s.bx((e * 1.7 + a, y - .05, 0), (.08, .08, 1.02), DW2)
            for b in (-.45, .45):
                s.tube("t", [(e * 1.7 + a, y, b), (e * 1.7, 3.0, 0)], .016, IR, "metal", "body", 4)
        s.tube("t", [(e * 1.7, 3.0, 0), (e * 1.7, 3.25, 0)], .03, IR, "metal", "body", 5)
    _bale(s, -1.7, .99, 0, .8, .45, .55, "#b79b66", .2)
    for i in range(3):
        s.lathe("t", [(.12, 0), (.14, .06), (.12, .2), (.05, .24), (.05, .30), (.001, .31)], (1.5 + .22 * i, 1.29, .1 * (i % 2)), IR, "metal", "body", 10)
    return s


def h_flagpole():
    s = Hb("nlpole")
    s.tube("t", [(0, -.2, 0), (0, 4, 0), (0, 8.6, 0)], [.10, .085, .05], "#6f5a44", "wood", "body", 9)
    s.lathe("t", [(.05, 0), (.11, .07), (.05, .16), (.001, .2)], (0, 8.6, 0), GO, "metal", "body", 9)
    s.bx((0, .2, 0), (.6, .5, .6), "#9a9484", "stone")
    s.nlflag(0, 8.45, 0, 2.6, 1.65, 1)
    return s


def h_shed():
    """เพิงมุงจากเก็บของริมท่า"""
    s = Hb("pshed")
    L, D = 7.6, 4.6
    for x in (-3.5, 0, 3.5):
        for z in (-2, 2):
            _pile(s, x, z, -.3, 2.65, .13, 0, seed=int(x + z))
        s.beam((x, 2.62, -2.2), (x, 2.62, 2.2), .13, .16, DW2)
        s.bx((x, 3.4, 0), (.13, 1.5, .13), DW2)
    for z in (-2, 2):
        s.beam((-3.8, 2.75, z), (3.8, 2.75, z), .13, .16, DW2)
    R = random.Random(6)
    H, W = 1.7, 3.0
    for sg in (1, -1):
        for k in range(7):
            q0, q1 = k / 7, (k + 1.4) / 7
            X = np.linspace(-L / 2 - .5, L / 2 + .5, 48)
            top = [(x, 2.75 + H * (1 - q0) + .14, sg * W * q0) for x in X]
            bot = [(x, 2.75 + H * (1 - q1) + .20 + R.uniform(-.05, .02), sg * (W * q1 + R.uniform(-.04, .08))) for x in X]
            s.grid("t", [top, bot, [(p[0], p[1] - .12, p[2] - sg * .02) for p in bot]], srgb("#8a744f") * R.uniform(.82, 1.08), "straw", "body", 0, out=(0, 0, 0))
        s.grid("t", [[(x, 2.75 + H * (1 - q) + .02, sg * W * q) for x in (-L / 2 - .5, L / 2 + .5)] for q in (0, 1.02)], "#5f4c33", "straw", "body", 0, out=(0, 9, 0))
        for i in range(8):
            x = -3.9 + i * 1.114
            s.beam((x, 2.75 + H, 0), (x, 2.70, sg * W * .99), .08, .10, DW3)
    s.tube("t", [(-L / 2 - .55, 2.75 + H + .20, 0), (0, 2.75 + H + .24, 0), (L / 2 + .55, 2.75 + H + .20, 0)], .13, "#75603f", "straw", "body", 8)
    for y in (.45, .95, 1.45):                                  # ฝาหลังไม้กระดาน
        pass
    m = 26
    for i in range(m):
        s.bx((-3.6 + 7.2 * (i + .5) / m, 1.25, -2.0), (7.2 / m - .015, 2.5, .05), srgb(GW2) * R.uniform(.75, 1.1))
    s.crate2(-2.8, 0, -1.2, .9, .1)
    s.crate2(-1.8, 0, -1.3, .8, -.1)
    s.crate2(-2.4, .9, -1.25, .7, .2)
    s.sacks(.7, -1.1, 0, (3, 3, 2), HF, 3)
    for i in range(3):
        s.bar(2.2 + .74 * (i % 2), -1.3 + .6 * (i // 2), .35, .92)
    s.jar(3.0, .5, .36, 0, "#7a3f2a")
    return s


def h_tower2():
    """หอสังเกตการณ์ริมน้ำ หลังคากระเบื้อง"""
    s = Hb("pwatch")
    H = 7.4
    for x in (-1, 1):
        for z in (-1, 1):
            s.beam((x * 1.75, -.2, z * 1.75), (x * 1.25, H + 2.5, z * 1.25), .22, .22, DW2)
    for k in range(4):
        F = s.face(0, 0, k * HF)
        for y0, y1 in ((.6, 3.4), (3.6, 6.6)):
            w = lambda y: 1.75 - .5 * (y + .2) / (H + 2.7)
            P = lambda e, y: (F(e * w(y), w(y))[0], y, F(e * w(y), w(y))[1])
            for a, b in (((-1, y0), (1, y1)), ((1, y0), (-1, y1))):
                s.beam(P(*a), P(*b), .10, .13, DW)
            for y in (y0 - .1, y1 + .1):
                s.beam(P(-1, y), P(1, y), .13, .16, DW2)
        a, b = F(-1.75, 1.75), F(1.75, 1.75)
        s.rail(a, b, H, .95, .24, DW)
        s.beam((*[F(-1.35, 1.3)[0]], H + 2.4, F(-1.35, 1.3)[1]), (F(1.35, 1.3)[0], H + 2.4, F(1.35, 1.3)[1]), .13, .16, DW2)
    _planks(s, -1.85, 1.85, -1.85, 1.85, H, .3, 6)
    for x in (-1.6, 0, 1.6):
        s.beam((x, H - .16, -1.8), (x, H - .16, 1.8), .14, .18, DW2)
    s.troof(2.35, 2.35, 1.9, H + 2.45, G=.35, c=1.25, up=.25, pitch=.36, row=.5, ridge_col=GR1, seed=8)
    for i in range(14):                                         # บันไดลิง
        s.bx((0, .3 + i * .52, 1.98 - .036 * i), (.62, .06, .08), GW)
    for e in (-.33, .33):
        s.beam((e, 0, 2.05), (e, H + .9, 1.52), .08, .09, DW2)
    return s


HARBOR += [h_deck, h_ppost, h_pbig, h_pclust, h_pstair, h_pcrane, h_bollard, h_quay] + [(lambda k: (lambda: h_goods(k)))(k) for k in range(4)] + [h_barrow, h_scale, h_flagpole, h_shed, h_tower2]


def h_gang():
    """สะพานพาดขึ้นเรือ ลาดขึ้นทาง +z สูง 1.3 ยาว 2.6"""
    s = Hb("pgang")
    for e in (-.62, 0, .62):
        s.beam((e, -.07, -.05), (e, 1.23, 2.65), .12, .13, GW2)
    n = 13
    for i in range(n):
        t = (i + .5) / n
        s.bx((0, 1.3 * t, 2.6 * t), (1.62, .05, 2.9 / n - .02), srgb(GW) * (.86 + .22 * ((i * 5) % 7) / 7), "wood", 0, -math.atan2(1.3, 2.6))
        if i % 2:
            s.bx((0, 1.3 * t + .045, 2.6 * t), (1.5, .045, .06), DW3)
    for e in (-1, 1):
        for t in (.04, .5, .96):
            s.bx((e * .78, 1.3 * t + .42, 2.6 * t), (.09, .95, .09), DW)
        s.tube("t", [(e * .78, .92, .1), (e * .78, 1.38, 1.3), (e * .78, 2.12, 2.5)], .03, RP, "straw", "body", 5, sub=3)
    return s


HARBOR += [h_gang]
