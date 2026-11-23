"""Grand Phase 3: several PAPER wallets. MAIN_WALLET stays exactly what it is (paper_trading/wallet.py, its own tables and state, untouched); this module
adds LAB wallets in NEW tables only (additive migration, reversible: see scripts/grand_phase3_rollback.py):

  wallets, wallet_settings, wallet_strategies, lab_positions, lab_journal      (+ the existing config_change_log for every change)

A LAB wallet is an experiment ("experiment - not trusted"): it may hold any strategy, including FAILED / shadow ones, has its own cash, its own limits
(paper_trading/limits_v5.py, inside hard floors and ceilings), its own exit profile name (default "none") and its own auto-pause. It never reads or
writes MAIN_WALLET cash, positions or journal, and nothing here ever promotes a strategy to MAIN. LAB trades mirror the research position (same signal,
same stop and target) and close when it closes."""
import json
import re
import threading
import uuid
from datetime import datetime, timezone

from data_engine import storage

MAIN_ID = "MAIN_WALLET"
MAX_LAB_WALLETS = 10
LAB_BALANCE_RANGE = (10.0, 10000.0)
LABEL_LAB = "experiment - not trusted"
SHORT_BORROW_PCT_PER_DAY = 0.03      # GGM W5: simulated short = borrow / funding cost per day on the notional (no spot short exists)
SHORT_LABEL = "simulated short (not spot)"
_lock = threading.RLock()
_ready = [None]

_DDL = [
    """CREATE TABLE IF NOT EXISTS wallets (
        id TEXT PRIMARY KEY, name TEXT, wtype TEXT, start_balance REAL, cash REAL, status TEXT, exit_profile TEXT, created_at TEXT,
        paused_at TEXT, paused_why TEXT, note TEXT)""",
    """CREATE TABLE IF NOT EXISTS wallet_settings (wallet_id TEXT, k TEXT, v TEXT, PRIMARY KEY (wallet_id, k))""",
    """CREATE TABLE IF NOT EXISTS wallet_strategies (wallet_id TEXT, strategy_id TEXT, PRIMARY KEY (wallet_id, strategy_id))""",
    """CREATE TABLE IF NOT EXISTS lab_positions (
        id TEXT PRIMARY KEY, wallet_id TEXT, research_position_id TEXT, strategy_id TEXT, strategy_name TEXT, symbol TEXT, timeframe TEXT, side TEXT,
        entry_price REAL, qty REAL, notional REAL, fee_entry REAL, stop_loss REAL, take_profit REAL, risk_usd REAL, opened_at TEXT, status TEXT,
        exit_price REAL, fee_exit REAL, pnl REAL, closed_at TEXT, close_reason TEXT)""",
    """CREATE TABLE IF NOT EXISTS lab_journal (
        id TEXT PRIMARY KEY, wallet_id TEXT, created_at TEXT, event TEXT, code TEXT, strategy_id TEXT, symbol TEXT, reason TEXT)""",
]
NEW_TABLES = ("wallets", "wallet_settings", "wallet_strategies", "lab_positions", "lab_journal")


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _rows(sql, params=()):
    with storage.get_conn() as conn:
        cur = conn.execute(sql, params)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
    return [dict(zip(cols, r)) for r in rows]


def _exec(sql, params=()):
    with storage.get_conn() as conn:
        conn.execute(sql, params)


def _identity():
    try:
        from paper_trading import wallet
        return wallet._db_identity()
    except Exception:
        return "x"


def ensure():
    """Create the new tables and the MAIN row once per database (idempotent). MAIN's own data is not copied or changed: the row only records that the
    wallet exists; its cash and positions stay in the wallet tables."""
    ident = _identity()
    with _lock:
        if _ready[0] == ident:
            return
        with storage.get_conn() as conn:
            for stmt in _DDL:
                conn.execute(stmt)
        if not _rows("SELECT id FROM wallets WHERE id = ?", (MAIN_ID,)):
            from paper_trading import wallet
            _exec("INSERT INTO wallets (id, name, wtype, start_balance, cash, status, exit_profile, created_at, note) VALUES (?,?,?,?,?,?,?,?,?)",
                  (MAIN_ID, "MAIN_WALLET", "MAIN", wallet.START_BALANCE, None, "active", "none", _now(), "the real paper wallet: Prompt 1 gates, validated strategies only"))
        _ready[0] = ident


# ------------------------------------------------------------------ wallets
def get_wallet(wallet_id):
    ensure()
    r = _rows("SELECT * FROM wallets WHERE id = ?", (wallet_id,))
    return r[0] if r else None


def list_wallets(include_archived=False):
    ensure()
    rows = _rows("SELECT * FROM wallets ORDER BY CASE wtype WHEN 'MAIN' THEN 0 ELSE 1 END, created_at")
    return [r for r in rows if include_archived or r["status"] != "archived"]


def strategies_of(wallet_id):
    return sorted(r["strategy_id"] for r in _rows("SELECT strategy_id FROM wallet_strategies WHERE wallet_id = ?", (wallet_id,)))


def known_strategy_ids():
    from paper_trading import strategy_switch
    return set(strategy_switch._all_ids())


def create_wallet(name, start_balance, strategies=None, exit_profile="none", actor="owner"):
    """New LAB wallet. MAIN cannot be created (there is exactly one)."""
    ensure()
    name = str(name or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{2,39}", name):
        raise ValueError("naam 3-40 characters: letters, numbers, space, _ -")
    if name.upper().replace(" ", "_") in ("MAIN", "MAIN_WALLET"):
        raise ValueError("ye naam MAIN ke liye reserved hai")
    try:
        bal = float(start_balance)
    except (TypeError, ValueError):
        raise ValueError("starting balance number chahiye")
    lo, hi = LAB_BALANCE_RANGE
    if not (lo <= bal <= hi) or bal != bal:
        raise ValueError(f"starting balance {lo:g} se {hi:g} USD ke beech (paper)")
    from paper_trading import exit_profiles
    if not exit_profiles.allowed_for("LAB", exit_profile or "none"):
        raise ValueError("unknown exit profile")
    ids = list(dict.fromkeys(strategies or []))
    bad = [i for i in ids if i not in known_strategy_ids()]
    if bad:
        raise ValueError("unknown strategy: " + ", ".join(bad[:3]))
    with _lock:
        labs = [w for w in list_wallets(include_archived=True) if w["wtype"] == "LAB"]
        if len([w for w in labs if w["status"] != "archived"]) >= MAX_LAB_WALLETS:
            raise ValueError(f"zyada se zyada {MAX_LAB_WALLETS} LAB wallets")
        if any(w["name"].lower() == name.lower() for w in labs if w["status"] != "archived"):
            raise ValueError("is naam ka wallet pehle se hai")
        wid = "LAB-" + uuid.uuid4().hex[:8]
        _exec("INSERT INTO wallets (id, name, wtype, start_balance, cash, status, exit_profile, created_at, note) VALUES (?,?,?,?,?,?,?,?,?)",
              (wid, name, "LAB", bal, bal, "active", exit_profile or "none", _now(), LABEL_LAB))
        for sid in ids:
            _exec("INSERT INTO wallet_strategies (wallet_id, strategy_id) VALUES (?, ?)", (wid, sid))
    _event(wid, "created", "created", f"LAB wallet created by {actor}: balance {bal:g}, {len(ids)} strategies")
    try:
        storage.record_config_change(f"wallet:{wid}:created", "", json.dumps({"name": name, "balance": bal, "strategies": ids}), "neutral", True, actor, "LAB wallet created", _now())
    except Exception:
        pass
    return get_wallet(wid)


def _lab_only(wallet_id):
    w = get_wallet(wallet_id)
    if not w:
        raise KeyError("unknown wallet")
    if w["wtype"] != "LAB":
        raise PermissionError("MAIN_WALLET mein ye badlav nahi ho sakta")
    return w


def set_strategies(wallet_id, strategy_ids, actor="owner"):
    w = _lab_only(wallet_id)
    ids = list(dict.fromkeys(strategy_ids or []))
    bad = [i for i in ids if i not in known_strategy_ids()]
    if bad:
        raise ValueError("unknown strategy: " + ", ".join(bad[:3]))
    old = strategies_of(wallet_id)
    with _lock:
        _exec("DELETE FROM wallet_strategies WHERE wallet_id = ?", (wallet_id,))
        for sid in ids:
            _exec("INSERT INTO wallet_strategies (wallet_id, strategy_id) VALUES (?, ?)", (wallet_id, sid))
    storage.record_config_change(f"wallet:{wallet_id}:strategies", json.dumps(old), json.dumps(sorted(ids)), "neutral", True, actor, "LAB strategy selection", _now())
    return strategies_of(w["id"])


def set_exit_profile(wallet_id, profile, actor="owner"):
    from paper_trading import exit_profiles
    w = get_wallet(wallet_id)
    if not w:
        raise KeyError("unknown wallet")
    if not exit_profiles.allowed_for(w["wtype"], profile):
        raise ValueError("MAIN_WALLET mein exit profile 'none' hi rehta hai" if w["wtype"] == "MAIN" else "unknown exit profile")
    _exec("UPDATE wallets SET exit_profile = ? WHERE id = ?", (profile, wallet_id))
    storage.record_config_change(f"wallet:{wallet_id}:exit_profile", w.get("exit_profile") or "none", profile, "neutral", True, actor, "exit profile selected", _now())
    return profile


def archive_wallet(wallet_id, actor="owner"):
    w = _lab_only(wallet_id)
    if open_positions(wallet_id):
        raise ValueError("pehle khule trades band hone dein")
    _exec("UPDATE wallets SET status = 'archived' WHERE id = ?", (wallet_id,))
    storage.record_config_change(f"wallet:{wallet_id}:status", w["status"], "archived", "neutral", True, actor, "LAB wallet archived (data kept)", _now())


def pause_wallet(wallet_id, why="paused by the owner", actor="owner"):
    _lab_only(wallet_id)
    _exec("UPDATE wallets SET status = 'paused', paused_at = ?, paused_why = ? WHERE id = ?", (_now(), why, wallet_id))
    storage.record_config_change(f"wallet:{wallet_id}:status", "active", "paused", "stricter", True, actor, why, _now())


def resume_wallet(wallet_id, actor="owner"):
    _lab_only(wallet_id)
    _exec("UPDATE wallets SET status = 'active', paused_at = NULL, paused_why = NULL WHERE id = ?", (wallet_id,))
    storage.record_config_change(f"wallet:{wallet_id}:status", "paused", "active", "neutral", True, actor, "resumed by the owner", _now())


# ------------------------------------------------------------------ limits of a LAB wallet (storage side; validation is in limits_v5)
def lab_limits(wallet_id):
    from paper_trading import limits_v5
    ensure()
    out = limits_v5.defaults("LAB")
    for r in _rows("SELECT k, v FROM wallet_settings WHERE wallet_id = ?", (wallet_id,)):
        try:
            out[r["k"]] = json.loads(r["v"])
        except Exception:
            continue
    return out


def save_lab_limits(wallet_id, values):
    with _lock:
        for k, v in values.items():
            _exec("DELETE FROM wallet_settings WHERE wallet_id = ? AND k = ?", (wallet_id, k))
            _exec("INSERT INTO wallet_settings (wallet_id, k, v) VALUES (?, ?, ?)", (wallet_id, k, json.dumps(v)))


def clear_lab_limits(wallet_id):
    _exec("DELETE FROM wallet_settings WHERE wallet_id = ?", (wallet_id,))


# ------------------------------------------------------------------ journal ("why not taken" included)
def _event(wallet_id, event, code, reason, strategy_id=None, symbol=None):
    try:
        _exec("INSERT INTO lab_journal (id, wallet_id, created_at, event, code, strategy_id, symbol, reason) VALUES (?,?,?,?,?,?,?,?)",
              (uuid.uuid4().hex, wallet_id, _now(), event, code, strategy_id, symbol, str(reason)[:300]))
    except Exception:
        pass


def open_positions(wallet_id):
    return _rows("SELECT * FROM lab_positions WHERE wallet_id = ? AND status = 'open' ORDER BY opened_at", (wallet_id,))


def closed_positions(wallet_id, limit=None):
    q = "SELECT * FROM lab_positions WHERE wallet_id = ? AND status = 'closed' ORDER BY closed_at"
    rows = _rows(q, (wallet_id,))
    return rows[-limit:] if limit else rows


def _marks():
    try:
        from paper_trading import wallet
        return wallet._marks
    except Exception:
        return {}


def equity(wallet_id):
    w = get_wallet(wallet_id)
    marks = _marks()
    total = float(w["cash"] or 0)
    for p in open_positions(wallet_id):
        m = float(marks.get(p["symbol"], p["entry_price"]))
        total += (float(p["notional"]) + (float(p["entry_price"]) - m) * float(p["qty"])) if str(p.get("side") or "long") == "short" else p["qty"] * m
    return total


def _day_pnl_closed(wallet_id):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return sum(float(p["pnl"] or 0) for p in closed_positions(wallet_id) if str(p["closed_at"] or "").startswith(today))


# ------------------------------------------------------------------ the LAB trade path
def _net_rr(entry, stop, target, cost_pct):
    c = entry * cost_pct / 100
    d = entry - stop + c
    return (target - entry - c) / d if d > 0 else 0.0


def _net_rr_short(entry, stop, target, cost_pct):
    c = entry * cost_pct / 100
    d = stop - entry + c
    return (entry - target - c) / d if d > 0 else 0.0


def on_offer(research_pos, snapshot=None, now=None):
    """Called (fail-soft) by wallet.offer for every research position that was opened. Each active LAB wallet that holds this strategy decides on its
    own limits; a refusal is journaled with a code (the 'why not taken' count). Never raises, never touches MAIN."""
    try:
        ensure()
        sid = research_pos.get("strategy_id")
        labs = _rows("SELECT w.* FROM wallets w JOIN wallet_strategies s ON s.wallet_id = w.id WHERE w.wtype = 'LAB' AND w.status = 'active' AND s.strategy_id = ?", (sid,))
        for w in labs:
            try:
                _offer_to(w, research_pos, snapshot or {}, now)
            except Exception as e:                       # one wallet failing must not hide the others
                _event(w["id"], "skip", "error", type(e).__name__, sid, research_pos.get("symbol"))
    except Exception:
        pass
    try:                                                 # Mobile P3: the five backtest-bucket LAB wallets (own lab_wallet_* tables only)
        from paper_trading import lab_buckets
        lab_buckets.on_signal(research_pos, now)
    except Exception:
        pass


def _offer_to(w, pos, snap, now=None):
    wid, sid, sym = w["id"], pos.get("strategy_id"), pos.get("symbol")
    lim = lab_limits(wid)

    def skip(code, why):
        _event(wid, "skip", code, why, sid, sym)
        return None
    try:                                                 # Web LAB: owner's per-strategy pause, then the shared LAB risk gate (decay pause, emergency stop, regime)
        from paper_trading import lab_web
        blk = lab_web.entry_block(wid, sid)
    except Exception:
        blk = None
    if blk:
        return skip(blk[0], blk[1])
    side = str(pos.get("direction") or pos.get("side") or "long").lower()
    short = side not in ("long", "buy")
    if short and not shorts_allowed(wid):
        return skip("long_only", "short signal: LAB wallets are long-only (spot) unless simulated shorts are switched on")
    if (w.get("exit_profile") or "none") == "cooldown_6_bars":
        try:
            from paper_trading import lab_exits
            if lab_exits.in_cooldown(wid, sym, now):
                return skip("cooldown", "cooldown after a losing trade on this coin (exit profile cooldown_6_bars)")
        except Exception:
            pass
    size_mult = 1.0
    try:
        from paper_trading import grand_risk, lab_web
        g_ok, g_mult, g_why = grand_risk.lab_gate(wid, sid, "short" if short else "long", now)
        if not g_ok:
            return skip(lab_web.gate_code(g_why), g_why)
        size_mult = max(0.0, min(1.0, float(g_mult)))
    except Exception:
        size_mult = 1.0
    if pos.get("timeframe") not in lim["allowed_timeframes"]:
        return skip("timeframe", f"timeframe {pos.get('timeframe')} is not in this wallet's allowed list")
    allow = [str(x).upper() for x in lim["coin_allowlist"]]
    if allow and str(sym).upper() not in allow:
        return skip("coin", "coin is not on this wallet's allowlist")
    if lim["regime_gate"]:
        from paper_trading import p1_gates as g
        if g.ENABLED:
            ok, code, reason, _in = g.check_regime(pos.get("exchange"), sym, pos.get("market_state") or snap.get("market_state"), now)
            if not ok:
                return skip("regime", reason or code)
    entry, stop, target = float(pos.get("entry_price") or 0), pos.get("stop_loss"), pos.get("take_profit")
    if short:
        if entry <= 0 or not stop or not target or float(stop) <= entry or float(target) >= entry:
            return skip("levels", "signal has no valid stop/target for a short")
    elif entry <= 0 or not stop or not target or float(stop) >= entry:
        return skip("levels", "signal has no valid stop/target for a long")
    stop, target = float(stop), float(target)
    cost = 2 * (lim["fee_pct"] + lim["slippage_pct"])
    rr = _net_rr(entry, stop, target, cost) if not short else _net_rr_short(entry, stop, target, cost)
    if rr < lim["min_net_rr"] - 1e-9:
        return skip("rr", f"net RR {rr:.2f} is below this wallet's minimum {lim['min_net_rr']:g}")
    with _lock:
        w = get_wallet(wid)
        if w["status"] != "active":
            return None
        opn = open_positions(wid)
        if len(opn) >= int(lim["max_open_positions"]):
            return skip("max_positions", f"{len(opn)} positions already open")
        if any(p["symbol"] == sym for p in opn):
            return skip("same_coin", "this wallet already holds this coin")
        eq = equity(wid)
        if _day_pnl_closed(wid) <= -eq * lim["daily_loss_limit_pct"] / 100:
            return skip("daily_loss", "today's loss limit of this wallet is hit")
        fill = entry * (1 + (-1 if short else 1) * lim["slippage_pct"] / 100)
        per_unit = (stop - fill) if short else (fill - stop)
        if per_unit <= 0:
            return skip("levels", "stop is on the wrong side of the fill price")
        risk_usd = eq * lim["risk_per_trade_pct"] / 100 * size_mult
        qty = risk_usd / per_unit
        notional = min(qty * fill, eq * lim["max_position_pct"] / 100, float(w["cash"]) / (1 + lim["fee_pct"] / 100))
        if notional < lim["min_notional_usd"]:
            return skip("min_size", f"size {notional:.2f} USD is below the minimum {lim['min_notional_usd']:g}")
        qty = notional / fill
        fee = notional * lim["fee_pct"] / 100
        pid = "LP-" + uuid.uuid4().hex[:10]
        _exec("INSERT INTO lab_positions (id, wallet_id, research_position_id, strategy_id, strategy_name, symbol, timeframe, side, entry_price, qty, notional, fee_entry, "
              "stop_loss, take_profit, risk_usd, opened_at, status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (pid, wid, pos.get("id"), sid, pos.get("strategy_name"), sym, pos.get("timeframe"), "short" if short else "long", fill, qty, notional, fee, stop, target,
               qty * per_unit, _now(), "open"))
        _exec("UPDATE wallets SET cash = ? WHERE id = ?", (float(w["cash"]) - notional - fee, wid))     # a short reserves the notional as collateral
    _event(wid, "entry", "entry", f"opened {sym} {notional:.2f} USD{' (' + SHORT_LABEL + ')' if short else ''}, net RR {rr:.2f}", sid, sym)
    return pid


def on_research_close(research_pos, raw_exit_price, reason):
    """Mirror the close of the research position in every LAB wallet that holds it. Never raises, never touches MAIN."""
    try:
        ensure()
        for p in _rows("SELECT * FROM lab_positions WHERE research_position_id = ? AND status = 'open'", (research_pos.get("id"),)):
            lim = lab_limits(p["wallet_id"])
            px, back, fee, pnl = close_numbers(p, raw_exit_price, lim)
            with _lock:
                _exec("UPDATE lab_positions SET status = 'closed', exit_price = ?, fee_exit = ?, pnl = ?, closed_at = ?, close_reason = ? WHERE id = ? AND status = 'open'",
                      (px, fee, pnl, _now(), reason, p["id"]))
                w = get_wallet(p["wallet_id"])
                _exec("UPDATE wallets SET cash = ? WHERE id = ?", (float(w["cash"]) + back, p["wallet_id"]))
            _event(p["wallet_id"], "exit", "exit", f"closed ({reason}): pnl {pnl:+.4f}", p["strategy_id"], p["symbol"])
            _review_wallet(p["wallet_id"])
    except Exception:
        pass
    try:                                                 # Mobile P3: mirror the close in the backtest-bucket LAB wallets
        from paper_trading import lab_buckets
        lab_buckets.on_close(research_pos, raw_exit_price, reason)
    except Exception:
        pass


def shorts_allowed(wallet_id):
    """GGM W5: simulated shorts need BOTH the global flag w5_lab_shorts (default OFF) and the wallet setting allow_shorts = 1."""
    try:
        from paper_trading import grand_risk
        if not grand_risk.flag("w5_lab_shorts"):
            return False
    except Exception:
        return False
    r = _rows("SELECT v FROM wallet_settings WHERE wallet_id = ? AND k = 'allow_shorts'", (wallet_id,))
    return bool(r and str(r[0]["v"]) in ("1", "true", "on"))


def set_allow_shorts(wallet_id, on, actor="owner"):
    _lab_only(wallet_id)
    _exec("DELETE FROM wallet_settings WHERE wallet_id = ? AND k = 'allow_shorts'", (wallet_id,))
    _exec("INSERT INTO wallet_settings (wallet_id, k, v) VALUES (?, 'allow_shorts', ?)", (wallet_id, "1" if on else "0"))
    storage.record_config_change(f"wallet:{wallet_id}:allow_shorts", "", "1" if on else "0", "neutral", True, actor, SHORT_LABEL, _now())


def _held_days(p):
    try:
        o = datetime.strptime(str(p["opened_at"])[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        return max(0.0, (datetime.now(timezone.utc) - o).total_seconds() / 86400)
    except Exception:
        return 0.0


def close_numbers(p, raw_exit_price, lim):
    """(exit fill, cash back, exit fee, pnl) for a LAB close. Long: sell at price - slippage. Simulated short: buy back at price + slippage,
    minus the borrow / funding cost for the days held; the reserved notional comes back."""
    q, notional, fee_in = float(p["qty"]), float(p["notional"]), float(p["fee_entry"])
    if str(p.get("side") or "long") == "short":
        px = float(raw_exit_price) * (1 + lim["slippage_pct"] / 100)
        fee = q * px * lim["fee_pct"] / 100
        borrow = notional * SHORT_BORROW_PCT_PER_DAY / 100 * _held_days(p)
        gross = (float(p["entry_price"]) - px) * q
        back = notional + gross - fee - borrow
        return px, back, fee + borrow, gross - fee - borrow - fee_in
    px = float(raw_exit_price) * (1 - lim["slippage_pct"] / 100)
    proceeds = q * px
    fee = proceeds * lim["fee_pct"] / 100
    return px, proceeds - fee, fee, proceeds - fee - notional - fee_in


def stats(trades):
    pnl = [float(t["pnl"] or 0) for t in trades]
    wins, losses = sum(x for x in pnl if x > 0), -sum(x for x in pnl if x < 0)
    return {"closed_trades": len(pnl), "win_pct": round(100 * sum(1 for x in pnl if x > 0) / len(pnl), 1) if pnl else None,
            "profit_factor": round(wins / losses, 3) if losses > 0 else None, "net_pnl": round(sum(pnl), 4)}


def _review_wallet(wallet_id):
    """Per-wallet auto-pause: after N closed trades, profit factor below the wallet's threshold -> paused until the owner resumes."""
    w = get_wallet(wallet_id)
    if not w or w["status"] != "active":
        return
    lim = lab_limits(wallet_id)
    tr = closed_positions(wallet_id)
    if len(tr) < int(lim["auto_pause_min_trades"]):
        return
    pf = stats(tr)["profit_factor"]
    if pf is not None and pf < lim["auto_pause_pf_below"]:
        pause_wallet(wallet_id, f"auto-pause: profit factor {pf:.2f} < {lim['auto_pause_pf_below']:g} after {len(tr)} trades", actor="system")


def reconcile(wallet_id):
    """cash + open cost == start + closed pnl (to the cent)."""
    w = get_wallet(wallet_id)
    rows = _rows("SELECT * FROM lab_positions WHERE wallet_id = ?", (wallet_id,))
    expected = float(w["start_balance"])
    for r in rows:
        expected -= r["notional"] + r["fee_entry"]
        if r["status"] == "closed":
            if str(r.get("side") or "long") == "short":              # fee_exit includes the borrow cost for a simulated short
                expected += r["notional"] + (r["entry_price"] - r["exit_price"]) * r["qty"] - r["fee_exit"]
            else:
                expected += r["qty"] * r["exit_price"] - r["fee_exit"]
    return {"ok": abs(expected - float(w["cash"])) < 0.005, "cash": round(float(w["cash"]), 4), "expected_cash": round(expected, 4)}


# ------------------------------------------------------------------ views
def _curve(w, trades):
    pts, bal = [], float(w["start_balance"])
    pts.append({"t": w["created_at"], "equity": round(bal, 4)})
    for t in trades:
        bal += float(t["pnl"] or 0)
        pts.append({"t": t["closed_at"], "equity": round(bal, 4)})
    peak, dd = 0.0, 0.0
    for p in pts:
        peak = max(peak, p["equity"])
        dd = max(dd, (peak - p["equity"]) / peak * 100 if peak else 0)
    return pts, round(dd, 2)


def summary(wallet_id):
    w = get_wallet(wallet_id)
    if not w:
        raise KeyError("unknown wallet")
    if w["wtype"] == "MAIN":
        from paper_trading import wallet
        s = wallet.summary()
        idle = s.get("idle") or {}
        paused = s.get("wallet_paused")
        return {"id": MAIN_ID, "name": "MAIN_WALLET", "type": "MAIN", "label": "real paper wallet: all Prompt 1 gates", "start_balance": s["start_balance"], "equity": s["equity"],
                "cash": s["cash"], "pnl": round(s["equity"] - s["start_balance"], 2), "open_positions": s["open_positions"], "closed_trades": s["closed_trades"],
                "status": "paused" if paused else "active", "state": idle.get("state"), "state_reason": idle.get("reason"), "exit_profile": "none",
                "strategies": None, "strategies_note": "MAIN uses only validation-passed strategies (gates F1-F8)"}
    tr = closed_positions(wallet_id)
    eq = equity(wallet_id)
    return {"id": w["id"], "name": w["name"], "type": "LAB", "label": LABEL_LAB, "start_balance": w["start_balance"], "equity": round(eq, 2), "cash": round(float(w["cash"]), 2),
            "pnl": round(eq - w["start_balance"], 2), "open_positions": len(open_positions(wallet_id)), "closed_trades": len(tr), "status": w["status"],
            "state": "PAUSED" if w["status"] == "paused" else "ACTIVE", "state_reason": w.get("paused_why"), "exit_profile": w["exit_profile"], "strategies": strategies_of(wallet_id)}


def all_summaries():
    out = []
    for w in list_wallets():
        try:
            out.append(summary(w["id"]))
        except Exception:
            continue
    return out


def dashboard(wallet_id):
    w = get_wallet(wallet_id)
    if not w:
        raise KeyError("unknown wallet")
    base = summary(wallet_id)
    if w["wtype"] == "MAIN":
        from paper_trading import wallet
        closed = wallet.closed_positions()
        tr = [{"pnl": p["pnl"], "closed_at": p["closed_at"]} for p in closed]
        curve, dd = _curve({"start_balance": wallet.START_BALANCE, "created_at": wallet._get("created_at")}, sorted(tr, key=lambda x: str(x["closed_at"])))
        st = stats(tr)
        opn = [{k: p.get(k) for k in ("symbol", "strategy_id", "entry_price", "qty", "notional", "stop_loss", "take_profit", "opened_at")} for p in wallet.open_positions()]
        trades = [{k: p.get(k) for k in ("symbol", "strategy_id", "entry_price", "exit_price", "pnl", "opened_at", "closed_at", "close_reason")} for p in closed[-100:][::-1]]
        why = wallet.gate_stats()
        return dict(base, stats=st, max_drawdown_pct=dd, equity_curve=curve, open=opn, trades=trades, why_not_taken={"shadow": why.get("shadow"), "rejected": why.get("rejected")},
                    limits=get_limits_safe("MAIN_WALLET"))
    tr = closed_positions(wallet_id)
    curve, dd = _curve(w, tr)
    why = {}
    for r in _rows("SELECT code, COUNT(*) AS n FROM lab_journal WHERE wallet_id = ? AND event = 'skip' GROUP BY code", (wallet_id,)):
        why[r["code"]] = r["n"]
    marks = _marks()
    opn = [dict({k: p.get(k) for k in ("symbol", "strategy_id", "entry_price", "qty", "notional", "stop_loss", "take_profit", "opened_at")},
                unrealized=round(p["qty"] * (float(marks.get(p["symbol"], p["entry_price"])) - p["entry_price"]), 4)) for p in open_positions(wallet_id)]
    trades = [{k: p.get(k) for k in ("symbol", "strategy_id", "entry_price", "exit_price", "pnl", "opened_at", "closed_at", "close_reason")} for p in tr[-100:][::-1]]
    journal = _rows("SELECT created_at, event, code, symbol, reason FROM lab_journal WHERE wallet_id = ? ORDER BY created_at DESC LIMIT 40", (wallet_id,))
    return dict(base, stats=stats(tr), max_drawdown_pct=dd, equity_curve=curve, open=opn, trades=trades, why_not_taken=why, journal=journal, limits=get_limits_safe(wallet_id),
                paused_why=w.get("paused_why"), reconcile=reconcile(wallet_id))


def get_limits_safe(wallet_id):
    try:
        from paper_trading import limits_v5
        return limits_v5.get_limits(wallet_id)
    except Exception:
        return {}


def main_snapshot():
    """Totals used to prove the migration changed nothing: cash, position counts and sums, journal count (reads MAIN only)."""
    from paper_trading import wallet
    wallet.ensure()
    pos = _rows("SELECT status, COUNT(*) AS n, SUM(notional) AS notional, SUM(pnl) AS pnl FROM wallet_positions GROUP BY status")
    jr = _rows("SELECT COUNT(*) AS n FROM wallet_journal")
    return {"cash": wallet._get("cash"), "positions": {r["status"]: {"n": r["n"], "notional": r["notional"], "pnl": r["pnl"]} for r in pos},
            "journal_rows": jr[0]["n"] if jr else 0, "epoch": wallet._get("epoch")}
