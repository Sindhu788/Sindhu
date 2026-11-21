# Research brief and decision record - 21 Nov 2026

Source: a summary the owner pasted into the NX prompt. **Every external number below is UNVERIFIED by me** (I did not re-read the papers; they are carried over as the owner's brief, only shortened). What I could check on our own data is marked CHECKED with the file that shows it. Not financial advice. Paper trading only.

## 1. What the brief says (UNVERIFIED unless marked)
| Topic | Claim (as briefed) | Status |
|---|---|---|
| Retail outcomes | Brazil day-traders 300+ days: 97 % lost (Chague et al. 2019). Taiwan: under 1 % predictably profitable (Barber et al.). EU CFD accounts 74-89 % lose (ESMA 2018). BIS 2022: 73-81 % of retail crypto-app users lost on Bitcoin. One prop-firm provider 2024: about 14 % pass, about 7 % paid | UNVERIFIED |
| Patterns, S/R | Some information, little proof of profit after costs (Lo-Mamaysky-Wang 2000; Bajgrowicz-Scaillet 2012; Hudson-Urquhart crypto study to 2017: S/R weakest family) | UNVERIFIED. Our own result: 0 of 45 library strategies pass (docs/RESEARCH_INTEGRITY_REPORT.md) - CHECKED |
| Backtest trap | Swing points are known only N bars later; repainting fakes results | CHECKED in our code: School detectors use `confirmed_at`; Chart Lab no-repaint test passes (docs/CHART_LAB.md). S/R levels do re-cluster (found by our test) |
| Best-supported family | Simple daily/weekly trend following with volatility sizing; benefit mostly smaller drawdowns. Donchian ensemble (Zarattini-Pagani-Barbon 2025) net Sharpe above 1.5, sample 2015-2025; rules from a secondary summary; max drawdown and post-2022 unverified | UNVERIFIED. Our P12 S-A-vt tracker follows this family; results in docs/P12_RESULTS.md |
| Other families | Cross-sectional momentum mostly long-short and pre-2022; funding carry needs derivatives and has compressed since 2024; on-chain / sentiment overlays small out-of-sample R^2 | UNVERIFIED |
| Costs | Model about 0.30 % per round trip; cutting trade count about 10x matters more than fee tiers; no-trade buffers help; require gross edge >= 2x cost | Our cost model CHECKED (0.1 % fee + 0.05 % slippage per side); the rule is built into docs/research/PROTOCOL_V2.md (eligibility gross edge per trip >= 0.60 %) |
| Forward-test length | Sharpe 1 needs about 2.7 years at 95 % confidence, so 3 months checks execution, not edge | UNVERIFIED number; the logic is standard. Scoreboard text now says the S-A-vt test to 2027-02-15 checks execution and cost realism only |
| Infrastructure (Nov 2026) | Render free sleeps after about 15 min, no cron; always-on about 7 USD/month; Cloudflare Workers Cron free (5 triggers); Supabase free 500 MB, pauses after a week idle, no backups (Pro 25 USD); GitHub Actions schedules can be hours late; Healthchecks.io free 20 checks | UNVERIFIED prices; sleeping CHECKED live (gap logs). Plan in docs/RELIABILITY.md |
| Pakistan | PVARA and the Virtual Assets Act 2026; penalties target unlicensed operators/promoters; publishing signals publicly could count as promotion; crypto gains reported as taxable (separate crypto tax unconfirmed) | UNVERIFIED, legal point. Decision below |
| Handbook review | The "Trading Master" PDF is a glossary/syllabus, not a strategy; candles, structure, S/R, patterns, SMC, indicators already tested here; new ideas worth testing: crypto-context filter (funding, dominance) and regime filter; skip Elliott/harmonics/Gann | UNVERIFIED review; our own test list CHECKED (docs/backtests/) |

## 2. Decisions taken (and why)
1. **Signals stay private.** SINDHU is owner-only; Chart Lab and the scanner are behind login and not in the public demo. No public signal channel. (Reason: the brief's legal point; the cost of being wrong is high, the cost of staying private is zero.)
2. **Pre-registered, small, cost-aware research.** Protocol V2 + PREREG_NX (docs/research/PROTOCOL_V2.md, PREREG_NX.md): 6 variants + 9 look-back members, trial counter N=87 for every DSR, eligibility = gross edge per round trip >= 0.60 %, CPCV, one-time lockbox. Results are reported even if "no edge at retail costs".
3. **No new "pattern" strategies.** Chart Lab is shadow only: it collects would-be signals so evidence builds before any trust. 30 closed signals minimum before a number is taken seriously.
4. **Context filters (funding, BTC dominance) are NOT built now.** Reason: no clean free history for dominance; funding history exists only partly. Recorded as a future test, not skipped silently (N4.2 note in docs/NX_STATE.md).
5. **Infrastructure:** external 5-minute trigger (flag OFF until the owner sets up Cloudflare/Supabase scheduler) + Healthchecks watchdog + nightly encrypted local backup. Render paid plan stays an owner decision.
6. **Forward test meaning:** the 90-day S-A-vt tracker (to 2027-02-15) judges execution and cost realism, not statistical edge. A fair edge verdict needs years or a much larger cross-section; the owner picks a deadline date (suggested 2027-08-15, OWNER_TODO).

## 3. Next steps (daily / weekly rhythm)
Daily (automatic): tracker record 00:02 UTC, forward daily candles (research_candles_daily_fwd), heartbeat message 08:00 PKT, gap + stale alerts, scan trigger when enabled.
Weekly (owner, 10 minutes): read the Edge scoreboard, the Chart Lab shadow log summary (count of closed signals, net R), and the heartbeat history; nothing to tune.
Monthly: scoreboard on the 1st (already automatic); check docs/research/TRIAL_COUNTER.json before adding any new idea (each pre-registered variant adds 1).
Never: tune after seeing results, read the sealed fresh window early, or move real money on paper results.
