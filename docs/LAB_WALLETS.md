# LAB wallets (Mobile P3, 20 Nov 2026) - research only, PAPER ONLY

> Research only. These groups describe past backtests; they are not evidence of future edge. Most tested strategies failed robustness checks.

Five paper wallets group EXISTING strategies by their stored backtest results, so the owner can watch how each group behaves on
new data. Nothing here can place an order. Nothing here writes MAIN tables or the S-A-vt forward-test tracker. No strategy, config or
parameter was changed: the wallets only copy (mirror) positions that the existing research engine already opens.

## Buckets (exact boundaries)
| wallet | name | rule |
|---|---|---|
| LAB-1 | High win rate | win ratio >= 50 % |
| LAB-2 | Mid win rate | 40 % <= win ratio < 50 % |
| LAB-3 | Low-mid win rate | 30 % <= win ratio < 40 % |
| LAB-4 | Low win rate | win ratio < 30 % |
| LAB-5 | Backtest profitable | net result after costs > 0 (any win ratio) |

A strategy in LAB-5 is also in one of LAB-1..4 (shown in the app as "in more than one wallet"). Tested at 49.99 / 50.00 / 39.99 /
40.00 / 29.99 / 30.00 (`tests/test_mobile_p3.py`).

## Data source and selection rule
- Table `backtest_runs`, rows with `stage = 'lockbox'`. These are the out-of-sample runs of each strategy's FROZEN config
  (`config_hash`), the runs that carry the recorded verdict (FAIL / INCONCLUSIVE). The `design` rows (in-sample) are not used.
- If one strategy has several lockbox rows, the newest `created_at` wins (today each strategy has exactly one).
- Columns: `trades`, `win_pct`, and `payload -> lockbox.metrics.net_r` (net result in R after the engine cost model). If `net_r`
  were missing, `expectancy_r * trades` would be used (not needed today).
- Cost model of these backtests: the engine model (commission 0.10 % + spread + slippage per side, at least 0.14 % per side;
  `research/g1/analyze.py`). It was NOT re-run at exactly 0.10 % + 0.05 %; the stored net result is used as recorded.
- Eligible only with >= 50 backtest trades.
- Code: `paper_trading/lab_buckets.py` (`SOURCE_RULE`, `buckets_for`, `create_snapshot`).

## Frozen snapshot (live)
`LABSNAP-20261119214549-e012be`, computed 2026-11-19 21:45:49 UTC (02:45 PKT, 20 Nov), from 42 strategies with a lockbox row.
It is built once and never reshuffles. A new snapshot needs a code change and the owner's OK.

| wallet | members | strategies |
|---|---|---|
| LAB-1 | 2 | 0113516effdb (54.4 %), 87c0c79ac0cb (50.3 %) |
| LAB-2 | 9 | 433942cfbbe0, 45040c58cf5a, 52c6ab43fd4a, 59978271c6ce, 62e44ad0fa92, 74c3a80238d4, 8a048e8a2224, b36687e8401a, e636f066f17e |
| LAB-3 | 14 | 0897eb126593, 1be394d92302, 2f6ff7755c8f, 480cc42075a4, 594c16205e7f, 7c8a8f40ce2a, 86ceac60820b, 872544b77a57, 96f7cb9100f0, 99fbf2454f8a, df643d86c987, e2d090ed4ff4, eba4cc77ee31, edb442d731aa |
| LAB-4 | 13 | 04598eaca214, 1e0a42397286, 1f43468bb6af, 2d7299c7a197, 4334392c8c67, 6c9dddb14b67, 7775cebf0fd3, 86a1e5062c20, bddde91aee6d, c502890cdef2, ca0777badd9f, d781b37694ef, e25028146948 |
| LAB-5 | 3 | 45040c58cf5a (net +70.3 R, also LAB-2), b36687e8401a (also LAB-2), d781b37694ef (net +10.2 R, also LAB-4) |

No wallet is empty today. An empty bucket would still exist, with status "No eligible strategy" (tested).

Not eligible (fewer than 50 lockbox trades): 770d68250de1 (18), 8d94d5ee403f (20), beab3636067e (44), f4bfea4e22e0 (28).

Live SQL cross-check (20 Nov): expected 41 member rows = actual 41, 0 missing, 0 extra. Spot checks: 0113516effdb win 54.4 -> LAB-1;
433942cfbbe0 win 40.1 -> LAB-2; 480cc42075a4 win 30.1 -> LAB-3; d781b37694ef win 27.8, net +10.2 R -> LAB-4 + LAB-5.

Even LAB-5 members FAILED the lockbox verdict (robustness). "Backtest profitable" is a description of one past period, not a signal.

## Signal status of a member
- **live**: the strategy is enabled and not paused in the research engine (`paper_strategy_config`), so new research positions can
  appear and are mirrored.
- **paused in research engine**: the strategy exists but is paused there; no new signals until someone resumes it (not done by me).
- **backtest-only - no live signal source**: the strategy has no research-engine config. None today.
No new strategy logic was written for any member.

## Paper mechanics
- Each wallet starts with 100 USD paper cash, split equally over its members (LAB-2: 9 x 11.11 USD).
- When the research engine opens a position for a member (existing hook `multi_wallet.on_offer`), every ACTIVE LAB wallet holding
  that strategy opens a mirror: same side, the strategy's own stop and target, risk = the strategy's frozen `risk_pct` (1 % for all
  42 today) of that member's sub-allocation, capped by its cash. Fill and exit get slippage 0.05 %; fee 0.10 % per side (same as MAIN).
- When the research position closes (`multi_wallet.on_research_close`), the mirror closes at the same raw price (with costs).
- A paused LAB wallet opens nothing new; its open positions still close normally.
- Equity points: hourly, on the existing m1_watch heartbeat (every 10 min, one point per hour).
- Every entry point is wrapped in try/except; a LAB failure cannot reach MAIN (tested: MAIN table fingerprints identical).

## Tables (RLS on, no anon / authenticated rights)
`lab_wallets`, `lab_wallet_members`, `lab_wallet_positions` (open), `lab_trades` (closed), `lab_equity_snapshots`, `lab_control_state`.
Why not `lab_positions`: that name already belongs to the older multi-wallet LAB system (`paper_trading/multi_wallet.py`), which is
left untouched (decision 31). Migration `sql/lab_wallets_p3.sql`, rollback `sql/lab_wallets_p3_rollback.sql` (deletes only these
tables and the two control tables; owner OK needed).

## API (read-only, device token, ETag)
`GET /api/mobile/v1/lab/wallets`, `/lab/wallets/{LAB-n}`, `/lab/wallets/{LAB-n}/trades?page=`, `/lab/wallets/{LAB-n}/equity`.
Any other id (MAIN_WALLET, LAB-9, junk) -> 404. Pause / resume: owner controls (docs/MOBILE_SECURITY.md).

## Grand plan risk gates (2026-11-20)
New LAB paper entries now pass `grand_risk.lab_gate` (fail-open: if the gate itself errors, LAB behaves as before; MAIN is never touched):
- emergency stop flag `lab_emergency_stop` (Telegram `/lab_stop`, `/lab_go`) -> no new LAB entries;
- decay monitor (CUSUM, flag `k2_lab_autopause`, ON) -> a strategy whose paper R per trade falls clearly below its backtest is paused for new LAB entries;
- daily loss stop (default 5 %, 1-20 % from the app) and drawdown size scaling (x0.5 below -10 %, x0.25 below -20 % from the wallet peak);
- optional regime gate (flag `k5_lab_regime_gate`, OFF by default): no new longs in downtrend / stormy weather.
First live run (2026-11-20 00:21 UTC): the decay monitor paused new LAB entries for 2 strategies (45040c58cf5a, 74c3a80238d4). LAB-6 does not exist: neither pre-registered strategy passed.

## Web dashboard (Web LAB prompt, 20 Nov 2026)
Wallets page (`#/wallets`) ab teen hisson mein hai:
1. **MAIN (asli paper wallet):** wahi data, koi badlav nahi. State `NO_ELIGIBLE_STRATEGY` ho to ek box samjhata hai: MAIN sirf woh strategies chalata hai
   jo saare tests pass karein; abhi 0 pass hain, isliye trades nahi khulte. Ye design hai, bug nahi.
2. **Research groups (auto) - LAB-1 to LAB-5:** har wallet ka card: naam, rule, kitni strategies, paper equity, P&L (fees ke baad), khule/band trades,
   status (Active / Paused / Empty), aakhri activity. Card dabao to detail page.
3. **Custom LAB (aapke banaye):** aapke banaye LAB wallets + naya wallet banane ka form. Archive kiye wallets list se chhup jate hain (gine jate hain).
"Kul wallets" = 1 MAIN + 5 research groups + custom (archived nahi).

### Custom LAB wallet kaise banayein (4 qadam)
1. Wallets page > "Naya LAB wallet". Upar ki warning padho: LAB = experiment, in strategies ne test pass nahi kiya, MAIN par koi asar nahi.
2. **Naam** (3-40: letters, numbers, `-`, `_`; space nahi) aur **starting balance** (10-10000 USD, paper) likho.
3. **Strategies** chuno: list mein dhoondo (naam / ST no. / verdict), checkbox lagao (phone par tap). Har line par verdict (FAILED / INCONCLUSIVE),
   backtest win ratio aur backtest trades dikhte hain. "Sab chuno" / "Clear" bhi hai. Kam se kam 1.
4. "LAB wallet banao" > confirm. Galti ho to wahi field laal hota hai aur upar wajah likhi aati hai (Hinglish + English); request tab tak jati hi nahi.
   Ban jaye to hara message aur naya card. Telegram par note aata hai; record `config_change_log` mein.
Zyada se zyada 10 custom LAB wallets (archived nahi gine jate).

### Detail page (`#/labwallet?id=LAB-2` ya custom id)
Header: rule, snapshot (auto), bana kab, status, start cash, equity, P&L, win %, max drawdown, profit factor, fee drag (gross -> net).
Members table: naam, verdict, backtest win ratio, backtest trades, paper trades, paper P&L, status (Active / Manually paused / Auto-paused by decay
monitor) + wajah, aur **Pause / Resume** button har strategy ke liye. Phir: khule trades (abhi ka P&L), band trades (pages, column dabane se sort,
CSV), equity curve aur drawdown (7d / 30d / Sab zoom, chhoone par value), aur "Trade kyun nahi liya" (pichle 7 din: wajah, kitni baar, matlab).

### Pause / resume
- **Poora wallet:** detail page > "Wallet pause karo" / "resume". Naye trades band; khule trades normal band hote hain.
- **Ek strategy (naya):** members table > Pause / Resume. Sirf us wallet mein asar. Confirm poochha jata hai, record + Telegram note.
- **Decay monitor ki roki strategy:** status "Auto-paused by decay monitor" + wajah. Resume dabane par wajah dikhakar dobara confirm poochha jata hai;
  ye decay pause **saare** LAB wallets ke liye hat jata hai (decay monitor ek hi list rakhta hai).
- **Archive (sirf custom):** soft. Wallet chhup jata hai, trade history kabhi delete nahi hoti. Khule trades ho to pehle band hone ka intezar.
- Phone: same per-strategy pause/resume `/api/mobile/v1/control/action` par (`lab_strategy_pause` / `lab_strategy_resume`, target `LAB-2:<strategy id>`,
  control-token rules wahi; decay wali ke liye `confirm_decay: true`).

### Engine (paper)
- Custom LAB wallets ko unki chuni strategies ke signals milte hain (same research positions, fee 0.10 % + slippage 0.05 % per side ke floor ke saath,
  wallet ke apne limits). Ab un par bhi shared LAB risk gate lagta hai (emergency stop, decay pause, regime gate) aur per-strategy pause.
  Fark: custom wallets sirf long (spot) lete hain; research groups shorts bhi mirror karte hain.
- Har chhoda gaya signal `lab_journal` mein code ke saath likha jata hai (dono kism ke wallets) - yahi "Trade kyun nahi liya" table hai.
- MAIN par kuch nahi chalta: har write MAIN ko 403 deta hai aur audit hota hai. Nayi table nahi bani (pauses `lab_control_state` mein).

### API (owner, session + X-Sindhu-Token)
`GET /api/v5/lab/overview`, `/strategies`, `/wallets/{id}`, `/wallets/{id}/trades?page&size&sort&dir`, `/wallets/{id}/trades.csv`, `/wallets/{id}/why-not?days=7`;
`POST /api/v5/lab/wallets`, `/wallets/{id}/{pause|resume|archive}`, `/wallets/{id}/strategies/{sid}/{pause|resume}` (sab `{confirm: true}`).
Writes: 30 / 10 min, create 5 / 10 min (429). Code: `paper_trading/lab_web.py`, `sindhu_web/api/lab_web.py`, `sindhu_web/static/js/v2/pages_labw.js`.
