"""ในอาคารท่าเรือ (ร้านจีน โกดัง สถานีฮอลันดา) และของในพิธีเลื่อนยศกับขบวนเสด็จ  ประตูอยู่ด้าน +z พื้นที่ y=0"""
ROOM = []


def _shell(s, L, D, H, col=LM, brick=BK, holes=((), (), (), ()), peel=.9, seed=1, dado=None):
    """ผนังสี่ด้านหันเข้าใน เห็นเฉพาะด้านในห้อง  holes = [หลัง, ขวา, หน้า(ประตู), ซ้าย]"""
    Fs = [s.face(0, -D / 2, 0), s.face(L / 2, 0, -HF), s.face(0, D / 2, math.pi), s.face(-L / 2, 0, HF)]
    for i, (F, w) in enumerate(zip(Fs, (L, D, L, D))):
        s.pwall(F, -w / 2, w / 2, 0, H, holes[i], .4, peel, seed + i, None, .42, .9, 0, col, brick)
        s.B(F, 0, .10, .03, (w, .20, .08), DW2)
    return Fs


def _ceil(s, L, D, H, n=7, col=DW3, bm=DW2, main=2):
    m = int(L / .36)
    R = random.Random(3)
    for i in range(m):                                          # ฝ้ากระดาน เห็นจากด้านล่าง
        x0, x1 = -L / 2 + L * i / m, -L / 2 + L * (i + 1) / m - .012
        s.grid("t", [[(x, H, z) for x in (x0, x1)] for z in (-D / 2, D / 2)], srgb(col) * R.uniform(.7, 1.05), "wood", "body", 0, out=(0, H + 9, 0))
    s.grid("t", [[(x, H + .04, z) for x in (-L / 2 - .3, L / 2 + .3)] for z in (-D / 2 - .3, D / 2 + .3)], DW4, "wood", "body", 0, out=(0, H + 9, 0))
    for i in range(n):
        z = -D / 2 + D * (i + .5) / n
        s.bx((0, H - .11, z), (L, .22, .18), bm)
    for i in range(main):
        x = -L / 2 + L * (i + 1) / (main + 1)
        s.bx((x, H - .33, 0), (.28, .32, D), bm)


def _pwin(s, F, u, y, w, h, bars=5, col=DW2):
    for e in (-1, 1):
        s.B(F, u + e * w / 2, y + h / 2, -.02, (.13, h + .2, .16), col)
        s.B(F, u, y + (h if e > 0 else 0), -.02, (w + .26, .13, .20), col)
    for i in range(1, bars):
        s.B(F, u - w / 2 + w * i / bars, y + h / 2, -.16, (.035, h, .035), col)
    for i in range(1, 4):
        s.B(F, u, y + h * i / 4, -.16, (w, .035, .035), col)


def _door(s, F, w=1.9, h=2.7, col="#6a4a33"):
    for e in (-1, 1):
        s.B(F, e * (w / 2 + .10), h / 2, .02, (.22, h + .1, .30), DW2)
        s.board(F, e * w / 2, h / 2 - .02, .10, -e * w * .49, h - .08, col=col, a=1.35, seed=e)
    s.B(F, 0, h + .10, .02, (w + .62, .24, .30), DW2)


def _shelf(s, F, u0, u1, ys, d=.5, col=DW, fill=None, back=True, y1=None):
    w = u1 - u0
    top = y1 or ys[-1] + .75
    for u in np.linspace(u0, u1, max(2, int(round(w / 1.7)) + 1)):
        s.B(F, u, top / 2, d / 2, (.08, top, d), DW2)
    if back:
        s.B(F, (u0 + u1) / 2, top / 2, .03, (w, top, .04), srgb(DW4) * 1.1)
    for y in list(ys) + [top]:
        s.B(F, (u0 + u1) / 2, y, d / 2, (w + .06, .06, d + .04), col)
    if fill:
        for k, y in enumerate(ys):
            n = max(1, int(w / fill[1]))
            for i in range(n):
                u = u0 + w * (i + .5) / n
                x, z = F(u, d * .52)
                fill[0](x, y + .03, z, k * 31 + i)


def _pots(s, big=1.0):
    C = (PC, PC, "#5f7a6a", "#7a4a30", PC, "#8a6a34", "#3f5f7a")
    def f(x, y, z, k):
        r = (.10, .12, .09, .13)[k % 4] * big
        c = C[(k * 5 + k // 3) % 7]
        P = [[(r * .5, 0), (r, r * 1.1), (r * .8, r * 1.9), (r * .45, r * 2.2), (r * .55, r * 2.5), (.001, r * 2.3)], [(r * .45, 0), (r * .9, r * .4), (r * 1.15, r * .95), (r * 1.08, r * .95), (.001, r * .3)], [(r * .6, 0), (r * .8, r * .3), (r * .85, r * 1.6), (r * .5, r * 1.9), (r * .55, r * 2.1), (.001, r * 2.15)]][k % 3]
        s.lathe("t", P, (x, y, z), c, "stone", "body", 11)
        if c == PC:
            s.fine = True
            s.lathe("t", [(P[1][0] * .97, P[1][1] - .02), (P[1][0] * 1.02, P[1][1]), (P[1][0] * .97, P[1][1] + .02)], (x, y, z), BL, "stone", "body", 11)
            s.fine = False
    return f


def _stool(s, x, z, r=.2, h=.46, col=DW):
    s.lathe("t", [(.001, h - .05), (r, h - .05), (r * 1.05, h - .02), (r, h), (.001, h)], (x, 0, z), col, "wood", "body", 14)
    for i in range(4):
        a = i * 1.571 + .785
        s.beam((x + math.cos(a) * r * .7, h - .05, z + math.sin(a) * r * .7), (x + math.cos(a) * r, 0, z + math.sin(a) * r), .045, .045, DW2)


def _table(s, x, z, w, d, h=.8, col=DW, ry=0, leg=.09):
    c, n = math.cos(ry), math.sin(ry)
    P = lambda a, y, b: (x + a * c + b * n, y, z - a * n + b * c)
    s.bx(P(0, h - .035, 0), (w, .07, d), col, "wood", ry)
    s.bx(P(0, h - .13, 0), (w - .16, .12, d - .16), DW2, "wood", ry)
    for a in (-1, 1):
        for b in (-1, 1):
            s.bx(P(a * (w / 2 - leg), (h - .07) / 2, b * (d / 2 - leg)), (leg, h - .07, leg), DW2, "wood", ry)


def _chair(s, x, z, ry, col="#5a3a26", seat="#7a2f24"):
    c, n = math.cos(ry), math.sin(ry)
    P = lambda a, y, b: (x + a * c + b * n, y, z - a * n + b * c)
    s.bx(P(0, .47, 0), (.50, .08, .48), seat, "leather", ry)
    for a in (-1, 1):
        s.bx(P(a * .22, .23, .2), (.055, .46, .055), col, "wood", ry)
        s.bx(P(a * .22, .56, -.21), (.055, 1.12, .055), col, "wood", ry)
        s.bx(P(a * .22, .12, 0), (.04, .04, .42), col, "wood", ry)
    s.bx(P(0, .92, -.21), (.40, .30, .04), seat, "leather", ry)
    s.bx(P(0, 1.10, -.21), (.48, .06, .06), col, "wood", ry)


def _book(s, x, y, z, w=.3, d=.22, h=.05, ry=0, col="#6a3a24"):
    s.bx((x, y + h / 2, z), (w, h, d), col, "leather", ry)
    s.bx((x, y + h / 2, z), (w * .97, h * .7, d * 1.01), "#e2d8bd", "cloth", ry)


def _hide(s, x, y, z, n=5, ry=0, seed=1):
    """มัดหนังกวางพับซ้อน"""
    R = random.Random(seed)
    for i in range(n):
        s.sack2(x + R.uniform(-.04, .04), y + i * .10, z + R.uniform(-.04, .04), 1.15, .13, .78, ry + R.uniform(-.05, .05), srgb("#9a6f45") * R.uniform(.75, 1.15))
    c, q = math.cos(ry), math.sin(ry)
    for e in (-.3, .3):
        s.bx((x + e * c, y + n * .05 + .02, z - e * q), (.05, n * .10 + .06, .80), RP, "straw", ry)


def r_shop():
    s = Hb("rshop")
    s.old = 0
    L, D, H = 14.0, 10.5, 4.5
    n = int(L / .5)
    R = random.Random(1)
    for i in range(int(L / .55)):
        for j in range(int(D / .55)):
            x, z = -L / 2 + .55 * (i + .5), -D / 2 + .55 * (j + .5)
            s.bx((min(x, L / 2 - .27), -.03, min(z, D / 2 - .27)), (.535, .06, .535), srgb("#9a5f45") * R.uniform(.8, 1.12), "stone")
    ho = [(), ((-2.4, 1.3, 1.5, 1.5, 0), (2.4, 1.3, 1.5, 1.5, 0)), ((0, 1.9, .01, 2.7, 0), (-4.6, 1.5, 1.4, 1.5, 0), (4.6, 1.5, 1.4, 1.5, 0)), ()]
    B_, Rt, Fr, Lf = _shell(s, L, D, H, "#d8cdb4", BK, ho, 1.1, 121)
    for F, u, w in ((Rt, -2.4, 1.3), (Rt, 2.4, 1.3), (Fr, -4.6, 1.5), (Fr, 4.6, 1.5)):
        _pwin(s, F, u, 1.5 if w < 1.4 else 1.4, w, 1.5, 6)
    _door(s, Fr, col="#7a2a1e")
    _ceil(s, L, D, H, 8, "#5f4634", "#7a2a1e", 2)
    for F, w in ((B_, L), (Rt, D), (Fr, L), (Lf, D)):           # โครงไม้แดงรอบห้อง
        s.B(F, 0, H - .55, .05, (w, .20, .14), "#7a2a1e")
        s.B(F, 0, 3.0, .04, (w, .12, .10), DW2)
    for x in (-L / 2 + .16, -L / 6, L / 6, L / 2 - .16):
        for z in (-D / 2 + .16, D / 2 - .16):
            s.post4(x, z, 0, H, .24, "#7a2a1e")
    for x in (-L / 6, L / 6):                                    # เสากลม
        s.lathe("t", [(.30, 0), (.32, .10), (.24, .22), (.19, .28), (.18, H - .5), (.24, H - .46)], (x, 0, -1.2), "#7a2a1e", "wood", "body", 16)
        s.lathe("t", [(.33, 0), (.36, .08), (.30, .20), (.22, .22)], (x, 0, -1.2), "#9a9484", "stone", "body", 16)
    # หลังร้าน: ชั้นลายครามกับตู้ยาลิ้นชัก
    _shelf(s, B_, -6.7, -2.5, (.45, 1.1, 1.7, 2.3), .5, DW, (_pots(s), .34), y1=2.92)
    _shelf(s, B_, 2.5, 6.7, (.45, 1.1, 1.7, 2.3), .5, DW, (_pots(s, 1.1), .38), y1=2.92)
    s.B(B_, 0, 1.45, .28, (4.6, 2.9, .5), DW2)
    for j in range(8):
        for i in range(12):
            u, y = -2.08 + i * .378, .32 + j * .33
            s.B(B_, u, y, .545, (.35, .30, .035), srgb("#7a4a2c") * R.uniform(.85, 1.12))
            s.fine = True
            x, z = B_(u, .58)
            s.lathe("t", [(.022, 0), (.016, .012), (.001, .02)], (x, y, z), GO, "metal", "body", 6, ax=(0, 0, 1))
            s.fine = False
    s.B(B_, 0, 3.55, .16, (3.2, .95, .10), "#2a1a12")
    s.B(B_, 0, 3.55, .22, (2.96, .74, .04), "#7a2a1e")
    for i, c in enumerate("福興號"):
        s.glyph(B_, c, -.92 + i * .92, 3.55, .27, .84, GO, .04)
    # เคาน์เตอร์ยาว ตราชั่ง ลูกคิด
    s.bx((0, .52, -2.75), (5.4, 1.04, .75), DW3)
    s.bx((0, 1.07, -2.75), (5.7, .09, .95), DW)
    s.fine = True
    for i in range(9):
        s.bx((-2.4 + i * .6, .54, -2.36), (.46, .76, .04), "#7a4a2c")
        s.bx((-2.4 + i * .6, .54, -2.335), (.30, .56, .03), DW2)
    s.fine = False
    s.bx((-1.1, 1.14, -2.7), (.62, .05, .30), DW2)
    s.fine = True
    for i in range(9):
        for j in range(5):
            s.lathe("t", [(.001, -.012), (.024, -.006), (.024, .006), (.001, .012)], (-1.36 + i * .065, 1.18, -2.79 + j * .045 + (.02 if (i + j) % 3 else 0)), "#2a1a12", "wood", "body", 6, ax=(0, 0, 1))
    s.fine = False
    s.tube("t", [(1.2, 1.12, -2.75), (1.2, 1.72, -2.75)], .022, GO, "metal", "body", 7)
    s.tube("t", [(.85, 1.68, -2.75), (1.55, 1.70, -2.75)], .015, GO, "metal", "body", 6)
    for e in (-1, 1):
        for a in range(3):
            s.tube("t", [(1.2 + e * .34, 1.69, -2.75), (1.2 + e * .34 + .10 * math.cos(a * 2.09), 1.30, -2.75 + .10 * math.sin(a * 2.09))], .005, GO, "metal", "body", 3)
        s.lathe("t", [(.001, 0), (.10, .01), (.13, .04), (.12, .04), (.001, .02)], (1.2 + e * .34, 1.29, -2.75), GO, "metal", "body", 12)
    _book(s, .1, 1.115, -2.7, .42, .30, .05, .1)
    _porc(s, 2.35, 1.115, -2.8, .15)
    s.jar(-2.4, -2.8, .15, 1.115, "#7a3f2a")
    # โต๊ะผ้าไหม
    for x, z in ((-4.6, .2), (-4.6, 2.3)):
        _table(s, x, z, 2.6, 1.15, .72, DW)
        for i in range(10):
            c = ("#9c3a2a", "#c79a3a", "#3f5f7a", "#7f4a64", "#5f7a5a", "#d8c8a0", "#8a2a1e", "#2f6a66", "#b8743a", "#6a4a7a")[(i * 3 + int(z)) % 10]
            s.bx((x - 1.05 + (i % 5) * .52, .79 + (i // 5) * .14, z + .02 * (i % 3)), (.46, .13, .92), c, "brocade" if i % 3 == 0 else "cloth", .03 * ((i % 3) - 1))
    for i, c in enumerate(("#9c3a2a", "#c79a3a", "#3f6a72")):    # ผ้าแขวนโชว์
        G = [[(-6.72 + .10 * math.sin(v * 5 + u * 9) * v, 2.85 - 2.0 * v, -1.2 + i * 1.35 + u * 1.05) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 7)]
        s.grid("t", G, c, "brocade", "body", .01, out=(-9, 1, 0))
        s.tube("t", [(-6.75, 2.88, -1.3 + i * 1.35), (-6.75, 2.88, -.05 + i * 1.35)], .03, DW2, "wood", "body", 6)
    # โต๊ะน้ำชา
    s.lathe("t", [(.001, .70), (.62, .70), (.66, .73), (.62, .77), (.001, .77)], (4.5, 0, 1.4), "#5a2a1c", "wood", "body", 22)
    s.lathe("t", [(.34, 0), (.30, .06), (.10, .14), (.09, .55), (.26, .70)], (4.5, 0, 1.4), "#4a2218", "wood", "body", 12)
    for i in range(4):
        a = i * 1.571 + .5
        s.lathe("t", [(.16, 0), (.21, .12), (.22, .24), (.19, .40), (.20, .44), (.001, .46)], (4.5 + 1.02 * math.cos(a), 0, 1.4 + 1.02 * math.sin(a)), PC if i % 2 else "#3f5f7a", "stone", "body", 14)
        s.lathe("t", [(.02, 0), (.045, .03), (.05, .06), (.045, .06), (.001, .02)], (4.5 + .4 * math.cos(a), .77, 1.4 + .4 * math.sin(a)), PC, "stone", "body", 9)
    s.lathe("t", [(.06, 0), (.12, .05), (.11, .12), (.05, .16), (.02, .19), (.001, .2)], (4.5, .77, 1.4), "#6a3a28", "stone", "body", 12)
    s.tube("t", [(4.61, .85, 1.4), (4.70, .89, 1.4), (4.74, .94, 1.4)], [.022, .016, .010], "#6a3a28", "stone", "body", 6)
    # หิ้งบูชา
    s.B(Lf, 3.3, 1.9, .22, (1.0, .06, .42), "#7a2a1e")
    s.B(Lf, 3.3, 2.3, .06, (.8, .72, .06), "#7a2a1e")
    s.glyph(Lf, "福", 3.3, 2.32, .10, .52, GO, .02)
    x, z = Lf(3.3, .26)
    s.lathe("t", [(.05, 0), (.09, .04), (.10, .10), (.08, .11), (.001, .06)], (x, 1.93, z), GO, "metal", "body", 10)
    for e in (-.02, 0, .02):
        s.tube("t", [(x, 2.0, z + e), (x + .02, 2.26, z + e * 2.4)], .006, "#a03425", "straw", "body", 4)
    # โคมกับของมุมห้อง
    for x, z in ((-2.6, 1.0), (2.6, 1.0), (0, -1.9), (-4.6, -1.6), (4.6, -1.6)):
        _lan(s, x, 3.35, z, .27)
    s.jar(6.2, 4.3, .46, 0, "#7a3f2a")
    s.jar(5.3, 4.5, .36, 0, "#8a6a34")
    s.jar(6.35, 3.4, .34, 0, "#6e4a2e")
    s.crate2(-6.2, 0, 4.4, .85, .1)
    s.crate2(-5.3, 0, 4.5, .7, -.1)
    s.crate2(-6.1, .85, 4.4, .6, .3)
    s.sacks(6.2, -2.0, 0, (3, 2, 1), 0, 3)
    for i in range(3):
        s.basket(-6.3 + .1 * i, -3.7 + .72 * i, .30, .5, 0, i % 2 == 0)
    _porc(s, 2.0, 0, 4.5, .36)
    _porc(s, -2.0, 0, 4.5, .36)
    return s


def r_ware():
    s = Hb("rware")
    s.old = 0
    L, D, H = 20.0, 13.0, 5.4
    R = random.Random(2)
    for i in range(int(L / .4)):
        for a, b in ((-D / 2, -.02), (0, D / 2)):
            s.bx((-L / 2 + .4 * (i + .5), -.03, (a + b) / 2), (.388, .06, b - a), srgb(GW) * R.uniform(.62, .98))
    W = [(u, 1.4, 3.5, .95, 0) for u in (-7, -2.4, 2.4, 7)]
    ho = [W, ((-3, 1.4, 3.5, .95, 0), (3, 1.4, 3.5, .95, 0)), W[:1] + [(0, 2.6, .01, 3.0, 0)] + W[3:], ((-3, 1.4, 3.5, .95, 0), (3, 1.4, 3.5, .95, 0))]
    Fs = _shell(s, L, D, H, "#cfc5ad", BK, ho, .55, 131)
    for F, h in zip(Fs, ho):
        for u, w, y, hh, _ in h:
            if y > 1:
                _pwin(s, F, u, y, w, hh, 7)
    _door(s, Fs[2], 2.6, 3.0)
    # หลังคาโครงไม้เปลือย
    for sg in (1, -1):
        s.grid("t", [[(x, H + .05 + 2.6 * (1 - q), sg * D / 2 * q * 1.04) for x in (-L / 2 - .3, L / 2 + .3)] for q in (0, 1)], DW4, "wood", "body", 0, out=(0, 40, 0))
        m = int(L / .5)
        for i in range(m):
            x0, x1 = -L / 2 + L * i / m, -L / 2 + L * (i + 1) / m - .02
            s.grid("t", [[(x, H + 2.6 * (1 - q), sg * D / 2 * q) for x in (x0, x1)] for q in (0, .5, 1)], srgb(DW3) * R.uniform(.6, .95), "wood", "body", 0, out=(0, 40, 0))
    for e in (-1, 1):
        F = s.face(e * L / 2, 0, -e * HF)
        s.grid("t", [[(e * L / 2, H, z) for z in (-D / 2, 0, D / 2)], [(e * L / 2, H + 2.6 * (1 - abs(z) / (D / 2)) + .01, z) for z in (-D / 2, 0, D / 2)]], DW, "wood", "body", 0, out=(e * 40, H, 0))
    X = (-7.5, -2.5, 2.5, 7.5)
    for x in X:
        s.bx((x, H - .1, 0), (.30, .34, D), DW2)
        s.bx((x, H + 1.2, 0), (.24, 2.4, .24), DW2)
        for sg in (1, -1):
            s.beam((x, H + 2.5, 0), (x, H, sg * D / 2), .20, .24, DW2)
            s.beam((x, H + .3, sg * .1), (x, H + 1.35, sg * 2.6), .16, .18, DW2)
            s.post4(x, sg * 3.0, 0, H, .34, DW)
            s.bx((x, .10, sg * 3.0), (.6, .2, .6), "#8f8b7e", "stone")
            s.beam((x, H - 1.2, sg * 3.0), (x, H - .2, sg * 1.9), .15, .16, DW2)
            s.beam((x, H - 1.2, sg * 3.0), (x, H - .2, sg * 4.1), .15, .16, DW2)
    # ชั้นวางสองฝั่ง
    def fill(x, y, z, k):
        c = (k * 7 + k // 5) % 6
        if c == 0:
            s.sack2(x, y, z, .8, .34, .62, .1 * (k % 3))
        elif c == 1:
            s.basket(x, z, .30, .48, y, True)
        elif c == 2:
            s.crate2(x, y, z, .66, .05 * (k % 4))
        elif c == 3:
            s.bar(x, z, .27, .62, y)
        elif c == 4:
            _bale(s, x, y, z, .74, .5, .56, ("#b79b66", "#8f5846", "#c4ad80")[k % 3], .04)
        else:
            s.jar(x, z, .24, y, ("#7a3f2a", "#6e4a2e")[k % 2])
    _shelf(s, Fs[0], -9.6, -5.2, (.25, 1.35, 2.35), .9, DW, (fill, .92), False, 3.2)
    _shelf(s, Fs[0], 5.2, 9.6, (.25, 1.35, 2.35), .9, DW, (fill, .92), False, 3.2)
    _shelf(s, Fs[1], -5.6, 1.2, (.25, 1.35, 2.35), .9, DW, (fill, .92), False, 3.2)
    _shelf(s, Fs[3], -1.2, 5.6, (.25, 1.35, 2.35), .9, DW, (fill, .92), False, 3.2)
    # กองหนังกวาง ไม้ฝาง ลายครามในฟาง
    for i in range(3):
        for j in range(2):
            _hide(s, -5.2 + i * 1.35, .12, -1.0 + j * 1.0, 6 - (i + j) % 2, 0, i * 3 + j)
    s.bx((-3.85, .06, -.5), (4.4, .12, 2.2), GW2)
    for k, m in enumerate((6, 5, 4, 3)):
        for i in range(m):
            y, z = .16 + k * .26, 1.9 + (i - (m - 1) / 2) * .30
            s.tube("t", [(3.0 + .1 * math.sin(i * 3 + k), y, z), (6.6 + .1 * math.cos(i * 5), y, z)], .145, srgb("#8a3f2a") * R.uniform(.75, 1.1), "bark", "body", 8)
    for x in (3.4, 6.2):
        s.bx((x, .05, 1.9), (.16, .1, 2.0), DW2)
        s.post4(x, 2.95, 0, 1.0, .12, DW2)
        s.post4(x, .85, 0, 1.0, .12, DW2)
    for x, z in ((4.0, -1.6), (5.2, -1.4), (4.6, -2.5)):
        s.crate2(x, 0, z, .95, .1 * x, .62)
        s.lathe("t", [(.001, .1), (.40, .04), (.42, 0)], (x, .62, z), "#b79b66", "straw", "body", 10)
        for a in range(3):
            _porc(s, x + .2 * math.cos(a * 2.1), .60, z + .2 * math.sin(a * 2.1), .09)
    # โต๊ะนายคลัง
    _table(s, 0, -4.6, 2.2, .95, .80, DW)
    _book(s, -.35, .80, -4.6, .52, .36, .07, .1)
    _book(s, .55, .80, -4.7, .34, .26, .06, -.3, "#33445a")
    _book(s, .56, .86, -4.7, .32, .24, .05, .1, "#7a2a1e")
    s.lathe("t", [(.05, 0), (.06, .03), (.03, .06), (.001, .05)], (.10, .80, -4.4), "#2a2a2a", "metal", "body", 9)
    s.lathe("t", [(.05, 0), (.05, .015), (.018, .02), (.018, .16), (.001, .16)], (-.9, .80, -4.5), "#e6dcc0", "cloth", "body", 8)
    _stool(s, 0, -5.45, .22, .48)
    # ของตามพื้น
    for i, (x, z) in enumerate(((-8.6, 3.6), (-7.8, 3.9), (-8.3, 4.6), (-8.9, 4.7))):
        s.bar(x, z, .36, .95)
    s.bar(-8.4, 4.1, .35, .92, .95)
    s.sacks(-5.4, 5.4, 0, (4, 3, 2), HF, 4)
    s.sacks(-3.6, 5.5, 0, (3, 3, 1), HF, 6, "#a8926a")
    for x, z, k, y in ((7.9, 4.6, 1.0, 0), (9.0, 4.8, .9, 0), (8.4, 5.6, .85, 0), (8.3, 4.7, .8, 1.0), (6.8, 5.5, .8, 0)):
        s.crate2(x, y, z, k, .1 * z)
    s.coil(6.0, 0, 4.3, .45, 5)
    s.coil(-6.4, 0, 3.4, .40, 4)
    for e in (-1, 1):                                           # บันไดพาดชั้น
        s.beam((9.2 - .0, .02, -.6 + e * .24), (8.95 + .55, 3.4, -.6 + e * .24), .06, .09, DW2)
    for i in range(9):
        s.bx((9.23 + .03 * i, .35 + i * .34, -.6), (.05, .05, .46), DW)
    s.tube("t", [(0, H + .1, 0), (0, 3.3, 0)], .03, RP, "straw", "body", 5)      # รอกกลางโกดัง
    s.lathe("t", [(.001, -.16), (.13, -.13), (.14, .13), (.001, .16)], (0, 3.2, 0), DW2, "wood", "body", 10)
    s.tube("t", [(0, 3.05, 0), (0, 2.78, 0), (.10, 2.62, 0), (0, 2.54, 0), (-.10, 2.64, 0)], .03, IR, "metal", "body", 6, sub=3)
    for x, z in ((-5, 0), (5, 0), (0, -4.4), (0, 4.6)):         # ตะเกียงแขวน
        s.tube("t", [(x, H, z), (x, 3.55, z)], .012, IR, "metal", "body", 4)
        s.lathe("t", [(.14, 0), (.16, .03), (.15, .06), (.15, .30), (.17, .33), (.06, .44), (.001, .48)], (x, 3.1, z), IR, "metal", "body", 8)
        s.lathe("t", [(.152, .07), (.152, .29)], (x, 3.1, z), "#ffce7a", "eye", "body", 8)
    return s


def r_voc():
    s = Hb("rvoc")
    s.old = 0
    L, D, H = 15.0, 11.0, 4.6
    R = random.Random(5)
    k = .75
    for i in range(int(L / k)):
        for j in range(int(D / k) + 1):
            z = min(-D / 2 + k * (j + .5), D / 2 - .2)
            s.bx((-L / 2 + k * (i + .5), -.03, z), (k - .012, .06, k - .012), srgb("#d3cdbd" if (i + j) % 2 else "#3f4348") * R.uniform(.9, 1.08), "stone")
    ho = [((-4.8, 1.3, 1.3, 2.0, 1), (4.8, 1.3, 1.3, 2.0, 1)), ((-2.8, 1.3, 1.3, 2.0, 1), (2.8, 1.3, 1.3, 2.0, 1)), ((0, 2.0, .01, 2.9, 1), (-4.9, 1.3, 1.3, 2.0, 1), (4.9, 1.3, 1.3, 2.0, 1)), ()]
    B_, Rt, Fr, Lf = _shell(s, L, D, H, "#dfd8c6", BK, ho, 2.4, 141)
    for F, h in zip((B_, Rt, Fr), ho):
        for u, w, y, hh, _ in h:
            if y > 1:
                s.swin(F, u, y, w, hh, 1, 0, 3, 2.4, "grid", .18, True, False)
    _ceil(s, L, D, H, 9, "#6a4c36", "#4a3324", 2)
    for F, w in ((B_, L), (Rt, D), (Fr, L), (Lf, D)):           # กระเบื้องเดลฟต์ฟ้าขาวริมผนัง
        n = int(w / .32)
        for i in range(n):
            u = -w / 2 + w * (i + .5) / n
            if F is Fr and abs(u) < 1.35:
                continue
            for j in range(3):
                s.B(F, u, .36 + j * .31, .055, (w / n - .012, .30, .03), "#e2e4e0", "stone")
                s.fine = True
                m = (i * 3 + j * 5) % 4
                x, z = F(u, .073)
                s.lathe("t", [(.001, .006), (.05 + .015 * m, .004), (.062 + .015 * m, 0)], (x, .36 + j * .31, z), BL, "stone", "body", 8 - m, ax=F.n)
                for a in (-1, 1):
                    for b in (-1, 1):
                        s.B(F, u + a * .12, .36 + j * .31 + b * .12, .073, (.04, .04, .006), BL, "stone")
                s.fine = False
        if F is not Fr:
            s.B(F, 0, 1.18, .06, (w, .08, .10), DW)
    for e in (-1, 1):
        s.B(Fr, e * 1.12, 1.45, .03, (.24, 2.9, .28), DW2)
        s.board(Fr, e * 1.0, 1.42, .12, -e * .98, 2.75, a=1.35, col="#33503f", seed=e)
    # โต๊ะนายสถานี
    _table(s, 0, -3.3, 3.0, 1.35, .82, "#5a3322", 0, .14)
    G = [[(x, .83 + .004 * math.sin(x * 5), z) for x in np.linspace(-1.1, 1.0, 5)] for z in (-3.85, -2.8)]
    s.grid("t", G, "#e0d2ac", "cloth", "body", .008, out=(0, -4, -3))
    s.fine = True
    for P in ([(-.9, -3.7), (-.5, -3.5), (-.6, -3.2), (-.2, -3.0)], [(.1, -3.75), (.3, -3.4), (.05, -3.2), (.5, -2.95), (.8, -3.1)]):
        s.tube("t", [(x, .842, z) for x, z in P], .012, "#6a4a2c", "straw", "body", 4, sub=3)
    s.fine = False
    _book(s, 1.2, .83, -3.55, .40, .30, .08, .2, "#33445a")
    _book(s, 1.18, .91, -3.55, .36, .27, .06, -.1, "#7a2a1e")
    s.lathe("t", [(.06, 0), (.07, .05), (.03, .08), (.001, .07)], (.85, .83, -2.9), "#2a2a2a", "metal", "body", 9)
    s.tube("t", [(.86, .88, -2.9), (.95, 1.12, -2.96)], [.006, .02], "#efe8d8", "cloth", "body", 5, .4)
    for x in (-1.25, 1.35):
        s.lathe("t", [(.09, 0), (.09, .02), (.03, .04), (.025, .22), (.05, .25), (.018, .26), (.018, .42), (.001, .43)], (x, .83, -3.75), GO, "metal", "body", 10)
    _chair(s, 0, -4.35, 0)
    _chair(s, -.9, -2.05, math.pi - .2)
    _chair(s, .9, -2.05, math.pi + .2)
    # แผนที่ใหญ่บนผนังหลัง
    s.B(B_, 0, 2.75, .06, (3.7, 2.2, .06), "#4a2f1e")
    s.B(B_, 0, 2.75, .10, (3.46, 1.98, .03), "#d9c99c", "cloth")
    def land(c, r, col, seed):
        q = random.Random(seed)
        A = np.linspace(0, 6.283, 22)
        rr = [r * (1 + q.uniform(-.28, .28)) for _ in A[:-1]]
        rr.append(rr[0])
        P = [(c[0] + k * math.cos(a) * 1.25, c[1] + k * math.sin(a)) for a, k in zip(A, rr)]
        s.grid("t", [[(B_(u, .122)[0], y, B_(u, .122)[1]) for u, y in P], [(B_(c[0], .122)[0], c[1], B_(c[0], .122)[1])] * 22], col, "cloth", "body", 0, out=(0, 2, -90))
    for c, r, col, q in (((-.9, 3.05), .42, "#9aa070", 1), ((-.55, 2.45), .30, "#b08a5a", 2), ((.35, 3.0), .48, "#a8784e", 3), ((1.05, 2.4), .24, "#8a9a78", 4), ((.45, 2.25), .16, "#b0a060", 5), ((-1.35, 2.2), .15, "#a8784e", 6)):
        land(c, r, col, q)
    s.fine = True
    for i in range(7):
        s.B(B_, -1.5 + i * .5, 2.75, .125, (.008, 1.94, .004), "#7a6440", "wood")
    for i in range(5):
        s.B(B_, 0, 1.95 + i * .4, .125, (3.4, .008, .004), "#7a6440", "wood")
    s.fine = False
    # ลูกโลก
    x, z = -6.2, -3.6
    s.lathe("t", [(.30, 0), (.30, .05), (.07, .10), (.06, .62), (.10, .68)], (x, 0, z), DW2, "wood", "body", 12)
    s.lathe("t", [(.40 * math.sin(a), -.40 * math.cos(a)) for a in np.linspace(.01, 3.13, 15)], (x, 1.16, z), "#8fa39a", "cloth", "body", 20)
    p = s.parts[-1]
    nz = noise3(p["V"], 6.5, 9)
    p["C"] = np.where((nz > .12)[:, None], srgb("#b08a54"), p["C"])
    s.lathe("t", [(.44, -.015), (.48, 0), (.44, .015)], (x, 1.16, z), GO, "metal", "body", 24, ax=(1, .35, 0))
    s.lathe("t", [(.44, -.02), (.52, -.02), (.52, .02), (.44, .02)], (x, 1.10, z), DW, "wood", "body", 24)
    # ตู้หนังสือ ตู้จานลายคราม ผนังซ้าย
    def books(x, y, z, k):
        for i in range(6):
            h = .30 + .08 * ((k * 3 + i * 5) % 4) / 4
            s.bx((x, y + h / 2, z - .20 + i * .078), (.24, h, .065), ("#6a3a24", "#33445a", "#7a2a1e", "#4a5a3a", "#8a6a3a")[(k + i * 2) % 5], "leather")
    _shelf(s, Lf, -4.9, -1.6, (.12, .72, 1.32, 1.92, 2.5), .42, "#5a3322", (books, .50), True, 3.1)
    def plate(x, y, z, k):
        s.lathe("t", [(.001, .02), (.12, .02), (.20, .05), (.21, .05), (.13, 0), (.001, 0)], (x - .02, y + .22, z), PC, "stone", "body", 16, ax=(1, .28, 0))
        s.lathe("t", [(.10, .022), (.125, .03), (.14, .03)], (x - .015, y + .22, z), BL, "stone", "body", 16, ax=(1, .28, 0))
    _shelf(s, Lf, 1.6, 4.9, (.9, 1.45, 2.0, 2.55), .42, "#5a3322", (plate, .47), True, 3.1)
    s.B(Lf, 3.25, .45, .24, (3.3, .9, .5), "#5a3322")
    for i in range(4):
        s.B(Lf, 2.02 + i * .82, .46, .50, (.74, .72, .03), "#6f4430")
    # โต๊ะยาวตัวอย่างสินค้า
    _table(s, 4.6, .8, 1.3, 3.6, .80, "#5a3322")
    for i in range(6):
        s.lathe("t", [(.10, 0), (.16, .04), (.17, .09), (.155, .09), (.001, .05)], (4.35 + .5 * (i % 2), .80, -.6 + i * .55), PC, "stone", "body", 12)
        s.lathe("t", [(.001, .12), (.08, .09), (.14, .06)], (4.35 + .5 * (i % 2), .80, -.6 + i * .55), ("#7a3f22", "#2f2a26", "#c79a3a", "#8a2f22", "#6a5a34", "#b0a080")[i], "straw", "body", 10)
    for z in (-.4, .8, 2.0):
        _chair(s, 5.75, z, -HF)
        _chair(s, 3.45, z, HF)
    # หีบสมบัติ ราวปืน ถัง
    for x, z, ry in ((-6.5, 3.6, HF), (6.6, -4.4, -.2)):
        c, n = math.cos(ry), math.sin(ry)
        s.bx((x, .30, z), (1.15, .60, .68), "#6a4430", "wood", ry)
        s.lathe("t", [(.34, -.57), (.34, .57)], (x, .58, z), "#6a4430", "wood", "body", 16, ax=(c, 0, -n))
        for e in (-.42, 0, .42):
            s.lathe("t", [(.345, e - .04), (.36, e), (.345, e + .04)], (x, .58, z), IR, "metal", "body", 16, ax=(c, 0, -n))
            s.bx((x + e * c, .30, z - e * n), (.08, .62, .71), IR, "metal", ry)
        s.bx((x + n * .36, .55, z + c * .36), (.16, .20, .05), GO, "gold", ry)
    for z in (.4, 1.1):
        pass
    s.B(Lf, 0, 2.3, .10, (2.4, .10, .12), DW2)
    s.B(Lf, 0, 1.55, .10, (2.4, .10, .12), DW2)
    for i in range(5):
        x, z = Lf(-.9 + i * .45, .20)
        s.tube("t", [(x, 1.30, z), (x, 1.75, z)], [.05, .035], "#5a3322", "wood", "body", 7, .6)
        s.tube("t", [(x, 1.72, z), (x, 2.78, z)], .018, IR, "metal", "body", 7)
    s.bar(6.6, 3.9, .38, 1.0)
    s.bar(6.7, 3.0, .36, .95)
    s.crate2(5.7, 0, 4.4, .85, .1)
    # โคมระย้าทองเหลือง
    for cx in (-2.4, 2.4):
        s.tube("t", [(cx, H, .6), (cx, 3.55, .6)], .02, GO, "metal", "body", 6)
        s.lathe("t", [(.001, -.34), (.10, -.28), (.16, -.14), (.09, 0), (.05, .1), (.08, .22), (.03, .34)], (cx, 3.3, .6), GO, "metal", "body", 14)
        for i in range(8):
            a = i * .785
            c, n = math.cos(a), math.sin(a)
            s.tube("t", [(cx + .08 * c, 3.25, .6 + .08 * n), (cx + .34 * c, 3.08, .6 + .34 * n), (cx + .60 * c, 3.20, .6 + .60 * n), (cx + .62 * c, 3.34, .6 + .62 * n)], .018, GO, "metal", "body", 5, sub=3)
            s.lathe("t", [(.001, 0), (.07, .02), (.06, .03), (.022, .03), (.022, .20), (.001, .20)], (cx + .62 * c, 3.34, .6 + .62 * n), "#efe6cc", "cloth", "body", 7)
    # ผ้าม่านธงสามสีข้างแผนที่
    for x in (-2.7, 2.7):
        for i, c in enumerate(("#a5261f", "#e6e0d2", "#27407e")):
            s.grid("t", [[(x - .36 + .24 * (i + u), 3.7 - 2.0 * v, -D / 2 + .16 + .04 * math.sin((i + u) * 5)) for u in np.linspace(0, 1, 4)] for v in np.linspace(0, 1, 4)], c, "cloth", "body", .01, out=(x, 2, -20))
        s.tube("t", [(x - .45, 3.72, -D / 2 + .16), (x + .45, 3.72, -D / 2 + .16)], .03, GO, "metal", "body", 7)
    return s


# ================= ของในพิธีและขบวน =================
def q_tray():
    """พานทองเครื่องยศ"""
    s = Hb("rtray")
    s.old = 0
    s.lathe("t", [(.15, 0), (.16, .02), (.10, .05), (.055, .09), (.055, .12), (.12, .15), (.24, .18), (.265, .215), (.25, .215), (.22, .19), (.001, .185)], (0, 0, 0), GO, "metal", "body", 24)
    s.lathe("t", [(.09, 0), (.12, .03), (.125, .09), (.10, .13), (.05, .17), (.018, .22), (.001, .26)], (-.08, .19, .0), GO, "gold", "body", 18)
    s.lathe("t", [(.05, 0), (.065, .02), (.065, .07), (.04, .10), (.012, .14), (.001, .16)], (.10, .19, .06), GO, "gold", "body", 14)
    s.lathe("t", [(.05, 0), (.065, .02), (.065, .07), (.04, .10), (.012, .14), (.001, .16)], (.09, .19, -.08), GO, "gold", "body", 14)
    s.grid("t", [[(.27 * math.cos(a) * r, .188 + .03 * (r > 1) * -1, .27 * math.sin(a) * r) for a in np.linspace(0, 6.283, 25)] for r in (.2, .8, 1.02, 1.12)], "#8a2019", "brocade", "body", .006, out=(0, -4, 0))
    return s


def q_sapt():
    """สัปทน ร่มด้ามยาวระบายทอง"""
    s = Hb("rparasol")
    s.old = 0
    s.tube("t", [(0, -1.35, 0), (0, 0, 0), (0, 2.45, 0)], .024, "#7a2a1e", "wood", "body", 8)
    for y in (-1.3, 0, 1.2, 2.2):
        s.lathe("t", [(.026, -.05), (.036, 0), (.026, .05)], (0, y, 0), GO, "gold", "body", 10)
    A = np.linspace(0, 6.283, 33)
    dome = [(.02, 2.62), (.30, 2.58), (.62, 2.46), (.88, 2.28)]
    s.grid("t", [[(r * math.cos(a), y - .02 * (i > 0) * (math.cos(a * 16) > .7), r * math.sin(a)) for a in A] for i, (r, y) in enumerate(dome)], "#9c2418", "brocade", "body", .012, out=(0, 0, 0))
    for r, y, h, c in ((.885, 2.28, .10, GO), (.89, 2.18, .22, "#9c2418"), (.895, 1.97, .06, GO)):
        s.grid("t", [[(r * (1 + .02 * math.sin(a * 16)) * math.cos(a), yy, r * (1 + .02 * math.sin(a * 16)) * math.sin(a)) for a in A] for yy in (y, y - h)], c, "brocade" if c != GO else "gold", "body", .01, out=(0, 2, 0))
    for i in range(16):
        a = i * .3927
        s.tube("t", [(.02 * math.cos(a), 2.50, .02 * math.sin(a)), (.86 * math.cos(a), 2.24, .86 * math.sin(a))], .009, GO, "metal", "body", 4)
        s.lathe("t", [(.012, 0), (.022, -.03), (.001, -.08)], (.89 * math.cos(a), 1.91, .89 * math.sin(a)), GO, "metal", "body", 5)
    s.lathe("t", [(.05, 0), (.08, .04), (.04, .10), (.05, .15), (.02, .22), (.001, .38)], (0, 2.60, 0), GO, "gold", "body", 12)
    return s


def q_ban():
    """ธงขบวนผืนยาว"""
    s = Hb("rbanner")
    s.old = 0
    s.tube("t", [(0, -1.3, 0), (0, 2.9, 0)], .022, "#7a2a1e", "wood", "body", 7)
    s.lathe("t", [(.03, 0), (.07, .06), (.03, .14), (.05, .2), (.001, .42)], (0, 2.88, 0), GO, "gold", "body", 10)
    T = np.linspace(0, 1, 15)
    f = lambda t: .80 * (1 - .86 * t ** 1.6)
    s.grid("t", [[(.03 + f(v) * u, 2.75 - 1.9 * v, .035 * math.sin(v * 7 + u * 3) * v) for u in (0, .33, .66, 1)] for v in T], "#9c2418", "brocade", "body", .008, out=(0, 0, -9))
    for u in (0, 1):
        s.tube("t", [(.03 + f(v) * u, 2.75 - 1.9 * v, .035 * math.sin(v * 7 + u * 3) * v) for v in T], .016, GO, "gold", "body", 5)
    s.lathe("t", [(.15, -.006), (.17, .01), (.15, .012), (.001, .012)], (.36, 2.35, .012), GO, "gold", "body", 18, ax=(0, 0, 1))
    s.lathe("t", [(.15, -.006), (.17, .01), (.15, .012), (.001, .012)], (.36, 2.35, -.012), GO, "gold", "body", 18, ax=(0, 0, -1))
    return s


def q_drum():
    """กลองชนะคล้องคอ แกนกลองตาม x"""
    s = Hb("rdrum")
    s.old = 0
    s.lathe("t", [(.001, -.30), (.17, -.30), (.185, -.27), (.215, 0), (.185, .27), (.17, .30), (.001, .30)], (0, 0, 0), "#8a2019", "wood", "body", 20, ax=(1, 0, 0))
    for e in (-1, 1):
        s.lathe("t", [(.001, .305), (.165, .305)], (0, 0, 0), "#e4d6b4", "leather", "body", 20, ax=(e, 0, 0))
        s.lathe("t", [(.18, .25), (.196, .27), (.18, .30)], (0, 0, 0), GO, "gold", "body", 20, ax=(e, 0, 0))
    for i in range(12):
        a = i * .5236
        c, n = math.cos(a), math.sin(a)
        s.tube("t", [(-.27, .19 * c, .19 * n), (0, .222 * math.cos(a + .26), .222 * math.sin(a + .26)), (.27, .19 * c, .19 * n)], .008, GO, "metal", "body", 4)
    s.tube("t", [(-.26, .17, 0), (-.16, .42, -.18), (0, .52, -.30), (.16, .42, -.18), (.26, .17, 0)], .022, "#c79a3a", "cloth", "body", 6, .5, 2)
    return s


def q_throne():
    """แท่นประทับว่าง ใต้เศวตฉัตร สำหรับพิธี"""
    s = Hb("rthrone")
    s.old = 0
    for i, (w, d, y, h) in enumerate(((3.6, 2.8, 0, .22), (3.0, 2.3, .22, .22), (2.4, 1.8, .44, .26))):
        s.bx((0, y + h / 2, 0), (w, h, d), "#8a2019" if i % 2 else GO, "brocade" if i % 2 else "gold")
        s.bx((0, y + h - .06, 0), (w + .10, .06, d + .10), GO, "gold")
    s.bx((0, .80, -.05), (1.7, .22, 1.3), "#9c2418", "brocade")
    s.slab([(0, .85), (.5, .85), (1.0, .72), (1.45, .42), (1.75, .10), (1.95, .01)], .10, (0, .85, -.72), GO, "gold")
    s.slab([(.08, .74), (.5, .74), (.95, .62), (1.32, .36), (1.58, .08)], .14, (0, .87, -.70), "#8a2019", "brocade")
    for e in (-1, 1):
        s.bx((e * .92, 1.02, -.1), (.12, .30, 1.1), GO, "gold")
        s.lathe("t", [(.07, 0), (.10, .05), (.05, .12), (.001, .28)], (e * .92, 1.17, .42), GO, "gold", "body", 10)
    s.lathe("t", [(.10, -.55), (.16, -.50), (.16, .50), (.10, .55)], (0, 1.02, -.42), "#c79a3a", "brocade", "body", 14, ax=(1, 0, 0))
    s.tube("t", [(0, .7, -1.0), (0, 5.6, -1.0)], .035, GO, "gold", "body", 8)
    A = np.linspace(0, 6.283, 29)
    for i in range(7):                                          # ฉัตรขาวซ้อนชั้น
        r, y = .95 - .115 * i, 3.1 + i * .36
        s.grid("t", [[(q * math.cos(a), yy, -1.0 + q * math.sin(a)) for a in A] for q, yy in ((.03, y + .20), (r * .8, y + .10), (r, y))], "#efe9da", "cloth", "body", .012, out=(0, y - 3, -1))
        s.grid("t", [[(r * math.cos(a), yy, -1.0 + r * math.sin(a)) for a in A] for yy in (y, y - .16)], "#efe9da", "cloth", "body", .010, out=(0, y, -1))
        s.lathe("t", [(r - .005, -.02), (r + .015, 0), (r - .005, .02)], (0, y - .16, -1.0), GO, "gold", "body", 28)
    s.lathe("t", [(.05, 0), (.07, .05), (.03, .14), (.001, .42)], (0, 5.6, -1.0), GO, "gold", "body", 10)
    return s


def q_rug():
    """พรมแดงขลิบทอง 2.4 x 6"""
    s = Hb("rcarpet")
    s.old = 0
    s.bx((0, .012, 0), (2.4, .024, 6.0), "#8a1f18", "quilt")
    for e in (-1, 1):
        s.bx((e * 1.10, .014, 0), (.10, .026, 6.0), GO, "brocade")
    return s


ROOM += [r_shop, r_ware, r_voc, q_tray, q_sapt, q_ban, q_drum, q_throne, q_rug]
