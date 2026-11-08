"""Benchmarks for strategy reports (Master Plan V3, section 10, "V1. Benchmarks").

Pure, deterministic (seeded) helpers. This module is independent of the
backtester internals: it consumes plain inputs (price Series / OHLC
DataFrames and a list of trades) and returns plain dicts.

Two benchmarks, over the same period, same coins, same costs:

1. ``buy_and_hold``: equal-weight buy-and-hold of the universe, paying entry
   and exit costs, plus rebalancing costs when ``rebalance`` is given.
2. ``random_entry_benchmark``: at least 1,000 random-entry runs that keep the
   same number of trades per coin and the same holding times, with entry bars
   chosen at random. The strategy's profit factor and total return are ranked
   inside that distribution and the percentile is reported. A result inside
   the central 90 percent (5 <= percentile <= 95 for BOTH metrics) means
   "no demonstrated edge from the entry rule".

Conventions (documented on purpose, keep them stable):

* Costs: ``fee_pct`` and ``slippage_pct`` are PER SIDE and are charged on
  entry and on exit. They can never be lower than the defaults
  (0.001 fee, 0.0005 slippage); lower values raise ``ValueError``.
* A trade is ``{symbol, entry_i, exit_i, entry_price, exit_price}`` (dict, or
  a DataFrame with these columns). ``entry_i`` / ``exit_i`` are POSITIONAL bar
  indices into ``ohlc_by_symbol[symbol]``. The trade is interpreted as
  "enter at the CLOSE of bar entry_i, exit at the CLOSE of bar exit_i".
  Random trades use exactly the same convention (close to close).
* Net return per trade:
  ``net = exit_price * (1 - fee - slip) / (entry_price * (1 + fee + slip)) - 1``
* Holding time = ``exit_i - entry_i`` bars. A trade occupies bars
  entry_i..exit_i inclusive; random trades on the same symbol never share a
  bar with each other.
* ``total_return`` of a trade list is the simple SUM of net returns;
  ``compounded_return`` is ``prod(1 + net) - 1``. Both are reported. The
  random-entry percentile for "return" uses ``total_return`` (the sum), which
  does not depend on trade ordering.
* Profit factor = sum of positive net returns / |sum of negative net returns|
  (``inf`` when there are no losing trades and at least one winner, ``0.0``
  when there are no winners).
* Percentile = mid-rank: percent of random runs strictly below the strategy
  plus half of the runs equal to it.
"""

from __future__ import annotations

from typing import Any, Callable, Mapping

import numpy as np
import pandas as pd

DEFAULT_FEE_PCT = 0.001
DEFAULT_SLIPPAGE_PCT = 0.0005
DEFAULT_N_RUNS = 1000
DEFAULT_SEED = 7
MIN_TRADES_FOR_VERDICT = 100
CENTRAL_LOW = 5.0
CENTRAL_HIGH = 95.0

VERDICT_BEATS_BOTH = "BEATS BOTH"
VERDICT_FAILS_BUY_AND_HOLD = "FAILS BUY-AND-HOLD"
VERDICT_NO_EDGE_VS_RANDOM = "NO EDGE VS RANDOM"
VERDICT_INSUFFICIENT_DATA = "INSUFFICIENT_DATA"

TRADE_COLUMNS = ("symbol", "entry_i", "exit_i", "entry_price", "exit_price")

_EPS = 1e-12


# --------------------------------------------------------------------------
# Costs
# --------------------------------------------------------------------------
def validate_costs(fee_pct: float = DEFAULT_FEE_PCT,
                   slippage_pct: float = DEFAULT_SLIPPAGE_PCT) -> float:
    """Return the per-side cost (fee + slippage); raise if below the minimum."""
    fee = float(fee_pct)
    slip = float(slippage_pct)
    if not np.isfinite(fee) or fee < DEFAULT_FEE_PCT - _EPS:
        raise ValueError(
            f"fee_pct={fee_pct} is below the minimum {DEFAULT_FEE_PCT} per side")
    if not np.isfinite(slip) or slip < DEFAULT_SLIPPAGE_PCT - _EPS:
        raise ValueError(
            f"slippage_pct={slippage_pct} is below the minimum "
            f"{DEFAULT_SLIPPAGE_PCT} per side")
    return fee + slip


def net_return(entry_price, exit_price, fee_pct: float = DEFAULT_FEE_PCT,
               slippage_pct: float = DEFAULT_SLIPPAGE_PCT):
    """Net return of a long trade after per-side costs (scalar or array)."""
    c = validate_costs(fee_pct, slippage_pct)
    entry = np.asarray(entry_price, dtype=float)
    exit_ = np.asarray(exit_price, dtype=float)
    return exit_ * (1.0 - c) / (entry * (1.0 + c)) - 1.0


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def _max_drawdown(equity: np.ndarray, start_value: float = 1.0) -> float:
    """Max drawdown as a positive fraction, peak includes the start capital."""
    if equity.size == 0:
        return 0.0
    peaks = np.maximum.accumulate(np.concatenate([[start_value], equity]))[1:]
    dd = 1.0 - equity / peaks
    return float(max(0.0, np.max(dd)))


def _slice_period(obj, start, end):
    if start is None and end is None:
        return obj
    return obj.loc[start:end]


def _trades_frame(trades) -> pd.DataFrame:
    if isinstance(trades, pd.DataFrame):
        df = trades.copy()
    else:
        df = pd.DataFrame(list(trades))
    if df.empty:
        return pd.DataFrame({c: pd.Series(dtype=float) for c in TRADE_COLUMNS})
    missing = [c for c in TRADE_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"trades are missing columns: {missing}")
    df = df.loc[:, list(TRADE_COLUMNS)].reset_index(drop=True)
    df["entry_i"] = df["entry_i"].astype(int)
    df["exit_i"] = df["exit_i"].astype(int)
    df["entry_price"] = df["entry_price"].astype(float)
    df["exit_price"] = df["exit_price"].astype(float)
    if (df["exit_i"] < df["entry_i"]).any():
        raise ValueError("every trade needs exit_i >= entry_i")
    if (df["entry_price"] <= 0).any() or (df["exit_price"] <= 0).any():
        raise ValueError("trade prices must be positive")
    return df


def _profit_factor_rows(rets: np.ndarray) -> np.ndarray:
    """Profit factor along the last axis (works for 1-D and 2-D)."""
    gains = np.where(rets > 0, rets, 0.0).sum(axis=-1)
    losses = -np.where(rets < 0, rets, 0.0).sum(axis=-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        pf = np.where(losses > 0, gains / np.where(losses > 0, losses, 1.0),
                      np.where(gains > 0, np.inf, 0.0))
    return pf


def _percentile_of(value: float, dist: np.ndarray) -> float:
    dist = np.asarray(dist, dtype=float)
    if dist.size == 0:
        return float("nan")
    below = np.sum(dist < value)
    equal = np.sum(dist == value)
    return float(100.0 * (below + 0.5 * equal) / dist.size)


def _summary(dist: np.ndarray) -> dict:
    dist = np.asarray(dist, dtype=float)
    finite = dist[np.isfinite(dist)]
    out = {
        "n": int(dist.size),
        "n_infinite": int(np.sum(np.isinf(dist))),
        "mean": float(np.mean(finite)) if finite.size else float("nan"),
        "std": float(np.std(finite)) if finite.size else float("nan"),
    }
    for q in (5, 25, 50, 75, 95):
        out[f"p{q}"] = float(np.percentile(dist, q)) if dist.size else float("nan")
    out["min"] = float(np.min(dist)) if dist.size else float("nan")
    out["max"] = float(np.max(dist)) if dist.size else float("nan")
    return out


def _close_array(df) -> np.ndarray:
    if isinstance(df, pd.Series):
        return df.to_numpy(dtype=float)
    if "close" not in df.columns:
        raise ValueError("OHLC frames need a 'close' column")
    return df["close"].to_numpy(dtype=float)


def _window_bounds(df, start, end) -> tuple[int, int]:
    """Positional [lo, hi] (inclusive) bar bounds of the period in df."""
    n = len(df)
    if n == 0:
        return 0, -1
    if start is None and end is None:
        return 0, n - 1
    idx = df.index
    lo = 0 if start is None else int(idx.searchsorted(pd.Timestamp(start)
                                                       if isinstance(idx, pd.DatetimeIndex) else start,
                                                       side="left"))
    hi = n - 1 if end is None else int(idx.searchsorted(pd.Timestamp(end)
                                                         if isinstance(idx, pd.DatetimeIndex) else end,
                                                         side="right")) - 1
    return lo, hi


# --------------------------------------------------------------------------
# Buy and hold
# --------------------------------------------------------------------------
def buy_and_hold(closes_by_symbol: Mapping[str, pd.Series], start=None, end=None,
                 rebalance: str | None = None,
                 fee_pct: float = DEFAULT_FEE_PCT,
                 slippage_pct: float = DEFAULT_SLIPPAGE_PCT) -> dict:
    """Equal-weight buy-and-hold of the universe over [start, end].

    * Capital 1.0 is split equally across symbols at the first common close
      in the period; each buy pays (fee + slippage).
    * ``equity`` is the LIQUIDATION value at each close (i.e. the exit cost is
      already deducted), so ``equity.iloc[-1] - 1`` is the net total return.
    * ``rebalance`` ("W", "M", or any pandas period alias; requires a
      DatetimeIndex): on the first bar of each new period the portfolio is
      reset to equal weight and the traded notional pays (fee + slippage).
    * ``max_drawdown`` is a positive fraction measured from the running peak,
      where the starting capital 1.0 counts as the first peak.
    """
    c = validate_costs(fee_pct, slippage_pct)
    if not closes_by_symbol:
        raise ValueError("closes_by_symbol is empty")
    frame = pd.concat({s: pd.Series(v, dtype=float) for s, v in closes_by_symbol.items()},
                      axis=1).sort_index()
    frame = _slice_period(frame, start, end).dropna(how="any")
    if len(frame) < 1:
        raise ValueError("no common bars for the universe in the period")
    prices = frame.to_numpy(dtype=float)
    if (prices <= 0).any():
        raise ValueError("prices must be positive")
    n_bars, n_sym = prices.shape

    rebalance_mask = np.zeros(n_bars, dtype=bool)
    if rebalance:
        if not isinstance(frame.index, pd.DatetimeIndex):
            raise ValueError("rebalance needs a DatetimeIndex")
        alias = {"ME": "M", "MS": "M", "W-SUN": "W"}.get(rebalance, rebalance)
        idx = frame.index.tz_localize(None) if frame.index.tz is not None else frame.index
        periods = idx.to_period(alias)
        labels = np.asarray(periods.asi8)
        rebalance_mask[1:] = labels[1:] != labels[:-1]

    units = (1.0 / n_sym) / (prices[0] * (1.0 + c))
    equity = np.empty(n_bars)
    rebalance_cost_total = 0.0
    n_rebalances = 0
    for t in range(n_bars):
        p = prices[t]
        if rebalance_mask[t]:
            values = units * p
            total = values.sum()
            # Solve V' = total - c * sum|V'/n - v_i| by fixed-point iteration.
            new_total = total
            for _ in range(50):
                nxt = total - c * np.abs(new_total / n_sym - values).sum()
                if abs(nxt - new_total) < 1e-15:
                    new_total = nxt
                    break
                new_total = nxt
            rebalance_cost_total += total - new_total
            n_rebalances += 1
            units = (new_total / n_sym) / p
        equity[t] = float(np.dot(units, p)) * (1.0 - c)

    equity_series = pd.Series(equity, index=frame.index, name="buy_and_hold_equity")
    return {
        "total_return": float(equity[-1] - 1.0),
        "max_drawdown": _max_drawdown(equity),
        "equity": equity_series,
        "symbols": list(frame.columns),
        "n_bars": int(n_bars),
        "rebalance": rebalance,
        "n_rebalances": int(n_rebalances),
        "rebalance_cost": float(rebalance_cost_total),
        "cost_per_side": float(c),
    }


# --------------------------------------------------------------------------
# Trade statistics
# --------------------------------------------------------------------------
def trade_stats(trades, fee_pct: float = DEFAULT_FEE_PCT,
                slippage_pct: float = DEFAULT_SLIPPAGE_PCT) -> dict:
    """Profit factor, simple-sum and compounded return, win rate, count."""
    c = validate_costs(fee_pct, slippage_pct)
    df = _trades_frame(trades)
    n = int(len(df))
    if n == 0:
        return {"n": 0, "profit_factor": 0.0, "total_return": 0.0,
                "compounded_return": 0.0, "win_rate": 0.0,
                "mean_return": 0.0, "net_returns": np.array([])}
    rets = df["exit_price"].to_numpy() * (1.0 - c) / (df["entry_price"].to_numpy() * (1.0 + c)) - 1.0
    return {
        "n": n,
        "profit_factor": float(_profit_factor_rows(rets)),
        "total_return": float(rets.sum()),
        "compounded_return": float(np.prod(1.0 + rets) - 1.0),
        "win_rate": float(np.mean(rets > 0)),
        "mean_return": float(rets.mean()),
        "net_returns": rets,
    }


# --------------------------------------------------------------------------
# Random-entry benchmark
# --------------------------------------------------------------------------
def _sample_entries(rng: np.random.Generator, holds: np.ndarray, lo: int, hi: int,
                    n_runs: int) -> tuple[np.ndarray, np.ndarray]:
    """Random non-overlapping placements of the given holds inside [lo, hi].

    Each run: holds are put in a random order, then the free bars ("slack")
    are distributed uniformly over the k+1 gaps (stars and bars), giving a
    uniform draw over all non-overlapping placements for that order. Returns
    (entries, holds_in_order), both shape (n_runs, k).
    """
    k = holds.size
    n_bars = hi - lo + 1
    occupied = int(np.sum(holds + 1))
    slack = n_bars - occupied
    if slack < 0:
        raise ValueError(
            f"{k} trades with total hold {int(holds.sum())} bars do not fit "
            f"into {n_bars} bars without overlap")
    order = np.argsort(rng.random((n_runs, k)), axis=1)
    h = holds[order]
    gaps = np.sort(rng.integers(0, slack + 1, size=(n_runs, k)), axis=1)
    offsets = np.cumsum(h + 1, axis=1) - (h + 1)
    entries = lo + gaps + offsets
    return entries, h


def random_entry_benchmark(trades, ohlc_by_symbol: Mapping[str, Any],
                           n_runs: int = DEFAULT_N_RUNS, seed: int = DEFAULT_SEED,
                           exit_rule: Callable[[pd.DataFrame, int], int] | None = None,
                           start=None, end=None,
                           fee_pct: float = DEFAULT_FEE_PCT,
                           slippage_pct: float = DEFAULT_SLIPPAGE_PCT,
                           return_runs: bool = False) -> dict:
    """Rank the strategy against random-entry runs with the same trade shape.

    For each run and each symbol: the same number of trades and the same
    multiset of holding times as the strategy's trades on that symbol; entry
    bars are random, non-overlapping, and the whole hold fits inside the
    period (``start``/``end`` restrict the bars, default: the whole frame).
    Entry at the close of the entry bar, exit at the close of the exit bar.

    ``exit_rule(df, entry_i) -> exit_i`` (optional) reuses the strategy's
    stop/target logic. Its exit is clipped into [entry_i, entry_i + hold], so
    the strategy's holding time acts as the time stop and random trades still
    never overlap. With an exit_rule the per-trade loop runs in Python.
    """
    c = validate_costs(fee_pct, slippage_pct)
    n_runs = int(n_runs)
    if n_runs < 1:
        raise ValueError("n_runs must be >= 1")
    df_tr = _trades_frame(trades)
    strat = trade_stats(df_tr, fee_pct, slippage_pct)
    rng = np.random.default_rng(seed)

    run_returns = []
    per_symbol_counts = {}
    per_symbol_holds = {}
    sampled = {}
    for symbol in sorted(df_tr["symbol"].unique().tolist(), key=str):
        if symbol not in ohlc_by_symbol:
            raise ValueError(f"no OHLC data for traded symbol {symbol!r}")
        sym_df = ohlc_by_symbol[symbol]
        closes = _close_array(sym_df)
        sub = df_tr[df_tr["symbol"] == symbol]
        holds = (sub["exit_i"] - sub["entry_i"]).to_numpy(dtype=np.int64)
        lo, hi = _window_bounds(sym_df, start, end)
        entries, h = _sample_entries(rng, holds, lo, hi, n_runs)
        exits = entries + h
        if exit_rule is not None:
            exits = exits.copy()
            for r in range(n_runs):
                for j in range(entries.shape[1]):
                    e = int(entries[r, j])
                    x = int(exit_rule(sym_df, e))
                    exits[r, j] = min(max(x, e), e + int(h[r, j]))
        rets = closes[exits] * (1.0 - c) / (closes[entries] * (1.0 + c)) - 1.0
        run_returns.append(rets)
        per_symbol_counts[symbol] = int(holds.size)
        per_symbol_holds[symbol] = sorted(holds.tolist())
        if return_runs:
            sampled[symbol] = {"entries": entries, "exits": exits}

    if run_returns:
        all_rets = np.concatenate(run_returns, axis=1)
    else:
        all_rets = np.zeros((n_runs, 0))
    pf_dist = _profit_factor_rows(all_rets)
    ret_dist = all_rets.sum(axis=1)

    pct_pf = _percentile_of(strat["profit_factor"], pf_dist)
    pct_ret = _percentile_of(strat["total_return"], ret_dist)
    inside = bool(CENTRAL_LOW <= pct_pf <= CENTRAL_HIGH
                  and CENTRAL_LOW <= pct_ret <= CENTRAL_HIGH)
    out = {
        "n_runs": n_runs,
        "seed": seed,
        "n_trades": strat["n"],
        "strategy_profit_factor": strat["profit_factor"],
        "strategy_total_return": strat["total_return"],
        "percentile_pf": pct_pf,
        "percentile_return": pct_ret,
        "pf_dist": _summary(pf_dist),
        "return_dist": _summary(ret_dist),
        "inside_central_90": inside,
        "interpretation": ("no demonstrated edge from the entry rule" if inside
                           else "outside the central 90% of random entries"),
        "trades_per_symbol": per_symbol_counts,
        "holds_per_symbol": per_symbol_holds,
    }
    if return_runs:
        out["runs"] = sampled
        out["pf_values"] = pf_dist
        out["return_values"] = ret_dist
    return out


# --------------------------------------------------------------------------
# Combined comparison
# --------------------------------------------------------------------------
def compare(strategy_trades, ohlc_by_symbol: Mapping[str, Any], start=None, end=None,
            n_runs: int = DEFAULT_N_RUNS, seed: int = DEFAULT_SEED,
            exit_rule: Callable[[pd.DataFrame, int], int] | None = None,
            rebalance: str | None = None,
            fee_pct: float = DEFAULT_FEE_PCT,
            slippage_pct: float = DEFAULT_SLIPPAGE_PCT,
            strategy_return_key: str = "compounded_return") -> dict:
    """Strategy vs buy-and-hold vs random entry, with a one-word verdict.

    Verdict order: fewer than 100 trades -> INSUFFICIENT_DATA; strategy return
    (``strategy_return_key``, default the compounded return) not above the
    buy-and-hold return -> FAILS BUY-AND-HOLD; strategy not above the 95th
    percentile of random runs for BOTH profit factor and total return ->
    NO EDGE VS RANDOM; otherwise BEATS BOTH. The flags ``beats_buy_and_hold``
    and ``beats_random`` are always reported so a double failure is visible.
    Buy-and-hold uses every symbol in ``ohlc_by_symbol`` (the universe).
    """
    validate_costs(fee_pct, slippage_pct)
    stats = trade_stats(strategy_trades, fee_pct, slippage_pct)
    stats_public = {k: v for k, v in stats.items() if k != "net_returns"}
    closes = {s: pd.Series(_close_array(df), index=df.index) for s, df in ohlc_by_symbol.items()}
    bh = buy_and_hold(closes, start, end, rebalance=rebalance,
                      fee_pct=fee_pct, slippage_pct=slippage_pct)
    result = {
        "strategy": stats_public,
        "buy_and_hold": {k: v for k, v in bh.items() if k != "equity"},
        "buy_and_hold_equity": bh["equity"],
        "random_entry": None,
        "beats_buy_and_hold": None,
        "beats_random": None,
        "verdict": None,
    }
    if stats["n"] < MIN_TRADES_FOR_VERDICT:
        result["verdict"] = VERDICT_INSUFFICIENT_DATA
        result["reason"] = (f"{stats['n']} trades < {MIN_TRADES_FOR_VERDICT} "
                            "required for a verdict")
        return result

    rnd = random_entry_benchmark(strategy_trades, ohlc_by_symbol, n_runs=n_runs,
                                 seed=seed, exit_rule=exit_rule, start=start, end=end,
                                 fee_pct=fee_pct, slippage_pct=slippage_pct)
    result["random_entry"] = rnd
    beats_bh = bool(stats[strategy_return_key] > bh["total_return"])
    beats_rnd = bool(rnd["percentile_pf"] > CENTRAL_HIGH
                     and rnd["percentile_return"] > CENTRAL_HIGH)
    result["beats_buy_and_hold"] = beats_bh
    result["beats_random"] = beats_rnd
    if not beats_bh:
        result["verdict"] = VERDICT_FAILS_BUY_AND_HOLD
    elif not beats_rnd:
        result["verdict"] = VERDICT_NO_EDGE_VS_RANDOM
    else:
        result["verdict"] = VERDICT_BEATS_BOTH
    result["table"] = [
        {"name": "strategy", "return": stats[strategy_return_key],
         "profit_factor": stats["profit_factor"]},
        {"name": "buy_and_hold", "return": bh["total_return"],
         "max_drawdown": bh["max_drawdown"]},
        {"name": "random_entry_percentile", "percentile_pf": rnd["percentile_pf"],
         "percentile_return": rnd["percentile_return"]},
    ]
    return result


__all__ = [
    "DEFAULT_FEE_PCT", "DEFAULT_SLIPPAGE_PCT", "MIN_TRADES_FOR_VERDICT",
    "VERDICT_BEATS_BOTH", "VERDICT_FAILS_BUY_AND_HOLD", "VERDICT_NO_EDGE_VS_RANDOM",
    "VERDICT_INSUFFICIENT_DATA", "validate_costs", "net_return", "buy_and_hold",
    "trade_stats", "random_entry_benchmark", "compare",
]
