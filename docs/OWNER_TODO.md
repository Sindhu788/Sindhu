
## WQ web QA - 2026-11-21
- BLOCKED: Telegram summary. notify.py/tg_send.py not in this checkout. Steps: (1) set bot token env var (never in chat), (2) add/point script, (3) send docs/webqa/WEB_QA_REPORT.md.
- BLOCKED: MAIN/tracker md5 baseline. GGM_STATE.md/NX_STATE.md live on another branch (D:\sindhu_clean or sindhu_p3).
- BLOCKED: live login test. Create guest/test user, put SINDHU_QA_USER and SINDHU_QA_PASS in .env.qa, never in chat.
- Decision: should live / (404) become a landing page?

## WQ-2 Telegram — exact steps (Windows)
Wajah: `scripts/tg_send.py` (D:\sindhu_m2) ko TELEGRAM_BOT_TOKEN + OWNER_CHAT_ID chahiye; env mein nahi, aur `%USERPROFILE%\.sindhu\telegram.env` file bhi nahi hai. Outbox (D:\SINDHU_HUB\_outbox) mein messages queue ho rahe hain.
1. Notepad kholo, file banao: `C:\Users\sindh\.sindhu\telegram.env` (repo ke bahar), 2 lines: `TELEGRAM_BOT_TOKEN=<BotFather wala token>` aur `OWNER_CHAT_ID=<aapka private chat id>`. Chat mein kabhi mat bhejna, git mein mat daalna.
2. Test: `cd D:\sindhu_m2` phir `D:\sindhu_venv_stable\Scripts\python.exe scripts\tg_send.py --text "test"`
3. Queue bhejne ke liye: `D:\sindhu_venv_stable\Scripts\python.exe scripts\tg_send.py --flush`

## MASTER RUN V5 - 2026-11-24 (priority order, names only)
1. HIGH - Ops bot token: the prompt says a token was pasted in a chat on 24 Nov. Revoke it in BotFather (`/revoke`), create a new one, and put ONLY in `D:\sindhu\.env.master`: `TELEGRAM_OPS_BOT_TOKEN=...`. Then send `/start` to the bot; the chat id is discovered automatically (or add `TELEGRAM_OPS_CHAT_ID=` yourself). Until then every report waits in `D:\SINDHU_HUB\_outbox` (outbox mode). Flush: `D:\sindhu_venv_stable\Scripts\python.exe tools\notify_telegram.py --flush`
2. HIGH - USB backup: copy `D:\sindhu\.env.master` and `D:\sindhu_keys` to an offline USB (this run never reads `D:\sindhu_keys`).
3. Render demo settings: see docs/DEMO_DEPLOY_STEPS.md (written in P2). Render still showed the OLD demo config on 24 Nov (branch codex/trading-intelligence, build demo_web, last updated 20 Nov). This run never deploys.
4. Tools missing on this laptop (needed by later phases): gitleaks (P2 uses detect-secrets + own scan instead), Flutter SDK, Java JDK, Android SDK (adb/apksigner) for P5, manim, vectorbt, quantstats, yt-dlp, edge-tts. Installing them downloads software: this run installs only pip packages into the venv unless you say otherwise.
5. Daily data still stale: research_candles_daily max(day)=2026-11-04 on 2026-11-24 (P3 part B).
6. Keep-awake: `powercfg /requests` needs admin. Please keep the laptop plugged in and disable sleep while the run works.
- Decision (P1): checksums written right after the word `sha256`/`md5` are NOT redacted (public information, needed for APK/video messages). Alternative: redact everything and send checksums as a file.
- Decision (P0): MAIN_WALLET hash = md5 of the wallet row + its journal rows (read-only SELECT). Journal rows can grow when the scanner logs a new rejection; a grown journal with unchanged wallet row and 0 positions is not a wallet change.
