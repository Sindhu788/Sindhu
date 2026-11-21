"""GGM API for the owner app (Phase 4), under /api/mobile/v1/ggm. Same bearer auth, rate limits, audit, envelope and snapshot cache as
mobile_v1 / mobile_grand. Demo-scope devices get 403 demo_forbidden. PAPER ONLY. Read-only, except:
  POST /crash        M3 sanitised crash report (paper_trading/ggm_crash.py)
Owner WRITES (custom LAB create, per-strategy pause / resume) do NOT live here: they go through POST /control/action with the
control-token rules (sindhu_web/mobile_control.py: lab_custom_create, lab_strategy_pause, lab_strategy_resume).

GET /ggm/edge             R6 edge card                     GET /ggm/performance      P1 strip (MAIN / LAB / forward test, separate)
GET /ggm/scorecard        R1 slim scorecard                GET /ggm/leaderboard      T5
GET /ggm/heatmap          T9                               GET /ggm/alerts           W8 alerts & errors
GET /ggm/replay/{id}      T4 trade replay                  GET /ggm/widget           M2 home-screen widget numbers
GET /ggm/lab              custom LAB list (+ auto cards)   GET /ggm/lab/{id}         LAB detail (auto or custom) with per-strategy status
GET /ggm/lab-strategies   picker for a new custom LAB      GET /devices              M6 paired devices with last seen"""
import re
from datetime import datetime, timezone

from fastapi import APIRouter, Request

from sindhu_web.api import mobile_v1 as V

router = APIRouter()
BASE = V.BASE
_LAB = re.compile(r"^(LAB-[1-5]|LAB-[0-9a-f]{8})$")
_TRADE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
FAST, SLOW = 60, 600


def _auth(request, endpoint):
    dev, err = V.authed(request, endpoint)
    if err is not None:
        return None, err
    if V.is_demo(dev):
        return None, V.envelope(request, None, 403, "demo_forbidden")
    return dev, None


def _serve(request, endpoint, key, fn, ttl=FAST):
    dev, err = _auth(request, endpoint)
    if err is not None:
        return err
    try:
        data = V.snapshot(("ggm",) + tuple(key), fn, ttl)
    except KeyError:
        return V.envelope(request, None, 404, "not_found")
    except PermissionError:
        return V.envelope(request, None, 403, "main_forbidden")
    except Exception as e:
        return V.envelope(request, None, 503, f"unavailable:{type(e).__name__}")
    return V.envelope(request, data)


def _flag(name):
    from paper_trading import grand_risk
    return grand_risk.flag(name)


def _off(request, name):
    return None if _flag(name) else V.envelope(request, None, 404, "feature_off")


# ------------------------------------------------------------------ R6 / P1 / R1
@router.get(BASE + "/ggm/edge")
def edge(request: Request):
    from paper_trading import ggm
    return _off(request, "ggm_edge_card") or _serve(request, "ggm/edge", ("edge",), ggm.edge_status)


@router.get(BASE + "/ggm/performance")
def performance(request: Request):
    from paper_trading import ggm
    return _off(request, "ggm_perf_strip") or _serve(request, "ggm/performance", ("perf",), ggm.perf_strip)


def slim_scorecard():
    from paper_trading import ggm
    s = ggm.scorecard()
    keep = ("trades", "rebalances", "win_pct", "total_pct", "avg_rr", "pf", "max_dd_pct", "sharpe", "vs_btc_pct", "dsr")

    def row(r):
        return {"strategy_id": r.get("strategy_id"), "name": r.get("name"), "timeframe": r.get("timeframe"), "verdict": r.get("verdict"),
                "window": r.get("window"), "before_total_pct": (r.get("before") or {}).get("total_pct"),
                "after": {k: (r.get("after") or {}).get(k) for k in keep}, "fees_pct_of_capital": r.get("fees_pct_of_capital")}
    return {"generated_utc": s.get("generated_utc"), "note": s.get("note"), "fee_rule": s.get("fee_rule"), "passing": s.get("passing"),
            "total": s.get("total"), "daily": [row(r) for r in s.get("daily") or []], "library": [row(r) for r in s.get("library") or []],
            "fee_killers": s.get("fee_killers") or [], "paper_only": True}


@router.get(BASE + "/ggm/scorecard")
def scorecard(request: Request):
    return _off(request, "ggm_scorecard") or _serve(request, "ggm/scorecard", ("scorecard",), slim_scorecard, ttl=SLOW)


# ------------------------------------------------------------------ T5 / T9 / W8 / T4
@router.get(BASE + "/ggm/leaderboard")
def leaderboard(request: Request):
    from paper_trading import ggm_trading as T
    return _off(request, "t5_leaderboard") or _serve(request, "ggm/leaderboard", ("leaderboard",), T.leaderboard)


@router.get(BASE + "/ggm/heatmap")
def heatmap(request: Request):
    from paper_trading import ggm_trading as T
    return _off(request, "t9_heatmap") or _serve(request, "ggm/heatmap", ("heatmap",), T.heatmap)


@router.get(BASE + "/ggm/alerts")
def alerts(request: Request):
    from paper_trading import ggm_alerts as AL

    def build():
        d = AL.collect(limit=150)
        return {"items": d["items"], "counts": d["counts"], "paper_only": True}
    return _off(request, "w8_alerts_page") or _serve(request, "ggm/alerts", ("alerts",), build)


@router.get(BASE + "/ggm/replay/{trade_id}")
def replay(trade_id: str, request: Request):
    if not _TRADE.match(trade_id or ""):
        return V.envelope(request, None, 404, "not_found")
    from paper_trading import ggm_trading as T
    return _off(request, "t4_replay") or _serve(request, "ggm/replay", ("replay", trade_id), lambda: T.replay(trade_id), ttl=SLOW)


# ------------------------------------------------------------------ M2 widget
def widget_data():
    from paper_trading import ggm
    e = ggm.edge_status()
    today = None
    try:
        p = ggm.perf_strip()
        rows = {r["row"]: r for r in p["rows"]}
        m = (rows.get("MAIN") or {}).get("periods", {}).get("today") or {}
        lab = (rows.get("LAB") or {}).get("periods", {}).get("today") or {}
        today = {"main_pnl": m.get("net_pnl"), "lab_pnl": lab.get("net_pnl"), "main_trades": m.get("trades"), "lab_trades": lab.get("trades")}
    except Exception:
        today = None
    return {"forward_day": e.get("forward_day") or 0, "forward_days_total": e.get("forward_days_total") or 90, "edge_line": e.get("line"),
            "passing": e.get("passing"), "total": e.get("total"), "today": today, "paper_only": True}


@router.get(BASE + "/ggm/widget")
def widget(request: Request):
    return _serve(request, "ggm/widget", ("widget",), widget_data)


# ------------------------------------------------------------------ M1 LAB (read side; writes go through /control/action)
def lab_list():
    from paper_trading import lab_web as L
    o = L.overview()
    return {"count": o["count"], "counts": o["counts"], "auto": o["auto"], "custom": o["custom"], "max_custom": o["max_custom"],
            "disclaimer_hi": o["disclaimer_hi"], "disclaimer_en": o["disclaimer_en"], "paper_only": True}


@router.get(BASE + "/ggm/lab")
def lab(request: Request):
    return _serve(request, "ggm/lab", ("lab",), lab_list)


@router.get(BASE + "/ggm/lab/{wallet_id}")
def lab_detail(wallet_id: str, request: Request):
    if wallet_id.upper().startswith("MAIN"):
        dev, err = _auth(request, "ggm/lab/{id}")
        return err or V.envelope(request, None, 403, "main_forbidden")
    if not _LAB.match(wallet_id or ""):
        return V.envelope(request, None, 404, "not_found")
    from paper_trading import lab_web as L

    def build():
        d = L.detail(wallet_id)
        d["equity_curve"] = d.get("equity_curve", [])[-400:]
        d["drawdown_curve"] = d.get("drawdown_curve", [])[-400:]
        return d
    return _serve(request, "ggm/lab/{id}", ("lab", wallet_id), build)


@router.get(BASE + "/ggm/lab-strategies")
def lab_strategies(request: Request):
    from paper_trading import lab_web as L
    return _serve(request, "ggm/lab-strategies", ("labstrat",), lambda: {"strategies": L.strategy_catalogue(), "max_custom": L.MAX_CUSTOM,
                                                                          "rules": {"name": "3-40: letters, numbers, - _", "balance": [L.BAL_MIN, L.BAL_MAX]}},
                  ttl=SLOW)


# ------------------------------------------------------------------ M6 devices (last seen)
def devices_view(now=None):
    from sindhu_web import mobile_auth as MA
    now = now or datetime.now(timezone.utc)
    out = []
    for d in MA.list_devices():
        seen = None
        try:
            t = datetime.fromisoformat(str(d.get("last_seen") or "").replace("Z", "+00:00"))
            seen = (now - (t if t.tzinfo else t.replace(tzinfo=timezone.utc))).days
        except Exception:
            seen = None
        out.append({"id": d["id"], "name": d["name"], "created_at": d["created_at"], "last_seen": d["last_seen"], "days_since_seen": seen,
                    "revoked": d["revoked"], "demo": "demo" in (d.get("scopes") or []), "stale": bool(not d["revoked"] and seen is not None and seen > 30)})
    active = [d for d in out if not d["revoked"]]
    return {"devices": out, "active": len(active), "stale": sum(1 for d in active if d["stale"]),
            "note": "A device not seen for 30 days is marked stale; revoke it with the control action device_revoke."}


@router.get(BASE + "/devices")
def devices(request: Request):
    dev, err = _auth(request, "devices")
    if err is not None:
        return err
    return V.envelope(request, devices_view())


# ------------------------------------------------------------------ M3 crash reports
@router.post(BASE + "/crash")
async def crash(request: Request):
    dev, err = _auth(request, "crash")
    if err is not None:
        return err
    if not _flag("m3_crash_reports"):
        return V.envelope(request, None, 404, "feature_off")
    b = await V._json_body(request)
    from starlette.concurrency import run_in_threadpool
    from paper_trading import ggm_crash as C
    status, out = await run_in_threadpool(C.store, dev["id"], b)
    return V._no_store(status, out)
