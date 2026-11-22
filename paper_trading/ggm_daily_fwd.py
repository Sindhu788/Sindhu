"""NX N4.1: forward daily candles AFTER the research cut-off, stored in their own table `research_candles_daily_fwd`.

Why a separate table: `research_candles_daily` stops at 2026-11-04 BY DESIGN (CHECK constraint; 2026-11-05 onward is the sealed fresh
window that research code must not read). So its "stale" last day is not a failure. New daily closes are still worth collecting from the
same free public sources (Bitstamp, Coinbase) so a later, pre-registered test can use them. This module only COLLECTS and CHECKS; no research
code reads this table (guard: tests/test_ggm_daily_fwd.py). Never touches market_candles_fresh, MAIN, the tracker, or any strategy.

- closed days only (day < today UTC); idempotent (ON CONFLICT DO NOTHING); one background run per day
- quality checks: gaps, zero/negative prices, intraday outliers (> 50 % close-to-close), cross-exchange disagreement (> 3 %)
- alert: if the newest collected day is older than 2 days (owner Telegram, once per day)
Flag: ggm_daily_forward (read-only data collection; default ON). Table: RLS ON, no grants (sql/nx_daily_fwd.sql, rollback sql/nx_daily_fwd_rollback.sql)."""
import threading
import time
from datetime import datetime, timedelta, timezone

CUTOFF_DAY = "2026-11-04"
MAJORS = ("BTC", "ETH", "XRP", "LTC", "BCH", "ADA", "SOL")
STALE_DAYS = 2
OUTLIER_MOVE, CROSS_DIFF = 0.50, 0.03
_running = threading.Lock()


def _G():
    from paper_trading import grand_risk
    return grand_risk


def _H():
    from research.ggm import history
    return history


def ensure():
    G = _G()
    with G._conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS research_candles_daily_fwd (exchange TEXT NOT NULL, symbol TEXT NOT NULL, day TEXT NOT NULL, "
                  "open DOUBLE PRECISION, high DOUBLE PRECISION, low DOUBLE PRECISION, close DOUBLE PRECISION, volume DOUBLE PRECISION, "
                  "fetched_at TEXT, PRIMARY KEY (exchange, symbol, day))")


def _ts(day):
    return int(datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())


def fetch_bitstamp(sym, start_day, end_day):
    H = _H()
    out, start = {}, _ts(start_day)
    end = _ts(end_day) + 86400
    for _ in range(5):
        j = H._get(f"https://www.bitstamp.net/api/v2/ohlc/{sym.lower()}usd/?step=86400&limit=1000&start={start}")
        rows = (j.get("data") or {}).get("ohlc") or []
        if not rows:
            break
        for r in rows:
            d = H._day(r["timestamp"])
            out[d] = (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]), float(r["volume"]))
        nxt = int(rows[-1]["timestamp"]) + 86400
        if nxt <= start or nxt >= end:
            break
        start = nxt
    return out


def fetch_coinbase(sym, start_day, end_day):
    H = _H()
    out = {}
    cur = datetime.strptime(start_day, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    end = datetime.strptime(end_day, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(days=1)
    while cur < end:
        stop = min(cur + timedelta(days=290), end)
        rows = H._get(f"https://api.exchange.coinbase.com/products/{sym}-USD/candles?granularity=86400&start={cur:%Y-%m-%dT%H:%M:%SZ}&end={stop:%Y-%m-%dT%H:%M:%SZ}")
        if isinstance(rows, list):
            for r in rows:                                  # [time, low, high, open, close, volume]
                out[H._day(r[0])] = (float(r[3]), float(r[2]), float(r[1]), float(r[4]), float(r[5]))
        cur = stop
    return out


def _closed_only(rows, today):
    return {d: v for d, v in rows.items() if CUTOFF_DAY < d < today}


def write(exchange, symbol, rows, today=None):
    today = today or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ensure()
    now = datetime.now(timezone.utc).isoformat()
    n = 0
    with _G()._conn() as c:
        for day, (o, h, lo, cl, v) in sorted(_closed_only(rows, today).items()):
            c.execute("INSERT INTO research_candles_daily_fwd (exchange, symbol, day, open, high, low, close, volume, fetched_at) "
                      "VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT (exchange, symbol, day) DO NOTHING", (exchange, symbol, day, o, h, lo, cl, v, now))
            n += 1
    return n


def latest_days():
    ensure()
    rows = _G()._rows("SELECT exchange, symbol, COUNT(*) AS n, MIN(day) AS first, MAX(day) AS last FROM research_candles_daily_fwd GROUP BY exchange, symbol")
    return {f"{r['exchange']}:{r['symbol']}": {"n": int(r["n"]), "first": r["first"], "last": r["last"]} for r in rows}


def sync_once(now=None, fetchers=None, majors=None):
    """Fetch from (day after the newest stored day, or the day after the cut-off) up to yesterday, for every series. Returns {key: rows|error}."""
    now = now or datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    yesterday = (now - timedelta(days=1)).strftime("%Y-%m-%d")
    if not _running.acquire(blocking=False):
        return {"busy": True}
    try:
        fetchers = fetchers or {"bitstamp": fetch_bitstamp, "coinbase": fetch_coinbase}
        have = latest_days()
        out = {}
        for sym in (majors or MAJORS):
            for ex, fn in fetchers.items():
                k = f"{ex}:{sym}"
                last = (have.get(k) or {}).get("last") or CUTOFF_DAY
                start = (datetime.strptime(last, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
                if start > yesterday:
                    out[k] = "up to date"
                    continue
                try:
                    out[k] = write(ex, sym, fn(sym, start, yesterday), today)
                except Exception as e:
                    out[k] = f"failed {type(e).__name__}"
                time.sleep(0.3)
        _G().state_set("ggm_daily_fwd", {"at": now.isoformat(), "result": out})
        return out
    finally:
        _running.release()


# ------------------------------------------------------------------ quality checks
def quality(rows_by_series):
    """rows_by_series: {series: {day: (o,h,l,c,v)}} -> report dict (gaps, bad prices, outliers, cross-exchange differences). Pure function."""
    rep = {"series": {}, "cross_exchange": []}
    for k, rows in rows_by_series.items():
        days = sorted(rows)
        gaps, bad, outl = [], [], []
        prev = None
        for d in days:
            o, h, lo, c, v = rows[d]
            if min(o, h, lo, c) <= 0 or h < lo:
                bad.append(d)
            if prev is not None:
                gap = (datetime.strptime(d, "%Y-%m-%d") - datetime.strptime(prev[0], "%Y-%m-%d")).days
                if gap > 1:
                    gaps.append(f"{prev[0]}..{d}")
                if prev[1] > 0 and abs(c / prev[1] - 1) > OUTLIER_MOVE:
                    outl.append(d)
            prev = (d, c)
        rep["series"][k] = {"days": len(days), "first": days[0] if days else None, "last": days[-1] if days else None,
                            "gaps": gaps, "bad_prices": bad, "outliers": outl}
    by_sym = {}
    for k, rows in rows_by_series.items():
        ex, sym = k.split(":", 1)
        by_sym.setdefault(sym, {})[ex] = rows
    for sym, exs in by_sym.items():
        names = sorted(exs)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = exs[names[i]], exs[names[j]]
                for d in sorted(set(a) & set(b)):
                    if b[d][3] > 0 and abs(a[d][3] / b[d][3] - 1) > CROSS_DIFF:
                        rep["cross_exchange"].append(f"{sym} {d} {names[i]} vs {names[j]}")
    return rep


def quality_report():
    ensure()
    rows = _G()._rows("SELECT exchange, symbol, day, open, high, low, close, volume FROM research_candles_daily_fwd ORDER BY exchange, symbol, day")
    by = {}
    for r in rows:
        by.setdefault(f"{r['exchange']}:{r['symbol']}", {})[r["day"]] = (r["open"], r["high"], r["low"], r["close"], r["volume"])
    return quality(by)


# ------------------------------------------------------------------ staleness alert + daily job
def staleness(now=None):
    """(newest_day, age_days, stale). Empty table counts as stale only when the cut-off itself is older than STALE_DAYS."""
    now = now or datetime.now(timezone.utc)
    days = [v["last"] for v in latest_days().values() if v.get("last")]
    newest = max(days) if days else CUTOFF_DAY
    age = (now.date() - datetime.strptime(newest, "%Y-%m-%d").date()).days
    return newest, age, age > STALE_DAYS


def maybe_start(now=None, send=None):
    """From the GGM tick: one background sync per UTC day, and one stale alert per UTC day (flag ggm_daily_forward)."""
    G = _G()
    if not G.flag("ggm_daily_forward"):
        return None
    now = now or datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    if G.state_get("ggm_daily_fwd_day") != day:
        G.state_set("ggm_daily_fwd_day", day)
        threading.Thread(target=sync_once, args=(now,), daemon=True, name="ggm-daily-fwd").start()
        return "started"
    newest, age, stale = staleness(now)
    if stale and G.state_get("ggm_daily_fwd_alert_day") != day:
        G.state_set("ggm_daily_fwd_alert_day", day)
        G._send(f"Research daily data purani hai: sabse naya din {newest} ({age} din). Paper only, trading par asar nahi.", send)
        return "alerted"
    return None


# ------------------------------------------------------------------ FD (22 Nov 2026): health flag + flagged, sealed-safe reader
def status(now=None):
    """Plain facts for the health page: which table is live, how old it is. Never raises."""
    try:
        newest, age, stale = staleness(now)
    except Exception as e:  # DB trouble must not break a health page
        return {"ok": None, "error": type(e).__name__}
    return {"ok": not stale, "live_table": "research_candles_daily_fwd", "newest_day": newest, "age_days": age, "stale": stale,
            "stale_after_days": STALE_DAYS, "sealed_table": "research_candles_daily", "sealed_table_last_day": CUTOFF_DAY,
            "note": "research_candles_daily stops at the cut-off on purpose (sealed window); live daily closes go to research_candles_daily_fwd"}


def stale_warning(now=None):
    """None, or one warning dict for the owner banner (flag fd_daily_stale_warning, read-only)."""
    if not _G().flag("fd_daily_stale_warning"):
        return None
    st = status(now)
    if not st.get("stale"):
        return None
    return {"level": "warning", "code": "daily_data_stale",
            "message": f"Research daily data purani hai: sabse naya din {st['newest_day']} ({st['age_days']} din). Paper only, trading par asar nahi."}


def read_maintained(day_from=None, day_to=None, now=None):
    """Daily candles for research WITHOUT breaking the seal.

    Always returns the sealed-safe table (research_candles_daily, days <= cut-off). Rows after the cut-off (research_candles_daily_fwd) are added
    ONLY when flag fd_read_forward_daily is ON (default OFF) AND the registered unseal check passes (env SINDHU_FRESH_UNSEAL=1 plus a
    pre-registration whose sha256 matches docs/backtests/FRESH_UNSEAL.json; same rule as m1_fresh). No frozen config is touched; no research
    code calls this yet (guard test). Returns {"rows": [...], "forward_included": bool, "reason": str}."""
    G = _G()
    try:
        from paper_trading import ggm_history_sync
        ggm_history_sync.ensure()                                      # sealed-safe table may not exist yet (fresh DB)
    except Exception:
        pass
    where, args = [], []
    if day_from:
        where.append("day >= ?"); args.append(day_from)
    if day_to:
        where.append("day <= ?"); args.append(day_to)
    w = (" WHERE " + " AND ".join(where)) if where else ""
    rows = [dict(r, source="sealed_safe") for r in G._rows(
        "SELECT exchange, symbol, day, open, high, low, close, volume FROM research_candles_daily" + w + " ORDER BY day, exchange, symbol", tuple(args))
        if r["day"] <= CUTOFF_DAY]
    if not G.flag("fd_read_forward_daily"):
        return {"rows": rows, "forward_included": False, "reason": "flag fd_read_forward_daily is OFF (default): sealed-safe data only"}
    try:
        from paper_trading import m1_fresh
        allowed, why = m1_fresh.unseal_status()
    except Exception as e:
        allowed, why = False, f"sealed: unseal check unavailable ({type(e).__name__})"
    if not allowed:
        return {"rows": rows, "forward_included": False, "reason": why}
    ensure()
    w2 = " AND ".join(["day > ?"] + [x for x in where])
    fwd = G._rows("SELECT exchange, symbol, day, open, high, low, close, volume FROM research_candles_daily_fwd WHERE " + w2 +
                  " ORDER BY day, exchange, symbol", tuple([CUTOFF_DAY] + args))
    rows += [dict(r, source="forward") for r in fwd]
    return {"rows": rows, "forward_included": True, "reason": why}
