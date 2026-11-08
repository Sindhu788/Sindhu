"""Master plan V3 X15 call-site helper: fire a priority alert from a safety event, never blocking and never raising.

fire() sends through telegram_bot.send_priority_alert (owner's PRIVATE chat only) on a short daemon thread so a slow
network call can never stall the trading tick. Under pytest it does nothing unless FORCE_IN_TESTS is set, so the
test suite can never message a real chat. Paper only; nothing here touches orders.
"""
import os
import threading

FORCE_IN_TESTS = False
RUN_SYNC = False        # tests set this to run the send inline


def _send(title, body, level):
    try:
        from paper_trading import telegram_bot
        return telegram_bot.send_priority_alert(title, body, level)
    except Exception:
        return None


def fire(title, body="", level=None):
    """Fail-soft. Returns True when a send was started (or done), False when skipped."""
    try:
        if os.environ.get("PYTEST_CURRENT_TEST") and not FORCE_IN_TESTS:
            return False
        if RUN_SYNC:
            _send(title, body, level)
            return True
        threading.Thread(target=_send, args=(title, body, level), daemon=True, name="alert-hook").start()
        return True
    except Exception:
        return False
