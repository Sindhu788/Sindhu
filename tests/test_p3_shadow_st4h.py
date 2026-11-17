"""Prompt 3 A5: the 4h strategies are shadow only (journal row, never a wallet position)."""
import numpy as np

from paper_trading import shadow_st4h as S


def test_daily_bias_up_down_and_unknown():
    assert S.daily_bias(np.linspace(100, 200, 120)) is True
    assert S.daily_bias(np.linspace(200, 100, 120)) is False
    assert S.daily_bias(np.linspace(100, 110, 30)) is None


def test_evaluate_only_reports_signal_on_last_closed_bar():
    n = 60
    o = np.full(n, 100.0); h = o + 1; l = o - 1; c = o.copy(); v = np.full(n, 1000.0)
    b = n - 3
    c[b], h[b], v[b] = 104.0, 104.5, 3000.0
    o[b + 1], h[b + 1], l[b + 1], c[b + 1] = 104.0, 105.0, 103.0, 104.5
    o[b + 2], h[b + 2], l[b + 2], c[b + 2] = 104.0, 104.0, 101.2, 102.5
    assert "ST-BR4H" in S.evaluate(o, h, l, c, v)
    assert "ST-BR4H" not in S.evaluate(o[:-1], h[:-1], l[:-1], c[:-1], v[:-1])      # retest bar not closed yet -> nothing


def test_module_never_opens_a_wallet_position():
    src = open(S.__file__, encoding="utf-8").read()
    for word in ("open_position(", "wallet.offer(", "INSERT INTO wallet_positions", "close_position("):
        assert word not in src
    assert src.count('wallet._journal("shadow"') == 1


def test_tick_never_raises(monkeypatch):
    monkeypatch.setattr(S, "check_symbol", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    S.tick(exchange="okx", now=1_800_000_000)
    assert S.last["error"] == "boom"


def test_no_download_when_the_last_closed_candle_was_already_evaluated(monkeypatch):
    import data_engine.resample as rs
    calls = []
    monkeypatch.setattr(rs, "get_ohlcv", lambda *a, **k: calls.append(1) or None)
    now = 1_800_000_000
    S._done.clear()
    assert S.check_symbol("okx", "BTC/USDT", now) == [] and len(calls) == 1          # first look: one read (no data -> nothing)
    S._done["BTC/USDT"] = (now // S.H4_S) * S.H4_S - S.H4_S
    assert S.check_symbol("okx", "BTC/USDT", now + 60) == [] and len(calls) == 1     # same candle: no second read
    S._done.clear()
