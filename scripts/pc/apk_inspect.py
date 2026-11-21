"""Laptop-side APK inspector (NX N3.2). Stdlib only, read-only: never executes anything from the APK.

Reports: package, versionCode/Name, min/target SDK, native ABIs, signing schemes (v1/v2/v3/v3.1) and the signing
certificate SHA-256 (from the APK Signing Block), zip alignment, install-blocking manifest flags (testOnly, debuggable,
split/bundle markers).  Usage:  python -I apk_inspect.py <file.apk> [--expect-sha256 AA:BB:...]
"""
from __future__ import annotations

import hashlib
import json
import struct
import sys
import zipfile

RES_XML_START_ELEMENT = 0x0102
RES_STRING_POOL = 0x0001


# ---------------------------------------------------------------- binary AndroidManifest.xml (AXML)
def parse_axml(data: bytes) -> list[dict]:
    """Return list of elements: {name, attrs{name: value}} from compiled AndroidManifest.xml."""
    elems: list[dict] = []
    pos = struct.unpack_from("<H", data, 2)[0]  # header size of the XML chunk
    strings: list[str] = []
    while pos < len(data):
        ctype, hsize, csize = struct.unpack_from("<HHI", data, pos)
        if ctype == RES_STRING_POOL:
            scount, _, flags, sstart, _ = struct.unpack_from("<IIIII", data, pos + 8)
            utf8 = bool(flags & 0x100)
            offs = struct.unpack_from(f"<{scount}I", data, pos + hsize)
            base = pos + sstart
            for o in offs:
                p = base + o
                if utf8:
                    n = data[p]
                    p += 2 if n & 0x80 else 1
                    if n & 0x80:
                        n = ((n & 0x7F) << 8) | data[p - 1]
                    b = data[p]
                    p += 1
                    if b & 0x80:
                        b = ((b & 0x7F) << 8) | data[p]
                        p += 1
                    strings.append(data[p:p + b].decode("utf-8", "replace"))
                else:
                    n = struct.unpack_from("<H", data, p)[0]
                    p += 2
                    if n & 0x8000:
                        n = ((n & 0x7FFF) << 16) | struct.unpack_from("<H", data, p)[0]
                        p += 2
                    strings.append(data[p:p + 2 * n].decode("utf-16-le", "replace"))
        elif ctype == RES_XML_START_ELEMENT:
            _line, _cmt, _ns, name, astart, _asize, acount = struct.unpack_from("<IIiiHHH", data, pos + 8)
            attrs = {}
            ap = pos + 16 + astart
            for i in range(acount):
                ans, aname, araw = struct.unpack_from("<iii", data, ap + i * 20)
                _sz, _res0, atype, adata = struct.unpack_from("<HBBI", data, ap + i * 20 + 12)
                key = strings[aname] if 0 <= aname < len(strings) else str(aname)
                if atype == 0x03:  # string
                    val = strings[adata] if 0 <= adata < len(strings) else ""
                elif atype == 0x12:  # boolean
                    val = bool(adata)
                elif atype in (0x10, 0x11):  # int / hex
                    val = adata
                else:
                    val = f"type{atype:#x}:{adata:#x}"
                attrs[key] = val
            elems.append({"name": strings[name] if 0 <= name < len(strings) else str(name), "attrs": attrs})
        pos += csize
    return elems


# ---------------------------------------------------------------- APK signing block
SIG_IDS = {0x7109871A: "v2", 0xF05368C0: "v3", 0x1B93AD61: "v3.1"}


def _lp(buf: bytes, pos: int) -> tuple[bytes, int]:
    n = struct.unpack_from("<I", buf, pos)[0]
    return buf[pos + 4:pos + 4 + n], pos + 4 + n


def signing_block(raw: bytes) -> dict:
    out = {"schemes": [], "certs": {}}
    eocd = raw.rfind(b"PK\x05\x06")
    if eocd < 0:
        return out
    cd_off = struct.unpack_from("<I", raw, eocd + 16)[0]
    if raw[cd_off - 16:cd_off] != b"APK Sig Block 42":
        return out
    size2 = struct.unpack_from("<Q", raw, cd_off - 24)[0]
    block_start = cd_off - size2 - 8
    pos = block_start + 8
    end = cd_off - 24
    while pos < end:
        plen = struct.unpack_from("<Q", raw, pos)[0]
        pid = struct.unpack_from("<I", raw, pos + 8)[0]
        val = raw[pos + 12:pos + 8 + plen]
        if pid in SIG_IDS:
            name = SIG_IDS[pid]
            out["schemes"].append(name)
            signers, _ = _lp(val, 0)
            sp = 0
            fps = []
            while sp < len(signers):
                signer, sp = _lp(signers, sp)
                signed, _ = _lp(signer, 0)
                _digests, q = _lp(signed, 0)
                certs, _ = _lp(signed, q)
                cp = 0
                while cp < len(certs):
                    der, cp = _lp(certs, cp)
                    fps.append(hashlib.sha256(der).hexdigest())
            out["certs"][name] = fps
        pos += 8 + plen
    return out


# ---------------------------------------------------------------- main report
def inspect(path: str) -> dict:
    raw = open(path, "rb").read()
    rep: dict = {"file": path.replace("\\", "/").split("/")[-1], "bytes": len(raw),
                 "sha256": hashlib.sha256(raw).hexdigest()}
    z = zipfile.ZipFile(path)
    rep["zip_test"] = z.testzip() or "ok"
    names = z.namelist()
    elems = parse_axml(z.read("AndroidManifest.xml"))
    man = next((e for e in elems if e["name"] == "manifest"), {"attrs": {}})["attrs"]
    sdk = next((e for e in elems if e["name"] == "uses-sdk"), {"attrs": {}})["attrs"]
    app = next((e for e in elems if e["name"] == "application"), {"attrs": {}})["attrs"]
    rep["package"] = man.get("package")
    rep["versionCode"] = man.get("versionCode")
    rep["versionName"] = man.get("versionName")
    rep["minSdk"] = sdk.get("minSdkVersion")
    rep["targetSdk"] = sdk.get("targetSdkVersion")
    rep["application_flags"] = {k: app[k] for k in ("testOnly", "debuggable", "extractNativeLibs", "hasCode",
                                                  "usesCleartextTraffic", "isSplitRequired") if k in app}
    rep["manifest_flags"] = {k: man[k] for k in ("isSplitRequired", "split", "requiredSplitTypes", "testOnly") if k in man}
    metas = [e["attrs"].get("name") for e in elems if e["name"] == "meta-data"]
    rep["bundle_markers"] = [m for m in metas if m and ("vending.splits" in m or "dynamic.apk" in m or "derived.apk" in m)]
    rep["uses_permission"] = sorted(e["attrs"].get("name", "") for e in elems if e["name"] == "uses-permission")
    abis = sorted({n.split("/")[1] for n in names if n.startswith("lib/") and n.count("/") >= 2})
    rep["native_abis"] = abis
    rep["so_count"] = sum(1 for n in names if n.startswith("lib/") and n.endswith(".so"))
    rep["dex_files"] = sum(1 for n in names if n.endswith(".dex"))
    rep["v1_signature_files"] = sorted(n for n in names if n.startswith("META-INF/") and n.rsplit(".", 1)[-1] in ("RSA", "DSA", "EC", "SF", "MF"))
    sb = signing_block(raw)
    rep["signing_schemes"] = (["v1"] if any(n.endswith((".RSA", ".DSA", ".EC")) for n in names if n.startswith("META-INF/")) else []) + sb["schemes"]
    rep["signing_cert_sha256"] = {k: [":".join(f[i:i + 2] for i in range(0, 64, 2)).upper() for f in v] for k, v in sb["certs"].items()}
    # alignment: stored entries 4-byte, stored .so 16 KB (Android 15 page-size) / 4 KB
    bad4 = bad_so4k = bad_so16k = stored_so = 0
    for info in z.infolist():
        if info.is_dir():
            continue
        h = info.header_offset
        nlen, elen = struct.unpack_from("<HH", raw, h + 26)
        data_off = h + 30 + nlen + elen
        if info.compress_type == 0:
            if data_off % 4:
                bad4 += 1
            if info.filename.endswith(".so"):
                stored_so += 1
                if data_off % 4096:
                    bad_so4k += 1
                if data_off % 16384:
                    bad_so16k += 1
    rep["alignment"] = {"stored_not_4byte": bad4, "stored_so": stored_so, "stored_so_not_4k": bad_so4k, "stored_so_not_16k": bad_so16k}
    rep["universal_from_aab_hint"] = bool(rep["bundle_markers"]) or any(n.startswith("BUNDLE-METADATA") for n in names)
    return rep


if __name__ == "__main__":
    r = inspect(sys.argv[1])
    exp = None
    if "--expect-sha256" in sys.argv:
        exp = sys.argv[sys.argv.index("--expect-sha256") + 1].upper()
        flat = [f for v in r["signing_cert_sha256"].values() for f in v]
        r["cert_matches_recorded"] = exp in flat
    print(json.dumps(r, indent=1))
