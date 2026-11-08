"""Master plan V3 X17 helper for the settings save endpoints: a LOOSER change needs confirm=true, a change past a hard
safety floor is refused, stricter/neutral changes go through. Checked for the whole request BEFORE anything is saved, so a
refused request changes nothing. Applied changes are logged through config_log.guarded_change."""
from fastapi import HTTPException

from paper_trading import config_log


def preflight(changes, confirm=False, alias=None):
    """changes: {key: (old, new)}. Raises HTTPException(409) when something needs a confirm or is past a hard floor."""
    alias = alias or {}
    needs, rejected = [], []
    for key, (old, new) in changes.items():
        k = alias.get(key, key)
        if config_log.classify_change(k, old, new) != config_log.LOOSER:
            continue
        if config_log.violates_hard_floor(k, new):
            rejected.append(key)
        elif not confirm:
            needs.append(key)
    if rejected:
        raise HTTPException(409, {"status": "rejected", "fields": rejected,
                                  "message": "Blocked: this would loosen a safety gate past its fixed limit. Gates can only be made stricter."})
    if needs:
        raise HTTPException(409, {"status": "needs_confirm", "fields": needs,
                                  "message": "This loosens a limit (" + ", ".join(needs) + "). Send the same request with confirm=true to apply it; it will be logged."})


def log_applied(changes, confirm=False, actor="owner", alias=None):
    """Record each applied change (the save itself already happened). Fail-soft."""
    alias = alias or {}
    for key, (old, new) in changes.items():
        try:
            config_log.guarded_change(alias.get(key, key), old, new, lambda v: None, actor=actor, confirm=bool(confirm))
        except Exception:
            pass
