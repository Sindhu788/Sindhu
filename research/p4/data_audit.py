"""Prompt 4 Part 0.2: READ-ONLY audit of the local 1m history (D:/sindhu_data/candles/binance). Writes only to its own output path."""
import glob, json, os, sys
import numpy as np, pandas as pd
ROOT = "D:/sindhu_data/candles/binance"
def load(sym):
    fs = sorted(glob.glob(f"{ROOT}/{sym}/1m/*.parquet")) + sorted(glob.glob(f"{ROOT}/{sym}/1m_daily/*.parquet"))
    dfs = [pd.read_parquet(f) for f in fs]
    return pd.concat(dfs, ignore_index=True), len(fs)
def main(out):
    rep, cols = {}, None
    for sym in sorted(os.listdir(ROOT)):
        df, nf = load(sym)
        cols = cols or list(df.columns)
        ts = df.columns[0] if "open_time" not in df.columns else "open_time"
        t = df[ts]
        if np.issubdtype(t.dtype, np.datetime64):
            tz = str(getattr(t.dt, "tz", None)); ms = (t.astype("datetime64[ms]").astype("int64")).to_numpy()
        else:
            tz = "epoch"; ms = t.to_numpy().astype("int64"); ms = ms if ms.max() > 1e12 else ms * 1000
        n = len(ms); dup = int(n - len(np.unique(ms))); u = np.unique(ms)
        d = np.diff(u); gaps = int(((d > 60000)).sum()); missing = int(((d[d > 60000] // 60000) - 1).sum())
        c = df["close"].to_numpy(float); r = np.abs(np.diff(np.log(c[c > 0])))
        rep[sym] = {"files": nf, "rows": n, "first_utc": str(pd.to_datetime(u[0], unit="ms")), "last_utc": str(pd.to_datetime(u[-1], unit="ms")),
                    "duplicates": dup, "gap_count": gaps, "missing_minutes": missing, "spikes_gt_20pct_1m": int((r > .2).sum()),
                    "max_1m_move_pct": round(float(r.max()) * 100, 2) if len(r) else None, "tz": tz,
                    "bad_ohlc": int(((df["high"] < df[["open", "close", "low"]].max(axis=1)) | (df["low"] > df[["open", "close", "high"]].min(axis=1))).sum())}
        print(sym, rep[sym]["rows"], rep[sym]["first_utc"], rep[sym]["last_utc"], "dup", dup, "gaps", gaps, "miss", missing, flush=True)
    json.dump({"columns": cols, "coins": rep}, open(out, "w"), indent=1)
if __name__ == "__main__":
    main(sys.argv[1])
