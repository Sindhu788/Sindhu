# WEB LAB WALLETS state (resume file)

**NEXT STEP:** done. Only BLOCKED item: live Playwright walk-through needs the owner login (docs/OWNER_TODO.md, WEB LAB section).

Worktree `D:\sindhu_m2` (mobile2/main); deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence` (never main).

## Baseline (2026-11-20 ~08:40 UTC, SQL)
| item | value | status |
|---|---|---|
| MAIN | cash 100.00000000, epoch 2, 0 open, 66 rows; wallet_positions md5 8a63edc101a2... | VERIFIED |
| S-A-vt tracker (p13_shadow) | 12 rows; rows up to 2026-11-19 md5 5d87d9daa612... (the tracker adds its own rows each UTC day) | VERIFIED |
| wallet_journal | md5 aeb441f8924e... (MAIN's own engine log; grows by itself) | VERIFIED |
| LAB buckets | members LAB-1:2 LAB-2:9 LAB-3:14 LAB-4:13 LAB-5:3 (41); lab_trades LAB-1:3 LAB-2:8 LAB-3:3 LAB-4:6; 9 open | VERIFIED |
| custom LAB (`wallets` table) | only MAIN_WALLET row, 0 LAB | VERIFIED |
| RLS | 93/93, anon/authenticated grants 0 | VERIFIED |

## Part 1: root cause of the broken create form
| finding | evidence |
|---|---|
| The POST **did reach the server**. Render app log (uvicorn access lines, type=app) shows 5 `POST /api/v5/wallets` answered **400 Bad Request**: 2026-11-18 02:30:30, 02:30:42, 02:39:24, 07:45:39 and 2026-11-20 02:45:56 UTC. "No POST in Render logs" came from looking at the HTTP request view/filter, not the app log. | Render list_logs text=*wallets* |
| 400 = the request passed login + X-Sindhu-Token (CSRF), so it was the owner's own session; the only 400 sources in that handler are the `ValueError`s of `multi_wallet.create_wallet` (name rule, balance range, exit profile, unknown strategy, max 10, duplicate name). | sindhu_web/api/wallets_v5.py `_wrap`; unauthenticated POST gives 401 (checked live) |
| Locally the same form works end to end (Playwright, isolated dev server, test owner): desktop 1280 and mobile 360 -> modal -> `POST /api/v5/wallets` 200 -> toast. No console error, no CSP block, button enabled, token sent. | scratchpad repro.py output |
| Why it looked like "nothing happened": the server's reason was shown ONLY in a 7-second toast; no field was highlighted, no inline message, the form was not pre-checked in the browser, and the server did not log the reason. The exact field the owner hit cannot be recovered (reason never logged) -> NOT VERIFIED which field; strongest candidates: name with a character outside `A-Z a-z 0-9 space _ -` or balance outside 10-10000. | code read |
| Second, separate cause of "Kul wallets: 1 / Abhi koi LAB wallet nahi": LAB-1..LAB-5 live in `lab_wallets` (Mobile P3), but the web page only reads the `wallets` table (custom LAB). | SQL above; pages_wallets.js uses /api/v5/wallets only |

Fix plan: browser-side validation with field messages (EN + Hinglish) before the request; server returns `{field, en, hi}`; inline error under the field + a persistent error box; server logs `create rejected: field=<name>` (no values); the new page reads both LAB systems.

## Steps
| step | status | evidence |
|---|---|---|
| Part 1 diagnose | DONE | above |
| Part 2 create flow | DONE (local) | `paper_trading/lab_web.py` validate_create (3-40, letters/numbers/-/_, reserved MAIN/LAB-1..5, unique, 10-10000, >=1 strategy, max 10); field errors EN+HI; browser pre-check; searchable checklist picker with verdict/win/trades; warning text; pause/resume/archive (soft) with confirm; audit config_change_log + Telegram note; rate limit 5 creates / 30 writes per 10 min; custom LAB routing gets per-strategy pause + shared LAB gate |
| Part 3 web sections | DONE (local) | `pages_labw.js`: MAIN + explainer, LAB-1..5 cards, custom cards + form, total counter; detail page (header numbers, members + per-strategy pause/resume + decay confirm, open, closed paged/sortable/CSV, equity + drawdown with zoom/tooltip, why-not 7 days, disclaimer) |
| Part 4 API | DONE (local) | `sindhu_web/api/lab_web.py` registered in cloud_runtime/app.py + server.py; MAIN -> 403 + audit; phone `lab_strategy_pause/resume` in mobile_control allow-list |
| Part 5 tests | PARTIAL | tests/test_web_lab.py 26 passed; old wallet/mobile/grand tests 100 passed; Playwright run_ui.py on the isolated local dev server: desktop 1280 + mobile 360 all PASS (create, inline errors with no POST, picker tap, detail, strategy pause/resume, sort, archive, 0 console errors). Full suite local 3738 passed; CI tests run 44707299998 green. Live Playwright: BLOCKED (needs the owner's password) |
| Part 6 deploy/verify/docs | DONE | deploy bda93fc live 09:03:51 UTC, /health 200, new routes 401 without login, logs 09:03-09:15 clean (only the old coingecko fallback line); MAIN md5 8a63edc1 + cash 100 + epoch 2 + tracker md5 5d87d9da identical at 09:05 and 09:15; RLS 93/93, grants 0; no test wallet created live; 16 screenshots in D:\sindhu_releases\web-lab-1.0.0\screenshots (local isolated server); docs + docs/WEB_LAB_REPORT.md |
