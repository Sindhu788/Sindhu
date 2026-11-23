r"""Rotate all 5 demo guest passwords and regenerate the Render paste file.

    python scripts/demo_rotate_guests.py

New random passwords + bcrypt hashes + a new session secret are written ONLY into the master env file (D:\sindhu\.env.master, section
DEMO_GUESTS); render_demo_env_paste.txt (next to it, owner-only) is regenerated with exactly three variables. Nothing secret is printed.
Afterwards paste the three variables into the demo service on Render and save (docs/DEMO_DEPLOY_STEPS.md)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "demo"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import guests_cli  # noqa: E402

if __name__ == "__main__":
    sys.exit(guests_cli.main(["guests_cli", "rotate"]))
