"""Master plan V4 D5: ONE validated config file for the V4 parameters (mission, reports, X2-X6 entry rules, D1 funding filter, ops alerts,
CoinGecko backoff).

File: env SINDHU_CONFIG_V4, default <repo>/config/sindhu_v4.json. JSON object {"key": value, ...}; unknown keys are ignored.

Rules (fail-soft, never crashes):
- file missing / unreadable / not an object -> every value is its code default (behaviour identical to the old constants);
- a value of the wrong type or outside its range -> default for that key;
- a RISK value (direction set below) may only be STRICTER than the default; a looser value -> rejected, default used;
- every value that differs from the default (accepted or rejected) is written once to the config change log (config_log), never a
  secret (these are plain numbers).
The file is re-read when its modification time changes (cheap os.stat per call), so an edit applies without a restart.
"""
import json
import os
import threading

# key: (default, type, (min, max), stricter)   stricter: "lower" = a smaller value is stricter, "higher" = larger is stricter,
#                                              None = neutral (not a risk value; any value inside the range is accepted)
SPEC = {
    "entry_code_max_fails_ip":     (5, int, (1, 5), "lower"),          # P2-5: wrong access codes per IP per window before lockout
    "entry_code_max_fails_global":  (20, int, (1, 20), "lower"),       # P2-5: wrong access codes in total per window
    "entry_code_window_s":         (3600, int, (600, 3600), "higher"),
    "entry_code_lockout_s":        (900, int, (900, 86400), "higher"),
    "guest_max_uses_cap":          (5, int, (1, 5), "lower"),          # P2-6: most uses a guest link may be given
    "guest_password_max_fails":    (3, int, (1, 3), "lower"),          # P2-6: wrong guest passwords before the link locks for good
    "mission_target_usd":        (3.0, float, (0.5, 3.0), "lower"),     # target reached -> no new entries that day: lower = stops earlier
    "daily_report_hour_pkt":     (23, int, (0, 23), None),
    "daily_report_minute_pkt":   (30, int, (0, 59), None),
    "weekly_report_weekday_utc": (6, int, (0, 6), None),                # 0 = Monday ... 6 = Sunday
    "weekly_report_hour_utc":    (18, int, (0, 23), None),
    "x2_cooldown_mult":          (6, int, (6, 48), "higher"),
    "x2_cooldown_min_s":         (3600, int, (3600, 7 * 86400), "higher"),
    "x2_cooldown_max_s":         (86400, int, (86400, 7 * 86400), "higher"),
    "x4_top_n":                  (20, int, (5, 20), "lower"),
    "x4_pump_pct":               (40.0, float, (10.0, 40.0), "lower"),
    "x4_thin_24h_usd":           (20_000_000.0, float, (20_000_000.0, 1e11), "higher"),
    "x5_risk_factor":            (0.5, float, (0.1, 0.5), "lower"),
    "x5_pause_checks":           (3, int, (1, 3), "lower"),
    "x5_worse_fraction":         (0.8, float, (0.8, 1.0), "higher"),
    "x6_size_factor":            (0.5, float, (0.1, 0.5), "lower"),
    "x6_min_liq_1m_usd":         (5000.0, float, (5000.0, 1e9), "higher"),
    "d1_funding_block":          (0.0005, float, (0.00005, 0.0005), "lower"),
    "ops_mem_alert_pct":         (80.0, float, (50.0, 80.0), "lower"),   # alert earlier = stricter (80 % of 450 MB = 360 MB)
    "ops_db_alert_pct":          (80.0, float, (50.0, 80.0), "lower"),
    "coingecko_fail_backoff_s":  (900, int, (60, 3600), None),
    # ---- Prompt 1 (16 Nov 2026): loss-stopping gates for MAIN_WALLET. All STRICTER-only: a value looser than the default is rejected.
    # List values must be a sub-set of the default list ("subset"); an empty list is allowed (= nothing may trade).
    "main_wallet_allowed_validation_classes": (["ROBUST", "FRAGILE"], list, None, "subset"),
    "main_wallet_allowed_timeframes":         (["4h", "1d"], list, None, "subset"),
    "main_wallet_coin_allowlist":             (["BTC/USDT", "ETH/USDT", "SOL/USDT", "ZEC/USDT", "XRP/USDT", "BNB/USDT", "NEAR/USDT",
                                                "TRX/USDT", "ADA/USDT", "AVAX/USDT"], list, None, "subset"),
    "p1_min_target_pct":         (1.0, float, (1.0, 20.0), "higher"),    # F3: target distance >= max(this, cost multiple x round trip, ATR multiple x ATR%)
    "p1_min_target_cost_mult":   (4.0, float, (4.0, 50.0), "higher"),
    "p1_min_target_atr_mult":    (1.5, float, (1.5, 20.0), "higher"),
    "p1_min_net_rr":             (2.0, float, (2.0, 20.0), "higher"),    # F3: (target - cost) / (stop + cost)
    "p1_wallet_pause_min_trades": (20, int, (5, 20), "lower"),           # F6: wallet-level auto-pause after this many closed trades in the epoch
    "p1_wallet_pause_pf_below":   (0.9, float, (0.9, 3.0), "higher"),    #     if the wallet profit factor is below this
    "p1_btc_ma_days":             (200, int, (200, 400), "higher"),      # F2: BTC must be above this simple moving average of the daily close
    # ---- Prompt 4 (17 Nov 2026): fresh-data backtest rules (research/p4/framework.py, docs/BACKTEST_RULES.md). Stricter-only like the rest.
    "bt_min_lockbox_trades":      (50, int, (50, 100000), "higher"),     # fewer lockbox trades than this = INCONCLUSIVE, never PASS
    "bt_lockbox_max_attempts":    (2, int, (1, 2), "lower"),             # School rule: a strategy may open its lockbox at most this many times (new config hash each)
    "bt_required_before_leaving_shadow": (1, int, (1, 1), None),         # 1 = a strategy needs a lockbox PASS (and then the forward test) before MAIN_WALLET
}

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_lock = threading.Lock()
_cache = {"key": None, "values": None, "problems": []}
_logged = set()


def path():
    return (os.environ.get("SINDHU_CONFIG_V4") or "").strip() or os.path.join(_ROOT, "config", "sindhu_v4.json")


def defaults():
    return {k: (list(v[0]) if isinstance(v[0], list) else v[0]) for k, v in SPEC.items()}


def _coerce(key, raw):
    default, typ, rng, _s = SPEC[key]
    if typ is list:                                    # Prompt 1: list of strings that must be a subset of the default list
        if not isinstance(raw, list) or any(not isinstance(x, str) for x in raw):
            return None
        return list(dict.fromkeys(raw)) if set(raw) <= set(default) else None
    lo, hi = rng
    if isinstance(raw, bool):
        return None
    try:
        v = typ(raw)
        if typ is int and float(raw) != v:
            return None
    except (TypeError, ValueError):
        return None
    if v != v or v < lo or v > hi:
        return None
    return v


def _log_once(key, old, new, direction, reason):
    sig = (key, repr(new), direction)
    if sig in _logged:
        return
    _logged.add(sig)
    try:
        from paper_trading import config_log
        config_log._log("v4." + key, old, new, direction, False, "config/sindhu_v4.json", reason)
    except Exception:
        pass


def validate(data):
    """Pure-ish: (values, problems). values always holds every key."""
    values, problems = defaults(), []
    if not isinstance(data, dict):
        return values, (["file is not a JSON object: all defaults used"] if data is not None else [])
    for key, raw in data.items():
        if key not in SPEC:
            continue
        default, _t, rng, stricter = SPEC[key]
        lo, hi = rng if rng else (None, None)
        v = _coerce(key, raw)
        if v is None and _t is list:
            why = f"{key}={raw!r} is not a list that is a sub-set of the safe default {default!r}: rejected, default used"
            problems.append(why)
            _log_once(key, default, raw, "looser_rejected", why)
            continue
        if v is None:
            looser = stricter is not None and isinstance(raw, (int, float)) and not isinstance(raw, bool) and (
                (stricter == "lower" and raw > default) or (stricter == "higher" and raw < default))
            why = (f"{key}={raw!r} is looser than the safe default {default!r}: rejected, default used" if looser
                   else f"{key}={raw!r} is invalid (allowed {lo}..{hi}): default used")
            problems.append(why)
            _log_once(key, default, raw, "looser_rejected" if looser else "invalid_rejected", why)
            continue
        if v != default:
            _log_once(key, default, v, "stricter" if stricter else "neutral", "config/sindhu_v4.json")
        values[key] = v
    return values, problems


_overlay = {"data": {}, "ver": 0}


def set_overlay(data):
    """Grand Phase 3: owner-saved limits (Settings page) are merged on top of the file and go through the SAME validate(): a looser-than-default value is
    rejected exactly like in the file. Never raises; an empty / invalid overlay changes nothing."""
    d = dict(data) if isinstance(data, dict) else {}
    with _lock:
        if _overlay["data"] != d:
            _overlay["data"] = d
            _overlay["ver"] += 1


def load():
    """All values (cached by file path + mtime + overlay version). Never raises."""
    p = path()
    try:
        st = os.stat(p)
        k = (p, st.st_mtime_ns, st.st_size, _overlay["ver"])
    except OSError:
        k = (p, None, None, _overlay["ver"])
    with _lock:
        if _cache["key"] == k and _cache["values"] is not None:
            return _cache["values"]
        ov = dict(_overlay["data"])
    if k[1] is None:
        values, problems = validate(ov) if ov else (defaults(), [])
    else:
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as exc:
            data, problems = None, [f"could not read {os.path.basename(p)} ({type(exc).__name__}): all defaults used"]
            values = defaults()
            if ov:
                values, _pr = validate(ov)
        else:
            values, problems = validate({**data, **ov} if isinstance(data, dict) else (ov or data))
    with _lock:
        _cache.update(key=k, values=values, problems=problems)
    return values


def get(key):
    try:
        return load()[key]
    except Exception:
        return SPEC[key][0]


def status():
    vals = load()
    return {"path": path(), "exists": os.path.isfile(path()), "problems": list(_cache["problems"]),
            "non_default": {k: v for k, v in vals.items() if v != SPEC[k][0]}}


def _reset_for_tests():
    with _lock:
        _cache.update(key=None, values=None, problems=[])
        _overlay.update(data={}, ver=_overlay['ver'] + 1)
    _logged.clear()
