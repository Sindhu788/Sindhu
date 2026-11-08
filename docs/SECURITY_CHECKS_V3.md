# Security and secrecy checks V3 (master plan V3 SEC2-SEC5), 8 Nov 2026

Scope: documents and READ-ONLY checks from the repository only. Nothing was changed: no database setting (RLS, roles, Data API), no Render
variable, no secret, no source code. No Supabase or Render tool was called. No secret value appears in this file.
Branch checked: masterplan/partA (worktree D:\sindhu_wtA); deploy branch codex/trading-intelligence (5fa95f3, 250 commits) and h1-deploy (2989fcb, 487 commits) searched in history.
Labels: VERIFIED = shown by repo evidence below. NOT VERIFIED = cannot be seen from the repo. OWNER ACTION = only the owner can do it.

## Summary
| Step | What | Result |
|---|---|---|
| SEC2 | Repository private | NOT VERIFIED (GitHub visibility is not visible from the repo) + OWNER ACTION |
| SEC3 | Row-level security decision | NOT VERIFIED (no database access used) + OWNER ACTION (decision); nothing changed |
| SEC4 | Secret rotation guide | VERIFIED (guide exists and matches code, with 3 gaps noted); rotation itself OWNER ACTION, nothing rotated |
| SEC5 | Public surface audit | VERIFIED by tests (35 passed); live Cloud NOT VERIFIED from here |

## SEC2 Repository private
Checked: `git remote -v` shows origin = a GitHub repository (Sindhu788/Sindhu-cloud-). Whether it is public or private is NOT in the repo and
no GitHub tool was used. Render auto-deploys from this repo; it holds source and docs (1,658 tracked files).
A repository being public is only a leak if secrets are inside, so I scanned for them (values never printed):
- Pattern scan of ALL tracked files at HEAD (database URL with a password, Telegram token shape, `gsk_`/`sk-`/`ghp_`/`AKIA` keys, private-key blocks, JWT shape): **0 matches** (`git grep -c -I -E <patterns> HEAD`). VERIFIED.
- Keyword scan (`password|secret|token|api_key` assigned a quoted string of 12+ characters), excluding tests: 5 lines, each reviewed with the value redacted: `PROJECT_FULL_DOCUMENTATION.md:1146` (doc table placeholder), `scripts/parity_check.py:78` (explanatory text), `sindhu_web/static/js/app.js:8708` (form label text), `sindhu_web/static/js/v2/login.js:82` (HTML attribute text). None is a secret. VERIFIED.
- Tracked file names: no `.env`, `.pem`, `.key`, database file, `api_token.json`, `ai_settings.json`, `cloud_sync_target.json` or `neon_runtime_connection.json` is tracked (only `tests/test_api_token_cloud_persistence.py` has "api_token" in its name). `.gitignore` excludes `data/`, `.env*`, `*.key`, `*.pem`, `sindhu_data*`, `sindhu_backup*`, `cloud_export_*`, `*.parquet`. VERIFIED.
- History of the deploy branch codex/trading-intelligence (250 commits): **0 commits** with added or removed lines matching the patterns. All refs (incl. h1-deploy, 487 commits): matches only in 3 commits (3caae19, 93cac4c, cf5dc40), file `tests/test_overnight_quality.py` (not in HEAD). The line is a test fixture with placeholder text (`user:***@host/db`, `123456789:abcdefghijklmnopqrstu`, `token=private`): fake values. VERIFIED (masked read).
- Sensitive file names ever committed on any ref (`.env`, keys, `api_token.json`, `ai_settings.json`, databases): none.
- NOT VERIFIED: secrets whose shape is not in my patterns (e.g. a bare password string); older docs were pattern-scanned, not read in full. docs/SECURITY_REVIEW.md (Day 7 item 11) reached the same result earlier.
- Finding: **no secret found in any tracked file or in deploy-branch history**, so there is no file:line to report.
OWNER ACTION: set the GitHub repository to Private; then check Render still deploys. Steps in docs/OWNER_TODO.md (section "8 Nov 2026 - V3 security").

## SEC3 Row-level security (RLS) decision
Facts from the plan (docs/MASTER_PLAN_V3_PART1.md, section 4): Supabase advisor reports RLS disabled on all 39 tables; whether the Data API is exposed is not confirmed. I did NOT query Supabase and changed nothing (hard rule 5).
Repo evidence: the Cloud app reaches the database only through `DATABASE_URL` (direct Postgres connection via the session pooler, `data_engine/db_backend.py`); the code does not call the Supabase REST (Data) API and uses no anon/publishable key. So the app does not need the Data API. RLS off matters only if the Data API is enabled: then anyone holding the project's public key could read or write the tables.
Options for the owner (nothing done):
1. Safest and simplest: disable the Data API in Supabase (Project Settings > Data API). The app keeps working (Postgres connection). Reversible.
2. Enable RLS on all tables without policies. The app's database role is expected to bypass RLS, but that is NOT VERIFIED here; test on a copy first.
Status: NOT VERIFIED (Data API state unknown) / OWNER ACTION. Steps in docs/OWNER_TODO.md.

## SEC4 Secret rotation guide
Checked: docs/SECRETS_ROTATION.md exists (one secret at a time, backup first, verification block). Compared with code (`git grep environ`): env names in use include DATABASE_URL, DASHBOARD_PASSWORD, TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL_ID, OWNER_CHAT_ID, SINDHU_MONITOR_USER / SINDHU_MONITOR_PASSWORD; GROQ_API_KEY is declared in render.yaml.
Gaps in the guide (I did not edit it; it is outside my file list; corrections are in OWNER_TODO):
1. Step 4 says Neon. Since 7 Nov the database is Supabase: reset the database password in Supabase, then update `DATABASE_URL` in Render.
2. DASHBOARD_PASSWORD (owner login) is not listed.
3. SINDHU_MONITOR_PASSWORD is not listed.
`render.yaml` marks all secrets `sync: false` (no values in the repo). Nothing was rotated by me. Status: guide VERIFIED with gaps; rotation OWNER ACTION.
Where secrets live (names only): Render environment; Cloud database table `cloud_settings` (sync secret, API token, hashed logins); laptop `data/config/*.json` (git-ignored).

## SEC5 Public surface audit
Rule: everything visible without login must not reveal what the project does (hard rule 10). Evidence = tests that exercise the Cloud app locally, signed out.
| Surface | Signed out gets | Test |
|---|---|---|
| `/health` | `{"status":"ok"}` only; details behind login | tests/test_login_v3.py `test_health_is_minimal_get_and_head`, `test_details_and_removed_endpoint` |
| `/login` | title "SINDHU", noindex, no project words in HTML/CSS/JS | `test_sign_in_page_and_its_files_have_no_project_words` |
| static files | only sign-in CSS/JS/fonts; rest 404 | `test_only_sign_in_files_are_public` |
| unknown paths | same plain 404 | `test_unknown_paths_get_the_same_plain_404` |
| `/robots.txt` | Disallow all | `test_robots_titles_and_headers` |
| errors | neutral page, no traceback | `test_html_500_never_shows_a_traceback` |
| `server` header | removed | `test_uvicorn_server_header_is_dropped`, `--no-server-header` in render.yaml |
| every `/api/*` | 401 without session; writes need CSRF token | tests/test_security_hardening.py, tests/test_ws_login_gate.py |
| backup export | login required, allow-list, no auth tables or secrets | tests/test_backup_export_redaction.py |
| public signals | OFF by default | tests/test_public_signals_default_off.py |

Test run (this run, read-only): `pytest tests/test_login_v3.py tests/test_security_hardening.py tests/test_public_signals_default_off.py tests/test_backup_export_redaction.py` -> **35 passed, 1 warning, 132 s**.
Still visible from outside (accepted, per docs/SECURITY_REVIEW.md): host name `sindhu-cloud-1.onrender.com`, the word SINDHU, the build tag in the sign-in footer, Render's own edge headers, and the GitHub repo if public (SEC2).
NOT VERIFIED: live Cloud answers (no request sent by me this run); CORS is still `*` (Security review item 5, low); no general rate limit besides login throttling (item 11); Supabase Data API exposure (SEC3).

## Findings in one list
1. No secret in tracked files or in deploy-branch history (VERIFIED, pattern-based).
2. Repo visibility, RLS/Data API state, live Cloud surface: NOT VERIFIED here; owner actions written.
3. SECRETS_ROTATION.md still says Neon in step 4 and omits DASHBOARD_PASSWORD / SINDHU_MONITOR_PASSWORD.
