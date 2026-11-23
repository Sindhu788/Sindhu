"""Master plan V3 X08 runtime: strategy return-correlation matrix from CLOSED research positions (paper_positions).

READ-ONLY (SELECT only). Daily return of a strategy = sum of pnl_pct of its trades closed that UTC day, ZERO on days it traded nothing
(from its first closed trade in the window to today). A strategy with fewer than MIN_TRADES closed trades in a window is 'n/a' for
every pair; a pair with fewer than the minimum shared days is 'n/a'. Pairs above 0.7 are "the same bet" (risk_v3.same_bet_pairs).
The wallet uses ``same_bet_clusters()`` (fail-soft: any problem -> no clusters -> no extra restriction)."""
import threading
import time
from datetime import datetime, timedelta, timezone

from paper_trading import risk_v3

WINDOWS = (30, 90)
MIN_OVERLAP = {30: 15, 90: 20}
MIN_TRADES = 5
THRESHOLD = 0.7
_CACHE_TTL_S = 600
_cache = {"t": 0.0, "v": None}
_lock = threading.Lock()


def _fetch_closed(conn, since_ms):
    cur = conn.execute("SELECT strategy_id, strategy_name, exit_time, pnl_pct FROM paper_positions "
                       "WHERE status != 'open' AND exit_time IS NOT NULL AND pnl_pct IS NOT NULL AND strategy_id IS NOT NULL AND exit_time >= ?",
                       (int(since_ms),))
    return [tuple(r) for r in cur.fetchall()]


def daily_returns(rows, days, now=None):
    """rows: (strategy_id, name, exit_time_ms, pnl_pct) -> {strategy_id: {iso_date: return_pct}} zero-filled; strategies with
    < MIN_TRADES trades in the window are left out (they become 'n/a')."""
    now = now or datetime.now(timezone.utc)
    start = (now - timedelta(days=days)).date()
    today = now.date()
    per = {}
    for sid, _name, ex, pct in rows:
        try:
            d = datetime.fromtimestamp(float(ex) / 1000.0, timezone.utc).date()
            v = float(pct)
        except Exception:
            continue
        if d < start or d > today:
            continue
        per.setdefault(str(sid), {}).setdefault(d, []).append(v)
    out = {}
    for sid, by_day in per.items():
        if sum(len(v) for v in by_day.values()) < MIN_TRADES:
            continue
        d = min(by_day)
        series = {}
        while d <= today:
            series[d.isoformat()] = sum(by_day.get(d, []))
            d += timedelta(days=1)
        out[sid] = series
    return out


def build_from_rows(rows, now=None):
    now = now or datetime.now(timezone.utc)
    names = {}
    for sid, name, _e, _p in rows:
        if name:
            names[str(sid)] = name
    ids = sorted({str(r[0]) for r in rows})
    result = {}
    for w in WINDOWS:
        dr = daily_returns(rows, w, now)
        m = risk_v3.strategy_corr(dr, min_overlap_days=MIN_OVERLAP[w])
        full = {a: {b: (m.get(a, {}).get(b, risk_v3.NA)) for b in ids} for a in ids}
        for a in ids:
            if a not in m:
                full[a][a] = risk_v3.NA
            for b in ids:
                if a != b and (a not in m or b not in m):
                    full[a][b] = risk_v3.NA
        pairs = risk_v3.same_bet_pairs(full, THRESHOLD)
        result[str(w)] = {"min_overlap_days": MIN_OVERLAP[w], "matrix": full,
                          "same_bet": [{"a": a, "b": b, "corr": round(c, 3)} for a, b, c in pairs]}
    return {"threshold": THRESHOLD, "min_trades": MIN_TRADES, "strategies": [{"id": i, "name": names.get(i, i)} for i in ids],
            "windows": result, "generated_at": now.isoformat()}


def compute(now=None):
    from data_engine import storage
    now = now or datetime.now(timezone.utc)
    since = int((now - timedelta(days=max(WINDOWS))).timestamp() * 1000)
    with storage.get_conn() as conn:
        rows = _fetch_closed(conn, since)
    return build_from_rows(rows, now)


def cached(force=False):
    with _lock:
        if not force and _cache["v"] is not None and time.time() - _cache["t"] < _CACHE_TTL_S:
            return _cache["v"]
    v = compute()
    with _lock:
        _cache["v"], _cache["t"] = v, time.time()
    return v


def reset_cache():
    with _lock:
        _cache["v"], _cache["t"] = None, 0.0


def same_bet_clusters(report=None):
    """List of sets of strategy ids that are the same bet in EITHER window (stricter). Fail-soft: [] on any problem."""
    try:
        rep = report if report is not None else cached()
        merged = {}
        for w in rep["windows"].values():
            for a, row in w["matrix"].items():
                for b, v in row.items():
                    if a != b and isinstance(v, (int, float)):
                        merged.setdefault(a, {})[b] = max(v, merged.get(a, {}).get(b, -2.0))
        return [c for c in risk_v3.clusters(merged, THRESHOLD) if len(c) > 1]
    except Exception:
        return []
