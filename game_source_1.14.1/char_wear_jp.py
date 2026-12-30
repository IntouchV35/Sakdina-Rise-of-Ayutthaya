# char_wear_jp.py : ชุดญี่ปุ่นสมัยอยุธยา ตัดบนร่างฐานเดียวกับชุดไทย (อ้างอิงภาพ 01-06)
import math

LOWER |= {'jhak', 'jhem', 'jtas', 'jcoat', 'jcoats', 'jbandl', 'jbands', 'jmon', 'fkskirt', 'fobi', 'jobi'}


def _smooth(L, n=2):
    for _ in range(n):
        L = [L[0]] + [(L[i - 1] + L[i] * 2 + L[i + 1]) / 4 for i in range(1, len(L) - 1)] + [L[-1]]
    return L


def _tri(x):
    """จีบคม: 0..1"""
    return abs((x % 1) * 2 - 1)


def _collar(T, name, s, off, w, J, waist, path=None, gap=0.0, k=1.0):
    """สาบเสื้อพับจากต้นคอไขว้ลงเอว s = ข้างที่เริ่ม"""
    hz = J["head"][2]
    y0 = J["head"][1]
    ctl = path or [(0, .066, hz - .046), (.050, .052, hz - .050), (.076, .012, hz - .058), (.076, -.040, hz - .085), (.056, -1, hz - .130), (.020 + gap, -1, hz - .200), (-.026 + gap * 1.6, -1, hz - .285), (-.075 + gap * 2.2, -1, waist + .03)]
    P = []
    for x, y, z in ctl:
        P.append(Vector((s * x * k, y0 + y if y > -.5 else 0, z)))
    n = 25
    Q = []
    for i in range(n):                                      # เส้นโค้ง
        t = i / (n - 1) * (len(P) - 1)
        a = min(int(t), len(P) - 2)
        f = t - a
        p0, p1, p2, p3 = P[max(a - 1, 0)], P[a], P[a + 1], P[min(a + 2, len(P) - 1)]
        q = .5 * ((2 * p1) + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
        Q.append(Vector(q))
    for i, q in enumerate(Q):
        if i > n * .40:                                      # ช่วงอก: เกาะผิวด้านหน้า
            h = T.bt.ray_cast(Vector((q.x, -.5, q.z)), Vector((0, 1, 0)))
            if h[0] is not None:
                q.y = h[0].y - off
        else:
            h = T.all.find_nearest(q)
            if h[0] is not None:
                d = (q - h[0]).dot(h[1])
                if d < off:
                    q += h[1] * (off - d)
    Q = _smooth(Q, 3)
    G = []
    for i, p in enumerate(Q):
        t = (Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]).normalized()
        h = T.all.find_nearest(p)
        nn = (h[1] if h[1] is not None else Vector((0, -1, 0)))
        nn = (nn * .5 + Vector((p.x * 2, p.y - y0 - (.02 if p.y < y0 else -.02), 0)).normalized() * .5).normalized()
        b = t.cross(nn).normalized()
        row = []
        for j in range(7):
            u = j / 6 * 2 - 1
            q = p + b * (u * w) + nn * (.0045 * (1 - u * u))
            h2 = T.all.find_nearest(q)
            if h2[0] is not None:
                d = (q - h2[0]).dot(h2[1])
                if d < off * .92:
                    q += h2[1] * (off * .92 - d)
            row.append(q)
        G.append(row)
    V = [v for r in G for v in r]
    F = [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(n - 1) for j in range(6)]
    T.add(name, V, T.outward(F, V, (0, .02, V[len(V) // 2].z)), [(j * .009, i * .022) for i in range(n) for j in range(7)], "body", .003)


def _sleeve(T, name, q, s, t1, o0, o1, bag=0.0, nk=26, rag=0, both=True, bind="body", th=.005):
    """แขนเสื้อ: t วัดจากหัวไหล่ (0) ศอก (1) ข้อมือ (2) bag = ถุงแขนห้อย"""
    J = T.J
    A, B, C = Vector(J["arm" + q]), Vector(J["fore" + q]), Vector(J["hand" + q])
    d1, d2 = (B - A).normalized(), (C - B).normalized()
    n = 15
    cs, ax = [], []
    for i in range(n):
        t = .10 + (t1 - .10) * i / (n - 1)
        cs.append(A.lerp(B, t) if t <= 1 else B.lerp(C, t - 1))
        k = float(np.clip((t - .8) / .4, 0, 1))
        ax.append((d1 * (1 - k) + d2 * k).normalized())
    def off(i, a):
        u = i / (n - 1)
        o = o0 + (o1 - o0) * u ** 1.3 + .0035 * math.sin(a * 5 + u * 9) * u + .0025 * math.sin(a * 9 - u * 14)
        back = max(0, -math.cos(a)) ** 1.5
        return o * (1 - .30 * abs(math.sin(a)) * min(1, bag * 9)) + bag * back * u ** 1.5
    lim = lambda i, R: [min(x, .075) for x in R]
    G, _ = T.tube(T.ba[q], cs, ax, off, 36, .22, nu=nk, sm_=5, fix=lim)
    if rag:
        R = random.Random(3 + (s > 0))
        for v in G[-1]:
            v.z += R.uniform(-rag, rag)
    T.grid(name, G[::-1], bind, th)
    if both:                                                # ซับในเห็นที่ปากแขน
        c = cs[-1]
        T.grid(name.replace("-a-", "-u-") if "-a-" in name else name, [[v + (c - v) * .05 - d2 * .001 for v in G[-1]], [v + (c - v) * .52 - d2 * .06 for v in G[-1]]], bind, 0)
    return G


def _leg_bind(q):
    def f(p, w, ix):
        o = np.zeros(len(w))
        t = float(np.clip((.93 - p.z) / .15, 0, 1))
        s = float(np.clip((.52 - p.z) / .12, 0, 1))
        cp = "capeF" if p.y < 0 else "capeB"
        o[ix["hips"]] = 1 - t
        o[ix["thigh" + q]] += t * (1 - s) * .82 + t * s * .42
        o[ix["shin" + q]] += t * s * .46
        o[ix[cp]] += t * (1 - s) * .18 + t * s * .12
        return o
    return f


def tailor_male_jp(D):
    T = Tailor(D, "male")
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz = D["nose"][2]
    hd = W[:, ix["head"]]
    X, Y, Z = P.T
    axz = (0, 0, 1)
    waist = J["hips"][2] + .085
    body_c = lambda z: (0, np.interp(z, [.6, .95, 1.2, 1.4], [.0, .0, .005, .012]), z)
    foreH = W[:, [ix[b + q] for b in ("fore", "hand") for q in "LR"]].sum(1)
    armt = {}
    for q in "LR":
        A, B = np.array(J["arm" + q]), np.array(J["fore" + q])
        armt[q] = ((P - A) @ ((B - A) / np.linalg.norm(B - A))) / np.linalg.norm(B - A)
    at = np.where(X > 0, armt["L"], armt["R"])
    hz = J["head"][2]
    nk = np.hypot(X, (Y - .012) * .9)
    neck = (Z > hz - .055) & (nk < .080)
    fold = lambda p: (.0034 * math.sin(math.atan2(p[0], -p[1]) * 8 + p[2] * 27) + .0028 * math.sin(p[2] * 52 + p[0] * 24) + .0022 * math.sin((p[0] + p[2]) * 80)) * float(np.interp(p[2], [1.0, 1.1, 1.3, 1.42], [1, 1, .7, .3]))
    tm = (Z > waist - .05) & (hd < .30) & ~neck & (foreH < .02) & ((T.arm < .35) | (at < .30))
    # เสื้อกิโมโน: เปิดอก (jkimv) กับปิดอก (jkim)
    V_ = (Y < -.03) & (np.abs(X) < np.interp(Z, [1.16, 1.26, 1.38, 1.44], [.0, .020, .052, .080])) & (Z > 1.16)
    oo = lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.026, .020, .014, .010]))
    T.region("jkimv-a-cloth", tm & ~V_, oo, 9, fold, .006)
    V2 = (Y < -.02) & (np.abs(X) < np.interp(Z, [hz - .20, hz - .06], [.0, .062])) & (Z > hz - .20)
    T.region("jkim-a-cloth", tm & ~V2, oo, 9, fold, .006)
    for s in (-1, 1):
        _collar(T, "jcolv-t-cloth", s, .024 + (.005 if s > 0 else 0), .021, J, waist)
        _collar(T, "jcol-t-cloth", s, .026 + (.005 if s > 0 else 0), .023, J, waist)
        _collar(T, "jcolw-w-cloth", s, .019 + (.003 if s > 0 else 0), .021, J, waist, gap=.0, k=.80)
    # ชายเสื้อกะลาสี
    G, _ = T.tube(T.bt, [body_c(z) for z in (waist - .02, .97, .92, .86, .80, .75)], [axz] * 6, lambda i, a: (.026, .034, .046, .058, .066, .072)[i] + .006 * math.sin(a * 9) * i / 5 + (.007 if .0 < (a + .35) % 6.283 < 3 else 0) * min(1, i), 56, .4)
    T.grid("jhem-a-cloth", G[::-1], skirt_bind, .006)
    for q, s in (("L", 1), ("R", -1)):
        _sleeve(T, "jslv-a-cloth", q, s, 1.12, .012, .040, .012)
        _sleeve(T, "jslr-a-cloth", q, s, 1.22, .012, .062, .040, rag=.012)
        _sleeve(T, "jslw-a-cloth", q, s, 1.78, .013, .074, .105, 30)
        _sleeve(T, "jslo-a-brocade", q, s, 1.66, .020, .098, .150, 30)
        A, B, C = Vector(J["arm" + q]), Vector(J["fore" + q]), Vector(J["hand" + q])   # ชายแขนพับขึ้น
        d = (C - B).normalized()
        G, _ = T.tube(T.ba[q], [B.lerp(C, x) for x in (.02, .03, .10, .16, .17)], [d] * 5, lambda i, a: (.040, .050, .053, .050, .040)[i] + .003 * math.sin(a * 6), 28, .2, sm_=5)
        T.grid("jcuff-w-cloth", G[::-1], "body", 0)
    # ฮากามะ: กางเกงจีบขากว้าง
    def hakama(tag, zb, flare, rag=0, mat="cloth"):
        zs = [waist + .008, waist - .03, .93, .87, .80]
        G, _ = T.tube(T.bt, [body_c(z) for z in zs], [axz] * 5, lambda i, a: (.018, .024, .042, .058, .072)[i] + (.013 * i / 4) * _tri(a * 11 / math.pi) , 88, .4)
        T.grid(f"{tag}-p-{mat}", G[::-1], skirt_bind, .004)
        R0, f, r = T.ring(T.bt, body_c(.80), axz)
        hw, hf, hb = R0[12] + .040, R0[0] + .040, R0[24] + .034
        RR = random.Random(8)
        for q, s in (("L", 1), ("R", -1)):
            G = []
            Zs = np.linspace(.845, zb, 14)
            jag = [RR.uniform(-rag, rag) for _ in range(61)]
            jag[-1] = jag[0]
            for i, z in enumerate(Zs):
                u = float((.845 - z) / (.845 - zb))
                rx = hw * .5 + .008 + flare * .5 * u
                cx = rx * 1.0 - .002
                row = []
                for j in range(61):
                    a = 2 * math.pi * j / 60
                    ca, sa = math.cos(a), math.sin(a)
                    ry = (hf if ca > 0 else hb) * (1 + .06 * u) + flare * .55 * u
                    e = .72
                    x = cx + rx * math.copysign(abs(sa) ** e, sa)
                    y = -ry * math.copysign(abs(ca) ** .62, ca)
                    pl = _tri(x / (2 * rx) * 5 + .5) * (.006 + .030 * u)      # จีบหน้าหลัง
                    y += math.copysign(pl, ca) * min(1, abs(ca) * 2.2)
                    row.append(Vector((s * x, y + .004, z + (jag[j] if i == 13 else 0))))
                G.append(row)
            T.grid(f"{tag}-p-{mat}", (G if s < 0 else [r_[::-1] for r_ in G]), _leg_bind(q), .005)
    hakama("jhak", .115, .078)
    # กางเกงพับขา
    cut = .42
    zz, ov = [cut, .45, .52, .62, .80, .92, waist], [.014, .024, .032, .036, .030, .018, .008]
    T.region("jmon-p-cloth", (Z < waist + .012) & (Z > cut) & (T.arm < .02), lambda p: float(np.interp(p[2], zz, ov)), 10, lambda p: .0050 * math.sin(math.atan2(p[0] - math.copysign(.1, p[0]), -p[1]) * 9 + p[2] * 9) + .003 * math.sin(p[2] * 70), .007, cyl=lambda p: (math.atan2(p[0] - math.copysign(.09, p[0]), -p[1]) * .11, p[2]))
    for s, q in ((1, "L"), (-1, "R")):
        c0, c1 = Vector(J["shin" + q]), Vector(J["foot" + q])
        zc = lambda z: c0.lerp(c1, (c0.z - z) / (c0.z - c1.z))
        G, _ = T.tube(T.bl[q], [zc(z) for z in (.385, .39, .42, .452, .456)], [axz] * 5, lambda i, a: (.016, .030, .034, .032, .020)[i] + .002 * math.sin(a * 7), 32, .2, sm_=5)
        T.grid("jmon-p-cloth", G)
        # ถุงเท้าผ้า
        ft = (W[:, ix["foot" + q]] > .35) & (Z < .155)
        T.region("jtabi-w-cloth", ft, lambda p: .005, 3, None, .003, keep=.003)
    # โอบิ
    G, _ = T.tube(T.bt, [body_c(waist - .050 + i * .0095) for i in range(12)], [axz] * 12, lambda i, a: .036 + .008 * math.sin(math.pi * i / 11) + .0036 * math.sin(i * 1.9 + math.sin(a * 2) * 1.5), 48, .4)
    T.grid("jobi-w-cloth", G, "hips", .008)
    R, f, r = T.ring(T.bt, body_c(waist), axz)
    yf = -(R[0] + .052)
    T.ell("jobi-w-cloth", (0, yf - .006, waist), (.040, .024, .026), "hips")
    for s in (1, -1):
        T.ell("jobi-w-cloth", (s * .046, yf - .002, waist + .006), (.032, .017, .018), "hips", s * .2)
        G = []
        for i in range(9):
            t = i / 8
            w = .020 + .012 * t
            G.append([Vector((s * (.016 + .030 * t) + w * (j / 4 - 1), yf - .010 - .008 * math.sin(t * 3) - .005 * math.cos(j * 1.9 + s) - .016 * t, waist - .008 - .20 * t)) for j in range(9)])
        T.grid("jobi-w-cloth", G[::-1], lambda p, w, ix: np.eye(len(w))[ix["hips"]] * float(np.clip((p.z - .92) / .08, 0, 1)) + np.eye(len(w))[ix["capeF"]] * float(1 - np.clip((p.z - .92) / .08, 0, 1)), .003)
    # เสื้อคลุม: ฮาโอริ (jhao) กับจินบาโอริไม่มีแขน (jjin)
    op = lambda z: np.interp(z, [.95, 1.2, 1.36, 1.44], [.085, .066, .060, .080])
    for tag, mat, zb, am in (("jhao", "brocade", .52, .30), ("jjin", "brocade", .60, .16)):
        cm = (Z > waist - .035) & (hd < .30) & ~((Z > hz - .055) & (nk < .088)) & ((T.arm < am) | ((at < .26) & (tag == "jhao"))) & (foreH < .02) & ~((T.N[:, 1] < .2) & (Y < 0) & (np.abs(X) < op(Z)))
        T.region(f"{tag}-a-{mat}", cm, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.066, .055, .036, .022] if tag == 'jhao' else [.078, .078, .064, .034])), 9, lambda p: fold(p) * .8, .008)
        a0 = .40
        zs = np.linspace(waist - .015, zb, 9)
        G, _ = T.tube(T.bt, [body_c(max(z, .80)) for z in zs], [axz] * 9, lambda i, a: (.068 + .080 * (i / 8) ** .8 if tag == 'jhao' else .080 + .050 * (i / 8) ** .8) + .007 * math.sin(a * 7) * i / 8, 60, .4, a0, 2 * math.pi - a0, 46)
        for k, z in enumerate(zs):
            for v in G[k]:
                v.z = z
        cn = "jcoat" if tag == "jhao" else "jcoats"
        T.grid(f"{cn}-a-{mat}", G[::-1], skirt_bind, .008)
        bw = .024 if tag == "jhao" else .036
        for e in (0, -1):                                    # สาบยาวถึงชาย
            s = 1 if e == 0 else -1
            L = [g[e].copy() for g in G]
            sd = s
            T.grid(f"{'jbandl' if tag == 'jhao' else 'jbands'}-t-{mat}", [[p + Vector((sd * u * bw * .9, -.007 - .003 * (1 - (u - .3) ** 2) + max(0, u) * .012, 0)) for u in (-.75, -.3, .3, 1.0)] for p in L][::-1], skirt_bind, .005)
        for s in (1, -1):
            x1 = abs(G[0][0].x)
            _collar(T, f"{'jbandl' if tag == 'jhao' else 'jbands'}u-t-{mat}", s, .050 + (.022 if tag == "jjin" else 0), bw, J, waist, path=[(0, .072, hz - .034), (.056, .058, hz - .038), (.086, .012, hz - .052), (.088, -.045, hz - .085), (.074, -1, hz - .135), (.070, -1, hz - .215), (.082, -1, hz - .300), (x1, -1, waist - .02)])
    # เกราะแผ่นซ้อนร้อยเชือก
    cm = (Z > waist - .01) & (hd < .12) & ((nk > .100) | (Z < hz - .095)) & (T.arm < .30) & (Z < 1.40) & (np.abs(X) < .168)
    T.region("jdo-a-leather", cm, lambda p: .034, 12, None, .010)
    n = 7
    z0, z1 = waist + .008, 1.285
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n + .008
        ar = (0, 2 * math.pi) if b < 1.24 else (0, 2 * math.pi)
        G, _ = T.tube(T.bt, [body_c(a), body_c(a + .004), body_c((a + b) / 2), body_c(b)], [axz] * 4, lambda k, th: .038 + (.010, .013, .007, -.001)[k], 40, .4, *ar, sm_=5)
        T.grid("jdo-a-metal", G, "body", .004)
        for th in [2 * math.pi * (j + .5) / 22 for j in range(22)]:
            R, f, r = T.ring(T.bt, body_c((a + b) / 2), axz, 40, sm_=5)
            k = R[int(th / (2 * math.pi) * 40) % 40] + .046
            c = Vector(body_c((a + b) / 2)) + (f * math.cos(th) + r * math.sin(th)) * k
            t = (r * math.cos(th) - f * math.sin(th))
            T.add("jdo-u-cloth", [c + t * u * .006 + Vector((0, 0, v * .011)) + (f * math.cos(th) + r * math.sin(th)) * .003 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], T.outward([(0, 1, 2, 3)], [c + t * u * .006 + Vector((0, 0, v * .011)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, c.z)), None, "chest" if c.z > 1.15 else [("spine", .6), ("chest", .4)] if c.z > 1.06 else [("spine", .6), ("hips", .4)])
    for s in (1, -1):                                        # สายบ่า
        pts = []
        for i in range(9):
            t = i / 8
            yy = -.115 + .215 * t
            h = T.bt.ray_cast(Vector((s * .105, yy * .9, 1.7)), Vector((0, 0, -1)))
            zz_ = h[0].z if h[0] else 1.40
            pts.append(Vector((s * .105, yy, min(zz_, 1.47) + .022 if zz_ > 1.33 else 1.33)))
        pts = _smooth(pts, 1)
        T.grid("jdo-a-leather", [[p + Vector((u * .022, 0, 0)) for u in (-1, -.4, .4, 1)] for p in pts], "chest", .010)
    # ชายเกราะเจ็ดแผ่น
    for i in range(7):
        a0 = 2 * math.pi * i / 7 - math.pi / 7 * .94
        a1 = a0 + 2 * math.pi / 7 * .94
        zs = np.linspace(waist - .035, .665, 17)
        G, _ = T.tube(T.bt, [body_c(max(z, .80)) for z in zs], [axz] * 17, lambda k, a: .046 + .034 * k / 16 + .007 * ((k % 4) / 3), 48, .4, a0, a1, 8)
        for k, z in enumerate(zs):
            for v in G[k]:
                v.z = z
        T.grid("jtas-a-leather", G[::-1], skirt_bind, .007)
        row = G[-1]
        c = Vector((0, 0, row[0].z))
        T.grid("jtas-t-metal", [[v + (v - c).normalized() * o + Vector((0, 0, d)) for v in row] for d, o in ((-.003, .001), (-.003, .007), (.010, .007), (.013, .001))], skirt_bind)
        for k in (2, 6, 10, 14):                             # เชือกร้อย
            for j in (1, 3, 5, 7):
                p = G[k][j]
                nn = Vector((p.x, p.y, 0)).normalized()
                t = Vector((-nn.y, nn.x, 0))
                V = [p + nn * .005 + t * u * .006 + Vector((0, 0, v * .012)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                T.add("jtas-u-cloth", V, T.outward([(0, 1, 2, 3)], V, (0, 0, p.z)), None, skirt_bind)
    # แผ่นบ่า
    for s, q in ((1, "L"), (-1, "R")):
        A, B = Vector(J["arm" + q]), Vector(J["fore" + q])
        d = (B - A).normalized()
        ac = s * math.pi / 2
        for i in range(6):
            t0 = -.030 + i * .034
            G, _ = T.tube(T.ba[q], [A + d * (t0 + x) for x in (0, .004, .022, .040)], [d] * 4, lambda k, a: .044 + .002 * i + (-.002, .003, .007, .011)[k], 36, .2, ac - 1.25, ac + 1.25, 10, 5, fix=lambda i_, R: [min(x, .066) for x in R])
            bd = [("arm" + q, .80), ("chest", .20)]
            T.grid("jsode-a-metal", G[::-1], bd, .005)
            if i == 5:
                row, c = G[-1], A + d * (t0 + .04)
                T.grid("jsode-t-metal", [[v + (v - c).normalized() * o - d * x for v in row] for x, o in ((-.003, 0), (-.003, .006), (.010, .007), (.013, .001))], bd)
            for j in (1, 3, 5, 7, 9):
                p, p2 = G[2][j], G[1][j]
                nn = (p - (A + d * (t0 + .022))).normalized()
                t = d.cross(nn).normalized()
                V = [p + nn * .004 + t * u * .005 + d * v * .012 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                T.add("jsode-u-cloth", V, T.outward([(0, 1, 2, 3)], V, A + d * t0), None, bd)
        K, N_ = Vector(J["shin" + q]), Vector(J["foot" + q])   # สายรัดแข้งสีคราม
        d = (N_ - K).normalized()
        for t in (.20, .80):
            G, _ = T.tube(T.bl[q], [K.lerp(N_, t + x) for x in (-.022, -.014, .014, .022)], [d] * 4, lambda k, a: (.012, .017, .017, .012)[k], 26, .16, sm_=4)
            T.grid("jtie-u-cloth", G, "body")
    # ---- ผม ----
    q = P[(hd > .9) & (Z > nz + .055)]
    hy = (q[:, 1].max() - q[:, 1].min()) / 2
    cy = (q[:, 1].max() + q[:, 1].min()) / 2
    zt = Z.max()
    th = np.arctan2(np.abs(X), -(Y - cy))
    line = lambda v: (hd > .9) & (Z > np.interp(th, [0, .55, .85, 1.15, 1.4, 1.62, 1.9, 2.3, 3.15], np.array(v)) + nz)
    cap = line([.092, .088, .074, .050, .032, .034, .004, -.030, -.042])
    shave = (Z > nz + .070) & (np.abs(X) < .066) & (Y < cy + .052)
    comb = lambda p: .0024 * math.sin(math.atan2(p[0], p[2] - zt + .05) * 34)
    T.region("jmage-h-hair", cap & ~shave, lambda p: .012, 5, comb, .005, keep=.005)
    T.region("jtail-h-hair", cap, lambda p: .011 + .004 * float(np.clip((p[2] - nz - .07) / .05, 0, 1)), 5, comb, .005, keep=.005)
    # มวยพับไปข้างหน้า
    T.cord("jmage-h-hair", [(0, cy + .078, zt - .052), (0, cy + .076, zt - .018), (0, cy + .060, zt + .016), (0, cy + .028, zt + .030), (0, cy - .010, zt + .026), (0, cy - .036, zt + .020)], [.020, .017, .016, .018, .017, .010], "head", 9)
    T.lathe("jmage-w-cloth", [(.018, -.004), (.021, -.002), (.021, .005), (.018, .007)], (0, cy + .076, zt - .010))
    # หางม้าสูง
    T.lathe("jtail-w-cloth", [(.018, -.008), (.023, -.005), (.023, .010), (.018, .013)], (0, cy + .046, zt + .008))
    R = random.Random(12)
    for i in range(15):
        a, b = R.uniform(0, 6.283), R.uniform(.2, 1)
        x, y = math.cos(a) * b, math.sin(a) * b
        L = R.uniform(.75, 1.15)
        T.cord("jtail-h-hair", [(x * .008, cy + .046 + y * .008, zt + .004), (x * .016, cy + .050 + y * .014, zt + .034), (x * .034, cy + .062 + y * .026, zt + .034 + .034 * L), (x * .050, cy + .088 + y * .034, zt + .030 + .030 * L), (x * .058, cy + .112 * L + y * .036, zt + .006)], [.008, .010, .009, .006, .001], "head", 5)
    # ผ้าคาดหัว
    cs = [(0, cy, nz + .060 + i * .0066) for i in range(7)]
    G, _ = T.tube(T.bh, cs, [axz] * 7, lambda i, a: .014 + .005 * math.sin(math.pi * i / 6) + .0025 * math.sin(i * 2.1 + a * 3), 40, .25)
    T.grid("jhach-w-cloth", G, "head", .004)
    T.ell("jhach-w-cloth", (-.074, cy + .058, nz + .082), (.018, .018, .016), "head")
    for s, L in ((1, .075), (-1, .10)):
        T.grid("jhach-w-cloth", [[Vector((-.080 - .030 * t + (.004 if s > 0 else -.004), cy + .064 + s * .018 * t + (j / 4 - .5) * (.022 + .012 * t), nz + .080 + (s * .05 * t if s > 0 else -L * t))) for j in range(5)] for t in [i / 5 for i in range(6)]][::-1], "head", .002)
    return T


# ---------- ลายกิโมโน วาดเป็นภาพแล้วอ่านสีรายจุด ----------
def kimono_image():
    from PIL import Image, ImageDraw
    S = 1024
    im = Image.new("RGB", (S * 2, S), "#96402b")
    im = im.resize((S * 4, S * 2))
    d0 = ImageDraw.Draw(im)

    class Dx:
        def __getattr__(s, k):
            f = getattr(d0, k)
            def g(P, *a, **q):
                P = [tuple(v * 2 for v in p) for p in P] if hasattr(P[0], "__len__") else [v * 2 for v in P]
                if "width" in q:
                    q["width"] *= 2
                return f(P, *a, **q)
            return g
    d = Dx()
    R = random.Random(5)
    for i in range(150):                                     # ลายเกล็ดคลื่นจาง
        x, y = R.uniform(0, S * 2), R.uniform(0, S * .62)
        for r in (30, 20, 10):
            d.arc((x - r, y - r, x + r, y + r), 180, 360, fill="#a9573a", width=4)
    def cloud(cx, y, w, h):
        for k in range(7):
            x = cx - w / 2 + w * k / 6
            r = h * R.uniform(.7, 1.15)
            d.ellipse((x - r, y - r * .8, x + r, y + r * .8), fill="#dcc9a0")
        d.rectangle((cx - w / 2, y, cx + w / 2, y + h * 1.2), fill="#dcc9a0")
    for cx, y, w, h in ((1024, 640, 420, 95), (560, 720, 460, 90), (1560, 700, 500, 100), (60, 740, 420, 90), (1990, 740, 420, 90)):
        cloud(cx, y, w, h)
    d.rectangle((0, 800, S * 2, S), fill="#22344f")            # คลื่นคราม
    for i in range(30):
        x = i * 72 - 20
        for r, c in ((78, "#e6dcc2"), (68, "#22344f"), (56, "#8fa3ae"), (50, "#22344f"), (36, "#c9c2ac"), (30, "#22344f")):
            d.ellipse((x - r, 815 + 26 * math.sin(i * 1.3) - r, x + r, 815 + 26 * math.sin(i * 1.3) + r), fill=c)
    for k in range(8):
        d.line([(x, 880 + k * 18 + 9 * math.sin(x * .02 + k)) for x in range(0, S * 2 + 1, 16)], fill="#7e93a3", width=4)
    def flower(x, y, r, c):
        for p in range(6):
            a = p * math.pi / 3 + .3
            d.ellipse((x + math.cos(a) * r - r * .72, y + math.sin(a) * r - r * .72, x + math.cos(a) * r + r * .72, y + math.sin(a) * r + r * .72), fill=c)
        d.ellipse((x - r * .55, y - r * .55, x + r * .55, y + r * .55), fill="#e2b254")
        for a in (.6, 2.4, 4.1):
            d.ellipse((x + math.cos(a) * r * 2.4 - r * .5, y + math.sin(a) * r * 2.4 - r * .5, x + math.cos(a) * r * 2.4 + r * .5, y + math.sin(a) * r * 2.4 + r * .5), fill="#4a6150")
    for x, y, r, c in ((900, 690, 30, "#b84a30"), (1150, 715, 34, "#c46a3a"), (600, 760, 32, "#b84a30"), (1500, 745, 34, "#c46a3a"), (420, 700, 24, "#e8dcc0"), (1720, 720, 30, "#b84a30"), (100, 760, 30, "#c46a3a"), (250, 330, 22, "#d8b06a"), (1350, 420, 22, "#e8dcc0"), (760, 260, 20, "#d8b06a"), (1800, 300, 22, "#e8dcc0")):
        flower(x, y, r, c)
    def crane(x, y, k, f=1):
        Q = lambda L: [(x + f * a * k, y + b * k) for a, b in L]
        d.polygon(Q([(-10, 0), (-70, -120), (-20, -95), (15, -130), (40, -90), (55, -20)]), fill="#efe6d2")
        d.polygon(Q([(20, -10), (120, -95), (95, -45), (140, -40), (70, 15)]), fill="#efe6d2")
        d.ellipse((x - 45 * k, y - 25 * k, x + 70 * k, y + 28 * k), fill="#efe6d2")
        d.line(Q([(-35, 0), (-80, 10), (-120, -6), (-150, 4)]), fill="#efe6d2", width=max(3, int(13 * k)))
        d.ellipse((x - f * 122 * k - 9 * k, y - 16 * k, x - f * 122 * k + 9 * k, y + 2 * k), fill="#b8321f")
        d.polygon(Q([(55, 0), (110, 22), (60, 26)]), fill="#22344f")
    crane(1090, 500, 1.05)
    crane(420, 480, .85, -1)
    crane(1640, 520, .9)
    return im.resize((S * 2, S), Image.LANCZOS)


def uv_kimono(T, waist):
    """พิกัดภาพลาย u รอบตัว v จากไหล่ถึงชาย"""
    for o in T.out:
        n = o["name"]
        if not n.endswith("-kimono"):
            continue
        U = []
        for i, p in enumerate(o["V"]):
            if n.startswith("fksk"):
                j = i % 73 if i < 73 * 34 else None
                a = 2 * math.pi * (j / 72) if j is not None else math.atan2(p.x, -p.y) % (2 * math.pi)
                b = a - 2 * math.pi if a > 5.84 else a
                U.append((.535 + b / (2 * math.pi) * .5, .80 * (p.z - .05) / (waist - .05)))
            elif n.startswith("fksl"):
                U.append(((.20 if p.x > 0 else .78) + p.y * .55, float(np.interp(p.z, [.60, 1.32], [0, .98]))))
            else:
                U.append((.5 + p.x * .62 + (.5 if p.y > .01 else 0) * 0, float(np.interp(p.z, [waist, 1.36], [.62, .99]))))
        o["U"], o["us"] = U, 1.0


def tailor_female_jp(D):
    T = Tailor(D, "female")
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz = D["nose"][2]
    hd = W[:, ix["head"]]
    X, Y, Z = P.T
    axz = (0, 0, 1)
    waist = J["hips"][2] + .085
    body_c = lambda z: (0, .006, z)
    hz = J["head"][2]
    foreH = W[:, [ix[b + q] for b in ("fore", "hand") for q in "LR"]].sum(1)
    armt = {}
    for q in "LR":
        A, B = np.array(J["arm" + q]), np.array(J["fore" + q])
        armt[q] = ((P - A) @ ((B - A) / np.linalg.norm(B - A))) / np.linalg.norm(B - A)
    at = np.where(X > 0, armt["L"], armt["R"])
    nk = np.hypot(X, (Y - .012) * .9)
    neck = (Z > hz - .060) & (nk < .072)
    V2 = (Y < -.02) & (np.abs(X) < np.interp(Z, [hz - .19, hz - .06], [.0, .058])) & (Z > hz - .19)
    m = (Z > waist - .02) & (hd < .30) & ~neck & ~V2 & (foreH < .02) & ((T.arm < .35) | (at < .30))
    T.region("fkbod-a-kimono", m, lambda p: float(np.interp(p[2], [.90, 1.05, 1.2, 1.35], [.024, .020, .015, .011])), 12, lambda p: .0026 * math.sin((p[0] * .7 + p[2]) * 60), .006)
    for s in (-1, 1):
        _collar(T, "fkcol-t-cloth", s, .024 + (.004 if s > 0 else 0), .022, J, waist + .10, k=.92)
        _collar(T, "fkcolw-w-cloth", s, .018 + (.003 if s > 0 else 0), .021, J, waist + .10, k=.70)
    zs = np.linspace(waist + .012, .058, 34)
    def off(i, a):
        u = i / 33
        b = a if a < math.pi else a - 2 * math.pi
        lap = .009 * float(np.clip((b + .42) / .03, 0, 1)) * float(np.clip((1.9 - b) / 1.2, 0, 1))
        return .016 + .012 * min(1, i / 6) + .020 * u ** 3 + lap + .0025 * math.sin(a * 5 + u * 3)
    G, _ = T.tube(T.bt, [body_c(max(z, .30)) for z in zs], [axz] * 34, off, 72, .4, sm_=12)
    i0 = int(np.argmin(np.abs(zs - .80)))
    ex = max(abs(v.x) for v in G[i0]) * .985
    fy, by = min(v.y for v in G[i0]), max(v.y for v in G[i0])
    for i, z in enumerate(zs):                               # ทรงตรงลู่เข้าปลาย
        f = float(np.clip((.93 - z) / .13, 0, 1))
        f = f * f * (3 - 2 * f)
        u = float(np.clip((.80 - z) / .74, 0, 1))
        for j, v in enumerate(G[i]):
            a = 2 * math.pi * j / 72
            b = a if a < math.pi else a - 2 * math.pi
            e = .008 * float(np.clip((b + .42) / .03, 0, 1)) * float(np.clip((1.9 - b) / 1.2, 0, 1)) + .0028 * math.sin(a * 5 + u * 3)
            ry = (-fy if math.cos(a) > 0 else by) * (1 - .04 * u) + e
            w_ = Vector(((ex * (1 - .13 * u) + e) * math.sin(a), -ry * math.cos(a), 0))
            v.x, v.y, v.z = v.x * (1 - f) + w_.x * f, v.y * (1 - f) + w_.y * f, z
    T.grid("fkskirt-a-kimono", G[::-1], skirt_bind, .006)
    # ถุงแขนยาวห้อยจากท่อนแขนบน
    for q, s in (("L", 1), ("R", -1)):
        _sleeve(T, "fkslv-a-kimono", q, s, 1.42, .012, .052, .018, 24, both=False)
        A, B = Vector(J["arm" + q]), Vector(J["fore" + q])
        rows = []
        for i in range(17):
            u = i / 16
            z = A.z - .20 - u * .50
            hw = .070 + .058 * u ** .8 - (.030 * max(0, u - .86) / .14)
            th = .046 * (1 - u * .72)
            cx = float(np.interp(z, [B.z, A.z], [B.x, A.x])) + s * (.012 + .012 * u)
            cy = float(np.interp(z, [B.z, A.z], [B.y, A.y])) + .020 * u
            rows.append([Vector((cx + th * math.sin(a) + .005 * math.sin(a * 3 + u * 9), cy - hw * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), z)) for a in [2 * math.pi * j / 26 for j in range(27)]])
        rows.append([Vector((r.x * .5 + rows[-1][0].x * .5 if False else (rows[-1][0].x + rows[-1][13].x) / 2, r.y, r.z - .002)) for r in rows[-1]])
        T.grid("fkslv-a-kimono", rows[::-1] if s > 0 else rows[::-1], [("arm" + q, .88), ("chest", .12)], .004)
        ft = (W[:, ix["foot" + q]] > .35) & (Z < .15)
        T.region("jtabi-w-cloth", ft, lambda p: .005, 3, None, .003, keep=.003)
    # โอบิกว้างกับปมหลัง
    G, _ = T.tube(T.bt, [body_c(waist - .012 + i * .0125) for i in range(13)], [axz] * 13, lambda i, a: .036 + .005 * math.sin(math.pi * i / 12) + (.006 if i in (5, 6) else 0), 48, .4, sm_=9)
    T.grid("fobi-s-brocade", G, [("spine", .6), ("hips", .4)], .008)
    G, _ = T.tube(T.bt, [body_c(waist - .040 + i * .010) for i in range(5)], [axz] * 5, lambda i, a: .030 + .006 * math.sin(math.pi * i / 4), 48, .4, sm_=9)
    T.grid("fkcol-t-cloth", G, "hips", .006)
    R, f, r = T.ring(T.bt, body_c(waist + .06), axz)
    yb = .006 + R[24] + .040
    G = []
    for i in range(9):
        t = i / 8 * 2 * math.pi
        G.append([Vector((x, yb + .034 + .036 * math.cos(t), waist + .070 + .086 * math.sin(t))) for x in (-.095, -.05, 0, .05, .095)])
    T.grid("fobi-s-brocade", G, "spine", .004)
    # ผมเกล้าทรงชิมาดะ
    q = P[(hd > .9) & (Z > nz + .05)]
    cy, zt = (q[:, 1].max() + q[:, 1].min()) / 2, Z.max()
    hy = (q[:, 1].max() - q[:, 1].min()) / 2
    th = np.arctan2(np.abs(X), -(Y - cy))
    cap = (hd > .9) & (Z > np.interp(th, [0, .55, .85, 1.15, 1.4, 1.62, 1.9, 2.3, 3.15], np.array([.080, .076, .062, .036, .012, .012, -.014, -.044, -.056])) + nz)
    def vol(p):
        a = abs(math.atan2(p[0], -(p[1] - cy)))
        h = float(np.clip((p[2] - nz - .02) / .07, 0, 1))
        return .012 + .026 * h * math.exp(-((a - 1.35) / .55) ** 2) + .024 * float(np.clip((p[2] - nz - .085) / .04, 0, 1)) + .016 * float(np.clip((a - 2.3) / .6, 0, 1)) * (1 - h)
    T.region("fshim-h-hair", cap, vol, 7, lambda p: .0018 * math.sin(math.atan2(p[0], p[2] - zt + .06) * 44), .006, keep=.006)
    T.ell("fshim-h-hair", (0, cy + .034, zt + .030), (.046, .058, .030), "head", seg=16)
    T.ell("fshim-h-hair", (0, cy + .066, zt + .008), (.034, .034, .036), "head", seg=14)
    T.cord("fshim-u-cloth", [(.047 * math.sin(a), cy + .040 + .012 * math.cos(a), zt + .030 + .026 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 17)], .005, "head", 5)
    G = [[Vector((.036 * math.sin(a) * (1 + .1 * k), cy - .014 - .006 * k, zt + .026 + (.030 + .012 * k) * math.cos(a))) for a in np.linspace(-1.1, 1.1, 11)] for k in (0, 1)]
    T.grid("fshim-t-gold", G, "head", .004)
    for s in (1, -1):
        T.cord("fshim-t-gold", [(s * .03, cy + .030, zt + .022), (s * .098, cy + .012, zt + .012)], [.0026, .0034], "head", 5)
        T.ell("fshim-t-gold", (s * .101, cy + .011, zt + .012), (.009, .009, .009), "head", seg=8)
        T.ell("fshim-u-cloth", (s * .072, cy - .030, zt - .004), (.013, .009, .013), "head", seg=8)
    uv_kimono(T, waist)
    return T
