# Daily research data: why `research_candles_daily` ends on 2026-11-04 (NX N4.1, 21 Nov 2026)

## Finding (evidence: code + live SQL)
- It is **not a broken job.** `research/ggm/history.py` has `CUTOFF_DAY = 2026-11-04`; `paper_trading/ggm_history_sync.py` skips every later day and marks a series "complete" when its last day equals the cut-off; the table has `CHECK (day <= '2026-11-04')` (`sql/ggm.sql`).
- Reason: 2026-11-05 onward is the **sealed fresh window**. Research code must never see it (protects lockbox/forward results). Live table: 43,424 rows, max day 2026-11-04.
- So the "stale after 2026-11-04" state is by design. Back-filling that table would break the seal, so it was **not** touched.

## What was added instead
| piece | what |
|---|---|
| table `research_candles_daily_fwd` | separate table for daily closes AFTER the cut-off (`CHECK day > 2026-11-04`), RLS ON, no anon/authenticated grants; migration `sql/nx_daily_fwd.sql`, rollback `sql/nx_daily_fwd_rollback.sql` (rollback tested live on the empty table: dropped, confirmed gone, re-applied; RLS now 97/97, grants 0) |
| collector `paper_trading/ggm_daily_fwd.py` | once per UTC day (GGM tick, flag `ggm_daily_forward`, default ON because it is read-only data collection): Bitstamp + Coinbase, 7 majors, **closed days only**, idempotent |
| quality checks | gaps, zero/negative prices, close-to-close outliers (>50 %), cross-exchange disagreement (>3 %) |
| alert | newest collected day older than 2 days -> one Hinglish Telegram message per day |
| guard test | `tests/test_ggm_daily_fwd.py::test_no_research_code_reads_the_forward_table`: no research/data module may read the forward table; it is collected for a later, pre-registered, explicitly unsealed test only |

Backfill: the first run fetches 2026-11-05 .. yesterday for every series, then one day per day.
Status: tests 5 passed; live behaviour after deploy is recorded in `docs/NX_STATE.md`.

## What research uses now
All N4 tests (PREREG_NX) use data **up to 2026-11-04 only** (design until 2024-12-31, lockbox 2025-01-01 .. 2026-11-04). The forward table is never read by them.
