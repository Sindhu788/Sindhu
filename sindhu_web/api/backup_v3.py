"""Master plan V3 X18: owner-only export of the important Cloud tables (free Supabase may keep no automatic backups).

GET /api/backup/export (needs a signed-in session; the security middleware enforces it) streams a zip with one JSON-lines file per
table plus manifest.json (row counts, UTC time, commit). Allow-list only. NEVER exported: auth_credentials, auth_sessions, any
cloud_settings row except the paper-trading settings (other rows can hold tokens), the Telegram queues.
paper_decision_log: last 30 days only (it is the largest table). The laptop script tools/backup_cloud.py downloads it weekly."""
import io
import json
import time
import zipfile
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter
from fastapi.responses import Response

router = APIRouter()

TABLES = ["wallet_state", "wallet_positions", "wallet_journal", "paper_positions", "paper_account_state", "paper_strategy_config",
          "paper_strategy_groups", "paper_strategy_performance", "paper_strategy_overrides", "paper_strategy_stat_archives",
          "lessons", "paper_auto_lessons", "paper_lesson_candidates", "paper_lesson_performance", "strategy_graveyard",
          "kill_switch_state", "audit_trail_log", "account_drawdown_state", "challenges", "paper_coin_blacklist", "paper_coin_priority",
          "paper_downgrade_state", "server_restart_log", "paper_scan_log"]
NEVER = {"auth_credentials", "auth_sessions", "telegram_retry_queue"}
SAFE_SETTING_KEYS = ("paper_trading_settings", "limit_guardian_history")


def _rows(conn, sql, params=()):
    cur = conn.execute(sql, params)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, tuple(r))) for r in cur.fetchall()]


def build_export():
    from data_engine import storage
    assert not (set(TABLES) & NEVER)
    buf, counts, skipped = io.BytesIO(), {}, {}
    since = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z, storage.get_conn() as conn:
        def put(name, rows):
            z.writestr(f"{name}.jsonl", "".join(json.dumps(r, default=str) + "\n" for r in rows))
            counts[name] = len(rows)
        for t in TABLES:
            try:
                put(t, _rows(conn, f"SELECT * FROM {t}"))
            except Exception as e:                  # a table that does not exist on this backend is reported, not fatal
                skipped[t] = type(e).__name__
                try:
                    conn.rollback()
                except Exception:
                    pass
        try:
            put("paper_decision_log_30d", _rows(conn, "SELECT * FROM paper_decision_log WHERE created_at >= ?", (since,)))
        except Exception as e:
            skipped["paper_decision_log_30d"] = type(e).__name__
        try:
            marks = ",".join("?" * len(SAFE_SETTING_KEYS))
            put("cloud_settings_safe", _rows(conn, f"SELECT key, value_json, updated_at FROM cloud_settings WHERE key IN ({marks})",
                                             SAFE_SETTING_KEYS))
        except Exception as e:
            skipped["cloud_settings_safe"] = type(e).__name__
        try:
            from paper_trading.engine import _code_commit
            commit = _code_commit()
        except Exception:
            commit = None
        z.writestr("manifest.json", json.dumps({"exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                                "commit": commit, "row_counts": counts, "skipped": skipped,
                                                "never_exported": sorted(NEVER) + ["cloud_settings (except safe keys)"]}, indent=1))
    return buf.getvalue(), counts, skipped


@router.get("/api/backup/export")
def export_backup():
    data, counts, _ = build_export()
    name = time.strftime("sindhu_cloud_%Y%m%d_%H%M%SZ.zip", time.gmtime())
    return Response(data, media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"})
