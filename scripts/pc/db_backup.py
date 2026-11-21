"""NX N5.3: nightly logical backup of the Supabase database, run on the owner's PC. Never committed, never sent to Telegram.

  python scripts/pc/db_backup.py backup          # dump every public table -> encrypted file in D:\\SINDHU_HUB\\5_Backups\\db_nightly\\
  python scripts/pc/db_backup.py drill [file]    # restore the newest (or given) backup into a SCRATCH schema, compare row counts, drop the scratch schema
  python scripts/pc/db_backup.py selftest        # encryption round trip only (no database)

Secrets: DATABASE_URL is read from the environment or C:\\Users\\<you>\\.sindhu\\db.env (one line DATABASE_URL=...). The encryption key
(Fernet) lives in C:\\Users\\<you>\\.sindhu\\backup.key (created on first run, owner must keep a copy: without it a backup cannot be read).
Neither value is ever printed. Needs: pip install psycopg[binary] cryptography (already in the stable venv).
Safety: backup is read-only on the database (COPY ... TO STDOUT). The drill writes ONLY inside a new schema named restore_drill_<stamp> and
drops that schema at the end; it never touches schema public. Old backups are never deleted by this script (keep-last pruning is manual)."""
import gzip
import io
import json
import os
import re
import sys
import tarfile
import time
from pathlib import Path

HOME = Path.home() / ".sindhu"
OUT = Path(os.environ.get("SINDHU_DB_BACKUP_DIR", r"D:\SINDHU_HUB\5_Backups\db_nightly"))
SKIP_TABLES = re.compile(r"^(pg_|sql_)")


def _env_value(name):
    v = os.environ.get(name)
    if v:
        return v
    try:
        for line in (HOME / "db.env").read_text(encoding="utf-8").splitlines():
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return None


def get_key(create=True):
    from cryptography.fernet import Fernet
    p = HOME / "backup.key"
    if p.exists():
        return p.read_bytes().strip()
    if not create:
        raise SystemExit("no backup key")
    HOME.mkdir(parents=True, exist_ok=True)
    k = Fernet.generate_key()
    p.write_bytes(k)
    print(f"created a new backup key at {p} - COPY IT to a safe place (USB); without it backups cannot be opened")
    return k


def encrypt_bytes(data, key):
    from cryptography.fernet import Fernet
    return Fernet(key).encrypt(data)


def decrypt_bytes(blob, key):
    from cryptography.fernet import Fernet
    return Fernet(key).decrypt(blob)


def _connect():
    import psycopg
    url = _env_value("DATABASE_URL")
    if not url:
        raise SystemExit("BLOCKED: DATABASE_URL not set (put it in %USERPROFILE%\\.sindhu\\db.env, never in chat)")
    return psycopg.connect(url, autocommit=False)


def list_tables(cur):
    cur.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename")
    return [r[0] for r in cur.fetchall() if not SKIP_TABLES.match(r[0])]


def backup():
    key = get_key()
    conn = _connect()
    conn.read_only = True
    stamp = time.strftime("%Y%m%d-%H%M%S")
    buf = io.BytesIO()
    counts = {}
    with conn, conn.cursor() as cur, tarfile.open(fileobj=buf, mode="w") as tar:
        for t in list_tables(cur):
            raw = io.BytesIO()
            n = 0
            with cur.copy(f'COPY public."{t}" TO STDOUT (FORMAT binary)') as cp:
                for chunk in cp:
                    raw.write(bytes(chunk))
            cur.execute(f'SELECT count(*) FROM public."{t}"')
            n = cur.fetchone()[0]
            counts[t] = n
            gz = gzip.compress(raw.getvalue())
            info = tarfile.TarInfo(f"{t}.copy.gz")
            info.size = len(gz)
            tar.addfile(info, io.BytesIO(gz))
        man = json.dumps({"created": stamp, "tables": counts, "format": "copy-binary"}).encode()
        info = tarfile.TarInfo("manifest.json")
        info.size = len(man)
        tar.addfile(info, io.BytesIO(man))
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"sindhu_db_{stamp}.tar.enc"
    path.write_bytes(encrypt_bytes(buf.getvalue(), key))
    print(f"OK backup {path.name}: {len(counts)} tables, {sum(counts.values())} rows, {path.stat().st_size / 1e6:.1f} MB (encrypted)")
    return path


def drill(path=None):
    key = get_key(create=False)
    files = sorted(OUT.glob("sindhu_db_*.tar.enc"))
    f = Path(path) if path else (files[-1] if files else None)
    if f is None:
        raise SystemExit("no backup file found")
    tar = tarfile.open(fileobj=io.BytesIO(decrypt_bytes(f.read_bytes(), key)), mode="r")
    man = json.loads(tar.extractfile("manifest.json").read())
    schema = "restore_drill_" + time.strftime("%Y%m%d%H%M%S")
    assert re.fullmatch(r"restore_drill_\d{14}", schema)
    conn = _connect()
    bad = []
    try:
        with conn.cursor() as cur:
            cur.execute(f'CREATE SCHEMA "{schema}"')
            for t, n in man["tables"].items():
                cur.execute(f'CREATE TABLE "{schema}"."{t}" (LIKE public."{t}" INCLUDING DEFAULTS)')
                data = gzip.decompress(tar.extractfile(f"{t}.copy.gz").read())
                with cur.copy(f'COPY "{schema}"."{t}" FROM STDIN (FORMAT binary)') as cp:
                    cp.write(data)
                cur.execute(f'SELECT count(*) FROM "{schema}"."{t}"')
                got = cur.fetchone()[0]
                if got != n:
                    bad.append((t, n, got))
        conn.commit()
        print(f"drill: restored {len(man['tables'])} tables into scratch schema {schema}; mismatching counts: {bad or 'none'}")
    finally:
        with conn.cursor() as cur:       # scratch schema only; schema public is never touched
            conn.rollback()
            cur.execute(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')
        conn.commit()
        conn.close()
    return not bad


def selftest():
    from cryptography.fernet import Fernet
    k = Fernet.generate_key()
    blob = encrypt_bytes(b"hello backup", k)
    assert decrypt_bytes(blob, k) == b"hello backup" and b"hello" not in blob
    print("selftest ok")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "backup":
        backup()
    elif cmd == "drill":
        sys.exit(0 if drill(sys.argv[2] if len(sys.argv) > 2 else None) else 1)
    elif cmd == "selftest":
        selftest()
    else:
        print(__doc__)
