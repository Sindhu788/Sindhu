"""Master plan D4: two-exchange cross-check of the last closed candle close.

What: for a short list of liquid coins, compare the primary exchange's last closed close with the same candle on a second
exchange. A difference above `threshold_pct` (default 0.5 percent) is a MISMATCH: the sample is suspicious (feeds D2) and
NEW entries on that coin are blocked for one candle. If no second source answers, the result is UNAVAILABLE (reported
honestly, never a block, never an invented agreement).

Rules: free public endpoints, no keys, timeout on every call, fail soft. Cloud must not call geo-blocking exchanges
(Bybit): pass cloud=True and only non-geo-blocked sources are tried. The source that answered is reported.
Fetchers are injectable (name -> callable(symbol, timeframe, open_ms) -> close price) so tests never use the network.
Which second exchange is reachable from Render is NOT VERIFIED until observed there. Paper trading only.
"""
import threading

import requests

from paper_trading.data_quality import timeframe_ms

AGREE = "AGREE"
MISMATCH = "MISMATCH"
UNAVAILABLE = "UNAVAILABLE"

TIMEOUT_S = 5
DEFAULT_THRESHOLD_PCT = 0.5
TOP10 = ("BTC", "ETH", "BNB", "SOL", "XRP", "DOGE", "ADA", "TRX", "AVAX", "LINK")


def base_quote(symbol):
    s = str(symbol or "").upper().replace(":USDT", "")
    for sep in ("/", "-", "_"):
        if sep in s:
            b, q = s.split(sep, 1)
            return b, q
    for q in ("USDT", "USDC", "BUSD", "USD"):
        if s.endswith(q) and len(s) > len(q):
            return s[: -len(q)], q
    return s, "USDT"


def is_top10(symbol):
    return base_quote(symbol)[0] in TOP10


_OKX_BAR = {"1m": "1m", "3m": "3m", "5m": "5m", "15m": "15m", "30m": "30m", "1h": "1H", "4h": "4H", "1d": "1D"}
_BYBIT_BAR = {"1m": "1", "3m": "3", "5m": "5", "15m": "15", "30m": "30", "1h": "60", "4h": "240", "1d": "D"}


def _get_json(url, params):
    r = requests.get(url, params=params, timeout=TIMEOUT_S, headers={"User-Agent": "sindhu-paper-trading/1.0"})
    r.raise_for_status()
    return r.json()


def fetch_okx_close(symbol, timeframe, open_ms):
    b, q = base_quote(symbol)
    # `after` returns candles strictly older than the given ts, so ask for open_ms + 1.
    d = _get_json("https://www.okx.com/api/v5/market/history-candles",
                  {"instId": f"{b}-{q}", "bar": _OKX_BAR[timeframe], "after": int(open_ms) + 1, "limit": 1})
    row = d["data"][0]
    if int(row[0]) != int(open_ms):
        raise ValueError("candle not found")
    return float(row[4])


def fetch_bybit_close(symbol, timeframe, open_ms):
    b, q = base_quote(symbol)
    d = _get_json("https://api.bybit.com/v5/market/kline",
                  {"category": "spot", "symbol": f"{b}{q}", "interval": _BYBIT_BAR[timeframe],
                   "start": int(open_ms), "end": int(open_ms), "limit": 1})
    row = d["result"]["list"][0]
    if int(row[0]) != int(open_ms):
        raise ValueError("candle not found")
    return float(row[4])


# (name, fetcher, geo_blocked_on_cloud)
DEFAULT_SOURCES = (("okx", fetch_okx_close, False), ("bybit", fetch_bybit_close, True))


def check_close(symbol, timeframe, candle_open_ms, primary_close, *, fetchers=None, cloud=False,
                threshold_pct=DEFAULT_THRESHOLD_PCT):
    """Compare one closed candle. `fetchers` = list of (name, callable, geo_blocked_on_cloud) or None for defaults.
    Returns {status, diff_pct, source, symbol, checked_sources, threshold_pct}. Never raises."""
    out = {"status": UNAVAILABLE, "diff_pct": None, "source": None, "symbol": symbol,
           "threshold_pct": threshold_pct, "tried": []}
    try:
        primary = float(primary_close)
        if not primary > 0:
            return out
        sources = DEFAULT_SOURCES if fetchers is None else fetchers
        for name, fn, geo_blocked in sources:
            if cloud and geo_blocked:
                continue
            out["tried"].append(name)
            try:
                other = float(fn(symbol, timeframe, candle_open_ms))
                if not other > 0:
                    continue
            except Exception:
                continue  # fail soft: try the next source
            diff = abs(primary - other) / other * 100.0
            out.update(status=MISMATCH if diff > threshold_pct else AGREE, diff_pct=round(diff, 4), source=name)
            return out
    except Exception:
        pass
    return out


class CrossCheckBoard:
    """Remembers MISMATCH per coin and blocks NEW entries for one candle after it. Thread-safe."""

    def __init__(self):
        self._lock = threading.Lock()
        self._until = {}  # base coin -> blocked-until ms
        self._last = {}   # base coin -> last result

    def record(self, symbol, result, now_ms, timeframe="1m"):
        """Store a check_close() result. Returns True when it is a MISMATCH (entries now blocked one candle)."""
        coin = base_quote(symbol)[0]
        with self._lock:
            self._last[coin] = dict(result)
            if result.get("status") == MISMATCH:
                self._until[coin] = int(now_ms) + timeframe_ms(timeframe)
                return True
            return False

    def entries_blocked(self, symbol, now_ms):
        with self._lock:
            return int(now_ms) < self._until.get(base_quote(symbol)[0], 0)

    def last(self, symbol):
        with self._lock:
            r = self._last.get(base_quote(symbol)[0])
            return dict(r) if r else None

    def status(self):
        """Honest overall state: NOT AVAILABLE when nothing ever answered."""
        with self._lock:
            results = list(self._last.values())
        if not results or all(r.get("status") == UNAVAILABLE for r in results):
            return "NOT AVAILABLE"
        return "ACTIVE"


BOARD = CrossCheckBoard()


def entries_allowed(symbol, now_ms, board=None):
    """False for one candle after a cross-check MISMATCH on this coin. Only NEW entries are affected."""
    return not (board or BOARD).entries_blocked(symbol, now_ms)
