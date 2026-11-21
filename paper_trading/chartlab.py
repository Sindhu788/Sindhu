"""NX N6: Chart Lab (SHADOW MODE, web only). PAPER ONLY - signals are recorded, NO trade is ever opened, MAIN / LAB wallets are never touched.

Reuses the frozen School concept detectors (school/concepts.py, school/signals.py; school_concepts table status). Nothing here changes a detector.
No repainting: detectors work on CLOSED candles only and every annotation carries `confirmed_at` (the close time of the candle that confirmed it);
an annotation never moves or disappears once confirmed (tests/test_chartlab.py::test_no_repaint_*).

  checklist()   Hinglish yes/no checklist for the latest closed candle of one coin/timeframe
  scan()        coins x (1h, 4h): signals decided in the last SCAN_BARS candles (one candle late by construction: the entry candle must exist)
  log_rows()    shadow log table `chartlab_shadow` (RLS ON, no grants; sql/nx_chartlab.sql, rollback sql/nx_chartlab_rollback.sql)
Flags: chartlab_shadow (default ON: read-only shadow log + page), chartlab_autoscan (default OFF: hourly background scan on the free server).
Results are NET of costs (0.1 % fee + 0.05 % slippage per side = school config side_cost). Fewer than 30 closed signals is always labelled 'too few'."""
import threading
import time
from datetime import datetime, timezone

TFS = ("1d", "4h", "1h", "15m")
SCAN_TFS = ("1h", "4h")
SCAN_COIN_COUNT = 8
SCAN_BARS = 3
VIEW_LIMIT = 600
MIN_TRADES = 30
LABEL = "SHADOW - sirf signals, koi trade nahi"
_scan_cache = {"t": 0.0, "data": None}
_scan_lock = threading.Lock()
SCAN_TTL_S = 300

TABLE_DDL = ("CREATE TABLE IF NOT EXISTS chartlab_shadow (id TEXT PRIMARY KEY, logged_at TEXT, coin TEXT, tf TEXT, concept TEXT, name TEXT, side TEXT, "
             "decided_at BIGINT, entry_t BIGINT, entry DOUBLE PRECISION, stop DOUBLE PRECISION, target DOUBLE PRECISION, net_rr DOUBLE PRECISION, "
             "wait INTEGER, status TEXT, r DOUBLE PRECISION, exit_t BIGINT, config_hash TEXT)")
_ready = [None]


def _G():
    from paper_trading import grand_risk
    return grand_risk


def enabled():
    return _G().flag("chartlab_shadow")


def ensure():
    G = _G()
    if _ready[0] == G._ident():
        return
    from data_engine import db_backend
    with G._conn() as c:
        c.execute(TABLE_DDL)
        if db_backend.IS_POSTGRES:
            c.execute("ALTER TABLE chartlab_shadow ENABLE ROW LEVEL SECURITY")
            c.execute("REVOKE ALL ON chartlab_shadow FROM anon, authenticated")
    _ready[0] = G._ident()


# ------------------------------------------------------------------ analysis (pure, deterministic)
def tf_ms(tf):
    from school import data
    return data.TF_MS[tf]


def analyse(candles, tf, cfg=None):
    """candles = [[t,o,h,l,c,v], ...] CLOSED only, oldest first -> {'annotations','trades','swings'}. Same computation the School chart uses."""
    from school import concepts as K, signals as S
    cfg = cfg or K.load_config()
    step = tf_ms(tf)
    c = K.make_candles([r[0] for r in candles], [r[1] for r in candles], [r[2] for r in candles], [r[3] for r in candles], [r[4] for r in candles], [r[5] for r in candles], step)
    ann = K.detect_all(c, cfg)
    sigs = S.make_signals(c, cfg, ann)
    t, trades = c["t"], []
    for sg in sigs:
        ev = S.evaluate(c, sg, cfg["trade"], force=True)
        if "entry_idx" not in ev or "entry" not in ev:
            continue
        trades.append({"concept": sg["concept"], "ann_id": sg["ann_id"], "name": sg["name"], "side": sg["side"], "decided_at": int(t[sg["idx"]]) + step,
                       "entry_t": int(t[ev["entry_idx"]]), "entry": ev["entry"], "stop": ev["stop"], "target": ev["target"], "net_rr": ev.get("net_rr"),
                       "wait": bool(ev.get("gated")), "r": ev.get("r"), "open": bool(ev.get("open")), "reason": ev.get("reason"),
                       "exit_t": (int(t[ev["exit_idx"]]) + step) if ev.get("exit_idx") is not None else None})
    return {"annotations": ann, "trades": trades, "config_hash": K.config_hash(cfg)}


def _near(a, price, atr_pct):
    lo, hi = sorted((a["p0"], a["p1"]))
    return lo <= price <= hi


def checklist(candles, tf, comp):
    """Hinglish checklist for the LAST closed candle. Each item: {id, label, status yes|no|info, text}. verdict: SIGNAL | WAIT | KOI SIGNAL NAHI."""
    ann, n = comp["annotations"], len(candles)
    last_t, price, step = candles[-1][0], candles[-1][4], tf_ms(tf)
    last_close = last_t + step
    items = []
    reg = [a for a in ann.get("regime", []) if a["t0"] <= last_t and (a.get("t1") is None or a["t1"] >= last_t)]
    side = reg[-1]["side"] if reg else None
    names = {"up": "Trend UPAR (bullish)", "down": "Trend NEECHE (bearish)", "flat": "Market side-ways", None: "Trend abhi saaf nahi"}
    items.append({"id": "trend", "label": "Trend / regime", "status": "yes" if side in ("up", "down") else "info", "text": names.get(side, names[None])})
    sr = [a for a in ann.get("sr", []) if a["confirmed_at"] <= last_close]
    if sr:
        nearest = min(sr, key=lambda a: abs(a["p0"] - price))
        dist = abs(nearest["p0"] - price) / price * 100
        items.append({"id": "sr", "label": "Support / Resistance paas?", "status": "yes" if dist < 1.0 else "no",
                      "text": f"Sabse paas level {nearest['p0']:.6g} ({dist:.2f} % door, {nearest.get('meta', {}).get('kind', 'level')}, strength {nearest['strength']})"})
    else:
        items.append({"id": "sr", "label": "Support / Resistance paas?", "status": "no", "text": "Koi pakka level nahi mila"})
    recent = candles[-10][0] if n >= 10 else candles[0][0]
    sw = [a for a in ann.get("sweep", []) if a["meta"].get("bar_t", 0) >= recent]
    items.append({"id": "sweep", "label": "Liquidity sweep (aakhri 10 candles)", "status": "yes" if sw else "no",
                  "text": (f"{len(sw)} sweep, side {sw[-1]['side']}" if sw else "Koi sweep nahi")})
    zones = [a for a in ann.get("ob", []) + ann.get("fvg", []) if not a["meta"].get("ended_at") and a["confirmed_at"] <= last_close and _near(a, price, 0)]
    items.append({"id": "zone", "label": "Price kisi khuli OB / FVG zone mein?", "status": "yes" if zones else "no",
                  "text": (f"Haan: {zones[-1]['type'].upper()} {zones[-1]['side']}" if zones else "Nahi")})
    cand = [a for a in ann.get("candle", []) if a["t0"] >= (candles[-3][0] if n >= 3 else candles[0][0]) and a["side"] != "neutral"]
    items.append({"id": "candle", "label": "Candle pattern (aakhri 3)", "status": "yes" if cand else "no",
                  "text": (f"{cand[-1]['meta'].get('label', 'pattern')} ({cand[-1]['side']})" if cand else "Koi directional pattern nahi")})
    live = [t for t in comp["trades"] if t["decided_at"] >= last_close - SCAN_BARS * step]
    sig = live[-1] if live else None
    if sig is None:
        verdict, why = "KOI SIGNAL NAHI", "Aakhri candles mein kisi concept-rule ka signal nahi bana."
    elif sig["wait"]:
        verdict, why = "WAIT", f"Signal bana ({sig['name']}, {sig['side']}) lekin fees ke baad RR {sig['net_rr']} < 2.0, isliye lena nahi."
    else:
        verdict, why = "SIGNAL", f"{sig['name']} ({sig['side']}): entry {sig['entry']:.6g}, stop {sig['stop']:.6g}, target {sig['target']:.6g}, net RR {sig['net_rr']}. Sirf shadow: koi order nahi."
    items.append({"id": "signal", "label": "Rule ka signal + fees ke baad RR >= 2", "status": "yes" if verdict == "SIGNAL" else "no", "text": why})
    return {"items": items, "verdict": verdict, "why": why, "signal": sig, "last_close": last_close, "price": price, "label": LABEL}


def view(coin, tf, fetch=None, limit=VIEW_LIMIT):
    from school import data
    res = (fetch or data.fetch)(coin, tf, limit)
    comp = analyse(res["candles"], tf)
    keep = {k: v for k, v in comp["annotations"].items() if k in ("sr", "ob", "fvg", "sweep", "candle")}
    sr = keep.get("sr", [])
    p = res["candles"][-1][4]
    keep["sr"] = sorted(sr, key=lambda a: abs(a["p0"] - p))[:8]
    return {"ok": True, "coin": res["coin"], "tf": tf, "source": res["source"], "candles": res["candles"], "annotations": keep, "config_hash": comp["config_hash"],
            "checklist": checklist(res["candles"], tf, comp), "paper_only": True, "shadow": True, "label": LABEL,
            "note": "sirf band (closed) candles; annotation confirm hone ke baad nahi hilta (no repaint)"}, comp


# ------------------------------------------------------------------ shadow log
def _id(coin, tf, t):
    return f"{coin}|{tf}|{t['concept']}|{t['name']}|{t['ann_id']}|{t['decided_at']}"      # name: two candle patterns can share one annotation id


def _status(t):
    if t.get("wait"):
        return "wait"
    if t.get("open"):
        return "open"
    return t.get("reason") or "closed"


def log_trades(coin, tf, comp, now=None):
    """Insert new signals decided in the last SCAN_BARS candles; refresh the outcome of rows that were still open. Returns (new, updated)."""
    ensure()
    G = _G()
    step, now = tf_ms(tf), (now or datetime.now(timezone.utc)).isoformat()
    by_id = {_id(coin, tf, t): t for t in comp["trades"]}
    last_dec = max([t["decided_at"] for t in comp["trades"]] or [0])
    new = upd = 0
    with G._conn() as c:
        have = {r[0]: r[1] for r in c.execute("SELECT id, status FROM chartlab_shadow WHERE coin = ? AND tf = ?", (coin, tf)).fetchall()}
        horizon = (last_dec if last_dec else 0) - SCAN_BARS * step
        for i, t in by_id.items():
            if i in have:
                if have[i] in ("open",) and not t.get("open"):
                    c.execute("UPDATE chartlab_shadow SET status = ?, r = ?, exit_t = ? WHERE id = ?", (_status(t), t.get("r"), t.get("exit_t"), i))
                    upd += 1
            elif t["decided_at"] >= horizon:
                c.execute("INSERT INTO chartlab_shadow (id, logged_at, coin, tf, concept, name, side, decided_at, entry_t, entry, stop, target, net_rr, wait, status, r, exit_t, config_hash) "
                          "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT (id) DO NOTHING",
                          (i, now, coin, tf, t["concept"], t["name"], t["side"], t["decided_at"], t["entry_t"], t["entry"], t["stop"], t["target"], t["net_rr"],
                           1 if t["wait"] else 0, _status(t), t.get("r"), t.get("exit_t"), comp["config_hash"]))
                new += 1
    return new, upd


def log_rows(limit=200):
    ensure()
    rows = _G()._rows("SELECT * FROM chartlab_shadow ORDER BY decided_at DESC LIMIT ?", (int(limit),))
    allr = _G()._rows("SELECT wait, status, r FROM chartlab_shadow")
    return rows, summary(allr)


def summary(rows):
    taken = [r for r in rows if not r["wait"] and r["r"] is not None]
    n = len(taken)
    wins = sum(1 for r in taken if r["r"] > 0)
    return {"logged": len(rows), "waits": sum(1 for r in rows if r["wait"]), "open": sum(1 for r in rows if r["status"] == "open"), "closed": n,
            "win_pct": round(100 * wins / n, 1) if n else None, "avg_r": round(sum(r["r"] for r in taken) / n, 3) if n else None,
            "too_few": n < MIN_TRADES, "warning": (f"Sirf {n} band signals: 30 se kam, nateeja bharose layak nahi." if n < MIN_TRADES else ""),
            "net_of_costs": True, "note": "R = fees (0.1 %/side) + slippage (0.05 %/side) ke BAAD. Shadow: koi asli ya paper order nahi lagta."}


# ------------------------------------------------------------------ scanner
def scan(fetch=None, coins=None, tfs=SCAN_TFS, log=True):
    from school import data
    out, errors = [], []
    for coin in (coins or data.coins()[:SCAN_COIN_COUNT]):
        for tf in tfs:
            try:
                res = (fetch or data.fetch)(coin, tf, 500)
                comp = analyse(res["candles"], tf)
            except Exception as e:                             # one coin failing never stops the scan
                errors.append(f"{coin} {tf}: {type(e).__name__}")
                continue
            ck = checklist(res["candles"], tf, comp)
            out.append({"coin": coin, "tf": tf, "verdict": ck["verdict"], "why": ck["why"], "price": ck["price"], "last_close": ck["last_close"]})
            if log and enabled():
                try:
                    log_trades(coin, tf, comp)
                except Exception as e:
                    errors.append(f"log {coin} {tf}: {type(e).__name__}")
    order = {"SIGNAL": 0, "WAIT": 1, "KOI SIGNAL NAHI": 2}
    out.sort(key=lambda r: (order[r["verdict"]], r["coin"]))
    return {"rows": out, "errors": errors, "generated_utc": datetime.now(timezone.utc).isoformat(), "label": LABEL}


def scan_cached(force=False):
    """Returns the last scan; starts one background refresh when it is older than SCAN_TTL_S (the page polls)."""
    with _scan_lock:
        age = time.time() - _scan_cache["t"]
        if (force or age > SCAN_TTL_S) and not _scan_cache.get("busy"):
            _scan_cache["busy"] = True

            def go():
                try:
                    r = scan()
                    with _scan_lock:
                        _scan_cache.update(t=time.time(), data=r)
                finally:
                    _scan_cache["busy"] = False
            threading.Thread(target=go, daemon=True, name="chartlab-scan").start()
        return {"data": _scan_cache["data"], "running": bool(_scan_cache.get("busy")), "age_s": round(age) if _scan_cache["data"] else None}


def autoscan_maybe(now=None):
    """Hourly from the GGM tick when flag chartlab_autoscan is ON (default OFF: network + memory on the free server)."""
    G = _G()
    if not (G.flag("chartlab_shadow") and G.flag("chartlab_autoscan")):
        return None
    now = now or datetime.now(timezone.utc)
    hour = now.strftime("%Y-%m-%dT%H")
    if G.state_get("chartlab_hour") == hour:
        return None
    G.state_set("chartlab_hour", hour)
    scan_cached(force=True)
    return "started"
