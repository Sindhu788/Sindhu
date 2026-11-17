"""Master plan A9-A13 (P2, P30, P31, P32, P33, P34): ONE real-like paper wallet, MAIN_WALLET, $100.00, shared by all strategies.

How it works (the research books are untouched and keep feeding the learning statistics):
- A research position that the engine OPENED has already passed every existing gate (Wilson, confluence, freshness, risk manager,
  same-coin cap, kill switch, ...). The engine offers it to the wallet (`offer`). At the end of the scan the wallet decides (`settle`):
  highest backtest validation class first (ROBUST > FRAGILE > others), then first come.
- Wallet rules, all ADDING safety, never relaxing a gate:
  long-only (paper; shorting is not modelled), at most 4 open positions, at most 5 per coin (same-coin cap), risk <= 1 % of equity per
  trade sized from the stop distance, no leverage (size <= free cash), Binance minimum notional $5, fee 0.1 % per side + slippage
  0.05 % per side, no new entry after the day's equity fell 5 % below the UTC-midnight equity (A10), no second entry of the same coin
  and direction within 60 minutes (A11), strategies auto-paused for the wallet after >= 20 closed wallet trades with profit factor < 0.9
  or a drawdown contribution > 3 % of the wallet (A12; un-pause is manual only).
- When the research position closes, the wallet position closes at the same market price (minus its own slippage and fee).
- Every decision (entry, exit, rejection, pause) is one journal row with gates, sizes, fees and data sources (A13).
Tables are created on first use with portable SQL (SQLite and Postgres). Paper only: no order is ever sent anywhere.
"""
import json
import threading
import time
import uuid
from datetime import datetime, timezone

from data_engine import storage

WALLET_ID = "MAIN_WALLET"
START_BALANCE = 100.00
DEFAULTS = {
    "risk_per_trade_pct": 1.0, "max_open_positions": 4, "same_coin_cap": 5, "min_notional_usd": 5.0,
    "fee_pct": 0.10, "slippage_pct": 0.05, "daily_loss_limit_pct": 5.0, "duplicate_window_min": 60,
    "auto_pause_min_trades": 20, "auto_pause_pf_below": 0.9, "auto_pause_dd_contribution_pct": 3.0, "long_only": True,
    "max_position_pct": 15.0,   # master plan V2 R4 (N1): one position uses at most 15 % of equity (was 25 % = 1/4); allowed 5-25
    # Master plan V3 X01 (signal expiry/drift), X05 (shock breaker), X12 (drawdown throttle). All three can only be made STRICTER than
    # these defaults (settings() clamps anything looser or invalid back to the default); none can be switched off.
    "x01_expiry_s": 3600, "x01_max_drift_pct": 0.3,
    "shock_btc_move_pct": 4.0, "shock_breadth_share": 0.7, "shock_breadth_move_pct": 5.0, "shock_cooldown_min": 120.0,
    "dd_recover_margin_pct": 1.0,
}
X01_EXPIRY_MAX_S = 3600
X01_DRIFT_MAX_PCT = 0.3
DD_MARGIN_RANGE = (0.5, 5.0)
MAX_POSITION_PCT_RANGE = (5.0, 25.0)
DAILY_LOSS_LIMIT_HARD_MAX_PCT = 10.0      # A10: configurable, but never above 10 % without editing this constant
_CLASS_RANK = {"ROBUST": 0, "FRAGILE": 1}
_lock = threading.RLock()
_offers = []
_marks = {}                               # symbol -> last price seen this process
_ready = [False]

_SCHEMA = [
    """CREATE TABLE IF NOT EXISTS wallet_state (k TEXT PRIMARY KEY, v TEXT)""",
    """CREATE TABLE IF NOT EXISTS wallet_positions (
        id TEXT PRIMARY KEY, wallet_id TEXT, research_position_id TEXT, strategy_id TEXT, strategy_name TEXT, validation_class TEXT,
        exchange TEXT, symbol TEXT, timeframe TEXT, side TEXT, entry_price REAL, qty REAL, notional REAL, fee_entry REAL,
        stop_loss REAL, take_profit REAL, risk_usd REAL, opened_at TEXT, status TEXT, exit_price REAL, fee_exit REAL, pnl REAL,
        closed_at TEXT, close_reason TEXT)""",
    """CREATE TABLE IF NOT EXISTS wallet_journal (
        id TEXT PRIMARY KEY, wallet_id TEXT, created_at TEXT, event TEXT, strategy_id TEXT, strategy_name TEXT, symbol TEXT,
        timeframe TEXT, side TEXT, price REAL, qty REAL, notional REAL, fees REAL, stop_loss REAL, take_profit REAL, reason TEXT,
        gates TEXT, sources TEXT, research_position_id TEXT, wallet_position_id TEXT)""",
]


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def _utc_day(ts=None):
    return datetime.fromtimestamp(ts if ts is not None else time.time(), timezone.utc).strftime("%Y-%m-%d")


def settings():
    s = dict(DEFAULTS)
    try:
        saved = json.loads(_get("settings") or "{}")
        s.update({k: v for k, v in saved.items() if k in DEFAULTS})
    except Exception:
        pass
    s["daily_loss_limit_pct"] = min(float(s["daily_loss_limit_pct"]), DAILY_LOSS_LIMIT_HARD_MAX_PCT)
    try:
        lo, hi = MAX_POSITION_PCT_RANGE
        s["max_position_pct"] = min(max(float(s["max_position_pct"]), lo), hi)
    except (TypeError, ValueError):
        s["max_position_pct"] = DEFAULTS["max_position_pct"]
    # V3 X01: expiry at most one hour, drift at most 0.3 % (smaller = stricter is allowed). Invalid/looser -> default.
    for key, hi in (("x01_expiry_s", X01_EXPIRY_MAX_S), ("x01_max_drift_pct", X01_DRIFT_MAX_PCT)):
        try:
            v = float(s[key])
            s[key] = v if (v == v and 0 < v <= hi) else DEFAULTS[key]
        except (TypeError, ValueError):
            s[key] = DEFAULTS[key]
    # V3 X05: thresholds validated and stricter-only (see shock_watch.validated_thresholds); the breaker can never be disabled.
    try:
        from paper_trading import shock_watch
        th = shock_watch.validated_thresholds({k: s.get("shock_" + k) for k in shock_watch.DEFAULT_THRESHOLDS})
        for k, v in th.items():
            s["shock_" + k] = v
    except Exception:
        for k in ("shock_btc_move_pct", "shock_breadth_share", "shock_breadth_move_pct", "shock_cooldown_min"):
            s[k] = DEFAULTS[k]
    # V3 X12: a larger recovery margin only makes the throttle release later (stricter); bounded so it cannot be abused either way.
    try:
        v = float(s["dd_recover_margin_pct"])
        s["dd_recover_margin_pct"] = min(max(v, DD_MARGIN_RANGE[0]), DD_MARGIN_RANGE[1]) if v == v else DEFAULTS["dd_recover_margin_pct"]
    except (TypeError, ValueError):
        s["dd_recover_margin_pct"] = DEFAULTS["dd_recover_margin_pct"]
    return s


# ------------------------------------------------------------------ storage helpers
def ensure():
    """Create the tables and MAIN_WALLET once (idempotent: a second call changes nothing)."""
    ident = _db_identity()
    with _lock:
        if _ready[0] == ident:
            return
        with storage.get_conn() as conn:
            for stmt in _SCHEMA:
                conn.execute(stmt)
        if _get("created_at") is None:
            _set("created_at", _now_iso())
            _set("start_balance", f"{START_BALANCE:.2f}")
            _set("cash", f"{START_BALANCE:.8f}")
            _set("paused_strategies", "{}")
            _set("epoch", "2")                       # Prompt 1 F8: a wallet created from scratch IS epoch 2 (nothing to archive)
            _set("epoch_started_at", _get("created_at"))
        _ready[0] = ident
    try:                                           # Grand Phase 3: re-apply the owner's saved (stricter-only) gate limits after a restart
        from paper_trading import limits_v5
        limits_v5.apply_saved()
    except Exception:
        pass
    maybe_start_epoch2()


def _db_identity():
    """Which database the tables were created in (the SQLite file path, or 'postgres'), so a different database is set up again."""
    try:
        from data_engine import db_backend
        return "postgres" if db_backend.IS_POSTGRES else str(storage.DB_PATH)
    except Exception:
        return "unknown"


# Fix after the first Cloud scan (6 Nov 00:15): settle() read the state one key at a time, several reads per offer, and with
# ~110 ms per Cloud database round trip 113 offers stalled the scan for 139 s. During settle() the whole state is read ONCE into
# _state_cache; writes go to the database AND the cache, so values are never stale inside one settle.
_state_cache = {"on": False, "kv": {}}


def _load_state_cache():
    with storage.get_conn() as conn:
        rows = conn.execute("SELECT k, v FROM wallet_state WHERE k LIKE ?", (f"{WALLET_ID}:%",)).fetchall()
    _state_cache["kv"] = {r[0]: r[1] for r in rows}
    _state_cache["on"] = True


def _get(k):
    key = f"{WALLET_ID}:{k}"
    if _state_cache["on"]:
        return _state_cache["kv"].get(key)
    with storage.get_conn() as conn:
        row = conn.execute("SELECT v FROM wallet_state WHERE k = ?", (key,)).fetchone()
    return None if row is None else row[0]


def _set(k, v):
    key = f"{WALLET_ID}:{k}"
    with storage.get_conn() as conn:
        conn.execute("DELETE FROM wallet_state WHERE k = ?", (key,))
        conn.execute("INSERT INTO wallet_state (k, v) VALUES (?, ?)", (key, str(v)))
    if _state_cache["on"]:
        _state_cache["kv"][key] = str(v)


def _rows(sql, params=()):
    """Rows as dicts on both backends (SQLite and the Postgres wrapper both return plain tuples plus a cursor description)."""
    with storage.get_conn() as conn:
        cur = conn.execute(sql, params)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
    return [dict(zip(cols, r)) for r in rows]


def open_positions():
    ensure()
    return _rows("SELECT * FROM wallet_positions WHERE wallet_id = ? AND status = 'open' ORDER BY opened_at", (WALLET_ID,))


def closed_positions(strategy_id=None):
    ensure()
    if strategy_id is None:
        return _rows("SELECT * FROM wallet_positions WHERE wallet_id = ? AND status = 'closed' ORDER BY closed_at", (WALLET_ID,))
    return _rows("SELECT * FROM wallet_positions WHERE wallet_id = ? AND status = 'closed' AND strategy_id = ? ORDER BY closed_at",
                 (WALLET_ID, strategy_id))


def journal(limit=50):
    ensure()
    return _rows("SELECT * FROM wallet_journal WHERE wallet_id = ? ORDER BY created_at DESC LIMIT ?", (WALLET_ID, int(limit)))


def _journal(event, reason, pos=None, research=None, price=None, qty=None, notional=None, fees=None, gates=None, sources=None, wpid=None):
    research = research or {}
    with storage.get_conn() as conn:
        conn.execute(
            "INSERT INTO wallet_journal (id, wallet_id, created_at, event, strategy_id, strategy_name, symbol, timeframe, side, price, qty, "
            "notional, fees, stop_loss, take_profit, reason, gates, sources, research_position_id, wallet_position_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (uuid.uuid4().hex, WALLET_ID, _now_iso(), event, research.get("strategy_id"), research.get("strategy_name"), research.get("symbol"),
             research.get("timeframe"), research.get("direction"), price, qty, notional, fees, research.get("stop_loss"),
             research.get("take_profit"), reason, json.dumps(gates or {}, default=str), json.dumps(sources or {}, default=str),
             research.get("id"), wpid))


def cash():
    ensure()
    return float(_get("cash"))


def mark(symbol, price):
    """The engine passes every fresh price it sees; used for equity, the daily loss limit and the dashboard."""
    try:
        if price and price > 0:
            _marks[symbol] = float(price)
    except Exception:
        pass


def equity(prices=None):
    prices = prices or _marks
    total = cash()
    for p in open_positions():
        total += p["qty"] * float(prices.get(p["symbol"], p["entry_price"]))
    return total


def summary():
    ensure()
    s = settings()
    eq = equity()
    day_start = _day_start_equity(eq)
    closed = closed_positions()
    return {"wallet": WALLET_ID, "start_balance": START_BALANCE, "cash": round(cash(), 2), "equity": round(eq, 2),
            "day_pnl": round(eq - day_start, 2), "day_start_equity": round(day_start, 2), "open_positions": len(open_positions()),
            "closed_trades": len(closed), "realized_pnl": round(sum(p["pnl"] or 0 for p in closed), 2),
            "entries_blocked_today": eq <= day_start * (1 - s["daily_loss_limit_pct"] / 100),
            "paused_strategies": paused(), "created_at": _get("created_at"), "rules": s, "paper_only": True,
            "epoch": int(_get("epoch") or 1), "epoch_started_at": _get("epoch_started_at") or _get("created_at"),
            "wallet_paused": wallet_pause_state(), "idle": idle_state(),
            "label": "MAIN_WALLET = the only wallet. Research engine = research, not a wallet"}


# ------------------------------------------------------------------ A10 daily loss limit
def _day_start_equity(current_equity=None):
    today = _utc_day()
    if _get("day") != today:
        _set("day", today)
        _set("day_start_equity", f"{(current_equity if current_equity is not None else equity()):.8f}")
    return float(_get("day_start_equity"))


def daily_limit_hit():
    s = settings()
    eq = equity()
    start = _day_start_equity(eq)
    return eq <= start * (1 - s["daily_loss_limit_pct"] / 100), eq, start


# ------------------------------------------------------------------ A12 auto-pause
def paused():
    try:
        return json.loads(_get("paused_strategies") or "{}")
    except Exception:
        return {}


def unpause(strategy_id):
    """Manual only (owner)."""
    p = paused()
    if p.pop(strategy_id, None) is not None:
        _set("paused_strategies", json.dumps(p))
        _journal("unpause", "un-paused manually by the owner", research={"strategy_id": strategy_id})
        return True
    return False


def _review_strategy(strategy_id, strategy_name):
    s = settings()
    closed = closed_positions(strategy_id)
    if len(closed) < s["auto_pause_min_trades"]:
        return None
    wins = sum(p["pnl"] for p in closed if p["pnl"] > 0)
    losses = -sum(p["pnl"] for p in closed if p["pnl"] <= 0)
    pf = wins / losses if losses > 0 else float("inf")
    cum, peak, worst = 0.0, 0.0, 0.0
    for p in closed:
        cum += p["pnl"]
        peak = max(peak, cum)
        worst = min(worst, cum - peak)
    dd_pct = -worst / START_BALANCE * 100
    why = []
    if pf < s["auto_pause_pf_below"]:
        why.append(f"profit factor {pf:.2f} < {s['auto_pause_pf_below']}")
    if dd_pct > s["auto_pause_dd_contribution_pct"]:
        why.append(f"drawdown contribution {dd_pct:.1f}% > {s['auto_pause_dd_contribution_pct']}% of the wallet")
    if not why:
        return None
    p = paused()
    if strategy_id in p:
        return None
    p[strategy_id] = {"at": _now_iso(), "why": "; ".join(why), "trades": len(closed)}
    _set("paused_strategies", json.dumps(p))
    reason = f"auto-paused for MAIN_WALLET after {len(closed)} trades: {'; '.join(why)} (research book continues; un-pause is manual)"
    _journal("pause", reason, research={"strategy_id": strategy_id, "strategy_name": strategy_name})
    try:
        storage.create_paper_alert("wallet_strategy_paused", strategy_id, strategy_name, reason, "warning", _now_iso())
    except Exception:
        pass
    return reason


# ------------------------------------------------------------------ Prompt 1 (16 Nov 2026): loss-stopping gates, wallet pause, idle state, epoch
ARCHIVE_ID_E1 = WALLET_ID + "#E1"
_epoch_ok = [None]


def _shadow(o, code, reason, inputs=None):
    """F1/F4/F5: the signal is journaled with its full reason and inputs; NO wallet trade is opened."""
    o["gates"] = dict(o["gates"], **(inputs or {}), p1_code=code)
    _journal("shadow", reason, research=o["pos"], price=o["pos"].get("entry_price"), gates=o["gates"], sources=o["sources"])
    return {"decision": "shadow", "reason": reason, "code": code, "research_position_id": o["pos"].get("id")}


def _p1_reject(o, code, reason, inputs=None):
    o["gates"] = dict(o["gates"], **(inputs or {}), p1_code=code)
    return _reject(o, reason)


def wallet_pause_state():
    """None, or {"at", "why", "pf", "trades"} while the WHOLE wallet is paused (F6). Cleared only by resume_wallet() (owner)."""
    try:
        v = json.loads(_get("wallet_paused") or "null")
        return v or None
    except Exception:
        return None


def _window_closed():
    """Closed trades of the current epoch since the last owner acknowledgement, oldest first."""
    ack = _get("wallet_ack_at")
    rows = [p for p in closed_positions() if not ack or (p.get("closed_at") or "") > ack]
    return sorted(rows, key=lambda p: p.get("closed_at") or "")


def _review_wallet():
    """F6: after >= 20 closed trades in the window, wallet profit factor < 0.9 -> pause the whole wallet (alert, owner acknowledgement)."""
    try:
        from paper_trading import p1_gates
        if not p1_gates.ENABLED or wallet_pause_state():
            return None
        pause, pf, n, why = p1_gates.wallet_pause_decision([float(p["pnl"] or 0.0) for p in _window_closed()])
        if not pause:
            return None
        info = {"at": _now_iso(), "at_text": p1_gates.utc_pkt(), "why": why, "pf": round(pf, 4) if pf is not None else None, "trades": n}
        _set("wallet_paused", json.dumps(info))
        reason = f"WALLET_PAUSED: {why}; no new entries until the owner acknowledges (POST /api/wallet/resume)"
        _journal("pause", reason, gates={"p1_code": "WALLET_PAUSED", **info})
        try:
            storage.create_paper_alert("wallet_paused", WALLET_ID, "MAIN_WALLET", reason, "critical", _now_iso())
        except Exception:
            pass
        try:
            from paper_trading import alert_hooks
            alert_hooks.fire("MAIN_WALLET paused", f"{reason}. {info['at_text']}", "CRITICAL")
        except Exception:
            pass
        return reason
    except Exception:
        return None


def resume_wallet(note=""):
    """Owner acknowledgement (F6). The profit-factor window restarts: the next review needs another 20 closed trades after this moment."""
    ensure()
    if not wallet_pause_state():
        return False
    from paper_trading import p1_gates
    _set("wallet_ack_at", _now_iso())
    _set("wallet_paused", "null")
    _journal("unpause", f"wallet resumed by the owner at {p1_gates.utc_pkt()}: {str(note)[:200] or 'no note'}; profit-factor window restarts",
             gates={"p1_code": "WALLET_RESUMED"})
    return True


def _p1_gate(o, s, now):
    """Returns None (all Prompt 1 gates passed) or the decision dict of a shadow / rejection. Never opens or relaxes anything."""
    from paper_trading import p1_gates as g
    if not g.ENABLED:
        return None
    pos = o["pos"]
    wp = wallet_pause_state()
    if wp:
        return _p1_reject(o, "WALLET_PAUSED", f"WALLET_PAUSED: whole wallet paused at {wp.get('at_text') or wp.get('at')}: {wp.get('why')}; "
                                              f"owner acknowledgement needed")
    for ok, code, reason in (g.check_validation_class(o.get("cls")), g.check_timeframe(pos.get("timeframe")), g.check_coin(pos.get("symbol"))):
        if not ok:
            return _shadow(o, code, reason)
    snap_state = pos.get("market_state") or (o.get("sources") or {}).get("market_state")
    ok, code, reason, inputs = g.check_regime(pos.get("exchange"), pos.get("symbol"), snap_state, now)
    if not ok:
        return _p1_reject(o, code, reason, inputs)
    ok, code, reason, inputs = g.check_rr(pos, s["fee_pct"], s["slippage_pct"], g.atr_pct(pos, now))
    if not ok:
        return _p1_reject(o, code, reason, inputs)
    o["gates"] = dict(o["gates"], p1="passed", **inputs)
    return None


def eligible_strategy_count():
    """Strategies a wallet trade could come from: validation class and entry timeframe both allowed, not paused for the wallet."""
    try:
        import os
        from paper_trading import p1_gates
        with open(os.path.join(os.path.dirname(__file__), "validation_classes.json"), encoding="utf-8") as f:
            classes = json.load(f).get("classes", {})
        cls_ok = set(p1_gates._cfg("main_wallet_allowed_validation_classes"))
        tf_ok = set(p1_gates._cfg("main_wallet_allowed_timeframes"))
        pz = paused()
        return sum(1 for sid, v in classes.items() if v.get("class") in cls_ok and v.get("entry_tf") in tf_ok and sid not in pz)
    except Exception:
        return 0


def idle_state(now=None):
    """F7: why the wallet is idle. state in PAUSED, DAILY_LOSS_LIMIT, NO_ELIGIBLE_STRATEGY, REGIME_DOWN, VOLATILE, ACTIVE (= ready to
    trade, waiting for a signal that passes every gate). Never raises."""
    try:
        from paper_trading import p1_gates as g
        ensure()
        if not g.ENABLED:
            return {"state": "UNKNOWN", "reason": "Prompt 1 gates switched off (tests only)", "idle": True}
        now = time.time() if now is None else now
        wp = wallet_pause_state()
        if wp:
            return {"state": "PAUSED", "reason": f"whole wallet paused: {wp.get('why')}", "since": wp.get("at_text") or wp.get("at"), "idle": True}
        hit, eq, start = daily_limit_hit()
        if hit:
            return {"state": "DAILY_LOSS_LIMIT", "reason": f"equity {eq:.2f} is 5% or more below today's start {start:.2f}", "idle": True}
        n = eligible_strategy_count()
        if n == 0:
            return {"state": "NO_ELIGIBLE_STRATEGY", "reason": "no strategy has an allowed validation class on an allowed timeframe", "idle": True}
        ex = (_rows("SELECT exchange FROM wallet_positions WHERE wallet_id = ? ORDER BY opened_at DESC LIMIT 1", (WALLET_ID,)) or [{}])[0].get("exchange") or "okx"
        b = g.btc_state(ex, now)
        if b == "volatile":
            return {"state": "VOLATILE", "reason": "BTC market_state is volatile: no new longs", "idle": True}
        if b == "trending_down":
            return {"state": "REGIME_DOWN", "reason": "BTC market_state is trending_down: no new longs", "idle": True}
        ma = g.btc_vs_ma(ex, now)
        if ma is not None and ma[0] < ma[1]:
            return {"state": "REGIME_DOWN", "reason": f"BTC {ma[0]:.0f} is below its 200-day average {ma[1]:.0f}: no new longs", "idle": True}
        return {"state": "ACTIVE", "reason": f"{n} eligible strategies; waiting for a signal that passes every gate", "idle": False}
    except Exception as e:
        try:                                                        # the error type stays in the log (never shown to the owner)
            from data_engine.logging_setup import log
            log(f"[wallet] idle_state fallback: {type(e).__name__}")
        except Exception:
            pass
        return {"state": "UNKNOWN", "reason": "no data yet: the wallet could not read its inputs this time (calm state, nothing is wrong with your money)",
                "idle": True, "no_data": True}


def gate_stats(limit=5000):
    """Counts of shadow signals and rejections by reason code (first token of the journal reason), newest `limit` events, plus entries."""
    ensure()
    rows = _rows("SELECT event, reason FROM wallet_journal WHERE wallet_id = ? AND event IN ('shadow','reject','entry') "
                 "ORDER BY created_at DESC LIMIT ?", (WALLET_ID, int(limit)))
    out = {"entries": 0, "shadow": {}, "rejected": {}}
    for r in rows:
        if r["event"] == "entry":
            out["entries"] += 1
            continue
        head = (r["reason"] or "").split(":", 1)[0].strip()
        code = head if head.isupper() and " " not in head else "LEGACY_RULE"
        bucket = out["shadow" if r["event"] == "shadow" else "rejected"]
        bucket[code] = bucket.get(code, 0) + 1
    return out


def epoch_info():
    ensure()
    return {"epoch": int(_get("epoch") or 1), "epoch_started_at": _get("epoch_started_at") or _get("created_at"),
            "epoch2_pending": _get("epoch2_pending") == "1",
            "archived_epoch1_trades": len(_rows("SELECT id FROM wallet_positions WHERE wallet_id = ?", (ARCHIVE_ID_E1,)))}


def maybe_start_epoch2():
    """F8: archive epoch 1 and restart MAIN_WALLET at $100 (epoch 2). Nothing is deleted: epoch-1 rows keep their data and get wallet_id
    'MAIN_WALLET#E1' (+ epoch=1 where the column can be added). Waits (entries are already blocked by the gates) while an epoch-1 position is
    still open, so no exit price is ever invented. Idempotent; never raises."""
    try:
        if _epoch_ok[0] == _db_identity():
            return False
        with _lock:
            if _get("epoch") is not None:
                _epoch_ok[0] = _db_identity()
                return False
            rows = _rows("SELECT id, status FROM wallet_positions WHERE wallet_id = ?", (WALLET_ID,))
            if any(r["status"] == "open" for r in rows):
                if _get("epoch2_pending") != "1":
                    _set("epoch2_pending", "1")
                    _journal("info", "EPOCH2_PENDING: epoch-1 positions still open; epoch 2 starts when they have closed",
                             gates={"p1_code": "EPOCH2_PENDING"})
                return False
            started = _now_iso()
            for tbl in ("wallet_positions", "wallet_journal"):                       # best effort: the epoch tag column
                try:
                    with storage.get_conn() as conn:
                        conn.execute(f"ALTER TABLE {tbl} ADD COLUMN epoch INTEGER")
                except Exception:
                    pass
            with storage.get_conn() as conn:
                for tbl in ("wallet_positions", "wallet_journal"):
                    conn.execute(f"UPDATE {tbl} SET wallet_id = ? WHERE wallet_id = ?", (ARCHIVE_ID_E1, WALLET_ID))
                conn.execute("UPDATE wallet_state SET k = CAST(? AS TEXT) || substr(k, CAST(? AS INTEGER)) WHERE k LIKE ?",
                             (ARCHIVE_ID_E1, len(WALLET_ID) + 1, f"{WALLET_ID}:%"))
            for tbl in ("wallet_positions", "wallet_journal"):
                try:
                    with storage.get_conn() as conn:
                        conn.execute(f"UPDATE {tbl} SET epoch = 1 WHERE wallet_id = ?", (ARCHIVE_ID_E1,))
                except Exception:
                    pass
            _state_cache["on"] = False
            _set("created_at", started)
            _set("start_balance", f"{START_BALANCE:.2f}")
            _set("cash", f"{START_BALANCE:.8f}")
            _set("paused_strategies", "{}")
            _set("epoch", "2")
            _set("epoch_started_at", started)
            _journal("info", f"EPOCH_2_STARTED: {len(rows)} epoch-1 trades archived as {ARCHIVE_ID_E1} (nothing deleted); wallet reset to "
                             f"${START_BALANCE:.2f}", gates={"p1_code": "EPOCH_2_STARTED", "archived_rows": len(rows)})
            _epoch_ok[0] = _db_identity()
            return True
    except Exception:
        return False


# ------------------------------------------------------------------ V4 X5 decay: halve, then pause (never un-paused automatically)
def decay_state():
    try:
        return json.loads(_get("decay_state") or "{}")
    except Exception:
        return {}


def note_decay(strategy_id, res, alert=None):
    """Called by learning_wiring.run_decay_checks for every strategy check. Returns None | 'halve' | 'pause'. Never raises."""
    try:
        ensure()
        from paper_trading import entry_rules_v4
        state = decay_state()
        sid = str(strategy_id)
        new, action = entry_rules_v4.x5_update(state, sid, res)
        if new != state.get(sid):
            state[sid] = new
            _set("decay_state", json.dumps(state))
        if action == "halve":
            _journal("info", f"x5_decay: {sid} in DECAY_WARNING -> MAIN_WALLET risk for this strategy x {entry_rules_v4._c('x5_risk_factor')}",
                     research={"strategy_id": sid}, gates={"recent_pf": res.get("recent_pf"), "long_pf": res.get("long_pf")})
        if action == "pause":
            p = paused()
            if sid in p:
                return None
            why = (f"decay warning for {new.get('warn_checks')} checks in a row" if new.get("warn_checks", 0) >= entry_rules_v4._c("x5_pause_checks")
                   else "decay got worse (recent profit factor fell further)")
            p[sid] = {"at": _now_iso(), "why": "x5_decay: " + why, "trades": res.get("n")}
            _set("paused_strategies", json.dumps(p))
            reason = f"auto-paused for MAIN_WALLET (V4 X5): {why} (research book continues; un-pause is manual)"
            _journal("pause", reason, research={"strategy_id": sid})
            try:
                storage.create_paper_alert("wallet_strategy_paused", sid, sid, reason, "warning", _now_iso())
            except Exception:
                pass
            try:
                if alert is None:
                    from paper_trading import alert_hooks
                    alert = alert_hooks.fire
                alert(f"Strategy paused for the wallet: {sid}", reason, "WARN")
            except Exception:
                pass
        return action
    except Exception:
        return None


# ------------------------------------------------------------------ offers and decisions
def offer(research_pos, candidate=None, snapshot=None):
    """Called right after a research position was opened (all gates passed). Decided in settle(). Never raises."""
    try:                                           # Grand Phase 3: LAB wallets decide on their own money and limits; never touches MAIN
        from paper_trading import multi_wallet
        multi_wallet.on_offer(research_pos, snapshot)
    except Exception:
        pass
    try:
        from paper_trading import telegram_bot
        cls = telegram_bot.validation_class(research_pos.get("strategy_id"))
        snap = snapshot or {}
        sources = {"exchange": research_pos.get("exchange"), "price": research_pos.get("entry_price"),
                   "candle_receipt": snap.get("candle_receipt"), "market_state": snap.get("market_state")}
        gates = {"research_gates": "all passed (position opened)", "confidence": research_pos.get("confidence"), "validation_class": cls}
        # V3 X01/X02 inputs (all optional; missing -> the check is skipped, never loosened): the signal's own price/time/ATR and the coin's
        # approximate 1-minute dollar volume (last closed 15m candle volume x price / 15).
        cand = candidate or {}
        sig_price = cand.get("entry_price") or snap.get("price")
        sig_ms = snap.get("snapshot_at") or research_pos.get("entry_time")
        liq = None
        try:
            if snap.get("volume") and snap.get("price"):
                liq = float(snap["volume"]) * float(snap["price"]) / 15.0
        except Exception:
            liq = None
        sig = {"price": sig_price, "time": (float(sig_ms) / 1000.0) if sig_ms else None, "atr": snap.get("atr"), "liq_1m_usd": liq}
        with _lock:
            _offers.append({"pos": dict(research_pos), "cls": cls, "seq": len(_offers), "gates": gates, "sources": sources, "sig": sig})
    except Exception:
        pass


def refresh_marks(client, timeout_s=8.0):
    """V3 X01: before the wallet decides, refresh the mark of every offered coin from one exchange ticker batch so the drift check compares
    the signal price with a CURRENT price. Fail-soft: a timeout or error leaves the marks as they were (the check then fails open on that
    data only; every other gate is unchanged). Never raises."""
    maybe_start_epoch2()                           # Prompt 1 F8: cheap once the epoch is known (in-memory flag)
    try:
        with _lock:
            syms = {o["pos"].get("symbol") for o in _offers}
        if not syms or client is None:
            return 0
        box = {}

        def run():
            try:
                box["t"] = client.get_tickers("USDT") or {}
            except Exception:
                box["t"] = {}
        th = threading.Thread(target=run, daemon=True, name="wallet-marks")
        th.start()
        th.join(timeout_s)
        tick = box.get("t") or {}
        try:                                     # master plan V4 X4: 24 h change + volume of this batch for the coin filter
            from paper_trading import entry_rules_v4
            entry_rules_v4.remember_tickers(tick)
        except Exception:
            pass
        n = 0
        for sym in syms:
            row = tick.get(sym) or tick.get(str(sym).replace("/", ""))
            if row and row.get("price"):
                mark(sym, row["price"])
                n += 1
        return n
    except Exception:
        return 0


def settle(now=None):
    with _lock:
        if not _offers:
            return []                            # nothing offered this scan: no database work at all
    ensure()
    _load_state_cache()
    try:
        return _settle(now)
    finally:
        _state_cache["on"] = False


def _settle(now=None):
    """Decide all offers of this scan: best validation class first, then arrival order. Returns the list of decisions."""
    with _lock:
        batch = sorted(_offers, key=lambda o: (_CLASS_RANK.get(o["cls"], 2), o["seq"]))
        _offers.clear()
    out = []
    for o in batch:
        try:
            out.append(_decide(o, now=now))
        except Exception as e:
            out.append({"decision": "error", "reason": repr(e)})
    return out


# ------------------------------------------------------------------ V3 X12 drawdown throttle (state kept in wallet_state)
def _load_throttle(s):
    from paper_trading import risk_v3
    th = risk_v3.DrawdownThrottle(recover_margin_pct=s["dd_recover_margin_pct"])
    try:
        st = json.loads(_get("dd_throttle") or "{}")
        th.peak = st.get("peak")
        th.level = int(st.get("level") or 0)
        th.needs_ack = bool(st.get("needs_ack"))
        th._ack_armed = bool(st.get("ack_armed", True))
        pu = st.get("pause_until")
        th.pause_until = datetime.fromisoformat(pu) if pu else None
    except Exception:
        pass
    # The peak never starts below the starting balance, so a wallet that only ever lost is measured from $100.
    th.peak = max(float(th.peak or 0), START_BALANCE)
    return th


def _save_throttle(th):
    _set("dd_throttle", json.dumps({"peak": th.peak, "level": th.level, "needs_ack": th.needs_ack, "ack_armed": th._ack_armed,
                                    "pause_until": th.pause_until.isoformat() if th.pause_until else None}))


def drawdown_state(now=None):
    """Current throttle state for the dashboard / System page (read-only apart from the stored peak)."""
    ensure()
    s = settings()
    th = _load_throttle(s)
    t = now if now is not None else time.time()
    st = th.update(equity(), datetime.fromtimestamp(t, timezone.utc))
    return {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in st.items()}


def acknowledge_drawdown():
    """Owner acknowledges the 12 % drawdown level (dashboard). Only entries were ever blocked; this re-enables them. True if it cleared."""
    ensure()
    th = _load_throttle(settings())
    th.update(equity(), datetime.now(timezone.utc))
    ok = th.acknowledge()
    _save_throttle(th)
    if ok:
        _journal("unpause", "drawdown level acknowledged by the owner: entries allowed again (throttle factor still applies)")
    return ok


def _reject(o, reason):
    _journal("reject", reason, research=o["pos"], price=o["pos"].get("entry_price"), gates=o["gates"], sources=o["sources"])
    return {"decision": "rejected", "reason": reason, "research_position_id": o["pos"].get("id")}


def _vol_factor(pos, o):
    """R2: vol_regime_factor from a daily ATR series when the signal carries one (sig['atr_daily'] or pos['atr_daily']); else 1.0.
    Clamped to [0, 1], so the position can only get smaller."""
    from paper_trading import risk_v3
    series = (o.get("sig") or {}).get("atr_daily") or pos.get("atr_daily")
    if not series:
        return 1.0
    return min(1.0, max(0.0, float(risk_v3.vol_regime_factor(list(series)))))


def _decide(o, now=None):
    ensure()
    s = settings()
    pos = o["pos"]
    now = now if now is not None else time.time()
    from paper_trading import kill_switch
    if kill_switch.is_active():
        return _reject(o, "kill switch active")
    if s["long_only"] and pos.get("direction") != "long":
        return _reject(o, "wallet is long-only (paper spot account; shorting is not modelled)")
    if pos.get("strategy_id") in paused():
        return _reject(o, "strategy auto-paused for the wallet")
    blocked = _p1_gate(o, s, now)                    # Prompt 1 F1-F6 (stricter only): shadow / regime / net RR / wallet pause
    if blocked is not None:
        return blocked
    hit, eq, start = daily_limit_hit()
    if hit:
        return _reject(o, f"daily loss limit: equity {eq:.2f} is {s['daily_loss_limit_pct']}% or more below today's start {start:.2f}")
    # Master plan V4 M1 (stricter only): today's net paper P&L reached the $3 mission target -> no new entries until the next UTC day.
    try:
        from paper_trading import mission
        if mission.target_reached():
            return _reject(o, f"mission target reached today (net paper P&L >= ${mission.target_usd():.2f}): no new entries until the next UTC day")
    except Exception:
        pass
    # Master plan V3 X05: a market-wide shock pauses NEW entries (stops/targets are managed elsewhere). Stricter only.
    try:
        from paper_trading import shock_watch
        shocked, why_shock = shock_watch.is_paused()
        if shocked:
            return _reject(o, why_shock if why_shock.startswith("shock_pause") else "shock_pause: " + why_shock)
    except Exception:
        pass
    # Master plan V4 X2/X3/X4/D1 (stricter only, fail-soft): stop-loss cooldown per coin, news blackout re-check, top-20 / pump
    # filter, very high futures funding (cache only, never a network call here).
    try:
        from paper_trading import entry_rules_v4 as x4r
        cutoff = datetime.fromtimestamp(now - x4r._c("x2_cooldown_max_s"), timezone.utc).isoformat()
        closed_recent = _rows("SELECT symbol, timeframe, close_reason, closed_at FROM wallet_positions WHERE wallet_id = ? AND symbol = ? "
                              "AND status = 'closed' AND closed_at >= ?", (WALLET_ID, pos["symbol"], cutoff))
        from paper_trading import futures_filter            # master plan V4 D1: crowded longs (very high perpetual funding)
        for ok_x, why_x in (x4r.x2_check(closed_recent, pos["symbol"], pos.get("timeframe"), now), x4r.x3_check(now),
                            x4r.x4_check(pos["symbol"]), futures_filter.check(pos["symbol"], pos.get("direction"), now)):
            if not ok_x:
                return _reject(o, why_x)
    except Exception:
        pass
    # Master plan V3 X12: drawdown from the equity peak. 5 % -> risk x 0.5, 8 % -> no entries until next UTC day, 12 % -> until owner ack.
    dd_factor = 1.0
    try:
        th = _load_throttle(s)
        st = th.update(eq, datetime.fromtimestamp(now, timezone.utc))
        _save_throttle(th)
        if st.get("changed") or st.get("alert"):
            _journal("pause" if not st["entries_allowed"] else "info", "drawdown_throttle: " + st["message"], research=pos,
                     gates={"drawdown_pct": st["drawdown_pct"], "level_pct": st["level_pct"], "severity": st.get("severity")})
            if st.get("alert"):
                try:
                    storage.create_paper_alert("wallet_drawdown_throttle", WALLET_ID, "MAIN_WALLET", st["message"],
                                               "critical" if st["alert"] == "CRITICAL" else "warning", _now_iso())
                except Exception:
                    pass
                try:                                      # master plan V3 X15: private-chat priority alert on a level change
                    from paper_trading import alert_hooks
                    alert_hooks.fire("Drawdown level reached", st["message"], "CRITICAL" if st["alert"] == "CRITICAL" else "WARN")
                except Exception:
                    pass
        if not st["entries_allowed"]:
            return _reject(o, "drawdown_throttle: " + st["message"])
        dd_factor = float(st["factor"])
        o["gates"] = dict(o["gates"], drawdown_pct=st["drawdown_pct"], drawdown_risk_factor=dd_factor)
    except Exception:
        dd_factor = 1.0
    # Master plan V3 X01: expired or drifted signals are refused. Fails open ONLY when the signal price/time or a current mark is missing.
    try:
        from paper_trading import risk_v3
        sg = o.get("sig") or {}
        cur = _marks.get(pos["symbol"])
        if sg.get("price") and sg.get("time"):
            cur = cur or float(sg["price"])          # no current mark: expiry is still checked, drift is not (nothing to compare)
            tf_s = risk_v3.TIMEFRAME_SECONDS.get(str(pos.get("timeframe") or ""), s["x01_expiry_s"])
            ok_sig, why_sig = risk_v3.check_signal(float(sg["price"]), float(sg["time"]), now, float(cur), sg.get("atr"),
                                                   expiry_s=min(tf_s, s["x01_expiry_s"]), max_drift_pct=s["x01_max_drift_pct"])
            if not ok_sig:
                detail = "signal older than its expiry" if why_sig == "expired" else "price moved too far from the signal price"
                return _reject(o, f"{why_sig}: {detail} (signal {float(sg['price']):.8g}, now {float(cur):.8g})")
    except Exception:
        pass
    opens = open_positions()
    if len(opens) >= s["max_open_positions"]:
        return _reject(o, f"wallet full ({len(opens)} of {s['max_open_positions']} positions open)")
    same = [p for p in opens if p["symbol"] == pos["symbol"]]
    if len(same) >= s["same_coin_cap"]:
        return _reject(o, f"same-coin cap ({s['same_coin_cap']}) reached for {pos['symbol']}")
    window = s["duplicate_window_min"] * 60
    recent = _rows("SELECT opened_at FROM wallet_positions WHERE wallet_id = ? AND symbol = ? AND side = ?",
                   (WALLET_ID, pos["symbol"], pos.get("direction")))
    for r in recent:
        try:
            if now - datetime.fromisoformat(r["opened_at"]).timestamp() < window:
                return _reject(o, f"duplicate entry guard: same coin and direction within {s['duplicate_window_min']} min")
        except Exception:
            continue
    stop = pos.get("stop_loss")
    entry = float(pos.get("entry_price") or 0)
    if not stop or entry <= 0 or stop >= entry:
        return _reject(o, "no valid stop-loss below the entry: size cannot be risk-based")
    risk_usd = eq * s["risk_per_trade_pct"] / 100 * dd_factor      # V3 X12: factor is <= 1, so only ever smaller
    # Master plan V3 R2 (stricter only): high-volatility regime -> risk x vol_regime_factor (<= 1). Any error / no ATR data -> unchanged.
    try:
        vf = _vol_factor(pos, o)
        if 0.0 <= vf < 1.0:
            risk_usd = risk_usd * vf
            o["gates"] = dict(o["gates"], vol_regime_factor=vf)
    except Exception:
        pass
    # Master plan V4 X5 (stricter only): a strategy in DECAY_WARNING trades the wallet at half risk until the warning clears.
    try:
        from paper_trading import entry_rules_v4
        f5 = entry_rules_v4.x5_factor(decay_state(), pos.get("strategy_id"))
        if f5 < 1.0:
            risk_usd = risk_usd * f5
            o["gates"] = dict(o["gates"], decay_risk_factor=f5)
    except Exception:
        pass
    fee_rate = s["fee_pct"] / 100
    free = max(0.0, cash())
    if free < s["min_notional_usd"] * (1 + fee_rate):
        return _reject(o, f"no free cash: ${free:.2f} left, all money is in open positions")
    # Fix after the first Cloud entries (6 Nov): with a tight stop the risk-based size took ~50 % of the wallet per trade, so the 3rd and
    # 4th slot could never be used. Cap: one position may use at most equity / max_open_positions (25 %). Only ever smaller, never larger.
    # Master plan V2 R4 (N1): and at most max_position_pct of equity (default 15 %), whichever is smaller.
    cap = min(eq / max(1, int(s["max_open_positions"])), eq * float(s["max_position_pct"]) / 100)

    # Master plan V3 X02: slippage = max(fixed 0.05 %, liquidity model) when the coin's 1-minute dollar volume is known (unknown volume ->
    # the fixed minimum only, so missing data never blocks; the model is a conservative assumption, not a calibrated fit).
    # Size depends on slippage and slippage on size, so iterate (slippage only ever grows, so the size only ever shrinks).
    liq = (o.get("sig") or {}).get("liq_1m_usd")
    slip = float(s["slippage_pct"])
    for _ in range(3):
        fill = entry * (1 + slip / 100)
        stop_dist = (fill - float(stop)) / fill
        if stop_dist <= 0:
            return _reject(o, "no valid stop-loss below the entry: size cannot be risk-based")
        notional = min(risk_usd / stop_dist, cap, free / (1 + fee_rate) * (1 - 1e-9), eq)   # no leverage; never below zero cash by rounding
        if not (liq and liq > 0):
            break
        try:
            from paper_trading import risk_v3
            new_slip = max(slip, risk_v3.slippage_pct(notional, liq, base_pct=s["slippage_pct"]))
        except Exception:
            break
        if new_slip <= slip + 1e-12:
            break
        slip = new_slip
    o["gates"] = dict(o["gates"], assumed_slippage_pct=round(slip, 6), liquidity_1m_usd=liq)
    # Master plan V4 X6 (stricter only): weekend (UTC) or thin 1-minute volume -> size x 0.5. Applied after the slippage estimate, so the
    # assumed slippage stays the one for the larger size (conservative).
    try:
        from paper_trading import entry_rules_v4
        f6, why6 = entry_rules_v4.x6_factor(now, liq)
        if f6 < 1.0:
            notional = notional * f6
            o["gates"] = dict(o["gates"], x6_size_factor=f6, x6_reason=why6)
    except Exception:
        pass
    if notional < s["min_notional_usd"]:
        return _reject(o, f"below the minimum notional (${notional:.2f} < ${s['min_notional_usd']:.2f})")
    # Master plan V3 R1/R3 (stricter only, never relaxes a gate): portfolio heat cap 4 % and per-cluster risk cap 2 % of equity.
    try:
        from paper_trading import risk_v3
        # Equity moves by fees/slippage between entries, so N positions at exactly 1 % risk read as 1.001 %: the check measures risk against
        # equity + 1 % (rounding allowance only; the caps themselves stay 4 % / 2 %).
        new_risk = min(risk_usd, notional * stop_dist)
        eq_basis = eq * 1.01
        ok, why = risk_v3.heat_ok([{"entry": p.get("entry_price"), "stop": p.get("stop_loss"), "qty": p.get("qty")} for p in opens],
                                  new_risk, eq_basis)
        if ok:
            ok, why = risk_v3.cluster_cap_ok([{"symbol": p["symbol"], "risk_pct": (p.get("risk_usd") or 0) / eq_basis * 100} for p in opens],
                                             pos["symbol"], new_risk / eq_basis * 100, [])
        if ok:
            # Master plan V3 X08: strategies whose daily returns correlate > 0.7 are the same bet -> their summed open risk shares ONE 2 % cap
            # (cluster_cap_ok semantics, keyed by strategy id). Fail-soft: no matrix / any error -> [] -> no extra restriction.
            from paper_trading import strategy_corr_runtime
            sclusters = strategy_corr_runtime.same_bet_clusters()
            sid = str(pos.get("strategy_id") or "")
            if sid and any(sid in c for c in sclusters):
                ok, why = risk_v3.cluster_cap_ok([{"symbol": str(p.get("strategy_id") or ""), "risk_pct": (p.get("risk_usd") or 0) / eq_basis * 100}
                                                  for p in opens], sid, new_risk / eq_basis * 100, sclusters)
                if not ok:
                    why = "same_bet_cap"
        if not ok:
            return _reject(o, f"risk limit ({why}): total open risk would be too high")
    except Exception:
        pass
    qty = notional / fill
    fee = notional * fee_rate
    wpid = uuid.uuid4().hex
    with _lock:
        with storage.get_conn() as conn:
            conn.execute(
                "INSERT INTO wallet_positions (id, wallet_id, research_position_id, strategy_id, strategy_name, validation_class, exchange, symbol, "
                "timeframe, side, entry_price, qty, notional, fee_entry, stop_loss, take_profit, risk_usd, opened_at, status) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'open')",
                (wpid, WALLET_ID, pos.get("id"), pos.get("strategy_id"), pos.get("strategy_name"), o["cls"], pos.get("exchange"), pos["symbol"],
                 pos.get("timeframe"), pos.get("direction"), fill, qty, notional, fee, float(stop), pos.get("take_profit"),
                 min(risk_usd, notional * stop_dist), datetime.fromtimestamp(now, timezone.utc).isoformat()))
        _set("cash", f"{free - notional - fee:.8f}")
        if slip > float(s["slippage_pct"]) + 1e-12:
            _set("slip:" + wpid, f"{slip:.8f}")             # V3 X02: the exit pays at least this much too
    mark(pos["symbol"], entry)
    _journal("entry", f"opened: risk {s['risk_per_trade_pct']}% of equity {eq:.2f}, stop distance {stop_dist * 100:.2f}%",
             research=pos, price=fill, qty=qty, notional=notional, fees=fee, gates=o["gates"], sources=o["sources"], wpid=wpid)
    return {"decision": "opened", "wallet_position_id": wpid, "notional": notional, "qty": qty, "fee": fee}


def on_research_close(research_pos, raw_exit_price, reason):
    """The research position closed: close the wallet's mirror position (if any) at the same market price. Never raises."""
    try:                                           # Grand Phase 3: mirror the close in LAB wallets (separate tables, never MAIN cash)
        from paper_trading import multi_wallet
        multi_wallet.on_research_close(research_pos, raw_exit_price, reason)
    except Exception:
        pass
    try:
        ensure()
        s = settings()
        rows = _rows("SELECT * FROM wallet_positions WHERE wallet_id = ? AND research_position_id = ? AND status = 'open'",
                     (WALLET_ID, research_pos.get("id")))
        for w in rows:
            slip = s["slippage_pct"]
            try:                                   # V3 X02: exit pays at least what the entry was assumed to pay (liquidity model), never less
                slip = max(slip, float(_get("slip:" + w["id"]) or 0))
            except Exception:
                pass
            px = float(raw_exit_price) * (1 - slip / 100)
            proceeds = w["qty"] * px
            fee = proceeds * s["fee_pct"] / 100
            pnl = proceeds - fee - w["notional"] - w["fee_entry"]
            with _lock:
                with storage.get_conn() as conn:
                    conn.execute("UPDATE wallet_positions SET status = 'closed', exit_price = ?, fee_exit = ?, pnl = ?, closed_at = ?, close_reason = ? "
                                 "WHERE id = ? AND status = 'open'", (px, fee, pnl, _now_iso(), reason, w["id"]))
                _set("cash", f"{cash() + proceeds - fee:.8f}")
            mark(w["symbol"], raw_exit_price)
            _journal("exit", f"closed ({reason}): pnl {pnl:+.4f}", research=research_pos, price=px, qty=w["qty"], notional=proceeds, fees=fee,
                     wpid=w["id"])
            try:                                   # master plan V3 L1: mistake tags for a losing wallet trade (fail-soft)
                if pnl < 0:
                    from paper_trading import learning_wiring
                    rp = research_pos or {}
                    learning_wiring.record_close_tags(
                        "wallet", w["id"], {"entry": w["entry_price"], "exit": px, "stop": w["stop_loss"], "target": w["take_profit"],
                                            "pnl": pnl, "exit_reason": reason, "regime": rp.get("market_state")},
                        strategy_id=w["strategy_id"], lowest=rp.get("lowest_price_seen"), highest=rp.get("highest_price_seen"))
            except Exception:
                pass
            _review_strategy(w["strategy_id"], w["strategy_name"])
            _review_wallet()                       # Prompt 1 F6: wallet-level profit factor
        maybe_start_epoch2()                       # Prompt 1 F8: the last epoch-1 position just closed -> start epoch 2
    except Exception:
        pass


def reconcile(prices=None):
    """cash + value of open positions == equity, to the cent; and cash == start - entries - fees + exits (from the rows)."""
    ensure()
    rows = _rows("SELECT * FROM wallet_positions WHERE wallet_id = ?", (WALLET_ID,))
    expected_cash = START_BALANCE
    for r in rows:
        expected_cash -= r["notional"] + r["fee_entry"]
        if r["status"] == "closed":
            expected_cash += r["qty"] * r["exit_price"] - r["fee_exit"]
    c = cash()
    prices = prices or _marks
    value = sum(r["qty"] * float(prices.get(r["symbol"], r["entry_price"])) for r in rows if r["status"] == "open")
    return {"ok": abs(expected_cash - c) < 0.005 and abs((c + value) - equity(prices)) < 0.005,
            "cash": round(c, 2), "expected_cash": round(expected_cash, 2), "open_value": round(value, 2), "equity": round(c + value, 2)}


def _reset_for_tests():
    with _lock:
        _offers.clear()
        _marks.clear()
        _ready[0] = False
        _epoch_ok[0] = None
