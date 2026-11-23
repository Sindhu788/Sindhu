# Task Login V3 - final report (7 Nov 2026)

Scope: local app start fix, new intro + sign-in page, project private from outside, tests, visual QA, full suite, deploy-ready commit
(NOT deployed: Cloud is down because the Neon quota is exceeded), docs. State file: `docs/TASK_LOGIN_V3_STATE.md`.

| ID | Name | Status | Evidence | Owner action |
|---|---|---|---|---|
| L-FIX | Local app opens | Done | Cause measured: the old `start_local.cmd` started the app (after ~70 s cold) but wrote everything to server.log and had the browser off, so only an empty window showed. New `tools/start_local.py` + `ops/local/start_local.cmd` (installed; old kept as `.bak_v2`): progress, "SINDHU running at http://127.0.0.1:8420", opens browser, plain reason on failure, local always SQLite (tested with a fake Neon URL set). Real run: /health 200 after 15-16 s, /login 200; `docs/ui/v3/step1_local_app_opens.jpg` | none (double-click start_local.cmd) |
| I1 | Intro animation | Done | `static/js/v2/core_sphere.js` (canvas 2D, no library): 800 shell + 260 inner points, 3-NN links, chords, jagged arcs (rare amber), 70 inbound streams with trails, 2 dotted rings, bloom, rotation + pointer parallax; HUD (SINDHU // CORE + blinking dot, UTC clock, 5 boot lines + progress, Skip intro); at 100 %: SINDHU wordmark, Core online, Enter (key works). Phase 2: core moves left (phone: top), card slides in. Screenshots `docs/ui/v3/intro1_*`, `intro2_*`, `ready_*`, `login_*` | look at it once and say if it matches your reference |
| I2 | Login card English | Done | Restricted system / Sign in / Username / Password (Show/Hide) / Caps Lock hint / Sign in / Authorized access only + build tag; generic "Incorrect username or password." (`test_sign_in_card_is_english_and_has_no_reset_help`, `test_wrong_password_and_unknown_user_get_the_same_generic_error`, QA keyboard run) | none |
| I3 | Forgot-password removed | Done | panel, link and every reset hint gone from page, JS and public answers (`RESET_HINTS` checks); public setup errors no longer mention Render or DASHBOARD_PASSWORD. Reset only via `tools/reset_dashboard_user.py` (docs) | none |
| I4 | No trading words | Done | automated grep (`test_sign_in_page_and_its_files_have_no_project_words`, `test_sign_in_network_answers_have_no_project_words`, `test_error_page_template_is_neutral`) over /login, every CSS/JS file it loads (and their url() targets), status/csrf/401/403/429/setup/404/robots/health answers; regex sanity-checked. Old 3D scene, its public data endpoint and three.js removed | none |
| I5 | Intro once/session + reduced motion | Done | sessionStorage key; QA: second load in the same session goes straight to the card; reduced motion: no intro, still core (`docs/ui/v3/reduced_motion_*`); pauses in a hidden tab, stops after sign-in | none |
| S1 | Endpoint removed | Done | `/api/public/login-scene` 404 (test + live probe of the Cloud app on port 8433) | none |
| S2 | /health minimal | Done | GET `{"status":"ok"}`, HEAD 200 (test + probe); loopback on the laptop also gets `safe_start` for the local supervisor | keep UptimeRobot keyword "ok" (no change) |
| S3 | Details behind login | Done | `/health/details` 307 -> /login (401 for API), 200 after sign-in with both login paths (tests) ; soak/parity tools sign in via env vars | none |
| S4 | Headers/robots/titles clean | Done | robots.txt Disallow all; title "SINDHU", noindex, no description, data: favicon; plain "Not found" 404 for everyone; neutral error page; only 4 sign-in files public, all other static files 404 signed out; no `server:` header (in-code + `--no-server-header` in render.yaml/Procfile) | GitHub repo -> Private; optional: same flag in Render Start Command (OWNER_TODO "LOGIN V3") |
| T1 | Tests | Done | `tests/test_login_v3.py` 18 passed; `tests/test_v2_login_and_assets.py` 23 passed (changed on purpose, listed in the state file) | none |
| T2 | Full suite | Done | First run on 065c663: 2,676 passed, 7 failed. Fixed: the server-header helper imported uvicorn.config (pulls optional watchfiles, caught by the requirements test) -> reads sys.modules only; 6 tests pinned the old public /health, public /health/details, public app.js and the Render hint in the setup error -> changed on purpose. Final run on 3593855: **2,683 passed, 0 failed, 5 skipped** (3 shards, 17-21 min each) | none |
| Q1 | Visual QA | Partial | `tools/login_v3_qa.py` -> `docs/ui/v3/` at 1440x900 + 390x844: 0 console errors, no horizontal scroll, keyboard-only sign-in lands on /, Enter/Escape work. **60 fps NOT VERIFIED**: headless Edge gave 20-40 fps (auto low quality) while other apps used 50-76 % CPU on this i5-8365U | open the login page once in a normal window and say if it feels smooth |
| D1 | Deploy-ready commit | Done (local, not pushed) | `99d8d95` on local branch `login-v3/deploy-ready` in D:/sindhu_merge: ONE squashed commit on top of the live deploy branch 2989fcb; its tree is byte-identical to the tested work branch. Not pushed (task rule + master plan V3 "push only at deploy gates"), so GitHub CI has NOT run on it; the local suite runs the same pytest command | at the V3 deploy gate: say go; I push, watch /health + logs, you log in once |
| D2 | Docs | Done | OWNER_ONE_PAGE_HINGLISH (new login, local start, CLI-only reset), SECURITY_REVIEW (public surface table), RUNBOOK section 10 (local start + troubleshooting), OWNER_TODO (private repo, keyword, post-Neon steps) | none |

## Honesty check: NOT VERIFIED
- GitHub CI has not run on the deploy-ready commit (not pushed); evidence is the local full suite on Windows (CI uses Linux).
- Cloud now runs on Supabase (the owner moved it after this task started), so "Neon blocks deploy" is outdated; the deploy waits for the master plan V3 deploy gate.
- The reference file `docs/ui/reference/login_intro_v1.html` was not found (repo and Downloads); the design follows the written spec, not the file.
- 60 fps on the laptop in a normal browser window (only headless numbers, on a busy CPU).
- Anything on Cloud: no deploy was made (Neon quota). The Render edge header `x-render-origin-server` going away and the minimal /health on the real URL are expected but unseen.
- The Render dashboard Start Command still lacks `--no-server-header`; the code removes the header anyway (unit test + local uvicorn run), not checked on Render.
- First-run account setup (no account yet) still shows browser console errors on a refused setup (only sign-in uses the soft answers).
- The local app on 8420 now runs this code (updated after the step 5 commit) before the full suite finished.

## Hinglish summary
- **Kya hua:** poora test suite green (2,683 pass, 0 fail); ek saaf deploy-ready commit 99d8d95 tayyar (push nahi kiya). laptop app ab double-click par saaf batata hai "SINDHU running at http://127.0.0.1:8420" aur browser khud khulta hai; asli wajah: purani cmd sab kuch log file mein bhej deti thi aur browser band tha. Naya login: neeli neural sphere ka intro, phir English login card. "Password bhool gaye" hata diya. Bahar se ab sirf `{"status":"ok"}`, login page aur 4 files dikhti hain; baaki sab login ke peeche.
- **Kya nahi hua aur kyun:** Cloud par deploy nahi kiya, kyunki Neon database ka quota khatam hai (tumne kaha tha deploy mat karna). 60 fps ki asli jaanch normal browser window mein nahi hui. Reference HTML file nahi mili, isliye spec se banaya.
- **Local kaise kholna hai:** `D:\sindhu_runtime\start_local.cmd` double-click karo, "SINDHU running at ..." aane tak ruko (browser khud khulega).
- **Tumhare agle kaam:** (1) GitHub repo Private karo; (2) Neon theek karo (reset ka wait ya upgrade - tumhara faisla); (3) Neon chalne lage to mujhe batao, main deploy karunga, phir ek baar login karke batao; (4) login page ek baar normal window mein dekh kar batao smooth hai ya nahi.

## Addendum 8 Nov 2026 (master plan V3, SEC1.3 correction)
- The statement above that Neon blocks the deploy is outdated. Cloud runs on Supabase since 7 Nov 2026. The Login V3 code was deployed with gate H1 (259a29f, 8 Nov 11:46 UTC) and gate H2 (28ba1b5, 8 Nov 14:41 UTC); see docs/MASTER_PLAN_V3_STATE.md.
- Verified live after H1/H2: the minimal /health answers 200 on GET and HEAD with only {status:ok}; anonymous /api/safety-status and /api/edge-report answer 401.
- NOT confirmed: the owner has not yet confirmed a successful login on Cloud (owner login unconfirmed). Pages behind login on Cloud are therefore NOT VERIFIED by the owner. Comparison with the approved design is still not possible (reference file never found).
- Where an older line above says "no deploy was made" or "Cloud is down", read it as the state on 7 Nov 2026 only.
