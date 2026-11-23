"""GRAND2 Part F: owner-only read-mostly endpoints (real-money meter, why-not-taken, coin cards, probation, change marks, today).
PAPER ONLY. Guests get 403 (Prompt 2 allowlist + this check); the QA link may GET but never POST. The only writes: owner approval flag and the
coin allow/block (through limits_v5: confirmation, ceilings, change log)."""
from fastapi import APIRouter, HTTPException, Request

from sindhu_web.api.school_v6 import owner_only

router = APIRouter()


def _mark_deploy():
    import os, threading
    tag = (os.environ.get("RENDER_GIT_COMMIT") or os.environ.get("SINDHU_COMMIT") or "")[:12]
    if tag and not os.environ.get("PYTEST_CURRENT_TEST"):
        from paper_trading import g2_features
        threading.Thread(target=g2_features.record_deploy, args=(tag,), daemon=True, name="g2-deploy-mark").start()


_mark_deploy()


def _guard(request: Request):
    owner_only(request)
    if request.scope.get("sx_qa") and request.method != "GET":
        raise HTTPException(403, "forbidden")


@router.get("/api/g2/realmoney")
def realmoney(request: Request):
    _guard(request)
    from paper_trading import g2_features as G
    return G.real_money_meter()


@router.post("/api/g2/realmoney/approval")
async def approval(request: Request):
    _guard(request)
    from paper_trading import g2_features as G
    b = await request.json()
    try:
        return {"approved": G.set_owner_approval(bool(b.get("on")), confirm=bool(b.get("confirm")))}
    except PermissionError:
        raise HTTPException(400, "confirmation required")


@router.get("/api/g2/whynot")
def whynot(request: Request, limit: int = 40):
    _guard(request)
    from paper_trading import g2_features as G
    return G.why_not_taken(max(1, min(int(limit), 100)))


@router.get("/api/g2/coins")
def coins(request: Request):
    _guard(request)
    from paper_trading import g2_features as G
    return G.coin_cards()


@router.post("/api/g2/coins/{symbol:path}")
async def coin_toggle(symbol: str, request: Request):
    _guard(request)
    from paper_trading import g2_features as G
    b = await request.json()
    try:
        return G.set_coin_allowed(symbol, bool(b.get("allowed")), confirm=bool(b.get("confirm")))
    except PermissionError:
        raise HTTPException(400, "confirmation required")
    except KeyError as e:
        raise HTTPException(404, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get("/api/g2/probation")
def probation(request: Request):
    _guard(request)
    from paper_trading import g2_features as G
    return G.probation()


@router.get("/api/g2/marks")
def marks(request: Request):
    _guard(request)
    from paper_trading import g2_features as G
    return G.change_marks()


@router.get("/api/g2/aaj")
def aaj(request: Request):
    _guard(request)
    from paper_trading import g2_features as G
    return G.aaj()


@router.get("/api/g2/replay/{position_id}")
def replay(position_id: str, request: Request):
    """C: one trade for the School chart replay: levels, why taken (journal gates), how it ended."""
    _guard(request)
    from paper_trading import wallet
    pos = next((p for p in wallet.closed_positions() + wallet.open_positions() if str(p.get("id")) == position_id), None)
    if not pos:
        raise HTTPException(404, "trade not found")
    j = [r for r in wallet.journal(500) if str(r.get("wallet_position_id")) == position_id]
    return {"position": {k: pos.get(k) for k in ("id", "symbol", "strategy_id", "strategy_name", "timeframe", "side", "entry_price", "stop_loss", "take_profit", "qty",
                                                  "opened_at", "closed_at", "exit_price", "pnl", "status", "exit_reason")},
            "journal": [{"event": r.get("event"), "at": r.get("created_at"), "reason": str(r.get("reason") or "")[:240]} for r in j[:12]],
            "coin": str(pos.get("symbol") or "").replace("/", ""), "paper_only": True}


# ------------------------------------------------------------------ AI (opinion only; no key -> calm state)
def _daily_ai_loop():
    import os, threading, time
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return

    def run():
        from datetime import datetime, timezone
        while True:
            try:
                n = datetime.now(timezone.utc)
                if n.hour * 60 + n.minute >= 18 * 60 + 35:            # 23:35 PKT, once a day
                    from paper_trading import ai_g2
                    ai_g2.send_daily_once()
            except Exception:
                pass
            time.sleep(1800)
    threading.Thread(target=run, daemon=True, name="g2-ai-daily").start()


_daily_ai_loop()


@router.get("/api/g2/ai/status")
def ai_status(request: Request):
    _guard(request)
    from paper_trading import ai_g2
    return ai_g2.status()


@router.post("/api/g2/ai/analyze")
async def ai_analyze(request: Request):
    _guard(request)
    import base64
    from paper_trading import ai_g2
    from school import data
    b = await request.json()
    coin, tf = str(b.get("coin", "")).upper(), str(b.get("tf", ""))
    if coin not in data.coins() or tf not in data.TF_MS:
        raise HTTPException(400, "coin ya timeframe galat")
    raw = str(b.get("image_b64") or "")
    if len(raw) > 6_000_000:
        raise HTTPException(413, "file bahut badi hai")
    try:
        img = base64.b64decode(raw, validate=False)
        return ai_g2.analyze(coin, tf, img)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except RuntimeError as e:
        raise HTTPException(502, "AI abhi jawab nahi de paya: " + str(e)[:80])


@router.get("/api/g2/ai/scoreboard")
def ai_scoreboard(request: Request):
    _guard(request)
    from paper_trading import ai_g2
    return ai_g2.scoreboard()


@router.get("/api/g2/ai/report")
def ai_report(request: Request, refresh: int = 0):
    _guard(request)
    from paper_trading import ai_g2
    qa = bool(request.scope.get("sx_qa"))
    return ai_g2.daily_report(refresh=bool(refresh) and not qa, allow_ai=not qa)
