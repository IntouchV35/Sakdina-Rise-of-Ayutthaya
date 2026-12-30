# build_cannon_field.py : ปืนใหญ่สนาม โครงทรง รายละเอียด วัสดุ ตัวเกม และการเบค วัดจาก S__14098527_0.jpg
# ต้องโหลด ayu_kit.py และ setup() ก่อน แล้วเรียก build_cannon()
import bpy, math
from mathutils import Vector, Matrix

S = 0.0020065                      # เมตรต่อพิกเซลของภาพด้านข้างที่ขยาย 2.5 เท่า


def grain(ob, d=(0, 1, 0), f=None):
    """พิกัดลายไม้: แกนแรกวิ่งตามเสี้ยน, สุ่มเลื่อนทีละชิ้นไม่ให้ลายซ้ำ"""
    import random
    rnd = random.Random(ob.name)
    o = Vector([rnd.uniform(0, 40) for _ in range(3)])
    d = Vector(d).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    at = ob.data.attributes.new("grain", "FLOAT_VECTOR", "POINT")
    for i, v in enumerate(ob.data.vertices):
        c = Vector(f(v.co)) if f else Vector((v.co.dot(d), v.co.dot(u), v.co.dot(w)))
        at.data[i].vector = c + o
    return ob


# ---- วัสดุ HIGH ----
def _nodes(m):
    b = bsdf(m)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in {"BSDF_PRINCIPLED", "OUTPUT_MATERIAL"}:
            nt.nodes.remove(n)
    L = nt.links.new

    def N(t, *ins, **props):
        n = nt.nodes.new("ShaderNode" + t)
        for k, v in props.items():
            setattr(n, k, v)
        for i, v in enumerate(ins):
            if v is None:
                continue
            if hasattr(v, "links"):
                L(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n

    def noise(vec, scale, detail=6, rough=.55, stretch=(1, 1, 1)):
        mp = N("Mapping", vec)
        mp.inputs["Scale"].default_value = stretch
        n = N("TexNoise")
        L(mp.outputs[0], n.inputs["Vector"])
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = scale, detail, rough
        return n.outputs[0]

    def ramp(f, *st):
        n = N("ValToRGB", f)
        e = n.color_ramp.elements
        while len(e) < len(st):
            e.new(.5)
        for i, (p, c) in enumerate(st):
            e[i].position = p
            e[i].color = (c, c, c, 1) if not hasattr(c, "__len__") else (*c, 1)
        return n.outputs[0]

    def mix(f, a, c, mode="MIX"):
        n = N("MixRGB", f, a if hasattr(a, "links") else (*a, 1), c if hasattr(c, "links") else (*c, 1), blend_type=mode)
        return n.outputs[0]

    def math_(op, a, c=0.0):
        n = N("Math", a, c, operation=op, use_clamp=True)
        return n.outputs[0]

    def edges(r=.006):
        """ขอบสึก: ต่างระหว่าง normal ที่มนแล้วกับของจริง (ทำงานใน Cycles)"""
        bv, g = N("Bevel", samples=6), N("NewGeometry")
        bv.inputs["Radius"].default_value = r
        dt = N("VectorMath", bv.outputs[0], g.outputs["Normal"], operation="DOT_PRODUCT")
        return math_("MULTIPLY", math_("SUBTRACT", 1.0, dt.outputs["Value"]), 5.0)

    def cavity(d=.05):
        a = N("AmbientOcclusion", samples=8)
        a.inputs["Distance"].default_value = d
        return math_("SUBTRACT", 1.0, a.outputs["AO"])
    return b, L, N, noise, ramp, mix, math_, edges, cavity


def materials():
    out = {}
    # ไม้สัก
    m = out["wood"] = bpy.data.materials.get("H_teak") or bpy.data.materials.new("H_teak")
    b, L, N, noise, ramp, mix, mt, edges, cavity = _nodes(m)
    at = N("Attribute", attribute_name="grain").outputs["Vector"]
    fine = noise(at, 7, 8, .62, (1.1, 22, 22))
    broad = noise(at, 3, 4, .5, (.8, 5, 5))
    col = ramp(fine, (.30, (.055, .024, .011)), (.46, (.135, .062, .027)), (.60, (.225, .110, .049)), (.78, (.31, .165, .078)))
    col = mix(.55, col, ramp(broad, (.32, (.42, .36, .32)), (.70, (1.05, 1.0, .95))), "MULTIPLY")
    crack = ramp(noise(at, 5, 3, .5, (.6, 34, 34)), (.30, 0.0), (.345, 1.0))
    col = mix(.75, col, crack, "MULTIPLY")
    e = mt("MULTIPLY", edges(.007), ramp(broad, (.35, .25), (.65, 1.0)))
    col = mix(mt("MULTIPLY", e, .75), col, (.40, .245, .135))
    cv = cavity(.045)
    col = mix(mt("MULTIPLY", cv, .85), col, (.030, .018, .011))
    L(col, b.inputs["Base Color"])
    L(ramp(fine, (.3, .86), (.7, .62)), b.inputs["Roughness"])
    bp = N("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .55, .004
    L(mt("MULTIPLY", fine, crack), bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    # สำริดเก่า
    m = out["bronze"] = bpy.data.materials.get("H_bronze") or bpy.data.materials.new("H_bronze")
    b, L, N, noise, ramp, mix, mt, edges, cavity = _nodes(m)
    oc = N("TexCoord").outputs["Object"]
    big, mid, tiny = noise(oc, 3.4, 7, .62), noise(oc, 13, 8, .68), noise(oc, 90, 3, .6)
    col = ramp(big, (.34, (.036, .062, .043)), (.50, (.074, .130, .090)), (.68, (.122, .205, .143)))
    col = mix(ramp(mid, (.54, 0.0), (.72, .8)), col, (.215, .335, .240))                 # สนิมเขียวเป็นหย่อม
    bare = mt("MULTIPLY", ramp(noise(oc, 5.5, 9, .72), (.51, 0.0), (.63, 1.0)), ramp(mid, (.38, .3), (.6, 1.0)))
    col = mix(mt("MULTIPLY", bare, .8), col, (.175, .100, .042))                            # เนื้อโลหะน้ำตาล
    e = mt("MULTIPLY", edges(.006), ramp(mid, (.3, .45), (.6, 1.0)))
    col = mix(mt("MULTIPLY", e, .9), col, (.42, .315, .155))
    cv = cavity(.03)
    col = mix(mt("MULTIPLY", cv, .8), col, (.022, .040, .030))
    L(col, b.inputs["Base Color"])
    ex = mt("MAXIMUM", e, bare)
    L(ramp(ex, (0.0, .28), (1.0, .92)), b.inputs["Metallic"])
    L(mt("ADD", ramp(ex, (0.0, .56), (1.0, .38)), mt("MULTIPLY", tiny, .14)), b.inputs["Roughness"])
    bp = N("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .35, .003
    L(mt("ADD", mt("MULTIPLY", mid, .7), mt("MULTIPLY", tiny, .3)), bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    # เหล็กตีมือ
    m = out["iron"] = bpy.data.materials.get("H_iron") or bpy.data.materials.new("H_iron")
    b, L, N, noise, ramp, mix, mt, edges, cavity = _nodes(m)
    oc = N("TexCoord").outputs["Object"]
    mid, tiny = noise(oc, 16, 7, .65), noise(oc, 60, 4, .6)
    col = ramp(mid, (.32, (.040, .039, .040)), (.66, (.092, .090, .090)))
    rust = ramp(noise(oc, 9, 9, .72), (.57, 0.0), (.70, .75))
    cv = cavity(.03)
    rust = mt("MAXIMUM", rust, mt("MULTIPLY", cv, .55))
    col = mix(rust, col, (.105, .043, .018))
    e = mt("MULTIPLY", edges(.005), ramp(mid, (.3, .4), (.6, 1.0)))
    col = mix(mt("MULTIPLY", e, .8), col, (.27, .26, .25))
    L(col, b.inputs["Base Color"])
    L(ramp(rust, (0.0, .80), (.8, .15)), b.inputs["Metallic"])
    L(ramp(rust, (0.0, .50), (.8, .85)), b.inputs["Roughness"])
    bp = N("Bump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .45, .003
    L(tiny, bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    m = out["soot"] = bpy.data.materials.get("H_soot") or bpy.data.materials.new("H_soot")
    b = bsdf(m)
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = (.012, .012, .011, 1), .95, 0
    # เชือกปอ
    m = out["rope"] = bpy.data.materials.get("H_rope") or bpy.data.materials.new("H_rope")
    b, L, N, noise, ramp, mix, mt, edges, cavity = _nodes(m)
    oc = N("TexCoord").outputs["Object"]
    col = ramp(noise(oc, 45, 6, .7), (.3, (.20, .135, .065)), (.7, (.47, .355, .20)))
    col = mix(mt("MULTIPLY", cavity(.02), .85), col, (.055, .034, .016))
    L(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .92
    return out


def rivet(name, c, d, r, m):
    ob = lathe(name, [(r * 1.0, -.004), (r, .001), (r * .85, r * .38), (r * .5, r * .62), (.0003, r * .70)], seg=10)
    ob.data.transform(Matrix.Translation(c) @ Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4())
    ob.data.materials.append(m)
    return ob


def petals(name, R, t0, length, sign, count, mw, m, h=.006, phase=0.0, wide=1.0, nu=14, nv=16):
    """แถวกลีบบัวนูนต่ำบนผิวกลึง ปลายแหลมชี้ไปทาง sign, R(t)=รัศมีที่ระยะ t (พิกเซล)"""
    V, F = [], []
    for k in range(count):
        a0 = 2 * math.pi * (k + phase) / count
        base = len(V)
        for j in range(nv + 1):
            v = j / nv
            q = max(0, (v - .30) / .70)
            w = (.5 * (1 + math.cos(math.pi * q)) * .88 + .12 * (1 - q)) * (1 + .10 * math.sin(math.pi * min(1, v / .6)))
            t = t0 + sign * length * v
            for i in range(nu + 1):
                u = -1 + 2 * i / nu
                e = 1 - abs(u)
                rim = math.exp(-((e - .20) / .11) ** 2)
                spine = .85 * math.exp(-(u / .13) ** 2) * min(1, 1.6 * (1 - v))
                body = min(1, e / .16)
                H = h * (body * .45 + rim * .55 + spine * .45) * (.45 + .55 * min(1, w * 2.2)) - .0012 * (1 - body)
                r = R(t) * S + H
                a = a0 + u * w * math.pi / count * wide
                V.append((r * math.cos(a), r * math.sin(a), t * S))
        for j in range(nv):
            for i in range(nu):
                q = base + j * (nu + 1) + i
                f = (q, q + 1, q + nu + 2, q + nu + 1)
                F.append(f if sign > 0 else f[::-1])
    ob = mesh(name, V, F, smooth=True)
    ob.data.transform(mw)
    ob.data.materials.append(m)
    return ob


def twisted(name, path, r, m, pitch=6.5):
    """เชือกสามเกลียวตามเส้นทาง"""
    pts = [Vector(p) for p in path]
    d, out = r * .8, [pts[0]]
    acc = 0
    for a, b in zip(pts, pts[1:]):
        l = (b - a).length
        s = d - acc
        while s <= l:
            out.append(a.lerp(b, s / l))
            s += d
        acc = l - (s - d)
    fr, up = [], None
    for i, q in enumerate(out):
        t = (out[min(i + 1, len(out) - 1)] - out[max(i - 1, 0)]).normalized()
        up = t.orthogonal().normalized() if up is None else (up - t * up.dot(t)).normalized()
        fr.append((up.copy(), t.cross(up)))
    for k in range(3):
        st = [q + (u * math.cos(x) + b * math.sin(x)) * r * .50 for i, (q, (u, b)) in enumerate(zip(out, fr)) for x in [2 * math.pi * (i * d / (r * pitch) + k / 3)]]
        ob = tube(f"{name}_{k}", st, r * .56, 7)
        ob.data.materials.append(m)


def P(x, y):
    """พิกเซลด้านข้าง -> (Y, Z) จริง โดยศูนย์เพลาอยู่ที่ Y=0"""
    return ((x - 520) * S, (802 - y) * S)


def bev(ob, w=.006, seg=2):
    m = ob.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = w, seg, "ANGLE", math.radians(35)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    n = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    n.keep_sharp = True
    return ob


def slab(name, px, x0, x1, m, w=.006):
    """แผ่นตัดตามเส้นรอบรูปด้านข้าง หนาจาก x0 ถึง x1"""
    pts = [P(*p) for p in px]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
        pts.reverse()
    ob = loft(name, [[(x0, y, z) for y, z in pts], [(x1, y, z) for y, z in pts]])
    ob.data.materials.append(m)
    return bev(ob, w)


def box(name, c, d, m, rx=0, w=.006):
    x, y, z = (v / 2 for v in d)
    ob = loft(name, [[(-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)] for h in (-z, z)])
    ob.data.transform(Matrix.Translation(c) @ Matrix.Rotation(rx, 4, "X"))
    ob.data.materials.append(m)
    return bev(ob, w)


def turn(name, prof, mw, m, seg=48, cap=True):
    ob = lathe(name, prof, seg=seg, cap=cap)
    ob.data.transform(mw)
    ob.data.materials.append(m)
    ob.data.set_sharp_from_angle(angle=math.radians(38))
    return ob


def ring(name, c, r, t, m, axis="X", seg=24):
    pts = []
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        u, v = r * math.cos(a), r * math.sin(a)
        pts.append(Vector(c) + (Vector((0, u, v)) if axis == "X" else Vector((u, v, 0))))
    ob = tube(name, pts, t, 8)
    ob.data.materials.append(m)
    return ob


def rod(name, pts, r, m, seg=10):
    ob = tube(name, pts, r, seg)
    ob.data.materials.append(m)
    return ob


def build_cannon():
    for o in list(coll("HIGH").objects):
        bpy.data.objects.remove(o)
    M = materials()
    wood, iron, bronze, hemp = M["wood"], M["iron"], M["bronze"], M["rope"]

    # ---- ลำกล้อง: กลึงจากโปรไฟล์ที่วัดตามแกนลำ (ระยะจากปาก, รัศมี) หน่วยพิกเซล ----
    p = [(330, 0), (330, 44), (4, 44), (0, 50), (0, 72), (4, 76), (18, 77), (22, 82), (40, 83), (47, 79), (62, 71), (85, 64),
         (106, 61), (108, 65), (113, 67), (117, 65), (119, 69), (129, 70), (133, 66), (136, 60),
         (300, 63), (468, 67), (471, 72), (478, 74), (484, 71), (487, 76), (500, 77), (505, 73),
         (640, 77), (656, 78), (659, 83), (672, 85), (684, 83), (687, 80),
         (836, 87), (839, 92), (848, 94), (857, 92), (860, 89), (910, 91), (913, 95), (934, 96), (938, 93),
         (943, 90), (949, 84), (955, 76), (961, 66), (966, 55), (971, 42), (975, 28), (980, 20), (990, 20), (996, 26), (1006, 35), (1020, 39), (1034, 36), (1050, 22), (1062, 8), (1067, 0)]
    prof = [(max(r, .05) * S, t * S) for t, r in p]
    y, z = P(45, 109)
    pitch = math.atan(.170)
    mw = Matrix.Translation((0, y, z)) @ Matrix.Rotation(-pitch, 4, "X") @ Matrix.Rotation(-math.pi / 2, 4, "X")
    turn("barrel", prof[::-1], mw, bronze, 64, cap=False)
    b_ = bpy.data.objects["barrel"].data                      # เขม่าดินปืนในรูลำกล้อง
    b_.materials.append(M["soot"])
    nr = len(prof)
    for f in b_.polygons:
        if f.index // 64 >= nr - 4:
            f.material_index = 1
    ty, tz = P(568, 212)
    RX = Matrix.Rotation(math.pi / 2, 4, "Y")
    turn("trunnion", [(.060, -.318), (.066, -.312), (.066, -.21), (.085, -.20), (.085, .20), (.066, .21), (.066, .312), (.060, .318)],
         Matrix.Translation((0, ty, tz)) @ RX, bronze, 32)
    outer = [q for q in p if q[0] >= 18][0:0] + sorted({t: r_ for t, r_ in p[6:]}.items())

    def R(t):
        for (t0, r0), (t1, r1) in zip(outer, outer[1:]):
            if t0 <= t <= t1:
                return r0 + (r1 - r0) * (t - t0) / max(1e-6, t1 - t0)
        return outer[-1][1]
    for n, t0, l, sg, c in (("muzzleA", 106, 40, -1, 16), ("muzzleB", 137, 40, 1, 16), ("mid", 467, 44, -1, 16), ("breech", 911, 48, -1, 18)):
        petals(f"lotus_{n}_back", R, t0, l * .80, sg, c, mw, bronze, .0042, .5)
        petals(f"lotus_{n}", R, t0, l, sg, c, mw, bronze, .0062, 0, .93)
    petals("bud_back", R, 1000, 58, 1, 6, mw, bronze, .0060, .5, 1.05, 14, 20)
    petals("bud_front", R, 997, 48, 1, 6, mw, bronze, .0085, 0, .98, 14, 20)
    vy, vz = P(927, 168)
    box("vent", (0, vy, vz), (.06, .075, .022), bronze, -pitch, .004)

    # ---- แก้มรางปืนสองข้าง ----
    cheek = [(435, 205), (520, 214), (540, 238), (600, 238), (612, 232), (690, 256), (840, 352), (1022, 478), (1335, 682), (1478, 682), (1488, 692),
             (1488, 765), (1444, 800), (1332, 800), (1306, 782), (945, 610), (810, 542), (640, 488), (440, 432), (392, 405), (392, 385), (428, 225)]
    for s, n in ((1, "L"), (-1, "R")):
        a, b = sorted((s * .200, s * .312))
        slab(f"cheek_{n}", cheek, a, b, wood, .008)
        a, b = sorted((s * .192, s * .320))
        gr = (0, .84, -.54)
        grain(bpy.data.objects[f"cheek_{n}"], gr)
        slab(f"band1_{n}", [(1012, 474), (1050, 490), (984, 627), (943, 608)], a, b, iron, .004)
        slab(f"band2_{n}", [(1274, 643), (1310, 660), (1256, 760), (1220, 742)], a, b, iron, .004)
        slab(f"tailplate_{n}", [(1335, 674), (1484, 674), (1496, 688), (1496, 768), (1448, 806), (1330, 806), (1303, 788), (1309, 776), (1334, 794), (1441, 794), (1482, 761), (1482, 694), (1474, 688), (1330, 688)],
             a, b, iron, .003)
        slab(f"capsquare_{n}", [(462, 199), (522, 206), (532, 190), (550, 176), (586, 176), (604, 190), (612, 224), (688, 248), (688, 258), (606, 236), (596, 204), (580, 187), (556, 187), (542, 200), (532, 219), (462, 209)],
             a, b, iron, .003)
        slab(f"frontplate_{n}", [(432, 205), (444, 205), (437, 230), (402, 388), (402, 402), (440, 424), (436, 436), (386, 408), (386, 385), (421, 225)], a, b, iron, .003)
        slab(f"axlestrap_{n}", [(500, 398), (605, 418), (585, 470), (635, 484), (628, 496), (575, 484), (492, 470)], a, b, iron, .004)
        for i, (px, py) in enumerate(((1017, 516), (977, 592), (1272, 685), (1252, 724), (1468, 700), (1468, 764), (1345, 785))):
            rivet(f"rivet{i}_{n}", (s * .320, *P(px, py)), (s, 0, 0), .0125, iron)
        for i, (py, zz) in enumerate(((258, 1.09), (330, .95), (392, .82))):
            xf = 435 - (py - 205) * .20
            rivet(f"frivet{i}_{n}", (s * .256, P(xf - 13, py)[0], zz), (0, -1, 0), .014, iron)
        for i, (px, py, dd) in enumerate(((488, 201, (0, -.1, 1)), (655, 236, (0, .35, 1)))):
            rivet(f"capbolt{i}_{n}", (s * .256, *P(px, py)), dd, .017, iron)
        for i, (px, py) in enumerate(((1031, 482), (1292, 650))):
            rivet(f"trivet{i}_{n}", (s * .256, *P(px, py - 1)), (0, .54, .84), .012, iron)
        for i, (px, py) in enumerate(((470, 345), (903, 513))):
            cy, cz = P(px, py)
            ring(f"lashring{i}_{n}", (s * .345, cy, cz), .052, .0095, iron)
            rod(f"ringbolt{i}_{n}", [(s * .30, cy, cz + .054), (s * .352, cy, cz + .054)], .014, iron)
        hy, hz = P(1390, 736)
        for q in (-1, 1):
            box(f"handlepad{q}_{n}", (s * .318, hy + q * .115, hz), (.020, .060, .066), iron, 0, .004)
            for q2 in (-1, 1):
                rivet(f"hrivet{q}{q2}_{n}", (s * .328, hy + q * .115, hz + q2 * .022), (s, 0, 0), .007, iron)
        rod(f"handle_{n}", [(s * .318, hy - .108, hz), (s * .350, hy - .104, hz), (s * .366, hy - .085, hz), (s * .368, hy, hz), (s * .366, hy + .085, hz), (s * .350, hy + .104, hz), (s * .318, hy + .108, hz)], .0145, iron, 12)
        ey, ez = P(1490, 733)
        rod(f"towhook_{n}", [(s * .30, ey - .02, ez), (s * .30, ey + .06, ez - .008), (s * .31, ey + .115, ez - .014)], [.013, .013, .010], iron)

    # ---- ไม้ขวาง ลิ่ม และเพลา ----
    for n, px, d in (("transom_front", (455, 373), (.42, .10, .25)), ("transom_mid", (760, 440), (.42, .16, .13)), ("transom_tail", (1395, 733), (.42, .17, .15))):
        c = P(*px)
        grain(box(n, (0, *c), d, wood, 0, .008), (1, 0, 0))
    grain(slab("quoin", [(866, 373), (1008, 355), (1005, 416), (905, 408)], -.075, .075, wood), f=lambda c: (c.x + c.y, c.z, .3 * (c.x - c.y)))
    grain(slab("quoin_bed", [(860, 402), (1027, 420), (1018, 474), (800, 440)], -.10, .10, wood), f=lambda c: (c.x + c.y, c.z, .3 * (c.x - c.y)))
    grain(box("axletree", (0, 0, .566), (.86, .15, .17), wood, 0, .01), (1, 0, 0))
    grain(rod("axle", [(-.772, 0, .566), (.772, 0, .566)], .045, wood, 20), f=lambda c: (math.atan2(c.z - .566, c.y) * .14, c.x, math.hypot(c.y, c.z - .566)))
    ty2, tz2 = P(1395, 700)
    rod("traverse_handle", [(-.07, ty2, tz2 + .01), (-.06, ty2, tz2 + .06), (.06, ty2, tz2 + .06), (.07, ty2, tz2 + .01)], .012, iron)

    # ---- ล้อ 12 ซี่ ----
    for s, n in ((1, "L"), (-1, "R")):
        W = Matrix.Translation((s * .582, 0, .566)) @ (RX if s > 0 else RX @ Matrix.Rotation(math.pi, 4, "X"))
        turn(f"wheel_{n}_tyre", [(.552, -.052), (.566, -.049), (.566, .049), (.552, .052), (.552, -.052)], W, iron, 64, False)
        for q in range(6):                         # กงล้อ 6 ท่อน มีรอยต่อจริง
            a0, a1 = 2 * math.pi * (q + .25) / 6 + .0035, 2 * math.pi * (q + 1.25) / 6 - .0035
            rg = []
            for i in range(13):
                a = a0 + (a1 - a0) * i / 12
                rg.append([(s * .582 + x, rr * math.cos(a), .566 + rr * math.sin(a)) for x, rr in ((-.047, .464), (.047, .464), (.047, .553), (-.047, .553))])
            f = loft(f"wheel_{n}_felloe{q}", rg)
            f.data.materials.append(wood)
            grain(bev(f, .006), f=lambda c: (math.atan2(c.z - .566, c.y) * .51, c.x, math.hypot(c.y, c.z - .566)))
            for q2, da in enumerate((-.075, .075)):
                a = a1 + .0035 + da
                rivet(f"wheel_{n}_pin{q}{q2}", (s * .629, .508 * math.cos(a), .566 + .508 * math.sin(a)), (s, 0, 0), .009, iron)
            for q2 in (0, 1):
                a = 2 * math.pi * (q + .5 * q2) / 6 + .13
                rivet(f"wheel_{n}_tpin{q}{q2}", (s * .582, .566 * math.cos(a), .566 + .566 * math.sin(a)), (0, math.cos(a), math.sin(a)), .010, iron)
        # +z ของดุม = ด้านนอก
        grain(turn(f"wheel_{n}_hub", [(.082, -.150), (.098, -.140), (.104, -.115), (.135, -.080), (.142, -.05), (.142, .05), (.132, .066), (.100, .098), (.074, .130), (.064, .134)], W, wood, 40), f=lambda c: (math.atan2(c.z - .566, c.y) * .14, c.x, math.hypot(c.y, c.z - .566)))
        for k, (r, a, b) in enumerate(((.092, -.166, -.118), (.114, -.114, -.098), (.080, .112, .140))):
            turn(f"wheel_{n}_hubband{k}", [(.05, a), (r, a), (r, b), (.05, b)], W, iron, 40)
        for i in range(12):
            a = math.pi / 2 + i * math.pi / 6
            d = Vector((0, math.cos(a), math.sin(a)))
            c = Vector((s * .582, 0, .566))
            grain(rod(f"wheel_{n}_spoke{i:02d}", [c + d * .12, c + d * .24, c + d * .38, c + d * .475], [.031, .027, .024, .026], wood, 12), d)
        box(f"wheel_{n}_linchpin", (s * .735, 0, .566), (.018, .024, .175), iron, 0, .004)

    # ---- เชือกขดบนแก้มขวา: ขดยาวต่อเนื่อง รัดกลาง ปลายห้อย ----
    import random
    rnd = random.Random(7)
    A, B = Vector((-.256, *P(1096, 520))), Vector((-.256, *P(1318, 667)))
    ax = (B - A).normalized()
    mid, half = (A + B) / 2, (B - A).length / 2
    nn = Vector((1, 0, 0)).cross(ax)
    if nn.z < 0:
        nn = -nn
    path, loops = [], 9
    jit = [(rnd.uniform(.90, 1.0), rnd.uniform(.90, 1.0)) for _ in range(loops + 1)]
    for i in range(loops * 40 + 1):
        f = i / 40
        k = min(int(f), loops - 1)
        c, sn = math.cos(2 * math.pi * f), math.sin(2 * math.pi * f)
        lay = (k * 5) % loops / (loops - 1)                     # กระจายวงกว้างแคบ
        w = .020 + .066 * lay
        pinch = .42 + .58 * min(1, abs(c) * 1.5)
        hgt = .017 + .040 * (1 - lay) * (.45 + .55 * abs(c)) + .012 * (1 + sn) * .5
        path.append(mid + ax * (half * c * jit[k][0 if c > 0 else 1]) + Vector((1, 0, 0)) * (w * sn * pinch) + nn * hgt)
    twisted("rope_coil", path, .0118, hemp)
    core = []                                                 # แกนทึบใต้ขดเชือก กันรูโหว่ตอนเบค
    for f, w, h in ((-.93, .02, .02), (-.80, .062, .040), (-.5, .066, .046), (0, .040, .052), (.5, .066, .046), (.80, .062, .040), (.93, .02, .02)):
        core.append([mid + ax * half * f + Vector((1, 0, 0)) * (w * math.cos(t)) + nn * (.004 + h * .5 + h * .5 * math.sin(t)) for t in [2 * math.pi * q / 16 for q in range(16)]])
    o = loft("rope_core", core, smooth=True)
    o.data.materials.append(hemp)
    twisted("rope_wrap", [mid + ax * ((i / 24 - 2.5) * .021) + Vector((1, 0, 0)) * (.052 * math.cos(2 * math.pi * i / 24)) + nn * (.034 + .046 * math.sin(2 * math.pi * i / 24)) for i in range(121)], .0112, hemp)

    def curve(c, n=24):
        c = [Vector(v) for v in c]
        return [((1 - t) ** 3) * c[0] + 3 * t * (1 - t) ** 2 * c[1] + 3 * t * t * (1 - t) * c[2] + t ** 3 * c[3] for t in [i / n for i in range(n + 1)]]
    up = mid - ax * half
    twisted("rope_end1", curve([mid - ax * .05 + nn * .07, up + nn * .10, up - ax * .05 + nn * .10, up - ax * .05 + nn * .055 + Vector((.04, 0, 0))]), .0112, hemp)
    dn = mid + ax * half
    twisted("rope_end2", curve([mid + ax * .05 + nn * .06, dn + nn * .09 + Vector((-.05, 0, 0)), dn + ax * .02 + Vector((-.115, 0, .02)), dn + ax * .01 + Vector((-.105, 0, -.13))]), .0112, hemp)
    import bmesh
    for o in coll("HIGH").objects:                            # หันผิวออกนอกทุกชิ้นทึบ ไม่งั้นเบคออกมาดำ
        if not o.name.startswith(("lotus", "bud")):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(o.data)
            bm.free()
    bpy.context.view_layer.update()
    return len(coll("HIGH").objects)


# ================= ตัวเกม (LOW) และการเบค =================
PARTS = {"barrel": 0, "cheek": 1, "centre": 2, "wheel": 3, "rope": 4}
GAP = 4.0                                              # ระยะแยกชิ้นตอนเบค กันสีข้ามชิ้น


def part_of(n):
    if n.startswith(("barrel", "trunnion", "vent", "lotus", "bud")):
        return "barrel"
    if n.startswith("wheel_L"):
        return "wheel"
    if n.startswith("rope"):
        return "rope"
    if n.endswith("_L"):
        return "cheek"
    if n.startswith("wheel_R") or n.endswith("_R"):
        return None                                    # ข้างขวาใช้เท็กซ์เจอร์ร่วมกับข้างซ้าย
    return "centre"


def low_parts(m):
    """สร้างชิ้นส่วนตัวเกมลงใน HIGH ชั่วคราว คืน {part: [objects]}"""
    out = {k: [] for k in PARTS}

    def add(part, ob):
        ob.modifiers.clear()
        ob.data.materials.clear()
        out[part].append(ob)
        return ob

    def sl(part, name, px, a, b):
        return add(part, slab("lo_" + name, px, a, b, m))
    y, z = P(45, 109)
    mw = Matrix.Translation((0, y, z)) @ Matrix.Rotation(-math.atan(.170), 4, "X") @ Matrix.Rotation(-math.pi / 2, 4, "X")
    p = [(300, 1), (300, 44), (2, 45), (0, 72), (6, 77), (40, 83), (62, 71), (106, 62), (113, 68), (129, 70), (137, 61), (468, 68), (476, 75), (500, 77), (508, 73),
         (656, 78), (661, 85), (684, 83), (690, 80), (836, 88), (846, 95), (862, 90), (911, 92), (916, 97), (938, 94), (951, 82), (964, 60), (975, 28), (984, 20), (996, 26), (1008, 39), (1024, 42), (1040, 36), (1058, 15), (1068, 1)]
    add("barrel", turn("lo_barrel", [(r * S, t * S) for t, r in p][::-1], mw, m, 32, False))
    ty, tz = P(568, 212)
    RX = Matrix.Rotation(math.pi / 2, 4, "Y")
    for s in (-1, 1):
        q = [(.085, .10), (.085, .20), (.066, .21), (.066, .318)]
        add("barrel", turn(f"lo_tr{s}", q if s > 0 else [(r_, -h) for r_, h in q[::-1]], Matrix.Translation((0, ty, tz)) @ RX, m, 14))
    vy, vz = P(927, 168)
    add("barrel", box("lo_vent", (0, vy, vz), (.06, .075, .022), m, -math.atan(.170)))
    a, b = .200, .312
    sl("cheek", "cheek", [(435, 205), (520, 214), (540, 238), (600, 238), (612, 232), (690, 256), (840, 352), (1022, 478), (1335, 682), (1478, 682), (1488, 692),
                          (1488, 765), (1444, 800), (1332, 800), (1306, 782), (945, 610), (810, 542), (640, 488), (440, 432), (392, 405), (392, 385), (428, 225)], a, b)
    a, b = .192, .320
    for n, px in (("b1", [(1012, 474), (1050, 490), (984, 627), (943, 608)]), ("b2", [(1274, 643), (1310, 660), (1256, 760), (1220, 742)]),
                  ("tail", [(1335, 674), (1484, 674), (1496, 688), (1496, 768), (1448, 806), (1330, 806), (1303, 788), (1309, 776), (1334, 794), (1441, 794), (1482, 761), (1482, 694), (1474, 688), (1330, 688)]),
                  ("cap", [(462, 199), (522, 206), (532, 190), (550, 176), (586, 176), (604, 190), (612, 224), (688, 248), (688, 258), (606, 236), (596, 204), (580, 187), (556, 187), (542, 200), (532, 219), (462, 209)]),
                  ("front", [(432, 205), (444, 205), (437, 230), (402, 388), (402, 402), (440, 424), (436, 436), (386, 408), (386, 385), (421, 225)]),
                  ("axs", [(500, 398), (605, 418), (585, 470), (635, 484), (628, 496), (575, 484), (492, 470)])):
        sl("cheek", n, px, a, b)
    for i, (px, py) in enumerate(((470, 345), (903, 513))):
        cy, cz = P(px, py)
        pts = [(.345, cy + .052 * math.cos(t), cz + .052 * math.sin(t)) for t in [2 * math.pi * q / 12 for q in range(13)]]
        add("cheek", tube(f"lo_ring{i}", pts, .0098, 5))
        add("cheek", tube(f"lo_rb{i}", [(.31, cy, cz + .054), (.353, cy, cz + .054)], .015, 6))
    hy, hz = P(1390, 736)
    for q in (-1, 1):
        add("cheek", box(f"lo_pad{q}", (.318, hy + q * .115, hz), (.020, .060, .066), m))
    add("cheek", tube("lo_handle", [(.318, hy - .108, hz), (.358, hy - .098, hz), (.368, hy - .06, hz), (.368, hy + .06, hz), (.358, hy + .098, hz), (.318, hy + .108, hz)], .015, 6))
    ey, ez = P(1490, 733)
    add("cheek", tube("lo_hook", [(.30, ey - .02, ez), (.30, ey + .06, ez - .008), (.31, ey + .115, ez - .014)], [.0135, .0135, .0105], 6))
    for n, px, d in (("t1", (455, 373), (.42, .10, .25)), ("t2", (760, 440), (.42, .16, .13)), ("t3", (1395, 733), (.42, .17, .15))):
        add("centre", box("lo_" + n, (0, *P(*px)), d, m))
    sl("centre", "q1", [(866, 373), (1008, 355), (1005, 416), (905, 408)], -.075, .075)
    sl("centre", "q2", [(860, 402), (1027, 420), (1018, 474), (800, 440)], -.10, .10)
    add("centre", box("lo_axletree", (0, 0, .566), (.86, .15, .17), m))
    add("centre", tube("lo_axle", [(-.772, 0, .566), (.772, 0, .566)], .0455, 12))
    ty2, tz2 = P(1395, 700)
    add("centre", tube("lo_trav", [(-.07, ty2, tz2 + .01), (-.06, ty2, tz2 + .06), (.06, ty2, tz2 + .06), (.07, ty2, tz2 + .01)], .0125, 6))
    W = Matrix.Translation((.582, 0, .566)) @ RX
    add("wheel", turn("lo_rim", [(.464, -.047), (.553, -.047), (.553, -.052), (.567, -.052), (.567, .052), (.553, .052), (.553, .047), (.464, .047), (.464, -.047)], W, m, 48, False))
    add("wheel", turn("lo_hub", [(.093, -.166), (.093, -.118), (.114, -.114), (.114, -.098), (.139, -.078), (.143, 0), (.139, .058), (.102, .098), (.082, .112), (.080, .140)], W, m, 18))
    for i in range(12):
        t = math.pi / 2 + i * math.pi / 6
        d, c = Vector((0, math.cos(t), math.sin(t))), Vector((.582, 0, .566))
        add("wheel", tube(f"lo_sp{i}", [c + d * .125, c + d * .47], [.032, .026], 7))
    add("wheel", box("lo_pin", (.735, 0, .566), (.018, .024, .175), m))
    # เชือก: เปลือกคลุมขดเชือกกับปลายสองเส้น
    A, B = Vector((-.256, *P(1096, 520))), Vector((-.256, *P(1318, 667)))
    ax = (B - A).normalized()
    mid, half, X = (A + B) / 2, (B - A).length / 2, Vector((1, 0, 0))
    nn = X.cross(ax)
    nn = -nn if nn.z < 0 else nn
    rg = []
    for f, w, h in ((-1.02, .026, .034), (-.94, .060, .052), (-.72, .086, .064), (-.42, .078, .068), (-.21, .054, .070), (-.19, .060, .088), (.19, .060, .088), (.21, .054, .070), (.42, .078, .068), (.72, .086, .064), (.94, .060, .052), (1.02, .026, .034)):
        rg.append([mid + ax * half * f + X * (w * math.cos(t)) + nn * (h * .5 + h * .5 * math.sin(t)) for t in [2 * math.pi * q / 12 for q in range(12)]])
    add("rope", loft("lo_coil", rg))

    def curve(c, n):
        c = [Vector(v) for v in c]
        return [((1 - t) ** 3) * c[0] + 3 * t * (1 - t) ** 2 * c[1] + 3 * t * t * (1 - t) * c[2] + t ** 3 * c[3] for t in [i / n for i in range(n + 1)]]
    up, dn = mid - ax * half, mid + ax * half
    add("rope", tube("lo_e1", curve([mid - ax * .05 + nn * .07, up + nn * .10, up - ax * .05 + nn * .10, up - ax * .05 + nn * .055 + X * .04], 8), .0122, 6))
    add("rope", tube("lo_e2", curve([mid + ax * .05 + nn * .06, dn + nn * .09 - X * .05, dn + ax * .02 + Vector((-.115, 0, .02)), dn + ax * .01 + Vector((-.105, 0, -.13))], 8), .0122, 6))
    bpy.context.view_layer.update()
    return out


def build_low():
    """รวมชิ้นตัวเกมเป็นเมชเดียวแบบแยกระยะ พร้อมตะเข็บ UV"""
    import bmesh
    m = bpy.data.materials.get("_lo") or bpy.data.materials.new("_lo")
    parts = low_parts(m)
    bm = bmesh.new()
    lay = bm.faces.layers.int.new("part")
    for k, obs in parts.items():
        off = Vector((PARTS[k] * GAP, 0, 0))
        for o in obs:
            n = o.get("ring", 0)
            vs = [bm.verts.new(o.matrix_world @ v.co + off) for v in o.data.vertices]
            fs = []
            for f in o.data.polygons:
                g = bm.faces.new([vs[i] for i in f.vertices])
                g[lay] = PARTS[k]
                g.smooth = True
                fs.append(g)
            bmesh.ops.recalc_face_normals(bm, faces=fs)
            if n:
                for i in range(len(vs) // n - 1):
                    e = bm.edges.get((vs[i * n], vs[(i + 1) * n]))
                    if e:
                        e.seam = True
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(52):
            e.smooth = False
            e.seam = True
    me = bpy.data.meshes.new("cannon_bake")
    bm.to_mesh(me)
    bm.free()
    for obs in parts.values():
        for o in obs:
            bpy.data.objects.remove(o)
    ob = link(bpy.data.objects.new("cannon_bake", me), "LOW")
    ob.data.uv_layers.new(name="UVMap")
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=.002)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=.003)
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def bake_cannon(size=2048, ao=64):
    low = bpy.data.objects["cannon_bake"]
    hi = []
    for o in coll("HIGH").objects:
        k = part_of(o.name)
        if k:
            o.location.x = PARTS[k] * GAP
            hi.append(o)
    bpy.context.view_layer.update()
    try:
        return bake(hi, low, "cannon_field", size=size, extrusion=.018, ao_samples=ao)
    finally:
        for o in coll("HIGH").objects:
            o.location.x = 0
        bpy.context.view_layer.update()


def finish_cannon(tex=1024):
    """แยกเป็นชิ้นขยับได้ กระจกข้างขวา ตั้งจุดหมุน LOD กล่องชน socket"""
    import bmesh
    src = bpy.data.objects["cannon_bake"]
    for c in ("LOD", "COL", "SOCKET"):
        for o in list(coll(c).objects):
            bpy.data.objects.remove(o)
    for o in list(coll("LOW").objects):                       # ล้างเฉพาะตัวเกมชุดเก่า
        if o is not src:
            bpy.data.objects.remove(o)
    for o in coll("HIGH").objects:                            # กันชื่อชนกับตัวเกม
        if not o.name.startswith("hi_"):
            o.name = "hi_" + o.name
    ty, tz = P(568, 212)

    def cut(name, ids, origin, mirror=(), only_mirror=False):
        bm = bmesh.new()
        bm.from_mesh(src.data)
        lay = bm.faces.layers.int["part"]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] not in ids], context="FACES")
        for v in bm.verts:
            v.co.x -= v.link_faces[0][lay] * GAP
        if mirror:
            g = [f for f in bm.faces if f[lay] in mirror]
            if only_mirror:
                vs = {v for f in g for v in f.verts}
            else:
                d = bmesh.ops.duplicate(bm, geom=list({v for f in g for v in f.verts} | {e for f in g for e in f.edges} | set(g)))["geom"]
                vs = {x for x in d if isinstance(x, bmesh.types.BMVert)}
                g = [x for x in d if isinstance(x, bmesh.types.BMFace)]
            for v in vs:
                v.co.x *= -1
            bmesh.ops.reverse_faces(bm, faces=g)
        for v in bm.verts:
            v.co -= Vector(origin)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(src.data.materials[0])
        ob = link(bpy.data.objects.new(name, me), "LOW")
        ob.location = origin
        return ob
    ob = src
    body = cut("cannon_field", {1, 2, 4}, (0, 0, 0), {1})
    kids = [cut("barrel", {0}, (0, ty, tz)), cut("wheel_L", {3}, (.582, 0, .566)), cut("wheel_R", {3}, (-.582, 0, .566), {3}, True)]
    if src.name in coll("LOW").objects:
        coll("LOW").objects.unlink(src)
    src.use_fake_user = True
    for o in kids:
        o.parent = body
    bpy.context.view_layer.update()
    lods = []
    for o in [body, *kids]:
        lods += make_lods(o)
    for n, c, d in (("carriage", (0, .72, .52), (.66, 2.15, .95)), ("barrel", (0, .02, 1.22), (.42, 2.15, .52)), ("wheel_L", (.60, 0, .566), (.34, 1.13, 1.13)), ("wheel_R", (-.60, 0, .566), (.34, 1.13, 1.13))):
        x, y, z = (v / 2 for v in d)
        link(loft("COL_" + n, [[(-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)] for h in (-z, z)], collection="COL"), "STUDIO")
        o = bpy.data.objects["COL_" + n]
        coll("STUDIO").objects.unlink(o)
        o.location = c
        o.hide_render = True
        o.display_type = "WIRE"
    socket("muzzle", (0, *P(45, 109)), parent=kids[0])
    socket("fuse", (0, *P(927, 160)), parent=kids[0])
    socket("crew_L", (.95, .9, 0), parent=body)
    socket("crew_R", (-.95, .9, 0), parent=body)
    if tex:
        for ch in ("BaseColor", "Normal", "ORM"):
            im = bpy.data.images[f"T_cannon_field_{ch}"]
            if im.size[0] > tex:
                im.scale(tex, tex)
                im.filepath_raw = os.path.join(ROOT, "textures", f"{im.name}_{tex}.png")
                im.save()
    return lods
