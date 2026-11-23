"""python -m sindhu_env init [--root PATH]   create .env.master (only if missing), .env.example and SECRETS_INDEX.md
   python -m sindhu_env status              which names are set / empty in .env.master (names only, never values)
   python -m sindhu_env check               exit 1 if .env.master cannot be found"""
import sys
from pathlib import Path

from sindhu_env import loader, schema

REPO = Path(__file__).resolve().parents[1]


def skeleton(with_values=None):
    vals = with_values or {}
    out = ["# SINDHU master env. THE ONLY file with real values. Never commit, upload, paste into chat or send by Telegram.",
           "# Empty value = unknown / not set yet. Fill it yourself; nobody else should. Copy this file and D:\\sindhu_keys to an offline USB.", ""]
    for sec, desc, keys in schema.SECTIONS:
        out += [f"# ===== [{sec}] =====", f"# {desc}"]
        out += [f"{n}={vals.get(n, '')}" for (n, *_r) in keys]
        out.append("")
    return "\n".join(out)


def index_md():
    rows = ["# SECRETS INDEX (names only, safe to commit)", "",
            "Where each secret lives: `.env.master` in the SINDHU root (`D:\\sindhu\\.env.master`), ACL = owner only, ignored by git. "
            "`D:\\sindhu_keys` holds the keystore and is not copied, moved or read by any tool (it exists; that is all this index says).", "",
            "Last rotated is `unknown` for every key: no rotation history was recorded before this index.", ""]
    for sec, desc, keys in schema.SECTIONS:
        rows += [f"## {sec}", desc, ""]
        if keys:
            rows += ["| Name | What it is | Where used | Where to get / rotate | Last rotated |", "|---|---|---|---|---|"]
            rows += [f"| `{n}` | {w} | {u} | {r} | unknown |" for (n, w, u, r) in keys]
        rows.append("")
    return "\n".join(rows)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "status"
    if cmd == "init":
        root = Path(argv[argv.index("--root") + 1]) if "--root" in argv else loader.DEFAULT_ROOT
        target = root / loader.ENV_NAME
        if target.exists():
            print(f"{target} already exists: left untouched")
        else:
            target.write_text(skeleton(), encoding="utf-8")
            print(f"created {target} (all values empty)")
        (REPO / ".env.example").write_text(skeleton().replace("THE ONLY file with real values.", "TEMPLATE: keys only, no values."), encoding="utf-8")
        (REPO / "SECRETS_INDEX.md").write_text(index_md() + "\n", encoding="utf-8")
        print("wrote .env.example and SECRETS_INDEX.md")
        return 0
    p = loader.find_env_file()
    if cmd == "status":
        if not p:
            print("no .env.master found")
            return 1
        vals = loader.parse(p.read_text(encoding="utf-8"))
        print(f"file: {p}")
        for sec, _d, keys in schema.SECTIONS:
            for (n, *_r) in keys:
                print(f"  [{sec}] {n}: {'SET' if n in vals else 'empty'}")
        return 0
    if cmd == "check":
        return 0 if p else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
