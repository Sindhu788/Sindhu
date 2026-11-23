"""load_env: every SINDHU component can read its secrets from the ONE master file instead of scattered .env files.

    from sindhu_env import load_env
    load_env()                      # fills os.environ from .env.master; real environment variables win (override=False)

Search order: $SINDHU_ENV_FILE, <repo>/.env.master, <SINDHU root>/.env.master (D:\\sindhu on the owner's laptop).
Values are never printed or returned in any log line; only NAMES are reported. This module only adds the helper: no component has been
rewritten to use it yet (see docs/ENV_MIGRATION_CHECKLIST.md)."""
import os
from pathlib import Path

ENV_NAME = ".env.master"
DEFAULT_ROOT = Path(r"D:\sindhu")


def candidates():
    out = []
    if os.environ.get("SINDHU_ENV_FILE"):
        out.append(Path(os.environ["SINDHU_ENV_FILE"]))
    out.append(Path(__file__).resolve().parents[1] / ENV_NAME)
    out.append(DEFAULT_ROOT / ENV_NAME)
    return out


def find_env_file():
    for p in candidates():
        if p.is_file():
            return p
    return None


def parse(text):
    """-> {NAME: value} from KEY=VALUE lines. '#' comment lines and empty values are skipped; surrounding quotes are removed."""
    out = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        k, v = k.strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        if k and v:
            out[k] = v
    return out


def load_env(path=None, override=False):
    """Copy values from the master file into os.environ. Returns the list of NAMES that were set (never values)."""
    p = Path(path) if path else find_env_file()
    if not p or not p.is_file():
        return []
    set_names = []
    for k, v in parse(p.read_text(encoding="utf-8")).items():
        if override or k not in os.environ:
            os.environ[k] = v
            set_names.append(k)
    return set_names


def set_values(path, updates):
    """Write values into existing 'KEY=' lines of the master file (appends a missing key at the end). Used by the guest CLI.
    Nothing is printed. The file keeps its comments and section order."""
    p = Path(path)
    lines = p.read_text(encoding="utf-8").splitlines()
    done = set()
    for i, line in enumerate(lines):
        s = line.strip()
        if s and not s.startswith("#") and "=" in s:
            k = s.split("=", 1)[0].strip()
            if k in updates:
                lines[i] = f"{k}={updates[k]}"
                done.add(k)
    for k, v in updates.items():
        if k not in done:
            lines.append(f"{k}={v}")
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
