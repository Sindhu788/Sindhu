"""MAIN vs DEMO structural parity: DOM tree signature, CSS classes, bounding boxes and pixel diff, every page, 2 widths x 2 themes.

Both servers run LOCALLY on empty data (see parity_pass.py). Allowed differences: text/number content, the demo banner (.demo-banner, .demo-note) and the
demo-only classes/attributes (demo-on, demo-disabled, aria-disabled, title). Everything else is reported as a difference.

    python scripts/demo/parity_struct.py --main URL --main-cred FILE --demo URL --demo-pw FILE --out DIR

Passwords come from the two files and are never printed. Output: DIR/struct_report.json and DIR/struct_summary.md (no secrets, no page text)."""
import difflib
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

A = dict(zip(sys.argv[1::2], sys.argv[2::2]))
MAIN, DEMO = A["--main"].rstrip("/"), A["--demo"].rstrip("/")
OUT = Path(A["--out"]); OUT.mkdir(parents=True, exist_ok=True)
mu, mp = Path(A["--main-cred"]).read_text().split()[:2]
dp = dict(l.split("=", 1) for l in Path(A["--demo-pw"]).read_text().split() if "=" in l)["guest1"]
ROOT = Path(__file__).resolve().parents[2]
shell = (ROOT / "sindhu_web/static/js/v2/shell.js").read_text(encoding="utf-8")
PAGES = sorted(set(re.findall(r'\{ id: "([a-z_\-]+)", label', shell))) + ["legacy"]
TOL = 3          # px tolerance for a bounding box

JS = """() => {
  const skip = e => e.closest('.demo-banner, .demo-note, script, style, noscript') || e.matches('script,style,noscript');
  const bn = document.querySelector('.demo-banner'); const off = bn ? Math.round(bn.getBoundingClientRect().height) : 0;
  const rows = [];
  const walk = (el, d) => {
    for (const c of el.children) {
      if (skip(c)) continue;
      const cls = [...c.classList].filter(x => !/^demo-/.test(x)).sort().join('.');
      const r = c.getBoundingClientRect();
      rows.push([d, c.tagName.toLowerCase(), cls, Math.round(r.x), Math.round(r.y + window.scrollY), Math.round(r.width), Math.round(r.height)]);
      if (c.tagName.toLowerCase() !== 'svg') walk(c, d + 1);
    }
  };
  walk(document.body, 0);
  return {off, rows, h: document.documentElement.scrollHeight};
}"""


def login(page, base, user, pw):
    page.goto(base + "/login"); page.wait_for_timeout(600)
    page.click("#sxOpen"); page.fill("#sxUser", user); page.fill("#sxPass", pw); page.click("#sxSubmit")
    page.wait_for_url(base + "/", timeout=90000); page.wait_for_timeout(1500)


def grab(page, base, pid, theme, shot):
    page.goto(base + ("/legacy" if pid == "legacy" else f"/#/{pid}")); page.wait_for_timeout(1500)
    page.evaluate("t => document.documentElement.setAttribute('data-theme', t)", theme); page.wait_for_timeout(300)
    data = page.evaluate(JS)
    page.screenshot(path=str(shot), full_page=False)
    return data


def pixel(sm, sd, off):
    a = Image.open(sm).convert("RGB")
    b = Image.open(sd).convert("RGB").crop((0, off, Image.open(sd).width, Image.open(sd).height))
    w, h = min(a.width, b.width), min(a.height, b.height)
    a, b = a.crop((0, 0, w, h)), b.crop((0, 0, w, h))
    d = ImageChops.difference(a, b).convert("L")
    px = d.getdata(); n = len(px)
    changed = sum(1 for v in px if v > 24)
    return {"changed_pct": round(100 * changed / n, 2), "mean_abs": round(sum(px) / n, 2), "size": [w, h]}


def compare(m, d):
    off = d["off"]
    sm = [f"{r[0]}:{r[1]}.{r[2]}" for r in m["rows"]]
    sd = [f"{r[0]}:{r[1]}.{r[2]}" for r in d["rows"]]
    sq = difflib.SequenceMatcher(None, sm, sd, autojunk=False)
    matched = classdiff = boxdiff = 0
    for tag, i1, i2, j1, j2 in sq.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                a, b = m["rows"][i1 + k], d["rows"][j1 + k]; matched += 1
                if max(abs(a[3] - b[3]), abs(a[4] - (b[4] - off)), abs(a[5] - b[5]), abs(a[6] - b[6])) > TOL:
                    boxdiff += 1
    # class-only drift: same depth+tag in the same position but different classes
    pos = {}
    for r in m["rows"]:
        pos.setdefault((r[0], r[1]), []).append(r[2])
    for r in d["rows"]:
        v = pos.get((r[0], r[1]))
        if v is not None and r[2] not in v:
            classdiff += 1
    return {"main_elems": len(sm), "demo_elems": len(sd), "tree_similarity": round(sq.ratio(), 4), "identical_tree": sm == sd,
            "matched": matched, "box_diff": boxdiff, "demo_classes_not_in_main_at_same_depth_tag": classdiff,
            "main_h": m["h"], "demo_h": d["h"] - off}


PART = OUT / "struct_partial.json"
rep = json.loads(PART.read_text()) if PART.exists() else {"pages": {}, "errors": {}}      # resumable: finished views are kept
with sync_playwright() as p:
    b = p.chromium.launch()
    for label, vp in (("1280", {"width": 1280, "height": 800}), ("360", {"width": 360, "height": 740})):
        cm, cd = b.new_context(viewport=vp), b.new_context(viewport=vp)
        pm, pd = cm.new_page(), cd.new_page()
        login(pm, MAIN, mu, mp); login(pd, DEMO, "guest1", dp)
        for theme in ("dark", "light"):
            for pid in PAGES:
                key = f"{label}/{theme}/{pid}"
                if key in rep["pages"]:
                    continue
                try:
                    sm, sd = OUT / "_m.png", OUT / "_d.png"
                    m, d = grab(pm, MAIN, pid, theme, sm), grab(pd, DEMO, pid, theme, sd)
                    r = compare(m, d); r["pixel"] = pixel(sm, sd, d["off"]); rep["pages"][key] = r; rep["errors"].pop(key, None); PART.write_text(json.dumps(rep)); print(key, flush=True)
                except Exception as e:                      # noqa: BLE001
                    rep["errors"][key] = type(e).__name__ + ": " + str(e)[:140]
        cm.close(); cd.close()
    b.close()
for f in ("_m.png", "_d.png"):
    (OUT / f).unlink(missing_ok=True)
(OUT / "struct_report.json").write_text(json.dumps(rep, indent=1))
P = rep["pages"]
ident = sum(1 for v in P.values() if v["identical_tree"])
lines = [f"pages x views measured: {len(P)} (errors {len(rep['errors'])})", f"identical DOM tree (tag+depth+classes): {ident}",
         f"mean tree similarity: {round(sum(v['tree_similarity'] for v in P.values()) / max(1, len(P)), 4)}",
         f"mean pixel changed %: {round(sum(v['pixel']['changed_pct'] for v in P.values()) / max(1, len(P)), 2)}"]
open(OUT / "struct_summary.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))

