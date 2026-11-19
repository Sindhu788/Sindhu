"""Grand plan R4: realistic execution model for research backtests. It may only make costs WORSE than the project floor
(fee 0.10 % per side + slippage 0.05 % per side), never better: every function clamps to that floor.

Pieces:
- fee tiers (spot, maker/taker style; research assumes taker; the floor still applies even to the cheapest tier),
- slippage by liquidity and volatility bucket + square-root market impact (order notional vs average daily quote volume),
- partial fills: at most `participation` of the bar's quote volume fills; the rest is unfilled (reported, never assumed filled),
- one-bar delay option: signals shift by one more bar before execution."""
import math

FEE_FLOOR = 0.0010          # 0.10 % per side
SLIP_FLOOR = 0.0005         # 0.05 % per side
FLOOR = FEE_FLOOR + SLIP_FLOOR

FEE_TIERS = {"retail": 0.0010, "vip1": 0.0009, "vip2": 0.0008, "bnb_discount": 0.00075}     # cheaper tiers are clamped to the floor anyway

# (upper bound of average daily quote volume in USD, extra slippage per side)
LIQ_BUCKETS = [(5e6, 0.0030), (50e6, 0.0012), (500e6, 0.0004), (float("inf"), 0.0)]
# (upper bound of daily volatility, multiplier on the liquidity slippage + floor slippage)
VOL_BUCKETS = [(0.02, 1.0), (0.04, 1.25), (0.08, 1.75), (float("inf"), 2.5)]
IMPACT_K = 0.10             # square-root impact coefficient: k * sqrt(notional / ADV)


def _bucket(table, x):
    for ub, v in table:
        if x <= ub:
            return v
    return table[-1][1]


def fee(tier="retail"):
    return max(FEE_FLOOR, FEE_TIERS.get(tier, FEE_FLOOR))


def slippage(notional, adv_quote, daily_vol):
    """Per-side slippage fraction. adv_quote: average daily quote volume (USD); daily_vol: std of daily returns."""
    adv = max(float(adv_quote or 0.0), 1.0)
    vol = max(float(daily_vol or 0.0), 0.0)
    mult = _bucket(VOL_BUCKETS, vol)
    base = (SLIP_FLOOR + _bucket(LIQ_BUCKETS, adv)) * mult
    impact = IMPACT_K * math.sqrt(max(float(notional), 0.0) / adv) * max(vol, 0.01)
    return max(SLIP_FLOOR, base + impact)


def cost_per_side(notional, adv_quote, daily_vol, tier="retail"):
    """Total per-side cost fraction, never below the 0.15 % floor."""
    return max(FLOOR, fee(tier) + slippage(notional, adv_quote, daily_vol))


def fill(notional, bar_quote_volume, participation=0.05):
    """(filled notional, fill ratio). Only `participation` of the bar's quote volume can be taken."""
    cap = max(float(bar_quote_volume or 0.0), 0.0) * participation
    filled = min(float(notional), cap)
    return filled, (filled / notional if notional > 0 else 1.0)


def delay_targets(targets, bars=1):
    """Shift a pandas target-weight frame by `bars` more bars (one-bar delay option)."""
    return targets.shift(bars).fillna(0.0) if bars else targets


def describe():
    return {"floor_per_side": FLOOR, "fee_floor": FEE_FLOOR, "slippage_floor": SLIP_FLOOR, "fee_tiers": FEE_TIERS,
            "liquidity_buckets": [[ub if ub != float("inf") else "inf", v] for ub, v in LIQ_BUCKETS],
            "vol_buckets": [[ub if ub != float("inf") else "inf", v] for ub, v in VOL_BUCKETS], "impact_k": IMPACT_K,
            "rule": "costs can only be raised above the 0.10 % fee + 0.05 % slippage floor, never lowered"}
