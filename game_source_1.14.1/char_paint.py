# char_paint.py : ระบายผิวตัวละครด้วยแผนที่ตำแหน่ง 3 มิติ (ไม่ใช้ภาพถ่าย)
import numpy as np


def _h(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def vnoise(p, f):
    q = p * f + 100.0
    i = np.floor(q).astype(np.int64)
    t = q - i
    t = t * t * (3 - 2 * t)
    o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (t[:, 0] if a else 1 - t[:, 0]) * (t[:, 1] if b else 1 - t[:, 1]) * (t[:, 2] if c else 1 - t[:, 2])
                o = o + w * _h(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c)
    return o


def fbm(p, f, n=4):
    return sum(vnoise(p, f * 2 ** i) * .5 ** i for i in range(n)) / sum(.5 ** i for i in range(n))


def pos_map(ob, size):
    """ตำแหน่ง 3 มิติของทุกพิกเซลใน UV"""
    me = ob.data
    me.calc_loop_triangles()
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    P = get_np(me)
    out = np.zeros((size, size, 3), np.float32)
    hit = np.zeros((size, size), bool)
    for t in me.loop_triangles:
        a, b, c = (uv[i] * size - .5 for i in t.loops)
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 2
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 3
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size), min(y1, size)
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9 or x0 >= x1 or y0 >= y1:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d
        v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d
        w = 1 - u - v
        e = np.minimum(np.minimum(u, v), w)
        ins = e >= 0
        near = (e > -.35) & ~hit[y0:y1, x0:x1]
        m = ins | near
        q = w[..., None] * P[t.vertices[0]] + u[..., None] * P[t.vertices[1]] + v[..., None] * P[t.vertices[2]]
        out[y0:y1, x0:x1][m] = q[m]
        hit[y0:y1, x0:x1] |= ins
    return out, (np.abs(out).sum(2) > 0)


sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda c: np.array([((v / 255) / 12.92 if v <= 10 else (((v / 255) + .055) / 1.055) ** 2.4) for v in c])


def paint_skin(P3, mask, D, sex="male", hair="crop", tattoo=False, beard=False, age=False):
    """คืนภาพสี sRGB 0-1"""
    p = P3[mask].astype(np.float64)
    J, (nx, ny, nz), k = D["J"], D["nose"], D["scale"]
    x, y, z = p.T
    ax = np.abs(x)
    n1, n2, n3 = fbm(p, 14), fbm(p + 7, 60, 3), vnoise(p + 3, 420)
    c = np.outer(np.ones(len(p)), lin((176, 121, 82) if sex == "male" else (190, 136, 97)))
    dark, red = lin((128, 78, 48)), lin((176, 92, 66))
    mix = lambda c, t, w: c * (1 - w[:, None]) + np.outer(w, t)
    c = mix(c, dark, .42 * sm(n1, .42, .72))
    c = mix(c, lin((205, 152, 108)), .22 * sm(n1, .5, .25))
    c *= (1 + (n2 - .5) * .16 + (n3 - .5) * .10)[:, None]
    f5, f6 = vnoise(p + 11, 1500), vnoise(p + 5, 760)      # รูขุมขน จุดด่าง และเส้นเลือดฝอยใต้ผิว
    c *= (1 - .13 * sm(f5, .62, .92) - .07 * sm(f6, .60, .9) + .05 * sm(f6, .4, .1))[:, None]
    c = mix(c, lin((168, 84, 62)), .16 * sm(fbm(p + 21, 95, 3), .50, .74))
    c = mix(c, lin((150, 116, 78)), .13 * sm(fbm(p + 31, 40, 3), .52, .74))
    c = mix(c, lin((92, 52, 34)), .55 * sm(vnoise(p + 17, 210), .925, .965))
    ball = lambda q, r: np.exp(-((p - np.array(q)) ** 2).sum(1) / (2 * r * r))
    front = y < ny + .075
    # แดงเรื่อ: จมูก แก้ม หู ข้อ
    for q, r, w in (((0, ny + .004, nz), .011, .32), ((.045, ny + .05, nz - .004), .020, .22), ((-.045, ny + .05, nz - .004), .020, .22)):
        c = mix(c, red, w * ball(q, r) * front)
    c = mix(c, red, .30 * sm(ax, .072 * k, .080 * k) * (z > nz - .04) * (z < nz + .06))
    for q in "LR":
        for j, r, w in (("shin", .045, .30), ("fore", .040, .28), ("foot", .05, .15)):
            c = mix(c, dark, w * ball(J[j + q], r + .03) * 1.0)
        c = mix(c, dark, .22 * sm(-np.linalg.norm(p - np.array(J["grip" + q]), axis=1), -.09, -.05))
    if sex == "male":
        for s in (-1, 1):
            d = np.hypot(x - s * .098, z - (J["chest"][2] + .072)) + (n2 - .5) * .003
            c = mix(c, lin((118, 68, 48)), .55 * sm(-d, -.0135, -.0095) * (y < -.02))
    # ริมฝีปาก
    hw = .0255 * k
    u = np.clip(ax / hw, 0, 1)
    lz = nz - (.0370 if sex == 'male' else .0368) * k + .0030 * k * u ** 2.2      # ตรงร่องปากจริงของร่างปั้น
    up = lz + .0070 * k * (1 - u ** 2) ** .75 - .0016 * np.exp(-(x / .003) ** 2)
    dn = lz - .0105 * k * (1 - u ** 2) ** .7
    lip = sm(up - z, -.0008, .0010) * sm(z - dn, -.0010, .0016) * (ax < hw) * front
    c = mix(c, lin((138, 66, 54) if sex == "male" else (170, 62, 56)), .90 * lip)
    c = mix(c, lin((62, 27, 23)), .88 * np.exp(-((z - lz) / .0015) ** 2) * (ax < hw * 1.02) * front)
    c = mix(c, dark, .25 * np.exp(-((z - (dn - .004)) / .003) ** 2) * (ax < .018) * front)
    # รอบดวงตา ขนตา
    for s, e in ((1, D["eyeL"]), (-1, D["eyeR"])):
        d = np.linalg.norm(p - np.array(e[0]), axis=1)
        c = mix(c, lin((104, 60, 42)), .38 * sm(-d, -.026, -.014) * front)
        c = mix(c, lin((26, 15, 11)), .92 * sm(-d, -(e[1] + .0021), -(e[1] + .0008)) * front * sm(z, e[0][2] - .010, e[0][2] + .001))
        ez = e[0][2]                                       # รอยพับหนังตา และเงาใต้ตา
        exx = (x * s - abs(e[0][0]))
        cr = ez + .0098 * k - .55 * exx ** 2 / .012
        c = mix(c, lin((84, 46, 32)), .50 * np.exp(-((z - cr) / .0011) ** 2) * (np.abs(exx) < .016) * front)
        c = mix(c, lin((128, 72, 56)), .30 * np.exp(-((z - ez + .0125 + .5 * exx ** 2 / .02) / .0032) ** 2) * (np.abs(exx) < .016) * front)
        # คิ้ว: เส้นขนเอียงเล็ก ๆ
        t = np.clip((ax - .013 * k) / (.041 * k), 0, 1)
        bz = nz + (.0452 + .0034 * np.sin(np.pi * np.minimum(1, t * 1.15)) - .0052 * np.maximum(0, t - .6) / .4) * k
        th = (.0044 if sex == "male" else .0028) * k * (1 - .6 * t) * sm(t, -.12, .16)
        hr = vnoise(np.c_[(x * s) * 900 + z * 700, z * 160, y * 0], 1.0)
        b = sm(th - np.abs(z - bz), -.0022, .0020) * (ax > .011 * k) * (ax < .056 * k) * front * (x * s > 0)
        c = mix(c, lin((150, 143, 132) if age else (22, 15, 12)), np.clip(b * (.55 + .7 * hr), 0, .95))
    c = mix(c, lin((70, 34, 26)), .8 * ball((.0085, ny + .012, nz - .0095), .0032) * front + .8 * ball((-.0085, ny + .012, nz - .0095), .0032) * front)
    strand = vnoise(np.c_[x * 1.0, y * .35, z * .35] * 1.0, 900)
    fine = vnoise(p, 1300)
    # หนังศีรษะ: แนวผมหน้าผาก ขมับ ท้ายทอย
    hc = np.array([0, D["headc"][1], D["headc"][2]])
    ang = np.arctan2(ax, -(y - hc[1]))                       # 0 = หน้า, pi = หลัง
    line = np.interp(ang, [0, .55, .85, 1.15, 1.40, 1.62, 1.9, 2.3, 3.15], np.array([.088, .084, .070, .044, .030, .030, .004, -.034, -.052]) * k) + nz
    line = line + (n2 - .5) * .010
    H = sm(z - line, -.004, .008) * (z > J["head"][2] + .02)
    ear = sm(ax, .071 * k, .0745 * k) * (np.abs(y - hc[1]) < .045) * (z < nz + .055)
    H = H * (1 - ear)
    if hair != "none":
        w = {"crop": .93 + .07 * strand, "bald": .16 + .12 * fine, "full": .97 + 0 * fine}[hair]
        c = mix(c, lin((20, 15, 13) if hair != "bald" else (72, 58, 50)), np.clip(H * w, 0, 1))
    jaw = sm(-(z - (nz - .016)), -.004, .012) * sm(z - (nz - .105 * k), 0, .025) * sm(-y, -.02, .025) * (ax < .085)
    mus = np.exp(-((z - (nz - .0240 * k - .10 * np.maximum(0, ax - .012))) / .0050) ** 2) * sm(-ax, -.033, -.019) * front * (.35 + .65 * sm(ax, .0005, .006))
    if sex == "male":
        c = mix(c, lin((66, 52, 45)), jaw * (.10 + .16 * fine) * (1 - lip))
        c = mix(c, lin((40, 28, 23)), mus * (.12 + .30 * fine) * (1 - lip))
    if age:                                                   # ร่องอายุ
        q2 = np.c_[ax, z - nz] / k

        def line(P, w, a):
            nonlocal c
            d = np.full(len(p), 1.0)
            for u, v in zip(P, P[1:]):
                u, v = np.array(u), np.array(v)
                e = v - u
                t = np.clip(((q2 - u) @ e) / (e @ e), 0, 1)
                d = np.minimum(d, np.linalg.norm(q2 - u - e * t[:, None], axis=1))
            c = mix(c, lin((96, 56, 40)), a * np.exp(-(d / w) ** 2) * front)
        line([(.017, .004), (.027, -.018), (.034, -.046), (.034, -.060)], .0022, .75)
        for h in (.062, .070, .079):
            line([(0, h + .001), (.020, h + .002), (.040, h - .003)], .0013, .55)
        for h in (.034, .029, .023):
            line([(.050, .028 + (h - .028) * .4), (.066, h + (h - .028) * 1.4)], .0012, .5)
        line([(.018, .019), (.032, .013), (.046, .018)], .0018, .55)
        line([(.004, .046), (.0045, .058)], .0013, .5)
        c = mix(c, dark, .22 * sm(n3, .5, .8))
    if beard:
        chin = np.exp(-((z - (nz - .080 * k)) / .016) ** 2) * sm(-ax, -.038, -.014) * front + jaw * .30
        c = mix(c, lin((18, 13, 11)), np.clip((mus * 1.5 + chin) * (.55 + .6 * fine), 0, .96) * (1 - lip))
    if tattoo:                                                # ยันต์ออกแบบเอง: วงซ้อน ตาราง และเปลวรอบอกกับหลัง
        ink = np.zeros(len(p))
        ch = J["chest"][2]
        L = lambda d, w: sm(-np.abs(d), -w, -w * .45)
        for yy, cz, R in ((-1, ch + .085, .052), (1, ch + .06, .085)):
            f = (y * yy > .0)
            dx, dz = x, z - cz
            r = np.hypot(dx, dz)
            a = np.arctan2(dx, dz)
            for q in (1, .82, .55):
                ink = np.maximum(ink, L(r - R * q, .0017) * f)
            fl = R * (1.10 + .16 * np.abs(((a / (2 * np.pi) * 16) % 1) * 2 - 1))
            ink = np.maximum(ink, L(r - fl, .0016) * f)
            sq = np.maximum(np.abs(dx), np.abs(dz))
            for q in (.50, .17):
                ink = np.maximum(ink, L(sq - R * q * .72, .0015) * f * (r < R * .56))
            for q in (dx, dz):
                ink = np.maximum(ink, L(np.abs(q) - R * .12, .0012) * f * (sq < R * .36))
            for i in range(7):
                zz = cz - R * 1.45 - i * .013
                w = .075 - .006 * i
                gl = vnoise(np.c_[np.floor(x / .0062), np.floor(z / .013), y * 0] * 1.0, 3.7)
                ink = np.maximum(ink, L(z - zz - .0028 * np.sin(x * 520 + i), .0014) * f * (ax < w) * (gl > .32))
        for q, s in (("L", 1), ("R", -1)):
            A, B = np.array(J["arm" + q]), np.array(J["fore" + q])
            d = (B - A) / np.linalg.norm(B - A)
            t = (p - A) @ d
            near = np.linalg.norm((p - A) - np.outer(t, d), axis=1) < .07
            th = np.arctan2(x - A[0] - t * d[0], y - A[1] - t * d[1])
            for t0 in (.10, .118, .165, .183):
                ink = np.maximum(ink, L(t - t0, .0017) * near)
            ink = np.maximum(ink, L(t - .1415 - .0135 * (np.abs(((th / (2 * np.pi) * 10) % 1) * 2 - 1) * 2 - 1), .0016) * near)
        c = mix(c, lin((36, 40, 46)), np.clip(ink * (.62 + .3 * n2), 0, .85))
    c = np.clip(c, 0, 1)
    s = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    out = np.zeros((*mask.shape, 3), np.float32)
    out[mask] = s
    out[~mask] = s.mean(0)
    return out, H
