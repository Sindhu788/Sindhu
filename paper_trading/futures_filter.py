"""Master plan V4 D1: futures PUBLIC data filter (no API keys, no futures trading, read-only market data).

Funding rate and open interest of the coin's USDT perpetual, from Binance USD-M public endpoints, falling back to OKX public endpoints
(on Cloud OKX is tried first: Binance fapi answers 451 from US hosts). Used as ONE stricter-only MAIN_WALLET entry rule:

    funding >= FUNDING_BLOCK (0.05 % per funding interval, normally 8 h)  ->  no NEW long in that coin (longs are crowded / paying a lot)

Never slows a scan: check() only reads the in-memory cache. A stale or missing cache starts ONE background refresh (one deadline for
the whole refresh, at most 2 tries per request, a 451/403 source is skipped for 6 h) and the entry is ALLOWED meanwhile (fail-soft:
unknown -> allow). The cache is kept for CACHE_S (15 min). Open interest is shown for information only; it does not block.
"""
import os
import threading
import time

FUNDING_BLOCK = 0.0005             # 0.05 % per funding interval (Binance/OKX usually 8 h); about 55 % a year if it stayed there
CACHE_S = 15 * 60
DEADLINE_S = 20.0              # background thread only, so a slow line never slows a scan (laptop: ~9 s per request measured)
BLOCKED_SOURCE_S = 6 * 3600

_BINANCE_FUNDING = "https://fapi.binance.com/fapi/v1/premiumIndex"
_BINANCE_OI = "https://fapi.binance.com/fapi/v1/openInterest"
_OKX_FUNDING = "https://www.okx.com/api/v5/public/funding-rate"
_OKX_OI = "https://www.okx.com/api/v5/public/open-interest"

_lock = threading.Lock()
_cache = {}                         # base -> {"funding": float|None, "oi": float|None, "source": str, "at": epoch}
_state = {"refreshing": False, "blocked": {}, "last_error": "", "last_refresh": 0.0, "wanted": set()}


def _block():
    """Master plan V4 D5: config/sindhu_v4.json d1_funding_block (stricter only), default FUNDING_BLOCK."""
    try:
        from paper_trading import config_v4
        return float(config_v4.get("d1_funding_block"))
    except Exception:
        return FUNDING_BLOCK


def _base(symbol):
    s = str(symbol or "").upper()
    if "/" in s:
        return s.split("/")[0]
    return s[:-4] if s.endswith("USDT") else s


def _cloud():
    return (os.environ.get("SINDHU_CLOUD_MODE") or "").strip().lower() in ("1", "true", "yes", "on")


def _get(url, params, deadline):
    from data_engine import symbols
    return symbols._http_json(url, params=params, deadline=deadline, retries=2)


# ---------------------------------------------------------------- sources (each returns {base: {"funding", "oi"}} or raises)
def _from_binance(bases, deadline):
    """Per coin (small answers; the all-symbols list is ~600 rows and timed out on a slow line). At most 12 coins per refresh."""
    out = {}
    for b in sorted(bases)[:12]:
        if time.monotonic() > deadline - 1:
            break
        r = _get(_BINANCE_FUNDING, {"symbol": b + "USDT"}, deadline)       # 451/403 raises -> whole source skipped (caller)
        try:
            out[b] = {"funding": float(r.get("lastFundingRate")), "oi": None}
        except (TypeError, ValueError, AttributeError):
            continue
        try:                                                               # OI: info only
            if time.monotonic() < deadline - 1:
                out[b]["oi"] = float(_get(_BINANCE_OI, {"symbol": b + "USDT"}, deadline).get("openInterest"))
        except Exception:
            pass
    return out


def _from_okx(bases, deadline):
    out = {}
    for b in sorted(bases)[:12]:
        if time.monotonic() > deadline - 1:
            break
        try:
            d = _get(_OKX_FUNDING, {"instId": f"{b}-USDT-SWAP"}, deadline)
            row = (d.get("data") or [{}])[0]
            out[b] = {"funding": float(row.get("fundingRate")), "oi": None}
        except Exception:
            continue
    if out and time.monotonic() < deadline - 1:
        try:
            d = _get(_OKX_OI, {"instType": "SWAP"}, deadline)
            for row in d.get("data") or []:
                inst = str(row.get("instId") or "")
                if inst.endswith("-USDT-SWAP") and inst.split("-")[0] in out:
                    out[inst.split("-")[0]]["oi"] = float(row.get("oiCcy") or row.get("oi") or 0) or None
        except Exception:
            pass
    return out


def refresh(bases, now=None, sources=None):
    """Blocking refresh of the given coins (one deadline). Returns how many coins got a funding rate. Never raises."""
    now = time.time() if now is None else now
    deadline = time.monotonic() + DEADLINE_S
    order = sources or ([("okx", _from_okx), ("binance", _from_binance)] if _cloud() else [("binance", _from_binance), ("okx", _from_okx)])
    bases = {_base(b) for b in bases if b}
    got = {}
    for name, fn in order:
        if not bases - set(got):
            break
        if _state["blocked"].get(name, 0) > now:
            continue
        try:
            res = fn(bases - set(got), deadline)
            for b, v in res.items():
                got[b] = dict(v, source=name, at=now)
        except Exception as exc:
            code = getattr(getattr(exc, "response", None), "status_code", None)
            if code in (403, 451):
                _state["blocked"][name] = now + BLOCKED_SOURCE_S
            _state["last_error"] = f"{name}: {type(exc).__name__}{' ' + str(code) if code else ''}"
    with _lock:
        _cache.update(got)
        _state["last_refresh"] = now
    return len(got)


NETWORK_IN_TESTS = False            # tests never reach the network unless they opt in


def _refresh_bg(bases):
    if os.environ.get("PYTEST_CURRENT_TEST") and not NETWORK_IN_TESTS:
        return
    with _lock:
        if _state["refreshing"]:
            return
        _state["refreshing"] = True

    def run():
        try:
            refresh(bases)
        finally:
            with _lock:
                _state["refreshing"] = False
    threading.Thread(target=run, daemon=True, name="futures-filter").start()


def check(symbol, direction="long", now=None, background=True):
    """(ok, reason). Reads the cache only; a missing/stale entry starts a background refresh and ALLOWS (unknown -> allow)."""
    try:
        if str(direction or "long").lower() != "long":
            return True, ""
        now = time.time() if now is None else now
        b = _base(symbol)
        with _lock:
            _state["wanted"].add(b)
            e = _cache.get(b)
            wanted = set(_state["wanted"])
        if not e or now - e.get("at", 0) > CACHE_S:
            if background:
                _refresh_bg(wanted)
            return True, ""
        f = e.get("funding")
        block = _block()
        if f is not None and f == f and f >= block:
            oi = e.get("oi")
            return False, (f"d1_funding_high: {b} perpetual funding {f * 100:.3f}% per interval >= {block * 100:.2f}% "
                           f"(crowded longs; {e.get('source')}{', OI ' + format(oi, ',.0f') if oi else ''}): no new long")
    except Exception:
        pass
    return True, ""


def status():
    with _lock:
        return {"cached_coins": len(_cache), "last_refresh": _state["last_refresh"], "last_error": _state["last_error"],
                "blocked_sources": {k: v for k, v in _state["blocked"].items() if v > time.time()}, "threshold": _block()}


def _reset_for_tests():
    with _lock:
        _cache.clear()
        _state.update(refreshing=False, blocked={}, last_error="", last_refresh=0.0, wanted=set())
