"""Writes Android launcher icons (legacy + adaptive + monochrome) and the native splash from mobile/assets/brand. Run after make_brand.py."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.join(HERE, "..", "assets", "brand")
RES = os.path.join(HERE, "..", "android", "app", "src", "main", "res")
DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
full = Image.open(os.path.join(BRAND, "icon_full.png")).convert("RGBA")
fg = Image.open(os.path.join(BRAND, "icon_foreground.png")).convert("RGBA")
bg = Image.open(os.path.join(BRAND, "icon_background.png")).convert("RGB")
mono = Image.open(os.path.join(BRAND, "icon_monochrome.png")).convert("RGBA")
splash = Image.open(os.path.join(BRAND, "splash.png")).convert("RGBA")
for d, k in DENS.items():
    out = os.path.join(RES, f"mipmap-{d}")
    os.makedirs(out, exist_ok=True)
    full.resize((int(48 * k), int(48 * k)), Image.LANCZOS).save(os.path.join(out, "ic_launcher.png"))
    s = int(108 * k)
    fg.resize((s, s), Image.LANCZOS).save(os.path.join(out, "ic_launcher_foreground.png"))
    bg.resize((s, s), Image.LANCZOS).save(os.path.join(out, "ic_launcher_background.png"))
    mono.resize((s, s), Image.LANCZOS).save(os.path.join(out, "ic_launcher_monochrome.png"))
    dd = os.path.join(RES, f"drawable-{d}")
    os.makedirs(dd, exist_ok=True)
    splash.resize((int(160 * k), int(160 * k)), Image.LANCZOS).save(os.path.join(dd, "splash_mark.png"))
any_dir = os.path.join(RES, "mipmap-anydpi-v26")
os.makedirs(any_dir, exist_ok=True)
open(os.path.join(any_dir, "ic_launcher.xml"), "w").write(
    '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@mipmap/ic_launcher_background"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
    '    <monochrome android:drawable="@mipmap/ic_launcher_monochrome"/>\n</adaptive-icon>\n')
lb = ('<?xml version="1.0" encoding="utf-8"?>\n<layer-list xmlns:android="http://schemas.android.com/apk/res/android">\n'
      '    <item><color android:color="#120A24"/></item>\n    <item><bitmap android:gravity="center" android:src="@drawable/splash_mark"/></item>\n</layer-list>\n')
for sub in ("drawable", "drawable-v21"):
    open(os.path.join(RES, sub, "launch_background.xml"), "w").write(lb)
print("android res written")
