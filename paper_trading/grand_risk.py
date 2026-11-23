"""Grand plan Phase 2 (K1-K11): readiness, decay, circuit breakers, portfolio risk, regime, market signals, data quality, forward-test
dashboard, strategy health cards, backtest explorer, backup status. PAPER ONLY.

Hard rules kept here:
- MAIN wallet, its gates, epoch, positions and the S-A-vt tracker (p13_*) are READ-ONLY: this module only SELECTs them. Every MAIN rule
  is SHADOW (computes + alerts, never acts).
- Risk actions apply to the five LAB research wallets only, through lab_buckets._open_for -> lab_gate(); fail-open (a bug here never
  blocks or changes MAIN, and at worst lets a LAB paper entry through as before).
- Nothing here can enable real money; "READY" in the scorecard is a checklist result, never a switch.
- Own tables (RLS on, no anon / authenticated rights): grand_flags, grand_state, research_market_signals.
  Migration sql/grand_p2.sql, rollback sql/grand_p2_rollback.sql."""
import glob
import gzip
import json
import math
import os
import threading
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "docs", "backtests", "results")
FROZEN_DIR = os.path.join(ROOT, "docs", "backtests", "frozen")
DECISION_DATE = date(2027, 2, 15)
TABLES = ("grand_flags", "grand_state", "research_market_signals")
_DDL = [
    "CREATE TABLE IF NOT EXISTS grand_flags (k TEXT PRIMARY KEY, v TEXT, updated_at TEXT)",
    "CREATE TABLE IF NOT EXISTS grand_state (k TEXT PRIMARY KEY, v TEXT, updated_at TEXT)",
    "CREATE TABLE IF NOT EXISTS research_market_signals (day TEXT, source TEXT, metric TEXT, symbol TEXT, value DOUBLE PRECISION, "
    "quality TEXT, fetched_at TEXT, PRIMARY KEY (day, source, metric, symbol))",
]
# Feature flags. Read-only features default ON; LAB-behaviour features default ON only because their tests pass (tests/test_grand_risk.py);
# the regime gate for LAB is OFF by default (prompt K5). Override: env SINDHU_FLAG_<NAME>=on|off, or a grand_flags row.
FLAGS = {
    "k2_lab_autopause": True, "k3_lab_breakers": True, "k5_lab_regime_gate": False, "lab_emergency_stop": False,
    "k6_market_signals": True, "k7_data_quality": True, "k11_restore_drill": True,
    # app (remote flags, the app has the same local fallbacks)
    "u_today_card": True, "u_traffic_lights": True, "u_simple_mode": True, "u_explain": True, "u_tour": True, "u_widget": True,
    "u_search": True, "u_favourites": True, "u_quick_actions": True, "u_quiet_hours": True, "u_summary": True, "u_changes": True,
    "u_compare": True, "u_journal_notes": True, "u_export": True, "u_help": True, "u_voice": True, "u_weather": True,
    "k_research_hub": True, "k_forward_dashboard": True, "k_readiness": True, "k_backup_status": True,
    # GGM (20 Nov 2026): read-only features ON after tests; T1 paper-vs-live OFF; W5 simulated shorts for custom LAB OFF
    "ggm_scorecard": True, "ggm_edge_card": True, "ggm_perf_strip": True, "ggm_prereg": True, "ggm_scoreboard": True,
    "t1_paper_vs_live": False, "t2_exec_quality": True, "t3_shadow_real": True, "t4_replay": True, "t5_leaderboard": True,
    "t6_ruin": True, "t7_sizer": True, "t8_benchmarks": True, "t9_heatmap": True, "t10_savt_alert": True,
    "w1_catchup": True, "w4_lab_exit_profile": True, "w5_lab_shorts": False, "w8_alerts_page": True, "w9_restore_button": True,
    "m3_crash_reports": True, "ggm_history_sync": True, "ggm_daily_forward": True,
    # NX (21 Nov 2026): the external scan trigger changes behaviour (wakes/starts scans) so it is OFF; the daily heartbeat is a read-only message
    "nx_scan_trigger": False, "nx_heartbeat": True,
    # NX N6 Chart Lab: shadow log + page ON (read-only); the hourly background scan (network + memory on the free server) OFF
    "chartlab_shadow": True, "chartlab_autoscan": False,
    # FD (22 Nov 2026): stale-daily-data warning on the owner banner/health = read-only, ON; reading the forward daily table after an explicit unseal changes research input, so OFF
    "fd_daily_stale_warning": True, "fd_read_forward_daily": False,
}
BREAKER = {"daily_loss_pct": 5.0, "dd_half_pct": 10.0, "dd_quarter_pct": 20.0}
CUSUM_K, CUSUM_H, CUSUM_MIN_TRADES = 0.5, 5.0, 20
_ready = [None]
_lock = threading.Lock()
_mem = {}


# ------------------------------------------------------------------ storage
def _conn():
    from data_engine import storage
    return storage.get_conn()


def _ident():
    try:
        from data_engine import db_backend, storage
        return "pg" if db_backend.IS_POSTGRES else str(storage.DB_PATH)
    except Exception:
        return "?"


def ensure():
    if _ready[0] == _ident():
        return
    from data_engine import db_backend
    with _conn() as c:
        for q in _DDL:
            c.execute(q)
        if db_backend.IS_POSTGRES:
            for t in TABLES:
                c.execute(f"ALTER TABLE {t} ENABLE ROW LEVEL SECURITY")
                c.execute(f"REVOKE ALL ON {t} FROM anon, authenticated")
    _ready[0] = _ident()


def _rows(sql, params=()):
    with _conn() as c:
        cur = c.execute(sql, params)
        cols = [d[0] for d in cur.description] if cur.description else []
        return [dict(zip(cols, r)) for r in cur.fetchall()]


def now_utc():
    return datetime.now(timezone.utc)


def state_get(k, default=None):
    ensure()
    r = _rows("SELECT v FROM grand_state WHERE k = ?", (k,))
    if not r:
        return default
    try:
        return json.loads(r[0]["v"])
    except Exception:
        return default


def state_set(k, v, now=None):
    ensure()
    with _conn() as c:
        c.execute("DELETE FROM grand_state WHERE k = ?", (k,))
        c.execute("INSERT INTO grand_state (k, v, updated_at) VALUES (?,?,?)", (k, json.dumps(v, default=str), (now or now_utc()).isoformat()))


def flag(name):
    env = os.environ.get("SINDHU_FLAG_" + name.upper())
    if env is not None:
        return env.strip().lower() in ("1", "on", "true", "yes")
    try:
        ensure()
        r = _rows("SELECT v FROM grand_flags WHERE k = ?", (name,))
        if r:
            return str(r[0]["v"]).lower() in ("1", "on", "true", "yes")
    except Exception:
        pass
    return bool(FLAGS.get(name, False))


def set_flag(name, on, now=None):
    if name not in FLAGS:
        raise KeyError(name)
    ensure()
    with _conn() as c:
        c.execute("DELETE FROM grand_flags WHERE k = ?", (name,))
        c.execute("INSERT INTO grand_flags (k, v, updated_at) VALUES (?,?,?)", (name, "on" if on else "off", (now or now_utc()).isoformat()))


def all_flags():
    return {k: flag(k) for k in FLAGS}


def _send(text, send=None):
    try:                                                  # GGM W8: keep an alert history for the Alerts & Errors page
        from paper_trading import ggm_alerts
        ggm_alerts.log_alert(text, now_utc().isoformat())
    except Exception:
        pass
    try:
        if send is not None:
            return send(text)
        if os.environ.get("PYTEST_CURRENT_TEST"):
            return None
        from paper_trading import telegram_bot
        return telegram_bot.send_private_message(text)
    except Exception:
        return None


def prefs():
    """U13 alert preferences (set from the app / Telegram /quiet). Quiet hours are PKT hours (UTC+5)."""
    p = {"quiet_from": None, "quiet_to": None, "decay_alerts": True, "data_alerts": True, "lab_daily_loss_pct": BREAKER["daily_loss_pct"]}
    try:
        p.update(state_get("alert_prefs") or {})
    except Exception:
        pass
    return p


def in_quiet_hours(now, p=None):
    p = p or prefs()
    a, b = p.get("quiet_from"), p.get("quiet_to")
    if a is None or b is None or a == b:
        return False
    h = (now.hour + 5) % 24
    return a <= h < b if a < b else (h >= a or h < b)


def _alert_once(key, text, now, send=None, hours=12):
    p = prefs()
    if (key.startswith("dq:") and not p.get("data_alerts", True)) or (key.startswith("decay:") and not p.get("decay_alerts", True)):
        return False
    if in_quiet_hours(now, p):
        q = state_get("quiet_queue", []) or []
        q.append({"key": key, "text": text, "at": now.isoformat()})
        state_set("quiet_queue", q[-20:], now)
        return False
    last = state_get("alert:" + key)
    if last:
        try:
            if now - datetime.fromisoformat(last) < timedelta(hours=hours):
                return False
        except Exception:
            pass
    state_set("alert:" + key, now.isoformat(), now)
    _send(text, send)
    return True


def plain_alert(what, doing, action):
    """U14: every alert says what happened, what the system is doing, and whether the owner has to act."""
    return f"SINDHU (paper)\nKya hua: {what}\nSystem kya kar raha hai: {doing}\nAapko kuch karna hai? {action}"


# ------------------------------------------------------------------ research files (deployed with the repo)
def _load(name):
    key = ("file", name)
    if key not in _mem:
        p = os.path.join(RES, name)
        try:
            _mem[key] = json.load(open(p, encoding="utf-8"))
        except Exception:
            _mem[key] = None
    return _mem[key]


def g1_meta():
    if ("g1",) not in _mem:
        out = {}
        for f in glob.glob(os.path.join(RES, "g1_*_lockbox.json")):
            try:
                j = json.load(open(f, encoding="utf-8"))
            except Exception:
                continue
            if "strategy_id" not in j or "lockbox" not in j:
                continue
            lm = j["lockbox"].get("metrics") or {}
            out[j["strategy_id"]] = {"name": j.get("name"), "tf": j.get("entry_tf"), "verdict": j.get("verdict"), "why": j.get("why"),
                                     "config_hash": j.get("config_hash"), "lockbox_trades": lm.get("trades"), "lockbox_pf": lm.get("profit_factor"),
                                     "lockbox_expectancy_r": lm.get("expectancy_r"), "lockbox_max_dd_r": lm.get("max_drawdown_r"),
                                     "lockbox_win_pct": lm.get("win_pct"), "design_pf": (j.get("design") or {}).get("metrics", {}).get("profit_factor")}
        _mem[("g1",)] = out
    return _mem[("g1",)]


def integrity():
    return _load("grand_integrity.json") or {"strategies": [], "library_pbo": {}, "summary": {}}


def prereg():
    return _load("grand_s43_s44.json") or {"results": {}}


def _daily_matrix():
    if ("daily",) not in _mem:
        import pandas as pd
        try:
            _mem[("daily",)] = pd.read_csv(os.path.join(RES, "grand_integrity_daily_r4.csv.gz"), index_col=0, parse_dates=True)
        except Exception:
            _mem[("daily",)] = None
    return _mem[("daily",)]


# ------------------------------------------------------------------ forward (paper) results per strategy, read-only
def forward_stats():
    """{strategy_id: {trades, rs, first, last, days}} from the research engine's closed paper positions (R = pnl / risk_amount)."""
    out = {}
    try:
        rows = _rows("SELECT strategy_id, pnl, risk_amount, entry_time, exit_time FROM paper_positions WHERE status = 'closed' "
                     "AND strategy_id IS NOT NULL ORDER BY exit_time")
    except Exception:
        return out
    for r in rows:
        risk = float(r["risk_amount"] or 0)
        if risk <= 0:
            continue
        d = out.setdefault(r["strategy_id"], {"rs": [], "first": None, "last": None})
        d["rs"].append(float(r["pnl"] or 0) / risk)
        t0 = _ts(r["entry_time"])
        t1 = _ts(r["exit_time"]) or t0
        d["first"] = t0 if d["first"] is None or (t0 and t0 < d["first"]) else d["first"]
        d["last"] = t1 if d["last"] is None or (t1 and t1 > d["last"]) else d["last"]
    for d in out.values():
        d["trades"] = len(d["rs"])
        d["days"] = max(0, (now_utc() - d["first"]).days) if d["first"] else 0
    return out


def _ts(v):
    if v is None:
        return None
    try:
        x = float(v)
        return datetime.fromtimestamp(x / 1000 if x > 1e11 else x, tz=timezone.utc)
    except Exception:
        try:
            d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except Exception:
            return None


def _max_dd(rs):
    eq = peak = dd = 0.0
    for r in rs:
        eq += r
        peak = max(peak, eq)
        dd = min(dd, eq - peak)
    return -dd


def _mean_sd(xs):
    n = len(xs)
    if n < 2:
        return (xs[0] if xs else 0.0), 0.0
    m = sum(xs) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


# ------------------------------------------------------------------ K1 live-readiness scorecard (never enables money)
def readiness(strategy_id, fwd=None):
    fwd = forward_stats() if fwd is None else fwd
    meta = g1_meta().get(strategy_id) or {}
    integ = {r["strategy_id"]: r for r in integrity().get("strategies", [])}.get(strategy_id) or {}
    f = fwd.get(strategy_id) or {"rs": [], "trades": 0, "days": 0}
    n, rs = f["trades"], f["rs"]
    m, sd = _mean_sd(rs)
    bt_exp = meta.get("lockbox_expectancy_r")
    bt_dd, bt_n = meta.get("lockbox_max_dd_r"), meta.get("lockbox_trades") or 0
    exp_dd = (bt_dd or 0) * math.sqrt(n / bt_n) if bt_n and n else None
    se = sd / math.sqrt(n) if n >= 2 else None
    pbo = (integrity().get("library_pbo") or {}).get("pbo")
    checks = [
        {"id": "forward_days", "label": "Forward test at least 90 days", "value": f["days"], "pass": f["days"] >= 90},
        {"id": "trades", "label": "At least 50 forward paper trades", "value": n, "pass": n >= 50},
        {"id": "drawdown", "label": "Forward drawdown not worse than 1.5x the backtest's (scaled by trades)", "value": round(_max_dd(rs), 3),
         "limit": round(1.5 * exp_dd, 3) if exp_dd else None, "pass": bool(exp_dd and n >= 10 and _max_dd(rs) <= 1.5 * exp_dd)},
        {"id": "tracking", "label": "Paper vs backtest expectancy within 2 standard errors", "value": round(m, 4) if n else None,
         "backtest": bt_exp, "pass": bool(se and bt_exp is not None and abs(m - bt_exp) <= 2 * se)},
        {"id": "dsr", "label": "Deflated Sharpe probability at least 0.95", "value": integ.get("dsr"), "pass": bool((integ.get("dsr") or 0) >= 0.95)},
        {"id": "pbo", "label": "Probability of backtest overfitting at most 0.20", "value": pbo, "pass": bool(pbo is not None and pbo <= 0.20)},
        {"id": "verdict", "label": "Official verdict PASS", "value": meta.get("verdict"), "pass": meta.get("verdict") == "PASS"},
    ]
    ok = all(c["pass"] for c in checks)
    return {"strategy_id": strategy_id, "name": meta.get("name"), "status": "READY" if ok else "NOT READY", "checks": checks,
            "reasons": [c["label"] for c in checks if not c["pass"]],
            "note": "A checklist only. READY never enables real money; SINDHU is paper only."}


def savt_readiness():
    ft = forward_test()
    days = ft.get("days_running") or 0
    checks = [{"id": "forward_days", "label": "Forward test at least 90 days", "value": days, "pass": days >= 90},
              {"id": "decision_date", "label": "Decision date reached (2027-02-15)", "value": ft.get("days_remaining"),
               "pass": (ft.get("days_remaining") or 1) <= 0},
              {"id": "beats_btc", "label": "Better than BTC buy-and-hold with a smaller drawdown", "value": ft.get("excess_return_pct"),
               "pass": bool((ft.get("excess_return_pct") or 0) > 0 and abs(ft.get("max_dd_pct") or 0) < abs(ft.get("btc_max_dd_pct") or 0))}]
    return {"strategy_id": "S-A-vt", "name": "S-A-vt (BTC+ETH vol-targeted trend)", "status": "READY" if all(c["pass"] for c in checks) else "NOT READY",
            "checks": checks, "reasons": [c["label"] for c in checks if not c["pass"]],
            "note": "Forward test runs until 2027-02-15. A checklist only; it never enables real money."}


def readiness_all():
    fwd = forward_stats()
    items = [savt_readiness()] + [readiness(sid, fwd) for sid in sorted(g1_meta())]
    return {"items": items, "ready": sum(i["status"] == "READY" for i in items), "total": len(items),
            "note": "READY is a checklist result only. Nothing here can switch on real money."}


# ------------------------------------------------------------------ K2 decay monitor (CUSUM)
def cusum(rs, mu0, k=CUSUM_K, h=CUSUM_H):
    """Lower one-sided CUSUM on R multiples: S_t = max(0, S_{t-1} + (mu0 - r_t) - k). Alarm when S_t > h."""
    s = peak = 0.0
    alarm_at = None
    for i, r in enumerate(rs):
        s = max(0.0, s + (mu0 - r) - k)
        peak = max(peak, s)
        if s > h and alarm_at is None:
            alarm_at = i
    return {"s": s, "peak": peak, "alarm": alarm_at is not None, "alarm_at_trade": alarm_at}


def lab_strategies():
    try:
        return {r["strategy_id"] for r in _rows("SELECT DISTINCT strategy_id FROM lab_wallet_members")}
    except Exception:
        return set()


def main_strategies():
    """Strategy ids MAIN currently trades (read-only peek at its journal-free state: positions table)."""
    try:
        return {r["strategy_id"] for r in _rows("SELECT DISTINCT strategy_id FROM wallet_positions WHERE strategy_id IS NOT NULL")}
    except Exception:
        return set()


def decay_report(fwd=None):
    fwd = forward_stats() if fwd is None else fwd
    meta = g1_meta()
    out = []
    for sid, f in sorted(fwd.items()):
        mu0 = (meta.get(sid) or {}).get("lockbox_expectancy_r")
        if mu0 is None or f["trades"] < CUSUM_MIN_TRADES:
            continue
        c = cusum(f["rs"], float(mu0))
        out.append({"strategy_id": sid, "name": (meta.get(sid) or {}).get("name"), "trades": f["trades"], "backtest_expectancy_r": mu0,
                    "live_expectancy_r": round(sum(f["rs"]) / f["trades"], 4), **c})
    return out


def lab_paused_strategies():
    return state_get("lab_paused_strategies", {}) or {}


def decay_check(now=None, send=None):
    now = now or now_utc()
    rep = decay_report()
    lab, main = lab_strategies(), main_strategies()
    paused = lab_paused_strategies()
    acted = []
    for d in rep:
        if not d["alarm"]:
            continue
        sid = d["strategy_id"]
        if sid in lab and flag("k2_lab_autopause") and sid not in paused:
            paused[sid] = {"at": now.isoformat(), "why": f"CUSUM decay alarm (peak S={d['peak']:.1f} > {CUSUM_H})", "trades": d["trades"]}
            acted.append(sid)
            _alert_once("decay:lab:" + sid, plain_alert(
                f"LAB strategy {d['name'] or sid} is doing clearly worse than its backtest ({d['live_expectancy_r']:+.2f} R vs {d['backtest_expectancy_r']:+.2f} R per trade).",
                "New LAB paper entries for this strategy are paused (decay monitor). Open LAB positions close normally.",
                "Nahi. Resume ke liye app > Lab ya Telegram par owner control use karein."), now, send, hours=24 * 30)
        if sid in main:
            _alert_once("decay:main:" + sid, plain_alert(
                f"MAIN uses strategy {d['name'] or sid}, and its paper results are clearly worse than the backtest.",
                "MAIN is NOT changed (shadow mode: alert only). MAIN keeps its own gates.", "Nahi, sirf jaankari."), now, send, hours=24)
    if acted:
        state_set("lab_paused_strategies", paused, now)
    state_set("decay_last", {"at": now.isoformat(), "alarms": [d["strategy_id"] for d in rep if d["alarm"]], "paused_now": acted}, now)
    return {"report": rep, "paused_now": acted}


def resume_lab_strategy(strategy_id, now=None):
    paused = lab_paused_strategies()
    if strategy_id in paused:
        paused.pop(strategy_id)
        state_set("lab_paused_strategies", paused, now)
        return True
    return False


# ------------------------------------------------------------------ K3 circuit breakers (LAB active, MAIN shadow) + K5 gate, used by LAB
def _wallet_peak(wallet_id, equity):
    try:
        r = _rows("SELECT MAX(equity) AS m FROM lab_equity_snapshots WHERE wallet_id = ?", (wallet_id,))
        m = float(r[0]["m"]) if r and r[0]["m"] is not None else 0.0
    except Exception:
        m = 0.0
    return max(m, equity, 100.0 if equity > 0 else 0.0)


def lab_breaker_state(wallet_id, now=None):
    from paper_trading import lab_buckets as LB
    now = now or now_utc()
    n = LB.wallet_numbers(wallet_id)
    eq = float(n["equity"])
    day = now.strftime("%Y-%m-%d")
    key = f"dayeq:{wallet_id}"
    d = state_get(key) or {}
    if d.get("day") != day:
        d = {"day": day, "equity": eq}
        state_set(key, d, now)
    day_loss = (eq / d["equity"] - 1) * 100 if d.get("equity") else 0.0
    peak = _wallet_peak(wallet_id, eq)
    dd = (eq / peak - 1) * 100 if peak else 0.0
    mult = 1.0 if dd > -BREAKER["dd_half_pct"] else (0.5 if dd > -BREAKER["dd_quarter_pct"] else 0.25)
    limit = float(prefs().get("lab_daily_loss_pct") or BREAKER["daily_loss_pct"])
    return {"wallet_id": wallet_id, "equity": eq, "day_start_equity": d.get("equity"), "day_change_pct": round(day_loss, 3), "peak": peak,
            "drawdown_pct": round(dd, 3), "size_multiplier": mult, "daily_stop": day_loss <= -limit, "daily_loss_limit_pct": limit}


def lab_gate(wallet_id, strategy_id, side="long", now=None):
    """(allowed, size_multiplier, reason) for a NEW LAB paper entry. Fail-open: any error -> (True, 1.0, 'gate error')."""
    try:
        if flag("lab_emergency_stop"):
            return False, 0.0, "emergency stop is on"
        if flag("k2_lab_autopause") and strategy_id in lab_paused_strategies():
            return False, 0.0, "strategy paused by the decay monitor"
        if flag("k5_lab_regime_gate") and side == "long":
            rg = regime(now)
            if rg.get("state") in ("trend_down", "high_vol"):
                return False, 0.0, f"regime gate: {rg.get('state')}"
        if flag("k3_lab_breakers"):
            b = lab_breaker_state(wallet_id, now)
            if b["daily_stop"]:
                return False, 0.0, f"daily loss limit ({b['day_change_pct']:.1f} %)"
            return True, b["size_multiplier"], f"drawdown {b['drawdown_pct']:.1f} % -> size x{b['size_multiplier']}"
        return True, 1.0, "ok"
    except Exception as e:
        return True, 1.0, f"gate error {type(e).__name__}"


def main_shadow(now=None, send=None):
    """K3 for MAIN in SHADOW mode: compute the same breaker numbers from MAIN's own state rows and alert. Never writes MAIN."""
    now = now or now_utc()
    try:
        kv = {r["k"]: r["v"] for r in _rows("SELECT k, v FROM wallet_state WHERE k IN ('MAIN_WALLET:cash', 'MAIN_WALLET:day_start_equity', "
                                             "'MAIN_WALLET:start_balance', 'MAIN_WALLET:epoch')")}
        cash = float(kv.get("MAIN_WALLET:cash") or 0)
        opn = _rows("SELECT COUNT(*) AS n FROM wallet_positions WHERE status = 'open'")[0]["n"]
        start = float(kv.get("MAIN_WALLET:start_balance") or 100)
        day0 = float(kv.get("MAIN_WALLET:day_start_equity") or cash or 1)
    except Exception as e:
        return {"error": type(e).__name__}
    eq = cash                                     # open positions are valued by MAIN itself; with 0 open, equity = cash
    dd = (eq / start - 1) * 100 if start else 0.0
    day = (eq / day0 - 1) * 100 if day0 else 0.0
    would = []
    if day <= -BREAKER["daily_loss_pct"]:
        would.append("daily loss stop")
    if dd <= -BREAKER["dd_half_pct"]:
        would.append("size x0.5" if dd > -BREAKER["dd_quarter_pct"] else "size x0.25")
    out = {"mode": "SHADOW (alert only, MAIN unchanged)", "equity": eq, "open_positions": int(opn or 0), "drawdown_pct": round(dd, 3),
           "day_change_pct": round(day, 3), "would_do": would, "epoch": kv.get("MAIN_WALLET:epoch")}
    if would:
        _alert_once("main_shadow:" + ",".join(would), plain_alert(f"MAIN paper wallet: {', '.join(would)} would trigger (DD {dd:.1f} %, today {day:.1f} %).",
                                                                  "Shadow mode: nothing is changed in MAIN.", "Nahi, sirf jaankari."), now, send)
    state_set("main_shadow_last", {**out, "at": now.isoformat()}, now)
    return out


# ------------------------------------------------------------------ K5 regime detector (BTC daily, rule-based)
def classify_regime(closes):
    """closes: list of daily closes (oldest first). -> dict(state, ...). States: trend_up, trend_down, range, high_vol."""
    if len(closes) < 210:
        return {"state": "unknown", "reason": "not enough daily data"}
    c = closes
    sma200 = sum(c[-200:]) / 200
    sma50 = sum(c[-50:]) / 50
    sma50_prev = sum(c[-55:-5]) / 50
    rets = [c[i] / c[i - 1] - 1 for i in range(len(c) - 30, len(c))]
    m = sum(rets) / len(rets)
    vol = math.sqrt(sum((r - m) ** 2 for r in rets) / (len(rets) - 1)) * math.sqrt(365)
    rets_y = [c[i] / c[i - 1] - 1 for i in range(max(1, len(c) - 365), len(c))]
    my = sum(rets_y) / len(rets_y)
    vol_y = math.sqrt(sum((r - my) ** 2 for r in rets_y) / (len(rets_y) - 1)) * math.sqrt(365)
    if vol > max(0.80, 1.5 * vol_y):
        st = "high_vol"
    elif c[-1] > sma200 and sma50 > sma50_prev:
        st = "trend_up"
    elif c[-1] < sma200 and sma50 < sma50_prev:
        st = "trend_down"
    else:
        st = "range"
    return {"state": st, "close": c[-1], "sma200": round(sma200, 2), "sma50_slope_pct": round((sma50 / sma50_prev - 1) * 100, 3),
            "vol30_ann": round(vol, 4), "vol365_ann": round(vol_y, 4)}


REGIME_TEXT = {"trend_up": ("Uptrend", "Upar ka trend"), "trend_down": ("Downtrend", "Neeche ka trend"), "range": ("Sideways", "Side mein"),
               "high_vol": ("Stormy (high volatility)", "Toofani (zyada utaar-chadhaav)"), "unknown": ("Unknown", "Pata nahi")}


def regime(now=None, fetch=None):
    now = now or now_utc()
    hit = _mem.get(("regime",))
    if hit and (now - hit[0]).total_seconds() < 3600:
        return hit[1]
    try:
        if fetch is None:
            from data_engine import binance_public
            fetch = binance_public.get_klines
        rows = fetch("BTCUSDT", "1d", limit=420) or []
        end_ms = int(now.timestamp() * 1000)
        closes = [float(r[4]) for r in rows if int(r[6]) < end_ms]
        out = classify_regime(closes)
    except Exception as e:
        out = {"state": "unknown", "reason": f"data error {type(e).__name__}"}
    en, hi = REGIME_TEXT.get(out["state"], REGIME_TEXT["unknown"])
    out.update({"label_en": en, "label_hi": hi, "at": now.isoformat(), "lab_gate_flag": flag("k5_lab_regime_gate"),
                "note": "From BTC daily closes (200-day average, 50-day slope, 30-day volatility). Information only; MAIN keeps its own gate."})
    _mem[("regime",)] = (now, out)
    return out


# ------------------------------------------------------------------ K4 portfolio risk (shadow report)
def _hrp(cov, corr, names):
    """Hierarchical risk parity (Lopez de Prado 2016) with single-linkage ordering; numpy only."""
    import numpy as np
    n = len(names)
    dist = np.sqrt(np.clip((1 - corr) / 2, 0, 1))
    clusters = {i: [i] for i in range(n)}
    order_link = []
    d = {(i, j): dist[i, j] for i in range(n) for j in range(i + 1, n)}
    while len(clusters) > 1:
        (a, b) = min(((x, y) for x in clusters for y in clusters if x < y),
                     key=lambda p: min(d.get((min(i, j), max(i, j)), 0) for i in clusters[p[0]] for j in clusters[p[1]]))
        clusters[a] = clusters[a] + clusters.pop(b)
        order_link.append(a)
    order = list(clusters.values())[0]
    w = np.ones(n)
    stack = [order]
    while stack:
        part = stack.pop()
        if len(part) < 2:
            continue
        h = len(part) // 2
        l, r = part[:h], part[h:]

        def cvar(ix):
            sub = cov[np.ix_(ix, ix)]
            iv = 1 / np.clip(np.diag(sub), 1e-18, None)
            iv = iv / iv.sum()
            return float(iv @ sub @ iv)
        vl, vr = cvar(l), cvar(r)
        alpha = 1 - vl / (vl + vr) if (vl + vr) > 0 else 0.5
        w[l] *= alpha
        w[r] *= 1 - alpha
        stack += [l, r]
    return w / w.sum()


def portfolio_report():
    import numpy as np
    m = _daily_matrix()
    meta = g1_meta()
    if m is None or m.empty:
        return {"available": False}
    m = m.loc[:, m.std() > 0]
    names = list(m.columns)
    cov = m.cov().to_numpy()
    corr = np.nan_to_num(m.corr().to_numpy())
    iv = 1 / np.clip(m.std().to_numpy(), 1e-12, None)
    iv = iv / iv.sum()
    hrp = _hrp(cov, corr, names)
    pairs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if corr[i, j] >= 0.8:
                pairs.append({"a": names[i], "b": names[j], "corr": round(float(corr[i, j]), 3)})
    pairs.sort(key=lambda p: -p["corr"])
    warn = [f"{len(pairs)} strategy pairs move together (correlation >= 0.8): spreading money over them is not real diversification."] if pairs else []
    big = [names[i] for i in range(len(names)) if hrp[i] > 0.25]
    if big:
        warn.append(f"HRP would put more than 25 % in: {', '.join(big)}")
    avg_corr = float((corr.sum() - len(names)) / (len(names) * (len(names) - 1))) if len(names) > 1 else 0.0
    rows = sorted([{"strategy_id": s, "name": (meta.get(s) or {}).get("name"), "inverse_vol_weight": round(float(iv[i]), 4),
                    "hrp_weight": round(float(hrp[i]), 4)} for i, s in enumerate(names)], key=lambda r: -r["hrp_weight"])
    return {"available": True, "mode": "SHADOW: suggested weights only, nothing is allocated", "source": "backtest daily returns (R4 costs), "
            + f"{m.index[0].date()} .. {m.index[-1].date()}", "n": len(names), "average_correlation": round(avg_corr, 3),
            "high_correlation_pairs": pairs[:20], "weights": rows, "warnings": warn,
            "note": "All of these strategies lost money after costs; weights do not make a losing set profitable."}


# ------------------------------------------------------------------ K6 market data signals (research only, no trading use)
KRAKEN_TICKERS = "https://futures.kraken.com/derivatives/api/v3/tickers"
LLAMA_STABLES = "https://stablecoins.llama.fi/stablecoincharts/all"


def _get_json(url, timeout=20):
    import requests
    r = requests.get(url, timeout=timeout, headers={"User-Agent": "sindhu-research"})
    r.raise_for_status()
    return r.json()


def _q_check(metric, value, prev):
    if value is None or not isinstance(value, (int, float)) or not math.isfinite(value):
        return "missing"
    rng = {"funding_rate": (-0.05, 0.05), "open_interest": (0, 1e12), "stablecoin_supply_usd": (1e10, 1e13)}.get(metric, (-1e18, 1e18))
    if not rng[0] <= value <= rng[1]:
        return "out_of_range"
    if prev and metric != "funding_rate" and prev > 0 and abs(value / prev - 1) > 0.5:
        return "jump_vs_previous"
    return "ok"


def fetch_market_signals(now=None, get=None):
    """Daily: funding rate + open interest for BTC / ETH perpetuals (Kraken Futures public tickers) and total stablecoin supply (DefiLlama).
    Stored in research_market_signals with a quality label. Research only: nothing here feeds a trading decision."""
    now = now or now_utc()
    get = get or _get_json
    day = now.strftime("%Y-%m-%d")
    got = []
    try:
        t = get(KRAKEN_TICKERS)
        for tk in t.get("tickers", []):
            sym = {"PF_XBTUSD": "BTC", "PF_ETHUSD": "ETH"}.get(tk.get("symbol"))
            if sym:
                # relativeFundingRate is the fraction per period; Kraken's plain fundingRate is an absolute USD amount
                # (found live 2026-11-20: BTC 0.9976 was flagged out_of_range by the quality check)
                got.append(("kraken_futures", "funding_rate", sym, _f(tk.get("relativeFundingRate"))))
                got.append(("kraken_futures", "open_interest", sym, _f(tk.get("openInterest"))))
    except Exception as e:
        got.append(("kraken_futures", "fetch_error", type(e).__name__, None))
    try:
        s = get(LLAMA_STABLES)
        last = s[-1] if isinstance(s, list) and s else {}
        v = ((last.get("totalCirculatingUSD") or {}).get("peggedUSD")) if isinstance(last, dict) else None
        got.append(("defillama", "stablecoin_supply_usd", "ALL", _f(v)))
    except Exception as e:
        got.append(("defillama", "fetch_error", type(e).__name__, None))
    ensure()
    out = []
    with _conn() as c:
        for src, metric, sym, val in got:
            prev = c.execute("SELECT value FROM research_market_signals WHERE source = ? AND metric = ? AND symbol = ? AND day < ? ORDER BY day DESC LIMIT 1",
                             (src, metric, sym, day)).fetchone()
            q = "fetch_error" if metric == "fetch_error" else _q_check(metric, val, prev[0] if prev else None)
            c.execute("DELETE FROM research_market_signals WHERE day = ? AND source = ? AND metric = ? AND symbol = ?", (day, src, metric, sym))
            c.execute("INSERT INTO research_market_signals (day, source, metric, symbol, value, quality, fetched_at) VALUES (?,?,?,?,?,?,?)",
                      (day, src, metric, sym, val, q, now.isoformat()))
            out.append({"source": src, "metric": metric, "symbol": sym, "value": val, "quality": q})
    return out


def _f(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except Exception:
        return None


def market_signals(days=30):
    ensure()
    rows = _rows("SELECT day, source, metric, symbol, value, quality FROM research_market_signals ORDER BY day DESC LIMIT ?", (days * 8,))
    return {"items": rows, "note": "Research data only (no trading use without a new pre-registration).",
            "sources": {"kraken_futures": KRAKEN_TICKERS, "defillama": LLAMA_STABLES}}


# ------------------------------------------------------------------ K7 data-quality monitor
def data_quality(now=None, fetch=None):
    """Hourly BTC / ETH 1h bars from the public feed: missing bars (last 48 h), stale feed (> 2 h), outliers (|move| > 15 % in 1 h or
    high < low). Returns {ok, problems:[...], checked}."""
    now = now or now_utc()
    if fetch is None:
        from data_engine import binance_public
        fetch = binance_public.get_klines
    problems = []
    end_ms = int(now.timestamp() * 1000)
    for sym in ("BTCUSDT", "ETHUSDT"):
        try:
            rows = [r for r in (fetch(sym, "1h", limit=49) or []) if int(r[6]) < end_ms]
        except Exception as e:
            problems.append({"symbol": sym, "kind": "feed_error", "text": f"{sym[:-4]} price feed did not answer ({type(e).__name__})"})
            continue
        if not rows:
            problems.append({"symbol": sym, "kind": "empty", "text": f"{sym[:-4]}: no hourly bars came back"})
            continue
        opens = [int(r[0]) for r in rows]
        gaps = sum(1 for a, b in zip(opens, opens[1:]) if b - a > 3_600_000)
        if gaps:
            problems.append({"symbol": sym, "kind": "missing", "text": f"{sym[:-4]}: {gaps} missing hourly bar(s) in the last 2 days"})
        age_h = (end_ms - int(rows[-1][6])) / 3_600_000
        if age_h > 2:
            problems.append({"symbol": sym, "kind": "stale", "text": f"{sym[:-4]}: newest hourly bar is {age_h:.1f} h old"})
        for r in rows:
            o, h, lo, c = (float(r[i]) for i in (1, 2, 3, 4))
            if h < lo or (o > 0 and abs(c / o - 1) > 0.15):
                problems.append({"symbol": sym, "kind": "outlier", "text": f"{sym[:-4]}: an hourly bar looks wrong (open {o}, close {c}, high {h}, low {lo})"})
                break
    return {"ok": not problems, "problems": problems, "checked": now.isoformat()}


def data_quality_check(now=None, send=None, fetch=None):
    now = now or now_utc()
    st = state_get("dq_state", {"fails": 0}) or {"fails": 0}
    res = data_quality(now, fetch)
    if res["ok"]:
        if st.get("fails"):
            _send(plain_alert("Price data is healthy again.", f"Recovered after {st['fails']} hourly retry(s).", "Nahi."), send)
        st = {"fails": 0, "last_ok": now.isoformat()}
    else:
        st["fails"] = int(st.get("fails", 0)) + 1
        txt = "; ".join(p["text"] for p in res["problems"])
        _alert_once("dq:" + ",".join(sorted({p["kind"] for p in res["problems"]})), plain_alert(
            f"Price data problem: {txt}.",
            f"Auto-retry every hour (attempt {st['fails']}). MAIN's own feed guards keep working; nothing is traded on bad data.",
            "Abhi nahi. Agar 6 ghante tak theek na ho to Render logs dekhein."), now, send, hours=6)
    st["last"] = res
    state_set("dq_state", st, now)
    return {**res, "retry_attempts": st.get("fails", 0)}


# ------------------------------------------------------------------ K8 forward-test dashboard (S-A-vt, read-only)
def forward_test(key="SAVT:1000", now=None):
    now = now or now_utc()
    try:
        rows = _rows("SELECT day, payload FROM p13_shadow WHERE key = ? ORDER BY day ASC", (key,))
    except Exception:
        rows = []
    pts, trades = [], 0
    for r in rows:
        try:
            p = json.loads(r["payload"])
        except Exception:
            continue
        pts.append({"day": r["day"], "equity": float(p.get("equity") or 0), "btc": float((p.get("prices") or {}).get("BTC") or 0),
                    "target": p.get("target"), "start_cap": float(p.get("start_cap") or 0)})
        trades += len(p.get("trades") or [])
    days_left = (DECISION_DATE - now.date()).days
    out = {"strategy": "S-A-vt", "decision_date": DECISION_DATE.isoformat(), "days_remaining": days_left, "records": len(pts), "trades": trades,
           "paper_only": True, "note": "The forward test is read-only here. Nothing in the app can change it."}
    if not pts:
        return {**out, "days_running": 0, "points": []}
    start = pts[0]
    cap = start["start_cap"] or pts[0]["equity"] or 1
    b0 = start["btc"] or 1
    eq_peak = btc_peak = 0
    dd = bdd = 0.0
    series = []
    for p in pts:
        bh = cap * (p["btc"] / b0) if p["btc"] else cap
        eq_peak, btc_peak = max(eq_peak, p["equity"]), max(btc_peak, bh)
        dd = min(dd, p["equity"] / eq_peak - 1 if eq_peak else 0)
        bdd = min(bdd, bh / btc_peak - 1 if btc_peak else 0)
        series.append({"day": p["day"], "equity": round(p["equity"], 4), "btc_buy_hold": round(bh, 4)})
    last = series[-1]
    ret = (last["equity"] / cap - 1) * 100
    bret = (last["btc_buy_hold"] / cap - 1) * 100
    return {**out, "start_day": start["day"], "days_running": (now.date() - date.fromisoformat(start["day"])).days, "start_capital": cap,
            "equity": last["equity"], "return_pct": round(ret, 3), "btc_return_pct": round(bret, 3), "excess_return_pct": round(ret - bret, 3),
            "max_dd_pct": round(dd * 100, 3), "btc_max_dd_pct": round(bdd * 100, 3), "current_target": pts[-1]["target"],
            "state": "in cash" if not any((pts[-1]["target"] or {}).values()) else "invested", "points": series[-400:]}


# ------------------------------------------------------------------ K9 strategy health card + K10 backtest explorer (read-only)
def health_cards():
    integ = {r["strategy_id"]: r for r in integrity().get("strategies", [])}
    fwd = forward_stats()
    out = []
    for sid, m in sorted(g1_meta().items(), key=lambda kv: (kv[1].get("name") or "")):
        i = integ.get(sid, {})
        out.append({"strategy_id": sid, "name": m.get("name"), "tf": m.get("tf"), "verdict": m.get("verdict"), "why": m.get("why"),
                    "trades": m.get("lockbox_trades"), "dsr": i.get("dsr"), "fee_drag_share": i.get("fee_drag_share"),
                    "overfit_suspect": i.get("overfit_suspect"), "forward_trades": (fwd.get(sid) or {}).get("trades", 0)})
    for sid, v in (prereg().get("results") or {}).items():
        out.append({"strategy_id": sid, "name": "S43 relative-strength rotation" if sid == "GP-S43" else "S44 dip-in-uptrend", "tf": "1d",
                    "verdict": v.get("verdict"), "why": "; ".join(c["name"] for c in v.get("criteria", []) if not c.get("pass")) or "all criteria met",
                    "trades": (v.get("metrics") or {}).get("trades"), "dsr": (v.get("dsr_amended") or {}).get("dsr"),
                    "fee_drag_share": None, "overfit_suspect": None, "forward_trades": 0, "preregistered": True})
    return {"items": out, "library_pbo": (integrity().get("library_pbo") or {}).get("pbo"), "n_trials": integrity().get("n_trials")}


def health_card(strategy_id):
    from research.grand import ledger_rows
    items = {c["strategy_id"]: c for c in health_cards()["items"]}
    if strategy_id not in items:
        raise KeyError(strategy_id)
    card = dict(items[strategy_id])
    integ = {r["strategy_id"]: r for r in integrity().get("strategies", [])}.get(strategy_id)
    card["integrity"] = integ
    pre = (prereg().get("results") or {}).get(strategy_id)
    if pre:
        card["preregistered_result"] = {"criteria": pre["criteria"], "metrics": pre["metrics"], "btc": pre["btc"], "pbo": pre["pbo"]}
    try:
        card["ledger_ids"] = [ledger_rows._rid(it) for it in ledger_rows.rows() if it["strategy_id"] == strategy_id]
    except Exception:
        card["ledger_ids"] = []
    card["readiness"] = readiness(strategy_id) if strategy_id in g1_meta() else None
    return card


def explorer(strategy_id):
    meta = g1_meta().get(strategy_id)
    pre = (prereg().get("results") or {}).get(strategy_id)
    if not meta and not pre:
        raise KeyError(strategy_id)
    out = {"strategy_id": strategy_id, "read_only": True}
    if meta:
        f = glob.glob(os.path.join(FROZEN_DIR, f"g1_{strategy_id}_*.json"))
        try:
            out["frozen_settings"] = json.load(open(f[0], encoding="utf-8")) if f else None
        except Exception:
            out["frozen_settings"] = None
        m = _daily_matrix()
        if m is not None and strategy_id in m.columns:
            eq = (1 + m[strategy_id]).cumprod()
            out["equity_curve"] = [{"day": str(d.date()), "equity": round(float(v), 5)} for d, v in eq.items()]
        integ = {r["strategy_id"]: r for r in integrity().get("strategies", [])}.get(strategy_id) or {}
        out["folds"] = integ.get("wf_folds")
        out["summary"] = meta
        tr = _load("grand_trades_sample.json") or {}
        out["trades"] = tr.get(strategy_id, [])
    else:
        out["frozen_settings"] = pre.get("config")
        out["folds"] = next((c.get("folds") for c in pre["criteria"] if c["id"] == 5), None)
        out["summary"] = pre.get("metrics")
        try:
            import pandas as pd
            d = pd.read_csv(os.path.join(RES, f"grand_{strategy_id}_daily.csv.gz"), index_col=0, parse_dates=True)
            eq = (1 + d["ret"]).cumprod()
            out["equity_curve"] = [{"day": str(k.date()), "equity": round(float(v), 5)} for k, v in eq.iloc[::7].items()]
        except Exception:
            out["equity_curve"] = []
        out["trades"] = []
    return out


# ------------------------------------------------------------------ K11 backup status + monthly restore drill
def backup_status():
    from paper_trading import m1_backup
    lb = None
    try:
        lb = m1_backup.last_backup()
        if lb:
            r = _rows("SELECT LENGTH(blob) AS n FROM m1_backups WHERE id = ?", (lb["id"],))
            lb["size_bytes"] = int(int(r[0]["n"]) * 3 / 4) if r and r[0]["n"] else None
    except Exception:
        pass
    return {"last_backup": lb, "last_drill": state_get("restore_drill_last"), "schedule": "backup weekly (Sunday after 01:00 UTC); restore drill monthly (day 1 after 02:00 UTC)",
            "drill_method": "decompress the latest backup, verify every SHA-256, load each table into a scratch in-memory database and compare row counts; live tables are never touched"}


def restore_drill(now=None, send=None):
    from paper_trading import m1_backup
    now = now or now_utc()
    blob = m1_backup.load_blob()
    if blob is None:
        res = {"ok": False, "tables": 0, "problems": ["no backup to restore"]}
    else:
        res = m1_backup.restore_check(blob)
    rec = {**res, "at": now.isoformat(), "backup": (m1_backup.last_backup() or {}).get("id")}
    state_set("restore_drill_last", rec, now)
    _send(plain_alert(f"Monthly restore drill: {'OK' if res['ok'] else 'PROBLEM'} ({res['tables']} tables checked"
                      + (f"; {'; '.join(res['problems'][:3])}" if res["problems"] else "") + ").",
                      "The backup was loaded into a scratch database and counted; live data was not touched.",
                      "Nahi." if res["ok"] else "Haan: docs/OWNER_TODO.md mein backup wala hissa dekhein."), send)
    return rec


def _ggm_tick(now, send=None):
    from paper_trading import ggm_jobs
    return ggm_jobs.tick(now, send)


# ------------------------------------------------------------------ heartbeat hook (called from m1_watch.tick, fail-soft per job)
def tick(now=None, send=None):
    now = now or now_utc()
    done = {}
    jobs = [("main_shadow", lambda: main_shadow(now, send)), ("decay", lambda: decay_check(now, send))]
    if flag("k7_data_quality"):
        jobs.append(("data_quality", lambda: data_quality_check(now, send)))
    if flag("k6_market_signals") and now.hour >= 1 and state_get("signals_day") != now.strftime("%Y-%m-%d"):
        jobs.append(("signals", lambda: (fetch_market_signals(now), state_set("signals_day", now.strftime("%Y-%m-%d"), now))))
    if flag("k11_restore_drill") and now.day == 1 and now.hour >= 2 and state_get("drill_month") != now.strftime("%Y-%m"):
        jobs.append(("drill", lambda: (restore_drill(now, send), state_set("drill_month", now.strftime("%Y-%m"), now))))
    jobs.append(("ggm", lambda: _ggm_tick(now, send)))                 # GGM: S-A-vt alert, execution quality, catch-up monitor, monthly scoreboard
    if not in_quiet_hours(now):
        q = state_get("quiet_queue", []) or []
        if q:
            msg = "SINDHU: quiet hours khatam. Is dauraan ki alerts:" + "".join("\n\n" + x["text"] for x in q[-5:])
            jobs.append(("quiet_flush", lambda: (_send(msg, send), state_set("quiet_queue", [], now))))
    for name, fn in jobs:
        try:
            fn()
            done[name] = "ok"
        except Exception as e:
            done[name] = type(e).__name__
    try:
        state_set("tick_last", {"at": now.isoformat(), "jobs": done}, now)
    except Exception:
        pass
    return done


# ------------------------------------------------------------------ U1 / U2 / U16 helpers for the app
def traffic_lights(now=None):
    """U2: one light per subsystem: green / amber / red + plain text."""
    now = now or now_utc()
    out = []

    def add(key, label, color, text):
        out.append({"key": key, "label": label, "color": color, "text": text})
    try:
        from paper_trading import m1_watch
        hb = m1_watch.kv_get("last_heartbeat") or {}
        at = _ts(hb.get("at")) if isinstance(hb, dict) else None
        age = (now - at).total_seconds() / 60 if at else None
        add("heartbeat", "Server heartbeat", "green" if age is not None and age < 20 else ("amber" if age is not None and age < 60 else "red"),
            f"last beat {age:.0f} min ago" if age is not None else "no heartbeat recorded")
        lc = m1_watch.kv_get("last_check") or {}
        bad = [r for r in (lc.get("results") or []) if isinstance(r, dict) and not r.get("ok")]
        add("checks", "Health checks", "green" if not bad else "amber", "all checks OK" if not bad else f"{len(bad)} check(s) need a look")
    except Exception:
        add("heartbeat", "Server heartbeat", "amber", "unknown")
    dq = (state_get("dq_state") or {}).get("last") or {}
    add("data", "Price data", "green" if dq.get("ok", True) else "red", "healthy" if dq.get("ok", True) else "; ".join(p["text"] for p in dq.get("problems", []))[:200])
    bs = backup_status()
    lb = bs.get("last_backup") or {}
    bat = _ts(lb.get("created_at"))
    bage = (now - bat).days if bat else None
    add("backup", "Backup", "green" if bage is not None and bage <= 8 and lb.get("ok") else ("amber" if bage is not None else "red"),
        f"last backup {bage} day(s) ago" if bage is not None else "no backup yet")
    ft = forward_test(now=now)
    add("forward", "S-A-vt forward test", "green" if ft.get("records") else "amber", f"{ft.get('days_remaining')} days to the decision date")
    rg = regime(now)
    add("regime", "Market weather", {"trend_up": "green", "range": "amber", "trend_down": "amber", "high_vol": "red"}.get(rg.get("state"), "amber"),
        rg.get("label_en", "unknown"))
    em = flag("lab_emergency_stop")
    add("lab", "LAB research wallets", "red" if em else "green", "emergency stop ON" if em else "running (paper)")
    return out


def today_card(now=None):
    lights = traffic_lights(now)
    n = sum(1 for x in lights if x["color"] != "green")
    return {"all_good": n == 0, "to_check": n, "text_en": "All good" if n == 0 else f"{n} thing(s) to check",
            "text_hi": "Sab theek hai" if n == 0 else f"{n} cheez(ein) dekhni hain", "lights": lights}


def changes_since(since_iso, now=None):
    """U16 'Kya badla?': events since the given time (LAB trades, research closes, alerts, verdict files)."""
    now = now or now_utc()
    since = _ts(since_iso) or (now - timedelta(days=1))
    ev = []
    try:
        for r in _rows("SELECT wallet_id, strategy_id, symbol, pnl, closed_at FROM lab_trades WHERE closed_at > ? ORDER BY closed_at DESC LIMIT 50",
                       (since.isoformat(),)):
            ev.append({"at": r["closed_at"], "kind": "lab_trade", "text": f"{r['wallet_id']}: {r['symbol']} closed {float(r['pnl'] or 0):+.2f} USD (paper)"})
    except Exception:
        pass
    try:
        ms = int(since.timestamp() * 1000)
        n = _rows("SELECT COUNT(*) AS n FROM paper_positions WHERE status = 'closed' AND exit_time > ?", (ms,))[0]["n"]
        if n:
            ev.append({"at": now.isoformat(), "kind": "research", "text": f"{n} research paper position(s) closed"})
    except Exception:
        pass
    d = state_get("decay_last") or {}
    if d.get("paused_now") and (_ts(d.get("at")) or now) > since:
        ev.append({"at": d["at"], "kind": "decay", "text": f"Decay monitor paused {len(d['paused_now'])} LAB strategy(ies)"})
    dr = state_get("restore_drill_last") or {}
    if dr and (_ts(dr.get("at")) or since) > since:
        ev.append({"at": dr["at"], "kind": "backup", "text": f"Restore drill {'OK' if dr.get('ok') else 'problem'}"})
    ev.sort(key=lambda e: str(e["at"]), reverse=True)
    return {"since": since.isoformat(), "items": ev, "count": len(ev)}
