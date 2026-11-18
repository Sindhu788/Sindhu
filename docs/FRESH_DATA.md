# Fresh data (sealed)

**What:** every UTC day after 00:10 the server appends CLOSED 1d and 4h Binance spot candles for the 75-coin P12 research universe (RNDR -> RENDER, MATIC -> POL) into table `market_candles_fresh`, starting 2026-11-05 (the day after the 2026-11-04 cut-off). Columns: symbol, tf, open_time, OHLCV, source, fetched_at, checksum.
**Why:** a future lockbox on data nobody has looked at, so a PASS cannot come from peeking.
**Append-only:** an existing candle is never overwritten; if a later fetch differs, the first row stays and the difference is logged in `market_candles_fresh_conflicts`. Coins the exchange no longer lists show as gaps in the daily summary.
**Seal:** `paper_trading.m1_fresh.read_fresh()` is the only reader and raises `FreshDataSealed` unless BOTH `SINDHU_FRESH_UNSEAL=1` AND `docs/backtests/FRESH_UNSEAL.json` (`{"prereg_file": "...", "prereg_sha256": "..."}`) point at a pre-registration whose sha256 matches. A test scans research, backtest, strategy and school code to prove none of it touches the table.
**How to unseal later:** (1) write and freeze a pre-registration, (2) hash it (LF line endings), (3) commit FRESH_UNSEAL.json with that hash, (4) set the env flag for the research run only, (5) open the lockbox once through research/p4/framework.py.
Gaps are reported in the daily summary and `/api/system/health`. Collection also runs from `/internal/run-daily`.
