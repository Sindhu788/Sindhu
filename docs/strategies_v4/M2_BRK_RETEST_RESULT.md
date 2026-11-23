# M2 concept BRK_RETEST: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)

**Label (R3): NO EDGE DEMONSTRATED**

Register id v4:M2-BRK_RETEST:0 | config 0740c4897d33b000 | code 3a91cef3440adcc6e0947bacf106b0bebd0ad150 | prereg 2fba916

| OOS 2026-03-02..2026-07-01 | Concept (10 % per trade) | BTC buy-and-hold |
|---|---|---|
| Net return | -6.30 % | -11.81 % |
| Max drawdown | -7.19 % | -29.36 % |

- OOS trades 236, PF 0.71, win rate 35.2 %, trades/day 1.952, exits {'stop': 144, 'target': 72, 'time': 20, 'end': 0}
- In-sample (2025-11-01 .. OOS start): trades 162, PF 0.66; overfit False
- Random entry (1000 runs): percentile PF 84.6, return 66.4
- Monte Carlo: risk of ruin 0.00 %, 95 % worst drawdown 8.52 %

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
Hinglish: concept BRK_RETEST ka nateeja **NO EDGE DEMONSTRATED**. Sirf shadow/research; live me kuch on nahi.

