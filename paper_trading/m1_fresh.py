"""Mobile P1 Part B: SEALED fresh market data for a future honest lockbox. Append-only. PAPER/RESEARCH only.

Every UTC day (after 00:10) the CLOSED 1d and 4h candles of the P12 research universe are fetched from Binance spot and appended to
market_candles_fresh (symbol, tf, open_time, o/h/l/c/v, source, fetched_at, checksum). Collection starts at 2026-11-05 (the first
day after the 2026-11-04 cut-off). A row is never overwritten: on conflict the FIRST row is kept and a different checksum is logged
in market_candles_fresh_conflicts. Renamed coins use the new exchange symbol but keep the research name (RNDR -> RENDER,
MATIC -> POL). Coins the exchange no longer lists are reported as gaps, not errors.

SEAL: read_fresh() is the ONLY reader. It raises FreshDataSealed unless BOTH env SINDHU_FRESH_UNSEAL=1 AND
docs/backtests/FRESH_UNSEAL.json names a pre-registration file whose sha256 matches its content. research/ and backtest code must not
query the table directly (tests/test_mobile_p1.py scans the code to prove it)."""
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone

START_DAY = "2026-11-05"
TFS = {"1d": 86400_000, "4h": 4 * 3600_000}
# The P12 research universe (research/p12/run.py COINS, same order). A test checks the two lists stay equal.
COINS = ("BTC ETH BNB XRP ADA DOGE SOL TRX DOT MATIC LINK LTC BCH AVAX UNI ATOM XLM ETC FIL NEAR ALGO VET ICP THETA EOS XTZ AAVE SAND MANA "
         "AXS FTM EGLD CHZ GRT KSM MKR SNX COMP YFI ZEC DASH NEO IOTA ONT QTUM BAT ENJ CRV 1INCH RUNE LUNA FTT HBAR APE SHIB FLOW KAVA "
         "ZIL ARB OP APT INJ SUI FET RNDR IMX LDO PEPE TIA AR STX GALA CAKE WAVES XMR").split()
RENAMED = {"RNDR": "RENDER", "MATIC": "POL"}
SOURCE = "binance-spot-klines"
UNSEAL_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "backtests", "FRESH_UNSEAL.json")
_ready = [None]


class FreshDataSealed(PermissionError):
    pass


def _conn():
    from data_engine import storage
    return storage.get_conn()


def _ident():
    try:
        from data_engine import db_backend, storage
        return "pg" if db_backend.IS_POSTGRES else str(storage.DB_PATH)
    except Exception:
        return "?"


def ensure():
    if _ready[0] == _ident():
        return
    with _conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS market_candles_fresh (symbol TEXT, tf TEXT, open_time BIGINT, open DOUBLE PRECISION, "
                  "high DOUBLE PRECISION, low DOUBLE PRECISION, close DOUBLE PRECISION, volume DOUBLE PRECISION, source TEXT, fetched_at TEXT, "
                  "checksum TEXT, PRIMARY KEY (symbol, tf, open_time))")
        c.execute("CREATE TABLE IF NOT EXISTS market_candles_fresh_conflicts (symbol TEXT, tf TEXT, open_time BIGINT, kept_checksum TEXT, "
                  "new_checksum TEXT, seen_at TEXT)")
    _ready[0] = _ident()


def exchange_symbol(coin):
    return RENAMED.get(coin, coin) + "USDT"


def checksum(row):
    """sha256 over the exact numbers the exchange returned (open_time, o, h, l, c, v, close_time)."""
    raw = "|".join(str(row[i]) for i in (0, 1, 2, 3, 4, 5, 6))
    return hashlib.sha256(raw.encode()).hexdigest()


def _start_ms():
    return int(datetime.strptime(START_DAY, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)


def _existing(c, coin, tf):
    rows = c.execute("SELECT open_time, checksum FROM market_candles_fresh WHERE symbol = ? AND tf = ?", (coin, tf)).fetchall()
    return {int(r[0]): r[1] for r in rows}


def collect(now=None, get_klines=None, coins=None):
    """Append CLOSED candles from START_DAY up to now. Returns {"added": n, "conflicts": n, "unavailable": [...]}. Idempotent."""
    ensure()
    now = now or datetime.now(timezone.utc)
    now_ms = int(now.timestamp() * 1000)
    if get_klines is None:
        from data_engine import binance_public as binance_client   # US-safe host (Render Oregon)
        get_klines = binance_client.get_klines
    added = conflicts = 0
    unavailable = []
    stamp = now.isoformat()
    for coin in (coins or COINS):
        for tf, step in TFS.items():
            with _conn() as c:
                have = _existing(c, coin, tf)
            if have and max(have) + 2 * step > now_ms:
                continue                                    # nothing new can be closed yet
            since = max(have) - step if have else _start_ms()   # re-read the last two kept candles: a changed one is logged as a conflict
            try:
                rows = get_klines(exchange_symbol(coin), tf, start_time_ms=since, limit=1000) or []
            except Exception:
                rows = []
            closed = [r for r in rows if int(r[6]) < now_ms and int(r[0]) >= _start_ms()]
            if not closed:
                if tf == "1d" and not have:
                    unavailable.append(coin)
                continue
            with _conn() as c:
                for r in closed:
                    ot, ck = int(r[0]), checksum(r)
                    if ot in have:
                        if have[ot] != ck:
                            c.execute("INSERT INTO market_candles_fresh_conflicts (symbol, tf, open_time, kept_checksum, new_checksum, seen_at) "
                                      "VALUES (?,?,?,?,?,?)", (coin, tf, ot, have[ot], ck, stamp))
                            conflicts += 1
                        continue
                    c.execute("INSERT INTO market_candles_fresh (symbol, tf, open_time, open, high, low, close, volume, source, fetched_at, checksum) "
                              "VALUES (?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT (symbol, tf, open_time) DO NOTHING",
                              (coin, tf, ot, float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5]), SOURCE, stamp, ck))
                    added += 1
    try:
        from paper_trading import m1_watch
        m1_watch.kv_set("fresh_last_run", {"at": stamp, "added": added, "conflicts": conflicts, "unavailable": unavailable})
    except Exception:
        pass
    return {"added": added, "conflicts": conflicts, "unavailable": unavailable}


def gap_report(now=None):
    """Coins whose daily series does not reach yesterday, and missing days inside each series (manifest level, no prices)."""
    ensure()
    now = now or datetime.now(timezone.utc)
    want_last = int(datetime.strptime((now - timedelta(days=1)).strftime("%Y-%m-%d"), "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)
    with _conn() as c:
        rows = c.execute("SELECT symbol, open_time FROM market_candles_fresh WHERE tf = '1d'").fetchall()
    by = {}
    for s, t in rows:
        by.setdefault(s, set()).add(int(t))
    gaps, ok = [], 0
    for coin in COINS:
        have = by.get(coin, set())
        expect = set(range(_start_ms(), want_last + 1, TFS["1d"]))
        missing = expect - have
        if missing:
            gaps.append(f"{coin}({len(missing)}d)")
        else:
            ok += 1
    return {"coins_total": len(COINS), "coins_ok": ok, "gaps": gaps, "rows_1d": len(rows)}


def last_candle_day():
    ensure()
    with _conn() as c:
        r = c.execute("SELECT MAX(open_time) FROM market_candles_fresh WHERE tf = '1d' AND symbol = 'BTC'").fetchone()
    if not r or r[0] is None:
        return None
    return datetime.fromtimestamp(int(r[0]) / 1000, tz=timezone.utc).strftime("%Y-%m-%d")


def manifest():
    """Counts and a content hash per symbol/tf (no prices): safe to show and to put in the backup."""
    ensure()
    with _conn() as c:
        rows = c.execute("SELECT symbol, tf, open_time, checksum FROM market_candles_fresh ORDER BY symbol, tf, open_time").fetchall()
    out = {}
    for s, tf, ot, ck in rows:
        e = out.setdefault(f"{s}:{tf}", {"rows": 0, "first": int(ot), "last": int(ot), "h": hashlib.sha256()})
        e["rows"] += 1; e["last"] = int(ot); e["h"].update(ck.encode())
    return {k: {"rows": v["rows"], "first": v["first"], "last": v["last"], "sha256": v["h"].hexdigest()} for k, v in out.items()}


# ------------------------------------------------------------------ the seal
def unseal_status():
    """(allowed, reason). Allowed only with env SINDHU_FRESH_UNSEAL=1 AND a registered pre-registration whose sha256 matches."""
    if os.environ.get("SINDHU_FRESH_UNSEAL") != "1":
        return False, "sealed: env SINDHU_FRESH_UNSEAL is not 1"
    try:
        reg = json.load(open(UNSEAL_FILE, encoding="utf-8"))
        root = os.path.dirname(os.path.dirname(UNSEAL_FILE))
        path = os.path.join(os.path.dirname(root), reg["prereg_file"])
        data = open(path, "rb").read().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != reg["prereg_sha256"]:
            return False, "sealed: pre-registration hash does not match FRESH_UNSEAL.json"
        return True, f"unsealed for {reg['prereg_file']}"
    except FileNotFoundError:
        return False, "sealed: no docs/backtests/FRESH_UNSEAL.json"
    except Exception as e:
        return False, f"sealed: unseal file invalid ({type(e).__name__})"


def read_fresh(symbol, tf="1d"):
    """The ONLY way to read fresh candles. Raises FreshDataSealed while sealed."""
    ok, why = unseal_status()
    if not ok:
        raise FreshDataSealed(why)
    ensure()
    with _conn() as c:
        return c.execute("SELECT open_time, open, high, low, close, volume FROM market_candles_fresh WHERE symbol = ? AND tf = ? ORDER BY open_time",
                         (symbol, tf)).fetchall()
