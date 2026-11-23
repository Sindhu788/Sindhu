"""GGM W4: apply a custom LAB wallet's exit profile to its LIVE paper positions (LAB only, PAPER ONLY, flag w4_lab_exit_profile).

Runs from the GGM tick (~every 10 min) on the last prices the engine has seen (wallet._marks, read-only). MAIN never reads this module and
the research positions are never changed: a LAB position that exits early here is simply closed in lab_positions; when the research position
closes later, the mirror finds no open LAB row and does nothing.
R (risk per unit) = risk_usd / qty, fixed at entry. Profiles (paper_trading/exit_profiles.py):
  breakeven_at_1R     price >= entry + 1R  -> stop moves to entry
  partial_50_at_1R    price >= entry + 1R  -> close 50 % (once), rest runs
  trail_atr_after_1R  after +1R the stop trails the highest price by `mult` x R (no ATR feed here: R is the volatility unit; stated)
  time_stop_6_bars    after 6 bars of the position's timeframe with progress < 0.5R -> close at the price
  cooldown_6_bars     entry side: after a losing close, the same coin is skipped for 6 bars (multi_wallet._offer_to)
  min_net_rr_2        entry side: the wallet's minimum net RR is at least 2 (already the LAB default)
Exits use the same costs as every LAB close: slippage against us + fee on the exit notional."""
import json
from datetime import datetime, timedelta, timezone

BAR_MIN = {"1m": 1, "5m": 5, "15m": 15, "1h": 60, "4h": 240, "1d": 1440}


def _MW():
    from paper_trading import multi_wallet
    return multi_wallet


def _kv_get(k):
    try:
        from paper_trading import lab_buckets as LB
        return LB.kv_get(k)
    except Exception:
        return None


def _kv_set(k, v):
    try:
        from paper_trading import lab_buckets as LB
        LB.kv_set(k, v)
    except Exception:
        pass


def _flag():
    try:
        from paper_trading import grand_risk
        return grand_risk.flag("w4_lab_exit_profile")
    except Exception:
        return False


def _ts(v):
    from paper_trading.ggm import _ts as t
    return t(v)


def _close(p, price, reason, qty=None, lim=None):
    """Close all (qty None) or part of an open LAB position at `price` (before slippage). Returns pnl."""
    MW = _MW()
    lim = lim or MW.lab_limits(p["wallet_id"])
    q_all = float(p["qty"])
    q = q_all if qty is None else min(float(qty), q_all)
    share = q / q_all if q_all else 1.0
    px = float(price) * (1 - lim["slippage_pct"] / 100)
    proceeds = q * px
    fee = proceeds * lim["fee_pct"] / 100
    notional, fee_in = float(p["notional"]) * share, float(p["fee_entry"]) * share
    pnl = proceeds - fee - notional - fee_in
    with MW._lock:
        w = MW.get_wallet(p["wallet_id"])
        if share >= 0.999999:
            MW._exec("UPDATE lab_positions SET status = 'closed', exit_price = ?, fee_exit = ?, pnl = ?, closed_at = ?, close_reason = ? WHERE id = ? AND status = 'open'",
                     (px, fee, pnl, MW._now(), reason, p["id"]))
        else:
            MW._exec("INSERT INTO lab_positions (id, wallet_id, research_position_id, strategy_id, strategy_name, symbol, timeframe, side, entry_price, qty, notional, "
                     "fee_entry, stop_loss, take_profit, risk_usd, opened_at, status, exit_price, fee_exit, pnl, closed_at, close_reason) "
                     "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                     (p["id"] + "-P", p["wallet_id"], None, p["strategy_id"], p.get("strategy_name"), p["symbol"], p.get("timeframe"), "long", p["entry_price"],
                      q, notional, fee_in, p["stop_loss"], p["take_profit"], float(p["risk_usd"] or 0) * share, p["opened_at"], "closed", px, fee, pnl,
                      MW._now(), reason))
            MW._exec("UPDATE lab_positions SET qty = ?, notional = ?, fee_entry = ?, risk_usd = ? WHERE id = ? AND status = 'open'",
                     (q_all - q, float(p["notional"]) - notional, float(p["fee_entry"]) - fee_in, float(p["risk_usd"] or 0) * (1 - share), p["id"]))
        MW._exec("UPDATE wallets SET cash = ? WHERE id = ?", (float(w["cash"]) + proceeds - fee, p["wallet_id"]))
    MW._event(p["wallet_id"], "exit", "exit_profile", f"{reason}: {'partial ' if share < 0.999999 else ''}close at {px:.6g}, pnl {pnl:+.4f}", p["strategy_id"], p["symbol"])
    if pnl < 0 and share >= 0.999999:
        _kv_set(f"cooldown:{p['wallet_id']}:{p['symbol']}", {"until": (datetime.now(timezone.utc) + timedelta(minutes=6 * BAR_MIN.get(p.get("timeframe") or "1h", 60))).isoformat()})
    return pnl


def in_cooldown(wallet_id, symbol, now=None):
    v = _kv_get(f"cooldown:{wallet_id}:{symbol}") or {}
    u = _ts(v.get("until"))
    return bool(u and (now or datetime.now(timezone.utc)) < u)


def apply(marks=None, now=None):
    """Evaluate every open custom LAB position whose wallet has a non-'none' exit profile. Returns a list of actions taken."""
    if not _flag():
        return []
    MW = _MW()
    from paper_trading import exit_profiles as E
    if marks is None:
        try:
            from paper_trading import wallet
            marks = dict(wallet._marks)
        except Exception:
            marks = {}
    now = now or datetime.now(timezone.utc)
    acts = []
    for w in MW.list_wallets():
        if w["wtype"] != "LAB" or (w.get("exit_profile") or "none") == "none":
            continue
        rules = E.rules(w["exit_profile"])
        lim = MW.lab_limits(w["id"])
        for p in MW.open_positions(w["id"]):
            if str(p.get("side") or "long") == "short":     # exit profiles are defined for longs; simulated shorts keep their stop/target
                continue
            m = marks.get(p["symbol"])
            if not m:
                continue
            m, entry, qty = float(m), float(p["entry_price"]), float(p["qty"] or 0)
            R = float(p["risk_usd"] or 0) / qty if qty else 0
            if R <= 0:
                continue
            r = (m - entry) / R
            stop = float(p["stop_loss"]) if p.get("stop_loss") is not None else None
            if "partial_tp" in rules and r >= rules["partial_tp"]["at_r"] and not _kv_get(f"partial:{p['id']}"):
                _kv_set(f"partial:{p['id']}", {"at": now.isoformat()})
                acts.append(("partial", p["id"], _close(p, m, "exit_profile:partial_50_at_1R", qty=qty * rules["partial_tp"]["fraction"], lim=lim)))
                continue
            if "breakeven" in rules and r >= rules["breakeven"]["at_r"] and stop is not None and stop < entry:
                MW._exec("UPDATE lab_positions SET stop_loss = ? WHERE id = ? AND status = 'open'", (entry, p["id"]))
                MW._event(w["id"], "rule", "exit_profile", f"breakeven: stop {stop:.6g} -> {entry:.6g}", p["strategy_id"], p["symbol"])
                _kv_set(f"moved:{p['id']}", {"stop": entry})
                acts.append(("breakeven", p["id"], entry))
                stop = entry
            if "trail_atr" in rules and r >= rules["trail_atr"]["after_r"]:
                k = f"trail:{p['id']}"
                peak = max(float((_kv_get(k) or {}).get("peak") or m), m)
                _kv_set(k, {"peak": peak})
                new_stop = peak - rules["trail_atr"]["mult"] * R
                if stop is None or new_stop > stop:
                    MW._exec("UPDATE lab_positions SET stop_loss = ? WHERE id = ? AND status = 'open'", (new_stop, p["id"]))
                    acts.append(("trail", p["id"], new_stop))
                    _kv_set(f"moved:{p['id']}", {"stop": new_stop})
                    stop = new_stop
            if "time_stop" in rules:
                o = _ts(p.get("opened_at"))
                bars = rules["time_stop"]["bars"] * BAR_MIN.get(p.get("timeframe") or "1h", 60)
                if o and now - o >= timedelta(minutes=bars) and r < rules["time_stop"]["min_progress_r"]:
                    acts.append(("time_stop", p["id"], _close(p, m, "exit_profile:time_stop_6_bars", lim=lim)))
                    continue
            if stop is not None and m <= stop and _kv_get(f"moved:{p['id']}"):      # a stop WE moved (BE / trail) is LAB's own job; the original stop stays the research mirror's
                acts.append(("stop", p["id"], _close(p, stop, "exit_profile:moved_stop", lim=lim)))
    return acts
