# M2 concept CHOCH: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)

**Label (R3): PROMISING BUT FRAGILE**

Register id v4:M2-CHOCH:0 | config 0dc9a02105861f19 | code 3a91cef3440adcc6e0947bacf106b0bebd0ad150 | prereg 2fba916

| OOS 2026-03-02..2026-07-01 | Concept (10 % per trade) | BTC buy-and-hold |
|---|---|---|
| Net return | 1.00 % | -11.81 % |
| Max drawdown | -1.86 % | -29.36 % |

- OOS trades 117, PF 1.12, win rate 47.0 %, trades/day 0.968, exits {'stop': 58, 'target': 51, 'time': 8, 'end': 0}
- In-sample (2025-11-01 .. OOS start): trades 77, PF 0.55; overfit False
- Random entry (1000 runs): percentile PF 98.9, return 99.0
- Monte Carlo: risk of ruin 0.00 %, 95 % worst drawdown 2.41 %

| Check | Pass |
|---|---|
| OOS net return > 0 | yes |
| not overfit (IS vs OOS PF) | yes |
| beats BTC buy-and-hold (higher return AND smaller drawdown) | yes |
| beats random entry (> 95th pct PF and return) | yes |
| FDR pass | no |
| >= 100 OOS trades | yes |
| lockbox passed | no |

Entry on 15m, not 1m/5m (1m/5m too heavy on the laptop). SHADOW ONLY: no engine wiring, no trades opened.
Hinglish: concept CHOCH ka nateeja **PROMISING BUT FRAGILE**. Sirf shadow/research; live me kuch on nahi.

