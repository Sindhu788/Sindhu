# M2 concept SWEEP: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)

**Label (R3): NO EDGE DEMONSTRATED**

Register id v4:M2-SWEEP:0 | config e94761b7e86c2ce1 | code 3a91cef3440adcc6e0947bacf106b0bebd0ad150 | prereg 2fba916

| OOS 2026-03-02..2026-07-01 | Concept (10 % per trade) | BTC buy-and-hold |
|---|---|---|
| Net return | -12.00 % | -11.81 % |
| Max drawdown | -12.62 % | -29.36 % |

- OOS trades 331, PF 0.61, win rate 37.5 %, trades/day 2.737, exits {'stop': 185, 'target': 93, 'time': 53, 'end': 0}
- In-sample (2025-11-01 .. OOS start): trades 251, PF 0.46; overfit False
- Random entry (1000 runs): percentile PF 62.1, return 39.2
- Monte Carlo: risk of ruin 0.00 %, 95 % worst drawdown 13.53 %

| Check | Pass |
|---|---|
| OOS net return > 0 | no |
| not overfit (IS vs OOS PF) | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | no |
| beats random entry (> 95th pct PF and return) | no |
| FDR pass | no |
| >= 100 OOS trades | yes |
| lockbox passed | no |

Entry on 15m, not 1m/5m (1m/5m too heavy on the laptop). SHADOW ONLY: no engine wiring, no trades opened.
Hinglish: concept SWEEP ka nateeja **NO EDGE DEMONSTRATED**. Sirf shadow/research; live me kuch on nahi.

