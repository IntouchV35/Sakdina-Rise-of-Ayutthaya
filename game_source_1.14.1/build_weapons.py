# build_weapons.py : อาวุธ 5 สาย x 8 ชั้นยศ ตาม ref S__14098462-467  ปลายชี้ +Y จุดจับอยู่ที่ (0,0,0)
KIND += [k for k in ("steel", "tiger", "feather") if k not in KIND]


class Prop(Beast):
    def __init__(s, name):
        s.name, s.parts, s.bn, s.par, s.J, s.seg, s.body = name, [], ["body"], [None], {"body": np.zeros(3)}, {"body": ([np.zeros(3), np.array([0, .1, 0])], 1)}, {}

    def add(s, piece, V, F, U, col, kind, bind="body", thick=0, close=True):
        Beast.add(s, "all", V, F, U, col, kind, "body", thick)

    def done(s, lim=.12, rays=22, sharp=38):
        V = np.concatenate([q["V"] for q in s.parts])
        U = np.concatenate([q["U"] for q in s.parts])
        C = np.concatenate([q["C"] for q in s.parts])
        K = np.concatenate([np.full(len(q["V"]), KIND.index(q["kind"])) for q in s.parts])
        F, n = [], 0
        for q in s.parts:
            F += [tuple(i + n for i in f) for f in q["F"]]
            n += len(q["V"])
        me = new_mesh(s.name, V, F)
        me.set_sharp_from_angle(angle=math.radians(sharp))
        me.calc_loop_triangles()
        nl = len(me.loops)
        cn = np.empty(nl * 3, np.float32)
        me.corner_normals.foreach_get("vector", cn)
        cn = cn.reshape(-1, 3)
        vi = np.empty(nl, int)
        me.loops.foreach_get("vertex_index", vi)
        _, first, inv = np.unique(np.c_[vi, np.round(cn * 30).astype(int)], axis=0, return_index=True, return_inverse=True)
        T = inv.reshape(-1)[np.array([t.loops for t in me.loop_triangles])]
        v, N = vi[first], cn[first]
        bt = BVHTree.FromPolygons(V.tolist(), F)
        R = random.Random(5)
        dirs = []
        while len(dirs) < rays:
            d = np.array([R.gauss(0, 1) for _ in range(3)])
            dirs.append(d / np.linalg.norm(d))
        a = np.zeros(len(v))
        for i, (p, n) in enumerate(zip(V[v], N)):
            k = m = 0
            for d in dirs:
                c = float(d @ n)
                if c > .08:
                    m += c
                    if bt.ray_cast(Vector(p + n * .0015), Vector(d), lim)[0]:
                        k += c
            a[i] = 1 - k / max(m, .01)
        q = dict(P=V[v], N=N, U=U[v], C=C[v] * (.42 + .58 * a[:, None]), W=np.ones((len(v), 1)), K=K[v], F=T)
        s.body = {0: q}
        s.out = {}
        return q


# สีตามยศ: โลหะประกอบ ด้าม ฝัก
FIT = ["#5d5a55", "#8a6d42", "#b4863f", "#b98a40", "#cf9a42", "#dba645", "#e8b34a", "#f2c155"]
GRIP = ["#5b3d26", "#6b4526", "#5a3620", "#4f2d1a", "#6a3f22", "#5e3018", "#6e3a1c", "#7a3d1c"]
SHEATH = ["#4a3220", "#8c2a1e", "#8a231b", "#93251c", "#9a261c", "#a1281d", "#a8281d", "#b02a1e"]
STEEL = "#cdd2d6"


def edge(w, spine, L, prof, th, y0, bow, n=22, x=0):
    """ใบมีดคมเดียว prof(t)->ความกว้าง, bow(t)->เส้นสันโค้งในแกน z คืนกริดปิดรอบ"""
    G = []
    for i in range(n):
        t = i / (n - 1)
        z0, wd = bow(t), prof(t)
        k = th * (1 - .55 * t) * min(1, wd / (w * .5) + .02)
        y = y0 + L * t
        # สัน -> ร่อง -> แนวลับ -> คม
        G.append([(x + k * .55, y, z0), (x + k, y, z0 + wd * .10), (x + k * .72, y, z0 + wd * .28), (x + k * .95, y, z0 + wd * .55), (x, y, z0 + wd), (x - k * .95, y, z0 + wd * .55), (x - k * .72, y, z0 + wd * .28), (x - k, y, z0 + wd * .10), (x - k * .55, y, z0)])
    return G


def closed(s, G, col, kind):
    G = np.array(G, float)
    a, b = G.shape[:2]
    c = G.mean(1)
    V = np.r_[G.reshape(-1, 3), c[:1], c[-1:]]
    F = [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(b)]
    F += [((j + 1) % b, j, a * b) for j in range(b)] + [((a - 1) * b + j, (a - 1) * b + (j + 1) % b, a * b + 1) for j in range(b)]
    t = sum(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ (V[f[0]] - c[min(a - 1, f[0] // b)]) for f in F[:(a - 1) * b])
    if t < 0:
        F = [f[::-1] for f in F]
    s.add("all", V, F, np.c_[V[:, 2], V[:, 1]], col, kind)


def flame(s, y, z0, w, h, col, side=1, x=.006, n=3):
    """กระจังทองหุ้มโคนใบ: กลีบซ้อนแบบกนก"""
    for sd in (1, -1):
        for k in range(n):
            f = (k - (n - 1) / 2) / max(1, n - 1) * 2
            H_ = h * (1 - .45 * abs(f))
            q = []
            for t in np.linspace(0, 1, 7):
                ww = w / n * 1.15 * (math.sin(math.pi * min(1, t * .86 + .14)) ** .8)
                zc = z0 + w * f * .36 * (1 - t * .45)
                q.append([(sd * (x - t * .002), y + H_ * t, zc + ww * u * .5) for u in (-1, 0, 1)])
                q[-1][1] = (sd * (x + .0045 * (1 - t * .7)), y + H_ * t, zc)
            s.grid("all", q, col, "metal", "body", 0, out=(0, y + h * .4, z0))


def rings(s, prof, col, y=0, z=0, seg=14, kind="metal"):
    s.lathe("all", prof, (0, y, z), col, kind, "body", seg)


def lotus(s, y, r, col, d=1, z=0, gem=None):
    """หัวบัวตูม"""
    rings(s, [(r * .55, 0), (r * .95, d * r * .35), (r * .55, d * r * .7), (r * .8, d * r * 1.0), (r * 1.25, d * r * 1.7), (r * 1.1, d * r * 2.4), (r * .55, d * r * 3.2), (r * .16, d * r * 3.9), (.0004, d * r * 4.3)], col, y, z, 14)
    if gem:
        for a in range(4):
            s.lathe("all", [(r * .26, 0), (r * .2, r * .12), (.0003, r * .18)], (r * 1.16 * math.cos(a * 1.571), y + d * r * 1.75, z + r * 1.16 * math.sin(a * 1.571)), gem, "eye", "body", 7, (math.cos(a * 1.571), 0, math.sin(a * 1.571)))


def wrap_grip(s, y0, y1, r, col, step=.012, kind="leather", twist=True, z=0):
    n = max(3, int((y1 - y0) / step))
    s.tube("all", [(0, y0 + (y1 - y0) * i / (n * 2), z) for i in range(n * 2 + 1)], [r * (1.0 if i % 2 else 1.13) for i in range(n * 2 + 1)], col, kind, "body", 10)


def hair_tassel(s, y, r0, L, col, seed=1, n=22, z=0):
    R = random.Random(seed)
    c = srgb(col)
    s.lathe("all", [(r0 * .8, 0), (r0 * 1.6, -L * .12), (r0 * 2.0, -L * .4), (r0 * 1.5, -L * .7), (.002, -L * .92)], (0, y, z), c * .55, "hair", "body", 10)
    for i in range(n):
        a = 6.283 * i / n + R.random() * .3
        d = np.array([math.cos(a), 0, math.sin(a)])
        l = L * R.uniform(.85, 1.15)
        o = np.array([0, y, z])
        s.tube("all", [o + d * r0 * .9, o + d * r0 * 2.0 - [0, l * .25, 0], o + d * r0 * 2.3 - [0, l * .6, 0], o + d * r0 * R.uniform(.8, 1.8) - [0, l, 0]], [r0 * .4, r0 * .55, r0 * .45, .0008], c * R.uniform(.7, 1.3), "hair", "body", 4, .6, 2)


def cord_tassel(s, p, L, col, gold):
    p = np.array(p, float)
    s.tube("all", [p, p + [.012, -L * .15, .012], p + [.010, -L * .4, .014], p + [.004, -L * .55, .010]], .0035, col, "cloth", "body", 5, sub=3)
    q = p + [.004, -L * .55, .010]
    s.lathe("all", [(.004, .01), (.010, .002), (.010, -.010), (.007, -.014)], q, gold, "metal", "body", 8)
    s.tuft("all", q - [0, .012, 0], L * .5, col, "body", 7, .17)


def w_sword(t):
    s = Prop(f"dual{t}")
    fit, L = FIT[t], .64 + t * .012
    w = .036 + t * .0012
    prof = lambda u: w * (1 + .22 * u - .10 * math.sin(u * 3.1)) * (1 if u < .84 else max(.0, 1 - ((u - .84) / .16) ** 2.2))
    bow = lambda u: -w * .45 - .070 * u * u + (.036 * ((u - .84) / .16) ** 1.6 * 0 if u > .84 else 0)
    closed(s, edge(w, 0, L, prof, .0042, .125, bow), STEEL if t else "#a9aaa8", "steel")
    if t >= 3:                                              # คร่ำทองตามสันใบ
        m = .22 + .10 * (t - 3)
        for sd in (1, -1):
            s.grid("all", [[(sd * (.0043 * (1 - .5 * u)), .13 + L * u, bow(u) + prof(u) * f) for f in (.12, .27)] for u in np.linspace(.01, m, 9)], fit, "gold", "body", 0, us=3, out=(0, .3, 0))
        flame(s, .122, -.002, w * .95, .055 + t * .006, fit, x=.0062)
    rings(s, [(.012, .092), (.0165, .098), (.0165, .112), (.012, .118)], fit)
    gr = .034 + t * .0014                                   # โกร่งดาบ
    rings(s, [(.012, .112), (gr * .9, .113), (gr, .117), (gr * .98, .121), (gr * .7, .124), (.013, .126)], fit, seg=20)
    if t >= 4:
        for a in range(8):
            s.stud("all", (gr * .72 * math.cos(a * .785), .123, gr * .72 * math.sin(a * .785)), (0, 1, 0), .0045, "body", fit)
    wrap_grip(s, -.095, .092, .0125, GRIP[t], .011, "leather" if t < 2 else "straw")
    for y in ((-.095, .092) if t < 5 else (-.095, 0, .092)):
        rings(s, [(.0125, y - .008), (.0160, y - .005), (.0165, y), (.0160, y + .005), (.0125, y + .008)], fit)
    if t == 0:
        rings(s, [(.012, -.10), (.017, -.108), (.016, -.122), (.0004, -.130)], fit)
    else:
        lotus(s, -.100, .0125 + t * .0006, fit, -1, gem="#b0201c" if t >= 7 else None)
    if t >= 4:
        cord_tassel(s, (0, -.128, 0), .16, "#a3241c", fit)
    return s


def w_sheath(t):
    """ฝักดาบคู่ไขว้หลังพร้อมสายสะพาย: พิกัดจากกระดูกอก"""
    s = Prop(f"sheath{t}")
    fit = FIT[t]
    for sd in (1, -1):
        A, B_ = np.array([sd * .150, .235, -.205 - .012 * sd]), np.array([-sd * .165, -.275, -.190 - .012 * sd])
        d = B_ - A
        P = [A + d * u + np.array([-sd * .030 * math.sin(u * math.pi), 0, 0]) for u in np.linspace(0, 1, 9)]
        s.tube("all", P, [.024, .0245, .0245, .024, .0235, .023, .022, .021, .018], SHEATH[t], "leather" if t < 2 else "wood", "body", 10, .62)
        n = d / np.linalg.norm(d)
        for u, l in ((0, .028), (.30, .014), (.55, .014), (.90, .055 + .008 * t)):
            i = u * 8
            p = P[int(i)] + (P[min(8, int(i) + 1)] - P[int(i)]) * (i % 1)
            r = np.interp(u, [0, 1], [.027, .0215])
            s.tube("all", [p - n * l * .5, p + n * l * .5], r, fit, "metal" if t < 4 or l < .04 else "gold", "body", 12, .66)
        s.lathe("all", [(.019, 0), (.020, .008), (.012, .024), (.0005, .032)], P[-1], fit, "metal", "body", 10, n)
    for sd in (1, -1):                                       # สายหนังรัดกากบาท
        s.tube("all", [(sd * .060, .085, -.185), (sd * .045, .04, -.232), (0, -.02, -.240), (-sd * .045, -.08, -.232), (-sd * .060, -.125, -.180)], .010, "#4a2a18", "leather", "body", 7, .5, 3)
    s.lathe("all", [(.030, 0), (.031, .004), (.022, .010), (.012, .016), (.0005, .018)], (0, -.02, -.243), fit, "metal", "body", 16, (0, 0, -1))
    return s


def w_spear(t):
    s = Prop(f"spear{t}")
    fit = FIT[t]
    top = 1.05
    sh = ["#6b4a2c", "#6b4a2c", "#6a3a22", "#5e2f1c", "#54281a", "#5a241a", "#64211a", "#6e1f19"][t]
    s.tube("all", [(0, -.88 + 1.93 * i / 10, 0) for i in range(11)], [.0135, .0138] + [.0140] * 7 + [.0135, .013], sh, "wood", "body", 10)
    wrap_grip(s, -.20, .26, .0150, "#a98a58" if t >= 1 else "#5a4028", .016, "straw" if t else "leather")
    for y in (-.21, .27):
        rings(s, [(.0140, y - .010), (.0185, y - .006), (.0185, y + .006), (.0140, y + .010)], fit)
    rings(s, [(.0140, -.80), (.0175, -.805), (.0185, -.87), (.0145, -.885), (.019, -.90), (.013, -.93), (.0004, -1.0)], fit)
    if t:
        hair_tassel(s, .99, .014, .16 + t * .012, "#a4211a" if t < 7 else "#b5241b", t)
    # ปลอกคอหอก
    rings(s, [(.0145, .955), (.0195, .965), (.0195, .990), (.0160, 1.000), (.0165, 1.03), (.0215, 1.045), (.0215, 1.060), (.0150, 1.075), (.0135, 1.13)], fit)
    if t >= 4:
        rings(s, [(.0135, 1.10), (.022, 1.112), (.026, 1.13), (.020, 1.148), (.012, 1.158)], fit)
    H_, W_ = .25 + t * .018, .024 + t * .0022
    y0 = 1.125
    G = []
    for i in range(18):
        u = i / 17
        wd = W_ * (np.interp(u, [0, .10, .30, .55, .80, .94, 1], [.36, .58, 1, .92, .58, .24, .012]))
        th = .0062 * (1 - .7 * u)
        G.append([(th, y0 + H_ * u, 0), (th * .45, y0 + H_ * u, wd * .55), (0, y0 + H_ * u, wd), (-th * .45, y0 + H_ * u, wd * .55), (-th, y0 + H_ * u, 0), (-th * .45, y0 + H_ * u, -wd * .55), (0, y0 + H_ * u, -wd), (th * .45, y0 + H_ * u, -wd * .55)])
    closed(s, G, STEEL if t else "#a4a5a3", "steel")
    if t >= 3:
        flame(s, y0 - .012, 0, W_ * 1.7, .06 + .012 * t, fit, x=.0085)
    if t >= 6:
        for sd in (1, -1):                                  # กิ่งข้างทอง
            s.tube("all", [(0, 1.09, 0), (0, 1.10, sd * .028), (0, 1.13, sd * .046), (0, 1.175, sd * .044)], [.009, .009, .007, .001], fit, "metal", "body", 8, sub=3)
    return s


def w_ngaw(t):
    s = Prop(f"ngaw{t}")
    fit = FIT[t]
    s.tube("all", [(0, -.95 + 1.85 * i / 8, 0) for i in range(9)], .0155, "#1e1512" if t < 5 else "#6e1f19", "wood", "body", 10)
    rings(s, [(.0155, -.70), (.0195, -.71), (.0195, -.90), (.0155, -.91), (.021, -.93), (.013, -.97), (.0004, -1.05)], fit, kind="gold")
    rings(s, [(.0155, .55), (.0205, .56), (.0205, .80), (.0170, .815)], fit, kind="gold")
    rings(s, [(.017, .80), (.030, .815), (.034, .83), (.026, .845), (.018, .86), (.020, .89)], fit)
    wrap_grip(s, -.20, .26, .0168, "#8a2219", .016, "cloth")
    L, w = .56, .062
    prof = lambda u: w * np.interp(u, [0, .12, .35, .62, .85, .95, 1], [.62, .72, .92, 1.18, 1.0, .55, .03])
    bow = lambda u: -w * .36 + .05 * math.sin(u * 2.4) - .16 * max(0, u - .35) ** 1.7
    G = np.array(edge(w, 0, L, prof, .0055, .875, bow, 26))
    G[:, :, 2] *= -1
    closed(s, G, STEEL, "steel")
    # เดือยสันง้าว
    zb = lambda u: -bow(u)
    s.tube("all", [(0, .875 + L * .30, zb(.30) - .004), (0, .875 + L * .36, zb(.36) + .022), (0, .875 + L * .45, zb(.42) + .046), (0, .875 + L * .55, zb(.45) + .052)], [.011, .0095, .006, .0006], STEEL, "steel", "body", 8, .5, 4)
    for sd in (1, -1):
        s.grid("all", [[(sd * .0066 * (1 - .4 * u), .885 + L * u, -(bow(u) + prof(u) * f)) for f in (.06, .30)] for u in np.linspace(.0, .72, 14)], fit, "gold", "body", 0, us=2.5, out=(0, 1, 0))
    flame(s, .865, 0, w * 1.0, .13, fit, x=.0085)
    cord_tassel(s, (.02, .80, 0), .30, "#a3241c", fit)
    return s


def w_bow(t):
    s = Prop(f"bow{t}")
    fit = FIT[t]
    H_ = .66 + t * .012
    pts = [(0, H_, -.115), (0, H_ * .955, -.085), (0, H_ * .84, -.015), (0, H_ * .62, .050), (0, H_ * .36, .068), (0, H_ * .14, .030), (0, 0, .004)]
    P = crom(np.array(pts), 5)
    P = np.r_[P, (P * [1, -1, 1])[-2::-1]]
    n = len(P)
    r = np.interp(np.abs(np.linspace(-1, 1, n)), [0, .12, .3, .75, .93, 1], [.0165, .0150, .0165, .0125, .0085, .0065])
    lim = ["#7a5630", "#7a4a26", "#5e331b", "#4a2516", "#3a1c12", "#6a2018", "#7a1f18", "#8a1f18"][t]
    s.tube("all", P, r, lim, "wood", "body", 10, 1.35)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    wrap_grip(s, -.075, .075, .0195, GRIP[t] if t < 5 else "#8a2219", .011, "leather" if t < 3 else "cloth", z=.006)
    for sg in (1, -1):
        s.lathe("all", [(.0185, -.010), (.0225, -.006), (.0225, .006), (.0185, .010)], (0, sg * .082, .013), fit, "metal", "body", 14, (0, 1, 0))
        ids = [i for i in ((8, 12, 18) if t >= 2 else (12,))]
        for i in ids:
            j = i if sg > 0 else n - 1 - i
            l = .010 + .002 * t
            s.lathe("all", [(r[j] * 1.0, -l), (r[j] * 1.35, -l * .7), (r[j] * 1.35, l * .7), (r[j] * 1.0, l)], P[j], fit, "metal" if t < 5 else "gold", "body", 12, T[j])
        e = P[0] if sg > 0 else P[-1]
        s.tube("all", [e + [0, -sg * .012, .010], e, e + [0, sg * .022, -.022], e + [0, sg * .026, -.046], e + [0, sg * .010, -.058]] if t >= 3 else [e, e + [0, sg * .02, -.016]], [.009, .0095, .0085, .006, .0015] if t >= 3 else [.008, .004], fit if t else lim, "metal" if t else "wood", "body", 8, sub=3)
    s.tube("all", [P[0] + [0, -.004, -.006], [0, 0, -.118], P[-1] + [0, .004, -.006]], .0016, "#e8dfc8", "cloth", "body", 5)
    s.tube("all", [(0, -.045, -.118), (0, .045, -.118)], .0026, "#8a2219", "cloth", "body", 6)
    return s


def w_quiver(t):
    """กระบอกลูกธนูสะพายหลัง (กระดูกอก)"""
    s = Prop(f"quiver{t}")
    fit = FIT[t]
    A, B_ = np.array([.075, -.24, -.185]), np.array([-.125, .20, -.215])
    d = (B_ - A) / np.linalg.norm(B_ - A)
    s.tube("all", [A, A + d * .02, (A + B_) / 2, B_], [.030, .040, .047, .052], ["#6b4526", "#5e3a20", "#54301b", "#4a2616", "#7a2219", "#84231a", "#8c241b", "#94261c"][t], "leather", "body", 14)
    for u in (0.02, .5, .985):
        p = A + (B_ - A) * u
        r = np.interp(u, [0, 1], [.040, .053])
        s.lathe("all", [(r, -.012), (r + .004, -.008), (r + .004, .008), (r, .012)], p, fit, "metal" if t < 5 else "gold", "body", 16, d)
    R = random.Random(t)
    for i in range(9):
        a = i * 2.4
        o = B_ + (np.cross(d, [0, 0, 1]) * math.cos(a) + np.array([0, 0, 1]) * math.sin(a)) * .032 * math.sqrt(R.random())
        e = o + d * R.uniform(.12, .17)
        s.tube("all", [o - d * .03, e], .0036, "#c9b489", "wood", "body", 5)
        for k in range(3):
            q = a + k * 2.094
            n = np.cross(d, [0, 0, 1]) * math.cos(q) + np.cross(d, np.cross(d, [0, 0, 1])) * math.sin(q)
            s.grid("all", [[e - d * .075, e - d * .07 + n * .014], [e - d * .012, e - d * .004 + n * .016]], "#e9e0cc" if k else "#b3261d", "feather", "body", .0008)
    s.tube("all", [B_ + [.0, -.02, .02], (-.105, .215, -.08), (-.085, .20, .10), (.0, .09, .150), (.105, -.06, .130), (.155, -.16, 0), A + [0, .02, 0]], .0085, "#4a2a18", "leather", "body", 6, .45, 4)
    return s


def w_musket(t):
    s = Prop(f"musket{t}")
    fit = FIT[t]
    stk = ["#6b4628", "#6b4025", "#663820", "#5e301b", "#602d19", "#5a2817", "#642a18", "#6e2c18"][t]
    zb = .014
    # ลำกล้องแปดเหลี่ยมช่วงโคน กลมช่วงปลาย
    s.tube("all", [(0, .02, zb), (0, .34, zb), (0, .36, zb), (0, 1.02, zb)], [.0175, .0155, .0145, .0125], "#8b9094", "steel", "body", 14)
    rings(s, [(.0125, 1.0), (.0165, 1.012), (.0185, 1.03), (.0165, 1.048), (.0085, 1.05), (.0080, 1.0)], fit if t >= 2 else "#777a7c", z=zb)
    s.box("all", (0, 1.0, zb + .019), (.004, .016, .008), fit, "metal")
    # รางปืน พานท้าย
    prof = [(.93, .0125, .013, -.012), (.88, .0165, .017, -.013), (.45, .0185, .020, -.015), (.16, .0205, .025, -.017), (.02, .0215, .029, -.020), (-.06, .0190, .026, -.026), (-.13, .0180, .024, -.040), (-.22, .0195, .036, -.062), (-.32, .0215, .050, -.088), (-.40, .0225, .060, -.110), (-.408, .020, .057, -.113)]
    G = []
    for y, w, h, z in prof:
        G.append([(w * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), y - (.16 * h * math.sin(a) if y < -.1 else 0), z + h * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 17)[:-1]])
    G = crom(np.array(G).reshape(len(G), -1), 3).reshape(-1, 16, 3)
    # เปิดร่องบนให้ลำกล้องฝัง
    G[:, :, 2] = np.where((G[:, :, 1] > .03) & (G[:, :, 2] > zb), zb, G[:, :, 2])
    closed(s, G, stk, "wood")
    e = G[-3]
    c = e.mean(0)
    closed(s, [[c + (p - c) * k + [0, dy, dz] for p in e] for k, dy, dz in ((1.02, .012, .004), (1.05, .0, 0), (1.05, -.016, -.004), (.9, -.020, -.005))], fit, "metal" if t < 5 else "gold")
    s.tube("all", [(0, .16, -.040), (0, 1.0, -.013)], .0042, "#5a3a22", "wood", "body", 6)
    for y in (.30, .56, .80)[: 2 + (t > 1)]:
        s.lathe("all", [(.0215, -.010), (.0240, -.007), (.0240, .007), (.0215, .010)], (0, y, .002), fit, "metal", "body", 16, sx=.92)
    # แผ่นชุดลั่นไก ดินหู นกสับ ด้านขวาของปืน
    x = -.0215
    s.box("all", (x - .003, .055, -.010), (.007, .150, .036), "#8b8d8e" if t < 5 else fit, "steel" if t < 5 else "gold", bev=.3)
    for y in (-.005, .055, .115):
        s.stud("all", (x - .0065, y, -.012), (-1, 0, 0), .0045, "body", fit)
    s.box("all", (x - .014, .100, .012), (.020, .034, .012), "#77797b", "steel", bev=.3)
    s.tube("all", [(x - .010, .012, -.006), (x - .013, .004, .022), (x - .013, .026, .048), (x - .012, .058, .052), (x - .011, .078, .038), (x - .011, .084, .024)], [.0075, .0065, .0055, .005, .006, .0045], "#6d7072" if t < 6 else fit, "steel" if t < 6 else "metal", "body", 8, sub=4)
    s.lathe("all", [(.0095, 0), (.0100, .004), (.005, .008), (.0004, .009)], (x - .012, .012, -.006), fit, "metal", "body", 12, (-1, 0, 0))
    s.tube("all", [(x - .013, .082, .030), (x - .030, .070, .046), (x - .034, .03, .040), (x - .026, -.02, .010)], .0028, "#cbb98d", "straw", "body", 5, sub=4)
    # โกร่งไก
    s.tube("all", [(0, .040, -.047), (0, .030, -.075), (0, .000, -.088), (0, -.036, -.080), (0, -.058, -.054)], .0036, fit, "metal", "body", 7, 1, 4)
    s.tube("all", [(0, .006, -.045), (0, .010, -.062), (0, .002, -.074)], .0028, "#77797b", "steel", "body", 6, sub=3)
    if t >= 3:                                              # ลายทองฝังพานท้าย
        for sd in (1, -1):
            for k, (y, z, h) in enumerate(((-.25, -.070, .07), (-.32, -.088, .085), (.22, -.018, .06))[: t - 2]):
                q = []
                for u in np.linspace(0, 1, 7):
                    ww = h * .30 * math.sin(math.pi * min(1, u * .9 + .1))
                    q.append([(sd * (.0205 if y > 0 else .0222) + sd * .0025 * (v == 0), y - h * .5 + h * u, z + v * ww * .5) for v in (-1, 0, 1)])
                s.grid("all", q, fit, "gold", "body", 0, us=2, out=(0, y, z))
    s.tube("all", [(0, .56, -.022), (.02, .40, -.10), (.024, .12, -.150), (.018, -.12, -.150), (0, -.26, -.115)], .0085, "#5a2f1a", "leather", "body", 6, .32, 5)
    if t >= 5:
        cord_tassel(s, (0, .56, -.022), .15, "#a3241c", fit)
    return s


def w_horn(t):
    """เขาใส่ดินปืนกับย่ามกระสุน ห้อยเอวซ้าย (กระดูกสะโพก)"""
    s = Prop(f"horn{t}")
    fit = FIT[t]
    P = [(.205, .02, .02), (.222, -.05, .035), (.228, -.12, .015), (.222, -.165, -.035), (.212, -.175, -.085)]
    s.tube("all", P, [.012, .019, .026, .031, .033], "#d8c296", "eye", "body", 12, 1, 4)
    s.lathe("all", [(.034, -.008), (.036, 0), (.034, .010), (.012, .018), (.0004, .02)], P[-1], fit, "metal", "body", 14, (-.1, -.1, -1))
    s.lathe("all", [(.012, -.012), (.015, 0), (.010, .014), (.006, .03), (.0004, .034)], P[0], fit, "metal", "body", 10, (-.1, 1, -.1))
    s.box("all", (.200, -.06, -.115), (.045, .10, .085), "#5a2f1a" if t < 6 else "#7a1f2a", "leather", bev=.35)
    s.box("all", (.224, -.038, -.115), (.008, .064, .090), "#4a2616" if t < 6 else "#8a2331", "leather", bev=.3)
    s.stud("all", (.229, -.065, -.115), (1, 0, 0), .008, "body", fit)
    return s


def w_shaman(t):
    s = Prop(f"shaman{t}")
    fit = FIT[t]
    wd = ["#6a4b2f", "#5e4028", "#543722", "#4a2e1d", "#3f2618", "#3a2016", "#331b14", "#2c1712"][t]
    R = random.Random(9)
    P = [(.012 * math.sin(i * 1.3), -.88 + i * .135, .012 * math.cos(i * 1.7)) for i in range(13)]
    P[6] = (0, -.07, 0)
    P[7] = (0, .065, 0)
    s.tube("all", P, [.012, .0145, .016, .0155, .017, .016, .0165, .0165, .017, .0165, .018, .020, .026], wd, "wood", "body", 10, 1, 4)
    for i in range(7):                                      # ตาไม้
        p = np.array(P[R.randrange(12)]) + [0, R.uniform(-.05, .05), 0]
        a = R.random() * 6.28
        s.lathe("all", [(.012, -.002), (.009, .007), (.0005, .010)], p + np.array([math.cos(a), 0, math.sin(a)]) * .011, srgb(wd) * 1.2, "wood", "body", 7, (math.cos(a), .2, math.sin(a)))
    # กรงเล็บรากไม้โอบลูกแก้ว
    m = 4 + (t >= 3) + (t >= 6)
    for i in range(m):
        a = i * 2 * math.pi / m
        c = lambda r, y, da=0: (r * math.cos(a + da), y, r * math.sin(a + da))
        s.tube("all", [c(.012, .70), c(.034, .755), c(.064, .815), c(.068, .885, .25), c(.045, .940, .5), c(.022, .965, .7)], [.016, .0145, .012, .0095, .0065, .0012], fit if t >= 5 else wd, "metal" if t >= 5 else "wood", "body", 8, sub=4)
    rings(s, [(.022, .655), (.031, .665), (.032, .685), (.026, .705), (.030, .715), (.022, .728)], fit)
    s.lathe("all", [(.0004, -.046), (.026, -.038), (.044, -.012), (.044, .012), (.026, .038), (.0004, .046)], (0, .868, 0), "#1f8f6c" if t < 4 else "#d8701c", "eye", "body", 18)
    # สายสิญจน์ กระพรวน ผ้ายันต์
    for y in (.52, .545, .57, .30):
        rings(s, [(.017, y - .006), (.0215, y - .003), (.0215, y + .003), (.017, y + .006)], "#e9e2cf", kind="cloth")
    for k in range(2 + t // 2):
        a = k * 2.4
        d = np.array([math.cos(a), 0, math.sin(a)])
        e = np.cross(d, [0, 1, 0])
        L = .19 + .02 * (k % 3)
        s.grid("all", [[d * (.022 + .035 * math.sin(u * 2.2)) + [0, .53 - L * u, 0] + e * v * .021 + d * .010 * math.sin(u * 6 + v) for v in (-1, 0, 1)] for u in np.linspace(0, 1, 8)], ("#c9a24a", "#a3241c", "#e6dcc2")[k % 3], "cloth", "body", .0015, out=(0, .4, 0))
    for k in range(3):
        a = 1 + k * 2.09
        s.bell("all", np.array([.030 * math.cos(a), .655, .030 * math.sin(a)]), .032, "body")
    if t >= 2:
        hair_tassel(s, .640, .015, .10 + .008 * t, "#e6dcc8" if t < 6 else "#a4211a", t, 14)
    rings(s, [(.013, -.84), (.018, -.845), (.018, -.88), (.012, -.90), (.0004, -.95)], fit)
    wrap_grip(s, -.13, .13, .0185, "#7a2219", .014, "cloth")
    return s


def w_club(t):
    s = Prop("club7")
    red, gd = "#7a1f18", "#e8b34a"
    wrap_grip(s, -.24, .22, .021, "#4a2616", .018, "leather")
    lotus(s, -.25, .022, gd, -1, gem="#1f8f6c")
    rings(s, [(.022, .21), (.045, .225), (.052, .245), (.034, .265), (.030, .29)], gd, seg=18)
    # ตัวกระบองแปดเหลี่ยมย่อมุม
    s.lathe("all", [(.030, .28), (.042, .36), (.056, .50), (.070, .68), (.080, .86), (.084, .96), (.070, 1.02)], (0, 0, 0), red, "wood", "body", 10)
    for y, r in ((.36, .043), (.52, .058), (.70, .072), (.88, .081)):
        rings(s, [(r, y - .022), (r + .009, y - .018), (r + .013, y - .006), (r + .013, y + .006), (r + .009, y + .018), (r, y + .022)], gd, seg=20, kind="gold")
        for k in range(8):
            a = k * .785
            s.lathe("all", [(.012, 0), (.013, .004), (.008, .016), (.0005, .030)], (math.cos(a) * (r + .010), y, math.sin(a) * (r + .010)), gd, "metal", "body", 7, (math.cos(a), 0, math.sin(a)))
    lotus(s, 1.01, .055, gd, 1, gem="#b0201c")
    return s


def write_static(path, items):
    """items = [(ชื่อ, ข้อมูลผิว, ตัวคูณพิกัด)]"""
    import json, struct
    blob, hdr = b"", []
    for name, q, k, *ex in items:
        m = Beast.packed(None, q, k)
        h = {"n": name, "v": len(m["p"]), "t": len(m["i"]) // 3, "o": {}, "i4": m["i"].dtype.itemsize == 4, "s": 1 / k, **(ex[0] if ex else {})}
        for a in ("p", "n", "u", "c", "k", "i"):
            blob += b"\0" * (-len(blob) % 4)
            h["o"][a] = len(blob)
            blob += m[a].tobytes()
        hdr.append(h)
    j = json.dumps({"scale": 1, "meshes": hdr}, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(b"AYUW" + struct.pack("<I", len(j)) + j + blob)
    return {h["n"]: h["t"] for h in hdr}


def build_weapons(path):
    jobs = [(f, t) for t in range(8) for f in (w_sword, w_sheath, w_spear, w_bow, w_quiver, w_musket, w_horn, w_shaman)] + [(w_ngaw, 5), (w_ngaw, 7), (w_club, 7)]
    objs = [f(t) for f, t in jobs]
    items = [(s.name, s.done(), 20000) for s in objs]
    y = yaksha_head()
    objs.append(y)
    items.append((y.name, y.body[0], 20000))
    return objs, write_static(path, items)
