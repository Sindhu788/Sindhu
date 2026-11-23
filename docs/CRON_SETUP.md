# Keep the daily jobs running while Render sleeps (OWNER step, about 5 minutes)

Why: Render free sleeps when idle; a sleeping service cannot write the 00:02 UTC tracker record. A ping every 10 minutes keeps it awake and wakes it for the daily job.

1. Make a random secret of 40+ characters (password manager). Put it on Render as env `SINDHU_CRON_SECRET`. Never paste it in chat.
2. Supabase (project yzxqebpkrqagjedksjqd) > Database > Extensions: enable `pg_cron` and `pg_net`.
3. Supabase > SQL editor. Replace `<SECRET>` yourself and do not share the SQL afterwards:

```sql
select cron.schedule('sindhu-heartbeat', '*/10 * * * *', $job$ select net.http_get(url:='https://sindhu-cloud-1.onrender.com/internal/heartbeat', headers:='{"X-Sindhu-Cron":"<SECRET>"}'::jsonb, timeout_milliseconds:=60000) $job$);
select cron.schedule('sindhu-run-daily', '5 0 * * *', $job$ select net.http_get(url:='https://sindhu-cloud-1.onrender.com/internal/run-daily', headers:='{"X-Sindhu-Cron":"<SECRET>"}'::jsonb, timeout_milliseconds:=120000) $job$);
```

4. Check: `select * from cron.job_run_details order by start_time desc limit 5;` and `/api/system/health` (last_heartbeat under 15 minutes).

Both endpoints are idempotent (a second call never double-records). Without the secret they answer the neutral 404.
Free alternative: cron-job.org with the same two URLs and the header `X-Sindhu-Cron`.
Remove: `select cron.unschedule('sindhu-heartbeat'); select cron.unschedule('sindhu-run-daily');`
