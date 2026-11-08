"""Master plan V3 X13: the lockbox - the most recent 120 days of the stored dataset, never used for design or selection.

Fixed on 2026-11-08 from the dataset manifest (data 2025-11-01 00:00 .. 2026-11-04 23:59 UTC, 50 coins):
    LOCKBOX_START = 2026-07-08 00:00 UTC (inclusive) .. LOCKBOX_END = 2026-11-05 00:00 UTC (exclusive)
It CONTAINS the older sealed holdout of data_platform/loader.py (2026-09-01 .. 2026-10-31, never accessed), which keeps its own rules.

Rules (docs/LOCKBOX.md):
- A development run must not request any candle at or after LOCKBOX_START: check_window(...) raises LockboxAccessError unless the
  caller passes lockbox=True AND a reason.
- Every lockbox use is appended to <dataset root>/manifest/lockbox_v3_access.log (one JSON line) and counted per strategy:
  a strategy is evaluated on the lockbox ONCE; a second use for the same strategy id raises unless allow_repeat=True (then it is
  reported as "lockbox not clean").
The forward test (started 2026-11-06) is separate from the lockbox and must not be mixed in."""
import json
import os
from datetime import datetime, timezone

LOCKBOX_START_MS = 1783468800000      # 2026-07-08T00:00:00Z
LOCKBOX_END_MS = 1793836800000        # 2026-11-05T00:00:00Z
DEV_START_MS = 1761955200000          # 2025-11-01T00:00:00Z (first stored candle)


class LockboxAccessError(RuntimeError):
    pass


def _log_path(root=None):
    if root is None:
        try:
            from data_platform import store
            root = store.root()
        except Exception:
            root = os.environ.get("SINDHU_DATASET_ROOT", "D:/sindhu_data")
    return os.path.join(root, "manifest", "lockbox_v3_access.log")


def uses(strategy_id=None, root=None):
    """List of past lockbox uses (optionally for one strategy)."""
    p = _log_path(root)
    if not os.path.exists(p):
        return []
    out = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if strategy_id is None or rec.get("strategy_id") == strategy_id:
                out.append(rec)
    return out


def check_window(start_ms, end_ms, *, lockbox=False, strategy_id=None, reason=None, allow_repeat=False, root=None):
    """Raise unless [start_ms, end_ms) stays before the lockbox, or this is an explicit, logged, first lockbox evaluation."""
    if end_ms is None or end_ms > LOCKBOX_START_MS:
        touches = end_ms is None or max(start_ms or 0, LOCKBOX_START_MS) < (end_ms if end_ms is not None else LOCKBOX_END_MS)
    else:
        touches = False
    if not touches:
        return {"lockbox": False}
    if not lockbox:
        raise LockboxAccessError(f"development run reaches into the lockbox (from {LOCKBOX_START_MS} ms = 2026-07-08 UTC); "
                                 "pass lockbox=True with a reason only for the single final evaluation")
    if not strategy_id or not reason:
        raise LockboxAccessError("a lockbox evaluation needs strategy_id and reason")
    previous = uses(strategy_id, root)
    if previous and not allow_repeat:
        raise LockboxAccessError(f"lockbox already used for {strategy_id} ({len(previous)}x): a modified strategy is a new test")
    rec = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "strategy_id": strategy_id, "reason": reason,
           "start_ms": start_ms, "end_ms": end_ms, "repeat": bool(previous)}
    p = _log_path(root)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    return {"lockbox": True, "clean": not previous}
