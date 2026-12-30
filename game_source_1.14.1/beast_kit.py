# beast_kit.py : ปั้นสัตว์ด้วยมวลกล้ามเนื้อเชื่อมเนียน (SDF) + เครื่องแต่งแนบผิว + แพ็กเข้าเกม
# หน่วยขณะปั้น = พิกเซลของภาพ ref ด้านข้าง (px ไปหน้า, py ลงล่าง) ข้าง x = พิกเซลจากกึ่งกลางภาพด้านหน้า
import bpy, math, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

KIND = ['eye', 'cloth', 'leather', 'metal', 'gold', 'mail', 'scale', 'brocade', 'hair', 'straw', 'fur', 'hide', 'quilt', 'wood']


def srgb(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


class Sculpt:
    def __init__(s, box, vox):
        s.lo = np.array([b[0] for b in box], np.float32)
        s.vox = vox
        n = [int((b[1] - b[0]) / vox) + 1 for b in box]
        s.ax = [np.arange(n[i], dtype=np.float32) * vox + s.lo[i] for i in range(3)]
        s.d = np.full(n, 1e3, np.float32)

    def _seg(s, a, b, k, cut, side):
        """a,b = (px, py, x, รัศมีในระนาบข้าง, รัศมีด้านข้าง)"""
        A, B = np.array([a[2] * side, a[1], a[0]], float), np.array([b[2] * side, b[1], b[0]], float)
        R = max(a[3], b[3], a[4], b[4]) + 2.5 * k + 2
        ix = []
        for i in range(3):
            m = np.where((s.ax[i] >= min(A[i], B[i]) - R) & (s.ax[i] <= max(A[i], B[i]) + R))[0]
            if not len(m):
                return
            ix.append(slice(m[0], m[-1] + 1))
        X, Y, Z = np.meshgrid(*[s.ax[i][ix[i]] for i in range(3)], indexing="ij", sparse=True)
        D = B - A
        L = max(1e-6, float(D @ D))
        t = np.clip(((X - A[0]) * D[0] + (Y - A[1]) * D[1] + (Z - A[2]) * D[2]) / L, 0, 1)
        r = a[3] + (b[3] - a[3]) * t
        f = a[3] / a[4] + (b[3] / b[4] - a[3] / a[4]) * t
        qx, qy, qz = (X - A[0] - D[0] * t) * f, Y - A[1] - D[1] * t, Z - A[2] - D[2] * t
        q = np.sqrt(qx * qx + qy * qy + qz * qz) + 1e-6
        d = (q - r) * q / (np.sqrt((qx * f) ** 2 + qy * qy + qz * qz) + 1e-6)
        o = s.d[tuple(ix)]
        if cut:
            h = np.maximum(k - np.abs(o + d), 0) / k
            o[...] = np.maximum(o, -d) + h * h * k / 4
        else:
            h = np.maximum(k - np.abs(o - d), 0) / k
            o[...] = np.minimum(o, d) - h * h * k / 4

    def chain(s, pts, k=14, cut=False):
        pts = [(*p, p[3]) if len(p) == 4 else p for p in pts]
        for sd in ((1, -1) if any(abs(p[2]) > .01 for p in pts) else (1,)):
            for a, b in zip(pts, pts[1:] if len(pts) > 1 else pts):
                s._seg(a, b, k, cut, sd)

    def ground(s, y):
        s.d = np.maximum(s.d, (s.ax[1] - y)[None, :, None])

    def mesh(s):
        """surface nets"""
        d = s.d
        n = d.shape
        sg = d < 0
        cr = np.zeros([k - 1 for k in n], np.int16)
        P = np.zeros([k - 1 for k in n] + [3], np.float32)
        E = []
        for a in range(3):
            b, c = [i for i in range(3) if i != a]
            s0, s1 = [slice(None)] * 3, [slice(None)] * 3
            s0[a], s1[a] = slice(0, -1), slice(1, None)
            x = sg[tuple(s0)] != sg[tuple(s1)]
            I = np.argwhere(x)
            t = d[tuple(s0)][x] / (d[tuple(s0)][x] - d[tuple(s1)][x])
            pt = I.astype(np.float32)
            pt[:, a] += t
            for db in (0, -1):
                for dc in (0, -1):
                    J = I.copy()
                    J[:, b] += db
                    J[:, c] += dc
                    ok = (J >= 0).all(1) & (J < np.array(cr.shape)).all(1)
                    np.add.at(cr, tuple(J[ok].T), 1)
                    np.add.at(P, tuple(J[ok].T), pt[ok])
            E.append((a, b, c, I, sg[tuple(s0)][x]))
        act = cr > 0
        id_ = np.full(cr.shape, -1, np.int64)
        id_[act] = np.arange(act.sum())
        V = P[act] / cr[act][:, None] * s.vox + s.lo
        F = []
        for a, b, c, I, inn in E:
            ok = (I[:, b] > 0) & (I[:, c] > 0) & (I[:, b] < n[b] - 1) & (I[:, c] < n[c] - 1)
            I, inn = I[ok], inn[ok]
            g = lambda db, dc: id_[tuple(np.where(np.arange(3) == b, I + db, np.where(np.arange(3) == c, I + dc, I)).T)]
            q = np.c_[g(-1, -1), g(0, -1), g(0, 0), g(-1, 0)]
            fl = inn if a != 1 else ~inn
            F.append(np.where(fl[:, None], q, q[:, ::-1]))
        return V, np.concatenate(F)


def new_mesh(name, V, F):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V] if not isinstance(V, np.ndarray) else V.tolist(), [], F.tolist() if isinstance(F, np.ndarray) else F)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return me


def vnorm(me):
    n = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("normal", n)
    return n.reshape(-1, 3)


def vco(me):
    n = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", n)
    return n.reshape(-1, 3)


def smooth_field(V, F, W, it):
    e = np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])])
    dg = np.maximum(np.bincount(e.ravel(), minlength=len(V)), 1)[:, None]
    for _ in range(it):
        S = np.zeros_like(W)
        np.add.at(S, e[:, 0], W[e[:, 1]])
        np.add.at(S, e[:, 1], W[e[:, 0]])
        W = W * .35 + S / dg * .65
    return W


class Beast:
    """V ในหน่วยเมตร แกนเกม: x ข้าง, y ขึ้น, z หน้า"""
    def __init__(s, name, ox, gy, ppm, bones):
        s.name, s.ox, s.gy, s.ppm = name, ox, gy, ppm
        s.bn = [b[0] for b in bones]
        s.par = [b[1] for b in bones]
        s.J = {b[0]: s.g(*b[2]) for b in bones}
        s.seg = {b[0]: ([s.g(*p) for p in b[3]], b[4]) for b in bones}
        s.parts = []

    def g(s, px, py, x=0):
        return np.array([x / s.ppm, (s.gy - py) / s.ppm, (s.ox - px) / s.ppm])

    def skin(s, sc, paint, kind, tris):
        V, F = sc.mesh()
        V = np.c_[V[:, 0] / s.ppm, (s.gy - V[:, 1]) / s.ppm, (s.ox - V[:, 2]) / s.ppm].astype(np.float32)
        me = new_mesh(s.name + "_high", V, F)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # ทิ้งเศษที่หลุดจากตัว
        seen, best = set(), []
        for v in bm.verts:
            if v.index in seen:
                continue
            st, isl = [v], []
            seen.add(v.index)
            while st:
                u = st.pop()
                isl.append(u)
                for e in u.link_edges:
                    w = e.other_vert(u)
                    if w.index not in seen:
                        seen.add(w.index)
                        st.append(w)
            if len(isl) > len(best):
                best = isl
        ks = set(best)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in ks], context="VERTS")
        bm.to_mesh(me)
        bm.free()
        s.high = me
        s.HV, s.HF = vco(me), np.array([list(p.vertices) for p in me.polygons])
        s.HV = smooth_field(s.HV, s.HF, s.HV, 1)
        me.vertices.foreach_set("co", s.HV.ravel())
        me.update()
        s.HN = vnorm(me)
        s.bvh = BVHTree.FromPolygons(s.HV.tolist(), s.HF.tolist())
        # น้ำหนักกระดูก: ใกล้แกนไหนที่สุด แล้วเกลี่ย
        ds = []
        for b in s.bn:
            pts, r = s.seg[b]
            dd = np.full(len(s.HV), 1e3)
            for a, c in zip(pts, pts[1:]):
                D = c - a
                t = np.clip(((s.HV - a) @ D) / max(1e-9, D @ D), 0, 1)
                dd = np.minimum(dd, np.linalg.norm(s.HV - a - D * t[:, None], axis=1))
            ds.append(dd / (r / s.ppm))
        k = np.argmin(np.array(ds), 0)
        W = np.eye(len(s.bn), dtype=np.float32)[k]
        s.HW = smooth_field(s.HV, s.HF, W, 26)
        s.kd = KDTree(len(s.HV))
        for i, v in enumerate(s.HV):
            s.kd.insert(v, i)
        s.kd.balance()
        s.HC = paint(s.HV, s.HN)
        s.body = {}
        for lod, n in enumerate(tris):
            o = bpy.data.objects.new("_dec", me.copy())
            bpy.context.scene.collection.objects.link(o)
            m = o.modifiers.new("d", "DECIMATE")
            m.ratio = n / (2 * len(s.HF))
            dg = bpy.context.evaluated_depsgraph_get()
            m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            bpy.data.objects.remove(o)
            m2.calc_loop_triangles()
            f = np.array([t.vertices for t in m2.loop_triangles])
            v = vco(m2)
            ix = np.array([s.kd.find(p)[1] for p in v])
            # UV ฉายกล่องต่อหน้า
            fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
            ax = np.abs(fn).argmax(1)
            key = f.ravel() * 3 + np.repeat(ax, 3)
            q, inv = np.unique(key, return_inverse=True)
            vi, a = q // 3, q % 3
            p = v[vi]
            U = np.where((a == 0)[:, None], p[:, [2, 1]], np.where((a == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]]))
            hi = ix[vi]
            s.body[lod] = dict(P=p, N=s.HN[hi], U=U, C=s.HC[hi], W=s.HW[hi], K=np.full(len(p), KIND.index(kind)), F=inv.reshape(-1, 3))

    # ---------- เครื่องแต่ง ----------
    def add(s, piece, V, F, U, col, kind, bind="skin", thick=0, close=True):
        V = np.asarray(V, float)
        U = np.asarray(U, float) if U is not None else np.zeros((len(V), 2))
        F = [tuple(f) for f in F]
        if isinstance(col, str):
            col = srgb(col)
        C = np.broadcast_to(np.asarray(col, float), (len(V), 3)).copy()
        me = new_mesh("_t", V, F)
        if thick:
            n = vnorm(me)
            m = len(V)
            cnt = {}
            for f in F:
                for a, b in zip(f, f[1:] + f[:1]):
                    cnt[(a, b)] = 1
            rim = [(a, b) for a, b in cnt if (b, a) not in cnt]
            V = np.r_[V, V - n * thick]
            F = F + [tuple(i + m for i in f[::-1]) for f in F] + [(b, a, a + m, b + m) for a, b in rim]
            U, C = np.r_[U, U], np.r_[C, C * .7]
        s.parts.append(dict(piece=piece, V=V, F=F, U=U, C=C, kind=kind, bind=bind))

    def grid(s, piece, G, col, kind, bind="skin", thick=.008, us=1, loop=False, flip=None, out=None):
        G = np.asarray(G, float)
        a, b = G.shape[:2]
        V = G.reshape(-1, 3)
        F = [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(b if loop else b - 1)]
        c = V.mean(0) if out is None else np.asarray(out, float)
        sg = 0
        for f in F:
            n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) + np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[0]])
            sg += n @ (V[f[0]] - c)
        if sg < 0:
            F = [f[::-1] for f in F]
        du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))]
        dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]
        U = [(du[j] * us, dv[i] * us) for i in range(a) for j in range(b)]
        s.add(piece, V, F, U, col, kind, bind, thick)

    def tube(s, piece, pts, r, col, kind, bind="skin", seg=8, flat=1, sub=1, twist=0):
        P = np.asarray(pts, float)
        r = np.broadcast_to(np.asarray(r, float), (len(P),)) if np.ndim(r) == 0 or len(r) == len(P) else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r)
        if sub > 1:
            P, r = crom(P, sub), np.interp(np.linspace(0, 1, (len(P) - 1) * sub + 1), np.linspace(0, 1, len(P)), r)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        n = np.cross(T[0], [1, 0, 0] if abs(T[0][0]) < .8 else [0, 1, 0])
        G = []
        for i in range(len(P)):
            n = n - T[i] * (n @ T[i])
            n /= np.linalg.norm(n) + 1e-9
            b = np.cross(T[i], n)
            G.append([P[i] + r[i] * (math.cos(a) * n * flat + math.sin(a) * b) for a in (2 * math.pi * j / seg + twist * i for j in range(seg))])
        V = [v for g in G for v in g] + [P[0], P[-1]]
        m = len(G)
        F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(m - 1) for j in range(seg)]
        F += [((j + 1) % seg, j, m * seg) for j in range(seg)] + [((m - 1) * seg + j, (m - 1) * seg + (j + 1) % seg, m * seg + 1) for j in range(seg)]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        R = float(r.max())
        U = [(j / seg * 6.3 * R, L[i]) for i in range(m) for j in range(seg)] + [(0, 0), (0, L[-1])]
        s.add(piece, V, F, U, col, kind, bind)

    def lathe(s, piece, prof, o, col, kind, bind="body", seg=16, ax=(0, 1, 0), sx=1):
        ax = np.asarray(ax, float) / np.linalg.norm(ax)
        n = np.cross(ax, [0, 0, 1] if abs(ax[2]) < .8 else [1, 0, 0])
        n /= np.linalg.norm(n)
        b = np.cross(ax, n)
        G = [[np.asarray(o) + ax * h + r * (math.cos(a) * n * sx + math.sin(a) * b) for a in (2 * math.pi * j / seg for j in range(seg))] for r, h in prof]
        V = [v for g in G for v in g]
        F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(G) - 1) for j in range(seg)]
        t = sum((np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ (V[f[0]] - np.asarray(o) - ax * prof[len(prof) // 2][1])) for f in F)
        if t < 0:
            F = [f[::-1] for f in F]
        R = max(r for r, _ in prof)
        s.add(piece, V, F, [(j / seg * 6.3 * R, h) for r, h in prof for j in range(seg)], col, kind, bind)

    def box(s, piece, c, sz, col, kind, bind="body", M=None, bev=.12):
        h = np.asarray(sz) / 2
        b = min(h) * bev * 2
        V, F, U = [], [], []
        for a in range(3):
            for sg in (1, -1):
                i, j = (a + 1) % 3, (a + 2) % 3
                q = []
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3)
                    p[a], p[i], p[j] = sg * h[a], u * (h[i] - b), v * (h[j] - b)
                    q.append(p)
                n = len(V)
                V += q
                U += [(p[j], p[i]) if a != 1 else (p[0], p[2]) for p in q]
                F.append((n, n + 1, n + 2, n + 3) if sg > 0 else (n + 3, n + 2, n + 1, n))
        V = np.array(V)
        # ลบมุม
        from mathutils import geometry  # noqa
        ed = []
        for x in range(24):
            for y in range(24):
                pass
        idx = {}
        for k, p in enumerate(V):
            idx.setdefault(tuple(np.sign(p).astype(int)), []).append(k)
        F += [tuple(q) for q in idx.values()]
        for a in range(3):
            i, j = (a + 1) % 3, (a + 2) % 3
            for u in (1, -1):
                for v in (1, -1):
                    e = []
                    for w in (1, -1):
                        kk = [0, 0, 0]
                        kk[a], kk[i], kk[j] = w, u, v
                        q = [k for k in idx[tuple(kk)] if abs(abs(V[k][a]) - h[a]) > 1e-9]
                        e.append(sorted(q, key=lambda k: abs(V[k][i])))
                    F.append((e[0][0], e[0][1], e[1][1], e[1][0]))
        F2 = []
        for f in F:
            p = V[list(f)]
            n = np.cross(p[1] - p[0], p[2] - p[0])
            F2.append(f if n @ p.mean(0) > 0 else f[::-1])
        if M is not None:
            V = V @ np.asarray(M).T
        s.add(piece, V + np.asarray(c), F2, U, col, kind, bind)

    def ray(s, o, d):
        """ผิวชั้นนอกสุดตามแนวรังสี"""
        o, d = np.asarray(o, float), np.asarray(d, float)
        d = d / np.linalg.norm(d)
        far = o + d * 6
        h = s.bvh.ray_cast(Vector(far), Vector(-d), 6)
        return (np.array(h[0]), np.array(h[1])) if h[0] else (o, d)

    def near(s, p):
        h = s.bvh.find_nearest(Vector(p))
        n = np.array(h[1])
        return np.array(h[0]), n

    def drape(s, z0, z1, a0, a1, nz, na, cy, off, drop=0, sag=None):
        """ผ้าพาดหลัง: ทุก z ยิงรังสีรอบแกนลำตัวจากมุม a0 ถึง a1 (0=บน) ต่อด้วยชายห้อยตรงยาว drop"""
        G = []
        for z in np.linspace(z0, z1, nz):
            c = np.array([0, cy, z])
            row = []
            for a in np.linspace(a0, a1, na):
                d = np.array([math.sin(a), math.cos(a), 0])
                h, n = s.ray(c, d)
                row.append(h + d * off)
            row = np.array(row)
            G.append(row)
        return np.array(G)

    def strap(s, piece, pts, w, col, kind="leather", off=.006, n=30, thick=.008, bind="skin", up=None, loop=False, stud=None):
        """สายหนังแนบผิว pts = จุดโดยประมาณในหน่วยเมตร"""
        P = crom(np.asarray(pts, float), max(2, n // (len(pts) - 1)))
        Q, N = zip(*[s.near(p) for p in P])
        Q, N = np.array(Q), np.array(N)
        for _ in range(3):
            Q[1:-1] = Q[1:-1] * .4 + (Q[:-2] + Q[2:]) * .3
            N[1:-1] = N[1:-1] * .4 + (N[:-2] + N[2:]) * .3
        N /= np.linalg.norm(N, axis=1)[:, None]
        T = np.gradient(Q, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        B = np.cross(T, N)
        B /= np.linalg.norm(B, axis=1)[:, None] + 1e-9
        G = np.array([[Q[i] + N[i] * (off + thick) + B[i] * w * t - N[i] * abs(t) ** 3 * .003 for t in (-.5, -.42, 0, .42, .5)] for i in range(len(Q))])
        s.grid(piece, G, col, kind, bind, thick, out=Q.mean(0) - N.mean(0) * 3)
        if stud:
            for i in range(2, len(Q) - 2, stud[0]):
                s.stud(piece, Q[i] + N[i] * (off + thick), N[i], stud[1], bind)
        return Q + N * (off + thick), N, B

    def stud(s, piece, p, n, r, bind="skin", col="#e9b44c"):
        s.lathe(piece, [(r, -.001), (r * .96, r * .22), (r * .62, r * .34), (r * .56, r * .5), (r * .3, r * .72), (.0005, r * .78)], p, col, "metal", bind, 10, n)

    def bell(s, piece, p, h, bind="skin", tassel=None):
        r = h * .42
        s.tube(piece, [p, p - [0, h * .3, 0]], h * .06, "#caa050", "metal", bind, 5)
        s.lathe(piece, [(.001, -h * .25), (r * .5, -h * .28), (r * .62, -h * .45), (r * .72, -h * .85), (r, -h * 1.08), (r * .98, -h * 1.12), (r * .8, -h * 1.1), (r * .5, -h * .7)], p, "#e0aa48", "metal", bind, 12)
        s.lathe(piece, [(.001, -h * 1.02), (r * .3, -h * 1.1), (r * .3, -h * 1.22), (.001, -h * 1.3)], p, "#a87a34", "metal", bind, 6)
        if tassel:
            s.tuft(piece, p - [0, h * 1.1, 0], tassel[0], tassel[1], bind)

    def tuft(s, piece, p, L, col, bind="skin", n=9, r=.16, seed=2):
        """พู่ขนทรงหยดน้ำ"""
        s.lathe(piece, [(.001, 0), (L * r * .5, -L * .03), (L * r * .95, -L * .3), (L * r, -L * .5), (L * r * .8, -L * .78), (.001, -L * .98)], p, np.asarray(srgb(col)) * .7, "hair", bind, 10)
        R = random.Random(seed)
        for i in range(n):
            a = 6.283 * i / n + R.random() * .4
            d = np.array([math.cos(a), 0, math.sin(a)])
            l = L * R.uniform(.9, 1.12)
            s.tube(piece, [p + d * L * r * .4, p + d * L * r * 1.05 - [0, l * .4, 0], p + d * L * r * .85 - [0, l * .75, 0], p + d * L * r * R.uniform(.2, .6) - [0, l, 0]], [L * .04, L * .055, L * .045, L * .004], np.asarray(srgb(col)) * R.uniform(.8, 1.15), "hair", bind, 5, sub=2)

    def finish(s, ao=26):
        """รวม ใส่เงาซอก ผูกน้ำหนัก"""
        dirs, R = [], random.Random(5)
        while len(dirs) < ao:
            d = np.array([R.gauss(0, 1) for _ in range(3)])
            dirs.append(d / np.linalg.norm(d))
        groups = {}
        for q in s.parts:
            groups.setdefault(q["piece"], []).append(q)
        allV, allF = [s.HV[::1]], [s.HF]
        base = len(s.HV)
        full = {}
        for g, L in groups.items():
            V, F, U, C, K, W, n = [], [], [], [], [], [], 0
            for q in L:
                V.append(q["V"])
                F += [tuple(i + n for i in f) for f in q["F"]]
                U.append(q["U"])
                C.append(q["C"])
                K.append(np.full(len(q["V"]), KIND.index(q["kind"])))
                if q["bind"] == "skin":
                    w = np.array([s.HW[s.kd.find(p)[1]] for p in q["V"]])
                elif isinstance(q["bind"], str):
                    w = np.tile(np.eye(len(s.bn))[s.bn.index(q["bind"])], (len(q["V"]), 1))
                else:
                    w = q["bind"](q["V"])
                W.append(w)
                n += len(q["V"])
            full[g] = dict(V=np.concatenate(V), F=F, U=np.concatenate(U), C=np.concatenate(C), K=np.concatenate(K), W=np.concatenate(W))
        F0 = [tuple(f) for f in s.HF.tolist()]
        bt = lambda gs: BVHTree.FromPolygons(np.concatenate([s.HV] + [full[g]["V"] for g in gs]).tolist(), F0 + [tuple(i + o for i in f) for g, o in zip(gs, np.cumsum([base] + [len(full[g]["V"]) for g in gs])) for f in full[g]["F"]])
        allb = bt(list(full))
        bare = BVHTree.FromPolygons(s.HV.tolist(), F0)
        lim = s.ppm and (1.0 if s.name == "elephant" else .5)

        def occ(P, N, t):
            o = np.zeros(len(P))
            for i, (p, n) in enumerate(zip(P, N)):
                k = m = 0
                for d in dirs:
                    c = float(d @ n)
                    if c < .08:
                        continue
                    m += c
                    if t.ray_cast(Vector(p + n * .006), Vector(d), lim)[0]:
                        k += c
                o[i] = 1 - k / max(m, .01)
            return o
        s.out = {}
        for lod, b in s.body.items():
            b["C"] = b["C"] * (.45 + .55 * occ(b["P"], b["N"], bare)[:, None])
        for g, q in full.items():
            me = new_mesh(f"{s.name}_{g}", q["V"], q["F"])
            me.set_sharp_from_angle(angle=math.radians(42))
            me.calc_loop_triangles()
            nl = len(me.loops)
            cn = np.empty(nl * 3, np.float32)
            me.corner_normals.foreach_get("vector", cn)
            cn = cn.reshape(-1, 3)
            vi = np.empty(nl, int)
            me.loops.foreach_get("vertex_index", vi)
            key = np.c_[vi, np.round(cn * 40).astype(int)]
            _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            T = np.array([t.loops for t in me.loop_triangles])
            v = vi[first]
            a = occ(q["V"][v], cn[first], allb)
            s.out[g] = dict(P=q["V"][v], N=cn[first], U=q["U"][v], C=q["C"][v] * (.38 + .62 * a[:, None]), W=q["W"][v], K=q["K"][v], F=inv.reshape(-1)[T])
        return s

    def packed(s, q, k):
        W = q["W"]
        o = np.argsort(-W, 1)[:, :4]
        w = np.take_along_axis(W, o, 1)
        w = w / np.maximum(w.sum(1, keepdims=True), 1e-6)
        w = np.round(w * 255).astype(int)
        w[:, 0] += 255 - w.sum(1)
        n = q["N"] / (np.linalg.norm(q["N"], axis=1)[:, None] + 1e-9)
        return dict(p=np.round(q["P"] * k).astype("<i2"), n=np.round(n * 127).astype("i1"), u=q["U"].astype("<f4"), c=np.clip(np.round(np.sqrt(np.clip(q["C"], 0, 1)) * 255), 0, 255).astype("u1"), j=np.pad(o, ((0, 0), (0, max(0, 4 - o.shape[1])))).astype("u1"), w=w.astype("u1"), k=q["K"].astype("u1"), i=q["F"].ravel().astype("<u2" if len(q["P"]) < 65536 else "<u4"))

    def to_blend(s):
        """วัตถุสำหรับเปิดดูใน Blender (z ขึ้น หันหน้า -Y) พร้อมกระดูก"""
        c = bpy.data.collections.new(s.name.upper())
        bpy.context.scene.collection.children.link(c)
        B = lambda P: np.c_[P[:, 0], -P[:, 2], P[:, 1]]
        ar = bpy.data.objects.new(s.name + "_rig", bpy.data.armatures.new(s.name + "_rig"))
        c.objects.link(ar)
        bpy.context.view_layer.objects.active = ar
        bpy.ops.object.mode_set(mode="EDIT")
        for b in s.bn:
            e = ar.data.edit_bones.new(b)
            p = s.seg[b][0]
            e.head, e.tail = B(s.J[b][None])[0], B(np.array(p[-1])[None])[0]
            if (e.tail - e.head).length < .02:
                e.tail = e.head + Vector((0, 0, .1))
        for b, p in zip(s.bn, s.par):
            if p:
                ar.data.edit_bones[b].parent = ar.data.edit_bones[p]
        bpy.ops.object.mode_set(mode="OBJECT")
        mats = {}
        look = dict(metal=(.85, .35), gold=(.9, .3), scale=(.8, .38), mail=(.8, .45), eye=(0, .12), leather=(0, .55), hair=(0, .5), fur=(0, .55))
        for n, q in [("body", s.body[0])] + list(s.out.items()):
            me = new_mesh(f"{s.name}_{n}", B(q["P"]), q["F"])
            uv = me.uv_layers.new(name="UVMap")
            uv.data.foreach_set("uv", q["U"][q["F"].ravel()].astype(np.float32).ravel())
            ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
            ca.data.foreach_set("color", np.c_[q["C"], np.ones(len(q["C"]))].astype(np.float32).ravel())
            ks = sorted(set(q["K"].tolist()))
            for k in ks:
                kn = KIND[k]
                if kn not in mats:
                    m = mats[kn] = bpy.data.materials.new(f"M_{s.name}_{kn}")
                    nt = m.node_tree
                    bs = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
                    a = nt.nodes.new("ShaderNodeVertexColor")
                    a.layer_name = "Col"
                    nt.links.new(a.outputs["Color"], bs.inputs["Base Color"])
                    mt, ro = look.get(kn, (0, .8))
                    bs.inputs["Metallic"].default_value, bs.inputs["Roughness"].default_value = mt, ro
                me.materials.append(mats[kn])
            me.polygons.foreach_set("material_index", [ks.index(int(q["K"][f[0]])) for f in q["F"]])
            nn = q["N"] / (np.linalg.norm(q["N"], axis=1)[:, None] + 1e-9)
            me.normals_split_custom_set_from_vertices(B(nn).tolist())
            o = bpy.data.objects.new(f"{s.name}_{n}", me)
            c.objects.link(o)
            for i, b in enumerate(s.bn):
                g = o.vertex_groups.new(name=b)
                for v in np.where(q["W"][:, i] > .004)[0]:
                    g.add([int(v)], float(q["W"][v, i]), "REPLACE")
            o.parent = ar
            o.modifiers.new("Armature", "ARMATURE").object = ar
        return c


def crom(P, sub):
    P = np.asarray(P, float)
    Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]
    o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(sub) / sub:
            o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-1]])


def noise3(P, f, seed=0):
    r = np.random.RandomState(seed)
    o = 0
    for i in range(7):
        k = r.normal(size=3)
        k = k / np.linalg.norm(k) * f * r.uniform(.6, 1.6)
        o = o + np.sin(P @ k + r.uniform(0, 6.28))
    return o / 3.2
