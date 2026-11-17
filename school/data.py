"""School candle source for the chart (works on the laptop AND on Render): closed candles straight from a working exchange, in-memory cache.
Render has no candle table (VERIFIED: the cloud DB holds none), so history is whatever the exchange returns (stated in every response)."""
import json
import os
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TF_MS = {"15m": 900_000, "1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}
MAX_CANDLES = 3000
_TTL_S = 45
_TTL_CLOSED_S = 600     # GRAND2 M3: a closed candle never changes; the cache key already moves when a new candle closes, so 10 min is safe
_cache, _lock, _good = {}, threading.Lock(), {"id": None}


def coins():
    with open(os.path.join(HERE, "coins.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def _candidates():
    from data_engine import config as C
    ids = list(C.ENABLED_EXCHANGES) if hasattr(C, "ENABLED_EXCHANGES") else ["okx", "bitget", "gate", "binance"]
    if C.env_flag("SINDHU_CLOUD_MODE"):
        ids = [i for i in ids if i not in C.CLOUD_BLOCKED_EXCHANGES] or [C.CLOUD_FALLBACK_EXCHANGE]
    if _good["id"] in ids:
        ids.remove(_good["id"])
        ids.insert(0, _good["id"])
    return ids


def _symbol(exchange, coin):
    return coin if exchange == "binance" else coin[:-4] + "/USDT" if coin.endswith("USDT") else coin


def _rows(exchange, coin, tf, since_ms, until_ms):
    from data_engine.exchanges.registry import get_exchange_client
    client = get_exchange_client(exchange)
    sym, out, cursor, step = _symbol(exchange, coin), {}, since_ms, TF_MS[tf]
    for _ in range(14):
        page = client.get_ohlcv(sym, tf, since_ms=cursor, limit=1000)
        if not page:
            break
        got = 0
        for r in page:
            t = int(r[0])
            if t <= until_ms:
                out[t] = (t, float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5] or 0.0))
                got += 1
        last = int(page[-1][0])
        if last >= until_ms or last + step <= cursor:
            break
        cursor = last + step
    return [out[k] for k in sorted(out)]


def fetch(coin, tf, limit=1500, end_ms=None):
    """-> {"candles": [[t,o,h,l,c,v], ...] oldest first (closed only), "source": exchange, "range": {first, last, n}, "requested": limit}.
    Raises ValueError (bad input) or RuntimeError (no exchange answered)."""
    coin = str(coin).upper()
    if coin not in coins():
        raise ValueError("unknown coin")
    if tf not in TF_MS:
        raise ValueError("unknown timeframe")
    limit = max(50, min(int(limit), MAX_CANDLES))
    step, now = TF_MS[tf], int(time.time() * 1000)
    last_open = ((now - step) // step) * step                  # open time of the newest CLOSED candle
    until = min((int(end_ms) // step) * step, last_open) if end_ms else last_open
    key = (coin, tf, limit, until // step)
    with _lock:
        hit = _cache.get(key)
        if hit and time.time() - hit[0] < _TTL_CLOSED_S:
            return hit[1]
    errors = []
    for ex in _candidates():
        try:
            rows = _rows(ex, coin, tf, until - (limit - 1) * step, until)
        except Exception as e:                      # geo-block, rate limit, unknown market: try the next exchange
            errors.append(f"{ex}: {type(e).__name__}")
            continue
        if rows:
            _good["id"] = ex
            res = {"candles": [list(r) for r in rows[-limit:]], "source": ex, "requested": limit, "tf": tf, "coin": coin,
                   "range": {"first": rows[-limit:][0][0], "last": rows[-1][0], "n": len(rows[-limit:])}}
            with _lock:
                if len(_cache) > 80:
                    for k in sorted(_cache, key=lambda x: _cache[x][0])[:20]:
                        _cache.pop(k, None)
                _cache[key] = (time.time(), res)
            return res
    raise RuntimeError("no exchange returned candles (" + "; ".join(errors[:4]) + ")")
