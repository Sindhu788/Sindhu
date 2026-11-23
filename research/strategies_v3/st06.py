"""ST06 - BTC and ETH volatility-targeted allocation (frozen spec docs/strategies_v3/ST06.md).

Allocation rule, not a signal strategy (DECISIONS #4: judged only as an allocation
reference). Weekly: f = min(1, V_target / V_realized) where V_realized is the 30-day
annualized realized volatility of an inverse-volatility (equal-risk) BTC/ETH blend
(DECISIONS #3). f = 0 unless BTC close > SMA(200) (ST1 flag). Rebalance on the closed
Saturday daily candle (= Sunday 00:00 UTC), filled at the next daily open (Sunday).

Output: one "trade" per asset per holding period between rebalances with a non-zero
weight (extra key ``weight`` = f x inverse-vol share of that asset). Sizing stop =
entry - 2 x ATR(14, 1d) at the signal candle (DECISIONS #2). Costs not applied here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind2 import atr_wilder, find_symbol, make_trade, sma

SPEC_ID = "ST06"
GRID = [{"v_target": 0.30}, {"v_target": 0.40}, {"v_target": 0.50}]
TIMEFRAMES = {"signal": "1d", "entry": "1d", "rebalance": "weekly (Sunday 00:00 UTC)"}
UNIVERSE_RULE = "BTC/USDT and ETH/USDT, daily"

VOL_WINDOW = 30
REGIME_SMA = 200
ANNUALIZE = np.sqrt(365.0)
REBALANCE_SIGNAL_WEEKDAY = 5  # Saturday candle closes at Sunday 00:00 UTC


def regime_flag(btc_1d: pd.DataFrame) -> pd.Series:
    """ST1 flag: BTC daily close > SMA(200) on that closed candle."""
    return (btc_1d["close"] > sma(btc_1d["close"], REGIME_SMA)).fillna(False)


def target_weights(btc_1d: pd.DataFrame, eth_1d: pd.DataFrame, v_target: float) -> pd.DataFrame:
    """Per-day (signal candle) weights for BTC and ETH on the common daily index."""
    idx = btc_1d.index.intersection(eth_1d.index)
    cb = btc_1d["close"].reindex(idx)
    ce = eth_1d["close"].reindex(idx)
    rb = np.log(cb).diff()
    re_ = np.log(ce).diff()
    vb = rb.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std()
    ve = re_.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std()
    ib, ie = 1.0 / vb, 1.0 / ve
    wb = ib / (ib + ie)
    we = 1.0 - wb
    cov = rb.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).cov(re_)
    var_blend = wb ** 2 * vb ** 2 + we ** 2 * ve ** 2 + 2.0 * wb * we * cov
    v_real = np.sqrt(var_blend) * ANNUALIZE
    f = np.minimum(1.0, v_target / v_real)
    regime = regime_flag(btc_1d).reindex(idx).fillna(False).astype(bool)
    f = f.where(regime & np.isfinite(f) & (v_real > 0), 0.0).fillna(0.0)
    return pd.DataFrame({"f": f, "w_btc": (f * wb).fillna(0.0), "w_eth": (f * we).fillna(0.0)}, index=idx)


def simulate(frames: dict, params: dict) -> list[dict]:
    btc = find_symbol(frames, "BTC")
    eth = find_symbol(frames, "ETH")
    if btc is None or eth is None:
        return []
    b1d, e1d = frames[btc]["1d"], frames[eth]["1d"]
    w = target_weights(b1d, e1d, float(params["v_target"]))
    idx = w.index
    n = len(idx)
    sig_pos = [p for p in range(n - 1) if idx[p].weekday() == REBALANCE_SIGNAL_WEEKDAY]
    trades: list[dict] = []
    for sym, df, col in ((btc, b1d, "w_btc"), (eth, e1d, "w_eth")):
        atr = atr_wilder(df).reindex(idx).to_numpy()
        opens = df["open"].reindex(idx).to_numpy()
        closes = df["close"].reindex(idx).to_numpy()
        own_pos = df.index.get_indexer(idx)
        for j, p in enumerate(sig_pos):
            weight = float(w[col].iloc[p])
            if weight <= 0.0:
                continue
            q = p + 1
            entry = opens[q]
            if j + 1 < len(sig_pos):
                xq = sig_pos[j + 1] + 1
                exit_price, reason = opens[xq], "rebalance"
            else:
                xq = n - 1
                exit_price, reason = closes[xq], "end_of_data"
            stop = entry - 2.0 * atr[p] if np.isfinite(atr[p]) else np.nan
            t = make_trade(sym, df.index, own_pos[q], own_pos[xq], entry, exit_price, stop, reason,
                           weight=min(1.0, max(0.0, weight)))
            trades.append(t)
    trades.sort(key=lambda t: (t["entry_time"], t["symbol"]))
    return trades
