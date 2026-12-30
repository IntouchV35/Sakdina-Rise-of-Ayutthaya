# build_final.py : ถ้ำเขาหินปูน พญางู ค้างคาว | ค่ายหลวงข้าศึก | เขตพระราชฐาน
RK = "#9a9284"


def _shell():
    s = Life("caveshell")                                     # โถงถ้ำมองจากข้างใน เพดานมีปล่องแสง
    s.old = 0
    nA, nT = 150, 60
    cx, cz, H = 6.0, -8.0, 23.0
    R = random.Random(11)
    ph = [R.uniform(0, 6.28) for _ in range(20)]
    V, U, F = [], [], []
    tites = [(R.uniform(0, 6.28), R.uniform(.52, .90), R.uniform(1.2, 4.2), R.uniform(.05, .10)) for _ in range(46)]
    for j in range(nT):
        t = j / (nT - 1)
        for i in range(nA + 1):
            a = (i % nA) / nA * 2 * math.pi
            # ขอบนอกเป็นวงรอบจุดกำเนิดโลก ไม่ใช่รอบปล่อง
            rb = 61 + 3.2 * math.sin(a * 3 + ph[0]) + 2.2 * math.sin(a * 5 + ph[1]) + 1.2 * math.sin(a * 11 + ph[2])
            ox, oz = rb * math.cos(a), rb * math.sin(a)
            rim = 6.2 + .8 * math.sin(a * 4 + ph[3]) + .5 * math.sin(a * 9 + ph[4])
            ix, iz = cx + rim * math.cos(a), cz + rim * math.sin(a)
            u = 1 - (1 - t ** 2.7) ** .52
            x, z = ox + (ix - ox) * u, oz + (iz - oz) * u
            y = -2.2 + (H + 2.2) * (1 - (1 - t) ** 2.5) ** .62
            n = (1.5 * math.sin(x * .16 + ph[5]) * math.cos(z * .19 + ph[6]) + .9 * math.sin(x * .37 + y * .3 + ph[7]) * math.cos(z * .33 + ph[8]) + .5 * math.sin(x * .8 + ph[9] + y * .9) * math.sin(z * .77 + ph[10]) + .35 * math.sin(a * 60 + y * .5 + ph[11]) * (1 - t))
            w = min(1, t * 5) * min(1, (1 - t) * 9)
            y += n * w * (.3 + .9 * u)
            k = 1 - .022 * n * (1 - u) * min(1, t * 6 + .25)
            x, z = x * k, z * k
            for ta, tt, tl, tw in tites:                      # หินย้อยติดเพดาน
                da = math.atan2(math.sin(a - ta), math.cos(a - ta)) / tw * .9
                d = math.hypot(da, (t - tt) / .022)
                if d < 1.6:
                    y -= tl * math.exp(-d * d * 2.6)
            V.append((x, y, z))
            U.append((a * 45, t * 52))
    m = nA + 1
    for j in range(nT - 1):
        for i in range(nA):
            p = j * m + i
            F.append((p, p + 1, p + m + 1, p + m))
    s.add("t", np.array(V), F, U, RK, "stone")
    for i in range(nA):                                       # ความหนาปากปล่อง
        pass
    q = s.parts[-1]
    P = np.asarray(q["V"], float)
    st = .5 + .5 * np.sin(P[:, 1] * 2.1 + 1.2 * np.sin(P[:, 0] * .21) + np.cos(P[:, 2] * .17))
    wet = np.clip(.5 + .5 * np.sin(np.arctan2(P[:, 2], P[:, 0]) * 23 + P[:, 1] * .2), 0, 1)
    b = srgb(RK) * .62
    c = b[None] * (1 - .30 * st[:, None]) * (1 - .28 * wet[:, None])
    g = np.clip((P[:, 1] - 17) / 6, 0, 1)[:, None] * .55
    q["C"] = c * (1 - g) + srgb("#5d7038")[None] * g
    # รากไม้และเถาวัลย์ห้อยจากปล่อง
    for i in range(16):
        a = i * 2 * math.pi / 16 + R.uniform(-.1, .1)
        p = np.array([cx + 6.4 * math.cos(a), H - .5, cz + 6.4 * math.sin(a)])
        L = R.uniform(4, 11)
        s.tube("t", [p + [.4 * math.sin(k * 1.3 + i) * k / 6, -L * k / 6, .4 * math.cos(k * 1.7 + i) * k / 6] for k in range(7)], [.09, .07, .06, .05, .04, .03, .012], ("#5f4a34", "#4f6a2e")[i % 2], "bark", "body", 5)
    return s


def _stala(name, seed, n, spread, h, up=1):
    s = Life(name)                                            # หินงอก (up=1) หินย้อย (-1)
    R = random.Random(seed)
    for k in range(n):
        r = 0 if k == 0 else R.uniform(.35, 1) * spread
        a = k * 2.4
        x, z = r * math.cos(a), r * math.sin(a)
        H = h * (1 if k == 0 else R.uniform(.25, .7))
        b = H * R.uniform(.17, .24) + .10
        G = []
        for t in np.linspace(0, 1, 15):
            q = b * ((1 - t) ** .85 * .9 + .10 * (1 - t ** 6)) * (1 + .13 * math.sin(t * 26 + k)) + (.35 * b * math.exp(-t * 9))
            G.append([(x + q * (1 + .12 * math.sin(p * 3 + k) + .07 * math.sin(p * 7 + t * 5)) * math.cos(p) + .12 * H * .2 * math.sin(t * 2 + k), up * (H * t - .15), z + q * (1 + .10 * math.sin(p * 4 + k * 2)) * math.sin(p)) for p in np.linspace(0, 2 * math.pi, 15)])
        s.grid("t", G, srgb(RK) * R.uniform(.62, .95), "stone", "body", 0, out=(x, up * H * .3, z))
    return s


def c_crystal():
    s = Life("crystal")
    R = random.Random(3)
    for k in range(9):
        a, r = k * 2.4, .0 if k == 0 else R.uniform(.12, .34)
        d = np.array([math.cos(a) * r * 1.6, 1, math.sin(a) * r * 1.6])
        L, w = (1.05 if k == 0 else R.uniform(.35, .8)), R.uniform(.06, .12)
        s.lathe("t", [(w * .8, -.1), (w, L * .72), (.002, L)], (math.cos(a) * r, 0, math.sin(a) * r), ("#8fd6e8", "#b7a2e8", "#7fc4d8")[k % 3], "eye", "body", 6, d)
    for k in range(5):
        a = k * 1.26
        s.lathe("t", [(.001, -.12), (.22, -.05), (.18, .08), (.001, .13)], (math.cos(a) * .25, .02, math.sin(a) * .25), srgb(RK) * .7, "stone", "body", 7)
    return s


def c_treasure():
    s = Life("treasure")
    R = random.Random(6)
    G = [[(r * math.cos(a) * (1 + .1 * math.sin(a * 5)), .75 * (1 - (r / 1.7) ** 1.6) + .05 * math.sin(a * 7 + r * 9), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 27)] for r in (1.7, 1.35, 1.0, .65, .3, .02)]
    s.grid("t", G, GD, "gold", "body", 0, out=(0, -3, 0))
    for k in range(70):
        a, r = R.uniform(0, 6.28), 1.75 * math.sqrt(R.random())
        y = max(0, .75 * (1 - (r / 1.7) ** 1.6)) + .02
        s.lathe("t", [(.055, 0), (.055, .014), (.001, .016)], (r * math.cos(a), y, r * math.sin(a)), GD, "metal", "body", 9, (R.uniform(-.7, .7), 1, R.uniform(-.7, .7)))
    for k in range(3):
        _porc(s, -.9 + k * .75, .25, -.75 + .25 * (k % 2), .24)
    s.lathe("t", [(.20, 0), (.30, .10), (.34, .30), (.26, .36), (.30, .42), (.001, .40)], (.5, .55, .35), GD, "metal", "body", 14, (.3, 1, .1))
    for k in range(3):
        s.lathe("t", [(.26 - k * .06, 0), (.28 - k * .06, .06), (.16 - k * .04, .16)], (-.35, .62 + k * .15, .45), GD, "gold", "body", 14, (-.15, 1, .1))
    s.bx((1.2, .28, -.5), (.95, .5, .6), "#7a4a2c", ry=.4)
    s.bx((1.2, .56, -.5), (.99, .08, .64), GD, "gold", ry=.4)
    for k in range(8):
        s.lathe("t", [(.001, -.05), (.045, 0), (.001, .05)], (R.uniform(-1, 1), .55, R.uniform(-.9, .9)), ("#c8321f", "#2f8f5a", "#3f6fd0")[k % 3], "eye", "body", 7)
    return s


SC, SB = "#47522f", "#b9a566"


def c_snakehead():
    s = Life("snakehead")                                     # หัวพญางู ปากอ้า หงอนทอง หัน +z คออยู่ที่ 0
    T = [(-.55, .36, .30, 0), (-.25, .42, .34, .02), (.05, .52, .36, .06), (.35, .54, .33, .10), (.62, .44, .26, .10), (.85, .32, .19, .07), (1.02, .20, .12, .03), (1.08, .04, .03, .0)]
    up = [[(w * math.cos(a), y + .10 + h * math.sin(a), z) for a in np.linspace(-.25, math.pi + .25, 17)] for z, w, h, y in T]
    s.grid("t", up, SC, "scale", "body", 0, out=(0, -.2, .2))
    s.grid("t", [[(x * w * .93, y + .02 + .02 * x * x, z) for x in np.linspace(-1, 1, 7)] for z, w, h, y in T], "#8c2a30", "leather", "body", 0, out=(0, 4, 0))
    J = [(z, w * .86, h * .62, -.02 - max(0, z + .1) * .34) for z, w, h, y in T]
    s.grid("t", [[(w * math.cos(a), y + h * math.sin(a), z) for a in np.linspace(math.pi - .1, 2 * math.pi + .1, 15)] for z, w, h, y in J], SB, "scale", "body", 0, out=(0, .5, .2))
    s.grid("t", [[(x * w * .93, y - .04, z) for x in np.linspace(-1, 1, 7)] for z, w, h, y in J], "#7a2028", "leather", "body", 0, out=(0, -4, 0))
    for sg in (1, -1):
        s.tube("t", [(sg * .17, .10, .92), (sg * .175, -.12, .95), (sg * .16, -.34, .88)], [.05, .036, .004], "#efe6cf", "stone", "body", 8)
        for k in range(5):
            s.tube("t", [(sg * (.36 - k * .02), .08, .15 + k * .13), (sg * (.35 - k * .02), -.03, .16 + k * .13)], [.022, .003], "#efe6cf", "stone", "body", 5)
            s.tube("t", [(sg * (.30 - k * .02), -.17 - k * .045, .22 + k * .13), (sg * (.29 - k * .02), -.06 - k * .045, .22 + k * .13)], [.02, .003], "#efe6cf", "stone", "body", 5)
        s.lathe("t", [(.001, -.09), (.075, -.05), (.09, 0), (.075, .05), (.001, .09)], (sg * .40, .30, .42), "#e8a21c", "eye", "body", 14, (sg, .25, .35))
        s.lathe("t", [(.001, 0), (.055, .01), (.001, .02)], (sg * .478, .325, .455), "#120c08", "eye", "body", 10, (sg, .25, .35), sx=.35)
        s.tube("t", [(sg * .26, .40, .62), (sg * .42, .44, .42), (sg * .40, .42, .14)], [.03, .055, .02], srgb(SC) * .6, "scale", "body", 7, sub=3)
        s.lathe("t", [(.001, 0), (.022, .004), (.001, .01)], (sg * .10, .16, 1.03), "#120c08", "eye", "body", 7, (sg * .3, .3, 1))
        for k in range(4):                                    # ครีบข้างหัว
            a = .5 + k * .32
            p = np.array([sg * .46, .10, -.05 - k * .10])
            s.tube("t", [p, p + [sg * .22 * math.sin(a), .20 - k * .10, -.22], p + [sg * .34 * math.sin(a), .26 - k * .14, -.46]], [.05, .045, .004], "#c98f2a", "gold", "body", 6, .4)
    for k in range(6):                                        # หงอน
        z = .42 - k * .17
        h = .20 + .34 * math.sin(min(1, (k + 1) / 4) * math.pi / 2)
        y = .40 - max(0, k - 3) * .03
        s.tube("t", [(0, y, z), (0, y + h * .6, z - .05), (0, y + h, z - .20)], [.075, .05, .004], "#d9a53e", "gold", "body", 7, .4)
    s.tube("t", [(0, -.05, .5), (0, -.10, .95), (0, -.06, 1.25)], [.03, .024, .016], "#b02030", "leather", "body", 6, .5)
    for sg in (1, -1):
        s.tube("t", [(0, -.06, 1.24), (sg * .06, -.03, 1.36), (sg * .09, .0, 1.50)], [.015, .011, .002], "#b02030", "leather", "body", 5)
    return s


def c_snakeseg():
    s = Life("snakeseg")                                      # ปล้องตัว รัศมี .40 ยาว .60
    Z = np.linspace(-.36, .36, 7)
    f = lambda z: .40 + .012 * math.cos(z / .36 * math.pi)
    s.grid("t", [[(f(z) * math.cos(a), f(z) * .92 * math.sin(a), z) for a in np.linspace(-.62, math.pi + .62, 19)] for z in Z], SC, "scale", "body", 0, out=(0, 0, 0))
    s.grid("t", [[(f(z) * math.cos(a), f(z) * .92 * math.sin(a) - .004, z) for a in np.linspace(math.pi + .60, 2 * math.pi - .60, 9)] for z in Z], SB, "scale", "body", 0, out=(0, .1, 0))
    for sg in (1, -1):
        s.grid("t", [[np.array([(f(z) + .006) * math.cos(a), (f(z) + .006) * .92 * math.sin(a), z]) for a in np.linspace(math.pi / 2 + sg * .55, math.pi / 2 + sg * (.95 + .22 * math.cos(z * 9)), 4)] for z in Z], "#c98f2a", "scale", "body", 0, out=(0, 0, 0))
    s.tube("t", [(0, .34, .05), (0, .50, -.04), (0, .58, -.18)], [.07, .045, .004], "#d9a53e", "gold", "body", 6, .4)
    return s


def c_snaketail():
    s = Life("snaketail")
    s.tube("t", [(0, 0, .36), (0, 0, 0), (0, .02, -.5), (0, .10, -1.1)], [.40, .33, .18, .02], SC, "scale", "body", 14, sub=3)
    for k in range(4):
        z = .1 - k * .28
        s.tube("t", [(0, .28 - k * .05, z), (0, .42 - k * .04, z - .16)], [.05, .004], "#d9a53e", "gold", "body", 6, .4)
    return s


def c_bat():
    s = Life("batbody")
    s.lathe("t", [(.001, -.20), (.07, -.14), (.105, -.02), (.10, .10), (.06, .18), (.001, .20)], (0, 0, 0), "#3a2c26", "fur", "body", 12, (0, .25, 1))
    s.lathe("t", [(.001, -.09), (.075, -.03), (.08, .03), (.04, .09), (.001, .11)], (0, .09, .22), "#4a372e", "fur", "body", 12, (0, 0, 1))
    for sg in (1, -1):
        s.tube("t", [(sg * .045, .14, .20), (sg * .085, .25, .18), (sg * .075, .31, .16)], [.032, .036, .004], "#5a4038", "leather", "body", 7, .4)
        s.lathe("t", [(.001, 0), (.014, .006), (.001, .014)], (sg * .038, .115, .285), "#ffb03a", "eye", "body", 7, (sg * .4, .2, 1))
        s.tube("t", [(sg * .016, .055, .30), (sg * .016, .02, .305)], [.008, .001], "#efe6cf", "stone", "body", 4)
        s.tube("t", [(sg * .04, -.08, -.08), (sg * .05, -.17, -.10)], [.014, .006], "#2a201c", "leather", "body", 5)
    return s


def c_batwing():
    s = Life("batwing")                                       # ปีกขวา ข้อต่ออยู่ที่ 0 กางไปทาง +x
    tips = [(.95, .02, .16), (.92, .0, -.12), (.70, -.01, -.34), (.40, -.01, -.36), (.10, 0, -.26)]
    w = np.array([.42, .06, .14])
    s.tube("t", [(0, 0, .04), (.22, .05, .10), w], [.022, .017, .014], "#3a2c26", "leather", "body", 6)
    for p in tips[:4]:
        s.tube("t", [w, (w + np.array(p)) / 2 + [0, .03, 0], p], [.011, .008, .003], "#3a2c26", "leather", "body", 5)
    e = [np.array([0, 0, .04])] + [np.array(p) for p in tips]
    G = []
    for k in range(4):
        a, b = np.array(tips[k]), np.array(tips[k + 1])
        for t in np.linspace(0, 1, 5)[:(5 if k == 3 else 4)]:
            q = a * (1 - t) + b * t
            q = q + (w - q) * .20 * math.sin(t * math.pi)
            G.append([w * (1 - u) + q * u + [0, .015 * math.sin(u * 3.1), 0] for u in (0, .35, .7, 1)])
    for o in ((0, 5, 0), (0, -5, 0)):
        s.grid("t", G, "#5a3a32", "leather", "body", 0, out=o)
        s.grid("t", [[np.array([0, 0, .04]) * (1 - t) + w * t, (np.array([0, 0, -.12]) * (1 - t) + np.array(tips[4]) * t)] for t in np.linspace(0, 1, 4)], "#5a3a32", "leather", "body", 0, out=o)
    return s


# ---------- ค่ายหลวงข้าศึก ----------
def w_kingtent():
    s = Life("kingtent")                                      # พลับพลาจอมทัพ หลังคาซ้อนเจ็ดชั้น
    s.old = .08
    L, W = 11, 8
    for e, y, h in ((1.8, .2, .4), (1.0, .6, .4), (.3, .95, .3)):
        s.bx((0, y, 0), (L + e, h, W + e), (W2, W1, W3)[int(y > .5) + int(y > .9)])
    for i in range(5):
        s.bx((0, .12 + i * .22, W / 2 + 2.2 - i * .36), (3.6, .24, .4), W1)
    F, H = 1.1, 4.0
    for x in np.linspace(-L / 2 + .5, L / 2 - .5, 5):
        for z in (-W / 2 + .5, W / 2 - .5):
            s.tube("t", [(x, F, z), (x, F + H, z)], [.24, .19], "#6e1d18", "wood", "body", 14)
            for y in (.12, .5, H - .7, H - .2):
                s.lathe("t", [(.22, -.05), (.28, 0), (.22, .05)], (x, F + y, z), GD, "metal", "body", 14)
    for x in (-L / 2 + .5, L / 2 - .5):
        s.bx((x, F + H / 2, 0), (.14, H, W - 1.2), "#4a1a16")
        for k in range(6):
            s.bx((x + math.copysign(.10, x), F + H / 2, -W / 2 + 1.2 + k * 1.12), (.08, H * .8, .16), GD, "gold")
    s.bx((0, F + H / 2, -W / 2 + .5), (L - 1, H, .14), "#4a1a16")
    for sg in (1, -1):                                        # ม่านรวบ
        G = [[(sg * (4.6 - 3.0 * u * (1 - .72 * math.sin(v * math.pi * .55))), F + H - .35 - v * (H - .4), W / 2 - .42 + .08 * math.sin(u * 22)) for u in np.linspace(0, 1, 17)] for v in np.linspace(0, 1, 9)]
        s.grid("t", G, "#245a44", "brocade", "body", .012, out=(0, 3, -9))
    s.bx((0, F + H + .08, 0), (L + .2, .3, W + .2), "#6e1d18")
    y, l, w = F + H + .15, L + 2.6, W + 2.6
    for k in range(5):
        a, b = l * .60 / 2, w * .60 / 2
        s.skirt(-a, a, -b, b, l / 2 - a, w / 2 - b, y + 1.15 - k * .06, y, col=("#8c3a22", "#7a3320")[k % 2], up=.34)
        s.bx((0, y + 1.25, 0), (a * 2 - .1, .5, b * 2 - .1), "#6e1d18")
        s.bx((0, y + 1.48, 0), (a * 2 + .05, .10, b * 2 + .05), GD, "gold")
        for sx in (1, -1):
            for sz in (1, -1):
                p = np.array([sx * l / 2, y + .30, sz * w / 2])
                s.tube("t", [p, p + [sx * .22, .35, sz * .22], p + [sx * .20, .85, sz * .20]], [.09, .07, .005], GD, "metal", "body", 6, sub=2)
        y += 1.42
        l, w = l * .66, w * .68
    s.redent([(.62, y - .1), (.7, y + .1), (.42, y + .5), (.5, y + .62), (.26, y + 1.2), (.3, y + 1.3), (.10, y + 2.2), (.012, y + 3.6)], GD, "gold", 3, .15)
    s.bx((0, F + .35, -2.2), (3.0, .5, 1.8), "#6e1d18")
    s.bx((0, F + .64, -2.2), (3.2, .1, 2.0), GD, "gold")
    s.bx((0, F + 1.25, -2.9), (1.9, 1.3, .16), GD, "gold")
    s.bx((0, F + .78, -2.2), (1.7, .2, 1.1), "#245a44", "brocade")
    for sg in (1, -1):
        s.torch(sg * 2.6, F + 1.8, W / 2 - .3)
    return s


def w_powder():
    s = Life("powder")                                        # คลังดินปืน
    for sx in (1, -1):
        for z in (-1.3, 1.3):
            s.log((sx * 1.9, -.1, z), (sx * 1.9, 2.5, z), .10, 1)
    s.thatch(5.0, 4.0, 1.4, 2.35)
    for i in range(9):
        s.barrel(-1.3 + (i % 5) * .64, -.6 + (i // 5) * .7, .29, .68)
    for i in range(4):
        s.barrel(-1.0 + i * .64, -.3, .29, .68, .69)
    for i in range(14):
        s.lathe("t", [(.001, -.11), (.11, 0), (.001, .11)], (1.0 + (i % 4) * .2 - (i // 8) * .02, .10 + (i // 8) * .17, .95 + ((i // 4) % 2) * .2), "#3a3836", "metal", "body", 9)
    s.sack(1.6, 0, .1, .28)
    s.sack(1.55, 0, -.6, .26)
    s.flag(-1.9, 2.5, 1.3, 1.6, 1, col="#2f5a42")
    return s


def w_chinthe():
    s = Life("chinthe")                                       # สิงห์เฝ้าค่าย
    s.bx((0, .35, 0), (1.9, .7, 2.7), "#a39c8f", "stone")
    s.bx((0, .76, 0), (1.7, .14, 2.5), "#c9bda4", "stone")
    C = "#d8cdb4"
    s.lathe("t", [(.001, -.85), (.52, -.62), (.64, -.1), (.56, .45), (.30, .85), (.001, .95)], (0, 1.75, -.35), C, "stone", "body", 16, (0, 1, .55))
    s.lathe("t", [(.001, -.55), (.46, -.35), (.58, .05), (.46, .42), (.001, .60)], (0, 2.95, .55), C, "stone", "body", 16, (0, .15, 1))
    s.lathe("t", [(.001, 0), (.30, .02), (.32, .22), (.24, .34), (.001, .36)], (0, 2.78, 1.0), C, "stone", "body", 12, (0, 0, 1))
    s.bx((0, 2.62, 1.18), (.46, .08, .30), "#7a2018", "stone")
    for i in range(17):
        a = i * 2 * math.pi / 17
        p = np.array([.58 * math.cos(a), 2.95 + .56 * math.sin(a), .40])
        s.tube("t", [p * [.8, 1, 1] + [0, 0, .1], p + [.12 * math.cos(a), .12 * math.sin(a), 0], p + [.26 * math.cos(a), .24 * math.sin(a), -.12]], [.13, .10, .01], GD, "gold", "body", 6)
    for sg in (1, -1):
        s.tube("t", [(sg * .38, 2.1, .45), (sg * .42, 1.5, .85), (sg * .42, .85, .90)], [.27, .22, .20], C, "stone", "body", 10, sub=2)
        s.lathe("t", [(.001, -.24), (.24, -.12), (.26, .1), (.001, .22)], (sg * .42, .93, 1.08), C, "stone", "body", 9, (0, 0, 1))
        s.lathe("t", [(.001, -.5), (.34, -.25), (.38, .1), (.001, .48)], (sg * .50, 1.25, -.75), C, "stone", "body", 10, (0, .4, 1))
        s.lathe("t", [(.001, 0), (.10, .03), (.001, .07)], (sg * .24, 3.08, 1.03), "#e8a21c", "eye", "body", 10, (sg * .3, .1, 1))
        s.tube("t", [(sg * .16, 2.84, 1.32), (sg * .17, 2.62, 1.34)], [.05, .005], "#efe6cf", "stone", "body", 6)
        s.tube("t", [(sg * .40, 3.35, .55), (sg * .55, 3.65, .45), (sg * .50, 3.85, .35)], [.12, .10, .01], C, "stone", "body", 7, .5)
    s.tube("t", [(0, 1.3, -1.15), (0, 1.9, -1.45), (0, 2.6, -1.25), (0, 2.9, -1.45)], [.13, .12, .14, .02], GD, "gold", "body", 8, sub=3)
    return s


# ---------- เขตพระราชฐาน ----------
def p_prasat():
    s = _hall("prasat", 24, 11, True)                         # พระที่นั่งทรงจัตุรมุข ปลียอดสูง
    for sg in (1, -1):                                        # มุขยื่นหน้าหลัง พร้อมบันไดและเสา
        z0 = sg * (11 / 2 + 2.6)
        for e, y, h, c in ((1.2, .2, .4, WH2), (.8, .6, .4, WH), (.4, 1.06, .5, WH2)):
            s.bx((0, y, z0), (8.4 + e, h, 6.0 + e), c, "stone")
        for x in (-3.9, -1.7, 1.7, 3.9):
            for z in (0, 2.7):
                q = z0 + sg * z
                s.redent([(.36, 0), (.36, .16), (.28, .26), (.24, .42), (.215, 3.5), (.24, 3.55)], WH, "stone", 2, .25, (x, 1.31, q), cap=False)
                s.lathe("t", [(.21, 0), (.25, .04), (.22, .12), (.38, .40), (.31, .52), (.40, .66), (.31, .80)], (x, 4.86, q), GD, "metal", "body", 12)
        s.bx((0, 5.78, z0 + sg * 1.3), (8.6, .3, 3.4), RED)
        for k, (W_, H_, y_) in enumerate(((9.6, 3.6, 5.95), (8.0, 3.5, 7.0))):
            s.gable_roof(7.4 - k * 1.6, W_, H_, y_, x0=sg * (11 / 2 + 1.2 - k * .4), ax="z", c=1.42, gable="gold", gold=True, spire=1.0, board=.24, col="#c9802c")
        for i in range(8):
            s.bx((0, 1.31 * (i + .5) / 8, z0 + sg * (5.9 - i * .32)), (4.4, 1.31 / 8 + .06, .42), WH2, "stone")
    return s


def p_chatra():
    s = Life("chatra")                                        # ฉัตรเจ็ดชั้นบนฐานหิน
    s.redent([(.6, 0), (.6, .2), (.5, .26), (.46, .7), (.55, .78), (.55, .9)], WH, "stone", 3, .15)
    s.tube("t", [(0, .8, 0), (0, 5.6, 0)], .045, GD, "metal", "body", 8)
    for k in range(7):
        r = .80 - k * .095
        y = 2.6 + k * .42
        s.lathe("t", [(r, -.20), (r * 1.02, 0), (r * .5, .14), (.05, .18)], (0, y, 0), "#efe6d0", "brocade", "body", 20)
        s.lathe("t", [(r * 1.01, -.24), (r * 1.05, -.20), (r * 1.01, -.15)], (0, y, 0), GD, "gold", "body", 20)
        for q in range(10):
            a = q * .628
            s.lathe("t", [(.001, -.07), (.022, 0), (.001, .02)], (r * math.cos(a), y - .26, r * math.sin(a)), GD, "metal", "body", 5)
    s.lathe("t", [(.05, 0), (.09, .1), (.04, .25), (.001, .8)], (0, 5.45, 0), GD, "metal", "body", 10)
    return s


def p_topiary():
    s = Life("topiary")                                       # ไม้ดัด
    s.redent([(.52, 0), (.52, .10), (.44, .16), (.48, .50), (.58, .56), (.58, .64), (.48, .64)], "#3f6a8a", "stone", 2, .2)
    P = [(0, .5, 0), (.12, 1.0, .05), (-.10, 1.5, .02), (.10, 2.1, -.05), (0, 2.6, 0)]
    s.tube("t", P, [.09, .075, .06, .045, .03], "#6b5642", "bark", "body", 8, sub=3)
    R = random.Random(2)
    for x, y, z, r in ((0, 2.75, 0, .42), (.55, 2.0, .1, .34), (-.58, 1.65, 0, .36), (.35, 1.25, -.45, .28), (-.25, 2.15, .45, .28)):
        s.tube("t", [(0, y - .28, 0), (x * .7, y - .16, z * .7), (x, y - .05, z)], [.035, .03, .02], "#6b5642", "bark", "body", 6)
        G = [[(x + r * (1 + .06 * math.sin(a * 7 + t * 9)) * math.sin(t) * math.cos(a), y + r * .8 * math.cos(t) + .02 * math.sin(a * 11), z + r * (1 + .06 * math.sin(a * 5)) * math.sin(t) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)] for t in np.linspace(.02, math.pi - .02, 9)]
        s.grid("t", G, "#4f7a2e", "fur", "body", 0, out=(x, y, z))
        for k in range(26):
            u, a = math.acos(R.uniform(-.6, 1)), R.uniform(0, 6.28)
            d = np.array([math.sin(u) * math.cos(a), math.cos(u), math.sin(u) * math.sin(a)])
            p = np.array([x, y, z]) + d * r * [.98, .8, .98]
            s.tube("t", [p, p + d * .05 + [0, .02, 0]], [.030, .004], ("#6d9440", "#5e8a30")[k % 2], "fur", "body", 4, .4)
    return s


def p_lotus():
    s = Life("lotus")                                         # กอบัวหลวง
    R = random.Random(4)
    for i in range(7):
        a, r = i * 2.4, .28 + .16 * i
        x, z, w = r * math.cos(a), r * math.sin(a), R.uniform(.26, .40)
        s.grid("t", [[(x + w * u * math.cos(b), .03 + .05 * u * u + .015 * math.sin(b * 5), z + w * u * math.sin(b)) for b in np.linspace(.15, 6.13, 17)] for u in (.02, .5, 1)], ("#4f7a3a", "#5e8a42", "#3f6f35")[i % 3], "leather", "body", .006, out=(0, -4, 0))
    for i, (x, z, h) in enumerate(((.1, .1, .55), (-.45, .4, .38), (.6, -.35, .46))):
        s.tube("t", [(x, -.2, z), (x + .02, h, z)], .014, "#5e8a42", "leather", "body", 5)
        for k in range(14):
            a = k * 2.4
            q, e = (.06 + .012 * k * .5), .11 + .004 * k
            c = np.array([x + .02, h, z])
            d = np.array([math.cos(a), 0, math.sin(a)])
            s.tube("t", [c + d * .015, c + d * q + [0, e * .5, 0], c + d * q * 1.15 + [0, e * 1.15, 0]], [.012, .046, .004], ("#e79ab4", "#f1bccb", "#d87a9c")[k % 3], "cloth", "body", 6, .35)
        s.lathe("t", [(.001, .0), (.035, .02), (.045, .07), (.001, .08)], (x + .02, h, z), "#d9b84a", "leather", "body", 9)
    return s


def p_sala():
    s = Royal("sala")                                         # ศาลาทรงงาน
    L, W = 6.4, 5.0
    for e, y, h, c in ((1.2, .14, .28, WH2), (.8, .40, .26, WH), (.4, .66, .28, WH2)):
        s.bx((0, y, 0), (L + e, h, W + e), c, "stone")
    for i in range(4):
        for sg in (1, -1):
            s.bx((0, .10 + i * .19, sg * (W / 2 + 1.5 - i * .30)), (2.2, .2, .34), WH2, "stone")
    for x in np.linspace(-L / 2 + .3, L / 2 - .3, 4):
        for z in (-W / 2 + .3, W / 2 - .3):
            s.redent([(.22, 0), (.22, .1), (.16, .2), (.14, 2.7), (.17, 2.8)], RED, "wood", 2, .25, (x, .8, z), cap=False)
            s.lathe("t", [(.14, 0), (.26, .28), (.20, .40)], (x, 3.4, z), GD, "metal", "body", 10)
    for x in (-L / 2 + .3, L / 2 - .3):
        s.rail((x, -W / 2 + .4), (x, W / 2 - .4), .8, .7, .22, RED)
    s.bx((0, 3.9, 0), (L + .2, .24, W + .2), RED)
    s.skirt(-L / 2 + .3, L / 2 - .3, -W * .3, W * .3, 1.0, 1.9, 5.0, 4.0, col="#c9802c", up=.22)
    s.gable_roof(L + .6, W * .8, 2.3, 5.0, c=1.42, gable="gold", gold=True, spire=.8, col="#c9802c", board=.2)
    s.gable_roof(L * .6, W * .82, 2.4, 5.5, c=1.42, gable="gold", gold=True, spire=.8, col="#c9802c", board=.2)
    s.bx((0, 1.0, 0), (2.4, .4, 1.6), "#6e2a1c")
    s.bx((0, 1.24, 0), (2.5, .08, 1.7), GD, "gold")
    return s


FINAL = [_shell, lambda: _stala("stala1", 2, 6, 1.5, 3.6), lambda: _stala("stala2", 7, 9, 1.9, 2.0), lambda: _stala("stala3", 12, 4, .9, 6.2), lambda: _stala("stalac", 5, 7, 1.4, 4.2, -1), c_crystal, c_treasure, c_snakehead, c_snakeseg, c_snaketail, c_bat, c_batwing, w_kingtent, w_powder, w_chinthe, p_prasat, p_chatra, p_topiary, p_lotus, p_sala]
