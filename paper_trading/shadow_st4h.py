"""Prompt 3 Part A5: ST-PB4H and ST-BR4H live in SHADOW mode. PAPER ONLY and never a wallet trade: a signal on the last CLOSED 4h candle
is written to the wallet journal as event 'shadow' (reason code SHADOW_ST4H) with its levels and gate inputs. Nothing else.

Light on purpose (Render free tier): `tick()` handles ONE allowlist coin per call and each coin at most once per closed 4h candle.
Rules and parameters: research/p3/rules.py (first grid point of each strategy, frozen in docs/STRATEGY_PREREG_ST_PB4H_ST_BR4H.md)."""
import time

H4_S, DAY_S = 14_400, 86_400
STRATEGIES = {"ST-PB4H": "Trend pullback 4h (net 1:2)", "ST-BR4H": "Breakout and retest 4h (net 1:2)"}
_done = {}          # symbol -> open time (s) of the last 4h candle already evaluated
_cursor = [0]
last = {"at": None, "symbol": None, "signals": 0, "error": None}


def _closed(df, bar_s, now):
    import pandas as pd
    t = pd.DatetimeIndex(df.index).as_unit("s").asi8
    return df[t + bar_s <= now], t[t + bar_s <= now]


def daily_bias(closes):
    """close > EMA50(1d) and EMA20(1d) > EMA50(1d) on the last closed daily candle. None = not enough data."""
    from research.p3 import rules as R
    import numpy as np
    c = np.asarray(closes, dtype=float)
    e20, e50 = R.ema(c, 20), R.ema(c, 50)
    if len(c) < 50 or np.isnan(e50[-1]):
        return None
    return bool(c[-1] > e50[-1] and e20[-1] > e50[-1])


def evaluate(o, h, l, c, v):
    """{strategy_id: (reference_low, atr)} for signals whose signal bar is the LAST bar of the arrays (the last closed 4h candle)."""
    from research.p3 import rules as R
    n, out = len(c), {}
    for sid, sig in (("ST-PB4H", R.pb_signals(o, h, l, c, **R.PB_GRID[0])), ("ST-BR4H", R.br_signals(o, h, l, c, v, **R.BR_GRID[0]))):
        hit = [s for s in sig if s[0] == n - 1]
        if hit:
            out[sid] = (hit[-1][1], hit[-1][2])
    return out


def check_symbol(exchange, symbol, now=None):
    """Evaluate one coin; journal each shadow signal. Returns the list of journaled strategy ids."""
    from data_engine.resample import get_ohlcv
    from paper_trading import p1_gates, wallet
    from research.p3 import rules as R
    now = int(time.time() if now is None else now)
    if _done.get(symbol) == (now // H4_S) * H4_S - H4_S:      # the last closed 4h candle was already evaluated: no download at all
        return []
    df4 = get_ohlcv(exchange, symbol, interval="4h", start_ms=(now - 60 * DAY_S) * 1000, end_ms=now * 1000)
    if df4 is None or len(df4) < 60:
        return []
    df4, t4 = _closed(df4, H4_S, now)
    if len(df4) < 60 or _done.get(symbol) == int(t4[-1]):
        return []
    _done[symbol] = int(t4[-1])
    o, h, l, c, v = (df4[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close", "volume"))
    found = evaluate(o, h, l, c, v)
    try:                                              # Prompt 4: the owner switched this strategy off on the Results page -> no shadow rows either
        from paper_trading import strategy_switch
        found = {k: x for k, x in found.items() if not strategy_switch.is_off(k)}
    except Exception:
        pass
    if not found:
        return []
    d1 = get_ohlcv(exchange, symbol, interval="1d", start_ms=(now - 130 * DAY_S) * 1000, end_ms=now * 1000)
    bias = None
    if d1 is not None and len(d1):
        d1, _ = _closed(d1, DAY_S, now)
        bias = daily_bias(d1["close"].to_numpy(dtype=float))
    ok_regime, code, why, inputs = p1_gates.check_regime(exchange, symbol, None)
    out = []
    for sid, (ref_low, a) in found.items():
        entry = float(c[-1])                         # reference only: the rule fills at the next 4h open
        lv = R.levels(entry, ref_low, a)
        if lv is None:
            verdict = "skipped: stop wider than 2.5 x ATR"
        elif bias is not True:
            verdict = "skipped: daily bias not up" if bias is False else "skipped: daily bias unknown (not enough daily candles)"
        elif not ok_regime:
            verdict = f"skipped: regime gate {code}"
        else:
            verdict = "valid shadow signal"
        pos = {"strategy_id": sid, "strategy_name": STRATEGIES[sid], "symbol": symbol, "timeframe": "4h", "direction": "long",
               "stop_loss": lv[0] if lv else None, "take_profit": lv[1] if lv else None}
        gates = {"p1_code": "SHADOW_ST4H", "verdict": verdict, "daily_bias": bias, "regime_ok": ok_regime, "regime_code": code,
                 "atr_4h": a, "reference_low": ref_low, "candle_open_utc": int(t4[-1]), "net_rr": round(R.net_rr(entry, *lv), 3) if lv else None,
                 "at": p1_gates.utc_pkt(now)}
        wallet._journal("shadow", f"SHADOW_ST4H: {sid} {symbol} 4h - {verdict} (shadow only, no wallet trade)", research=pos, price=entry,
                        gates=gates, sources={"module": "paper_trading.shadow_st4h", "prereg": "docs/STRATEGY_PREREG_ST_PB4H_ST_BR4H.md"})
        out.append(sid)
    return out


def tick(exchange=None, now=None):
    """Called from the ops-watch loop. One coin per call; never raises; never opens a trade."""
    try:
        from paper_trading import config_v4
        coins = list(config_v4.get("main_wallet_coin_allowlist"))
        if not coins:
            return
        if exchange is None:
            from paper_trading import engine
            exchange = engine._default_exchange()
        sym = coins[_cursor[0] % len(coins)]
        _cursor[0] += 1
        got = check_symbol(exchange, sym, now)
        last.update(at=int(time.time() if now is None else now), symbol=sym, signals=last["signals"] + len(got), error=None)
    except Exception as e:                           # shadow logging must never disturb the engine
        last["error"] = str(e)[:200]
