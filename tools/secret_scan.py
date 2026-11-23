"""Z1 item 6: scan git-tracked files for secret-shaped strings. Prints path:line and the pattern NAME only, never the value.

Usage: python tools/secret_scan.py   (exit 1 if any finding)
"""
import re
import subprocess
import sys

PATTERNS = {
    "db-url-with-password": re.compile(r"(postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s:/@'\"]+:[^\s@'\"<>{}$]{3,}@"),
    "telegram-bot-token": re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"),
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "private-key-block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "github-token": re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{30,}\b"),
    "openai/anthropic-key": re.compile(r"\b(?:sk-ant-|sk-)[A-Za-z0-9_-]{32,}\b"),
    "jwt": re.compile(r"\beyJ[A-Za-z0-9_-]{15,}\.eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}\b"),
    "password-assignment": re.compile(r"""(?i)\b(?:password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*['"][^'"\s]{8,}['"]"""),
}
PLACEHOLDER = re.compile(r"(?i)(example|placeholder|changeme|your[_-]|xxx|<.*>|dummy|test|fake|\*\*\*|password123|hunter2|secret123|\$\{|os\.environ|getenv)")
SKIP_EXT = (".png", ".jpg", ".jpeg", ".gif", ".ico", ".woff", ".woff2", ".ttf", ".pdf", ".zip", ".parquet", ".db", ".sqlite", ".mp4", ".webp")


def scan():
    files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
    findings = []
    for path in files:
        if path.lower().endswith(SKIP_EXT):
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                for n, line in enumerate(f, 1):
                    if len(line) > 5000:
                        line = line[:5000]
                    for name, rx in PATTERNS.items():
                        m = rx.search(line)
                        if m and not PLACEHOLDER.search(line):
                            findings.append((path, n, name))
        except OSError:
            continue
    return len(files), findings


def main():
    nfiles, findings = scan()
    for path, n, name in findings:
        print(f"{path}:{n}: {name}")
    print(f"scanned {nfiles} tracked files; {len(findings)} finding(s) (values never printed)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
