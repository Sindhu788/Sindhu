"""Master plan V3 L1 / L2 / X10 wiring (paper only, fail-soft, stricter-only).

Callers: storage.close_paper_position (research close) and wallet.on_research_close (wallet close) -> record_close_tags();
lesson_auto_apply.promote_candidates -> lesson_allowed(); self_check hourly loop -> run_decay_checks(); edge_report -> tag_loss_share().
Everything lives in one small table, learning_records (kind, ref, strategy_id, payload JSON). Nothing here changes the MAIN_WALLET: a lesson
needs lesson_gate == SUGGESTION AND a stored owner approval (kind 'lesson_approval'). Nothing here pauses a strategy (X10 only warns).
"""
import json
import time
import uuid

from paper_trading import learning_v3

_SCHEMA = ("CREATE TABLE IF NOT EXISTS learning_records (id TEXT PRIMARY KEY, kind TEXT NOT NULL, ref TEXT, strategy_id TEXT, "
           "payload TEXT, created_at TEXT)")
_decay_monitors = {}


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _ensure(conn):
    conn.execute(_SCHEMA)


def _put(kind, ref, strategy_id, payload, unique=True):
    from data_engine import storage
    with storage.get_conn() as conn:
        _ensure(conn)
        if unique:
            if conn.execute("SELECT 1 FROM learning_records WHERE kind = ? AND ref = ?", (kind, ref)).fetchone():
                return False
        conn.execute("INSERT INTO learning_records (id, kind, ref, strategy_id, payload, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                     (uuid.uuid4().hex, kind, ref, strategy_id, json.dumps(payload), _now()))
    return True


def _get_all(kind):
    from data_engine import storage
    with storage.get_conn() as conn:
        _ensure(conn)
        return conn.execute("SELECT ref, strategy_id, payload, created_at FROM learning_records WHERE kind = ? ORDER BY created_at",
                            (kind,)).fetchall()


# ------------------------------------------------------------------ L1
def tags_for_trade(trade, lowest=None, highest=None, assumed_slippage_pct=0.05):
    """trade: {entry, exit, stop, target, pnl, exit_reason, ...}. The stored path is only the price extremes (no bars), so the path
    arguments are [lowest]/[highest]; tags that need real bars (STOP_TOO_TIGHT) stay off - fewer tags, never invented causes."""
    ph = [highest] if highest else []
    pl = [lowest] if lowest else []
    return learning_v3.mistake_tags(trade, ph, pl, (), assumed_slippage_pct=assumed_slippage_pct)


def record_close_tags(kind, position_id, trade, strategy_id=None, lowest=None, highest=None):
    """kind: 'research' or 'wallet'. Stores the tags of a closed LOSING trade once. Never raises."""
    try:
        if not position_id or trade.get("pnl") is None:
            return None
        tags = tags_for_trade(trade, lowest, highest, trade.get("assumed_slippage_pct") or 0.05)
        if not tags:
            return []
        _put("mistake_tags", f"{kind}:{position_id}", strategy_id, {"tags": tags, "pnl": trade["pnl"]})
        return tags
    except Exception:
        return None


def tag_loss_share():
    """{"share": {tag: fraction of losing trades}, "n_losses": int} over stored tags (research + wallet, as separate rows)."""
    try:
        lists = [json.loads(r[2]).get("tags") or [] for r in _get_all("mistake_tags")]
        share, n = learning_v3.loss_share_by_tag(lists)
        return {"share": share, "n_losses": n}
    except Exception:
        return {"share": {}, "n_losses": 0}


# ------------------------------------------------------------------ L2
def lesson_key(strategy_id, symbol, market_state, session):
    return f"{strategy_id}|{symbol}|{market_state}|{session}"


def approve_lesson(key, approved_by):
    """Owner action (the caller must have verified the owner). Stores the approval; the lesson still has to pass the gate."""
    if not approved_by:
        return False
    return _put("lesson_approval", key, None, {"approved_by": approved_by})


def _approved(key):
    return any(r[0] == key for r in _get_all("lesson_approval"))


def lesson_allowed(strategy_id, symbol, market_state, session):
    """True only when lesson_gate(...) == SUGGESTION AND the owner approved this exact lesson. Any error -> False (stricter)."""
    try:
        from data_engine import storage
        key = lesson_key(strategy_id, symbol, market_state, session)
        closed = storage.list_closed_paper_positions(limit=5000, strategy_id=strategy_id)
        base = [float(t["pnl_pct"]) for t in closed if t.get("pnl_pct") is not None]
        cond = [float(t["pnl_pct"]) for t in closed if t.get("pnl_pct") is not None and t.get("symbol") == symbol
                and t.get("market_state") == market_state and t.get("session") == session]
        gate = learning_v3.lesson_gate(cond, base)
        if gate["status"] != "SUGGESTION":
            return False
        _put("lesson_suggestion", key, strategy_id, {"n": gate["n"], "effect": gate["effect"]})   # visible to the owner for review
        applied, _why = learning_v3.apply_lesson(gate, "owner" if _approved(key) else None)
        return bool(applied)
    except Exception:
        return False


# ------------------------------------------------------------------ X10
def run_decay_checks(closed_trades=None, alert=None):
    """One DecayMonitor per strategy from closed trades (oldest first). DECAY_WARNING -> alert (once per OK->WARNING change) and
    V4 X5 in the wallet (risk x 0.5, then pause for MAIN_WALLET)."""
    out = {}
    try:
        if closed_trades is None:
            from data_engine import storage
            closed_trades = list(reversed(storage.list_closed_paper_positions(limit=20000)))
        by = {}
        for t in closed_trades:
            if t.get("strategy_id") and t.get("pnl_pct") is not None:
                by.setdefault(t["strategy_id"], []).append(float(t["pnl_pct"]))
        if alert is None:
            from paper_trading import alert_hooks
            alert = alert_hooks.fire
        for sid, rets in by.items():
            mon = _decay_monitors.setdefault(sid, learning_v3.DecayMonitor())
            prev = getattr(mon, "_last_status", None)
            res = mon.check(rets)
            out[sid] = res
            mon._last_status = res["status"]
            if res["status"] == "DECAY_WARNING" and prev != "DECAY_WARNING":
                try:
                    alert(f"Strategy decay warning: {sid}",
                          f"Recent profit factor {res.get('recent_pf')} vs long-run {res.get('long_pf')} over {res['n']} trades. "
                          "MAIN_WALLET risk for this strategy is halved; it is paused for the wallet if the warning stays or gets worse "
                          "(research book unchanged).", "WARN")
                except Exception:
                    pass
            try:                                   # master plan V4 X5: halve -> pause for MAIN_WALLET (never un-paused automatically)
                from paper_trading import wallet
                wallet.note_decay(sid, res, alert=alert)
            except Exception:
                pass
    except Exception:
        pass
    return out
