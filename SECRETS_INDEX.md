# SECRETS INDEX (names only, safe to commit)

Where each secret lives: `.env.master` in the SINDHU root (`D:\sindhu\.env.master`), ACL = owner only, ignored by git. `D:\sindhu_keys` holds the keystore and is not copied, moved or read by any tool (it exists; that is all this index says).

Last rotated is `unknown` for every key: no rotation history was recorded before this index.

## CORE/APP
Owner login and internal app secrets of the main web (sindhu-cloud-1).

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `DASHBOARD_PASSWORD` | Owner password for the main web login (user 'owner') | sindhu_web/api/auth.py | Render env of sindhu-cloud-1; choose a new value, set it there and here | unknown |
| `SINDHU_CRON_SECRET` | Shared secret for the external cron caller | sindhu_web/api/m1_ops.py | Render env of sindhu-cloud-1 and the cron service; generate a random string | unknown |
| `SINDHU_ENTRY_CODE` | Private entry code in front of the login | sindhu_web/private_access.py | Render env of sindhu-cloud-1; generate a random string | unknown |
| `SINDHU_ENTRY_TOKEN` | Private entry token | sindhu_web/private_access.py | Render env of sindhu-cloud-1; generate a random string | unknown |
| `SINDHU_MONITOR_USER` | Login name used by the soak monitor / cloud backup tool | ops/soak/soak_monitor.py, tools/backup_cloud.py | the dashboard account used for monitoring | unknown |
| `SINDHU_MONITOR_PASSWORD` | Password for that monitor login | ops/soak/soak_monitor.py, tools/backup_cloud.py | change in dashboard Settings, then here | unknown |
| `SINDHU_CLOUD_URL` | Address of the main web (not a secret, kept here so tools find it) | ops/windows_tasks/daily_health_report.py | Render dashboard | unknown |

## SUPABASE
Database (Supabase / Postgres). The demo must never receive these.

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `SUPABASE_URL` | Project URL of the Supabase project | paper_trading/m1_backup.py | Supabase dashboard > Project settings > API | unknown |
| `SUPABASE_SERVICE_ROLE_KEY` | Service-role key (full access; never in a browser) | paper_trading/m1_backup.py | Supabase dashboard > Project settings > API keys (rotate there) | unknown |
| `DATABASE_URL` | Postgres connection string of the main web database | data_engine/db_backend.py | Supabase/Render dashboard; reset the DB password to rotate | unknown |
| `SINDHU_NEON_FILE` | Path to the local file that holds the Neon connection string (a path, not a secret) | ops/windows_tasks/daily_health_report.py | local path chosen by the owner | unknown |

## RENDER
Hosting (Render).

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `RENDER_API_KEY` | Render API key for tooling / CLI (not read by the app) | Render MCP connector, Render CLI | Render dashboard > Account settings > API keys | unknown |

## TELEGRAM
Signal bot and owner chat.

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Bot token of the SINDHU Telegram bot | paper_trading/telegram_bot.py, scripts/tg_send.py | Telegram @BotFather > /revoke | unknown |
| `TELEGRAM_CHANNEL_ID` | Channel id that receives signals | paper_trading/telegram_bot.py | Telegram channel info | unknown |
| `OWNER_CHAT_ID` | Owner chat id for private alerts and reports | paper_trading/alert_hooks.py, ops/windows_tasks/daily_health_report.py | Telegram (message the bot, read the chat id) | unknown |

## GITHUB
Source control.

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `GITHUB_TOKEN` | Personal access token for pushes by tools (gh CLI keeps its own login) | git/gh tooling only | GitHub > Settings > Developer settings > Tokens | unknown |

## EXCHANGE/MARKET DATA
SINDHU is PAPER only and reads public market data, so NO exchange key is needed or used. Leave this section empty. Never put a trading key here.


## AI/CLAUDE
AI providers.

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `GROQ_API_KEY` | Groq API key (AI helper) | paper_trading/ai_g2.py | console.groq.com > API keys | unknown |
| `GEMINI_API_KEY` | Gemini API key (AI chart opinion) | paper_trading/ai_g2.py | Google AI Studio > API keys | unknown |
| `ANTHROPIC_API_KEY` | Anthropic key (not read by the app; Claude tooling only) | none in the app | console.anthropic.com > API keys | unknown |

## DEMO_GUESTS
Demo site guests. Plaintext passwords stay ONLY here; the demo server gets the hashes. Managed by scripts/demo/guests_cli.py.

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `DEMO_GUEST1_PASSWORD` | Password of demo account guest1 | owner hands it to a visitor | python scripts/demo/guests_cli.py rotate | unknown |
| `DEMO_GUEST2_PASSWORD` | Password of demo account guest2 | owner hands it to a visitor | python scripts/demo/guests_cli.py rotate | unknown |
| `DEMO_GUEST3_PASSWORD` | Password of demo account guest3 | owner hands it to a visitor | python scripts/demo/guests_cli.py rotate | unknown |
| `DEMO_GUEST4_PASSWORD` | Password of demo account guest4 | owner hands it to a visitor | python scripts/demo/guests_cli.py rotate | unknown |
| `DEMO_GUEST5_PASSWORD` | Password of demo account guest5 | owner hands it to a visitor | python scripts/demo/guests_cli.py rotate | unknown |
| `DEMO_GUEST_HASHES` | bcrypt hashes of the five guest passwords (goes into the demo service env) | demo_mirror/guests.py | python scripts/demo/guests_cli.py rotate | unknown |
| `DEMO_GUEST_DISABLED` | Comma list of disabled guests, e.g. guest3,guest4 | demo_mirror/guests.py | python scripts/demo/guests_cli.py disable|enable | unknown |
| `DEMO_SESSION_SECRET` | Random secret used to hash demo session tokens | demo_mirror/guests.py | python scripts/demo/guests_cli.py rotate | unknown |

## CLOUDFLARE/HEALTHCHECKS
Uptime and DNS helpers.

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `SINDHU_KEEPALIVE_URL` | Address pinged to keep the free host awake | cloud_runtime/keepalive.py | UptimeRobot / cron-job.org | unknown |
| `HEALTHCHECKS_PING_URL` | Healthchecks.io ping address (secret in the URL) | ops/ (if used) | healthchecks.io project | unknown |
| `CLOUDFLARE_API_TOKEN` | Cloudflare API token (not read by the app) | none in the app | Cloudflare > My Profile > API Tokens | unknown |

## OTHER
Everything else.

| Name | What it is | Where used | Where to get / rotate | Last rotated |
|---|---|---|---|---|
| `SINDHU_FCM_PROJECT_ID` | Firebase project id for mobile push | sindhu_web/api/mobile_v1.py | Firebase console | unknown |
| `LAB_E2E_USER` | Test login used by QA scripts | scripts/pc/chartlab_qa.py | a throw-away account | unknown |
| `LAB_E2E_PASS` | Password of that test login | scripts/pc/chartlab_qa.py | change in the app, then here | unknown |
| `SINDHU_TG_ENV_FILE` | Path to a Telegram env file for scripts/tg_send.py (a path) | scripts/tg_send.py | local path | unknown |

