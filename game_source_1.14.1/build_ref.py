# build_ref.py : พญานาคและยักษ์กรุงศรีอยุธยา ตามภาพแบบของผู้ใช้ (ด้านหน้า ข้าง หลัง)
G1, G2, G3 = "#e8b34a", "#c98f2a", "#8a5a1c"                 # ทองสว่าง ทองกลาง ทองร่อง
_st = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
_mx = lambda a, b, t: a * (1 - np.asarray(t, float)[:, None]) + srgb(b) * np.asarray(t, float)[:, None]


def _organic(name, box, vox, chains, paint, tris, kind="fur"):
    B_ = Beast(name, 0, 0, 1000, [("body", None, (0, 0), [(0, 0), (-1, -300)], 100)])
    sc = Sculpt(box, vox)
    for pts, k, cut in chains:
        sc.chain([(-z, -y, x, r, l) for x, y, z, r, l in pts], k, cut)
    B_.skin(sc, paint, kind, (tris,))
    return B_, B_.body[0]


def _finish(name, B_, q, extra=(), kind="fur", lim=.10):
    P = Life(name)
    P.old = 0
    P.parts = B_.parts + list(extra)
    P.parts.append(dict(piece="all", V=q["P"], F=[tuple(f) for f in q["F"].tolist()], U=q["U"], C=q["C"], kind=kind, bind="body"))
    r = Prop.done(P, lim, 24, 46)
    ix = np.where(r["K"] == KIND.index(kind))[0]
    if len(ix) and kind not in ("metal", "gold"):
        d = [B_.kd.find(p) for p in r["P"][ix]]
        ok = np.array([e[2] < 1e-3 for e in d])
        r["N"][ix[ok]] = B_.HN[[e[1] for e in d]][ok]
    P.done = lambda *a, **k: r
    return P


def _kra(s, o, up, side, H, W, bend=.25, tongues=3, n=None, col=G1, th=.18, kind="gold", lv=0, flip=1):
    """เปลวกนก: ลิ้นหลักโค้งตัว S มีสันนูนกลาง และลิ้นแตกออกสองข้าง"""
    o, up, side = (np.asarray(a, float) for a in (o, up, side))
    up, side = up / np.linalg.norm(up), side / np.linalg.norm(side)
    n = np.cross(up, side) if n is None else np.asarray(n, float)
    n = n / np.linalg.norm(n)
    c = lambda t: o + up * H * t + side * H * bend * flip * (math.sin(t * 4.4) * .55 * (1 - t * .3) + t * t * .9 - .25 * t)
    w = lambda t: W * .5 * (1 - t) ** .75 * (.72 + .55 * math.sin(min(1, t * 2.6) * math.pi) * .6 + .12 * t)
    m = 11 if lv == 0 else 7
    R_ = []
    for i in range(m):
        t = i / (m - 1)
        d = c(min(1, t + .02)) - c(max(0, t - .02))
        d /= np.linalg.norm(d)
        e = np.cross(n, d)
        h = w(t)
        p = c(t)
        R_.append([p - e * h, p - e * h * .45 + n * h * th * 2.2, p + n * h * th * 3.4, p + e * h * .45 + n * h * th * 2.2, p + e * h])
    s.grid("t", R_, col, kind, "body", 0, out=o - n * H * 9)
    B2 = [[2 * (r[0] + r[4]) / 2 - q for q in r] for r in R_]
    B2 = [[r[0], r[1] - n * w(i / (m - 1)) * th * 4.4, r[2] - n * w(i / (m - 1)) * th * 6.8, r[3] - n * w(i / (m - 1)) * th * 4.4, r[4]] for i, r in enumerate(R_)]
    s.grid("t", B2, col, kind, "body", 0, out=o + n * H * 9)
    if lv == 0:
        for k in range(tongues):
            t = .10 + .60 * k / max(1, tongues - 1)
            sg = flip * (1 if k % 2 == 0 else -1)
            p = c(t) + side * sg * w(t) * .55
            _kra(s, p, up * 1.0 + side * sg * .52, side * sg, H * (.46 - .20 * t), W * .62 * (1 - t * .35), .30, 0, n, col, th, kind, 1)


def _gem(s, p, n, r, col="#1f9a62", rim=G1, seg=4, flat=1.0):
    s.lathe("t", [(r * 1.55, -.10 * r), (r * 1.6, .12 * r), (r * 1.25, .34 * r), (r * 1.02, .30 * r)], p, rim, "metal", "body", seg, n)
    s.lathe("t", [(r * 1.0, .20 * r), (r * .82, .55 * r), (r * .4, .74 * r), (.0005, .78 * r)], p, col, "eye", "body", 12, n)
    for k in range(8):
        a = k * math.pi / 4 + .39
        n_ = np.asarray(n, float) / np.linalg.norm(n)
        u = np.cross(n_, [0, 1, 0] if abs(n_[1]) < .8 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(n_, u)
        s.lathe("t", [(r * .16, 0), (r * .13, r * .12), (.0005, r * .17)], np.asarray(p) + (u * math.cos(a) + v * math.sin(a)) * r * 1.95, rim, "metal", "body", 6, n_)


# ================= พญานาค =================
NL = 13.2
_NS = [0, .35, .8, 1.35, 2.0, 2.6, 3.0, 3.6, 5.0, 8.0, 10.2, 11.6, 12.6, 13.2]
_RX = [.27, .36, .60, .80, .70, .47, .38, .42, .52, .50, .40, .27, .17, .10]
_RY = [.27, .30, .30, .25, .28, .33, .37, .42, .52, .50, .40, .27, .17, .10]
_rx, _ry = (lambda z: float(np.interp(z, _NS, _RX))), (lambda z: float(np.interp(z, _NS, _RY)))


def _srx(z):
    return sum(_rx(min(NL, max(0, z + d))) for d in (-.24, -.12, 0, .12, .24)) / 5


def _sry(z):
    return sum(_ry(min(NL, max(0, z + d))) for d in (-.24, -.12, 0, .12, .24)) / 5


def _S(a, z, d=0):                                            # a=0 สันหลัง pi=ท้อง, z=ระยะจากคอไปหาง
    return np.array([(_srx(z) + d) * math.sin(a), (_sry(z) + d) * math.cos(a), -z])


def r_nagabody():
    s = Life("nagabody")
    s.old = 0
    Z = np.linspace(0, NL, 100)
    s.grid("t", [[_S(a, z) for a in np.linspace(-2.18, 2.18, 21)] for z in Z], "#17382a", "scale", "body", 0, out=None)
    s.grid("t", [[_S(math.pi + a, z, -.004) for a in np.linspace(-1.0, 1.0, 11)] for z in Z], "#c9a868", "leather", "body", 0, out=None)
    # เกล็ดซ้อนเป็นแผ่นจริง ปลายเกล็ดขลิบทอง
    V, F, C, U = [], [], [], []
    c0, c1, c2 = srgb("#17402f"), srgb("#3a7358"), srgb("#c0923a")
    z, j = .02, 0
    R = random.Random(7)
    while z < NL - .12:
        st = .125 + .055 * min(1, _srx(z) / .5)
        n = 15
        for i in range(n + (j % 2)):
            a = (i - (n - 1 + j % 2) / 2) * (4.24 / n)
            if abs(a) > 2.12:
                continue
            da = 4.24 / n * .56
            L = st * 1.55
            k = len(V)
            P = [_S(a - da * .8, z, .002), _S(a + da * .8, z, .002), _S(a + da, z + L * .48, .016), _S(a + da * .52, z + L * .84, .024), _S(a, z + L, .028), _S(a - da * .52, z + L * .84, .024), _S(a - da, z + L * .48, .016), _S(a, z + L * .42, .036)]
            V += P
            v = R.uniform(.82, 1.18)
            C += [c0 * v, c0 * v, c1 * v, c2 * v, c2 * v * 1.1, c2 * v, c1 * v, c1 * v * 1.15]
            U += [(0, 0)] * 8
            F += [(k + p, k + q, k + 7) for p, q in ((1, 0), (2, 1), (3, 2), (4, 3), (5, 4), (6, 5), (0, 6))]
        z += st
        j += 1
    s.add("t", V, F, U, "#3d8f63", "fur")
    s.parts[-1]["C"] = np.array(C)
    # แผ่นท้องซ้อน
    am = lambda z: .92 if _srx(z) < .46 else max(.42, math.asin(min(1, .37 / _srx(z))))
    s.grid("t", [[_S(math.pi + a, z, .010) for a in np.linspace(-1.0, 1.0, 13)] for z in np.linspace(.5, 2.75, 24)], "#d0a862", "scale", "body", 0, out=(0, 0, -1.6))
    for sg in (1, -1):
        s.tube("t", [_S(math.pi + sg * (am(z) + .03), z, .026) for z in np.linspace(.45, 2.8, 30)], .022, G1, "gold", "body", 6)
    z = .02
    while z < NL - .15:
        aw = am(z)
        st = .15 + .10 * min(1, _srx(z) / .5)
        for q, (d0, d1, c) in enumerate(((.004, .030, "#e2c78c"),)):
            s.grid("t", [[_S(math.pi + a, z + st * 1.12 * t + .07 * math.cos(a * 1.4) * t * st * 4, d0 + (d1 - d0) * t) for a in np.linspace(-aw, aw, 9)] for t in (0, .55, 1)], c, "leather", "body", 0, out=(0, 0, -z))
            s.tube("t", [_S(math.pi + a, z + st * 1.12 + .07 * math.cos(a * 1.4) * st * 4, .028) for a in np.linspace(-aw, aw, 9)], .009, "#a8843c", "gold", "body", 4)
        z += st
    for sg in (1, -1):                                        # คิ้วทองกั้นเกล็ดกับท้อง
        s.tube("t", [_S(math.pi + sg * .97, z, .024) for z in np.linspace(.05, NL - .05, 90)], [.030 * (.4 + .6 * min(1, _srx(z) / .45)) for z in np.linspace(.05, NL - .05, 90)], G2, "gold", "body", 6)
    s.tube("t", [_S(0, z, .02) for z in np.linspace(.05, NL - .1, 90)], [.050 * (.35 + .65 * min(1, _sry(z) / .4)) for z in np.linspace(.05, NL - .1, 90)], G2, "gold", "body", 7)
    z = .25                                                   # ครีบสันหลังเปลวกนก
    while z < NL - .5:
        r = .30 + .70 * min(1, _sry(z) / .5)
        _kra(s, _S(0, z, -.02), (0, 1, -.62), (0, .3, -1), .33 * r, .22 * r, .30, 0, (1, 0, 0), G1, .16, "gold", 1)
        z += .20 * (.6 + .4 * r)
    # ลายกนกหน้าและหลังแม่เบี้ย
    for sg in (1, -1):
        for f, (a0, z0) in enumerate(((2.32, 1.45), (1.02, 1.42))):
            for r, t0, zz, tn in ((.17, 0, z0, 3.0), (.11, 2.0, z0 + .42, 2.6), (.09, 1.0, z0 - .42, 2.4)):
                P = []
                for t in np.linspace(0, 1, 17):
                    q = r * (1 - t * .86)
                    b = t0 + t * tn * 2.6
                    P.append(_S(sg * (a0 + q * math.cos(b) / .62), zz + q * math.sin(b), .030))
                s.tube("t", P, [.022 * (1 - .55 * t) for t in np.linspace(0, 1, 17)], G1, "gold", "body", 5)
        s.tube("t", [_S(sg * (1.02 - .42 * math.sin(t * math.pi)), .62 + 1.75 * t, .032) for t in np.linspace(0, 1, 15)], [.012, .03, .03, .012], G1, "gold", "body", 5)
        for k in range(5):
            z = .75 + k * .34
            _kra(s, _S(sg * 1.62, z, .0), _S(sg * 1.62, z, 1) - _S(sg * 1.62, z), (0, 0, -1), .16, .14, .3, 0, None, G1, .14, "gold", 1)

    def band(z0, w, jewel, wings=0):
        A = np.linspace(-math.pi, math.pi, 33)
        for zz, ww, d, c in ((z0, w, .050, G1), (z0, w * .62, .066, G2)):
            s.grid("t", [[_S(a, zz + v * ww / 2, d if abs(v) < 1 else d - .034) for a in A] for v in (-1, -.94, .94, 1)], c, "gold", "body", 0, out=(0, 0, -z0))
        for v in (-1, 1):
            s.tube("t", [_S(a, z0 + v * w * .5, .056) for a in A], .024, G1, "metal", "body", 6)
        for k in range(18):
            a = -math.pi + k * math.pi / 9 + .17
            q = _S(a, z0, .072)
            nn = _S(a, z0, 1) - _S(a, z0)
            _gem(s, q, nn, .030, ("#b0201c", "#1f8f6c")[k % 2], G1, 4) if k % 3 == 0 else s.lathe("t", [(.045, -.004), (.040, .014), (.0005, .026)], q, G1, "metal", "body", 4, nn)
        q = _S(jewel, z0, .085)
        nn = _S(jewel, z0, 1) - _S(jewel, z0)
        _gem(s, q, nn, .125, "#1f9a62", G1, 8)
        for k in range(8):
            a = k * math.pi / 4
            u, v = np.cross(nn, [0, 0, 1]), np.array([0, 0, 1.0])
            u /= np.linalg.norm(u)
            d = u * math.cos(a) + v * math.sin(a)
            _kra(s, q + d * .16 - nn * .02, d, np.cross(nn, d), .17 if k % 2 == 0 else .12, .11, .10, 0, nn, G1, .16, "gold", 1)
        for sg in ((1, -1) if wings else ()):                 # กนกปีกสองข้างปลอกคอ
            q = _S(sg * 1.25, z0 - .02, .05)
            _kra(s, q, (sg * .35, .72, -.62), (0, .35, -1), .95, .36, .26, 4, None, G1, .14)
            _kra(s, q + [0, -.10, .02], (sg * .55, .25, -.80), (0, .2, -1), .62, .26, .26, 2, None, G2, .14)
    band(3.0, .36, math.pi, 1)
    band(7.2, .34, 0)
    band(11.7, .26, 0)
    # หางกนก
    e = np.array([0, 0, -NL])
    _kra(s, e + [0, 0, .15], (0, .42, -1), (0, 1, .35), 2.1, .92, .42, 9, (1, 0, 0), G1, .12)
    _kra(s, e + [0, -.05, .35], (0, .05, -1), (0, -1, .1), 1.15, .56, .30, 5, (1, 0, 0), G2, .12)
    _kra(s, e + [0, .10, .30], (0, 1, -.65), (0, .4, -1), 1.05, .52, .30, 5, (1, 0, 0), G2, .12)
    return s


def r_nagahead():
    ch = [([(0, 96, 6, 84, 80)], 10, 0), ([(0, 104, -46, 74, 74)], 26, 0), ([(0, 84, 72, 58, 66), (0, 76, 128, 42, 54), (0, 74, 168, 32, 44)], 26, 0),
          ([(0, 104, 186, 25, 27)], 14, 0), ([(26, 98, 178, 17, 18)], 10, 0), ([(22, 128, 100, 21, 22), (62, 142, 74, 19, 20)], 16, 0),
          ([(72, 78, 50, 38, 34)], 24, 0), ([(58, 40, 92, 20, 18), (30, 46, 158, 15, 15)], 14, 0),
          ([(0, 10, 20, 44, 58), (0, -20, 70, 32, 48), (0, -38, 118, 24, 38), (0, -42, 140, 18, 28)], 20, 0), ([(66, 24, 34, 28, 22)], 18, 0),
          ([(0, 26, 150, 27, 38), (0, 22, 112, 25, 42), (0, 24, 74, 22, 44)], 7, 1), ([(48, 26, 116, 20, 16), (54, 30, 80, 17, 15)], 8, 1), ([(34, 114, 116, 17, 17)], 6, 1), ([(15, 90, 200, 7, 8)], 5, 1)]

    def paint(V, N):
        x, y, z = np.abs(V[:, 0]) * 1000, V[:, 1] * 1000, V[:, 2] * 1000
        co = np.tile(srgb("#2c6248"), (len(V), 1)) * (1 + .14 * noise3(V, 34, 1))[:, None]
        w = np.abs(np.sin(x * .115 + z * .03) * np.sin(y * .10 + z * .11))
        co = _mx(co, "#173c2c", _st(.40, .05, w) * .75)
        co = _mx(co, "#7fb48a", _st(26, 6, np.hypot(x - 70, y - 84)) * (z > 30) * .5)
        mou = ((y < 58) & (y > -34) & (z > 40) & (x < 62))
        inn = mou & (((N[:, 1] < -.15) & (y > 34)) | ((N[:, 1] > .15) & (y < 16)) | ((z < 96) & (N[:, 2] > .3)))
        co = _mx(co, "#8c1f22", inn * 1.0)
        lip = np.minimum(np.abs(y - (50 - np.maximum(0, z - 120) * -.02)), np.abs(y + 8 + np.maximum(0, z - 30) * .22))
        co = _mx(co, "#d9a441", _st(9, 5, lip) * (z > 46) * (~inn) * .95)
        co = _mx(co, "#d8b06a", _st(1.0, .7, np.hypot(x / 30, (y - 104) / 26)) * (z > 158))
        co = _mx(co, "#e6d3a0", _st(-20, -48, y) * (z > -10) * (~inn) * .8)
        co = _mx(co, "#8e1f18", _st(21, 18, np.hypot(x - 36, y - 116)) * (z > 96))
        co = _mx(co, "#120c08", _st(9, 6, np.hypot(x - 15, y - 90)) * (z > 186))
        return co
    B_, q = _organic("nagahead", [(-140, 140), (-250, 110), (-240, 150)], 2.4, ch, paint, 20000)
    s = Life("nh")
    s.old = 0
    G = lambda x, y, z: np.array([x, y, z], float) / 1000
    for sg in (1, -1):
        e, ax = G(35 * sg, 115, 116), (sg * .34, .05, 1)
        s.lathe("t", [(.0004, .0195), (.008, .0180), (.015, .0125), (.019, .004), (.019, -.008)], e, "#f4e9c8", "eye", "body", 20, ax)
        s.lathe("t", [(.0004, .0208), (.006, .0200), (.0110, .0170), (.0118, .0150)], e, "#d89018", "eye", "body", 18, ax)
        s.lathe("t", [(.0003, .0218), (.0042, .0212), (.0052, .0196)], e, "#080403", "eye", "body", 14, ax)
        # คิ้วและโหนกทอง
        s.tube("t", [G(8 * sg, 132, 128), G(26 * sg, 143, 124), G(50 * sg, 146, 106), G(76 * sg, 158, 76)], [.006, .0115, .0105, .003], G1, "gold", "body", 8, .8, 3)
        s.tube("t", [G(16 * sg, 100, 138), G(38 * sg, 93, 130), G(62 * sg, 104, 100)], [.004, .007, .003], G1, "gold", "body", 7, .8, 3)
        for k, (p, u, H, W) in enumerate((((60, 150, 96), (.35, 1, -.10), 66, 30), ((74, 118, 78), (.85, .6, -.2), 58, 28), ((80, 84, 74), (1, .1, -.3), 54, 28), ((74, 50, 70), (.95, -.35, -.25), 50, 26))):
            _kra(s, G(p[0] * sg, p[1], p[2]), (u[0] * sg, u[1], u[2]), (sg * .2, .9, -.6), H / 1000, W / 1000, .30, 0, None, G1, .22, "gold", 1)
        # กนกหูและแก้มซ้อนสามชั้น
        for k in range(4):
            p = G(88 * sg, 116 - k * 26, 22 - k * 8)
            _kra(s, p, (sg * .55, .95 - k * .42, -.62), (sg * .1, .4, -1), .150 - k * .016, .062, .28, 3 if k < 2 else 0, None, (G1, G2)[k % 2], .16)
        # ขอบปากทอง
        s.tube("t", [G(70 * sg, 44, 58), G(60 * sg, 52, 96), G(48 * sg, 54, 134), G(34 * sg, 56, 172), G(12 * sg, 60, 200)], [.006, .009, .009, .008, .006], G1, "gold", "body", 7, 1, 3)
        s.tube("t", [G(66 * sg, 6, 40), G(52 * sg, -10, 84), G(38 * sg, -24, 124), G(18 * sg, -28, 160)], [.005, .008, .008, .006], G1, "gold", "body", 7, 1, 3)
        # เขี้ยวและฟัน
        for x, z, h, r in ((40, 160, 44, 7.5), (21, 184, 25, 5.2), (50, 134, 20, 4.8), (55, 112, 17, 4.4), (58, 92, 14, 4)):
            s.tube("t", [G(x * sg, 52, z), G((x + 1) * sg, 52 - h * .55, z + 3), G((x - 3) * sg, 52 - h, z - 3)], [r / 1000, r * .75 / 1000, .0004], "#f3ead2", "eye", "body", 8, 1, 2)
        for x, z, y, h, r in ((29, 146, -18, 34, 6.5), (13, 160, -22, 17, 4.6), (41, 116, -12, 17, 4.6), (49, 92, -6, 14, 4.2)):
            s.tube("t", [G(x * sg, y, z), G((x + 1) * sg, y + h * .55, z + 3), G((x - 2) * sg, y + h, z)], [r / 1000, r * .75 / 1000, .0004], "#f3ead2", "eye", "body", 8, 1, 2)
        # หนวดม้วนปลาย
        P = [G(30 * sg, 74, 192), G(72 * sg, 58, 196), G(120 * sg, 70, 172), G(156 * sg, 98, 146)]
        for t in np.linspace(0, 1, 9):
            r, b = 26 * (1 - .72 * t), -1.2 + t * 6.4
            P.append(G((166 + r * math.cos(b)) * sg, 122 + r * math.sin(b), 138))
        s.tube("t", P, [.0065, .0060, .0052, .0046, .0036, .0016], G1, "gold", "body", 7, 1, 3)
        s.lathe("t", [(.0005, .010), (.010, .007), (.013, 0), (.009, -.006)], G(28 * sg, 106, 196), G1, "gold", "body", 10, (sg * .5, .1, 1))
    s.tube("t", [G(0, 2, 60), G(0, -4, 110), G(0, 2, 160), G(0, -14, 205), G(0, -4, 232)], [.020, .024, .020, .013, .002], "#b8343c", "leather", "body", 10, .42, 3)
    for k, (h, w, z) in enumerate(((.125, .060, 118), (.085, .046, 96), (.07, .040, 138))):   # เคราทอง
        _kra(s, G(0, -58, z), (0, -1, .10 - k * .12), (0, .1, 1), h, w, .26, 2 if k == 0 else 0, (1, 0, 0), (G1, G2, G2)[k], .3)
    for sg in (1, -1):
        _kra(s, G(20 * sg, -52, 108), (sg * .35, -1, 0), (sg, 0, 0), .075, .036, .25, 0, (0, 0, 1), G2, .3, "gold", 1)
    # มงกุฎ
    A = np.linspace(-2.2, 2.2, 31)
    rim = lambda a, y, d=0: G((90 + d) * math.sin(a), y + 10 * math.cos(a) - 6, 2 + (92 + d) * math.cos(a))
    for y0, y1, d, c in ((150, 182, 5, G1), (156, 176, 9, G2)):
        s.grid("t", [[rim(a, y, d) for a in A] for y in (y0, y1)], c, "gold", "body", .006, out=G(0, 160, -300))
    for y in (150, 182):
        s.tube("t", [rim(a, y, 9) for a in A], .0052, G1, "metal", "body", 6)
    for k in range(13):
        a = -1.8 + k * .3
        _gem(s, rim(a, 166, 11), rim(a, 166, 30) - rim(a, 166), .0058, ("#b0201c", "#1f8f6c")[k % 2], G1, 4) if k != 6 else None
    _gem(s, rim(0, 168, 14), (0, .1, 1), .0170, "#1f9a62", G1, 8)
    for k in range(-6, 7):                                    # กระจังเปลวรอบมงกุฎ
        a = k * .33
        h = .118 - abs(k) * .003 if k % 2 == 0 else .080
        p = rim(a, 182, 4)
        o_ = np.array([math.sin(a), 0, math.cos(a)])
        _kra(s, p, np.array([0, 1, 0]) + o_ * .22, np.cross([0, 1, 0], o_) * (1 if k >= 0 else -1), h, .052, .16, 2 if k % 2 == 0 else 0, o_, (G1, G2)[k % 2], .20)
    L = lambda prof, col, kind="gold", seg=20: s.lathe("t", [(r / 1000, y / 1000) for r, y in prof], G(0, 0, -6), col, kind, "body", seg)
    y, r = 168, 82
    for k in range(6):                                        # ชั้นมงกุฎเรียวขึ้น
        h = 33 - k * 1.5
        L([(r, y), (r * 1.05, y + h * .18), (r * .98, y + h * .34), (r * .80, y + h * .55), (r * .84, y + h * .72), (r * .74, y + h)], (G1, G2)[k % 2], "gold")
        for w8 in range(8):
            a = w8 * math.pi / 4 + k * .39
            o_ = np.array([math.sin(a), 0, math.cos(a)])
            _kra(s, G(0, y + h * .3, -6) + o_ * r * .95 / 1000, np.array([0, 1, 0]) + o_ * .16, np.cross([0, 1, 0], o_), h * 1.35 / 1000, r * .52 / 1000, .12, 0, o_, G1, .2, "gold", 1)
        y, r = y + h, r * .74
    s.tube("t", [G(0, y - 6, -6), G(0, y + 40, -2), G(0, y + 90, -8), G(0, y + 150, -22)], [r / 1000, r * .8 / 1000, r * .42 / 1000, .0006], G1, "gold", "body", 10, 1, 3)
    for sg in (1, -1):
        _kra(s, G(0, y - 4, -10), (0, 1, -.28 * sg), (0, .1, -sg), .10, .05, .25, 1, (1, 0, 0), G1, .2)
    # แผงขนนกทองท้ายทอย
    for k in range(5):
        _kra(s, G(0, 176 - k * 30, -72 - k * 13), (0, .75, -.75), (0, .5, -1), .120, .064, .30, 1, (1, 0, 0), (G1, G2)[k % 2], .2)
    P = _finish("nagahead", B_, q, s.parts)
    return P


# ================= ยักษ์ =================
YG, YT = "#2b5f45", "#b98458"                                # ผิวเขียว ผิวเนื้อ
YJ = {'hips': (0, .9435, 0), 'spine': (0, 1.0438, -.005), 'chest': (0, 1.2042, -.01), 'head': (0, 1.4499, -.012), 'arm': (.232, 1.372, -.006), 'fore': (.302, 1.075, -.004), 'hand': (.350, .820, .020), 'thigh': (.108, .900, 0), 'shin': (.128, .4857, 0), 'foot': (.140, .1005, -.0137)}
_TY = [.84, .92, 1.00, 1.06, 1.14, 1.22, 1.30, 1.37, 1.42, 1.455, 1.49, 1.53]
_TX = [.212, .214, .198, .188, .200, .232, .256, .250, .205, .140, .088, .082]
_TF = [.150, .158, .158, .155, .158, .172, .186, .165, .130, .102, .088, .086]
_TB = [.158, .160, .140, .130, .136, .155, .165, .160, .145, .122, .094, .088]


def _T(a, y, d=0):
    """ผิวลำตัว: a=0 ด้านหน้า วนไป +x"""
    f = lambda t: float(np.interp(y, _TY, t))
    sn, cs = math.sin(a), math.cos(a)
    x = f(_TX) * math.copysign(abs(sn) ** .86, sn)
    z = (f(_TF) if cs > 0 else f(_TB)) * math.copysign(abs(cs) ** .80, cs)
    if cs > 0:
        z += .016 * math.exp(-((abs(a) - .52) / .30) ** 2 - ((y - 1.305) / .055) ** 2) - .008 * math.exp(-(a / .10) ** 2) * (1.1 < y < 1.42)
        z += .012 * math.exp(-(a / .6) ** 2 - ((y - 1.02) / .07) ** 2)
    n = np.array([sn * .9, 0, cs])
    return np.array([x, y, z - .006]) + n / np.linalg.norm(n) * d


def _curl(s, S_, a0, y0, r, t0, turn, w=.0032, col="#e0b04a", asp=1.0, d=.0035):
    P = []
    for t in np.linspace(0, 1, 15):
        q = r * (1 - t * .88)
        b = t0 + t * turn
        P.append(S_(a0 + q * math.cos(b) * asp, y0 + q * math.sin(b), d))
    s.tube("t", P, [w, w, w * .8, w * .4], col, "gold", "body", 4)


def _band(s, S_, y0, y1, d, col=G1, A=None, rims=True, kind="gold", rows=2):
    A = np.linspace(-math.pi, math.pi, 29) if A is None else A
    s.grid("t", [[S_(a, y0 + (y1 - y0) * v, d) for a in A] for v in np.linspace(0, 1, rows)], col, kind, "body", .004, out=(np.mean([S_(a, (y0 + y1) / 2, 0) for a in A[:-1]], 0)))
    if rims:
        for y in (y0, y1):
            s.tube("t", [S_(a, y, d + .004) for a in A], .0055, G1, "metal", "body", 6)


def r_ykbody():
    s = Life("ykbody")
    s.old = 0
    A = np.linspace(-math.pi, math.pi, 41)
    Y = np.linspace(.88, 1.53, 34)
    s.grid("t", [[_T(a, y) for a in A] for y in Y], YG, "fur", "body", 0, out=(0, 1.2, 0))
    c = s.parts[-1]["C"]
    P = np.asarray(s.parts[-1]["V"])
    s.parts[-1]["C"] = _mx(c, YT, _st(1.462, 1.485, P[:, 1]))
    for sg in (1, -1):                                        # ลายทองบนท้องและสีข้าง
        for a0, y0, r, t0, tn in ((.42, 1.085, .034, 0, 6), (.95, 1.09, .036, 2, 6), (1.5, 1.10, .034, 1, 6), (.70, 1.045, .024, 3, -5), (1.25, 1.045, .024, 0, -5), (2.2, 1.09, .034, 0, 6), (2.75, 1.08, .030, 2, 6)):
            _curl(s, lambda a, y, d: _T(sg * a, y, d), a0, y0, r, t0, tn, asp=5.2)
    # ทับทรวงและเกราะอก
    lo = lambda a: 1.150 - .060 * math.exp(-(a / .34) ** 2) + .012 * math.cos(a * 6) - (.045 * math.exp(-((abs(a) - math.pi) / .34) ** 2))
    hi = 1.440
    H = lambda a, v, d: _T(a, lo(a) + (hi - lo(a)) * v, d)
    s.grid("t", [[H(a, v, .013) for a in A] for v in np.linspace(0, 1, 14)], G1, "gold", "body", 0, out=(0, 1.3, 0))
    s.tube("t", [H(a, 0, .018) for a in A], .0095, G1, "metal", "body", 7)
    for q in range(20):                                       # ลายข้าวหลามตัดนูน
        for sg in (1, -1):
            a0 = -math.pi + q * math.pi / 10
            s.tube("t", [H(a0 + sg * v * .95, .02 + v * .80, .0145) for v in np.linspace(0, 1, 11)], .0030, G2, "metal", "body", 4)
    for q in range(20):
        for r in range(3):
            a = -math.pi + (q + .5 * (r % 2)) * math.pi / 10
            v = .10 + r * .23
            s.lathe("t", [(.0085, -.002), (.0075, .004), (.0005, .008)], H(a, v, .014), G1, "metal", "body", 4, H(a, v, 1) - H(a, v, 0))
    for b, y0, r, d, m in ((0, 1.372, .050, .026, 22), (1, 1.402, .044, .034, 20)):         # กรองศอซ้อนชั้น
        _band(s, _T, y0, 1.452, d, (G2, G1)[b], A)
        for k in range(m):
            a = -math.pi + (k + .5) * 2 * math.pi / m
            p = _T(a, y0 + .006, d + .003)
            o_ = _T(a, y0, 1) - _T(a, y0)
            o_ /= np.linalg.norm(o_)
            L = r * (1.9 if b == 0 and abs(a) < .3 else 1.3 if abs(a) < .6 else 1)
            t_ = np.cross([0, 1, 0], o_)
            w = 2 * math.pi / m * .115
            s.grid("t", [[p - t_ * w, p + o_ * .004, p + t_ * w], [p - t_ * w * .8 - [0, L * .5, 0], p + o_ * .009 - [0, L * .5, 0], p + t_ * w * .8 - [0, L * .5, 0]], [p - [0, L, 0]] * 3], (G1, G2)[b], "metal", "body", .002, out=p - o_)
            if k % 2 == 0:
                _gem(s, p + o_ * .006 - [0, L * .30, 0], o_, .0055, ("#b0201c", "#1f8f6c")[(k // 2) % 2], G1, 4)
    for a, y, r, d in ((0, 1.232, .030, .034), (math.pi, 1.240, .026, .028)):   # ตาบทิศ
        p = _T(a, y, d)
        n = np.array([0, 0, math.cos(a)])
        for q, w, dd in ((r * 2.2, G2, -.010), (r * 1.7, G1, -.003)):
            s.lathe("t", [(q, 0), (q * .94, .007), (q * .55, .012), (.0005, .013)], p + n * dd, w, "metal", "body", 4, n)
        _gem(s, p + n * .006, n, r * .52, "#c0241e", G1, 8)
        for k in range(4):
            b = k * math.pi / 2
            d_ = np.array([math.cos(b), math.sin(b), 0])
            _kra(s, p + d_ * r * 1.7 - n * .004, d_, np.cross(n, d_), r * 1.5, r * .9, .02, 2, n, G1, .2)
    for sg in (1, -1):                                        # สังวาลไขว้
        for z0 in (0, math.pi):
            S2 = lambda t, d: _T(z0 + sg * (1.35 - 1.62 * t), 1.205 - .185 * t, d)
            s.tube("t", [S2(t, .020) for t in np.linspace(0, 1, 15)], .0105, G1, "gold", "body", 7, .45)
            s.tube("t", [S2(t, .024) for t in np.linspace(0, 1, 15)], .0045, G2, "metal", "body", 5)
            for t in (.18, .38, .58, .78):
                _gem(s, S2(t, .026), S2(t, 1) - S2(t, 0), .0060, ("#1f8f6c", "#b0201c")[int(t * 10) % 2], G1, 4)
    # ผ้าคาดเอวและปั้นเหน่ง
    _band(s, _T, .982, 1.030, .022, "#7c1f22", A, False, "brocade", 3)
    s.tube("t", [_T(a, 1.030, .024) for a in A], .010, "#8c2428", "cloth", "body", 7)
    for sg in (1, -1):
        s.tube("t", [_T(sg * .10, 1.026, .034), _T(sg * .26, 1.044, .044), _T(sg * .30, 1.008, .046), _T(sg * .12, 1.004, .036)], [.012, .019, .017, .010], "#8c2428", "cloth", "body", 8, .7, 3)
    _band(s, _T, .925, .978, .034, G1, A)
    for k in range(18):
        a = -math.pi + k * math.pi / 9
        if abs(a) > .3:
            s.lathe("t", [(.017, -.002), (.015, .005), (.0005, .011)], _T(a, .952, .038), G1, "metal", "body", 4, _T(a, .952, 1) - _T(a, .952))
    p = _T(0, .952, .046)
    for q, c, dd in ((.066, G2, -.008), (.052, G1, 0), (.036, G2, .007)):
        s.lathe("t", [(q, 0), (q * .92, .008), (q * .5, .013), (.0005, .014)], p + [0, 0, dd], c, "metal", "body", 4, (0, 0, 1))
    _gem(s, p + [0, 0, .016], (0, 0, 1), .0150, "#c0241e", G1, 8)
    for k in range(4):
        d_ = np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2), 0])
        _kra(s, p + d_ * .046, d_, np.cross([0, 0, 1], d_), .040, .028, .02, 2, (0, 0, 1), G1, .2)
    return s


_LY = [.40, .45, .50, .56, .64, .74, .84, .92, .955]


def _Q(a, y, d=0):
    """ผ้านุ่งพองจีบโค้งรอบสองขา"""
    f = lambda t: float(np.interp(y, _LY, t))
    sn, cs = math.sin(a), math.cos(a)
    x = f([.215, .240, .268, .294, .308, .302, .274, .240, .224]) * math.copysign(abs(sn) ** .78, sn)
    z = f([.122, .138, .154, .174, .188, .194, .190, .178, .170]) * math.copysign(abs(cs) ** .72, cs)
    fold = .0085 * math.sin(y * 74 + abs(sn) ** 1.5 * 9 * (1 if cs > 0 else .9) + 1.2 * cs) * min(1, abs(sn) * 1.8) * min(1, (.95 - y) * 9)
    n = np.array([sn, 0, cs])
    return np.array([x, y - .022 * abs(sn) ** 2 * (y < .60) * (.60 - y) / .1, z]) + n / np.linalg.norm(n) * (d + fold)


def r_ykskirt():
    s = Life("ykskirt")
    s.old = 0
    A = np.linspace(-math.pi, math.pi, 57)
    hem = lambda a: .525 + .055 * math.exp(-(a / .5) ** 2) + .04 * math.exp(-((abs(a) - math.pi) / .5) ** 2)
    s.grid("t", [[_Q(a, hem(a) + (.955 - hem(a)) * v) for a in A] for v in np.linspace(0, 1, 34)], "#8a2723", "brocade", "body", .006, out=(0, .7, 0))
    for v, r, c in ((0, .0105, G1), (.075, .006, G2), (.105, .004, G1)):   # เชิงผ้าทอง
        s.tube("t", [_Q(a, hem(a) + (.955 - hem(a)) * v, .006) for a in A], r, c, "gold", "body", 6)
    s.grid("t", [[_Q(a, hem(a) + (.955 - hem(a)) * v, .005) for a in A] for v in (.012, .070)], G2, "brocade", "body", .003, out=(0, .7, 0))
    for sg in (1, -1):                                        # ห้อยข้างซ้อนสามชั้น
        for k, (w, L, c) in enumerate(((.98, .235, "#28543d"), (.84, .165, "#28543d"), (.66, .095, G1))):
            a0 = sg * 1.42
            G = [[_Q(a0 + u * w * (1 - .15 * v), .945 - v * L * (1 - .38 * u * u), .016 + .008 * k + .018 * v) for u in np.linspace(-1, 1, 15)] for v in np.linspace(0, 1, 8)]
            s.grid("t", G, c, "brocade" if k < 2 else "gold", "body", .005, out=(0, .8, 0))
            s.tube("t", [np.array(p) for p in G[-1]], .0065, G1, "metal", "body", 6)
            if k < 2:
                for u in (-.55, 0, .55):
                    p = _Q(a0 + u * w * .9, .945 - L * .72 * (1 - .38 * u * u), .034 + .008 * k)
                    o_ = p * [1, 0, 1]
                    _gem(s, p, o_, .0070, "#b0201c", G1, 4)
    return s


def _panel(name, z0, w0, w1, y1, sg):
    s = Life(name)                                            # ผ้าเหน็บหน้าหรือหลัง
    s.old = 0
    f = lambda u, v, d=0: np.array([u * (w0 + (w1 - w0) * v), .955 + (y1 - .955) * v, sg * (z0 + .030 * math.sin(v * 2.2) + .010 * math.cos(u * 5) * v + d)])
    U = np.linspace(-1, 1, 11)
    s.grid("t", [[f(u, v) for u in U] for v in np.linspace(0, 1, 15)], "#9a2c26", "brocade", "body", .008, out=(0, .7, -sg))
    for u in (-1, 1):
        s.grid("t", [[f(u * q, v, .006) for q in (.80, 1.0)] for v in np.linspace(0, 1, 15)], G2, "gold", "body", .003, out=(0, .7, -sg))
        for q in (.80, 1.0):
            s.tube("t", [f(u * q, v, .009) for v in np.linspace(0, 1, 15)], .0042, G1, "metal", "body", 5)
    for v in (.10, .24, .38, .52, .66, .80):                 # ดอกข้าวหลามตัดลงกลาง
        for r, c, d in ((.030, G2, .006), (.019, "#7c1f22", .011), (.010, G1, .015)):
            s.lathe("t", [(r, 0), (r * .9, .004), (.0005, .006)], f(0, v, d), c, "metal" if c != "#7c1f22" else "brocade", "body", 4, (0, 0, sg))
        for u in (-.55, .55):
            s.lathe("t", [(.011, 0), (.009, .003), (.0005, .005)], f(u, v + .07, .007), G1, "metal", "body", 4, (0, 0, sg))
    s.grid("t", [[f(u, v, .008) for u in U] for v in (.90, .985)], G1, "gold", "body", .004, out=(0, .7, -sg))
    for k in range(17):                                       # ชายครุย
        u = -1 + k / 8
        p = f(u, 1.0)
        s.tube("t", [p, p - [0, .032, 0]], [.0055, .0035], G1, "gold", "body", 5)
    if sg > 0:                                                # ห้อยหน้าทองปลายแหลม
        G = [[np.array([u * w, y, z0 + .030 + .008 * (1 - abs(u))]) for u in (-1, -.5, 0, .5, 1)] for y, w in ((.945, .050), (.90, .054), (.84, .046), (.79, .030), (.745, .001))]
        s.grid("t", G, G1, "gold", "body", .006, out=(0, .85, -1))
        for j in (0, 4):
            s.tube("t", [g[j] for g in G], .0045, G1, "metal", "body", 5)
        for y, r in ((.905, .014), (.862, .011), (.825, .008)):
            _gem(s, (0, y, z0 + .046), (0, 0, 1), r * .72, ("#c0241e", "#1f8f6c")[int(y * 100) % 2], G1, 4)
    return s


def _limb(p0, p1, prof, bulge=None):
    """พื้นผิวแขนขา: a รอบแกน, t 0..1 ตามยาว"""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    ax = (p1 - p0) / np.linalg.norm(p1 - p0)
    ex = np.cross([0, 0, 1], ax)
    ex /= np.linalg.norm(ex)
    ex = ex if ex[0] > 0 else -ex
    ez = np.array([0, 0, 1.0]) - ax * ax[2]
    ez /= np.linalg.norm(ez)
    T_, X_, Z_ = zip(*prof)

    def S_(a, t, d=0):
        rx, rz = np.interp(t, T_, X_), np.interp(t, T_, Z_)
        o = ex * math.sin(a) + ez * math.cos(a)
        b = bulge(a, t) if bulge else 0
        return p0 + (p1 - p0) * t + ex * math.sin(a) * rx + ez * math.cos(a) * rz + o * (d + b)
    return S_


def r_ykarm():
    s = Life("ykarm")                                         # แขนซ้าย (+x) เกมกลับด้านเป็นแขนขวา
    s.old = 0
    A = np.linspace(-math.pi, math.pi, 23)
    a_, f_, h_ = YJ['arm'], YJ['fore'], YJ['hand']
    up = _limb(a_, f_, [(-.12, .055, .062), (0, .078, .084), (.22, .076, .082), (.45, .066, .072), (.75, .054, .060), (1, .050, .054)], lambda a, t: .012 * math.exp(-(a / .8) ** 2 - ((t - .48) / .20) ** 2) + .010 * math.exp(-((abs(a) - math.pi) / .8) ** 2 - ((t - .38) / .22) ** 2))
    fo = _limb(f_, h_, [(0, .050, .054), (.20, .057, .061), (.45, .052, .055), (.80, .037, .040), (1.05, .032, .037)])
    s.lathe("t", [(.0005, .06), (.045, .048), (.070, .02), (.078, 0)], np.array(a_), YG, "fur", "body", 18, (-.10, 1, 0))
    s.grid("t", [[up(a, t) for a in A] for t in np.linspace(0, 1, 15)], YG, "fur", "body", 0, out=(np.array(a_) + f_) / 2)
    s.grid("t", [[fo(a, t) for a in A] for t in np.linspace(0, 1.02, 15)], YG, "fur", "body", 0, out=(np.array(h_) + f_) / 2)
    c = s.parts[-1]
    t = np.repeat(np.linspace(0, 1.02, 15), 23)[:len(c["V"])]
    c["C"] = _mx(c["C"], YT, _st(.80, .90, t))
    U_ = lambda a, y, d: up(a, y, d)
    for a0, y0, r, t0, tn in ((.2, .62, .11, 0, 6), (1.4, .60, .11, 2, 6), (2.6, .62, .11, 1, 6), (-1.0, .62, .11, 3, 6), (-2.2, .60, .10, 0, -6), (.8, .80, .075, 1, -6), (2.0, .82, .075, 2, 6), (-.4, .82, .075, 2, -6), (-1.7, .82, .075, 0, 6)):
        _curl(s, U_, a0, y0, r, t0, tn, asp=4.4)
    for y0, y1, d, col in ((.36, .50, .012, G1), (.40, .46, .017, G2)):   # พาหุรัด
        s.grid("t", [[up(a, y, d) for a in A] for y in (y0, y1)], col, "gold", "body", .004, out=up(0, .43) * .5 + up(math.pi, .43) * .5)
    for y in (.36, .50):
        s.tube("t", [up(a, y, .015) for a in A], .0055, G1, "metal", "body", 6)
    for a in (1.57, -1.57, 0):
        p, n = up(a, .43, .020), up(a, .43, 1) - up(a, .43)
        for q, c_, dd in ((.030, G1, 0), (.020, G2, .006)):
            s.lathe("t", [(q, 0), (q * .9, .006), (.0005, .010)], p + n * dd, c_, "metal", "body", 4, n)
        _gem(s, p + n * .011, n, .0070, "#b0201c", G1, 6)
    # ปลอกแขนทองปีกแหลม
    s.grid("t", [[fo(a, .30 + v * .56, .010 + .004 * math.sin(v * 9)) for a in A] for v in np.linspace(0, 1, 9)], G1, "gold", "body", .005, out=fo(0, .55) * .5 + fo(math.pi, .55) * .5)
    for v in (.30, .42, .74, .86):
        s.tube("t", [fo(a, v, .015) for a in A], .0055, G1, "metal", "body", 6)
    for a in (1.57, .9, 2.24):
        p, n = fo(a, .34, .012), fo(a, .34, 1) - fo(a, .34)
        ax = (np.array(f_) - h_) / np.linalg.norm(np.array(f_) - h_)
        _kra(s, p, ax + n * .16, np.cross(n, ax), .115 if a == 1.57 else .080, .062, .05, 2, n, G1, .16)
    p, n = fo(1.57, .58, .018), fo(1.57, .58, 1) - fo(1.57, .58)
    s.lathe("t", [(.032, 0), (.029, .006), (.0005, .012)], p, G2, "metal", "body", 4, n)
    _gem(s, p + n * .008, n, .0085, "#1f8f6c", G1, 8)
    s.grid("t", [[fo(a, .86 + v * .10, .009 + .003 * math.sin(a * 7)) for a in A] for v in (0, .5, 1)], "#7c1f22", "cloth", "body", .004, out=fo(0, .9) * .5 + fo(math.pi, .9) * .5)
    # มือกำ
    h = np.array(h_)
    g = h + [.004, -.078, .008]
    s.bx(tuple(h + [.0, -.050, .004]), (.050, .085, .078), YT, "fur")
    s.parts.pop()
    G = [[h + [.034 * (1 - .25 * v) * math.sin(a), .012 - .100 * v, .006 + (.042 + .006 * math.sin(v * 3)) * math.cos(a)] for a in A] for v in np.linspace(0, 1, 7)]
    s.grid("t", G, YT, "fur", "body", 0, out=h - [0, .05, 0])
    for i in range(4):                                        # นิ้วกำรอบด้าม (ด้ามตามแกน z)
        z = .041 - i * .0215 + .008
        r = .0135 - .0012 * (i == 3)
        s.tube("t", [h + [.020, -.070, z], h + [.022, -.100, z + .001], h + [-.004, -.116, z + .001], h + [-.026, -.100, z], h + [-.022, -.078, z]], [r * 1.05, r * 1.1, r, r * .95, r * .8], YT, "fur", "body", 9, 1, 3)
        s.lathe("t", [(.0005, .003), (.006, .002), (.007, 0)], h + [-.0335, -.088, z], "#6e4a32", "eye", "body", 8, (-1, .1, 0))
    s.tube("t", [h + [-.010, -.030, .040], h + [-.024, -.058, .052], h + [-.026, -.082, .040], h + [-.020, -.100, .022]], [.016, .0155, .0135, .010], YT, "fur", "body", 9, 1, 3)
    return s


def r_ykshoulder():
    s = Life("ykshoulder")                                    # อินทรธนูงอนขึ้น ซ้อนสองชั้น ข้างซ้าย
    s.old = 0
    for k, (x0, x1, y0, yt, w, c) in enumerate(((.120, .415, 1.462, 1.530, .150, G1), (.190, .372, 1.398, 1.318, .122, G2))):
        def f(u, v, d=0):
            x = x0 + (x1 - x0) * v
            y = y0 - .040 * math.sin(v * 2.1) * (1 - .4 * k) + (yt - y0 + .02) * v ** 3.2 - (.075 + .030 * k) * abs(u) ** 1.7 * (1 - .25 * v)
            return np.array([x + d * .3, y + d, -.006 + u * w * (1 - .55 * v ** 2.2)])
        U = np.linspace(-1, 1, 13)
        s.grid("t", [[f(u, v) for u in U] for v in np.linspace(0, 1, 13)], c, "gold", "body", .008, out=(x0 + .05, y0 - .25, 0))
        for g in ([f(-1, v, .004) for v in np.linspace(0, 1, 13)], [f(1, v, .004) for v in np.linspace(0, 1, 13)], [f(u, 1, .004) for u in U], [f(u, .04, .004) for u in U]):
            s.tube("t", g, .0068, G1, "metal", "body", 6)
        for v in (.26, .50, .74):
            s.tube("t", [f(u, v, .007) for u in np.linspace(-.9, .9, 11)], .0036, G2 if k == 0 else G1, "metal", "body", 5)
            for u in (-.6, 0, .6):
                s.lathe("t", [(.0095, 0), (.008, .004), (.0005, .008)], f(u * (1 - v * .3), v - .12, .007), G1, "metal", "body", 4, (.3, 1, u))
        if k == 0:
            _kra(s, f(0, .90), (.75, .95, 0), (1, .1, 0), .120, .095, .18, 2, (0, 0, 1), G1, .2)
            for u in (-.75, .75):
                _kra(s, f(u, .72), (.45, .75, u * .8), (1, 0, 0), .060, .042, .16, 0, None, G1, .2, "gold", 1)
            _gem(s, f(0, .40, .012), (.25, 1, 0), .0120, "#c0241e", G1, 8)
    return s


def r_ykleg():
    s = Life("ykleg")                                         # ขาซ้าย เท้าเปล่า
    s.old = 0
    A = np.linspace(-math.pi, math.pi, 23)
    t_, n_, f_ = YJ['thigh'], YJ['shin'], YJ['foot']
    th = _limb(t_, n_, [(0, .098, .108), (.4, .096, .104), (.8, .080, .086), (1, .072, .078)])
    sh = _limb(n_, f_, [(0, .072, .078), (.10, .070, .076), (.30, .075, .078), (.55, .062, .066), (.85, .044, .048), (1.0, .041, .046), (1.12, .038, .044)], lambda a, t: .016 * math.exp(-((abs(a) - math.pi) / .85) ** 2 - ((t - .30) / .19) ** 2))
    c_ = lambda S_, t: S_(0, t) * .5 + S_(math.pi, t) * .5
    s.grid("t", [[th(a, t) for a in A] for t in np.linspace(0, 1, 12)], YG, "cloth", "body", 0, out=c_(th, .5))
    s.grid("t", [[sh(a, t) for a in A] for t in np.linspace(0, 1.12, 20)], YT, "fur", "body", 0, out=c_(sh, .5))
    s.grid("t", [[th(a, .62 + v * .42, .008 + .004 * math.sin(a * 5 + v * 4)) for a in A] for v in np.linspace(0, 1, 6)], "#28543d", "brocade", "body", .004, out=c_(th, .8))
    s.grid("t", [[sh(a, v * .15, .012 + .004 * math.sin(a * 5 + v * 4)) for a in A] for v in np.linspace(0, 1, 4)], "#28543d", "brocade", "body", .004, out=c_(sh, .1))
    s.grid("t", [[sh(a, .12 + v * .22, .014 + .008 * v) for a in A] for v in np.linspace(0, 1, 5)], G1, "gold", "body", .006, out=c_(sh, .1))   # เชิงกางเกงทอง
    for v in (.12, .19, .34):
        s.tube("t", [sh(a, v, .024) for a in A], .0068, G1, "metal", "body", 6)
    for k in range(10):
        a = k * math.pi / 5
        s.lathe("t", [(.013, 0), (.011, .005), (.0005, .010)], sh(a, .265, .024), G2, "metal", "body", 4, sh(a, .1, 1) - sh(a, .1))
    for v in (.80, .90):                                      # กำไลข้อเท้า
        s.tube("t", [sh(a, v, .009) for a in A], .0095, G1, "gold", "body", 8)
    p, n = sh(0, .85, .014), np.array([0, 0, 1.0])
    s.lathe("t", [(.026, 0), (.023, .006), (.0005, .012)], p, G1, "metal", "body", 4, n)
    _gem(s, p + n * .008, n, .0070, "#b0201c", G1, 6)
    # เท้า
    f = np.array([f_[0], 0, f_[2]])
    prof = [(-.052, .030, .046, .028), (-.036, .040, .066, .034), (0, .043, .098, .046), (.045, .046, .086, .042), (.090, .052, .060, .031), (.130, .055, .042, .022), (.152, .052, .032, .016)]
    G = []
    for z, w, h, m in prof:
        G.append([f + [w * math.sin(a) * (1 + .06 * (math.sin(a) > 0)), max(.002, m + (h - m if math.cos(a) > 0 else m) * math.cos(a)), z] for a in A])
    s.grid("t", [[f + [0, .025, -.060]] * len(A)] + G + [[f + [0, .016, .156]] * len(A)], YT, "fur", "body", 0, out=f + [0, .03, .05])
    for i, (x, L, r) in enumerate(((-.036, .040, .0175), (-.012, .036, .0125), (.008, .032, .0118), (.026, .026, .0110), (.042, .020, .0102))):
        p = f + [x * 1.0, r * 1.02, .138 - i * .006]
        s.tube("t", [p, p + [0, .003, L * .55], p + [0, -.002, L]], [r * .98, r * 1.05, r * .55], YT, "fur", "body", 9, .9, 3)
        s.lathe("t", [(.0005, .002), (r * .55, .0015), (r * .6, 0)], p + [0, r * .78, L * .72], "#6e4a32", "eye", "body", 7, (0, 1, .5))
    for a0, y0, r in ((0, .60, .07), (1.2, .62, .06), (-1.2, .62, .06)):
        _curl(s, sh, a0, y0, r, 0, 6, .0022, "#3f7a56", 4.0, .0015)
    return s


def r_ykhead():
    ch = [([(0, 172, 20, 92, 86)], 10, 0), ([(0, 116, 62, 70, 82)], 36, 0), ([(0, 24, 6, 70, 74), (0, -50, 0, 76, 86)], 24, 0), ([(60, 118, 96, 30, 28)], 18, 0), ([(62, 74, 70, 30, 26)], 20, 0),
          ([(0, 184, 116, 16, 16), (36, 198, 116, 16, 15), (76, 184, 84, 13, 12)], 13, 0), ([(0, 168, 130, 17, 17), (0, 138, 158, 21, 22)], 13, 0), ([(0, 128, 166, 19, 20), (25, 124, 148, 16, 14)], 8, 0),
          ([(12, 113, 166, 6, 7)], 4, 1), ([(0, 40, 104, 31, 40)], 18, 0), ([(0, 80, 150, 17, 18), (36, 84, 138, 16, 17), (68, 98, 104, 8, 9)], 6, 1),
          ([(0, 102, 150, 8.5, 8.5), (36, 105, 140, 8.5, 8.5), (74, 112, 100, 6, 6)], 6, 0), ([(0, 58, 141, 10.5, 10), (36, 62, 130, 10.5, 10), (72, 90, 98, 6, 6)], 6, 0),
          ([(37, 158, 124, 22, 22)], 5, 1), ([(18, 171, 131, 7.5, 7.5), (38, 180, 132, 7.5, 7.5), (60, 167, 112, 6, 6)], 6, 0), ([(18, 146, 134, 6.5, 6.5), (38, 138, 134, 6.5, 6.5), (60, 152, 112, 5, 5)], 6, 0)]

    def paint(V, N):
        x, y, z = np.abs(V[:, 0]) * 1000, V[:, 1] * 1000, V[:, 2] * 1000
        co = np.tile(srgb("#c08a5c"), (len(V), 1)) * (1 + .09 * noise3(V, 40, 1))[:, None]

        def seg(pts):
            d = np.full(len(V), 1e3)
            for a, b in zip(pts, pts[1:]):
                a, b = np.array(a, float), np.array(b, float)
                D = b - a
                P = np.c_[x, y]
                t = np.clip(((P - a) @ D) / (D @ D), 0, 1)
                d = np.minimum(d, np.linalg.norm(P - a - D * t[:, None], axis=1))
            return d
        fr = z > 40
        gr = "#2b6f4c"
        co = _mx(co, gr, _st(44, 34, y) * (z > -30))                                  # เคราเขียว
        co = _mx(co, gr, _st(18, 14, seg([(22, 196), (46, 212), (86, 196), (98, 172)])) * fr)  # หน้าผาก
        co = _mx(co, gr, _st(12, 9, seg([(56, 150), (80, 140), (92, 116), (80, 92), (62, 96)])) * fr)
        co = _mx(co, gr, _st(8, 5.5, seg([(20, 118), (40, 112), (56, 120), (54, 134), (42, 134)])) * fr)
        co = _mx(co, gr, _st(9, 6, seg([(84, 70), (72, 48), (50, 34)])) * fr)
        for pts in ([(58, 150), (84, 140), (97, 114), (82, 86)], [(20, 122), (42, 116), (62, 124)], [(12, 22), (34, 30), (56, 22), (70, 40)], [(24, 212), (50, 226)]):
            co = _mx(co, "#e8c070", _st(3.0, 1.6, seg(pts)) * fr * .9)
        d = seg([(0, 100), (36, 104), (74, 113), (74, 100), (36, 60), (0, 56)])
        co = _mx(co, "#c4402c", _st(12.5, 9.5, d) * (z > 74))
        co = _mx(co, "#3a0f0c", ((y < 98) & (y > 62) & (x < 64) & (z < 140) & (z > 76) & (d > 8.5)) * 1.0)
        co = _mx(co, "#b0583c", _st(1.0, .6, np.hypot(x / 30, (y - 130) / 24)) * (z > 138) * .75)
        co = _mx(co, "#1d4a34", _st(9, 6, seg([(5, 191), (36, 207), (80, 190)])) * (z > 50))
        d = np.hypot((x - 38) * .85, y - 158)
        co = _mx(co, "#f0e4c6", _st(30, 27, d) * (z > 82))
        co = _mx(co, "#7c241c", _st(25, 22, d) * (z > 82))
        co = _mx(co, "#2a211c", _st(-8, -26, z) * (y > 6) * 1.0)                      # ผมหลังศีรษะ
        return co
    B_, q = _organic("ykhead", [(-145, 145), (-320, 90), (-215, 110)], 2.2, ch, paint, 19000)
    s = Life("yh")
    s.old = 0
    G = lambda x, y, z: np.array([x, y, z], float) / 1000
    for sg in (1, -1):
        e, ax = G(37 * sg, 158, 118), (sg * .16, -.03, 1)
        s.lathe("t", [(.0004, .0225), (.007, .0215), (.0145, .0172), (.0198, .009), (.0222, 0), (.021, -.008)], e, "#f6f1e2", "eye", "body", 20, ax)
        s.lathe("t", [(.0004, .0238), (.006, .0229), (.0108, .0205), (.0120, .0180)], e, "#4a8a5a", "eye", "body", 18, ax)
        s.lathe("t", [(.0003, .0248), (.0048, .0240), (.0060, .0222)], e, "#080403", "eye", "body", 14, ax)
        s.tube("t", [G(44 * sg, 64, 122), G(51 * sg, 84, 139), G(57 * sg, 108, 142), G(58 * sg, 134, 130)], [.0125, .0118, .0082, .0006], "#f3ead2", "eye", "body", 10, 1, 5)
        s.tube("t", [G(30 * sg, 103, 136), G(31 * sg, 88, 145), G(32 * sg, 74, 144)], [.0070, .0058, .0005], "#f3ead2", "eye", "body", 8, 1, 3)
        s.tube("t", [G(6 * sg, 180, 137), G(30 * sg, 205, 133), G(62 * sg, 206, 110), G(90 * sg, 190, 76)], [.003, .0070, .0065, .002], "#1f5a3c", "fur", "body", 7, .7, 3)
        # กรรเจียกจร
        for k, (h, w, z, c) in enumerate(((.190, .082, 10, G1), (.120, .062, -14, G2))):
            _kra(s, G(98 * sg, 112 - k * 14, z), (sg * .42, 1, -.22), (sg * .5, 0, -1), h, w, .20, 4 if k == 0 else 1, (sg, -.25, .35), c, .16)
        _kra(s, G(98 * sg, 112, 16), (sg * .12, -1, .05), (0, .1, 1), .100, .054, .24, 2, (sg, 0, .3), G1, .2)
        _gem(s, G(106 * sg, 122, 18), (sg, 0, .3), .0115, "#1f8f6c", G1, 8)
    for i in range(-4, 5):
        x = i * 9.8
        z = 140 - abs(x) ** 1.8 * .012
        if abs(i) != 3:
            s.bx(G(x, 90, z), (.0086, .015, .007), "#f0e8d2", "eye")
        s.bx(G(x, 70, z - 3), (.0084, .012, .007), "#f0e8d2", "eye")
    # มงกุฎยอดชัย
    L = lambda prof, col=G1, kind="gold", seg=28: s.lathe("t", [(r / 1000, y / 1000) for r, y in prof], (0, 0, .016), col, kind, "body", seg, sx=.95)
    L([(106, 200), (117, 202), (119, 211), (110, 217), (110, 236), (119, 241), (118, 250), (104, 254)])
    for k in range(24):
        a = 2 * math.pi * k / 24
        d = np.array([math.sin(a) * .95, 0, math.cos(a)])
        h = .064 - (.018 if k % 2 else 0) + .030 * math.exp(-(min(a, 2 * math.pi - a) / .35) ** 2)
        _kra(s, np.array([0, .250, .016]) + d * .114, np.array([0, 1, 0]) + d * .10, np.cross([0, 1, 0], d), h, .034, .0, 2 if k % 2 == 0 else 0, d, (G1, G2)[k % 2], .22)
        _gem(s, np.array([0, .2265, .016]) + d * .1125, d, .0062, ("#b0201c", "#1f8f6c")[k % 2], G1, 4)
    for k in range(18):
        a = 2 * math.pi * k / 18
        d = np.array([math.sin(a) * .95, 0, math.cos(a)])
        _kra(s, np.array([0, .278, .016]) + d * .086, np.array([0, 1, 0]) + d * .02, np.cross([0, 1, 0], d), .050, .034, 0, 0, d, G1, .2, "gold", 1)
    L([(104, 250), (98, 268), (90, 284), (76, 300), (80, 306), (80, 314), (66, 322)], G2)
    L([(68, 320), (74, 326), (74, 336), (58, 346), (52, 356), (60, 362), (60, 370), (44, 378)])
    L([(42, 376), (54, 392), (57, 408), (51, 428), (38, 446), (30, 456)], "#1f6a4a", "eye", 24)       # ดุมแก้วเขียว
    for k in range(8):
        a = k * math.pi / 4
        d = np.array([math.sin(a) * .95, 0, math.cos(a)])
        s.tube("t", [np.array([0, y / 1000, .016]) + d * (r + 1.5) / 1000 for r, y in ((42, 376), (54, 392), (57, 408), (51, 428), (38, 446), (30, 456))], .0040, G1, "metal", "body", 5)
    L([(30, 454), (42, 460), (42, 470), (28, 478), (24, 490), (32, 496), (32, 504), (20, 512), (17, 524), (23, 530), (22, 538), (12, 548), (9, 576), (13, 584), (6, 594), (.5, 662)], G1, "metal", 18)
    return _finish("ykhead", B_, q, s.parts)


def r_ykclub():
    s = Life("ykclub")                                        # กระบองหกเหลี่ยมตอกหมุดทอง ปลาย +y มือจับที่ 0
    s.old = 0
    s.lathe("t", [(.0005, -.300), (.016, -.270), (.028, -.240), (.020, -.214), (.032, -.200), (.032, -.186), (.020, -.176)], (0, 0, 0), G1, "metal", "body", 14)
    s.lathe("t", [(.0185, -.18), (.0185, .16)], (0, 0, 0), "#3a2620", "leather", "body", 12)
    s.tube("t", [(.0195 * math.cos(t), -.175 + t * .0086, .0195 * math.sin(t)) for t in np.linspace(0, 38, 130)], .0032, "#8a6a44", "leather", "body", 4)
    s.lathe("t", [(.020, .150), (.040, .162), (.040, .176), (.028, .186), (.034, .205), (.052, .225), (.054, .240), (.044, .250)], (0, 0, 0), G1, "metal", "body", 18)
    r = lambda y: .044 + .030 * (y - .25) / .75
    s.lathe("t", [(r(.25), .25), (r(.62), .62), (r(1.0), 1.0)], (0, 0, 0), "#4a3e38", "wood", "body", 6)
    for y0, h in ((.25, .035), (.98, .045)):
        s.lathe("t", [(r(y0) + .004, y0 - h * .3), (r(y0) + .013, y0), (r(y0) + .013, y0 + h * .6), (r(y0) + .004, y0 + h)], (0, 0, 0), G1, "gold", "body", 6)
    for k in range(6):
        a = k * math.pi / 3
        a2 = a + math.pi / 6
        s.tube("t", [(math.cos(a) * (r(y) + .002), y, math.sin(a) * (r(y) + .002)) for y in (.27, .62, .98)], .0062, G2, "gold", "body", 6)
        for j in range(8):
            y = .325 + j * .084
            n = np.array([math.cos(a2), 0, math.sin(a2)])
            p = n * (r(y) * .866) + [0, y, 0]
            s.lathe("t", [(.020, 0), (.018, .005), (.010, .010), (.0005, .034)], p, G1, "metal", "body", 4, n)
    s.lathe("t", [(r(1) + .004, 1.02), (.066, 1.04), (.050, 1.06), (.058, 1.07), (.040, 1.09), (.020, 1.12), (.0005, 1.18)], (0, 0, 0), G1, "metal", "body", 12)
    return s


REF = [r_nagabody, r_nagahead, r_ykbody, r_ykskirt, lambda: _panel("ykfront", .188, .070, .098, .400, 1), lambda: _panel("ykback", .190, .080, .110, .420, -1), r_ykarm, r_ykshoulder, r_ykleg, r_ykhead, r_ykclub]
