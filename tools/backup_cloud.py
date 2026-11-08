"""Master plan V3 X18: weekly download of the Cloud export (owner login; the password is typed or taken from the shell, never stored).

    D:\sindhu_venv_stable\Scripts\python.exe tools\backup_cloud.py [--base https://sindhu-cloud-1.onrender.com] [--keep 8]
Username: SINDHU_MONITOR_USER or asked; password: SINDHU_MONITOR_PASSWORD or asked (getpass, not echoed). Saves
D:\sindhu_backups\cloud_<UTC date>.zip, keeps the newest --keep files, and checks that the archive opens and has a manifest.
Then: tools/restore_test.py <zip> loads it into a throwaway SQLite file and compares row counts."""
import argparse
import getpass
import glob
import json
import os
import sys
import time
import zipfile

import requests


def verify(path):
    with zipfile.ZipFile(path) as z:
        bad = z.testzip()
        if bad:
            raise RuntimeError(f"corrupt member {bad}")
        man = json.loads(z.read("manifest.json"))
    return man


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://sindhu-cloud-1.onrender.com")
    ap.add_argument("--out", default="D:/sindhu_backups")
    ap.add_argument("--keep", type=int, default=8)
    a = ap.parse_args(argv)
    user = os.environ.get("SINDHU_MONITOR_USER") or input("Username: ").strip()
    pw = os.environ.get("SINDHU_MONITOR_PASSWORD") or getpass.getpass("Password (not shown): ")
    s = requests.Session()
    r = s.post(a.base.rstrip("/") + "/api/auth/login", json={"username": user, "password": pw}, timeout=90)
    if r.status_code != 200:
        print(f"Sign-in failed (HTTP {r.status_code}). Nothing downloaded.")
        return 1
    r = s.get(a.base.rstrip("/") + "/api/backup/export", timeout=300)
    if r.status_code != 200:
        print(f"Export failed (HTTP {r.status_code}).")
        return 1
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, time.strftime("cloud_%Y%m%d_%H%M%SZ.zip", time.gmtime()))
    with open(path + ".tmp", "wb") as f:
        f.write(r.content)
    os.replace(path + ".tmp", path)
    man = verify(path)
    print(f"saved {path} ({len(r.content) / 1024:.0f} KB), {sum(man['row_counts'].values())} rows in {len(man['row_counts'])} tables")
    olds = sorted(glob.glob(os.path.join(a.out, "cloud_*.zip")))[:-a.keep]
    for o in olds:                       # rotate: only our own backup files, newest `keep` stay
        os.remove(o)
    return 0


if __name__ == "__main__":
    sys.exit(main())
