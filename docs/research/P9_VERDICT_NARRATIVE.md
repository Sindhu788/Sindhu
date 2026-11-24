# P9 verdict in plain words (24 Nov 2026)

Paper / research only. Backtests are not a promise. Numbers: `P9_RESULTS.md`, `P9_VERDICTS.json`, raw `P9_RESULTS_main.json` and `P9_RESULTS_lockbox.json`.
Rules were frozen before the run: `PREREG_P9_2026-11-24.md` (commit 8faa015, SHA-256 1ed27ad2...). The runner refuses to run if that file changed.

## Result: no candidate passed
14 new ideas were tested (BTC trend variants A1/A2/A3, hold-longer variants B, filters C/D/E1). **Zero** reached "PASS-ALL-10". Every one is FAIL.
The best was **A1_30** (BTC 30-day trend): 8 of 10 checks, total +1550 % after 0.15 %/side fees, Sharpe 1.22, max drawdown -47 % (BTC buy-and-hold: +974 %, Sharpe 0.89, drawdown -77 %).
It failed the two checks that count how many ideas were tried:
- **DSR 0.74** (needs 0.95; N = 101 trials counted so far),
- **PBO 0.53** (needs below 0.50; this is one number for the whole group of 29 series).

A1_30 did pass the other checks that look at timing skill: Sharpe above the 95th percentile of 1000 random-timing runs (99.7th), 84 % of the 45 CPCV paths positive, 103 round trips.

So the honest reading is "looks good, but not distinguishable from luck given how many ideas we tried". It also made nothing in 2025 and 2026 (-2.7 %, -1.6 %).

## What the numbers say (and do not say)
- All candidates earn almost all their Sharpe in bull markets (about +2 daily Sharpe) and lose in bear markets. That is mostly crypto bull-market exposure, not a separate edge. Only A1_30 beat BTC when measured in BTC (+54 %); the others ended behind BTC (-10 % to -85 %).
- B, C, D, E1 are clearly worse than random timing on the pre-set test (random-timing percentile 17 to 59, needs 95) and lose money in the lockbox window (B and C family, D1 unverified).
- A1_180, A2, A3 have only 26 to 29 round trips (needs 30): too few to say anything.
- NX baselines P1..P6 and M5..M360 were reproduced exactly (15 of 15), so the machinery agrees with the earlier NX run.
- Cost sensitivity: A1_30 stays positive at 0.30 % per side (+1110 %); the fee is not what kills it.

## Honest limits (UNVERIFIED / caveats)
- Lockbox window is 2017-08..2019-12 (older data kept aside). This data was opened before by the earlier NX stage, so it is **not pristine**; treat check 10 as weak evidence.
- In that window the "BTC buy-and-hold" benchmark printed 0.0 % (Sharpe 0), which is clearly wrong (the 50/50 benchmark printed +50 %). It does not enter any of the 10 checks, but the benchmark line for the lockbox is **unreliable** and should not be quoted. Cause not yet found.
- D1 (funding carry) could not be checked in the lockbox (no funding history before 2019-12): UNVERIFIED.
- Cross-check (`CROSSCHECK_P9.md`, a check not a trial): **vectorbt is UNVERIFIED** (numba fails to load a DLL on this laptop; probably a missing system runtime, not fixed because that needs a system install). **backtrader** on rule A2 gave +594.8 % vs our +587.3 % (7.5 points apart, 30 entries vs 29): flagged; cause NOT found (a guess is the final still-open position or warm-up handling, unproven), so the engine is not fully confirmed by an independent engine. **QuantStats** Sharpe and max drawdown match our engine for the six candidates checked (for example A1_30 1.22 and -47.0 %). Freqtrade, Lean and Qlib were not run.
- Trial counter is now 101 (it counted these 14 once; re-running the same stage adds no trials).

## Owner decision rule
- Nothing is promoted. MAIN_WALLET is unchanged; no strategy from P9 goes to any wallet.
- The only forward test that is running stays as it is: S-A-vt, until 2027-02-15 (fixed config, paper). The decision rule already on record (P9 pre-registration section 7): if no candidate passes all 10 checks by 2027-02-15, change the approach. As of today 20 candidates were tested (NX 6 + P9 14) and 0 passed.
- If someone wants to continue the A1_30 idea: it must be pre-registered again as a new trial (the bar rises with N), tested on genuinely new data, and judged by the same 10 checks. `NEXT_IDEAS.md` lists what is left.
