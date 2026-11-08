import random

from paper_trading import champion_v3 as c


def _trades(mean, n, seed):
    r = random.Random(seed)
    return [{"pnl_pct": r.gauss(mean, 1.0)} for _ in range(n)]


def test_insufficient_data():
    res = c.compare(_trades(0, 99, 1), _trades(5, 150, 2))
    assert res["verdict"] == "INSUFFICIENT_DATA"
    assert res["promotion_allowed_automatically"] is False


def test_challenger_ahead_never_auto_promotes():
    res = c.compare(_trades(0, 150, 1), _trades(1.0, 150, 2), "FRAGILE")
    assert res["verdict"] == "CHALLENGER_AHEAD_AWAITING_OWNER"
    assert res["promotion_allowed_automatically"] is False
    assert any("not ROBUST" in n for n in res["notes"])
    pair = c.new_pair("a", "b", "tighter stop", "2026-01-01")
    assert pair["owner_approved"] is False and pair["book"] == "research"


def test_no_clear_difference_and_champion_ahead():
    assert c.compare(_trades(0, 120, 1), _trades(0, 120, 2))["verdict"] == "NO_CLEAR_DIFFERENCE"
    assert c.compare(_trades(1.0, 120, 1), _trades(0, 120, 2))["verdict"] == "CHAMPION_AHEAD"


def test_roundtrip_and_markdown(tmp_path):
    p = tmp_path / "pairs.json"
    pair = c.new_pair("a", "b", "x", "2026-01-01")
    c.save_pairs(str(p), [pair])
    assert c.load_pairs(str(p)) == [pair]
    assert c.load_pairs(str(tmp_path / "none.json")) == []
    md = c.render_markdown(pair, c.compare([], []))
    assert "INSUFFICIENT_DATA" in md
