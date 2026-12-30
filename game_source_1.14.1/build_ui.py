"""วาดภาพส่วนติดต่อผู้เล่น: แผนที่โลก ไอคอนของ และลายกระหนกทอง (ใช้ภาพโมเดลจาก ui_bake.mjs)"""
import math, random, sys, json
import numpy as np, cv2, cairocffi as cairo
from PIL import Image
OUT = sys.argv[1]; U = '/tmp/ui/'; what = sys.argv[2] if len(sys.argv) > 2 else 'all'

def surf(w, h): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); return s, cairo.Context(s)
def arr(s):  # BGRA premult → RGBA float
    a = np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4).copy(); r = a[..., [2, 1, 0, 3]].astype(np.float32); k = np.maximum(r[..., 3:4], 1) / 255; r[..., :3] /= k; return np.clip(r, 0, 255)
def hexc(h, a=1): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)
def fbm(w, h, base, seed, oct=5):
    R = np.random.RandomState(seed); o = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for k in range(oct):
        n = base * 2 ** k; g = R.rand(max(2, int(n * h / w)) + 1, n + 1).astype(np.float32); o += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp; tot += amp; amp *= .55
    return o / tot

# ---------- ลายกระหนก ----------
def flame(c, x, y, a, L, w, curl, fill=True):
    """ใบกระหนก: โคนป่อง ปลายสะบัด"""
    c.save(); c.translate(x, y); c.rotate(a); s = 1 if curl > 0 else -1; k = abs(curl)
    c.move_to(0, 0); c.curve_to(L * .10, -w * 1.05 * s, L * .52, -w * 1.15 * s, L * .80, -w * .30 * s + 0); c.curve_to(L * .93, w * .1 * s, L * 1.02, w * (.2 + k * .6) * s, L * .98, w * (.75 + k) * s)
    c.curve_to(L * .92, w * (.45 + k * .3) * s, L * .78, w * .50 * s, L * .58, w * .55 * s); c.curve_to(L * .34, w * .62 * s, L * .10, w * .5 * s, 0, 0); c.close_path()
    if L > 30: c.new_sub_path(); c.move_to(L * .16, -w * .14 * s); c.curve_to(L * .40, -w * .42 * s, L * .62, -w * .34 * s, L * .82, w * .14 * s); c.curve_to(L * .62, -w * .18 * s, L * .40, -w * .24 * s, L * .16, -w * .14 * s); c.close_path(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.restore()
def spiral(x, y, a, r, turns, s=1, n=60):
    P = []; 
    for i in range(n + 1): t = i / n; rr = r * (1 - t) ** .9 + r * .10; th = a + s * t * turns * math.tau; P.append((x + rr * math.cos(th), y + rr * math.sin(th)))
    return P
def vine(c, P, w0, w1, leaves, rnd, lw=1):
    for t, side, ln, wd, cu in leaves:
        i = int(t * (len(P) - 2)); x, y = P[i]; x2, y2 = P[i + 1]; a = math.atan2(y2 - y, x2 - x); flame(c, x, y, a + side * .75, ln, wd, -side * cu); c.fill()
    leaves = []
    """ก้านเรียวตามเส้น P แตกใบสองข้าง"""
    n = len(P); L = []; R = []
    for i, (x, y) in enumerate(P):
        x2, y2 = P[min(n - 1, i + 1)]; x1, y1 = P[max(0, i - 1)]; a = math.atan2(y2 - y1, x2 - x1); w = (w0 + (w1 - w0) * i / (n - 1)) / 2; L.append((x + math.sin(a) * w, y - math.cos(a) * w)); R.append((x - math.sin(a) * w, y + math.cos(a) * w))
    c.move_to(*L[0]); [c.line_to(*p) for p in L[1:]]; [c.line_to(*p) for p in R[::-1]]; c.close_path()
    for t, side, ln, wd, cu in leaves:
        i = int(t * (n - 2)); x, y = P[i]; x2, y2 = P[i + 1]; a = math.atan2(y2 - y, x2 - x); flame(c, x, y, a + side * .75, ln, wd, -side * cu)
def rosette(c, x, y, r, n=8):
    for ring, (rr, m, off) in enumerate([(r, n, 0), (r * .72, n, .5), (r * .42, n, 0)]):
        for k in range(m):
            a = (k + off) / m * math.tau; c.save(); c.translate(x, y); c.rotate(a); L = rr; w = rr * .36
            c.move_to(0, 0); c.curve_to(L * .35, -w * 1.2, L * .75, -w * .9, L, 0); c.curve_to(L * .75, w * .9, L * .35, w * 1.2, 0, 0); c.close_path(); c.restore()
        yield ring
def gold(paint, w, h, seed=1, tone=((92, 62, 22), (190, 146, 66), (246, 216, 142)), layers=False):
    """ลงทองให้ลาย: นูนจากระยะขอบ มีคราบเก่า"""
    s, c = surf(w, h); acc = np.zeros((h, w), np.float32); al = np.zeros((h, w), np.float32)
    for part in paint:
        s, c = surf(w, h); c.set_source_rgba(1, 1, 1, 1); part(c); a = arr(s)[..., 3] / 255; d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5); m = np.clip(d / 5.5, 0, 1); g = cv2.GaussianBlur(m, (0, 0), 1.1); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3); l = .46 - .55 * (gx + gy) + .16 * m
        ed = np.clip(1 - d / 1.8, 0, 1); l = l * (1 - .55 * ed); acc = acc * (1 - a) + l * a; al = al * (1 - a) + a
    n = fbm(w, h, 26, seed); v = np.clip(acc + (n - .5) * .55, 0, 1)[..., None]; t = [np.array(q, np.float32) for q in tone]; rgb = np.where(v < .5, t[0] + (t[1] - t[0]) * v * 2, t[1] + (t[2] - t[1]) * (v * 2 - 1))
    wear = np.clip(.62 + (fbm(w, h, 34, seed + 5, 5) - .36) * 3.2, .62, 1); rgb = rgb * wear[..., None]; return np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8)
def save(a, name, q=86): Image.fromarray(a).save(f'{OUT}/{name}.webp', quality=q, method=6, alpha_quality=88)

def corner():
    N = 560; rnd = random.Random(3); parts = []
    def bars(c):
        for o, w in ((10, 4), (20, 1.6)): c.rectangle(o, o, N - o, w); c.fill(); c.rectangle(o, o, w, N - o); c.fill()
    parts.append(bars)
    def arm(flip):
        def f(c):
            if flip: c.transform(cairo.Matrix(0, 1, 1, 0, 0, 0))
            P = [(70 + t * 330, 66 + math.sin(t * math.pi * 1.55) * 40 * (1 - t * .3) - t * 18) for t in np.linspace(0, 1, 60)]
            vine(c, P, 15, 3, [(.12, -1, 58, 17, .7), (.18, 1, 74, 21, .8), (.34, -1, 50, 15, .8), (.40, 1, 66, 19, .8), (.55, -1, 46, 13, .8), (.62, 1, 52, 15, .8), (.76, -1, 34, 10, .8), (.82, 1, 38, 11, .8)], rnd); flame(c, *P[-1], -.12, 62, 13, .9); c.fill()
            S = spiral(176, 118, math.pi * 1.45, 38, 1.15); vine(c, S, 9, 3, [(.05, -1, 34, 11, .8), (.26, -1, 36, 12, .8), (.5, -1, 30, 10, .8)], rnd); c.fill(); c.arc(*S[-1], 6, 0, 7); c.fill()
            S = spiral(292, 72, math.pi * .6, 24, 1.05, -1); vine(c, S, 7, 2.4, [(.1, 1, 24, 8, .8), (.4, 1, 24, 8, .8)], rnd); c.fill()
        return f
    parts += [arm(0), arm(1)]
    def diag(c):
        for a, L, w in ((.785, 118, 30), (.45, 96, 22), (1.12, 96, 22)): flame(c, 74, 74, a, L, w, .5 if a <= .785 else -.5); c.fill()
    parts.append(diag)
    for r, m, off in ((58, 8, 0), (42, 8, .5), (25, 8, 0)):
        def ring(c, r=r, m=m, off=off):
            for k in range(m):
                a = (k + off) / m * math.tau; c.save(); c.translate(64, 64); c.rotate(a); w = r * .40; c.move_to(r * .1, 0); c.curve_to(r * .35, -w * 1.15, r * .75, -w * .95, r, 0); c.curve_to(r * .75, w * .95, r * .35, w * 1.15, r * .1, 0); c.close_path(); c.restore(); c.fill()
        parts.append(ring)
    parts.append(lambda c: (c.arc(64, 64, 9, 0, 7), c.fill())); save(gold(parts, N, N, 2), 'ui_corner')
def middle():
    W, H = 640, 190; parts = []
    def bar(c):
        for o, w in ((10, 4), (20, 1.6)): c.rectangle(0, o, W, w); c.fill()
    parts.append(bar)
    for s in (-1, 1):
        def f(c, s=s):
            c.translate(W / 2, 0); c.scale(s, 1); P = [(16 + t * 250, 44 + math.sin(t * 4.6) * 20 * (1 - t) - t * 20) for t in np.linspace(0, 1, 50)]; vine(c, P, 13, 2.5, [(.08, 1, 60, 18, .8), (.2, -1, 40, 12, .8), (.3, 1, 54, 16, .8), (.46, -1, 34, 10, .8), (.56, 1, 42, 12, .8), (.74, 1, 30, 9, .8)], None); flame(c, *P[-1], -.05, 46, 10, .8); c.fill()
        parts.append(f)
    for a, L, w, cu in ((math.pi / 2 - .85, 66, 17, -.5), (math.pi / 2 + .85, 66, 17, .5), (math.pi / 2 - .42, 88, 20, -.35), (math.pi / 2 + .42, 88, 20, .35)): parts.append(lambda c, a=a, L=L, w=w, cu=cu: (flame(c, W / 2, 30, a, L, w, cu), c.fill()))
    def bud(c): c.move_to(W / 2, 14); c.curve_to(W / 2 + 36, 48, W / 2 + 26, 84, W / 2, 136); c.curve_to(W / 2 - 26, 84, W / 2 - 36, 48, W / 2, 14); c.fill()
    parts.append(bud); parts.append(lambda c: (c.move_to(W / 2, 30), c.curve_to(W / 2 + 18, 54, W / 2 + 13, 74, W / 2, 104), c.curve_to(W / 2 - 13, 74, W / 2 - 18, 54, W / 2, 30), c.fill())); save(gold(parts, W, H, 4), 'ui_mid')
def bigvine():
    W, H = 620, 860; rnd = random.Random(8); parts = []
    def f(c):
        P = [(40 + 250 * t + math.sin(t * 5.4) * 90, H - 40 - t * (H - 120)) for t in np.linspace(0, 1, 120)]; L = [(t, s, rnd.uniform(90, 150) * (1 - t * .35), rnd.uniform(26, 38) * (1 - t * .3), .9) for t, s in zip(np.linspace(.04, .96, 17), [1, -1] * 9)]; vine(c, P, 13, 4, L, rnd); c.fill()
    parts.append(f)
    PP = [(40 + 250 * t + math.sin(t * 5.4) * 90, H - 40 - t * (H - 120)) for t in np.linspace(0, 1, 120)]
    for t0, r, s, a in ((.20, 88, -1, 2.7), (.42, 74, 1, .5), (.62, 84, -1, 2.9), (.84, 60, 1, .4)):
        px, py = PP[int(t0 * 119)]; x, y = px - r * 1.1 * math.cos(a), py - r * 1.1 * math.sin(a)
        def g(c, x=x, y=y, r=r, s=s, a=a): S = spiral(x, y, a, r, 1.2, s); vine(c, S, 11, 3, [(t, -s, r * .62 * (1 - t * .4), r * .2 * (1 - t * .4), .8) for t in (.04, .18, .32, .46, .62)], rnd); c.fill()
        parts.append(g)
        for q, m, off in ((r * .5, 7, 0), (r * .3, 7, .5)):
            def h(c, x=x, y=y, q=q, m=m, off=off):
                for k in range(m): a2 = (k + off) / m * math.tau; c.save(); c.translate(x, y); c.rotate(a2); w = q * .42; c.move_to(0, 0); c.curve_to(q * .35, -w, q * .75, -w, q, 0); c.curve_to(q * .75, w, q * .35, w, 0, 0); c.restore(); c.fill()
            parts.append(h)
    save(gold(parts, W, H, 9, ((38, 30, 18), (74, 58, 32), (112, 90, 52))), 'ui_vine', 78)
def medal():
    N = 320; c0 = N / 2; parts = [lambda c: (c.arc(c0, c0, 146, 0, 7), c.arc_negative(c0, c0, 137, 7, 0), c.fill()), lambda c: (c.arc(c0, c0, 128, 0, 7), c.arc_negative(c0, c0, 125, 7, 0), c.fill())]
    for r, m, off, wd in ((108, 8, 0, .40), (86, 8, .5, .42), (58, 8, 0, .42), (36, 8, .5, .46)):
        def ring(c, r=r, m=m, off=off, wd=wd):
            for k in range(m): a = (k + off) / m * math.tau; c.save(); c.translate(c0, c0); c.rotate(a); w = r * wd; c.move_to(r * .1, 0); c.curve_to(r * .4, -w * .9, r * .74, -w * 1.05, r, 0); c.curve_to(r * .74, w * 1.05, r * .4, w * .9, r * .1, 0); c.close_path(); c.restore(); c.fill()
        parts.append(ring)
    parts.append(lambda c: (c.arc(c0, c0, 13, 0, 7), c.fill()))
    for k in range(4):
        def tip(c, k=k): c.translate(c0, c0); c.rotate(k * math.pi / 2); c.move_to(143, -13); c.line_to(159, 0); c.line_to(143, 13); c.fill()
        parts.append(tip)
    g = gold(parts, N, N, 6); s, c = surf(N, N); c.arc(c0, c0, 142, 0, 7); p = cairo.RadialGradient(c0, c0, 10, c0, c0, 142); p.add_color_stop_rgba(0, .12, .12, .13, 1); p.add_color_stop_rgba(1, .035, .04, .055, 1); c.set_source(p); c.fill(); b = arr(s); a = g[..., 3:4] / 255.; o = np.dstack([b[..., :3] * (1 - a) + g[..., :3] * a, np.maximum(b[..., 3], g[..., 3])]); save(o.astype(np.uint8), 'ui_medal')
def ring():
    N = 460; c0 = N / 2; parts = [lambda c: (c.arc(c0, c0, 207, 0, 7), c.arc_negative(c0, c0, 194, 7, 0), c.fill()), lambda c: (c.arc(c0, c0, 187, 0, 7), c.arc_negative(c0, c0, 181, 7, 0), c.fill())]
    def ticks(c):
        for k in range(72): a = k / 72 * math.tau; L = 8 if k % 6 else 15; c.save(); c.translate(c0, c0); c.rotate(a); c.rectangle(207, -1.8, L, 3.6); c.fill(); c.restore()
    parts.append(ticks)
    for k in range(8):
        def tip(c, k=k): b = k % 2 == 0; c.translate(c0, c0); c.rotate(k * math.pi / 4); c.move_to(174 if b else 188, 0); c.line_to(203, -21 if b else -11); c.line_to(229 if b else 221, 0); c.line_to(203, 21 if b else 11); c.fill()
        parts.append(tip)
    save(gold(parts, N, N, 7), 'ui_ring')

# ---------- ชื่อเกม ----------
def logo():
    from PIL import ImageFont, ImageDraw
    N, M = 1000, 560; parts = []
    def text(t, size, y, sp, w=700):
        F = ImageFont.truetype(f'/tmp/cz/c{w}.ttf', size); ws = [F.getlength(ch) for ch in t]; kern = [F.getlength(t[i:i + 2]) - ws[i] - ws[i + 1] for i in range(len(t) - 1)] + [0]; tot = sum(ws) + sum(kern) + sp * (len(t) - 1); im = Image.new('L', (N, M)); d = ImageDraw.Draw(im); x = (N - tot) / 2
        for ch, q, k in zip(t, ws, kern): d.text((x, y), ch, font=F, fill=255, anchor='ls'); x += q + k + sp
        return np.asarray(im).astype(np.float32) / 255
    masks = [text('SAKDINA', 184, 184, 6), text('RISE OF', 52, 278, 8, 600), text('AYUTTHAYA', 112, 398, 9)]
    def lines(c):
        for s in (-1, 1):
            c.save(); c.translate(N / 2, 0); c.scale(s, 1); c.move_to(150, 260); c.line_to(164, 255); c.line_to(400, 259); c.line_to(400, 261); c.line_to(164, 265); c.close_path(); c.fill(); c.move_to(196, 466); c.line_to(430, 469); c.line_to(430, 471); c.line_to(196, 474); c.close_path(); c.fill(); c.restore()
    parts.append(lines)
    for s in (-1, 1):
        def f(c, s=s): c.translate(N / 2, 0); c.scale(s, 1); P = [(20 + t * 160, 474 - math.sin(t * 3.6) * 20) for t in np.linspace(0, 1, 40)]; vine(c, P, 9, 3, [(.06, 1, 48, 15, .8), (.2, -1, 38, 12, .8), (.38, 1, 42, 13, .8), (.56, -1, 30, 9, .8), (.7, 1, 30, 9, .8)], None); c.fill()
        parts.append(f)
    for a, L, w, cu in ((math.pi / 2 - .5, 58, 15, -.4), (math.pi / 2 + .5, 58, 15, .4), (math.pi / 2, 78, 17, .1)): parts.append(lambda c, a=a, L=L, w=w, cu=cu: (flame(c, N / 2, 462, a, L, w, cu), c.fill()))
    o = gold(parts, N, M, 12).astype(np.float32)
    for a in masks:
        n = fbm(N, M, 40, 5); ys = np.where(a.max(1) > .5)[0]; y0, y1 = ys[0], ys[-1]; t = np.clip((np.arange(M) - y0) / (y1 - y0), 0, 1)[:, None]; d = cv2.distanceTransform((a > .5).astype(np.uint8), cv2.DIST_L2, 5); m = cv2.GaussianBlur(np.clip(d / 5, 0, 1), (0, 0), 1); gx = cv2.Sobel(m, cv2.CV_32F, 1, 0); gy = cv2.Sobel(m, cv2.CV_32F, 0, 1); v = np.clip(.84 - .52 * t - .34 * (gx + gy) + (n - .5) * .5, 0, 1)[..., None]; A, B, C2 = (np.array(q, np.float32) for q in ((112, 74, 26), (206, 158, 78), (255, 232, 170))); rgb = np.where(v < .5, A + (B - A) * v * 2, B + (C2 - B) * (v * 2 - 1)); k = a[..., None]; o[..., :3] = o[..., :3] * (1 - k) + rgb * k; o[..., 3] = np.maximum(o[..., 3], a * 255)
    save(o.clip(0, 255).astype(np.uint8), 'ui_logo')
def loadpic():
    """ภาพหน้าโหลด: ฉากจริงในเกมยามค่ำ ย้อมสีแล้วเติมหมอกกับแสงตะเกียง"""
    im = np.asarray(Image.open('/tmp/ui/shot.png').convert('RGB').resize((1920, 1080), Image.LANCZOS)).astype(np.float32) / 255; h, w = im.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); l = im.mean(-1, keepdims=True); green = np.clip(im[..., 1:2] - np.maximum(im[..., 0:1], im[..., 2:3]), 0, 1); im = im * (1 - green * 2.4).clip(.2, 1); im = im * .72 + l * .28
    t = np.clip(yy / (h * .60), 0, 1)[..., None]; tint = np.array((.34, .44, .74)) * (1 - t) + np.array((.86, .60, .50)) * t; water = np.clip((yy - h * .62) / (h * .3), 0, 1)[..., None]; tint = tint * (1 - water) + np.array((.42, .50, .70)) * water; im = im ** 1.22 * tint * 1.16
    gl = np.exp(-(((xx - w * .37) / (w * .30)) ** 2 + ((yy - h * .56) / (h * .16)) ** 2))[..., None]; im += gl * np.array((.42, .21, .08)) * .8
    n = fbm(w, h, 6, 3)[..., None]; fog = np.exp(-((yy - h * .665) / (h * .055)) ** 2)[..., None] * np.clip((n - .28) * 2.4, 0, 1) * .55; im = im * (1 - fog) + np.array((.55, .48, .52)) * fog
    s = 1920 / 1536
    for x, y, r, k in LAMPS: d = np.hypot(xx - x * s, yy - y * s); e = (np.exp(-(d / (r * 1.1)) ** 2) * 1.5 + np.exp(-(d / (r * 6)) ** 1.2) * .5)[..., None] * k; im += e * np.array((1.0, .62, .22)); q = np.exp(-((xx - x * s) / (r * 1.6)) ** 2) * np.exp(-np.clip((yy - y * s - 60), 0, None) / 90) * (yy > h * .70); im += q[..., None] * np.array((.75, .40, .12)) * k * .35 * (.4 + n)
    rnd = random.Random(4); sp = np.zeros((h, w), np.float32)
    for _ in range(70): cv2.circle(sp, (rnd.randrange(w), int(h * rnd.uniform(.5, .97))), rnd.choice((1, 1, 2)), rnd.uniform(.4, 1), -1, cv2.LINE_AA)
    sp = sp + cv2.GaussianBlur(sp, (0, 0), 4) * 3; im += sp[..., None] * np.array((1, .66, .3)); v = np.hypot((xx - w / 2) / (w * .62), (yy - h / 2) / (h * .66)); im *= (1 - .55 * np.clip(v - .45, 0, 1))[..., None]; Image.fromarray((im.clip(0, 1) * 255).astype(np.uint8)).save(f'{OUT}/ui_load.webp', quality=84, method=6)
LAMPS = [(712, 672, 9, 1.0), (104, 566, 6, .8), (150, 540, 5, .5), (271, 556, 5, .7), (545, 556, 5, .7), (710, 573, 5, .7), (842, 528, 6, .9), (1362, 535, 6, .7), (1422, 535, 6, .7), (60, 566, 4, .5)]
# ---------- ไอคอนของ ----------
def jar():
    """โถเบญจรงค์ใส่ยา"""
    N = 384; s, c = surf(N, N); body = lambda: (c.new_path(), c.move_to(150, 128), c.curve_to(150, 150, 84, 168, 84, 232), c.curve_to(84, 290, 128, 320, 138, 336), c.line_to(246, 336), c.curve_to(256, 320, 300, 290, 300, 232), c.curve_to(300, 168, 234, 150, 234, 128), c.close_path())
    p = cairo.LinearGradient(84, 0, 300, 0); [p.add_color_stop_rgba(t, *hexc(h)) for t, h in ((0, '#6d6a62'), (.3, '#f7f1e2'), (.55, '#d9cfb8'), (1, '#4f4a42'))]; body(); c.set_source(p); c.fill(); body(); c.save(); c.clip(); c.set_line_width(7)
    for y, h in ((176, '#1d3f7a'), (292, '#1d3f7a')): c.set_source_rgba(*hexc(h, .85)); c.move_to(80, y); c.curve_to(140, y + 16, 244, y + 16, 304, y); c.stroke()
    for k in range(7):
        x = 104 + k * 29.5
        for r, h in ((15, '#a5342a'), (10, '#e2b458'), (5, '#2c6a4c')):
            c.set_source_rgba(*hexc(h, .92))
            for q in range(4): c.save(); c.translate(x, 238 + 8 * math.sin(k / 6 * math.pi)); c.rotate(q * math.pi / 4); c.scale(1, .34); c.arc(0, 0, r, 0, 7); c.restore(); c.fill()
    c.restore()
    for (x, y, w, h) in ((140, 116, 104, 16), (132, 334, 120, 14)): p = cairo.LinearGradient(x, 0, x + w, 0); [p.add_color_stop_rgba(t, *hexc(q)) for t, q in ((0, '#6a4a16'), (.35, '#ffe6a0'), (1, '#7a5520'))]; c.set_source(p); c.rectangle(x, y, w, h); c.fill()
    p = cairo.LinearGradient(140, 0, 244, 0); [p.add_color_stop_rgba(t, *hexc(q)) for t, q in ((0, '#6d6a62'), (.35, '#fffaf0'), (1, '#5a554c'))]; c.set_source(p); c.move_to(142, 116); c.curve_to(146, 78, 238, 78, 242, 116); c.close_path(); c.fill(); p = cairo.RadialGradient(186, 62, 2, 192, 70, 20); p.add_color_stop_rgba(0, *hexc('#ffeeb8')); p.add_color_stop_rgba(1, *hexc('#8a6220')); c.set_source(p); c.arc(192, 70, 16, 0, 7); c.fill(); Image.fromarray(arr(s).astype(np.uint8)).save(U + 'i_potion.png')
def icons():
    jar()
    C = 144; names = [f'{s}{t}' for s in ('dual', 'spear', 'bow', 'musket', 'shaman', 'head', 'torso', 'shoulder', 'arms', 'waist', 'legs', 'feet') for t in range(8)] + ['potion', 'herb', 'coin']; cols = 11; rows = math.ceil(len(names) / cols); A = Image.new('RGBA', (cols * C, rows * C)); ix = {}
    for i, n in enumerate(names):
        try: im = Image.open(f'{U}i_{n}.png').convert('RGBA')
        except FileNotFoundError: continue
        if n[:-1] in ('shoulder', 'arms') and (n[-1] == '0' or n == 'shoulder1') or n == 'feet0': continue
        a = np.asarray(im).astype(np.float32); W = im.width
        if n[:-1] in ('arms', 'shoulder'): im = im.crop((0, 0, W // 2, W))
        if n[:-1] in ('spear',): im = im.crop((int(W * .52), 0, W, int(W * .48)))
        if n[:-1] in ('shaman',): im = im.crop((int(W * .45), 0, W, int(W * .55)))
        bb = im.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox(); im = im.crop(bb)
        if n[:-1] in ('arms',): im = im.rotate(-24, expand=True, resample=Image.BICUBIC); im = im.crop(im.getbbox())
        k = (C - 22) / max(im.size); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS); a = np.asarray(im).astype(np.float32); rgb = a[..., :3] / 255; rgb = np.clip(rgb * 1.28, 0, 1) ** .86; a[..., :3] = rgb * 255; im = Image.fromarray(a.astype(np.uint8))
        cell = Image.new('RGBA', (C, C)); m = Image.new('L', (C, C)); ox, oy = (C - im.width) // 2, (C - im.height) // 2; m.paste(im.getchannel('A'), (ox, oy)); ma = np.asarray(m); sh = cv2.GaussianBlur(np.roll(ma, (5, 3), (0, 1)), (0, 0), 4); ol = cv2.dilate(ma, np.ones((3, 3), np.uint8)); base = np.zeros((C, C, 4), np.uint8); base[..., 3] = np.maximum(sh * .7, ol * .85).astype(np.uint8); cell = Image.fromarray(base); cell.alpha_composite(im, (ox, oy)); A.paste(cell, (i % cols * C, i // cols * C)); ix[n] = i
    save(np.asarray(A), 'ui_items', 84); json.dump(ix, open('/tmp/ui/ix.json', 'w')); print('ไอคอน', len(ix), cols, rows)

# ---------- แผนที่ ----------
W, H = 2400, 1350
def blob(cx, cy, rx, ry, n, amp, seed, p=2.0):
    R = np.random.RandomState(seed); ph = R.rand(9) * 7; am = R.rand(9) * amp / (1 + np.arange(9) * .55); P = []
    for i in range(n):
        a = i / n * math.tau; k = 1 + sum(am[j] * math.sin((j + 2) * a + ph[j]) for j in range(9)); ca, sa = math.cos(a), math.sin(a); e = (abs(ca) ** p + abs(sa) ** p) ** (-1 / p); P.append((cx + rx * k * ca * e, cy + ry * k * sa * e))
    return P
def rag(P, amp, seed):
    """ขอบแผ่นดินหยัก"""
    R = np.random.RandomState(seed); n = len(P); o = np.zeros(n)
    for k in range(1, 6): m = 7 * 2 ** k; v = R.rand(m) - .5; o += np.interp(np.arange(n) / n * m, np.arange(m + 1), np.r_[v, v[:1]]) * amp * 2.4 / k ** .9
    cx, cy = 1200, 676; return [(cx + (x - cx) * (1 + q / math.hypot(x - cx, y - cy)), cy + (y - cy) * (1 + q / math.hypot(x - cx, y - cy))) for (x, y), q in zip(P, o)]
def path(c, P, close=False):
    n = len(P); c.move_to(*P[0])
    for i in range(n if close else n - 1):
        g = (lambda k: P[k % n]) if close else (lambda k: P[min(max(k, 0), n - 1)]); p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2); c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    if close: c.close_path()
def world():
    rnd = random.Random(11); land = rag(blob(1200, 676, 1010, 612, 260, .055, 5, 2.45), 15, 8); isl = blob(1130, 640, 520, 262, 60, .035, 21, 2.7)
    # พื้นน้ำเงินเข้ม
    n1, n2 = fbm(W, H, 6, 1), fbm(W, H, 40, 2); sea = np.array((24, 38, 58), np.float32) * (.72 + n1[..., None] * .5 + (n2[..., None] - .5) * .3)
    # แผ่นดิน
    s, c = surf(W, H); path(c, land, True); c.set_source_rgba(1, 1, 1, 1); c.fill(); L = arr(s)[..., 3] / 255; d = cv2.distanceTransform((L > .5).astype(np.uint8), cv2.DIST_L2, 5)
    par = np.array((184, 156, 108), np.float32) * (.80 + (n1[..., None] - .5) * .55 + (n2[..., None] - .5) * .28 + .18 * np.clip(d[..., None] / 260, 0, 1)); g = np.clip((fbm(W, H, 9, 33) - .50) * 4, 0, 1)[..., None] * .34; par = par * (1 - g) + np.array((112, 118, 66), np.float32) * g
    sh = cv2.GaussianBlur(L, (0, 0), 16)[..., None]; im = sea * (1 - .55 * sh); im = im * (1 - L[..., None]) + par * L[..., None]
    def over(fn, clip=None):
        nonlocal im; s, c = surf(W, H); fn(c); a = arr(s); k = a[..., 3:4] / 255 * (1 if clip is None else clip[..., None]); im = im * (1 - k) + a[..., :3] * k; return a[..., 3] / 255
    # แม่น้ำ
    ringP = [(1130 + (x - 1130) * 1.17, 640 + (y - 640) * 1.30) for x, y in isl]; RV = [([(560, 430), (440, 330), (330, 170), (250, 30)], 62), ([(1560, 390), (1660, 260), (1780, 130), (1830, 20)], 60), ([(1730, 640), (1880, 690), (2060, 668), (2300, 720)], 46), ([(1270, 975), (1290, 1080), (1250, 1190), (1290, 1330)], 74), ([(620, 860), (520, 960), (400, 1010), (220, 1000)], 40), ([(560, 610), (430, 640), (300, 610), (150, 640)], 34), ([(1700, 860), (1800, 960), (1830, 1080), (1900, 1300)], 44)]
    def riv(ex, col):
        def f(c):
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*hexc(col)); path(c, ringP, True); c.set_line_width(92 + ex); c.stroke()
            for P, w in RV: path(c, P); c.set_line_width(w + ex); c.stroke()
        return f
    over(riv(13, '#4b3a22'), L); over(riv(7, '#d9c08a'), L); wm = over(riv(0, '#3d6877'), L); wd = cv2.distanceTransform((wm > .5).astype(np.uint8), cv2.DIST_L2, 5); wk = wm[..., None] * L[..., None]; wc = np.array((58, 101, 116), np.float32) * (.82 + n1[..., None] * .42) * (1.18 - .30 * np.clip(wd[..., None] / 34, 0, 1)); im = im * (1 - wk) + wc * wk
    def rip(c):
        c.set_source_rgba(.78, .88, .86, .34); c.set_line_width(1.5)
        for _ in range(1500):
            x, y = rnd.uniform(200, 2250), rnd.uniform(30, 1330)
            if wd[int(min(y, H - 1)), int(x)] < 9: continue
            q = rnd.uniform(7, 20); c.move_to(x - q, y); c.curve_to(x - q / 2, y - 3, x, y + 3, x + q, y); c.stroke()
    over(rip, L)
    # คลองกับถนนในเกาะ
    s, c = surf(W, H); path(c, isl, True); c.set_source_rgba(1, 1, 1, 1); c.fill(); I = arr(s)[..., 3] / 255; im = im * (1 - I[..., None] * .16) + np.array((214, 190, 142), np.float32) * I[..., None] * .16
    hx = [640, 730, 820, 1060, 1170, 1270, 1370, 1470, 1570]; hy = [440, 530, 640, 745, 840]
    def roads(c):
        for col, w in (('#6d5836', 15), ('#d6bf90', 11)):
            c.set_source_rgba(*hexc(col)); c.set_line_width(w)
            for x in hx: c.move_to(x, 330); c.line_to(x + 6, 950); c.stroke()
            for y in hy: c.move_to(560, y); c.line_to(1720, y + 6); c.stroke()
        for x in (930, 1420):
            for col, w in (('#4b3a22', 25), ('#d9c08a', 20), ('#426f7c', 15)): c.set_source_rgba(*hexc(col)); c.set_line_width(w); c.move_to(x, 330); c.curve_to(x + 10, 500, x - 10, 760, x + 4, 960); c.stroke()
        for x in (930, 1420):
            for y in hy: c.set_source_rgba(*hexc('#6d5836')); c.set_line_width(15); c.move_to(x - 17, y + 3); c.line_to(x + 17, y + 3); c.stroke(); c.set_source_rgba(*hexc('#c9a878')); c.set_line_width(10); c.move_to(x - 17, y + 3); c.line_to(x + 17, y + 3); c.stroke()
    over(roads, I)
    # ทางนอกเมือง นา
    def paths(c):
        for col, w in (('#6d583699', 9), ('#cdb486', 6)):
            c.set_source_rgba(*hexc(col[:7], .6)); c.set_line_width(w)
            for P in ([(1700, 560), (1900, 520), (2100, 440), (2190, 420)], [(1900, 520), (1960, 380), (1880, 220)], [(540, 640), (430, 720), (380, 860), (470, 1010)], [(480, 600), (520, 420), (600, 300)], [(1200, 960), (1180, 1080), (1000, 1200)], [(1660, 940), (1800, 1000), (2000, 980)], [(1500, 330), (1540, 220), (1440, 120)]): path(c, P); c.stroke()
    over(paths, L * (1 - wm))
    items = []; occ = []
    def spr(n, x, y, sz, flip=0, tone=.30): items.append((y, 's', n, x, y, sz, flip, tone))
    def free(x, y, r, water=False):
        if not (0 <= int(y) < H and 0 <= int(x) < W) or d[int(y), int(x)] < 26 + r * .4: return False
        q = wd[int(y), int(x)] > 0 or wm[int(min(H - 1, y + r * .3)), int(x)] > .3 or wm[int(max(0, y - r * .5)), int(x)] > .3
        return q == water and all((x - a) ** 2 + (y - b) ** 2 > (r + e) ** 2 * .72 for a, b, e in occ)
    def put(n, x, y, sz, r=None, flip=0, tone=.30): spr(n, x, y, sz, flip, tone); occ.append((x, y - sz * .12, r or sz * .42))
    # สถานที่หลัก
    put('kprasat', 1000, 690, 250, 118, 0, .12); put('kchedi', 880, 560, 130, 50, 0, .15); put('kwihan', 1085, 565, 120, 52, 0, .15); put('palace', 760, 500, 170, 78, 0, .14); put('viharn', 742, 610, 96, 42, 1, .2)
    put('prang', 1330, 560, 190, 72, 0, .14); put('chedi', 1240, 520, 100, 42, 0, .15); put('chedi', 1500, 545, 120, 50, 0, .15); put('viharn', 1320, 745, 120, 54, 0, .2); put('sala', 1215, 770, 84, 36, 1, .2); put('prasat', 1520, 730, 128, 56, 1, .18); put('chedi', 700, 740, 110, 46, 0, .15); put('stable', 820, 790, 100, 42, 0, .2); put('chedir', 1180, 640, 90, 38, 0, .2)
    for n, x, y, z, f in (('prangr', 610, 262, 190, 0), ('chedir', 505, 300, 120, 0), ('chedir', 700, 215, 96, 1), ('tent', 470, 560, 92, 0), ('tent', 400, 520, 80, 1), ('kingtent', 430, 640, 120, 0), ('tower', 352, 590, 92, 0), ('elephant', 450, 872, 150, 0), ('elephant', 330, 850, 130, 1), ('horse', 395, 930, 70, 1), ('horse', 520, 915, 66, 0),
        ('kingtent', 640, 1110, 150, 0), ('tent', 540, 1080, 88, 1), ('tent', 745, 1095, 88, 0), ('tent', 590, 1160, 80, 0), ('tower', 500, 1130, 100, 0), ('tower', 770, 1150, 96, 1), ('elephant', 850, 1120, 92, 1),
        ('dmanor', 1400, 1190, 138, 0), ('dplaster', 1518, 1160, 138, 0), ('dthai', 1450, 1252, 86, 0), ('dhut', 1350, 1246, 58, 0), ('dhut', 1558, 1226, 58, 1), ('vship', 1318, 1160, 104, 0), ('jmansion', 1130, 1110, 150, 0), ('jhall', 1020, 1080, 120, 0), ('jhouse', 1010, 1165, 92, 0), ('jhouse', 1110, 1190, 92, 1), ('jshrine', 930, 1130, 92, 0), ('jtorii', 1195, 1165, 70, 0),
        ('karst1', 2075, 960, 190, 0), ('karst2', 2010, 1040, 200, 0), ('karst1', 2130, 1060, 150, 1), ('karst2', 1950, 960, 120, 1), ('tower', 1530, 160, 110, 0), ('hut', 1460, 170, 84, 0), ('hut', 1590, 190, 84, 1), ('tent', 1520, 215, 70, 0), ('stall0', 1660, 1010, 78, 0), ('stall0', 1590, 1040, 74, 1), ('house', 1700, 1080, 104, 0), ('house', 1610, 1110, 100, 1), ('house', 1520, 1080, 96, 0), ('house', 1900, 580, 116, 0), ('house', 2000, 560, 104, 1), ('hut', 1950, 640, 92, 0), ('hut', 2060, 610, 88, 1), ('house', 1830, 480, 100, 0)): put(n, x, y, z, None, f, .2)
    # ป่า
    for _ in range(900):
        x, y = rnd.gauss(1990, 120), rnd.gauss(300, 90); r = rnd.uniform(15, 25)
        if free(x, y, r * .62): occ.append((x, y, r * .62)); items.append((y, 't', x, y, r))
    for _ in range(420):
        x, y = rnd.gauss(1520, 150), rnd.gauss(150, 60); r = rnd.uniform(14, 22)
        if free(x, y, r * .75): occ.append((x, y, r * .75)); items.append((y, 't', x, y, r))
    for _ in range(300):
        x, y = rnd.gauss(600, 120), rnd.gauss(230, 80); r = rnd.uniform(14, 23)
        if free(x, y, r * .8): occ.append((x, y, r * .8)); items.append((y, 't', x, y, r))
    # นา
    fields = [(300, 440, 4, 3), (780, 250, 4, 2), (1010, 170, 4, 3), (1860, 800, 4, 3), (2060, 780, 3, 3), (860, 1220, 5, 2), (330, 1000, 3, 2), (1400, 1210, 4, 2), (1230, 250, 3, 2)]
    def paddies(c):
        for x, y, a, b in fields:
            for i in range(a):
                for j in range(b):
                    X, Y = x + i * 46 - j * 14, y + j * 33 + i * 5
                    if not free(X, Y, 14): continue
                    occ.append((X, Y, 25)); c.move_to(X - 18, Y - 15); c.line_to(X + 24, Y - 11); c.line_to(X + 17, Y + 16); c.line_to(X - 25, Y + 12); c.close_path(); k = rnd.random() * .14; c.set_source_rgba(.50 + k, .53 + k, .27 + k * .5, .95); c.fill_preserve(); c.set_source_rgba(*hexc('#5a4a26')); c.set_line_width(2.2); c.stroke(); c.set_source_rgba(.33, .38, .16, .75); c.set_line_width(1.2)
                    for q in range(5): u = -13 + q * 6.4; c.move_to(X - 19 + q * .4, Y + u + 1); c.line_to(X + 18, Y + u + 4); c.stroke()
    over(paddies)
    # บ้านในเกาะ
    I2 = cv2.erode((I > .5).astype(np.uint8), np.ones((61, 61), np.uint8)); road = np.zeros((H, W), np.uint8)
    for x in hx + [930, 1420]: cv2.line(road, (x, 330), (x + 6, 950), 1, 17 if x not in (930, 1420) else 30)
    for y in hy: cv2.line(road, (560, y), (1720, y + 6), 1, 17)
    for y in range(400, 900, 21):
        for x in range(620, 1680, 27):
            X, Y = x + rnd.uniform(-5, 5), y + rnd.uniform(-4, 4)
            if not I2[int(Y), int(X)] or road[int(Y), int(X)] or road[int(Y) + 6, int(X)] or any((X - a) ** 2 + (Y - b) ** 2 > 0 and (X - a) ** 2 + (Y - b) ** 2 < (e + 13) ** 2 * .78 for a, b, e in occ): continue
            occ.append((X, Y, 11)); (items.append((Y, 't', X, Y, rnd.uniform(10, 14))) if rnd.random() < .26 else spr(rnd.choice(['house', 'house', 'hut', 'pavilion']), X, Y + 9, rnd.uniform(38, 46), rnd.random() < .5, .28))
    # หมู่บ้านริมน้ำรอบนอก
    for _ in range(2600):
        x, y = rnd.uniform(240, 2170), rnd.uniform(100, 1290); q = cv2.pointPolygonTest(np.array(ringP, np.float32), (x, y), True)
        if q > 0 or not (-150 < q < -52 or rnd.random() < .06): continue
        if free(x, y, 24): z = rnd.uniform(50, 66); spr(rnd.choice(['house', 'hut', 'hut']), x, y + 14, z, rnd.random() < .5, .28); occ.append((x, y, 22))
    for _ in range(3000):
        x, y = rnd.uniform(220, 2190), rnd.uniform(90, 1300)
        if I[int(y), int(x)] > .1 or not free(x, y, 17): continue
        if rnd.random() < .55: items.append((y, 'p', x, y, rnd.uniform(34, 50))); occ.append((x, y, 17 if rnd.random() < .5 else 30))
        else: r = rnd.uniform(12, 20); items.append((y, 't', x, y, r)); occ.append((x, y, r * 1.4))
        if len(items) > 1500: break
    # เรือ
    for n, x, y, z, f in (('bigjunk', 1010, 342, 118, 0), ('pjunk', 1500, 958, 128, 0), ('bigjunk', 1310, 1040, 108, 1), ('junk', 700, 905, 100, 0), ('vboat1', 545, 480, 58, 0), ('vboat2', 1705, 760, 58, 1), ('boat1', 1735, 540, 54, 0), ('vboat1', 1640, 400, 54, 0), ('boat1', 840, 950, 56, 1), ('vboat2', 1160, 320, 54, 1), ('boat1', 520, 780, 56, 0), ('vboat1', 1270, 1230, 56, 0), ('boat1', 1840, 1130, 50, 0), ('boat1', 1980, 690, 46, 1), ('vboat2', 420, 330, 50, 0)): spr(n, x, y + z * .3, z, f, .16)
    # กำแพงเมือง
    wall = [(1130 + (x - 1130) * .955, 640 + (y - 640) * .93) for x, y in isl]; m = len(wall)
    def wl(c, k, wid, col, dy=0): c.set_line_join(cairo.LINE_JOIN_ROUND); c.save(); c.translate(0, dy); path(c, wall, True); c.set_line_width(wid); c.set_source_rgba(*hexc(col)); c.stroke(); c.restore()
    cache = {}
    def sprite(n, sz, flip, tone):
        key = (n, round(sz), flip, tone)
        if key in cache: return cache[key]
        a = np.asarray(Image.open(f'{U}m_{n}.png').convert('RGBA').resize((round(sz * 2),) * 2, Image.LANCZOS)).astype(np.float32); rgb = np.clip(a[..., :3] / 255 * 1.22, 0, 1) ** .84; l = rgb.mean(-1, keepdims=True); sep = l * np.array((1.10, .93, .68)); rgb = rgb * (1 - tone) + sep * tone; rgb = np.floor(rgb * 9 + .5) / 9 * .45 + rgb * .55; A = a[..., 3] / 255; g = cv2.cvtColor((rgb * 255).clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY); e = np.abs(cv2.Laplacian(g, cv2.CV_32F, ksize=3)) / 255; rgb = rgb * (1 - np.clip(e * .9 - .12, 0, .62))[..., None]
        pad = 6; A = np.pad(A, pad); rgb = np.pad(rgb, ((pad, pad), (pad, pad), (0, 0))); ol = cv2.dilate(A, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))); ink = np.array((.20, .13, .07)); o = rgb * A[..., None] + ink * (1 - A[..., None]); R = np.dstack([o * 255, np.maximum(A, ol * .92) * 255]).clip(0, 255).astype(np.uint8); R = R[:, ::-1] if flip else R; r = Image.fromarray(R); r = r.resize((r.width // 2, r.height // 2), Image.LANCZOS); cache[key] = r; return r
    def tree(c, x, y, r):
        q = random.Random(int(x * 7 + y)); B = [(x + q.uniform(-.6, .6) * r, y - r * .5 + q.uniform(-.45, .3) * r, r * q.uniform(.42, .62)) for _ in range(6)]; g = q.uniform(-.05, .05); c.set_source_rgba(.16, .13, .06, .45); c.save(); c.translate(x, y + r * .22); c.scale(1, .3); c.arc(0, 0, r * 1.05, 0, 7); c.restore(); c.fill(); c.set_source_rgba(*hexc('#2a2412'))
        for a, b, e in B: c.arc(a, b, e + 1.6, 0, 7); c.fill()
        for k, col in ((1, (.27 + g, .32 + g, .17)), (.72, (.36 + g, .42 + g, .22)), (.38, (.47 + g, .52 + g, .29))):
            for a, b, e in B: c.set_source_rgba(*col, 1); c.arc(a - e * (1 - k) * .4, b - e * (1 - k) * .5, e * k, 0, 7); c.fill()
    def palm(c, x, y, h):
        q = random.Random(int(x * 3 + y)); lean = q.uniform(-.2, .2) * h; tx, ty = x + lean, y - h; c.set_line_cap(cairo.LINE_CAP_ROUND)
        for w, col in ((5.2, '#2a2010'), (2.8, '#8a6a3e')): c.set_source_rgba(*hexc(col)); c.set_line_width(w); c.move_to(x, y); c.curve_to(x + lean * .1, y - h * .4, x + lean * .6, y - h * .7, tx, ty); c.stroke()
        for w, col in ((6.4, '#262610'), (3.6, '#5b6a30'), (1.3, '#8f9a50')):
            c.set_source_rgba(*hexc(col)); c.set_line_width(w)
            for k in range(8): a = -math.pi / 2 + (k - 3.5) * .62; L = h * .42; ex, ey = tx + math.cos(a) * L, ty + math.sin(a) * L * .7 + L * .38; c.move_to(tx, ty); c.curve_to(tx + math.cos(a) * L * .5, ty + math.sin(a) * L * .75 - 3, ex, ey - L * .3, ex, ey); c.stroke()
    def rim(c): path(c, land, True); c.set_source_rgba(*hexc('#1a1208', .8)); c.set_line_width(11); c.stroke(); path(c, land, True); c.set_source_rgba(*hexc('#c79a4a')); c.set_line_width(5); c.stroke(); path(c, land, True); c.set_source_rgba(*hexc('#f2d892')); c.set_line_width(1.6); c.stroke()
    s, c = surf(W, H); rim(c); a = arr(s); k = a[..., 3:4] / 255; im = im * (1 - k) + a[..., :3] * k
    base = Image.fromarray(im.clip(0, 255).astype(np.uint8)).convert('RGBA'); wally = sorted(((y, x) for x, y in wall)); items.append((395, 'w0')); 
    fort = [wall[i] for i in range(0, m, 4)]
    for x, y in fort: items.append((y + 16, 's', 'kfort', x, y + 18, 50, 0, .55))
    for x, y in ((612, 646), (1650, 646), (1130, 880), (1130, 392)): items.append((y + 26, 's', 'kgate', x, y + 28, 88, 0, .25))
    def vec(fn):
        s, c = surf(W, H); fn(c); base.alpha_composite(Image.fromarray(arr(s).astype(np.uint8)))
    def fullwall(c):
        for wd2, col, dy in ((19, '#2c170d', 5), (15, '#7c3a28', 4), (13, '#a8573f', -2), (8, '#c98767', -4)): wl(c, 0, wd2, col, dy)
        c.set_dash([5, 5]); wl(c, 0, 13, '#7c3a28', -7); c.set_dash([])
    vec(fullwall); buf = []
    def flush():
        if buf: L2 = buf[:]; buf.clear(); vec(lambda c: [(tree if k == 't' else palm)(c, *a) for k, a in L2])
    # วาดต้นไม้ลงผืนเล็กทีละต้น แล้วเรียงตามแนวลึก
    for it in sorted(items, key=lambda q: q[0]):
        if it[1] == 's':
            _, _, n, x, y, sz, f, tn = it; r = sprite(n, sz, f, tn); yy = int(y - sz * .86); xx = int(x - r.width / 2)
            if wd[min(H - 1, max(0, int(y - sz * .3))), min(W - 1, int(x))] <= 0 or I[int(min(H - 1, y)), int(x)] > .5:
                sh = Image.new('RGBA', r.size, (30, 20, 8, 0)); sh.putalpha(r.getchannel('A').point(lambda v: int(v * .38))); base.alpha_composite(sh, (max(0, xx + max(2, int(sz * .05))), max(0, yy + max(1, int(sz * .03)))))
            base.alpha_composite(r, (max(0, xx), max(0, yy)))
        elif it[1] in 'tp':
            _, k, x, y, r = it; q = int(max(r * 1.5, 40)) if k == 't' else int(r * 1.45); s, c = surf(q * 2, q * 2); c.translate(q - x, q * 1.6 - y); (tree if k == 't' else palm)(c, x, y, r); t = Image.fromarray(arr(s).astype(np.uint8)); px, py = int(x - q), int(y - q * 1.6)
            if px >= 0 and py >= 0: base.alpha_composite(t, (px, py))
    im = np.asarray(base).astype(np.float32)[..., :3]
    # โทนกระดาษเก่า
    l0 = im.mean(-1, keepdims=True); im = im * .74 + l0 * np.array((1.10, .95, .70), np.float32) * .26
    # ขอบแผ่นดินทอง
    # เข็มทิศ
    s, c = surf(W, H); c.translate(268, 1130)
    c.set_source_rgba(*hexc('#c79a4a')); [(c.set_line_width(w), c.arc(0, 0, r, 0, 7), c.stroke()) for r, w in ((92, 4), (82, 1.5), (40, 2))]
    for k in range(16):
        a = k * math.pi / 8; R = 120 if k % 4 == 0 else 84 if k % 2 == 0 else 62; c.save(); c.rotate(a); w = R * .13; c.move_to(0, -R); c.line_to(w, -w * 1.4); c.line_to(0, 0); c.close_path(); c.set_source_rgba(*hexc('#e8c67a')); c.fill(); c.move_to(0, -R); c.line_to(-w, -w * 1.4); c.line_to(0, 0); c.close_path(); c.set_source_rgba(*hexc('#7a5a26')); c.fill(); c.restore()
    a = arr(s); k = a[..., 3:4] / 255 * .9; im = im * (1 - k) + a[..., :3] * k
    # กระดาษเก่า รอยพับ ขอบมืด
    gr = fbm(W, H, 300, 4, 3)[..., None]; im *= .86 + gr * .28; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for p, ax in ((W / 3, xx), (W * 2 / 3, xx), (H / 2, yy)): q = np.abs(ax - p); im *= (1 - .13 * np.exp(-q / 5) + .05 * np.exp(-np.abs(ax - p - 9) / 6))[..., None]
    v = np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .66)); im *= (1 - .50 * np.clip(v - .55, 0, 1) ** 1.3)[..., None]; im = (im / 255) ** .94 * 255 * np.array((1.02, .99, .93)); Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(f'{OUT}/ui_map.webp', quality=80, method=6)
F = dict(corner=corner, middle=middle, vine=bigvine, medal=medal, ring=ring, logo=logo, loadpic=loadpic, icons=icons, map=world)
for k in F if what == 'all' else what.split(','): F[k](); print(k)
