# MAIN_WALLET coin allowlist (Prompt 1, F4)

Made 2026-11-16 13:00 UTC (18:00 PKT). Config key: `main_wallet_coin_allowlist` in `config/sindhu_v4.json`.

## Rule (liquidity only, never past P&L)
1. Candidates = the coins of the project's fixed daily dataset (`universe_v2`, 20 coins, Binance USDT daily candles in `data_platform`).
2. Rank by **sum of the daily USD quote volume over the last 30 daily candles of the development window (2026-06-08 .. 2026-07-07 UTC)**.
   The sealed lockbox (from 2026-07-08) was NOT read: the ranking is therefore 4 months old; liquidity ranks of large coins change slowly.
3. Keep only coins **listed more than 12 months** before today (first daily candle before 2025-11-16): all 20 qualify.
4. Exclude **meme coins** (DOGE here; PEPE/SHIB/WIF/BONK/FLOKI would be excluded too) and any coin first listed less than 12 months ago.
5. Take the **top 10**.

## Result (30-day USD volume, millions; first candle)
| rank | coin | 30d volume | first candle | result |
|---|---|---|---|---|
| 1 | BTC | 32,250 | 2018-01-01 | **in** |
| 2 | ETH | 14,186 | 2018-01-01 | **in** |
| 3 | SOL | 5,583 | 2020-08-11 | **in** |
| 4 | ZEC | 3,406 | 2019-03-21 | **in** (rank by volume only; ZEC was also a top loser in the research engine: that did NOT influence the list) |
| 5 | XRP | 3,006 | 2018-05-04 | **in** |
| 6 | BNB | 2,145 | 2018-01-01 | **in** |
| 7 | NEAR | 1,343 | 2020-10-14 | **in** |
| 8 | DOGE | 1,290 | 2019-07-05 | excluded (meme) |
| 9 | TRX | 1,038 | 2018-06-11 | **in** |
| 10 | ADA | 821 | 2018-04-17 | **in** |
| 11 | AVAX | 530 | 2020-09-22 | **in** (fills the 10th place after DOGE is removed) |
| 12-20 | AAVE, UNI, LINK, LTC, FET, INJ, FIL, QNT, RNDR | <= 494 | | out |

**Allowlist (10):** BTC/USDT, ETH/USDT, SOL/USDT, ZEC/USDT, XRP/USDT, BNB/USDT, NEAR/USDT, TRX/USDT, ADA/USDT, AVAX/USDT.
Coins the research engine trades but are NOT on it (HYPE, PEPE, UNI, NFT, LIT, ...) are shadow-only for the wallet.

## Limits (honest)
- The candidate pool is the project's 20-coin research universe, not the whole market, so coins such as HYPE or SUI could never qualify here even if their volume is higher; the list can only be as good as that pool. A 12-month listing age and meme status were judged from the first daily candle and common knowledge, not from an exchange listing API.
- OKX (the live exchange) was not reachable from this laptop (connection reset), so the volume is Binance USDT volume from the local dataset. The wallet trades on OKX; the OKX symbols for all 10 coins exist (they are in the engine's 50-symbol shortlist universe: NOT individually re-verified).
- The list is **fixed**; re-ranking is a manual, dated decision (put in OWNER_TODO), never automatic and never based on results.
- Config can only be changed to a **sub-set** of this list (a coin not on it is rejected by `config_v4`).
