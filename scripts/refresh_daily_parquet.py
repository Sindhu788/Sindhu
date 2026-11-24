"""Local daily-candle refresh for overnight research (no database, no secrets, public exchange endpoints only).

    python scripts/refresh_daily_parquet.py [--root D:\\SINDHU_HUB\\05_Market_Data\\daily_fwd] [--check]

What it does (idempotent): for every series (Bitstamp + Coinbase, 7 majors) it adds the CLOSED days after the research seal
(2026-11-04 < day < today UTC) that the local store does not have yet. Existing days are never overwritten, nothing is deleted, running it twice
changes nothing. It writes <root>/<exchange>_<SYM>.csv and, when pyarrow is installed (venv sindhu_venv_data / sindhu_venv_bt), also .parquet.
It never writes to the sealed research_candles_daily table and never touches Supabase. `--check` only reports freshness; exit code 2 = stale.

SEAL WARNING: days after 2026-11-04 are the sealed fresh window (PREREG_NX / PROTOCOL_V2). The default folder `daily_fwd` is separate from the
research data folders on purpose; research code must NOT read it until the owner has registered an unseal (see docs/DAILY_DATA_ROOT_CAUSE.md).
Not run live in MASTER RUN P3 (live fetch UNVERIFIED); the unit tests use fake fetchers.

Freshness rule: newest closed day older than STALE_DAYS (2) days -> STALE (same rule as paper_trading/ggm_daily_fwd.py)."""
import argparse
import csv
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CUTOFF_DAY = "2026-11-04"
MAJORS = ("BTC", "ETH", "XRP", "LTC", "BCH", "ADA", "SOL")
STALE_DAYS = 2
DEFAULT_ROOT = Path(r"D:\SINDHU_HUB\05_Market_Data\daily_fwd")
COLS = ["day", "open", "high", "low", "close", "volume", "fetched_at"]


def today_utc(now=None):
    return (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d")


def read_series(path):
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as f:
        return {r["day"]: r for r in csv.DictReader(f)}


def write_series(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for d in sorted(rows):
            w.writerow({c: rows[d][c] for c in COLS})
    tmp.replace(path)                                              # atomic: a power cut never leaves half a file
    try:
        import pandas as pd
        pd.read_csv(path).to_parquet(path.with_suffix(".parquet"), index=False)
    except Exception:                                              # noqa: BLE001  (no pyarrow in this venv: csv is enough)
        pass


def refresh_series(path, fetched, today, now_iso):
    """Merge `fetched` {day: (o,h,l,c,v)} into the local file. Returns the number of NEW days. Existing days are kept as they are."""
    have = read_series(path)
    added = 0
    for day, (o, h, lo, c, v) in sorted(fetched.items()):
        if not (CUTOFF_DAY < day < today) or day in have:
            continue
        have[day] = {"day": day, "open": o, "high": h, "low": lo, "close": c, "volume": v, "fetched_at": now_iso}
        added += 1
    if added:
        write_series(path, have)
    return added


def freshness(root, today):
    newest = None
    for p in Path(root).glob("*.csv"):
        d = sorted(read_series(p))
        if d:
            newest = max(newest or d[-1], d[-1])
    if not newest:
        return {"newest": None, "age_days": None, "stale": True}
    age = (datetime.strptime(today, "%Y-%m-%d") - datetime.strptime(newest, "%Y-%m-%d")).days
    return {"newest": newest, "age_days": age, "stale": age > STALE_DAYS}


def run(root=DEFAULT_ROOT, fetchers=None, majors=MAJORS, now=None):
    root = Path(root)
    today = today_utc(now)
    now_iso = (now or datetime.now(timezone.utc)).isoformat()
    if fetchers is None:
        from paper_trading import ggm_daily_fwd as F
        fetchers = {"bitstamp": F.fetch_bitstamp, "coinbase": F.fetch_coinbase}
    start = (datetime.strptime(CUTOFF_DAY, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    end = (datetime.strptime(today, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    report = {"today": today, "added": {}, "errors": {}}
    for ex, fn in fetchers.items():
        for sym in majors:
            key = f"{ex}:{sym}"
            try:
                report["added"][key] = refresh_series(root / f"{ex}_{sym}.csv", fn(sym, start, end), today, now_iso)
            except Exception as e:                                  # noqa: BLE001  (one failing series never stops the others)
                report["errors"][key] = type(e).__name__
    report["freshness"] = freshness(root, today)
    return report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--check", action="store_true", help="only report freshness")
    a = ap.parse_args(argv)
    if a.check:
        fr = freshness(a.root, today_utc())
        print(fr)
        return 2 if fr["stale"] else 0
    rep = run(a.root)
    print(f"added days: {sum(rep['added'].values())} | series errors: {len(rep['errors'])} | newest: {rep['freshness']['newest']} | stale: {rep['freshness']['stale']}")
    for k, v in rep["errors"].items():
        print("  error", k, v)
    return 2 if rep["freshness"]["stale"] else 0


if __name__ == "__main__":
    sys.exit(main())
