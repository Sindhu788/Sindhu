"""Home explainer (MASTER RUN P6): "Why does MAIN_WALLET have 0 trades?" in plain words, live from the wallet journal.

READ ONLY. Counts the last N days of MAIN_WALLET journal events (shadow = signal seen but no trade by design, reject = a gate said no,
pause = a strategy was auto-paused, entry = a trade was opened) and puts every reason into one of a few human categories, each with an
English and a Hinglish sentence. Nothing here writes to any table; MAIN_WALLET rows are only SELECTed.

The categories are matched on the reason text the wallet itself wrote (paper_trading/wallet.py and p1_gates.py). A reason that matches
nothing is counted under OTHER, never dropped, so the counts always add up to the number of events found."""
import time
from datetime import datetime, timedelta, timezone

DAYS = 3
STATEMENT_EN = "MAIN_WALLET is intentionally idle until a strategy passes the checks."
STATEMENT_HI = "MAIN_WALLET jaan-boojh kar khaali hai, jab tak koi strategy saare checks pass nahi karti. Ye koi kharabi nahi hai."

# (id, substrings matched case-insensitively against the journal reason, English, Hinglish)
CATEGORIES = (
    ("LONG_ONLY", ("long-only", "long only"),
     "The strategy gave a short (sell) signal. The wallet is a spot paper account and only takes long (buy) trades.",
     "Strategy ne short (bechne) ka signal diya. Ye wallet sirf long (kharidne) wale trades leta hai."),
    ("AUTO_PAUSED", ("auto-paused", "auto paused"),
     "The strategy was paused for this wallet automatically after poor results (profit factor or drawdown). Un-pausing is manual.",
     "Kharab results ke baad strategy is wallet ke liye apne aap ruk gayi. Dobara chalana sirf haath se hota hai."),
    ("FAILED_CLASS_SHADOW", ("shadow_validation_class",),
     "The strategy is in a validation class that is not allowed to trade this wallet (for example FAILED). Its signal is only watched (shadow).",
     "Strategy ki validation class is wallet ko trade karne ki ijazat nahi deti (jaise FAILED). Signal sirf dekha jata hai (shadow)."),
    ("TIMEFRAME_COIN_SHADOW", ("shadow_timeframe", "shadow_coin"),
     "The timeframe or coin is not on the allowed list for this wallet. The signal is only watched.",
     "Timeframe ya coin is wallet ki allowed list mein nahi. Signal sirf dekha jata hai."),
    ("MARKET_REGIME", ("regime_down", "regime_volatile", "regime_data_missing", "btc_below_200d", "trending_down", "market_state is"),
     "The market regime is bad for new long trades (BTC below its 200-day average, or the market is volatile or falling). The wallet stays in cash.",
     "Market ka haal naye long trade ke liye theek nahi (BTC 200-din ke average se neeche, ya market volatile/gir raha hai). Wallet cash mein rehta hai."),
    ("WALLET_PAUSED", ("wallet_paused", "whole wallet paused"),
     "The whole wallet is paused until the owner acknowledges.", "Poora wallet ruka hua hai, jab tak owner acknowledge na kare."),
    ("DAILY_LIMIT", ("daily loss limit", "mission target reached"),
     "A daily limit stopped new entries for today (loss limit, or the daily mission target was already reached).",
     "Aaj ki limit ne naye trades roke (nuksan ki limit, ya aaj ka mission target pehle hi pura)."),
    ("SAFETY_BRAKE", ("shock_pause", "drawdown_throttle", "kill switch"),
     "A safety brake is on (market shock pause, drawdown throttle or the kill switch).",
     "Safety brake lagi hai (market shock pause, drawdown throttle ya kill switch)."),
    ("SIZING_LIMITS", ("wallet full", "same-coin cap", "duplicate entry", "no free cash", "minimum notional", "risk limit", "no valid stop"),
     "A sizing or position limit said no (wallet full, same coin cap, no free cash, too small, too much open risk, or no valid stop-loss).",
     "Size ya position ki limit ne mana kiya (wallet full, same coin cap, cash nahi, bahut chhota trade, ya zyada open risk, ya sahi stop-loss nahi)."),
)
OTHER = ("OTHER", "Another gate said no (see the journal for the exact words).", "Kisi aur gate ne mana kiya (exact lafz Journal mein hain).")

_idle_cache = {"at": 0.0, "val": None}


def classify(reason):
    r = (reason or "").lower()
    for cid, keys, en, hi in CATEGORIES:
        if any(k in r for k in keys):
            return cid, en, hi
    return OTHER


def _rows(sql, params=()):
    from paper_trading import wallet as W
    return W._rows(sql, params)


def _idle_state():
    """The wallet's own idle explanation, cached 60 s (it may read market data). Never raises."""
    now = time.time()
    if _idle_cache["val"] is not None and now - _idle_cache["at"] < 60:
        return _idle_cache["val"]
    try:
        from paper_trading import wallet as W
        v = W.idle_state()
    except Exception:
        v = {"state": "UNKNOWN", "reason": "no data yet", "idle": True}
    _idle_cache.update(at=now, val=v)
    return v


def last_scan_at():
    try:
        from paper_trading.engine import engine
        return getattr(engine, "_last_tick_at", None)
    except Exception:
        return None


def why_idle(days=DAYS, now=None, with_idle_state=True):
    from paper_trading import wallet as W
    now = now or datetime.now(timezone.utc)
    since = (now - timedelta(days=days)).isoformat()
    out = {"days": days, "since": since, "generated_utc": now.isoformat(), "paper_only": True, "read_only": True,
           "statement_en": STATEMENT_EN, "statement_hi": STATEMENT_HI, "reasons": [], "signals_seen": 0, "entries": 0, "auto_paused_events": 0,
           "main_wallet_trades_total": None, "ok": True}
    try:
        rows = _rows("SELECT event, reason FROM wallet_journal WHERE wallet_id = ? AND created_at >= ? AND event IN ('shadow', 'reject', 'pause', 'entry')",
                     (W.WALLET_ID, since))
        total = _rows("SELECT COUNT(*) AS n FROM wallet_positions WHERE wallet_id = ?", (W.WALLET_ID,))
        out["main_wallet_trades_total"] = int((total[0] or {}).get("n", 0)) if total else 0
    except Exception as e:                               # tables not created yet / database unreachable: say so, never invent a number
        out.update(ok=False, error=type(e).__name__)
        rows = []
    counts, text = {}, {}
    for r in rows:
        ev = r["event"]
        if ev == "entry":
            out["entries"] += 1
            continue
        if ev == "pause":
            out["auto_paused_events"] += 1
            continue
        cid, en, hi = classify(r.get("reason"))
        counts[cid] = counts.get(cid, 0) + 1
        text[cid] = (en, hi)
    n = sum(counts.values())
    out["signals_seen"] = n
    for cid, c in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        out["reasons"].append({"id": cid, "count": c, "pct": round(100 * c / n, 1) if n else 0.0, "en": text[cid][0], "hi": text[cid][1]})
    if with_idle_state:
        out["idle_now"] = _idle_state()
    out["last_scan_at"] = last_scan_at()
    return out
