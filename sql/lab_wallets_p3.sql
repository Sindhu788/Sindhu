-- Mobile P3 (2026-11-20): five backtest-bucket LAB wallets (Part A) + owner-control tables (Part B). PAPER ONLY, additive.
-- New tables only; nothing existing is altered (the older multi-wallet tables lab_positions / lab_journal are NOT touched).
-- Every new table: RLS ON (no policy = Data API denied), no anon / authenticated rights. Rollback: sql/lab_wallets_p3_rollback.sql
SET lock_timeout = '5s';
CREATE TABLE IF NOT EXISTS public.lab_wallets (id TEXT PRIMARY KEY, name TEXT, rule TEXT, start_cash REAL, snapshot_id TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS public.lab_wallet_members (wallet_id TEXT, strategy_id TEXT, strategy_name TEXT, config_hash TEXT, win_pct REAL,
    trades INTEGER, net_r REAL, expectancy_r REAL, profit_factor REAL, verdict TEXT, risk_pct REAL, sub_alloc REAL, cash REAL,
    snapshot_id TEXT, PRIMARY KEY (wallet_id, strategy_id));
CREATE TABLE IF NOT EXISTS public.lab_wallet_positions (id TEXT PRIMARY KEY, wallet_id TEXT, strategy_id TEXT, research_position_id TEXT,
    symbol TEXT, timeframe TEXT, side TEXT, entry_price REAL, qty REAL, notional REAL, fee_entry REAL, stop_loss REAL, take_profit REAL,
    risk_usd REAL, opened_at TEXT);
CREATE TABLE IF NOT EXISTS public.lab_trades (id TEXT PRIMARY KEY, wallet_id TEXT, strategy_id TEXT, research_position_id TEXT, symbol TEXT,
    timeframe TEXT, side TEXT, entry_price REAL, exit_price REAL, qty REAL, notional REAL, fee_entry REAL, fee_exit REAL, pnl REAL,
    opened_at TEXT, closed_at TEXT, close_reason TEXT);
CREATE TABLE IF NOT EXISTS public.lab_equity_snapshots (wallet_id TEXT, at TEXT, equity REAL, cash REAL, open_positions INTEGER,
    PRIMARY KEY (wallet_id, at));
CREATE TABLE IF NOT EXISTS public.lab_control_state (k TEXT PRIMARY KEY, v TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS public.mobile_control_tokens (id TEXT PRIMARY KEY, device_id TEXT, token_hash TEXT, created_at TEXT,
    expires_at TEXT, reauth TEXT);
CREATE TABLE IF NOT EXISTS public.mobile_idempotency (key_hash TEXT PRIMARY KEY, device_id TEXT, action TEXT, status INTEGER, body TEXT,
    created_at TEXT);
ALTER TABLE public.lab_wallets ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.lab_wallet_members ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.lab_wallet_positions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.lab_trades ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.lab_equity_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.lab_control_state ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.mobile_control_tokens ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.mobile_idempotency ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.lab_wallets, public.lab_wallet_members, public.lab_wallet_positions, public.lab_trades, public.lab_equity_snapshots,
    public.lab_control_state, public.mobile_control_tokens, public.mobile_idempotency FROM anon, authenticated;
