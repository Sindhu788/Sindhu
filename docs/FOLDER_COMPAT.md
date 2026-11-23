# Chhupe compat junctions (FD, 22 Nov 2026)

Ye D: ke root par **chhupe (hidden) shortcuts (junction)** hain jo purane folder ke naam se ASLI (naye) folder tak le jaate hain. Kyun: purane scripts, `.claude/launch.json` (`D:/sindhu_p3/...`), research code aur data ke raste (`D:/sindhu_p12_data` ...) toote nahi.

**Dhyan:** inhe Explorer mein delete mat karo (Show hidden files mein dikhte hain). Hatane ka sahi tareeka sirf `rmdir <naam>` hai (recursive nahi). Agar galti se delete ho jaye to asli data hub mein safe rehta hai; shortcut dobara banane ke liye: `mklink /J D:\<purana naam> <naya raasta>`. Poora undo: `scripts/fd/hub_undo_fd.ps1` (pehle dry run).

| purana raasta (hidden junction) | asli folder (naya) | files | MB | kaise gaya |
|---|---|---|---|---|
| `D:\sindhu_backup_day4` | `D:\SINDHU_HUB\07_Backups\backup_day4` | 50 | 14.9 | Move-Item (same-drive rename) |
| `D:\sindhu_backup_venv_20261104` | `D:\SINDHU_HUB\07_Backups\backup_venv_20261104` | 13338 | 461.5 | Move-Item (same-drive rename) |
| `D:\sindhu_backups` | `D:\SINDHU_HUB\07_Backups\backups` | 4 | 21.2 | Move-Item (same-drive rename) |
| `D:\sindhu_clean` | `D:\SINDHU_HUB\02_Worktrees\clean` | 2187 | 44.6 | git worktree move |
| `D:\sindhu_data` | `D:\SINDHU_HUB\05_Market_Data\data` | 3560 | 1,140.4 | Move-Item (same-drive rename) |
| `D:\sindhu_g1_cache` | `D:\SINDHU_HUB\11_Caches_and_Temp\g1_cache` | 147 | 4.8 | Move-Item (same-drive rename) |
| `D:\sindhu_g1_run` | `D:\SINDHU_HUB\06_Research_Runs\g1_run` | 3198 | 1,141.3 | Move-Item (same-drive rename) |
| `D:\sindhu_g2` | `D:\SINDHU_HUB\02_Worktrees\g2` | 2103 | 49.8 | git worktree move |
| `D:\sindhu_n1` | `D:\SINDHU_HUB\02_Worktrees\n1` | 2244 | 53.7 | git worktree move |
| `D:\sindhu_older_data` | `D:\SINDHU_HUB\05_Market_Data\older_data` | 190 | 27.2 | Move-Item (same-drive rename) |
| `D:\sindhu_p12` | `D:\SINDHU_HUB\02_Worktrees\p12` | 2276 | 54.3 | git worktree move |
| `D:\sindhu_p12_data` | `D:\SINDHU_HUB\05_Market_Data\p12_data` | 8939 | 48.0 | Move-Item (same-drive rename) |
| `D:\sindhu_p13` | `D:\SINDHU_HUB\02_Worktrees\p13` | 2301 | 54.9 | git worktree move |
| `D:\sindhu_p13_data` | `D:\SINDHU_HUB\05_Market_Data\p13_data` | 326 | 1.7 | Move-Item (same-drive rename) |
| `D:\sindhu_p2` | `D:\SINDHU_HUB\02_Worktrees\p2` | 1870 | 40.8 | git worktree move |
| `D:\sindhu_p3` | `D:\SINDHU_HUB\02_Worktrees\p3` | 2214 | 48.1 | git worktree move |
| `D:\sindhu_p4` | `D:\SINDHU_HUB\02_Worktrees\p4` | 1944 | 47.9 | git worktree move |
| `D:\sindhu_p4_cache` | `D:\SINDHU_HUB\11_Caches_and_Temp\p4_cache` | 147 | 4.8 | Move-Item (same-drive rename) |
| `D:\sindhu_p4_dev2` | `D:\SINDHU_HUB\06_Research_Runs\p4_dev2` | 14 | 0.7 | Move-Item (same-drive rename) |
| `D:\sindhu_recovery` | `D:\SINDHU_HUB\02_Worktrees\recovery` | 1314 | 11.3 | git worktree move |
| `D:\sindhu_research_data` | `D:\SINDHU_HUB\05_Market_Data\research_data` | 16 | 2.4 | Move-Item (same-drive rename) |
| `D:\sindhu_s1` | `D:\SINDHU_HUB\02_Worktrees\s1` | 2191 | 52.0 | git worktree move |
| `D:\sindhu_school_run` | `D:\SINDHU_HUB\06_Research_Runs\school_run` | 224 | 112.3 | Move-Item (same-drive rename) |
| `D:\sindhu_suites` | `D:\SINDHU_HUB\06_Research_Runs\suites` | 52 | 0.6 | Move-Item (same-drive rename) |
| `D:\sindhu_wtA` | `D:\SINDHU_HUB\02_Worktrees\wtA` | 2206 | 46.1 | git worktree move |

Total: 25 folders, 53055 files, 3.49 GB (move se pehle aur baad ginti barabar nikli; mover aisa na ho to ruk jaata hai).
