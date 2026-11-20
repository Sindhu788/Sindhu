"""Telegram Bot Commands (Grand Feature Expansion, Phase 2 Features 20-21):
/status, /pause, /resume, /help -- read and control the Paper Trading
engine directly from Telegram. This is the first INCOMING Telegram
integration anywhere in this codebase; every previous piece of code only
ever SENDS (see telegram_bot.py's _raw_send).

Long-polling (Telegram's getUpdates), not a webhook -- works identically
whether this runs on the local laptop (which has no public URL at all) or
the cloud (which does have one, but a webhook would only work there, and
this exact engine-control code needs to behave the same in both places).

SECURITY: a command is only ever honored if it comes from the exact
chat_id configured as telegram_bot's own `channel_id` setting -- the same
destination every outbound signal already goes to. Every other sender's
message is silently ignored (no reply at all, not even an error), so this
bot can never be discovered or driven by a stranger who happens to find
its username.

/pause and /resume call the EXACT SAME engine.start()/stop() the dashboard
buttons already call -- they inherit every existing protection for free
(the kill switch refuses engine.start() while active; the account-wide
drawdown breaker only ever blocks NEW trades, never the engine itself,
matching the dashboard's own behavior)."""

import threading
import time

import requests

from data_engine.logging_setup import log as default_log
from paper_trading import config as pt_config, telegram_bot

POLL_TIMEOUT_SECONDS = 25
_last_update_id = None


def _bot_token():
    return telegram_bot.load_settings().get("bot_token")


def _api_url(method):
    return f"https://api.telegram.org/bot{_bot_token()}/{method}"


def _get_updates(offset):
    token = _bot_token()
    if not token:
        return []
    params = {"timeout": POLL_TIMEOUT_SECONDS}
    if offset is not None:
        params["offset"] = offset
    try:
        resp = requests.get(_api_url("getUpdates"), params=params, timeout=POLL_TIMEOUT_SECONDS + 10)
        if resp.status_code != 200:
            return []
        return resp.json().get("result", [])
    except requests.RequestException:
        return []


def _reply(chat_id, text):
    if not _bot_token():
        return
    try:
        requests.post(_api_url("sendMessage"), json={"chat_id": chat_id, "text": text}, timeout=15)
    except requests.RequestException:
        pass


def owner_chat_id():
    """Master plan A15 (P15/P36): the owner's PRIVATE chat with the bot: env OWNER_CHAT_ID, else the saved personal_chat_id."""
    import os
    return (os.environ.get("OWNER_CHAT_ID") or "").strip() or (telegram_bot.load_settings().get("personal_chat_id") or "").strip() or None


def _is_authorized(chat_id):
    """Master plan A15: commands are accepted ONLY from the owner's private chat. Before, the public signal group (channel_id) was
    authorized, so any group member could /pause or /resume the engine. With no owner chat configured, nobody is authorized."""
    owner = owner_chat_id()
    ok = bool(owner) and str(chat_id) == str(owner)
    if not ok:
        try:
            from paper_trading import log_dedup
            log_dedup.maybe_log(default_log, "telegram-commands-unauthorized", PermissionError("unauthorized chat"),
                                "[telegram-commands] ignored a command from a chat that is not the owner's private chat", every=3600)
        except Exception:
            pass
    return ok


def _status_reply(args=""):
    from paper_trading import account_drawdown_guard, kill_switch
    from paper_trading.engine import engine
    status = engine.status()
    ks = kill_switch.status()
    dd = account_drawdown_guard.status()
    lines = [
        f"Engine: {'RUNNING' if status['running'] else 'STOPPED'}",
        f"Dry Run: {'ON' if status['dry_run'] else 'OFF'}",
        f"Open trades: {status['open_trades']}",
        f"Combined balance: ${status['balance']:.2f}",
    ]
    if ks["active"]:
        lines.append(f"\U0001F6D1 KILL SWITCH ACTIVE: {ks['reason']}")
    if dd["paused"]:
        lines.append(f"⛔ Account-wide drawdown pause ACTIVE: {dd['paused_reason']}")
    return "\n".join(lines)


def _pause_reply(args=""):
    from paper_trading.engine import engine
    from paper_trading import engine_autoresume          # master plan V4 O1: a deliberate stop also survives restarts
    if not engine.is_running():
        engine_autoresume.record_desired(False, "telegram")
        return "Engine is already stopped."
    engine.stop()
    engine_autoresume.record_desired(False, "telegram")
    from sindhu_web import sync
    sync.notify("paper_trading", "stopped", "Paper Trading engine stopped via Telegram /pause")
    return "Engine stopped."


def _resume_reply(args=""):
    from paper_trading.engine import engine
    if engine.is_running():
        return "Engine is already running."
    try:
        engine.start()
    except RuntimeError as e:
        return f"Could not resume: {e}"
    from paper_trading import engine_autoresume
    engine_autoresume.record_desired(True, "telegram")
    from sindhu_web import sync
    sync.notify("paper_trading", "started", "Paper Trading engine started via Telegram /resume")
    return "Engine started."


def _test_signal_reply(args=""):
    """Grand Master Batch, Phase 6 Item 18: sends a clearly-labeled fake
    signal (telegram_bot.send_test_signal) to the main channel in the
    exact real message format, for visual/format checking on demand --
    never a real trade, never logged to the trade audit trail."""
    from paper_trading import telegram_bot
    result = telegram_bot.send_test_signal()
    return "Test signal sent to the main channel." if result["ok"] else f"Couldn't send test signal: {result['error']}"


def _help_reply(args=""):
    # Investigation Batch 2026-09-17, Part 5: /menu is the full guide
    # (every command AND every signal marker explained); /help stays this
    # short original list for backward compatibility, but now points at
    # /menu for the complete picture rather than duplicating it here.
    return (
        "Available commands:\n"
        "/status -- engine state, open trades, balance, kill switch / drawdown pause status\n"
        "/pause -- stop the engine (same as the dashboard's Stop Engine button)\n"
        "/resume -- start the engine (same as the dashboard's Start Engine button)\n"
        "/test -- sends a clearly-labeled fake signal to the main channel, for format checking only\n"
        "/challenge, /stopchallenge, /resumechallenge, /mychallenges, /report -- see /menu for full details\n"
        "/menu -- the complete guide (every command + every signal marker explained)\n"
        "/panel -- buttons: Status, Report, Health, LAB pause/resume\n"
        "/guest_new [hours], /guest_list, /guest_extend <user> <hours>, /guest_revoke <user>, /guest_revoke_all -- web demo guests\n"
        "/guest_code [hours], /guest_code_list, /guest_code_revoke G1, /guest_code_extend G1 [hours] -- offline Android demo codes\n"
        "/quiet 23 7 | off, /lab_stop, /lab_go\n"
        "/help -- this message"
    )


_COMMANDS = {"/status": _status_reply, "/pause": _pause_reply, "/resume": _resume_reply,
             "/test": _test_signal_reply, "/help": _help_reply}


def _register_challenge_commands():
    """Deferred import (paper_trading.telegram_challenge_commands imports
    challenge_analysis/challenge_multi/telegram_bot, and telegram_bot
    itself lazily imports challenge_multi -- calling this once at module
    load, after _COMMANDS already exists, avoids any import-order issue
    rather than risking one with a top-level import)."""
    from paper_trading import telegram_challenge_commands
    _COMMANDS.update(telegram_challenge_commands.COMMANDS)


_register_challenge_commands()


def _register_g2_commands():
    from paper_trading import telegram_g2_commands
    telegram_g2_commands.register(_COMMANDS, _pause_reply, _resume_reply, _help_reply)


_register_g2_commands()


def _devices_reply(args=""):
    """Mobile P1 E: paired phones (owner chat only, like every command). Never a token or hash."""
    from sindhu_web import mobile_auth
    devs = mobile_auth.list_devices()
    if not devs:
        return "No mobile device is paired."
    lines = ["Paired mobile devices:"]
    for d in devs[:20]:
        lines.append(f"{d['id']}  {d['name']}  {'REVOKED' if d['revoked'] else 'active'}  scope={','.join(d['scopes'])}  last seen {d['last_seen'] or '-'}")
    lines.append("Revoke: /revoke <id>")
    return "\n".join(lines)


def _revoke_reply(args=""):
    from sindhu_web import mobile_auth
    did = (args or "").strip().split()[0] if (args or "").strip() else ""
    if not did:
        return "Usage: /revoke <device id>  (see /devices)"
    return f"Device {did} revoked." if mobile_auth.revoke(did, reason="owner (Telegram)") else f"No active device with id {did}."


def _pair_reply(args=""):
    """Mobile P3: a one-time 6-digit pairing code for the phone app (owner private chat only, like every command). 5 minutes,
    one use, any older unused code is cancelled. The code is only useful together with the app; it is not a password."""
    from paper_trading import m1_watch
    from sindhu_web import mobile_auth
    code, exp = mobile_auth.new_pairing_code()
    return (f"SINDHU app pairing code: {code}\nValid until {m1_watch.pkt_text(exp)} (5 min, one use). "
            "Type it in the app. If you did not ask for this, ignore it: an unused code expires by itself.")


_COMMANDS.update({"/devices": _devices_reply, "/revoke": _revoke_reply, "/pair": _pair_reply})


def _register_grand_commands():
    """Grand plan: /panel (inline buttons), /quiet, /lab_stop, /lab_go, /guest_* (demo guest codes). Owner chat only."""
    from paper_trading import telegram_grand
    _COMMANDS.update(telegram_grand.COMMANDS)


_register_grand_commands()


def _answer_callback_query(callback_query_id, text=None):
    if not _bot_token():
        return
    try:
        body = {"callback_query_id": callback_query_id}
        if text:
            body["text"] = text
        requests.post(_api_url("answerCallbackQuery"), json=body, timeout=15)
    except requests.RequestException:
        pass


def _handle_callback_query(callback_query):
    """Grand Master Batch, Phase 6 Item 15: the first callback_query
    (inline-button tap) handling anywhere in this codebase -- every
    previous incoming update was a plain /command message. Always
    answers the callback (stops the tapper's client showing an infinite
    loading spinner) even when the sender isn't authorized or the
    callback_data isn't recognized."""
    from paper_trading import signal_reactions

    callback_query_id = callback_query.get("id")
    chat_id = ((callback_query.get("message") or {}).get("chat") or {}).get("id")
    if not chat_id or not _is_authorized(chat_id):
        _answer_callback_query(callback_query_id)
        return None

    data = str(callback_query.get("data") or "")
    if data.startswith("g:"):                      # Grand plan U11 panel buttons
        from paper_trading import telegram_grand
        try:
            text, markup = telegram_grand.handle_callback(data)
        except Exception as e:
            text, markup = f"Could not do that ({type(e).__name__}). Nothing changed.", None
        _answer_callback_query(callback_query_id)
        telegram_grand.send(chat_id, text, markup)
        default_log(f"[telegram-commands] owner button {data}")
        return text

    parsed = signal_reactions.parse_reaction_callback(callback_query.get("data"))
    if not parsed:
        _answer_callback_query(callback_query_id)
        return None

    reaction, position_id = parsed
    from_user = (callback_query.get("from") or {}).get("username") or (callback_query.get("from") or {}).get("id")
    signal_reactions.record_reaction(position_id, reaction, from_user=from_user)
    _answer_callback_query(callback_query_id, text="👍 Noted" if reaction == signal_reactions.REACTION_UP else "👎 Noted")
    return f"reaction:{reaction}:{position_id}"


def handle_update(update):
    """Returns the reply text if a recognized, authorized command (or
    button tap) was handled, else None. Nothing is sent back for an
    unauthorized sender OR an unrecognized command -- this never behaves
    like a public echo bot."""
    if update.get("callback_query"):
        return _handle_callback_query(update["callback_query"])

    message = update.get("message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    raw_text = (message.get("text") or "").strip()

    if not chat_id or not _is_authorized(chat_id):
        return None
    if not raw_text:
        return None
    # Investigation Batch 2026-09-17: /challenge and friends take
    # arguments (e.g. "/challenge 50 100 14d"), unlike every command that
    # existed before them -- split off the command word (still stripping
    # a group chat's /cmd@botname suffix) and pass the rest through.
    parts = raw_text.split(None, 1)
    command = parts[0].split("@")[0]
    args = parts[1] if len(parts) > 1 else ""
    handler = _COMMANDS.get(command)
    if not handler:
        return None
    default_log(f"[telegram-commands] owner command {command}")
    reply = handler(args)
    if isinstance(reply, tuple) and reply and reply[0] == "__PANEL__":
        from paper_trading import telegram_grand
        telegram_grand.send(chat_id, reply[1], telegram_grand.PANEL)
        return reply[1]
    _reply(chat_id, reply)
    return reply


def poll_once():
    """One long-poll round trip. Returns how many updates were received
    (processed or not) -- used by tests and for a simple health signal."""
    global _last_update_id
    offset = _last_update_id + 1 if _last_update_id is not None else None
    updates = _get_updates(offset)
    for update in updates:
        _last_update_id = update["update_id"]
        try:
            handle_update(update)
        except Exception as e:
            default_log(f"[telegram-commands] error handling update: {e!r}")
    return len(updates)


def start_command_polling_thread():
    """Runs once at server startup (local and cloud both -- see
    sindhu_web/server.py and cloud_runtime/app.py). A long-poll call
    already blocks for up to POLL_TIMEOUT_SECONDS waiting for a new
    message, so no extra sleep is needed between successful iterations --
    only when there is no bot token configured yet, or after an error."""

    def _loop():
        from paper_trading import log_dedup as _ld
        failures = 0
        while True:
            try:
                if _bot_token():
                    poll_once()
                else:
                    time.sleep(30)
                failures = 0
            except Exception as e:
                failures += 1
                _ld.maybe_log(default_log, "telegram-commands", e, f"[telegram-commands] poll error: {e!r}")
                # Master plan A6: was a fixed 5 s, i.e. ~40 identical error lines an hour while the database was unreachable.
                time.sleep(_ld.backoff_seconds(failures, base=5.0, cap=300.0))

    threading.Thread(target=_loop, daemon=True).start()
