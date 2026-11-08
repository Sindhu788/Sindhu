# Secrets rotation guide (V4 SEC-E) - the OWNER rotates; no assistant has rotated anything

Updated 8 Nov 2026, 18:30 UTC (23:30 PKT) for master plan V4. Database = **Supabase** Postgres (since 7 Nov 2026). This file contains **no secret values** - only names and places. Never paste a secret into a chat, a document, a URL, a screenshot or a commit.

## Golden rules
1. **One secret at a time.** Rotate -> verify (block at the bottom) -> only then the next one.
2. **Backup first:** `D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu_clean\tools\backup_cloud.py` (docs/RUNBOOK.md section 12; the export never contains passwords, sessions or tokens).
3. **Pick a quiet time** (no open paper trade you care about). Every Render env change restarts the service: about 2-4 minutes with no scans, no signals, dashboard errors; the free instance then cold-starts.
4. **Keep the new value only in a password manager** and in the one place that needs it (Render env / provider console). Delete the old one from notes after the verification passes.
5. Assistants (Claude, Codex, ...) never see, type or rotate secrets (V4 rule 3 and 4). They only write steps.

## Where the secrets live (names only)
| Secret | Lives in | Used by |
|---|---|---|
| Supabase database password (inside the connection string) | Render env `DATABASE_URL` (Supabase **session pooler** string) | `data_engine/db_backend.py` (everything on Cloud) |
| Telegram bot token | Render env `TELEGRAM_BOT_TOKEN` (+ `TELEGRAM_CHANNEL_ID`, `OWNER_CHAT_ID` are ids, not secrets, but keep them private) | `paper_trading/telegram_bot.py`. The laptop token must stay EMPTY. |
| Dashboard owner password | Render env `DASHBOARD_PASSWORD` (username `owner`) = the env recovery login; plus the saved account in the database (`auth_*` tables, stored only as a hash) | `sindhu_web/auth.py` |
| Laptop tool login | your own terminal only: `SINDHU_MONITOR_USER` / `SINDHU_MONITOR_PASSWORD` (same value as your dashboard login) | `tools/backup_cloud.py`, `tools/parity_check.py`, soak monitor |
| Groq API key (AI import helper; trading never calls it) | Render env `GROQ_API_KEY`; laptop `data/config/ai_settings.json` (git-ignored) | `ai_integration/config.py` |
| Sync secret, API token | Cloud database table `cloud_settings` (`strategy_sync_secret`, `api_token`); laptop `data/config/*.json` (git-ignored) | Local -> Cloud strategy sync |
| Telegram proxy login (only if a proxy is set) | Telegram settings (`proxy_url`, write-only) | Telegram sender |

## Safe order (lowest risk first)
1. Groq key -> 2. Telegram proxy (if any) -> 3. Sync secret -> **4. Supabase DB password** -> **5. Telegram bot token** (if it was ever shown on a screen, chat or screenshot) -> **6. Dashboard password** -> 7. Laptop tool login.
The three V4 owner items are 4, 5 and 6 (docs/OWNER_TODO.md "V4 owner tasks").

---

## 4. Supabase database password (highest impact: all of Cloud depends on it)
**Steps (do (a) and (b) back-to-back):**
a) supabase.com -> sign in -> the SINDHU project -> **Project Settings -> Database** -> **Reset database password**. Choose a long random password (password manager generator, 24+ characters, letters and digits only so the URL needs no escaping). Copy the **Session pooler** connection string and put the new password into it. Keep this page open.
b) dashboard.render.com -> the SINDHU service (URL sindhu-cloud-1.onrender.com) -> **Environment** -> `DATABASE_URL` -> **Edit** -> paste the new string -> **Save Changes**. Only this one variable. A redeploy starts.
c) Wait 2-4 minutes until Events shows **Deploy live**. Run the verification block below. The log must NOT contain `password authentication failed`.
d) If you keep a local copy of the connection string (e.g. a `.env` for `tools/reset_dashboard_user.py --cloud`), update it or delete it.
e) Only after (c) passes: remove the old string from your notes.
**Downtime:** from (a) until the redeploy is live (about 2-4 min): no scans, no signals.
**Rollback:** the old password is gone after a reset; reset again to a value you choose and put that into `DATABASE_URL`. Always possible from the Supabase dashboard.
**Do not** touch Data API, RLS or roles in the same session (separate decision: docs/RLS_PLAN.md).

## 5. Telegram bot token (rotate if it was ever visible on a screen, in a chat, a screenshot or a log)
**Steps:**
a) Telegram -> chat with **@BotFather** -> `/mybots` -> choose the SINDHU bot -> **API Token** -> **Revoke current token**. The new token is shown once; copy it to your password manager.
b) Render -> the SINDHU service -> **Environment** -> `TELEGRAM_BOT_TOKEN` -> Edit -> paste -> Save Changes (redeploy).
c) After **Deploy live**: Render logs show `Public signal delivery` status and no `401 Unauthorized` from Telegram; if `OWNER_CHAT_ID` is set, the next owner message (daily report / test alert from Settings > Telegram, pressed by you) arrives.
d) Check that no OLD Render service still has a `TELEGRAM_BOT_TOKEN` variable (they now hold a dead token; suspend them - docs/OWNER_TODO.md V4 task 7).
e) The bot must still be admin of the channel (Telegram -> channel -> Administrators).
**Downtime:** one redeploy. **Rollback:** none - a revoked token cannot come back; BotFather can only issue another new one.

## 6. Dashboard password (owner login)
There are two logins; rotate the one you use, keep the other as the safety net.
**6a. Env recovery login (`owner` + `DASHBOARD_PASSWORD`):**
a) New long password in the password manager (14+ characters; typed, not pasted with spaces/newlines).
b) Keep one browser tab logged in to Cloud during the whole change (so you are never locked out).
c) Render -> the SINDHU service -> Environment -> `DASHBOARD_PASSWORD` -> Edit -> new value -> Save Changes (redeploy, 2-4 min).
d) In a private/incognito window: `https://sindhu-cloud-1.onrender.com/login` -> `owner` + the NEW password -> you must get in. Only then close the old tab.
**6b. Saved account (your own username):** after login -> **Settings** page -> change password (current password + new twice, minimum 12 characters). Other sessions are logged out. (The V4 U4 Settings page is being built; until it is live on Cloud this path is NOT VERIFIED - use 6a or the laptop CLI below.)
**If locked out:** 6a always works (set `DASHBOARD_PASSWORD` again in Render). Laptop CLI for the saved account: `D:\sindhu_venv_stable\Scripts\python.exe -m tools.reset_dashboard_user --list --cloud`, then `--reset <username> --cloud` (password typed twice, never shown).
**Downtime:** 6a one redeploy; 6b none.

## 7. Laptop tool login (`SINDHU_MONITOR_PASSWORD`)
After 6, set it again **for one terminal window only** (`set SINDHU_MONITOR_PASSWORD=...` in cmd; it disappears when the window closes). If you ever stored it as a permanent Windows user variable, edit or delete it there. Never write it into a file. Verify: `tools\backup_cloud.py` signs in without an error.

## 1-3. Lower-impact secrets
- **Groq key:** Groq console -> create new key -> Render env `GROQ_API_KEY` -> Save -> update laptop Settings > AI provider -> delete the old key in the Groq console.
- **Telegram proxy (only if configured):** new login from the provider -> dashboard Settings > Telegram > proxy -> Save -> provider disables the old login. No redeploy.
- **Sync secret:** pick a time with no sync running; Supabase -> SQL Editor: `DELETE FROM cloud_settings WHERE key='strategy_sync_secret'` (the app creates a new one on the next call); copy the new value from the Cloud dashboard (Settings > Cloud Sync; exact label NOT VERIFIED) into the laptop `data/config/cloud_sync_target.json`; test a sync. API token: delete the `api_token` row the same way; browsers fetch the new one on reload.

---

## Verification block (after EACH rotation)
1. `https://sindhu-cloud-1.onrender.com/health` -> `{"status":"ok"}` (GET; UptimeRobot stays green).
2. Render -> Logs: `Restoring to ON`, `engine started`, then `scan finished: complete ...`; no `password authentication failed`, no Traceback.
3. Log in -> System page: engine running, database OK; `/health/details` shows `db_backend` postgres and the expected build id.
4. Paper Trading page loads data (= database works). `/api/ops/warnings` shows nothing new.
5. After the Telegram step: no "send failed" in the next hour.
If any check fails: undo that one step (rollback line of that section) before touching the next secret.

## History (for context only)
- Until 7 Nov 2026 the Cloud database was **Neon**; it went down on 6 Nov 2026, 17:32 UTC (22:32 PKT) because of a quota limit, and Cloud moved to Supabase on 7 Nov 2026 (Neon data not migrated). The old Neon project and the old laptop file `data/config/neon_runtime_connection.json` are no longer used by Cloud: delete that file, and delete or rotate the old Neon project in the Neon console as a separate cleanup.
- 4 Nov 2026 secret scan (docs/OWNER_TODO.md section N) and 8 Nov 2026 scans (f5e4f5a, `tools/secret_scan.py`): no real secret in git-tracked files or history; only test fixtures.
