# char_wear.py : เครื่องแต่งกายแยกชิ้นตามยศ ตัดจากรูปร่างจริงของร่างฐาน (อ้างอิง S__14098450-476)
# ชื่อชิ้น = <ชิ้น>-<ช่องสี>-<วัสดุ> เกมเลือกชิ้นและย้อมสีเอง
import math


LOWER = {'pantshort', 'pantlong', 'pleat', 'tunicH', 'mailH', 'scaleH', 'quilt', 'tasL', 'tasM', 'robe', 'sash', 'belt', 'fskirt', 'fsash', 'fpant', 'fwrap', 'apron'}


class Tailor:
    def __init__(self, D, sex):
        self.D, self.sex = D, sex
        me = D["low"].data
        self.J, self.W, self.P = D["J"], D["W"], get_np(me)
        self.F = [tuple(p.vertices) for p in me.polygons]
        self.names = [b for b, _ in BONES] + ["capeF", "capeB"]
        self.ix = {b: i for i, b in enumerate(self.names)}
        self.k = D["scale"] if sex == "male" else D["scale"]
        V = [Vector(p) for p in self.P]
        w = self.W
        arm = w[:, [self.ix[b + q] for b in ("arm", "fore", "hand") for q in "LR"]].sum(1)
        self.arm = arm
        head = w[:, self.ix["head"]]
        sel = lambda m: [f for f in self.F if all(m[i] for i in f)]
        self.bt = BVHTree.FromPolygons(V, sel(arm < .45))
        self.ba = {q: BVHTree.FromPolygons(V, sel(w[:, [self.ix[b + q] for b in ("arm", "fore", "hand")]].sum(1) > .4)) for q in "LR"}
        self.bl = {q: BVHTree.FromPolygons(V, sel(w[:, [self.ix[b + q] for b in ("thigh", "shin", "foot")]].sum(1) > .5)) for q in "LR"}
        self.bh = BVHTree.FromPolygons(V, sel(head > .5))
        self.all = BVHTree.FromPolygons(V, self.F)
        self.kd = KDTree(len(V))
        for i, v in enumerate(V):
            self.kd.insert(v, i)
        self.kd.balance()
        no = np.empty(len(V) * 3, np.float32)
        me.vertices.foreach_get("normal", no)
        self.N = no.reshape(-1, 3).astype(float)
        E = np.empty(len(me.edges) * 2, np.int64)
        me.edges.foreach_get("vertices", E)
        self.E = E.reshape(-1, 2)
        self.out = []

    # ---- รัศมีรอบแกน ----
    def ring(self, tree, c, ax, n=48, fwd=(0, -1, 0), far=.45, dflt=.1, sm_=2):
        """ระยะผิวนอกสุดรอบจุด c ตั้งฉากกับแกน ax: มุม 0 = ด้านหน้า วนไปทาง +X"""
        ax = Vector(ax).normalized()
        f = Vector(fwd)
        f = (f - ax * f.dot(ax)).normalized()
        r = f.cross(ax) * -1
        if r.x < 0:
            r = -r
        R = []
        for i in range(n):
            a = 2 * math.pi * i / n
            d = f * math.cos(a) + r * math.sin(a)
            h = tree.ray_cast(Vector(c) + d * far, -d, far)
            R.append(far - h[3] if h[0] else None)
        g = [x for x in R if x] or [dflt]
        R = [x if x else sum(g) / len(g) for x in R]
        for _ in range(sm_):
            R = [(R[i - 1] + 2 * R[i] + R[(i + 1) % n]) / 4 for i in range(n)]
        return R, f, r

    def tube(self, tree, cs, axs, off, n=48, far=.45, a0=0, a1=2 * math.pi, nu=None, sm_=2, fix=None):
        """ผิวหุ้มตามแกน: cs จุดแกน, off(i, a) ระยะห่างจากผิวเนื้อ คืนกริดจุด"""
        G = []
        full = abs(a1 - a0 - 2 * math.pi) < 1e-6
        nu = nu or n
        for i, (c, ax) in enumerate(zip(cs, axs)):
            R, f, r = self.ring(tree, c, ax, n, far=far, sm_=sm_)
            if fix:
                R = fix(i, R)
            row = []
            for j in range(nu + 1):
                a = a0 + (a1 - a0) * j / nu
                t = (a / (2 * math.pi) * n) % n
                t = 0 if t >= n else t
                k = int(t)
                rad = R[k] * (1 - t + k) + R[(k + 1) % n] * (t - k) + off(i, a)
                row.append(Vector(c) + (f * math.cos(a) + r * math.sin(a)) * rad)
            G.append(row)
        return G, full

    def grid(self, name, G, bind="body", thick=0, us=1.0):
        """กริดเป็นเมชพร้อม UV เป็นเมตร"""
        V, F, U = [], [], []
        nu = len(G[0])
        v = 0
        for i, row in enumerate(G):
            if i:
                v += (sum((a - b).length for a, b in zip(G[i], G[i - 1])) / nu)
            u = 0
            for j, p in enumerate(row):
                if j:
                    u += (row[j] - row[j - 1]).length
                V.append(p)
                U.append((u, v))
        for i in range(len(G) - 1):
            for j in range(nu - 1):
                a = i * nu + j
                F.append((a, a + 1, a + nu + 1, a + nu))
        self.add(name, V, F, U, bind, thick, us)

    def add(self, name, V, F, U=None, bind="body", thick=0, us=1.0):
        V = [Vector(v) for v in V]
        if thick:                                          # ขอบมีความหนา: พับชั้นในตามขอบเปิด
            me = bpy.data.meshes.new("t")
            me.from_pydata(V, [], F)
            me.update()
            ec = {}
            for f in F:
                for a, b in zip(f, f[1:] + f[:1]):
                    ec.setdefault((min(a, b), max(a, b)), []).append((a, b))
            N = [v.normal.copy() for v in me.vertices]
            bd = [e[0] for e in ec.values() if len(e) == 1]
            mp = {}
            for a, b in bd:
                for q in (a, b):
                    if q not in mp:
                        mp[q] = len(V)
                        V.append(V[q] - N[q] * thick)
                        if U:
                            U.append((U[q][0], U[q][1] + thick))
            F = F + [(b, a, mp[a], mp[b]) for a, b in bd]
            bpy.data.meshes.remove(me)
        self.out.append(dict(name=name, V=V, F=F, U=U, bind=bind, us=us))

    def outward(self, F, V, c):
        s = sum((Vector(V[f[0]]) - Vector(c)).dot((Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]]))) for f in F)
        return F if s > 0 else [f[::-1] for f in F]

    def region(self, name, mask, off, relax=6, fold=None, thick=.006, us=1.0, cyl=None, keep=.004, step=1):
        """เสื้อผ้าจากผิวกายบริเวณที่เลือก ขยายออกแล้วคลายให้เรียบเป็นผ้า"""
        idx = [i for i, f in enumerate(self.F) if all(mask[v] for v in f)]
        vs = sorted({v for i in idx for v in self.F[i]})
        mp = {v: i for i, v in enumerate(vs)}
        F = [tuple(mp[v] for v in self.F[i]) for i in idx]
        B = self.P[vs]
        N = self.N[vs]
        o = np.array([off(p) for p in B])
        Q = B + N * o[:, None]
        ed = {(min(a, b), max(a, b)) for f in F for a, b in zip(f, f[1:] + f[:1])}
        E = np.array(list(ed))
        cnt = {}
        for f in F:
            for a, b in zip(f, f[1:] + f[:1]):
                k = (min(a, b), max(a, b))
                cnt[k] = cnt.get(k, 0) + 1
        bd = np.zeros(len(vs), bool)
        for (a, b), c in cnt.items():
            if c == 1:
                bd[a] = bd[b] = True
        be = np.array([k for k, c in cnt.items() if c == 1])
        d = np.maximum(np.bincount(E.ravel(), minlength=len(vs)), 1)[:, None]
        for it in range(relax):
            S = np.zeros_like(Q)
            np.add.at(S, E[:, 0], Q[E[:, 1]])
            np.add.at(S, E[:, 1], Q[E[:, 0]])
            T = Q * .4 + S / d * .6
            if len(be):                                    # ชายผ้าเรียบเป็นเส้น
                Z = np.zeros_like(Q)
                np.add.at(Z, be[:, 0], Q[be[:, 1]])
                np.add.at(Z, be[:, 1], Q[be[:, 0]])
                T[bd] = Q[bd] * .4 + Z[bd] / np.maximum(np.bincount(be.ravel(), minlength=len(vs)), 1)[bd, None] * .6
            dn = ((T - B) * N).sum(1)
            Q = T + N * np.maximum(0, keep + o * .45 - dn)[:, None]
        if fold:
            Q = Q + N * np.array([fold(p) for p in B])[:, None]
        if cyl:
            U = [cyl(p) for p in Q]
        else:
            U = [(math.atan2(p[0], -(p[1] - .0)) * .15, p[2]) for p in Q]
        self.add(name, [Vector(q) for q in Q], F, U, "body", thick, us)

    def lathe(self, name, prof, c, sx=1, sy=1, seg=28, bind="head", us=1.0, a0=0, a1=2 * math.pi):
        G = []
        for r, z in prof:
            G.append([Vector((c[0] + math.sin(a) * r * sx, c[1] - math.cos(a) * r * sy, c[2] + z)) for a in [a0 + (a1 - a0) * j / seg for j in range(seg + 1)]])
        self.grid(name, G, bind, 0, us)

    def cord(self, name, pts, r, bind="body", seg=7, us=1.0):
        pts = [Vector(p) for p in pts]
        G, up = [], None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            up = t.orthogonal().normalized() if up is None else (up - t * up.dot(t)).normalized()
            b = t.cross(up)
            q = r[i] if hasattr(r, "__len__") else r
            G.append([p + (up * math.cos(a) + b * math.sin(a)) * q for a in [2 * math.pi * j / seg for j in range(seg + 1)]])
        self.grid(name, G, bind, 0, us)

    def ell(self, name, c, r, bind, rot=0, seg=10):
        G = []
        M = Matrix.Rotation(rot, 3, "X")
        for i in range(seg // 2 + 2):
            t = math.pi * i / (seg // 2 + 1)
            G.append([Vector(c) + M @ Vector((math.sin(t) * math.sin(a) * r[0], -math.sin(t) * math.cos(a) * r[1], -math.cos(t) * r[2])) for a in [2 * math.pi * j / seg for j in range(seg + 1)]])
        self.grid(name, G, bind)

    # ---- รวมเป็นเมช ----
    def finish(self, tree_ao=True):
        """สร้างออบเจกต์ + น้ำหนัก + เงาซอกใน vertex color"""
        obs = []
        dirs = []
        rnd = random.Random(3)
        while len(dirs) < 26:
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            dirs.append(d)
        grp = {}
        for o in self.out:
            grp.setdefault(o["name"], []).append(o)
        for name, L in grp.items():
            V, F, U, B = [], [], [], []
            for o in L:
                n = len(V)
                V += o["V"]
                F += [tuple(i + n for i in f) for f in o["F"]]
                U += [(u * o["us"], v * o["us"]) for u, v in (o["U"] or [(0, 0)] * len(o["V"]))]
                B += [o["bind"]] * len(o["V"])
            me = bpy.data.meshes.new(name)
            me.from_pydata(V, [], F)
            l = me.uv_layers.new(name="UVMap")
            for lp in me.loops:
                l.data[lp.index].uv = U[lp.vertex_index]
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(50))
            me.update()
            ob = link(bpy.data.objects.new(name, me), "WEAR")
            for b in self.names:
                ob.vertex_groups.new(name=b)
            own = BVHTree.FromPolygons(V, F)
            low = name.split('-')[0] in LOWER
            rigid = name.split('-')[0] in {'cuir', 'lameL', 'lameM', 'plate', 'gorget'}
            arm_ix = [k for k, b in enumerate(self.names) if b[:3] in ('arm', 'for', 'han')]
            ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            for i, v in enumerate(me.vertices):
                p = v.co
                bd = B[i]
                if bd == "body" or callable(bd):
                    w = np.zeros(len(self.names))
                    q = self.kd.find_n(p, 5)
                    t = [1 / (x[2] + 1e-3) for x in q]
                    for x, y in zip(q, t):
                        w[:len(BONES)] += self.W[x[1]] * y
                    if low or rigid:                       # ผ้านุ่ง/ชายเกราะไม่ติดมือ แผ่นอกแข็งไม่ยืดตามแขน
                        w[arm_ix] = 0
                        if w.sum() < 1e-6:
                            w[self.names.index("hips" if low else "chest")] = 1
                    w /= sum(t)
                    if callable(bd):
                        w = bd(p, w, self.ix)
                else:
                    w = np.zeros(len(self.names))
                    for nm, x in ([(bd, 1)] if isinstance(bd, str) else bd):
                        w[self.ix[nm]] = x
                top = np.argsort(-w)[:4]
                s = w[top].sum()
                for t in top:
                    if w[t] / s > .01:
                        ob.vertex_groups[self.names[t]].add([i], float(w[t] / s), "REPLACE")
                oc = 0
                for d in dirs:
                    d = d if d.dot(v.normal) > 0 else -d
                    s0 = p + v.normal * .003
                    h = self.all.ray_cast(s0, d, .10)
                    h2 = own.ray_cast(s0, d, .10)
                    m = min(h[3] if h[0] else 9, h2[3] if h2[0] else 9)
                    if m < .10:
                        oc += (1 - m / .10) * d.dot(v.normal) * 2
                a = max(.30, 1 - oc / len(dirs) * 1.25)
                ca.data[i].color = (a, a, a, 1)
            obs.append(ob)
        return obs


def skirt_bind(p, w, ix):
    """ชายผ้าล่าง: หน้าหลังตามกระดูกชายผ้า ข้างตามต้นขา"""
    o = np.zeros(len(w))
    t = np.clip((.98 - p.z) / .16, 0, 1)
    a = math.atan2(p.x, -(p.y))
    f = max(0, math.cos(a)) ** 1.5
    b = max(0, -math.cos(a)) ** 1.5
    s = max(0, 1 - f - b)
    o[ix["hips"]] = 1 - t
    o[ix["capeF"]] = t * f
    o[ix["capeB"]] = t * b
    q = "thighL" if p.x > 0 else "thighR"
    o[ix[q]] = t * s * .6
    o[ix["hips"]] += t * s * .4
    return o


def tailor_male(D):
    T = Tailor(D, "male")
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz = D["nose"][2]
    hd = W[:, ix["head"]]
    X, Y, Z = P.T
    legw = W[:, [ix[b + q] for b in ("thigh", "shin") for q in "LR"]].sum(1)
    axz = (0, 0, 1)
    waist = J["hips"][2] + .085
    body_c = lambda z: (0, np.interp(z, [.6, .95, 1.2, 1.4], [.0, .0, .005, .012]), z)
    armt = {}
    for q in "LR":
        A, B = np.array(J["arm" + q]), np.array(J["fore" + q])
        armt[q] = ((P - A) @ ((B - A) / np.linalg.norm(B - A))) / np.linalg.norm(B - A)
    at = np.where(X > 0, armt["L"], armt["R"])
    foreH = W[:, [ix[b + q] for b in ("fore", "hand") for q in "LR"]].sum(1)

    # ---- โจงกระเบน ----
    def pants(tag, cut, puff):
        m = (Z < waist + .012) & (Z > cut) & (T.arm < .02)
        zz = [cut, cut + .05, cut + .16, .80, .92, waist]
        ov = [.012, .024 + puff * .55, .016 + puff, .020 + puff * .72, .018, .008]
        if cut < .45:                                      # ขายาว: รัดใต้เข่าให้อยู่ในสนับแข้ง
            zz, ov = [cut, .44, .50, .60, .80, .92, waist], [.003, .004, .011, .026, .030, .018, .008]
        def fold(p):
            a = math.atan2(p[0] - math.copysign(.1, p[0]), -p[1])
            t = np.clip((waist - p[2]) / .06, 0, 1) * np.clip((p[2] - cut + .02) / .05, 0, 1)
            return t * (.0042 * math.sin(a * 13 + p[2] * 9) + .0030 * math.sin(a * 7 - p[2] * 26 + 1.3) + .0035 * math.sin(p[2] * 60 + a * 3) * .5)
        T.region(f"{tag}-p-cloth", m, lambda p: float(np.interp(p[2], zz, ov)), 10, fold, .007, cyl=lambda p: (math.atan2(p[0] - math.copysign(.09, p[0]), -p[1]) * .11, p[2]))
        for s in (-1, 1) if cut > .45 else ():             # ขอบรัดปลายขา
            q = "L" if s > 0 else "R"
            c = [(Vector(J["thigh" + q]).lerp(Vector(J["shin" + q]), 0) if False else Vector((s * np.interp(cut + d, [.3, .49, .9], [abs(J["shin" + q][0]) + .003, abs(J["shin" + q][0]), abs(J["thigh" + q][0])]), np.interp(cut + d, [.3, .49, .9], [.012, 0, 0]), cut + d))) for d in (-.006, .004, .016, .026)]
            G, _ = T.tube(T.bl[q], c, [axz] * 4, lambda i, a: (.010, .017, .017, .012)[i], 24, .2)
            T.grid(f"{tag}-p-cloth", G)
    pants("pantshort", .555, .030)
    pants("pantlong", .385, .022)

    # ผ้าจีบหน้าและหางหงส์: ม้วนลอดหว่างขาไปเหน็บเอวหลัง
    G = []
    zs = [(waist + .01, -1, .030), (waist - .03, -1, .030), (.95, -1, .034), (.89, -1, .040), (.84, -1, .040), (.80, -.62, .0), (.785, 0, 0), (.80, .62, 0), (.85, 1, .036), (.91, 1, .034), (.97, 1, .030), (waist + .012, 1, .028)]
    for i, (z, side, o) in enumerate(zs):
        if o:
            R, f, r = T.ring(T.bt, body_c(z), axz)
            y0 = body_c(z)[1] + side * ((R[0] if side < 0 else R[24]) + o)
        else:
            y0 = side * .135
        w = np.interp(i, [0, 3, 6, 9, 11], [.050, .046, .030, .040, .046])
        G.append([Vector(((j / 16 * 2 - 1) * w, y0 + (side if side else 0) * (.007 * math.cos(j * math.pi * .75)) + (.010 * (j / 8 - 1) ** 2 * -side), z)) for j in range(17)])
    T.grid("pleat-p-cloth", G, lambda p, w, ix: np.eye(len(w))[ix["hips"]] if p.z > .86 or abs(p.y) < .09 else np.eye(len(w))[ix["hips"]] * .7 + np.eye(len(w))[ix["capeF" if p.y < 0 else "capeB"]] * .3, .004)

    # ---- เสื้อ ----
    nk = np.hypot(X, (Y - .012) * .9)
    low = Z < J["head"][2] - .095                          # คอเสื้อมีผลเฉพาะช่วงบ่า
    neck = (Z > J["head"][2] - .055) & (nk < .078 + .0 * X)
    vcut = (Y < -.03) & (np.abs(X) < np.interp(Z, [1.33, 1.42, 1.46], [.0, .030, .075])) & (Z > 1.33)
    tm = (Z > waist - .055) & (hd < .30) & ~neck & (foreH < .02) & ((T.arm < .35) | (at < .50))
    fold_t = lambda p: (.0030 * math.sin(math.atan2(p[0], -p[1]) * 9 + p[2] * 31) + .0026 * math.sin(p[2] * 58 + p[0] * 24)) * float(np.interp(p[2], [1.0, 1.1, 1.3, 1.42], [1, 1, .7, .3]))
    T.region("tunic-a-cloth", tm & ~vcut, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.022, .017, .012, .009])), 9, fold_t, .006)
    G, _ = T.tube(T.bt, [body_c(z) for z in (waist - .02, .97, .92, .87, .835)], [axz] * 5, lambda i, a: (.026, .034, .046, .058, .066)[i] + .006 * math.sin(a * 11) * i / 4, 48, .4)
    T.grid("tunicH-a-cloth", G[::-1], skirt_bind, .006)
    for s, q in ((1, "L"), (-1, "R")):                    # สาบเสื้อไขว้
        pts = []
        for i in range(12):
            t = i / 11
            x = s * (.072 - .115 * t)
            z = 1.44 - .27 * t
            h = T.bt.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0)))
            pts.append(Vector((x, (h[0].y if h[0] else -.1) - .026 - (.003 if s > 0 else 0), z)))
        G = [[p + Vector((s * o, abs(o) * .16, .004 * o / .016)) for o in (-.017, -.010, 0, .010, .017)] for p in pts]
        T.add("collar-t-cloth", [v for r in G for v in r], T.outward([(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(11) for j in range(4)], [v for r in G for v in r], (0, .1, 1.2)), [(j * .009, i * .025) for i in range(12) for j in range(5)], "body", .004)
    # เสื้อกั๊กช่าง ผ่าหน้า ไม่มีแขน
    vm = (Z > waist - .035) & (hd < .30) & ((nk > .098 - .02 * (Y > 0)) | low) & (T.arm < .16) & (np.abs(X) < .176) & ~((T.N[:, 1] < 0) & (np.abs(X) < np.interp(Z, [.95, 1.2, 1.36, 1.44], [.042, .046, .052, .075])))
    T.region("vest-a-cloth", vm, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.026, .021, .015, .011])), 9, lambda p: fold_t(p) * .8, .007)
    # สายสะพายข้องปลา
    L = []
    for i in range(25):
        a = i / 24 * 2 * math.pi
        x, z = .155 * math.cos(a) * -1, None
        t = (1 - math.cos(a)) / 2                          # 0 = บ่าขวา 1 = สะโพกซ้าย
        side = -1 if a < math.pi else 1
        x, z = -.095 + .235 * t, 1.44 - (1.44 - waist - .03) * t ** 1.05
        if .06 < t < .97:
            h = T.bt.ray_cast(Vector((x, side * .4, z)), Vector((0, -side, 0)))
            y = (h[0].y if h[0] else side * .06) + side * .010
        elif t <= .06:
            h = T.bt.ray_cast(Vector((x, .012, 1.7)), Vector((0, 0, -1)))
            y, z = .012, (h[0].z if h[0] else 1.45) + .009
        else:
            h = T.bt.ray_cast(Vector((.5, 0, z)), Vector((-1, 0, 0)))
            x, y = (h[0].x if h[0] else .14) + .010, 0
        L.append(Vector((x, y, z)))
    L[-1] = L[0].copy()
    for _ in range(2):
        L = [L[0]] + [(L[i - 1] + L[i] * 2 + L[i + 1]) / 4 for i in range(1, 24)] + [L[-1]]
    T.cord("strap-f-straw", L, .0065, "body", 6)
    # ผ้าคาดเอวและชายพก
    G, _ = T.tube(T.bt, [body_c(waist - .045 + i * .0095) for i in range(12)], [axz] * 12, lambda i, a: .034 + .009 * math.sin(math.pi * i / 11) + .0042 * math.sin(i * 1.9 + math.sin(a * 2) * 1.5) , 48, .4)
    T.grid("sash-w-cloth", G, "hips", .008)
    R, f, r = T.ring(T.bt, body_c(waist), axz)
    yf = -(R[0] + .050)
    T.ell("sash-w-cloth", (.030, yf - .004, waist + .004), (.034, .022, .027), "hips")
    for s, L, x0 in ((1, .30, .045), (-1, .24, .018)):
        G = []
        for i in range(10):
            t = i / 9
            w = .026 + .022 * t
            G.append([Vector((x0 + s * .020 * t + w * (j / 5 - 1), yf - .006 - .010 * math.sin(t * 3) - .006 * math.cos(j * 1.9 + s) - .018 * t, waist - .005 - L * t)) for j in range(11)])
        T.grid("sash-w-cloth", G[::-1], lambda p, w, ix: np.eye(len(w))[ix["hips"]] * float(np.clip((p.z - .92) / .08, 0, 1)) + np.eye(len(w))[ix["capeF"]] * float(1 - np.clip((p.z - .92) / .08, 0, 1)), .003)
    # เข็มขัดหัวทอง
    G, _ = T.tube(T.bt, [body_c(waist - .012 + d) for d in (-.019, -.016, 0, .016, .019)], [axz] * 5, lambda i, a: (.044, .050, .051, .050, .044)[i], 40, .4)
    T.grid("belt-t-metal", G, "hips", .004)
    T.lathe("belt-t-metal", [(.001, .012), (.014, .010), (.018, .004), (.030, .006), (.034, .001), (.036, -.006)][::-1], (0, 0, 0), bind="hips")
    o = T.out[-1]
    o["V"] = [Vector((v.x, yf - .010 - v.z, waist - .012 + v.y * -1)) for v in o["V"]]
    o["F"] = T.outward(o["F"], o["V"], (0, 0, waist))
    # ผ้าขาวม้าพาดบ่า
    def drape(tag, x0, x1, za, zb, w, off, mat="cloth"):
        pts = []
        for side in (-1, 1):
            L = []
            for i in range(11):
                t = i / 10
                z = (za if side < 0 else zb) + (1.405 - (za if side < 0 else zb)) * t
                x = x1 + (x0 - x1) * t if side > 0 else x1 + (x0 - x1) * t
                h = T.bt.ray_cast(Vector((x, side * .4, z)), Vector((0, -side, 0)))
                y = h[0].y if h[0] else side * .1
                L.append(Vector((x, y + side * off, z)))
            pts += L if side < 0 else L[::-1]
            if side < 0:
                h = T.bt.ray_cast(Vector((x0, .012, 1.7)), Vector((0, 0, -1)))
                pts.append(Vector((x0, .012, (h[0].z if h[0] else 1.45) + off)))
        for _ in range(2):
            pts = [pts[0]] + [(pts[i - 1] + pts[i] * 2 + pts[i + 1]) / 4 for i in range(1, len(pts) - 1)] + [pts[-1]]
        G = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            n = Vector((0, -1, 0)) if i < 9 else Vector((0, 1, 0)) if i > 13 else Vector((0, -math.cos((i - 9) / 4 * math.pi), .8)).normalized()
            s = t.cross(n).normalized()
            row = []
            for j in range(11):
                a = (j / 10 * 2 - 1)
                q = p + s * (a * w)
                h = T.bt.find_nearest(q)
                v = q + n * (.005 * math.cos(j * 2.3 + i * .15))
                if h[0] is not None and (v - h[0]).dot(h[1]) < off * .7:
                    v += h[1] * (off * .7 - (v - h[0]).dot(h[1]))
                row.append(v)
            G.append(row)
        T.grid(f"{tag}-w-{mat}", G, "body", .004)
    drape("scarf", .098, .085, 1.06, 1.10, .048, .016)

    # ---- เกราะ ----
    cm = (Z > waist - .01) & (hd < .12) & ((nk > .098) | low) & (T.arm < .30) & (Z < 1.425) & (np.abs(X) < .172)
    T.region("cuir-a-leather", cm, lambda p: .030, 12, None, .010)
    def lames(tag, mat, n, z0, z1, lift, slot="a", o0=.034):
        for i in range(n):
            a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n + .010
            G, _ = T.tube(T.bt, [body_c(a), body_c(a + .004), body_c((a + b) / 2), body_c(b)], [axz] * 4, lambda k, th: o0 + (lift, lift + .003, lift * .6, -.002)[k], 40, .4, sm_=4)
            T.grid(f"{tag}-{slot}-{mat}", G, "body", .004)
            for th in [2 * math.pi * (j + .5 * (i % 2)) / 10 for j in range(10)]:
                R, f, r = T.ring(T.bt, body_c((a + b) / 2 - .008), axz, 40, sm_=4)
                k = R[int(th / (2 * math.pi) * 40) % 40] + o0 + lift * .8
                T.ell(f"{tag}-t-metal", Vector(body_c((a + b) / 2 - .008)) + (f * math.cos(th) + r * math.sin(th)) * k, (.0055, .0055, .0055), "body", seg=4)
    lames("lameL", "leather", 5, waist + .015, 1.245, .009)
    lames("lameM", "metal", 6, waist + .015, 1.25, .010)
    T.region("mail-a-mail", tm & ((nk > .090) | low), lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.026, .022, .018, .014])), 9, None, .006)
    G, _ = T.tube(T.bt, [body_c(z) for z in (waist - .02, .95, .88, .80)], [axz] * 4, lambda i, a: (.040, .058, .074, .088)[i], 48, .4)
    T.grid("mailH-a-mail", G[::-1], skirt_bind, .006)
    T.region("plate-a-metal", cm & (Z > 1.215), lambda p: .038 + .010 * math.exp(-((abs(p[0]) - .075) / .05) ** 2 - ((p[2] - 1.29) / .05) ** 2) * (p[1] < 0), 12, None, .010)
    T.region("scale-a-scale", tm & ((nk > .092) | low) & ((T.arm < .35) | (at < .34)), lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.032, .028, .026, .018])), 10, None, .008)
    G, _ = T.tube(T.bt, [body_c(z) for z in (waist - .02, .95, .86, .74, .66)], [axz] * 5, lambda i, a: (.044, .064, .082, .096, .104)[i], 48, .4)
    T.grid("scaleH-a-scale", G[::-1], skirt_bind, .008)
    # กรองศอ: แผ่นอกโค้งรอบคอสามชั้น
    for k, (r0, r1, lift, slot, mat) in enumerate(((.072, .150, .040, "t", "gold"), (.070, .112, .046, "a", "metal"))):
        m = (nk > r0) & (nk < r1) & (Z > 1.30) & (hd < .8) & (T.arm < .55)
        T.region(f"gorget-{slot}-{mat}", m, lambda p, l=lift: l, 9, None, .008)
    for i, (x, z, r) in enumerate(((0, 1.300, .026), (0, 1.262, .013), (.040, 1.315, .013), (-.040, 1.315, .013))):
        h = T.bt.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0)))
        T.ell("gorget-t-gold", (x, h[0].y - .050, z), (r, .010, r * 1.25), "chest")
    # กระโปรงเกราะ สี่ถึงแปดแผ่นซ้อน
    def tasset(tag, z1, mat, npan, slot="p", quilt=0):
        for i in range(npan):
            a0 = 2 * math.pi * i / npan - math.pi / npan * 1.10
            a1 = a0 + 2 * math.pi / npan * 1.10
            zs = np.linspace(waist - .03, z1, 9)
            G, _ = T.tube(T.bt, [body_c(max(z, .80)) for z in zs], [axz] * 9, lambda k, a: .040 + .020 * k / 8 + (.008 if i % 2 else 0) + (.004 * abs(math.sin(k * 2.0) * math.sin(a * 16)) if quilt else 0), 48, .4, a0, a1, 10)
            for k, z in enumerate(zs):
                for v in G[k]:
                    v.z = z
            G = G[::-1]
            T.grid(f"{tag}-{slot}-{mat}", G, skirt_bind, .006)
            row = G[0]
            c = Vector((0, 0, row[0].z))
            E = [[v + (v - c).normalized() * o + Vector((0, 0, d)) for v in row] for d, o in ((-.003, .001), (-.003, .006), (.011, .006), (.014, .001))]
            T.grid(f"{tag}-t-metal", E, skirt_bind)
    tasset("quilt", .60, "cloth", 6, quilt=1)
    tasset("tasL", .62, "leather", 6)
    tasset("tasM", .60, "brocade", 6)
    tasset("robe", .30, "brocade", 4)

    # ---- ไหล่ แขน แข้ง ----
    for s, q in ((1, "L"), (-1, "R")):
        A, B = Vector(J["arm" + q]), Vector(J["fore" + q])
        d = (B - A).normalized()
        for tag, n, mat, slots in (("shoL", 2, "leather", "aa"), ("shoM", 4, "metal", "aaaa"), ("shoS", 4, "scale", "aaaa")):
            for i in range(n):
                t0 = -.046 + i * .034
                cs = [A + d * (t0 + x) for x in ((.0, .018, .040, .052) if i else (-.020, .008, .036, .052))]
                of = lambda k, a, i=i: .020 + i * .002 + (-.030 if i == 0 and k == 0 else -.004 if k == 0 else 0) + (0, .002, .004, .006)[k]
                G, _ = T.tube(T.ba[q], cs, [d] * 4, of, 36, .2, s * math.pi / 2 - 1.75, s * math.pi / 2 + 1.75, 16, 4)
                G = G[::-1]
                bd = [("arm" + q, .62), ("chest", .38)] if i < 2 else [("arm" + q, .85), ("chest", .15)]
                T.grid(f"{tag}-a-{mat}", G, bd, .006)
                row = G[0]
                c = cs[-1]
                E = [[v + (v - c).normalized() * o - d * x for v in row] for x, o in ((-.003, .000), (-.003, .006), (.006, .007), (.010, .001))]
                T.grid(f"{tag}-t-metal", E, bd)
        T.ell("shoWing-t-gold", A + Vector((s * .062, 0, .072)), (.012, .052, .042), [("arm" + q, .5), ("chest", .5)])
        T.cord("shoWing-t-gold", [A + Vector((s * (.050 + .055 * t), .012 * math.sin(t * 3), .060 + .085 * t ** 1.4)) for t in [i / 6 for i in range(7)]], [.020, .024, .022, .017, .012, .007, .001], [("arm" + q, .5), ("chest", .5)])
        F_, H_ = Vector(J["fore" + q]), Vector(J["hand" + q])
        d = (H_ - F_).normalized()
        L = (H_ - F_).length
        ts = [.18, .20, .30, .45, .62, .80, .92, .935]
        for tag, mat, o in (("braL", "leather", .009), ("braM", "metal", .011), ("braS", "scale", .011)):
            G, _ = T.tube(T.ba[q], [F_ + d * L * t for t in ts], [d] * 8, lambda k, a: o + (.002, .004, .001, 0, 0, 0, .002, 0)[k], 24, .15)
            T.grid(f"{tag}-a-{mat}", G, "body", .004)
            for t in (.20, .90):
                G, _ = T.tube(T.ba[q], [F_ + d * (L * t + x) for x in (-.007, -.005, .005, .007)], [d] * 4, lambda k, a: o + (.002, .007, .007, .002)[k], 24, .15)
                T.grid(f"{tag}-t-metal", G, "body")
        G, _ = T.tube(T.ba[q], [F_ + d * L * (.25 + .72 * i / 17) for i in range(18)], [d] * 18, lambda k, a: .006 + .0035 * abs(math.sin((k / 17 * 5.0 + a / (2 * math.pi)) * math.pi)), 20, .15)
        T.grid("wrapA-w-cloth", G, "body", .003)
        # แข้ง
        K, N_ = Vector(J["shin" + q]), Vector(J["foot" + q])
        d = (N_ - K).normalized()
        L = (N_ - K).length
        ts = [.10, .12, .25, .42, .60, .78, .93, .95]
        for tag, mat, o in (("greL", "leather", .011), ("greM", "metal", .013), ("greS", "scale", .013)):
            G, _ = T.tube(T.bl[q], [K + d * L * t for t in ts], [d] * 8, lambda k, a: o + (.003, .006, .002, 0, 0, 0, .004, .002)[k] + (.006 * max(0, math.cos(a)) ** 6), 26, .2)
            T.grid(f"{tag}-a-{mat}", G, "body", .005)
            for t in (.115, .92):
                G, _ = T.tube(T.bl[q], [K + d * (L * t + x) for x in (-.008, -.006, .006, .008)], [d] * 4, lambda k, a: o + (.004, .012, .012, .004)[k], 26, .2)
                T.grid(f"{tag}-t-metal", G, "body")
            h = T.bl[q].ray_cast(K + Vector((0, -.3, .012)), Vector((0, 1, 0)))
            T.ell(f"{tag}-t-metal", h[0] + Vector((0, .004, 0)), (.047, .034, .055), [("shin" + q, .6), ("thigh" + q, .4)], seg=14)
        G, _ = T.tube(T.bl[q], [K + d * L * (.16 + .80 * i / 19) for i in range(20)], [d] * 20, lambda k, a: .007 + .0042 * abs(math.sin((k / 19 * 6.0 + a / (2 * math.pi)) * math.pi)), 22, .2)
        T.grid("wrapL-w-cloth", G, "body", .003)
        # รองเท้าสาน
        ft = [i for i in range(len(P)) if W[i, ix["foot" + q]] > .6 and Z[i] < .03]
        c = P[ft].mean(0)
        R = []
        for j in range(28):
            a = 2 * math.pi * j / 28
            u = np.array([math.sin(a), -math.cos(a)])
            v = (P[ft][:, :2] - c[:2]) @ u
            R.append((c[0] + u[0] * (v.max() + .006), c[1] + u[1] * (v.max() + .006)))
        for (z0, z1) in ((-.012, .006),):
            V = [Vector((x, y, z)) for z in (z0, z1) for x, y in R] + [Vector((c[0], c[1], z0)), Vector((c[0], c[1], z1))]
            F = [(j, (j + 1) % 28, 28 + (j + 1) % 28, 28 + j) for j in range(28)] + [((j + 1) % 28, j, 56) for j in range(28)] + [(28 + j, 28 + (j + 1) % 28, 57) for j in range(28)]
            T.add("sandal-f-leather", V, T.outward(F, V, (c[0], c[1], 0)), [(v.x, v.y) for v in V], "foot" + q)
        for y0, w in ((c[1] - .055, .014), (c[1] + .010, .012)):
            pts = []
            for j in range(13):
                a = -1.45 + 2.9 * j / 12
                h = T.bl[q].ray_cast(Vector((c[0] + math.sin(a) * .2, y0, max(.02, .03 + math.cos(a) * .2))), Vector((-math.sin(a), 0, -math.cos(a) + .02)).normalized())
                if h[0]:
                    pts.append(h[0] + Vector((math.sin(a), 0, math.cos(a))) * .004)
            if len(pts) > 4:
                T.grid("sandal-f-leather", [[p + Vector((0, o, 0)) for p in pts] for o in (-w, w)], "foot" + q, .003)

    # ---- ศีรษะ ----
    hc = D["headc"]
    hx, hy = max(np.abs(X[hd > .9])[Z[hd > .9] > nz + .06]), .0
    q = P[(hd > .9) & (Z > nz + .055)]
    hy = (q[:, 1].max() - q[:, 1].min()) / 2
    cy = (q[:, 1].max() + q[:, 1].min()) / 2
    zt = P[:, 2].max()
    rx, ry = hx + .010, hy + .010
    zb = nz + .071                                         # ขอบหมวกเหนือคิ้ว
    # ผมสั้นทรงมหาดไทย + ผมมวย
    cap = (hd > .9) & (Z > np.interp(np.arctan2(np.abs(X), -(Y - cy)), [0, .55, .85, 1.15, 1.4, 1.62, 1.9, 2.3, 3.15], np.array([.092, .088, .076, .056, .046, .046, .034, .012, .0])) + nz)
    T.region("haircrop-h-hair", cap, lambda p: .004 + .011 * float(np.clip((p[2] - nz - .075) / .05, 0, 1)), 3, lambda p: .0035 * (mnoise.noise(Vector(p) * 95) + .6 * mnoise.noise(Vector(p) * 210)), .004, keep=.002)
    cap2 = (hd > .9) & (Z > np.interp(np.arctan2(np.abs(X), -(Y - cy)), [0, .55, .85, 1.15, 1.4, 1.62, 1.9, 2.3, 3.15], np.array([.090, .086, .074, .050, .036, .036, .000, -.036, -.050])) + nz)
    T.region("hairlong-h-hair", cap2, lambda p: .010, 5, lambda p: .0028 * math.sin(math.atan2(p[0], p[2] - zt + .02) * 38), .004, keep=.004)
    # ผมจุกเด็กวัด
    T.region("topknot-h-hair", (hd > .9) & (np.hypot(X, Y - cy - .012) < .052) & (Z > zt - .045), lambda p: .006, 4, lambda p: .002 * math.sin(math.atan2(p[0], p[1] - cy) * 22), .004, keep=.003)
    T.ell("topknot-h-hair", (0, cy + .010, zt + .034), (.034, .034, .036), "head", seg=14)
    T.lathe("topknot-w-cloth", [(.018, .000), (.026, .002), (.027, .010), (.019, .013)], (0, cy + .010, zt + .002))
    for s_ in (1, -1):
        T.grid("topknot-w-cloth", [[Vector((s_ * (.02 + .03 * t) + (j / 3 - .5) * .016, cy + .038 + .030 * t, zt + .010 - .055 * t)) for j in range(4)] for t in (0, .33, .66, 1)][::-1], "head", .002)
    T.ell("hairbun-h-hair", (0, cy + .045, zt + .026), (.032, .034, .034), "head", seg=14)
    T.lathe("hairbun-t-gold", [(.020, -.006), (.028, -.003), (.028, .005), (.020, .008)], (0, cy + .040, zt + .004))
    # ผ้าโพกหัว
    cs = [(0, cy, zb - .006 + i * .0068) for i in range(9)]
    G, _ = T.tube(T.bh, cs, [axz] * 9, lambda i, a: .008 + .006 * math.sin(math.pi * i / 8) + .003 * math.sin(i * 2.1 + a * 3), 40, .25)
    T.grid("headband-w-cloth", G, "head", .004)
    T.ell("headband-w-cloth", (0, cy + hy + .022, zb + .020), (.024, .017, .019), "head")
    for s, L in ((1, .13), (-1, .16)):
        T.grid("headband-w-cloth", [[Vector((s * (.010 + .024 * t) + (j / 4 - .5) * (.030 + .012 * t), cy + hy + .024 + .018 * t + .004 * math.cos(j * 2), zb + .012 - L * t)) for j in range(5)] for t in [i / 6 for i in range(7)]][::-1], "head", .002)
    # หมวก: เปลือกรี ตามกะโหลก
    dome = lambda H, e=1.0: [(1.0 * e, 0), (1.01 * e, .012), (.985 * e, .035), (.90 * e, .062), (.74 * e, .085), (.50 * e, H * .80), (.26 * e, H * .95), (.10 * e, H)]
    def helm(tag, mat, brim, H, spire, trim="metal", droop=.018):
        c = (0, cy, zb)
        R = rx
        T.lathe(f"{tag}-a-{mat}", [(R * r, z) for r, z in dome(H)], c, 1, ry / rx)
        if brim:
            T.lathe(f"{tag}-a-{mat}", [(R + brim, -droop - .003), (R + brim, -droop), (R + brim * .55, -droop * .35), (R * .99, .005), (R * .97, .004)], c, 1, (ry + brim) / (rx + brim))
            T.lathe(f"{tag}-t-{trim}", [(R + brim - .006, -droop - .005), (R + brim + .004, -droop - .004), (R + brim + .004, -droop + .003), (R + brim - .007, -droop + .003)], c, 1, (ry + brim) / (rx + brim))
        for z0, w in ((.002, .010), (.050, .005)):
            e = np.interp(z0, [0, .012, .035, .062], [1, 1.01, .985, .90])
            T.lathe(f"{tag}-t-{trim}", [(R * e - .001, z0 - .001), (R * e + .005, z0), (R * e + .005, z0 + w), (R * np.interp(z0 + w, [0, .012, .035, .062], [1, 1.01, .985, .90]) - .001, z0 + w + .001)], c, 1, ry / rx)
        for a in [2 * math.pi * i / 8 for i in range(8)]:   # สันครีบ
            T.cord(f"{tag}-t-{trim}", [Vector((math.sin(a) * R * r, cy - math.cos(a) * R * r * ry / rx, zb + z)) * 1.0 for r, z in dome(H)[2:]], .0032, "head", 5)
        z = H
        T.lathe(f"{tag}-t-{trim}", [(R * .30, z * .93), (R * .30, z), (R * .20, z + .010), (.012, z + .018), (.018, z + .028), (.011, z + .038), (.0085, z + .044), (.0125, z + .052), (.006, z + .062), (.0045, z + .062 + spire * .5), (.0005, z + .062 + spire)], c)
        for i in range(5):                                  # กระจังหน้า
            a = (i - 2) * .30
            h = (.046, .034, .024)[abs(i - 2)]
            p = Vector((math.sin(a) * (R + .006), cy - math.cos(a) * (ry + .006), zb + .010 + h * .55))
            T.ell(f"{tag}-t-gold", p, (.0125, .006, h * .62), "head", rot=-.12)
    helm("helmL", "leather", .044, .118, .012, droop=.026)
    helm("helmI", "metal", .040, .122, .022)
    helm("helmB", "metal", .046, .126, .034, droop=.022)
    helm("helmG", "metal", .026, .140, .075, "gold", .012)
    for tag, mat in (("neckC", "cloth"), ("neckS", "scale")):
        G = []
        for i in range(6):
            t = i / 5
            G.append([Vector((math.sin(a) * (rx + .004 + .030 * t), cy - math.cos(a) * (ry + .004 + .018 * t), zb + .004 - .150 * t)) for a in [1.42 + (2 * math.pi - 2.84) * j / 24 for j in range(25)]])
        T.grid(f"{tag}-{'u' if mat == 'cloth' else 'a'}-{mat}", G[::-1], "head", .006)
    T.lathe("farmhat-f-straw", [(.205, -.052), (.203, -.046), (.150, -.012), (.100, .040), (.066, .072), (.050, .084), (.001, .090)], (0, cy, zb + .035), 1, 1.02)
    T.lathe("farmhat-f-straw", [(.001, .078), (.060, .066), (.150, -.020), (.203, -.050)], (0, cy, zb + .035), 1, 1.02)
    # จีวร
    mm = (Z > .90) & (hd < .10) & ((nk > .085) | low) & (T.arm < .25) & ~((X < -.02) & (Z > 1.30 - (X + .02) * .2))
    T.region("monk-r-cloth", mm, lambda p: .026, 12, lambda p: .005 * math.sin((p[0] * .8 + p[2]) * 62) + .003 * math.sin(p[2] * 90 - p[0] * 40), .007)
    G, _ = T.tube(T.bt, [body_c(z) for z in np.linspace(1.03, .16, 14)], [axz] * 14, lambda i, a: .038 + .034 * min(1, i / 9) + .007 * math.sin(a * 9 + i * .25) * min(1, i / 4), 54, .4, sm_=9)
    for i, z in enumerate(np.linspace(1.03, .16, 14)):
        for v in G[i]:
            v.z = z
    T.grid("monk-r-cloth", G[::-1], skirt_bind, .007)
    drape("monkband", .100, .075, .98, 1.02, .070, .030)
    # ผ้ากันเปื้อนช่าง
    G = []
    for i in range(12):
        z = 1.33 - .76 * i / 11
        R, f, r = T.ring(T.bt, body_c(max(z, .82)), axz)
        w = np.interp(z, [.57, 1.0, 1.2, 1.33], [.17, .16, .12, .085])
        G.append([Vector((w * (j / 5 - 1), -(R[0] + .040 + (.012 if z < .95 else 0)) + .55 * (w * (j / 5 - 1)) ** 2 / .16, z)) for j in range(11)])
    T.grid("apron-f-leather", G[::-1], lambda p, w, ix: skirt_bind(p, w, ix) if p.z < .98 else w, .005)
    return T


def tailor_female(D):
    T = Tailor(D, "female")
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz = D["nose"][2]
    hd = W[:, ix["head"]]
    X, Y, Z = P.T
    axz = (0, 0, 1)
    waist = J["hips"][2] + .085
    k = 1.58 / 1.70
    body_c = lambda z: (0, .006, z)
    ch = J["chest"][2]
    m = (Z > waist - .02) & (T.arm < .30) & (Z < ch + .125 + .0 * X)
    T.region("fbod-a-cloth", m, lambda p: .010, 12, lambda p: .0026 * math.sin((p[0] * .7 + p[2]) * 74), .006)
    # สไบเฉียง
    pts = []
    for i in range(27):
        t = i / 26
        if t < .5:
            u = t / .5
            x, z, side = -.135 + .225 * u, (ch - .06) + (1.315 * k + .065 - ch + .06) * u, -1
        else:
            u = (t - .5) / .5
            x, z, side = .090 - .10 * u, (1.315 * k + .065) - .50 * u, 1
        h = T.bt.ray_cast(Vector((x, side * .4, z)), Vector((0, -side, 0)))
        pts.append(Vector((x, (h[0].y if h[0] else side * .03) + side * .020, z)))
    for _ in range(4):
        pts = [pts[0]] + [(pts[i - 1] + pts[i] * 2 + pts[i + 1]) / 4 for i in range(1, 26)] + [pts[-1]]
    G = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, 26)] - pts[max(i - 1, 0)]).normalized()
        a = np.clip((i - 10) / 6, 0, 1) * math.pi
        n = Vector((0, -math.cos(a), math.sin(a)))
        s = t.cross(n).normalized()
        row = []
        for j in range(13):
            q = p + s * ((j / 6 - 1) * .062) + n * (.004 * math.cos(j * 2.1))
            h = T.bt.find_nearest(q)
            if h[0] is not None and (q - h[0]).dot(h[1]) < .016:
                q = q + h[1] * (.016 - (q - h[0]).dot(h[1]))
            row.append(q)
        G.append(row)
    T.grid("fsabai-w-cloth", G, "body", .004)
    zs = np.linspace(waist + .012, .075, 18)
    G, _ = T.tube(T.bt, [body_c(z) for z in zs], [axz] * 18, lambda i, a: .014 + .012 * min(1, i / 4) + .022 * max(0, i - 7) / 10 + .0045 * math.sin(a * 10 + i * .2) * min(1, i / 5) + .020 * math.exp(-((a if a < math.pi else a - 2 * math.pi) / .25) ** 2) * min(1, i / 3) * .5, 54, .4, sm_=9)
    for i, z in enumerate(zs):
        for v in G[i]:
            v.z = z
    T.grid("fskirt-p-brocade", G[::-1], skirt_bind, .006)
    # โจงกระเบนหญิง ผ้าพื้นเมือง ยาวใต้เข่า
    cut = .40
    zz, ov = [cut, .43, .50, .62, .76, .88, waist], [.006, .012, .030, .036, .030, .018, .010]
    def ffold(p):
        a = math.atan2(p[0] - math.copysign(.09, p[0]), -p[1])
        t = np.clip((waist - p[2]) / .06, 0, 1) * np.clip((p[2] - cut + .02) / .05, 0, 1)
        return t * (.0048 * math.sin(a * 11 + p[2] * 8) + .0034 * math.sin(a * 6 - p[2] * 24 + 1.3))
    T.region("fpant-p-brocade", (Z < waist + .012) & (Z > cut) & (T.arm < .02), lambda p: float(np.interp(p[2], zz, ov)), 10, ffold, .007, cyl=lambda p: (math.atan2(p[0] - math.copysign(.09, p[0]), -p[1]) * .11, p[2]))
    G = []
    for i, (z, side, o) in enumerate([(waist + .010, -1, .028), (waist - .03, -1, .030), (.88, -1, .034), (.82, -1, .040), (.775, -1, .040), (.735, -.62, 0), (.72, 0, 0), (.735, .62, 0), (.785, 1, .036), (.84, 1, .034), (.89, 1, .030), (waist + .012, 1, .026)]):
        if o:
            R, f, r = T.ring(T.bt, body_c(z), axz)
            y0 = body_c(z)[1] + side * ((R[0] if side < 0 else R[24]) + o)
        else:
            y0 = side * .13
        w = np.interp(i, [0, 3, 6, 9, 11], [.050, .046, .030, .040, .046])
        G.append([Vector(((j / 16 * 2 - 1) * w, y0 + side * .007 * math.cos(j * math.pi * .75) + (.010 * (j / 8 - 1) ** 2 * -side), z)) for j in range(17)])
    T.grid("fpant-p-brocade", G, "hips", .004)
    G, _ = T.tube(T.bt, [body_c(waist - .040 + i * .0088) for i in range(11)], [axz] * 11, lambda i, a: .036 + .008 * math.sin(math.pi * i / 10) + .004 * math.sin(i * 1.9 + math.sin(a * 2) * 1.5), 48, .4)
    T.grid("fwrap-s-cloth", G, "hips", .007)
    R, f, r = T.ring(T.bt, body_c(waist), axz)
    T.ell("fwrap-s-cloth", (.03, .006 - R[0] - .046, waist + .004), (.030, .020, .024), "hips")
    G, _ = T.tube(T.bt, [body_c(waist - .020 + i * .008) for i in range(6)], [axz] * 6, lambda i, a: .022 + .005 * math.sin(i * 2), 44, .4)
    T.grid("fsash-t-metal", G, "hips", .004)
    q = P[(hd > .9) & (Z > nz + .05)]
    cy, hy, zt = (q[:, 1].max() + q[:, 1].min()) / 2, (q[:, 1].max() - q[:, 1].min()) / 2, Z.max()
    cap2 = (hd > .9) & (Z > np.interp(np.arctan2(np.abs(X), -(Y - cy)), [0, .55, .85, 1.15, 1.4, 1.62, 1.9, 2.3, 3.15], np.array([.082, .078, .066, .044, .030, .030, -.004, -.036, -.050])) + nz)
    # ผมม้าหน้า ประบ่า
    tha = np.arctan2(np.abs(X), -(Y - cy))
    bob = (hd > .55) & (Z > np.interp(tha, [0, .62, .80, .95, 1.3, 1.8, 3.15], np.array([.052, .050, .040, -.030, -.068, -.082, -.090])) + nz)
    T.region("fbob-h-hair", bob, lambda p: .012 + .012 * float(np.clip((nz + .03 - p[2]) / .06, 0, 1)) + .006 * float(np.clip((p[2] - nz - .06) / .06, 0, 1)), 6, lambda p: .0026 * math.sin(math.atan2(p[0], -(p[1] - cy)) * 34), .007, keep=.006)
    T.region("fhair-h-hair", cap2, lambda p: .013 + .008 * float(np.clip((p[2] - nz - .06) / .06, 0, 1)), 5, lambda p: .0026 * math.sin(math.atan2(p[0], p[2] - zt + .03) * 40), .005, keep=.005)
    T.ell("fhair-h-hair", (0, cy + hy + .022, zt - .050), (.042, .036, .040), "head", seg=14)
    T.cord("fhair-t-gold", [(-.075, cy + hy + .030, zt - .035), (0, cy + hy + .034, zt - .048), (.075, cy + hy + .030, zt - .062)], [.003, .0035, .006], "head", 6)
    for s in (-1, 1):
        e = P[(hd > .9) & (X * s > np.abs(X[hd > .9]).max() - .012)]
        T.ell("fhair-t-gold", (s * abs(e[:, 0].mean()), e[:, 1].mean() - .004, e[:, 2].min() - .008), (.006, .006, .009), "head", seg=8)
    return T
