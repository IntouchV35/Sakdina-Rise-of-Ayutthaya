# char_wear_th.py : ฤๅษีตาไฟ (h*) และออกญาวัง (k*) ตามภาพอ้างอิงของผู้ใช้
import math

LOWER |= {'hrobe', 'kchong', 'hskirt', 'hrope', 'htail', 'hpouch', 'ktunt', 'ksash', 'kkruit', 'kbelt'}


def special_th(T, D):
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz, hz = D["nose"][2], J["head"][2]
    X, Y, Z, hd, at, foreH, nk = _masks(D, T)
    waist = J["hips"][2] + .085
    bc = lambda z: (0, float(np.interp(z, [.6, .95, 1.2, 1.4], [.0, .0, .005, .012])), z)
    q = P[(hd > .9) & (Z > nz + .055)]
    cy, zt = (q[:, 1].max() + q[:, 1].min()) / 2, Z.max()
    def ray(x, z, o, side=-1):
        h = T.bt.ray_cast(Vector((x, side * .6, z)), Vector((0, -side, 0)))
        return Vector((x, (h[0].y if h[0] else side * .09) + side * o, z))
    legc = lambda q_, z: Vector(J["shin" + q_]).lerp(Vector(J["foot" + q_]), float((J["shin" + q_][2] - z) / (J["shin" + q_][2] - J["foot" + q_][2])))
    neck = (Z > hz - .035) & (nk < .074)
    fold = lambda p: (.0040 * math.sin(math.atan2(p[0], -p[1]) * 7 + p[2] * 30 - p[0] * 20) + .0026 * math.sin(p[2] * 48 + p[0] * 40)) * float(np.interp(p[2], [1.0, 1.1, 1.3, 1.42], [1, 1, .7, .3]))
    tm = (Z > waist - .05) & (hd < .30) & ~neck & (foreH < .02) & ((T.arm < .35) | (at < .30))
    # ================= ฤๅษีตาไฟ =================
    dg = Z < 1.335 + 1.10 * X                                   # ห่มเฉวียงบ่า เปิดไหล่ขวา
    T.region("hrobe-r-cloth", tm & (dg | (X > .085)), lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.026, .024, .020, .014])), 9, fold, .007)
    _sleeve(T, "hslv-r-cloth", "L", 1, .98, .024, .046, .10, 26, bind=_armb("L"))
    zs = [waist + .010, waist - .03, .95, .90, .84, .78, .72]
    G, _ = T.tube(T.bt, [bc(max(z, .80)) for z in zs], [AXZ] * 7, lambda i, a: (.028, .036, .046, .058, .066, .072, .076)[i] + .0075 * math.sin(a * 9 + .5) * i / 6, 60, .4, sm_=6)
    for i, z in enumerate(zs):
        for j, v in enumerate(G[i]):
            v.z = z - .018 * math.sin(j / 60 * 6.283 * 2 + 1) * i / 6
    T.grid("hskirt-r-cloth", G[::-1], skirt_bind, .007)
    yf = -(T.ring(T.bt, bc(waist), AXZ)[0][0])
    # หนังเสือพาดบ่าซ้าย หน้าถึงใต้เอว หลังถึงเข่า
    top = T.bt.ray_cast(Vector((.105, .015, 1.8)), Vector((0, 0, -1)))[0].z
    rows = []
    for t in np.linspace(0, 1, 15):
        z, x0 = .79 + (top - .035 - .79) * t, .050 + .055 * t
        w = .068 + .012 * t
        o = float(np.interp(z, [.80, .95, 1.05, 1.2, 1.4], [.118, .104, .076, .064, .056]))
        rows.append([ray(x0 + w * u, max(z, .86), o) * 1 + Vector((0, 0, z - max(z, .86))) for u in np.linspace(-1, 1, 9)])
    for y, dz in ((-.045, .046), (.012, .056), (.070, .042)):
        rows.append([Vector((.108 + .080 * u, y, top + dz - .020 * u - .010 * u * u)) for u in np.linspace(-1, 1, 9)])
    for t in np.linspace(0, 1, 15):
        z, w = top - .035 - (top - .035 - .56) * t, .082 + .050 * t
        o = float(np.interp(z, [.56, .85, 1.0, 1.2, 1.4], [.135, .118, .088, .070, .058]))
        rows.append([ray(min(.118 + w * u - .02 * t, .165), max(z, .86), o, 1) + Vector((0, 0, z - max(z, .86))) for u in np.linspace(-1, 1, 9)])
    for _ in range(4):
        rows = [rows[0]] + [[(rows[i - 1][j] + rows[i][j] * 2 + rows[i + 1][j]) / 4 for j in range(9)] for i in range(1, len(rows) - 1)] + [rows[-1]]
    def shawl(p, w, ix_):
        o = np.zeros(len(w))
        k = float(np.clip((waist + .02 - p.z) / .18, 0, 1))
        c = float(np.clip((p.z - 1.05) / .12, 0, 1))
        o[ix_["hips"]] = k + (1 - k) * (1 - c) * .4
        o[ix_["spine"]] = (1 - k) * (1 - c) * .6
        o[ix_["chest"]] = (1 - k) * c
        return o
    T.grid("htig-t-tiger", rows, shawl, .008)
    edge = [r[0] for r in rows] + rows[-1][1:] + [r[-1] for r in rows[::-1]] + rows[0][::-1][1:]
    T.cord("htig-w-fur", edge, .0095, shawl, 6)
    # เชือกคาดเอว ชายผ้า ถุงยา
    for k, (dz, o) in enumerate(((.020, .034), (.004, .037), (-.012, .035), (-.026, .036))):
        G, _ = T.tube(T.bt, [bc(waist + dz)], [AXZ], lambda i, a: o + .002 * math.sin(a * 3 + k), 48, .4)
        T.cord("hrope-s-straw", G[0], .0072, "hips", 6)
    G = [[Vector((-.035 + (j / 6 - .5) * (.075 + .03 * t), yf - .058 - .030 * min(1, t * 2) - .006 * math.cos(j * 2.2), waist + .015 - .30 * t)) for j in range(7)] for t in [i / 9 for i in range(10)]]
    T.grid("htail-r-cloth", G[::-1], "hips", .005)
    for j in range(13):
        a = G[-1][j // 2]
        T.cord("htail-r-cloth", [a + Vector((.006 * (j % 2), 0, 0)), a + Vector((.006 * (j % 2), 0, -.022))], [.003, .0014], "hips", 4)
    def pouch(c, r, m="leather"):
        T.lathe(f"hpouch-f-{m}", [(.002, -r * 1.35), (r * .7, -r * 1.25), (r, -r * .65), (r * .92, -r * .1), (r * .42, r * .42), (r * .30, r * .52), (r * .55, r * .95), (r * .3, r * .8)], c, seg=14, bind="hips")
        T.cord("hrope-s-straw", [Vector(c) + Vector((r * .36 * math.sin(a), r * .36 * math.cos(a), r * .5)) for a in np.linspace(0, 6.283, 13)], .0034, "hips", 5)
        T.cord("hrope-s-straw", [Vector(c) + Vector((0, 0, r * .6)), Vector((c[0], c[1] + .008, waist - .01))], .003, "hips", 4)
    sx = lambda s, a, o: (lambda v: (v.x, v.y))(T.tube(T.bt, [bc(waist - .06)], [AXZ], lambda i, a_: o, 48, .4)[0][0][int(a / 6.283 * 48) % 48])
    for a, r, dz, o in ((5.10, .044, -.080, .100), (1.05, .027, -.085, .088), (1.35, .031, -.105, .096)):
        x, y = sx(1, a, o)
        pouch((x, y, waist + dz), r)
    x, y = sx(1, .62, .098)                                     # แผ่นยันต์ไม้
    T.lathe("hpouch-f-wood", [(.001, -.055), (.017, -.052), (.017, -.004), (.001, 0)], (x, y, waist - .055), 1, .45, 8, "hips")
    # ลูกประคำ
    def beads(nm, L, r, bind, step=2.05):
        d, out = 0, [L[0]]
        for a, b in zip(L, L[1:]):
            n = (b - a).length
            while d + n >= r * step:
                a = a + (b - a) * ((r * step - d) / n)
                out.append(a)
                n, d = (b - a).length, 0
            d += n
        for p in out:
            T.ell(nm, p, (r, r, r), bind, 0, 7)
    for zl, wd, r, o in ((1.155, .080, .0100, .046), (1.255, .066, .0086, .040)):
        L = []
        for i in range(41):
            a = math.pi * 2 * i / 40
            u = (1 - math.cos(a)) / 2                           # 0 = หลังคอ 1 = ล่างสุดด้านหน้า
            x = -wd * math.sin(a) * (1 + .25 * math.sin(math.pi * u))
            if u < .28:
                p = Vector((x * .92, .070 - .33 * u, hz - .020 + .015 * (1 - u)))
            else:
                p = ray(x, hz - .035 - (hz - .035 - zl) * ((u - .28) / .72) ** 1.15, o + float(np.interp(x, [.0, .035], [0, .030])))
            L.append(p)
        for _ in range(3):
            L = [L[0]] + [(L[i - 1] + L[i] * 2 + L[i + 1]) / 4 for i in range(1, 40)] + [L[-1]]
        beads("hbead-f-wood", L, r, "chest")
        if r > .009:
            T.ell("hbead-s-wood", L[20] + Vector((0, -.002, -.022)), (.013, .010, .018), "chest", 0, 8)
    def wrist(q_, t, o, r, k=2):
        A, B = Vector(J["fore" + q_]), Vector(J["hand" + q_])
        d = (B - A).normalized()
        for i in range(k):
            G, _ = T.tube(T.ba[q_], [A.lerp(B, t - i * .085)], [d], lambda i_, a: o, 28, .2)
            beads("hbead-f-wood", G[0], r, "fore" + q_)
    wrist("R", .93, .009, .0078)
    wrist("L", .93, .009, .0078)
    A, B = Vector(J["armR"]), Vector(J["foreR"])
    G, _ = T.tube(T.ba["R"], [A.lerp(B, .62)], [(B - A).normalized()], lambda i_, a: .009, 30, .2)
    beads("hbead-f-wood", G[0], .0080, "armR")
    for q_ in "LR":
        for k in range(3):
            G, _ = T.tube(T.bl[q_], [legc(q_, .118 + k * .013)], [AXZ], lambda i, a: .006, 24, .2)
            T.cord("hrope2-s-straw", G[0], .0055, "shin" + q_, 5)
    # ชฎาหนังเสือ
    zb = nz + .058
    rx, ry = .096, .113
    lean = lambda z: (.030 * (max(0, z) / .27) ** 1.6, .020 * (max(0, z) / .27) ** 1.5)
    rg_ = lambda r, z, n=40, o=0, tl=0: [Vector((lean(z)[0] + math.sin(a) * (rx * r + o), cy + lean(z)[1] - math.cos(a) * (ry * r + o), zb + z + tl * math.sin(a) + tl * .5 * math.cos(a))) for a in [2 * math.pi * j / n for j in range(n + 1)]]
    T.grid("hcap-t-tiger", [rg_(r, z, tl=.030 * max(0, (z - .20) / .07)) for r, z in ((1.0, 0), (1.03, .030), (1.0, .062), (.90, .095), (.74, .130), (.58, .165), (.49, .195), (.47, .222), (.52, .250), (.60, .272), (.56, .271), (.44, .245), (.36, .215), (.02, .200))], "head")
    for z, r, w_, o in ((.004, 1.0, .013, .006), (.052, 1.012, .011, .006), (.215, .475, .009, .005)):
        T.grid("hcap-u-gold", [rg_(r, z - w_, o=0), rg_(r, z - w_, o=o), rg_(r, z, o=o + .003), rg_(r, z + w_, o=o), rg_(r, z + w_, o=0)], "head")
        for j in range(0, 40, 2):
            T.ell("hcap-u-gold", rg_(r, z, o=o + .004)[j], (.0042, .0042, .0042), "head", 0, 5)
    T.cord("hcap-u-gold", rg_(.60, .273, o=.001, tl=.030), .0052, "head", 6)
    for s in (1, -1):                                          # แถบทองไขว้กับกรรเจียก
        T.cord("hcap-u-gold", [Vector((lean(z)[0] + s * math.sin(a) * rx * r * 1.02, cy + lean(z)[1] - math.cos(a) * ry * r * 1.02, zb + z)) for a, r, z in ((.05, 1.01, .055), (.5, .93, .085), (1.0, .82, .112), (1.5, .72, .135), (2.0, .62, .158))], .0046, "head", 5)
        _leaf(T, "hcap-u-gold", [(Vector((s * (.100 + .016 * u ** 1.4), cy + .010 + .034 * u, zb - .016 + .092 * u)), Vector((s, -.2, 0)).normalized()) for u in np.linspace(0, 1, 7)], .024, "head", .004)
    sf = lambda a, r, z: (Vector((lean(z)[0] + math.sin(a) * rx * r, cy + lean(z)[1] - math.cos(a) * ry * r, zb + z)), Vector((math.sin(a), -math.cos(a), .2)).normalized())
    _leaf(T, "hcap-u-gold", [(p + n * .006, n) for p, n in (sf(0, r, z) for r, z in ((1.0, .0), (1.03, .028), (1.0, .060), (.92, .092), (.80, .118)))], .024, "head", .005)
    for a in np.linspace(0, 2 * math.pi, 15)[:-1]:
        _leaf(T, "hcap-u-gold", [(p + n * .004, n) for p, n in (sf(a, r, z) for r, z in ((1.015, .058), (.975, .074), (.90, .096)))], .014, "head", .003)
    e_ = T.bh.ray_cast(Vector((0, -.5, nz + .046)), Vector((0, 1, 0)))[0]
    print('EYE3', [round(x, 4) for x in (e_ - Vector(J['head']))], flush=True)
    # ผม มวย เครา
    for s in (1, -1):
        T.ell("hhair-h-hair", (s * .070, cy + .030, zb - .030), (.030, .062, .040), "head", 0, 12)
    T.ell("hhair-h-hair", (0, cy + .080, zb - .030), (.082, .040, .048), "head", 0, 14)
    T.ell("hhair-h-hair", (0, cy + .138, zb - .042), (.040, .034, .038), "head", 0, 14)
    T.cord("hcap-u-gold", [Vector((.024 * math.sin(a), cy + .114, zb - .042 + .024 * math.cos(a))) for a in np.linspace(0, 6.283, 15)], .004, "head", 5)
    def on(x, z, o):
        h = T.bh.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
        return Vector((x, (h[0].y if h[0] else -.10) - o, z))
    Rr = random.Random(5)
    for row in range(3):
        for k in range(17):
            u = k / 16 * 2 - 1
            zz = nz - .058 - .010 * row + .030 * abs(u) ** 2.2
            p0 = on(u * .056, zz, .001)
            Lb = (.165 - .085 * u * u) * Rr.uniform(.86, 1.08) * (1 - .10 * row)
            pts = [p0, p0 + Vector((u * .004, -.012, -.018)), p0 + Vector((-u * .010, -.017 - .004 * row, -Lb * .45)), p0 + Vector((-u * .030 + .006 * math.sin(k), -.006, -Lb))]
            T.cord("hbeard-h-hair", pts, [.0052, .0078, .0062, .0010], "head", 6)
    for s in (1, -1):
        for k in range(6):
            j = (k - 2.5) * .0030
            T.cord("hbeard-h-hair", [on(s * .003, nz - .020 + j, .003), on(s * .018, nz - .026 + j, .006), on(s * .033, nz - .040 + j * .8, .006), on(s * .038, nz - .062 + j, .010) + Vector((0, 0, -.016))], [.0036, .0048, .0040, .0008], "head", 6)
        for k in range(5):                                     # คิ้วขาว
            T.cord("hbeard-h-hair", [on(s * (.012 + .008 * k), nz + .036 + .004 * math.sin(k * .8), .002), on(s * (.022 + .008 * k), nz + .040 + .003 * math.sin(k * .8) - .002 * k, .005)], [.0032, .0012], "head", 5)
    # ================= ออกญาวัง =================
    f2 = lambda p: fold(p) * .45
    T.region("ktun-a-brocade", tm, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.022, .021, .016, .011])), 10, f2, .006)
    zs = [waist + .004, waist - .04, .95, .90, .85, .80]
    G, _ = T.tube(T.bt, [bc(max(z, .80)) for z in zs], [AXZ] * 6, lambda i, a: (.022, .030, .040, .052, .060, .066)[i] + .0035 * math.sin(a * 7) * i / 5, 60, .4, .03, 2 * math.pi - .03, 50, 6)
    for i, z in enumerate(zs):
        for v in G[i]:
            v.z = z
    T.grid("ktunt-a-brocade", G[::-1], skirt_bind, .006)
    T.grid("ktunt-t-gold", [[v + Vector((v.x, v.y, 0)).normalized() * .003 + Vector((0, 0, dz)) for v in G[-1]] for dz in (0, .010, .022)], skirt_bind, .002)
    for e in (0, -1):
        T.cord("ktunt-t-gold", [g[e] for g in G], .004, skirt_bind, 5)
    for q_, s in (("L", 1), ("R", -1)):
        _sleeve(T, "ktuns-a-brocade", q_, s, 1.80, .017, .022, .006, 24, bind=_armb(q_))
        A, B = Vector(J["fore" + q_]), Vector(J["hand" + q_])
        d = (B - A).normalized()
        G, _ = T.tube(T.ba[q_], [A.lerp(B, x) for x in (.60, .605, .72, .86, .90)], [d] * 5, lambda i, a: (.018, .030, .031, .031, .020)[i], 30, .2, sm_=5)
        T.grid("ktuns-t-gold", G[::-1], _armb(q_), .003)
    G, _ = T.tube(T.all, [(0, .012, hz - .050 + i * .013) for i in range(5)], [AXZ] * 5, lambda i, a: (.020, .015, .013, .012, .011)[i], 40, .115, sm_=5)
    T.grid("ktun-a-brocade", G, [("chest", .5), ("head", .5)], .005)
    for k in (0, 4):
        T.cord("ktun-t-gold", G[k], .0042, [("chest", .5), ("head", .5)], 5)
    for s in (1, -1):                                          # สาบหน้า
        T.grid("ktun-t-gold", [[ray(s * (.016 + .011 * u), z, .024 + .002 * (1 - u * u)) for u in (-1, 0, 1)] for z in np.linspace(waist, hz - .075, 16)], "body", .002)
    for i in range(6):
        T.ell("ktun-t-gold", ray(0, waist + .075 + i * .050, .026), (.0098, .008, .0098), "body", 0, 8)
    # ครุยโปร่งแขนครึ่ง
    km = (Z > waist - .04) & (hd < .10) & ((nk > np.where(Y > .02, .060, .078)) | (Z < hz - .085)) & (foreH < .02) & ((T.arm < .35) | (at < .40)) & ~((T.N[:, 1] < -.1) & (np.abs(X) < np.interp(Z, [1.0, 1.2, 1.4], [.074, .062, .054])))
    T.region("kkrui-r-cloth", km, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.074, .058, .038, .027])), 9, f2, .004)
    zs = [waist + .012, .98, .90, .80, .70, .60, .50, .42]
    a0 = .47
    G, _ = T.tube(T.bt, [bc(max(z, .80)) for z in zs], [AXZ] * 8, lambda i, a: (.072, .078, .088, .100, .112, .122, .130, .138)[i] + .008 * math.sin(a * 8) * i / 7, 64, .4, a0, 2 * math.pi - a0, 50, 6)
    for i, z in enumerate(zs):
        for v in G[i]:
            v.z = z
    T.grid("kkruit-r-cloth", G[::-1], skirt_bind, .004)
    T.grid("kkruit-t-gold", [[v + Vector((v.x, v.y, 0)).normalized() * .004 + Vector((0, 0, dz)) for v in G[-1]] for dz in (0, .018, .044)], skirt_bind, .003)
    for e in (0, 1):                                           # แถบทองสาบครุย
        L = []
        for i, g in enumerate(G):
            r = g[:4] if e == 0 else g[-4:]
            L.append([v + Vector((v.x, v.y - .02, 0)).normalized() * .005 for v in r])
        T.grid("kkruit-t-gold", L[::-1], skirt_bind, .003)
        s = 1 if e == 0 else -1
        T.grid("kkrui-t-gold", [[ray(s * (float(np.interp(z, [waist, 1.2, 1.4], [.106, .080, .064])) + .023 * u), z, float(np.interp(z, [1.0, 1.1, 1.3, 1.42], [.082, .066, .046, .037]))) for u in (-1, -.3, .3, 1)] for t, z in [(max(0, (z_ - 1.36) / .1) * .3, z_) for z_ in np.linspace(waist, hz - .055, 14)]], "body", .003)
        T.cord("kkrui-t-gold", [Vector((s * .062, .045, hz - .012)), Vector((s * .075, .010, hz - .020)), ray(s * .066, hz - .050, .036)], .011, "chest", 6)
    for q_, s in (("L", 1), ("R", -1)):
        _sleeve(T, "kkrui-r-cloth", q_, s, .93, .024, .044, .010, 28, bind=_armb(q_), both=False)
        A, B = Vector(J["arm" + q_]), Vector(J["fore" + q_])
        d = (B - A).normalized()
        G, _ = T.tube(T.ba[q_], [A.lerp(B, x) for x in (.72, .73, .84, .95, .96)], [d] * 5, lambda i, a: (.040, .049, .052, .053, .040)[i], 32, .2, sm_=5)
        T.grid("kkrui-t-gold", G[::-1], _armb(q_), .004)
    # ผ้าคาดเอวทอดชาย สร้อยสังวาล
    G = _belt(T, "ksash-w-brocade", waist + .004, .040, .046, 8, th=.006)
    G = [[Vector((.012 + (j / 8 - .5) * (.085 + .02 * t), yf - .078 - .020 * min(1, t * 2) - .005 * math.cos(j * 1.7), waist - .02 - .30 * t)) for j in range(9)] for t in [i / 10 for i in range(11)]]
    T.grid("ksash-w-brocade", G[::-1], "hips", .005)
    for a, b in ((7, 9), (4, 5)):
        T.grid("ksash-t-gold", [[v + Vector((0, -.004, 0)) for v in g] for g in G[a:b + 1]][::-1], "hips", .002)
    for j in range(25):
        k = j / 3
        a = G[-1][int(k)].lerp(G[-1][min(8, int(k) + 1)], k - int(k))
        T.cord("ksash-t-cloth", [a, a + Vector((0, 0, -.045))], [.0030, .0014], "hips", 4)
    Q, N = _strap(T, "kchain-t-gold", 1, waist + .05, .0045, .030, th=.003)
    beads("kchain-t-gold", [p + n * .005 for p, n in zip(Q, N) if p.y < .0], .0070, "body", 2.3)
    # ลอมพอก
    zb = nz + .060
    ring = lambda r, z, n=40, o=0: [Vector((math.sin(a) * (.100 * r + o), cy - math.cos(a) * (.116 * r + o), zb + z)) for a in [2 * math.pi * j / n for j in range(n + 1)]]
    T.grid("khat-w-cloth", [ring(r, z) for r, z in ((1.0, -.008), (1.05, .010), (1.08, .055), (.98, .068), (.70, .078), (.50, .105), (.36, .134), (.29, .185), (.215, .250), (.15, .310), (.10, .352), (.02, .358))], "head")
    for r, z, h, n, lw, lh in ((1.09, .046, .026, 22, .011, .034), (.76, .086, .014, 16, .008, .020), (.52, .116, .012, 12, .007, .017)):
        T.grid("khat-t-gold", [ring(r, z - h * .5, o=-.006), ring(r, z - h * .5, o=.004), ring(r, z - h * .25, o=.009), ring(r, z + h * .25, o=.009), ring(r, z + h * .5, o=.004), ring(r, z + h * .5, o=-.012)], "head")
        for dz in (-.5, .5):
            T.cord("khat-t-gold", ring(r, z + h * dz, o=.006), .0036, "head", 5)
        for j in range(n):
            a = 2 * math.pi * j / n
            nn = Vector((math.sin(a), -math.cos(a), 0))
            p = Vector((math.sin(a) * (.100 * r + .004), cy - math.cos(a) * (.116 * r + .004), zb + z + h * .45))
            big = 1.5 if j == 0 else 1
            _leaf(T, "khat-t-gold", [(p + nn * (.004 * u) + Vector((0, 0, lh * big * u)), nn) for u in (0, .35, .7, 1)], lw * big, "head", .003)
            T.ell("khat-t-gold", p + nn * .007 - Vector((0, 0, h * .45)), (.0045, .0045, .0045), "head", 0, 5)
    T.lathe("khat-t-gold", [(.012, .344), (.0155, .350), (.0145, .360), (.010, .378), (.0008, .412)], (0, cy, zb), 1, 1.1, 14)
    for s in (1, -1):
        T.cord("khat-t-gold", [Vector((s * .099, cy - .030, zb + .004)), Vector((s * .094, cy - .040, zb - .060)), Vector((s * .086, cy - .046, zb - .100))], .0022, "head", 5)
        T.ell("khhair-h-hair", (s * .078, cy + .022, zb - .026), (.020, .055, .042), "head", 0, 12)
    T.ell("khhair-h-hair", (0, cy + .074, zb - .030), (.076, .034, .046), "head", 0, 14)
    _tash(T, "ktash-h-hair", nz, .002, .022, .0024, 0, 0)
    for q_ in "LR":                                            # รองเท้าปลายงอน
        S, ys = _shoe(T, "kshoe-f-brocade", q_, toe=.030, up=.034, top=.060)
        i = 9
        c = Vector(((S[i][0] + S[i][1]) / 2, ys[i], S[i][2] + .004))
        T.ell("kshoe-t-gold", c, (.016, .020, .006), "foot" + q_, 0, 8)
    # โจงกระเบนผ้ายกลายทอง (รูปเดียวกับชุดเกราะ แต่คงลายทอง)
    for o in list(T.out):
        if o["name"] == "ychong-p-brocade":
            T.out.append({**o, "name": "kchong-p-brocade"})
            break
