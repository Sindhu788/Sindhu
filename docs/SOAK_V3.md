# Soak V3 (plan C4, carry-over of V2 N3/R9)

- Target: https://sindhu-cloud-1.onrender.com (Supabase-backed Cloud), public `GET /health` only (no login, no secrets, read-only).
- Monitor: `tools/soak_monitor_v3.py` (every 300 s for 48 h; one row per sample: time_utc, http_code, latency_s, ok, error).
- Started: 2026-11-08 ~15:23 UTC (PID 15956 at launch, detached via `D:\sindhu_runtime\launch_soak_v3.py`); ends ~2026-11-10 15:23 UTC.
- Log: `D:\sindhu_runtime\soak_v3\soak_v3.csv` (stdout/warnings: `D:\sindhu_runtime\soak_v3_stdout.txt`).
- Report: `D:\sindhu_venv_stable\Scripts\python.exe tools\soak_report.py [csv]` prints sample count, span, gaps > 15 min, p50/p95/max latency, failures.
- Expected: 576 samples over 48 h. If the PC sleeps or reboots the monitor dies; restart it with the launcher (rows append, gaps show in the report).
- Pass criteria (plan gives none numerically; "report samples and gaps"): at least ~550 samples, no gap > 15 min, failures < 1 % and none consecutive more than 2, p95 latency reasonable (< 5 s; first sample after Render idle can be a cold start).
- Note: laptop internet outages count as failures/gaps; one failure alone is not proof of a Cloud outage. The old `ops/soak/*` monitor (needs login for /health/details) is left untouched.
