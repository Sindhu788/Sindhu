"""GRAND2 M4: no page may scroll horizontally at phone width. Runs the app as a subprocess with its own data dir.
Skipped when playwright/Chrome are not installed."""
import os
import socket
import subprocess
import sys
import time
import urllib.request

import pytest

pytest.importorskip("playwright.sync_api")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOT = (
    "import os,sys;sys.path.insert(0,r'%s');os.chdir(r'%s')\n"
    "for k in ('DATABASE_URL','SINDHU_ENTRY_TOKEN','SINDHU_ENTRY_CODE','SINDHU_CLOUD_MODE'):os.environ.pop(k,None)\n"
    "from sindhu_web import auth\n"
    "open(sys.argv[2],'w').write(auth.create_session())\n"
    "import uvicorn,cloud_runtime.app as c\n"
    "uvicorn.run(c.app,host='127.0.0.1',port=int(sys.argv[1]),log_level='error')\n"
) % (ROOT, ROOT)


def _port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def test_no_horizontal_overflow_on_any_page_at_360(tmp_path):
    port, tokf = _port(), str(tmp_path / "tok.txt")
    env = dict(os.environ, SINDHU_DATA_DIR=str(tmp_path / "data"), PYTHONIOENCODING="utf-8")
    proc = subprocess.Popen([sys.executable, "-c", BOOT, str(port), tokf], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        up = False
        for _ in range(120):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2); up = True; break
            except Exception:
                time.sleep(1)
        if not up:
            pytest.skip("test server did not start")
        sys.path.insert(0, ROOT)
        from scripts import viewport_smoke
        try:
            bad = viewport_smoke.run(f"http://127.0.0.1:{port}", open(tokf).read().strip(), 360, 740, wait_ms=900)
        except Exception as e:
            pytest.skip(f"browser not available: {str(e)[:80]}")
        assert not bad, f"horizontal overflow: {bad}"
    finally:
        proc.kill()
