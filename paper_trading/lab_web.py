"""Web LAB wallets (owner dashboard). PAPER ONLY. One read/write layer over the TWO LAB systems:

  auto   LAB-1..LAB-5  research groups from a frozen backtest snapshot (paper_trading/lab_buckets.py, lab_wallet_* tables)
  custom LAB-xxxxxxxx  owner-made experiment wallets (paper_trading/multi_wallet.py, wallets / wallet_strategies / lab_positions)

No new tables: per-strategy pauses live in lab_control_state (key "spause:<wallet>:<strategy>"), skip reasons in lab_journal, every owner change in
the append-only config_change_log. MAIN_WALLET is never a valid target here: every write path rejects it (PermissionError -> 403) and the API audits
the attempt. Nothing here reads or writes MAIN's cash, positions, gates or epoch, and nothing promotes a strategy to MAIN."""
import csv
import io
import json
import os
import re
import threading
import time
from collections import deque
from datetime import datetime, timedelta, timezone

from paper_trading import lab_buckets as LB, multi_wallet as MW

MAIN_ID = "MAIN_WALLET"
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{2,39}$")
RESERVED = {"MAIN", "MAIN_WALLET", "MAIN-WALLET"} | {w.upper() for w in LB.WALLET_IDS}
BAL_MIN, BAL_MAX = 10.0, 10000.0
MAX_CUSTOM = MW.MAX_LAB_WALLETS
DISCLAIMER_HI = ("LAB = experiment. In strategies ne test pass nahi kiya. Is wallet ke nateeje kuch sabit nahi karte. MAIN par koi asar nahi.")
DISCLAIMER_EN = ("LAB = experiment. These strategies did not pass validation. Results here prove nothing. MAIN is not affected.")
MAIN_EXPLAIN_HI = ("MAIN sirf un strategies se trade karta hai jo saare tests pass karein. Abhi 0 strategies pass hain, isliye trades nahi khul rahe. "
                   "Ye design hai, bug nahi.")
MAIN_EXPLAIN_EN = ("MAIN only trades strategies that pass every test. Right now 0 strategies pass, so no trades open. This is by design, not a bug.")

# why-not-taken codes -> (Hinglish, English). Custom wallets journal their own codes (multi_wallet._offer_to); the auto groups journal the
# same table since this module (lab_buckets._open_for skip hook).
WHY = {
    "long_only": ("Short signal tha; custom LAB wallet sirf long (spot) leta hai.", "Short signal; custom LAB wallets are long-only (spot)."),
    "timeframe": ("Signal ka timeframe is wallet ki allowed list mein nahi.", "Signal timeframe is not in this wallet's allowed list."),
    "coin": ("Coin is wallet ki allowlist mein nahi.", "Coin is not on this wallet's allowlist."),
    "regime": ("Market regime gate ne roka (BTC trend kamzor / bahut volatile).", "Blocked by the market regime gate (weak BTC trend / high volatility)."),
    "levels": ("Signal mein sahi stop/target nahi tha.", "The signal had no valid stop/target."),
    "rr": ("Fees ke baad reward/risk is wallet ke minimum se kam tha.", "Net reward/risk after costs was below this wallet's minimum."),
    "max_positions": ("Wallet full: max khule trades pehle se khule the.", "Wallet full: the maximum number of positions was already open."),
    "same_coin": ("Ye coin is wallet mein pehle se khula hai.", "This wallet already holds this coin."),
    "daily_loss": ("Aaj ki loss limit lag chuki thi.", "Today's loss limit was already hit."),
    "min_size": ("Trade size minimum se chhota ban raha tha (cash kam / stop door).", "Position size came out below the minimum (low cash / wide stop)."),
    "error": ("Andar ki galti; trade chhod diya gaya (safe side).", "Internal error; the trade was skipped (fail safe)."),
    "wallet_paused": ("Poora wallet ruka hua tha.", "The whole wallet was paused."),
    "strategy_paused": ("Ye strategy is wallet mein aapne roki hui thi.", "You paused this strategy in this wallet."),
    "decay_paused": ("Decay monitor ne strategy roki: live nateeje backtest se kaafi bure.", "Paused by the decay monitor: live results clearly worse than the backtest."),
    "emergency_stop": ("LAB emergency stop on tha.", "The LAB emergency stop was on."),
    "breaker": ("Circuit breaker (din ka nuksan / drawdown) ne roka.", "Blocked by a circuit breaker (daily loss / drawdown)."),
    "duplicate": ("Ye signal pehle hi is wallet mein liya ja chuka tha.", "This signal was already taken in this wallet."),
    "drifted": ("Price entry se door chala gaya tha (drift).", "Price had drifted away from the entry."),
    "stale_data": ("Market data purana tha.", "Market data was stale."),
    "cooldown": ("Is coin par haar ke baad thoda ruk rahe hain (cooldown).", "Cooling down on this coin after a loss (cooldown)."),
}


class LabInputError(ValueError):
    """A field-level validation error with a Hinglish and an English message."""

    def __init__(self, field, hi, en):
        super().__init__(f"{hi} / {en}")
        self.field, self.hi, self.en = field, hi, en

    def as_dict(self):
        return {"detail": f"{self.hi} / {self.en}", "field": self.field, "hi": self.hi, "en": self.en}


def _now():
    return datetime.now(timezone.utc)


def _iso(dt=None):
    return (dt or _now()).strftime("%Y-%m-%d %H:%M:%S")


def kind_of(wallet_id):
    """'auto' | 'custom' | 'main' | None."""
    wid = str(wallet_id or "")
    if wid == MAIN_ID:
        return "main"
    if wid in LB.WALLET_IDS:
        return "auto"
    w = MW.get_wallet(wid)
    if w and w["wtype"] == "LAB":
        return "custom"
    if w and w["wtype"] == "MAIN":
        return "main"
    return None


def _require_lab(wallet_id):
    k = kind_of(wallet_id)
    if k == "main":
        raise PermissionError("MAIN_WALLET is not a LAB wallet")
    if k is None:
        raise KeyError(wallet_id)
    return k


# ------------------------------------------------------------------ audit + Telegram + rate limit
def audit(key, old, new, actor, reason):
    try:
        from data_engine import storage
        storage.record_config_change(str(key)[:120], str(old)[:500], str(new)[:500], "neutral", True, str(actor)[:60], str(reason)[:200], _iso())
    except Exception:
        pass


def note(text):
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return

    def go():
        try:
            from paper_trading import telegram_bot
            telegram_bot.send_private_message(text)
        except Exception:
            pass
    threading.Thread(target=go, daemon=True, name="lab-web-note").start()


_rl_lock = threading.Lock()
_rl = {}
RATE = {"create": (5, 600), "write": (30, 600)}


def rate_ok(bucket, now_s=None):
    n, win = RATE[bucket]
    now_s = time.time() if now_s is None else now_s
    with _rl_lock:
        q = _rl.setdefault(bucket, deque())
        while q and q[0] <= now_s - win:
            q.popleft()
        if len(q) >= n:
            return False
        q.append(now_s)
        return True


def _reset_rate_for_tests():
    with _rl_lock:
        _rl.clear()


# ------------------------------------------------------------------ per-strategy pause (both kinds)
def _skey(wallet_id, strategy_id):
    return f"spause:{wallet_id}:{strategy_id}"


def strategy_pause_info(wallet_id, strategy_id):
    try:
        v = LB.kv_get(_skey(wallet_id, strategy_id)) or {}
        return v if v.get("paused") else None
    except Exception:
        return None


def strategy_status(wallet_id, strategy_id, decay=None):
    """-> (status_code, reason). Manual pause wins; then the decay monitor (global for all LAB wallets); else active."""
    m = strategy_pause_info(wallet_id, strategy_id)
    if m:
        return "manual", f"Manually paused by {m.get('by', 'owner')} at {m.get('at', '?')}"
    decay = _decay_paused() if decay is None else decay
    if strategy_id in decay:
        d = decay[strategy_id] or {}
        return "decay", f"Auto-paused by decay monitor at {d.get('at', '?')}: {d.get('why', '')}"
    return "active", ""


def _decay_paused():
    try:
        from paper_trading import grand_risk
        return grand_risk.lab_paused_strategies() or {}
    except Exception:
        return {}


def members_of(wallet_id):
    k = _require_lab(wallet_id)
    if k == "auto":
        return [m["strategy_id"] for m in LB.members(wallet_id)]
    return MW.strategies_of(wallet_id)


def set_strategy_paused(wallet_id, strategy_id, paused, actor="owner", confirm_decay=False):
    """Pause / resume ONE strategy inside ONE LAB wallet. Resuming a decay-paused strategy needs confirm_decay=True and clears the decay pause
    (the decay pause is shared by every LAB wallet; the answer says so)."""
    _require_lab(wallet_id)
    sid = str(strategy_id or "")
    if sid not in members_of(wallet_id):
        raise KeyError(sid)
    before, why_before = strategy_status(wallet_id, sid)
    cleared_decay = False
    if paused:
        LB.kv_set(_skey(wallet_id, sid), {"paused": True, "at": _iso(), "by": actor})
    else:
        LB.kv_set(_skey(wallet_id, sid), {"paused": False, "at": _iso(), "by": actor})
        if sid in _decay_paused():
            if not confirm_decay:
                raise PermissionError("decay_confirm_required")
            from paper_trading import grand_risk
            cleared_decay = bool(grand_risk.resume_lab_strategy(sid))
    after, _ = strategy_status(wallet_id, sid)
    audit(f"lab_web:{wallet_id}:strategy:{sid}", before, after, actor,
          ("resume (decay pause cleared for all LAB wallets)" if cleared_decay else ("pause" if paused else "resume")) + (f"; was: {why_before}" if why_before else ""))
    note(f"SINDHU LAB (paper): strategy {sid} {'paused' if paused else 'resumed'} in {wallet_id}" + (" (decay pause cleared)" if cleared_decay else "") + ". MAIN unchanged.")
    return {"wallet_id": wallet_id, "strategy_id": sid, "status": after, "was": before, "was_reason": why_before, "decay_cleared": cleared_decay}


def entry_block(wallet_id, strategy_id):
    """(code, reason) when a NEW entry for this strategy in this wallet must be skipped because of a pause, else None. Used by the trade paths."""
    try:
        if strategy_pause_info(wallet_id, strategy_id):
            return "strategy_paused", "strategy paused in this wallet by the owner"
    except Exception:
        return None
    return None


def journal_skip(wallet_id, code, reason, strategy_id=None, symbol=None):
    try:
        MW.ensure()
        MW._event(wallet_id, "skip", code, reason, strategy_id, symbol)
    except Exception:
        pass


def gate_code(reason):
    r = str(reason or "").lower()
    if "decay" in r:
        return "decay_paused"
    if "emergency" in r:
        return "emergency_stop"
    if "regime" in r:
        return "regime"
    if "daily loss" in r or "drawdown" in r:
        return "breaker"
    return "breaker"


# ------------------------------------------------------------------ strategy catalogue for the picker
def strategy_catalogue():
    from paper_trading import strategy_switch as S
    names, ids = S.build_names(), S._all_ids()
    src = {}
    try:
        LB.ensure()
        src = {r["strategy_id"]: r for r in LB.source_rows()}
    except Exception:
        src = {}
    sig = {}
    try:
        sig = LB._signal_status()
    except Exception:
        sig = {}
    out = []
    for sid, m in ids.items():
        b = src.get(sid) or {}
        verdict = str(m.get("class") or b.get("verdict") or "").upper()
        verdict = "INCONCLUSIVE" if verdict in ("INSUFFICIENT_DATA", "INSUFFICIENT", "NOT VALIDATED", "") else verdict
        out.append({"id": sid, "short": names.get(sid), "name": m.get("name") or b.get("strategy_name") or sid, "timeframe": m.get("entry_tf"),
                    "verdict": verdict, "backtest_win_pct": b.get("win_pct"), "backtest_trades": b.get("trades"),
                    "signal": sig.get(sid, "backtest-only - no live signal source")})
    out.sort(key=lambda r: int(str(r["short"] or "ST999")[2:] or 999) if str(r["short"] or "")[2:].isdigit() else 999)
    return out


# ------------------------------------------------------------------ create (custom)
def validate_create(body):
    b = body if isinstance(body, dict) else {}
    name = str(b.get("name") or "").strip()
    if not (3 <= len(name) <= 40):
        raise LabInputError("name", "Naam 3 se 40 characters ka ho.", "Name must be 3-40 characters.")
    if not NAME_RE.match(name):
        raise LabInputError("name", "Naam mein sirf letters, numbers, - aur _ (space nahi).", "Name may only use letters, numbers, dash and underscore (no spaces).")
    if name.upper() in RESERVED:
        raise LabInputError("name", "Ye naam reserved hai (MAIN / LAB-1..5).", "This name is reserved (MAIN / LAB-1..5).")
    try:
        bal = float(b.get("start_balance"))
    except (TypeError, ValueError):
        raise LabInputError("start_balance", "Starting balance ek number ho.", "Starting balance must be a number.")
    if bal != bal or not (BAL_MIN <= bal <= BAL_MAX):
        raise LabInputError("start_balance", "Starting balance 10 se 10000 USD (paper) ke beech ho.", "Starting balance must be 10-10000 USD (paper).")
    ids = [str(x) for x in (b.get("strategies") or []) if str(x)]
    ids = list(dict.fromkeys(ids))
    if not ids:
        raise LabInputError("strategies", "Kam se kam 1 strategy chuno.", "Pick at least 1 strategy.")
    known = MW.known_strategy_ids()
    bad = [i for i in ids if i not in known]
    if bad:
        raise LabInputError("strategies", "Ye strategy list mein nahi: " + ", ".join(bad[:3]), "Unknown strategy: " + ", ".join(bad[:3]))
    prof = str(b.get("exit_profile") or "none")
    from paper_trading import exit_profiles
    if not exit_profiles.allowed_for("LAB", prof):
        raise LabInputError("exit_profile", "Exit profile list mein nahi.", "Unknown exit profile.")
    customs = [w for w in MW.list_wallets() if w["wtype"] == "LAB"]
    if len(customs) >= MAX_CUSTOM:
        raise LabInputError("name", f"Zyada se zyada {MAX_CUSTOM} custom LAB wallets. Pehle koi archive karo.", f"At most {MAX_CUSTOM} custom LAB wallets. Archive one first.")
    if any(str(w["name"]).lower() == name.lower() for w in customs):
        raise LabInputError("name", "Is naam ka LAB wallet pehle se hai.", "A LAB wallet with this name already exists.")
    return name, bal, ids, prof


def create_custom(body, actor="owner"):
    name, bal, ids, prof = validate_create(body)
    w = MW.create_wallet(name, bal, ids, prof, actor=actor)
    audit(f"lab_web:{w['id']}:created", "", json.dumps({"name": name, "balance": bal, "strategies": ids, "exit_profile": prof}), actor, "custom LAB wallet created (web)")
    note(f"SINDHU LAB (paper): custom wallet '{name}' created, {bal:g} USD paper, {len(ids)} strategies. Experiment only; MAIN unchanged.")
    return w


def wallet_action(wallet_id, action, actor="owner"):
    """pause | resume (auto + custom) and archive (custom only, soft: rows and trade history stay)."""
    k = _require_lab(wallet_id)
    if action not in ("pause", "resume", "archive"):
        raise ValueError("unknown action")
    if k == "auto":
        if action == "archive":
            raise PermissionError("research groups LAB-1..LAB-5 cannot be archived")
        before = LB.status_of(wallet_id)
        LB.set_paused(wallet_id, action == "pause", actor=actor)
        after = LB.status_of(wallet_id)
    else:
        w = MW.get_wallet(wallet_id)
        before = w["status"]
        if action == "pause":
            MW.pause_wallet(wallet_id, "paused by the owner (web)", actor=actor)
        elif action == "resume":
            MW.resume_wallet(wallet_id, actor=actor)
        else:
            MW.archive_wallet(wallet_id, actor=actor)
        after = (MW.get_wallet(wallet_id) or {}).get("status")
    audit(f"lab_web:{wallet_id}:{action}", before, after, actor, f"LAB wallet {action} (web)")
    note(f"SINDHU LAB (paper): wallet {wallet_id} {action}d" + (" (soft: history kept)" if action == "archive" else "") + ". MAIN unchanged.")
    return {"wallet_id": wallet_id, "status": after, "was": before}


# ------------------------------------------------------------------ numbers
def _pf(pnls):
    w, l = sum(x for x in pnls if x > 0), -sum(x for x in pnls if x < 0)
    return round(w / l, 3) if l > 0 else None


def _dd_series(points):
    peak, out, mx = None, [], 0.0
    for p in points:
        e = float(p["equity"])
        peak = e if peak is None or e > peak else peak
        dd = (e / peak - 1) * 100 if peak else 0.0
        mx = min(mx, dd)
        out.append({"t": p["t"], "dd_pct": round(dd, 3)})
    return out, round(-mx, 3)


def _closed(wallet_id, kind):
    if kind == "auto":
        rows = LB._rows("SELECT id, strategy_id, symbol, timeframe, side, entry_price, exit_price, qty, notional, fee_entry, fee_exit, pnl, opened_at, "
                        "closed_at, close_reason FROM lab_trades WHERE wallet_id = ? ORDER BY closed_at, id", (wallet_id,))
    else:
        rows = MW._rows("SELECT id, strategy_id, symbol, timeframe, side, entry_price, exit_price, qty, notional, fee_entry, fee_exit, pnl, opened_at, "
                        "closed_at, close_reason FROM lab_positions WHERE wallet_id = ? AND status = 'closed' ORDER BY closed_at, id", (wallet_id,))
    return rows


def _open(wallet_id, kind):
    if kind == "auto":
        rows = LB._rows("SELECT * FROM lab_wallet_positions WHERE wallet_id = ? ORDER BY opened_at", (wallet_id,))
    else:
        rows = MW.open_positions(wallet_id)
    marks = LB._marks() or {}
    out = []
    for p in rows:
        entry = float(p["entry_price"] or 0)
        mark = marks.get(p["symbol"])
        sgn = LB._sgn(p.get("side") or "long")
        upnl = None if mark is None else round(sgn * (float(mark) - entry) * float(p["qty"] or 0), 6)
        out.append({"id": p["id"], "opened_at": p["opened_at"], "symbol": p["symbol"], "strategy_id": p["strategy_id"], "side": p.get("side") or "long",
                    "entry_price": entry, "qty": p["qty"], "notional": p["notional"], "stop_loss": p["stop_loss"], "take_profit": p["take_profit"],
                    "mark": mark, "unrealized_pnl": upnl})
    return out


def _trade_stats(closed):
    pnl = [float(t["pnl"] or 0) for t in closed]
    fees = sum(float(t["fee_entry"] or 0) + float(t["fee_exit"] or 0) for t in closed)
    net = sum(pnl)
    return {"closed_trades": len(pnl), "win_pct": round(100 * sum(1 for x in pnl if x > 0) / len(pnl), 1) if pnl else None,
            "profit_factor": _pf(pnl), "net_pnl": round(net, 6), "fees": round(fees, 6), "gross_pnl": round(net + fees, 6),
            "fee_drag_pct_of_gross": round(fees / (net + fees) * 100, 1) if (net + fees) > 0 else None}


def _last_activity(wallet_id, kind):
    tbl_open, tbl_closed = ("lab_wallet_positions", "lab_trades") if kind == "auto" else ("lab_positions", "lab_positions")
    vals = []
    try:
        vals += [r["m"] for r in LB._rows(f"SELECT MAX(opened_at) AS m FROM {tbl_open} WHERE wallet_id = ?", (wallet_id,))]
        vals += [r["m"] for r in LB._rows(f"SELECT MAX(closed_at) AS m FROM {tbl_closed} WHERE wallet_id = ?", (wallet_id,))]
    except Exception:
        pass
    vals = [str(v) for v in vals if v]
    return max(vals) if vals else None


def _status_chip(status):
    s = str(status or "").lower()
    return {"active": "Active", "paused": "Paused", "empty": "Empty", "archived": "Archived"}.get(s, s.capitalize() or "--")


def _auto_card(wid, marks=None):
    rows = {w[0]: w for w in LB.WALLETS}
    n = LB.wallet_numbers(wid, marks)
    return {"id": wid, "kind": "auto", "name": f"{wid} · {rows[wid][1]}", "rule": rows[wid][2], "members": n["members"], "equity": n["equity"],
            "start_cash": n["start_cash"], "pnl": n["pnl"], "pnl_pct": n["pnl_pct"], "open_positions": n["open_positions"], "closed_trades": n["closed_trades"],
            "status": n["status"], "status_chip": _status_chip(n["status"]), "last_activity": _last_activity(wid, "auto")}


def _custom_card(w):
    s = MW.summary(w["id"])
    status = "empty" if not s.get("strategies") else s["status"]
    return {"id": w["id"], "kind": "custom", "name": w["name"], "rule": "owner-made experiment", "members": len(s.get("strategies") or []),
            "equity": s["equity"], "start_cash": s["start_balance"], "pnl": s["pnl"],
            "pnl_pct": round(s["pnl"] / s["start_balance"] * 100, 4) if s["start_balance"] else 0.0, "open_positions": s["open_positions"],
            "closed_trades": s["closed_trades"], "status": status, "status_chip": _status_chip(status), "created_at": w["created_at"],
            "last_activity": _last_activity(w["id"], "custom")}


def overview():
    LB.ensure()
    MW.ensure()
    marks = LB._marks()
    main = MW.summary(MAIN_ID)
    auto = [_auto_card(wid, marks) for wid in LB.WALLET_IDS] if LB._rows("SELECT id FROM lab_wallets") else []
    customs, archived = [], 0
    for w in MW.list_wallets(include_archived=True):
        if w["wtype"] != "LAB":
            continue
        if w["status"] == "archived":
            archived += 1
            continue
        try:
            customs.append(_custom_card(w))
        except Exception:
            continue
    snap = LB.snapshot_info() or {}
    return {"paper_only": True, "count": 1 + len(auto) + len(customs), "counts": {"main": 1, "auto": len(auto), "custom": len(customs), "custom_archived": archived},
            "main": dict(main, explain_hi=MAIN_EXPLAIN_HI if main.get("state") == "NO_ELIGIBLE_STRATEGY" else None,
                         explain_en=MAIN_EXPLAIN_EN if main.get("state") == "NO_ELIGIBLE_STRATEGY" else None),
            "auto": auto, "custom": customs, "max_custom": MAX_CUSTOM, "snapshot_id": snap.get("snapshot_id"),
            "disclaimer_hi": DISCLAIMER_HI, "disclaimer_en": DISCLAIMER_EN, "research_note": LB.DISCLAIMER}


def detail(wallet_id):
    kind = _require_lab(wallet_id)
    LB.ensure()
    MW.ensure()
    marks = LB._marks()
    closed = _closed(wallet_id, kind)
    st = _trade_stats(closed)
    src = {}
    try:
        src = {r["strategy_id"]: r for r in LB.source_rows()}
    except Exception:
        pass
    decay = _decay_paused()
    by_sid = {}
    for t in closed:
        d = by_sid.setdefault(t["strategy_id"], {"n": 0, "pnl": 0.0})
        d["n"] += 1
        d["pnl"] += float(t["pnl"] or 0)
    opn = _open(wallet_id, kind)
    if kind == "auto":
        card = _auto_card(wallet_id, marks)
        head = {"rule": card["rule"], "snapshot_id": (LB.snapshot_info() or {}).get("snapshot_id"),
                "created_at": (LB._rows("SELECT created_at FROM lab_wallets WHERE id = ?", (wallet_id,)) or [{}])[0].get("created_at")}
        mem = [{"strategy_id": m["strategy_id"], "name": m["strategy_name"], "verdict": m["verdict"], "backtest_win_pct": m["win_pct"],
                "backtest_trades": m["trades"]} for m in LB.members(wallet_id)]
        pts = [{"t": p["at"], "equity": p["equity"]} for p in LB.equity_curve(wallet_id)["points"]]
        if not pts or pts[-1]["equity"] != card["equity"]:
            pts.append({"t": _iso(), "equity": card["equity"]})
        if card["start_cash"]:
            pts.insert(0, {"t": head["created_at"] or (pts[0]["t"] if pts else _iso()), "equity": card["start_cash"]})
        paused_why = "Paused by the owner" if card["status"] == "paused" else None
    else:
        w = MW.get_wallet(wallet_id)
        card = _custom_card(w)
        head = {"rule": "owner-made experiment", "snapshot_id": None, "created_at": w["created_at"], "exit_profile": w["exit_profile"]}
        cat = {c["id"]: c for c in strategy_catalogue()}
        mem = []
        for sid in MW.strategies_of(wallet_id):
            c, b = cat.get(sid) or {}, src.get(sid) or {}
            mem.append({"strategy_id": sid, "name": c.get("name") or sid, "verdict": c.get("verdict") or b.get("verdict"),
                        "backtest_win_pct": b.get("win_pct"), "backtest_trades": b.get("trades")})
        curve, _ = MW._curve(w, closed)
        pts = curve + ([{"t": _iso(), "equity": card["equity"]}] if card["equity"] != (curve[-1]["equity"] if curve else None) else [])
        paused_why = w.get("paused_why") if w["status"] == "paused" else None
    sig = {}
    try:
        sig = LB._signal_status()
    except Exception:
        pass
    for m in mem:
        s = by_sid.get(m["strategy_id"]) or {"n": 0, "pnl": 0.0}
        code, why = strategy_status(wallet_id, m["strategy_id"], decay)
        m.update({"paper_trades": s["n"], "paper_pnl": round(s["pnl"], 6), "open_positions": sum(1 for p in opn if p["strategy_id"] == m["strategy_id"]),
                  "status": code, "status_text": {"active": "Active", "manual": "Manually paused", "decay": "Auto-paused by decay monitor"}[code],
                  "status_reason": why, "signal": sig.get(m["strategy_id"], "backtest-only - no live signal source")})
    dd_pts, max_dd = _dd_series(pts)
    return {"id": wallet_id, "kind": kind, "name": card["name"], "paper_only": True, **head, "status": card["status"], "status_chip": card["status_chip"],
            "paused_why": paused_why, "start_cash": card["start_cash"], "equity": card["equity"], "pnl": card["pnl"], "pnl_pct": card["pnl_pct"],
            "open_positions": len(opn), "stats": st, "max_drawdown_pct": max_dd, "members": mem, "open": opn,
            "equity_curve": pts, "drawdown_curve": dd_pts, "last_activity": card.get("last_activity"),
            "disclaimer_hi": DISCLAIMER_HI, "disclaimer_en": DISCLAIMER_EN, "research_note": LB.DISCLAIMER}


SORTABLE = {"closed_at", "opened_at", "symbol", "strategy_id", "pnl", "fees"}


def trades(wallet_id, page=1, page_size=25, sort="closed_at", direction="desc"):
    kind = _require_lab(wallet_id)
    rows = _closed(wallet_id, kind)
    for r in rows:
        r["fees"] = round(float(r["fee_entry"] or 0) + float(r["fee_exit"] or 0), 6)
    sort = sort if sort in SORTABLE else "closed_at"
    rev = str(direction).lower() != "asc"
    rows.sort(key=lambda r: (r.get(sort) is None, r.get(sort) if not isinstance(r.get(sort), str) else str(r.get(sort))), reverse=rev)
    page_size = max(1, min(200, int(page_size)))
    page = max(1, int(page))
    total = len(rows)
    return {"wallet_id": wallet_id, "items": rows[(page - 1) * page_size: page * page_size], "page": page, "page_size": page_size, "total": total,
            "has_more": page * page_size < total, "sort": sort, "direction": "desc" if rev else "asc"}


def trades_csv(wallet_id):
    kind = _require_lab(wallet_id)
    buf = io.StringIO()
    wr = csv.writer(buf)
    cols = ["opened_at", "closed_at", "symbol", "strategy_id", "side", "entry_price", "exit_price", "qty", "notional", "fee_entry", "fee_exit", "pnl", "close_reason"]
    wr.writerow(cols + ["paper_only"])
    for r in _closed(wallet_id, kind):
        wr.writerow([("'" + str(r.get(c))) if isinstance(r.get(c), str) and str(r.get(c))[:1] in ("=", "+", "-", "@") else r.get(c) for c in cols] + ["yes"])
    return buf.getvalue()


def why_not(wallet_id, days=7):
    _require_lab(wallet_id)
    MW.ensure()
    since = (_now() - timedelta(days=int(days))).strftime("%Y-%m-%d %H:%M:%S")
    rows = MW._rows("SELECT code, COUNT(*) AS n, MAX(created_at) AS last_at FROM lab_journal WHERE wallet_id = ? AND event = 'skip' AND created_at >= ? "
                    "GROUP BY code ORDER BY n DESC", (wallet_id, since))
    out = []
    for r in rows:
        hi, en = WHY.get(r["code"], ("Doosri wajah.", "Other reason."))
        out.append({"code": r["code"], "count": int(r["n"] or 0), "last_at": r["last_at"], "hi": hi, "en": en})
    return {"wallet_id": wallet_id, "days": int(days), "since": since, "items": out, "total": sum(x["count"] for x in out),
            "explain": {k: {"hi": v[0], "en": v[1]} for k, v in WHY.items()},
            "note": "Counts only signals that reached this wallet and were skipped. A strategy with no live signal source never produces a skip."}
