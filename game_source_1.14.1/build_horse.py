# build_horse.py : ม้าศึกตาม ref S__14098468 (ขุน-หลวง) และ S__14098469 (พระ-พระยา)
def sculpt_horse(vox=1.6):
    s = Sculpt([(-84, 84), (165, 682), (355, 942)], vox)
    c = s.chain
    # ลำตัว
    c([(562, 388, 0, 86, 56), (640, 390, 0, 95, 66), (720, 395, 0, 89, 69), (790, 387, 0, 80, 66), (850, 376, 0, 71, 60)], 18)
    c([(598, 306, 0, 17, 11), (640, 306, 0, 17, 13), (690, 318, 0, 15, 16)], 26)
    c([(815, 316, 0, 14, 22), (870, 326, 0, 16, 20), (900, 345, 0, 15, 12)], 24)
    # อก คอ
    c([(530, 420, 20, 38, 30), (556, 446, 26, 32, 28)], 16)
    c([(592, 352, 0, 76, 40), (545, 320, 0, 61, 32), (505, 280, 0, 47, 26), (468, 243, 0, 37, 23)], 20)
    c([(468, 216, 0, 11, 7), (520, 226, 0, 12, 8), (572, 260, 0, 13, 9), (608, 294, 0, 13, 10)], 16)
    c([(476, 268, 15, 12, 9), (520, 335, 22, 18, 12), (536, 385, 26, 20, 14)], 12)
    # หัว
    c([(450, 243, 0, 35, 27), (427, 273, 0, 29, 23.5), (404, 303, 0, 21, 16), (391, 325, 0, 18.5, 17)], 12)
    c([(440, 214, 0, 14, 18), (420, 240, 0, 11, 19), (398, 285, 0, 8, 12), (385, 312, 0, 7, 13)], 9)
    c([(458, 274, 13, 29, 13), (440, 292, 12, 19, 10)], 7)
    c([(434, 246, 25, 9.5, 7), (424, 252, 24, 7, 6)], 6)
    c([(432, 270, 23, 4, 4), (406, 291, 14.5, 3, 3)], 6)
    c([(380, 322, 12, 9.5, 7.5)], 6)
    c([(398, 340, 0, 9, 11), (410, 333, 0, 9, 11)], 7)
    c([(431, 254.5, 31, 5.6, 6)], 2.5, True)
    c([(376.5, 322, 18, 4.6, 6)], 2.5, True)
    c([(374, 339, 14, 1.3, 14), (400, 333, 14, 1.2, 14)], 2, True)
    # หู
    c([(454, 212, 17, 9, 8), (449, 197, 21, 9, 7.5), (443, 178, 21, 1.6, 1.6)], 5)
    c([(446, 206, 25, 4.4, 5), (441, 194, 25.5, 5, 5), (438, 182, 23, 1, 1)], 2.5, True)
    # ขาหน้า
    c([(604, 330, 36, 26, 15), (572, 385, 45, 36, 19), (548, 424, 47, 27, 21)], 6)
    c([(612, 372, 46, 24, 16), (607, 440, 50, 30, 18)], 6)
    c([(580, 452, 45, 34, 23), (581, 495, 43, 24, 18.5), (580, 532, 41, 17, 14.5), (580, 552, 40, 15, 13.5)], 10)
    c([(577, 566, 40, 16, 14.5), (582, 578, 40, 14.5, 13)], 6)
    c([(582, 584, 40, 11, 10.5), (582, 622, 40, 10.5, 10)], 6)
    c([(590, 580, 40, 5.5, 5), (591, 628, 40, 5.5, 5)], 5)
    c([(583, 636, 40, 13.5, 12.3)], 6)
    c([(592, 643, 40, 5.5, 6)], 5)
    c([(577, 648, 40, 11.5, 11.8), (571, 656, 40, 13, 13)], 6)
    c([(571, 657, 40, 15.5, 15), (565, 673, 40, 20.5, 18)], 2.2)
    # ขาหลัง
    c([(842, 356, 33, 50, 30), (858, 400, 42, 58, 27), (845, 438, 48, 45, 25)], 7)
    c([(892, 388, 31, 31, 24), (886, 440, 41, 26, 21)], 7)
    c([(826, 448, 47, 25, 17)], 11)
    c([(852, 470, 44, 35, 20), (876, 502, 42, 24, 16), (896, 530, 40, 15.5, 13)], 10)
    c([(897, 468, 40, 13, 10), (912, 510, 40, 9.5, 8), (922, 536, 40, 7.5, 7.5)], 9)
    c([(906, 546, 40, 15.5, 13.5), (911, 560, 40, 13.5, 12)], 7)
    c([(912, 566, 40, 11.5, 10.8), (916, 620, 40, 11, 10.5)], 6)
    c([(921, 560, 40, 5.5, 5), (925, 627, 40, 5.5, 5)], 5)
    c([(918, 635, 40, 14, 12.6)], 6)
    c([(927, 642, 40, 5.5, 6)], 5)
    c([(911, 648, 40, 11.8, 12), (904, 656, 40, 13, 13)], 6)
    c([(904, 657, 40, 15.5, 15), (898, 673, 40, 20.5, 18)], 2.2)
    s.ground(674.5)
    return s


def build_horse():
    leg = lambda q, sd: [("leg" + q, "body", (585, 430, 42 * sd), [(585, 430, 44 * sd), (580, 560, 40 * sd)], 24), ("low" + q, "leg" + q, (580, 566, 40 * sd), [(580, 578, 40 * sd), (582, 632, 40 * sd)], 14), ("foot" + q, "low" + q, (583, 636, 40 * sd), [(580, 644, 40 * sd), (567, 672, 40 * sd)], 14)]
    hin = lambda q, sd: [("leg" + q, "body", (850, 375, 36 * sd), [(850, 400, 48 * sd), (838, 446, 48 * sd)], 38), ("mid" + q, "leg" + q, (836, 452, 44 * sd), [(850, 468, 44 * sd), (902, 538, 40 * sd)], 24), ("low" + q, "mid" + q, (908, 545, 40 * sd), [(909, 556, 40 * sd), (917, 632, 40 * sd)], 14), ("foot" + q, "low" + q, (918, 636, 40 * sd), [(913, 646, 40 * sd), (900, 672, 40 * sd)], 14)]
    H = Beast("horse", 720, 674, 263, [("body", None, (730, 390), [(585, 385), (870, 370)], 74), ("neck", "body", (590, 340), [(568, 330), (490, 258)], 44), ("head", "neck", (466, 236), [(456, 238), (385, 330)], 30), ("tail", "body", (900, 338), [(903, 340), (930, 420), (935, 560)], 8)] + leg("FL", 1) + leg("FR", -1) + hin("BL", 1) + hin("BR", -1))
    g = H.g

    def paint(V, N):
        px, py, x = 720 - V[:, 2] * 263, 674 - V[:, 1] * 263, np.abs(V[:, 0]) * 263
        st = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
        mix = lambda a, b, t: a * (1 - t[:, None]) + b * t[:, None]
        c = np.tile(srgb("#8a4a24"), (len(V), 1)) * (1 + .13 * noise3(V, 7, 1) + .06 * noise3(V, 24, 2))[:, None]
        c = mix(c, srgb("#5f2c14") * np.ones_like(c), st(350, 300, py) * (px > 590) * .5)
        c = mix(c, srgb("#a8683a") * np.ones_like(c), st(430, 480, py) * (px > 600) * (px < 850) * (x < 52) * .55)
        c = mix(c, srgb("#1d120d") * np.ones_like(c), st(500, 575, py + 7 * noise3(V, 14, 3)))
        mz = np.hypot(px - 382, py - 332)
        c = mix(c, srgb("#2f2623") * np.ones_like(c), st(46, 18, mz) * (px < 440))
        c = mix(c, srgb("#0d0807") * np.ones_like(c), st(8, 4, np.hypot(px - 377, py - 322)) * (x > 12))
        c = mix(c, srgb("#2a1610") * np.ones_like(c), st(11, 6, np.hypot(px - 431, py - 254)) * (x > 24) * .9)
        c = mix(c, srgb("#3a1f14") * np.ones_like(c), st(212, 180, py) * (px < 470) * .7)
        hf = ((px < 595) & (px > 540) & (py > 655 + (px - 570) * .10) | (px > 872) & (py > 655 + (px - 903) * .10)) & (py > 640)
        c[hf] = srgb("#4a3e35") * (1 + .25 * np.sin(py[hf] * 1.9))[:, None]
        return c
    H.skin(sculpt_horse(), paint, "fur", (9000, 2600))
    # ตา
    for sd in (1, -1):
        H.lathe("body", [(.001, .0262), (.0075, .0252), (.010, .0243), (.0175, .019), (.0225, .010), (.024, 0)], g(431.5, 254.5, 25.5 * sd), "#1a0c06", "eye", "head", 14, (sd, .02, .28))
    R = random.Random(4)
    # แผงคอ
    top = [(462, 208), (490, 208), (520, 216), (550, 234), (580, 260), (604, 284)]
    C = crom([g(*p) for p in top], 6)
    for i, p in enumerate(C):
        for k in range(2):
            t = i / (len(C) - 1)
            sd = 1 if k else -1
            L = .085 + .05 * math.sin(t * 3.1) + R.random() * .02
            q = p + [0, .012, R.uniform(-.01, .01)]
            H.tube("mane", [q - [0, .02, 0], q + [sd * .014, .016, -.006], q + [sd * .034, -.02, -.016], q + [sd * .048, -L, -.028 - R.random() * .02]], [.012, .015, .014, .002], srgb("#1f130d") * R.uniform(.7, 1.5), "hair", "skin", 5, .55, 2)
    for k in range(7):
        x = (k - 3) * .011
        H.tube("mane", [g(452, 206) + [x * .5, .01, 0], g(436, 206) + [x, .024, 0], g(422, 222) + [x * 1.5, .012, 0], g(414, 246 + R.random() * 8) + [x * 1.7, 0, .004]], [.010, .013, .010, .002], srgb("#1f130d") * R.uniform(.8, 1.4), "hair", "head", 5, .6, 2)
    # หาง
    for k in range(26):
        a, r = R.random() * 6.28, math.sqrt(R.random())
        ox, oz = math.cos(a) * r, math.sin(a) * r
        L = R.uniform(-22, 14)
        w = lambda s_: (ox * s_, oz * s_)
        P = [g(900, 338)] + [g(px + w(s_)[1], py + (L if j > 2 else 0), w(s_)[0]) for j, (px, py, s_) in enumerate(((922, 344, 7), (940, 380, 12), (946, 450, 16), (944, 520, 17), (946, 580, 9)))]
        H.tube("A_tail", P, [.016, .022, .024, .024, .017, .002], srgb("#1c110c") * R.uniform(.7, 1.6), "hair", "tail", 5, .6, 3)
    H.tube("tail", [g(886, 334), g(905, 340), g(922, 356), g(934, 390)], [.03, .036, .034, .018], srgb("#3a1f14"), "fur", "tail", 8, sub=3)

    red, gd, lt, dk = "#8c231d", "#e2ab45", "#5a3520", "#35200f"
    zz = lambda px: (720 - px) / 263
    cy = (674 - 392) / 263
    # ---------- ผ้ารองอาน อาน โกลน (ทุกยศ) ----------
    def cloth(px0, px1, a1, off, col, kind, trim, piece, na=25, nz=15, tk=.010, w=.035):
        G = H.drape(zz(px0), zz(px1), -a1, a1, nz, na, cy, off)
        H.grid(piece, G, col, kind, "body", tk, out=(0, cy, zz((px0 + px1) / 2)))
        if trim:
            G2 = H.drape(zz(px0), zz(px1), -a1, a1, nz, na, cy, off + .005)
            for e in (G2[:, :1], G2[:, -1:]):
                pass
            z0, z1 = zz(px0), zz(px1)
            dz = w if z0 > z1 else -w
            for za, zb in ((z0 + .002, z0 - w), (z1 + w, z1 - .002)):
                H.grid(piece, H.drape(za, zb, -a1, a1, 3, na, cy, off + .006), trim, "gold", "body", .006, out=(0, cy, (z0 + z1) / 2))
            for sg in (1, -1):
                H.grid(piece, H.drape(z0, z1, sg * (a1 - w / .33), sg * a1, nz, 3, cy, off + .006), trim, "gold", "body", .006, out=(0, cy, (z0 + z1) / 2))
    cloth(612, 788, 1.88, .012, red, "brocade", gd, "tack")
    cloth(640, 712, 1.62, .026, "#6e1c1a", "brocade", gd, "tack", 21, 7, .008, .02)
    sz = lambda px, py, x=0: g(px, py, x)
    # อาน: หน้าตัดตามแนวยาว
    prof = [(632, 272, .80), (645, 279, .95), (668, 288, 1.08), (695, 291, 1.12), (725, 286, 1.08), (748, 274, .98), (766, 260, .82)]
    rows = []
    for px, py, am in prof:
        row = [H.ray([0, cy, zz(px)], [math.sin(t * am), math.cos(t * am), 0])[0] + np.array([math.sin(t * am), math.cos(t * am), 0]) * .040 for t in np.linspace(-1, 1, 13)]
        up = (674 - py) / 263 - row[6][1]
        rows.append([p + [0, up * math.cos(t * math.pi / 2) ** 1.3, 0] for p, t in zip(row, np.linspace(-1, 1, 13))])
    G = crom(np.array(rows).reshape(7, -1), 3).reshape(-1, 13, 3)
    H.grid("tack", G, "#7a4626", "leather", "body", .022, out=(0, cy, zz(700)))
    H.tube("tack", [G[-1][2], G[-1][4], G[-1][6], G[-1][8], G[-1][10]], .016, dk, "leather", "body", 8, sub=4)
    H.lathe("tack", [(.050, -.02), (.045, .02), (.030, .05), (.024, .08), (.029, .10), (.042, .118), (.043, .13), (.030, .145), (.001, .150)], G[3][6] - [0, .01, 0], gd, "metal", "body", 18, (0, 1, .22))
    for sd in (1, -1):
        G = []
        for px in np.linspace(640, 735, 19):
            t = (px - 640) / 95
            a1 = 1.05 + .05 + .60 * math.sin(math.pi * t) ** .55
            G.append([H.ray([0, cy, zz(px)], [sd * math.sin(a), math.cos(a), 0])[0] + np.array([sd * math.sin(a), math.cos(a), 0]) * .046 for a in np.linspace(.72, a1, 9)])
        H.grid("tack", G, "#6a3b20", "leather", "body", .010, out=(0, cy, zz(690)))
        # สายโกลนกับโกลน
        P = [H.ray([0, cy, zz(664)], [sd * math.sin(a), math.cos(a), 0])[0] + np.array([sd * math.sin(a), math.cos(a), 0]) * .058 for a in np.linspace(.9, 1.75, 7)]
        P.append(P[-1] - [-.006 * sd, .10, 0])
        H.grid("tack", [[p + [0, 0, -.018], p + [0, 0, .018]] for p in P], dk, "leather", "body", .006, out=(0, cy, zz(664)))
        o = P[-1] - [0, .01, 0]
        H.tube("tack", [o, o + [0, -.03, .035], o + [0, -.10, .062], o + [0, -.135, .066], o + [0, -.140, 0], o + [0, -.135, -.066], o + [0, -.10, -.062], o + [0, -.03, -.035], o], .0075, gd, "metal", "body", 7, sub=3)
        H.box("tack", o + [0, -.140, 0], (.05, .010, .125), gd, "metal")
        H.stud("tack", H.ray([0, cy, zz(640)], [sd * math.sin(1.0), math.cos(1.0), 0])[0] + np.array([sd * .84, .54, 0]) * .056, (sd * .84, .54, 0), .016, "body")
    # สายรัดท้อง
    H.strap("tack", [g(664, 392 - 97 * math.cos(a), 72 * math.sin(a)) for a in np.linspace(1.5, 2 * math.pi - 1.5, 9)], .055, dk, n=40, off=.004, bind="body")
    # ย่ามกับม้วนผ้าหลังอาน
    H.tube("tack", [sz(784, 288, -62), sz(784, 287, -56), sz(784, 284, 0), sz(784, 287, 56), sz(784, 288, 62)], [.03, .058, .06, .058, .03], "#b8a27c", "cloth", "body", 12, sub=3)
    for x in (-32, 32):
        H.lathe("tack", [(.060, -.012), (.064, 0), (.060, .012)], sz(784, 285.5, x), red, "cloth", "body", 14, (1, 0, 0))
    q, n = H.ray([0, cy, zz(806)], [-math.sin(1.32), math.cos(1.32), 0])
    H.box("tack", q + n * .055, (.075, .21, .19), "#6b4024", "leather", bev=.25)
    H.box("tack", q + n * .096 + [0, .045, 0], (.014, .13, .20), "#5b341b", "leather", bev=.3)
    H.stud("tack", q + n * .104 - [0, .01, 0], n, .014, "body")
    # ดาบคู่กับซองข้างซ้าย
    for i, (dx, col) in enumerate(((0, "#3e2415"), (17, "#5b2a1a"))):
        P = [H.ray([0, cy, zz(px + dx)], [1, (674 - py) / 263 - cy, 0])[0] * [0, 0, 0] + [max(.25, H.ray([0, (674 - py) / 263, zz(px + dx)], [1, 0, 0])[0][0]) + .055 + i * .012, (674 - py) / 263, zz(px + dx)] for px, py in ((792, 305), (772, 345), (742, 398), (715, 438), (700, 456))]
        H.tube("tack", P, [.021, .022, .021, .018, .014], col, "leather", "body", 8, .6, 3)
        d = (P[0] - P[1]) / np.linalg.norm(P[0] - P[1])
        for t, rr in ((0, .027), (.02, .024)):
            H.lathe("tack", [(rr * .8, -.012), (rr, 0), (rr * .8, .012)], P[0] + d * t, gd, "metal", "body", 10, d)
        H.lathe("tack", [(.036, .036), (.038, .042), (.012, .048)], P[0], gd, "metal", "body", 12, d)
        H.tube("tack", [P[0] + d * .045, P[0] + d * .23], [.013, .0145], red if i else "#2c1a10", "cloth", "body", 8)
        H.lathe("tack", [(.012, .225), (.019, .24), (.017, .26), (.001, .285)], P[0], gd, "metal", "body", 10, d)
        H.lathe("tack", [(.001, -.03), (.013, -.01), (.018, .03)], P[-1], gd, "metal", "body", 8, d)
    # ---------- บังเหียน ----------
    for sd in (1, -1):
        X = lambda *p: [g(px, py, x * sd) for px, py, x in p]
        H.strap("tack", X((452, 208, 10), (456, 236, 27), (446, 270, 27), (425, 300, 18), (412, 318, 14)), .017, red, off=.003, thick=.005)
        H.strap("tack", X((440, 222, 0), (446, 232, 24), (456, 240, 27)), .015, dk, off=.003, thick=.005)
        H.strap("tack", X((400, 278, 0), (404, 290, 16), (418, 306, 17), (424, 315, 0)), .016, dk, off=.003, thick=.005)
        H.strap("tack", X((462, 240, 27), (472, 282, 22), (468, 302, 0)), .016, dk, off=.003, thick=.005)
        q, n = H.near(g(458, 240, 40 * sd))
        H.stud("tack", q + n * .008, n, .022, "head")
        q, n = H.near(g(411, 322, 30 * sd))
        H.tube("tack", [q + n * .012 + [0, .022 * math.cos(a), .022 * math.sin(a)] for a in np.linspace(0, 6.283, 13)], .0045, gd, "metal", "head", 6)
        # สายบังเหียนถักแดงวกไปหาอาน
        P = [q + n * .016, g(440, 345, 30 * sd), g(490, 362, 45 * sd), g(545, 352, 52 * sd), g(600, 322, 40 * sd), g(632, 292, 14 * sd)]
        for i in range(1, 5):
            a, nn = H.near(P[i])
            if (P[i] - a) @ nn < .02:
                P[i] = a + nn * .02
        H.tube("tack", P, .0095, "#a32c22", "cloth", lambda V: np.array([rein(H, v) for v in V]), 7, sub=6)
    # ---------- ชุด A: หนังตอกหมุด / ชุด B: เกล็ดทอง ----------
    for S, plate, pk, stl, tr in (("A", "#6a4026", "leather", "#57331d", "#b98a45"), ("B", "#d6a03c", "scale", "#7e1f1a", "#f0c25a")):
        nm = S + "_bard"
        # หน้ากากม้า
        P = [(446, 204), (430, 211), (418, 226), (409, 248), (401, 270), (392, 292), (384, 312)]
        hw = [16, 25, 28, 24, 17, 13.5, 13]
        rows = []
        for (px, py), w in zip(P, hw):
            row = []
            for t in np.linspace(-1, 1, 13):
                d = np.array([0, .50, .62])
                h, n = H.ray(g(px + 18, py + 14, w * t), d)
                row.append(h + n * .012)
            rows.append(row)
        G = crom(np.array(rows).reshape(7, -1), 3).reshape(-1, 13, 3)
        for _ in range(3):
            G[:, 1:-1] = G[:, 1:-1] * .5 + (G[:, 2:] + G[:, :-2]) * .25
            G[1:-1] = G[1:-1] * .5 + (G[2:] + G[:-2]) * .25
        cc = g(440, 270)
        for i in range(G.shape[0]):
            for j in range(13):
                d = G[i, j] - cc
                l = np.linalg.norm(d)
                G[i, j] = cc + d / l * max(l, np.linalg.norm(H.ray(cc, d)[0] - cc) + .009)
        H.grid(nm, G, "#7d6440" if S == "A" else "#8d8f92", "metal", "head", .007, out=cc)
        fw = (G - cc) / np.linalg.norm(G - cc, axis=2)[..., None]
        for j in (0, 12):
            H.tube(nm, G[:, j] + fw[:, j] * .002, .0055, tr, "metal", "head", 6)
        H.tube(nm, G[-1] + fw[-1] * .002, .0055, tr, "metal", "head", 6)
        H.tube(nm, G[0] + fw[0] * .002, .0055, tr, "metal", "head", 6)
        # ลายหน้าผาก: ข้าวหลามตัดกับแถบกลาง
        for i0, i1, w in ((2, 8, 3), (8, 17, 2)):
            q = [[G[i, 6 + 0] * (1 - f) + G[i, 6 + sg * w] * f + fw[i, 6] * .006 for sg, f in ((-1, 1), (-1, .5), (1, 0), (1, .5), (1, 1))] for i in range(i0, i1)]
            m = len(q) - 1
            q = [[r[2] + (x - r[2]) * max(.03, 1 - abs(k / m * 2 - 1)) for x in r] for k, r in enumerate(q)]
            H.grid(nm, q, tr, "gold", "head", .006, out=cc)
        H.stud(nm, G[5, 6] + fw[5, 6] * .010, fw[5, 6], .013, "head", "#a5231c")
        # พู่หัว
        o = g(450, 206)
        H.lathe(nm, [(.018, 0), (.022, .01), (.013, .025), (.012, .06), (.018, .072), (.021, .085), (.012, .10)], o, gd, "metal", "head", 12, (0, 1, .18))
        for k in range(30):
            a, r = R.random() * 6.28, math.sqrt(R.random())
            b = o + [0, .085, .015]
            l = R.uniform(.75, 1.1)
            H.tube(nm, [b, b + [math.cos(a) * r * .02, .07 * l, .01 + math.sin(a) * .015 * r], b + [math.cos(a) * r * .045, .125 * l, -.035 * l + math.sin(a) * .03 * r], b + [math.cos(a) * r * .06, .10 * l, -.13 * l], b + [math.cos(a) * r * .07, .005 + .05 * R.random(), -.21 * l]], [.006, .012, .014, .011, .001], srgb("#b3261d") * R.uniform(.6, 1.35), "hair", "head", 5, .5, 3)
        # เกราะคอ: แผ่นซ้อน 7 แผ่น
        NK = [(484, 252), (500, 266), (518, 281), (536, 296), (554, 312), (573, 329), (592, 345), (606, 356)]
        ax = crom([g(*p) for p in NK], 1)
        for i in range(7):
            c0, c1 = ax[i], ax[i + 1]
            T = (c1 - c0) / np.linalg.norm(c1 - c0)
            up = np.cross([1, 0, 0], T)
            up = up * np.sign(up[1])
            rows = []
            for f, o_ in ((-.12, .026), (0, .024), (.5, .029), (1.0, .036), (1.10, .034)):
                c_ = c0 + (c1 - c0) * f
                rows.append([H.ray(c_, math.sin(a) * np.array([1., 0, 0]) + math.cos(a) * up)[0] + (math.sin(a) * np.array([1., 0, 0]) + math.cos(a) * up) * o_ for a in np.linspace(-1.32, 1.32, 21)])
            H.grid(nm, rows, plate, pk, "neck", .008, out=c0)
            H.grid(nm, [[p + (p - c1) / np.linalg.norm(p - c1) * .003 for p in rows[3]], [p + (p - c1) / np.linalg.norm(p - c1) * .004 for p in rows[4]]], tr, "metal", "neck", .006, out=c0)
            for j in (2, 6, 14, 18):
                n = rows[2][j] - (c0 + c1) / 2
                H.stud(nm, rows[2][j] + n / np.linalg.norm(n) * .001, n, .0085, "neck")
        # ชายผ้าแดงใต้เกราะคอ
        for sd in (1, -1):
            for i in range(6):
                c0, c1 = ax[i], ax[i + 1]
                T = (c1 - c0) / np.linalg.norm(c1 - c0)
                up = np.cross([1, 0, 0], T)
                up = up * np.sign(up[1])
                rr = lambda a, c_: H.ray(c_, sd * math.sin(a) * np.array([1., 0, 0]) + math.cos(a) * up)[0] + sd * np.array([.013, 0, 0])
                H.grid(nm, [[rr(1.22, c0), rr(1.22, (c0 + c1) / 2), rr(1.22, c1)], [rr(1.40, c0), rr(1.58, (c0 + c1) / 2), rr(1.40, c1)]], red, "cloth", "neck", .004, out=c0)
        # เกราะอก
        P = [g(622, 312, 50), g(598, 342, 60), g(562, 375, 62), g(530, 398, 48), g(508, 412, 22), g(503, 416, 0)]
        P = P + [p * [-1, 1, 1] for p in P[-2::-1]]
        Q, N, B = H.strap(nm, P, .115, plate, pk if S == "A" else "gold", off=.012, n=54, thick=.010, bind="body")
        for sg in (1, -1):
            H.tube(nm, Q + B * sg * .055 + N * .002, .006, tr, "metal", "body", 6)
        m = len(Q) // 2
        H.stud(nm, Q[m] + N[m] * .002, N[m], .044, "body")
        for i in (6, 12, 18, 23):
            for k in (m - i, m + i):
                H.stud(nm, Q[k] + N[k] * .002, N[k], .024, "body")
        lo = np.sign((B[m] @ [0, -1, 0])) or 1
        H.bell(nm, Q[m] + B[m] * lo * .055 + N[m] * .012, .055, "body", (.15, "#a3241c"))
        for i in (7, 13, 19, 25):
            for k in (m - i, m + i):
                if 0 <= k < len(Q):
                    H.bell(nm, Q[k] + B[k] * lo * .057 + N[k] * .012, .052, "body")
        # เกราะท้าย: แผ่นโค้ง 5 แถบ + ชายแผ่นห้อย
        rump = [(796, 1.02), (816, 1.12), (836, 1.2), (856, 1.22), (876, 1.16), (894, .95)]
        c_ = lambda px: np.array([0, (674 - 385) / 263, zz(px)])
        for i in range(5):
            (p0, a0), (p1, a1) = rump[i], rump[i + 1]
            rows = []
            for f, o_ in ((-.1, .020), (0, .018), (.5, .021), (1.0, .028), (1.12, .025)):
                px, a_ = p0 + (p1 - p0) * f, a0 + (a1 - a0) * min(1, max(0, f))
                rows.append([H.ray(c_(px), [math.sin(a), math.cos(a), 0])[0] + np.array([math.sin(a), math.cos(a), 0]) * o_ for a in np.linspace(-a_, a_, 23)])
            H.grid(nm, rows, plate, pk, "body", .008, out=c_(p0))
            H.grid(nm, [[p + [0, .003, 0] for p in rows[3]], [p + [0, .003, 0] for p in rows[4]]], tr, "metal", "body", .005, out=c_(p0))
            for j in (3, 8, 14, 19):
                n = rows[2][j] - c_((p0 + p1) / 2)
                H.stud(nm, rows[2][j], n, .009, "body")
        for sd in (1, -1):
            H.strap(nm, [g(782, 348, 70 * sd), g(830, 354, 74 * sd), g(880, 358, 66 * sd), g(912, 364, 40 * sd), g(922, 368, 0)], .036, stl, off=.022, n=24, thick=.008, bind="body", stud=(5, .010))
            for i in range(4):
                p0, p1 = 816 + i * 23, 837 + i * 23
                for r in range(3):
                    y0, y1 = 366 + r * 21, 389 + r * 21
                    G = [[np.array([max(H.ray([0, (674 - (y0 + (y1 - y0) * v)) / 263, zz(px)], [sd, 0, 0])[0][0] * sd, .20) * sd + sd * (.024 - r * .003 + .006 * (1 - (u * 2 - 1) ** 2)), (674 - (y0 + (y1 - y0) * v + (3 * (1 - (u * 2 - 1) ** 2) if v > .9 else 0))) / 263, zz(px)]) for u, px in ((u, p0 + (p1 - p0) * u) for u in np.linspace(0, 1, 5))] for v in (0, .5, 1)]
                    H.grid(nm, G, plate, pk, "body", .006, out=(0, 1.1, zz(p0)))
                    H.tube(nm, [q + [sd * .002, 0, 0] for q in G[-1]], .0036, tr, "metal", "body", 5)
                q = G[-1][2]
                H.lathe(nm, [(.001, 0), (.006, -.012), (.017, -.04), (.008, -.064), (.001, -.085)], q + [sd * .004, 0, 0], tr, "metal", "body", 8, sx=.5)
        if S == "B":                                      # ถักหางแดง พู่ทอง
            path = crom([g(900, 340), g(920, 350), g(934, 385), g(938, 440), g(938, 500), g(937, 545)], 9)
            for k in range(3):
                ph = 2 * math.pi * k / 3
                P = [p + [.034 * math.sin(i * .62 + ph) * min(1, i / 6), 0, .020 * math.sin(i * 1.24 + 2 * ph) * min(1, i / 6)] for i, p in enumerate(path)]
                H.tube("B_tail", P, [.030, .038, .034, .030, .026], ("#8c231d", "#1c110c", "#2a1a12")[k], "hair", "tail", 7, .75)
            o = path[-1]
            H.lathe("B_tail", [(.030, .02), (.040, .012), (.042, 0), (.040, -.012), (.030, -.02)], o, gd, "metal", "tail", 14)
            H.tuft("B_tail", o - [0, .015, 0], .30, "#1f130d", "tail", 14, .19)
    return H.finish()


def rein(H, v):
    w = np.zeros(len(H.bn))
    t = np.clip((v[2] - .45) / .75, 0, 1)
    h = np.clip((v[2] - 1.0) / .2, 0, 1)
    w[H.bn.index("head")] = h
    w[H.bn.index("neck")] = (1 - h) * t
    w[H.bn.index("body")] = (1 - h) * (1 - t)
    return w
