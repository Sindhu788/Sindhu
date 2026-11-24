"""GGM (Grand Grand Master) read side: scorecard, edge status, performance strip, benchmarks, leaderboard, heatmap, risk of ruin,
position sizer, execution quality, shadow "if real" log, paper-vs-live framework. PAPER ONLY.

Rules kept here:
  * MAIN, LAB and the forward test are ALWAYS separate rows; never one blended number.
  * Every money number is AFTER fees (the stored pnl already includes fee_entry + fee_exit; slippage is in the fill prices).
  * < 30 trades in a period -> warning "Data kam hai - nateeja bharosemand nahi".
  * Nothing here writes MAIN tables or the S-A-vt tracker (p13_shadow). Reads only.
BTC benchmark: public Kraken daily candles (XBTUSD), cached 6 h in grand_state; fail-soft (None when unavailable)."""
import json
import math
import os
import random
import time
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "docs", "backtests", "results")
FEW = 30
FEW_HI = "Data kam hai - nateeja bharosemand nahi"
FEW_EN = "Too little data - the result is not reliable"
KRAKEN_OHLC = "https://api.kraken.com/0/public/OHLC?pair=XBTUSD&interval=1440"
PERIODS = (("today", "Aaj"), ("yesterday", "Kal"), ("7d", "7 din"), ("15d", "15 din"), ("1m", "1 mahina"))
FEE_SIDE_PCT, SLIP_SIDE_PCT = 0.10, 0.05


def now_utc():
    return datetime.now(timezone.utc)


def _G():
    from paper_trading import grand_risk
    return grand_risk


def flag(name):
    return _G().flag(name)


def _rows(sql, params=()):
    return _G()._rows(sql, params)


def _ts(v):
    if v is None or v == "":
        return None
    if isinstance(v, datetime):
        return v if v.tzinfo else v.replace(tzinfo=timezone.utc)
    s = str(v).strip().replace("Z", "+00:00")
    if len(s) >= 19 and s[10] == " ":
        s = s[:10] + "T" + s[11:]
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        try:
            d = datetime.fromisoformat(s[:19])
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


# ------------------------------------------------------------------ R1 scorecard + R6 edge status
def scorecard():
    try:
        return json.load(open(os.path.join(RES, "ggm_scorecard.json"), encoding="utf-8"))
    except Exception:
        return {"error": "scorecard not generated", "library": [], "daily": [], "passing": 0, "total": 0}


def forward():
    try:
        return _G().forward_test()
    except Exception:
        return {"days_running": 0, "records": 0}


def lab_after_fees():
    """LAB (auto + custom) after fees: equity vs start cash, kept separate per kind."""
    out = {"auto": None, "custom": None}
    try:
        from paper_trading import lab_buckets as LB
        marks = LB._marks()
        eq = st = 0.0
        for wid in LB.WALLET_IDS:
            n = LB.wallet_numbers(wid, marks)
            eq += n["equity"]
            st += n["start_cash"]
        out["auto"] = {"equity": round(eq, 4), "start": st, "pnl": round(eq - st, 4), "pct": round((eq / st - 1) * 100, 3) if st else 0.0}
    except Exception:
        pass
    try:
        from paper_trading import multi_wallet as MW
        eq = st = 0.0
        for w in MW.list_wallets():
            if w["wtype"] != "LAB":
                continue
            eq += MW.equity(w["id"])
            st += float(w["start_balance"] or 0)
        out["custom"] = {"equity": round(eq, 4), "start": st, "pnl": round(eq - st, 4), "pct": round((eq / st - 1) * 100, 3) if st else None}
    except Exception:
        pass
    return out


def _last_scan_at():
    try:
        from paper_trading import home_explainer
        return home_explainer.last_scan_at()
    except Exception:
        return None


def edge_status():
    sc = scorecard()
    fw = forward()
    lab = lab_after_fees()
    total = int(sc.get("total") or 0)
    passing = int(sc.get("passing") or 0)
    auto = lab.get("auto") or {}
    return {"passing": passing, "total": total, "text_hi": f"Pass strategies: {passing}/{total}",
            "forward_day": fw.get("days_running"), "forward_days_total": 90, "forward_decision_date": fw.get("decision_date"),
            "forward_return_pct": fw.get("return_pct"), "forward_btc_pct": fw.get("btc_return_pct"),
            "lab_after_fees_pct": auto.get("pct"), "lab_after_fees_usd": auto.get("pnl"), "custom_lab": lab.get("custom"),
            "scorecard_generated": sc.get("generated_utc"), "paper_only": True,
            "last_scan_at": _last_scan_at(),
            "line": (f"Pass strategies: {passing}/{total} | Forward test: day {fw.get('days_running') or 0} | "
                     f"LAB (after fees): {'+' if (auto.get('pct') or 0) >= 0 else ''}{auto.get('pct') if auto.get('pct') is not None else '--'}%"),
            "note": "MAIN, LAB and the forward test are separate; this card never blends them."}


# ------------------------------------------------------------------ BTC benchmark (T8, P1)
def _cache_get(k):
    try:
        return _G().state_get(k)
    except Exception:
        return None


def _cache_set(k, v):
    try:
        _G().state_set(k, v)
    except Exception:
        pass


def btc_daily(fetch=None, max_age_s=6 * 3600):
    """{ 'YYYY-MM-DD': close } from Kraken public daily candles; cached; {} when unavailable."""
    c = _cache_get("ggm_btc_daily") or {}
    if c.get("at") and time.time() - float(c["at"]) < max_age_s and c.get("closes"):
        return c["closes"]
    try:
        if fetch is not None:
            j = fetch(KRAKEN_OHLC)
        else:
            with urllib.request.urlopen(urllib.request.Request(KRAKEN_OHLC, headers={"User-Agent": "sindhu-paper-research"}), timeout=15) as r:
                j = json.loads(r.read().decode())
        rows = (j.get("result") or {}).get("XXBTZUSD") or []
        closes = {datetime.fromtimestamp(int(x[0]), timezone.utc).strftime("%Y-%m-%d"): float(x[4]) for x in rows}
        if closes:
            _cache_set("ggm_btc_daily", {"at": time.time(), "closes": closes})
            return closes
    except Exception:
        pass
    return c.get("closes") or {}


def btc_return(start, end, closes=None):
    closes = btc_daily() if closes is None else closes
    if not closes:
        return None
    days = sorted(closes)
    s = max([d for d in days if d <= start.strftime("%Y-%m-%d")] or [None], key=lambda x: x or "")
    e = max([d for d in days if d <= end.strftime("%Y-%m-%d")] or [None], key=lambda x: x or "")
    if not s or not e or s == e:                       # same daily close at both ends: intraday BTC change is unknown, not 0
        return None
    return round((closes[e] / closes[s] - 1) * 100, 3)


# ------------------------------------------------------------------ trades of each row (closed, after fees)
def main_trades():
    """MAIN, current epoch only: wallet_id 'MAIN_WALLET' (older epochs were archived as 'MAIN_WALLET#E1' by design and are not counted)."""
    try:
        ep = _rows("SELECT v FROM wallet_state WHERE k = 'MAIN_WALLET:epoch'")
        epoch = str(ep[0]["v"]) if ep else None
        rows = _rows("SELECT id, symbol, strategy_id, pnl, notional, fee_entry, fee_exit, entry_price, exit_price, qty, opened_at, closed_at, close_reason "
                     "FROM wallet_positions WHERE status = 'closed' AND wallet_id = 'MAIN_WALLET'")
        return rows, epoch
    except Exception:
        return [], None


def lab_trades(wallet_id=None):
    out = []
    try:
        q = "SELECT id, wallet_id, symbol, strategy_id, pnl, notional, fee_entry, fee_exit, entry_price, exit_price, qty, side, opened_at, closed_at, close_reason FROM lab_trades"
        out += _rows(q + (" WHERE wallet_id = ?" if wallet_id else ""), (wallet_id,) if wallet_id else ())
    except Exception:
        pass
    try:
        q = ("SELECT id, wallet_id, symbol, strategy_id, pnl, notional, fee_entry, fee_exit, entry_price, exit_price, qty, side, opened_at, closed_at, close_reason "
             "FROM lab_positions WHERE status = 'closed'")
        out += _rows(q + (" AND wallet_id = ?" if wallet_id else ""), (wallet_id,) if wallet_id else ())
    except Exception:
        pass
    return out


def _windows(now):
    d0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
    w = {"today": (d0, now), "yesterday": (d0 - timedelta(days=1), d0), "7d": (now - timedelta(days=7), now),
         "15d": (now - timedelta(days=15), now), "1m": (now - timedelta(days=30), now)}
    return {k: (a, b, a - (b - a), a) for k, (a, b) in w.items()}


def stats(trades, start_equity=100.0):
    pnl = [float(t.get("pnl") or 0) for t in sorted(trades, key=lambda t: str(t.get("closed_at") or ""))]
    w, l = [x for x in pnl if x > 0], [x for x in pnl if x < 0]
    eq = peak = float(start_equity or 100.0)
    dd = 0.0
    for x in pnl:
        eq += x
        peak = max(peak, eq)
        dd = min(dd, (eq / peak - 1) * 100 if peak else 0.0)
    fees = sum(float(t.get("fee_entry") or 0) + float(t.get("fee_exit") or 0) for t in trades)
    n = len(pnl)
    return {"trades": n, "win_pct": round(100 * len(w) / n, 1) if n else None, "net_pnl": round(sum(pnl), 4), "fees": round(fees, 4),
            "rr": round((sum(w) / len(w)) / abs(sum(l) / len(l)), 3) if w and l else None,
            "pf": round(sum(w) / abs(sum(l)), 3) if l else None, "max_dd_pct": round(dd, 3), "few": n < FEW}


def _arrow(cur, prev):
    """up / down / flat / None (None = one side has no value, e.g. no trades in that period: no arrow is drawn)."""
    if cur is None or prev is None:
        return None
    return "up" if cur > prev else "down" if cur < prev else "flat"


def _in(t, a, b):
    c = _ts(t.get("closed_at"))
    return c is not None and a <= c < b + timedelta(microseconds=1)


def _period_rows(trades, start_equity, now, closes):
    out = {}
    for k, (a, b, pa, pb) in _windows(now).items():
        cur = [t for t in trades if _in(t, a, b)]
        prev = [t for t in trades if _in(t, pa, pb)]
        s, p = stats(cur, start_equity), stats(prev, start_equity)
        ret = s["net_pnl"] / start_equity * 100 if start_equity else None
        bt = btc_return(a, b, closes)
        out[k] = dict(s, ret_pct=None if ret is None else round(ret, 3), prev_net_pnl=p["net_pnl"], delta=round(s["net_pnl"] - p["net_pnl"], 4),
                      arrow="up" if s["net_pnl"] > p["net_pnl"] else "down" if s["net_pnl"] < p["net_pnl"] else "flat",
                      prev_win_pct=p["win_pct"], win_arrow=_arrow(s["win_pct"], p["win_pct"]), prev_rr=p["rr"], rr_arrow=_arrow(s["rr"], p["rr"]),
                      btc_pct=bt, vs_btc_pct=None if (bt is None or ret is None) else round(ret - bt, 3))
    return out


def _forward_periods(now, closes):
    out = {}
    try:
        rows = _rows("SELECT day, key, payload FROM p13_shadow WHERE key IN ('SAVT:1000', 'BTCBH:1000') ORDER BY day")
    except Exception:
        rows = []
    ser = {"SAVT:1000": {}, "BTCBH:1000": {}}
    trades = {}
    for r in rows:
        try:
            p = json.loads(r["payload"])
        except Exception:
            continue
        ser[r["key"]][r["day"]] = float(p.get("equity") or 0)
        if r["key"] == "SAVT:1000":
            trades[r["day"]] = len(p.get("trades") or [])

    def val(key, d):
        days = [x for x in sorted(ser[key]) if x <= d.strftime("%Y-%m-%d")]
        return ser[key][days[-1]] if days else None
    for k, (a, b, pa, pb) in _windows(now).items():
        e0, e1 = val("SAVT:1000", a), val("SAVT:1000", b)
        b0, b1 = val("BTCBH:1000", a), val("BTCBH:1000", b)
        p0 = val("SAVT:1000", pa)
        ret = round((e1 / e0 - 1) * 100, 3) if e0 and e1 else None
        prev = round((e0 / p0 - 1) * 100, 3) if p0 and e0 else None
        bh = round((b1 / b0 - 1) * 100, 3) if b0 and b1 else None
        n = sum(v for d, v in trades.items() if a.strftime("%Y-%m-%d") <= d <= b.strftime("%Y-%m-%d"))
        out[k] = {"trades": n, "ret_pct": ret, "prev_ret_pct": prev, "delta": None if ret is None or prev is None else round(ret - prev, 3),
                  "arrow": "flat" if ret is None or prev is None or ret == prev else ("up" if ret > prev else "down"),
                  "btc_pct": bh, "vs_btc_pct": None if ret is None or bh is None else round(ret - bh, 3), "few": True,
                  "basis": "equity of the 1000 USD tracker (allocation strategy: trades are rebalances)"}
    return out


def perf_strip(now=None, closes=None):
    """P1: rows MAIN, LAB (combined + per wallet), Forward test - never blended."""
    now = now or now_utc()
    closes = btc_daily() if closes is None else closes
    mt, epoch = main_trades()
    rows = [{"row": "MAIN", "label": f"MAIN (epoch {epoch})",
             "books": "MAIN_WALLET only (one virtual book, epoch %s)" % epoch, "periods": _period_rows(mt, 100.0, now, closes)}]
    lt = lab_trades()
    try:
        from paper_trading import lab_buckets as LB, multi_wallet as MW
        starts = {wid: LB.START_CASH for wid in LB.WALLET_IDS}
        for w in MW.list_wallets(include_archived=True):
            if w["wtype"] == "LAB":
                starts[w["id"]] = float(w["start_balance"] or 0)
    except Exception:
        starts = {}
    start_all = sum(starts.values()) or 500.0
    per = []
    for wid in sorted({t["wallet_id"] for t in lt} | set(starts)):
        per.append({"wallet_id": wid, "periods": _period_rows([t for t in lt if t["wallet_id"] == wid], starts.get(wid) or 100.0, now, closes)})
    rows.append({"row": "LAB", "label": "LAB (sab wallets, fees ke baad)",
                 "books": "LAB wallets only: " + (", ".join(sorted(starts)) or "none") + " (independent virtual books, shown one by one below; the row total is a sum of independent books, not one balance)",
                 "periods": _period_rows(lt, start_all, now, closes), "wallets": per})
    rows.append({"row": "FORWARD", "label": "Forward test (S-A-vt, 1000 USD paper)",
                 "books": "S-A-vt forward-test tracker only (its own 1000 USD paper book)", "periods": _forward_periods(now, closes)})
    return {"generated_utc": now.isoformat(), "periods": [{"id": k, "label": v} for k, v in PERIODS], "rows": rows, "few_threshold": FEW,
            "few_hi": FEW_HI, "few_en": FEW_EN, "after_fees": True, "btc_available": bool(closes), "paper_only": True}
