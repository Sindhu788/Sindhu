# P7: Research wallets (naya epoch) + Lab bina fee

Sab kuch PAPER hai. Koi real order nahi, koi advice nahi. Branch: `codex/master-run-P7` (merge/deploy owner karega).

## Kya bana
| Cheez | File |
|---|---|
| Lab bina fee engine (sizing, caps, tiers, Telegram text; sirf stdlib, MAIN code import nahi karta) | `paper_trading/lab_nofee.py` |
| Lab persistence (sirf `lab_nofee_*` tables) + read view | `paper_trading/lab_nofee_store.py` |
| Migration SQL (nayi tables + epoch log) | `migrations/2026_11_24_p7_research_wallets.sql` |
| Dev-copy epoch reset (dry-run default, backup, MAIN refuse) | `scripts/p7_apply_dev.py` |
| Owner-only API | `sindhu_web/api/p7_lab.py` (Cloud + local dono apps mein mounted) |
| Pages | `sindhu_web/static/js/v2/pages_p7.js` -> Advanced: "Research wallets", "Lab bina fee" |
| Demo data (sirf isolated dev folder) | `scripts/p7_demo_seed.py` |
| Tests | `tests/test_lab_nofee.py` (14), `tests/test_p7_apply_dev.py` (7), `tests/test_p7_lab_api.py` (6) |

## Lab bina fee: rules (code mein, bounds ke saath)
- Har trade ka risk $1 (apne stop se exact size), max notional $100, combined exposure max $500, max 30 khule trades, daily loss stop $10 (sirf combined book).
- Stop entry se 0.5% se kam door ho to trade skip + journal "stop too tight".
- Primary number bina fee ka; saath mein shadow number fee ke saath (0.15% har taraf, wahi cost assumption). Dono dikhte hain.
- Tiers: pichhle 30 din, kam se kam 20 trades, Best >= 55% win, Worst <= 40%, hysteresis 3%. 20 se kam trades = "abhi kam data", ranking nahi.
- Tier difference report sirf report hai; 100 trades per tier se pehle koi claim nahi (`claim_allowed=false`).
- Label har jagah: "Lab, bina fee, sirf dekhne ke liye, real paisa nahi".

## Research wallets: naya epoch
`scripts/p7_apply_dev.py --db <dev copy>` (dry run) dikhata hai kya badlega. `--apply --i-know-this-is-a-copy` karne par har research (LAB) wallet ka purana data `<wallet_id>#E<n>` naam se archive hota hai (kuch delete nahi, trade count wahi), wallet $100 par naye epoch mein jata hai, `wallet_epoch_log` mein line likhi jati hai. MAIN_WALLET ko script select hi nahi karta; refuse bhi karta hai.

**Owner ke liye (production par kabhi ye repo se nahi chalega):** pehle DB ki copy par dry run, phir copy par apply, results dekho; production par tabhi jab owner khud decide kare.

## Honest gaps (UNVERIFIED / baaki)
- **Scanner hook juda nahi hai**: `lab_nofee_store.offer_and_save()` / `close_and_save()` scanner cycle se call nahi hote, isliye live data tabhi aayega jab hook jodha jaye. Page par bhi ye likha dikhta hai (`scanner_hook_wired: false`).
- Epoch reset sirf SQLite dev copy par test hua. Postgres (Render) par run nahi hua; migration SQL generic hai par Postgres par chalaya nahi = UNVERIFIED.
- `wallet_positions` (MAIN) mein `epoch` column nahi hai; isliye archive-id convention (`#E<n>`) use hua, MAIN par kuch nahi lagta.
- UI demo data se dekha (isolated local server, `DEMO-*` strategies); asli trades par nahi.
- MAIN_WALLET hash before/after check test mein dev copy par hai; asli production DB par check nahi kiya (access nahi, aur chahiye bhi nahi).
