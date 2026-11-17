# SINDHU SCHOOL FINAL REPORT (2026-11-17)

Paper trading only. Branch `school/main`. Nothing here touches MAIN_WALLET; every flag is OFF; guests get 403 on every School route (VERIFIED by tests).

## Built per phase
S1 concept engine (regime, S/R, sweep, order block, FVG, candles; no look-ahead; 29 tests) | S2 chart workbench (lightweight-charts 4.2.3, 50 coins, 15m/1h/4h/1d, layers, replay, trade overlays, side panel) | S3 exams (14 frozen units, random-entry baseline, buy-and-hold, market-condition licences) | S4 teacher mode | S5 report cards, mistakes (suggestions only), monthly re-exam script | S6 practice/job gates | S7 School home + Hinglish explain everywhere.

## VERIFIED vs NOT VERIFIED
VERIFIED: 44 School tests + 50 UI/private-access tests pass; the chart renders real Binance candles locally with every layer (screenshots in `docs/design/school/`: default, sweep, order block, support/resistance, FVG); phone width has no horizontal scroll; click on an FVG box opens the side panel; scoring / random / licence / attempt / guest tests; local engine is OFF (S10).
NOT VERIFIED: FPS while panning (browser pane was hidden); teacher / cards / exams pages clicked in a browser; any School page on Render while logged in; per-layer screenshots for trend, candles and trades, and phone-width screenshots with overlays.

## Chart quality and speed (docs/SCHOOL_PERF.md)
Warm API 0.5 s (2000 candles), browser render 80-250 ms, heap about 7 MB. Cold 3.6 s: the 1.5 s goal is NOT met cold (exchange paging + detectors). Two real bottlenecks were fixed (JSON encoding, regime median; results identical).

## Concept scoreboard (lockbox 2026-08-01..11-04, UP market: BTC +28 %, buy-and-hold average +46.7 %)
| Unit | Verdict | Trades | PF | Exp R | Better than % of random |
|---|---|---|---|---|---|
| regime 1h / 4h | FAIL / FAIL | 843 / 392 | 0.94 / 0.46 | -0.03 / -0.39 | 90.5 / 0 |
| sr 1h / 4h | FAIL / FAIL | 12843 / 5585 | 0.84 / 0.93 | -0.10 / -0.05 | 12 / 100 |
| sweep 1h / 4h | FAIL / FAIL | 1357 / 915 | 0.70 / 0.75 | -0.19 / -0.18 | 0.5 / 6.5 |
| ob 1h / 4h | FAIL / FAIL | 1523 / 789 | 0.79 / 0.78 | -0.13 / -0.14 | 11.5 / 8.8 |
| fvg 1h / 4h | FAIL / FAIL | 1834 / 1018 | 0.92 / 0.81 | -0.05 / -0.12 | 92 / 7 |
| candle 1h / 4h | FAIL / FAIL | 8913 / 6352 | 0.84 / 0.78 | -0.10 / -0.15 | 44.5 / 0.8 |
| combo 1h / 4h (LAB experiment) | FAIL / FAIL | 11024 / 6262 | 0.87 / 0.82 | -0.08 / -0.12 | 96.8 / 13.8 |

PASS 0 | FAIL 14 | INCONCLUSIVE 0. Per market condition (uptrend / downtrend / sideways): no unit passed in any condition, so zero licences. sr 4h beat 100 % of random entries yet still lost money (random entries with the same stops also lose after 0.3 % round-trip costs). Correct "Wait" answers: about 70-74 %. The mistake-tag suggestions (no regime support, counter-trend, tight stop) do not make any unit profitable in the design period.

## Does any concept deserve a LAB wallet?
No. None passed the lockbox, so the API refuses practice and LAB attachment (tested).

## Local engine (S10)
No local SINDHU engine, uvicorn scan, Windows scheduled task named SINDHU, or process connected to Postgres (ports 5432/6543) was found. The only SINDHU-looking Python was my own isolated School test server (own data dir, no database URL), stopped at the end.

## Owner next steps
1. Log in to the Cloud site and click Advanced > School, Chart, Exams, Teacher, Report cards once (I cannot log in).
2. Use Teacher mode for 10 charts at a time; marks only flag concepts for review.
3. After 30+ new days of candles: `python -m school.reexam` (docs/SCHOOL_REEXAM.md).
