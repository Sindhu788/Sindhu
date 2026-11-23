# Backtest rules (permanent, Prompt 4)
Code: `research/p4/framework.py` (+ `research/p4/run_p4.py`). Tests: `tests/test_p4_framework.py`. Config keys (stricter-only): `bt_min_lockbox_trades` (50),
`bt_lockbox_max_attempts` (2), `bt_required_before_leaving_shadow` (1) in `config/sindhu_v4.json`.

**Standard path:** every new strategy or concept goes through `framework.run()` before it may leave shadow mode. `framework.can_leave_shadow(id)` is true only
when its latest lockbox opening is PASS; even then MAIN_WALLET additionally needs the forward test and the Prompt 1 gates (F1-F8) which are never bypassed.

1. **Freeze first.** `freeze(config)` writes `docs/backtests/frozen/<id>_<hash>.json` (config hash, data version, code commit, UTC time) BEFORE any run.
   `run()` refuses without it, and refuses if the raw data changed since the freeze. No parameter change after seeing results: a changed config has a new hash.
2. **Split.** Local 1m history (D:/sindhu_data, read-only): first ~9 months = DESIGN (grid points compared, one chosen by the frozen rule),
   last ~3 months = LOCKBOX. Design trades that would run into the lockbox are purged.
3. **Lockbox once.** Opened once per (strategy, config hash). Same hash again = refused. Changed hash = a logged new attempt, maximum 2 per strategy.
   Register: `docs/backtests/LOCKBOX_REGISTER.json` (strategy, config hash, date, params, verdict).
4. **Mechanics.** Closed candles only (1m -> 4h/1d; partial bars dropped), entry at the NEXT candle open, UTC everywhere, fee 0.10 % + slippage 0.05 % per side,
   levels with net RR 2.0 after costs.
5. **Benchmarks every run:** random entry with the same stop/target distances (300 seeds), BTC buy-and-hold, equal-weight buy-and-hold of the tested coins.
6. **Market regime** of every period (BTC up / down / sideways, % of days above its 200-day average) is printed next to the result so a falling market is
   not mistaken for skill.
7. **Metrics:** trades, win %, profit factor after costs, expectancy in R, max drawdown, average realised RR, per-coin and per-month split.
8. **Verdict (frozen in the config):** INCONCLUSIVE if lockbox trades < 50. Else PASS only if PF >= 1.2 AND expectancy > 0 R AND the strategy beats >= 90 % of random-entry runs. Otherwise FAIL.
   FAIL or INCONCLUSIVE stays in shadow. A PASS still needs a forward test before MAIN_WALLET.

Limits: max drawdown / net return compound each trade at its own 1 % risk fraction in exit order and ignore overlap between coins and the wallet's open-risk
limits, so treat them as a rough size of the pain; judge by profit factor, expectancy R and the benchmarks. Universe = the 49 downloaded coins (survivorship: coins that
were listed and downloaded today).
