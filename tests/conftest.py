"""Shared pytest fixtures. Every test in this suite runs against a fresh,
isolated SQLite database (a temp file, schema created fresh via
storage.init_db()) instead of the real data/database/sindhu.db -- these
are regression tests for application behavior, not a place to read or
write real trading data.
"""

import atexit
import os
import shutil
import tempfile

# Hermetic data directory: tests must never depend on (or touch) the
# developer's real data/config, data/database/sindhu.db or auth files. This
# must run before any SINDHU module computes DATA_DIR at import time.
if not os.environ.get("SINDHU_DATA_DIR"):
    _TEST_DATA_DIR = tempfile.mkdtemp(prefix="sindhu_test_data_")
    os.environ["SINDHU_DATA_DIR"] = _TEST_DATA_DIR
    atexit.register(shutil.rmtree, _TEST_DATA_DIR, ignore_errors=True)

# Strategy library: tests work on a throw-away COPY so nothing ever rewrites the git-tracked
# strategies/library/*/meta.json (the strategy list endpoint refreshes backtest_snapshot on read).
if not os.environ.get("SINDHU_STRATEGY_LIBRARY_DIR"):
    _real_lib = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "strategies", "library")
    _test_lib = tempfile.mkdtemp(prefix="sindhu_test_library_")
    shutil.copytree(_real_lib, _test_lib, dirs_exist_ok=True)
    os.environ["SINDHU_STRATEGY_LIBRARY_DIR"] = _test_lib
    atexit.register(shutil.rmtree, _test_lib, ignore_errors=True)

# Tests run as the "main" process role; the public-signal-owner guard defaults to
# "cloud", so declare this process the publisher unless a test overrides it.
os.environ.setdefault("SINDHU_PUBLIC_SIGNAL_OWNER", "main")

import pytest

from data_engine import storage
from sindhu_web import cache


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_sindhu.db"
    monkeypatch.setattr(storage, "DB_PATH", str(db_path))
    # The in-memory endpoint cache is process-global: without clearing it, a
    # cached endpoint (e.g. /api/reports/best-worst/strategies) would serve
    # one test's fresh-DB result to the next test's different fresh DB.
    cache.clear_all()
    storage.init_db()
    yield str(db_path)
    cache.clear_all()


@pytest.fixture(scope="session", autouse=True)
def _initialise_hermetic_database():
    """Create the schema once in the temp data dir so tests that call storage
    directly (without the per-test ``test_db`` fixture) do not hit a missing
    table."""
    storage.init_db()
    yield


@pytest.fixture(autouse=True)
def _reset_db_connect_breaker():
    """Master plan A6: the Postgres connect breaker is process-global; a test that simulates an outage must not leak it into the next."""
    from data_engine import db_backend
    db_backend.reset_breaker()
    yield
    db_backend.reset_breaker()


@pytest.fixture(autouse=True)
def _public_signals_allowed_in_gate_tests(monkeypatch):
    """Master plan A14: automatic public signals are OFF by code default (SINDHU_PUBLIC_SIGNALS unset). The existing gate tests check
    what happens once the owner has turned them on, so they run with it set; tests of the default itself delete it explicitly
    (tests/test_public_signals_default_off.py)."""
    monkeypatch.setenv("SINDHU_PUBLIC_SIGNALS", "1")
    yield


@pytest.fixture(autouse=True)
def _isolated_coingecko_disk_cache(monkeypatch, tmp_path):
    """Master plan V2 R1: the last-good top-coins list on disk must not leak between tests."""
    try:
        from data_engine import coingecko_client as _cg
        monkeypatch.setattr(_cg, "_disk_cache_path", lambda: str(tmp_path / "coingecko_top_coins_cache.json"))
    except Exception:
        pass


@pytest.fixture(autouse=True)
def _reset_cloud_setting_cache():
    """Master plan V2 R5: cloud_settings reads are cached for 10 s; each test starts with an empty cache."""
    try:
        from data_engine import storage as _st
        _st.clear_cloud_setting_cache()
    except Exception:
        pass
    yield
    try:
        from data_engine import storage as _st
        _st.clear_cloud_setting_cache()
    except Exception:
        pass


@pytest.fixture(autouse=True)
def _reset_login_throttle():
    """Master plan V2 LG4: per-IP and per-username login throttles are in memory; tests must not inherit them."""
    try:
        from sindhu_web.api import auth as _auth_api
        _auth_api._fails.clear()
        _auth_api._user_fails.clear()
    except Exception:
        pass
    yield


@pytest.fixture(autouse=True)
def _v4_entry_rules_weekday():
    """Master plan V4 X6 halves the wallet size on Sat/Sun UTC. Tests must not depend on the day they run: pin 'weekday' here
    (tests/test_wallet_v4_entry_rules.py switches it on explicitly). Also clears the X4 ticker batch."""
    try:
        from paper_trading import entry_rules_v4 as _er
        _er._reset_for_tests()
        orig = _er.is_weekend
        _er.is_weekend = lambda ts: False
        _er._is_weekend_real = orig
    except Exception:
        _er = None
    # V4 D5: tests use the code defaults, not whatever config/sindhu_v4.json holds on this machine (tests that need a file set their own)
    import os as _os
    _old_cfg = _os.environ.get("SINDHU_CONFIG_V4")
    _os.environ["SINDHU_CONFIG_V4"] = _os.path.join(_os.path.dirname(__file__), "__no_such_config_v4__.json")
    try:
        from paper_trading import config_v4 as _cv4
        _cv4._reset_for_tests()
    except Exception:
        _cv4 = None
    yield
    if _old_cfg is None:
        _os.environ.pop("SINDHU_CONFIG_V4", None)
    else:
        _os.environ["SINDHU_CONFIG_V4"] = _old_cfg
    if _cv4 is not None:
        _cv4._reset_for_tests()
    if _er is not None:
        _er.is_weekend = _er._is_weekend_real
        _er._reset_for_tests()


@pytest.fixture(autouse=True)
def _p1_gates_off_for_legacy_wallet_tests(request, monkeypatch):
    """Prompt 1 gates (class/timeframe/coin/regime/net-RR/wallet pause) are ON in production and in tests/test_p1_*.py. Older wallet tests
    exercise the earlier rules with FAILED/1h/any-coin offers, so the module flag is switched off for them (a test-only switch: nothing in
    production code sets it)."""
    from paper_trading import p1_gates
    name = getattr(request.node.module, "__name__", "").rsplit(".", 1)[-1]
    monkeypatch.setattr(p1_gates, "ENABLED", name.startswith("test_p1_"))
    p1_gates._cache.clear()
