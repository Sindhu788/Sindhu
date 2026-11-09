# M2 chart concepts summary (bias 4h, setup 1h, entry 15m; dev window 2025-11-01..2026-07-08; lockbox NOT opened)

**No concept is ROBUST.** ROBUST needs the lockbox, which was not opened.

| Concept | Label | OOS trades | OOS PF | OOS return % | OOS max DD % | BTC % | BTC DD % | Random pct (PF/ret) | Failed checks |
|---|---|---|---|---|---|---|---|---|---|
| BOS | **NO EDGE DEMONSTRATED** | 177 | 0.64 | -6.8 | -9.11 | -11.81 | -29.36 | 71.9/30.6 | OOS net return > 0; beats random entry (> 95th pct PF and return); FDR pass; lockbox passed |
| CHOCH | **PROMISING BUT FRAGILE** | 117 | 1.12 | 1.0 | -1.86 | -11.81 | -29.36 | 98.9/99.0 | FDR pass; lockbox passed |
| SR_BOUNCE | **NO EDGE DEMONSTRATED** | 1023 | 0.62 | -31.55 | -32.78 | -11.81 | -29.36 | 76.6/29.9 | OOS net return > 0; beats BTC buy-and-hold (higher return AND smaller drawdown); beats random entry (> 95th pct PF and return); FDR pass; lockbox passed |
| SWEEP | **NO EDGE DEMONSTRATED** | 331 | 0.61 | -12.0 | -12.62 | -11.81 | -29.36 | 62.1/39.2 | OOS net return > 0; beats BTC buy-and-hold (higher return AND smaller drawdown); beats random entry (> 95th pct PF and return); FDR pass; lockbox passed |
| OB | **NO EDGE DEMONSTRATED** | 267 | 0.66 | -8.91 | -9.59 | -11.81 | -29.36 | 67.7/46.4 | OOS net return > 0; beats random entry (> 95th pct PF and return); FDR pass; lockbox passed |
| FVG | **NO EDGE DEMONSTRATED** | 441 | 0.59 | -17.31 | -18.77 | -11.81 | -29.36 | 41.8/15.5 | OOS net return > 0; beats BTC buy-and-hold (higher return AND smaller drawdown); beats random entry (> 95th pct PF and return); FDR pass; lockbox passed |
| BRK_RETEST | **NO EDGE DEMONSTRATED** | 236 | 0.71 | -6.3 | -7.19 | -11.81 | -29.36 | 84.6/66.4 | OOS net return > 0; beats random entry (> 95th pct PF and return); FDR pass; lockbox passed |
| DBL_BOTTOM | **NO EDGE DEMONSTRATED** | 158 | 0.52 | -7.33 | -7.51 | -11.81 | -29.36 | 43.3/19.7 | OOS net return > 0; beats random entry (> 95th pct PF and return); FDR pass; lockbox passed |
| RANGE_BRK | **NO EDGE DEMONSTRATED** | 57 | 0.63 | -2.3 | -3.83 | -11.81 | -29.36 | 63.0/42.5 | OOS net return > 0; beats random entry (> 95th pct PF and return); FDR pass; >= 100 OOS trades; lockbox passed |
| TRIANGLE | **NO EDGE DEMONSTRATED** | 138 | 0.78 | -2.78 | -4.02 | -11.81 | -29.36 | 84.6/77.4 | OOS net return > 0; beats random entry (> 95th pct PF and return); lockbox passed |

SHADOW ONLY: the detectors (research/concepts_v4/detectors.py, detect_all) are pure functions; nothing is wired into the engine and no trade is opened.
Only ~8 months of intraday data exist (2025-11-01 ..), so OOS is the two walk-forward test windows (Mar..Jun 2026): small samples.

## Hinglish

Chart concepts (BOS, CHoCH, support/resistance, sweep, order block, FVG, breakout-retest, double bottom, range breakout, triangle) ko pehle register karke purane data par test kiya. Lockbox nahi khola, isliye koi bhi ROBUST nahi. Yeh sab sirf shadow/research hai - koi trade nahi khulta.

