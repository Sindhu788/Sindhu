"""FD 1A: read-only. Lists tool calls (and user message times) of Claude Code transcripts inside given UTC time windows.
Usage: python scripts/fd/window_calls.py START END file1.jsonl [file2.jsonl ...]   (START/END like 2026-11-21T14:10)
Commands are cut to 130 chars and secret-masked."""
import json
import re
import sys

SECRET = re.compile(r"((?:token|secret|password|key|dsn|database_url)\s*[=:]\s*)\S+", re.I)
start, end = sys.argv[1], sys.argv[2]
for p in sys.argv[3:]:
    n = 0
    with open(p, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                o = json.loads(line)
            except Exception:
                continue
            ts = o.get("timestamp") or ""
            if not (start <= ts[:16] <= end):
                continue
            msg = o.get("message") or {}
            c = msg.get("content")
            if o.get("type") == "user" and isinstance(c, str):
                print(f"{p[-14:-6]} {ts[:19]} USER-MSG {c[:80]!r}")
                n += 1
            if isinstance(c, list):
                for b in c:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        inp = b.get("input") or {}
                        cmd = str(inp.get("command") or inp.get("file_path") or inp.get("description") or "")
                        print(f"{p[-14:-6]} {ts[:19]} {b.get('name')}: {SECRET.sub(r'\1<hidden>', cmd.replace(chr(10), ' ; '))[:130]}")
                        n += 1
    print(f"## {p[-14:-6]}: {n} events in window")
