"""Master plan V4 M1: the owner's "$3 per day" mission, measured honestly on the PAPER MAIN_WALLET.

Engineering truth (shown on the page): $3 on a $100 wallet is 3 % per day; no professional fund does that consistently. This module
only MEASURES. It never adds risk to chase the target. Its one rule is stricter-only: once today's net paper P&L reaches the target, the
wallet takes no new entries for the rest of the UTC day ("Target pura"). The daily loss limit and every MAIN_WALLET rule stay as they are.

"Today" is the wallet's own day (UTC), the same day the -5 % daily loss limit uses, so both rules always agree. Net P&L = equity now minus
the equity at the start of the day (fees and slippage already inside, open positions marked to the latest price).
"""
from collections import OrderedDict
from datetime import datetime, timedelta, timezone

TARGET_USD = 3.0


def _v4(key, default):
    """Master plan V4 D5: value from config/sindhu_v4.json (validated; risk values stricter-only); `default` when absent/invalid."""
    try:
        from paper_trading import config_v4
        return config_v4.get(key)
    except Exception:
        return default


def target_usd():
    return float(_v4("mission_target_usd", TARGET_USD))
NV = "NOT VERIFIED"
PAPER_LABEL = "PAPER TRADING — asli paisa nahi"
TRUTH = ("$3 roz = $100 wallet par 3 % roz. Koi professional fund yeh lagataar nahi kar pata. Yeh page sirf imaandari se naapta hai; "
         "target ke liye risk kabhi nahi badhaya jaata.")


def _fmt(ts):
    try:
        from paper_trading import timefmt
        return timefmt.fmt_datetime(ts)
    except Exception:
        return ts or "—"


def _day_of(iso):
    try:
        return datetime.fromisoformat(str(iso).replace("Z", "+00:00")).astimezone(timezone.utc).strftime("%Y-%m-%d")
    except Exception:
        return None


def today_net(w=None):
    """(net_usd, equity, day_start_equity) for the wallet's current UTC day."""
    from paper_trading import wallet as _w
    w = w or _w
    eq = w.equity()
    start = w._day_start_equity(eq)
    return eq - start, eq, start


def target_reached(w=None):
    """True when today's net paper P&L is at or above the target. Any error -> False (the other gates still decide)."""
    try:
        net, _eq, _start = today_net(w)
        return net >= target_usd() - 1e-9
    except Exception:
        return False


def _btc_buy_hold(w):
    """BTC buy-and-hold over the same period the mission has been tracked, from the wallet's own BTC mark. NOT VERIFIED when no mark."""
    try:
        cur = w._marks.get("BTC/USDT") or w._marks.get("BTCUSDT")
        if not cur:
            return {"status": NV, "why": "no current BTC price in this process yet"}
        start = w._get("mission_btc_start")
        if not start:
            w._set("mission_btc_start", f"{float(cur):.8f}")
            w._set("mission_btc_start_at", datetime.now(timezone.utc).isoformat())
            start = cur
        start = float(start)
        pct = (float(cur) / start - 1) * 100
        return {"status": "OK", "since": _fmt(w._get("mission_btc_start_at")), "pct": round(pct, 2),
                "usd_on_100": round(pct, 2), "start_price": round(start, 2), "price": round(float(cur), 2)}
    except Exception as exc:
        return {"status": NV, "why": type(exc).__name__}


def status(days=30):
    from paper_trading import wallet as w
    w.ensure()
    net, eq, start = today_net(w)
    today = w._utc_day()
    closed = w.closed_positions()
    opens = w.open_positions()

    def trade_row(p):
        return {"strategy": p.get("strategy_name") or p.get("strategy_id"), "symbol": p.get("symbol"),
                "entry": p.get("entry_price"), "exit": p.get("exit_price"), "pnl": None if p.get("pnl") is None else round(p["pnl"], 4),
                "reason": p.get("close_reason") or ("open" if p.get("status") == "open" else "—"),
                "opened": _fmt(p.get("opened_at")), "closed": _fmt(p.get("closed_at")) if p.get("closed_at") else "—"}

    todays = [trade_row(p) for p in closed if _day_of(p.get("closed_at")) == today]
    todays += [trade_row(p) for p in opens if _day_of(p.get("opened_at")) == today]

    per_day = OrderedDict()
    for p in closed:
        d = _day_of(p.get("closed_at"))
        if d:
            per_day[d] = per_day.get(d, 0.0) + float(p.get("pnl") or 0.0)
    per_day[today] = net                     # today = live net incl. open positions
    end = datetime.strptime(today, "%Y-%m-%d")
    first = min(per_day) if per_day else today
    cal = []
    for i in range(days - 1, -1, -1):
        d = (end - timedelta(days=i)).strftime("%Y-%m-%d")
        if d < first:
            continue
        v = round(per_day.get(d, 0.0), 2)
        cal.append({"day": d, "pnl": v, "hit": v >= target_usd()})
    vals = [c["pnl"] for c in cal]

    def total(n):
        return round(sum(c["pnl"] for c in cal[-n:]), 2)

    return {
        "label": PAPER_LABEL, "truth": TRUTH, "target_usd": target_usd(), "day_utc": today,
        "today": {"net_usd": round(net, 2), "progress_pct": round(net / target_usd() * 100, 1), "pct_of_wallet": round(net / start * 100, 2) if start else None,
                  "equity": round(eq, 2), "day_start_equity": round(start, 2), "target_reached": net >= target_usd() - 1e-9},
        "rules": ["Aaj ka P&L $3 ho jaaye to aaj koi nayi entry nahi (Target pura ✅).",
                  "Daily loss limit (-5 %) lage to aaj ke liye band.",
                  "Har trade ka risk MAIN_WALLET ke 1 % rule se zyada kabhi nahi."],
        "trades_today": todays,
        "history": {"days": cal, "days_hit": sum(1 for c in cal if c["hit"]), "days_missed": sum(1 for c in cal if not c["hit"]),
                    "week_total": total(7), "month_total": total(30), "avg_per_day": round(sum(vals) / len(vals), 2) if vals else None,
                    "best_day": max(cal, key=lambda c: c["pnl"]) if cal else None, "worst_day": min(cal, key=lambda c: c["pnl"]) if cal else None},
        "btc_buy_hold": _btc_buy_hold(w),
        "paper_only": True,
    }
