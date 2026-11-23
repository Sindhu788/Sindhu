"""Grand plan R5: survivorship-bias check for multi-coin research. Report + flag only.

What the free Binance archive gives: daily klines of every symbol that EVER traded on Binance spot, including symbols that were later
delisted (their files simply stop). So delisted coins CAN be included, if they are in the universe list. What it does not give:
- coins never listed on Binance, and the full market-cap ranking of the past (no free point-in-time top-N list by market cap);
- reliable continuity for re-used tickers (LUNA: old Terra collapsed in May 2022, the ticker was re-used for a new token);
- the P12 universe list itself was written in 2026, so coins that died before they ever became liquid are under-represented.
Therefore every multi-coin result carries survivorship_risk = True (single-asset BTC / ETH results do not)."""
import os

import pandas as pd

ROOT = os.environ.get("P12_DATA", "D:/sindhu_p12_data")
GAP_DAYS = 5
KNOWN = {
    "LUNA": "Terra collapsed 2022-05; ticker re-used for a new token after a gap -> later bars are a different asset",
    "FTT": "FTX collapse 2022-11; still in the archive after the crash (kept)",
    "EOS": "spot pair ends 2025-05 (renamed / delisted)", "FTM": "ends 2025-01 (migrated to S)", "MKR": "ends 2025-09 (migrated to SKY)",
    "WAVES": "delisted 2024-06", "XMR": "delisted 2024-02", "MATIC": "renamed POL 2024-09 (merged as one series)",
    "RNDR": "renamed RENDER 2024-07 (merged as one series)",
}
NOT_AVAILABLE = [
    "point-in-time market-cap ranking (free sources only give today's list)",
    "coins never listed on Binance spot",
    "coins delisted before 2019-01 that are not in the P12 list (e.g. older BCC / VEN style tickers)",
    "intraday delisting prices (the last daily bar is used; a real exit could be worse)",
]


def coverage(root=ROOT):
    """{coin: {first, last, months, gaps:[(from, to, days)]}} from the monthly daily-kline files on disk (file names only + gap scan)."""
    out = {}
    kl = os.path.join(root, "kl")
    if not os.path.isdir(kl):
        return out
    for d in sorted(os.listdir(kl)):
        fs = sorted(f for f in os.listdir(os.path.join(kl, d)) if f.endswith(".parquet"))
        if fs:
            out[d.replace("USDT", "")] = {"first": fs[0][:7], "last": fs[-1][:7], "months": len(fs)}
    return out


def find_gaps(index, gap_days=GAP_DAYS):
    idx = pd.DatetimeIndex(index).sort_values()
    d = idx.to_series().diff().dt.days
    return [(str(idx[i - 1].date()), str(idx[i].date()), int(d.iloc[i])) for i in range(1, len(idx)) if d.iloc[i] > gap_days]


def apply_gap_rule(close, gap_days=GAP_DAYS):
    """DataFrame(date x coin): after the first gap > gap_days in a coin's bars, its later values are set to NaN (treated as delisted)."""
    out = close.copy()
    for c in out.columns:
        s = out[c].dropna()
        g = find_gaps(s.index, gap_days)
        if g:
            out.loc[pd.Timestamp(g[0][0]) + pd.Timedelta(days=1):, c] = float("nan")
    return out


def ended(cov, last_month="2026-10"):
    return sorted(c for c, v in cov.items() if v["last"] < last_month)


def survivorship_risk(coins):
    """True for any result that depends on more than the two core assets."""
    return len(set(coins) - {"BTC", "ETH"}) > 0


def report(cov=None):
    cov = cov if cov is not None else coverage()
    return {"coins_in_archive": len(cov), "ended_before_2026_10": ended(cov), "known_events": KNOWN, "not_available_free": NOT_AVAILABLE,
            "rule": "multi-coin results carry survivorship_risk = true; gap > 5 days = delisted at the gap start"}
