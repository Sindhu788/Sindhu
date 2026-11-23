# SCHOOL PREFLIGHT

## S0.1 What exists (VERIFIED by reading the repo)
- Backtest rules and lockbox register: `docs/BACKTEST_RULES.md`, `research/p4/framework.py` (`lockbox_guard`, `lockbox_log`, `load_frames`, `buy_and_hold`, `regime`), register `docs/backtests/LOCKBOX_REGISTER.json`. School exams reuse `lockbox_guard` / `lockbox_log` with strategy ids `school:<concept>`.
- Grand results: Phase 1 (42 library strategies: PASS 0, FAIL 38, INCONCLUSIVE 4, PARTIAL), Phase 2 what-if (cooldown NOT_BETTER), Phase 3 wallets (MAIN + LAB). LAB wallets take strategy ids from `paper_trading/strategy_switch.py`.
- UI: old S2 style (`sindhu_web/static/js/v2/*.js`, bundle list in `sindhu_web/assets.py`, nav in `shell.js`). New pages are owner-only; the Prompt 2 allowlist already answers 403 to guests for every API except the guest view, and each new handler re-checks.

## S0.2 Candle data
- Local: `D:\sindhu_data\candles\binance\<COIN>USDT\1m\*.parquet` (monthly, epoch ms UTC), 49 coin folders, 2025-11-01 .. 2026-11-04. A read-only copy sits in `D:\sindhu_g1_run\dataroot`. Only 1m exists on disk; 15m / 1h / 4h / 1d are resampled (complete windows only, `data_platform/resample.py`).
- Cloud (Supabase): VERIFIED by listing all tables: there is NO candle table. The cloud engine fetches candles live from the exchange (`data_engine/live_candles.py`, in-memory cache). So the Render chart API fetches live candles with the same module (exchange fallback list), serves what the exchange returns (max about 1,000 candles per page, paged) and states the real range in the response (`range`, `source`). The local laptop uses the same API (the stable venv has no pyarrow, so no parquet there).
- Exams run only locally (research venv with pyarrow), never on Render.

## S0.3 Chart library
TradingView Lightweight Charts v4.2.3 (Apache-2.0), already vendored in the repo (`sindhu_web/static/vendor/lightweight-charts-4.2.3.standalone.production.js`, `LICENSE` and a `VENDOR.md` entry; no CDN). School reuses that copy, nothing new was vendored. v4 has no shape primitives, so boxes/zones are drawn on a canvas overlay synchronised through `timeScale().timeToCoordinate` and `series.priceToCoordinate`; markers use the built-in `setMarkers`; lines use `createPriceLine`.
