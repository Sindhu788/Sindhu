"""Task Login V3 STEP 1: start the LOCAL app with clear feedback (stdlib only).

Why: the old D:\\sindhu_runtime\\start_local.cmd sent every line to server.log and had the browser turned off, so the owner saw an
empty terminal window for about a minute (cold start imports pandas etc.) and nothing opened.

What this does:
- refuses to start a second copy: if http://127.0.0.1:8420/health already answers it just opens the browser;
- if port 8420 is taken by something else it says so in plain words;
- the local app always runs on the local SQLite file: DATABASE_URL is removed from the child's environment, so a Neon URL
  (or Neon being down / over quota) can never stop the laptop app from starting (set SINDHU_LOCAL_ALLOW_POSTGRES=1 to opt out);
- safe mode is forced (no paper engine, no schedulers, no Telegram, public signals blocked), exactly like before;
- prints "SINDHU running at http://127.0.0.1:8420" and opens the browser once /health answers;
- if the app stops or never answers, it reads the new part of server.log and prints the reason in plain words.

Usage: D:\\sindhu_venv_stable\\Scripts\\python.exe tools\\start_local.py [--app-dir D:\\sindhu_clean] [--log D:\\sindhu_runtime\\server.log]
Stop: Ctrl+C in this window, or D:\\sindhu_runtime\\stop_local.cmd."""
import argparse
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

PORT = 8420
URL = f"http://127.0.0.1:{PORT}"
READY_TIMEOUT_S = 240

SAFE_ENV = {   # forced: the laptop app must never trade, schedule or publish
    "SINDHU_SAFE_START": "1",
    "SINDHU_OPEN_BROWSER": "0",          # this launcher opens it, after the app really answers
    "SINDHU_PUBLIC_SIGNAL_OWNER": "disabled",
    "SINDHU_TELEGRAM_DRY_RUN": "1",
}
DEFAULT_ENV = {
    "SINDHU_DATA_DIR": "D:/sindhu/data",
    "SINDHU_STRATEGY_LIBRARY_DIR": "D:/sindhu_runtime/strategy_library",
}


def child_env(base=None):
    env = dict(os.environ if base is None else base)
    dropped = False
    if env.get("SINDHU_LOCAL_ALLOW_POSTGRES") != "1":
        for k in ("DATABASE_URL", "TEST_DATABASE_URL"):
            if env.pop(k, None) is not None:
                dropped = True
    for k, v in DEFAULT_ENV.items():
        env.setdefault(k, v)
    env.update(SAFE_ENV)
    return env, dropped


def health(timeout=3):
    try:
        with urllib.request.urlopen(URL + "/health", timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None


def port_busy():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)
    try:
        return s.connect_ex(("127.0.0.1", PORT)) == 0
    finally:
        s.close()


# (regex on the log text, plain-words reason). First match wins, so the most specific ones come first.
_REASONS = [
    (r"No module named '([\w\.]+)'",
     "A Python package is missing: {0}. The venv D:\\sindhu_venv_stable is incomplete (see docs/RUNBOOK.md, local start)."),
    (r"WinError 10048|address already in use|Only one usage of each socket address",
     f"Port {PORT} is already used by another program. Run D:\\sindhu_runtime\\stop_local.cmd, then start again."),
    (r"exceeded the (?:data transfer |compute time )?quota|could not connect to server|psycopg2\.OperationalError",
     "The app tried to use the cloud database (Neon) and could not reach it. The local app should use SQLite: "
     "remove DATABASE_URL from this computer's environment, or do not set SINDHU_LOCAL_ALLOW_POSTGRES."),
    (r"database is locked",
     "The local database file is locked by another SINDHU process. Run D:\\sindhu_runtime\\stop_local.cmd, then start again."),
    (r"PermissionError|Access is denied",
     "Windows refused access to a file the app needs (another program may have it open, or antivirus blocked it)."),
    (r"SyntaxError",
     "The app code has a syntax error (a bad update). Use the last good commit (docs/ROLLBACK.md)."),
    (r"MemoryError",
     "The computer ran out of memory while starting the app. Close other programs and try again."),
]


def explain(log_text, exit_code=None):
    """Plain-words reason for a failed start, from the new part of server.log."""
    for pattern, msg in _REASONS:
        m = re.search(pattern, log_text or "", re.IGNORECASE)
        if m:
            return msg.format(*m.groups())
    last = [ln.strip() for ln in (log_text or "").splitlines() if ln.strip()]
    err = next((ln for ln in reversed(last) if re.search(r"Error|Exception", ln)), None)
    if err:
        return "The app stopped with this error: " + err[:300]
    if exit_code is not None:
        return f"The app stopped (exit code {exit_code}) without writing an error. See the log file."
    return "The app did not answer in time. See the log file."


def read_from(path, offset):
    try:
        with open(path, "rb") as f:
            f.seek(offset)
            return f.read().decode("utf-8", "replace")
    except OSError:
        return ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--app-dir", default=r"D:\sindhu_clean")
    ap.add_argument("--log", default=r"D:\sindhu_runtime\server.log")
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args(argv)
    try:   # show every line at once, also when the window output is redirected
        sys.stdout.reconfigure(line_buffering=True)
    except Exception:
        pass

    h = health()
    if h and h.get("status") == "ok":
        print(f"SINDHU running at {URL}  (it was already running)")
        if not a.no_browser:
            webbrowser.open(URL)
        return 0
    if port_busy():
        print(f"Cannot start: port {PORT} is used by another program (it is not answering like SINDHU).")
        print("Fix: run D:\\sindhu_runtime\\stop_local.cmd, or restart the computer, then start again.")
        return 2
    main_py = os.path.join(a.app_dir, "web_main.py")
    if not os.path.exists(main_py):
        print(f"Cannot start: {main_py} was not found. The app folder is missing or moved.")
        return 2

    env, dropped = child_env()
    if dropped:
        print("Note: DATABASE_URL is set on this computer; the local app ignores it and uses the local SQLite file.")
    os.makedirs(os.path.dirname(a.log) or ".", exist_ok=True)
    offset = os.path.getsize(a.log) if os.path.exists(a.log) else 0
    out = open(a.log, "ab")
    proc = subprocess.Popen([sys.executable, "web_main.py"], cwd=a.app_dir, env=env, stdout=out, stderr=subprocess.STDOUT)
    print("Starting SINDHU (safe mode, local database). The first start can take about 1 minute", end="", flush=True)
    t0 = time.time()
    ready = False
    while time.time() - t0 < READY_TIMEOUT_S:
        if proc.poll() is not None:
            break
        if health():
            ready = True
            break
        print(".", end="", flush=True)
        time.sleep(2)
    print()
    if not ready:
        code = proc.poll()
        if code is None:
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        print("SINDHU did NOT start.")
        print("Reason: " + explain(read_from(a.log, offset), code))
        print(f"Full log: {a.log}")
        return 1
    print(f"SINDHU running at {URL}")
    print("Keep this window open while you use SINDHU. Close it (or press Ctrl+C) to stop the app.")
    if not a.no_browser:
        webbrowser.open(URL)
    try:
        code = proc.wait()
    except KeyboardInterrupt:
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        print("SINDHU stopped.")
        return 0
    print("SINDHU stopped unexpectedly.")
    print("Reason: " + explain(read_from(a.log, offset), code))
    print(f"Full log: {a.log}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
