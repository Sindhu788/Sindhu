# P3 FD folders + daily data - evidence summary (24 Nov 2026)

## Part A folders
* Inventory: `docs/FD_INVENTORY.md/.csv` (scripts/fd_inventory.py, read-only): 40 `D:\sindhu*` entries = 15 real + 25 junctions into `D:\SINDHU_HUB`. `sindhu_keys` contents were not read.
* The consolidation was already executed on 22 Nov (25 moves, junctions, undo script). Nothing is safe to move today: see `docs/FD_PLAN_V5.md` (every row source -> decision -> reason).
* Moves executed in this run: 0. Deleted: 0. D: free space before = after = 26.2 GB.
* Manifest `docs/FD_MANIFEST.csv` (= FD_MOVES.csv, 25 rows). `scripts/fd_restore.py`: dry run on the real manifest = 25 rows, 0 problems, nothing changed; apply/refuse behaviour tested on a SAMPLE in `tests/test_fd_restore.py` (3 tests pass).
* `docs/ENVIRONMENTS.md` (only `_bt` and `_data` have pyarrow), `docs/DEV_LOCAL_SERVER.md` (standard safe UI-test tool). No path references were changed, so no reference-update test run was needed.

## Part B daily data (read-only SELECT, 24 Nov)
| table | rows | first | last | note |
|---|---|---|---|---|
| research_candles_daily | 43,424 | 2011-08-18 | **2026-11-04** | sealed ON PURPOSE (CHECK day <= 2026-11-04, CUTOFF_DAY, sync skip) |
| research_candles_daily_fwd | 266 | 2026-11-05 | **2026-11-23** | 19 days x 14 rows = 266, 7 symbols, current to yesterday |

Root cause of "stale": not a bug. The seal protects the lockbox / forward test (docs/DAILY_DATA_ROOT_CAUSE.md, 22 Nov). Freshness check + alert + health flag already exist (paper_trading/ggm_daily_fwd.py, tests/test_fd_daily.py). **No backfill into the sealed table was written**: it would break the seal and the pre-registration; that is the owner's decision.
Added in this run: `scripts/refresh_daily_parquet.py` (local, idempotent, never overwrites, closed days after the seal only, csv + parquet if pyarrow, `--check` exit 2 when stale) with 5 tests. Live fetch NOT run (it would create sealed-window data next to research folders): UNVERIFIED live. The refresh job status in production: UNVERIFIED beyond the table state above (Render logs not re-read).

## Invariants after P3
MAIN_WALLET wallet row md5 0c4d6363..., positions 0 rows, journal 361 rows md5 0c07dab0...: identical to baseline. S-A-vt forward test untouched. main diff (cloud_runtime, sindhu_web, paper_trading, data_engine) = 0 lines.
Tests: tests/test_fd_restore.py 3 + tests/test_refresh_daily_parquet.py 5 pass; full suite not rerun (only new files added, no existing file changed).
