# NX state (resume file)

**NEXT STEP:** N3.2 APK inspection (v1.1.0 + v1.2.0, python zipfile tool in throwaway venv under scratchpad), then N3.4 push of the `/app_version` revert (already edited in D:\sindhu_m2, NOT yet pushed: live still says 1.2.0), N3.5 screenshots, N3.6 book check.
Hub folder is `D:\SINDHU_HUB` (not `D:\SINDHU`: Windows is case-insensitive, `D:\SINDHU` IS the repo `D:\sindhu`).

Worktree `D:\sindhu_m2` (mobile2/main); deploy = merge into `D:\sindhu_h1` (branch h1-deploy2), push `HEAD:codex/trading-intelligence`.

## GGM leftovers (checked 21 Nov 2026 13:05 UTC)
- Deploy 82207e6 live: /health 200 (curl), `/app_version` returns latest 1.2.0 (conflicts with NX N3.4; revert edited locally, needs push).

## Items
| ID | status | evidence |
|---|---|---|
| N1 | BLOCKED (outbox ready) | Book PDF opens: 287 pages, 21,962,009 B, mtime 2026-11-21 14:52 (pypdf). `TELEGRAM_BOT_TOKEN` / `OWNER_CHAT_ID` NOT set for this Windows user (env user/machine/process all false, no env file). Book + "what is next" message queued in `D:\SINDHU_HUB\_outbox`. Sender `scripts/tg_send.py`, `scripts/notify.py` (tests/test_tg_send.py 3 passed). Owner steps: OWNER_TODO "NX-1". Flush: `python scripts/tg_send.py --flush`. |
| N2.1 | DONE | `docs/FOLDER_INVENTORY.csv` (50 folders, 75.5 GB walked, classes LIVE/SAFE-ARCHIVE/REVIEW/NOT-SINDHU; `sindhu_keys` not walked); script `scripts/pc/folder_inventory.py` |
| N2.2 | DONE (deviation) | Hub `D:\SINDHU_HUB` with 1_Code..9_Archive + README.txt. Name differs from spec because `D:\SINDHU` == `D:\sindhu` (case-insensitive; would have put folders inside the git repo) |
| N2.3 | DONE | 40 junctions (`docs/FOLDER_JUNCTIONS.csv`, `scripts/pc/hub_setup.ps1`); no LIVE folder moved |
| N2.4 | DONE | `D:\sindhu_keys`: no junction points to it (0 found), outside every git repo (git: "outside repository"), not under OneDrive folder `C:\Users\sindh\OneDrive`, attributes plain Directory; hub `3_Keys` holds only a README note. USB backup = OWNER_TODO #1 |
| N2.5 | DONE | 2 SAFE-ARCHIVE moves (`sindhu_m_run` 17 files, `sindhu_school_run_smoke` 6 files; no code/Task Scheduler reference, git grep) -> `D:\SINDHU_HUB\9_Archive`; `docs/FOLDER_MOVES.csv`; after-move file counts and bytes match manifest; `scripts/pc/hub_undo.ps1 -DryRun` lists 42 steps (2 moves back + 40 rmdir) without error. Earlier 19 Nov plan (21 moves inside D:\sindhu\_ORGANIZE) was already done. Caches/g1_run etc. are referenced by code, so they stay (REVIEW/LIVE) |
| N2.6 | DONE | `docs/WORKTREES.md` (21 worktrees, 13 safe-to-close, 614 MB); close script = existing `scripts/pc/close_safe_worktrees.ps1` (not run) |
| N2.7 | DONE | `docs/FOLDER_MAP.md`, `docs/INDEX.md` updated |
| N2.8 | DONE | worktree uncommitted counts unchanged (sindhu 10, g1 15, m1 2, merge 66, h1 0); `git worktree list` 21 entries; `scripts/dev_local_server.py` started ("Application startup complete", safe start); tests/test_tg_send.py 3 passed; Task Scheduler "SINDHU research data refresh" still points to existing `D:\sindhu_m2\scripts\pc\refresh_market_data.ps1`. D: free 29.1 GB (B0) -> 28.8 GB (moves were same-drive renames; the 0.3 GB difference is other work such as the release download and the 22 MB outbox copy). Zero deletes of user data (one scratch CSV I had generated 2 minutes earlier, `FOLDER_INVENTORY_raw.csv`, was removed because it held bogus zero sizes; noted for honesty) |
