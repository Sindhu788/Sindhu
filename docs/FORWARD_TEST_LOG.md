# FORWARD TEST LOG (master plan A25 / P22)

Forward-test data is **never deleted or reset**. Every change that could affect how results are read is listed here with its time, so the
numbers stay interpretable. Evaluation is not before **2027-01-05** and needs at least 100 positions per candidate
(docs/BACKTEST_PROTOCOL.md). Until then, counts only, no verdict.

| UTC | Event | Effect on reading the results |
|---|---|---|
| 2026-11-05 22:38 | Deploy D1 (6390321): Cloud never uses Bybit/Binance; confluence UNKNOWN when regime data is missing (withheld from public send); automatic public signals off by code default | public Telegram signals stop; paper trading unchanged |
| 2026-11-05 23:09 | Deploy D2 (02d12c3): MAIN_WALLET added (mirrors research positions that pass every gate, with wallet rules); invalid config refuses new entries | research books unchanged; a new $100 wallet record starts |
| 2026-11-05 23:20:33 | **MAIN_WALLET created on Cloud**: $100.00 start (wallet_state `MAIN_WALLET:created_at`) | wallet results count from here |
| 2026-11-06 00:00 | Forward-test window starts (pre-registered) | positions opened from here count |
| 2026-11-06 00:14 | First two wallet entries (BTC/USDT 4h $51.53, NEAR/USDT 5m $48.37), both from strategies labelled FAILED | shows the old sizing (about 50 % per trade) |
| (next deploy, D3) | Wallet: one position at most equity / 4 (25 %); no-free-cash reason | later entries are smaller; the two above keep their size |

Registered forward-test candidates: **0** (`D:\sindhu_data\manifest\forward_registry.json`). The two V2 benchmark strategies (both
FRAGILE) are NOT registered; that is an owner decision (docs/OWNER_DECISIONS.md).

## 2026-11-06 06:48 UTC - MAIN_WALLET position cap 25 % -> 15 % (master plan V2 R4, N1)
- Change: one wallet position may use at most **15 % of equity** (before: equity / max_open_positions = 25 %). Stricter only.
- Setting `max_position_pct` (wallet settings), allowed 5-25; outside that range self-check reports a config error and the value is
  clamped. Takes effect on Cloud when commit (R4) is deployed at gate G1; positions already open are not resized.
- Effect on comparisons: wallet trades before and after this change are sized differently; compare P&L per trade in %, not in $.

- 2026-11-06 07:40 UTC - position cap 15 % live on Cloud (gate G1, ab38f58). Cloud database unavailable since 2026-11-06 17:32 UTC
  (Neon quota): no wallet trades are taken while it is down; the forward-test clock is paused, not reset.

- 2026-11-08 05:57 UTC: Cloud database moved Neon -> Supabase on 2026-11-07 (fresh, empty). Strategy on/off list restored from the laptop at the owner's request: 62 enabled (20 still paused by the old 7-loss rule, 42 active), capital multipliers capped at 1.0x. The Cloud engine was OFF from ~13:11 UTC 7 Nov; the forward-test clock for Cloud restarts when the engine is started again (no Cloud trades exist before that).

## 2026-11-08 14:41 UTC - Gate H2 deploy (master plan V3)
- Commit 28ba1b5 went live on Cloud (after H1 259a29f at 11:46 UTC). It adds the V3 risk and data-safety layer (heat cap 4 %, cluster cap 2 %, drawdown throttle, signal expiry, shock pause, liquidity slippage, data-quality and feed-down gates; all stricter-only) and the login-gated edge/drift/champion endpoints.
- Effect on comparisons: trades opened after this deploy are sized and filtered by the new caps; do not compare their P&L in dollars with trades before it, compare per trade in percent. The 15 % position cap from 2026-11-06 is unchanged.
- Checks recorded at deploy: /health 200 (GET and HEAD), no errors, RSS 205-240 MB, first scan after restart 346 s (cold), then 126 s, then 24 s. Engine state was restored ON.
- Forward-test clock: the Cloud database was a fresh Supabase database from 2026-11-07 and the engine was started again on 2026-11-08, so the clock is not reset by H2 but there is no live V3 trade history yet. No conclusion before 2027-01-05 (docs/FORWARD_TEST_PROTOCOL.md). Strategies ST1-ST10 are not part of the forward test (0 ROBUST).
