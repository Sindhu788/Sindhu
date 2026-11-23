"""Master plan V3 R1/R3 wired into the wallet: heat cap (4 %) and cluster cap (2 %) only ever reject more."""
from paper_trading import risk_v3


def test_heat_and_cluster_helpers_reject_over_cap():
    opens = [{"entry": 100.0, "stop": 90.0, "qty": 0.35}]          # risk 3.5 on equity 100 = 3.5 %
    assert risk_v3.heat_ok(opens, 0.4, 100.0)[0] is True
    assert risk_v3.heat_ok(opens, 0.6, 100.0) == (False, "heat_cap")
    assert risk_v3.cluster_cap_ok([{"symbol": "A", "risk_pct": 1.5}], "A", 0.6, [])[1] == "cluster_cap"
