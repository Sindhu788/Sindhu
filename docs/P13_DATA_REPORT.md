# P13 data report
Source: data.binance.vision spot monthly 1d klines 2017-08..2019-12 (folder D:\sindhu_p13_data), every file SHA-256 checked against its published CHECKSUM: 0 mismatches (VERIFIED in progress.log), 237 files ok, 82 not found (months before a coin was listed). UTC closed daily bars; 2020+ comes from the P12 folder (same checksum rule).

| coin | first day | rows 2017-08..2019-12 | gaps | spikes (>50% 1d move) |
|---|---|---|---|---|
| BTC | 2017-08-17 | 867 | 0 | 0 |
| ETH | 2017-08-17 | 867 | 0 | 0 |
| BNB | 2017-11-06 | 786 | 0 | 2 |
| XRP | 2018-05-04 | 607 | 0 | 0 |
| LTC | 2017-12-13 | 749 | 0 | 0 |
| ADA | 2018-04-17 | 624 | 0 | 0 |
| EOS | 2018-05-28 | 583 | 0 | 0 |
| TRX | 2018-06-11 | 569 | 0 | 0 |
| BCH | 2019-11-28 | 34 | 0 | 0 |
| XLM | 2018-05-31 | 580 | 0 | 0 |
| NEO | 2017-11-20 | 772 | 0 | 0 |

BTC close 2017-12-17 peak 18860 -> 2018-12-15 3212 (-83%), computed from the raw files (VERIFIED). Window used for the lockbox starts 2018-03-06 (first day with SMA200 for BTC and ETH): BTC buy-and-hold over that window is in P13_RESULTS.md and was re-computed independently from raw monthly files (match within 0.1 pp).
Duplicates: 0 (dropped by timestamp). Survivorship: only coins that still have archive files appear; extra coins are used only in the flagged top-5 universe variant.