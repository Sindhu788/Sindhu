"""The ONE list of every secret / credential name SINDHU knows about, grouped in the sections of .env.master.
Names and descriptions only. This file never holds a value. It drives .env.example, the .env.master skeleton and SECRETS_INDEX.md.

Tuple: (name, what it is, where used (code or tool), where to get / rotate it)."""

U = "unknown"

SECTIONS = [
    ("CORE/APP", "Owner login and internal app secrets of the main web (sindhu-cloud-1).", [
        ("DASHBOARD_PASSWORD", "Owner password for the main web login (user 'owner')", "sindhu_web/api/auth.py", "Render env of sindhu-cloud-1; choose a new value, set it there and here"),
        ("SINDHU_CRON_SECRET", "Shared secret for the external cron caller", "sindhu_web/api/m1_ops.py", "Render env of sindhu-cloud-1 and the cron service; generate a random string"),
        ("SINDHU_ENTRY_CODE", "Private entry code in front of the login", "sindhu_web/private_access.py", "Render env of sindhu-cloud-1; generate a random string"),
        ("SINDHU_ENTRY_TOKEN", "Private entry token", "sindhu_web/private_access.py", "Render env of sindhu-cloud-1; generate a random string"),
        ("SINDHU_MONITOR_USER", "Login name used by the soak monitor / cloud backup tool", "ops/soak/soak_monitor.py, tools/backup_cloud.py", "the dashboard account used for monitoring"),
        ("SINDHU_MONITOR_PASSWORD", "Password for that monitor login", "ops/soak/soak_monitor.py, tools/backup_cloud.py", "change in dashboard Settings, then here"),
        ("SINDHU_CLOUD_URL", "Address of the main web (not a secret, kept here so tools find it)", "ops/windows_tasks/daily_health_report.py", "Render dashboard"),
    ]),
    ("SUPABASE", "Database (Supabase / Postgres). The demo must never receive these.", [
        ("SUPABASE_URL", "Project URL of the Supabase project", "paper_trading/m1_backup.py", "Supabase dashboard > Project settings > API"),
        ("SUPABASE_SERVICE_ROLE_KEY", "Service-role key (full access; never in a browser)", "paper_trading/m1_backup.py", "Supabase dashboard > Project settings > API keys (rotate there)"),
        ("DATABASE_URL", "Postgres connection string of the main web database", "data_engine/db_backend.py", "Supabase/Render dashboard; reset the DB password to rotate"),
        ("SINDHU_NEON_FILE", "Path to the local file that holds the Neon connection string (a path, not a secret)", "ops/windows_tasks/daily_health_report.py", "local path chosen by the owner"),
    ]),
    ("RENDER", "Hosting (Render).", [
        ("RENDER_API_KEY", "Render API key for tooling / CLI (not read by the app)", "Render MCP connector, Render CLI", "Render dashboard > Account settings > API keys"),
    ]),
    ("TELEGRAM", "Signal bot and owner chat.", [
        ("TELEGRAM_BOT_TOKEN", "Bot token of the SINDHU Telegram bot", "paper_trading/telegram_bot.py, scripts/tg_send.py", "Telegram @BotFather > /revoke"),
        ("TELEGRAM_CHANNEL_ID", "Channel id that receives signals", "paper_trading/telegram_bot.py", "Telegram channel info"),
        ("OWNER_CHAT_ID", "Owner chat id for private alerts and reports", "paper_trading/alert_hooks.py, ops/windows_tasks/daily_health_report.py", "Telegram (message the bot, read the chat id)"),
    ]),
    ("GITHUB", "Source control.", [
        ("GITHUB_TOKEN", "Personal access token for pushes by tools (gh CLI keeps its own login)", "git/gh tooling only", "GitHub > Settings > Developer settings > Tokens"),
    ]),
    ("EXCHANGE/MARKET DATA", "SINDHU is PAPER only and reads public market data, so NO exchange key is needed or used. Leave this section empty. Never put a trading key here.", []),
    ("AI/CLAUDE", "AI providers.", [
        ("GROQ_API_KEY", "Groq API key (AI helper)", "paper_trading/ai_g2.py", "console.groq.com > API keys"),
        ("GEMINI_API_KEY", "Gemini API key (AI chart opinion)", "paper_trading/ai_g2.py", "Google AI Studio > API keys"),
        ("ANTHROPIC_API_KEY", "Anthropic key (not read by the app; Claude tooling only)", "none in the app", "console.anthropic.com > API keys"),
    ]),
    ("DEMO_GUESTS", "Demo site guests. Plaintext passwords stay ONLY here; the demo server gets the hashes. Managed by scripts/demo/guests_cli.py.", [
        ("DEMO_GUEST1_PASSWORD", "Password of demo account guest1", "owner hands it to a visitor", "python scripts/demo/guests_cli.py rotate"),
        ("DEMO_GUEST2_PASSWORD", "Password of demo account guest2", "owner hands it to a visitor", "python scripts/demo/guests_cli.py rotate"),
        ("DEMO_GUEST3_PASSWORD", "Password of demo account guest3", "owner hands it to a visitor", "python scripts/demo/guests_cli.py rotate"),
        ("DEMO_GUEST4_PASSWORD", "Password of demo account guest4", "owner hands it to a visitor", "python scripts/demo/guests_cli.py rotate"),
        ("DEMO_GUEST5_PASSWORD", "Password of demo account guest5", "owner hands it to a visitor", "python scripts/demo/guests_cli.py rotate"),
        ("DEMO_GUEST_HASHES", "bcrypt hashes of the five guest passwords (goes into the demo service env)", "demo_mirror/guests.py", "python scripts/demo/guests_cli.py rotate"),
        ("DEMO_GUEST_DISABLED", "Comma list of disabled guests, e.g. guest3,guest4", "demo_mirror/guests.py", "python scripts/demo/guests_cli.py disable|enable"),
        ("DEMO_SESSION_SECRET", "Random secret used to hash demo session tokens", "demo_mirror/guests.py", "python scripts/demo/guests_cli.py rotate"),
    ]),
    ("CLOUDFLARE/HEALTHCHECKS", "Uptime and DNS helpers.", [
        ("SINDHU_KEEPALIVE_URL", "Address pinged to keep the free host awake", "cloud_runtime/keepalive.py", "UptimeRobot / cron-job.org"),
        ("HEALTHCHECKS_PING_URL", "Healthchecks.io ping address (secret in the URL)", "ops/ (if used)", "healthchecks.io project"),
        ("CLOUDFLARE_API_TOKEN", "Cloudflare API token (not read by the app)", "none in the app", "Cloudflare > My Profile > API Tokens"),
    ]),
    ("OTHER", "Everything else.", [
        ("SINDHU_FCM_PROJECT_ID", "Firebase project id for mobile push", "sindhu_web/api/mobile_v1.py", "Firebase console"),
        ("LAB_E2E_USER", "Test login used by QA scripts", "scripts/pc/chartlab_qa.py", "a throw-away account"),
        ("LAB_E2E_PASS", "Password of that test login", "scripts/pc/chartlab_qa.py", "change in the app, then here"),
        ("SINDHU_TG_ENV_FILE", "Path to a Telegram env file for scripts/tg_send.py (a path)", "scripts/tg_send.py", "local path"),
    ]),
]


def all_names():
    return [n for _s, _d, keys in SECTIONS for (n, *_r) in keys]
