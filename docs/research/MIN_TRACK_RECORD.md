# Minimum track record (N4.6)

Question: how long must a paper/forward record be before an annual Sharpe ratio can be told apart from zero? Plain approximation: years needed = (z / SR)^2, z = 1.645 (95 % one-sided), returns treated as independent and roughly normal. **Fat tails, autocorrelation and the number of ideas tried all make the real number longer**, so these are minimums, not promises. Standard statistics; the arithmetic is mine, the method is not new. Paper only.

| true annual Sharpe | years of record (95 %) | years (99 %, z = 2.326) |
|---|---|---|
| 0.25 | 43 | 87 |
| 0.50 | 10.8 | 21.6 |
| 0.75 | 4.8 | 9.6 |
| 1.00 | 2.7 | 5.4 |
| 1.50 | 1.2 | 2.4 |
| 2.00 | 0.7 | 1.4 |

What this means for SINDHU:
* The S-A-vt tracker runs to 2027-02-15 (90 days). That is about 0.25 year. It can only check execution and cost realism (are fills, fees and slippage like the model?). It cannot prove an edge: even Sharpe 2 would need about 0.7 year.
* The pre-registered backtest results (docs/research/NX_RESULTS.md) have the best Sharpe 0.97 (P4), so a real Sharpe near 1 would need about 2.7 years of clean forward data, and a number near 0.6 to 0.7 (most variants) would need 5 to 7 years.
* So the owner's deadline date (OWNER_TODO) is the date when the verdict is read, not when the edge is "proven". Suggested 2027-08-15.
