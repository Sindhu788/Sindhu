# ST-PB4H and ST-BR4H result (4h, net RR 2.0 after costs; dev window; lockbox NOT opened; SHADOW ONLY)

## ST-PB4H

OOS 2026-03-06..2026-07-01. BTC buy-and-hold OOS: -17.77 % (max DD -29.25 %). walk-forward: 2 windows, OOS trades 0, IS PF None, OOS PF None
prereg d8434ae | code 6d9ecb8d66 | run 2026-11-16 16:23 UTC

| # | Params | Class | IS trades / PF | OOS trades | OOS win % | OOS PF | OOS avg R | OOS return % | OOS max DD % | Random pct (PF/ret) | Win >= 45 % | Full-window trades / win % / PF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (headline) | {'rsi_lo': 40, 'rsi_hi': 55, 'dist': 0.5} | **TOO EARLY** | 0 / - | 0 | - | - | - | 0.00 | 0.00 | -/- | no | 0 / - / - |
| 1 | {'rsi_lo': 40, 'rsi_hi': 55, 'dist': 0.75} | **TOO EARLY** | 0 / - | 0 | - | - | - | 0.00 | 0.00 | -/- | no | 0 / - / - |
| 2 | {'rsi_lo': 35, 'rsi_hi': 50, 'dist': 0.5} | **TOO EARLY** | 0 / - | 0 | - | - | - | 0.00 | 0.00 | -/- | no | 0 / - / - |
| 3 | {'rsi_lo': 35, 'rsi_hi': 50, 'dist': 0.75} | **TOO EARLY** | 0 / - | 0 | - | - | - | 0.00 | 0.00 | -/- | no | 0 / - / - |

## ST-BR4H

OOS 2026-03-06..2026-07-01. BTC buy-and-hold OOS: -17.77 % (max DD -29.25 %). walk-forward: 2 windows, OOS trades 0, IS PF None, OOS PF None
prereg d8434ae | code 6d9ecb8d66 | run 2026-11-16 16:23 UTC

| # | Params | Class | IS trades / PF | OOS trades | OOS win % | OOS PF | OOS avg R | OOS return % | OOS max DD % | Random pct (PF/ret) | Win >= 45 % | Full-window trades / win % / PF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 (headline) | {'lookback': 20, 'window': 6} | **TOO EARLY** | 0 / - | 0 | - | - | - | 0.00 | 0.00 | -/- | no | 0 / - / - |
| 1 | {'lookback': 20, 'window': 10} | **TOO EARLY** | 0 / - | 0 | - | - | - | 0.00 | 0.00 | -/- | no | 0 / - / - |
| 2 | {'lookback': 30, 'window': 6} | **TOO EARLY** | 0 / - | 0 | - | - | - | 0.00 | 0.00 | -/- | no | 0 / - / - |
| 3 | {'lookback': 30, 'window': 10} | **TOO EARLY** | 0 / - | 0 | - | - | - | 0.00 | 0.00 | -/- | no | 0 / - / - |

Returns use 1 % risk per trade (position capped at 25 % of equity). Only ~8 months of 4h data exist, so every sample here is small.
Both strategies stay SHADOW only; wallet eligibility is decided only by the existing validation-class gate (F1).

## Honest verdict (2026-11-16)
- **Both strategies: 0 trades, class TOO EARLY. The owner's goal (win rate >= 45 % at net RR 2.0) is NOT demonstrated; it could not even be measured.**
- Why: in the whole stored 4h window (2025-12-21 .. 2026-07-07, 199 days) BTC's daily close was below its 200-day average on **every** day (last day: BTC 63,364 vs average 74,528). The pre-registered BTC regime rule (the backtest part of gate F2) therefore blocks every long. The rules were not changed after seeing this.
- Diagnostic counts only (no P&L was computed or looked at without the gate, so no unregistered test was run): raw signals existed (ST-PB4H 78-112 per coin, ST-BR4H 19-36 per coin); with the daily bias alone (no BTC rule) 41 PB / 33 BR trades would have been allowed, mostly on ZEC, NEAR and TRX.
- What this means: these two rules can only be judged on forward shadow data once BTC is back above its 200-day average, or on older 4h history if it is ever added to the dataset (owner item). Until then they are unproven, not good and not bad.
- First run crashed before any result (helper needed a 2-D array); fixed in the runner only, rules untouched.
