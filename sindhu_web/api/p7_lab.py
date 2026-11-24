"""P7 (owner only, PAPER only): research-wallets overview with epochs + the Lab bina fee dashboard data.

GET  /api/p7/research-wallets        LAB wallets only (never MAIN) with profit/loss tag, epoch and previous epochs (read only)
GET  /api/p7/lab-nofee               Lab bina fee view: 3 cards (combined + with-fee shadow), tiers, per-strategy list, journal
POST /api/p7/lab-nofee/config        {changes: {...}, confirm: true}  Lab settings only, all-or-nothing, bounds checked in code

The scanner hook (offer/close -> lab_nofee_store) is NOT wired here; this router only reads and edits the Lab config."""
from fastapi import APIRouter, HTTPException, Request

router = APIRouter()


def _owner_only(request):
    from sindhu_web import private_access as pa
    if pa.guest_from_request(request) is not None:
        raise HTTPException(403, "forbidden")


def _epochs():
    """wallet_id -> {epoch, previous: [{archive_id, epoch, positions, archived_at}]}; empty when the migration was never applied (read only, never creates anything)."""
    out = {}
    try:
        from data_engine import storage
        with storage.get_conn() as conn:
            logs = conn.execute("SELECT wallet_id, epoch, archived_wallet_id, archived_at, positions_archived FROM wallet_epoch_log ORDER BY epoch").fetchall()
            cur = conn.execute("SELECT wallet_id, v FROM wallet_settings WHERE k = 'epoch'").fetchall()
    except Exception:
        return out
    for w, v in cur:
        try:
            out.setdefault(w, {"epoch": 1, "previous": []})["epoch"] = int(v)
        except (TypeError, ValueError):
            pass
    for w, e, aid, at, n in logs:
        out.setdefault(w, {"epoch": 1, "previous": []})["previous"].append({"epoch": e, "archive_id": aid, "archived_at": at, "positions": n})
    return out


@router.get("/api/p7/research-wallets")
def research_wallets(request: Request):
    _owner_only(request)
    from paper_trading import multi_wallet as M
    ep = _epochs()
    rows = []
    for c in M.all_summaries():
        if c.get("type") != "LAB":
            continue
        e = ep.get(c["id"], {"epoch": 1, "previous": []})
        pnl = c.get("pnl") or 0
        rows.append({**{k: c.get(k) for k in ("id", "name", "equity", "start_balance", "pnl", "open_positions", "closed_trades", "status", "state")},
                     "tag": "profit" if pnl > 0 else ("loss" if pnl < 0 else "flat"), "epoch": e["epoch"], "previous_epochs": e["previous"], "editable": True})
    return {"count": len(rows), "wallets": rows, "paper_only": True, "label": "Research wallets: experiment, real paisa nahi. MAIN_WALLET yahan nahi dikhta aur badla nahi ja sakta."}


@router.get("/api/p7/lab-nofee")
def lab_nofee_view(request: Request):
    _owner_only(request)
    from paper_trading import lab_nofee_store as S
    return S.view()


@router.post("/api/p7/lab-nofee/config")
async def lab_nofee_config(request: Request):
    _owner_only(request)
    try:
        b = await request.json()
    except Exception:
        b = {}
    if not isinstance(b, dict) or b.get("confirm") is not True or not isinstance(b.get("changes"), dict):
        raise HTTPException(400, "confirmation required: send {changes: {...}, confirm: true}")
    from paper_trading import lab_nofee_store as S
    cfg, errs = S.set_config(b["changes"])
    if errs:
        raise HTTPException(400, "; ".join(errs))
    return {"ok": True, "config": cfg, "note": "Lab settings saved. Agle offer se lagenge; khule trades nahi badalte."}
