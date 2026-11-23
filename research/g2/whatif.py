"""Grand Phase 2: the WHAT-IF engine. A PURE function library: it replays historical trades (each carries its own candle path) under an
alternative exit rule set and reports before / after. It never reads or writes a wallet, a database or the network; same input -> same output.

Trade record (self-contained):
  {"id", "sym", "strategy", "entry_ms", "entry_price", "stop", "target", "atr", "bars_ms": 4h in ms,
   "path": [[open, high, low, close], ...]  # candle 0 = the entry candle, then up to 30 candles (the baseline time stop)}
Conventions (worst case, no look-ahead):
  * candles are evaluated one by one; inside a candle a touched STOP always wins over a touched target (stop first);
  * a stop that is MOVED by a rule (breakeven, trailing) is active from the NEXT candle on. With strict_ordering=True the worst case is assumed
    instead: when the trigger candle also trades down to the new stop level, the remainder is stopped there (very pessimistic: it also stops every
    trade whose first candle reaches +1R, because the entry candle opens at the entry price);
  * costs: SIDE_COST (0.10 % fee + 0.05 % slippage) on every fill, entry and each exit leg; R = net result / (stop distance + round-trip cost).
Rules (all default OFF, see DEFAULT_RULES):
  min_rr / min_target : entry FILTERS (skip trades whose net RR is below min_rr, or whose target distance is below max(1 %, 4 x round trip cost, 1.5 x ATR %))
  partial_tp          : {"at_r": 1.0, "fraction": 0.5}  take that fraction at +at_r, then the stop of the rest goes to breakeven
  breakeven           : {"at_r": 1.0}                   stop to entry once +at_r was reached (whole position)
  trail_atr           : {"after_r": 1.0, "mult": 2.0}   after +after_r the stop trails highest-close - mult x ATR (never down)
  time_stop           : {"bars": 6, "min_progress_r": 0.5} close at the candle close after `bars` candles if the best high never reached min_progress_r
  cooldown            : {"bars": 6}                     after a stop-out on a coin no new entry on that coin for `bars` candles
The baseline time stop (30 candles) always stays."""
import math

SIDE_COST = 0.0015
RT_COST = 2 * SIDE_COST
BASE_TIME_STOP_BARS = 30
DEFAULT_RULES = {"min_rr": None, "min_target": False, "partial_tp": None, "breakeven": None, "trail_atr": None, "time_stop": None, "cooldown": None,
                 "strict_ordering": False}
BAR_MS = 4 * 3_600_000


def norm_rules(rules):
    r = dict(DEFAULT_RULES)
    for k, v in (rules or {}).items():
        if k not in r:
            raise ValueError(f"unknown rule {k}")
        r[k] = v
    return r


def net_rr(entry, stop, target):
    c = RT_COST * entry
    return (target - entry - c) / (entry - stop + c)


def passes_filters(t, rules):
    entry, stop, target = t["entry_price"], t["stop"], t["target"]
    if rules["min_rr"] is not None and net_rr(entry, stop, target) < float(rules["min_rr"]) - 1e-9:
        return False
    if rules["min_target"]:
        need = max(0.01, 4 * RT_COST, 1.5 * t["atr"] / entry)
        if (target - entry) / entry < need - 1e-12:
            return False
    return True


def _leg(entry, px):
    """Net return of one unit of position sold at px (fee + slippage on both fills)."""
    return px * (1 - SIDE_COST) / (entry * (1 + SIDE_COST)) - 1


def simulate_trade(t, rules):
    """Replay one trade. Returns {"net", "r", "exit_idx", "reason", "partial"} (net = fraction of the position size, r = in R)."""
    rules = norm_rules(rules)
    entry, stop0, target, atr = t["entry_price"], t["stop"], t["target"], t["atr"]
    path = t["path"]
    dist = entry - stop0
    stop = stop0
    weight, realised = 1.0, 0.0
    hi_close = entry
    max_hi_r = 0.0
    be_on = False
    trail_on = False
    partial_done = False
    pend_stop = None                      # a moved stop becomes active on the next candle
    reason, exit_idx, px = None, None, None
    n = min(len(path), BASE_TIME_STOP_BARS)
    for m in range(n):
        o, h, l, c = path[m]
        if pend_stop is not None:
            stop = max(stop, pend_stop)
            pend_stop = None
        if l <= stop:                                        # stop first, always
            px = min(stop, o)
            reason = "stop" if stop <= stop0 + 1e-12 else ("breakeven" if stop <= entry + 1e-12 else "trail")
            exit_idx = m
            break
        max_hi_r = max(max_hi_r, (h - entry) / dist)
        # triggers reached inside this candle
        if rules["partial_tp"] and not partial_done and h >= entry + rules["partial_tp"]["at_r"] * dist:
            lvl = max(entry + rules["partial_tp"]["at_r"] * dist, o)
            f = float(rules["partial_tp"]["fraction"])
            realised += f * _leg(entry, lvl)
            weight -= f
            partial_done = True
            stop_new = entry
            if rules["strict_ordering"] and l <= stop_new:   # same candle trades back to breakeven: worst case (only when asked for)
                px, reason, exit_idx = min(stop_new, o), "breakeven", m
                break
            pend_stop = stop_new if pend_stop is None else max(pend_stop, stop_new)
        if rules["breakeven"] and not be_on and h >= entry + rules["breakeven"]["at_r"] * dist:
            be_on = True
            if rules["strict_ordering"] and l <= entry:      # same candle trades back to entry: worst case (only when asked for)
                px, reason, exit_idx = min(entry, o), "breakeven", m
                break
            pend_stop = entry if pend_stop is None else max(pend_stop, entry)
        if h >= target:
            px, reason, exit_idx = max(target, o), "target", m
            break
        if rules["trail_atr"]:
            hi_close = max(hi_close, c)
            if max_hi_r >= rules["trail_atr"]["after_r"]:
                trail_on = True
            if trail_on:
                tr_stop = hi_close - float(rules["trail_atr"]["mult"]) * atr
                if tr_stop > stop:
                    pend_stop = tr_stop if pend_stop is None else max(pend_stop, tr_stop)
        if rules["time_stop"] and m + 1 >= int(rules["time_stop"]["bars"]) and max_hi_r < float(rules["time_stop"]["min_progress_r"]):
            px, reason, exit_idx = c, "time_noprogress", m
            break
        if m >= n - 1:
            px, reason, exit_idx = c, ("time" if len(path) >= BASE_TIME_STOP_BARS else "end"), m
            break
    if exit_idx is None:
        exit_idx, px, reason = len(path) - 1, path[-1][3], "end"
    total = realised + weight * _leg(entry, px)
    stop_frac = dist / entry
    return {"net": total, "r": total / (stop_frac + RT_COST), "exit_idx": exit_idx, "reason": reason, "partial": partial_done}


def replay(trades, rules):
    """Replay a list of trades (any coins, any order). Cooldown / overlap are applied per coin in entry order. Returns the list of results
    (with the trade id) for the trades that are still taken under `rules`."""
    rules = norm_rules(rules)
    out = []
    by = {}
    for t in sorted(trades, key=lambda x: (x.get("strategy") or "", x["sym"], x["entry_ms"], x["id"])):
        by.setdefault((t.get("strategy"), t["sym"]), []).append(t)         # one position at a time per strategy and coin (as the original rules)
    cool = rules["cooldown"]["bars"] if rules["cooldown"] else 0
    for (strat, sym), lst in by.items():
        busy_until, cool_until = -1, -1
        for t in lst:
            if not passes_filters(t, rules):
                continue
            if t["entry_ms"] <= busy_until or t["entry_ms"] < cool_until:
                continue
            res = simulate_trade(t, rules)
            exit_ms = t["entry_ms"] + res["exit_idx"] * BAR_MS
            busy_until = exit_ms
            if res["reason"] == "stop" and cool:
                cool_until = exit_ms + cool * BAR_MS
            out.append(dict(res, id=t["id"], sym=sym, strategy=t.get("strategy"), entry_ms=t["entry_ms"], exit_ms=exit_ms))
    return out


def metrics(results):
    n = len(results)
    if n == 0:
        return {"trades": 0, "win_pct": None, "profit_factor": None, "expectancy_r": None, "max_drawdown_r": 0.0, "avg_win_r": None, "avg_loss_r": None,
                "stopped": 0, "net_r": 0.0}
    r = [x["r"] for x in sorted(results, key=lambda x: x["exit_ms"])]
    w = sum(v for v in r if v > 0)
    lo = -sum(v for v in r if v < 0)
    cum, peak, dd = 0.0, 0.0, 0.0
    for v in r:
        cum += v
        peak = max(peak, cum)
        dd = max(dd, peak - cum)
    wins = [v for v in r if v > 0]
    losses = [v for v in r if v <= 0]
    return {"trades": n, "win_pct": round(100 * len(wins) / n, 1), "profit_factor": round(w / lo, 3) if lo > 0 else None,
            "expectancy_r": round(sum(r) / n, 4), "max_drawdown_r": round(dd, 2), "avg_win_r": round(sum(wins) / len(wins), 3) if wins else None,
            "avg_loss_r": round(sum(losses) / len(losses), 3) if losses else None, "stopped": sum(1 for x in results if x["reason"] == "stop"), "net_r": round(sum(r), 2)}


def compare(trades, rules, baseline=None):
    """Before / after: baseline = the original exits (no rule), after = `rules`. Also counts, per trade that exists in both, how many original
    stopped trades end better ('saved') and how many original target/time trades end worse ('cut')."""
    base = replay(trades, baseline or {})
    after = replay(trades, rules)
    bmap = {x["id"]: x for x in base}
    saved = cut = same = 0
    stopped_base = sum(1 for x in base if x["reason"] == "stop")
    for a in after:
        b = bmap.get(a["id"])
        if not b:
            continue
        d = a["r"] - b["r"]
        if abs(d) < 1e-9:
            same += 1
        elif b["reason"] == "stop" and d > 0:
            saved += 1
        elif b["reason"] != "stop" and d < 0:
            cut += 1
    dropped = len(base) - sum(1 for a in after if a["id"] in bmap)
    return {"before": metrics(base), "after": metrics(after), "stopped_trades_saved": saved, "winners_or_timeouts_cut": cut, "unchanged": same,
            "dropped_by_filters": dropped, "original_stopped": stopped_base}


def equity_curve(results):
    """[(exit_ms, cumulative R)] for a simple chart."""
    cum, out = 0.0, []
    for x in sorted(results, key=lambda x: x["exit_ms"]):
        cum += x["r"]
        out.append((x["exit_ms"], round(cum, 3)))
    return out


def rules_key(rules):
    import json
    return json.dumps(norm_rules(rules), sort_keys=True)
