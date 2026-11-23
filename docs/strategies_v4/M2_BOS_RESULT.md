# M2 concept BOS: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)

**Label (R3): NO EDGE DEMONSTRATED**

Register id v4:M2-BOS:0 | config d844ff974b6b1f6d | code 3a91cef3440adcc6e0947bacf106b0bebd0ad150 | prereg 2fba916

| OOS 2026-03-02..2026-07-01 | Concept (10 % per trade) | BTC buy-and-hold |
|---|---|---|
| Net return | -6.80 % | -11.81 % |
| Max drawdown | -9.11 % | -29.36 % |

- OOS trades 177, PF 0.64, win rate 32.8 %, trades/day 1.464, exits {'stop': 111, 'target': 52, 'time': 14, 'end': 0}
- In-sample (2025-11-01 .. OOS start): trades 104, PF 0.86; overfit False
- Random entry (1000 runs): percentile PF 71.9, return 30.6
- Monte Carlo: risk of ruin 0.00 %, 95 % worst drawdown 8.68 %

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
Hinglish: concept BOS ka nateeja **NO EDGE DEMONSTRATED**. Sirf shadow/research; live me kuch on nahi.

