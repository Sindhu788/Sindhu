# FD plan, MASTER RUN V5 / P3 (24 Nov 2026)

Finding: the consolidation asked for in P3 was already done on 22 Nov (FD, branch mobile2/main, merged into the deployed line): `docs/FD_PLAN.md`, `docs/FD_MOVES.csv` (25 moves), `docs/FOLDER_MAP.md`, `docs/FOLDER_COMPAT.md`, `scripts/fd/hub_undo_fd.ps1`. This run re-inventoried D: (`docs/FD_INVENTORY.md/.csv`, `scripts/fd_inventory.py`, read-only) and found nothing that can be moved safely today.

| source -> destination | decision | reason |
|---|---|---|
| 25 folders (worktrees, data, runs, caches, backups) | ALREADY MOVED on 22 Nov, hidden junction at the old path | `docs/FD_MOVES.csv` = `docs/FD_MANIFEST.csv`; `python scripts/fd_restore.py` dry run: 25 of 25 valid |
| `D:\sindhu` | KEEP-IN-PLACE | the repo (35 GB); 10 uncommitted files (see OWNER_TODO) |
| `D:\sindhu_keys` | KEEP-IN-PLACE | never read, listed, moved, copied (only the folder entry was seen) |
| `D:\sindhu_releases` | KEEP-IN-PLACE | the release script uses this path |
| `D:\sindhu_runtime` (228 MB, `old_c035ca3` worktree inside, 59 references) | KEEP-IN-PLACE | the owner's FOLDER_MAP says "chalta runtime"; moving breaks 59 references for no gain |
| `D:\sindhu_backup_phase0` (10.7 GB) | KEEP-IN-PLACE | FOLDER_MAP: kept in place on purpose (the hub itself was deleted by accident on 21/22 Nov; a 11 GB copy in the hub would sit in the same risk) |
| `D:\sindhu_h1` (clean, 0 unpushed) | KEEP-IN-PLACE | the owner pushes the server from here (`h1_deploy`); only the owner closes that workflow |
| `D:\sindhu_m2` (clean, 1 unpushed commit 5480f28) | ASK-OWNER | unpushed work |
| `D:\sindhu_g1` (15 changed), `D:\sindhu_m1` (2 changed), `D:\sindhu_merge` (66 changed) | ASK-OWNER | uncommitted changes, left untouched |
| `D:\sindhu_venv*`, `D:\sindhu_backup_venv_*` | KEEP-IN-PLACE | venv paths are absolute (docs/ENVIRONMENTS.md) |
| other D: folders (`agency`, `dev`, `freellmapi`, `new`, `node22`, `skills`, `youtube`, ...) | not touched | not SINDHU |

Moves executed in this run: **none**. D: free space before and after: 26.2 GB (28,096,151,552 bytes). Deleted: nothing.
Rollback of the 22 Nov moves: `python scripts/fd_restore.py --apply` (owner only; sample restore tested in `tests/test_fd_restore.py`).
