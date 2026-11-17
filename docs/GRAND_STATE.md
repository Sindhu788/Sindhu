# GRAND PROMPT 5-6-7 STATE (resume file)
Worktree: D:\sindhu_g1, branch grand/phase1 (from prompt4/main 4fda315). Deploy: D:\sindhu_h1 merge --no-ff tested ref -> `git diff HEAD <ref>` empty -> push HEAD:codex/trading-intelligence (Render deploys that branch).
Python: tests D:/sindhu_venv_stable/Scripts/python.exe ; research D:/sindhu_venv_bt/Scripts/python.exe (BELOW_NORMAL, 3 workers max).
Own data copy: D:\sindhu_g1_run\dataroot (copy of D:\sindhu_data, parallel job's folder never written). Trades: D:\sindhu_g1_run\trades\<sid>\<coin>.json.gz. Log: D:\sindhu_g1_run\run.log, progress.json.

| Step | Status | Notes |
|---|---|---|
| Preflight P0.1-P0.2 | DONE | docs/GRAND_PREFLIGHT.md; parallel job: no process running, last output 2026-11-05 (read-only reuse) |
| P0.3 baseline | Prompt-4 tip 3,374 passed/4 skipped (VERIFIED in Prompt 4); re-run before deploy | |
| P0.4 Home TypeError | HARDENED + tests (tests/test_g1_home_nodata.py); cause NOT reproduced locally | |
| Phase 1 library run (42 strategies x 50 coins, full year) | RUNNING in background (started 2026-11-17 ~12:57 UTC, hard cap 110 min) | resumable: re-run `python -m research.g1.run_lib --workers 3` |
| Phase 1 analysis / DB / results page | CODE DONE (freeze done; summarize.py, backtest_store, results page, tests/test_g1_backtest.py 5 pass). After run cap ~14:36 UTC: analyze design, analyze lockbox, research.g1.summarize, backtest_store.import_files | |
| Phase 2 | study DONE and VERIFIED (research/g2, lockbox opened once, NOT_BETTER); wiring (server.py, cloud_runtime/app.py, BUNDLE_FILES, nav, CSS from D:/sindhu_g1_run/whatif_css.txt) PENDING | |
| Phase 3 | drafts written (limits_v5, multi_wallet, wallets_v5, pages_wallets.js, scripts/grand_phase3_migrate.py), unwired/untested | |
