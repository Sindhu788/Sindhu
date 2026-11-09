"""Master plan V4 X2-X6: extra MAIN_WALLET entry rules. STRICTER ONLY: each rule can refuse a new entry or make it smaller, never larger,
and never touches stops/targets/exits of open positions. Every check is fail-soft: missing or broken data -> the rule does nothing
(the existing gates still apply in full).

X2 cooldown      after a stop-loss exit in a coin, no new wallet entry in that coin for 6 x the timeframe (1h -> 6 h, 1d -> 24 h,
                 15m -> 1.5 h), at least 1 h and at most 24 h. The longer of the closed and the new position's timeframe counts.
X3 news blackout already built as V3 X06 (paper_trading/event_calendar.py, owner list <DATA_DIR>/macro_events.json, window 30 min before
                 to 120 min after each event). The engine checks it before a research position opens; the wallet checks it again
                 (defence in depth, independent of the research-side event_window_mode setting).
X4 coin filter   (a) when the exchange ticker batch of this scan is known: the coin must be in the top 20 by 24 h quote volume (stable
                 coins / leveraged tokens / non-crypto excluded from the ranking); (b) +40 % or more in 24 h with under $20 M 24 h
                 volume = pump on thin volume -> blocked. Unknown data -> allowed. History length is not checked (no cheap source on
                 Cloud's in-memory candles) -> documented as not covered.
X5 decay         learning_wiring.run_decay_checks reports DECAY_WARNING -> wallet risk for that strategy x 0.5. Still warning after
                 DECAY_PAUSE_CHECKS checks in a row, or recent profit factor fell another 20 % below the first warning -> paused for the
                 wallet (wallet.paused(), the same list as A12) + owner alert. Never un-paused automatically (owner: wallet.unpause).
X6 weekend/thin  Saturday/Sunday UTC, or the coin's 1-minute dollar volume below X6_MIN_LIQ_1M_USD -> size x 0.5 (once, not stacked).
"""
import re
import time
from datetime import datetime, timezone

# ---- fixed rule constants (not owner settings: MAIN_WALLET DEFAULTS stay exactly as they were)
X2_COOLDOWN_MULT = 6
X2_MIN_S = 3600
X2_MAX_S = 24 * 3600
X4_TOP_N = 20
X4_MIN_RANKED = 20                 # rank only when the ticker batch has at least this many coins (else unknown -> allow)
X4_PUMP_PCT = 40.0
X4_THIN_24H_USD = 20_000_000.0
X5_FACTOR = 0.5
DECAY_PAUSE_CHECKS = 3
DECAY_WORSE_FRACTION = 0.8
X6_FACTOR = 0.5
X6_MIN_LIQ_1M_USD = 5_000.0

_TF_S = {"1m": 60, "3m": 180, "5m": 300, "15m": 900, "30m": 1800, "1h": 3600, "2h": 7200, "4h": 14400, "6h": 21600, "8h": 28800,
         "12h": 43200, "1d": 86400, "3d": 259200, "1w": 604800}


def _c(key):
    """Master plan V4 D5: value from config/sindhu_v4.json (validated, stricter-only for risk values); the constants above are the
    defaults and are used whenever the file is missing or invalid."""
    try:
        from paper_trading import config_v4
        return config_v4.get(key)
    except Exception:
        return _DEFAULTS[key]


_DEFAULTS = {"x2_cooldown_mult": X2_COOLDOWN_MULT, "x2_cooldown_min_s": X2_MIN_S, "x2_cooldown_max_s": X2_MAX_S, "x4_top_n": X4_TOP_N,
             "x4_pump_pct": X4_PUMP_PCT, "x4_thin_24h_usd": X4_THIN_24H_USD, "x5_risk_factor": X5_FACTOR,
             "x5_pause_checks": DECAY_PAUSE_CHECKS, "x5_worse_fraction": DECAY_WORSE_FRACTION, "x6_size_factor": X6_FACTOR,
             "x6_min_liq_1m_usd": X6_MIN_LIQ_1M_USD}


# ---------------------------------------------------------------- X2
def cooldown_s(timeframe):
    tf = _TF_S.get(str(timeframe or "").strip())
    if not tf:
        return _c("x2_cooldown_mult") * 3600                         # unknown timeframe: treat as 1h -> 6 h
    return int(min(_c("x2_cooldown_max_s"), max(_c("x2_cooldown_min_s"), _c("x2_cooldown_mult") * tf)))


def is_stop_exit(reason):
    r = str(reason or "").lower()
    return "stop_loss" in r or r in ("stop", "sl", "trailing_stop", "stop_hit")


def x2_check(closed_rows, symbol, timeframe, now):
    """closed_rows: wallet_positions rows (symbol, timeframe, close_reason, closed_at). -> (ok, reason)."""
    for r in closed_rows:
        try:
            if r.get("symbol") != symbol or not is_stop_exit(r.get("close_reason")) or not r.get("closed_at"):
                continue
            wait = max(cooldown_s(r.get("timeframe")), cooldown_s(timeframe))
            age = now - datetime.fromisoformat(str(r["closed_at"])).timestamp()
            if 0 <= age < wait:
                left = int((wait - age) // 60) + 1
                return False, (f"x2_cooldown: {symbol} hit its stop-loss {int(age // 60)} min ago; no new wallet entry for "
                               f"{wait // 3600 if wait % 3600 == 0 else round(wait / 3600, 1)} h ({left} min left)")
        except Exception:
            continue
    return True, ""


# ---------------------------------------------------------------- X3 (wallet-side re-check of the V3 X06 window)
def x3_check(now):
    try:
        from paper_trading import event_calendar
        in_win, name = event_calendar.check(now=now)
        if in_win:
            return False, f"x3_news_blackout: {name} (no new entries 30 min before to 120 min after)"
    except Exception:
        pass
    return True, ""


# ---------------------------------------------------------------- X4
_tickers = {}                     # symbol -> {"change_pct", "volume_24h"} from the latest wallet.refresh_marks() batch
_tickers_at = [0.0]
_TICKERS_MAX_AGE_S = 15 * 60
_STABLE_RE = re.compile(r"^(USD.*|.*USD|DAI|EUR.*|TRY|BRL|GBP|PAXG|XAUT|BUSD|FDUSD|TUSD|USDC|USDT|PYUSD|USDE|USDD)$")


def remember_tickers(rows, now=None):
    """rows: {symbol: {"price", "change_pct", "volume"}} (the exchange ticker batch). Never raises."""
    try:
        out = {}
        for sym, row in (rows or {}).items():
            if not isinstance(row, dict):
                continue
            out[sym] = {"change_pct": row.get("change_pct"), "volume_24h": row.get("volume")}
        if out:
            _tickers.clear()
            _tickers.update(out)
            _tickers_at[0] = time.time() if now is None else now
    except Exception:
        pass


def _base(symbol):
    s = str(symbol).upper()
    return s.split("/")[0] if "/" in s else (s[:-4] if s.endswith("USDT") else s)


def _rank_ok(symbol):
    """True/False when the top-20 ranking is known for this scan, None when unknown."""
    if not _tickers or time.time() - _tickers_at[0] > _TICKERS_MAX_AGE_S:
        return None
    ranked = []
    for sym, t in _tickers.items():
        b = _base(sym)
        if _STABLE_RE.match(b) or re.search(r"(UP|DOWN|BULL|BEAR|[0-9]+[LS])$", b):
            continue
        try:
            v = float(t.get("volume_24h") or 0)
        except (TypeError, ValueError):
            continue
        if v > 0:
            ranked.append((v, sym))
    if len(ranked) < X4_MIN_RANKED:
        return None
    ranked.sort(reverse=True)
    top = {s for _v, s in ranked[:_c("x4_top_n")]}
    key = symbol if symbol in _tickers else str(symbol).replace("/", "")
    if key not in _tickers:
        return None
    return key in top


def x4_check(symbol):
    try:
        key = symbol if symbol in _tickers else str(symbol).replace("/", "")
        t = _tickers.get(key) if time.time() - _tickers_at[0] <= _TICKERS_MAX_AGE_S else None
        if t:
            try:
                ch, vol = float(t.get("change_pct")), float(t.get("volume_24h"))
                if ch >= _c("x4_pump_pct") and vol < _c("x4_thin_24h_usd"):
                    return False, (f"x4_coin_filter: {symbol} is up {ch:.0f}% in 24 h on thin volume (${vol / 1e6:.1f} M < "
                                   f"${_c('x4_thin_24h_usd') / 1e6:.0f} M): pump guard")
            except (TypeError, ValueError):
                pass
        ok = _rank_ok(symbol)
        if ok is False:
            return False, f"x4_coin_filter: {symbol} is not in the top {_c('x4_top_n')} coins by 24 h volume right now"
    except Exception:
        pass
    return True, ""


# ---------------------------------------------------------------- X5 (state lives in wallet_state "decay_state")
def x5_factor(decay_state, strategy_id):
    st = (decay_state or {}).get(str(strategy_id or ""))
    return _c("x5_risk_factor") if st and st.get("status") == "DECAY_WARNING" else 1.0


def x5_update(decay_state, strategy_id, res):
    """Pure: new state for one strategy after one decay check -> (state, action) with action None | 'halve' | 'pause'."""
    sid = str(strategy_id)
    st = dict((decay_state or {}).get(sid) or {})
    status = (res or {}).get("status")
    if status != "DECAY_WARNING":
        if status == "OK":
            st.update(status="OK", warn_checks=0, first_recent_pf=None)
        return st, None
    first = st.get("status") != "DECAY_WARNING"
    st["warn_checks"] = (0 if first else int(st.get("warn_checks") or 0)) + 1
    try:
        rpf = float(res.get("recent_pf"))
    except (TypeError, ValueError):
        rpf = None
    if first:
        st["first_recent_pf"] = rpf
    st["status"] = "DECAY_WARNING"
    st["recent_pf"] = rpf
    worse = (not first and rpf is not None and st.get("first_recent_pf") not in (None, 0)
             and rpf == rpf and rpf < _c("x5_worse_fraction") * float(st["first_recent_pf"]))
    if st["warn_checks"] >= _c("x5_pause_checks") or worse:
        return st, "pause"
    return st, ("halve" if first else None)


# ---------------------------------------------------------------- X6
def is_weekend(ts):
    return datetime.fromtimestamp(ts, timezone.utc).weekday() >= 5


def x6_factor(now, liq_1m_usd):
    """(factor, why) -- factor 0.5 on Sat/Sun UTC or with a known thin 1-minute dollar volume, else 1.0. Applied once."""
    why = []
    try:
        if is_weekend(now):
            why.append("weekend (UTC)")
    except Exception:
        pass
    try:
        if liq_1m_usd is not None and 0 < float(liq_1m_usd) < _c("x6_min_liq_1m_usd"):
            why.append(f"thin 1-min volume (${float(liq_1m_usd):,.0f} < ${_c('x6_min_liq_1m_usd'):,.0f})")
    except (TypeError, ValueError):
        pass
    return (_c("x6_size_factor"), " + ".join(why)) if why else (1.0, "")


def _reset_for_tests():
    _tickers.clear()
    _tickers_at[0] = 0.0


__all__ = ["cooldown_s", "x2_check", "x3_check", "x4_check", "remember_tickers", "x5_update", "x5_factor", "x6_factor", "is_weekend"]
