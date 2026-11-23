# M2 concept RANGE_BRK: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)

**Label (R3): NO EDGE DEMONSTRATED**

Register id v4:M2-RANGE_BRK:0 | config 8c5e014c9cbfca50 | code 3a91cef3440adcc6e0947bacf106b0bebd0ad150 | prereg 2fba916

| OOS 2026-03-02..2026-07-01 | Concept (10 % per trade) | BTC buy-and-hold |
|---|---|---|
| Net return | -2.30 % | -11.81 % |
| Max drawdown | -3.83 % | -29.36 % |

- OOS trades 57, PF 0.63, win rate 33.3 %, trades/day 0.471, exits {'stop': 34, 'target': 18, 'time': 5, 'end': 0}
- In-sample (2025-11-01 .. OOS start): trades 35, PF 0.58; overfit False
- Random entry (1000 runs): percentile PF 63.0, return 42.5
- Monte Carlo: risk of ruin 0.00 %, 95 % worst drawdown 3.66 %

| Check | Pass |
|---|---|
| OOS net return > 0 | no |
| not overfit (IS vs OOS PF) | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | yes |
| beats random entry (> 95th pct PF and return) | no |
| FDR pass | no |
| >= 100 OOS trades | no |
| lockbox passed | no |

Entry on 15m, not 1m/5m (1m/5m too heavy on the laptop). SHADOW ONLY: no engine wiring, no trades opened.
Hinglish: concept RANGE_BRK ka nateeja **NO EDGE DEMONSTRATED**. Sirf shadow/research; live me kuch on nahi.

