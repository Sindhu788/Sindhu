"""One-page contact sheet of the emulator screenshots (before row(s) above after row(s)), plus an HTML page that embeds it.

    python ci/emulator/contact_sheet.py EVIDENCE_DIR OUT_PREFIX

EVIDENCE_DIR holds emulator-gate-before/ and emulator-gate-after/ (each with shots/*.png, results.json). Pillow only; nothing is uploaded.
"""
import base64
import html
import io
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

CELL_W, PAD, HEAD = 200, 8, 22


def sheet(ev, name):
    d = Path(ev) / f"emulator-gate-{name}"
    shots = sorted((d / "shots").glob("*.png")) if (d / "shots").exists() else []
    res = json.loads((d / "results.json").read_text(encoding="utf-8")) if (d / "results.json").exists() else {}
    return shots, res


def main(ev, out):
    rows, titles = [], []
    for name in ("before", "after"):
        shots, res = sheet(ev, name)
        if not shots:
            continue
        verdict = "PASS" if res.get("gate_pass") else "FAIL"
        titles.append(f"{name.upper()} ({'v1.2.0 code' if name == 'before' else 'fixed code'}): gate {verdict}")
        rows.append(shots)
    if not rows:
        print("no screenshots found")
        return 1
    per_row = 8
    cells = []
    for shots in rows:
        ims = []
        for p in shots:
            im = Image.open(p).convert("RGB")
            h = int(im.height * CELL_W / im.width)
            ims.append((p.stem.split("_", 1)[1] if "_" in p.stem else p.stem, im.resize((CELL_W, h))))
        cells.append(ims)
    ch = max(im.height for ims in cells for _, im in ims) + 18
    width = per_row * (CELL_W + PAD) + PAD
    height = PAD
    layout = []
    for t, ims in zip(titles, cells):
        n = (len(ims) + per_row - 1) // per_row
        layout.append((height, t, ims))
        height += HEAD + n * (ch + PAD) + PAD
    canvas = Image.new("RGB", (width, height), (24, 26, 34))
    dr = ImageDraw.Draw(canvas)
    for y0, t, ims in layout:
        dr.text((PAD, y0 + 4), t, fill=(240, 230, 200))
        for i, (label, im) in enumerate(ims):
            x = PAD + (i % per_row) * (CELL_W + PAD)
            y = y0 + HEAD + (i // per_row) * (ch + PAD)
            canvas.paste(im, (x, y))
            dr.text((x, y + im.height + 2), label[:30], fill=(190, 190, 200))
    png = Path(out + ".png")
    canvas.save(png)
    buf = io.BytesIO()
    canvas.save(buf, "PNG")
    page = (f"<!doctype html><meta charset=utf-8><title>Emulator gate contact sheet</title><body style='margin:0;background:#181a22;color:#eee;font:14px sans-serif'>"
            f"<h3 style='padding:8px 12px'>Emulator gate: before vs after (screenshots from the CI emulator)</h3>"
            f"<img style='width:100%' alt='{html.escape(' / '.join(titles))}' src='data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}'></body>")
    Path(out + ".html").write_text(page, encoding="utf-8")
    print(png, canvas.size)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
