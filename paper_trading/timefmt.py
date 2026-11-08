"""Master plan V4 T1: one formatter for every user-facing time. Store UTC, show UTC + Pakistan time (PKT = UTC+5, no daylight saving).

    fmt_time(v)      -> "14:05 UTC (19:05 PKT)"               dates shown only when the UTC and PKT dates differ:
                        "8 Nov 21:30 UTC (9 Nov 02:30 PKT)"
    fmt_datetime(v)  -> "8 Nov 2026 14:05 UTC (19:05 PKT)"    PKT date added when it differs: "8 Nov 2026 21:30 UTC (9 Nov 02:30 PKT)"
    clock(v)         -> "UTC 14:05 | PKT 19:05"
    pkt_day_window() -> (start_utc, end_utc, pkt_date) of the Pakistan calendar day that contains the given moment

Accepts an aware/naive datetime (naive = UTC), an ISO-8601 string (with or without "Z"/offset; no offset = UTC) or an epoch number
in seconds or milliseconds. None, empty or unreadable input returns `missing` ("—" by default), never a guess. Pure, no I/O."""
from datetime import date, datetime, timedelta, timezone

PKT_OFFSET = timedelta(hours=5)
PKT = timezone(PKT_OFFSET, "PKT")
MISSING = "—"
_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def to_utc(value):
    """Aware UTC datetime, or None when the value is missing or unreadable."""
    if value is None or isinstance(value, bool):
        return None
    try:
        if isinstance(value, datetime):
            dt = value
        elif isinstance(value, date):
            dt = datetime(value.year, value.month, value.day)
        elif isinstance(value, (int, float)):
            if value != value or value in (float("inf"), float("-inf")):
                return None
            secs = float(value) / 1000.0 if abs(value) >= 1e11 else float(value)   # >= 1e11 is milliseconds (after 1973)
            return datetime.fromtimestamp(secs, tz=timezone.utc)
        else:
            s = str(value).strip()
            if not s:
                return None
            if s.lstrip("-").replace(".", "", 1).isdigit():
                return to_utc(float(s))
            if s.endswith(("Z", "z")):
                s = s[:-1] + "+00:00"
            dt = datetime.fromisoformat(s.replace(" ", "T", 1) if "T" not in s and " " in s else s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError, OSError):
        return None


def to_pkt(value):
    dt = to_utc(value)
    return dt.astimezone(PKT) if dt else None


def _dm(dt):
    return f"{dt.day} {_MONTHS[dt.month - 1]}"


def fmt_time(value, missing=MISSING):
    """'HH:MM UTC (HH:MM PKT)'; both dates are added when the two dates differ (UTC 19:00-23:59)."""
    u = to_utc(value)
    if u is None:
        return missing
    p = u.astimezone(PKT)
    if u.date() != p.date():
        return f"{_dm(u)} {u:%H:%M} UTC ({_dm(p)} {p:%H:%M} PKT)"
    return f"{u:%H:%M} UTC ({p:%H:%M} PKT)"


def fmt_datetime(value, missing=MISSING):
    """'D Mon YYYY HH:MM UTC (HH:MM PKT)'; the PKT date is added when it differs from the UTC date."""
    u = to_utc(value)
    if u is None:
        return missing
    p = u.astimezone(PKT)
    pk = f"{_dm(p)} {p:%H:%M}" if p.date() != u.date() else f"{p:%H:%M}"
    return f"{_dm(u)} {u.year} {u:%H:%M} UTC ({pk} PKT)"


def clock(value=None, missing=MISSING):
    """Header clock text: 'UTC 14:05 | PKT 19:05'. value None = now."""
    u = to_utc(value) if value is not None else datetime.now(timezone.utc)
    if u is None:
        return missing
    return f"UTC {u:%H:%M} | PKT {u.astimezone(PKT):%H:%M}"


def pkt_date(value=None):
    u = to_utc(value) if value is not None else datetime.now(timezone.utc)
    return u.astimezone(PKT).date() if u else None


def pkt_day_window(value=None):
    """(start_utc, end_utc, pkt_date): the Pakistan calendar day containing the moment. 00:00 PKT = 19:00 UTC of the day before."""
    d = pkt_date(value)
    if d is None:
        return None
    start = datetime(d.year, d.month, d.day, tzinfo=PKT).astimezone(timezone.utc)
    return start, start + timedelta(days=1), d


def fmt_day(d):
    """'9 Nov' for a date/datetime (no zone conversion of a plain date)."""
    if d is None:
        return MISSING
    return _dm(d)
