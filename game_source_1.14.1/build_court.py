"""ของประกอบภารกิจในวัง: หลักฐานไส้ศึก และลานประลอง"""
import math, random
import numpy as np


def c_dagger():
    """กริชด้ามทองตกอยู่บนพื้น พร้อมเศษผ้าดำ"""
    s = Grand("c_dagger")
    n = 26
    A, B = [], []
    for i in range(n + 1):
        t = i / n
        z = .10 + t * .34
        w = .026 * (1 - t ** 2.4) + .0015
        x = math.sin(t * 13) * .011 * (1 - t * .5)
        A.append([(x - w, .030, z), (x, .038, z), (x + w, .030, z), (x, .024, z), (x - w, .030, z)])
    s.grid("t", A, "#c9ced2", "metal", "body", 0, out=(0, -1, .25))
    s.tube("t", [(0, .032, .10), (0, .034, .02), (.012, .036, -.06), (.03, .038, -.11)], [.015, .013, .015, .019], "#5a2f1a", "wood", "body", 10)
    s.lathe("t", [(.001, -.016), (.024, -.010), (.026, 0), (.024, .010), (.001, .016)], (.032, .038, -.12), GO, "metal", "body", 10)
    s.bx((0, .032, .102), (.085, .018, .018), GO, "metal")
    for k in range(5):
        s.tube("t", [(.017 * math.cos(a), .033 + .017 * math.sin(a), .085 - k * .022) for a in np.linspace(0, math.tau, 11)], .0028, GO, "metal", "body", 5)
    R = random.Random(4)
    G = [[(-.30 + u * .52, .014 + .020 * math.sin(u * 9 + v * 5) ** 2 + .012 * math.sin(v * 13), -.20 + v * .40 + .03 * math.sin(u * 7) + (R.uniform(-.02, .02) if v in (0, 1) else 0)) for u in np.linspace(0, 1, 20)] for v in np.linspace(0, 1, 15)]
    s.grid("t", G, "#17161b", "cloth", "body", 0, out=(0, -4, 0))
    return s


def c_letter():
    """ใบลานลับมัดด้าย ครั่งแดงแตก"""
    s = Grand("c_letter")
    for i in range(7):
        a = (i - 3) * .05
        c, d = math.cos(a), math.sin(a)
        P = lambda x, z, y: (x * c - z * d, y, x * d + z * c)
        y = .010 + i * .007
        s.grid("t", [[P(x, z, y + .008 * abs(x) * 3) for x in np.linspace(-.27, .27, 9)] for z in (-.032, .032)], ("#d8bd84", "#c9ab70", "#e2ca96")[i % 3], "straw", "body", 0, out=(0, -3, 0))
        if i == 6:
            for r in range(4):
                s.tube("t", [P(x, -.021 + r * .014, y + .010 + .008 * abs(x) * 3) for x in np.linspace(-.22, .22, 9)], .0014, "#2a1810", "wood", "body", 4)
    for x in (-.11, .11):
        s.tube("t", [(x, .066, -.05), (x, .070, 0), (x, .066, .05), (x + .02, .02, .065), (x + .05, .008, .11)], .0045, "#a3241c", "cloth", "body", 6)
    s.lathe("t", [(.001, 0), (.034, .002), (.036, .008), (.028, .014), (.001, .012)], (.11, .068, 0), "#8e1f18", "stone", "body", 14)
    return s


def c_hook():
    """ขอเหล็กสามแฉกกับเชือกปีนกำแพง"""
    s = Grand("c_hook")
    P = []
    for i in range(110):
        t = i / 109
        a = t * math.tau * 5.4
        r = .30 - .05 * math.sin(a * .31) - t * .06
        P.append((r * math.cos(a), .022 + .034 * (i // 20) * .8 + .008 * math.sin(a * 2.3), r * math.sin(a)))
    P += [(.10, .19, .12), (.02, .16, .30), (-.05, .06, .46), (0, .05, .56)]
    s.tube("t", P, .017, "#a8885a", "straw", "body", 7)
    s.tube("t", [(0, .05, .54), (0, .055, .80)], [.016, .020], "#4a4c50", "metal", "body", 8)
    s.tube("t", [(.03 * math.cos(a), .05 + .03 * math.sin(a), .53) for a in np.linspace(0, math.tau, 13)], .008, "#4a4c50", "metal", "body", 6)
    for k in range(3):
        a = k * math.tau / 3 + .5
        ca, sa = math.cos(a), math.sin(a)
        Q = [(ca * r, max(.012, .055 + sa * r), z) for r, z in ((0, .78), (.05, .87), (.12, .89), (.17, .83), (.185, .74))]
        s.tube("t", Q, [.017, .015, .013, .011, .002], "#565a60", "metal", "body", 7)
    return s


def c_rack():
    """ราวอาวุธฝึก ดาบไม้ ทวนไม้ โล่หวาย"""
    s = Grand("c_rack")
    W = "#6d4326"
    for x in (-1.05, 1.05):
        s.bx((x, .05, 0), (.14, .10, .86), W, "wood")
        s.bx((x, .80, 0), (.11, 1.45, .11), W, "wood")
        s.lathe("t", [(.055, 0), (.075, .03), (.05, .07), (.07, .11), (.03, .17), (.002, .24)], (x, 1.52, 0), GO, "metal", "body", 10)
        for e in (1, -1):
            s.beam((x, .12, e * .36), (x, .62, 0), .06, .06, W, "wood") if hasattr(s, "beam") else None
    for y in (.52, 1.28):
        s.bx((0, y, .02), (2.1, .09, .10), W, "wood")
        s.bx((0, y + .055, .02), (2.1, .014, .12), "#8d5a34", "wood")
    for i in range(3):                                          # ทวนไม้หุ้มปลาย
        x = -.86 + i * .20
        s.tube("t", [(x, .10, .22), (x + .01, 1.2, .10), (x + .02, 2.25, -.02)], [.017, .017, .015], "#a8793f", "wood", "body", 8)
        s.lathe("t", [(.016, 0), (.045, .03), (.050, .10), (.030, .17), (.002, .20)], (x + .02, 2.22, -.02), "#a3241c", "cloth", "body", 10)
        s.lathe("t", [(.020, 0), (.040, -.06), (.055, -.16), (.002, -.17)], (x + .018, 2.22, -.02), "#d8c49a", "hair", "body", 9)
    for i in range(4):                                          # ดาบไม้
        x = -.18 + i * .17
        G = []
        for t in np.linspace(0, 1, 14):
            y, z = .60 + t * .82, .10 + .05 * math.sin(t * 2.4) - t * .05
            w = .026 * (1 - .5 * t ** 5)
            G.append([(x - .008, y, z - w), (x + .008, y, z - w), (x + .008, y, z + w), (x - .008, y, z + w), (x - .008, y, z - w)])
        s.grid("t", G, "#b98a4e", "wood", "body", 0, out=(x, 1, .1))
        s.tube("t", [(x, .60, .10), (x, .34, .13)], [.017, .019], "#4a2a18", "cloth", "body", 8)
        s.lathe("t", [(.001, 0), (.052, .004), (.052, .014), (.001, .018)], (x, .595, .10), "#8a6a3a", "metal", "body", 12)
    G = [[(.78 + r * math.cos(a), .93 + r * math.sin(a), .14 + .07 * (1 - (r / .33) ** 2)) for a in np.linspace(0, math.tau, 33)] for r in np.linspace(.002, .33, 9)]
    s.grid("t", G, "#b08a50", "straw", "body", 0, out=(.78, .93, -3))
    for r in (.33, .22, .11):
        s.tube("t", [(.78 + r * math.cos(a), .93 + r * math.sin(a), .15 + .07 * (1 - (r / .33) ** 2)) for a in np.linspace(0, math.tau, 33)], .013 if r > .3 else .007, "#7a1f18", "cloth", "body", 6)
    s.lathe("t", [(.002, .05), (.03, .045), (.05, .02), (.06, 0)], (.78, .93, .215), GO, "metal", "body", 12)
    return s


def c_dummy():
    """หุ่นฟางซ้อมดาบ"""
    s = Grand("c_dummy")
    S = "#c8a55c"
    s.tube("t", [(0, -.05, 0), (0, 1.86, 0)], [.055, .045], "#6d4326", "wood", "body", 9)
    s.tube("t", [(-.66, 1.40, 0), (.66, 1.40, 0)], [.035, .035], "#6d4326", "wood", "body", 8)
    s.lathe("t", [(.10, .62), (.19, .66), (.215, .82), (.17, 1.0), (.215, 1.22), (.24, 1.40), (.16, 1.52), (.07, 1.56)], (0, 0, 0), S, "straw", "body", 20)
    s.lathe("t", [(.05, 1.55), (.12, 1.60), (.145, 1.72), (.11, 1.84), (.02, 1.90)], (0, 0, 0), "#d2b36c", "straw", "body", 16)
    for e in (1, -1):
        s.tube("t", [(e * .18, 1.40, 0), (e * .40, 1.40, 0), (e * .58, 1.40, 0)], [.085, .08, .055], S, "straw", "body", 12)
    R = random.Random(2)
    for i in range(46):
        a = i * 2.399
        r = .19 + R.uniform(0, .03)
        s.tube("t", [(r * math.cos(a), .72, r * math.sin(a)), (r * 1.2 * math.cos(a), .56, r * 1.2 * math.sin(a)), (r * 1.35 * math.cos(a), .42 + R.uniform(0, .1), r * 1.35 * math.sin(a))], [.010, .007, .002], ("#d8bb74", "#b8944e", S)[i % 3], "straw", "body", 4)
    for y, r in ((.98, .185), (1.02, .185), (1.30, .240), (1.565, .085), (1.70, .150)):
        s.tube("t", [(r * math.cos(a), y + .008 * math.sin(a * 3), r * math.sin(a)) for a in np.linspace(0, math.tau, 21)], .013, "#7a4a26", "cloth", "body", 6)
    G = [[((.10 - v * .02) * u * 2.2, 1.44 - v * .40, .235 - .05 * v + .012 * math.cos(u * 9) - .11 * (u * 2.0) ** 2) for u in np.linspace(-.5, .5, 9)] for v in np.linspace(0, 1, 8)]
    s.grid("t", G, "#a3241c", "cloth", "body", 0, out=(0, 1.2, -2))
    for k, (x, y, d) in enumerate(((-.05, 1.33, .09), (.05, 1.18, -.08), (0, 1.62, .06))):     # รอยฟัน
        s.tube("t", [(x - .06, y - d / 2, .25 if y < 1.5 else .15), (x + .06, y + d / 2, .25 if y < 1.5 else .15)], .006, "#4a3018", "wood", "body", 5)
    s.lathe("t", [(.26, -.05), (.24, .06), (.10, .13), (.05, .15)], (0, 0, 0), "#7a6a54", "stone", "body", 10)
    return s


COURT = [c_dagger, c_letter, c_hook, c_rack, c_dummy]
