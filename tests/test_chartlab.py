"""NX N6 Chart Lab (shadow): detector no-repaint, checklist, log table, scanner, endpoints. Synthetic candles, no network."""
import numpy as np
import pytest

from tests.test_ggm import db  # noqa: F401

STEP = 3_600_000


def _candles(n=900, seed=7):
    rng = np.random.default_rng(seed)
    ret = rng.normal(0, 0.01, n)
    close = 100 * np.cumprod(1 + ret)
    op = np.r_[100, close[:-1]]
    hi = np.maximum(op, close) * (1 + abs(rng.normal(0, .004, n)))
    lo = np.minimum(op, close) * (1 - abs(rng.normal(0, .004, n)))
    t = 1_700_000_000_000 + np.arange(n) * STEP
    return [[int(t[i]), float(op[i]), float(hi[i]), float(lo[i]), float(close[i]), 1000.0] for i in range(n)]


def _geom(a):
    return (a["side"], a["t0"], a["p0"], a["p1"], a["confirmed_at"])


def test_no_repaint_confirmed_annotations_never_change_when_candles_are_added():
    """Run on the first 600 closed candles, then on all 900: every annotation already confirmed at candle 600 must be IDENTICAL
    (same id, side, start, prices, confirmation time) in the longer run. S/R is excluded on purpose: its levels are re-clustered as touches
    accumulate, so the Chart Lab draws them only as 'current levels' (documented in docs/CHART_LAB.md)."""
    from paper_trading import chartlab as C
    cs = _candles()
    pre, full = C.analyse(cs[:600], "1h"), C.analyse(cs, "1h")
    cut = cs[599][0] + STEP
    checked = 0
    for k in ("sweep", "ob", "fvg", "candle", "regime"):
        later = {a["id"]: a for a in full["annotations"][k]}
        for a in pre["annotations"][k]:
            if a["confirmed_at"] <= cut:
                checked += 1
                assert a["id"] in later, f"{k} {a['id']} disappeared (repaint)"
                assert _geom(a) == _geom(later[a["id"]]), f"{k} {a['id']} moved (repaint)"
    assert checked > 100


def test_no_repaint_signals_keep_their_entry_and_stop():
    from paper_trading import chartlab as C
    cs = _candles()
    pre, full = C.analyse(cs[:600], "1h"), C.analyse(cs, "1h")
    cut = cs[599][0] + STEP
    later = {C._id("X", "1h", t): t for t in full["trades"]}
    n = 0
    for t in pre["trades"]:
        if t["decided_at"] > cut - STEP or t["concept"] == "sr":        # last candle has no next candle yet; sr levels are re-clustered
            continue
        n += 1
        f = later.get(C._id("X", "1h", t))
        assert f is not None and (f["side"], f["entry"], f["stop"], f["target"]) == (t["side"], t["entry"], t["stop"], t["target"])
    assert n > 100


def test_annotations_only_use_closed_candles():
    from paper_trading import chartlab as C
    cs = _candles(300)
    comp = C.analyse(cs, "1h")
    last_close = cs[-1][0] + STEP
    for k, lst in comp["annotations"].items():
        for a in lst:
            assert a["confirmed_at"] <= last_close, f"{k} confirmed after the last closed candle"


def test_checklist_has_hinglish_items_and_a_valid_verdict():
    from paper_trading import chartlab as C
    cs = _candles(400)
    comp = C.analyse(cs, "1h")
    ck = C.checklist(cs, "1h", comp)
    assert [i["id"] for i in ck["items"]] == ["trend", "sr", "sweep", "zone", "candle", "signal"]
    assert ck["verdict"] in ("SIGNAL", "WAIT", "KOI SIGNAL NAHI") and ck["label"].startswith("SHADOW")
    assert all(i["status"] in ("yes", "no", "info") for i in ck["items"])


def test_shadow_log_is_idempotent_never_trades_and_warns_when_few(db):
    from paper_trading import chartlab as C
    cs = _candles(500)
    comp = C.analyse(cs, "1h")
    n1, _ = C.log_trades("TESTUSDT", "1h", comp)
    n2, _ = C.log_trades("TESTUSDT", "1h", comp)
    assert n1 > 0 and n2 == 0                                           # second pass inserts nothing
    rows, sm = C.log_rows()
    assert len(rows) == n1 and sm["too_few"] is True and "30" in sm["warning"] and sm["net_of_costs"] is True
    from paper_trading import grand_risk
    assert grand_risk._rows("SELECT count(*) AS n FROM wallet_positions")[0]["n"] == 0     # shadow only: no position was created anywhere


def test_scan_survives_a_failing_coin_and_sorts_signals_first(db, monkeypatch):
    from paper_trading import chartlab as C
    cs = _candles(500)

    def fetch(coin, tf, limit, end=None):
        if coin == "BADUSDT":
            raise RuntimeError("no exchange")
        return {"coin": coin, "tf": tf, "source": "test", "candles": cs}
    out = C.scan(fetch=fetch, coins=["AUSDT", "BADUSDT"], tfs=("1h",), log=False)
    assert len(out["rows"]) == 1 and out["errors"] == ["BADUSDT 1h: RuntimeError"] and out["label"].startswith("SHADOW")


def test_view_payload_is_shadow_labelled(monkeypatch):
    from paper_trading import chartlab as C
    cs = _candles(400)
    v, _ = C.view("AUSDT", "1h", fetch=lambda coin, tf, limit: {"coin": coin, "tf": tf, "source": "test", "candles": cs})
    assert v["shadow"] is True and v["paper_only"] is True and len(v["annotations"]["sr"]) <= 8 and v["candles"][-1] == cs[-1]


def test_flag_defaults(db, monkeypatch):
    from paper_trading import grand_risk
    monkeypatch.delenv("SINDHU_FLAG_CHARTLAB_SHADOW", raising=False)
    monkeypatch.delenv("SINDHU_FLAG_CHARTLAB_AUTOSCAN", raising=False)
    assert grand_risk.flag("chartlab_shadow") is True and grand_risk.flag("chartlab_autoscan") is False


def test_endpoints_are_owner_only_and_flag_aware(db, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sindhu_web.api import chartlab as api
    app = FastAPI()
    app.include_router(api.router)
    c = TestClient(app)
    r = c.get("/api/chartlab/meta")
    assert r.status_code == 200 and r.json()["label"].startswith("SHADOW") and r.json()["tfs"] == ["1d", "4h", "1h", "15m"]
    monkeypatch.setenv("SINDHU_FLAG_CHARTLAB_SHADOW", "off")
    assert c.get("/api/chartlab/log").json()["enabled"] is False


def test_guests_get_403_on_every_chartlab_endpoint(db, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sindhu_web import private_access as pa
    from sindhu_web.api import chartlab as api
    monkeypatch.setattr(pa, "guest_from_request", lambda request: {"guest": True})
    app = FastAPI()
    app.include_router(api.router)
    c = TestClient(app)
    for path in ("/api/chartlab/meta", "/api/chartlab/view", "/api/chartlab/scan", "/api/chartlab/log"):
        assert c.get(path).status_code == 403, path
