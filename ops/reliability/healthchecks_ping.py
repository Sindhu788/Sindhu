"""Healthchecks.io ping helper (watchdog: if the pings stop, Healthchecks tells the owner). No secret in the code.

    HEALTHCHECKS_PING_URL=<your check's ping URL>  python ops/reliability/healthchecks_ping.py [start|ok|fail] [short message]

The URL is read from the environment variable HEALTHCHECKS_PING_URL (set in .env.master or the Windows task). Without it the script
does nothing and exits 0 (never breaks a job). It never prints the URL. Message text is cut to 200 characters."""
import os
import sys
import urllib.request

KINDS = {"ok": "", "start": "/start", "fail": "/fail"}


def ping(kind="ok", message="", url=None, opener=urllib.request.urlopen, timeout=10):
    base = (url if url is not None else os.environ.get("HEALTHCHECKS_PING_URL", "")).strip()
    if not base or kind not in KINDS:
        return False
    data = message[:200].encode("utf-8") if message else None
    try:
        req = urllib.request.Request(base.rstrip("/") + KINDS[kind], data=data, method="POST" if data else "GET")
        opener(req, timeout=timeout).read()
        return True
    except Exception:                                  # a failed ping must never break the job it watches
        return False


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    kind = a[0] if a else "ok"
    ok = ping(kind, " ".join(a[1:]))
    print(f"healthchecks ping {kind}: {'sent' if ok else 'not sent (no URL set or unreachable)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
