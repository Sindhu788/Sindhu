"""Grand Phase 2: What-If API (owner only, guests 403, pure replay: no wallet table is touched, rules are range-checked, runs are saved)."""
import pytest

from tests.test_p2_private_access import pa, client, _owner, _guest_login  # noqa: F401


def test_requires_login(client):
    assert client.get("/api/v5/whatif/options").status_code in (401, 403)
    assert client.post("/api/v5/whatif/run", json={}).status_code in (401, 403)


def test_guest_blocked(client, pa):
    _guest_login(client, pa)
    assert client.get("/api/v5/whatif/options").status_code == 403
    assert client.post("/api/v5/whatif/run", json={"rules": {"cooldown": 6}}).status_code == 403
    assert client.get("/api/v5/whatif/runs").status_code == 403
    assert client.get("/api/guest/view").status_code == 200


def test_options_and_run_saved(client):
    h = _owner(client)
    o = client.get("/api/v5/whatif/options").json()
    assert o["paper_only"] is True and o["trades"]["design"] > 0 and "explain" in o
    r = client.post("/api/v5/whatif/run", json={"rules": {"breakeven": {"at_r": 1.0}}, "scope": {"period": "design"}, "name": "t1"}, headers=h)
    assert r.status_code == 200
    d = r.json()
    assert d["scope_trades"] == o["trades"]["design"] and d["paper_only"] is True
    assert d["compare"]["before"]["trades"] > 0 and "after" in d["compare"]
    runs = client.get("/api/v5/whatif/runs").json()["runs"]
    assert any(x["id"] == d["id"] for x in runs)


def test_run_is_deterministic(client):
    h = _owner(client)
    body = {"rules": {"trail_atr": {"after_r": 1.0, "mult": 2.0}}, "scope": {"period": "design"}}
    a = client.post("/api/v5/whatif/run", json=body, headers=h).json()
    b = client.post("/api/v5/whatif/run", json=body, headers=h).json()
    assert a["compare"] == b["compare"]


def test_rules_are_range_checked(client):
    h = _owner(client)
    assert client.post("/api/v5/whatif/run", json={"rules": {"min_rr": 99}}, headers=h).status_code in (400, 422)
    assert client.post("/api/v5/whatif/run", json={"scope": {"strategy": "evil"}}, headers=h).status_code == 400


def test_run_never_touches_wallet(client):
    h = _owner(client)
    from data_engine import storage
    from paper_trading import wallet
    wallet.ensure()

    def snap():
        with storage.get_conn() as c:
            return [c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("wallet_state", "wallet_positions", "wallet_journal")]
    before = snap()
    client.post("/api/v5/whatif/run", json={"rules": {"cooldown": 6}, "scope": {"period": "design"}}, headers=h)
    assert snap() == before


def test_exit_profiles_main_only_none():
    from paper_trading import exit_profiles as E
    assert E.MAIN_ALLOWED == ("none",)
    assert E.allowed_for("MAIN", "none") and not E.allowed_for("MAIN", "breakeven_at_1R") and E.allowed_for("LAB", "breakeven_at_1R")
