"""Master plan V4 R1/R2: daily portfolio engine for the five pre-registered strategies (docs/strategies_v4/PREREG.md).

Protocol (R2), fixed in PREREG.md before any backtest:
- data: native Binance spot daily candles in D:/sindhu_data/daily (2018-01-01 ..), partial candles dropped. Rows at or after the
  lockbox start (2026-07-08 00:00 UTC, data_platform/lockbox_v3) are filtered out INSIDE the parquet reader (pyarrow filter), so
  lockbox candles are never materialised. lockbox_v3.check_window is called before every load.
- closed candles only: a decision uses data up to the close of day t and executes at the OPEN of day t+1.
- costs per side on traded notional: fee 0.10 % + slippage by liquidity (trailing 30-day median daily quote volume known at close t):
  >= 100 M USDT 0.05 %, 20-100 M 0.10 %, < 20 M 0.20 %. Never lower than 0.05 % slippage.
- long-only spot, no leverage: sells first, then buys capped by cash; a buy below 1 % of equity is skipped.
- a coin whose series ends (delisting / rename) is sold at the close of its last day.
- everything still open at the end of an evaluation is sold at the final close (so every position is a closed trade).
Pure numpy; no network, no database, nothing touches the live engine or MAIN_WALLET."""
import datetime as dt
import json
import math
import os

import numpy as np

from data_platform import lockbox_v3

DAY_MS = 86_400_000
DATA_DIR = os.environ.get("SINDHU_DAILY_DIR", "D:/sindhu_data/daily")
DATA_START = "2018-01-01"
EVAL_START = "2019-01-01"                 # 2018 = warm-up only (200-day average, 90-day momentum, Ichimoku 52+26)
EVAL_END_MS = lockbox_v3.LOCKBOX_START_MS - DAY_MS     # last day used: 2026-07-07 (its candle closes at the lockbox start)
FEE = 0.0010
SLIP_TIERS = ((100e6, 0.0005), (20e6, 0.0010), (0.0, 0.0020))   # (min median quote volume, slippage per side)
MIN_ENTRY_FRACTION = 0.01


def ms(date_str):
    y, m, d = map(int, date_str.split("-"))
    return int(dt.datetime(y, m, d, tzinfo=dt.timezone.utc).timestamp() * 1000)


def day_str(ms_):
    return dt.datetime.fromtimestamp(ms_ / 1000, dt.timezone.utc).strftime("%Y-%m-%d")


def weekday(ms_):                 # Monday = 0 ... Sunday = 6
    return int(((ms_ // DAY_MS) + 3) % 7)


class Panel:
    """Aligned daily arrays [day, coin]; NaN where a coin has no candle."""

    def __init__(self, days, symbols, o, h, l, c, qv):
        self.days, self.symbols, self.o, self.h, self.l, self.c, self.qv = days, list(symbols), o, h, l, c, qv
        has = ~np.isnan(c)
        self.first_idx = np.array([int(np.argmax(has[:, j])) if has[:, j].any() else -1 for j in range(len(symbols))])
        self.last_idx = np.array([int(len(days) - 1 - np.argmax(has[::-1, j])) if has[:, j].any() else -1 for j in range(len(symbols))])

    def idx(self, date_str):
        return int(np.searchsorted(self.days, ms(date_str)))


def universe_symbols(data_dir=DATA_DIR):
    return [s["symbol"] for s in json.load(open(os.path.join(data_dir, "universe_v2.json"), encoding="utf-8"))["symbols"]]


def load_panel(symbols=None, data_dir=DATA_DIR, start=DATA_START, end_ms=EVAL_END_MS):
    """Development-window panel. Refuses (LockboxAccessError) if end_ms reaches the lockbox."""
    lockbox_v3.check_window(ms(start), end_ms + DAY_MS)            # candle of end day closes exactly at LOCKBOX_START -> allowed
    import pyarrow.parquet as pq
    symbols = symbols or universe_symbols(data_dir)
    days = np.arange(ms(start), end_ms + 1, DAY_MS, dtype="int64")
    pos = {int(d): i for i, d in enumerate(days)}
    arrs = [np.full((len(days), len(symbols)), np.nan) for _ in range(5)]
    for j, sym in enumerate(symbols):
        t = pq.read_table(os.path.join(data_dir, f"{sym}_1d.parquet"),
                          filters=[("open_time", "<", int(lockbox_v3.LOCKBOX_START_MS))]).to_pydict()
        for k in range(len(t["open_time"])):
            ot = int(t["open_time"][k])
            if ot >= lockbox_v3.LOCKBOX_START_MS:                   # belt and braces: never placed even if the filter failed
                raise lockbox_v3.LockboxAccessError("lockbox candle reached the R1 loader")
            if int(t["close_time"][k]) - ot < DAY_MS - 1:
                continue
            i = pos.get(ot)
            if i is None:
                continue
            for a, name in zip(arrs, ("open", "high", "low", "close", "quote_volume")):
                a[i, j] = float(t[name][k])
    return Panel(days, symbols, *arrs)


def data_version(symbols, data_dir=DATA_DIR):
    """D4: hash of the per-file sha256 in manifest_daily.json for the symbols used + the lockbox cut."""
    import hashlib
    m = json.load(open(os.path.join(data_dir, "manifest_daily.json"), encoding="utf-8"))["files"]
    parts = [f"{s}:{m.get(s, {}).get('sha256', 'missing')}" for s in sorted(symbols)] + [f"cut<{lockbox_v3.LOCKBOX_START_MS}"]
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:16]


# ------------------------------------------------------------------ indicators (all causal: row t uses data up to close t)
def sma(x, n):
    out = np.full(x.shape, np.nan)
    if x.shape[0] < n:
        return out
    c = np.nancumsum(np.nan_to_num(x), axis=0)
    cnt = np.cumsum(~np.isnan(x), axis=0)
    s = c[n - 1:] - np.vstack([np.zeros((1,) + x.shape[1:]), c[:-n]])
    k = cnt[n - 1:] - np.vstack([np.zeros((1,) + x.shape[1:]), cnt[:-n]])
    out[n - 1:] = np.where(k == n, s / n, np.nan)
    return out


def rolling_max(x, n):          # max of rows t-n+1..t
    out = np.full(x.shape, np.nan)
    for t in range(n - 1, x.shape[0]):
        w = x[t - n + 1:t + 1]
        out[t] = np.where(np.isnan(w).any(axis=0), np.nan, np.max(w, axis=0))
    return out


def rolling_min(x, n):
    return -rolling_max(-x, n)


def shift(x, k):
    out = np.full(x.shape, np.nan)
    if k < x.shape[0]:
        out[k:] = x[:-k] if k else x
    return out


def vol_ann(c, n=30):
    """Annualised (sqrt 365) sample std (ddof 1) of the last n daily log returns ending at close t."""
    lr = np.vstack([np.full((1, c.shape[1]), np.nan), np.log(c[1:] / c[:-1])])
    out = np.full(c.shape, np.nan)
    for t in range(n, c.shape[0]):
        w = lr[t - n + 1:t + 1]
        ok = ~np.isnan(w).any(axis=0)
        out[t] = np.where(ok, np.nanstd(w, axis=0, ddof=1) * math.sqrt(365), np.nan)
    return out


def median_qv30(qv):
    out = np.full(qv.shape, np.nan)
    for t in range(29, qv.shape[0]):
        out[t] = np.nanmedian(qv[t - 29:t + 1], axis=0) if not np.isnan(qv[t - 29:t + 1]).all() else np.nan
    return out


def slippage(p):
    """[day, coin] slippage per side known at close t (trailing 30-day median quote volume). Unknown -> the worst tier."""
    m = median_qv30(p.qv)
    out = np.full(m.shape, SLIP_TIERS[-1][1])
    for lo, s in reversed(SLIP_TIERS):
        out = np.where(np.nan_to_num(m, nan=-1) >= lo, s, out)
    return out


# ------------------------------------------------------------------ simulator
def simulate(p, targets, mode, eval_start_idx, end_idx=None, cost_mult=1.0, slip=None, reduce=None):
    """targets[t]: weights decided at close t, executed at open t+1. NaN = keep.
    mode "hold": per coin, trade only on entry (current 0, target > 0, size = target) or exit (target 0); otherwise keep units.
    mode "rebalance": every non-NaN target is traded to (used for weekly cross-sectional rebalancing).
    reduce[t] (optional, X1 partial take-profit): fraction of the current units of coin j sold at open t+1 (only when the target
    does not exit the coin that day).
    No trading before eval_start_idx (decisions on day eval_start_idx-1 are the first executed). Returns equity at each close,
    gross exposure, closed positions and costs."""
    T, J = p.c.shape
    end_idx = T - 1 if end_idx is None else end_idx
    slip = slippage(p) if slip is None else slip
    units = np.zeros(J)
    cash = 1.0
    equity = np.full(T, np.nan)
    gross = np.zeros(T)
    costs = 0.0
    open_pos, positions = {}, []
    last_close = np.full(J, np.nan)

    def value_at(prices):
        px = np.where(np.isnan(prices), np.nan_to_num(last_close), prices)
        return cash + float(np.sum(units * px))

    def trade(j, new_units, price, t, cost_rate, eq, kind="open"):
        nonlocal cash, costs
        delta = new_units - units[j]
        if abs(delta) * price <= 1e-15:
            return
        fee = abs(delta) * price * cost_rate
        cash -= delta * price + fee
        costs += fee
        if units[j] == 0 and new_units > 0:
            open_pos[j] = {"coin": p.symbols[j], "j": j, "entry_t": t, "entry_price": float(price), "out": 0.0, "in": 0.0,
                           "entry_equity": eq, "costs": 0.0}
        rec = open_pos.get(j)
        if rec is not None:
            rec["costs"] += fee
            if delta > 0:
                rec["out"] += delta * price + fee
            else:
                rec["in"] += -delta * price - fee
        units[j] = new_units
        if new_units == 0 and rec is not None:
            rec.update(exit_t=t, exit_price=float(price), exit_kind=kind, pnl=rec["in"] - rec["out"])
            rec["ret"] = rec["pnl"] / (rec["out"] or 1.0)
            rec["contribution"] = rec["pnl"] / rec["entry_equity"] if rec["entry_equity"] > 0 else 0.0
            positions.append(rec)
            del open_pos[j]

    pending = None
    pending_reduce = None
    for t in range(end_idx + 1):
        if pending is not None:
            o = p.o[t]
            rate = (FEE + slip[t - 1]) * cost_mult
            eq = value_at(o)
            sells, buys = [], []
            for j in range(J):
                w = pending[j]
                if np.isnan(w) or np.isnan(o[j]):
                    continue
                w = max(0.0, float(w))
                if mode == "hold":
                    if units[j] > 0 and w == 0:
                        sells.append((j, 0.0))
                    elif units[j] == 0 and w > 0:
                        buys.append((j, w))
                else:
                    cur = units[j] * o[j] / eq if eq > 0 else 0.0
                    (sells if w < cur else buys).append((j, w))
            for j, w in sells:
                trade(j, w * eq / o[j], o[j], t, rate[j], eq)
            if pending_reduce is not None:
                for j in np.where(pending_reduce > 0)[0]:
                    if units[j] > 0 and not np.isnan(o[j]) and not (not np.isnan(pending[j]) and pending[j] == 0):
                        trade(j, units[j] * (1 - min(1.0, float(pending_reduce[j]))), o[j], t, rate[j], eq)
            for j, w in buys:
                want = w * eq / o[j] - units[j]
                afford = max(0.0, cash) / (o[j] * (1 + rate[j]))
                add = min(want, afford)
                if add * o[j] < MIN_ENTRY_FRACTION * eq and units[j] == 0:
                    continue
                if add > 0:
                    trade(j, units[j] + add, o[j], t, rate[j], eq)
            pending = None
        for j in np.where(p.last_idx == t)[0]:                       # series ends today -> sell at today's close
            if units[j] > 0 and t < end_idx:
                trade(j, 0.0, p.c[t, j], t, (FEE + slip[t, j]) * cost_mult, value_at(p.c[t]), "close")
        if t == end_idx:                                             # final liquidation at the last close
            eqf = value_at(p.c[t])
            for j in list(open_pos):
                px = p.c[t, j] if not np.isnan(p.c[t, j]) else last_close[j]
                trade(j, 0.0, px, t, (FEE + slip[t, j]) * cost_mult, eqf, "close")
        last_close = np.where(np.isnan(p.c[t]), last_close, p.c[t])
        held = units * np.nan_to_num(last_close)
        equity[t] = cash + float(np.sum(held))
        gross[t] = float(np.sum(held)) / equity[t] if equity[t] > 0 else 0.0
        if t < end_idx and t >= eval_start_idx - 1:
            pending = targets[t].copy()
            pending_reduce = reduce[t] if reduce is not None else None
            ended = p.last_idx <= t
            pending[ended] = np.where(np.isnan(pending[ended]), np.nan, 0.0)
    return {"equity": equity, "gross": gross, "positions": positions, "costs": costs, "end_idx": end_idx}


# ------------------------------------------------------------------ metrics
def series_metrics(equity, gross, a, b):
    """Metrics of the equity curve on day indexes a..b (inclusive), measured from the close before a."""
    base = equity[a - 1] if a > 0 and not np.isnan(equity[a - 1]) else 1.0
    s = np.concatenate([[base], equity[a:b + 1]])
    r = s[1:] / s[:-1] - 1
    sd = float(np.std(r, ddof=1)) if len(r) > 1 else 0.0
    peak = np.maximum.accumulate(s)
    yrs = len(r) / 365.0
    return {"total_return_pct": round((s[-1] / s[0] - 1) * 100, 2),
            "cagr_pct": round(((s[-1] / s[0]) ** (1 / yrs) - 1) * 100, 2) if yrs > 0 and s[-1] > 0 else None,
            "sharpe": round(float(np.mean(r)) / sd * math.sqrt(365), 3) if sd > 0 else 0.0,
            "max_drawdown_pct": round(float(np.min(s / peak - 1)) * 100, 2),
            "exposure_pct": round(float(np.mean(gross[a:b + 1])) * 100, 1), "days": int(len(r))}


def daily_returns(equity, a, b):
    base = equity[a - 1] if a > 0 else 1.0
    s = np.concatenate([[base], equity[a:b + 1]])
    return s[1:] / s[:-1] - 1


def position_stats(positions, a, b):
    pos = [x for x in positions if a <= x["entry_t"] <= b]
    pnl = [x["pnl"] for x in pos]
    w, l = sum(x for x in pnl if x > 0), -sum(x for x in pnl if x < 0)
    pf = (w / l) if l > 0 else (math.inf if w > 0 else None)
    days = b - a + 1
    return {"trades": len(pos), "profit_factor": (round(pf, 3) if pf is not None and math.isfinite(pf) else pf),
            "win_rate_pct": round(100 * sum(1 for x in pnl if x > 0) / len(pos), 1) if pos else None,
            "trades_per_day": round(len(pos) / days, 4) if days else None,
            "avg_hold_days": round(float(np.mean([x["exit_t"] - x["entry_t"] for x in pos])), 1) if pos else None,
            "coins": len({x["coin"] for x in pos}),
            "costs_share_of_gross_pnl_pct": (round(100 * sum(x["costs"] for x in pos) / max(1e-12, sum(abs(x["pnl"] + x["costs"]) for x in pos)), 1)
                                             if pos else None)}
