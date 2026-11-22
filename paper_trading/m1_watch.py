"""Mobile P1 Part A: heartbeat, daily checks, de-duplicated owner alerts, missed-day backfill and the /api/system/health snapshot.

READ-ONLY around trading: nothing here places an order, changes a wallet, a gate, a strategy or a frozen config. The only write
outside this module's own tables is the p13 shadow backfill, which calls the UNCHANGED p13_shadow.run_daily() for a past UTC day with
CLOSED candles only (same code, same rules), and logs every backfilled row in m1_backfill_log (existing rows are never edited).

Tables (created on first use, same backend as everything else via data_engine.storage):
  m1_kv(k PRIMARY KEY, v)              small state: last heartbeat, last summary day, last error sequence, ...
  m1_alerts(code PRIMARY KEY, ...)     one row per problem type; resolved_at set when it is fixed (then a recovery message)
  m1_backfill_log(day, key, reason, backfilled_at)
Alerts: Telegram to the owner's private chat (env OWNER_CHAT_ID, else the saved personal chat). A new problem is sent once, then a
reminder at most every 6 hours, then one recovery message. Daily "All OK" summary at 03:00 UTC (08:00 PKT). UTC everywhere.
Kill switch: env SINDHU_M1_WATCH_OFF=1 stops the background thread (the endpoints still answer)."""
import json
import os
import threading
import time
from datetime import datetime, timedelta, timezone

PKT = timezone(timedelta(hours=5))
REMIND_S = 6 * 3600
TICK_S = 10 * 60
SUMMARY_HOUR_UTC = 3            # 08:00 PKT
TRACKER_GRACE_MIN = 60          # the tracker writes after 00:02 UTC; we only call it missing after 01:00 UTC
SCAN_STALE_MIN = 30
KNOWN_HARMLESS = ("CoinGecko", "coingecko")
_lock = threading.RLock()
_ready = [None]


def now_utc():
    return datetime.now(timezone.utc)


def pkt_text(dt):
    if dt is None:
        return None
    if isinstance(dt, str):
        dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return f"{dt:%Y-%m-%d %H:%M} UTC ({dt.astimezone(PKT):%H:%M} PKT)"


# ------------------------------------------------------------------ storage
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
    ident = _ident()
    if _ready[0] == ident:
        return
    with _conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS m1_kv (k TEXT PRIMARY KEY, v TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS m1_alerts (code TEXT PRIMARY KEY, title TEXT, detail TEXT, opened_at TEXT, last_sent_at TEXT, "
                  "sends INTEGER, resolved_at TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS m1_backfill_log (day TEXT, key TEXT, reason TEXT, backfilled_at TEXT)")
    _ready[0] = ident


def kv_get(k, default=None):
    ensure()
    with _conn() as c:
        r = c.execute("SELECT v FROM m1_kv WHERE k = ?", (k,)).fetchone()
    if not r:
        return default
    try:
        return json.loads(r[0])
    except Exception:
        return default


def kv_set(k, v):
    ensure()
    with _conn() as c:
        c.execute("INSERT INTO m1_kv (k, v) VALUES (?, ?) ON CONFLICT (k) DO UPDATE SET v = excluded.v", (k, json.dumps(v)))


def _rows(sql, params=()):
    ensure()
    with _conn() as c:
        cur = c.execute(sql, params)
        cols = [d[0] for d in cur.description] if cur.description else []
        return [dict(zip(cols, r)) for r in cur.fetchall()]


def _exec(sql, params=()):
    ensure()
    with _conn() as c:
        c.execute(sql, params)


# ------------------------------------------------------------------ heartbeat
def heartbeat(source="internal", now=None):
    now = now or now_utc()
    kv_set("last_heartbeat", {"at": now.isoformat(), "source": str(source)[:20]})
    if source == "cron":                       # Mobile P2: shows whether the owner's pg_cron / cron-job.org ping is reaching us
        kv_set("last_cron", {"at": now.isoformat()})
    return now.isoformat()


# ------------------------------------------------------------------ checks (each returns (ok, detail); never raises)
def check_tracker(now):
    """Today's S-A-vt shadow record exists (only judged after 01:00 UTC)."""
    if os.environ.get("SINDHU_P13_SHADOW_OFF") == "1":
        return True, "tracker switched off by SINDHU_P13_SHADOW_OFF (owner choice)"
    if now.hour * 60 + now.minute < TRACKER_GRACE_MIN:
        return True, "before 01:00 UTC, not judged yet"
    from paper_trading import p13_shadow as sh
    sh.ensure()
    day = now.strftime("%Y-%m-%d")
    if sh.has_day(day):
        return True, f"record for {day} present"
    with _conn() as c:
        r = c.execute("SELECT MAX(day) FROM p13_shadow").fetchone()
    last = r[0] if r else None
    if last is None and day <= "2026-11-19" and now.hour < 2:
        return True, "tracker has not written its first record yet"
    return False, f"no shadow-tracker record for {day} (last record: {last or 'none'})"


def check_main_wallet(now):
    """MAIN_WALLET readable and the engine scanning (last scan < 30 min)."""
    from paper_trading import wallet, ops_watch
    s = wallet.summary()
    hf = ops_watch.health_fields()
    if hf.get("engine_running") is False:
        return False, "paper engine is not running (no scans)"
    last = hf.get("last_scan_utc")
    if last:
        try:
            t = datetime.fromisoformat(str(last).replace("Z", "+00:00").replace(" UTC", ""))
            if t.tzinfo is None:
                t = t.replace(tzinfo=timezone.utc)
            age = (now - t).total_seconds() / 60
            if age > SCAN_STALE_MIN:
                return False, f"last scan {age:.0f} min ago"
        except Exception:
            pass
    return True, f"MAIN cash {s.get('cash')}, open {s.get('open_positions')}"


def check_errors(now):
    """New ERROR / Traceback lines since the last check (the known CoinGecko HTTPError fallback is ignored)."""
    from paper_trading import log_volume
    seq = int(kv_get("last_error_seq", 0) or 0)
    new = log_volume.errors_since(seq)
    if new:
        kv_set("last_error_seq", new[-1][0])
    if new and new[-1][0] < seq:          # process restarted: the sequence starts again
        pass
    real = [e for e in new if not any(k in e[2] for k in KNOWN_HARMLESS)]
    if real:
        return False, f"{len(real)} new ERROR line(s); latest: {redact(real[-1][2])[:140]}"
    return True, "no new ERROR lines"


def redact(text):
    try:
        from paper_trading import alerts_v3
        return alerts_v3.redact_text(text)
    except Exception:
        return "(hidden)"


def check_market_data(now, klines=None):
    """The latest CLOSED daily BTC candle is yesterday's (checked after 00:10 UTC)."""
    if now.hour == 0 and now.minute < 10:
        return True, "before 00:10 UTC, not judged yet"
    if klines is None:
        from data_engine import binance_public as binance_client   # US-safe host (Render Oregon)
        klines = binance_client.get_klines("BTCUSDT", "1d", limit=3)
    now_ms = int(now.timestamp() * 1000)
    closed = [r for r in klines or [] if int(r[6]) < now_ms]
    if not closed:
        return False, "no closed daily candle returned"
    last_open = datetime.fromtimestamp(int(closed[-1][0]) / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
    want = (now - timedelta(days=1)).strftime("%Y-%m-%d")
    return (last_open == want), f"latest closed 1d candle {last_open} (expected {want})"


def check_deploy(now):
    """Running commit equals SINDHU_EXPECTED_COMMIT when the owner set one; otherwise it is only reported."""
    running = (os.environ.get("RENDER_GIT_COMMIT") or "")[:7] or "local"
    want = (os.environ.get("SINDHU_EXPECTED_COMMIT") or "").strip()[:7]
    if want and want != running:
        return False, f"running {running}, expected {want}"
    return True, f"running {running}" + ("" if want else " (no expected commit set)")


def check_security(now):
    """Mobile P2: every public table keeps Row Level Security on (Supabase Data API lock-down, docs/SECURITY_RLS.md)."""
    from data_engine import db_backend
    if not db_backend.IS_POSTGRES:
        return True, "local database: not applicable"
    with _conn() as c:
        r = c.execute("SELECT count(*) FROM pg_tables WHERE schemaname = 'public' AND NOT rowsecurity").fetchone()
    off = int(r[0] if r else 0)
    if off:
        return False, f"{off} public table(s) without RLS: run sql/rls_v2_lockdown.sql (Data API rights are still revoked)"
    return True, "RLS on for every public table"


CHECKS = [("tracker", "Shadow tracker record missing", check_tracker), ("main", "MAIN wallet / engine problem", check_main_wallet),
          ("errors", "New ERROR logs", check_errors), ("data", "Market data not fresh", check_market_data),
          ("deploy", "Unexpected deploy commit", check_deploy),
          ("security", "Database table without RLS", check_security)]


def run_checks(now=None, only=None):
    now = now or now_utc()
    out = []
    for code, title, fn in CHECKS:
        if only and code not in only:
            continue
        try:
            ok, detail = fn(now)
        except Exception as e:
            ok, detail = False, f"check failed: {type(e).__name__}"
        out.append({"code": code, "title": title, "ok": bool(ok), "detail": detail})
    return out


# ------------------------------------------------------------------ alerts (dedupe + reminder + recovery)
def _send_default(text):
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return {"ok": False, "error": "tests never send"}
    from paper_trading import telegram_bot
    return telegram_bot.send_private_message(text)


def owner_chat_note():
    return None if (os.environ.get("OWNER_CHAT_ID") or "").strip() else "OWNER_CHAT_ID missing: alerts go to the saved personal chat (if any)"


def process_alerts(results, now=None, send=None):
    """Returns the list of messages sent (or that would be sent). Same problem -> one alert, then a reminder at most every 6 h."""
    now = now or now_utc()
    send = send or _send_default
    sent = []
    open_rows = {r["code"]: r for r in _rows("SELECT * FROM m1_alerts")}
    for r in results:
        row = open_rows.get(r["code"])
        is_open = row is not None and not row.get("resolved_at")
        if not r["ok"]:
            if not is_open:
                msg = f"⚠️ SINDHU: {r['title']}\n{redact(r['detail'])}\n{pkt_text(now)}"
                _exec("DELETE FROM m1_alerts WHERE code = ?", (r["code"],))
                _exec("INSERT INTO m1_alerts (code, title, detail, opened_at, last_sent_at, sends, resolved_at) VALUES (?,?,?,?,?,?,NULL)",
                      (r["code"], r["title"], r["detail"][:300], now.isoformat(), now.isoformat(), 1))
                send(msg); sent.append(msg)
            else:
                last = datetime.fromisoformat(row["last_sent_at"])
                if (now - last).total_seconds() >= REMIND_S:
                    msg = f"⏰ SINDHU reminder: {r['title']} (still open since {pkt_text(row['opened_at'])})\n{redact(r['detail'])}"
                    _exec("UPDATE m1_alerts SET last_sent_at = ?, sends = sends + 1, detail = ? WHERE code = ?", (now.isoformat(), r["detail"][:300], r["code"]))
                    send(msg); sent.append(msg)
                else:
                    _exec("UPDATE m1_alerts SET detail = ? WHERE code = ?", (r["detail"][:300], r["code"]))
        elif is_open:
            msg = f"✅ SINDHU recovered: {r['title']} is fixed ({redact(r['detail'])}). {pkt_text(now)}"
            _exec("UPDATE m1_alerts SET resolved_at = ? WHERE code = ?", (now.isoformat(), r["code"]))
            send(msg); sent.append(msg)
    return sent


def open_alerts():
    return [{"code": r["code"], "title": r["title"], "detail": redact(r.get("detail") or ""), "since": pkt_text(r["opened_at"])}
            for r in _rows("SELECT * FROM m1_alerts WHERE resolved_at IS NULL")]


# ------------------------------------------------------------------ A4 missed-day backfill (closed candles, unchanged live code)
def _fetch_for_day(day, klines_by_asset):
    """A fetch() for p13_shadow.run_daily that sees the market exactly as it was at 00:30 UTC on `day`: closes of the days before, open of `day`."""
    import pandas as pd
    d0 = int(datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)

    def fetch():
        cl, opens = {}, {}
        for a in ("BTC", "ETH"):
            rows = klines_by_asset.get(a) or []
            s = {pd.Timestamp(int(r[0]), unit="ms"): float(r[4]) for r in rows if int(r[6]) < d0}
            if len(s) < 250:
                return None
            for r in rows:
                if int(r[0]) == d0:
                    opens[a] = float(r[1])
            cl[a] = pd.Series(s)
        if len(opens) < 2:
            return None
        return pd.DataFrame(cl), opens, day
    return fetch


def backfill_missing(now=None, klines_by_asset=None, max_days=30, send=None):
    """Fill tracker days between the last record and today, oldest first, with the SAME run_daily(). Stops at the first day it cannot
    compute. Never edits an existing row. Returns the list of backfilled days."""
    from paper_trading import p13_shadow as sh
    if os.environ.get("SINDHU_P13_SHADOW_OFF") == "1":
        return []
    now = now or now_utc()
    sh.ensure()
    with _conn() as c:
        r = c.execute("SELECT MAX(day) FROM p13_shadow").fetchone()
    last = r[0] if r else None
    if not last:
        return []
    today = now.strftime("%Y-%m-%d")
    d = datetime.strptime(last, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(days=1)
    days = []
    while d.strftime("%Y-%m-%d") < today and len(days) < max_days:
        days.append(d.strftime("%Y-%m-%d")); d += timedelta(days=1)
    if not days:
        return []
    if klines_by_asset is None:
        from data_engine import binance_public as binance_client   # US-safe host (Render Oregon)
        klines_by_asset = {a: binance_client.get_klines(a + "USDT", "1d", limit=500) for a in ("BTC", "ETH")}
    done = []
    for day in days:
        at = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(minutes=30)
        res = sh.run_daily(now=at, fetch=_fetch_for_day(day, klines_by_asset))
        if res.get("status") != "recorded":
            break
        stamp = now_utc().isoformat()
        for key in sh.keys():
            _exec("INSERT INTO m1_backfill_log (day, key, reason, backfilled_at) VALUES (?,?,?,?)",
                  (day, key, "missed live run (service asleep or down); computed from closed candles with the unchanged live code", stamp))
        done.append(day)
    if done:
        (send or _send_default)(f"ℹ️ SINDHU: shadow tracker backfilled {len(done)} missed day(s): {', '.join(done)} "
                                f"(closed candles, same live rules, marked backfilled).")
    return done


def backfilled_days():
    return sorted({r["day"] for r in _rows("SELECT day FROM m1_backfill_log")})


# ------------------------------------------------------------------ daily summary + tick
def daily_summary(now=None, send=None, results=None):
    now = now or now_utc()
    day = now.strftime("%Y-%m-%d")
    if now.hour < SUMMARY_HOUR_UTC or kv_get("last_summary_day") == day:
        return None
    results = results if results is not None else run_checks(now)
    bad = [r for r in results if not r["ok"]]
    lines = ["✅ SINDHU daily check: All OK" if not bad else f"⚠️ SINDHU daily check: {len(bad)} problem(s)"]
    for r in bad:
        lines.append(f"- {r['title']}: {redact(r['detail'])}")
    try:
        from paper_trading import m1_fresh
        g = m1_fresh.gap_report(now)
        lines.append(f"Fresh data: {g['coins_ok']}/{g['coins_total']} coins up to date" + (f", gaps: {', '.join(g['gaps'][:8])}" if g["gaps"] else ""))
    except Exception:
        pass
    try:
        from paper_trading import m1_backup
        lb = m1_backup.last_backup()
        lines.append(f"Last backup: {pkt_text(lb['created_at']) if lb else 'none yet'}")
    except Exception:
        pass
    lines.append(pkt_text(now))
    msg = "\n".join(lines)
    (send or _send_default)(msg)
    kv_set("last_summary_day", day)
    return msg


def tick(now=None, send=None):
    """One heartbeat round: record the heartbeat, run checks, alert, maybe the daily summary, fresh data and the weekly backup."""
    now = now or now_utc()
    with _lock:
        heartbeat("tick", now)
        results = run_checks(now)
        process_alerts(results, now, send)
        kv_set("last_check", {"at": now.isoformat(), "results": results})
        for name, fn in (("fresh", _maybe_fresh), ("backup", _maybe_backup), ("lab", _maybe_lab), ("grand", _maybe_grand)):
            try:
                fn(now)
            except Exception as e:
                kv_set(f"last_{name}_error", {"at": now.isoformat(), "error": type(e).__name__})
        try:
            daily_summary(now, send, results)
        except Exception:
            pass
        if not os.environ.get("PYTEST_CURRENT_TEST"):
            try:                                   # keep the phone's slow screens (School ~2 min cold) ready
                from sindhu_web.api import mobile_v1
                mobile_v1.warm()
            except Exception:
                pass
        return results


def _maybe_fresh(now):
    from paper_trading import m1_fresh
    if now.hour * 60 + now.minute >= 10 and kv_get("fresh_day") != now.strftime("%Y-%m-%d"):
        m1_fresh.collect(now)
        kv_set("fresh_day", now.strftime("%Y-%m-%d"))


def _maybe_lab(now):
    """Mobile P3: the five backtest-bucket LAB wallets (snapshot once, hourly equity point). Own tables only, fail-soft inside."""
    from paper_trading import lab_buckets
    lab_buckets.tick(now)


def _maybe_grand(now):
    """Grand plan Phase 2: decay monitor, MAIN shadow breakers, data quality, market signals, monthly restore drill. Own tables only."""
    if os.environ.get("PYTEST_CURRENT_TEST") and not os.environ.get("SINDHU_TEST_GRAND_TICK"):
        return
    from paper_trading import grand_risk
    grand_risk.tick(now)


def _maybe_backup(now):
    from paper_trading import m1_backup
    lb = m1_backup.last_backup()
    if not lb:                                                   # first run on a new server: one backup right away
        m1_backup.run_backup(now, kind="initial")
        return
    if now.weekday() == 6 and now.hour >= 1:                     # Sunday after 01:00 UTC
        if not lb or (now - datetime.fromisoformat(lb["created_at"])).days >= 6:
            m1_backup.run_backup(now, kind="weekly")


# ------------------------------------------------------------------ health snapshot (owner web + mobile app)
def health(now=None):
    now = now or now_utc()
    hb = kv_get("last_heartbeat") or {}
    try:
        with _conn() as c:
            r = c.execute("SELECT MAX(day) FROM p13_shadow").fetchone()
        last_rec = r[0] if r else None
    except Exception:
        last_rec = None
    try:
        from paper_trading import m1_fresh
        last_candle = m1_fresh.last_candle_day()
    except Exception:
        last_candle = None
    try:
        from paper_trading import m1_backup
        lb = m1_backup.last_backup()
    except Exception:
        lb = None
    chk = kv_get("last_check") or {}
    return {"service_up": True, "now": now.isoformat(), "now_text": pkt_text(now),
            "last_heartbeat": hb.get("at"), "last_heartbeat_text": pkt_text(hb.get("at")) if hb.get("at") else None,
            "last_tracker_record": last_rec, "backfilled_days": backfilled_days(), "last_fresh_candle": last_candle,
            "last_backup": ({"at": lb["created_at"], "text": pkt_text(lb["created_at"]), "ok": lb.get("ok"), "kind": lb.get("kind")} if lb else None),
            "open_alerts": open_alerts(), "last_check": {"at": chk.get("at"), "results": chk.get("results") or []},
            "deploy_commit": (os.environ.get("RENDER_GIT_COMMIT") or "")[:7] or "local", "owner_chat_note": owner_chat_note(),
            "cron": _cron_status(now), "research_daily": _research_daily(now),
            "paper_only": True}


def _research_daily(now):
    try:
        from paper_trading import ggm_daily_fwd
        return ggm_daily_fwd.status(now)
    except Exception:
        return None


def _cron_status(now):
    last = (kv_get("last_cron") or {}).get("at")
    if not last:
        return {"configured": False, "last": None, "text": "not set up yet (docs/CRON_SETUP.md)"}
    age = (now - datetime.fromisoformat(last)).total_seconds() / 60
    return {"configured": True, "last": last, "last_text": pkt_text(last), "ok": age < 30, "text": f"last ping {age:.0f} min ago"}


# ------------------------------------------------------------------ thread
_started = [False]


def _loop():
    time.sleep(120)
    while True:
        try:
            tick()
        except Exception:
            pass
        time.sleep(TICK_S)


def start_thread():
    if _started[0] or os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("SINDHU_M1_WATCH_OFF") == "1":
        return False
    _started[0] = True
    threading.Thread(target=_loop, daemon=True, name="m1-watch").start()
    return True
