import re
from datetime import datetime, timezone
from pathlib import Path

from tests.test_ggm import db  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 11, 8, 10, 0, tzinfo=timezone.utc)


def test_sync_writes_only_closed_days_after_cutoff(db):
    from paper_trading import ggm_daily_fwd as F
    rows = {"2026-11-04": (1, 2, .5, 1.5, 1), "2026-11-05": (1, 2, .5, 1.6, 1), "2026-11-06": (1, 2, .5, 1.7, 1),
            "2026-11-07": (1, 2, .5, 1.8, 1), "2026-11-08": (1, 2, .5, 1.9, 1)}   # 11-08 is "today": not closed
    calls = []

    def fetch(sym, a, b):
        calls.append((sym, a, b))
        return rows
    out = F.sync_once(now=NOW, fetchers={"bitstamp": fetch}, majors=("BTC",))
    assert out == {"bitstamp:BTC": 3}                      # 05, 06, 07 only
    assert calls == [("BTC", "2026-11-05", "2026-11-07")]
    c = F.latest_days()["bitstamp:BTC"]
    assert c["first"] == "2026-11-05" and c["last"] == "2026-11-07"
    # idempotent: second run continues after the newest stored day (nothing new to fetch)
    out2 = F.sync_once(now=NOW, fetchers={"bitstamp": fetch}, majors=("BTC",))
    assert out2 == {"bitstamp:BTC": "up to date"}
    assert F.latest_days()["bitstamp:BTC"]["n"] == 3


def test_research_cutoff_table_is_untouched(db):
    from paper_trading import ggm_daily_fwd as F
    from paper_trading import ggm_history_sync as HS
    F.sync_once(now=NOW, fetchers={"bitstamp": lambda s, a, b: {"2026-11-06": (1, 2, .5, 1.7, 1)}}, majors=("BTC",))
    assert "bitstamp:BTC" not in HS.counts()               # the cut-off table gets nothing


def test_quality_finds_gap_outlier_bad_and_cross():
    from paper_trading import ggm_daily_fwd as F
    a = {"2026-11-05": (1, 1, 1, 100, 1), "2026-11-06": (1, 1, 1, 200, 1), "2026-11-08": (1, 1, 1, 0, 1)}
    b = {"2026-11-05": (1, 1, 1, 100, 1), "2026-11-06": (1, 1, 1, 150, 1)}
    q = F.quality({"bitstamp:BTC": a, "coinbase:BTC": b})
    s = q["series"]["bitstamp:BTC"]
    assert s["gaps"] == ["2026-11-06..2026-11-08"] and s["outliers"] == ["2026-11-06", "2026-11-08"] and s["bad_prices"] == ["2026-11-08"]
    assert q["cross_exchange"] == ["BTC 2026-11-06 bitstamp vs coinbase"]


def test_stale_alert_once_per_day(db, monkeypatch):
    from paper_trading import ggm_daily_fwd as F
    from paper_trading import grand_risk as G
    monkeypatch.setattr(F.threading, "Thread", lambda *a, **k: type("T", (), {"start": lambda self: None})())
    sent = []
    now = datetime(2026, 11, 20, 9, 0, tzinfo=timezone.utc)
    assert F.maybe_start(now, sent.append) == "started"    # first call of the day starts the sync (no table rows, cut-off is 16 days old)
    assert F.maybe_start(now, sent.append) == "alerted"
    assert F.maybe_start(now, sent.append) is None
    assert len(sent) == 1 and "2026-11-04" in sent[0]
    assert F.staleness(now)[2] is True


def test_no_research_code_reads_the_forward_table():
    """Guard: only the collector module itself (and this test / sql / docs) may mention the forward table."""
    allowed = {"paper_trading/ggm_daily_fwd.py"}
    bad = []
    for p in list((ROOT / "research").rglob("*.py")) + list((ROOT / "paper_trading").rglob("*.py")) + list((ROOT / "data_platform").rglob("*.py")):
        rel = p.relative_to(ROOT).as_posix()
        if rel in allowed:
            continue
        if re.search(r"research_candles_daily_fwd", p.read_text(encoding="utf-8", errors="ignore")):
            bad.append(rel)
    assert bad == []
