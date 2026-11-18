"""P12 data loading: daily panels from the downloaded archive (UTC, closed bars)."""
import glob, os
import numpy as np, pandas as pd

ROOT = os.environ.get("P12_DATA", "D:/sindhu_p12_data")
STABLE = {"USDC", "BUSD", "TUSD", "USDP", "FDUSD", "DAI", "UST", "USDT"}
MERGE = {"MATIC": ["POL"], "RNDR": ["RENDER"]}  # old symbol continues under new one


def _ts(s):
    s = s.astype("int64")
    return np.where(s > 10**14, s // 1000, s)  # 2025+ spot files may use microseconds


def load_coin(sym):
    fs = sorted(glob.glob(f"{ROOT}/kl/{sym}USDT/*.parquet"))
    if not fs:
        return None
    df = pd.concat([pd.read_parquet(f) for f in fs])
    df["t"] = pd.to_datetime(_ts(df["open_time"]), unit="ms")
    df = df.drop_duplicates("t").sort_values("t").set_index("t")
    return df[["open", "high", "low", "close", "quote_volume"]].astype(float)


def panel(coins):
    """dict field -> DataFrame(date x coin). Renamed symbols are merged (old first, new fills later days)."""
    cols = {}
    for c in coins:
        d = load_coin(c)
        for alt in MERGE.get(c, []):
            e = load_coin(alt)
            if e is not None:
                d = e if d is None else d.combine_first(e)
        if d is not None and len(d) > 0:
            cols[c] = d
    return {k: pd.DataFrame({c: v[k] for c, v in cols.items()}) for k in ["open", "high", "low", "close", "quote_volume"]}


def funding_daily(sym):
    """Sum of the funding prints per UTC day (fraction per day)."""
    fs = sorted(glob.glob(f"{ROOT}/fr/{sym}USDT/*.parquet"))
    if not fs:
        return None
    df = pd.concat([pd.read_parquet(f) for f in fs])
    df["t"] = pd.to_datetime(_ts(df["calc_time"]), unit="ms")
    return df.drop_duplicates("t").set_index("t").sort_index()["last_funding_rate"].astype(float).resample("1D").sum(min_count=1)
