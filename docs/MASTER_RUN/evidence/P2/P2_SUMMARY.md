# P2 demo finish - evidence summary (24 Nov 2026)

| Item | Result | Evidence |
|---|---|---|
| 1 Merge | origin codex/demo-mirror e2be0dc merged into codex/master-run-P2 (base = origin/codex/trading-intelligence 97ad7a4 + P0/P1) | git log |
| 2 Full suite (before the /legacy commits) | 3926 passed, 4 skipped, 0 failed (65 min). Earlier baseline on 97ad7a4: 3835 passed, 5 skipped, 0 failed. +93 demo tests, +26 notifier tests, archived demo_web tests moved out; the skipped count is 4 vs 5 (cause UNVERIFIED) | fullsuite_p2.log (tail) |
| 2b After /legacy: demo + notifier tests | 127 passed, 0 failed (101 demo + 26 notifier). The full suite was NOT rerun after the /legacy commits (only demo files changed, main code diff = 0 lines) | pytest output |
| 3 gitleaks 8.30.1 | history: 50 findings, ALL under tests/ (rules generic-api-key 49, jwt 1; fixtures, individually UNVERIFIED). Working tree: 41 (36 tests/, 3 _archive/, 1 .env.example = false positive, value empty, 1 jwt = fake in test_notify_telegram). Names-only reports; values never written | gitleaks_*_names_only.json |
| 3b Archived demo e2e literals | line 22 = self-labelled fake ("e2e-only ... not used anywhere else"), local 127.0.0.1 server; lines 128/131 = fake test login. FIXTURE, not a real bridge secret. Whether the real old DEMO_BRIDGE secret ever entered history: UNVERIFIED (no finding outside tests/) | test_e2e.py, fake_bridge.py |
| 4 /legacy | served from MAIN's own index.html + scripts, banner, empty data (168 endpoints from the real code on an empty DB), writes 403. MAIN's real onrender.com address (in app.js) is removed when served. Browser pass: 0 external requests, 0 console errors (one blocked POST /api/system/client-diagnostics = 403, by design) | tests (5 new), shots/legacy |
| 5 Language toggle | main v2 UI has none; kept parity | - |
| 6 Parity | MAIN local dev (empty library, local test owner) vs DEMO at 1280 and 360 px, dark and light, 31 pages incl. legacy: 124 side-by-side images + 24 contact sheets, 0 external requests from demo. Text equality is NOT achieved (0 of 124 identical): the demo shows no numbers/strings by design, and MAIN's own empty database still shows strategy names, \$100 start wallet, advice texts. Visual check of home + aichart: same layout/colours, only values emptied. Pixel-level diff not done: UNVERIFIED beyond those two pages | demo_mirror_shots/parity2 |
| 6b Lighthouse | NOT RUN (not installed; npx would download it) | - |
| 7 Security tests | covered by tests/test_demo_mirror.py: wrong password, expiry, lockout (6th), direct URL, all write verbs 403, SQL/XSS login input, CSP/HttpOnly/SameSite/no stack trace, robots noindex | pytest |
| 8 Paste file | D:\sindhuender_demo_env_paste.txt, 3 variables only (DEMO_MODE, DEMO_GUEST_HASHES, DEMO_SESSION_SECRET new 64 hex), ACL owner only, git-ignored (git check-ignore) | names only |
| 9 Steps | docs/DEMO_DEPLOY_STEPS.md | - |
| 10 Rotate | scripts/demo_rotate_guests.py | - |
| Main diff | cloud_runtime, sindhu_web, paper_trading, data_engine vs origin/codex/trading-intelligence: 0 lines | git diff |

Known limits: legacy default texts ("Trading allowed", "start $100") are MAIN's own UI defaults, not data. Render demo service still has the OLD config (checked via API on 24 Nov): the owner must change it.
