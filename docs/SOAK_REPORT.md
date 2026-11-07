# SOAK REPORT (master plan V2 R9, N3)

Samples: **7** from 2026-11-06T07:00:31Z to 2026-11-07T10:35:13Z (one every ~10 min, public /health and /health/details).

| Metric | Value |
|---|---|
| Uptime (samples with /health ok) | 71.4 % (5 of 7) |
| /health latency from the laptop | avg 3.94 s, worst 4.36 s |
| Memory (RSS from /health/details) | max 217 MB, min 217 MB |
| Restarts seen (started_at changed) | 1 |
| Commits seen | 3eabeac, ab38f58 |
| Scans finished (counter, per instance) | max 0 |
| Samples with an error | 2 |

Down samples (UTC): 2026-11-07T10:24:10Z, 2026-11-07T10:35:13Z

Note: the laptop's own internet also counts as 'down' here; one down sample is not proof of a Cloud outage.
A deploy restarts the service, so each deploy shows up as one restart.
