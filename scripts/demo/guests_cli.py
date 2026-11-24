"""Guest logins of the DEMO, managed locally (no admin web page, no Telegram, no network).

    python scripts/demo/guests_cli.py rotate            new random passwords for guest1..guest5 (the old ones stop working once the hashes are deployed)
    python scripts/demo/guests_cli.py disable guest3    switch one guest off  (enable: switch on)
    python scripts/demo/guests_cli.py status            which guests exist / are disabled (no passwords shown)
    python scripts/demo/guests_cli.py paste             new DEMO_SESSION_SECRET + write render_demo_env_paste.txt (next to .env.master, owner-only ACL)

Plaintext passwords are written ONLY to the master env file (section DEMO_GUESTS). This tool never prints a password or a hash.
After `rotate` or `disable`, copy DEMO_GUEST_HASHES / DEMO_GUEST_DISABLED / DEMO_SESSION_SECRET from .env.master into the demo service's
environment (Render dashboard) and redeploy: the demo server reads them at start."""
import secrets
import string
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import bcrypt  # noqa: E402

from sindhu_env import loader  # noqa: E402

NAMES = [f"guest{i}" for i in range(1, 6)]
ALPHABET = string.ascii_letters + string.digits + "-_.!"


def new_password(n=20):
    while True:
        pw = "".join(secrets.choice(ALPHABET) for _ in range(n))
        if any(c.islower() for c in pw) and any(c.isupper() for c in pw) and any(c.isdigit() for c in pw):
            return pw


def master_path():
    p = loader.find_env_file()
    if not p:
        sys.exit("no .env.master found: run `python -m sindhu_env init` first")
    return p


def disabled_set(p):
    return {x for x in loader.parse(p.read_text(encoding="utf-8")).get("DEMO_GUEST_DISABLED", "").split(",") if x}


PASTE_NAME = "render_demo_env_paste.txt"


def write_paste(p, vals):
    """Write ONLY DEMO_MODE=1, DEMO_GUEST_HASHES, DEMO_SESSION_SECRET next to the master file, restricted to the current Windows user.
    Returns the path. Nothing secret is printed."""
    import getpass
    import os
    import subprocess
    out = p.parent / PASTE_NAME
    out.write_text("DEMO_MODE=1" + chr(10) + "DEMO_GUEST_HASHES=" + vals["DEMO_GUEST_HASHES"] + chr(10) + "DEMO_SESSION_SECRET=" + vals["DEMO_SESSION_SECRET"] + chr(10), encoding="utf-8")
    if os.name == "nt":
        me = subprocess.run(["whoami"], capture_output=True, text=True).stdout.strip() or getpass.getuser()
        subprocess.run(["icacls", str(out), "/inheritance:r", "/grant:r", f"{me}:(R,W)"], capture_output=True)
    return out


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "status"
    p = master_path()
    vals = loader.parse(p.read_text(encoding="utf-8"))
    if cmd == "rotate":
        pws = {n: new_password() for n in NAMES}
        hashes = ";".join(f"{n}={bcrypt.hashpw(pw.encode(), bcrypt.gensalt(rounds=12)).decode()}" for n, pw in pws.items())
        upd = {f"DEMO_GUEST{i}_PASSWORD": pws[f"guest{i}"] for i in range(1, 6)}
        upd.update(DEMO_GUEST_HASHES=hashes, DEMO_SESSION_SECRET=secrets.token_hex(32))
        loader.set_values(p, upd)
        out = write_paste(p, {**vals, **upd})
        print(f"paste file regenerated: {out} (variable names: DEMO_MODE, DEMO_GUEST_HASHES, DEMO_SESSION_SECRET)")
        print(f"rotated {len(NAMES)} guests; plaintext is in {p} (section DEMO_GUESTS). Deploy DEMO_GUEST_HASHES + DEMO_SESSION_SECRET to the demo service.")
        return 0
    if cmd == "paste":
        if not vals.get("DEMO_GUEST_HASHES"):
            sys.exit("DEMO_GUEST_HASHES is empty: run `rotate` first")
        loader.set_values(p, {"DEMO_SESSION_SECRET": secrets.token_hex(32)})
        out = write_paste(p, {**vals, "DEMO_SESSION_SECRET": loader.parse(p.read_text(encoding="utf-8"))["DEMO_SESSION_SECRET"]})
        print(f"wrote {out} (variable names: DEMO_MODE, DEMO_GUEST_HASHES, DEMO_SESSION_SECRET)")
        return 0
    if cmd in ("disable", "enable") and len(argv) > 2 and argv[2] in NAMES:
        cur = disabled_set(p)
        (cur.add if cmd == "disable" else cur.discard)(argv[2])
        loader.set_values(p, {"DEMO_GUEST_DISABLED": ",".join(sorted(cur))})
        print(f"{argv[2]} {cmd}d. Deploy DEMO_GUEST_DISABLED to the demo service.")
        return 0
    if cmd == "status":
        dis = disabled_set(p)
        has_hash = "DEMO_GUEST_HASHES" in vals
        for i, n in enumerate(NAMES, 1):
            print(f"{n}: password {'set' if f'DEMO_GUEST{i}_PASSWORD' in vals else 'EMPTY'}, hash {'set' if has_hash and n + '=' in vals['DEMO_GUEST_HASHES'] else 'EMPTY'}, {'DISABLED' if n in dis else 'enabled'}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
