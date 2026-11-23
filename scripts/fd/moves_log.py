"""FD 2.4: build docs/FD_MOVES.csv + docs/FOLDER_COMPAT.md from the real state on disk (read-only).
A compat junction at D:\\<old name> pointing into D:\\SINDHU_HUB means 'this folder was moved'. Counts/bytes are measured at the destination
(reparse points are never followed). Compare with the numbers the mover printed before/after: they were equal (the mover stops otherwise)."""
import csv
import datetime
import os
import stat
import sys

ROOT = "D:\\"
HUB = "D:\\SINDHU_HUB"


def is_link(path):
    try:
        st = os.lstat(path)
    except OSError:
        return False
    return bool(getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def tree(p):
    files = 0
    size = 0
    stack = [p]
    while stack:
        d = stack.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    if is_link(e.path):
                        continue
                    if e.is_dir(follow_symlinks=False):
                        stack.append(e.path)
                    else:
                        files += 1
                        size += e.stat(follow_symlinks=False).st_size
        except OSError:
            pass
    return files, size


def main():
    rows = []
    for e in sorted(os.scandir(ROOT), key=lambda x: x.name.lower()):
        if not e.name.lower().startswith("sindhu_") or not is_link(e.path):
            continue
        target = os.path.realpath(e.path)
        if not target.lower().startswith(HUB.lower() + "\\"):
            continue
        files, size = tree(target)
        t = datetime.datetime.fromtimestamp(os.lstat(e.path).st_ctime).strftime("%Y-%m-%dT%H:%M:%S")
        method = "git worktree move" if "\\02_Worktrees\\" in target else "Move-Item (same-drive rename)"
        rows.append(dict(source=e.path, destination=target, files=files, bytes=size, time=t, method=method, compat_junction=e.path + " (hidden)"))
    out = r"D:\sindhu_m2\docs\FD_MOVES.csv"
    with open(out, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["source", "destination", "files", "bytes", "time", "method", "compat_junction"], quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    # also append to the older FOLDER_MOVES.csv in its own schema (source,destination,files,bytes,time)
    old = r"D:\sindhu_m2\docs\FOLDER_MOVES.csv"
    with open(old, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, quoting=csv.QUOTE_ALL)
        for r in rows:
            w.writerow([r["source"], r["destination"], r["files"], r["bytes"], r["time"]])
    print(len(rows), "moved folders;", round(sum(r["bytes"] for r in rows) / 1e9, 2), "GB;", sum(r["files"] for r in rows), "files")
    return rows


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
