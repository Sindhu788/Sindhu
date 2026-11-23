# Research data quality (GGM R3)

Daily candles from Bitstamp and Coinbase (USD pairs), cut off at 2026-11-04 (sealed fresh data starts 2026-11-05).
Stored locally in D:\sindhu_research_data\daily and in the research table research_candles_daily (RLS ON).

| series | first | last | days | missing days | non-positive | big moves (>50 %/day) | after cut-off |
|---|---|---|---|---|---|---|---|
| bitstamp:BTC | 2011-08-18 | 2026-11-04 | 5558 | 0 | 0 | 1 | 0 |
| coinbase:BTC | 2015-07-20 | 2026-11-04 | 4126 | 0 | 0 | 0 | 0 |
| bitstamp:ETH | 2017-08-16 | 2026-11-04 | 3368 | 0 | 0 | 0 | 0 |
| coinbase:ETH | 2016-05-18 | 2026-11-04 | 3821 | 2 | 0 | 0 | 0 |
| bitstamp:XRP | 2016-12-16 | 2026-11-04 | 3611 | 0 | 0 | 8 | 0 |
| coinbase:XRP | 2019-02-26 | 2026-11-04 | 1905 | 904 | 0 | 1 | 0 |
| bitstamp:LTC | 2017-06-16 | 2026-11-04 | 3429 | 0 | 0 | 1 | 0 |
| coinbase:LTC | 2016-08-17 | 2026-11-04 | 3731 | 1 | 0 | 2 | 0 |
| bitstamp:BCH | 2017-12-04 | 2026-11-04 | 3258 | 0 | 0 | 3 | 0 |
| coinbase:BCH | 2017-12-20 | 2026-11-04 | 3238 | 4 | 0 | 3 | 0 |
| bitstamp:ADA | 2021-11-17 | 2026-11-04 | 1814 | 0 | 0 | 1 | 0 |
| coinbase:ADA | 2021-03-18 | 2026-11-04 | 2058 | 0 | 0 | 1 | 0 |
| bitstamp:SOL | 2022-08-18 | 2026-11-04 | 1540 | 0 | 0 | 0 | 0 |
| coinbase:SOL | 2021-06-17 | 2026-11-04 | 1967 | 0 | 0 | 0 | 0 |

## Cross-exchange check (same day close differs by more than 3 %)

| coin | common days | disagree days | share |
|---|---|---|---|
| BTC | 4126 | 14 | 0.339 % |
| ETH | 3368 | 9 | 0.267 % |
| XRP | 1905 | 1 | 0.052 % |
| LTC | 3429 | 17 | 0.496 % |
| BCH | 3238 | 8 | 0.247 % |
| ADA | 1814 | 4 | 0.221 % |
| SOL | 1540 | 6 | 0.39 % |

Rule: a research run must drop (or flag) days where the two sources disagree, and must stop at the cut-off day.
