import json
from datetime import datetime, timezone

from paper_trading import event_calendar as ec

NOW = datetime(2026, 11, 8, 12, 0, tzinfo=timezone.utc)


def _w(tmp_path, obj):
    p = tmp_path / "ev.json"
    p.write_text(json.dumps(obj), encoding="utf-8")
    return str(p)


def test_missing_file_does_nothing(tmp_path):
    assert ec.check(NOW, str(tmp_path / "none.json")) == (False, "")
    assert "does nothing" in ec.status(NOW, str(tmp_path / "none.json"))["status"]


def test_malformed_file_does_nothing(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("{not json", encoding="utf-8")
    assert ec.check(NOW, str(p)) == (False, "")


def test_empty_list_inactive(tmp_path):
    p = _w(tmp_path, {"source": "x", "last_updated": "2026-11-01", "events": []})
    assert ec.check(NOW, p) == (False, "")
    assert not ec.status(NOW, p)["active"]


def test_stale_list_inactive(tmp_path):
    p = _w(tmp_path, {"source": "x", "last_updated": "2026-01-01",
                      "events": [{"name": "CPI", "time_utc": "2026-11-08T12:10:00Z"}]})
    assert ec.check(NOW, p) == (False, "")
    assert "stale" in ec.status(NOW, p)["status"]


def test_active_in_and_out_of_window(tmp_path):
    p = _w(tmp_path, {"source": "owner", "last_updated": "2026-11-01",
                      "events": [{"name": "CPI", "time_utc": "2026-11-08T12:20:00Z"}]})
    assert ec.check(NOW, p) == (True, "CPI")
    assert ec.check(datetime(2026, 11, 8, 10, 0, tzinfo=timezone.utc), p) == (False, "")
    assert ec.status(NOW, p)["active"]


def test_example_file_is_inactive():
    import os
    ex = os.path.join(os.path.dirname(__file__), "..", "docs", "macro_events_EXAMPLE.json")
    assert ec.check(NOW, ex) == (False, "")
