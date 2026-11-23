"""Master plan V4 T1: one UTC + PKT formatter (PKT = UTC+5, no daylight saving)."""
from datetime import date, datetime, timedelta, timezone

import pytest

from paper_trading import timefmt as tf


def test_same_day_shows_times_only():
    assert tf.fmt_time("2026-11-08T14:05:00+00:00") == "14:05 UTC (19:05 PKT)"
    assert tf.fmt_time("2026-11-08T14:05:59Z") == "14:05 UTC (19:05 PKT)"
    assert tf.clock("2026-11-08T14:05:00Z") == "UTC 14:05 | PKT 19:05"


def test_date_change_between_utc_and_pkt_shows_both_dates():
    # 19:00-23:59 UTC is already the next day in Pakistan
    assert tf.fmt_time("2026-11-08T21:30:00Z") == "8 Nov 21:30 UTC (9 Nov 02:30 PKT)"
    assert tf.fmt_time("2026-11-08T19:00:00Z") == "8 Nov 19:00 UTC (9 Nov 00:00 PKT)"
    assert tf.fmt_time("2026-11-08T18:59:00Z") == "18:59 UTC (23:59 PKT)"
    assert tf.fmt_datetime("2026-11-08T21:30:00Z") == "8 Nov 2026 21:30 UTC (9 Nov 02:30 PKT)"
    assert tf.fmt_datetime("2026-11-08T10:00:00Z") == "8 Nov 2026 10:00 UTC (15:00 PKT)"


def test_midnight_rollover_month_and_year():
    assert tf.fmt_time("2026-12-31T23:59:00Z") == "31 Dec 23:59 UTC (1 Jan 04:59 PKT)"
    assert tf.fmt_time("2027-01-01T00:00:00Z") == "00:00 UTC (05:00 PKT)"
    assert tf.fmt_datetime("2026-12-31T20:00:00Z") == "31 Dec 2026 20:00 UTC (1 Jan 01:00 PKT)"
    assert tf.clock("2026-12-31T19:00:00Z") == "UTC 19:00 | PKT 00:00"


def test_inputs_naive_aware_epoch_and_offsets():
    naive = datetime(2026, 11, 8, 14, 5)                                   # naive = UTC
    assert tf.fmt_time(naive) == "14:05 UTC (19:05 PKT)"
    pkt = datetime(2026, 11, 8, 19, 5, tzinfo=tf.PKT)
    assert tf.fmt_time(pkt) == "14:05 UTC (19:05 PKT)"
    ts = datetime(2026, 11, 8, 14, 5, tzinfo=timezone.utc).timestamp()
    assert tf.fmt_time(ts) == "14:05 UTC (19:05 PKT)"
    assert tf.fmt_time(int(ts * 1000)) == "14:05 UTC (19:05 PKT)"          # milliseconds
    assert tf.fmt_time("2026-11-08T16:05:00+02:00") == "14:05 UTC (19:05 PKT)"
    assert tf.fmt_time("2026-11-08 14:05:00") == "14:05 UTC (19:05 PKT)"


@pytest.mark.parametrize("bad", [None, "", "   ", "not a time", "2026-13-45", float("nan"), True, object()])
def test_none_and_invalid_input_never_guess(bad):
    assert tf.fmt_time(bad) == "—"
    assert tf.fmt_datetime(bad) == "—"
    assert tf.fmt_time(bad, missing="NOT VERIFIED") == "NOT VERIFIED"
    assert tf.to_utc(bad) is None


def test_pkt_day_window():
    start, end, d = tf.pkt_day_window("2026-11-08T21:30:00Z")              # already 9 Nov in Pakistan
    assert d == date(2026, 11, 9)
    assert start == datetime(2026, 11, 8, 19, 0, tzinfo=timezone.utc) and end - start == timedelta(days=1)
    start, _, d = tf.pkt_day_window("2026-11-08T18:30:00Z")
    assert d == date(2026, 11, 8) and start == datetime(2026, 11, 7, 19, 0, tzinfo=timezone.utc)
    assert tf.pkt_day_window("garbage") is None


def test_no_daylight_saving_in_summer():
    assert tf.fmt_time("2026-07-01T12:00:00Z") == "12:00 UTC (17:00 PKT)"
