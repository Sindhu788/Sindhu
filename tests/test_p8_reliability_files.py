"""P8 reliability kit: files exist, contain no secret value, JS parses, SQL reads secrets from Vault, Healthchecks helper is safe."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from ops.reliability import healthchecks_ping as H

D = Path(__file__).resolve().parents[1] / "ops" / "reliability"


def test_no_secret_values_in_the_kit():
    for f in D.glob("*"):
        if f.suffix == ".pyc" or f.is_dir():
            continue
        t = f.read_text(encoding="utf-8")
        assert not re.search(r"[0-9a-f]{40,}", t, re.I), f
        assert not re.search(r"https://hc-ping\.com/[0-9a-f-]{20,}", t), f
        assert "eyJ" not in t and "postgres://" not in t and "postgresql://" not in t, f


def test_sql_reads_secrets_from_vault_and_does_not_touch_originals():
    t = (D / "supabase_pg_cron.sql").read_text(encoding="utf-8")
    assert "vault.decrypted_secrets" in t and "<paste" in t
    assert not re.search(r"\b(delete\s+from|truncate|update\s+public|drop\s+table\s+(if\s+exists\s+)?public)", t, re.I)
    assert "cron.schedule('sindhu-scan-trigger'" in t and "'*/5 * * * *'" in t


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_worker_js_parses():
    src = (D / "cloudflare_worker_cron.js").read_text(encoding="utf-8").replace("export default", "var worker =")
    r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0,'utf8'))"], input=src, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "env.SINDHU_CRON_SECRET" in src and "X-Sindhu-Cron" in src


def test_healthchecks_without_url_does_nothing(monkeypatch):
    monkeypatch.delenv("HEALTHCHECKS_PING_URL", raising=False)
    assert H.ping("ok") is False and H.main(["ok"]) == 0


def test_healthchecks_paths_and_failure_never_raises():
    seen = []

    class R:
        def read(self):
            return b"OK"

    def opener(req, timeout):
        seen.append((req.full_url, req.method, req.data))
        return R()
    assert H.ping("fail", "scan error", url="https://example.invalid/abc", opener=opener)
    assert seen[0][0].endswith("/abc/fail") and seen[0][1] == "POST" and seen[0][2] == b"scan error"

    def boom(req, timeout):
        raise OSError("down")
    assert H.ping("ok", url="https://example.invalid/abc", opener=boom) is False
    assert H.ping("bogus", url="https://example.invalid/abc") is False
