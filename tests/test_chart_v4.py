"""Master plan V4 U6: live BTC chart. The events endpoint is read-only and login-protected, turns the engine's decision trace into
markers (setup / BUY / blocked by risk, with reasons) and returns entry/stop/target of open BTC paper trades; the page is
registered in the app bundle and loads the vendored chart library only itself; the exchange feeds are allowed only on the
signed-in app page (never on the sign-in page); the browser's display-only indicator lines use the same maths as concepts.py."""
import json
import os
import shutil
import subprocess
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "sindhu_web", "static", "js", "v2", "pages_chart.js")
LIB = "vendor/lightweight-charts-4.2.3.standalone.production.js"


@pytest.fixture
def client(test_db, monkeypatch, tmp_path):
    from sindhu_web import security, auth, assets
    monkeypatch.setattr(auth, "_CRED_FILE", f"auth_u6_{tmp_path.name}.json")
    monkeypatch.setattr(auth, "_SESSIONS_FILE", f"sess_u6_{tmp_path.name}.json")
    monkeypatch.setattr(security, "_is_lan_client", lambda h: True)
    monkeypatch.setenv("DASHBOARD_PASSWORD", "owner-secret-xyz-1")
    assets.reset()
    import cloud_runtime.app as cloud
    return TestClient(cloud.app, follow_redirects=False)


def _login(c):
    assert c.post("/api/auth/login", json={"username": "owner", "password": "owner-secret-xyz-1"}).status_code == 200


def _decision(minutes_ago, symbol, strategy, decision, reason, tf="1h"):
    ts = (datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)).isoformat()
    return {"created_at": ts, "exchange": "binance", "symbol": symbol, "strategy_id": strategy.lower(), "strategy_name": strategy,
            "timeframe": tf, "direction": "long", "decision": decision, "reason": reason, "market_snapshot": {}}


# ---------------------------------------------------------------- marker mapping
def test_marker_kinds_follow_the_gate_that_stopped_the_decision():
    from sindhu_web.api import chart_v4 as c
    assert c.marker_kind("opened", None) == "buy"
    assert c.marker_kind("dry_run", None) == "setup"
    for gate in ("kill_switch", "drawdown_breaker", "same_coin_cap", "max_coins", "position_lock", "sizing"):
        assert c.marker_kind("rejected", gate) == "blocked", gate
    assert c.marker_kind("rejected", "strategy_state") == "setup"
    assert c.marker_kind("no_trade", "entry_rule") is None and c.marker_kind("rejected", "market_data") is None
    assert c.scan_state("no_trade", "entry_rule") == "wait" and c.scan_state("rejected", "market_data") == "no_data"


def test_build_keeps_btc_only_latest_per_strategy_and_open_trade_levels():
    from sindhu_web.api import chart_v4 as c
    dec = [{"ts": "2026-11-09T10:00:00+00:00", "coin": "binance:BTC/USDT", "strategy": "TSMOM", "timeframe": "1d", "outcome": "rejected",
            "failed_gate": "sizing", "reason": "risk cannot be sized", "direction": "long"},
           {"ts": "2026-11-09T09:00:00+00:00", "coin": "binance:BTC/USDT", "strategy": "TSMOM", "timeframe": "1d", "outcome": "opened",
            "failed_gate": None, "reason": "ok", "direction": "long"},
           {"ts": "2026-11-09T09:30:00+00:00", "coin": "binance:ETH/USDT", "strategy": "TSMOM", "timeframe": "1d", "outcome": "opened",
            "failed_gate": None, "reason": "eth", "direction": "long"},
           {"ts": "2026-11-09T08:00:00+00:00", "coin": "binance:BTC/USDT", "strategy": "Donchian", "timeframe": "1d", "outcome": "no_trade",
            "failed_gate": "entry_rule", "reason": "No entry rule matched", "direction": "long"}]
    pos = [{"id": "p1", "symbol": "BTC/USDT", "strategy_name": "TSMOM", "direction": "long", "entry_price": 100.0, "stop_loss": 92.0,
            "take_profit": 116.0, "entry_time": 1762675200000, "timeframe": "1d"},
           {"id": "p2", "symbol": "ETH/USDT", "entry_price": 5.0}]
    out = c.build(dec, pos)
    assert [m["kind"] for m in out["markers"]] == ["blocked", "buy"]                 # ETH dropped, entry-rule miss is not a marker
    assert out["markers"][0]["reason"] == "risk cannot be sized"
    rows = {r["strategy"]: r for r in out["scan"]["rows"]}
    assert rows["TSMOM"]["state"] == "blocked" and rows["Donchian"]["state"] == "wait"  # latest decision per strategy
    assert out["scan"]["vote"] == c.NV
    assert out["open_trades"] == [{"id": "p1", "strategy": "TSMOM", "direction": "long", "timeframe": "1d", "entry": 100.0, "stop": 92.0,
                                   "target": 116.0, "opened_at": "2025-11-09T08:00:00+00:00"}]
    assert c.build([], [])["scan"]["status"] == c.NV


# ---------------------------------------------------------------- endpoint: login-protected, read-only, real trace rows
def test_endpoint_needs_login_and_returns_trace_markers(client, monkeypatch):
    assert client.get("/api/v4/chart/btc").status_code == 401
    from paper_trading import decision_trace
    from data_engine import storage
    decision_trace.record([_decision(30, "BTC/USDT", "TSMOM", "opened", "entry matched"),
                           _decision(20, "BTC/USDT", "Breakout", "rejected", "Max coins for this strategy reached"),
                           _decision(10, "ETH/USDT", "TSMOM", "opened", "eth")])
    monkeypatch.setattr(storage, "get_open_paper_positions", lambda *a, **k: [
        {"id": "x", "symbol": "BTC/USDT", "strategy_name": "TSMOM", "entry_price": 101.0, "stop_loss": 95.0, "take_profit": 113.0, "entry_time": 0}])
    _login(client)
    r = client.get("/api/v4/chart/btc")
    assert r.status_code == 200
    d = r.json()
    assert d["paper_only"] is True and d["symbol"] == "BTC/USDT"
    assert [(m["kind"], m["strategy"]) for m in d["markers"]] == [("blocked", "Breakout"), ("buy", "TSMOM")]
    assert "Max coins" in d["markers"][0]["reason"]
    assert d["open_trades"][0]["stop"] == 95.0 and d["open_trades"][0]["target"] == 113.0
    for verb in ("post", "put", "delete"):
        assert getattr(client, verb)("/api/v4/chart/btc").status_code in (401, 403, 405)


def test_endpoint_without_any_trace_says_not_verified(client):
    _login(client)
    d = client.get("/api/v4/chart/btc").json()
    assert d["markers"] == [] and d["scan"]["status"] == "NOT VERIFIED" and "NOT VERIFIED" in d["note"]


# ---------------------------------------------------------------- CSP: exchange feeds only on the signed-in app page
def test_exchange_feeds_allowed_only_on_the_signed_in_app_page(client):
    login_csp = client.get("/login").headers["content-security-policy"]
    assert "connect-src 'self';" in login_csp and "binance" not in login_csp.lower() and "okx" not in login_csp.lower()
    assert client.get("/").status_code in (302, 303, 307, 404)                      # signed out: Prompt 2 neutral 404 (was a redirect), no app CSP
    _login(client)
    csp = client.get("/").headers["content-security-policy"]
    for host in ("https://data-api.binance.vision", "wss://data-stream.binance.vision", "wss://stream.binance.com", "wss://ws.okx.com:8443"):
        assert host in csp, host
    assert "script-src 'self';" in csp and "unsafe-eval" not in csp and "frame-ancestors 'none'" in csp   # scripts still same-origin only


# ---------------------------------------------------------------- page registration + vendored library
def test_chart_page_is_in_the_bundle_and_loads_the_library_only_itself(client):
    from sindhu_web import assets
    src = open(PAGE, encoding="utf-8").read()
    assert "S2.pages.chart = " in src and "js/v2/pages_chart.js" in assets.BUNDLE_FILES
    m, _, _ = assets.state()
    bundle = m[assets.BUNDLE_NAME]["data"].decode("utf-8")
    assert "S2.pages.chart = " in bundle and "Copyright (c) 2025 TradingView" not in bundle        # the library is not bundled
    assert LIB in src and LIB in m and LIB not in assets.PUBLIC_FILES
    assert client.get(m[LIB]["url"]).status_code == 404                              # app code is not public
    _login(client)
    assert client.get(m[LIB]["url"]).status_code == 200
    vendor = os.path.join(ROOT, "sindhu_web", "static", "vendor")
    assert os.path.exists(os.path.join(vendor, "LICENSE.lightweight-charts.txt"))
    assert "lightweight-charts" in open(os.path.join(vendor, "VENDOR.md"), encoding="utf-8").read()
    assert "attributionLogo: true" in src and "tradingview.com" in src               # visible attribution kept
    for word in ("cdn.", "unpkg", "jsdelivr"):
        assert word not in src


# ---------------------------------------------------------------- display-only lines use the concepts.py maths
@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_browser_indicator_maths_match_concepts_py():
    from backtest_engine import concepts
    rng = np.random.default_rng(7)
    close = 100 + np.cumsum(rng.normal(0, 1, 300))
    high, low = close + rng.uniform(0, 2, 300), close - rng.uniform(0, 2, 300)
    js = ("const I = require(process.argv[1]); const d = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
          "const ic = I.ichimoku(d.h, d.l), dn = I.donchian(d.h, d.l, 20);"
          "process.stdout.write(JSON.stringify({sma: I.sma(d.c, 200), up: dn.upper, lo: dn.lower, conv: ic.conversion, base: ic.base,"
          " a: ic.spanA, b: ic.spanB}));")
    out = subprocess.run(["node", "-e", js, PAGE], input=json.dumps({"c": close.tolist(), "h": high.tolist(), "l": low.tolist()}),
                         capture_output=True, text=True, timeout=60, check=True)
    got = {k: np.array([np.nan if v is None else v for v in vals], dtype=float) for k, vals in json.loads(out.stdout).items()}
    df = pd.DataFrame({"high": high, "low": low, "close": close})
    conv, base, span_a, span_b, _, _ = concepts.ichimoku_cloud(df)
    want = {"sma": concepts.sma(df["close"], 200), "up": concepts.rolling_high(df["high"], 20), "lo": concepts.rolling_low(df["low"], 20),
            "conv": conv, "base": base, "a": span_a, "b": span_b}
    for k, w in want.items():
        np.testing.assert_allclose(got[k], w.to_numpy(dtype=float), rtol=1e-9, atol=1e-9, equal_nan=True, err_msg=k)
