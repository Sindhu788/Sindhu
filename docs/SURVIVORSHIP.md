# Survivorship-bias check (Grand plan R5)

Module `research/survivorship.py`. Report + flag only.

## What the free data has
- Binance public archive daily klines on disk: 77 coins, including coins whose trading later stopped: EOS, FTM, MATIC, MKR, RNDR, WAVES, XMR.
- Known events handled:
  - LUNA: Terra collapsed 2022-05; ticker re-used for a new token after a gap -> later bars are a different asset
  - FTT: FTX collapse 2022-11; still in the archive after the crash (kept)
  - EOS: spot pair ends 2025-05 (renamed / delisted)
  - FTM: ends 2025-01 (migrated to S)
  - MKR: ends 2025-09 (migrated to SKY)
  - WAVES: delisted 2024-06
  - XMR: delisted 2024-02
  - MATIC: renamed POL 2024-09 (merged as one series)
  - RNDR: renamed RENDER 2024-07 (merged as one series)
- Gap rule: a gap of more than 5 days in a coin's daily bars = delisted at the gap start; later bars are ignored (re-used tickers).

## What is missing (cannot be fixed with free data)
- point-in-time market-cap ranking (free sources only give today's list)
- coins never listed on Binance spot
- coins delisted before 2019-01 that are not in the P12 list (e.g. older BCC / VEN style tickers)
- intraday delisting prices (the last daily bar is used; a real exit could be worse)

## Rule
Every multi-coin result carries `survivorship_risk = true` in the experiments ledger (all 42 g1 strategies and S43). Single-asset BTC / ETH results (S44, S-A-vt) do not. A multi-coin PASS would need a survivorship-free universe before it could be trusted.

