# FD plan (22 Nov 2026): folder consolidation + daily data + deleted folders

PAPER ONLY. Push only to codex/trading-intelligence (via `D:\sindhu_h1`, after a secret scan, no force push). MAIN wallet and S-A-vt tracker read-only. `market_candles_fresh` never read. No deletes (moves only, logged, reversible). Kill only processes I started. State: `docs/FD_STATE.md`.

| ID | item | acceptance | depends |
|---|---|---|---|
| P0 | guard + baseline | other sessions listed; `docs/fd/raw/baseline_before.txt` + `baseline_inventory_before.csv`; hub state recorded | - |
| 1A | who deleted the folders | `docs/DELETED_FOLDERS_REPORT.md` (PROVEN / LIKELY / UNKNOWN) | P0 |
| 1B | why daily data stops at 2026-11-04 | `docs/DAILY_DATA_ROOT_CAUSE.md` | P0 |
| 2.1 | inventory of D: | kinds + NOT-SINDHU list | 1A |
| 2.2-2.3 | hub layout (10-15 folders) + safe moves | references checked first, worktrees via `git worktree move`, venvs not moved, compat junctions hidden | 2.1 |
| 2.4 | `docs/FOLDER_MOVES.csv` + tested UNDO (dry run) | counts and sizes before = after | 2.3 |
| 2.5 | verification | worktree list, dev server /health 200, one test, Task Scheduler path | 2.4 |
| 2.6-2.7 | `docs/FOLDER_MAP.md`, INDEX, hub README, Telegram | | 2.5 |
| 3.1-3.4 | daily data: stale alert + health flag + flagged loader (seal kept) | tests, simulated stale case | 1B |
| 3.5 | push + deploy check | /health 200, 10 min logs, hashes identical | 3.4 |
| 4 | verify + `docs/FD_REPORT.md` + Telegram | full suite 0 failed, RLS, hashes | all |

Decisions already taken (safest option, logged in OWNER_TODO FD-1):
* No backfill of `research_candles_daily` (3 locks, sealed window); `research_candles_daily_fwd` is the maintained table.
* No junction to `D:\sindhu_keys` (Explorer deleting a junction folder can reach the target, see DELETED_FOLDERS_REPORT). Only a README pointer.
* Hub holds real folders where safe; junctions only where a folder must stay put.
