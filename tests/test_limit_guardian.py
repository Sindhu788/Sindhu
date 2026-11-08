"""Master plan V3 X19: levels at 70/90 %, memory 430 MB, restarts; straight-line projection of the DB-full date."""
from paper_trading import limit_guardian as lg


def test_levels():
    assert lg.status(10, 300, 0) == ("OK", [])
    assert lg.status(71, 300, 0)[0] == "WARN"
    assert lg.status(91, 300, 0)[0] == "CRITICAL"
    assert lg.status(10, 431, 0)[0] == "WARN"
    assert lg.status(95, 431, 5)[0] == "CRITICAL" and len(lg.status(95, 431, 5)[1]) == 3


def test_projection():
    mb = 1048576
    hist = [(f"2026-11-{d:02d}", (100 + 10 * d) * mb) for d in range(1, 11)]       # +10 MB a day, 200 MB on the 10th
    assert lg.project_full_date(hist, 500 * mb) == "2026-12-10"                    # 300 MB left / 10 MB a day
    assert lg.project_full_date(hist[:2], 500 * mb) is None                         # too few points
    flat = [(f"2026-11-{d:02d}", 100 * mb) for d in range(1, 11)]
    assert lg.project_full_date(flat, 500 * mb) is None


def test_measure_and_details(test_db):
    r = lg.run_once()
    assert r["level"] in ("OK", "WARN", "CRITICAL") and "db" in r and "egress" in r
    from paper_trading import self_check
    assert "limits" in self_check.details()
