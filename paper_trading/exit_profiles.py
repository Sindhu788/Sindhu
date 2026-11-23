"""Grand Phase 2 (2.5): named exit profiles for LAB wallets. A profile is just a rule set of research/g2/whatif.py (the same rules the what-if page
tests). DEFAULT = "none" = the exits the strategy already has. MAIN_WALLET never reads this module (R4): it keeps its current exits.
Nothing here is switched on anywhere; Phase 3 lets a LAB wallet pick one by name."""
PROFILES = {
    "none": {},
    "partial_50_at_1R": {"partial_tp": {"at_r": 1.0, "fraction": 0.5}},
    "breakeven_at_1R": {"breakeven": {"at_r": 1.0}},
    "trail_atr_after_1R": {"trail_atr": {"after_r": 1.0, "mult": 2.0}},
    "time_stop_6_bars": {"time_stop": {"bars": 6, "min_progress_r": 0.5}},
    "cooldown_6_bars": {"cooldown": {"bars": 6}},
    "min_net_rr_2": {"min_rr": 2.0, "min_target": True},
}
MAIN_ALLOWED = ("none",)          # MAIN_WALLET: only the current exits


def names():
    return list(PROFILES)


def rules(name):
    if name not in PROFILES:
        raise KeyError(name)
    return dict(PROFILES[name])


def allowed_for(wallet_type, name):
    """MAIN wallets can only use 'none'; LAB wallets any known profile."""
    if wallet_type == "MAIN":
        return name in MAIN_ALLOWED
    return name in PROFILES
