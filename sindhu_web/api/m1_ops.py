"""Mobile P1 owner/ops endpoints. PAPER ONLY.

GET  /api/system/health                     owner session: heartbeat, last tracker record, last candle, last backup, open alerts, commit
POST /api/mobile/admin/pair-code            owner session (+ X-Sindhu-Token like every write): new 6-digit code, 5 minutes, single use
GET  /api/mobile/admin/devices              owner session: paired devices (no hashes) + last audit lines
POST /api/mobile/admin/devices/{id}/revoke  owner session
POST /api/backup/run                        owner session: on-demand backup (also weekly automatically)
GET  /api/backup/restore-check              owner session: dry-run check of the latest backup (never touches live tables)
GET|POST /internal/heartbeat                header X-Sindhu-Cron = env SINDHU_CRON_SECRET; neutral 404 when unset or wrong
GET|POST /internal/run-daily                same secret: backfill missed tracker days, run today's record, fresh data (all idempotent)
GET|POST /internal/nx/scan-trigger          same secret + flag nx_scan_trigger (default OFF): once per 5-min slot asks the running engine for one tick
GET  /privacy                               public privacy policy (Google Play needs it)
Guests and the read-only QA link never reach the admin endpoints (403)."""
import hmac
import hashlib
import os

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

router = APIRouter()


def _owner(request):
    from sindhu_web import private_access as pa
    if request.scope.get("sx_qa") or pa.guest_from_request(request) is not None:
        raise HTTPException(403, "forbidden")


@router.get("/api/system/health")
def system_health(request: Request):
    _owner(request)
    from paper_trading import m1_watch
    return m1_watch.health()


@router.post("/api/mobile/admin/pair-code")
def pair_code(request: Request):
    _owner(request)
    from sindhu_web import mobile_auth as MA
    code, exp = MA.new_pairing_code()
    from paper_trading import m1_watch
    return JSONResponse({"code": code, "expires_at": exp, "expires_text": m1_watch.pkt_text(exp), "valid_seconds": MA.CODE_TTL_S,
                         "max_tries": MA.CODE_MAX_TRIES}, headers={"Cache-Control": "no-store"})


@router.get("/api/mobile/admin/devices")
def devices(request: Request):
    _owner(request)
    from sindhu_web import mobile_auth as MA
    return {"devices": MA.list_devices(), "audit": MA.audit_tail(30), "demo_mode": MA.demo_enabled()}


@router.post("/api/mobile/admin/devices/{device_id}/revoke")
def revoke(device_id: str, request: Request):
    _owner(request)
    from sindhu_web import mobile_auth as MA
    if not MA.revoke(device_id, reason="owner (web)"):
        raise HTTPException(404, "unknown or already revoked")
    return {"ok": True}


@router.post("/api/backup/run")
def backup_run(request: Request):
    _owner(request)
    from paper_trading import m1_backup
    r = m1_backup.run_backup(kind="manual")
    return {"id": r["id"], "destinations": r["destinations"], "restore_check": r["restore_check"],
            "tables": {k: v["rows"] for k, v in r["manifest"]["tables"].items()}}


@router.get("/api/backup/restore-check")
def backup_check(request: Request):
    _owner(request)
    from paper_trading import m1_backup
    blob = m1_backup.load_blob()
    if blob is None:
        return {"ok": False, "problems": ["no backup yet"]}
    return m1_backup.restore_check(blob)


# ------------------------------------------------------------------ cron (Supabase pg_cron / any scheduler)
def _cron_ok(request):
    want = (os.environ.get("SINDHU_CRON_SECRET") or "").strip()
    got = request.headers.get("x-sindhu-cron") or ""
    return len(want) >= 32 and hmac.compare_digest(hashlib.sha256(want.encode()).digest(), hashlib.sha256(got.encode()).digest())


def _nf():
    return PlainTextResponse("Not found", status_code=404, headers={"Cache-Control": "no-store"})


@router.api_route("/internal/heartbeat", methods=["GET", "POST"])
def internal_heartbeat(request: Request):
    if not _cron_ok(request):
        return _nf()
    from paper_trading import m1_watch
    res = m1_watch.tick()
    m1_watch.heartbeat("cron")                    # marks that the external scheduler reached us (System Health "cron")
    return {"ok": True, "problems": sum(1 for r in res if not r["ok"])}


@router.api_route("/internal/run-daily", methods=["GET", "POST"])
def internal_run_daily(request: Request):
    if not _cron_ok(request):
        return _nf()
    from paper_trading import m1_watch, p13_shadow, m1_fresh
    out = {}
    try:
        out["backfilled"] = m1_watch.backfill_missing()
    except Exception as e:
        out["backfilled"] = f"error {type(e).__name__}"
    try:
        out["tracker"] = p13_shadow.run_daily().get("status")
    except Exception as e:
        out["tracker"] = f"error {type(e).__name__}"
    try:
        r = m1_fresh.collect()
        out["fresh"] = {"added": r["added"], "conflicts": r["conflicts"]}
    except Exception as e:
        out["fresh"] = f"error {type(e).__name__}"
    m1_watch.heartbeat("cron")
    return {"ok": True, **out}


@router.api_route("/internal/nx/scan-trigger", methods=["GET", "POST"])
def internal_nx_scan_trigger(request: Request):
    """NX N5.2: slot-idempotent wake-up + one normal engine tick (flag nx_scan_trigger, default OFF). Same secret header as above."""
    if not _cron_ok(request):
        return _nf()
    from paper_trading import nx_reliability
    return JSONResponse(nx_reliability.trigger_scan(), headers={"Cache-Control": "no-store"})


# ------------------------------------------------------------------ public privacy policy
PRIVACY_HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SINDHU privacy policy</title><style>body{margin:0;background:#0f0b1a;color:#e9e4f5;font:16px/1.6 system-ui,sans-serif}
main{max-width:720px;margin:0 auto;padding:24px 16px}h1{color:#b79bff;font-size:24px}h2{color:#f0a6ca;font-size:18px;margin-top:28px}
a{color:#b79bff}</style></head><body><main>
<h1>SINDHU privacy policy</h1>
<p>Last updated: 18 November 2026. Publisher: SINDHU Intelligent Systems.</p>
<h2>What the app is</h2>
<p>SINDHU is a private, owner-only research app. It shows <strong>paper-trading (simulated) results</strong> and research notes from the
owner's own server. It does not trade real money, does not connect to any exchange account, and cannot place orders.</p>
<h2>Who can use it</h2>
<p>Only the owner. A phone must be paired with a one-time code from the owner's signed-in web dashboard. There is no public sign-up.</p>
<h2>What data is stored</h2>
<ul><li>On the phone: a device access token and refresh token, kept in the phone's secure storage (Android Keystore), and the chosen
language and theme.</li>
<li>On the server: the device name you typed, when it was paired and last seen, and a short access log (which screen was loaded, time,
result code). Tokens are stored only as one-way hashes.</li></ul>
<p>The app does not collect your location, contacts, photos, microphone, camera, advertising ID or any health or financial account data.</p>
<h2>What we do not do</h2>
<ul><li>No ads. No analytics or tracking SDKs.</li><li>No selling or sharing of data with anyone.</li>
<li>No real-money trading, payments or exchange connections.</li></ul>
<h2>Security</h2>
<p>All traffic uses HTTPS. Devices can be revoked at any time from the owner's dashboard or Telegram; a revoked device can no longer read
anything.</p>
<h2>Deleting data</h2>
<p>Revoking a device stops all access. The owner can ask for the device record and its access log to be deleted at any time.</p>
<h2>Contact</h2>
<p>SINDHU Intelligent Systems: use the contact e-mail shown on the app's Google Play listing.</p>
</main></body></html>"""


@router.get("/privacy")
def privacy():
    return HTMLResponse(PRIVACY_HTML, headers={"Cache-Control": "public, max-age=3600"})
