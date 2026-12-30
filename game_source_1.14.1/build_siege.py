# build_siege.py : ศึกป้องกันกำแพงกรุง: กำแพงมีเชิงเทินกว้าง ประตูเมือง บันไดหอรบ ปืนใหญ่ กระทะน้ำมัน และเครื่องตีเมือง
# ด้านนอกเมืองคือ -z ทุกชิ้น เครื่องตีเมืองของข้าศึกหันหน้าไป +z
import math, random
import numpy as np

SB, SB2 = "#a3624a", "#8b4f3a"
SP = "#d9cfba"
RED1, RED2 = "#7c2a1c", "#5e1d14"
IRN, BRZ = "#34302c", "#8a6a38"
HIDE = ("#6e5238", "#5a422e", "#7d6248", "#4c3828")
TW1, TW2, TW3 = "#6b533c", "#54402d", "#7d6549"
SH = 5.2                                                        # ระดับพื้นเชิงเทิน


def _sema(s, x, y, z, k=1.0, d=.44, col=WT, dy=0):
    s.slab([(a * k, w * k) for a, w in ((0, .40), (.30, .40), (.40, .30), (.48, .30), (.62, .43), (.80, .47), (.98, .41), (1.14, .27), (1.30, .10), (1.42, .02))], d, (x, y + dy, z), col, "stone")


def _floor(s, x0, x1, z0, z1, y, seed):
    Q = random.Random(seed)
    nx, nz = int(round((x1 - x0) / .62)), int(round((z1 - z0) / .62))
    G = [[(x, y + .012 * math.sin(x * 3 + z * 5 + seed), z) for x in np.linspace(x0, x1, nx + 1)] for z in np.linspace(z0, z1, nz + 1)]
    s.grid("t", G, "#a88a74", "brick", "body", 0, out=(0, -9, 0))
    for _ in range(int((x1 - x0) * .7)):                        # แผ่นอิฐที่นูนหรือเปลี่ยนใหม่
        s.bx((Q.uniform(x0 + .5, x1 - .5), y + .008, Q.uniform(z0 + .4, z1 - .4)), (.6, .05, .3), srgb("#a88a74") * Q.uniform(.7, 1.12), "brick", ry=Q.choice((0, HF)))


def _wallseg(name, seed, dmg=0, gun=False, gap=0):
    s = Hb(name)
    s.old, s.grime = .20, .30
    Q = random.Random(seed)
    O, I = s.face(0, -2.6, math.pi), s.face(0, 2.6, 0)
    s.pwall(O, -3, 3, -.5, SH + .1, (), .3, .55 - dmg * .5, seed, None, .46, 1.5, col=SP, brick=SB)
    s.pwall(I, -3, 3, -.5, SH - .1, (), .3, .62, seed + 1, None, .5, 1.2, col=SP, brick=SB)
    s.B(O, 0, .22, .16, (6, 1.5, .36), "#8d5a44", "brick")      # ฐานศิลาแลง
    s.B(O, 0, 1.0, .08, (6, .14, .22), "#9a8a72", "stone")
    s.B(I, 0, .12, .10, (6, 1.0, .24), "#8d5a44", "brick")
    s.B(O, 0, SH - .15, .09, (6, .16, .24), LM2, "stone")
    s.B(O, 0, SH + .06, .17, (6, .18, .40), LM, "stone")
    s.B(I, 0, SH - .14, .08, (6, .20, .24), LM2, "stone")
    _floor(s, -3, 3, -2.2, 2.25, SH, seed)
    for f, k in ((O, 1), (I, -1)):                             # เสาอิงปิดรอยต่อช่วงกำแพง
        s.B(f, 3 * k, (SH - .2) / 2, .07, (.62, SH - .1, .18), srgb(SP) * .97, "stone")
        s.B(f, 3 * k, SH - .42, .10, (.76, .16, .22), LM2, "stone")
        s.B(f, 3 * k, .30, .16, (.80, 1.5, .40), "#8d5a44", "brick")
    s.pwall(O, -3, 3, SH + .1, SH + .98, (), .5, .7, seed + 2, None, .4, .01, n0=-.02, col=SP, brick=SB)
    s.bx((0, SH + .5, -2.31), (6, 1.0, .46), srgb(SP) * .9, "stone")
    s.bx((0, SH + 1.0, -2.34), (6, .12, .66), LM2, "stone")
    for i in range(5):
        x = -2.4 + i * 1.2
        if gun and i == 2:                                     # ช่องปืนใหญ่ เว้นใบเสมากลาง
            continue
        if dmg and i == 2 + seed % 2:                          # ใบเสมาหักจากกระสุนปืนใหญ่
            s.slab([(0, .40), (.22, .38), (.34, .16), (.40, .02)], .40, (x, SH + 1.04, -2.34), SB2, "brick")
            continue
        _sema(s, x, SH + 1.04, -2.34, .92 + Q.uniform(-.02, .02))
        s.B(O, x + .6 if i < 4 else x - .6, SH + .62, .06, (.13, .34, .03), "#1a1411", "stone")
    if gap:                                                    # ช่องออกสู่ชานบันได กว้าง 2.6 มีเสาหัวเม็ดสองข้าง
        a, b = sorted((gap * .1, gap * 2.7))
        s.bx(((a + b) / 2, SH - .06, 2.55), (b - a + .1, .16, .74), "#a88a74", "brick")
        runs = [(-3, a), (b, 3)]
        for x in (a - .06, b + .06):
            s.bx((x, SH + .36, 2.38), (.50, .80, .54), SP, "stone")
            s.redent([(.34, 0), (.34, .10), (.22, .18), (.26, .30), (.05, .56)], LM2, "stone", 1, .1, at=(x, SH + .76, 2.38))
    else:
        runs = [(-3, 3)]
    for a, b in runs:
        s.bx(((a + b) / 2, SH + .20, 2.38), (b - a, .44, .42), srgb(SP) * .95, "stone")
        s.bx(((a + b) / 2, SH + .45, 2.38), (b - a, .12, .56), LM2, "stone")
    s.fine = True
    for _ in range(9 + dmg * 6):                               # คราบเขม่ากับรอยกระสุน
        u, y = Q.uniform(-2.8, 2.8), Q.uniform(1.4, 4.8)
        x, z = O(u, .05)
        s.lathe("t", [(.10 + .1 * Q.random(), .012), (.05, .02), (.001, -.02)], (x, y, z), "#4d3a2f", "stone", "body", 7, ax=O.n)
    s.fine = False
    return s


def s_wall():
    return _wallseg("swall", 211)


def s_wall1():
    return _wallseg("swall1", 223, 1)


def s_wall2():
    return _wallseg("swall2", 236)


def s_wallg():
    return _wallseg("swallg", 247, 0, True)


def s_walls():
    return _wallseg("swalls", 219, gap=-1)


def s_walls1():
    return _wallseg("swalls1", 233, gap=1)


def s_gate():
    """ประตูเมือง กว้าง 12 หนากว่ากำแพง ช่อง 4.2 ศาลายอดบนเชิงเทิน เดินลอดได้"""
    s = Hb("sgate")
    s.old, s.grime = .16, .28
    W, ZO, ZI = 12.0, -4.0, 3.8
    for F, D, q in ((s.face(0, ZO, math.pi), 1.9, 0), (s.face(0, ZI, 0), 5.8, 1)):
        s.pwall(F, -W / 2, W / 2, -.5, SH + .1, [(0, 4.2, -.49, 4.75, 1)], D, .7, 251 + q, None, .46, 1.3, col=SP, brick=SB)
        for e in (-1, 1):                                      # เสาอิงใหญ่สองข้างประตู
            for u, w, d in ((e * 5.35, 1.3, .30), (e * 2.95, .8, .22)):
                s.B(F, u, 2.6, d / 2, (w, 5.6, d + .1), SP, "stone")
                s.B(F, u, .3, d / 2 + .05, (w + .3, 1.5, d + .22), "#8d5a44", "brick")
                s.B(F, u, 1.1, d / 2 + .04, (w + .18, .16, d + .18), LM2, "stone")
                s.B(F, u, 4.7, d / 2 + .04, (w + .18, .18, d + .18), LM2, "stone")
            s.B(F, e * 4.15, 2.9, .06, (1.0, 1.7, .10), "#8c3a26", "stone")
            s.B(F, e * 4.15, 2.9, .10, (.72, 1.42, .08), LM, "stone")
        s.B(F, 0, SH - .18, .12, (W + .1, .18, .30), LM2, "stone")
        s.B(F, 0, SH + .06, .22, (W + .3, .22, .52), LM, "stone")
        a = lambda y: 2.1 if y < 3 else 2.1 * math.sqrt(max(0, 1 - ((y - 3) / 1.72) ** 2))
        P = [(e * (a(y) + .12), y) for e, ys in ((1, np.linspace(.8, 4.72, 16)), (-1, np.linspace(4.72, .8, 16))) for y in ys]
        s.tube("t", [(F(u, .06)[0], y + .06, F(u, .06)[1]) for u, y in P], .13, LM2, "stone", "body", 7)
        s.tube("t", [(F(u * 1.09, .10)[0], y + .22, F(u * 1.09, .10)[1]) for u, y in P], .07, GO, "metal", "body", 6)
    for e in (-1, 1):
        G = s.face(e * W / 2, (ZO + ZI) / 2, e * HF)
        s.pwall(G, -(ZI - ZO) / 2, (ZI - ZO) / 2, -.5, SH + .1, (), .3, .6, 259 + e, None, .5, 1.3, col=SP, brick=SB)
        s.bx((e * 5.75, SH + .52, ZO + .8), (.5, 1.0, 1.5), SP, "stone")
        _sema(s, e * 5.75, SH + 1.04, ZO + 1.25, .85, .5)
    _floor(s, -W / 2, W / 2, ZO + .3, ZI - .2, SH, 9)
    s.bx((0, SH + .5, ZO + .26), (W, 1.0, .50), SP, "stone")
    s.bx((0, SH + 1.02, ZO + .22), (W + .2, .13, .72), LM2, "stone")
    for i in range(9):
        _sema(s, -5.2 + i * 1.3, SH + 1.06, ZO + .22, 1.0, .46)
    s.bx((0, SH + .22, ZI - .24), (W, .46, .42), SP, "stone")
    s.bx((0, SH + .47, ZI - .24), (W + .1, .12, .56), LM2, "stone")
    X, Z0, Z1, H = 3.7, -3.1, 2.95, 3.5                         # ศาลายอด
    for x in (-X, 0, X):
        for z in (Z0, Z1):
            if x == 0 and z < 0:
                continue
            s.bx((x, SH + .2, z), (.62, .42, .62), LM2, "stone")
            s.tube("t", [(x, SH + .35, z), (x, SH + H, z)], [.19, .16], RED1, "wood", "body", 12)
            for y, r in ((.48, .24), (.8, .205), (H - .42, .20), (H - .1, .25)):
                s.lathe("t", [(r - .03, -.06), (r, 0), (r - .03, .06)], (x, SH + y, z), GO, "metal", "body", 14)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                s.beam((x, SH + H - .75, z), (x + dx * .62, SH + H - .05, z + dz * .62), .09, .12, RED2)
    for z in (Z0, Z1):
        s.beam((-X - .3, SH + H, z), (X + .3, SH + H, z), .22, .28, RED1)
        s.B(s.face(0, z, 0), 0, SH + H - .22, 0, (2 * X, .16, .06), GO, "metal")
    for x in (-X, 0, X):
        s.beam((x, SH + H, Z0 - .3), (x, SH + H, Z1 + .3), .2, .26, RED1)
    zc = (Z0 + Z1) / 2
    k0 = len(s.parts)
    s.skirt(-X + .5, X - .5, -2.3, 2.3, 1.9, 1.9, SH + H + 1.55, SH + H - .02, col="#b5532f", up=.24)
    s.bx((0, SH + H + 1.75, 0), (2 * X - 1.0, .62, 4.5), RED1)
    for sz in (1, -1):
        for i in range(9):
            s.bx((-2.7 + i * .675, SH + H + 1.75, sz * 2.27), (.34, .40, .05), GO, "metal")
    s.skirt(-X + 1.6, X - 1.6, -1.35, 1.35, 1.5, 1.35, SH + H + 3.2, SH + H + 2.0, col="#2f6a45", up=.22)
    y, r = SH + H + 3.1, 1.75
    for i in range(4):
        s.tier(r, y, .82, r * .74, "#b8431f" if i % 2 == 0 else "#2f6a45", "tile", 2, .15, 1, .7)
        y += .82
        r *= .74
    s.needle(r * .85, y, 3.0)
    for p in s.parts[k0:]:
        p["V"] = np.asarray(p["V"], float) + [0, 0, zc]
    s.fine = True                                              # ฝ้าเพดานไม้ ลายดาวทอง
    for i in range(14):
        s.bx((-X + (i + .5) * 2 * X / 14, SH + H + .06, zc), (2 * X / 14 - .012, .06, Z1 - Z0 + 1.0), srgb("#b5764a") * (.85 + .05 * (i % 4)))
    for i in range(5):
        for j in range(4):
            c = (-X + (i + .5) * 2 * X / 5 + .02, SH + H + .01, Z0 + (j + .5) * (Z1 - Z0) / 4)
            for k in range(8):
                a = k * math.tau / 8
                s.slab([(0, .05), (.10, .06), (.24, .004)], .02, c, GO, "gold", ry=a, rx=HF)
            s.lathe("t", [(.09, 0), (.06, -.04), (.001, -.06)], c, GO, "gold", "body", 8)
    s.fine = False
    return s


def _leaf(s, x, w, h, z, seed, a=0.0, hinge=1, cut=False):
    """บานประตูไม้หนาตีเหล็ก"""
    Q = random.Random(seed)
    k0 = len(s.parts)
    n = 6
    for i in range(n):
        u = w * (i + .5) / n
        hh = h - (Q.uniform(.2, 2.6) if cut and i > 1 else 0)
        s.bx((u, hh / 2, 0), (w / n - .012, hh, .18), srgb(TW2) * Q.uniform(.75, 1.15))
        if cut and hh < h - .3:
            s.slab([(0, w / n * .45), (.18, w / n * .3), (.36, .02)], .14, (u, hh, 0), TW3, "wood")
    for y in (.5, 1.6, 2.7, 3.8):
        if cut and y > 2.4:
            continue
        for z1 in (-.115, .115):
            s.bx((w / 2, y, z1), (w - .05, .22, .05), IRN, "metal")
            for i in range(n):
                s.lathe("t", [(.055, 0), (.045, .035), (.001, .06)], (w * (i + .5) / n, y, z1 * 1.2), "#6a5a40", "metal", "body", 7, ax=(0, 0, np.sign(z1)))
    c, d = math.cos(a), math.sin(a)
    for p in s.parts[k0:]:
        V = np.asarray(p["V"], float)
        X = V[:, 0] * hinge
        p["V"] = np.c_[x + X * c - V[:, 2] * d * hinge, V[:, 1], z + V[:, 2] * c + X * d * hinge]
        if hinge < 0:
            p["F"] = [tuple(reversed(f)) for f in p["F"]]


def s_door():
    s = Hb("sdoor")
    s.old = .12
    _leaf(s, -2.12, 2.1, 4.6, -1.9, 1)
    _leaf(s, 2.12, 2.1, 4.6, -1.9, 2, 0, -1)
    for y in (1.15, 2.2, 3.25):                                # ดาลไม้ด้านใน
        s.beam((-2.05, y, -1.62), (2.05, y, -1.62), .24, .24, TW3)
    for e in (-1, 1):
        s.log((e * .7, 2.4, -1.5), (e * 1.0, .05, .9), .11, 1)
        s.bx((e * 1.0, .12, 1.0), (.8, .26, .22), TW1)
    return s


def s_door1():
    """ประตูถูกพังแล้ว"""
    s = Hb("sdoor1")
    s.old = .12
    Q = random.Random(5)
    _leaf(s, -2.12, 2.1, 4.6, -1.9, 3, 1.15, 1, True)
    _leaf(s, 2.12, 2.1, 4.6, -1.9, 4, 1.35, -1, True)
    for i in range(17):
        a = Q.uniform(-1.8, 1.8)
        s.bx((a, .06 + .03 * (i % 4), Q.uniform(-3.6, 2.2)), (.26, .07, Q.uniform(.7, 1.9)), srgb(TW2) * Q.uniform(.6, 1.2), ry=Q.uniform(0, 3.1), rx=Q.uniform(-.1, .1))
    return s


def _stair(name, d):
    """บันไดอิฐขึ้นเชิงเทิน ชิดกำแพงด้านใน ชานบนยาว 2.6 แล้วลาดลง 10 เมตรไปทาง d"""
    s = Hb(name)
    s.old, s.grime = .16, .28
    L, W, n, A_ = 10.0, 3.0, 26, 2.6
    top = lambda u: SH - .05 if u < A_ else SH * (1 - (u - A_) / L)
    F = s.face(-A_ if d > 0 else A_, W, 0)
    G = lambda u: u if d > 0 else -u
    f2 = lambda u, m: F(G(u), m)
    U = np.linspace(0, 12.6, 34)
    cells = [[(f2(u, 0)[0], -.4 + (top(u) + .4) * v, f2(u, 0)[1]) for u in U] for v in np.linspace(0, 1, 9)]
    s.grid("t", cells, SP, "stone", "body", 0, out=(0, 2, -9))
    for i in range(n):
        y, u = SH * (1 - (i + 1) / n), A_ + (i + .5) * L / n
        x = -A_ * d + d * u
        s.bx((x, (y + SH / n - .1) / 2 + .0, W / 2), (L / n + .02, y + SH / n + .1, W - .3), srgb("#a88a74") * (.88 + .16 * ((i * 7) % 5) / 5), "brick")
    s.bx((-A_ * d + d * A_ / 2, SH - .25, W / 2), (A_, .5, W - .3), "#a88a74", "brick")
    s.bx((-A_ * d, SH / 2, W / 2), (.3, SH, W), SP, "stone")
    for a, b in (((0, SH), (A_, SH)), ((A_, SH), (12.6, 0))):  # ราวปูนหนา
        A, B = (-A_ * d + d * a[0], a[1] + .25, W - .16), (-A_ * d + d * b[0], b[1] + .25, W - .16)
        s.beam(A, B, .34, .62, SP, "stone")
        s.beam((A[0], A[1] + .36, A[2]), (B[0], B[1] + .36, B[2]), .46, .12, LM2, "stone")
    s.bx((-A_ * d + .16 * d, SH + .28, W / 2), (.34, .6, W), SP, "stone")
    s.bx((-A_ * d + .16 * d, SH + .62, W / 2), (.46, .12, W + .1), LM2, "stone")
    s.redent([(.34, 0), (.34, .9), (.42, .96), (.42, 1.08), (.2, 1.3), (.02, 1.62)], LM2, "stone", 1, .1, at=(d * 10.1, -.05, W - .16))
    return s


def s_stair():
    return _stair("sstair", 1)


def s_stair1():
    return _stair("sstair1", -1)


def s_gun():
    """ลำกล้องปืนใหญ่สำริด จุดหมุนอยู่ที่เพลา ปากหันไป -z"""
    s = Hb("sgun")
    s.old = .05
    P = [(.001, 1.36), (.07, 1.34), (.085, 1.26), (.055, 1.20), (.06, 1.14), (.20, 1.12), (.265, 1.06), (.275, .98), (.245, .94), (.24, .55), (.262, .52), (.262, .44), (.235, .41), (.222, -.1), (.25, -.13), (.25, -.21), (.215, -.24), (.18, -1.28), (.205, -1.31), (.205, -1.37), (.178, -1.40), (.172, -1.58), (.225, -1.70), (.24, -1.76), (.225, -1.80), (.115, -1.80), (.11, -1.45), (.001, -1.45)]
    s.lathe("t", [(r, -z) for r, z in P], (0, 0, 0), BRZ, "metal", "body", 28, ax=(0, 0, -1))
    s.tube("t", [(-.46, 0, 0), (.46, 0, 0)], .085, BRZ, "metal", "body", 14)
    for e in (-1, 1):                                          # หูยกรูปมังกร
        s.tube("t", [(e * .10, .20, .12), (e * .12, .34, .05), (e * .12, .36, -.10), (e * .10, .22, -.22)], [.035, .032, .032, .035], "#a5803f", "metal", "body", 8, sub=3)
    s.bx((0, .255, .82), (.12, .05, .22), "#a5803f", "metal")
    s.fine = True
    for z0 in (-.95, .30):
        for k in range(12):
            a = k * math.tau / 12
            r = .20 if z0 < 0 else .245
            s.lathe("t", [(.03, 0), (.02, .02), (.001, .03)], (r * math.sin(a), r * math.cos(a), z0), "#b8924c", "metal", "body", 6, ax=(math.sin(a), math.cos(a), 0))
    s.fine = False
    return s


def s_gunb():
    """แท่นปืนบนเชิงเทิน เพลาอยู่ที่สูง .95"""
    s = Hb("sgunb")
    s.old = .08
    for e in (-1, 1):
        Q = [(-.95, .30), (-.95, .72), (-.42, .98), (.18, 1.02), (.30, .82), (.62, .80), (.70, .62), (1.02, .60), (1.12, .42), (1.4, .40), (1.45, .22), (-.9, .22)]
        k0 = len(s.parts)
        for (z0, y0), (z1, y1) in zip(Q[:-2], Q[1:-1]):
            if z1 - z0 < .02:
                continue
            s.bx((e * .36, (.22 + (y0 + y1) / 2) / 2, (z0 + z1) / 2), (.13, (y0 + y1) / 2 - .22, z1 - z0 + .004), TW2)
        s.bx((e * .36, .97, 0), (.17, .10, .34), IRN, "metal")
        s.bx((e * .435, .5, -.2), (.03, .10, 1.4), IRN, "metal")
        s.bx((e * .435, .62, -.7), (.03, .6, .08), IRN, "metal")
        for z in (-.62, .95):                                  # ล้อไม้ตัน
            s.lathe("t", [(.001, -.08), (.30, -.08), (.32, -.04), (.32, .04), (.30, .08), (.001, .08)], (e * .56, .31, z), TW1, "wood", "body", 20, ax=(1, 0, 0))
            s.lathe("t", [(.325, -.03), (.325, .03)], (e * .56, .31, z), IRN, "metal", "body", 20, ax=(1, 0, 0))
            s.lathe("t", [(.08, 0), (.06, .06), (.001, .07)], (e * .64, .31, z), IRN, "metal", "body", 10, ax=(e, 0, 0))
    for z in (-.62, .95):
        s.beam((-.55, .31, z), (.55, .31, z), .13, .13, TW2)
    s.bx((0, .42, .5), (.62, .10, 1.5), TW3)
    s.bx((0, .62, .95), (.3, .3, .22), TW1)                     # ลิ่มยกท้ายปืน
    return s


def s_shot():
    """กองลูกปืน ถังดินปืน ไม้กระทุ้ง ถังน้ำ"""
    s = Mk("sshot")
    n = 4
    for L in range(n):
        m = n - L
        for i in range(m):
            for j in range(m):
                s.ball((-.55 + (i - (m - 1) / 2) * .235, .14 + L * .17, (j - (m - 1) / 2) * .235), .118, "#2e2b29", 1, 10, "metal")
    for e in (-.62, .62):
        s.bx((-.55, .05, e * .84), (1.12, .10, .08), TW2)
        s.bx((-.55 + e * .84, .05, 0), (.08, .10, 1.12), TW2)
    s.bar(.45, -.2, .28, .72, 0, None, "#6e4d31")
    s.bar(.62, .48, .26, .66, 0, None, "#7b5636")
    s.lathe("t", [(.22, .001), (.001, .06)], (.45, .70, -.2), "#191715", "stone", "body", 14)
    s.bucket(.05, 0, .72, .17, .30, "#33505a")
    s.tube("t", [(-1.15, .05, -.85), (1.15, .10, -.85)], .028, TW3, "wood", "body", 7)
    s.lathe("t", [(.085, 0), (.085, .26), (.001, .27)], (1.1, .10, -.85), "#8f8067", "cloth", "body", 12, ax=(1, 0, 0))
    s.tube("t", [(-1.05, .05, -.98), (1.2, .07, -1.0)], .025, TW2, "wood", "body", 7)
    return s


def s_oil():
    """เตาน้ำมันเดือด รางเทพาดช่องใบเสมา กระทะอยู่ที่สูง 1.62"""
    s = Hb("soil")
    s.old = .14
    F = [s.face(0, .62, 0), s.face(.72, 0, HF), s.face(-.72, 0, -HF)]
    s.lathe("t", [(.80, -.05), (.78, .55), (.70, .62), (.52, .62), (.50, .18), (.001, .16)], (0, 0, .1), SB, "brick", "body", 18)
    R = random.Random(3)
    for i in range(15):
        a = i * 2.4
        q = .38 * math.sqrt((i + .5) / 15)
        s.log((q * math.cos(a), .20, .1 + q * math.sin(a)), (.12 * math.cos(a), .72, .1 + .12 * math.sin(a)), .05, i, seg=6)
    for i in range(16):
        a = i * 2.4
        q = .44 * math.sqrt((i + .5) / 16)
        s.lathe("t", [(.001, 0), (.06, .03), (.05, .08), (.001, .10)], (q * math.cos(a), .18, .1 + q * math.sin(a)), "#ff6a22" if i % 3 else "#3a2a22", "stone", "body", 5)
    for e in (-1, 1):
        s.beam((e * .92, 0, .42), (e * .92, 1.70, .1), .13, .13, TW2)
        s.beam((e * .92, 0, -.30), (e * .92, 1.70, .1), .13, .13, TW2)
        s.bx((e * .92, 1.62, .1), (.18, .26, .22), IRN, "metal")
        s.beam((e * .92, .5, .33), (e * .92, .5, -.18), .08, .08, TW1)
    G = [[(x * (.42 - .12 * t), 1.52 - .32 * t + .16 * (abs(x) ** 3), -.52 - 1.55 * t) for x in np.linspace(-1, 1, 9)] for t in np.linspace(0, 1, 6)]
    s.grid("t", G, IRN, "metal", "body", .04, out=(0, 9, 0))    # ราง
    for e in (-1, 1):
        s.beam((e * .3, 0, -.7), (e * .3, 1.44, -.7), .07, .07, TW2)
    for x, z in ((1.35, .55), (-1.35, .5), (-1.55, -.1)):       # ฟืนกับไหน้ำมัน
        s.jar(x, z, .27, 0, "#5e3a28")
    for i in range(9):
        s.tube("t", [(.95 + .10 * (i % 3), .09 + .15 * (i // 3), .95), (1.85, .09 + .15 * (i // 3), 1.0 + .13 * (i % 3))], .07, TW1, "bark", "body", 6)
    return s


def s_oilp():
    """กระทะเหล็ก จุดหมุนที่เพลา เทไปทาง -z"""
    s = Hb("soilp")
    s.old = .06
    s.lathe("t", [(.001, -.52), (.30, -.48), (.52, -.30), (.62, -.05), (.64, .14), (.72, .16), (.72, .21), (.62, .21), (.58, .12), (.56, 0)], (0, 0, 0), "#2c2a28", "metal", "body", 28)
    s.lathe("t", [(.60, .06), (.3, .062), (.001, .06)], (0, 0, 0), "#2a1a0a", "eye", "body", 28)
    for e in (-1, 1):
        s.tube("t", [(e * .58, 0, 0), (e * .95, 0, 0)], .05, IRN, "metal", "body", 10)
    s.tube("t", [(.12, .20, .68), (.10, .28, 1.05), (0, .30, 1.35), (-.10, .28, 1.05), (-.12, .20, .68)], .032, IRN, "metal", "body", 8, sub=3)
    return s


def s_ladder():
    """บันไดพาดกำแพง ยาว 7.6 ตั้งฉากจากโคน ตะขอเกี่ยวด้าน +z"""
    s = Hb("sladder")
    s.old = .10
    for e in (-1, 1):
        s.log((e * .46, 0, 0), (e * .38, 7.6, 0), .062, 1 + e, seg=8)
        s.tube("t", [(e * .39, 7.35, .02), (e * .385, 7.72, .05), (e * .385, 7.86, .26), (e * .385, 7.68, .44), (e * .385, 7.45, .46)], [.035, .035, .032, .028, .008], IRN, "metal", "body", 7, sub=3)
    n = 19
    for i in range(n):
        y = .32 + i * .385
        w = .46 - .08 * y / 7.6
        s.log((-w - .09, y, .05), (w + .09, y, .05), .036, i, seg=7)
        if i % 3 == 0:
            s.fine = True
            for e in (-1, 1):
                s.wrap(e * w, y - .05, .02, .062, 3, .017)
            s.fine = False
    return s


def _hides(s, F, u0, u1, y0, y1, seed, n0=.10):
    """หนังสัตว์ชุบน้ำแขวนซ้อนกันกันไฟ"""
    Q = random.Random(seed)
    rows = max(1, int(round((y1 - y0) / 1.15)))
    for r in range(rows):
        yt = y0 + (y1 - y0) * (rows - r) / rows + .12
        u = u0
        while u < u1 - .15:
            w = min(Q.uniform(.9, 1.35), u1 - u + .06)
            h = (y1 - y0) / rows + Q.uniform(.12, .38)
            c = srgb(Q.choice(HIDE)) * Q.uniform(.8, 1.2)
            ph = Q.uniform(0, 6)
            G = []
            for v in np.linspace(0, 1, 6):
                row = []
                for t in np.linspace(0, 1, 7):
                    uu = u + w * (.5 + (t - .5) * (1 + .10 * math.sin(v * 5 + ph)))
                    y = yt - h * v - (.12 * abs(math.sin(t * 7 + ph)) if v == 1 else 0)
                    x, z = F(uu, n0 + (rows - r) * -.012 + .05 * v + .025 * math.sin(t * 9 + ph + v * 3) + .02 * (len(G) % 2))
                    row.append((x, y, z))
                G.append(row)
            s.grid("t", G, c, "leather", "body", .02, out=(0, 0, 0))
            u += w * .90


def s_tower():
    """หอรบเคลื่อนที่ สูง 11 เมตร พื้นรบอยู่ที่ 7.25 ด้านหน้า +z เปิดรับสะพานชัก"""
    s = Hb("stower")
    s.old = .12
    W, D, FY = 2.05, 2.1, 7.25
    Z = lambda y: .985 - .022 * y
    for x in (-1, 1):
        for z in (-1, 1):
            s.beam((x * W, .5, z * D), (x * W * .86, 10.0, z * D * .86), .24, .24, TW2)
    at = lambda y: .86 + .14 * (1 - (y - .5) / 9.5)
    for y in (.75, 2.9, 5.05, FY - .12, 8.35, 9.95):
        k = at(y)
        for x in (-1, 1):
            s.beam((x * W * k, y, -D * k - .2), (x * W * k, y, D * k + .2), .18, .2, TW1)
        for z in (-1, 1):
            if z > 0 and y == 8.35:
                continue
            s.beam((-W * k - .2, y, z * D * k), (W * k + .2, y, z * D * k), .18, .2, TW1)
    for y0, y1 in ((.75, 2.9), (2.9, 5.05), (5.05, FY - .1)):
        for x in (-1, 1):
            a, b = at(y0), at(y1)
            s.beam((x * W * a, y0, -D * a), (x * W * b, y1, D * b), .10, .12, TW3)
            s.beam((x * W * a, y0, D * a), (x * W * b, y1, -D * b), .10, .12, TW3)
    for y in (2.9, 5.05, FY):                                   # พื้นแต่ละชั้น เว้นช่องบันไดด้านหลัง
        k = at(y)
        n = 14
        for i in range(n):
            x = -W * k + 2 * W * k * (i + .5) / n
            zb = -D * k + (1.1 if abs(x) < .55 else 0)
            s.bx((x, y, (zb + D * k) / 2), (2 * W * k / n - .012, .09, D * k - zb), srgb(TW3) * (.8 + .3 * ((i * 5) % 7) / 7))
    for y0, y1 in ((.1, 2.9), (2.9, 5.05), (5.05, FY)):          # บันไดภายใน
        for e in (-1, 1):
            s.beam((e * .34, y0, -D * 1.02), (e * .34, y1 + .3, -D * .72), .07, .09, TW1)
        for i in range(int((y1 - y0) / .36)):
            t = (i + .6) * .36 / (y1 - y0 + .3)
            s.tube("t", [(-.36, y0 + (y1 + .3 - y0) * t, -D * (1.02 - .30 * t)), (.36, y0 + (y1 + .3 - y0) * t, -D * (1.02 - .30 * t))], .028, TW3, "wood", "body", 6)
    Fr = s.face(0, D + .02, 0)
    _hides(s, Fr, -W - .1, W + .1, .7, FY - .15, 1, .12)
    for e in (-1, 1):
        S_ = s.face(e * (W + .02), 0, e * HF)
        _hides(s, S_, -D - .1, D + .1, .9, FY + .9, 3 + e, .10)
    for e in (-1, 1):                                          # แผงกันธนูชั้นบน
        k = at(8.4)
        for i in range(9):
            z = -D * k + 2 * D * k * (i + .5) / 9
            s.bx((e * W * k * 1.03, 8.05 + .05 * (i % 2), z), (.07, 1.6, 2 * D * k / 9 - .015), srgb(TW1) * (.8 + .06 * (i % 5)))
        s.bx((e * W * k * .80, 8.0, D * k), (.55, 1.55, .10), TW1)
    k = at(10)
    k0 = len(s.parts)
    s.skirt(-.5, .5, -.6, .6, 1.75, 1.7, 11.4, 9.95, col="#5a422e", up=.05)
    for p in s.parts[k0:]:                                     # สันหลังคาเป็นไม้ ไม่ใช่ปูน
        c = np.array(p["C"], float)
        p["C"] = np.where(c.mean(-1, keepdims=True) > .32, srgb(TW1), c)
    _hides(s, s.face(0, .9, 0), -1.6, 1.6, 9.8, 10.9, 8, .7)
    s.tube("t", [(0, 11.2, 0), (0, 14.0, 0)], .05, TW2, "wood", "body", 7)
    G = [[(.05 + 1.7 * u, 13.8 - 1.0 * v * (1 - .75 * u) - .10 * math.sin(u * 5), .16 * math.sin(u * 6 + v)) for u in np.linspace(0, 1, 12)] for v in np.linspace(0, 1, 5)]
    s.grid("t", G, "#2f5a42", "cloth", "body", .012, out=(0, 0, 0))
    for z in (-1.35, 1.35):
        s.beam((-W - .55, .78, z), (W + .55, .78, z), .2, .2, TW2)
    for x in (-1, 1):                                          # เชือกรอกสะพาน
        s.tube("t", [(x * 1.0, 9.9, D * .88), (x * 1.0, 9.95, D * .5), (x * 1.0, 8.0, -D * .6)], .022, RP, "straw", "body", 5)
    return s


def s_bridge():
    """สะพานชักหน้าหอรบ บานพับที่จุดกำเนิด ยืดขึ้น +y ยาว 3"""
    s = Hb("sbridge")
    s.old = .12
    for i in range(9):
        s.bx((-1.2 + 2.4 * (i + .5) / 9, 1.5, 0), (2.4 / 9 - .012, 3.0 - .12 * (i % 3), .10), srgb(TW3) * (.75 + .06 * (i % 5)))
    for y in (.3, 1.2, 2.1, 2.8):
        s.bx((0, y, .08), (2.45, .16, .08), TW1)
    for e in (-1, 1):
        s.bx((e * 1.18, 1.5, -.09), (.12, 3.0, .10), TW2)
        s.tube("t", [(e * 1.0, 2.96, -.05), (e * 1.0, 3.25, -.10), (e * 1.0, 3.32, -.28)], [.05, .045, .006], IRN, "metal", "body", 7, sub=3)
    return s


def s_wheel():
    """ล้อไม้ตันรัศมี .8 แกน x"""
    s = Hb("swheel")
    s.old = .1
    for i in range(5):
        z = -.64 + i * .32
        h = 2 * math.sqrt(.80 ** 2 - min(.74, abs(z) + .10) ** 2)
        s.bx((0, 0, z), (.16, h, .315), srgb(TW1) * (.8 + .09 * (i % 3)))
    s.lathe("t", [(.72, -.09), (.80, -.09), (.82, 0), (.80, .09), (.72, .09)], (0, 0, 0), IRN, "metal", "body", 26, ax=(1, 0, 0))
    for y in (-.36, .36):
        s.bx((.10, y, 0), (.07, .14, 1.25), TW2)
        s.bx((-.10, y, 0), (.07, .14, 1.25), TW2)
    s.lathe("t", [(.001, -.22), (.15, -.20), (.18, -.1), (.18, .1), (.15, .20), (.001, .22)], (0, 0, 0), IRN, "metal", "body", 12, ax=(1, 0, 0))
    return s


def s_ram():
    """โรงกระทุ้งประตู หลังคาหนังสัตว์ ยาว 6"""
    s = Hb("sram")
    s.old = .12
    W, L, H = 1.45, 3.0, 2.5
    for x in (-1, 1):
        s.beam((x * W, .78, -L), (x * W, .78, L), .22, .24, TW2)
        s.beam((x * W * .9, H, -L - .1), (x * W * .9, H, L + .1), .16, .18, TW1)
        for z in (-L + .2, -1, 1, L - .2):
            s.beam((x * W, .8, z), (x * W * .9, H, z), .16, .16, TW1)
            s.beam((x * W * .95, H - .1, z), (0, H + 1.25, z), .12, .14, TW1)
        s.beam((x * W, .9, -L + .3), (x * W * .9, H, -1.1), .09, .1, TW3)
        s.beam((x * W, .9, L - .3), (x * W * .9, H, 1.1), .09, .1, TW3)
    s.beam((0, H + 1.25, -L - .3), (0, H + 1.25, L + .3), .2, .2, TW2)
    for z in (-L + .2, -1, 1, L - .2):
        s.beam((-W, .78, z), (W, .78, z), .15, .15, TW2)
    Q = random.Random(2)
    for x in (-1, 1):                                          # หลังคาไม้คลุมหนัง
        for i in range(12):
            z = -L - .25 + (2 * L + .5) * (i + .5) / 12
            s.beam((x * .04, H + 1.36, z), (x * (W + .35), H - .18, z), (2 * L + .5) / 12 - .012, .06, srgb(TW1) * Q.uniform(.75, 1.15))
        for r in range(2):
            z = -L - .35
            while z < L + .2:
                w = min(Q.uniform(1.0, 1.5), L + .4 - z)
                c = srgb(Q.choice(HIDE)) * Q.uniform(.8, 1.2)
                t0, t1 = (.44, 1.16) if r == 0 else (-.03, .60)
                ph = Q.uniform(0, 6)
                G = [[(x * (.04 + (W + .31) * t), H + 1.36 - 1.54 * t + .09 + .04 * r + .025 * math.sin(q * 8 + ph), z + w * q + .05 * math.sin(t * 7 + ph)) for q in np.linspace(0, 1, 6)] for t in np.linspace(t0, t1 + Q.uniform(-.05, .05), 6)]
                s.grid("t", G, c, "leather", "body", .02, out=(0, 0, 0))
                z += w * .9
    for z in (-2.0, 2.0):
        s.beam((-W - .45, .8, z), (W + .45, .8, z), .16, .16, TW2)
    return s


def s_ramlog():
    """ท่อนซุงหัวเหล็ก แขวนโซ่ จุดหมุนที่คานบน (0,0,0) ห้อยลง 1.9"""
    s = Hb("sramlog")
    s.old = .10
    y = -1.9
    s.tube("t", [(0, y, -2.7), (0, y + .01, 0), (0, y, 3.0)], [.27, .30, .29], "#5c4430", "bark", "body", 14)
    s.lathe("t", [(.30, 0), (.36, .04), (.36, .34), (.30, .40), (.34, .60), (.26, .84), (.10, 1.02), (.001, 1.06)], (0, y, 2.75), IRN, "metal", "body", 16, ax=(0, 0, 1))
    for e in (-1, 1):                                          # เขาเหล็กสองข้างหัว
        s.tube("t", [(e * .22, y + .18, 3.0), (e * .48, y + .30, 2.95), (e * .60, y + .10, 3.12), (e * .50, y - .05, 3.35)], [.10, .09, .06, .01], IRN, "metal", "body", 8, sub=3)
    for z in (-2.0, -.6, .8, 2.1):
        s.lathe("t", [(.31, -.07), (.335, 0), (.31, .07)], (0, y, z), IRN, "metal", "body", 16, ax=(0, 0, 1))
    for z in (-1.6, 1.6):
        for i in range(9):
            yy = y + .32 + i * .18
            s.lathe("t", [(.045, -.09), (.055, 0), (.045, .09)], (0, yy, z), IRN, "metal", "body", 6)
    for z in (-2.3, -1.2, 0, 1.2):
        s.tube("t", [(-.62, y + .02, z), (.62, y + .02, z)], .035, TW3, "wood", "body", 7)
    return s


def s_mant():
    """โล่ใหญ่มีล้อของพลธนูข้าศึก หน้า +z"""
    s = Hb("smant")
    s.old = .12
    Q = random.Random(6)
    for i in range(8):
        h = 2.15 + Q.uniform(-.1, .12)
        s.beam((-1.05 + i * .30, .22, .28), (-1.05 + i * .30, h, -.12), .285, .08, srgb(TW1) * Q.uniform(.7, 1.15))
    s.bx((0, 1.55, .09), (2.5, .16, .10), TW2, rx=-.19)
    s.bx((0, .6, .28), (2.5, .16, .10), TW2, rx=-.19)
    _hides(s, s.face(0, .20, 0), -1.0, .9, .9, 1.9, 11, .0)
    for e in (-1, 1):
        s.beam((e * .85, 1.7, -.05), (e * .85, .3, -1.05), .10, .12, TW2)
        s.beam((e * .85, .32, .28), (e * .85, .32, -1.1), .11, .13, TW2)
        s.lathe("t", [(.001, -.05), (.30, -.05), (.32, 0), (.30, .05), (.001, .05)], (e * 1.02, .32, -.2), TW1, "wood", "body", 16, ax=(1, 0, 0))
    for i in range(7):                                         # ลูกธนูปักคา
        x, y = Q.uniform(-1, 1), Q.uniform(.6, 1.9)
        z = .28 - (y - .22) * .2 + .05
        s.tube("t", [(x, y, z), (x + Q.uniform(-.1, .1), y + .28, z + .55)], .010, "#b08a56", "wood", "body", 4)
    return s


def s_gab():
    """ที่ตั้งปืนข้าศึก เข่งดินเรียงสองข้าง ช่องยิงตรงกลางหันไป +z"""
    s = Hb("sgab")
    s.old = .12
    for x, z, r, h in ((-2.5, .7, .62, 1.35), (-1.35, .9, .62, 1.4), (1.35, .9, .62, 1.38), (2.5, .7, .62, 1.32), (-3.4, -.1, .60, 1.3), (3.4, -.1, .60, 1.28)):
        q = 22
        for i in range(q):
            a = i * math.tau / q
            s.tube("t", [(x + r * math.cos(a), -.1, z + r * math.sin(a)), (x + r * 1.06 * math.cos(a), h + .10, z + r * 1.06 * math.sin(a))], .022, TW3, "wood", "body", 5)
        for k in range(9):
            y = .06 + k * h / 9
            s.lathe("t", [(r * .97, -.065), (r * 1.05, 0), (r * .97, .065)], (x, y, z), "#8a7350" if k % 2 else "#75603f", "straw", "body", 22)
        s.lathe("t", [(r * .97, h - .06), (r * .6, h + .10), (.001, h + .16)], (x, 0, z), "#6a5540", "stone", "body", 14)
    for i in range(8):
        s.sacks(-1.0 + 2.0 * i / 7, 1.2, 0, (1,), 0, i) if i % 3 == 0 else None
    s.bx((0, .03, -.8), (2.6, .10, 2.8), TW1)
    s.bar(2.4, -1.2, .28, .7, 0, None, "#6e4d31")
    s.bar(1.9, -1.7, .28, .7, 0, None, "#7b5636")
    return s


def s_host():
    """กองพลข้าศึก 12 คน รูปทรงง่าย ใช้เป็นแถวทัพไกลๆ หน้า +z"""
    s = Hb("shost")
    s.old = .06
    Q = random.Random(9)
    for r in range(3):
        for c in range(4):
            x, z = (c - 1.5) * 1.25 + Q.uniform(-.12, .12), (r - 1) * 1.5 + Q.uniform(-.12, .12)
            k = Q.uniform(.94, 1.05)
            cl = srgb(Q.choice(("#3f5a48", "#35503f", "#4a5f4a", "#5a4a38"))) * Q.uniform(.85, 1.15)
            for e in (-1, 1):
                s.tube("t", [(x + e * .12, 0, z + e * .10), (x + e * .11, .45 * k, z + e * .06), (x + e * .09, .88 * k, z)], [.055, .075, .10], "#6a4a34", "leather", "body", 6)
            s.lathe("t", [(.17, .60), (.21, .72), (.19, .92), (.17, 1.0), (.22, 1.25), (.21, 1.40), (.08, 1.48), (.06, 1.52)], (x, 0, z), cl, "cloth", "body", 9)
            s.lathe("t", [(.001, 1.50), (.075, 1.53), (.10, 1.64), (.09, 1.74), (.001, 1.79)], (x, 0, z), "#8a5f42", "leather", "body", 8)
            s.lathe("t", [(.20, 1.68), (.13, 1.76), (.08, 1.88), (.02, 1.99), (.001, 2.0)], (x, 0, z), "#4a4238", "metal", "body", 9)
            s.tube("t", [(x + .20, 1.36, z), (x + .30, 1.08, z + .10), (x + .27, 1.12, z + .28)], [.06, .05, .04], "#8a5f42", "leather", "body", 5)
            s.tube("t", [(x + .28, .05, z + .30), (x + .28, 2.75, z + .24)], .020, "#5a4030", "wood", "body", 4)
            s.slab([(0, .03), (.08, .05), (.32, .002)], .012, (x + .28, 2.72, z + .24), "#b8b2a4", "metal")
            if (r + c) % 2:
                s.lathe("t", [(.001, .10), (.18, .07), (.34, 0)], (x - .24, 1.05, z + .22), Q.choice(("#7a2a20", "#2f5a42", "#6e5238")), "leather", "body", 12, ax=(-.25, 0, 1))
    return s


def s_brz():
    """กระถางไฟเหล็กบนเชิงเทิน"""
    s = Hb("sbrz")
    for k in range(3):
        a = k * math.tau / 3
        s.tube("t", [(.34 * math.cos(a), 0, .34 * math.sin(a)), (.10 * math.cos(a), .62, .10 * math.sin(a)), (.30 * math.cos(a), 1.12, .30 * math.sin(a))], .024, IRN, "metal", "body", 6)
    for y, r in ((.86, .20), (1.0, .26), (1.14, .31)):
        s.tube("t", [(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, math.tau, 21)], .020, IRN, "metal", "body", 6)
    for k in range(10):
        a = k * math.tau / 10
        s.tube("t", [(.14 * math.cos(a), .80, .14 * math.sin(a)), (.31 * math.cos(a), 1.14, .31 * math.sin(a))], .014, IRN, "metal", "body", 5)
    for i in range(12):
        a = i * 2.4
        q = .22 * math.sqrt((i + .5) / 12)
        s.lathe("t", [(.001, 0), (.06, .03), (.05, .09), (.001, .11)], (q * math.cos(a), .92 + .012 * i, q * math.sin(a)), "#ff7a2a" if i % 2 else "#4a2a1a", "stone", "body", 5)
    return s


def s_rubble():
    """กองอิฐถล่มกับลูกปืนตกค้าง"""
    s = Hb("srubble")
    s.old = .15
    Q = random.Random(4)
    for i in range(46):
        a, q = Q.uniform(0, 6.28), 1.5 * math.sqrt(Q.random())
        h = max(.05, .5 * (1 - q / 1.5))
        s.bx((q * math.cos(a), Q.uniform(.02, h), q * math.sin(a)), (Q.uniform(.24, .44), Q.uniform(.1, .2), Q.uniform(.16, .26)), srgb(Q.choice((SB, SB2, SP))) * Q.uniform(.7, 1.1), "brick", ry=Q.uniform(0, 3), rx=Q.uniform(-.5, .5), rz=Q.uniform(-.5, .5))
    s.lathe("t", [(.001, -.13), (.09, -.09), (.13, 0), (.09, .09), (.001, .13)], (1.1, .12, .6), "#2e2b29", "metal", "body", 12)
    return s


SIEGE = [s_wall, s_wall1, s_wall2, s_wallg, s_walls, s_walls1, s_gate, s_door, s_door1, s_stair, s_stair1, s_gun, s_gunb, s_shot, s_oil, s_oilp, s_ladder, s_tower, s_bridge, s_wheel, s_ram, s_ramlog, s_mant, s_gab, s_host, s_brz, s_rubble]

