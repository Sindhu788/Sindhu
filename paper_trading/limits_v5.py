"""Grand Phase 3: every wallet limit in ONE table with a hard FLOOR and CEILING that live in code (the UI cannot exceed them), one validator, one
change path (confirmation + config_change_log + "applies on the next scan") and a reset to the safe defaults. PAPER ONLY.

Two wallet types:
  MAIN  the Prompt 1 gates are STRICTER-ONLY: a value looser than today's safe default is refused (min net RR below 2.0, a timeframe or coin that is not
        on today's list, the regime gate off, a later auto-pause ...). Sizing limits (risk, position cap, max positions, daily loss) move inside the ceilings.
  LAB   experiment wallets: every limit moves inside its floor / ceiling (wider than MAIN, never beyond the hard ones below).
Where MAIN values live: sizing limits in the wallet's own settings (wallet.settings()), gate limits in a small overlay that config_v4 validates
(stricter-only by its own rules). LAB values live in the wallet_settings table. Changes never touch an open position (stops, targets and sizes are fixed
at entry); decisions are made at scan time, so a change applies from the next scan."""
import json
from datetime import datetime, timezone

ALL_TF = ["1m", "5m", "15m", "1h", "4h", "1d"]
MAIN_COINS = ["BTC/USDT", "ETH/USDT", "SOL/USDT", "ZEC/USDT", "XRP/USDT", "BNB/USDT", "NEAR/USDT", "TRX/USDT", "ADA/USDT", "AVAX/USDT"]

# key -> spec. lab = (floor, ceiling, default). main = dict(floor, ceiling, default, store, cfg, stricter) or None (display only / locked)
SPEC = {
    "risk_per_trade_pct": {"label": "Risk per trade", "unit": "% of equity", "kind": "float", "help": "Stop hit hone par equity ka kitna hissa jaye.",
                           "lab": (0.05, 2.0, 1.0), "main": {"floor": 0.05, "ceiling": 2.0, "default": 1.0, "store": "settings", "stricter": "lower"}},
    "max_position_pct": {"label": "Max size of one position", "unit": "% of equity", "kind": "float", "help": "Ek position equity ka itna hi.",
                         "lab": (5.0, 25.0, 15.0), "main": {"floor": 5.0, "ceiling": 25.0, "default": 15.0, "store": "settings", "stricter": "lower"}},
    "max_open_positions": {"label": "Max open positions", "unit": "positions", "kind": "int", "help": "Ek saath kitne trade khule reh sakte hain.",
                           "lab": (1, 8, 4), "main": {"floor": 1, "ceiling": 8, "default": 4, "store": "settings", "stricter": "lower"}},
    "daily_loss_limit_pct": {"label": "Daily loss limit", "unit": "% of equity", "kind": "float", "help": "Din ka nuksan is se zyada ho to us UTC din naye trade band.",
                             "lab": (1.0, 10.0, 5.0), "main": {"floor": 0.5, "ceiling": 10.0, "default": 5.0, "store": "settings", "stricter": "lower"}},
    "auto_pause_min_trades": {"label": "Auto-pause: after N closed trades", "unit": "trades", "kind": "int", "help": "Itne band trades ke baad PF check hota hai.",
                              "lab": (5, 100, 20), "main": {"floor": 5, "ceiling": 20, "default": 20, "store": "overlay", "cfg": "p1_wallet_pause_min_trades", "stricter": "lower"}},
    "auto_pause_pf_below": {"label": "Auto-pause: profit factor below", "unit": "PF", "kind": "float", "help": "Is se kam PF ho to wallet khud ruk jata hai.",
                            "lab": (0.5, 3.0, 0.9), "main": {"floor": 0.9, "ceiling": 3.0, "default": 0.9, "store": "overlay", "cfg": "p1_wallet_pause_pf_below", "stricter": "higher"}},
    "min_net_rr": {"label": "Minimum net RR (after costs)", "unit": "x", "kind": "float", "help": "Fees ke baad reward/risk kam se kam itna.",
                   "lab": (1.5, 10.0, 2.0), "main": {"floor": 2.0, "ceiling": 20.0, "default": 2.0, "store": "overlay", "cfg": "p1_min_net_rr", "stricter": "higher"}},
    "min_notional_usd": {"label": "Min trade size", "unit": "USD", "kind": "float", "help": "Isse chhota trade nahi liya jayega.",
                         "lab": (5.0, 1000.0, 5.0), "main": {"floor": 5.0, "ceiling": 1000.0, "default": 5.0, "store": "settings", "stricter": "higher"}},
    "fee_pct": {"label": "Fee per side", "unit": "%", "kind": "float", "help": "MAIN ke liye sirf dikhane ke liye (0.10 %). LAB mein 0.10 se kam nahi.",
                "lab": (0.10, 1.0, 0.10), "main": None},
    "slippage_pct": {"label": "Slippage per side", "unit": "%", "kind": "float", "help": "MAIN ke liye sirf dikhane ke liye (0.05 %). LAB mein 0.05 se kam nahi.",
                     "lab": (0.05, 2.0, 0.05), "main": None},
    "allowed_timeframes": {"label": "Allowed timeframes", "unit": "", "kind": "list", "options": ALL_TF, "help": "Kaun si timeframe ke signal liye ja sakte hain.",
                           "lab": (None, None, ["4h", "1d"]), "main": {"default": ["4h", "1d"], "options": ["4h", "1d"], "store": "overlay", "cfg": "main_wallet_allowed_timeframes", "stricter": "subset"}},
    "regime_gate": {"label": "Regime gate (BTC above 200-day average, no downtrend)", "unit": "", "kind": "bool", "help": "MAIN mein hamesha ON.",
                    "lab": (None, None, True), "main": None},
    "coin_allowlist": {"label": "Coin allowlist", "unit": "", "kind": "list", "options": None, "help": "Khali list (LAB) = sab coins. MAIN mein sirf aaj ki list ke andar.",
                       "lab": (None, None, []), "main": {"default": MAIN_COINS, "options": MAIN_COINS, "store": "overlay", "cfg": "main_wallet_coin_allowlist", "stricter": "subset"}},
}
MAIN_LOCKED = {"fee_pct": 0.10, "slippage_pct": 0.05, "regime_gate": True}      # shown, not editable


def spec_for(wtype):
    """JSON-safe spec for the UI: floor / ceiling / default / locked per key."""
    out = {}
    for k, s in SPEC.items():
        row = {"key": k, "label": s["label"], "unit": s["unit"], "kind": s["kind"], "help": s["help"], "options": s.get("options")}
        if wtype == "MAIN":
            m = s["main"]
            if m is None:
                row.update(locked=True, default=MAIN_LOCKED[k], floor=None, ceiling=None)
            else:
                row.update(locked=False, floor=m.get("floor"), ceiling=m.get("ceiling"), default=m["default"], stricter=m["stricter"])
                if s["kind"] == "list":
                    row["options"] = m["options"]
        else:
            lo, hi, d = s["lab"]
            row.update(locked=False, floor=lo, ceiling=hi, default=d, stricter=None)
        out[k] = row
    return out


def defaults(wtype):
    return {k: v["default"] for k, v in spec_for(wtype).items()}


def clean_value(wtype, key, value):
    """Return the clean value, or raise ValueError(message). Enforces the hard floor / ceiling and (MAIN) the stricter-only rule."""
    if key not in SPEC:
        raise ValueError(f"unknown limit {key}")
    row = spec_for(wtype)[key]
    if row["locked"]:
        raise ValueError(f"{row['label']}: MAIN_WALLET mein locked hai, badla nahi ja sakta")
    kind = row["kind"]
    if kind == "bool":
        if not isinstance(value, bool):
            raise ValueError(f"{row['label']}: on/off chahiye")
        return value
    if kind == "list":
        if not isinstance(value, list) or any(not isinstance(x, str) for x in value) or len(value) > 80:
            raise ValueError(f"{row['label']}: list chahiye")
        v = list(dict.fromkeys(x.strip() for x in value if x.strip()))
        if key == "allowed_timeframes":
            bad = [x for x in v if x not in (row["options"] or ALL_TF)]
            if bad:
                raise ValueError(f"{row['label']}: ye allowed nahi: {', '.join(bad)}")
            if wtype == "LAB" and not v:
                raise ValueError(f"{row['label']}: kam se kam ek timeframe")
        if key == "coin_allowlist":
            v = [x.upper().replace("USDT", "/USDT") if "/" not in x and x.upper().endswith("USDT") else x.upper() for x in v]
            if wtype == "MAIN":
                bad = [x for x in v if x not in MAIN_COINS]
                if bad:
                    raise ValueError(f"{row['label']}: MAIN mein sirf aaj ki list ke coin (naye coin nahi): {', '.join(bad)}")
            elif any("/" not in x or len(x) > 20 for x in v):
                raise ValueError(f"{row['label']}: coin ka format BTC/USDT")
        return v
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{row['label']}: number chahiye")
    if isinstance(value, bool) or x != x:
        raise ValueError(f"{row['label']}: number chahiye")
    if kind == "int":
        if x != int(x):
            raise ValueError(f"{row['label']}: poora number chahiye")
        x = int(x)
    lo, hi = row["floor"], row["ceiling"]
    if x < lo or x > hi:
        raise ValueError(f"{row['label']}: {lo:g} se {hi:g} ke beech rakhein (hard limit)")
    if wtype == "MAIN" and SPEC[key]["main"]["store"] == "overlay":
        d, st = row["default"], row.get("stricter")
        if (st == "higher" and x < d) or (st == "lower" and x > d):
            raise ValueError(f"{row['label']}: MAIN mein safe default {d:g} se dheela nahi ho sakta (Prompt 1 gate)")
    return x


def direction(key, old, new):
    """'stricter' / 'looser' / 'neutral' for the change log."""
    s = SPEC[key]
    st = (s["main"] or {}).get("stricter") if s.get("main") else None
    if st is None:
        st = {"risk_per_trade_pct": "lower", "max_position_pct": "lower", "max_open_positions": "lower", "daily_loss_limit_pct": "lower", "auto_pause_min_trades": "lower",
              "auto_pause_pf_below": "higher", "min_net_rr": "higher", "min_notional_usd": "higher", "fee_pct": "higher", "slippage_pct": "higher"}.get(key)
    try:
        if isinstance(new, list):
            return "looser" if len(set(new)) > len(set(old or [])) else ("stricter" if len(set(new)) < len(set(old or [])) else "neutral")
        if isinstance(new, bool):
            return "stricter" if new and not old else ("looser" if old and not new else "neutral")
        if st == "lower":
            return "stricter" if new < old else "looser" if new > old else "neutral"
        if st == "higher":
            return "stricter" if new > old else "looser" if new < old else "neutral"
    except TypeError:
        pass
    return "neutral"


# ------------------------------------------------------------------ MAIN storage
def _main_settings_saved():
    from paper_trading import wallet
    try:
        return json.loads(wallet._get("settings") or "{}")
    except Exception:
        return {}


def _main_overlay_saved():
    from paper_trading import wallet
    try:
        return json.loads(wallet._get("limits_overlay") or "{}")
    except Exception:
        return {}


def apply_saved():
    """Push the saved MAIN gate overlay into config_v4 (called when the wallet tables are ready, and after each change). Never raises."""
    try:
        from paper_trading import config_v4
        config_v4.set_overlay(_main_overlay_saved())
    except Exception:
        pass


def main_values():
    from paper_trading import config_v4, wallet
    s = wallet.settings()
    return {"risk_per_trade_pct": float(s["risk_per_trade_pct"]), "max_position_pct": float(s["max_position_pct"]), "max_open_positions": int(s["max_open_positions"]),
            "daily_loss_limit_pct": float(s["daily_loss_limit_pct"]), "auto_pause_min_trades": int(config_v4.get("p1_wallet_pause_min_trades")),
            "auto_pause_pf_below": float(config_v4.get("p1_wallet_pause_pf_below")), "min_net_rr": float(config_v4.get("p1_min_net_rr")),
            "min_notional_usd": float(s["min_notional_usd"]), "fee_pct": float(s["fee_pct"]), "slippage_pct": float(s["slippage_pct"]),
            "allowed_timeframes": list(config_v4.get("main_wallet_allowed_timeframes")), "regime_gate": True, "coin_allowlist": list(config_v4.get("main_wallet_coin_allowlist"))}


def lab_values(wallet_id):
    from paper_trading import multi_wallet
    return multi_wallet.lab_limits(wallet_id)


def get_limits(wallet_id):
    return main_values() if wallet_id == "MAIN_WALLET" else lab_values(wallet_id)


def _log(wallet_id, key, old, new, actor, reason):
    from data_engine import storage
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    storage.record_config_change(f"wallet:{wallet_id}:{key}", json.dumps(old), json.dumps(new), direction(key, old, new), True, actor, reason, now)


def set_limits(wallet_id, changes, confirm=False, actor="owner"):
    """Apply {key: value}. confirm must be True (the page shows old -> new first). All-or-nothing: one invalid value changes nothing.
    Returns {"changed": {key: [old, new]}, "limits": {...}}."""
    if not confirm:
        raise PermissionError("confirmation required")
    if not isinstance(changes, dict) or not changes:
        raise ValueError("kuch badalne ko nahi diya")
    from paper_trading import multi_wallet, wallet
    wtype = "MAIN" if wallet_id == "MAIN_WALLET" else (multi_wallet.get_wallet(wallet_id) or {}).get("wtype")
    if wtype is None:
        raise KeyError("unknown wallet")
    cur = get_limits(wallet_id)
    clean = {k: clean_value(wtype, k, v) for k, v in changes.items()}
    diff = {k: [cur.get(k), v] for k, v in clean.items() if cur.get(k) != v}
    if not diff:
        return {"changed": {}, "limits": cur}
    if wtype == "MAIN":
        wallet.ensure()
        with wallet._lock:
            saved, ov = _main_settings_saved(), _main_overlay_saved()
            for k, (_old, new) in diff.items():
                m = SPEC[k]["main"]
                if m["store"] == "settings":
                    saved[k] = new
                else:
                    ov[m["cfg"]] = new
            from paper_trading import config_v4
            vals, problems = config_v4.validate(ov)
            for k, (_o, new) in diff.items():
                m = SPEC[k]["main"]
                if m["store"] == "overlay" and vals[m["cfg"]] != new:
                    raise ValueError(f"{SPEC[k]['label']}: Prompt 1 gate se dheela, refuse")
            wallet._set("settings", json.dumps(saved))
            wallet._set("limits_overlay", json.dumps(ov))
        apply_saved()
    else:
        multi_wallet.save_lab_limits(wallet_id, {k: v[1] for k, v in diff.items()})
    for k, (old, new) in diff.items():
        _log(wallet_id, k, old, new, actor, "owner changed a limit in Settings (applies from the next scan; open positions unchanged)")
    return {"changed": diff, "limits": get_limits(wallet_id)}


def reset_defaults(wallet_id, confirm=False, actor="owner"):
    """One click back to the safe defaults. For MAIN this also removes the gate overlay (= exactly the Prompt 1 values)."""
    if not confirm:
        raise PermissionError("confirmation required")
    from paper_trading import multi_wallet, wallet
    if wallet_id == "MAIN_WALLET":
        wtype = "MAIN"
        wallet.ensure()
        cur = main_values()
        dflt = defaults("MAIN")
        diff = {k: [cur[k], dflt[k]] for k in dflt if SPEC[k]["main"] is not None and cur.get(k) != dflt[k]}
        with wallet._lock:
            saved = _main_settings_saved()
            for k in list(saved):
                if k in ("risk_per_trade_pct", "max_position_pct", "max_open_positions", "daily_loss_limit_pct", "min_notional_usd"):
                    saved.pop(k)
            wallet._set("settings", json.dumps(saved))
            wallet._set("limits_overlay", "{}")
        apply_saved()
    else:
        w = multi_wallet.get_wallet(wallet_id)
        if not w:
            raise KeyError("unknown wallet")
        cur = lab_values(wallet_id)
        dflt = defaults("LAB")
        diff = {k: [cur[k], dflt[k]] for k in dflt if cur.get(k) != dflt[k]}
        multi_wallet.clear_lab_limits(wallet_id)
    for k, (old, new) in diff.items():
        _log(wallet_id, k, old, new, actor, "reset to the safe defaults")
    return {"changed": diff, "limits": get_limits(wallet_id)}
