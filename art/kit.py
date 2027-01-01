"""Cap Atlas 3D 圖像工具：用 Blender (bpy) 以程式建模、打光、算圖。
所有圖共用同一台等角相機與同一組光，標籤位置會輸出成 JSON，讓網頁用真文字疊在圖上。"""
import bpy, bmesh, math, json, os, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

OUT = os.environ.get("ATLAS_OUT", os.path.join(os.path.dirname(__file__), "..", "assets", "img"))
QUICK = os.environ.get("ATLAS_QUICK")
_mats = {}
_parent = [Matrix.Identity(4)]
ANCHORS = {}

# ---------- 場景 ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear(); ANCHORS.clear(); _parent[:] = [Matrix.Identity(4)]
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    if not w.node_tree.nodes.get("World Output"):
        o = w.node_tree.nodes.new("ShaderNodeOutputWorld"); w.node_tree.links.new(bg.outputs[0], o.inputs[0])
    bg.inputs[0].default_value = (0.86, 0.93, 1, 1); bg.inputs[1].default_value = 0.72
    s = bpy.data.lights.new("sun", "SUN"); s.energy = 3.0; s.angle = math.radians(9); s.color = (1, 0.955, 0.88)
    so = bpy.data.objects.new("sun", s); so.rotation_euler = (math.radians(42), math.radians(-14), math.radians(-62)); sc.collection.objects.link(so)
    f = bpy.data.lights.new("fill", "SUN"); f.energy = 0.5; f.angle = math.radians(60); f.color = (0.8, 0.9, 1)
    fo = bpy.data.objects.new("fill", f); fo.rotation_euler = (math.radians(55), 0, math.radians(60)); sc.collection.objects.link(fo)
    sc.render.engine = "CYCLES"; c = sc.cycles
    c.device = "CPU"; c.samples = 12 if QUICK else 30; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05 if QUICK else 0.05
    c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 8
    c.caustics_reflective = c.caustics_refractive = False
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.28
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"

def camera(center=(0, 0, 0), scale=10, az=-45, el=33, size=(1600, 1200)):
    sc = bpy.context.scene
    cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.ortho_scale = scale; cam.clip_end = 500
    ob = bpy.data.objects.new("cam", cam); sc.collection.objects.link(ob)
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    ob.location = Vector(center) + d * 100
    ob.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.camera = ob; k = 0.4 if QUICK else 1
    sc.render.resolution_x = int(size[0] * k); sc.render.resolution_y = int(size[1] * k)

def fit(size, pad=.03, az=-45, el=33):
    """依實際頂點自動取景，讓主體置中並留 pad 邊界。"""
    import numpy as np
    sc = bpy.context.scene
    if sc.camera: bpy.data.objects.remove(sc.camera, do_unlink=True)
    camera((0, 0, 0), 10, az, el, size); bpy.context.view_layer.update(); inv = np.array(sc.camera.matrix_world.inverted()); lo = np.array([1e9, 1e9]); hi = -lo
    for o in sc.objects:
        if o.type == "MESH": n = len(o.data.vertices); v = np.empty(n * 3, "f"); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        elif o.type in ("CURVE", "FONT"): v = np.array([list(c) for c in o.bound_box])
        else: continue
        v = np.c_[v, np.ones(len(v))] @ (inv @ np.array(o.matrix_world)).T; lo = np.minimum(lo, v[:, :2].min(0)); hi = np.maximum(hi, v[:, :2].max(0))
    w, h = hi - lo; ar = size[0] / size[1]; sc.camera.data.ortho_scale = max(w, h * ar) * (1 + 2 * pad) if ar >= 1 else max(h, w / ar) * (1 + 2 * pad)
    sc.camera.location = sc.camera.matrix_world @ Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0))

def catcher(z=0, size=200):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); o = bpy.context.object; o.is_shadow_catcher = True

def anchor(name, p):
    ANCHORS[name] = _parent[-1] @ Vector(p)

def render(name, q=86):
    from PIL import Image
    sc = bpy.context.scene; os.makedirs(os.path.dirname(os.path.join(OUT, name)), exist_ok=True)
    png = os.path.join(os.environ.get("ATLAS_TMP", "/tmp"), name.replace("/", "-") + ".png"); sc.render.filepath = png
    bpy.context.view_layer.update(); only = os.environ.get("ATLAS_META")   # ATLAS_META=1：不算圖，只更新標籤座標
    if not only: bpy.ops.render.render(write_still=True)
    pts = {}
    for k, p in ANCHORS.items():
        v = world_to_camera_view(sc, sc.camera, p); pts[k] = [round(v.x * 100, 2), round((1 - v.y) * 100, 2)]
    u = sc.camera.data.ortho_scale; W, H = sc.render.resolution_x, sc.render.resolution_y
    if only: W, H = Image.open(os.path.join(OUT, name + ".webp")).size
    json.dump({"w": W, "h": H, "units": round(u if W >= H else u * W / H, 3), "anchors": pts}, open(os.path.join(OUT, name + ".json"), "w"), ensure_ascii=False)
    if only: return print("META", name)
    im = Image.open(png)
    im.save(os.path.join(OUT, name + ".webp"), quality=q, method=6)
    if im.width > 1000: im.resize((800, round(800 * im.height / im.width)), Image.LANCZOS).save(os.path.join(OUT, name + "-sm.webp"), quality=q, method=6)
    print("RENDERED", name, im.size)

# ---------- 材質 ----------
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def mat(color, rough=0.62, metal=0.0, emit=0.0, alpha=1.0, coat=0.0):
    key = (color, rough, metal, emit, alpha, coat)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(str(key))
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes.get("Principled BSDF"); c = (*lin(color), 1)
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    _mats[key] = m; return m

def _m(m): return mat(m) if isinstance(m, str) else m

class at:
    """在區域座標系裡建模： with at((x,y,z), rot=度, s=縮放): ..."""
    def __init__(s, loc=(0, 0, 0), rot=0, s_=1.0, tilt=(0, 0)):
        s.m = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Rotation(math.radians(tilt[0]), 4, "X") @ Matrix.Rotation(math.radians(tilt[1]), 4, "Y") @ Matrix.Scale(s_, 4)
    def __enter__(s): _parent.append(_parent[-1] @ s.m)
    def __exit__(s, *a): _parent.pop()

def _obj(me, m, smooth=30):
    me.materials.append(_m(m)); o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o)
    o.matrix_world = _parent[-1].copy()
    if smooth:
        for p in me.polygons: p.use_smooth = True
        try: me.set_sharp_from_angle(angle=math.radians(smooth))
        except Exception: pass
    return o

# ---------- 基本形 ----------
def _offset(pts, d):
    n = len(pts); out = []
    for i in range(n):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        e1 = Vector((b[0] - a[0], b[1] - a[1])); e2 = Vector((c[0] - b[0], c[1] - b[1]))
        if e1.length < 1e-9: e1 = e2
        if e2.length < 1e-9: e2 = e1
        n1 = Vector((e1.y, -e1.x)).normalized(); n2 = Vector((e2.y, -e2.x)).normalized(); nn = (n1 + n2)
        nn = nn.normalized() if nn.length > 1e-6 else n1
        k = 1 / max(0.5, nn.dot(n1)); out.append((b[0] - nn.x * d * k, b[1] - nn.y * d * k))
    return out

def prism(pts, z0, z1, m, bevel=0.03, both=False, seg=4):
    """任意外形（逆時針點列）往上擠出，頂緣倒圓。"""
    bm = bmesh.new(); rings = []
    b = min(bevel, (z1 - z0) * (0.5 if both else 1))
    prof = []
    if both and b > 0:
        for i in range(seg + 1): t = math.pi / 2 * i / seg; prof.append((b * (1 - math.sin(t)), z0 + b * (1 - math.cos(t))))
    else: prof.append((0, z0))
    if b > 0:
        for i in range(seg + 1): t = math.pi / 2 * i / seg; prof.append((b * (1 - math.cos(t)), z1 - b + b * math.sin(t)))
    else: prof.append((0, z1))
    for ins, z in prof:
        pp = _offset(pts, ins) if ins > 1e-6 else pts
        rings.append([bm.verts.new((x, y, z)) for x, y in pp])
    n = len(pts)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    bm.faces.new(rings[-1]); bm.faces.new(list(reversed(rings[0])))
    me = bpy.data.meshes.new("p"); bm.to_mesh(me); bm.free()
    return _obj(me, m, 40)

def rrect(w, d, r, cx=0, cy=0, seg=6):
    r = min(r, w * .488, d * .488); pts = []
    for (sx, sy, a0) in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (d / 2 - r) + r * math.sin(a)))
    return pts

def box(w, d, h, loc=(0, 0, 0), m="#ffffff", r=0.03, bevel=0.03, both=True, rot=0):
    """loc 為底面中心。"""
    with at(loc, rot): return prism(rrect(w, d, max(r, 0.001)), 0, h, m, bevel, both)

def circ(r, n=48, cx=0, cy=0): return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

def cyl(r, h, loc=(0, 0, 0), m="#ffffff", bevel=0.02, n=48, both=True):
    with at(loc): return prism(circ(r, n), 0, h, m, bevel, both)

def lathe(profile, m, loc=(0, 0, 0), n=48):
    """profile: [(r,z),…] 由下而上旋轉成形。"""
    bm = bmesh.new(); rings = []
    for r, z in profile: rings.append([bm.verts.new((max(r, 1e-4) * math.cos(2 * math.pi * i / n), max(r, 1e-4) * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[-1]); bm.faces.new(list(reversed(rings[0])))
    me = bpy.data.meshes.new("l"); bm.to_mesh(me); bm.free()
    with at(loc): return _obj(me, m, 35)

def cone(r0, r1, h, loc=(0, 0, 0), m="#ffffff", n=48): return lathe([(r0, 0), (r1, h)], m, loc, n)

def ball(r, loc=(0, 0, 0), m="#ffffff", sq=(1, 1, 1), sub=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * sq[0], v.co.y * sq[1], v.co.z * sq[2]))
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free()
    with at(loc): return _obj(me, m, 180)

def tube(pts, r, m, smooth=True, res=10, cyclic=False):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.resolution_u = res; cu.use_fill_caps = True
    if smooth and len(pts) > 2:
        s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1); s.order_u = 3; s.use_endpoint_u = True
    else: s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    s.use_cyclic_u = cyclic
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    cu.materials.append(_m(m)); o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); o.matrix_world = _parent[-1].copy(); return o

def torus(R, r, loc=(0, 0, 0), m="#ffffff", n=72, k=20, arc=360, flat=1.0):
    bm = bmesh.new(); vs = []; full = arc >= 360; cnt = n if full else n + 1
    for i in range(cnt):
        a = math.radians(arc) * i / n
        vs.append([bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * flat * math.sin(b))) for b in (2 * math.pi * j / k for j in range(k))])
    for i in range(n if full else n):
        a, b = vs[i], vs[(i + 1) % cnt]
        for j in range(k): bm.faces.new((a[j], b[j], b[(j + 1) % k], a[(j + 1) % k]))
    if not full: bm.faces.new(list(reversed(vs[0]))); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("r"); bm.to_mesh(me); bm.free()
    with at(loc): return _obj(me, m, 60)

def ringwall(ro, ri, h, loc, m, bevel=0.02, n=96):
    b = bevel
    prof = [(ri, 0), (ro, 0), (ro, h - b), (ro - b * .3, h - b * .3), (ro - b, h), (ri + b, h), (ri + b * .3, h - b * .3), (ri, h - b)]
    bm = bmesh.new(); rs = [[bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in prof]
    for a, c in zip(rs, rs[1:] + rs[:1]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
    me = bpy.data.meshes.new("w"); bm.to_mesh(me); bm.free()
    with at(loc): return _obj(me, m, 40)

def upright(pts, th, m, bevel=0.02):
    """把 XY 外形立起來（面朝 -Y），底邊在 z=0。回傳前先用 at() 定位。"""
    with at((0, th / 2, 0), 0, 1, (90, 0)): return prism(pts, 0, th, m, bevel, True)

def text(s, size, loc, m, rot=0, tilt=(0, 0), depth=0.01, font=None):
    cu = bpy.data.curves.new("tx", "FONT"); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if font: cu.font = bpy.data.fonts.load(font)
    cu.materials.append(_m(m)); o = bpy.data.objects.new("tx", cu); bpy.context.scene.collection.objects.link(o)
    with at(loc, rot, 1, tilt): o.matrix_world = _parent[-1].copy()
    return o

# ---------- 小道具 ----------
GREENS = ["#5E9E5A", "#76B061", "#4C8A5B", "#8CBF6A"]
def tree(loc, s=1.0, c=None, fruit=None):
    c = c or random.choice(GREENS)
    with at(loc, random.random() * 360, s):
        cyl(0.03, 0.18, (0, 0, 0), "#8A6243", 0.005, 10)
        ball(0.17, (0, 0, 0.3), c, (1, 1, 1.12), 2); ball(0.12, (0.09, 0.05, 0.22), c, sub=2); ball(0.11, (-0.08, -0.05, 0.24), c, sub=2)
        if fruit:
            for a in range(5): t = a * 1.26; ball(0.03, (0.165 * math.cos(t), 0.165 * math.sin(t), 0.26 + 0.09 * (a % 2)), fruit, sub=2)

def pine(loc, s=1.0, c="#4C8A5B"):
    with at(loc, 0, s):
        cyl(0.03, 0.12, (0, 0, 0), "#8A6243", 0.005, 10)
        for i, (r, z) in enumerate(((0.19, 0.1), (0.15, 0.24), (0.1, 0.37))): cone(r, 0.01, 0.2, (0, 0, z), c, 16)

def palm(loc, s=1.0, lean=0.12):
    with at(loc, random.random() * 360, s):
        tube([(0, 0, 0), (lean * .4, 0, 0.3), (lean, 0, 0.62)], 0.028, "#A87F55")
        for i in range(7):
            a = i * 2 * math.pi / 7; dx, dy = math.cos(a), math.sin(a)
            tube([(lean, 0, 0.62), (lean + dx * .17, dy * .17, 0.7), (lean + dx * .33, dy * .33, 0.55)], 0.026, "#5DA45F")

def cloud(loc, s=1.0, c="#FFFFFF"):
    with at(loc, 0, s):
        for x, z, r in ((-.42, .16, .2), (-.18, .28, .28), (.14, .32, .32), (.42, .2, .22), (0, .16, .22)): ball(r, (x, 0, z), mat(c, .8), (1, .85, .92))

def person(loc, c="#E07A5F", s=1.0, skin="#F0C9A4"):
    with at(loc, 0, s):
        lathe([(0.055, 0), (0.075, 0.01), (0.07, 0.09), (0.045, 0.17), (0.02, 0.19)], c, n=20); ball(0.05, (0, 0, 0.235), skin, sub=2)

def rack(loc, rot=0, w=0.34, d=0.42, h=0.95, body="#2B3440", light="#7DE07A", n=9, s=1.0):
    with at(loc, rot, s):
        box(w, d, h, (0, 0, 0), mat(body, .45), .02, .015)
        for i in range(n):
            z = .07 + (h - .14) * i / n
            box(w * .84, .02, (h - .14) / n * .66, (0, -d / 2 - .004, z), mat("#4A5665", .5), .006, .004)
            box(w * .34, .012, .014, (-w * .18, -d / 2 - .017, z + (h - .14) / n * .26), mat(light, .4, 0, 1.6), .004, 0)
            box(.02, .012, .02, (w * .28, -d / 2 - .017, z + (h - .14) / n * .24), mat("#F4F7FA", .4, 0, .6), .004, 0)

def hall(loc, rot=0, w=1.6, d=.7, h=.34, wall="#F4F6F8", roof="#DDE4EA", accent="#3E7BD6", fans=5):
    """資料中心廠房。"""
    with at(loc, rot):
        box(w, d, h, (0, 0, 0), wall, .03, .02); box(w * 1.02, d * 1.03, .035, (0, 0, h), roof, .03, .012)
        for i in range(fans):
            x = -w / 2 + w * (i + .5) / fans
            for y in (-d * .22, d * .22): cyl(.085, .06, (x, y, h + .035), "#B9C4CE", .01, 24); cyl(.06, .012, (x, y, h + .092), "#5B6875", .003, 20)
        k = max(3, int(w / .22))
        for i in range(k): box(w / k * .55, .02, h * .42, (-w / 2 + w * (i + .5) / k, -d / 2 - .002, h * .3), accent, .008, .004)

def phone(w=.62, h=1.28, screen="#1D2A3A", body="#C9CED6", th=.07):
    upright(rrect(w, h, .1, 0, h / 2), th, mat(body, .35, .3), .02)
    with at((0, -th / 2 - .002, 0)): upright(rrect(w * .9, h * .95, .075, 0, h / 2), .012, mat(screen, .25), .003)

def laptop(w=1.0, d=.66, body="#D5DAE0", screen="#223247", open_=108):
    box(w, d, .045, (0, 0, 0), mat(body, .4, .3), .05, .015)
    box(w * .84, d * .42, .008, (0, d * .14, .043), "#3A4452", .02, .002); box(w * .3, d * .26, .006, (0, -d * .28, .043), "#BFC6CE", .015, .002)
    with at((0, d / 2, .045), 0, 1, (90 - open_, 0)):
        upright(rrect(w, d, .05, 0, d / 2), .035, mat(body, .4, .3), .01)
        with at((0, -.02, 0)): upright(rrect(w * .92, d * .88, .025, 0, d / 2), .01, mat(screen, .3), .002)

def screen_rows(rows, w, h, y, z0=0.0, r=.02):
    """在立面上畫彩色橫條；rows: [(x0,x1,z,color)] 比例 0..1"""
    for x0, x1, z, c in rows:
        with at((-w / 2 + w * (x0 + x1) / 2, y, z0 + h * z)): upright(rrect(w * (x1 - x0), h * .055, r), .012, mat(c, .5, 0, .25), .002)

def chip(w=1.0, h=.1, sub="#2F7D5B", die="#2B3440", pins=True, loc=(0, 0, 0), rot=0, hbm=0, lid=None, hc="#5C6B7D"):
    with at(loc, rot):
        box(w, w, h * .5, (0, 0, 0), sub, .04, .012)
        if lid: box(w * .74, w * .74, h * .7, (0, 0, h * .5), mat(lid, .35, .5), .05, .02)
        else:
            box(w * .4, w * .52, h * .55, (0, 0, h * .5), mat(die, .25, .2), .015, .008)
            for i in range(hbm):
                side = -1 if i % 2 else 1; k = i // 2; rows = max(1, hbm // 2)
                box(w * .15, w * .56 / rows * .8, h * .6, (side * w * .32, -w * .28 + w * .56 * (k + .5) / rows, h * .5), hc, .01, .006)
        if pins:
            nc = 7
            for i in range(nc):
                t = -w * .4 + w * .8 * i / (nc - 1)
                for sx in (-1, 1): box(.03, .03, h * .12, (sx * w * .465, t, h * .5), mat("#E8C268", .3, .7), .004, .002); box(.03, .03, h * .12, (t, sx * w * .465, h * .5), mat("#E8C268", .3, .7), .004, .002)

def parcel(loc, w=.26, d=.2, h=.17, rot=0, c="#C99A62"):
    with at(loc, rot): box(w, d, h, (0, 0, 0), c, .008, .008); box(w * .16, d * 1.01, h * 1.012, (0, 0, -.0005), "#E3C79B", .004, .004)

def van(loc, rot=0, c="#F4F6F8", stripe="#3E7BD6", s=1.0):
    with at(loc, rot, s):
        box(.62, .3, .3, (-.08, 0, .07), c, .05, .035); box(.22, .29, .2, (.3, 0, .07), c, .07, .04)
        box(.09, .25, .1, (.335, 0, .16), mat("#2B3A4A", .2), .03, .02); box(.5, .306, .05, (-.1, 0, .16), stripe, .01, .005)
        for x in (-.24, .24):
            for y in (-.14, .14):
                with at((x, y, .075), 0, 1, (90, 0)): cyl(.07, .05, (0, 0, -.025), "#27313C", .01, 24); cyl(.03, .055, (0, 0, -.0275), "#C9D0D8", .005, 16)

def bubble(w=.8, h=.5, c="#FFFFFF", th=.12, tail=-1):
    upright(rrect(w, h, h * .32, 0, h / 2 + .12), th, c, .03)
    upright([(tail * w * .12 - .09, .16), (tail * w * .26, 0), (tail * w * .12 + .09, .16)], th * .9, c, .01)

# ---------- 島 ----------
SHALLOW = ("#DDF0F7", "#C2E5F1", "#9FD4E8")
_wz = [0]
def outline(R, seed, n=200, rough=1.0):
    rnd = random.Random(seed); hs = [(k, rnd.uniform(.35, 1) * .095 * rough / (k ** .75), rnd.uniform(0, 6.28)) for k in range(2, 8)]
    def f(t): return R * (1 + sum(a * math.cos(k * t + p) for k, a, p in hs))
    return f, n

def ship(loc, rot=0, s=1.0, hull="#C24B3A", boxes=True):
    with at(loc, rot, s):
        hp = [(-.5, -.13), (.3, -.13), (.44, -.08), (.54, 0), (.44, .08), (.3, .13), (-.5, .13)]
        prism(hp, 0, .13, hull, .012); prism([(x * .97, y * .92) for x, y in hp], .13, .15, "#F4F1EA", .004)
        box(.12, .2, .2, (-.4, 0, .15), "#FFFFFF", .015, .01); box(.125, .18, .04, (-.4, 0, .28), "#33475C", .01, .004)
        if boxes:
            cs = ["#F2B632", "#3E7BD6", "#3E9B57", "#DB6B4B", "#8F88E8", "#5FC2B4"]
            for i in range(4):
                for j in (-1, 1):
                    for k in range(1 + (i * 3 + j) % 2): box(.13, .085, .075, (-.23 + .145 * i, j * .05, .15 + .077 * k), cs[(i * 2 + j + k * 3) % 6], .004, .004)

TAIWAN = [(121.55, 25.30), (121.98, 25.02), (121.84, 24.75), (121.87, 24.52), (121.65, 24.10), (121.50, 23.60), (121.38, 23.10), (121.20, 22.78), (120.98, 22.40), (120.89, 22.02), (120.80, 21.90), (120.71, 22.00), (120.68, 22.25), (120.52, 22.42), (120.28, 22.60), (120.08, 23.00), (120.10, 23.35), (120.17, 23.72), (120.38, 24.08), (120.60, 24.40), (120.84, 24.72), (121.03, 25.03), (121.32, 25.14)]
def polar(poly, rot=0):
    """把外形多邊形（以原點為中心）轉成 r(角度)。"""
    a = math.radians(rot); P = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in poly]
    def f(t):
        dx, dy = math.cos(t), math.sin(t); best = 0
        for (x1, y1), (x2, y2) in zip(P, P[1:] + P[:1]):
            ex, ey = x2 - x1, y2 - y1; d = dx * ey - dy * ex
            if abs(d) < 1e-9: continue
            r = (x1 * ey - y1 * ex) / d; u = (x1 * dy - y1 * dx) / d
            if r > 0 and -1e-6 <= u <= 1 + 1e-6: best = max(best, r)
        return best
    return f

def polar_union(circles, rot=0):
    """幾個圓的聯集（雲朵外形）；圓 (x, y, r) 都要包住或靠近原點。"""
    a = math.radians(rot); C = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), r) for x, y, r in circles]
    def f(t):
        best = .3
        for x, y, r in C:
            b = x * math.cos(t) + y * math.sin(t); d = r * r - (x * x + y * y - b * b)
            if d > 0: best = max(best, b + math.sqrt(d))
        return best
    return f
def polar_rect(cx, cy, w, d, rot=0):
    """離原點較遠的小矩形，看不到的方向回傳 0。"""
    a = math.radians(rot); P = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in rrect(w, d, .1, cx, cy, 3)]
    def f(t):
        dx, dy = math.cos(t), math.sin(t); best = 0
        for (x1, y1), (x2, y2) in zip(P, P[1:] + P[:1]):
            ex, ey = x2 - x1, y2 - y1; q = dx * ey - dy * ex
            if abs(q) < 1e-9: continue
            r = (x1 * ey - y1 * ex) / q; u = (x1 * dy - y1 * dx) / q
            if r > 0 and 0 <= u <= 1: best = max(best, r)
        return best
    return f

def shaped(R, shape, n=240):
    """島形，面積都等於半徑 R 的圓，所以島仍可互相比較大小。畫面上的左右對應 rot=45。"""
    if shape == "round": g = lambda t: 1 + .012 * math.cos(3 * t)
    elif shape == "chip": g = lambda t: 1 / (abs(math.cos(t)) ** 7 + abs(math.sin(t)) ** 7) ** (1 / 7)
    elif shape == "hex": g = lambda t: 1 / sum(max(0, math.cos(t - math.pi / 6 - k * math.pi / 3)) ** 16 for k in range(6)) ** (1 / 16)
    elif shape == "twin":   # 兩個圓相連（眼鏡）
        g = lambda t: (lambda c, q: max(abs(c) * .62 + math.sqrt(max(0, .78 ** 2 - (.62 * q) ** 2)), .52))(math.cos(t - math.pi / 4), math.sin(t - math.pi / 4))
    elif shape == "bubble": g = polar(rrect(2.5, 1.9, .5) , 45); tail = polar([(-1.0, -.6), (-.72, -1.62), (-.2, -.6), (-.2, .3), (-1.0, .3)], 45); h = g; g = lambda t: max(h(t), tail(t))
    elif shape == "battery": body = polar(rrect(2.9, 1.75, .3), 45); nub = polar([(-.3, -.42), (1.78, -.42), (1.78, .42), (-.3, .42)], 45); g = lambda t: max(body(t), nub(t))   # 電池，右側是正極
    elif shape == "drop":   # 油滴，尖端朝畫面後方
        g = polar([(.98 * math.cos(math.radians(a)), .98 * math.sin(math.radians(a)) - .22) for a in range(-205, 26, 5)] + [(.62, .55), (.3, 1.05), (0, 1.62), (-.3, 1.05), (-.62, .55)], 45)
    elif shape == "coin": g = lambda t: 1 + .013 * math.cos(48 * t)
    elif shape == "pill": g = polar(rrect(3.0, 1.62, .8), 45)
    elif shape == "store": g = polar(rrect(2.5, 1.95, .22), 0)
    elif shape == "fold": g = polar([(-1.42, -1.0), (-.1, -1.0), (0, -.84), (.1, -1.0), (1.42, -1.0), (1.5, -.9), (1.5, .9), (1.42, 1.0), (.1, 1.0), (0, .84), (-.1, 1.0), (-1.42, 1.0), (-1.5, .9), (-1.5, -.9)], 45)   # 攤開的摺疊手機
    elif shape == "gear": g = lambda t: 1 + .062 * max(-1, min(1, 3 * math.sin(12 * t)))
    elif shape == "cloud": cs = [(-.95, -.1, .62), (-.35, .45, .72), (.45, .42, .7), (1.0, -.08, .6), (.4, -.42, .62), (-.35, -.45, .62)]; g = polar_union(cs, 45)
    elif shape == "dimm": g = polar([(-1.62, -.78), (.12, -.78), (.12, -.56), (.34, -.56), (.34, -.78), (1.62, -.78), (1.62, .78), (-1.62, .78)], 45)   # 記憶體條，前緣有防呆缺口
    elif shape == "chiplet": q = [(-1.3, -1), (-.5, -1), (-.5, -.84), (-.38, -.84), (-.38, -1), (.38, -1), (.38, -.84), (.5, -.84), (.5, -1), (1.3, -1), (1.3, 1), (.5, 1), (.5, .84), (.38, .84), (.38, 1), (-.38, 1), (-.38, .84), (-.5, .84), (-.5, 1), (-1.3, 1)]; g = polar(q, 45)
    elif shape == "drum": g = lambda t: 1
    elif shape == "cap": g = lambda t: 1 + .034 * math.cos(21 * t)
    elif shape == "gem": g = polar([(-1.35, -.55), (-.85, -1.0), (.85, -1.0), (1.35, -.55), (1.35, .55), (.85, 1.0), (-.85, 1.0), (-1.35, .55)], 45)
    elif shape == "card": g = polar(rrect(2.95, 1.86, .2), 45)
    elif shape == "dpad": g = polar([(-.5, -1.35), (.5, -1.35), (.5, -.5), (1.35, -.5), (1.35, .5), (.5, .5), (.5, 1.35), (-.5, 1.35), (-.5, .5), (-1.35, .5), (-1.35, -.5), (-.5, -.5)], 45)
    elif shape == "star": g = polar([((1.55 if k % 2 == 0 else .92) * math.cos(math.pi / 2 + k * math.pi / 5), (1.55 if k % 2 == 0 else .92) * math.sin(math.pi / 2 + k * math.pi / 5)) for k in range(10)], 45)
    elif shape == "carbody": b_ = polar(rrect(3.1, 1.5, .55), 45); w_ = [polar_rect(x, y, .62, .34, 45) for x in (-.88, .88) for y in (-.78, .78)]; g = lambda t: max(b_(t), *(f(t) for f in w_))
    elif shape == "track": g = polar(rrect(3.35, 1.95, .97), 45)   # 田徑場跑道
    elif shape == "soapbar": g = polar([(-1.45, -.75), (-1.2, -.95), (-.6, -.88), (0, -.8), (.6, -.88), (1.2, -.95), (1.45, -.75), (1.58, 0), (1.45, .75), (1.2, .95), (.6, .88), (0, .8), (-.6, .88), (-1.2, .95), (-1.45, .75), (-1.58, 0)], 45)
    elif shape == "sunray": g = lambda t: 1.06 - .17 * (abs(((t * 14 / (2 * math.pi)) % 1) - .5) * 2)   # 太陽光芒
    elif shape == "puzzle": g = polar([(-1.3, -1.0), (-.38, -1.0), (-.36, -.68), (-.2, -.52), (.2, -.52), (.36, -.68), (.38, -1.0), (1.3, -1.0), (1.3, -.36), (1.58, -.4), (1.8, -.18), (1.8, .18), (1.58, .4), (1.3, .36), (1.3, 1.0), (.36, 1.0), (.4, 1.3), (.18, 1.5), (-.18, 1.5), (-.4, 1.3), (-.36, 1.0), (-1.3, 1.0), (-1.3, .36), (-.96, .34), (-.82, .18), (-.82, -.18), (-.96, -.34), (-1.3, -.36)], 45)
    elif shape == "shirt": g = polar([(-.95, -1.15), (.95, -1.15), (.98, -.3), (1.4, -.42), (1.85, .32), (1.1, 1.0), (.42, 1.12), (.24, .9), (-.24, .9), (-.42, 1.12), (-1.1, 1.0), (-1.85, .32), (-1.4, -.42), (-.98, -.3)], 45)
    elif shape == "australia": g = polar([(-1.75, -.4), (-1.7, .25), (-.95, .85), (-.35, 1.15), (.2, 1.12), (.38, .62), (.66, .62), (.9, 1.42), (1.25, .7), (1.75, 0), (1.62, -.62), (1.12, -1.05), (.66, -.78), (.4, -.56), (-.3, -.42), (-1.3, -.92)], 45)
    elif shape == "lotus": g = lambda t: .84 + .24 * abs(math.sin(4 * t)) ** .62   # 八瓣蓮花
    elif shape == "southam": g = polar([(-.75, 1.15), (-.35, 1.42), (.15, 1.45), (.7, 1.08), (1.42, .5), (1.28, -.05), (.95, -.48), (.5, -.88), (.18, -1.45), (.0, -1.75), (-.3, -1.68), (-.5, -.8), (-.66, -.05), (-1.15, .5), (-1.2, .85)], 45)
    elif shape == "onigiri": g = lambda t: 1.0 + .13 * math.cos(3 * (t - .75 * math.pi))
    elif shape == "shield": g = polar([(-1.35, .98), (-.6, 1.02), (0, 1.22), (.6, 1.02), (1.35, .98), (1.4, .1), (.95, -.75), (0, -1.45), (-.95, -.75), (-1.4, .1)], 45)
    elif shape == "lens": g = polar([(1.72 * math.cos(q), (.98 if math.sin(q) > 0 else .98) * (abs(math.sin(q)) ** 1.35) * (1 if math.sin(q) > 0 else -1)) for q in [k * math.pi / 24 for k in range(48)]], 45)   # 鏡片側面
    elif shape == "nest": g = lambda t: 1 + .035 * math.sin(9 * t + 1) + .022 * math.sin(17 * t) + .018 * math.sin(29 * t + 2)
    elif shape == "plane": g = polar([(1.95, 0), (1.7, -.2), (.75, -.3), (.1, -1.42), (-.3, -1.42), (-.1, -.34), (-1.1, -.28), (-1.42, -.72), (-1.66, -.72), (-1.56, 0), (-1.66, .72), (-1.42, .72), (-1.1, .28), (-.1, .34), (-.3, 1.42), (.1, 1.42), (.75, .3), (1.7, .2)], 45)   # 飛機俯視，機頭朝右
    elif shape == "qr": g = polar([(-1.2, -1.0), (-.5, -1.0), (-.5, -.86), (-.1, -.86), (-.1, -1.0), (.4, -1.0), (.4, -.84), (.7, -.84), (.7, -1.0), (1.2, -1.0), (1.2, -.3), (1.06, -.3), (1.06, .15), (1.2, .15), (1.2, 1.0), (.5, 1.0), (.5, .86), (-.2, .86), (-.2, 1.0), (-1.2, 1.0), (-1.2, .3), (-1.05, .3), (-1.05, -.2), (-1.2, -.2)], 45)
    elif shape == "blade": xs_ = [-1.72 + .215 * k for k in range(17)]; lo_ = [(x, -.74 if k % 2 else -.86) for k, x in enumerate(xs_)]; g = polar(lo_ + [(-x, -y) for x, y in lo_], 45)   # 刀片電池，長邊有散熱肋
    elif shape == "note": g = polar([(-1.5, -.62), (-1.28, -.84), (1.28, -.84), (1.5, -.62), (1.5, .62), (1.28, .84), (-1.28, .84), (-1.5, .62)], 45)
    elif shape == "bite": g = lambda t: 1 - .0 if False else min(1.0, *[max(0.0, 1.0 if abs((t - b + math.pi) % (2 * math.pi) - math.pi) > .24 else .72 + .28 * (abs((t - b + math.pi) % (2 * math.pi) - math.pi) / .24) ** 2) for b in (.12, .55, .98)])   # 右後方被咬一口
    elif shape == "wave": g = lambda t: (1 + .05 * math.sin(6 * t)) * polar(rrect(2.7, 1.9, .9), 45)(t)
    elif shape == "keycap": g = polar(rrect(2.3, 1.95, .42), 45)
    elif shape == "tri": g = polar([(0, 1.5), (-1.72, -.98), (1.72, -.98)], 45)
    elif shape == "potato": g = lambda t: (1 + .09 * math.sin(2 * t + .4) + .06 * math.sin(3 * t + 2) + .03 * math.sin(5 * t)) * polar(rrect(2.7, 1.8, .88), 45)(t)
    elif shape == "hull": g = polar([(-1.6, -.72), (.7, -.72), (1.25, -.45), (1.75, 0), (1.25, .45), (.7, .72), (-1.6, .72)], 45)   # 船身俯視，船頭朝右
    elif shape == "taiwan": g = polar([((x - 121.02) * .915, y - 23.72) for x, y in TAIWAN][::-1], 45)
    v = [g(2 * math.pi * i / n) for i in range(n)]
    if shape in ("twin", "bubble", "taiwan", "battery", "drop", "fold", "cloud", "star", "carbody", "hull", "dpad", "gem", "gear", "lens", "plane", "bite", "tri", "qr", "note", "sunray", "puzzle", "shirt", "australia", "southam", "lotus", "shield"):   # 稍微磨圓
        for _ in range({"bubble": 2, "battery": 2, "fold": 1, "gem": 1, "dpad": 2, "gear": 1, "star": 4, "qr": 1, "note": 2, "tri": 9, "plane": 2, "lens": 2, "sunray": 1, "puzzle": 2, "shirt": 2, "australia": 3, "southam": 3, "lotus": 2, "shield": 3}.get(shape, 3)): v = [(v[i - 1] + 2 * v[i] + v[(i + 1) % n]) / 4 for i in range(n)]
    ar = sum(x * x for x in v) / n; k = R / math.sqrt(ar) * (.88 if shape == "taiwan" else 1); v = [x * k for x in v]
    return (lambda t: v[round(t / (2 * math.pi) * n) % n]), n

TOP, STEP, INSET = 1.98, .145, .105      # 島頂平台半徑、每階高度、每階內縮
def levels(cap):
    """指數階梯：第一階 100 億美元，之後每高一階市值大一倍。cap 單位兆美元。"""
    return max(1.0, 1 + math.log2(cap / .01))
def base_r(cap): return TOP + INSET * levels(cap)
def height(cap): return .02 + STEP * levels(cap)

def island(cap, seed, lo, hi, shape=None, bands=None, sea=True):
    """島頂大小固定，市值越大階數越多、島越高、底部越寬。"""
    R = base_r(cap); step, inset = STEP, INSET; f, n = shaped(R, "chip" if shape == "window" else shape) if shape else outline(R, seed); rnd = random.Random(seed + 7)
    ang = [2 * math.pi * i / n for i in range(n)]
    pt = lambda d: [((f(t) - d(t)) * math.cos(t), (f(t) - d(t)) * math.sin(t)) for t in ang]
    if sea:
        _wz[0] += 1; e = .0011 * (_wz[0] % 10)
        for (d, a, k), c, q in zip(((.95, .10, 3), (.55, .07, 4), (.22, .04, 5)), SHALLOW, range(3)):
            prism(pt(lambda t: -d - a * math.sin(k * t + seed)), .013 * q - .02 + e, .013 * (q + 1) - .02 + e, mat(c, .5), 0)
    lv = levels(cap); full = int(lv); rem = lv - full; z = .02; tot = full + (1 if rem > .02 else 0)
    phs = [(rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)) for _ in range(tot)]; acc = [0.0] * n; a0, b0 = lin(lo), lin(hi)
    for i in range(tot):
        hh = step * (rem if i == full else 1)
        cc = [a0[j] + (b0[j] - a0[j]) * (i / max(1, tot - 1)) for j in range(3)]
        srgb = "#" + "".join("%02x" % round(255 * (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)) for x in cc)
        if bands: srgb = bands[i % len(bands)]
        if shape == "window" and i >= tot - 4:   # 田字形：上層分成四塊窗格
            w = TOP * .93 + .05 * (tot - 1 - i)
            for sx in (-1, 1):
                for sy in (-1, 1): prism(rrect(w, w, .12, sx * TOP * .53, sy * TOP * .53), z - .01, z + hh, mat(srgb, .7), min(.035, hh * .45))
        else:
            pts = [((f(t) - acc[k]) * math.cos(t), (f(t) - acc[k]) * math.sin(t)) for k, t in enumerate(ang)]
            prism(pts, z - .01, z + hh, mat(srgb, .7), min(.035, hh * .45))
        z += hh
        p, q = phs[i]
        for k, t in enumerate(ang): acc[k] += inset * f(t) / R * (.72 if shape == "taiwan" else 1) if shape else inset * (1 + .55 * math.sin(t + p) + .35 * math.sin(2 * t + q))
    return z, R - max(acc)
