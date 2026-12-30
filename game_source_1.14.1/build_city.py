"""สิ่งปลูกสร้างเพิ่มในกรุงศรีอยุธยา: หอกลอง โรงตลาด เรือนแถว หอระฆัง ป้อมมุมเมือง บ่อน้ำ และชิ้นส่วนทางเดินพระราชวัง"""
TK, TK2, TK3 = "#8a5836", "#6b4027", "#a4714a"


def _posts(s, xs, zs, y, h, r=.17, col=TK2):
    for x in xs:
        for z in zs:
            s.lathe("t", [(r * 1.5, 0), (r * 1.5, .16), (r * 1.1, .26), (r, .4), (r * .92, h - .3), (r * 1.25, h - .2), (r * 1.1, h)], (x, y, z), col, "wood", "body", 10)


def _planks(s, x0, x1, z0, z1, y, n):
    for i in range(n):
        w = (z1 - z0) / n
        s.bx(((x0 + x1) / 2, y - .05, z0 + w * (i + .5)), (x1 - x0, .10, w - .014), srgb((TK, "#7a4b2e", "#94603c")[i % 3]))


def _wall3(s, x0, x1, y, h, z, d, col=TK):
    """ฝาปะกน"""
    n = max(2, int(round((x1 - x0) / .62)))
    s.bx(((x0 + x1) / 2, y + h / 2, z), (x1 - x0, h, .10), srgb(col) * .82)
    for i in range(n + 1):
        s.bx((x0 + (x1 - x0) * i / n, y + h / 2, z + d * .06), (.07, h, .07), TK3)
    for q in (.03, .36, .70, .97):
        s.bx(((x0 + x1) / 2, y + h * q, z + d * .06), (x1 - x0, .08, .06), TK3)


def _drum(s, y, r, L):
    """กลองแขวน แกน z"""
    P = [(r * .82, -L / 2), (r * .97, -L * .3), (r, 0), (r * .97, L * .3), (r * .82, L / 2)]
    R_ = lambda a, q: (q[0] * math.cos(a), y + q[0] * math.sin(a), q[1])
    s.grid("t", [[R_(a, q) for a in np.linspace(0, 2 * math.pi, 25)] for q in P], "#8a2418", "wood", "body", 0, out=(0, y, 0))
    s.parts[-1]["V"] = np.asarray(s.parts[-1]["V"])
    for sg in (1, -1):
        s.grid("t", [[(q * math.cos(a), y + q * math.sin(a), sg * (L / 2 + .02 * (1 - q / r))) for a in np.linspace(0, 2 * math.pi, 25)] for q in (.001, r * .4, r * .84)], "#d8c49a", "cloth", "body", 0, out=(0, y, 0))
        s.tube("t", [(r * .85 * math.cos(a), y + r * .85 * math.sin(a), sg * L / 2) for a in np.linspace(0, 2 * math.pi, 25)], .045, GO, "metal", "body", 6)
        for i in range(18):
            a = i * math.pi / 9
            s.bx((r * .91 * math.cos(a), y + r * .91 * math.sin(a), sg * L * .42), (.06, .06, .06), GO, "metal", 0)


def c_drumtower():
    """หอกลองสามชั้น สูงราว 19 เมตร"""
    s = Grand("cdrum")
    s.grime = .35
    s.old = .1
    A = 3.3
    for y, h, e, c, k in ((.18, .5, 1.3, "#a5583f", "brick"), (.55, .26, .9, WT2, "stone"), (.78, .24, .5, WT, "stone")):
        s.bx((0, y, 0), (A * 2 + e, h, A * 2 + e), c, k)
    F = .9
    for q in range(4):                                           # ชั้นล่างปูน ช่องโค้งสี่ด้าน
        s.archwall(A * 2, 4.2, 2.6, 3.3, .5, (math.sin(q * HF) * (A - .3), F, math.cos(q * HF) * (A - .3)), WT, "stone", 2.1, q * HF, sub=9)
        for e in (1, -1):
            c, d = math.cos(q * HF), math.sin(q * HF)
            x, z = e * 2.15, A + .02
            s.pillar(x * c + z * d, -x * d + z * c, F, 4.1, .22, True)
    for sx in (1, -1):
        for sz in (1, -1):
            s.bx((sx * (A - .15), F + 2.1, sz * (A - .15)), (.85, 4.2, .85), WT, "stone")
    s.bx((0, F + .05, 0), (A * 2 - .4, .1, A * 2 - .4), "#8a7d6c", "stone")
    y = F + 4.2
    s.bx((0, y + .12, 0), (A * 2 + .5, .26, A * 2 + .5), WT2, "stone")
    B = 2.55
    s.skirt(-B, B, -B, B, 2.0, 2.0, y + 1.5, y + .25, col="#c0562f")
    y += 1.5
    for lv, (r, h) in enumerate(((2.55, 3.0), (1.95, 2.7))):
        _planks(s, -r - .1, r + .1, -r - .1, r + .1, y + .1, 12)
        _posts(s, (-r + .1, r - .1), (-r + .1, r - .1), y + .1, h, .19)
        _posts(s, (0,), (-r + .1, r - .1), y + .1, h, .13)
        _posts(s, (-r + .1, r - .1), (0,), y + .1, h, .13)
        for e in (1, -1):
            s.rail((-r + .1, e * (r - .1)), (r - .1, e * (r - .1)), y + .1, .85, .2, TK)
            s.rail((e * (r - .1), -r + .1), (e * (r - .1), r - .1), y + .1, .85, .2, TK)
            for z in (-r, r):
                s.beam((-r - .1, y + h, z * .96), (r + .1, y + h, z * .96), .2, .24, "#7c2a1c")
                s.beam((z * .96, y + h, -r - .1), (z * .96, y + h, r + .1), .2, .24, "#7c2a1c")
        R_ = .92 - lv * .22
        for e in (1, -1):
            s.beam((-.95, y + .1, e * .55), (-.95, y + 1.0, e * .55), .14, .14, TK2)
            s.beam((.95, y + .1, e * .55), (.95, y + 1.0, e * .55), .14, .14, TK2)
        for e in (1, -1):
            s.beam((e * .95, y + .95, -.8), (e * .95, y + .95, .8), .14, .16, TK2)
        _drum(s, y + 1.45 - lv * .2, R_, 1.9 - lv * .4)
        y += h
        if lv == 0:
            s.skirt(-1.95, 1.95, -1.95, 1.95, 1.75, 1.75, y + 1.15, y - .05, col="#c0562f")
            y += 1.15
    s.skirt(-1.35, 1.35, -1.35, 1.35, 1.6, 1.6, y + 1.0, y - .1, col="#c0562f")
    y += .9
    r = 1.45
    for i in range(4):
        h = .74 - i * .06
        s.tier(r, y, h, r * .76, "#b8431f" if i % 2 == 0 else "#2f6a45", "tile", 3, .14, 1, .7)
        y += h
        r *= .76
    s.needle(r * .85, y, 3.4)
    return s


def _basket(s, x, y, z, r, cols, R):
    s.lathe("t", [(r * .7, 0), (r, .22), (r * 1.03, .25), (r * .92, .22), (.01, .16)], (x, y, z), "#b9925a", "straw" if "straw" in KIND else "cloth", "body", 12)
    for i in range(9):
        a, q = R.uniform(0, 6.3), r * R.uniform(0, .68)
        c = cols[i % len(cols)]
        u = R.uniform(.065, .085)
        s.lathe("t", [(.001, 0), (u * .8, u * .4), (u, u), (u * .8, u * 1.6), (.001, u * 1.9)], (x + q * math.cos(a), y + .19 + (r - q) * .12, z + q * math.sin(a)), c, "cloth", "body", 7)


def _jar(s, x, y, z, k=1, col="#7a4a30"):
    s.lathe("t", [(.17 * k, 0), (.27 * k, .16 * k), (.30 * k, .34 * k), (.22 * k, .56 * k), (.13 * k, .64 * k), (.17 * k, .70 * k), (.12 * k, .69 * k), (.01, .6 * k)], (x, y, z), col, "stone", "body", 14)


def c_market():
    """โรงตลาดเสาไม้หลังคากระเบื้อง ทางเดินกลางตามแกน x ยาว 15 กว้าง 7.6"""
    s = Grand("cmarket")
    R = random.Random(4)
    L, W, H = 7.2, 3.5, 3.3
    s.bx((0, -.06, 0), (L * 2 + .9, .2, W * 2 + .9), "#a5583f", "brick")
    xs = [-L, -L / 3 * 2, -L / 3, 0, L / 3, L / 3 * 2, L]
    _posts(s, xs, (-W, W), .02, H, .15)
    _posts(s, (-L, -L / 3, L / 3, L), (-1.35, 1.35), .02, H + 1.6, .16)
    for e in (1, -1):
        s.beam((-L - .3, H, e * W), (L + .3, H, e * W), .16, .22, TK2)
        s.beam((-L - .3, H + 1.6, e * 1.35), (L + .3, H + 1.6, e * 1.35), .16, .2, TK2)
    for x in (-L, -L / 3, L / 3, L):
        s.beam((x, H, -W), (x, H, W), .14, .2, TK2)
        s.beam((x, H + 1.6, -1.35), (x, H + 1.6, 1.35), .14, .18, TK2)
    s.lean(L * 2 + 1.6, 1.5, H + 1.55, W + 1.0, H - .28, "x", k=.7, cols=("#a8442a", "#c0683a", "#8a3420"))
    s.gab(L * 2 + 1.0, 4.0, 1.9, H + 1.6, "x", k=.75, cols=("#a8442a", "#c0683a", "#8a3420"))
    fr = (["#c8372a", "#d8602a"], ["#e0a02c", "#d9c04a"], ["#6f9a3a", "#8aa84a"], ["#8a3a5a", "#b04a6a"])
    for e in (1, -1):
        for i in range(6):
            x = -L + (i + .5) * L / 3
            s.bx((x, .72, e * 2.55), (2.0, .08, 1.35), TK3)
            for a in (-.9, .9):
                for b in (-.55, .55):
                    s.bx((x + a, .34, e * 2.55 + b), (.09, .68, .09), TK2)
            t = (i * 2 + (e > 0)) % 5
            if t < 2:
                for a in range(3):
                    for b in range(2):
                        _basket(s, x - .64 + a * .64, .76, e * 2.55 - .32 + b * .64, .28, fr[(a + b + i) % 4], R)
            elif t == 2:
                for a in range(4):
                    _jar(s, x - .72 + a * .48, .76, e * 2.55 + R.uniform(-.2, .2), .72, ("#7a4a30", "#4f5a4a", "#8f6a44")[a % 3])
            else:                                                # ผ้าพับกับผ้าแขวน
                for a in range(4):
                    for b in range(3):
                        s.bx((x - .7 + a * .47, .80 + b * .085, e * 2.55), (.40, .08, .8), ("#8a2a34", "#2f5a7a", "#c08a2c", "#3f7a5a", "#6a3a6a")[(a + b + i) % 5], "brocade")
                for a in range(3):
                    s.bx((x - .6 + a * .6, 2.15, e * (W - .12)), (.5, 1.3, .03), ("#a8323a", "#c9952f", "#2f6a72")[a], "brocade")
                s.beam((x - 1.0, 2.82, e * (W - .12)), (x + 1.0, 2.82, e * (W - .12)), .05, .05, TK2)
    for x in (-L / 3 * 2, 0, L / 3 * 2):
        s.lathe("t", [(.02, .5), (.10, .42), (.17, .22), (.12, .04), (.03, 0)], (x, H - .75, 0), "#e8c070", "cloth", "body", 10)
        s.beam((x, H - .3, 0), (x, H + 1.6, 0), .02, .02, "#3a2a1c")
    for x, z in ((-L - .1, 2.6), (L + .1, -2.6)):
        _jar(s, x, .03, z, 1.2)
        _jar(s, x, .03, z - .75, .95, "#5a4a3a")
    return s


def c_row():
    """เรือนแถวค้าขายไม้ 4 ห้อง ยาว 14 หน้าร้านหัน +z"""
    s = Grand("crow")
    R = random.Random(8)
    L, W, H, F = 7.0, 2.6, 2.7, .42
    s.bx((0, .14, .5), (L * 2 + .4, .34, W * 2 + 1.5), "#a5583f", "brick")
    _planks(s, -L, L, -W, W + 1.0, F, 14)
    xs = [-L, -L / 2, 0, L / 2, L]
    _posts(s, xs, (-W + .08, W, W + .9), F, H, .14)
    s.beam((-L - .2, F + H, W + .9), (L + .2, F + H, W + .9), .14, .2, TK2)
    s.beam((-L - .2, F + H + .4, W), (L + .2, F + H + .4, W), .14, .2, TK2)
    _wall3(s, -L, L, F, H + .4, -W + .08, -1)
    for e in (1, -1):                                             # ฝาข้าง
        q = len(s.parts)
        _wall3(s, -W, W, F, H + .4, 0, 1)
        for p in s.parts[q:]:
            V = np.asarray(p["V"], float)
            p["V"] = np.c_[e * (V[:, 2] + L - .05), V[:, 1], -e * V[:, 0]]
    for i in range(4):
        x0, x1 = xs[i], xs[i + 1]
        m = (x0 + x1) / 2
        s.bx((x0 + .02, F + (H + .4) / 2, 0), (.08, H + .4, W * 2 - .1), "#6a4128") if i else None
        s.bx((m, F + H - .05, W), (x1 - x0, .8, .08), TK)
        if i % 3 == 1:                                            # ห้องปิดบานเฟี้ยม
            for k in range(6):
                s.bx((x0 + .3 + k * .58, F + 1.15, W + (.03 if k % 2 else -.03)), (.55, 2.3, .06), srgb(TK3) * (1 if k % 2 else .86))
                s.bx((x0 + .3 + k * .58, F + 1.6, W + .06), (.36, .8, .04), TK2)
        else:                                                     # หน้าร้านเปิด มีโต๊ะของ
            s.bx((m, F + 1.2, -.6), (x1 - x0 - .2, 2.4, .06), "#5a3a24")
            for yy in (.7, 1.25, 1.8):
                s.bx((m, F + yy, -.35), (x1 - x0 - .4, .05, .42), TK3)
                for k in range(6):
                    if i == 0:
                        _jar(s, x0 + .45 + k * .52, F + yy + .02, -.35, .5, ("#d8d2c4", "#7a94a8", "#8f6a44")[k % 3])
                    else:
                        s.bx((x0 + .45 + k * .52, F + yy + .12, -.35), (.4, .2, .34), ("#8a2a34", "#2f5a7a", "#c08a2c", "#3f7a5a")[(k + int(yy * 3)) % 4], "brocade")
            s.bx((m, F + .62, W - .2), (2.5, .08, .95), TK3)
            s.bx((m, F + .32, W - .2), (2.3, .56, .75), TK)
            for k in range(4):
                if i == 0:
                    _jar(s, m - .9 + k * .6, F + .66, W - .2, .62, ("#7a4a30", "#d8d2c4")[k % 2])
                else:
                    _basket(s, m - .9 + k * .6, F + .66, W - .2, .26, (["#c8372a", "#e0a02c"], ["#6f9a3a", "#d9c04a"])[k % 2], R)
        c = ("#a8432e", "#c08a30", "#39607a", "#a8432e")[i]       # กันสาดผ้า
        G = [[(x0 + .15 + (x1 - x0 - .3) * u, F + H - .02 - .55 * t - .10 * math.sin(t * math.pi) + .03 * math.cos(u * 25), W + .95 + 1.15 * t) for u in np.linspace(0, 1, 15)] for t in np.linspace(0, 1, 5)]
        s.grid("t", G, c, "cloth", "body", 0, out=(m, F, W))
        for u in (.03, .97):
            s.beam((x0 + .15 + (x1 - x0 - .3) * u, F + 1.5, W + .92), (x0 + .15 + (x1 - x0 - .3) * u, F + H - .62, W + 2.05), .045, .045, "#8f6a3c")
    s.lean(L * 2 + .9, 2.5, F + H + 1.15, W + 1.35, F + H + .05, "x", k=.6, cols=("#a8442a", "#b8582f", "#8a3420"))
    s.gab(L * 2 + .5, 5.4, 2.3, F + H + 1.15, "x", k=.7, cols=("#a8442a", "#b8582f", "#8a3420"))
    for x, z in ((-L - .55, 1.2), (L + .55, .4), (L + .6, 1.3)):
        _jar(s, x, 0, z, 1.25, "#6a4a34")
    return s


def c_bell():
    """หอระฆังวัด ปูนสี่เสา ยอดจัตุรมุข"""
    s = Grand("cbell")
    s.grime = .3
    s.old = .1
    for y, h, r in ((.25, .6, 4.6), (.7, .4, 4.0), (1.15, .6, 3.5), (1.55, .24, 3.8)):
        s.bx((0, y, 0), (r, h, r), WT if y > .5 else WT2, "stone")
    F, H, A = 1.66, 3.4, 1.45
    for sx in (1, -1):
        for sz in (1, -1):
            s.pillar(sx * A, sz * A, F, H, .24)
    for sz in (1, -1):
        s.beam((-A, F + H, sz * A), (A, F + H, sz * A), .3, .3, "#8a2a1c")
        s.beam((sz * A, F + H, -A), (sz * A, F + H, A), .3, .3, "#8a2a1c")
    s.beam((-A, F + H - .1, 0), (A, F + H - .1, 0), .2, .24, TK2)
    s.lathe("t", [(.62, 0), (.66, .06), (.58, .22), (.50, .6), (.46, .95), (.34, 1.14), (.10, 1.24), (.07, 1.4)], (0, F + H - 1.6, 0), "#7a5a2c", "metal", "body", 20)
    s.lathe("t", [(.56, .02), (.48, .6), (.40, .9), (.01, 1.0)], (0, F + H - 1.6, 0), "#4a3820", "metal", "body", 16)
    for ax in ("x", "z"):
        s.gab(4.6, 2.9, 1.7, F + H + .35, ax, k=.7)
    s.skirt(-1.3, 1.3, -1.3, 1.3, 1.0, 1.0, F + H + .75, F + H + .05, col="#a8442a")
    y, r = F + H + 1.75, .85
    for i in range(3):
        s.tier(r, y, .55, r * .74, "#2f6a45" if i % 2 else "#a8442a", "tile", 2, .16, 1, .5)
        y += .55
        r *= .74
    s.needle(r * .9, y, 2.4)
    for sg in (1, -1):
        s.beam((sg * .6, .1, 3.5), (sg * .6, 1.6, 1.8), .12, .2, WT2, "stone")
    for i in range(6):
        s.bx((0, .13 + i * .27, 3.45 - i * .28), (1.1, .27, .34), WT2, "stone")
    return s


def c_fort():
    """ป้อมแปดเหลี่ยมมุมกำแพงเมือง สูงกว่ากำแพงเล็กน้อย มีศาลาตรวจการณ์"""
    s = Grand("cfort")
    s.grime = .28
    s.old = .15
    RR = lambda y: 4.9 - .075 * y
    s.lathe("t", [(5.35, -.6), (5.35, .5), (5.1, .52), (5.1, .8), (4.95, .84), (4.95, 1.05)], (0, 0, 0), "#a5583f", "brick", "body", 8)
    s.lathe("t", [(5.12, .5), (5.12, .78), (4.98, .82), (4.98, 1.06), (4.8, 1.1)], (0, 0, 0), WT2, "stone", "body", 8)
    for q in range(8):
        a0, a1 = q * math.pi / 4, (q + 1) * math.pi / 4
        s.grid("t", [[(RR(y) * (math.sin(a0) * (1 - u) + math.sin(a1) * u), y, RR(y) * (math.cos(a0) * (1 - u) + math.cos(a1) * u)) for u in np.linspace(0, 1, 6)] for y in np.linspace(1.0, 6.3, 7)], WT, "stone", "body", 0, out=(0, 3, 0))
        am = (a0 + a1) / 2
        c, d = math.sin(am), math.cos(am)
        r = RR(4) * math.cos(math.pi / 8)
        s.slab([(0, .34), (.8, .34), (1.05, .22), (1.28, .01)], .10, (c * r, 3.5, d * r), "#14100d", "stone", ry=am)
        s.slab([(-.10, .48), (0, .50), (.86, .48), (1.16, .32), (1.5, .01)], .05, (c * r * .995, 3.5, d * r * .995), WT2, "stone", ry=am)
        for u in (-1.18, 0, 1.18):                                # ใบเสมาแบบเดียวกับกำแพง
            r2 = 4.66 * math.cos(math.pi / 8)
            p = (c * r2 + d * u, 7.0, d * r2 - c * u)
            s.slab([(a * 1.05, w * 1.05) for a, w in ((0, .40), (.30, .40), (.40, .30), (.48, .30), (.62, .43), (.80, .47), (.98, .41), (1.14, .27), (1.30, .10), (1.42, .02))], .42, p, WT, "stone", ry=am)
            s.tube("t", [(c * (r2 - .02) + d * (u - .59), 6.18, d * (r2 - .02) - c * (u - .59)), (c * (r2 + .03) + d * u, 5.98, d * (r2 + .03) - c * u), (c * (r2 - .02) + d * (u + .59), 6.18, d * (r2 - .02) - c * (u + .59))], .025, GO, "metal", "body", 5)
    for y, h, r in ((6.42, .26, 4.82), (6.66, .24, 5.06), (6.88, .22, 4.86)):
        s.lathe("t", [(r - .1, -h / 2), (r, -h / 4), (r, h / 4), (r - .1, h / 2), (3.9, h / 2)], (0, y, 0), WT2, "stone", "body", 8)
    s.lathe("t", [(4.4, 6.9), (.01, 6.92)], (0, 0, 0), "#a08c78", "brick", "body", 8)
    A = 1.7
    s.bx((0, 7.0, 0), (4.4, .3, 4.4), WT2, "stone")
    _posts(s, (-A, A), (-A, A), 7.1, 2.9, .2)
    for e in (1, -1):
        s.beam((-A, 10.0, e * A), (A, 10.0, e * A), .2, .24, "#7c2a1c")
        s.beam((e * A, 10.0, -A), (e * A, 10.0, A), .2, .24, "#7c2a1c")
    s.skirt(-1.2, 1.2, -1.2, 1.2, 1.55, 1.55, 11.15, 9.85, col="#c0562f")
    y, r = 11.0, 1.35
    for i in range(3):
        s.tier(r, y, .7, r * .72, "#b8431f" if i % 2 == 0 else "#2f6a45", "tile", 2, .15, 1, .6)
        y += .7
        r *= .72
    s.needle(r * .85, y, 2.4)
    return s


def c_post():
    """เสาหัวกำแพงชั้นใน สูง 3.9 ปิดปลายกำแพงและมุม"""
    s = Grand("cpost")
    s.old = .15
    s.bx((0, .16, 0), (2.7, .42, 2.7), "#a5583f", "brick")
    s.redent([(1.22, .3), (1.22, .62), (1.02, .74), (.98, 2.55), (1.14, 2.7), (1.14, 2.95), (.95, 3.02)], WT, "stone", 2, .14)
    s.redent([(.95, 3.0), (.80, 3.2), (.86, 3.32), (.50, 3.62), (.56, 3.72), (.20, 4.05)], WT2, "stone", 2, .14)
    s.lathe("t", [(.20, 0), (.26, .08), (.14, .18), (.20, .34), (.09, .56), (.004, 1.0)], (0, 4.0, 0), GO, "metal", "body", 12)
    return s


def c_well():
    """บ่อน้ำก่ออิฐ มีหลังคา"""
    s = Grand("cwell")
    s.lathe("t", [(1.25, 0), (1.25, .16), (1.0, .18), (.98, .84), (1.08, .88), (1.08, 1.0), (.74, 1.0), (.72, .35)], (0, 0, 0), "#a5583f", "brick", "body", 20)
    s.lathe("t", [(.74, .42), (.001, .42)], (0, 0, 0), "#16292c", "metal", "body", 20)
    for e in (1, -1):
        s.beam((e * 1.12, 0, 0), (e * 1.12, 2.7, 0), .15, .15, TK2)
    s.tube("t", [(-1.2, 2.1, 0), (1.2, 2.1, 0)], .07, TK, "wood", "body", 8)
    s.tube("t", [(.1, 2.1, .07), (.1, 1.45, .07)], .014, "#b09a6a", "cloth", "body", 5)
    s.lathe("t", [(.13, 0), (.18, .28), (.16, .28), (.01, .05)], (.1, 1.12, .07), TK, "wood", "body", 12)
    s.gab(3.1, 2.4, .95, 2.65, "x", k=.45, cols=("#a8442a", "#c0683a", "#8a3420"))
    _jar(s, 1.5, 0, .75, 1.0)
    _jar(s, 1.75, 0, 0, .8, "#5a4a3a")
    return s


def c_ramp():
    """ทางลาดไม้ลงจากสะพานสระ จาก z=0 สูง .94 ถึง z=3.6"""
    s = Grand("cramp")
    q = len(s.parts)
    _rampdeck(s, lambda x: .94 - .89 * (x + 1.8) / 3.6, 3.6, 2.6, 10, False)
    for p in s.parts[q:]:
        V = p["V"]
        p["V"] = np.c_[-V[:, 2], V[:, 1], V[:, 0] + 1.8]
    s.lathe("t", [(.17, -2.6), (.15, .8)], (1.15, 0, .12), "#5c3822", "wood", "body", 8)
    s.lathe("t", [(.17, -2.6), (.15, .8)], (-1.15, 0, .12), "#5c3822", "wood", "body", 8)
    return s


def c_step():
    """บันไดหินเตี้ยสามขั้น กว้าง 4.4 จาก z=0 สูง .85 ลงถึง z=1.35"""
    s = Grand("cstep")
    s.old = .1
    for i in range(3):
        h = .85 * (3 - i) / 4
        s.bx((0, h / 2 - .1, .22 + i * .45), (4.4, h + .2, .47), WT2 if i % 2 else WT, "stone")
    return s


CITY = [c_drumtower, c_market, c_row, c_bell, c_fort, c_post, c_well, c_ramp, c_step]
