# Prompt 1 final report: loss-stopping fixes (written 2026-11-16 23:30 UTC / 2026-11-17 04:30 PKT)

**Prompt 1: 8/9 steps DONE, 1 PARTIAL (F8 epoch-2 start is pending on one open position), 0 BLOCKED.** Paper trading only.
The Prompt 3 session took over the last steps of this prompt (deploy, Render verification, this report) because the Prompt 1 work had stalled after its test run.

## Steps
| Step | Status | Commit | Evidence |
|---|---|---|---|
| F1 strategy eligibility (only ROBUST / FRAGILE classes trade; others shadow) | DONE | 7c32e17 | tests/test_p1_gates.py |
| F2 regime gate (coin / BTC trending_down or volatile, BTC below 200-day average; fails closed) | DONE | 7c32e17, 76d3dac | tests; `[p1-regime]` log line NOT seen live yet (see below) |
| F3 minimum target and net RR >= 2.0 after costs | DONE | 7c32e17 | tests |
| F4 coin allowlist (10 coins, liquidity rule) | DONE | 7c32e17, 4c51174 | docs/PROMPT1_COIN_UNIVERSE.md; live scans show "10 coins" |
| F5 timeframes 4h / 1d only | DONE | 7c32e17 | tests |
| F6 wallet-level pause at profit factor < 0.9 after 20 trades, owner resume | DONE | 7c32e17 | tests |
| F7 idle state (API, Home, daily report) | DONE | 7c32e17 | tests |
| F8 epoch-2 archive and restart | PARTIAL | 7c32e17 | live: `epoch2_pending = 1`, journal row `EPOCH2_PENDING`; 1 epoch-1 position is still open and must close on its own stop/target first |
| What-if report | DONE | 76d3dac | docs/PROMPT1_WHATIF.md |

Deviation from the brief: F1-F8 are one code commit (7c32e17), not one commit per step. 39 tests in tests/test_p1_gates.py.

## Tests
Full suite on 76d3dac (3 shards): 1,028 passed + 3 skipped, 1,116 passed + 1 skipped, 1,166 passed. **3,310 passed, 4 skipped, 0 failed.**

## Deploy and Render verification
- Merged `--no-ff` into the deploy branch as f98b693 (tree identical to 76d3dac: empty diff), pushed 2026-11-16 19:05 UTC. Render deploy `dep-dbtl8a61egvs73842vkg` live at 19:08:25 UTC.
- Engine auto-resumed: `[2026-11-16 19:08:13] [paper-trading] engine started`. No `Traceback` line in the first 30 minutes.
- Last 3 scans (UTC): `23:21:00 scan finished: complete, 10 coins, 0 errors, 22s`; `23:22:17 ... complete, 10 coins, 0 errors, 17s`; `23:23:34 ... complete, 10 coins, 0 errors, 17s`.
- Memory: Render metric 215-236 MB between 19:10 and 23:10 UTC; process rss 262-266 MB in the scan lines. Below 450 MB.
- Wallet since the deploy: 0 trades opened; 5 signals rejected ("wallet is long-only"); 1 info row `EPOCH2_PENDING`.

## Exact MAIN_WALLET state (Supabase, 2026-11-16 23:27 UTC)
Cash $84.40. 65 closed positions, 1 open (epoch 1). `epoch2_pending = 1`: epoch 2 has NOT started yet; it starts by itself when the open position closes. New entries are already blocked by the new gates. Nothing was deleted; the epoch-1 archive copy is described in docs/FORWARD_TEST_EPOCH2.md.

## What-if (in-sample, rough, not proof)
See docs/PROMPT1_WHATIF.md. On the 390 closed research longs (virtual -10,648), F1 alone would have rejected all 390; F2+F3+F4+F5 without F1 would have kept 2 trades (-100). On the wallet's 62 closed trades (-$10.52) see section B there. Caveats: the gates were designed after seeing these trades, 8 days of one falling market, BTC parts of F2 and the ATR part of F3 could not be replayed.

## NOT VERIFIED
- The `[p1-regime]` log line and the F2 BTC 200-day read on Render (no signal has reached that gate yet, so the line was never written).
- F6 pause / resume and the epoch-2 switch on live data (not triggered yet).
- Idle state text on the live Home page (not opened: needs the owner login).

## Left for the owner
OWNER_CHAT_ID on Render (alerts), yearly coin re-rank decision, and the other items in docs/OWNER_TODO.md.
