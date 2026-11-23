# SINDHU MASTER PLAN V3 — PART 2 OF 3
## Strategies, Validation, Risk, Learning

**Read Part 1 first** (rules, resume protocol, state, registry). Every rule there applies here. This part covers steps 20 to 44 of the master index: research and pre-registration (ST0), the ten new strategies (ST1–ST10), library pruning (ST11), validation (V1–V4), risk (R1–R3 and X-points), and the learning loop (L1, L2, X10, X11, X16, X20).

---

## 9. PART ST — NEW STRATEGIES

### 9.0 Why this part is dangerous, and how it is made safe

Adding strategies is the easiest way to fool yourself. SINDHU already ran 44 tests under a false-discovery-rate correction and most failed. Every new strategy, every extra parameter value and every extra coin universe is another test. If ten new strategies are each tried with ten parameter sets, that is a hundred new tests, and by pure luck several will look good. The tools that stop this are:

1. **Pre-registration:** the rules, parameters, universe, timeframes, cost model and the exact pass criteria are written and committed **before** any result is seen. After results, the rules are not edited to rescue a bad result.
2. **Small, declared parameter grids:** at most 3 to 6 combinations per strategy, listed in advance. Count every combination as a test.
3. **Multiple-testing accounting (V3):** all tests, old and new, are counted when the project's false-discovery-rate correction runs.
4. **Lockbox (X13):** the most recent slice of data is never used for design or selection. Each surviving strategy is evaluated on it exactly once.
5. **Benchmarks (V1):** a strategy that does not beat buy-and-hold and random entries after costs has no edge worth the complexity, even if it is profitable.
6. **No gate weakening** (Part 1, Rule 2.1.2).

**Expect most of these to fail.** If zero of ten pass, that is a normal, honest outcome and must be reported as such. The deliverable is the **truth about each strategy**, not a list of winners.

### ST0. Research and pre-registration

**Step 1: research (if web access is available).** For each of the ten families below, collect 2 to 4 independent sources (academic papers, practitioner documentation, reputable exchange or data-vendor research). Record in `docs/strategies_v3/RESEARCH.md`: the source URL, what rules it states, what market and period it was tested on, and what its authors say about costs and failure modes. Treat blog posts and videos as **ideas, not evidence**. If web access is not available, write "SOURCES NOT VERIFIED" and use the specifications below as they stand. Do not invent citations.

**Step 2: freeze the specification.** For each strategy, create `docs/strategies_v3/STxx.md` with: name, family, hypothesis (one sentence on why it might work), universe, timeframes, entry, exit, stop, sizing note, parameter grid, expected number of trades, cost model, pass criteria. Commit with message `prereg: STxx` **before** running any backtest. Store the hash of that commit in the state file. A later change creates a new version and counts as a new test.

**Step 3: universe rules.** Unless a strategy says otherwise, the universe is the project's 50-coin dataset restricted to coins with at least 365 days of history at the test start, ranked by average daily dollar volume; use the top 20 for 15m and lower timeframes (liquidity matters for slippage) and the full eligible set for daily strategies. Stablecoins and leveraged tokens are excluded.

**Step 4: common test settings (apply to all ten):**
- Costs: fee 0.1 percent per side and slippage 0.05 percent as a **minimum**; where X02 (liquidity-based slippage) is available, use the larger of the two.
- Long-only spot. No leverage. No shorting.
- Entry on the **next bar's open after a signal bar closes** (or the close of the entry bar when the strategy says "enter at close"; state which, and keep it identical in live code).
- Data windows: development window and lockbox as defined in X13; walk-forward windows as defined in V2.
- Minimum trades for a strategy to be judged: 100 trades total across the universe in the development window. Fewer is `INSUFFICIENT_DATA` and is reported as such, not as a pass or fail.
- Output per strategy: trades, win rate with a confidence interval, profit factor, average win and loss, expectancy per trade, maximum drawdown, longest drawdown, exposure percent, turnover, performance by year and by regime, performance versus both benchmarks, and the validator's class.

### ST1. BTC 200-day moving-average regime filter

- **Hypothesis:** crypto trends persist; staying invested only when the largest asset is above its long-term average avoids most of the deepest drawdowns.
- **Universe:** BTC/USDT and ETH/USDT, daily.
- **Entry:** daily close above SMA(L) × (1 + buffer).
- **Exit:** daily close below SMA(L) × (1 − buffer), or a trailing stop at 3 × ATR(14) below the highest close since entry.
- **Grid:** L in {150, 200, 250}; buffer in {0 percent, 2 percent}. Six combinations, six tests.
- **Expected trades:** low (tens). Likely `INSUFFICIENT_DATA` for per-coin judgement; judge as a pooled BTC+ETH result and say so.
- **Special use:** also exported as a **regime flag** (`btc_above_200d`) for other strategies and the regime layer, not only as a standalone strategy.

### ST2. Cross-sectional momentum, weekly rebalance

- **Hypothesis:** coins that outperformed over recent weeks tend to keep outperforming for a short time.
- **Universe:** the eligible 50 (daily data).
- **Rule:** every Sunday 00:00 UTC (closed daily candle), rank coins by total return over the lookback; hold the top K equal-weight; sell positions that fall out of the top; stay in cash if BTC is below its 200-day average (ST1 flag).
- **Grid:** lookback in {30, 60, 90} days; K in {4, 5}. Six combinations. (K = 4 matches the wallet's maximum of four open positions; K = 5 runs in the research book only.)
- **Costs:** every rebalance pays fees and slippage on both legs. Report turnover.
- **Wallet note:** the MAIN_WALLET's four-position limit and per-position cap still apply; a signal that cannot fit is recorded as a rejected candidate with the reason.

### ST3. Mean reversion inside an uptrend (RSI(2))

- **Hypothesis:** in an uptrending coin, very short-term oversold moves tend to snap back.
- **Timeframes:** 4h trend filter, 1h entry.
- **Entry:** 4h close above EMA(100); 1h RSI(2) below T at the close of a 1h candle; enter at the next 1h open.
- **Exit:** RSI(2) above 60, or 24 hours elapsed, or stop.
- **Stop:** 2 × ATR(14, 1h) below entry.
- **Grid:** T in {5, 10, 15}. Three combinations.
- **Universe:** top 20 by dollar volume.
- **Caution:** mean reversion has high win rate and rare large losses. The edge report must show the **worst loss**, not only the win rate.

### ST4. Volatility squeeze breakout (4h)

- **Hypothesis:** periods of unusually low volatility often precede directional expansion.
- **Entry:** Bollinger(20, 2) bandwidth at or below the P-th percentile of its last 120 bars (the squeeze), then a 4h close above the upper band with volume at least 1.5 × the 20-bar average volume; enter at the next 4h open.
- **Exit:** trailing stop at 3 × ATR(14) below the highest close, or close back below the middle band.
- **Stop:** initial stop at the middle band or 2 × ATR below entry, whichever is closer to entry but not closer than 1 × ATR.
- **Grid:** P in {10, 20}. Two combinations.
- **Universe:** top 20.

### ST5. Supertrend / ATR trailing trend (4h)

- **Hypothesis:** an ATR-based trailing line captures sustained trends with a defined exit.
- **Entry:** Supertrend(period, multiplier) flips up on a 4h close and the daily close is above EMA(50); enter at the next 4h open.
- **Exit:** Supertrend flips down on a 4h close.
- **Grid:** period in {10, 14}; multiplier in {2, 3}. Four combinations.
- **Universe:** top 20.

### ST6. BTC and ETH volatility-targeted allocation

- **Hypothesis:** scaling exposure inversely to realized volatility improves risk-adjusted returns by holding less when risk is high.
- **Universe:** BTC and ETH, daily.
- **Rule:** weekly, set the invested fraction f = min(1, V_target / V_realized), where V_realized is the 30-day realized volatility (annualized) of an equal-risk blend of BTC and ETH, and V_target is a constant. The remainder stays in cash (USDT). Only invest if BTC is above its 200-day average; otherwise f = 0.
- **Grid:** V_target in {30 percent, 40 percent, 50 percent}. Three combinations.
- **Honesty note:** this is closer to a portfolio-construction rule than a signal strategy. Its main value is as a **risk-scaling reference** that R2 and X12 can reuse; judge it mostly on drawdown and risk-adjusted return versus buy-and-hold.

### ST7. Trend pullback with multi-timeframe entry (1h → 15m → 1m)

This is the strategy that matches the owner's description: check 1 hour, analyze on 15 minutes, enter on 1 minute.

- **Hypothesis:** inside a confirmed uptrend, shallow pullbacks to a moving average that hold and then resume offer entries with tight, well-defined risk.
- **1h bias (tier A):** EMA(20) above EMA(50) and the last closed 1h candle above EMA(50).
- **15m analysis (tier B):** price has pulled back to within 0.5 × ATR(14, 15m) of EMA(20, 15m) and RSI(14, 15m) is between 35 and 50, on a closed 15m candle. The coin becomes **armed**.
- **1m entry (tier C):** while armed, the first closed 1m candle that closes above the previous 1m candle's high and above EMA(9, 1m). Enter at the next 1m open.
- **Stop:** below the lowest low of the pullback (last 8 15m candles) or 1.5 × ATR(14, 15m) below entry, whichever is closer, but never closer than 0.5 × ATR(15m).
- **Target:** 2R (twice the stop distance); time stop after 4 hours; armed state expires when the 1h bias flips or after 8 15m candles without entry.
- **Grid:** pullback RSI band {35–50, 30–45}; target {1.5R, 2R, 3R}. Six combinations.
- **Universe:** top 10 to 15 by dollar volume (1m execution needs liquidity).
- **Execution realism:** this strategy trades small moves; costs matter a lot. Report the **average gross edge per trade versus the round-trip cost** explicitly. If the average winning trade is smaller than about three times the round-trip cost, say so.
- **Live note:** this strategy is only valid if S1, D1 and S4 are in place. It must not run live before the equivalence test of S1 passes.

### ST8. Session open-range breakout (15m)

- **Hypothesis:** the first hour of a major trading session sets a range; a break above it with volume often continues for a few hours.
- **Sessions (UTC):** Asia 00:00, London 07:00, New York 13:00 (use the opening hour of each).
- **Range:** high and low of the first four 15m candles after the session start.
- **Entry:** a 15m close above the range high with volume at least 1.3 × the 20-bar average, only within the next 3 hours after the range forms; enter at the next 15m open.
- **Stop:** range low, capped at 1.5 × ATR(14, 15m) below entry. **Target:** 1.5R. **Exit:** session end plus 2 hours at the latest.
- **Grid:** target {1.5R, 2R}; session set {all three, London and New York only}. Four combinations.
- **Universe:** BTC, ETH, SOL, BNB, XRP (the most liquid).

### ST9. Relative strength versus BTC

- **Hypothesis:** coins making new highs against BTC lead the market in alt-friendly periods.
- **Daily rule:** ratio = coin price / BTC price. Enter when the ratio closes above its 20-day high **and** the coin closes above its SMA(50) **and** BTC is above its 200-day average; enter at the next daily open.
- **Exit:** ratio closes below its 10-day low, or a 3 × ATR(14) trailing stop.
- **Grid:** breakout window {20, 40}; exit window {10, 20}. Four combinations.
- **Universe:** the eligible 50 excluding BTC.

### ST10. VWAP reversion (15m)

- **Hypothesis:** when price stretches far below the daily volume-weighted average inside an uptrend, it tends to revert toward it.
- **Anchor:** VWAP anchored at 00:00 UTC each day.
- **Entry:** 15m close below VWAP − 2σ (σ is the standard deviation of price minus VWAP over the last 96 15m candles), the 1h close above EMA(50), and no new 24-hour low in the last 3 candles; enter at the next 15m open.
- **Exit:** price touches VWAP, or 12 candles elapsed, or stop.
- **Stop:** 1.5 × ATR(14, 15m) below entry.
- **Grid:** σ multiple {1.5, 2, 2.5}. Three combinations.
- **Universe:** top 15.

### Total new tests declared

ST1: 6 · ST2: 6 · ST3: 3 · ST4: 2 · ST5: 4 · ST6: 3 · ST7: 6 · ST8: 4 · ST9: 4 · ST10: 3 = **41 declared parameter combinations**, on top of the 44 already counted. The multiple-testing step (V3) must count **all 85 plus any extra**, and every extra experiment must be added to the register. This will make passing harder. That is intended.

### ST11. Library pruning

The library has roughly forty strategies, many imported from videos and documents. After the ten new strategies are judged:

1. Produce a table of every strategy: class (ROBUST, FRAGILE, FAILED, INSUFFICIENT_DATA), number of trades, whether it is in the wallet, whether it is in a research book, and its correlation to others (X08).
2. Propose a **short list of at most six strategies** for continued live research: all ROBUST ones, the best FRAGILE ones with clearly different logic, and nothing that is highly correlated with another kept strategy.
3. For the rest: **do not delete.** Mark `ARCHIVED_RESEARCH` (stop scanning them live, keep their records and graveyard entry). Fewer live strategies means less load and fewer false signals.
4. Anything that changes live behaviour (archiving a strategy that currently runs in a research book) needs a log line and a note in the owner report. The MAIN_WALLET is not changed by this step beyond what the existing auto-pause already does; strategy approval into the wallet stays the owner's decision.

---

## 10. PART V — VALIDATION

### V1. Benchmarks

Every strategy report must include two benchmarks **over the same period, same coins, same costs**:

1. **Buy-and-hold:** equal-weight buy-and-hold of the strategy's universe (or BTC alone for BTC-only strategies), with rebalancing costs if rebalanced.
2. **Random entry with the same exit logic:** for each strategy, simulate **at least 1,000** random-entry runs that take the same number of trades per coin, the same holding-time distribution and the same stop and target logic, but with entry bars chosen at random. The strategy's profit factor and total return are compared with that distribution; report the percentile. A strategy whose result sits inside the central 90 percent of random runs has **no demonstrated edge from its entry rule**.

A strategy can be declared ROBUST by the existing validator only if it also beats both benchmarks (add this as an **additional, stricter** requirement and log it). The result table must show the strategy, buy-and-hold, and the random percentile side by side. Also compute a simple result for the **whole library** versus buy-and-hold to answer the plain question: does the system as a whole beat "just hold BTC"?

### V2. Walk-forward framework

1. Use rolling windows: **train** (choose among the declared grid) on 12 months, **test** on the next 3 months, roll forward by 3 months. For daily strategies with few trades, use 24-month train and 6-month test and say so.
2. The grid choice is made **only** on train windows; test windows are scored with the chosen setting. Report the concatenated out-of-sample result.
3. Compare in-sample and out-of-sample profit factor for each strategy. A large gap (for example, in-sample 1.8 and out-of-sample 0.9) marks overfitting and the strategy is not promoted.
4. Purging: when a trade can last longer than one day, leave a gap between train and test windows equal to the maximum holding time, so overlapping trades do not leak.
5. Output `docs/WALK_FORWARD_RESULTS.md` with one table per strategy and a one-line verdict.

### X13. Lockbox

1. Reserve the **most recent 120 days** of the historical dataset as the lockbox (the exact start date is recorded in `docs/LOCKBOX.md` and in the state file). All design, selection and parameter choice use only data before it.
2. For each strategy that survives V2 and V3 on the development window, evaluate it **once** on the lockbox. Record the result, mark the lockbox as used for that strategy, and never rerun it after changes. A modified strategy is a new strategy and counts as a new test (and the lockbox is then not clean for it; say so).
3. The forward test that started 2026-11-06 is **separate** from the lockbox. Do not mix them.
4. A strategy that passes the development window but fails the lockbox is reported as FAILED_LOCKBOX and is not promoted.
5. Tests: a guard in the backtest runner raises an error if a development run requests data inside the lockbox without the explicit lockbox flag.

### V3. Multiple-testing accounting

1. Locate how the project's validator computes the false-discovery-rate correction (the audit F3 records the function and threshold). **Do not change the threshold or method.**
2. Maintain `docs/TEST_REGISTER.md`: one row per test ever run (old 44 first, then the new ones), with date, strategy, parameters, universe, window. Every new run appends a row **before** its result is read.
3. The correction uses the **total** count in the register. Report each strategy's raw p-value-like statistic and its adjusted value, and the class after correction.
4. If the validator cannot take the larger count, extend it so that it can, with tests, keeping the old behaviour for the old tests.
5. Report honestly: how many of the new tests would have looked significant **without** correction, and how many remain after. This number is educational: it shows how much luck there would have been.

### V4. Forward-test discipline

1. The forward test log (`docs/FORWARD_TEST_LOG.md`) records: the start time, every rule change with UTC time and reason, every strategy added or archived. After 2026-11-06, a rule change **restarts the clock for that strategy**. This is stated in the log.
2. For each strategy in the forward test, show on the edge report (X20): number of trades so far, win rate with a confidence interval, profit factor with a bootstrap interval, and the number of trades still needed before a verdict (at least 100, preferably 200).
3. No verdict, positive or negative, is written for a strategy with fewer than 100 forward trades. Label it "too early".
4. Set the earliest evaluation date in the report as 2027-01-05 for the first verdict and say plainly that a result before then is not evidence.

---

## 11. PART R — RISK AND PORTFOLIO

### R1. Correlation clusters and cluster risk cap

Four altcoin longs often behave like one large long. The wallet needs to know that.

1. Each day, compute the correlation matrix of daily returns (last 30 days; also compute with 90 days for stability) for the coins in the universe. Cluster coins whose pairwise correlation exceeds a threshold (default 0.7) using a simple, deterministic method (connected components on the "above threshold" graph is enough; no random clustering).
2. **Cluster risk cap:** the sum of the risk-per-trade (stop-distance risk as a percent of equity) of open positions in the same cluster must not exceed **2 percent** of equity. A new signal that would breach it is rejected with the reason `cluster_cap` and recorded as a rejected candidate.
3. Log the cluster assignment in every journal row. Show current clusters on the System or Home page in plain text.
4. Tests: a synthetic correlated pair triggers the cap; an uncorrelated pair does not; the matrix is stable when a day of data is missing (the step must not crash).

### R2. Volatility-based sizing

1. Risk per trade stays at **1 percent** of equity at most (existing rule). Position size is computed from the stop distance, and the stop distance should come from **ATR** of the entry timeframe, not from a fixed percent, whenever the strategy does not define its own stop.
2. Apply the existing **15 percent notional cap** after sizing. If the cap binds, record `size_capped` in the journal.
3. In high-volatility regimes (ATR percentile above a threshold over the last 90 days), reduce risk per trade by a factor (default 0.75). Log the factor.
4. Tests: sizing math to the cent; cap binds; reduced risk in a synthetic high-volatility series.

### R3. Portfolio heat limit

1. **Portfolio heat** is the sum of the stop-distance risk of all open wallet positions, as a percent of equity. Set the maximum at **4 percent** (this equals four positions at 1 percent each, so it is binding mainly when sizing has been scaled up or positions are added over time).
2. A new entry that would push heat above the maximum is rejected (`heat_cap`).
3. Show heat on the Home and System pages. Include it in the daily digest.

### X12. Drawdown-based risk throttle

1. Track the wallet's equity peak and drawdown from peak.
2. At drawdown of 5 percent from peak, multiply risk per trade by 0.5. At 8 percent, no new entries until the next UTC day (this is in addition to the −5 percent **daily** loss limit, which stays). At 12 percent, no new entries until the owner acknowledges on the dashboard (a clear message tells them what happened; owner login is never locked).
3. When equity recovers above the earlier threshold level plus a margin, the factor returns to normal automatically (except the owner-acknowledge level).
4. Alerts: WARN at the first level, CRITICAL at the last.
5. Tests with synthetic equity paths.

### X02. Liquidity-based slippage model

The fixed 0.05 percent slippage is optimistic for large orders in thin markets and fine for tiny ones. With a paper wallet of $100 the order is tiny, but the system is being built as if it could scale.

1. Estimate the expected slippage for an order from the coin's recent 1-minute dollar volume and the order's notional (for example slippage = base + k × (order notional / 1-minute dollar volume)). Use the **larger** of this and the fixed minimum slippage. Calibrate k conservatively and say how it was chosen; do not claim it is exact.
2. Record the assumed slippage in the journal.
3. Add a **scaling table** to the edge report: what would the profit factor of the wallet's strategies be at order sizes of $100, $1,000, $10,000, $100,000 under the model? This answers the "$100k budget" question honestly: many of these strategies would stop working at larger size because of costs and liquidity.
4. Tests: slippage increases with order size and decreases with volume; never below the fixed minimum.

### X01. Signal expiry and price-drift check

1. Every signal (wallet entry, or a Telegram signal if sending is ever turned on) has an **expiry time** (default one entry-timeframe candle) and a **maximum drift** (default 0.3 percent from the signal price, or 0.25 × ATR, whichever is smaller).
2. At entry time, if the price has drifted more than the maximum or the signal is expired, the entry is **rejected** with the reason `expired` or `drifted`.
3. Any Telegram message includes the expiry and the "do not chase beyond this price" line, plus the disclaimer.
4. Tests for each rejection path.

### X05. Market-wide shock breaker

1. Define a market shock as: BTC moves more than X percent within one hour (default 4 percent, in either direction), or the share of top-20 coins moving more than Y percent in the same direction exceeds Z (default 70 percent of coins, 5 percent).
2. On a shock: pause new entries for a cooldown (default 2 hours or until volatility normalizes), keep stops and targets managed, send a WARN alert, and mark journal rows with `shock_pause`.
3. Tests with synthetic shocks. Make thresholds visible in settings with validation; do not allow thresholds that disable the breaker entirely.

### X06. Macro event-day filter

1. Maintain a small, **owner-editable** list of scheduled high-impact macro events (US CPI, FOMC decisions, and similar) from a free official calendar source or typed manually if no free source is reachable. Mark the source and the date it was last updated.
2. On the event day, in the window from 30 minutes before to 2 hours after the announcement time, either pause entries or reduce risk by half (setting; default pause). Log `event_window`.
3. If the list is empty or stale, the filter does nothing and the System page says so. It must never block entries because of a missing file.

### X07. Stablecoin depeg guard

1. Watch USDT (and USDC if the exchange offers it) price against USD from the exchange's USDT-based pairs (for example the USDC/USDT pair). If the deviation exceeds a threshold (default 0.5 percent), pause new entries and send a CRITICAL alert.
2. Resume when the deviation is back within half the threshold for 15 minutes.
3. Tests with synthetic data.

### X08. Strategy return-correlation matrix

1. For strategies that have closed trades, compute the correlation of their daily returns in the research books over the last 30 and 90 days (needs enough days; mark pairs without enough overlap as `n/a`).
2. Treat pairs above 0.7 as **the same bet**. In the wallet, apply a combined limit to highly correlated strategies the same way R1 applies to coins (their summed open risk counts toward a shared cap).
3. Show the matrix on the Strategies page as a plain table with a short explanation. Use it in ST11 pruning.

### X09. Capacity check

For each strategy, estimate the **largest order size** at which expected costs (X02) still leave the strategy's expected value above zero, by repeating the backtest at several assumed order sizes. Report the capacity per strategy. This is for honesty about scale and has no effect on live behaviour.

---

## 12. PART L — LEARNING FROM MISTAKES

### L1. Mistake tags (loss attribution)

Every closed trade gets a **deterministic** set of tags computed from the journal and price path, with no AI involved:

| Tag | Rule (illustrative, refine from the audit) |
|---|---|
| `STOP_TOO_TIGHT` | Stop hit, then price reached the original target within N bars after exit |
| `ENTRY_EARLY` | Large adverse excursion shortly after entry before any favourable move |
| `EXIT_LATE` | Large favourable excursion earlier, then closed at a loss or smaller gain |
| `REGIME_MISMATCH` | Trade taken in a regime the strategy's declared hypothesis does not cover |
| `SLIPPAGE_HIGH` | Realized slippage above twice the assumed |
| `DATA_STALE_OR_DEGRADED` | D2 status was not OK when the trade was taken |
| `SHOCK_EVENT` | The trade overlapped a shock or event window (X05, X06) |
| `NORMAL_LOSS` | Loss within expected variance, no other tag applies |

1. Tags are stored on the trade record and aggregated per strategy and regime.
2. The Trades page shows tags in plain language. The edge report shows the **share of losses by tag** per strategy.
3. **Most losses are `NORMAL_LOSS`.** The module must not invent reasons to explain randomness. State that on the page.
4. Tests with hand-built trades for each tag, including a trade that matches several tags.

### L2. Sample-size gate for lessons

1. A lesson (auto or candidate) can only become a **suggestion** when the evidence behind it has at least **30 trades** for that (strategy, tag or condition) combination, **and** the effect is outside a bootstrap confidence interval of the baseline (95 percent). Below that, the lesson candidate is stored but labelled `INSUFFICIENT_EVIDENCE` and has no effect.
2. Even above the threshold, a lesson never changes the MAIN_WALLET automatically. It creates a **suggestion** shown to the owner, with the data behind it, the expected change and the risk, and requires the owner's approval. Approved lessons are applied as an explicit, logged configuration change (X17).
3. A lesson that was applied is itself tracked: a before-and-after comparison is computed after at least 30 further trades, and the lesson is rolled back automatically in the research book if it did not help (and flagged for the owner).
4. Tests: the gate blocks lessons at 29 trades and allows at 30 with a clear effect; a suggestion is never applied without approval.

### X10. Decay detection

1. For each strategy with at least 30 closed trades, compute a rolling profit factor and rolling expectancy over the last 30 trades and compare with the strategy's long-run values. Also run a cumulative-sum (CUSUM) change detector on trade returns.
2. When the rolling values fall below a set fraction of the long-run values for two consecutive checks, or CUSUM triggers, mark the strategy `DECAY_WARNING`, send a WARN alert and show it on the Strategies page. The existing auto-pause rules remain separate and unchanged.
3. Tests with a synthetic series that degrades and one that is stable.

### X11. Champion versus challenger (Tier 3)

1. For a strategy with a proposed change (new parameters, new filter), the existing version is the **champion** and the modified one is the **challenger**. Both run in research books on the same live data.
2. A challenger replaces the champion only after **at least 100 closed trades each** and a result better by more than the confidence interval, and then only with the owner's approval.
3. If time is short, implement only the data structure and the report page, and mark the promotion logic as future work.

### X16. Backtest-vs-live drift report

1. Weekly (and on demand), compare for each strategy: backtest expectations (win rate, average win, average loss, trades per week, average slippage and fees) against what the live paper book actually produced.
2. Highlight drifts above a tolerance (for example trade frequency off by more than 50 percent, average slippage more than twice the assumption, win rate outside the backtest's interval).
3. Report the likely causes by checking the usual suspects: closed-candle differences (S4), data degradation (D2), rejected candidates (wallet full, cluster cap), and execution timing.
4. Output in `docs/DRIFT_REPORT.md` and a short section in the weekly scorecard.

### X20. Honest edge report

A page (and a markdown export) that states, strategy by strategy and for the system as a whole:

1. Number of trades (research and wallet), period covered.
2. Win rate and profit factor **with confidence intervals**; maximum drawdown; worst single loss.
3. Result versus buy-and-hold and versus random entries (V1), percentile shown.
4. Validation class and the number of tests in the register (V3).
5. Walk-forward in-sample versus out-of-sample (V2) and lockbox result (X13) where available.
6. Capacity (X09) and costs sensitivity.
7. Status in plain words: `NO EDGE DEMONSTRATED`, `TOO EARLY`, `PROMISING BUT FRAGILE`, `DEMONSTRATED (forward test)`. The last label is only used after the forward-test rules in V4 are met.
8. A short sentence at the top: "These numbers are from paper trading and backtests. They do not predict future results."

The page must be usable on a phone and must **never round up**. If every strategy says `NO EDGE DEMONSTRATED`, that is what it shows.

---

## 13. BACKGROUND EXECUTION OF BACKTESTS (how the ten strategies run in parallel)

(The queue itself is step O1 in Part 3. This section states the requirements from the strategy side.)

1. Each strategy has a job list: strategy × parameter set × coin × window. Jobs are independent and write results to disk as they finish.
2. The queue respects the resource governor: at most N workers (default: half the CPU cores, minimum 1), lower process priority than the live scanner, and pause automatically if the live scanner's scan duration exceeds its normal range.
3. Resume after restart: finished jobs are detected by an output file with a matching specification hash and skipped.
4. Progress is visible in the state file and on the System page (jobs done / total, estimated time left).
5. If the laptop will sleep, the queue stops cleanly and continues on wake.
6. Order: ST1 through ST10 in order of cheapness (daily strategies first, 1m-based strategy ST7 last because it is the heaviest).

---

## 14. REPORTING FROM THIS PART

For every strategy ST1–ST10, `docs/strategies_v3/STxx_RESULT.md` contains: the frozen specification hash, the table of results with costs, benchmarks, walk-forward, correction, lockbox (if reached), the validator class, and one honest paragraph in plain Hinglish: "Kya mila, kya nahi, aur kyun". For the whole part, `docs/STRATEGIES_V3_SUMMARY.md` lists a table of all ten with class, trades, profit factor, benchmark percentile, and recommended action (archive, keep researching, promote for owner approval). **Promotion to the MAIN_WALLET is only a recommendation.** The owner decides.

---

*(End of Part 2. Continue with `MASTER_PLAN_V3_PART3.md`.)*
