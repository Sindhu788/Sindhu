"""X04 clock drift check: local system clock vs an exchange's public server time.

Why: every "closed candle" decision (is the 15m bar finished? is this signal
stale?) quietly assumes the machine's wall clock is right. A laptop that has
drifted by tens of seconds would act on a bar that has not closed yet, or
throw away a fresh one as stale.

How: ask a public, key-free time endpoint (Binance /api/v3/time, OKX
/api/v5/public/time), and compare its server time with the LOCAL MIDPOINT of
the request (send + receive) / 2, which cancels the symmetric part of the
network delay. drift_ms = server - local_midpoint (positive: local clock is
behind the exchange).

Source order: Cloud mode (SINDHU_CLOUD_MODE on) tries OKX first because
Binance blocks Render's region; the laptop tries Binance first (it may not
reach OKX). The first source that answers wins. SINDHU_CLOCK_SOURCES (e.g.
"okx,binance") overrides the order.

Status:
    OK           |drift| <= 1000 ms
    WARN         |drift| >  1000 ms
    CLOCK_DRIFT  |drift| >  5000 ms
    UNKNOWN      no source answered (network down, all blocked, garbage)

Contract for callers: when the status is CLOCK_DRIFT, closed-candle
decisions must rely on the CANDLE TIMESTAMPS returned by the exchange
(e.g. "the newest bar's open time + interval <= the next bar's open time")
rather than on time.time(). Consult wall_clock_trustworthy() -- it returns
False only for CLOCK_DRIFT, so OK/WARN/UNKNOWN keep today's behaviour and a
network outage never changes trading logic by itself.

Nothing here raises: measure(), DriftMonitor methods and
wall_clock_trustworthy() always return a value.
"""

import os
import threading
import time
from datetime import datetime, timezone

WARN_MS = 1000
CLOCK_DRIFT_MS = 5000
TIMEOUT_S = 5

BINANCE_TIME_URL = "https://api.binance.com/api/v3/time"
OKX_TIME_URL = "https://www.okx.com/api/v5/public/time"

_TRUE = ("1", "true", "yes", "on")


def _http_json(url):
    import requests  # local import: keeps module import cheap and test-friendly
    resp = requests.get(url, timeout=TIMEOUT_S)
    resp.raise_for_status()
    return resp.json()


def fetch_binance():
    """Binance server time in ms (int). Raises on any problem."""
    return int(_http_json(BINANCE_TIME_URL)["serverTime"])


def fetch_okx():
    """OKX server time in ms (int). Raises on any problem."""
    return int(_http_json(OKX_TIME_URL)["data"][0]["ts"])


_FETCHERS = {"binance": fetch_binance, "okx": fetch_okx}


def default_fetchers():
    """[(name, fetcher), ...] in the configured order."""
    override = (os.environ.get("SINDHU_CLOCK_SOURCES") or "").strip()
    if override:
        names = [n.strip().lower() for n in override.split(",") if n.strip().lower() in _FETCHERS]
    else:
        names = []
    if not names:
        cloud = (os.environ.get("SINDHU_CLOUD_MODE") or "").strip().lower() in _TRUE
        names = ["okx", "binance"] if cloud else ["binance", "okx"]
    return [(n, _FETCHERS[n]) for n in names]


def _classify(drift_ms):
    if drift_ms is None:
        return "UNKNOWN"
    a = abs(drift_ms)
    if a > CLOCK_DRIFT_MS:
        return "CLOCK_DRIFT"
    if a > WARN_MS:
        return "WARN"
    return "OK"


def _iso(ts_s):
    try:
        return datetime.fromtimestamp(float(ts_s), tz=timezone.utc).isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()


def measure(fetchers=None, now=time.time):
    """Measure drift against the first source that answers.

    fetchers: list of (name, callable) or a dict {name: callable}; each
    callable returns the server time in ms. Defaults to default_fetchers().
    now: callable returning local time in seconds (injectable for tests).

    Returns {source, drift_ms, rtt_ms, at, status}. Never raises.
    """
    try:
        if fetchers is None:
            fetchers = default_fetchers()
        elif isinstance(fetchers, dict):
            fetchers = list(fetchers.items())
        else:
            fetchers = list(fetchers)
    except Exception:
        fetchers = []

    for item in fetchers:
        try:
            name, fn = item
            t0 = float(now())
            server_ms = fn()
            t1 = float(now())
            server_ms = float(server_ms)
            if server_ms != server_ms or server_ms <= 0 or server_ms == float("inf"):
                continue  # NaN / non-positive / inf: garbage, try next source
            local_mid_ms = (t0 + t1) / 2.0 * 1000.0
            drift = int(round(server_ms - local_mid_ms))
            rtt = int(round(max(0.0, t1 - t0) * 1000.0))
            return {"source": str(name), "drift_ms": drift, "rtt_ms": rtt,
                    "at": _iso(t1), "status": _classify(drift)}
        except Exception:
            continue

    try:
        at = _iso(now())
    except Exception:
        at = datetime.now(timezone.utc).isoformat()
    return {"source": None, "drift_ms": None, "rtt_ms": None, "at": at, "status": "UNKNOWN"}


class DriftMonitor:
    """Caches measure(): maybe_check() re-measures at most once per every_s."""

    def __init__(self, every_s=300, fetchers=None, now=time.time, monotonic=time.monotonic):
        self.every_s = every_s
        self._fetchers = fetchers
        self._now = now
        self._monotonic = monotonic
        self._lock = threading.Lock()
        self._last = None
        self._last_mono = None

    def maybe_check(self, force=False):
        """Run measure() if due (or force=True); return the latest result. Never raises."""
        try:
            with self._lock:
                mono = self._monotonic()
                due = (force or self._last is None or self._last_mono is None
                       or mono - self._last_mono >= self.every_s)
                if due:
                    self._last = measure(self._fetchers, now=self._now)
                    self._last_mono = mono
                return dict(self._last) if self._last else None
        except Exception:
            return self.last()

    def last(self):
        """Latest result dict (copy) or None if never measured."""
        try:
            return dict(self._last) if self._last else None
        except Exception:
            return None

    def status(self):
        """Latest status string; "UNKNOWN" if never measured."""
        r = self.last()
        return (r or {}).get("status") or "UNKNOWN"


MONITOR = DriftMonitor()


def wall_clock_trustworthy(monitor=None):
    """False only when the latest measured status is CLOCK_DRIFT.

    Uses the cached result (no network). Callers that care should call
    MONITOR.maybe_check() periodically (e.g. once per scan tick).
    """
    try:
        return (monitor or MONITOR).status() != "CLOCK_DRIFT"
    except Exception:
        return True
