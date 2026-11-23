"""Read the Soak V3 log and print sample count, span, gaps > 15 min, p50/p95 latency, failures.
Usage: python tools/soak_report.py [path-to-csv]"""
import csv, sys
from datetime import datetime

DEFAULT = r"D:\sindhu_runtime\soak_v3\soak_v3.csv"
GAP_MIN = 15


def pct(v, p):
    if not v:
        return None
    v = sorted(v)
    k = (len(v) - 1) * p / 100
    lo = int(k)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("no samples")
        return
    ts = [datetime.strptime(r["time_utc"], "%Y-%m-%dT%H:%M:%SZ") for r in rows]
    lat = [float(r["latency_s"]) for r in rows if r["latency_s"] != ""]
    fails = [r for r in rows if r["ok"] != "1"]
    gaps = [(ts[i - 1], ts[i], (ts[i] - ts[i - 1]).total_seconds() / 60) for i in range(1, len(ts)) if (ts[i] - ts[i - 1]).total_seconds() > GAP_MIN * 60]
    print(f"samples: {len(rows)}")
    print(f"span: {ts[0]:%Y-%m-%dT%H:%M:%SZ} -> {ts[-1]:%Y-%m-%dT%H:%M:%SZ} ({(ts[-1] - ts[0]).total_seconds() / 3600:.2f} h)")
    print(f"gaps > {GAP_MIN} min: {len(gaps)}")
    for a, b, m in gaps:
        print(f"  {a:%Y-%m-%dT%H:%M:%SZ} -> {b:%Y-%m-%dT%H:%M:%SZ} ({m:.1f} min)")
    if lat:
        print(f"latency p50: {pct(lat, 50):.3f} s  p95: {pct(lat, 95):.3f} s  max: {max(lat):.3f} s")
    print(f"failures: {len(fails)} ({100 * len(fails) / len(rows):.2f} %)")
    for r in fails[:20]:
        print(f"  {r['time_utc']} code={r['http_code']} err={r['error']}")


if __name__ == "__main__":
    main()
