-- Mobile P3 fix (20 Nov 2026): the first live migration used REAL (4-byte float in Postgres) for LAB money columns; 9 x 11.11 showed
-- as 99.9999. Widen to DOUBLE PRECISION (no data loss) and reset the untouched allocations to an exact equal split (no LAB position
-- or trade existed yet: checked before running). Only the new P3 lab_wallet* tables are touched.
SET lock_timeout = '5s';
DO $$ DECLARE c record; BEGIN
  FOR c IN SELECT table_name, column_name FROM information_schema.columns WHERE table_schema = 'public' AND data_type = 'real'
           AND table_name IN ('lab_wallets', 'lab_wallet_members', 'lab_wallet_positions', 'lab_trades', 'lab_equity_snapshots') LOOP
    EXECUTE format('ALTER TABLE public.%I ALTER COLUMN %I TYPE DOUBLE PRECISION', c.table_name, c.column_name);
  END LOOP;
END $$;
WITH m AS (SELECT wallet_id, strategy_id, count(*) OVER (PARTITION BY wallet_id) n,
                  row_number() OVER (PARTITION BY wallet_id ORDER BY win_pct DESC, strategy_id) rn FROM public.lab_wallet_members)
UPDATE public.lab_wallet_members x SET sub_alloc = CASE WHEN m.rn < m.n THEN 100.0 / m.n ELSE 100.0 - (100.0 / m.n) * (m.n - 1) END,
                                    cash = CASE WHEN m.rn < m.n THEN 100.0 / m.n ELSE 100.0 - (100.0 / m.n) * (m.n - 1) END
FROM m WHERE x.wallet_id = m.wallet_id AND x.strategy_id = m.strategy_id
  AND NOT EXISTS (SELECT 1 FROM public.lab_wallet_positions) AND NOT EXISTS (SELECT 1 FROM public.lab_trades);
UPDATE public.lab_equity_snapshots SET equity = 100.0, cash = 100.0 WHERE open_positions = 0 AND equity BETWEEN 99.99 AND 100.01
  AND NOT EXISTS (SELECT 1 FROM public.lab_trades);
