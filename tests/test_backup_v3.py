"""Master plan V3 X18: the export needs a session, never contains secrets, and restores with matching row counts."""
import importlib.util
import io
import os
import zipfile

from fastapi.testclient import TestClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _tool(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tools", f"{name}.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_export_requires_login_has_no_secrets_and_restores(test_db, monkeypatch, tmp_path):
    from sindhu_web import security, auth
    monkeypatch.setattr(security, "_is_lan_client", lambda h: True)
    import cloud_runtime.app as cloud
    c = TestClient(cloud.app, follow_redirects=False)
    assert c.get("/api/backup/export").status_code == 401                          # signed out
    auth.set_credentials("sindhu", "account-pass-123")
    from data_engine import storage
    storage.save_paper_strategy_config("s1", True, 5, [], [], "2026-11-08T00:00:00+00:00")
    assert c.post("/api/auth/login", json={"username": "sindhu", "password": "account-pass-123"}).status_code == 200
    r = c.get("/api/backup/export")
    assert r.status_code == 200 and r.headers["content-type"] == "application/zip"
    z = zipfile.ZipFile(io.BytesIO(r.content))
    names = set(z.namelist())
    assert "manifest.json" in names and "paper_strategy_config.jsonl" in names
    assert not any(n.startswith(("auth_", "telegram_retry")) for n in names)
    blob = b"".join(z.read(n) for n in names).lower()
    assert b"account-pass-123" not in blob and b"password_hash" not in blob
    p = tmp_path / "e.zip"
    p.write_bytes(r.content)
    res = _tool("restore_test").restore(str(p), str(tmp_path / "restore.sqlite"))
    assert res["paper_strategy_config"] == (1, 1) and all(a == b for a, b in res.values())
