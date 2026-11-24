# P7 summary: Research wallets (naya epoch) + Lab bina fee

Status: **PARTIAL** (code, tests, UI demo done; scanner hook, Postgres run and any production apply NOT done).
Branch: `codex/master-run-P7` (from P6). Not merged, not deployed.

## Evidence
| Claim | Evidence |
|---|---|
| Lab engine: sizing, caps, 30-trade limit, daily stop, short PnL, tiers, hysteresis | `tests/test_lab_nofee.py`: 14 passed |
| Epoch reset keeps counts, MAIN rows byte-identical, dry run writes nothing, refuses non-copy | `tests/test_p7_apply_dev.py`: 7 passed |
| Store round trip, only `lab_nofee_*` tables written, config all-or-nothing, owner-only API, MAIN never listed, guest 403 | `tests/test_p7_lab_api.py`: 6 passed |
| Pages render with demo data, filter works, no horizontal overflow at 375 px | `evidence/P7/lab_nofee_page_demo.jpg` + browser checks (isolated local server, `DEMO-*` data) |
| Nav/assets/cloud/wallet related existing tests still pass | see "Regression" below |

## Regression
Full suite was started and stopped on purpose (about 6 % done after 15 min because P9 was using the CPU). Targeted existing tests
(`test_v2_login_and_assets`, `test_cloud_runtime`, `test_g3_wallets`, `test_chartlab`, `test_frontend_timefmt_v4`, `test_login_v3`, `test_mission_v4`) were run instead; result is recorded in the commit/PROGRESS line.
The full suite is a P15 task on the integration branch.

## Not done / UNVERIFIED
- Scanner cycle does not call `lab_nofee_store.offer_and_save()`; the page says so (`scanner_hook_wired: false`).
- Telegram text builders exist and are tested; nothing sends them.
- Migration and epoch script tested on SQLite only; Postgres UNVERIFIED.
- MAIN_WALLET hash identity proven on a dev copy only (test), not on production data.
- Owner command (copy first): `python scripts/p7_apply_dev.py --db <copy.db>` (dry run), then add `--apply --i-know-this-is-a-copy`.
