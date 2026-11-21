"""GGM periodic jobs (called from grand_risk.tick -> m1_watch tick, every ~10 min, fail-soft per job). PAPER ONLY; MAIN / tracker untouched.

  savt_alert         T10: Telegram message when the S-A-vt forward-test position opens / closes / changes (tracker read-only)
  execution_check    T2: hourly execution-quality deviation alert (once per day)
  scan_gaps          W1: detect missed scan windows after the free server slept; log every catch-up; the tracker's own missed-day backfill
                     (m1_watch.backfill_missing) stays the catch-up for the forward test; the paper engine is NOT re-run for missed windows
                     (that would open MAIN / LAB trades late with stale prices - see docs/RESEARCH_DECISIONS.md GGM-D3)
  scoreboard         R5: monthly Edge scoreboard on the 1st (stored, web page, PDF, Telegram summary)"""
import json
import os
from datetime import datetime, timedelta, timezone

SCAN_GAP_MIN = 25            # scans run every few minutes when awake; a gap longer than this = the server slept or the engine stalled
LOG_MAX = 300


def _G():
    from paper_trading import grand_risk
    return grand_risk


def _ts(v):
    from paper_trading.ggm import _ts as t
    return t(v)


# ------------------------------------------------------------------ W1 scan gaps / catch-up log
def catchup_log():
    return _G().state_get("ggm_catchup_log", []) or []


def _log(entry):
    G = _G()
    log = catchup_log()
    log.append(entry)
    G.state_set("ggm_catchup_log", log[-LOG_MAX:])


def scan_gaps(now=None, hours=24, rows=None):
    """Find gaps between consecutive scans in the last `hours`. Each new gap is logged once (key = gap start)."""
    now = now or datetime.now(timezone.utc)
    if rows is None:
        try:
            rows = _G()._rows("SELECT started_at FROM paper_scan_log WHERE started_at >= ? ORDER BY started_at",
                              ((now - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M:%S"),))
        except Exception:
            rows = []
    ts = [t for t in (_ts(r["started_at"]) for r in rows) if t]
    seen = {e.get("gap_start") for e in catchup_log() if e.get("kind") == "scan_gap"}
    new = []
    for a, b in zip(ts, ts[1:]):
        mins = (b - a).total_seconds() / 60
        if mins > SCAN_GAP_MIN and a.isoformat() not in seen:
            e = {"kind": "scan_gap", "gap_start": a.isoformat(), "gap_end": b.isoformat(), "minutes": round(mins, 1), "logged_at": now.isoformat(),
                 "action": "logged; forward-test tracker uses its own missed-day backfill; the paper engine is not re-run for missed windows"}
            _log(e)
            new.append(e)
    try:                                       # the tracker's missed-day backfill events (m1_backfill_log) appear in the same log
        for r in _G()._rows("SELECT day, key, reason, backfilled_at FROM m1_backfill_log ORDER BY backfilled_at DESC LIMIT 50"):
            k = f"{r['day']}|{r['key']}"
            if k not in {e.get("key") for e in catchup_log() if e.get("kind") == "tracker_backfill"}:
                _log({"kind": "tracker_backfill", "key": k, "day": r["day"], "tracker_key": r["key"], "reason": r["reason"], "logged_at": r["backfilled_at"]})
    except Exception:
        pass
    return new


def scan_gap_alert(now=None, send=None):
    new = scan_gaps(now)
    if new:
        G = _G()
        longest = max(new, key=lambda e: e["minutes"])
        G._send(G.plain_alert(f"Server ya engine {len(new)} baar so gaya tha (sab se lamba {longest['minutes']:.0f} min). Us dauraan scans nahi hue.",
                              "Gap log ho gaya. Forward-test tracker ka missed din apne aap backfill hota hai; paper engine purane signals dobara nahi chalata.",
                              "Agar bar bar ho: docs/KEEP_AWAKE.md (paid plan ya uptime ping)."), send)
    return new


# ------------------------------------------------------------------ R5 monthly scoreboard
def build_scoreboard(month=None, now=None):
    """month = 'YYYY-MM' that just ended (default: previous month)."""
    now = now or datetime.now(timezone.utc)
    if not month:
        first = now.replace(day=1)
        month = (first - timedelta(days=1)).strftime("%Y-%m")
    from paper_trading import ggm, ggm_trading as T
    e = ggm.edge_status()
    hm = {r["id"]: r for r in T.heatmap()["rows"]}
    lab_rows = []
    for wid, r in hm.items():
        if wid in ("MAIN_WALLET", "SAVT"):
            continue
        m = r["months"].get(month) or {}
        lab_rows.append({"wallet": r["label"], "ret_pct": m.get("ret_pct"), "trades": m.get("trades") or 0, "few": m.get("few", True)})
    main_m = hm.get("MAIN_WALLET", {}).get("months", {}).get(month) or {}
    fw_m = hm.get("SAVT", {}).get("months", {}).get(month) or {}
    preregs = []
    try:
        from paper_trading import ggm_prereg
        preregs = [p for p in ggm_prereg.list_all() if str(p.get("created_at") or "")[:7] == month]
    except Exception:
        preregs = []
    decisions = []
    try:
        decisions = [ln.strip() for ln in open(os.path.join(ggm.ROOT, "docs", "RESEARCH_DECISIONS.md"), encoding="utf-8") if month in ln][:10]
    except Exception:
        decisions = []
    sb = {"month": month, "generated_utc": now.isoformat(), "passing": e["passing"], "total": e["total"], "forward_day": e["forward_day"],
          "forward_return_pct": e["forward_return_pct"], "forward_btc_pct": e["forward_btc_pct"], "forward_month_pct": fw_m.get("ret_pct"),
          "main_month": {"ret_pct": main_m.get("ret_pct"), "trades": main_m.get("trades") or 0},
          "lab_month": lab_rows, "lab_after_fees_total_pct": e["lab_after_fees_pct"],
          "preregistrations": [{"id": p["id"], "title": p["title"], "status": p["status"]} for p in preregs], "decisions": decisions, "paper_only": True}
    sb["text"] = scoreboard_text(sb)
    return sb


def scoreboard_text(sb):
    L = [f"SINDHU Edge scoreboard - {sb['month']} (paper only)",
         f"Pass strategies: {sb['passing']}/{sb['total']}",
         f"Forward test (S-A-vt): day {sb['forward_day'] or 0}/90; total {sb['forward_return_pct'] if sb['forward_return_pct'] is not None else '--'}% "
         f"vs BTC {sb['forward_btc_pct'] if sb['forward_btc_pct'] is not None else '--'}%; this month {sb['forward_month_pct'] if sb['forward_month_pct'] is not None else '--'}%",
         f"MAIN this month: {sb['main_month']['trades']} trades, {sb['main_month']['ret_pct'] if sb['main_month']['ret_pct'] is not None else '--'}%",
         f"LAB total after fees: {sb['lab_after_fees_total_pct'] if sb['lab_after_fees_total_pct'] is not None else '--'}%"]
    for r in sb["lab_month"]:
        L.append(f"  {r['wallet']}: {r['trades']} trades, {r['ret_pct'] if r['ret_pct'] is not None else '--'}%" + (" (data kam hai)" if r["few"] else ""))
    L.append(f"New pre-registrations: {len(sb['preregistrations'])}" + "".join(f"\n  {p['id']} {p['title']} [{p['status']}]" for p in sb["preregistrations"]))
    L.append(f"Decisions this month: {len(sb['decisions'])}")
    L.append("MAIN, LAB and the forward test are separate numbers; nothing here is a recommendation.")
    return "\n".join(L)


def pdf_bytes(title, lines):
    """Tiny dependency-free PDF (A4, Helvetica, text only, auto page breaks). Latin-1 text; other characters become '?'."""
    def esc(s):
        return s.encode("latin-1", "replace").decode("latin-1").replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    pages, cur = [], []
    for ln in [title, ""] + list(lines):
        while len(ln) > 95:
            cur.append(ln[:95])
            ln = "  " + ln[95:]
            if len(cur) >= 60:
                pages.append(cur)
                cur = []
        cur.append(ln)
        if len(cur) >= 60:
            pages.append(cur)
            cur = []
    if cur:
        pages.append(cur)
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for i, pg in enumerate(pages):
        body = "BT /F1 10 Tf 50 800 Td 13 TL " + " ".join(f"({esc(x)}) Tj T*" for x in pg) + " ET"
        if i == 0:
            body = body.replace("/F1 10 Tf", "/F1 10 Tf", 1)
        objs.append(f"<< /Length {len(body.encode('latin-1'))} >>\nstream\n{body}\nendstream")
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents {len(objs)} 0 R >>")
        kids.append(len(objs))
    objs[1] = f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>"
    out = b"%PDF-1.4\n"
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f"{i} 0 obj\n{o}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode() + "".join(f"{o:010d} 00000 n \n" for o in offs).encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return out


def scoreboards():
    return _G().state_get("ggm_scoreboards", {}) or {}


def monthly_scoreboard(now=None, send=None, force=False):
    now = now or datetime.now(timezone.utc)
    G = _G()
    if not G.flag("ggm_scoreboard"):
        return None
    sb = build_scoreboard(now=now)
    all_sb = scoreboards()
    if sb["month"] in all_sb and not force:
        return all_sb[sb["month"]]
    all_sb[sb["month"]] = sb
    G.state_set("ggm_scoreboards", dict(sorted(all_sb.items())[-24:]))
    G._send(sb["text"], send)
    return sb


# ------------------------------------------------------------------ tick
def tick(now=None, send=None):
    now = now or datetime.now(timezone.utc)
    G = _G()
    done = {}
    from paper_trading import ggm_trading as T
    from paper_trading import lab_exits
    jobs = [("savt_alert", lambda: T.savt_alert(send)), ("lab_exit_profiles", lambda: lab_exits.apply(now=now))]
    hour = now.strftime("%Y-%m-%dT%H")
    if G.state_get("ggm_hourly") != hour:
        jobs += [("exec_quality", lambda: T.execution_check(send)), ("scan_gaps", lambda: G.flag("w1_catchup") and scan_gap_alert(now, send)),
                 ("hourly_mark", lambda: G.state_set("ggm_hourly", hour))]
    if not os.environ.get("PYTEST_CURRENT_TEST"):
        from paper_trading import ggm_history_sync
        jobs.append(("history_sync", lambda: ggm_history_sync.maybe_start(now)))
        from paper_trading import ggm_daily_fwd
        jobs.append(("daily_fwd", lambda: ggm_daily_fwd.maybe_start(now, send)))
        from paper_trading import nx_reliability
        jobs.append(("nx_heartbeat", lambda: nx_reliability.heartbeat_maybe(now, send)))
        from paper_trading import chartlab
        jobs.append(("chartlab_autoscan", lambda: chartlab.autoscan_maybe(now)))
    if G.flag("m3_crash_reports") and now.hour >= 4 and G.state_get("ggm_crash_day") != now.strftime("%Y-%m-%d"):
        from paper_trading import ggm_crash
        jobs.append(("crash_summary", lambda: (ggm_crash.daily_summary(now, send), G.state_set("ggm_crash_day", now.strftime("%Y-%m-%d")))))
    if now.day == 1 and now.hour >= 3:
        jobs.append(("scoreboard", lambda: monthly_scoreboard(now, send)))
    for name, fn in jobs:
        try:
            fn()
            done[name] = "ok"
        except Exception as e:
            done[name] = type(e).__name__
    return done
