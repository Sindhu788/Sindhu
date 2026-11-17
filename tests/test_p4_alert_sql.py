"""Prompt 4 B1: the hourly 'Win-rate decay sweep error: SyntaxError ... strategy_id IS <id>' on Postgres.
"IS <value>" is valid only for NULL. get_recent_paper_alert must use = for a value and IS NULL only for None."""
import re
from datetime import datetime, timezone

from data_engine import storage


def test_value_uses_equals_never_is(tmp_path, monkeypatch):
    seen = []
    real = storage.get_conn

    class Spy:
        def __init__(self, c): self.c = c
        def __enter__(self): self.conn = self.c.__enter__(); return self
        def __exit__(self, *a): return self.c.__exit__(*a)
        def execute(self, sql, params=()):
            seen.append(sql); return self.conn.execute(sql, params)
    monkeypatch.setattr(storage, "get_conn", lambda *a, **k: Spy(real(*a, **k)))
    storage.get_recent_paper_alert("win_rate_decay", "abc123", "2000-01-01T00:00:00+00:00")
    storage.get_recent_paper_alert("win_rate_decay", None, "2000-01-01T00:00:00+00:00")
    assert len(seen) == 2
    assert not re.search(r"IS\s+(\?|%s|')", seen[0]), seen[0]          # no value after IS
    assert "strategy_id = ?" in seen[0]
    assert "strategy_id IS NULL" in seen[1]


def test_alert_lookup_matches_by_strategy():
    now = datetime.now(timezone.utc).isoformat()
    storage.create_paper_alert("win_rate_decay", "stratP4", "Name", "msg", "warning", now)
    assert storage.get_recent_paper_alert("win_rate_decay", "stratP4", "2000-01-01T00:00:00+00:00") is True
    assert storage.get_recent_paper_alert("win_rate_decay", "other", "2000-01-01T00:00:00+00:00") is False
