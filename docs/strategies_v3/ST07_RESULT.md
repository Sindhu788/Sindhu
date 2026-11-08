# ST07 result (development window 2025-11-01..2026-07-08; fee 0.1% + slippage 0.05% per side)

**V3 class: FAILED** | FDR pass: False | chosen params: `{'rsi_band': (30.0, 45.0), 'target_r': 2.0}`

- trades (chosen): 391  profit factor: 0.41  random-entry percentile (PF): 62.50
- walk-forward OOS PF: 0.35  overfit: False
- compare: `{"strategy": {"n": 391, "profit_factor": 0.41354678009538987, "total_return": -1.1827646262880394, "compounded_return": -0.6987152981965246, "win_rate": 0.31202046035805625, "mean_return": -0.003024973468767364}, "buy_and_hold": {"total_return": -0.3923605667708102, "max_drawdown": 0.532999073079767, "symbols": ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "ZECUSDT", "BNBUSDT", "DOGEUSDT", "SUIUSDT", "TRXUSDT", "ASTERUSDT"], "n_bars": 358560, "rebalance": null, "n_rebalances": 0, "rebalance_cost": 0.0, "cost_per_side": 0.0015}, "random_entry": {"n_runs": 1000, "seed": 7, "n_trades": 391, "strat`

## Hinglish
Development window me koi saabit edge nahi mila. (class FAILED, out-of-sample PF 0.35). Yeh sirf purane data par test hai; asli faisla forward test ke baad.

NOT a promotion. Lockbox untouched. Class = FDR + V1/V2 rules, not the legacy validator.
