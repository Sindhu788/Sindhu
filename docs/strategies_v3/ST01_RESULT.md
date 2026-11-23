# ST01 result (development window 2025-11-01..2026-07-08; fee 0.1% + slippage 0.05% per side)

**V3 class: INSUFFICIENT_DATA** | FDR pass: False | chosen params: `{'L': 150, 'buffer': 0.0}`

- trades (chosen): 3  profit factor: 0.00  random-entry percentile (PF): -
- walk-forward OOS PF: 0.00  overfit: False
- compare: `{"strategy": {"n": 3, "profit_factor": 0.0, "total_return": -0.07089453939909629, "compounded_return": -0.06926331960268128, "win_rate": 0.0, "mean_return": -0.023631513133032096}, "buy_and_hold": {"total_return": -0.48513862859110657, "max_drawdown": 0.5337686105757637, "symbols": ["BTCUSDT", "ETHUSDT"], "n_bars": 249, "rebalance": null, "n_rebalances": 0, "rebalance_cost": 0.0, "cost_per_side": 0.0015}, "random_entry": null, "beats_buy_and_hold": null, "beats_random": null, "verdict": "INSUFFICIENT_DATA", "reason": "3 trades < 100 required for a verdict"}`

## Hinglish
Itne trades nahi bane ki koi nateeja nikale. (class INSUFFICIENT_DATA, out-of-sample PF 0.00). Yeh sirf purane data par test hai; asli faisla forward test ke baad.

NOT a promotion. Lockbox untouched. Class = FDR + V1/V2 rules, not the legacy validator.
