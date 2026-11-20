# WEB DEMO state (resume file)

**NEXT STEP:** done. Only optional owner steps (docs/OWNER_TODO.md, WEB DEMO section).

Worktree `D:\sindhu_m2` (mobile2/main); deploy = merge into `D:\sindhu_h1`, push `codex/trading-intelligence` (never main).

## Baseline (2026-11-20 03:46 UTC)
| item | value | status |
|---|---|---|
| MAIN | cash 100.00000000, epoch 2, 0 open, 66 closed, wallet_positions md5 8a63edc1... | VERIFIED (SQL) |
| S-A-vt tracker | 12 rows, md5 0f3e77ed... | VERIFIED (SQL) |
| LAB | 41 members | VERIFIED (SQL) |
| RLS | 91/91, anon/authenticated grants 0 | VERIFIED (SQL) |
| Real server | deploy a7d0abd, /health 200 | VERIFIED |

## Steps
| step | status | evidence |
|---|---|---|
| baseline | DONE | above |
| guest tables + bridge (real server) | DONE | `paper_trading/web_guests.py`, `sindhu_web/api/demo_bridge.py`; migration `sql/web_demo.sql` applied live (+ rollback); tests/test_web_guests.py 8 passed |
| Telegram commands | DONE | /guest_new, /guest_list, /guest_extend, /guest_revoke, /guest_revoke_all; offline codes -> /guest_code*; /help updated; login notification |
| demo_web server + frontend | DONE | FastAPI `demo_web/app.py`, synthetic `sample.py`, plain HTML/CSS/JS (Flutter web not used: see WEB_DEMO.md) |
| unit/security tests | DONE | tests/test_demo_web.py 28 passed (local + CI 44673087232) |
| Playwright e2e | DONE | 13 passed in CI 44673087232 (login, wrong pw, expired, revoke kick, logout, 12 routes x EN/HI x dark/light x 360/1280, network isolation, 200 % text on login) |
| banned-content scan | DONE | static files + API answers (unit), rendered DOM of every route in both languages (e2e), live login page: 0 hits |
| Lighthouse | DONE | CI mobile, warm local server: login 94 / 96 / 100 / SEO 66 (noindex), home 100 / 93 / 100 / SEO 63 |
| Render service | DONE | srv-dbvsfa7f3r2c7380dkk0 `sindhu-intelligence-demo`, free, Oregon, auto-deploy off (no build filter in the tool) |
| secrets | DONE | DEMO_BRIDGE_SECRET (64 chars) set on both services, file `D:\sindhu_keys\demo_bridge_secret.txt`; never printed |
| live verification | DONE | login 200 in 2.9 s; wrong pw 401 generic; cookie HttpOnly+Secure+SameSite=strict; all headers present; /docs, /openapi.json, /redoc, /app.js.map, /static/ 404; 7 data routes 200; revoke 04:12:00 -> session ended after 48 s; revoked re-login 401; browser network: 5 requests, all to the demo host, 0 console errors |
| cold start | DONE | 22.8 s after 18 min idle; warm 1.1 s |
| real system after | DONE | MAIN identical (md5 8a63edc1), tracker md5 0f3e77ed, LAB 41, RLS 93/93 (+2 new), grants 0, anon 401 on new tables, /health 200, 0 error logs on both services 04:07-04:29 UTC |
| test guest | DONE | guest-verify01 revoked (row kept for audit) |
| screenshots | DONE | 98 CI (run 44673087232) + 15 local = 113 files + Lighthouse JSON in D:\sindhu_releases\web-demo-1.0.0\ |
| docs | DONE | WEB_DEMO.md, WEB_DEMO_REPORT.md, OWNER_TODO, BOOK_UPDATES, CHANGELOG, DEMO.md (command rename) |
