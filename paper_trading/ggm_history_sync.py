"""GGM R3 (server side): fill the research table research_candles_daily ONCE from the free public daily candles of Bitstamp and Coinbase
for the majors (research/ggm/history.py does the downloading; same code the PC uses). Research data only; never MAIN, never the tracker.
Hard cut-off: rows after 2026-11-04 are never written (the table also has a CHECK constraint), because 2026-11-05 onward is sealed.
Runs in a background thread started by the GGM tick when the table is empty (flag ggm_history_sync); idempotent (ON CONFLICT DO NOTHING)."""
import threading
from datetime import datetime, timezone

_running = threading.Lock()


def _G():
    from paper_trading import grand_risk
    return grand_risk


def ensure():
    G = _G()
    with G._conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS research_candles_daily (exchange TEXT NOT NULL, symbol TEXT NOT NULL, day TEXT NOT NULL, open DOUBLE PRECISION, "
                  "high DOUBLE PRECISION, low DOUBLE PRECISION, close DOUBLE PRECISION, volume DOUBLE PRECISION, PRIMARY KEY (exchange, symbol, day))")


def counts():
    ensure()
    rows = _G()._rows("SELECT exchange, symbol, COUNT(*) AS n, MIN(day) AS first, MAX(day) AS last FROM research_candles_daily GROUP BY exchange, symbol")
    return {f"{r['exchange']}:{r['symbol']}": {"n": int(r["n"]), "first": r["first"], "last": r["last"]} for r in rows}


def write(exchange, symbol, rows):
    from research.ggm.history import CUTOFF_DAY
    ensure()
    n = 0
    with _G()._conn() as c:
        for day in sorted(rows):
            if day > CUTOFF_DAY:
                continue
            o, h, lo, cl, v = rows[day]
            c.execute("INSERT INTO research_candles_daily (exchange, symbol, day, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?,?) "
                      "ON CONFLICT (exchange, symbol, day) DO NOTHING", (exchange, symbol, day, o, h, lo, cl, v))
            n += 1
    return n


def sync_once(fetchers=None, majors=None):
    """Download + write every (exchange, coin) that is not yet complete up to the cut-off. Returns {key: rows written | error}."""
    from research.ggm import history as H
    if not _running.acquire(blocking=False):
        return {"busy": True}
    try:
        fetchers = fetchers or {"bitstamp": H.bitstamp, "coinbase": H.coinbase}
        have = counts()
        out = {}
        for sym in (majors or H.MAJORS):
            for ex, fn in fetchers.items():
                k = f"{ex}:{sym}"
                if (have.get(k) or {}).get("last") == H.CUTOFF_DAY:
                    out[k] = "complete"
                    continue
                try:
                    out[k] = write(ex, sym, fn(sym))
                except Exception as e:
                    out[k] = f"failed {type(e).__name__}"
        _G().state_set("ggm_history_sync", {"at": datetime.now(timezone.utc).isoformat(), "result": out})
        return out
    finally:
        _running.release()


def maybe_start(now=None):
    """From the GGM tick: start one background sync per day until every series is complete."""
    G = _G()
    if not G.flag("ggm_history_sync"):
        return None
    day = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d")
    last = G.state_get("ggm_history_sync_day")
    if last == day:
        return None
    G.state_set("ggm_history_sync_day", day)
    t = threading.Thread(target=sync_once, daemon=True, name="ggm-history-sync")
    t.start()
    return t
