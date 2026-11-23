"""Optional WebSocket 1m candle feed for ARMED coins only (master plan V3 D5 / C2, Tier 3).

Design rules:
  * OFF by default everywhere. Enabled only if SINDHU_WS_FEED is truthy; on Cloud (SINDHU_CLOUD_MODE) it additionally needs
    SINDHU_WS_FEED_CLOUD. Nothing here touches the network at import time.
  * The transport is injected (WsTransport interface). The real transport (WebsocketsTransport) lazy-imports the `websockets`
    package, which is only in requirements.lock.txt and NOT in requirements*.txt. Verified on the laptop on 8 Nov 2026 (4 closed
    candles for BTCUSDT/ETHUSDT, OHLCV identical to the REST klines); NOT VERIFIED on Cloud (Render) - stays off there.
  * Only CLOSED 1m candles are stored. A forming candle (is_closed False) is dropped and never used for decisions.
  * Memory bounded: per-symbol deque(maxlen) and a cap on the number of subscribed symbols.
  * Fail-soft: every transport error is caught, counted, and followed by reconnect with exponential backoff. If the feed is stale
    or has a gap, callers get nothing from closed_rows() / the merge and simply keep using REST.
  * merge_ws_into_rest(): REST rows always win on overlapping timestamps, so the merged frame is bit-identical to a pure-REST
    frame wherever REST has data; ws only appends newer, contiguous, closed minutes.

A message handed to the feed (already parsed by the transport) is a dict:
  {"symbol": "BTCUSDT", "open_time": ms, "open", "high", "low", "close", "volume", "close_time": ms,
   "quote_volume", "trades": int, "is_closed": bool}
"""
import os
import threading
import time
from collections import deque

import pandas as pd

from data_engine.resample import _OUT_COLUMNS, _rows_to_df

MINUTE_MS = 60_000
MAX_SYMBOLS = 20                 # armed coins are a handful; hard cap protects memory
DEQUE_LEN = 240                  # 4 hours of 1m candles per symbol
STALE_AFTER_S = 150.0            # no message for this long -> stale
BACKOFF_START_S = 1.0
BACKOFF_MAX_S = 60.0
_TRUE = ("1", "true", "yes", "on")


def _flag(name):
    return (os.environ.get(name) or "").strip().lower() in _TRUE


def is_enabled():
    """Default OFF. Cloud needs the second, explicit flag."""
    if not _flag("SINDHU_WS_FEED"):
        return False
    if _flag("SINDHU_CLOUD_MODE") and not _flag("SINDHU_WS_FEED_CLOUD"):
        return False
    return True


class WsTransport:
    """Interface. connect(symbols) opens; recv(timeout) returns one parsed message dict (None on timeout) or raises; close()."""
    def connect(self, symbols):
        raise NotImplementedError

    def recv(self, timeout):
        raise NotImplementedError

    def close(self):
        pass


class WebsocketsTransport(WsTransport):
    """Real Binance kline_1m transport (public market data only, no keys). Port 9443 timed out from the laptop on 8 Nov 2026;
    port 443 and the binance.vision market-data host both worked, so those are tried in order."""
    URLS = ("wss://stream.binance.com:443/stream?streams=", "wss://data-stream.binance.vision/stream?streams=")

    def __init__(self):
        self._ws = None

    def connect(self, symbols):
        from websockets.sync.client import connect  # lazy; ImportError is handled by the feed as a connect failure
        streams = "/".join(f"{s.lower()}@kline_1m" for s in symbols)
        last = None
        for base in self.URLS:
            try:
                self._ws = connect(base + streams, open_timeout=10, max_size=2 ** 16)
                return
            except Exception as exc:   # try the next host; the feed treats a final failure as a connect failure
                last = exc
        raise last

    def recv(self, timeout):
        import json
        try:
            raw = self._ws.recv(timeout=timeout)
        except TimeoutError:
            return None
        k = json.loads(raw).get("data", {}).get("k")
        if not k:
            return None
        return {"symbol": k["s"], "open_time": int(k["t"]), "open": float(k["o"]), "high": float(k["h"]),
                "low": float(k["l"]), "close": float(k["c"]), "volume": float(k["v"]), "close_time": int(k["T"]),
                "quote_volume": float(k["q"]), "trades": int(k["n"]), "is_closed": bool(k["x"])}

    def close(self):
        try:
            if self._ws is not None:
                self._ws.close()
        finally:
            self._ws = None


class WsFeed:
    def __init__(self, transport_factory=None, clock=time.monotonic, sleep=time.sleep,
                 maxlen=DEQUE_LEN, max_symbols=MAX_SYMBOLS, stale_after_s=STALE_AFTER_S, force_enabled=None):
        self._factory = transport_factory or WebsocketsTransport
        self._clock = clock
        self._sleep = sleep
        self._maxlen = maxlen
        self._max_symbols = max_symbols
        self._stale_after_s = stale_after_s
        self._force_enabled = force_enabled
        self._lock = threading.Lock()
        self._symbols = []
        self._bufs = {}                 # symbol -> deque of row tuples (closed only), ascending open_time
        self._last_msg = None
        self._transport = None
        self._backoff = BACKOFF_START_S
        self._stop = threading.Event()
        self._thread = None
        self.stats = {"messages": 0, "closed": 0, "forming_dropped": 0, "duplicates": 0, "out_of_order": 0,
                      "gaps": 0, "reconnects": 0, "errors": 0, "last_error": None}

    def enabled(self):
        return is_enabled() if self._force_enabled is None else bool(self._force_enabled)

    def set_symbols(self, symbols):
        """Replace the armed set (capped). Dropped symbols free their memory. Returns True if the subscription changed."""
        new = []
        for s in symbols or []:
            s = str(s).upper()
            if s not in new:
                new.append(s)
        new = new[:self._max_symbols]
        with self._lock:
            if new == self._symbols:
                return False
            self._symbols = new
            for s in list(self._bufs):
                if s not in new:
                    del self._bufs[s]
        self._drop_transport()          # forces a resubscribe on the next loop iteration
        return True

    def ingest(self, msg):
        """Store one message. Returns True only if a new closed candle was appended."""
        with self._lock:
            self.stats["messages"] += 1
            self._last_msg = self._clock()
            sym = str(msg.get("symbol", "")).upper()
            if sym not in self._symbols:
                return False
            if not msg.get("is_closed"):
                self.stats["forming_dropped"] += 1
                return False
            ot = int(msg["open_time"])
            buf = self._bufs.setdefault(sym, deque(maxlen=self._maxlen))
            if buf:
                last = buf[-1][0]
                if ot == last:
                    self.stats["duplicates"] += 1
                    return False
                if ot < last:
                    self.stats["out_of_order"] += 1
                    return False
                if ot - last > MINUTE_MS:
                    self.stats["gaps"] += 1
                    buf.clear()         # a hole makes the old tail unusable for contiguous merging; REST fills it
            buf.append((ot, float(msg["open"]), float(msg["high"]), float(msg["low"]), float(msg["close"]),
                        float(msg["volume"]), int(msg["close_time"]), float(msg["quote_volume"]), int(msg["trades"])))
            self.stats["closed"] += 1
            return True

    def closed_rows(self, symbol):
        """Closed-candle rows (9-field convention), oldest first. Empty if stale or not armed."""
        if self.is_stale():
            return []
        with self._lock:
            return list(self._bufs.get(str(symbol).upper(), ()))

    def is_stale(self):
        with self._lock:
            return self._last_msg is None or (self._clock() - self._last_msg) > self._stale_after_s

    def _drop_transport(self):
        t, self._transport = self._transport, None
        if t is not None:
            try:
                t.close()
            except Exception:
                pass

    def step(self):
        """One loop iteration (testable). Returns 'idle' | 'msg' | 'reconnect'."""
        if not self._symbols:
            return "idle"
        try:
            if self._transport is None:
                t = self._factory()
                t.connect(list(self._symbols))
                self._transport = t
                self._backoff = BACKOFF_START_S
            msg = self._transport.recv(5.0)
            if msg is not None:
                self.ingest(msg)
                return "msg"
            return "idle"
        except Exception as exc:       # fail-soft: any transport or import error
            self.stats["errors"] += 1
            self.stats["last_error"] = f"{type(exc).__name__}: {exc}"[:200]
            self.stats["reconnects"] += 1
            self._drop_transport()
            self._sleep(self._backoff)
            self._backoff = min(self._backoff * 2, BACKOFF_MAX_S)
            return "reconnect"

    def start(self):
        if not self.enabled():
            return False
        if self._thread and self._thread.is_alive():
            return True
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="ws-feed", daemon=True)
        self._thread.start()
        return True

    def _run(self):
        while not self._stop.is_set():
            if self.step() == "idle" and not self._symbols:
                self._stop.wait(1.0)

    def stop(self):
        self._stop.set()
        self._drop_transport()

    def status(self):
        with self._lock:
            since = None if self._last_msg is None else round(self._clock() - self._last_msg, 1)
            return {"enabled": self.enabled(), "running": bool(self._thread and self._thread.is_alive()),
                    "connected": self._transport is not None, "symbols": list(self._symbols),
                    "buffered": {s: len(b) for s, b in self._bufs.items()},
                    "stale": self._last_msg is None or (self._clock() - self._last_msg) > self._stale_after_s,
                    "seconds_since_message": since, "backoff_s": self._backoff,
                    "transport_verified": False, **self.stats}


def merge_ws_into_rest(rest_df, ws_rows):
    """Pure. REST rows are authoritative; ws closed rows with open_time strictly after REST's last row AND starting exactly one
    minute after it are appended (contiguous run only). Otherwise REST is returned unchanged. Result has the exact REST schema."""
    if not ws_rows:
        return rest_df
    ws_rows = sorted(ws_rows, key=lambda r: r[0])
    if rest_df is not None and len(rest_df):
        last_ms = int(rest_df.index[-1].value // 1_000_000)
        tail = [r for r in ws_rows if r[0] > last_ms]
        expected = last_ms + MINUTE_MS
    else:
        tail, expected = list(ws_rows), ws_rows[0][0]
    if not tail or tail[0][0] != expected:
        return rest_df
    n = 1
    while n < len(tail) and tail[n][0] - tail[n - 1][0] == MINUTE_MS:
        n += 1
    add = _rows_to_df(tail[:n])[_OUT_COLUMNS]
    if rest_df is None or not len(rest_df):
        return add
    add = add.astype(rest_df.dtypes.to_dict())
    return pd.concat([rest_df, add])


_feed = None


def get_feed():
    global _feed
    if _feed is None:
        _feed = WsFeed()
    return _feed


def status():
    """For the System page. Safe when disabled (never starts anything)."""
    if _feed is None:
        return {"enabled": is_enabled(), "running": False, "connected": False, "symbols": [], "buffered": {},
                "stale": True, "transport_verified": False}
    return _feed.status()


# ------------------------------------------------------------------ engine wiring (V4 V3-D5), all no-ops while the flag is OFF
def arm_if_enabled(exchange, symbol, interval):
    """Called by live_candles for every request. Arms binance 1m symbols (capped) and starts the feed thread. Never raises."""
    try:
        if interval != "1m" or exchange != "binance" or not is_enabled():
            return False
        f = get_feed()
        sym = str(symbol).upper()
        if sym not in f._symbols and len(f._symbols) < f._max_symbols:
            f.set_symbols(f._symbols + [sym])
        return f.start()
    except Exception:
        return False


def fallback_frame(exchange, symbol, interval, base_df):
    """Used ONLY when the REST incremental fetch failed. Returns base_df with fresh, contiguous, CLOSED ws minutes appended (or with
    base's last - possibly still forming - row replaced by its closed ws version), or None when the feed cannot help (flag off, stale,
    gap, wrong series). REST stays authoritative: the next successful REST fetch re-downloads from the last row and overwrites it."""
    try:
        if interval != "1m" or exchange != "binance" or not is_enabled() or base_df is None or base_df.empty:
            return None
        rows = get_feed().closed_rows(symbol)
        if not rows:
            return None
        last_ms = int(base_df.index[-1].value // 1_000_000)
        tail = sorted(r for r in rows if r[0] >= last_ms)
        if not tail or tail[0][0] not in (last_ms, last_ms + MINUTE_MS):
            return None
        n = 1
        while n < len(tail) and tail[n][0] - tail[n - 1][0] == MINUTE_MS:
            n += 1
        add = _rows_to_df(tail[:n])[_OUT_COLUMNS].astype(base_df.dtypes.to_dict())
        keep = base_df[base_df.index < add.index[0]]
        return pd.concat([keep, add])
    except Exception:
        return None
