-- Rollback of sql/lab_wallets_p3.sql: removes ONLY the eight Mobile P3 tables (their data is research / control state, never MAIN).
-- Run only with the owner's OK (it deletes the LAB wallet history). The app code re-creates empty tables if it is still deployed,
-- so revert the P3 commits first if the feature must be gone.
SET lock_timeout = '5s';
DROP TABLE IF EXISTS public.lab_wallets;
DROP TABLE IF EXISTS public.lab_wallet_members;
DROP TABLE IF EXISTS public.lab_wallet_positions;
DROP TABLE IF EXISTS public.lab_trades;
DROP TABLE IF EXISTS public.lab_equity_snapshots;
DROP TABLE IF EXISTS public.lab_control_state;
DROP TABLE IF EXISTS public.mobile_control_tokens;
DROP TABLE IF EXISTS public.mobile_idempotency;
