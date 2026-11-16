# PROMPT 1: what-if replay of the new gates on history (read-only)

Run 2026-11-16 ~13:20 UTC (18:20 PKT) as read-only SQL on Supabase `sindhu-db-oregon`; nothing was written. **In-sample, rough estimate, NOT proof**: the gates were designed after seeing these same trades, the sample is 8 days of one falling market (BTC about -14 %), and the research P&L is in a large *virtual* balance.

## What was replayed and what was not
| Gate | Replayed how | Not replayed |
|---|---|---|
| F1 class | trade's strategy is `d781b37694ef` (the only ROBUST/FRAGILE one), classes as in `validation_classes.json` (5 Nov) | the class today is applied to old trades |
| F5 timeframe | `timeframe in (4h, 1d)` | |
| F4 coins | symbol in the 10-coin allowlist | |
| F2 regime | the **coin's own** `market_state` at entry (`trending_down`, `volatile`) | BTC's state and BTC-below-200d: not stored with old trades, and the BTC daily history after 7 Jul 2026 sits behind the sealed lockbox in the project dataset, so those two parts are **NOT VERIFIED**; the real gate is stricter than this replay |
| F3 target / net RR | `tp% >= 1.2` (4 x 0.30 % cost floor, which is above the 1.0 % floor) and `(tp% - 0.30)/(sl% + 0.30) >= 2` | the 1.5 x ATR14 floor (ATR of the signal timeframe is not stored), so rejections are **understated** |
| F6, F7, F8 | not trade filters | |
Research table: 938 closed trades; **390 are longs** with complete levels (the wallet is long-only); the 530 shorts are outside the wallet's scope (net about -1.2k virtual, derived from -11.8k total minus -10.6k longs). Wallet table: 62 closed trades.

## A. Research engine, 390 closed LONG trades (virtual $; win = pnl > 0)
| Gate (alone) | Rejected: n / wins / P&L / avg % | Kept: n / wins / P&L / avg % |
|---|---|---|
| none (all longs) | | 390 / 90 (23 %) / -10,648 / -1.25 % |
| F1 class | 390 / 90 / -10,648 / -1.25 % | 0 |
| F5 timeframe (4h, 1d) | 385 / 90 / -10,421 / -1.21 % | 5 / 0 / -227 / -4.35 % |
| F4 coin allowlist | 187 / 50 / -4,572 / -1.08 % | 203 / 40 / -6,076 / -1.39 % |
| F2 coin regime label | 209 / 43 / -5,961 / -1.14 % | 181 / 47 / -4,687 / -1.37 % |
| F3 min target + net RR (no ATR) | 287 / 87 / -6,084 / -0.87 % | 103 / 3 / -4,564 / -2.30 % |
| F2+F3+F4+F5 (without F1) | 388 / 90 / -10,548 / -1.22 % | 2 / 0 / -100 / -6.06 % |
| **all gates incl. F1** | **390 / 90 / -10,648** | **0 trades** |

## B. MAIN_WALLET, 62 closed trades (real paper $, P&L -$10.52, 13 wins)
| Gate (alone) | Rejected: n / wins / P&L | Kept: n / wins / P&L |
|---|---|---|
| F1 class | 62 / 13 / -10.52 | 0 |
| F5 timeframe | 62 / 13 / -10.52 | 0 (no wallet trade was 4h/1d) |
| F4 coin allowlist | 27 / 6 / -4.21 | 35 / 7 / -6.31 |
| F2 coin regime label | 36 / 7 / -6.08 | 26 / 6 / -4.44 |
| F3 min target + net RR (no ATR) | 44 / 12 / -5.92 | 17 / 1 / -4.39 (1 trade had no usable levels) |
| F2+F3+F4+F5 | 62 / 13 / -10.52 | 0 |
| **all gates** | **62 / 13 / -10.52** | **0 trades** |

## What this says (honest reading)
1. **The combined result is trivial: the gates would have taken none of the 62 wallet trades and none of the 390 research longs**, so the "saved" -$10.52 (wallet) is simply what you do not lose by not trading. It is not evidence that the gates find winners. The wallet will mostly sit in cash.
2. **F1 and F5 do all the work.** No wallet trade was on 4h/1d and none came from an allowed class. F2, F3 and F4 each remove roughly half of the trades and half of the loss; none of them selects winners in this sample: win rate of rejected vs kept is 21 % vs 26 % (F2), 27 % vs 20 % (F4, coins on the allowlist did *worse*: ZEC and SOL are on it).
3. **F3 is a cost protection, not a win-rate improver.** It rejects the small-target trades that win often but lose big (30 % wins) and keeps trades with large targets, which in the research exit logic almost never got hit (3 wins in 103, average -2.3 %). Whether a 1:2+ trade has an edge is the question of X7: 31-38 % win rate, positive in-sample expectancy, not robust.
4. The regime part for BTC (state, 200-day average) is the strongest reason for the gate (BTC fell about 14 % in the window and longs lost 77 % of the time) but could not be replayed here.
5. Costs of the approach: far fewer signals, long periods of "idle" (F7), and the forward test (epoch 2) may need many months to reach 50 trades.
