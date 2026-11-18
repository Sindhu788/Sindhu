# S-A-vt specification (paper only; frozen config P12-SA-vt, hash f32140099158c1b3)
## Rules (plain language)
1. Universe: BTCUSDT and ETHUSDT spot, 50% capital slot each.
2. Every UTC day, after the 00:00 close, for each coin: signal = ON if (close / close 60 days ago - 1) > 0 AND close > 200-day simple average of closes; else OFF (that slot stays cash).
3. Vol estimate: standard deviation of the last 30 daily returns of the portfolio (using the previous day's weights), annualised x sqrt(365). Scale = min(1, 0.40 / vol). The scale is refreshed on Sunday's close and held all week.
4. Target weight per coin = 0.5 x signal x scale (so at most 50% per coin, at most 100% total, rest cash; no leverage, no shorting).
5. Execution: orders at the next day's open (Monday for the weekly refresh). Rebalance when a signal flips or on Sunday's refresh.
6. Costs assumed: 0.10% fee + 0.05% slippage per side. Cash earns 0.
## Practical rules for a small account (tracker uses these)
- Binance BTCUSDT/ETHUSDT: minimum order $5 (NOTIONAL), lot step 0.00001 BTC / 0.0001 ETH (VERIFIED against exchangeInfo on 2026-11-18).
- Rebalance band: weekly vol-scale changes smaller than 5% of equity are skipped; exits to zero and fresh entries are never skipped (D4: band 5% gave CAGR 38.7% vs 37.5% unbanded, so it did not hurt).
- Turnover about 10 x equity per year (sum of absolute weight changes); cost drag about 1.5% of equity per year: about $0.13 per month on $100, $1.25 on $1,000, $3.1 on $2,500 (arithmetic from the measured drag).
- $100 account: max $50 per coin, orders of $5-50, all above the minimum; a 5% band is $5. Works, but dollar results are tiny. $1,000 and $2,500: no practical problem.
## Known failure scenarios
- Long sideways chop: repeated whipsaw entries and exits, many small losses plus costs.
- Sudden gaps (exchange news, flash crash) between the daily decision and the next open: the stop is the daily signal, there is no intraday stop.
- Exchange outage or API failure on the rebalance day: the position stays as it was until the next successful run.
- Fast V-shaped recoveries: the 200-day filter re-enters late; in bull years it earned less than BTC buy-and-hold in a typical 12-month window.
- Regime change in costs, fee tiers or spreads; both coins are survivors (survivorship), and only 2 coins diversify very little.
