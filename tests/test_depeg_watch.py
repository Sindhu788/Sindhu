import time
import types
from datetime import datetime, timedelta, timezone

from paper_trading import depeg_watch as dw, risk_v3

T0 = datetime(2026, 11, 8, 12, 0, tzinfo=timezone.utc)


def _fresh(monkeypatch):
    monkeypatch.setattr(dw, "GUARD", risk_v3.DepegGuard())
    monkeypatch.setattr(dw, "_alert", lambda t: alerts.append(t))
    alerts.clear()


alerts = []


def test_fetch_ok_and_missing():
    c = types.SimpleNamespace(get_tickers=lambda q: {"USDCUSDT": {"price": 0.9990}})
    assert dw.fetch_price(c) == (0.999, None)
    c2 = types.SimpleNamespace(get_tickers=lambda q: {})
    assert dw.fetch_price(c2)[0] is None


def test_fetch_exception_and_timeout():
    def boom(q):
        raise RuntimeError("x")
    assert dw.fetch_price(types.SimpleNamespace(get_tickers=boom)) == (None, "RuntimeError")
    c = types.SimpleNamespace(get_tickers=lambda q: time.sleep(1))
    p, e = dw.fetch_price(c, timeout_s=0.05)
    assert p is None and e == "timeout"


def test_depeg_pauses_alerts_and_resumes(monkeypatch):
    _fresh(monkeypatch)
    dw.observe(1.0, T0)
    assert not dw.is_paused()
    dw.observe(0.98, T0 + timedelta(minutes=1))
    assert dw.is_paused() and len(alerts) == 1
    dw.observe(0.999, T0 + timedelta(minutes=2))
    assert dw.is_paused()
    dw.observe(0.999, T0 + timedelta(minutes=20))
    assert not dw.is_paused()


def test_failed_fetch_keeps_state_and_refresh_never_raises(monkeypatch):
    _fresh(monkeypatch)
    dw.observe(None, T0, error="timeout")
    assert not dw.is_paused()
    dw.refresh(client=types.SimpleNamespace(get_tickers=lambda q: 1 / 0), force=True)
    assert not dw.is_paused()
    assert dw.status()["paused"] is False
