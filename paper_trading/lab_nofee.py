"""Lab "bina fee" (P7 part B): isolated PAPER research books. Label everywhere: "Lab, bina fee, sirf dekhne ke liye, real paisa nahi".

Pure Python, standard library only. It deliberately imports NOTHING from paper_trading (not wallet.py, not multi_wallet.py), so no code path can reach MAIN_WALLET
(tests/test_lab_nofee.py checks this by reading the imports). Persistence is done by the caller (see migrations/ and scripts/p7_apply_dev.py).

* Each strategy has its own $100 book; one combined $100 book is shared by all strategies. Long and short.
* Primary numbers are WITHOUT fees; a with-fee shadow number (0.15 % per side) is kept next to them.
* Sizing: risk up to $1 per trade, sized by the strategy's EXACT own stop (the stop/target are never changed). Stop distance < 0.5 % -> skip and log "stop too tight".
* Per-trade notional <= $100; combined exposure <= $500; <= 30 concurrent trades in the combined book; daily loss stop $10 (combined book); a strategy book never
  exceeds its own equity as exposure (no leverage). A hit cap = skip + journal line.
* Tiers Best / Average / Worst from the rolling 30-day win rate; < 20 trades = "abhi kam data" (not ranked); hysteresis against flapping.
All constants live in LabConfig; the settings page edits only these (validate_config)."""
import datetime as dt
from dataclasses import dataclass, asdict, fields

LABEL = "Lab, bina fee, sirf dekhne ke liye, real paisa nahi"
FOOTER = "paper research, advice nahi"
TIER_BEST, TIER_AVG, TIER_WORST, TIER_FEW = "Best", "Average", "Worst", "abhi kam data"


@dataclass
class LabConfig:
    start_balance: float = 100.0
    risk_per_trade: float = 1.0
    min_stop_pct: float = 0.5            # percent distance entry -> stop
    max_notional: float = 100.0
    combined_exposure_cap: float = 500.0
    max_concurrent: int = 30
    daily_loss_stop: float = 10.0
    fee_shadow_pct: float = 0.15         # per side, percent
    tier_window_days: int = 30
    tier_min_trades: int = 20
    best_win_rate: float = 0.55
    worst_win_rate: float = 0.40
    tier_hysteresis: float = 0.03


_BOUNDS = {"start_balance": (10, 10000), "risk_per_trade": (0.1, 10), "min_stop_pct": (0.1, 5), "max_notional": (10, 1000), "combined_exposure_cap": (50, 5000),
           "max_concurrent": (1, 100), "daily_loss_stop": (1, 100), "fee_shadow_pct": (0, 1), "tier_window_days": (7, 180), "tier_min_trades": (5, 200),
           "best_win_rate": (0.3, 0.9), "worst_win_rate": (0.1, 0.6), "tier_hysteresis": (0, 0.1)}


def validate_config(values, base=None):
    """Returns (LabConfig, errors). Unknown keys are errors; out-of-range values are errors; nothing is partially applied when errors exist."""
    base = base or LabConfig()
    cur = asdict(base)
    errs = []
    for k, v in (values or {}).items():
        if k not in _BOUNDS:
            errs.append(f"unknown setting: {k}")
            continue
        try:
            x = type(cur[k])(float(v))
        except (TypeError, ValueError):
            errs.append(f"{k}: not a number")
            continue
        lo, hi = _BOUNDS[k]
        if not (lo <= x <= hi):
            errs.append(f"{k}: must be between {lo} and {hi}")
        else:
            cur[k] = x
    if cur["worst_win_rate"] >= cur["best_win_rate"]:
        errs.append("worst_win_rate must be below best_win_rate")
    return (base if errs else LabConfig(**cur)), errs


# ------------------------------------------------------------------ sizing and PnL
def size_trade(entry, stop, cfg):
    """Returns (qty, notional, risk, None) or (0, 0, 0, reason). Risk = |entry - stop| x qty, capped by max_notional (risk then falls below $1)."""
    if not (entry and entry > 0 and stop and stop > 0) or entry == stop:
        return 0.0, 0.0, 0.0, "bad entry or stop"
    dist = abs(entry - stop)
    if dist / entry * 100.0 < cfg.min_stop_pct:
        return 0.0, 0.0, 0.0, "stop too tight"
    qty = cfg.risk_per_trade / dist
    notional = qty * entry
    if notional > cfg.max_notional:
        qty = cfg.max_notional / entry
        notional = cfg.max_notional
    return qty, notional, qty * dist, None


def pnl(side, qty, entry, exit_price):
    """No-fee PnL. Long: gain when price rises. Short: gain when price falls."""
    return qty * (exit_price - entry) * (1.0 if side == "long" else -1.0)


def fee_cost(qty, entry, exit_price, fee_pct):
    return fee_pct / 100.0 * qty * (entry + exit_price)


def _day(ts):
    return ts.date().isoformat() if hasattr(ts, "date") else str(ts)[:10]


class Book:
    def __init__(self, name, cfg, kind):
        self.name, self.cfg, self.kind = name, cfg, kind
        self.balance = cfg.start_balance            # no fees (primary)
        self.balance_fee = cfg.start_balance        # shadow with fees
        self.open = {}
        self.closed = []

    def open_notional(self):
        return sum(p["notional"] for p in self.open.values())

    def equity_cap(self):
        return max(self.balance, 0.0)

    def day_pnl(self, day):
        return sum(t["pnl"] for t in self.closed if t["closed_day"] == day)


class LabBook:
    """All Lab books: one per strategy plus the combined book. offer() / close() are the only mutators."""

    def __init__(self, cfg=None):
        self.cfg = cfg or LabConfig()
        self.strategies = {}
        self.combined = Book("COMBINED", self.cfg, "combined")
        self.journal = []

    def _book(self, sid):
        if sid not in self.strategies:
            self.strategies[sid] = Book(sid, self.cfg, "strategy")
        return self.strategies[sid]

    def _log(self, ts, book, event, code, why, offer):
        self.journal.append({"ts": ts, "book": book, "event": event, "code": code, "reason": why, "strategy": offer.get("strategy_id"), "symbol": offer.get("symbol")})

    def offer(self, o, now):
        """o: {id, strategy_id, symbol, side 'long'|'short', entry, stop, target(optional)}. Returns {book: 'opened'|reason code}."""
        cfg = self.cfg
        qty, notional, risk, bad = size_trade(o["entry"], o["stop"], cfg)
        out = {}
        sb = self._book(o["strategy_id"])
        for book in (sb, self.combined):
            if bad:
                code = "STOP_TOO_TIGHT" if bad == "stop too tight" else "BAD_PRICES"
                self._log(now, book.name, "skip", code, bad if bad != "stop too tight" else "stop too tight (distance < %.1f %%)" % cfg.min_stop_pct, o)
                out[book.name] = code
                continue
            if o["id"] in book.open:
                out[book.name] = "DUPLICATE"
                continue
            why = None
            if book.kind == "combined":
                if book.day_pnl(_day(now)) <= -cfg.daily_loss_stop:
                    why = ("DAILY_LOSS_STOP", f"daily loss stop ${cfg.daily_loss_stop:g} reached")
                elif len(book.open) >= cfg.max_concurrent:
                    why = ("MAX_CONCURRENT", f"{cfg.max_concurrent} concurrent trades cap")
                elif book.open_notional() + notional > cfg.combined_exposure_cap + 1e-9:
                    why = ("EXPOSURE_CAP", f"combined exposure cap ${cfg.combined_exposure_cap:g}")
            if why is None and book.open_notional() + notional > book.equity_cap() + 1e-9 and book.kind == "strategy":
                why = ("WALLET_EXPOSURE_CAP", "strategy book exposure would exceed its own balance")
            if why is None and book.kind == "combined" and book.balance <= 0:
                why = ("WALLET_EMPTY", "combined book has no balance")
            if why:
                self._log(now, book.name, "skip", why[0], why[1], o)
                out[book.name] = why[0]
                continue
            book.open[o["id"]] = {"id": o["id"], "strategy_id": o["strategy_id"], "symbol": o["symbol"], "side": o["side"], "entry": float(o["entry"]), "stop": float(o["stop"]),
                                  "target": o.get("target"), "qty": qty, "notional": notional, "risk": risk, "opened": now}
            self._log(now, book.name, "entry", "OPENED", f"{o['side']} {o['symbol']} risk ${risk:.2f} notional ${notional:.2f}", o)
            out[book.name] = "opened"
        return out

    def close(self, oid, exit_price, now, reason="exit"):
        """Closes the trade in every book that holds it. Returns list of closed trade dicts."""
        done = []
        for book in list(self.strategies.values()) + [self.combined]:
            p = book.open.pop(oid, None)
            if not p:
                continue
            g = pnl(p["side"], p["qty"], p["entry"], float(exit_price))
            fee = fee_cost(p["qty"], p["entry"], float(exit_price), self.cfg.fee_shadow_pct)
            t = {**p, "book": book.name, "exit": float(exit_price), "closed": now, "closed_day": _day(now), "reason": reason, "pnl": g, "pnl_fee": g - fee, "fee": fee}
            book.balance += g
            book.balance_fee += g - fee
            book.closed.append(t)
            done.append(t)
            self._log(now, book.name, "exit", "CLOSED", f"{p['symbol']} pnl {g:+.2f} (with fee {g - fee:+.2f})", p)
        return done

    # ------------------------------------------------------------------ views
    @staticmethod
    def _stats(book):
        c = book.closed
        wins = [t for t in c if t["pnl"] > 0]
        return {"balance": round(book.balance, 4), "balance_with_fee": round(book.balance_fee, 4), "pnl": round(book.balance - book.cfg.start_balance, 4),
                "pnl_with_fee": round(book.balance_fee - book.cfg.start_balance, 4), "trades": len(c), "win_rate": (len(wins) / len(c)) if c else None,
                "open": len(book.open), "open_notional": round(book.open_notional(), 4)}

    def summary(self):
        return {"label": LABEL, "config": asdict(self.cfg), "combined": self._stats(self.combined),
                "strategies": {s: self._stats(b) for s, b in sorted(self.strategies.items())}}


# ------------------------------------------------------------------ tiers
def classify(trades, now, cfg, prev=None):
    """trades: iterable of {closed (datetime), pnl}. Rolling window cfg.tier_window_days. Returns {tier, win_rate, n}.
    Fewer than tier_min_trades -> 'abhi kam data' (never ranked). Hysteresis: a strategy keeps its previous tier until the win rate moves a further
    cfg.tier_hysteresis past the threshold."""
    lo = now - dt.timedelta(days=cfg.tier_window_days)
    w = [t for t in trades if t["closed"] >= lo]
    n = len(w)
    if n < cfg.tier_min_trades:
        return {"tier": TIER_FEW, "win_rate": None, "n": n}
    wr = sum(1 for t in w if t["pnl"] > 0) / n
    h = cfg.tier_hysteresis
    if prev == TIER_BEST:
        tier = TIER_BEST if wr >= cfg.best_win_rate - h else (TIER_WORST if wr <= cfg.worst_win_rate else TIER_AVG)
    elif prev == TIER_WORST:
        tier = TIER_WORST if wr <= cfg.worst_win_rate + h else (TIER_BEST if wr >= cfg.best_win_rate else TIER_AVG)
    else:
        tier = TIER_BEST if wr >= cfg.best_win_rate else (TIER_WORST if wr <= cfg.worst_win_rate else TIER_AVG)
    return {"tier": tier, "win_rate": wr, "n": n}


def tiers(book, now, prev=None):
    prev = prev or {}
    return {sid: classify(b.closed, now, book.cfg, (prev.get(sid) or {}).get("tier")) for sid, b in book.strategies.items()}


def tier_difference_report(tier_map, book):
    """Monthly report only: do tiers really differ? Mean per-trade no-fee PnL by tier; says 'not enough trades' instead of a claim."""
    by = {}
    for sid, t in tier_map.items():
        if t["tier"] == TIER_FEW:
            continue
        by.setdefault(t["tier"], []).extend(x["pnl"] for x in book.strategies[sid].closed)
    rows = {k: {"trades": len(v), "mean_pnl": sum(v) / len(v)} for k, v in by.items() if v}
    enough = all(r["trades"] >= 100 for r in rows.values()) and TIER_BEST in rows and TIER_WORST in rows
    return {"tiers": rows, "claim_allowed": enough, "note": "report only; no claim before enough trades (>= 100 per tier)" if not enough else "enough trades to compare (still not a promise)"}


# ------------------------------------------------------------------ Telegram text (private chat only; sender is injected by the caller)
def telegram_signal(offer, tier):
    return (f"\U0001F9EA Lab signal ({tier})\n• {offer['symbol']} {offer['side']}\n• entry {offer['entry']:g}, stop {offer['stop']:g}\n"
            f"• {LABEL}\n{FOOTER}")


def telegram_daily(summary, tier_map, day):
    c = summary["combined"]
    lines = [f"\U0001F4CA Lab daily summary {day}", f"• combined book: {c['balance']:.2f} (with fee {c['balance_with_fee']:.2f}), trades {c['trades']}, open {c['open']}"]
    best = [s for s, t in tier_map.items() if t["tier"] == TIER_BEST]
    worst = [s for s, t in tier_map.items() if t["tier"] == TIER_WORST]
    lines += [f"• best tier: {', '.join(best) or 'none yet'}", f"• worst tier: {', '.join(worst) or 'none yet'}", LABEL, FOOTER]
    return "\n".join(lines)
