# char_wear_du.py : ชาวหมู่บ้านฮอลันดา พ่อค้าเสื้อโค้ตยาว (m*) หมวกเบเรต์เด็กชาย และคอเสื้อกับโบหมวกเด็กหญิง (g*)
LOWER |= {'mcoatt', 'mbag'}


def dutch_male(T, D):
    J, W, P, ix = T.J, T.W, T.P, T.ix
    nz, hz = D["nose"][2], J["head"][2]
    X, Y, Z, hd, at, foreH, nk = _masks(D, T)
    waist = J["hips"][2] + .085
    bc = lambda z: (0, float(np.interp(z, [.6, .95, 1.2, 1.4], [.0, .0, .005, .012])), z)
    q = P[(hd > .9) & (Z > nz + .055)]
    cy = (q[:, 1].max() + q[:, 1].min()) / 2
    fold = lambda p: (.0030 * math.sin(math.atan2(p[0], -p[1]) * 7 + p[2] * 22) + .0022 * math.sin(p[2] * 44 + p[0] * 20)) * float(np.interp(p[2], [1.0, 1.1, 1.3, 1.42], [1, 1, .6, .2]))
    front = lambda x, z, o: (lambda h: Vector((x, (h[0].y if h[0] else -.10) - o, z)))(T.bt.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))))
    op = lambda z: np.interp(z, [.95, 1.1, 1.3, 1.44], [.066, .056, .052, .070])
    m = (Z > waist - .05) & (hd < .30) & ~((Z > hz - .050) & (nk < .086)) & (foreH < .02) & ((T.arm < .35) | (at < .34)) & ~((Y < 0) & (np.abs(X) < op(Z)))
    T.region("mcoat-a-cloth", m, lambda p: float(np.interp(p[2], [.95, 1.1, 1.3, 1.45], [.052, .044, .032, .022])), 9, fold, .008)
    zs = [waist + .006, waist - .03, .95, .88, .80, .72, .64, .58]
    a0 = .40
    G, _ = T.tube(T.bt, [bc(max(z, .80)) for z in zs], [AXZ] * 8, lambda i, a: (.052, .062, .078, .098, .116, .130, .140, .146)[i] + (.006 + .008 * max(0, -math.cos(a))) * math.sin(a * 6 + .4) * i / 7, 64, .4, a0, 2 * math.pi - a0, 54, 6)
    for i, z in enumerate(zs):
        for v in G[i]:
            v.z = z
    T.grid("mcoatt-a-cloth", G[::-1], skirt_bind, .008)
    for e, s in ((0, 1), (-1, -1)):                            # กระดุมสองแถวกับรังดุม
        for i in range(9):
            z = waist + .02 + i * .046
            if z < hz - .165:
                T.ell("mcoatb-t-metal", front(s * (float(op(z)) + .016), z, .050 - .02 * (z - waist)), (.0095, .006, .0095), "body", 0, 8)
                if s < 0:
                    T.cord("mcoat-a-cloth", [front(s * (float(op(z)) + .030), z, .049 - .02 * (z - waist)), front(s * (float(op(z)) + .062), z, .047 - .02 * (z - waist))], .0026, "body", 4)
        for i in (1, 3):
            T.ell("mcoatb-t-metal", G[i][e] + Vector((s * .014, -.006, 0)), (.0095, .006, .0095), skirt_bind, 0, 8)
    for q_, s in (("L", 1), ("R", -1)):
        _sleeve(T, "mcoats-a-cloth", q_, s, 1.72, .026, .036, .006, 24, bind=_armb(q_))
        B, C = Vector(J["fore" + q_]), Vector(J["hand" + q_])
        d = (C - B).normalized()
        G2, _ = T.tube(T.ba[q_], [B.lerp(C, x) for x in (.34, .35, .52, .70, .72)], [d] * 5, lambda i, a: (.040, .060, .063, .066, .046)[i], 32, .2, sm_=5)
        T.grid("mcoats-a-cloth", G2[::-1], _armb(q_), .004)
        for j in (3, 7, 11):
            for r in (1, 3):
                T.ell("mcoatb-t-metal", G2[r][(j + (16 if s < 0 else 0)) % 32] + Vector((0, 0, .008 if r == 3 else -.008)), (.0085, .0085, .0085), _armb(q_), 0, 7)
        G2, _ = T.tube(T.ba[q_], [B.lerp(C, x) for x in (.66, .74, .86, .98)], [d] * 4, lambda i, a: (.030, .034, .040, .046)[i] + (.0015 + .0045 * i / 3) * math.sin(a * 13 + i), 72, .2, sm_=3)
        T.grid("mlace-w-cloth", G2[::-1], _armb(q_), .002)
    # ถุงเงิน กุญแจ กระเป๋าหนังข้างเอว
    yf = -(T.ring(T.bt, bc(waist), AXZ)[0][0])
    def bag(c, r):
        T.lathe("mbag-f-leather", [(.002, -r * 1.6), (r * .75, -r * 1.45), (r, -r * .8), (r * .8, -r * .15), (r * .38, r * .35), (r * .32, r * .5), (r * .55, r * .85), (r * .3, r * .75)], c, seg=14, bind="hips")
        T.cord("mbag-f-leather", [Vector(c) + Vector((0, 0, r * .5)), Vector((c[0], c[1] + .01, waist - .01))], .003, "hips", 4)
    bag((.045, yf - .085, waist - .085), .026)
    k = Vector((-.085, yf - .078, waist - .060))
    T.cord("mbag-t-metal", [k + Vector((.017 * math.sin(a), 0, .017 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 13)], .0022, "hips", 5)
    for dx in (-.010, .002, .013):
        b = k + Vector((dx, -.003, -.016))
        T.cord("mbag-t-metal", [b, b + Vector((dx * .5, 0, -.050))], .0028, "hips", 5)
        T.grid("mbag-t-metal", [[b + Vector((dx * .5 + x, 0, z)) for x in (0, .012)] for z in (-.050, -.036)], "hips", .003)
    c = Vector((.222, -.045, waist - .115))
    for dx, r in ((0, 1), (.0, .8)):
        T.ell("mbag-f-leather", c + Vector((dx + .012 * (r < 1), -.030 * (1 - r) * 5 + .02, 0)), (.022 * r, .048 * r, .050 * r), "hips", 0, 12)
    # หมวกเบเรต์
    zb = nz + .060
    T.grid("mbaret-a-cloth", [[Vector((math.sin(a) * r * .100 * (1 + .025 * math.sin(a * 8 + r * 3) * (r > 1.02)), cy - .004 - math.cos(a) * r * .114 * (1 + .025 * math.sin(a * 8 + r * 3) * (r > 1.02)), zb + z + .012 * math.sin(a + .6) * (r > 1.02))) for a in [2 * math.pi * j / 56 for j in range(57)]] for r, z in ((1.0, -.012), (1.03, -.010), (1.05, .010), (1.03, .026), (1.14, .030), (1.30, .044), (1.36, .062), (1.26, .084), (1.0, .104), (.6, .118), (.2, .122), (.02, .122))], "head", .004)
    T.ell("mbaret-a-cloth", (0, cy, zb + .124), (.010, .010, .007), "head", 0, 8)


def dutch_female(T, D):
    J, P = T.J, T.P
    nz, hz = D["nose"][2], J["head"][2]
    front = lambda x, z, o: (lambda h: Vector((x, (h[0].y if h[0] else -.10) - o, z)))(T.bt.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))))
    # ตัวเสื้อเด็กหญิง: ทรงตรงอกเรียบ
    waist = J["hips"][2] + .085
    k0 = [o["name"] for o in T.out]
    for o in list(T.out):
        if o["name"] == "ebod-a-cloth":
            V = np.array([tuple(v) for v in o["V"]], float)
            zz = np.linspace(waist, 1.30, 12)
            y0 = np.array([front(0, z, .016).y for z in zz])
            y0 = np.interp(zz, [waist, 1.30], [y0[0], y0[-1]]) * .5 + np.maximum(y0, np.interp(zz, [waist, 1.30], [y0[0], y0[-1]])) * .5
            lim = np.interp(V[:, 2], zz, y0) + 2.6 * V[:, 0] ** 2
            m = (V[:, 2] > waist - .02) & (V[:, 2] < 1.30) & (np.abs(V[:, 0]) < .15) & (V[:, 1] < 0)
            V[m, 1] = np.maximum(V[m, 1], lim[m])
            T.out.append({**o, "name": "gbod-a-cloth", "V": [Vector(v) for v in V] if not isinstance(o["V"], np.ndarray) else V})
    # คอเสื้อระบายสั้นกับโบผูกหมวก (เด็กหญิง)
    _fallcol(T, "gcol-w-cloth", lambda b: float(np.interp(b, [0, .5, 1.2, 3.2], [.120, .112, .085, .080])) * (1 + .03 * math.sin(b * 26)), lambda u: .020 + .010 * min(1, u * 4), gap=.0, th=.004)
    c = front(0, hz - .012, .030)
    for s in (1, -1):
        T.cord("gtie-w-cloth", [Vector((s * .086, -.012, nz - .035)), Vector((s * .066, -.045, nz - .078)), Vector((s * .024, c.y + .012, hz + .002)), c], .0034, "head", 5)
        T.cord("gtie-w-cloth", [c, c + Vector((s * .020, -.007, .012)), c + Vector((s * .034, -.008, .004)), c + Vector((s * .022, -.008, -.008)), c], .0036, "chest", 5)
        T.cord("gtie-w-cloth", [c, c + Vector((s * .010, -.010, -.030)), c + Vector((s * .014, -.012, -.068))], .0034, "chest", 5)
