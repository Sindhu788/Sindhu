"""Master plan V4 R1/R2: engine conventions (next-open fills, costs, no lookahead, lockbox), strategies, Monte Carlo, prereg ids."""
import numpy as np
import pytest

from data_platform import lockbox_v3, monte_carlo_v4
from research.r1 import engine as E, prereg as PR, strategies as S


def _panel(T=400, J=3, seed=1, drift=0.0):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(drift + rng.normal(0, 0.02, (T, J)), axis=0))
    o = np.vstack([c[:1], c[:-1]])                       # open = previous close
    h, l = np.maximum(o, c) * 1.01, np.minimum(o, c) * 0.99
    qv = np.full((T, J), 500e6)
    days = E.ms("2018-01-01") + np.arange(T, dtype="int64") * E.DAY_MS
    syms = ["BTCUSDT"] + [f"C{j}USDT" for j in range(1, J)]
    return E.Panel(days, syms, o, h, l, c, qv)


def test_fill_is_next_open_and_costs_are_charged():
    p = _panel()
    w = np.zeros(p.c.shape)
    w[100:, 0] = 0.5                                      # decided at close 100 -> bought at open 101
    sim = E.simulate(p, w, "hold", eval_start_idx=1)
    pos = sim["positions"][0]
    assert pos["entry_t"] == 101 and pos["entry_price"] == p.o[101, 0]
    assert pos["exit_kind"] == "close" and pos["exit_t"] == len(p.days) - 1          # final liquidation at the last close
    rate = E.FEE + 0.0005
    assert sim["costs"] == pytest.approx(pos["costs"]) and pos["costs"] > 0
    expected = 1 - 0.5 - 0.5 * rate + 0.5 * (p.c[-1, 0] / p.o[101, 0]) * (1 - rate)
    assert sim["equity"][-1] == pytest.approx(expected, rel=1e-9)


def test_no_trades_before_eval_start_and_no_leverage():
    p = _panel(J=3)
    w = np.full(p.c.shape, 0.9)                           # asks for 270 % gross
    sim = E.simulate(p, w, "hold", eval_start_idx=200)
    assert min(x["entry_t"] for x in sim["positions"]) == 200
    assert np.nanmax(sim["gross"]) <= 1.0 + 1e-9
    assert np.all(sim["equity"][:200] == 1.0)


def test_signals_do_not_look_ahead():
    p = _panel(seed=4)
    q = _panel(seed=4)
    q.c[300:] *= 3.0                                       # change the future only
    q.h[300:] *= 3.0
    for f in (lambda x: S.donchian(x, 20, 10)[0], lambda x: S.tsmom(x, 30, 0.5)[0], lambda x: S.ensemble(x, 0.5)[0],
              lambda x: S.regime_alone(x, 150, 0.0)[0], lambda x: S.xsmom(x, 28, 2)[0]):
        a, b = f(p)[:300], f(q)[:300]
        assert np.array_equal(np.nan_to_num(a, nan=-9), np.nan_to_num(b, nan=-9))


def test_regime_filter_is_off_until_the_average_is_warm():
    p = _panel(T=400, drift=0.01)                          # strong uptrend -> on as soon as warm
    r = S.btc_regime(p, 200, 0.0)
    assert r[:199].sum() == 0 and r[250] == 1.0


def test_donchian_state_enters_on_breakout_and_exits_on_low():
    p = _panel(T=60, J=1)
    p.c[:] = 100.0; p.h[:] = 101.0; p.l[:] = 99.0; p.o[:] = 100.0
    p.c[30] = 105.0                                       # breakout above the 20-day high
    p.c[40] = 95.0                                        # breakdown below the 10-day low
    st = S.donchian_state(p, 20, 10)[:, 0]
    assert st[29] == 0 and st[30] == 1 and st[39] == 1 and st[40] == 0


def test_xsmom_holds_top_and_rebalances_weekly():
    p = _panel(T=300, J=6, seed=2)
    w, mode = S.xsmom(p, 28, 3)
    assert mode == "rebalance"
    rows = ~np.isnan(w).all(axis=1)
    assert all(E.weekday(int(d)) == 6 for d in p.days[rows])
    assert np.allclose(np.nansum(w[rows][-5:], axis=1), 1.0)


def test_low_liquidity_costs_more():
    p = _panel(T=60, J=2)
    p.qv[:, 1] = 5e6
    s = E.slippage(p)
    assert s[50, 0] == 0.0005 and s[50, 1] == 0.0020 and s[5, 0] == 0.0020   # unknown (no 30-day history) -> worst tier


def test_loader_refuses_the_lockbox():
    with pytest.raises(lockbox_v3.LockboxAccessError):
        E.load_panel(symbols=["BTCUSDT"], end_ms=lockbox_v3.LOCKBOX_START_MS + 5 * E.DAY_MS)
    assert E.EVAL_END_MS + E.DAY_MS == lockbox_v3.LOCKBOX_START_MS


def test_monte_carlo_reports_ruin_and_worst_drawdown():
    rng = np.random.default_rng(0)
    c = rng.normal(0.002, 0.05, 300)
    r = monte_carlo_v4.reshuffle(c, n=2000)
    assert r["available"] and r["n"] == 2000 and 0 <= r["risk_of_ruin_pct"] <= 100
    assert r["worst_drawdown_95_pct"] >= r["median_drawdown_pct"] > 0
    assert monte_carlo_v4.reshuffle([0.01] * 5)["available"] is False
    bad = monte_carlo_v4.reshuffle([-0.2] * 20 + [0.1] * 20, n=500)
    assert bad["risk_of_ruin_pct"] > 0


def test_prereg_ids_unique_and_counted():
    tests = PR.all_tests()
    ids = [PR.test_id(f, k) for f, k, _ in tests]
    assert len(ids) == len(set(ids)) == 43
    assert PR.config_hash() == PR.config_hash()


def test_register_all_is_idempotent(tmp_path):
    p = str(tmp_path / "reg.json")
    assert PR.register_all("abc1234", register_path=p) == 43
    assert PR.register_all("abc1234", register_path=p) == 0


# ---------------------------------------------------------------- X1 exit overlays
from research.r1 import exits as X, x1 as X1


def _flat_panel(T=80):
    p = _panel(T=T, J=1)
    p.c[:] = 100.0; p.o[:] = 100.0; p.h[:] = 101.0; p.l[:] = 99.0      # ATR14 = 2
    return p


def test_trailing_stop_exits_and_blocks_reentry():
    p = _flat_panel()
    p.c[30:40, 0] = np.linspace(100, 120, 10); p.h[30:40, 0] = p.c[30:40, 0] + 1; p.l[30:40, 0] = p.c[30:40, 0] - 1
    p.c[40:] = 105.0; p.h[40:] = 106.0; p.l[40:] = 104.0                # drop of 15 > 3 x ATR (ATR includes the drop day)
    base = np.zeros((80, 1)); base[20:, 0] = 0.1
    w, red = X.apply(p, base, "trail", 3.0)
    assert w[20, 0] == 0.1 and w[40, 0] == 0.0 and w[60, 0] == 0.0        # exited, and not re-bought while the base stays on
    base[65, 0] = 0.0
    w, _ = X.apply(p, base, "trail", 3.0)
    assert w[66, 0] == 0.1                                               # base reset -> may enter again


def test_time_stop_and_partial_take_profit():
    p = _flat_panel()
    base = np.zeros((80, 1)); base[20:, 0] = 0.1
    w, _ = X.apply(p, base, "time", 10)
    assert w[29, 0] == 0.1 and w[30, 0] == 0.0                           # no progress after 10 candles
    p.c[30:] = 105.0                                                     # +1R with k = 2 (R = 4)
    p.c[50:] = 99.0                                                      # below break-even -> rest exits
    w, red = X.apply(p, base, "partial", 2.0)
    assert red[30, 0] == 0.5 and w[49, 0] == 0.1 and w[50, 0] == 0.0
    sim = E.simulate(p, w, "hold", eval_start_idx=1, reduce=red)
    assert len(sim["positions"]) == 1 and sim["positions"][0]["exit_t"] == 51


def test_x1_grid_counts():
    f = X1.families()
    assert len(f) == 6 and sum(len(s["grid"]) for s in f.values()) == 108
