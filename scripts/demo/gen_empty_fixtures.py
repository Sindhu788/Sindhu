"""Build the DEMO "empty" API fixtures (offline, developer tool; NOT imported by the demo server).

How: run the REAL cloud app in-process against a brand-new, throw-away, EMPTY SQLite data dir (no DATABASE_URL, no Telegram, no network,
lifespan/schedulers never started), log in with a throw-away account, GET every endpoint the v2 UI calls, and keep only the SHAPE of
each answer (the JSON structure with every number, string and list element removed). The result is what the real code answers when
there is genuinely no data, so the demo UI sees exactly the keys it expects, but contains no value from any real system.

    python scripts/demo/gen_empty_fixtures.py            # writes demo_mirror/fixtures/empty_api.json
    python scripts/demo/gen_empty_fixtures.py --check    # exit 1 if the committed file differs from a fresh build

Nothing here reads D:\\sindhu_keys or any real .env: the data dir and the credentials are random temp values created below."""
import json
import os
import re
import secrets
import shutil
import socket
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "demo_mirror" / "fixtures" / "empty_api.json"
V2 = ROOT / "sindhu_web" / "static" / "js" / "v2"
LEGACY = ROOT / "sindhu_web" / "static" / "js"          # the old dashboard (/legacy): app.js, concepts_page.js, ...

# hermetic environment BEFORE any SINDHU import (same idea as tests/conftest.py)
TMP = tempfile.mkdtemp(prefix="sindhu_demo_fx_")
os.environ["SINDHU_DATA_DIR"] = TMP
for k in list(os.environ):
    if k.startswith(("SUPABASE", "TELEGRAM", "DATABASE_URL", "GROQ", "DASHBOARD_PASSWORD", "BINANCE", "BYBIT", "OKX", "ANTHROPIC")):
        os.environ.pop(k, None)
os.environ["SINDHU_CLOUD_MODE"] = "1"
lib = Path(TMP) / "library"
shutil.copytree(ROOT / "strategies" / "library", lib, dirs_exist_ok=True)
os.environ["SINDHU_STRATEGY_LIBRARY_DIR"] = str(lib)
sys.path.insert(0, str(ROOT))


_real_getaddrinfo = socket.getaddrinfo


def _no_network(host, *a, **k):
    # any exchange / market call fails to resolve instead of returning real data (loopback stays allowed: the event loop needs it)
    if host in (None, "", "localhost", "127.0.0.1", "::1"):
        return _real_getaddrinfo(host, *a, **k)
    raise OSError("network disabled while building demo fixtures")


socket.getaddrinfo = _no_network


def v2_paths():
    paths = set()
    for f in list(V2.glob("*.js")) + list(LEGACY.glob("*.js")):
        text = f.read_text(encoding="utf-8", errors="replace")
        paths |= set(re.findall(r"[\"'`](/api/[A-Za-z0-9_/\.\-]*)", text))
        # pages_ggm.js builds its paths through  const A = p => S2.api("/api/v6/ggm" + p)  ->  A("/edge")
        if "/api/v6/ggm\" + p" in text:
            paths |= {"/api/v6/ggm" + p for p in re.findall(r"\bA\(\s*[\"'`](/[a-zA-Z0-9/_\-]+)", text)}
    return sorted(p for p in paths if p != "/api/token" and not p.startswith("/api/auth/"))


def shape(v):
    """Keep keys and types, drop every value: dict -> same keys; list -> []; str -> ""; number -> 0; bool -> False; None -> None."""
    if isinstance(v, dict):
        return {k: shape(x) for k, x in v.items()}
    if isinstance(v, list):
        return []
    if isinstance(v, bool):
        return False
    if isinstance(v, (int, float)):
        return 0
    if isinstance(v, str):
        return ""
    return None


def main():
    from fastapi.testclient import TestClient
    from data_engine import storage
    from sindhu_web import auth
    import cloud_runtime.app as cloud

    storage.init_db()
    auth.set_credentials("fixture_user", secrets.token_urlsafe(24))
    c = TestClient(cloud.app, raise_server_exceptions=False)
    c.cookies.set(auth.SESSION_COOKIE, auth.create_session())
    out, skipped = {}, {}
    for p in v2_paths():
        probe = p + ("demo" if p.endswith("/") else "")
        box = {}

        def _go(probe=probe, box=box):
            try:
                box["r"] = c.get(probe)
            except Exception as e:                  # noqa: BLE001
                box["e"] = type(e).__name__
        t = threading.Thread(target=_go, daemon=True)
        t.start()
        t.join(8)                                   # an endpoint that waits on a (blocked) exchange is skipped, not waited for
        if t.is_alive():
            skipped[p] = "timeout (needs live market data; hand-written empty shape in demo_mirror/fixtures/overrides.json)"
            continue
        if "e" in box:
            skipped[p] = box["e"]
            continue
        r = box["r"]
        if r.status_code == 200 and "json" in r.headers.get("content-type", ""):
            out[p] = shape(r.json())
        else:
            skipped[p] = r.status_code
    # /api/nav is the page list of the app (labels, icons, groups): a constant of the code, not data, so it is kept as is
    nav = c.get("/api/nav")
    structure = {"/api/nav": nav.json()} if nav.status_code == 200 else {}
    out.pop("/api/nav", None)
    doc = {"_about": "Shapes of the real API answers on an EMPTY database. Built by scripts/demo/gen_empty_fixtures.py. No real values.",
           "endpoints": out, "structure": structure, "skipped": skipped}
    text = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("fixtures up to date" if same else "fixtures DIFFER")
        return 0 if same else 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT} endpoints={len(out)} skipped={len(skipped)}")
    for k, v in sorted(skipped.items()):
        print("  skipped", k, v)
    return 0


if __name__ == "__main__":
    code = 1
    try:
        code = main()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
        sys.stdout.flush()
        os._exit(code)          # leftover worker threads (blocked exchange retries) must not keep the process alive
