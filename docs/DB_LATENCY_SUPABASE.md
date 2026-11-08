# Database latency on Supabase (master plan V3 S6) - 8 Nov 2026

**Verdict: VERIFIED BETTER.** Measured on Cloud (Render Oregon -> Supabase us-west-1, session pooler), live commit 2989fcb, 10 coins.

| Metric | Neon / Ohio (G1, 6 Nov) | Supabase (8 Nov 07:50-07:58 UTC) | Source |
|---|---|---|---|
| SELECT 1 x20 | p50 47.2 ms | p50 19.2-21.1 ms, p95 39-42 ms | app log `[db-latency]` (4 hourly probes) |
| Warm scan total | 1,808-2,179 s | 33-76 s (first warm-up scan 167 s) | `[scan-stages]` |
| DB share of the scan thread | 56-62 % | 20-39 % | `[scan-db]` |
| Statements / commits per warm scan | (not comparable) | 104-351 statements, 103-348 commits | `[scan-db]` |
| Cost per statement incl. commit | ~ | ~43-65 ms | statement s + commit s / count |

The scan got ~30-60x faster mainly because the database is closer and faster; the 10-coin shortlist is the same as before.

## Biggest remaining statements (per scan) and what was done
| Statement | Count per scan | Fix | Where |
|---|---|---|---|
| `SELECT value_json FROM cloud_settings WHERE key=?` | 68-262 | 10 s read cache (V2 R5, already in the undeployed code) | storage.get_cloud_setting |
| `SELECT ... FROM paper_strategy_config` (list) | 36-90 | 10 s read cache, cleared by all 7 writers (V3 S6) | storage.list_paper_strategy_configs |
| `UPDATE paper_positions SET lowest_price_seen ...` | 36-41 | skipped when the tick is inside the range already written (V3 S6) | storage.update_position_excursion |
| one commit per statement | ~1 commit per statement | NOT CHANGED yet: one transaction per scan would touch every writer; candidate after H1 measurements | - |

Expected effect at H1: roughly 100-350 fewer round trips per scan (~4-15 s at ~43 ms). To be measured after the H1 deploy with the same `[scan-db]` line (not claimed before that).

Other finding (S5): `memory_release` takes 11-12 s per scan (9 calls x ~1.3 s) on Cloud - about a third of a 33 s scan.

Connection behaviour (pooler): the V2 pool keeps pre-ping/keepalive (db_backend `_KEEPALIVE_KW`, breaker); no blind retry of writes. Database security settings were not touched (SEC3).
