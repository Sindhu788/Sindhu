"""Prompt 4 Part E: short strategy names (ST1, ST2, ...), the status of every strategy (active / inactive / shadow + the reason) and the owner's
manual switch. PAPER ONLY.

The switch can only make things STRICTER or move a strategy to shadow; it never touches a gate:
  * OFF  -> the strategy goes onto the existing MAIN_WALLET pause list (wallet.paused(), enforced by the wallet today) and the shadow journal skips it.
  * ON   -> removes that manual pause. A strategy that does not pass the Prompt 1 gates (validation class FAILED / not allowed, timeframe not allowed)
            stays "shadow only": switching ON never lets it into MAIN_WALLET, because the F1 gates run on every signal regardless of this switch.
Every change is written to the append-only config_change_log (who / when / old / new)."""
import json
import os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES_FILE = os.path.join(HERE, "strategy_short_names.json")
SHADOW_MODULE_IDS = ("ST-PB4H", "ST-BR4H")
NEW_FIRST = ("ST-PB4H", "ST-BR4H")


def _classes():
    with open(os.path.join(HERE, "validation_classes.json"), encoding="utf-8") as f:
        return json.load(f).get("classes", {})


def _all_ids():
    ids = dict(_classes())
    for s in SHADOW_MODULE_IDS:
        ids.setdefault(s, {"class": "NOT VALIDATED", "entry_tf": "4h", "name": s})
    return ids


def build_names():
    """Stable mapping {strategy_id: 'ST<n>'}: the two new 4h strategies first, then the library by name. Ids not in the saved file are
    appended with the next free numbers (sorted), so existing short names never change."""
    ids = _all_ids()
    saved = {}
    try:
        with open(NAMES_FILE, encoding="utf-8") as f:
            saved = json.load(f)
    except Exception:
        saved = {}
    if saved and all(i in saved for i in ids):
        return {i: saved[i] for i in ids}
    out = dict(saved)
    order = [i for i in NEW_FIRST if i in ids] + sorted((i for i in ids if i not in NEW_FIRST), key=lambda i: (str(ids[i].get("name", "")).lower(), i))
    n = len(out)
    for i in order:
        if i not in out:
            n += 1
            out[i] = f"ST{n}"
    return {i: out[i] for i in ids}


def _kv():
    from paper_trading import wallet
    try:
        return json.loads(wallet._get("strategy_switch") or "{}")
    except Exception:
        return {}


def _cfg(k):
    from paper_trading import p1_gates
    return p1_gates._cfg(k)


def classify(sid, meta=None, switch=None, paused=None):
    """{'status': active|inactive|shadow, 'reasons': [...], 'vclass', 'entry_tf', 'wallet_eligible', 'manual'}"""
    from paper_trading import wallet
    meta = meta or _all_ids().get(sid, {})
    switch = _kv() if switch is None else switch
    paused = wallet.paused() if paused is None else paused
    vclass, tf = meta.get("class", "NOT VALIDATED"), meta.get("entry_tf")
    why = []
    if vclass not in set(_cfg("main_wallet_allowed_validation_classes")):
        why.append("FAILED validation" if vclass == "FAILED" else f"validation class {vclass} is not allowed in MAIN_WALLET")
    if tf is not None and tf not in set(_cfg("main_wallet_allowed_timeframes")):
        why.append(f"timeframe {tf} is not allowed in MAIN_WALLET (only {', '.join(_cfg('main_wallet_allowed_timeframes'))})")
    manual = (switch.get(sid) or {}).get("state")
    pz = paused.get(sid)
    eligible = not why
    reasons = list(why)
    if pz:
        reasons.append("paused for MAIN_WALLET: " + str(pz.get("why") or pz.get("reason") or "paused"))
    if manual == "off":
        status = "inactive"
        reasons = ["manually switched off by the owner"] + [r for r in reasons if not r.startswith("paused for MAIN_WALLET: manual")]
    elif sid in SHADOW_MODULE_IDS:
        status = "shadow"
        reasons = ["shadow mode: signals are journaled only (needs lockbox PASS + forward test before MAIN_WALLET)"] + reasons
    elif manual == "on" and not eligible:
        status, reasons = "shadow", ["switched on by the owner, but shadow only: " + "; ".join(why)]
    elif eligible and not pz:
        status = "active"
    else:
        status = "inactive"
    return {"status": status, "reasons": reasons, "vclass": vclass, "entry_tf": tf, "wallet_eligible": bool(eligible and not pz and manual != "off"), "manual": manual}


def is_off(sid):
    return (_kv().get(sid) or {}).get("state") == "off"


def set_switch(sid, state, confirm=False, actor="owner"):
    """Owner action. `confirm` must be True (the page asks first; the server refuses without it). Returns the new classification."""
    from data_engine import storage
    from paper_trading import wallet
    ids = _all_ids()
    if sid not in ids:
        raise KeyError("unknown strategy")
    if state not in ("on", "off"):
        raise ValueError("state must be 'on' or 'off'")
    if not confirm:
        raise PermissionError("confirmation required")
    wallet.ensure()
    kv = _kv()
    old = (kv.get(sid) or {}).get("state") or "default"
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    kv[sid] = {"state": state, "at": now, "by": actor}
    wallet._set("strategy_switch", json.dumps(kv))
    pz = wallet.paused()
    if state == "off":
        if sid not in pz:
            pz[sid] = {"at": now, "why": "manual switch off (owner)", "manual": True}
            wallet._set("paused_strategies", json.dumps(pz))
            wallet._journal("pause", "manual switch off by the owner", research={"strategy_id": sid, "strategy_name": ids[sid].get("name")})
    else:
        if (pz.get(sid) or {}).get("manual"):
            wallet.unpause(sid)                      # only removes a MANUAL pause; an automatic pause (PF / drawdown) stays until the owner un-pauses it there
    storage.record_config_change(f"strategy_switch:{sid}", old, state, "neutral" if state == "on" else "stricter", True, actor,
                                 "owner switch on the Results page (gates unchanged)", now)
    return classify(sid)


def change_log(limit=50):
    from data_engine import storage
    rows = storage.list_config_changes(limit=500)
    return [r for r in rows if str(r["setting_key"]).startswith("strategy_switch:")][:limit]
