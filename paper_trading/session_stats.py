"""Master plan V4 D2: paper results by trading session (read-only, measures only - it never changes a setting or blocks a trade).

Sessions are fixed UTC hour blocks, non-overlapping, taken from the ENTRY time of each closed trade (the moment the decision was made):
    Asia    00:00-08:00 UTC (05:00-13:00 PKT)
    Europe  08:00-16:00 UTC (13:00-21:00 PKT)
    US      16:00-24:00 UTC (21:00-05:00 PKT)
For each session and each book (MAIN_WALLET, research paper books): trades n, win rate, profit factor, net P&L (fees inside the stored P&L).

Flag (honest, never rounded up):
    TOO EARLY            n < 30 closed trades in that session
    LOSES CONSISTENTLY   n >= 30, net P&L < 0, profit factor < 1, and >= 2/3 of the ISO weeks with trades were negative (>= 3 weeks)
    LOSING, NOT CONSISTENT  n >= 30 and net P&L < 0, but the weekly test above does not hold
    NO LOSS FLAG         n >= 30 and net P&L >= 0
A flag is information for the owner; acting on it (lower size / skip hours, X6) is a separate, registered decision.
"""
from datetime import datetime, timedelta, timezone

MIN_TRADES = 30
SESSIONS = (("Asia", 0, 8), ("Europe", 8, 16), ("US", 16, 24))
PKT = timedelta(hours=5)
TOO_EARLY, CONSISTENT, NOT_CONSISTENT, NO_FLAG = "TOO EARLY", "LOSES CONSISTENTLY", "LOSING, NOT CONSISTENT", "NO LOSS FLAG"


def parse_time(v):
    """UTC datetime from an ISO string or an epoch number (seconds or milliseconds); None if unreadable."""
    if v is None or v == "":
        return None
    try:
        if isinstance(v, (int, float)) or (isinstance(v, str) and v.strip().lstrip("-").replace(".", "", 1).isdigit()):
            x = float(v)
            if x > 1e11:                      # milliseconds
                x /= 1000.0
            return datetime.fromtimestamp(x, tz=timezone.utc)
        d = datetime.fromisoformat(str(v).strip().replace("Z", "+00:00"))
        return d.astimezone(timezone.utc) if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def session_of(dt):
    h = dt.astimezone(timezone.utc).hour
    for name, a, b in SESSIONS:
        if a <= h < b:
            return name
    return None


def _label(name, a, b):
    def hh(h):
        return f"{h % 24:02d}:00"
    return f"{hh(a)}-{hh(b)} UTC ({hh(a + 5)}-{hh(b + 5)} PKT)"


def _stats(rows):
    pnls = [r["pnl"] for r in rows]
    n = len(pnls)
    wins = [p for p in pnls if p > 0]
    gross_win, gross_loss = sum(wins), -sum(p for p in pnls if p < 0)
    net = sum(pnls)
    pf = None if gross_loss == 0 else gross_win / gross_loss
    weeks = {}
    for r in rows:
        y, w, _ = r["at"].isocalendar()
        weeks[(y, w)] = weeks.get((y, w), 0.0) + r["pnl"]
    neg_weeks = sum(1 for v in weeks.values() if v < 0)
    if n < MIN_TRADES:
        flag = TOO_EARLY
    elif net < 0 and pf is not None and pf < 1 and len(weeks) >= 3 and neg_weeks * 3 >= 2 * len(weeks):
        flag = CONSISTENT
    elif net < 0:
        flag = NOT_CONSISTENT
    else:
        flag = NO_FLAG
    return {"n": n, "win_rate_pct": round(len(wins) / n * 100, 1) if n else None,
            "profit_factor": None if pf is None else round(pf, 2), "profit_factor_note": "no losing trade" if n and pf is None else None,
            "net_pnl": round(net, 4), "weeks_with_trades": len(weeks), "negative_weeks": neg_weeks, "flag": flag}


def compute(trades):
    """trades: iterable of dicts with an entry time (`at`, or entry_time/opened_at/created_at) and `pnl`. Unreadable rows are counted, not guessed."""
    buckets = {name: [] for name, _a, _b in SESSIONS}
    skipped = 0
    for t in trades:
        at = parse_time(t.get("at") or t.get("entry_time") or t.get("opened_at") or t.get("created_at"))
        pnl = t.get("pnl")
        try:
            pnl = float(pnl)
        except (TypeError, ValueError):
            pnl = None
        if at is None or pnl is None:
            skipped += 1
            continue
        buckets[session_of(at)].append({"at": at, "pnl": pnl})
    out = []
    for name, a, b in SESSIONS:
        s = _stats(buckets[name])
        s.update({"session": name, "hours": _label(name, a, b)})
        out.append(s)
    return {"sessions": out, "trades": sum(s["n"] for s in out), "skipped_unreadable": skipped,
            "flagged": [s["session"] for s in out if s["flag"] == CONSISTENT]}


def _main_wallet_trades():
    from paper_trading import wallet
    return [{"at": p.get("opened_at"), "pnl": p.get("pnl")} for p in wallet.closed_positions()]


def _research_trades(days):
    from data_engine import storage
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    rows = storage.list_closed_paper_positions(limit=20000, since_iso=since)
    return [{"at": r.get("entry_time") or r.get("created_at"), "pnl": r.get("pnl")} for r in rows]


def report(days=90, loaders=None):
    """Both books. Each book fails soft (status NOT VERIFIED + reason) so one broken table never hides the other."""
    loaders = loaders or {"MAIN_WALLET": _main_wallet_trades, "research": lambda: _research_trades(days)}
    now = datetime.now(timezone.utc)
    books = {}
    for book, fn in loaders.items():
        try:
            books[book] = dict(compute(fn()), status="OK")
        except Exception as exc:
            books[book] = {"status": "NOT VERIFIED", "why": type(exc).__name__}
    return {"generated": f"{now:%Y-%m-%d %H:%M} UTC ({now + PKT:%H:%M} PKT)", "min_trades_for_a_flag": MIN_TRADES,
            "session_from": "entry time of each closed trade (UTC)", "research_window_days": days, "books": books,
            "note": "Paper trading only. A flag is information; changing size or hours needs a registered, tested decision.",
            "paper_only": True}
