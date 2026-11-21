# NX state (resume file)

**NEXT STEP:** N2.1 inventory of top-level D: folders -> docs/FOLDER_INVENTORY.csv. Hub folder is `D:\SINDHU_HUB` (not `D:\SINDHU`: Windows is case-insensitive, `D:\SINDHU` IS the repo `D:\sindhu`).
Then N3.4 (revert /app_version 1.2.0 -> 1.1.0), N3.2 APK inspection.

Worktree `D:\sindhu_m2` (mobile2/main); deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence`.

## GGM leftovers (checked 21 Nov 2026 13:05 UTC)
- Deploy 82207e6 live: /health 200 (curl), `/app_version` returns latest 1.2.0 (this conflicts with NX N3.4; reverting in N3.4).

## Items
| ID | status | evidence |
|---|---|---|
| N1 | BLOCKED (outbox ready) | Book PDF opens: 287 pages, 21,962,009 B, mtime 2026-11-21 14:52 (pypdf). `TELEGRAM_BOT_TOKEN` / `OWNER_CHAT_ID` are NOT set for this Windows user (env user/machine/process all false, no env file). Book + "what is next" message queued in `D:\SINDHU_HUB\_outbox` (2 items). Sender: `scripts/tg_send.py`, `scripts/notify.py` (tests/test_tg_send.py 3 passed). Owner steps: OWNER_TODO "NX-1". Send later with `python scripts/tg_send.py --flush`. |
