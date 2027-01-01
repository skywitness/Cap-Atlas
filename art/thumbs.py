"""把每座島縮成小圖：-xs 給列表與比較頁，-md 給首頁海面。用法：python thumbs.py [圖檔資料夾]"""
import glob, os, sys
from PIL import Image
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "img")
for f in glob.glob(os.path.join(D, "island-*.webp")):
    if f.endswith(("-sm.webp", "-xs.webp", "-md.webp")): continue
    if all(os.path.exists(f[:-5] + n + ".webp") and os.path.getmtime(f[:-5] + n + ".webp") >= os.path.getmtime(f) for n in ("-xs", "-md")): continue   # 沒有變的不重做
    im = Image.open(f).convert("RGBA")
    for w, n in ((240, "-xs"), (480, "-md")): im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save(f[:-5] + n + ".webp", quality=84, method=6)
