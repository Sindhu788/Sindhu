"""Binance SPOT klines from Binance's official public market-data host (data-api.binance.vision), with api.binance.com as fallback.

Why (Mobile P1, found 2026-11-19): the cloud runs in Render's Oregon region and api.binance.com refuses US addresses (HTTP 451), so
the P13 shadow tracker silently got no data and never recorded. data-api.binance.vision serves the SAME spot market data (same
candles, same JSON rows) for public endpoints and is reachable from the US. Same signature and row format as
data_engine.binance_client.get_klines. Read-only public data, no keys."""
import time

import requests

HOSTS = ("https://data-api.binance.vision", "https://api.binance.com")
_session = requests.Session()


def get_klines(symbol, interval, start_time_ms=None, end_time_ms=None, limit=1000, hosts=HOSTS, retries=3):
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    if start_time_ms is not None:
        params["startTime"] = start_time_ms
    if end_time_ms is not None:
        params["endTime"] = end_time_ms
    last = None
    for host in hosts:
        for attempt in range(retries):
            try:
                r = _session.get(host + "/api/v3/klines", params=params, timeout=15)
            except requests.RequestException as e:
                last = e
                time.sleep(1 + attempt)
                continue
            if r.status_code == 200:
                return r.json()
            last = RuntimeError(f"HTTP {r.status_code} from {host}")
            if r.status_code in (400, 451, 403):        # bad symbol / blocked region: next host, no retry
                break
            time.sleep(1 + attempt)
    raise RuntimeError(f"klines unavailable for {symbol} {interval}: {last}")
