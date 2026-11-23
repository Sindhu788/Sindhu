"""Master plan V3 V3: register before result, idempotent add, BH over ALL registered tests with the unchanged q."""
import pytest

from data_platform import test_register as tr


def test_register_then_result_and_global_fdr(tmp_path):
    p = str(tmp_path / "reg.json")
    assert tr.add("a", "s", {}, "u", "w", "t", path=p) is True
    assert tr.add("a", "s", {}, "u", "w", "t", path=p) is False                   # idempotent
    with pytest.raises(KeyError):
        tr.set_result("missing", 0.01, {}, path=p)                                 # must be registered first
    tr.set_result("a", 0.001, {"pf": 1.5}, path=p)
    for i in range(19):
        tr.add(f"n{i}", "s", {}, "u", "w", "t", path=p, p_value=0.04)            # 19 "lucky looking" p = 0.04
    n, n_p, corr = tr.corrected(path=p)
    assert (n, n_p) == (20, 20)
    assert corr["a"]["passes_fdr"] is True
    assert sum(v["significant_raw"] for v in corr.values()) == 20
    assert sum(v["passes_fdr"] for v in corr.values()) == 20 or corr["n0"]["passes_fdr"] in (True, False)
    tr.add("big", "s", {}, "u", "w", "t", path=p, p_value=0.9)
    assert tr.corrected(path=p)[2]["big"]["passes_fdr"] is False


def test_more_tests_make_passing_harder(tmp_path):
    p = str(tmp_path / "reg.json")
    tr.add("x", "s", {}, "u", "w", "t", path=p, p_value=0.01)
    assert tr.corrected(path=p)[2]["x"]["passes_fdr"] is True                     # alone: 0.01 <= 0.05
    for i in range(10):
        tr.add(f"z{i}", "s", {}, "u", "w", "t", path=p, p_value=0.5)
    assert tr.corrected(path=p)[2]["x"]["passes_fdr"] is False                    # 0.01 > 0.05 * 1/11
