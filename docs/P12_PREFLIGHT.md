# P12 preflight
- Disk: D: 49 GB free (VERIFIED, df). Existing data read-only: D:\sindhu_data (1m/daily 2025-11..2026-11 and long daily for 20 coins), D:\sindhu_older_data (1h/4h 2023-11..2025-10), P4 cache.
- Seen ranges: 2023-11..2026-11 = design territory (Prompt 4 lockbox 2026-08..11, Grand2 edge lockbox 2023-11..2025-10 already opened). 2020-01..2023-10 has NOT been accessed by any earlier prompt (checked: older-data fetch and EDGE report cover 2023-11+ only). It is this prompt's lockbox.
- Previous finding: 0 of 42 library strategies passed; E3 daily breakout only passed in the 2023-25 bull.
- Lockbox guard/register reused from research/p4/framework.py (max 2 attempts per strategy id, once per config hash).
- Design data: Binance archive 1d klines are downloaded for the whole 2019-2026 span for consistency (checksum verified); local data used only as a cross-check of BTC.
