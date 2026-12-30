"""ทวน 8 ยศ รูปทรงไม่ซ้ำกัน กับโล่กลม 9 แบบ (อ้างอิงภาพโล่ห้ายศ และหอกห้าแบบ)"""


def sickle(s, P, W, th, col=STEEL, kind="steel", n=18, off=0):
    """ใบมีดโค้งตามเส้น P=(y,z) กว้าง W (ครึ่ง) หน้าตัดข้าวหลามตัด"""
    P = np.array(P, float)
    m = len(P)
    Q = []
    for i in range(n):
        t = i / (n - 1) * (m - 1)
        a = min(int(t), m - 2)
        f = t - a
        p0, p1, p2, p3 = P[max(a - 1, 0)], P[a], P[a + 1], P[min(a + 2, m - 1)]
        Q.append(.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    Q = np.array(Q)
    T_ = np.gradient(Q, axis=0)
    T_ /= np.linalg.norm(T_, axis=1)[:, None]
    G = []
    for i, (q, t) in enumerate(zip(Q, T_)):
        w = float(np.interp(i / (n - 1) * (len(W) - 1), range(len(W)), W))
        k = th * min(1, w / (max(W) * .45) + .05)
        nn = np.array([-t[1], t[0]])
        G.append([(x * k, q[0] + nn[0] * w * u + off * nn[0], q[1] + nn[1] * w * u + off * nn[1]) for x, u in ((1, 0), (.62, .55), (0, 1), (-.62, .55), (-1, 0), (-.62, -.55), (0, -1), (.62, -.55))])
    closed(s, G, col, kind)
    return Q


def inlay(s, P, r, x, col, n=30):
    """ลายกนกคร่ำทองสองหน้าใบ"""
    for sd in (1, -1):
        s.tube("all", [(sd * x, y, z) for y, z in P], r, col, "gold", "body", 5, .5, sub=2)


def curl(y, z, r, a0, turn, n=11):
    return [(y + r * (1 - .80 * i / (n - 1)) * math.cos(a0 + turn * i / (n - 1)), z + r * (1 - .80 * i / (n - 1)) * math.sin(a0 + turn * i / (n - 1))) for i in range(n)]


def braid2(s, p, L, col, gold, k=1.0):
    """เชือกถักปลายพู่ห้อยข้างด้าม"""
    p = np.array(p, float)
    for ph in (0, 2.1, 4.2):
        s.tube("all", [p + [.012 * math.sin(i * .3) + .0045 * k * math.cos(ph + i * 1.25), -L * i / 16, .018 * math.sin(i / 16 * 1.6) + .0045 * k * math.sin(ph + i * 1.25)] for i in range(17)], .0042 * k, col, "cloth", "body", 5)
    q = p + [.012 * math.sin(4.8), -L, .018 * math.sin(1.6)]
    s.lathe("all", [(.006 * k, .014), (.012 * k, .004), (.012 * k, -.010), (.008 * k, -.016)], q, gold, "metal", "body", 9)
    s.tuft("all", q - [0, .014, 0], L * .42, col, "body", 9, .18)


def ribbon(s, p, L, w, col, gold, n=2):
    """ริบบิ้นผ้าขอบทอง"""
    p = np.array(p, float)
    s.lathe("all", [(.010, .018), (.017, .006), (.017, -.010), (.010, -.020)], p, gold, "gold", "body", 10)
    for k in range(n):
        G = []
        for i in range(13):
            t = i / 12
            c = p + [.010 * math.sin(t * 5 + k * 2), -.012 - L * (1 - .18 * k) * t, .012 + (.075 + .05 * k) * t ** 1.3 + .012 * math.sin(t * 6 + k)]
            ww = w * (.35 + .65 * min(1, t * 2.2))
            G.append([c + [(u * .5) * .3 * ww, 0 if i < 12 else -abs(u) * w * .5, u * ww * .5] for u in (-1, -.72, 0, .72, 1)])
        s.grid("all", G, col, "cloth", "body", .002, out=p + [9, 0, 0])
        for e in (0, 4):
            s.tube("all", [g[e] for g in G], .0022, gold, "gold", "body", 4)


def bands(s, ys, r, col, h=.012, kind="metal"):
    for y in ys:
        rings(s, [(r - .001, y - h), (r + .0035, y - h * .7), (r + .0045, y), (r + .0035, y + h * .7), (r - .001, y + h)], col, kind=kind)


def tooth(s, y, r, h, col, d=1, n=8):
    """กรวยเชิงทองหุ้มด้าม"""
    for i in range(n):
        a = math.tau * i / n
        G = [[((r + .0022 - .001 * t) * math.cos(a + u * (1 - t) * math.pi / n), y + d * h * t, (r + .0022 - .001 * t) * math.sin(a + u * (1 - t) * math.pi / n)) for u in (-1, 0, 1)] for t in (0, .5, .97)]
        s.grid("all", G, col, "gold", "body", 0, out=(0, y, 0))


def w_spear(t):
    s = Prop(f"spear{t}")
    fit = ["#4a4844", "#5b5853", "#a5813f", "#a9803a", "#cf9a42", "#dba645", "#e8b34a", "#f2c155"][t]
    sh = ["#8b7142", "#7a4d2b", "#6b3a22", "#6d1f1a", "#7a1d18", "#1b1614", "#2a1512", "#4e1414"][t]
    R0 = .0145 if t < 5 else .0155
    top = [.98, .98, .98, .98, .96, .93, .92, .90][t]
    if t == 0:                                                  # ไม้ไผ่ข้อปล้อง
        ys = np.linspace(-.92, top, 57)
        nd = (-.62, -.22, .16, .52, .84)
        s.tube("all", [(.003 * math.sin(y * 3), y, 0) for y in ys], [.0138 + .0028 * max(math.exp(-((y - q) / .010) ** 2) for q in nd) for y in ys], sh, "wood", "body", 10)
    else:
        s.tube("all", [(0, -.90 + (top + .90) * i / 12, 0) for i in range(13)], R0, sh, "wood", "body", 12)
    if t == 0:
        rings(s, [(.0140, -.90), (.0175, -.905), (.0175, -.975), (.0004, -.980)], fit)
    elif t < 3:
        rings(s, [(.0145, -.80 if t == 2 else -.85), (.0185, -.86), (.0185, -.955), (.012, -.97), (.0004, -.985)], fit)
    else:
        rings(s, [(R0, -.80), (.0195, -.81), (.0195, -.885), (R0, -.895), (.0255, -.915), (.0265, -.935), (.014, -.965), (.006, -.985), (.0004, -1.02)], fit, kind="gold" if t > 3 else "metal")
    # ที่จับ
    if t:
        wrap_grip(s, -.19, .22, R0 + .0010, ["", "#4e3622", "#5a2a20", "#3a2018", "#a98a58", "#8a2219", "#8a2219", "#a98a58"][t], .014, "leather" if t < 4 else "straw")
        bands(s, (-.205, .235), R0, fit)
    y0 = top + .10
    if t == 0:                                                  # หอกใบไม้หยาบ มัดหนัง
        wrap_grip(s, .80, .90, .0150, "#4b3523", .012, "leather")
        s.tube("all", [(.015, .82, 0), (.026, .77, .008), (.022, .70, .012)], .0032, "#4b3523", "leather", "body", 4, sub=2)
        rings(s, [(.0145, .93), (.0190, .935), (.0170, 1.06), (.0110, 1.12)], fit)
        sickle(s, [(1.08, 0), (1.16, .001), (1.26, -.001), (1.35, .001)], [.012, .036, .029, .001], .0060, "#8d8c88")
    elif t == 1:                                                # หอกปลอกเหล็กหมุด
        rings(s, [(.0150, .88), (.0195, .885), (.0185, .97), (.0205, .975), (.0205, .99), (.0165, 1.0), (.0130, 1.10)], fit)
        for y in (.905, .94):
            for a in (0, math.pi):
                s.stud("all", (.0190 * math.cos(a), y, .0190 * math.sin(a)), (math.cos(a), 0, math.sin(a)), .0042, "body", "#8a8680")
        sickle(s, [(1.07, 0), (1.12, 0), (1.27, 0), (1.42, 0)], [.011, .036, .024, .001], .0066, "#aeb0b0")
        braid2(s, (.016, .86, .004), .13, "#5a3a26", fit, .8)
    elif t == 2:                                                # หอกใบเรียว ปลอกทองเหลืองสลัก
        rings(s, [(.0150, .80), (.0195, .805), (.0200, .82), (.0180, .83), (.0180, .94), (.0215, .95), (.0215, .965), (.0165, .975), (.0135, 1.08)], fit, kind="gold")
        sickle(s, [(1.06, 0), (1.11, 0), (1.17, 0), (1.32, 0), (1.47, 0)], [.011, .030, .034, .022, .001], .0066)
        inlay(s, [(1.10 + .014 * i, .007 * math.sin(i * 1.4)) for i in range(11)], .0016, .0066, fit)
        for dz in (.004, -.006):
            braid2(s, (.017, .79, dz), .15 + dz * 4, "#6b1c1c", fit, .85)
    elif t == 3:                                                # ทวนมีปีกเหล็กสองข้าง
        rings(s, [(.0150, .78), (.0195, .785), (.0195, .93), (.0245, .945), (.0245, .965), (.0170, .98), (.0140, 1.05)], fit)
        bands(s, (.74, .60, .57, .54, -.32, -.35, -.38), R0, fit, .009)
        sickle(s, [(1.03, 0), (1.09, 0), (1.18, 0), (1.32, 0), (1.52, 0)], [.014, .034, .026, .036, .001], .0072)
        for sd in (1, -1):
            sickle(s, [(1.035, sd * .006), (1.045, sd * .050), (1.085, sd * .082), (1.135, sd * .088)], [.013, .012, .008, .001], .0055, n=12)
        hair_tassel(s, .965, .015, .15, "#9a1f18", 3)
    elif t == 4:                                                # หอกเอวคอดคร่ำทอง เชือกถักคู่
        tooth(s, .74, R0, .035, fit, -1)
        rings(s, [(R0, .74), (.0205, .745), (.0215, .77), (.0190, .78), (.0190, .90), (.0230, .915), (.0290, .935), (.0290, .95), (.0200, .965), (.0225, .99), (.0160, 1.0)], fit, kind="gold")
        bands(s, (.60, .57, .54, -.32, -.35, -.38, -.60), R0, fit, .009, "gold")
        sickle(s, [(.99, 0), (1.02, 0), (1.10, 0), (1.22, 0), (1.34, 0), (1.56, 0)], [.022, .058, .036, .030, .044, .001], .0085, n=26)
        flame(s, .985, 0, .085, .16, fit, x=.0090)
        inlay(s, [(1.12 + .015 * i, .010 * math.sin(i * 1.3)) for i in range(12)], .0019, .0086, fit)
        for dz in (.008, -.006):
            braid2(s, (.021, .755, dz), .20 + dz * 3, "#b5452a", fit, 1.1)
    elif t == 5:                                                # ขอเหล็กคอช้าง
        tooth(s, .68, R0, .045, fit, -1)
        rings(s, [(R0, .68), (.0215, .685), (.0225, .71), (.0195, .72), (.0195, .76), (.030, .785), (.034, .82), (.028, .855), (.022, .87), (.032, .885), (.032, .90), (.020, .91)], fit, kind="gold")
        bands(s, (.50, .47, -.34, -.37), R0, fit, .011, "gold")
        tooth(s, -.80, R0, .05, fit, 1)
        for sd in (1, -1):                                      # เศียรช้างสองหน้า
            s.lathe("all", [(.022, 0), (.021, .010), (.013, .020), (.001, .024)], (sd * .022, .835, 0), fit, "gold", "body", 12, (sd, 0, 0))
            s.tube("all", [(sd * .040, .835, 0), (sd * .050, .805, 0), (sd * .046, .770, 0), (sd * .052, .748, 0), (sd * .060, .752, 0)], [.012, .010, .008, .006, .003], fit, "gold", "body", 8, sub=3)
            for e in (1, -1):
                s.tube("all", [(sd * .038, .815, e * .012), (sd * .052, .800, e * .020), (sd * .060, .812, e * .024)], [.0045, .0036, .0006], "#e8dcc0", "cloth", "body", 6, sub=2)
                s.grid("all", [[(sd * (.020 + .006 * v), .850 - .040 * u, e * (.018 + .030 * v * math.sin(.6 + u * 2.2))) for v in (0, .5, 1)] for u in (0, .33, .66, 1)], fit, "gold", "body", .003, out=(sd * 9, 0, 0))
        for sd in (1, -1):                                      # กนกข้างคอ
            s.tube("all", [(0, .885, sd * .028), (0, .895, sd * .052), (0, .925, sd * .060), (0, .945, sd * .048)], [.009, .009, .007, .001], fit, "gold", "body", 7, sub=3)
        sickle(s, [(.90, 0), (.98, .002), (1.12, .006), (1.20, .004)], [.036, .030, .038, .026], .0090)
        sickle(s, [(1.13, 0), (1.20, 0), (1.26, 0), (1.34, 0), (1.54, 0)], [.020, .017, .026, .024, .001], .0085)
        sickle(s, [(1.03, -.010), (1.16, -.030), (1.245, -.085), (1.275, -.160), (1.250, -.245)], [.030, .034, .032, .022, .001], .0070, n=24)
        sickle(s, [(1.10, .020), (1.155, .050), (1.165, .088), (1.135, .112)], [.022, .018, .011, .001], .0065)
        flame(s, .895, 0, .075, .13, fit, x=.0098)
        for q in (curl(1.09, .004, .020, 0, 5.0), curl(1.135, -.012, .017, 2.6, -5.0)):
            inlay(s, q, .0017, .0092, fit)
        ribbon(s, (.021, .665, .004), .24, .045, "#a8301f", fit, 1)
    elif t == 6:                                                # ทวนจันทร์เสี้ยวคู่
        tooth(s, .66, R0, .05, fit, -1)
        rings(s, [(R0, .66), (.0225, .665), (.0235, .69), (.0200, .70), (.0200, .78), (.0260, .79), (.0350, .815), (.0380, .84), (.0300, .86), (.0220, .87), (.0290, .89), (.0190, .905)], fit, kind="gold")
        bands(s, (.50, .46, .42, -.32, -.36, -.40), R0, fit, .012, "gold")
        tooth(s, .38, R0, .04, fit, -1)
        tooth(s, -.80, R0, .06, fit, 1)
        sickle(s, [(.89, 0), (.96, 0), (1.06, 0), (1.18, 0), (1.30, 0), (1.58, 0)], [.024, .026, .034, .024, .044, .001], .0095, n=28)
        for sd in (1, -1):
            sickle(s, [(.985, sd * .012), (1.010, sd * .075), (1.075, sd * .135), (1.170, sd * .165), (1.285, sd * .150)], [.022, .034, .038, .026, .001], .0070, n=24)
            sickle(s, [(.990, sd * .020), (.955, sd * .055), (.900, sd * .066)], [.014, .012, .001], .0055, n=10)
            inlay(s, curl(1.062, sd * .118, .020, 1.0 if sd > 0 else -1.0, sd * 4.6), .0018, .0074, fit)
            s.tube("all", [(0, .835, sd * .030), (0, .850, sd * .062), (0, .890, sd * .072), (0, .912, sd * .056)], [.011, .011, .008, .001], fit, "gold", "body", 7, sub=3)
        flame(s, .885, 0, .090, .20, fit, x=.0105, n=5)
        inlay(s, [(1.11 + .016 * i, .011 * math.sin(i * 1.25)) for i in range(16)], .0020, .0098, fit)
        for a in range(6):
            s.lathe("all", [(.006, 0), (.005, .003), (.0004, .005)], (.0375 * math.cos(a * 1.047), .84, .0375 * math.sin(a * 1.047)), "#a8201b", "eye", "body", 7, (math.cos(a * 1.047), 0, math.sin(a * 1.047)))
        ribbon(s, (.022, .645, .004), .27, .050, "#7a1c22", fit, 2)
    else:                                                       # ง้าวใบใหญ่ลายกนกทอง
        tooth(s, .62, R0, .05, fit, -1)
        rings(s, [(R0, .62), (.0235, .625), (.0245, .65), (.0205, .66), (.0205, .73), (.0280, .745), (.0380, .775), (.0410, .80), (.0310, .825), (.0230, .84), (.0320, .86), (.0320, .875), (.0200, .89)], fit, kind="gold")
        for y in (.46, -.36):
            rings(s, [(R0, y - .05), (.0195, y - .045), (.0210, y), (.0195, y + .045), (R0, y + .05)], fit, kind="gold")
            tooth(s, y + .05, R0, .035, fit, 1)
            tooth(s, y - .05, R0, .035, fit, -1)
        tooth(s, -.80, R0, .07, fit, 1)
        L, w = .66, .100
        prof = lambda u: w * np.interp(u, [0, .10, .30, .55, .75, .90, .97, 1], [.52, .62, .86, 1.0, .92, .62, .26, .01])
        bow = lambda u: -w * .42 - .030 * math.sin(u * 2.6) + .20 * max(0, u - .45) ** 1.9
        G = np.array(edge(w, 0, L, prof, .0075, .875, bow, 34))
        closed(s, G, STEEL, "steel")
        G[:, :, 2] *= 1
        mid = lambda u: bow(u) + prof(u) * .42
        zb = bow
        sickle(s, [(.875 + L * .40, zb(.40) + .012), (.875 + L * .47, zb(.47) - .030), (.875 + L * .55, zb(.52) - .062), (.875 + L * .555, zb(.52) - .098)][::1], [.022, .018, .011, .001], .0065, n=14)
        for sd in (1, -1):                                      # ลายกนกทองเต็มหน้าใบ
            s.grid("all", [[(sd * (.0088 * (1 - .40 * u)), .885 + L * u, bow(u) + prof(u) * f) for f in (.06, .13)] for u in np.linspace(.0, .84, 18)], fit, "gold", "body", 0, us=2.5, out=(0, 1, 0))
            s.tube("all", [(sd * .0086 * (1 - .35 * u), .90 + L * u, mid(u) + .016 * math.sin(u * 17)) for u in np.linspace(.02, .80, 40)], .0030, fit, "gold", "body", 5, .5)
            for k, u in enumerate(np.linspace(.10, .72, 7)):
                e = 1 if k % 2 else -1
                s.tube("all", [(sd * .0086 * (1 - .35 * u), y, z) for y, z in curl(.90 + L * u, mid(u) + e * .012, .021, e * 1.4, e * 4.8, 13)], [.0032 * (1 - .06 * i) for i in range(13)], fit, "gold", "body", 5, .5)
        flame(s, .860, 0, .115, .21, fit, x=.0118, n=5)
        for sd in (1, -1):
            for r_, h_ in ((.068, .055), (.088, .025)):
                s.tube("all", [(0, .795, sd * .034), (0, .795 + h_ * .3, sd * r_), (0, .81 + h_, sd * (r_ + .006)), (0, .83 + h_, sd * (r_ - .014))], [.012, .012, .008, .001], fit, "gold", "body", 7, sub=3)
        for a in range(8):
            s.lathe("all", [(.0062, 0), (.005, .003), (.0004, .0055)], (.0400 * math.cos(a * .785), .80, .0400 * math.sin(a * .785)), "#b0201c", "eye", "body", 7, (math.cos(a * .785), 0, math.sin(a * .785)))
        ribbon(s, (.023, .605, .004), .33, .062, "#a5281f", fit, 2)
    return s


# ---------- โล่กลม: หน้าโล่หันไป +z ----------
SINGHA = [(.10, .05), (.30, .03), (.34, .12), (.42, .17), (.55, .15), (.57, .05), (.73, .03), (.76, .10), (.68, .14), (.66, .27), (.74, .33), (.87, .28), (.98, .34), (.96, .42), (.86, .41), (.80, .46), (.83, .55), (.95, .58), (.99, .66), (.90, .70), (.89, .79), (.81, .84), (.76, .97), (.69, .85), (.60, .92), (.60, .80), (.49, .80), (.53, .69), (.43, .62), (.30, .58), (.19, .62), (.13, .73), (.17, .86), (.09, .99), (.00, .86), (.03, .69), (.08, .55), (.06, .40), (.12, .26), (.07, .16)]


def w_shield(t):
    s = Prop(f"shield{t}")
    R = [.345, .350, .355, .360, .365, .370, .375, .385, .395][t]
    D_ = .075
    Z_ = lambda r: D_ * (1 - (r / R) ** 2) ** 1.0 + .004
    P_ = lambda r, a, o=0: np.array([r * math.sin(a), r * math.cos(a), Z_(r) + o])
    fit = ["#5a4a3c", "#a07c42", "#8d7347", "#a9803a", "#cf9a42", "#dba645", "#e8b34a", "#f0bd52", "#f8ca60"][t]
    up = (0, 0, 9)

    def zone(r0, r1, col, kind="leather", o=0, n=5):
        s.lathe("all", [(r, Z_(r) + o) for r in np.linspace(r0, r1, n)], (0, 0, 0), col, kind, "body", 48, (0, 0, 1))

    def leaf(a, r0, r1, w, col=None, h=.006, kind="gold", o=0, tip=1):
        """กลีบใบเทศนูนตามแนวรัศมี"""
        G = []
        for u in np.linspace(0, 1, 7):
            r = r0 + (r1 - r0) * u
            ww = w * (math.sin(math.pi * min(1, .20 + u * .80)) ** .85 if tip else math.sin(math.pi * u) ** .8 + .02)
            c, sd = P_(r, a, o), np.array([math.cos(a), -math.sin(a), 0])
            G.append([c + sd * ww * x + [0, 0, h * (1 - x * x) ** .5] for x in (-1, -.6, 0, .6, 1)])
        s.grid("all", G, col or fit, kind, "body", 0, out=(0, 0, -9))

    def studs(r, n, q, a0=0, col=None, kind="metal", o=0):
        for i in range(n):
            a = a0 + math.tau * i / n
            s.lathe("all", [(q, 0), (q * .92, q * .38), (q * .6, q * .72), (.0004, q * .85)], P_(r, a, o), col or fit, kind, "body", 9, (0, 0, 1))

    def rim(w, col, kind="metal"):
        s.lathe("all", [(R - w, Z_(R - w) + .001), (R - w * .9, Z_(R - w) + .007), (R - w * .4, Z_(R - w * .5) + .010), (R, .010), (R + .007, .002), (R + .004, -.008), (R - w * .5, -.008)], (0, 0, 0), col, kind, "body", 56, (0, 0, 1))

    def cord(r, q, col=None, o=.002, kind="gold"):
        s.tube("all", [P_(r, a, o) for a in np.linspace(0, math.tau, 57)], q, col or fit, kind, "body", 6)

    def boss(r, h, col, kind="metal"):
        s.lathe("all", [(r, Z_(r)), (r * .97, Z_(r) + .008), (r * .80, Z_(r) + .010), (r * .74, Z_(r) + .014), (r * .62, Z_(r) + .010 + h * .55), (r * .38, Z_(0) + h * .88), (r * .12, Z_(0) + h), (.0004, Z_(0) + h * 1.02)], (0, 0, 0), col, kind, "body", 28, (0, 0, 1))

    def lotusb(r, gem=False, k=16):
        """ดอกบัวกลางโล่ กลีบซ้อนสามชั้น"""
        zone(0, r, "#7a5a22" if t < 8 else "#8a6a2a", "gold", .002, 4)
        cord(r, .0055)
        studs(r * .90, 28, .0055, kind="gold", o=.003)
        for j, (a, b, w, h) in enumerate(((.42, .84, .150, .010), (.24, .62, .130, .016), (.10, .40, .110, .022))):
            for i in range(k - j * 4):
                leaf(math.tau * (i + .5 * (j % 2)) / (k - j * 4), r * a, r * b, r * w, None, h, "gold", .004 + j * .006)
        s.lathe("all", [(r * .24, Z_(0) + .012), (r * .22, Z_(0) + .030), (r * .12, Z_(0) + .042), (.0004, Z_(0) + .050)], (0, 0, 0), fit, "gold", "body", 18, (0, 0, 1))
        if gem:
            s.lathe("all", [(r * .13, Z_(0) + .042), (r * .10, Z_(0) + .052), (.0004, Z_(0) + .057)], (0, 0, 0), "#b0181c", "eye", "body", 14, (0, 0, 1))
            for rr, n, q, o in ((.46, 8, .0075, .026), (.70, 16, .0062, .015)):
                for i in range(n):
                    p = P_(r * rr, math.tau * (i + .5) / n, o)
                    s.lathe("all", [(q, 0), (q * .8, q * .5), (.0003, q * .8)], p, "#b0181c", "eye", "body", 8, (0, 0, 1))

    def rosette(r, a, q, gem=None):
        c = P_(r, a, .003)
        s.lathe("all", [(q, 0), (q * .96, .006), (q * .70, .008), (q * .62, .006), (q * .40, .014), (.0004, .018)], c, fit, "gold", "body", 16, (0, 0, 1))
        for i in range(8):
            b = math.tau * i / 8
            s.lathe("all", [(q * .20, 0), (q * .14, .004), (.0003, .006)], c + [q * .80 * math.sin(b), q * .80 * math.cos(b), .006], fit, "gold", "body", 6, (0, 0, 1))
        if gem:
            s.lathe("all", [(q * .34, .013), (q * .26, .020), (.0003, .024)], c, gem, "eye", "body", 10, (0, 0, 1))

    def band(r0, r1, n):
        """แถบลายเถาทอง: ข้าวหลามตัดสลับวงขด"""
        m, w = (r0 + r1) / 2, (r1 - r0) / 2
        cord(r0, .0032)
        cord(r1, .0032)
        for i in range(n):
            a = math.tau * i / n
            c = P_(m, a, .002)
            e, f = np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0])
            G = [[c + f * m * math.pi / n * .92 * x * (1 - abs(y)) + e * w * .82 * y + [0, 0, .006 * (1 - abs(y)) * (1 - abs(x))] for x in (-1, 0, 1)] for y in (-1, -.5, 0, .5, 1)]
            s.grid("all", G, fit, "gold", "body", 0, out=(0, 0, -9))
            b = a + math.pi / n
            for sd in (1, -1):
                s.tube("all", [P_(m + sd * w * .42 + w * .34 * (1 - .6 * k / 8) * math.cos(k * .62 * sd), b + w * .34 / m * (1 - .6 * k / 8) * math.sin(k * .62), .0035) for k in range(9)], .0026, fit, "gold", "body", 4)

    def poly(pts, f, h, col, kind="gold"):
        A = [f(x, y, 0) for x, y in pts]
        B = [f(x, y, h) for x, y in pts]
        n = len(pts)
        ar = sum(B[i][0] * B[(i + 1) % n][1] - B[(i + 1) % n][0] * B[i][1] for i in range(n))
        top = tuple(range(n, 2 * n)) if ar > 0 else tuple(range(2 * n - 1, n - 1, -1))
        F = [top] + [((i, (i + 1) % n, (i + 1) % n + n, i + n) if ar > 0 else (i + n, (i + 1) % n + n, (i + 1) % n, i)) for i in range(n)]
        V = np.array(A + B)
        s.add("all", V, F, np.c_[V[:, 0], V[:, 1]], col, kind)

    def star_(pts, h, col, kind="leather"):
        """แผ่นลายแนบผิวโค้ง: ขยายจากกลางโล่ออกไปถึงเส้นขอบ"""
        Q = np.array(pts + pts[:1])
        s.grid("all", [[(lambda x, y: (x, y, Z_(math.hypot(x, y)) + h * (1 if k < .99 else .2)))(*(q * k)) for q in Q] for k in (.25, .5, .7, .85, .94, .995)], col, kind, "body", 0, out=(0, 0, -9))

    def singha(cx, cy, w, flip, rot=0):
        c, q = math.cos(rot), math.sin(rot)
        def f(x, y, h):
            x, y = (x - .5) * w * flip, (y - .5) * w
            x, y = cx + x * c - y * q, cy + x * q + y * c
            return np.array([x, y, Z_(math.hypot(x, y)) + .001 + h])
        poly(SINGHA, f, .0105, fit)
        for a, b, r in ((.36, .38, .10), (.62, .52, .10), (.76, .68, .07)):   # กล้ามเนื้อนูน
            p = f(a, b, .0085)
            s.lathe("all", [(r * w, 0), (r * w * .8, .004), (r * w * .4, .0065), (.0004, .0075)], p, fit, "gold", "body", 12, (0, 0, 1))
        for k in range(3):                                      # ขนแผงคอเป็นกนก
            s.tube("all", [f(.52 + .09 * k + .05 * math.cos(j * .7), .74 + .02 * k + .05 * math.sin(j * .7), .012) for j in range(7)], .0026, fit, "gold", "body", 4)

    def vine(a, r, sd, k=1.0):
        """เครือกนกในช่องไฟ"""
        for j, (da, dr, q, tn) in enumerate(((0, 0, .030, 4.6), (.16, .030, .024, -4.6), (.10, -.040, .022, 4.2))):
            c = P_(r + dr, a + sd * da)
            s.tube("all", [(lambda x, y: (x, y, Z_(math.hypot(x, y)) + .0035))(c[0] + q * k * (1 - .75 * i / 10) * math.cos(tn * i / 10 + a), c[1] + q * k * (1 - .75 * i / 10) * math.sin(tn * i / 10 * sd + a)) for i in range(11)], [.0040 * (1 - .06 * i) for i in range(11)], fit, "gold", "body", 5)

    # ---- ด้านหลังกับสายรัดแขน ----
    s.lathe("all", [(R, .000), (R * .6, D_ * .55), (R * .3, D_ * .80), (.0004, D_ * .86)], (0, 0, -.006), "#4a3220", "wood" if t else "straw", "body", 40, (0, 0, 1))
    for x, w in ((-.02, .016), (.13, .020)):
        s.tube("all", [(x, -.075, .030), (x, -.05, -.018), (x, 0, -.034), (x, .05, -.018), (x, .075, .030)], w * .6, "#3b2417", "leather", "body", 7, .4, sub=3)
    if t == 0:                                                  # โล่หวายสาน
        for i in range(30):
            a = math.tau * i / 30
            s.tube("all", [P_(r, a) for r in np.linspace(.07, R - .02, 6)], .0050, "#6d4a28", "straw", "body", 5)
        for j in range(17):
            r = .086 + j * (R - .115) / 16
            s.tube("all", [P_(r + .002 * math.sin(k * 1.7 + j), math.tau * k / 60, (.0065 if (k + j) % 2 else -.0035)) for k in range(61)], .0072, srgb("#8a5f34") * (.8 + .12 * ((j * 3) % 4)), "straw", "body", 5)
        rim(.030, "#5b3d2a", "leather")
        studs(R - .014, 14, .0075, col="#77706a", o=.009)
        s.lathe("all", [(.088, Z_(.088) + .004), (.086, Z_(.088) + .012), (.066, Z_(.07) + .014), (.060, Z_(.06) + .024), (.046, Z_(0) + .044), (.022, Z_(0) + .058), (.0004, Z_(0) + .061)], (0, 0, 0), "#6e6a66", "metal", "body", 28, (0, 0, 1))
        studs(.076, 8, .0060, col="#8a857f", o=.013)
    elif t <= 3:                                                # หนังทาดำ ลายดอกหนังแดง
        c1, c2 = (("#221d1a", "#7a3a1f"), ("#4a2c1c", "#241a16"), ("#1d2320", "#7b1f1a"))[t - 1]
        zone(0, R - .02, c1)
        pts = []
        for i in range(64):
            a = math.tau * i / 64
            r = {1: .175 + .022 * math.cos(8 * a), 2: .165 + .034 * abs(math.cos(3 * a)), 3: .180 + .030 * math.cos(6 * a)}[t]
            pts.append((r * math.sin(a), r * math.cos(a)))
        star_(pts, .005, c2)
        s.tube("all", [np.array([x, y, Z_(math.hypot(x, y)) + .005]) for x, y in pts + pts[:1]], .0030, "#a0643a" if t < 3 else fit, "leather" if t < 3 else "metal", "body", 5)
        for i in range({1: 8, 2: 6, 3: 12}[t]):
            n = {1: 8, 2: 6, 3: 12}[t]
            a = math.tau * i / n
            big = i % 2 == 0 or t == 2
            leaf(a, .200, .200 + (.075 if big else .045), .024 if big else .017, "#9a4a2a" if t == 1 else fit, .006, "leather" if t == 1 else "metal")
            if t == 3 and big:
                studs(.292, 1, .010, a, o=.002)
        if t == 3:
            cord(.305, .0036, o=.002, kind="metal")
        rim((.034, .030, .036)[t - 1], fit)
        studs(R - .016, (16, 12, 20)[t - 1], (.0085, .011, .0085)[t - 1], o=.009, col=("#b8924e", "#a58a5a", "#c49a4c")[t - 1])
        boss((.088, .104, .092)[t - 1], (.062, .050, .070)[t - 1], fit if t != 2 else "#75706a")
        studs((.080, .095, .084)[t - 1], 8 if t != 2 else 6, .0062, o=.010)
        if t != 2:
            for i in range(8):
                leaf(math.tau * i / 8, .018, .056, .012, None, .004, "metal", (.050, 0, .056)[t - 1] * .72)
    elif t <= 6:                                                # รักแดง ปิดทอง
        red = ("#6d1a16", "#6a1216", "#5a1018")[t - 4]
        zone(0, R - .02, red)
        rim(.026, fit, "gold")
        studs(R - .046, 16, .0090, math.pi / 16, "#e0b050", "gold", .002)
        if t >= 5:
            band(.248, .292, 26 if t == 5 else 30)
        else:
            cord(.285, .0045)
            cord(.262, .0030)
        br = (.088, .102, .110)[t - 4]
        lotusb(br, t == 6)
        for i in range(4):
            a = math.tau * i / 4
            leaf(a, br + .010, br + (.062 if t < 6 else .075), .022, None, .008)
            for sd in (1, -1):
                leaf(a + sd * .19, br + .010, br + .036, .012, None, .006)
        if t < 6:
            for i in range(4):
                a = math.tau * (i + .5) / 4
                studs(.178, 1, .0120, a, "#e0b050", "gold", .002)
                for sd in (1, -1):
                    studs(.205, 1, .0105, a + sd * .20, "#e0b050", "gold", .002)
        else:
            for i in range(4):
                a = math.tau * (i + .5) / 4
                for sd in (1, -1):
                    vine(a + sd * .10, .182, sd)
            for i in range(8):
                rosette(.322, math.tau * i / 8, .022)
    else:                                                       # สิงห์ทองสี่ทิศ
        dark, red = "#141a19", "#5e1218"
        bg = (red, dark) if t == 7 else (dark, red)
        zone(0, .255, bg[0])
        zone(.255, .300 if t == 7 else .292, bg[1] if t == 7 else "#4a1015", o=.001)
        zone(.298 if t == 7 else .290, R - .012, "#7a5a24", "gold", .002)
        rim(.020, fit, "gold")
        band(.306 if t == 7 else .300, R - .022, 36)
        cord(.255, .0050)
        br = .092 if t == 7 else .108
        star = [(lambda a, r: (r * math.sin(a), r * math.cos(a)))(math.tau * i / 16, (.232 if i % 4 == 0 else .150 if i % 2 == 0 else .120) if t == 7 else (.245 if i % 4 == 0 else .165 if i % 2 == 0 else .130)) for i in range(16)]
        star_([(lambda p, q, f: (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))(star[i], star[(i + 1) % 16], f) for i in range(16) for f in (0, .34, .67)], .003, bg[1])
        s.tube("all", [np.array([x, y, Z_(math.hypot(x, y)) + .004]) for x, y in star + star[:1]], .0030, fit, "gold", "body", 5)
        lotusb(br, t == 8, 16 if t == 7 else 20)
        for i in range(4):
            a = math.tau * i / 4
            leaf(a, br + .008, .240, .026, None, .009)
            for sd in (1, -1):
                leaf(a + sd * .16, br + .012, br + .060, .013, None, .006)
        k = .118 if t == 7 else .122
        for x, y in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            singha(x * .128, y * .128, k, -x, -x * y * .10 if y > 0 else 0)
            a = math.atan2(x, y)
            for sd in (1, -1):
                vine(a + sd * .30, .226, sd, .62)
        if t == 7:
            for i in range(24):
                if i % 3:
                    leaf(math.tau * i / 24, .264, .290, .010, None, .003, tip=0)
        for i in range(8):
            a = math.tau * i / 8
            rosette(.283 if t == 7 else R - .022, a, .024 if t == 7 else .026, "#b0181c" if t == 8 else None)
            if t == 8:
                leaf(a, R - .004, R + .030, .016, None, .006)
        for a in (2.42, math.tau - 2.42):                      # พู่ทองห้อยขอบ
            p = P_(R - .004, a, -.004)
            s.tube("all", [p, p + [0, -.030, .004]], .0035, fit, "gold", "body", 5)
            s.lathe("all", [(.006, 0), (.013, -.010), (.010, -.022)], p + [0, -.030, .004], fit, "gold", "body", 10)
            s.tuft("all", p + [0, -.050, .004], .075, "#d8a040", "body", 12, .15)
    return s


_bw0 = build_weapons
def build_weapons(path):
    jobs = [(f, t) for t in range(8) for f in (w_sword, w_sheath, w_spear, w_bow, w_quiver, w_musket, w_horn, w_shaman)] + [(w_shield, t) for t in range(9)] + [(w_ngaw, 5), (w_ngaw, 7), (w_club, 7)]
    objs = [f(t) for f, t in jobs]
    items = [(s.name, s.done(), 20000) for s in objs]
    y = yaksha_head()
    objs.append(y)
    items.append((y.name, y.body[0], 20000))
    return objs, write_static(path, items)
