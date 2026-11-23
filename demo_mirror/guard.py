"""Startup guard for the DEMO. The demo holds ZERO real keys. If DEMO_MODE is not exactly "1", or if any variable that belongs to the
real system exists in the environment, the process refuses to start. Only variable NAMES are ever logged, never values."""
import os
import re
import sys

# Names that must NOT exist in a demo process (real database, bot, exchanges, AI, hosting, source control, owner login).
FORBIDDEN_PATTERNS = [
    r"^SUPABASE", r"^TELEGRAM", r"^DATABASE_URL$", r"^POSTGRES", r"^PG(HOST|PASSWORD|USER|DATABASE)$",
    r"^(BINANCE|BYBIT|OKX|BITGET|KUCOIN|COINBASE|KRAKEN|GATE|MEXC|HUOBI|BITFINEX|COINGECKO|COINMARKETCAP|CRYPTOCOMPARE)",
    r"^(GROQ|ANTHROPIC|OPENAI|GEMINI|CLAUDE)", r"^RENDER_API", r"^GITHUB_(TOKEN|PAT)$", r"^GH_TOKEN$", r"^DASHBOARD_PASSWORD$",
    r"^SINDHU_(CLOUD_MODE|DB|DATA_DIR|SAFE_START|PUBLIC_SIGNAL_OWNER)", r"^DEMO_BRIDGE", r"^CLOUDFLARE", r"^HEALTHCHECKS",
    r".*(API_KEY|API_SECRET|SECRET_KEY|PRIVATE_KEY|ACCESS_KEY|BOT_TOKEN)$",
]
_COMPILED = [re.compile(p) for p in FORBIDDEN_PATTERNS]


def forbidden_names(environ=None):
    env = os.environ if environ is None else environ
    return sorted(n for n in env if any(p.search(n.upper()) for p in _COMPILED))


def assert_demo_env(environ=None):
    """Raise SystemExit(1) with a names-only message when the process must not start as the demo."""
    env = os.environ if environ is None else environ
    if env.get("DEMO_MODE") != "1":
        sys.stderr.write("[demo] refusing to start: DEMO_MODE is not 1\n")
        raise SystemExit(1)
    bad = forbidden_names(env)
    if bad:
        sys.stderr.write("[demo] refusing to start: real-system variables present (names only): " + ", ".join(bad) + "\n")
        raise SystemExit(1)
