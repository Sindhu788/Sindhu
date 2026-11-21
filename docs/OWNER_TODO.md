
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
