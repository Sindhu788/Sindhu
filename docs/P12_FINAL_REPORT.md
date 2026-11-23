# P12 final report (paper only, no real money)
| Part | Status | Evidence |
|---|---|---|
| 0 Preflight | DONE | `P12_PREFLIGHT.md` (2020-2023-10 was unseen before; VERIFIED) |
| 1 Pre-registration | DONE | `P12_PREREG.md`, sha256 in `P12_STATE.md`, committed before any data download |
| 2 Data | DONE | 6042 archive files, every checksum verified, 0 mismatches; 75/75 candidates found (`P12_DATA_REPORT.md`) |
| 3 Engine | DONE | `research/p12/`, 11 tests pass (cost arithmetic, next-open, rebalance, look-ahead truncation trap, BTC filter, universe as-of, funding accrual, bootstrap) |
| 4 Runs | DONE | design frozen with hashes, lockbox opened once per config (9 openings, register `LOCKBOX_REGISTER.json`), results in `P12_RESULTS.md` |
| 5 Mission check | DONE | in `P12_RESULTS.md` |
| 6 Portfolio Lab page + shadow tracker | NOT DONE | skipped to save the usage limit; next step. No new page, no live behaviour, flags unchanged |

Lockbox 2020-01..2023-10 (BTC buy-and-hold: CAGR 50.4%, max DD -76.6%, Sharpe 0.95):
- S-A TSMOM (lookback 60): FAIL (CAGR 67.5%, DD -49.7% just above the -46% limit). Variant S-A-vt (vol-target): PASS, CAGR 49.6%, DD -35.8%, Sharpe 1.37, 2022 bear -1.8% vs BTC -64.2%.
- S-B cross-sectional momentum: FAIL (CAGR 21%, Sharpe 0.65). S-C Donchian: FAIL (20%; unfiltered 42.5% with -75.8% DD). S-E ensemble: FAIL (21.5%, Sharpe 0.80).
- S-D funding carry: PASS in the paper sim (CAGR 8.1%), but the model has no margin/liquidation/basis, so its Sharpe 9.6 is not realistic. LAB only.
- Multiple testing: 23 configs, 9 openings; one lucky PASS is plausible. Nothing promoted, MAIN untouched.

Verification of a baseline bug: the first report showed BTC buy-and-hold as 0 (baseline entry was never triggered). I fixed the baseline only, strategy returns were not re-opened (the guard was untouched), then regenerated the report.

Honest answer: no strategy gave a clear edge in all markets. The trend filter reduced the 2022 loss a lot, but did not beat BTC in return. NOT VERIFIED: forward performance, real fills, carry margin risk.
