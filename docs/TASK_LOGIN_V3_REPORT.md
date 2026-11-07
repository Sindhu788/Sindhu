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
| T2 | Full suite | Partial (still running) | Full suite started on 065c663 (code identical to HEAD; later commits are docs only), 3 shards. At ~50 % when this report was written: 3 failures so far in shard 1 (names not printed yet; pytest lists them at the end). Not fixed yet | none |
| Q1 | Visual QA | Partial | `tools/login_v3_qa.py` -> `docs/ui/v3/` at 1440x900 + 390x844: 0 console errors, no horizontal scroll, keyboard-only sign-in lands on /, Enter/Escape work. **60 fps NOT VERIFIED**: headless Edge gave 20-40 fps (auto low quality) while other apps used 50-76 % CPU on this i5-8365U | open the login page once in a normal window and say if it feels smooth |
| D1 | Deploy-ready commit | Not done yet | waits for a green suite: then one squashed commit on branch `login-v3/deploy-ready` (CI runs on push to any branch; Render deploys only `codex/trading-intelligence`, which stays untouched) | after Neon works: tell me, then log in once (OWNER_TODO "database theek hone ke BAAD") |
| D2 | Docs | Done | OWNER_ONE_PAGE_HINGLISH (new login, local start, CLI-only reset), SECURITY_REVIEW (public surface table), RUNBOOK section 10 (local start + troubleshooting), OWNER_TODO (private repo, keyword, post-Neon steps) | none |

## Honesty check: NOT VERIFIED
- The full suite is not finished and already has 3 failures: this work is NOT deploy-ready yet.
- The reference file `docs/ui/reference/login_intro_v1.html` was not found (repo and Downloads); the design follows the written spec, not the file.
- 60 fps on the laptop in a normal browser window (only headless numbers, on a busy CPU).
- Anything on Cloud: no deploy was made (Neon quota). The Render edge header `x-render-origin-server` going away and the minimal /health on the real URL are expected but unseen.
- The Render dashboard Start Command still lacks `--no-server-header`; the code removes the header anyway (unit test + local uvicorn run), not checked on Render.
- First-run account setup (no account yet) still shows browser console errors on a refused setup (only sign-in uses the soft answers).
- The local app on 8420 now runs this code (updated after the step 5 commit) before the full suite finished.

## Hinglish summary
- **Kya hua:** laptop app ab double-click par saaf batata hai "SINDHU running at http://127.0.0.1:8420" aur browser khud khulta hai; asli wajah: purani cmd sab kuch log file mein bhej deti thi aur browser band tha. Naya login: neeli neural sphere ka intro, phir English login card. "Password bhool gaye" hata diya. Bahar se ab sirf `{"status":"ok"}`, login page aur 4 files dikhti hain; baaki sab login ke peeche.
- **Kya nahi hua aur kyun:** poora test suite abhi chal raha hai (~50 %), 3 tests fail hue hain - unhe theek karna baaki hai, isliye deploy-ready commit abhi nahi bana. Cloud par deploy nahi kiya, kyunki Neon database ka quota khatam hai (tumne kaha tha deploy mat karna). 60 fps ki asli jaanch normal browser window mein nahi hui. Reference HTML file nahi mili, isliye spec se banaya.
- **Local kaise kholna hai:** `D:\sindhu_runtime\start_local.cmd` double-click karo, "SINDHU running at ..." aane tak ruko (browser khud khulega).
- **Tumhare agle kaam:** (1) GitHub repo Private karo; (2) Neon theek karo (reset ka wait ya upgrade - tumhara faisla); (3) Neon chalne lage to mujhe batao, main deploy karunga, phir ek baar login karke batao; (4) login page ek baar normal window mein dekh kar batao smooth hai ya nahi.
