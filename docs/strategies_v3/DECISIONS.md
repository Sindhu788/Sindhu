# Pre-registration decisions (8 Nov 2026, BEFORE any ST1-ST10 result exists)

The plan left these points open. Rule used (owner, 8 Nov): pick the safest workable option, write it down, do not ask.
These decisions are part of the frozen specification; changing one later creates a new test (TEST_REGISTER) and a dirty lockbox.

| # | Open point | Decision | Why it is the safe choice |
|---|---|---|---|
| 1 | ST2 "equal-weight top K" and ST6 "f up to 1" cannot fit the 15 % notional cap / max 4 positions | The primary test applies the real wallet rules (15 % cap per position, max 4 positions, 1 % risk). No unconstrained variant is tested | Tests what could really run; no extra tests |
| 2 | ST2, ST5, ST6 have no stop for the 1 %-risk sizing | Sizing stop distance = 2 x ATR(14) of the entry timeframe (R2 rule). ST5 uses the distance to its Supertrend line if that is larger. Sizing only, not an exit | Plan rule R2; never a tighter stop than the market's noise |
| 3 | ST6 "equal-risk blend" and rebalance day | Inverse-volatility weights (30-day realized vol); rebalance Sunday 00:00 UTC on the closed daily candle, same as ST2 | Deterministic, matches ST2 |
| 4 | ST1 / ST6 trade counts (<100 likely) | ST1 judged pooled BTC+ETH; under 100 trades it is INSUFFICIENT_DATA, reported as such. ST6 is judged only as an allocation reference (drawdown, return/vol vs buy-and-hold); it is never promoted on a trade-count verdict | No "pass" without enough evidence |
| 5 | Random-entry benchmark for allocation strategies | ST2: random selection of K coins each rebalance (>=1,000 runs, same costs). ST6: not applicable - compared with buy-and-hold only, labelled | The comparison that matches the rule |
| 6 | Universe for 15m and below | ST7 top 10 by dollar volume (plan said 10-15); ST10 top 15; others per plan step 3 (top 20) | Most liquid = most realistic fills |
| 7 | ST8 "session end" | Asia 00:00-08:00, London 07:00-16:00, New York 13:00-21:00 UTC; time exit = end + 2 h | Standard session hours, fixed in advance |
| 8 | Values that appear both in the rule text and in the grid | The rule text is the base; the grid lists the combinations tested; nothing else | Avoids hidden extra tests |
| 9a | ST4 percentile / volume average windows | Exclude the signal bar (previous 120 / 20 bars); ATR on 4h | No look-ahead into the signal bar |
| 9b | ST9 3 x ATR trail | From the highest close since entry | Plan wording for ST1/ST4 |
| 9c | ST10 "touches VWAP" | Exit when the bar's high reaches VWAP, fill at VWAP; sigma over the previous 96 bars even across the 00:00 reset | As written; noted as slightly optimistic in the report |
| 9d | ST3 24-hour time exit | Exit at the next 1h open after 24 h | Same next-open rule as entries |
| 10 | ST7 1m history | 12 months of 1m data exist; development window ~8 months (LOCKBOX.md) | Data present |
| 11 | Walk-forward windows (plan: 12m train / 3m test) | Fixed in V2 before results: train 4 months, test 2 months, step 2 months, purge = max holding time; daily strategies the same (few trades -> likely INSUFFICIENT_DATA, reported) | Only scheme that fits 8 months |

Also corrected: RESEARCH.md evidence count for ST3 is 3 (not 2).
