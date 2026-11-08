"""Master plan V3 X14: explain a past decision from what was stored with it.

Usage (stable venv; reads the database the app is configured for - the local SQLite file by default):
    python tools/explain_decision.py <decision_id>
Prints the decision, its reason and the reproducibility block written by the engine (code commit, strategy spec hash, settings hash,
open time of the last CLOSED candle of every timeframe role) and says whether those candles can still be re-loaded: candles inside the
stored dataset (D:/sindhu_data, until 2026-11-04) can be; newer live-only candles may no longer be available (then it says so).
Decisions written before 8 Nov 2026 have no reproducibility block. No secrets are read or printed."""
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DATASET_END_MS = 1793836800000      # 2026-11-05 00:00 UTC (stored 1m dataset end)


def explain(decision_id):
    from data_engine import storage
    with storage.get_conn() as conn:
        row = conn.execute("SELECT id, exchange, symbol, direction, decision, reason, strategy_id, strategy_name, timeframe, "
                           "market_state, market_snapshot_json, created_at FROM paper_decision_log WHERE id = ?", (decision_id,)).fetchone()
    if row is None:
        return f"decision {decision_id}: not found"
    (did, ex, sym, direction, decision, reason, sid, sname, tf, mstate, snap_json, created) = tuple(row)
    snap = json.loads(snap_json) if snap_json else {}
    rep = snap.get("_repro")
    lines = [f"decision #{did} at {created}: {decision} {direction or ''} {sym} on {ex} ({tf})",
             f"  strategy: {sname} ({sid})", f"  reason: {reason}", f"  market state: {mstate}"]
    if not rep:
        lines.append("  reproducibility block: NOT STORED (decision older than 8 Nov 2026 or not a strategy decision)")
        return "\n".join(lines)
    lines += [f"  code commit: {rep.get('commit')}   strategy spec: {rep.get('spec_hash')} (version {rep.get('strategy_version')})",
              f"  settings hash: {rep.get('config_hash')}"]
    for role, ms in sorted((rep.get("candles") or {}).items()):
        when = datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        avail = "re-loadable from the stored dataset" if ms < DATASET_END_MS else "live candle: re-load from the exchange if it still serves it"
        lines.append(f"  candles[{role}]: last closed candle opened {when} ({avail})")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        raise SystemExit(2)
    print(explain(int(sys.argv[1])))
