# Forward-Test Protocol (master plan V3, step V4)

Status: protocol text + a pure helper module (`research/forward_discipline.py`, tests in `tests/test_forward_discipline.py`). Nothing here changes any
strategy, gate, setting or database row. Wiring the module into the edge report (X20) and `docs/FORWARD_TEST_LOG.md` is a later step and is NOT DONE here.

Source: `docs/MASTER_PLAN_V3_PART2.md` section V4; hard rules in `docs/MASTER_PLAN_V3_PART1.md` section 2 (paper only; no gate weakened; nothing activates from research; the owner approves wallet entry).

## 1. Facts fixed in advance

| Item | Value | Where it comes from |
|---|---|---|
| Forward test start | 2026-11-06 (UTC) | plan X13 point 3 / V4 point 1 |
| Earliest date for the first verdict | 2027-01-05 | plan V4 point 4 |
| Minimum forward trades per strategy for any verdict | 100 | plan V4 point 3 |
| Preferred forward trades | 200 | plan V4 point 2 |
| Minimum forward days | 60 (= 2026-11-06 to 2027-01-05) | derived from the two dates above, not a new threshold |
| Lockbox | separate from the forward test; never mixed | plan X13 point 3 |

A result before 2027-01-05 is not evidence, whatever it looks like.

## 2. Pre-registration (before a strategy's clock starts)

1. Write the hypothesis in one or two sentences and name the primary metric (default: profit factor after costs) before looking at any forward trade.
2. Freeze the full strategy config as a hash (`config_hash`, sha256 over sorted JSON). Record strategy id, hash, code commit, UTC time. (The existing `tools/forward_register.py` / `manifest/forward_registry.json` already does append-only registration; this module adds the rules below on top and does not replace it.)
3. The clock for a strategy starts at registration, never earlier than 2026-11-06 00:00 UTC. Trades opened before the clock start never count.

## 3. Rule changes restart the clock

Any change to entry/exit rules, parameters, timeframe, coin universe, risk or sizing for a strategy restarts that strategy's clock from the change time. A reason is mandatory. The old hash and reason stay in history. Add the entry to `docs/FORWARD_TEST_LOG.md` (UTC time, reason, strategy added/archived). A change of config that is not recorded is a protocol breach; `promotion_proposal_allowed` refuses while the live config hash differs from the registered one.

## 4. No-peeking rules

1. Only closed trades that were opened at or after the clock start are counted (`forward_trades`). Backtest trades, lockbox trades and trades from before a restart are never added.
2. Do not read win rate or profit factor of a strategy as a verdict while the gate is closed. The edge row may show the numbers (with intervals) but the label is `TOO EARLY` (`guard_verdict`).
3. No stopping on a good or a bad run: the verdict is looked at only when the gate opens (100+ forward trades, at least 60 forward days, today at or after 2027-01-05).
4. Do not choose the metric, window or filter after seeing forward results. The primary metric is fixed at pre-registration.
5. Do not drop, re-label or exclude forward trades after the fact. Exclusions need a written reason in the log made before the result is computed.
6. A strategy edited after seeing forward results is a new strategy and a new test (it also needs a new row in `docs/TEST_REGISTER.md`).

## 5. What the edge report shows per strategy (X20)

`edge_row` returns: forward trades so far; win rate with a Wilson 95 percent interval; profit factor with a bootstrap 95 percent interval (fixed seed, 2000 resamples, so reruns agree; `None` when profit factor is undefined, e.g. no losing trade); trades still needed to reach 100 (and 200); status `TOO EARLY` or `EVALUABLE` with the reasons; clock start and number of restarts.

## 6. Labels and promotion

- `TOO EARLY`: fewer than 100 forward trades, or fewer than 60 forward days, or before 2027-01-05. No positive or negative wording is allowed.
- `EVALUABLE`: only means a verdict may now be written. It is not a pass.
- The status words `NO EDGE DEMONSTRATED`, `TOO EARLY`, `PROMISING BUT FRAGILE`, `DEMONSTRATED (forward test)` (plan X20) may use `DEMONSTRATED` only after this protocol is met.
- A promotion proposal needs all of: gate open, config unchanged since registration, the existing validator class (ROBUST), and the owner's one-click approval (plan rule 2.1.8). This module checks the first two only; it never promotes anything.

## 7. NOT VERIFIED / not done

- The numbers 100, 200, 2027-01-05 and the start date are the plan's; their statistical adequacy (power for detecting a given edge) is NOT VERIFIED.
- With a 100-trade minimum the confidence intervals will still be wide; a plan-compliant `EVALUABLE` is not proof of an edge.
- Integration with `docs/FORWARD_TEST_LOG.md`, `tools/forward_report.py` and the X20 edge report: NOT DONE (this step adds only the pure module and tests). (`docs/FORWARD_TEST_LOG.md` exists in the tree; its content was not edited here.)
- The 60-day rule is derived from the two plan dates; if the owner prefers only the date rule, it can be dropped (it is stricter, never looser).
