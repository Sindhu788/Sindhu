"""SINDHU School: concept -> trade signal -> simulated trade (shared by the exams, the chart outcome overlay and the report cards).

Rules (frozen in school/config.json "trade"): decision on a CLOSED candle, entry at the OPEN of the next candle, stop beyond the concept's own invalidation
point (+ stop_buf_atr x ATR), target = rr x the stop distance, stop first when stop and target sit inside one candle, time exit at the close of the
max_hold-th candle, cost = side_cost per side on the fill (0.1 % fee + 0.05 % slippage). Net RR is counted AFTER costs; a signal below min_net_rr is
answered WAIT (it is never traded). R = net pnl / net risk, so a stopped trade is exactly -1 R.
"""
import bisect

import numpy as np

from school import concepts as K

CONCEPT_CLASSES = ("regime", "sr", "sweep", "ob", "fvg", "candle")


def _bar_of(c, close_time):
    """Index of the candle whose CLOSE time is close_time."""
    return int((close_time - c["t"][0]) // c["tf"]) - 1


def make_signals(c, cfg, anns=None, rs=None):
    """-> list of {concept, ann_id, idx (decision candle), side ('long'|'short'), stop (price), name}. Sorted by idx."""
    anns = anns or K.detect_all(c, cfg)
    rs = rs or K.regime_series(c, cfg)
    at = rs["atr"]
    buf = cfg["trade"]["stop_buf_atr"]
    h, l, o, cl, n = c["h"], c["l"], c["o"], c["c"], len(c["c"])
    out = []

    def add(concept, ann_id, i, side, stop, name=""):
        if i + 1 < n and not np.isnan(at[i]) and stop > 0:
            out.append({"concept": concept, "ann_id": ann_id, "idx": int(i), "side": side, "stop": float(stop), "name": name or concept})

    for a in anns.get("sweep", []):
        i = a["idx"]
        add("sweep", a["id"], i, a["side"], a["p1"] + buf * at[i] if a["side"] == "short" else a["p1"] - buf * at[i])
    for a in anns.get("ob", []):
        if not a["meta"].get("ended_at"):
            continue
        m = _bar_of(c, a["meta"]["ended_at"])
        if a["side"] == "long" and cl[m] > a["p0"]:
            add("ob", a["id"], m, "long", a["p0"] - buf * at[m])
        elif a["side"] == "short" and cl[m] < a["p1"]:
            add("ob", a["id"], m, "short", a["p1"] + buf * at[m])
    for a in anns.get("fvg", []):
        if not a["meta"].get("touched_at"):
            continue
        m = _bar_of(c, a["meta"]["touched_at"])
        if a["side"] == "long" and cl[m] > a["p0"]:
            add("fvg", a["id"], m, "long", a["p0"] - buf * at[m])
        elif a["side"] == "short" and cl[m] < a["p1"]:
            add("fvg", a["id"], m, "short", a["p1"] + buf * at[m])
    tol, mt = cfg["sr"]["touch_tol_atr"], cfg["sr"]["min_touches"]
    for a in anns.get("sr", []):
        pv = a["meta"]["pivots"]                                  # [(confirm idx, price, kind)] oldest first: the level only knows pivots confirmed so far
        confs = np.array([q[0] for q in pv])
        csum = np.concatenate([[0.0], np.cumsum([q[1] for q in pv])])
        chigh = np.concatenate([[0], np.cumsum([1 if q[2] == "high" else 0 for q in pv])])
        ms = np.arange(a["idx"] + 1, n - 1)
        if len(ms) == 0:
            continue
        k = np.searchsorted(confs, ms, side="right")
        okm = (k >= mt) & ~np.isnan(at[ms])
        kk = np.maximum(k, 1)
        lvl = csum[kk] / kk
        nh = chigh[kk]
        res = okm & (nh * 2 >= kk)                                # resistance or both (majority highs or tie)
        sup = okm & (nh * 2 <= kk)
        atm = at[ms]
        r_hit = res & (h[ms] >= lvl - tol * atm) & (cl[ms] < lvl) & (h[ms] <= lvl + 1.0 * atm)
        s_hit = sup & ~r_hit & (l[ms] <= lvl + tol * atm) & (cl[ms] > lvl) & (l[ms] >= lvl - 1.0 * atm)
        last = -999
        for q in np.flatnonzero(r_hit | s_hit):
            m = int(ms[q])
            if m - last < 10:
                continue
            if r_hit[q]:
                add("sr", a["id"], m, "short", max(h[m], lvl[q]) + buf * at[m], "resistance rejection")
            else:
                add("sr", a["id"], m, "long", min(l[m], lvl[q]) - buf * at[m], "support rejection")
            last = m
    for a in anns.get("candle", []):
        if a["side"] not in ("long", "short"):
            continue
        i = a["idx"]
        lo, hi = (l[i - 2:i + 1].min(), h[i - 2:i + 1].max()) if a["meta"]["name"] in ("morning_star", "evening_star") else (l[i], h[i])
        add("candle", a["id"], i, a["side"], lo - buf * at[i] if a["side"] == "long" else hi + buf * at[i], a["meta"]["name"])
    st, last = rs["state"], -999                                                   # trend-following concept: pullback resumption inside a regime
    for i in range(4, n - 1):
        if np.isnan(at[i]) or i - last < 6:
            continue
        if st[i] == 1 and cl[i - 1] < cl[i - 2] < cl[i - 3] and cl[i] > h[i - 1]:
            add("regime", f"regime:{int(c['t'][i])}", i, "long", l[i - 3:i + 1].min() - buf * at[i], "up-trend pullback resumes")
            last = i
        elif st[i] == -1 and cl[i - 1] > cl[i - 2] > cl[i - 3] and cl[i] < l[i - 1]:
            add("regime", f"regime:{int(c['t'][i])}", i, "short", h[i - 3:i + 1].max() + buf * at[i], "down-trend pullback resumes")
            last = i
    out.sort(key=lambda s: (s["idx"], s["concept"]))
    return out


def evaluate(c, sig, tcfg, force=False):
    """Entry at next open; returns {take (bool), why, ...trade fields...}. take False = WAIT (net RR below minimum or stop on the wrong side)."""
    sc, rr = tcfg["side_cost"], tcfg["rr"]
    e = sig["idx"] + 1
    en, stop, long_ = float(c["o"][e]), sig["stop"], sig["side"] == "long"
    if (long_ and stop >= en) or ((not long_) and stop <= en):
        return {"take": False, "why": "stop on the wrong side of the entry", "entry_idx": e}
    risk = abs(en - stop)
    tgt = en + rr * risk if long_ else en - rr * risk
    if tgt <= 0:
        return {"take": False, "why": "target below zero", "entry_idx": e}
    if long_:
        fill, risk_net, reward_net = en * (1 + sc), en * (1 + sc) - stop * (1 - sc), tgt * (1 - sc) - en * (1 + sc)
    else:
        fill, risk_net, reward_net = en * (1 - sc), stop * (1 + sc) - en * (1 - sc), en * (1 - sc) - tgt * (1 + sc)
    net_rr = reward_net / risk_net if risk_net > 0 else 0.0
    gated = net_rr < tcfg["min_net_rr"]
    if gated and not force:
        return {"take": False, "why": f"net RR {net_rr:.2f} < {tcfg['min_net_rr']}", "net_rr": round(net_rr, 3), "entry_idx": e}
    h, l, cl, n = c["h"], c["l"], c["c"], len(c["c"])
    last = min(n - 1, e + tcfg["max_hold"] - 1)
    ex_i, reason, px = None, None, None
    for m in range(e, last + 1):
        hit_stop = (l[m] <= stop) if long_ else (h[m] >= stop)
        hit_tgt = (h[m] >= tgt) if long_ else (l[m] <= tgt)
        if hit_stop:
            ex_i, reason, px = m, "stop", stop
            break
        if hit_tgt:
            ex_i, reason, px = m, "target", tgt
            break
    if ex_i is None:
        if last - e + 1 < tcfg["max_hold"]:
            return {"take": True, "open": True, "entry_idx": e, "entry": en, "stop": stop, "target": tgt, "net_rr": round(net_rr, 3), "side": sig["side"], "r": None, "gated": bool(gated)}
        ex_i, reason, px = last, "time", float(cl[last])
    pnl = (px * (1 - sc) - fill) if long_ else (fill - px * (1 + sc))
    r = pnl / risk_net
    return {"take": True, "open": False, "entry_idx": e, "exit_idx": int(ex_i), "entry": en, "exit": float(px), "stop": stop, "target": tgt, "net_rr": round(net_rr, 3),
            "r": round(float(r), 4), "reason": reason, "win": bool(r > 0), "side": sig["side"], "bars": int(ex_i - e + 1), "gated": bool(gated)}


def would_have_lost(ev):
    """For Wait scoring: a taken-or-not trade that would have lost net after costs (open trades are not scorable)."""
    return ev.get("r") is not None and ev["r"] <= 0
