#!/usr/bin/env python3
"""CI emulator gate driver (P5-CI). Runs INSIDE the emulator session on the GitHub runner; uses adb only. No secrets, no production.

    python ci/emulator/gate.py --apk app-debug.apk --label after --out out/after [--expect gate|repro]

What it does (two scenarios, one emulator boot):
  A  demo server UP     : launch (shots at 1/3/5/10 s) -> set app PIN -> splash ends -> pairing screen -> pair with the demo code ->
                          Home loads from demo data -> rotate -> back button -> kill + restart (PIN, still paired) ->
                          offline (network off + demo server stopped) -> Home on saved data with the offline message
  B  server asleep (503): fresh data -> launch -> set PIN -> the splash must end and the pairing screen must appear within 5 s
                          (this is the owner's "stuck on the splash" case)
Writes results.json / results.md, screenshots, a screen recording (segments) and a SECRET-FILTERED logcat summary into --out.
--expect repro : evidence run on old code. The script always exits 0 (a failing gate is the finding, not an error).
--expect gate  : exit 1 when any check fails (this blocks the release job).
The app screens are read through uiautomator (Flutter exposes its text as accessibility labels). A check whose screen text cannot
be read is reported as FAIL with the reason, never as pass.
"""
import argparse
import json
import re
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from pathlib import Path

PKG = "com.sindhuintelligent.sindhu"
ROOT = Path(__file__).resolve().parents[2]
PIN = "582913"
PAIR_CODE = "123456"
SPLASH_LIMIT_S = 5.0          # splash end measured INSIDE the app (log line SINDHU_GATE splash_end_ms): this is the real startup limit
UI_LIMIT_S = 15.0             # screen-read limit: uiautomator on a 2 GB software emulator takes 4 to 7 s per read, so 5 s cannot be judged from the screen
FIRST_SCREEN_S = 120          # a debug (JIT) build on this emulator needs about 26 s from tap to first frame (run 45716827739): wait generously, report the number

OUT = Path(".")
LABEL = "run"
SERVER = None
RES = {"checks": {}, "numbers": {}, "notes": []}
REC = {"stop": False, "files": []}
T0 = time.time()
DEADLINE_S = 20 * 60          # one leg may never run longer than this: a hanging scenario must still leave its evidence behind
RELAXED = [False]             # set once the cleanup/evidence stage starts so that the deadline cannot cut that off


class GateDeadline(Exception):
    pass


# ----------------------------------------------------------------------------- adb helpers
def run(cmd, timeout=60, text=True):
    if not RELAXED[0] and time.time() - T0 > DEADLINE_S:
        raise GateDeadline(f"gate deadline of {DEADLINE_S} s reached")
    try:
        return subprocess.run(cmd, capture_output=True, text=text, timeout=timeout)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "" if text else b"", "timeout" if text else b"timeout")


def adb(*a, timeout=60):
    return run(["adb", *a], timeout)


def sh(cmd, timeout=60):
    return adb("shell", cmd, timeout=timeout).stdout.strip()


def shot(tag):
    d = OUT / "shots"
    d.mkdir(parents=True, exist_ok=True)
    r = run(["adb", "exec-out", "screencap", "-p"], timeout=30, text=False)
    if r.returncode == 0 and r.stdout:
        (d / f"{LABEL}_{tag}.png").write_bytes(r.stdout)


def nodes():
    r = run(["adb", "exec-out", "uiautomator", "dump", "/dev/tty"], timeout=40)
    x = r.stdout
    i, j = x.find("<?xml"), x.rfind("</hierarchy>")
    if i < 0 or j < 0:
        return None
    try:
        root = ET.fromstring(x[i:j + len("</hierarchy>")])
    except ET.ParseError:
        return None
    out = []
    for n in root.iter("node"):
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", n.get("bounds", ""))
        if not m:
            continue
        x1, y1, x2, y2 = map(int, m.groups())
        label = " ".join(v for v in (n.get("text", ""), n.get("content-desc", "")) if v).strip()
        out.append({"label": label, "cx": (x1 + x2) // 2, "cy": (y1 + y2) // 2, "w": x2 - x1, "h": y2 - y1})
    return out


def has(ns, *needles):
    if not ns:
        return False
    blob = " | ".join(n["label"] for n in ns).lower()
    return all(s.lower() in blob for s in needles)


def dismiss_system_dialog(ns):
    """A system app (SystemUI, gms) that does not answer in time makes Android draw a 'isn't responding' box over everything, and uiautomator then sees only that box.
    It is not SINDHU: press Wait and carry on (run 45719695144 lost its whole after leg to one of these)."""
    if has(ns, "isn't responding") or has(ns, "keeps stopping") or has(ns, "has stopped"):
        for n in ns:
            if n["label"].strip().lower() in ("wait", "ok", "close app"):
                if n["label"].strip().lower() == "close app":
                    continue
                adb("shell", "input", "tap", str(n["cx"]), str(n["cy"]))
                if not any("dismissed with Wait" in x for x in RES["notes"]):
                    RES["notes"].append("a system 'not responding' box was dismissed with Wait (emulator system app, not SINDHU)")
                return True
    return False


def wait_for(pred, timeout, every=0.3):
    """Seconds until pred(nodes) is true, or None."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        ns = nodes()
        if ns is not None and dismiss_system_dialog(ns):
            continue
        if ns is not None and pred(ns):
            return time.time() - t0
        time.sleep(every)
    return None


def digits_at(ns, code):
    pos = {}
    for n in ns:
        parts = n["label"].split()            # the pairing keypad labels a key with its digit twice (text and description), the PIN keypad once
        d = parts[0] if parts and len(set(parts)) == 1 else ""
        if d in set(code) and d not in pos and n["w"] < 400:
            pos[d] = (n["cx"], n["cy"])
    return pos if all(d in pos for d in set(code)) else None


def type_code(code):
    """Tap the on-screen number pad. True when every digit was found and tapped."""
    pos, ns = None, None
    for _ in range(6):                      # one uiautomator read can fail or catch a half-drawn screen: read again before giving up
        ns = nodes()
        if ns is not None and dismiss_system_dialog(ns):
            continue
        pos = digits_at(ns or [], code)
        if pos:
            break
        time.sleep(1.5)
    if not pos:
        RES["notes"].append("keypad not found; labels seen: " + " | ".join(n["label"] for n in (ns or []) if n["label"])[:300])
        shot("keypad_not_found")
        return False
    cmd = " ; ".join(f"input tap {pos[d][0]} {pos[d][1]} ; sleep 0.25" for d in code)
    adb("shell", cmd, timeout=40)
    return True


def check(name, ok, detail=""):
    RES["checks"][name] = {"pass": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""), flush=True)


def delayed_shots(t0, tag, times=(1, 3, 5, 10)):
    def go():
        for s in times:
            wait = t0 + s - time.time()
            if wait > 0:
                time.sleep(wait)
            shot(f"{tag}_{s}s")
    th = threading.Thread(target=go, daemon=True)
    th.start()
    return th


# ----------------------------------------------------------------------------- recording + logcat
def recorder():
    n = 0
    while not REC["stop"]:
        f = f"/sdcard/gate_{LABEL}_{n}.mp4"
        REC["files"].append(f)
        adb("shell", f"screenrecord --time-limit 170 --bit-rate 2000000 {f}", timeout=200)
        n += 1


def start_logcat():
    adb("logcat", "-c")
    return subprocess.Popen(["adb", "logcat", "-v", "time"], stdout=open(OUT / "logcat_raw.txt", "wb"), stderr=subprocess.DEVNULL)


SECRET = re.compile(r"(Bearer\s+\S+|eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-.]+|[A-Fa-f0-9]{32,}|\d{8,10}:[A-Za-z0-9_\-]{30,}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,})")


def own_crash_lines(lines):
    """Crash or ANR of OUR app only. Emulator system apps (gms, Gmail) crash and ANR on their own in this image and are counted separately."""
    return [l for l in lines if f"Process: {PKG}" in l or f"ANR in {PKG}" in l or ("F/libc" in l and "Fatal signal" in l and "sindhu" in l.lower())]


def logcat_summary():
    raw = (OUT / "logcat_raw.txt").read_text(encoding="utf-8", errors="ignore").splitlines()
    keep = [SECRET.sub("[redacted]", l) for l in raw if re.search(r"SINDHU_GATE|FATAL EXCEPTION|AndroidRuntime|ANR in|Displayed " + PKG + r"|ActivityTaskManager.*" + PKG + "|F/libc|E/flutter", l)]
    (OUT / "logcat_summary.txt").write_text("\n".join(keep[:600]) + "\n", encoding="utf-8")
    (OUT / "logcat_raw.txt").unlink(missing_ok=True)  # the raw log is never uploaded
    return keep


# ----------------------------------------------------------------------------- server + app control
def server_start(cold=0):
    global SERVER
    server_stop()
    log = OUT / f"server_{LABEL}.log"
    SERVER = subprocess.Popen([sys.executable, str(ROOT / "ci" / "emulator" / "mock_server.py"), "--port", "8000", "--log", str(log), "--cold", str(cold)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)


def server_stop():
    global SERVER
    if SERVER and SERVER.poll() is None:
        SERVER.terminate()
        try:
            SERVER.wait(5)
        except subprocess.TimeoutExpired:
            SERVER.kill()
    SERVER = None


def launch():
    t = time.time()
    adb("shell", "am", "force-stop", PKG)
    r = adb("shell", "monkey", "-p", PKG, "-c", "android.intent.category.LAUNCHER", "1", timeout=30)
    return t, r.stdout.strip()[-120:]


def alive():
    return bool(sh(f"pidof {PKG}"))


def set_network(on):
    if on:
        adb("shell", "cmd", "connectivity", "airplane-mode", "disable")
        adb("shell", "svc", "wifi", "enable")
        adb("shell", "svc", "data", "enable")
    else:
        adb("shell", "cmd", "connectivity", "airplane-mode", "enable")
        adb("shell", "svc", "wifi", "disable")
        adb("shell", "svc", "data", "disable")
    time.sleep(2)


def set_pin_flow(tag):
    """From the first launch screen: choose PIN, confirm it. Returns the time the last digit was tapped (None on failure)."""
    first = wait_for(lambda ns: has(ns, "Choose a 6-digit PIN"), FIRST_SCREEN_S)
    RES["numbers"][f"{tag}_launch_to_pin_screen_s"] = None if first is None else round(first, 1)
    if first is None:
        shot(f"{tag}_first_screen_timeout")
        return None
    if not type_code(PIN):
        return None
    if wait_for(lambda ns: has(ns, "Type the PIN again"), 20) is None:
        return None
    if not type_code(PIN):
        return None
    return time.time()


def unlock_flow():
    if wait_for(lambda ns: has(ns, "Enter your PIN"), FIRST_SCREEN_S) is None:
        return None
    if not type_code(PIN):
        return None
    return time.time()


def wait_home(timeout):
    """Seconds until Home is on screen. After the first pairing the app shows a five-page welcome with a Skip button (seen in run 45727822681): press Skip."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        ns = nodes()
        if ns is not None and dismiss_system_dialog(ns):
            continue
        if ns is not None and HOME(ns):
            return time.time() - t0
        if ns is not None and has(ns, "Skip") and (has(ns, "Welcome") or has(ns, "Next")):
            for n in ns:
                if n["label"].strip() == "Skip":
                    adb("shell", "input", "tap", str(n["cx"]), str(n["cy"]))
                    if "welcome pages skipped with the Skip button" not in RES["notes"]:
                        RES["notes"].append("welcome pages skipped with the Skip button")
                    break
        time.sleep(0.5)
    return None


def to_home(timeout):
    """After a restart: take whatever the app shows (PIN entry, welcome pages, system boxes) until Home is on screen.
    Returns (seconds to Home, seconds from the PIN screen to Home or None when no PIN screen was seen), or (None, None)."""
    t0, t_pin, typed = time.time(), None, 0
    last = []
    while time.time() - t0 < timeout:
        ns = nodes()
        if ns is None:
            time.sleep(0.5)
            continue
        last = ns
        if dismiss_system_dialog(ns):
            continue
        if HOME(ns):
            return time.time() - t0, (None if t_pin is None else time.time() - t_pin)
        if has(ns, "Enter your PIN") and typed < 3:
            t_pin = t_pin or time.time()
            typed += 1
            type_code(PIN)
            time.sleep(1.0)
            continue
        if has(ns, "Skip") and (has(ns, "Welcome") or has(ns, "Next")):
            for n in ns:
                if n["label"].strip() == "Skip":
                    adb("shell", "input", "tap", str(n["cx"]), str(n["cy"]))
                    break
        time.sleep(0.5)
    RES["notes"].append("to_home timed out; labels last seen: " + " | ".join(n["label"] for n in last if n["label"])[:300])
    shot("to_home_timeout")
    return None, None


PAIR = lambda ns: has(ns, "Pair this phone")
HOME = lambda ns: has(ns, "Wallets", "Results", "Lab")


# ----------------------------------------------------------------------------- scenarios
def scenario_a():
    server_start(cold=0)
    adb("shell", "pm", "clear", PKG)
    t_launch, out = launch()
    th = delayed_shots(t_launch, "A1_launch")
    t_pin = set_pin_flow("A")
    th.join(timeout=15)
    check("A1 first launch reaches the PIN screen", RES["numbers"].get("A_launch_to_pin_screen_s") is not None,
          f"{RES['numbers'].get('A_launch_to_pin_screen_s')} s from launch")
    if t_pin is None:
        check("A2 PIN set", False, "could not read or tap the PIN screens")
        return
    th = delayed_shots(t_pin, "A2_after_pin")
    s = wait_for(PAIR, 20)
    RES["numbers"]["A_splash_to_pairing_s"] = None if s is None else round(s, 1)
    check("A2 splash ends and the pairing screen appears (within 15 s on screen after the PIN)", s is not None and s <= UI_LIMIT_S, f"{None if s is None else round(s, 1)} s (screen read; in-app splash is checked in Z)")
    th.join(timeout=15)
    if s is None:
        return
    shot("A2_pairing")
    if not type_code(PAIR_CODE):
        check("A3 pair with the demo code", False, "keypad not readable")
        return
    t0 = time.time()
    h = wait_home(60)
    RES["numbers"]["A_pair_to_home_s"] = None if h is None else round(time.time() - t0, 1)
    check("A3 pairing works and Home opens (demo data)", h is not None, f"{RES['numbers']['A_pair_to_home_s']} s")
    time.sleep(3)
    shot("A3_home")
    log = (OUT / f"server_{LABEL}.log").read_text(encoding="utf-8", errors="ignore") if (OUT / f"server_{LABEL}.log").exists() else ""
    check("A3b Home data came from the demo server only", "GET /api/mobile/v1/home -> 200" in log, "demo server log has the Home request")
    if h is None:
        return
    # rotate
    adb("shell", "settings", "put", "system", "accelerometer_rotation", "0")
    adb("shell", "settings", "put", "system", "user_rotation", "1")
    time.sleep(2.5)
    shot("A4_rotated")
    ok = alive() and wait_home(15) is not None
    adb("shell", "settings", "put", "system", "user_rotation", "0")
    time.sleep(1.5)
    check("A4 rotate: app stays up and Home is still shown", ok)
    # back button
    adb("shell", "input", "keyevent", "4")
    time.sleep(2)
    shot("A5_back")
    focus = sh("dumpsys window | grep -m1 mCurrentFocus")
    crashed = bool(own_crash_lines((OUT / "logcat_raw.txt").read_text(encoding="utf-8", errors="ignore").splitlines()))
    check("A5 back button: no crash (app closes or stays calmly)", not crashed, focus[-90:])
    # kill + restart: PIN, still paired, Home
    t_launch, _ = launch()
    total, since_pin = to_home(FIRST_SCREEN_S)
    RES["numbers"]["A_restart_launch_to_home_s"] = None if total is None else round(total, 1)
    RES["numbers"]["A_restart_pin_to_home_s"] = None if since_pin is None else round(since_pin, 1)
    check("A6 kill and restart: still paired, PIN then Home (screen read)", total is not None and (since_pin is None or since_pin <= UI_LIMIT_S),
          f"{None if total is None else round(total, 1)} s from launch, {None if since_pin is None else round(since_pin, 1)} s from the PIN screen")
    shot("A6_restart_home")
    # offline: network off + demo server stopped, restart
    set_network(False)
    server_stop()
    t_launch, _ = launch()
    th = delayed_shots(time.time(), "A7_offline")
    total, since_pin = to_home(FIRST_SCREEN_S)
    check("A7 offline: restart reaches Home on saved data (screen read)", total is not None and (since_pin is None or since_pin <= UI_LIMIT_S),
          f"{None if total is None else round(total, 1)} s from launch")
    b = wait_for(lambda ns: has(ns, "Offline"), 30)
    RES["numbers"]["A_offline_banner_s"] = None if b is None else round(b, 1)
    check("A7b offline message is shown", b is not None, f"{None if b is None else round(b, 1)} s after Home")
    th.join(timeout=15)
    shot("A7_offline_end")
    set_network(True)


def scenario_b():
    server_start(cold=600)  # every answer is 503 for 10 minutes: a sleeping free server
    adb("shell", "pm", "clear", PKG)
    t_launch, _ = launch()
    t_pin = set_pin_flow("B")
    if t_pin is None:
        check("B1 sleeping server: PIN set", False, "could not read or tap the PIN screens")
        return
    th = delayed_shots(t_pin, "B1_cold_after_pin")
    s = wait_for(PAIR, 40)
    RES["numbers"]["B_splash_to_pairing_s"] = None if s is None else round(s, 1)
    check("B1 sleeping server: splash ends and pairing appears (the 'stuck on splash' case), screen read within 15 s", s is not None and s <= UI_LIMIT_S,
          "never within 40 s: STUCK" if s is None else f"{round(s, 1)} s")
    th.join(timeout=15)
    if s is None:
        shot("B1_cold_stuck_40s")
        return
    n = wait_for(lambda ns: has(ns, "Waking the server") or has(ns, "waking") or has(ns, "Server"), 20)
    shot("B2_cold_pairing")
    check("B2 sleeping server: calm 'server waking up' note on the pairing screen", n is not None, "not shown" if n is None else f"{round(n, 1)} s")


def main():
    global OUT, LABEL
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--expect", choices=["gate", "repro"], default="gate")
    a = ap.parse_args()
    OUT, LABEL = Path(a.out), a.label
    OUT.mkdir(parents=True, exist_ok=True)

    class _Tee:
        def __init__(self, f, o):
            self.f, self.o = f, o

        def write(self, x):
            self.o.write(x)
            self.f.write(x)
            self.f.flush()

        def flush(self):
            self.o.flush()

    sys.stdout = _Tee(open(OUT / "gate_stdout.log", "a", encoding="utf-8"), sys.stdout)
    RES["label"], RES["expect"] = LABEL, a.expect
    adb("wait-for-device")
    for k, v in (("window_animation_scale", "0"), ("transition_animation_scale", "0"), ("animator_duration_scale", "0")):
        adb("shell", "settings", "put", "global", k, v)
    adb("shell", "settings", "put", "secure", "show_ime_with_hard_keyboard", "0")
    adb("shell", "settings", "put", "global", "hide_error_dialogs", "1")
    time.sleep(20)  # let the freshly booted system settle: its own first-boot work is what made SystemUI and gms stop answering
    print(sh("getprop ro.build.version.sdk"), sh("getprop ro.product.cpu.abi"), flush=True)
    RES["android_sdk"] = sh("getprop ro.build.version.sdk")
    inst = adb("install", "-r", "-t", a.apk, timeout=180)
    check("0 install the debug APK", inst.returncode == 0 and "Success" in inst.stdout, inst.stdout.strip()[-100:] + inst.stderr.strip()[-100:])
    if inst.returncode != 0 or "Success" not in inst.stdout:
        finish(1)
        return
    lc = start_logcat()
    th = threading.Thread(target=recorder, daemon=True)
    th.start()
    try:
        scenario_a()
        scenario_b()
    except Exception as e:  # never lose the evidence
        check("gate script ran to the end", False, f"{type(e).__name__}: {e}")
    finally:
        RELAXED[0] = True
        server_stop()
        set_network(True)
        REC["stop"] = True
        adb("shell", "pkill", "-INT", "screenrecord")
        time.sleep(3)
        lc.terminate()
        time.sleep(1)
        keep = logcat_summary()
        marks = [l for l in keep if "splash_end_ms" in l]
        RES["numbers"]["splash_end_ms_logged"] = [int(m.group(1)) for l in marks if (m := re.search(r"splash_end_ms=(\d+)", l))]
        fatal = own_crash_lines(keep)
        other = [l for l in keep if ("FATAL EXCEPTION" in l or "ANR in" in l) and PKG not in l]
        if other:
            RES["notes"].append(f"{len(other)} crash/ANR lines belong to emulator system apps (gms, Gmail), not to SINDHU, and are not counted")
        check("Z no crash or ANR of the SINDHU app in the log", not fatal, f"{len(fatal)} lines")
        slow = [x for x in RES["numbers"]["splash_end_ms_logged"] if x > SPLASH_LIMIT_S * 1000]
        if RES["numbers"]["splash_end_ms_logged"]:
            check("Z splash end in the app log is within 5 s", not slow, f"{RES['numbers']['splash_end_ms_logged']} ms")
        else:
            RES["notes"].append("no SINDHU_GATE splash line in the log (old code has none): timing comes from the screen reads only")
        (OUT / "video").mkdir(exist_ok=True)
        for i, f in enumerate(REC["files"]):
            adb("pull", f, str(OUT / "video" / f"{LABEL}_{i}.mp4"), timeout=120)
    finish(0)


def finish(_):
    ok = all(c["pass"] for c in RES["checks"].values()) and bool(RES["checks"])
    RES["gate_pass"] = ok
    (OUT / "results.json").write_text(json.dumps(RES, indent=2), encoding="utf-8")
    lines = [f"# Emulator gate: {LABEL}  ({'PASS' if ok else 'FAIL'})", "", "| check | result | detail |", "|---|---|---|"]
    for k, v in RES["checks"].items():
        lines.append(f"| {k} | {'PASS' if v['pass'] else 'FAIL'} | {v['detail']} |")
    lines += ["", "numbers: `" + json.dumps(RES["numbers"]) + "`", ""] + [f"- {n}" for n in RES["notes"]]
    (OUT / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines), flush=True)
    args_expect = "repro" if "--expect" in sys.argv and sys.argv[sys.argv.index("--expect") + 1] == "repro" else "gate"
    sys.exit(0 if (ok or args_expect == "repro") else 1)


if __name__ == "__main__":
    main()
