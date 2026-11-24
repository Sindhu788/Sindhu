"""GGM web API (owner session; writes also need X-Sindhu-Token via sindhu_web/security.py). PAPER ONLY. Read endpoints unless noted.

GET  /api/v6/ggm/edge                 R6 edge status card
GET  /api/v6/ggm/scorecard            R1 + R2 scorecard (report only)
GET  /api/v6/ggm/performance          P1 performance strip (MAIN / LAB / forward test, separate)
GET  /api/v6/ggm/why-idle             P6 why MAIN_WALLET is idle (journal reasons, last 3 days, read only)
Further GGM endpoints are added below their item ID."""
from fastapi import APIRouter, HTTPException, Request
from fastapi.concurrency import run_in_threadpool

router = APIRouter()
P = "/api/v6/ggm"


def _owner_only(request):
    from sindhu_web import private_access as pa
    if pa.guest_from_request(request) is not None:
        raise HTTPException(403, "forbidden")


def _on(name):
    from paper_trading import ggm
    if not ggm.flag(name):
        raise HTTPException(404, "feature off")


@router.get(P + "/edge")
async def edge(request: Request):
    _owner_only(request)
    _on("ggm_edge_card")
    from paper_trading import ggm
    return await run_in_threadpool(ggm.edge_status)


@router.get(P + "/scorecard")
async def scorecard(request: Request):
    _owner_only(request)
    _on("ggm_scorecard")
    from paper_trading import ggm
    return await run_in_threadpool(ggm.scorecard)


@router.get(P + "/performance")
async def performance(request: Request):
    _owner_only(request)
    _on("ggm_perf_strip")
    from paper_trading import ggm
    return await run_in_threadpool(ggm.perf_strip)


@router.get(P + "/why-idle")
async def why_idle(request: Request, days: int = 3):
    """P6: why MAIN_WALLET has no (or few) trades: the last `days` days of journal reasons in plain words. Read only, owner only."""
    _owner_only(request)
    from paper_trading import home_explainer
    return await run_in_threadpool(home_explainer.why_idle, max(1, min(int(days), 30)))


async def _body(request):
    try:
        b = await request.json()
    except Exception:
        b = {}
    return b if isinstance(b, dict) else {}


# ------------------------------------------------------------------ R4 pre-registration (owner write: CSRF token via security.py)
@router.get(P + "/prereg")
async def prereg_list(request: Request):
    _owner_only(request)
    _on("ggm_prereg")
    from paper_trading import ggm_prereg as R
    return {"items": await run_in_threadpool(R.list_all), "defaults": R.DEFAULTS, "standard_bar": R.STANDARD_BAR}


@router.post(P + "/prereg")
async def prereg_create(request: Request):
    _owner_only(request)
    _on("ggm_prereg")
    b = await _body(request)
    if not b.get("confirm"):
        raise HTTPException(400, "confirmation required: a pre-registration can never be edited")
    from paper_trading import ggm_prereg as R

    def go():
        try:
            return R.create(b, actor="owner:web", supersedes=b.get("supersedes") or None)
        except KeyError:
            raise HTTPException(404, "superseded id not found")
        except ValueError as e:
            raise HTTPException(400, str(e))
    return {"ok": True, "item": await run_in_threadpool(go)}


@router.get(P + "/prereg/{pid}.md")
async def prereg_md(pid: str, request: Request):
    _owner_only(request)
    from fastapi.responses import PlainTextResponse
    from paper_trading import ggm_prereg as R
    r = await run_in_threadpool(R.get, pid)
    if not r:
        raise HTTPException(404, "not found")
    return PlainTextResponse(R.markdown(r), media_type="text/markdown; charset=utf-8")


# ------------------------------------------------------------------ R5 monthly scoreboard
@router.get(P + "/scoreboard")
async def scoreboard(request: Request):
    _owner_only(request)
    _on("ggm_scoreboard")
    from paper_trading import ggm_jobs as J
    saved = await run_in_threadpool(J.scoreboards)
    current = await run_in_threadpool(lambda: J.build_scoreboard(month=__import__("datetime").datetime.utcnow().strftime("%Y-%m")))
    return {"saved": saved, "current_month_so_far": current}


@router.get(P + "/scoreboard/{month}.pdf")
async def scoreboard_pdf(month: str, request: Request):
    _owner_only(request)
    import re
    from fastapi.responses import Response
    from paper_trading import ggm_jobs as J
    if not re.fullmatch(r"\d{4}-\d{2}", month):
        raise HTTPException(400, "month YYYY-MM")
    sb = (await run_in_threadpool(J.scoreboards)).get(month) or await run_in_threadpool(lambda: J.build_scoreboard(month=month))
    pdf = J.pdf_bytes(f"SINDHU Edge scoreboard {month}", sb["text"].splitlines())
    return Response(pdf, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="sindhu_scoreboard_{month}.pdf"'})


# ------------------------------------------------------------------ T1-T9
@router.get(P + "/paper-vs-live")
async def paper_vs_live(request: Request):
    _owner_only(request)
    from paper_trading import ggm_trading as T
    return T.paper_vs_live()


@router.get(P + "/execution")
async def execution(request: Request):
    _owner_only(request)
    _on("t2_exec_quality")
    from paper_trading import ggm_trading as T
    return await run_in_threadpool(T.execution_quality)


@router.get(P + "/shadow-real")
async def shadow_real(request: Request):
    _owner_only(request)
    _on("t3_shadow_real")
    from paper_trading import ggm_trading as T
    return await run_in_threadpool(T.shadow_real)


@router.get(P + "/replay/{trade_id}")
async def replay(trade_id: str, request: Request):
    _owner_only(request)
    _on("t4_replay")
    from paper_trading import ggm_trading as T

    def go():
        try:
            return T.replay(trade_id)
        except KeyError:
            raise HTTPException(404, "unknown trade")
    return await run_in_threadpool(go)


@router.get(P + "/leaderboard")
async def leaderboard(request: Request):
    _owner_only(request)
    _on("t5_leaderboard")
    from paper_trading import ggm_trading as T
    return await run_in_threadpool(T.leaderboard)


@router.get(P + "/ruin")
async def ruin(request: Request, strategy_id: str = "", win_pct: float = 40.0, avg_win_r: float = 2.0, avg_loss_r: float = 1.0,
               risk_pct: float = 1.0, n_trades: int = 200):
    _owner_only(request)
    _on("t6_ruin")
    from paper_trading import ggm_trading as T

    def go():
        rm = T.r_multiples_of(strategy_id) if strategy_id else None
        if strategy_id and len(rm or []) < 10:
            raise HTTPException(400, f"only {len(rm or [])} paper trades for this strategy (need 10); use win % + R instead")
        return T.risk_of_ruin(rm, win_pct, avg_win_r, avg_loss_r, risk_pct, n_trades)
    return await run_in_threadpool(go)


@router.get(P + "/position-size")
async def position_size(request: Request, account: float, risk_pct: float, entry: float, stop: float):
    _owner_only(request)
    _on("t7_sizer")
    from paper_trading import ggm_trading as T
    try:
        return T.position_size(account, risk_pct, entry, stop)
    except ValueError as e:
        raise HTTPException(400, str(e))


@router.get(P + "/benchmarks")
async def benchmarks(request: Request, start: str, end: str = "", start_cap: float = 100.0):
    _owner_only(request)
    _on("t8_benchmarks")
    from paper_trading import ggm, ggm_trading as T
    a, b = ggm._ts(start), ggm._ts(end) if end else ggm.now_utc()
    if a is None or b is None:
        raise HTTPException(400, "start / end must be dates")
    return await run_in_threadpool(lambda: T.benchmarks(a, b, start_cap))


@router.get(P + "/heatmap")
async def heatmap(request: Request):
    _owner_only(request)
    _on("t9_heatmap")
    from paper_trading import ggm_trading as T
    return await run_in_threadpool(T.heatmap)


@router.get(P + "/catchup")
async def catchup(request: Request):
    _owner_only(request)
    from paper_trading import ggm_jobs as J
    return {"log": list(reversed(await run_in_threadpool(J.catchup_log)))[:200], "gap_minutes": J.SCAN_GAP_MIN}


@router.get(P + "/flags")
async def flags(request: Request):
    _owner_only(request)
    from paper_trading import grand_risk as G
    return {k: v for k, v in G.all_flags().items() if k.startswith(("ggm_", "t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9", "t10", "w", "m3"))}


# ------------------------------------------------------------------ W8 alerts & errors, W9 restore drill
@router.get(P + "/alerts")
async def alerts(request: Request):
    _owner_only(request)
    _on("w8_alerts_page")
    from paper_trading import ggm_alerts as AL
    return await run_in_threadpool(AL.collect)


@router.get(P + "/backup")
async def backup(request: Request):
    _owner_only(request)
    from paper_trading import grand_risk as G
    return await run_in_threadpool(G.backup_status)


@router.post(P + "/restore-drill")
async def restore_drill(request: Request):
    _owner_only(request)
    b = await _body(request)
    if not b.get("confirm"):
        raise HTTPException(400, "confirmation required")
    from paper_trading import ggm_alerts as AL

    def go():
        try:
            return AL.drill_now()
        except PermissionError:
            raise HTTPException(404, "feature off")
        except ValueError as e:
            raise HTTPException(429, str(e))
    return {"ok": True, "result": await run_in_threadpool(go)}
