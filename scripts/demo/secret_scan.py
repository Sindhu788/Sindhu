"""Names-only secret scan (no gitleaks / detect-secrets installed on this laptop, so this is a small regex scanner).
It reports FILE (and line number) + KIND. It NEVER prints, logs or returns a matched value.

    python scripts/demo/secret_scan.py [--history] [folder ...]
      tracked files of this repo + any folders given: lists .env* files (with KEY NAMES only) and lines that look like a real secret
      --history: also searches every commit of every branch for the strict token formats (commit short id + file only)

Strict formats (low false-positive): Telegram bot token, private key block, JWT, Google API key, Groq key, GitHub token,
password inside a database URL. Loose format: NAME = "long literal" where NAME contains password/secret/token/api_key."""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STRICT = {
    "telegram-bot-token": r"\b[0-9]{8,10}:[A-Za-z0-9_-]{35}\b",
    "private-key-block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "jwt": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b",
    "google-api-key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "groq-key": r"\bgsk_[A-Za-z0-9]{40,}\b",
    "github-token": r"\bgh[pousr]_[A-Za-z0-9]{36,}\b",
    "db-url-with-password": r"\bpostgres(?:ql)?://[^:/\s@]+:[^@\s]{6,}@",
}
LOOSE = re.compile(r"""(?i)\b[A-Z0-9_]*(password|passwd|secret|token|api_?key)[A-Z0-9_]*\s*[:=]\s*["'][^"'\s]{12,}["']""")
SKIP_DIRS = {".git", "node_modules", "__pycache__", "_archive", "data", ".venv", "venv"}
TEXT_EXT = {".py", ".js", ".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".env", ".md", ".txt", ".html", ".ps1", ".sh", ".sql", ".bat", ""}
ALLOW = ("tests/", "docs/", "SECRETS_INDEX.md", ".env.example", "scripts/demo/secret_scan.py")      # fixtures and docs hold fake / named examples
COMPILED = {k: re.compile(v) for k, v in STRICT.items()}


def env_keys(p):
    names = []
    try:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            s = line.strip()
            if s and not s.startswith("#") and "=" in s:
                k, v = s.split("=", 1)
                names.append(f"{k.strip()}{'' if v.strip() else ' (empty)'}")
    except OSError:
        pass
    return names


def scan_file(p, rel):
    hits = []
    if p.suffix.lower() not in TEXT_EXT or p.stat().st_size > 2_000_000:
        return hits
    allowed = rel.replace("\\", "/").startswith(ALLOW) or rel in ALLOW
    try:
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for kind, rx in COMPILED.items():
                if rx.search(line):
                    hits.append((rel, n, kind + (" [test/doc path]" if allowed else "")))
            if not allowed and LOOSE.search(line) and "os.environ" not in line and "getenv" not in line:
                hits.append((rel, n, "named-literal"))
    except OSError:
        pass
    return hits


def walk(folder):
    for dp, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            yield Path(dp) / f


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    folders = [ROOT] + [Path(a) for a in args]
    env_files, hits = [], []
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    for rel in tracked:
        p = ROOT / rel
        if p.is_file():
            if p.name.startswith(".env"):
                env_files.append((rel, env_keys(p), "TRACKED BY GIT"))
            hits += scan_file(p, rel)
    for folder in folders[1:]:
        for p in walk(folder):
            if p.name.startswith(".env"):
                env_files.append((str(p), env_keys(p), "outside repo"))
            hits += scan_file(p, str(p))
    for f in (Path(r"D:\sindhu\.env.master"), Path(r"D:\sindhu\.env.qa")):
        if f.exists():
            env_files.append((str(f), env_keys(f), "local, git-ignored"))
    print("== .env files (key names only)")
    for rel, keys, note in env_files:
        print(f"  {rel} [{note}]: {', '.join(keys) if keys else '(no keys)'}")
    print("== suspicious lines (file:line kind; value never shown)")
    for rel, n, kind in sorted(set(hits)):
        print(f"  {rel}:{n} {kind}")
    print(f"  total {len(set(hits))}")
    if "--history" in sys.argv:
        print("== history (strict formats, all branches; commit + file only)")
        total = 0
        for kind, pat in STRICT.items():
            out = subprocess.run(["git", "log", "--all", "-G", pat, "--format=%h", "--name-only", "--no-renames"], cwd=ROOT, capture_output=True, text=True, timeout=1500).stdout.split("\n")
            commit, found = "", set()
            for line in out:
                if re.fullmatch(r"[0-9a-f]{7,}", line):
                    commit = line
                elif line.strip() and not line.startswith(ALLOW):
                    found.add((commit, line.strip()))
            for c, f in sorted(found)[:40]:
                print(f"  {kind}: commit {c} {f}")
            total += len(found)
            print(f"  {kind}: {len(found)} file(s) in history outside tests/docs")
        print(f"  history total {total}")


if __name__ == "__main__":
    main()
