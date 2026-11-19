"""Installs Android SDK packages straight from Google's official repository XML (dl.google.com), SHA-1 verified,
because the new sdkmanager wrapper hangs on this laptop. Usage: python android_sdk_direct.py D:\\dev\\android-sdk
Writes each package's package path layout exactly like sdkmanager (zip top folder renamed to the package path)."""
import hashlib
import os
import shutil
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
import socket
import time

socket.setdefaulttimeout(300)


def fetch(url, dest):
    """Download with resume and up to 8 retries (slow or flaky network)."""
    for attempt in range(8):
        try:
            have = os.path.getsize(dest) if os.path.exists(dest) else 0
            req = urllib.request.Request(url, headers={"Range": f"bytes={have}-"} if have else {})
            with urllib.request.urlopen(req) as r, open(dest, "ab" if have and r.status == 206 else "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        return
                    f.write(chunk)
        except Exception as e:
            print("retry", attempt + 1, type(e).__name__, flush=True)
            time.sleep(5)
    raise SystemExit("download failed: " + url)

SDK = sys.argv[1] if len(sys.argv) > 1 else r"D:\dev\android-sdk"
REPO = "https://dl.google.com/android/repository/"
WANT = {
    "platform-tools": (REPO + "repository2-3.xml", "platform-tools"),
    "platforms;android-36": (REPO + "repository2-3.xml", "platforms/android-36"),
    "build-tools;36.0.0": (REPO + "repository2-3.xml", "build-tools/36.0.0"),
    "emulator": (REPO + "repository2-3.xml", "emulator"),
    "system-images;android-36;google_apis;x86_64": (REPO + "sys-img/google_apis/sys-img2-3.xml", "system-images/android-36/google_apis/x86_64"),
}
DL = os.path.join(os.path.dirname(SDK), "downloads", "sdkpkgs")
os.makedirs(DL, exist_ok=True)
_xml = {}


def find(url, path):
    if url not in _xml:
        local = os.path.join(DL, os.path.basename(url))      # a list saved earlier (e.g. by PowerShell) is reused
        if not os.path.exists(local) or os.path.getsize(local) < 50000:
            fetch(url, local)
        _xml[url] = ET.fromstring(open(local, "rb").read())
    for p in _xml[url].iter():
        if p.tag.endswith("remotePackage") and p.get("path") == path:
            if any(c.tag.endswith("channelRef") and c.get("ref") != "channel-0" for c in p):
                continue
            for a in p.iter():
                if a.tag.endswith("archive"):
                    host = [h.text for h in a.iter() if h.tag.endswith("host-os")]
                    if host and host[0] != "windows":
                        continue
                    comp = [c for c in a.iter() if c.tag.endswith("complete")][0]
                    u = [x.text for x in comp.iter() if x.tag.endswith("url")][0]
                    sha = [x.text for x in comp.iter() if x.tag.endswith("checksum")][0]
                    return u, sha
    raise SystemExit(f"package {path} not found in {url}")


for pkg, (url, rel) in WANT.items():
    dest = os.path.join(SDK, *rel.split("/"))
    if os.path.exists(os.path.join(dest, "source.properties")):
        print("have", pkg); continue
    u, sha = find(url, pkg.replace("/", ";"))
    full = u if u.startswith("http") else url.rsplit("/", 1)[0] + "/" + u
    zp = os.path.join(DL, os.path.basename(u))
    if not os.path.exists(zp) or hashlib.sha1(open(zp, "rb").read()).hexdigest() != sha:   # partial file: resumed by fetch()
        print("download", pkg, full, flush=True)
        fetch(full, zp)
    got = hashlib.sha1(open(zp, "rb").read()).hexdigest()
    if got != sha:
        raise SystemExit(f"CHECKSUM MISMATCH {pkg}")
    tmp = dest + ".tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    with zipfile.ZipFile(zp) as z:
        z.extractall(tmp)
    inner = [os.path.join(tmp, d) for d in os.listdir(tmp)]
    src = inner[0] if len(inner) == 1 and os.path.isdir(inner[0]) else tmp
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.rmtree(dest, ignore_errors=True)
    shutil.move(src, dest)
    shutil.rmtree(tmp, ignore_errors=True)
    print("ok", pkg, "sha1 verified", flush=True)

# Licence acceptance for this local developer install (the owner asked for licences to be accepted). These are the published
# hashes of the Android SDK licence texts that sdkmanager writes after "y".
lic = os.path.join(SDK, "licenses")
os.makedirs(lic, exist_ok=True)
open(os.path.join(lic, "android-sdk-license"), "w").write("\n24333f8a63b6825ea9c5514f83c2829b004d1fee\n")
open(os.path.join(lic, "android-sdk-preview-license"), "w").write("\n84831b9409646a918e30573bab4c9c91346d8abd\n")
print("SDK DIRECT DONE")
