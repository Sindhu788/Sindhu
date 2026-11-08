r"""Soak V3 (plan C4): 48 h monitor using ONLY the public GET /health. No login, no secrets, read-only.
Appends time_utc,http_code,latency_s,ok,error to D:\sindhu_runtime\soak_v3\soak_v3.csv every --every seconds for --hours.
Usage: python tools/soak_monitor_v3.py [--hours 48] [--every 300] [--base URL] [--out PATH]"""
import argparse, csv, os, time
from datetime import datetime, timezone
import requests

COLUMNS = ["time_utc", "http_code", "latency_s", "ok", "error"]
DEFAULT_OUT = r"D:\sindhu_runtime\soak_v3\soak_v3.csv"


def sample(base, timeout=60):
    row = {"time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "http_code": "", "latency_s": "", "ok": 0, "error": ""}
    t0 = time.monotonic()
    try:
        r = requests.get(base + "/health", timeout=timeout)
        row["latency_s"] = round(time.monotonic() - t0, 3)
        row["http_code"] = r.status_code
        try:
            row["ok"] = int(r.status_code == 200 and r.json().get("status") == "ok")
        except Exception:
            row["error"] = "bad_json"
    except Exception as e:
        row["latency_s"] = round(time.monotonic() - t0, 3)
        row["error"] = type(e).__name__
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://sindhu-cloud-1.onrender.com")
    ap.add_argument("--hours", type=float, default=48)
    ap.add_argument("--every", type=float, default=300)
    ap.add_argument("--out", default=DEFAULT_OUT)
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    end = time.monotonic() + a.hours * 3600
    while True:
        t = time.monotonic()
        row = sample(a.base.rstrip("/"))
        new = not os.path.exists(a.out)
        with open(a.out, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            if new:
                w.writeheader()
            w.writerow(row)
        if time.monotonic() + a.every > end:
            break
        time.sleep(max(1, a.every - (time.monotonic() - t)))


if __name__ == "__main__":
    main()
