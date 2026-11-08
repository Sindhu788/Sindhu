"""Master plan D2: candle data-quality monitor (pure checks + a tiny in-memory status board).

What: check_frame() inspects one OHLCV frame (one symbol, one timeframe) and grades it OK / DEGRADED / BLOCKED.
QualityBoard keeps the latest grade per (symbol, timeframe) so the engine can ask "may this coin open NEW trades?"
and log one line per status CHANGE instead of one line per check.

Why: strategies trust the candles blindly. A missing run of candles, duplicated or shuffled rows, a frozen feed or a
bad print (one absurd candle) silently produce wrong indicators and wrong signals. Better to skip new entries on that
coin than to trade on broken data. This is a paper-trading system; nothing here places orders.

Input frame: pandas DataFrame indexed by a UTC DatetimeIndex of candle OPEN times, columns open/high/low/close/volume.
A candle is CLOSED when open + period <= now_ms. A still-forming last candle is ignored for every content check
(gaps, zero volume, spikes, stale); only duplicates / out-of-order look at the raw index.

Rules:
- BLOCKED: duplicate timestamps, out-of-order timestamps, a gap of more than 2 consecutive missing candles, a stale
  feed (newest closed candle closed more than `stale_after_candles` periods before now_ms), an empty frame or no closed
  candle at all.
- DEGRADED: 1-2 consecutive missing candles, unconfirmed price spikes, zero-volume candles, NaN values in OHLC.
- OK otherwise.
Spikes: a closed candle whose high-low range, or abs close-to-close change, exceeds atr_mult * ATR(14) of the preceding
bars (ATR = simple mean of the previous 14 true ranges). A spike is "confirmed" (a real move, not counted) when the next
closed candle's close also stays more than atr_mult * ATR away from the pre-spike close; otherwise it is unconfirmed
(bad-print suspicion) and counted in `spikes`. An unconfirmed spike is kept out of the ATR and out of the next bar's
close-to-close reference, so one bad candle is counted once. Spikes only ever mean "suspicious data" (DEGRADED);
they are never a trade signal.

Deterministic, no network, no database, never raises from check_frame (a broken input is reported as BLOCKED).
"""
import math
import re
import threading
from collections import deque

import numpy as np
import pandas as pd

OK = "OK"
DEGRADED = "DEGRADED"
BLOCKED = "BLOCKED"
_RANK = {OK: 0, DEGRADED: 1, BLOCKED: 2}
_UNIT_MS = {"s": 1_000, "m": 60_000, "h": 3_600_000, "d": 86_400_000, "w": 604_800_000}
ATR_PERIOD = 14


def timeframe_ms(timeframe):
    """'1m' -> 60000, '4h' -> 14400000, '1d' -> 86400000. Raises ValueError on an unknown string."""
    m = re.fullmatch(r"\s*(\d+)\s*([smhdw])\s*", str(timeframe or ""))
    if not m or int(m.group(1)) <= 0:
        raise ValueError(f"unknown timeframe: {timeframe!r}")
    return int(m.group(1)) * _UNIT_MS[m.group(2)]


def worst_status(statuses):
    """Worst of an iterable of statuses (OK when empty)."""
    worst = OK
    for s in statuses:
        if _RANK.get(s, 2) > _RANK[worst]:
            worst = s if s in _RANK else BLOCKED
    return worst


def _index_ms(index):
    idx = pd.DatetimeIndex(index)
    if idx.tz is None:
        idx = idx.tz_localize("UTC")
    else:
        idx = idx.tz_convert("UTC")
    delta = idx.tz_localize(None) - pd.Timestamp("1970-01-01")
    return np.asarray(delta // pd.Timedelta(milliseconds=1), dtype="int64")


def _result(status=OK, issues=None, **counts):
    out = {"status": status, "issues": list(issues or []), "gaps": 0, "max_gap": 0, "duplicates": 0,
           "out_of_order": 0, "zero_volume": 0, "spikes": 0, "stale": False}
    out.update(counts)
    return out


def _count_spikes(high, low, close, atr_mult):
    """Returns (unconfirmed_spikes, confirmed_spikes) over closed, sorted, de-duplicated bars."""
    n = len(close)
    trs = deque(maxlen=ATR_PERIOD)
    unconfirmed = confirmed = 0
    prev_close = None
    for i in range(n):
        h, l, c = float(high[i]), float(low[i]), float(close[i])
        if not (math.isfinite(h) and math.isfinite(l) and math.isfinite(c)):
            continue
        rng = h - l
        if prev_close is None:
            trs.append(rng)
            prev_close = c
            continue
        tr = max(rng, abs(h - prev_close), abs(l - prev_close))
        if len(trs) == ATR_PERIOD:
            atr = sum(trs) / ATR_PERIOD
            limit = atr_mult * atr
            if atr > 0 and (rng > limit or abs(c - prev_close) > limit):
                nxt = None
                for j in range(i + 1, n):
                    if math.isfinite(float(close[j])):
                        nxt = float(close[j])
                        break
                if nxt is not None and abs(c - prev_close) > limit and abs(nxt - prev_close) > limit:
                    confirmed += 1  # the new level held on the next candle: a real move
                else:
                    unconfirmed += 1  # bad-print suspicion: keep it out of ATR and of the next bar's reference
                    continue
        trs.append(tr)
        prev_close = c
    return unconfirmed, confirmed


def check_frame(df, timeframe, now_ms, *, atr_mult=8.0, stale_after_candles=2, cross_check=None):
    """Grade one OHLCV frame. Returns {status, issues, gaps, max_gap, duplicates, out_of_order, zero_volume,
    spikes, stale} plus informational keys (spikes_confirmed, nan_rows, closed_candles, newest_closed_open_ms).

    cross_check (optional, D4): a paper_trading.cross_check.check_close() result for this coin. Only used when there
    are unconfirmed spikes. MISMATCH (second exchange disagrees) escalates DEGRADED to BLOCKED. AGREE / UNAVAILABLE /
    None never relax anything (gates only get stricter); AGREE is just noted in the issues."""
    try:
        period = timeframe_ms(timeframe)
    except ValueError as e:
        return _result(BLOCKED, [str(e)])
    if df is None or len(df) == 0:
        return _result(BLOCKED, ["empty frame"], stale=True)
    try:
        ms = _index_ms(df.index)
    except Exception:
        return _result(BLOCKED, ["index is not a datetime index"])
    missing_cols = [c for c in ("open", "high", "low", "close", "volume") if c not in df.columns]
    if missing_cols:
        return _result(BLOCKED, ["missing columns: " + ",".join(missing_cols)])

    now_ms = int(now_ms)
    issues = []
    blocked = degraded = False

    duplicates = int(pd.Index(ms).duplicated().sum())
    out_of_order = int((np.diff(ms) < 0).sum()) if len(ms) > 1 else 0
    if duplicates:
        issues.append(f"duplicate candles: {duplicates}")
        blocked = True
    if out_of_order:
        issues.append(f"out-of-order candles: {out_of_order}")
        blocked = True

    # Content checks on CLOSED candles only, sorted and de-duplicated (keep the last copy).
    frame = df.copy()
    frame.index = ms
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()
    frame = frame[frame.index.values + period <= now_ms]
    closed = len(frame)

    gaps = max_gap = zero_volume = spikes = confirmed = nan_rows = 0
    stale = True
    newest_closed = None
    if closed == 0:
        issues.append("no closed candle")
        blocked = True
    else:
        t = frame.index.values.astype("int64")
        newest_closed = int(t[-1])
        if closed > 1:
            steps = np.diff(t)
            missing = np.where(steps > period, np.rint(steps / period).astype("int64") - 1, 0)
            missing = np.maximum(missing, 0)
            gaps = int(missing.sum())
            max_gap = int(missing.max())
        if max_gap > 2:
            issues.append(f"gap: {max_gap} missing candles in a row ({gaps} missing in total)")
            blocked = True
        elif gaps:
            issues.append(f"gap: {gaps} missing candle(s)")
            degraded = True

        age_ms = now_ms - (newest_closed + period)  # time since the newest closed candle closed
        stale = age_ms > stale_after_candles * period
        if stale:
            issues.append(f"stale feed: newest closed candle closed {age_ms // 1000}s ago")
            blocked = True

        vol = pd.to_numeric(frame["volume"], errors="coerce")
        zero_volume = int((vol == 0).sum())
        if zero_volume:
            issues.append(f"zero-volume candles: {zero_volume}")
            degraded = True

        ohlc = frame[["open", "high", "low", "close"]].apply(pd.to_numeric, errors="coerce")
        nan_rows = int(ohlc.isna().any(axis=1).sum())
        if nan_rows:
            issues.append(f"candles with missing prices: {nan_rows}")
            degraded = True

        spikes, confirmed = _count_spikes(ohlc["high"].values, ohlc["low"].values, ohlc["close"].values, float(atr_mult))
        if spikes:
            issues.append(f"unconfirmed price spikes: {spikes}")
            degraded = True
            xc = cross_check.get("status") if isinstance(cross_check, dict) else None
            if xc == "MISMATCH":
                issues.append(f"cross-check mismatch vs {cross_check.get('source')}: {cross_check.get('diff_pct')}%")
                blocked = True
            elif xc == "AGREE":
                issues.append(f"cross-check agrees with {cross_check.get('source')} (spike still unconfirmed)")

    status = BLOCKED if blocked else (DEGRADED if degraded else OK)
    return _result(status, issues, gaps=gaps, max_gap=max_gap, duplicates=duplicates, out_of_order=out_of_order,
                   zero_volume=zero_volume, spikes=spikes, stale=bool(stale), spikes_confirmed=confirmed,
                   nan_rows=nan_rows, closed_candles=closed, newest_closed_open_ms=newest_closed)


class QualityBoard:
    """Latest data-quality status per (symbol, timeframe). Thread-safe.

    A symbol/timeframe never seen before counts as OK (no data-quality verdict means no reason to block), so the first
    update returns True only when it is not OK. That keeps startup quiet: one log line per real status change.
    """

    def __init__(self, alert_on_blocked=False):
        self.alert_on_blocked = bool(alert_on_blocked)
        self._lock = threading.Lock()
        self._status = {}  # symbol -> {timeframe: status}
        self._issues = {}  # (symbol, timeframe) -> list of issues

    def update(self, symbol, timeframe, result):
        """Store a check_frame() result (or a bare status string). Returns True only when the status changed."""
        status = result.get("status") if isinstance(result, dict) else result
        if status not in _RANK:
            status = BLOCKED
        issues = list(result.get("issues") or []) if isinstance(result, dict) else []
        with self._lock:
            per_tf = self._status.setdefault(symbol, {})
            previous = per_tf.get(timeframe, OK)
            per_tf[timeframe] = status
            self._issues[(symbol, timeframe)] = issues
            changed = previous != status
        if changed and status == BLOCKED and self.alert_on_blocked:
            try:                                          # master plan V3 X15: fail-soft, non-blocking
                from paper_trading import alert_hooks
                alert_hooks.fire("Data quality blocked", f"{symbol} {timeframe}: new entries blocked ({'; '.join(issues[:2])})", "WARN")
            except Exception:
                pass
        return changed

    def status(self, symbol):
        """Worst status over all timeframes of this symbol (OK when unknown)."""
        with self._lock:
            return worst_status(self._status.get(symbol, {}).values())

    def issues(self, symbol, timeframe):
        with self._lock:
            return list(self._issues.get((symbol, timeframe), []))

    def summary(self):
        """{"OK": n, "DEGRADED": n, "BLOCKED": n, "coins": {symbol: worst status}} counted per coin."""
        with self._lock:
            coins = {sym: worst_status(per_tf.values()) for sym, per_tf in self._status.items()}
        out = {OK: 0, DEGRADED: 0, BLOCKED: 0, "coins": coins}
        for s in coins.values():
            out[s] += 1
        return out

    def forget(self, symbol=None):
        """Drop one symbol (or everything when symbol is None)."""
        with self._lock:
            if symbol is None:
                self._status.clear()
                self._issues.clear()
            else:
                self._status.pop(symbol, None)
                for key in [k for k in self._issues if k[0] == symbol]:
                    self._issues.pop(key, None)


BOARD = QualityBoard(alert_on_blocked=True)


def entries_allowed(symbol, board=None):
    """False when the symbol's worst data-quality status is BLOCKED. Only NEW entries are affected."""
    return (board or BOARD).status(symbol) != BLOCKED
