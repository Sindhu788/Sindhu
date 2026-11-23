# SINDHU runbook - symptom -> check -> fix (copy-paste)

Facts: Cloud = Render service `Sindhu-cloud--1` (srv-dabhrd8jo6nc739e08k0), URL https://sindhu-cloud-1.onrender.com, deploys on every push to `codex/trading-intelligence`, DB = Neon Postgres. Local = `D:\sindhu_runtime\start_local.cmd` (port 8420, safe mode). Rollback tag: `pre-recovery-backup` (= c223070, OLD Codex scanner - last resort only). Never paste tokens or DB URLs into chats or docs.
**Update 8 Nov 2026 (V4):** the Cloud database is **Supabase** Postgres since 7 Nov 2026; every "Neon" below is history (Neon was the database until 6 Nov 2026). Live gates: H1 `259a29f`, H2 `28ba1b5`, H3 `115b950` (newer: docs/MASTER_PLAN_V4_STATE.md).

## 0. Cloud band ho to kya karna hai (V4 A4, Hinglish, step by step)
Likha: 8 Nov 2026, 18:45 UTC (23:45 PKT). Sab kuch tum khud kar sakte ho, Claude/Codex ki zaroorat nahi. Koi password ya token kisi chat, screenshot ya document mein mat daalna. **Ek waqt mein ek hi cheez badlo**, phir check karo.

**Step 1 - Kya sach mein band hai? (2 minute)**
1. Phone ya laptop par kholo: `https://sindhu-cloud-1.onrender.com/health`
2. `{"status":"ok"}` dikhe = Cloud chal raha hai. Masla shayad engine OFF hai ya Telegram (neeche Step 6 aur section 1).
3. Page 30-60 second ghoomta rahe = server so raha tha (free plan 15 minute baad sota hai). **1 minute ruko, phir dobara kholo.** Ab ok aaye to sab theek hai.
4. Dobara bhi error / "Service Unavailable" / bilkul na khule = band hai. Step 2 par jao.

**Step 2 - UptimeRobot dekho (1 minute)**
1. uptimerobot.com -> login -> SINDHU wala monitor.
2. "Down" kab se hai, yeh time note karo (UTC aur PKT dono; PKT = UTC + 5 ghante).
3. Monitor khud "Paused" ho to **Resume** karo - is wajah se server so jata hai.
4. Monitor ka URL `https://sindhu-cloud-1.onrender.com/health` aur keyword `ok` hona chahiye.

**Step 3 - Render dashboard ke Events aur Logs (5 minute)**
1. dashboard.render.com -> login -> SINDHU service (URL sindhu-cloud-1.onrender.com; purane docs mein naam `Sindhu-cloud--1`).
2. **Events** kholo. Sabse upar wala deploy dekho:
   - `Deploy live` = deploy theek; masla kahin aur (Step 4).
   - `Update failed` / `Build failed` = naya deploy fail hua; Render pichla version chalata rehta hai. Step 5 (rollback) dekho agar site phir bhi band ho.
   - Bahut saare "Instance restarted" / "Server unhealthy" = crash loop. Step 4.
3. **Logs** kholo (Live tail), aakhri 15-30 minute. In lafzon ko dhoondo (search box):
   | Log mein dikhe | Matlab | Kya karna |
   |---|---|---|
   | `password authentication failed` | DATABASE_URL ka password galat / badal gaya | Step 6 (DB check); `docs/SECRETS_ROTATION.md` section 4 |
   | `quota`, `exceeded`, `too many connections` | database ki limit | Step 6 |
   | `Killed`, `out of memory`, `[memory-guard]` 450 se upar | memory khatam (512 MB) | Step 4 (restart); baar baar ho to Step 7 (assistant) |
   | `Application startup failed`, `Traceback`, `ModuleNotFoundError` | code ya deploy ka masla | Step 5 (rollback) |
   | `Staying OFF` | server theek, engine band | login -> System page -> **Start** |
   | kuch bhi nahi, sirf `scan finished: complete` | Cloud chal raha hai | masla browser/internet ka; Step 1 dobara |

**Step 4 - Restart (2-4 minute)**
1. Render -> SINDHU service -> upar dayen **Manual Deploy** -> **Restart service** (ya "Deploy latest commit"; Render menu ke exact naam badal sakte hain - NOT VERIFIED). Koi env variable mat chhuo.
2. Events mein `Deploy live` ka intezaar (2-4 minute).
3. `/health` dobara kholo -> `{"status":"ok"}`. Login karo -> System page: engine "Chal raha hai"; nahi to **Start** dabao.
4. 15 minute baad Logs mein `scan finished: complete` aana chahiye.

**Step 5 - Pichle deploy par wapas (rollback) - jab naya deploy ke baad se band hai**
1. Render -> SINDHU service -> **Events** -> pichla deploy jo `Deploy live` tha aur theek chal raha tha (uska commit id note karo; known good: H3 `115b950`, H2 `28ba1b5`, H1 `259a29f`).
2. Us deploy par **Rollback** (ya ⋯ menu -> "Rollback to this deploy") -> Confirm.
3. 2-4 minute ruko -> `/health` -> ok. Login -> engine chal raha hai?
4. Note: agla git push phir naya deploy karega. Isliye assistant ko batao (Step 8) ki kaunsa commit kharab tha. Detail: `docs/ROLLBACK.md`.

**Step 6 - Database check (Supabase, 3 minute)**
1. supabase.com -> login -> SINDHU project.
2. Project ka status "Active / Healthy" hona chahiye. "Paused" ho to **Restore / Resume project** dabao (free project lambe waqt use na ho to pause ho sakta hai), 2-5 minute ruko, phir Render par Step 4 (restart).
3. **Reports / Usage**: Database size 500 MB se kam? 80% (400 MB) se upar ho to backup lo (`tools\backup_cloud.py`) aur assistant se puraane data ko safai ka plan banwao - khud kuch delete mat karo.
4. Agar tumne (ya kisi ne) DB password abhi badla tha: Render ka `DATABASE_URL` naye password wala hona chahiye - `docs/SECRETS_ROTATION.md` section 4 bilkul waise karo.

**Step 7 - Abhi bhi band? Assistant se madad (kaunsa HANDOVER prompt)**
| Haal | Prompt (copy-paste poora code block, kisi bhi coding assistant mein) |
|---|---|
| Cloud band, upar ke steps se theek nahi hua | `docs/HANDOVER/PROMPT_2_FIX_CLOUD_DOWN.md` |
| Naye deploy ke baad toota, ya library update chahiye | `docs/HANDOVER/PROMPT_5_SAFE_UPGRADE.md` (part C = deploy + rollback) |
| Pichla kaam adhoora reh gaya tha | `docs/HANDOVER/PROMPT_1_RESUME.md` |
| Sab chal raha hai, sirf hafte ka haal chahiye | `docs/HANDOVER/PROMPT_4_WEEKLY_REVIEW.md` |
Assistant ko yeh do: kab se band (UTC + PKT), Events mein kya likha, Logs ki 5-10 lines (password/token/URL wali line ho to us hisse ko `***` kar do). Assistant ko kabhi Render/Supabase ka password mat do; Render/Supabase ki settings tum khud badloge, woh sirf steps likhega.

**Step 8 - Baad mein likh do**
`docs/OWNER_TODO.md` ke end mein ek line: tareekh, time (UTC + PKT), kya hua, kya kiya. Agle assistant ke liye kaam aayega.

## 1. No signals in Telegram
1. `curl https://sindhu-cloud-1.onrender.com/health` must say `"status":"ok"` and `"engine_running":true`. If the first call hangs ~40 s it was asleep (see 3).
2. Render -> Logs, search `Public signal delivery`: `READY` is good; `BLOCKED by:` lists every reason (dry-run, safe-start, owner, token, channel, master/auto send).
3. Search `paper-trading]`: `Restoring to ON` and `engine started` must appear after every restart. If `Staying OFF`: Neon `paper_trading_settings.engine_enabled` is false -> start it again in the dashboard (Paper Trading -> Start).
4. Ask the system why: `GET /api/ops/why?coin=BTC&hours=6` (logged in) shows each decision, the gate that stopped it and the data age; `/api/ops/why-summary` counts by gate. "0 qualified" with reasons such as `No entry rule matched` or the Wilson/confluence gates is NORMAL - the system never forces a signal.
5. Only Profitable and Challenge strategies may send; Losing-group strategies trade but never send.
6. Telegram itself: `telegram_message_log` rows with `success=0` and the `error` text ("already sent a long ... within 15 minutes" = duplicate guard, "too stale" = freshness gate, "Public delivery blocked" = owner guard).

## 2. Stale data (`Stale closed market candles rejected` in the log)
1. The warning names `exchange:symbol:role timeframe`, the last closed candle and its age. Compare with the clock.
2. Cloud uses OKX (Binance and Bybit are blocked from Render). OKX returns at most ~300 candles per request; `data_engine/live_candles.py::_fetch_range` pages until now (fixed 3 Nov). If the last candle is days old for ALL coins the exchange is unreachable (look for `exchange-failover ... unavailable`). If one coin only, that pair may be delisted or illiquid.
3. The guard must never be loosened. The owner chat gets "market data stale" after 5 consecutive bad minutes (needs `personal_chat_id` in Telegram settings).

## 3. Render service asleep (free plan, idle 15 min)
- Symptom: first request ~40 s, dashboard says "Server waking up, retrying...", no scans while asleep.
- Fix: external pinger on `/health` every 1-5 min (docs/OWNER_TODO.md section K) or a paid plan. The GitHub keep-alive workflow does NOT run (default branch is `main`).

## 4. Database unreachable (Neon)
1. `/health` still answers (it does not use the DB). Dashboard pages and scans error; the owner chat gets "database is unreachable".
2. Neon console, project `snowy-hall-06890228`: compute suspended (wakes on connect), storage vs plan limit, password rotated without updating Render `DATABASE_URL`.
3. Size: `GET /api/paper-trading/health-check` shows "Database size"; the app warns at 80 %. Scan receipts and decision traces are pruned to 7 days automatically.

## 5. Telegram not sending although READY
1. Bot token revoked or changed? Render env `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ID`; the bot must be an admin of the channel.
2. Rate limit (10/hour default), silent hours, `master_send_enabled`, `auto_send_enabled` (dashboard -> Telegram settings).
3. Proxy: Cloud normally needs none. A dead proxy gives "failed after 3 attempts".

## 6. Token conflict (409 Conflict / duplicate messages)
Two processes using one bot token. See docs/OWNER_TODO.md section L. Suspend the old Render services that use the same token. Local must stay `SINDHU_PUBLIC_SIGNAL_OWNER=disabled`.

## 7. Roll back a bad deploy
```bash
git checkout codex/trading-intelligence
git revert -m 1 <bad merge commit>
git push origin codex/trading-intelligence      # auto-deploys the previous tree; never force-push
```
Alternatives: Render dashboard -> Manual Deploy -> choose the previous deploy. Last resort: tag `pre-recovery-backup` (old shared-scanner build: NO signals).

## 8. Local app down
```bat
D:\sindhu_runtime\start_local.cmd
D:\sindhu_runtime\stop_local.cmd
```
Opens http://127.0.0.1:8420 in safe mode. Log: `D:\sindhu_runtime\server.log`. LAN access needs a Windows Firewall inbound rule for TCP 8420. Local never sends Telegram and never scans (by design).

## 9. Backup and restore (tested 4 Nov 2026: 45 tables, 10,377 rows, 0 mismatches)
```bat
rem backup: read-only on Neon, new timestamped folder, auth tables and candles skipped
D:\sindhu_venv\Scripts\python.exe scripts\backup_cloud_export.py D:\sindhu_backup_phase0
rem restore TEST into a throwaway SQLite (refuses to overwrite; exit code 0 only if every table count matches)
D:\sindhu_venv\Scripts\python.exe scripts\restore_export_to_sqlite.py D:\sindhu_backup_phase0\cloud_export_<stamp> D:\sindhu_runtime\restore_test\restored_<stamp>.db
rem local DB + config: stop the app, then copy D:\sindhu\data\database\sindhu.db and D:\sindhu\data\config\*
```
Restoring INTO Neon is deliberately not scripted (needs a human decision). Reset paper balance with `scripts/reset_paper_balance_to_target.py` (dry-run by default, archives trades, never deletes).

## 10. Weekly routine
docs/WEEKLY_REVIEW.md. Quick health: `/api/ops/warnings`, `/api/ops/settings-parity`, `scripts/weekly_scorecard.py`.

## 11. Local app will not start: "DLL load failed ... Application Control policy has blocked this file"
Seen 4 Nov 2026: Windows blocked a pandas DLL inside D:\sindhu_venv (a force-reinstall did not help; a venv under C:\Users\sindh\AppData\Local\Temp worked). Short-term: D:\sindhu_runtime\start_local_tmpvenv.cmd starts the app with the working venv (that venv lives in a temporary folder and may disappear). Permanent fix: create a new venv under C:\Users\sindh\sindhu_venv (python -m venv, then pip install -r requirements.lock.txt) and point start_local.cmd at it, or ask Windows Security > App & browser control (Smart App Control) to allow the folder.

UPDATE 4 Nov: a second fresh venv at C:\Users\sindh\sindhu_venv was blocked the same way ("DLL load failed ... Application Control policy"), so the cause is Windows Smart App Control / App Control reputation blocking newly installed unsigned DLLs, not the folder. Only the venv created earlier in the session temp folder still loads. Owner action: Windows Security > App & browser control > Smart App Control (set to Off or Evaluation) or add an allow rule, then recreate the venv and use start_local.cmd. Until then the local app depends on start_local_tmpvenv.cmd (temporary folder, may vanish after a reboot or cleanup).

## 12. Scans, receipts and the sleep-aware alerts (added 4 Nov 2026, Day 3)
**Where to look when "no scan receipts"**
- Log lines (Render -> Logs): `scan phase exchange+symbols`, `scan phase shortlist`, `scan finished: <outcome>, N coins, E errors, Ns`, and after a cut-off `previous scan was interrupted: ...`.
- DB (Neon): `paper_scan_log` (one row per scan; `outcome` = complete / partial / error / blocked / **interrupted**), `paper_scan_heartbeat` (ONE row `current`: phase, coin i/N, last update; `phase='idle'` means no scan is running). Receipts older than 7 days are pruned.
- `interrupted` = the process was stopped, slept or redeployed in the middle of a scan. It is not an error count and does not trigger the "error spike" alert.

**Housekeeping during long scans.** The 60 s Telegram fresh-signal sweep, the owner watchdog, reconciliation and the DB guard now also run from inside the coin loop (at most once a minute), not only after a whole scan. Their intervals and gates are unchanged.

**Owner alerts are sleep-aware** (owner chat only, rate limited):
| Situation | Behaviour |
|---|---|
| Instance was asleep and just woke (process age < 10 min, or a gap > 3 min between watchdog runs = process was frozen) | `scanner_stalled` and `stale_data` stay quiet during the 10 min grace; cold caches are expected |
| Engine running, no scan progress (no finished scan, no coin progress, no start) for > 20 min (`SINDHU_SCAN_STALL_MIN`) | ALERT "engine is running but showed no scan progress for N min", with "no external pinger seen" or "last external ping N min ago" |
| A long cold scan that is still moving coin by coin | NOT an alert (progress counts) |
| Stale candles for 5 checks in a row after the grace | ALERT, then one RECOVERED message after 2 clean checks |
| "Server restarted" | at most once every 6 h (a free instance restarts on every wake) |
Alerts need `personal_chat_id` (docs/OWNER_ALERTS_SETUP.md); nothing is ever sent to a public channel.

**Is the external pinger working?** `GET /api/ops/pinger` (logged in) shows `pinger_active`, `seconds_since_last_external_ping`, `average_gap_seconds`. Counters live in memory and restart with the process. Render's own health probe is counted separately (it does not keep the service awake). `/api/ops/warnings` shows a `no_pinger` warning when none is seen after the process has been up 15 min.

## 11b. Local app: permanent venv and supervisor (Day 3, 4 Nov 2026)
What was tried, in order: (a) COPY of the working venv to a permanent path -> **works**: `D:\sindhu_venv_stable\Scripts\python.exe` imports pandas/numpy/fastapi without the Application Control block (Windows judged the already-trusted files the same at the new path; a freshly pip-installed venv is still blocked, see section 11). Backup of the original: `D:\sindhu_backup_venv_20261104`. (b) signed Python distribution: not needed. (c) WSL2/Docker: not installed (WSL says "not installed", docker not found) - not used. No Smart App Control / Defender setting was touched. Limits: the copy has no `psycopg2` (not needed for the local SQLite app); `pip install` of NEW packages into it may be blocked again.
Commands (copies of the scripts are in `scripts/local_runtime/`):
```bat
D:\sindhu_runtime\start_supervised.cmd   rem start app under the supervisor (health check every 30 s, restart after 3 failures)
D:\sindhu_runtime\start_local.cmd         rem start without supervisor (foreground)
D:\sindhu_runtime\stop_local.cmd          rem stop supervisor and app
```
Logs: `D:\sindhu_runtime\server.log` (app), `supervisor.log`. Above 20 MB a log is moved to `logs_archive\` (archived, never deleted).
Safety: the local app can never publish public signals - four independent blocks (checked 4 Nov): `SINDHU_PUBLIC_SIGNAL_OWNER=disabled`, `SINDHU_SAFE_START=1`, `SINDHU_TELEGRAM_DRY_RUN=1`, and the local Telegram settings have no bot token, no channel id and master send OFF. The supervisor kills (and does not restart) an app whose /health does not say `safe_start: true`.
Forced-restart test (4 Nov 14:32 local): listener killed -> supervisor log `health check failed (1/3)`, `app exited with code 1`, `started app pid ...` -> /health ok again ~3 min later.

## 13. Backup and restore commands (verified 4 Nov 2026)
```bat
rem 1. read-only export of the Cloud database into a NEW timestamped folder (login tables and candle tables are skipped)
D:\sindhu_venv_stable\Scripts\python.exe scripts\backup_cloud_export.py D:\sindhu_backup_day4
rem 2. throwaway restore test (refuses to overwrite; exit code 0 only if every row count matches)
D:\sindhu_venv_stable\Scripts\python.exe scripts\restore_export_to_sqlite.py D:\sindhu_backup_day4\cloud_export_<stamp> D:\sindhu_runtime\restore_test\restored_<stamp>.db
```
(The scripts need the `psycopg` package; on 4 Nov they were run with the scratch venv, which has it. The Neon connection string is read from `data/config/neon_runtime_connection.json` on this PC; it is never printed or committed.) Result 4 Nov: 51 tables exported, 49 restored, 0 mismatches, 11,909 rows.
**Automating it safely:** a weekly Windows Task Scheduler job (user level, no admin) that runs step 1 into `D:\sindhu_backup_<date>` and then step 2; keep the connection string only in that one local file (never in the task, a script argument or the repo); keep at least the last 4 backups; check that the restore step exits with code 0. Neon also keeps its own point-in-time history (plan limits NOT VERIFIED).

## 14. Day 4 operational notes
- Postgres connections are pooled (max 4 idle, rolled back on return, checked after 30 s idle, retired after 4 min). Switch off with the Render env var `SINDHU_PG_POOL=0`. Counters: `db_backend.pool_stats()`.
- Candle prefetch: `SINDHU_PREFETCH_WORKERS` (default 4; use 2 or 0 if the log shows `[exchange-retry]` lines with RateLimitExceeded).
- Memory guard: `SINDHU_MEM_SOFT_MB` (400) and `SINDHU_MEM_HARD_MB` (450); log lines start with `[memory-guard]`.
- Log lines to read after a deploy: `scan phase ...`, `concept memo this scan: N hits`, `scan finished: ... Ns`, `[exchange-retry] ...`, `[live-candles] REFETCH ...`, `scan shows no progress for Ns; engine thread is at: ...`.


## 11c. Local app "not opening" - plain-language guide (Day 5, 4 Nov 2026)
**Quick fix: double-click `D:\sindhu_runtime\OPEN_SINDHU.cmd`.** It starts SINDHU if it is not running, waits up to 3 minutes (the first start takes 40-80 s because it loads the data libraries) and opens http://127.0.0.1:8420 in your browser. Running it twice is safe: it says "already running".

**Why it stopped opening (found on 4 Nov):**
1. *The app died when the Claude/terminal session that started it ended.* Programs started from a session are closed with it. The new launcher `launch_detached.py` starts the supervisor detached, so closing the terminal no longer stops it. (Verified: the supervisor's parent process is gone and the supervisor keeps running. A computer RESTART still stops it - see "start automatically" below.)
2. *The address you used changed.* The laptop's WiFi address is given out by the router and changed from 192.168.1.111 to 192.168.1.113. Use `http://127.0.0.1:8420` on the laptop itself. From a phone you need the CURRENT address (`ipconfig` -> IPv4) AND a Windows Firewall rule for TCP port 8420 (none exists; I did not add one - it is a security setting).
3. *Slow start looks like "not opening".* Ready after 56 s on 4 Nov; the supervisor now waits for the app instead of counting a failure during start-up.

| Symptom | Check | Fix |
|---|---|---|
| Page does not open | `curl http://127.0.0.1:8420/health` or open it in the browser | double-click OPEN_SINDHU.cmd |
| Still not after 3 minutes | last lines of `D:\sindhu_runtime\supervisor.log` and `server.log` | "another supervisor is already running" = it IS running, wait; "UNSAFE" = the app refused to run (local must stay in safe mode) |
| Port in use by something else | `netstat -ano | findstr :8420` | close that program, or run `D:\sindhu_runtime\stop_local.cmd` and start again |
| Want to stop it | - | `D:\sindhu_runtime\stop_local.cmd` |

**Tested 4 Nov:** normal start 56 s; forced kill of the app -> back in 52 s (supervisor restarts it); starting a second time -> "already running", no duplicate supervisor, one listener; start from the documented command works. **Laptop sleep/wake: NOT VERIFIED** (I cannot suspend the laptop from here; the supervisor only loops on timers, so it should simply carry on after wake - check once yourself by closing the lid for a minute).
**Start automatically at Windows login (owner step, not done by me):** press Win+R, type `shell:startup`, and put a shortcut to `D:\sindhu_runtime\OPEN_SINDHU.cmd` in that folder. This is a normal per-user setting; I left it to you because it is a persistent system change.

## 11d. Local app resilience test (Day 6, 5 Nov 2026) - what was actually tried
| Scenario | Result |
|---|---|
| Normal start with the documented launcher (`OPEN_SINDHU.cmd` = `launch_detached.py --wait`) | ready in **14 s** (app had been dead since the previous work session) |
| Start it a second time while it runs | prints "already running", **no second instance** (process tree: one supervisor, one server) |
| Forced kill of the server process | the supervisor restarted it; healthy again after **22 s** |
| Laptop sleep and wake | **NOT VERIFIED** - not tested unattended (it would suspend this session and the downloads). When the laptop wakes, just double-click `OPEN_SINDHU.cmd`; it starts the app only if it is not running |
| The app after the working session / PC restart | it does NOT start by itself after a PC restart (no scheduled task by design); double-click `OPEN_SINDHU.cmd` |

## 12. Candle data upkeep (Day 7, 5 Nov 2026) - for the owner
**What it is:** the candle files live in `D:\sindhu_data` (not in git, never deleted by any script). Binance publishes yesterday's candles a few hours after midnight UTC; the update downloads only what is missing.
**State on 5 Nov 2026 (verified today):** 748 files, 24,587,700 rows, every file re-hashed: 0 mismatches. Files up to 4 Nov 2026 for 48 of 50 coins; 2 coins' 4 Nov file was not yet published ("pending", it is asked for again next time).
**See what an update would do (no download, no change):**
```bash
D:\sindhu_venv_bt\Scripts\python.exe -m data_platform.run_download --dry-run
```
**Run the update now (about 1 minute for one day):**
```bash
D:\sindhu_venv_bt\Scripts\python.exe -m data_platform.run_download --workers 2
```
**Check everything is intact (re-hashes every file, about 10 seconds):**
```bash
D:\sindhu_venv_bt\Scripts\python.exe tools\verify_dataset.py
```
The result prints `"verdict": "PASS"` and writes a new report file in `D:\sindhu_data\manifest` (never overwrites). Note: the file `full_verify_20261105_135538.json` is INVALID (written while my path lookup was wrong; it falsely says all files are missing); the next one, `..._135727.json`, is the real result.
**Make it run every day by itself (Windows Task Scheduler, you do this once, about 3 minutes):**
1. Press the Windows key, type `Task Scheduler`, open it.
2. Right side: click `Create Basic Task...`. Name: `SINDHU daily candles`. Next.
3. Trigger: `Daily`, start time `06:30` (Pakistan time is fine; Binance files for yesterday are ready by then). Next.
4. Action: `Start a program`. Program/script: `D:\sindhu_venv_bt\Scripts\python.exe`. Add arguments: `-m data_platform.run_download --workers 2`. Start in: `D:\sindhu_clean`. Next, then Finish.
5. Open the new task, `Properties`: tick `Run whether user is logged on or not` is NOT needed; keep the default. On the `Conditions` tab, tick `Wake the computer to run this task` only if you want it to run while the laptop sleeps.
6. To test: right-click the task, `Run`. Then look at `D:\sindhu_data\logs` (newest file) for the last lines.
If a day is missing, nothing breaks: the next run fetches it. Files that Binance has not published yet are NOT recorded as missing any more (fixed on 5 Nov 2026), so an early run cannot leave a permanent hole.
**Second copy (done 5 Nov 2026):** `C:\sindhu_data_copy_20261105` (dataset + manifests, 1.0 GB, re-hashed: PASS, same 24,587,700 rows). To refresh it: copy the folder again into a NEW folder name with the new date (never into the old one):
```bash
robocopy D:\sindhu_data C:\sindhu_data_copy_YYYYMMDD /E /COPY:DAT /XD experiments logs candidates
```
Keep one copy on a different physical disk or cloud drive too; C: and D: on this laptop may be partitions of the same disk (NOT VERIFIED).

## 11e. Local app resilience, second round (Day 7, 5 Nov 2026) - what was tried
| Scenario | Result (measured) |
|---|---|
| Start with the documented command (`OPEN_SINDHU.cmd` = `launch_detached.py --wait`) | ready in 14 s (Day 6) and again today |
| Start it a second time while it runs | prints "already running"; process tree shows ONE supervisor and ONE server (each is a launcher stub plus its child) |
| Forced kill of the server process | back in **34 s** today (22 s on Day 6); still one instance |
| **Does the app keep running after a work session ends?** | **NO.** `D:\sindhu_runtime\supervisor.log` shows a fresh "supervisor started" at the start of every session (4 Nov 14:30, 15:45, 17:53, 23:50; 5 Nov 08:43, 10:58) with nothing in between: the app was dead each time. Programs started from inside the assistant's session are stopped when the session ends, even with the detached launcher |
| Laptop sleep and wake | **NOT VERIFIED.** The laptop did sleep and wake six times in two days (Windows power log), but I did not put it to sleep on purpose: unattended, nothing would wake it again. Normal Windows behaviour is that programs survive sleep; the app is expected to continue, but this was not proven |
**What this means for you:** the local app only runs when YOU start it. Double-click `OPEN_SINDHU.cmd` (on the Desktop or in `D:\sindhu_runtime`) and keep that window; programs you start yourself are not stopped by the assistant. After a PC restart or a sleep that confuses it, double-click it again: it never starts a second copy.

## 8. Neon quota exceeded (seen 6 Nov 2026 17:32 UTC)
- Symptom: Cloud `/health` times out; Render shows the service restarting; log: `psycopg2.OperationalError ... Your account or project
  has exceeded the quota`; a deploy ends as `update_failed` ("Application startup failed").
- Check: console.neon.tech -> Billing / Usage (which quota, reset date).
- Fix (owner): wait for the reset or upgrade the plan. No code change helps; the app recovers by itself once Neon accepts connections.
  Then redeploy the latest tested commit if a deploy failed meanwhile.

## 9. New dashboard (master plan V2)
- `/` = new app (Home, Trades, Strategies, Backtests, Settings, System); `/legacy` = the old dashboard, unchanged.
- Footer `build <commit>-<hash>` = which design is live. Old CSS/JS can no longer stick: every file URL carries its content hash.
- Login problems: `owner` + DASHBOARD_PASSWORD always works; reset the saved account with `python -m tools.reset_dashboard_user`.
- System page: trading state, memory, scans, database round trip (`[db-latency]`), stage timing, refetch queue, log lines per hour.

## 10. Local start and troubleshooting (Login V3, 7 Nov 2026)
Start: double-click `D:\sindhu_runtime\start_local.cmd` (git copy: `ops/local/start_local.cmd`). It runs `tools/start_local.py`, which:
- opens nothing twice: if http://127.0.0.1:8420/health already answers it only opens the browser;
- starts `web_main.py` from `D:\sindhu_clean` in safe mode (forced: SINDHU_SAFE_START=1, public signals disabled, Telegram dry run),
  output to `D:\sindhu_runtime\server.log`, prints dots while waiting (cold start ~70 s, warm ~15 s);
- always uses the local SQLite data in `D:\sindhu\data`: `DATABASE_URL` is removed for the child process, so Neon down / over quota
  never stops the laptop app (`SINDHU_LOCAL_ALLOW_POSTGRES=1` opts out on purpose);
- prints `SINDHU running at http://127.0.0.1:8420` and opens the browser; on failure prints `SINDHU did NOT start.` + one plain reason.

| Message in the window | Meaning | Fix |
|---|---|---|
| `port 8420 is used by another program` | something else listens on 8420 | `D:\sindhu_runtime\stop_local.cmd`, or restart Windows |
| `A Python package is missing: <name>` | the venv is incomplete | section 11 / 11b (permanent venv `D:\sindhu_venv_stable`) |
| `tried to use the cloud database (Neon)` | `SINDHU_LOCAL_ALLOW_POSTGRES=1` is set with a Neon URL | remove that variable |
| `database file is locked` | another SINDHU process holds the SQLite file | `stop_local.cmd`, start again |
| `Windows refused access` | a file is open elsewhere or blocked | close other SINDHU windows; section 11 (Smart App Control) |
| `did not answer in time` | start took > 4 min | read the end of `server.log` |
| window shows only the title, nothing else | an OLD start_local.cmd (before 7 Nov) | copy `ops/local/start_local.cmd` to `D:\sindhu_runtime\` (old copy kept as `start_local.cmd.bak_v2`) |

Root cause of "only a terminal window appears" (7 Nov): the old cmd sent all output to server.log and set SINDHU_OPEN_BROWSER=0, so the
app started (after ~70 s) but the window stayed empty and no browser opened.

Since Login V3, `/health` says only `{"status":"ok"}` to everyone except this computer (loopback also gets `safe_start`, used by
`supervise_local.py`). `/health/details` needs a signed-in session; `ops/soak/soak_monitor.py` and `tools/parity_check.py` sign in
when `SINDHU_MONITOR_USER` / `SINDHU_MONITOR_PASSWORD` are set in the shell (never written to a file).
Password reset: only `python -m tools.reset_dashboard_user --list / --reset <name> [--cloud]`; the sign-in page has no reset help.

## 11. Workload split: Cloud vs laptop (master plan V3 S8, verified 8 Nov 2026)
| Runs on | What | Evidence |
|---|---|---|
| Cloud (Render free, 512 MB) | live scan + paper engine, MAIN_WALLET, Telegram (owner chat; public OFF), dashboard, self-check (DB latency hourly, clock drift 5 min), daily report, cloud-sync snapshot | `cloud_runtime/app.py` lifespan |
| Laptop | backtests, walk-forward, evolution, research/strategy imports, parity and equivalence tools, the 10 new strategies' background jobs | `sindhu_web/server.py` (full app; SAFE_START keeps the engine off on the laptop) |
Check (8 Nov): importing `cloud_runtime.app` loads none of `backtest_engine.runner/optimizer`, `evolution_engine.engine`, `automation_pipeline`, `data_platform`, and the Cloud app has no backtest/evolution/pipeline/research/import routes.
How results reach Cloud: (1) strategy on/off rows live in the Cloud database (`paper_strategy_config`; restored 8 Nov from the laptop list with the owner's approval);
(2) `paper_trading/strategy_sync.py` push endpoint (machine-to-machine, its own secret header; no secret is stored in the repo);
(3) the validation status is shown read-only. Gap: there is no automatic "promote a validated strategy to Cloud" step - by design promotion to the MAIN_WALLET is the owner's one-click decision.

## 12. Backups (master plan V3 X18, 8 Nov 2026)
VERIFIED (Supabase docs, Database Backups): automatic daily backups only on Pro/Team/Enterprise; free projects must export themselves.
Mechanism: `GET /api/backup/export` (login required) -> zip of JSON lines (allow-listed tables; never auth tables, sessions, tokens or
other cloud_settings rows). Weekly download: `tools/backup_cloud.py` (password typed or from the shell, never stored) to
`D:\sindhu_backups`, newest 8 kept, archive verified. Restore test: `tools/restore_test.py <zip>` into a throwaway SQLite file
(row counts must match). Never restore into the live Cloud database without a plan. Local SQLite: existing weekly local backup (section 9).
Optional second mechanism (owner decision): `pg_dump` with the pooler URL in a local-only environment variable that Claude never reads.

## 13. V3 features: what they are and what to do (master plan V3 O5, 8 Nov 2026)
Evidence for every statement is in docs/MASTER_PLAN_V3_STATE.md. Things not yet verified on the live Cloud are marked NOT VERIFIED.

### 13.1 Tiered scan (S1) and closed-candle guard (D1)
- What: each strategy is evaluated once per closed bar of its entry timeframe; other roles (bias, analysis) are reused from a candle-close memo (`paper_trading/candle_memo.py`). Test: identical candidates ON vs OFF in 160 replayed scans, 83 % of evaluations reused. Only closed candles are ever used (`market_data_guard`, `tests/test_closed_candle_guard.py`).
- Switch off if candidates look wrong: environment variable `SINDHU_TIERED_SCAN=0` (the owner changes it in Render, one variable at a time; it restarts the service). Bias -> armed -> entry gating is NOT done yet (state file, S1).
- Check: log line `scan finished: complete ...` and its duration (about 24 s after the H1 deploy).

### 13.2 Gates (new entry gates, all stricter-only)
- Data quality (D2, `paper_trading/data_quality.py`): coin status OK / DEGRADED / BLOCKED; new entries for a BLOCKED coin are rejected. One log line per status change.
- Feed guard (X03, `paper_trading/feed_guard.py`): after max(180 s, one candle) without fresh closed data, entries pause ("Data delayed, entries paused."), auto-resume after 2 fresh checks; stops are still managed.
- Clock drift (X04, `data_engine/clock_drift.py`): checked every 5 min, shown in `/health/details`.
- Wallet caps (8 Nov): portfolio heat 4 %, cluster cap 2 % (stricter only).
- Always-on rules unchanged: freshness 15 min / 0.5 % / 60 s, daily loss -5 %, 15 % position cap, $5 minimum, 4 open positions, kill switch.
- Why was a trade not taken? `GET /api/ops/why?coin=BTC&hours=6` (logged in), and `tools/explain_decision.py` for the stored decision snapshot (`_repro`).
- Never loosen a gate to get more trades.

### 13.3 Reports and the edge report
- Daily report (`paper_trading/daily_report.py`, sent to the owner chat by a scheduler thread), weekly and monthly reports, drift report, honest edge report (`paper_trading/edge_report.py`: shows NOT VERIFIED where unmeasured, never rounds up). API in `sindhu_web/api/reports_v3.py`.
- If no daily report arrives: search the Render log for `daily report`; check `OWNER_CHAT_ID` is set and press the Settings test alert. Whether the live daily/weekly reports run is step O2 (still TODO in the state file): NOT VERIFIED.
- Numbers are paper results and do not predict anything.

### 13.4 Backups (X18) - free Supabase has NO automatic backups
- Weekly: `D:\sindhu_venv_stable\Scripts\python.exe tools\backup_cloud.py` (log in with the dashboard password when asked; it is not stored). Output in `D:\sindhu_backups`, newest 8 kept, archive verified. The export contains no passwords, sessions or tokens.
- Test a backup: `tools\restore_test.py <zip>` into a throwaway SQLite file; row counts must match. Never restore into the live database without a plan.
- A live restore test on a real Cloud export is NOT VERIFIED (waits for the deployed export endpoint).

### 13.5 Limit guardian (X19, `paper_trading/limit_guardian.py`)
- Hourly: database size against 500 MB (WARN 70 %, CRITICAL 90 %, projected full date from the last 14 days), Render memory WARN at 430 MB (rollback rule 450 MB), restarts in 24 h. Shown in `/health/details` under "limits". One log line per level change.
- Egress (Supabase 5 GB/month) is NOT measured by the app: check Supabase > Usage weekly.
- On WARN or CRITICAL: take a backup (13.4) first; nothing is purged automatically; then decide with the owner what to prune. Neon went down because a limit was hit silently; this is the early warning.

### 13.6 Public surface, security and handover
Signed out the server shows only the sign-in page and `{"status":"ok"}` at `/health`. Checks and open owner items: docs/SECURITY_CHECKS_V3.md. Handover for another assistant: docs/HANDOVER_PACK.md.

## V4 note — /health fields (09:00 UTC / 14:00 PKT 9 Nov)
- Bina login: `/health` sirf `{"status":"ok"}` deta hai (UptimeRobot keyword "ok" isi par chalta hai; GET aur HEAD dono 200).
- Login ke baad: `engine_running`, `last_scan_utc`, `last_scan_pkt`, `memory_mb`, `db_latency_ms`, `build` bhi dikhte hain. `/health/details` mein `ops` block (watcher, auto-resume ka faisla, haal ke alerts).
- Engine restart/redeploy ke baad khud resume hota hai agar pehle chal raha tha; owner ka Stop, kill switch, maintenance ya safe start ho to band rehta hai (paper_trading/engine_autoresume.py).
