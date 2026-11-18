# P12 pre-registration (FROZEN before any older-data download or look). Paper only.

## Data periods
- DESIGN/TUNE: 2023-11-01 .. 2026-11-04 (already seen in earlier prompts). Used only to pick one grid value per strategy by plateau, never by peak.
- LOCKBOX (truly unseen): 2020-01-01 .. 2023-10-31 (includes the 2022 bear). Opened once per frozen config via the existing register (`research/p4/framework.py` guard, max 2 attempts, every opening logged).
- Warm-up: closed daily bars from 2019-01 are loaded only for indicators (SMA200, 90d volume rank). No trading before the period start.

## Universe
- Top-20 USDT spot coins by trailing 90-day mean quote volume as of each rebalance date (only data before the date), plus BTC and ETH always. A coin needs >= 90 days of history. Stablecoins and leveraged tokens (UP/DOWN/BULL/BEAR) excluded.
- Candidate list is fixed now (hand-written with hindsight, so survivorship bias is possible; direction: results look better than reality). Delisted pairs (e.g. LUNA, FTT) are included if the archive has them. Symbol renames (RNDR->RENDER, MATIC->POL) are mapped and documented.
- Candidates: BTC ETH BNB XRP ADA DOGE SOL TRX DOT MATIC LINK LTC BCH AVAX UNI ATOM XLM ETC FIL NEAR ALGO VET ICP THETA EOS XTZ AAVE SAND MANA AXS FTM EGLD CHZ GRT KSM MKR SNX COMP YFI ZEC DASH NEO IOTA ONT QTUM BAT ENJ CRV 1INCH RUNE LUNA FTT HBAR APE SHIB FLOW KAVA ZIL ARB OP APT INJ SUI FET RNDR IMX LDO PEPE TIA AR STX GALA CAKE WAVES XMR.

## Timing and costs
- Daily bars (Binance 1d klines, UTC, closed). Signal uses the close of day t; execution at the open of day t+1; position return is open-to-open. Cross-sectional strategies rebalance weekly (signal on Sunday close, trade Monday open). Cash earns 0.
- Baseline cost: 0.10% fee + 0.05% slippage per side on traded notional. Sensitivity: (a) 0.075% fee + 0.03% slippage, (b) 2x baseline (0.30% per side).

## Strategies (grid values fixed now; the "primary" variant is the only one eligible for the strategy verdict, other variants are descriptive)
- S-A TSMOM BTC+ETH, 50/50 slots: asset long if lookback-day return > 0 AND close > SMA200, else cash. Grid lookback {60,100,150}. Primary: plain. Variant A-vt: weights scaled by min(1, 0.40 / 30d realised annualised vol of the portfolio).
- S-B Cross-sectional momentum: rank universe by 60d return, hold top k, k in {3,5}; cash when BTC close < SMA200. Primary: equal weight. Variant B-iv: inverse 30d-vol weights.
- S-C Donchian: enter long when close > highest high of previous N days, N in {35,55,90}; exit when close < lowest low of previous M=N/2 days. Max 5 positions (ranked by 60d return), equal weight 20% slots, remainder cash. Primary: with BTC>SMA200 filter on new entries. Variant C-nf: no filter.
- S-D Funding carry (LAB-only, delta-neutral PAPER SIM): per asset, $0.5 long spot + $0.5 short perp, earn the Binance public funding (3x per day) on the perp notional; in the position only when trailing 14d mean annualised funding > threshold, threshold in {0%,5%,10%}. Primary: BTC+ETH. Variant D-top3: plus top 3 by trailing 30d mean funding among the funded candidates. Costs: both legs pay fee+slippage on entry/exit. NO liquidation/margin model, no basis P&L (basis risk ignored): limitation stated.
- S-E Ensemble: per asset held if >= 2 of the 3 strategies (S-A, S-B, S-C primaries at their frozen grid values) hold it; weight = mean of the three strategies' weights for that asset.
- Baselines: BTC buy-and-hold, equal-weight top-20 monthly rebalance, 100% cash.

## Selection rule (design)
Per strategy variant: score(v) = mean Sharpe over v and its adjacent grid values; choose argmax; tie -> middle value. Frozen config (incl. neighbours list) is hashed into the register before the lockbox opens.

## Metrics
CAGR, annualised vol, Sharpe (daily, sqrt(365), rf 0), Sortino, max drawdown, Calmar, turnover, cost drag, exposure %, worst month, per-year returns, regime split (BTC close > SMA200 by 5% = bull, < -5% = bear, else sideways), moving-block bootstrap (block 20 days, 2000 resamples, seed 12) 95% CI for (strategy Sharpe - BTC buy-and-hold Sharpe) and for strategy CAGR.

## PASS (all required, lockbox, baseline costs)
net CAGR > 0; max drawdown <= 0.6 x BTC buy-and-hold max drawdown; Sharpe > BTC buy-and-hold Sharpe; CAGR still > 0 at 2x costs; CAGR > 0 for neighbouring grid values. A PASS whose Sharpe-difference CI includes 0 is labelled "PASS (weak)". INCONCLUSIVE if fewer than 3 years of tradable data or fewer than 20 rebalance/trade events in the lockbox. Otherwise FAIL.

## Multiple testing
Variant count: S-A 6 (3 lookbacks x 2), S-B 4, S-C 6, S-D 6, S-E 1 = 23 strategy configs + 3 baselines. 9 lockbox openings (5 primary + 4 variants). Reported next to every verdict (FDR note: with 9 openings and no correction, 1 false PASS is plausible by chance).
