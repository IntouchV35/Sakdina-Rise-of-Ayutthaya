# build_surface.py : ปั้นพื้นผิวและใบไม้เป็นรูปทรงจริงใน Blender แล้วเรนเดอร์เป็นลายต่อเนื่อง (สี + ความสูง + นอร์มัล)
import bpy, math, numpy as np, random, os
from PIL import Image

HX = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)]


def tnoise(n, beta, seed, sx=1, sy=1, lo=1):
    """สัญญาณรบกวนต่อขอบ จากสเปกตรัม 1/f"""
    r = np.random.default_rng(seed)
    fx, fy = np.fft.fftfreq(n, 1 / n)[None, :] * sx, np.fft.fftfreq(n, 1 / n)[:, None] * sy
    f = np.hypot(fx, fy)
    f[f < lo] = 1e9
    a = np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) / f ** beta))
    a -= a.mean()
    return a / (np.abs(a).max() + 1e-9)


class Tile:
    """กระเบื้องลาย 1x1 หน่วย ของที่ล้นขอบถูกวางซ้ำอีกฝั่งเสมอ"""
    def __init__(s, name):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.name, s.V, s.F, s.C, s.n = name, [], [], [], 0

    def add(s, V, F, C, wrap=True):
        V, F = np.asarray(V, float), np.asarray(F, int)
        C = np.broadcast_to(np.asarray(C, float), (len(V), 3))
        for ox in ((-1, 0, 1) if wrap else (0,)):
            for oy in ((-1, 0, 1) if wrap else (0,)):
                W = V + [ox, oy, 0]
                if W[:, 0].max() < -.02 or W[:, 0].min() > 1.02 or W[:, 1].max() < -.02 or W[:, 1].min() > 1.02:
                    continue
                s.V.append(W); s.F.append(F + s.n); s.C.append(C); s.n += len(W)

    def field(s, H, C):
        n = H.shape[0]
        i = np.arange(-2, n + 3)
        X, Y = np.meshgrid(i / n, i / n)
        V = np.stack([X, Y, H[np.ix_(i % n, i % n)]], -1).reshape(-1, 3)
        m = len(i)
        a = (np.arange(m - 1)[:, None] * m + np.arange(m - 1)[None]).ravel()
        s.add(V, np.stack([a, a + 1, a + m + 1, a + m], 1), C[np.ix_(i % n, i % n)].reshape(-1, 3), False)

    def blob(s, x, y, z, r, col, seed, flat=.6, seg=9, rough=.18):
        R = np.random.default_rng(seed)
        P, F = [], []
        ph = R.uniform(0, 6.3, 4)
        ax = R.uniform(.7, 1.2, 2)
        t = R.uniform(0, 3.14)
        for i in range(seg):
            b = math.pi / 2 * (1 - i / (seg - 1)) * 1.25 - .39
            for j in range(seg * 2):
                a = j * math.pi / seg
                k = r * (1 + rough * math.sin(a * 2 + ph[0]) * math.cos(b * 2 + ph[1]) + rough * .6 * math.sin(a * 3 + b * 3 + ph[2]))
                u, v = math.cos(a) * math.cos(b) * k * ax[0], math.sin(a) * math.cos(b) * k * ax[1]
                P.append([x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t), z + math.sin(b) * k * flat])
        w = seg * 2
        for i in range(seg - 1):
            for j in range(w):
                F.append([i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j][::-1])
        s.add(P, F, col)

    def leaf(s, x, y, z, L, W, a, col, bend=.3, tilt=.2, n=6, seed=0, wrap=True, vein=1.25):
        """ใบโค้งมีเส้นกลางใบ"""
        P, C = [], []
        col = np.asarray(col)
        d, q = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        for i in range(n + 1):
            t = i / n
            w = W * math.sin(math.pi * min(1, t * .96 + .04)) ** .8
            for k in (-1, -.5, 0, .5, 1):
                p = np.array([x, y]) + d * L * t + q * w * k
                P.append([*p, z + tilt * L * t - bend * L * t * t + abs(k) * w * .45])
                C.append(col * (vein if k == 0 else 1 - .12 * abs(k)) * (.9 + .2 * t))
        F = [[i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5] for i in range(n) for j in range(4)]
        s.add(P, F, C, wrap)

    def render(s, out, res=512, sun=0, film=False, passes=("col", "nrm", "hgt"), samples=24, exp=0):
        me = bpy.data.meshes.new(s.name)
        V, F = np.concatenate(s.V), np.concatenate(s.F)
        me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
        me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
        me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(len(F)) * F.shape[1]); me.polygons.foreach_set("loop_total", np.full(len(F), F.shape[1]))
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update()
        at = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.c_[np.concatenate(s.C), np.ones(len(V))].astype(np.float32).ravel())
        ob = bpy.data.objects.new(s.name, me); S = bpy.context.scene; S.collection.objects.link(ob)
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam
        cam.data.type, cam.data.ortho_scale, cam.location, cam.data.clip_end = "ORTHO", 1, (.5, .5, 5), 20
        S.render.engine, S.render.resolution_x, S.render.resolution_y, S.render.film_transparent = "CYCLES", res, res, film
        S.cycles.samples, S.cycles.use_denoising, S.cycles.max_bounces, S.cycles.pixel_filter_type = samples, True, 3, "BOX"
        w = S.world = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
        if sun:
            L = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); L.data.energy, L.rotation_euler, L.data.angle = sun, (.7, .3, 0), .3; S.collection.objects.link(L)
        zmin, zmax = float(V[:, 2].min()), float(V[:, 2].max())
        res_ = {}
        for p in passes:
            m = bpy.data.materials.new(p); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.clear()
            o = N.new("ShaderNodeOutputMaterial")
            if p == "col":
                a, b = N.new("ShaderNodeVertexColor"), N.new("ShaderNodeBsdfDiffuse"); a.layer_name = "c"; K.new(a.outputs[0], b.inputs[0]); K.new(b.outputs[0], o.inputs[0])
            else:
                g, e = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeEmission")
                if p == "nrm":
                    q = N.new("ShaderNodeVectorMath"); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = q.inputs[2].default_value = (.5, .5, .5); K.new(g.outputs["Normal"], q.inputs[0]); K.new(q.outputs[0], e.inputs[0])
                else:
                    q, r = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value = zmin, zmax; K.new(g.outputs["Position"], q.inputs[0]); K.new(q.outputs[2], r.inputs[0]); K.new(r.outputs[0], e.inputs[0])
                K.new(e.outputs[0], o.inputs[0])
            me.materials.clear(); me.materials.append(m)
            S.view_settings.view_transform = "Standard" if p == "col" else "Raw"
            S.cycles.samples = samples if p == "col" else 8; S.cycles.use_denoising = p == "col"
            S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA" if film else "RGB"
            S.render.filepath = f"/tmp/tx_{s.name}_{p}.png"; bpy.ops.render.render(write_still=True)
            res_[p] = np.asarray(Image.open(S.render.filepath)).astype(np.float32)
        return res_


def ground():
    t, n = Tile("ground"), 300
    h = tnoise(n, 1.7, 1, lo=2) * .020 + tnoise(n, .9, 2, lo=14) * .006
    k = tnoise(n, 1.3, 3, lo=3)[..., None]
    c = np.array(HX("#9b8f7e")) * (1 + .34 * k) * (1 + .5 * tnoise(n, .6, 4, lo=20)[..., None])
    t.field(h, c)
    R = random.Random(5)
    for i in range(420):
        x, y = R.random(), R.random()
        r = .003 + .012 * R.random() ** 4
        t.blob(x, y, h[int(y * n) % n, int(x * n) % n], r, np.array(HX(R.choice(("#a59d90", "#8a8175", "#b8ad9a", "#7c7468", "#9d8a72")))) * R.uniform(.8, 1.2), i)
    for i in range(300):
        x, y = R.random(), R.random()
        t.leaf(x, y, h[int(y * n) % n, int(x * n) % n] + .002, R.uniform(.02, .07), .0012, R.uniform(0, 6.3), np.array(HX(R.choice(("#b7a880", "#a89468", "#8f8a5e")))) * R.uniform(.8, 1.15), .05, .06, 4)
    for i in range(26):
        x, y = R.random(), R.random()
        t.leaf(x, y, h[int(y * n) % n, int(x * n) % n] + .004, R.uniform(.022, .04), .008, R.uniform(0, 6.3), np.array(HX(R.choice(("#8f7448", "#7d6238", "#a08350")))), .1, .12, 5)
    return t


def brick():
    t, n = Tile("brick"), 240
    h = tnoise(n, 1.0, 1, lo=5)
    t.field(h * .003 - .004, np.array(HX("#a39884")) * (1 + .3 * h[..., None]))
    R = random.Random(3)
    A, B, w, g = 5, 16, 1 / 5, .006
    for r in range(B):
        for q in range(A):
            cx, cy = (q + (r % 2) * .5 + .5) / A, (r + .5) / B
            a, b, e = 1 / A / 2 - g / 2, 1 / B / 2 - g / 2, .0045
            tone = np.array(HX(R.choice(("#a8785f", "#9c6a54", "#b58870", "#8e5f4c", "#a8806a")))) * R.uniform(.86, 1.14)
            nx, ny = 26, 10
            P, C = [], []
            z0, tx, ty, sd = R.uniform(.004, .010), R.uniform(-.02, .02), R.uniform(-.04, .04), R.randrange(9999)
            N = tnoise(64, 1.1, sd, lo=2)
            chip = R.random() < .35
            for j in range(ny + 1):
                for i in range(nx + 1):
                    u, v = i / nx * 2 - 1, j / ny * 2 - 1
                    X, Y = a * math.copysign(abs(u) ** .8, u), b * math.copysign(abs(v) ** .8, v)
                    d = min(a - abs(X), b - abs(Y))
                    z = z0 * min(1, (max(0, d) / e)) ** .5 + X * tx + Y * ty + N[j * 5 % 64, i * 2 % 64] * .0022
                    if chip and u > .6 and v > .1:
                        z -= .006 * (u - .6) / .4
                    P.append([cx + X, cy + Y, z - .001])
                    C.append(tone * (1 + .28 * N[j * 5 % 64, i * 2 % 64]))
            t.add(P, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)], C)
    return t


def tile():
    t = Tile("tile")
    t.field(np.full((8, 8), -.02), np.full((8, 8, 3), .05))
    R = random.Random(2)
    k = 4
    for r in range(k + 1, -2, -1):
        for q in range(k):
            cx, y1 = (q + (r % 2) * .5 + .5) / k, r / k                # แถวล่างทับแถวบน เหมือนกระเบื้องหางมน
            N = tnoise(48, 1.0, R.randrange(9999), lo=2)
            tone = np.full(3, R.uniform(.52, .78))
            P, C, nx, ny = [], [], 16, 18
            for j in range(ny + 1):
                for i in range(nx + 1):
                    u, v = i / nx * 2 - 1, j / ny
                    end = .30 * (1 - math.sqrt(max(0, 1 - abs(u) ** 2.4)))
                    y = y1 - 1 / k * .22 + (v * 1.42 + end * (1 - v)) / k
                    x = cx + u * .487 / k
                    ed = min(1, (1 - abs(u)) * 9) ** .5 * min(1, v * 14 + .02) ** .5
                    P.append([x, y, .030 * (1 - v) + .012 * ed + .010 * (1 - u * u) + N[j * 2 % 48, i * 3 % 48] * .0016])
                    C.append(tone * (1 + .22 * N[j * 2 % 48, i * 3 % 48]) * (.75 + .25 * ed))
            for oy in (0,):
                t.add(P, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)], C) if 0 <= r < k else None
    return t


def stone():
    t, n = Tile("stone"), 320
    a, b = tnoise(n, 1.5, 1, lo=2), tnoise(n, 1.9, 7, lo=2)
    cr = np.exp(-(b / .028) ** 2) * (tnoise(n, 1.6, 9, lo=1) > .05)
    pit = np.clip(tnoise(n, .7, 5, lo=16) - .42, 0, 1)
    h = a * .012 - cr * .010 - pit * .03 + tnoise(n, .5, 3, lo=24) * .002
    c = np.full((n, n, 3), .66) * (1 + .20 * a - .55 * cr - .8 * pit + .16 * tnoise(n, .8, 4, lo=6))[..., None]
    t.field(h, c)
    return t


def wood():
    t, n = Tile("wood"), 400
    g = tnoise(n, 1.25, 1, sx=16, sy=1, lo=2)
    f = tnoise(n, .6, 2, sx=26, sy=1, lo=18)
    r = np.sin(np.arange(n)[:, None] / n * 2 * math.pi * 5 + tnoise(n, 1.9, 3, sx=5, lo=1) * 7) * .5
    ck = np.exp(-(tnoise(n, 1.5, 8, sx=14, lo=2) / .02) ** 2) * (tnoise(n, 1.7, 9, sx=3, lo=1) > .25)
    h = g * .010 + f * .004 + r * .003 - ck * .012
    c = np.full((n, n, 3), .60) * (1 + .34 * g + .30 * f + .16 * r - .7 * ck)[..., None]
    t.field(h, c)
    return t


def bark():
    t, n = Tile("bark"), 420
    w = tnoise(n, 1.8, 2, sx=2, lo=1) * .05
    y = np.arange(n)[:, None] / n + w
    rid = np.zeros((n, n))
    for k, a, sd in ((7, 1, 3), (13, .6, 4), (23, .3, 5)):          # ร่องเปลือกวิ่งตามแกน u
        rid += a * np.abs(np.sin(math.pi * k * y + tnoise(n, 1.6, sd, sx=3, lo=1) * 3.2)) ** .7
    rid /= 1.9
    cut = np.exp(-(tnoise(n, 1.4, 6, sx=1, sy=5, lo=3) / .03) ** 2)     # รอยแตกขวาง
    h = rid * .040 - cut * rid * .016 + tnoise(n, .7, 7, lo=20) * .004
    m = np.clip(tnoise(n, 1.5, 11, lo=2) - .25, 0, 1)[..., None]
    c = np.full((n, n, 3), .58) * (.42 + .85 * rid - .25 * cut * rid + .2 * tnoise(n, .8, 8, lo=12))[..., None] * (1 + m)
    t.field(h, np.clip(c, .02, 1))
    return t


def straw():
    t = Tile("straw")
    t.field(np.full((8, 8), -.02), np.full((8, 8, 3), .10))
    R = random.Random(4)
    k = 8                                                            # ตอกไผ่สานลายสอง
    for d in (0, 1):
        for i in range(k):
            for s_ in range(3):
                off = (i + (s_ + .5) / 3) / k
                tone = R.uniform(.52, .86)
                P, C, n = [], [], 64
                for j in range(n + 1):
                    u = j / n
                    ph = (u * k + (i if not d else i + 2)) / 4 * 2 * math.pi
                    z = .012 * math.tanh(2.2 * math.sin(ph + .78)) * (1 if not d else -1)
                    for q in (-1, -.4, .4, 1):
                        o = off + q * .0185 * .98
                        P.append([u, o, z + .004 * (1 - q * q)] if not d else [o, u, z + .004 * (1 - q * q)])
                        C.append(np.full(3, tone * (.92 + .1 * math.sin(j * 1.7 + i)) * (1 - .15 * abs(q))))
                F = [[a * 4 + b, a * 4 + b + 1, a * 4 + b + 5, a * 4 + b + 4] for a in range(n) for b in range(3)]
                t.add(P, F, C, False)
    return t


# ---------- ใบไม้: เรนเดอร์พื้นหลังโปร่ง ----------
def leaf_broad():
    t, R = Tile("broad"), random.Random(8)
    for b in range(7):                                               # กิ่งย่อยแตกจากโคนล่างกลาง
        a = math.radians(90 + (b - 3) * 26 + R.uniform(-6, 6))
        L = .80 - abs(b - 3) * .07
        x0, y0 = .5, .06
        P = [(x0 + math.cos(a) * L * u + math.sin(u * 3 + b) * .03, y0 + math.sin(a) * L * u) for u in np.linspace(0, 1, 12)]
        for i in range(11):
            t.leaf(*P[i], .02 + i * .002, math.dist(P[i], P[i + 1]) * 1.1, .004, math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0]), HX("#7a6a44"), 0, 0, 2, wrap=False)
        for i in range(2, 12):
            for sg in (1, -1):
                q = a + sg * R.uniform(.5, 1.25)
                l = R.uniform(.105, .165)
                x, y = P[i]
                if .03 < x + math.cos(q) * l < .97 and .03 < y + math.sin(q) * l < .97:
                    t.leaf(x, y, R.uniform(.03, .12), l, l * .27, q, np.array(HX(R.choice(("#7f9f3c", "#94b04a", "#6b8c32", "#a5bb58", "#7a9640")))) * R.uniform(.85, 1.2), R.uniform(.1, .5), R.uniform(.1, .5), 7, wrap=False)
    return t


def leaf_palm():
    t, R = Tile("palm"), random.Random(3)
    t.leaf(.5, 0, .10, 1.0, .014, math.pi / 2, HX("#b0a856"), 0, 0, 14, wrap=False, vein=1.1)
    for i in range(46):
        u = i / 46
        for sg in (1, -1):
            L = (.17 + .30 * math.sin(math.pi * min(1, .10 + u * .92))) * R.uniform(.92, 1.05)
            L = min(L, .485)
            a = math.pi / 2 - sg * (1.25 - .75 * u + R.uniform(-.05, .05))
            t.leaf(.5, u * .97, .08 - i * .0004 + R.uniform(0, .01), L, .0115, a, np.array(HX(R.choice(("#86a23e", "#9ab44c", "#74923a", "#aebb5c")))) * R.uniform(.85, 1.15), .35, .15, 7, wrap=False, vein=1.35)
    return t


def leaf_grass(name="grass", rice=False):
    t, R = Tile(name), random.Random(6)
    for i in range(58 if not rice else 44):
        x = R.uniform(.10, .90)
        h = R.uniform(.45, .96) * (1 - .35 * abs(x - .5) * 2)
        b = (x - .5) * R.uniform(.1, .5) + R.uniform(-.10, .10)
        P, C, n, w = [], [], 10, R.uniform(.006, .011)
        col = np.array(HX(R.choice(("#8fae48", "#a3b85a", "#7b9a3c", "#b9c070") if not rice else ("#c9b45a", "#b9ad58", "#d8c06a", "#a3a850"))))
        for j in range(n + 1):
            u = j / n
            cx, cy = min(.985, max(.015, x + b * u ** 1.8)), h * (u - .10 * u ** 3)
            ww = w * (1 - u ** 2.2) + .0006
            for q in (-1, 0, 1):
                P.append([cx + q * ww, cy, .02 + i * .002 + (.004 if q == 0 else 0)])
                C.append(col * (.62 + .55 * u) * (1.12 if q == 0 else 1))
        t.add(P, [[a * 3 + b_, a * 3 + b_ + 1, a * 3 + b_ + 4, a * 3 + b_ + 3] for a in range(n) for b_ in range(2)], C, False)
        if rice and i % 2 == 0:                                       # รวงข้าวโน้ม
            sg = 1 if b > 0 else -1
            for g in range(15):
                u = g / 14
                gx, gy = cx + sg * .10 * u, cy - .015 - .13 * u * u
                if .02 < gx < .98:
                    t.leaf(gx, gy, .16 + i * .001, .026, .0065, -math.pi / 2 + sg * (.5 if g % 2 else -.2), np.array(HX("#e0b84a")) * R.uniform(.85, 1.15), 0, 0, 3, wrap=False)
    return t


# ---------- ลายชุด หนัง โลหะ ขนสัตว์ ----------
def worley(n, k, seed, ax=1, ay=1, wx=0, wy=0):
    """ระยะถึงจุดใกล้สุดและรองลงมา ต่อขอบ"""
    R = np.random.default_rng(seed)
    g = int(round(k ** .5))
    P = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2) + R.uniform(.12, .88, (g * g, 2))) / g
    y, x = np.mgrid[0:n, 0:n] / n
    x, y = (x + wx) % 1, (y + wy) % 1
    a, b = np.full((n, n), 9., np.float32), np.full((n, n), 9., np.float32)
    for u, v in P:
        dx, dy = np.abs(x - u), np.abs(y - v)
        d = np.hypot(np.minimum(dx, 1 - dx) * ax, np.minimum(dy, 1 - dy) * ay)
        b = np.where(d < a, a, np.minimum(b, d))
        a = np.minimum(a, d)
    return a * g, b * g


GR = lambda v, w=(1, 1, 1): np.asarray(v)[..., None] * np.asarray(w)
SM = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def weave(n, k, seed=1):
    R = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / n * k
    ix, iy = x.astype(int), y.astype(int)
    fx, fy = x - ix - .5, y - iy - .5
    o = (ix + iy) % 2 == 0
    prof = lambda a: np.sqrt(np.clip(1 - (a / .47) ** 2, 0, 1))
    h = np.where(o, prof(fx) * (.55 + .45 * np.cos(math.pi * fy)), prof(fy) * (.55 + .45 * np.cos(math.pi * fx)))
    tv, th = R.uniform(.78, 1.05, k), R.uniform(.78, 1.05, k)
    c = np.where(o, tv[ix % k], th[iy % k]) * (.72 + .28 * h)
    return h, c


def petals(n, m, half=False):
    """ลายประจำยาม: ดอกสี่กลีบเรียงสลับ คืนความนูน 0-1"""
    y, x = np.mgrid[0:n, 0:n] / n * m
    H = np.zeros((n, n))
    for sx, sy in (((0, 0), (.5, .5)) if half else ((0, 0),)):
        u, v = (x + sx) % 1 - .5, (y + sy) % 1 - .5
        r, a = np.hypot(u, v), np.arctan2(v, u)
        big = SM(0, .07, .42 * np.abs(np.cos(2 * a)) ** .62 - r) * SM(.05, .10, r) * (.6 + .4 * np.cos(4 * a) ** 2)
        d = a + math.pi / 4
        small = SM(0, .05, .24 * np.abs(np.cos(2 * d)) ** .8 - r) * SM(.05, .10, r) * .75
        core = SM(0, .03, .075 - r)
        q = np.minimum(np.hypot(np.abs(u) - .27, np.abs(v) - .27), 9)
        H = np.maximum(H, np.maximum.reduce([big, small, core, SM(0, .02, .035 - q) * .8]) * (r < (.36 if half else .5)))
    return H


def f_cloth():
    t, n = Tile("cloth"), 512
    h, c = weave(n, 40)
    t.field(h * .006 + tnoise(n, 1.6, 3, lo=2) * .0015, GR(c * .72))
    return t


def f_leather():
    t, n = Tile("leather"), 400
    a, b = worley(n, 900, 2)
    cr = np.exp(-(tnoise(n, 1.7, 5, lo=2) / .025) ** 2) * SM(.0, .3, tnoise(n, 1.5, 6, lo=1))
    e = SM(.02, .42, b - a)
    t.field(e * .006 - cr * .006 + tnoise(n, 1.7, 4, lo=2) * .003, GR(.58 * (.62 + .38 * e) * (1 + .30 * tnoise(n, 1.4, 7, lo=2) - .45 * cr)))
    return t


def f_metal():
    t, n = Tile("metal"), 400
    a, b = worley(n, 80, 3)
    d = np.clip(a / .75, 0, 1) ** 2                                  # รอยค้อนเป็นแอ่ง
    sc = np.exp(-(tnoise(n, 1.2, 5, sx=1, sy=9, lo=3) / .012) ** 2) * (tnoise(n, 1.5, 6, lo=1) > .1)
    t.field(d * .014 + tnoise(n, 1.0, 4, lo=8) * .002, GR(.62 * (.84 + .2 * d) * (1 + .22 * tnoise(n, 1.5, 8, lo=2) + .22 * sc)))
    return t


def f_steel():
    t, n = Tile("steel"), 400
    g = tnoise(n, .8, 1, sx=1, sy=30, lo=8)
    t.field(g * .002, GR(.68 * (1 + .22 * g + .10 * tnoise(n, 1.6, 2, lo=2))))
    return t


def f_gold():
    t, n = Tile("gold"), 512
    h = petals(n, 4)
    y, x = np.mgrid[0:n, 0:n] / n * 4
    r = np.minimum(np.abs(x % 1 - .5), np.abs(y % 1 - .5))
    fr = SM(.455, .475, np.maximum(np.abs(x % 1 - .5), np.abs(y % 1 - .5))) * .55
    h = np.maximum(h, fr)
    t.field(h * .035 + tnoise(n, 1.1, 2, lo=10) * .002, GR(.26 + .56 * h) * (1 + .12 * tnoise(n, 1.3, 3, lo=4))[..., None])
    return t


def f_mail():
    t = Tile("mail")
    t.field(np.full((8, 8), -.03), np.full((8, 8, 3), .02))
    for r in range(16):                                               # ห่วงคล้องจริงทีละวง
        for q in range(8):
            cx, cy, tl = (q + (r % 2) * .5) / 8, r / 16, .42 * (1 if r % 2 else -1)
            P, F = [], []
            for i in range(22):
                a = i / 22 * 2 * math.pi
                for j in range(7):
                    b = j / 7 * 2 * math.pi
                    R_ = .052 + .0118 * math.cos(b)
                    x, y, z = R_ * math.cos(a), R_ * math.sin(a) * .92, .0118 * math.sin(b)
                    P.append([cx + x, cy + y * math.cos(tl) - z * math.sin(tl), y * math.sin(tl) + z * math.cos(tl)])
                    F.append([i * 7 + j, (i + 1) % 22 * 7 + j, (i + 1) % 22 * 7 + (j + 1) % 7, i * 7 + (j + 1) % 7])
            t.add(P, F, [.80] * 3)
    return t


def f_scale():
    t, R = Tile("scale"), random.Random(5)
    t.field(np.full((8, 8), -.03), np.full((8, 8, 3), .04))
    A, B, nx, ny = 4, 8, 14, 16
    for r in range(B - 1, -1, -1):
        for q in range(A):
            cx, y1, tone = (q + (r % 2) * .5 + .5) / A, r / B, R.uniform(.60, .82)
            P, C = [], []
            for j in range(ny + 1):
                for i in range(nx + 1):
                    u, v = i / nx * 2 - 1, j / ny
                    end = .55 * abs(u) ** 1.7 + .10 * (abs(u) < .16) * -1 * (1 - abs(u) / .16)
                    y = y1 - .25 / B + (v * 1.75 + end * (1 - v)) / B
                    e = min(1, (1 - abs(u)) * 7) ** .5 * min(1, v * 9 + .05) ** .5
                    rim = 1.12 if (1 - abs(u) < .14 or v < .09) else 1
                    P.append([cx + u * .485 / A, y, .040 * (1 - v) + .012 * e + .014 * (1 - abs(u) * .9)])
                    C.append([tone * rim * (.62 + .38 * (1 - v * .8))] * 3)
            t.add(P, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)], C)
    return t


def f_brocade():
    t, n = Tile("brocade"), 512
    h, c = weave(n, 56, 2)
    y, x = np.mgrid[0:n, 0:n] / n * 2
    m = petals(n, 2, True)
    g = np.abs((x + y) % 1 - .5), np.abs((x - y) % 1 - .5)
    lat = np.minimum(*g) < .012                                       # ตาข่ายข้าวหลามตัด
    M = np.maximum(m, lat * .8)
    thr = .85 + .15 * np.sin((x + y) * 180)
    t.field(h * .004 + SM(.1, .5, M) * .010, GR(np.where(M > .28, .92 * thr, .17 * c)))
    return t


def f_quilt():
    t, n = Tile("quilt"), 512
    y, x = np.mgrid[0:n, 0:n] / n * 4
    a, b = np.abs((x + y) % 1 * 2 - 1), np.abs((x - y) % 1 * 2 - 1)
    e = ((1 - a ** 5) * (1 - b ** 5)) ** .5
    st = (np.maximum(a, b) > .93) & (((x * 22).astype(int) + (y * 9).astype(int)) % 4 < 2)
    h, c = weave(n, 60, 5)
    t.field(e * .050 + h * .002 + tnoise(n, 1.7, 6, lo=3) * .010 * e, GR(.62 * c * (.45 + .62 * e) + st * .22))
    return t


def f_hair():
    t, n = Tile("hair"), 512
    g, f = tnoise(n, .9, 1, sx=1, sy=26, lo=6), tnoise(n, 1.5, 2, sx=1, sy=7, lo=2)
    t.field(g * .014 + f * .006, GR(np.clip(.46 * (1 + .75 * g + .45 * f), .03, 1)))
    return t


def _strokes(name, base, tones, N, L, W, ang, seed):
    t, R = Tile(name), random.Random(seed)
    t.field(np.zeros((8, 8)), np.full((8, 8, 3), base))
    for i in range(N):
        x, y = R.random(), R.random()
        t.leaf(x, y, .004 + R.random() * .02, L * R.uniform(.7, 1.3), W, ang + R.gauss(0, .16), [R.uniform(*tones)] * 3, .1, .25, 3)
    return t


def f_hide():
    t, n = Tile("hide"), 512
    wx = tnoise(n, 1.8, 9, lo=1)
    a, b = worley(n, 324, 4, .72, 1.25)
    e = SM(.0, .30, b - a)
    y = np.mgrid[0:n, 0:n][0] / n
    fold = np.exp(-(np.sin(math.pi * 5 * (y + wx * .10)) / .16) ** 2)
    t.field(e * .016 - fold * .030 + tnoise(n, .9, 5, lo=12) * .004, GR(.50 * (.55 + .45 * e) * (1 - .35 * fold) * (1 + .16 * tnoise(n, 1.4, 6, lo=3))))
    return t


def f_feather():
    t, R = Tile("feather"), random.Random(7)
    t.field(np.zeros((8, 8)) - .01, np.full((8, 8, 3), .18))
    for r in range(11, -2, -1):
        for q in range(9):
            t.leaf((q + (r % 2) * .5 + R.uniform(-.1, .1)) / 9, (r + 1.6) / 12, .03 - .0, .17, .047, -math.pi / 2 + R.uniform(-.10, .10), [R.uniform(.42, .72)] * 3, .12, .10, 8, vein=1.45)
    return t


def meadow():
    t, n = Tile("meadow"), 256
    h = tnoise(n, 1.7, 1, lo=2) * .02
    t.field(h, np.array(HX("#6f6a50")) * (1 + .3 * tnoise(n, 1.0, 3, lo=4))[..., None])
    R = random.Random(11)
    for i in range(9000):
        x, y = R.random(), R.random()
        t.leaf(x, y, h[int(y * n) % n, int(x * n) % n], R.uniform(.02, .055), R.uniform(.0014, .0026), R.uniform(0, 6.3), np.array(HX(R.choice(("#a3a67c", "#92986c", "#b3b286", "#87905f", "#b8ae84")))) * R.uniform(.75, 1.2), .5, .7, 3)
    for i in range(150):                                              # ใบโคลเวอร์และใบแห้ง
        x, y, a = R.random(), R.random(), R.uniform(0, 6)
        for k in range(3 if i % 3 else 1):
            t.leaf(x, y, .035, .016 if i % 3 else .035, .0065, a + k * 2.09, np.array(HX("#96a56c" if i % 3 else "#a8854e")) * R.uniform(.85, 1.15), .1, .2, 4)
    return t


def cliff():
    t, n = Tile("cliff"), 512
    w, v = tnoise(n, 1.6, 2, lo=1) * .16, tnoise(n, 1.6, 12, lo=1) * .16
    a, b = worley(n, 36, 3, 1.3, .8, w, v)                            # ก้อนหินแตกเหลี่ยม บิดแนวให้ไม่ซ้ำ
    a2, b2 = worley(n, 196, 5, 1.2, .8, w * .8, v * .8)
    y = np.mgrid[0:n, 0:n][0] / n
    st = np.abs(np.sin(math.pi * 5 * (y + w * .9))) ** .6             # ชั้นหิน
    f = tnoise(n, 1.35, 5, lo=2)
    cr = SM(0, .16, b - a) * .5 + .5
    H = (1 - a) * .050 + (1 - a2) * .014 + st * .014 + f * .05 + cr * .012
    q = (H - H.min()) / (H.max() - H.min())
    c = np.array(HX("#b3ac9c")) * (.50 + .85 * q + .20 * f)[..., None]
    m = np.clip(tnoise(n, 1.5, 8, lo=2) * 2 - .35, 0, 1)[..., None]
    t.field(H, np.clip(c * (1 - m) + np.array(HX("#7f8566")) * m * (1 + .4 * f[..., None]), .01, 1))
    return t


WEAR_TX = [("cloth", f_cloth), ("leather", f_leather), ("metal", f_metal), ("gold", f_gold), ("mail", f_mail), ("scale", f_scale), ("brocade", f_brocade), ("quilt", f_quilt), ("hair", f_hair),
           ("fur", lambda: _strokes("fur", .30, (.42, .85), 5200, .055, .0034, -1.9, 3)), ("hide", f_hide), ("feather", f_feather), ("steel", f_steel)]


def build_wear(out):
    W = lambda A, n, q=88: Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(os.path.join(out, n), "WEBP", quality=q, method=6)
    L = []
    for name, f in WEAR_TX:
        r = f().render(out, 512)
        g, z = r["col"].mean(-1), r["hgt"][..., 0]
        z0, z1 = np.percentile(z, (.5, 99.8))
        L.append(np.dstack([np.clip(g / np.percentile(g, 99.5), 0, 1) * 255, np.clip((z - z0) / max(1e-3, z1 - z0), 0, 1) * 255, np.zeros_like(g)]))
    while len(L) < 16:
        L.append(np.zeros_like(L[0]))
    W(np.concatenate([np.concatenate(L[i:i + 4], 1) for i in range(0, 16, 4)], 0), "tx_wear.webp", 92)
    for f in (meadow, cliff):
        t = f()
        r = t.render(out, 1024)
        W(r["col"], f"tx_{t.name}.webp", 80); W(r["nrm"], f"tx_{t.name}_n.webp", 80)


def dilate(A, k=10):
    """ขยายสีออกนอกขอบใบ กันขอบดำเวลาย่อภาพ"""
    c, a = A[..., :3].copy(), A[..., 3] / 255
    m = a > .5
    for _ in range(k):
        s, w = np.zeros_like(c), np.zeros(a.shape)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = np.roll(m, (dy, dx), (0, 1))
            s += np.roll(c, (dy, dx), (0, 1)) * q[..., None]
            w += q
        f = ~m & (w > 0)
        c[f] = s[f] / w[f][:, None]
        m |= f
    c[~m] = c[a > .5].mean(0)
    return np.dstack([c, A[..., 3]])


def build_surfaces(out):
    W = lambda A, n, q=88: Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(os.path.join(out, n), "WEBP", quality=q, method=6)
    r = ground().render(out, 1024)
    W(r["col"], "tx_ground.webp", 82); W(r["nrm"], "tx_ground_n.webp", 82)
    r = brick().render(out, 1024)
    W(r["col"], "tx_brick.webp", 82); W(r["nrm"], "tx_brick_n.webp", 82)
    L = []
    for f in (brick, tile, stone, wood, bark, straw):                 # แผ่นรวม: แดง = น้ำหนักสี เขียว = ความสูง
        r = f().render(out, 512)
        g = r["col"].mean(-1)
        lo, hi = np.percentile(g, (.5, 99.5))
        z = r["hgt"][..., 0]
        z0, z1 = np.percentile(z, (.5, 99.8))
        L.append(np.dstack([40 + np.clip((g - lo) / (hi - lo), 0, 1) * 215, np.clip((z - z0) / (z1 - z0), 0, 1) * 255, np.zeros_like(g)]))
    W(np.concatenate([np.concatenate(L[:3], 1), np.concatenate(L[3:], 1)], 0), "tx_kinds.webp", 92)
    for f in (leaf_broad, leaf_palm, leaf_grass, lambda: leaf_grass("rice", True)):
        t = f()
        r = t.render(out, 512, 1.6, True, ("col",), 32)
        W(dilate(r["col"]), f"tx_{t.name}.webp", 88)
