# Lockbox (master plan V3 X13) - fixed 8 Nov 2026

| | UTC |
|---|---|
| Stored dataset | 2025-11-01 00:00 .. 2026-11-04 23:59 (50 coins, Binance 1m, D:/sindhu_data manifest) |
| **Development window** | 2025-11-01 00:00 .. 2026-07-08 00:00 (~8 months) |
| **Lockbox** | 2026-07-08 00:00 .. 2026-11-05 00:00 (the most recent 120 days) |
| Older sealed holdout (data_platform/loader.py, never accessed - no access log) | 2026-09-01 .. 2026-10-31, inside the lockbox, keeps its own rules |
| Forward test (separate, not mixed) | live paper trading from 2026-11-06; first verdict not before 2027-01-05 |

Enforced by `data_platform/lockbox_v3.py`: a development run that reaches 2026-07-08 raises `LockboxAccessError`; a lockbox evaluation needs
`lockbox=True`, a strategy id and a reason, is logged to `D:/sindhu_data/manifest/lockbox_v3_access.log`, and is allowed ONCE per strategy
(a modified strategy is a new test; a repeat is reported as "lockbox not clean").

Honesty notes:
- For the **10 new pre-registered strategies (ST1-ST10)** the whole lockbox is unseen. For the **earlier 44 tests**, July-August 2026 was
  part of their development data, so for them only the sealed Sep-Oct window is clean.
- Plan rules that do not fit this dataset (contradictions recorded, safest workable choice used):
  - "coins with >= 365 days of history at test start": impossible (12 months stored) -> coins with complete data from 2025-11-01.
  - walk-forward "train 12 months, test 3 months" (or 24/6 for daily): impossible inside an 8-month development window -> V2 must use
    shorter windows (decided and documented in V2, before any result is read).
