# char_export.py : แพ็กร่างและเครื่องแต่งกายเป็นไฟล์เล็กสำหรับเกม (char.bin) + เท็กซ์เจอร์ WEBP
import json, struct


def decimated(ob, ratio, keep_uv=True):
    c = ob.copy()
    c.data = ob.data.copy()
    link(c, "LOD")
    if ratio < 1:
        m = c.modifiers.new("d", "DECIMATE")
        m.ratio = ratio
        with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]):
            bpy.ops.object.modifier_apply(modifier="d")
    c.data.validate()
    return c


def pack_mesh(ob, bones, color=True, faces=None, tint=None):
    me = ob.data
    me.calc_loop_triangles()
    P = get_np(me)
    nl = len(me.loops)
    N = np.empty(nl * 3, np.float32)
    me.corner_normals.foreach_get("vector", N)
    N = N.reshape(-1, 3)
    UV = np.zeros(nl * 2, np.float32)
    if me.uv_layers:
        me.uv_layers[0].data.foreach_get("uv", UV)
    UV = UV.reshape(-1, 2)
    vi = np.empty(nl, np.int64)
    me.loops.foreach_get("vertex_index", vi)
    if tint is not None:
        C = tint
    elif color and me.color_attributes:
        C = np.empty(len(P) * 4, np.float32)
        me.color_attributes[0].data.foreach_get("color", C)
        C = C.reshape(-1, 4)[:, :3]
    else:
        C = np.ones((len(P), 3), np.float32)
    W = np.zeros((len(P), 4), np.float32)
    B = np.zeros((len(P), 4), np.uint8)
    gn = {g.index: bones.index(g.name) for g in ob.vertex_groups if g.name in bones}
    for v in me.vertices:
        q = sorted(((g.weight, gn[g.group]) for g in v.groups if g.group in gn), reverse=True)[:4]
        s = sum(x for x, _ in q) or 1
        for i, (x, b) in enumerate(q):
            W[v.index, i], B[v.index, i] = x / s, b
    T = np.empty(len(me.loop_triangles) * 3, np.int64)
    me.loop_triangles.foreach_get("loops", T)
    T = T.reshape(-1, 3)
    if faces is not None:
        pi = np.empty(len(me.loop_triangles), np.int64)
        me.loop_triangles.foreach_get("polygon_index", pi)
        T = T[faces[pi]]
    L = T.ravel()
    key = np.c_[vi[L], np.round(N[L] * 60).astype(int), np.round(UV[L] * 8192).astype(int)]
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    S = L[first]
    v = vi[S]
    # แกนเกม: x, y ขึ้น, z หน้า
    X = np.c_[P[v, 0], P[v, 2], -P[v, 1]]
    Nn = np.c_[N[S, 0], N[S, 2], -N[S, 1]]
    w = np.round(W[v] * 255).astype(int)
    w[:, 0] += 255 - w.sum(1)
    return dict(p=np.clip(np.round(X * 14000), -32767, 32767).astype("<i2"), n=np.clip(np.round(Nn * 127), -127, 127).astype("i1"), u=UV[S].astype("<f4"), c=np.clip(np.round(C[v] * 255), 0, 255).astype("u1"), j=B[v], w=np.clip(w, 0, 255).astype("u1"), i=inv.reshape(-1).astype("<u2" if len(S) < 65536 else "<u4"))


SEG = {"head": ("head",), "torso": ("chest", "spine"), "pelvis": ("hips",), "arm": ("armL", "armR"), "fore": ("foreL", "foreR"), "hand": ("handL", "handR"), "thigh": ("thighL", "thighR"), "shin": ("shinL", "shinR"), "foot": ("footL", "footR")}


def body_parts(ob, bones):
    """แบ่งผิวกายเป็นช่วง ให้เกมซ่อนช่วงที่ชุดคลุม"""
    dom = np.zeros(len(ob.data.vertices), int)
    gn = {g.index: g.name for g in ob.vertex_groups}
    W = np.zeros((len(dom), len(bones)))
    for v in ob.data.vertices:
        for g in v.groups:
            W[v.index, bones.index(gn[g.group])] = g.weight
    out = {}
    fv = [list(p.vertices) for p in ob.data.polygons]
    acc = np.array([[W[f][:, [bones.index(b) for b in bs]].sum() for bs in SEG.values()] for f in fv])
    k = acc.argmax(1)
    return {s: k == i for i, s in enumerate(SEG)}


def eye_mesh(D, bones):
    obs = []
    for e, inf in zip(D["eyes"], (D["eyeL"], D["eyeR"])):
        c, r = np.array(inf[0]), inf[1]
        P = get_np(e.data)
        d = P - c
        a = np.arccos(np.clip(-d[:, 1] / np.linalg.norm(d, axis=1), -1, 1))
        t = np.array
        col = np.where((a < .20)[:, None], t([.008, .006, .005]), np.where((a < .50)[:, None], t([.060, .028, .014]) * (1 + .7 * np.clip((a - .2) / .3, 0, 1))[:, None], np.where((a < .58)[:, None], t([.022, .013, .010]), t([.66, .60, .53]))))
        col = col * (1 - .62 * np.clip((d[:, 2] / np.linalg.norm(d, axis=1) - .10) / .42, 0, 1) - .18 * np.clip(a / 1.1, 0, 1) ** 2)[:, None]      # เงาหนังตาบน
        ok = np.array([all(a[v] < 1.35 for v in p.vertices) for p in e.data.polygons])
        for b in bones:
            if b not in e.vertex_groups:
                e.vertex_groups.new(name=b)
        e.vertex_groups["head"].add(list(range(len(P))), 1, "REPLACE")
        obs.append(pack_mesh(e, bones, faces=ok, tint=col))
    a, b = obs
    b = dict(b)
    b["i"] = (b["i"].astype(int) + len(a["p"])).astype("<u2")
    return {k: np.concatenate([a[k], b[k]]) for k in a}


def write_bin(path, meta, meshes):
    """หัวไฟล์ JSON + ข้อมูลดิบเรียงต่อกัน"""
    blob, hdr = b"", []
    for name, m in meshes:
        h = {"n": name, "v": len(m["p"]), "t": len(m["i"]) // 3, "o": {}}
        for k in ("p", "n", "u", "c", "j", "w", "i"):
            blob += b"\0" * (-len(blob) % 4)
            h["o"][k] = len(blob)
            blob += m[k].tobytes()
        h["i4"] = m["i"].dtype.itemsize == 4
        hdr.append(h)
    j = json.dumps({**meta, "meshes": hdr}, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(b"AYUC" + struct.pack("<I", len(j)) + j + blob)
    return len(j) + len(blob) + 8


def save_webp(arr, path, q=84, noncolor=False):
    im = bpy.data.images.new("_w", arr.shape[1], arr.shape[0], alpha=False)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    a = np.dstack([arr, np.ones(arr.shape[:2], np.float32)]).astype(np.float32)
    im.pixels.foreach_set(a.ravel())
    s = bpy.context.scene.render.image_settings
    im.filepath_raw, im.file_format = path, "WEBP"
    im.save(quality=q)
    bpy.data.images.remove(im)


def bake_normal(high, low, size, extr=.012):
    """เบครายละเอียดปั้นจากร่างละเอียดลงร่างเกม"""
    s = bpy.context.scene
    cycles_gpu()
    s.render.engine = "CYCLES"
    s.cycles.samples = 6
    m = bpy.data.materials.new("_bn")
    bsdf(m)
    old = list(low.data.materials)
    low.data.materials.clear()
    low.data.materials.append(m)
    im = bpy.data.images.new("_n", size, size, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = im
    m.node_tree.nodes.active = t
    if not high.data.materials:
        high.data.materials.append(m)
    for o in bpy.data.objects:
        if o.name in bpy.context.view_layer.objects:
            o.select_set(o in (high, low))
            o.hide_render = o not in (high, low)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type="NORMAL", use_selected_to_active=True, cage_extrusion=extr, max_ray_distance=extr * 2.5, margin=6)
    a = np.empty(size * size * 4, np.float32)
    im.pixels.foreach_get(a)
    low.data.materials.clear()
    for q in old:
        low.data.materials.append(q)
    return a.reshape(size, size, 4)[..., :3]
