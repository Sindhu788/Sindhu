"""Master plan V4 M2: chart-concept detectors. Pure numpy, CLOSED CANDLES ONLY: every output at index i uses bars <= i.

Inputs are aligned float arrays (o, h, l, c, v) of one symbol and timeframe. Each detector returns arrays of length n; an "event"
array is True on the bar whose CLOSE confirms the event (that is the earliest moment it is known). Bullish (long) events are what the
hypotheses trade (long-only spot); bearish ones are detected for the chart only (double top), never traded.

Concepts: market structure swings + BOS / CHoCH, support/resistance clusters (ATR tolerance, >= 2 touches), liquidity sweep,
order block retest, fair value gap (FVG) retest, breakout + retest, double bottom / double top, range breakout, simple triangle
breakout, volume confirmation (volume >= average of the previous 20 bars)."""
import numpy as np


def atr(h, l, c, n=14):
    pc = np.concatenate([[np.nan], c[:-1]])
    tr = np.fmax(h - l, np.fmax(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    out = np.full(len(c), np.nan)
    if len(c) >= n:
        cs = np.cumsum(tr)
        out[n - 1:] = (cs[n - 1:] - np.concatenate([[0.0], cs[:-n]])) / n
    return out


def swings(h, l, k=3):
    """Pivot high at bar j = h[j] is the max of h[j-k .. j+k]; it is CONFIRMED (known) at bar j + k.
    Returns (sh_price, sl_price): at confirm bar i = j + k the pivot price, else NaN; plus the pivot bar index arrays."""
    n = len(h)
    sh, sl = np.full(n, np.nan), np.full(n, np.nan)
    shi, sli = np.full(n, -1), np.full(n, -1)
    for i in range(2 * k, n):
        j = i - k
        wh, wl = h[j - k:i + 1], l[j - k:i + 1]
        if h[j] == np.max(wh) and np.argmax(wh) == k:
            sh[i], shi[i] = h[j], j
        if l[j] == np.min(wl) and np.argmin(wl) == k:
            sl[i], sli[i] = l[j], j
    return sh, sl, shi, sli


def structure(h, l, c, k=3):
    """Market structure from confirmed swings. trend: +1 after a close above the last swing high, -1 after a close below the last
    swing low. bos_up = close breaks the last swing high while trend was already +1 (continuation); choch_up = the same break while
    the trend was -1 or 0 (change of character). Each swing level is broken at most once."""
    n = len(c)
    sh, sl, _, _ = swings(h, l, k)
    trend = np.zeros(n)
    bos_up, choch_up, bos_dn, choch_dn = (np.zeros(n, dtype=bool) for _ in range(4))
    last_h = last_l = np.nan
    cur = 0
    for i in range(n):
        if not np.isnan(sh[i]):
            last_h = sh[i]
        if not np.isnan(sl[i]):
            last_l = sl[i]
        if not np.isnan(last_h) and c[i] > last_h:
            (bos_up if cur == 1 else choch_up)[i] = True
            cur, last_h = 1, np.nan
        elif not np.isnan(last_l) and c[i] < last_l:
            (bos_dn if cur == -1 else choch_dn)[i] = True
            cur, last_l = -1, np.nan
        trend[i] = cur
    return {"trend": trend, "bos_up": bos_up, "choch_up": choch_up, "bos_dn": bos_dn, "choch_dn": choch_dn}


def volume_confirm(v, n=20):
    out = np.zeros(len(v), dtype=bool)
    for i in range(n, len(v)):
        out[i] = v[i] >= np.mean(v[i - n:i])
    return out


def sr_levels(h, l, c, a, i, k=3, lookback=150, tol=0.5, min_touches=2, _cache=None):
    """Support/resistance levels known at bar i: confirmed swing highs and lows of the last `lookback` bars, clustered when within
    tol x ATR(i); a level needs >= min_touches swing points. Returns sorted level prices (cluster means)."""
    sh, sl, _, _ = _cache if _cache is not None else swings(h, l, k)
    lo = max(0, i - lookback)
    pts = np.concatenate([sh[lo:i + 1][~np.isnan(sh[lo:i + 1])], sl[lo:i + 1][~np.isnan(sl[lo:i + 1])]])
    if len(pts) < min_touches or np.isnan(a[i]):
        return []
    pts = np.sort(pts)
    levels, group = [], [pts[0]]
    for x in pts[1:]:
        if x - group[0] <= tol * a[i]:
            group.append(x)
        else:
            if len(group) >= min_touches:
                levels.append(float(np.mean(group)))
            group = [x]
    if len(group) >= min_touches:
        levels.append(float(np.mean(group)))
    return levels


def sr_bounce(h, l, c, k=3, lookback=150, tol=0.5, min_touches=2):
    """Bullish: the bar's low reaches within tol x ATR of a support level (a level below the previous close) and the bar closes above it."""
    n = len(c)
    a = atr(h, l, c)
    cache = swings(h, l, k)
    out = np.zeros(n, dtype=bool)
    for i in range(1, n):
        for lv in sr_levels(h, l, c, a, i - 1, k, lookback, tol, min_touches, cache):   # levels known BEFORE bar i
            if lv < c[i - 1] and l[i] <= lv + tol * a[i - 1] and c[i] > lv:
                out[i] = True
                break
    return out


def liquidity_sweep(h, l, c, k=3):
    """Bullish sweep: the low trades below the last confirmed swing low, but the bar closes back above it (stops taken, then rejected)."""
    _, sl, _, _ = swings(h, l, k)
    out = np.zeros(len(c), dtype=bool)
    last = np.nan
    for i in range(len(c)):
        if not np.isnan(last) and l[i] < last and c[i] > last:
            out[i] = True
            last = np.nan                         # one sweep per level
        if not np.isnan(sl[i]):
            last = sl[i]
    return out


def order_block_retest(o, h, l, c, k=3, valid=50):
    """Bullish order block = the last down candle (close < open) before a bullish BOS/CHoCH. Event: within `valid` bars after the
    break, a bar trades into the block (low <= block high) and closes above the block low. One retest per block."""
    st = structure(h, l, c, k)
    brk = st["bos_up"] | st["choch_up"]
    out = np.zeros(len(c), dtype=bool)
    zone = None
    for i in range(len(c)):
        if zone is not None:
            zl, zh, born = zone
            if i - born > valid:
                zone = None
            elif l[i] <= zh and c[i] > zl:
                out[i] = True
                zone = None
        if brk[i]:
            downs = np.where(c[:i] < o[:i])[0]
            if len(downs):
                j = downs[-1]
                zone = (l[j], h[j], i)
    return out


def fvg_retest(h, l, c, valid=30):
    """Bullish fair value gap: low[j] > high[j-2] (a gap left by bar j-1), known at the close of j. Event: a later bar within `valid`
    bars dips into the gap (low <= low[j]) and closes above the gap bottom (high[j-2]). One retest per gap; newest gap only."""
    out = np.zeros(len(c), dtype=bool)
    gap = None
    for i in range(len(c)):
        if gap is not None:
            bottom, top, born = gap
            if i - born > valid or c[i] < bottom:
                gap = None
            elif i > born and l[i] <= top and c[i] > bottom:
                out[i] = True
                gap = None
        if i >= 2 and l[i] > h[i - 2]:
            gap = (h[i - 2], l[i], i)
    return out


def breakout_retest(h, l, c, n=20, within=10, tol=0.25):
    """Breakout = close above the highest high of the previous n bars. Retest event: within `within` bars the low comes back to the
    breakout level (<= level + tol x ATR) and the bar closes above the level."""
    a = atr(h, l, c)
    out = np.zeros(len(c), dtype=bool)
    brk = None
    for i in range(n, len(c)):
        if brk is not None:
            lv, born = brk
            if i - born > within or c[i] < lv - tol * a[i]:
                brk = None
            elif l[i] <= lv + tol * a[i] and c[i] > lv:
                out[i] = True
                brk = None
        lvl = np.max(h[i - n:i])
        if c[i] > lvl and brk is None:
            brk = (lvl, i)
    return out


def double_bottom(h, l, c, k=3, tol=0.5, min_gap=5, valid=40):
    """Two confirmed swing lows within tol x ATR, at least min_gap bars apart; event = first close above the highest high between them
    (the neckline), within `valid` bars of the second low's confirmation."""
    a = atr(h, l, c)
    _, sl, _, sli = swings(h, l, k)
    out = np.zeros(len(c), dtype=bool)
    lows = []
    setup = None
    for i in range(len(c)):
        if setup is not None:
            neck, born = setup
            if i - born > valid:
                setup = None
            elif c[i] > neck:
                out[i] = True
                setup = None
        if not np.isnan(sl[i]):
            j = int(sli[i])
            for (p0, j0) in reversed(lows[-5:]):
                if j - j0 >= min_gap and not np.isnan(a[i]) and abs(sl[i] - p0) <= tol * a[i]:
                    setup = (float(np.max(h[j0:j + 1])), i)
                    break
            lows.append((sl[i], j))
    return out


def double_top(h, l, c, k=3, tol=0.5, min_gap=5, valid=40):
    """Mirror of double_bottom (bearish; chart only, never traded long-only)."""
    return double_bottom(-l, -h, -c, k, tol, min_gap, valid)


def range_breakout(h, l, c, n=30, max_width_atr=4.0):
    """Range = the previous n bars span (max high - min low) <= max_width_atr x ATR; event = close above the range high."""
    a = atr(h, l, c)
    out = np.zeros(len(c), dtype=bool)
    for i in range(n, len(c)):
        hi, lo = np.max(h[i - n:i]), np.min(l[i - n:i])
        if not np.isnan(a[i - 1]) and hi - lo <= max_width_atr * a[i - 1] and c[i] > hi:
            out[i] = True
    return out


def triangle_breakout(h, l, c, k=3, valid=30):
    """Simple triangle: the last two confirmed swing highs descend AND the last two swing lows ascend (converging); event = first close
    above the last swing high while the pattern is valid."""
    sh, sl, _, _ = swings(h, l, k)
    out = np.zeros(len(c), dtype=bool)
    hs, ls = [], []
    armed = None
    for i in range(len(c)):
        if not np.isnan(sh[i]):
            hs.append(sh[i])
        if not np.isnan(sl[i]):
            ls.append(sl[i])
        if len(hs) >= 2 and len(ls) >= 2 and hs[-1] < hs[-2] and ls[-1] > ls[-2] and (not np.isnan(sh[i]) or not np.isnan(sl[i])):
            armed = (hs[-1], i)
        if armed is not None:
            lv, born = armed
            if i - born > valid:
                armed = None
            elif c[i] > lv:
                out[i] = True
                armed = None
    return out


CONCEPTS = {
    "BOS": lambda o, h, l, c, v: structure(h, l, c)["bos_up"],
    "CHOCH": lambda o, h, l, c, v: structure(h, l, c)["choch_up"],
    "SR_BOUNCE": lambda o, h, l, c, v: sr_bounce(h, l, c),
    "SWEEP": lambda o, h, l, c, v: liquidity_sweep(h, l, c),
    "OB": lambda o, h, l, c, v: order_block_retest(o, h, l, c),
    "FVG": lambda o, h, l, c, v: fvg_retest(h, l, c),
    "BRK_RETEST": lambda o, h, l, c, v: breakout_retest(h, l, c),
    "DBL_BOTTOM": lambda o, h, l, c, v: double_bottom(h, l, c),
    "RANGE_BRK": lambda o, h, l, c, v: range_breakout(h, l, c),
    "TRIANGLE": lambda o, h, l, c, v: triangle_breakout(h, l, c),
}
NEEDS_VOLUME = {"BOS", "CHOCH", "DBL_BOTTOM", "RANGE_BRK", "TRIANGLE"}     # breakout-type concepts need volume confirmation


def detect_all(o, h, l, c, v):
    """{concept: bool array} (+ "VOLUME_OK", "DOUBLE_TOP"). For the chart / shadow use; records nothing, trades nothing."""
    out = {name: f(o, h, l, c, v) for name, f in CONCEPTS.items()}
    out["VOLUME_OK"] = volume_confirm(v)
    out["DOUBLE_TOP"] = double_top(h, l, c)
    return out
