# MASTER PLAN V4 — STATE

Statuses: DONE / PARTIAL / NOT STARTED / BLOCKED. Times are `HH:MM UTC (HH:MM PKT)`. Percent = (DONE + ½ PARTIAL) / items.
Started: 8 Nov 2026, 17:50 UTC (22:50 PKT). Branch: masterplan/partA (deploys merge to codex/trading-intelligence through gates only).

## Section 0 — Plan V3 leftovers
| ID | Status | Proof / note | Updated |
|---|---|---|---|
| V3-H3 | PARTIAL | Suite on b9f9b49 had 1 real failure (test_phase5_learning_freeze, test outdated by the stricter L2 rule) → fixed in 9aba467; full suite re-running. Live still 28ba1b5 (H2). | 18:00 UTC (23:00 PKT) |
| V3-WIRE | PARTIAL | L1/L2/X10/R2 called from engine/wallet (commits before b9f9b49); replay proof of each rule firing NOT done yet | 18:00 UTC (23:00 PKT) |
| V3-S1 | PARTIAL | candle-close memo only | 18:00 UTC (23:00 PKT) |
| V3-VAL | PARTIAL | in progress (research agent) | 18:00 UTC (23:00 PKT) |
| V3-Z1 | PARTIAL | gate values test + secret scan done (f5e4f5a); F2 Cloud re-measure after H4 deploy | 18:00 UTC (23:00 PKT) |
| V3-DOCS | DONE | 300e6e1 (HANDOVER, RESULTS, DRIFT, SECRETS_ROTATION Supabase); V4 HANDOVER update in progress | 18:00 UTC (23:00 PKT) |
| V3-ST0 | DONE | f5e4f5a, docs/strategies_v3/ZERO_TRADES_CHECK.md (200-day average not warm, BTC below it) | 18:00 UTC (23:00 PKT) |
| V3-D5 | PARTIAL | module + tests, off by default; real connection NOT VERIFIED | 18:00 UTC (23:00 PKT) |
| V3-C4 | PARTIAL | soak monitor running on laptop; report not before 10 Nov | 18:00 UTC (23:00 PKT) |
| V3-C3 | BLOCKED | needs a test Postgres URL from the owner (OWNER_TODO) | 18:00 UTC (23:00 PKT) |
| V3-UI | PARTIAL | UI1 seen only in empty state | 18:00 UTC (23:00 PKT) |
| V3-CG | NOT STARTED | in progress (ops agent) | 18:00 UTC (23:00 PKT) |
| V3-OWN | DONE | owner made both GitHub repos private on 8 Nov (owner statement) | 18:00 UTC (23:00 PKT) |

## V4 items
| ID | Tier | Status | Proof / note | Updated |
|---|---|---|---|---|
| T1 | MUST | NOT STARTED | in progress (UI agent) | 18:00 UTC (23:00 PKT) |
| U1 | MUST | NOT STARTED | in progress (UI agent) | 18:00 UTC (23:00 PKT) |
| U2 | MUST | NOT STARTED | in progress (UI agent) | 18:00 UTC (23:00 PKT) |
| U3 | MUST | NOT STARTED | in progress (UI agent) | 18:00 UTC (23:00 PKT) |
| U4 | MUST | NOT STARTED | in progress (settings agent) | 18:00 UTC (23:00 PKT) |
| O1 | MUST | NOT STARTED | in progress (ops agent) | 18:00 UTC (23:00 PKT) |
| O2 | MUST | PARTIAL | V3 HANDOVER exists; V4 prompts in progress (docs agent) | 18:00 UTC (23:00 PKT) |
| SEC-A | MUST | PARTIAL | f5e4f5a secret scan; rerun before final deploy | 18:00 UTC (23:00 PKT) |
| SEC-B | MUST | NOT STARTED | RLS SQL + plan in progress (docs agent); apply only on "RLS laga do" | 18:00 UTC (23:00 PKT) |
| SEC-C | MUST | NOT STARTED | with U4 | 18:00 UTC (23:00 PKT) |
| SEC-D | MUST | PARTIAL | login page has no trading words (V3); re-check with U5 | 18:00 UTC (23:00 PKT) |
| SEC-E | MUST | PARTIAL | Supabase rotation guide (300e6e1); Telegram + dashboard password in progress | 18:00 UTC (23:00 PKT) |
| U5 | SHOULD | NOT STARTED | in progress (login agent) | 18:00 UTC (23:00 PKT) |
| M1 | SHOULD | NOT STARTED | | 18:00 UTC (23:00 PKT) |
| R1-R4 | SHOULD | NOT STARTED | in progress (research agent) | 18:00 UTC (23:00 PKT) |
| R5 | SHOULD | NOT STARTED | | 18:00 UTC (23:00 PKT) |
| X1-X6 | SHOULD | NOT STARTED | | 18:00 UTC (23:00 PKT) |
| A2-A7 | SHOULD | PARTIAL | A3/A6/A7 in progress (ops agent), A4/A5 in progress (docs agent) | 18:00 UTC (23:00 PKT) |
| Review | SHOULD | NOT STARTED | in progress (docs agent) | 18:00 UTC (23:00 PKT) |
| U6 | COULD | NOT STARTED | | 18:00 UTC (23:00 PKT) |
| M2 | COULD | NOT STARTED | | 18:00 UTC (23:00 PKT) |
| D1-D5 | COULD | NOT STARTED | D3/D4 with R1 | 18:00 UTC (23:00 PKT) |
| A1 | COULD | PARTIAL | weekly scorecard exists (O2 of V3); vs BTC not yet | 18:00 UTC (23:00 PKT) |
| P1 | COULD | NOT STARTED | in progress (docs agent) | 18:00 UTC (23:00 PKT) |
| LATER | LATER | NOT STARTED | plans in docs/HANDOVER/LATER_PLANS.md (docs agent) | 18:00 UTC (23:00 PKT) |

## Gates
| Gate | Status |
|---|---|
| H4 | waiting: full suite on 9aba467 |
| H5-H7 | not started |
