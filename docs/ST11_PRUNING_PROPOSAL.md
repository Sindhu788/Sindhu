# ST11 Library Pruning - PROPOSAL (analysis only)

Status: PROPOSAL. Nothing was deleted, disabled, archived or edited. No strategy file, config row or database row was changed; the Cloud database was not touched.
Spec: `docs/MASTER_PLAN_V3_PART2.md` section ST11. Hard rules: `docs/MASTER_PLAN_V3_PART1.md` section 2 (esp. 2.1.8, 2.3.3, 2.2).

## How this was produced

`python tools/prune_proposal.py --db <local sindhu.db> --out <new file>` (read-only: SQLite opened `mode=ro`, output only to stdout or a NEW file).
Inputs: `strategies/library/*/meta.json`, `paper_trading/validation_classes.json` (generated 2026-11-05), and from the local DB: closed
`paper_positions` (live trades), `paper_strategy_config`, `wallet_positions`, `strategy_graveyard`, and same-bet correlation computed by
`paper_trading/strategy_corr_runtime.build_from_rows` (30 and 90 day windows, threshold 0.7, min 5 trades per strategy).
Run it again for the full per-strategy table (154 rows); the table is not copied here because it is derived data that changes with the DB.

## Rules applied (from the spec)

1. Shortlist of at most 6 for continued live research: all ROBUST; best FRAGILE only if its logic is different (not "same bet", return corr > 0.7, with an already kept strategy); a second strategy in a same-bet pair is `MERGE` (the better-ranked one stays).
2. Ranking: class (ROBUST > FRAGILE > INSUFFICIENT_DATA > NOT VALIDATED > FAILED), then live closed trades, then backtest trades, then id.
3. FAILED, INSUFFICIENT_DATA and NOT VALIDATED: proposed `RETIRE` = mark `ARCHIVED_RESEARCH` (stop scanning live; keep records and graveyard entry). Never deletion.
4. Strategies already flagged `archived` in the library: `ALREADY_ARCHIVED`, no action.
5. MAIN_WALLET is not changed by this step; approval into the wallet remains the owner's decision.

## Result on the local data (measured 2026-11-08, local DB, one read-only run)

| Item | Value |
|---|---|
| Strategies in library folder | 154 |
| Already flagged archived in library | 79 -> ALREADY_ARCHIVED |
| Active (not archived) | 75 |
| Validator class among the 75 active | FRAGILE 1, INSUFFICIENT_DATA 5, FAILED 36, NOT VALIDATED 33 (all 42 classified strategies are among the active 75) |
| ROBUST in validator file | 0 |
| Proposed KEEP | 1: `d781b37694ef` Ichimoku 1d Indicator-Exit (FRAGILE, 902 backtest trades, 0 live closed trades) |
| Proposed RETIRE (ARCHIVED_RESEARCH) | 74 (all other active ones) |
| Proposed MERGE | 0 (the only kept strategy has no same-bet partner) |
| Of the 74 RETIRE: currently enabled and not paused in a research book | 41 (these change live scanning; need a log line + owner-report note per plan ST11.4) |
| Live closed trades belonging to the 74 RETIRE strategies | 1132 (records stay; nothing is removed) |
| Graveyard entries in local DB | 5 |
| Wallet positions in local DB | none found (`wallet_positions` empty locally) - see NOT VERIFIED |
| Same-bet pairs found (> 0.7, either window) | 129 pairs among 58 strategies with enough data |

The shortlist is far below the cap of six because the validator currently gives no ROBUST and only one FRAGILE strategy. The spec's rule produces this; it is a negative result, reported plainly. The proposal does not invent candidates to fill the six slots.

## Proposed owner steps (nothing happens without approval)

1. Owner reviews the full table from the script and approves, rejects or amends each class of action (a single "approve all RETIRE of class FAILED" is acceptable; per-strategy exceptions are listed by the owner).
2. Only after approval, and only in a later implementation step: export the affected strategy meta, `paper_strategy_config` rows and graveyard rows to `archive/<UTC timestamp>/` first (plan rule 2.3.3), then set `ARCHIVED_RESEARCH` (idempotent: running twice changes nothing more), and write a log line per strategy plus a note in the owner report.
3. Do this after the ten new strategies ST1-ST10 are judged (spec wording). Re-run the script then; the table will change.
4. Newly archived strategies can come back only through the normal validation path (their records are kept).

## NOT VERIFIED

- ST1-ST10 judgement: not complete; ST11 is meant to run after it. This proposal covers the existing library only.
- Wallet membership: the local DB shows no `wallet_positions`; the Cloud wallet (the real one) was NOT read by design, so "in wallet = no" is only the local view. Before any approval, check the Cloud wallet separately (read-only) for strategies with open or past wallet positions.
- Research-book membership uses `paper_strategy_config` of the local DB; whether Cloud has the same config rows is NOT VERIFIED.
- Same-bet correlation is based on daily summed trade returns of closed local research positions; strategies with fewer than 5 trades in a window are n/a, and pairs with small overlap are n/a. Many of the 129 pairs rest on small samples: treat them as indicative, not proof. Statistical significance of the correlations: NOT VERIFIED.
- Validator classes come from the 2026-11-05 file (47 coins, 10 months, after costs per its `source` note). Their re-run status after any later change: NOT VERIFIED.
- Load/false-signal reduction from pruning (the plan's motivation): not measured here, NOT VERIFIED.

## Tests

`tests/test_prune_proposal.py` (pure logic on synthetic data, DB opened read-only and hash-checked unchanged, CLI refuses to overwrite).
