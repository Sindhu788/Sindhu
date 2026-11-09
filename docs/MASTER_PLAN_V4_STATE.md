# MASTER PLAN V4 — STATE

Statuses: DONE / PARTIAL / NOT STARTED / BLOCKED. Times are `HH:MM UTC (HH:MM PKT)`. Percent = (DONE + ½ PARTIAL) / items.
Started: 8 Nov 2026, 17:50 UTC (22:50 PKT). Branch: masterplan/partA (deploys merge to codex/trading-intelligence through gates only).

## Section 0 — Plan V3 leftovers
| ID | Status | Proof / note | Updated |
|---|---|---|---|
| V3-H3 | DONE | Full suite on 9aba467: 3,046 passed, 1 timing flake (test_health_light, passes alone). Deployed as merge 115b950 (tree identical to 9aba467), Render dep-dbodnt7b9u1s73di6mr0 live 20:32 UTC. 9.5 h after: /health GET+HEAD 200, report APIs 401 without login, memory 201-219 MB, scans ~20 s warm, only error = CoinGecko fallback line (V3-CG). | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-WIRE | DONE | d9abaf0 tests/test_v3_wire_wallet.py: cluster cap, same-bet cap, heat cap fire through wallet.offer/settle; X12/X01/X02 (test_wallet_x12_x01), X05 (test_shock_wiring), D2/X03/X06/X07 (test_entry_gates_v3), L1/L2/X10 (test_learning_wiring), R2 (test_r2_wiring). Finding: with 1 % x 4 positions the 4 % heat cap is only a backstop (fires for carried-over/over-risk positions). MAIN_WALLET defaults unchanged (test). | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-S1 | PARTIAL | candle-close memo only | 18:00 UTC (23:00 PKT) |
| V3-VAL | DONE | 0e6df3f validator refuses ROBUST/FRAGILE/PROMISING without benchmarks + register entry | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-Z1 | PARTIAL | gate values test + secret scan done (f5e4f5a); F2 Cloud re-measure after H4 deploy | 18:00 UTC (23:00 PKT) |
| V3-DOCS | DONE | 300e6e1; V4 HANDOVER 022a8e6 | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-ST0 | DONE | f5e4f5a, docs/strategies_v3/ZERO_TRADES_CHECK.md (200-day average not warm, BTC below it) | 18:00 UTC (23:00 PKT) |
| V3-D5 | DONE | c8809ad: real Binance WS verified on laptop (port 443 + binance.vision; 9443 timed out): 4 closed candles OHLCV identical to REST. Wired in live_candles as flag-gated fallback when REST incremental fails; default OFF; Cloud needs 2nd flag; websockets not added to requirements (only when switched on). Cloud NOT VERIFIED. | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-C4 | PARTIAL | Soak monitor died with the session at 20:31 UTC 8 Nov; restarted 06:15 UTC 9 Nov (PID 12372). Gap of ~10 h will be reported honestly. | 06:20 UTC 9 Nov (11:20 PKT) |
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
| U4 | MUST | DONE | d268e40: Settings > Security, username/password change, scrypt hash, 12+ chars, common-password list, strength meter, lockout 5/15 min, other sessions signed out, audit without values, last logins with IP hash, env recovery kept; tests/test_account_settings_u4.py 22 passed + 76 auth tests. 1440 px screenshot and Postgres path NOT VERIFIED. | 06:50 UTC 9 Nov (11:50 PKT) |
| O1 | MUST | NOT STARTED | in progress (ops agent) | 18:00 UTC (23:00 PKT) |
| O2 | MUST | DONE | 022a8e6 + 3096add: docs/HANDOVER README + PROMPT_1..5 + LATER_PLANS | 06:50 UTC 9 Nov (11:50 PKT) |
| SEC-A | MUST | PARTIAL | f5e4f5a secret scan; rerun before final deploy | 18:00 UTC (23:00 PKT) |
| SEC-B | MUST | DONE | 8169bf2: docs/RLS_PLAN.md + sql/rls_*.sql prepared, NOT applied (waits for 'RLS laga do') | 06:50 UTC 9 Nov (11:50 PKT) |
| SEC-C | MUST | DONE | with U4 (d268e40) | 06:50 UTC 9 Nov (11:50 PKT) |
| SEC-D | MUST | DONE | login page text only SINDHU + Sign in (4fbdef1, test_login_v3 forbidden-words test unchanged) | 06:50 UTC 9 Nov (11:50 PKT) |
| SEC-E | MUST | DONE | 8169bf2: SECRETS_ROTATION for Supabase, Telegram, dashboard password | 06:50 UTC 9 Nov (11:50 PKT) |
| U5 | SHOULD | DONE | 4fbdef1: Canvas 2D blue brain (400 nodes, 240 phone), slide-in glass panel, keyboard Tab/Enter/Esc, reduced-motion still frame, ~13 KB gz new; 80 login/public tests pass; screenshots docs/ui/v4/login_*. Real phone fps NOT VERIFIED. | 06:50 UTC 9 Nov (11:50 PKT) |
| M1 | SHOULD | PARTIAL | 45b5d48 backend + stricter-only stop + /api/v4/mission (10 tests); page in progress (UI agent) | 06:50 UTC 9 Nov (11:50 PKT) |
| R1-R4 | SHOULD | NOT STARTED | in progress (research agent) | 18:00 UTC (23:00 PKT) |
| R5 | SHOULD | NOT STARTED | | 18:00 UTC (23:00 PKT) |
| X1-X6 | SHOULD | NOT STARTED | X2-X6 in progress (risk agent); X1 exits need research backtest first | 06:50 UTC 9 Nov (11:50 PKT) |
| A2-A7 | SHOULD | PARTIAL | A4 RUNBOOK + A5 CHANGELOG done (8169bf2, 4fbdef1); A2 backups (docs agent), A3/A6/A7 (ops agent) in progress | 06:50 UTC 9 Nov (11:50 PKT) |
| Review | SHOULD | DONE | docs/PROJECT_REVIEW.md: 11 FIXED / 15 IN PROGRESS / 4 OWNER | 06:50 UTC 9 Nov (11:50 PKT) |
| U6 | COULD | NOT STARTED | in progress (chart agent) | 06:50 UTC 9 Nov (11:50 PKT) |
| M2 | COULD | NOT STARTED | | 18:00 UTC (23:00 PKT) |
| D1-D5 | COULD | NOT STARTED | D2 in progress (docs agent); D3/D4 with R1 | 06:50 UTC 9 Nov (11:50 PKT) |
| A1 | COULD | PARTIAL | weekly scorecard exists (O2 of V3); vs BTC not yet | 18:00 UTC (23:00 PKT) |
| P1 | COULD | DONE | docs/PORTFOLIO_README.md (honest: 0 ROBUST) | 06:50 UTC 9 Nov (11:50 PKT) |
| LATER | LATER | NOT STARTED | plans in docs/HANDOVER/LATER_PLANS.md (docs agent) | 18:00 UTC (23:00 PKT) |

## Gates
| Gate | Status |
|---|---|
| H3 | DONE 20:32 UTC 8 Nov (01:32 PKT 9 Nov), 115b950 |
| H4 | waiting: remaining Section 0 rows (S1, UI real data, CG, Z1 Cloud re-measure) |
| H5-H7 | not started |
