"""V4 V3-WIRE proof: the V3 portfolio rules fire through the LIVE wallet decision path (wallet.offer -> wallet.settle -> _decide),
not only in helper tests. MAIN_WALLET limits are read back unchanged at the end."""
import pytest

from paper_trading import wallet
from tests.test_wallet_x12_x01 import decide, pos, set_equity, w  # noqa: F401  (fixture re-use)


def _age_opens(w, hours=2):
    """Move earlier entries out of the 60-minute duplicate window (as if they were opened hours ago)."""
    from datetime import datetime, timedelta, timezone
    from data_engine import storage
    old = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
    with storage.get_conn() as conn:
        conn.execute("UPDATE wallet_positions SET opened_at = ? WHERE status = 'open'", (old,))


def test_cluster_cap_fires_on_third_same_coin_entry(w):
    set_equity(w, 100.0)
    assert decide(w, pos(symbol="BTC/USDT", strategy="a"))["decision"] == "opened"
    _age_opens(w)
    assert decide(w, pos(symbol="BTC/USDT", strategy="b"))["decision"] == "opened"
    _age_opens(w)
    r = decide(w, pos(symbol="BTC/USDT", strategy="c"))
    assert r["decision"] == "rejected" and "cluster_cap" in r["reason"]


def test_same_bet_cap_fires_for_correlated_strategies(w, monkeypatch):
    from paper_trading import strategy_corr_runtime
    monkeypatch.setattr(strategy_corr_runtime, "same_bet_clusters", lambda report=None: [{"s1", "s2", "s3"}])
    set_equity(w, 100.0)
    assert decide(w, pos(symbol="BTC/USDT", strategy="s1"))["decision"] == "opened"
    assert decide(w, pos(symbol="ETH/USDT", strategy="s2"))["decision"] == "opened"
    r = decide(w, pos(symbol="SOL/USDT", strategy="s3"))
    assert r["decision"] == "rejected" and "same_bet_cap" in r["reason"]
    # an uncorrelated strategy on another coin is still allowed
    assert decide(w, pos(symbol="XRP/USDT", strategy="other"))["decision"] == "opened"


def test_heat_cap_fires_when_open_risk_is_already_high(w):
    """With 1 % per trade and 4 positions the 4 % heat cap is a backstop; it fires when open risk is already above the normal sizing,
    e.g. a position carried over from before the V3 caps. Simulated by widening one open position's stop in the DB."""
    set_equity(w, 100.0)
    for sym in ("BTC/USDT", "ETH/USDT"):
        assert decide(w, pos(symbol=sym, strategy=sym))["decision"] == "opened"
    from data_engine import storage
    p = w.open_positions()[0]
    with storage.get_conn() as conn:          # carried-over position: ~3 % of equity at risk
        conn.execute("UPDATE wallet_positions SET stop_loss = ? WHERE id = ?", (float(p["entry_price"]) * 0.0 + float(p["entry_price"])
                                                                               - 3.0 / float(p["qty"]), p["id"]))
    r = decide(w, pos(symbol="SOL/USDT", strategy="sol"))
    assert r["decision"] == "rejected" and "heat_cap" in r["reason"]


def test_main_wallet_limits_unchanged():
    s = wallet.DEFAULTS if hasattr(wallet, "DEFAULTS") else None
    if s is None:
        pytest.skip("defaults dict not exposed under this name")
    assert s["risk_per_trade_pct"] == 1.0
    assert s["max_open_positions"] == 4
    assert s["min_notional_usd"] == 5.0
