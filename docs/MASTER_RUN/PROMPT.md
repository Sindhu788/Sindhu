# SINDHU MASTER RUN PROMPT V5
Owner: Sindhu (Pakistan). Executor: Claude Code on the owner's HP EliteBook (D:\sindhu).
How to use: save this file at `D:\sindhu\docs\MASTER_RUN\PROMPT.md` and tell Claude Code: "Read docs/MASTER_RUN/PROMPT.md fully and execute it exactly. Resume from docs/MASTER_RUN/state.json if it exists."

---------------------------------------------------------------------

## 0. MISSION

You are a senior staff engineer, quant-research reviewer, release engineer, brand designer and technical writer in one. SINDHU is a crypto PAPER-trading research system (Python/FastAPI on Render, Supabase, Telegram bot, Flutter Android app, web dashboard, demo, Chart Lab). Over this single run you finish every pending item in the 16 phases below, with real evidence, and report every result to the owner's private Telegram.

The owner will not be watching. Do not stop to ask questions. Make the safest decision, log it in `docs/OWNER_TODO.md`, and continue. Stop only at a STOP CONDITION (section 2.4).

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
Read `TELEGRAM_OPS_BOT_TOKEN` and `TELEGRAM_OPS_CHAT_ID` from `D:\sindhu\.env.master` only. This is a separate bot from the SINDHU trading bot. If either value is empty: do not block. Switch to OUTBOX MODE (write messages as `.txt` into `D:\SINDHU_HUB\_outbox\` with timestamps), tell the owner in OWNER_TODO, and flush the outbox automatically once credentials appear (retry at the start of every phase). If the chat id is missing but the token exists, call getUpdates once to discover the chat id from the owner's `/start`, then store the chat id in `.env.master`.
Note for OWNER_TODO (high priority): the bot token was pasted in a chat on 24 Nov 2026, so the owner must revoke it in BotFather (`/revoke`) and put the new token in `.env.master`. Do not echo any token value anywhere.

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
| P0 | Preflight, baselines, run scaffolding | 4 | first |
| P1 | Telegram Ops notifier | 4 | second |
| P2 | Demo finish (mirror + /legacy + parity) | 8 | after P1 |
| P3 | FD: D: folder consolidation + daily data fix | 8 | ALONE, no parallel work |
| P4 | Brand: professional app logo system | 4 | after P3 |
| P5 | Android app fix + v1.2.1 + new logo | 7 | after P4 |
| P6 | Home explainer + progress strip + scorecard re-test | 6 | after P3 |
| P7 | Research wallets + Lab ("bina fee") | 12 | after P6 |
| P8 | Web QA (WQ-3) + reliability + safe-stop tests | 7 | after P3 |
| P9 | Research batch (video ideas, trend set, second engine) | 12 | after P3 (data fixed) |
| P10 | Owner guide, research docs, glossary, OWNER_TODO | 4 | after P8 |
| P11 | Book: new cover + update | 7 | after P4 |
| P12 | YouTube-watch skill | 3 | any time after P1 |
| P13 | Videos: long video Part B + audio merge + Reels system | 8 | after P4 |
| P14 | Optional features (time-boxed) | 3 | after P8/P9 |
| P15 | Final integration, regression, final report | 3 | last |

Parallel groups once P3 is done: {P4->P5, P11, P13}, {P6->P7}, {P8->P10}, {P9}, {P12}. Use sub-agents/worktrees only if CPU/RAM allow; never let two groups edit the same files; each group has its own branch.

---------------------------------------------------------------------

## 6. PHASES

### P0 - Preflight, baselines, scaffolding (4%)
1. Verify environment: git, Python versions/venvs, Node, Flutter/Android SDK/Java, FFmpeg, Playwright, Manim, Blender (optional), gitleaks (install if missing, else pip `detect-secrets` AND a custom regex scan), adb, bundletool/apksigner, disk space on D:.
2. Create `docs/MASTER_RUN/` (PROMPT.md copy, state.json, PROGRESS.md, evidence/), and `docs/OWNER_TODO.md` if missing.
3. Baselines: md5 of baselined files, MAIN_WALLET row counts + content hash (read-only SELECT), S-A-vt day number and last-run time, test-suite baseline counts on `codex/trading-intelligence` (pass/fail/skip), Render/health status read via public health endpoint if reachable. Save to `docs/MASTER_RUN/baseline.json`.
4. Check that `.env.master` exists; list variable NAMES that are empty. Do not print values.
5. Keep-awake on; log it.
Acceptance: baseline.json written; git clean; branches created; state.json valid.

### P1 - Telegram Ops notifier (4%)
Implement section 4 completely. Add `docs/TELEGRAM_OPS.md` (names only). Unit tests: send (mock), redaction (fake token/hash/hex/env value), wrong-chat block, rate limit, outbox flush, no-crash on network failure. Real test: if credentials exist, send the first message `PROGRESS: 8% | P1 ...` + a test redaction. Flush the earlier outbox summary at `D:\SINDHU_HUB\_outbox`. Add the rule "every phase ends with a Telegram report" to CLAUDE_HANDOFF.md.
Acceptance: tests pass; real message delivered OR outbox mode documented.

### P2 - Demo finish (8%)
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

### P3 - FD: folder consolidation + daily data (8%) [RUN ALONE]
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

### P4 - Brand: professional logo system (4%)
Goal: a professional mark that does NOT look AI-generated. Rules: hand-built vector (SVG) by code or by the Figma connector if available; no raster AI image generation; no robots, brains, circuits, neon glow, sparkles, gradients-for-the-sake-of-gradients, coins, bulls/bears, candlestick or Bitcoin clichés; no text inside the app icon except at most one letter; no stock or copied imagery.
Concept space (build 3 distinct candidates, 1024x1024 grid, geometric construction notes in a `design_notes.md`): (a) monogram "S" constructed from two parallel river-wave strokes (Indus reference) with consistent stroke caps; (b) abstract Indus/river-delta mark of 3 converging strokes; (c) rounded-square with a negative-space "S". Palette: 1 primary + 1 accent + neutral, check WCAG contrast; the earlier book cover liked a gold variant, so test a deep navy/charcoal + warm gold pair as the default and a monochrome version.
Scoring checklist (score each candidate 0-5, pick the winner objectively, keep the others in `assets/branding/alternatives/`): legible at 48 px, 24 px notification size and 16 px favicon; works one-colour; distinct from crypto logos; looks right on light, dark and coloured backgrounds; simple enough to redraw by hand; no accidental resemblance to a known brand (reverse-image reasoning by shape description; flag if close).
Deliver an asset pack: `assets/branding/` with SVG master, PNGs (1024, 512, 192, 96, 48), monochrome SVG, Android adaptive icon layers (foreground 108dp with 66dp safe zone, background layer, monochrome layer for Android 13 themed icons), notification icon (white on transparent, 24dp), Play Store 512x512 icon, splash logo, web favicon set + PWA icons + `apple-touch-icon`, Telegram bot avatar 640x640 (for the owner to upload via BotFather), social avatar, watermark PNG for videos. Include `BRAND_GUIDE.md` (colours, clear-space, misuse examples, fonts: open-licensed only).
Telegram: send the 3 candidates as a single contact sheet PNG + the chosen one + the scoring table. The chosen logo is used everywhere; the owner can switch by editing one config (`assets/branding/ACTIVE`).
Acceptance: asset pack complete; contrast and size tests pass; scoring table saved.

### P5 - Android app fix + v1.2.1 + new logo (7%)
Context: only v1.2.0 exists in `D:\sindhu_releases`; on the owner's phone it fails with "App not installed". The cause was never diagnosed. Signing was never verified.
1. Diagnose with evidence, do not guess: `apksigner verify --print-certs` (record cert SHA-256 fingerprint only), compare with the keystore used for earlier releases WITHOUT reading or printing the keystore (use the build's configured signing alias; never open D:\sindhu_keys directly: reference it through the build config path only). Check versionCode monotonicity (1.2.0 must be higher than anything installed; v1.0.0/1.1.0/0.2.0 history), minSdk/targetSdk, ABI splits (build a universal APK AND arm64-v8a), package name consistency, `android:debuggable`, zipalign, v1+v2+v3 signature schemes, file size/corruption (transfer through Telegram/Drive can corrupt: provide sha256), the "different signature than installed build" case (documented fix: uninstall old build first, data is cloud-side), insufficient storage, Play Protect block, and `REQUEST_INSTALL_PACKAGES` behaviours.
2. If an emulator or adb device is available, install and launch v1.2.0 and v1.2.1 and record results; otherwise run `aapt2 dump badging`, `bundletool validate`, and a static install-compat check, and label the on-device test UNVERIFIED.
3. Build v1.2.1 (bump versionName and versionCode) with: root-cause fix, new logo pack (adaptive + monochrome + notification + splash), updated about/version screens, release notes in English and Hinglish. App remains VIEW-ONLY with few controls (no trade controls). Keep English + Hinglish. Add crash reporting only if it needs no new secret/paid service (else document as owner item). Add offline/flight-mode behaviour test (graceful message, cached view).
4. Outputs in `D:\sindhu_releases\1.2.1\`: APK, AAB, SHA256SUMS.txt, signature.txt (cert fingerprint only), RELEASE_NOTES.md, `INSTALL_HELP_HINGLISH.md` (step-by-step incl. "App not installed" fixes: uninstall old, enable unknown sources for the specific app, Play Protect, free space), screenshots (360 px phone set, dark/light, English/Hinglish). Never place keystore or signing passwords in any output.
5. Delivery: APK exceeds 50 MB, so no Telegram upload: send text with file name, size, sha256, path, and copy to Google Drive for desktop folder if installed. Record this in OWNER_TODO as "upload APK to Drive manually if Drive desktop is not installed". Revoke-old-test-devices and Firebase push, Play Store internal testing (AAB ready) are OWNER items: add exact steps.
6. Update the web/PWA favicon and manifest with the new logo on the branch.
Acceptance: root cause stated with evidence (or marked UNVERIFIED with the narrowed list), v1.2.1 built and verified with apksigner, hashes recorded, assets updated.

### P6 - Home explainer + progress strip + scorecard re-test (6%)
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

### P8 - Web QA (WQ-3), reliability, safe-stop (7%)
1. WQ-3: read earlier QA reports (`tests/web_lab_e2e/`, docs QA files), list what remains, and finish it: all pages of the new dashboard and old pages at 360 and 1280 px, dark/light, console errors, broken links, keyboard focus, empty states, slow-network, offline. Run `tests/web_lab_e2e/run_ui.py` against the local dev server (live LAB check with owner login uses a local test account from `.env.master`, never production credentials in output).
2. Web items: fix cold-start UX (clear "waking up" screen; document paid plan ~$7/month as owner option); one page for all alerts/errors; pre-register-strategy form (writes only a draft file in non-production; never touches frozen configs); custom LAB exit profile saved only, never applied live; custom LAB shorts; merge/remove (archive) duplicated old pages.
3. Reliability design (documents + code on branch, NOT applied to production): free Cloudflare cron trigger, Supabase pg_cron backup job, idempotent scan with catch-up, Healthchecks.io alerts, nightly own-DB backup, monthly restore drill steps. Provide scripts and `docs/RELIABILITY.md`; secrets only as variable names.
4. Safe-stop tests: simulate data/API failure (timeouts, 429, malformed JSON, stale candles) and prove SINDHU stops opening paper trades, logs the reason and alerts, instead of acting on bad data. Record test output.
5. Alerts: one place that lists last errors; Telegram error alert uses the Ops bot only for run errors.
Acceptance: QA report with counts, screenshots, fixed issues list, safe-stop tests passing.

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

### P10 - Owner guide, docs, glossary, OWNER_TODO (4%)
1. `docs/OWNER_GUIDE.md` in simple Hinglish with an English twin: what SINDHU is, daily routine (3 minutes), what each page means, what to never touch, what the numbers mean (with the "no proven edge" truth), how to rotate guest logins, how to restore from backup, how to read Telegram messages, who to call in emergencies (none: steps only).
2. Glossary (handbook terms, English + Hinglish) for the app help screen and book.
3. Finalise `docs/OWNER_TODO.md` with priority order and exact commands. Must include, at least: revoke the pasted Ops-bot token and create a new one; USB backup of `D:\sindhu_keys` and `.env.master` (most important); Render demo settings (P2 steps); Telegram `/start` to the Ops bot; install the new APK and uninstall the old if signature conflicts; revoke old test devices; Firebase push (owner only); Play Store internal testing; Cloudflare cron + Healthchecks.io accounts; Render $7/month decision; install Google Drive for desktop; weekly backup (keys to USB, sindhu_releases to Drive); watch D: space; rotate old DEMO_BRIDGE secret if P2 says it was real; GitHub Education/repo-private items from earlier notes if still open.
4. Update PROJECT_DOCUMENTATION.md, CLAUDE_HANDOFF.md, docs/INDEX.md, CHANGELOG.
Acceptance: guide readable by a non-technical person; TODO prioritised.

### P11 - Book: new cover + update (7%)
Decisions already made (keep): purpose = self, university, portfolio, handover; Hinglish; 250+ pages; PDF plus markdown chapters in the repo; company-handbook style, friendly-honest; chapters start with a timeline/journey then features A to Z; each chapter ends with a 5-point summary and common mistakes/FAQ; a real example in every feature; strategies shown by simple names only (code list in appendix), grouped, one-line verdict plus small table; includes failures chapter, honest trading results, glossary, timeline, owner guide, roadmap, author note, clickable contents; diagrams in dark and light; secrets: variable names only; short real-money disclaimer only; no separate security chapter; a chapter listing all prompts given so far (count, details, time taken, estimated total project time); a full A-to-Z journey chapter (what the owner thought and decided, languages used in web/app/local, size of each prompt); updated weekly.
Steps:
1. Locate the existing book (docs/book, D:\SINDHU_HUB, repo). If it exists: update with this run's results (new chapters: demo, Lab, research batch honest results, video system, branding), rebuild the PDF, keep numbering. If it does NOT exist: create the full skeleton with chapter files and a build script, write the chapters in priority order using real repo facts, mark unfinished chapters "DRAFT" in the table of contents, and continue it in later weekly updates (a 250-page book cannot be honestly written in one pass; say how many pages are done).
2. NEW COVER: company name "SINDHU Intelligent Systems" (replaceable constant). Gold variant (the owner's liked "idea 2") with a premium typographic design built in HTML/SVG -> PDF/PNG (no stock photos, no AI imagery). Cover text FULLY ENGLISH, no mention of trading, professional tagline (3 options: write them, pick the best, keep alternatives in a file). Deliver front, spine, back, and a full wrap at print size plus 2000x3000 PNG front. Reuse the P4 logo. Produce 3 composition variants of the gold design, pick one by a written checklist (legible thumbnail at 200 px wide, contrast, balance, print safe margins 3 mm bleed), and send all 3 plus the chosen one to Telegram.
3. Accessibility: embedded fonts (open-licensed), PDF bookmarks/clickable contents, alt text for figures.
4. Weekly updater: `scripts/book_weekly_update.py` that appends the week's changelog into the prompts chapter.
Acceptance: PDF builds; cover files delivered; page count honestly reported.

### P12 - YouTube-watch skill (3%)
Build a local tool/skill `tools/yt_research.py` (+ `docs/skills/YT_WATCH.md`): input a YouTube URL; fetch captions/transcript with `yt-dlp` or `youtube-transcript-api` (public captions only; if unavailable, say so, do not transcribe by guessing); produce a structured note: claims, strategy ideas, which are testable, which were already tested/failed in SINDHU, and what percentage of the transcript was read (state partial coverage honestly). Output to `docs/research/video_ideas/<id>.md`. Never treat a video claim as a result. Add unit tests with a fixture transcript. Idea list already processed: Xc_gLDARbqs and TvoQr6ObjnU were only ~5% read in earlier sessions; re-process them fully if transcripts are accessible and append new candidates to NEXT_IDEAS.md (not to the frozen P9 prereg).
Acceptance: tool works on 2 sample videos; coverage % reported.

### P13 - Videos: long video Part B, audio merge, Reels system (8%)
All free tools: HyperFrames (local skill), Manim Community (2D), Three.js/Blender (3D, optional), edge-tts (voice), FFmpeg, Playwright screen capture, MoneyPrinterTurbo/OpenMontage/Pixelle-Video as references only (evaluate, take ideas, do not run unknown code with secrets present). Wan2.1 needs a GPU: skip. No auto-upload bots.
1. Existing: `D:\SINDHU_HUB\13_Videos\Videos\SINDHU_PartA_v2.mp4` was reported as made (UNVERIFIED by the reviewer): verify duration, resolution, audio track, and that nothing on screen shows real secrets or real wallet numbers. The Sia MP3 voice-over exists separately from the HyperFrames MP4: merge them with FFmpeg (loudness normalised -16 LUFS, sync check) into `SINDHU_PartA_v3_final.mp4` and verify.
2. Long video Part B: app-launch style, voice-over covering every feature (use the demo/mirror UI with empty data or synthetic labelled sample data; never real wallet data; never show tokens/URLs of private services). Script first (`docs/video/SCRIPT_LONG.md`), then render. Captions burned in (English + Hinglish option).
3. Reels system for Instagram: `tools/reels/` pipeline: topic -> script (60-90 s) -> voice (edge-tts) -> visuals (Manim 2D animations, simple 3D scene) -> assemble 9:16 1080x1920 30 fps with captions -> QC checks (duration, loudness, safe margins, no forbidden words) -> output to `D:\SINDHU_HUB\13_Videos\Reels\ready\` with a caption/hashtag file. Content rules: educational, honest, "paper-trading research, not advice", no income promises, no signals-for-sale, no profit screenshots, no "get rich" tone, and the call-to-action link read from `PROMO_TELEGRAM_LINK` in `.env.master` (if empty, omit the CTA and note it in OWNER_TODO). Use the P4 logo as a small watermark.
4. Produce 3 sample Reels (e.g. "What is paper trading?", "Why most strategies fail (honest)", "How SINDHU tests an idea") plus a 12-idea content calendar. Upload is manual by the owner; document the official Instagram Graph API path as a future option only.
5. Telegram: send each video under 50 MB directly; otherwise path + sha256.
Acceptance: merged video verified with ffprobe; 3 Reels render; QC script passes.

### P14 - Optional features, time-boxed (3%)
Only after P8 and P9 are done, and only if the run is healthy. The advice on record is "stop new features, focus on research", so these stay shadow/read-only and each gets max 90 minutes. Skip any that need risky changes; log skips.
- 10 trading-support features: paper vs live comparison view (live = display only, no execution), execution monitor, shadow mode, trade replay (existing), leaderboard, risk-of-ruin calculator, position-size calculator, buy-and-hold/DCA benchmark panel, monthly heatmap, S-A-vt Telegram alert (read-only status ping, no forward-test change).
- Human-like chart view (web first): full-screen chart with 1d/4h/1h/15m tabs, auto S/R zones, trendlines, swing points, side panel with a multi-timeframe checklist and a "setup score", and a scanner listing only coins where a setup is forming with a plain-English reason. SHADOW MODE (signals only, labelled "research view") until "multi-timeframe confluence" is pre-registered and passes on daily/weekly. App version later (not in this run). Charts: TradingView Lightweight Charts (open source), data via read-only CCXT or existing parquet.
Acceptance: each completed item has tests and screenshots; skipped items listed with reason.

### P15 - Final integration, regression, final report (3%)
1. Re-verify: md5 baselines, MAIN_WALLET hash, S-A-vt state, no secrets (gitleaks on all branches + working tree), `.env.master` ACL, `git ls-files` shows no secret file.
2. Full test suite on each phase branch and on an integration branch `codex/master-run-integration` that merges all phase branches (resolve conflicts, rerun everything). Compare to baseline.
3. Move the final worktree/run folder only if safe (see P3); otherwise leave a note.
4. Write `docs/MASTER_RUN/FINAL_REPORT.md`: per phase -> status (DONE / PARTIAL / BLOCKED / SKIPPED), evidence path, test counts before/after, branch + commit, owner action. Include the honest research verdict. Include time taken per phase and total (for the book's prompt-time chapter).
5. Send the final Telegram report in emoji+bullet form plus the Hinglish summary, then a last heartbeat. Turn off keep-awake. Leave the laptop state clean.
6. Provide the merge order and the exact owner commands (`git merge` order, which phases need a Render deploy, which migrations to run and where), WITHOUT executing any of them.

---------------------------------------------------------------------

## 7. COMPLETION CRITERIA
The run is complete when: every phase has a status in FINAL_REPORT.md with evidence; no hard rule was broken; MAIN_WALLET and S-A-vt are unchanged (hashes equal); no secret exists in git or in any outgoing message; the owner has the Telegram final report and an ordered OWNER_TODO. PARTIAL or BLOCKED phases are acceptable if honestly reported; fabricated or unverified claims are not.

## 8. APPENDIX
A. Constants (single config `config/master_run.yaml`): cost 0.15%/side; Lab risk $1; per-trade notional cap $100; combined exposure cap $500; max concurrent 30; daily loss stop $10; min trades for ranking 20; tier window 30 days; Telegram rate limit 20/hour; heartbeat 60 min; digest 21:00 Asia/Karachi.
B. Final reply format to the owner (Hinglish bullets): `kya bana`, `kya fail hua`, `test numbers`, `aapko kya karna hai (order mein)`, `agla step`.
C. Never forget: paper only, no advice, no secrets, no main, no deletions, honest results.
