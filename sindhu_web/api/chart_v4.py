"""Master plan V4 U6: small read-only events for the live BTC chart (behind the login session like every other /api route).

The browser gets candles and the live price straight from the exchange's public feed, so this endpoint never touches market
data. It only returns what the engine already recorded for BTC: scan decisions (paper_decision_trace, written by the engine's
own decision stream) turned into chart markers, the latest result per strategy for the scan checklist, and entry / stop /
target of open paper positions. Paper trading only: nothing here places, changes or closes an order. Missing data -> NOT VERIFIED.
"""
import re
from datetime import datetime, timezone

from fastapi import APIRouter

router = APIRouter()
NV = "NOT VERIFIED"

# gates after the entry rule that are risk / capacity limits (decision_trace.GATE_ORDER)
RISK_GATES = {"kill_switch", "drawdown_breaker", "same_coin_cap", "max_coins", "position_lock", "sizing"}
# the strategy's entry rule matched, but it was held back for a non-risk reason
HELD_GATES = {"strategy_state", "opposite_signal"}
MAX_MARKERS = 200


def _is_btc(sym):
    s = re.sub(r"[^A-Za-z0-9]", "", str(sym or "")).upper()
    return s.startswith("BTC") and s[3:] in ("", "USDT", "USD", "USDC") or s.endswith("BTCUSDT")


def marker_kind(outcome, failed_gate):
    """-> "buy" | "blocked" | "setup" | None (None = no marker, only the scan checklist sees it)."""
    if outcome == "opened":
        return "buy"
    if outcome == "dry_run":
        return "setup"
    if failed_gate in RISK_GATES:
        return "blocked"
    if failed_gate in HELD_GATES:
        return "setup"
    return None


def scan_state(outcome, failed_gate):
    """Checklist word for the latest decision of one strategy."""
    k = marker_kind(outcome, failed_gate)
    if k == "buy":
        return "opened"
    if k == "blocked":
        return "blocked"
    if k == "setup":
        return "match"
    if failed_gate == "market_data":
        return "no_data"
    return "wait"


def _iso_ms(v):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return v
    if n <= 0:
        return None
    return datetime.fromtimestamp(n / 1000.0 if n > 1e11 else n, tz=timezone.utc).isoformat()


def build(decisions, positions):
    markers, latest = [], {}
    for d in decisions:                                     # newest first (decision_trace.query)
        if not _is_btc(d.get("coin")):
            continue
        k = marker_kind(d.get("outcome"), d.get("failed_gate"))
        key = (d.get("strategy") or "?", d.get("timeframe") or "")
        if key not in latest:
            latest[key] = {"strategy": key[0], "timeframe": key[1], "ts": d.get("ts"), "outcome": d.get("outcome"),
                           "failed_gate": d.get("failed_gate"), "state": scan_state(d.get("outcome"), d.get("failed_gate")),
                           "reason": (d.get("reason") or "")[:200]}
        if k and len(markers) < MAX_MARKERS:
            markers.append({"ts": d.get("ts"), "kind": k, "strategy": d.get("strategy"), "timeframe": d.get("timeframe"),
                            "direction": d.get("direction"), "failed_gate": d.get("failed_gate"), "reason": (d.get("reason") or "")[:300]})
    trades = []
    for p in positions:
        if not _is_btc(p.get("symbol")):
            continue
        trades.append({"id": p.get("id"), "strategy": p.get("strategy_name") or p.get("strategy_id"), "direction": p.get("direction"),
                       "timeframe": p.get("timeframe"), "entry": p.get("entry_price"), "stop": p.get("stop_loss"),
                       "target": p.get("take_profit"), "opened_at": _iso_ms(p.get("entry_time")) or p.get("created_at")})
    scan_rows = sorted(latest.values(), key=lambda r: str(r.get("ts") or ""), reverse=True)
    return {"markers": markers, "open_trades": trades,
            "scan": {"ts": scan_rows[0]["ts"] if scan_rows else None, "rows": scan_rows[:12],
                     "vote": NV,                # the engine records no per-scan vote count for this view
                     "status": "ok" if scan_rows else NV}}


@router.get("/api/v4/chart/btc")
def chart_events(hours: int = 48):
    from paper_trading import decision_trace
    from data_engine import storage
    out = {"symbol": "BTC/USDT", "paper_only": True, "generated_at": datetime.now(timezone.utc).isoformat(), "hours": hours,
           "source": "paper_decision_trace + open paper_positions (no market data from the server)"}
    try:
        dec = decision_trace.query(coin="BTC", hours=hours, limit=500).get("decisions", [])
    except Exception:
        dec = []
    try:
        pos = storage.get_open_paper_positions()
    except Exception:
        pos = []
    out.update(build(dec, pos))
    if not dec:
        out["note"] = f"No BTC scan decision recorded in the last {hours} h: scan checklist is {NV}."
    return out
