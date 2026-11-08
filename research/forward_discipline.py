"""Master plan V3 V4: forward-test discipline. PURE module (no I/O, no database, no network).

Rules encoded here (docs/FORWARD_TEST_PROTOCOL.md):
  1. Pre-registration: a strategy's config is hashed and frozen before its forward clock starts.
  2. Any config/rule change RESTARTS the clock for that strategy (history is kept, trades before the restart do not count).
  3. No verdict (positive or negative) with fewer than MIN_FORWARD_TRADES forward trades -> "TOO EARLY".
  4. No verdict before FIRST_VERDICT_DATE (2027-01-05), whatever the trade count.
  5. No peeking: only trades OPENED at/after the clock start count; earlier trades are never mixed in.
Nothing here changes any strategy, setting or gate. It only labels."""
import hashlib
import json
import math
import random
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

FORWARD_TEST_START = datetime(2026, 11, 6, tzinfo=timezone.utc)   # plan V4 / X13 point 3
FIRST_VERDICT_DATE = date(2027, 1, 5)                              # plan V4 point 4
MIN_FORWARD_TRADES = 100                                           # plan V4 point 3 ("at least 100")
PREFERRED_FORWARD_TRADES = 200                                     # plan V4 point 2 ("preferably 200")
# 2026-11-06 -> 2027-01-05 is 60 days: the earliest-date rule expressed as a minimum span of forward days.
MIN_FORWARD_DAYS = (FIRST_VERDICT_DATE - FORWARD_TEST_START.date()).days

TOO_EARLY = "TOO EARLY"
EVALUABLE = "EVALUABLE"


def _utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def config_hash(config: Mapping[str, Any]) -> str:
    """Stable sha256 of a JSON-serialisable config (key order does not matter)."""
    blob = json.dumps(config, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Preregistration:
    strategy_id: str
    config_hash: str
    hypothesis: str            # written BEFORE the forward trades are seen
    primary_metric: str        # fixed in advance, e.g. "profit_factor"
    registered_at: datetime    # UTC
    clock_start: datetime      # UTC; trades opened before this never count
    history: Tuple[Tuple[str, str, str], ...] = field(default_factory=tuple)  # (utc iso, old hash, reason) per restart


def preregister(strategy_id: str, config: Mapping[str, Any], hypothesis: str, primary_metric: str = "profit_factor",
                now: Optional[datetime] = None) -> Preregistration:
    """Freeze the config. The clock starts at `now`, but never earlier than FORWARD_TEST_START."""
    if not strategy_id or not str(hypothesis).strip():
        raise ValueError("strategy_id and a written hypothesis are required before the forward clock starts")
    now = _utc(now or datetime.now(timezone.utc))
    return Preregistration(str(strategy_id), config_hash(config), str(hypothesis).strip(), primary_metric, now,
                           max(now, FORWARD_TEST_START))


def is_unchanged(prereg: Preregistration, config: Mapping[str, Any]) -> bool:
    return prereg.config_hash == config_hash(config)


def restart_clock(prereg: Preregistration, new_config: Mapping[str, Any], reason: str,
                  now: Optional[datetime] = None) -> Preregistration:
    """A rule change restarts the clock for this strategy. A reason is mandatory; the old hash is kept in history.
    If the config is actually unchanged nothing happens (same object returned)."""
    if is_unchanged(prereg, new_config):
        return prereg
    if not str(reason).strip():
        raise ValueError("a reason is required for a rule change")
    now = _utc(now or datetime.now(timezone.utc))
    hist = prereg.history + ((now.isoformat(), prereg.config_hash, str(reason).strip()),)
    return replace(prereg, config_hash=config_hash(new_config), registered_at=now,
                   clock_start=max(now, FORWARD_TEST_START), history=hist)


def forward_trades(prereg: Preregistration, trades: Sequence[Mapping[str, Any]]) -> List[Mapping[str, Any]]:
    """No-peeking filter: keep only CLOSED trades of this strategy that were opened at/after the clock start.
    Each trade needs 'strategy_id', 'opened_at' (datetime) and 'pnl_pct' (not None). Anything else is ignored."""
    out = []
    for t in trades:
        try:
            if str(t["strategy_id"]) != prereg.strategy_id or t.get("pnl_pct") is None:
                continue
            if _utc(t["opened_at"]) >= prereg.clock_start:
                out.append(t)
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return out


def trades_still_needed(n_trades: int, target: int = MIN_FORWARD_TRADES) -> int:
    return max(0, int(target) - int(n_trades))


def forward_days(prereg: Preregistration, now: Optional[datetime] = None) -> int:
    now = _utc(now or datetime.now(timezone.utc))
    return max(0, (now - prereg.clock_start).days)


def verdict_gate(prereg: Preregistration, n_trades: int, now: Optional[datetime] = None) -> Dict[str, Any]:
    """Is a verdict allowed at all? Returns {'status': TOO EARLY|EVALUABLE, 'reasons': [...], 'trades_needed': int}."""
    now = _utc(now or datetime.now(timezone.utc))
    reasons = []
    if n_trades < MIN_FORWARD_TRADES:
        reasons.append(f"{n_trades} forward trades < {MIN_FORWARD_TRADES} required")
    if now.date() < FIRST_VERDICT_DATE:
        reasons.append(f"today {now.date().isoformat()} is before the earliest evaluation date {FIRST_VERDICT_DATE.isoformat()}")
    if forward_days(prereg, now) < MIN_FORWARD_DAYS:
        reasons.append(f"{forward_days(prereg, now)} forward days since the clock start < {MIN_FORWARD_DAYS} required")
    return {"status": TOO_EARLY if reasons else EVALUABLE, "reasons": reasons, "trades_needed": trades_still_needed(n_trades),
            "preferred_trades_needed": trades_still_needed(n_trades, PREFERRED_FORWARD_TRADES)}


def promotion_proposal_allowed(prereg: Preregistration, config: Mapping[str, Any], n_trades: int,
                               now: Optional[datetime] = None) -> Tuple[bool, List[str]]:
    """May anyone even PROPOSE this strategy for promotion? Necessary, never sufficient: the validator class and the owner's
    approval (plan rule 2.1.8) are still required elsewhere. Returns (allowed, reasons_if_not)."""
    gate = verdict_gate(prereg, n_trades, now)
    reasons = list(gate["reasons"])
    if not is_unchanged(prereg, config):
        reasons.append("config differs from the pre-registered hash: call restart_clock first (the clock restarts)")
    return (not reasons, reasons)


def guard_verdict(prereg: Preregistration, n_trades: int, requested_label: str, now: Optional[datetime] = None) -> str:
    """Return the label that may be shown. Any verdict is replaced by 'TOO EARLY' while the gate is closed."""
    return requested_label if verdict_gate(prereg, n_trades, now)["status"] == EVALUABLE else TOO_EARLY


def wilson_interval(wins: int, n: int, z: float = 1.96) -> Optional[Tuple[float, float]]:
    """Wilson 95 % interval for a win rate; None when n == 0."""
    if n <= 0:
        return None
    p = wins / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def profit_factor(returns: Sequence[float]) -> Optional[float]:
    gains = sum(r for r in returns if r > 0)
    losses = -sum(r for r in returns if r < 0)
    if losses == 0:
        return None            # undefined (no losing trade), never infinity
    return gains / losses


def bootstrap_pf_interval(returns: Sequence[float], n_boot: int = 2000, seed: int = 12345,
                          alpha: float = 0.05) -> Optional[Tuple[float, float]]:
    """Deterministic (fixed seed) percentile bootstrap interval of the profit factor; None if too few trades or PF undefined."""
    rets = [float(r) for r in returns]
    if len(rets) < 2:
        return None
    rng = random.Random(seed)
    n = len(rets)
    vals = []
    for _ in range(n_boot):
        pf = profit_factor([rets[rng.randrange(n)] for _ in range(n)])
        if pf is not None:
            vals.append(pf)
    if len(vals) < max(10, n_boot // 2):
        return None
    vals.sort()
    return (vals[int((alpha / 2) * (len(vals) - 1))], vals[int((1 - alpha / 2) * (len(vals) - 1))])


def edge_row(prereg: Preregistration, trades: Sequence[Mapping[str, Any]], now: Optional[datetime] = None) -> Dict[str, Any]:
    """One row for the edge report (X20): counts, win rate + Wilson CI, PF + bootstrap CI, trades still needed, gate status.
    Only forward trades (opened at/after the clock start) are used."""
    fw = forward_trades(prereg, trades)
    rets = [float(t["pnl_pct"]) for t in fw]
    wins = sum(1 for r in rets if r > 0)
    n = len(rets)
    gate = verdict_gate(prereg, n, now)
    return {"strategy_id": prereg.strategy_id, "forward_trades": n, "win_rate": (wins / n if n else None),
            "win_rate_ci95": wilson_interval(wins, n), "profit_factor": profit_factor(rets),
            "profit_factor_ci95": bootstrap_pf_interval(rets), "trades_needed": gate["trades_needed"],
            "preferred_trades_needed": gate["preferred_trades_needed"], "status": gate["status"], "reasons": gate["reasons"],
            "clock_start": prereg.clock_start.isoformat(), "clock_restarts": len(prereg.history)}
