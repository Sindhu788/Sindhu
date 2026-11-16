# PROMPT 1: facts re-checked (read-only queries on Supabase `sindhu-db-oregon`)

Queried 2026-11-16 ~12:50 UTC (17:50 PKT). Nothing was written. The data review in the prompt was from 15 Nov; one day of new trades is included here.
Research table = `paper_positions` (the research engine, **not** a wallet). Wallet table = `wallet_positions` (MAIN_WALLET).

| # | Claim in the prompt | Re-run result | Verdict |
|---|---|---|---|
| 1 | MAIN_WALLET: 61 closed, 13 wins, P&L about -$10.40, all from FAILED strategies | **62** closed, 13 wins (21.0 %), P&L **-$10.52**, profit factor **0.142**, first open 2026-11-08 07:37 UTC (12:37 PKT), last close 2026-11-15 20:17 UTC. **62 of 62** rows have `validation_class = FAILED` | CONFIRMED (one more trade since the review) |
| 2 | Three strategies auto-paused for decay, wallet kept trading at PF ~0.14 | **Four** strategies are paused (`45040c58cf5a` 10 Nov, `87c0c79ac0cb`, `74c3a80238d4`, `e2d090ed4ff4` 14 Nov), all by the V4 X5 decay rule. Wallet kept trading: cash $76.05, 2 positions still open | CORRECTED (4, not 3) |
| 2b | Why no wallet-level stop | The only profit-factor pause (A12, `_review_strategy`) is **per strategy** and needs >= 20 closed trades of that one strategy. The 62 trades are spread over **16 strategies, at most 10 each, 0 with >= 20**, so it never fired. The wallet had no profit-factor check of its own. The drawdown throttle (X12) only halves risk at 5 % and stops entries at 8 %/12 % drawdown from the peak; peak was $100.03 | ROOT CAUSE FOUND (basis of F6) |
| 3 | Research engine: 62 enabled strategies, 900+ closed, mostly negative | **938 closed**, 48 open; 920 have complete stop/target; 385 wins (41.8 %); virtual P&L **-11,804** (losses -22,677, gains +10,873). Number of enabled strategies not re-queried (config table not read) | CONFIRMED (trades), enabled count NOT VERIFIED |
| 4 | `trending_down` label: 200 long trades, 21 % win, ~half of all losses | **201** long trades, **43 wins = 21.4 %**, P&L **-5,532** = 47 % of the -11,804 net | CONFIRMED |
| 5 | `volatile` longs: 0 of 8 won | **0 of 8**, P&L -430 | CONFIRMED |
| 6 | 553 of 923 trades planned RR < 1.5 | **556 of 920** (RR = tp distance / stop distance), P&L -3,136, but 318 of them won (57 %): small targets win often and lose big | CONFIRMED (556) |
| 7 | 161 take-profit < 0.5 %, 90 < 0.3 % | **162** under 0.5 % (60 wins, -1,162), **91** under 0.3 % (4 wins, -634) | CONFIRMED (162 / 91) |
| 8 | Round-trip cost about 0.30 % | 2 x (0.10 % fee + 0.05 % slippage) = **0.30 %** (wallet code `DEFAULTS`); real wallet slippage per trade was 0.050-0.140 % (liquidity model), so cost is >= 0.30 % | CONFIRMED |
| 9 | 83 of 455 stop-loss exits first reached +1R | Long trades only (the sign convention for shorts was not re-derived): **57 of 291** stop-loss exits had `highest_price_seen` >= entry + 1 x stop distance (19.6 %). All stop-loss exits (long and short) = 474 | CORRECTED (57/291 for longs; the 83/455 figure NOT reproduced) |
| 10 | ZEC, HYPE, PEPE, UNI > half of the losses | ZEC -1,998, HYPE -1,619, PEPE -1,515, UNI -1,353 = **-6,485 = 55 %** of the net -11,804 | CONFIRMED |
| 11 | NFT/LIT zero wins | NFT: 12 trades, 0 wins, -561. LIT not re-queried | PARTLY CONFIRMED |

Extra findings used by the fixes:
- Wallet closed trades by timeframe: 15m 29 (-4.19), 5m 21 (-4.31), 1h 12 (-2.02). **None on 4h or 1d.**
- `paper_trading/validation_classes.json` (generated 5 Nov): 42 strategies: 36 FAILED, 5 INSUFFICIENT_DATA, **1 FRAGILE** (`d781b37694ef`, Ichimoku 1d Indicator-Exit), 0 ROBUST. So with the Prompt 1 rules exactly one strategy can ever trade the wallet, and it fires rarely.
- Wallet equity now: cash 76.05 + 2 open positions; day-start equity today 89.48. Wallet created 2026-11-07 13:12 UTC (18:12 PKT) (the prompt said 7 Nov: correct).
- Live service at the time of the query: deploy `dep-dboueu0ae00c73a76mug` (commit 9ac2dfe) live; scans "complete, 10 coins, 0 errors"; memory about 243-269 MB.
