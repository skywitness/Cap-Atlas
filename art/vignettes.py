"""由道具組成的小場景，配圖清單在 data/{slug}.pics.json。
用法：python vignettes.py era-apple　畫該公司每個時期的小島　；　prod-apple　畫每項產品的展示台"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from islands import CFG, sc
from props import prop, put
HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(os.path.join(HERE, "..", "data", n), encoding="utf-8")); FONT = os.path.join(HERE, "fonts", "Nunito-Black.ttf")

def mix(a, b, t):
    A, B = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b)); return "#" + "".join("%02x" % round(x + (y - x) * t) for x, y in zip(A, B))

OLD = {"tv": ("oldtv", 2000), "phone": ("oldphone", 1995), "monitor": ("oldpc", 1998), "laptop": ("oldpc", 1988), "car": ("oldcar", 1960), "suv": ("oldcar", 1955), "tablet": ("document", 2005)}
def period(n, y):
    """不讓早年的場景出現現代電器。"""
    return OLD[n][0] if n in OLD and y < OLD[n][1] else n

LAY = {2: [(-.1, .3, 1.75), (.98, -.52, .95)], 3: [(0, .42, 1.65), (-1.0, -.45, .92), (.98, -.5, .92)], 4: [(-.25, .5, 1.55), (-1.05, -.42, .86), (.35, -.72, .8), (1.12, .1, .86)]}
def era(slug, i, names, years):
    """第 i 個時期：外形跟公司的島一樣，階數隨時期增加。"""
    c = CFG[slug]; lo, hi, bands = c["lo"], c["hi"], c.get("bands"); lv = i + 1; R = 1.6 + .13 * lv; f, n = shaped(R, "chip" if c.get("shape") == "window" else c.get("shape") or "round"); ang = [2 * math.pi * k / n for k in range(n)]
    pt = lambda d: [((f(t) - d) * math.cos(t), (f(t) - d) * math.sin(t)) for t in ang]
    prism(pt(-.34), -.03, -.005, mat("#C2E5F1", .5), 0); prism(pt(-.14), -.005, .012, mat("#9FD4E8", .5), 0)
    for k in range(lv): prism(pt(.13 * k), .01 + .13 * k, .01 + .13 * (k + 1), mat(bands[k % len(bands)] if bands else mix(lo, hi, k / max(1, lv - 1) if lv > 1 else .5), .7), .035)
    y = "".join(ch for ch in years if ch.isdigit())[:4]; names = [period(n, int(y or 2000)) for n in names]
    z = .01 + .13 * lv; wide = c.get("shape") in ("pill", "battery", "dimm", "hull", "carbody", "card"); q = .82 if wide else 1
    for (u, v, s), nm in zip(LAY[len(names)], names): put(nm, u * (1.2 if wide else 1), v * q, z, s * (1.22 if wide else 1))
    with at(sc(-.12 if len(names) != 4 else -.55, -1.16 * q, z), 45):   # 年份立牌
        w = .98; [box(.05, .05, .2, (sx * .3, .02, 0), "#8A6243", .01, .005) for sx in (-1, 1)]; upright(rrect(w, .4, .07, 0, .34), .07, "#FFFFFF", .015)
        o = text(y, .36, (0, -.045, .335), mat(mix(c["mark"], "#10273A", .15), .5), 0, (90, 0), .012, FONT)
    fit((820, 620), .015); render(f"era-{slug}-{i}", 86)

def product(slug, i, names):
    c = CFG[slug]; cyl(1.12, .1, (0, 0, 0), mix(c["hi"], c["lo"], .35), .04, 96); cyl(.98, .07, (0, 0, .1), mix(c["wash"], c["lo"], .3), .03, 96)
    if len(names) == 1: put(names[0], 0, 0, .17, 1.5, 1.05)
    else: put(names[0], -.2, .2, .17, 1.35, 1.1); put(names[1], .56, -.46, .17, .8, 1.1)
    fit((560, 460), .02); render(f"prod-{slug}-{i}", 86)

if __name__ == "__main__":
    for a in sys.argv[1:]:
        kind, slug = a.split("-", 1); part = None
        if ":" in slug: slug, part = slug.split(":"); part = int(part)
        pics = J(f"{slug}.pics.json"); main = J(f"{slug}.json")
        for i, names in enumerate(pics["eras" if kind == "era" else "products"]):
            if part is not None and i != part: continue
            reset(); random.seed(i + 5)
            era(slug, i, names, main["history"]["eras"][i]["years"]) if kind == "era" else product(slug, i, names)
