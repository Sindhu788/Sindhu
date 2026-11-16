# PROMPT 2 pre-flight (P2-1)

Written 2026-11-16 (UTC) from `origin/codex/trading-intelligence` 9ac2dfe. Production entry point: `cloud_runtime/app.py` (Render `startCommand`), local: `sindhu_web/server.py`; both use the same `token_guard_middleware` / `security_headers_middleware` in `sindhu_web/security.py`.

## What exists
| Area | Where | State |
|---|---|---|
| Owner login | `sindhu_web/auth.py` (scrypt hash, 12 h idle sessions, 30 d cap), `sindhu_web/api/auth.py` (login CSRF, per-IP and per-user throttle, env recovery `DASHBOARD_PASSWORD`) | works, tested (login v3 core sphere, 51 login tests) |
| Session tables | `auth_credentials`, `auth_sessions` (Postgres, `data_engine/db_backend.py`) / JSON files locally | works |
| Unknown paths | middleware returns `PlainTextResponse("Not found", 404, no-store)` before any DB work | already neutral for paths that match no route |
| Public surface | `/login`, `/api/auth/*`, `/health` (only `{"status":"ok"}`), `/robots.txt` (Disallow), static files only if in `assets.PUBLIC_FILES` | `/` and other pages **redirect to /login** (reveals the login page), unauthenticated API returns 401 JSON (reveals routes) |
| Headers | CSP, nosniff, X-Frame-Options on HTML; `Referrer-Policy: strict-origin-when-cross-origin` | no `X-Robots-Tag`, no meta robots, no `no-referrer` |
| Settings page | `static/js/v2/pages_settings.js`, `sindhu_web/api/account_settings.py` (change username/password, audit log `account_security`) | exists; no guest section |
| Config | `config/sindhu_v4.json` + `paper_trading/config_v4.py` (validated, stricter-only) | exists |
| Telegram to owner | `telegram_bot.send_private_message` (needs `OWNER_CHAT_ID`), `alert_hooks.fire`, 1-minute `ops_watch` loop | exists; `OWNER_CHAT_ID` not set yet (OWNER_TODO) |
| Tables migration pattern | `CREATE TABLE IF NOT EXISTS` (portable SQL) run lazily by the owning module (wallet.py style) | reused; RLS untouched |

## What is missing (this prompt)
Entry token path + access code layer, fail-safe when env vars are unset, neutral 404 for `/` and gated pages, noindex/no-store/no-referrer headers, guest links (table, hashing, limits, role, read-only enforcement, Settings UI, notices), tests, docs.

## Decisions (safest option)
1. Env vars `SINDHU_ENTRY_TOKEN` / `SINDHU_ENTRY_CODE` are NOT set today, so on deploy nothing changes for the owner except the new headers and the neutral 404 on `/` (fail-safe: `/login` keeps working until the token is set).
2. Password hashing for guest passwords: scrypt (stdlib, already the project's choice; argon2/bcrypt are not installed and a new requirement is avoided).
3. Guest view: a dedicated read-only page `/guest` + `/api/guest/view` (explicit fields) instead of exposing the whole app shell; plus an explicit GET allowlist.
4. Guests count a "use" at each successful password entry; the guest session lasts until the link expires.
