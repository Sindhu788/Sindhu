# Local scan profile (master plan V3 S2)

One live-candle scan of 3 coins in an isolated temp folder, 283 s wall time, measured 2026-11-08 05:42 UTC with cProfile (cProfile itself slows Python code by roughly 1.5-2x; use the ranking, not the absolute seconds).

## Stage lines

```
[scan-stages] total 282s | before_coins 173.6s x1 | classify 0.3s x3 | monitor_positions 0.1s x3 | process_coin 102.5s x3 | evaluate_strategies 82.8s x3 | open_risk_db 14.1s x25 | memory_release 0.3s x2 | flush_decisions 0.1s x1 | orphan_positions 0.0s x1 | housekeeping_full 4.7s x1 | telegram_sweep 0.0s x1 | counts coins_evaluated=3 strategy_evaluations=186 timeframe_frames=297 | db: 0 statements 0.0s, 0 commits 0.0s, 0 connection checkouts 0.0s (all threads) | memory release x2 0.3s total (trimmed 0x) | candles: 3 requests, 9 rows, 1.5s (cold 0, backfill 0, incremental 3, slow series >20s 0) | rss 189 MB
[scan-db] scan thread only: 0 statements 0.0s, 0 commits 0.0s, 0 checkouts 0.0s = 0s of 282s (0%) | top: 
[paper-trading] scan finished: complete, 3 coins, 0 errors, 283s
```

## Top 15 functions by cumulative time

```
7352495 function calls (7213932 primitive calls) in 282.746 seconds

   Ordered by: cumulative time
   List reduced from 2642 to 15 due to restriction <15>

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000  282.797  282.797 D:\sindhu_wtA\paper_trading\engine.py:561(_tick)
        1    0.003    0.003  282.797  282.797 D:\sindhu_wtA\paper_trading\engine.py:569(_run_scan)
        1    0.012    0.012  282.397  282.397 D:\sindhu_wtA\paper_trading\engine.py:614(_tick_impl)
   181/87    0.022    0.000  183.011    2.104 D:\sindhu_venv_stable\Lib\site-packages\requests\sessions.py:655(get)
   176/82    0.651    0.004  154.627    1.886 D:\sindhu_wtA\data_engine\live_candles.py:186(_fetch_page)
   178/84    0.011    0.000  146.284    1.741 D:\sindhu_wtA\data_engine\binance_client.py:9(_get)
  411/393    0.153    0.000  144.633    0.368 D:\sindhu_wtA\data_engine\resample.py:50(get_ohlcv)
  411/393    0.192    0.000  144.550    0.368 D:\sindhu_wtA\data_engine\live_candles.py:249(get_ohlcv_live)
    74/56    0.052    0.001  132.930    2.374 D:\sindhu_wtA\data_engine\live_candles.py:191(_fetch_range)
   177/83    0.008    0.000  131.616    1.586 D:\sindhu_wtA\data_engine\exchanges\binance.py:22(get_ohlcv)
   177/83    0.029    0.000  131.614    1.586 D:\sindhu_wtA\data_engine\binance_client.py:44(get_klines)
   181/87    0.028    0.000  117.301    1.348 D:\sindhu_venv_stable\Lib\site-packages\requests\sessions.py:557(request)
   181/87    0.037    0.000  116.179    1.335 D:\sindhu_venv_stable\Lib\site-packages\requests\sessions.py:752(send)
        3    0.009    0.003  102.487   34.162 D:\sindhu_wtA\paper_trading\engine.py:1017(_process_coin)
3787/2750    0.027    0.000   97.530    0.035 D:\sindhu_venv_stable\Lib\site-packages\requests\models.py:933(generate)
```

## Ranked time sinks (this cold 3-coin run, laptop, Binance public API)
| Rank | Where | Seconds | Share | What it means for the plan |
|---|---|---|---|---|
| 1 | Candle downloads (requests.get / `_fetch_page` / `get_ohlcv_live`, 411 calls) | ~145-183 | 51-65 % | the network, not Python, is the cost. S9 (lookback from strategy needs, incremental) and S1 (fetch only what an armed tier needs) attack this first |
| 2 | `before_coins`: exchange + 50 symbols 35 s, shortlist activity data 48 s, prefetch 91 s | 174 | 61 % | shortlist ranks 50 coins every scan; cache it per closed candle (S1/S9) |
| 3 | `evaluate_strategies` (62 strategies x 3 coins, 297 timeframe frames) | 83 | 29 % | mostly per-role candle fetches inside MultiTimeframeContext; S1 tiers |
| 4 | `open_risk_db` (25 risk/open calls) | 14 | 5 % | local SQLite; on Cloud this is Postgres round trips (S6) |
| 5 | housekeeping | 4.7 | 2 % | |
Database time on the scan thread was 0 s here (local SQLite through the shared connection is not counted by the Postgres counters). Cloud ranking needs the Cloud engine ON (stage timers only, no profiler on the free instance): NOT AVAILABLE yet.
