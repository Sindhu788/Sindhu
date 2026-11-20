"""Mobile P3 Part A: five LAB research wallets that group EXISTING strategies by their stored backtest results. PAPER ONLY.

Research only. These groups describe past backtests; they are not evidence of future edge. Nothing here can place an order, nothing here
writes a MAIN table (wallet_state, wallet_positions, wallet_journal, wallets, paper_*) or the S-A-vt forward-test tracker (p13_*).

Source rule (docs/LAB_WALLETS.md): table backtest_runs, stage = 'lockbox' (the out-of-sample run of the FROZEN config that carries the
recorded verdict); if a strategy has several lockbox rows, the most recent created_at wins. Columns: trades, win_pct, and payload ->
lockbox.metrics.net_r (net result in R after the engine cost model). Eligible: trades >= 50.
    LAB-1 win >= 50 | LAB-2 40 <= win < 50 | LAB-3 30 <= win < 40 | LAB-4 win < 30 | LAB-5 net_r > 0 (any win ratio; may overlap LAB-1..4)
Membership is a frozen snapshot: built once, never reshuffled. A bucket without eligible strategies is an EMPTY wallet.

Paper mechanics: every wallet starts with 100 USD split equally over its members (sub-allocations). Signals come only from the existing
research-position path (multi_wallet.on_offer / on_research_close hooks): when the research engine opens a position for a member strategy,
each active LAB wallet that holds it mirrors the position, sized with the strategy's own frozen risk_pct of that member's sub-allocation and
the strategy's own stop / target. Costs = MAIN's: fee 0.10 % per side + slippage 0.05 % per side. Every entry point is fail-soft.

Tables (own, prefix lab_; the older multi-wallet tables lab_positions / lab_journal are NOT used): lab_wallets, lab_wallet_members,
lab_wallet_positions (open), lab_trades (closed), lab_equity_snapshots, lab_control_state. Migration sql/lab_wallets_p3.sql,
rollback sql/lab_wallets_p3_rollback.sql."""
import glob
import json
import os
import threading
import uuid
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISCLAIMER = ("Research only. These groups describe past backtests; they are not evidence of future edge. "
              "Most tested strategies failed robustness checks.")
START_CASH = 100.0
FEE_PCT = 0.10            # per side, same as MAIN (limits_v5.MAIN_LOCKED)
SLIPPAGE_PCT = 0.05       # per side, same as MAIN
MIN_TRADES = 50
MIN_NOTIONAL_USD = 1.0
DEFAULT_RISK_PCT = 1.0
SNAPSHOT_EVERY_S = 3600
SOURCE_RULE = ("backtest_runs WHERE stage='lockbox' (frozen config, out-of-sample run that carries the verdict); newest created_at per "
               "strategy; trades, win_pct, payload.lockbox.metrics.net_r; eligible if trades >= 50")
WALLETS = (
    ("LAB-1", "High win rate", "win ratio >= 50 %"),
    ("LAB-2", "Mid win rate", "40 % <= win ratio < 50 %"),
    ("LAB-3", "Low-mid win rate", "30 % <= win ratio < 40 %"),
    ("LAB-4", "Low win rate", "win ratio < 30 %"),
    ("LAB-5", "Backtest profitable", "net result after costs > 0 (any win ratio)"),
)
WALLET_IDS = tuple(w[0] for w in WALLETS)
TABLES = ("lab_wallets", "lab_wallet_members", "lab_wallet_positions", "lab_trades", "lab_equity_snapshots", "lab_control_state")
_DDL = [
    "CREATE TABLE IF NOT EXISTS lab_wallets (id TEXT PRIMARY KEY, name TEXT, rule TEXT, start_cash DOUBLE PRECISION, snapshot_id TEXT, created_at TEXT)",
    "CREATE TABLE IF NOT EXISTS lab_wallet_members (wallet_id TEXT, strategy_id TEXT, strategy_name TEXT, config_hash TEXT, win_pct DOUBLE PRECISION, "
    "trades INTEGER, net_r DOUBLE PRECISION, expectancy_r DOUBLE PRECISION, profit_factor DOUBLE PRECISION, verdict TEXT, risk_pct DOUBLE PRECISION, sub_alloc DOUBLE PRECISION, cash DOUBLE PRECISION, "
    "snapshot_id TEXT, PRIMARY KEY (wallet_id, strategy_id))",
    "CREATE TABLE IF NOT EXISTS lab_wallet_positions (id TEXT PRIMARY KEY, wallet_id TEXT, strategy_id TEXT, research_position_id TEXT, "
    "symbol TEXT, timeframe TEXT, side TEXT, entry_price DOUBLE PRECISION, qty DOUBLE PRECISION, notional DOUBLE PRECISION, fee_entry DOUBLE PRECISION, stop_loss DOUBLE PRECISION, take_profit DOUBLE PRECISION, "
    "risk_usd DOUBLE PRECISION, opened_at TEXT)",
    "CREATE TABLE IF NOT EXISTS lab_trades (id TEXT PRIMARY KEY, wallet_id TEXT, strategy_id TEXT, research_position_id TEXT, symbol TEXT, "
    "timeframe TEXT, side TEXT, entry_price DOUBLE PRECISION, exit_price DOUBLE PRECISION, qty DOUBLE PRECISION, notional DOUBLE PRECISION, fee_entry DOUBLE PRECISION, fee_exit DOUBLE PRECISION, pnl DOUBLE PRECISION, "
    "opened_at TEXT, closed_at TEXT, close_reason TEXT)",
    "CREATE TABLE IF NOT EXISTS lab_equity_snapshots (wallet_id TEXT, at TEXT, equity DOUBLE PRECISION, cash DOUBLE PRECISION, open_positions INTEGER, "
    "PRIMARY KEY (wallet_id, at))",
    "CREATE TABLE IF NOT EXISTS lab_control_state (k TEXT PRIMARY KEY, v TEXT, updated_at TEXT)",
]
_lock = threading.RLock()
_ready = [None]


def now_iso(now=None):
    return (now or datetime.now(timezone.utc)).isoformat()


def _conn():
    from data_engine import storage
    return storage.get_conn()


def _ident():
    try:
        from data_engine import db_backend, storage
        return "pg" if db_backend.IS_POSTGRES else str(storage.DB_PATH)
    except Exception:
        return "?"


def ensure():
    if _ready[0] == _ident():
        return
    from data_engine import db_backend
    with _conn() as c:
        for q in _DDL:
            c.execute(q)
        if db_backend.IS_POSTGRES:                      # new tables keep the Data API lock-down: RLS on, no anon / authenticated rights
            for t in TABLES:
                c.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
                c.execute(f"REVOKE ALL ON {t} FROM anon, authenticated")
    _ready[0] = _ident()


def _rows(sql, params=()):
    ensure()
    with _conn() as c:
        cur = c.execute(sql, params)
        cols = [d[0] for d in cur.description] if cur.description else []
        return [dict(zip(cols, r)) for r in cur.fetchall()]


def _exec(sql, params=()):
    ensure()
    with _conn() as c:
        c.execute(sql, params)


def kv_get(k, default=None):
    r = _rows("SELECT v FROM lab_control_state WHERE k = ?", (k,))
    if not r:
        return default
    try:
        return json.loads(r[0]["v"])
    except Exception:
        return default


def kv_set(k, v):
    with _lock:
        _exec("DELETE FROM lab_control_state WHERE k = ?", (k,))
        _exec("INSERT INTO lab_control_state (k, v, updated_at) VALUES (?,?,?)", (k, json.dumps(v, default=str), now_iso()))


# ------------------------------------------------------------------ bucket rule (pure, tested at the exact boundaries)
def buckets_for(win_pct, net_r, trades):
    """-> list of wallet ids for one strategy ([] = not eligible). Boundaries: 50.00 -> LAB-1, 49.99 -> LAB-2, 40.00 -> LAB-2,
    39.99 -> LAB-3, 30.00 -> LAB-3, 29.99 -> LAB-4. LAB-5 when net_r > 0 (strictly)."""
    if trades is None or int(trades) < MIN_TRADES or win_pct is None:
        return []
    w = float(win_pct)
    out = ["LAB-1" if w >= 50 else "LAB-2" if w >= 40 else "LAB-3" if w >= 30 else "LAB-4"]
    if net_r is not None and float(net_r) > 0:
        out.append("LAB-5")
    return out


def ineligible_reason(trades, win_pct):
    if win_pct is None:
        return "no stored win ratio"
    if trades is None or int(trades) < MIN_TRADES:
        return f"only {int(trades or 0)} backtest trades (needs >= {MIN_TRADES})"
    return None


def _risk_pct(strategy_id):
    """The strategy's own frozen risk_pct (strategies/library/<id>/versions/*.json, newest version), else 1.0 %. Read-only."""
    try:
        files = sorted(glob.glob(os.path.join(ROOT, "strategies", "library", str(strategy_id), "versions", "*.json")))
        for p in reversed(files):
            d = json.load(open(p, encoding="utf-8"))
            for src in (d, d.get("risk") or {}, d.get("settings") or {}, d.get("params") or {}):
                if isinstance(src, dict) and src.get("risk_pct"):
                    v = float(src["risk_pct"])
                    if 0 < v <= 5:
                        return v
    except Exception:
        pass
    return DEFAULT_RISK_PCT


def source_rows():
    """Canonical backtest row per strategy (see SOURCE_RULE)."""
    best = {}
    for r in _rows("SELECT strategy_id, config_hash, trades, win_pct, profit_factor, expectancy_r, verdict, payload, created_at "
                   "FROM backtest_runs WHERE stage = 'lockbox'"):
        sid = r["strategy_id"]
        if sid not in best or str(r["created_at"] or "") > str(best[sid]["created_at"] or ""):
            best[sid] = r
    out = []
    for sid, r in sorted(best.items()):
        name, net_r = sid, None
        try:
            p = json.loads(r["payload"] or "{}")
            name = p.get("name") or sid
            net_r = ((p.get("lockbox") or {}).get("metrics") or {}).get("net_r")
        except Exception:
            pass
        if net_r is None and r["expectancy_r"] is not None and r["trades"]:
            net_r = float(r["expectancy_r"]) * int(r["trades"])
        out.append({"strategy_id": sid, "strategy_name": name, "config_hash": r["config_hash"], "trades": r["trades"], "win_pct": r["win_pct"],
                    "net_r": net_r, "expectancy_r": r["expectancy_r"], "profit_factor": r["profit_factor"], "verdict": r["verdict"]})
    return out


def snapshot_info():
    return kv_get("snapshot")


def create_snapshot(now=None):
    """Build the frozen membership ONCE. Returns the snapshot info; a second call returns the existing snapshot unchanged."""
    with _lock:
        info = snapshot_info()
        if info and _rows("SELECT id FROM lab_wallets"):
            return info
        now = now or datetime.now(timezone.utc)
        sid = "LABSNAP-" + now.strftime("%Y%m%d%H%M%S") + "-" + uuid.uuid4().hex[:6]
        rows = source_rows()
        if not rows:                                    # no stored backtests yet: never freeze an empty snapshot by accident
            return None
        members = {w: [] for w in WALLET_IDS}
        ineligible = []
        for r in rows:
            why = ineligible_reason(r["trades"], r["win_pct"])
            if why:
                ineligible.append({"strategy_id": r["strategy_id"], "strategy_name": r["strategy_name"], "trades": r["trades"],
                                   "win_pct": r["win_pct"], "reason": why})
                continue
            for w in buckets_for(r["win_pct"], r["net_r"], r["trades"]):
                members[w].append(r)
        for wid, name, rule in WALLETS:
            _exec("INSERT INTO lab_wallets (id, name, rule, start_cash, snapshot_id, created_at) VALUES (?,?,?,?,?,?)",
                  (wid, name, rule, START_CASH, sid, now_iso(now)))
            n = len(members[wid])
            for i, r in enumerate(members[wid]):
                # equal split; the last member takes the remainder so the wallet is exactly 100.00 (no float drift)
                alloc = START_CASH / n if i < n - 1 else START_CASH - (START_CASH / n) * (n - 1)
                _exec("INSERT INTO lab_wallet_members (wallet_id, strategy_id, strategy_name, config_hash, win_pct, trades, net_r, expectancy_r, "
                      "profit_factor, verdict, risk_pct, sub_alloc, cash, snapshot_id) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (wid, r["strategy_id"], r["strategy_name"], r["config_hash"], r["win_pct"], r["trades"], r["net_r"], r["expectancy_r"],
                       r["profit_factor"], r["verdict"], _risk_pct(r["strategy_id"]), alloc, alloc, sid))
        info = {"snapshot_id": sid, "computed_at": now_iso(now), "source_rule": SOURCE_RULE, "strategies_seen": len(rows),
                "ineligible": ineligible, "counts": {w: len(members[w]) for w in WALLET_IDS}}
        kv_set("snapshot", info)
        return info


# ------------------------------------------------------------------ control state (Part B uses these; MAIN is never a valid target)
def is_paused(wallet_id):
    return bool((kv_get("pause:" + str(wallet_id)) or {}).get("paused"))


def set_paused(wallet_id, paused, actor="owner"):
    if wallet_id not in WALLET_IDS:
        raise PermissionError("not a LAB wallet")
    kv_set("pause:" + wallet_id, {"paused": bool(paused), "at": now_iso(), "by": actor})
    return {"wallet_id": wallet_id, "paused": bool(paused)}


def members(wallet_id):
    return _rows("SELECT * FROM lab_wallet_members WHERE wallet_id = ? ORDER BY win_pct DESC, strategy_id", (wallet_id,))


def status_of(wallet_id, n_members=None):
    n = len(members(wallet_id)) if n_members is None else n_members
    if n == 0:
        return "empty"
    return "paused" if is_paused(wallet_id) else "active"


# ------------------------------------------------------------------ signals (existing research-position path only)
def _marks():
    try:
        from paper_trading import wallet
        return wallet._marks
    except Exception:
        return {}


def _sgn(side):
    return -1.0 if str(side).lower() in ("short", "sell") else 1.0


def on_signal(research_pos, now=None):
    """Called (fail-soft) from multi_wallet.on_offer for every research position the engine opened. Never raises, never touches MAIN."""
    try:
        sid = research_pos.get("strategy_id")
        if not sid:
            return []
        opened = []
        for m in _rows("SELECT * FROM lab_wallet_members WHERE strategy_id = ?", (sid,)):
            try:
                pid = _open_for(m, research_pos, now)
                if pid:
                    opened.append(pid)
            except Exception:
                continue
        return opened
    except Exception:
        return []


def _grand_gate(wallet_id, strategy_id, side, now=None):
    """Grand plan K2/K3/K5 risk gate for NEW LAB entries (emergency stop, decay pause, daily loss stop, drawdown size scaling, optional
    regime gate). Fail-open: if the gate itself fails, LAB behaves exactly as before."""
    ok, mult, _why = _grand_gate_why(wallet_id, strategy_id, side, now)
    return ok, mult


def _grand_gate_why(wallet_id, strategy_id, side, now=None):
    try:
        from paper_trading import grand_risk
        ok, mult, why = grand_risk.lab_gate(wallet_id, strategy_id, side, now)
        return bool(ok), float(mult), why
    except Exception:
        return True, 1.0, "ok"


def _skip(wid, code, why, sid=None, sym=None):
    """Web LAB: journal a skipped entry (the 'why not taken' count). Never raises."""
    try:
        from paper_trading import lab_web
        lab_web.journal_skip(wid, code, why, sid, sym)
    except Exception:
        pass
    return None


def _open_for(m, pos, now=None):
    wid = m["wallet_id"]
    sid, sym = m["strategy_id"], pos.get("symbol")
    if is_paused(wid):
        return _skip(wid, "wallet_paused", "wallet paused by the owner", sid, sym)
    try:
        from paper_trading import lab_web
        blk = lab_web.entry_block(wid, sid)
    except Exception:
        blk = None
    if blk:
        return _skip(wid, blk[0], blk[1], sid, sym)
    side = "short" if str(pos.get("direction") or pos.get("side") or "long").lower() in ("short", "sell") else "long"
    sgn = _sgn(side)
    entry, stop, target = float(pos.get("entry_price") or 0), pos.get("stop_loss"), pos.get("take_profit")
    if entry <= 0 or not stop:
        return _skip(wid, "levels", "signal has no valid entry/stop", sid, sym)
    stop = float(stop)
    allowed, size_mult, gwhy = _grand_gate_why(wid, sid, side, now)
    if not allowed:
        try:
            from paper_trading import lab_web
            code = lab_web.gate_code(gwhy)
        except Exception:
            code = "breaker"
        return _skip(wid, code, gwhy, sid, sym)
    with _lock:
        if _rows("SELECT id FROM lab_wallet_positions WHERE wallet_id = ? AND research_position_id = ?", (wid, str(pos.get("id")))):
            return None
        mm = _rows("SELECT cash FROM lab_wallet_members WHERE wallet_id = ? AND strategy_id = ?", (wid, m["strategy_id"]))
        cash = float(mm[0]["cash"] or 0) if mm else 0.0
        eq = cash + sum(float(p["notional"]) for p in _rows("SELECT notional FROM lab_wallet_positions WHERE wallet_id = ? AND strategy_id = ?",
                                                           (wid, m["strategy_id"])))
        fill = entry * (1 + sgn * SLIPPAGE_PCT / 100)
        per_unit = sgn * (fill - stop)
        if per_unit <= 0:
            return _skip(wid, "levels", "stop is on the wrong side of the fill", sid, sym)
        risk_usd = eq * float(m["risk_pct"] or DEFAULT_RISK_PCT) / 100 * size_mult
        notional = min(risk_usd / per_unit * fill, cash / (1 + FEE_PCT / 100))
        if notional < MIN_NOTIONAL_USD:
            return _skip(wid, "min_size", f"size {notional:.2f} USD below {MIN_NOTIONAL_USD:g}", sid, sym)
        qty = notional / fill
        fee = notional * FEE_PCT / 100
        pid = "LW-" + uuid.uuid4().hex[:10]
        _exec("INSERT INTO lab_wallet_positions (id, wallet_id, strategy_id, research_position_id, symbol, timeframe, side, entry_price, qty, "
              "notional, fee_entry, stop_loss, take_profit, risk_usd, opened_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (pid, wid, m["strategy_id"], str(pos.get("id")), pos.get("symbol"), pos.get("timeframe"), side, fill, qty, notional, fee, stop,
               float(target) if target else None, qty * per_unit, now_iso(now)))
        _exec("UPDATE lab_wallet_members SET cash = ? WHERE wallet_id = ? AND strategy_id = ?", (cash - notional - fee, wid, m["strategy_id"]))
    return pid


def on_close(research_pos, raw_exit_price, reason, now=None):
    """Mirror the close of a research position in every LAB wallet holding it (also when the wallet is paused). Never raises."""
    closed = []
    try:
        for p in _rows("SELECT * FROM lab_wallet_positions WHERE research_position_id = ?", (str(research_pos.get("id")),)):
            try:
                sgn = _sgn(p["side"])
                px = float(raw_exit_price) * (1 - sgn * SLIPPAGE_PCT / 100)
                gross = sgn * (px - float(p["entry_price"])) * float(p["qty"])
                fee = float(p["qty"]) * px * FEE_PCT / 100
                pnl = gross - fee - float(p["fee_entry"])
                with _lock:
                    if not _rows("SELECT id FROM lab_wallet_positions WHERE id = ?", (p["id"],)):
                        continue
                    _exec("INSERT INTO lab_trades (id, wallet_id, strategy_id, research_position_id, symbol, timeframe, side, entry_price, exit_price, "
                          "qty, notional, fee_entry, fee_exit, pnl, opened_at, closed_at, close_reason) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                          (p["id"], p["wallet_id"], p["strategy_id"], p["research_position_id"], p["symbol"], p["timeframe"], p["side"],
                           p["entry_price"], px, p["qty"], p["notional"], p["fee_entry"], fee, pnl, p["opened_at"], now_iso(now), str(reason or "")[:40]))
                    _exec("DELETE FROM lab_wallet_positions WHERE id = ?", (p["id"],))
                    mm = _rows("SELECT cash FROM lab_wallet_members WHERE wallet_id = ? AND strategy_id = ?", (p["wallet_id"], p["strategy_id"]))
                    cash = float(mm[0]["cash"] or 0) if mm else 0.0
                    _exec("UPDATE lab_wallet_members SET cash = ? WHERE wallet_id = ? AND strategy_id = ?",
                          (cash + float(p["notional"]) + gross - fee, p["wallet_id"], p["strategy_id"]))
                closed.append(p["id"])
            except Exception:
                continue
    except Exception:
        pass
    return closed


# ------------------------------------------------------------------ read side (API, snapshots)
def _position_value(p, marks):
    mark = float(marks.get(p["symbol"], p["entry_price"]) or p["entry_price"])
    return float(p["notional"]) + _sgn(p["side"]) * (mark - float(p["entry_price"])) * float(p["qty"])


def wallet_numbers(wallet_id, marks=None):
    marks = _marks() if marks is None else marks
    ms = members(wallet_id)
    opn = _rows("SELECT * FROM lab_wallet_positions WHERE wallet_id = ?", (wallet_id,))
    cash = sum(float(m["cash"] or 0) for m in ms)
    equity = cash + sum(_position_value(p, marks) for p in opn)
    start = START_CASH if ms else 0.0
    trades = _rows("SELECT COUNT(*) AS n, COALESCE(SUM(pnl), 0) AS pnl FROM lab_trades WHERE wallet_id = ?", (wallet_id,))[0]
    return {"members": len(ms), "cash": round(cash, 6), "equity": round(equity, 6), "start_cash": start,
            "pnl": round(equity - start, 6), "pnl_pct": round((equity - start) / start * 100, 4) if start else 0.0,
            "open_positions": len(opn), "closed_trades": int(trades["n"] or 0), "realised_pnl": round(float(trades["pnl"] or 0), 6),
            "status": status_of(wallet_id, len(ms))}


def _signal_status():
    """strategy_id -> 'live' | 'paused in research engine' | 'backtest-only - no live signal source' (read-only look at the research config)."""
    out = {}
    try:
        for r in _rows("SELECT strategy_id, enabled, paused FROM paper_strategy_config"):
            out[r["strategy_id"]] = "live" if int(r["enabled"] or 0) and not int(r["paused"] or 0) else \
                "paused in research engine" if int(r["enabled"] or 0) else "backtest-only - no live signal source"
    except Exception:
        pass
    return out


def overview():
    info = snapshot_info() or {}
    marks = _marks()
    rows = {w[0]: w for w in WALLETS}
    all_members = {}
    wallets = []
    for wid in WALLET_IDS:
        n = wallet_numbers(wid, marks)
        for m in members(wid):
            all_members.setdefault(m["strategy_id"], []).append(wid)
        wallets.append({"id": wid, "name": rows[wid][1], "rule": rows[wid][2], **n,
                        "status_text": "No eligible strategy" if n["status"] == "empty" else n["status"].capitalize()})
    overlap = sorted(s for s, ws in all_members.items() if len(ws) > 1)
    return {"disclaimer": DISCLAIMER, "paper_only": True, "snapshot": {k: info.get(k) for k in ("snapshot_id", "computed_at", "source_rule")},
            "wallets": wallets, "in_more_than_one": [{"strategy_id": s, "wallets": all_members[s]} for s in overlap],
            "ineligible": info.get("ineligible") or []}


def detail(wallet_id):
    if wallet_id not in WALLET_IDS:
        raise KeyError(wallet_id)
    marks = _marks()
    sig = _signal_status()
    w = [x for x in WALLETS if x[0] == wallet_id][0]
    opn = _rows("SELECT * FROM lab_wallet_positions WHERE wallet_id = ? ORDER BY opened_at", (wallet_id,))
    ms = []
    for m in members(wallet_id):
        mine = [p for p in opn if p["strategy_id"] == m["strategy_id"]]
        realised = _rows("SELECT COUNT(*) AS n, COALESCE(SUM(pnl), 0) AS pnl FROM lab_trades WHERE wallet_id = ? AND strategy_id = ?",
                         (wallet_id, m["strategy_id"]))[0]
        ms.append({"strategy_id": m["strategy_id"], "name": m["strategy_name"], "backtest_win_pct": m["win_pct"], "backtest_trades": m["trades"],
                   "backtest_net_r": m["net_r"], "verdict": m["verdict"], "sub_alloc": m["sub_alloc"],
                   "equity": round(float(m["cash"] or 0) + sum(_position_value(p, marks) for p in mine), 6),
                   "open_positions": len(mine), "paper_trades": int(realised["n"] or 0), "paper_pnl": round(float(realised["pnl"] or 0), 6),
                   "signal_status": sig.get(m["strategy_id"], "backtest-only - no live signal source")})
    return {"id": wallet_id, "name": w[1], "rule": w[2], "disclaimer": DISCLAIMER, "paper_only": True, **wallet_numbers(wallet_id, marks),
            "members_list": ms, "open": [{k: p[k] for k in ("id", "strategy_id", "symbol", "timeframe", "side", "entry_price", "qty", "notional",
                                                             "stop_loss", "take_profit", "opened_at")} for p in opn],
            "snapshot_id": (snapshot_info() or {}).get("snapshot_id")}


def trades(wallet_id, page=1, page_size=20):
    if wallet_id not in WALLET_IDS:
        raise KeyError(wallet_id)
    total = int(_rows("SELECT COUNT(*) AS n FROM lab_trades WHERE wallet_id = ?", (wallet_id,))[0]["n"] or 0)
    page = max(1, int(page))
    items = _rows("SELECT id, strategy_id, symbol, timeframe, side, entry_price, exit_price, qty, notional, fee_entry, fee_exit, pnl, opened_at, "
                  "closed_at, close_reason FROM lab_trades WHERE wallet_id = ? ORDER BY closed_at DESC, id LIMIT ? OFFSET ?",
                  (wallet_id, int(page_size), (page - 1) * int(page_size)))
    return {"wallet_id": wallet_id, "items": items, "page": page, "page_size": page_size, "total": total,
            "has_more": page * page_size < total, "disclaimer": DISCLAIMER}


def equity_curve(wallet_id, limit=2000):
    if wallet_id not in WALLET_IDS:
        raise KeyError(wallet_id)
    pts = _rows("SELECT at, equity, cash, open_positions FROM lab_equity_snapshots WHERE wallet_id = ? ORDER BY at DESC LIMIT ?",
                (wallet_id, int(limit)))
    pts.reverse()
    return {"wallet_id": wallet_id, "points": pts, "start_cash": START_CASH if members(wallet_id) else 0.0, "disclaimer": DISCLAIMER}


def record_equity(now=None):
    now = now or datetime.now(timezone.utc)
    marks = _marks()
    for wid in WALLET_IDS:
        n = wallet_numbers(wid, marks)
        _exec("INSERT INTO lab_equity_snapshots (wallet_id, at, equity, cash, open_positions) VALUES (?,?,?,?,?)",
              (wid, now_iso(now), n["equity"], n["cash"], n["open_positions"]))


def tick(now=None):
    """Existing scheduler cadence (m1_watch.tick, every 10 min): make sure the snapshot exists, write an equity point at most hourly."""
    try:
        now = now or datetime.now(timezone.utc)
        create_snapshot(now)
        last = kv_get("last_equity_at")
        if not last or (now - datetime.fromisoformat(last)).total_seconds() >= SNAPSHOT_EVERY_S - 30:
            record_equity(now)
            kv_set("last_equity_at", now_iso(now))
        return True
    except Exception as e:
        try:
            kv_set("last_error", {"at": now_iso(), "error": type(e).__name__})
        except Exception:
            pass
        return False
