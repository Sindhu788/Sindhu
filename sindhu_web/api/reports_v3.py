"""Master plan V3 follow-up wiring: read-only reports and the safety-status tiles for the System page, plus one write
(the owner acknowledging the 12 % drawdown level).

Every route here is behind the login session like every other /api route (sindhu_web/security.py middleware); the POST
also needs the X-Sindhu-Token header. Paper trading only: nothing here places or changes an order. Missing inputs are
reported as NOT VERIFIED, never guessed. Each tile/report is built fail-soft: one broken source never breaks the rest.
"""
import math
import os

from fastapi import APIRouter

router = APIRouter()
NV = "NOT VERIFIED"


def _clean(x):
    """JSON-safe copy: tuples become lists, inf/nan become None."""
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [_clean(v) for v in x]
    if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
        return None
    return x


@router.get("/api/edge-report")
def edge_report():
    from paper_trading import edge_report as er
    try:
        res = er.build_from_db()
    except Exception as e:
        return {"ok": False, "error": type(e).__name__, "disclaimer": er.DISCLAIMER, "strategies": {}}
    return {"ok": True, "disclaimer": er.DISCLAIMER, "strategies": _clean(res)}


def _expectations():
    """Backtest expectations per strategy id from the strategy library (win rate, sample size). Missing = not listed."""
    out = {}
    try:
        from backtest_engine import strategy_library
        for m in strategy_library.list_all():
            snap = (m or {}).get("backtest_snapshot") or {}
            wr, n = snap.get("win_rate"), snap.get("total_trades")
            if m.get("id") and wr is not None and n:
                out[m["id"]] = {"win_rate": float(wr) / 100.0, "n_trades": int(n)}
    except Exception:
        pass
    return out


@router.get("/api/drift-report")
def drift_report(period_days: int = 30):
    from paper_trading import drift_report as dr
    period_days = max(1, min(int(period_days), 365))
    try:
        exp = _expectations()
        from data_engine import storage
        ids = {t.get("strategy_id") for t in storage.list_closed_paper_positions(limit=5000) if t.get("strategy_id")}
        res = dr.run_from_db({s: e for s, e in exp.items() if s in ids}, period_days)
    except Exception as e:
        return {"ok": False, "error": type(e).__name__, "strategies": {}}
    summary = dr.scorecard_section(res) if res else "Drift: " + NV + " (no strategy has both a backtest and live trades)."
    return {"ok": True, "period_days": period_days, "summary": summary, "strategies": _clean(res)}


@router.get("/api/champion")
def champion():
    from paper_trading import champion_v3 as ch
    try:
        from data_engine.paths import CONFIG_DIR
        pairs = ch.load_pairs(os.path.join(CONFIG_DIR, "champion_pairs.json"))
    except Exception:
        pairs = []
    reports = []
    for p in pairs:
        try:
            reports.append({"pair": p, "result": _clean(ch.build_report_from_db(p))})
        except Exception as e:
            reports.append({"pair": p, "result": None, "error": type(e).__name__})
    return {"ok": True, "pairs": reports, "note": "Nothing is promoted automatically; only the owner can approve a change.",
            "message": "" if reports else "No champion/challenger pair is set up yet."}


@router.post("/api/wallet/drawdown/acknowledge")
def acknowledge_drawdown():
    from paper_trading import wallet
    try:
        cleared = bool(wallet.acknowledge_drawdown())
    except Exception as e:
        return {"ok": False, "error": type(e).__name__}
    return {"ok": True, "cleared": cleared,
            "message": "Entries allowed again (risk factor still applies)." if cleared else "Nothing to acknowledge."}


# ---------------------------------------------------------------- System page tiles (plain words)
def _tile(key, label, level, text):
    return {"key": key, "label": label, "level": level, "text": text}


def _drawdown():
    from paper_trading import wallet
    st = wallet.drawdown_state()
    if st.get("needs_ack"):
        return _tile("drawdown", "Loss throttle", "bad", "New entries are stopped until you acknowledge. " + str(st.get("message") or ""))
    if not st.get("entries_allowed", True):
        return _tile("drawdown", "Loss throttle", "bad", str(st.get("message") or "New entries paused until the next UTC day."))
    if int(st.get("level") or 0) > 0:
        return _tile("drawdown", "Loss throttle", "warn", str(st.get("message") or "Trade size is reduced."))
    return _tile("drawdown", "Loss throttle", "ok", "Normal. Down {:.1f}% from the account peak.".format(float(st.get("drawdown_pct") or 0)))


def _shock():
    from paper_trading import shock_watch
    st = shock_watch.status()
    if st.get("paused"):
        return _tile("shock", "Market shock pause", "bad", "New entries paused: " + str(st.get("reason") or "sudden market move"))
    return _tile("shock", "Market shock pause", "ok", "No sudden market move. Entries allowed.")


def _events():
    from paper_trading import event_calendar
    st = event_calendar.status()
    if not st.get("active"):
        if "error" in str(st.get("status") or "").lower():
            return _tile("events", "Event calendar", "warn", "Event list could not be read; the event pause is off.")
        return _tile("events", "Event calendar", "unknown", "No events listed.")
    if st.get("in_window"):
        return _tile("events", "Event calendar", "warn", "Inside an event window ({}): new entries paused.".format(st.get("event") or "scheduled event"))
    return _tile("events", "Event calendar", "ok", str(st.get("status") or "Events listed; none active right now."))


def _depeg():
    from paper_trading import depeg_watch
    st = depeg_watch.status()
    if st.get("paused"):
        return _tile("depeg", "Stablecoin price check", "bad", "New entries paused: " + str(st.get("reason") or "the dollar coin is off its price"))
    return _tile("depeg", "Stablecoin price check", "ok", "Dollar coin is holding its price.")


def _crosscheck():
    from paper_trading import cross_check
    if cross_check.BOARD.status() == "ACTIVE":
        return _tile("crosscheck", "Second-exchange check", "ok", "Active: prices are compared with a second exchange.")
    return _tile("crosscheck", "Second-exchange check", "unknown", "Not available: no second exchange has answered yet.")


def _context():
    from paper_trading import context_data
    r = context_data.CONTEXT.reachability()
    bad = [k for k, v in (r or {}).items() if v == "NOT REACHABLE"]
    good = [k for k, v in (r or {}).items() if v == "REACHABLE"]
    if bad:
        return _tile("context", "Extra market data", "warn", "Cannot reach: " + ", ".join(sorted(bad)) + ". Those inputs are skipped.")
    if good:
        return _tile("context", "Extra market data", "ok", "Reachable: " + ", ".join(sorted(good)) + ".")
    return _tile("context", "Extra market data", "unknown", "Not checked yet.")


def _limits():
    from paper_trading import limit_guardian
    last = limit_guardian.last()
    if not last:
        return _tile("limits", "Free-plan limits", "unknown", "Not measured yet.")
    lvl = last.get("level")
    if lvl == "OK":
        return _tile("limits", "Free-plan limits", "ok", "All within the free-plan limits.")
    return _tile("limits", "Free-plan limits", "bad" if lvl == "CRITICAL" else "warn", "; ".join(last.get("reasons") or []) or "Close to a limit.")


def _quality():
    from paper_trading import data_quality
    s = data_quality.BOARD.summary()
    blocked, degraded, okn = s.get("BLOCKED", 0), s.get("DEGRADED", 0), s.get("OK", 0)
    if blocked:
        names = sorted(c for c, v in (s.get("coins") or {}).items() if v == "BLOCKED")[:5]
        return _tile("quality", "Data quality", "bad", "{} coin(s) have bad data, no new entries there: {}".format(blocked, ", ".join(names)))
    if degraded:
        return _tile("quality", "Data quality", "warn", "{} coin(s) have slightly doubtful data; {} are fine.".format(degraded, okn))
    if not okn:
        return _tile("quality", "Data quality", "unknown", "No coin checked yet.")
    return _tile("quality", "Data quality", "ok", "{} coin(s) checked, data looks fine.".format(okn))


_TILES = (("drawdown", _drawdown), ("shock", _shock), ("events", _events), ("depeg", _depeg),
          ("crosscheck", _crosscheck), ("context", _context), ("limits", _limits), ("quality", _quality))


@router.get("/api/safety-status")
def safety_status():
    tiles = []
    for key, fn in _TILES:
        try:
            tiles.append(fn())
        except Exception:
            tiles.append(_tile(key, key, "unknown", "Could not be read right now."))
    return {"ok": True, "tiles": tiles}


# Master plan V4 M1: the Mission API is mounted through this router (same login protection), so server.py needs no change.
from sindhu_web.api import mission_v4 as _mission_v4  # noqa: E402
router.include_router(_mission_v4.router)

# Master plan V4 U6: the live-chart events API (/api/v4/chart/btc), mounted the same way (login-protected, server.py unchanged).
from sindhu_web.api import chart_v4 as _chart_v4  # noqa: E402
router.include_router(_chart_v4.router)

# Master plan V4 D2: session statistics (Asia / Europe / US), read-only, same router and login protection.
from sindhu_web.api import session_stats_v4 as _session_stats_v4  # noqa: E402
router.include_router(_session_stats_v4.router)
