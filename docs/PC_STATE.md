# This PC (GGM Phase 5, 20 Nov 2026)

Nothing on D: was deleted or moved. D:\sindhu_keys was not opened. No Windows security setting was changed.

## L1 - uncommitted files in D:\sindhu (root checkout, branch codex/trading-intelligence at 5fa95f3, 560 commits behind origin)
Secret scan (patterns: password/secret/token/api key/DB URL/bearer): no secret values found; the only "secret" value is the test-only
`e2e-only-bridge-secret-not-used-anywhere-else-000` in .claude/launch.json (a fake used by local demo tests).

| file | what changed | decision |
|---|---|---|
| .claude/launch.json | local preview configs (dev servers, demo bridge fake) | LEAVE: machine-specific tool config |
| PROJECT_DOCUMENTATION.md | +10 lines "Verified facts - investigation 2026-11-03" | LEAVE here; optional: add the same section in the deploy worktree (D:\sindhu_m2) - it is history only |
| strategies/library/df643d86c987/meta.json | backtest_snapshot.profit_factor 2.034 -> null | LEAVE, never commit: strategy library is frozen / read-only |
| docs/INVESTIGATION_REPORT.md | untracked here, but the repo already has it (only line endings differ) | LEAVE (already in the repo) |
| docs/PROGRESS_CHECKPOINT.md | old 3 Nov checkpoint; the repo file of the same name is a newer Day 8 checkpoint | LEAVE (would overwrite the newer file) |
| scripts/prepare_neon_mission1.py, prepare_neon_mission1_essential.py, verify_neon_mission1_payload.py | offline Neon migration prep (Oct); Neon is no longer used (Supabase since Nov) | LEAVE (historic; no secrets, masks tokens) |
| "sindhu documentation 1.md" (175 KB) | 17 Oct A-Z Hinglish guide; names the old Neon project (identifier, not a secret) | LEAVE; useful source for the SINDHU book |

Why not commit in D:\sindhu: that checkout is 560 commits behind the deploy branch; committing and pushing from it would fork history.
If the owner wants any of these files in the repo, copy them into D:\sindhu_m2 and commit there:
```
copy "D:\sindhu\sindhu documentation 1.md" "D:\sindhu_m2\docs\archive\sindhu_documentation_1.md"
cd D:\sindhu_m2 && git add docs\archive && git commit -m "Archive: Oct 2026 Hinglish guide"
```

## L2 - worktrees (git worktree list from D:\sindhu; ahead/behind vs origin/codex/trading-intelligence)
| worktree | branch | last commit | behind / ahead | uncommitted | size MB | recommendation |
|---|---|---|---|---|---|---|
| D:\sindhu | codex/trading-intelligence | 5fa95f3 2026-10-10 | 560 / 0 | 9 | 35041 (holds data/) | KEEP (main checkout + local data) |
| D:\sindhu\data\overnight_workspace | codex/overnight-quality-upgrade | 328f405 2026-10-11 | 557 / 0 | 0 | 108 | safe to close |
| D:\sindhu\data\paper_recovery_workspace | codex/shared-paper-session | c223070 2026-10-16 | 548 / 0 | 0 | 39 | safe to close |
| D:\sindhu\data\research_workspace | codex/history-intelligence | 4a68d85 2026-10-11 | 559 / 0 | 0 | 15 | safe to close |
| D:\sindhu_clean | recovery/clean | 76d3dac 2026-11-16 | 227 / 0 | 0 | 48 | safe to close |
| D:\sindhu_g1 | grand/phase1 | 33f1733 2026-11-17 | 137 / 0 | 15 untracked (g2 exit study files) | 53 | KEEP until the untracked files are checked |
| D:\sindhu_g2 | grand/phase3 | 86875f5 2026-11-17 | 133 / 0 | 0 | 53 | safe to close |
| D:\sindhu_h1 | h1-deploy2 | 1401a20 2026-11-20 | 0 / 0 | 0 | 85 | KEEP (deploy worktree) |
| D:\sindhu_m1 | mobile1/main | 61f820d 2026-11-19 | 89 / 0 | 2 untracked (sql/rls_v2_*.sql) | 2400 (Flutter build cache) | KEEP until the 2 SQL files are checked |
| D:\sindhu_m2 | mobile2/main | current work | 38 / 2 (not yet pushed) | in progress | 99 | KEEP (active work) |
| D:\sindhu_merge | h1-deploy | 2989fcb 2026-11-07 | 323 / 0 | 66 modified | 26 | KEEP (uncommitted edits) |
| D:\sindhu_n1 | grand2/main | e86b8e8 2026-11-18 | 117 / 0 | 0 | 57 | safe to close |
| D:\sindhu_p12 | p12/main | 82a05b0 2026-11-18 | 107 / 0 | 0 | 57 | safe to close |
| D:\sindhu_p13 | p13/main | 66ad7ab 2026-11-18 | 100 / 0 | 0 | 58 | safe to close |
| D:\sindhu_p2 | prompt2/private-login | b7616eb 2026-11-17 | 169 / 0 | 0 | 43 | safe to close |
| D:\sindhu_p3 | prompt3/brain | 0152b81 2026-11-17 | 148 / 1 | 0 | 51 | KEEP (1 commit "Prompt 3: final report..." not on the deploy branch) |
| D:\sindhu_p4 | prompt4/main | 4fda315 2026-11-17 | 139 / 0 | 0 | 50 | safe to close |
| D:\sindhu_recovery | recovery/stable | 100a297 2026-11-03 | 537 / 0 | 0 | 14 | safe to close |
| D:\sindhu_runtime\old_c035ca3 | detached c035ca3 | 2026-11-05 | 384 / 0 | 1 modified | 12 | KEEP (uncommitted edit) |
| D:\sindhu_s1 | school/main | f202fc3 2026-11-17 | 131 / 0 | 0 | 55 | safe to close |
| D:\sindhu_wtA | masterplan/partA | afe5c97 2026-11-17 | 226 / 0 | 0 | 49 | safe to close |

"Safe to close" = clean and every commit already on the deploy branch: closing loses nothing (the branch and commits stay in git).
Total of the safe ones: about 0.7 GB. The big space users are D:\sindhu (35 GB, mostly data/) and D:\sindhu_m1 (2.4 GB Flutter build cache).

Owner script (dry run by default, only `git worktree remove` on safe ones, never the active ones):
```
powershell -NoProfile -File D:\sindhu_m2\scripts\pc\close_safe_worktrees.ps1          (shows what it would do)
powershell -NoProfile -File D:\sindhu_m2\scripts\pc\close_safe_worktrees.ps1 -Apply   (really closes them)
```
Not run by Claude.

## L3 - Python environments
See docs/VENVS.md (stable = tests/server/UI checks, data = parquet research; pyarrow is the only real difference) and
requirements-research.txt / requirements-data.txt (pip freeze).

## L4 - daily research data refresh (scheduled)
- Script: scripts/pc/refresh_market_data.ps1 -> `python -m research.ggm.history download` then `check`, BelowNormal priority,
  log D:\sindhu_research_data\logs\refresh_YYYY-MM-DD.log, then the disk check. Data stops at 2026-11-04 (sealed fresh data starts 2026-11-05).
- Task: "SINDHU research data refresh", per user, daily 03:30 PC time (PKT), runs only while logged on, no admin, no stored password,
  priority 7 (low). **Registered 20 Nov 2026 (state Ready, next run 21 Nov 03:30).**
- Disable: `Disable-ScheduledTask -TaskName "SINDHU research data refresh"`.
  Remove: `Unregister-ScheduledTask -TaskName "SINDHU research data refresh" -Confirm:$false`.

## L5 - PC as the research machine
`research/ggm/runner.py` runs ONE pre-registered research job: it re-checks the pre-registration's SHA-256 (rules unchanged), refuses any data
after 2026-11-04, forces SINDHU_FRESH_UNSEAL=0, never imports the paper engine / wallets / tracker, writes the result to the experiments
ledger (research_experiments) and appends the run to the pre-registration (hash-checked). Overnight at low priority:
```
powershell -NoProfile -File D:\sindhu_m2\scripts\pc\run_research.ps1 -PreregMd docs\preregistration\PR-....md -Sha <64 hex> -Job package.module:function -Config '{"end":"2026-10-31"}'
```
Job contract: `function(config) -> {"metrics": {...}, "verdict": "PASS|FAIL|INCONCLUSIVE|REPORT_ONLY", "data_window": {"start","end"}, "data_source"}`.
Note: on this PC the ledger and pre-registration tables are the LOCAL database unless the process is pointed at the server database.

## L6 - weekly backup to Google Drive
`scripts/pc/weekly_backup.ps1` copies D:\sindhu_releases and docs\research into "<Google Drive>\SINDHU backups" (robocopy, never /MIR,
nothing deleted). **BLOCKED: Google Drive for desktop is not installed** (checked G:\My Drive and the user-profile paths, 20 Nov).
Owner steps: install "Google Drive for desktop" from google.com/drive/download, sign in with the SINDHU Google account, then run
`powershell -NoProfile -File D:\sindhu_m2\scripts\pc\weekly_backup.ps1` once. Keys (D:\sindhu_keys) are never copied by any script:
**owner item #1: copy D:\sindhu_keys to a USB stick by hand.**

## L7 - disk space
`scripts/pc/disk_check.ps1`: warns below 20 GB (runs after every daily refresh). 20 Nov: **D: free 29.1 GB of 100 GB - OK**, but close to the
limit; closing the safe worktrees (~0.7 GB) and the m1 Flutter build cache (2.4 GB, owner decision) would help.

## L9 - safe UI testing (standard tool)
`scripts/dev_local_server.py` starts the dashboard on 127.0.0.1 with an ISOLATED data folder, safe start (no engine, no schedulers, no
Telegram), DATABASE_URL / tokens removed from its environment, and a LOCAL test owner whose random password is written only to
`<data dir>\dev_owner.txt`. It never touches real data.
```
set SINDHU_DEV_DATA=C:\temp\sindhu_dev && set PORT=8432 && D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu_m2\scripts\dev_local_server.py
```
Playwright checks against it (credentials from env only; read them from dev_owner.txt line 1 = user, line 2 = password):
```
set LAB_E2E_USER=devowner && set LAB_E2E_PASS=<line 2 of dev_owner.txt>
D:\sindhu_venv_stable\Scripts\python.exe tests\web_lab_e2e\run_ui.py http://127.0.0.1:8432 out_lab        (LAB wallets)
D:\sindhu_venv_stable\Scripts\python.exe tests\web_lab_e2e\run_ggm_ui.py http://127.0.0.1:8432 out_ggm    (GGM pages)
D:\sindhu_venv_stable\Scripts\python.exe tests\web_lab_e2e\check_360.py http://127.0.0.1:8432 out_360     (360 px overflow)
```
The same scripts work against the live site only with the OWNER's own login (owner runs them; Claude never types the owner password).
