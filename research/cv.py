"""Grand plan R3: reusable walk-forward and purged k-fold cross-validation with embargo (Lopez de Prado, Advances in Financial Machine
Learning, ch. 7). Any strategy can be run through `evaluate_folds` given a per-period return series. Research only."""
import numpy as np


def walk_forward_splits(n, train, test, step=None, anchored=False):
    """Index splits over n ordered periods: train window then the NEXT test window (never overlapping, never looking back).
    anchored=True keeps the train start at 0 (expanding window). Yields (train_idx, test_idx) numpy arrays."""
    step = step or test
    if train < 0 or test <= 0:
        raise ValueError("train must be >= 0 (0 = frozen strategy, nothing fitted) and test > 0")
    out = []
    s = 0
    while s + train + test <= n:
        tr0 = 0 if anchored else s
        out.append((np.arange(tr0, s + train, dtype=int), np.arange(s + train, s + train + test)))
        s += step
    return out


def purged_kfold(t0, t1, k=5, embargo_pct=0.01):
    """Purged k-fold. t0[i], t1[i]: start and end (inclusive) of sample i's label span, in the same ordered units (sample order = time order).
    Test folds are contiguous. A train sample is PURGED when its span overlaps the test span, and EMBARGOED when it starts within
    embargo = ceil(embargo_pct * n) samples after the test fold. Returns list of (train_idx, test_idx)."""
    t0 = np.asarray(t0)
    t1 = np.asarray(t1)
    n = len(t0)
    if n != len(t1) or k < 2 or n < k:
        raise ValueError("bad input")
    emb = int(np.ceil(embargo_pct * n))
    folds = np.array_split(np.arange(n), k)
    out = []
    for f in folds:
        ts, te = t0[f[0]], t1[f].max()
        last = f[-1]
        keep = []
        for i in range(n):
            if f[0] <= i <= last:
                continue
            if t0[i] <= te and t1[i] >= ts:          # overlaps the test span -> purge
                continue
            if last < i <= last + emb:               # right after the test fold -> embargo
                continue
            keep.append(i)
        out.append((np.array(keep, dtype=int), f))
    return out


def _sharpe(r, periods=365):
    r = np.asarray(r, dtype=float)
    sd = r.std()
    return float(r.mean() / sd * np.sqrt(periods)) if sd > 0 else 0.0


def evaluate_folds(returns, splits, periods=365):
    """Per-fold OOS stats for a return series (numpy or pandas). Only the TEST part is scored (the train part exists so that a fitted
    strategy could use it; frozen strategies just ignore it)."""
    r = np.asarray(returns, dtype=float)
    folds = []
    for tr, te in splits:
        x = r[te]
        eq = np.cumprod(1 + x)
        folds.append({"test_from": int(te[0]), "test_to": int(te[-1]), "n": int(len(x)), "total": float(eq[-1] - 1) if len(x) else 0.0,
                      "sharpe": _sharpe(x, periods), "maxdd": float((eq / np.maximum.accumulate(eq) - 1).min()) if len(x) else 0.0})
    pos = [f["total"] > 0 for f in folds]
    return {"folds": folds, "n_folds": len(folds), "share_positive": float(np.mean(pos)) if folds else 0.0}
