"""Master plan V4 D5: one validated config file. Absent or equal to defaults -> identical behaviour; risk values stricter-only; invalid ->
defaults, never a crash; non-default values logged."""
import json
import os

import pytest

from paper_trading import config_v4 as cv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def cfgfile(tmp_path, monkeypatch):
    f = tmp_path / "sindhu_v4.json"
    monkeypatch.setenv("SINDHU_CONFIG_V4", str(f))
    cv._reset_for_tests()

    def write(obj, raw=None):
        f.write_text(raw if raw is not None else json.dumps(obj), encoding="utf-8")
        cv._reset_for_tests()
    yield write
    cv._reset_for_tests()


def test_spec_defaults_equal_the_code_constants():
    from paper_trading import entry_rules_v4 as er, futures_filter as ff, mission, daily_hinglish_report as dr, alerts_v3, ops_watch
    from data_engine import coingecko_client as cg
    d = cv.defaults()
    assert d["mission_target_usd"] == mission.TARGET_USD == dr.MISSION_TARGET_USD
    assert (d["daily_report_hour_pkt"], d["daily_report_minute_pkt"]) == (dr.REPORT_HOUR_PKT, dr.REPORT_MINUTE_PKT)
    assert d["weekly_report_weekday_utc"] == 6 and d["weekly_report_hour_utc"] == alerts_v3.DIGEST_HOUR_UTC
    for k, v in er._DEFAULTS.items():
        assert d[k] == v, k
    assert d["d1_funding_block"] == ff.FUNDING_BLOCK
    assert d["ops_mem_alert_pct"] == d["ops_db_alert_pct"] == ops_watch.ALERT_PCT
    assert d["coingecko_fail_backoff_s"] == cg._FAIL_BACKOFF_S


def test_repo_file_equals_defaults():
    with open(os.path.join(ROOT, "config", "sindhu_v4.json"), encoding="utf-8") as f:
        assert json.load(f) == cv.defaults()


def _behaviour():
    from datetime import datetime, timezone
    from paper_trading import entry_rules_v4 as er, futures_filter as ff, mission, daily_hinglish_report as dr
    out = [er.cooldown_s(tf) for tf in ("1m", "15m", "1h", "4h", "1d", "?")]
    out += [er.x6_factor(datetime(2026, 11, 10, tzinfo=timezone.utc).timestamp(), liq) for liq in (None, 1000, 4999, 5000, 1e9)]
    out += [er.x5_factor({"s": {"status": "DECAY_WARNING"}}, "s"), er.x5_update({}, "s", {"status": "DECAY_WARNING", "recent_pf": 1})]
    out += [mission.target_usd(), ff._block(), dr.report_due(datetime(2026, 11, 10, 18, 29, tzinfo=timezone.utc)),
            dr.report_due(datetime(2026, 11, 10, 18, 30, tzinfo=timezone.utc))]
    return repr(out)


def test_identical_behaviour_absent_vs_default_file(cfgfile):
    absent = _behaviour()
    cfgfile(cv.defaults())
    assert _behaviour() == absent
    assert cv.status()["non_default"] == {} and cv.status()["problems"] == []


@pytest.mark.parametrize("raw", ["{not json", "[1, 2]", "", "null"])
def test_invalid_file_means_defaults_never_crash(cfgfile, raw):
    cfgfile(None, raw=raw)
    assert cv.load() == cv.defaults()


def test_looser_risk_values_rejected_stricter_accepted(cfgfile):
    cfgfile({"mission_target_usd": 10.0, "x6_size_factor": 0.9, "x5_pause_checks": 10, "d1_funding_block": 0.01, "x4_top_n": 50,
             "x2_cooldown_mult": 12, "x4_pump_pct": 25.0, "ops_mem_alert_pct": 70.0, "unknown_key": 1})
    v = cv.load()
    assert v["mission_target_usd"] == 3.0 and v["x6_size_factor"] == 0.5 and v["x5_pause_checks"] == 3
    assert v["d1_funding_block"] == 0.0005 and v["x4_top_n"] == 20
    assert v["x2_cooldown_mult"] == 12 and v["x4_pump_pct"] == 25.0 and v["ops_mem_alert_pct"] == 70.0
    probs = " ".join(cv.status()["problems"])
    assert "mission_target_usd=10.0 is looser" in probs and "x4_top_n=50 is looser" in probs
    from paper_trading import entry_rules_v4 as er
    assert er.cooldown_s("1h") == 12 * 3600                        # the stricter value is really used


def test_wrong_types_and_ranges_use_defaults(cfgfile):
    cfgfile({"daily_report_hour_pkt": 25, "weekly_report_weekday_utc": "sunday", "x5_pause_checks": 2.5, "x6_size_factor": True,
             "coingecko_fail_backoff_s": 10})
    v = cv.load()
    assert v["daily_report_hour_pkt"] == 23 and v["weekly_report_weekday_utc"] == 6 and v["x5_pause_checks"] == 3
    assert v["x6_size_factor"] == 0.5 and v["coingecko_fail_backoff_s"] == 900


def test_neutral_values_accepted_and_used(cfgfile):
    from datetime import datetime, timezone
    from paper_trading import daily_hinglish_report as dr
    cfgfile({"daily_report_hour_pkt": 22, "daily_report_minute_pkt": 0})
    assert dr.report_due(datetime(2026, 11, 10, 17, 0, tzinfo=timezone.utc))          # 22:00 PKT
    assert not dr.report_due(datetime(2026, 11, 10, 16, 59, tzinfo=timezone.utc))


def test_stricter_funding_and_mission_used(cfgfile):
    from paper_trading import futures_filter as ff, mission
    ff._reset_for_tests()
    cfgfile({"d1_funding_block": 0.0003, "mission_target_usd": 2.0})
    ff.refresh(["BTC/USDT"], sources=[("binance", lambda b, d: {"BTC": {"funding": 0.0004, "oi": None}})])
    assert ff.check("BTC/USDT", background=False)[0] is False
    assert mission.target_usd() == 2.0
    ff._reset_for_tests()


def test_non_default_values_are_logged_once(cfgfile, test_db):
    from paper_trading import config_log
    cfgfile({"x6_size_factor": 0.25, "x4_top_n": 99})
    cv.load()
    cv._cache["key"] = None                                         # a re-read must not log the same values again
    cv.load()
    rows = [r for r in config_log.recent_changes(50) if str(r.get("setting_key", "")).startswith("v4.")]
    keys = sorted((r["setting_key"], r["direction"]) for r in rows)
    assert keys == [("v4.x4_top_n", "looser_rejected"), ("v4.x6_size_factor", "stricter")]


def test_weekly_schedule_follows_config(cfgfile, tmp_path, monkeypatch):
    from datetime import datetime, timezone
    from data_engine import config as base_config
    from paper_trading import alerts_v3 as a
    monkeypatch.setattr(base_config, "CONFIG_DIR", str(tmp_path))
    cfgfile({"weekly_report_weekday_utc": 5, "weekly_report_hour_utc": 9})
    sat = datetime(2026, 11, 14, 9, 30, tzinfo=timezone.utc)
    assert a.send_weekly_if_due(lambda t: {"ok": True}, lambda: "x", now=sat)["sent"] is True
