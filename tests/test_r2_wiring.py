"""Master plan V3 R2 wired into wallet._decide: high-volatility regime only ever makes the position smaller."""
import pytest

from paper_trading import wallet
from tests.test_wallet_x12_x01 import w, pos, decide  # noqa: F401  (fixtures/helpers reused)


def _risk(w):
    return w.open_positions()[0]["risk_usd"]


def test_high_vol_reduces_risk(w):
    series = [1.0] * 40 + [5.0]                       # latest ATR above every earlier value -> percentile 1.0 > 0.8
    d = decide(w, pos(), atr_daily=series)
    assert d["decision"] == "opened"
    assert abs(_risk(w) - 0.75) < 0.01


def test_no_atr_data_unchanged(w):
    decide(w, pos())
    assert abs(_risk(w) - 1.0) < 0.01


def test_calm_regime_unchanged(w):
    decide(w, pos(), atr_daily=[5.0] * 40 + [1.0])
    assert abs(_risk(w) - 1.0) < 0.01


def test_broken_atr_data_never_larger_or_raises(w):
    d = decide(w, pos(), atr_daily="garbage")
    assert d["decision"] == "opened" and _risk(w) <= 1.0 + 1e-9


def test_factor_clamped_to_one(w, monkeypatch):
    from paper_trading import risk_v3
    monkeypatch.setattr(risk_v3, "vol_regime_factor", lambda s: 3.0)
    decide(w, pos(), atr_daily=[1.0] * 30)
    assert _risk(w) <= 1.0 + 1e-9
