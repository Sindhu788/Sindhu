"""Local daily refresh: idempotent, never overwrites, closed days after the seal only, one failing series does not stop the others."""
from datetime import datetime, timezone

from scripts import refresh_daily_parquet as R

NOW = datetime(2026, 11, 24, 3, 0, tzinfo=timezone.utc)


def fake(prices):
    def f(sym, start, end):
        return {d: (p, p + 1, p - 1, p, 10.0) for d, p in prices.items()}
    return f


def test_adds_only_closed_days_after_seal(tmp_path):
    f = fake({"2026-11-04": 1, "2026-11-05": 2, "2026-11-23": 3, "2026-11-24": 4})     # seal day, ok, ok, today (not closed)
    rep = R.run(tmp_path, {"x": f}, majors=("BTC",), now=NOW)
    assert rep["added"] == {"x:BTC": 2}
    assert sorted(R.read_series(tmp_path / "x_BTC.csv")) == ["2026-11-05", "2026-11-23"]


def test_idempotent_and_never_overwrites(tmp_path):
    R.run(tmp_path, {"x": fake({"2026-11-05": 2})}, majors=("BTC",), now=NOW)
    before = (tmp_path / "x_BTC.csv").read_text()
    rep = R.run(tmp_path, {"x": fake({"2026-11-05": 999, "2026-11-06": 5})}, majors=("BTC",), now=NOW)   # changed price for an existing day
    assert rep["added"]["x:BTC"] == 1
    rows = R.read_series(tmp_path / "x_BTC.csv")
    assert float(rows["2026-11-05"]["close"]) == 2.0 and "2026-11-06" in rows          # existing day untouched
    rep2 = R.run(tmp_path, {"x": fake({"2026-11-05": 999, "2026-11-06": 5})}, majors=("BTC",), now=NOW)
    after = (tmp_path / "x_BTC.csv").read_text()
    assert rep2["added"]["x:BTC"] == 0 and after.count("2026-11-06") == 1 and before.splitlines()[1] in after


def test_one_failing_series_does_not_stop_others(tmp_path):
    def bad(sym, s, e):
        raise OSError("down")
    rep = R.run(tmp_path, {"a": bad, "b": fake({"2026-11-23": 1})}, majors=("BTC", "ETH"), now=NOW)
    assert set(rep["errors"]) == {"a:BTC", "a:ETH"} and rep["added"]["b:ETH"] == 1


def test_freshness_rule(tmp_path):
    assert R.freshness(tmp_path, "2026-11-24")["stale"] is True                      # empty store
    R.run(tmp_path, {"x": fake({"2026-11-23": 1})}, majors=("BTC",), now=NOW)
    assert R.freshness(tmp_path, "2026-11-24") == {"newest": "2026-11-23", "age_days": 1, "stale": False}
    assert R.freshness(tmp_path, "2026-11-27")["stale"] is True                      # 4 days old


def test_no_database_or_secret_imports():
    import re
    src = open(R.__file__, encoding="utf-8").read()
    imports = " ".join(re.findall(r"^\s*(?:import|from)\s+\S+", src, re.M))
    for bad in ("supabase", "psycopg", "sqlite3", "grand_risk"):
        assert bad not in imports
    assert "DATABASE_URL" not in src and "TELEGRAM" not in src
