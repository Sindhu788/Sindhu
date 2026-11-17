"""SINDHU School S1: concept detectors on hand-made fixtures + the no-look-ahead property."""
import numpy as np
import pytest

from school import concepts as K

TF = 3_600_000
CFG = K.load_config()


def build(rows):
    """rows: list of (o, h, l, c). Volume constant."""
    a = np.array(rows, dtype=float)
    return K.make_candles(np.arange(len(a)) * TF, a[:, 0], a[:, 1], a[:, 2], a[:, 3], np.ones(len(a)), TF)


def flat(n, p=100.0):
    return [(p, p + 0.5, p - 0.5, p)] * n


def types(anns, **kw):
    return [a for a in anns if all(a.get(k) == v or a["meta"].get(k) == v for k, v in kw.items())]


def test_config_hash_is_stable_and_ignores_note():
    c2 = dict(CFG, note="other words")
    assert K.config_hash(CFG) == K.config_hash(c2)
    c3 = dict(CFG, pivot_n=4)
    assert K.config_hash(CFG) != K.config_hash(c3)


def test_atr_causal():
    c = build(flat(30))
    a = K.atr(c, 14)
    assert np.isnan(a[12]) and a[13] == pytest.approx(1.0) and a[29] == pytest.approx(1.0)


def test_pivot_confirmed_n_bars_later():
    rows = flat(20) + [(100, 105, 100, 101)] + flat(10)
    hi, _lo = K.pivots(build(rows), 3)
    assert hi[0]["idx"] == 20 and hi[0]["conf"] == 23


def test_fvg_bullish_detected_and_filled():
    rows = flat(21) + [(100, 103, 100, 102.8), (102.8, 104, 102, 103.5), (103.5, 104, 100, 100.2)]
    f = K.detect_fvg(build(rows), CFG)
    assert len(f) == 1 and f[0]["side"] == "long" and f[0]["p0"] == pytest.approx(100.5) and f[0]["p1"] == pytest.approx(102.0)
    assert f[0]["idx"] == 22 and f[0]["confirmed_at"] == 23 * TF
    assert f[0]["meta"]["filled"] is True and f[0]["meta"]["ended_at"] == 24 * TF


def test_fvg_none_without_gap():
    assert K.detect_fvg(build(flat(40)), CFG) == []


def test_hammer_after_decline():
    rows = flat(20)
    p = 100.0
    for _ in range(5):
        rows.append((p, p + 0.3, p - 1.3, p - 1.0))
        p -= 1.0
    rows.append((p, p + 0.3, p - 2.0, p + 0.2))
    names = [a["meta"]["name"] for a in K.detect_candle(build(rows), CFG)]
    assert "hammer" in names and "shooting_star" not in names


def test_hammer_needs_downtrend():
    rows = flat(30) + [(100, 100.3, 98.0, 100.2)]
    assert "hammer" not in [a["meta"]["name"] for a in K.detect_candle(build(rows), CFG)]


def test_bullish_engulfing():
    rows = flat(20) + [(100, 100.1, 99.4, 99.5), (99.4, 100.4, 99.3, 100.2)]
    pats = [a for a in K.detect_candle(build(rows), CFG) if a["meta"]["name"] == "bullish_engulfing"]
    assert len(pats) == 1 and pats[0]["side"] == "long" and pats[0]["idx"] == 21


def test_inside_bar_and_doji():
    rows = flat(20) + [(100, 101, 99, 100.5), (100.2, 100.6, 99.8, 100.25)]
    names = [a["meta"]["name"] for a in K.detect_candle(build(rows), CFG)]
    assert "inside_bar" in names


def test_liquidity_sweep_of_highs_is_short_and_needs_close_back_inside():
    rows = flat(20) + [(100, 105, 100, 101)] + flat(9) + [(100, 106, 100, 104)]
    s = K.detect_sweep(build(rows), CFG)
    assert len(s) == 1 and s[0]["side"] == "short" and s[0]["idx"] == 30 and s[0]["meta"]["swept_level"] == 105
    rows2 = flat(20) + [(100, 105, 100, 101)] + flat(9) + [(100, 106, 100, 105.5)]       # closes above the level = breakout, not a sweep
    assert K.detect_sweep(build(rows2), CFG) == []


def test_sweep_of_lows_is_long():
    rows = flat(20) + [(100, 100, 95, 99)] + flat(9) + [(100, 100.5, 94, 96)]
    s = K.detect_sweep(build(rows), CFG)
    assert len(s) == 1 and s[0]["side"] == "long"


def test_support_resistance_two_touches():
    rows = flat(20) + [(100, 105, 100, 101)] + flat(19) + [(100, 105.2, 100, 101)] + flat(10)
    sr = K.detect_sr(build(rows), CFG)
    res = [a for a in sr if a["meta"]["kind"] == "resistance"]
    assert len(res) == 1 and res[0]["strength"] == 2 and 105.0 <= res[0]["p0"] <= 105.2
    assert res[0]["confirmed_at"] == (43 + 1) * TF       # second pivot at 40, known at 43, close time = (43+1)*tf


def test_order_block_bullish():
    rows = flat(20) + [(100, 102, 100, 101)] + flat(9) + [(100, 100.2, 99, 99.5), (99.6, 104, 99.5, 103.8)]
    ob = K.detect_ob(build(rows), CFG)
    assert len(ob) == 1 and ob[0]["side"] == "long" and ob[0]["p0"] == 99 and ob[0]["p1"] == pytest.approx(100.2) and ob[0]["idx"] == 31
    assert ob[0]["meta"]["mitigated"] is False


def test_order_block_mitigated_later():
    rows = flat(20) + [(100, 102, 100, 101)] + flat(9) + [(100, 100.2, 99, 99.5), (99.6, 104, 99.5, 103.8), (103, 103.5, 100.0, 100.5)]
    ob = K.detect_ob(build(rows), CFG)
    assert ob[0]["meta"]["mitigated"] is True and ob[0]["meta"]["ended_at"] == 33 * TF


def _zigzag(n, slope):
    i = np.arange(n)
    c = 100 + slope * i + 3 * np.sin(i * 0.6)
    return [(c[k], c[k] + 0.6, c[k] - 0.6, c[k]) for k in range(n)]


def test_regime_up_down_sideways():
    up = K.regime_series(build(_zigzag(120, 0.5)), CFG)["state"]
    dn = K.regime_series(build(_zigzag(120, -0.5)), CFG)["state"]
    sd = K.regime_series(build(_zigzag(120, 0.0)), CFG)["state"]
    assert up[-1] == 1 and dn[-1] == -1
    assert np.mean(sd[40:] == 1) < 0.5 and np.mean(sd[40:] == -1) < 0.5


def test_btc_master_filter():
    x = np.concatenate([np.linspace(100, 200, 250), np.linspace(200, 100, 100)])
    m = K.btc_master(x)
    assert m[100] == 0 and m[240] == 1 and m[-1] == -1


def _walk(n, seed):
    r = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(r.normal(0, 0.01, n)))
    o = np.concatenate([[100.0], c[:-1]])
    spread = np.abs(r.normal(0, 0.006, n)) * c
    return build(list(zip(o, np.maximum(o, c) + spread, np.minimum(o, c) - spread, c)))


def _prefix(c, k):
    return {x: (c[x][:k] if hasattr(c[x], "__len__") else c[x]) for x in c}


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_no_look_ahead_prefix_equals_full(seed):
    """What is known at candle k-1 must not change when later candles are added: annotations confirmed by k-1 are identical on the prefix."""
    full, k = _walk(500, seed), 300
    pre = _prefix(full, k)
    af, ap = K.detect_all(full, CFG), K.detect_all(pre, CFG)
    for cls in ("sweep", "ob", "fvg", "candle"):
        a = {x["id"] for x in af[cls] if x["idx"] <= k - 1}
        b = {x["id"] for x in ap[cls]}
        assert a == b, cls
    a = sorted(x["confirmed_at"] for x in af["sr"] if x["idx"] <= k - 1)
    b = sorted(x["confirmed_at"] for x in ap["sr"])
    assert a == b
    rf, rp = K.regime_series(full, CFG), K.regime_series(pre, CFG)
    assert np.array_equal(rf["state"][:k], rp["state"]) and np.array_equal(rf["vol"][:k], rp["vol"])


def test_annotations_have_standard_fields():
    for cls, lst in K.detect_all(_walk(400, 9), CFG).items():
        for a in lst[:5]:
            for key in ("id", "type", "side", "t0", "p0", "p1", "strength", "confirmed_at", "idx", "meta"):
                assert key in a, (cls, key)
            assert a["confirmed_at"] >= a["t0"]
