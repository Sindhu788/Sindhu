# P9 second-engine cross-check (a check, not a trial)

Our engine (band 0, same orders) vs vectorbt `from_orders` (target-percent orders at the next open, 0.15 % per side). Flags: total return differs by more than 1 percentage point, or trade count by more than 2 %.

| candidate | set | engine total | vectorbt total | diff (pp) | engine trades | vectorbt trades | trade diff % | flags |
|---|---|---|---|---|---|---|---|---|
| D1 | worst | 64.24 % | UNVERIFIED: ImportError: Numba could not be imported.
--------------------------------------------------------------------------------
If you are seeing this message and are undertaking | | | | | |
| C1 | worst | 76.28 % | UNVERIFIED: ImportError: Numba could not be imported.
--------------------------------------------------------------------------------
If you are seeing this message and are undertaking | | | | | |
| E1 | worst | 84.20 % | UNVERIFIED: ImportError: Numba could not be imported.
--------------------------------------------------------------------------------
If you are seeing this message and are undertaking | | | | | |
| A1_180 | best | 745.55 % | UNVERIFIED: ImportError: Numba could not be imported.
--------------------------------------------------------------------------------
If you are seeing this message and are undertaking | | | | | |
| A1_ENS | best | 858.91 % | UNVERIFIED: ImportError: Numba could not be imported.
--------------------------------------------------------------------------------
If you are seeing this message and are undertaking | | | | | |
| A1_30 | best | 1549.51 % | UNVERIFIED: ImportError: Numba could not be imported.
--------------------------------------------------------------------------------
If you are seeing this message and are undertaking | | | | | |

## backtrader (rule A2, BTC close above its 200-day SMA, next-open fills)
- engine total 587.31 %, backtrader total 594.78 %, diff 7.46 pp; entries engine 29 vs backtrader 30; flags: flag_total, flag_trades

## QuantStats

- D1: Sharpe 0.45, max drawdown -34.9 %, tear sheet `docs/research/p9/quantstats/D1.html`
- C1: Sharpe 0.57, max drawdown -42.8 %, tear sheet `docs/research/p9/quantstats/C1.html`
- E1: Sharpe 0.43, max drawdown -79.2 %, tear sheet `docs/research/p9/quantstats/E1.html`
- A1_180: Sharpe 0.92, max drawdown -64.9 %, tear sheet `docs/research/p9/quantstats/A1_180.html`
- A1_ENS: Sharpe 1.05, max drawdown -48.9 %, tear sheet `docs/research/p9/quantstats/A1_ENS.html`
- A1_30: Sharpe 1.22, max drawdown -47.0 %, tear sheet `docs/research/p9/quantstats/A1_30.html`

Causes of any flag are written in `docs/research/P9_RESULTS.md` (section Cross-check) after reading this table. Freqtrade / Lean / Qlib: comparison notes only, not run.
