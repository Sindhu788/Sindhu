"""SINDHU School, class 1: deterministic concept detectors on CLOSED candles (pure functions, numpy only).

Every detector returns standard annotations (dicts):
  id, type, side, t0, t1, p0, p1, strength, confirmed_at, idx, meta
times are epoch ms UTC. `confirmed_at` is the CLOSE time of the candle that makes the pattern knowable (open time + timeframe): nothing is ever
"known" earlier (no look-ahead). `idx` is that candle's index. A zone that is later mitigated / filled carries `meta.ended_at` (also a close time,
known only from that moment) and `t1`; replay mode hides these facts until their own time.
Definitions and parameters: docs/SCHOOL_CONCEPTS.md and school/config.json (frozen by hash before any exam).
"""
import hashlib
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CLASS_ORDER = ["regime", "sr", "sweep", "ob", "fvg", "candle"]      # fixed class order (1..6)


def load_config(path=None):
    with open(path or os.path.join(HERE, "config.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def config_hash(cfg):
    clean = {k: v for k, v in cfg.items() if k != "note"}
    return hashlib.sha256(json.dumps(clean, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]


def make_candles(t, o, h, l, c, v, tf_ms):
    a = {k: np.asarray(x, dtype=float) for k, x in (("o", o), ("h", h), ("l", l), ("c", c), ("v", v))}
    a["t"] = np.asarray(t, dtype=np.int64)
    a["tf"] = int(tf_ms)
    return a


def atr(c, n=14):
    """Causal ATR (simple mean of the true range of the last n closed candles); nan until n candles exist."""
    h, l, cl = c["h"], c["l"], c["c"]
    tr = np.empty(len(h))
    if len(h) == 0:
        return tr
    tr[0] = h[0] - l[0]
    tr[1:] = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - cl[:-1]), np.abs(l[1:] - cl[:-1])))
    out = np.full(len(h), np.nan)
    if len(h) >= n:
        cs = np.cumsum(np.insert(tr, 0, 0.0))
        out[n - 1:] = (cs[n:] - cs[:-n]) / n
    return out


def sma(x, n):
    out = np.full(len(x), np.nan)
    if len(x) >= n:
        cs = np.cumsum(np.insert(x, 0, 0.0))
        out[n - 1:] = (cs[n:] - cs[:-n]) / n
    return out


def pivots(c, n=3):
    """Swing points. A pivot high at i: h[i] > the n highs before it and >= the n highs after it. It is only KNOWN at bar i+n (conf)."""
    h, l = c["h"], c["l"]
    highs, lows = [], []
    for i in range(n, len(h) - n):
        if h[i] > h[i - n:i].max() and h[i] >= h[i + 1:i + n + 1].max():
            highs.append({"idx": i, "price": float(h[i]), "conf": i + n})
        if l[i] < l[i - n:i].min() and l[i] <= l[i + 1:i + n + 1].min():
            lows.append({"idx": i, "price": float(l[i]), "conf": i + n})
    return highs, lows


def _ann(kind, side, c, i0, i1, p0, p1, conf_idx, strength=1.0, meta=None, t1=None):
    tf = c["tf"]
    return {"id": f"{kind}:{int(c['t'][i0])}:{side}:{round(float(p0), 8)}", "type": kind, "side": side, "t0": int(c["t"][i0]), "t1": t1,
            "p0": float(p0), "p1": float(p1), "strength": float(strength), "confirmed_at": int(c["t"][conf_idx]) + tf, "idx": int(conf_idx), "meta": meta or {}}


# ---------------------------------------------------------------- 1 trend / regime
def regime_series(c, cfg):
    """Per-candle causal market state. state: +1 up (higher highs AND higher lows), -1 down (lower highs AND lower lows), 0 sideways.
    vol: +1 high, -1 low, 0 normal (ATR% against its own recent median). above200 / above50: close vs the simple averages (nan-safe -> 0)."""
    r = cfg["regime"]
    n = len(c["c"])
    highs, lows = pivots(c, cfg["pivot_n"])
    hb, lb = {}, {}
    for p in highs:
        hb.setdefault(p["conf"], []).append(p)
    for p in lows:
        lb.setdefault(p["conf"], []).append(p)
    state = np.zeros(n, dtype=np.int8)
    ph, pl = [], []
    for i in range(n):
        ph.extend(hb.get(i, []))
        pl.extend(lb.get(i, []))
        if len(ph) >= 2 and len(pl) >= 2:
            hh, hl = ph[-1]["price"] > ph[-2]["price"], pl[-1]["price"] > pl[-2]["price"]
            lh, ll = ph[-1]["price"] < ph[-2]["price"], pl[-1]["price"] < pl[-2]["price"]
            state[i] = 1 if (hh and hl) else -1 if (lh and ll) else 0
    a = atr(c, cfg["atr_n"])
    ap = a / c["c"] * 100
    vol = np.zeros(n, dtype=np.int8)
    w = r["vol_window"]
    if n > w:                                                       # same maths as the per-bar nanmedian loop, vectorised (window = the w bars BEFORE i)
        import warnings
        from numpy.lib.stride_tricks import sliding_window_view
        win = sliding_window_view(ap, w)[: n - w]                  # row k = ap[k : k + w]  ->  used for bar i = k + w
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            med = np.nanmedian(win, axis=1)
        cur = ap[w:]
        ok = ~np.isnan(cur) & (med > 0)
        hi = ok & (cur > r["vol_high_mult"] * med)
        lo = ok & ~hi & (cur < r["vol_low_mult"] * med)
        vol[w:] = np.where(hi, 1, np.where(lo, -1, 0)).astype(np.int8)
    s_f, s_s = sma(c["c"], r["sma_fast"]), sma(c["c"], r["sma_slow"])
    above50 = np.where(np.isnan(s_f), 0, np.where(c["c"] > s_f, 1, -1)).astype(np.int8)
    above200 = np.where(np.isnan(s_s), 0, np.where(c["c"] > s_s, 1, -1)).astype(np.int8)
    return {"state": state, "vol": vol, "above50": above50, "above200": above200, "sma_fast": s_f, "sma_slow": s_s, "atr": a}


def btc_master(btc_daily_close, sma_n=200):
    """BTC master filter on DAILY closed candles: +1 BTC above its 200-day average, -1 below, 0 unknown. Index i = day i (known at its close)."""
    s = sma(np.asarray(btc_daily_close, float), sma_n)
    return np.where(np.isnan(s), 0, np.where(np.asarray(btc_daily_close, float) > s, 1, -1)).astype(np.int8)


def detect_regime(c, cfg, rs=None):
    rs = rs or regime_series(c, cfg)
    st = rs["state"]
    out = []
    i, n, mr = 0, len(st), cfg["regime"]["min_run"]
    while i < n:
        j = i
        while j + 1 < n and st[j + 1] == st[i]:
            j += 1
        if j - i + 1 >= mr:
            side = {1: "up", -1: "down", 0: "range"}[int(st[i])]
            seg = slice(i, j + 1)
            out.append(_ann("regime", side, c, i, j, float(c["l"][seg].min()), float(c["h"][seg].max()), i, 1.0,
                            {"vol": int(rs["vol"][i]), "above200": int(rs["above200"][i])}, t1=int(c["t"][j]) + c["tf"]))
        i = j + 1
    return out


# ---------------------------------------------------------------- 2 support / resistance
def detect_sr(c, cfg):
    k = cfg["sr"]
    a = atr(c, cfg["atr_n"])
    highs, lows = pivots(c, cfg["pivot_n"])
    allp = sorted([dict(p, kind="high") for p in highs] + [dict(p, kind="low") for p in lows], key=lambda p: (p["conf"], p["idx"]))
    clusters = []
    for p in allp:
        at = a[p["conf"]]
        if np.isnan(at):
            continue
        best, bd = None, None
        for cl in clusters:
            d = abs(p["price"] - cl["price"])
            if d <= k["tol_atr"] * at and (bd is None or d < bd):
                best, bd = cl, d
        if best is None:
            clusters.append({"price": p["price"], "pivots": [p]})
        else:
            best["pivots"].append(p)
            best["price"] = float(np.mean([q["price"] for q in best["pivots"]]))
    out = []
    for cl in clusters:
        ps = cl["pivots"]
        if len(ps) < k["min_touches"]:
            continue
        ps_sorted = sorted(ps, key=lambda q: q["conf"])
        conf = ps_sorted[k["min_touches"] - 1]["conf"]
        nh = sum(1 for q in ps if q["kind"] == "high")
        kind = "resistance" if nh > len(ps) - nh else "support" if nh < len(ps) - nh else "both"
        out.append(_ann("sr", "neutral", c, ps_sorted[0]["idx"], len(c["c"]) - 1, cl["price"], cl["price"], conf, len(ps),
                        {"kind": kind, "touch_times": [int(c["t"][q["conf"]]) + c["tf"] for q in ps_sorted], "last_touch_idx": ps_sorted[-1]["idx"],
                         "pivots": [[int(q["conf"]), float(q["price"]), q["kind"]] for q in ps_sorted]}))
    return out


# ---------------------------------------------------------------- 3 liquidity sweep
def detect_sweep(c, cfg):
    k = cfg["sweep"]
    a = atr(c, cfg["atr_n"])
    highs, lows = pivots(c, cfg["pivot_n"])
    hb, lb = {}, {}
    for p in highs:
        hb.setdefault(p["conf"], []).append(p)
    for p in lows:
        lb.setdefault(p["conf"], []).append(p)
    h, l, cl = c["h"], c["l"], c["c"]
    act_h, act_l, out = [], [], []
    for i in range(len(cl)):
        for lst, newp, key in ((act_h, hb.get(i, []), "h"), (act_l, lb.get(i, []), "l")):
            for p in newp:
                lvl = dict(p, eq=False)
                for q in lst:                                   # equal highs / lows: a second pivot within tolerance
                    at = a[i]
                    if not np.isnan(at) and abs(q["price"] - p["price"]) <= k["equal_tol_atr"] * at:
                        lvl["eq"] = True
                        lvl["price"] = max(q["price"], p["price"]) if key == "h" else min(q["price"], p["price"])
                lst.append(lvl)
        at = a[i]
        if np.isnan(at):
            continue
        for lst, sign in ((act_h, 1), (act_l, -1)):
            for lvl in list(lst):
                if i - lvl["conf"] > k["max_age"]:
                    lst.remove(lvl)
                    continue
                if i <= lvl["conf"]:
                    continue
                if sign == 1:
                    swept = h[i] > lvl["price"] + k["min_wick_atr"] * at and cl[i] < lvl["price"]
                    broke = cl[i] > lvl["price"]
                else:
                    swept = l[i] < lvl["price"] - k["min_wick_atr"] * at and cl[i] > lvl["price"]
                    broke = cl[i] < lvl["price"]
                if swept:
                    side = "short" if sign == 1 else "long"
                    ext = float(h[i] if sign == 1 else l[i])
                    out.append(_ann("sweep", side, c, lvl["idx"], i, lvl["price"], ext, i, 2.0 if lvl["eq"] else 1.0,
                                    {"equal_level": bool(lvl["eq"]), "swept_level": lvl["price"], "extreme": ext, "bar_t": int(c["t"][i])}, t1=int(c["t"][i]) + c["tf"]))
                    lst.remove(lvl)
                elif broke:
                    lst.remove(lvl)                              # closed beyond it: accepted, no longer a sweep target
    return out


# ---------------------------------------------------------------- 4 order block
def detect_ob(c, cfg):
    k = cfg["ob"]
    a = atr(c, cfg["atr_n"])
    highs, lows = pivots(c, cfg["pivot_n"])
    hb, lb = {}, {}
    for p in highs:
        hb.setdefault(p["conf"], []).append(p)
    for p in lows:
        lb.setdefault(p["conf"], []).append(p)
    o, h, l, cl = c["o"], c["h"], c["l"], c["c"]
    n = len(cl)
    ph, pl, used_h, used_l, out = [], [], set(), set(), []
    for i in range(n):
        ph.extend(hb.get(i, []))
        pl.extend(lb.get(i, []))
        at = a[i]
        if np.isnan(at) or i < k["look_bars"]:
            continue
        # bullish: close breaks the last confirmed swing high (BOS) with a displacement of >= impulse_atr ATR from the window low
        if ph and ph[-1]["idx"] not in used_h and cl[i] > ph[-1]["price"]:
            lo = l[i - k["look_bars"]:i + 1].min()
            if cl[i] - lo >= k["impulse_atr"] * at:
                for j in range(i - 1, i - k["look_bars"] - 1, -1):
                    if cl[j] < o[j] and l[j + 1:i + 1].min() >= l[j]:
                        out.append(_ob(c, j, i, "long", h[j], l[j], ph[-1]["price"], k))
                        used_h.add(ph[-1]["idx"])
                        break
        if pl and pl[-1]["idx"] not in used_l and cl[i] < pl[-1]["price"]:
            hi = h[i - k["look_bars"]:i + 1].max()
            if hi - cl[i] >= k["impulse_atr"] * at:
                for j in range(i - 1, i - k["look_bars"] - 1, -1):
                    if cl[j] > o[j] and h[j + 1:i + 1].max() <= h[j]:
                        out.append(_ob(c, j, i, "short", h[j], l[j], pl[-1]["price"], k))
                        used_l.add(pl[-1]["idx"])
                        break
    return out


def _ob(c, j, i, side, top, bot, broken, k):
    h, l, cl, n = c["h"], c["l"], c["c"], len(c["c"])
    end = None
    inval = None
    for m in range(i + 1, min(n, i + 1 + k["max_age"])):
        if side == "long":
            if inval is None and cl[m] < bot:
                inval = m
            if end is None and l[m] <= top:
                end = m
        else:
            if inval is None and cl[m] > top:
                inval = m
            if end is None and h[m] >= bot:
                end = m
        if end is not None and inval is not None:
            break
    meta = {"bos_level": float(broken), "ob_bar_t": int(c["t"][j]), "mitigated": end is not None, "invalidated": inval is not None}
    if end is not None:
        meta["ended_at"] = int(c["t"][end]) + c["tf"]
    if inval is not None:
        meta["invalidated_at"] = int(c["t"][inval]) + c["tf"]
    return _ann("ob", side, c, j, i, bot, top, i, 1.0, meta, t1=meta.get("ended_at"))


# ---------------------------------------------------------------- 5 fair value gap
def detect_fvg(c, cfg):
    k = cfg["fvg"]
    a = atr(c, cfg["atr_n"])
    h, l, n = c["h"], c["l"], len(c["c"])
    out = []
    for i in range(2, n):
        at = a[i]
        if np.isnan(at):
            continue
        if l[i] > h[i - 2] and (l[i] - h[i - 2]) >= k["min_gap_atr"] * at:
            side, lo, hi = "long", float(h[i - 2]), float(l[i])
        elif h[i] < l[i - 2] and (l[i - 2] - h[i]) >= k["min_gap_atr"] * at:
            side, lo, hi = "short", float(h[i]), float(l[i - 2])
        else:
            continue
        touched = filled = None
        for m in range(i + 1, min(n, i + 1 + k["max_age"])):
            if side == "long":
                if touched is None and l[m] < hi:
                    touched = m
                if l[m] <= lo:
                    filled = m
                    break
            else:
                if touched is None and h[m] > lo:
                    touched = m
                if h[m] >= hi:
                    filled = m
                    break
        meta = {"filled": filled is not None, "gap_atr": round((hi - lo) / at, 2)}
        if touched is not None:
            meta["touched_at"] = int(c["t"][touched]) + c["tf"]
        if filled is not None:
            meta["ended_at"] = int(c["t"][filled]) + c["tf"]
        out.append(_ann("fvg", side, c, i - 1, i, lo, hi, i, 1.0, meta, t1=meta.get("ended_at")))
    return out


# ---------------------------------------------------------------- 6 candlestick patterns
def detect_candle(c, cfg):
    k = cfg["candle"]
    a = atr(c, cfg["atr_n"])
    o, h, l, cl, n = c["o"], c["h"], c["l"], c["c"], len(c["c"])
    out = []

    def mk(i, name, side, label):
        out.append(_ann("pattern", side, c, i, i, l[i], h[i], i, 1.0, {"name": name, "label": label}, t1=int(c["t"][i]) + c["tf"]))
    for i in range(max(2, k["trend_bars"]), n):
        at = a[i]
        if np.isnan(at):
            continue
        body, rng = abs(cl[i] - o[i]), h[i] - l[i]
        if rng <= 0:
            continue
        uw, lw = h[i] - max(o[i], cl[i]), min(o[i], cl[i]) - l[i]
        down = cl[i - 1] < cl[i - k["trend_bars"]]
        up = cl[i - 1] > cl[i - k["trend_bars"]]
        pb, prng = abs(cl[i - 1] - o[i - 1]), h[i - 1] - l[i - 1]
        if body <= k["doji_body"] * rng:
            mk(i, "doji", "neutral", "Doji")
        if body > 0 and lw >= k["hammer_wick"] * body and uw <= k["hammer_opp_wick"] * rng and down:
            mk(i, "hammer", "long", "Hammer")
        if body > 0 and uw >= k["hammer_wick"] * body and lw <= k["hammer_opp_wick"] * rng and up:
            mk(i, "shooting_star", "short", "Shooting star")
        if lw >= k["pin_wick"] * rng and l[i] < l[i - 1] and cl[i] > l[i - 1]:
            mk(i, "pin_bar", "long", "Pin bar")
        elif uw >= k["pin_wick"] * rng and h[i] > h[i - 1] and cl[i] < h[i - 1]:
            mk(i, "pin_bar", "short", "Pin bar")
        if body >= k["engulf_min_body_atr"] * at and body > pb:
            if cl[i - 1] < o[i - 1] and cl[i] > o[i] and o[i] <= cl[i - 1] and cl[i] >= o[i - 1]:
                mk(i, "bullish_engulfing", "long", "Bull engulfing")
            elif cl[i - 1] > o[i - 1] and cl[i] < o[i] and o[i] >= cl[i - 1] and cl[i] <= o[i - 1]:
                mk(i, "bearish_engulfing", "short", "Bear engulfing")
        b2 = abs(cl[i - 2] - o[i - 2])
        if b2 >= k["engulf_min_body_atr"] * at and pb <= k["star_small_body"] * b2:
            mid = (o[i - 2] + cl[i - 2]) / 2
            if cl[i - 2] < o[i - 2] and cl[i] > o[i] and cl[i] > mid:
                mk(i, "morning_star", "long", "Morning star")
            elif cl[i - 2] > o[i - 2] and cl[i] < o[i] and cl[i] < mid:
                mk(i, "evening_star", "short", "Evening star")
        if h[i] < h[i - 1] and l[i] > l[i - 1]:
            mk(i, "inside_bar", "neutral", "Inside bar")
    return out


DETECTORS = {"regime": detect_regime, "sr": detect_sr, "sweep": detect_sweep, "ob": detect_ob, "fvg": detect_fvg, "candle": detect_candle}


def detect_all(c, cfg=None, classes=None):
    cfg = cfg or load_config()
    out = {}
    for name in (classes or CLASS_ORDER):
        out[name] = DETECTORS[name](c, cfg)
    return out
