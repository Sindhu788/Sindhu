import json, pathlib, datetime as dt, sys
from playwright.sync_api import sync_playwright
R = pathlib.Path(r"D:\SINDHU_HUB\02_Worktrees\master-run"); S = R / "sindhu_web" / "static"
OUT = R / "docs" / "MASTER_RUN" / "evidence" / "P6"
now = dt.datetime.now(dt.timezone.utc)
why = {"days": 3, "since": "", "generated_utc": now.isoformat(), "paper_only": True, "read_only": True, "ok": True,
       "statement_en": "MAIN_WALLET is intentionally idle until a strategy passes the checks.",
       "statement_hi": "MAIN_WALLET jaan-boojh kar khaali hai, jab tak koi strategy saare checks pass nahi karti. Ye koi kharabi nahi hai.",
       "signals_seen": 178, "entries": 0, "auto_paused_events": 2, "main_wallet_trades_total": 0,
       "reasons": [{"id": "LONG_ONLY", "count": 121, "pct": 68.0, "en": "The strategy gave a short (sell) signal. The wallet is a spot paper account and only takes long (buy) trades.", "hi": "Strategy ne short (bechne) ka signal diya. Ye wallet sirf long (kharidne) wale trades leta hai."},
                   {"id": "AUTO_PAUSED", "count": 32, "pct": 18.0, "en": "The strategy was paused for this wallet automatically after poor results (profit factor or drawdown). Un-pausing is manual.", "hi": "Kharab results ke baad strategy is wallet ke liye apne aap ruk gayi. Dobara chalana sirf haath se hota hai."},
                   {"id": "FAILED_CLASS_SHADOW", "count": 25, "pct": 14.0, "en": "The strategy is in a validation class that is not allowed to trade this wallet (for example FAILED). Its signal is only watched (shadow).", "hi": "Strategy ki validation class is wallet ko trade karne ki ijazat nahi deti (jaise FAILED). Signal sirf dekha jata hai (shadow)."}],
       "idle_now": {"state": "ACTIVE", "reason": "12 eligible strategies; waiting for a signal that passes every gate"}}
edge = {"passing": 0, "total": 45, "forward_day": 14, "forward_days_total": 90, "forward_return_pct": 1.2, "forward_btc_pct": -0.8, "lab_after_fees_pct": -0.4,
        "last_scan_at": (now - dt.timedelta(minutes=2)).isoformat()}
def per(trades, pnl, win, rr, pw, pr, aw, ar, apn):
    return {"trades": trades, "net_pnl": pnl, "ret_pct": pnl, "win_pct": win, "rr": rr, "pf": 1.1, "max_dd_pct": -2.0, "few": trades < 30, "prev_win_pct": pw, "prev_rr": pr, "win_arrow": aw, "rr_arrow": ar, "arrow": apn, "delta": 0.5, "btc_pct": 0.3, "vs_btc_pct": 0.1}
ids = ["today", "yesterday", "7d", "15d", "1m"]
labels = ["Aaj", "Kal", "7 din", "15 din", "1 mahina"]
def row(name, label, books, p):
    return {"row": name, "label": label, "books": books, "periods": {i: p for i in ids}}
perf = {"periods": [{"id": i, "label": l} for i, l in zip(ids, labels)], "btc_available": True, "few_threshold": 30,
        "rows": [row("MAIN", "MAIN (epoch 2)", "MAIN_WALLET only (one virtual book, epoch 2)", per(0, 0, None, None, None, None, None, None, "flat")),
                 row("LAB", "LAB (sab wallets, fees ke baad)", "LAB wallets only: LAB_1, LAB_2 (independent virtual books, shown one by one below; the row total is a sum of independent books, not one balance)", per(12, -0.4, 41.7, 0.9, 50.0, 1.3, "down", "down", "down")),
                 {"row": "FORWARD", "label": "Forward test (S-A-vt, 1000 USD paper)", "books": "S-A-vt forward-test tracker only (its own 1000 USD paper book)", "periods": {i: {"trades": 3, "ret_pct": 1.2, "btc_pct": -0.8, "delta": 0.4, "arrow": "up"} for i in ids}}]}
def handler(route):
    u = route.request.url.split("localhost", 1)[1].split("?")[0]
    if u == "/h":
        html = "<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'><link rel=stylesheet href='/static/css/tokens.css'><link rel=stylesheet href='/static/css/ds.css'><link rel=stylesheet href='/static/css/app.css'><body style='padding:16px'><main id=m></main><div id=act></div><script>window.S2={pages:{}}</script>" + "".join(f"<script src='/static/js/v2/{f}'></script>" for f in ("theme.js", "ds.js", "pages_home.js", "pages_ggm.js")) + "<script>window.addEventListener('load',()=>{const m=document.getElementById('m');S2.pages.home.render(m,{actions:document.getElementById('act'),stale:()=>false});});</script>"
        return route.fulfill(body=html, content_type="text/html")
    data = {"/api/v6/ggm/why-idle": why, "/api/v6/ggm/edge": edge, "/api/v6/ggm/performance": perf}
    if u in data: return route.fulfill(body=json.dumps(data[u]), content_type="application/json")
    if u.startswith("/api/"): return route.fulfill(body="{}", content_type="application/json")
    f = R / "sindhu_web" / u.lstrip("/")
    if f.is_file(): return route.fulfill(path=str(f))
    route.fulfill(status=204, body="")
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, vp in (("1280", {"width": 1280, "height": 1500}), ("360", {"width": 360, "height": 2400})):
        pg = b.new_page(viewport=vp); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e))); pg.route("**/*", handler); pg.goto("http://localhost/h"); pg.wait_for_timeout(2500)
        txt = pg.inner_text("#m")
        print(name, "errors:", errs[:3], "| has card:", "Why does MAIN_WALLET have 0 trades?" in txt, "| 121:", "121" in txt, "| Aakhri scan:", "Aakhri scan" in txt, "| Shamil:", "Shamil: MAIN_WALLET only" in txt)
        print(name, "horizontal overflow px:", pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
        pg.screenshot(path=str(OUT / f"home_{name}.png"), full_page=True)
    b.close()
