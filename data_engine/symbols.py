import re

from data_engine.coingecko_client import get_top_market_cap_coins
from data_engine.config import NUM_COINS, QUOTE_ASSET

# Leveraged tokens, stablecoins, and commodity-backed tokens we don't want in
# a "50 coins" crypto list, plus anything whose ticker isn't plain latin
# alphanumerics (rules out oddities like a symbol using Chinese characters as
# its base asset). Applied the same way regardless of which exchange the
# symbol came from.
_LEVERAGED_SUFFIXES = ("UP", "DOWN", "BULL", "BEAR")
_TICKER_RE = re.compile(r"^[A-Z0-9]+$")
_NON_CRYPTO_ASSETS = {
    "USDC", "FDUSD", "TUSD", "USDP", "DAI", "BUSD", "EUR", "GBP", "TRY", "AEUR",
    "RLUSD", "USD1", "USDE", "PYUSD", "USDX", "FRAX", "GUSD", "LUSD", "USTC",
    "USDS", "BFUSD",  # stablecoins
    "XAUT", "PAXG",  # gold-backed, not crypto price action
}


def _filter_tradeable(raw_tradeable):
    return {
        base: symbol
        for base, symbol in raw_tradeable.items()
        if not base.endswith(_LEVERAGED_SUFFIXES)
        and base not in _NON_CRYPTO_ASSETS
        and _TICKER_RE.match(base)
    }


def pick_top_symbols(exchange_client, n=NUM_COINS, quote=QUOTE_ASSET, tradeable=None):
    """Top n real cryptocurrencies (ranked by CoinGecko market cap) that also
    trade as a spot pair against `quote` on `exchange_client`. Market cap
    ranking (rather than raw 24h volume) avoids pulling in stablecoins,
    tokenized stocks/commodities, and volume-spiking new listings.

    `tradeable` can be passed in already-fetched (e.g. by the cloud exchange
    failover's own health-check call in data_engine.exchanges.registry) to
    avoid a second, redundant get_tradeable_symbols() call against the
    exchange every tick.

    Urgent bug fix, 2026-09-08: CoinGecko's free tier confirmed live to
    sustain 429 (Too Many Requests) from Render's shared/datacenter IP for
    40+ minutes straight, with zero successful calls in that whole window
    -- caching alone (data_engine.coingecko_client's own fix) cannot help
    when there has never even been ONE successful call to cache. Rather
    than leave every tick permanently stuck with zero symbols whenever
    CoinGecko's free tier is unavailable, a failure here falls back to
    ranking the exact same already-tradeable/filtered symbols by the
    exchange's own real 24h quote volume instead of market cap -- a
    different but still real, still honest liquidity signal, not a
    fabricated one."""
    if tradeable is None:
        tradeable = exchange_client.get_tradeable_symbols(quote)
    tradeable = _filter_tradeable(tradeable)

    try:
        coins = get_top_market_cap_coins(limit=max(n * 4, 200))
    except Exception:
        # Master plan V4 V3-CG: CoinGecko (and its own saved lists) unavailable -> rank by real 24h quote volume (the active
        # exchange first, then Binance, then OKX); if every source fails, the last good universe saved in the DB / on disk.
        picked = _pick_top_symbols_by_exchange_volume(exchange_client, tradeable, n, quote)
        if picked:
            _save_last_good(picked, tradeable, quote, "volume")
            return picked
        return _last_good_for(tradeable, n, quote)

    seen_base = set()
    picked = []
    for coin in coins:
        base = coin["symbol"].upper()
        if base in seen_base or base in _NON_CRYPTO_ASSETS or base not in tradeable:
            continue
        seen_base.add(base)
        picked.append(tradeable[base])
        if len(picked) >= n:
            break

    if picked:
        _save_last_good(picked, tradeable, quote, "coingecko")
    return picked


# ----------------------------------------------------------------------------- V4 V3-CG: volume ranking fallback
_EXTRA_VOLUME_EXCHANGES = ("binance", "okx")     # tried after the active exchange's own tickers (Binance skipped on Cloud: 451)
_VOLUME_TIMEOUT = (5.0, 10.0)                    # (connect, read) seconds per request
_VOLUME_DEADLINE_S = 25.0                        # all volume sources together
_EXTRA_LEVERAGED_RE = re.compile(r"\d+[LS]$")    # 3L/3S/5L/5S style leveraged tokens (OKX/Gate naming)
_BINANCE_TICKER_URL = "https://api.binance.com/api/v3/ticker/24hr"
_OKX_TICKER_URL = "https://www.okx.com/api/v5/market/tickers"


def _base_of(symbol, quote):
    s = str(symbol or "").upper()
    if "/" in s:
        b, q = s.split("/", 1)
        return b if q.split(":")[0] == quote else None
    if "-" in s:
        b, q = s.split("-", 1)
        return b if q == quote else None
    return s[: -len(quote)] if s.endswith(quote) and len(s) > len(quote) else None


def _http_json(url, params=None, deadline=None, retries=2, sleep=None):
    import time as _t
    import requests
    sleep = sleep or _t.sleep
    last = None
    for attempt in range(retries):
        left = (deadline - _t.monotonic()) if deadline else _VOLUME_TIMEOUT[1]
        if left <= 0.5:
            break
        try:
            r = requests.get(url, params=params, timeout=(min(_VOLUME_TIMEOUT[0], left), min(_VOLUME_TIMEOUT[1], left)),
                             headers={"User-Agent": "sindhu-paper-trading/1.0"})
        except Exception as exc:          # timeout / connection: one more try inside the deadline
            last = exc
            continue
        if r.status_code == 429 or r.status_code >= 500:
            last = RuntimeError(f"HTTP {r.status_code}")
            sleep(min(2.0 * (attempt + 1), max(0.0, left - 1)))
            continue
        r.raise_for_status()              # 403/451 geo-block and other 4xx: permanent, not retried
        return r.json()
    raise last or RuntimeError("deadline reached")


def _binance_volumes(quote, deadline):
    out = {}
    for t in _http_json(_BINANCE_TICKER_URL, deadline=deadline) or []:
        b = _base_of(t.get("symbol"), quote)
        if b:
            try:
                out[b] = float(t.get("quoteVolume") or 0)
            except (TypeError, ValueError):
                pass
    return out


def _okx_volumes(quote, deadline):
    out = {}
    data = (_http_json(_OKX_TICKER_URL, params={"instType": "SPOT"}, deadline=deadline) or {}).get("data") or []
    for t in data:
        b = _base_of(t.get("instId"), quote)
        if b:
            try:
                out[b] = float(t.get("volCcy24h") or 0)       # SPOT: 24h volume in the quote currency
            except (TypeError, ValueError):
                pass
    return out


_VOLUME_FETCHERS = {"binance": _binance_volumes, "okx": _okx_volumes}


def _client_volumes(exchange_client, quote):
    tickers = exchange_client.get_tickers(quote)
    out = {}
    for sym, t in (tickers or {}).items():
        b = _base_of(sym, quote)
        v = (t or {}).get("volume")
        if b and v:
            out[b] = float(v)
    return out


def _rank(volumes, tradeable_by_base, n):
    ranked = sorted(((v, b) for b, v in volumes.items()
                     if v and b in tradeable_by_base and not _EXTRA_LEVERAGED_RE.search(b)), key=lambda x: -x[0])
    return [tradeable_by_base[b] for _, b in ranked[:n]]


def _volume_sources(exchange_client):
    yield "active", lambda q, d: _client_volumes(exchange_client, q)
    active_id = str(getattr(exchange_client, "id", "") or "").lower()
    try:
        from data_engine.config import env_flag, CLOUD_BLOCKED_EXCHANGES
        blocked = CLOUD_BLOCKED_EXCHANGES if env_flag("SINDHU_CLOUD_MODE") else ()
    except Exception:
        blocked = ()
    for ex in _EXTRA_VOLUME_EXCHANGES:
        if ex != active_id and ex not in blocked and ex in _VOLUME_FETCHERS:
            yield ex, _VOLUME_FETCHERS[ex]


def _pick_top_symbols_by_exchange_volume(exchange_client, tradeable, n, quote):
    """CoinGecko-unavailable fallback -- see pick_top_symbols's own docstring. Ranks the already-filtered tradeable symbols
    (stablecoins / leveraged tokens removed) by real 24h quote volume from the first source that answers: the active exchange's
    own tickers, then Binance, then OKX, all within one deadline. Never raises; [] when every source fails."""
    import time as _t
    deadline = _t.monotonic() + _VOLUME_DEADLINE_S
    by_base = {str(b).upper(): s for b, s in tradeable.items()}
    for name, fetch in _volume_sources(exchange_client):
        if _t.monotonic() >= deadline:
            break
        try:
            picked = _rank(fetch(quote, deadline), by_base, n)
        except Exception as exc:
            _log_once(f"volume-{name}", f"[coin-universe] {name} 24h volume ranking failed ({type(exc).__name__})")
            continue
        if picked:
            if name != "active":
                _log_once(f"volume-used-{name}", f"[coin-universe] CoinGecko unavailable; coins ranked by {name} 24h volume")
            return picked
    return []


# ----------------------------------------------------------------------------- V4 V3-CG: last good universe (DB on Cloud)
_LAST_GOOD_KEY = "coin_universe_last_good"
_LAST_GOOD_FILE = "coin_universe_last_good.json"
_LAST_GOOD_SAVE_EVERY_S = 1800
_last_saved = {"at": 0.0, "bases": None}


def _log_once(key, msg):
    try:
        from paper_trading import log_dedup
        log_dedup.maybe_log(print, key, RuntimeError(key), msg, every=1800)
    except Exception:
        pass


def _save_last_good(picked, tradeable, quote, source):
    """cloud_settings on Postgres (survives Render restarts), data/config locally. Written when the list changes or every
    30 min at most. Never raises."""
    import time as _t
    try:
        rev = {v: k for k, v in tradeable.items()}
        bases = [str(rev.get(s) or _base_of(s, quote) or s).upper() for s in picked]
        now = _t.monotonic()
        if bases == _last_saved["bases"] and now - _last_saved["at"] < _LAST_GOOD_SAVE_EVERY_S:
            return
        from data_engine import config as base_config
        base_config.save_persistent(_LAST_GOOD_KEY, _LAST_GOOD_FILE, {
            "quote": quote, "bases": bases, "source": source,
            "saved_at_utc": _t.strftime("%Y-%m-%dT%H:%M:%SZ", _t.gmtime())})
        _last_saved.update(at=now, bases=bases)
    except Exception:
        pass


def load_last_good():
    """The last good coin universe {quote, bases, source, saved_at_utc}, or None. Never raises."""
    try:
        from data_engine import config as base_config
        d = base_config.load_persistent(_LAST_GOOD_KEY, _LAST_GOOD_FILE, {})
        return d if d.get("bases") else None
    except Exception:
        return None


def _last_good_for(tradeable, n, quote):
    d = load_last_good()
    if not d or d.get("quote") not in (None, quote):
        return []
    by_base = {str(b).upper(): s for b, s in tradeable.items()}
    out = [by_base[b] for b in d["bases"] if b in by_base][:n]
    if out:
        _log_once("coin-universe-last-good", f"[coin-universe] every ranking source failed; using the last good list "
                                             f"({d.get('source')}, saved {d.get('saved_at_utc')})")
    return out
