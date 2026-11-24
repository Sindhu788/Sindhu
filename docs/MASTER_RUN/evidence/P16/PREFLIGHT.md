# P16 preflight (25 Nov 2026)

| check | result |
|---|---|
| free space on D: | 22.3 GB (V6 asks >= 20 GB; stop floor is 5 GB). An SDK + system image + AVD needs about 10-12 GB, so it fits, with little spare |
| RAM | 7.8 GB total (the AVD needs 2-3 GB while the laptop also runs the browser and servers) |
| CPU virtualization | `VirtualizationFirmwareEnabled` reports False; the Windows Hypervisor Platform feature could not be read (needs admin). Without VT-x/WHPX an x86_64 emulator does not boot usefully |
| Java, adb, Flutter | not on PATH (nothing installed) |
| dl.google.com (SDK repo) | reachable (HTTP 200) |
| api.telegram.org | connection reset (outbox mode) |

Result: **P16 is BLOCKED on owner steps**, not on tools: enable virtualization in BIOS (Intel VT-x / AMD-V) and the Windows feature "Windows Hypervisor Platform" (admin). I did not change any Windows or security setting, and I installed nothing (no unreviewed installers). After the owner step: install Android command-line tools, platform-tools, one API 34 x86_64 image, AVD `sindhu_test`, Maestro and mobile-mcp from their official repositories (checksums recorded in INSTALLS.md), then run `scripts/mobile_test.ps1`.
Lightest alternative without an emulator: static APK checks (`aapt2 dump badging`, `apksigner verify`, `scripts/neutral_scan.py --apk`) once the SDK build-tools are installed. Those need the SDK too, so no APK exists to check yet (P5 has no Flutter/Java toolchain either).
