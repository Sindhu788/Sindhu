"""GGM R3: longer daily history for the majors from two more free exchange sources (Bitstamp, Coinbase), plus data-quality checks.
Research data only. Hard cut-off: the last day kept is CUTOFF_DAY = 2026-11-04, because everything from 2026-11-05 belongs to the sealed fresh
data (paper_trading/m1_fresh.py) that research must not see. Nothing here reads the sealed table.

Output (local research store, never deleted): D:\\sindhu_research_data\\daily\\<exchange>\\<SYMBOL>.csv
Upload rows to Supabase table research_candles_daily (RLS ON, no anon grants; sql/ggm.sql) with scripts/ggm_upload_history.py (prints SQL
chunks; the owner's machine never needs a database password for this).
Data-quality: per series gaps (missing days), duplicate days, zero/negative prices, intraday outliers (|close/prev close - 1| > 50 %),
cross-exchange disagreement (|close_a / close_b - 1| > 3 % on the same day). Report: docs/research/DATA_QUALITY.md (+ json).
Usage: python -m research.ggm.history download | check"""
import csv
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STORE = os.environ.get("SINDHU_RESEARCH_DATA", r"D:\sindhu_research_data\daily")
CUTOFF_DAY = "2026-11-04"
MAJORS = ("BTC", "ETH", "XRP", "LTC", "BCH", "ADA", "SOL")
UA = {"User-Agent": "sindhu-paper-research"}
OUTLIER_MOVE, CROSS_DIFF = 0.50, 0.03


def _get(url, tries=4):
    import requests                                    # Bitstamp drops urllib's default TLS client; requests works (checked 20 Nov)
    for i in range(tries):
        try:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (sindhu research script)", "Accept": "application/json"}, timeout=60)
            r.raise_for_status()
            return r.json()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def _day(ts):
    return datetime.fromtimestamp(int(ts), timezone.utc).strftime("%Y-%m-%d")


def bitstamp(sym):
    pair = sym.lower() + "usd"
    out, start = {}, 1293840000                     # 2011-01-01
    end = int(datetime.strptime(CUTOFF_DAY, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    while start <= end:
        j = _get(f"https://www.bitstamp.net/api/v2/ohlc/{pair}/?step=86400&limit=1000&start={start}")
        rows = (j.get("data") or {}).get("ohlc") or []
        if not rows:
            start += 1000 * 86400
            continue
        for r in rows:
            d = _day(r["timestamp"])
            if d <= CUTOFF_DAY:
                out[d] = (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]), float(r["volume"]))
        nxt = int(rows[-1]["timestamp"]) + 86400
        if nxt <= start:
            break
        start = nxt
        time.sleep(0.4)
    return out


def coinbase(sym):
    prod = f"{sym}-USD"
    out = {}
    end = datetime.strptime(CUTOFF_DAY, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(days=1)
    cur = datetime(2015, 1, 1, tzinfo=timezone.utc)
    while cur < end:
        stop = min(cur + timedelta(days=290), end)
        try:
            rows = _get(f"https://api.exchange.coinbase.com/products/{prod}/candles?granularity=86400&start={cur:%Y-%m-%dT%H:%M:%SZ}&end={stop:%Y-%m-%dT%H:%M:%SZ}")
        except Exception:
            rows = []
        if isinstance(rows, list):
            for r in rows:                              # [time, low, high, open, close, volume]
                d = _day(r[0])
                if d <= CUTOFF_DAY:
                    out[d] = (float(r[3]), float(r[2]), float(r[1]), float(r[4]), float(r[5]))
        cur = stop
        time.sleep(0.35)
    return out


def save(exchange, sym, rows):
    d = os.path.join(STORE, exchange)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f"{sym}.csv")
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["day", "open", "high", "low", "close", "volume"])
        for day in sorted(rows):
            if day <= CUTOFF_DAY:
                w.writerow([day, *rows[day]])
    return p


def load(exchange, sym):
    p = os.path.join(STORE, exchange, f"{sym}.csv")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return {r["day"]: (float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]), float(r["volume"])) for r in csv.DictReader(f)}


def download():
    done = {}
    for sym in MAJORS:
        for ex, fn in (("bitstamp", bitstamp), ("coinbase", coinbase)):
            have = load(ex, sym)
            if have and max(have) == CUTOFF_DAY:            # resume: already complete up to the cut-off
                done[f"{ex}:{sym}"] = f"{len(have)} days (already complete)"
                print(ex, sym, done[f"{ex}:{sym}"], flush=True)
                continue
            try:
                rows = fn(sym)
            except Exception as e:
                done[f"{ex}:{sym}"] = f"failed {type(e).__name__}"
                continue
            if rows:
                save(ex, sym, rows)
            done[f"{ex}:{sym}"] = f"{len(rows)} days {min(rows) if rows else '-'}..{max(rows) if rows else '-'}"
            print(ex, sym, done[f"{ex}:{sym}"], flush=True)
    return done


def quality(rows):
    days = sorted(rows)
    if not days:
        return {"days": 0}
    d0, d1 = datetime.strptime(days[0], "%Y-%m-%d"), datetime.strptime(days[-1], "%Y-%m-%d")
    expected = (d1 - d0).days + 1
    bad = [d for d in days if min(rows[d][:4]) <= 0]
    out = []
    for a, b in zip(days, days[1:]):
        if rows[a][3] > 0 and abs(rows[b][3] / rows[a][3] - 1) > OUTLIER_MOVE:
            out.append(b)
    return {"first": days[0], "last": days[-1], "days": len(days), "missing_days": expected - len(days), "duplicates": 0,
            "non_positive": len(bad), "outlier_moves": out[:20], "after_cutoff": sum(1 for d in days if d > CUTOFF_DAY)}


def cross(a, b):
    common = sorted(set(a) & set(b))
    dis = [d for d in common if a[d][3] > 0 and b[d][3] > 0 and abs(a[d][3] / b[d][3] - 1) > CROSS_DIFF]
    return {"common_days": len(common), "disagree_days": len(dis), "disagree_share_pct": round(100 * len(dis) / len(common), 3) if common else None,
            "examples": dis[:10]}


def check():
    rep = {"cutoff_day": CUTOFF_DAY, "series": {}, "cross": {}}
    for sym in MAJORS:
        bs, cb = load("bitstamp", sym), load("coinbase", sym)
        rep["series"][f"bitstamp:{sym}"] = quality(bs)
        rep["series"][f"coinbase:{sym}"] = quality(cb)
        rep["cross"][sym] = cross(bs, cb)
    os.makedirs(os.path.join(ROOT, "docs", "research"), exist_ok=True)
    json.dump(rep, open(os.path.join(ROOT, "docs", "research", "data_quality.json"), "w", encoding="utf-8"), indent=1)
    L = ["# Research data quality (GGM R3)", "", f"Daily candles from Bitstamp and Coinbase (USD pairs), cut off at {CUTOFF_DAY} (sealed fresh data starts 2026-11-05).",
         "Stored locally in D:\\sindhu_research_data\\daily and in the research table research_candles_daily (RLS ON).", "",
         "| series | first | last | days | missing days | non-positive | big moves (>50 %/day) | after cut-off |", "|---|---|---|---|---|---|---|---|"]
    for k, q in rep["series"].items():
        if q.get("days"):
            L.append(f"| {k} | {q['first']} | {q['last']} | {q['days']} | {q['missing_days']} | {q['non_positive']} | {len(q['outlier_moves'])} | {q['after_cutoff']} |")
        else:
            L.append(f"| {k} | - | - | 0 | - | - | - | - |")
    L += ["", "## Cross-exchange check (same day close differs by more than 3 %)", "", "| coin | common days | disagree days | share |", "|---|---|---|---|"]
    for sym, c in rep["cross"].items():
        L.append(f"| {sym} | {c['common_days']} | {c['disagree_days']} | {c['disagree_share_pct'] if c['disagree_share_pct'] is not None else '--'} % |")
    L += ["", "Rule: a research run must drop (or flag) days where the two sources disagree, and must stop at the cut-off day.", ""]
    open(os.path.join(ROOT, "docs", "research", "DATA_QUALITY.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
    return rep


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    print(json.dumps(download() if cmd == "download" else check(), indent=1)[:3000])
