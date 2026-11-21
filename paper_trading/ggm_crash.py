"""GGM M3: app crash reports without any third party. PAPER ONLY.

The owner app sends a crash report to POST /api/mobile/v1/crash (bearer auth, owner devices only). Before anything is stored the text is
sanitised a second time here (the app already sanitises): tokens / long hex or base64 runs, bearer headers, e-mail addresses, URLs with
query strings and money-like numbers ($12.34, 1,234.56, numbers with decimals) are replaced. Only a hash of the device id is kept.
The same crash (kind + message + screen + app version, same UTC day) is counted, not stored again.
Table ggm_crash_reports (sql/ggm.sql, RLS ON, no anon grants). daily_summary() is the hook for a once-a-day Telegram line."""
import hashlib
import re
import uuid
from datetime import datetime, timedelta, timezone

_DDL = ("CREATE TABLE IF NOT EXISTS ggm_crash_reports (id TEXT PRIMARY KEY, received_at TEXT, device_hash TEXT, app_version TEXT, platform TEXT, "
        "screen TEXT, kind TEXT, message TEXT, stack TEXT, count INTEGER DEFAULT 1)")
LIMITS = {"kind": 60, "message": 500, "stack": 4000, "screen": 80, "app_version": 20, "platform": 20}
MAX_PER_DEVICE_PER_HOUR = 20
_ready = [None]
_hits = {}

_PATTERNS = [
    (re.compile(r"(?i)bearer\s+[A-Za-z0-9._~+/=-]+"), "Bearer [redacted]"),
    (re.compile(r"(?i)(token|secret|password|passwd|pin|api[_-]?key|authorization|cookie)(\s*[:=]\s*)\S+"), r"\1\2[redacted]"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[email]"),
    (re.compile(r"(https?://[^\s?#]+)\?[^\s]*"), r"\1?[query]"),
    (re.compile(r"\b[A-Fa-f0-9]{24,}\b"), "[hex]"),
    (re.compile(r"\b[A-Za-z0-9_\-+/]{32,}={0,2}"), "[token]"),
    (re.compile(r"[$€£₹]\s?-?\d[\d,]*(\.\d+)?"), "[amount]"),
    (re.compile(r"(?<![\w.:])-?\d{1,3}(,\d{3})+(\.\d+)?(?![\w.])"), "[amount]"),
    (re.compile(r"(?<![\w.:])-?\d+\.\d{2,}(?![\w.])"), "[number]"),
]


def sanitize(text, limit):
    s = str(text or "")
    for rx, rep in _PATTERNS:
        s = rx.sub(rep, s)
    s = "".join(ch for ch in s if ch == "\n" or ch == "\t" or ord(ch) >= 32)
    return s[:limit]


def _G():
    from paper_trading import grand_risk
    return grand_risk


def ensure():
    G = _G()
    ident = G._ident()
    if _ready[0] == ident:
        return
    with G._conn() as c:
        c.execute(_DDL)
    _ready[0] = ident


def _rows(sql, params=()):
    ensure()
    return _G()._rows(sql, params)


def _exec(sql, params=()):
    ensure()
    with _G()._conn() as c:
        c.execute(sql, params)


def device_hash(device_id):
    return hashlib.sha256(("sindhu-crash|" + str(device_id)).encode()).hexdigest()[:16]


def rate_ok(device_id, now=None):
    now = now or datetime.now(timezone.utc)
    k = str(device_id)
    q = [t for t in _hits.get(k, []) if (now - t).total_seconds() < 3600]
    if len(q) >= MAX_PER_DEVICE_PER_HOUR:
        _hits[k] = q
        return False
    q.append(now)
    _hits[k] = q
    return True


def _reset_for_tests():
    _hits.clear()
    _ready[0] = None


def store(device_id, body, now=None):
    """-> (status, dict). 400 on an empty report, 429 when a device sends too many."""
    now = now or datetime.now(timezone.utc)
    b = body if isinstance(body, dict) else {}
    rec = {k: sanitize(b.get(k), n) for k, n in LIMITS.items()}
    if not rec["kind"] and not rec["message"]:
        return 400, {"error": "empty_report"}
    if not rate_ok(device_id, now):
        return 429, {"error": "rate_limited"}
    dh = device_hash(device_id)
    day = now.strftime("%Y-%m-%d")
    same = _rows("SELECT id, count FROM ggm_crash_reports WHERE device_hash = ? AND kind = ? AND message = ? AND screen = ? AND app_version = ? "
                 "AND received_at >= ?", (dh, rec["kind"], rec["message"], rec["screen"], rec["app_version"], day))
    if same:
        _exec("UPDATE ggm_crash_reports SET count = ?, received_at = ? WHERE id = ?", (int(same[0]["count"] or 1) + 1, now.isoformat(), same[0]["id"]))
        return 200, {"stored": False, "counted": True, "id": same[0]["id"]}
    cid = "CR-" + uuid.uuid4().hex[:12]
    _exec("INSERT INTO ggm_crash_reports (id, received_at, device_hash, app_version, platform, screen, kind, message, stack, count) VALUES (?,?,?,?,?,?,?,?,?,?)",
          (cid, now.isoformat(), dh, rec["app_version"], rec["platform"], rec["screen"], rec["kind"], rec["message"], rec["stack"], 1))
    return 200, {"stored": True, "id": cid}


def recent(hours=24, now=None):
    now = now or datetime.now(timezone.utc)
    since = (now - timedelta(hours=hours)).isoformat()
    return _rows("SELECT id, received_at, app_version, platform, screen, kind, message, count FROM ggm_crash_reports WHERE received_at >= ? "
                 "ORDER BY received_at DESC LIMIT 200", (since,))


def daily_summary(now=None, send=None):
    """Hook (wired by the server tick): once per UTC day, if any crash arrived in the last 24 h, send one short Telegram line."""
    now = now or datetime.now(timezone.utc)
    G = _G()
    if not G.flag("m3_crash_reports"):
        return None
    key = "ggm_crash_summary:" + now.strftime("%Y-%m-%d")
    if G.state_get(key):
        return None
    rows = recent(24, now)
    if not rows:
        return None
    total = sum(int(r["count"] or 1) for r in rows)
    top = {}
    for r in rows:
        k = f"{r['kind'] or 'crash'} @ {r['screen'] or '?'}"
        top[k] = top.get(k, 0) + int(r["count"] or 1)
    lines = ", ".join(f"{k} x{n}" for k, n in sorted(top.items(), key=lambda x: -x[1])[:3])
    G.state_set(key, {"total": total})
    G._send(f"SINDHU app: {total} crash report(s) in the last 24 h ({len(rows)} kinds). Top: {lines}. "
            "Details: server table ggm_crash_reports (no balances, no secrets).", send)
    return {"total": total, "kinds": len(rows)}
