# 16. Prompts ka safar - har prompt ki kahani

Ye chapter batata hai ke SINDHU kaise bana: har bada prompt (owner ka likha hua kaam ka hukum), kab shuru hua, kab khatam, kya bana,
kya faisle hue, kya toota aur kaise theek hua. Ye chapter `scripts/book_update_prompts.py` se har hafte dobara banaya ja sakta hai.

## Kaunse number pakke hain, kaunse andaza

| number | kism | kaise |
|---|---|---|
| Prompts: **35** | pakka | Claude Code transcripts (2026-11-02 se 2026-11-21); 1500+ characters ya prompt header wala owner message = 1 prompt; ek hi prompt do baar paste hua to 1 gina |
| Chhote owner messages: **146** | pakka | sawal, "continue", chhoti hidayat |
| Active Claude Code waqt: **85.7 ghante** | pakka (timestamps) | do events ke beech 30 min se kam ka farq hi gina |
| Commits: **820** (2026-07-12 se 2026-11-21) | pakka | `git log --all` |
| Lines: +566,232 / -40,330 | pakka | `git log --all --shortstat` (data files bhi shamil) |
| Transcripts se pehle ka waqt: ~160 ghante | andaza | 40 din jin par commits hain x 4 ghante |
| Owner ka apna waqt: ~33.5 ghante | andaza | 45 min har prompt (likhna, padhna, check) + 3 min har chhota message |
| **Kul project waqt: ~279 ghante** | andaza | upar ke teeno ka jod |
| Tests ka graph | andaza | docs mein likhe "NNNN passed" aur us line ke commit ki tareekh |

![Prompts per week](assets/prompts_per_week_light.svg)

![Commits cumulative](assets/commits_cumulative_light.svg)

![Tests over time](assets/tests_cumulative_light.svg)

![Time per phase](assets/time_per_phase_light.svg)

## Prompts ka size aur zubaan

Har prompt ke lafz, characters aur lines **pakke** hain (text se gine). Tokens ka number **andaza** hai: characters / 4 (English ke liye
aam qaida; asli tokenizer thoda alag gin sakta hai). Jo prompt ek file attach kar ke diya gaya (`@"...MASTER_PLAN*.md"`), us ka size repo
mein rakhi us file ki copy se liya gaya (andaza: owner ki asal file thodi alag ho sakti hai).

| cheez | number |
|---|---|
| Prompts | 35 |
| Kul lafz / characters | 101,314 / 658,746 |
| Kul tokens (andaza, chars/4) | ~164,686 |
| Lafz per prompt: average / median | 2,895 / 1,933 |
| Prompt ki zubaan | English: 35 |
| Owner ke chhote messages ki zubaan | bahut chhota: 70, Hinglish: 50, English: 26 |

Owner apni baat aksar Hinglish mein karte the (chhote messages), jab ke bade prompts English mein likhe gaye: kaam ke hukum English mein,
bataana aur poochna Hinglish mein. Zubaan ka faisla lafzon ki ginti se (Hinglish ke aam lafz vs English ke aam lafz), andaza.

**5 sab se bade prompts (lafz):** #17 Master Plan ALL (parallel agents, Edge page) (27,483); #16 Master Plan V3 (Days 1-5, gates, cache, events) (6,792); #13 Master Plan V1 (scan speed, memory, D1-D3) (5,658); #18 Master Plan V4 (Prompt 1: loss-stopping gates) (5,108); #14 Master Plan V2 (new design, soak) (4,252)

**5 sab se chhote prompts (lafz):** #21 Prompt 3 update: core-sphere login (525); #4 Signal prep (cloud settings) + local run (595); #35 Addendum: kitab mein safar, languages aur prompt stats (743); #5 Signals ON + dashboard QA + local/cloud parity (785); #1 Read-only investigation (Codex ke baad kya toota) (887)

![Prompt size over time](assets/prompt_size_over_time_light.svg)

![Prompt size vs time](assets/prompt_size_vs_time_light.svg)

## Transcripts se pehle (Jul - Oct 2026): andaza

July se October tak ka kaam is PC ke Claude Code transcripts mein nahi hai (us waqt doosre tools / sessions use hue). Is daur ko git commits
aur `docs/SINDHU_PROJECT_HISTORY_HINGLISH.md` se likha gaya hai, isliye prompts ki ginti aur waqt yahan andaza hai.

| mahina | commits |
|---|---|
| 2026-07 | 77 |
| 2026-08 | 43 |
| 2026-09 | 129 |
| 2026-10 | 26 |

## Har prompt

### Prompt 1: Read-only investigation (Codex ke baad kya toota)

- **Shuru:** 03 Nov 2026, 00:26 PKT  |  **Khatam:** 03 Nov 2026, 01:51 PKT
- **Waqt:** active 1.42 ghante (deewar ki ghadi: 1.42 ghante)  |  owner ke chhote messages: 0  |  commits: 0
- **Maqsad:** Codex se code badalne ke baad signals galat ya gayab the. Pehle bina kuch chhede poori jaanch karni thi: kya toota, kyun, aur saboot ke saath.
- **Size:** 887 lafz, 6,366 characters, 32 lines, ~1,592 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ROLE: Senior QA/SRE engineer. TASK: complete READ-ONLY investigation of the SINDHU project (self-learning crypto PAPER-t..."

**Kya bana:** docs/INVESTIGATION_REPORT.md (top 10 findings + 36 findings ki table), PROGRESS_CHECKPOINT, aur PROJECT_DOCUMENTATION mein verified facts.

**Bade faisle:**

- Kuch bhi production par nahi badla; sirf report likhi.
- Jo phase chal nahi saka (browser click-through, end-to-end) use saaf NOT RUN likha.

**Masle aur hal:**

- Cloud ke checks ke liye owner ka login chahiye tha: BLOCKED likha.
- 15 mein se kuch phase waqt mein nahi ho sake: report mein khule chhode.

**Nateeja:** PARTIAL (report poori, kuch jaanch baaki)

Report: `docs/INVESTIGATION_REPORT.md`

### Prompt 2: Recovery branch par fixes (11 GB scratch DB, Neon)

- **Shuru:** 03 Nov 2026, 05:21 PKT  |  **Khatam:** 03 Nov 2026, 12:26 PKT
- **Waqt:** active 0.97 ghante (deewar ki ghadi: 7.09 ghante)  |  owner ke chhote messages: 3  |  commits: 9
- **Maqsad:** Investigation ke nateejon par alag branch mein fixes, tests aur docs. Push mana tha; sirf local branch.
- **Size:** 1,148 lafz, 7,677 characters, 56 lines, ~1,919 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "CONTEXT: You already produced docs/INVESTIGATION_REPORT.md for SINDHU (read it + docs/PROGRESS_CHECKPOINT.md first; do n..."

**Kya bana:** recovery branch par pehle fixes, 11 GB scratch DB copy ka safaya, Neon / Render / GitHub connectors ka setup plan.

**Bade faisle:**

- Full permission ke bawajood git push aur production badlav mana rakhe.
- Sirf apni banai 11 GB scratch copy delete ki, aur kuch nahi.

**Masle aur hal:**

- Neon storage dekhne ke liye owner ka connector login chahiye tha.

**Nateeja:** DONE (owner ke connect ka intezar)

Report: `docs/PROGRESS_CHECKPOINT.md`

Main commits: `778236c` Recognise SINDHU_PUBLIC_SIGNAL_OWNER=disabled; pin 60s missed-signal sweep and 1; `af8ce3c` wip; `e97da0d` Add DB size guard: usage measurement, WARNING near limit, hourly scan-log prunin; `987dea5` Add archive-not-delete reset-to-target balance (dry-run default, refuses Postgre

### Prompt 3: Grand master finish (recovery/stable)

- **Shuru:** 03 Nov 2026, 12:31 PKT  |  **Khatam:** 03 Nov 2026, 17:55 PKT
- **Waqt:** active 1.75 ghante (deewar ki ghadi: 5.41 ghante)  |  owner ke chhote messages: 4  |  commits: 10
- **Maqsad:** Checkpoint se aage chal kar recovery branch ko stable banana, owner ghanton door, poori ijazat.
- **Size:** 1,023 lafz, 7,296 characters, 45 lines, ~1,824 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "GRAND MASTER FINISH PROMPT - SINDHU First read docs/INVESTIGATION_REPORT.md, docs/PROGRESS_CHECKPOINT.md, docs/FIX_LOG.m..."

**Kya bana:** recovery/stable worktree par fixes, FIX_LOG, signals ke liye zaroori Render env badlav ki list.

**Bade faisle:**

- Env vars owner badlega (SINDHU_SAFE_START hatana, Telegram dry-run band): BLOCKED likha, khud nahi badla.

**Masle aur hal:**

- Naya code live hone ke bawajood signal nahi ja sakta tha jab tak env nahi badalta.

**Nateeja:** DONE (env owner par)

Report: `docs/FIX_LOG.md`

Main commits: `4d7e31b` Merge recovery/clean: legacy engine + Telegram delivery is the only Cloud path; ; `5db2cfb` Docs: project documentation, investigation report final update, OWNER_TODO; `c85aa5c` Docs: record that SINDHU_SAFE_START is also set on Render (seen in post-deploy l; `d667467` Docs: OWNER_TODO, RENDER_ENV_CHANGES, project documentation, investigation repor

### Prompt 4: Signal prep (cloud settings) + local run

- **Shuru:** 03 Nov 2026, 17:59 PKT  |  **Khatam:** 03 Nov 2026, 20:27 PKT
- **Waqt:** active 1.71 ghante (deewar ki ghadi: 2.47 ghante)  |  owner ke chhote messages: 3  |  commits: 7
- **Maqsad:** Cloud settings mein Telegram signals ki tayyari aur laptop par app chalana.
- **Size:** 595 lafz, 3,834 characters, 26 lines, ~958 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "1 Abhi tum sab solve Karo Jo Jo bataya hai tum KO full access hai agar Kuch or bi add Karna ahi to Karo Sab Kuch last mu..."

**Kya bana:** cloud_settings ka backup, phir sirf teen keys ka naya Telegram settings row (koi token copy nahi).

**Bade faisle:**

- Settings badalne se pehle backup.
- Token kabhi copy nahi kiya; sirf booleans aur filter.

**Masle aur hal:**

- Signals ab bhi Render env vars ke peeche ruke the (owner kaam).

**Nateeja:** DONE

Report: `docs/OWNER_TODO.md`

Main commits: `fc24fd2` Docs: local run steps, Telegram settings correction, signal-start status; `72e63fa` Merge recovery/clean: combined Profitable+Challenge filter, signal-readiness tes; `075130f` Docs: Cloud settings state after signal-start prep; `d162c34` Docs: Cloud settings state (docs only)

### Prompt 5: Signals ON + dashboard QA + local/cloud parity

- **Shuru:** 03 Nov 2026, 20:55 PKT  |  **Khatam:** 04 Nov 2026, 01:30 PKT
- **Waqt:** active 2.95 ghante (deewar ki ghadi: 4.59 ghante)  |  owner ke chhote messages: 6  |  commits: 12
- **Maqsad:** Cloud par signal kyun nahi aate, uski asli wajah dhoondh kar theek karna; dashboard QA; local aur cloud ek jaisa.
- **Size:** 785 lafz, 5,611 characters, 40 lines, ~1,403 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "SINDHU MASTER PROMPT (Signals ON + dashboard QA + fixes + local/cloud parity) Read first: docs/INVESTIGATION_REPORT.md, ..."

**Kya bana:** OKX ke 300-candle limit ki wajah se purane candles wala bug pakda; candle-age warnings; parity checks.

**Bade faisle:**

- Render par Binance/Bybit nahi chalte, isliye OKX; candle history ka hisaab OKX ke hisaab se.

**Masle aur hal:**

- Cloud ka newest candle 7 din purana tha (OKX limit) -> fix code mein, suite poora hone tak push roka.

**Nateeja:** DONE

Report: `docs/PARITY.md`

Main commits: `6cbe8b6` Docs: owner todo, decisions, project documentation update; `3d23e5d` Update coin-blacklist test fake for the new shortlist mode argument; `3d552c3` Merge branch 'recovery/clean' into deploy-merge; `00791dc` Fix live candle paging for exchanges that cap requests below 1000 rows (OKX 300)

### Prompt 6: Stabilise, verify, harden (Day 2)

- **Shuru:** 04 Nov 2026, 02:19 PKT  |  **Khatam:** 04 Nov 2026, 13:20 PKT
- **Waqt:** active 3.14 ghante (deewar ki ghadi: 11.02 ghante)  |  owner ke chhote messages: 3  |  commits: 32
- **Maqsad:** Cloud + local scanning stable aur sabit, Telegram tak signal sabit, dashboard tez aur QA, aur asli trading software jaise safeguards.
- **Size:** 2,733 lafz, 19,687 characters, 157 lines, ~4,922 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "GRAND MASTER PROMPT: SINDHU STABILISE, VERIFY, HARDEN (UNATTENDED, ~5 HOURS) ===========================================..."

**Kya bana:** Commit 65b0a36 tak: engine OKX par 10 liquid coins, losing-group signals roke, receipts, backups, docs.

**Bade faisle:**

- Losing group ke signals Telegram par nahi jaate.
- Har claim ke saath saboot (log row, commit).

**Masle aur hal:**

- Paper books -5.37 par; edge abhi sabit nahi.

**Nateeja:** DONE

Report: `docs/PHASE3_REPORT.md`

Main commits: `11ff2b6` Runbook: local venv blocked by Windows Application Control, workaround; `9db9524` Decisions: record missing scan receipts on the free plan as an open issue; `b20b557` Docs: local venv blocked by Windows Smart App Control (owner action); `65b0a36` Merge branch 'recovery/clean' into deploy-merge

### Prompt 7: Day 3: stabilise, harden, hand over

- **Shuru:** 04 Nov 2026, 13:35 PKT  |  **Khatam:** 04 Nov 2026, 17:34 PKT
- **Waqt:** active 2.34 ghante (deewar ki ghadi: 3.97 ghante)  |  owner ke chhote messages: 1  |  commits: 18
- **Maqsad:** Receipts, alerts, owner guides, local app stability, aur Cloud scans ko poora hona.
- **Size:** 2,196 lafz, 15,511 characters, 112 lines, ~3,878 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "DAY 3 GRAND MASTER PROMPT: STABILISE, HARDEN, HAND OVER (UNATTENDED, ~4 HOURS) =========================================..."

**Kya bana:** Baseline docs, alerts, owner guides (Hinglish), local supervisor.

**Bade faisle:**

- 3 push ki had rakhi (deploy ka risk kam).

**Masle aur hal:**

- Cloud scans poore nahi ho rahe the: Day 4 tak khula.

**Nateeja:** PARTIAL (86 %)

Report: `docs/DAY3_BASELINE.md`

Main commits: `44119cc` live_candles: keep long lookbacks (HTF filter) instead of re-downloading on ever; `f559ffe` Docs: project documentation, weekly review, definition of done (Day 3); `d5aee63` Merge recovery/clean (Day 3 final: cache retention fix, diagnostics, docs); `ec2ceae` Local only: refresh throttle (D31), supervisor lock, final Day 3 checkpoint

### Prompt 8: Day 4: scan speed, signal quality, strategy forensics

- **Shuru:** 04 Nov 2026, 17:52 PKT  |  **Khatam:** 04 Nov 2026, 23:00 PKT
- **Waqt:** active 2.83 ghante (deewar ki ghadi: 5.14 ghante)  |  owner ke chhote messages: 2  |  commits: 9
- **Maqsad:** Cloud scan ko tez aur naapne layak banana ya numbers se sabit karna ke free plan nahi kar sakta; signals ki jaanch; strategies kamzor kyun.
- **Size:** 2,836 lafz, 20,000 characters, 131 lines, ~5,000 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "DAY 4 GRAND MASTER PROMPT: SCAN SPEED, SIGNAL QUALITY, STRATEGY FORENSICS, HARDENING (UNATTENDED, ~5 HOURS) ============..."

**Kya bana:** scripts/profile_scan.py, scan profile docs, STRATEGY_FORENSICS, SIGNAL_QUALITY.

**Bade faisle:**

- Andaze ki jagah profiler se waqt naapa.

**Masle aur hal:**

- Cloud scans ab bhi poore nahi hote the.

**Nateeja:** PARTIAL (88 %)

Report: `docs/STRATEGY_FORENSICS.md`

Main commits: `d20a497` Day 4 docs: security review, strategy forensics, baseline, scan profile cloud se; `02276f4` Day 4 checkpoint and project documentation; `504991e` Day 4 final checkpoint; `f65735e` Merge recovery/clean (Day 4 final: security hardening, retry logging, docs)

### Prompt 9: Day 5: local fix, cloud scan root cause, data platform

- **Shuru:** 04 Nov 2026, 23:46 PKT  |  **Khatam:** 05 Nov 2026, 08:10 PKT
- **Waqt:** active 2.13 ghante (deewar ki ghadi: 8.4 ghante)  |  owner ke chhote messages: 3  |  commits: 13
- **Maqsad:** Laptop app ka fix, Cloud scan ki asli wajah, aur data platform ki neev.
- **Size:** 2,993 lafz, 20,000 characters, 102 lines, ~5,000 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "DAY 5 GRAND MASTER PROMPT: LOCAL FIX, CLOUD SCAN ROOT CAUSE, DATA PLATFORM (PARALLEL BACKGROUND DOWNLOAD), HONEST STRATE..."

**Kya bana:** Steps 1-18 poore (data platform, scan root cause ka kaam), push.

**Bade faisle:**

- Prompt beech mein kat gaya tha (Step 18 par): baaki steps khud nahi gadhe, owner se poore text ka kaha.

**Masle aur hal:**

- Prompt ka text adhoora pahuncha.

**Nateeja:** PARTIAL (Steps 19-30 nahi mile)

Report: `docs/DAY5_BASELINE.md`

Main commits: `8185853` Merge branch 'recovery/clean' of D:/sindhu_clean into deploy-merge; `890eda8` Day 5: backtest results (0 robust of 42), Cloud measurement, checkpoint; `7b35e7b` Day 5: checkpoint updated with Cloud measurement and results; `2c3882c` Merge branch 'recovery/clean' of D:/sindhu_clean into deploy-merge

### Prompt 10: Day 6: trust the measurements first

- **Shuru:** 05 Nov 2026, 08:41 PKT  |  **Khatam:** 05 Nov 2026, 10:54 PKT
- **Waqt:** active 2.22 ghante (deewar ki ghadi: 2.22 ghante)  |  owner ke chhote messages: 1  |  commits: 20
- **Maqsad:** Pehle measurements par bharosa pakka karo, phir validate, optimise aur tayyari.
- **Size:** 2,935 lafz, 20,000 characters, 115 lines, ~5,000 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "DAY 6 GRAND MASTER PROMPT: TRUST THE MEASUREMENTS FIRST, THEN VALIDATE, OPTIMISE, PREPARE, HAND OVER (UNATTENDED) ======..."

**Kya bana:** Measurement checks, keep-alive monitor, OWNER_TODO mein external pinger.

**Bade faisle:**

- Free server ko jagaye rakhne ka kaam owner ke pinger par chhoda (paisa / account).

**Masle aur hal:**

- Free instance so jata hai: measurements beech mein rukte.

**Nateeja:** DONE

Report: `docs/DAY6_BASELINE.md`

Main commits: `5f4dd94` Day 6: project documentation status; `bb6bca3` Day 6: Cloud measurement of push 1 (two complete scans, memory regression noted); `f8243b7` Day 6: decisions D47-D54, owner to-do, checkpoint; `37859e2` Merge branch 'recovery/clean' of D:/sindhu_clean into deploy-merge

### Prompt 11: Day 7: cloud regression, signal audit, decision packs

- **Shuru:** 05 Nov 2026, 10:57 PKT  |  **Khatam:** 05 Nov 2026, 23:21 PKT
- **Waqt:** active 1.97 ghante (deewar ki ghadi: 12.4 ghante)  |  owner ke chhote messages: 4  |  commits: 21
- **Maqsad:** Kate hue kaam poore, memory regression aur 'Strong 2/2' labels ki wajah, har public signal ka audit, owner ke liye faisla packs.
- **Size:** 2,377 lafz, 15,610 characters, 103 lines, ~3,902 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "DAY 7 GRAND MASTER PROMPT: FINISH WHAT WAS CUT, EXPLAIN THE CLOUD REGRESSION, AUDIT THE SIGNALS, PREPARE DECISIONS, WEEK..."

**Kya bana:** Forward-test reporting, weekly review, signal audit.

**Bade faisle:**

- Public signals ko validated labels se milaya.

**Masle aur hal:**

- Session restart se keep-alive ruk gaya.

**Nateeja:** DONE (Day 7 final report agle prompt mein)

Report: `docs/DAY7_FINAL_REPORT.md`

Main commits: `cec1475` Day 7: honest compliant promo plan (rewritten), checkpoint; `690403f` Day 7: corrections marked in place, decisions D55-D63, project documentation sta; `63243b6` Day 7: local vs Cloud parity re-check (one real difference: auto_send_high_confi; `c035ca3` Merge branch 'recovery/clean' of D:/sindhu_clean into deploy-merge

### Prompt 12: Final master: close Day 7, finish everything

- **Shuru:** 05 Nov 2026, 23:21 PKT  |  **Khatam:** 06 Nov 2026, 00:22 PKT
- **Waqt:** active 1.04 ghante (deewar ki ghadi: 1.02 ghante)  |  owner ke chhote messages: 2  |  commits: 4
- **Maqsad:** Day 7 band karna, Cloud memory aur warm-scan time, dashboard items, aur chhota pre-registered benchmark test.
- **Size:** 1,980 lafz, 12,931 characters, 91 lines, ~3,233 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "FINAL MASTER PROMPT: CLOSE DAY 7, THEN FINISH EVERYTHING THAT IS LEFT (UNATTENDED, NO OWNER AVAILABLE) 0. CONTEXT AND MI..."

**Kya bana:** DAY7_FINAL_REPORT, commit c035ca3 live, benchmark pre-registration.

**Bade faisle:**

- Benchmark strategies pehle pre-register, phir test (local sandbox).

**Masle aur hal:**

- Teen lagatar green full runs ka intezar lamba tha.

**Nateeja:** DONE

Report: `docs/FINAL_MASTER_PROMPT_CLOSEOUT.md`

Main commits: `c371ad5` Day 7+: deterministic health-under-load test (real socket, separate client proce; `5be2f32` Day 8: Cloud uptime study (22% awake, 5% of possible scans completed); `d2809ac` Day 8: memory release (gc + malloc_trim + arena cap, off-switch), per-stage scan; `8652884` Day 8: Day 7 final report, checkpoint

### Prompt 13: Master Plan V1 (scan speed, memory, D1-D3)

- **Shuru:** 06 Nov 2026, 02:02 PKT  |  **Khatam:** 06 Nov 2026, 11:11 PKT
- **Waqt:** active 3.28 ghante (deewar ki ghadi: 9.14 ghante)  |  owner ke chhote messages: 2  |  commits: 31
- **Maqsad:** Owner ki likhi MASTER_PLAN file ke 44 steps: Cloud scan, memory, data aur dashboard.
- **Size:** 5,658 lafz, 35,697 characters, 442 lines, ~8,924 tokens (andaza); zubaan: English (size: attached file (repo copy docs/MASTER_PLAN.md))
- **Shuruaat ke alfaaz:** "# SINDHU — GRAND MASTER PLAN (Parts A + B + C) > Owner: Sindhu · Written: 2026-11-06 · Executor: Claude Code (on owner's..."

**Kya bana:** Cloud par 50-coin scans 0 errors ke saath (warm ~1950 s, ~415 MB), wallet re-read hata kar tez.

**Bade faisle:**

- Har scan ka waqt aur memory table mein saboot.

**Masle aur hal:**

- Cold start scan 3450 s.

**Nateeja:** DONE (84 %)

Report: `docs/MASTER_PLAN_FINAL_REPORT.md`

Main commits: `3eabeac` Merge masterplan/partA (master plan D3: Part C UI, wallet sizing cap and settle ; `9749a88` Master plan: final state (D3 live) and final report; `20736c4` Master plan P5 follow-up: CoinGecko 429 waits capped at 20 s and 45 s per call; ; `dfa9b84` Master plan: D3 scan results; CoinGecko fix pending next deploy

### Prompt 14: Master Plan V2 (new design, soak)

- **Shuru:** 06 Nov 2026, 11:19 PKT  |  **Khatam:** 07 Nov 2026, 15:45 PKT
- **Waqt:** active 3.58 ghante (deewar ki ghadi: 28.44 ghante)  |  owner ke chhote messages: 2  |  commits: 30
- **Maqsad:** Master Plan V2: naya design, soak test, aur Cloud deploy.
- **Size:** 4,252 lafz, 27,055 characters, 307 lines, ~6,764 tokens (andaza); zubaan: English (size: attached file (repo copy docs/MASTER_PLAN_V2.md))
- **Shuruaat ke alfaaz:** "# SINDHU — MASTER PLAN V2 (Leftovers + 3D Login + Full Website Redesign) > Owner: Sindhu · Written: 2026-11-06 · Executo..."

**Kya bana:** Naya design local par bana aur test hua; soak monitor.

**Bade faisle:**

- Neon quota khatam hone par deploy roka (database ka nuksan na ho).

**Masle aur hal:**

- Neon database quota se upar: Cloud 6 Nov 17:32 UTC se band. Baad mein Supabase par shift.

**Nateeja:** PARTIAL (94 %, Neon BLOCKED)

Report: `docs/MASTER_PLAN_V2_FINAL_REPORT.md`

Main commits: `21a8dc1` Cloud down since 6 Nov 17:32 UTC: Neon quota exceeded (external); owner steps an; `1f0d8ef` Master plan V2 PG11 visual QA: per-page audit (JS 32 KB, LCP < 2.2 s, CLS <= 0.0; `1ed2f94` Master plan V2 X2: runbook (Neon quota, new dashboard), Hinglish one-pager, forw; `6a14d1b` Master plan V2 X3: final report; soak report (partial data)

### Prompt 15: Login v3 (secure login + design)

- **Shuru:** 07 Nov 2026, 16:41 PKT  |  **Khatam:** 07 Nov 2026, 19:24 PKT
- **Waqt:** active 1.77 ghante (deewar ki ghadi: 2.72 ghante)  |  owner ke chhote messages: 4  |  commits: 9
- **Maqsad:** Naya login: professional design, secure session, aur resume rules ke saath state file.
- **Size:** 1,061 lafz, 6,745 characters, 49 lines, ~1,686 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ROLE: You are a senior full-stack engineer + product designer on SINDHU. Work like a professional: plan, small commits, ..."

**Kya bana:** Login v3 branch, squash tree byte-identical, CI only.

**Bade faisle:**

- Deploy Neon quota theek hone tak roka.

**Masle aur hal:**

- Neon quota (owner).

**Nateeja:** DONE (deploy baad mein)

Report: `docs/TASK_LOGIN_V3_REPORT.md`

Main commits: `065c663` Login V3 STEP 5: visual QA screenshots (intro, ready, sign-in, error, reduced mo; `e0f3db8` Login V3 STEP 8: docs - one-pager (new login, local start, CLI-only reset), secu; `1d1948b` Login V3 STEP 9 (first version): report while the full suite is still running; o; `3593855` Login V3 STEP 6: full-suite fixes - server-header helper imports nothing (watchf

### Prompt 16: Master Plan V3 (Days 1-5, gates, cache, events)

- **Shuru:** 07 Nov 2026, 20:03 PKT  |  **Khatam:** 08 Nov 2026, 19:16 PKT
- **Waqt:** active 8.11 ghante (deewar ki ghadi: 23.21 ghante)  |  owner ke chhote messages: 28  |  commits: 52
- **Maqsad:** V3 ke 59 steps: speed, data quality, safety gates, backups, login, candle cache, free market data, two-exchange check, event filter, depeg guard.
- **Size:** 6,792 lafz, 38,983 characters, 515 lines, ~9,746 tokens (andaza); zubaan: English (size: attached file (repo copy docs/MASTER_PLAN_V3_PART1.md))
- **Shuruaat ke alfaaz:** "# SINDHU MASTER PLAN V3 — PART 1 OF 3 ## Rules, Current State, Point Registry, Speed and Data **Document set:** PART 1 (..."

**Kya bana:** Gate H1 live (259a29f), S3 candle cache, D3 free data, D4 two-exchange check, X06-X09.

**Bade faisle:**

- Safety gates kabhi dheele nahi.

**Masle aur hal:**

- Full suite lamba; background mein chalaya.

**Nateeja:** DONE (80 %)

Report: `docs/MASTER_PLAN_V3_FINAL_REPORT.md`

Main commits: `43710e6` Master plan V3 X12/X01/X05/X02: drawdown throttle, signal expiry/drift, market s; `b27baf5` Master plan V3 X15/X17: alert priority levels + daily digest (private chat only); `32b3bdc` Master plan V3 SEC2-SEC5, O4, O5, T1: security checks (read-only), handover pack; `9ed6da8` Master plan V3: reports API + safety tiles on System page, priority alert hooks,

### Prompt 17: Master Plan ALL (parallel agents, Edge page)

- **Shuru:** 08 Nov 2026, 19:18 PKT  |  **Khatam:** 08 Nov 2026, 22:12 PKT
- **Waqt:** active 2.26 ghante (deewar ki ghadi: 2.9 ghante)  |  owner ke chhote messages: 8  |  commits: 12
- **Maqsad:** Baaki saare plan items jaldi, parallel mein.
- **Size:** 27,483 lafz, 167,781 characters, 1,960 lines, ~41,945 tokens (andaza); zubaan: English (size: attached file (repo copy docs/MASTER_PLAN_ALL.md))
- **Shuruaat ke alfaaz:** "# SINDHU — MASTER PLAN (ALL VERSIONS: PLAN V1 + PLAN V2 + PLAN V3) ## One professional document, A to Z: history, what i..."

**Kya bana:** Edge page (TOO EARLY / NO EDGE DEMONSTRATED labels), status chips, drift/champion sections.

**Bade faisle:**

- Jo naapa nahi gaya uspar NOT VERIFIED badge.

**Masle aur hal:**

- Waqt kam tha: kaam agents mein baanta.

**Nateeja:** DONE (80 % audited)

Report: `docs/MASTER_PLAN_V3_COMPLETE.md`

Main commits: `dd241cc` Master plan V3 L1/L2/X10/R2 wired: mistake tags on losing closes, lessons need l; `f5e4f5a` Master plan V3 Z1 evidence: gate values pinned by test (24/24), secret scan (3 t; `300e6e1` Master plan V3 docs: HANDOVER folder (5 files), RESULTS tables, drift report (TO; `b9f9b49` Master plan V3 UI1: Edge page (honest labels, NOT VERIFIED badges), OK/Watch/Pau

### Prompt 18: Master Plan V4 (Prompt 1: loss-stopping gates)

- **Shuru:** 08 Nov 2026, 22:46 PKT  |  **Khatam:** 16 Nov 2026, 19:42 PKT
- **Waqt:** active 5.82 ghante (deewar ki ghadi: 188.93 ghante)  |  owner ke chhote messages: 17  |  commits: 67
- **Maqsad:** V3 ka bacha kaam, phir V4 ki priority: wallet ke loss rokne wale gates, facts dobara check.
- **Size:** 5,108 lafz, 30,421 characters, 427 lines, ~7,605 tokens (andaza); zubaan: English (size: attached file (repo copy docs/MASTER_PLAN_V4.md))
- **Shuruaat ke alfaaz:** "# SINDHU — GRAND MASTER PROMPT V4 (A to Z) **Owner:** Sindhu | **Written:** 8 Nov 2026, 22:45 PKT (17:45 UTC) | **Subscr..."

**Kya bana:** Prompt 1 gates (F1-F8), epoch 2, PROMPT1 facts / what-if docs.

**Bade faisle:**

- MAIN sirf validated strategies se trade kare.
- Purana wallet epoch 1 archive, $100 se epoch 2.

**Masle aur hal:**

- Suite restart par toot-ta tha: detached chalaya.

**Nateeja:** DONE (~75 % us din, baad mein poora)

Report: `docs/PROMPT1_FINAL_REPORT.md`

Main commits: `2c49591` V4 X7 results: fixed 1:2 exit on R1-TSM-F, 18 pre-registered tests. Bar (win >= ; `7c32e17` Prompt 1 F1-F8: MAIN_WALLET loss-stopping gates (stricter only). F1 non-ROBUST/F; `4c51174` Prompt 1 docs: preflight, facts, coin universe, epoch-2 pre-registration, owner ; `76d3dac` Prompt 1: negative cache for failed BTC reads, regime evidence log line, what-if

### Prompt 19: Prompt 2: private login (entry link + code)

- **Shuru:** 16 Nov 2026, 19:49 PKT  |  **Khatam:** 16 Nov 2026, 20:45 PKT
- **Waqt:** active 1.4 ghante (deewar ki ghadi: 0.94 ghante)  |  owner ke chhote messages: 1  |  commits: 6
- **Maqsad:** Alag worktree mein private access: entry link, code, guest view.
- **Size:** 1,238 lafz, 7,785 characters, 33 lines, ~1,946 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "You are working on SINDHU (crypto PAPER-trading system, Python/FastAPI, Supabase Postgres in the cloud, Render auto-depl..."

**Kya bana:** Entry link /enter/<token>, code check, 19 naye tests.

**Bade faisle:**

- Token address bar mein nahi rehta (turant redirect).

**Masle aur hal:**

- Prompt 1 ka full suite saath mein chal raha tha.

**Nateeja:** DONE

Report: `docs/PROMPT2_FINAL_REPORT.md`

Main commits: `872dce9` Prompt 2 P2-8, P2-11: Settings guest-links panel, PRIVATE_ACCESS.md, OWNER_TODO,; `b6d9d57` Prompt 2: unknown paths skip session lookup; probe test updated for neutral root; `7ba7aca` Prompt 2: test uses a route that exists on this base; `410434b` Prompt 2: guest 403 matrix only lists existing routes

### Prompt 20: Prompt 3: two 1:2 strategies, login, UI/UX

- **Shuru:** 16 Nov 2026, 21:13 PKT  |  **Khatam:** 17 Nov 2026, 00:04 PKT
- **Waqt:** active 0.91 ghante (deewar ki ghadi: 2.85 ghante)  |  owner ke chhote messages: 3  |  commits: 10
- **Maqsad:** Do nayi 1:2 strategies, naya login aur poora UI/UX.
- **Size:** 1,886 lafz, 11,356 characters, 72 lines, ~2,839 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "PROMPT 3 (FINAL VERSION) - SINDHU: TWO 1:2 STRATEGIES, ULTRON LOGIN, FULL UI/UX, AND THE "SINDHU BRAIN" NEXT-LEVEL UPGRA..."

**Kya bana:** ST-PB4H aur ST-BR4H (shadow), branch prompt3/brain.

**Bade faisle:**

- Nayi strategies pehle shadow mein; MAIN tak sirf validation ke baad.

**Masle aur hal:**

- Backtest mein 0 trades: TOO EARLY.

**Nateeja:** PARTIAL (9/14)

Report: `docs/PROMPT3_FINAL_REPORT.md`

Main commits: `2c751ef` Prompt 3 B+E: brain login visible (folds, cerebellum, stem), login screenshots, ; `b7e020c` Prompt 3 C/E: navy-blue tokens, Sindhu Brain panel on Home, engine-stopped rule,; `0a57b1f` Prompt 3 D: backlog, real-browser Home screenshots, 500-page test updated for Pr; `d44109c` Prompt 3 D: final report and state file

### Prompt 21: Prompt 3 update: core-sphere login

- **Shuru:** 17 Nov 2026, 00:04 PKT  |  **Khatam:** 17 Nov 2026, 12:15 PKT
- **Waqt:** active 1.59 ghante (deewar ki ghadi: 12.17 ghante)  |  owner ke chhote messages: 2  |  commits: 22
- **Maqsad:** Brain ki jagah ek saaf ghoomta globe wala login, aur Prompt 3 ka baaki kaam.
- **Size:** 525 lafz, 3,171 characters, 20 lines, ~793 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "PROMPT 3 UPDATE - FINISH EVERYTHING. Read docs/PROMPT3_STATE.md first and continue from the first step that is not DONE...."

**Kya bana:** Core sphere login, prompts 1-3 deploy.

**Bade faisle:**

- Owner ki reference image ke mutabiq sada design.

**Masle aur hal:**

- Ek galat command (/compap) aaya: kuch nahi chala, saaf bataya.

**Nateeja:** DONE

Report: `docs/PROMPT3_STATE.md`

Main commits: `bad1f48` Deploy Prompt 3 final (f15f59d); `04d5c47` Prompt 2 gap found on the live site: /guest and /guest.js are a neutral 404 with; `e4ab02a` Deploy Prompt 3 final (04d5c47, includes the /guest neutral-404 fix); `0152b81` Prompt 3: final report and state after the Render deploy

### Prompt 22: Prompt 4: backtest framework + Results page

- **Shuru:** 17 Nov 2026, 12:15 PKT  |  **Khatam:** 17 Nov 2026, 13:36 PKT
- **Waqt:** active 1.48 ghante (deewar ki ghadi: 1.35 ghante)  |  owner ke chhote messages: 0  |  commits: 5
- **Maqsad:** 49 coins ka data, backtest framework, aur Results page.
- **Size:** 1,165 lafz, 7,226 characters, 53 lines, ~1,806 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ROLE You are the lead engineer on SINDHU (crypto PAPER-trading system, Python/FastAPI, Supabase, Render, Telegram). Prom..."

**Kya bana:** Lockbox backtests, Results page, commit c27ab9b live.

**Bade faisle:**

- Dono nayi strategies lockbox mein FAIL: shadow mein hi rahengi.

**Masle aur hal:**

- Do cheezein NOT VERIFIED rahi.

**Nateeja:** DONE

Report: `docs/PROMPT4_FINAL_REPORT.md`

Main commits: `a8251c9` Prompt 4: Results screenshots, state, owner notes; show two reasons per strategy; `c27ab9b` Deploy Prompt 4 (a8251c9): old look restored, decay SQL fix, backtest framework,; `d694eee` Prompt 4: final report; `4fda315` Prompt 4: Render verification added to final report

### Prompt 23: Grand 5-6-7: library backtest, what-if, wallets/limits

- **Shuru:** 17 Nov 2026, 17:49 PKT  |  **Khatam:** 17 Nov 2026, 21:05 PKT
- **Waqt:** active 2.59 ghante (deewar ki ghadi: 3.27 ghante)  |  owner ke chhote messages: 2  |  commits: 6
- **Maqsad:** Saari strategies ka local backtest, smart exits ki what-if machine, aur multi-wallet + limits.
- **Size:** 1,866 lafz, 12,233 characters, 61 lines, ~3,058 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ROLE You are the lead engineer on SINDHU (crypto PAPER-trading system, Python/FastAPI, Supabase, Render, Telegram). Prom..."

**Kya bana:** Phase 1: PASS 0, FAIL 38, INCONCLUSIVE 4; what-if engine; MAIN + LAB wallets, limits page.

**Bade faisle:**

- Exit rules sirf LAB ke liye; MAIN apne exits par.

**Masle aur hal:**

- Context compact: state file se aage chala.

**Nateeja:** DONE

Report: `docs/GRAND_FINAL_REPORT.md`

Main commits: `b2a1b18` Grand Phase 3 (code): multi-wallet (MAIN + LAB), owner limits with hard ceilings; `33f1733` Grand Phase 1 results: 42 library strategies, lockbox opened once each (PASS 0, ; `0474fc2` state; `86875f5` merge phase 1 results

### Prompt 24: Prompt 8: SINDHU School

- **Shuru:** 17 Nov 2026, 21:05 PKT  |  **Khatam:** 18 Nov 2026, 00:30 PKT
- **Waqt:** active 2.34 ghante (deewar ki ghadi: 3.41 ghante)  |  owner ke chhote messages: 4  |  commits: 4
- **Maqsad:** Seekhne ka hissa: lessons, exams, teacher, cards.
- **Size:** 1,933 lafz, 12,853 characters, 85 lines, ~3,213 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ROLE You are the lead engineer on SINDHU (crypto PAPER-trading system, Python/FastAPI, Supabase, Render, Telegram). A DI..."

**Kya bana:** School pages aur API, deploy b5dd168.

**Bade faisle:**

- Guest ke liye School routes 401.

**Masle aur hal:**

- MAIN counts dobara check nahi hue: NOT VERIFIED likha.

**Nateeja:** DONE

Report: `docs/SCHOOL_FINAL_REPORT.md`

Main commits: `732dd35` Add SINDHU School: concept engine, chart workbench, frozen exams (14 units, all ; `90f2672` Deploy Grand 5-6-7 (phases 1+2+3): backtest results, what-if, multi-wallet + lim; `f202fc3` Grand and School final reports, Phase 3 report, owner todo, state; `b5dd168` Merge School (S1-S9) into deploy

### Prompt 25: Grand 9-10-11 (AI opinion, Telegram, polish)

- **Shuru:** 18 Nov 2026, 00:35 PKT  |  **Khatam:** 18 Nov 2026, 08:46 PKT
- **Waqt:** active 2.26 ghante (deewar ki ghadi: 8.18 ghante)  |  owner ke chhote messages: 1  |  commits: 14
- **Maqsad:** Priority order mein: AI chart opinion, Telegram commands, real-money meter, polish.
- **Size:** 1,856 lafz, 12,091 characters, 72 lines, ~3,023 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ROLE You are the lead engineer on SINDHU (crypto PAPER-trading system, Python/FastAPI, Supabase, Render, Telegram). Prom..."

**Kya bana:** Commit 2d3d09f live; AI opinion, coin report, real-money meter.

**Bade faisle:**

- Password se login khud nahi kiya; live QA owner ke link par.

**Masle aur hal:**

- AI keys aur OWNER_CHAT_ID owner ke kaam.

**Nateeja:** DONE (kuch NOT VERIFIED)

Report: `docs/GRAND2_FINAL_REPORT.md`

Main commits: `1dc426d` Deploy: AI chart opinion, edge research results, explain boxes; `0e43f50` GRAND2 FINAL: report, owner todo, handover, state, Phase 1 results restored; `e86b8e8` School chart: guard second draw canvas null after page change; `2d3d09f` Deploy: GRAND2 final docs + school chart guard

### Prompt 26: P12: low-turnover, cost-aware portfolio research

- **Shuru:** 18 Nov 2026, 08:46 PKT  |  **Khatam:** 18 Nov 2026, 10:05 PKT
- **Waqt:** active 1.31 ghante (deewar ki ghadi: 1.31 ghante)  |  owner ke chhote messages: 0  |  commits: 8
- **Maqsad:** Imaandari se dekhna ke koi dheemi, kam-kharch strategy asli edge rakhti hai ya nahi.
- **Size:** 1,390 lafz, 9,364 characters, 56 lines, ~2,341 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ROLE You are the lead quant-research engineer on SINDHU (intelligent PAPER-trading research system: Python/FastAPI, Supa..."

**Kya bana:** Pre-registration (hash), 75 coins ka archive (6042 files, 0 checksum mismatch), engine aur results.

**Bade faisle:**

- Data se pehle rules freeze.
- Portfolio Lab page usage bachane ke liye skip.

**Masle aur hal:**

- Usage limit: Part 6 agle prompt mein.

**Nateeja:** PARTIAL (Part 6 skip)

Report: `docs/P12_FINAL_REPORT.md`

Main commits: `2c008f5` P12: data report; `a7be3ca` P12: design run and frozen configs; `82a05b0` P12: lockbox results, report, final docs; `562b68e` Deploy: P12 research docs/results

### Prompt 27: P13: S-A-vt deep validation + shadow tracker

- **Shuru:** 18 Nov 2026, 10:22 PKT  |  **Khatam:** 18 Nov 2026, 11:56 PKT
- **Waqt:** active 1.58 ghante (deewar ki ghadi: 1.55 ghante)  |  owner ke chhote messages: 0  |  commits: 8
- **Maqsad:** S-A-vt ki gehri jaanch aur roz ka shadow tracker.
- **Size:** 1,169 lafz, 7,654 characters, 52 lines, ~1,914 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ROLE You are the lead quant-research engineer on SINDHU (intelligent PAPER-trading research system: Python/FastAPI, Supa..."

**Kya bana:** p13_shadow tracker (S-A-vt, S-A, BTC buy-and-hold), Portfolio Lab page, commit a1aafbd.

**Bade faisle:**

- Tracker koi order ya wallet nahi chhoota.

**Masle aur hal:**

- Pehli deploy mein Portfolio Lab route cloud app mein register nahi tha: theek karke dobara deploy.

**Nateeja:** DONE (verdict ROBUST; forward test 2027-02-15 tak)

Report: `docs/P13_FINAL_REPORT.md`

Main commits: `331323c` P13: results, spec, docs; `5d5f598` Deploy: P13 S-A-vt validation, shadow tracker, Portfolio Lab; `66ad7ab` P13: register Portfolio Lab router in the cloud app; `a1aafbd` Deploy: P13 register lab router in cloud app

### Prompt 28: Mobile P1: heartbeat, fresh data seal, backups

- **Shuru:** 18 Nov 2026, 13:56 PKT  |  **Khatam:** 19 Nov 2026, 10:13 PKT
- **Waqt:** active 5.15 ghante (deewar ki ghadi: 20.29 ghante)  |  owner ke chhote messages: 6  |  commits: 14
- **Maqsad:** Ghanton mein pata chale agar system ruke ya roz ka record chhoote; fresh data seal; backups.
- **Size:** 2,075 lafz, 15,939 characters, 280 lines, ~3,985 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "SINDHU MOBILE — PROMPT 1 of 3: FOUNDATION + BACKEND + PROTECTION (Heartbeat, Fresh Data, Backup, Mobile API, Secure Pair..."

**Kya bana:** m1_watch heartbeat (har 10 min), missed-day backfill, sealed fresh data (2026-11-05 se), weekly backup + restore drill.

**Bade faisle:**

- Fresh data research se band (lockbox ke liye).

**Masle aur hal:**

- /compact owner ki command: khud nahi chala sakte.

**Nateeja:** DONE

Report: `docs/MOBILE_P1_STATE.md`

Main commits: `b72527e` Mobile P1: slow screens (School, results, lab) never compute inside a request: s; `aa917e5` Deploy: Mobile P1 non-blocking slow screens; `61f820d` Mobile P1: state + live verification table; `019d503` Deploy: Mobile P1 docs

### Prompt 29: Mobile P2: full read-only app + release pipeline

- **Shuru:** 19 Nov 2026, 10:14 PKT  |  **Khatam:** 20 Nov 2026, 02:16 PKT
- **Waqt:** active 4.93 ghante (deewar ki ghadi: 16.03 ghante)  |  owner ke chhote messages: 18  |  commits: 34
- **Maqsad:** Poori read-only Android app, cloud mein signed release builds (GitHub Actions), database lock.
- **Size:** 1,986 lafz, 15,422 characters, 255 lines, ~3,856 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "SINDHU MOBILE — PROMPT 2 of 3: THE FULL APP (READ-ONLY) + RELEASE PIPELINE + DATABASE LOCK-DOWN You are Claude Code on m..."

**Kya bana:** Flutter app (Home, Wallets, Results, Lab, School, Health...), signed mobile-v0.2.0.

**Bade faisle:**

- Flutter build sirf GitHub Actions par (laptop par Smart App Control).

**Masle aur hal:**

- Asli phone par test NOT VERIFIED.

**Nateeja:** DONE

Report: `docs/MOBILE_RELEASE.md`

Main commits: `f579023` Mobile P2: screenshots, release verified, state + decisions; `c19e282` Deploy: Mobile P2 docs + screenshots (release mobile-v0.2.0 verified); `faef7f3` Mobile P2: fix state table row; `df1bb3d` Deploy: Mobile P2 state doc fix

### Prompt 30: Mobile P3: v1.0.0, LAB wallets, owner controls, app lock

- **Shuru:** 20 Nov 2026, 02:20 PKT  |  **Khatam:** 20 Nov 2026, 04:24 PKT
- **Waqt:** active 2.44 ghante (deewar ki ghadi: 2.06 ghante)  |  owner ke chhote messages: 0  |  commits: 14
- **Maqsad:** Backtest nateejon se 5 LAB wallets, owner controls, app lock, v1.0.0.
- **Size:** 2,902 lafz, 21,090 characters, 236 lines, ~5,272 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "SINDHU — PROMPT 3 of 3 (FINAL) Mobile v1.0.0 + LAB wallets + owner controls + app lock + push + update check + security ..."

**Kya bana:** LAB-1..5 (41 members), control token, PIN + fingerprint lock, signed v1.0.0, deploy 1e56fbf.

**Bade faisle:**

- LAB wallets sirf research positions mirror karte hain; MAIN se alag.

**Masle aur hal:**

- Push notifications Firebase par ruki; asli phone test baaki.

**Nateeja:** DONE (~93 %)

Report: `docs/MOBILE_P3_REPORT.md`

Main commits: `29b70f8` Deploy: app_version 1.0.0; `7f7b408` Mobile P3: /app_version says 1.0.0 (released, signature verified); release + sta; `1e56fbf` Deploy: Mobile P3 final report; `abe3f95` Mobile P3: final report + state (all parts closed; push BLOCKED on Firebase)

### Prompt 31: Grand master: research integrity, S43/S44, demo, v1.1.0

- **Shuru:** 20 Nov 2026, 04:47 PKT  |  **Khatam:** 20 Nov 2026, 06:53 PKT
- **Waqt:** active 2.1 ghante (deewar ki ghadi: 2.1 ghante)  |  owner ke chhote messages: 0  |  commits: 22
- **Maqsad:** Research integrity (DSR, PBO, walk-forward), 2 nayi strategies, risk + monitoring, demo app, 22 usability features, v1.1.0.
- **Size:** 2,175 lafz, 15,739 characters, 149 lines, ~3,935 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "SINDHU — GRAND MASTER PROMPT (Phases 0–5) Research integrity + 2 new strategies + risk & readiness + monitoring + neutra..."

**Kya bana:** Integrity report, S43 + S44 (pre-registered), LAB circuit breakers, decay monitor, demo app, app v1.1.0.

**Bade faisle:**

- S43/S44 ke rules data chalane se pehle commit.
- Naya risk logic sirf LAB par; MAIN shadow.

**Masle aur hal:**

- 0/42 DSR pass; S43 aur S44 FAIL.

**Nateeja:** DONE (~92 %)

Report: `docs/GRAND_PLAN_REPORT.md`

Main commits: `427309c` Deploy: Grand final docs; `a595c85` Grand: final verification notes (logs clean 10+ min, MAIN unchanged, Q1 16/16); `2a46959` Changelog: Grand plan entry; `a7d0abd` Deploy: changelog

### Prompt 32: Web demo: SINDHU Intelligence website

- **Shuru:** 20 Nov 2026, 08:45 PKT  |  **Khatam:** 20 Nov 2026, 10:20 PKT
- **Waqt:** active 1.62 ghante (deewar ki ghadi: 1.6 ghante)  |  owner ke chhote messages: 2  |  commits: 10
- **Maqsad:** Doston ko dikhane wali alag demo website: guest login, neutral alfaaz, animation, poori alag.
- **Size:** 1,619 lafz, 12,531 characters, 127 lines, ~3,133 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "SINDHU — WEB DEMO PROMPT "SINDHU Intelligence" public showcase website with guest login, neutral terminology, rich anima..."

**Kya bana:** demo_web service, guest bridge, Telegram /guest_new, 28 + 13 tests, 113 screenshots.

**Bade faisle:**

- Flutter web ki jagah plain HTML/CSS/JS (strict CSP).
- Guest sirf {valid, expires_at} dekh sakta.

**Masle aur hal:**

- CSP ne Playwright ka wait_for_function roka: evaluate se poll.
- X-Forwarded-For ka pehla entry spoof ho sakta: aakhri liya.

**Nateeja:** DONE (~97 %)

Report: `docs/WEB_DEMO_REPORT.md`

Main commits: `cb37c56` Deploy: demo_web e2e fixes; `c5db84c` Web demo: icon size on More page, asset cache-bust, shorter card stagger; docs (; `38e5ccd` Deploy: web demo final; `b6d1e0b` Web demo report: CI screenshots downloaded (113 files)

### Prompt 33: Web LAB wallets + form fix

- **Shuru:** 20 Nov 2026, 13:28 PKT  |  **Khatam:** 20 Nov 2026, 14:41 PKT
- **Waqt:** active 1.21 ghante (deewar ki ghadi: 1.21 ghante)  |  owner ke chhote messages: 6  |  commits: 4
- **Maqsad:** LAB-1..5 web par dikhana, custom LAB form theek karna, trades aur 'trade kyun nahi liya' dikhana.
- **Size:** 1,241 lafz, 9,104 characters, 97 lines, ~2,276 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "SINDHU — WEB LAB WALLETS PROMPT Show the 5 research LAB wallets on the web dashboard, fix custom LAB wallet creation, ma..."

**Kya bana:** Wallets page ke 3 hisse, LAB detail page, per-strategy pause/resume, deploy bda93fc.

**Bade faisle:**

- Koi nayi table nahi; MAIN par har write 403.

**Masle aur hal:**

- Form ka POST pahunchta tha magar 400 aata; wajah sirf 7 second ke toast mein thi.

**Nateeja:** DONE (live walk-through owner login par BLOCKED)

Report: `docs/WEB_LAB_REPORT.md`

Main commits: `514af62` Web LAB wallets: LAB-1..5 + custom LAB on the web, working create form, LAB deta; `bda93fc` Merge mobile2/main: web LAB wallets; `1401a20` Merge mobile2/main: web LAB report; `9077212` Web LAB: final report and state (deploy bda93fc verified)

### Prompt 34: Grand grand master (Phases 0-7) + ye kitab

- **Shuru:** 20 Nov 2026, 14:52 PKT  |  **Khatam:** 20 Nov 2026, 19:04 PKT
- **Waqt:** active 1.57 ghante (deewar ki ghadi: 4.21 ghante)  |  owner ke chhote messages: 4  |  commits: 4
- **Maqsad:** Edge research, performance dashboard, 10 trading features, reliability, v1.2.0 aur ye poori kitab.
- **Size:** 2,703 lafz, 19,325 characters, 172 lines, ~4,831 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "SINDHU — GRAND GRAND MASTER PROMPT (Phases 0–7) Edge research + performance dashboard + 10 trading features + Claude Cod..."

**Kya bana:** Scorecard (0/45), fee-killers, pre-registration, scoreboard, performance strip, T1-T10, W1-W10, ye kitab.

**Bade faisle:**

- MAIN, LAB aur forward test kabhi ek number mein nahi.
- Research report kabhi MAIN eligibility nahi badalti.

**Masle aur hal:**

- Bitstamp ne Python ki request band ki: requests library se chala.

**Nateeja:** IN PROGRESS jab ye kitab bani (dekhein GGM_PLACEHOLDERS)

Report: `docs/GGM_STATE.md`

Main commits: `693be7a` GGM Phase 1-2: scorecard + fee-killers, pre-registration, monthly scoreboard, ed; `1c17435` GGM Phase 3: LAB exit profiles live (W4), simulated shorts flag OFF (W5), groupe; `5080b7e` Merge mobile2/main: GGM Phase 1-3; `b69ebb2` GGM Phase 5: PC state, worktree table + owner close script (not run), venv docs,

### Prompt 35: Addendum: kitab mein safar, languages aur prompt stats

- **Shuru:** 20 Nov 2026, 19:04 PKT  |  **Khatam:** 21 Nov 2026, 12:21 PKT
- **Waqt:** active 1.96 ghante (deewar ki ghadi: 17.27 ghante)  |  owner ke chhote messages: 4  |  commits: 4
- **Maqsad:** Kitab mein A se Z safar ka chapter, kaunsi language kahan, aur har prompt ka size / zubaan / waqt jodna.
- **Size:** 743 lafz, 4,658 characters, 33 lines, ~1,164 tokens (andaza); zubaan: English
- **Shuruaat ke alfaaz:** "ADDENDUM TO THE GRAND GRAND MASTER PROMPT — Book additions (Phase 7) Do NOT stop or restart current work. Finish the ite..."

**Kya bana:** Safar A-Z chapter (EXACT / ESTIMATED tareekhein, owner ki soch ke boxes), languages chapter (naapi hui lines), prompt stats aur charts.

**Bade faisle:**

- Owner ki soch sirf unke apne messages se; jazbaat nahi gadhe.
- Alpha Signal Bot ka saboot nahi mila: kitab mein saaf likha.

**Masle aur hal:**

- Internet do dafa band hua: har chapter alag file mein foran likha.

**Nateeja:** DONE (is kitab ke saath)

Report: `docs/book/16_prompts_ka_safar.md`

Main commits: `0e92694` GGM R3: longer daily history (Bitstamp + Coinbase, cut-off 2026-11-04) + data-qu; `62d4a23` Merge mobile2/main: GGM R3 + CI fix; `5e6b1c9` GGM Phase 4: app 1.2.0 (LAB controls + custom LAB, edge card, performance strip,; `5f41d38` Merge mobile2/main: GGM Phase 4 app

## Is chapter ka khulasa (5 baatein)

1. Transcripts mein 35 bade prompts mile; har ek ki shuru aur khatam ki tareekh pakki hai.
2. Claude Code ka active waqt 85.7 ghante (pakka); poore project ka andaza ~279 ghante.
3. Har prompt ek state file aur ek final report chhodta hai; yahi kitab ke saboot hain.
4. Bade prompts "bina sawal ke, khud karo" style mein the; owner ke kaam OWNER_TODO mein BLOCKED likhe gaye.
5. Andaze wale number alag likhe hain, taake koi unhein pakka na samjhe.

## Common mistakes / FAQ

- **"Kya har chhota message bhi prompt hai?"** Nahi. Prompt = bada kaam ka hukum. Chhote messages alag gine hain.
- **"Deewar ki ghadi aur active waqt mein farq kyun?"** Prompt raat bhar khula reh sakta hai; active waqt sirf kaam ke lamhe ginta hai.
- **"July-October ke prompts kahan hain?"** Is PC ke transcripts mein nahi; git se andaza lagaya hai.
- **"Ye chapter purana ho jaye to?"** `python scripts/book_update_prompts.py` chalao, phir `python scripts/book_build.py`.
- **"Koi secret to chapter mein nahi?"** Har text scrub() se guzarta hai, aur build ke baad PDF ka secret-scan hota hai.
