# build_fx.py : จำลองผิวน้ำด้วย Ocean ของ Blender และเปลวไฟด้วยตัวแก้ของไหล 3 มิติ แล้วเก็บเป็นภาพให้เกมใช้
import bpy, math, os, numpy as np
from PIL import Image


def water(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_plane_add()
    o = bpy.context.object
    m = o.modifiers.new("sea", "OCEAN")
    m.geometry_mode, m.spatial_size, m.size, m.resolution, m.viewport_resolution = "GENERATE", 9, 1, 15, 15
    m.wind_velocity, m.wave_scale, m.choppiness, m.wave_alignment, m.wave_scale_min, m.time, m.random_seed = 3.2, .30, .9, .25, .02, 2.0, 4
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = np.empty(len(e.vertices) * 3)
    e.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    F = np.array([p.vertices[:] for p in e.polygons])
    s = np.ptp(V[:, 0])
    k = 9.0
    V = (V - [V[:, 0].min(), V[:, 1].min(), 0]) / k
    print("ocean", len(V), "z", np.ptp(V[:, 2]) * k, "size", s)
    t = Tile("water")
    t.add(V * [1, 1, 2.2], F, [.5] * 3)
    r = t.render(out, 512, passes=("nrm", "hgt"))
    A = np.dstack([r["nrm"][..., 0], r["nrm"][..., 1], r["hgt"][..., 0]])      # แดงเขียว = ความเอียงผิว น้ำเงิน = ความสูงคลื่น
    Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(os.path.join(out, "tx_water.webp"), "WEBP", quality=90, method=6)


def fire(out, f0=46, n=32, W=128, H=192):
    """แก้สมการของไหล 3 มิติเอง (Mantaflow ใช้ไม่ได้ใน bpy ชุดที่รันบนเซิร์ฟเวอร์) แล้วรวมแสงตามแนวสายตา"""
    N = (100, 52, 60)                                              # z, y, x
    Z, Y, X = np.meshgrid(*[np.arange(k, dtype=np.float32) for k in N], indexing="ij")
    cx, cy = N[2] / 2, N[1] / 2
    R = np.random.default_rng(3)
    vel = [np.zeros(N, np.float32) for _ in range(3)]               # w(z), v(y), u(x)
    T = np.zeros(N, np.float32)
    k = [np.fft.fftfreq(N[0]) * 2 * np.pi, np.fft.fftfreq(N[1]) * 2 * np.pi, np.fft.rfftfreq(N[2]) * 2 * np.pi]
    KZ, KY, KX = np.meshgrid(*k, indexing="ij")
    K2 = KZ ** 2 + KY ** 2 + KX ** 2
    K2[0, 0, 0] = 1

    def adv(F, dt):
        q = [np.clip(Z - vel[0] * dt, 0, N[0] - 1.001), (Y - vel[1] * dt) % N[1], (X - vel[2] * dt) % N[2]]
        a = [np.floor(v).astype(np.int32) for v in q]
        f = [v - b for v, b in zip(q, a)]
        o = 0
        for i in (0, 1):
            for j in (0, 1):
                for l in (0, 1):
                    o = o + F[np.minimum(a[0] + i, N[0] - 1), (a[1] + j) % N[1], (a[2] + l) % N[2]] * (f[0] if i else 1 - f[0]) * (f[1] if j else 1 - f[1]) * (f[2] if l else 1 - f[2])
        return o.astype(np.float32)

    src = [(cx, cy, 9.5, 0), (cx + 6, cy + 3, 5, 2), (cx - 6, cy + 4, 5, 4), (cx + 1, cy - 7, 5, 1)]
    L, dt = [], 1.0
    for st in range(f0 + n + 8):
        for sub in range(2):
            for x, y, r, ph in src:                               # เชื้อเพลิงวูบไหวไม่พร้อมกัน
                g = np.exp(-(((X - x - 1.4 * np.sin(st * .5 + ph)) ** 2 + (Y - y) ** 2) / (r * r) + ((Z - 5) / 3.2) ** 2))
                T = np.maximum(T, g * (.92 + .22 * np.sin(st * .43 + ph * 1.7)))
            vel[0] += T * .50 * dt
            c = [np.gradient(vel[a], axis=b) for a, b in ((0, 1), (1, 0), (2, 0), (0, 2), (1, 2), (2, 1))]
            wx, wy, wz = c[0] - c[1], c[2] - c[3], c[4] - c[5]      # หมุนวนเสริม
            m = np.sqrt(wx ** 2 + wy ** 2 + wz ** 2)
            g = [np.gradient(m, axis=a) for a in (0, 1, 2)]
            q = np.sqrt(sum(v * v for v in g)) + 1e-4
            nz, ny, nx = (v / q for v in g)
            e = .42
            vel[2] += e * (ny * wz - nz * wy) * dt; vel[1] += e * (nz * wx - nx * wz) * dt; vel[0] += e * (nx * wy - ny * wx) * dt
            F = [np.fft.rfftn(v) for v in vel]
            P = (KZ * F[0] + KY * F[1] + KX * F[2]) / K2
            vel = [np.fft.irfftn(f - q_ * P, s=N).astype(np.float32) for f, q_ in zip(F, (KZ, KY, KX))]
            sp = 1 - .5 * np.clip((Z - 78) / 20, 0, 1) - .25 * np.clip((4 - Z) / 4, 0, 1)
            vel = [v * sp * .995 for v in vel]
            old = [adv(v, dt) for v in vel]
            T = np.clip(adv(T, dt) - (.013 + .020 * (1 - np.clip(T, 0, 1))) * dt, 0, 1.3)
            vel = old
        if st >= f0:
            t = np.clip(T, 0, 1.15)
            den = np.clip((t - .10) / .9, 0, 1) ** 1.35
            I = den.sum(1) / 9.5                                    # ความร้อนสะสมตามแนวมอง
            heat = (den * t).sum(1) / (den.sum(1) + 1e-3)
            r = np.clip(I * 2.6, 0, 1.6)
            v = r * np.clip(heat * 1.25, .3, 1.2)
            rgb = np.stack([1 - np.exp(-v * 2.6), 1 - np.exp(-v ** 1.7 * 1.25), 1 - np.exp(-v ** 3.0 * .42)], -1)
            im = Image.fromarray((np.clip(rgb[4:94], 0, 1)[::-1] * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
            L.append(np.asarray(im).astype(np.float32))
    ed = np.minimum(1, np.minimum(np.arange(W), W - 1 - np.arange(W)) / 10)[None, :, None] * np.minimum(1, np.arange(H) / 24)[:, None, None]
    L = [a * ed for a in L]
    for i in range(8):                                             # ต่อท้ายเข้าหัว วนไม่สะดุด
        t = i / 8
        L[i] = L[i] * t + L[n + i] * (1 - t)
    G = np.concatenate([np.concatenate(L[r * 8:r * 8 + 8], 1) for r in range(n // 8)], 0)
    Image.fromarray(np.clip(G, 0, 255).astype(np.uint8)).save(os.path.join(out, "tx_fire.webp"), "WEBP", quality=88, method=6)
