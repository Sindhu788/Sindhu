"""Master plan V4 A2: scheduled Cloud backup from the LAPTOP, with a restore test every run.

What one run does (nothing on Render or Supabase is changed; the export endpoint is read-only):
1. Signs in to the Cloud dashboard and downloads GET /api/backup/export (master plan V3 X18 allow-list: no auth tables, no sessions,
   no tokens, only safe cloud_settings keys).
2. Writes it to <out>\\<UTC stamp>\\cloud_export.zip (+ .sha256) - default out = D:\\sindhu_runtime\\backups.
3. RESTORE TEST: loads the zip into a temporary SQLite file in a fresh temp folder (tools/restore_test.py), compares the row count
   of every table with the manifest, writes restore_check.json next to the zip, then deletes the temp folder.
4. Keeps the newest --keep stamp folders (default 8); only folders whose name matches the stamp pattern are ever removed.
5. Appends one line to <out>\\BACKUP_LOG.md.
Exit code: 0 = backup saved and restore test matched; 1 = export/restore problem; 2 = no login configured.

Login (never written to a file or a log by this script):
  a) environment variables SINDHU_MONITOR_USER + SINDHU_MONITOR_PASSWORD, or
  b) Windows Credential Manager, generic credential named SINDHU_CLOUD_BACKUP (the owner creates it once with
     `cmdkey /generic:SINDHU_CLOUD_BACKUP /user:owner /pass` - cmdkey asks for the password and does not show it).
A scheduled task never prompts; without a login it exits 2 with a plain message.

Usage: D:\\sindhu_venv_stable\\Scripts\\python.exe ops\\windows_tasks\\cloud_backup_v4.py [--base URL] [--out DIR] [--keep 8]
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_BASE = "https://sindhu-cloud-1.onrender.com"
DEFAULT_OUT = r"D:\sindhu_runtime\backups"
CRED_TARGET = "SINDHU_CLOUD_BACKUP"
STAMP_RE = re.compile(r"^\d{8}T\d{6}Z$")


def _tool(name):
    spec = importlib.util.spec_from_file_location(f"_sindhu_tool_{name}", os.path.join(ROOT, "tools", f"{name}.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _pkt(dt):
    """`HH:MM UTC (HH:MM PKT)` for a UTC datetime (PKT = UTC+5, no daylight saving)."""
    from datetime import timedelta
    p = dt + timedelta(hours=5)
    return f"{dt:%Y-%m-%d %H:%M} UTC ({p:%H:%M} PKT)"


def read_windows_credential(target=CRED_TARGET):
    """(username, password) of a generic Windows Credential Manager entry, or None. Uses advapi32 directly (no extra package)."""
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class CREDENTIAL(ctypes.Structure):
            _fields_ = [("Flags", wintypes.DWORD), ("Type", wintypes.DWORD), ("TargetName", wintypes.LPWSTR),
                        ("Comment", wintypes.LPWSTR), ("LastWritten", wintypes.FILETIME), ("CredentialBlobSize", wintypes.DWORD),
                        ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)), ("Persist", wintypes.DWORD),
                        ("AttributeCount", wintypes.DWORD), ("Attributes", ctypes.c_void_p), ("TargetAlias", wintypes.LPWSTR),
                        ("UserName", wintypes.LPWSTR)]
        advapi = ctypes.WinDLL("advapi32", use_last_error=True)
        pcred = ctypes.POINTER(CREDENTIAL)()
        if not advapi.CredReadW(target, 1, 0, ctypes.byref(pcred)):          # 1 = CRED_TYPE_GENERIC
            return None
        try:
            c = pcred.contents
            blob = ctypes.string_at(c.CredentialBlob, c.CredentialBlobSize)
            pw = blob.decode("utf-16-le") if c.CredentialBlobSize % 2 == 0 else blob.decode("utf-8", "replace")
            return (c.UserName or "", pw)
        finally:
            advapi.CredFree(pcred)
    except Exception:
        return None


def get_login(env=None, cred_reader=read_windows_credential):
    """(user, password, source) or None. Source is 'env' or 'credential-manager'; the values are never printed."""
    env = os.environ if env is None else env
    user, pw = (env.get("SINDHU_MONITOR_USER") or "").strip(), env.get("SINDHU_MONITOR_PASSWORD") or ""
    if user and pw:
        return user, pw, "env"
    got = cred_reader()
    if got and got[0] and got[1]:
        return got[0], got[1], "credential-manager"
    return None


def download_export(base, user, pw, session=None):
    """Bytes of the export zip. Raises RuntimeError with the HTTP status only (never the login or the body)."""
    import requests
    s = session or requests.Session()
    base = base.rstrip("/")
    r = s.post(base + "/api/auth/login", json={"username": user, "password": pw}, timeout=120)   # cold start can take ~60 s
    if r.status_code != 200:
        raise RuntimeError(f"sign-in failed (HTTP {r.status_code})")
    r = s.get(base + "/api/backup/export", timeout=300)
    if r.status_code != 200:
        raise RuntimeError(f"export failed (HTTP {r.status_code})")
    return r.content


def restore_check(zip_path):
    """Restore into a throwaway SQLite file inside a fresh temp folder, compare row counts, delete the temp folder."""
    tmp = tempfile.mkdtemp(prefix="sindhu_restore_")
    try:
        res = _tool("restore_test").restore(zip_path, os.path.join(tmp, "restore.sqlite"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    tables = {k: {"expected": v[0], "restored": v[1]} for k, v in sorted(res.items())}
    bad = sorted(k for k, v in res.items() if v[0] != v[1])
    return {"ok": not bad and bool(res), "tables": len(res), "rows": sum(v[1] for v in res.values()), "mismatches": bad,
            "per_table": tables, "temp_deleted": not os.path.exists(tmp)}


def rotate(out, keep):
    """Delete the oldest stamp folders beyond `keep`. Only names like 20261109T033000Z are touched."""
    stamps = sorted(d for d in os.listdir(out) if STAMP_RE.match(d) and os.path.isdir(os.path.join(out, d)))
    removed = stamps[:-keep] if keep > 0 else []
    for d in removed:
        shutil.rmtree(os.path.join(out, d), ignore_errors=True)
    return removed


def run(base=DEFAULT_BASE, out=DEFAULT_OUT, keep=8, env=None, cred_reader=read_windows_credential, fetch=download_export, now=None):
    now = now or datetime.now(timezone.utc)
    login = get_login(env, cred_reader)
    if not login:
        print("No Cloud login configured: set SINDHU_MONITOR_USER/SINDHU_MONITOR_PASSWORD for this window, or create the Windows "
              f"credential {CRED_TARGET} once (docs/OWNER_TODO.md, V4 A2). Nothing downloaded.")
        return 2, None
    user, pw, source = login
    os.makedirs(out, exist_ok=True)
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    dest = os.path.join(out, stamp)
    try:
        data = fetch(base, user, pw)
    except Exception as e:
        _log(out, now, stamp, f"FAILED: {str(e)[:120]}", "-")
        print(f"{_pkt(now)}: backup FAILED - {str(e)[:200]}")
        return 1, None
    finally:
        pw = None                                              # drop the reference early
    os.makedirs(dest, exist_ok=True)
    zpath = os.path.join(dest, "cloud_export.zip")
    with open(zpath + ".tmp", "wb") as f:
        f.write(data)
    os.replace(zpath + ".tmp", zpath)
    sha = hashlib.sha256(data).hexdigest()
    with open(zpath + ".sha256", "w", encoding="utf-8") as f:
        f.write(sha + "  cloud_export.zip\n")
    try:
        _tool("backup_cloud").verify(zpath)                    # zip opens, manifest present
        chk = restore_check(zpath)
    except Exception as e:
        chk = {"ok": False, "error": type(e).__name__, "tables": 0, "rows": 0, "mismatches": []}
    chk.update({"utc": now.isoformat(timespec="seconds"), "time": _pkt(now), "login_source": source, "sha256": sha,
                "bytes": len(data)})
    with open(os.path.join(dest, "restore_check.json"), "w", encoding="utf-8") as f:
        json.dump(chk, f, indent=1)
    removed = rotate(out, keep)
    verdict = "OK" if chk["ok"] else "RESTORE MISMATCH"
    _log(out, now, stamp, f"{verdict}: {chk['tables']} tables, {chk['rows']} rows, {len(data) // 1024} KB, sha256 {sha[:12]}",
         str(len(removed)))
    print(f"{_pkt(now)}: backup {verdict} -> {zpath} ({chk['tables']} tables, {chk['rows']} rows; mismatches: "
          f"{chk.get('mismatches') or 'none'}; old folders removed: {len(removed)})")
    return (0 if chk["ok"] else 1), dest


def _log(out, now, stamp, text, removed):
    log = os.path.join(out, "BACKUP_LOG.md")
    if not os.path.exists(log):
        with open(log, "w", encoding="utf-8") as f:
            f.write("| Time | Folder | Result | Old folders removed |\n|---|---|---|---|\n")
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"| {_pkt(now)} | {stamp} | {text} | {removed} |\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default=os.environ.get("SINDHU_CLOUD_BASE", DEFAULT_BASE))
    ap.add_argument("--out", default=os.environ.get("SINDHU_BACKUP_OUT", DEFAULT_OUT))
    ap.add_argument("--keep", type=int, default=8)
    a = ap.parse_args(argv)
    code, _ = run(a.base, a.out, max(1, a.keep))
    return code


if __name__ == "__main__":
    sys.exit(main())
