"""Z1 item 5: print the CURRENT value of every hard safety gate (read from code defaults) next to the plan's required value.

Usage: python tools/gate_values.py   (exit code 1 if any gate is weaker than required)
A gate may be stricter than required, never looser. Direction: 'max' = value must be <= required, 'min' = value must be >= required.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def collect():
    from paper_trading import wallet, risk_v3, engine as eng, telegram_bot, kill_switch
    d = wallet.DEFAULTS
    t = telegram_bot._DEFAULTS
    # (name, current, required, direction, where)
    rows = [
        ("daily loss limit %", d["daily_loss_limit_pct"], 5.0, "max", "wallet.DEFAULTS"),
        ("daily loss limit hard max %", wallet.DAILY_LOSS_LIMIT_HARD_MAX_PCT, 10.0, "max", "wallet constant (ceiling)"),
        ("position cap % of equity", d["max_position_pct"], 15.0, "max", "wallet.DEFAULTS"),
        ("position cap % (risk_v3)", risk_v3.MAX_POSITION_NOTIONAL_PCT, 15.0, "max", "risk_v3"),
        ("risk per trade %", d["risk_per_trade_pct"], 1.0, "max", "wallet.DEFAULTS"),
        ("risk per trade % (risk_v3)", risk_v3.MAX_RISK_PER_TRADE_PCT, 1.0, "max", "risk_v3"),
        ("min notional USD", d["min_notional_usd"], 5.0, "min", "wallet.DEFAULTS"),
        ("min notional USD (risk_v3)", risk_v3.MIN_NOTIONAL_USD, 5.0, "min", "risk_v3"),
        ("max open positions", d["max_open_positions"], 4, "max", "wallet.DEFAULTS"),
        ("max open positions (risk_v3)", risk_v3.MAX_OPEN_POSITIONS, 4, "max", "risk_v3"),
        ("fee % per side", d["fee_pct"], 0.1, "min", "wallet.DEFAULTS"),
        ("fee % per side (risk_v3)", risk_v3.MIN_FEE_PCT, 0.1, "min", "risk_v3"),
        ("slippage % per side (minimum)", d["slippage_pct"], 0.05, "min", "wallet.DEFAULTS"),
        ("slippage % per side (risk_v3)", risk_v3.MIN_SLIPPAGE_PCT, 0.05, "min", "risk_v3"),
        ("signal freshness minutes", t["signal_freshness_minutes"], 15, "max", "telegram_bot._DEFAULTS"),
        ("signal price drift %", t["signal_price_drift_pct"], 0.5, "max", "telegram_bot._DEFAULTS"),
        ("fresh-signal sweep seconds", eng.TELEGRAM_SWEEP_INTERVAL_SECONDS, 60, "max", "engine constant"),
        ("portfolio heat cap %", risk_v3.MAX_PORTFOLIO_HEAT_PCT, 4.0, "max", "risk_v3"),
        ("cluster risk cap %", risk_v3.MAX_CLUSTER_RISK_PCT, 2.0, "max", "risk_v3"),
        ("same-coin cap", d["same_coin_cap"], 5, "max", "wallet.DEFAULTS"),
        ("signal expiry seconds (X01)", d["x01_expiry_s"], 3600, "max", "wallet.DEFAULTS"),
        ("signal max drift % (X01)", d["x01_max_drift_pct"], 0.3, "max", "wallet.DEFAULTS"),
        ("long only", d["long_only"], True, "eq", "wallet.DEFAULTS"),
        ("kill switch is_active() callable", callable(kill_switch.is_active), True, "eq", "paper_trading.kill_switch"),
    ]
    return rows


def ok(cur, req, direction):
    if direction == "max":
        return cur <= req
    if direction == "min":
        return cur >= req
    return cur == req


def main():
    rows = collect()
    bad = 0
    print(f"{'gate':38} {'current':>9} {'required':>9}  dir  status  where")
    for name, cur, req, dr, where in rows:
        good = ok(cur, req, dr)
        bad += 0 if good else 1
        print(f"{name:38} {str(cur):>9} {str(req):>9}  {dr:3}  {'OK' if good else 'WEAKER'}  {where}")
    print(f"\n{len(rows) - bad}/{len(rows)} gates at or stricter than required")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
