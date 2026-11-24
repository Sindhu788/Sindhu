"""Reverse the D: -> D:\\SINDHU_HUB folder moves recorded in docs/FD_MANIFEST.csv (columns: source, destination, files, bytes, time, method, compat_junction).

    python scripts/fd_restore.py                       dry run: checks every row, changes nothing (default)
    python scripts/fd_restore.py --apply               really move everything back (only when the owner says so)
    python scripts/fd_restore.py --manifest <csv> --repo <git repo for worktree moves>

For each row, newest first: the hidden junction at `source` must point to `destination`; the junction LINK is removed (the data is not touched:
os.rmdir on a junction only removes the link), then `destination` is moved back to `source` (git worktree move for worktrees, a same-drive rename
otherwise). Nothing is ever deleted. A row that does not look as expected is skipped and reported, never forced."""
import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "docs" / "FD_MANIFEST.csv"
DEFAULT_REPO = Path(r"D:\sindhu")


def is_junction(p):
    try:
        return bool(os.stat(p, follow_symlinks=False).st_file_attributes & 0x400)
    except OSError:
        return False


def same(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def check_row(r):
    src, dst = r["source"], r["destination"]
    if not os.path.isdir(dst):
        return f"destination missing: {dst}"
    if not os.path.lexists(src):
        return None                                            # nothing at the old path: can move straight back
    if is_junction(src) and same(src, dst):
        return None
    return f"source exists and is not the compat junction to the destination: {src}"


def restore_row(r, repo, apply):
    problem = check_row(r)
    if problem:
        return "SKIP", problem
    src, dst = r["source"], r["destination"]
    if not apply:
        return "OK (dry run)", f"{dst} -> {src}"
    if os.path.lexists(src) and is_junction(src):
        os.rmdir(src)                                          # removes only the link
    if "worktree" in r.get("method", ""):
        res = subprocess.run(["git", "-C", str(repo), "worktree", "move", dst, src], capture_output=True, text=True)
        if res.returncode != 0:
            return "FAILED", res.stderr.strip()[:200]
    else:
        os.rename(dst, src)
    return "RESTORED", f"{dst} -> {src}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    ap.add_argument("--repo", default=str(DEFAULT_REPO))
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    with open(a.manifest, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    bad = 0
    for r in reversed(rows):
        status, msg = restore_row(r, a.repo, a.apply)
        bad += status in ("SKIP", "FAILED")
        print(f"{status:<14} {msg}")
    print(f"{len(rows)} rows, {bad} problems, mode={'APPLY' if a.apply else 'dry run'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
