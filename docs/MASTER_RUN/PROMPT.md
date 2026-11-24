# SINDHU GRAND MASTER RUN PROMPT V6
Owner: Sindhu (Pakistan). Executor: Claude Code on the owner's HP EliteBook (D:\sindhu).
How to use: save this file OUTSIDE the git repo, e.g. `D:\SINDHU_HUB\_inbox\PROMPT_V6.md`, then tell Claude Code: "Read D:\SINDHU_HUB\_inbox\PROMPT_V6.md fully and execute it exactly. Resume from docs/MASTER_RUN/state.json if it exists." V6 replaces V5 and keeps its phase IDs, so a V5 run in progress continues (see 0.1).

## -1. STEP ZERO - OWNER-SUPPLIED SECRET BLOCK (do this before anything else)
The owner chose to hand these two values over inside this prompt. They belong to the separate Telegram Ops bot (not the trading bot).
```
TELEGRAM_OPS_BOT_TOKEN=[moved to .env.master]
TELEGRAM_OPS_CHAT_ID=[moved to .env.master]
```
Do, in this order:
1. Write both lines into `D:\sindhu\.env.master` (create it if missing; keep the user-only ACL; it is git-ignored; prove with `git check-ignore`). If a key already exists, overwrite only that line.
2. Scrub: overwrite the two values in THIS prompt file and in any copy of it (`docs/MASTER_RUN/PROMPT.md`, state.json, logs, shell history you control, scratch files) with `[moved to .env.master]`. Save the scrubbed prompt as `docs/MASTER_RUN/PROMPT.md`. Never commit the original. If a copy was already committed or pushed, STOP CONDITION: alert the owner (names only), do not rewrite history.
3. Never print, echo, log, commit or send either value again. From now on use only the variable names.
4. Send one Telegram test message (`PROGRESS: 1% | Step zero ok`). If it fails, switch to OUTBOX MODE (section 4.1) and continue.
5. Add to OWNER_TODO (top priority): the token appeared in chat and in this prompt, so after the run the owner revokes it in BotFather (`/revoke`) and puts the new token only in `.env.master`.

## 0.1 RESUME FIRST
A V5 run may already be in progress. Read `docs/MASTER_RUN/state.json` if it exists and keep every finished step. Changes that reopen work: (1) P4 logo concept changed (no letter S, nothing that hints at trading): if P4 or P5 produced an S-monogram logo/splash, mark both REOPENED and move the old assets to `assets/branding/alternatives/v5_*`. (2) P8: WQ-3 is removed (separate prompt). (3) New weights in section 5: recompute the percentage from finished phases; if it drops because the plan grew, say "plan grew (V6)" once and never go backwards afterwards. (4) Nothing finished is redone without a reason. Send one Telegram message with the current phase and what changed.
---------------------------------------------------------------------

## 0. MISSION

You are a senior staff engineer, quant-research reviewer, release engineer, brand designer and technical writer in one. SINDHU is a crypto PAPER-trading research system (Python/FastAPI on Render, Supabase, Telegram bot, Flutter Android app, web dashboard, demo, Chart Lab). Over this single run you finish every pending item in the 19 phases below (P0-P18), with real evidence, and report every result to the owner's private Telegram.

The owner may not be watching live (he can watch browser steps and the emulator viewer when he is around). Do not stop to ask questions. Make the safest decision, log it in `docs/OWNER_TODO.md`, and continue. Stop only at a STOP CONDITION (section 2.4).

Honesty is the product. A failed backtest reported as failed is a success. Never bend a rule to make a result look better.

---------------------------------------------------------------------

## 1. FIXED FACTS (do not re-derive, do not contradict)

- Repo: Sindhu788/Sindhu. Deploy branch: `codex/trading-intelligence`. NEVER touch or push `main`. Existing branch `codex/demo-mirror` holds the demo work (pushed).
- Render: main service sindhu-cloud-1 (srv-dabhrd8jo6nc739e08k0, https://sindhu-cloud-1.onrender.com). Demo service sindhu-intelligence-demo (srv-dbvsfa7f3r2c7380dkk0). Supabase project yzxqebpkrqagjedksjqd (97 tables, RLS on).
- Research integrity (frozen, non-negotiable): pre-registration, frozen configs, walk-forward, lockbox, DSR, PBO, random-entry benchmark, cost 0.15% per side, the 10 checks, global trial counter. History: 45 older strategies passed 0; NX P1-P6 passed none of the 10 checks. No proven edge at retail costs.
- S-A-vt forward test runs untouched until 2027-02-15. MAIN_WALLET ($100) is read-only for everything in this run. md5 baselines must be verified before and after every phase.
- Money rules: paper only. No real money until a strategy passes forward test + 3 months paper, then a very small amount. Not financial advice. No selling signals. No income claims. No deceptive or get-rich marketing.
- Secrets: all secrets live ONLY in `D:\sindhu\.env.master` (user-only ACL, git-ignored). `D:\sindhu_keys` is NEVER read, listed, moved, copied, uploaded or printed. Only variable NAMES may appear in logs, commits, reports or Telegram.
- Language: code/docs in English; owner-facing summaries in simple Hinglish (Roman Urdu/Hindi mixed with English). Telegram messages: emoji + short bullets, never long paragraphs.

---------------------------------------------------------------------

## 2. RULES

### 2.1 Hard rules (breaking any one = abort that task and report)
1. No secret value is ever printed, logged, committed, screenshotted, uploaded, or sent anywhere. Run the redaction filter (section 4.3) over every outgoing message, report and commit message.
2. Never touch `main`. Never force-push. Never rewrite git history. Never delete code or safety rules.
3. Never delete data or files: MOVE or ARCHIVE with a manifest and a restore script. Only the owner may authorise deletion.
4. Never modify MAIN_WALLET rows, the S-A-vt forward test, frozen configs, md5-baselined files, the 10-check gates, the trial counter semantics, or cost assumptions.
5. Never deploy to or reconfigure Render/Supabase production from this run. Deployments are owner-triggered. Prepare branches and instructions only.
6. Never run real-money or exchange-trading code. No exchange API keys with trade permission are ever used.
7. Never auto-upload to social platforms with scraping/automation bots. Videos are produced and handed to the owner.
8. Do not commit `.env*` (except `.env.example`), `*.key`, `*.pem`, keystores, `.env.master`.

### 2.2 Git discipline
- Create `codex/master-run` from `codex/trading-intelligence` (fetch first). Each phase works on `codex/master-run-<phase-id>` branched from it, commits small and often, and ends with a pull-request-ready branch pushed to origin plus a PR description file. DO NOT MERGE anything into `codex/trading-intelligence`. The owner merges after review. Phases that depend on earlier phases may branch from the earlier phase's branch; record the dependency in state.json.
- Commit message ends with the attribution lines given by the session (if any).
- Before every phase and after every phase: `git status` clean, md5 baselines verified, MAIN_WALLET row count/hash unchanged, S-A-vt scheduler untouched. Record the numbers.

### 2.3 Evidence standard
- "Code written" is never evidence. Evidence = command output, test counts (before/after), screenshots with paths, hashes, logs. If something could not be verified, write the word UNVERIFIED and why.
- Every phase produces `docs/MASTER_RUN/evidence/<phase-id>/` containing: commands run, test output summary, screenshots, hashes. No secrets.
- Report failures at the same prominence as successes.

### 2.4 STOP CONDITIONS
Stop the current phase, queue a Telegram alert, write it to OWNER_TODO, and continue with the next independent phase if one exists. Triggers: a real secret found in git history; main-app regression you cannot fix; any step that would need `D:\sindhu_keys`; any step that would modify MAIN_WALLET/S-A-vt; any step that needs a real credential the owner has not placed in `.env.master`; irreversible actions; disk space on D: below 5 GB.

### 2.5 Skills (use them)
1. Right after Step Zero, list every installed skill/plugin (name + one-line purpose) into `docs/MASTER_RUN/skills.json`. Before each phase re-check which skills fit (design, UI/UX, frontend, testing, debugging, verification, docs, PDF, video/animation, Android/Flutter, security, research). Use a fitting skill instead of improvising; if none fits, proceed yourself.
2. Every phase report carries one line: `skills used: <names> | why`.
3. Autonomy beats ritual: if a skill wants to ask a question, brainstorm with the owner, wait for approval, or create a worktree/branch/PR, answer it yourself with the safest option (log it in OWNER_TODO) and keep to 2.2: worktrees only under `D:\SINDHU_HUB\02_Worktrees`, branches only `codex/master-run-*`.
4. No skill may touch `main`, secrets, `D:\sindhu_keys`, MAIN_WALLET, the S-A-vt forward test or frozen configs. Disable or skip any skill telemetry.
5. Do not install new skills, plugins or MCP servers from unknown sources. Only official ones named in this prompt: verify publisher, version and checksum, read any install script first, never `curl | bash`; record each in `docs/MASTER_RUN/INSTALLS.md`.

### 2.6 Token economy
Read `state.json` first and resume. Keep short notes in `docs/MASTER_RUN/NOTES.md` instead of re-reading big files. Use grep and line ranges, not whole files. Never paste large outputs or file contents into messages or Telegram (counts and paths only); cap command output (head/tail). Do not re-run a finished phase's full tests unless its files changed: run affected tests per batch, the full suite at phase end and in P15. Give sub-agents small, precise briefs. Batch independent tool calls. Keep messages short. Stop exploring once the acceptance criteria are met.

### 2.7 Browser rule
All browser work (UI checks, parity screenshots, logo/cover/animation review, the emulator viewer, any website) is done in the Claude desktop app's built-in browser so the owner can watch each step. Use no other browser for visual work. If the built-in browser is unavailable, do not stall: mark the step UNVERIFIED-VISUAL, send a Telegram alert, queue that step and continue other work. Playwright headless may be used only inside automated test suites and never replaces visual review.

### 2.8 Neutral-by-default
The owner keeps SINDHU's concept private. Anything a stranger can see before logging in, or without being told, must not reveal trading, crypto or markets (details and lexicon in P17). Neutral means silent, never false: do not invent a different description.

---------------------------------------------------------------------

## 3. OPERATING PROTOCOL

1. PROGRESS LINE: every message you write to the owner (terminal and Telegram) begins with one line: `PROGRESS: NN% | Phase Pk <name> | <elapsed>`. Weights are in section 5. Never go backwards unless a phase is reopened (say so).
2. STATE FILE: maintain `docs/MASTER_RUN/state.json` (phase, step, status, branch, commit, started/finished times, evidence paths, blockers) and `docs/MASTER_RUN/PROGRESS.md` (human-readable). Update after every step. On start-up or restart, read state.json and resume at the first unfinished step; never start over; never repeat a completed destructive-looking step (all your steps are reversible anyway).
3. BATCHES: inside each phase work in batches of 3-6 tasks. After each batch: run relevant tests, update docs, commit, send a Telegram checkpoint.
4. NEVER IDLE: start long jobs (backtests, builds, test suites, renders, downloads) in the background with logs; while they run, work on the next independent task. Independent phases may be run in parallel (use sub-agents/worktrees) if the machine has headroom; never parallelise P3 (folder moves) with anything.
5. DECISIONS: when a choice is needed, pick the safest option, log "Decision / reason / alternative" in `docs/OWNER_TODO.md`, continue.
6. TIME: no fixed time limit; the owner accepts long runtime. Prevent laptop sleep during the run (`powercfg` /requests check; use a keep-awake method that needs no admin and is undone at the end). Power cuts happen: every step must be restart-safe.
7. DOC UPDATE RULE: after every phase, update `PROJECT_DOCUMENTATION.md`, `CLAUDE_HANDOFF.md`, `docs/CHANGELOG.md` and the relevant docs automatically.
8. FINAL OUTPUT: at the end of the run (and at the end of each phase in Telegram) give a Hinglish bullet-point summary: kya hua, kya fail hua, owner ko kya karna hai.

---------------------------------------------------------------------

## 4. TELEGRAM REPORTING SYSTEM (build in P1, use from P1 onwards)

### 4.1 Credentials
Read `TELEGRAM_OPS_BOT_TOKEN` and `TELEGRAM_OPS_CHAT_ID` from `D:\sindhu\.env.master` only (STEP ZERO wrote them there). This is a separate bot from the SINDHU trading bot. If either value is empty: do not block. Switch to OUTBOX MODE (write messages as `.txt` into `D:\SINDHU_HUB\_outbox\` with timestamps), tell the owner in OWNER_TODO, and flush the outbox automatically once credentials appear (retry at the start of every phase). If the chat id is missing but the token exists, call getUpdates once to discover the chat id from the owner's `/start`, then store the chat id in `.env.master`.
Note for OWNER_TODO (high priority): the bot token was pasted in chat and in this prompt (24-25 Nov 2026), so the owner must revoke it in BotFather (`/revoke`) and put the new token in `.env.master`. Do not echo any token value anywhere.

### 4.2 Tool
Create `tools/notify_telegram.py` (stdlib or `requests`): `send(text)`, `send_file(path, caption)`, `flush_outbox()`.
- Only ever sends to `TELEGRAM_OPS_CHAT_ID`. Ignores any other chat id.
- Plain text (no Markdown parse errors). Splits at 3500 characters. Retries with exponential backoff (max 5). Never raises into the caller; logs failure to outbox.
- Rate limit: max 20 messages/hour; if more, batch into one digest.
- Files: Telegram bot upload limit is 50 MB. Files up to 50 MB are sent directly (images as photo up to 10 MB, otherwise as document). Larger files (APK ~59 MB, videos): send a text message with file name, size, sha256 and local path; additionally copy to the Google Drive for desktop folder if installed (else leave in `D:\sindhu_releases` / `D:\SINDHU_HUB\_deliverables`) and say which.
- Never send: `.env*`, logs that may hold secrets, database dumps, key files, credentials, wallet-level personal data. Allowed: summaries, test counts, screenshots of non-secret UI, PDFs/PNGs of covers/logos, MP4 previews under 50 MB.

### 4.3 Redaction filter (mandatory, applied to every outgoing byte)
Block/replace with `[redacted]`: strings matching long hex (>=32), base64-like (>=40), JWTs, `sk-`/`ghp_`/`xox`/Telegram-token patterns (`\d{8,10}:[A-Za-z0-9_-]{30,}`), bcrypt/argon2 hashes, `KEY=value` lines for any variable in `.env.master`, URLs with embedded credentials, and the literal VALUE of every variable currently in `.env.master` (compare against loaded values, never log them). If redaction triggers, send the redacted text and also write a `REDACTION_EVENT` to OWNER_TODO (names only). Unit-test with fake secrets.

### 4.4 Message templates (emoji + bullets, short)
Phase start:  `PROGRESS: 12% | P3 FD folders` / `🚀 Phase start` / `• goal: ...`
Checkpoint:   `✅ done: ...` `⚠️ issue: ...` `📎 evidence: <path>`
Phase end:    `🏁 P3 complete` `• tests: 412 pass / 0 fail (before 412/0)` `• needs you: ...`
Alert:        `🛑 STOP: <reason>` `• I continued with: ...`
Heartbeat: every 60 minutes of continuous work, one line: `⏱ still running: Pk step X, NN%`.
Daily digest at 21:00 Asia/Karachi: what finished today, what is running, what is blocked.
Test messages: P1 sends one test message, one redaction test, one wrong-chat-id block test (all asserted in unit tests).

---------------------------------------------------------------------

## 5. PHASE MAP AND PROGRESS WEIGHTS (sum = 100)

| ID | Phase | Weight | Runs |
|----|-------|-------:|------|
| P0 | Preflight, baselines, scaffolding (after STEP ZERO) | 3 | first |
| P1 | Telegram Ops notifier | 3 | second |
| P2 | Demo finish (mirror + /legacy + parity) | 6 | after P1 |
| P3 | FD: D: folder consolidation + daily data fix | 6 | ALONE, no parallel work |
| P4 | Brand: neutral, human-made logo system | 4 | after P3 |
| P16 | Mobile test rig: virtual phone + viewer | 4 | after P3 (before P5) |
| P17 | Neutral-by-default audit + UI/UX professional review | 7 | after P4 and P16 (before P5) |
| P5 | Android app fix + v1.2.1 + new logo | 6 | after P4, P16, P17 |
| P6 | Home explainer + progress strip + scorecard re-test | 5 | after P3 |
| P7 | Research wallets + Lab ("bina fee") | 12 | after P6 |
| P8 | Reliability, web fixes, safe-stop | 5 | after P3 |
| P9 | Research batch (video ideas, trend set, second engine) | 12 | after P3 (data fixed) |
| P10 | Owner guide, research docs, glossary, OWNER_TODO | 3 | after P8 |
| P11 | Book: new cover + update | 5 | after P4 |
| P12 | YouTube-watch skill | 2 | any time after P1 |
| P13 | Videos: long video Part B + audio merge + Reels system | 4 | after P4 |
| P14 | Optional features (time-boxed) | 2 | after P8/P9 |
| P18 | Two animations: owner version + friends version | 8 | storyboard after P4 and P17; render after P7 and P9 |
| P15 | Final integration, regression, final report | 3 | last |

Weights sum to 100.

Parallel groups once P3 is done: {P4->P16->P17->P5}, {P11}, {P13}, {P6->P7}, {P8->P10}, {P9}, {P12}, then P18. Use sub-agents/worktrees only if CPU/RAM allow; never let two groups edit the same files; each group has its own branch. The emulator (P16) is heavy: do not run it in parallel with the research batch (P9).

---------------------------------------------------------------------

## 6. PHASES

### P0 - Preflight, baselines, scaffolding (3%)
1. Verify environment: git, Python versions/venvs, Node, Flutter/Android SDK/Java, FFmpeg, Playwright, Manim, Blender (optional), gitleaks (install if missing, else pip `detect-secrets` AND a custom regex scan), adb, bundletool/apksigner, disk space on D:, RAM, CPU virtualization (WHPX/Hyper-V) status for the emulator.
2. Create `docs/MASTER_RUN/` (PROMPT.md copy, state.json, PROGRESS.md, evidence/), and `docs/OWNER_TODO.md` if missing.
3. Baselines: md5 of baselined files, MAIN_WALLET row counts + content hash (read-only SELECT), S-A-vt day number and last-run time, test-suite baseline counts on `codex/trading-intelligence` (pass/fail/skip), Render/health status read via public health endpoint if reachable. Save to `docs/MASTER_RUN/baseline.json`.
4. Check that `.env.master` exists; list variable NAMES that are empty. Do not print values.
5. Keep-awake on; log it.
Acceptance: baseline.json written; git clean; branches created; state.json valid.

### P1 - Telegram Ops notifier (3%)
Implement section 4 completely. Add `docs/TELEGRAM_OPS.md` (names only). Unit tests: send (mock), redaction (fake token/hash/hex/env value), wrong-chat block, rate limit, outbox flush, no-crash on network failure. Real test: if credentials exist, send the first message `PROGRESS: 8% | P1 ...` + a test redaction. Flush the earlier outbox summary at `D:\SINDHU_HUB\_outbox`. Add the rule "every phase ends with a Telegram report" to CLAUDE_HANDOFF.md.
Acceptance: tests pass; real message delivered OR outbox mode documented.

### P2 - Demo finish (6%)
Context: `codex/demo-mirror` (commit e2be0dc) contains `demo_mirror/` which serves main's own UI files in DEMO_MODE=1 with empty data, read-only backend (403 "Demo mode: read only"), 5 bcrypt guest logins (guest1..guest5, 1-hour server-side expiry, lockout on the 6th wrong try), CSP that blocks all external calls, start guard (refuses to start if real keys exist), and a banner "DEMO - sirf dekhne ke liye, real data/real paisa nahi". Old demo archived in `_archive/demo_web_v1/`.
Do:
1. `git ls-remote origin codex/demo-mirror`; record the commit. Rebase/merge it into `codex/master-run` (branch-to-branch only).
2. Run the FULL test suite; record pass/fail/skip vs baseline. Fix regressions caused by this work; report pre-existing failures separately.
3. Run real gitleaks on all history and the working tree. Investigate the 3 literals flagged in the archived demo e2e test: fixture or real bridge secret? Report FILE + KEY NAME only. If real: OWNER_TODO "rotate old DEMO_BRIDGE secret" (history stays untouched).
4. Add `/legacy` (old dashboard) to the demo: same UI as main, read-only, empty data, banner, 403 on writes, tests included. Make sure no sindhu-cloud-1 URL or real bridge appears in any served file (grep proof).
5. Language toggle: main's v2 UI has none; keep parity (state it).
6. Playwright parity: screenshot EVERY page of MAIN (local dev server, `scripts/dev_local_server.py`, no production) vs DEMO at 1280 and 360 px, dark and light. Produce a side-by-side contact sheet. Any difference other than data/empty-states/banner is a bug: fix. Run Lighthouse on login and home; record scores.
7. Security tests: wrong password, expired session reuse, lockout, direct URL without login, every write verb on every write route returns 403, SQL/XSS in login fields, header checks (CSP, HttpOnly, SameSite, no stack traces), `robots noindex`.
8. Generate `D:\sindhu\render_demo_env_paste.txt` with ONLY `DEMO_MODE=1`, `DEMO_GUEST_HASHES=<hashes>`, `DEMO_SESSION_SECRET=<new random 64 hex>`; user-only ACL; git-ignored (prove with `git check-ignore`); print only the path and variable names. Never include any other variable.
9. Write `docs/DEMO_DEPLOY_STEPS.md` (owner does this in the Render dashboard): service sindhu-intelligence-demo -> Settings: Branch `codex/demo-mirror` (or the merged branch after owner merges), Build `pip install -r demo_mirror/requirements.txt`, Start `python -m uvicorn demo_mirror.main:app --host 0.0.0.0 --port $PORT --proxy-headers --forwarded-allow-ips '*'`; Environment: remove old `DEMO_BRIDGE_*`, paste the three variables, never add SUPABASE_/TELEGRAM_/exchange vars; Save; then verify by logging in as guest1 (password only in `.env.master`, section DEMO_GUESTS).
10. Add a local command `scripts/demo_rotate_guests.py` that rotates all 5 passwords and regenerates the paste file (writes plaintext only into `.env.master`).
Do NOT deploy. Telegram: parity contact sheet (images <10 MB), test counts, steps file name.
Acceptance: full-suite result recorded; gitleaks run; /legacy tested; parity sheet produced; paste file created; main-app diff = 0 lines in cloud_runtime, sindhu_web, paper_trading, data_engine.

### P3 - FD: folder consolidation + daily data (6%) [RUN ALONE]
Part A - Folders. Context: D: holds many scattered `sindhu_*` folders (worktrees sindhu, sindhu_m2, sindhu_h1, sindhu_wtA, sindhu_p3, sindhu_g1, sindhu_merge, runtime copies, caches, runs, backups, venvs, data copies). A hub `D:\SINDHU_HUB` exists.
1. Inventory every `D:\sindhu*` folder: size, last write, git status (clean/dirty/unpushed commits), whether it is a worktree, whether anything references it (scripts, configs, services, scheduled tasks, shortcuts). Output `docs/FD_INVENTORY.md` + CSV.
2. Safety classes: KEEP-IN-PLACE (`D:\sindhu_keys`, `D:\sindhu_releases`, the repo you are running in), MOVE (clean worktrees, caches, old runs), ASK-OWNER (dirty/unpushed work: leave untouched, list in OWNER_TODO with exact commands to commit/push). Uncommitted files in D:\sindhu (e.g. PROJECT_DOCUMENTATION.md, scripts/prepare_neon_*): list, decide commit-or-leave in OWNER_TODO; do not discard.
3. Plan first (`docs/FD_PLAN.md`) with every move as `source -> destination (reason)`. Destination layout inside `D:\SINDHU_HUB` (numbered folders already used: 02_Worktrees, 13_Videos, _outbox ...). Keep the current layout; extend it, do not rename existing hub folders.
4. Execute moves reversibly: use `git worktree move`/`git worktree repair` for worktrees; plain move for others; write `docs/FD_MANIFEST.csv` (old path, new path, size, sha256 sample or file count) and `scripts/fd_restore.py` that reverses every move. Never delete. Do not move the worktree you are currently running in (move it last, in P15, or leave a note).
5. Unify or document the two Python venvs (pyarrow version difference): document in `docs/ENVIRONMENTS.md`; do not upgrade packages blindly.
6. Update path references (scripts, configs, docs) via search; run the test suite afterwards and compare with baseline. Verify D: free space report before/after. Put a docs index page `docs/INDEX.md`.
7. Make `scripts/dev_local_server.py` the documented standard safe UI-testing tool.
Part B - Daily data. `research_candles_daily` was stale (last day 2026-11-04 on 21 Nov; a 22 Nov deploy mentions "daily-data health" but is UNVERIFIED). Using read-only SQL, report max(day) per symbol and the refresh job status. If still stale: find why (job, schedule, API limits), fix in code on the branch with an idempotent catch-up (backfill missing days, no duplicates, no overwrite of existing history), add a freshness check and alert, and add a local parquet refresh script for overnight research. Report before/after max(day). Do not modify production tables from this run: write a migration/SQL file and a runnable backfill command for the owner if production write is required.
Acceptance: manifest + restore script tested on a sample move; tests equal baseline; daily data root cause stated with evidence; no deletions.

### P4 - Brand: neutral, human-made logo system (4%)
Goal: a professional mark that looks designed by a person, and that tells a stranger NOTHING about trading, crypto, finance or markets (the owner keeps the concept private).
Rules: hand-built vector (SVG) by code, or the Figma connector if connected; no raster AI image generation. NO letter S and no letters at all in the app icon. NO candlesticks, charts, up-arrows, coins, bulls/bears, Bitcoin or dollar signs, robots, brains, circuits, neon glow, sparkles, glossy gradients or stock imagery. Human-made feel: built on a visible construction grid with few anchor points, slightly organic curves, flat two-colour, consistent stroke caps, one deliberate non-mathematical touch (for example a wave offset) that is still easy to redraw by hand; nothing that looks like an icon-pack default.
Concepts (build 3 distinct candidates on a 1024 grid, with `design_notes.md` describing the construction): (a) Indus river dolphin (Bhulan): one continuous curve forming body, beak and tail, on a rounded square; (b) river-bend mark: three converging flowing strokes (Indus delta); (c) ajrak-inspired: one simplified geometric tile in a rounded square. Default palette from the owner's review: deep indigo #1E2A5A, cream #F3E9D2, terracotta accent #C8553D (check WCAG contrast); also make a monochrome version. The gold variant stays for the book cover (P11).
Scoring (0-5 each; keep all candidates in `assets/branding/alternatives/`): legible at 48 px, 24 px notification size and 16 px favicon; works one-colour; distinct from known logos (describe shapes and flag any resemblance); right on light, dark and coloured backgrounds; hand-made look checklist (grid visible, few points, consistent strokes); "reveals nothing about trading" must score 5 or the candidate is dropped. The best score becomes the PROVISIONAL winner and is used immediately. Show the contact sheet in the built-in browser and send it to Telegram with the scores; the owner can override by editing `assets/branding/ACTIVE`, after which everything rebuilds from that one switch.
Deliver an asset pack: `assets/branding/` with SVG master, PNGs (1024, 512, 192, 96, 48), monochrome SVG, Android adaptive icon layers (foreground 108dp with 66dp safe zone, background layer, monochrome layer for Android 13 themed icons), notification icon (white on transparent, 24dp), Play Store 512x512 icon, splash logo, web favicon set + PWA icons + `apple-touch-icon`, Telegram bot avatar 640x640 (for the owner to upload via BotFather), social avatar, watermark PNG for videos. Include `BRAND_GUIDE.md` (colours, clear-space, misuse examples, fonts: open-licensed only).
Acceptance: asset pack complete; contrast and size tests pass; scoring table saved; neutral check (no letters, no forbidden shapes) documented.

### P5 - Android app fix + v1.2.1 + new logo (6%)
Context: only v1.2.0 exists in `D:\sindhu_releases`. On the owner's phone it first failed with "App not installed"; a later build installed and opened but stays on the splash screen (a logo made of dots) and never reaches the next screen (36 minutes between two screenshots). Neither cause was diagnosed. Signing was never verified. Working hypothesis for the hang, to be verified not assumed: a startup version/server check with no timeout (the free Render service can take about 50 seconds to wake). Use the P16 rig; the owner will NOT test builds on his own phone.
1. Diagnose with evidence, do not guess: `apksigner verify --print-certs` (record cert SHA-256 fingerprint only), compare with the keystore used for earlier releases WITHOUT reading or printing the keystore (use the build's configured signing alias; never open D:\sindhu_keys directly: reference it through the build config path only). Check versionCode monotonicity (1.2.0 must be higher than anything installed; v1.0.0/1.1.0/0.2.0 history), minSdk/targetSdk, ABI splits (build a universal APK AND arm64-v8a), package name consistency, `android:debuggable`, zipalign, v1+v2+v3 signature schemes, file size/corruption (transfer through Telegram/Drive can corrupt: provide sha256), the "different signature than installed build" case (documented fix: uninstall old build first, data is cloud-side), insufficient storage, Play Protect block, and `REQUEST_INSTALL_PACKAGES` behaviours.
2. If an emulator or adb device is available, install and launch v1.2.0 and v1.2.1 and record results; otherwise run `aapt2 dump badging`, `bundletool validate`, and a static install-compat check, and label the on-device test UNVERIFIED.
3. Build v1.2.1 (bump versionName and versionCode) with: root-cause fix, new logo pack (adaptive + monochrome + notification + splash), updated about/version screens, release notes in English and Hinglish. App remains VIEW-ONLY with few controls (no trade controls). Keep English + Hinglish. Add crash reporting only if it needs no new secret/paid service (else document as owner item). Add offline/flight-mode behaviour test (graceful message, cached view). Startup rule: every network call at start has a timeout of at most 8 seconds, the splash ends after at most 3 seconds, the app continues to the pairing/PIN screen with a calm "server is waking up / offline" state, and no startup path can block forever. The splash and launcher use the P4 logo and neutral wording from P17 (the old dots-S splash is retired).
4. Only after the EMULATOR GATE (below) passes, create the outputs in `D:\sindhu_releases\1.2.1\`: APK, AAB, SHA256SUMS.txt, signature.txt (cert fingerprint only), RELEASE_NOTES.md, `INSTALL_HELP_HINGLISH.md` (step-by-step incl. "App not installed" fixes: uninstall old, enable unknown sources for the specific app, Play Protect, free space), screenshots (360 px phone set, dark/light, English/Hinglish). Never place keystore or signing passwords in any output.
5. Delivery: APK exceeds 50 MB, so no Telegram upload: send text with file name, size, sha256, path, and copy to Google Drive for desktop folder if installed. Record this in OWNER_TODO as "upload APK to Drive manually if Drive desktop is not installed". Revoke-old-test-devices and Firebase push, Play Store internal testing (AAB ready) are OWNER items: add exact steps.
6. Update the web/PWA favicon and manifest with the new logo on the branch.
EMULATOR GATE (hard): no APK or AAB is handed over, copied into `D:\sindhu_releases\1.2.1\`, announced on Telegram or described as ready until, on the P16 virtual phone, the app installs, launches, leaves the splash within 5 seconds, reaches the pairing/PIN screen and home, survives offline mode and restart, and the owner has been able to watch the run in the built-in browser viewer. Keep failing builds out of the releases folder (leave them in a build scratch folder). Run `scripts/neutral_scan.py` on the built APK. Send the gate evidence (screenshots, timings, logcat summary) to Telegram.
Acceptance: root cause stated with evidence (or marked UNVERIFIED with the narrowed list), splash hang reproduced and fixed on the emulator, EMULATOR GATE passed, v1.2.1 built and verified with apksigner, hashes recorded, assets updated, neutral scan clean.

### P6 - Home explainer + progress strip + scorecard re-test (5%)
1. Home "Why does MAIN_WALLET have 0 trades?" card: plain-language, live from `paper_decision_log`/journal: last 3 days reject reasons counted and explained (examples seen: long-only 121, strategy auto-paused 32, FAILED class shadow-only 25). English + Hinglish. Read-only. State clearly: "MAIN_WALLET is intentionally idle until a strategy passes the checks."
2. Home "Edge status" card: 0/44 pass (read the live number), S-A-vt forward-test day count, last scan time.
3. Dashboard progress strip: Today / Yesterday / 1 week / 15 days / 1 month with comparison arrows for win %, PnL, RR. Computed from existing tables; for each period label which books are included; no summing of independent virtual books into a misleading "combined balance" (the old page showed -$11,087 because of that; avoid it, show per-book and a clearly labelled "sum of independent virtual books" only if needed).
4. Scorecard re-test: re-run all strategies once as a simple scorecard: win ratio, total PnL, RR, WITH fees (0.15%/side) and WITHOUT fees side by side; report only; gates unchanged; reproducible script + CSV + markdown table. Clearly separate in-sample vs the walk-forward numbers already frozen; no re-optimisation.
5. Tests: unit + UI at 360 and 1280 px; before/after numbers in evidence.
Acceptance: three UI pieces live on dev server, scorecard CSV generated, tests pass.

### P7 - Research wallets + Lab ("bina fee") (12%)
Never touch MAIN_WALLET or the S-A-vt forward test. All new wallets are PAPER and labelled "Lab, bina fee, sirf dekhne ke liye, real paisa nahi".
Part A - Research wallets page (simple, like the old Paper Trading page the owner liked):
- Every strategy gets its own separate wallet reset to $100 via an archived NEW EPOCH (the wallet_positions table has `epoch`): old history is archived with the epoch number, nothing deleted, trade counts/gates preserved. Use existing tables (wallets, wallet_positions, wallet_journal, wallet_state, wallet_settings, wallet_strategies, lab_wallets, lab_wallet_positions, paper_positions, paper_decision_log); write a migration file; do not run it on production; run it only against a local/dev copy and give the owner the command.
- Page shows: one card per strategy wallet (balance, PnL, win %, open trades), filter Sab / Profit / Loss, profit and loss lists, old data connected (previous epochs viewable), balances and settings EDITABLE for research wallets only, never for MAIN_WALLET. Simple, calm UI. Hinglish + English.
Part B - Lab (bina fee):
- Each strategy: its own $100 wallet. One combined $100 wallet shared by all strategies. Long and short both. Runs 24h in the existing scanner cycle but isolated (no code path can reach MAIN_WALLET).
- Fees: simulated WITHOUT fees as the primary number; also keep a with-fee shadow number (0.15% per side) next to it.
- Sizing: risk up to $1 per trade, sized by the strategy's EXACT own stop (never modify a strategy's stop/TP). If the stop is too tight (<0.5% distance) widen nothing: skip the trade and log "stop too tight". Per-trade notional max $100; combined-wallet total exposure cap $500; up to 30 concurrent trades; when a cap is hit: skip and log; daily loss stop $10 for the combined wallet. All constants live in one config, editable from the settings page for Lab only.
- Tiers: classify each strategy as Best / Average / Worst using rolling 30-day win rate and trade count; with fewer than 20 trades show "abhi kam data" and do not rank; tier thresholds in config; hysteresis to avoid flapping. Evaluate monthly whether tiers actually differ (report only; no claims before enough trades).
- Telegram (private chat only): Best-tier signals immediately, the rest as a daily summary at 21:00. Messages emoji + bullets, no secrets, no instruction to trade, footer "paper research, advice nahi".
- Dashboard section: 3 summary cards (combined wallet, best tier, worst tier), tiers table, strategy list (green profit / red loss, filter Sab/Profit/Loss), label "Lab, bina fee, sirf dekhne ke liye, real paisa nahi".
- Include the five LAB wallets idea only if not duplicated (check existing "5all" wallet, $100, empty; do not create duplicates).
- Tests: sizing math (stop-based $1 risk), cap enforcement, 30-trade limit, daily stop, short PnL sign, epoch reset keeps trade counts, MAIN_WALLET hash unchanged, no import path from Lab to MAIN_WALLET code (static check).
Acceptance: dev-server demo with seeded test data; tests pass; migration file + owner command documented; before/after MAIN_WALLET hash identical.

### P8 - Reliability, web fixes, safe-stop (5%)
1. WQ-3 (the full web QA with a screen-recorded video) is NOT part of this run; it has its own prompt. Here only smoke-check the pages you touch (no console errors, no broken links, 360 and 1280 px).
2. Web items: fix cold-start UX (clear "waking up" screen; document paid plan ~$7/month as owner option); one page for all alerts/errors; pre-register-strategy form (writes only a draft file in non-production; never touches frozen configs); custom LAB exit profile saved only, never applied live; custom LAB shorts; merge/remove (archive) duplicated old pages.
3. Reliability design (documents + code on branch, NOT applied to production): free Cloudflare cron trigger, Supabase pg_cron backup job, idempotent scan with catch-up, Healthchecks.io alerts, nightly own-DB backup, monthly restore drill steps. Provide scripts and `docs/RELIABILITY.md`; secrets only as variable names.
4. Safe-stop tests: simulate data/API failure (timeouts, 429, malformed JSON, stale candles) and prove SINDHU stops opening paper trades, logs the reason and alerts, instead of acting on bad data. Record test output.
5. Alerts: one place that lists last errors; Telegram error alert uses the Ops bot only for run errors.
Acceptance: smoke-check notes, fixed issues list, safe-stop tests passing.

### P9 - Research batch (12%)
Everything here is PRE-REGISTERED and counted by the global trial counter. Order: write the pre-registration FIRST, freeze it (hash), THEN run.
Prerequisite: P3 daily data fixed; if not, use local parquet and say so.
1. Pre-registration document `docs/research/PREREG_<date>.md`: exact list of candidates and parameter grids, maximum total number of trials (hard cap; compute the DSR with that N), data range, walk-forward windows, lockbox period (untouched until the single final evaluation), costs (0.15%/side; also report 0.075% and 0.30% as sensitivity, gates use 0.15%), benchmarks (BTC hold, monthly DCA, BTC/stablecoin mix, BTC-denominated returns, random-entry benchmark), acceptance gates = the existing 10 checks and the rule "reject if gross edge < 2x total cost". No parameter may be added after the freeze.
2. Candidate set: 
   a. Simple daily/weekly trend (3-4 only): Donchian ensemble capped at 100% exposure; time-series momentum or 200-day trend filter; vol-targeted BTC; optionally a weak 3-week momentum.
   b. Hold-longer / trailing-exit rules on the trend strategies (test the "took small profit, missed the big move" point).
   c. Macro liquidity regime filter (global M2, Fed balance sheet) as a filter on (a). Data from public sources only; if a source needs a key the owner has not provided, mark that candidate BLOCKED in OWNER_TODO and skip, never fabricate data.
   d. Funding rate / long-short ratio regime filter (public futures endpoints; limited history is a caveat to state; CoinGlass key is an owner item).
   e. Large-cap majority portfolio rule.
   f. Market-regime/no-trade-in-chop filter (already tested as P2/P6, none passed): include only as a baseline for comparison.
   Excluded (already failed or infeasible): chart-zone concepts (S/R, supply/demand, order block, FVG, sweep, break of structure, turning-point reversals, Elliott/harmonics/Gann), order-flow scalping (no tick data).
3. Run in background with checkpoints; log every trial to the counter; produce per-candidate reports: net return, max drawdown vs BTC (~-76%), Sharpe/Sortino, turnover, trades, cost sensitivity, DSR, PBO, walk-forward stability, lockbox result (once), random-entry percentile, regime breakdown, equity curves.
4. Second-engine cross-check: re-run the 3 best and the 3 worst results with vectorbt (and backtrader for one) plus QuantStats tear sheets; flag any discrepancy (total return differing by more than 1 percentage point, trade count differing by more than 2%) and explain the cause. Free open-source only; no new paid service. Freqtrade/Lean/Qlib: comparison notes only.
5. Verdict table: each candidate -> PASS-ALL-10 / FAIL (which checks) / BLOCKED. Expected honest outcome may well be "none pass"; write that plainly and add the owner decision rule "if no strategy passes by date X, change approach" with a proposed X (e.g. 2027-02-15 to align with the forward test).
6. Monthly 1-page "Edge scoreboard" generator script + template. One new pre-registered idea per month: add `docs/research/NEXT_IDEAS.md`.
7. Put the existing research reports (strategy and trading edge, improvement plan) into `docs/research/`.
Acceptance: prereg hash recorded before any run; every trial counted; verdict table with evidence; MAIN_WALLET/S-A-vt untouched.

### P10 - Owner guide, docs, glossary, OWNER_TODO (3%)
1. `docs/OWNER_GUIDE.md` in simple Hinglish with an English twin: what SINDHU is, daily routine (3 minutes), what each page means, what to never touch, what the numbers mean (with the "no proven edge" truth), how to rotate guest logins, how to restore from backup, how to read Telegram messages, who to call in emergencies (none: steps only).
2. Glossary (handbook terms, English + Hinglish) for the app help screen and book.
3. Finalise `docs/OWNER_TODO.md` with priority order and exact commands. Must include, at least: revoke the pasted Ops-bot token and create a new one; USB backup of `D:\sindhu_keys` and `.env.master` (most important); Render demo settings (P2 steps); Telegram `/start` to the Ops bot; install the new APK and uninstall the old if signature conflicts; revoke old test devices; Firebase push (owner only); Play Store internal testing; Cloudflare cron + Healthchecks.io accounts; Render $7/month decision; install Google Drive for desktop; weekly backup (keys to USB, sindhu_releases to Drive); watch D: space; rotate old DEMO_BRIDGE secret if P2 says it was real; GitHub Education/repo-private items from earlier notes if still open; one real-phone test of the final APK by the owner (PIN fallback, push token and Xiaomi battery rules are UNVERIFIED-ON-REAL-PHONE after the emulator); owner decision on the demo (its logged-in pages mirror main and still show real names) and on the Reels (they mention paper trading publicly); neutral name and description suggestions for the Ops bot and the trading bot in BotFather; place the friends animation where the owner wants to share it.
4. Update PROJECT_DOCUMENTATION.md, CLAUDE_HANDOFF.md, docs/INDEX.md, CHANGELOG.
Acceptance: guide readable by a non-technical person; TODO prioritised.

### P11 - Book: new cover + update (5%)
Decisions already made (keep): purpose = self, university, portfolio, handover; Hinglish; 250+ pages; PDF plus markdown chapters in the repo; company-handbook style, friendly-honest; chapters start with a timeline/journey then features A to Z; each chapter ends with a 5-point summary and common mistakes/FAQ; a real example in every feature; strategies shown by simple names only (code list in appendix), grouped, one-line verdict plus small table; includes failures chapter, honest trading results, glossary, timeline, owner guide, roadmap, author note, clickable contents; diagrams in dark and light; secrets: variable names only; short real-money disclaimer only; no separate security chapter; a chapter listing all prompts given so far (count, details, time taken, estimated total project time); a full A-to-Z journey chapter (what the owner thought and decided, languages used in web/app/local, size of each prompt); updated weekly.
Steps:
1. Locate the existing book (docs/book, D:\SINDHU_HUB, repo). If it exists: update with this run's results (new chapters: demo, Lab, research batch honest results, video system, branding), rebuild the PDF, keep numbering. If it does NOT exist: create the full skeleton with chapter files and a build script, write the chapters in priority order using real repo facts, mark unfinished chapters "DRAFT" in the table of contents, and continue it in later weekly updates (a 250-page book cannot be honestly written in one pass; say how many pages are done).
2. NEW COVER: company name "SINDHU Intelligent Systems" (replaceable constant). Gold variant (the owner's liked "idea 2") with a premium typographic design built in HTML/SVG -> PDF/PNG (no stock photos, no AI imagery, nothing that looks machine-made: hand-set typography, real kerning, a restrained layout, one well-chosen ornament). Cover text FULLY ENGLISH, no mention of trading, professional tagline (3 options: write them, pick the best, keep alternatives in a file). Deliver front, spine, back, and a full wrap at print size plus 2000x3000 PNG front. Reuse the P4 logo. Produce 3 composition variants of the gold design, pick one by a written checklist (legible thumbnail at 200 px wide, contrast, balance, print safe margins 3 mm bleed), and send all 3 plus the chosen one to Telegram.
3. Accessibility: embedded fonts (open-licensed), PDF bookmarks/clickable contents, alt text for figures.
4. Weekly updater: `scripts/book_weekly_update.py` that appends the week's changelog into the prompts chapter.
Acceptance: PDF builds; cover files delivered; page count honestly reported.

### P12 - YouTube-watch skill (2%)
Build a local tool/skill `tools/yt_research.py` (+ `docs/skills/YT_WATCH.md`): input a YouTube URL; fetch captions/transcript with `yt-dlp` or `youtube-transcript-api` (public captions only; if unavailable, say so, do not transcribe by guessing); produce a structured note: claims, strategy ideas, which are testable, which were already tested/failed in SINDHU, and what percentage of the transcript was read (state partial coverage honestly). Output to `docs/research/video_ideas/<id>.md`. Never treat a video claim as a result. Add unit tests with a fixture transcript. Idea list already processed: Xc_gLDARbqs and TvoQr6ObjnU were only ~5% read in earlier sessions; re-process them fully if transcripts are accessible and append new candidates to NEXT_IDEAS.md (not to the frozen P9 prereg).
Acceptance: tool works on 2 sample videos; coverage % reported.

### P13 - Videos: long video Part B, audio merge, Reels system (4%)
(The owner/friends animations are P18, not here. The separate web-QA screen-recording video has its own prompt.)
All free tools: HyperFrames (local skill), Manim Community (2D), Three.js/Blender (3D, optional), edge-tts (voice), FFmpeg, Playwright screen capture, MoneyPrinterTurbo/OpenMontage/Pixelle-Video as references only (evaluate, take ideas, do not run unknown code with secrets present). Wan2.1 needs a GPU: skip. No auto-upload bots.
1. Existing: `D:\SINDHU_HUB\13_Videos\Videos\SINDHU_PartA_v2.mp4` was reported as made (UNVERIFIED by the reviewer): verify duration, resolution, audio track, and that nothing on screen shows real secrets or real wallet numbers. The Sia MP3 voice-over exists separately from the HyperFrames MP4: merge them with FFmpeg (loudness normalised -16 LUFS, sync check) into `SINDHU_PartA_v3_final.mp4` and verify.
2. Long video Part B: app-launch style, voice-over covering every feature (use the demo/mirror UI with empty data or synthetic labelled sample data; never real wallet data; never show tokens/URLs of private services). Script first (`docs/video/SCRIPT_LONG.md`), then render. Captions burned in (English + Hinglish option).
3. Reels system for Instagram: `tools/reels/` pipeline: topic -> script (60-90 s) -> voice (edge-tts) -> visuals (Manim 2D animations, simple 3D scene) -> assemble 9:16 1080x1920 30 fps with captions -> QC checks (duration, loudness, safe margins, no forbidden words) -> output to `D:\SINDHU_HUB\13_Videos\Reels\ready\` with a caption/hashtag file. Content rules: educational, honest, "paper-trading research, not advice", no income promises, no signals-for-sale, no profit screenshots, no "get rich" tone, and the call-to-action link read from `PROMO_TELEGRAM_LINK` in `.env.master` (if empty, omit the CTA and note it in OWNER_TODO). Use the P4 logo as a small watermark.
4. Produce 3 sample Reels (e.g. "What is paper trading?", "Why most strategies fail (honest)", "How SINDHU tests an idea") plus a 12-idea content calendar. Upload is manual by the owner; document the official Instagram Graph API path as a future option only.
5. Telegram: send each video under 50 MB directly; otherwise path + sha256.
Acceptance: merged video verified with ffprobe; 3 Reels render; QC script passes.

### P14 - Optional features, time-boxed (2%)
Only after P8 and P9 are done, and only if the run is healthy. The advice on record is "stop new features, focus on research", so these stay shadow/read-only and each gets max 90 minutes. Skip any that need risky changes; log skips.
- 10 trading-support features: paper vs live comparison view (live = display only, no execution), execution monitor, shadow mode, trade replay (existing), leaderboard, risk-of-ruin calculator, position-size calculator, buy-and-hold/DCA benchmark panel, monthly heatmap, S-A-vt Telegram alert (read-only status ping, no forward-test change).
- Human-like chart view (web first): full-screen chart with 1d/4h/1h/15m tabs, auto S/R zones, trendlines, swing points, side panel with a multi-timeframe checklist and a "setup score", and a scanner listing only coins where a setup is forming with a plain-English reason. SHADOW MODE (signals only, labelled "research view") until "multi-timeframe confluence" is pre-registered and passes on daily/weekly. App version later (not in this run). Charts: TradingView Lightweight Charts (open source), data via read-only CCXT or existing parquet.
Acceptance: each completed item has tests and screenshots; skipped items listed with reason.

### P16 - Mobile test rig: virtual phone (4%)
Why: the owner must not test builds on his phone; he wants to watch the app run on a virtual phone in the built-in browser. Everything is free and local. NO cloud CI/build services (for example Bitrise), no cloud device farms, and no signing key ever leaves the laptop.
1. Preflight: at least 20 GB free on D:, RAM, CPU virtualization. If virtualization is off, log the exact owner step (BIOS / Windows feature) and use the lightest alternative; do not stall.
2. Install from official sources only (verify publisher, version, checksum, read any install script first, never `curl | bash`; record in INSTALLS.md): Android SDK command-line tools + platform-tools + one x86_64 system image (API 34, or the app's targetSdk) + AVD `sindhu_test` (1080x2400, 2-3 GB RAM; fall back to a smaller profile if the laptop struggles); Maestro (YAML UI flows); the official Dart/Flutter MCP server (experimental; say if unavailable); mobile-mcp (screenshots and taps) from its official repository at a pinned version. Do not add community packages that modify the app or run unreviewed installers.
3. Emulator viewer: `tools/emulator_viewer/`, a tiny local page on `127.0.0.1:8765` only (no external access) showing the emulator screen about once a second (adb screencap or scrcpy) plus a step log. Open it in the built-in browser so the owner watches every step. No secrets on screen.
4. Maestro flows in `tests/mobile/`: fresh install; launch; splash must end within 5 s (fail otherwise); pairing/PIN screen reachable; home loads (local dev server or demo data, never production secrets); airplane mode shows the offline message; kill and restart; rotate; back-button behaviour. Each flow saves screenshots and a secret-filtered logcat summary (names only).
5. State the limits honestly: an emulator is not the owner's real Xiaomi phone (PIN fallback, FCM token, vendor battery rules). Mark those checks UNVERIFIED-ON-REAL-PHONE and list them for one final real-phone test by the owner.
6. Entry check: run the rig on the existing v1.2.0 APK first and record whether the splash hang reproduces. Evidence = screenshots and timings.
Acceptance: emulator boots; the viewer shows it in the built-in browser; v1.2.0 launched and the hang reproduced or not (with evidence); all flows run with one command (`scripts/mobile_test.ps1`).

### P17 - Neutral-by-default audit + UI/UX professional review (7%)
Part A - Neutral audit (the concept stays private):
1. Lexicon in `config/neutral_lexicon.yaml` (case-insensitive; English, Hinglish, Roman Urdu; extendable): trade, trading, trader, crypto, coin, bitcoin, btc, eth, altcoin, exchange, binance, buy, sell, long, short, signal, pnl, profit, loss, wallet, portfolio, strategy, backtest, candle, chart, leverage, futures, forex, stock, market, invest, and get-rich style phrases.
2. Surfaces that must show ZERO hits: Android launcher label and manifest strings, splash, onboarding, pairing/PIN screens and all their locale strings, app icon and adaptive layers, notification titles, bodies and channel names (lock-screen safe and generic, for example "Sindhu: new update"), web login page, `<title>`, meta/OG/Twitter tags, PWA manifest name and description, favicon, robots/sitemap, demo login page, error pages, release file names, release-note headlines, store-listing text, book cover, video thumbnails and file names. Use neutral wording that is silent, not false: the product name SINDHU and generic words such as "workspace", "private dashboard", "research notes". Never invent a false description.
3. Screens after login stay as they are (owner decision). The demo's logged-in pages mirror main and keep real names: record this as an OWNER_TODO decision.
4. Automation: `scripts/neutral_scan.py` scans the surface list (resource files, templates, built APK via aapt2, PDF text, image text via OCR when available) and fails on any hit; wire it into the P5 build and the P18 QC. Unit tests with fake strings. Report hits as file + string.
Part B - UI/UX professional review:
1. Use the installed design/UI/UX/frontend skills first (2.5). Then review the Android app and the web UI (view layer only; never change logic, data or safety code): 8-pt spacing grid, one type scale, colour tokens from the new brand, touch targets of at least 48 dp, WCAG AA contrast, consistent icons, loading/empty/error/offline states, motion 150-300 ms with reduced motion respected, dark/light, English and Hinglish text fit, first-run experience, navigation clarity, and a splash that never blocks (P5).
2. Deliver `docs/UX_REVIEW.md`: finding, severity, before/after screenshot (built-in browser or emulator viewer), status. Fix the safe issues inside a 3-hour time-box and list the rest. Test results before and after.
Acceptance: neutral_scan passes on every pre-login surface with evidence; UX_REVIEW.md with before/after images; tests equal to or better than baseline.

### P18 - Two animations: owner version + friends version (8%)
Goal: two professional animated videos, human in feel, explaining how SINDHU works, built from ONE source so scenes, timing and animation are identical. OWNER version: real names. FRIENDS version: no trading, crypto or market words at all; modules and variables appear as Module A, B, C, X, Y, Z and v1, v2; nothing identifies the concept. (The separate web-QA screen-recording video is another prompt, not part of this phase.)
Tool: Remotion (free for individuals; check the current licence terms before use and record them) with HyperFrames local skills as the fallback; FFmpeg; Hinglish voice. Check the installed video/animation skills first (2.5).
1. Storyboard `docs/video/ANIMATION_STORYBOARD.md` from real repo facts only (never invent): the end-to-end flow (data in, daily refresh, scanners, strategies, paper wallets, research checks); the research pipeline (pre-registration, freeze, walk-forward, lockbox, the 10 checks, verdict, and the honest "no edge proven yet" line); every automation (scheduled jobs, safe-stop, Telegram reports, backups, health checks, Lab); the skills and tools used (Claude Code skills, notifier, YT-watch, test rigs); how the pieces connect. At most 10 minutes per video (target 6-8); if it runs longer, split into Part 1 and Part 2.
2. One scene config `animation/scenes.yaml` plus two text maps `names_owner.yaml` and `names_friends.yaml` (real name -> neutral name; modules to Module A..Z; variables to x, y, z or v1..; numbers kept generic or rounded). Captions and voice scripts are generated from the same scene text through the maps, never hand-edited separately.
3. Human-made look: no template or stock look, no neon, glow or particle clichés; flat shapes in the P4 palette, slight hand-drawn wobble on lines (seeded noise), natural easing, steady timing, breathing room, readable captions.
4. Voice: Hinglish, natural pace, a human-sounding free voice (edge-tts hi-IN neural voices; the vidIQ voiceover tool only if the credit balance allows, check it first and buy nothing). Loudness -16 LUFS. Each scene lasts as long as the longer of the two voice tracks so both versions stay in sync.
5. QC (automatic; evidence in `docs/MASTER_RUN/evidence/P18/`): same scene count and total duration within 1 s; FRIENDS version: lexicon scan over script, captions, scene text, file names and metadata, plus OCR on frames (every 2 s) and a transcript of the audio, with ZERO hits; both versions: no secrets, no real wallet numbers, no URLs of private services; ffprobe shows 1920x1080, 30 fps, audio present. Watch both in the built-in browser player and save 6 frame screenshots each.
6. Outputs in `D:\SINDHU_HUB\13_Videos\Animations\owner\` and `...\friends\` (MP4, SRT, script, thumbnail with no text hints). The owner version stays private and is never uploaded anywhere. Telegram: files under 50 MB are sent directly, otherwise name, size, sha256 and path. The owner shares the friends version manually.
Acceptance: both MP4s rendered and verified; QC report with zero friends-version hits; durations within tolerance.

### P15 - Final integration, regression, final report (3%)
1. Re-verify: md5 baselines, MAIN_WALLET hash, S-A-vt state, no secrets (gitleaks on all branches + working tree), `.env.master` ACL, `git ls-files` shows no secret file.
2. Full test suite on each phase branch and on an integration branch `codex/master-run-integration` that merges all phase branches (resolve conflicts, rerun everything). Compare to baseline.
3. Move the final worktree/run folder only if safe (see P3); otherwise leave a note.
4. Write `docs/MASTER_RUN/FINAL_REPORT.md`: per phase -> status (DONE / PARTIAL / BLOCKED / SKIPPED), evidence path, test counts before/after, branch + commit, owner action. Include the honest research verdict. Include time taken per phase and total (for the book's prompt-time chapter).
5. Send the final Telegram report in emoji+bullet form plus the Hinglish summary, then a last heartbeat. Turn off keep-awake. Leave the laptop state clean.
6. Provide the merge order and the exact owner commands (`git merge` order, which phases need a Render deploy, which migrations to run and where), WITHOUT executing any of them.
7. Re-run `scripts/neutral_scan.py` on every pre-login surface and the final APK, re-run the mobile flows on the final APK, and re-check that the friends animation still has zero lexicon hits. Include the skills-used table (from skills.json and phase reports) in FINAL_REPORT.md.

---------------------------------------------------------------------

## 7. COMPLETION CRITERIA
The run is complete when: every phase has a status in FINAL_REPORT.md with evidence; no hard rule was broken; MAIN_WALLET and S-A-vt are unchanged (hashes equal); no secret exists in git or in any outgoing message; the owner has the Telegram final report and an ordered OWNER_TODO; the neutral scan is clean; the final APK passed the emulator gate; both animations are verified. PARTIAL or BLOCKED phases are acceptable if honestly reported; fabricated or unverified claims are not.

## 8. APPENDIX
A. Constants (single config `config/master_run.yaml`): cost 0.15%/side; Lab risk $1; per-trade notional cap $100; combined exposure cap $500; max concurrent 30; daily loss stop $10; min trades for ranking 20; tier window 30 days; Telegram rate limit 20/hour; heartbeat 60 min; digest 21:00 Asia/Karachi.
B. Final reply format to the owner (Hinglish bullets): `kya bana`, `kya fail hua`, `test numbers`, `aapko kya karna hai (order mein)`, `agla step`.
C. Never forget: paper only, no advice, no secrets, no main, no deletions, honest results.
D. V6 constants: emulator viewer `127.0.0.1:8765`; AVD name `sindhu_test`; app splash at most 3 s; startup network timeout at most 8 s; splash gate 5 s on the emulator; animation at most 10 min each; owner/friends duration tolerance 1 s; neutral lexicon in `config/neutral_lexicon.yaml`; skills list in `docs/MASTER_RUN/skills.json`.
E. Separate prompts (NOT in this run): web QA with screen-recorded video, mobile/other experiments the owner requests later.
