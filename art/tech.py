"""每家公司第一項關鍵技術的 3D 剖析圖。用法：python tech.py apple nvidia …　輸出 assets/img/tech-{slug}.webp"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import _parent
import kit
from islands import CFG, TINT, WAFER, car, lattice, sc, tiny_car, wafer, pumpjack
from scenes import book, keyboard, plate, table
CJK = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

def pad(slug, w, d):
    lo, hi = TINT[slug]; box(w, d, .1, (0, 0, -.1), lo if slug != "berkshire" else "#CDB49C", .28, .03); box(w - .4, d - .4, .025, (0, 0, 0), "#FFFFFF", .2, .01)
def arrow(pts, r=.035, c="#39434E", head=.1):
    """帶箭頭的管線；最後一段決定方向。"""
    tube(pts, r, c, len(pts) > 2); a, b = Vector(pts[-2]), Vector(pts[-1]); d = (b - a).normalized(); q = d.to_track_quat("Z", "Y")
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=head, radius2=.002, depth=head * 1.7); me = bpy.data.meshes.new("h"); bm.to_mesh(me); bm.free()
    me.materials.append(kit._m(c)); o = bpy.data.objects.new("h", me); bpy.context.scene.collection.objects.link(o); o.matrix_world = _parent[-1] @ Matrix.Translation(b + d * head * .6) @ q.to_matrix().to_4x4()
def slab(w, d, h, loc, c, a=1.0, r=.06): box(w, d, h, loc, mat(c, .2, 0, 0, a) if a < 1 else c, r, .012)
def cjk(s, size, loc, c, w=None):
    o = text(s, size, loc, mat(c, .6), 0, (90, 0), .006, CJK if os.path.exists(CJK) else None); return o
SIZE = (1400, 860)

def apple():
    pad("apple", 6.4, 3.2); cs = ("#5B8DE0", "#E9806E", "#8F6BD6")
    with at((-1.75, .1, .03)):   # 以前：各有各的記憶體
        box(2.5, 2.2, .06, (0, 0, 0), "#2F7D5B", .06, .012)
        for i, c in enumerate(cs):
            y = .68 - .68 * i; box(.56, .5, .12, (-.62, y, .06), mat(c, .3), .04, .015); [box(.3, .46, .05, (.55, y, .06 + .06 * k), "#4F6478" if k % 2 else "#39495A", .015, .005) for k in range(3)]; [tube([(-.3, y + dy, .1), (.38, y + dy, .1)], .012, "#E8C268", False) for dy in (-.12, 0, .12)]
        arrow([(.75, .68, .26), (1.02, .5, .36), (.98, .2, .32), (.76, .06, .27)], .025, "#C24B3A", .075); arrow([(.75, 0, .26), (1.02, -.18, .36), (.98, -.48, .32), (.76, -.62, .27)], .025, "#C24B3A", .075)
        anchor("old_core", (-.62, .68, .22)); anchor("old_mem", (.55, 0, .28)); anchor("copy", (1.05, .36, .36))
    with at((1.6, .1, .03)):   # 現在：共用一塊
        box(2.6, 2.2, .06, (0, 0, 0), "#27302F", .06, .012); [slab(2.3, .62, .055, (0, .68, .06 + .065 * k), "#8FC7E9" if k % 2 else "#6FB0DA") for k in range(3)]
        box(2.3, 1.12, .1, (0, -.38, .06), "#39434E", .05, .015)
        for i, (c, w, x) in enumerate(zip(cs, (.6, .84, .56), (-.76, .04, .8))): box(w, .92, .09, (x, -.38, .16), mat(c, .28), .04, .012); [box(.11, .14, .02, (x - w / 2 + .12 + .15 * a, -.38 - .32 + .2 * b, .25), mat("#FFFFFF", .4, 0, 0, .55), .01, .002) for a in range(int((w - .1) / .15)) for b in range(4)]; [tube([(x + dx, .06, .22), (x + dx, .4, .24)], .02, mat("#FFE08A", .4, 0, 1.4), False) for dx in (-.16, 0, .16)]
        anchor("cpu", (-.76, -.38, .28)); anchor("gpu", (.04, -.38, .28)); anchor("npu", (.8, -.38, .28)); anchor("pool", (0, .72, .28))
    fit(SIZE, .015)

def alphabet():
    pad("alphabet", 7.0, 3.3); G = ["#4C86E0", "#E05A4C", "#F6C23E", "#4FAE68"]
    pts = [(-2.95, 1.05), (-2.3, 1.2), (-2.75, .35), (-2.05, .5), (-2.95, -.5), (-2.2, -.35)]
    [tube([(*pts[a], .1), (*pts[b], .1)], .012, "#9AA9B8", False) for a, b in ((0, 1), (0, 2), (1, 3), (2, 3), (2, 4), (3, 5), (4, 5), (2, 5))]
    for i, (x, y) in enumerate(pts):   # 網頁
        with at((x, y, .03), 0): upright(rrect(.44, .54, .04, 0, .29), .04, "#FFFFFF", .01); [((lambda q: None)(0)) for _ in ()]
        with at((x, y - .026, .03)): upright(rrect(.38, .08, .015, 0, .5), .012, G[i % 4], .002); [upright(rrect(.3 - .05 * k, .03, .01, -.02, .38 - .08 * k), .012, "#C3CDD6", .002) for k in range(3)]
    anchor("web", (-2.3, 1.2, .62))
    with at((-1.35, -.55, .03), -20):   # 爬蟲機器人
        box(.4, .34, .26, (0, 0, .16), "#4C86E0", .1, .06); [ball(.05, (sx * .09, -.16, .32), "#FFFFFF", sub=2) for sx in (-1, 1)]; [ball(.025, (sx * .09, -.2, .32), "#22303F", sub=2) for sx in (-1, 1)]
        [tube([(sx * .16, y, .24), (sx * .34, y * 1.3, .3), (sx * .4, y * 1.5, .02)], .022, "#33475C") for sx in (-1, 1) for y in (-.12, 0, .12)]; anchor("crawler", (0, 0, .5))
    arrow([(-1.95, .1, .2), (-1.5, .25, .45), (-1.0, .2, .3)], .03, "#4C86E0", .09)
    with at((.15, .35, .03)):   # 索引書櫃
        box(1.7, .5, .06, (0, 0, 0), "#B98B5E", .01, .006); box(1.7, .04, 1.7, (0, .24, 0), "#A87A4C", .01, .005); [box(.06, .5, 1.7, (sx * .85, 0, 0), "#B98B5E", .01, .006) for sx in (-1, 1)]; random.seed(8)
        for r in range(4):
            box(1.7, .5, .045, (0, 0, .42 * r + .02), "#B98B5E", .005, .003); x = -.78
            while x < .74: w = random.uniform(.06, .12); h = random.uniform(.26, .34); box(w * .92, .34, h, (x + w / 2, -.03, .42 * r + .065), random.choice(G + ["#8FB4E8", "#F2A79E", "#A5D6B0"]), .006, .004); x += w
        anchor("index", (0, 0, 1.8))
    with at((.2, -1.0, .03)): upright(rrect(1.7, .38, .19, 0, .24), .14, "#FFFFFF", .04); torus(.001, .001) if 0 else None; upright(rrect(.9, .05, .02, -.2, .24), .16, "#C3CDD6", .002); [None for _ in ()]; anchor("query", (-.6, 0, .42))
    with at((.85, -1.09, .27), 0, 1, (90, 0)): torus(.065, .02, (0, 0, 0), "#4C86E0", 32, 10)
    arrow([(1.15, .35, .7), (1.5, .3, .85), (1.85, .15, .7)], .03, "#4FAE68", .09)
    for i, h in enumerate((1.25, .95, .7, .48)):   # 排序結果
        with at((1.95 + .36 * i, -.1, .03)): box(.32, .5, h, (0, 0, 0), G[i], .03, .02); box(.26, .02, .16, (0, -.255, h - .24), "#FFFFFF", .02, .004); text(str(i + 1), .17, (0, -.27, h - .16), "#22303F", 0, (90, 0), .004, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "Nunito-Black.ttf"))
    anchor("rank", (1.95, -.1, 1.4)); person((2.5, -1.0, .03), "#F6C23E", 2.0); anchor("user", (2.5, -1.0, .65)); fit(SIZE, .015)

def microsoft():
    pad("microsoft", 5.6, 3.6)
    with at((-.4, .1, .03)):
        box(2.9, 1.9, .3, (0, 0, 0), "#2B3B50", .06, .03); [box(.3, .02, .16, (-1.2 + .4 * i, -.955, .07), "#4A5C73", .015, .004) for i in range(7)]; [box(.05, .025, .03, (-1.2 + .4 * i, -.96, .13), mat("#7DE07A", .3, 0, 1.6), .004, 0) for i in range(7)]
        [chip(.42, .06, "#2F7D5B", lid="#C9CED6", loc=(-.9 + .6 * i, .35, .3)) for i in range(4)]; [box(.07, .7, .14, (-1.15 + .17 * i, -.42, .3), "#4F9A78", .005, .003) for i in range(14)]; anchor("hw", (1.2, -.85, .2))
        slab(2.9, 1.9, .09, (0, 0, 1.0), "#6EA5E8", .62); anchor("hyper", (1.35, -.7, 1.08)); [tube([(x, y, .3), (x, y, 1.0)], .01, "#8FB4E8", False) for x in (-1.35, 1.35) for y in (-.85, .85)]
        cs = ["#F2B98A", "#A9D6A0", "#F6D77E", "#C6B8F2", "#F5A9A0", "#9FD8D0"]
        for i in range(4):
            for j in range(3):
                with at((-1.05 + .7 * i, .58 - .58 * j, 1.62)): c = cs[(i + 2 * j) % 6]; box(.54, .44, .4, (0, 0, 0), c, .05, .03); box(.4, .014, .24, (0, -.222, .08), "#FFFFFF", .02, .004); box(.4, .016, .05, (0, -.223, .27), "#3F7FD0", .01, .003)
        anchor("vm", (.35, -.58, 2.1))
    for i, (x, y) in enumerate(((1.75, .95), (1.95, 0), (1.75, -1.0))):
        with at((x, y, .03), 30): laptop(.56, .38, screen=["#2C4A78", "#1E5C4A", "#6A3A5C"][i])
        tube([(x - .1, y, .35), (x - .3, y * .9, 1.5), (1.0 - .4, .58 - .58 * i, 1.85)], .014, "#6EA5E8")
    anchor("user", (1.95, 0, .5)); fit((1400, 1000), .015)

def nvidia():
    pad("nvidia", 6.6, 3.3); lime = mat("#8DC63F", .35)
    with at((-1.7, .45, .03)):   # CPU：少數大核心
        box(1.9, 1.7, .08, (0, 0, 0), "#2F6B3C", .05, .012); box(1.6, 1.4, .06, (0, 0, .08), "#C9D0D8", .04, .01); [box(.34, .6, .5, (-.57 + .38 * i, .32 - .66 * j, .14), mat("#4F8FD0", .3), .05, .03) for i in range(4) for j in range(2)]; anchor("cpu", (-.57, .32, .75))
    with at((1.55, .45, .03)):   # GPU：上千小核心
        box(2.7, 1.7, .08, (0, 0, 0), "#26302B", .05, .012); box(2.44, 1.44, .05, (0, 0, .08), "#39434E", .04, .01); random.seed(2)
        [box(.082, .082, .16 + .09 * random.random(), (-1.13 + .1 * i, -.62 + .1 * j, .13), mat(["#8DC63F", "#A6E34B", "#6FA832"][(i * 7 + j * 3) % 3], .35, 0, .25), .008, .006) for i in range(23) for j in range(13)]; anchor("gpu", (.6, .3, .45))
    for i in range(6): box(.2, .2, .2, (-1.7 + (0 if i < 1 else 0), -.72 - .0 * i, .03) if 0 else (-2.75 + .32 * i, -1.1, .03), "#F2B632", .03, .02)
    arrow([(-1.0, -1.0, .13), (-.98, -.8, .16), (-1.1, -.52, .2)], .028, "#C98A1B", .085); anchor("queue", (-2.1, -1.1, .3))
    for i in range(9):
        for j in range(2): box(.17, .17, .17, (.45 + .28 * i, -1.22 + .26 * j, .03), "#F2B632", .03, .018)
    [arrow([(.45 + .56 * i, -.82, .12), (.45 + .56 * i, -.55, .14)], .022, "#C98A1B", .07) for i in range(5)]; anchor("batch", (1.55, -1.0, .3)); fit(SIZE, .015)

def amazon():
    pad("amazon", 6.0, 3.9); random.seed(11); [box(.56, .56, .006, (-2.3 + .6 * i, -1.2 + .6 * j, .025), "#EEF1F3" if (i + j) % 2 else "#E1E7EB", .01, 0) for i in range(8) for j in range(5)]
    cc = ["#C99A62", "#5F9FC4", "#E2604A", "#F2C14E", "#5FA04A", "#8F6BD6", "#D9AE76"]
    def pod(x, y, lift=0):
        with at((x, y, .03 + lift)):
            [box(.03, .03, .98, (sx * .22, sy * .22, .12), "#5C6B7D", 0, 0) for sx in (-1, 1) for sy in (-1, 1)]
            for k in range(4): box(.5, .5, .022, (0, 0, .14 + .22 * k), "#A9B8C7", .006, 0); [box(.12, .14, random.uniform(.08, .16), (-.16 + .16 * q, sy * .13, .162 + .22 * k), random.choice(cc), .01, .006) for q in range(3) for sy in (-1, 1) if random.random() > .12]
    def bot(x, y, r=0):
        with at((x, y, .03), r): box(.4, .36, .1, (0, 0, .015), "#F0983F", .09, .035); cyl(.1, .03, (0, 0, .115), "#39434E", .01, 28); box(.02, .16, .03, (-.2, 0, .05), mat("#7DE0F5", .3, 0, 2), .005, 0)
    for i in range(5):
        for j in range(2):
            if (i, j) != (3, 0): pod(-2.0 + .6 * i, 1.2 - .6 * j)
    anchor("pod", (-1.4, 1.2, 1.25)); bot(.1, -.02, 180); pod(.1, -.02, .06); anchor("carry", (.1, -.02, 1.3)); bot(-1.7, -.62, 90); anchor("robot", (-1.7, -.62, .3)); bot(-.8, -1.2, 0)
    arrow([(-.2, 1.2, .05), (-.2, -.02, .05)] if 0 else [(.38, -.02, .06), (.95, -.02, .06), (1.28, -.2, .06)], .025, mat("#2F9BD0", .4, 0, .4), .08); tube([(-.2, 1.2, .045), (-.2, .3, .045), (-.05, -.02, .045)], .018, mat("#2F9BD0", .4, 0, .4))
    with at((1.85, -.15, .03), 0):   # 揀貨站
        box(.9, 1.5, .02, (0, 0, 0), "#F3D9B4", .04, .004); table(.42, 1.1, .46, "#F4F6F8", "#8894A1", (.2, 0, .02)); [parcel((.2, -.36 + .36 * i, .48), .24, .22, .16, 90) for i in range(3)]; person((-.18, 0, .02), "#3D7CA8", 2.3)
        with at((.38, .5, .48), 90): upright(rrect(.3, .22, .02, 0, .22), .03, "#22303F", .005)
        anchor("station", (.2, 0, .85))
    box(.36, 1.2, .1, (2.55, -.9, .03), "#39434E", .1, .02); [parcel((2.55, -1.2 + .4 * i, .13), .2, .2, .15, 5 * i) for i in range(3)]; anchor("ship", (2.55, -.9, .4)); fit(SIZE, .015)

def spacex():
    pad("spacex", 7.4, 2.5); blue = "#9FD4E8"; box(3.2, 1.9, .03, (1.75, 0, .02), blue, .2, .008); box(3.4, 1.9, .05, (-1.7, 0, .02), "#E3D2AE", .2, .015)
    st = mat("#F8F9FA", .3)
    def booster(p, tilt, s=.62, fire=0, legs=False, top=False):
        with at(p, 0, s, (0, tilt)):
            lathe([(.12, -.8), (.12, .72)], st, n=36); lathe([(.123, .5), (.123, .76)], "#39434E", n=36); [box(.02, .13, .1, (.15 * math.cos(a), .15 * math.sin(a), .62), "#5B6875", .004, 0, rot=math.degrees(a)) for a in (.4, 1.97, 3.54, 5.11)]; [cone(.035, .025, .08, (.065 * math.cos(q * .785), .065 * math.sin(q * .785), -.87), "#5B6875", 12) for q in range(8)]
            if fire: lathe([(.02, -.85 - .75 * fire), (.09, -.85 - .4 * fire), (.1, -.88)], mat("#FFA23C", .5, 0, 3.4), n=24); lathe([(.01, -.85 - .5 * fire), (.05, -.85 - .25 * fire), (.06, -.88)], mat("#FFF3C4", .5, 0, 5), n=20)
            if legs: [tube([(.11 * math.cos(a), .11 * math.sin(a), -.5), (.42 * math.cos(a), .42 * math.sin(a), -1.0)], .025, "#39434E", False) for a in (.8, 2.37, 3.94, 5.51)]
            if top: lathe([(.12, .76), (.12, 1.15), (.15, 1.22), (.15, 1.5), (.1, 1.72), (.0, 1.86)], st, n=36)
    P = [(-2.75, 0, .7), (-2.55, 0, 1.6), (-1.7, 0, 2.7), (-.5, 0, 3.35), (.75, 0, 3.2), (1.75, 0, 2.35), (2.3, 0, 1.3), (2.45, 0, .75)]
    dots = 46
    def bez(t): 
        n = len(P) - 1; x = t * n; i = min(int(x), n - 1); f = x - i; p0, p1, p2, p3 = (P[max(0, i - 1)], P[i], P[i + 1], P[min(n, i + 2)]); return tuple(.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * f + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * f * f + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * f ** 3) for k in range(3))
    for q in range(dots): ball(.026, bez(q / (dots - 1)), mat("#C24B3A", .5, 0, .3), sub=2)
    cyl(.42, .06, (-2.75, 0, .05), "#8894A1", .02, 40); booster((-2.75, 0, .72), 0, fire=.55, top=True); anchor("launch", (-2.75, 0, 1.95))
    booster((-1.62, 0, 2.76), 52, fire=0); anchor("sep", (-1.62, 0, 3.15))
    with at((-1.0, 0, 3.45), 0, .62, (0, 60)): lathe([(.12, -.35), (.12, .1), (.15, .18), (.15, .5), (.1, .72), (0, .86)], st, n=36); lathe([(.02, -.95), (.07, -.7), (.09, -.4)], mat("#8FC7F5", .5, 0, 3), n=24)
    arrow([(-.62, 0, 3.72), (.2, 0, 4.1), (1.2, 0, 4.3)], .02, "#3F7FD0", .075); anchor("orbit", (.5, 0, 4.3))
    booster((.75, 0, 3.2), -28); anchor("flip", (.75, 0, 3.65)); booster((1.8, 0, 2.28), -14, fire=.4); anchor("entry", (2.05, 0, 2.6))
    box(1.35, .95, .09, (2.45, 0, .05), "#39434E", .05, .02); torus(.3, .022, (2.45, 0, .15), "#F2C14E", 56, 8, 360, .5); booster((2.45, 0, .78), 0, legs=True); anchor("land", (2.45, 0, 1.45))
    for x, y in ((-3.2, .65), (-1.2, -.6), (-.6, .55)): palm((x, y, .06), .8)
    with at((-3.15, .1, .06)): lattice(.12, .1, 1.35, 6, .012)
    fit((1400, 1000), .015, az=-78, el=20)

def anthropic():
    pad("anthropic", 7.0, 2.9); clay = "#C9623F"
    for i, w in enumerate(("今天", "天氣", "真", "是")):   # 詞元，排在前緣方便閱讀
        with at((-3.0 + .68 * i, -1.0, .03)): box(.6, .4, .38, (0, 0, 0), "#F7E3D5", .05, .03); cjk(w, .23, (0, -.208, .18), "#22303F")
    anchor("token", (-3.0, -1.0, .55)); arrow([(-3.1, -.72, .3), (-3.15, -.1, .5), (-2.75, .3, .75)], .026, "#B9A998", .08)
    random.seed(5); L = []
    for k in range(6):   # 多層網路
        x = -2.3 + .62 * k
        with at((x, .3, .03), 90): upright(rrect(2.0, 1.5, .1, 0, .8), .05, mat(["#F3D3BE", "#EDBE9F"][k % 2], .15, 0, 0, .55), .01)
        nodes = [(x, -.45 + .3 * a, .32 + .32 * b) for a in range(6) for b in range(4)]; [ball(.045, p, mat(clay if random.random() > .55 else "#F2C9A8", .4, 0, .3), sub=2) for p in nodes]; L.append(nodes)
    for a, b in zip(L, L[1:]): [tube([random.choice(a), random.choice(b)], .007, "#B9694A", False) for _ in range(16)]
    anchor("layers", (-.45, .3, 1.7)); anchor("attention", (.8, -.45, .6)); arrow([(1.05, .3, .8), (1.42, .3, .8)], .03, clay, .09)
    for i, (w, h, c) in enumerate((("好", 1.35, clay), ("冷", .8, "#E3B598"), ("熱", .52, "#E3B598"), ("差", .28, "#E3B598"))):   # 下一個字的機率
        with at((1.85 + .42 * i, .25, .03)): box(.34, .34, h, (0, 0, 0), c, .04, .02); cjk(w, .22, (0, -.42, .13), "#22303F"); box(.34, .1, .28, (0, -.36, 0), "#FFFFFF", .03, .015)
    anchor("prob", (1.85, .25, 1.55)); arrow([(1.85, -.4, .1), (1.6, -.95, .1), (.6, -1.05, .1), (-.35, -1.0, .2)], .024, "#5F7FA8", .085); anchor("loop", (.7, -1.03, .2)); fit(SIZE, .015)

def broadcom():
    pad("broadcom", 6.8, 3.2)
    with at((-1.7, 0, .03)):   # 傳統：晶片到前面板走長長的銅線
        box(2.8, 2.5, .06, (0, 0, 0), "#2F6B4C", .05, .012); chip(.95, .12, "#7B2B33", lid="#D5DAE0", pins=False, loc=(0, .55, .06))
        for i in range(8): x = -1.12 + .32 * i; tube([(x * .32, .08, .075), (x * .32, -.1, .075), (x, -.45, .075), (x, -.72, .075)], .02, mat("#D98A4B", .3, .6), False); box(.24, .5, .13, (x, -.95, .06), mat("#C4CBD2", .3, .6), .02, .012); tube([(x, -1.2, .12), (x, -1.42, .1)], .022, "#F2C14E", False)
        anchor("old_chip", (0, .55, .3)); anchor("copper", (.75, -.45, .15)); anchor("module", (-1.12, -.95, .25))
    with at((1.7, 0, .03)):   # CPO：光引擎貼著晶片
        box(2.8, 2.5, .06, (0, 0, 0), "#2F6B4C", .05, .012); box(1.75, 1.75, .06, (0, .1, .06), "#7B2B33", .05, .012); box(.86, .86, .12, (0, .1, .12), mat("#D5DAE0", .25, .6), .04, .02)
        fc = ["#F2C14E", "#6FB7E0", "#8CC56A", "#E9806E"]
        for q in range(4):
            with at((0, .1, 0), 90 * q):
                for k in range(3): x = -.42 + .42 * k; box(.34, .24, .1, (x, -.66, .12), mat("#8F6BE0", .25, 0, .35), .02, .012); tube([(x, -.78, .17), (x, -1.0, .2), (x * 1.25, -1.2, .12)] if q != 2 else [(x, -.78, .17), (x, -.95, .19), (x * 1.2, -1.02, .13)], .024, fc[(k + q) % 4])
        anchor("chip", (0, .1, .28)); anchor("engine", (-.42, -.56, .25)); anchor("fiber", (.52, -1.1, .2))
    fit(SIZE, .015)

def meta():
    pad("meta", 4.6, 4.0); cs = ["#E9508A", "#F29E6D", "#F2C14E", "#5FC2B4", "#6FB7E0", "#8F88E8", "#8CC56A", "#C9CED6"]; random.seed(9)
    def tier(z, r, n, sz, key, c):
        cyl(r, .07, (0, 0, z), mat(c, .2, 0, 0, .8), .02, 72); q = 0; k = 0
        while q < n and k < 4000:
            a, rr = k * 2.39996, r * .93 * math.sqrt((k + .5) / (n * 1.04)); k += 1
            if rr < r - sz * .6: q += 1; box(sz, sz * 1.25, .035, (rr * math.cos(a), rr * math.sin(a), z + .07), random.choice(cs), sz * .15, .006, rot=random.uniform(-14, 14))
        anchor(key, (r * .62, -r * .62, z + .12))
    tier(4.1, 1.7, 230, .12, "all", "#DAD6FB"); tier(2.75, 1.3, 62, .18, "recall", "#C6C1F7"); tier(1.55, .92, 16, .26, "rank", "#B1AAF3")
    for a, b, r0, r1 in ((4.08, 2.84, 1.6, 1.24), (2.73, 1.64, 1.2, .86), (1.53, .85, .8, .42)): [tube([(r0 * math.cos(t), r0 * math.sin(t), a), (r1 * math.cos(t), r1 * math.sin(t), b)], .014, "#8F88E8", False) for t in [k * .785 + .39 for k in range(8)]]
    with at((0, -.05, .03), 45):   # 手機動態牆
        with at((0, 0, .05), 0, .92, (-62, 0)): phone(screen="#FFFFFF", body="#39434E"); [((upright(rrect(.44, .3, .03, 0, .9 - .37 * k), .11, c, .004))) for k, c in enumerate(("#E9508A", "#6FB7E0", "#F2C14E"))]
    anchor("feed", (.15, -.35, .35))
    with at((1.55, -1.15, .03)): person((0, 0, 0), "#4A3FC4", 2.6); anchor("user", (0, 0, .75))
    arrow([(1.35, -1.05, .5), (1.75, -.3, 1.1), (1.5, .2, 1.9)], .02, "#C24B3A", .075); anchor("signal", (1.8, -.4, 1.15)); fit((1300, 1200), .015, el=24)

def tsmc():
    pad("tsmc", 6.2, 2.3); pu = mat("#8F6BE0", .4, 0, 3.0); steel = mat("#C9D3DB", .12, .85)
    def mirror(p, tilt, r=.42):
        with at(p, 0, 1, (0, tilt)): lathe([(r * .9, -.1), (r, -.06), (r, .0), (r * .8, -.012), (r * .5, -.03), (0, -.04)], steel, n=48); cyl(r * .6, .1, (0, 0, -.2), "#5B6875", .02, 32)
    box(5.6, 1.7, .06, (0, 0, .02), "#E3EAEF", .06, .012); box(5.6, .05, 3.0, (0, .8, .06), "#EDF3F6", .03, .012)
    with at((-2.2, 0, 0)):   # 光源：錫滴＋雷射
        box(.34, .34, .4, (0, 0, 2.3), "#8894A1", .04, .02); cone(.02, .1, .14, (0, 0, 2.17), "#5B6875", 24); [ball(.045, (0, 0, 2.05 - .22 * k), mat("#D9DEE3", .15, .8), sub=2) for k in range(4)]; ball(.15, (0, 0, 1.12), mat("#E9D9FF", .4, 0, 9)); ball(.24, (0, 0, 1.12), mat("#B79CF5", .5, 0, 1.6, .3)); anchor("tin", (0, 0, 2.05))
        box(.5, .36, .36, (0, -.0, .3), "#C24B3A", .04, .03); tube([(0, 0, .66), (0, 0, 1.0)], .03, mat("#FF5A4A", .4, 0, 5), False); anchor("laser", (0, -.1, .5)); anchor("plasma", (0, -.1, 1.15))
        with at((-.42, 0, 1.12), 0, 1, (0, 90)): lathe([(.62, .2), (.6, .22), (.42, .07), (.2, .0), (0, -.02)], steel, n=56)
    M = [(-1.05, 0, .62), (-.35, 0, 1.75), (.25, 0, .7)]; mk = (.85, 0, 2.55); N = [(1.35, 0, .95), (1.75, 0, 1.95), (2.2, 0, 1.15)]; wf = (2.25, 0, .3)
    for p, t in zip(M, (8, 186, -4)): mirror(p, t, .34)
    for p, t in zip(N, (6, 184, -2)): mirror(p, t, .3)
    box(.95, .6, .07, (mk[0], 0, mk[2]), "#39434E", .03, .012); box(.7, .44, .02, (mk[0], 0, mk[2] - .02), mat("#B7A6F0", .15, .7), .01, .003); anchor("mask", (mk[0], -.1, mk[2] + .1))
    path = [(-2.2, 0, 1.12), (-1.05, 0, .66), (-.35, 0, 1.71), (.25, 0, .74), (.85, 0, 2.52), (1.35, 0, .99), (1.75, 0, 1.91), (2.2, 0, 1.19) if 0 else (2.25, 0, .34)]
    [tube([a, b], .035, pu, False) for a, b in zip(path, path[1:])]; anchor("mirror", (-.35, -.1, 1.95))
    box(.85, .85, .16, (wf[0], 0, .08), "#5B6875", .04, .02); cyl(.36, .025, (wf[0], 0, .25), mat("#9FB4E8", .16, .65), .005, 64); [box(.07, .07, .006, (wf[0] - .24 + .08 * i, -.24 + .08 * j, .275), mat(WAFER[(i + 2 * j) % 4], .2, .5), .003, 0) for i in range(7) for j in range(7) if math.hypot(i - 3, j - 3) < 3.6]; anchor("wafer", (wf[0] + .3, -.2, .32))
    fit((1400, 900), .015, az=-72, el=18)

def tesla():
    pad("tesla", 6.6, 4.2); box(6.2, 2.5, .02, (0, -.1, .02), "#7D8894", .1, .004); [box(.5, .06, .006, (-2.7 + .9 * i, -.1, .04), mat("#FFFFFF", .5, 0, .4), .01, 0) for i in range(7)]; [box(6.2, .05, .008, (0, y, .04), mat("#5FD0F0", .4, 0, 1.6), 0, 0) for y in (-1.25, 1.05)]
    with at((.2, -.65, .04), 0, 1.0): car(); anchor("car", (.1, 0, .85))
    def cone_(yaw, spread, L, c, h=.5):
        a0, a1 = math.radians(yaw - spread / 2), math.radians(yaw + spread / 2); pts = [(0, 0)] + [(L * math.cos(a0 + (a1 - a0) * k / 14), L * math.sin(a0 + (a1 - a0) * k / 14)) for k in range(15)]
        with at((.2, -.65, h)): o = prism(pts, 0, .02, mat(c, .5, 0, .5, .3), 0); o.visible_shadow = False
    cone_(180, 34, 3.0, "#5FA8F0", .62); cone_(180, 80, 1.9, "#8FC7F5", .58); cone_(118, 60, 1.75, "#8CD6A0", .5); cone_(-118, 60, 1.1, "#8CD6A0", .5); cone_(50, 55, 1.75, "#F2C98A", .5); cone_(-50, 55, 1.1, "#F2C98A", .5); cone_(0, 55, 2.2, "#C6B8F2", .52); anchor("cone", (-1.9, -.5, .7)); anchor("side", (.9, .55, .6))
    def wire(x, y, w, d, h, c):
        m = mat(c, .4, 0, 1.4); X, Y = (x - w / 2, x + w / 2), (y - d / 2, y + d / 2); z0, z1 = .06, .06 + h
        for a in X: [tube([(a, Y[0], z), (a, Y[1], z)], .014, m, False) for z in (z0, z1)]; [tube([(a, b, z0), (a, b, z1)], .014, m, False) for b in Y]
        for b in Y: [tube([(X[0], b, z), (X[1], b, z)], .014, m, False) for z in (z0, z1)]
    with at((-1.9, .55, .04), 0, .92): car("#F4F6F8")
    wire(-1.9, .55, 2.05, 1.0, .82, "#F2B632"); anchor("object", (-1.9, .55, 1.05)); with_ = at((2.1, .55, .04), 180, .85)
    with with_: car("#8FA9C2")
    wire(2.1, .55, 1.85, .92, .78, "#F2B632"); box(6.2, .5, .1, (0, 1.4, .02), "#D9E1E8", .04, .02); person((-.3, 1.4, .12), "#E9806E", 2.4); wire(-.3, 1.4, .42, .42, .78, "#E05A6A"); anchor("person", (-.3, 1.4, 1.05))
    with at((-2.75, 1.45, .12)): tube([(0, 0, 0), (0, 0, 1.25)], .035, "#39434E", False); box(.18, .16, .46, (0, 0, 1.15), "#22303F", .03, .02); [ball(.055, (.0, -.08, 1.26 + .125 * k), mat(c, .3, 0, e), sub=2) for k, (c, e) in enumerate((("#5FD08A", 3), ("#8A6F2C", 0), ("#7C2B2B", 0)))]
    with at((2.3, -1.75, .03)): chip(.55, .1, "#2F7D5B", lid="#C9CED6"); anchor("computer", (0, 0, .2))
    tube([(2.0, -1.72, .1), (1.5, -1.5, .1), (.9, -1.0, .25)], .016, "#8894A1"); fit((1400, 1000), .015)

def aramco():
    W, D = 5.4, 1.5; lay = [("#B9C7CF", .28, 0), ("#4A3428", .52, .28), ("#6D7681", .34, .8), ("#C9A878", .5, 1.14), ("#D9BE8C", .36, 1.64), ("#EBD3A0", .16, 2.0)]
    for c, h, z in lay: box(W, D, h, (0, 0, z), c, .03, .012)
    box(W * .998, D * .998, .2, (0, 0, .02), "#5FA8D8", .03, .01); [ball(.045, (-2.6 + .175 * i, -.752, .34 + .1 * (i % 4) + .02), "#6B4C38", (1, .3, 1), 2) for i in range(30)]
    y = -.77; st = mat("#E9EEF1", .3, .5)
    with at((-1.35, -.35, 2.16)): box(.7, .6, .06, (0, 0, 0), "#8894A1", .02, .01); lattice(.2, .05, 1.3, 6, .015, "#C8323A", "#E9EEF1"); anchor("rig", (0, 0, 1.45))
    tube([(-1.35, y, 2.18), (-1.35, y, 1.1)], .045, st, False); tube([(-1.35, y, 1.12), (-1.33, y, .78), (-1.05, y, .58), (-.7, y, .56), (1.0, y, .56)], .045, st); tube([(-.7, y, .56), (1.15, y, .56)], .045, st, False)
    [tube([(-.55 + .22 * k, y - .02, .56), (-.6 + .22 * k, y - .02, .56 + sg * .15)], .012, "#F2B632", False) for k in range(8) for sg in (-1, 1)]; anchor("horizontal", (.3, y, .56)); anchor("cap", (-2.2, y, .97)); anchor("oil", (-2.2, y, .5))
    with at((1.95, -.35, 2.16)): cyl(.16, .42, (0, 0, 0), "#3F8FC8", .03, 32); box(.5, .4, .2, (.45, .1, 0), "#F4F6F8", .02, .015); tube([(.16, 0, .25), (.3, .05, .18)], .03, "#8894A1"); anchor("injector", (0, 0, .6))
    tube([(1.95, y, 2.18), (1.95, y, .22)], .045, mat("#3F8FC8", .3), False); [arrow([(1.85 - .0 * k, y - .01, .14 + .12 * k), (1.42, y - .01, .22 + .13 * k)], .02, mat("#5FC0F0", .4, 0, .8), .06) for k in range(3)]; anchor("water", (1.62, y, .28))
    arrow([(-1.35, y - .08, 1.35), (-1.35, y - .08, 1.8)], .022, "#E0A03A", .07)
    with at((.35, -.05, 2.16), 0, .7): pumpjack("#E0A03A")
    for u, v in ((-2.3, .3), (1.1, .4), (2.4, .35)): palm((u, v, 2.16), .75)
    fit(SIZE, .015, az=-68, el=22)

def berkshire():
    pad("berkshire", 7.0, 3.4); gold = lambda k: mat("#E8B84A" if k % 2 else "#D9A234", .3, .6)
    for i, c in enumerate(("#3E7BD6", "#C24B3A", "#3F7F78")):   # 保戶繳保費
        person((-3.0, .75 - .6 * i, .03), c, 2.2)
        with at((-2.6, .75 - .6 * i, .03)): [cyl(.09, .03, (0, 0, .032 * k), gold(k), .006, 24) for k in range(3)]
    anchor("premium", (-2.8, .15, .75)); arrow([(-2.35, .15, .3), (-1.95, .15, .75), (-1.55, .15, 1.05)], .035, "#3E9B57", .1)
    with at((-.35, .15, .03)):   # 浮存金水池
        cyl(1.12, .1, (0, 0, 0), "#C9D0D8", .03, 72); ringwall(1.05, 1.0, .85, (0, 0, .1), mat("#BFE3F2", .06, 0, 0, .35), .01); random.seed(4)
        for k in range(150): r, a = .9 * math.sqrt(random.random()), random.random() * 6.283; cyl(.095, .03, (r * math.cos(a), r * math.sin(a), .1 + .52 * random.random() * (1 - .25 * r)), gold(k), .006, 18)
        [cyl(.095, .03, (.86 * math.sqrt(random.random()) * math.cos(k * 2.4), .86 * math.sqrt(random.random()) * math.sin(k * 2.4), .6 + .04 * random.random()), gold(k), .006, 18) for k in range(60)]; anchor("float", (0, -.3, .85))
    arrow([(.85, .55, .75), (1.3, .85, 1.05), (1.75, .85, .75)], .035, "#3F7FD0", .1)
    with at((2.4, .85, .03)):   # 投資
        cyl(.68, .05, (0, 0, 0), "#F3DE9A", .015, 56); [box(.17, .17, h, (-.36 + .24 * i, .12, .05), "#3E9B57", .015, .01) for i, h in enumerate((.25, .42, .36, .7))]; box(.5, .17, .17, (-.05, -.28, .1), "#E8792B", .03, .02); box(.17, .175, .1, (-.18, -.28, .26), "#2B2B2B", .015, .01); anchor("invest", (.36, .12, .95))
    arrow([(2.2, .25, .1), (1.6, -.1, .1), (.95, -.0, .3)], .022, "#E0A03A", .075); anchor("profit", (1.6, -.12, .15))
    arrow([(-.1, -1.0, .2), (.5, -1.2, .14), (1.35, -1.12, .14)], .035, "#C24B3A", .1)
    with at((2.1, -.95, .03)):   # 理賠
        cyl(.62, .05, (0, 0, 0), "#F6C6C0", .015, 56); box(.44, .4, .28, (-.18, .1, .05), "#F4F6F8", .02, .015)
        with at((-.18, .32, .33), 0, 1, (90, 0)): prism([(-.28, 0), (.28, 0), (0, .22)], 0, .44, "#A85B48", .01, True)
        tiny_car((.28, -.2, .05), -30, "#3E7BD6", .42); lathe([(.0, 0), (.06, .06), (.07, .14), (.03, .25), (0, .31)], mat("#FF9A3C", .5, 0, 3), (-.05, .1, .5), 18); anchor("claims", (0, 0, .85))
    fit(SIZE, .015)

def lilly():
    W = 5.6; box(W + .4, 2.6, .08, (0, 0, -.1), "#FCDCE5", .2, .03); box(W, 2.2, .5, (0, 0, -.02), mat("#FBE6D2", .5), .12, .04); random.seed(6)
    for sg, zz in ((1, .98), (0, .62)):   # 細胞膜雙層
        [ball(.088, (-2.7 + .186 * i, -.95 + .186 * j, zz), ["#F2A9BF", "#EE97B2", "#F6BACB"][(i + 2 * j) % 3], sub=2) for i in range(30) for j in range(11) if not any(math.hypot(-2.7 + .186 * i - x, -.95 + .186 * j - yy) < .37 for x, yy in ((-1.05, -.25), (1.05, -.25)))]
    [tube([(-2.7 + .186 * i, -.98, .9), (-2.7 + .186 * i, -.98, .7)], .014, "#E8C9A0", False) for i in range(30)]
    for x, c, d, k in ((-1.05, "#4F9AD8", "#3B7FB8", "gip"), (1.05, "#5FBF8F", "#469E74", "glp1")):   # 兩種受體
        with at((x, -.25, 0)): [cyl(.1, .78, (.21 * math.cos(a), .21 * math.sin(a), .42), c if q % 2 else d, .06, 24) for q, a in enumerate([t * .898 for t in range(7)])]; [tube([(sx * .2, 0, 1.18), (sx * .36, 0, 1.42), (sx * .3, 0, 1.68)], .085, c) for sx in (-1, 1)]; anchor(k, (.3, -.2, 1.3))
    def drug(p, r=0):
        with at(p, r):
            H = [(.105 * math.cos(q * 1.75), .105 * math.sin(q * 1.75), -.3 + .05 * q) for q in range(15)]; [ball(.062, h, ["#8F6BD6", "#A98BE6", "#F2C14E"][q % 3], sub=2) for q, h in enumerate(H)]; tube(H, .022, "#6E4FB8"); tube([(0, .05, .36), (.12, .1, .5), (.02, .12, .62), (.14, .15, .74)], .02, "#E8B84A")
    drug((-1.05, -.25, 1.72)); drug((1.05, -.25, 1.72)); drug((0, .35, 2.35), 30); drug((-2.05, .45, 2.0), 80); anchor("drug", (0, .35, 2.75)); anchor("tail", (1.18, -.15, 2.35))
    for x in (-1.05, 1.05): arrow([(x, -1.02, .5), (x * .9, -1.2, .3), (x * .62, -1.32, .16)], .022, "#C24B3A", .07)
    for q in range(16): a = q * 2.4; r = .1 * math.sqrt(q); ball(.07, (r * math.cos(a) * 1.5, -1.42 + r * math.sin(a) * .35, .08 + .05 * (q % 3)), mat("#F29E3D", .4, 0, .3), sub=2)
    box(W, .62, .06, (0, -1.42, -.1), "#FCDCE5", .1, .02); anchor("signal", (0, -1.42, .3)); anchor("membrane", (-2.4, -.9, 1.05)); fit(SIZE, .015, az=-62, el=26)

def walmart():
    pad("walmart", 7.2, 3.8); bl = "#1F6FBF"; cs = ["#E2604A", "#F2C14E", "#3E9B57"]
    box(3.9, 3.0, .04, (0, 0, .02), "#E3E8EC", .04, .01); [box(.1, .1, .95, (sx * 1.9, y, .03), bl, .01, .005) for sx in (-1, 1) for y in (-1.45, -.5, .5, 1.45)]; [box(.12, 3.0, .12, (sx * 1.9, 0, .95), bl, .01, .008) for sx in (-1, 1)]
    def truck(x, y, r, c):
        with at((x, y, .03), r, 1.0): box(1.25, .56, .58, (0, 0, .14), "#FFFFFF", .03, .02); box(1.26, .57, .09, (0, 0, .34), c, .02, .004); box(.36, .52, .42, (.84, 0, .12), c, .08, .05); box(.08, .46, .18, (.985, 0, .3), mat("#22303F", .15), .03, .015); [cyl(.12, .1, (x_, y_, 0), "#1D262E", .02, 20) if 0 else None for x_ in () for y_ in ()]
        for dx in (-.4, .0, .8):
            for dy in (-.27, .27):
                a = math.radians(r)
                with at((x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a), .15), r, 1, (90, 0)): cyl(.12, .08, (0, 0, -.04), "#1D262E", .02, 22)
    for i in range(3): truck(-2.65, 1.0 - 1.0 * i, 180, "#8FA3B5"); truck(2.65, 1.0 - 1.0 * i, 0, cs[i])
    anchor("inbound", (-2.65, 1.0, .85)); anchor("outbound", (2.65, 1.0, .85))
    for i in range(3):   # 進貨支線匯入
        y = 1.0 - i; box(.95, .3, .06, (-1.4, y, .22), "#39434E", .1, .015); [box(.05, .24, .19, (-1.75 + .35 * k, y, .04), "#8894A1", .01, 0) for k in range(3)]
        box(.95, .3, .06, (1.4, y, .22), cs[i], .1, .015); [box(.05, .24, .19, (1.05 + .35 * k, y, .04), "#8894A1", .01, 0) for k in range(3)]; [box(.2, .19, .17, (1.12 + .3 * k, y, .28), cs[i], .015, .01) for k in range(3)]
    random.seed(3); [box(.2, .19, .17, (-1.7 + .3 * k, 1.0 - i, .28), cs[(k * 2 + i) % 3], .015, .01) for i in range(3) for k in range(3)]
    box(.36, 2.5, .06, (-.75, 0, .22), "#39434E", .12, .015); box(.36, 2.5, .06, (.75, 0, .22), "#39434E", .12, .015); box(1.7, .36, .065, (0, 0, .22), "#39434E", .12, .015); [box(.2, .19, .17, (-.55 + .37 * k, 0, .285), cs[k % 3], .015, .01) for k in range(4)]; [box(.19, .2, .17, (-.75, .95 - .42 * k, .28), cs[(k + 1) % 3], .015, .01) for k in range(5) if k != 2]; [box(.19, .2, .17, (.75, .9 - .45 * k, .28), cs[0 if k < 2 else (1 if k == 2 else 2)], .015, .01) for k in range(5) if k != 2]
    with at((0, 0, .06)): [box(.07, .07, .85, (0, sy * .32, 0), "#F4F6F8", .01, .006) for sy in (-1, 1)]; box(.12, .72, .12, (0, 0, .82), "#F4F6F8", .02, .015); box(.03, .4, .02, (0, 0, .8), mat("#FF5A4A", .3, 0, 4), 0, 0); anchor("scan", (0, 0, 1.0))
    anchor("merge", (-.75, .95, .5)); anchor("sort", (.75, -.45, .5)); person((-.1, -1.05, .05), bl, 2.0); person((.2, 1.05, .05), "#F2B632", 2.0); fit(SIZE, .015)

if __name__ == "__main__":
    for a in sys.argv[1:] if sys.argv[1:] != ["all"] else [k for k in CFG if k in globals()]:
        import tech2, tech3, tech4; kit.reset(); print(">>", a); (globals().get(a) or getattr(tech2, a, None) or getattr(tech3, a, None) or getattr(tech4, a))(); render("tech-" + a)
