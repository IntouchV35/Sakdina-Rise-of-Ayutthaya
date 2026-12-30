# char_wear_ay.py : ชุดเกราะนายทหารอยุธยา ยศพันถึงพระยา (อ้างอิงภาพ Character Concept Sheet)
import math

LOWER |= {'ychong', 'ychongC', 'ychongt', 'ytasL', 'ytasM', 'yfront', 'yquilt', 'ysash', 'ybelt', 'ybeltT'}


def _leaf(T, name, P, w, bind, lift=.004):
    """กระจังใบเทศ: P = จุดแกนกลางจากโคนถึงปลาย พร้อมแนวตั้งฉาก (p, n)"""
    n = len(P)
    G = []
    for i, (p, nn) in enumerate(P):
        t = (P[min(i + 1, n - 1)][0] - P[max(i - 1, 0)][0]).normalized()
        b = t.cross(nn).normalized()
        u = i / (n - 1)
        k = w * (math.sin(math.pi * min(1, .22 + u * .78)) ** .8 if u < 1 else 0)
        G.append([p + b * k * x + nn * lift * (1 - x * x) for x in (-1, -.6, 0, .6, 1)])
    V = [v for r in G for v in r]
    F = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n - 1) for j in range(4)]
    c = P[n // 2][0] - P[n // 2][1] * .1
    T.add(name, V, T.outward(F, V, c), [(j * w * .5, i * .012) for i in range(n) for j in range(5)], bind, .003)


def _rim(T, name, row, r, bind):
    T.cord(name, row, r, bind, 6)


def armour_ay(T, D):
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz, hz = D["nose"][2], J["head"][2]
    X, Y, Z, hd, at, foreH, nk = _masks(D, T)
    waist = J["hips"][2] + .085
    bc = lambda z: (0, float(np.interp(z, [.6, .95, 1.2, 1.4], [.0, .0, .005, .012])), z)
    q = P[(hd > .9) & (Z > nz + .055)]
    cy, zt = (q[:, 1].max() + q[:, 1].min()) / 2, Z.max()
    front = lambda x, z, o: (lambda h: Vector((x, (h[0].y if h[0] else -.10) - o, z)))(T.bt.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))))
    legc = lambda q_, z: Vector(J["shin" + q_]).lerp(Vector(J["foot" + q_]), float((J["shin" + q_][2] - z) / (J["shin" + q_][2] - J["foot" + q_][2])))
    neck = (Z > hz - .035) & (nk < .074)
    fold = lambda p: (.0024 * math.sin(math.atan2(p[0], -p[1]) * 8 + p[2] * 27) + .0020 * math.sin(p[2] * 52 + p[0] * 24)) * float(np.interp(p[2], [1.0, 1.1, 1.3, 1.42], [1, 1, .6, .2]))
    tm = (Z > waist - .05) & (hd < .30) & ~neck & (foreH < .02) & ((T.arm < .35) | (at < .30))
    # ---- เสื้อในแขนยาว ----
    for tag, mat in (("ytunC", "cloth"), ("ytunB", "brocade")):
        T.region(f"{tag}-u-{mat}", tm, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.014, .013, .012, .009])), 9, fold, .005)
        for q_, s in (("L", 1), ("R", -1)):
            _sleeve(T, f"{tag}-u-{mat}", q_, s, 1.62, .015, .020, .006, 24, both=False, bind=_armb(q_))
        G, _ = T.tube(T.all, [(0, .012, hz - .046 + i * .012) for i in range(5)], [AXZ] * 5, lambda i, a: (.018, .013, .011, .011, .010)[i], 36, .115, sm_=5)
        T.grid(f"{tag}-u-{mat}", G, [("chest", .5), ("head", .5)], .005)
        T.cord(f"{tag}-t-gold", G[-1], .0034, [("chest", .5), ("head", .5)], 5)
    # ---- เกราะอกเข้ารูป เอวคอด ----
    low = Z < hz - .080
    cm = (Z > waist - .012) & (hd < .14) & ((nk > .094) | low) & (T.arm < .22) & (Z < 1.425) & (np.abs(X) < .168)
    def plate(p):
        o = float(np.interp(p[2], [1.02, 1.10, 1.22, 1.32, 1.42], [.026, .024, .032, .034, .024]))
        if p[1] < 0:                                         # ลอนอกกับสันกลาง
            o += .009 * math.exp(-((abs(p[0]) - .070) / .045) ** 2 - ((p[2] - 1.290) / .045) ** 2)
            o += .005 * math.exp(-(p[0] / .012) ** 2) * float(np.clip((1.33 - p[2]) / .05, 0, 1))
        return o
    ridge = lambda p: .0022 * (1 if (p[2] * 22) % 1 < .16 else 0) * float(np.clip((1.20 - p[2]) / .03, 0, 1))
    for tag, mat in (("yplL", "leather"), ("yplM", "metal")):
        T.region(f"{tag}-a-{mat}", cm, plate, 11, ridge, .010)
        for s in (1, -1):                                    # หมุดกับขอบทองข้างลำตัว
            for i in range(6):
                z = waist + .045 + i * .045
                T.ell(f"{tag}-t-metal", front(s * (.112 + .004 * i), z, .030), (.0055, .0055, .0055), "body", 0, 6)
        for a0, zz in ((0, waist + .026), (1, waist + .072)):
            G, _ = T.tube(T.bt, [bc(zz + d) for d in (-.006, 0, .006)], [AXZ] * 3, lambda i, a: (.026, .031, .026)[i], 44, .4, sm_=5)
            T.grid(f"{tag}-t-metal", G, "body")
    # แผ่นทองกลางอกฉลุลาย
    G = []
    for i in range(13):
        t = i / 12
        z = 1.262 - (1.262 - waist - .085) * t
        w = .066 * (1 - .45 * t) * (1 if t < .9 else .82)
        G.append([front(x * w, z - .020 * (1 - abs(x)) * (t - .5) * 2, .037 + .006 * (1 - x * x)) for x in np.linspace(-1, 1, 9)])
    T.grid("yfil-t-gold", G[::-1], "body", .005)
    for s in (1, -1):
        _rim(T, "yfil-t-gold", [g[0 if s < 0 else -1] + Vector((0, -.003, 0)) for g in G], .0045, "body")
        for k, (x0, z0, r) in enumerate(((.108, 1.292, .026), (.098, 1.232, .022), (.088, 1.176, .018), (.080, 1.128, .015))):
            C = []                                           # ลายกนกข้างแผ่น
            for i in range(15):
                u = i / 14
                a = 1.1 + u * 5.2
                rr = r * (1 - u * .78)
                C.append(front(s * (x0 + rr * math.cos(a)), z0 + rr * 1.15 * math.sin(a), .0385))
            T.cord("yfil-t-gold", C, [.0046 * (1 - .6 * i / 14) for i in range(15)], "body", 5)
    # ---- สังวาลไขว้ ถักเกลียว กับประจำยามกลางอก ----
    for s in (1, -1):
        Q, N = _strap(T, "yjunk-f-leather", s, waist + .055, .001, .044)
        T.out.pop()
        n = len(Q)
        M_ = []
        for i in range(n):                                   # ละเอียดขึ้นสามเท่า
            for k in range(3):
                M_.append((Q[i].lerp(Q[(i + 1) % n], k / 3), N[i].lerp(N[(i + 1) % n], k / 3).normalized()))
        m = len(M_)
        for ph in (0, math.pi):
            C = []
            for i in range(m + 1):
                p, nn = M_[i % m]
                t = (M_[(i + 1) % m][0] - M_[(i - 1) % m][0]).normalized()
                b = t.cross(nn)
                a = i / m * 2 * math.pi * 15 + ph
                C.append(p + nn * (.0065 * math.sin(a) + (.004 if s > 0 else 0)) + b * .0065 * math.cos(a))
            T.cord("ysang-w-cloth", C, .0072, "body", 5)
    zc = 1.262
    c = front(0, zc, .060)
    for k, (r, o) in enumerate(((.052, 0), (.038, .008), (.024, .015))):
        V = [c + Vector((r * math.sin(a) * (1 if j % 2 == 0 else .74), -o, r * 1.05 * math.cos(a) * (1 if j % 2 == 0 else .74))) for j, a in enumerate([2 * math.pi * j / 8 for j in range(8)])]
        V2 = [v + Vector((0, .012, 0)) + (v - c) * .06 for v in V]
        F = [tuple(range(8))] + [(j, (j + 1) % 8, (j + 1) % 8 + 8, j + 8) for j in range(8)]
        T.add("ysang-t-gold", V + V2, T.outward(F, V + V2, c + Vector((0, .02, 0))), [(v.x, v.z) for v in V + V2], "chest")
    T.ell("ysang-w-stone", c + Vector((0, -.018, 0)), (.012, .008, .012), "chest", 0, 10)
    # ---- กรองคอทอง ----
    Lf = lambda b: float(np.interp(b, [0, .22, .55, 1.0, 1.5, 2.2, 3.15], [.170, .148, .122, .112, .108, .104, .112]))
    G = _fallcol(T, "ygor-t-gold", Lf, lambda u: .024 + .020 * min(1, u * 2.2), gap=0, z0=hz - .030, nu=80, th=.008)
    _rim(T, "ygor-t-gold", G[-1], .0062, "body")
    _rim(T, "ygor-t-gold", [v + Vector((0, 0, .004)) for v in G[5]], .0036, "body")
    for j in range(4, 80, 8):
        T.ell("ygor-t-gold", G[7][j] + Vector((0, 0, .002)), (.007, .007, .007), "body", 0, 6)
    # ---- เกราะบ่า ----
    for s, q_ in ((1, "L"), (-1, "R")):
        A, B, C_ = Vector(J["arm" + q_]), Vector(J["fore" + q_]), Vector(J["hand" + q_])
        d = (B - A).normalized()
        ac = s * math.pi / 2
        lim = lambda i_, R: [min(x, .062) for x in R]
        for tag, ca, cm_, la, lm, n in (("yshL", "a", "leather", "a", "leather", 1), ("yshM", "a", "metal", "a", "metal", 3), ("yshG", "t", "gold", "t", "gold", 3)):
            G, _ = T.tube(T.ba[q_], [A + d * x for x in (-.066, -.052, -.030, -.004, .022, .044, .050)], [d] * 7, lambda k, a: (-.034, .000, .024, .035, .038, .040, .036)[k] + .004 * math.cos(a - ac), 36, .2, ac - 1.95, ac + 1.95, 26, 6, fix=lim)
            b0 = [("arm" + q_, .50), ("chest", .50)]
            T.grid(f"{tag}-{ca}-{cm_}", G[::-1], b0, .008)
            _rim(T, f"{tag}-t-gold", G[-1], .0050, b0)
            _leaf(T, f"{tag}-t-gold", [(lambda p: (p + (p - (A + d * x)).normalized() * .004, (p - (A + d * x)).normalized()))(G[k][13]) for k, x in ((5, .044), (4, .022), (3, -.004), (2, -.030), (1, -.052))], .026, b0, .007)
            for i in range(n):
                t0 = .040 + i * .030
                G, _ = T.tube(T.ba[q_], [A + d * (t0 + x) for x in (0, .006, .022, .040, .043)], [d] * 5, lambda k, a: .026 + .0025 * i + (.004, .008, .011, .015, .010)[k], 36, .2, ac - 1.62, ac + 1.62, 20, 6, fix=lim)
                bd = [("arm" + q_, .66 + .08 * i), ("chest", .34 - .08 * i)]
                T.grid(f"{tag}-{la}-{lm}", G[::-1], bd, .005)
                _rim(T, f"{tag}-t-gold", G[3], .0036, bd)
        # ---- ปลอกแขน ----
        L = (C_ - B).length
        d = (C_ - B).normalized()
        ts = [.20, .22, .34, .50, .66, .82, .94, .955]
        for tag, mat in (("ybraL", "leather"), ("ybraM", "metal")):
            G, _ = T.tube(T.ba[q_], [B + d * L * t for t in ts], [d] * 8, lambda k, a: (.029, .034, .031, .028, .026, .027, .031, .026)[k], 28, .15, sm_=5)
            for j, v in enumerate(G[0]):                     # ปลายแหลมขึ้นศอกด้านนอก
                a = 2 * math.pi * j / 28
                up = max(0, math.cos(a - ac)) ** 3 * .050
                G[0][j] = v - d * up
                G[1][j] = G[1][j] - d * up
            T.grid(f"{tag}-a-{mat}", G[::-1], _armb(q_), .005)
            _rim(T, f"{tag}-t-gold", G[1], .0042, _armb(q_))
            _rim(T, f"{tag}-t-gold", G[6], .0042, _armb(q_))
            if mat == "metal":
                T.ell(f"{tag}-a-{mat}", B + Vector((s * .030, .034, .004)), (.040, .036, .044), [("arm" + q_, .5), ("fore" + q_, .5)], 0, 14)
                T.ell(f"{tag}-t-gold", B + Vector((s * .046, .056, .004)), (.013, .013, .013), [("arm" + q_, .5), ("fore" + q_, .5)], 0, 8)
        j0 = int(round((ac % (2 * math.pi)) / (2 * math.pi) * 28)) % 28
        G, _ = T.tube(T.ba[q_], [B + d * L * t for t in (.10, .16, .26, .38, .50, .60)], [d] * 6, lambda k, a: .037, 36, .15, ac - .85, ac + .85, 10, 5)
        for k, g in enumerate(G):                            # แผ่นทองรูปใบโพ
            w = (.10, .62, 1.0, .92, .55, .04)[k]
            m = g[5]
            G[k] = [m + (v - m) * w for v in g]
        T.grid("ybrag-t-gold", G[::-1], _armb(q_), .004)
        # ---- รองเท้าหุ้มข้อกับเกราะแข้ง ----
        S, ys = _shoe(T, "yboot-f-leather", q_, .004, .008)
        m = (Z < .475) & (Z > .062) & ((W[:, ix["shin" + q_]] + W[:, ix["foot" + q_]]) > .6)
        T.region("yboot-f-leather", m, lambda p: .013, 6, lambda p: .0016 * math.sin(p[2] * 70 + p[0] * 20), .005)
        for z in (.120, .235, .345):
            G, _ = T.tube(T.bl[q_], [legc(q_, z + x) for x in (-.010, -.008, .008, .010)], [AXZ] * 4, lambda k, a: (.014, .020, .020, .014)[k], 26, .2, sm_=4)
            T.grid("yboot-u-leather", G, "body")
        zs = [.085, .095, .16, .24, .32, .39, .435, .445]
        pk = lambda k, a: (0, 0, 0, 0, .01, .035, .062, .064)[k] * max(0, math.cos(a)) ** 2
        for tag, mat in (("ygreL", "leather"), ("ygreM", "metal")):
            G, _ = T.tube(T.bl[q_], [legc(q_, z) for z in zs], [AXZ] * 8, lambda k, a: (.022, .027, .024, .023, .024, .027, .034, .030)[k] + .008 * max(0, math.cos(a)) ** 8, 32, .2, -1.45, 1.45, 18, 5)
            for k in range(8):
                for j, v in enumerate(G[k]):
                    a = -1.45 + 2.9 * j / 18
                    v.z += pk(k, a)
                    v.y -= pk(k, a) * .16
            bd = "shin" + q_
            T.grid(f"{tag}-a-{mat}", G, bd, .006)
            for row in (G[1], G[6], [g[0] for g in G], [g[-1] for g in G]):
                _rim(T, f"{tag}-t-gold", row, .0044, bd)
        G, _ = T.tube(T.bl[q_], [legc(q_, z) for z in (.255, .30, .35, .40, .435)], [AXZ] * 5, lambda k, a: (.030, .031, .033, .036, .041)[k] + .008 * max(0, math.cos(a)) ** 8, 32, .2, -1.05, 1.05, 14, 5)
        for k in range(5):
            w = (.05, .45, .78, .95, 1)[k]
            for j in range(15):
                a = (-1.05 + 2.1 * j / 14)
                G[k][j].z += (0, .004, .018, .038, .058)[k] * max(0, math.cos(a)) ** 2
                G[k][j].y -= (0, 0, .002, .005, .009)[k] * max(0, math.cos(a)) ** 2
            m_ = G[k][7].copy()
            G[k] = [m_ + (v - m_) * w for v in G[k]]
        T.grid("ygreg-t-gold", G, "shin" + q_, .004)
    # ---- โจงกระเบนพองรัดใต้เข่า ----
    cut = .440
    zz, ov = [cut, .458, .51, .60, .72, .84, .94, waist], [.010, .034, .070, .078, .066, .046, .025, .008]
    dr = lambda p: (.0125 * math.sin(math.atan2(p[0] - math.copysign(.1, p[0]), -p[1]) * 7 + abs(p[0]) * 10 + p[2] * 22) + .0055 * math.sin(p[2] * 58 - abs(p[0]) * 40)) * float(np.interp(p[2], [cut, .50, .85, 1.0], [.5, 1, 1, .2]))
    for tag, mat in (("ychongC", "cloth"), ("ychong", "brocade")):
        T.region(f"{tag}-p-{mat}", (Z < waist + .012) & (Z > cut) & (T.arm < .02), lambda p: float(np.interp(p[2], zz, ov)), 7, dr, .007, cyl=lambda p: (math.atan2(p[0] - math.copysign(.09, p[0]), -p[1]) * .11, p[2]))
    def lb(p, w, ix_):                                       # ผ้าขาซ้ายตามขาซ้าย ผ้าขาขวาตามขาขวา
        o = w.copy()
        me_, ot = ("L", "R") if p.x > 0 else ("R", "L")
        for b in ("thigh", "shin", "foot"):
            o[ix_[b + me_]] += o[ix_[b + ot]]
            o[ix_[b + ot]] = 0
        k = float(np.clip(1 - abs(p.x) / .045, 0, 1)) * float(np.clip((p.z - .70) / .10, 0, 1))
        o *= 1 - k * .8
        o[ix_["hips"]] += k * .8
        return o
    mk = (Z < waist + .012) & (Z > cut) & (T.arm < .02)
    vs = sorted({v for f in T.F if all(mk[v] for v in f) for v in f})
    for o in T.out:
        if o["name"].startswith("ychong"):
            o["bind"] = lb
            for i_, v in enumerate(o["V"][:len(vs)]):        # ผ้าด้านในขาไม่ล้ำไปอีกข้าง
                x0, z0 = P[vs[i_]][0], P[vs[i_]][2]
                if z0 < .80 and v.x * (1 if x0 > 0 else -1) < .006:
                    v.x = .006 if x0 > 0 else -.006
    for q_ in "LR":
        G, _ = T.tube(T.bl[q_], [legc(q_, z) for z in (.418, .424, .440, .456, .464)], [AXZ] * 5, lambda i, a: (.010, .021, .024, .022, .012)[i], 30, .2, sm_=5)
        T.grid("ychongt-t-gold", G, "body")
    # ---- ผ้าคาดเอวกับปั้นเหน่ง ----
    G, _ = T.tube(T.bt, [bc(waist - .050 + i * .0105) for i in range(12)], [AXZ] * 12, lambda i, a: .036 + .010 * math.sin(math.pi * i / 11) + .0036 * math.sin(i * 1.9 + math.sin(a * 2) * 1.5), 48, .4)
    T.grid("ysash-w-cloth", G, "hips", .007)
    yf = -(T.ring(T.bt, bc(waist), AXZ)[0][0])
    for s, L in ((1, .20), (-1, .17)):                       # ปลายผ้าข้างปม
        T.grid("ysash-w-cloth", [[Vector((s * (.070 + .020 * t) + (j / 6 - .5) * (.050 + .020 * t), yf - .056 - .022 * min(1, t * 2) - .005 * math.cos(j * 2.1), waist - .02 - L * t)) for j in range(7)] for t in [i / 7 for i in range(8)]][::-1], "hips", .003)
    G, _ = T.tube(T.bt, [bc(waist - .006 + x) for x in (-.027, -.024, -.012, 0, .012, .024, .027)], [AXZ] * 7, lambda i, a: (.046, .054, .053, .056, .053, .054, .046)[i], 48, .4, sm_=5)
    T.grid("ybelt-t-gold", G, "hips", .004)
    c = Vector((0, yf - .058, waist - .006))
    for r, o in ((.050, .004), (.040, .011), (.027, .016), (.014, .022)):
        n = 28
        V = [c + Vector((r * 1.12 * math.sin(2 * math.pi * j / n), -o, r * math.cos(2 * math.pi * j / n))) for j in range(n)]
        V2 = [v + Vector((0, .010, 0)) + (v - c) * .05 for v in V]
        F = [tuple(range(n))] + [(j, (j + 1) % n, (j + 1) % n + n, j + n) for j in range(n)]
        T.add("ybelt-t-gold", V + V2, T.outward(F, V + V2, c + Vector((0, .02, 0))), [(v.x, v.z) for v in V + V2], "hips")
    for j in range(12):
        a = 2 * math.pi * j / 12
        T.ell("ybelt-t-gold", c + Vector((.050 * math.sin(a), -.010, .045 * math.cos(a))), (.0062, .0062, .0062), "hips", 0, 6)
    for s in (1, -1):                                        # พู่ห้อย
        p = Vector((s * .112, front(s * .112, waist, .064).y, waist - .010))
        T.cord("ybeltT-t-gold", [p + Vector((.010 * math.sin(a), -.004, .010 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 13)], .0032, "hips", 5)
        T.cord("ybeltT-t-gold", [p + Vector((0, -.004, -.008)), p + Vector((0, -.010, -.045))], .0036, "hips", 5)
        T.lathe("ybeltT-t-gold", [(.002, -.140), (.017, -.138), (.015, -.095), (.011, -.076), (.015, -.066), (.011, -.052), (.003, -.044)], p + Vector((0, -.012, 0)), seg=12, bind="hips")
    # ---- เกราะสะโพกแยกสองข้าง เปิดหน้าเปิดหลัง ----
    def hipb(q_):
        def f(p, w, ix_):
            o = np.zeros(len(w))
            t = float(np.clip((waist - .05 - p.z) / .26, 0, 1)) * .55
            o[ix_["hips"]], o[ix_["thigh" + q_]] = 1 - t, t
            return o
        return f
    for tag, mat, n in (("ytasL", "leather", 3), ("ytasM", "metal", 4)):
        for s, q_ in ((1, "L"), (-1, "R")):
            ac = s * math.pi / 2
            H = .270 / n
            for i in range(n):
                z0 = waist - .030 - i * H * .90
                zs = [z0, z0 - H * .08, z0 - H * .55, z0 - H * 1.0, z0 - H * 1.06]
                sp = 1.12 - .035 * i
                G, _ = T.tube(T.bt, [bc(max(z, .82)) for z in zs], [AXZ] * 5, lambda k, a: .040 + .013 * i * (4 / n) + (.0, .006, .010, .015, .012)[k], 60, .4, ac - sp, ac + sp, 20, 7)
                for k, z in enumerate(zs):
                    for j, v in enumerate(G[k]):
                        e = abs(j / 10 - 1)
                        v.z = z + (.016 * e ** 6 if k > 1 else 0)     # มุมล่างมน
                T.grid(f"{tag}-a-{mat}", G[::-1], hipb(q_), .006)
                for row in (G[3], [g[0] for g in G], [g[-1] for g in G]):
                    _rim(T, f"{tag}-t-gold", row, .0040, hipb(q_))
                for j in (2, 6, 14, 18):
                    v = G[1][j]
                    T.ell(f"{tag}-t-gold", v + Vector((v.x, v.y, 0)).normalized() * .003 - Vector((0, 0, .010)), (.0050, .0050, .0050), hipb(q_), 0, 6)
                if mat == "metal" and i in (0, n - 1):
                    v = [G[k][10] for k in range(5)]
                    nn = Vector((v[2].x, v[2].y, 0)).normalized()
                    _leaf(T, f"{tag}-t-gold", [(p + nn * .004, nn) for p in v[::-1]], .030, hipb(q_), .006)
    # ---- ชายผ้าหน้าผืนแคบ ขอบทอง ชายครุย ----
    def fb(p, w, ix_):
        o = np.zeros(len(w))
        t = float(np.clip((.96 - p.z) / .12, 0, 1))
        o[ix_["hips"]], o[ix_["capeF"]] = 1 - t, t
        return o
    yy = lambda z: -(T.ring(T.bt, bc(max(z, .83)), AXZ)[0][0]) - float(np.interp(z, [.50, .75, .95, 1.03], [.088, .092, .066, .050]))
    G, E1, E2 = [], [], []
    for i in range(16):
        t = i / 15
        z = waist - .030 - .455 * t
        w = .070 + .018 * t
        y = yy(z)
        G.append([Vector((x * w, y - .0055 * math.cos(x * 7.5) + .012 * x * x, z)) for x in np.linspace(-1, 1, 15)])
    T.grid("yfront-u-brocade", G[::-1], fb, .004)
    for e in (0, 1):
        T.grid("yfront-t-gold", [[g[j] + Vector((0, -.003, 0)) for j in ((0, 1, 2) if e == 0 else (12, 13, 14))] for g in G][::-1], fb, .002)
    T.grid("yfront-t-gold", [[v + Vector((0, -.004, 0)) for v in g] for g in G[-3:]][::-1], fb, .002)
    for j in range(29):
        k = j / 2
        a = G[-1][int(k)].lerp(G[-1][min(14, int(k) + 1)], k - int(k))
        T.cord("yfront-t-cloth", [a, a + Vector((.002 * ((j % 3) - 1), 0, -.036))], [.0034, .0016], fb, 4)
    # ---- ผ้านวมปิดหลัง ----
    zs = np.linspace(waist - .030, .770, 8)
    G, _ = T.tube(T.bt, [bc(max(z, .82)) for z in zs], [AXZ] * 8, lambda k, a: .036 + .044 * (k / 7) ** .8, 60, .4, math.pi - .66, math.pi + .66, 16, 7)
    for k, z in enumerate(zs):
        for j, v in enumerate(G[k]):
            v.z = z + .020 * (abs(j / 8 - 1) ** 4) * k / 7
    T.grid("yquilt-u-quilt", G[::-1], skirt_bind, .008)
    for row in (G[-1], [g[0] for g in G], [g[-1] for g in G]):
        _rim(T, "yquilt-t-gold", row, .0042, skirt_bind)
    # ---- หมวกศึกปีกกว้างยอดแหลม ----
    zb = nz + .076
    rx, ry = .104, .121
    prof = [(1.0, -.004), (1.015, .010), (.995, .032), (.93, .060), (.80, .088), (.60, .112), (.36, .130), (.14, .140)]
    ringh = lambda r, z, o=0, n=44: [Vector((math.sin(a) * (rx * r + o), cy - math.cos(a) * (ry * r + o), zb + z)) for a in [2 * math.pi * j / n for j in range(n + 1)]]
    for tag, mat in (("yhelL", "leather"), ("yhelM", "metal")):
        T.grid(f"{tag}-a-{mat}", [ringh(r, z) for r, z in prof], "head")
        T.grid(f"{tag}-a-{mat}", [ringh(1, -.034, .078), ringh(1, -.030, .080), ringh(1, -.013, .048), ringh(1, -.001, .018), ringh(1, .006, 0)], "head")
        T.grid(f"{tag}-a-{mat}", [ringh(.96, -.004), ringh(1, -.008, .018), ringh(1, -.020, .048), ringh(1, -.036, .078)], "head")
        _rim(T, f"{tag}-t-gold", ringh(1, -.033, .080), .0046, "head")
        T.grid(f"{tag}-t-gold", [ringh(1.0, -.002, .001), ringh(1.012, .001, .005), ringh(1.015, .012, .006), ringh(1.012, .020, .001)], "head")
        for i in range(8):
            a = 2 * math.pi * (i + .5) / 8
            T.cord(f"{tag}-t-gold", [Vector((math.sin(a) * rx * r * 1.004, cy - math.cos(a) * ry * r * 1.004, zb + z)) for r, z in prof[2:]], .0034, "head", 5)
        T.lathe(f"{tag}-t-gold", [(.036, .126), (.038, .134), (.026, .142), (.014, .148), (.020, .156), (.022, .164), (.013, .176), (.008, .182), (.011, .190), (.006, .200), (.004, .216), (.0008, .236)], (0, cy, zb), 1, 1, 18)
        # แก้มกับผ้าปกคอ
        G = []
        for i in range(8):
            t = i / 7
            G.append([Vector((math.sin(a) * (rx + .006 + .050 * t ** 1.3), cy - math.cos(a) * (ry + .004 + .030 * t ** 1.3) + .004 * math.sin(j * 1.3) * t, zb + .002 - .205 * t)) for j, a in enumerate([1.62 + (2 * math.pi - 3.24) * j / 30 for j in range(31)])])
        def nb(p, w, ix_):
            o = np.zeros(len(w))
            t = float(np.clip((p.z - (hz - .02)) / .09, 0, 1))
            o[ix_["head"]], o[ix_["chest"]] = .35 + .65 * t, .65 - .65 * t
            return o
        T.grid(f"{tag}-u-cloth", G[::-1], nb, .005)
        _rim(T, f"{tag}-t-gold", G[-1], .0036, nb)
    for s in (1, -1):                                        # แผ่นแก้มทอง
        T.grid("yheld-t-gold", [[Vector((s * (.0985 - .010 * v + .006 * math.sin(math.pi * u)), cy - .030 + (u - .5) * .058 * (1 - .55 * v ** 2) - .006 * v, zb - .004 - .100 * v)) for u in np.linspace(0, 1, 6)] for v in np.linspace(0, 1, 7)][::s], "head", .005)
    sur = lambda a, r, z: (Vector((math.sin(a) * rx * r, cy - math.cos(a) * ry * r, zb + z)), Vector((math.sin(a), -math.cos(a), .35)).normalized())
    for i in range(12):                                      # กระจังทองรอบหมวก
        a = 2 * math.pi * i / 12
        big = i % 3 == 0
        L = 5 if big else 3
        _leaf(T, "yheld-t-gold", [(p + n_ * .004, n_) for p, n_ in (sur(a, r, z) for r, z in ([(1.015, .016), (.995, .034), (.93, .060), (.84, .080), (.70, .101)] if big else [(1.015, .016), (1.0, .028), (.955, .050)]))], .026 if big else .018, "head", .006)
