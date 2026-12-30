# char_body.py : ร่างฐานตัวละคร จาก Human Base Meshes v1.4.1 (Blender Studio, CC0)
# ปรับสัดส่วน ใส่กระดูกชุดเดียวกับเกม กำมือ เบค normal แล้วระบายผิวด้วยแผนที่ตำแหน่ง
# ใช้คู่กับ ayu_kit.py : prep('male', path_to_base_blend) -> คืนข้อมูลข้อต่อ
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise as mnoise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

BONES = [("hips", None), ("spine", "hips"), ("chest", "spine"), ("head", "chest"), ("armL", "chest"), ("foreL", "armL"), ("handL", "foreL"), ("armR", "chest"), ("foreR", "armR"), ("handR", "foreR"),
         ("thighL", "hips"), ("shinL", "thighL"), ("footL", "shinL"), ("thighR", "hips"), ("shinR", "thighR"), ("footR", "shinR")]
# ตำแหน่งเดาแรกของข้อ (ซ้ายของตัวละคร = +X) แล้วขยับเข้ากลางเนื้อด้วยค่าเฉลี่ยหน้าตัด
GUESS = {"male": dict(arm=(.175, .0, 1.345), fore=(.300, .01, 1.09), hand=(.378, -.03, .872), tip=(.43, -.05, .72), thigh=(.095, 0, .885), shin=(.128, 0, .475), foot=(.165, .02, .095), hips=.93, spine=1.03, chest=1.19, neck=1.435),
         "female": dict(arm=(.150, .0, 1.31), fore=(.255, .01, 1.075), hand=(.345, -.03, .875), tip=(.40, -.05, .74), thigh=(.090, 0, .865), shin=(.105, 0, .47), foot=(.128, .02, .09), hips=.91, spine=1.01, chest=1.17, neck=1.405)}


def get_np(me):
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(np.float64)


def set_np(me, a):
    me.vertices.foreach_set("co", a.astype(np.float32).ravel())
    me.update()


def section_center(P, p, d, half=.012, rad=.085):
    p, d = np.array(p), np.array(d) / np.linalg.norm(d)
    r = P - p
    t = r @ d
    m = (np.abs(t) < half) & (np.linalg.norm(r - np.outer(t, d), axis=1) < rad)
    q = P[m]
    return tuple((q.min(0) + q.max(0)) / 2) if m.sum() > 8 else tuple(p)


def g(P, c, r):
    return np.exp(-((P - np.array(c)) ** 2).sum(1) / (2 * r * r))


def thai_face(P, sex):
    """ปรับโครงหน้า: สันจมูกเตี้ยลง ปีกจมูกกว้างขึ้น โหนกแก้มเด่น คางมน ริมฝีปากอิ่ม"""
    f = P[(np.abs(P[:, 0]) < .012) & (P[:, 2] > 1.45)]
    tip = f[np.argmin(f[:, 1])]                           # ปลายจมูก = จุดหน้าสุดกลางหน้า
    tx, ty, tz = 0.0, tip[1], tip[2]
    P = P.copy()
    w = g(P, (0, ty + .012, tz + .032), .013)
    P[:, 1] += w * .0045                                  # สันจมูก
    P[:, 1] += g(P, (0, ty, tz), .010) * .0035            # ปลายจมูก
    for s in (-1, 1):
        w = g(P, (s * .016, ty + .018, tz - .006), .009)
        P[:, 0] += s * w * .0034
        w = g(P, (s * .056, ty + .045, tz + .012), .020)
        P[:, 0] += s * w * .0035
        P[:, 1] -= w * .0025
        w = g(P, (s * .032, ty + .022, tz + .043), .008)   # เปลือกตาบน
        P[:, 2] -= w * .0030                               # หนังตาบนผ่อนลง ไม่เบิกตา
        w = g(P, (s * .032, ty + .020, tz + .024), .007)   # หนังตาล่างยกเล็กน้อย
        P[:, 2] += w * .0010
        w = g(P, (s * .026, ty + .022, tz - .036), .0065)  # มุมปากยกขึ้น หน้าไม่บึ้ง
        P[:, 2] += w * .0022
        w = g(P, (s * .034, ty + .024, tz - .022), .012)   # ร่องแก้มอ่อนลง
        P[:, 1] -= w * .0012
    P[:, 1] -= g(P, (0, ty + .018, tz - .032), .015) * .002
    P[:, 0] *= 1 + .03 * np.exp(-((P[:, 2] - (tz - .05)) / .03) ** 2) * (P[:, 2] > 1.42)
    return P, (tx, ty, tz)


def grip(P, W, wrist, tip, side=1, amount=1.0):
    """งอนิ้วกำด้าม โดยม้วนส่วนที่เลยข้อนิ้วรอบแกนขวางฝ่ามือ"""
    wrist, tip = np.array(wrist), np.array(tip)
    H = W > .5
    Q = P[H]
    d = tip - wrist
    L = np.linalg.norm(d)
    d /= L
    r = Q - wrist
    far = r @ d > .06
    C = Q[far] - Q[far].mean(0)                           # แกนฝ่ามือจากการกระจายของจุด
    _, _, V = np.linalg.svd(C - np.outer(C @ d, d), full_matrices=False)
    wd = V[0] - d * (V[0] @ d)
    wd /= np.linalg.norm(wd)
    n = np.cross(d, wd)
    if n[0] * side > 0:                                   # n ชี้เข้าฝ่ามือ (เข้าหาลำตัว)
        n = -n
    s, u, h = r @ d, r @ wd, r @ n
    if u[s < .09][np.argmax(np.abs(u[s < .09]))] < 0:
        wd, u = -wd, -u                                   # u บวก = ฝั่งนิ้วโป้ง
    k = .094
    thumb = np.clip((u - .030) / .012, 0, 1) * np.clip((.135 - s) / .02, 0, 1)
    c = np.median(h[(s > .07) & (s < .09)])
    R = .012
    top = c + .013
    th = np.clip((s - k) / (R + .011), 0, 3.7) * amount
    ex = np.maximum(0, s - k - 3.7 * (R + .011))
    rad = R + (top - h)
    s2 = np.where(s > k, k + rad * np.sin(th) + ex * np.cos(th), s)
    h2 = np.where(s > k, top + R - rad * np.cos(th) + ex * np.sin(th), h)
    t2 = np.clip((s - .055) / .07, 0, 1) * thumb           # นิ้วโป้งพับทับ
    s2 = s2 * (1 - thumb) + thumb * (s - .006 * t2)
    h2 = h2 * (1 - thumb) + thumb * (h + .040 * t2 ** 1.2)
    u2 = u * (1 - thumb) + thumb * (u - .030 * t2)
    P = P.copy()
    P[H] = wrist + np.outer(s2, d) + np.outer(u2, wd) + np.outer(h2, n)
    grip_c = wrist + d * (k - .004) + n * (top + R)
    return P, grip_c, wd


def seg_weights(P, J, sex):
    """น้ำหนักกระดูกจากระยะถึงแกนกระดูก แยกแขนออกจากลำตัวด้วยระนาบรักแร้ แล้วเกลี่ยตามผิว"""
    n = len(P)
    names = [b for b, _ in BONES]
    W = np.zeros((n, len(names)))
    ix = {b: i for i, b in enumerate(names)}
    ss = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    z = P[:, 2]
    core = np.zeros(n)
    a_sp, a_ch, a_hd = ss(z, J["hips"][2] + .03, J["spine"][2] + .05), ss(z, J["spine"][2] + .05, J["chest"][2] + .05), ss(z, J["head"][2] - .005, J["head"][2] + .05)
    B = {"hips": 1 - a_sp, "spine": a_sp * (1 - a_ch), "chest": a_ch * (1 - a_hd), "head": a_hd}
    for b, v in B.items():
        W[:, ix[b]] = v
    for s, q in ((1, "L"), (-1, "R")):
        sh, el, wr, tp = (np.array(J[k + q]) for k in ("arm", "fore", "hand", "tip"))
        d1 = (el - sh) / np.linalg.norm(el - sh)
        d2 = (wr - el) / np.linalg.norm(wr - el)
        t1, t2 = (P - sh) @ d1, (P - wr) @ d2
        far = np.linalg.norm((P - sh) - np.outer(np.clip(t1, 0, 9), d1), axis=1)
        out = s * P[:, 0]
        arm = ss(t1 + .35 * (out - abs(sh[0])), -.055, .060) * (out > abs(sh[0]) - .07) * (P[:, 2] < sh[2] + .12)
        pit = ss(out - (abs(sh[0]) + .012 - .10 * np.clip((P[:, 2] - sh[2]) / .1, -.3, 1)), -.022, .030)
        arm = np.where(P[:, 2] < sh[2] - .02, np.maximum(arm * pit, (far < .062) * pit * (t1 > .06)), arm)
        arm = np.where(out > abs(el[0]) - .055, 1, arm) * (P[:, 2] > wr[2] - .3)
        arm = np.where((out < abs(sh[0]) - .05), 0, arm)
        le = np.linalg.norm(el - sh)
        f = ss(t1, le - .035, le + .035) * (arm > .5)
        h = ss(t2, -.018, .012) * (arm > .5)
        W *= (1 - arm)[:, None]
        W[:, ix["arm" + q]] = arm * (1 - f)
        W[:, ix["fore" + q]] = arm * f * (1 - h)
        W[:, ix["hand" + q]] = arm * f * h
    legs = z < J["hips"][2] + .02
    for s, q in ((1, "L"), (-1, "R")):
        hp, kn, an = (np.array(J[k + q]) for k in ("thigh", "shin", "foot"))
        side = ss(s * P[:, 0], -.012, .012)
        noarm = 1 - W[:, [ix[b + q2] for b in ("arm", "fore", "hand") for q2 in "LR"]].sum(1)
        lg = ss(-z, -(hp[2] + .035), -(hp[2] - .075)) * side * legs * noarm
        k = ss(-z, -(kn[2] + .045), -(kn[2] - .045))
        a = ss(-z, -(an[2] + .022), -(an[2] - .022))
        W[:, ix["hips"]] *= 1 - lg
        W[:, ix["thigh" + q]], W[:, ix["shin" + q]], W[:, ix["foot" + q]] = lg * (1 - k), lg * k * (1 - a), lg * k * a
    W /= np.maximum(W.sum(1), 1e-9)[:, None]
    return W


def smooth_w(W, E, it=6, a=.5):
    d = np.zeros(len(W))
    np.add.at(d, E[:, 0], 1)
    np.add.at(d, E[:, 1], 1)
    for _ in range(it):
        S = np.zeros_like(W)
        np.add.at(S, E[:, 0], W[E[:, 1]])
        np.add.at(S, E[:, 1], W[E[:, 0]])
        W = W * (1 - a) + a * S / np.maximum(d, 1)[:, None]
    return W / W.sum(1, keepdims=True)


def pose(P, W, J, rot):
    """หมุนกระดูกตาม rot {ชื่อ: Quaternion ในแกนโลก} แล้วคืนผิวและข้อใหม่"""
    M = {}
    for b, p in BONES:
        L = Matrix.Translation(J[b]) @ rot.get(b, Quaternion()).to_matrix().to_4x4() @ Matrix.Translation(-Vector(J[b]))
        M[b] = (M[p] if p else Matrix()) @ L
    A = np.array([np.array(M[b])[:3] for b, _ in BONES])
    T = np.einsum("vb,bij->vij", W, A)
    out = np.einsum("vij,vj->vi", T, np.c_[P, np.ones(len(P))])
    J2 = {b: tuple((M[p] if p else Matrix()) @ Vector(J[b])) for b, p in BONES}
    for q in "LR":
        J2["tip" + q] = tuple(M["hand" + q] @ Vector(J["tip" + q]))
        J2["grip" + q] = tuple(M["hand" + q] @ Vector(J["grip" + q]))
    return out, J2


def pack_udim(me):
    """ต้นฉบับวาง UV หลายแผ่น (UDIM) ย้ายมารวมแผ่นเดียว: หัวได้พื้นที่มากที่สุด"""
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    ls = np.empty(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_start", ls)
    lt = np.empty(len(me.polygons), np.int64)
    me.polygons.foreach_get("loop_total", lt)
    pid = np.repeat(np.arange(len(ls)), lt)
    cen = np.zeros((len(ls), 2))
    np.add.at(cen, pid, uv)
    tile = np.floor(cen / lt[:, None]).astype(int)
    keys = sorted(map(tuple, np.unique(tile, axis=0)))
    P = get_np(me)
    face = int(np.argmin(np.where(P[:, 2] > P[:, 2].max() * .86, P[:, 1], 9)))   # จุดปลายจมูก
    vi = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", vi)
    hk = tuple(tile[pid[np.where(vi == face)[0][0]]])
    n = 6
    cells = [(i / n, j / n, 1 / n) for j in range(n) for i in range(n) if not (i < 3 and j < 3)]
    slot = [(0, 0, .5) if k == hk else cells.pop(0) for k in keys]              # หัวได้หนึ่งในสี่ของแผ่น
    out = uv.copy()
    for k, (x, y, sc) in zip(keys, slot):
        m = (tile == np.array(k)).all(1)[pid]
        out[m] = (uv[m] - np.array(k)) * sc * .985 + np.array([x, y]) + sc * .0075
    me.uv_layers[0].data.foreach_set("uv", out.astype(np.float32).ravel())


def prep(sex, base, name=None, height=None, level=3):
    nm = name or sex
    with bpy.data.libraries.load(base) as (s, t):
        t.objects = [f"GEO-body_{sex}_realistic", f"GEO-body_{sex}_realistic.eye.L", f"GEO-body_{sex}_realistic.eye.R"]
    ob, eL, eR = t.objects
    for o in t.objects:
        link(o, "STUDIO")
    bpy.context.view_layer.update()
    ox = ob.location.x
    mr = next(m for m in ob.modifiers if m.type == "MULTIRES")
    mr.levels = mr.render_levels = level
    bpy.context.view_layer.update()
    hi = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mr.levels = 0
    bpy.context.view_layer.update()
    lo = ob.data.copy()
    # ผิวระดับ 0 ต้องอยู่บนตำแหน่งจริงของผิวปั้น: จุดต้นฉบับคือ N จุดแรกของเมชละเอียด
    PH, PL = get_np(hi), None
    N = len(lo.vertices)
    PL = PH[:N].copy()
    eyes = [get_np(e.data) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation) - np.array([ox, 0, 0]) for e in (eL, eR)]
    G = GUESS[sex]
    sc = (height or PL[:, 2].max()) / PL[:, 2].max()
    J = {"hips": (0, .0, G["hips"]), "spine": (0, .005, G["spine"]), "chest": (0, .01, G["chest"]), "head": (0, .012, G["neck"])}
    dA, dF = np.subtract(G["fore"], G["arm"]), np.subtract(G["hand"], G["fore"])
    J["armL"] = section_center(PL, G["arm"], (1, 0, .0), .010, .10)
    J["armL"] = (G["arm"][0], J["armL"][1], G["arm"][2])
    J["foreL"] = section_center(PL, G["fore"], dA + dF)
    J["handL"] = section_center(PL, G["hand"], dF, rad=.06)
    hand = PL[(PL[:, 0] > G["hand"][0] - .02) & (PL[:, 2] < J["handL"][2])]
    J["tipL"] = tuple(hand[np.argmin(hand[:, 2])])
    J["thighL"] = (G["thigh"][0], section_center(PL, G["thigh"], (0, 0, 1), rad=.13)[1], G["thigh"][2])
    J["shinL"] = section_center(PL, G["shin"], (0, 0, 1))
    J["footL"] = section_center(PL, G["foot"], (0, 0, 1))
    J["hips"] = (0, J["thighL"][1], G["hips"])
    for k in ("arm", "fore", "hand", "tip", "thigh", "shin", "foot"):
        x, y, z = J[k + "L"]
        J[k + "R"] = (-x, y, z)
    E = np.empty(len(lo.edges) * 2, np.int64)
    lo.edges.foreach_get("vertices", E)
    WL = smooth_w(seg_weights(PL, J, sex), E.reshape(-1, 2), 9)
    kd = KDTree(N)
    for i, p in enumerate(PL):
        kd.insert(p, i)
    kd.balance()
    WH = np.zeros((len(PH), WL.shape[1]))
    for i, p in enumerate(PH):
        c = kd.find_n(p, 4)
        w = np.array([1 / (x[2] + 1e-5) for x in c])
        WH[i] = (w[:, None] * WL[[x[1] for x in c]]).sum(0) / w.sum()
    names = [b for b, _ in BONES]
    PH, nose = thai_face(PH, sex)
    PL, _ = thai_face(PL, sex)
    for s, q in ((1, "L"), (-1, "R")):
        hw = names.index("hand" + q)
        PL2, gc, wd = grip(PL, WL[:, hw], J["hand" + q], J["tip" + q], s)
        PH2, _, _ = grip(PH, WH[:, hw], J["hand" + q], J["tip" + q], s)
        PL, PH = PL2, PH2
        J["grip" + q] = tuple(gc)
    # ลดแขนลงข้างลำตัว ยืนขาตรง ให้ตรงกับท่าพักของเกม
    rot = {}
    for s, q in ((1, "L"), (-1, "R")):
        v = lambda a, b: (Vector(J[b]) - Vector(J[a])).normalized()
        a1 = v("arm" + q, "fore" + q).rotation_difference(Vector((s * .16, .02, -1)).normalized())
        f0 = a1 @ v("fore" + q, "hand" + q)
        a2 = f0.rotation_difference(Vector((s * .09, -.10, -1)).normalized())
        rot["arm" + q] = a1
        rot["fore" + q] = a1.inverted() @ a2 @ a1
        l1 = v("thigh" + q, "shin" + q).rotation_difference(Vector((s * .025, .0, -1)).normalized())
        k0 = l1 @ v("shin" + q, "foot" + q)
        l2 = k0.rotation_difference(Vector((s * .02, .035, -1)).normalized())
        rot["thigh" + q] = l1
        rot["shin" + q] = l1.inverted() @ l2 @ l1
        rot["foot" + q] = (l2 @ l1).inverted() @ Quaternion((0, 0, 1), -s * math.radians(-4))
    PL, J2 = pose(PL, WL, J, rot)
    PH, _ = pose(PH, WH, J, rot)
    fl = PL[:, 2].min()
    PL[:, 2] -= fl
    PH[:, 2] -= fl
    eyes = [e - np.array([0, 0, fl]) for e in eyes]
    sc = (height or PL[:, 2].max()) / PL[:, 2].max()
    PL, PH, eyes = PL * sc, PH * sc, [e * sc for e in eyes]
    J2 = {k: tuple((np.array(v) - [0, 0, fl]) * sc) for k, v in J2.items()}
    set_np(lo, PL)
    set_np(hi, PH)
    pack_udim(lo)
    for me in (lo, hi):
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.materials.clear()
        for a in ("custom_normal", "sharp_face", "sharp_edge"):
            if a in me.attributes:
                me.attributes.remove(me.attributes[a])
    L = link(bpy.data.objects.new(nm + "_low", lo), "LOW")
    H = link(bpy.data.objects.new(nm + "_high", hi), "HIGH")
    for i, b in enumerate(names):
        vg = L.vertex_groups.new(name=b)
        for v in np.where(WL[:, i] > .004)[0]:
            vg.add([int(v)], float(WL[v, i]), "REPLACE")
    ey = []
    for e, P, q in ((eL, eyes[0], "L"), (eR, eyes[1], "R")):
        me = e.data.copy()
        set_np(me, P)
        o = link(bpy.data.objects.new(f"{nm}_eye{q}", me), "LOW")
        ey.append(o)
    for o in t.objects:
        bpy.data.objects.remove(o)
    nose = tuple((np.array(nose) - [0, 0, fl]) * sc)
    return {"J": J2, "low": L, "high": H, "eyes": ey, "nose": nose, "W": WL, "scale": sc}
