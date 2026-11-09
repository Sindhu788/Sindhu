# Z1 verification evidence (8 Nov 2026, worktree D:\sindhu_wtA, branch masterplan/partA)

Scope of this run: the Z1 items that can be verified without owner login and without re-running the whole system. Honest status per item. Nothing was committed or deployed.

| # | Z1 item | Status | Evidence |
|---|---|---|---|
| 1 | Full test suite | **NOT VERIFIED here** (latest recorded numbers below) | Not re-run in this task. Recorded in `docs/MASTER_PLAN_V3_STATE.md`: full suite on 9ed6da8 = 3,008 passed / 3 failed (2 real, fixed afterwards; 1 timing flake that passes alone); earlier 848e033 = 2,757 passed / 0 failed / 5 skipped; H1 tree 2,881 passed (1 timing flake `test_health_light`). The last commits after 9ed6da8 were checked with 303 targeted tests, not a full re-run. A fresh full run on the final commit is still required. New in this task: `tests/test_gate_values.py` 3 passed. |
| 2 | Re-measure F2 metrics | **PARTIAL**: only the login-free Cloud `/health` latency; the rest NOT VERIFIED | see section F2 below |
| 3 | S1 equivalence / S4 parity rerun | NOT VERIFIED | not run in this task |
| 4 | Wallet reconciliation | NOT VERIFIED | needs the live/dev database; not run |
| 5 | Safety gates intact | **PASS** | `tools/gate_values.py`: 24/24 gates at or stricter than required; pinned by `tests/test_gate_values.py` (fails if any gate is loosened). Output below. |
| 6 | Secret scan (tracked files) | **PASS with 3 reviewed false positives** | `tools/secret_scan.py`, below. Scope: `git ls-files` of this worktree only; logs, untracked files and Cloud env not scanned. |
| 7 | Public surface (SEC5) | NOT VERIFIED here | not run (H2 notes record anonymous `/api/safety-status` and `/api/edge-report` -> 401 on Cloud, 8 Nov 14:41 UTC; not re-checked) |
| 8 | Forbidden-words login test | NOT VERIFIED here | not run in this task |
| 9 | Owner documents complete | NOT VERIFIED | not reviewed |
| 10 | Freeze | n/a | process rule |

## 5. Gate values (output of `python tools/gate_values.py`)
```
gate                                     current  required  dir  status
daily loss limit %                           5.0       5.0  max  OK
daily loss limit hard max %                 10.0      10.0  max  OK   (ceiling constant)
position cap % of equity                    15.0      15.0  max  OK
position cap % (risk_v3)                    15.0      15.0  max  OK
risk per trade %                             1.0       1.0  max  OK
risk per trade % (risk_v3)                   1.0       1.0  max  OK
min notional USD                             5.0       5.0  min  OK
min notional USD (risk_v3)                   5.0       5.0  min  OK
max open positions                             4         4  max  OK
max open positions (risk_v3)                   4         4  max  OK
fee % per side                               0.1       0.1  min  OK
fee % per side (risk_v3)                     0.1       0.1  min  OK
slippage % per side (minimum)               0.05      0.05  min  OK
slippage % per side (risk_v3)               0.05      0.05  min  OK
signal freshness minutes                      15        15  max  OK
signal price drift %                         0.5       0.5  max  OK
fresh-signal sweep seconds                    60        60  max  OK
portfolio heat cap %                         4.0       4.0  max  OK
cluster risk cap %                           2.0       2.0  max  OK
same-coin cap                                  5         5  max  OK
signal expiry seconds (X01)                 3600      3600  max  OK
signal max drift % (X01)                     0.3       0.3  max  OK
long only                                   True      True  eq   OK
kill switch is_active() callable            True      True  eq   OK
24/24 gates at or stricter than required
```
Limits of this evidence: it reads code defaults (what a fresh install enforces). Saved user settings in a database can differ, but `wallet.settings()` clamps looser values back (see comments in wallet.py); live saved settings were NOT inspected. The kill switch row only proves the function exists; the "kill switch blocks entries" behaviour is covered by existing tests, not re-run here.

## 6. Secret scan (output of `python tools/secret_scan.py`, values never printed)
```
tests/frontend_harness/check_dashboard_bootstrap.mjs:13: password-assignment
tests/test_auth_cloud_persistence.py:117: password-assignment
tests/test_phase7_sync_conflict.py:163: password-assignment
scanned 1684 tracked files; 3 finding(s) (values never printed)
```
Reviewed by looking at the line shape with the value masked: all three are literal `token:`/`secret=` arguments inside test fixtures (a mocked fetch response, a test token variable, a sync-conflict test call). They are test inputs, not credentials. Patterns checked: DB URLs with embedded password, Telegram bot token, AWS key id, private key block, GitHub token, `sk-`/`sk-ant-` keys, JWT, `password/secret/api_key/token = "<8+ chars>"`. Lines that contain words like example/test/placeholder/env lookups are skipped, so a real secret on such a line would be missed (known limit). No DB URL or token shape found. To be safe the owner may rotate nothing; no action needed from this scan.

## F2 baseline comparison (login-free items only)
Method: 10 sequential `curl` GETs of `https://sindhu-cloud-1.onrender.com/health` from the laptop (same method as the baseline), 8 Nov 2026. All HTTP 200.
Samples (s): 0.753, 0.646, 0.651, 0.512, 0.626, 0.559, 0.544, 1.523, 0.528, 0.487.

| Metric | Baseline (`MASTER_PLAN_V3_BASELINE.md`, 7 Nov) | Now | Status |
|---|---|---|---|
| Cloud `/health` latency p50 | 0.51 s | 0.59 s | measured; +0.08 s, inside normal internet jitter (the Cloud engine is now ON, it was OFF at baseline) |
| Cloud `/health` latency max | 1.36 s | 1.52 s | measured; one outlier, 9 of 10 under 0.76 s |
| Cloud scan duration, scans/hour, errors/hour | not available at baseline | H2 note: scans 24 s typical after the first cold ones (346 s, 126 s) | NOT VERIFIED now (needs Render logs/metrics access, not used here) |
| Cloud memory | idle 164 MB (engine OFF) | H2 note: RSS 205-240 MB, engine ON | NOT VERIFIED now (no live metric read in this task) |
| DB round trip, log lines/hour, candle download volume | see baseline | - | NOT VERIFIED |
| Local scan, evaluations per scan, dashboard home load/payload | see baseline | - | NOT VERIFIED (needs the local app / Playwright, not run) |

The plan asks for the final Cloud numbers after 60 minutes of running on the final commit; that has not been done, so the before/after table remains incomplete.

## Added tooling
- `tools/gate_values.py`, `tests/test_gate_values.py`: gate printout and regression test (exit code 1 if any gate is weaker).
- `tools/secret_scan.py`: scans `git ls-files`, prints `path:line: pattern-name` only.

## F2 re-measure on Cloud — V4 (H3 commit 115b950, live since 20:32 UTC 8 Nov / 01:32 PKT 9 Nov)
Window: 05:15–06:15 UTC (10:15–11:15 PKT) 9 Nov, about 9 h after the deploy. Source: Render `[scan-stages]` log lines and the Render memory metric (read-only).

| Metric | Value now | Note |
|---|---|---|
| Scans per hour | 33 | engine running, 10 coins |
| Memo scan (no new 15m candle) | 19–44 s, typical 23–25 s | ~99 DB statements, 0 candle requests |
| Full scan (new 15m candle, 4 per hour) | 168 s, 184 s, 213 s, 218 s | 620 strategy evaluations, 990 timeframe frames, 1,083–1,639 DB statements; `open_risk_db` 13.7–37.6 s and `evaluate_strategies` 66–90 s are the biggest parts |
| Candle download per full scan | 7–10 requests, 17–29 rows, 2.5–3.9 s | incremental only (0 cold, 0 backfill, 0 slow series) |
| Memory | RSS 207–217 MB in scan lines; Render metric 201–219 MB hourly (20:32 UTC → 05:32 UTC) | limit 450 MB, target ≤ 400 MB: OK |
| Errors per hour | about 2 log lines, all `[coingecko] top-coins fetch failed (HTTPError); using the last good list` (each line summarises 8–15 suppressed repeats) | V3-CG fallback in progress |
| `/health` | GET 200, HEAD 200 (06:07 UTC) | report APIs `/api/edge-report`, `/api/safety-status` → 401 without login |

Compared with Neon (scans 1,808–2,179 s), a full scan is now about 10× faster and a memo scan about 80× faster. Full scans still take ~3 min, so the `open_risk_db` stage (A6) is the next speed target.
Local scan numbers and dashboard payload: NOT VERIFIED (not re-measured).
