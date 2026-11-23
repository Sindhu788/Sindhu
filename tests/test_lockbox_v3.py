"""Master plan V3 X13: development runs cannot touch the lockbox; a lockbox evaluation is explicit, logged and once per strategy."""
import pytest

from data_platform import lockbox_v3 as lb


def test_dev_window_ok_and_lockbox_refused(tmp_path):
    assert lb.check_window(lb.DEV_START_MS, lb.LOCKBOX_START_MS, root=str(tmp_path)) == {"lockbox": False}
    with pytest.raises(lb.LockboxAccessError):
        lb.check_window(lb.DEV_START_MS, lb.LOCKBOX_START_MS + 60_000, root=str(tmp_path))
    with pytest.raises(lb.LockboxAccessError):
        lb.check_window(lb.DEV_START_MS, None, root=str(tmp_path))                  # open end = up to now = lockbox


def test_lockbox_once_per_strategy_and_logged(tmp_path):
    r = lb.check_window(lb.LOCKBOX_START_MS, lb.LOCKBOX_END_MS, lockbox=True, strategy_id="ST01", reason="final", root=str(tmp_path))
    assert r == {"lockbox": True, "clean": True} and len(lb.uses("ST01", root=str(tmp_path))) == 1
    with pytest.raises(lb.LockboxAccessError):
        lb.check_window(lb.LOCKBOX_START_MS, lb.LOCKBOX_END_MS, lockbox=True, strategy_id="ST01", reason="again", root=str(tmp_path))
    r2 = lb.check_window(lb.LOCKBOX_START_MS, lb.LOCKBOX_END_MS, lockbox=True, strategy_id="ST01", reason="again", allow_repeat=True,
                         root=str(tmp_path))
    assert r2["clean"] is False
    with pytest.raises(lb.LockboxAccessError):
        lb.check_window(lb.LOCKBOX_START_MS, lb.LOCKBOX_END_MS, lockbox=True, root=str(tmp_path))   # no id / reason


def test_boundaries_match_the_dataset_and_contain_the_sealed_holdout():
    assert lb.LOCKBOX_END_MS - lb.LOCKBOX_START_MS == 120 * 86_400_000
    assert lb.LOCKBOX_START_MS <= 1788220800000 < lb.LOCKBOX_END_MS          # sealed holdout start 2026-09-01 is inside
