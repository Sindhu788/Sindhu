"""GRAND2 E: extra owner-only Telegram commands: /wallets, /aaj, and a confirm step for /pause and /resume.
Authorisation is done by telegram_commands.handle_update (owner private chat only; everyone else is ignored). No command here can loosen a gate
or touch MAIN settings: they only read, or pause/resume the engine (same as the dashboard buttons). Needs OWNER_CHAT_ID; without it nobody is
authorised and the whole command family stays OFF."""
import time

_PENDING = {}
CONFIRM_WINDOW_S = 120


def _confirm(name, fn):
    def handler(args=""):
        if (args or "").strip().lower() == "confirm":
            ts = _PENDING.pop(name, 0)
            if time.time() - ts > CONFIRM_WINDOW_S:
                return f"/{name} confirm expired or was never asked. Send /{name} first."
            return fn("")
        _PENDING[name] = time.time()
        word = "STOP" if name == "pause" else "START"
        return f"Sure? This will {word} the paper trading engine.\nSend /{name} confirm within 2 minutes to do it. Nothing changed yet."
    return handler


def _wallets_reply(args=""):
    from paper_trading import multi_wallet, wallet
    s = wallet.summary()
    lines = [f"MAIN_WALLET: equity ${s['equity']:.2f}, cash ${s['cash']:.2f}, open {s['open_positions']}, closed {s['closed_trades']} (epoch {s['epoch']})"]
    try:
        for w in multi_wallet.list_wallets():
            if w.get("id") == "MAIN_WALLET":
                continue
            lines.append(f"{w.get('name')} ({w.get('wtype')}): equity ${float(multi_wallet.equity(w['id'])):.2f}, "
                         f"{'paused' if w.get('paused') else 'running'}")
    except Exception:
        pass
    lines.append("Paper trading only.")
    return "\n".join(lines)


def _aaj_reply(args=""):
    from paper_trading import g2_features
    a = g2_features.aaj()
    icon = {"green": "\U0001F7E2", "yellow": "\U0001F7E1", "red": "\U0001F534"}[a["light"]]
    return (f"{icon} {a['word']}: {a['state']}\n{a['reason']}\n"
            f"Equity ${float(a['equity'] or 0):.2f} | aaj {float(a['day_pnl'] or 0):+.2f} | khule {a['open_positions']} | band {a['closed_trades']}\n"
            "Paper trading only.")


def register(commands, pause_fn, resume_fn, help_fn):
    commands["/pause"] = _confirm("pause", pause_fn)
    commands["/resume"] = _confirm("resume", resume_fn)
    commands["/wallets"] = _wallets_reply
    commands["/aaj"] = _aaj_reply
    commands["/help"] = lambda args="": help_fn(args) + ("\n/wallets -- MAIN + LAB wallets in one view\n/aaj -- today: traffic light, wallet, why idle\n"
                                                         "/pause and /resume now ask for a confirm step")
