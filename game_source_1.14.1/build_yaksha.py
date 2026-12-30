# build_yaksha.py : เศียรยักษ์ทวารบาล ออกแบบใหม่ พิกัดเทียบข้อต่อหัว หน่วยปั้นเป็นมิลลิเมตร
def yaksha_head():
    B = Beast("yakhead", 0, 0, 1000, [("body", None, (0, 0), [(0, 0), (-1, -300)], 100)])
    s = Sculpt([(-135, 135), (-310, 75), (-205, 95)], 2.1)
    c0 = s.chain
    c = lambda pts, k=14, cut=False: c0([(-z, -y, x, r, l) for x, y, z, r, l in pts], k, cut)
    c([(0, 170, 34, 98, 88)], 10)
    c([(0, 110, 72, 66, 76)], 40)
    c([(0, 20, 14, 60, 62), (0, -45, 8, 66, 74)], 26)
    c([(56, 122, 104, 27, 26)], 18)
    c([(0, 186, 126, 15, 15), (34, 200, 126, 14, 14), (72, 182, 92, 12, 12)], 14)
    c([(0, 172, 138, 15, 14), (0, 140, 166, 17, 17)], 14)
    c([(0, 130, 171, 15, 16), (21, 127, 156, 13.5, 12)], 8)
    c([(11, 119, 172, 5.5, 6)], 4, True)
    c([(0, 40, 116, 26, 30)], 20)
    c([(0, 82, 158, 15, 16), (34, 86, 144, 14, 15), (62, 98, 112, 7, 8)], 6, True)
    c([(0, 102, 157, 8, 8), (32, 104, 147, 8, 8), (68, 108, 108, 6, 6)], 6)
    c([(0, 62, 148, 9.5, 9), (34, 66, 137, 9.5, 9), (66, 94, 106, 6, 6)], 6)
    c([(35, 160, 134, 21, 21)], 5, True)
    c([(18, 172, 140, 7, 7), (36, 180, 141, 7, 7), (56, 168, 122, 6, 6)], 6)
    c([(18, 148, 143, 6, 6), (36, 141, 142, 6, 6), (56, 154, 122, 5, 5)], 6)
    c([(90, 160, 20, 24, 9), (94, 128, 24, 15, 8)], 6)
    c([(99, 156, 24, 12, 6)], 4, True)

    def paint(V, N):
        x, y, z = np.abs(V[:, 0]) * 1000, V[:, 1] * 1000, V[:, 2] * 1000
        st = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
        mx = lambda a, b, t: a * (1 - t[:, None]) + srgb(b) * t[:, None]
        co = np.tile(srgb("#2c6f4e"), (len(V), 1)) * (1 + .10 * noise3(V, 40, 1))[:, None]
        co = mx(co, "#4f9a6c", st(30, 8, np.hypot(x - 56, y - 124)) * (z > 60) * .4)

        def seg(pts):
            d = np.full(len(V), 1e3)
            for a, b in zip(pts, pts[1:]):
                a, b = np.array(a, float), np.array(b, float)
                D = b - a
                P = np.c_[x, y]
                t = np.clip(((P - a) @ D) / (D @ D), 0, 1)
                d = np.minimum(d, np.linalg.norm(P - a - D * t[:, None], axis=1))
            return d
        fr = z > 78
        d = seg([(0, 102), (32, 104), (68, 107), (68, 97), (34, 64), (0, 60)])
        co = mx(co, "#f0e4c6", st(13.5, 11.5, d) * fr)
        co = mx(co, "#a8241c", st(11.5, 8.5, d) * fr)
        co = mx(co, "#3a0f0c", ((y < 97) & (y > 68) & (x < 58) & (z < 146) & (z > 88) & (d > 9)) * 1.0)
        d = seg([(4, 192), (34, 207), (76, 188)])
        co = mx(co, "#f2c24e", st(13, 10, d) * (z > 60))
        co = mx(co, "#17120f", st(8.5, 6, d) * (z > 60))
        d = np.hypot((x - 36) * .85, y - 160)
        co = mx(co, "#f0e4c6", st(29, 27, d) * (z > 90))
        co = mx(co, "#8e1f18", st(26, 23, d) * (z > 90))
        for r in (18, 11):                                   # ก้นหอยแก้ม
            dd = np.abs(np.hypot(x - 60, y - 122) - r)
            co = mx(co, "#f0e4c6", st(2.4, 1.4, dd) * (z > 72))
        dd = np.hypot(x * 1.2, y - 40)
        co = mx(co, "#f2c24e", st(3, 1.4, np.abs(dd - 15)) * (z > 100))
        return co
    B.skin(s, paint, "fur", (17000,))
    q = B.body[0]
    n0 = len(q["P"])
    G = lambda x, y, z: np.array([x, y, z]) / 1000
    for sd in (1, -1):
        e = G(35 * sd, 160, 128)
        ax = (sd * .16, -.05, 1)
        B.lathe("all", [(.0004, .0215), (.007, .0205), (.014, .0165), (.019, .009), (.0215, 0), (.020, -.008)], e, "#f4efe0", "eye", "body", 20, ax)
        B.lathe("all", [(.0004, .0228), (.006, .0218), (.0105, .0195), (.0118, .0172)], e, "#c99320", "eye", "body", 18, ax)
        B.lathe("all", [(.0003, .0236), (.0045, .0228), (.0056, .0212)], e, "#080403", "eye", "body", 14, ax)
        # เขี้ยวใหญ่โค้งขึ้น เขี้ยวบนลง
        B.tube("all", [G(41 * sd, 66, 128), G(47 * sd, 84, 143), G(52 * sd, 106, 147), G(54 * sd, 130, 136)], [.0105, .0100, .0070, .0006], "#f3ead2", "eye", "body", 10, sub=5)
        B.tube("all", [G(29 * sd, 104, 142), G(30 * sd, 90, 150), G(31 * sd, 76, 150)], [.0065, .0055, .0005], "#f3ead2", "eye", "body", 8, sub=3)
        # จอนหูกนกทอง
        for k, (h, w) in enumerate(((.150, .040), (.105, .032), (.070, .026))):
            b = G((101 + k * 3) * sd, 150 - k * 34, 30 - k * 8)
            rows = []
            for u in np.linspace(0, 1, 11):
                zz = -.055 * u ** 1.4 + .030 * math.sin(u * 3.0) - k * .004
                ww = w * (math.sin(math.pi * min(1, .15 + u * .85)) ** .8) * (1 - u * .35)
                rows.append([b + np.array([sd * (.010 * math.sin(u * 2.6) + (.006 if v == 0 else 0)), h * u, zz + v * ww * .5]) for v in (-1, -.5, 0, .5, 1)])
            B.grid("all", rows, "#e8b34a", "gold", "body", .005, out=b - [sd, 0, 0])
        B.lathe("all", [(.0004, .022), (.010, .018), (.016, .006), (.012, -.004), (.0004, -.016), ], G(101 * sd, 112, 26), "#e8b34a", "metal", "body", 12, (0, -1, 0))
        B.stud("all", G(103 * sd, 146, 26), (sd, 0, 0), .014, "body", "#b0201c")
    for i in range(-4, 5):                                   # ฟัน
        x = i * 9.2
        z = 147 - abs(x) ** 1.8 * .012
        if abs(i) != 3:
            B.box("all", G(x, 92, z), (.0080, .013, .006), "#efe6cc", "eye", "body", bev=.35)
        B.box("all", G(x, 73, z - 3), (.0078, .011, .006), "#efe6cc", "eye", "body", bev=.35)
    # มงกุฎยอด
    gd, rd = "#e8b34a", "#8c1f18"
    L = lambda prof, col=gd, kind="gold", seg=26: B.lathe("all", [(r / 1000, y / 1000) for r, y in prof], (0, 0, .030), col, kind, "body", seg, sx=.94)
    L([(103, 206), (112, 208), (113, 216), (106, 222), (106, 232), (113, 236), (112, 244), (100, 247)])
    for k in range(22):                                      # กระจังรอบ
        a = 6.283 * k / 22
        h = .046 if k % 2 == 0 else .030
        d = np.array([math.sin(a) * .94, 0, math.cos(a)])
        t = np.array([math.cos(a), 0, -math.sin(a)])
        o = np.array([0, .240, .030]) + d * .110
        B.grid("all", [[o + [0, h * u, 0] + d * (.004 * (v == 0) + .010 * u) + t * v * .0145 * math.sin(math.pi * min(1, .32 + u * .70)) for v in (-1, 0, 1)] for u in np.linspace(0, 1, 6)], gd, "metal", "body", .003, out=o - d)
        if k % 2 == 0:
            B.stud("all", np.array([0, .227, .030]) + d * .1065, d, .0085, "body", rd if k % 4 else "#1f8f6c")
    y, r = 244, 98
    for k in range(6):
        h = 34 - k * 2.4
        L([(r, y), (r * .97, y + h * .30), (r * .88, y + h * .42)], rd if k % 2 == 0 else gd, "cloth" if k % 2 == 0 else "gold")
        L([(r * .86, y + h * .40), (r * .97, y + h * .52), (r * .97, y + h * .66), (r * .80, y + h * .84), (r * .76, y + h)])
        y, r = y + h, r * .76
    L([(r, y), (r * 1.25, y + 8), (r * .9, y + 18), (r * .55, y + 34), (r * .85, y + 44), (r * .5, y + 58), (r * .32, y + 96), (r * .5, y + 104), (r * .2, y + 122), (.5, y + 178)], gd, "metal", 14)
    P = Prop("yakhead")
    P.parts = B.parts
    P.parts.append(dict(piece="all", V=q["P"], F=[tuple(f) for f in q["F"].tolist()], U=q["U"], C=q["C"], kind="fur", bind="body"))
    r = P.done(.10, 24, 48)
    # ใช้ผิวละเอียดกำหนดแสงของเศียร
    ix = np.where(r["K"] == KIND.index("fur"))[0]
    r["N"][ix] = B.HN[[B.kd.find(p)[1] for p in r["P"][ix]]]
    return P
