# X1 exits summary (master plan V4; development window 2019-01-01..2026-07-07; lockbox NOT opened)

Run 2026-11-09 07:24 UTC | code 32e68fe9d13d725f43c156acf504282807261c9d | prereg 5df745e | data 47d7150b0da72ecb

**No exit variant is ROBUST** (ROBUST needs the lockbox, not opened).

Base results for comparison (R1, same OOS): R1-DON +5638 %, max DD -65.8 %, Sharpe 1.41; R1-TSM-F +5428 %, max DD -43.5 %, Sharpe 1.58; BTC buy-and-hold +118 %, -76.6 %.

| Family | Label | OOS return % | OOS max DD % | OOS Sharpe | OOS trades | Trades/day | Fee share % | Random pct (PF/ret) | MC ruin % | MC 95% DD % | Failed checks |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X1-DON-TRAIL | **PROMISING BUT FRAGILE** | 5336.42 | -39.6 | 1.685 | 308 | 0.1529 | 1.8 | 100.0/100.0 | 0.00 | 22.50 | lockbox passed |
| X1-DON-TIME | **PROMISING BUT FRAGILE** | 4718.97 | -65.9 | 1.385 | 254 | 0.1261 | 1.6 | 99.7/99.8 | 0.00 | 30.38 | lockbox passed |
| X1-DON-PTP | **PROMISING BUT FRAGILE** | 1915.54 | -40.47 | 1.464 | 311 | 0.1544 | 2.0 | 99.9/99.9 | 0.00 | 20.65 | lockbox passed |
| X1-TSMF-TRAIL | **PROMISING BUT FRAGILE** | 1830.94 | -38.36 | 1.505 | 853 | 0.4235 | 3.9 | 100.0/100.0 | 0.00 | 18.97 | lockbox passed |
| X1-TSMF-TIME | **PROMISING BUT FRAGILE** | 4084.28 | -43.45 | 1.502 | 788 | 0.3913 | 3.6 | 100.0/100.0 | 0.00 | 19.64 | lockbox passed |
| X1-TSMF-PTP | **PROMISING BUT FRAGILE** | 1815.39 | -47.96 | 1.403 | 897 | 0.4454 | 4.0 | 100.0/100.0 | 0.00 | 18.05 | lockbox passed |

Register: 239 tests, 219 with a p-value, 146 pass BH q = 0.05 over all of them.
Same limitations as R1 (survivorship-biased 20-coin universe, trade-level random entry ignores size).

## Hinglish

Exit ke teen tareeke (ATR trailing stop, time stop, 50 % partial profit + break-even) DON aur TSM-F par pehle register karke test kiye. Lockbox nahi khola, isliye koi bhi ROBUST nahi ho sakta. Kuch bhi live me on nahi kiya gaya.

## Read this before the numbers

- Every X1 family fails only the lockbox check, the same as R1-TSM-F. That says the exits do not break the base rules; it does not prove an edge.
- 146 register tests "pass" FDR mainly because the random-entry null (same holding times, random timing) is easy to beat for trend rules in a
  universe of coins chosen because they survived and grew. The FDR pass is therefore weak evidence here; the lockbox and the forward/shadow test decide.
- Exits mostly cut the drawdown (DON: -66 % -> about -40 % with TRAIL or PTP) and give back return. The base pair was picked after R1 results
  were seen (data snooping, see X1_PREREG.md).
