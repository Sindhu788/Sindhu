# Five copy-paste prompts for an assistant

Every prompt starts the same way. Paste the common header first, then one prompt.

## Common header (always)
```
You are taking over SINDHU, a crypto PAPER-trading research system (no real money).
Step 0: read docs/HANDOVER/RULES_FOR_ANY_AI.md fully and obey it. Do not weaken any safety gate. Never print or write a secret value.
Step 1: read docs/HANDOVER/README.md, docs/MASTER_PLAN_V3_STATE.md, docs/RUNBOOK.md. Run `git status` and `git log --oneline -10`.
Step 2: create or update a state file docs/HANDOVER_STATE_<today>.md with: the task, what you checked (with evidence), what you changed, what is NOT VERIFIED, next step. Update it after every step so another assistant can resume.
Step 3: anything that needs the owner (Render env vars, secrets, database settings, Start/Stop engine) goes into docs/OWNER_TODO.md as exact steps; do not do it yourself.
```

## (a) Diagnose why the app is not running
```
Task: find out why SINDHU is not running (say first whether you mean the laptop app or the Cloud service; if unsure check both).
Do, in order, and report after each finding:
1. Laptop: is anything answering on http://127.0.0.1:8420/health? Read docs/RUNBOOK.md sections 8, 10, 11 (local app down, start, DLL/Application Control block) and docs/SLEEP_GUIDE_HINGLISH.md. Look at the newest lines of D:\sindhu_runtime\server.log (do not print secrets).
2. Cloud: GET https://sindhu-cloud-1.onrender.com/health (expected {"status":"ok"}). A cold start after idle takes up to a minute (RUNBOOK section 3). If it fails, read RUNBOOK sections 3, 4, 7 and docs/ROLLBACK.md.
3. "Engine off" is normal when the saved state was OFF ("Staying OFF" in the log). Do not start the engine yourself; tell the owner to use the System page engine card.
4. Report: cause, evidence (log line or response), fix steps; owner-only steps go into docs/OWNER_TODO.md.
Do not restart, redeploy or change settings unless the owner says so in chat.
```

## (b) Add a new strategy with pre-registration
```
Task: add ONE new strategy: <describe the idea in plain words>.
Rule: pre-registration comes BEFORE any result. Read docs/NEW_STRATEGY_HOWTO.md, docs/BACKTEST_PROTOCOL.md, docs/strategies_v3/README.md, docs/strategies_v3/DECISIONS.md, docs/LOCKBOX.md, docs/TEST_REGISTER.md.
Do, in order:
1. Write the frozen spec docs/strategies_v3/STxx.md (rules, parameter grid, universe, timeframe, costs 0.1 % + 0.05 % per side, what counts as success) and commit it as "prereg: STxx" BEFORE running anything. Any later change counts as a new test.
2. Append the test to the register (docs/TEST_REGISTER.json) so the multiple-testing count (FDR) includes it.
3. Run on the development window only (research/run_st.py, venv D:\sindhu_venv_bt). Never touch the lockbox window (2026-07-08..2026-11-05). Compare with buy-and-hold and random entries (backtest_engine/benchmarks_v3.py) and run the walk-forward (research/walk_forward_v3.py).
4. Write STxx_RESULT.md with the class (ROBUST / FRAGILE / FAILED / INSUFFICIENT_DATA) exactly as computed. Report negative results plainly. Do not enable the strategy; only ROBUST plus an owner click can do that.
```

## (c) Investigate a failing test
```
Task: investigate the failing test <name or pytest output>.
Do:
1. Run it alone: D:\sindhu_venv_stable\Scripts\python.exe -m pytest -q -p no:cacheprovider <test path>::<name>. If it passes alone but fails in the full suite it may be a timing flake under load (known: test_health_light); say so with evidence, do not hide it.
2. Find the cause in the code under test. Fix the CODE, not the test, unless the test itself is wrong and you can show why. Never loosen a safety gate or delete an assertion to make a test pass.
3. Run the neighbouring tests (same file plus the gate tests: test_entry_gates_v3.py, test_login_v3.py, test_security_hardening.py, test_public_signals_default_off.py).
4. Report: cause, fix, commands and results, anything NOT VERIFIED. Do not commit or push unless the owner asks.
```

## (d) Explain a signal using explain_decision
```
Task: explain why decision #<id> (or the signal <symbol, time>) happened.
Do:
1. Read the decision with: D:\sindhu_venv_stable\Scripts\python.exe tools/explain_decision.py <decision_id> (read-only; shows reason, strategy, market state and the reproducibility block: code commit, strategy spec hash, settings hash, last closed candle per timeframe role). Decisions older than 8 Nov 2026 have no reproducibility block; say so.
2. Say whether the candles are re-loadable (stored dataset, until 2026-11-04) or live-only. If live-only, state that a full replay is NOT VERIFIED.
3. Walk through the gates that applied (docs/RUNBOOK.md section 13): data quality, feed guard, cross-check, event window, depeg, shock, heat and cluster caps, drawdown throttle, signal expiry.
4. Explain in plain words for the owner (Hinglish if asked). Do not give financial advice; state that this is paper trading and no edge is proven.
```

## (e) Prepare a deploy and check health
```
Task: prepare a deploy of the current branch to Cloud and verify health. You PREPARE; the owner approves the push.
Do:
1. `git status` must be clean; use a clean worktree. Run the full suite: D:\sindhu_venv_stable\Scripts\python.exe -m pytest -q -p no:cacheprovider (record passed/failed; a known timing flake must pass alone). Run the secret-pattern scan (docs/SECURITY_CHECKS_V3.md, SEC2).
2. Read docs/ROLLBACK.md and note the previous good commit hash. Check docs/RENDER_ENV_CHANGES.md for env vars that must exist (names only; if one is missing, write an owner step, do not set it).
3. Report the planned commit and wait for the owner's yes. Never force-push.
4. After the owner pushes to codex/trading-intelligence: poll GET /health (GET and HEAD must be 200 with {"status":"ok"}), check anonymous protected routes return 401, check the log lines "Restoring to ON", "engine started" and scan finished, no errors, memory under 450 MB (limit 512 MB). Record results in docs/MASTER_PLAN_V3_STATE.md. If it fails, follow docs/ROLLBACK.md and tell the owner.
```
