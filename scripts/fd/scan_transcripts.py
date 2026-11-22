"""FD 1A: read-only scan of Claude Code transcripts for delete-like commands that touch SINDHU folders.

Prints timestamp + a short, secret-masked slice of each matching tool call. Writes nothing except stdout.
Usage: python scripts/fd/scan_transcripts.py <transcript.jsonl> [<transcript.jsonl> ...]
"""
import json
import re
import sys

DELETE = re.compile(r"(Remove-Item|\brmdir\b|\brm\b|\bdel\b|\berase\b|rmtree|git\s+clean|worktree\s+remove|robocopy[^\n]*(/MIR|/PURGE)|shutil\.move|\bmv\b|Move-Item|\brename\b|Rename-Item|\bunlink\b|recycle|send2trash)", re.I)
PATHS = re.compile(r"(SINDHU_HUB|sindhu_releases|sindhu_research_data|D:[\\/]+sindhu\b|D:[\\/]+SINDHU)", re.I)
SECRET = re.compile(r"((?:token|secret|password|key|dsn|database_url)\s*[=:]\s*)\S+", re.I)


def calls(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                o = json.loads(line)
            except Exception:
                continue
            msg = o.get("message") or {}
            content = msg.get("content")
            if not isinstance(content, list):
                continue
            for c in content:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    inp = c.get("input") or {}
                    cmd = inp.get("command") or inp.get("file_path") or ""
                    yield o.get("timestamp"), c.get("name"), str(cmd)


def main(paths):
    for p in paths:
        hits = 0
        total = 0
        for ts, name, cmd in calls(p):
            total += 1
            if name not in ("Bash", "PowerShell", "bash"):
                continue
            if DELETE.search(cmd) and PATHS.search(cmd):
                hits += 1
                short = SECRET.sub(r"\1<hidden>", cmd.replace("\n", " ; "))
                m = DELETE.search(short)
                s = max(0, m.start() - 60) if m else 0
                print(f"{p[-14:-6]} {ts} {name}: ...{short[s:s + 200]}")
        print(f"## {p[-42:]}: tool calls {total}, delete/move-like calls touching SINDHU paths: {hits}")


if __name__ == "__main__":
    main(sys.argv[1:])
