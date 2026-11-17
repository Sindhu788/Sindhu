"""D1: download OLDER public Binance spot klines (1h, 4h) 2023-11..2025-10.

Resumable, low priority, UTC, own folder (never touches other jobs' data).
Usage: python scripts/download_older_klines.py [--out D:/sindhu_older_data]
Source: https://data.binance.vision (public archives, no key needed).
"""
import argparse, io, json, time, zipfile, urllib.request, urllib.error
from pathlib import Path
import numpy as np
import pyarrow as pa, pyarrow.parquet as pq

BASE = "https://data.binance.vision/data/spot/monthly/klines"
UNIVERSE = "D:/sindhu_g1_run/dataroot/universe/universe_2026-11-04_v2.json"
TFS = ["1h", "4h"]
STEP = {"1h": 3600_000, "4h": 4 * 3600_000}


def months(a="2023-11", b="2025-10"):
    y, m = map(int, a.split("-")); yb, mb = map(int, b.split("-"))
    while (y, m) <= (yb, mb):
        yield f"{y:04d}-{m:02d}"
        m += 1
        if m == 13:
            y, m = y + 1, 1


def fetch(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    return "ERR"


def parse(blob):
    z = zipfile.ZipFile(io.BytesIO(blob))
    raw = z.read(z.namelist()[0]).decode().strip().splitlines()
    rows = [r.split(",") for r in raw if r and r[0].isdigit()]
    a = np.array([[float(x) for x in r[:6]] for r in rows], dtype="float64")
    ts = a[:, 0]
    ts = np.where(ts > 1e14, ts / 1000, ts)  # microseconds (2025+) -> ms
    a[:, 0] = ts
    return a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="D:/sindhu_older_data")
    ap.add_argument("--from", dest="a", default="2023-11")
    ap.add_argument("--to", dest="b", default="2025-10")
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    syms = json.load(open(UNIVERSE))["symbols"]
    log = out / "progress.log"
    summary = {}
    for s in syms:
        for tf in TFS:
            f = out / "candles" / s / f"{tf}.parquet"
            if f.exists():
                continue  # resumable: finished files are never redone
            parts, missing = [], []
            for mo in months(args.a, args.b):
                blob = fetch(f"{BASE}/{s}/{tf}/{s}-{tf}-{mo}.zip")
                if blob is None:
                    missing.append(mo); continue
                if blob == "ERR":
                    missing.append(mo + "?"); continue
                parts.append(parse(blob))
            if not parts:
                summary[f"{s}|{tf}"] = {"rows": 0, "missing": missing}
                with open(log, "a") as lf:
                    lf.write(f"{s} {tf} NO DATA missing={len(missing)}\n")
                continue
            a = np.concatenate(parts)
            a = a[np.argsort(a[:, 0])]
            dup = int(len(a) - len(np.unique(a[:, 0])))
            _, idx = np.unique(a[:, 0], return_index=True); a = a[idx]
            gaps = int((np.diff(a[:, 0]) > STEP[tf]).sum())
            spikes = int((np.abs(np.diff(np.log(a[:, 4] + 1e-12))) > 0.4).sum())
            f.parent.mkdir(parents=True, exist_ok=True)
            tbl = pa.table({k: a[:, i] for i, k in enumerate(["open_time_ms", "open", "high", "low", "close", "volume"])})
            pq.write_table(tbl, str(f) + ".tmp"); Path(str(f) + ".tmp").replace(f)
            info = {"rows": int(len(a)), "first": int(a[0, 0]), "last": int(a[-1, 0]), "dups_removed": dup,
                    "gaps": gaps, "spikes": spikes, "missing_months": missing,
                    "less_history": bool(missing)}
            (f.parent / f"{tf}.quality.json").write_text(json.dumps(info))
            with open(log, "a") as lf:
                lf.write(f"{s} {tf} rows={info['rows']} gaps={gaps} spikes={spikes} missing={len(missing)}\n")
            time.sleep(0.05)
    (out / "SOURCE.md").write_text(
        "Source: data.binance.vision spot monthly klines (public). 1h and 4h, UTC open_time_ms.\n"
        f"Range: {args.a}..{args.b}. Universe: 50 coins of universe_2026-11-04_v2 (survivorship caveat).\n"
        "Coins with missing months are flagged less_history in <tf>.quality.json, never hidden.\n")
    print("DONE")


if __name__ == "__main__":
    main()
