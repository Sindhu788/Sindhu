"""GGM W8: one "Alerts & Errors" view (read-only): every alert the server sent (grand/GGM alert history), heartbeat problems (m1_alerts),
data-quality state, decay pauses, LAB circuit breakers, catch-ups (scan gaps + tracker backfills), execution-quality alert and job errors,
each with a plain-language explanation. PAPER ONLY. Nothing here changes anything."""
import json

EXPLAIN = {
    "alert": ("Server ne Telegram par ye message bheja.", "The server sent this message on Telegram."),
    "heartbeat": ("Server ki apni jaanch (har 10 min) mein ye masla mila.", "The server's own 10-minute check found this problem."),
    "data_quality": ("Market data (BTC/ETH ghante ke bars) mein gadbad: missing, purana ya ajeeb bar.", "Market data problem: missing, stale or odd bars."),
    "decay": ("Decay monitor: strategy ke live nateeje backtest se kaafi bure, isliye LAB mein naye trades ruk gaye.", "Decay monitor paused new LAB entries."),
    "breaker": ("Circuit breaker: LAB wallet ka aaj ka nuksan ya drawdown had se zyada, size kam ya entries band.", "A LAB circuit breaker is active."),
    "scan_gap": ("Server so gaya tha (free plan); us dauraan scans nahi hue.", "The free server slept; no scans ran in this window."),
    "tracker_backfill": ("Forward-test tracker ka chhoota din band candles se baad mein bhara gaya (marked backfilled).", "A missed tracker day was backfilled."),
    "execution": ("Paper fills cost model se alag nikle.", "Paper fills deviated from the cost model."),
    "job_error": ("Background job mein galti; baaki system chalta raha.", "A background job failed; the rest kept running."),
}


def _G():
    from paper_trading import grand_risk
    return grand_risk


def _ev(kind, at, title, detail="", level="info", status="open"):
    hi, en = EXPLAIN.get(kind, ("", ""))
    return {"kind": kind, "at": at, "title": str(title)[:200], "detail": str(detail)[:500], "level": level, "status": status, "explain_hi": hi, "explain_en": en}


def collect(limit=300):
    G = _G()
    out = []
    for a in (G.state_get("alert_log", []) or [])[-200:]:
        out.append(_ev("alert", a.get("at"), a.get("text", "")[:120], a.get("text", ""), "info", "sent"))
    try:
        for r in G._rows("SELECT code, title, detail, opened_at, last_sent_at, sends, resolved_at FROM m1_alerts"):
            out.append(_ev("heartbeat", r.get("resolved_at") or r.get("last_sent_at") or r.get("opened_at"), r["title"], r.get("detail") or "",
                           "ok" if r.get("resolved_at") else "bad", "resolved" if r.get("resolved_at") else "open"))
    except Exception:
        pass
    dq = G.state_get("dq_state") or {}
    for p in (dq.get("problems") or []) if isinstance(dq, dict) else []:
        out.append(_ev("data_quality", dq.get("checked") or dq.get("at"), p.get("text", "data problem"), p.get("kind", ""), "warn"))
    for sid, v in (G.lab_paused_strategies() or {}).items():
        out.append(_ev("decay", (v or {}).get("at"), f"LAB strategy {sid} auto-paused", (v or {}).get("why", ""), "warn"))
    try:
        from paper_trading import lab_buckets as LB
        for wid in LB.WALLET_IDS:
            b = G.lab_breaker_state(wid)
            if b.get("daily_stop") or (b.get("size_multiplier") or 1) < 1:
                out.append(_ev("breaker", G.now_utc().isoformat(), f"{wid}: " + ("daily loss stop" if b.get("daily_stop") else f"size x{b['size_multiplier']}"),
                               f"day {b.get('day_change_pct')} %, drawdown {b.get('drawdown_pct')} %", "warn"))
    except Exception:
        pass
    try:
        from paper_trading import ggm_jobs as J
        for e in J.catchup_log()[-100:]:
            if e.get("kind") == "scan_gap":
                out.append(_ev("scan_gap", e.get("gap_start"), f"Scans ruke: {e.get('minutes')} min", e.get("action", ""), "warn", "logged"))
            else:
                out.append(_ev("tracker_backfill", e.get("logged_at"), f"Tracker backfill {e.get('day')} ({e.get('tracker_key')})", e.get("reason", ""), "info", "done"))
    except Exception:
        pass
    try:
        from paper_trading import ggm_trading as T
        q = T.execution_quality(limit=50)
        if q.get("alert"):
            out.append(_ev("execution", G.now_utc().isoformat(), "Execution quality alert", f"avg deviation {q['avg_deviation_pp_last20']} pp", "warn"))
    except Exception:
        pass
    tl = G.state_get("tick_last") or {}
    for job, res in ((tl.get("jobs") or {}) if isinstance(tl, dict) else {}).items():
        if res != "ok":
            out.append(_ev("job_error", tl.get("at"), f"Job {job} failed", res, "bad"))
    out = [e for e in out if e.get("at")]
    out.sort(key=lambda e: str(e["at"]), reverse=True)
    counts = {}
    for e in out:
        counts[e["kind"]] = counts.get(e["kind"], 0) + 1
    return {"items": out[:limit], "counts": counts, "kinds": {k: {"hi": v[0], "en": v[1]} for k, v in EXPLAIN.items()}, "paper_only": True}


def log_alert(text, now_iso):
    """Called by grand_risk._send: keep the last 300 alert texts (no secrets are ever in alert texts)."""
    G = _G()
    log = G.state_get("alert_log", []) or []
    log.append({"at": now_iso, "text": str(text)[:1000]})
    G.state_set("alert_log", log[-300:])


def drill_now(send=None):
    """W9: owner-triggered restore drill (into a scratch database, live data untouched) -> result."""
    G = _G()
    if not G.flag("w9_restore_button"):
        raise PermissionError("feature off")
    last = G.state_get("drill_button_last") or {}
    now = G.now_utc()
    try:
        from datetime import datetime
        if last.get("at") and (now - datetime.fromisoformat(last["at"])).total_seconds() < 600:
            raise ValueError("ek drill 10 minute mein ek baar / one drill per 10 minutes")
    except ValueError:
        raise
    except Exception:
        pass
    G.state_set("drill_button_last", {"at": now.isoformat()})
    res = G.restore_drill(now, send)
    return json.loads(json.dumps(res, default=str))
