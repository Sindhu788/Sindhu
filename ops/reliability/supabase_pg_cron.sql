-- SINDHU on Supabase: backup scheduler (second trigger) + nightly in-database backup copy. NOT applied by this repo.
-- The owner runs it in the Supabase SQL editor of the SINDHU project, after reading docs/RELIABILITY.md section 7.
-- No secret appears here: the cron secret and the base URL are stored once in Supabase Vault and read by name.

create extension if not exists pg_cron;
create extension if not exists pg_net;

-- 1) Store the two values once (run these two lines yourself with your own values; they are not in this file):
--    select vault.create_secret('<paste SINDHU_CRON_SECRET value>', 'sindhu_cron_secret');
--    select vault.create_secret('<paste your Render base URL>',      'sindhu_base_url');

-- 2) Scan trigger every 5 minutes (same endpoint and header as the Cloudflare Worker; slot-idempotent on the server).
select cron.schedule('sindhu-scan-trigger', '*/5 * * * *', $job$
  select net.http_post(
    url     := (select decrypted_secret from vault.decrypted_secrets where name = 'sindhu_base_url') || '/internal/nx/scan-trigger',
    headers := jsonb_build_object('X-Sindhu-Cron', (select decrypted_secret from vault.decrypted_secrets where name = 'sindhu_cron_secret')),
    timeout_milliseconds := 60000);
$job$);

-- 3) Nightly in-database copy of the paper-trading tables (copy of rows, never touches the originals). Keeps 7 days.
--    This is a convenience copy inside the same project; the real backup is the encrypted file made on your PC (scripts/pc/db_backup.py).
create schema if not exists sindhu_nightly;
create or replace function sindhu_nightly.run() returns void language plpgsql as $fn$
declare t text; suffix text := to_char(now() at time zone 'utc', 'YYYYMMDD'); old text;
begin
  foreach t in array array['wallets','wallet_state','wallet_positions','wallet_journal','paper_positions','paper_account_state','paper_decision_log']
  loop
    if to_regclass('public.' || t) is not null then
      execute format('drop table if exists sindhu_nightly.%I', t || '_' || suffix);
      execute format('create table sindhu_nightly.%I as select * from public.%I', t || '_' || suffix, t);
    end if;
  end loop;
  for old in select tablename from pg_tables where schemaname = 'sindhu_nightly'
             and right(tablename, 8) ~ '^[0-9]{8}$' and right(tablename, 8) < to_char((now() at time zone 'utc') - interval '7 days', 'YYYYMMDD')
  loop
    execute format('drop table if exists sindhu_nightly.%I', old);
  end loop;
end $fn$;
select cron.schedule('sindhu-nightly-copy', '10 2 * * *', 'select sindhu_nightly.run();');

-- To stop: select cron.unschedule('sindhu-scan-trigger'); select cron.unschedule('sindhu-nightly-copy');
