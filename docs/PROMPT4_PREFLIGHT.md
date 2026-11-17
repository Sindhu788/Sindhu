# Prompt 4 - Part 0 preflight (read-only findings)

## 0.1 Front-end (look) vs backend (logic) changes made by Prompt 3
Base before the Prompt 3 UI redesign: `05de116` (Prompt 3 integration base: Prompt 1 merged into Prompt 2). Deployed Prompt 3 head: `e4ab02a`.
Command used: `git diff --stat 05de116 e4ab02a -- sindhu_web`.

Front-end / design files changed by Prompt 3 (restored to `05de116` in Prompt 4 Part A):
- sindhu_web/static/css/tokens.css (navy/blue theme), ds.css (+60 lines: brain panel, page transition, tables-as-cards), login.css
- sindhu_web/static/login.html (SECURE ACCESS / SYSTEM ONLINE tags), js/v2/login.js (leave transition), js/v2/core_sphere.js (WebGL-like core sphere)
- sindhu_web/static/js/v2/shell.js (helper lines per page, tables-as-cards observer)

Front-end files KEPT (logic, not look): js/v2/pages_home.js (mounts brain panel), js/v2/pages_settings.js (guest-link list refresh bug fix),
js/v2/brain_panel.js (restyled in Prompt 4: plain CSS orb instead of the sphere canvas), sindhu_web/assets.py (core_sphere no longer in the app bundle).

Backend / logic files from Prompt 3 (all KEPT): sindhu_web/api/brain_v4.py, sindhu_web/server.py, cloud_runtime/app.py, sindhu_web/private_access.py,
paper_trading/shadow_st4h.py, paper_trading/ops_watch.py, research/p3/*, tests, docs.

## 0.2 Local historical data
- Path: `D:/sindhu_data/candles/binance/<SYMBOL>/1m/YYYY-MM.parquet` (+ `1m_daily/YYYY-MM-DD.parquet` for the current partial month). 1.1 GB. READ-ONLY use.
  Also `D:/sindhu_data/daily/*_1d.parquet` (22 files) and `candles_native/binance` (5 coins).
- Timeframe: 1m only. Columns: open_time (epoch ms, UTC), open, high, low, close, volume, quote_volume, trades, taker_buy_base, taker_buy_quote.
- 49 coins. 46 cover 2025-11-01 00:00 UTC to 2026-11-04 23:59 UTC (531,360 rows each = 369 days). Short history: GRAMUSDT from 2026-07-02, HYPEUSDT from 2026-09-24,
  MARSCOINUSDT from 2026-09-04; TONUSDT ends 2026-06-30 02:59 (delisted/stopped). Total 24,587,700 rows.
- Quality (script research/p4/data_audit.py, output docs/p4_data_audit.json): duplicates 0; gaps (missing minutes) 0; invalid OHLC rows 0; timestamps are epoch ms = UTC.
  Spikes (>20% in one minute): BMTUSDT 32.8%, GTCUSDT 53.9%, XPLUSDT 23.3% (one each; thin new listings, kept as-is, noted).
- Resampling to 1h/4h/1d uses closed candles only (the runner drops any bar whose end is after the last 1m minute).

## 0.3 Parallel job (R2)
At the start of Prompt 4 no python process was running on this laptop (checked with Get-CimInstance Win32_Process). All access to `D:/sindhu_data` is read-only
(pandas.read_parquet only); nothing there is written, moved or deleted. Our compute runs at low priority (nice), at most 2 worker processes.
