# ST08 result (development window 2025-11-01..2026-07-08; fee 0.1% + slippage 0.05% per side)

**V3 class: FRAGILE** | FDR pass: True | chosen params: `{'target_r': 2.0, 'sessions': ('london', 'new_york')}`

- trades (chosen): 1036  profit factor: 0.52  random-entry percentile (PF): 100.00
- walk-forward OOS PF: 0.40  overfit: False
- compare: `{"strategy": {"n": 1036, "profit_factor": 0.5207159102678885, "total_return": -2.750258546109138, "compounded_return": -0.9389984071859463, "win_rate": 0.3484555984555985, "mean_return": -0.002654689716321562}, "buy_and_hold": {"total_return": -0.5122901019645985, "max_drawdown": 0.5684661340140704, "symbols": ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"], "n_bars": 23904, "rebalance": null, "n_rebalances": 0, "rebalance_cost": 0.0, "cost_per_side": 0.0015}, "random_entry": {"n_runs": 1000, "seed": 7, "n_trades": 1036, "strategy_profit_factor": 0.5207159102678885, "strategy_total_ret`

## Hinglish
Kuch signal dikha lekin sab shartein paas nahi hui - abhi bharose layak nahi. (class FRAGILE, out-of-sample PF 0.40). Yeh sirf purane data par test hai; asli faisla forward test ke baad.

NOT a promotion. Lockbox untouched. Class = FDR + V1/V2 rules, not the legacy validator.
