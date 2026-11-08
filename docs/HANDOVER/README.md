# SINDHU handover folder (master plan V3 O4) - index

Written 8 Nov 2026 from docs/HANDOVER_PACK.md (the long single-file pack, which stays the detailed reference). This folder is the short, copy-paste layer for any AI assistant or human who takes over. No secret values are in this folder or anywhere in the repo; names and locations only.

## What SINDHU is (5 lines)
- A crypto **paper-trading** research system. No real money, no real orders, no trading API keys.
- It imports and backtests strategies, validates them (ROBUST / FRAGILE / FAILED / INSUFFICIENT_DATA, false-discovery-rate control) and paper-trades approved ones. Telegram messages go to the owner; public signals are OFF by default.
- **No proven trading edge exists.** The ten new V3 strategies (ST1-ST10) gave 0 ROBUST (docs/STRATEGIES_V3_SUMMARY.md). The real verdict comes from the forward test (not before 2027-01-05, docs/FORWARD_TEST_PROTOCOL.md).
- Live system: Cloud runtime (`cloud_runtime/app.py`, FastAPI on Render free plan, branch `codex/trading-intelligence`, database Supabase). Full app and research: the owner's laptop (`sindhu_web/server.py`, port 8420, SAFE_START keeps the engine off).
- Everything is resumable from `docs/MASTER_PLAN_V3_STATE.md`.

## Files in this folder
| File | Use |
|---|---|
| README.md | this index |
| RULES_FOR_ANY_AI.md | hard rules, owner-only list. **Read before touching anything.** |
| PROMPT_TEMPLATES.md | five copy-paste prompts: (a) diagnose why the app is not running, (b) add a new strategy with pre-registration, (c) investigate a failing test, (d) explain a signal with explain_decision, (e) prepare a deploy and check health |
| MAP.md | file map of the code base |
| CHECKLIST_WEEKLY.md | what the owner looks at every week |

## Read order for a fresh assistant
1. RULES_FOR_ANY_AI.md  2. docs/HANDOVER_PACK.md  3. docs/MASTER_PLAN_V3_STATE.md (resume file) and docs/CARRY_OVER_AUDIT.md (honest status: 25 DONE / 34 PARTIAL of 59)  4. docs/RUNBOOK.md (symptoms -> fixes)  5. docs/OWNER_TODO.md (what only the owner can do)  6. `git status`, `git log --oneline -10`.

## Where the other important documents are
| Topic | File |
|---|---|
| Plan (rules and steps) | docs/MASTER_PLAN_ALL.md, docs/MASTER_PLAN_V3_COMPLETE.md |
| Results table (per ID, before/after, strategies, risk layer) | docs/MASTER_PLAN_V3_RESULTS.md |
| Final report | docs/MASTER_PLAN_V3_FINAL_REPORT.md |
| Rollback | docs/ROLLBACK.md, RUNBOOK section 7 |
| Secrets (names, rotation) | docs/SECRETS_ROTATION.md |
| Security | docs/SECURITY_REVIEW.md, docs/SECURITY_CHECKS_V3.md |
| Backtest vs live drift | docs/DRIFT_REPORT.md |
| Forward test | docs/FORWARD_TEST_PROTOCOL.md, docs/FORWARD_TEST_LOG.md |

## Self-test of this pack
Could a stranger run, restart and diagnose the system from this folder alone? The honest answer is "mostly": the folder gives rules, prompts, map and routine, and points to RUNBOOK for commands. It has not been tested with a real second assistant (NOT VERIFIED).
