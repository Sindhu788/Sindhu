"""Prompt 1 (16 Nov 2026) "loss-stopping fixes" for MAIN_WALLET. PAPER ONLY. Every rule here can only REFUSE a new entry (or send it to shadow
mode); none can open a trade, loosen a gate, or touch stops/targets of open positions. All thresholds live in config/sindhu_v4.json and are
validated by paper_trading/config_v4.py (a looser value than the default is rejected, the default is used).

F1  strategy eligibility  only validation classes in `main_wallet_allowed_validation_classes` (default ROBUST, FRAGILE) may open a wallet
                          position. Every other class goes to SHADOW: the signal is journaled with its full reason, no trade is opened.
F2  regime gate           no new LONG while the coin's or BTC's market_state label is trending_down / volatile, or BTC is below its 200-day
                          simple average (existing labelling code, paper_trading/market_state.py; no new indicator).
F3  net RR / min target   target distance >= max(1.0 %, 4 x round-trip cost, 1.5 x ATR14 % on the signal timeframe) AND
                          net RR = (target - cost) / (stop + cost) >= 2.0. Levels are never stretched, only rejected.
F4  coin allowlist        fixed list in config (liquidity rule, never P&L): see docs/PROMPT1_COIN_UNIVERSE.md.
F5  timeframes            only `main_wallet_allowed_timeframes` (default 4h, 1d); 1m/5m/15m/1h strategies are shadow-only for the wallet.
F6  wallet auto-pause     after >= 20 closed trades in the current epoch (and since the last owner acknowledgement), wallet profit factor
                          < 0.9 -> the WHOLE wallet is paused until the owner acknowledges (POST /api/wallet/resume).
F7  idle state            one word that says why the wallet is not trading (see idle_state()).

Reason codes (the first token of every journal reason): SHADOW_VALIDATION_CLASS, SHADOW_TIMEFRAME, SHADOW_COIN, REGIME_DOWN, REGIME_VOLATILE,
BTC_BELOW_200D, REGIME_DATA_MISSING, REJECT_MIN_TARGET, REJECT_RR_NET, WALLET_PAUSED.
Time is always shown as UTC and PKT (UTC+5) together.
"""
import json
import time
from datetime import datetime, timedelta, timezone

ENABLED = True            # tests that exercise the old wallet rules switch this off (conftest); nothing in production code sets it False

SHADOW_CODES = ("SHADOW_VALIDATION_CLASS", "SHADOW_TIMEFRAME", "SHADOW_COIN")
BAD_STATES = {"trending_down": "REGIME_DOWN", "volatile": "REGIME_VOLATILE"}
PKT = timezone(timedelta(hours=5))
_BTC_TTL_STATE_S = 120.0
_BTC_TTL_MA_S = 3600.0
_FAIL_RETRY_S = 300.0                 # after a failed read, wait 5 minutes before trying the network again
_BTC_STALE_OK_S = 48 * 3600.0         # a failed refresh may reuse the last good 200-day reading for at most 48 h, then the gate fails closed
_cache = {}


def _cfg(key):
    from paper_trading import config_v4
    return config_v4.get(key)


def utc_pkt(ts=None):
    """'2026-11-16 12:00 UTC (17:00 PKT)'."""
    d = datetime.fromtimestamp(time.time() if ts is None else float(ts), timezone.utc)
    return f"{d:%Y-%m-%d %H:%M} UTC ({d.astimezone(PKT):%H:%M} PKT)"


def _index_ms(index):
    """Milliseconds since the epoch of a (UTC) DatetimeIndex, whatever its stored resolution (ns / us / ms)."""
    import pandas as pd
    idx = pd.DatetimeIndex(index)
    if idx.tz is None:
        idx = idx.tz_localize("UTC")
    return ((idx - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(milliseconds=1)).to_numpy()


def norm_symbol(sym):
    s = str(sym or "").upper().replace("-", "/").replace("_", "/")
    if "/" not in s and s.endswith("USDT") and len(s) > 4:
        s = s[:-4] + "/USDT"
    return s


# ------------------------------------------------------------------ F1 / F4 / F5 (shadow)
def check_validation_class(cls):
    allowed = list(_cfg("main_wallet_allowed_validation_classes"))
    if cls in allowed:
        return True, None, None
    return False, "SHADOW_VALIDATION_CLASS", (
        f"SHADOW_VALIDATION_CLASS: strategy validation class is {cls or 'NOT VALIDATED'}; MAIN_WALLET only trades {'/'.join(allowed) or 'nothing'} "
        f"(signal logged, no wallet trade)")


def check_timeframe(tf):
    allowed = list(_cfg("main_wallet_allowed_timeframes"))
    if str(tf) in allowed:
        return True, None, None
    return False, "SHADOW_TIMEFRAME", (
        f"SHADOW_TIMEFRAME: {tf} strategies are research-only; MAIN_WALLET only trades {'/'.join(allowed) or 'nothing'} (signal logged, no wallet trade)")


def check_coin(symbol):
    allowed = [norm_symbol(x) for x in _cfg("main_wallet_coin_allowlist")]
    if norm_symbol(symbol) in allowed:
        return True, None, None
    return False, "SHADOW_COIN", f"SHADOW_COIN: {symbol} is not on the MAIN_WALLET liquidity allowlist (signal logged, no wallet trade)"


# ------------------------------------------------------------------ F2 regime
def btc_state(exchange, now=None):
    """BTC's market_state label from the existing classifier (15m EMA8/21 rules), cached 2 minutes. None = unknown."""
    now = time.time() if now is None else now
    hit = _cache.get(("state", exchange))
    if hit and now - hit[0] < _BTC_TTL_STATE_S:
        return hit[1]
    failed = _cache.get(("state_fail", exchange))
    if failed and now - failed < _FAIL_RETRY_S:
        return hit[1] if hit and now - hit[0] < 900 else None
    try:
        from paper_trading import market_state
        snap = market_state.classify(exchange, "BTC/USDT")
        val = snap["market_state"] if snap else None
    except Exception:
        val = None
    if val is not None:
        _cache[("state", exchange)] = (now, val)
        return val
    _cache[("state_fail", exchange)] = now
    return hit[1] if hit and now - hit[0] < 900 else None


def btc_vs_ma(exchange, now=None):
    """(last_closed_close, simple_MA) of BTC's DAILY closes over `p1_btc_ma_days` days, cached 1 h. None = unknown (gate then fails CLOSED
    once the last good reading is older than 48 h)."""
    now = time.time() if now is None else now
    n = int(_cfg("p1_btc_ma_days"))
    hit = _cache.get(("ma", exchange, n))
    if hit and now - hit[0] < _BTC_TTL_MA_S:
        return hit[1]
    failed = _cache.get(("ma_fail", exchange, n))
    if failed and now - failed < _FAIL_RETRY_S:                    # a failed read is not retried on every offer (no repeated downloads)
        return hit[1] if hit and now - hit[0] < _BTC_STALE_OK_S else None
    val = None
    try:
        from data_engine.resample import get_ohlcv
        end_ms = int(now * 1000)
        df = get_ohlcv(exchange, "BTC/USDT", interval="1d", start_ms=end_ms - (n + 10) * 86_400_000, end_ms=end_ms)
        if df is not None and len(df):
            closed = df[_index_ms(df.index) + 86_400_000 <= end_ms]      # drop today's unfinished candle
            if len(closed) >= n:
                c = closed["close"].astype(float)
                val = (float(c.iloc[-1]), float(c.iloc[-n:].mean()))
    except Exception:
        val = None
    if val is not None:
        _cache[("ma", exchange, n)] = (now, val)
        try:                                                        # one evidence line per hourly refresh (Render log)
            from data_engine.logging_setup import log
            log(f"[p1-regime] BTC close {val[0]:.0f} vs {n}-day average {val[1]:.0f}: {'ABOVE (longs allowed by this rule)' if val[0] >= val[1] else 'BELOW (no new long)'}")
        except Exception:
            pass
        return val
    _cache[("ma_fail", exchange, n)] = now
    return hit[1] if hit and now - hit[0] < _BTC_STALE_OK_S else None


def check_regime(exchange, symbol, coin_state, now=None):
    """Long entries only. Returns (ok, code, reason, inputs)."""
    now = time.time() if now is None else now
    inputs = {"coin_state": coin_state}
    code = BAD_STATES.get(coin_state)
    if code:
        return False, code, f"{code}: {symbol} market_state is {coin_state}; no new long (wallet stays in cash)", inputs
    b = btc_state(exchange, now)
    inputs["btc_state"] = b
    code = BAD_STATES.get(b)
    if code:
        return False, code, f"{code}: BTC market_state is {b}; no new long (wallet stays in cash)", inputs
    ma = btc_vs_ma(exchange, now)
    if ma is None:
        inputs["btc_200d"] = None
        return False, "REGIME_DATA_MISSING", "REGIME_DATA_MISSING: BTC 200-day average could not be read; no new long (fails closed)", inputs
    inputs["btc_close"], inputs["btc_ma"] = round(ma[0], 2), round(ma[1], 2)
    if ma[0] < ma[1]:
        return False, "BTC_BELOW_200D", (f"BTC_BELOW_200D: BTC {ma[0]:.0f} is below its {int(_cfg('p1_btc_ma_days'))}-day average {ma[1]:.0f}; "
                                        f"no new long (wallet stays in cash)"), inputs
    return True, None, None, inputs


# ------------------------------------------------------------------ F3 net RR and minimum target
def atr_pct(pos, now=None):
    """ATR(14) of the signal timeframe as a percent of the entry price: from the position/signal when it carries one, else from the
    candles of that timeframe. None = unknown (the gate then rejects: fails closed)."""
    try:
        v = pos.get("atr_signal_tf_pct")
        if v:
            return float(v)
        from backtest_engine import concepts
        from data_engine.resample import get_ohlcv
        tf = str(pos.get("timeframe") or "")
        sec = {"1m": 60, "5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "2h": 7200, "4h": 14400, "1d": 86400}.get(tf)
        if not sec:
            return None
        end_ms = int((time.time() if now is None else now) * 1000)
        df = get_ohlcv(pos.get("exchange"), pos.get("symbol"), interval=tf, start_ms=end_ms - 60 * sec * 1000, end_ms=end_ms)
        if df is None or len(df) < 20:
            return None
        df = df[_index_ms(df.index) + sec * 1000 <= end_ms]
        a = concepts.atr(df, 14).iloc[-1]
        px = float(pos.get("entry_price") or df["close"].iloc[-1])
        return float(a) / px * 100.0 if a == a and px > 0 else None
    except Exception:
        return None


def check_rr(pos, fee_pct, slip_pct, atr_pct_value):
    """Returns (ok, code, reason, inputs). Pure given its arguments. All distances in percent of the entry price."""
    entry = float(pos.get("entry_price") or 0)
    stop = pos.get("stop_loss")
    tp = pos.get("take_profit")
    cost = 2.0 * (float(fee_pct) + float(slip_pct))                           # round trip: fee + slippage on both sides = 0.30 %
    inputs = {"round_trip_cost_pct": round(cost, 4)}
    if entry <= 0 or not stop or not tp:
        return False, "REJECT_MIN_TARGET", "REJECT_MIN_TARGET: signal has no complete stop/target levels", inputs
    target_pct = (float(tp) - entry) / entry * 100.0
    stop_pct = (entry - float(stop)) / entry * 100.0
    inputs.update(target_pct=round(target_pct, 4), stop_pct=round(stop_pct, 4), atr14_pct=None if atr_pct_value is None else round(atr_pct_value, 4))
    if atr_pct_value is None:
        return False, "REJECT_MIN_TARGET", "REJECT_MIN_TARGET: ATR(14) on the signal timeframe is unknown (fails closed)", inputs
    need = max(float(_cfg("p1_min_target_pct")), float(_cfg("p1_min_target_cost_mult")) * cost,
               float(_cfg("p1_min_target_atr_mult")) * float(atr_pct_value))
    inputs["min_target_pct"] = round(need, 4)
    if target_pct < need:
        return False, "REJECT_MIN_TARGET", (f"REJECT_MIN_TARGET: target {target_pct:.3f}% is below the minimum {need:.3f}% "
                                            f"(max of {_cfg('p1_min_target_pct')}%, {_cfg('p1_min_target_cost_mult')} x cost {cost:.2f}%, "
                                            f"{_cfg('p1_min_target_atr_mult')} x ATR {atr_pct_value:.3f}%)"), inputs
    if stop_pct <= 0:
        return False, "REJECT_RR_NET", "REJECT_RR_NET: stop is not below the entry", inputs
    net_rr = (target_pct - cost) / (stop_pct + cost)
    inputs["net_rr"] = round(net_rr, 4)
    if net_rr < float(_cfg("p1_min_net_rr")):
        return False, "REJECT_RR_NET", (f"REJECT_RR_NET: net RR {net_rr:.2f} < {_cfg('p1_min_net_rr')} "
                                        f"(target {target_pct:.3f}% - cost {cost:.2f}%) / (stop {stop_pct:.3f}% + cost {cost:.2f}%)"), inputs
    return True, None, None, inputs


# ------------------------------------------------------------------ F6 wallet-level profit factor
def profit_factor(pnls):
    gain = sum(p for p in pnls if p > 0)
    loss = -sum(p for p in pnls if p <= 0)
    if loss <= 0:
        return float("inf") if gain > 0 else None
    return gain / loss


def wallet_pause_decision(pnls):
    """pnls = realised P&L of the wallet's closed trades in the CURRENT window (epoch, after the last owner acknowledgement), oldest first.
    Returns (pause?, pf, n, why)."""
    n = len(pnls)
    min_n = int(_cfg("p1_wallet_pause_min_trades"))
    thr = float(_cfg("p1_wallet_pause_pf_below"))
    if n < min_n:
        return False, profit_factor(pnls), n, f"only {n} of {min_n} trades"
    pf = profit_factor(pnls)
    if pf is not None and round(pf, 9) < thr:                       # 9 decimals: float sums must not push an exact 0.9 below 0.9
        return True, pf, n, f"wallet profit factor {pf:.2f} < {thr} after {n} closed trades"
    return False, pf, n, "profit factor ok"
