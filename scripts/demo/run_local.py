"""Run the demo on this laptop for a visual check: python scripts/demo/run_local.py --pw-file <path> [--port 8765]

Uses THROW-AWAY guest passwords (random, written only to --pw-file, bcrypt-hashed for the server): the real guest passwords in
.env.master are not read. The server starts through the same startup guard as production, with a clean environment (no real keys)."""
import os
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import bcrypt  # noqa: E402


def main():
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8765
    pw_file = Path(sys.argv[sys.argv.index("--pw-file") + 1])
    pws = {f"guest{i}": secrets.token_urlsafe(14) for i in range(1, 6)}
    pw_file.write_text("\n".join(f"{u}={p}" for u, p in pws.items()) + "\n", encoding="utf-8")
    from demo_mirror import guard
    for name in guard.forbidden_names():          # local convenience only: this shell may carry tool variables (CLAUDE_*, ...); production has none
        os.environ.pop(name, None)
    os.environ["DEMO_MODE"] = "1"
    os.environ["DEMO_GUEST_HASHES"] = ";".join(f"{u}={bcrypt.hashpw(p.encode(), bcrypt.gensalt(rounds=4)).decode()}" for u, p in pws.items())
    os.environ["DEMO_SESSION_SECRET"] = secrets.token_hex(16)
    import uvicorn
    from demo_mirror.main import app
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    main()
