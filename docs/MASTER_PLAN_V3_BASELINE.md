# Master plan V3 F2 - baseline (7 Nov 2026, before any V3 change)

Live Cloud commit 2989fcb (Supabase since ~13:10 UTC 7 Nov). Local HEAD 489af27 (Login V3 code, not deployed).
Rule: every number says how and where it was measured. Re-measured in Z1.

| Item | Value | Method / where | Note |
|---|---|---|---|
| Cloud `/health` latency | p50 0.51 s, max 1.36 s (n=10); earlier 3 samples 0.95-1.86 s | curl from the laptop (Pakistan) to sindhu-cloud-1.onrender.com | includes internet round trip PK -> Oregon |
| Cloud DB round trip (SELECT 1 x20) | p50 19.5-21.1 ms, p95 39.0-41.9 ms (3 hourly probes 13:12, 13:33, 14:33 UTC) | app log `[db-latency]` (V2 R5 probe) | Neon/Ohio (G1, 6 Nov) was p50 47.2 ms: **Supabase ~2.3x faster per round trip** (S6 will confirm the share of scan time) |
| Cloud memory (engine OFF) | 164-165 MB (14:00-15:30 UTC), 148 MB right after start | Render metrics, 30 min resolution | idle number only; G1 with the engine ON (Neon) was RSS 359-392 MB |
| Cloud CPU (engine OFF) | 0.003 CPU | Render metrics | idle |
| Cloud scan duration / scans per hour / errors per hour | **NOT AVAILABLE** | - | the Cloud engine has been OFF since the Supabase move ("Staying OFF", 13:11 and 13:32 UTC). Reference only (Neon, G1, 6 Nov): 1,808-2,179 s per warm scan, DB 56-62 % of scan time |
| Cloud log lines per hour | ~4-6 app lines/hour while idle (status-ping, db-latency); G1 with engine ON: ~33/h | Render logs 13:30-15:10 UTC | |
| Local scan | **NOT AVAILABLE** | - | the laptop app runs in SAFE_START (by design: no scanner, no engine) |
| Local app start | 15-16 s warm, 36 s while the test suite used the CPU, ~70 s cold | `start_local.cmd` runs (Login V3 STEP 1, today) | |
| Evaluations per scan (S1 baseline) | 62 live strategies per coin (same set for every market state); 99 timeframe frames per coin. With the default 20-coin shortlist: **1,240 strategy evaluations and 1,980 timeframe frames per scan**, every scan | `strategy_matcher.relevant_strategies` + `research_only` filter on the local library (D:/sindhu_runtime/strategy_library, 154 entries) | Cloud's library on the new database NOT VERIFIED (may differ) |
| Timeframes used (all roles) | 1h 37, 15m 21, 5m 17, 4h 13, 1d 10, 1m 1; entry roles: 1h 22, 15m 17, 5m 17, 4h 3, 1d 2, 1m 1 | same | only one strategy has a 1m role today |
| Candle download volume per scan | **NOT AVAILABLE** now (no scans); code fact: every role asks for 20 days (1m = 28,800 rows, 5m = 5,760, 15m = 1,920) | `signal_generator._lookback_start_ms`, audit section 2 | S9 baseline from G1 logs: full 1m refetch ~97 pages, ~49 s per coin |
| Dashboard home | V2 PG11 (lab, local QA server): JS 32 KB gzip, LCP 0.8-2.2 s, CLS <= 0.045 | `tools/ui_v2_audit.py` (docs/ui/v2/after/audit.json) | not re-measured today |

## Other facts seen while measuring
- Telegram: "public signal delivery is BLOCKED (auto_send_enabled OFF)" and "Telegram sending is currently ON (restored)"; daily report sent 13:11 UTC (ok=True). Status ping skipped: personal_chat_id not set (owner task).
- Render's own probe sends `HEAD /` -> 405 at each start (harmless; /health HEAD is 200).
- The last Neon attempt (12:36 UTC) failed with the quota error, then the owner switched DATABASE_URL to Supabase.

## Cloud engine started 8 Nov 06:47:59 UTC (owner)
- First (cold) scan with the default 50 coins: memory 164 -> 411 MB peak (07:22 UTC), 359 MB at 07:24 after trimming; CPU 0.03-0.09. Prefetch still running after 35 min. Settings restored to 10 liquidity coins at 07:24 (owner log); the next scans give the real Cloud baseline (scan time, DB share) - to be filled in.
