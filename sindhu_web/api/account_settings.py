"""Master plan V4 U4 / SEC-C: the owner changes the dashboard username and password from Settings.

Protection (same as every other write API, plus more):
- login required (security.py session gate) and X-Sindhu-Token (security.py token guard) on every POST; a browser request must also
  be same-origin (Origin / Sec-Fetch-Site), so a cross-site page cannot submit it;
- the current password is needed for every change. The env recovery password (DASHBOARD_PASSWORD) is accepted as the current password
  too, so an owner who signed in with `owner` + DASHBOARD_PASSWORD after forgetting the account password can set a new one;
- 5 wrong current passwords in 15 minutes -> 15 minute cool-down for changes. The sign-in page (and so the env recovery login) is a
  separate counter and keeps working during this lockout;
- after a change every OTHER session is signed out; an audit row is written (UTC time, IP hash, what changed -- never a value);
- passwords and hashes are never logged or returned.
"""
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from sindhu_web import account_security as sec
from sindhu_web import auth

router = APIRouter()


class UsernamePayload(BaseModel):
    current_password: str
    new_username: str


class PasswordPayload(BaseModel):
    current_password: str
    new_password: str
    new_password_confirm: str


def _api():
    from sindhu_web.api import auth as auth_api      # late import: auth_api includes this router at its import time
    return auth_api


def _ip(request):
    return _api()._client_key(request)


def _err(status, detail, **extra):
    body = {"detail": detail}
    body.update(extra)
    return JSONResponse(body, status_code=status, headers={"Cache-Control": "no-store"})


def _guard(request: Request):
    a = _api()
    if a._is_browser(request) and not a._same_origin(request):
        raise HTTPException(403, "This page expired. Reload it and try again.")


def _check_current(request, current_password):
    """None when the current password is right (account password or the env recovery password), else an error response."""
    st = sec.lockout_state()
    if st["locked"]:
        return _err(429, f"Bahut zyada galat koshishein. {max(1, st['wait_s'] // 60)} minute baad dobara try karo. "
                         "(Sign-in page aur owner recovery login chalte rahenge.)", wait_s=st["wait_s"], code="locked")
    account_ok = auth.has_credentials() and auth.verify_current_password(current_password or "")
    env_ok = _api()._matches_env_password(current_password or "")
    if account_ok or env_ok:
        sec.note_right()
        return None
    started = sec.note_wrong()
    sec.audit("wrong_current_password", _ip(request))
    if started:
        sec.audit("change_locked", _ip(request))
        print("[auth] settings change locked (too many wrong current passwords)", flush=True)
        return _err(429, f"Bahut zyada galat koshishein. {sec.LOCKOUT_S // 60} minute baad dobara try karo. "
                         "(Sign-in page aur owner recovery login chalte rahenge.)", wait_s=sec.LOCKOUT_S, code="locked")
    left = sec.lockout_state()["tries_left"]
    return _err(403, f"Current password galat hai. {left} koshish baaki.", tries_left=left, code="wrong_current")


@router.get("/api/settings/account")
def account_info(request: Request):
    recent = sec.recent()
    st = sec.lockout_state()
    return JSONResponse({
        "username": auth.current_username() if auth.has_credentials() else "",
        "has_account": auth.has_credentials(),
        "env_recovery_configured": bool(_api()._env_dashboard_password()),
        "hash_scheme": auth.hash_scheme(),
        "rules": {"min_length": sec.MIN_LENGTH, "min_score": sec.MIN_SCORE, "username_pattern": "3-32: A-Z a-z 0-9 . _ -"},
        "lockout": st,
        "logins": recent["logins"],
        "audit": recent["audit"],
        "session_idle_hours": auth.SESSION_IDLE_HOURS,
    }, headers={"Cache-Control": "no-store"})


@router.post("/api/settings/account/username")
def change_username(req: UsernamePayload, request: Request):
    _guard(request)
    bad = _check_current(request, req.current_password)
    if bad:
        return bad
    if not auth.has_credentials():
        return _err(400, "Abhi koi saved account nahi hai. Pehle naya password set karo (account ban jayega).", code="no_account")
    new = (req.new_username or "").strip()
    problem = sec.username_problem(new)
    if problem:
        return _err(400, problem, code="bad_username")
    if new == auth.current_username():
        return _err(400, "Ye pehle se hi aapka username hai.", code="same")
    auth.set_username(new)
    n = auth.invalidate_other_sessions(request.cookies.get(auth.SESSION_COOKIE))
    sec.audit("username_changed", _ip(request), sessions_signed_out=n)
    print("[auth] account username changed", flush=True)
    return {"ok": True, "username": new, "sessions_signed_out": n}


def change_password_flow(request: Request, current_password, new_password, new_password_confirm):
    bad = _check_current(request, current_password)
    if bad:
        return bad
    username = auth.current_username() if auth.has_credentials() else "owner"
    if new_password != new_password_confirm:
        return _err(400, "Dono naye password ek jaise nahi hain.", code="mismatch")
    score = sec.strength(new_password, username)
    problem = sec.password_problem(new_password, username)
    if problem:
        return _err(400, problem, code="weak", strength=score)
    if auth.has_credentials() and auth.verify_current_password(new_password):
        return _err(400, "Naya password purane jaisa hai. Koi naya chuno.", code="same", strength=score)
    auth.set_credentials(username, new_password)
    n = auth.invalidate_other_sessions(request.cookies.get(auth.SESSION_COOKIE))
    sec.audit("password_changed", _ip(request), sessions_signed_out=n)
    print("[auth] account password changed", flush=True)
    return {"ok": True, "strength": score, "sessions_signed_out": n}


@router.post("/api/settings/account/password")
def change_password(req: PasswordPayload, request: Request):
    _guard(request)
    return change_password_flow(request, req.current_password, req.new_password, req.new_password_confirm)
