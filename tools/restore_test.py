"""Master plan V3 X18: restore test - load an export zip into a THROWAWAY SQLite file and compare row counts with the manifest.
Never touches the live Cloud database or the laptop's real database.  Usage: python tools/restore_test.py <export.zip> [--db tmp.sqlite]"""
import argparse
import json
import os
import sqlite3
import sys
import tempfile
import zipfile


def restore(zip_path, db_path):
    con = sqlite3.connect(db_path)
    with zipfile.ZipFile(zip_path) as z:
        man = json.loads(z.read("manifest.json"))
        result = {}
        for name, expected in man["row_counts"].items():
            rows = [json.loads(line) for line in z.read(f"{name}.jsonl").decode("utf-8").splitlines() if line.strip()]
            cols = sorted({c for r in rows for c in r}) or ["_empty"]
            con.execute(f'DROP TABLE IF EXISTS "{name}"')
            con.execute(f'CREATE TABLE "{name}" ({", ".join(chr(34) + c + chr(34) for c in cols)})')
            con.executemany(f'INSERT INTO "{name}" VALUES ({", ".join("?" * len(cols))})',
                            [[json.dumps(r.get(c)) if isinstance(r.get(c), (dict, list)) else r.get(c) for c in cols] for r in rows])
            got = con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
            result[name] = (expected, got)
    con.commit()
    con.close()
    return result


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--db", default=os.path.join(tempfile.gettempdir(), "sindhu_restore_test.sqlite"))
    a = ap.parse_args(argv)
    res = restore(a.zip, a.db)
    bad = {k: v for k, v in res.items() if v[0] != v[1]}
    print(f"{len(res)} tables, {sum(v[1] for v in res.values())} rows restored into {a.db}; mismatches: {bad or 'none'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
