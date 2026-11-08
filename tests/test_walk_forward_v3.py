"""Master plan V3 V2: fixed windows inside the development window, purge gap, choice on train only, overfit flag."""
from research import walk_forward_v3 as wf
from data_platform import lockbox_v3


def test_windows_fit_the_development_window_and_never_touch_the_lockbox():
    w = wf.windows()
    assert len(w) == 2                                                   # Mar-Apr and May-Jun 2026
    for x in w:
        assert x["train"][0] >= wf.DEV_START_MS and x["test"][1] <= lockbox_v3.LOCKBOX_START_MS
        assert x["train"][1] <= x["test"][0]
    assert wf.DEV_END_MS == lockbox_v3.LOCKBOX_START_MS


def test_purge_gap():
    a, b = wf.windows(purge_ms=0)[0], wf.windows(purge_ms=86_400_000)[0]
    assert b["test"][0] - b["train"][1] == 86_400_000 and a["test"][0] == a["train"][1]


def _evaluate_factory(table):
    def evaluate(params, start, end):
        is_train = (end - start) > 100 * 86_400_000
        pf = table[params["k"]][0 if is_train else 1]
        trades = [] if is_train else [{"net": 0.02}, {"net": -0.02 / pf if pf else -0.02}]
        return {"pf": pf, "n": 50, "net_return": 0.0, "trades": trades}
    return evaluate


def test_choice_uses_train_only_and_overfit_flag():
    grid = [{"k": 0}, {"k": 1}]
    good = wf.run(grid, _evaluate_factory({0: (1.2, 1.1), 1: (1.4, 1.3)}))
    assert all(w["chosen"] == {"k": 1} for w in good["windows"]) and not good["overfit"]
    bad = wf.run(grid, _evaluate_factory({0: (1.1, 1.0), 1: (1.9, 0.8)}))
    assert bad["overfit"] and "OVERFIT" in bad["verdict_line"]
