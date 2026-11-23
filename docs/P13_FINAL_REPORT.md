# P13 final report (paper only)
| Part | Status | Evidence |
|---|---|---|
| A1 shadow tracker | DONE (code, 5 tests) | `paper_trading/p13_shadow.py`, record-only, daily thread, kill switch env |
| A2 Portfolio Lab page | DONE | owner-only `/api/p13/lab`, page `lab` in Advanced menu |
| A3 LAB wallets | NOT DONE (needs owner login); exact steps in `docs/OWNER_TODO.md` |
| B pre-registration | DONE | `docs/P13_PREREG.md`, sha256 in `docs/P13_STATE.md`, committed before downloads |
| C data 2017-08..2019 | DONE | 237 files, 0 checksum mismatches (`P13_DATA_REPORT.md`) |
| D1-D8 tests | DONE | `P13_RESULTS.md`; lockbox opened once per config (2 openings) |
| E specs, mission update | DONE | `S_A_VT_SPEC.md`, mission table in results |
Verdict by the frozen rules: ROBUST (all 5 criteria pass). Read the caveats: 2018 lockbox is 665 days with 14% exposure (mostly cash), only BTC/ETH, rolling windows overlap, the strategy earns less than BTC in a typical bull year. Forward test decision date 2027-02-15.
