# School chart: performance (measured, not promised)

Measured on the owner's Windows laptop, local test server (`cloud_runtime.app`, isolated data dir, live Binance candles from this machine), Chrome-based Browser pane.
Script: `D:\sindhu_g1_run\school_perf.py` (10 coins, 1h, 2000 candles; cold = first request after the cache was empty, warm = repeated request).

| Measure | Result | Status |
|---|---|---|
| API cold, 2000 candles (exchange paging + detectors + signals) | p50 3.6 s, p95 3.9 s | VERIFIED. The 1.5 s target is **NOT MET cold**. |
| API warm (45 s candle cache + annotation cache), 2000 candles | p50 0.54 s, p95 1.07 s (BTC repeated: 0.33 s) | VERIFIED |
| API 3000 candles (BTC), warm | 0.5 s, payload 2.4 MB | VERIFIED |
| Browser render after data arrives (setData + overlay draw) | 80-250 ms (1500-3000 candles) | VERIFIED (`window.__schoolPerf`) |
| Overlay draw per frame (all layers, 3000 candles) | 19-24 ms | VERIFIED. Borderline for a hard 50 fps; fine for 30-40 fps |
| FPS while panning/zooming | NOT VERIFIED: the Browser pane was hidden, so `requestAnimationFrame` did not fire; no number is claimed | NOT VERIFIED |
| JS heap with 3000 candles + all layers | about 7 MB used JS heap (Chrome `performance.memory`) | VERIFIED |
| Phone width (375 px): no horizontal scroll, chart 342 px wide | `scrollWidth == clientWidth` | VERIFIED |

## What was fixed because of these numbers
* `/api/school/chart` returned a FastAPI `jsonable_encoder` result: about 2.4 s for a 2.4 MB body. It now uses a plain `json.dumps` response (same JSON, warm time 2.5 s -> 0.5 s).
* The regime detector computed `nanmedian` bar by bar (2 s per 2000 candles). It is vectorised with `sliding_window_view`; the output was compared with the old loop on a 1500-bar series with volatility changes and is **identical** (so the frozen exam results are unchanged).

## Why cold is still slow
About 1-1.5 s is paging the exchange for candles (Binance locally, OKX fallback on Render) and 1-2 s is the detector + signal pass. Both are cached (candles 45 s, annotations 60 entries), so the second view of a chart is fast. To reach 1.5 s cold the candle download would have to be cached for longer: the older candles never change, so a 5-minute cache of everything except the newest candle is a safe next step (not done: it was not asked for and changes nothing about correctness).

## Limits that protect memory
Max 3000 candles per request (`school/data.py: MAX_CANDLES`), max 60 cached chart computations, lazy loading of older history by scrolling left.
