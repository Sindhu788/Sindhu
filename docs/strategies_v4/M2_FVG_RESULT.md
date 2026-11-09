# M2 concept FVG: result (bias 4h, setup 1h, entry 15m; development window; lockbox NOT opened; SHADOW ONLY)

**Label (R3): NO EDGE DEMONSTRATED**

Register id v4:M2-FVG:0 | config ad96afd574739e21 | code 3a91cef3440adcc6e0947bacf106b0bebd0ad150 | prereg 2fba916

| OOS 2026-03-02..2026-07-01 | Concept (10 % per trade) | BTC buy-and-hold |
|---|---|---|
| Net return | -17.31 % | -11.81 % |
| Max drawdown | -18.77 % | -29.36 % |

- OOS trades 441, PF 0.59, win rate 35.8 %, trades/day 3.647, exits {'stop': 258, 'target': 119, 'time': 64, 'end': 0}
- In-sample (2025-11-01 .. OOS start): trades 327, PF 0.64; overfit False
- Random entry (1000 runs): percentile PF 41.8, return 15.5
- Monte Carlo: risk of ruin 0.00 %, 95 % worst drawdown 18.91 %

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
Hinglish: concept FVG ka nateeja **NO EDGE DEMONSTRATED**. Sirf shadow/research; live me kuch on nahi.

