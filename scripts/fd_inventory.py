"""Inventory of every D:\\sindhu* folder (read-only): size, last write, junction target, git state, references.

    python scripts/fd_inventory.py            writes docs/FD_INVENTORY.md and docs/FD_INVENTORY.csv

Nothing is moved, changed or deleted. Junction folders are NOT walked (their target is a hub folder, sized once under the hub).
Never touches D:\\sindhu_keys contents: that folder is only recorded as KEEP-IN-PLACE with size and file count unknown on purpose."""
import csv
import datetime as dt
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRIVE = Path("D:/")
HUB = DRIVE / "SINDHU_HUB"
KEYS = "sindhu_keys"
KEEP = {"sindhu": "the main checkout (repo)", "sindhu_keys": "keystore: never read, listed, moved or copied", "sindhu_releases": "APK/AAB releases"}
SEARCH_DIRS = [ROOT / "scripts", ROOT / "docs", ROOT / "cloud_runtime", ROOT / "tools", ROOT / "render.yaml", ROOT / "Procfile"]


def is_reparse(p):
    try:
        return bool(os.stat(p, follow_symlinks=False).st_file_attributes & 0x400)
    except OSError:
        return False


def target(p):
    try:
        return os.path.realpath(p) if is_reparse(p) else ""
    except OSError:
        return ""


def size_and_files(p):
    total = n = 0
    stack = [str(p)]
    while stack:
        d = stack.pop()
        try:
            with os.scandir(d) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            if not is_reparse(e.path):
                                stack.append(e.path)
                        else:
                            total += e.stat(follow_symlinks=False).st_size
                            n += 1
                    except OSError:
                        pass
        except OSError:
            pass
    return total, n


def git(p, *args):
    try:
        r = subprocess.run(["git", "-C", str(p), *args], capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout.strip()
    except Exception as e:                                            # noqa: BLE001
        return 1, str(e)


def git_state(p):
    if not (Path(p) / ".git").exists():
        return {"git": "no", "worktree": "", "branch": "", "dirty": "", "unpushed": ""}
    rc, top = git(p, "rev-parse", "--git-common-dir")
    gitf = Path(p) / ".git"
    worktree = "yes" if gitf.is_file() else "main"
    rc, br = git(p, "branch", "--show-current")
    br = br or "(detached)"
    rc, st = git(p, "status", "--porcelain")
    dirty = f"{len(st.splitlines())} changed" if st else "clean"
    rc, up = git(p, "rev-list", "--count", "HEAD", "--not", "--remotes")      # commits that exist on no remote branch at all
    unpushed = up if rc == 0 else "unknown"
    return {"git": "yes", "worktree": worktree, "branch": br, "dirty": dirty, "unpushed": unpushed}


def references(name):
    """Files in this repo (scripts, docs, configs) that mention the folder name. Count only."""
    n = 0
    pat = re.compile(re.escape(name) + r"(?![A-Za-z0-9_])", re.I)
    for base in SEARCH_DIRS:
        files = [base] if base.is_file() else [f for f in base.rglob("*") if f.is_file() and f.suffix.lower() in (".py", ".md", ".txt", ".yaml", ".yml", ".json", ".ps1", ".bat", ".cmd", ".toml", ".cfg")]
        for f in files:
            try:
                if f.stat().st_size < 3_000_000 and pat.search(f.read_text(encoding="utf-8", errors="ignore")):
                    n += 1
            except OSError:
                pass
    return n


def klass(name, junction, gs):
    if name in KEEP:
        return "KEEP-IN-PLACE"
    if name == "SINDHU_HUB":
        return "HUB"
    if junction:
        return "ALREADY-MOVED (junction to hub)"
    if name.startswith("sindhu_venv") or name.startswith("sindhu_backup_venv"):
        return "KEEP-IN-PLACE (venv paths are absolute)"
    if gs["git"] == "yes" and (gs["dirty"] not in ("clean", "") or gs["unpushed"] not in ("0",)):
        return "ASK-OWNER (dirty or unpushed or unknown upstream)"
    return "MOVE"


def main():
    rows = []
    for p in sorted(DRIVE.iterdir(), key=lambda x: x.name.lower()):
        if not p.is_dir() or not p.name.lower().startswith("sindhu"):
            continue
        name = p.name
        junction = is_reparse(p)
        row = {"folder": name, "type": "junction" if junction else "real", "target": target(p),
               "last_write": dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M")}
        if name == KEYS:
            row.update(size_mb="not read", files="not read", **{k: "n/a" for k in ("git", "worktree", "branch", "dirty", "unpushed")})
            row["refs_in_repo"] = references(name)
        elif name == "SINDHU_HUB":
            row.update(size_mb="see hub", files="", **{k: "n/a" for k in ("git", "worktree", "branch", "dirty", "unpushed")})
            row["refs_in_repo"] = references(name)
        elif junction:
            row.update(size_mb="(via hub)", files="", **{k: "" for k in ("git", "worktree", "branch", "dirty", "unpushed")})
            row["refs_in_repo"] = references(name)
        else:
            sz, n = size_and_files(p)
            row.update(size_mb=round(sz / 1048576, 1), files=n, **git_state(p))
            row["refs_in_repo"] = references(name)
        row["class"] = klass(name, junction, row)
        rows.append(row)
    cols = ["folder", "type", "target", "last_write", "size_mb", "files", "git", "worktree", "branch", "dirty", "unpushed", "refs_in_repo", "class"]
    out_csv = ROOT / "docs" / "FD_INVENTORY.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    md = ["# FD inventory of D:\\sindhu* (read-only, generated by scripts/fd_inventory.py)", "",
          f"Generated {dt.datetime.now():%Y-%m-%d %H:%M}. Junctions point into D:\\SINDHU_HUB (earlier consolidation); real folders are sized here.", "",
          "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        md.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    (ROOT / "docs" / "FD_INVENTORY.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(rows)} folders; real: {sum(1 for r in rows if r['type'] == 'real')}, junctions: {sum(1 for r in rows if r['type'] == 'junction')}")
    for r in rows:
        if r["type"] == "real":
            print(f"{r['folder']:<28} {str(r['size_mb']):>10} MB  {r['git']:<3} {r['worktree']:<5} {r['dirty']:<11} unpushed={r['unpushed']:<16} refs={r['refs_in_repo']:<3} {r['class']}")


if __name__ == "__main__":
    sys.exit(main())
