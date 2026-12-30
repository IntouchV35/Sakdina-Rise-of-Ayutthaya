# char_hands.py : ท่ามือจริง งอทีละข้อ แยกนิ้วทั้งห้า  mode = "fist" กำด้าม, "relax" ปล่อยสบาย
FISTS = {"fist": dict(f=[(40, 88, 58), (45, 92, 60), (50, 92, 60), (56, 88, 56)], sp=(.0, .0, .0, .0)), "relax": dict(f=[(12, 20, 12), (18, 25, 15), (23, 29, 17), (27, 31, 18)], sp=(0, 0, 0, 0))}
# ทิศกระดูกนิ้วโป้งสามท่อนในกรอบมือ (ตามยาว, ฝั่งโป้ง, เข้าฝ่ามือ)
THUMB = {"fist": [(.80, .26, .50), (.74, -.22, .66), (.52, -.80, .22)], "relax": [(.80, .42, .30), (.90, .10, .40), (.92, -.10, .38)]}


def _rot(X, p, ax, th):
    ax = ax / np.linalg.norm(ax)
    r = X - p
    c, s = np.cos(th)[:, None], np.sin(th)[:, None]
    return p + r * c + np.cross(ax, r) * s + ax * (r @ ax)[:, None] * (1 - c)


def _ss(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def _frame(P, W, wrist, tip, side):
    H = np.where(W > .5)[0]
    Q = P[H]
    d = tip - wrist
    d = d / np.linalg.norm(d)
    r = Q - wrist
    s0 = r @ d
    q = Q[(s0 > .06) & (s0 < .13)]
    C = q - q.mean(0)
    _, _, V = np.linalg.svd(C - np.outer(C @ d, d), full_matrices=False)
    wd = V[0] - d * (V[0] @ d)
    wd /= np.linalg.norm(wd)
    n = np.cross(d, wd)
    if n[0] * side > 0:
        n = -n
    u = r @ wd
    if u[np.argmax(np.abs(u) * (s0 < .10))] < 0:
        wd = -wd
    return H, np.stack([d, wd, n])


def _comps(ok, E):
    par = {int(i): int(i) for i in np.where(ok)[0]}

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b in E:
        if ok[a] and ok[b]:
            par[f(int(a))] = f(int(b))
    C = {}
    for i in par:
        C.setdefault(f(i), []).append(i)
    return [np.array(v) for v in C.values() if len(v) > 5]


def hand_pose(P, W, wrist, tip, side, E, mode):
    wrist, tip = np.array(wrist, float), np.array(tip, float)
    H, B = _frame(P, W, wrist, tip, side)
    X = np.full((len(P), 3), -9.0)
    X[H] = (P[H] - wrist) @ B.T                           # กรอบมือ (s, u, h)
    s = X[:, 0]
    # หานิ้วโป้งและสี่นิ้วจากการตัดเมชตามความยาวมือ
    th = None
    for cut in np.arange(.060, .155, .002):
        c = _comps(s > cut, E)
        if len(c) == 2 and th is None:
            c.sort(key=len)
            th = c[0]
            thc = cut
        if th is not None:
            m = s > cut
            m[th] = False
            c = _comps(m, E)
            if len(c) >= 4:
                break
    c = sorted(c, key=lambda v: -X[v, 1].mean())[:4]      # ชี้ กลาง นาง ก้อย
    acc, tot = np.zeros_like(X), np.zeros(len(P))
    own = np.full(len(P), -1)
    uc = []
    for k, v in enumerate(c):
        own[v] = k
        uc.append(X[v][X[v, 0] < cut + .02, 1].mean())
    uc = np.array(uc)
    free = np.ones(len(P), bool)
    free[th] = False
    M = np.exp(-((X[:, 1:2] - uc[None]) / .0065) ** 2) + 1e-9
    M /= M.sum(1, keepdims=True)
    for k in range(4):
        M[own == k] = np.eye(4)[k]
    CL = []
    for k, v in enumerate(c):
        Y = X[v]
        a, b = Y[Y[:, 0] < cut + .012].mean(0), Y[Y[:, 0] > Y[:, 0].max() - .012].mean(0)
        L = np.linalg.norm(b - a) + .012
        e = (b - a) / np.linalg.norm(b - a)
        j1 = a - e * .026
        full = L + .020
        # แกนนิ้วจริงโค้งเล็กน้อย ใช้ศูนย์กลางหน้าตัดตรงข้อ
        mid = lambda t: (lambda q: q.mean(0) if len(q) else j1 + e * t)(Y[np.abs((Y - j1) @ e - t) < .006])
        t2, t3 = full * .47, full * .74
        j2, j3 = mid(t2), mid(t3)
        ax = np.cross(e, [0, 0, 1.0])
        A = np.radians(FISTS[mode]["f"][k])
        t = (X - j1) @ e
        w1, w2, w3 = _ss(-.013, .013, t), _ss(t2 - .007, t2 + .007, t), _ss(t3 - .006, t3 + .006, t)
        Z = _rot(X, j3, ax, A[2] * w3)
        Z = _rot(Z, j2, ax, A[1] * w2)
        Z = _rot(Z, j1, ax, A[0] * w1)
        Z[:, 1] += (uc[1] - uc[k]) * (.20 if mode == 'fist' else .12) * w1     # นิ้วชิดกัน
        acc += Z * M[:, k:k + 1]
        a1 = A[0]
        e1, n1 = _rot(np.array([e]), np.zeros(3), ax, np.array([a1]))[0], _rot(np.array([np.cross(ax / np.linalg.norm(ax), e)]), np.zeros(3), ax, np.array([a1]))[0]
        CL.append(j1 + e1 * max(.018, t2 - .024) + n1 * .0235)
    Y = X.copy()
    m = free & (s > -1)
    Y[m] = acc[m]
    # นิ้วโป้ง
    T_ = X[th]
    tipT = T_[T_[:, 0] > T_[:, 0].max() - .010].mean(0)
    a = T_[T_[:, 0] < thc + .008].mean(0)
    e = tipT - a
    e /= np.linalg.norm(e)
    cmc = np.array([.022, max(.014, a[1] * .45), a[2] * .6])
    e0 = a - cmc
    l0 = np.linalg.norm(e0)
    e0 /= l0
    rest = [e0, e, e]
    Lt = np.linalg.norm(tipT - a) + .006
    jt = [cmc, a - e * .004, a + e * Lt * .47]
    tt = [0, l0 - .004, l0 + Lt * .47]
    p_ = np.where(((X - a) @ e) > 0, l0 + (X - a) @ e, (X - cmc) @ e0)
    line = cmc + np.outer(np.clip((X - cmc) @ e0, 0, l0), e0)
    line = np.where((p_ > l0)[:, None], a + np.outer((X - a) @ e, e), line)
    dist = np.linalg.norm(X - line, axis=1)
    mt = (1 - _ss(.012, .030, dist)) * (own < 0) * (s > -1)
    mt[th] = 1
    Z = X.copy()
    prev = np.eye(3)
    for j in (2, 1, 0):                                    # หมุนจากปลายเข้าหาโคน
        A0, A1 = np.array(rest[j], float), np.array(THUMB[mode][j], float)
        A1 = A1 / np.linalg.norm(A1)
        if j:                                              # ทิศสัมพัทธ์กับท่อนก่อนหน้า
            B0, B1 = np.array(rest[j - 1], float), np.array(THUMB[mode][j - 1], float)
            B1 = B1 / np.linalg.norm(B1)
            q = Vector(B0).rotation_difference(Vector(B1)).inverted()
            A1 = np.array(q @ Vector(A1))
        ax = np.cross(A0, A1)
        an = math.atan2(np.linalg.norm(ax), A0 @ A1)
        wd = (.016, .008, .007)[j]
        if np.linalg.norm(ax) > 1e-6:
            Z = _rot(Z, np.array(jt[j]), ax, an * _ss(tt[j] - wd, tt[j] + wd, p_))
    Y = np.where((s > -1)[:, None], Y * (1 - mt[:, None]) + Z * mt[:, None], Y)
    # เกลี่ยรอยต่อฝ่ามือกับโคนนิ้ว
    near = (s > .015) & (own < 0)
    near[th] = False
    for _ in range(3):
        S_, N_ = np.zeros_like(Y), np.zeros(len(Y))
        np.add.at(S_, E[:, 0], Y[E[:, 1]])
        np.add.at(S_, E[:, 1], Y[E[:, 0]])
        np.add.at(N_, E[:, 0], 1)
        np.add.at(N_, E[:, 1], 1)
        nb = near & (s > .06)
        Y[nb] = Y[nb] * .6 + (S_[nb] / N_[nb][:, None]) * .4
    g = np.mean(CL[:3], 0)                                # จุดกลางด้ามในวงนิ้ว
    q = Y[s > .05]
    q = q[np.abs(q[:, 1] - g[1]) < .030]
    best = (np.min(np.hypot(q[:, 0] - g[0], q[:, 2] - g[2])), g)
    out = P.copy()
    out[H] = wrist + Y[H] @ B
    return out, best, B
