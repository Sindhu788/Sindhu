"""Grand Phase 3: limits (ceilings, confirmation, change log), multiple wallets (isolation, MAIN gates intact, LAB cannot touch MAIN cash), migration, guest blocked."""
import json
import subprocess
import sys
import os

import pytest

from tests.test_p2_private_access import pa, client, _owner, _guest_login  # noqa: F401

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("SINDHU_DATA_DIR", str(tmp_path))
    from paper_trading import config_v4, wallet, multi_wallet
    config_v4._reset_for_tests()
    wallet.ensure()
    multi_wallet.ensure()
    yield
    config_v4._reset_for_tests()


def _sid():
    from paper_trading import multi_wallet as M
    return sorted(M.known_strategy_ids())[0]


def _pos(sid, sym="BTC/USDT", entry=100.0, stop=96.0, target=112.0, tf="4h", i="R1"):
    return {"id": i, "strategy_id": sid, "symbol": sym, "entry_price": entry, "stop_loss": stop, "take_profit": target, "timeframe": tf, "direction": "long", "exchange": "binance"}


# ---------------------------------------------------------------- limits: hard floors / ceilings, confirmation, log
def test_confirmation_required_and_no_change_without_it(env):
    from paper_trading import limits_v5 as L
    before = L.get_limits("MAIN_WALLET")
    with pytest.raises(PermissionError):
        L.set_limits("MAIN_WALLET", {"max_open_positions": 2}, confirm=False)
    assert L.get_limits("MAIN_WALLET") == before


def test_ceilings_and_floors_enforced_lab(env):
    from paper_trading import limits_v5 as L, multi_wallet as M
    w = M.create_wallet("Lab one", 100, [_sid()])
    for key, bad in (("risk_per_trade_pct", 50), ("max_open_positions", 500), ("fee_pct", 0.01), ("slippage_pct", 0.0), ("min_net_rr", 1.0)):
        with pytest.raises(ValueError):
            L.set_limits(w["id"], {key: bad}, confirm=True)


def test_main_gates_stricter_only(env):
    from paper_trading import limits_v5 as L, config_v4
    with pytest.raises(ValueError):
        L.set_limits("MAIN_WALLET", {"min_net_rr": 1.5}, confirm=True)       # looser than Prompt 1 (2.0): refused
    r = L.set_limits("MAIN_WALLET", {"min_net_rr": 2.5}, confirm=True)
    assert r["changed"]["min_net_rr"][1] == 2.5 and config_v4.get("p1_min_net_rr") == 2.5
    L.reset_defaults("MAIN_WALLET", confirm=True)
    assert config_v4.get("p1_min_net_rr") == 2.0


def test_change_log_has_old_and_new(env):
    from data_engine import storage
    from paper_trading import limits_v5 as L, multi_wallet as M
    w = M.create_wallet("Lab log", 100, [_sid()])
    old = L.get_limits(w["id"])["max_open_positions"]
    L.set_limits(w["id"], {"max_open_positions": old - 1 if old > 1 else 1, "risk_per_trade_pct": 0.5}, confirm=True)
    rows = storage.list_config_changes(50, f"wallet:{w['id']}:risk_per_trade_pct")
    assert rows and json.loads(rows[0]["new_value"]) == 0.5 and rows[0]["confirmed"]


def test_all_or_nothing(env):
    from paper_trading import limits_v5 as L, multi_wallet as M
    w = M.create_wallet("Lab aon", 100, [_sid()])
    before = L.get_limits(w["id"])
    with pytest.raises(ValueError):
        L.set_limits(w["id"], {"risk_per_trade_pct": 0.5, "max_open_positions": 9999}, confirm=True)
    assert L.get_limits(w["id"]) == before


def test_reset_to_defaults(env):
    from paper_trading import limits_v5 as L, multi_wallet as M
    w = M.create_wallet("Lab rst", 100, [_sid()])
    dflt = L.get_limits(w["id"])
    L.set_limits(w["id"], {"risk_per_trade_pct": 0.5}, confirm=True)
    L.reset_defaults(w["id"], confirm=True)
    assert L.get_limits(w["id"]) == dflt


# ---------------------------------------------------------------- settings isolation, LAB cannot affect MAIN
def test_lab_settings_isolated_from_main_and_other_lab(env):
    from paper_trading import limits_v5 as L, multi_wallet as M
    a, b = M.create_wallet("Lab A", 100, [_sid()]), M.create_wallet("Lab B", 100, [_sid()])
    main_before = L.get_limits("MAIN_WALLET")
    b_before = L.get_limits(b["id"])
    L.set_limits(a["id"], {"risk_per_trade_pct": 0.5}, confirm=True)
    assert L.get_limits("MAIN_WALLET") == main_before and L.get_limits(b["id"]) == b_before


def test_lab_trade_does_not_move_main_cash(env):
    from paper_trading import multi_wallet as M, wallet
    w = M.create_wallet("Lab cash", 1000, [_sid()])
    snap = M.main_snapshot()
    M.on_offer(_pos(_sid()))
    assert M.main_snapshot() == snap
    s = M.summary(w["id"])
    assert s["type"] == "LAB" and s["start_balance"] == 1000
    M.on_research_close(_pos(_sid()), 105.0, "take_profit")
    assert M.main_snapshot() == snap


def test_lab_refusals_are_journaled_with_code(env):
    from paper_trading import multi_wallet as M
    w = M.create_wallet("Lab why", 1000, [_sid()])
    M.on_offer(_pos(_sid(), tf="5m"))
    d = M.dashboard(w["id"])
    assert "timeframe" in (d.get("why_not_taken") or {})


def test_main_wallet_cannot_be_deleted_or_created(env):
    from paper_trading import multi_wallet as M
    with pytest.raises(Exception):
        M.archive_wallet("MAIN_WALLET")
    with pytest.raises(ValueError):
        M.create_wallet("MAIN", 100, [])


def test_main_exit_profile_only_none(env):
    from paper_trading import multi_wallet as M
    with pytest.raises(Exception):
        M.set_exit_profile("MAIN_WALLET", "breakeven_at_1R")


def test_main_gates_still_enforced_in_offer(env):
    """A LAB wallet existing changes nothing for MAIN: the Prompt 1 gate values are still the defaults."""
    from paper_trading import config_v4, multi_wallet as M
    M.create_wallet("Lab gates", 100, [_sid()])
    assert config_v4.get("p1_min_net_rr") == 2.0 and config_v4.get("main_wallet_allowed_timeframes") == ["4h", "1d"]
    assert config_v4.get("p1_wallet_pause_pf_below") == 0.9


# ---------------------------------------------------------------- API: guest blocked, owner works, confirmation
def test_api_guest_blocked(client, pa):
    _guest_login(client, pa)
    for path in ("/api/v5/wallets", "/api/v5/wallets/MAIN_WALLET", "/api/v5/wallets/MAIN_WALLET/limits", "/api/v5/strategies", "/api/v5/exit-profiles"):
        assert client.get(path).status_code == 403, path
    assert client.post("/api/v5/wallets", json={"name": "Lab x", "start_balance": 100}).status_code == 403
    assert client.post("/api/v5/wallets/MAIN_WALLET/limits", json={"changes": {"max_open_positions": 1}, "confirm": True}).status_code == 403
    assert client.get("/api/guest/view").status_code == 200


def test_api_requires_login(client):
    assert client.get("/api/v5/wallets").status_code in (401, 403)


def test_api_owner_flow(client):
    h = _owner(client)
    d = client.get("/api/v5/wallets").json()
    assert d["count"] >= 1 and d["main"][0]["type"] == "MAIN" and d["paper_only"] is True
    sid = client.get("/api/v5/strategies").json()["strategies"][0]["id"]
    r = client.post("/api/v5/wallets", json={"name": "Lab-api", "start_balance": 250, "strategies": [sid]}, headers=h)
    assert r.status_code == 200, r.text
    wid = r.json()["wallet"]["id"]
    assert client.get(f"/api/v5/wallets/{wid}").json()["type"] == "LAB"
    # no confirmation -> refused and unchanged
    assert client.post(f"/api/v5/wallets/{wid}/limits", json={"changes": {"risk_per_trade_pct": 0.5}}, headers=h).status_code == 400
    ok = client.post(f"/api/v5/wallets/{wid}/limits", json={"changes": {"risk_per_trade_pct": 0.5}, "confirm": True}, headers=h)
    assert ok.status_code == 200 and ok.json()["changed"]["risk_per_trade_pct"][1] == 0.5
    assert client.post(f"/api/v5/wallets/{wid}/limits", json={"changes": {"risk_per_trade_pct": 99}, "confirm": True}, headers=h).status_code == 400
    assert client.post(f"/api/v5/wallets/{wid}/pause", json={}, headers=h).json()["wallet"]["status"] == "paused"
    assert client.post("/api/v5/wallets/MAIN_WALLET/exit-profile", json={"profile": "breakeven_at_1R"}, headers=h).status_code == 400
    assert client.post("/api/v5/wallets/MAIN_WALLET/archive", json={"confirm": True}, headers=h).status_code in (400, 404)


# ---------------------------------------------------------------- migration: additive, MAIN totals identical, rollback
def test_migration_and_rollback_leave_main_identical(tmp_path):
    envv = dict(os.environ, SINDHU_DATA_DIR=str(tmp_path))
    py = sys.executable
    r1 = subprocess.run([py, "scripts/grand_phase3_migrate.py", "migrate"], cwd=ROOT, env=envv, capture_output=True, text=True, timeout=300)
    assert r1.returncode == 0 and "IDENTICAL" in r1.stdout, r1.stdout + r1.stderr
    r2 = subprocess.run([py, "scripts/grand_phase3_migrate.py", "backup", str(tmp_path / "bk")], cwd=ROOT, env=envv, capture_output=True, text=True, timeout=300)
    assert r2.returncode == 0 and (tmp_path / "bk" / "wallet_state.json").exists()
    r3 = subprocess.run([py, "scripts/grand_phase3_migrate.py", "rollback"], cwd=ROOT, env=envv, capture_output=True, text=True, timeout=300)
    assert r3.returncode == 0 and "UNCHANGED" in r3.stdout, r3.stdout + r3.stderr
