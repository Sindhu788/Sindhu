"""Master plan V3 X09: tools/capacity_check.py re-prices recorded trades under the X02 slippage model (reporting only)."""
import json

from tools import capacity_check as cc


def _job(tmp, sid, trades):
    d = tmp / sid
    d.mkdir()
    (d / "a.json").write_text(json.dumps({"strategy_id": sid, "status": "DONE",
                                          "result": {"trades": [{"symbol": "XUSDT", "entry_price": 100.0, "exit_price": 100.0 * (1 + r / 100)} for r in trades]}}))


def test_capacity_drops_with_size_and_none_without_edge(tmp_path, monkeypatch):
    _job(tmp_path, "ST_GOOD", [3.0, 3.0, -1.0, 3.0])
    _job(tmp_path, "ST_BAD", [-1.0, 0.1, -0.5])
    monkeypatch.setattr(cc, "avg_1m_dollar_volume", lambda daily, sym, bars=90: 100000.0)
    rows = {r["strategy"]: r for r in cc.run(str(tmp_path), "ignored")}
    assert rows["ST_BAD"]["capacity_usd"] is None
    assert rows["ST_GOOD"]["capacity_usd"] is not None and 10 <= rows["ST_GOOD"]["capacity_usd"] < max(cc.SIZES)
    monkeypatch.setattr(cc, "avg_1m_dollar_volume", lambda daily, sym, bars=90: 1000.0)
    small = {r["strategy"]: r for r in cc.run(str(tmp_path), "ignored")}["ST_GOOD"]["capacity_usd"]
    assert small is None or small < rows["ST_GOOD"]["capacity_usd"]


def test_unknown_volume_is_reported_not_guessed(tmp_path, monkeypatch):
    _job(tmp_path, "ST_X", [5.0, 5.0])
    monkeypatch.setattr(cc, "avg_1m_dollar_volume", lambda daily, sym, bars=90: None)
    r = cc.run(str(tmp_path), "ignored")[0]
    assert r["capacity_usd"] is None and r["note"] == "volume unknown"
