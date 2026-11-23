"""MASTER PLAN V3 X06 runtime wiring: owner-editable macro event list.

File (JSON, NOT a secret): env SINDHU_MACRO_EVENTS_FILE, default
<DATA_DIR>/macro_events.json. Shape:
  {"source": "...", "last_updated": "YYYY-MM-DD",
   "events": [{"name": "US CPI", "time_utc": "2026-12-10T13:30:00Z"}]}
An empty, missing, malformed or stale (last_updated older than STALE_DAYS, or
no future event) list makes the filter do NOTHING; status() says so. Never raises.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone

from paper_trading import risk_v3

STALE_DAYS = 45
ENV_VAR = "SINDHU_MACRO_EVENTS_FILE"


def events_path():
    p = (os.environ.get(ENV_VAR) or "").strip()
    if p:
        return p
    try:
        from data_engine import config as base_config
        return os.path.join(base_config.DATA_DIR, "macro_events.json")
    except Exception:
        return os.path.join("data", "macro_events.json")


def _now(now):
    if now is None:
        return datetime.now(timezone.utc)
    return risk_v3._to_dt(now)


def load(now=None, path=None):
    """Return (events, status_string, active). active False => filter does nothing."""
    path = path or events_path()
    try:
        if not os.path.isfile(path):
            return [], "event filter inactive: no events file (filter does nothing)", False
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return [], "event filter inactive: events file malformed (filter does nothing)", False
        events = [e for e in (data.get("events") or []) if isinstance(e, dict)]
        if not events:
            return [], "event filter inactive: event list is empty (filter does nothing)", False
        t = _now(now)
        source = str(data.get("source") or "unknown source")
        try:
            updated = risk_v3._to_dt(data.get("last_updated"))
        except Exception:
            return events, f"event filter inactive: last_updated missing/invalid (source: {source})", False
        if t - updated > timedelta(days=STALE_DAYS):
            return events, f"event filter inactive: list is stale (last updated {str(data.get('last_updated'))[:10]}, source: {source})", False
        future = 0
        for e in events:
            try:
                if risk_v3._to_dt(e.get("time_utc")) >= t - timedelta(hours=3):
                    future += 1
            except Exception:
                continue
        if not future:
            return events, f"event filter inactive: no upcoming events listed (source: {source})", False
        return events, f"event filter active: {future} upcoming event(s), source: {source}, updated {str(data.get('last_updated'))[:10]}", True
    except Exception as exc:
        return [], f"event filter inactive: could not read events file ({type(exc).__name__})", False


def check(now=None, path=None, before_min=30, after_min=120):
    """(in_window, event_name). Fail-open: any problem -> (False, '')."""
    try:
        events, _status, active = load(now, path)
        if not active:
            return False, ""
        return risk_v3.in_event_window(_now(now), events, before_min, after_min)
    except Exception:
        return False, ""


def status(now=None, path=None):
    try:
        events, text, active = load(now, path)
        in_win, name = (risk_v3.in_event_window(_now(now), events) if active else (False, ""))
        return {"active": active, "status": text, "in_window": in_win, "event": name}
    except Exception:
        return {"active": False, "status": "event filter inactive: error (filter does nothing)", "in_window": False, "event": ""}
