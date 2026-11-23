"""Master plan V4 U4 / SEC-C: Settings can change the dashboard username and password -- every path, including lockout and the env
recovery login (`owner` + DASHBOARD_PASSWORD) which must keep working always."""
import json
import os

import pytest
from fastapi.testclient import TestClient

OLD = "Old-Account-Pass-91x"
NEW = "Neela Aasman 7 Pahar!"
ENV = "env-recovery-Secret-55q"
BROWSER = {"origin": "http://testserver", "sec-fetch-site": "same-origin"}


@pytest.fixture
def app_env(test_db, monkeypatch, tmp_path):
    from sindhu_web import security, auth, account_security
    monkeypatch.setattr(auth, "_CRED_FILE", f"auth_u4_{tmp_path.name}.json")
    monkeypatch.setattr(auth, "_SESSIONS_FILE", f"sess_u4_{tmp_path.name}.json")
    monkeypatch.setattr(account_security, "_ACTIVITY_FILE", f"act_u4_{tmp_path.name}.json")
    monkeypatch.setattr(security, "_is_lan_client", lambda h: True)
    monkeypatch.setenv("DASHBOARD_PASSWORD", ENV)
    account_security.reset_for_tests()
    auth.set_credentials("boss", OLD)
    import cloud_runtime.app as cloud
    yield cloud.app
    account_security.reset_for_tests()


def _login(app, username="boss", password=OLD):
    c = TestClient(app, follow_redirects=False)
    r = c.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    tok = c.get("/api/token").json()["token"]
    c.headers.update({"X-Sindhu-Token": tok})
    return c


def _pw(c, cur, new, confirm=None):
    return c.post("/api/settings/account/password",
                  json={"current_password": cur, "new_password": new, "new_password_confirm": new if confirm is None else confirm})


def _raw_activity():
    from sindhu_web import account_security
    from data_engine import config as base_config
    return json.dumps(base_config.load_or_seed(account_security._ACTIVITY_FILE, {}))


# ---------------------------------------------------------------- login required, CSRF
def test_needs_login_and_token(app_env):
    anon = TestClient(app_env, follow_redirects=False)
    assert anon.get("/api/settings/account").status_code == 401
    assert anon.post("/api/settings/account/password", json={"current_password": OLD, "new_password": NEW, "new_password_confirm": NEW}).status_code == 401
    c = _login(app_env)
    c.headers.pop("X-Sindhu-Token")
    assert _pw(c, OLD, NEW).status_code == 401                       # no X-Sindhu-Token -> refused like every other write API


def test_cross_site_browser_request_refused(app_env):
    c = _login(app_env)
    r = c.post("/api/settings/account/password", headers={"origin": "https://evil.example", "sec-fetch-site": "cross-site"},
               json={"current_password": OLD, "new_password": NEW, "new_password_confirm": NEW})
    assert r.status_code == 403
    r = c.post("/api/auth/change-password", headers={"origin": "https://evil.example"}, json={"current_password": OLD, "new_password": NEW})
    assert r.status_code == 403
    from sindhu_web import auth                                     # nothing changed
    assert auth.verify_password("boss", OLD)


def test_info_shows_user_rules_and_last_login(app_env):
    c = _login(app_env)
    d = c.get("/api/settings/account").json()
    assert d["username"] == "boss" and d["has_account"] and d["env_recovery_configured"]
    assert d["rules"]["min_length"] == 12 and d["lockout"]["locked"] is False
    assert d["logins"] and d["logins"][0]["method"] == "account" and len(d["logins"][0]["ip_hash"]) == 12
    assert d["logins"][0]["at_utc"].endswith("+00:00")
    text = json.dumps(d)
    assert OLD not in text and ENV not in text and "password_hash" not in text and "testclient" not in text


# ---------------------------------------------------------------- password paths
def test_wrong_current_password(app_env):
    c = _login(app_env)
    r = _pw(c, "not-the-password-1", NEW)
    assert r.status_code == 403 and r.json()["code"] == "wrong_current" and r.json()["tries_left"] == 4
    from sindhu_web import auth
    assert auth.verify_password("boss", OLD)


@pytest.mark.parametrize("bad,code", [("Short-1!", "weak"), ("password1234", "weak"), ("Password123!", "weak"),
                                      ("123456789012", "weak"), ("aaaaaaaaaaaaaa", "weak"), ("boss", "weak"),
                                      ("abcdefghijklmnop", "weak"), ("Sindhu2026!!xx", "weak")])
def test_weak_common_short_passwords_refused(app_env, bad, code):
    c = _login(app_env)
    r = _pw(c, OLD, bad)
    assert r.status_code == 400 and r.json()["code"] == code, (bad, r.text)
    assert bad not in r.text
    assert "strength" in r.json() and r.json()["strength"]["score"] < 2


def test_mismatch_refused(app_env):
    c = _login(app_env)
    r = _pw(c, OLD, NEW, NEW + "x")
    assert r.status_code == 400 and r.json()["code"] == "mismatch"


def test_success_signs_out_other_sessions_and_writes_clean_audit(app_env, capsys):
    other = _login(app_env)
    assert other.get("/api/wallet").status_code == 200
    me = _login(app_env)
    r = _pw(me, OLD, NEW)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["ok"] and body["strength"]["score"] >= 2 and body["sessions_signed_out"] >= 1
    assert other.get("/api/wallet").status_code == 401             # other session is gone
    assert me.get("/api/wallet").status_code == 200                # this one stays
    from sindhu_web import auth
    assert auth.verify_password("boss", NEW) and not auth.verify_password("boss", OLD)
    assert auth.hash_scheme() == "scrypt"
    audit = me.get("/api/settings/account").json()["audit"]
    assert audit[0]["event"] == "password_changed" and audit[0]["at_utc"].endswith("+00:00") and len(audit[0]["ip_hash"]) == 12
    raw = _raw_activity() + capsys.readouterr().out
    for secret in (OLD, NEW, ENV):
        assert secret not in raw
    assert "scrypt$" not in raw
    # sign-in with the new password works; old does not
    TestClient(app_env).post("/api/auth/login", json={"username": "boss", "password": NEW}).raise_for_status()
    assert TestClient(app_env).post("/api/auth/login", json={"username": "boss", "password": OLD}).status_code == 401


def test_same_as_old_refused(app_env):
    c = _login(app_env)
    r = _pw(c, OLD, OLD)
    assert r.status_code == 400 and r.json()["code"] == "same"


def test_legacy_endpoint_uses_the_same_rules(app_env):
    c = _login(app_env)
    c.headers.pop("X-Sindhu-Token")
    assert c.post("/api/auth/change-password", json={"current_password": OLD, "new_password": "short-pass1"}).status_code == 400
    assert c.post("/api/auth/change-password", json={"current_password": OLD, "new_password": NEW}).status_code == 200


# ---------------------------------------------------------------- username paths
def test_change_username(app_env):
    other = _login(app_env)
    c = _login(app_env)
    assert c.post("/api/settings/account/username", json={"current_password": "wrong-wrong-1", "new_username": "malik"}).status_code == 403
    assert c.post("/api/settings/account/username", json={"current_password": OLD, "new_username": "a b"}).json()["code"] == "bad_username"
    assert c.post("/api/settings/account/username", json={"current_password": OLD, "new_username": "boss"}).json()["code"] == "same"
    r = c.post("/api/settings/account/username", json={"current_password": OLD, "new_username": "malik"})
    assert r.status_code == 200 and r.json()["username"] == "malik"
    assert other.get("/api/wallet").status_code == 401
    from sindhu_web import auth
    assert auth.verify_password("malik", OLD) and not auth.verify_password("boss", OLD)
    assert c.get("/api/settings/account").json()["audit"][0]["event"] == "username_changed"
    assert "malik" not in _raw_activity() and "boss" not in _raw_activity()


# ---------------------------------------------------------------- lockout and env recovery
def test_lockout_after_five_wrong_and_env_recovery_still_works(app_env):
    c = _login(app_env)
    codes = [_pw(c, f"wrong-pass-{i}-abc", NEW).status_code for i in range(5)]
    assert codes == [403, 403, 403, 403, 429]
    r = _pw(c, OLD, NEW)                                            # even the right password waits during the cool-down
    assert r.status_code == 429 and r.json()["code"] == "locked" and r.json()["wait_s"] > 0
    assert c.get("/api/settings/account").json()["lockout"]["locked"] is True
    # the env recovery login keeps working during the lockout, and so does the normal account login
    _login(app_env, "owner", ENV)
    _login(app_env, "boss", OLD)
    # after the cool-down the change works again
    from sindhu_web import account_security
    account_security._locked_until[0] = 0
    assert _pw(c, OLD, NEW).status_code == 200


def test_env_recovery_login_works_after_a_change_and_env_password_counts_as_current(app_env):
    c = _login(app_env)
    assert _pw(c, OLD, NEW).status_code == 200
    rec = _login(app_env, "owner", ENV)                             # env path unaffected by the account change
    assert rec.get("/api/settings/account").json()["logins"][0]["method"] == "env"
    third = "Teesra Naya Password 3#"
    assert _pw(rec, ENV, third).status_code == 200                  # forgot the account password? env password is accepted as current
    from sindhu_web import auth
    assert auth.verify_password("boss", third)
    _login(app_env, "owner", ENV)


def test_legacy_pbkdf2_hash_still_verifies(app_env):
    from sindhu_web import auth
    from data_engine import config as base_config
    import hashlib
    salt = os.urandom(16)
    base_config.save_config(auth._CRED_FILE, {"username": "old", "salt": salt.hex(), "updated_at": "x",
                                              "password_hash": hashlib.pbkdf2_hmac("sha256", b"legacy-pass-1", salt, 200_000).hex()})
    assert auth.verify_password("old", "legacy-pass-1") and not auth.verify_password("old", "legacy-pass-2")
    assert auth.hash_scheme() == "pbkdf2"


def test_strength_function():
    from sindhu_web import account_security as s
    assert s.strength("")["score"] == 0
    assert s.strength("Short1!")["score"] == 0
    assert s.strength("correcthorsebattery")["score"] >= 2
    assert s.strength("Neela Aasman 7 Pahar!")["score"] == 4
    assert s.password_problem("Neela Aasman 7 Pahar!") is None
    assert s.password_problem("qwertyuiopasdf") is not None


def test_settings_page_meter_uses_the_same_common_list_and_rules():
    from sindhu_web import account_security as s
    js = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sindhu_web", "static", "js", "v2", "pages_settings.js"),
              encoding="utf-8").read()
    for w in s.COMMON_PASSWORDS:
        assert f" {w} " in js or f'"{w} ' in js or f' {w}"' in js, w
    assert "/api/settings/account/password" in js and "new_password_confirm" in js and "PKT" in js
    assert "const MIN_LEN = 12" in js
