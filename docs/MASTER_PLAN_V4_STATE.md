# MASTER PLAN V4 — STATE

Statuses: DONE / PARTIAL / NOT STARTED / BLOCKED. Times are `HH:MM UTC (HH:MM PKT)`. Percent = (DONE + ½ PARTIAL) / items.
Started: 8 Nov 2026, 17:50 UTC (22:50 PKT). Branch: masterplan/partA (deploys merge to codex/trading-intelligence through gates only).

## Section 0 — Plan V3 leftovers
| ID | Status | Proof / note | Updated |
|---|---|---|---|
| V3-H3 | DONE | Full suite on 9aba467: 3,046 passed, 1 timing flake (test_health_light, passes alone). Deployed as merge 115b950 (tree identical to 9aba467), Render dep-dbodnt7b9u1s73di6mr0 live 20:32 UTC. 9.5 h after: /health GET+HEAD 200, report APIs 401 without login, memory 201-219 MB, scans ~20 s warm, only error = CoinGecko fallback line (V3-CG). | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-WIRE | DONE | d9abaf0 tests/test_v3_wire_wallet.py: cluster cap, same-bet cap, heat cap fire through wallet.offer/settle; X12/X01/X02 (test_wallet_x12_x01), X05 (test_shock_wiring), D2/X03/X06/X07 (test_entry_gates_v3), L1/L2/X10 (test_learning_wiring), R2 (test_r2_wiring). Finding: with 1 % x 4 positions the 4 % heat cap is only a backstop (fires for carried-over/over-risk positions). MAIN_WALLET defaults unchanged (test). | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-S1 | PARTIAL | 0a08861 + 3a01c50: armed-coins gate (tier_gate.py) built; 7-day BTC replay 6,054 points, 1,874 signals both ways, 0 differences, but only 3.7 % evaluations skipped; default OFF (SINDHU_TIER_ARMING, owner step on Render). Time saved NOT VERIFIED; other coins not replayed. A6 open_risk_db cache done. | 11:25 UTC 9 Nov (16:25 PKT) |
| V3-VAL | DONE | 0e6df3f validator refuses ROBUST/FRAGILE/PROMISING without benchmarks + register entry | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-Z1 | DONE | F2 re-measured on Cloud (737c438, docs/Z1_VERIFICATION.md); secret scan 11:15 UTC 9 Nov: 1,850 files, 3 findings, all old test fixtures; gate values test 24/24 | 11:25 UTC 9 Nov (16:25 PKT) |
| V3-DOCS | DONE | 300e6e1; V4 HANDOVER 022a8e6 | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-ST0 | DONE | f5e4f5a, docs/strategies_v3/ZERO_TRADES_CHECK.md (200-day average not warm, BTC below it) | 18:00 UTC (23:00 PKT) |
| V3-D5 | DONE | c8809ad: real Binance WS verified on laptop (port 443 + binance.vision; 9443 timed out): 4 closed candles OHLCV identical to REST. Wired in live_candles as flag-gated fallback when REST incremental fails; default OFF; Cloud needs 2nd flag; websockets not added to requirements (only when switched on). Cloud NOT VERIFIED. | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-C4 | PARTIAL | Soak monitor died with the session at 20:31 UTC 8 Nov; restarted 06:15 UTC 9 Nov (PID 12372). Gap of ~10 h will be reported honestly. | 06:20 UTC 9 Nov (11:20 PKT) |
| V3-C3 | BLOCKED | needs a test Postgres URL from the owner (OWNER_TODO) | 18:00 UTC (23:00 PKT) |
| V3-UI | PARTIAL | 5f7de9b: Edge cards with 600 real research trades checked (bug fixed); Home/Mission/wallet Trades only empty state (MAIN_WALLET rows live only on Cloud) - NOT VERIFIED with real wallet trades | 11:25 UTC 9 Nov (16:25 PKT) |
| V3-CG | DONE | 0a40e94, 9d2e071: CoinGecko down -> exchange 24h-volume ranking, last good list kept in DB, 15 min backoff; after H4 the Cloud log shows one 'no saved list yet: fallback used' line instead of ~10 errors per 30 min. Live Binance/OKX volume fetch on Cloud NOT VERIFIED | 11:25 UTC 9 Nov (16:25 PKT) |
| V3-OWN | DONE | owner made both GitHub repos private on 8 Nov (owner statement) | 18:00 UTC (23:00 PKT) |

## V4 items
| ID | Tier | Status | Proof / note | Updated |
|---|---|---|---|---|
| T1 | MUST | DONE | 65950c0 + 5f25a6a: timefmt (UTC+PKT, midnight/date rollover tests), header clock, all v2 pages, Telegram, reports; screenshots docs/ui/v4. Login page clock and some Telegram texts (telegram_commands, digests) still UTC only | 11:25 UTC 9 Nov (16:25 PKT) |
| U1 | MUST | DONE | 5f25a6a: Aaj ka haal home (390/1440, light/dark). Real wallet numbers NOT VERIFIED locally | 11:25 UTC 9 Nov (16:25 PKT) |
| U2 | MUST | DONE | 5f25a6a: nav = Aaj ka haal, Mission, Chart, Edge, System, Settings; rest under Advanced; /legacy hidden | 11:25 UTC 9 Nov (16:25 PKT) |
| U3 | MUST | PARTIAL | 65950c0: daily Hinglish report built, saved per PKT day, Telegram only with OWNER_CHAT_ID; first real 23:30 PKT run (18:30 UTC today) and real Telegram send NOT VERIFIED; Postgres path of sindhu_daily_reports not run on Supabase | 11:25 UTC 9 Nov (16:25 PKT) |
| U4 | MUST | DONE | d268e40: Settings > Security, username/password change, scrypt hash, 12+ chars, common-password list, strength meter, lockout 5/15 min, other sessions signed out, audit without values, last logins with IP hash, env recovery kept; tests/test_account_settings_u4.py 22 passed + 76 auth tests. 1440 px screenshot and Postgres path NOT VERIFIED. | 06:50 UTC 9 Nov (11:50 PKT) |
| O1 | MUST | DONE | 19a1c54, c2a8080: auto-resume VERIFIED on Cloud at the H4 redeploy (11:05 UTC): new instance scanned at 11:10 UTC without a manual Start; /health anonymous = {status: ok}, signed-in fields; ops watcher + 30-min limited alerts (real Telegram alert NOT VERIFIED) | 11:25 UTC 9 Nov (16:25 PKT) |
| O2 | MUST | DONE | 022a8e6 + 3096add: docs/HANDOVER README + PROMPT_1..5 + LATER_PLANS | 06:50 UTC 9 Nov (11:50 PKT) |
| SEC-A | MUST | DONE | 11:15 UTC 9 Nov: tools/secret_scan.py 1,850 files, 3 findings (old test fixtures, values not printed) | 11:25 UTC 9 Nov (16:25 PKT) |
| SEC-B | MUST | DONE | 8169bf2: docs/RLS_PLAN.md + sql/rls_*.sql prepared, NOT applied (waits for 'RLS laga do') | 06:50 UTC 9 Nov (11:50 PKT) |
| SEC-C | MUST | DONE | with U4 (d268e40) | 06:50 UTC 9 Nov (11:50 PKT) |
| SEC-D | MUST | DONE | login page text only SINDHU + Sign in (4fbdef1, test_login_v3 forbidden-words test unchanged) | 06:50 UTC 9 Nov (11:50 PKT) |
| SEC-E | MUST | DONE | 8169bf2: SECRETS_ROTATION for Supabase, Telegram, dashboard password | 06:50 UTC 9 Nov (11:50 PKT) |
| U5 | SHOULD | DONE | 4fbdef1: Canvas 2D blue brain (400 nodes, 240 phone), slide-in glass panel, keyboard Tab/Enter/Esc, reduced-motion still frame, ~13 KB gz new; 80 login/public tests pass; screenshots docs/ui/v4/login_*. Real phone fps NOT VERIFIED. | 06:50 UTC 9 Nov (11:50 PKT) |
| M1 | SHOULD | DONE | 45b5d48 backend + page (5f25a6a, real_mission_1440 screenshot); stricter-only stop at +$3. Real wallet trades NOT VERIFIED | 11:25 UTC 9 Nov (16:25 PKT) |
| R1-R4 | SHOULD | DONE | 5fc88bd, docs/strategies_v4/R1_SUMMARY.md: 5 strategies pre-registered then tested (R2 protocol, 43 register ids); 0 ROBUST (lockbox never opened); best TSM-F PROMISING BUT FRAGILE; survivorship bias flagged | 11:25 UTC 9 Nov (16:25 PKT) |
| R5 | SHOULD | DONE | fff3fba trades/day + fee share; b85037c confidence hidden by default (AUC 0.46). OWNER decision pending: ranking still uses confidence (OWNER_TODO) | 11:25 UTC 9 Nov (16:25 PKT) |
| X1-X6 | SHOULD | DONE | X1 5ac9112 (6 families PROMISING BUT FRAGILE, fail lockbox only); X2-X6 341ec09 stricter-only wallet rules; no live run yet | 11:25 UTC 9 Nov (16:25 PKT) |
| A2-A7 | SHOULD | PARTIAL | A3 ops alerts, A4 runbook, A5 changelog, A6 caches (1b47c9f, 3a01c50), A7 retry cap done; A2 laptop weekly backup script + restore test built (6600a53) but never run live: needs owner cmdkey step + install_tasks.cmd | 11:25 UTC 9 Nov (16:25 PKT) |
| Review | SHOULD | DONE | docs/PROJECT_REVIEW.md: 11 FIXED / 15 IN PROGRESS / 4 OWNER | 06:50 UTC 9 Nov (11:50 PKT) |
| U6 | COULD | DONE | 1606e42 + e87a3c4: BTC live chart at 390/1440 with Binance public feed, favicon link added (the 404s could not be reproduced; cause inferred), disabled Concept-marks toggle; OKX fallback and markers on real decisions NOT VERIFIED | 11:45 UTC 9 Nov (16:45 PKT) |
| M2 | COULD | DONE | 42ecb23: 10 detectors + 10 pre-registered tests, shadow only; 9 NO EDGE DEMONSTRATED, CHOCH PROMISING BUT FRAGILE (15m entry instead of 1m/5m) | 11:25 UTC 9 Nov (16:25 PKT) |
| D1-D5 | COULD | DONE | D1 32e68fe funding filter (OKX path on Cloud NOT VERIFIED), D2 3942d0d session stats, D3/D4 in R1 runs (Monte Carlo + config hash), D5 187d6b8 config/sindhu_v4.json | 11:25 UTC 9 Nov (16:25 PKT) |
| A1 | COULD | DONE | 32e68fe weekly Hinglish report with BTC comparison (first week shows NOT VERIFIED by design); real Sunday send NOT VERIFIED | 11:25 UTC 9 Nov (16:25 PKT) |
| P1 | COULD | DONE | docs/PORTFOLIO_README.md (honest: 0 ROBUST) | 06:50 UTC 9 Nov (11:50 PKT) |
| LATER | LATER | DONE | plans written in docs/HANDOVER/LATER_PLANS.md (not built, by design) | 11:25 UTC 9 Nov (16:25 PKT) |

## Gates
| Gate | Status |
|---|---|
| H3 | DONE 20:32 UTC 8 Nov (01:32 PKT 9 Nov), 115b950 |
| H4 | DONE 11:05 UTC 9 Nov (16:05 PKT), 1d1c1ac, tree = tested commit 5df745e; suite 3,192 passed + 4 cloud_runtime subprocess timeouts and 1 env_flag timeout under load (pass alone 33/33). /health 200, report APIs 401, auto-resume proven |
| H5 | DONE 11:34 UTC 9 Nov (16:34 PKT), 9507ecd (tree = tested commit e87a3c4). Full suite on e87a3c4: 3,257 passed, 0 failed (3 shards, 11:31 UTC). /health 200 GET+HEAD, new APIs 401 without login, no errors in the first 6 min. 15-min log check passed (11:34-11:51 UTC): 0 errors, RSS 241-248 MB, warm scans 16-23 s, full scan 170 s, auto-resume worked again |
| H6-H7 | not needed separately: their contents (U5, M1, R1, X1-X6, U6, M2, D1-D5, A1) were shipped in H4/H5 |
