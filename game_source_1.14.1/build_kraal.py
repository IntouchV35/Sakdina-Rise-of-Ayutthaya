# build_kraal.py : เพนียดคล้องช้าง: คอกซุง ประตูซุง พลับพลา ศาลปะกำ อัฒจันทร์ โรงช้าง และเครื่องมือคล้องช้าง
import math, random
import numpy as np

KW1, KW2, KW3 = "#7a6650", "#665341", "#8d7860"               # ซุงสักตากแดดฝน
KRD, KRD2 = "#7c2a1c", "#5e1d14"
KTH = "#a98d5c"


def _klog(s, x, z, h, r, seed, y0=-.5, tx=0, tz=0):
    """เสาซุงต้นเดียว หัวบัวตูม ผิวแตกเป็นร่อง โคนเปื้อนโคลน"""
    Q = random.Random(seed)
    n, ys = 14, [y0, 0, .35, .8, h * .45, h * .8, h - .42, h - .34, h - .28, h - .12, h + .06, h + .22]
    rs = [1.12, 1.10, 1.04, 1.0, .96, .93, .92, 1.06, .84, 1.02, .80, .02]
    ph = Q.uniform(0, 6)
    base = srgb(Q.choice((KW1, KW2, KW3))) * Q.uniform(.86, 1.14)
    G = []
    for y, k in zip(ys, rs):
        f = max(0, y) / h
        G.append([(x + tx * f + r * k * (1 + .05 * math.sin(a * 3 + ph) + .03 * math.sin(a * 7 + ph * 2 + y)) * math.cos(a), y, z + tz * f + r * k * (1 + .05 * math.sin(a * 3 + ph) + .03 * math.sin(a * 7 + ph * 2 + y)) * math.sin(a)) for a in np.linspace(0, math.tau, n + 1)])
    k0 = len(s.parts)
    s.grid("t", G[::-1], base, "wood", "body", 0, out=(x, h * .4, z))
    p = s.parts[-1]
    V = np.asarray(p["V"], float)
    mud = np.clip(1 - (V[:, 1] - .1) / .9, 0, 1)[:, None] * .6
    p["C"] = np.asarray(p["C"]) * (1 - mud) + srgb("#5a4632") * mud
    s.fine = True
    for _ in range(3):                                         # รอยแตกตามยาว
        a = Q.uniform(0, 6.28)
        y1 = Q.uniform(.6, h * .5)
        c = [(x + tx * y / h + r * .985 * math.cos(a + .05 * math.sin(y * 3)), y, z + tz * y / h + r * .985 * math.sin(a + .05 * math.sin(y * 3))) for y in np.linspace(y1, y1 + Q.uniform(.7, 1.5), 6)]
        s.tube("t", c, [.002, .012, .015, .014, .010, .002], "#2c221a", "wood", "body", 4)
    s.fine = False


def _fence(name, seed):
    """รั้วเพนียด 6 เมตร ซุง 5 ต้น คนลอดได้ ช้างลอดไม่ได้"""
    s = Hb(name)
    s.old = .16
    Q = random.Random(seed)
    for i in range(5):
        _klog(s, -2.4 + i * 1.2 + Q.uniform(-.05, .05), Q.uniform(-.05, .05), 3.75 + Q.uniform(-.14, .14), Q.uniform(.205, .245), seed * 10 + i, tx=Q.uniform(-.07, .07), tz=Q.uniform(-.06, .06))
    s.log((-3.05, 2.72, -.29), (3.05, 2.78, -.29), .085, seed, seg=8)
    for i in range(5):
        x = -2.4 + i * 1.2
        s.tube("t", [(x + .235 * math.cos(a), 2.75 + .05 * math.sin(a * 2), .235 * math.sin(a) - .07 - .06 * (math.sin(a) < -.3)) for a in np.linspace(0, math.tau, 13)], .026, RP, "straw", "body", 5)
    return s


def a_fence():
    return _fence("kfence", 31)


def a_fence1():
    return _fence("kfence1", 47)


def a_gate():
    """กรอบประตูซุง ช่องกว้าง 8.4 สูง 6 มีหลังคาเล็กคลุมคาน"""
    s = Hb("kgatef")
    s.old = .14
    for e in (-1, 1):
        for z in (-.62, .62):
            _klog(s, e * 4.7, z, 6.1, .36, 70 + e * 3 + int(z > 0))
        s.beam((e * 4.7, 2.2, -.9), (e * 4.7, 2.2, .9), .22, .22, KW2)
        s.beam((e * 4.7, 4.6, -.9), (e * 4.7, 4.6, .9), .22, .22, KW2)
        for z in (-1.0, 1.0):
            s.beam((e * 6.4, .0, z * 1.2), (e * 4.85, 4.4, z * .65), .20, .22, KW1)
        _klog(s, e * 5.85, 0, 4.0, .25, 80 + e)
    for z in (-.62, .62):
        s.log((-5.7, 5.35, z), (5.7, 5.35, z), .27, 3, seg=12)
    for i in range(9):
        s.beam((-4.4 + i * 1.1, 5.66, -.95), (-4.4 + i * 1.1, 5.66, .95), .16, .10, KW2)
    s.gab(11.4, 3.0, 1.25, 6.35, "x", k=.55, cols=("#a8442a", "#c0683a", "#8a3420"))
    for e in (-3.6, 3.6):
        s.beam((e, 5.7, 0), (e, 6.6, 0), .16, .16, KRD)
    s.slab([(0, .9), (.10, 1.0), (.85, .95), (1.0, .8)], .10, (0, 5.0, 1.0), KRD, "wood")   # ป้ายหน้าประตู
    s.slab([(.10, .82), (.80, .78), (.9, .66)], .12, (0, 5.0, 1.0), GO, "gold")
    for e in (-1, 1):                                          # ผ้าแดงผูกหัวเสา
        for z in (-.62, .62):
            s.lathe("t", [(.40, -.16), (.43, 0), (.40, .16)], (e * 4.7, 3.4, z), "#a5281f", "cloth", "body", 14)
            s.lathe("t", [(.405, -.05), (.435, 0), (.405, .05)], (e * 4.7, 3.15, z), "#d9a63a", "cloth", "body", 14)
    return s


def a_leaf():
    """บานประตูซุง บานพับที่ x=0 ยื่นไป +x ยาว 4.15"""
    s = Hb("kleaf")
    s.old = .14
    for i in range(5):
        _klog(s, .28 + i * .90, 0, 4.5 - .05 * (i % 2), .20, 120 + i, y0=.12)
    for y in (.9, 2.5, 3.8):
        for z in (-.26, .26):
            s.beam((-.05, y, z), (4.15, y, z), .12, .22, KW2)
        for i in range(5):
            s.fine = True
            for z in (-.33, .33):
                s.lathe("t", [(.055, 0), (.04, .03), (.001, .045)], (.28 + i * .9, y, z), IR, "metal", "body", 7, ax=(0, 0, np.sign(z)))
            s.fine = False
    s.beam((.2, .9, .34), (3.9, 3.8, .34), .12, .16, KW1)
    return s


def a_tether():
    """เสาตะลุงหลักผูกช้าง"""
    s = Hb("ktether")
    s.old = .15
    _klog(s, 0, 0, 2.5, .34, 7)
    for y in (.5, .58, .66, .74, 1.5, 1.58):
        s.tube("t", [(.38 * math.cos(a), y + .03 * a / 6.28, .38 * math.sin(a)) for a in np.linspace(0, math.tau, 17)], .036, RP, "straw", "body", 6)
    s.tube("t", [(.38, .74, 0), (.7, .3, .2), (1.0, .05, .5), (1.4, .04, .3), (1.5, .04, -.2), (1.1, .04, -.4)], .034, RP, "straw", "body", 6, sub=3)
    s.lathe("t", [(.36, 0), (.40, .10), (.36, .20)], (0, 1.95, 0), "#a5281f", "cloth", "body", 14)
    s.lathe("t", [(.361, 0), (.395, .04), (.361, .08)], (0, 1.86, 0), GO, "cloth", "body", 14)
    return s


def a_pav():
    """พลับพลาทอดพระเนตร ฐานอิฐสูง 2.4 กว้าง 18 ลึก 9.6 บันไดด้าน +z หน้าคอกอยู่ทาง -z"""
    s = Hb("kpav")
    s.old, s.grime = .10, .20
    L, W, F = 18.0, 9.6, 2.4
    for F_, u in ((s.face(0, -W / 2, math.pi), L / 2), (s.face(0, W / 2, 0), L / 2), (s.face(L / 2, 0, HF), W / 2), (s.face(-L / 2, 0, -HF), W / 2)):
        s.pwall(F_, -u, u, -.5, F - .1, (), .3, .75, 300 + int(u * 7), None, .5, .9, col="#ddd3bd", brick="#a3624a")
        s.B(F_, 0, .12, .12, (2 * u + .3, .8, .26), "#8d5a44", "brick")
        s.B(F_, 0, .62, .10, (2 * u + .2, .16, .22), LM2, "stone")
        s.B(F_, 0, F - .28, .10, (2 * u + .2, .14, .22), LM2, "stone")
        s.B(F_, 0, F - .08, .20, (2 * u + .4, .18, .42), LM, "stone")
        for k in range(int(u * 2 / 3)):
            uu = -u + (k + .5) * 2 * u / int(u * 2 / 3)
            s.B(F_, uu, 1.35, .05, (1.5, .75, .08), "#8c3a26", "stone")
            s.B(F_, uu, 1.35, .08, (1.2, .5, .08), LM, "stone")
    G = [[(x, F, z) for x in np.linspace(-L / 2, L / 2, 25)] for z in np.linspace(-W / 2, W / 2, 13)]
    s.grid("t", G, "#b08d74", "brick", "body", 0, out=(0, -9, 0))
    for i in range(9):                                         # บันไดกว้าง 4
        y = F * (1 - (i + 1) / 9)
        s.bx((0, (y + F / 9) / 2 - .1, W / 2 + .2 + i * .38), (4.0, y + F / 9 + .2, .40), srgb("#b08d74") * (.88 + .05 * (i % 4)), "brick")
    for e in (-1, 1):
        s.beam((e * 2.2, F + .15, W / 2), (e * 2.2, .15, W / 2 + 3.6), .4, .6, "#ddd3bd", "stone")
        s.redent([(.36, 0), (.36, .8), (.45, .86), (.45, 1.0), (.2, 1.2), (.02, 1.55)], LM, "stone", 1, .1, at=(e * 2.2, -.05, W / 2 + 3.75))
    for a, b in (((-L / 2 + .3, -W / 2 + .3), (L / 2 - .3, -W / 2 + .3)), ((-L / 2 + .3, -W / 2 + .3), (-L / 2 + .3, W / 2 - .3)), ((L / 2 - .3, -W / 2 + .3), (L / 2 - .3, W / 2 - .3)), ((-L / 2 + .3, W / 2 - .3), (-2.5, W / 2 - .3)), ((2.5, W / 2 - .3), (L / 2 - .3, W / 2 - .3))):
        s.balus(a, b, F, .86, LM)
    # เรือนยอดไม้สักทาชาด หลังคาซ้อน
    A, D, H = 6.2, 3.1, 3.9
    s.bx((0, F + .16, 0), (2 * A + 1.0, .32, 2 * D + 1.0), KRD)
    s.bx((0, F + .34, 0), (2 * A + .8, .06, 2 * D + .8), GO, "gold")
    for i in range(30):
        s.bx((-A - .3 + (i + .5) * (2 * A + .6) / 30, F + .39, 0), ((2 * A + .6) / 30 - .01, .05, 2 * D + .5), srgb("#8a5a3a") * (1 + .1 * math.sin(i * 4.1)))
    for x in np.linspace(-A, A, 5):
        for z in (-D, D):
            s.pillar(x, z, F + .4, H, .19, True, 1)
    for z in (-D, D):
        s.beam((-A - .3, F + .4 + H, z), (A + .3, F + .4 + H, z), .24, .30, KRD)
        s.bx((0, F + .4 + H - .24, z), (2 * A, .10, .10), GO, "gold")
        G = [[(x, F + .12 + H - .62 * v - .24 * abs(math.sin((x / A + 1) * 2 * math.pi)) * v, z + (.12 if z > 0 else -.12) + .03 * math.sin(x * 9)) for x in np.linspace(-A, A, 57)] for v in (0, .5, 1)]
        s.grid("t", G, "#a82a20", "cloth", "body", .012, out=(0, 5, 0))
        s.tube("t", [np.array(g) + [0, -.02, 0] for g in G[-1]], .028, GO, "gold", "body", 4)
    for x in (-A, A):
        s.beam((x, F + .4 + H, -D), (x, F + .4 + H, D), .22, .28, KRD)
    s.fine = True
    for i in range(12):
        s.bx((-A + (i + .5) * 2 * A / 12, F + .52 + H, 0), (2 * A / 12 - .01, .06, 2 * D), srgb("#a8402c") * (.9 + .05 * (i % 3)))
    s.fine = False
    s.nave((2 * A + 2.6, 2 * A - 1.6, 2 * A - 5.8), 2 * D + 1.4, F + .55 + H, "x", k=.8, cols=("#b5502c", "#c97a3a", "#2f6a45"))
    s.bx((0, F + .75, .6), (2.4, .62, 1.6), KRD)               # แท่นที่ประทับ ฉัตรสองข้าง
    s.bx((0, F + 1.09, .6), (2.6, .10, 1.8), GO, "gold")
    s.bx((0, F + 1.20, .6), (2.0, .14, 1.3), "#a82a20", "brocade")
    s.slab([(0, .9), (.5, .95), (.9, .7), (1.25, .3), (1.5, .02)], .12, (0, F + 1.15, 1.35), GO, "gold")
    for e in (-1, 1):
        s.tube("t", [(e * 1.9, F + .4, 1.0), (e * 1.9, F + 3.6, 1.0)], .035, GO, "metal", "body", 8)
        for k in range(5):
            r = .62 - k * .10
            s.lathe("t", [(r, -.16), (r * 1.02, 0), (r * .45, .13), (.03, .17)], (e * 1.9, F + 2.5 + k * .28, 1.0), ("#efe6cf", "#a82a20")[k % 2], "brocade", "body", 18)
    return s


def a_shrine():
    """ศาลปะกำ เรือนไม้เล็กบนเสาหกต้น เก็บเชือกปะกำ"""
    s = Hb("kshrine")
    s.old = .12
    A, B, F, H = 1.9, 1.35, 1.7, 1.75
    s.bx((0, .1, 0), (5.2, .5, 4.2), "#9a5a44", "brick")
    s.bx((0, .38, 0), (4.7, .14, 3.7), LM2, "stone")
    for x in (-A, 0, A):
        for z in (-B, B):
            _klog(s, x, z, F + .1, .14, 200 + int(x * 3 + z * 7), y0=.3)
            s.tube("t", [(x, F, z), (x, F + H + .1, z)], .085, KRD, "wood", "body", 10)
    s.bx((0, F + .1, 0), (2 * A + .7, .16, 2 * B + .7), KW2)
    for i in range(12):
        s.bx((-A - .25 + (i + .5) * (2 * A + .5) / 12, F + .20, 0), ((2 * A + .5) / 12 - .012, .05, 2 * B + .5), srgb("#7d5a3c") * (.85 + .06 * (i % 4)))
    s.panels((-A, B), (A, B), F + .2, H * .42, 6, col=KRD)
    for x in (-A, A):
        s.panels((x, -B), (x, B), F + .2, H * .9, 4, col=KRD)
    for z in (-B, B):
        s.beam((-A - .2, F + H + .15, z), (A + .2, F + H + .15, z), .12, .16, KRD2)
    s.gab(2 * A + 1.3, 2 * B + 1.3, 1.45, F + H + .2, "x", k=.55, cols=("#a8442a", "#c0683a", "#2f6a45"))
    for i in range(5):                                         # ขดเชือกหนังบนหิ้ง
        s.coil(-1.3 + i * .65, F + .24, .2, .24, 4)
    for i in range(6):                                         # เครื่องบูชา
        x = -1.5 + i * .6
        s.lathe("t", [(.09, 0), (.13, .08), (.12, .10), (.02, .11)], (x, .45, -B - .35), GO, "metal", "body", 10)
        s.lathe("t", [(.07, .09), (.09, .16), (.001, .24)], (x, .45, -B - .35), ("#e8b030", "#d8dcd0", "#c8452c")[i % 3], "cloth", "body", 7)
    for i in range(6):
        s.bx((0, .45 + (F - .3) * (i + .6) / 6, -B - 1.55 + i * .24), (1.1, .07, .28), KW3)
    for e in (-1, 1):
        s.beam((e * .58, .35, -B - 1.75), (e * .58, F + .15, -B - .25), .07, .16, KW2)
    for e in (-1, 1):
        s.tube("t", [(e * 2.4, .4, -1.8), (e * 2.4, 3.6, -1.8)], .035, KW3, "wood", "body", 7)
        G = [[(e * (2.42 + .5 * u), 3.5 - 1.9 * v, -1.8 + .07 * math.sin(v * 9 + u * 3)) for u in np.linspace(0, 1, 5)] for v in np.linspace(0, 1, 12)]
        s.grid("t", G, "#e8dcc0" if e > 0 else "#a5281f", "cloth", "body", .012, out=(0, 0, 0))
    return s


def a_stand():
    """อัฒจันทร์ไม้ไผ่สามขั้น หลังคาแฝก ยาว 9 หันหน้า -z"""
    s = Du("kstand")
    s.old = .14
    L = 9.0
    for i in range(5):
        x = -L / 2 + i * L / 4
        s.bam((x, 0, 1.6), (x, 4.6, 1.6), .075, i)
        s.bam((x, 0, -1.5), (x, 3.7, -1.5), .07, i + 3)
        for k in range(3):
            z = -1.0 + k * 1.0
            s.bam((x, 0, z), (x, .6 + k * .55, z), .055, i + k)
        s.bam((x, .1, -1.3), (x, 1.9, 1.5), .05, 2)
        s.bam((x, 3.62, -2.1), (x, 4.75, 2.2), .055, 5)
    for k in range(3):
        for j in range(6):
            z = -1.45 + k * 1.0 + j * .15
            s.bam((-L / 2 - .15, .62 + k * .55, z), (L / 2 + .15, .62 + k * .55, z), .055, j + k * 6)
    s.bam((-L / 2, 1.5, -1.55), (L / 2, 1.5, -1.55), .045, 1)
    Q = random.Random(4)
    for r in range(6):
        z0 = -2.15 + r * .74
        n = 26
        G = []
        for v in np.linspace(0, 1, 4):
            z = z0 + .95 * v
            G.append([(-L / 2 - .4 + (L + .8) * u, 3.66 + (z + 2.1) * .264 + .10 - .05 * (1 - v) + .025 * math.sin(u * 90 + r), z - (.10 * Q.random() if v == 0 else 0)) for u in np.linspace(0, 1, n * 3)])
        s.grid("t", G, srgb(KTH) * Q.uniform(.82, 1.12), "straw", "body", .07, out=(0, 0, 0))
    G = [[(x, 3.55 - .5 * v - .12 * abs(math.sin(x * 1.4)) * v, -2.18 + .02 * math.sin(x * 7)) for x in np.linspace(-L / 2, L / 2, 49)] for v in (0, .5, 1)]
    s.grid("t", G, "#a5281f", "cloth", "body", .010, out=(0, 0, 0))
    return s


def a_shed():
    """โรงช้างหลังคาแฝก เสาซุง ยาว 15 ลึก 7 เปิดด้าน -z"""
    s = Hb("kshed")
    s.old = .16
    L, W, H = 15.0, 7.0, 4.3
    for i in range(4):
        x = -L / 2 + .5 + i * (L - 1) / 3
        for z in (-W / 2 + .4, W / 2 - .4):
            _klog(s, x, z, H, .20, 400 + i * 2 + int(z > 0))
        s.log((x, H - .45, -W / 2 - .3), (x, H - .45, W / 2 + .3), .12, i, seg=8)
        s.log((x, H - .5, 0), (x, H + 2.0, 0), .10, i + 3, seg=8)
        for e in (-1, 1):
            s.log((x, H - .35, e * (W / 2 + .5)), (x, H + 2.05, 0), .075, i + 7, seg=7)
    for z, y in ((-W / 2 + .4, H - .25), (W / 2 - .4, H - .25), (0, H + 2.05)):
        s.log((-L / 2 - .4, y, z), (L / 2 + .4, y, z), .11, 2, seg=8)
    s.thatch(L + 1.2, W + 2.2, 2.6, H - .55)
    for i in range(3):                                         # คอกกั้นและรางหญ้า
        x = -L / 2 + .5 + (i + .5) * (L - 1) / 3
        s.beam((x - 1.8, .75, W / 2 - .9), (x + 1.8, .75, W / 2 - .9), .7, .10, KW2)
        for z in (-.32, .32):
            s.beam((x - 1.8, .95, W / 2 - .9 + z), (x + 1.8, .95, W / 2 - .9 + z), .08, .42, KW1)
        for e in (-1.6, 1.6):
            s.beam((x + e, 0, W / 2 - .9), (x + e, .75, W / 2 - .9), .14, .14, KW2)
        _hay(s, x, .85, W / 2 - .9, 1.5, .34, .45, 20 + i)
    return s


def _hay(s, x, y, z, rx, rz, h, seed, col="#8f9a4a"):
    """กองหญ้าหรืออ้อย ก้านจริงทับซ้อน"""
    Q = random.Random(seed)
    s.lathe("t", [(1.0, 0), (.95, .3), (.6, .75), (.001, 1.0)], (0, 0, 0), srgb(col) * .7, "straw", "body", 14)
    p = s.parts[-1]
    p["V"] = np.asarray(p["V"], float) * [rx, h * .92, rz] + [x, y, z]
    for _ in range(int(70 * max(rx, rz))):
        a, q = Q.uniform(0, 6.28), math.sqrt(Q.random())
        c = np.array([x + rx * q * math.cos(a), y + h * (1 - q ** 2) * .95 + .02, z + rz * q * math.sin(a)])
        d = np.array([Q.uniform(-1, 1), Q.uniform(-.25, .35), Q.uniform(-1, 1)]) * .38
        s.tube("t", [c - d, c + [0, .04, 0], c + d], [.014, .016, .004], srgb(col) * Q.uniform(.75, 1.35), "straw", "body", 3)


def a_cane():
    """กองอ้อย กล้วย และหญ้าเลี้ยงช้าง"""
    s = Hb("kcane")
    s.old = .08
    _hay(s, -.9, 0, .1, 1.0, .85, .85, 5)
    Q = random.Random(8)
    for i in range(34):
        r, k = divmod(i, 8)
        x0 = .35 + r * .06
        s.tube("t", [(x0 + Q.uniform(-.1, .1), .06 + r * .11, -.55 + k * .13 + r * .05), (x0 + 2.0 + Q.uniform(-.2, .2), .06 + r * .11 + Q.uniform(0, .05), -.55 + k * .13 + r * .05 + Q.uniform(-.06, .06))], .045, srgb(Q.choice(("#7a4a5a", "#8a6a4a", "#94884a"))) * Q.uniform(.8, 1.2), "wood", "body", 6)
    for x in (.8, 1.8):
        s.tube("t", [(x, .02, -.62), (x, .55, -.55), (x + .02, .62, .1), (x, .5, .55), (x, .02, .62)], .022, RP, "straw", "body", 5, sub=2)
    for j in range(3):                                         # เครือกล้วย
        cx, cz = -.2 + j * .55, -1.05 + .1 * j
        for r in range(4):
            for i in range(8):
                a = i * math.tau / 8 + r * .4
                R_ = .16 - r * .015
                p = np.array([cx + R_ * math.cos(a), .10 + r * .11, cz + R_ * math.sin(a)])
                s.tube("t", [p * 1, p + [.05 * math.cos(a), .06, .05 * math.sin(a)], p + [.04 * math.cos(a), .15, .04 * math.sin(a)]], [.012, .024, .008], ("#c9b23a", "#8fa03c")[j % 2], "leather", "body", 5)
        s.tube("t", [(cx, .05, cz), (cx, .72, cz)], .03, "#6a7a3a", "wood", "body", 6)
    return s


def a_pole():
    """คันจามคล้องช้าง ไม้ไผ่ยาว 3.8 จับที่จุดกำเนิด ปลาย +y มีบ่วงหนัง"""
    s = Du("kpole")
    s.old = .05
    s.bam((0, -1.0, 0), (.03, 2.8, .02), .030, 2, seg=9)
    s.tube("t", [(.03 + .34 * math.sin(a), 2.74 + .46 * (1 - math.cos(a)) * .9, .02 + .05 * math.sin(a * 2)) for a in np.linspace(0, math.tau, 25)], .022, "#a08050", "straw", "body", 7)
    s.tube("t", [(.03, 2.74, .02), (.08, 2.2, .08), (.06, 1.4, .12), (.10, .6, .10), (.06, -.2, .12), (.12, -.9, .10)], .016, "#a08050", "straw", "body", 5, sub=3)
    for y in (2.66, 1.9, .9, .12):
        s.wrap(.02, y, .01, .032, 4, .012)
    s.lathe("t", [(.036, 0), (.040, .05), (.036, .10)], (0, -.12, 0), "#a5281f", "cloth", "body", 9)
    s.lathe("t", [(.036, 0), (.040, .05), (.036, .10)], (0, .14, 0), GO, "cloth", "body", 9)
    return s


def a_noose():
    """บ่วงหนังปะกำ วงรัศมี .5"""
    s = Hb("knoose")
    s.old = .05
    for k in range(2):
        s.tube("t", [((.5 + .03 * k) * math.cos(a), .02 * math.sin(a * 3 + k), (.5 + .03 * k) * math.sin(a)) for a in np.linspace(0, math.tau, 29)], .030, "#a08050", "straw", "body", 7)
    s.lathe("t", [(.05, -.09), (.065, 0), (.05, .09)], (.52, 0, 0), "#7a5a34", "leather", "body", 9)
    return s


def a_rack():
    """ราวแขวนเชือกปะกำ ตะขอ และสัปคับ"""
    s = Hb("krack")
    s.old = .12
    for x in (-1.7, 1.7):
        s.log((x, 0, -.3), (x, 2.2, 0), .07, 1, seg=8)
        s.log((x, 0, .3), (x, 2.2, 0), .07, 2, seg=8)
    s.log((-2.0, 2.12, 0), (2.0, 2.12, 0), .07, 4, seg=8)
    Q = random.Random(3)
    for i in range(5):
        x = -1.35 + i * .55
        for k in range(5):
            r = .24 + .012 * k
            s.tube("t", [(x + .02 * k - .04, 2.05 - r * 1.7 * (1 - math.cos(a)) * .5 - .0, r * .6 * math.sin(a)) for a in np.linspace(0, math.tau, 19)], .020, srgb(RP) * Q.uniform(.75, 1.1), "straw", "body", 5)
    for i in range(3):                                         # ตะขอช้าง
        x = 1.15 + i * .17
        s.tube("t", [(x, .15, .30), (x, 1.25, .12)], .022, KRD, "wood", "body", 7)
        s.tube("t", [(x, 1.25, .12), (x, 1.42, .10), (x + .10, 1.46, .10), (x + .13, 1.36, .10)], [.02, .018, .014, .003], IR, "metal", "body", 6, sub=2)
    s.bx((-.7, .22, .95), (1.3, .16, 1.0), KRD)                # สัปคับวางพื้น
    for z in (.5, 1.4):
        s.beam((-1.35, .5, z), (-.05, .5, z), .06, .24, KRD2)
        s.beam((-1.4, .66, z), (0, .66, z), .07, .06, GO, "gold")
    for x in (-1.35, -.05):
        s.beam((x, .5, .5), (x, .5, 1.4), .06, .24, KRD2)
    return s


def a_wall():
    """กำแพงอิฐเตี้ยล้อมเพนียด 6 เมตร สูง 1.9 สันกลม"""
    s = Hb("kbwall")
    s.old, s.grime = .18, .3
    for z, ry, q in ((.45, 0, 0), (-.45, math.pi, 1)):
        F = s.face(0, z, ry)
        s.pwall(F, -3, 3, -.4, 1.62, (), .3, .45, 340 + q, None, .46, .9, col="#d2c8b2", brick="#9c5a44")
        s.B(F, 0, .10, .10, (6, .7, .22), "#8a5642", "brick")
    G = [[(x, 1.62 + .34 * math.sin(a), .56 * math.cos(a)) for x in np.linspace(-3, 3, 13)] for a in np.linspace(0, math.pi, 8)]
    s.grid("t", G, "#c9bfa9", "stone", "body", 0, out=(0, 0, 0))
    s.bx((-3, .85, 0), (.62, 2.3, 1.22), "#d2c8b2", "stone")
    s.redent([(.40, 0), (.44, .06), (.44, .16), (.22, .34), (.03, .62)], LM2, "stone", 1, .1, at=(-3, 1.98, 0))
    return s


def a_horn():
    """แท่นเป่าเขาเรียกพราน เขาควายใหญ่บนขาไม้ กับฆ้อง"""
    s = Hb("khorn")
    s.old = .08
    for e in (-1, 1):
        s.beam((e * .9, 0, -.3), (e * .75, 1.5, 0), .10, .10, KRD)
        s.beam((e * .9, 0, .3), (e * .75, 1.5, 0), .10, .10, KRD)
    s.beam((-1.0, 1.45, 0), (1.0, 1.45, 0), .12, .14, KRD2)
    P = [(-.95, 1.72, 0), (-.5, 1.60, 0), (0, 1.62, 0), (.45, 1.80, 0), (.78, 2.12, 0), (.92, 2.45, 0)]
    s.tube("t", P, [.03, .055, .08, .11, .145, .17], "#2e2622", "eye", "body", 16, sub=5)
    for i, r in ((1, .075), (3, .13), (4, .165)):
        d = np.array(P[min(i + 1, 5)]) - np.array(P[i - 1])
        s.lathe("t", [(r, -.05), (r + .02, 0), (r, .05)], P[i], GO, "metal", "body", 16, ax=d / np.linalg.norm(d))
    s.lathe("t", [(.001, .02), (.10, .05), (.13, .02), (.42, 0), (.47, -.05), (.46, -.10)], (0, .85, .12), "#b8893a", "metal", "body", 26, ax=(0, 0, 1))
    for e in (-1, 1):
        s.tube("t", [(e * .3, 1.42, .05), (e * .28, 1.18, .10)], .014, RP, "straw", "body", 5)
    s.tube("t", [(-.85, 1.44, .06), (-.92, .95, .10), (-.85, .7, .14)], .010, "#a5281f", "cloth", "body", 5)
    return s


KRAAL = [a_fence, a_fence1, a_gate, a_leaf, a_tether, a_pav, a_shrine, a_stand, a_shed, a_cane, a_pole, a_noose, a_rack, a_wall, a_horn]
