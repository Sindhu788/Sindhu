# PROMPT 4 STATE (resume file)
Worktree: D:\sindhu_p4, branch prompt4/main (from deployed e4ab02a). Deploy via D:\sindhu_h1 merge --no-ff tested ref -> `git diff HEAD <ref>` empty -> push HEAD:codex/trading-intelligence (Render deploys that branch).
Python tests: D:/sindhu_venv_stable/Scripts/python.exe; research: D:/sindhu_venv_bt/Scripts/python.exe (BELOW_NORMAL priority, 1 worker).
Dev server for screenshots: SINDHU_DEV_DATA=D:/sindhu_p4_dev2 PORT=8432 python scripts/dev_local_server.py (local test owner only).

| Part | Status | Notes |
|---|---|---|
| 0 preflight | DONE | docs/PROMPT4_PREFLIGHT.md, docs/p4_data_audit.json (49 coins, 1m, 2025-11-01..2026-11-04 UTC) |
| A old UI | CODE+SHOTS DONE, not committed/deployed | old files from 05de116 restored; brain panel = CSS orb; shots in docs/design/prompt4; 50 targeted tests pass |
| B decay SQL | CODE+TEST DONE (tests/test_p4_alert_sql.py), not deployed | storage.get_recent_paper_alert uses = / IS NULL |
| C framework | DONE (tests/test_p4_framework.py 9 pass) | research/p4/framework.py, run_p4.py, frozen records docs/backtests/frozen |
| D run strategies | LOCKBOX A running (attempt 1 each) | design A: 0 trades (BTC below SMA200 whole design period). Variant B (no BTC filter) design-only: PF 0.81-0.91 all grid points -> lockbox B NOT opened (attempt 2 kept in reserve) |
| E Results page | PENDING | plan: sindhu_web/api/results_v4.py, paper_trading/strategy_switch.py, pages_results.js, Advanced nav |
| F finish | PENDING | |
