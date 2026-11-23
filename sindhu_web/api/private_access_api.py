"""Prompt 2: owner endpoints for guest links (behind the login session + X-Sindhu-Token on writes, like every other API) and the
read-only guest page. The guest side is limited by private_access.middleware (allowlist) AND re-checked here."""
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel

from sindhu_web import private_access as pa

router = APIRouter()

GUEST_HTML = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
              '<meta name="robots" content="noindex,nofollow,noarchive,nosnippet"><title>View</title>'
              '<style>body{margin:0;padding:16px;background:#111;color:#ddd;font:15px system-ui,sans-serif}h1{font-size:18px}'
              'table{border-collapse:collapse;width:100%;margin:8px 0 20px}td,th{border-bottom:1px solid #333;padding:6px;text-align:left}'
              '.k{display:inline-block;margin:0 16px 8px 0}.neg{color:#e66}.pos{color:#6c6}small{color:#888}</style></head>'
              '<body><h1>Read-only view</h1><div id="top"></div><h1>Open positions</h1><div id="open"></div>'
              '<h1>Recent closed trades</h1><div id="closed"></div><p><small id="note"></small></p>'
              '<script src="/guest.js"></script></body></html>')
GUEST_JS = r"""
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function cls(v){return v<0?'neg':'pos'}
function table(rows,cols){if(!rows.length)return '<small>None</small>';
 return '<table><tr>'+cols.map(function(c){return '<th>'+esc(c[0])+'</th>'}).join('')+'</tr>'+rows.map(function(r){
 return '<tr>'+cols.map(function(c){var v=r[c[1]];return '<td'+(c[2]?' class="'+cls(v)+'"':'')+'>'+esc(typeof v==='number'?v.toFixed(c[3]==null?2:c[3]):v)+'</td>'}).join('')+'</tr>'}).join('')+'</table>'}
fetch('/api/guest/view',{credentials:'same-origin'}).then(function(r){return r.json()}).then(function(d){
 if(d.detail){document.body.textContent='.';return}
 document.getElementById('top').innerHTML=['Equity','Cash','Total P&L'].map(function(k,i){var v=[d.equity,d.cash,d.pnl][i];
  return '<span class="k"><small>'+k+'</small><br><b class="'+(i==2?cls(v):'')+'">$'+Number(v).toFixed(2)+'</b></span>'}).join('')+
  '<span class="k"><small>State</small><br><b>'+esc(d.state)+'</b></span>';
 document.getElementById('open').innerHTML=table(d.open,[['Coin','symbol'],['Entry','entry_price',0,4],['Qty','qty',0,6]]);
 document.getElementById('closed').innerHTML=table(d.closed,[['Coin','symbol'],['Closed (UTC)','closed_at'],['P&L $','pnl',1,2],['Why','reason']]);
 document.getElementById('note').textContent='Paper trading only. This link expires '+d.expires_text+'.';
});
"""


def _guest_or_owner(request: Request):
    row = pa.guest_from_request(request)
    if row is None:
        from sindhu_web import auth
        if not auth.is_valid_session(request.cookies.get(auth.SESSION_COOKIE)):
            raise HTTPException(403, "forbidden")
    return row


@router.get("/guest", include_in_schema=False)
def guest_page(request: Request):
    _guest_or_owner(request)
    return HTMLResponse(GUEST_HTML, headers={"Cache-Control": "no-store"})


@router.get("/guest.js", include_in_schema=False)
def guest_js(request: Request):
    _guest_or_owner(request)
    return PlainTextResponse(GUEST_JS, media_type="application/javascript", headers={"Cache-Control": "no-store"})


@router.get("/api/guest/view")
def guest_view(request: Request):
    """The ONLY data a guest can read: a masked wallet summary. No strategy ids, no keys, tokens, settings or logs."""
    row = _guest_or_owner(request)
    from paper_trading import wallet
    s = wallet.summary()
    closed = list(reversed(wallet.closed_positions()))[:20]
    return {
        "equity": round(float(wallet.equity()), 2), "cash": round(float(s.get("cash") or 0), 2),
        "pnl": round(float(wallet.equity()) - float(wallet.START_BALANCE), 2), "state": s.get("label") or s.get("state") or "",
        "open": [{"symbol": p["symbol"], "entry_price": p["entry_price"], "qty": p["qty"]} for p in wallet.open_positions()],
        "closed": [{"symbol": p["symbol"], "closed_at": str(p.get("closed_at") or "")[:16], "pnl": p.get("pnl"), "reason": p.get("close_reason") or ""}
                   for p in closed],
        "expires_text": pa.utc_pkt(row["expires_at"]) if row else "(owner preview)",
    }


class NewLink(BaseModel):
    label: str = "guest"
    ttl: str = "1h"
    max_uses: int = 1


@router.get("/api/guest-links")
def list_links(request: Request):
    _owner_only(request)
    return {"links": pa.list_links(), "notices": pa.notices(30), "options": {"ttl": list(pa.TTL_OPTIONS), "max_uses_cap": int(pa._cfg("guest_max_uses_cap"))},
            "status": pa.status_fields()["private_access"]}


def _owner_only(request: Request):
    if pa.guest_from_request(request) is not None:
        raise HTTPException(403, "forbidden")


@router.post("/api/guest-links")
def create_link(body: NewLink, request: Request):
    _owner_only(request)
    try:
        row, token, password = pa.create_link(body.label, body.ttl, body.max_uses)
    except ValueError as e:
        raise HTTPException(400, str(e))
    base = str(request.base_url).rstrip("/")
    if request.headers.get("x-forwarded-proto") == "https":
        base = base.replace("http://", "https://", 1)
    # The link and the password are shown ONCE here and never stored in plain text; the owner shares them through two channels.
    return {"id": row["id"], "label": row["label"], "url": f"{base}/g/{token}", "password": password,
            "expires_text": pa.utc_pkt(row["expires_at"]), "max_uses": row["max_uses"],
            "note": "Copy now. The link and the password cannot be shown again. Send them on two different channels."}


@router.post("/api/guest-links/revoke-all")
def revoke_all(request: Request):
    _owner_only(request)
    return {"revoked": pa.revoke_all()}


@router.post("/api/guest-links/{link_id}/revoke")
def revoke_one(link_id: str, request: Request):
    _owner_only(request)
    if not pa.revoke(link_id):
        raise HTTPException(404, "not found")
    return {"revoked": 1}


# ------------------------------------------------------------------ GRAND2 M1: QA link (owner makes it; QA sessions can never reach these)
class NewQa(BaseModel):
    minutes: int = 60


def _owner_only_strict(request: Request):
    _owner_only(request)
    if request.scope.get("sx_qa"):
        raise HTTPException(403, "forbidden")


@router.get("/api/qa-links")
def qa_list(request: Request):
    from sindhu_web import qa_access as qa
    _owner_only_strict(request)
    return {"links": qa.list_links(), "uses": qa.recent_uses(30), "options": list(qa.TTL_MINUTES)}


@router.post("/api/qa-links")
def qa_create(body: NewQa, request: Request):
    from sindhu_web import qa_access as qa
    _owner_only_strict(request)
    try:
        row, token = qa.create(body.minutes)
    except ValueError as e:
        raise HTTPException(400, str(e))
    base = str(request.base_url).rstrip("/")
    if request.headers.get("x-forwarded-proto") == "https":
        base = base.replace("http://", "https://", 1)
    return {"id": row["id"], "url": f"{base}/qa/{token}", "expires_at": row["expires_at"], "minutes": row["minutes"],
            "note": "Copy now: shown once. Read-only, expires automatically. Revoke it when finished."}


@router.post("/api/qa-links/{link_id}/revoke")
def qa_revoke(link_id: str, request: Request):
    from sindhu_web import qa_access as qa
    _owner_only_strict(request)
    if not qa.revoke(link_id):
        raise HTTPException(404, "not found")
    return {"revoked": 1}
