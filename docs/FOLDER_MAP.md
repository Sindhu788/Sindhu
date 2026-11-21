# D: drive ka naksha (NX N2, 21 Nov 2026)

Koi file delete nahi hui. Naya hub **`D:\SINDHU_HUB`** hai (naam `D:\SINDHU` nahi: Windows par `D:\SINDHU` aur `D:\sindhu` ek hi folder hain, yaani code ka repo).
Hub mein zyada tar "shortcut" (junction) hain; asli folder apni jagah hain, isliye worktree, venv aur Task Scheduler nahi tootte.
Shortcut hatane ke liye sirf `rmdir "<shortcut>"` (data nahi hatata). Poora hub undo: `scripts\pc\hub_undo.ps1 -DryRun` pehle.
Saboot: `docs/FOLDER_INVENTORY.csv` (size/date/class), `docs/FOLDER_JUNCTIONS.csv`, `docs/FOLDER_MOVES.csv`, `docs/WORKTREES.md`.

## Hub
| hub folder | kya hai (shortcut -> asli folder) |
|---|---|
| 1_Code\main | asli repo -> `D:\sindhu` (branch codex/trading-intelligence) |
| 1_Code\worktrees\h1_deploy | deploy worktree -> `D:\sindhu_h1` (yahin se push) |
| 1_Code\worktrees\m2_work | kaam ka worktree -> `D:\sindhu_m2` |
| 1_Code\worktrees\* (m1, g1, g2, n1, p12, p13, p2, p3, p4, s1, wtA, merge, clean, recovery) | purane prompts ke worktrees -> `D:\sindhu_<naam>` |
| 2_Releases | app APK/AAB -> `D:\sindhu_releases` |
| 3_Keys | sirf note; asli keys `D:\sindhu_keys` (kabhi nahi chhue) |
| 4_Data | `research_data`, `data`, `p12_data`, `p13_data`, `older_data`, `runtime`, `g1_run`, `g1_cache`, `p4_cache`, `p4_dev2`, `school_run`, `suites` -> `D:\sindhu_<naam>` |
| 5_Backups | `backups`, `backup_day4`, `backup_phase0`, `backup_venv_20261104` -> `D:\sindhu_backup*` |
| 6_Book | `book_folder` -> `D:\sindhu\book` (PDF yahin); `cover\` = final cover PNG yahan rakho |
| 7_Reports | `docs_m2` -> `D:\sindhu_m2\docs` (sab reports) |
| 8_Tools | `venv_stable`, `venv_data`, `venv_old`, `venv_backtest` -> `D:\sindhu_venv*` |
| 9_Archive | sach-much moved: `sindhu_m_run`, `sindhu_school_run_smoke` (kisi code ko nahi chahiye) |
| _outbox | Telegram queue (token ke bina bhejna ruka hua) |

## D: ke baaki top-level folders (jagah par, chhue nahi)
| folder | class | ek line |
|---|---|---|
| `D:\sindhu` | LIVE | asli code repo (36.7 GB: data aur kuch nested worktrees bhi) |
| `D:\sindhu_h1`, `sindhu_m2`, `sindhu_m1`, `sindhu_g1`, `sindhu_merge`, `sindhu_p3` | LIVE | worktrees jinme kaam ya uncommitted/unpushed cheezein hain |
| `D:\sindhu_g2`, `n1`, `p12`, `p13`, `p2`, `p4`, `s1`, `wtA`, `clean`, `recovery` | worktree (safe-to-close) | purane worktrees, sab deploy branch mein hain; band karne ki script: `scripts\pc\close_safe_worktrees.ps1` (aap chalaoge) |
| `D:\sindhu_keys` | LIVE | signing keys. Kabhi move/copy nahi; USB backup aapka kaam |
| `D:\sindhu_releases` | LIVE | v1.1.0 aur v1.2.0 ke APK/AAB |
| `D:\sindhu_venv_stable`, `_data`, `_bt`, `sindhu_venv` | LIVE | Python environments (scripts inke path use karti hain) |
| `D:\sindhu_research_data`, `sindhu_data`, `sindhu_runtime` | LIVE | data jo scripts padhti hain |
| `D:\sindhu_g1_run` | LIVE | 1m trades ka run output; scorecard/integrity code isko padhta hai |
| `D:\sindhu_g1_cache`, `sindhu_p4_cache`, `sindhu_p12_data`, `sindhu_p13_data`, `sindhu_older_data`, `sindhu_school_run`, `sindhu_suites`, `sindhu_p4_dev2` | REVIEW/LIVE | code ya docs inka path use karte hain, isliye jagah par |
| `D:\sindhu_backup_phase0`, `_day4`, `_venv_20261104`, `sindhu_backups` | LIVE | backups (phase0 mein sindhu.db ki asli copy 11.2 GB) |
| `D:\dev` | NOT-SINDHU | flutter/gh tools (build ke liye zaroori), chhua nahi |
| `D:\node22`, `.pnpm-store`, `freellmapi`, `agency`, `new`, `New folder (2)`, `skills` | NOT-SINDHU / REVIEW | SINDHU se alag; sirf list, kabhi nahi chhua |

Purana plan (19 Nov, 21 moves, `D:\sindhu\_ORGANIZE\`) pehle hi ho chuka hai: purane backups, `05_archives_old_versions`, `07_misc_to_sort` wagairah `D:\sindhu` ke andar hain.
Saaf karne wali bachat (aap soch kar): 13 safe-to-close worktrees ~0.6 GB; duplicate `sindhu.db` copy 11 GB (`D:\sindhu_backup_phase0` aur `D:\sindhu\data\database` mein ek-ek) - kuch bhi maine delete nahi kiya.
