"""Master plan D3: optional free context data (funding rate, open interest, Fear and Greed, stablecoin supply).

What: ContextData fetches a few free public, read-only series, caches each with a TTL, stores every sample with its
fetch time (audit trail), and reports per source whether it is reachable from this environment.

Why: context only. It feeds the regime layer and the edge report and is logged with journal rows. It does NOT change
entry decisions. This is a paper-trading system; nothing here places orders.

Rules:
- Free public endpoints only, no API key, no secret.
- Every network call has a timeout and a response-size cap; every failure is soft: the source is reported
  NOT REACHABLE (never invented, never raising), and the first failure per source is logged once.
- Tiny payloads, TTL cache (so Render free tier egress stays small), bounded history per series.
- Fetchers are injectable (name -> callable(symbol) -> dict) so tests never touch the network.
Statuses per source: REACHABLE (last fetch worked), NOT REACHABLE (last fetch failed), NOT CHECKED (never tried).
Live reachability from Render is NOT VERIFIED until it has actually been observed there.
"""
import logging
import threading
import time
from collections import deque

import requests

log = logging.getLogger("paper_trading.context_data")

REACHABLE = "REACHABLE"
NOT_REACHABLE = "NOT REACHABLE"
NOT_CHECKED = "NOT CHECKED"

TIMEOUT_S = 6
MAX_BYTES = 2_000_000
HISTORY = 48  # samples kept per series

# source -> (ttl seconds, per_symbol)
SOURCES = {
    "funding_rate": (300, True),
    "open_interest": (300, True),
    "fear_greed": (6 * 3600, False),
    "stablecoin_supply": (6 * 3600, False),
}


def _get_json(url, params=None):
    """GET with timeout and size cap. Raises on any problem (callers are fail-soft)."""
    with requests.get(url, params=params, timeout=TIMEOUT_S, stream=True,
                      headers={"User-Agent": "sindhu-paper-trading/1.0"}) as r:
        r.raise_for_status()
        buf, size = [], 0
        for chunk in r.iter_content(65536):
            size += len(chunk)
            if size > MAX_BYTES:
                raise ValueError("response too large")
            buf.append(chunk)
    import json
    return json.loads(b"".join(buf).decode("utf-8"))


def binance_symbol(symbol):
    """'BTC/USDT' or 'BTCUSDT' -> 'BTCUSDT'."""
    return str(symbol or "").upper().replace("/", "").replace("-", "").replace(":USDT", "")


def fetch_funding_rate(symbol):
    d = _get_json("https://fapi.binance.com/fapi/v1/premiumIndex", {"symbol": binance_symbol(symbol)})
    return {"value": float(d["lastFundingRate"]), "mark_price": float(d["markPrice"]),
            "next_funding_ms": int(d.get("nextFundingTime") or 0), "source": "binance_futures"}


def fetch_open_interest(symbol):
    d = _get_json("https://fapi.binance.com/fapi/v1/openInterest", {"symbol": binance_symbol(symbol)})
    return {"value": float(d["openInterest"]), "source": "binance_futures"}


def fetch_fear_greed(symbol=None):
    d = _get_json("https://api.alternative.me/fng/", {"limit": 1})["data"][0]
    return {"value": int(d["value"]), "label": str(d.get("value_classification", "")), "source": "alternative.me"}


def fetch_stablecoin_supply(symbol=None):
    """Total USDT circulating supply, latest vs ~7 days earlier (DefiLlama, free). Only a summary is kept."""
    d = _get_json("https://stablecoins.llama.fi/stablecoincharts/all", {"stablecoin": 1})
    if not isinstance(d, list) or len(d) < 8:
        raise ValueError("unexpected stablecoin payload")

    def total(p):
        return float((p.get("totalCirculatingUSD") or {}).get("peggedUSD") or 0)

    latest, week = total(d[-1]), total(d[-8])
    if latest <= 0 or week <= 0:
        raise ValueError("empty stablecoin supply")
    return {"value": latest, "change_7d_pct": round((latest - week) / week * 100, 4), "source": "defillama"}


DEFAULT_FETCHERS = {
    "funding_rate": fetch_funding_rate,
    "open_interest": fetch_open_interest,
    "fear_greed": fetch_fear_greed,
    "stablecoin_supply": fetch_stablecoin_supply,
}


class ContextData:
    """Thread-safe cached context data. All getters return a dict with `available` (bool) and never raise."""

    def __init__(self, fetchers=None, *, clock=time.time, ttl_overrides=None):
        self._fetchers = dict(DEFAULT_FETCHERS)
        if fetchers:
            self._fetchers.update(fetchers)
        self._clock = clock
        self._ttl = {k: v[0] for k, v in SOURCES.items()}
        self._ttl.update(ttl_overrides or {})
        self._lock = threading.Lock()
        self._cache = {}    # (source, key) -> sample dict
        self._history = {}  # (source, key) -> deque of samples (audit)
        self._status = {}   # source -> REACHABLE / NOT REACHABLE
        self._logged_fail = set()

    def _key(self, source, symbol):
        return (source, binance_symbol(symbol) if SOURCES[source][1] else "")

    def get(self, source, symbol=None):
        """Cached value for one source (fetches when the cache is older than its TTL)."""
        if source not in SOURCES:
            return {"available": False, "source_name": source, "error": "unknown source"}
        key = self._key(source, symbol)
        now = self._clock()
        with self._lock:
            hit = self._cache.get(key)
            if hit and now - hit["fetched_at"] < self._ttl[source]:
                return dict(hit)
        try:
            data = dict(self._fetchers[source](symbol))
            sample = {"available": True, "source_name": source, "fetched_at": now, **data}
            ok = True
        except Exception as e:  # fail soft: unavailable, never raises
            sample = {"available": False, "source_name": source, "fetched_at": now,
                      "error": type(e).__name__}
            ok = False
        with self._lock:
            self._status[source] = REACHABLE if ok else NOT_REACHABLE
            if ok:
                self._cache[key] = sample
                self._history.setdefault(key, deque(maxlen=HISTORY)).append(sample)
                self._logged_fail.discard(source)
            else:
                # Negative-cache briefly so an unreachable source is not hammered every loop.
                stale = self._cache.get(key)
                self._cache[key] = {**sample, "fetched_at": now - self._ttl[source] + min(60, self._ttl[source])}
                if source not in self._logged_fail:
                    self._logged_fail.add(source)
                    log.warning("context source %s not reachable (%s); using local data only", source, sample["error"])
                if stale and stale.get("available"):
                    return {**stale, "stale": True}
        return sample

    def snapshot(self, symbol=None):
        """Small dict for journal rows / regime layer: one value per source, None when unavailable."""
        out = {}
        for source in SOURCES:
            r = self.get(source, symbol)
            out[source] = r.get("value") if r.get("available") else None
        out["fetched_at"] = self._clock()
        return out

    def reachability(self):
        """{source: REACHABLE | NOT REACHABLE | NOT CHECKED} for this environment (observed, not assumed)."""
        with self._lock:
            return {s: self._status.get(s, NOT_CHECKED) for s in SOURCES}

    def history(self, source, symbol=None):
        with self._lock:
            return list(self._history.get(self._key(source, symbol), []))


CONTEXT = ContextData()
