# M2 concept SR_BOUNCE: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)

**Label (R3): NO EDGE DEMONSTRATED**

Register id v4:M2-SR_BOUNCE:0 | config 453184b9bf3a781b | code 3a91cef3440adcc6e0947bacf106b0bebd0ad150 | prereg 2fba916

| OOS 2026-03-02..2026-07-01 | Concept (10 % per trade) | BTC buy-and-hold |
|---|---|---|
| Net return | -31.55 % | -11.81 % |
| Max drawdown | -32.78 % | -29.36 % |

- OOS trades 1023, PF 0.62, win rate 36.8 %, trades/day 8.460, exits {'stop': 587, 'target': 292, 'time': 144, 'end': 0}
- In-sample (2025-11-01 .. OOS start): trades 735, PF 0.55; overfit False
- Random entry (1000 runs): percentile PF 76.6, return 29.9
- Monte Carlo: risk of ruin 0.00 %, 95 % worst drawdown 32.95 %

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
Hinglish: concept SR_BOUNCE ka nateeja **NO EDGE DEMONSTRATED**. Sirf shadow/research; live me kuch on nahi.

