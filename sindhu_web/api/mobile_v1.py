"""Mobile P1 Part D: read-only mobile API v1 for the owner's SINDHU app. PAPER ONLY. GET only (plus pairing / token refresh).

Base /api/mobile/v1. Auth: "Authorization: Bearer <access token>" from a paired device (sindhu_web/mobile_auth.py). Envelope on every
answer: {"ok", "data", "error", "ts"}. Numbers come from the SAME builders the web dashboard uses (multi_wallet, wallet, brain_v4,
results_v4, p13_lab, school), served from a 60-second snapshot cache so a phone never triggers heavy work. ETag / If-None-Match -> 304.
gzip is done by the app's GZipMiddleware. Sensitive keys (token, secret, password, hash, chat id, url, key) are removed from every
payload. A "demo" device (Play review) only ever gets synthetic data from _demo() and never touches a real table."""
import hashlib
import json
import os
import re
import threading
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response

from sindhu_web import mobile_auth as MA

router = APIRouter()
BASE = "/api/mobile/v1"
APP_MIN_VERSION = "0.1.0"
APP_LATEST_VERSION = "1.2.0"
DECISION_DATE = "2027-02-15"
PAGE_SIZE = 20
SNAP_TTL_S = 60
_SENSITIVE = re.compile(r"(token|secret|password|passwd|hash|chat_id|api_key|apikey|dsn|database_url|cookie|_url$|^url$|webhook)", re.I)
_snap = {}
_snap_lock = threading.Lock()


class _NoCookies:
    """Stand-in request for the owner-only builders (their guest check reads cookies only)."""
    cookies = {}
    headers = {}


def _ts():
    return datetime.now(timezone.utc).isoformat()


def mask(obj, depth=0):
    if depth > 12:
        return None
    if isinstance(obj, dict):
        return {k: mask(v, depth + 1) for k, v in obj.items() if not _SENSITIVE.search(str(k))}
    if isinstance(obj, (list, tuple)):
        return [mask(v, depth + 1) for v in obj]
    if isinstance(obj, float):
        return obj if obj == obj and obj not in (float("inf"), float("-inf")) else None
    return obj


def envelope(request, data, status=200, error=None):
    body = {"ok": error is None, "data": mask(data) if error is None else None, "error": error, "ts": _ts()}
    raw = json.dumps(body, default=str, separators=(",", ":"))
    if error is None:
        etag = '"' + hashlib.sha256(json.dumps(body["data"], default=str, sort_keys=True).encode()).hexdigest()[:32] + '"'
        # The host's proxy gzips answers and turns the ETag into a weak W/"..." one: compare without the W/ prefix.
        sent = [t.strip()[2:] if t.strip().startswith("W/") else t.strip() for t in (request.headers.get("if-none-match") or "").split(",")] \
            if request is not None else []
        if etag in sent:
            return Response(status_code=304, headers={"ETag": etag, "Cache-Control": "private, no-cache"})
        return Response(raw, status_code=status, media_type="application/json", headers={"ETag": etag, "Cache-Control": "private, no-cache"})
    return Response(raw, status_code=status, media_type="application/json", headers={"Cache-Control": "no-store"})


TTL_BY_KIND = {"school": 1800, "results": 300, "lab": 300, "candles": 300}     # slow, slowly changing builders (School takes ~2 min cold)


_building = set()          # slow kinds being rebuilt right now (single flight)


def _build_slow(kind):
    """Rebuild one slow snapshot; only one build per kind at a time. Never raises."""
    fns = {"school": b_school, "results": b_results, "lab": b_lab}
    with _snap_lock:
        if kind in _building:
            return
        _building.add(kind)
    try:
        val = fns[kind]()
        with _snap_lock:
            _snap[(kind,)] = (time.time(), val)
    except Exception:
        pass
    finally:
        with _snap_lock:
            _building.discard(kind)


_bg_threads = []


def _build_slow_bg(kind):
    th = threading.Thread(target=_build_slow, args=(kind,), daemon=True, name=f"mobile-warm-{kind}")
    _bg_threads.append(th)
    del _bg_threads[:-20]
    th.start()


def wait_background(timeout=10.0):
    """Tests: wait for background snapshot builds so none of them outlives its test database."""
    for th in list(_bg_threads):
        th.join(timeout)


def warm(kinds=("school", "results")):
    """Called by the 10-minute watcher tick: rebuilds slow snapshots before they go stale so a phone never waits for them."""
    for k in kinds:
        with _snap_lock:
            hit = _snap.get((k,))
        if hit and time.time() - hit[0] < TTL_BY_KIND.get(k, SNAP_TTL_S) - 700:     # still fresh past the next 10-min tick
            continue
        _build_slow(k)


def slow_snapshot(kind):
    """Slow screens never compute inside a request: fresh copy -> serve; stale copy -> serve it and refresh in the background;
    no copy yet -> start a background build and answer {"warming": true} at once (the app retries)."""
    with _snap_lock:
        hit = _snap.get((kind,))
    if hit is None:
        _build_slow_bg(kind)
        return {"warming": True, "retry_after_s": 30, "paper_only": True}
    if time.time() - hit[0] >= TTL_BY_KIND.get(kind, SNAP_TTL_S):
        _build_slow_bg(kind)
    return hit[1]


def snapshot(key, fn, ttl=None):
    ttl = TTL_BY_KIND.get(key[0], SNAP_TTL_S) if ttl is None else ttl
    now = time.time()
    with _snap_lock:
        hit = _snap.get(key)
        if hit and now - hit[0] < ttl:
            return hit[1]
    val = fn()
    with _snap_lock:
        _snap[key] = (time.time(), val)
        if len(_snap) > 200:
            for k in sorted(_snap, key=lambda k: _snap[k][0])[:50]:
                _snap.pop(k, None)
    return val


def clear_snapshots():
    with _snap_lock:
        _snap.clear()


def _ip(request):
    from sindhu_web import private_access as pa
    return pa.client_ip(request)


def authed(request, endpoint):
    """-> (device, None) or (None, error Response). Lockout, per-IP and per-device limits, bearer check, audit."""
    ip = _ip(request)
    if MA.ip_locked(ip):
        return None, envelope(request, None, 429, "locked")
    if not MA.rate_ok(("ip", ip), MA.RATE_IP_PER_MIN):
        return None, envelope(request, None, 429, "rate_limited")
    auth = request.headers.get("authorization") or ""
    token = auth[7:].strip() if auth[:7].lower() == "bearer " else ""
    dev = MA.device_for_access_token(token) if token else None
    if dev is None:
        if token:
            MA.note_bad_auth(ip)
        MA.audit(None, endpoint, 401)
        return None, envelope(request, None, 401, "unauthorized")
    if not MA.rate_ok(("dev", dev["id"]), MA.RATE_DEVICE_PER_MIN):
        MA.audit(dev["id"], endpoint, 429)
        return None, envelope(request, None, 429, "rate_limited")
    MA.touch(dev["id"])
    MA.audit(dev["id"], endpoint, 200)
    return dev, None


def is_demo(dev):
    return MA.SCOPE_DEMO in (dev.get("scopes") or "").split(",")


# ------------------------------------------------------------------ pairing + tokens (POST, no bearer)
async def _json_body(request):
    try:
        b = await request.json()
        return b if isinstance(b, dict) else {}
    except Exception:
        return {}


@router.post(BASE + "/pair")
async def pair(request: Request):
    ip = _ip(request)
    if MA.ip_locked(ip) or not MA.rate_ok(("pair", ip), 10):
        return envelope(request, None, 429, "rate_limited")
    b = await _json_body(request)
    from starlette.concurrency import run_in_threadpool
    try:
        bundle = await run_in_threadpool(MA.redeem_pairing_code, b.get("code"), b.get("device_name"))
    except PermissionError:
        MA.note_bad_auth(ip)
        MA.audit(None, "pair", 401)
        return envelope(request, None, 401, "invalid_code")
    MA.audit(bundle["device_id"], "pair", 200)
    return Response(json.dumps({"ok": True, "data": bundle, "error": None, "ts": _ts()}), media_type="application/json",
                    headers={"Cache-Control": "no-store"})


@router.post(BASE + "/demo-login")
async def demo_login(request: Request):
    ip = _ip(request)
    if not MA.demo_enabled():
        return envelope(request, None, 404, "not_found")
    if MA.ip_locked(ip) or not MA.rate_ok(("pair", ip), 10):
        return envelope(request, None, 429, "rate_limited")
    b = await _json_body(request)
    try:
        bundle = MA.demo_login(b.get("code"))
    except PermissionError:
        MA.note_bad_auth(ip)
        return envelope(request, None, 401, "invalid_code")
    return Response(json.dumps({"ok": True, "data": bundle, "error": None, "ts": _ts()}), media_type="application/json",
                    headers={"Cache-Control": "no-store"})


@router.post(BASE + "/token/refresh")
async def token_refresh(request: Request):
    ip = _ip(request)
    if MA.ip_locked(ip) or not MA.rate_ok(("refresh", ip), 20):
        return envelope(request, None, 429, "rate_limited")
    b = await _json_body(request)
    from starlette.concurrency import run_in_threadpool
    try:
        bundle = await run_in_threadpool(MA.refresh, b.get("refresh_token"))
    except PermissionError:
        MA.note_bad_auth(ip)
        return envelope(request, None, 401, "invalid_refresh")
    return Response(json.dumps({"ok": True, "data": bundle, "error": None, "ts": _ts()}), media_type="application/json",
                    headers={"Cache-Control": "no-store"})


# ------------------------------------------------------------------ data builders (same functions as the web dashboard)
def _regime_text():
    """Mobile P3 (fixes P2 decision 29): the BTC 200-day regime as the MAIN gate last read it. Only peeks at the gate's own cache: no
    download, no new logic. None when the gate has not read it yet."""
    try:
        from paper_trading import p1_gates as g
        best, days = None, None
        for k, v in list(g._cache.items()):
            if isinstance(k, tuple) and len(k) == 3 and k[0] == "ma" and isinstance(v, tuple) and len(v) == 2 and v[1]:
                if best is None or v[0] > best[0]:
                    best, days = v, k[2]
        if not best:
            return None
        close, ma = best[1]
        return f"BTC {'above' if close >= ma else 'below'} its {days}-day average ({close:,.0f} vs {ma:,.0f})"
    except Exception:
        return None


def b_home():
    from sindhu_web.api import brain_v4
    b = brain_v4.build()
    return {"mood": b.get("mood"), "state": b.get("state"), "sentence": b.get("sentence"), "light": b.get("light"),
            "idle_reason": (b.get("light") or {}).get("reason"), "market_regime": _regime_text(), "wallet": b.get("wallet"),
            "vitals": {k: (b.get("vitals") or {}).get(k) for k in ("last_scan", "engine_running", "build", "coins_scanned", "scan_errors")},
            "strategies": b.get("strategies"), "feed": (b.get("feed") or [])[:10], "as_of": b.get("as_of"), "paper_only": True}


def b_wallets():
    from sindhu_web.api import wallets_v5
    return wallets_v5.wallets(_NoCookies())


def b_wallet(wallet_id):
    from paper_trading import multi_wallet as M
    return M.dashboard(wallet_id)


def b_positions(status, page):
    from paper_trading import wallet
    rows = wallet.open_positions() if status == "open" else list(reversed(wallet.closed_positions()))
    return _page(rows, page)


JOURNAL_MAX = 500


def _journal_rows():
    from paper_trading import wallet
    return wallet.journal(JOURNAL_MAX)          # newest first; one cached read serves every page and filter


def b_journal(page, wallet_id="", event="", day=""):
    """Latest JOURNAL_MAX journal rows (newest first), filtered by wallet id, event (e.g. shadow / rejected / open / close)
    and UTC day (YYYY-MM-DD), then paged. Mobile P2 fix: has_more used to be always false."""
    rows = snapshot(("journal_rows",), _journal_rows)
    if wallet_id:
        rows = [r for r in rows if str(r.get("wallet_id") or "") == wallet_id]
    if event:
        rows = [r for r in rows if str(r.get("event") or "") == event]
    if day:
        rows = [r for r in rows if str(r.get("created_at") or "").startswith(day)]
    out = _page(rows, page)
    out["filters"] = {"wallet": wallet_id or None, "event": event or None, "day": day or None, "window": f"latest {JOURNAL_MAX}"}
    return out


def _page(rows, page):
    page = max(1, int(page))
    start = (page - 1) * PAGE_SIZE
    return {"items": rows[start:start + PAGE_SIZE], "page": page, "page_size": PAGE_SIZE, "total": len(rows),
            "has_more": start + PAGE_SIZE < len(rows)}


def b_results():
    from sindhu_web.api import results_v4
    r = results_v4.build()
    groups = {}
    for s in r.get("strategies") or []:
        groups.setdefault(s.get("status") or "unknown", []).append(
            {"name": s.get("short"), "code": s.get("id"), "title": s.get("name"), "verdict": (s.get("backtest") or {}).get("verdict") or "NOT RUN",
             "wallet_eligible": s.get("wallet_eligible"), "lockbox_attempts": s.get("lockbox_attempts")})
    return {"groups": [{"status": k, "count": len(v), "strategies": v} for k, v in sorted(groups.items())],
            "verdict_counts": (r.get("main_cash") or {}).get("verdicts"), "why_main_in_cash": (r.get("main_cash") or {}).get("why"),
            "summary": r.get("summary"), "name_to_code": {s.get("short"): s.get("id") for s in r.get("strategies") or []},
            "sources": ["docs/backtests/LOCKBOX_REGISTER.json", "docs/P12_RESULTS.md", "docs/P13_RESULTS.md"], "paper_only": True}


def b_lab():
    from sindhu_web.api import p13_lab
    d = p13_lab.lab(_NoCookies())
    tr = d.get("tracker") or {}

    def series(key):
        rows = tr.get(key) or []
        eq = [r["equity"] for r in rows]
        peak, dd = 0.0, []
        for v in eq:
            peak = max(peak, v)
            dd.append(round((v / peak - 1) * 100, 3) if peak else 0.0)
        inmkt = [round(100 * (1 - (r.get("cash") or 0) / r["equity"]), 1) if r.get("equity") else None for r in rows]
        return {"days": [r["day"] for r in rows], "equity": eq, "drawdown_pct": dd, "in_market_pct": inmkt}
    return {"strategy": "S-A-vt", "frozen": d.get("frozen"), "decision_date": DECISION_DATE, "benchmark": "BTC buy-and-hold",
            "accounts": {k: series(k) for k in sorted(tr)}, "days_recorded": max([len(v) for v in tr.values()] or [0]),
            "backfilled_days": _backfilled_days(),
            "p12_verdicts": d.get("p12_verdicts"), "p13": d.get("p13"), "constraints": d.get("constraints"), "paper_only": True}


def _backfilled_days():
    try:
        from paper_trading import m1_watch
        return m1_watch.backfilled_days()
    except Exception:
        return []


def b_alerts():
    """Open alerts first, then the last 30 resolved ones (read-only; same rows the Telegram alerts come from)."""
    from paper_trading import m1_watch
    rows = m1_watch._rows("SELECT code, title, detail, opened_at, last_sent_at, sends, resolved_at FROM m1_alerts "
                          "ORDER BY opened_at DESC LIMIT 60")
    items = [{"code": r["code"], "title": r["title"], "detail": m1_watch.redact(r.get("detail") or ""),
              "severity": "warn" if not r.get("resolved_at") else "ok", "open": not r.get("resolved_at"),
              "opened_at": r["opened_at"], "opened_text": m1_watch.pkt_text(r["opened_at"]),
              "resolved_at": r.get("resolved_at"), "resolved_text": m1_watch.pkt_text(r["resolved_at"]) if r.get("resolved_at") else None,
              "reminders": max(0, int(r.get("sends") or 1) - 1)} for r in rows]
    items.sort(key=lambda x: (not x["open"], x["opened_at"]), reverse=False)
    open_items = [i for i in items if i["open"]]
    closed = sorted([i for i in items if not i["open"]], key=lambda x: x["opened_at"], reverse=True)[:30]
    return {"open": len(open_items), "items": open_items + closed, "paper_only": True}


CANDLE_SYMBOLS = ("BTCUSDT", "ETHUSDT")
CANDLE_TFS = ("4h", "1d")


def b_candles(symbol, tf, limit):
    """CLOSED public spot candles (Binance public data host) for the app's candlestick view. Market data only."""
    from data_engine import binance_public
    now_ms = int(time.time() * 1000)
    rows = binance_public.get_klines(symbol, tf, limit=limit + 1) or []
    rows = [r for r in rows if int(r[6]) < now_ms][-limit:]
    return {"symbol": symbol, "tf": tf, "source": "Binance spot (data-api.binance.vision), closed candles, UTC",
            "candles": [{"t": int(r[0]), "o": float(r[1]), "h": float(r[2]), "l": float(r[3]), "c": float(r[4]), "v": float(r[5])} for r in rows]}


def b_school():
    from sindhu_web.api import school_cards_v6
    out = {"paper_only": True}
    for name, fn in (("overview", school_cards_v6.overview), ("cards", school_cards_v6.cards)):
        try:
            out[name] = fn(_NoCookies())
        except Exception as e:
            out[name] = {"error": type(e).__name__}
    return out


def b_health():
    from paper_trading import m1_watch
    return m1_watch.health()


def b_meta():
    return {"app_min_version": APP_MIN_VERSION, "app_latest_version": APP_LATEST_VERSION,
            "server_commit": (os.environ.get("RENDER_GIT_COMMIT") or "")[:7] or "local",
            "maintenance": (os.environ.get("SINDHU_MOBILE_MAINTENANCE") or "").strip().lower() in ("1", "on", "true"),
            "paper_only": True, "decision_date": DECISION_DATE}


# ------------------------------------------------------------------ demo data (synthetic, never real)
def _demo(kind, **kw):
    days = [f"2026-11-{d:02d}" for d in range(1, 15)]
    eq = [100 + i * 0.4 for i in range(len(days))]
    base = {"demo": True, "paper_only": True, "note": "DEMO DATA: synthetic numbers for app review, not real."}
    if kind == "home":
        return {**base, "mood": "calm", "state": "DEMO", "sentence": "Demo mode: sab numbers nakli hain.", "light": {"color": "green", "reason": "demo"},
                "wallet": {"equity": 100.0, "cash": 100.0, "open_positions": 0}, "vitals": {"engine_running": True}, "feed": []}
    if kind == "wallets":
        return {**base, "count": 1, "main": [{"id": "DEMO_WALLET", "name": "Demo wallet", "type": "MAIN", "equity": 100.0, "cash": 100.0}], "lab": []}
    if kind == "wallet":
        return {**base, "id": "DEMO_WALLET", "equity_curve": [{"t": d, "equity": e} for d, e in zip(days, eq)], "open": [], "trades": []}
    if kind in ("positions", "journal"):
        return {**base, "items": [], "page": 1, "page_size": PAGE_SIZE, "total": 0, "has_more": False}
    if kind == "results":
        return {**base, "groups": [{"status": "demo", "count": 1, "strategies": [{"name": "SD01", "code": "demo", "verdict": "NOT RUN"}]}]}
    if kind == "lab":
        return {**base, "strategy": "S-A-vt", "decision_date": DECISION_DATE, "accounts": {"SAVT:100": {"days": days, "equity": eq,
                "drawdown_pct": [0.0] * len(days), "in_market_pct": [50.0] * len(days)}}, "days_recorded": len(days)}
    if kind == "school":
        return {**base, "overview": {"units": []}, "cards": []}
    if kind == "health":
        return {**base, "service_up": True, "open_alerts": []}
    if kind == "alerts":
        return {**base, "open": 0, "items": []}
    if kind == "candles":
        return {**base, "symbol": "DEMO", "tf": "1d", "candles": [{"t": 1794960000000 + i * 86400000, "o": 100 + i, "h": 103 + i, "l": 98 + i, "c": 101 + i, "v": 10}
                                                                  for i in range(30)]}
    return base


# ------------------------------------------------------------------ GET endpoints
def _serve(request, endpoint, kind, fn, *args):
    dev, err = authed(request, endpoint)
    if err is not None:
        return err
    if is_demo(dev):
        return envelope(request, _demo(kind))
    try:
        data = slow_snapshot(kind) if (kind in TTL_BY_KIND and not args) else snapshot((kind,) + args, lambda: fn(*args))
    except KeyError:
        return envelope(request, None, 404, "not_found")
    except Exception as e:
        return envelope(request, None, 503, f"unavailable:{type(e).__name__}")
    return envelope(request, data)


@router.get(BASE + "/me")
def me(request: Request):
    dev, err = authed(request, "me")
    if err is not None:
        return err
    return envelope(request, {"device": {"id": dev["id"], "name": dev["name"], "scopes": (dev["scopes"] or "").split(","),
                                         "created_at": dev["created_at"], "last_seen": dev["last_seen"]},
                              "demo": is_demo(dev), "server_commit": b_meta()["server_commit"], "paper_only": True})


@router.get(BASE + "/home")
def home(request: Request):
    return _serve(request, "home", "home", b_home)


@router.get(BASE + "/wallets")
def wallets(request: Request):
    return _serve(request, "wallets", "wallets", b_wallets)


@router.get(BASE + "/wallets/{wallet_id}")
def wallet_one(wallet_id: str, request: Request):
    return _serve(request, "wallets/{id}", "wallet", b_wallet, str(wallet_id)[:64])


@router.get(BASE + "/positions")
def positions(request: Request, status: str = "open", page: int = 1):
    status = "closed" if status == "closed" else "open"
    return _serve(request, "positions", "positions", b_positions, status, max(1, min(int(page), 500)))


@router.get(BASE + "/journal")
def journal(request: Request, page: int = 1, wallet: str = "", event: str = "", day: str = ""):
    wallet = "".join(ch for ch in wallet if ch.isalnum() or ch in "_-")[:40]
    event = "".join(ch for ch in event if ch.isalnum() or ch in "_-")[:20]
    day = day[:10] if len(day) >= 10 and day[:4].isdigit() else ""
    return _serve(request, "journal", "journal", b_journal, max(1, min(int(page), 25)), wallet, event, day)


@router.get(BASE + "/alerts")
def alerts(request: Request):
    return _serve(request, "alerts", "alerts", b_alerts)


@router.get(BASE + "/candles")
def candles(request: Request, symbol: str = "BTCUSDT", tf: str = "1d", limit: int = 120):
    symbol = symbol.upper()
    if symbol not in CANDLE_SYMBOLS or tf not in CANDLE_TFS:
        dev, err = authed(request, "candles")
        return err if err is not None else envelope(request, None, 400, "bad_symbol_or_tf")
    return _serve(request, "candles", "candles", b_candles, symbol, tf, max(20, min(int(limit), 300)))


@router.get(BASE + "/results")
def results(request: Request):
    return _serve(request, "results", "results", b_results)


@router.get(BASE + "/portfolio-lab")
def portfolio_lab(request: Request):
    return _serve(request, "portfolio-lab", "lab", b_lab)


@router.get(BASE + "/school")
def school(request: Request):
    return _serve(request, "school", "school", b_school)


@router.get(BASE + "/system/health")
def system_health(request: Request):
    return _serve(request, "system/health", "health", b_health)


@router.get(BASE + "/meta")
def meta(request: Request):
    """Public-safe: no device needed (the app checks its version before pairing). Says nothing about trading."""
    ip = _ip(request)
    if not MA.rate_ok(("meta", ip), 30):
        return envelope(request, None, 429, "rate_limited")
    return envelope(request, b_meta())


# ------------------------------------------------------------------ Mobile P3 Part A: five backtest-bucket LAB wallets (read-only)
def _lab_demo(kind):
    from paper_trading import lab_buckets as LB
    base = {"demo": True, "paper_only": True, "disclaimer": LB.DISCLAIMER, "note": "DEMO DATA: synthetic numbers for app review, not real."}
    if kind == "lab5":
        return {**base, "snapshot": {"snapshot_id": "DEMO"}, "in_more_than_one": [], "ineligible": [],
                "wallets": [{"id": w, "name": n, "rule": r, "members": 0, "equity": 0.0, "pnl": 0.0, "pnl_pct": 0.0, "status": "empty",
                             "status_text": "No eligible strategy", "open_positions": 0, "closed_trades": 0} for w, n, r in LB.WALLETS]}
    if kind == "lab5_trades":
        return {**base, "items": [], "page": 1, "page_size": PAGE_SIZE, "total": 0, "has_more": False}
    if kind == "lab5_equity":
        return {**base, "points": [], "start_cash": 0.0}
    return {**base, "id": "LAB-1", "members_list": [], "open": [], "status": "empty"}


def _lab_id(wallet_id):
    w = str(wallet_id or "").upper()[:8]
    return w if re.fullmatch(r"LAB-[1-5]", w) else None


def _serve_lab(request, endpoint, kind, fn, *args):
    dev, err = authed(request, endpoint)
    if err is not None:
        return err
    if is_demo(dev):
        return envelope(request, _lab_demo(kind))
    try:
        data = snapshot((kind,) + args, lambda: fn(*args))
    except KeyError:
        return envelope(request, None, 404, "not_found")
    except Exception as e:
        return envelope(request, None, 503, f"unavailable:{type(e).__name__}")
    return envelope(request, data)


@router.get(BASE + "/lab/wallets")
def lab_wallets(request: Request):
    from paper_trading import lab_buckets as LB
    return _serve_lab(request, "lab/wallets", "lab5", LB.overview)


@router.get(BASE + "/lab/wallets/{wallet_id}")
def lab_wallet(wallet_id: str, request: Request):
    from paper_trading import lab_buckets as LB
    wid = _lab_id(wallet_id)
    if wid is None:
        dev, err = authed(request, "lab/wallets/{id}")
        return err if err is not None else envelope(request, None, 404, "not_found")
    return _serve_lab(request, "lab/wallets/{id}", "lab5_wallet", LB.detail, wid)


@router.get(BASE + "/lab/wallets/{wallet_id}/trades")
def lab_trades(wallet_id: str, request: Request, page: int = 1):
    from paper_trading import lab_buckets as LB
    wid = _lab_id(wallet_id)
    if wid is None:
        dev, err = authed(request, "lab/wallets/{id}/trades")
        return err if err is not None else envelope(request, None, 404, "not_found")
    return _serve_lab(request, "lab/wallets/{id}/trades", "lab5_trades", LB.trades, wid, max(1, min(int(page), 500)))


@router.get(BASE + "/lab/wallets/{wallet_id}/equity")
def lab_equity(wallet_id: str, request: Request):
    from paper_trading import lab_buckets as LB
    wid = _lab_id(wallet_id)
    if wid is None:
        dev, err = authed(request, "lab/wallets/{id}/equity")
        return err if err is not None else envelope(request, None, 404, "not_found")
    return _serve_lab(request, "lab/wallets/{id}/equity", "lab5_equity", LB.equity_curve, wid)


# ------------------------------------------------------------------ Mobile P3 Part B: owner controls (allow-list, control token)
def _no_store(status, body):
    return Response(json.dumps({"ok": status == 200, "data": body if status == 200 else None,
                                "error": None if status == 200 else body.get("error"), "ts": _ts()}, default=str),
                    status_code=status, media_type="application/json", headers={"Cache-Control": "no-store"})


@router.post(BASE + "/control/session")
async def control_session(request: Request):
    from sindhu_web import mobile_control as MC
    dev, err = authed(request, "control/session")
    if err is not None:
        return err
    b = await _json_body(request)
    from starlette.concurrency import run_in_threadpool
    status, body = await run_in_threadpool(MC.open_session, dev, b.get("reauth"))
    return _no_store(status, body)


@router.post(BASE + "/control/action")
async def control_action(request: Request):
    from sindhu_web import mobile_control as MC
    dev, err = authed(request, "control/action")
    if err is not None:
        return err
    b = await _json_body(request)
    from starlette.concurrency import run_in_threadpool
    status, body = await run_in_threadpool(MC.run_action, dev, request.headers.get("x-control-token"), request.headers.get("idempotency-key"), b)
    return _no_store(status, body)


# ------------------------------------------------------------------ Mobile P3 Part E: update check (public-safe, like /meta)
RELEASE = {"latest_version": "1.2.0", "min_supported_version": APP_MIN_VERSION, "published_at": "2026-11-21",
           "release_notes": "LAB controls + custom LAB, Edge card, performance strip, scorecard, leaderboard, heatmap, alerts, trade replay, widget lines, crash reports."}


@router.get(BASE + "/app_version")
def app_version(request: Request):
    ip = _ip(request)
    if not MA.rate_ok(("meta", ip), 30):
        return envelope(request, None, 429, "rate_limited")
    return envelope(request, {**RELEASE, "paper_only": True, "auto_install": False})


# ------------------------------------------------------------------ Mobile P3 Part D: push (feature flag, OFF; needs the owner's Firebase)
def push_enabled():
    return (os.environ.get("SINDHU_PUSH_ENABLED") or "off").strip().lower() == "on" and bool((os.environ.get("SINDHU_FCM_PROJECT_ID") or "").strip())


@router.post(BASE + "/push/register")
async def push_register(request: Request):
    dev, err = authed(request, "push/register")
    if err is not None:
        return err
    if not push_enabled():
        return envelope(request, None, 503, "push_disabled")
    return envelope(request, None, 501, "push_not_configured")
