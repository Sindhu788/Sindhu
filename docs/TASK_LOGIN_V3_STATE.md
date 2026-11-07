# Task Login V3 - state (resume file)

Resume: read the task prompt + this file + `git log`, never redo DONE steps, continue at the first step that is not DONE.
Cloud is DOWN (Neon quota): this task does NOT deploy.

| step | status | commit | evidence |
|---|---|---|---|
| 1 Local app opens | DONE | 665f3ab | Cause found by running the old start_local.cmd: the app DID start, but after ~70 s (cold import), all output went to server.log and SINDHU_OPEN_BROWSER=0, so only an empty window showed and no browser opened. No crash, no port clash, venv OK, no DATABASE_URL on this PC (user/machine env checked). Fix: tools/start_local.py (+ ops/local/start_local.cmd installed to D:\sindhu_runtime, old one kept as start_local.cmd.bak_v2): progress dots, "SINDHU running at http://127.0.0.1:8420", opens browser, DATABASE_URL always dropped for local (tested with a fake Neon URL set: started on SQLite), plain-words reason on failure (tested: missing package). Real run of the installed cmd: /health 200 after 15 s, /login 200. Screenshot docs/ui/v3/step1_local_app_opens.jpg |
| 2 Intro + login page | DONE | 39e69fc | docs/ui/reference/login_intro_v1.html NOT FOUND (repo + Downloads) -> built from the prompt spec. New: static/js/v2/core_sphere.js (canvas 2D: 800 shell + 260 inner points, 3-NN links, 18 chords, jagged arcs 1/14 amber, 70 streams with trails, 2 dotted rings, bloom via redraw at 1/4 + 1/8, rotation + pointer parallax, auto low quality after a 60-frame median > 26 ms, pauses when tab hidden, stop() after sign-in), login.js (intro once per session via sessionStorage, Enter/Escape, reduced motion = no intro + still core), login.html + login.css (self-contained, no other stylesheet). Removed: forgot-password panel, login_scene.js, three.js (670 KB), login poster + tools/login_poster.py. Login JS 8.0 KB gzip, CSS 2.9 KB gzip. Headless Edge on this i5-8365U: 30-50 fps (auto low); real 60 fps NOT VERIFIED in a normal window |
| 3 Private public surface | DONE | 44180fc | Cloud app run locally (port 8433, SQLite, safe mode), signed out: /health 200 `{"status":"ok"}`, HEAD 200; /robots.txt "Disallow: /"; /health/details 307->login (401 for API); /api/public/login-scene 404; /wp-admin plain "Not found"; /assets/js/v2.bundle.js, /static/js/app.js, tokens.css 404; only login.css, login bundle, 2 fonts public (assets.PUBLIC_FILES). No `server:` header (in-code strip + --no-server-header in render.yaml/Procfile; the Render dashboard start command is the owner's, OWNER_TODO item 3). Local /health adds safe_start only for loopback (local supervisor safety check). Error page neutral English. Soak/parity tools sign in for details via optional env vars. OWNER_TODO: GitHub repo private, keyword "ok" unchanged |
| 4 Tests | IN_PROGRESS | | |
| 5 Playwright QA | TODO | | |
| 6 Full suite | TODO | | |
| 7 Deploy-ready commit (no push) | TODO | | |
| 8 Docs | TODO | | |
| 9 Final report | TODO | | |
