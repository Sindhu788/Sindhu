# S1 tiered scan: 7-day replay (full scan vs. "armed coins" scan)

Date: 9 Nov 2026, run on the laptop with read-only stored data. Raw numbers are in `docs/S1_TIERED_REPLAY.json`. Tool: `tools/tier_replay.py` (needs pyarrow: `D:/sindhu_venv_bt`).

## What was built
- **Step 1 (V3, already live):** the candle-close memo (`paper_trading/candle_memo.py`). A strategy is skipped while none of its timeframe roles has closed a new candle.
- **Step 2 (this item):** `paper_trading/tier_gate.py`, the "armed" gate (1h bias -> 15m analysis -> 1m/5m entry only for armed coins). The flag is `SINDHU_TIER_ARMING`, **default OFF**. Nothing changes until it is set to `1`.
- **Disarm rule.** After a full evaluation that gave no signal, a (coin, strategy) is disarmed only when every entry path (all entry conditions / each long and each short set / every rule group / any confirmation condition) contains a condition that meets all of these:
  - it is tagged with a higher-timeframe role (a timeframe different from entry);
  - it reads ONLY that role's own columns. This is traced: every column `_eval` reads is recorded, so one `entry_*` or `close` column makes the condition ineligible;
  - it is false now;
  - its whole lookback window maps to the role's last closed candle.
- **Why that cannot change a signal.** `MultiTimeframeContext.build()` gives each entry row the role's last closed candle (merge_asof backward). `prepare()` only writes `entry_*`/OHLCV columns. So the condition stays false until that role's next candle closes.
- **When a disarm ends:** at that close (candle-open timestamps), at a role history-window change (UTC midnight), or when the strategy config changes.
- **What is never skipped:** strategies whose entry does not depend on a higher-timeframe condition. That includes every strategy whose higher-timeframe logic is computed into `entry_*` columns, such as the sweep/confluence families.
- **Gates:** no gate, risk limit or MAIN_WALLET rule is touched. Skipping only removes evaluations that cannot produce a candidate.

## Replay
- **Data:** Binance BTCUSDT 1m candles from `D:/sindhu_data`, resampled in memory.
- **Window:** 24 Oct 23:00 UTC (25 Oct 04:00 PKT) to 31 Oct 23:00 UTC (1 Nov 04:00 PKT), 7 days.
- **Scans:** one every 10 minutes. The candle memo was ON in both runs, as in production.
- **Strategies:** the 12 enabled strategies (8 Nov list) that have a higher-timeframe condition in every entry path. These are the only ones the gate can ever touch.

| | full scan | tiered scan |
|---|---|---|
| scan points (6 runs) | 6,054 | 6,054 |
| signals | 1,874 | 1,874 |
| differences | - | **0** (identical in every scan) |
| strategy evaluations | 9,084 | 8,752 |
| evaluations skipped by the gate | - | 332 (3.7 %) |

Per run (strategy pair, evaluations full -> tiered, skipped):

| strategies | evaluations | skipped |
|---|---|---|
| b36687e8401a (1d/1m), b4caef4ee47d (1d/4h/1h) | 1,178 -> 1,178 | 0 |
| 480cc42075a4 (1h/5m), 99fbf2454f8a (1d/4h/1h) | 1,178 -> 1,178 | 0 |
| 8d527d2e0861 (1h/5m), 59978271c6ce (1h/15m) | 1,682 -> 1,350 | 332 |
| d62e5015a93b (4h/5m), 86ceac60820b (1h/15m) | 1,682 -> 1,682 | 0 |
| 45a238de1868 (1h/5m), 798166a860a3 (1h/15m) | 1,682 -> 1,682 | 0 |
| d3e441733525 (15m/5m), 6c9dddb14b67 (1d/15m) | 1,682 -> 1,682 | 0 |

**Time saved per scan.** The wall-clock seconds in the JSON are **not usable**. Six replays ran in parallel on a shared laptop, and runs with zero skips also show the second (tiered) run 15–60 % faster because of warm caches and load. The honest measure is evaluations: **3.7 % fewer** for these 12 strategies. Across all 62 enabled strategies it is about 1–2 %. Time saved on Cloud: **NOT VERIFIED**.

## Why the gain is small
Most higher-timeframe conditions in the library are not "pure": they compare the entry price with a higher-timeframe level (support/resistance, zones, PDH/PDL, value area), or the higher-timeframe logic is computed into `entry_*` confirm columns. Skipping those is not provably safe, so the gate leaves them alone (stricter-or-equal by design). The large Cloud cost (evaluate_strategies 66–90 s) comes from these strategies. A bigger cut would need a per-family proof of each `entry_*` concept: what it depends on, and its earliest possible change.

## Decision
- The replay is identical, so switching ON is allowed. It stays **OFF by default** (safest choice): the gain is small, only one coin was replayed, and one residual risk is not covered. That risk, shared with the candle memo, is a stored higher-timeframe candle revised by a backfill before its next close.
- To switch on: set `SINDHU_TIER_ARMING=1`, an owner step on Render. Re-run the replay on more coins first.

## Also done (A6, open_risk_db)
- `storage.is_strategy_paused()` (one DB read per approved candidate) now uses the same 10 s strategy-config cache. All writers clear that cache, so a "paused" state is never served stale.
- `get_paper_strategy_config()` was already cached (earlier commit).
- The other reads in open_risk_db (cooling-off, auto-avoid, position lock/cooldown in guards, risk_manager) are gate/risk code and were **not** changed.
