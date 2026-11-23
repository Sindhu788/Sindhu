"""Master plan V4 O1: engine auto-resume after restart, deliberate Stop stays stopped, kill switch always wins."""
from unittest.mock import MagicMock

import pytest

from data_engine import config as base_config
from paper_trading import engine_autoresume as ar


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(base_config, "CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("SINDHU_SAFE_START", raising=False)
    yield


def _engine(running=False):
    e = MagicMock()
    e.is_running.return_value = running
    return e


def test_decide_rules():
    on = {"engine_enabled": True, "engine_enabled_at": "2026-11-08T10:00:00+00:00"}
    assert ar.decide(on, {"active": False})[0] is True
    assert ar.decide({"engine_enabled": False}, {"active": False})[0] is False
    assert ar.decide(on, {"active": True})[0] is False                              # kill switch wins
    assert ar.decide(on, {"active": False}, maintenance_active=True)[0] is False
    assert ar.decide(on, {"active": False}, safe_start=True)[0] is False
    # kill switch cleared AFTER the last Start: a human must press Start again
    assert ar.decide(on, {"active": False, "deactivated_at": "2026-11-08T11:00:00+00:00"})[0] is False
    # cleared BEFORE the last Start: resume
    assert ar.decide(on, {"active": False, "deactivated_at": "2026-11-08T09:00:00+00:00"})[0] is True
    # Start saved before timestamps existed: old behaviour (resume), the kill switch is not active
    assert ar.decide({"engine_enabled": True}, {"active": False, "deactivated_at": "2026-11-08T09:00:00+00:00"})[0] is True


def test_resume_after_start_and_stays_off_after_stop(test_db):
    ar.record_desired(True, "test")
    e = _engine()
    assert ar.resume_on_startup(log=lambda m: None, engine_obj=e) == "started"
    e.start.assert_called_once()
    ar.record_desired(False, "test")
    e2 = _engine()
    assert ar.resume_on_startup(log=lambda m: None, engine_obj=e2) == "stay_off"
    e2.start.assert_not_called()


def test_active_kill_switch_never_overridden(test_db):
    from paper_trading import kill_switch
    ar.record_desired(True, "test")
    from data_engine import storage
    storage.activate_kill_switch("test", "pytest", False, "2026-11-08T12:00:00+00:00")
    e = _engine()
    assert ar.resume_on_startup(log=lambda m: None, engine_obj=e) == "stay_off"
    e.start.assert_not_called()
    assert kill_switch.is_active()


def test_unreadable_database_retries_and_never_starts_on_doubt(test_db, monkeypatch):
    ar.record_desired(True, "test")
    from paper_trading import kill_switch
    calls = {"n": 0}
    real = kill_switch.status

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("db waking up")
        return real()
    monkeypatch.setattr(kill_switch, "status", flaky)
    e = _engine()
    res = ar.resume_on_startup(log=lambda m: None, engine_obj=e, delays=(0, 0, 0), sleep=lambda s: None, background=False)
    assert res == "started" and calls["n"] == 3
    e.start.assert_called_once()


def test_start_refused_is_not_retried(test_db):
    ar.record_desired(True, "test")
    e = _engine()
    e.start.side_effect = RuntimeError("Kill switch is active")
    assert ar.resume_on_startup(log=lambda m: None, engine_obj=e, delays=(0,), sleep=lambda s: None, background=False) == "stay_off"
    assert e.start.call_count == 1


def test_stop_endpoint_persists_even_when_already_stopped(test_db):
    from fastapi import HTTPException
    from paper_trading import config as pt_config
    from paper_trading.engine import engine
    from sindhu_web.api import paper_trading as api
    ar.record_desired(True, "test")
    assert not engine.is_running()
    with pytest.raises(HTTPException):
        api.stop_engine()
    s = pt_config.load()
    assert s["engine_enabled"] is False and s["engine_enabled_by"] == "dashboard" and s["engine_enabled_at"]
