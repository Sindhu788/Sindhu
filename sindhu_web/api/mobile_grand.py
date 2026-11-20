"""Grand plan API (Phases 1, 2, 4) for the owner app, under /api/mobile/v1. Same bearer auth, rate limits, audit and envelope as
mobile_v1. Read-only except: POST /notes (journal notes on paper trades, own table) and POST /alert_prefs (own state row).
Demo-scope devices get 403 demo_forbidden on everything except /flags (the demo app is offline, Phase 3). PAPER ONLY."""
import csv
import io
import json
import re
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Request
from fastapi.responses import Response

from sindhu_web.api import mobile_v1 as V

router = APIRouter()
BASE = V.BASE
_STRAT = re.compile(r"^(GP-S4[34]|S-A-vt|[0-9a-f]{12})$")
_WALLET = re.compile(r"^(LAB-[1-5]|MAIN)$")
_REF = re.compile(r"^(lab|research|main):[A-Za-z0-9_.:-]{1,80}$")
_TAG = re.compile(r"^[a-z0-9][a-z0-9-]{0,23}$")


def _auth(request, endpoint, allow_demo=False):
    dev, err = V.authed(request, endpoint)
    if err is not None:
        return None, err
    if V.is_demo(dev) and not allow_demo:
        return None, V.envelope(request, None, 403, "demo_forbidden")
    return dev, None


def _serve(request, endpoint, key, fn, ttl=None):
    dev, err = _auth(request, endpoint)
    if err is not None:
        return err
    try:
        data = V.snapshot(("grand",) + tuple(key), fn, ttl)
    except KeyError:
        return V.envelope(request, None, 404, "not_found")
    except Exception as e:
        return V.envelope(request, None, 503, f"unavailable:{type(e).__name__}")
    return V.envelope(request, data)


def _GR():
    from paper_trading import grand_risk
    return grand_risk


# ------------------------------------------------------------------ flags (remote flags for the app; local fallbacks live in the app)
@router.get(BASE + "/flags")
def flags(request: Request):
    dev, err = _auth(request, "flags", allow_demo=True)
    if err is not None:
        return err
    return V.envelope(request, {"flags": _GR().all_flags(), "paper_only": True})


# ------------------------------------------------------------------ Phase 1: research
def _exp_public(it):
    it = dict(it)
    it["config_id"] = it.pop("config_hash", None)
    return it


@router.get(BASE + "/research/experiments")
def experiments(request: Request, kind: str = "", strategy: str = "", page: int = 1):
    def build():
        from research import ledger
        from research.grand import ledger_rows
        try:
            ledger_rows.import_results()
        except Exception:
            pass
        d = ledger.list_experiments(kind=kind[:40] or None, strategy_id=strategy[:40] or None, page=max(1, min(page, 500)), page_size=V.PAGE_SIZE)
        d["items"] = [_exp_public(i) for i in d["items"]]
        return d
    return _serve(request, "research/experiments", ("exp", kind[:40], strategy[:40], page), build)


@router.get(BASE + "/research/experiments/{exp_id}")
def experiment(exp_id: str, request: Request):
    if not re.fullmatch(r"EXP-[0-9a-f]{12}", exp_id or ""):
        dev, err = _auth(request, "research/experiments/{id}")
        return err if err is not None else V.envelope(request, None, 404, "not_found")

    def build():
        from research import ledger
        return _exp_public(ledger.get(exp_id))
    return _serve(request, "research/experiments/{id}", ("exp1", exp_id), build)


@router.get(BASE + "/research/integrity")
def integrity(request: Request):
    def build():
        i = _GR().integrity()
        return {k: i.get(k) for k in ("window", "lockbox_from", "n_trials", "sr0_per_obs", "library_pbo", "summary", "strategies")}
    return _serve(request, "research/integrity", ("integrity",), build, 600)


@router.get(BASE + "/research/prereg")
def prereg(request: Request):
    def build():
        p = _GR().prereg()
        return {"prereg": p.get("prereg"), "prereg_commit": p.get("prereg_commit"), "window": p.get("window"),
                "results": {k: {x: v.get(x) for x in ("verdict", "criteria", "metrics", "btc", "pbo", "neighbourhood", "config", "survivorship_risk")}
                            for k, v in (p.get("results") or {}).items()},
                "note": "Pre-registered before any data was run. One run each. FAIL results are shown as they are."}
    return _serve(request, "research/prereg", ("prereg",), build, 600)


@router.get(BASE + "/research/health")
def health_cards(request: Request):
    return _serve(request, "research/health", ("health",), lambda: _GR().health_cards(), 300)


def _sid_or_404(request, endpoint, sid):
    if not _STRAT.fullmatch(sid or ""):
        dev, err = _auth(request, endpoint)
        return err if err is not None else V.envelope(request, None, 404, "not_found")
    return None


@router.get(BASE + "/research/health/{sid}")
def health_card(sid: str, request: Request):
    bad = _sid_or_404(request, "research/health/{id}", sid)
    return bad or _serve(request, "research/health/{id}", ("health1", sid), lambda: _GR().health_card(sid), 300)


@router.get(BASE + "/research/explorer/{sid}")
def explorer(sid: str, request: Request):
    bad = _sid_or_404(request, "research/explorer/{id}", sid)
    return bad or _serve(request, "research/explorer/{id}", ("explorer", sid), lambda: _GR().explorer(sid), 600)


# ------------------------------------------------------------------ Phase 2: risk, readiness, monitoring
@router.get(BASE + "/risk/readiness")
def readiness(request: Request):
    return _serve(request, "risk/readiness", ("readiness",), lambda: _GR().readiness_all(), 300)


@router.get(BASE + "/risk/decay")
def decay(request: Request):
    def build():
        g = _GR()
        return {"items": g.decay_report(), "lab_paused": g.lab_paused_strategies(), "autopause_flag": g.flag("k2_lab_autopause"),
                "rule": f"CUSUM on R per trade vs the backtest expectancy (k={g.CUSUM_K}, h={g.CUSUM_H}, at least {g.CUSUM_MIN_TRADES} trades). "
                        "LAB: alert + pause new entries. MAIN: alert only."}
    return _serve(request, "risk/decay", ("decay",), build, 120)


@router.get(BASE + "/risk/breakers")
def breakers(request: Request):
    def build():
        from paper_trading import lab_buckets as LB
        g = _GR()
        lab = []
        for wid, _n, _r in LB.WALLETS:
            try:
                lab.append(g.lab_breaker_state(wid))
            except Exception as e:
                lab.append({"wallet_id": wid, "error": type(e).__name__})
        return {"lab": lab, "main_shadow": g.state_get("main_shadow_last") or g.main_shadow(), "rules": g.BREAKER,
                "emergency_stop": g.flag("lab_emergency_stop"), "breakers_flag": g.flag("k3_lab_breakers")}
    return _serve(request, "risk/breakers", ("breakers",), build, 60)


@router.get(BASE + "/risk/portfolio")
def portfolio(request: Request):
    return _serve(request, "risk/portfolio", ("portfolio",), lambda: _GR().portfolio_report(), 1800)


@router.get(BASE + "/risk/regime")
def regime(request: Request):
    return _serve(request, "risk/regime", ("regime",), lambda: _GR().regime(), 300)


@router.get(BASE + "/risk/signals")
def signals(request: Request):
    return _serve(request, "risk/signals", ("signals",), lambda: _GR().market_signals(), 600)


@router.get(BASE + "/risk/data_quality")
def data_quality(request: Request):
    def build():
        st = _GR().state_get("dq_state") or {}
        return {"last": st.get("last"), "retry_attempts": st.get("fails", 0), "last_ok": st.get("last_ok")}
    return _serve(request, "risk/data_quality", ("dq",), build, 60)


@router.get(BASE + "/forward_test")
def forward_test(request: Request):
    return _serve(request, "forward_test", ("forward",), lambda: _GR().forward_test(), 300)


@router.get(BASE + "/ops/backup")
def backup(request: Request):
    return _serve(request, "ops/backup", ("backup",), lambda: _GR().backup_status(), 120)


# ------------------------------------------------------------------ Phase 4: usability
@router.get(BASE + "/today")
def today(request: Request):
    return _serve(request, "today", ("today",), lambda: _GR().today_card(), 60)


@router.get(BASE + "/changes")
def changes(request: Request, since: str = ""):
    s = since[:40]
    return _serve(request, "changes", ("changes", s[:16]), lambda: _GR().changes_since(s), 60)


SCREENS = [("Home", "/home"), ("Lab wallets", "/lab/wallets"), ("Research hub", "/research"), ("Forward test", "/research/forward"),
           ("Readiness", "/research/readiness"), ("Risk", "/research/risk"), ("Backup", "/more/backup"), ("Journal", "/journal"),
           ("Glossary", "/more/glossary"), ("Help & FAQ", "/more/help"), ("Settings", "/more"), ("Compare", "/research/compare")]


def search_index():
    g = _GR()
    items = [{"kind": "screen", "id": r, "title": t, "route": r} for t, r in SCREENS]
    items += [{"kind": "wallet", "id": w, "title": f"{w} {n}", "route": f"/lab/wallets/{w}"} for w, n, _r in __import__("paper_trading.lab_buckets", fromlist=["x"]).WALLETS]
    items.append({"kind": "wallet", "id": "MAIN", "title": "MAIN paper wallet", "route": "/wallet"})
    for c in g.health_cards()["items"]:
        items.append({"kind": "strategy", "id": c["strategy_id"], "title": c.get("name") or c["strategy_id"], "route": f"/research/health/{c['strategy_id']}",
                      "subtitle": c.get("verdict")})
    items.append({"kind": "strategy", "id": "S-A-vt", "title": "S-A-vt forward test", "route": "/research/forward"})
    try:
        for r in g._rows("SELECT id, wallet_id, symbol, closed_at FROM lab_trades ORDER BY closed_at DESC LIMIT 200"):
            items.append({"kind": "trade", "id": r["id"], "title": f"{r['wallet_id']} {r['symbol']} {str(r['closed_at'])[:10]}",
                          "route": f"/lab/wallets/{r['wallet_id']}"})
    except Exception:
        pass
    return items


@router.get(BASE + "/search")
def search(request: Request, q: str = ""):
    term = re.sub(r"[^\w .:+-]", "", q)[:60].strip().lower()

    def build():
        if len(term) < 2:
            return {"q": term, "items": []}
        idx = V.snapshot(("grand", "search_index"), search_index, 300)
        hits = [i for i in idx if term in (i["title"] + " " + i["id"] + " " + i.get("subtitle", "") + " " + i["kind"]).lower()]
        return {"q": term, "items": hits[:40], "total": len(hits)}
    return _serve(request, "search", ("search", term), build, 30)


def summary_text(kind="daily", now=None):
    g = _GR()
    now = now or datetime.now(timezone.utc)
    days = 7 if kind == "weekly" else 1
    t = g.today_card(now)
    ft = g.forward_test(now=now)
    rg = g.regime(now)
    ms = g.state_get("main_shadow_last") or {}
    lines = [f"SINDHU {kind} summary - {now.strftime('%Y-%m-%d %H:%M')} UTC (paper only)",
             f"Status: {t['text_en']} / {t['text_hi']}",
             f"MAIN paper wallet: equity {ms.get('equity', '?')} USD, open positions {ms.get('open_positions', '?')} (read-only)",
             f"S-A-vt forward test: {ft.get('days_remaining')} days to 2027-02-15; return {ft.get('return_pct', 0)} % vs BTC {ft.get('btc_return_pct', 0)} %",
             f"Market weather: {rg.get('label_en')} / {rg.get('label_hi')}"]
    try:
        from paper_trading import lab_buckets as LB
        for wid, name, _r in LB.WALLETS:
            n = LB.wallet_numbers(wid)
            lines.append(f"{wid} {name}: equity {n['equity']:.2f} USD ({n['pnl_pct']:+.2f} %), open {n['open_positions']}, closed {n['closed_trades']}")
    except Exception:
        pass
    ch = g.changes_since((now - timedelta(days=days)).isoformat(), now)
    lines.append(f"Changes in the last {days} day(s): {ch['count']}")
    lines += ["- " + e["text"] for e in ch["items"][:10]]
    s = (g.prereg().get("results") or {})
    if s:
        lines.append("Research: S43 " + (s.get("GP-S43") or {}).get("verdict", "?") + ", S44 " + (s.get("GP-S44") or {}).get("verdict", "?")
                     + "; 42 library strategies: 0 passed the deflated Sharpe test.")
    lines.append("Paper trading only. No real money is used.")
    return lines


@router.get(BASE + "/summary/{kind}")
def summary(kind: str, request: Request):
    if kind not in ("daily", "weekly"):
        dev, err = _auth(request, "summary/{kind}")
        return err if err is not None else V.envelope(request, None, 404, "not_found")
    return _serve(request, "summary/{kind}", ("summary", kind), lambda: {"kind": kind, "lines": summary_text(kind)}, 120)


def pdf_bytes(title, lines):
    """Minimal one-font text PDF (no third-party library). Latin-1 only; other characters become '?'."""
    def esc(s):
        s = s.encode("latin-1", "replace").decode("latin-1")
        return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    pages, cur = [], []
    for ln in [title, ""] + list(lines):
        while len(ln) > 95:
            cur.append(ln[:95])
            ln = "  " + ln[95:]
            if len(cur) >= 60:
                pages.append(cur); cur = []
        cur.append(ln)
        if len(cur) >= 60:
            pages.append(cur); cur = []
    if cur or not pages:
        pages.append(cur)
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for p in pages:
        stream = "BT /F1 10 Tf 40 800 Td 13 TL " + " ".join(f"({esc(x)}) '" for x in p) + " ET"
        objs.append(f"<< /Length {len(stream.encode('latin-1'))} >>\nstream\n{stream}\nendstream")
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents {len(objs)} 0 R >>")
        kids.append(len(objs))
    objs[1] = f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>"
    out = io.BytesIO()
    out.write(b"%PDF-1.4\n")
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(out.tell())
        out.write(f"{i} 0 obj\n{o}\nendobj\n".encode("latin-1"))
    x = out.tell()
    out.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode())
    for o in offs:
        out.write(f"{o:010d} 00000 n \n".encode())
    out.write(f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n".encode())
    return out.getvalue()


def _file(data, media, name):
    return Response(data, media_type=media, headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"})


@router.get(BASE + "/summary/{kind}/pdf")
def summary_pdf(kind: str, request: Request):
    dev, err = _auth(request, "summary/{kind}/pdf")
    if err is not None:
        return err
    if kind not in ("daily", "weekly"):
        return V.envelope(request, None, 404, "not_found")
    try:
        return _file(pdf_bytes(f"SINDHU {kind} summary (paper only)", summary_text(kind)), "application/pdf", f"sindhu_{kind}_summary.pdf")
    except Exception as e:
        return V.envelope(request, None, 503, f"unavailable:{type(e).__name__}")


EXPORTS = ("lab_trades", "experiments", "health")


def export_rows(what):
    g = _GR()
    if what == "lab_trades":
        return g._rows("SELECT wallet_id, strategy_id, symbol, side, entry_price, exit_price, qty, notional, fee_entry, fee_exit, pnl, opened_at, "
                       "closed_at, close_reason FROM lab_trades ORDER BY closed_at DESC LIMIT 5000")
    if what == "experiments":
        from research import ledger
        from research.grand import ledger_rows
        try:
            ledger_rows.import_results()
        except Exception:
            pass
        rows = ledger.list_experiments(page=1, page_size=1000)["items"]
        return [{"id": r["id"], "kind": r["kind"], "strategy_id": r["strategy_id"], "name": r["name"], "verdict": r["verdict"],
                 "code_commit": r["code_commit"], "created_at": r["created_at"], "metrics": json.dumps(r["metrics"], default=str)} for r in rows]
    return [{k: v for k, v in c.items()} for c in g.health_cards()["items"]]


@router.get(BASE + "/export/{name}")
def export(name: str, request: Request):
    """U19: owner app only (never demo): CSV or PDF of LAB trades, the experiments ledger or the strategy health cards."""
    dev, err = _auth(request, "export/{name}")
    if err is not None:
        return err
    m = re.fullmatch(r"([a-z_]+)\.(csv|pdf)", name or "")
    if not m or m.group(1) not in EXPORTS:
        return V.envelope(request, None, 404, "not_found")
    what, fmt = m.groups()
    try:
        rows = export_rows(what)
    except Exception as e:
        return V.envelope(request, None, 503, f"unavailable:{type(e).__name__}")
    rows = [V.mask(r) for r in rows]
    if fmt == "csv":
        buf = io.StringIO()
        cols = sorted({k for r in rows for k in r}) or ["empty"]
        w = csv.DictWriter(buf, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("'" + str(v) if isinstance(v, str) and v[:1] in "=+-@" else v) for k, v in r.items()})   # CSV-injection safe
        return _file(buf.getvalue().encode("utf-8"), "text/csv", f"sindhu_{what}.csv")
    lines = [" | ".join(f"{k}={r[k]}" for k in sorted(r)) for r in rows] or ["(no rows)"]
    return _file(pdf_bytes(f"SINDHU export: {what} (paper only)", lines), "application/pdf", f"sindhu_{what}.pdf")


def _wallet_side(wid):
    if wid == "MAIN":
        ms = _GR().state_get("main_shadow_last") or _GR().main_shadow()
        return {"id": "MAIN", "kind": "wallet", "equity": ms.get("equity"), "drawdown_pct": ms.get("drawdown_pct"), "open_positions": ms.get("open_positions"),
                "read_only": True}
    from paper_trading import lab_buckets as LB
    n = LB.wallet_numbers(wid)
    return {"id": wid, "kind": "wallet", **{k: n[k] for k in ("equity", "pnl_pct", "open_positions", "closed_trades", "members", "status")}}


def _strat_side(sid):
    c = _GR().health_card(sid)
    i = c.get("integrity") or {}
    return {"id": sid, "kind": "strategy", "name": c.get("name"), "verdict": c.get("verdict"), "trades": c.get("trades"), "dsr": c.get("dsr"),
            "sharpe_r4": i.get("sharpe_r4"), "net_total_r4": i.get("net_total_r4"), "fee_drag_share": c.get("fee_drag_share"),
            "wf_share_positive": i.get("wf_share_positive")}


@router.get(BASE + "/compare")
def compare(request: Request, a: str = "", b: str = ""):
    a, b = a[:20], b[:20]

    def side(x):
        if _WALLET.fullmatch(x):
            return _wallet_side(x)
        if _STRAT.fullmatch(x) and x != "S-A-vt":
            return _strat_side(x)
        raise KeyError(x)
    return _serve(request, "compare", ("compare", a, b), lambda: {"a": side(a), "b": side(b)}, 120)


# ------------------------------------------------------------------ U18 journal notes + tags (own table), U13 alert preferences
_NOTES_DDL = "CREATE TABLE IF NOT EXISTS trade_notes (ref TEXT PRIMARY KEY, note TEXT, tags TEXT, device_id TEXT, updated_at TEXT)"
_notes_ready = [None]


def _notes_ensure():
    g = _GR()
    if _notes_ready[0] == g._ident():
        return
    from data_engine import db_backend
    with g._conn() as c:
        c.execute(_NOTES_DDL)
        if db_backend.IS_POSTGRES:
            c.execute("ALTER TABLE trade_notes ENABLE ROW LEVEL SECURITY")
            c.execute("REVOKE ALL ON trade_notes FROM anon, authenticated")
    _notes_ready[0] = g._ident()


@router.get(BASE + "/notes")
def notes(request: Request, ref: str = "", tag: str = ""):
    dev, err = _auth(request, "notes")
    if err is not None:
        return err
    _notes_ensure()
    g = _GR()
    if ref:
        if not _REF.fullmatch(ref):
            return V.envelope(request, None, 400, "bad_ref")
        rows = g._rows("SELECT ref, note, tags, updated_at FROM trade_notes WHERE ref = ?", (ref,))
    else:
        rows = g._rows("SELECT ref, note, tags, updated_at FROM trade_notes ORDER BY updated_at DESC LIMIT 200")
    for r in rows:
        r["tags"] = [t for t in (r["tags"] or "").split(",") if t]
    if tag:
        rows = [r for r in rows if tag in r["tags"]]
    return V.envelope(request, {"items": rows})


@router.post(BASE + "/notes")
async def notes_save(request: Request):
    dev, err = _auth(request, "notes:save")
    if err is not None:
        return err
    b = await V._json_body(request)
    ref, note, tags = str(b.get("ref") or ""), str(b.get("note") or ""), b.get("tags") or []
    if not _REF.fullmatch(ref):
        return V.envelope(request, None, 400, "bad_ref")
    if len(note) > 1000 or not isinstance(tags, list) or len(tags) > 8 or not all(isinstance(t, str) and _TAG.fullmatch(t) for t in tags):
        return V.envelope(request, None, 400, "bad_input")
    _notes_ensure()
    g = _GR()
    now = datetime.now(timezone.utc).isoformat()
    with g._conn() as c:
        c.execute("DELETE FROM trade_notes WHERE ref = ?", (ref,))
        if note.strip() or tags:
            c.execute("INSERT INTO trade_notes (ref, note, tags, device_id, updated_at) VALUES (?,?,?,?,?)", (ref, note, ",".join(tags), dev["id"], now))
    return V.envelope(request, {"ref": ref, "saved": bool(note.strip() or tags), "updated_at": now})


PREF_DEFAULT = {"quiet_from": None, "quiet_to": None, "min_level": "info", "decay_alerts": True, "data_alerts": True, "lab_daily_loss_pct": 5.0}


def alert_prefs():
    return {**PREF_DEFAULT, **(_GR().state_get("alert_prefs") or {}), "quiet_hours_timezone": "PKT (UTC+5)"}


@router.get(BASE + "/alert_prefs")
def get_prefs(request: Request):
    dev, err = _auth(request, "alert_prefs")
    if err is not None:
        return err
    return V.envelope(request, alert_prefs())


@router.post(BASE + "/alert_prefs")
async def set_prefs(request: Request):
    dev, err = _auth(request, "alert_prefs:save")
    if err is not None:
        return err
    b = await V._json_body(request)
    p = alert_prefs()
    for k in ("quiet_from", "quiet_to"):
        if k in b:
            v = b[k]
            if v is not None and not (isinstance(v, int) and 0 <= v <= 23):
                return V.envelope(request, None, 400, "bad_input")
            p[k] = v
    if "min_level" in b:
        if b["min_level"] not in ("info", "warning", "critical"):
            return V.envelope(request, None, 400, "bad_input")
        p["min_level"] = b["min_level"]
    for k in ("decay_alerts", "data_alerts"):
        if k in b:
            p[k] = bool(b[k])
    if "lab_daily_loss_pct" in b:
        try:
            v = float(b["lab_daily_loss_pct"])
        except Exception:
            return V.envelope(request, None, 400, "bad_input")
        if not 1.0 <= v <= 20.0:
            return V.envelope(request, None, 400, "bad_input")
        p["lab_daily_loss_pct"] = v
    p.pop("quiet_hours_timezone", None)
    _GR().state_set("alert_prefs", p)
    return V.envelope(request, p)
