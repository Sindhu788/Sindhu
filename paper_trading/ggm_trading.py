"""GGM Phase 2 trading features T1-T10 (read side, PAPER ONLY). Nothing here writes MAIN tables or the S-A-vt tracker.

T1 paper-vs-live framework (flag OFF)      T2 execution quality monitor       T3 shadow "if real" costs
T4 trade replay data                       T5 strategy leaderboard            T6 risk-of-ruin Monte Carlo
T7 position size calculator                T8 BTC buy-and-hold + monthly DCA  T9 monthly heatmap + streaks
T10 S-A-vt Telegram alert (reads the tracker rows, never writes them)"""
import json
import random
from datetime import datetime, timedelta, timezone

from paper_trading.ggm import (FEE_SIDE_PCT, FEW, FEW_HI, SLIP_SIDE_PCT, _G, _rows, _ts, btc_daily, flag, lab_trades, main_trades, now_utc,
                               stats)


# ------------------------------------------------------------------ T8 benchmarks
def benchmarks(start, end, start_cap, closes=None):
    """BTC bought at once, and the same money put into BTC in equal monthly parts (first day of each month; the rest waits in cash).
    After 0.10 % fee + 0.05 % slippage per buy."""
    closes = btc_daily() if closes is None else closes
    if not closes or not start_cap:
        return {"available": False, "bh": [], "dca": []}
    days = [d for d in sorted(closes) if start.strftime("%Y-%m-%d") <= d <= end.strftime("%Y-%m-%d")]
    if len(days) < 2:
        return {"available": False, "bh": [], "dca": []}
    cost = (FEE_SIDE_PCT + SLIP_SIDE_PCT) / 100
    qty_bh = start_cap * (1 - cost) / closes[days[0]]
    months = sorted({d[:7] for d in days})
    part = start_cap / len(months)
    cash, qty = float(start_cap), 0.0
    bh, dca, bought = [], [], set()
    for d in days:
        if d[:7] not in bought:
            bought.add(d[:7])
            spend = min(part, cash)
            qty += spend * (1 - cost) / closes[d]
            cash -= spend
        bh.append({"t": d, "equity": round(qty_bh * closes[d], 4)})
        dca.append({"t": d, "equity": round(cash + qty * closes[d], 4)})
    return {"available": True, "bh": bh, "dca": dca, "note": "BTC buy-and-hold and monthly DCA, after 0.10 % fee + 0.05 % slippage per buy"}


# ------------------------------------------------------------------ T9 heatmap + streaks
def monthly(trades, start_cap):
    by, eq = {}, float(start_cap or 100.0)
    for t in sorted(trades, key=lambda t: str(t.get("closed_at") or "")):
        m = str(t.get("closed_at") or "")[:7]
        if not m:
            continue
        b = by.setdefault(m, {"start": eq, "pnl": 0.0, "trades": 0})
        b["pnl"] += float(t.get("pnl") or 0)
        b["trades"] += 1
        eq += float(t.get("pnl") or 0)
    return {m: {"ret_pct": round(v["pnl"] / v["start"] * 100, 3) if v["start"] else None, "pnl": round(v["pnl"], 4), "trades": v["trades"],
                "few": v["trades"] < FEW} for m, v in by.items()}


def streaks(trades):
    cur = best_w = best_l = 0
    last = None
    for t in sorted(trades, key=lambda t: str(t.get("closed_at") or "")):
        win = float(t.get("pnl") or 0) > 0
        cur = cur + 1 if last is win else 1
        last = win
        if win:
            best_w = max(best_w, cur)
        else:
            best_l = max(best_l, cur)
    return {"current": 0 if last is None else (cur if last else -cur), "longest_win": best_w, "longest_loss": best_l}


def forward_monthly():
    """S-A-vt tracker: month return = month-end equity vs the previous month-end (first month: vs start capital)."""
    try:
        rows = _rows("SELECT day, payload FROM p13_shadow WHERE key = 'SAVT:1000' ORDER BY day")
    except Exception:
        return {}
    ends, start = {}, None
    for r in rows:
        try:
            p = json.loads(r["payload"])
        except Exception:
            continue
        if start is None:
            start = float(p.get("start_cap") or 1000.0)
        ends[r["day"][:7]] = float(p.get("equity") or 0)
    out, prev = {}, start
    for m in sorted(ends):
        out[m] = {"ret_pct": round((ends[m] / prev - 1) * 100, 3) if prev else None, "trades": None, "few": True}
        prev = ends[m]
    return out


def _lab_starts():
    starts, names = {}, {}
    try:
        from paper_trading import lab_buckets as LB, multi_wallet as MW
        for wid, n, _r in LB.WALLETS:
            starts[wid], names[wid] = LB.START_CASH, f"{wid} · {n}"
        for w in MW.list_wallets():
            if w["wtype"] == "LAB":
                starts[w["id"]], names[w["id"]] = float(w["start_balance"] or 0), w["name"]
    except Exception:
        pass
    return starts, names


def heatmap():
    mt, epoch = main_trades()
    out = [{"id": "MAIN_WALLET", "label": f"MAIN (epoch {epoch})", "months": monthly(mt, 100.0), "streaks": streaks(mt), "trades": len(mt)}]
    starts, names = _lab_starts()
    lt = lab_trades()
    for wid in sorted(starts):
        tr = [t for t in lt if t["wallet_id"] == wid]
        out.append({"id": wid, "label": names.get(wid, wid), "months": monthly(tr, starts[wid]), "streaks": streaks(tr), "trades": len(tr)})
    out.append({"id": "SAVT", "label": "Forward test (S-A-vt)", "months": forward_monthly(), "streaks": None, "trades": None})
    return {"rows": out, "after_fees": True, "few_hi": FEW_HI, "paper_only": True}


# ------------------------------------------------------------------ T5 leaderboard
def leaderboard(now=None):
    now = now or now_utc()
    sources = [("MAIN", main_trades()[0]), ("LAB", lab_trades())]
    out = {}
    for days in (7, 30, 90):
        a = now - timedelta(days=days)
        rows = []
        for src, trades in sources:
            by = {}
            for t in trades:
                c = _ts(t.get("closed_at"))
                if c is None or c < a:
                    continue
                by.setdefault(t.get("strategy_id") or "?", []).append(t)
            for sid, tr in by.items():
                rows.append({"source": src, "strategy_id": sid, **stats(tr, 100.0)})
        rows.sort(key=lambda r: (r["few"], -(r["net_pnl"] or 0)))
        out[f"{days}d"] = rows
    names = {}
    try:
        from paper_trading import strategy_switch as S
        names = {k: (v.get("name") or k) for k, v in S._all_ids().items()}
    except Exception:
        pass
    return {"windows": out, "names": names, "after_fees": True, "few_hi": FEW_HI,
            "note": "Leaderboard = what happened in paper trading. It is NOT a recommendation and changes nothing in MAIN."}


# ------------------------------------------------------------------ T6 risk of ruin, T7 position size
def risk_of_ruin(r_multiples=None, win_pct=None, avg_win_r=None, avg_loss_r=1.0, risk_pct=1.0, n_trades=200, paths=2000, seed=11):
    """Each trade risks risk_pct % of CURRENT equity; outcomes are drawn from r_multiples (bootstrap) or from win % / average R."""
    rnd = random.Random(seed)
    risk = max(0.01, min(float(risk_pct), 10.0)) / 100
    n_trades, paths = max(10, min(int(n_trades), 2000)), max(100, min(int(paths), 5000))
    if r_multiples:
        rm = [float(x) for x in r_multiples]

        def draw():
            return rnd.choice(rm)
    else:
        wp = max(0.0, min(float(win_pct or 0), 100.0)) / 100
        aw, al = float(avg_win_r or 0), abs(float(avg_loss_r or 1))

        def draw():
            return aw if rnd.random() < wp else -al
    dd50 = 0
    finals, mdds = [], []
    for _ in range(paths):
        eq = peak = 1.0
        mdd = 0.0
        for _ in range(n_trades):
            eq *= max(0.0, 1 + risk * draw())
            peak = max(peak, eq)
            mdd = min(mdd, eq / peak - 1)
            if eq <= 0:
                break
        dd50 += mdd <= -0.5
        finals.append(eq)
        mdds.append(mdd)
    finals.sort()
    mdds.sort()

    def q(a, p):
        return a[min(len(a) - 1, int(p * len(a)))]
    return {"p_dd50_pct": round(100 * dd50 / paths, 2), "median_final_x": round(q(finals, 0.5), 4), "p5_final_x": round(q(finals, 0.05), 4),
            "median_max_dd_pct": round(100 * q(mdds, 0.5), 2), "worst5_max_dd_pct": round(100 * q(mdds, 0.05), 2), "paths": paths,
            "n_trades": n_trades, "risk_pct": round(risk * 100, 4), "source": "bootstrap of paper trades" if r_multiples else "win % + average R",
            "note": "Simulation of past-like trades. Not a forecast, not advice."}


def r_multiples_of(strategy_id):
    out = []
    for t in lab_trades() + main_trades()[0]:
        if t.get("strategy_id") != strategy_id:
            continue
        ep, q = float(t.get("entry_price") or 0), float(t.get("qty") or 0)
        risk = abs(ep * q) * 0.02 if ep and q else None          # stored trades keep no stop: assume the stop was 2 % away (stated in the UI)
        if risk:
            out.append(float(t.get("pnl") or 0) / risk)
    return out


def position_size(account, risk_pct, entry, stop):
    """Spot only, no leverage: qty = (account x risk %) / |entry - stop|, capped so notional <= account."""
    account, risk_pct, entry, stop = float(account), float(risk_pct), float(entry), float(stop)
    if account <= 0 or entry <= 0 or stop <= 0:
        raise ValueError("account, entry and stop must be > 0")
    if not (0 < risk_pct <= 2.0):
        raise ValueError("risk % must be > 0 and at most 2")
    dist = abs(entry - stop)
    if dist == 0:
        raise ValueError("stop must differ from entry")
    qty = account * risk_pct / 100 / dist
    capped = qty * entry > account
    if capped:
        qty = account / entry
    costs = qty * entry * (FEE_SIDE_PCT + SLIP_SIDE_PCT) / 100 * 2
    return {"qty": round(qty, 8), "notional": round(qty * entry, 4), "risk_usd": round(qty * dist, 4), "stop_distance_pct": round(dist / entry * 100, 4),
            "capped_by_account": capped, "round_trip_costs": round(costs, 4), "spot_only": True, "leverage": 1}


# ------------------------------------------------------------------ T2 execution quality, T3 shadow "if real"
def _research_entries(ids):
    out = {}
    ids = [i for i in ids if i]
    try:
        for i in range(0, len(ids), 200):
            chunk = ids[i:i + 200]
            for r in _rows("SELECT id, entry_price, exit_price FROM paper_positions WHERE id IN (" + ",".join("?" * len(chunk)) + ")", tuple(chunk)):
                out[str(r["id"])] = r
    except Exception:
        pass
    return out


def execution_quality(limit=200, tolerance_pp=0.02):
    """Modelled vs observed per LAB research-group fill: slippage = fill vs the research entry price, fee = fee_entry / notional.
    Model 0.05 % slippage + 0.10 % fee per side. Alert when the average deviation of the last 20 fills > tolerance (percentage points)."""
    try:
        tr = _rows("SELECT id, wallet_id, research_position_id, symbol, side, entry_price, notional, fee_entry, closed_at FROM lab_trades "
                   "ORDER BY closed_at DESC LIMIT ?", (int(limit),))
    except Exception:
        tr = []
    ref = _research_entries([str(t.get("research_position_id") or "") for t in tr])
    rows = []
    for t in tr:
        r = ref.get(str(t.get("research_position_id")))
        if not r or not r.get("entry_price") or not t.get("notional"):
            continue
        sgn = -1.0 if str(t.get("side")).lower() in ("short", "sell") else 1.0
        slip = sgn * (float(t["entry_price"]) / float(r["entry_price"]) - 1) * 100
        fee = float(t["fee_entry"] or 0) / float(t["notional"]) * 100
        rows.append({"id": t["id"], "wallet_id": t["wallet_id"], "symbol": t["symbol"], "closed_at": t["closed_at"], "slippage_obs_pct": round(slip, 4),
                     "slippage_model_pct": SLIP_SIDE_PCT, "fee_obs_pct": round(fee, 4), "fee_model_pct": FEE_SIDE_PCT,
                     "deviation_pp": round(abs(slip - SLIP_SIDE_PCT) + abs(fee - FEE_SIDE_PCT), 4)})
    last = rows[:20]
    avg = round(sum(r["deviation_pp"] for r in last) / len(last), 4) if last else None
    return {"rows": rows, "avg_deviation_pp_last20": avg, "alert": bool(avg is not None and avg > tolerance_pp), "tolerance_pp": tolerance_pp,
            "note": "Paper fills only. A deviation means the paper cost model drifted from its own rule."}


def execution_check(send=None):
    """Hourly from the watch tick: one Telegram alert per day when the deviation alert is on."""
    if not flag("t2_exec_quality"):
        return None
    q = execution_quality()
    if not q["alert"]:
        return q
    G = _G()
    day = now_utc().strftime("%Y-%m-%d")
    if not G.state_get("ggm_exec_alert:" + day):
        G.state_set("ggm_exec_alert:" + day, {"avg": q["avg_deviation_pp_last20"]})
        G._send(G.plain_alert(f"LAB paper fills differ from the cost model by {q['avg_deviation_pp_last20']} percentage points (last 20).",
                              "Nothing changes automatically. MAIN is not affected.", "Owner: Alerts page > Execution quality dekh lo."), send)
    return q


def shadow_real(limit=200):
    """T3: for every closed LAB paper trade, what a REAL fill would likely have cost (research/execution.cost_per_side, never below 0.15 % per
    side). Unknown coin liquidity -> the conservative illiquid + volatile bucket. Read-only, computed on demand."""
    try:
        from research import execution as X
    except Exception:
        X = None
    out = []
    for t in sorted(lab_trades(), key=lambda t: str(t.get("closed_at") or ""), reverse=True)[:int(limit)]:
        n_in = float(t.get("notional") or 0)
        n_out = float(t.get("qty") or 0) * float(t.get("exit_price") or 0)
        gross = float(t.get("pnl") or 0) + float(t.get("fee_entry") or 0) + float(t.get("fee_exit") or 0)
        side = X.cost_per_side(n_in, 2e6, 0.06) if X else 0.0015
        real_cost = side * (n_in + n_out)
        out.append({"id": t["id"], "wallet_id": t["wallet_id"], "symbol": t["symbol"], "closed_at": t["closed_at"], "paper_pnl": round(float(t.get("pnl") or 0), 6),
                    "real_cost_per_side_pct": round(side * 100, 4), "real_costs": round(real_cost, 6), "if_real_pnl": round(gross - real_cost, 6),
                    "expected_entry_fill": round(float(t.get("entry_price") or 0) * (1 + side), 8)})
    return {"rows": out, "paper_total": round(sum(r["paper_pnl"] for r in out), 4), "if_real_total": round(sum(r["if_real_pnl"] for r in out), 4),
            "assumption": "illiquid + volatile bucket (ADV 2 M USD, daily vol 6 %) when liquidity is unknown: conservative",
            "note": "Shadow only: no real order exists. Shows how much worse real fills would likely be."}


# ------------------------------------------------------------------ T1 paper-vs-live (framework, flag OFF)
def paper_vs_live():
    return {"enabled": flag("t1_paper_vs_live"), "status": "no live account", "mode": "demo", "rows": [],
            "note": "SINDHU is paper only. This would compare a FUTURE live account with paper; until real money exists there is nothing to compare."}


# ------------------------------------------------------------------ T4 trade replay
REPLAY_FETCH_S = 10
def find_trade(trade_id):
    tid = str(trade_id or "")
    for q, src in (("SELECT * FROM lab_trades WHERE id = ?", "LAB"), ("SELECT * FROM lab_positions WHERE id = ?", "LAB custom"),
                   ("SELECT * FROM wallet_positions WHERE id = ?", "MAIN")):
        try:
            r = _rows(q, (tid,))
        except Exception:
            r = []
        if r:
            return dict(r[0], source=src)
    return None


def replay(trade_id, fetch=None):
    t = find_trade(trade_id)
    if not t:
        raise KeyError(trade_id)
    o, c = _ts(t.get("opened_at")), _ts(t.get("closed_at")) or now_utc()
    tf = t.get("timeframe") or "1h"
    tf = tf if tf in ("5m", "15m", "1h", "4h", "1d") else "1h"
    span = max((c - o) if o else timedelta(hours=6), timedelta(hours=2))
    a, b = (o or c) - span, c + span
    candles = []
    reason = t.get("close_reason")
    entry_reason = None
    try:
        rp = _rows("SELECT entry_reason, stop_loss, take_profit FROM paper_positions WHERE id = ?", (str(t.get("research_position_id") or ""),))
        if rp:
            entry_reason = rp[0].get("entry_reason")
            t.setdefault("stop_loss", rp[0].get("stop_loss"))
            t.setdefault("take_profit", rp[0].get("take_profit"))
    except Exception:
        pass
    try:
        if fetch is not None:
            candles = fetch(t["symbol"], tf, a, b)
        else:
            import concurrent.futures as cf
            from data_engine.live_candles import get_ohlcv_live

            def load():
                df = get_ohlcv_live("okx", t["symbol"], tf, int(a.timestamp() * 1000), int(b.timestamp() * 1000))
                return [{"t": i.isoformat(), "o": float(r["open"]), "h": float(r["high"]), "l": float(r["low"]), "c": float(r["close"])}
                        for i, r in df.iterrows()] if df is not None else []
            ex = cf.ThreadPoolExecutor(max_workers=1)
            try:
                candles = ex.submit(load).result(timeout=REPLAY_FETCH_S)      # a slow / blocked exchange never hangs the page
            finally:
                ex.shutdown(wait=False)
    except Exception:
        candles = []
    return {"id": t["id"], "source": t["source"], "wallet_id": t.get("wallet_id"), "symbol": t.get("symbol"), "timeframe": tf, "side": t.get("side") or "long",
            "strategy_id": t.get("strategy_id"), "entry_price": t.get("entry_price"), "exit_price": t.get("exit_price"), "opened_at": t.get("opened_at"),
            "closed_at": t.get("closed_at"), "stop_loss": t.get("stop_loss"), "take_profit": t.get("take_profit"), "pnl": t.get("pnl"),
            "entry_reason": entry_reason, "exit_reason": reason, "candles": candles[-400:], "candles_available": bool(candles),
            "note": "Paper trade. Candles: public exchange data (OKX)."}


# ------------------------------------------------------------------ T10 S-A-vt alert (tracker read-only)
def savt_change():
    try:
        rows = _rows("SELECT day, payload FROM p13_shadow WHERE key = 'SAVT:1000' ORDER BY day DESC LIMIT 2")
    except Exception:
        return None
    if len(rows) < 2:
        return None
    cur, prev = json.loads(rows[0]["payload"]), json.loads(rows[1]["payload"])
    ct, pt = cur.get("target") or {}, prev.get("target") or {}

    def held(t):
        return {k for k, v in (t or {}).items() if v}
    opened, closed = sorted(held(ct) - held(pt)), sorted(held(pt) - held(ct))
    changed = sorted(k for k in held(ct) & held(pt) if abs(float(ct[k]) - float(pt[k])) > 1e-6)
    parts = []
    if opened:
        parts.append("khola: " + ", ".join(f"{k} {round(100 * float(ct[k]))}%" for k in opened))
    if closed:
        parts.append("band kiya: " + ", ".join(closed))
    if changed:
        parts.append("hissa badla: " + ", ".join(f"{k} {round(100 * float(pt[k]))}% -> {round(100 * float(ct[k]))}%" for k in changed))
    if not parts:
        return None
    state = "cash mein" if not held(ct) else "invested"
    return {"day": rows[0]["day"], "opened": opened, "closed": closed, "changed": changed,
            "text": f"S-A-vt forward test ({rows[0]['day']}): " + "; ".join(parts) + f". Ab: {state}, equity {float(cur.get('equity') or 0):.2f} USD (paper).",
            "why": "Wajah: weekly rebalance / volatility target (S-A-vt: sabse mazboot 2 coins, 60 din momentum, 40 % volatility target, BTC trend filter)."}


def savt_alert(send=None):
    if not flag("t10_savt_alert"):
        return None
    ch = savt_change()
    if not ch:
        return None
    G = _G()
    key = "ggm_savt_alert:" + ch["day"]
    if G.state_get(key):
        return None
    G.state_set(key, {"sent": True, "at": now_utc().isoformat()})
    G._send(ch["text"] + "\n" + ch["why"] + "\nPaper only - koi asli order nahi.", send)
    return ch
