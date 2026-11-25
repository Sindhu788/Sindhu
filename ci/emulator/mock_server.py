"""Demo server for the CI emulator gate. Stdlib only. Never talks to the network, never reads a secret.

Answers the mobile API (/api/mobile/v1/...) from the repo's own captured/synthetic fixtures in mobile/test/fixtures, so the app can
pair and load Home without touching the real (production) server. Pair code accepted: 123456 (demo only).

    python ci/emulator/mock_server.py --port 8000 --log out/server.log [--cold SECONDS]

--cold N : for the first N seconds after start every request answers 503 (a sleeping free server). Used to reproduce the splash hang.
The request log keeps only method, path, status and time (no headers, no bodies).
"""
import argparse
import json
import re
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "mobile" / "test" / "fixtures"
PREFIX = "/api/mobile/v1"
START = time.time()
COLD = 0.0
LOG = None


def fixture_map():
    """Reuse the path -> fixture map that the app's own tests use (mobile/test/support.dart)."""
    src = (ROOT / "mobile" / "test" / "support.dart").read_text(encoding="utf-8")
    block = src[src.index("const fixtureByPath"):src.index("};", src.index("const fixtureByPath"))]
    return dict(re.findall(r"'(/[^']*)':\s*'([^']+\.json)'", block))


MAP = fixture_map()


def envelope(data, ok=True, error=None):
    return json.dumps({"ok": ok, "data": data, "error": error, "ts": "2026-11-25T00:00:00Z"})


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):  # silence default logging
        pass

    def _send(self, code, body):
        raw = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
        if LOG:
            LOG.write(f"{time.time() - START:8.2f}s {self.command} {self.path.split('?')[0]} -> {code}\n")
            LOG.flush()

    def _route(self):
        path = self.path.split("?")[0]
        if time.time() - START < COLD:
            return self._send(503, envelope(None, False, "warming"))
        if not path.startswith(PREFIX):
            return self._send(404, envelope(None, False, "not_found"))
        p = path[len(PREFIX):]
        if self.command == "POST":
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n).decode("utf-8", "ignore") if n else ""
            if p == "/pair":
                try:
                    ok = json.loads(body).get("code") == "123456"
                except Exception:
                    ok = False
                if ok:
                    return self._send(200, envelope({"access_token": "demo-access", "refresh_token": "demo-refresh", "issued_at": "2026-11-25T00:00:00Z"}))
                return self._send(403, envelope(None, False, "bad_code"))
            return self._send(200, envelope({}))
        if p == "/alerts":
            return self._send(200, envelope({"open": 0, "items": []}))
        name = MAP.get(p)
        if p.startswith("/positions"):
            name = "positions_status_open.json"
        if name and (FIX / name).exists():
            return self._send(200, (FIX / name).read_text(encoding="utf-8"))
        return self._send(404, envelope(None, False, "not_found"))

    do_GET = _route
    do_POST = _route


def main():
    global COLD, LOG
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--log", default="")
    ap.add_argument("--cold", type=float, default=0.0)
    a = ap.parse_args()
    COLD = a.cold
    LOG = open(a.log, "a", encoding="utf-8") if a.log else None
    srv = ThreadingHTTPServer(("0.0.0.0", a.port), H)
    print(f"demo server on :{a.port} cold={a.cold}s fixtures={len(MAP)}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
