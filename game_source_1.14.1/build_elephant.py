# build_elephant.py : ช้างศึกทรงสัปคับตาม ref S__14098446 (100 พิกเซล = 1 เมตร)
TRUNK = [(470, 440, 0, 30, 30), (463, 474, 0, 25, 25), (460, 510, 0, 20, 21.5), (459, 548, 0, 17, 18.5), (457, 583, 0, 14.5, 16), (454, 610, 0, 12.3, 14), (458, 630, 0, 11, 12.5), (468, 640, 0, 9.5, 11), (478, 638, 0, 7, 9)]


def sculpt_elephant(vox=1.15):
    s = Sculpt([(-122, 122), (318, 676), (425, 958)], vox)
    c = s.chain
    # ลำตัว
    c([(622, 428, 0, 86, 58), (690, 441, 0, 100, 76), (760, 444, 0, 107, 82), (825, 440, 0, 94, 76), (852, 442, 0, 74, 60)], 26)
    c([(640, 354, 0, 14, 16), (700, 340, 0, 13, 15), (760, 338, 0, 13, 15), (812, 346, 0, 13, 13), (852, 364, 0, 13, 11), (884, 392, 0, 13, 11)], 24)
    # บั้นท้าย: สันหลังเป็นสัน กระดูกสะโพกสองข้าง แก้มก้นไล่ลงเป็นต้นขา
    c([(846, 408, 34, 44, 34)], 20)
    c([(836, 384, 42, 14, 12)], 18)
    c([(872, 436, 34, 38, 28), (876, 478, 38, 42, 29), (870, 520, 42, 36, 27)], 13)
    # คอ หัว
    c([(610, 412, 0, 74, 50), (560, 400, 0, 60, 46)], 24)
    c([(532, 397, 0, 57, 45), (506, 412, 0, 46, 41)], 18)
    c([(528, 362, 19, 29, 25)], 12)
    c([(488, 395, 0, 32, 30), (472, 430, 0, 29, 29)], 18)
    c([(500, 440, 25, 25, 17), (520, 448, 18, 22, 18)], 12)
    c([(530, 425, 40, 17, 9)], 14)
    c([(515, 382, 50, 11, 7)], 12, True)
    c([(496, 401, 40, 11, 6.5), (507, 403, 40, 8, 6)], 8)
    c([(486, 440, 31, 14, 12), (478, 474, 33, 11, 10)], 10)
    c([(520, 462, 0, 20, 19), (508, 482, 0, 10, 10), (500, 494, 0, 5, 5)], 12)
    c([(498, 411, 49, 6.2, 6)], 3, True)
    # งวง: ปล้องย่น
    P = crom(np.array(TRUNK, float), 9)
    Q = []
    for i, p in enumerate(P):
        w = min(1, max(0, (i - 6) / 12)) * (1 if i % 2 else -1)
        Q.append((p[0], p[1], 0, p[3] + w * .75, p[4] + w * .75))
    c(Q, 3.2)
    c([(480, 634, 0, 4, 4), (483, 629, 0, 2.5, 2.5)], 4)
    c([(480, 641, 4, 3, 3)], 2.5, True)
    # ขาหน้า
    c([(612, 420, 50, 52, 24), (606, 480, 52, 42, 24)], 12)
    c([(613, 490, 47, 40, 28), (612, 545, 45, 29, 25), (610, 590, 45, 24, 22.5), (610, 630, 45, 23.5, 22.5)], 16)
    c([(608, 640, 45, 25, 24), (602, 662, 45, 30, 28)], 6)
    c([(596, 548, 45, 17, 17)], 12)
    # ขาหลัง
    c([(852, 430, 46, 58, 32), (862, 490, 48, 48, 29)], 14)
    c([(862, 505, 45, 42, 28), (858, 560, 44, 30, 25), (870, 598, 44, 24.5, 22.5), (873, 632, 44, 24, 22.5)], 14)
    c([(874, 642, 44, 25, 24), (872, 662, 44, 30, 28)], 6)
    c([(842, 556, 45, 17, 17)], 12)
    # โคนหาง รอยพับใต้หาง และร่องสองข้าง
    c([(880, 388, 0, 15, 15), (900, 408, 0, 17, 15), (908, 432, 0, 15, 13), (915, 456, 0, 12, 10.5)], 11)
    c([(900, 452, 0, 13, 10), (900, 490, 0, 12, 9), (886, 520, 0, 9, 8)], 8)
    c([(918, 414, 23, 4, 3.5), (924, 436, 21, 5.5, 5), (921, 462, 18, 5.5, 5), (912, 492, 17, 4, 4)], 13, True)
    # หนังพับสองข้างไล่จากใต้หางลงไปกลืนกับต้นขาด้านใน
    c([(908, 466, 13, 6, 5), (904, 496, 17, 7, 6), (896, 528, 23, 7, 7), (884, 556, 29, 6, 7)], 9)
    c([(921, 470, 22, 2.6, 2.6), (917, 502, 28, 3.0, 3.0), (909, 534, 35, 2.6, 2.6), (900, 556, 40, 1.4, 1.4)], 7, True)
    s.ground(671)
    raw = s.mesh

    def wrinkled():                                             # รอยย่นละเอียด: กดผิวตามแนวตั้งฉาก ไม่เจาะเนื้อ
        V, F = raw()
        V = np.asarray(V, float)
        F = np.asarray(F)
        N = np.zeros_like(V)
        for k in range(1, F.shape[1] - 1):
            fn = np.cross(V[F[:, k]] - V[F[:, 0]], V[F[:, k + 1]] - V[F[:, 0]])
            for q in (0, k, k + 1):
                np.add.at(N, F[:, q], fn)
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
        c = V.mean(0)
        if np.mean(np.sum(N * (V - c), 1)) < 0:
            N = -N
        st = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
        x, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]
        n = noise3(V / 100, 5, 3) * 5 + noise3(V / 100, 14, 6) * 2.2
        fold = lambda p: -(1 - np.abs(np.sin(p))) ** 3
        back = st(866, 900, z) * st(392, 425, y) * st(600, 540, y)
        d = fold((y + x * .80 + n) / 13 * 3.1416) * 1.7 * back * st(16, 30, x) * st(78, 50, x)      # แก้มก้น เฉียงลงไปหาหาง
        d += fold((x + (y - 430) * .16 + n * .7) / 10 * 3.1416) * 1.3 * st(890, 905, z) * st(455, 480, y) * st(575, 540, y) * st(10, 16, x) * st(44, 30, x)
        d += fold((y + n * .35) / 6.5 * 3.1416) * 1.1 * st(884, 898, z) * st(392, 410, y) * st(470, 458, y) * st(20, 13, x)     # โคนหางย่นขวาง
        d += fold((y - x * .3 + n) / 17 * 3.1416) * .9 * st(800, 850, z) * st(500, 540, y) * st(640, 610, y)                    # น่องหลัง
        d += fold((z * .8 + y * .45 + n * 1.5) / 19 * 3.1416) * .8 * st(780, 830, z) * st(915, 880, z) * st(400, 430, y) * st(520, 490, y) * st(50, 66, x)
        return (V + N * d[:, None]).astype(np.float32), F
    s.mesh = wrinkled
    return s


def build_elephant():
    lg = lambda q, a, kn, ft, sd, p: [("leg" + q, p, (a[0], a[1], 46 * sd), [(a[0], a[1] + 25, 47 * sd), (kn[0], kn[1], 45 * sd)], 32), ("low" + q, "leg" + q, (kn[0], kn[1], 45 * sd), [(kn[0], kn[1] + 14, 45 * sd), (ft[0], ft[1], 45 * sd)], 24)]
    E = Beast("elephant", 700, 671, 100, [("body", None, (740, 420), [(625, 425), (740, 440), (860, 435)], 88), ("neck", "body", (600, 405), [(585, 405), (560, 402)], 56), ("head", "neck", (552, 400), [(540, 398), (480, 430)], 48), ("tail", "body", (903, 440), [(906, 445), (908, 560)], 6),
        ("t1", "head", (466, 460), [(464, 474), (460, 512)], 22), ("t2", "t1", (460, 520), [(460, 525), (458, 568)], 17), ("t3", "t2", (457, 578), [(457, 586), (462, 638)], 13), ("earL", "head", (552, 392, 48), [(570, 395, 70), (590, 400, 90)], 6), ("earR", "head", (552, 392, -48), [(570, 395, -70), (590, 400, -90)], 6)]
        + lg("FL", (606, 460), (611, 556), (608, 655), 1, "body") + lg("FR", (606, 460), (611, 556), (608, 655), -1, "body") + lg("BL", (858, 460), (860, 565), (873, 655), 1, "body") + lg("BR", (858, 460), (860, 565), (873, 655), -1, "body"))
    g = E.g

    def paint(V, N):
        px, py, x = 700 - V[:, 2] * 100, 671 - V[:, 1] * 100, np.abs(V[:, 0]) * 100
        st = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
        mix = lambda a, b, t: a * (1 - t[:, None]) + b * t[:, None]
        c = np.tile(srgb("#7d7269"), (len(V), 1)) * (1 + .13 * noise3(V, 3, 1) + .08 * noise3(V, 11, 2))[:, None]
        c = mix(c, srgb("#5a4d42") * np.ones_like(c), st(560, 660, py) * .6)
        c = mix(c, srgb("#8d7f70") * np.ones_like(c), st(420, 345, py) * .5)
        c = mix(c, srgb('#4c4138') * np.ones_like(c), st(.40, .0, np.abs(x - 17) / 20) * st(405, 440, py) * st(560, 500, py) * (px > 893) * .6)
        pk = st(-.1, .8, noise3(V, 15, 5)) * (st(70, 20, np.hypot(px - 478, (py - 470) * .55)) * (px < 530)) * .6
        c = mix(c, srgb("#b98a74") * np.ones_like(c), pk)
        tr = (px < 495) & (py > 480) & (x < 26)
        c = c * np.where(tr, 1 + .16 * np.sin(py * 1.05 + px * .15), 1)[:, None]
        c = mix(c, srgb("#2f2620") * np.ones_like(c), st(13, 7, np.hypot(px - 498, py - 411)) * (x > 35) * .85)
        return c
    E.skin(sculpt_elephant(), paint, "hide", (17000, 4600))
    skc = "#7d7269"
    for sd in (1, -1):
        E.lathe("body", [(.001, .062), (.018, .060), (.022, .058), (.040, .048), (.054, .026), (.058, 0)], g(498.5, 411, 42.0 * sd), "#2a1508", "eye", "head", 16, (sd, 0, .30))
        E.lathe("body", [(.001, .0635), (.017, .0615), (.0185, .059)], g(498.5, 411, 42.0 * sd), "#060302", "eye", "head", 12, (sd, 0, .30))
        # หู
        rim = crom([(550, 356, 58), (576, 351, 80), (600, 364, 98), (617, 405, 108), (596, 430, 90), (577, 452, 76), (560, 450, 62), (549, 430, 50)], 4)
        att = crom([(552, 358, 46), (553, 372, 48), (553, 386, 49), (553, 398, 49), (552, 408, 48), (551, 416, 47), (550, 422, 46), (549, 428, 45)], 4)
        G = []
        for i, (r, a) in enumerate(zip(rim, att)):
            row = []
            for u in np.linspace(0, 1, 9):
                p = a * (1 - u) + r * u
                b = math.sin(u * math.pi) * 6 + 2.6 * math.sin(i * .62) * u
                row.append(g(p[0] - b * .5, p[1], (p[2] + b) * sd) if u < 1 else g(p[0], p[1], p[2] * sd))
            G.append(row)
        G = np.array(G)
        n0 = len(E.parts)
        E.grid("ears", G, skc, "hide", "earL" if sd > 0 else "earR", .022, out=g(700, 400, 0))
        q = E.parts[n0]
        px, py = 700 - q["V"][:, 2] * 100, 671 - q["V"][:, 1] * 100
        t = np.clip((px - 566) / 40, 0, 1) * np.clip((noise3(q["V"], 26, 9) + .5), 0, 1) * np.clip((py - 385) / 40, 0, 1)
        q["C"] = q["C"] * (1 - t[:, None] * .85) + srgb("#c08d78") * t[:, None] * .85
        # งา ปลอกทอง
        T = [g(484, 474, 32 * sd), g(472, 492, 35 * sd), g(452, 511, 39 * sd), g(424, 525, 40 * sd), (g(388, 527, 35 * sd))]
        E.tube("body", T, [.075, .076, .070, .054, .006], "#efe2c4", "eye", "head", 14, sub=6)
        C = crom(T, 12)
        for i in (14, 18, 29, 32):
            d = C[i + 1] - C[i]
            r = np.interp(i / (len(C) - 1), [0, .25, .5, .75, 1], [.075, .076, .070, .054, .006]) + .006
            E.lathe("gear", [(r, -.016), (r + .006, -.012), (r + .006, .012), (r, .016)], C[i], "#e2ab45", "metal", "head", 16, d)
        # เล็บ
        for (cx, r0) in ((603, 31), (872, 31)):
            for a in (-.95, -.32, .32, .95):
                o = g(cx - math.cos(a) * r0 * .96, 662, (45 + math.sin(a) * r0 * .88) * sd)
                n0 = len(E.parts)
                E.lathe("body", [(.001, .030), (.03, .026), (.052, .012), (.058, -.01)], o, "#c9b79a", "eye", ("lowF" if cx < 700 else "lowB") + ("L" if sd > 0 else "R"), 10, (math.sin(a) * sd, .35, math.cos(a)))
    # หาง
    TP = crom(np.array([(888, 416, .045), (901, 440, .065), (913, 461, .083), (922, 478, .088), (926, 492, .078), (924, 530, .058), (922, 566, .042), (922, 592, .030)], float), 11)
    TG = []
    for i, (a, b, r0) in enumerate(TP):                         # หางมีปล้องย่น โคนแบนกว้าง ปลายกลม
        w = 1 + (.055 if i % 3 == 0 else -.03 if i % 3 == 1 else 0) * np.clip((i - 7) / 10, 0, 1) * (1.2 - .7 * i / len(TP))
        d = TP[min(i + 1, len(TP) - 1)][:2] - TP[max(i - 1, 0)][:2]
        d /= np.linalg.norm(d) + 1e-9
        k = 1.22 - .22 * min(1, i / 40)
        TG.append([g(a - d[1] * math.cos(q) * r0 * w * 100 * .86, b + d[0] * math.cos(q) * r0 * w * 100 * .86, math.sin(q) * r0 * w * k * 100 * (1 + .04 * math.sin(q * 3 + i))) for q in np.linspace(0, 6.2832, 15)[:-1]])
    E.grid("body", TG, skc, "hide", "tail", 0, loop=True, out=g(905, 470))
    R = random.Random(8)
    for k in range(16):
        a = R.random() * 6.28
        o = np.array([math.cos(a), 0, math.sin(a)])
        E.tube("body", [g(922, 574) + o * .025, g(922, 594) + o * .045, g(924, 614) + o * .05, g(926, 630) + o * .02 - [0, R.random() * .10, 0]], [.012, .022, .018, .002], srgb("#241d19") * R.uniform(.7, 1.5), "hair", "tail", 5, .6, 2)
    # ---------- เครื่องศึก ----------
    red, gd, lt, dk, wd = "#84231c", "#e2ab45", "#5a3520", "#3a2416", "#7a3f22"
    zz = lambda px: (700 - px) / 100
    cy = (671 - 440) / 100

    def cloth(p0, p1, a1, off, col, kind, w, nz=17, na=31, tk=.02):
        o = (0, cy, zz((p0 + p1) / 2))
        E.grid("gear", E.drape(zz(p0), zz(p1), -a1, a1, nz, na, cy, off), col, kind, "body", tk, out=o)
        z0, z1 = zz(p0), zz(p1)
        E.grid("gear", E.drape(z0 + .01, z0 - w, -a1, a1, 3, na, cy, off + .014), gd, "gold", "body", .012, out=o)
        E.grid("gear", E.drape(z1 + w, z1 - .01, -a1, a1, 3, na, cy, off + .014), gd, "gold", "body", .012, out=o)
        for sg in (1, -1):
            E.grid("gear", E.drape(z0, z1, sg * (a1 - w / .95), sg * (a1 + .01), nz, 4, cy, off + .014), gd, "gold", "body", .012, out=o)
    cloth(642, 810, 2.02, .03, "#5d3a26", "quilt", .13)
    cloth(654, 782, 1.05, .06, "#7d2a20", "brocade", .07, 9, 21)
    P_ = lambda px, py, sd, off: (lambda h: h[0] + h[1] * off)(E.ray([0, (671 - py) / 100, zz(px)], [sd, 0, 0]))
    for sd in (1, -1):
        # แผ่นทองกลางผ้า
        G = []
        for v in np.linspace(0, 1, 9):
            hw = 30 * (1 if v < .55 else math.sqrt(max(.0, 1 - ((v - .55) / .45) ** 2)) * .9 + .1)
            G.append([P_(725 + hw * u, 404 + 54 * v, sd, .056) for u in np.linspace(-1, 1, 9)])
        E.grid("gear", G, gd, "gold", "body", .015, out=(0, cy, zz(725)))
        E.tube("gear", [G[i][0] for i in range(9)] + [G[i][8] for i in range(8, -1, -1)], .012, "#f0c768", "metal", "body", 6)
        # สายรัดใหญ่สองเส้น ห่วง เชือก
        for px in (684, 766):
            Q = [E.ray([0, cy, zz(px)], [sd * math.sin(a), math.cos(a), 0]) for a in np.linspace(1.12, 3.14, 22)]
            pts = np.array([h[0] + np.array([sd * math.sin(a), math.cos(a), 0]) * .066 for h, a in zip(Q, np.linspace(1.12, 3.14, 22))])
            E.grid("gear", [[p + [0, 0, .075 - .01], p + [0, 0, -.065]] for p in pts], lt, "leather", "body", .016, out=(0, cy, zz(px)))
            q = pts[3]
            E.tube("gear", [q + [sd * .03, .09 * math.cos(a), .085 * math.sin(a)] for a in np.linspace(0, 6.283, 17)], .013, gd, "metal", "body", 7)
            up = [E.ray([0, cy, zz(px + k * 5)], [sd * math.sin(.62), math.cos(.62), 0])[0] + np.array([sd * .58, .81, 0]) * .12 for k in (-1, 1)]
            for u in up:
                for t in (-1, 1):
                    E.tube("gear", [u + [0, .05, 0], (u + q) / 2 + [sd * .10, .04, t * .016], q + [sd * .035, .08, t * .02]], .021, "#a98f62", "straw", "body", 7, sub=4)
        # สายท้ายกับกระพรวน
        S1, N1, _ = E.strap("gear", [g(806, 414, 78 * sd)] + [E.ray([0, (671 - py) / 100, zz(838)], [sd * math.cos(q), 0, -math.sin(q)])[0] for q, py in ((.0, 428), (.3, 435), (.6, 442), (.85, 447), (1.05, 450), (1.22, 451), (1.36, 450))], .10, lt, off=.022, n=42, thick=.02, bind="body", stud=(4, .022))
        E.strap("gear", [g(838, 360, 30 * sd), g(852, 392, 62 * sd), g(846, 430, 80 * sd)], .09, lt, off=.03, n=18, thick=.02, bind="body", stud=(4, .02))
        for i in (10, 18, 28):
            E.bell("gear", S1[i] + N1[i] * .06 - [0, .04, 0], .16, "body")
        # สายอก
        S2, N2, B2 = E.strap("gear", [g(652, 380, 70 * sd), g(620, 414, 78 * sd), g(585, 452, 62 * sd), g(562, 482, 28 * sd), g(556, 492, 0)], .12, lt, off=.014, n=30, thick=.02, bind="body", stud=(5, .024))
        for i in (11, 16, 21):
            E.bell("gear", S2[i] + N2[i] * .07 - [0, .06, 0], .17, "body")
        # พู่จามรีขาวข้างขมับ
        a, n = E.near(g(545, 352, 40 * sd))
        b, n2 = E.near(g(541, 392, 52 * sd))
        q0, q1 = a + n * .03, b + n2 * .10
        E.tube("gear", [q0, (q0 + q1) / 2 + n2 * .04, q1], .017, "#a98f62", "straw", "head", 7, sub=3)
        E.lathe("gear", [(.02, .03), (.055, .02), (.06, -.02), (.045, -.05)], q1, gd, "metal", "head", 12)
        E.tuft("gear", q1 - [0, .03, 0], .52, "#efe6d2", "head", 14, .20)
        # สนับแข้งทอง + กำไลกระพรวน
        for q, cx, y0, y1, fr in (("lowF", 610, 574, 628, 1), ("lowB", 872, 594, 636, 1)):
            bn = q + ("L" if sd > 0 else "R")
            G = []
            for v in np.linspace(0, 1, 7):
                py = y0 + (y1 - y0) * v
                row = []
                for u in np.linspace(-1, 1, 9):
                    pk = (1 - abs(u)) * (14 if v < .01 else 6 if v < .2 else 0) * (1 - v)
                    d = np.array([math.sin(u * 1.0), 0, math.cos(u * 1.0)])
                    o = g(cx, py - pk, 45 * sd)
                    h = E.bvh.ray_cast(Vector(o), Vector(d), .8)
                    row.append(np.array(h[0]) + d * (.035 + .02 * (1 - abs(u))) if h[0] else o + d * .28)
                G.append(row)
            G = np.array(G)
            o = g(cx, (y0 + y1) / 2, 45 * sd)
            E.grid("gear", G, gd, "gold", bn, .018, out=o)
            ring = [G[0][j] for j in range(9)] + [G[i][8] for i in range(1, 7)] + [G[6][j] for j in range(7, -1, -1)] + [G[i][0] for i in range(5, -1, -1)]
            E.tube("gear", ring, .013, "#f0c768", "metal", bn, 6)
            E.stud("gear", G[3][4], (0, 0, 1), .06, bn)
            for yy in (y0 + 12, y1 - 8):
                rr = []
                for a in np.linspace(0, 6.283, 25)[:-1]:
                    d = np.array([math.sin(a), 0, math.cos(a)])
                    h = E.bvh.ray_cast(Vector(g(cx, yy, 45 * sd)), Vector(d), .5)
                    rr.append((np.array(h[0]) if h[0] else g(cx, yy, 45 * sd) + d * .27) + d * .014)
                E.grid("gear", [[p + [0, .045, 0] for p in rr], [p - [0, .045, 0] for p in rr]], lt, "leather", bn, .014, loop=True, out=o)
            if q == "lowF":
                for a in np.linspace(0, 6.283, 15)[:-1]:
                    d = np.array([math.sin(a), 0, math.cos(a)])
                    h = E.bvh.ray_cast(Vector(g(cx, 638, 45 * sd)), Vector(d), .5)
                    p = (np.array(h[0]) if h[0] else g(cx, 638, 45 * sd) + d * .27) + d * .03
                    E.lathe("gear", [(.001, .04), (.030, .024), (.040, 0), (.030, -.024), (.001, -.04)], p, gd, "metal", bn, 8)
    # เกราะหน้าผาก
    C0 = g(528, 408)
    prof = [(1.95, 17), (1.72, 31), (1.45, 40), (1.15, 42), (.85, 42), (.55, 37), (.28, 27), (.05, 24), (-.14, 19), (-.32, 11), (-.46, 2)]
    rows = []
    for a, w in prof:
        d = np.array([0, math.sin(a), math.cos(a)])
        rows.append([E.ray(C0 + [w * u / 100, 0, 0], d)[0] + d * .035 for u in np.linspace(-1, 1, 13)])
    G = crom(np.array(rows).reshape(len(rows), -1), 3).reshape(-1, 13, 3)
    for _ in range(4):
        G[:, 1:-1] = G[:, 1:-1] * .5 + (G[:, 2:] + G[:, :-2]) * .25
        G[1:-1] = G[1:-1] * .5 + (G[2:] + G[:-2]) * .25
    for i in range(G.shape[0]):                            # ดันให้พ้นผิวหลังเกลี่ย
        for j in range(13):
            d = G[i, j] - C0
            l = np.linalg.norm(d)
            h = E.ray(C0, d)[0] - C0
            G[i, j] = C0 + d / l * max(l, np.linalg.norm(h) + .026)
    E.grid("gear", G, "#d9a23f", "gold", "head", .02, out=C0)
    fw = (G - C0) / np.linalg.norm(G - C0, axis=2)[..., None]
    for j, w in ((0, .016), (12, .016), (2, .008), (10, .008)):
        E.tube("gear", G[:, j] + fw[:, j] * .006, w, "#f0c768", "metal", "head", 7)
    E.stud("gear", G[15, 6] + fw[15, 6] * .004, fw[15, 6], .085, "head")
    E.stud("gear", G[15, 6] + fw[15, 6] * .055, fw[15, 6], .035, "head", "#a5231c")
    for i, j, r in ((8, 3, .06), (8, 9, .06), (20, 6, .045), (24, 6, .035), (14, 1, .03), (14, 11, .03)):
        E.stud("gear", G[i, j] + fw[i, j] * .004, fw[i, j], r, "head")
    for i, j, h in ((30, 6, .2), (27, 1, .13), (27, 11, .13)):
        E.bell("gear", G[i, j] + fw[i, j] * .03, h, "head")
    # ---------- สัปคับ ----------
    top = 2.0
    Y = lambda py: (671 - py) / 100
    W, z0, z1 = .74, zz(656), zz(778)
    zc = (z0 + z1) / 2
    L = z0 - z1
    fl = Y(326)
    E.box("howdah", (0, fl, zc), (W * 2 + .10, .09, L + .08), wd, "wood")
    E.box("howdah", (0, fl - .055, zc), (W * 2 + .02, .04, L + .02), gd, "gold")
    for sd in (1, -1):
        for zq in (z0 - .10, zc, z1 + .10):
            # ขาแคร่ทองโค้ง
            E.tube("howdah", [(sd * (W - .06), fl - .06, zq), (sd * (W + .03), fl - .18, zq), (sd * (W - .02), fl - .34, zq), (sd * (W - .10), fl - .46, zq), (sd * (W - .02), fl - .52, zq)], [.05, .065, .045, .035, .05], gd, "gold", "body", 9, sub=4)
        E.box("howdah", (sd * (W - .06), fl - .50, zc), (.08, .06, L - .06), wd, "wood")
        for a, b in ((z0 - .10, zc), (zc, z1 + .10)):
            E.tube("howdah", [(sd * W, fl - .16, a), (sd * W, fl - .08, a + (b - a) * .25), (sd * W, fl - .07, (a + b) / 2), (sd * W, fl - .08, a + (b - a) * .75), (sd * W, fl - .16, b)], .03, gd, "gold", "body", 7, sub=3)
        # ผนังข้าง ราว ช่องลายทอง
        E.box("howdah", (sd * W, fl + .24, zc), (.05, .36, L - .08), wd, "wood")
        for k in (-1, 1):
            E.box("howdah", (sd * (W + .028), fl + .235, zc + k * L * .235), (.022, .25, L * .40), gd, "gold")
        for yy, hh in ((.075, .05), (.42, .05), (.56, .045)):
            E.box("howdah", (sd * W, fl + yy, zc), (.075, hh, L), wd if hh < .05 else "#8f5a2c", "wood")
        for k in range(9):
            E.lathe("howdah", [(.012, 0), (.020, .03), (.012, .05), (.018, .09), (.012, .12)], (sd * W, fl + .43, z1 + .09 + (L - .18) * k / 8), gd, "metal", "body", 6)
        for zq in (z0, z1):
            E.box("howdah", (sd * W, fl + .32, zq), (.10, .62, .10), wd, "wood")
            E.lathe("howdah", [(.058, 0), (.062, .02), (.036, .04), (.05, .075), (.046, .10), (.022, .15), (.010, .20), (.001, .23)], (sd * W, fl + .63, zq), gd, "metal", "body", 10)
        # โล่
        o = np.array([sd * (W + .10), fl + .28, zc + .12])
        E.lathe("howdah", [(.36, .0), (.365, .02), (.30, .055), (.16, .085), (.10, .09), (.085, .12), (.04, .16), (.001, .175)], o, "#8a6a35", "metal", "body", 24, (sd, 0, 0))
        E.lathe("howdah", [(.345, .025), (.37, .032), (.375, .0), (.36, -.01)], o, gd, "metal", "body", 24, (sd, 0, 0))
        for k in range(8):
            a = k * .785
            E.stud("howdah", o + [sd * .062, .26 * math.sin(a), .26 * math.cos(a)], (sd, 0, 0), .022, "body")
        # หอกพาดเฉียง
        for k in range(3):
            A, B_ = np.array([sd * (W + .06 + k * .03), fl + .05 + k * .05, z0 - .05 - k * .10]), np.array([sd * (W + .06 + k * .03), fl + .78 + k * .10, z1 - .42 - (2 - k) * .10])
            E.tube("howdah", [A, B_], .017, "#5a2a18", "wood", "body", 7)
            d = (B_ - A) / np.linalg.norm(B_ - A)
            E.lathe("howdah", [(.018, -.04), (.026, 0), (.018, .03)], B_, gd, "metal", "body", 8, d)
            E.lathe("howdah", [(.012, 0), (.040, .09), (.030, .20), (.001, .36)], B_, "#d3d8dc", "metal", "body", 8, d, .35)
    # ผนังหน้าเตี้ยสองข้าง เปิดกลาง พนักหลังทรงซุ้ม
    for sd in (1, -1):
        E.box("howdah", (sd * .50, fl + .24, z0), (.44, .36, .05), wd, "wood")
        E.box("howdah", (sd * .50, fl + .24, z0 + .028), (.30, .24, .022), gd, "gold")
        E.box("howdah", (sd * .50, fl + .56, z0), (.44, .045, .07), wd, "wood")
        E.box("howdah", (sd * .28, fl + .30, z0), (.07, .56, .07), wd, "wood")
        E.box("howdah", (sd * .50, fl + .24, z1), (.44, .36, .05), wd, "wood")
        E.box("howdah", (sd * .50, fl + .24, z1 - .028), (.30, .24, .022), gd, "gold")
        E.box("howdah", (sd * .50, fl + .56, z1), (.44, .045, .07), wd, "wood")
    og = [(-.32, .02), (-.33, .45), (-.31, .62), (-.24, .74), (-.12, .82), (-.04, .90), (0, .98)]
    og = og + [(-x, y) for x, y in og[-2::-1]]
    for sc, dz, col, kd, tk in ((1, 0, wd, "wood", .05), (.82, .020, gd, "gold", .015)):
        for sg in (1, -1) if sc < 1 else (1,):
            zq = z1 + dz * sg + (.025 if sc == 1 else (.016 if sg > 0 else -.034))
            G = [[np.array([x * sc * u, fl + (.05 if sc == 1 else .12) + (y - .02) * sc * v, zq]) for (x, y) in og for u, v in [(1, t)]] for t in (0, .35, .7, 1)]
            E.grid("howdah", G, col, kd, "body", tk, out=(0, fl + .4, zq - sg))
    E.tube("howdah", [(x, fl + y + .03, z1) for x, y in og], .026, gd, "metal", "body", 8, sub=2)
    E.lathe("howdah", [(.03, 0), (.05, .03), (.02, .06), (.03, .09), (.001, .2)], (0, fl + 1.0, z1), gd, "metal", "body", 10)
    E.box("howdah", (0, fl + .09, zc), (1.30, .10, L - .14), "#7d2a20", "brocade", bev=.4)
    # ธง
    for sd in (1, -1):
        a = np.array([sd * (W - .02), fl + .05, z1 - .06])
        d = np.array([sd * .16, 1, -.20])
        d /= np.linalg.norm(d)
        E.tube("howdah", [a, a + d * 2.5], .022, "#5a2a18", "wood", "body", 8)
        E.lathe("howdah", [(.022, -.03), (.034, 0), (.02, .03), (.045, .12), (.03, .22), (.001, .36)], a + d * 2.5, "#d3d8dc", "metal", "body", 8, d, .45)
        rows = []
        for u in np.linspace(0, 1, 9):
            sp = .30 * (1 - u * .15)
            mid = a + d * (2.12 - u * .10) + np.array([sd * .05 * math.sin(u * 7), 0, -1.15 * u])
            f = max(0, (u - .55) / .45)
            rows.append([mid + d * sp * v * (1 + .1 * f) + [sd * .035 * math.sin(u * 9 + v), 0, (-.18 * abs(v) if u == 1 else 0) + .42 * f * (1 - abs(v))] for v in np.linspace(-1, 1, 7)])
        E.grid("howdah", rows, "#b3261d", "cloth", "body", .006, out=(0, 4, -1))
        for j in (0, 6):
            E.tube("howdah", [r[j] for r in rows], .012, gd, "metal", "body", 5)
        E.stud("howdah", rows[2][3] + [sd * .01, 0, 0], (sd, 0, 0), .10, "body")
    return E.finish()
