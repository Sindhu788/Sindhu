"""FD (22 Nov 2026): stale daily-data warning + health fact, and the flagged, seal-respecting reader. Synthetic rows, no network."""
from datetime import datetime, timezone

from tests.test_ggm import db  # noqa: F401

NOW = datetime(2026, 11, 22, 10, 0, tzinfo=timezone.utc)


def _seed_fwd(F, days):
    F.ensure()
    with F._G()._conn() as c:
        for d in days:
            c.execute("INSERT INTO research_candles_daily_fwd (exchange, symbol, day, open, high, low, close, volume, fetched_at) "
                      "VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT (exchange, symbol, day) DO NOTHING", ("bitstamp", "BTC", d, 1, 2, .5, 1.5, 1, "t"))


def _seed_sealed(days):
    from paper_trading import grand_risk as G, ggm_history_sync
    ggm_history_sync.ensure()
    with G._conn() as c:
        for d in days:
            c.execute("INSERT INTO research_candles_daily (exchange, symbol, day, open, high, low, close, volume) VALUES (?,?,?,?,?,?,?,?) "
                      "ON CONFLICT (exchange, symbol, day) DO NOTHING", ("bitstamp", "BTC", d, 1, 2, .5, 1.5, 1))


def test_fresh_forward_data_gives_no_warning_and_ok_status(db):
    from paper_trading import ggm_daily_fwd as F
    _seed_fwd(F, ["2026-11-20", "2026-11-21"])
    st = F.status(NOW)
    assert st["ok"] is True and st["newest_day"] == "2026-11-21" and st["age_days"] == 1 and st["stale"] is False
    assert st["live_table"] == "research_candles_daily_fwd" and st["sealed_table_last_day"] == "2026-11-04"
    assert F.stale_warning(NOW) is None


def test_simulated_stale_case_warns_and_flag_can_silence_it(db, monkeypatch):
    from paper_trading import ggm_daily_fwd as F
    _seed_fwd(F, ["2026-11-10", "2026-11-18"])                       # newest = 4 days old on 22 Nov
    w = F.stale_warning(NOW)
    assert w and w["code"] == "daily_data_stale" and w["level"] == "warning" and "2026-11-18" in w["message"] and "Paper only" in w["message"]
    assert F.status(NOW)["stale"] is True
    monkeypatch.setenv("SINDHU_FLAG_FD_DAILY_STALE_WARNING", "off")
    assert F.stale_warning(NOW) is None                                # read-only flag, default ON


def test_banner_and_health_carry_the_stale_flag(db, monkeypatch):
    from paper_trading import ggm_daily_fwd as F, ops_checks, m1_watch
    _seed_fwd(F, ["2026-11-01"])
    monkeypatch.setenv("SINDHU_CLOUD_MODE", "1")
    monkeypatch.setenv("SINDHU_TELEGRAM_DRY_RUN", "1")
    codes = {w["code"] for w in ops_checks.collect_warnings()}
    assert "daily_data_stale" in codes
    h = m1_watch.health()
    assert h["research_daily"]["stale"] is True and h["research_daily"]["live_table"] == "research_candles_daily_fwd"


def test_reader_is_sealed_by_default(db, monkeypatch):
    from paper_trading import ggm_daily_fwd as F
    _seed_sealed(["2026-11-03", "2026-11-04"])
    _seed_fwd(F, ["2026-11-05", "2026-11-06"])
    r = F.read_maintained()
    assert r["forward_included"] is False and [x["day"] for x in r["rows"]] == ["2026-11-03", "2026-11-04"] and "OFF" in r["reason"]


def test_reader_flag_on_but_not_unsealed_still_sealed(db, monkeypatch):
    from paper_trading import ggm_daily_fwd as F
    _seed_sealed(["2026-11-04"])
    _seed_fwd(F, ["2026-11-05"])
    monkeypatch.setenv("SINDHU_FLAG_FD_READ_FORWARD_DAILY", "on")
    monkeypatch.delenv("SINDHU_FRESH_UNSEAL", raising=False)
    r = F.read_maintained()
    assert r["forward_included"] is False and [x["day"] for x in r["rows"]] == ["2026-11-04"] and "sealed" in r["reason"]


def test_reader_flag_on_and_unsealed_unions_without_overlap(db, monkeypatch):
    from paper_trading import ggm_daily_fwd as F, m1_fresh
    _seed_sealed(["2026-11-03", "2026-11-04"])
    _seed_fwd(F, ["2026-11-05", "2026-11-06"])
    monkeypatch.setenv("SINDHU_FLAG_FD_READ_FORWARD_DAILY", "on")
    monkeypatch.setattr(m1_fresh, "unseal_status", lambda: (True, "unsealed for test"))
    r = F.read_maintained()
    assert r["forward_included"] is True and [x["day"] for x in r["rows"]] == ["2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06"]
    assert {x["source"] for x in r["rows"]} == {"sealed_safe", "forward"}
    r2 = F.read_maintained(day_from="2026-11-05")                      # range filter applies to the forward part too
    assert [x["day"] for x in r2["rows"]] == ["2026-11-05", "2026-11-06"]


def test_flag_defaults(db, monkeypatch):
    from paper_trading import grand_risk
    monkeypatch.delenv("SINDHU_FLAG_FD_DAILY_STALE_WARNING", raising=False)
    monkeypatch.delenv("SINDHU_FLAG_FD_READ_FORWARD_DAILY", raising=False)
    assert grand_risk.flag("fd_daily_stale_warning") is True and grand_risk.flag("fd_read_forward_daily") is False
