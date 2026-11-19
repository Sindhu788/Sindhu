"""Mobile P1 Part C: weekly + on-demand backup. PAPER ONLY, read-only on every source table.

What: wallets (MAIN + LAB), positions (open + closed), journals, paper results, shadow tracker rows, the backfill log, safe settings,
the fresh-data MANIFEST (counts + hashes, no prices) and the repo's research registers. NEVER: auth tables, sessions, token hashes,
mobile devices / pairing / audit, guest or QA links, Telegram queues, any cloud_settings row except the allow-listed safe keys.
Format: one gzip file holding {"manifest": {...}, "tables": {name: [rows]}}; manifest.json has row counts and a SHA-256 per table and
for the whole payload. Destinations (each optional, each reported):
  1. private Supabase Storage bucket "sindhu-backups" when env SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are set (names only here);
  2. the m1_backups table (same database, last 8 kept) so a backup always exists even before the owner adds the Storage key;
  3. the laptop folder backups/ (git-ignored) when it runs locally (not on Render).
Retention: the last 8 of each destination. restore_check() verifies checksums and row counts by loading into an in-memory SQLite
database, never into live tables."""
import base64
import gzip
import hashlib
import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone

TABLES = ["wallet_state", "wallet_positions", "wallet_journal", "wallets", "wallet_settings", "wallet_strategies", "lab_positions", "lab_journal",
          "paper_positions", "paper_account_state", "paper_strategy_config", "paper_strategy_groups", "paper_strategy_performance",
          "paper_strategy_overrides", "kill_switch_state", "account_drawdown_state", "audit_trail_log", "challenges",
          "p13_shadow", "m1_backfill_log", "backtest_runs", "learning_records"]
NEVER = {"auth_credentials", "auth_sessions", "telegram_retry_queue", "mobile_devices", "mobile_pairing", "mobile_audit", "guest_links",
         "guest_notices", "qa_links", "qa_log", "users", "one_time_tokens", "m1_kv", "cloud_settings"}
SAFE_SETTING_KEYS = ("paper_trading_settings", "limit_guardian_history")
REPO_FILES = ["docs/backtests/LOCKBOX_REGISTER.json", "docs/backtests/results/p12_verdicts.json", "docs/backtests/results/p13_summary.json",
              "docs/backtests/frozen/p12_frozen.json"]
KEEP = 8
BUCKET = "sindhu-backups"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL_DIR = os.path.join(ROOT, "backups")
_ready = [None]


def _conn():
    from data_engine import storage
    return storage.get_conn()


def ensure():
    from paper_trading import m1_watch
    if _ready[0] == m1_watch._ident():
        return
    with _conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS m1_backups (id TEXT PRIMARY KEY, created_at TEXT, kind TEXT, ok INTEGER, manifest TEXT, blob TEXT, "
                  "destinations TEXT)")
    _ready[0] = m1_watch._ident()


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def _dump(rows):
    return json.dumps(rows, sort_keys=True, default=str, separators=(",", ":")).encode()


def collect_tables():
    assert not (set(TABLES) & NEVER)
    out, skipped = {}, {}
    for t in TABLES:
        try:
            with _conn() as c:
                cur = c.execute(f"SELECT * FROM {t}")
                cols = [d[0] for d in cur.description]
                out[t] = [dict(zip(cols, tuple(r))) for r in cur.fetchall()]
        except Exception as e:
            skipped[t] = type(e).__name__
    try:
        marks = ",".join("?" * len(SAFE_SETTING_KEYS))
        with _conn() as c:
            cur = c.execute(f"SELECT key, value_json, updated_at FROM cloud_settings WHERE key IN ({marks})", SAFE_SETTING_KEYS)
            out["cloud_settings_safe"] = [dict(zip(("key", "value_json", "updated_at"), tuple(r))) for r in cur.fetchall()]
    except Exception as e:
        skipped["cloud_settings_safe"] = type(e).__name__
    try:
        from paper_trading import m1_fresh
        out["fresh_data_manifest"] = [{"series": k, **v} for k, v in m1_fresh.manifest().items()]
    except Exception as e:
        skipped["fresh_data_manifest"] = type(e).__name__
    files = []
    for rel in REPO_FILES:
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            files.append({"path": rel, "text": open(p, encoding="utf-8").read()})
    out["repo_registers"] = files
    return out, skipped


def build(now=None, kind="manual"):
    """-> (gzip bytes, manifest dict)."""
    now = now or datetime.now(timezone.utc)
    tables, skipped = collect_tables()
    man = {"format": "sindhu-backup-v1", "created_at": now.isoformat(), "kind": kind,
           "commit": (os.environ.get("RENDER_GIT_COMMIT") or "")[:7] or "local", "paper_only": True,
           "tables": {t: {"rows": len(rows), "sha256": _sha(_dump(rows))} for t, rows in tables.items()}, "skipped": skipped,
           "excluded_always": sorted(NEVER)}
    man["payload_sha256"] = _sha(_dump(tables))
    blob = gzip.compress(json.dumps({"manifest": man, "tables": tables}, sort_keys=True, default=str).encode(), mtime=0)
    man["gzip_bytes"] = len(blob)
    man["gzip_sha256"] = _sha(blob)
    return blob, man


def _upload_storage(name, blob):
    url, key = (os.environ.get("SUPABASE_URL") or "").rstrip("/"), os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or ""
    if not url or not key:
        return "skipped (SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY not set)"
    import requests
    h = {"Authorization": f"Bearer {key}", "apikey": key}
    r = requests.post(f"{url}/storage/v1/object/{BUCKET}/{name}", data=blob, headers={**h, "Content-Type": "application/gzip", "x-upsert": "false"},
                      timeout=60)
    if r.status_code >= 300:
        return f"failed (HTTP {r.status_code})"
    try:          # retention: keep the newest KEEP objects
        lst = requests.post(f"{url}/storage/v1/object/list/{BUCKET}", json={"prefix": "", "limit": 100,
                            "sortBy": {"column": "name", "order": "desc"}}, headers=h, timeout=30).json()
        old = [o["name"] for o in lst if str(o.get("name", "")).endswith(".json.gz")][KEEP:]
        if old:
            requests.delete(f"{url}/storage/v1/object/{BUCKET}", json={"prefixes": old}, headers=h, timeout=30)
    except Exception:
        pass
    return "ok"


def _on_render():
    return bool(os.environ.get("RENDER") or os.environ.get("RENDER_GIT_COMMIT"))


def run_backup(now=None, kind="manual", send=None, local_dir=None):
    ensure()
    now = now or datetime.now(timezone.utc)
    blob, man = build(now, kind)
    name = f"sindhu-backup-{now:%Y%m%dT%H%M%SZ}.json.gz"
    dest = {}
    try:
        dest["supabase_storage"] = _upload_storage(name, blob)
    except Exception as e:
        dest["supabase_storage"] = f"failed ({type(e).__name__})"
    bid = name[:-8]
    with _conn() as c:
        c.execute("INSERT INTO m1_backups (id, created_at, kind, ok, manifest, blob, destinations) VALUES (?,?,?,?,?,?,?)",
                  (bid, now.isoformat(), kind, 1, json.dumps(man), base64.b64encode(blob).decode(), "{}"))
        ids = [r[0] for r in c.execute("SELECT id FROM m1_backups ORDER BY created_at DESC").fetchall()]
        for old in ids[KEEP:]:
            c.execute("DELETE FROM m1_backups WHERE id = ?", (old,))      # retention of OUR OWN backup rows only
    dest["database_table"] = "ok"
    if local_dir or not _on_render():
        d = local_dir or LOCAL_DIR
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, name), "wb") as f:
            f.write(blob)
        with open(os.path.join(d, name[:-8] + ".manifest.json"), "w", encoding="utf-8") as f:
            json.dump(man, f, indent=1)
        files = sorted(x for x in os.listdir(d) if x.endswith(".json.gz"))
        for old in files[:-KEEP]:                    # retention: our own backup files only
            for p in (os.path.join(d, old), os.path.join(d, old[:-8] + ".manifest.json")):
                if os.path.exists(p):
                    os.remove(p)
        dest["local_folder"] = "ok"
    with _conn() as c:
        c.execute("UPDATE m1_backups SET destinations = ? WHERE id = ?", (json.dumps(dest), bid))
    rc = restore_check(blob)
    total = sum(v["rows"] for v in man["tables"].values())
    msg = (f"\U0001F4BE SINDHU backup ({kind}): {len(man['tables'])} tables, {total} rows, {man['gzip_bytes'] // 1024} KB. "
           f"Restore check: {'PASS' if rc['ok'] else 'FAIL'}. Storage: {dest.get('supabase_storage')}.")
    try:
        from paper_trading import m1_watch
        (send or m1_watch._send_default)(msg)
    except Exception:
        pass
    return {"id": bid, "manifest": man, "destinations": dest, "restore_check": rc}


def last_backup():
    ensure()
    with _conn() as c:
        r = c.execute("SELECT id, created_at, kind, ok, destinations FROM m1_backups ORDER BY created_at DESC LIMIT 1").fetchone()
    if not r:
        return None
    return {"id": r[0], "created_at": r[1], "kind": r[2], "ok": bool(r[3]), "destinations": json.loads(r[4] or "{}")}


def load_blob(backup_id=None):
    ensure()
    with _conn() as c:
        if backup_id:
            r = c.execute("SELECT blob FROM m1_backups WHERE id = ?", (backup_id,)).fetchone()
        else:
            r = c.execute("SELECT blob FROM m1_backups ORDER BY created_at DESC LIMIT 1").fetchone()
    return base64.b64decode(r[0]) if r else None


def restore_check(blob):
    """DRY RUN: decompress, verify every table hash and the payload hash, then load each table into an in-memory SQLite database and
    compare row counts. Never touches a live table. Returns {"ok", "tables", "problems"}."""
    problems = []
    try:
        doc = json.loads(gzip.decompress(blob))
    except Exception as e:
        return {"ok": False, "tables": 0, "problems": [f"cannot read: {type(e).__name__}"]}
    man, tables = doc.get("manifest") or {}, doc.get("tables") or {}
    if _sha(_dump(tables)) != man.get("payload_sha256"):
        problems.append("payload sha256 mismatch")
    mem = sqlite3.connect(":memory:")
    for t, meta in (man.get("tables") or {}).items():
        rows = tables.get(t)
        if rows is None:
            problems.append(f"{t}: missing"); continue
        if _sha(_dump(rows)) != meta.get("sha256"):
            problems.append(f"{t}: sha256 mismatch")
        if len(rows) != meta.get("rows"):
            problems.append(f"{t}: row count {len(rows)} != {meta.get('rows')}")
        cols = sorted({k for r in rows for k in r}) or ["_empty"]
        mem.execute(f'CREATE TABLE "r_{t}" ({", ".join(chr(34) + c + chr(34) for c in cols)})')
        for r in rows:
            mem.execute(f'INSERT INTO "r_{t}" VALUES ({",".join("?" * len(cols))})',
                        [json.dumps(r.get(c), default=str) if isinstance(r.get(c), (dict, list)) else r.get(c) for c in cols])
        n = mem.execute(f'SELECT COUNT(*) FROM "r_{t}"').fetchone()[0]
        if n != meta.get("rows"):
            problems.append(f"{t}: restored {n} rows != {meta.get('rows')}")
    mem.close()
    return {"ok": not problems, "tables": len(man.get("tables") or {}), "problems": problems}
