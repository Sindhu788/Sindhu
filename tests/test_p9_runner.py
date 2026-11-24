"""P9 runner: no-look-ahead, equality with NX construction, trailing-exit behaviour, macro lags, counter consistency, prereg guard. Synthetic data only."""
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("pandas")
from research.nx import run_nx as NX          # noqa: E402
from research.p9 import run_p9 as R9          # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def panel(n=900, coins=("BTC", "ETH", "AAA", "BBB", "CCC", "DDD"), seed=3):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n, freq="D")
    close = pd.DataFrame({c: 100 * np.exp(np.cumsum(rng.normal(0.0005, 0.03, n))) for c in coins}, index=idx)
    opn = close.shift(1).fillna(close.iloc[0])
    qv = pd.DataFrame({c: rng.uniform(5e7, 9e7, n) for c in coins}, index=idx)
    return {"close": close, "open": opn, "quote_volume": qv, "high": close, "low": close, "volume": qv}


def mask_all(P):
    return pd.DataFrame(True, index=P["close"].index, columns=P["close"].columns)


def test_candidate_count_matches_counter():
    assert len(R9.NEW) == 14 and len(set(R9.NEW)) == 14
    c = json.load(open(os.path.join(ROOT, "docs", "research", "TRIAL_COUNTER.json")))
    assert c["entries"][-1]["added"] == 14 and c["total"] == 87 + 14 == R9.N_TRIALS
    assert c["total"] == c["baseline"]["n"] + sum(e["added"] for e in c["entries"])


def test_construction_equals_nx_p1():
    P = panel()
    m = mask_all(P)
    a = NX.p1_targets(P, m)
    b = R9.targets_from_signal(P, R9.donchian_signal(P["close"]), m)
    pd.testing.assert_frame_equal(a, b)


def test_gate_matches_nx_gate():
    P = panel()
    m = mask_all(P)
    g = P["close"]["BTC"] > P["close"]["BTC"].rolling(50).mean()
    pd.testing.assert_frame_equal(NX.p1_targets(P, m, gate=g), R9.targets_from_signal(P, R9.donchian_signal(P["close"]), m, gate=g))


def test_trailing_exit_holds_longer_than_midpoint_on_a_spike_then_dip():
    idx = pd.date_range("2021-01-01", periods=80, freq="D")
    px = np.r_[np.full(30, 100.0), np.linspace(100, 200, 20), np.linspace(200, 170, 10), np.full(20, 170.0)]
    C = pd.DataFrame({"X": px}, index=idx)
    trail = R9.donchian_trail_pos(C, 10, 0.25)["X"]
    mid = NX.donchian_pos(C, 10)["X"]
    assert trail.sum() >= mid.sum() and trail.iloc[45] == 1.0
    # 25 % trailing stop from peak 200 is 150: a fall to 170 never exits
    assert trail.iloc[-1] == 1.0
    tight = R9.donchian_trail_pos(C, 10, 0.05)["X"]
    assert tight.iloc[-1] == 0.0


def test_trailing_stop_exits_on_missing_close():
    idx = pd.date_range("2021-01-01", periods=40, freq="D")
    px = np.r_[np.full(15, 100.0), np.linspace(101, 130, 15), [np.nan] * 5, np.full(5, 130.0)]
    pos = R9.donchian_trail_pos(pd.DataFrame({"X": px}, index=idx), 5, 0.3)["X"]
    assert pos.iloc[30] == 0.0


def test_a_series_do_not_look_ahead():
    P = panel()
    m = mask_all(P)
    full, _ = R9.build_new(P, None, m, macro=False)
    cut = 500
    P2 = {k: v.iloc[:cut + 1] for k, v in P.items()}
    part, _ = R9.build_new(P2, None, m.iloc[:cut + 1], macro=False)
    for n in ("A1_30", "A1_90", "A1_180", "A1_ENS", "A2", "A3", "B_25", "D1", "E1"):
        a = full[n][0].iloc[:cut + 1].to_numpy()
        b = part[n][0].to_numpy()
        np.testing.assert_allclose(a, b, atol=1e-12, err_msg=n)


def test_macro_values_are_only_used_after_the_publication_lag(tmp_path):
    idx = pd.date_range("2020-06-01", "2021-06-30", freq="D")
    d = tmp_path / "WALCL.csv"
    obs = pd.date_range("2019-01-02", "2021-06-30", freq="7D")
    vals = np.r_[np.full(60, 100.0), np.full(len(obs) - 60, 200.0)]
    pd.DataFrame({"observation_date": obs.strftime("%Y-%m-%d"), "WALCL": vals}).to_csv(d, index=False)
    ks = R9.known_series(str(d), 2, idx)
    jump = obs[60]                                    # first observation with value 200
    assert ks.loc[jump + pd.Timedelta(days=1)] == 100.0     # published only on +2 days
    assert ks.loc[jump + pd.Timedelta(days=2)] == 200.0
    pd.DataFrame({"observation_date": ["2020-01-01"], "M2SL": ["."]}).to_csv(tmp_path / "M2SL.csv", index=False)
    g = R9.macro_gate("C1", idx, str(tmp_path))
    assert g.dtype == bool and len(g) == len(idx)


def test_missing_macro_file_means_blocked_not_fabricated(monkeypatch, tmp_path):
    monkeypatch.setattr(R9, "MACRO_DIR", str(tmp_path))
    monkeypatch.setattr(R9, "macro_gate", lambda kind, idx, folder=str(tmp_path): R9.known_series(os.path.join(folder, "nope.csv"), 2, idx))
    P = panel(n=300)
    new, blocked = R9.build_new(P, None, mask_all(P))
    assert set(blocked) == {"C1", "C2"} and "C1" not in new and "D1" in new


def test_funding_gate_rules():
    idx = pd.date_range("2022-01-01", periods=30, freq="D")
    assert R9.funding_gate(None, idx).all()
    F = pd.DataFrame({f"c{i}": np.full(30, 0.001) for i in range(6)}, index=idx)
    g = R9.funding_gate(F, idx)
    assert g.iloc[3] and not g.iloc[20]               # early NaN -> open, later mean 0.1 %/day -> blocked
    F4 = F.iloc[:, :4]
    assert R9.funding_gate(F4, idx).all()             # fewer than 5 coins -> open


def test_e1_weekly_and_bounded():
    P = panel()
    t, sun = R9.e1_targets(P, mask_all(P))
    assert t.sum(axis=1).max() <= 1.0 + 1e-12
    chg = t.diff().abs().sum(axis=1) > 0
    assert (chg & ~sun).sum() == 0


def test_prereg_guard_refuses_changed_file(tmp_path):
    repo = tmp_path / "r"
    (repo / "docs").mkdir(parents=True)
    pr = repo / "docs" / "p.md"
    pr.write_text("one\n")
    sha = repo / "docs" / "p.sha256"
    import hashlib
    sha.write_text(hashlib.sha256(b"one\n").hexdigest() + "  docs/p.md\n")
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "-c", "user.email=a@b", "-c", "user.name=t", "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "-c", "user.email=a@b", "-c", "user.name=t", "commit", "-qm", "x"], check=True)
    assert R9.check_prereg(str(pr), str(sha), str(repo))["sha256"]
    pr.write_text("two\n")
    with pytest.raises(SystemExit):
        R9.check_prereg(str(pr), str(sha), str(repo))


def test_fast_ret_equals_engine_and_fast_random_timing_equals_nx():
    from research.p12 import engine as E
    P = panel(n=700)
    m = mask_all(P)
    T = NX.p1_targets(P, m)
    reb = pd.Series(True, index=P["close"].index)
    for band in (0.0, 0.01):
        eng = E.simulate(P["open"], T, reb, "2020-03-01", "2021-10-30", E.BASE_COST, band=band)["ret"].to_numpy()
        fast = R9.fast_ret(P["open"], T, reb, "2020-03-01", "2021-10-30", E.BASE_COST, band=band)
        np.testing.assert_allclose(fast, eng, atol=1e-12, rtol=0)
    win = ("2020-03-01", "2021-10-30")
    a = NX.random_timing(P, T, reb, 0.01, win, 0.4, 0.3, n=6)
    b = R9.fast_random_timing(P, T, reb, 0.01, win, 0.4, 0.3, n=6)
    for k in ("sharpe_pctile", "total_pctile"):
        assert a[k] == b[k]
    assert abs(a["sharpe_p95"] - b["sharpe_p95"]) < 1e-9
