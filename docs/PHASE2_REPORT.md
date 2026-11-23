# PHASE 2 REPORT: What-If engine, exit-rule library, What-If page

Branch `grand/phase2`. PAPER ONLY. MAIN_WALLET behaviour is unchanged (the what-if engine is a pure replay and every new behaviour flag defaults OFF).

## What was built
| Item | Where | Status |
|---|---|---|
| Pure what-if engine (no wallet writes, deterministic, stop-first inside a candle) | `research/g2/whatif.py` | VERIFIED: 14 unit tests (`tests/test_g2_whatif.py`) |
| Exit rules: (a) min net RR 2.0 + min target, (b) partial TP 50 % at +1R then breakeven, (c) stop to entry at +1R, (d) ATR trail, (e) time stop, (f) cooldown | `research/g2/whatif.py` | VERIFIED by tests: partial-TP arithmetic with fees, breakeven, trailing, no look-ahead, stop-first ordering, determinism |
| `what_if_runs` table (additive, `CREATE TABLE IF NOT EXISTS`) and API `/api/v5/whatif/*` | `sindhu_web/api/whatif_v5.py` | VERIFIED: 7 API tests (`tests/test_g2_whatif_api.py`): login required, guest 403, run saved, deterministic, ranges checked, wallet tables untouched |
| Owner-only "What-If" page with Hinglish explain tooltips | `sindhu_web/static/js/v2/pages_whatif.js` (Advanced menu) | code complete; live click-through see Phase 3 verification list |
| Exit profiles for LAB wallets (default `none`; MAIN may only use `none`) | `paper_trading/exit_profiles.py` | profile choice is stored; applying a profile to live LAB positions is NOT implemented (NOT VERIFIED / not built). The UI says so. |

## Experiment (frozen before the lockbox)
Dataset: the 1,090 trades of ST-PB4H (645) and ST-BR4H (445) from their frozen variant-B configs, 4h candles, each trade with a 30-candle path: 396 design trades, 694 lockbox trades (`docs/backtests/whatif_trades.json.gz`). Fees 0.15 % per side (0.1 % + 0.05 % slippage).

Design period, one rule at a time (PF = profit factor after costs; exp = expectancy in R):
| Rule | PF | exp R | note |
|---|---|---|---|
| Baseline | 0.859 | -0.091 | win 32.6 %, 251 stopped, max DD 49.8 R |
| partial 50 % at +1R | 0.760 | -0.121 | |
| breakeven at +1R | 0.742 | -0.137 | saves 53 of 251 stopped trades, cuts 40 winners/timeouts |
| ATR trail | 0.778 | -0.134 | |
| time stop 6 bars | 0.801 | -0.120 | |
| cooldown 6 bars | 0.879 | -0.078 | 382 trades kept |
| min RR 2.0 / min target | 0.859 | -0.091 | no change (the entries already satisfy it) |

Best combination by the frozen selection rule (keep at least 60 % of trades, then highest design expectancy): **cooldown 6 bars alone** (config `docs/backtests/frozen/g2_exit_e4b12b7f0a9df5f4.json`). A first design look under engine v1 is kept as a record (`g2_exit_6e464368c3d024e9.json`); v2 fixed a same-candle ordering pessimism and was re-frozen before any lockbox look.

**The earlier "57/291 vs 83/455" stop-to-entry claim is replaced by the measured number: 53 trades saved out of 251 stopped, 40 winners/timeouts cut (design period).**

Strict worst-case same-candle ordering is far worse (breakeven PF 0.428): a rule that "saves" trades on paper depends heavily on the unknowable order inside a candle.

## Lockbox (opened ONCE, register id `g2exit:e4b12b7f...`)
| | trades | PF | expectancy R |
|---|---|---|---|
| Baseline | 694 | 0.919 | -0.051 |
| Cooldown 6 | 667 | 0.905 | -0.061 |

Verdict: **NOT_BETTER**. No exit rule improved the strategies out of sample, and both baselines are below PF 1.0 after costs. So **nothing is recommended for a LAB wallet from this study**, and nothing is proposed for MAIN.

## Honest limits
- Only two strategies, one year of data, 4h candles: the result says "these rules do not rescue ST-PB4H / ST-BR4H", not "exit rules never help".
- Look at the lockbox period in the What-If page is labelled EXPLORATORY and changes no verdict.
