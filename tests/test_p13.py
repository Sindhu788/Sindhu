import json
import pandas as pd
import pytest
from paper_trading import p13_shadow as sh


def _st(cap):
    return {"cash": float(cap), "qty": {"BTC": 0.0, "ETH": 0.0}, "fees": 0.0, "traded": 0.0}


def test_min_notional_blocks_tiny_order():
    st, tr = sh.execute(_st(100), {"BTC": 100000.0, "ETH": 3000.0}, {"BTC": 0.04, "ETH": 0.0})   # $4 < $5
    assert tr == [] and st["cash"] == 100.0


def test_lot_size_and_fee_arithmetic():
    st, tr = sh.execute(_st(1000), {"BTC": 100000.0, "ETH": 3000.0}, {"BTC": 0.5, "ETH": 0.0})
    q = tr[0]["qty"]
    assert q == pytest.approx(round(q / 1e-5) * 1e-5)
    notional = q * 100000.0 * 1.0005
    assert st["cash"] == pytest.approx(1000 - notional * 1.001)
    assert q * 100000 <= 500 + 1e-6


def test_band_skips_small_rebalance_and_exit_sells_all():
    st, _ = sh.execute(_st(1000), {"BTC": 100000.0, "ETH": 3000.0}, {"BTC": 0.5, "ETH": 0.0})
    st2, tr = sh.execute(st, {"BTC": 100000.0, "ETH": 3000.0}, {"BTC": 0.47, "ETH": 0.0})      # 3% drift < 5% band
    assert tr == []
    st3, tr = sh.execute(st2, {"BTC": 100000.0, "ETH": 3000.0}, {"BTC": 0.0, "ETH": 0.0})
    assert tr and st3["qty"]["BTC"] == pytest.approx(0, abs=1e-5)


def test_targets_match_frozen_p12_code_and_no_lookahead():
    from research.p12 import strategies as S
    import numpy as np
    idx = pd.date_range("2025-01-01", periods=400)
    rng = np.random.default_rng(3)
    cl = pd.DataFrame({a: 100 * np.exp(np.cumsum(rng.normal(0.001, 0.03, 400))) for a in ("BTC", "ETH")}, index=idx)
    tw, last = sh.target_weights(cl)
    w, _ = S.s_a({"close": cl}, 60, vt=True)
    assert tw["SAVT"]["BTC"] == pytest.approx(w.at[last, "BTC"])
    tw2, _ = sh.target_weights(cl.iloc[:300])
    w2, _ = S.s_a({"close": cl.iloc[:300]}, 60, vt=True)
    assert tw2["SAVT"]["ETH"] == pytest.approx(w2.iloc[-1]["ETH"])


def test_run_daily_idempotent_and_record_only(tmp_path, monkeypatch):
    from data_engine import storage
    import sqlite3
    db = str(tmp_path / "t.db")
    from contextlib import contextmanager

    @contextmanager
    def conn():
        c = sqlite3.connect(db)
        try:
            yield c
            c.commit()
        finally:
            c.close()
    monkeypatch.setattr(sh, "_conn", conn)
    from datetime import datetime, timezone
    import numpy as np
    now = datetime(2026, 11, 19, 3, 0, tzinfo=timezone.utc)
    idx = pd.date_range(end="2026-11-18", periods=400)
    cl = pd.DataFrame({a: 100 + np.arange(400) * 1.0 for a in ("BTC", "ETH")}, index=idx)
    fetch = lambda: (cl, {"BTC": 500.0, "ETH": 500.0}, "2026-11-19")
    assert sh.run_daily(now, fetch)["status"] == "recorded"
    assert sh.run_daily(now, fetch)["status"] == "done"
    h = sh.history()
    assert len(h) == 6 and all(len(v) == 1 for v in h.values())
    assert sh.run_daily(datetime(2026, 11, 19, 0, 1, tzinfo=timezone.utc), fetch)["status"] in ("done", "too_early")


def test_lab_route_registered_in_cloud_app_and_blocked_for_anonymous():
    from fastapi.testclient import TestClient
    from cloud_runtime.app import app
    c = TestClient(app)
    assert c.get("/api/p13/lab").status_code in (401, 403)
    assert c.get("/api/p13/zzz").status_code == 404
