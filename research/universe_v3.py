"""Master plan V3 ST0 step 3: universes for ST1-ST10 from the stored dataset, DEVELOPMENT WINDOW ONLY (docs/LOCKBOX.md).

Ranking = average daily dollar volume (close x volume of daily candles) from 2025-11-01 to 2026-07-08 UTC. Eligibility = complete data
from 2025-11-01 (the plan's ">= 365 days of history" rule cannot be met with 12 months stored; recorded in LOCKBOX.md). Stablecoins and
leveraged tokens are excluded (none are in the 50-coin dataset). The lockbox guard is called before any load.
Per-strategy universes (plan section 9 + DECISIONS.md #6): ST1/ST6 BTC+ETH; ST2 all eligible; ST3/ST4/ST5 top 20; ST7 top 10;
ST8 BTC, ETH, SOL, BNB, XRP; ST9 all eligible except BTC (BTC is loaded as the reference); ST10 top 15."""
import json
import os

from data_platform import lockbox_v3

DEV_START_MS = lockbox_v3.DEV_START_MS
DEV_END_MS = lockbox_v3.LOCKBOX_START_MS
EXCLUDE_SUFFIXES = ("UPUSDT", "DOWNUSDT", "BULLUSDT", "BEARUSDT")
STABLES = {"USDCUSDT", "FDUSDUSDT", "TUSDUSDT", "BUSDUSDT", "DAIUSDT", "USDPUSDT", "EURUSDT"}
_loader = None


def loader():
    global _loader
    if _loader is None:
        from data_platform.loader import CandleLoader
        _loader = CandleLoader(exchange="binance")
    return _loader


def load(symbol, tf, start_ms=DEV_START_MS, end_ms=DEV_END_MS):
    lockbox_v3.check_window(start_ms, end_ms)                    # raises if a development run would touch the lockbox
    return loader().load(symbol, tf, start=start_ms, end=end_ms, who="master-plan-v3")


def all_symbols(dataset_root="D:/sindhu_data"):
    m = json.load(open(os.path.join(dataset_root, "manifest", "manifest.json"), encoding="utf-8"))
    syms = sorted({k.split("/")[0] for k in m})
    return [s for s in syms if s not in STABLES and not s.endswith(EXCLUDE_SUFFIXES)]


def ranked(dataset_root="D:/sindhu_data"):
    """[(symbol, avg daily dollar volume)] high to low, eligible symbols only."""
    out = []
    for s in all_symbols(dataset_root):
        d = load(s, "1d")
        if d.empty or d.index[0].value // 1_000_000 > DEV_START_MS:
            continue
        out.append((s, float((d["close"] * d["volume"]).mean())))
    return sorted(out, key=lambda x: -x[1])


def universe(spec_id, ranking=None):
    ranking = ranking if ranking is not None else ranked()
    top = [s for s, _ in ranking]
    return {"ST01": ["BTCUSDT", "ETHUSDT"], "ST02": top, "ST03": top[:20], "ST04": top[:20], "ST05": top[:20],
            "ST06": ["BTCUSDT", "ETHUSDT"], "ST07": top[:10], "ST08": ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"],
            "ST09": [s for s in top if s != "BTCUSDT"], "ST10": top[:15]}[spec_id]
