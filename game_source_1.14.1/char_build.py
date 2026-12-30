# char_build.py : สั่งทำตัวละครครบขั้นตอน เรียก build_characters(ไฟล์ base .blend)
def build_characters(base, tex=2048, level=2):
    bones = [b for b, _ in BONES] + ["capeF", "capeB"]
    coll("WEAR")
    for c in ("HIGH", "LOD"):                              # ชุดที่ซ่อนอยู่เบคไม่ได้
        coll(c).hide_viewport = False
    meta, meshes = {"bones": bones, "parent": [p for _, p in BONES] + ["hips", "hips"], "scale": 1 / 14000}, []
    rep = {}
    for sex, h in (("male", 1.70), ("female", 1.58)):
        D = prep(sex, base, height=h, level=level)
        for q, e in zip("LR", D["eyes"]):
            P = get_np(e.data)
            c = (P.min(0) + P.max(0)) / 2
            D["eye" + q] = (tuple(c), float((P.max(0) - P.min(0))[0] / 2))
        P = get_np(D["low"].data)
        q = P[P[:, 2] > D["nose"][2] + .05]
        D["headc"] = tuple((q.min(0) + q.max(0)) / 2)
        T = (tailor_male if sex == "male" else tailor_female)(D)
        wear = T.finish()
        ts = tex if sex == "male" else tex // 2
        P3, mk = pos_map(D["low"], ts)
        out = os.path.join(ROOT, "textures")
        for n, o in ({"male": dict(hair="crop"), "male_tattoo": dict(hair="crop", tattoo=True, beard=True), "male_bald": dict(hair="bald"), "male_old": dict(hair="bald", age=True)} if sex == "male" else {"female": dict(hair="full"), "female_old": dict(hair="full", age=True)}).items():
            img, _ = paint_skin(P3, mk, D, sex, **o)
            save_webp(img, os.path.join(out, f"skin_{n}.webp"), 82)
        b0, b1 = decimated(D["low"], .46), decimated(D["low"], .17)
        nm = bake_normal(D["high"], b0, ts // 2)
        save_webp(nm, os.path.join(out, f"skin_{sex}_n.webp"), 90, True)
        J = D["J"]
        jt = lambda v: [round(float(v[0]), 4), round(float(v[2]), 4), round(float(-v[1]), 4)]
        w = J["hips"]
        meta[sex] = {"J": {**{b: jt(J[b]) for b in bones[:-2]}, "capeF": jt((0, -.10, w[2] - .01)), "capeB": jt((0, .10, w[2] - .01))}, "gripL": jt(J["gripL"]), "gripR": jt(J["gripR"]), "h": h, "nose": jt(D["nose"])}
        for lod, b in ((0, b0), (1, b1)):
            for seg, m in body_parts(b, bones).items():
                meshes.append((f"{sex}/{lod}/body_{seg}-s-skin", pack_mesh(b, bones, faces=m)))
        e = eye_mesh(D, bones)
        for lod in (0, 1):
            meshes.append((f"{sex}/{lod}/eyes-e-eye", e))
            for o in wear:
                n = o.name.split(".")[0]
                c = decimated(o, 1 if lod == 0 and sex == "male" else .55 if lod == 0 else .34)
                meshes.append((f"{sex}/{lod}/{n}", pack_mesh(c, bones)))
                bpy.data.objects.remove(c)
        rep[sex] = {"body": [tris(b0), tris(b1)], "wear": len(wear)}
    for c in ("HIGH", "LOD"):
        coll(c).hide_viewport = True
    show = "eyes pantlong tunic plate lameM gorget shoM tasM sash belt helmB braM greM sandal neckC".split()
    for o in coll("WEAR").objects:                         # เปิดให้ดูชุดเดียว ที่เหลือกดตาใน Outliner
        o.hide_set(o.name.split("-")[0] not in show)
    for o in bpy.data.objects:
        if o.name.startswith("female"):
            o.hide_set(True)
    n = write_bin(os.path.join(ROOT, "glb", "characters.bin"), meta, meshes)
    return {**rep, "MB": round(n / 1e6, 2), "tris0": sum(len(m["i"]) // 3 for k, m in meshes if "/0/" in k), "tris1": sum(len(m["i"]) // 3 for k, m in meshes if "/1/" in k)}
