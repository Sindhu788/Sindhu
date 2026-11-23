"""GRAND2 Part F: real-money meter, why-not-taken, coin cards, probation, marks, Telegram E, guest/QA access."""
import pytest
from tests.test_p2_private_access import pa, client, _owner  # noqa: F401


def test_meter_is_mostly_red_and_exact(test_db):
    from paper_trading import g2_features as G
    m = G.real_money_meter()
    assert m["total"] == 8 and m["ready"] is False and m["green"] < 8
    ids = {c["id"] for c in m["conditions"]}
    assert ids == {"months", "pf", "drawdown", "forward", "trades", "nopause", "validated", "approval"}
    for c in m["conditions"]:
        if not c["ok"]:
            assert c["missing"], c["id"]
    assert [c for c in m["conditions"] if c["id"] == "validated"][0]["ok"] is False
    assert [c for c in m["conditions"] if c["id"] == "approval"][0]["ok"] is False


def test_approval_needs_confirm(test_db):
    from paper_trading import g2_features as G
    with pytest.raises(PermissionError):
        G.set_owner_approval(True)
    assert G.set_owner_approval(True, confirm=True) is True
    assert [c for c in G.real_money_meter()["conditions"] if c["id"] == "approval"][0]["ok"] is True
    G.set_owner_approval(False, confirm=True)


def test_whynot_shape_without_network(test_db):
    from paper_trading import g2_features as G
    d = G.why_not_taken(10, outcomes=False)
    assert d["paper_only"] is True and isinstance(d["rows"], list) and isinstance(d["by_gate"], dict)


def test_coin_cards_and_block_is_stricter_only(test_db):
    from paper_trading import g2_features as G, limits_v5
    d = G.coin_cards()
    assert len(d["coins"]) == len(limits_v5.MAIN_COINS) and all(c["allowed"] for c in d["coins"])
    with pytest.raises(PermissionError):
        G.set_coin_allowed("DOGE/USDT", False)
    with pytest.raises(KeyError):
        G.set_coin_allowed("DOGE/USDT", False, confirm=True)
    r = G.set_coin_allowed("ZEC/USDT", False, confirm=True)
    assert "ZEC/USDT" not in r["limits"]["coin_allowlist"]
    back = G.set_coin_allowed("ZEC/USDT", True, confirm=True)
    assert "ZEC/USDT" in back["limits"]["coin_allowlist"]


def test_probation_rule_is_display_only(test_db):
    from paper_trading import g2_features as G
    d = G.probation()
    assert d["auto_effect"] is False and all(r["probation_risk_pct"] <= 1.0 for r in d["rows"])
    assert all(r["probation_risk_pct"] == 0.25 for r in d["rows"] if not r["proven"] and r["closed_forward_trades"] < 30)


def test_marks_and_aaj(test_db):
    from paper_trading import g2_features as G
    G.record_deploy("testtag")
    assert any(m["kind"] == "deploy" for m in G.change_marks()["marks"])
    a = G.aaj()
    assert a["light"] in ("green", "yellow", "red") and a["paper_only"]


def test_telegram_confirm_and_owner_only(test_db, monkeypatch):
    from paper_trading import telegram_g2_commands as T
    calls = []
    cmds = {}
    T.register(cmds, lambda a: calls.append("p") or "stopped", lambda a: calls.append("r") or "started", lambda a: "help")
    assert "Nothing changed" in cmds["/pause"]("") and calls == []
    assert cmds["/pause"]("confirm") == "stopped" and calls == ["p"]
    assert "expired or was never asked" in cmds["/resume"]("confirm")
    assert "/wallets" in cmds["/help"]()
    assert cmds["/aaj"]("").startswith(("\U0001F7E2", "\U0001F7E1", "\U0001F534"))


@pytest.mark.parametrize("path", ["/api/g2/realmoney", "/api/g2/whynot", "/api/g2/coins", "/api/g2/probation", "/api/g2/marks", "/api/g2/aaj"])
def test_guest_and_anonymous_blocked_owner_ok(client, path):
    assert client.get(path).status_code in (401, 404)
    h = _owner(client)
    r = client.get(path + ("?limit=3" if "whynot" in path else ""), headers=h)
    assert r.status_code == 200, (path, r.text[:200])
    assert r.json()


def test_qa_reads_but_cannot_toggle(client):
    h = _owner(client)
    url = client.post("/api/qa-links", json={"minutes": 30}, headers=h).json()["url"]
    client.cookies.clear()
    client.get("/qa/" + url.rsplit("/qa/", 1)[1])
    assert client.get("/api/g2/realmoney").status_code == 200
    assert client.post("/api/g2/coins/ZEC/USDT", json={"allowed": False, "confirm": True}).status_code == 403
    assert client.post("/api/g2/realmoney/approval", json={"on": True, "confirm": True}).status_code == 403
