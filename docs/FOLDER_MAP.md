# SINDHU folder map (FD, 22 Nov 2026)

Simple Hinglish. Pehle D: par ~49 folders + 5 text files bikhre the; ab D: ke root par **23 dikhne wale folders** hain (15 SINDHU ke, 8 SINDHU ke nahi) aur baaki 25 purane naam **chhupe shortcuts** hain. Sab kuch **ek main folder `D:\SINDHU_HUB`** mein jama hai. Kuch delete nahi hua.

## Sabse zaroori 3 baatein
1. **`D:\SINDHU_HUB` ko Explorer mein delete mat karo.** Ye 21 aur 22 Nov ko delete ho chuka hai (`docs/DELETED_FOLDERS_REPORT.md`). Ab isme asli folders hain; delete hone par bade folder Recycle Bin mein samayenge bhi nahi.
2. **`D:\sindhu_keys` (keystore) alag hai, hub mein nahi.** USB par copy karo. Iske liye jaan-boojh kar koi shortcut/junction nahi banaya.
3. Windows mein `D:\sindhu` aur `D:\SINDHU` ek hi folder hain, isliye hub ka naam `SINDHU_HUB`.

## Hub ke andar (13 folders)
| folder | kya hai / kab kaam aata hai | asli ya shortcut |
|---|---|---|
| `01_Main_Code` | main repo ka rasta | shortcut `.lnk` -> `D:\sindhu` (36 GB git repo apni jagah) |
| `02_Worktrees` | git ki alag-alag branch copies: `g2 n1 p12 p13 p2 p3 p4 recovery s1 wtA clean` | **asli** (git worktree move se aaye) |
| | `h1_deploy`, `m2_work`, `m1_mobile`, `g1`, `merge` | shortcut (`h1` se server push hota hai, `m2` mein kaam; m1/g1/merge mein badlav pade hain, isliye apni jagah) |
| `03_App_Releases` | APK / AAB / hashes (v1.2.0 latest) | shortcut -> `D:\sindhu_releases` |
| `04_Keys_PRIVATE` | sirf README: keystore kahan hai | koi shortcut nahi (safety) |
| `05_Market_Data` | candles aur research data: `data`, `older_data`, `p12_data`, `p13_data`, `research_data` | **asli** |
| `06_Research_Runs` | research run output: `g1_run`, `school_run`, `p4_dev2`, `suites` | **asli**; `sindhu_runtime` shortcut |
| `07_Backups` | chhote backups: `backups`, `backup_day4`, `backup_venv_20261104` | **asli**; 11 GB `backup_phase0` shortcut (apni jagah) |
| `08_Book` | SINDHU Book PDF (301 pages), `cover\` folder (final PNG yahan rakho) | **asli** |
| `09_Reports_and_Docs` | `run_logs` (test/research logs), `old_notes` (5 purani text files), docs ka shortcut | **asli** + shortcut |
| `10_Python_Environments` | 4 venv ke shortcuts | shortcut (venv apni jagah: scripts unke rasta pakadte hain) |
| `11_Caches_and_Temp` | `g1_cache`, `p4_cache` | **asli** |
| `12_Old_Tests_and_Experiments` | purane test-run folders (`sindhu_m_run`, `sindhu_school_run_smoke`) | **asli** (Recycle Bin se wapas copy) |
| `_outbox` | Telegram ke pending message/files (credentials aane par bhejo) | **asli** |

## D: ke root par jo ab bhi dikhta hai (aur kyun)
* SINDHU ka: `sindhu` (main repo), `SINDHU_HUB`, `sindhu_keys` (keystore), `sindhu_releases` (APK; release script isi path par), `sindhu_runtime` (chalta runtime, 75 jagah code mein hai), `sindhu_backup_phase0` (11 GB: hub delete hone par bach jaaye), `sindhu_h1` + `sindhu_m2` (abhi kaam/push ke liye khule), `sindhu_m1`, `sindhu_g1`, `sindhu_merge` (inmein uncommitted badlav; bina commit move nahi karte), 4 venvs `sindhu_venv`, `_bt`, `_data`, `_stable` (move karne se toot jaate).
* SINDHU ke nahi (chhua nahi): `.pnpm-store`, `agency`, `dev` (flutter, gh tools: SINDHU builds use karte hain), `freellmapi`, `new`, `New folder (2)`, `node22`, `skills`.
* Chhupe junctions (25): `docs/FOLDER_COMPAT.md`.

## Purana naam -> naya raasta (kuch dhoondhna ho to)
`D:\sindhu_p3` -> `D:\SINDHU_HUB\02_Worktrees\p3` (aise hi baaki worktrees). `D:\sindhu_data` -> `05_Market_Data\data`. `D:\sindhu_g1_run` -> `06_Research_Runs\g1_run`. `D:\sindhu_backups` -> `07_Backups\backups`. `D:\SINDHU_HUB\9_Archive\*.log` -> `09_Reports_and_Docs\run_logs`. Poori list: `docs/FD_MOVES.csv`, `docs/FOLDER_MOVES.csv`.

## Aage ke kaam (aap ke haath)
Jab h1/m2 sessions band hon aur m1/g1/merge ke badlav commit ho jayein, in 5 worktrees ko bhi `02_Worktrees` mein laaya ja sakta hai (`scripts/fd/hub_move.ps1` mein plan list mein jod do; pehle dry run). Venvs ko hum nahi chhedte.

## Wapas karna (undo)
`powershell -File scripts\fd\hub_undo_fd.ps1` = dry run (25/25 steps valid, kuch nahi badla). Asli undo: `-Apply` (sirf aap ke kehne par).
