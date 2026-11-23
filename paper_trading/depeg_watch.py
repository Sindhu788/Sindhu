"""MASTER PLAN V3 X07 runtime wiring: USDC/USDT price -> DepegGuard.

Fail-soft: a timeout, missing pair or any error leaves the guard state unchanged
and never blocks or raises. A depeg start sends one best-effort CRITICAL alert.
"""
from __future__ import annotations

import threading
import time
from datetime import datetime, timezone

from paper_trading import risk_v3

PAIR = "USDCUSDT"
TIMEOUT_S = 8.0
MIN_INTERVAL_S = 60.0

GUARD = risk_v3.DepegGuard()
_lock = threading.Lock()
_last = {"checked_at": None, "price": None, "error": None}
_last_mono = [0.0]


def fetch_price(client, timeout_s=TIMEOUT_S):
    """USDC/USDT price from the exchange client, or None (timeout/missing/error)."""
    box = {}

    def run():
        try:
            t = client.get_tickers("USDT") or {}
            row = t.get(PAIR) or t.get("USDC/USDT")
            box["p"] = float(row["price"]) if row else None
        except Exception as exc:
            box["e"] = type(exc).__name__

    th = threading.Thread(target=run, daemon=True, name="depeg-fetch")
    th.start()
    th.join(timeout_s)
    if th.is_alive():
        box["e"] = "timeout"
    return box.get("p"), box.get("e")


def _alert(text):
    try:
        from paper_trading import telegram_bot
        telegram_bot.send_private_message(text)
    except Exception:
        pass


def observe(price, now=None, error=None):
    """Feed one price (or None) to the guard; returns the guard result."""
    now = now or datetime.now(timezone.utc)
    with _lock:
        res = GUARD.update(now, price)
        _last.update({"checked_at": now.isoformat(), "price": price, "error": error})
    if res.get("alert") == "CRITICAL":
        _alert("CRITICAL: stablecoin depeg guard -- new entries paused. " + str(res.get("reason") or ""))
    return res


def refresh(client=None, force=False, now=None, exchange_id="binance"):
    """Rate-limited (once a minute) fetch + observe. Never raises."""
    try:
        if not force and time.monotonic() - _last_mono[0] < MIN_INTERVAL_S:
            return
        _last_mono[0] = time.monotonic()
        if client is None:
            from data_engine.exchanges.registry import get_exchange_client
            client = get_exchange_client(exchange_id)
        price, err = fetch_price(client)
        observe(price, now=now, error=err)
    except Exception:
        pass


def is_paused():
    return bool(GUARD.paused)


def status():
    with _lock:
        return {"paused": GUARD.paused, "reason": GUARD.reason, "deviation_pct": GUARD.deviation_pct,
                "threshold_pct": GUARD.threshold_pct, **_last}
