"""Web LAB wallets: validation, auth, CSRF, rate limit, MAIN protection (403 + audit), per-strategy pause / resume (web + phone),
signal routing into a custom LAB wallet, skip journal (why-not-taken) and isolation from MAIN. PAPER ONLY."""
from datetime import datetime, timezone

import pytest

from paper_trading import lab_buckets as LB, lab_web as L, multi_wallet as MW
from tests.test_mobile_p3 import SAMPLE, _fingerprint, _store
from tests.test_p2_private_access import pa, client, _owner  # noqa: F401

UTC = timezone.utc


@pytest.fixture(autouse=True)
def _fresh(test_db):
    LB._ready[0] = None
    MW._ready[0] = None
    L._reset_rate_for_tests()
    yield
    L._reset_rate_for_tests()


@pytest.fixture
def lab(test_db):
    _store(SAMPLE)
    return LB.create_snapshot(datetime(2026, 11, 20, 1, 0, tzinfo=UTC))


def _sids(n=2):
    return sorted(MW.known_strategy_ids())[:n]


def _pos(pid, sid, side="long", entry=100.0, stop=96.0, target=112.0, tf="4h", sym="BTC/USDT"):
    return {"id": pid, "strategy_id": sid, "symbol": sym, "direction": side, "entry_price": entry, "stop_loss": stop, "take_profit": target,
            "timeframe": tf, "exchange": "binance"}


def _body(name="test-lab", bal=100, strategies=None):
    return {"name": name, "start_balance": bal, "strategies": _sids(1) if strategies is None else strategies, "exit_profile": "none"}


# ------------------------------------------------------------------ validation
@pytest.mark.parametrize("body,field", [
    ({"name": "ab"}, "name"), ({"name": "x" * 41}, "name"), ({"name": "has space"}, "name"), ({"name": "bad.char"}, "name"),
    ({"name": "MAIN"}, "name"), ({"name": "lab-3"}, "name"), ({"bal": 9.99}, "start_balance"), ({"bal": 10000.01}, "start_balance"),
    ({"bal": "abc"}, "start_balance"), ({"strategies": []}, "strategies"), ({"strategies": ["nope-not-real"]}, "strategies")])
def test_validation_fields(body, field):
    b = _body(**body)
    with pytest.raises(L.LabInputError) as e:
        L.validate_create(b)
    assert e.value.field == field and e.value.hi and e.value.en


def test_valid_bounds_and_unique_and_max():
    assert L.validate_create(_body(name="abc", bal=10))[1] == 10.0
    assert L.validate_create(_body(name="a" * 40, bal=10000))[1] == 10000.0
    L.create_custom(_body(name="dup_one"))
    with pytest.raises(L.LabInputError) as e:
        L.validate_create(_body(name="DUP_ONE"))
    assert e.value.field == "name"
    for i in range(L.MAX_CUSTOM - 1):
        L.create_custom(_body(name=f"fill-{i}"))
    with pytest.raises(L.LabInputError):
        L.validate_create(_body(name="one-too-many"))


# ------------------------------------------------------------------ API: auth, CSRF, create, field errors, rate limit, MAIN 403
def test_api_needs_login_and_csrf(client):
    assert client.get("/api/v5/lab/overview").status_code == 401
    h = _owner(client)
    assert client.post("/api/v5/lab/wallets", json=_body()).status_code == 401              # no X-Sindhu-Token -> refused before the handler
    assert client.post("/api/v5/lab/wallets", json=_body(), headers={"X-Sindhu-Token": "wrong"}).status_code == 401
    assert MW.list_wallets() and all(w["wtype"] == "MAIN" for w in MW.list_wallets())
    r = client.post("/api/v5/lab/wallets", json=_body(), headers=h)
    assert r.status_code == 200, r.text


def test_api_create_appears_and_field_errors(client):
    h = _owner(client)
    r = client.post("/api/v5/lab/wallets", json=_body(name="web-one", bal=250), headers=h)
    assert r.status_code == 200, r.text
    wid = r.json()["wallet"]["id"]
    ov = client.get("/api/v5/lab/overview").json()
    assert [c["id"] for c in ov["custom"]] == [wid] and ov["count"] == 1 + len(ov["auto"]) + 1
    assert ov["custom"][0]["start_cash"] == 250 and ov["custom"][0]["status_chip"] == "Active"
    bad = client.post("/api/v5/lab/wallets", json=_body(name="no spaces please"), headers=h)
    assert bad.status_code == 400 and bad.json()["field"] == "name" and bad.json()["hi"] and bad.json()["en"]
    old = client.post("/api/v5/wallets", json=_body(name="x"), headers=h)                       # the old endpoint gives the same field errors
    assert old.status_code == 400 and old.json()["field"] == "name"


def test_api_create_rate_limited(client):
    h = _owner(client)
    codes = [client.post("/api/v5/lab/wallets", json=_body(name=f"rl-{i}"), headers=h).status_code for i in range(6)]
    assert codes[:5] == [200] * 5 and codes[5] == 429


def test_api_main_is_rejected_and_audited(client):
    h = _owner(client)
    from data_engine import storage
    for path in ("/api/v5/lab/wallets/MAIN_WALLET/pause", "/api/v5/lab/wallets/MAIN_WALLET/archive",
                 "/api/v5/lab/wallets/MAIN_WALLET/strategies/abc/pause"):
        assert client.post(path, json={"confirm": True}, headers=h).status_code == 403, path
    with storage.get_conn() as c:
        n = c.execute("SELECT COUNT(*) FROM config_change_log WHERE setting_key LIKE 'lab_web:rejected:%'").fetchone()[0]
    assert n >= 3
    assert client.get("/api/v5/lab/wallets/MAIN_WALLET").status_code == 403


def test_api_detail_trades_csv_whynot_and_actions(client, lab):
    h = _owner(client)
    ov = client.get("/api/v5/lab/overview").json()
    assert [c["id"] for c in ov["auto"]] == list(LB.WALLET_IDS)
    LB.on_signal({"id": "R9", "strategy_id": "s40", "symbol": "ETH/USDT", "direction": "long", "entry_price": 100.0, "stop_loss": 95.0,
                  "take_profit": 110.0, "timeframe": "1h"})
    LB.on_close({"id": "R9"}, 110.0, "tp")
    d = client.get("/api/v5/lab/wallets/LAB-2").json()
    assert d["kind"] == "auto" and d["stats"]["closed_trades"] == 1 and d["stats"]["fees"] > 0 and d["stats"]["gross_pnl"] > d["stats"]["net_pnl"]
    assert {m["strategy_id"] for m in d["members"]} == {m["strategy_id"] for m in LB.members("LAB-2")}
    t = client.get("/api/v5/lab/wallets/LAB-2/trades?page=1&size=10&sort=pnl&dir=asc").json()
    assert t["total"] == 1 and t["items"][0]["symbol"] == "ETH/USDT"
    csv = client.get("/api/v5/lab/wallets/LAB-2/trades.csv")
    assert csv.status_code == 200 and csv.text.splitlines()[0].startswith("opened_at,closed_at") and len(csv.text.splitlines()) == 2
    assert client.post("/api/v5/lab/wallets/LAB-2/pause", json={}, headers=h).status_code == 400            # confirmation required
    assert client.post("/api/v5/lab/wallets/LAB-2/pause", json={"confirm": True}, headers=h).json()["status"] == "paused"
    assert client.post("/api/v5/lab/wallets/LAB-2/archive", json={"confirm": True}, headers=h).status_code == 403
    assert client.post("/api/v5/lab/wallets/LAB-2/resume", json={"confirm": True}, headers=h).json()["status"] == "active"
    r = client.post("/api/v5/lab/wallets/LAB-2/strategies/s40/pause", json={"confirm": True}, headers=h)
    assert r.status_code == 200 and r.json()["status"] == "manual"
    assert LB.on_signal({"id": "R10", "strategy_id": "s40", "symbol": "SOL/USDT", "direction": "long", "entry_price": 100.0, "stop_loss": 95.0,
                         "take_profit": 110.0, "timeframe": "1h"}) == [[x for x in LB.detail("LAB-5")["open"]][0]["id"]]   # LAB-5 still takes it
    w = client.get("/api/v5/lab/wallets/LAB-2/why-not").json()
    assert {i["code"]: i["count"] for i in w["items"]}.get("strategy_paused") == 1 and w["items"][0]["hi"]
    assert client.post("/api/v5/lab/wallets/LAB-2/strategies/s40/resume", json={"confirm": True}, headers=h).json()["status"] == "active"
    assert client.post("/api/v5/lab/wallets/LAB-2/strategies/not-a-member/pause", json={"confirm": True}, headers=h).status_code == 404


def test_custom_archive_is_soft(client):
    h = _owner(client)
    wid = client.post("/api/v5/lab/wallets", json=_body(name="to-archive"), headers=h).json()["wallet"]["id"]
    assert client.post(f"/api/v5/lab/wallets/{wid}/archive", json={"confirm": True}, headers=h).json()["status"] == "archived"
    ov = client.get("/api/v5/lab/overview").json()
    assert ov["custom"] == [] and ov["counts"]["custom_archived"] == 1
    assert MW.get_wallet(wid)["status"] == "archived"                     # row kept, history kept
    assert client.get(f"/api/v5/lab/wallets/{wid}").status_code == 200


# ------------------------------------------------------------------ engine: routing, pauses, decay confirm, MAIN isolation
def test_signal_for_member_strategy_opens_custom_lab_position_and_main_is_untouched():
    from paper_trading import wallet
    wallet.ensure()
    sid = _sids(1)[0]
    w = L.create_custom(_body(name="route-me", bal=1000, strategies=[sid]))
    before, snap = _fingerprint(), MW.main_snapshot()
    MW.on_offer(_pos("RP1", sid))
    opn = MW.open_positions(w["id"])
    assert len(opn) == 1 and opn[0]["strategy_id"] == sid and opn[0]["symbol"] == "BTC/USDT"
    assert opn[0]["entry_price"] > 100.0 and opn[0]["fee_entry"] > 0                           # same cost model: slippage + fee
    MW.on_research_close(_pos("RP1", sid), 110.0, "take_profit")
    d = L.detail(w["id"])
    assert d["stats"]["closed_trades"] == 1 and d["members"][0]["paper_trades"] == 1
    after = _fingerprint()
    after.pop("wallets", None), before.pop("wallets", None)                                  # the custom wallet's own cash row lives in `wallets`
    assert after == before and MW.main_snapshot() == snap


def test_strategy_pause_blocks_custom_entries_and_is_journaled():
    sid = _sids(1)[0]
    w = L.create_custom(_body(name="pause-me", bal=1000, strategies=[sid]))
    L.set_strategy_paused(w["id"], sid, True)
    MW.on_offer(_pos("RP2", sid))
    assert MW.open_positions(w["id"]) == []
    assert {i["code"] for i in L.why_not(w["id"])["items"]} == {"strategy_paused"}
    L.set_strategy_paused(w["id"], sid, False)
    MW.on_offer(_pos("RP3", sid, sym="ETH/USDT"))
    assert len(MW.open_positions(w["id"])) == 1


def test_decay_paused_resume_needs_confirmation(lab, monkeypatch):
    from paper_trading import grand_risk
    store = {"s40": {"at": "2026-11-20T00:00:00", "why": "CUSUM decay alarm"}}
    monkeypatch.setattr(grand_risk, "lab_paused_strategies", lambda: store)
    monkeypatch.setattr(grand_risk, "resume_lab_strategy", lambda s, now=None: store.pop(s, None) is not None)
    d = L.detail("LAB-2")
    row = [m for m in d["members"] if m["strategy_id"] == "s40"][0]
    assert row["status"] == "decay" and "decay monitor" in row["status_reason"]
    with pytest.raises(PermissionError):
        L.set_strategy_paused("LAB-2", "s40", False)
    r = L.set_strategy_paused("LAB-2", "s40", False, confirm_decay=True)
    assert r["decay_cleared"] is True and r["was"] == "decay" and r["status"] == "active"


def test_main_is_never_a_target():
    for fn in (lambda: L.wallet_action("MAIN_WALLET", "pause"), lambda: L.set_strategy_paused("MAIN_WALLET", "x", True),
               lambda: L.detail("MAIN_WALLET")):
        with pytest.raises(PermissionError):
            fn()
    with pytest.raises(KeyError):
        L.detail("LAB-zzzzzzzz")


def test_overview_counts_all_three_groups(lab):
    L.create_custom(_body(name="count-me"))
    ov = L.overview()
    assert ov["counts"] == {"main": 1, "auto": 5, "custom": 1, "custom_archived": 0} and ov["count"] == 7
    assert [c["members"] for c in ov["auto"]] == [len(LB.members(w)) for w in LB.WALLET_IDS]
    assert ov["disclaimer_hi"].startswith("LAB = experiment")


def test_main_explainer_when_no_eligible_strategy(monkeypatch):
    real = MW.summary

    def fake(wid):
        s = real(wid)
        return dict(s, state="NO_ELIGIBLE_STRATEGY") if wid == "MAIN_WALLET" else s
    monkeypatch.setattr(MW, "summary", fake)
    m = L.overview()["main"]
    assert "Ye design hai, bug nahi" in m["explain_hi"]


def test_csv_neutralises_formula_cells():
    sid = _sids(1)[0]
    w = L.create_custom(_body(name="csv-safe", bal=1000, strategies=[sid]))
    MW.on_offer(_pos("RP4", sid))
    MW.on_research_close(_pos("RP4", sid), 110.0, "=HYPERLINK(1)")
    assert "'=HYPERLINK(1)" in L.trades_csv(w["id"])


# ------------------------------------------------------------------ phone control: per-strategy actions
def test_phone_strategy_actions_and_main_forbidden(lab):
    from sindhu_web import mobile_control as MC
    dev = {"id": "abcdefabcdef"}
    assert MC._execute("lab_strategy_pause", "LAB-2:s40", dev)["status"] == "manual"
    assert L.strategy_status("LAB-2", "s40")[0] == "manual"
    assert MC._execute("lab_strategy_resume", "LAB-2:s40", dev)["status"] == "active"
    assert MC._STRAT_RE.match("LAB-2:s40") and not MC._STRAT_RE.match("MAIN_WALLET:s40") and not MC._STRAT_RE.match("LAB-9:s40")
    assert "lab_strategy_pause" in MC.ALLOWED
