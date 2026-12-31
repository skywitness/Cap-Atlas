"""把每座島縮成小圖（列表、比較頁與供應鏈用）。用法：python thumbs.py [圖檔資料夾]"""
import glob, os, sys
from PIL import Image
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "img")
for f in glob.glob(os.path.join(D, "island-*.webp")):
    if f.endswith(("-sm.webp", "-xs.webp")): continue
    im = Image.open(f).convert("RGBA"); im.resize((240, round(240 * im.height / im.width)), Image.LANCZOS).save(f[:-5] + "-xs.webp", quality=84, method=6)
