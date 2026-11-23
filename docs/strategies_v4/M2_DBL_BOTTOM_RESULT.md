# M2 concept DBL_BOTTOM: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)

**Label (R3): NO EDGE DEMONSTRATED**

Register id v4:M2-DBL_BOTTOM:0 | config 815029e99f201d08 | code 3a91cef3440adcc6e0947bacf106b0bebd0ad150 | prereg 2fba916

| OOS 2026-03-02..2026-07-01 | Concept (10 % per trade) | BTC buy-and-hold |
|---|---|---|
| Net return | -7.33 % | -11.81 % |
| Max drawdown | -7.51 % | -29.36 % |

- OOS trades 158, PF 0.52, win rate 31.0 %, trades/day 1.307, exits {'stop': 100, 'target': 40, 'time': 18, 'end': 0}
- In-sample (2025-11-01 .. OOS start): trades 108, PF 0.71; overfit False
- Random entry (1000 runs): percentile PF 43.3, return 19.7
- Monte Carlo: risk of ruin 0.00 %, 95 % worst drawdown 8.45 %

| Check | Pass |
|---|---|
| OOS net return > 0 | no |
| not overfit (IS vs OOS PF) | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | yes |
| beats random entry (> 95th pct PF and return) | no |
| FDR pass | no |
| >= 100 OOS trades | yes |
| lockbox passed | no |

Entry on 15m, not 1m/5m (1m/5m too heavy on the laptop). SHADOW ONLY: no engine wiring, no trades opened.
Hinglish: concept DBL_BOTTOM ka nateeja **NO EDGE DEMONSTRATED**. Sirf shadow/research; live me kuch on nahi.

