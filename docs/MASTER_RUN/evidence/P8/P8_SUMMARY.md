# P8 summary - reliability, safe-stop, web QA sweep (24 Nov 2026)

Branch `codex/master-run-P8` (based on P6). Nothing deployed, nothing merged. No trading logic, MAIN_WALLET, S-A-vt, frozen config or cost assumption changed.

## Done (with evidence)
| item | evidence |
|---|---|
| Safe-stop behaviour proven by tests: bad/stale/duplicate/gapped candles are rejected, FeedGuard pauses after 180 s and resumes after 2 fresh checks, entries rejected with a logged reason, `scan_failed` alert after 3 failed scans | `tests/test_safe_stop_p8.py` 25 passed; `evidence/P8/safe_stop_pytest.txt` |
| Scheduler kit (Cloudflare Worker cron, Supabase pg_cron SQL reading secrets from Vault, Healthchecks.io ping helper); no secret value in any file | `ops/reliability/`, `tests/test_p8_reliability_files.py` 5 passed; `docs/RELIABILITY.md` section 7 |
| WQ-3 browser sweep: 41 pages x 4 modes (1280/360, light/dark) = 164 loads on the local dev server, read-only | `evidence/P8/qa/REPORT.md`, `results.json`, 82 screenshots, `qa_run.log` |

## Sweep result (honest numbers)
- Horizontal overflow: 0. Empty pages: 0. Links to missing pages: 0.
- Console/page errors: 3 loads. Cause 1: a late Chart Lab callback hit a canvas that was already replaced (`getContext` of null; shown on the next page). FIXED (null guard in `pages_chartlab.js`). Cause 2: opening `#/labwallet` without an id called the API with an empty id (404). FIXED (friendly message, no call, `pages_labw.js`). Both fixes re-checked in a browser: 0 bad API calls, 0 page errors.
- Focus ring missing on one Tab stop for `school_exams` and `school_teacher` (4 loads): NOT reproduced in 3 follow-up probes (`focus_probe.py`: every stop had a 2 px outline). Treated as a transient (page re-rendering during the Tab). UNVERIFIED, not fixed.
- The sweep ran against the local dev server with an empty-ish database, so pages with data may behave differently (UNVERIFIED on live).

## Not done in P8 (gaps)
- Merging/archiving duplicated old pages (needs owner decision; nothing deleted).
- Real outage test against Render (production is not touched by this run).
- Cloudflare Worker, pg_cron SQL and Healthchecks.io are NOT executed anywhere; Worker JS only syntax-checked with node.
- `_tick_impl` inline error branch verified by reading, not by running.
- Lighthouse not run (P15).
