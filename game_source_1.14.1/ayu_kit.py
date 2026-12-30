# ayu_kit.py : ชุดเครื่องมือกลางสำหรับปั้นโมเดลเกมอยุธยาใน Blender
# เรียกใช้: exec(compile(open(r"<โปรเจค>\ayu_kit.py", encoding="utf-8").read(), "ayu_kit", "exec"), globals())
#           setup(r"<โปรเจค>")
# แกน: หน้าโมเดลหันไป -Y, ขึ้น +Z, 1 หน่วย = 1 เมตร, จุดกำเนิดอยู่กึ่งกลางพื้น
# (ส่งออก GLB แล้ว หน้าจะหันไป +Z ใน Three.js)
import bpy, os, math, glob
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = ""

# กล้องแต่ละด้าน: ตำแหน่งกล้อง, แกนที่เป็น "ขวามือ" ของภาพ
# sideL = ภาพด้านข้างที่หัวหันซ้าย, sideR = หัวหันขวา
VIEWS = {
    "front": (Vector((0, -1, 0)), Vector((1, 0, 0))),
    "back":  (Vector((0, 1, 0)),  Vector((-1, 0, 0))),
    "sideL": (Vector((1, 0, 0)),  Vector((0, 1, 0))),
    "sideR": (Vector((-1, 0, 0)), Vector((0, -1, 0))),
}

# กรอบพิกเซล (ซ้าย, บน, ขวา, เส้นพื้น) วัดจากภาพ 1344x756 และความสูงจริงเป็นเมตร
# ความสูงเป็นค่าที่ตั้งให้เหมาะกับเกม แก้ได้
REFS = {
    "elephant":     ("S__14098505_0.jpg", 2.90, {"front": (54, 165, 346, 640), "sideL": (328, 165, 988, 640), "back": (1002, 165, 1289, 640)}, [("sideL", (320, 165, 350, 400)), ("front", (328, 400, 350, 470))]),
    "rooster":      ("S__14098506_0.jpg", 0.65, {"front": (97, 104, 358, 690), "sideR": (382, 104, 928, 690), "back": (1000, 104, 1245, 690)}, []),
    "house_teak":   ("S__14098507_0.jpg", 9.00, {"front": (36, 207, 474, 596), "sideL": (495, 207, 849, 596), "back": (866, 207, 1308, 596)}, []),
    "hut_bamboo":   ("S__14098508_0.jpg", 6.00, {"front": (45, 122, 434, 648), "sideL": (470, 122, 893, 648), "back": (913, 122, 1298, 648)}, []),
    "hall_long":    ("S__14098512_0.jpg", 30.0, {"front": (34, 124, 360, 621), "sideL": (383, 124, 961, 621), "back": (984, 124, 1312, 621)}, []),
    "hall_cross":   ("S__14098515_0.jpg", 24.0, {"front": (50, 56, 445, 670), "sideL": (474, 56, 870, 670), "back": (898, 56, 1294, 670)}, []),
    "volunteer_jp": ("S__14098522_0.jpg", 1.72, {"front": (116, 50, 476, 721), "sideL": (551, 50, 829, 721), "back": (871, 50, 1230, 721)}, []),
    "cannon_naval": ("S__14098526_0.jpg", 1.50, {"front": (42, 249, 350, 576), "sideL": (360, 249, 978, 576), "back": (995, 249, 1303, 576)}, [("sideL", (440, 500, 560, 580))]),
    "cannon_field": ("S__14098527_0.jpg", 1.55, {"front": (45, 247, 359, 556), "sideL": (373, 247, 986, 556), "back": (985, 247, 1299, 556)}, []),
}


# ---------- โฟลเดอร์และฉาก ----------
def setup(root):
    """ตั้งโฟลเดอร์โปรเจคและคืนข้อมูลเครื่อง"""
    global ROOT
    ROOT = root
    for d in ("ref", "blend", "renders", "textures", "glb"):
        os.makedirs(os.path.join(ROOT, d), exist_ok=True)
    found = {os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(ROOT), "ref", "**", "*.jpg"), recursive=True)}
    need = {v[0] for v in REFS.values()}
    return {"blender": bpy.app.version_string, "engine": pick_engine(), "gpu": cycles_gpu(),
            "gltf": hasattr(bpy.ops.export_scene, "gltf"), "ref_count": len(found), "ref_missing": sorted(need - found)}


def _ref_path(fn):
    hit = glob.glob(os.path.join(glob.escape(ROOT), "ref", "**", fn), recursive=True)
    if not hit:
        raise FileNotFoundError("ไม่พบภาพอ้างอิง " + fn + " ใน " + os.path.join(ROOT, "ref"))
    return hit[0]


def pick_engine():
    sc = bpy.context.scene
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = e
            return e
        except TypeError:
            pass


def cycles_gpu():
    try:
        if "cycles" not in bpy.context.preferences.addons:
            bpy.ops.preferences.addon_enable(module="cycles")
        p = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                p.compute_device_type = t
                p.get_devices()
                if any(d.type == t for d in p.devices):
                    for d in p.devices:
                        d.use = d.type == t
                    return t
            except TypeError:
                pass
        p.compute_device_type = "NONE"
    except Exception as e:
        return "CPU (" + type(e).__name__ + ")"
    return "CPU"


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def new_asset(name):
    """เริ่มไฟล์ใหม่ ปฏิเสธถ้างานที่เปิดอยู่ยังไม่บันทึก"""
    if bpy.data.is_dirty and {o.name for o in bpy.data.objects} - {"Cube", "Light", "Camera"}:
        raise RuntimeError("มีงานที่ยังไม่บันทึกเปิดอยู่ ให้บันทึกก่อน: " + (bpy.data.filepath or "ไฟล์ยังไม่มีชื่อ"))
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
    s = bpy.context.scene
    s.name = "SCENE_" + name                       # ห้ามซ้ำชื่อโมเดล ไม่งั้น Three.js จะเปลี่ยนชื่อชิ้นหลัก
    s.unit_settings.system, s.unit_settings.scale_length = "METRIC", 1.0
    for c in ("REF", "HIGH", "LOW", "LOD", "COL", "SOCKET", "STUDIO"):
        coll(c)
    return save(name)


def save(name):
    """บันทึกเป็นเวอร์ชันใหม่เสมอ ไม่ทับของเดิม"""
    n = 1
    while os.path.exists(os.path.join(ROOT, "blend", f"{name}_v{n:03d}.blend")):
        n += 1
    p = os.path.join(ROOT, "blend", f"{name}_v{n:03d}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=p)
    return p


def link(ob, collection="HIGH"):
    coll(collection).objects.link(ob)
    return ob


# ---------- ภาพอ้างอิงและการเทียบเงา ----------
def ref_setup(key):
    """วางภาพอ้างอิงเป็น Empty ตรงสเกลจริง มองเห็นเฉพาะด้านของตัวเอง"""
    fn, H, rects, _ = REFS[key]
    img = bpy.data.images.load(_ref_path(fn), check_existing=True)
    W, HH = img.size
    out = []
    for v, (x0, y0, x1, y1) in rects.items():
        d, right = VIEWS[v]
        m = H / (y1 - y0)
        e = bpy.data.objects.new(f"REF_{key}_{v}", None)
        e.empty_display_type, e.data = "IMAGE", img
        e.empty_display_size = max(W, HH) * m
        e.empty_image_side, e.show_in_front = "FRONT", False
        e.use_empty_image_alpha = True
        e.color[3] = 0.5
        e.show_empty_image_perspective = False
        up = Vector((0, 0, 1))
        R = Matrix((right, up, d)).transposed()
        c = right * ((W / 2 - (x0 + x1) / 2) * m) + up * ((y1 - HH / 2) * m) - d * (H * 2)
        e.matrix_world = Matrix.Translation(c) @ R.to_4x4()
        e.hide_select = True
        link(e, "REF")
        out.append(e.name)
    return out


def _flood_bg(solid):
    """พื้นหลังที่ต่อถึงขอบภาพ = ข้างนอก ที่เหลือ = ตัววัตถุ (อุดรูด้านใน)"""
    free = ~solid
    out = np.zeros_like(free)
    out[0], out[-1], out[:, 0], out[:, -1] = free[0], free[-1], free[:, 0], free[:, -1]
    while True:
        n = out.copy()
        n[1:] |= out[:-1]; n[:-1] |= out[1:]; n[:, 1:] |= out[:, :-1]; n[:, :-1] |= out[:, 1:]
        n &= free
        if (n == out).all():
            return ~out
        out = n


def _grow(m, n):
    for _ in range(n):
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        m = g
    return m


def ref_mask(key, view, res=256):
    fn, H, rects, excl = REFS[key]
    img = bpy.data.images.load(_ref_path(fn), check_existing=True)
    W, HH = img.size
    a = np.empty(W * HH * 4, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(HH, W, 4)[::-1, :, :3]
    bg = np.median(a[:40].reshape(-1, 3), 0)
    m = np.abs(a - bg).max(2) > 0.12
    k = m.copy()                                   # ลบเส้นไกด์บาง 1-2 พิกเซล เหลือเส้นขอบหนา
    k[1:-1] = m[1:-1] & (m[:-2] | m[2:])
    k[2:-2] &= (m[2:-2] & m[1:-3] & m[3:-1]) | (m[2:-2] & m[1:-3] & m[:-4]) | (m[2:-2] & m[3:-1] & m[4:])
    for ev, (x0, y0, x1, y1) in excl:
        if ev == view:
            k[y0:y1, x0:x1] = False
    x0, y0, x1, y1 = rects[view]
    p = 6
    c = np.zeros((y1 - y0 + 2 * p, x1 - x0 + 2 * p), bool)
    c[p:-p, p:-p] = k[y0:y1, x0:x1]
    c = ~_grow(~_grow(c, 3), 3)                    # ปิดช่องแคบก่อนเติมเนื้อด้านใน
    c = _flood_bg(c)[p:-p, p:-p]
    h, w = c.shape
    ww = max(8, round(res * w / h))
    yi = ((np.arange(res) + .5) * h / res).astype(int)
    xi = ((np.arange(ww) + .5) * w / ww).astype(int)
    return c[yi][:, xi], H


def _tris(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    V, F, n = [], [], 0
    for o in objs:
        if o.type not in {"MESH", "CURVE", "META", "SURFACE", "FONT"}:
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        if me is None:
            continue
        me.calc_loop_triangles()
        V += [o.matrix_world @ v.co for v in me.vertices]
        F += [tuple(i + n for i in t.vertices) for t in me.loop_triangles]
        n += len(me.vertices)
        ev.to_mesh_clear()
    return V, F


def model_mask(objs, view, H, shape):
    """เงาแบบตั้งฉากด้วยการยิงรังสี ไม่ต้องเรนเดอร์"""
    d, right = VIEWS[view]
    V, F = _tris(objs)
    if not F:
        raise RuntimeError("ไม่มีเมชให้เทียบ")
    bvh = BVHTree.FromPolygons(V, F, all_triangles=True)
    r = [v.dot(right) for v in V]
    cx = (min(r) + max(r)) / 2
    far = max(abs(v.dot(d)) for v in V) + 1
    h, w = shape
    px = H / h
    out = np.zeros(shape, bool)
    for i in range(h):
        z = H - (i + .5) * px
        for j in range(w):
            o = right * (cx + (j + .5 - w / 2) * px) + d * far
            o.z = z
            out[i, j] = bvh.ray_cast(o, -d)[0] is not None
    e = np.zeros((h + 2, w + 2), bool)             # เทียบเฉพาะเงารอบนอก เหมือนฝั่งภาพ
    e[1:-1, 1:-1] = out
    return _flood_bg(e)[1:-1, 1:-1]


def compare(key, objs=None, views=None, tag="cmp", res=220):
    """เทียบเงาโมเดลกับภาพอ้างอิง: คืน IoU และจุดที่เพี้ยนที่สุดเป็นเซนติเมตร
    ภาพ: เทา=ตรง แดง=โมเดลขาด น้ำเงิน=โมเดลเกิน"""
    objs = objs or [o for o in coll("HIGH").objects] or [o for o in coll("LOW").objects]
    rep, strip = {}, []
    for v in views or REFS[key][2]:
        R, H = ref_mask(key, v, res)
        pad = R.shape[1] // 8
        R = np.pad(R, ((0, 0), (pad, pad)))
        xs = np.where(R.any(0))[0]
        R = np.roll(R, round(R.shape[1] / 2 - (xs[0] + xs[-1] + 1) / 2), 1)
        M = model_mask(objs, v, H, R.shape)
        iou = float((R & M).sum() / max(1, (R | M).sum()))
        cm = H / R.shape[0] * 100
        notes = []
        for b in range(20):
            s = slice(b * R.shape[0] // 20, (b + 1) * R.shape[0] // 20)
            ra, ma = np.where(R[s].any(0))[0], np.where(M[s].any(0))[0]
            lvl = f"{100 - b * 5 - 5}-{100 - b * 5}% ของความสูง"
            if len(ra) and not len(ma):
                notes.append((1e9, lvl + ": โมเดลไม่มีเนื้อเลย"))
            elif len(ma) and not len(ra):
                notes.append((1e8, lvl + ": โมเดลมีเนื้อเกิน ภาพไม่มี"))
            elif len(ra):
                for side, diff in (("ซ้าย", (ra[0] - ma[0]) * cm), ("ขวา", (ma[-1] - ra[-1]) * cm)):
                    if abs(diff) > 2 * cm:
                        notes.append((abs(diff), f"{lvl}: โมเดลด้าน{side} (มองจากมุมนี้) {'ยื่นเกินภาพ' if diff > 0 else 'ขาดไป'} {abs(diff):.1f} ซม."))
        rep[v] = {"iou": round(iou, 3), "fix": [t for _, t in sorted(notes, reverse=True)[:6]]}
        im = np.ones((*R.shape, 3), np.float32)
        im[R & M] = .45; im[R & ~M] = (.9, .15, .1); im[M & ~R] = (.1, .3, .9)
        strip.append(im)
    rep["image"] = write_png(np.concatenate(strip, 1), f"{key}_{tag}")
    return rep


def write_png(a, name, sub="renders"):
    h, w = a.shape[:2]
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones((h, w), np.float32)])
    im = bpy.data.images.new("_tmp", w, h, alpha=False)
    im.pixels.foreach_set(a[::-1].astype(np.float32).ravel())
    p = os.path.join(ROOT, sub, name + ".png")
    im.filepath_raw, im.file_format = p, "PNG"
    im.save()
    bpy.data.images.remove(im)
    return p


def show(path):
    """เปิดภาพในหน้าต่าง Blender ให้ Claude จับภาพ IMAGE_EDITOR ดูได้ (ต้องมีหน้าจอ)"""
    a = max((x for x in bpy.context.window_manager.windows[0].screen.areas), key=lambda x: x.width * x.height)
    a.type = "IMAGE_EDITOR"
    a.spaces.active.image = bpy.data.images.load(path, check_existing=False)
    return "ดูเสร็จแล้วเรียก show3d()"


def show3d():
    for a in bpy.context.window_manager.windows[0].screen.areas:
        if a.type == "IMAGE_EDITOR":
            a.type = "VIEW_3D"


# ---------- เรนเดอร์ตรวจงาน ----------
def bounds(objs):
    P = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return Vector(map(min, zip(*P))), Vector(map(max, zip(*P)))


def studio():
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("W")
    s.world = w
    if w.node_tree is None:
        w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.55, .65, .8, 1), .55
    out = next((n for n in w.node_tree.nodes if n.type == "OUTPUT_WORLD"), None) or w.node_tree.nodes.new("ShaderNodeOutputWorld")
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    for n, rot, e, col in (("KEY", (58, 0, 38), 3.6, (1, .84, .62)), ("RIM", (65, 0, 205), 1.6, (.65, .78, 1))):
        if n not in bpy.data.objects:
            l = bpy.data.lights.new(n, "SUN")
            l.energy, l.color, l.angle = e, col, math.radians(2)
            o = link(bpy.data.objects.new(n, l), "STUDIO")
            o.rotation_euler = [math.radians(a) for a in rot]
    if "CAM" not in bpy.data.objects:
        link(bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")), "STUDIO")
    s.camera = bpy.data.objects["CAM"]
    for t in ("AgX", "Filmic", "Standard"):
        try:
            s.view_settings.view_transform = t
            break
        except TypeError:
            pass


def shots(name, objs=None, size=512, clay=False, engine=None, samples=24, focus=None):
    """แผ่นตรวจ 6 มุม: หน้า ข้าง หลัง / เฉียงหน้า เฉียงหลัง มุมกล้องเกม
    clay=True ดูรูปทรงล้วน, focus=(x,y,z,รัศมี) ซูมเฉพาะจุด"""
    studio()
    s = bpy.context.scene
    objs = [o for o in (objs or coll("LOW").objects or coll("HIGH").objects) if o.type in {"MESH", "CURVE", "META"}]
    lo, hi = bounds(objs)
    c, r = (lo + hi) / 2, (hi - lo).length / 2
    if focus:
        c, r = Vector(focus[:3]), focus[3]
    hidden = [(o, o.hide_render) for o in bpy.data.objects]
    for o in bpy.data.objects:
        o.hide_render = o not in objs and o.type != "LIGHT"
    if engine:
        s.render.engine = engine
    else:
        pick_engine()
    if s.render.engine == "CYCLES":
        s.cycles.samples, s.cycles.use_denoising = samples, False
    s.render.resolution_x = s.render.resolution_y = size
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    cam, vl = s.camera, s.view_layers[0]
    old = vl.material_override
    if clay:
        m = bpy.data.materials.get("_clay") or bpy.data.materials.new("_clay")
        if m.node_tree is None:
            m.use_nodes = True
        b = bsdf(m)
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.6, .57, .53, 1), .75
        vl.material_override = m
    cells = []
    try:
        for d, ortho in (((0, -1, 0), 1), ((1, 0, 0), 1), ((0, 1, 0), 1), ((.7, -1, .35), 0), ((-.8, 1, .4), 0), ((.45, -1, .85), 0)):
            d = Vector(d).normalized()
            cam.data.type = "ORTHO" if ortho else "PERSP"
            cam.data.ortho_scale, cam.data.angle = (r * 2 if focus else max(hi - lo) * 1.1), math.radians(35)
            dist = r * 4 if ortho else r / math.sin(math.radians(17.5)) * .85
            cam.data.clip_end = dist + r * 6
            cam.data.clip_start = r * .01
            cam.location = c + d * dist
            cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            p = os.path.join(ROOT, "renders", "_cell.png")
            s.render.filepath = p
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(p, check_existing=False)
            a = np.empty(size * size * 4, np.float32)
            im.pixels.foreach_get(a)
            cells.append(a.reshape(size, size, 4)[::-1])
            bpy.data.images.remove(im)
            os.remove(p)
    finally:
        vl.material_override = old
        for o, h in hidden:
            o.hide_render = h
    return write_png(np.concatenate([np.concatenate(cells[:3], 1), np.concatenate(cells[3:], 1)], 0), name)


# ---------- ชิ้นส่วนพื้นฐานแบบไทย ----------
def mesh(name, V, F, collection="HIGH", smooth=False, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], F)
    if uv:
        l = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            for i in p.loop_indices:
                l.data[i].uv = uv[me.loops[i].vertex_index]
    me.validate()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return link(bpy.data.objects.new(name, me), collection)


def loft(name, rings, cap=True, **k):
    n = len(rings[0])
    V = [p for r in rings for p in r]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    if cap:
        F += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    ob = mesh(name, V, F, **k)
    ob["ring"] = n                                 # ใช้หาแนวตะเข็บ UV ภายหลัง
    return ob


def lathe(name, profile, seg=32, **k):
    """กลึงจากหน้าตัด [(รัศมี, z)...] จากล่างขึ้นบน: เจดีย์ระฆัง โอ่ง ลำกล้องปืน"""
    k.setdefault("smooth", True)
    return loft(name, [[(r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z) for j in range(seg)] for r, z in profile], **k)


def redent_plan(n=3, step=.12):
    """ผังสี่เหลี่ยมย่อมุม n มุมต่อหนึ่งมุมหลัก: n=3 คือย่อมุมไม้สิบสอง, n=5 คือไม้ยี่สิบ"""
    q = []
    for i in range(n):
        q.append((1 - i * step, 1 - (n - 1 - i) * step))
        if i < n - 1:
            q.append((1 - (i + 1) * step, 1 - (n - 1 - i) * step))
    out = []
    for a in range(4):
        c, s = round(math.cos(a * math.pi / 2)), round(math.sin(a * math.pi / 2))
        out += [(x * c - y * s, x * s + y * c) for x, y in q]
    return out


def redent(name, profile, n=3, step=.12, **k):
    """ทรงย่อมุมจากหน้าตัด [(ครึ่งความกว้าง, z)...]: ฐานสิงห์ ปรางค์ เครื่องยอด"""
    P = redent_plan(n, step)
    return loft(name, [[(x * r, y * r, z) for x, y in P] for r, z in profile], **k)


def thai_roof(name, length, width, height, z=0, curve=1.4, thick=.08, seg=10, axis="Y", **k):
    """หลังคาจั่วแอ่นโค้ง สันตามแกน axis, curve 1.0=ตรง 1.3-1.6=แอ่นแบบไทย"""
    pts = []
    for i in range(-seg, seg + 1):
        t = abs(i) / seg
        pts.append((i / seg * width / 2, z + height * (1 - t) ** curve))
    def ring(y):
        return [(x, y, h) for x, h in pts] + [(x, y, h - thick) for x, h in pts[::-1]]
    ob = loft(name, [ring(length / 2), ring(-length / 2)], **k)
    if axis == "X":
        ob.data.transform(Matrix.Rotation(math.pi / 2, 4, "Z"))
    return ob


def tube(name, pts, radii, seg=12, **k):
    """ท่อตามเส้นโค้ง รัศมีเปลี่ยนได้: งวง งา หาง ช่อฟ้า เชือก"""
    pts = [Vector(p) for p in pts]
    rings, up = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if up is None:
            up = t.orthogonal().normalized()
        up = (up - t * up.dot(t)).normalized()
        b = t.cross(up)
        r = radii[i] if hasattr(radii, "__len__") else radii
        rings.append([p + (up * math.cos(2 * math.pi * j / seg) + b * math.sin(2 * math.pi * j / seg)) * r for j in range(seg)])
    k.setdefault("smooth", True)
    return loft(name, rings, **k)


def socket(name, loc, rot=(0, 0, 0), parent=None, bone=None):
    """จุดเกาะของเกม เช่น SOCKET_hand_R, SOCKET_saddle"""
    e = bpy.data.objects.new("SOCKET_" + name, None)
    e.empty_display_type, e.empty_display_size = "ARROWS", .15
    link(e, "SOCKET")
    if parent:
        e.parent = parent
        if bone:
            e.parent_type, e.parent_bone = "BONE", bone
    bpy.context.view_layer.update()
    e.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    return e


# ---------- วัสดุและการเบค ----------
def bsdf(m):
    if m.node_tree is None:
        m.use_nodes = True
    b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b:
        nt = m.node_tree
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        o = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None) or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(b.outputs[0], o.inputs[0])
    return b


def mat(name, color, color2=None, rough=.7, metal=0, scale=6, bump=.15, stretch=(1, 1, 1)):
    """วัสดุ procedural สองสีผสมด้วย noise ใช้บน HIGH แล้วเบคลงเท็กซ์เจอร์"""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b = bsdf(m)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in {"BSDF_PRINCIPLED", "OUTPUT_MATERIAL"}:
            nt.nodes.remove(n)
    tc, mp, nz, rp = (nt.nodes.new("ShaderNode" + t) for t in ("TexCoord", "Mapping", "TexNoise", "ValToRGB"))
    mp.inputs["Scale"].default_value = stretch
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, 8
    c2 = color2 or tuple(x * .55 for x in color)
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .35, .68
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (*c2, 1), (*color, 1)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], nz.inputs["Vector"])
    fac = nz.outputs[0]
    L(fac, rp.inputs[0]); L(rp.outputs[0], b.inputs["Base Color"]); L(fac, bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    return m


def unwrap(ob, angle=66, margin=.004):
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin)
    bpy.ops.object.mode_set(mode="OBJECT")


def _emit_swap(mats, sock):
    undo = []
    for m in mats:
        b, nt = bsdf(m), m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        e, i = nt.nodes.new("ShaderNodeEmission"), b.inputs[sock]
        if i.is_linked:
            nt.links.new(i.links[0].from_socket, e.inputs[0])
        else:
            v = i.default_value
            e.inputs[0].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
        nt.links.new(e.outputs[0], out.inputs[0])
        undo.append((nt, e, b, out))
    return undo


def bake(high, low, name, size=2048, extrusion=.02, ao_samples=64):
    """เบค HIGH -> LOW เป็น BaseColor, Normal, ORM (R=AO G=Roughness B=Metallic) แล้วสร้างวัสดุ glTF"""
    s = bpy.context.scene
    cycles_gpu()
    s.render.engine = "CYCLES"
    s.cycles.device = "GPU" if cycles_gpu() in {"OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"} else "CPU"
    if not low.data.uv_layers:
        unwrap(low)
    vis = [(o, o.hide_render) for o in bpy.data.objects if o.type == "MESH"]
    for o, _ in vis:
        o.hide_render = o not in high and o is not low
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in [*high, low]:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = low
    bm = bpy.data.materials.new("M_" + name)
    b = bsdf(bm)
    nt = bm.node_tree
    low.data.materials.clear()
    low.data.materials.append(bm)
    low.data.polygons.foreach_set("material_index", [0] * len(low.data.polygons))
    mats = {sl.material for o in high for sl in o.material_slots if sl.material}
    px = {}
    try:
        for ch, typ, sock, smp in (("BaseColor", "EMIT", "Base Color", 4), ("rough", "EMIT", "Roughness", 1),
                                   ("metal", "EMIT", "Metallic", 1), ("Normal", "NORMAL", None, 8), ("ao", "AO", None, ao_samples)):
            im = bpy.data.images.new(f"T_{name}_{ch}", size, size, alpha=False)
            im.colorspace_settings.name = "sRGB" if ch == "BaseColor" else "Non-Color"
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = im
            nt.nodes.active = t
            undo = _emit_swap(mats, sock) if sock else []
            s.cycles.samples = smp
            try:
                bpy.ops.object.bake(type=typ, use_selected_to_active=True, cage_extrusion=extrusion, max_ray_distance=extrusion * 2.5, margin=max(4, size // 128))
            finally:
                for n2, e, bb, out in undo:
                    n2.links.new(bb.outputs[0], out.inputs[0])
                    n2.nodes.remove(e)
            nt.nodes.remove(t)
            a = np.empty(size * size * 4, np.float32)
            im.pixels.foreach_get(a)
            px[ch] = (im, a)
    finally:
        for o, h in vis:
            o.hide_render = h
    orm = px["ao"][1].copy()
    orm[1::4], orm[2::4] = px["rough"][1][0::4], px["metal"][1][0::4]
    oi = bpy.data.images.new(f"T_{name}_ORM", size, size, alpha=False)
    oi.colorspace_settings.name = "Non-Color"
    oi.pixels.foreach_set(orm)
    for k in ("ao", "rough", "metal"):
        bpy.data.images.remove(px[k][0])
    nodes = {}
    for ch, im in (("BaseColor", px["BaseColor"][0]), ("Normal", px["Normal"][0]), ("ORM", oi)):
        im.filepath_raw, im.file_format = os.path.join(ROOT, "textures", im.name + ".png"), "PNG"
        im.save()
        nodes[ch] = nt.nodes.new("ShaderNodeTexImage")
        nodes[ch].image = im
    L = nt.links.new
    L(nodes["BaseColor"].outputs[0], b.inputs["Base Color"])
    nm, sp = nt.nodes.new("ShaderNodeNormalMap"), nt.nodes.new("ShaderNodeSeparateColor")
    L(nodes["Normal"].outputs[0], nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
    L(nodes["ORM"].outputs[0], sp.inputs[0]); L(sp.outputs[1], b.inputs["Roughness"]); L(sp.outputs[2], b.inputs["Metallic"])
    g = bpy.data.node_groups.get("glTF Material Output")
    if not g:
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    gn = nt.nodes.new("ShaderNodeGroup")
    gn.node_tree = g
    L(sp.outputs[0], gn.inputs[0])
    return bm.name


# ---------- LOD ตรวจ ส่งออก ----------
def tris(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def make_lods(ob, ratios=(.45, .15)):
    out = []
    for i, r in enumerate(ratios, 1):
        c = ob.copy()
        c.data = ob.data.copy()
        c.name = f"{ob.name}_LOD{i}"
        link(c, "LOD")
        m = c.modifiers.new("dec", "DECIMATE")
        m.ratio = r
        c.modifiers.move(len(c.modifiers) - 1, 0)
        with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]):
            bpy.ops.object.modifier_apply(modifier="dec")
        c.data.validate()
        out.append((c.name, tris(c)))
    return out


def check(budget, objs=None, max_mats=2):
    """ตรวจก่อนส่งออก คืนรายการปัญหา ว่าง = ผ่าน"""
    import bmesh
    objs = [o for o in (objs or coll("LOW").objects) if o.type == "MESH"]
    bad, tot = [], 0
    if not objs:
        return {"tris": 0, "problems": ["LOW ว่าง"]}
    for o in objs:
        tot += tris(o)
        if any(abs(x - 1) > 1e-4 for x in o.scale):
            bad.append(o.name + ": ยังไม่ apply scale")
        if not o.data.uv_layers:
            bad.append(o.name + ": ไม่มี UV")
        if not o.material_slots or any(not s.material for s in o.material_slots):
            bad.append(o.name + ": ขาดวัสดุ")
        bm = bmesh.new()
        bm.from_mesh(o.data)
        z = sum(f.calc_area() < 1e-10 for f in bm.faces)
        nm = sum(len(e.link_faces) > 2 for e in bm.edges)
        lv = sum(not v.link_faces for v in bm.verts)
        bm.free()
        for n, t in ((z, "หน้าพื้นที่ศูนย์"), (nm, "ขอบที่มีเกิน 2 หน้า"), (lv, "จุดลอย")):
            if n:
                bad.append(f"{o.name}: {t} {n}")
        if o.vertex_groups:
            arm = next((m.object for m in o.modifiers if m.type == "ARMATURE"), None)
            deform = {b.name for b in arm.data.bones if b.use_deform} if arm else set()
            idx = {g.index for g in o.vertex_groups if g.name in deform}
            w = [[g.weight for g in v.groups if g.group in idx and g.weight > 1e-4] for v in o.data.vertices]
            n0, n4 = sum(not x for x in w), sum(len(x) > 4 for x in w)
            if arm and n0:
                bad.append(f"{o.name}: จุดไม่มี weight {n0}")
            if n4:
                bad.append(f"{o.name}: จุดเกิน 4 กระดูก {n4}")
    M = {s.material.name for o in objs for s in o.material_slots if s.material}
    if len(M) > max_mats:
        bad.append(f"วัสดุ {len(M)} เกิน {max_mats}")
    if tot > budget:
        bad.append(f"สามเหลี่ยม {tot} เกินงบ {budget}")
    lo, hi = bounds(objs)
    if abs(lo.z) > .02:
        bad.append(f"ฐานไม่แตะพื้น z={lo.z:.3f}")
    return {"tris": tot, "materials": sorted(M), "size_m": [round(x, 2) for x in hi - lo], "problems": bad}


def export(name, objs=None, image="WEBP", anim=True):
    """ส่งออก LOW+LOD+COL+SOCKET+Armature เป็น GLB"""
    objs = objs or [o for c in ("LOW", "LOD", "COL", "SOCKET") for o in coll(c).objects]
    objs = set(objs) | {m.object for o in objs for m in o.modifiers if m.type == "ARMATURE" and m.object}
    for o in bpy.data.objects:
        if o.name in bpy.context.view_layer.objects:
            o.hide_set(False) if o in objs else None
            o.select_set(o in objs)
    p = os.path.join(ROOT, "glb", name + ".glb")
    a = dict(filepath=p, export_format="GLB", use_selection=True, export_yup=True, export_apply=False, export_image_format=image,
             export_tangents=False, export_animations=anim, export_animation_mode="ACTIONS", export_extras=True, export_cameras=False, export_lights=False)
    ok = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
    bpy.ops.export_scene.gltf(**{k: v for k, v in a.items() if k in ok})
    return {"path": p, "MB": round(os.path.getsize(p) / 1e6, 2)}
