"""P13 Part A: S-A-vt SHADOW TRACKER. RECORD ONLY: no wallet, no order, no MAIN access.
Every UTC day (after 00:02) it computes the frozen P12 target weights from CLOSED daily candles and applies them at that day's OPEN to six
virtual accounts (S-A-vt, S-A, BTC buy-and-hold x $100 and $1,000) with realistic constraints (Binance lot sizes, $5 min notional,
5% rebalance band, 0.10% fee + 0.05% slippage per side). The strategy code is research/p12/strategies.py (frozen, unchanged).
Kill switch: env SINDHU_P13_SHADOW_OFF=1. Nothing here can place a trade or touch a wallet."""
import json
import math
import os
import threading
import time
from datetime import datetime, timezone

STEP = {"BTC": 1e-5, "ETH": 1e-4}      # LOT_SIZE stepSize (VERIFIED against exchangeInfo 2026-11-18)
MIN_NOTIONAL = 5.0                      # NOTIONAL filter minNotional (VERIFIED)
FEE, SLIP, BAND = 0.0010, 0.0005, 0.05
CAPITALS = (100, 1000)
STRATS = ("SAVT", "SA", "BTCBH")
FROZEN = {"id": "P12-SA-vt", "hash": "f32140099158c1b3", "lookback": 60, "vol_target": 0.40}
_lock = threading.Lock()


def _now():
    return datetime.now(timezone.utc)


def _conn():
    from data_engine import storage
    return storage.get_conn()


def ensure():
    with _conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS p13_shadow (day TEXT, key TEXT, payload TEXT)")


def keys():
    return [f"{s}:{c}" for s in STRATS for c in CAPITALS]


def last_state(key):
    with _conn() as c:
        r = c.execute("SELECT payload FROM p13_shadow WHERE key=? ORDER BY day DESC LIMIT 1", (key,)).fetchone()
    return json.loads(r[0]) if r else None


def has_day(day):
    with _conn() as c:
        n = c.execute("SELECT COUNT(*) FROM p13_shadow WHERE day=?", (day,)).fetchone()[0]
    return n >= len(keys())


def _floor(q, step):
    return math.floor(q / step + 1e-9) * step


def execute(state, prices, target):
    """Pure paper execution at the open. state={cash,qty{BTC,ETH},fees,traded}; target = weights per asset. Returns (state, trades)."""
    st = json.loads(json.dumps(state))
    equity = st["cash"] + sum(st["qty"][a] * prices[a] for a in st["qty"])
    trades = []
    # sells first
    for a in st["qty"]:
        t = float(target.get(a, 0.0)); q = st["qty"][a]; px = prices[a]
        if q <= 0:
            continue
        cur_w = q * px / equity if equity > 0 else 0
        sell_q = None
        if t <= 0:
            sell_q = _floor(q, STEP[a])
        elif cur_w - t >= BAND:
            sell_q = _floor((cur_w - t) * equity / px, STEP[a])
        if sell_q and sell_q * px >= MIN_NOTIONAL:
            fill = px * (1 - SLIP); gross = sell_q * fill; fee = gross * FEE
            st["cash"] += gross - fee; st["qty"][a] = round(q - sell_q, 8); st["fees"] += fee + sell_q * px * SLIP; st["traded"] += gross
            trades.append({"asset": a, "side": "sell", "qty": sell_q, "price": fill, "fee": fee})
    equity = st["cash"] + sum(st["qty"][a] * prices[a] for a in st["qty"])
    for a in st["qty"]:
        t = float(target.get(a, 0.0)); q = st["qty"][a]; px = prices[a]
        if t <= 0:
            continue
        cur_w = q * px / equity if equity > 0 else 0
        if q > 0 and t - cur_w < BAND:
            continue
        fill = px * (1 + SLIP)
        want = (t - cur_w) * equity
        buy_q = _floor(min(want, st["cash"] / (1 + FEE)) / fill, STEP[a])
        if buy_q * fill >= MIN_NOTIONAL:
            gross = buy_q * fill; fee = gross * FEE
            st["cash"] -= gross + fee; st["qty"][a] = round(q + buy_q, 8); st["fees"] += fee + buy_q * px * SLIP; st["traded"] += gross
            trades.append({"asset": a, "side": "buy", "qty": buy_q, "price": fill, "fee": fee})
    return st, trades


def fetch_closes():
    """-> (closes DataFrame of CLOSED UTC days for BTC,ETH, today_open dict, today str) or None when data is unavailable."""
    import pandas as pd
    from data_engine import binance_public as binance_client   # US-safe Binance spot host (Render is in Oregon; api.binance.com answers 451)
    now = _now(); now_ms = int(now.timestamp() * 1000)
    cl, opens = {}, {}
    for a in ("BTC", "ETH"):
        rows = binance_client.get_klines(a + "USDT", "1d", limit=400)
        if not rows or len(rows) < 250:
            return None
        s = {}
        for r in rows:
            if int(r[6]) < now_ms:
                s[pd.Timestamp(int(r[0]), unit="ms")] = float(r[4])
            else:
                opens[a] = float(r[1])
        cl[a] = pd.Series(s)
    if len(opens) < 2:
        return None
    return pd.DataFrame(cl), opens, now.strftime("%Y-%m-%d")


def target_weights(closes):
    """Frozen P12 code, last decision row (close of the last closed day)."""
    from research.p12 import strategies as S
    P = {"close": closes}
    wv, _ = S.s_a(P, FROZEN["lookback"], vt=True)
    wp, _ = S.s_a(P, FROZEN["lookback"], vt=False)
    last = closes.index[-1]
    return {"SAVT": {a: float(wv.at[last, a]) for a in ("BTC", "ETH")}, "SA": {a: float(wp.at[last, a]) for a in ("BTC", "ETH")}, "BTCBH": {"BTC": 1.0, "ETH": 0.0}}, last


def run_daily(now=None, fetch=None):
    """Idempotent: one record per account per UTC day. Returns a status dict."""
    if os.environ.get("SINDHU_P13_SHADOW_OFF") == "1":
        return {"status": "off"}
    now = now or _now()
    with _lock:
        ensure()
        day = now.strftime("%Y-%m-%d")
        if now.hour == 0 and now.minute < 2:
            return {"status": "too_early"}
        if has_day(day):
            return {"status": "done", "day": day}
        data = (fetch or fetch_closes)()
        if not data:
            return {"status": "no_data"}
        closes, opens, today = data
        if today != day or str(closes.index[-1].date()) != (now - __import__("datetime").timedelta(days=1)).strftime("%Y-%m-%d"):
            return {"status": "stale_data"}
        tw, last = target_weights(closes)
        with _conn() as c:
            for key in keys():
                strat, cap = key.split(":")
                st = last_state(key)
                prev_day = None
                if st is None:
                    st = {"cash": float(cap), "qty": {"BTC": 0.0, "ETH": 0.0}, "fees": 0.0, "traded": 0.0, "start": day, "start_cap": float(cap)}
                new, trades = execute(st, opens, tw[strat])
                eq = new["cash"] + sum(new["qty"][a] * opens[a] for a in new["qty"])
                rec = dict(new, equity=eq, prices=opens, target=tw[strat], trades=trades, decided_on=str(last.date()), start=st.get("start", day), start_cap=st.get("start_cap", float(cap)))
                c.execute("INSERT INTO p13_shadow (day, key, payload) VALUES (?,?,?)", (day, key, json.dumps(rec)))
    return {"status": "recorded", "day": day}


def history(limit=800):
    ensure()
    with _conn() as c:
        rows = c.execute("SELECT day, key, payload FROM p13_shadow ORDER BY day ASC LIMIT ?", (limit * len(keys()),)).fetchall()
    out = {}
    for day, key, pl in rows:
        d = json.loads(pl)
        out.setdefault(key, []).append({"day": day, "equity": round(d["equity"], 4), "cash": round(d["cash"], 4), "qty": d["qty"], "target": d["target"], "fees": round(d["fees"], 4), "traded": round(d["traded"], 2), "n_trades": len(d.get("trades", []))})
    return out


def _loop():
    time.sleep(90)
    while True:
        try:            # Mobile P1 A4 (scheduling only): fill missed days first, oldest first, with this same run_daily()
            from paper_trading import m1_watch
            m1_watch.backfill_missing()
        except Exception:
            pass
        try:
            run_daily()
        except Exception:
            pass
        time.sleep(1800)


_started = [False]


def start_thread():
    if _started[0] or os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("SINDHU_P13_SHADOW_OFF") == "1":
        return
    _started[0] = True
    threading.Thread(target=_loop, daemon=True, name="p13-shadow").start()
