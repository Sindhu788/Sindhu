"""Grand plan Telegram commands (owner private chat only, same authorisation as every other command):
- U11 /panel: inline buttons Status, Report, Health, LAB pause / resume (LAB changes need a second "Yes" tap; MAIN is never touched).
- U13 /quiet 23 7 | /quiet off: quiet hours (PKT) for research alerts.
- K3 /lab_stop, /lab_go: LAB emergency stop on / off (no new LAB paper entries). MAIN is never touched.
- D5 /guest_code [hours], /guest_code_list, /guest_code_revoke G2, /guest_code_extend G2 [hours]: offline codes for the Android demo app.
- Web demo: /guest_new [hours], /guest_list, /guest_extend <username> <hours>, /guest_revoke <username>, /guest_revoke_all
  (website guests in the real DB, paper_trading/web_guests; the demo website checks them through the narrow bridge)."""
from datetime import datetime, timezone

import requests

PANEL = {"inline_keyboard": [
    [{"text": "Status", "callback_data": "g:status"}, {"text": "Report", "callback_data": "g:report"}, {"text": "Health", "callback_data": "g:health"}],
    [{"text": "LAB pause", "callback_data": "g:lab_pause"}, {"text": "LAB resume", "callback_data": "g:lab_resume"}],
]}


def _confirm(action):
    return {"inline_keyboard": [[{"text": f"Yes, {action.replace('_', ' ')}", "callback_data": f"g:{action}_yes"},
                                 {"text": "Cancel", "callback_data": "g:cancel"}]]}


def send(chat_id, text, markup=None, token=None):
    from paper_trading import telegram_commands as TC
    token = token or TC._bot_token()
    if not token:
        return False
    body = {"chat_id": chat_id, "text": text}
    if markup:
        body["reply_markup"] = markup
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json=body, timeout=15)
        return True
    except requests.RequestException:
        return False


def status_text():
    from paper_trading import grand_risk as G
    t = G.today_card()
    ft = G.forward_test()
    lines = [f"SINDHU (paper): {t['text_en']} / {t['text_hi']}"]
    lines += [f"{'OK ' if x['color'] == 'green' else '!! '}{x['label']}: {x['text']}" for x in t["lights"]]
    lines.append(f"S-A-vt: {ft.get('days_remaining')} days to 2027-02-15")
    return "\n".join(lines)


def report_text():
    from sindhu_web.api import mobile_grand
    return "\n".join(mobile_grand.summary_text("daily"))


def health_text():
    from paper_trading import grand_risk as G
    ms = G.state_get("main_shadow_last") or {}
    dq = (G.state_get("dq_state") or {}).get("last") or {}
    bs = G.backup_status().get("last_backup") or {}
    return (f"MAIN (read-only): equity {ms.get('equity', '?')} USD, DD {ms.get('drawdown_pct', '?')} %, open {ms.get('open_positions', '?')}\n"
            f"Price data: {'healthy' if dq.get('ok', True) else 'problem'}\n"
            f"Last backup: {bs.get('created_at', 'none')}\n"
            f"LAB emergency stop: {'ON' if G.flag('lab_emergency_stop') else 'off'}")


def _lab_all(paused):
    from paper_trading import lab_buckets as LB
    for wid, _n, _r in LB.WALLETS:
        LB.set_paused(wid, paused, actor="owner (Telegram)")
    return f"All 5 LAB wallets {'PAUSED' if paused else 'RESUMED'} (paper research only; MAIN unchanged)."


def handle_callback(data):
    """-> (text, markup or None). data has the 'g:' prefix."""
    a = data[2:]
    if a == "status":
        return status_text(), PANEL
    if a == "report":
        return report_text(), None
    if a == "health":
        return health_text(), PANEL
    if a in ("lab_pause", "lab_resume"):
        return f"Confirm: {a.replace('_', ' ')} for all 5 LAB research wallets?", _confirm(a)
    if a == "lab_pause_yes":
        return _lab_all(True), PANEL
    if a == "lab_resume_yes":
        return _lab_all(False), PANEL
    if a == "cancel":
        return "Cancelled. Nothing changed.", PANEL
    return "Unknown button.", None


def panel_reply(args=""):
    return ("__PANEL__", "SINDHU panel (paper only). Tap a button:")


def quiet_reply(args=""):
    from paper_trading import grand_risk as G
    a = (args or "").split()
    p = G.state_get("alert_prefs") or {}
    if a and a[0].lower() == "off":
        p.update({"quiet_from": None, "quiet_to": None})
        G.state_set("alert_prefs", p)
        return "Quiet hours OFF."
    try:
        f, t = int(a[0]), int(a[1])
        assert 0 <= f <= 23 and 0 <= t <= 23 and f != t
    except Exception:
        q = (p.get("quiet_from"), p.get("quiet_to"))
        return f"Usage: /quiet 23 7  (PKT hours)  or  /quiet off. Now: {'off' if None in q else f'{q[0]}:00-{q[1]}:00 PKT'}"
    p.update({"quiet_from": f, "quiet_to": t})
    G.state_set("alert_prefs", p)
    return f"Quiet hours set: {f}:00 to {t}:00 PKT. Research alerts wait and arrive together afterwards."


def lab_stop_reply(args=""):
    from paper_trading import grand_risk as G
    G.set_flag("lab_emergency_stop", True)
    return "LAB EMERGENCY STOP is ON: no new LAB paper entries. Open LAB positions close normally. MAIN unchanged. Undo: /lab_go"


def lab_go_reply(args=""):
    from paper_trading import grand_risk as G
    G.set_flag("lab_emergency_stop", False)
    return "LAB emergency stop OFF: LAB research wallets may open paper entries again."


def guest_new_reply(args=""):
    from paper_trading import demo_guests as D
    a = (args or "").split()
    try:
        hours = int(a[0]) if a else D.DEFAULT_HOURS
    except ValueError:
        return "Usage: /guest_code [hours 1-72]"
    try:
        slot, code, exp = D.issue(hours)
    except PermissionError as e:
        return f"Cannot: {e}. Free one with /guest_code_revoke G1 .. G5."
    return (f"Demo guest {slot}: {code}\nValid until {exp.strftime('%Y-%m-%d %H:%M')} UTC. Give it to the guest; they type it in the "
            "'SINDHU Intelligence' demo app. Demo shows synthetic sample data only. Note: an offline code cannot be revoked early.")


def guest_list_reply(args=""):
    from paper_trading import demo_guests as D
    return "Demo guest slots:\n" + "\n".join(f"{s}: {v}" for s, v in D.listing())


def guest_revoke_reply(args=""):
    from paper_trading import demo_guests as D
    s = (args or "").strip().upper()[:3]
    if s not in D.SLOTS:
        return "Usage: /guest_code_revoke G1 .. G5"
    ok = D.revoke(s)
    return (f"{s} marked revoked and freed. The offline code may still open the demo until it expires (it holds only synthetic data)."
            if ok else f"{s} was never issued.")


def guest_extend_reply(args=""):
    from paper_trading import demo_guests as D
    a = (args or "").split()
    if not a or a[0].upper() not in D.SLOTS:
        return "Usage: /guest_code_extend G2 [hours 1-72]"
    try:
        hours = int(a[1]) if len(a) > 1 else D.DEFAULT_HOURS
    except ValueError:
        return "Usage: /guest_code_extend G2 [hours 1-72]"
    slot, code, exp = D.issue(hours, slot=a[0].upper())
    return f"New code for {slot}: {code}\nValid until {exp.strftime('%Y-%m-%d %H:%M')} UTC (the old code still works until its own expiry)."


# ------------------------------------------------------------------ web demo guests (SINDHU Intelligence website)
def web_new_reply(args=""):
    from paper_trading import web_guests as W
    a = (args or "").split()
    try:
        hours = int(a[0]) if a else W.DEFAULT_HOURS
    except ValueError:
        return "Usage: /guest_new [hours 1-72]"
    try:
        u, pw, exp = W.create(hours)
    except PermissionError as e:
        return f"Cannot: {e}. End one with /guest_revoke <username> or /guest_revoke_all."
    return (f"Web demo guest created\nLink: {W.demo_url()}\nUsername: {u}\nPassword: {pw}\nExpires: {W.pkt(exp)} "
            f"({exp.strftime('%Y-%m-%d %H:%M')} UTC)\nThe guest sees only sample data. Revoke any time: /guest_revoke {u}")


def web_list_reply(args=""):
    from paper_trading import web_guests as W
    rows = W.listing()
    if not rows:
        return "No web demo guests yet. Create one: /guest_new"
    lines = ["Web demo guests (latest 10):"]
    for r in rows:
        exp = W._dt(r["expires_at"])
        lines.append(f"{r['username']}: {r['state']}, expires {W.pkt(exp) if exp else '?'}, logins {r['login_count']}, "
                     f"last login {r['last_login_at'][:16].replace('T', ' ') + ' UTC' if r['last_login_at'] else '-'}")
    return "\n".join(lines)


def web_extend_reply(args=""):
    from paper_trading import web_guests as W
    a = (args or "").split()
    if len(a) < 2:
        return "Usage: /guest_extend <username> <hours 1-72>"
    try:
        hours = int(a[1])
    except ValueError:
        return "Usage: /guest_extend <username> <hours 1-72>"
    exp = W.extend(a[0], hours)
    return f"{a[0]} now expires {W.pkt(exp)} ({exp.strftime('%Y-%m-%d %H:%M')} UTC)." if exp else f"No active web guest named {a[0]}."


def web_revoke_reply(args=""):
    from paper_trading import web_guests as W
    u = (args or "").strip().split()[0] if (args or "").strip() else ""
    if not u:
        return "Usage: /guest_revoke <username>"
    if W.revoke(u):
        return f"{u} revoked. Any open session is ended within 60 seconds (the demo re-checks every minute)."
    return f"No active web guest named {u}."


def web_revoke_all_reply(args=""):
    from paper_trading import web_guests as W
    done = W.revoke_all()
    return (f"Revoked {len(done)} web guest(s): {', '.join(done)}. Open sessions end within 60 seconds." if done else "No active web guests.")


COMMANDS = {"/panel": panel_reply, "/quiet": quiet_reply, "/lab_stop": lab_stop_reply, "/lab_go": lab_go_reply,
            "/guest_code": guest_new_reply, "/guest_code_list": guest_list_reply, "/guest_code_revoke": guest_revoke_reply,
            "/guest_code_extend": guest_extend_reply,
            "/guest_new": web_new_reply, "/guest_list": web_list_reply, "/guest_extend": web_extend_reply, "/guest_revoke": web_revoke_reply,
            "/guest_revoke_all": web_revoke_all_reply}


def now_utc():
    return datetime.now(timezone.utc)
