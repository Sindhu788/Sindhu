"""Master plan V3 S3: bounded in-memory cache of resampled (non-1m) candle frames.

data_engine.resample.get_ohlcv builds every timeframe from the stored 1m rows. A disk cache (data_engine.resample_cache) already
avoids part of that, but each hit still unpickles a file. This layer sits in front of it for the signal path:

    key   = (exchange, symbol, interval, start_ms, end_ms)            exact request, never "slice a bigger series"
    valid = the symbol's stored 1m (min_open_time, max_open_time) is unchanged

So the cache is invalidated (entry replaced) the moment new base candles arrive, and a boundary bucket is built from exactly the
same in-range 1m rows as the uncached path (the cached object IS the uncached result, copied). Callers always get a private copy
(strategies add indicator columns in place), so a hit is bit-for-bit what the uncached call returns.

Safety rules:
  * pass-through (no caching) for 1m, for the Cloud live-candle path (SINDHU_LIVE_CANDLES), for the Parquet data platform source,
    when no 1m data is stored, and on ANY error inside the cache;
  * bounded: at most MAX_ENTRIES frames and MAX_BYTES total, least recently used evicted first;
  * SINDHU_RESAMPLE_CACHE=0 switches it off (the old path). ON by default after tests/test_resample_cache.py proved equivalence.
Thread-safe. Nothing here touches trading, wallet or any safety gate."""
import os
import threading
from collections import OrderedDict

MAX_ENTRIES = 64
MAX_BYTES = 48 * 1024 * 1024

_LOCK = threading.Lock()
_CACHE = OrderedDict()            # key -> (bounds, frame, nbytes)
_STATS = {"hits": 0, "misses": 0, "bypass": 0, "evicted": 0}


def enabled(env=None):
    return (env if env is not None else os.environ).get("SINDHU_RESAMPLE_CACHE", "1") != "0"


def _bypass(interval):
    if interval == "1m" or os.environ.get("SINDHU_LIVE_CANDLES") or os.environ.get("SINDHU_BACKTEST_SOURCE") == "dataplatform":
        return True
    return False


def _nbytes(df):
    try:
        return int(df.memory_usage(deep=True).sum())
    except Exception:
        return MAX_BYTES + 1            # unknown size -> never cached


def _total_bytes():
    return sum(v[2] for v in _CACHE.values())


def get_ohlcv(exchange, symbol, interval="1m", start_ms=None, end_ms=None, *, base=None, bounds_fn=None):
    """Same contract and result as data_engine.resample.get_ohlcv. `base` / `bounds_fn` are injectable for tests."""
    if base is None:
        from data_engine import resample
        base = resample.get_ohlcv
    if not enabled() or _bypass(interval):
        with _LOCK:
            _STATS["bypass"] += 1
        return base(exchange, symbol, interval, start_ms, end_ms)
    try:
        if bounds_fn is None:
            from data_engine import storage
            bounds_fn = storage.get_symbol_time_bounds
        bounds = tuple(bounds_fn(exchange, symbol))
    except Exception:
        bounds = (None, None)
    if bounds == (None, None):
        with _LOCK:
            _STATS["bypass"] += 1
        return base(exchange, symbol, interval, start_ms, end_ms)

    key = (exchange, symbol, interval, start_ms, end_ms)
    with _LOCK:
        got = _CACHE.get(key)
        if got is not None and got[0] == bounds:
            _CACHE.move_to_end(key)
            _STATS["hits"] += 1
            return got[1].copy()
        _STATS["misses"] += 1
    result = base(exchange, symbol, interval, start_ms, end_ms)
    try:
        size = _nbytes(result)
        if size <= MAX_BYTES // 4:
            keep = result.copy()
            with _LOCK:
                _CACHE.pop(key, None)                 # stale entry (older bounds) is replaced, never kept
                _CACHE[key] = (bounds, keep, size)
                while len(_CACHE) > MAX_ENTRIES or _total_bytes() > MAX_BYTES:
                    _CACHE.popitem(last=False)
                    _STATS["evicted"] += 1
    except Exception:
        pass
    return result


def stats():
    with _LOCK:
        return dict(_STATS, entries=len(_CACHE), bytes=_total_bytes())


def clear():
    with _LOCK:
        _CACHE.clear()
        for k in _STATS:
            _STATS[k] = 0
