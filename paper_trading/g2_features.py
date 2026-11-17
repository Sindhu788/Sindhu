"""GRAND2 Part F: read-only owner features. PAPER ONLY. Nothing here places a trade, loosens a gate or changes a MAIN setting by itself
(the only writer is the coin allow/block button, which goes through limits_v5.set_limits: confirmation, ceilings, change log).

real_money_meter()   8 conditions, each green/red with the exact missing amount (expected: mostly red today)
why_not_taken()      gate-rejected MAIN signals + what would have happened afterwards (shadow outcome from closed candles)
coin_cards()         per coin: trades, win %, P&L (MAIN wallet + research book) and whether the coin is on the MAIN allowlist
probation()          new strategies start at 0.25 % risk and may only grow with proof (rule + display, no automatic MAIN effect)
change_marks()       owner-visible events for the equity chart: limit changes, strategy switches, epoch start, deploys
aaj()                today in one block (traffic light + wallet + why idle), also used by Telegram /aaj
"""
import json
import time
from datetime import datetime, timezone

GO = {"min_days": 60, "min_trades": 200, "min_pf": 1.0, "max_dd_pct": 20.0, "fwd_days": 28, "fwd_trades": 50}
PROBATION_RISK_PCT = 0.25
PROBATION_STEPS = [(0, 0.25), (30, 0.5), (75, 1.0)]       # closed forward trades -> risk % (needs PF > 1 after costs at every step)


def _now():
    return datetime.now(timezone.utc)


def _dt(v):
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except Exception:
        return None


def _main_closed():
    from paper_trading import wallet
    try:
        return wallet.closed_positions()
    except Exception:
        return []


def _pf_dd(closed, start=100.0):
    wins = sum(p["pnl"] for p in closed if (p.get("pnl") or 0) > 0)
    loss = -sum(p["pnl"] for p in closed if (p.get("pnl") or 0) <= 0)
    pf = round(wins / loss, 2) if loss > 0 else None
    eq = peak = dd = 0.0
    for p in closed:
        eq += p.get("pnl") or 0
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    return pf, round(100.0 * dd / start, 1), round(sum(p.get("pnl") or 0 for p in closed), 2)


# ------------------------------------------------------------------ F: real-money meter
def real_money_meter():
    from paper_trading import wallet
    closed = _main_closed()
    s = wallet.summary()
    started = _dt(s.get("epoch_started_at")) or _now()
    days = max(0, (_now() - started).days)
    n = len(closed)
    pf, dd_pct, pnl = _pf_dd(closed)
    epoch = int(s.get("epoch") or 1)
    ks_on = False
    try:
        from paper_trading import kill_switch
        ks_on = bool(kill_switch.status().get("active"))
    except Exception:
        pass
    wp = s.get("wallet_paused")
    paused = bool(s.get("paused_strategies")) or bool(wp and (wp.get("paused") if isinstance(wp, dict) else wp)) or ks_on
    try:
        from sindhu_web.api import results_v4
        verdicts = results_v4.build()["main_cash"]
        pass_n, elig = int(verdicts["verdicts"].get("PASS", 0)), int(verdicts["eligible_strategies"])
    except Exception:
        pass_n, elig = 0, 0
    try:
        approved = wallet._get("real_money_owner_approval") == "1"
    except Exception:
        approved = False

    def cond(cid, label, explain, ok, current, needed, missing):
        return {"id": cid, "label": label, "explain": explain, "ok": bool(ok), "current": current, "needed": needed, "missing": "" if ok else missing}
    conds = [
        cond("months", "2-3 mahine saaf paper profit", "Kam se kam 60 din ka paper record, aur us mein total profit.", days >= GO["min_days"] and pnl > 0,
             f"{days} din, P&L ${pnl}", f"{GO['min_days']} din aur P&L > $0", f"{max(0, GO['min_days'] - days)} din aur" + ("" if pnl > 0 else " profit abhi $0 ya kam hai")),
        cond("pf", "Profit factor > 1 (fees ke baad)", "Jeet ka total / haar ka total. 1 se upar = fees ke baad bhi kamai.", pf is not None and pf > GO["min_pf"],
             "--" if pf is None else pf, f"> {GO['min_pf']}", "koi band trade nahi (data nahi)" if pf is None else f"PF {pf} hai, 1 se upar chahiye"),
        cond("drawdown", "Drawdown limit ke andar", "Sabse bada girna 20% se zyada nahi hona chahiye.", n > 0 and dd_pct <= GO["max_dd_pct"],
             f"{dd_pct}%", f"<= {GO['max_dd_pct']}%", "data nahi (0 trade)" if n == 0 else f"{round(dd_pct - GO['max_dd_pct'], 1)}% zyada"),
        cond("forward", "Epoch 2 forward-test pass", "Naye epoch par 28 din aur 50 trade ke saath PF > 1.", epoch >= 2 and days >= GO["fwd_days"] and n >= GO["fwd_trades"] and (pf or 0) > 1,
             f"epoch {epoch}, {days} din, {n} trade", f"epoch>=2, {GO['fwd_days']} din, {GO['fwd_trades']} trade, PF>1",
             f"{max(0, GO['fwd_days'] - days)} din aur {max(0, GO['fwd_trades'] - n)} trade aur"),
        cond("trades", "Kaafi trades", "Kam trades = sirf kismat. 200 band trades chahiye.", n >= GO["min_trades"], f"{n}", f">= {GO['min_trades']}", f"{max(0, GO['min_trades'] - n)} trade aur"),
        cond("nopause", "Koi active auto-pause nahi", "Koi strategy/wallet pause ya kill switch on nahi hona chahiye.", not paused, "paused" if paused else "clear", "clear", "pehle pause ki wajah theek karo"),
        cond("validated", "Validated strategy hai", "Lockbox PASS + MAIN ke liye eligible strategy.", pass_n >= 1 and elig >= 1, f"PASS {pass_n}, eligible {elig}", "PASS >= 1 aur eligible >= 1", "abhi koi strategy lockbox PASS nahi"),
        cond("approval", "Owner approval flag", "Aapki apni likhit haan. Default: nahi.", approved, "on" if approved else "off", "on", "flag off hai (sirf aap on kar sakte ho)"),
    ]
    green = sum(1 for c in conds if c["ok"])
    return {"conditions": conds, "green": green, "total": len(conds), "ready": green == len(conds), "paper_only": True,
            "plain": ("Paper-only system hai. " + (f"{len(conds) - green} conditions abhi red hain, isliye asli paise ka sawaal hi nahi uthta."
                                                   if green < len(conds) else "Saari conditions green hain, phir bhi asli paise ka faisla aapka aur ek qualified insaan ka hai.")),
            "main": {"epoch": epoch, "closed_trades": n, "pnl": pnl, "pf": pf, "dd_pct": dd_pct, "days": days}}


def set_owner_approval(on, confirm=False):
    if not confirm:
        raise PermissionError("confirmation required")
    from paper_trading import wallet
    wallet.ensure()
    wallet._set("real_money_owner_approval", "1" if on else "0")
    return bool(on)


# ------------------------------------------------------------------ B: why not taken
_out_cache = {}


def _shadow_outcome(sym, side, entry, stop, target, t_iso):
    """What would have happened: walk the closed 1h candles after the signal. Stop first when both are touched in one candle (conservative)."""
    key = (sym, t_iso, stop, target)
    hit = _out_cache.get(key)
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    res = {"state": "UNKNOWN", "note": "no candles"}
    try:
        from school import data
        coin = str(sym).replace("/", "").upper()
        t0 = _dt(t_iso)
        cs = data.fetch(coin, "1h", 600)["candles"]
        after = [c for c in cs if t0 and c[0] >= int(t0.timestamp() * 1000) + 3_600_000 // 1]
        if not after or not (stop and target and entry):
            res = {"state": "UNKNOWN", "note": "not enough candles/levels"}
        else:
            long = side != "short"
            risk = abs(entry - stop) or 1e-9
            res = {"state": "OPEN", "note": "stop and target not touched yet", "r": round(((after[-1][4] - entry) / risk) * (1 if long else -1), 2)}
            for c in after:
                lo, hi = c[3], c[2]
                hit_stop = lo <= stop if long else hi >= stop
                hit_tgt = hi >= target if long else lo <= target
                if hit_stop:
                    res = {"state": "STOP", "note": "stop hit first (a loss avoided)", "r": -1.0}; break
                if hit_tgt:
                    res = {"state": "TARGET", "note": "target hit (a win missed)", "r": round(abs(target - entry) / risk, 2)}; break
    except Exception as e:
        res = {"state": "UNKNOWN", "note": f"{type(e).__name__}"}
    _out_cache[key] = (time.time(), res)
    return res


def why_not_taken(limit=40, outcomes=True):
    from paper_trading import wallet
    rows = [r for r in wallet.journal(300) if r.get("event") == "rejected"][:limit]
    out, by_gate = [], {}
    for r in rows:
        try:
            g = json.loads(r.get("gates") or "{}")
        except Exception:
            g = {}
        code = g.get("p1_code") or g.get("code") or (str(r.get("reason") or "").split(":")[0][:40]) or "REJECTED"
        by_gate[code] = by_gate.get(code, 0) + 1
        item = {"at": r.get("created_at"), "symbol": r.get("symbol"), "strategy": r.get("strategy_name") or r.get("strategy_id"), "tf": r.get("timeframe"),
                "side": r.get("side"), "gate": code, "reason": str(r.get("reason") or "")[:240]}
        if outcomes and r.get("stop_loss") and r.get("take_profit") and r.get("price"):
            item["outcome"] = _shadow_outcome(r.get("symbol"), r.get("side"), float(r["price"]), float(r["stop_loss"]), float(r["take_profit"]), r.get("created_at"))
        out.append(item)
    return {"rows": out, "by_gate": by_gate, "note": "Ye signals gates ne roke. 'Outcome' sirf padhai hai: kuch trade nahi hua, paper bhi nahi.", "paper_only": True}


# ------------------------------------------------------------------ D: coin report card
def coin_cards():
    from paper_trading import limits_v5, wallet
    allow = [str(x).upper() for x in (limits_v5.get_limits("MAIN_WALLET").get("coin_allowlist") or limits_v5.MAIN_COINS)]
    stats = {}

    def add(sym, pnl):
        s = stats.setdefault(str(sym).upper().replace("USDT", "/USDT") if "/" not in str(sym) else str(sym).upper(), {"trades": 0, "wins": 0, "pnl": 0.0})
        s["trades"] += 1
        s["wins"] += 1 if (pnl or 0) > 0 else 0
        s["pnl"] += pnl or 0
    for p in _main_closed():
        add(p.get("symbol"), p.get("pnl"))
    book = "main"
    rows = [{"symbol": c, "book": book, "trades": 0, "wins": 0, "win_pct": None, "pnl": 0.0, "allowed": c in allow, "can_toggle": True} for c in limits_v5.MAIN_COINS]
    for r in rows:
        s = stats.get(r["symbol"])
        if s:
            r.update(trades=s["trades"], wins=s["wins"], win_pct=round(100 * s["wins"] / s["trades"], 1), pnl=round(s["pnl"], 2))
    return {"coins": rows, "allowlist": allow, "note": "Blocklagana = coin ko allowlist se hatana (sirf stricter). Wapas allow karna sirf MAIN ki default list tak.", "paper_only": True}


def set_coin_allowed(symbol, allowed, confirm=False):
    from paper_trading import limits_v5
    if not confirm:
        raise PermissionError("confirmation required")
    sym = str(symbol).upper()
    cur = [str(x).upper() for x in limits_v5.get_limits("MAIN_WALLET").get("coin_allowlist") or limits_v5.MAIN_COINS]
    if sym not in limits_v5.MAIN_COINS:
        raise KeyError("coin MAIN list mein nahi")
    new = [c for c in limits_v5.MAIN_COINS if (c in cur and c != sym) or (c == sym and allowed)]
    if not new:
        raise ValueError("kam se kam ek coin allowed rehna chahiye")
    return limits_v5.set_limits("MAIN_WALLET", {"coin_allowlist": new}, confirm=confirm)


# ------------------------------------------------------------------ G: probation sizing
def probation():
    """Rule + display only (no automatic MAIN effect): every strategy that is not validated starts at 0.25 % risk; it moves up one step only
    after N closed forward trades with PF > 1 after costs. Nothing here changes any real risk setting."""
    from sindhu_web.api import results_v4
    rows = []
    for r in results_v4.build()["strategies"]:
        live = (r.get("live") or {})
        n = int(live.get("closed_trades") or 0)
        step = max((risk for need, risk in PROBATION_STEPS if n >= need), default=PROBATION_RISK_PCT)
        proven = (r.get("backtest") or {}).get("verdict") == "PASS"
        rows.append({"short": r["short"], "id": r["id"], "name": r["name"], "status": r["status"], "closed_forward_trades": n,
                     "probation_risk_pct": PROBATION_RISK_PCT if not proven else step, "proven": proven,
                     "next_step": next(((need, risk) for need, risk in PROBATION_STEPS if n < need), None)})
    return {"rule": "Nayi strategy 0.25% risk se shuru. 30 forward trade + PF>1 par 0.5%, 75 par 1.0% (sirf proof ke saath).", "steps": PROBATION_STEPS,
            "rows": rows, "paper_only": True, "auto_effect": False}


# ------------------------------------------------------------------ H: change marks
def change_marks(limit=60):
    from data_engine import storage
    marks = []
    try:
        for r in storage.list_config_changes(limit=300):
            key = str(r["setting_key"])
            kind = "toggle" if key.startswith("strategy_switch:") else "limit"
            marks.append({"t": r.get("created_at"), "kind": kind, "text": f"{key}: {r.get('old_value')} -> {r.get('new_value')}"})
    except Exception:
        pass
    try:
        from paper_trading import wallet
        e = wallet.epoch_info()
        if e.get("epoch_started_at"):
            marks.append({"t": e["epoch_started_at"], "kind": "epoch", "text": f"epoch {e['epoch']} shuru"})
    except Exception:
        pass
    try:
        for r in deploys():
            marks.append({"t": r["at"], "kind": "deploy", "text": "deploy " + str(r["tag"])[:12]})
    except Exception:
        pass
    marks = [m for m in marks if m.get("t")]
    marks.sort(key=lambda m: str(m["t"]), reverse=True)
    return {"marks": marks[:limit]}


def _deploy_conn():
    from data_engine import storage
    return storage.get_conn()


def record_deploy(tag):
    """Called once per process start: stores a deploy mark when the build tag changed."""
    try:
        with _deploy_conn() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS g2_deploys (at TEXT, tag TEXT)")
            last = conn.execute("SELECT tag FROM g2_deploys ORDER BY at DESC LIMIT 1").fetchone()
            if not last or last[0] != tag:
                conn.execute("INSERT INTO g2_deploys (at, tag) VALUES (?,?)", (_now().isoformat(), tag))
    except Exception:
        pass


def deploys():
    with _deploy_conn() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS g2_deploys (at TEXT, tag TEXT)")
        return [{"at": r[0], "tag": r[1]} for r in conn.execute("SELECT at, tag FROM g2_deploys ORDER BY at DESC LIMIT 30").fetchall()]


# ------------------------------------------------------------------ A: traffic light + today
def aaj():
    from paper_trading import wallet
    s = wallet.summary()
    idle = s.get("idle") or {}
    st = idle.get("state") or "UNKNOWN"
    light = {"ACTIVE": "green", "REGIME_DOWN": "red", "VOLATILE": "yellow", "NO_ELIGIBLE_STRATEGY": "red", "PAUSED": "red", "DAILY_LOSS_LIMIT": "red"}.get(st, "yellow")
    word = {"green": "Hari batti", "yellow": "Peeli batti", "red": "Laal batti"}[light]
    return {"light": light, "word": word, "state": st, "reason": idle.get("reason") or "", "equity": s.get("equity"), "cash": s.get("cash"), "day_pnl": s.get("day_pnl"),
            "open_positions": s.get("open_positions"), "closed_trades": s.get("closed_trades"), "epoch": s.get("epoch"), "paper_only": True}
