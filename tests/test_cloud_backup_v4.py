"""Master plan V4 A2: laptop backup task - fake export, restore test with per-table counts, temp folder removed, rotation, no secrets."""
import importlib.util
import io
import json
import os
import zipfile
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PW = "very-secret-pass-987"


def _mod():
    spec = importlib.util.spec_from_file_location("cloud_backup_v4", os.path.join(ROOT, "ops", "windows_tasks", "cloud_backup_v4.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _fake_zip(tables, lie=None):
    buf = io.BytesIO()
    counts = {k: len(v) for k, v in tables.items()}
    if lie:
        counts.update(lie)
    with zipfile.ZipFile(buf, "w") as z:
        for name, rows in tables.items():
            z.writestr(f"{name}.jsonl", "".join(json.dumps(r) + "\n" for r in rows))
        z.writestr("manifest.json", json.dumps({"row_counts": counts, "skipped": {}}))
    return buf.getvalue()


TABLES = {"wallet_journal": [{"id": 1, "pnl": 0.5}, {"id": 2, "pnl": -0.2}], "paper_strategy_config": [{"strategy_id": "s1", "enabled": 1}],
          "paper_scan_log": []}
ENV = {"SINDHU_MONITOR_USER": "owner", "SINDHU_MONITOR_PASSWORD": PW}


def test_backup_saves_restores_and_cleans_temp(tmp_path, capsys):
    m = _mod()
    seen = {}

    def fetch(base, user, pw):
        seen.update(base=base, user=user, pw_ok=(pw == PW))
        return _fake_zip(TABLES)
    now = datetime(2026, 11, 9, 22, 30, tzinfo=timezone.utc)
    code, dest = m.run("https://example.invalid", str(tmp_path), keep=8, env=ENV, cred_reader=lambda: None, fetch=fetch, now=now)
    assert code == 0 and seen["pw_ok"] and seen["user"] == "owner"
    assert os.path.basename(dest) == "20261109T223000Z"
    chk = json.load(open(os.path.join(dest, "restore_check.json"), encoding="utf-8"))
    assert chk["ok"] and chk["tables"] == 3 and chk["rows"] == 3 and chk["mismatches"] == [] and chk["temp_deleted"]
    assert chk["per_table"]["wallet_journal"] == {"expected": 2, "restored": 2}
    assert chk["time"] == "2026-11-09 22:30 UTC (03:30 PKT)" and chk["login_source"] == "env"
    assert os.path.exists(os.path.join(dest, "cloud_export.zip.sha256"))
    out = capsys.readouterr().out
    everything = out + "".join(open(os.path.join(r, f), encoding="utf-8", errors="ignore").read()
                               for r, _, fs in os.walk(tmp_path) for f in fs if not f.endswith(".zip"))
    assert PW not in everything                                       # password never in output, log or check file
    assert "BACKUP_LOG.md" in os.listdir(tmp_path)


def test_restore_mismatch_fails(tmp_path):
    m = _mod()
    code, dest = m.run("x", str(tmp_path), env=ENV, cred_reader=lambda: None,
                       fetch=lambda *a: _fake_zip(TABLES, lie={"wallet_journal": 5}))
    chk = json.load(open(os.path.join(dest, "restore_check.json"), encoding="utf-8"))
    assert code == 1 and not chk["ok"] and chk["mismatches"] == ["wallet_journal"]


def test_rotation_keeps_newest_and_ignores_other_folders(tmp_path):
    m = _mod()
    (tmp_path / "keep_me_not_a_stamp").mkdir()
    base = datetime(2026, 11, 1, 3, 30, tzinfo=timezone.utc)
    for i in range(4):
        m.run("x", str(tmp_path), keep=2, env=ENV, cred_reader=lambda: None, fetch=lambda *a: _fake_zip(TABLES),
              now=base + timedelta(days=7 * i))
    stamps = sorted(d for d in os.listdir(tmp_path) if m.STAMP_RE.match(d))
    assert stamps == ["20261115T033000Z", "20261122T033000Z"]
    assert (tmp_path / "keep_me_not_a_stamp").is_dir()


def test_no_login_exits_2_without_download(tmp_path):
    m = _mod()
    called = []
    code, dest = m.run("x", str(tmp_path), env={}, cred_reader=lambda: None, fetch=lambda *a: called.append(1))
    assert code == 2 and dest is None and not called


def test_credential_manager_used_when_env_missing():
    m = _mod()
    assert m.get_login({}, lambda: ("owner", PW))[2] == "credential-manager"
    assert m.get_login(ENV, lambda: ("x", "y"))[2] == "env"
    assert m.get_login({}, lambda: ("owner", "")) is None


def test_export_failure_is_logged_without_body(tmp_path):
    m = _mod()

    def boom(*a):
        raise RuntimeError("sign-in failed (HTTP 401)")
    code, dest = m.run("x", str(tmp_path), env=ENV, cred_reader=lambda: None, fetch=boom)
    log = open(tmp_path / "BACKUP_LOG.md", encoding="utf-8").read()
    assert code == 1 and dest is None and "HTTP 401" in log and PW not in log


def test_install_tasks_points_weekly_backup_at_v4_script():
    txt = open(os.path.join(ROOT, "ops", "windows_tasks", "install_tasks.cmd"), encoding="utf-8").read()
    line = [l for l in txt.splitlines() if 'SINDHU\\Weekly backup' in l and l.startswith("schtasks")][0]
    assert "cloud_backup_v4.py" in line and "SINDHU_MONITOR_PASSWORD" not in txt
