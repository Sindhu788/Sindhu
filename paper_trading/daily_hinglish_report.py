"""Master plan V4 U1 + U3: "Aaj ka haal" numbers and the daily Hinglish report (paper trading only, read-only).

"Aaj" = the Pakistan calendar day (00:00 PKT = 19:00 UTC of the day before) up to now. Every number comes from a stored record:
  scans / errors      paper_scan_log receipts (one row per finished scan) started inside the window
  signals             MAIN_WALLET journal 'entry' + 'reject' rows (every research signal offered to the wallet is one of the two)
  trades khule / band MAIN_WALLET journal 'entry' rows / wallet_positions closed inside the window
  paper P&L $         sum of wallet_positions.pnl (after both fees and slippage) for trades CLOSED inside the window; open trades
                      are not counted until they close. % = that $ / the $100 start balance.
  mission $3          today's paper P&L / $3 (can be negative; never rounded up)
A source that cannot be read gives None, shown as NOT VERIFIED -- never a guessed zero.

The daily report is built once per PKT day at/after 23:30 PKT (18:30 UTC), saved in the database table sindhu_daily_reports (and a
best-effort text file under data/reports/daily/), and sent to the owner's PRIVATE Telegram chat only when the OWNER_CHAT_ID
environment variable is set and this is the Cloud runner (or SINDHU_DAILY_REPORT_SEND=1). Never the public channel. Without
OWNER_CHAT_ID the report is still saved and nothing fails."""
import html
import json
import os
import threading
from datetime import datetime, timedelta, timezone

from paper_trading import timefmt

NV = "NOT VERIFIED"
DASH = "—"
MISSION_TARGET_USD = 3.0
START_BALANCE_USD = 100.0
REPORT_HOUR_PKT, REPORT_MINUTE_PKT = 23, 30            # = 18:30 UTC (defaults; config/sindhu_v4.json can move it, V4 D5)


def _v4(key, default):
    """Master plan V4 D5: value from config/sindhu_v4.json (validated; risk values stricter-only); `default` when absent/invalid."""
    try:
        from paper_trading import config_v4
        return config_v4.get(key)
    except Exception:
        return default
STUCK_AFTER_S = 30 * 60
MAX_SEND_ATTEMPTS = 3
CHECK_EVERY_S = 300
LAST_LINE = "Yaad rakho: ye paper trading hai, asli paisa nahi."
_TABLE_DDL = """CREATE TABLE IF NOT EXISTS sindhu_daily_reports (
    pkt_day TEXT PRIMARY KEY, created_at TEXT NOT NULL, window_start TEXT, window_end TEXT, text TEXT NOT NULL, data_json TEXT,
    telegram_status TEXT, send_attempts INTEGER, sent_at TEXT)"""

_thread = None
_stop = threading.Event()


def _iso(dt):
    return dt.astimezone(timezone.utc).isoformat()


# ------------------------------------------------------------------ data (each source fail-soft)
def _rows(sql, params=()):
    from data_engine import storage
    with storage.get_conn() as conn:
        cur = conn.execute(sql, params)
        return cur.fetchall()


def _scan_counts(start, end):
    try:
        r = _rows("SELECT COUNT(*), COALESCE(SUM(errors), 0) FROM paper_scan_log WHERE started_at >= ? AND started_at < ?",
                  (_iso(start), _iso(end)))[0]
        return int(r[0] or 0), int(r[1] or 0)
    except Exception:
        return None, None


def _wallet_counts(start, end):
    """(signals, opened, closed, pnl, best) for MAIN_WALLET inside the window; None for whatever could not be read."""
    out = {"signals": None, "opened": None, "closed": None, "pnl": None, "best": None}
    try:
        from paper_trading import wallet
        wallet.ensure()
        rows = _rows("SELECT event, COUNT(*) FROM wallet_journal WHERE wallet_id = ? AND created_at >= ? AND created_at < ? GROUP BY event",
                     (wallet.WALLET_ID, _iso(start), _iso(end)))
        ev = {str(r[0]): int(r[1] or 0) for r in rows}
        out["opened"] = ev.get("entry", 0)
        out["signals"] = ev.get("entry", 0) + ev.get("reject", 0)
        closed = _rows("SELECT strategy_id, strategy_name, pnl FROM wallet_positions WHERE wallet_id = ? AND status = 'closed' "
                       "AND closed_at >= ? AND closed_at < ?", (wallet.WALLET_ID, _iso(start), _iso(end)))
        out["closed"] = len(closed)
        out["pnl"] = round(sum(float(r[2] or 0.0) for r in closed), 2)
        by = {}
        for sid, name, pnl in closed:
            k = name or sid or "?"
            by[k] = by.get(k, 0.0) + float(pnl or 0.0)
        if by:
            name, pnl = max(by.items(), key=lambda kv: kv[1])
            out["best"] = {"name": str(name)[:60], "pnl": round(pnl, 2)}
    except Exception:
        pass
    return out


def _engine_state():
    try:
        from paper_trading.engine import engine
        return {"running": bool(getattr(engine, "_running", False)), "last_tick_at": getattr(engine, "_last_tick_at", None)}
    except Exception:
        return {"running": None, "last_tick_at": None}


def _kill_switch():
    try:
        from paper_trading import kill_switch
        return bool(kill_switch.is_active())
    except Exception:
        return None


def _wallet_flags():
    try:
        from paper_trading import wallet
        s = wallet.summary()
        return {"daily_limit_hit": bool(s.get("entries_blocked_today")), "equity": s.get("equity")}
    except Exception:
        return {"daily_limit_hit": None, "equity": None}


def _system():
    try:
        from paper_trading import self_check
        d = self_check.details()
        return {"trading": d.get("trading"), "candles": d.get("candles")}
    except Exception:
        return {}


def _issues(d, now):
    """Plain Hinglish lines for things that need the owner. Empty list = nothing to do."""
    out = []
    if d["kill_switch_active"]:
        out.append("Kill switch ON hai: naye paper trades band hain")
    if d["engine_running"] is False:
        out.append("Engine ruka hua hai: System page se start karo")
    elif d["engine_running"] and d["last_scan_at"]:
        last = timefmt.to_utc(d["last_scan_at"])
        if last and (now - last).total_seconds() > STUCK_AFTER_S:
            out.append(f"Engine atka lagta hai: aakhri scan {timefmt.fmt_time(last)}")
    if d.get("config_error"):
        out.append("Config error: trading band hai, System page dekho")
    if d["daily_limit_hit"]:
        out.append("Daily loss limit (-5%) lag gayi: aaj naye trades nahi")
    if d["errors"]:
        out.append(f"Scans mein {d['errors']} error(s)")
    c = d.get("candles") or {}
    if c.get("series") and c.get("stale", 0) / c["series"] > 0.5:
        out.append(f"Data purana: {c['stale']} of {c['series']} series fresh nahi")
    return out


def collect(now=None):
    """Everything the home page and the daily report show, for the PKT day that contains `now`, up to `now`."""
    now = timefmt.to_utc(now) if now is not None else datetime.now(timezone.utc)
    start, _end, day = timefmt.pkt_day_window(now)
    scans, errors = _scan_counts(start, now + timedelta(seconds=1))
    w = _wallet_counts(start, now + timedelta(seconds=1))
    eng = _engine_state()
    flags = _wallet_flags()
    sysd = _system()
    pnl = w["pnl"]
    d = {
        "paper_only": True, "generated_at": _iso(now), "pkt_day": day.isoformat(), "window_start": _iso(start), "window_end": _iso(now),
        "engine_running": eng["running"], "last_scan_at": eng["last_tick_at"], "kill_switch_active": _kill_switch(),
        "scans": scans, "errors": errors, "signals": w["signals"], "trades_opened": w["opened"], "trades_closed": w["closed"],
        "pnl_usd": pnl, "pnl_pct": None if pnl is None else round(pnl / START_BALANCE_USD * 100.0, 2),
        "mission_target_usd": _v4("mission_target_usd", MISSION_TARGET_USD),
        "mission_pct": None if pnl is None else round(pnl / _v4("mission_target_usd", MISSION_TARGET_USD) * 100.0, 1),
        "mission_met": None if pnl is None else pnl >= _v4("mission_target_usd", MISSION_TARGET_USD),
        "best_strategy": w["best"], "daily_limit_hit": flags["daily_limit_hit"], "equity": flags["equity"],
        "config_error": sysd.get("trading") == "disabled_config_error", "candles": sysd.get("candles"),
        "pnl_note": "P&L = aaj (PKT din) band hue MAIN_WALLET trades, fees ke baad; khule trades band hone par gine jaate hain.",
    }
    try:                                           # Prompt 1 F7: why the wallet is idle (PAUSED / NO_ELIGIBLE_STRATEGY / REGIME_DOWN / ...)
        from paper_trading import wallet as _w
        d["wallet_state"] = _w.idle_state()
    except Exception:
        d["wallet_state"] = None
    d["issues"] = _issues(d, now)
    return d


# ------------------------------------------------------------------ text (exact U3 format)
def _int(v):
    return NV if v is None else f"{int(v):,}"


def _money(v):
    if v is None:
        return NV
    return ("+" if v > 0 else "-" if v < 0 else "") + f"${abs(v):.2f}"


def _pct(v):
    if v is None:
        return NV
    return ("+" if v > 0 else "") + f"{v:.2f}%"


def render_text(d):
    end = timefmt.to_utc(d.get("window_end"))
    p = end.astimezone(timefmt.PKT) if end else None
    day = timefmt.fmt_day(datetime.fromisoformat(d["pkt_day"])) if d.get("pkt_day") else DASH
    head = f"\U0001F4CA SINDHU roz ki report — {day} ({end:%H:%M} UTC / {p:%H:%M} PKT tak)" if end else f"\U0001F4CA SINDHU roz ki report — {day}"
    eng = {True: "chal raha hai ✅", False: "ruka hua hai ❌"}.get(d.get("engine_running"), NV)
    mission = NV if d.get("mission_pct") is None else f"{d['mission_pct']:.0f}% " + ("✅" if d.get("mission_met") else "❌")
    b = d.get("best_strategy")
    best = f"{b['name']} ({_money(b['pnl'])})" if b else DASH
    issues = d.get("issues") or []
    lines = [
        head,
        f"Engine: {eng} | Scans: {_int(d.get('scans'))} | Errors: {_int(d.get('errors'))}",
        f"Signals: {_int(d.get('signals'))} | Trades: {_int(d.get('trades_opened'))} khule, {_int(d.get('trades_closed'))} band",
        f"Aaj ka paper P&L: {_money(d.get('pnl_usd'))} ({_pct(d.get('pnl_pct'))})",
        f"Mission $3: {mission}",
    ] + ([f"Wallet halat: {d['wallet_state']['state']} — {d['wallet_state']['reason']}"] if d.get("wallet_state") and d["wallet_state"].get("state") not in (None, "UNKNOWN") else []) + [
        f"Sabse achhi strategy: {best}",
        "Dhyan do: " + ("; ".join(issues) if issues else "kuch nahi ✅"),
        LAST_LINE,
    ]
    return "\n".join(lines)


# ------------------------------------------------------------------ storage
def _ensure_table(conn):
    conn.execute(_TABLE_DDL)


def save_report(d, text, status, attempts=0, sent_at=None):
    from data_engine import storage
    with storage.get_conn() as conn:
        _ensure_table(conn)
        conn.execute(
            "INSERT INTO sindhu_daily_reports (pkt_day, created_at, window_start, window_end, text, data_json, telegram_status, send_attempts, sent_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (pkt_day) DO UPDATE SET created_at = excluded.created_at, "
            "window_start = excluded.window_start, window_end = excluded.window_end, text = excluded.text, data_json = excluded.data_json, "
            "telegram_status = excluded.telegram_status, send_attempts = excluded.send_attempts, sent_at = excluded.sent_at",
            (d["pkt_day"], d["generated_at"], d["window_start"], d["window_end"], text, json.dumps(d, default=str), status, int(attempts), sent_at))
    _write_file(d["pkt_day"], text)


def _update_status(pkt_day, status, attempts, sent_at=None):
    from data_engine import storage
    with storage.get_conn() as conn:
        _ensure_table(conn)
        conn.execute("UPDATE sindhu_daily_reports SET telegram_status = ?, send_attempts = ?, sent_at = ? WHERE pkt_day = ?",
                     (status, int(attempts), sent_at, pkt_day))


def _write_file(pkt_day, text):
    try:
        from data_engine.paths import REPORTS_DIR
        folder = os.path.join(REPORTS_DIR, "daily")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, f"{pkt_day}.txt"), "w", encoding="utf-8") as f:
            f.write(text + "\n")
    except Exception:
        pass        # the database row is the record; the file is a convenience copy


_COLS = ("pkt_day", "created_at", "window_start", "window_end", "text", "data_json", "telegram_status", "send_attempts", "sent_at")


def list_reports(limit=30):
    from data_engine import storage
    with storage.get_conn() as conn:
        _ensure_table(conn)
        rows = conn.execute("SELECT " + ", ".join(_COLS) + " FROM sindhu_daily_reports ORDER BY pkt_day DESC LIMIT ?",
                            (max(1, min(int(limit), 366)),)).fetchall()
    out = []
    for r in rows:
        x = dict(zip(_COLS, r))
        try:
            x["data"] = json.loads(x.pop("data_json") or "{}")
        except Exception:
            x["data"] = {}
        out.append(x)
    return out


def get_report(pkt_day):
    return next((r for r in list_reports(366) if r["pkt_day"] == pkt_day), None)


# ------------------------------------------------------------------ sending (owner's private chat only)
def owner_chat_set():
    return bool((os.environ.get("OWNER_CHAT_ID") or "").strip())


def send_allowed():
    from data_engine import config as cfg
    return cfg.env_flag("SINDHU_CLOUD_MODE") or cfg.env_flag("SINDHU_DAILY_REPORT_SEND")


def _send(text):
    from paper_trading import telegram_bot
    try:
        from paper_trading.alerts_v3 import redact_text
        text = redact_text(text)
    except Exception:
        pass
    return telegram_bot.send_private_message(html.escape(text, quote=False))      # Telegram parses HTML: escape names


def report_due(now):
    p = now.astimezone(timefmt.PKT)
    return (p.hour, p.minute) >= (int(_v4("daily_report_hour_pkt", REPORT_HOUR_PKT)), int(_v4("daily_report_minute_pkt", REPORT_MINUTE_PKT)))


def run_once(now=None):
    """One scheduler step. Builds + saves today's report once it is due, then tries the private send (at most 3 attempts per
    day). Returns a short dict describing what happened. Never raises."""
    try:
        now = timefmt.to_utc(now) if now is not None else datetime.now(timezone.utc)
        if not report_due(now):
            return {"action": "not yet"}
        day = timefmt.pkt_date(now).isoformat()
        row = get_report(day)
        if row is None:
            d = collect(now)
            text = render_text(d)
            status = "waiting" if (owner_chat_set() and send_allowed()) else (
                "not sent: OWNER_CHAT_ID set nahi (report sirf SINDHU mein)" if not owner_chat_set() else "not sent: laptop copy (Cloud bhejta hai)")
            save_report(d, text, status)
            row = {"pkt_day": day, "text": text, "telegram_status": status, "send_attempts": 0}
        if row["telegram_status"] == "sent" or not (owner_chat_set() and send_allowed()):
            return {"action": "saved", "status": row["telegram_status"]}
        attempts = int(row.get("send_attempts") or 0)
        if attempts >= MAX_SEND_ATTEMPTS:
            return {"action": "gave up", "status": row["telegram_status"]}
        res = _send(row["text"]) or {}
        attempts += 1
        if res.get("ok"):
            _update_status(day, "sent", attempts, _iso(datetime.now(timezone.utc)))
            return {"action": "sent"}
        _update_status(day, f"send failed ({attempts}/{MAX_SEND_ATTEMPTS})", attempts)
        return {"action": "send failed"}
    except Exception as e:
        return {"action": "error", "error": type(e).__name__}


def _loop():
    from data_engine.logging_setup import log
    log("[daily-hinglish-report] scheduler started: report at 23:30 PKT (18:30 UTC), owner chat only when OWNER_CHAT_ID is set.")
    while not _stop.is_set():
        r = run_once()
        if r.get("action") in ("sent", "send failed", "error"):
            log(f"[daily-hinglish-report] {r.get('action')}")
        _stop.wait(CHECK_EVERY_S)


def start_scheduler_thread():
    global _thread
    if _thread and _thread.is_alive():
        return
    _stop.clear()
    _thread = threading.Thread(target=_loop, daemon=True, name="daily-hinglish-report")
    _thread.start()


def stop_scheduler_thread():
    _stop.set()
