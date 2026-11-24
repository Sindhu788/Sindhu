"""P7: Lab bina fee persistence + owner-only API + research wallets list (MAIN never listed, guests 403, MAIN data untouched)."""
import datetime as dt
import json

import pytest

from tests.test_p2_private_access import pa, client, _owner, _guest_login  # noqa: F401

NOW = dt.datetime(2026, 11, 24, 12, 0)


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("SINDHU_DATA_DIR", str(tmp_path))
    from paper_trading import config_v4, wallet, multi_wallet
    config_v4._reset_for_tests()
    wallet.ensure()
    multi_wallet.ensure()
    yield
    config_v4._reset_for_tests()


def off(i, sid="S1", sym="BTC", entry=100.0, stop=98.0):
    return {"id": i, "strategy_id": sid, "symbol": sym, "side": "long", "entry": entry, "stop": stop}


def test_store_roundtrip_keeps_balances_and_trades(env):
    from paper_trading import lab_nofee_store as S
    assert S.offer_and_save(off("a"), NOW)["COMBINED"] == "opened"
    S.close_and_save("a", 104.0, NOW + dt.timedelta(hours=1))
    b = S.load()
    assert b.combined.balance == pytest.approx(102.0) and len(b.combined.closed) == 1
    assert b.strategies["S1"].closed[0]["closed"] == NOW + dt.timedelta(hours=1)      # datetime survives JSON
    v = S.view(NOW + dt.timedelta(hours=2))
    assert v["combined"]["trades"] == 1 and v["label"].startswith("Lab, bina fee") and v["scanner_hook_wired"] is False
    assert v["strategies"][0]["tier"] == "abhi kam data"


def test_store_touches_only_lab_nofee_tables(env):
    from data_engine import storage
    from paper_trading import lab_nofee_store as S, multi_wallet as M
    before = M._rows("SELECT * FROM wallets ORDER BY id")
    S.offer_and_save(off("a"), NOW)
    assert M._rows("SELECT * FROM wallets ORDER BY id") == before
    with storage.get_conn() as c:
        assert c.execute("SELECT COUNT(*) FROM lab_nofee_settings").fetchone()[0] >= 1


def test_set_config_all_or_nothing(env):
    from paper_trading import lab_nofee_store as S
    cfg, errs = S.set_config({"risk_per_trade": 2})
    assert not errs and cfg["risk_per_trade"] == 2.0
    cfg, errs = S.set_config({"risk_per_trade": 3, "max_notional": 99999})
    assert errs and S.load().cfg.risk_per_trade == 2.0


def test_api_owner_only_and_config_flow(env, client, pa):
    h = _owner(client)
    r = client.get("/api/p7/lab-nofee", headers=h)
    assert r.status_code == 200 and r.json()["paper_only"] is True
    assert client.post("/api/p7/lab-nofee/config", json={"changes": {"risk_per_trade": 2}}, headers=h).status_code == 400    # no confirm
    r = client.post("/api/p7/lab-nofee/config", json={"changes": {"risk_per_trade": 2}, "confirm": True}, headers=h)
    assert r.status_code == 200 and r.json()["config"]["risk_per_trade"] == 2.0
    assert client.post("/api/p7/lab-nofee/config", json={"changes": {"risk_per_trade": 999}, "confirm": True}, headers=h).status_code == 400
    assert client.get("/api/p7/lab-nofee", headers=h).json()["config"]["risk_per_trade"] == 2.0


def test_research_wallets_list_excludes_main_and_tags_profit_loss(env, client, pa):
    from paper_trading import multi_wallet as M
    M.create_wallet("Lab one", 100, [sorted(M.known_strategy_ids())[0]])
    h = _owner(client)
    d = client.get("/api/p7/research-wallets", headers=h).json()
    assert d["count"] >= 1 and all(w["id"] != "MAIN_WALLET" for w in d["wallets"])
    assert all(w["tag"] in ("profit", "loss", "flat") and w["epoch"] == 1 for w in d["wallets"])
    assert "MAIN_WALLET" in d["label"]


def test_guest_gets_403(env, client, pa):
    _guest_login(client, pa)
    for p in ("/api/p7/lab-nofee", "/api/p7/research-wallets"):
        assert client.get(p).status_code == 403, p
    assert client.post("/api/p7/lab-nofee/config", json={"changes": {}, "confirm": True}).status_code == 403
