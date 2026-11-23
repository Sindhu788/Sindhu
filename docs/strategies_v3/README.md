# strategies_v3 - pre-registered new strategies (PART ST)

Frozen pre-registration specs for ST1-ST10 from `docs/MASTER_PLAN_V3_COMPLETE.md` section 9. **No results exist yet.** Research notes: [RESEARCH.md](RESEARCH.md). Lockbox dates: per `docs/LOCKBOX.md`.

| ID | Name | Timeframes | Combinations | File |
|---|---|---|---|---|
| ST1 | BTC 200-day moving-average regime filter | 1d | 6 | [ST01.md](ST01.md) |
| ST2 | Cross-sectional momentum, weekly rebalance | 1d (weekly rebalance) | 6 | [ST02.md](ST02.md) |
| ST3 | Mean reversion inside an uptrend (RSI(2)) | 4h filter, 1h entry | 3 | [ST03.md](ST03.md) |
| ST4 | Volatility squeeze breakout | 4h | 2 | [ST04.md](ST04.md) |
| ST5 | Supertrend / ATR trailing trend | 4h (+ 1d EMA(50) filter) | 4 | [ST05.md](ST05.md) |
| ST6 | BTC and ETH volatility-targeted allocation | 1d (weekly reset) | 3 | [ST06.md](ST06.md) |
| ST7 | Trend pullback with multi-timeframe entry | 1h -> 15m -> 1m | 6 | [ST07.md](ST07.md) |
| ST8 | Session open-range breakout | 15m | 4 | [ST08.md](ST08.md) |
| ST9 | Relative strength versus BTC | 1d | 4 | [ST09.md](ST09.md) |
| ST10 | VWAP reversion | 15m (+ 1h EMA(50) filter) | 3 | [ST10.md](ST10.md) |
| | **Total** | | **41** | |

**41 declared parameter combinations**, on top of the 44 tests already counted: the V3 multiple-testing correction must count **all 85 plus any extra** experiment added to the register.

Common settings (all ten): fee 0.1 % per side + slippage 0.05 % minimum (larger of that and X02 where available); long-only spot; entry at the next bar open after the signal bar closes; >= 100 trades in the development window or `INSUFFICIENT_DATA`; must beat buy-and-hold and sit outside the central 90 % of >= 1,000 random-entry runs; walk-forward IS/OOS gap check; lockbox evaluated once. Wallet rules fixed: 1 % risk per trade max, 15 % notional cap, max 4 positions, $5 minimum.
