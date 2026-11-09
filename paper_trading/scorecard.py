"""Weekly scorecard (read-only): performance by group / strategy / coin, confidence calibration and RECOMMENDED pauses.

Never changes anything - pauses are only recommended, with sample size and a Wilson interval so small samples are not
over-read. Works on SQLite (local) and Postgres (Cloud) through data_engine.storage.
"""
import math
from datetime import datetime, timezone

from paper_trading import timefmt
from paper_trading.pattern_stats import MIN_SAMPLE_SIZE, wilson_interval

CALIBRATION_CUTOFF = "2026-09-17"          # confidence was recalibrated on this date; older trades are not comparable
MIN_CALIBRATION_TRADES = 100                # below this the buckets say nothing
BUCKETS = ((0, 50), (50, 60), (60, 70), (70, 80), (80, 101))


def _to_dt(v):
    if v is None:
        return None
    try:
        if isinstance(v, (int, float)) or str(v).isdigit():
            return datetime.fromtimestamp(float(v) / 1000.0, tz=timezone.utc)
        return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except Exception:
        return None


def load_trades(conn):
    rows = conn.execute(
        "SELECT p.symbol, p.entry_time, p.pnl, p.strategy_id, p.strategy_name, p.confidence, g.group_key "
        "FROM paper_positions p LEFT JOIN paper_strategy_groups g ON g.strategy_id = p.strategy_id "
        "WHERE p.status != 'open' AND p.pnl IS NOT NULL").fetchall()
    return [{"symbol": r[0], "entry": _to_dt(r[1]), "pnl": float(r[2]), "strategy_id": r[3],
             "strategy": r[4] or r[3] or "?", "confidence": None if r[5] is None else float(r[5]),
             "group": r[6] or "unclassified"} for r in rows]


def stats(trades):
    n = len(trades)
    wins = [t["pnl"] for t in trades if t["pnl"] > 0]
    losses = [t["pnl"] for t in trades if t["pnl"] <= 0]
    gross_w, gross_l = sum(wins), -sum(losses)
    avg_w = gross_w / len(wins) if wins else 0.0
    avg_l = -gross_l / len(losses) if losses else 0.0
    pf = (gross_w / gross_l) if gross_l > 0 else None
    return {"n": n, "wins": len(wins), "win_rate": round(100.0 * len(wins) / n, 1) if n else None,
            "avg_win": round(avg_w, 4), "avg_loss": round(avg_l, 4),
            "expectancy": round(sum(t["pnl"] for t in trades) / n, 4) if n else None,
            "pnl": round(sum(t["pnl"] for t in trades), 2), "profit_factor": round(pf, 2) if pf is not None else None}


def group_by(trades, key):
    out = {}
    for t in trades:
        out.setdefault(t[key], []).append(t)
    return {k: stats(v) for k, v in out.items()}


def recommend_pauses(trades):
    """Wilson-aware: 'pause' only when the 95% upper bound of the win rate is below the break-even win rate."""
    by = {}
    for t in trades:
        by.setdefault(t["strategy"], []).append(t)
    pauses, watch = [], []
    for name, ts in by.items():
        s = stats(ts)
        if s["n"] < MIN_SAMPLE_SIZE or s["pnl"] >= 0 or (s["profit_factor"] or 0) >= 1:
            continue
        breakeven = (abs(s["avg_loss"]) / (s["avg_win"] + abs(s["avg_loss"]))) if (s["avg_win"] + abs(s["avg_loss"])) else 0.5
        lo, hi = wilson_interval(s["wins"], s["n"])
        row = {"strategy": name, **s, "breakeven_win_rate": round(100 * breakeven, 1),
               "win_rate_ci95": [round(100 * lo, 1), round(100 * hi, 1)]}
        (pauses if hi < breakeven else watch).append(row)
    key = lambda r: r["pnl"]
    return {"pause": sorted(pauses, key=key), "watch": sorted(watch, key=key),
            "insufficient_sample": sum(1 for ts in by.values() if len(ts) < MIN_SAMPLE_SIZE)}


def calibration(trades, cutoff=CALIBRATION_CUTOFF):
    cut = datetime.fromisoformat(cutoff).replace(tzinfo=timezone.utc)
    post = [t for t in trades if t["entry"] and t["entry"] >= cut and t["confidence"] is not None]
    if len(post) < MIN_CALIBRATION_TRADES:
        return {"cutoff": cutoff, "trades": len(post), "status": f"too few trades after {cutoff} ({len(post)} < {MIN_CALIBRATION_TRADES}) - no calibration claim"}
    rows = []
    for lo, hi in BUCKETS:
        b = [t for t in post if lo <= t["confidence"] < hi]
        if b:
            rows.append({"bucket": f"{lo}-{min(hi, 100)}", "n": len(b), "predicted_mean": round(sum(t["confidence"] for t in b) / len(b), 1),
                         "actual_win_rate": round(100.0 * sum(t["pnl"] > 0 for t in b) / len(b), 1)})
    pos = [t["confidence"] for t in post if t["pnl"] > 0]
    neg = [t["confidence"] for t in post if t["pnl"] <= 0]
    auc = None
    if pos and neg:
        auc = round(sum((a > b) + 0.5 * (a == b) for a in pos for b in neg) / (len(pos) * len(neg)), 3)
    return {"cutoff": cutoff, "trades": len(post), "buckets": rows, "auc": auc, "status": "ok"}


def build(trades):
    return {"overall": stats(trades), "by_group": group_by(trades, "group"), "by_coin": group_by(trades, "symbol"),
            "by_strategy": group_by(trades, "strategy"), "calibration": calibration(trades),
            "recommendations": recommend_pauses(trades)}


def render_markdown(card, title="SINDHU weekly scorecard"):
    o = card["overall"]
    L = [f"# {title}", "", f"Generated {timefmt.fmt_datetime(datetime.now(timezone.utc))} (read-only; nothing is paused automatically).", "",
         f"**Overall:** {o['n']} closed trades, win rate {o['win_rate']}%, avg win {o['avg_win']}, avg loss {o['avg_loss']}, "
         f"expectancy {o['expectancy']}, profit factor {o['profit_factor']}, PnL {o['pnl']}.", "", "## By group", "",
         "| Group | Trades | Win % | Avg win | Avg loss | Expectancy | PF | PnL |", "|---|---|---|---|---|---|---|---|"]
    for k, s in sorted(card["by_group"].items()):
        L.append(f"| {k} | {s['n']} | {s['win_rate']} | {s['avg_win']} | {s['avg_loss']} | {s['expectancy']} | {s['profit_factor']} | {s['pnl']} |")
    for title2, key in (("Worst 8 coins", "by_coin"),):
        L += ["", f"## {title2}", "", "| Coin | Trades | Win % | PF | PnL |", "|---|---|---|---|---|"]
        for k, s in sorted(card[key].items(), key=lambda kv: kv[1]["pnl"])[:8]:
            L.append(f"| {k} | {s['n']} | {s['win_rate']} | {s['profit_factor']} | {s['pnl']} |")
    L += ["", "## Worst 10 strategies (any sample size)", "", "| Strategy | Trades | Win % | PF | PnL |", "|---|---|---|---|---|"]
    for k, s in sorted(card["by_strategy"].items(), key=lambda kv: kv[1]["pnl"])[:10]:
        L.append(f"| {k[:60]} | {s['n']} | {s['win_rate']} | {s['profit_factor']} | {s['pnl']} |")
    r = card["recommendations"]
    L += ["", f"## Recommended pauses (n >= {MIN_SAMPLE_SIZE}, win-rate 95% upper bound below break-even)", ""]
    L += ["| Strategy | Trades | Win % (95% CI) | Break-even win % | PF | PnL |", "|---|---|---|---|---|---|"]
    for x in r["pause"]:
        L.append(f"| {x['strategy'][:60]} | {x['n']} | {x['win_rate']} ({x['win_rate_ci95'][0]}-{x['win_rate_ci95'][1]}) | {x['breakeven_win_rate']} | {x['profit_factor']} | {x['pnl']} |")
    if not r["pause"]:
        L.append("| (none statistically conclusive) | | | | | |")
    L += ["", f"Watch-list (n >= {MIN_SAMPLE_SIZE}, losing, but not yet conclusive): {len(r['watch'])}. Strategies below {MIN_SAMPLE_SIZE} trades (no conclusion possible): {r['insufficient_sample']}.", ""]
    for x in r["watch"][:10]:
        L.append(f"- {x['strategy'][:60]}: {x['n']} trades, win {x['win_rate']}% (CI {x['win_rate_ci95'][0]}-{x['win_rate_ci95'][1]}), PF {x['profit_factor']}, PnL {x['pnl']}")
    c = card["calibration"]
    L += ["", f"## Confidence calibration (trades on/after {c['cutoff']} only)", "", c["status"]]
    if c.get("buckets"):
        L += ["", "| Confidence bucket | Trades | Predicted mean | Actual win % |", "|---|---|---|---|"]
        L += [f"| {b['bucket']} | {b['n']} | {b['predicted_mean']} | {b['actual_win_rate']} |" for b in c["buckets"]]
        L.append(f"\nAUC {c['auc']} (0.5 = no predictive value).")
    return "\n".join(L) + "\n"


# ---- master plan V3 O2: compact weekly scorecard message for the owner's private chat ------------------------------
def top_issues(card, edge=None, drift_flagged=None, limits=None, n=3):
    """Up to n issues, most severe first. Pure; every input optional (missing = simply no issue from that source)."""
    items = []
    lim = limits or {}
    if lim.get("level") in ("CRITICAL", "WARN"):
        items.append((0 if lim["level"] == "CRITICAL" else 2, f"Limits {lim['level']}: " + ("; ".join(lim.get("reasons") or []) or "see System page")))
    for x in ((card or {}).get("recommendations") or {}).get("pause", [])[:3]:
        items.append((1, f"Pause recommended: {str(x['strategy'])[:40]} ({x['n']} trades, PnL {x['pnl']})"))
    if drift_flagged:
        items.append((3, f"Drift flagged: {', '.join(sorted(drift_flagged))[:80]}"))
    sysedge = (edge or {}).get("__SYSTEM__")
    if sysedge and sysedge.get("status") == "NO EDGE DEMONSTRATED":
        items.append((4, "System edge: no edge demonstrated yet"))
    w = len(((card or {}).get("recommendations") or {}).get("watch", []))
    if w:
        items.append((5, f"{w} losing strategies on the watch-list"))
    items.sort(key=lambda t: t[0])
    return [t[1] for t in items[:n]]


def build_weekly_message(card, edge=None, drift_line=None, limits=None, strategy_counts=None, drift_flagged=None, now=None):
    """Plain text (no markup), redacted, under 3500 chars. Shows only; never changes anything."""
    now = now or datetime.now(timezone.utc)
    o = (card or {}).get("overall") or {}
    L = [f"SINDHU weekly scorecard {now.strftime('%Y-%m-%d')}, {timefmt.fmt_time(now)} (paper trading, read-only)"]   # V4 T1
    sc = strategy_counts or {}
    L.append("Strategies: " + (", ".join(f"{k} {v}" for k, v in sc.items()) if sc else "count NOT VERIFIED"))
    L.append(f"Closed trades {o.get('n', 0)}, win rate {o.get('win_rate')}%, profit factor {o.get('profit_factor')}, "
             f"expectancy {o.get('expectancy')}, PnL {o.get('pnl')}")
    if edge and edge.get("__SYSTEM__"):
        s = edge["__SYSTEM__"]
        counts = {}
        for k, r in edge.items():
            if k != "__SYSTEM__":
                counts[r["status"]] = counts.get(r["status"], 0) + 1
        L.append(f"Edge: system {s['status']}; per strategy " + (", ".join(f"{v} {k}" for k, v in sorted(counts.items())) or "none"))
    else:
        L.append("Edge: NOT VERIFIED")
    L.append(drift_line or "Drift: NOT VERIFIED")
    lim = limits or {}
    L.append(f"Limits: {lim.get('level', 'NOT VERIFIED')}" + (" - " + "; ".join(lim.get("reasons") or []) if lim.get("reasons") else ""))
    iss = top_issues(card, edge, drift_flagged, limits)
    L.append("Top issues:")
    L += [f"{i}. {t}" for i, t in enumerate(iss, 1)] or ["none"]
    try:
        from paper_trading.alerts_v3 import redact_text
        return redact_text("\n".join(L))[:3500]
    except Exception:
        return "\n".join(L)[:3500]


def gather_weekly_message():
    """Collects live inputs, each source fail-soft, and returns the message text."""
    card = {"overall": {}, "recommendations": {}}
    edge = drift_line = limits = None
    flagged = []
    counts = {}
    try:
        from data_engine import storage
        with storage.get_conn() as conn:
            card = build(load_trades(conn))
    except Exception:
        pass
    try:
        from paper_trading import edge_report
        edge = edge_report.build_from_db()
    except Exception:
        pass
    try:
        from backtest_engine import strategy_library
        from data_engine import storage
        from paper_trading import drift_report as dr
        metas = strategy_library.list_all()
        for m in metas:
            st = str(m.get("status") or "unknown")
            counts[st] = counts.get(st, 0) + 1
        exp = {}
        for m in metas:
            snap = (m or {}).get("backtest_snapshot") or {}
            if m.get("id") and snap.get("win_rate") is not None and snap.get("total_trades"):
                exp[m["id"]] = {"win_rate": float(snap["win_rate"]) / 100.0, "n_trades": int(snap["total_trades"])}
        ids = {t.get("strategy_id") for t in storage.list_closed_paper_positions(limit=5000) if t.get("strategy_id")}
        res = dr.run_from_db({s: e for s, e in exp.items() if s in ids}, 30)
        if res:
            drift_line = dr.scorecard_section(res)
            flagged = [s for s, r in res.items() if r["flags"]]
    except Exception:
        pass
    try:
        from paper_trading import limit_guardian
        limits = limit_guardian.last() or None
    except Exception:
        pass
    return build_weekly_message(card, edge, drift_line, limits, counts, flagged)
