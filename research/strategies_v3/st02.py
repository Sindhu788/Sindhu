"""ST02 - Cross-sectional momentum, weekly rebalance (frozen spec docs/strategies_v3/ST02.md).

Every Sunday 00:00 UTC, on the closed daily candle (the Saturday candle, which
closes at Sunday 00:00), rank coins by total return over ``lookback`` days and
hold the top K. Orders fill at the next bar open (the Sunday daily open).
Positions that leave the top K are sold at that rebalance; everything is sold
(cash) when BTC is not above its 200-day average (ST01 flag ``btc_above_200d``).
No stop: the trade's ``stop_price`` is the sizing stop of DECISIONS #2,
entry - 2 x ATR(14, 1d) at the signal candle. Wallet caps (15 %, max 4
positions, 1 % risk) are applied by the wallet/validation layer (DECISIONS #1).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ._ind import atr, make_trade, tf_delta
from .st01 import btc_above_200d

SPEC_ID = "ST02"
GRID = [{"lookback": lb, "K": k} for lb in (30, 60, 90) for k in (4, 5)]
TIMEFRAMES = {"entry": "1d", "regime": "1d"}
UNIVERSE_RULE = ("The eligible 50 (daily data): the project's 50-coin dataset restricted to coins "
                 "with at least 365 days of history at the test start; stablecoins and leveraged "
                 "tokens excluded.")
SIZING_ATR_MULT = 2.0
ATR_N = 14
SATURDAY = 5


def find_btc(frames: dict) -> str:
    for sym in frames:
        norm = sym.upper().replace("/", "").replace("-", "").replace("_", "")
        if norm in ("BTCUSDT", "BTC"):
            return sym
    raise ValueError("ST02 needs BTC daily data in frames for the btc_above_200d flag")


def simulate(frames: dict, params: dict) -> list:
    lookback = int(params["lookback"])
    K = int(params["K"])
    tf = TIMEFRAMES["entry"]
    day = tf_delta(tf)

    data = {}
    for sym in sorted(frames):
        df = frames[sym][tf]
        if len(df) == 0:
            continue
        data[sym] = {
            "idx": df.index,
            "open": df["open"].to_numpy(float),
            "close": df["close"].to_numpy(float),
            "atr": atr(df, ATR_N),
            "pos": {t: i for i, t in enumerate(df.index)},
        }
    btc = find_btc(frames)
    flag = btc_above_200d(frames[btc][tf])

    all_days = sorted(set().union(*[set(d["idx"]) for d in data.values()])) if data else []
    signal_days = [t for t in all_days if t.day_of_week == SATURDAY]

    held = {}  # sym -> open trade state
    trades = []

    def exit_at(sym, fill_time, reason):
        d = data[sym]
        st = held.pop(sym)
        i = int(d["idx"].searchsorted(fill_time, side="left"))
        if i < len(d["idx"]):
            j, price = i, d["open"][i]
        else:  # no bar at or after the fill time: data ended
            j, price, reason = len(d["idx"]) - 1, d["close"][-1], "end_of_data"
        trades.append(make_trade(sym, d["idx"], st["entry_i"], j, st["entry_price"],
                                 price, st["stop_price"], reason))

    for s in signal_days:
        fill = s + day
        regime_on = bool(flag.get(s, False))
        target = []
        if regime_on:
            ranked = []
            for sym, d in data.items():
                i = d["pos"].get(s)
                if i is None or i < lookback or (fill not in d["pos"]):
                    continue
                past = d["close"][i - lookback]
                if not past > 0:
                    continue
                ranked.append((-(d["close"][i] / past - 1.0), sym))
            ranked.sort()
            target = [sym for _, sym in ranked[:K]]
        for sym in sorted(held):
            if sym not in target:
                exit_at(sym, fill, "rebalance" if regime_on else "regime_off")
        for sym in target:
            if sym in held:
                continue
            d = data[sym]
            i_sig = d["pos"][s]
            j = d["pos"][fill]
            price = d["open"][j]
            held[sym] = {"entry_i": j, "entry_price": price,
                         "stop_price": price - SIZING_ATR_MULT * d["atr"][i_sig]}

    for sym in sorted(held):
        d = data[sym]
        st = held[sym]
        j = len(d["idx"]) - 1
        trades.append(make_trade(sym, d["idx"], st["entry_i"], j, st["entry_price"],
                                 d["close"][j], st["stop_price"], "end_of_data"))
    held.clear()
    trades.sort(key=lambda t: (t["entry_time"], t["symbol"]))
    return trades
