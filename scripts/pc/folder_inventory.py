"""Read-only inventory of top-level folders on D: -> docs/FOLDER_INVENTORY.csv (NX N2.1).

Only metadata (sizes, dates, markers) is read. Folder D:\\sindhu_keys is NOT walked (only its name is listed).
Reparse points (junctions/symlinks) are not followed. Never writes outside the output CSV.
"""
from __future__ import annotations

import csv
import os
import stat
import sys
import time
from pathlib import Path

ROOT = "D:\\"
SKIP_WALK = {"sindhu_keys", "$RECYCLE.BIN", "System Volume Information"}

# classification: LIVE / SAFE-ARCHIVE / REVIEW / NOT-SINDHU (+ why, in plain words)
CLASSES = {
    "sindhu": ("LIVE", "main git repo (D:\\SINDHU is the same folder: Windows ignores letter case)"),
    "sindhu_h1": ("LIVE", "deploy worktree (push goes from here)"),
    "sindhu_m2": ("LIVE", "working worktree (this session)"),
    "sindhu_m1": ("LIVE", "mobile worktree, 2 uncommitted files"),
    "sindhu_g1": ("LIVE", "worktree with 15 uncommitted files"),
    "sindhu_merge": ("LIVE", "worktree with 66 uncommitted files"),
    "sindhu_p3": ("LIVE", "worktree, 1 commit not on deploy branch"),
    "sindhu_keys": ("LIVE", "SIGNING KEYS - never move/copy/sync (owner: USB backup)"),
    "sindhu_releases": ("LIVE", "app releases (APK/AAB)"),
    "sindhu_venv_stable": ("LIVE", "main Python venv (pytest, playwright, pypdf)"),
    "sindhu_venv_data": ("LIVE", "data venv (pyarrow)"),
    "sindhu_venv": ("LIVE", "older venv, scripts may reference it"),
    "sindhu_venv_bt": ("LIVE", "backtest venv, scripts may reference it"),
    "sindhu_research_data": ("LIVE", "research data used by scripts"),
    "sindhu_data": ("LIVE", "data folder used by scripts"),
    "sindhu_runtime": ("LIVE", "runtime data + old worktree (old_c035ca3)"),
    "sindhu_backups": ("LIVE", "backups referenced by scripts"),
    "sindhu_backup_day4": ("LIVE", "backup referenced by scripts"),
    "sindhu_backup_phase0": ("LIVE", "backup referenced by scripts (kept copy of sindhu.db)"),
    "sindhu_backup_venv_20261104": ("LIVE", "venv backup referenced by scripts"),
    "SINDHU_HUB": ("LIVE", "new owner hub (junctions + outbox)"),
    "skills": ("REVIEW", "unclear; not referenced by SINDHU code"),
    "node22": ("NOT-SINDHU", "list only, never touch"),
    ".pnpm-store": ("NOT-SINDHU", "list only, never touch"),
    "freellmapi": ("NOT-SINDHU", "list only, never touch"),
    "agency": ("NOT-SINDHU", "list only, never touch"),
    "new": ("NOT-SINDHU", "list only, never touch"),
    "dev": ("NOT-SINDHU", "tools (flutter, gh) used by SINDHU builds; never touch"),
    "New folder (2)": ("NOT-SINDHU", "list only, never touch"),
}


def walk(path: str) -> tuple[int, int, float]:
    size = files = 0
    newest = 0.0
    stack = [path]
    while stack:
        cur = stack.pop()
        try:
            with os.scandir(cur) as it:
                for e in it:
                    try:
                        st = e.stat(follow_symlinks=False)
                    except OSError:
                        continue
                    if st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                        continue
                    if e.is_dir(follow_symlinks=False):
                        stack.append(e.path)
                    else:
                        size += st.st_size
                        files += 1
                        newest = max(newest, st.st_mtime)
        except OSError:
            continue
    return size, files, newest


def main(out: str) -> None:
    rows = []
    for name in sorted(os.listdir(ROOT), key=str.lower):
        p = os.path.join(ROOT, name)
        if not os.path.isdir(p) or name in {"$RECYCLE.BIN", "System Volume Information"}:
            continue
        if name in SKIP_WALK:
            size = files = 0
            newest = 0.0
            note = "not walked (secret folder)"
        else:
            size, files, newest = walk(p)
            note = ""
        gitp = os.path.join(p, ".git")
        kind = []
        if os.path.isfile(gitp):
            kind.append("git-worktree")
        elif os.path.isdir(gitp):
            kind.append("git-repo")
        if os.path.isfile(os.path.join(p, "pyvenv.cfg")):
            kind.append("venv")
        low = name.lower()
        if "backup" in low:
            kind.append("backup")
        if "cache" in low:
            kind.append("cache")
        if "run" in low or "smoke" in low:
            kind.append("run-output")
        if "data" in low:
            kind.append("data")
        cls, why = CLASSES.get(name, ("REVIEW", "not classified, check by hand"))
        if name in {"sindhu_g1_cache", "sindhu_p4_cache"}:
            cls, why = "SAFE-ARCHIVE", "cache of an old run (recreatable); not referenced by scripts (verify before move)"
        if name in {"sindhu_school_run_smoke", "sindhu_school_run", "sindhu_g1_run", "sindhu_m_run"}:
            cls, why = "REVIEW", "run output; check references before archiving"
        rows.append({
            "name": name, "size_mb": round(size / 1e6, 1), "files": files,
            "modified": time.strftime("%Y-%m-%d", time.localtime(os.path.getmtime(p))),
            "newest_file": time.strftime("%Y-%m-%d", time.localtime(newest)) if newest else "",
            "kind": "+".join(kind) or "folder", "class": cls, "why": why + (f" ({note})" if note else ""),
        })
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "folders;", round(sum(r["size_mb"] for r in rows) / 1000, 1), "GB walked")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else r"D:\sindhu_m2\docs\FOLDER_INVENTORY.csv")
