-- P7: research wallets (new epoch per research wallet) + Lab "bina fee" tables. PAPER only.
-- NOT applied by this repo and NOT for production. Apply only to a LOCAL/DEV COPY with scripts/p7_apply_dev.py (see docs/P7_RESEARCH_WALLETS.md).
-- Nothing is deleted: the old rows of a research wallet are re-labelled to <wallet_id>#E<epoch> (same idea as MAIN's "#E1" archive) and counted in wallet_epoch_log.
-- MAIN_WALLET (wtype 'MAIN') is never selected by any statement of the epoch step (the script refuses it).

CREATE TABLE IF NOT EXISTS wallet_epoch_log (
    id TEXT PRIMARY KEY, wallet_id TEXT, epoch INTEGER, archived_wallet_id TEXT, archived_at TEXT,
    positions_archived INTEGER, journal_archived INTEGER, start_balance REAL, note TEXT);

CREATE TABLE IF NOT EXISTS lab_nofee_trades (
    id TEXT PRIMARY KEY, book TEXT, strategy_id TEXT, symbol TEXT, side TEXT, entry REAL, stop REAL, target REAL, qty REAL, notional REAL, risk REAL,
    opened_at TEXT, exit REAL, closed_at TEXT, close_reason TEXT, pnl REAL, pnl_with_fee REAL, fee REAL);

CREATE TABLE IF NOT EXISTS lab_nofee_journal (
    id TEXT PRIMARY KEY, created_at TEXT, book TEXT, event TEXT, code TEXT, strategy_id TEXT, symbol TEXT, reason TEXT);

CREATE TABLE IF NOT EXISTS lab_nofee_tiers (
    day TEXT, strategy_id TEXT, tier TEXT, win_rate REAL, n INTEGER, PRIMARY KEY (day, strategy_id));

CREATE TABLE IF NOT EXISTS lab_nofee_settings (k TEXT PRIMARY KEY, v TEXT);
