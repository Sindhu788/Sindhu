"""Brand pack: files exist with the right sizes, contrast, Android safe zones, notification icon is white-on-transparent, no text/scripts in SVG,
scoring file consistent. Reads the committed pack (no rendering needed)."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from scripts.brand import logo_defs as L

B = Path(__file__).resolve().parents[1] / "assets" / "branding"
DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def size(p):
    return Image.open(B / p).size


def test_palette_contrast():
    assert L.contrast(L.GOLD, L.NAVY) >= 7.0               # mark on its default background
    assert L.contrast(L.NAVY, L.PAPER) >= 12.0
    assert L.contrast(L.GOLD, L.PAPER) < 3.0               # documented as forbidden in the guide
    assert L.contrast("#000000", "#FFFFFF") == pytest.approx(21.0)


@pytest.mark.parametrize("name,px", [("png/icon_1024.png", 1024), ("png/icon_512.png", 512), ("png/icon_192.png", 192), ("png/icon_96.png", 96), ("png/icon_48.png", 48),
                                      ("android/play_store_icon_512.png", 512), ("social/telegram_bot_avatar_640.png", 640), ("social/social_avatar_400.png", 400),
                                      ("web/apple-touch-icon.png", 180), ("web/icon-192.png", 192), ("web/icon-512.png", 512), ("web/icon-maskable-512.png", 512),
                                      ("web/favicon-16.png", 16), ("web/favicon-32.png", 32), ("web/favicon-48.png", 48)])
def test_png_sizes(name, px):
    assert size(name) == (px, px)


def test_play_store_icon_limits():
    p = B / "android" / "play_store_icon_512.png"
    assert p.stat().st_size < 1024 * 1024
    assert Image.open(p).mode in ("RGBA", "RGB")


def test_apple_touch_icon_is_opaque():
    a = np.array(Image.open(B / "web" / "apple-touch-icon.png").convert("RGBA"))
    assert a[..., 3].min() == 255


def test_favicon_ico_has_three_sizes():
    ico = Image.open(B / "web" / "favicon.ico")
    assert set(ico.info.get("sizes", {ico.size})) >= {(16, 16), (32, 32), (48, 48)}


@pytest.mark.parametrize("d,f", list(DENS.items()))
def test_android_layers_sizes_and_safe_zone(d, f):
    px = int(108 * f)
    for layer in ("ic_launcher_foreground", "ic_launcher_monochrome", "ic_launcher_background"):
        assert size(f"android/res/mipmap-{d}/{layer}.png") == (px, px)
    assert size(f"android/res/mipmap-{d}/ic_launcher.png") == (int(48 * f),) * 2
    assert size(f"android/res/mipmap-{d}/ic_launcher_round.png") == (int(48 * f),) * 2
    assert size(f"android/res/drawable-{d}/ic_stat_sindhu.png") == (int(24 * f),) * 2
    for layer in ("ic_launcher_foreground", "ic_launcher_monochrome"):
        a = np.array(Image.open(B / f"android/res/mipmap-{d}/{layer}.png").convert("RGBA"))
        ys, xs = np.nonzero(a[..., 3] > 8)
        assert len(xs) > 0
        c = (px - 1) / 2
        r = np.sqrt((xs - c) ** 2 + (ys - c) ** 2).max()
        assert r / px * 108 <= 33.0, f"{layer} {d}: mark leaves the 66 dp safe circle"


def test_monochrome_layer_is_single_colour_and_background_is_flat():
    a = np.array(Image.open(B / "android/res/mipmap-xxxhdpi/ic_launcher_monochrome.png").convert("RGBA"))
    ink = a[a[..., 3] > 0][:, :3]
    assert ink.max() == 0                                           # black on transparent: the system tints it
    bg = np.array(Image.open(B / "android/res/mipmap-xxxhdpi/ic_launcher_background.png").convert("RGB"))
    assert len(np.unique(bg.reshape(-1, 3), axis=0)) == 1


@pytest.mark.parametrize("d", list(DENS))
def test_notification_icon_is_white_on_transparent(d):
    a = np.array(Image.open(B / f"android/res/drawable-{d}/ic_stat_sindhu.png").convert("RGBA"))
    assert (a[..., 3] == 0).any() and (a[..., 3] == 255).any()
    ink = a[a[..., 3] > 0][:, :3]
    assert ink.min() == 255                                         # every inked pixel is pure white
    h, w = a.shape[:2]
    ys, xs = np.nonzero(a[..., 3] > 0)
    assert xs.min() >= 1 and ys.min() >= 1 and xs.max() <= w - 2 and ys.max() <= h - 2   # padding inside the 24 dp box


def test_adaptive_xml_has_monochrome_layer():
    root = ET.parse(B / "android/res/mipmap-anydpi-v26/ic_launcher.xml").getroot()
    tags = [c.tag for c in root]
    assert tags == ["background", "foreground", "monochrome"]
    assert L.NAVY in (B / "android/res/values/ic_launcher_background.xml").read_text()


def test_svgs_are_clean():
    files = list(B.rglob("*.svg"))
    assert len(files) >= 10
    for f in files:
        t = f.read_text(encoding="utf-8")
        ET.fromstring(t)                                            # well-formed
        assert "<text" not in t and "<script" not in t and "<image" not in t and "href=" not in t, f
        assert "font-family" not in t


def test_mono_svgs_use_one_colour():
    for n, col in (("mark_mono_black.svg", "#000000"), ("mark_mono_white.svg", "#FFFFFF")):
        t = (B / "svg" / n).read_text(encoding="utf-8")
        cols = set(re.findall(r'(?:stroke|fill)="(#[0-9A-Fa-f]{6})"', t))
        assert cols <= {col, "#000"} | {col.upper()}, (n, cols)


def test_manifest_and_active_and_alternatives():
    m = json.loads((B / "web" / "site.webmanifest").read_text())
    assert {i["sizes"] for i in m["icons"]} == {"192x192", "512x512"} and any(i.get("purpose") == "maskable" for i in m["icons"])
    active = (B / "ACTIVE").read_text().strip()
    assert active in L.CANDIDATES
    for cid in L.CANDIDATES:
        assert (B / "alternatives" / cid / "mark_gold.svg").exists() and (B / "alternatives" / cid / "icon_512.png").exists()
    for f in ("BRAND_GUIDE.md", "design_notes.md", "SCORING.md", "contact_sheet.png", "misuse_examples.png", "scoring.json"):
        assert (B / f).exists(), f


def test_scoring_is_consistent_and_winner_is_active_or_documented():
    s = json.loads((B / "scoring.json").read_text())
    assert set(s["candidates"]) == set(L.CANDIDATES) and len(s["candidates"]) == 3
    for cid, v in s["candidates"].items():
        assert v["total"] == sum(v["criteria"].values())
        assert all(0 <= x <= 5 for x in v["criteria"].values())
    elig = [c for c, v in s["candidates"].items() if v["criteria"]["reveals_nothing"] == 5]     # V6: below 5 = dropped
    assert s["winner"] == max(elig, key=lambda c: (s["candidates"][c]["total"], s["candidates"][c]["criteria"]["legible_16px"]))
    assert s["active"] in L.CANDIDATES


def test_small_size_legibility_scores_recorded():
    j = json.loads((B / "scoring.json").read_text())
    for px in ("48", "24", "16"):
        assert px in j["candidates"][j["winner"]]["measured"]["size"] and j["candidates"][j["winner"]]["measured"]["size"][px]["score"] >= 3    # the winner must stay legible at 16 px
    for v in j["candidates"].values():
        assert all(px in v["measured"]["size"] for px in ("48", "24", "16"))     # every candidate is measured


def test_login_page_uses_logo_without_trading_words():
    root = Path(__file__).resolve().parents[1] / "sindhu_web" / "static"
    html = (root / "login.html").read_text(encoding="utf-8")
    assert html.count('class="sx-mark') == 2 and "SINDHU" in html
    assert 'rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,' in html     # inline: a signed-out visitor may not fetch other files
    visible = re.sub(r"<script.*?</script>|<svg.*?</svg>|<style.*?</style>", "", html, flags=re.S).lower()
    for word in ("trading", "candle", "crypto", "bitcoin"):
        assert word not in visible
    assert "<text" not in html and "<image" not in html


def test_v6_marks_contain_no_letters_and_reveal_nothing():
    """V6 neutral rule: no text element, no font, no glyph path named like a letter in any candidate or in the shipped SVG masters."""
    for cid in L.CANDIDATES:
        for detail in (True, False):
            svg = L.wrap(L.mark(cid, "#000000", detail=detail))
            assert "<text" not in svg and "font" not in svg.lower() and "<tspan" not in svg
    j = json.loads((B / "scoring.json").read_text())
    assert all(v["criteria"]["reveals_nothing"] == 5 for c, v in j["candidates"].items() if c in j["ranking"])
    for f in (B / "svg").glob("*.svg"):
        assert "<text" not in f.read_text(encoding="utf-8"), f.name
    assert j["active"] in j["ranking"] and not j["active"].endswith("_S") and "S" not in j["active"].split("_")


def test_v6_palette_is_indigo_cream_terracotta():
    assert (L.NAVY, L.GOLD, L.TERRA) == ("#1E2A5A", "#F3E9D2", "#C8553D")
    assert L.contrast(L.TERRA, L.GOLD) >= 3.0 and L.contrast(L.TERRA, L.NAVY) >= 2.0
