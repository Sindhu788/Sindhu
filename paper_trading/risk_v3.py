"""MASTER PLAN V3 -- PART R (risk and portfolio): pure, deterministic rule helpers.

Covers R1 (correlation clusters + cluster risk cap), R2 (ATR / volatility based
sizing), R3 (portfolio heat), X12 (drawdown throttle), X02 (liquidity slippage
model + scaling table), X01 (signal expiry / price drift), X05 (market shock
breaker), X07 (stablecoin depeg guard), X06 (macro event window), X08 (strategy
return correlation) and X09 (capacity check).

Design rules
------------
* PURE: no network, no database, no file access, no clock reads. Every function
  receives its data (and the current time) from the caller. The small stateful
  classes (DrawdownThrottle, ShockBreaker, DepegGuard) keep only in-memory state
  and are driven entirely by the values passed to ``update``.
* DETERMINISTIC: same input -> same output; iteration orders are sorted.
* ONLY ADDS SAFETY: the existing SINDHU limits are hard ceilings/floors here and
  can only be made stricter, never looser:
    - risk per trade      <= 1 % of equity         (MAX_RISK_PER_TRADE_PCT)
    - notional per pos.   <= 15 % of equity        (MAX_POSITION_NOTIONAL_PCT)
    - minimum notional    >= $5                    (MIN_NOTIONAL_USD)
    - slippage            >= 0.05 % per side       (MIN_SLIPPAGE_PCT)
    - fee                 >= 0.1 % per side        (MIN_FEE_PCT, informational)
    - max open positions  4 and daily loss -5 %    (enforced elsewhere, untouched)
  A caller passing a looser value (e.g. risk_pct=2.0) is silently clamped to
  the hard limit; a stricter value is honoured.

Long-only spot paper trading: a valid stop is always BELOW the entry price.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple, Union

# ---------------------------------------------------------------------------
# Hard limits (existing SINDHU rules). Never loosened by this module.
# ---------------------------------------------------------------------------
MAX_RISK_PER_TRADE_PCT = 1.0
MAX_POSITION_NOTIONAL_PCT = 15.0
MIN_NOTIONAL_USD = 5.0
MIN_SLIPPAGE_PCT = 0.05
MIN_FEE_PCT = 0.1
MAX_OPEN_POSITIONS = 4

# New PART R limits (ceilings: a caller may pass a stricter value only).
MAX_CLUSTER_RISK_PCT = 2.0
MAX_PORTFOLIO_HEAT_PCT = 4.0

# X02: linear impact coefficient. See ``slippage_pct`` for how it was chosen.
DEFAULT_SLIPPAGE_K = 10.0
DEFAULT_SCALING_SIZES = (100.0, 1000.0, 10000.0, 100000.0)

_EPS = 1e-9
_QTY_DECIMALS = 8

Number = Union[int, float]
TimeLike = Union[datetime, int, float]


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------
def _is_num(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _to_dt(t: TimeLike) -> datetime:
    """datetime (naive treated as UTC) or epoch seconds -> aware UTC datetime."""
    if isinstance(t, datetime):
        return t.replace(tzinfo=timezone.utc) if t.tzinfo is None else t.astimezone(timezone.utc)
    if _is_num(t):
        return datetime.fromtimestamp(float(t), tz=timezone.utc)
    if isinstance(t, str):
        s = t.strip().replace("Z", "+00:00")
        return _to_dt(datetime.fromisoformat(s))
    raise TypeError(f"unsupported time value: {t!r}")


def _floor(x: float, decimals: int) -> float:
    f = 10 ** decimals
    return math.floor(x * f + 1e-7) / f


def _pearson(xs: Sequence[float], ys: Sequence[float]) -> Optional[float]:
    n = len(xs)
    if n < 2 or n != len(ys):
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 0 or syy <= 0:
        return None
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    r = sxy / math.sqrt(sxx * syy)
    return max(-1.0, min(1.0, r))


def _as_dated_series(series: Any) -> Dict[Any, float]:
    """Accept {date: value} or a plain sequence (index used as the date key,
    aligned to the END so the last element of every list is the same day)."""
    if isinstance(series, Mapping):
        return {k: float(v) for k, v in series.items() if _is_num(v)}
    if isinstance(series, (list, tuple)):
        n = len(series)
        return {i - n: float(v) for i, v in enumerate(series) if _is_num(v)}
    return {}


# ===========================================================================
# R1 -- correlation clusters and cluster risk cap
# ===========================================================================
MIN_CORR_OBSERVATIONS = 10


def daily_returns_corr(
    closes_by_symbol: Mapping[str, Any],
    days: int = 30,
    min_obs: int = MIN_CORR_OBSERVATIONS,
) -> Dict[str, Dict[str, Optional[float]]]:
    """Pairwise Pearson correlation of daily close-to-close returns.

    ``closes_by_symbol``: {symbol: {date_key: close}} (date keys must be
    sortable, e.g. ``date`` or ISO strings) or {symbol: [close, ...]} with the
    last element being the latest day for every symbol.

    Only the last ``days`` calendar keys of the union of dates are used. A
    return for a date is computed against the symbol's previous available
    close, so a MISSING day simply produces one two-day return instead of a
    crash. Pairs are correlated over the dates where both symbols have a
    return; fewer than ``min_obs`` shared returns, a flat series or a
    non-positive close gives ``None`` (unknown -> that pair is never linked).
    Diagonal is 1.0 when the symbol has enough data, else ``None``.
    """
    returns: Dict[str, Dict[Any, float]] = {}
    for sym in sorted(closes_by_symbol):
        s = _as_dated_series(closes_by_symbol[sym])
        keys = sorted(s)
        r: Dict[Any, float] = {}
        for prev, cur in zip(keys, keys[1:]):
            if s[prev] > 0 and s[cur] > 0:
                r[cur] = s[cur] / s[prev] - 1.0
        returns[sym] = r

    all_dates = sorted({d for r in returns.values() for d in r})
    window = set(all_dates[-int(days):]) if days and days > 0 else set(all_dates)

    syms = sorted(returns)
    out: Dict[str, Dict[str, Optional[float]]] = {s: {} for s in syms}
    for i, a in enumerate(syms):
        ra = {d: v for d, v in returns[a].items() if d in window}
        out[a][a] = 1.0 if len(ra) >= min_obs else None
        for b in syms[i + 1:]:
            rb = returns[b]
            common = sorted(d for d in ra if d in rb and d in window)
            val = None
            if len(common) >= min_obs:
                val = _pearson([ra[d] for d in common], [rb[d] for d in common])
            out[a][b] = val
            out[b][a] = val
    return out


def clusters(corr: Mapping[str, Mapping[str, Any]], threshold: float = 0.7) -> List[Set[str]]:
    """Connected components of the graph "corr(a, b) > threshold".

    Deterministic: no randomness; result is sorted by each cluster's smallest
    symbol. Non-numeric values (``None``, ``'n/a'``) never create an edge, so a
    symbol with too little data becomes its own single-member cluster.
    """
    nodes: Set[str] = set(corr)
    for row in corr.values():
        nodes.update(row)
    parent = {n: n for n in nodes}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a in sorted(corr):
        for b in sorted(corr[a]):
            if a == b:
                continue
            v = corr[a][b]
            if _is_num(v) and float(v) > threshold:
                ra, rb = find(a), find(b)
                if ra != rb:
                    lo, hi = sorted((ra, rb))
                    parent[hi] = lo
    groups: Dict[str, Set[str]] = {}
    for n in sorted(nodes):
        groups.setdefault(find(n), set()).add(n)
    return sorted(groups.values(), key=lambda g: min(g))


def cluster_of(symbol: str, cluster_list: Iterable[Set[str]]) -> Set[str]:
    """The cluster containing ``symbol``; a symbol not in any cluster (new
    coin, too little data) is its own cluster ``{symbol}``."""
    for c in cluster_list:
        if symbol in c:
            return set(c)
    return {symbol}


def cluster_cap_ok(
    open_positions: Iterable[Mapping[str, Any]],
    new_symbol: str,
    new_risk_pct: float,
    cluster_list: Iterable[Set[str]],
    cap_pct: float = MAX_CLUSTER_RISK_PCT,
) -> Tuple[bool, str]:
    """R1 cluster risk cap.

    ``open_positions``: [{"symbol": str, "risk_pct": float}] where risk_pct is
    stop-distance risk as % of equity. Rejects with ``"cluster_cap"`` when the
    summed risk of open positions in ``new_symbol``'s cluster plus
    ``new_risk_pct`` would exceed ``cap_pct`` (ceiling 2 %). A missing or
    invalid risk_pct on an open position counts as the per-trade maximum
    (1 %) -- unknown risk is treated conservatively.
    """
    cap = min(float(cap_pct), MAX_CLUSTER_RISK_PCT)
    group = cluster_of(new_symbol, list(cluster_list))
    total = max(0.0, float(new_risk_pct)) if _is_num(new_risk_pct) else MAX_RISK_PER_TRADE_PCT
    for p in open_positions:
        if p.get("symbol") in group:
            rp = p.get("risk_pct")
            total += max(0.0, float(rp)) if _is_num(rp) else MAX_RISK_PER_TRADE_PCT
    if total > cap + _EPS:
        return False, "cluster_cap"
    return True, ""


# ===========================================================================
# R2 -- volatility (ATR) based sizing
# ===========================================================================
def atr_stop_distance(atr: float, mult: float = 2.0) -> float:
    """Stop distance in price units = ``mult`` x ATR of the entry timeframe.
    Used only when the strategy does not define its own stop."""
    if not _is_num(atr) or atr <= 0:
        raise ValueError("atr must be a positive number")
    if not _is_num(mult) or mult <= 0:
        raise ValueError("mult must be a positive number")
    return float(atr) * float(mult)


def size_from_risk(
    equity: float,
    entry: float,
    stop: float,
    risk_pct: float = MAX_RISK_PER_TRADE_PCT,
    cap_pct: float = MAX_POSITION_NOTIONAL_PCT,
    min_notional: float = MIN_NOTIONAL_USD,
    risk_factor: float = 1.0,
) -> Dict[str, Any]:
    """Position size from stop distance (long only).

    risk_amount = equity x min(risk_pct, 1 %) x risk_factor   (factor in [0, 1],
    e.g. vol_regime_factor x DrawdownThrottle factor)
    qty = risk_amount / (entry - stop), floored to 8 decimals; then the 15 %
    notional cap is applied (``size_capped=True`` when it binds). Below the $5
    minimum the order is rejected (qty 0).

    Returned money values are floored to the cent so the reported risk and
    notional are never above the true limits. Fees/slippage are NOT inside
    risk_amount (risk = stop-distance risk, as defined in the plan).

    Returns {qty, notional, risk_amount, risk_pct, size_capped, rejected_reason}.
    rejected_reason in {None, "no_equity", "invalid_price", "invalid_stop",
    "zero_risk", "below_min_notional"}.
    """
    res: Dict[str, Any] = {
        "qty": 0.0, "notional": 0.0, "risk_amount": 0.0, "risk_pct": 0.0,
        "size_capped": False, "rejected_reason": None,
    }
    if not _is_num(equity) or equity <= 0:
        res["rejected_reason"] = "no_equity"
        return res
    if not _is_num(entry) or entry <= 0:
        res["rejected_reason"] = "invalid_price"
        return res
    if not _is_num(stop) or stop <= 0 or stop >= entry:
        res["rejected_reason"] = "invalid_stop"
        return res

    eff_risk_pct = min(max(float(risk_pct), 0.0), MAX_RISK_PER_TRADE_PCT)
    factor = min(max(float(risk_factor), 0.0), 1.0) if _is_num(risk_factor) else 1.0
    eff_risk_pct *= factor
    eff_cap_pct = min(max(float(cap_pct), 0.0), MAX_POSITION_NOTIONAL_PCT)
    eff_min = max(float(min_notional), MIN_NOTIONAL_USD) if _is_num(min_notional) else MIN_NOTIONAL_USD
    if eff_risk_pct <= 0:
        res["rejected_reason"] = "zero_risk"
        return res

    equity = float(equity)
    entry = float(entry)
    dist = entry - float(stop)
    risk_budget = equity * eff_risk_pct / 100.0
    cap_notional = equity * eff_cap_pct / 100.0

    qty = _floor(risk_budget / dist, _QTY_DECIMALS)
    capped = False
    if qty * entry > cap_notional + _EPS:
        qty = _floor(cap_notional / entry, _QTY_DECIMALS)
        capped = True

    notional = _floor(qty * entry, 2)
    risk_amount = _floor(qty * dist, 2)
    if notional < eff_min - _EPS:
        res.update(size_capped=capped, rejected_reason="below_min_notional")
        return res
    res.update(
        qty=qty,
        notional=notional,
        risk_amount=risk_amount,
        risk_pct=round(qty * dist / equity * 100.0, 6),
        size_capped=capped,
    )
    return res


def atr_percentile(atr_series: Sequence[float], lookback: int = 90) -> Optional[float]:
    """Percentile rank (0..1) of the latest ATR within the last ``lookback``
    values (latest included): share of the earlier window values strictly
    below the latest. ``None`` when fewer than 20 valid values."""
    vals = [float(v) for v in (atr_series or []) if _is_num(v) and v > 0]
    vals = vals[-int(lookback):] if lookback and lookback > 0 else vals
    if len(vals) < 20:
        return None
    latest, prior = vals[-1], vals[:-1]
    return sum(1 for v in prior if v < latest) / len(prior)


def vol_regime_factor(
    atr_series: Sequence[float],
    lookback: int = 90,
    pct: float = 0.8,
    factor: float = 0.75,
) -> float:
    """R2 high-volatility risk reduction.

    ``atr_series``: one ATR value per day (oldest first), so lookback=90 means
    "last 90 days". Returns ``factor`` (default 0.75, never above 1.0) when the
    latest ATR percentile is above ``pct``; 1.0 otherwise or when there is too
    little data (the regime cannot be judged; the 1 % ceiling still applies).
    """
    p = atr_percentile(atr_series, lookback)
    if p is None:
        return 1.0
    f = min(max(float(factor), 0.0), 1.0)
    return f if p > pct else 1.0


# ===========================================================================
# R3 -- portfolio heat
# ===========================================================================
def _position_risk_amount(p: Mapping[str, Any]) -> float:
    entry, stop, qty = p.get("entry"), p.get("stop"), p.get("qty")
    if not _is_num(entry) or not _is_num(qty) or qty <= 0 or entry <= 0:
        return 0.0
    if not _is_num(stop) or stop <= 0:
        # No stop known: the whole notional is at risk (conservative).
        return float(entry) * float(qty)
    return max(0.0, float(entry) - float(stop)) * float(qty)


def portfolio_heat_pct(open_positions: Iterable[Mapping[str, Any]], equity: float) -> float:
    """Sum of stop-distance risk of open positions ([{entry, stop, qty}]) as %
    of equity. A position with its stop at/above entry (trailed to break-even
    or profit) contributes 0; a position with no stop contributes its full
    notional. Non-positive equity returns ``inf`` (nothing more may be added)."""
    total = sum(_position_risk_amount(p) for p in open_positions)
    if not _is_num(equity) or equity <= 0:
        return math.inf
    return total / float(equity) * 100.0


def heat_ok(
    open_positions: Iterable[Mapping[str, Any]],
    new_risk_amount: float,
    equity: float,
    max_pct: float = MAX_PORTFOLIO_HEAT_PCT,
) -> Tuple[bool, str]:
    """R3: reject with ``"heat_cap"`` when current heat + the new trade's risk
    (in $) would exceed ``max_pct`` (ceiling 4 %)."""
    cap = min(float(max_pct), MAX_PORTFOLIO_HEAT_PCT)
    if not _is_num(equity) or equity <= 0:
        return False, "heat_cap"
    new = max(0.0, float(new_risk_amount)) if _is_num(new_risk_amount) else math.inf
    heat = portfolio_heat_pct(list(open_positions), equity) + new / float(equity) * 100.0
    if heat > cap + _EPS:
        return False, "heat_cap"
    return True, ""


# ===========================================================================
# X12 -- drawdown-based risk throttle
# ===========================================================================
ACTION_NEXT_UTC_DAY = "next_utc_day"
ACTION_OWNER_ACK = "owner_ack"
DEFAULT_DD_LEVELS: Tuple[Tuple[float, Any], ...] = (
    (5.0, 0.5),
    (8.0, ACTION_NEXT_UTC_DAY),
    (12.0, ACTION_OWNER_ACK),
)


class DrawdownThrottle:
    """Throttle new entries by drawdown from the equity peak.

    Default levels (drawdown % from peak):
      * 5 %  -> risk per trade x 0.5                        (alert WARN)
      * 8 %  -> no new entries until the next UTC day (00:00); afterwards the
                0.5 factor still applies while at this level (alert WARN)
      * 12 % -> no new entries until ``acknowledge()`` is called by the owner
                (alert CRITICAL). Only entries are blocked; login never is.
    Factors are cumulative-min: every level >= 5 % keeps the 0.5 factor.

    Recovery (hysteresis): the level steps down automatically once drawdown is
    below ``threshold - recover_margin_pct`` (i.e. equity recovered above the
    level's equity line plus the margin). The owner-ack level never clears by
    itself: it needs ``acknowledge()``. After the acknowledgement the throttle
    falls back to the highest non-ack level matching the drawdown, and the ack
    level re-arms only after drawdown has gone below ``12 - margin`` once.
    An already started next-UTC-day pause is not shortened by recovery.

    This is in addition to (never instead of) the -5 % daily loss limit.
    """

    def __init__(self, levels: Sequence[Tuple[float, Any]] = DEFAULT_DD_LEVELS, recover_margin_pct: float = 1.0):
        lv = [(float(t), a) for t, a in levels]
        if not lv:
            raise ValueError("at least one drawdown level is required")
        prev = 0.0
        for t, a in lv:
            if not (0 < t <= 50) or t <= prev:
                raise ValueError("levels must be ascending drawdown percents in (0, 50]")
            prev = t
            if a in (ACTION_NEXT_UTC_DAY, ACTION_OWNER_ACK):
                continue
            if not _is_num(a) or not (0 <= float(a) <= 1):
                raise ValueError("factor levels must be numbers in [0, 1]")
        if not _is_num(recover_margin_pct) or recover_margin_pct < 0:
            raise ValueError("recover_margin_pct must be >= 0")
        self.levels = lv
        self.recover_margin_pct = float(recover_margin_pct)
        self.peak: Optional[float] = None
        self.level = 0  # 0 = normal, i = levels[i-1] active
        self.pause_until: Optional[datetime] = None
        self.needs_ack = False
        self._ack_armed = True
        self._last_state: Dict[str, Any] = {}

    # -- helpers ------------------------------------------------------------
    def _ack_index(self) -> Optional[int]:
        for i, (_, a) in enumerate(self.levels, start=1):
            if a == ACTION_OWNER_ACK:
                return i
        return None

    def _factor_for(self, level: int) -> float:
        f = 1.0
        for _, a in self.levels[:level]:
            if _is_num(a):
                f = min(f, float(a))
        return f

    def _raw_level(self, dd: float) -> int:
        lvl = 0
        for i, (t, _) in enumerate(self.levels, start=1):
            if dd >= t - _EPS:
                lvl = i
        return lvl

    # -- API ------------------------------------------------------------------
    def update(self, equity: float, now_utc: TimeLike) -> Dict[str, Any]:
        now = _to_dt(now_utc)
        if not _is_num(equity):
            raise ValueError("equity must be a number")
        equity = float(equity)
        if self.peak is None or equity > self.peak:
            self.peak = equity
        dd = (self.peak - equity) / self.peak * 100.0 if self.peak > 0 else 100.0

        ack_idx = self._ack_index()
        raw = self._raw_level(dd)
        if ack_idx is not None and not self._ack_armed and raw >= ack_idx:
            raw = ack_idx - 1  # already acknowledged at this depth
        if ack_idx is not None and not self._ack_armed and dd < self.levels[ack_idx - 1][0] - self.recover_margin_pct:
            self._ack_armed = True

        prev = self.level
        alert = None
        if raw > self.level:
            for i in range(self.level + 1, raw + 1):
                action = self.levels[i - 1][1]
                if action == ACTION_NEXT_UTC_DAY:
                    nxt = (now + timedelta(days=1)).date()
                    until = datetime(nxt.year, nxt.month, nxt.day, tzinfo=timezone.utc)
                    if self.pause_until is None or until > self.pause_until:
                        self.pause_until = until
                elif action == ACTION_OWNER_ACK:
                    self.needs_ack = True
            self.level = raw
            alert = "CRITICAL" if raw == len(self.levels) else "WARN"
        elif not self.needs_ack:
            while self.level > 0 and dd < self.levels[self.level - 1][0] - self.recover_margin_pct:
                self.level -= 1

        if self.pause_until is not None and now >= self.pause_until:
            self.pause_until = None
        paused_day = self.pause_until is not None
        entries_allowed = not (self.needs_ack or paused_day)
        factor = self._factor_for(self.level) if entries_allowed else 0.0

        if self.needs_ack:
            msg = (f"Drawdown {dd:.2f}% from peak reached the {self.levels[ack_idx - 1][0]:g}% level. "
                   "New entries are stopped until the owner acknowledges on the dashboard. "
                   "Open positions keep their stops and targets.")
        elif paused_day:
            msg = (f"Drawdown {dd:.2f}% from peak: no new entries until "
                   f"{self.pause_until.isoformat()} (next UTC day).")
        elif self.level > 0:
            msg = f"Drawdown {dd:.2f}% from peak: risk per trade x {factor:g}."
        else:
            msg = "Normal: no drawdown throttle."
        severity = None
        if self.level > 0:
            severity = "CRITICAL" if self.level == len(self.levels) or self.needs_ack else "WARN"

        self._last_state = {
            "factor": factor,
            "entries_allowed": entries_allowed,
            "level": self.level,
            "level_pct": self.levels[self.level - 1][0] if self.level else 0.0,
            "drawdown_pct": round(dd, 6),
            "peak": self.peak,
            "needs_ack": self.needs_ack,
            "pause_until": self.pause_until,
            "alert": alert,          # only on the update that escalated
            "severity": severity,    # persistent while a level is active
            "changed": self.level != prev,
            "message": msg,
        }
        return dict(self._last_state)

    def acknowledge(self) -> bool:
        """Owner acknowledgement of the last level. Returns True if it cleared
        a pending acknowledgement. Does not reset the peak or a day pause."""
        if not self.needs_ack:
            return False
        self.needs_ack = False
        self._ack_armed = False
        ack_idx = self._ack_index()
        if ack_idx is not None and self.level >= ack_idx:
            self.level = ack_idx - 1
        return True


# ===========================================================================
# X02 -- liquidity based slippage model
# ===========================================================================
def slippage_pct(
    order_notional: float,
    one_min_dollar_volume: Optional[float],
    base_pct: float = MIN_SLIPPAGE_PCT,
    k: float = DEFAULT_SLIPPAGE_K,
) -> float:
    """Expected slippage per side in percent:

        max(0.05, base_pct + k x (order_notional / one_min_dollar_volume))

    How k was chosen (conservative, NOT exact): k = 10 means an order equal to
    1 % of the coin's 1-minute dollar volume pays +0.10 % extra per side, and
    one equal to 10 % pays +1.0 %. Empirical market-impact studies point to a
    square-root law (impact ~ sigma x sqrt(Q/V)); a linear model with this k
    is roughly in that range for small participation and becomes much MORE
    pessimistic for large participation, which is the side we want to err on.
    It is an assumption for honesty about scale, not a calibrated fit.

    Missing/zero volume (unknown liquidity) is treated as participation 1.0
    (order = whole minute volume), i.e. a deliberately harsh ~10 % estimate.
    Never below the fixed 0.05 % minimum; base_pct and k can only be raised.
    """
    base = max(float(base_pct), MIN_SLIPPAGE_PCT) if _is_num(base_pct) else MIN_SLIPPAGE_PCT
    kk = max(float(k), DEFAULT_SLIPPAGE_K) if _is_num(k) else DEFAULT_SLIPPAGE_K
    notional = max(0.0, float(order_notional)) if _is_num(order_notional) else 0.0
    if _is_num(one_min_dollar_volume) and one_min_dollar_volume > 0:
        ratio = notional / float(one_min_dollar_volume)
    else:
        ratio = 1.0 if notional > 0 else 0.0
    return max(MIN_SLIPPAGE_PCT, base + kk * ratio)


def _profit_factor(rets: Sequence[float]) -> Optional[float]:
    gains = sum(r for r in rets if r > 0)
    losses = -sum(r for r in rets if r < 0)
    if not rets:
        return None
    if losses <= 0:
        return math.inf if gains > 0 else None
    return gains / losses


def scaling_table(
    trade_returns: Sequence[float],
    avg_1m_dollar_volume: Optional[float],
    sizes: Sequence[float] = DEFAULT_SCALING_SIZES,
    k: float = DEFAULT_SLIPPAGE_K,
) -> List[Dict[str, Any]]:
    """Profit factor of a trade list at several order sizes under the X02 model.

    ``trade_returns``: net per-trade returns in PERCENT (1.2 = +1.2 %) that
    already include fees and the fixed 0.05 % slippage per side. For each size
    the extra round-trip cost 2 x (slippage_pct(size) - 0.05) is subtracted from
    every trade. Rows: {size, slippage_pct_per_side, extra_cost_pct_round_trip,
    profit_factor (None when undefined, inf when no losses), expectancy_pct,
    trades}.
    """
    rets = [float(r) for r in (trade_returns or []) if _is_num(r)]
    rows: List[Dict[str, Any]] = []
    for size in sizes:
        slip = slippage_pct(size, avg_1m_dollar_volume, k=k)
        extra = 2.0 * (slip - MIN_SLIPPAGE_PCT)
        adj = [r - extra for r in rets]
        rows.append({
            "size": float(size),
            "slippage_pct_per_side": round(slip, 6),
            "extra_cost_pct_round_trip": round(extra, 6),
            "profit_factor": _profit_factor(adj),
            "expectancy_pct": (sum(adj) / len(adj)) if adj else None,
            "trades": len(adj),
        })
    return rows


# ===========================================================================
# X09 -- capacity check
# ===========================================================================
def capacity(
    trade_returns: Sequence[float],
    avg_1m_dollar_volume: Optional[float],
    sizes: Sequence[float] = DEFAULT_SCALING_SIZES,
    k: float = DEFAULT_SLIPPAGE_K,
) -> Optional[float]:
    """Largest order size (from ``sizes``) whose expectancy after the X02
    extra costs is still > 0. ``None`` if no size qualifies or there are no
    trades. Reporting only -- no effect on live behaviour."""
    best = None
    for row in scaling_table(trade_returns, avg_1m_dollar_volume, sorted(float(s) for s in sizes), k=k):
        if row["expectancy_pct"] is not None and row["expectancy_pct"] > 0:
            best = row["size"]
    return best


# ===========================================================================
# X01 -- signal expiry and price drift
# ===========================================================================
TIMEFRAME_SECONDS = {"1m": 60, "5m": 300, "15m": 900, "30m": 1800, "1h": 3600,
                     "2h": 7200, "4h": 14400, "1d": 86400}
DEFAULT_SIGNAL_EXPIRY_S = TIMEFRAME_SECONDS["1h"]  # one candle of the default 1h entry timeframe
MAX_SIGNAL_DRIFT_PCT = 0.3
CLOCK_SKEW_TOLERANCE_S = 5.0


def max_drift_pct_for(price: float, atr: Optional[float] = None, max_drift_pct: float = MAX_SIGNAL_DRIFT_PCT) -> float:
    """min(0.3 %, 0.25 x ATR / price x 100) when an ATR is known."""
    limit = min(float(max_drift_pct), MAX_SIGNAL_DRIFT_PCT)
    if _is_num(atr) and atr > 0 and _is_num(price) and price > 0:
        limit = min(limit, 0.25 * float(atr) / float(price) * 100.0)
    return limit


def check_signal(
    signal_price: float,
    signal_time: TimeLike,
    now: TimeLike,
    price: float,
    atr: Optional[float] = None,
    expiry_s: float = DEFAULT_SIGNAL_EXPIRY_S,
    max_drift_pct: float = MAX_SIGNAL_DRIFT_PCT,
) -> Tuple[bool, str]:
    """X01 entry-time check. Returns (ok, reason) with reason ``"expired"``,
    ``"drifted"`` or ``""``. Expiry is checked first. A signal timestamp more
    than 5 s in the future (clock problem) is also treated as ``expired``.
    Drift is |price - signal_price| / signal_price in either direction (long:
    above = chasing, below = setup broken). Invalid prices -> ``drifted``."""
    age = (_to_dt(now) - _to_dt(signal_time)).total_seconds()
    if age > float(expiry_s) or age < -CLOCK_SKEW_TOLERANCE_S:
        return False, "expired"
    if not (_is_num(signal_price) and signal_price > 0 and _is_num(price) and price > 0):
        return False, "drifted"
    drift = abs(float(price) - float(signal_price)) / float(signal_price) * 100.0
    if drift > max_drift_pct_for(signal_price, atr, max_drift_pct) + _EPS:
        return False, "drifted"
    return True, ""


# ===========================================================================
# X05 -- market-wide shock breaker
# ===========================================================================
class ShockBreaker:
    """Pause new entries after a market-wide shock.

    Shock = |BTC 1h change| > ``btc_move_pct`` (default 4 %, either direction)
    OR the share of top-20 coins that moved more than ``breadth_move_pct``
    (default 5 %) in the SAME direction is >= ``breadth_share`` (default 0.7;
    ">=" so that 14 of 20 coins already counts -- the stricter reading).
    A shock pauses entries for ``cooldown_min`` (default 120) minutes; a new
    shock during the pause extends it. Stops/targets are managed elsewhere and
    are not affected. ``alert`` is "WARN" on the update that starts a pause.
    """

    def __init__(self, btc_move_pct: float = 4.0, breadth_share: float = 0.7,
                 breadth_move_pct: float = 5.0, cooldown_min: float = 120.0):
        errors = self.validate_thresholds(btc_move_pct, breadth_share, breadth_move_pct, cooldown_min)
        if errors:
            raise ValueError("; ".join(errors))
        self.btc_move_pct = float(btc_move_pct)
        self.breadth_share = float(breadth_share)
        self.breadth_move_pct = float(breadth_move_pct)
        self.cooldown_min = float(cooldown_min)
        self.until: Optional[datetime] = None
        self.reason = ""

    @staticmethod
    def validate_thresholds(btc_move_pct: Any = 4.0, breadth_share: Any = 0.7,
                            breadth_move_pct: Any = 5.0, cooldown_min: Any = 120.0) -> List[str]:
        """Return a list of errors (empty = valid). Values that would
        effectively disable the breaker are refused."""
        e: List[str] = []
        if not _is_num(btc_move_pct) or not (0 < float(btc_move_pct) <= 20):
            e.append("btc_move_pct must be in (0, 20]")
        if not _is_num(breadth_share) or not (0 < float(breadth_share) <= 1):
            e.append("breadth_share must be in (0, 1]")
        if not _is_num(breadth_move_pct) or not (0 < float(breadth_move_pct) <= 30):
            e.append("breadth_move_pct must be in (0, 30]")
        if not _is_num(cooldown_min) or not (15 <= float(cooldown_min) <= 24 * 60):
            e.append("cooldown_min must be in [15, 1440]")
        return e

    def _detect(self, btc: Optional[float], changes: Optional[Sequence[float]]) -> str:
        if _is_num(btc) and abs(float(btc)) > self.btc_move_pct:
            return f"btc_move {float(btc):+.2f}% in 1h"
        vals = [float(c) for c in (changes or []) if _is_num(c)]
        if vals:
            up = sum(1 for c in vals if c > self.breadth_move_pct)
            down = sum(1 for c in vals if c < -self.breadth_move_pct)
            share = max(up, down) / len(vals)
            if share >= self.breadth_share - _EPS:
                side = "up" if up >= down else "down"
                return f"breadth {share:.0%} of top coins moved >{self.breadth_move_pct:g}% {side}"
        return ""

    def update(self, now: TimeLike, btc_1h_change_pct: Optional[float],
               top20_changes_pct: Optional[Sequence[float]] = None) -> Dict[str, Any]:
        t = _to_dt(now)
        shock = self._detect(btc_1h_change_pct, top20_changes_pct)
        was_paused = self.until is not None and t < self.until
        alert = None
        if shock:
            new_until = t + timedelta(minutes=self.cooldown_min)
            if self.until is None or new_until > self.until:
                self.until = new_until
            self.reason = "shock_pause: " + shock
            if not was_paused:
                alert = "WARN"
        paused = self.until is not None and t < self.until
        if not paused:
            self.until = None
            self.reason = ""
        return {"paused": paused, "reason": self.reason, "until": self.until, "alert": alert}


# ===========================================================================
# X07 -- stablecoin depeg guard
# ===========================================================================
class DepegGuard:
    """Pause new entries when a stablecoin pair (e.g. USDC/USDT) deviates from
    1.0 by more than ``threshold_pct`` (default 0.5 %); alert CRITICAL on the
    update that starts the pause. Resume only after |deviation| has stayed
    <= threshold x ``resume_ratio`` (default 0.25 %) continuously for
    ``resume_after_min`` (default 15) minutes. A missing/invalid price keeps
    the current state (stale-feed pausing is X03's job) and restarts nothing.
    """

    def __init__(self, threshold_pct: float = 0.5, resume_ratio: float = 0.5, resume_after_min: float = 15.0):
        if not _is_num(threshold_pct) or not (0 < threshold_pct <= 5):
            raise ValueError("threshold_pct must be in (0, 5]")
        if not _is_num(resume_ratio) or not (0 < resume_ratio <= 1):
            raise ValueError("resume_ratio must be in (0, 1]")
        if not _is_num(resume_after_min) or resume_after_min < 1:
            raise ValueError("resume_after_min must be >= 1")
        self.threshold_pct = float(threshold_pct)
        self.resume_ratio = float(resume_ratio)
        self.resume_after_min = float(resume_after_min)
        self.paused = False
        self.reason = ""
        self._calm_since: Optional[datetime] = None
        self.deviation_pct: Optional[float] = None

    def update(self, now: TimeLike, usdc_usdt_price: Optional[float]) -> Dict[str, Any]:
        t = _to_dt(now)
        alert = None
        if _is_num(usdc_usdt_price) and usdc_usdt_price > 0:
            dev = abs(float(usdc_usdt_price) - 1.0) * 100.0
            self.deviation_pct = dev
            if dev > self.threshold_pct + _EPS:
                if not self.paused:
                    alert = "CRITICAL"
                self.paused = True
                self.reason = f"depeg: stablecoin deviation {dev:.3f}% > {self.threshold_pct:g}%"
                self._calm_since = None
            elif self.paused:
                if dev <= self.threshold_pct * self.resume_ratio + _EPS:
                    if self._calm_since is None:
                        self._calm_since = t
                    if (t - self._calm_since) >= timedelta(minutes=self.resume_after_min):
                        self.paused = False
                        self.reason = ""
                        self._calm_since = None
                else:
                    self._calm_since = None
        return {"paused": self.paused, "reason": self.reason, "deviation_pct": self.deviation_pct, "alert": alert}


# ===========================================================================
# X06 -- macro event window
# ===========================================================================
def in_event_window(
    now: TimeLike,
    events: Optional[Iterable[Mapping[str, Any]]],
    before_min: float = 30,
    after_min: float = 120,
) -> Tuple[bool, str]:
    """True (and the event name) when ``now`` is within [time - before_min,
    time + after_min] of any event ({"name", "time_utc"}; datetime, epoch or
    ISO string). Empty, missing, stale or malformed lists/entries NEVER block:
    bad entries are skipped. With several matches the earliest event wins."""
    if not events:
        return False, ""
    t = _to_dt(now)
    hits: List[Tuple[datetime, str]] = []
    for ev in events:
        try:
            et = _to_dt(ev.get("time_utc"))
        except Exception:
            continue
        if et - timedelta(minutes=float(before_min)) <= t <= et + timedelta(minutes=float(after_min)):
            hits.append((et, str(ev.get("name") or "event")))
    if not hits:
        return False, ""
    hits.sort()
    return True, hits[0][1]


# ===========================================================================
# X08 -- strategy return correlation
# ===========================================================================
NA = "n/a"


def strategy_corr(
    daily_returns_by_strategy: Mapping[str, Any],
    min_overlap_days: int = 20,
    days: Optional[int] = None,
) -> Dict[str, Dict[str, Union[float, str]]]:
    """Pearson correlation of strategies' DAILY RETURNS ({strategy: {date:
    return}} or aligned lists). ``days`` limits to the last N dates of the
    union (30 or 90 in the plan). Pairs with fewer than ``min_overlap_days``
    shared days, or a flat series, are ``'n/a'``. Feed the result to
    ``clusters()`` + ``cluster_cap_ok()`` to apply a shared cap to "same bet"
    strategies ('n/a' never links)."""
    series = {s: _as_dated_series(v) for s, v in daily_returns_by_strategy.items()}
    all_dates = sorted({d for v in series.values() for d in v})
    window = set(all_dates[-int(days):]) if days else set(all_dates)
    names = sorted(series)
    out: Dict[str, Dict[str, Union[float, str]]] = {n: {} for n in names}
    for i, a in enumerate(names):
        da = {d: v for d, v in series[a].items() if d in window}
        out[a][a] = 1.0 if len(da) >= min_overlap_days else NA
        for b in names[i + 1:]:
            common = sorted(d for d in da if d in series[b])
            val: Union[float, str] = NA
            if len(common) >= min_overlap_days:
                r = _pearson([da[d] for d in common], [series[b][d] for d in common])
                val = r if r is not None else NA
            out[a][b] = val
            out[b][a] = val
    return out


def same_bet_pairs(matrix: Mapping[str, Mapping[str, Any]], threshold: float = 0.7) -> List[Tuple[str, str, float]]:
    """Sorted (a, b, corr) pairs with a < b and numeric corr > threshold."""
    out = []
    for a in sorted(matrix):
        for b in sorted(matrix[a]):
            v = matrix[a][b]
            if a < b and _is_num(v) and float(v) > threshold:
                out.append((a, b, float(v)))
    return out


__all__ = [
    "MAX_RISK_PER_TRADE_PCT", "MAX_POSITION_NOTIONAL_PCT", "MIN_NOTIONAL_USD", "MIN_SLIPPAGE_PCT",
    "MIN_FEE_PCT", "MAX_OPEN_POSITIONS", "MAX_CLUSTER_RISK_PCT", "MAX_PORTFOLIO_HEAT_PCT",
    "DEFAULT_SLIPPAGE_K", "DEFAULT_SCALING_SIZES", "DEFAULT_DD_LEVELS", "NA",
    "daily_returns_corr", "clusters", "cluster_of", "cluster_cap_ok",
    "atr_stop_distance", "size_from_risk", "atr_percentile", "vol_regime_factor",
    "portfolio_heat_pct", "heat_ok", "DrawdownThrottle",
    "slippage_pct", "scaling_table", "capacity",
    "max_drift_pct_for", "check_signal", "ShockBreaker", "DepegGuard",
    "in_event_window", "strategy_corr", "same_bet_pairs",
]
