"""Grand plan: Telegram panel / quiet / LAB emergency stop / demo guest codes (D5) and the demo isolation rules (D4)."""
import os
import re
from datetime import datetime, timedelta, timezone

import pytest

from paper_trading import demo_guests as D
from paper_trading import grand_risk as G
from paper_trading import lab_buckets as LB
from paper_trading import telegram_commands as TC
from paper_trading import telegram_grand as TG

UTC = timezone.utc
NOW = datetime(2026, 11, 20, 12, 0, tzinfo=UTC)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def env(test_db, monkeypatch):
    G._ready[0] = None
    LB._ready[0] = None
    G._mem.clear()
    sent = []
    monkeypatch.setattr(TG, "send", lambda chat_id, text, markup=None, token=None: sent.append((chat_id, text, markup)) or True)
    monkeypatch.setattr(TC, "_reply", lambda chat_id, text: sent.append((chat_id, text, None)))
    monkeypatch.setattr(TC, "_answer_callback_query", lambda *a, **k: None)
    monkeypatch.setattr(TC, "owner_chat_id", lambda: "42")
    return sent


def _msg(text, chat="42"):
    return {"message": {"chat": {"id": chat}, "text": text}}


def _cb(data, chat="42"):
    return {"callback_query": {"id": "c1", "data": data, "message": {"chat": {"id": chat}}, "from": {"id": 1}}}


# ------------------------------------------------------------------ D5 guest codes
def test_code_roundtrip_and_format():
    exp = NOW + timedelta(hours=1)
    c = D.make_code(2, exp)
    assert re.fullmatch(r"[A-Z2-7]{4}(-[A-Z2-7]{4}){3}", c)
    slot, e = D.verify(c, NOW)
    assert slot == "G3" and abs((e - exp).total_seconds()) < 60
    assert D.verify(c.lower().replace("-", " "), NOW)[0] == "G3"


def test_code_rejects_tamper_expiry_and_too_long():
    c = D.make_code(0, NOW + timedelta(hours=2))
    bad = ("A" if c[0] != "A" else "B") + c[1:]
    with pytest.raises(ValueError):
        D.verify(bad, NOW)
    with pytest.raises(ValueError, match="expired"):
        D.verify(c, NOW + timedelta(hours=3))
    with pytest.raises(ValueError, match="too_long"):
        D.verify(D.make_code(0, NOW + timedelta(hours=200)), NOW)
    with pytest.raises(ValueError, match="format"):
        D.verify("short", NOW)


def test_dart_and_python_share_the_same_key():
    dart = open(os.path.join(ROOT, "demo", "lib", "guest_code.dart"), encoding="utf-8").read()
    assert D.KEY.decode() in dart


def test_five_slots_issue_list_revoke(env):
    codes = [D.issue(1, NOW) for _ in range(5)]
    assert [c[0] for c in codes] == list(D.SLOTS)
    with pytest.raises(PermissionError):
        D.issue(1, NOW)
    assert D.revoke("G2", NOW)
    slot, code, exp = D.issue(3, NOW)
    assert slot == "G2" and (exp - NOW) <= timedelta(hours=3, minutes=2)
    rows = dict(D.listing(NOW))
    assert rows["G1"].startswith("active")
    assert "expired" in dict(D.listing(NOW + timedelta(hours=5)))["G1"]
    assert D.issue(500, NOW + timedelta(hours=5))[2] - (NOW + timedelta(hours=5)) <= timedelta(hours=72, minutes=2)


def test_guest_commands_via_telegram(env):
    out = TC.handle_update(_msg("/guest_code 2"))
    assert "Demo guest G1" in out and "cannot be revoked early" in out
    code = re.search(r"[A-Z2-7]{4}(-[A-Z2-7]{4}){3}", out).group(0)
    assert D.verify(code)[0] == "G1"
    assert "G1: active" in TC.handle_update(_msg("/guest_code_list"))
    assert "marked revoked" in TC.handle_update(_msg("/guest_code_revoke g1"))
    assert "New code for G2" in TC.handle_update(_msg("/guest_code_extend G2 5"))
    assert TC.handle_update(_msg("/guest_code 2", chat="999")) is None          # not the owner chat


# ------------------------------------------------------------------ U11 / U13 / K3 Telegram
def test_panel_buttons_and_lab_confirm(env, monkeypatch):
    monkeypatch.setattr(TG, "status_text", lambda: "status ok")
    TC.handle_update(_msg("/panel"))
    assert env[-1][2] == TG.PANEL
    assert TC.handle_update(_cb("g:status")) == "status ok"
    TC.handle_update(_cb("g:lab_pause"))
    assert "Confirm" in env[-1][1] and env[-1][2]["inline_keyboard"][0][0]["callback_data"] == "g:lab_pause_yes"
    assert not any(LB.is_paused(w) for w, _n, _r in LB.WALLETS)
    TC.handle_update(_cb("g:lab_pause_yes"))
    assert all(LB.is_paused(w) for w, _n, _r in LB.WALLETS)
    TC.handle_update(_cb("g:lab_resume_yes"))
    assert not any(LB.is_paused(w) for w, _n, _r in LB.WALLETS)
    assert "Nothing changed" in TC.handle_update(_cb("g:cancel"))
    assert TC.handle_update(_cb("g:lab_pause_yes", chat="999")) is None
    assert all(not LB.is_paused(w) for w, _n, _r in LB.WALLETS)


def test_quiet_and_lab_stop(env):
    assert "23:00 to 7:00" in TC.handle_update(_msg("/quiet 23 7"))
    assert G.prefs()["quiet_from"] == 23
    assert "Usage" in TC.handle_update(_msg("/quiet 25 7"))
    assert "OFF" in TC.handle_update(_msg("/quiet off"))
    assert "EMERGENCY STOP is ON" in TC.handle_update(_msg("/lab_stop"))
    assert G.flag("lab_emergency_stop") and G.lab_gate("LAB-1", "x")[0] is False
    TC.handle_update(_msg("/lab_go"))
    assert not G.flag("lab_emergency_stop")


# ------------------------------------------------------------------ D1 / D4: demo app isolation + neutral words (source checks)
BANNED = ["trade", "trading", "crypto", "coin", "btc", "eth", "wallet", "profit", "loss", "signal", "strategy", "buy", "sell", "price",
          "market", "exchange", "portfolio", "p&l"]


def _demo_files():
    base = os.path.join(ROOT, "demo")
    for d in ("lib", "assets", os.path.join("android", "app", "src", "main")):
        for dp, _dn, fns in os.walk(os.path.join(base, d)):
            for fn in fns:
                if fn.endswith((".dart", ".json", ".xml", ".kt", ".txt", ".arb")):
                    yield os.path.join(dp, fn)


def test_demo_has_no_banned_words():
    hits = []
    for f in _demo_files():
        text = open(f, encoding="utf-8").read().lower()
        for w in BANNED:
            for m in re.finditer(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", text):
                hits.append(f"{os.path.relpath(f, ROOT)}: {w}")
    assert not hits, hits[:20]


def test_demo_has_no_production_url_key_or_network():
    pub = open(os.path.join(ROOT, "demo", "pubspec.yaml"), encoding="utf-8").read()
    for dep in ("dio", "http:", "web_socket", "firebase", "supabase"):
        assert dep not in pub, dep
    man = open(os.path.join(ROOT, "demo", "android", "app", "src", "main", "AndroidManifest.xml"), encoding="utf-8").read()
    assert "android.permission.INTERNET" not in man
    for f in _demo_files():
        t = open(f, encoding="utf-8").read()
        assert "onrender.com" not in t and "supabase" not in t.lower() and "api/mobile" not in t, f
        assert not re.search(r"https?://(?!schemas\.android\.com)", t), f       # only the XML namespace URL is allowed
        assert not re.search(r"eyJ[A-Za-z0-9_-]{20,}|sk_live|BEGIN [A-Z ]*PRIVATE", t), f
    gradle = open(os.path.join(ROOT, "demo", "android", "app", "build.gradle.kts"), encoding="utf-8").read()
    assert 'applicationId = "com.sindhuintelligent.sindhu.demo"' in gradle
