# char_wear_eu.py : ชุดฮอลันดาและจีน คริสต์ศตวรรษที่ 17 ตัดบนร่างฐานเดียวกับชุดไทย (อ้างอิงภาพ 7 ใบ)
import math

LOWER |= {'edoubt', 'ebufft', 'ebreech', 'ebelt', 'esash', 'eapr', 'eskirt', 'efapr', 'ekeys', 'ebodt', 'evestt', 'qrobet', 'qhem', 'qpant', 'qtunt', 'qrope', 'qfhem', 'qfjact', 'qfskirt', 'qfbu', 'qfbt', 'qfsash', 'qsash', 'qjade'}
AXZ = (0, 0, 1)
GR_ = [.092, .088, .074, .050, .032, .034, .004, -.030, -.042]
TH_ = [0, .55, .85, 1.15, 1.4, 1.62, 1.9, 2.3, 3.15]


def _soft_skirt(p, w, ix):
    """กระโปรงบาน: ตามสะโพกมากกว่าขา เดินแล้วไม่สะบัดเกินจริง"""
    o = np.asarray(skirt_bind(p, w, ix), float) * .55
    o[ix["hips"]] += .45
    return o


def _armb(q):
    """ผ้าที่แขนตามแขนอย่างเดียว ไม่เกาะสะโพกหรือต้นขาที่อยู่ใกล้"""
    def f(p, w, ix):
        o = np.zeros(len(w))
        for b in ("arm" + q, "fore" + q, "hand" + q):
            o[ix[b]] = w[ix[b]]
        u = float(np.clip((p.z - 1.16) / .12, 0, 1))
        o[ix["chest"]] = w[ix["chest"]] * u
        o[ix["fore" + q]] += max(0, 1 - o.sum()) * (1 - u)
        o[ix["arm" + q]] += max(0, 1 - o.sum()) * u
        return o
    return f


def _march(T, a, L, n, off, z0, r0=.060, y0=.012, drop=.45):
    """เดินตามผิวจากต้นคอออกไปตามทิศ a ใช้ทำปกเสื้อพับ"""
    d = Vector((math.sin(a), -math.cos(a), 0))
    p = Vector((d.x * r0, y0 + d.y * r0, z0))
    h = T.bt.find_nearest(p)
    p, nn = h[0], h[1]
    out = [(p.copy(), nn.copy())]
    for i in range(n):
        t = d + Vector((0, 0, -drop - .5 * i / n))
        t = (t - nn * t.dot(nn)).normalized()
        q = p + t * (L / n)
        h = T.bt.find_nearest(q + nn * .01)
        nn = (nn * .5 + h[1] * .5).normalized()
        p = h[0]
        out.append((p.copy(), nn.copy()))
    return [p + n_ * off(i / n) for i, (p, n_) in enumerate(out)]


def _fallcol(T, name, Lf, off, gap=.05, z0=None, nu=72, th=.004, sc=0, thick_edge=None):
    """ปกผ้าพับแผ่บนบ่า แหวกหน้า"""
    z0 = z0 if z0 is not None else T.J["head"][2] - .012
    R = []
    for j in range(nu + 1):
        a = gap + (2 * math.pi - 2 * gap) * j / nu
        b = a if a < math.pi else a - 2 * math.pi
        L = Lf(abs(b)) + (sc * abs(math.sin(j * math.pi / 4)) if sc else 0)
        R.append(_march(T, a, L, 9, off, z0))
    for _ in range(3):                                      # เกลี่ยตามแนวรอบคอ
        R = [R[0]] + [[(R[j - 1][i] + R[j][i] * 2 + R[j + 1][i]) / 4 for i in range(10)] for j in range(1, nu)] + [R[-1]]
    G = [[R[j][i] for j in range(nu + 1)] for i in range(10)]
    stand = [v + Vector((0, 0, .012)) - Vector((v.x, v.y - .012, 0)) * .06 for v in G[0]]
    T.grid(name, ([stand] + G)[::-1], "body", th)
    return G


def _shoe(T, name, q, toe=0.0, up=0.0, top=.088, mat="leather", sole=True, w_=.007):
    P, W, ix = T.P, T.W, T.ix
    f = P[(W[:, ix["foot" + q]] > .4) & (P[:, 2] < top)]
    y0, y1 = f[:, 1].max() + .008, f[:, 1].min() - .012 - toe
    n = 20
    ys = [y0 + (y1 - y0) * (i / (n - 1)) for i in range(n)]
    S = []
    for y in ys:
        s = f[np.abs(f[:, 1] - np.clip(y, f[:, 1].min() + .012, f[:, 1].max() - .010)) < .012]
        S.append([s[:, 0].min() - w_, s[:, 0].max() + w_, s[:, 2].max() + w_ * .8])
    S = np.array(S)
    for _ in range(3):
        S[1:-1] = (S[:-2] + 2 * S[1:-1] + S[2:]) / 4
    G, B, B2 = [], [], []
    for i, y in enumerate(ys):
        u = i / (n - 1)
        k = math.sqrt(max(0, 1 - (max(0, .16 - u) / .16) ** 2.4)) * math.sqrt(max(0, 1 - (max(0, u - .74) / .262) ** 2.3))
        k = max(k, .05)
        c, hw = (S[i][0] + S[i][1]) / 2, (S[i][1] - S[i][0]) / 2 * k
        kz = max(0, 1 - (max(0, u - .80) / .22) ** 2.6)
        h = max(.022, S[i][2] * (.42 + .58 * kz if u > .8 else 1))
        lift = up * max(0, (u - .72) / .28) ** 2
        G.append([Vector((c + hw * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)), y, lift + .010 + (h - .010) * (.5 - .5 * math.copysign(abs(math.cos(a)) ** .75, math.cos(a))))) for a in [2 * math.pi * j / 20 for j in range(21)]])
        B.append([Vector((c + (hw + .003) * math.sin(a), y + (-.003 if u > .5 else .003), lift + (.014 if math.cos(a) < 0 else -.004) + (0))) for a in [2 * math.pi * (j + .5) / 20 for j in range(21)]])
    bd = "foot" + q
    for g, nm in ((G, name), (B, name.replace("-f-", "-u-").replace("-a-", "-u-"))):
        if nm != name and not sole:
            continue
        c = Vector((sum(v.x for v in g[8]) / 21, g[8][0].y, .03))
        V = [v for r in g for v in r]
        F = [(i * 21 + j, i * 21 + j + 1, i * 21 + j + 22, i * 21 + j + 21) for i in range(n - 1) for j in range(20)]
        T.add(nm, V, T.outward(F, V, c), [(v.x + v.z, v.y) for v in V], bd)
    return S, ys


def _belt(T, name, z, hw, off, rows=4, bind="hips", tilt=0, sag=0, th=.005):
    cy = lambda z_: (0, .0 if T.sex == "male" else .006, z_)
    G, _ = T.tube(T.bt, [cy(z - hw + 2 * hw * i / (rows - 1)) for i in range(rows)], [AXZ] * rows, lambda i, a: off + (.003 if 0 < i < rows - 1 else 0), 48, .4, sm_=6)
    for r in G:
        for v in r:
            v.z += tilt * v.x + sag * max(0, -v.y)
    T.grid(name, G, bind, th)
    return G


def _buckle(T, name, c, n, w, h, bind, rot=0):
    n = Vector(n).normalized()
    r = Vector((0, 0, 1)).cross(n).normalized()
    u = n.cross(r)
    r, u = r * math.cos(rot) + u * math.sin(rot), u * math.cos(rot) - r * math.sin(rot)
    P = [Vector(c) + r * x * w + u * y * h for x, y in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))]
    T.cord(name, P, .0036, bind, 5)
    T.cord(name, [Vector(c) - r * w * .2 + n * .002, Vector(c) + r * w + n * .003], .0022, bind, 4)


def _strap(T, name, s, zlo, hw, off, xh=.150, xs=.092, th=.005):
    """สายสะพายเฉียงรอบตัว จากบ่าข้าง s ลงสะโพกอีกข้าง"""
    h = T.bt.ray_cast(Vector((s * xs, .01, 1.75)), Vector((0, 0, -1)))
    zt = h[0].z if h[0] else 1.42
    P = []
    for side in (-1, 1):
        L = []
        for i in range(13):
            u = i / 12
            x, z = s * (-xh * .97 + (xh * .97 + xs) * u), zlo + (zt - .040 - zlo) * u
            q = T.bt.ray_cast(Vector((x, side * .5, z)), Vector((0, -side, 0)))
            L.append(q[0] if q[0] else Vector((x, side * .03, z)))
        P.append(L)
    pts = P[0] + [Vector((s * xs, .01, zt))] + P[1][::-1]
    side = T.bt.ray_cast(Vector((-s * .5, .0, zlo - .01)), Vector((s, 0, 0)))
    pts.append(side[0] if side[0] else Vector((-s * xh, 0, zlo)))
    n = len(pts)
    N = [T.bt.find_nearest(p)[1] for p in pts]
    for _ in range(2):
        N = [(N[i - 1] + N[i] * 2 + N[(i + 1) % n]).normalized() for i in range(n)]
    Q = [p + m * off for p, m in zip(pts, N)]
    for _ in range(3):
        Q = [(Q[i - 1] + Q[i] * 2 + Q[(i + 1) % n]) / 4 for i in range(n)]
    G = []
    for i in range(n + 1):
        k = i % n
        t = (Q[(k + 1) % n] - Q[k - 1]).normalized()
        b = t.cross(N[k]).normalized()
        G.append([Q[k] + b * hw * u + N[k] * .002 * (1 - u * u) for u in (-1, -.4, .4, 1)])
    c = Vector((0, 0, 1.2))
    V = [v for r in G for v in r]
    F = [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n) for j in range(3)]
    T.add(name, V, T.outward(F, V, c), [(j * hw * .7, i * .05) for i in range(n + 1) for j in range(4)], "body", th)
    return Q, N


def _locks(T, name, cy, nz, a0, a1, n, L, rad, seed, zt=.03, hx=.088, hyy=.098, wob=.010):
    """ช่อผมหยักปล่อยยาว"""
    R = random.Random(seed)
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n
        for s in (1, -1):
            l = L * R.uniform(.82, 1.1)
            ph = R.uniform(0, 6)
            pts, rr = [], []
            for k in range(8):
                t = k / 7
                r = 1.0 + .16 * math.sin(t * 2.6) + wob * 6 * math.sin(t * 9 + ph) * t
                pts.append((s * hx * r * math.sin(a), cy - hyy * r * math.cos(a) + .006 * math.cos(t * 10 + ph), nz + zt - l * t))
                rr.append(rad * (.55 + .75 * math.sin(math.pi * min(1, t * .85 + .15))) if k < 7 else rad * .2)
            T.cord(name, pts, rr, "head", 6)


def _tash(T, name, nz, droop, wide, r, goat, gl, seed=2):
    """หนวดกับเคราแพะ เกาะผิวหน้า"""
    def on(x, z, o):
        h = T.bh.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
        return Vector((x, (h[0].y if h[0] else -.14) - o, z))
    R = random.Random(seed)
    for s in (1, -1):
        for k in range(4):
            j = (k - 1.5) * .0026
            P = [on(s * .003, nz - .0205 + j, .0015), on(s * wide * .35, nz - .024 + j, .0025), on(s * wide * .72, nz - .028 + j * .8 - droop * .4, .003), on(s * wide, nz - .026 + j * .3 - droop, .003) + Vector((s * .003, 0, .008 if droop <= 0 else -.006))]
            T.cord(name, P, [r * .8, r, r * .75, r * .15], "head", 6)
    for k in range(goat):
        u = (k / max(1, goat - 1)) * 2 - 1
        p0 = on(u * .013, nz - .046 - .010 * abs(u), .000)
        p1 = on(u * .015, nz - .064, .004)
        T.cord(name, [p0, p1, Vector((u * .010, p1.y - .002, nz - .072 - gl * .45)), Vector((u * .003, p1.y + .004, nz - .072 - gl * R.uniform(.85, 1)))], [r * .6, r * 1.05, r * .9, r * .12], "head", 6)


def _feather(T, name, base, L, lean, back, w=.016, bind="head"):
    n = 12
    C = [Vector(base) + Vector((lean * (i / n) ** 1.2, back * (i / n) ** 1.6, L * (i / n) - L * .18 * (i / n) ** 3)) for i in range(n + 1)]
    T.cord(name, C, [.0022 * (1 - .7 * i / n) for i in range(n + 1)], bind, 5)
    for s in (1, -1):
        G = []
        for i, c in enumerate(C):
            u = i / n
            k = w * math.sin(math.pi * min(1, .10 + u * .88)) ** .6 * (1 if i % 2 else .82)
            G.append([c, c + Vector((s * k * .38, s * k * .32, -.002)), c + Vector((s * k * .75, s * k * .65, -.010 * u))])
        T.grid(name, G, bind, 0)


def _masks(D, T):
    J, W, P, ix = T.J, T.W, T.P, T.ix
    X, Y, Z = P.T
    armt = {}
    for q in "LR":
        A, B = np.array(J["arm" + q]), np.array(J["fore" + q])
        armt[q] = ((P - A) @ ((B - A) / np.linalg.norm(B - A))) / np.linalg.norm(B - A)
    at = np.where(X > 0, armt["L"], armt["R"])
    foreH = W[:, [ix[b + q] for b in ("fore", "hand") for q in "LR"]].sum(1)
    return X, Y, Z, W[:, ix["head"]], at, foreH, np.hypot(X, (Y - .012) * .9)


def _trim(T, G, name, o, bind, th=.003):
    """แถบขอบทับแถวสุดท้ายของกริด"""
    c = [sum(r, Vector()) / len(r) for r in G]
    T.grid(name, [[v + Vector((v.x - c[i].x, v.y - c[i].y, v.z - c[i].z if o < 0 else 0)).normalized() * abs(o) for v in r] for i, r in enumerate(G)][::-1], bind, th)


def _braid(T, name, C, r, bind):
    n = len(C)
    for i, c in enumerate(C):
        k = r * (1 - .45 * i / n)
        t = (Vector(C[min(i + 1, n - 1)]) - Vector(C[max(i - 1, 0)])).normalized()
        b = t.cross(Vector((0, 1, 0)))
        b = b.normalized() if b.length > .1 else Vector((1, 0, 0))
        T.ell(name, Vector(c) + b * k * (.42 if i % 2 else -.42), (k, k * .85, k * 1.25), bind, 0, 8)


def tailor_male_eu(D):
    T = Tailor(D, "male")
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz, hz = D["nose"][2], J["head"][2]
    X, Y, Z, hd, at, foreH, nk = _masks(D, T)
    waist = J["hips"][2] + .085
    bc = lambda z: (0, float(np.interp(z, [.6, .95, 1.2, 1.4], [.0, .0, .005, .012])), z)
    neck = (Z > hz - .040) & (nk < .078)
    q = P[(hd > .9) & (Z > nz + .055)]
    cy, zt = (q[:, 1].max() + q[:, 1].min()) / 2, Z.max()
    fold = lambda p: (.0030 * math.sin(math.atan2(p[0], -p[1]) * 8 + p[2] * 27) + .0024 * math.sin(p[2] * 52 + p[0] * 24)) * float(np.interp(p[2], [1.0, 1.1, 1.3, 1.42], [1, 1, .6, .2]))
    tm = (Z > waist - .05) & (hd < .30) & ~neck & (foreH < .02) & ((T.arm < .35) | (at < .30))
    front = lambda x, z, o: (lambda h: Vector((x, (h[0].y if h[0] else -.10) - o, z)))(T.bt.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))))
    legc = lambda q_, z: Vector(J["shin" + q_]).lerp(Vector(J["foot" + q_]), float((J["shin" + q_][2] - z) / (J["shin" + q_][2] - J["foot" + q_][2])))
    # ---- เสื้อดับเบิลเล็ตผ้าขนสัตว์ กับเสื้อหนังทหาร ----
    for tag, mat, k in (("edoub", "cloth", 1.0), ("ebuff", "leather", 1.15)):
        T.region(f"{tag}-a-{mat}", tm, lambda p: k * float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.026, .024, .018, .012])), 10, (lambda p: fold(p) * (.8 if k == 1 else .5)), .006)
        zs = [waist + .004, waist - .03, .95, .90, .84, .78, .73]
        G, _ = T.tube(T.bt, [bc(max(z, .80)) for z in zs], [AXZ] * 7, lambda i, a: k * (.026, .032, .046, .060, .072, .082, .090)[i] + .0045 * math.sin(a * 6 + .5) * i / 6, 60, .4, .045, 2 * math.pi - .045, 46, 6)
        for i, z in enumerate(zs):
            for v in G[i]:
                v.z = z
        T.grid(f"{tag}t-a-{mat}", G[::-1], skirt_bind, .007)
        for q_, s in (("L", 1), ("R", -1)):
            _sleeve(T, f"{tag}s-a-{mat}", q_, s, 1.80, .019, .024, .006, 24, bind=_armb(q_))
            A, B = Vector(J["arm" + q_]), Vector(J["fore" + q_])   # ปีกบ่า
            d = (B - A).normalized()
            ac = s * math.pi / 2
            G, _ = T.tube(T.ba[q_], [A + d * x for x in (-.022, -.010, .008, .028, .032)], [d] * 5, lambda i, a: k * (.012, .021, .025, .027, .020)[i], 36, .2, ac - 1.75, ac + 1.75, 22, 5, fix=lambda i_, R: [min(x, .058) for x in R])
            T.grid(f"{tag}s-a-{mat}", G[::-1], [("arm" + q_, .72), ("chest", .28)], .006)
            for th_ in np.linspace(ac - 1.5, ac + 1.5, 9):       # ตะเข็บปีก
                i_ = int((th_ - ac + 1.75) / 3.5 * 22)
                T.cord(f"{tag}s-a-{mat}", [G[r][i_] + (G[r][i_] - A).normalized() * .002 for r in (1, 2, 3)], .0022, [("arm" + q_, .72), ("chest", .28)], 4)
        for i in range(9 if k == 1 else 6):                     # กระดุม
            z = waist + .035 + i * (.040 if k == 1 else .056)
            p = front(0, z, k * .027)
            if z < hz - .09:
                T.ell(f"{tag}b-t-metal", p, (.0085, .007, .0085), "body", 0, 8)
        T.cord(f"{tag}-a-{mat}", [front(.013, z, k * .026) for z in np.linspace(waist, hz - .10, 12)], .0025, "body", 4)
    for q_, s in (("L", 1), ("R", -1)):                        # ปลายแขนขาวพับ กับปลายแขนหนังพับ
        B, C = Vector(J["fore" + q_]), Vector(J["hand" + q_])
        d = (C - B).normalized()
        for nm, ts, o in (("ecuff-w-cloth", (.60, .61, .74, .90, .96), (.040, .060, .060, .052, .036)), ("ebuffc-a-leather", (.62, .63, .76, .88, .89), (.040, .060, .062, .056, .044))):
            G, _ = T.tube(T.ba[q_], [B.lerp(C, x) for x in ts], [d] * 5, lambda i, a: o[i] + .0018 * math.sin(a * 6), 28, .2, sm_=5)
            T.grid(nm, G[::-1], _armb(q_), .003)
    # ---- ปกขาวแผ่ ----
    _fallcol(T, "ecol-w-cloth", lambda b: float(np.interp(b, [0, .25, .55, .9, 1.4, 2.4, 3.2], [.135, .160, .172, .130, .098, .092, .095])), lambda u: .020 + .016 * min(1, u * 4), gap=.045)
    _fallcol(T, "ecols-w-cloth", lambda b: float(np.interp(b, [0, .35, .8, 1.4, 3.2], [.085, .105, .080, .060, .060])), lambda u: .018 + .016 * min(1, u * 4), gap=.10)
    for s in (1, -1):                                        # เชือกผูกคอ
        p = front(0, hz - .060, .040)
        T.cord("ecol-w-cloth", [p, p + Vector((s * .012, -.006, .003)), p + Vector((s * .016, -.004, -.012)), p + Vector((s * .010, -.003, -.055))], .0024, "chest", 5)
        T.ell("ecol-w-cloth", p + Vector((s * .010, -.003, -.062)), (.0055, .0055, .010), "chest", 0, 8)
    # ---- เข็มขัด สายสะพาย ----
    G = _belt(T, "ebelt-f-leather", waist + .002, .021, .050)
    _buckle(T, "ebelt-t-metal", (0, G[1][0].y - .006, waist + .002), (0, -1, 0), .026, .025, "hips")
    Q, N = _strap(T, "ebal-f-leather", -1, waist + .06, .020, .040)
    i = 9
    _buckle(T, "ebal-t-metal", Q[i] + N[i] * .006, N[i], .022, .022, "chest", .9)
    Q, N = _strap(T, "ebal2-f-leather", 1, waist + .04, .019, .048)
    # กระบอกดินปืนไม้หกลูกห้อยสาย
    for k, i in enumerate((2, 4, 6, 8, 10)):
        p, n = Q[i] + N[i] * .012, N[i]
        L = .030 + .010 * (k % 2)
        T.cord("ebal2-f-leather", [p, p + n * .014 + Vector((0, 0, -L))], .0022, "chest" if i > 5 else "spine", 4)
        T.lathe("ebando-a-wood", [(.001, .002), (.009, 0), (.010, -.012), (.0135, -.014), (.0145, -.030), (.0145, -.062), (.012, -.072), (.001, -.074)][::-1], p + n * .016 + Vector((0, 0, -L)), seg=10, bind="chest" if i > 5 else "spine")
    G = _belt(T, "esash-u-cloth", waist - .006, .036, .044, 7, th=.006)      # ผ้าคาดเอวแดง
    p = Vector((.125, G[3][8].y - .004, waist - .01))
    T.ell("esash-u-cloth", p, (.030, .026, .030), "hips")
    for o, L in ((0, .24), (.030, .19)):
        H = [[p + Vector((.010 + o + .012 * t + (j / 6 - .5) * (.040 + .030 * t), -.012 - .062 * min(1, t * 1.5) - .006 * math.cos(j * 2.1), -L * t)) for j in range(7)] for t in [i / 7 for i in range(8)]]
        T.grid("esash-u-cloth", H[::-1], "hips", .003)
        for j in range(7):
            T.cord("esash-t-cloth", [H[-1][j], H[-1][j] + Vector((.002 * (j % 3 - 1), 0, -.030))], [.0035, .0018], "hips", 4)
    # ---- กางเกงพองรัดใต้เข่า ถุงน่อง ----
    cut = .455
    zz, ov = [cut, .475, .53, .64, .80, .92, waist], [.012, .026, .046, .050, .040, .024, .008]
    T.region("ebreech-p-cloth", (Z < waist + .012) & (Z > cut) & (T.arm < .02), lambda p: float(np.interp(p[2], zz, ov)), 10, lambda p: .0056 * math.sin(math.atan2(p[0] - math.copysign(.1, p[0]), -p[1]) * 10 + p[2] * 7) + .003 * math.sin(p[2] * 60), .007, cyl=lambda p: (math.atan2(p[0] - math.copysign(.09, p[0]), -p[1]) * .11, p[2]))
    for s, q_ in ((1, "L"), (-1, "R")):
        G, _ = T.tube(T.bl[q_], [legc(q_, z) for z in (.418, .424, .440, .458, .466)], [AXZ] * 5, lambda i, a: (.008, .016, .018, .017, .010)[i], 30, .2, sm_=5)
        T.grid("ebreech-p-cloth", G, "body")
        c = legc(q_, .440) + Vector((s * .078, -.004, 0))
        for e, dz in ((1, .030), (-1, -.030)):                 # โบผูกข้างเข่า
            T.ell("etie-p-cloth", c + Vector((.002 * e, e * .016, .006)), (.007, .017, .010), "shin" + q_, e * .4, 8)
            T.grid("etie-p-cloth", [[c + Vector((s * .006 * t, e * .014 * t + (j / 3 - .5) * .013, -.060 * t)) for j in range(4)] for t in (0, .4, .7, 1)][::-1], "shin" + q_, .002)
        m = (Z < .470) & (Z > .060) & ((W[:, ix["shin" + q_]] + W[:, ix["foot" + q_]]) > .6)
        T.region("estock-s-cloth", m, lambda p: .006, 4, lambda p: .0010 * math.sin(math.atan2(p[0] - s * .108, -p[1]) * 26), .003, keep=.004)
        S, ys = _shoe(T, "eshoe-f-leather", q_)
        i = 11
        c = Vector(((S[i][0] + S[i][1]) / 2, ys[i] - .002, S[i][2] + .006))
        T.grid("eshoe-f-leather", [[Vector((c.x + x * .034, c.y + y, c.z - .010 * abs(x) ** 2 + (.012 if y > 0 else 0))) for x in (-1, -.5, 0, .5, 1)] for y in (-.024, 0, .030)], "foot" + q_, .005)
        _buckle(T, "eshoe-t-metal", c + Vector((0, 0, .007)), (0, -.35, 1), .018, .015, "foot" + q_)
    # ---- หมวกสักหลาดปีกกว้าง ----
    zb = nz + .066
    sx, sy = .098, .112
    def brim(r, a):
        u = max(0, (r - 1) / .95)
        return zb + .052 * u ** 1.7 * abs(math.sin(a)) ** 2.2 * (1.25 if math.sin(a) > 0 else .8) - .012 * u * abs(math.cos(a)) + .004 * math.sin(a * 3 + 1) * u
    A_ = [2 * math.pi * j / 44 for j in range(45)]
    ring_ = lambda r, z: [Vector((math.sin(a) * r * sx, cy - math.cos(a) * r * sy, z(a) if callable(z) else z)) for a in A_]
    top_ = [ring_(1.95, lambda a: brim(1.95, a)), ring_(1.97, lambda a: brim(1.95, a) + .005), ring_(1.9, lambda a: brim(1.9, a) + .008)] + [ring_(r, lambda a, r=r: brim(r, a) + .008) for r in (1.6, 1.3, 1.08)] + [ring_(r, z) for r, z in ((1.0, zb + .012), (.97, zb + .05), (.90, zb + .095), (.84, zb + .125), (.74, zb + .138), (.45, zb + .132), (.02, zb + .128))]
    T.grid("ehat-a-cloth", top_, "head")
    T.grid("ehat-a-cloth", [ring_(r, lambda a, r=r: brim(r, a)) for r in (.90, 1.1, 1.4, 1.7, 1.95)], "head")
    T.grid("ehatb-f-leather", [ring_(1.035, zb + .012), ring_(1.045, zb + .018), ring_(1.03, zb + .034), ring_(1.005, zb + .040)], "head")
    _buckle(T, "ehatb-t-metal", (0, cy - sy * 1.05 - .002, zb + .026), (0, -1, .1), .020, .015, "head")
    _feather(T, "ehatf-w-cloth", (.100, cy - .020, zb + .020), .13, .045, .045)
    # ---- หมวกเหล็กทหาร ----
    m0 = nz + .062
    mr = lambda r, a: m0 + .030 * abs(math.cos(a)) ** 3 * (r - 1) / .5 - .020 * abs(math.sin(a)) ** 2 * (r - 1) / .5
    def ringm(r, z, e=0):
        return [Vector((math.sin(a) * r * .104, cy - math.cos(a) * (r * .120 + e * abs(math.cos(a)) ** 3), z(a) if callable(z) else z)) for a in A_]
    T.grid("emor-a-metal", [ringm(1.48, lambda a: mr(1.48, a) - .004, .045), ringm(1.50, lambda a: mr(1.5, a) + .004, .047), ringm(1.42, lambda a: mr(1.42, a) + .005, .035), ringm(1.18, lambda a: mr(1.18, a) + .005, .008), ringm(1.03, m0 + .008), ringm(1.02, m0 + .04), ringm(.97, m0 + .075), ringm(.84, m0 + .105), ringm(.60, m0 + .126), ringm(.30, m0 + .137), ringm(.02, m0 + .140)], "head")
    T.grid("emor-a-metal", [ringm(1.0, m0), ringm(1.2, lambda a: mr(1.2, a) - .002, .01), ringm(1.48, lambda a: mr(1.48, a) - .004, .045)], "head")
    for s in (1, -1):                                        # สันหมวก
        G = []
        for i in range(17):
            t = i / 16
            y = cy - .118 + .236 * t
            zc = m0 + .02 + .120 * math.sqrt(max(0, 1 - (2 * t - 1) ** 2))
            hh = .052 * math.sin(math.pi * t) ** .7 + .003
            G.append([Vector((s * w, y, zc + hh * u - .012)) for w, u in ((.013, 0), (.006, .45), (.004, .9), (0, 1.0))])
        T.grid("emor-a-metal", G if s < 0 else G[::-1], "head")
        T.grid("emor-a-metal", [[Vector((s * (.102 - .004 * v), cy - .004 + (u - .5) * .062 * (1 - .35 * v), m0 - .002 - .088 * v)) for u in (0, .33, .66, 1)] for v in (0, .35, .7, 1)][::s], "head", .004)
    for a in A_[::4][:-1]:
        T.ell("emor-t-metal", Vector((math.sin(a) * .1085, cy - math.cos(a) * .1255, m0 + .018)), (.0048, .0048, .0048), "head", 0, 6)
    _feather(T, "ehatf2-w-cloth", (.098, cy + .040, m0 + .030), .115, .030, .030)
    # ---- หมวกไหมพรม ----
    G, _ = T.tube(T.bh, [(0, cy, nz + .052 + i * .010) for i in range(5)], [AXZ] * 5, lambda i, a: (.012, .020, .022, .020, .013)[i] + .0016 * math.sin(a * 44), 88, .25, sm_=6)
    T.grid("ecap-a-cloth", G, "head", .004)
    T.grid("ecap-a-cloth", [[Vector((math.sin(a) * r * (1 + .012 * math.sin(a * 44)), cy - math.cos(a) * r * 1.13 * (1 + .012 * math.sin(a * 44)), z)) for a in [2 * math.pi * j / 88 for j in range(89)]] for r, z in ((.104, nz + .085), (.106, nz + .115), (.099, nz + .143), (.083, nz + .165), (.055, nz + .181), (.022, nz + .187), (.001, nz + .186))], "head")
    # ---- ผม หนวด ----
    th = np.arctan2(np.abs(X), -(Y - cy))
    line = lambda v, p=0: (hd > .9) & (Z > np.interp(th, TH_, np.array(v)) + nz)
    T.region("ehair-h-hair", line(GR_), lambda p: .010, 5, lambda p: .0026 * math.sin(math.atan2(p[0], p[2] - zt + .05) * 34), .005, keep=.005)
    _locks(T, "ehair-h-hair", cy, nz, 1.35, 3.05, 9, .125, .0135, 3)
    T.region("ehairs-h-hair", line(GR_), lambda p: .009, 4, lambda p: .003 * mnoise.noise(Vector(p) * 95), .005, keep=.004)
    _locks(T, "ehairs-h-hair", cy, nz, 1.45, 3.05, 9, .075, .010, 7, wob=.016)
    _tash(T, "emus-h-hair", nz, -.004, .044, .0040, 7, .030)
    _tash(T, "emus2-h-hair", nz, .002, .036, .0032, 0, 0)
    # ---- เสื้อเชิ้ตแขนพับ เสื้อกั๊ก ผ้ากันเปื้อนหนัง ----
    vc = (Y < -.03) & (np.abs(X) < np.interp(Z, [1.24, 1.36, hz], [.0, .026, .060])) & (Z > 1.24)
    T.region("eshirt-w-cloth", tm & ~vc, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.022, .022, .016, .010])), 9, fold, .005)
    _fallcol(T, "eshirt-w-cloth", lambda b: float(np.interp(b, [0, .4, .9, 3.2], [.055, .080, .058, .052])), lambda u: .016 + .014 * min(1, u * 3), gap=.42, th=.004)
    for q_, s in (("L", 1), ("R", -1)):
        _sleeve(T, "eshirt-w-cloth", q_, s, .98, .013, .038, .012, 26, bind=_armb(q_))
        A, B, C = Vector(J["arm" + q_]), Vector(J["fore" + q_]), Vector(J["hand" + q_])
        for x0, o in ((.90, .043), (.99, .036)):
            G, _ = T.tube(T.ba[q_], [A.lerp(B, x0 + x) for x in (.0, .012, .09, .15, .16)], [(B - A).normalized()] * 5, lambda i, a: o + (-.012, .002, .006, .001, -.012)[i] + .003 * math.sin(a * 5 + x0 * 9), 28, .2, sm_=5)
            T.grid("eshirt-w-cloth", G[::-1], _armb(q_), 0)
    op = lambda z: np.interp(z, [.95, 1.1, 1.3, 1.44], [.062, .056, .062, .085])
    vm = (Z > waist - .05) & (hd < .30) & ~((Z > hz - .055) & (nk < .092)) & (T.arm < .10) & ~((Y < 0) & (np.abs(X) < op(Z)))
    T.region("evest-a-cloth", vm, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.040, .036, .030, .022])), 9, lambda p: fold(p) * .8, .008)
    G, _ = T.tube(T.bt, [bc(z) for z in (waist - .012, .97, .92, .875)], [AXZ] * 4, lambda i, a: (.040, .048, .058, .064)[i] + .004 * math.sin(a * 7) * i / 3, 60, .4, .44, 2 * math.pi - .44, 40, 6)
    T.grid("evestt-a-cloth", G[::-1], skirt_bind, .008)
    for i in range(6):
        z = waist + .02 + i * .052
        T.ell("evest-u-wood", front(float(op(z)) + .012, z, .043), (.0075, .005, .0075), "body", 0, 8)
    zs = [waist - .012, .97, .92, .86, .78, .70, .62, .575]
    G, _ = T.tube(T.bt, [bc(max(z, .80)) for z in zs], [AXZ] * 8, lambda i, a: (.034, .044, .062, .078, .088, .094, .098, .100)[i] + .005 * math.sin(a * 5 + 1) * i / 7, 60, .4, -1.45, 1.45, 34, 6)
    for i, z in enumerate(zs):
        for j, v in enumerate(G[i]):
            v.z = z + (.006 * math.sin(j * 1.7) + .004 * math.sin(j * 4.1) if i == 7 else 0)
    T.grid("eapr-a-leather", G[::-1], skirt_bind, .006)
    # ---- ชุดจีน: เสื้อคลุมไขว้ ----
    V2 = (Y < -.02) & (np.abs(X) < np.interp(Z, [hz - .20, hz - .06], [.0, .062])) & (Z > hz - .20)
    T.region("qrobe-a-brocade", tm & ~V2, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.034, .030, .022, .014])), 10, lambda p: fold(p) * .7, .006)
    for s in (-1, 1):
        _collar(T, "qcol-t-brocade", s, .031 + (.006 if s > 0 else 0), .027, J, waist)
        _collar(T, "qcolw-w-cloth", s, .022 + (.003 if s > 0 else 0), .021, J, waist, k=.80)
    zs = [waist + .006, waist - .03, .94, .88, .80, .72, .64, .56, .50, .465]
    G, _ = T.tube(T.bt, [bc(max(z, .80)) for z in zs], [AXZ] * 10, lambda i, a: (.034, .040, .054, .066, .078, .088, .096, .103, .108, .111)[i] + .008 * math.sin(a * 5 + .8) * (i / 9) ** 1.2 + .010 * float(np.clip((a if a < math.pi else a - 2 * math.pi) / .03 + 8, 0, 1)) * float(np.clip(1.5 - abs(a - .9), 0, 1)) * i / 9, 72, .4, sm_=8)
    for i, z in enumerate(zs):
        for v in G[i]:
            v.z = z
    T.grid("qrobet-a-brocade", G[::-1], _soft_skirt, .006)
    _trim(T, G[-2:], "qhem-t-brocade", .004, _soft_skirt)
    i = 3
    T.grid("qhem-t-brocade", [[(Vector((g[j].x, g[j].y, 0)).normalized() * .005 + g[j]) for j in (59, 60, 61)] for g in G][::-1], _soft_skirt, .003)
    for q_, s in (("L", 1), ("R", -1)):
        G = _sleeve(T, "qslv-a-brocade", q_, s, 1.70, .016, .058, .060, 28, bind=_armb(q_))
        c = [sum(r, Vector()) / len(r) for r in G[-3:]]
        T.grid("qslb-t-brocade", [[v + (v - c[i]).normalized() * .004 for v in r] for i, r in enumerate(G[-3:])][::-1], _armb(q_), .003)
        _sleeve(T, "qslw-w-cloth", q_, s, 1.84, .003, .024, .012, 20, bind=_armb(q_))
        # กางเกงรวบข้อเท้า
        G, _ = T.tube(T.bl[q_], [legc(q_, z) for z in (.105, .110, .135, .165, .172)], [AXZ] * 5, lambda i, a: (.004, .011, .014, .013, .008)[i], 28, .2, sm_=4)
        T.grid("qpant-p-cloth", G, "body")
        ft = (W[:, ix["foot" + q_]] > .35) & (Z < .155)
        T.region("qsock-w-cloth", ft, lambda p: .005, 3, None, .003, keep=.003)
        S, ys = _shoe(T, "qshoe-f-cloth", q_, .010, .012, .060)
        i = 8
        T.cord("qshoe-u-cloth", [((S[k][0] + S[k][1]) / 2, ys[k], S[k][2] + .002) for k in (13, 15, 17, 18)], .003, "foot" + q_, 5)
    zz2, ov2 = [.150, .175, .26, .45, .62, .80, .92, waist], [.006, .028, .040, .040, .040, .032, .020, .008]
    T.region("qpant-p-cloth", (Z < waist + .012) & (Z > .150) & (T.arm < .02), lambda p: float(np.interp(p[2], zz2, ov2)), 10, lambda p: .0050 * math.sin(math.atan2(p[0] - math.copysign(.1, p[0]), -p[1]) * 7 + p[2] * 9) + .003 * math.sin(p[2] * 60), .007, cyl=lambda p: (math.atan2(p[0] - math.copysign(.09, p[0]), -p[1]) * .11, p[2]))
    # หมวกกะลาผ้าหกกลีบ
    zb = nz + .066
    rg = lambda r, z, k=.016: [Vector((math.sin(a) * r * .099 * (1 - k * abs(math.sin(a * 3)) ** 8), cy - math.cos(a) * r * .113 * (1 - k * abs(math.sin(a * 3)) ** 8), z)) for a in [2 * math.pi * j / 60 for j in range(61)]]
    T.grid("qcap-a-cloth", [rg(1.0, zb + .026), rg(.99, zb + .05), rg(.92, zb + .076), rg(.76, zb + .098), rg(.50, zb + .112), rg(.2, zb + .118), rg(.01, zb + .119)], "head")
    T.grid("qcap-u-cloth", [rg(.99, zb - .006, 0), rg(1.035, zb - .002, 0), rg(1.045, zb + .012, 0), rg(1.03, zb + .026, 0), rg(.99, zb + .030, 0)], "head")
    T.ell("qcap-u-cloth", (0, cy, zb + .127), (.012, .012, .012), "head", 0, 10)
    T.region("qhair-h-hair", line(GR_), lambda p: .007, 5, lambda p: .0016 * math.sin(math.atan2(p[0], p[2] - zt + .05) * 40), .004, keep=.004)
    def hb(p, w, ix_):
        o = np.zeros(len(w))
        t = float(np.clip((p.z - (hz - .05)) / .10, 0, 1))
        o[ix_["head"]], o[ix_["chest"]] = t, 1 - t
        return o
    yb = lambda z, o: (lambda h: (h[0].y if h[0] else .10) + o)(T.bt.ray_cast(Vector((0, .5, z)), Vector((0, -1, 0))))
    _braid(T, "qbraid-h-hair", [(0, max(yb(z, .034), float(np.interp(z, [1.40, 1.55], [.085, .070]))), z) for z in np.linspace(nz + .0, 1.02, 30)], .014, hb)
    T.lathe("qbraid-u-cloth", [(.004, -.03), (.010, -.012), (.007, 0)], (0, yb(1.02, .034), 1.005), seg=8, bind="chest")
    _tash(T, "qmus-h-hair", nz, .006, .037, .0030, 7, .052, 5)
    # คนหาบ: โกนหน้าผาก ผมเปียพาดบ่าซ้าย
    T.region("qqueue-h-hair", line([.2, .2, .2, .125, .085, .040, .004, -.030, -.042]), lambda p: .006, 5, lambda p: .0018 * math.sin(math.atan2(p[0], p[1] - cy) * 30), .004, keep=.004)
    C = [(0, cy + .108, nz + .02), (.012, cy + .114, nz - .02), (.040, cy + .110, nz - .06), (.070, .045, hz + .015), (.092, .0, hz - .004), (.098, -.050, hz - .030)]
    C += [tuple(front(x, z, .036)) for x, z in ((.095, hz - .080), (.092, hz - .15), (.090, hz - .22), (.090, hz - .29))]
    C = [Vector(c) for c in C]
    L = []
    for i in range(34):
        t = i / 33 * (len(C) - 1)
        a = min(int(t), len(C) - 2)
        L.append(C[a].lerp(C[a + 1], t - a))
    _braid(T, "qqueue-h-hair", _smooth(L, 3), .0145, hb)
    # เสื้อกรรมกรแขนพับ กระดุมปม
    vq = (Y < -.03) & (np.abs(X) < np.interp(Z, [1.25, 1.36, hz], [.0, .022, .066])) & (Z > 1.25)
    T.region("qtun-a-cloth", tm & ~vq, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.028, .025, .018, .011])), 9, fold, .006)
    G, _ = T.tube(T.bt, [bc(max(z, .80)) for z in (waist - .02, .97, .92, .86, .80, .775)], [AXZ] * 6, lambda i, a: (.028, .036, .048, .060, .070, .074)[i] + .006 * math.sin(a * 7) * i / 5, 60, .4, .03, 2 * math.pi - .03, 46, 6)
    for v in G[5]:
        v.z = .775
    T.grid("qtunt-a-cloth", G[::-1], skirt_bind, .006)
    for q_, s in (("L", 1), ("R", -1)):
        _sleeve(T, "qtun-a-cloth", q_, s, .80, .024, .046, .012, 26, bind=_armb(q_))
        A, B = Vector(J["arm" + q_]), Vector(J["fore" + q_])
        G, _ = T.tube(T.ba[q_], [A.lerp(B, x) for x in (.72, .73, .82, .91, .92)], [(B - A).normalized()] * 5, lambda i, a: (.036, .048, .052, .048, .034)[i] + .003 * math.sin(a * 6), 28, .2, sm_=5)
        T.grid("qtun-u-cloth", G[::-1], _armb(q_), 0)
        for z in (.86,):                                      # กระเป๋า
            H = [[front(s * (.040 + .062 * u), waist - .06 - .075 * v, .066 + .012 * v) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 4)]
            T.grid("qtunt-u-cloth", H[::-s], skirt_bind, .003)
    for z in (1.235, 1.175, 1.115):
        p = front(0, z, .030)
        T.cord("qtun-u-cloth", [front(-.050, z, .028), front(-.02, z, .030), p, front(.02, z, .030), front(.050, z, .028)], .0032, "body", 5)
        T.ell("qtun-u-cloth", p, (.007, .006, .007), "body", 0, 8)
    G = _belt(T, "qrope-w-cloth", waist - .004, .020, .038, 5, th=.006)
    p = Vector((-.02, G[2][0].y - .010, waist - .004))
    T.ell("qrope-w-cloth", p, (.024, .018, .022), "hips")
    for o, L in ((-.012, .20), (.016, .17)):
        T.grid("qrope-w-cloth", [[p + Vector((o * (1 + t) + (j / 5 - .5) * (.026 + .012 * t), -.012 - .020 * t - .004 * math.cos(j * 2), -L * t)) for j in range(6)] for t in [i / 6 for i in range(7)]][::-1], "hips", .003)
    G = _belt(T, "qsash-w-cloth", waist - .004, .040, .050, 8, th=.007)
    for i_, r_ in enumerate(G):
        for j_, v in enumerate(r_):
            v.z += .003 * math.sin(j_ * .5 + i_)
    p = Vector((.0, G[4][0].y - .010, waist))
    T.ell("qsash-w-cloth", p, (.034, .020, .030), "hips")
    for o, L in ((-.020, .30), (.026, .26)):
        T.grid("qsash-w-cloth", [[p + Vector((o * (1 + t) + (j / 5 - .5) * (.036 + .014 * t), -.014 - .046 * t - .004 * math.cos(j * 2), -L * t)) for j in range(6)] for t in [i / 7 for i in range(8)]][::-1], _soft_skirt, .003)
    # ผ้าพาดบ่าขวา
    G = []
    for i in range(15):
        t = i / 14
        row = []
        for j in range(7):
            x = -.098 + (j / 6 - .5) * .070
            if t < .62:
                p = front(x, hz - .27 + (.215 * t / .62), .034 + .004 * math.cos(j * 1.9))
            elif t < .82:
                y = float(np.interp(t, [.62, .82], [-.060, .060]))
                h = T.bt.ray_cast(Vector((x, y, 1.75)), Vector((0, 0, -1)))
                p = Vector((x, y, (h[0].z if h[0] else 1.40) + .032 + .004 * math.cos(j * 1.9)))
            else:
                z = float(np.interp(t, [.82, 1], [hz - .075, hz - .18]))
                h = T.bt.ray_cast(Vector((x, .5, z)), Vector((0, -1, 0)))
                p = Vector((x, (h[0].y if h[0] else .1) + .034, z))
            row.append(p)
        G.append(row)
    for _ in range(3):
        G = [G[0]] + [[(G[i - 1][j] + G[i][j] * 2 + G[i + 1][j]) / 4 for j in range(7)] for i in range(1, 14)] + [G[-1]]
    T.grid("qtowel-w-cloth", G, "chest", .005)
    return T


def tailor_female_eu(D):
    T = Tailor(D, "female")
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz, hz = D["nose"][2], J["head"][2]
    X, Y, Z, hd, at, foreH, nk = _masks(D, T)
    waist = J["hips"][2] + .085
    bc = lambda z: (0, .006, z)
    neck = (Z > hz - .045) & (nk < .070)
    q = P[(hd > .9) & (Z > nz + .05)]
    cy, zt, hy = (q[:, 1].max() + q[:, 1].min()) / 2, Z.max(), (q[:, 1].max() - q[:, 1].min()) / 2
    tm = (Z > waist - .02) & (hd < .30) & ~neck & (foreH < .02) & ((T.arm < .35) | (at < .30))
    front = lambda x, z, o: (lambda h: Vector((x, (h[0].y if h[0] else -.10) - o, z)))(T.bt.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))))
    # ---- หญิงฮอลันดา: เสื้อรัดตัวผูกเชือก ----
    T.region("ebod-a-cloth", tm, lambda p: float(np.interp(p[2], [.90, 1.05, 1.2, 1.35], [.016, .015, .013, .010])), 14, lambda p: .0012 * math.sin((p[0] * .7 + p[2]) * 60), .006)
    G, _ = T.tube(T.bt, [bc(z) for z in (waist + .004, waist - .02, waist - .05, waist - .075)], [AXZ] * 4, lambda i, a: (.026, .050, .072, .086)[i] + .003 * math.sin(a * 8) * i, 60, .4, .90, 2 * math.pi - .90, 44, 9)
    T.grid("ebodt-a-cloth", G[::-1], "hips", .006)
    zs = np.linspace(waist + .015, 1.175, 7)
    for i in range(6):
        for s in (1, -1):
            T.cord("elace-f-leather", [front(-s * .016, zs[i], .020), front(0, (zs[i] + zs[i + 1]) / 2, .022), front(s * .016, zs[i + 1], .020)], .0024, "body", 5)
    for q_, s in (("L", 1), ("R", -1)):
        _sleeve(T, "ebod-a-cloth", q_, s, 1.58, .013, .026, .008, 24, bind=_armb(q_))
        B, C = Vector(J["fore" + q_]), Vector(J["hand" + q_])
        d = (C - B).normalized()
        G, _ = T.tube(T.ba[q_], [B.lerp(C, x) for x in (.52, .53, .68, .84, .90)], [d] * 5, lambda i, a: (.034, .052, .050, .040, .028)[i] + .0024 * math.sin(a * 14) * (i == 1), 56, .2, sm_=5)
        T.grid("efcol-w-cloth", G[::-1], _armb(q_), .003)
        _shoe(T, "eshoe-f-leather", q_)
    _fallcol(T, "efcol-w-cloth", lambda b: float(np.interp(b, [0, .25, .6, 1.0, 1.5, 2.4, 3.2], [.165, .195, .200, .155, .125, .125, .135])), lambda u: .014 + .014 * min(1, u * 4), gap=.03)
    G = _fallcol(T, "efcol-s-cloth", lambda b: .013 + float(np.interp(b, [0, .25, .6, 1.0, 1.5, 2.4, 3.2], [.165, .195, .200, .155, .125, .125, .135])), lambda u: .012 + .014 * min(1, u * 4), gap=.03, nu=160, th=.002, sc=.012)
    for s in (1, -1):
        p = front(0, hz - .062, .032)
        T.cord("efcol-w-cloth", [p, p + Vector((s * .018, -.006, .005)), p + Vector((s * .020, -.004, -.010)), p + Vector((s * .004, -.004, -.004)), p + Vector((s * .014, -.004, -.060))], .0024, "chest", 5)
    # ---- กระโปรงจีบบาน ผ้ากันเปื้อน ----
    zs = list(np.linspace(waist + .006, .075, 22))
    def so(i, a):
        u = i / 21
        return .018 + .060 * min(1, u * 5) ** .8 + .125 * u + (.005 + .012 * u) * math.sin(a * 15 + 1.2 * math.sin(a * 3)) * min(1, u * 6)
    def skirt(name, zs_, f, a0=0, a1=2 * math.pi, nu=120, th=.006, bind=_soft_skirt, n=120):
        G, _ = T.tube(T.bt, [bc(max(z, .82)) for z in zs_], [AXZ] * len(zs_), f, 48, .4, a0, a1, nu, 12)
        for i, z in enumerate(zs_):
            for v in G[i]:
                v.z = z
        T.grid(name, G[::-1], bind, th)
        return G
    skirt("eskirt-p-cloth", zs, so)
    skirt("eskirt-u-cloth", list(np.linspace(.115, .070, 3)), lambda i, a: so(20 + i * .5, a) + .003)
    za = list(np.linspace(waist + .004, .185, 18))
    def ao(i, a):
        t = (zs[0] - za[i]) / (zs[0] - zs[-1]) * 21
        u = t / 21
        return .024 + .060 * min(1, u * 5) ** .8 + .125 * u + .010 + .008 * min(1, u * 6) + (.003 + .005 * u) * math.sin(a * 19 + 1)
    skirt("efapr-w-cloth", za, ao, -.86, .86, 44, .004)
    _belt(T, "ekeys-f-leather", waist + .002, .009, .030, 3)
    p = Vector((-.125, front(-.10, waist - .02, .112).y, waist - .02))
    T.cord("ekeys-f-leather", [p + Vector((.01, .02, .03)), p, p + Vector((0, -.01, -.075))], .003, "hips", 5)
    c = p + Vector((0, -.018, -.095))
    T.cord("ekeys-t-metal", [c + Vector((.022 * math.sin(a), 0, .022 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 15)], .0022, "hips", 5)
    for k, dx in enumerate((-.012, 0, .012)):
        b = c + Vector((dx, -.004, -.022))
        T.cord("ekeys-t-metal", [b, b + Vector((dx * .4, 0, -.050))], .0026, "hips", 5)
        T.grid("ekeys-t-metal", [[b + Vector((dx * .4 + x, 0, z)) for x in (0, .011)] for z in (-.050, -.036)], "hips", .003)
    T.ell("ekeys-a-leather", c + Vector((.004, .012, -.060)), (.034, .018, .042), "hips", 0, 14)
    # ---- ผมแสกกลาง หมวกผ้าขาว ----
    th = np.arctan2(np.abs(X), -(Y - cy))
    cap = (hd > .9) & (Z > np.interp(th, TH_, np.array([.090, .078, .060, .036, .016, .010, -.014, -.040, -.050])) + nz)
    T.region("efhair-h-hair", cap, lambda p: .011 * min(1, .35 + abs(p[0]) / .02), 6, lambda p: .0016 * math.sin(math.atan2(abs(p[0]) + .01, p[2] - zt + .08) * 44), .005, keep=.004)
    rows = []
    zc = nz + .030
    prof = [(-.112, 1.10, 1.06), (-.108, 1.12, 1.08), (-.088, 1.07, 1.05), (-.060, 1.02, 1.02), (-.056, .99, 1.00), (-.040, 1.05, 1.06), (.0, 1.10, 1.14), (.040, 1.06, 1.12), (.074, .88, .92), (.096, .58, .60), (.106, .28, .30), (.108, .02, .02)]
    for dy, kx, kz in prof:
        t = float(np.clip((dy + .04) / .14, 0, 1))
        row = []
        for j in range(61):
            f = -2.22 + 4.44 * j / 60
            pk = 1 + (.018 * math.sin(j * 1.9) if dy > -.05 else 0) * min(1, kx * 1.5)
            x, z = .088 * kx * pk * math.sin(f), .128 * kz * pk * math.cos(f)
            y = cy + dy + .034 * max(0, -math.cos(f)) * (1 - t) + .020 * (1 - math.cos(f)) * (1 - t)
            row.append(Vector((x * (1 + .05 * max(0, -math.cos(f))), y, zc + z * (1 if z > 0 else .72) + .012 * t)))
        rows.append(row)
    T.grid("ecoif-w-cloth", rows, "head", .003)
    # ---- หญิงจีน: เสื้อคลุมไหมปักขอบ ----
    V2 = (Y < -.02) & (np.abs(X) < np.interp(Z, [hz - .19, hz - .06], [.0, .058])) & (Z > hz - .19)
    T.region("qfjac-a-brocade", tm & ~V2, lambda p: float(np.interp(p[2], [.90, 1.05, 1.2, 1.35], [.026, .024, .019, .013])), 13, lambda p: .0026 * math.sin((p[0] * .7 + p[2]) * 60), .006)
    for s in (-1, 1):
        _collar(T, "qfcol-t-brocade", s, .028 + (.005 if s > 0 else 0), .024, J, waist + .015, k=.92)
        _collar(T, "qfcolw-w-cloth", s, .020 + (.003 if s > 0 else 0), .020, J, waist + .015, k=.72)
    zj = [waist + .004, waist - .03, .88, .83, .78, .735, .700]
    G = skirt("qfjact-a-brocade", zj, lambda i, a: (.028, .036, .052, .068, .080, .090, .096)[i] + .005 * math.sin(a * 5 + .6) * i / 6, 0, 2 * math.pi, 72, .006)
    _trim(T, G[-2:], "qfhem-t-brocade", .004, _soft_skirt)
    T.grid("qfhem-t-brocade", [[g[j] + Vector((g[j].x, g[j].y, 0)).normalized() * .005 for j in (62, 63, 64)] for g in G][::-1], _soft_skirt, .003)
    for q_, s in (("L", 1), ("R", -1)):
        G = _sleeve(T, "qfslv-a-brocade", q_, s, 1.60, .014, .064, .070, 28, bind=_armb(q_))
        c = [sum(r, Vector()) / len(r) for r in G[-4:]]
        T.grid("qfslb-t-brocade", [[v + (v - c[i]).normalized() * .004 for v in r] for i, r in enumerate(G[-4:])][::-1], _armb(q_), .003)
        _sleeve(T, "qfslw-w-cloth", q_, s, 1.76, .003, .036, .030, 20, bind=_armb(q_))
        _shoe(T, "qshoe-f-cloth", q_, .012, .020, .060)
    pl = lambda i_, a, n: .040 + .030 * min(1, i_ * 4) + .055 * i_ + (.006 + .010 * i_) * _tri(a * 21 / math.pi)
    zq = list(np.linspace(.80, .055, 16))
    z2u = lambda z: (.80 - z) / .745
    skirt("qfskirt-p-brocade", zq, lambda i, a: pl(z2u(zq[i]), a, 0), nu=168)
    for nm, za_, zb_, k in (("qfbu-u-brocade", .300, .272, .003), ("qfbt-t-brocade", .272, .118, .0015), ("qfbu-u-brocade", .118, .055, .003)):
        zz = list(np.linspace(za_, zb_, 4))
        skirt(nm, zz, lambda i, a: pl(z2u(zz[i]), a, 0) + k, nu=168, th=.002)
    G = _belt(T, "qfsash-s-cloth", waist + .004, .028, .037, 6, th=.005)
    p = Vector((.022, G[3][0].y - .008, waist))
    T.ell("qfsash-s-cloth", p, (.024, .016, .020), "hips")
    for o, L in ((-.010, .36), (.022, .29)):
        T.grid("qfsash-s-cloth", [[p + Vector((o * (1 + .7 * t) + (j / 5 - .5) * (.024 + .010 * t), -.010 - .062 * min(1, t * 1.6) - .003 * math.cos(j * 2), -L * t)) for j in range(6)] for t in [i / 9 for i in range(10)]][::-1], _soft_skirt, .003)
    p = Vector((.112, front(.10, .84, .100).y + .012, .690))      # หยกห้อยพู่
    T.cord("qjade-u-cloth", [p + Vector((0, .02, .10)), p + Vector((0, 0, .03))], .0022, "hips", 5)
    T.cord("qjade-a-stone", [p + Vector((.015 * math.sin(a), -.002, .012 + .015 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 17)], .0065, "hips", 7)
    T.ell("qjade-t-gold", p + Vector((0, 0, -.018)), (.006, .006, .006), "hips", 0, 8)
    T.lathe("qjade-u-cloth", [(.004, -.105), (.013, -.100), (.011, -.05), (.007, -.032), (.003, -.024)], p, seg=10, bind="hips")
    # ผมเกล้ามวยปิ่นหยก
    capq = (hd > .9) & (Z > np.interp(th, TH_, np.array([.086, .078, .062, .038, .016, .010, -.014, -.044, -.056])) + nz)
    def vol(p):
        a = abs(math.atan2(p[0], -(p[1] - cy)))
        h = float(np.clip((p[2] - nz - .02) / .07, 0, 1))
        return .012 + .014 * h * math.exp(-((a - 1.4) / .6) ** 2) + .012 * float(np.clip((p[2] - nz - .085) / .04, 0, 1)) + .016 * float(np.clip((a - 2.3) / .6, 0, 1)) * (1 - h)
    T.region("qfhair-h-hair", capq, vol, 7, lambda p: .0016 * math.sin(math.atan2(p[0], p[2] - zt + .06) * 46), .006, keep=.006)
    for c_, r_ in (((0, cy + .022, zt + .030), (.050, .050, .024)), ((0, cy + .024, zt + .056), (.036, .036, .024)), ((0, cy + hy + .010, nz + .010), (.044, .030, .034))):
        T.ell("qfhair-h-hair", c_, r_, "head", 0, 18)
    for k in range(3):
        T.cord("qfhair-h-hair", [((.050 - .010 * k) * math.sin(a), cy + .022 + (.050 - .010 * k) * math.cos(a), zt + .030 + .014 * k + .004 * math.sin(a * 2 + k)) for a in np.linspace(0, 2 * math.pi, 25)], .009, "head", 7)
    T.cord("qfpin-u-stone", [(-.02, cy + .01, zt + .062), (.05, cy + .015, zt + .056), (.088, cy + .012, zt + .050)], [.004, .005, .008], "head", 7)
    T.ell("qfpin-u-stone", (.094, cy + .012, zt + .049), (.013, .009, .011), "head", 0, 10)
    T.cord("qfpin-t-gold", [(.03, cy + .030, zt + .034), (.096, cy + .020, zt + .014)], .0026, "head", 5)
    T.ell("qfpin-t-gold", (.098, cy + .020, zt + .013), (.008, .008, .008), "head", 0, 8)
    for e in (-1, 0, 1):
        T.cord("qfpin-t-gold", [(.098, cy + .020 + e * .005, zt + .008), (.099, cy + .020 + e * .006, zt - .040)], .0013, "head", 4)
        T.ell("qfpin-w-stone", (.099, cy + .020 + e * .006, zt - .044), (.0035, .0035, .005), "head", 0, 6)
    for k in range(5):
        a = -.5 + k * .25
        T.ell("qfpin-w-stone", (-.052 + .014 * math.sin(k * 1.257), cy - .024, zt + .024 + .014 * math.cos(k * 1.257)), (.007, .005, .007), "head", 0, 6)
    T.ell("qfpin-t-gold", (-.052, cy - .029, zt + .024), (.006, .005, .006), "head", 0, 6)
    ea = P[(np.abs(X) > .068) & (Z > nz - .035) & (Z < nz + .02) & (hd > .9)]
    for s in (1, -1):
        x, y, z = s * np.abs(ea[:, 0]).max(), ea[:, 1].mean(), nz - .030
        T.ell("qfpin-u-stone", (x, y, z), (.004, .004, .007), "head", 0, 8)
        T.cord("qfpin-t-gold", [(x, y, z + .016), (x, y, z + .006)], .0013, "head", 4)
    return T
