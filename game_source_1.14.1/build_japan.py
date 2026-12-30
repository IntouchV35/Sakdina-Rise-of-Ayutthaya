"""หมู่บ้านญี่ปุ่นริมแม่น้ำ: อาคารไม้หลังคากระเบื้องเทา ศาลเจ้าแดง เสาโทริอิ กำแพง ไผ่ สน"""
import math, random
import numpy as np
KT, KT2, KT3 = "#343840", "#2a2d34", "#474c54"                    # กระเบื้อง สัน ปลายกระเบื้อง
JW, JW2, JW3 = "#553d2b", "#3f2c1d", "#6b5038"                    # ไม้
PL, RD, RD2 = "#d8cfb9", "#9c3423", "#7a281b"
SG, SG2 = "#8f8b7e", "#7a776c"
PP = "#e9e2cf"


class Jp(Grand):
    old = .10

    # ---------- หลังคา ----------
    def kbar(s, pts, w, h, col=KT2, kind="stone"):
        """แท่งสันหลังคาตามเส้น หน้าตัดซ้อนชั้นแล้วครอบโค้ง"""
        P = np.asarray(pts, float)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        G = []
        for p, t in zip(P, T):
            a = np.cross([0, 1, 0], t)
            a /= np.linalg.norm(a)
            n = np.cross(t, a)
            G.append([p + a * x * w + n * y * h for x, y in ((-.5, 0), (-.5, .30), (-.42, .32), (-.42, .60), (-.5, .62), (-.5, .72), (-.30, .92), (0, 1), (.30, .92), (.5, .72), (.5, .62), (.42, .60), (.42, .32), (.5, .30), (.5, 0), (-.5, 0))])
        s.grid("t", G, col, kind, "body", 0, out=P.mean(0) - [0, .02, 0])
        for g in (G[0], G[-1]):
            c = np.mean(g, 0)
            o = P.mean(0)
            s.grid("t", [g, [c] * len(g)], col, kind, "body", 0, out=o)

    def oni(s, p, d, k=1.0):
        """กระเบื้องหน้าสัน"""
        p, d = np.asarray(p, float), np.asarray(d, float)
        ry = math.atan2(d[0], d[2])
        s.slab([(0, .17 * k), (.10 * k, .21 * k), (.24 * k, .17 * k), (.34 * k, .10 * k), (.38 * k, .01)], .10 * k, p, KT, "stone", ry)
        s.lathe("t", [(.001, .02), (.055 * k, .015), (.075 * k, 0), (.075 * k, -.03)], p + d * .06 * k + [0, .16 * k, 0], KT3, "stone", "body", 10, ax=d)

    def tiles(s, col, rows, pitch, up, side):
        """แถวกระเบื้องหนึ่งแถบ: col = ฟังก์ชัน (u, t) -> จุด, t จากบนลงล่าง"""
        pass

    def roof(s, A, B, H, y, G=None, c=1.42, up=.42, pitch=.34, row=.60, x0=0, z0=0, top=0, cut=None, eave=JW, wall=PL, verge=.0, ridge=True, raft=True, lat=False, front=0, hz=None):
        """หลังคาปั้นหยาจั่ว (irimoya) สันตาม x ครึ่งยาว A ครึ่งลึก B; G = ตำแหน่งจั่ว (None = จั่วตรง)
        top = เว้นส่วนบน (หลังคาชายคาชั้นล่าง: ระยะจากขอบชายคาที่หยุด)"""
        hip = G is not None or top > 0
        T_ = B if not top else top
        f = lambda t: H * (np.clip(t, 0, None) / T_) ** c
        def lift(a, d):
            ka, kd = min(1, abs(a) / A), min(1, abs(d) / B)
            return up * (ka ** 5 * kd ** 5 if hip else ka ** 4 * .55) + (.10 * up * ka ** 2 * kd ** 2)
        def Y(a, d, t):
            return y + f(t) + lift(a, d)
        g = G if G is not None else (A if not top else 0)
        prof = [(0, 0), (.20, 0), (.235, .062), (.28, .082), (.325, .062)]
        sc = pitch / .36
        def strip(P, t0, t1, u0, flip):
            """P(u, t) ให้จุดผิว; t0 = บน, t1 = ล่าง (ระยะจากชายคา)"""
            L = t0 - t1
            if L < .08:
                return
            n = max(1, int(round(L / row)))
            G_ = []
            for i in range(n):
                for q, o in ((i / n, 0.0), ((i + 1) / n, .038)):
                    t = t0 - L * q
                    G_.append([P(u0 + (x * sc), t) + np.array([0, h + o, 0]) for x, h in prof + [(.36, 0)]])
            s.grid("t", G_, KT, "stone", "body", 0, out=np.mean(np.asarray(G_).reshape(-1, 3), 0) - [0, 3, 0])
            e = P(u0 + .28 * sc, t1)                          # ปลายกระเบื้องกลม
            e2 = P(u0 + .28 * sc, t1 + .2)
            d = e - e2
            d /= np.linalg.norm(d)
            if t1 < .01:
                s.lathe("t", [(.001, .035), (.045, .03), (.062, .0), (.055, -.05)], e + [0, .07, 0], KT3, "stone", "body", 7, ax=d)
        nA = int(round(2 * A / pitch))
        pa = 2 * A / nA
        sc = pa / .36
        for sg in (1, -1):
            if hz is not None and sg != hz:
                continue
            for i in range(nA):
                a = -A + i * pa
                m = abs(a + pa / 2)
                t0 = (B if not top else top)
                if hip and m > g:
                    t0 = min(t0, A - m)
                if cut and sg == cut[0] and cut[1] < a + pa / 2 < cut[2]:
                    pass
                P = lambda u, t: np.array([x0 + u, Y(u, B - t, t), z0 + sg * (B - t)])
                strip(P, t0, 0, a, 0)
            und = [[np.array([x0 + a, Y(a, B - t, t) - .15, z0 + sg * (B - t)]) for a in np.linspace(-A * .995, A * .995, 25)] for t in np.linspace(0.02, T_ if not hip else min(T_, A - g if G is not None else top), 5)] if not (hip and top) else None
            if und:
                s.grid("t", und if not hip else [[np.array([x0 + (a := (A - t) * w), Y(a, B - t, t) - .15, z0 + sg * (B - t)]) for w in np.linspace(-1, 1, 25)] for t in np.linspace(.02, min(T_, A - g), 5)], eave, "wood", "body", 0, out=(x0, y + H * 3, z0))
            else:
                s.grid("t", [[np.array([x0 + (a := (A - t) * w), Y(a, B - t, t) - .15, z0 + sg * (B - t)]) for w in np.linspace(-1, 1, 25)] for t in np.linspace(.02, top, 4)], eave, "wood", "body", 0, out=(x0, y + H * 3, z0))
            s.kbar2([np.array([x0 + a, Y(a, B, 0) - .115, z0 + sg * (B - .03)]) for a in np.linspace(-A, A, 17)], .07, .13, eave)
            if raft:
                n = int(2 * A / .52)
                for i in range(n + 1):
                    a = -A + .12 + (2 * A - .24) * i / n
                    r = min(1.15, B * .4)
                    p0, p1 = np.array([x0 + a, Y(a, B, 0) - .17, z0 + sg * (B - .06)]), np.array([x0 + a, Y(a, B - r, r) - .18, z0 + sg * (B - r)])
                    if not hip or A - abs(a) > .25:
                        s.beam(p0, p1, .085, .10, JW3 if eave != RD else RD)
        if hip:
            nB = int(round(2 * B / pitch))
            pb = 2 * B / nB
            sc = pb / .36
            for e in (1, -1):
                for i in range(nB):
                    d = -B + i * pb
                    m = abs(d + pb / 2)
                    t0 = min(B - m, A - g + .50 if G is not None else top)
                    P = lambda u, t: np.array([x0 + e * (A - t), Y(A - t, u, t), z0 + u])
                    strip(P, t0, 0, d, 1)
                tm = A - g if G is not None else top
                s.grid("t", [[np.array([x0 + e * (A - t), Y(A - t, (B - t) * w, t) - .15, z0 + (B - t) * w]) for w in np.linspace(-1, 1, 17)] for t in np.linspace(.02, tm, 4)], eave, "wood", "body", 0, out=(x0, y + H * 3, z0))
                s.kbar2([np.array([x0 + e * (A - .03), Y(A, d, 0) - .115, z0 + d]) for d in np.linspace(-B, B, 13)], .07, .13, eave)
                if raft:
                    n = int(2 * B / .52)
                    for i in range(1, n):
                        d = -B + 2 * B * i / n
                        r = 1.0
                        if B - abs(d) > .25:
                            s.beam((x0 + e * (A - .06), Y(A, d, 0) - .17, z0 + d), (x0 + e * (A - r), Y(A - r, d, r) - .18, z0 + d), .085, .10, JW3 if eave != RD else RD)
                for sg in (1, -1):                            # สันมุม
                    ts = np.linspace(tm, .04, 9)
                    P = [np.array([x0 + e * (A - t), Y(A - t, B - t, t) + .03, z0 + sg * (B - t)]) for t in ts]
                    P.append(P[-1] + (P[-1] - P[-2]) * .25 + [0, .07, 0])
                    s.kbar(P, .19, .21)
                    d = P[-1] - P[-3]
                    s.oni(P[5] + [0, .06, 0], np.array([d[0], 0, d[2]]) / math.hypot(d[0], d[2]), .75)
        if top:
            return f
        # สันกลางกับสันข้าง
        if ridge:
            k_ = min(1, g / 2.2)
            U = lambda a: (lift(a, 0) if not hip else 0)
            s.kbar([np.array([x0 + a, y + H - .06 + U(a), z0]) for a in np.linspace(-g - .02, g + .02, 15)], .34 * k_, .36)
            R = [np.array([x0 + a, y + H + .14 + .13 * k_ * (abs(a) / g) ** 3 + U(a), z0]) for a in np.linspace(-g - .12, g + .12, 15)]
            s.kbar(R, .28 * k_, .34 * k_)
            for e in (1, -1):
                s.oni(R[0 if e < 0 else -1] + np.array([e * .04, -.12, 0]), np.array([e, 0, 0]), 1.45 * k_)
                for sg in (1, -1):
                    if hz is not None and sg != hz:
                        continue
                    a = e * (g - .42)
                    te = (A - g) * .55 if hip else .55
                    P = [np.array([x0 + a, Y(a, B - t, t) + .05, z0 + sg * (B - t)]) for t in np.linspace(B * .97, te, 9)]
                    s.kbar(P, .19, .20)
                    s.oni(P[-1], np.array([0, 0, sg]), .85 * k_)
        # จั่ว
        for e in (1, -1):
            tb = (A - g) if hip else 0
            gx = x0 + e * (g - (.42 if hip else verge + .55))
            zz = np.linspace(-1, 1, 15)
            w0 = B - tb if hip else B - .25
            base = y + f(tb) - .05 if hip else y + f(.25) - .2
            ps = [(z0 + w * w0, y + f(B - abs(w) * w0) - .12) for w in zz]
            s.grid("t", [[(gx, min(base, b), z) for z, b in ps], [(gx, max(base, b), z) for z, b in ps]], wall, "stone", "body", 0, out=(gx - e, base + .3, z0))
            hh = f(B) - f(tb)
            s.fine = True
            if lat:
                n = int(w0 * 2 / .15)
                for i in range(1, n):
                    z = -w0 + 2 * w0 * i / n
                    h = f(B - abs(z)) - f(tb) - .25
                    if h > .12:
                        s.bx((gx + e * .05, base + h / 2, z0 + z), (.05, h, .05), JW2 if eave != RD else RD2)
            else:
                for q in (.0, .45):
                    zz_ = w0 * (1 - q) * .86
                    s.bx((gx + e * .05, base + hh * q + .1, z0), (.09, .16, zz_ * 2), JW)
                for z in (-w0 * .42, 0, w0 * .42):
                    h = f(B - abs(z)) - f(tb) - .1
                    s.bx((gx + e * .05, base + h / 2, z0 + z), (.09, h, .12), JW)
            s.fine = False
            for sg in (1, -1):                                # ปั้นลม
                P = [np.array([x0 + e * (g + .02), y + f(t) - .16 + (lift(g, B - t) if not hip else 0), z0 + sg * (B - t)]) for t in np.linspace(B, max(tb - .1, 0), 10)]
                s.kbar2(P, .09, .30, eave)
            s.slab([(-.62, .02), (-.50, .13), (-.36, .09), (-.22, .20), (-.05, .17), (.05, .05)], .07, (x0 + e * (g + .07), y + H - .22, z0), JW2 if eave != RD else RD2, "wood", e * math.pi / 2)
            if not hip:                                      # แถวกระเบื้องริมจั่ว
                for sg in (1, -1):
                    P = [np.array([x0 + e * (g - .02), Y(g, B - t, t) + .02, z0 + sg * (B - t)]) for t in np.linspace(B, 0, 9)]
                    s.tube("t", P, .075, KT2, "stone", "body", 7)
        return f

    def kbar2(s, pts, w, h, col):
        """ไม้ตามเส้นโค้ง หน้าตัดสี่เหลี่ยม"""
        P = np.asarray(pts, float)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        G = []
        for p, t in zip(P, T):
            a = np.cross([0, 1, 0], t)
            a /= np.linalg.norm(a)
            n = np.cross(t, a)
            G.append([p + a * x * w + n * y * h for x, y in ((-.5, -.5), (-.5, .5), (.5, .5), (.5, -.5), (-.5, -.5))])
        for k in range(4):
            Q = [[g[k], g[k + 1]] for g in G]
            m = np.mean(np.asarray(Q).reshape(-1, 3), 0)
            s.grid("t", Q, col, "wood", "body", 0, out=m + (P.mean(0) - m) * 1e-3 + (np.mean(np.asarray([[g[(k + 2) % 4], g[(k + 3) % 4]] for g in G]).reshape(-1, 3), 0) - m))
        for g in (G[0], G[-1]):
            s.grid("t", [[g[0], g[3]], [g[1], g[2]]], col, "wood", "body", 0, out=P.mean(0))

    # ---------- ผนัง ----------
    def bay(s, F, u0, u1, y0, y1, kind, W=JW, wall=PL):
        """ช่องผนังหนึ่งช่อง F(u, n) -> (x, z), ry"""
        w, u, ry = u1 - u0, (u0 + u1) / 2, F.ry
        h = y1 - y0
        def B(uu, y, n, ww, hh, d, col=W, k="wood"):
            x, z = F(uu, n)
            s.bx((x, y, z), (ww, hh, d), col, k, ry)
        W2_ = RD2 if W == RD else JW2
        if kind == "open":
            return
        if kind == "plaster":
            B(u, y0 + h / 2, 0, w, h, .08, wall, "stone")
        elif kind == "half":                                    # ล่างไม้ตีเกล็ด บนปูน
            k = h * .46
            B(u, y0 + k + (h - k) / 2, 0, w, h - k, .08, wall, "stone")
            s.bay(F, u0, u1, y0, y0 + k, "clap", W, wall)
            B(u, y0 + k, .05, w, .11, .10)
        elif kind == "clap":
            n = max(2, int(h / .24))
            for i in range(n):
                B(u, y0 + h * (i + .5) / n, .02 + .012 * (i % 2), w, h / n * 1.04, .05, (W, JW3 if W != RD else RD, W)[i % 3])
            s.fine = True
            m = max(2, int(w / .5))
            for i in range(m + 1):
                B(u0 + w * i / m, y0 + h / 2, .07, .055, h, .05, W2_)
            s.fine = False
        elif kind == "plank":
            B(u, y0 + h / 2, .02, w, h, .05, W)
            s.fine = True
            m = max(2, int(w / .26))
            for i in range(m + 1):
                B(u0 + w * i / m, y0 + h / 2, .055, .03, h, .03, W2_)
            for q in (.12, .88):
                B(u, y0 + h * q, .06, w, .09, .05, W2_)
            s.fine = False
        elif kind == "shoji":
            n = max(1, int(round(w / .95)))
            k = h * .30
            B(u, y0 + k + (h - k) / 2, -.01, w, h - k, .03, PP, "cloth")
            B(u, y0 + k / 2, 0, w, k, .05, W)
            for i in range(n + 1):
                B(u0 + w * i / n, y0 + h / 2, .03, .075, h, .06, W2_)
            for yy in (y0 + .04, y0 + k, y1 - .04):
                B(u, yy, .03, w, .075, .06, W2_)
            s.fine = True
            m = n * 5
            for i in range(m):
                if i % 5:
                    B(u0 + w * i / m, y0 + k + (h - k) / 2, .015, .022, h - k, .025, W2_)
            r = max(3, int((h - k) / .26))
            for i in range(1, r):
                B(u, y0 + k + (h - k) * i / r, .015, w, .022, .025, W2_)
            s.fine = False
        elif kind in ("lattice", "slat"):
            k = h * (.34 if kind == "lattice" else .42)
            s.bay(F, u0, u1, y0, y0 + k, "plank" if kind == "lattice" else "clap", W, wall)
            B(u, y0 + k + (h - k) / 2, -.05, w, h - k, .03, "#1b1410")
            for yy in (y0 + k, y1 - .05):
                B(u, yy, .04, w, .10, .10, W2_)
            m = max(3, int(w / .16))
            for i in range(m + 1):
                B(u0 + w * i / m, y0 + k + (h - k) / 2, .02, .05, h - k, .06, W)
            if kind == "lattice":
                r = max(3, int((h - k) / .18))
                s.fine = True
                for i in range(1, r):
                    B(u, y0 + k + (h - k) * i / r, .015, w, .04, .05, W)
                s.fine = False
        elif kind == "door":
            for e in (-1, 1):
                B(u + e * w / 4, y0 + h / 2, .02, w / 2 - .03, h, .07, W)
            s.fine = True
            for i in range(1, 8):
                if i != 4:
                    B(u0 + w * i / 8, y0 + h / 2, .06, .025, h, .02, W2_)
            for q in (.14, .5, .86):
                B(u, y0 + h * q, .07, w * .97, .10, .04, W2_)
            for e in (-1, 1):
                for q in (.14, .5, .86):
                    for t in (.12, .38):
                        x, z = F(u + e * w * t, .10)
                        s.lathe("t", [(.001, .03), (.025, .022), (.035, 0)], (x, y0 + h * q, z), "#26221f", "metal", "body", 6, ax=F.n)
            s.fine = False

    def face(s, cx, cz, ry):
        c, d = math.cos(ry), math.sin(ry)
        def F(u, n):
            return cx + u * c + n * d, cz - u * d + n * c
        F.ry, F.n = ry, np.array([d, 0, c])
        return F

    def walls(s, L, D, y0, y1, sides, W=JW, wall=PL, pr=.13, head=.42, x0=0, z0=0, rail=True, trans="plaster"):
        """สี่ด้าน: sides = [หน้า(+z), ขวา(+x), หลัง, ซ้าย] แต่ละด้านเป็นรายการชนิดช่อง"""
        W2_ = RD2 if W == RD else JW2
        for (cx, cz, ry, w), K in zip(((x0, z0 + D / 2, 0, L), (x0 + L / 2, z0, math.pi / 2, D), (x0, z0 - D / 2, math.pi, L), (x0 - L / 2, z0, -math.pi / 2, D)), sides):
            F = s.face(cx, cz, ry)
            tot = sum(k[1] if isinstance(k, tuple) else 1 for k in K)
            u = -w / 2
            for i, k in enumerate(K):
                k, r = k if isinstance(k, tuple) else (k, 1)
                v = u + w * r / tot
                s.bay(F, u + pr * .6, v - pr * .6, y0 + .1, y1 - head, k, W, wall)
                if head > .2 and trans:
                    s.bay(F, u + pr * .6, v - pr * .6, y1 - head + .06, y1 - .08, trans, W, wall)
                x, z = F(u, .02)
                s.bx((x, (y0 + y1) / 2, z), (pr * 2, y1 - y0, pr * 2), W, "wood", ry)
                u = v
            for yy, hh, d in ((y0 + .06, .17, .24), (y1 - head, .16, .22), (y1 - .05, .22, .28)):
                x, z = F(0, .03)
                s.bx((x, yy, z), (w + (.56 if abs(math.sin(ry)) < .5 else -.1), hh - (0 if abs(math.sin(ry)) < .5 else .012), d), W2_ if yy < y1 - .1 else W, "wood", ry)

    def blocks(s, x0, x1, z0, z1, y0, y1, col=SG, seed=1, step=.72):
        """ฐานหินก่อเป็นก้อน"""
        R = random.Random(seed)
        s.bx(((x0 + x1) / 2, (y0 + y1) / 2 - .02, (z0 + z1) / 2), (x1 - x0 - .06, y1 - y0, z1 - z0 - .06), SG2, "stone")
        n = max(1, int(round((y1 - y0) / .34)))
        for r in range(n):
            a, b = y0 + (y1 - y0) * r / n, y0 + (y1 - y0) * (r + 1) / n
            for (p, q, fx) in ((x0, x1, lambda u: (u, z1)), (x0, x1, lambda u: (u, z0)), (z0, z1, lambda u: (x1, u)), (z0, z1, lambda u: (x0, u))):
                L = q - p
                m = max(1, int(L / step))
                off = .5 if r % 2 else 0
                for i in range(m + (1 if off else 0)):
                    u0, u1 = max(p, p + L * (i - off) / m), min(q, p + L * (i + 1 - off) / m)
                    if u1 - u0 < .08:
                        continue
                    x, z = fx((u0 + u1) / 2)
                    al = p == x0 and q == x1 and z in (z0, z1)
                    if not al:
                        u0, u1 = max(u0, p + .09), min(u1, q - .09)
                        x, z = fx((u0 + u1) / 2)
                    c = srgb(col) * R.uniform(.86, 1.10)
                    s.bx((x, (a + b) / 2, z), ((u1 - u0 - .025), b - a - .02, .16) if al else (.16, b - a - .02, (u1 - u0 - .025)), c, "stone")

    def kouran(s, a, b, y, h=.72, col=JW, gap=1.25, ends=(1, 1)):
        """ราวระเบียงไม้ซ้อนสามแนว ปลายเสาหัวบัว"""
        a, b = np.array([a[0], y, a[1]], float), np.array([b[0], y, b[1]], float)
        L = np.linalg.norm(b - a)
        t = (b - a) / L
        for q, w in ((.10, .09), (.46, .07), (1.0, .10)):
            s.beam(a + [0, h * q, 0] - t * (.18 if q == 1 else 0), b + [0, h * q, 0] + t * (.18 if q == 1 else 0), w, w, col)
        n = max(1, int(round(L / gap)))
        for i in range(n + 1):
            p = a + t * L * i / n
            e = (i == 0 and ends[0]) or (i == n and ends[1])
            s.bx(p + [0, h * (.55 if e else .5), 0], (.13 if e else .08, h * (1.22 if e else 1), .13 if e else .08), col)
            if e:
                s.lathe("t", [(.07, 0), (.085, .03), (.06, .06), (.085, .12), (.06, .19), (.002, .25)], p + [0, h * 1.14, 0], "#2e2b29", "metal", "body", 8)

    def deckj(s, x0, x1, z0, z1, y, col=JW3, along="x", posts=True, y0=0, stone=True):
        """พื้นระเบียงไม้ แผ่นกระดานขวาง"""
        L = (x1 - x0) if along == "x" else (z1 - z0)
        n = max(1, int(L / .42))
        R = random.Random(int(L * 10))
        for i in range(n):
            a, b = i / n, (i + 1) / n
            c = srgb(col) * R.uniform(.86, 1.08)
            if along == "x":
                s.bx((x0 + L * (a + b) / 2, y - .04, (z0 + z1) / 2), (L / n - .018, .08, z1 - z0), c)
            else:
                s.bx(((x0 + x1) / 2, y - .04, z0 + L * (a + b) / 2), (x1 - x0, .08, L / n - .018), c)
        for z in (z0 + .1, z1 - .1):
            s.bx(((x0 + x1) / 2, y - .18, z), (x1 - x0, .20, .14), JW2)
        for x in (x0 + .1, x1 - .1):
            s.bx((x, y - .18, (z0 + z1) / 2), (.14, .20, z1 - z0), JW2)
        if posts:
            nx, nz = max(1, int(round((x1 - x0) / 1.9))), max(1, int(round((z1 - z0) / 1.9)))
            for i in range(nx + 1):
                for j in range(nz + 1):
                    if 0 < i < nx and 0 < j < nz:
                        continue
                    x, z = x0 + .1 + (x1 - x0 - .2) * i / nx, z0 + .1 + (z1 - z0 - .2) * j / nz
                    s.bx((x, (y0 + y) / 2 - .1, z), (.15, y - y0 - .1, .15), JW)
                    if stone:
                        s.bx((x, y0 + .05, z), (.30, .14, .30), SG, "stone")

    def stairj(s, xc, z0, y0, y1, w, run, n=5, col=JW3, stone=False):
        """บันไดลงทาง +z จาก z0"""
        for i in range(n):
            y = y1 - (y1 - y0) * (i + 1) / (n + 1)
            z = z0 + run * (i + .5) / n
            if stone:
                s.bx((xc, (y0 + y) / 2, z), (w, y - y0, run / n + .02), srgb(SG) * (1.04 - .04 * (i % 2)), "stone")
            else:
                s.bx((xc, y - .04, z), (w, .09, run / n + .05), col)
                s.bx((xc, y - .15, z - run / n / 2), (w, .16, .03), JW2)
        if not stone:
            for e in (-1, 1):
                s.beam((xc + e * w / 2, y1 - .16, z0), (xc + e * w / 2, y0 + .06, z0 + run), .09, .30, JW)

    def kumi(s, x, y, z, ry=0, k=1.0, col=JW):
        """บัวหัวเสา แขนนางไม้ซ้อน"""
        s.bx((x, y, z), (.30 * k, .14 * k, .30 * k), col, "wood", ry)
        s.bx((x, y + .13 * k, z), (.95 * k, .12 * k, .13 * k), col, "wood", ry)
        s.bx((x, y + .13 * k, z), (.13 * k, .12 * k, .80 * k), col, "wood", ry)
        c, d = math.cos(ry), math.sin(ry)
        for e in (-.38, 0, .38):
            s.bx((x + e * k * c, y + .25 * k, z - e * k * d), (.19 * k, .11 * k, .19 * k), col, "wood", ry)


def j_shrine():
    s = Jp("jshrine")
    s.blocks(-4.3, 4.3, -3.6, 3.6, -.3, .22, seed=2)
    s.blocks(-1.9, 1.9, 3.6, 5.5, -.3, .20, seed=3)
    s.deckj(-3.5, 3.5, -2.9, 2.9, 1.15, posts=True, y0=.2)
    s.walls(5.0, 4.0, 1.15, 3.9, [["lattice", ("open", 1.05), "lattice"], ["plank", "plank"], ["plank", "plank", "plank"], ["plank", "plank"]], W=RD, wall=RD, trans="plank")
    s.bx((0, 2.4, -.2), (1.9, 2.4, .05), "#17100c", "wood")
    s.bx((0, 1.55, 1.2), (1.1, .7, .5), JW2)
    for e in (-1, 1):                                          # บานประตูเปิด
        F = s.face(e * 1.25, 2.25, -e * .45)
        s.bay(F, -.42, .42, 1.25, 3.4, "lattice", RD)
    for a, b in (((-3.4, 2.8), (-1.25, 2.8)), ((1.25, 2.8), (3.4, 2.8)), ((-3.4, -2.8), (3.4, -2.8)), ((-3.4, -2.8), (-3.4, 2.8)), ((3.4, -2.8), (3.4, 2.8))):
        s.kouran(a, b, 1.15, .62, RD)
    s.stairj(0, 2.9, .2, 1.15, 2.4, 1.6, 5)
    for e in (-1, 1):
        s.kouran_slope = None
        s.beam((e * 1.25, 1.85, 2.8), (e * 1.25, .95, 4.4), .09, .09, RD)
        s.beam((e * 1.25, 1.5, 2.8), (e * 1.25, .6, 4.4), .07, .07, RD)
        s.bx((e * 1.25, .65, 4.42), (.13, .95, .13), RD)
        s.lathe("t", [(.07, 0), (.085, .03), (.06, .06), (.085, .12), (.06, .19), (.002, .25)], (e * 1.25, 1.12, 4.42), "#2e2b29", "metal", "body", 8)
        s.bx((e * 1.62, 2.0, 4.85), (.26, 3.7, .26), RD)          # เสามุข
        s.bx((e * 1.62, .28, 4.85), (.46, .22, .46), SG, "stone")
        s.kumi(e * 1.62, 3.82, 4.85, 0, .9, RD)
        s.beam((e * 1.62, 3.55, 4.85), (e * 1.62, 3.75, 2.2), .15, .22, RD)
    s.bx((0, 3.45, 4.85), (4.1, .30, .20), RD)
    s.slab([(-.18, .3), (-.05, .55), (.12, .35), (.2, .05)], .10, (0, 3.85, 4.9), RD2, "wood")
    for e in (-1, 1):
        for x in (-2.5, 0, 2.5):
            s.kumi(x, 3.95, e * 2.05, 0, .8, RD)
    s.roof(4.2, 3.55, 2.75, 4.05, G=2.75, up=.55, eave=RD, wall=RD, lat=True)
    A, B = 2.35, 0                                              # ชายคามุขต่อออกมา
    pn = int(2 * A / .34)
    for i in range(pn):
        a = -A + 2 * A * i / pn
        G = []
        for k in range(4):
            for q, o in ((k / 4, 0), ((k + 1) / 4, .038)):
                z = 2.6 + 3.2 * q
                yy = 4.05 + 2.75 * ((3.55 - 2.6) / 3.55) ** 1.42 * (1 - q) ** 1.25 - .28 * q + .12 + .10 * abs(a / A) ** 3
                w = 2 * A / pn
                G.append([(a + x / .36 * w, yy + h + o, z) for x, h in ((0, 0), (.2, 0), (.235, .062), (.28, .082), (.325, .062), (.36, 0))])
        s.grid("t", G, KT, "stone", "body", 0, out=(a, 0, 4))
        s.lathe("t", [(.001, .035), (.045, .03), (.062, 0), (.055, -.05)], (a + .26, G[-1][0][1] + .05, 5.8), KT3, "stone", "body", 7, ax=(0, -.2, 1))
    s.grid("t", [[(x, 4.05 + 2.75 * ((.95) / 3.55) ** 1.42 * (1 - q) ** 1.25 - .28 * q + .03, 2.6 + 3.18 * q) for x in (-A, A)] for q in np.linspace(0, 1, 6)], RD, "wood", "body", 0, out=(0, 9, 4))
    s.bx((0, 3.80, 5.74), (A * 2, .14, .08), RD)
    for i in range(10):
        x = -A + .15 + (2 * A - .3) * i / 9
        s.beam((x, 3.76, 5.7), (x, 4.0, 4.5), .08, .09, RD)
    for e in (-1, 1):
        s.kbar([np.array([e * (A + .02), 4.05 + 2.75 * (.95 / 3.55) ** 1.42 * (1 - q) ** 1.25 - .28 * q + .18, 2.6 + 3.2 * q]) for q in np.linspace(0, 1, 7)], .15, .15)
    return s


def j_torii():
    s = Jp("jtorii")
    C = "#b23c22"
    for e in (-1, 1):
        s.tube("t", [(e * 2.12, .0, 0), (e * 2.0, 2.2, 0), (e * 1.86, 4.5, 0)], [.24, .22, .20], C, "wood", "body", 16)
        s.lathe("t", [(.29, -.35), (.30, .62), (.27, .72), (.22, .74)], (e * 2.12, 0, 0), "#4a4a46", "stone", "body", 16)
        s.lathe("t", [(.22, 0), (.29, .04), (.29, .16), (.22, .18)], (e * 1.86, 4.42, 0), C, "wood", "body", 16)
        for d in (-1, 1):
            s.bx((e * 1.92 + d * .27, 3.72, 0), (.18, .10, .30), C, rz=d * .15)
    s.bx((0, 3.5, 0), (5.7, .36, .22), C)
    s.bx((0, 4.05, 0), (.34, .74, .16), C)
    cv = lambda x, y: y + .42 * (abs(x) / 3.3) ** 2.2
    X = np.linspace(-1, 1, 15)
    s.kbar2([np.array([x * 2.95, cv(x * 2.95, 4.74), 0]) for x in X], .30, .30, C)
    s.kbar2([np.array([x * 3.15, cv(x * 3.15, 5.02), 0]) for x in X], .40, .26, C)
    for e in (1, -1):
        s.grid("t", [[(x * 3.42, cv(x * 3.42, 5.30 - .16 * q), e * .42 * q) for x in X] for q in (0, .5, 1)], "#33312f", "wood", "body", 0, out=(0, 0, 0))
        s.fine = True
        for i in range(27):
            x = -3.36 + i * 6.72 / 26
            s.beam((x, cv(x, 5.315), 0), (x, cv(x, 5.155), e * .42), .022, .03, "#26241f")
        s.fine = False
    s.grid("t", [[(x * 3.42, cv(x * 3.42, 5.13), z) for x in X] for z in (-.42, .42)], C, "wood", "body", 0, out=(0, 9, 0))
    s.kbar2([np.array([x * 3.45, cv(x * 3.45, 5.35), 0]) for x in X], .13, .13, "#33312f")
    s.bx((0, 4.05, .11), (.52, .66, .06), "#2e2a27")
    s.bx((0, 4.05, .145), (.40, .54, .02), "#b08a3a", "gold")
    # เชือกฟางกับกระดาษ
    P = [(x * 1.85, 3.18 - .30 * (1 - x * x) , .02) for x in np.linspace(-1, 1, 19)]
    s.tube("t", P, [.045 + .03 * (1 - abs(x)) for x in np.linspace(-1, 1, 19)], "#c9ae72", "straw", "body", 8, twist=.5)
    for x in (-1.1, -.4, .4, 1.1):
        y = 3.18 - .30 * (1 - (x / 1.85) ** 2)
        for k in range(3):
            s.grid("t", [[(x - .06 + .05 * (k % 2) + u * .11, y - .05 - k * .15 - v * .16, .05 + .02 * u) for u in (0, 1)] for v in (0, 1)], "#f0ebdf", "cloth", "body", .004, out=(x, y, -1))
    return s


def j_house():
    s = Jp("jhouse")
    s.blocks(-6.0, 6.0, -4.2, 5.2, -.3, .28, seed=5)
    L, D = 10.4, 7.0
    s.walls(L, D, .28, 3.25, [[("half", .8), ("slat", .8), ("shoji", 1.5), ("half", 1.1), ("door", 1.4), ("slat", .9)], ["clap", ("door", .55), "slat", "clap"], ["clap", "slat", "clap", "clap", "slat"], ["clap", "slat", "clap"]], head=.34, z0=-.3)
    s.walls(L, D, 3.25, 6.0, [["half", ("slat", 1.2), ("plank", .7), "half", ("slat", 1.2), ("plank", .7), "half"], ["half", "half", "half"], ["half", "slat", "half", "half"], ["half", "half", "half"]], head=.10, trans=None, z0=-.3)
    # ชายคาชั้นล่าง
    n = int(11.6 / .34)
    w = 11.6 / n
    yy = lambda q: 3.95 - .95 * q ** .92
    for i in range(n):
        a = -5.8 + i * w
        G = []
        for k in range(4):
            for q, o in ((k / 4, 0), ((k + 1) / 4, .038)):
                G.append([(a + x / .36 * w, yy(q) + h + o, 3.2 + 2.15 * q) for x, h in ((0, 0), (.2, 0), (.235, .062), (.28, .082), (.325, .062), (.36, 0))])
        s.grid("t", G, KT, "stone", "body", 0, out=(a, 0, 4))
        s.lathe("t", [(.001, .035), (.045, .03), (.062, 0), (.055, -.05)], (a + .28 / .36 * w, yy(1) + .10, 5.35), KT3, "stone", "body", 7, ax=(0, -.3, 1))
    s.grid("t", [[(x, yy(q) - .07, 3.2 + 2.13 * q) for x in (-5.8, 5.8)] for q in (0, .5, 1)], JW, "wood", "body", 0, out=(0, 9, 4))
    s.bx((0, 2.93, 5.28), (11.6, .13, .08), JW)
    s.kbar([np.array([x, 3.97, 3.3]) for x in (-5.8, 0, 5.8)], .18, .20)
    for e in (-1, 1):
        s.kbar([np.array([e * 5.75, yy(q) + .06, 3.2 + 2.15 * q]) for q in np.linspace(0, 1, 5)], .16, .15)
        s.oni((e * 5.75, 3.08, 5.3), np.array([0, 0, 1.]), .7)
    for i in range(23):
        x = -5.6 + 11.2 * i / 22
        s.beam((x, 2.90, 5.25), (x, 3.60, 3.6), .08, .10, JW3)
    for x in (-5.4, -1.8, 1.8, 5.4):
        s.bx((x, 1.6, 4.75), (.20, 2.75, .20), JW)
        s.bx((x, .30, 4.75), (.34, .12, .34), SG, "stone")
    s.bx((0, 2.92, 4.75), (11.0, .20, .16), JW2)
    # กันสาดหน้าต่าง
    for x in (-2.7, 1.45):
        s.bx((x, 5.55, 3.50), (1.7, .05, .62), JW2, rx=-.38)
        for i in range(6):
            s.beam((x - .8 + i * .32, 5.69, 3.24), (x - .8 + i * .32, 5.45, 3.80), .03, .05, JW)
    s.bx((5.55, 2.62, -1.2), (.7, .05, 1.7), JW2, rz=.38)
    s.roof(6.1, 4.55, 2.75, 5.85, up=.10, z0=-.3, c=1.12, pitch=.38, row=.78)
    return s


def j_gate():
    """ประตูใหญ่ ช่องผ่านกว้าง 3.6 หน้าอยู่ +z ป้อมยามด้านขวา"""
    s = Jp("jgate")
    s.blocks(-5.2, 6.2, -2.9, 2.9, -.3, .24, seed=8)
    for e in (-1, 1):
        s.bx((e * 2.1, 2.2, .3), (.46, 4.0, .52), JW)
        s.bx((e * 2.1, 2.2, -1.9), (.34, 4.0, .34), JW)
        s.bx((e * 2.1, .42, .3), (.52, .40, .58), "#2b2826", "metal")
        s.bx((e * 2.1, 3.0, .3), (.50, .12, .56), "#2b2826", "metal")
        s.beam((e * 2.1, 3.4, .3), (e * 2.1, 3.4, -1.9), .18, .26, JW2)
        F = s.face(e * 1.85, -.75, e * math.pi / 2)              # บานประตูเปิดเข้าใน
        s.bay(F, -.95, .95, .30, 3.35, "door")
    s.bx((-4.6, 2.2, .3), (.42, 4.0, .46), JW)
    F = s.face(-3.35, .3, 0)
    s.bay(F, -1.0, 1.0, .28, 2.5, "door")
    s.bay(F, -1.0, 1.0, 2.6, 3.9, "plank")
    s.bx((0, 3.85, .3), (10.4, .52, .46), JW)
    s.bx((0, 4.25, .3), (10.8, .20, .30), JW2)
    for x in (-4.2, -2.1, 0, 2.1, 4.2):
        s.beam((x, 4.12, 1.75), (x, 4.12, -2.3), .22, .28, JW)
        s.kumi(x, 4.28, .3, 0, .9)
    # ป้อมยาม
    s.walls(3.1, 3.4, .24, 4.2, [["slat"], ["slat", "slat"], ["plank"], ["plank", "plank"]], x0=4.35, z0=.35, head=1.75, trans="slat")
    n = 9
    for i in range(n):
        x = 2.55 + 3.6 * i / (n - 1)
        s.beam((x, 2.78, 2.05), (x, 2.42, 2.75), .05, .06, JW3)
    s.bx((4.35, 2.60, 2.42), (3.9, .05, .82), JW2, rx=-.47)
    s.bx((6.28, 2.60, .5), (.82, .05, 3.9), JW2, rz=-.47)
    s.roof(6.3, 3.5, 2.65, 4.35, G=4.7, up=.55, lat=True, x0=.35, z0=-.1, pitch=.36, row=.75)
    s.stairj(0, 2.9, -.1, .24, 4.0, .8, 2, stone=True)
    for e in (-1, 1):
        s.bx((e * 2.15, .10, 3.25), (.28, .42, 1.0), SG, "stone", rx=.12)
    s.fine = True
    for x in (-1.0, 0, 1.0):                                     # ผ้าม่านตราวงกลม
        s.grid("t", [[(x - .48 + u * .96, 3.55 - v * .75, .34 + .03 * math.sin(u * 6 + x) * v) for u in np.linspace(0, 1, 7)] for v in np.linspace(0, 1, 5)], "#2a3350", "cloth", "body", .006, out=(x, 3.2, -2))
        s.lathe("t", [(.001, .012), (.20, .012), (.21, 0)], (x, 3.15, .375), "#e8e0cc", "cloth", "body", 18, ax=(0, 0, 1))
    s.fine = False
    return s


def _karahafu(s, W, z0, z1, y, h):
    """หลังคามุขหน้าจั่วโค้งลอน"""
    pf = lambda q: y + h * (.5 + .5 * math.cos(math.pi * min(1, abs(q) * 1.16))) + .20 * max(0, abs(q) - .80) / .2 * .8
    Q = np.linspace(-1, 1, 29)
    n = int((z1 - z0) / .34)
    for i in range(n):
        a = z0 + (z1 - z0) * i / n
        w = (z1 - z0) / n
        G = [[(q * W, pf(q) + hh, a + x / .36 * w) for q in Q] for x, hh in ((0, 0), (.2, 0), (.235, .062), (.28, .082), (.325, .062), (.36, 0))]
        s.grid("t", G, KT, "stone", "body", 0, out=(0, y - 9, a))
    s.grid("t", [[(q * W * .99, pf(q) - .09, z) for q in Q] for z in (z0, z1 - .05)], JW, "wood", "body", 0, out=(0, y + 30, (z0 + z1) / 2))
    s.kbar2([np.array([q * W, pf(q) - .14, z1 - .02]) for q in Q], .11, .34, JW)
    s.tube("t", [(q * W, pf(q) + .07, z1 + .02) for q in Q], .085, KT2, "stone", "body", 7)
    for q in np.linspace(-.94, .94, 13):
        s.lathe("t", [(.001, .05), (.06, .045), (.078, 0), (.07, -.1)], (q * W, pf(q) + .10, z1 + .05), KT3, "stone", "body", 8, ax=(0, 0, 1))
    s.kbar([np.array([0, pf(0) + .04 + .10 * k ** 2, z0 + (z1 - z0) * k]) for k in np.linspace(0, 1, 6)], .24, .30)
    s.oni((0, pf(0) + .14, z1 + .08), np.array([0, 0, 1.]), 1.2)
    s.slab([(-.55, .02), (-.42, .20), (-.28, .14), (-.14, .42), (0, .36), (.08, .10)], .09, (0, y + h - .20, z1 + .06), JW2, "wood")
    return pf


def j_hall():
    s = Jp("jhall")
    s.blocks(-8.6, 8.6, -5.6, 6.2, -.3, .36, seed=11)
    s.blocks(-2.6, 2.6, 6.2, 8.9, -.3, .34, seed=12)
    s.stairj(0, 8.9, -.1, .34, 3.4, .8, 2, stone=True)
    s.deckj(-7.9, 7.9, 4.0, 5.5, 1.15, along="x", y0=.35)
    s.deckj(6.4, 7.9, -4.9, 4.0, 1.15, along="z", y0=.35)
    s.deckj(-7.9, -6.4, -4.9, 4.0, 1.15, along="z", y0=.35)
    s.walls(12.8, 8.8, 1.15, 4.15, [["shoji", "shoji", ("lattice", .8), ("door", 1.1), ("lattice", .8), "shoji", "shoji"], ["shoji", "slat", "half", "half"], ["half"] * 6, ["shoji", "slat", "half", "half"]], z0=-.4, head=.55)
    s.stairj(0, 5.5, .35, 1.15, 3.0, 1.6, 4)
    for a, b in (((-7.8, 5.4), (-1.65, 5.4)), ((1.65, 5.4), (7.8, 5.4)), ((7.8, 5.4), (7.8, -4.8)), ((-7.8, 5.4), (-7.8, -4.8))):
        s.kouran(a, b, 1.15, .62)
    for e in (-1, 1):
        s.beam((e * 1.65, 1.80, 5.4), (e * 1.65, 1.02, 7.0), .09, .09, JW)
        s.beam((e * 1.65, 1.45, 5.4), (e * 1.65, .68, 7.0), .07, .07, JW)
        s.bx((e * 1.65, .80, 7.02), (.13, .95, .13), JW)
        s.bx((e * 2.1, 2.1, 8.2), (.34, 3.5, .34), JW)
        s.bx((e * 2.1, .44, 8.2), (.56, .22, .56), SG, "stone")
        s.kumi(e * 2.1, 3.85, 8.2, 0, 1.0)
        s.beam((e * 2.1, 3.6, 8.2), (e * 2.1, 3.7, 4.0), .18, .26, JW)
    s.bx((0, 3.45, 8.2), (5.2, .36, .26), JW)
    s.slab([(-.05, 1.1), (.12, .95), (.30, .45), (.42, .08)], .12, (0, 3.68, 8.22), JW2, "wood")
    for x in (-6.4, -3.2, 0, 3.2, 6.4):
        s.kumi(x, 4.2, 4.05, 0, .85)
    s.roof(8.9, 6.5, 4.1, 4.35, G=6.1, up=.75, lat=True, z0=-.4, pitch=.40, row=.86)
    _karahafu(s, 3.35, 4.9, 9.4, 4.02, 1.05)
    return s


def j_mansion():
    s = Jp("jmansion")
    s.blocks(-9.8, 9.8, -7.4, 7.4, -.3, .42, seed=15)
    for sx, w in ((0, 4.4),):
        s.stairj(sx, 7.4, -.1, .42, w, .9, 2, stone=True)
    s.deckj(-9.0, 9.0, 4.9, 6.5, 1.2, along="x", y0=.4)
    s.deckj(7.4, 9.0, -6.4, 4.9, 1.2, along="z", y0=.4)
    s.deckj(-9.0, -7.4, -6.4, 4.9, 1.2, along="z", y0=.4)
    s.walls(14.8, 10.2, 1.2, 4.0, [["plank", "shoji", ("lattice", .8), "shoji", ("door", 1.2), "shoji", ("lattice", .8), "shoji", "plank"], ["shoji", "door", "shoji", "plaster"], ["half"] * 7, ["shoji", "door", "shoji", "plaster"]], z0=-.2, head=.5)
    s.stairj(0, 6.5, .42, 1.2, 3.6, 1.3, 4)
    for a, b in (((-8.9, 6.4), (-1.9, 6.4)), ((1.9, 6.4), (8.9, 6.4)), ((8.9, 6.4), (8.9, -6.3)), ((-8.9, 6.4), (-8.9, -6.3))):
        s.kouran(a, b, 1.2, .62)
    for x in (-8.7, -5.2, -1.9, 1.9, 5.2, 8.7):
        s.bx((x, 2.6, 6.2), (.22, 2.8, .22), JW)
    for z in (-6.0, -3, 0, 3):
        for e in (-1, 1):
            s.bx((e * 8.7, 2.6, z), (.22, 2.8, .22), JW)
    s.bx((0, 3.92, 6.2), (17.7, .24, .20), JW2)
    s.roof(10.6, 8.1, 1.75, 3.95, top=3.4, up=.65, c=1.18, pitch=.42, row=.86)
    s.walls(13.2, 8.6, 5.55, 7.45, [["half", "slat", "half", "slat", "slat", "half", "slat", "half"], ["plaster", "slat", "plaster"], ["plaster"] * 6, ["plaster", "slat", "plaster"]], head=.45)
    for x in (-6.6, -3.3, 0, 3.3, 6.6):
        for e in (1, -1):
            s.kumi(x, 7.45, e * 4.4, 0, .8)
    s.roof(8.8, 6.3, 4.0, 7.55, G=6.0, up=.75, pitch=.42, row=.9)
    return s


def j_long():
    s = Jp("jlong")
    s.blocks(-9.6, 9.6, -3.5, 3.7, -.3, .22, seed=21)
    s.walls(18.0, 5.4, .22, 2.95, [["half", "slat", "shoji", ("plank", 1.2), ("slat", .8), ("shoji", .7), ("door", .9), "slat", "half"], ["half", "half", "half"], ["half", "clap", "half", "clap", "half", "clap", "half"], ["half", "half", "half"]], head=.36)
    s.roof(10.2, 4.0, 2.35, 2.95, up=.42, c=1.22, pitch=.38, row=.78)
    return s


def j_shop():
    """ร้านริมน้ำยกพื้น พื้นไม้อยู่ที่ y = 1"""
    s = Jp("jshop")
    s.deckj(-5.0, 5.0, -3.6, 5.2, 1.0, along="x", y0=-2.2, stone=False)
    s.walls(7.4, 5.4, 1.0, 3.7, [["lattice", ("open", .95), ("shoji", .7), ("slat", .8), ("half", .9)], ["slat", "clap", "plank"], ["clap", "slat", "clap"], ["plank", "slat", "plank"]], z0=-.6, head=.34)
    s.bx((-1.2, 2.3, -.6), (2.2, 2.5, .05), "#1a120d")
    s.bx((-1.3, 1.35, 1.0), (1.3, .7, .5), JW3)
    s.roof(4.75, 3.75, 2.4, 3.65, up=.10, z0=-.6, c=1.15)
    # ผ้าใบกันแดด
    G = [[(-4.1 + u * 4.0, 3.55 - .85 * v - .16 * math.sin(v * math.pi) - .05 * math.sin(u * math.pi) * v, 2.2 + 2.6 * v) for u in np.linspace(0, 1, 13)] for v in np.linspace(0, 1, 9)]
    s.grid("t", G, "#cbbd98", "cloth", "body", .012, out=(-2, 0, 3))
    s.grid("t", [[p for p in G[-1]], [(p[0], p[1] - .24 - .05 * math.sin(i * 1.9), p[2] + .03) for i, p in enumerate(G[-1])]], "#c2b38c", "cloth", "body", .012, out=(-2, 2, 0))
    for x in (-4.15, -.05):
        s.tube("t", [(x, .95, 5.0), (x, 3.1, 4.82)], .045, JW, "wood", "body", 7)
    s.bx((2.0, 3.05, 2.55), (1.6, .05, .75), JW2, rx=-.4)
    s.bx((4.1, 3.0, -.4), (.8, .05, 3.4), JW2, rz=.4)
    s.bx((4.05, 1.95, -.4), (.6, .07, 3.0), JW3)
    for x in (-5, -1.7, 1.7, 5):                                  # หัวเสาระเบียง
        s.bx((x * .98, 1.25, 5.1), (.20, .7, .20), JW)
    s.barrel(3.2, 4.0, .30, .66, 1.0)
    s.barrel(3.9, 4.2, .26, .58, 1.0)
    s.jar(2.4, 4.3, .24, 1.0)
    return s


def j_shed():
    s = Jp("jshed")
    s.deckj(-3.9, 3.9, -2.9, 2.9, .5, along="x", y0=-.2, stone=False)
    for x in (-3.5, 0, 3.5):
        for z in (-2.5, 2.5):
            s.bx((x, 1.85, z), (.26, 2.8, .26), JW)
            for e in (-1, 1):
                if abs(x + e * .8) < 3.6:
                    s.beam((x, 2.35, z), (x + e * .75, 3.12, z), .10, .12, JW3)
    for z in (-2.5, 2.5):
        s.bx((0, 3.2, z), (7.6, .24, .22), JW)
    for x in (-3.5, 0, 3.5):
        s.bx((x, 3.32, 0), (.22, .24, 5.6), JW)
        s.bx((x, 3.95, 0), (.18, 1.1, .18), JW)
    H, W, L = 1.75, 3.5, 8.6
    R = random.Random(6)
    for sg in (1, -1):
        for k in range(6):                                       # ฟางซ้อนชั้น
            q0, q1 = k / 6, (k + 1.35) / 6
            col = srgb("#7d684a") * R.uniform(.88, 1.08)
            X = np.linspace(-L / 2, L / 2, 44)
            top = [(x, 3.3 + H * (1 - q0) + .14, sg * W * q0) for x in X]
            bot = [(x, 3.3 + H * (1 - q1) + .20 + R.uniform(-.04, .02), sg * (W * q1 + R.uniform(-.03, .07))) for x in X]
            low = [(p[0], p[1] - .12, p[2] - sg * .02) for p in bot]
            s.grid("t", [top, bot, low], col, "straw", "body", 0, out=(0, 0, 0))
        s.grid("t", [[(x, 3.3 + H * (1 - q) + .02, sg * W * q) for x in (-L / 2, L / 2)] for q in (0, 1.02)], "#5f4c33", "straw", "body", 0, out=(0, 9, 0))
        for i in range(9):
            x = -4.0 + i
            s.beam((x, 3.3 + H, 0), (x, 3.25, sg * W * .99), .08, .10, JW3)
        for i in range(5):
            x = -3.4 + i * 1.7
            s.tube("t", [(x, 3.3 + H + .30, -sg * .12), (x, 3.3 + H * .80 + .32, sg * W * .20)], .045, JW, "wood", "body", 6)
    s.bx((0, 3.3 + H + .26, 0), (L + .3, .24, .16), JW2)
    return s


def j_wall():
    """กำแพงยาว 4 เมตร หลังคากระเบื้อง"""
    s = Jp("jwall")
    s.blocks(-2, 2, -.30, .30, -.35, .42, seed=31, step=.62)
    for sg in (1, -1):
        F = s.face(0, sg * .11, 0 if sg > 0 else math.pi)
        for i in range(3):
            u = -2 + 4 * i / 3
            s.bay(F, u + .07, u + 4 / 3 - .07, .44, 1.18, "clap")
            s.bay(F, u + .07, u + 4 / 3 - .07, 1.22, 2.08, "plaster")
    for i in range(4):
        s.bx((-2 + 4 * i / 3, 1.25, 0), (.14, 1.7, .40), JW)
    for y in (.46, 1.20, 2.10):
        s.bx((0, y, 0), (4, .10, .40), JW2)
    n = 12
    w = 4 / n
    for sg in (1, -1):
        for i in range(n):
            a = -2 + i * w
            G = [[(a + x / .36 * w, 2.58 - .42 * q + h + o, sg * .62 * q) for x, h in ((0, 0), (.2, 0), (.235, .062), (.28, .082), (.325, .062), (.36, 0))] for q, o in ((0, 0), (.5, .03), (.5, 0), (1, .03))]
            s.grid("t", G, KT, "stone", "body", 0, out=(a, 0, 0))
            s.lathe("t", [(.001, .03), (.045, .025), (.06, 0)], (a + .26, 2.23, sg * .63), KT3, "stone", "body", 6, ax=(0, -.4, sg))
        s.grid("t", [[(x, 2.52 - .42 * q, sg * .60 * q) for x in (-2, 2)] for q in (0, 1)], JW, "wood", "body", 0, out=(0, 9, 0))
    s.kbar([np.array([x, 2.60, 0]) for x in (-2, 0, 2)], .20, .20)
    return s


def j_wallend():
    s = Jp("jwallend")
    s.blocks(-.42, .42, -.42, .42, -.35, .46, seed=33)
    s.bx((0, 1.45, 0), (.52, 2.0, .52), PL, "stone")
    for a in (-1, 1):
        for b in (-1, 1):
            s.bx((a * .25, 1.45, b * .25), (.14, 2.05, .14), JW)
    for y in (.5, 1.2, 2.35):
        s.bx((0, y, 0), (.68, .12, .68), JW2)
    s.roof(.95, .95, .62, 2.45, G=.12, up=.10, ridge=False, raft=False, pitch=.30, row=.45)
    s.lathe("t", [(.14, 0), (.17, .06), (.09, .12), (.14, .20), (.09, .30), (.002, .40)], (0, 3.05, 0), KT2, "stone", "body", 10)
    return s


def j_lantern():
    """โคมหิน"""
    s = Jp("jlantern")
    q = lambda P, n=6, y=0, c=SG: s.lathe("t", P, (0, y, 0), c, "stone", "body", n)
    q([(.42, -.2), (.42, .10), (.36, .18), (.20, .24)])
    q([(.15, .22), (.125, .5), (.15, .62), (.17, .66), (.15, .70), (.125, .82), (.15, 1.12)], 12)
    q([(.15, 1.10), (.36, 1.24), (.38, 1.34), (.30, 1.36)])
    for a in range(6):
        t = a * math.tau / 6
        s.bx((.23 * math.cos(t), 1.53, .23 * math.sin(t)), (.07, .36, .07), SG, "stone", -t)
    q([(.30, 1.70), (.56, 1.72), (.60, 1.80), (.36, 1.92), (.16, 2.04), (.10, 2.06)])
    q([(.10, 2.04), (.15, 2.10), (.09, 2.15), (.14, 2.22), (.11, 2.31), (.002, 2.42)], 10)
    s.lathe("t", [(.001, 1.38), (.12, 1.40), (.12, 1.44), (.001, 1.46)], (0, 0, 0), "#2a2420", "stone", "body", 8)
    return s


def j_lanternr():
    """โคมไม้แดงข้างศาลเจ้า"""
    s = Jp("jlanternr")
    s.bx((0, .06, 0), (.46, .24, .46), SG, "stone")
    s.bx((0, .85, 0), (.13, 1.5, .13), RD)
    s.bx((0, 1.60, 0), (.46, .07, .46), RD)
    s.bx((0, 1.87, 0), (.34, .46, .34), PP, "cloth")
    for a in (-1, 1):
        for b in (-1, 1):
            s.bx((a * .18, 1.87, b * .18), (.045, .50, .045), RD)
        for y in (1.74, 1.92):
            s.bx((a * .18, y, 0), (.025, .025, .34), RD)
            s.bx((0, y, a * .18), (.34, .025, .025), RD)
    s.lathe("t", [(.46, 2.10), (.44, 2.15), (.20, 2.32), (.06, 2.44), (.002, 2.50)], (0, 0, 0), "#33312f", "wood", "body", 4)
    return s


def j_hokora():
    """ศาลเล็กริมทาง"""
    s = Jp("jhokora")
    s.blocks(-.75, .75, -.65, .65, -.2, .30, seed=41, step=.5)
    s.walls(1.0, .8, .32, 1.55, [["lattice"], ["plank"], ["plank"], ["plank"]], pr=.05, head=.12, trans=None)
    s.roof(.98, .92, .62, 1.55, up=.06, pitch=.26, row=.42, raft=False)
    return s


def j_bamboo(k=0):
    """กอไผ่"""
    s = Jp("jbamboo" + str(k))
    R = random.Random(50 + k)
    for i in range(11):
        a, r = i * 2.4, .16 + .11 * math.sqrt(i) * 1.35
        x, z = r * math.cos(a), r * math.sin(a)
        H = R.uniform(5.6, 8.4)
        lx, lz = x * R.uniform(.7, 1.6) + R.uniform(-.3, .3), z * R.uniform(.7, 1.6) + R.uniform(-.3, .3)
        P = lambda t: np.array([x + lx * t ** 2.2 * 1.1, H * t - .4 * t ** 5, z + lz * t ** 2.2 * 1.1])
        n = 15
        T = [j / n + d for j in range(n) for d in (0, .010)] + [1]
        rr = [(.052 * (1 - t * .72)) * (1.22 if q % 2 == 0 and q else 1) for q, t in enumerate(T)]
        col = srgb(("#7d9a4a", "#6d8c42", "#93a457", "#a39a5a")[R.randrange(4)])
        s.tube("t", [P(t) for t in T], rr, col, "wood", "body", 6)
        for j in range(26):                                       # ใบเรียวเป็นพวง
            t = R.uniform(.38, 1.0)
            p = P(t)
            b = R.uniform(0, math.tau)
            w = R.uniform(.35, .95) * (1.15 - t * .5)
            q = p + [w * math.cos(b), w * .25, w * math.sin(b)]
            for m in range(4):
                g = b + R.uniform(-1.1, 1.1)
                L = R.uniform(.34, .60)
                d = np.array([math.cos(g), R.uniform(-.75, -.15), math.sin(g)])
                d /= np.linalg.norm(d)
                sd = np.cross(d, [0, 1, 0])
                sd /= np.linalg.norm(sd)
                o = p + (q - p) * R.uniform(.35, 1)
                c = srgb(("#6f9440", "#5d8238", "#86a34c", "#4f7434")[R.randrange(4)])
                s.grid("t", [[o - sd * .004, o + sd * .004], [o + d * L * .4 - sd * .045, o + d * L * .4 + sd * .045], [o + d * L - sd * .003 - [0, .05, 0], o + d * L + sd * .003 - [0, .05, 0]]], c, "fur", "body", 0, out=o + d * L * .5 - [0, 5, 0])
    return s


def j_pine():
    """สนดัดในสวน"""
    s = Jp("jpine")
    R = random.Random(9)
    T = [(0, -.2, 0), (.10, .8, .05), (-.25, 1.7, .10), (.15, 2.6, -.10), (.55, 3.3, .0), (.30, 4.1, .12)]
    s.tube("t", T, [.26, .21, .17, .14, .10, .05], "#5c4634", "wood", "body", 10, sub=4)
    pads = [((-1.35, 1.95, .3), .95), ((1.35, 2.25, -.35), .90), ((-.35, 2.55, -1.15), .80), ((.2, 2.9, 1.2), .85), ((1.45, 3.35, .55), .75), ((-.75, 3.45, .15), .80), ((.35, 4.25, .1), .85)]
    for (c, r) in pads:
        c = np.array(c)
        b = min((np.array(t) for t in T[1:]), key=lambda t: np.linalg.norm(t - c) + max(0, t[1] - c[1]) * 2)
        s.tube("t", [b, (b + c) / 2 + [0, -.10, 0], c - [0, .08, 0]], [.075, .055, .03], "#5c4634", "wood", "body", 6)
        for q in range(int(430 * r)):
            a, u = R.uniform(0, math.tau), math.sqrt(R.random())
            p = c + [r * u * math.cos(a), .24 * r * (1 - u * u) * R.uniform(.1, 1.1) , r * u * math.sin(a)]
            d = np.array([math.cos(a) * u * .8 + R.uniform(-.3, .3), R.uniform(.5, 1.1), math.sin(a) * u * .8 + R.uniform(-.3, .3)])
            d /= np.linalg.norm(d)
            sd = np.cross(d, [R.uniform(-1, 1), .2, R.uniform(-1, 1)])
            sd /= np.linalg.norm(sd) + 1e-6
            L = R.uniform(.12, .20)
            cc = srgb(("#3f5f35", "#4c6d3a", "#35532f", "#587a42")[R.randrange(4)])
            s.grid("t", [[p - sd * .026, p + sd * .026], [p + d * L - sd * .004, p + d * L + sd * .004]], cc, "fur", "body", 0, out=c - [0, 2, 0])
        s.lathe("t", [(.001, -.05), (r * .9, .0), (r * .72, .12 * r), (.001, .20 * r)], c, "#3d5a34", "fur", "body", 12)
    return s


def p_kasa():
    """งอบญี่ปุ่น วางบนกระดูกหัว"""
    s = Jp("p_kasa")
    s.lathe("t", [(.27, .02), (.268, .03), (.20, .085), (.12, .135), (.04, .165), (.001, .17)], (0, .16, .01), "#b7975a", "straw", "body", 24)
    s.lathe("t", [(.265, .018), (.12, .118), (.001, .15)], (0, .16, .01), "#6d5530", "straw", "body", 24)
    for r, y in ((.268, .025), (.20, .088), (.12, .138)):
        s.tube("t", [(r * math.cos(a), .16 + y, .01 + r * math.sin(a)) for a in np.linspace(0, math.tau, 25)], .005, "#7d6236", "straw", "body", 5)
    return s


def p_katana():
    """ดาบญี่ปุ่นในฝัก เหน็บเอวซ้าย ปลายฝักชี้หลัง"""
    s = Jp("p_katana")
    for dx, dy, L, k in ((0, 0, .78, 1), (.022, -.045, .46, .86)):
        P = [(dx, dy + .09 * math.sin(t * 1.5) - t * .20, .10 - t * L) for t in np.linspace(0, 1, 11)]
        s.tube("t", P, [.017 * k] * 10 + [.013 * k], "#1d1a1c" if k == 1 else "#4a1512", "metal", "body", 8)
        h = [(dx, dy + .02 * t, .10 + t * (.25 if k == 1 else .15)) for t in np.linspace(0, 1, 6)]
        s.tube("t", h, .0155 * k, "#2a2c3a", "cloth", "body", 8)
        s.lathe("t", [(.001, -.004), (.042 * k, -.004), (.044 * k, 0), (.042 * k, .004), (.001, .004)], (dx, dy, .10), "#8a6a34", "metal", "body", 14, ax=(0, 0, 1))
        s.tube("t", [(dx + .017, dy, -.02), (dx + .03, dy - .05, -.04), (dx + .017, dy - .02, -.10)], .005, "#a3241c", "cloth", "body", 5)
    return s


def p_mage():
    """มวยผมซามูไร"""
    s = Jp("p_mage")
    s.tube("t", [(0, .195, -.095), (0, .232, -.055), (0, .236, .0), (0, .228, .035)], [.026, .020, .017, .014], "#15110f", "hair", "body", 8, flat=.8)
    s.tube("t", [(.021 * math.cos(a), .232 + .021 * math.sin(a), -.045) for a in np.linspace(0, math.tau, 11)], .004, "#e8e0cc", "cloth", "body", 5)
    return s


def _kat(t):
    """ดาบคาตานะเปลือย จุดจับที่ 0 ใบชี้ +y"""
    s = Jp("jkatana")
    n = 24
    G = []
    for i in range(n + 1):
        q = i / n
        y = .13 + .74 * q
        b = -.050 * q ** 2
        w = .0165 * (1 if q < .93 else max(.06, (1 - q) / .07))
        G.append([(0, y, b + w), (.0035, y, b + w * .2), (.0030, y, b - w), (-.0030, y, b - w), (-.0035, y, b + w * .2), (0, y, b + w)])
    s.grid("t", G, "#d3d8dc", "metal", "body", 0, out=(0, .5, 0))
    s.tube("t", [(0, -.14, .004), (0, 0, 0), (0, .115, 0)], [.0165, .0150, .0160], "#23263a", "cloth", "body", 10, flat=.8)
    for i in range(8):
        s.tube("t", [(.0155 * math.cos(a), -.115 + i * .028 + .006 * math.sin(2 * a), .018 * math.sin(a)) for a in np.linspace(0, math.tau, 11)], .0022, "#cfc4a4", "cloth", "body", 4)
    s.lathe("t", [(.001, .118), (.040, .119), (.042, .123), (.040, .127), (.001, .128)], (0, 0, 0), "#3a332c", "metal", "body", 18)
    s.lathe("t", [(.014, .127), (.015, .15), (.001, .152)], (0, 0, 0), "#c79a45", "gold", "body", 10)
    s.lathe("t", [(.001, -.155), (.018, -.150), (.018, -.128)], (0, 0, 0), "#3a332c", "metal", "body", 10)
    return s


def j_katana():
    return _kat(0)


JAPAN = [j_shrine, j_torii, j_house, j_gate, j_hall, j_mansion, j_long, j_shop, j_shed, j_wall, j_wallend, j_lantern, j_lanternr, j_hokora, j_bamboo, lambda: j_bamboo(1), j_pine, p_kasa, p_katana, p_mage, j_katana]


def p_wagasa():
    """ร่มกระดาษ จุดจับที่ 0 ด้ามตั้งขึ้น"""
    s = Jp("p_wagasa")
    s.tube("t", [(0, -.14, 0), (0, .3, 0), (0, .80, 0)], [.012, .011, .010], "#8a6a3c", "wood", "body", 8)
    n = 28
    H, R_, y = .19, .60, .60
    P = lambda a, q: (R_ * q * math.cos(a), y + H * (1 - q ** 1.35), R_ * q * math.sin(a))
    for k in range(n):
        a0, a1 = k * math.tau / n, (k + 1) * math.tau / n
        am = (a0 + a1) / 2
        G = [[np.array(P(a0, q)), np.array(P(am, q)) - [0, .012 * q, 0], np.array(P(a1, q))] for q in (.03, .35, .7, .93, 1)]
        s.grid("t", G[:4], "#dccba4", "cloth", "body", 0, out=(0, -3, 0))
        s.grid("t", G[3:], "#b98a4e", "cloth", "body", 0, out=(0, -3, 0))
        s.beam(np.array(P(a0, .05)) - [0, .008, 0], np.array(P(a0, 1.04)) - [0, .008, 0], .006, .007, "#8a6236")
        s.beam((.02 * math.cos(a0), y - .10, .02 * math.sin(a0)), np.array(P(a0, .48)) - [0, .012, 0], .004, .005, "#a8804a")
    s.lathe("t", [(.022, 0), (.030, .02), (.024, .05), (.012, .06)], (0, y - .13, 0), "#a3241c", "cloth", "body", 12)
    s.lathe("t", [(.035, 0), (.030, .02), (.010, .05), (.001, .06)], (0, y + H - .01, 0), "#6a3a1c", "wood", "body", 12)
    return s


def p_fan():
    s = Jp("p_fan")
    for i in range(6):
        s.bx(((i - 2.5) * .0035, .03, 0), (.0028, .24, .020 - .001 * i), "#c9a45c", "wood")
    s.bx((0, .06, .003), (.018, .17, .016), "#efe8d6", "cloth")
    s.lathe("t", [(.001, -.012), (.006, -.012), (.006, .012), (.001, .012)], (0, -.08, 0), "#5a3a1c", "wood", "body", 8, ax=(1, 0, 0))
    return s


def p_ledger():
    """สมุดบัญชีเปิด วางบนมือ"""
    s = Jp("p_ledger")
    for e in (-1, 1):
        s.grid("t", [[(e * u * .15, .012 + .030 * math.sin(u * 2.2) + .02 * u, z) for u in np.linspace(0, 1, 8)] for z in (-.10, .10)], "#5a3420", "leather", "body", .006, out=(0, 9, 0))
        for k in range(3):
            s.grid("t", [[(e * u * .142, .020 + .006 * k + .030 * math.sin(u * 2.2) + .02 * u, z) for u in np.linspace(0, 1, 8)] for z in (-.093, .093)], "#e8dfc6", "cloth", "body", 0, out=(0, -9, 0))
        for r in range(7):
            x = e * (.03 + r * .016)
            u = abs(x) / .142
            s.bx((x, .034 + .030 * math.sin(u * 2.2) + .02 * u, .0), (.004, .002, .15), "#2a2320", "cloth")
    return s


def p_rope(hook=0):
    s = Jp("p_rope" + str(hook))
    for k in range(5):
        r = .050 + .010 * (k % 3)
        L = .26 + .03 * (k % 3)
        s.tube("t", [(.012 * (k - 2) + .008 * math.sin(a), -L / 2 + (L / 2) * math.cos(a) + .01, r * math.sin(a) + .006 * k - .01) for a in np.linspace(0, math.tau, 21)], .0072, "#b89a62", "cloth", "body", 6)
    s.tube("t", [(.03, 0, 0), (.034, -.14, .02), (.03, -.36, .03)], .0072, "#b89a62", "cloth", "body", 6)
    if hook:
        s.tube("t", [(.03, -.34, .03), (.03, -.43, .03), (.03, -.485, .055), (.03, -.485, .10), (.03, -.44, .125)], [.009, .010, .010, .008, .002], "#4a4d52", "metal", "body", 8)
        s.lathe("t", [(.010, -.006), (.020, 0), (.010, .006)], (.03, -.345, .03), "#4a4d52", "metal", "body", 12, ax=(1, 0, 0))
    return s


def p_gunbai():
    """พัดแม่ทัพ"""
    s = Jp("p_gunbai")
    s.tube("t", [(0, .10, 0), (0, -.10, 0), (0, -.44, 0)], [.011, .012, .009], "#2a211c", "wood", "body", 8)
    pr = lambda a: .105 + .020 * math.cos(2 * a) + .014 * math.cos(4 * a)
    for z, col, k, kd in ((0, "#231d1a", 1, "leather"), (.007, "#b08a3c", .42, "gold"), (-.007, "#b08a3c", .42, "gold")):
        s.grid("t", [[(pr(a) * k * q * math.sin(a), -.31 + pr(a) * k * q * 1.15 * math.cos(a), z) for a in np.linspace(0, math.tau, 33)] for q in (.02, 1)], col, kd, "body", .010 if k == 1 else .002, out=(0, -.31, -z * 100 - .1))
    s.tube("t", [(pr(a) * math.sin(a), -.31 + pr(a) * 1.15 * math.cos(a), 0) for a in np.linspace(0, math.tau, 41)], .006, "#b08a3c", "gold", "body", 6)
    return s


def p_jingasa():
    """หมวกเหล็กทรงกรวยของพลปืน"""
    s = Jp("p_jingasa")
    s.lathe("t", [(.262, .000), (.258, .006), (.18, .060), (.09, .125), (.02, .172), (.001, .176)], (0, .155, .01), "#3a312b", "metal", "body", 28)
    s.lathe("t", [(.258, .0), (.10, .10), (.001, .14)], (0, .155, .01), "#5a1f18", "leather", "body", 28)
    s.tube("t", [(.26 * math.cos(a), .157, .01 + .26 * math.sin(a)) for a in np.linspace(0, math.tau, 29)], .005, "#5a4a38", "metal", "body", 5)
    for e in (-1, 1):
        s.tube("t", [(e * .11, .20, .0), (e * .092, .08, .02), (e * .055, -.045, .075), (0, -.075, .095)], .004, "#c9bfa6", "cloth", "body", 5)
    return s


def p_pouch():
    """สายสะพายกล่องดินปืน พาดอก"""
    s = Jp("p_pouch")
    A, B = np.array([.115, .125, .148]), np.array([-.125, -.17, .172])
    for i in range(6):
        t = i / 5
        p = A + (B - A) * t + [0, 0, .018 * math.sin(t * math.pi)]
        s.bx(p, (.062, .066, .040), "#6a4428", "leather", rz=-.87)
        s.bx(p + [.004, .012, .021], (.064, .034, .006), "#543319", "leather", rz=-.87)
        s.lathe("t", [(.001, .006), (.006, .004), (.007, 0)], p + [0, .004, .024], "#b08a3c", "metal", "body", 6, ax=(0, 0, 1))
    return s


JAPAN += [p_wagasa, p_fan, p_ledger, p_rope, lambda: p_rope(1), p_gunbai, p_jingasa, p_pouch]
