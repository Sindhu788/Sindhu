# Research protocol V2 (NX N4.3, 21 Nov 2026)

PAPER / research only. Nothing here changes MAIN eligibility, the S-A-vt forward test, frozen configs or any official verdict. A result changes a verdict only through a **new pre-registered test** that follows this protocol.
V1 (the standard bar in `paper_trading/ggm_prereg.py`) still applies; V2 only adds rules. Items marked **UNVERIFIED** come from secondary summaries.

## 1. Global trial counter (N for the Deflated Sharpe Ratio)
- One project-wide counter, file `docs/research/TRIAL_COUNTER.json` (append-only; each entry: date, pre-registration, number of new configs, why).
- Baseline **72** = entries in `docs/backtests/LOCKBOX_REGISTER.json` on 21 Nov 2026 (the older R6 integrity run used 70; the larger number is the conservative one).
- Every pre-registered variant, and every grid member that is reported on its own, adds 1 **before** its first run. N in the DSR = counter value at the time of the run, never a per-study count.
- Counting is by what is *reported or selectable*, not by what looked good.

## 2. Eligibility gate: gross edge vs cost
- Round-trip cost in our model = 2 x (0.10 % fee + 0.05 % slippage) = **0.30 %**.
- A rule is eligible only if **gross edge per round-trip trade >= 2 x round-trip cost = 0.60 %** (before fees) on the evaluation window, and at least 30 trades (below 30: label "too few trades", never a pass).
- For daily-rebalanced allocation rules the "trade" is one entry-to-exit cycle of a coin; turnover and cost drag are always reported next to the result.
- 2x costs (0.60 % round trip) is a mandatory stress test; a pass must survive it with positive net return.

## 3. Cross-validation: combinatorial purged CV (CPCV)
- The evaluation window is cut into 10 contiguous groups; every combination of 2 groups is the test set (45 splits, 9 paths per group).
- **Purge** = the longest look-back or holding period used by the rule (days) on both sides of each test block; **embargo** = 5 days after each test block.
- For rules with no fitted parameters (everything pre-registered here) CPCV is a path-dispersion diagnostic: it shows how much the result depends on which years are in the sample. Report the distribution (median, 5th percentile) of Sharpe and total return across paths; >= 60 % of paths must be net positive for a pass.
- Rules with fitted parameters must fit inside each training set only (V1 walk-forward rule).

## 4. Parameter ensembles
- Pre-register a grid, trade the **average** of all grid members (equal weight of target weights), never the best member.
- Every member is also reported once in an appendix table (and counted as a trial, section 1) so the dependence on the parameter is visible.

## 5. No-trade buffer (hysteresis)
- Resize a held position only when the target weight differs from the current weight by more than **0.01 (one percentage point of portfolio weight; 0.05 for single-asset BTC rules)**; opening and closing a position always trades. Pre-registered, same value everywhere; no tuning.
- Rationale: cutting turnover about 10x matters more than a lower fee tier.

## 6. Swing points and chart objects: confirmation rule
- A swing high/low (and anything derived: S/R zones, trendlines, patterns) exists **only after N bars have closed past it** (N pre-registered, default 3 on daily). Before confirmation the object does not exist for the strategy, the chart, or the shadow log.
- Closed candles only. A test must show the object list for bar t is identical whether computed on data up to t or on the full history (no-repaint test).

## 7. Near-miss policy
- A "near miss" = gross edge >= about 50 % of round-trip costs but below the 2x gate, or net result within noise of zero.
- A near miss may be re-tested only when the new pre-registration changes **frequency, execution or averaging** (e.g. fewer trades, buffer, ensemble), states the change and its reason **before the run**, increments the trial counter, and is validated on the lockbox or on new forward data. Changing entry/exit signal shape to "fix" a loss is not allowed.

## 8. Windows and lockbox
- Sealed fresh data (2026-11-05 onward, `market_candles_fresh`) is never read by research. `research_candles_daily` ends on 2026-11-04 by design; `research_candles_daily_fwd` (post-cutoff closes) is collected but not readable by research code.
- **Honesty note on contamination:** earlier research (P12, S-A-vt) already looked at 2020-01 .. 2026-10 for a related trend family. For the NX tests the rules are fixed from the published description before any run and **nothing is tuned**, so the main window is reported as walk-forward by calendar year. The only window never opened for any trend rule is **2017-08-17 .. 2019-12-31** (11 coins, P13 data): it is the NX lockbox, opened **once**, after the main window result is written down. The true out-of-sample is the forward data after the seal.

## 9. Reporting
- After fees unless labelled "before fees". Warn when fewer than 30 trades. Benchmarks always: BTC buy-and-hold, monthly DCA into BTC, a BTC/cash 50/50 monthly-rebalanced mix.
- Report P1, P2 and S-A-vt as **one correlated trend bet**, never as independent confirmations.
- Statistics: DSR (counter N), PSR vs 0, PBO (CSCV over the variant matrix), 1,000 random-entry/random-timing comparisons with the same exposure and trade count, CPCV paths, max drawdown vs BTC, cost sensitivity (1x, 2x).
- Minimum track record (95 %, normal returns): years ~ (1.645 / annual Sharpe)^2: Sharpe 0.5 -> 10.8 y, 1.0 -> 2.7 y, 2.0 -> 0.7 y; fat tails make it longer. A 3-month forward test checks execution and cost realism, not edge.
