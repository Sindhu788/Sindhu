# MAIN_WALLET forward test, EPOCH 2 (pre-registration)

Written 2026-11-16 ~13:45 UTC (18:45 PKT), **before** any epoch-2 trade. Paper trading only. Nothing below may change after the start; a change = a new epoch.

## Why a restart
Epoch 1 (created 2026-11-07 13:12 UTC / 18:12 PKT): 62 closed trades, 13 wins, P&L -$10.52, profit factor 0.142, **all 62 from strategies classed FAILED**, 0 on 4h/1d (see docs/PROMPT1_FACTS.md). Those rules produced no evidence of an edge, and **epoch-1 results are NOT comparable with epoch 2**: different strategy eligibility, timeframes, coins, regime and risk-reward rules.

## Rules of epoch 2 (all stricter-only on top of the earlier wallet rules)
- Wallet: $100, 1 % risk per trade, 15 % position cap, max 4 positions, min $5, fee 0.10 % + slippage 0.05 % per side (round trip >= 0.30 %), daily loss limit -5 %, long-only. Unchanged.
- F1 only strategies with validation class ROBUST or FRAGILE may open a wallet position; everything else is shadow (signal journaled, no trade). Today that is exactly 1 strategy (FRAGILE, Ichimoku 1d, `d781b37694ef`). No strategy was re-classified.
- F2 no new long when the coin's or BTC's market_state is trending_down / volatile, or BTC is below its 200-day simple average (fails closed if the average is unreadable).
- F3 target distance >= max(1.0 %, 4 x round-trip cost, 1.5 x ATR14 % of the signal timeframe) and net RR = (target - cost)/(stop + cost) >= 2.0; levels are never changed.
- F4 coin allowlist (10 coins by 30-day USD volume, docs/PROMPT1_COIN_UNIVERSE.md). F5 timeframes 4h and 1d only.
- F6 after 20 closed trades in the window, wallet profit factor < 0.9 -> whole wallet paused until the owner acknowledges (`POST /api/wallet/resume`).
- F7 idle state published in `/api/wallet`, on Home and in the daily report.
- Config hash (SHA-256 of the canonical JSON of `main_wallet_*` + `p1_*` config defaults and the wallet core limits): `4d72995747caee87ca168c05be03b734fa87328451055b2167a537d3547f693b`.

## Start
Epoch 2 starts automatically when the last epoch-1 position has closed on its own stop/target (no exit price is invented); until then the new gates already block every new entry. Start timestamp = `epoch_started_at` in `/api/wallet` (UTC; PKT = UTC+5). **Recorded here after the reset:** _pending_.
Epoch-1 data is archived, not deleted: `wallet_id = MAIN_WALLET#E1` (+ `epoch = 1` where the column exists), and a full copy exists in Supabase schema `archive` (`*_20261116_pre_epoch2`, 69 / 64 / 1,064 rows of wallet_state / wallet_positions / wallet_journal, taken 2026-11-16 ~13:40 UTC).

## Verdict conditions (default, fixed now)
No verdict **before 60 days AND before 50 closed trades** (both must be reached). Then: profit factor with a bootstrap 95 % confidence interval, expectancy per trade after costs, max drawdown, versus BTC buy-and-hold over the same days. Honest expectation: with only one eligible strategy that fires rarely, 50 trades may take far longer than 60 days; in that case the verdict simply waits, and "no trades" is a legitimate, reported result. Verdict labels follow the project rules (no ROBUST without the sealed lockbox and a forward test that passed).

## Status after the deploy (2026-11-16 23:27 UTC / 2026-11-17 04:27 PKT)
Gates live since 2026-11-16 19:08 UTC (deploy f98b693). Epoch 2 start: **pending** (`epoch2_pending = 1`); one epoch-1 position is still open. The start time will be `epoch_started_at` in `/api/wallet` once it closes; it is not known yet.
