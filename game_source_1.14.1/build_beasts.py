# build_beasts.py : ปั้นม้ากับช้าง เก็บเป็นวัตถุใน .blend และเขียน beasts.bin ให้เกม
import json, struct


def gear_lod(q, ratio):
    if len(q["F"]) < 200:
        return q
    me = new_mesh("_l", q["P"], q["F"])
    o = bpy.data.objects.new("_l", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("w", "WELD")
    m.merge_threshold = 1e-5
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = ratio
    m2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    m2.set_sharp_from_angle(angle=math.radians(50))
    m2.calc_loop_triangles()
    kd = KDTree(len(q["P"]))
    for i, v in enumerate(q["P"]):
        kd.insert(v, i)
    kd.balance()
    v = vco(m2)
    f = np.array([t.loops for t in m2.loop_triangles])
    cn = np.empty(len(m2.loops) * 3, np.float32)
    m2.corner_normals.foreach_get("vector", cn)
    cn = cn.reshape(-1, 3)
    vi = np.empty(len(m2.loops), int)
    m2.loops.foreach_get("vertex_index", vi)
    _, first, inv = np.unique(np.c_[vi, np.round(cn * 20).astype(int)], axis=0, return_index=True, return_inverse=True)
    ix = np.array([kd.find(p)[1] for p in v])[vi[first]]
    return dict(P=v[vi[first]], N=cn[first], U=q["U"][ix], C=q["C"][ix], W=q["W"][ix], K=q["K"][ix], F=inv.reshape(-1)[f])


def build_beasts(path, jobs=None, ratio=.30):
    blob, hdr, meta = b"", [], {}
    for fn, k in jobs or ((build_horse, 14000), (build_elephant, 5000)):
        b = fn()
        b.to_blend()
        meta[b.name] = dict(bones=b.bn, parent=b.par, J={n: [round(float(x), 4) for x in b.J[n]] for n in b.bn}, scale=1 / k)
        for lod in (0, 1):
            for n, q in [("skin", b.body[lod])] + [(g, q if lod == 0 else gear_lod(q, ratio)) for g, q in b.out.items()]:
                m = b.packed(q, k)
                h = {"n": f"{b.name}/{lod}/{n}", "v": len(m["p"]), "t": len(m["i"]) // 3, "o": {}, "i4": m["i"].dtype.itemsize == 4}
                for a in ("p", "n", "u", "c", "j", "w", "k", "i"):
                    blob += b"\0" * (-len(blob) % 4)
                    h["o"][a] = len(blob)
                    blob += m[a].tobytes()
                hdr.append(h)
    j = json.dumps({**meta, "meshes": hdr}, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(b"AYUB" + struct.pack("<I", len(j)) + j + blob)
    return {h["n"]: h["t"] for h in hdr}
