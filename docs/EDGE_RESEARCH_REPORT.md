# GRAND2 Part D: edge research on older data (paper only)

Pre-registered and frozen BEFORE any test: `docs/research/EDGE_PREREGISTRATION.json` (hash `66b18d63537159fd`, commit 83eb47a). Code `research/g2/edge_older.py`.
Data: Binance public archives, 1h/4h, 2023-11..2025-10, 47 of 50 coins (HYPE, GRAM, MARSCOIN have no history; 10 coins in the lockbox have partial history and are flagged `less_history`, never hidden). Quality: 0 gaps, 2 price spikes (kept, flagged).
Method: design = existing year 2025-11..2026-11-04 (context only, nothing tuned); lockbox = OLDER 2023-11..2025-10, opened once per idea (register `EDGE_LOCKBOX_REGISTER.json`). Costs 0.10 %/side + 0.05 % slippage, shorts also pay funding 0.01 %/8 h and gap fills. Benchmarks: random entries (K=100) and equal-weight buy-and-hold. Need >= 50 trades, PF >= 1.2, expectancy > 0, above the random 95th percentile.

| Idea | Lockbox verdict | Trades | PF | Exp R | Beats random | Bull | Bear | Sideways | Design-year PF |
|---|---|---|---|---|---|---|---|---|---|
| E1 4h downtrend pullback SHORT | FAIL | 151 | 0.77 | -0.14 | 24 % | 57 tr PF 0.74 | 4 tr INCONCLUSIVE | 90 tr PF 0.85 | 1.04 |
| E2 regime switch (long+short) | FAIL (0.139 R is below the random p95 0.175) | 200 | 1.25 | +0.14 | 91 % | 70 tr PF 1.10 | 10 tr INCONCLUSIVE | 120 tr PF 1.39 (see note) | 0.53 |
| E3 daily trend long (55d breakout) | PASS (candidate only) | 172 | 2.10 | +0.60 | 99 % | 96 tr PF 2.49 PASS | 2 tr INCONCLUSIVE | 74 tr PF 1.55 FAIL | 1.18 |

Fee levels (measure only): 0.04 / 0.075 / 0.10 % per side change the E3 PF from 2.13 to 2.10 and E2 from 1.29 to 1.25, so fees are not what decides these results; slippage, gaps and funding stay in.

## Is there any edge in any market regime?
Honest answer: **maybe one weak candidate, nothing proven.** Only E3 passed, and only in the BULL regime of 2023-25, when the equal-weight buy-and-hold of these coins was +115.8 %. In the existing (falling) year E3 had PF 1.18 and PF 0.91 in its bull months, so it did not hold up. Reasons to distrust it: the coin list is today's top 50 (survivorship), one strong bull cycle, and a trend-follower in a bull run mostly measures the bull run. No bear-market evidence exists for any idea (bear regime had 2 to 10 trades: INCONCLUSIVE). The E2 sideways "PASS" uses an approximate bar and its design-year PF is 0.53: ignore it.
Decision: E3 becomes a **candidate for a LAB wallet forward test only**. Nothing is promoted to MAIN (MAIN stays long-only, in cash). A fresh-data forward test of at least 28 days and 50 trades is needed before any trust.
