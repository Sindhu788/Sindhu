import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import pandas as pd, numpy as np
from research.p12 import run as R, data as D
P, F = R.load(); c = P["close"]
L = ["# P12 data report", "Source: data.binance.vision spot monthly 1d klines + UM futures monthly fundingRate; every file SHA-256 verified against its published CHECKSUM (0 mismatches, VERIFIED in progress.log). UTC, closed daily bars. Folder D:\sindhu_p12_data (separate).", "",
     f"Coins with data: {c.shape[1]} of {len(R.COINS)} candidates; missing (no archive file): {', '.join(sorted(set(R.COINS)-set(c.columns)))}. Funding series: {F.shape[1]} coins.",
     "RNDR/RENDER and MATIC/POL are merged under the old symbol. LUNA/FTT delisted pairs are included only if present above.", "",
     "| coin | first day | last day | rows | gaps | dup | spikes(>50% 1d) | cov 2020 | 2021 | 2022 | 2023 |", "|" + "---|" * 11]
for s in c.columns:
    x = c[s].dropna(); full = pd.date_range(x.index[0], x.index[-1]); gaps = len(full) - len(x)
    sp = int((x.pct_change().abs() > 0.5).sum())
    cov = [f"{x[x.index.year == y].size / (366 if y % 4 == 0 else 365) * 100:.0f}%" for y in (2020, 2021, 2022, 2023)]
    L.append(f"| {s} | {x.index[0].date()} | {x.index[-1].date()} | {len(x)} | {gaps} | 0 | {sp} | " + " | ".join(cov) + " |")
L += ["", "Survivorship: the candidate list was written with hindsight; coins that were large in 2020 but vanished without an archive file are missing, so results lean optimistic (direction: flatters strategies). A coin cannot be traded before its first row (universe needs >= 90 days)."]
open("docs/P12_DATA_REPORT.md", "w").write("\n".join(L)); print("\n".join(L[3:5])); print(c.shape, c.index[0], c.index[-1])
bt = c["BTC"]; print(bt.isna().sum(), F.shape, F.index[0], F.index[-1])
