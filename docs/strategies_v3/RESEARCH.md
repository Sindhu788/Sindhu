# ST0 Step 1 - Research notes for the ten new strategy families

Status: research only. No backtest has been run. No result exists. Nothing here changes the frozen rules in `ST01.md` ... `ST10.md`; those copy MASTER_PLAN_V3_COMPLETE.md section 9 exactly.

Compiled: 2026-11-08, using web search and page fetches from this session.

## How to read this file

- **Access label** on every source:
  - `[OPENED]` - the page was fetched in this session and the notes come from its text (usually an abstract or landing page, not the full paper).
  - `[SEARCH ONLY]` - the URL appeared in web search results and the notes come from the search result summary. The page itself was not opened (fetch timed out, returned 403, or was not attempted). Check before quoting.
- **Evidence label**:
  - `EVIDENCE` - peer-reviewed paper, academic working paper or preprint with a stated method, or research from an exchange / data vendor / asset manager.
  - `IDEA` - blog post, forum post, vendor indicator page, TradingView script, video, or a practitioner article without a reported test. Ideas are not evidence.
- No citation in this file is invented. Where a family has no reliable direct source, that is stated.
- Important general caveat: almost none of the sources test **exactly** the SINDHU rule. Most support the general family (trend, momentum, reversal, volatility scaling) on different markets, periods or frequencies. That is why the pre-registration, cost model, benchmarks, FDR and lockbox matter.

## Summary table

| ID | Family | Sources recorded | Of which EVIDENCE | Direct test of this exact rule in crypto? |
|---|---|---|---|---|
| ST1 | BTC 200-day MA regime filter | 4 | 3 | No (MA rules on BTC are tested; the 200-day + buffer + ATR trail is not) |
| ST2 | Cross-sectional momentum weekly | 3 | 3 | Partly (weekly long-short factor, not long-only top-K with BTC filter) |
| ST3 | RSI(2) mean reversion in uptrend | 4 | 2 | No (reversal evidence in crypto is daily cross-sectional; RSI(2) source is equities practitioner) |
| ST4 | Bollinger squeeze breakout 4h | 2 | 0 | No - **SOURCES NOT VERIFIED** as evidence (ideas only) |
| ST5 | Supertrend / ATR trailing 4h | 2 | 1 | No - only indirect (crypto trend-following with trailing exits, ATR trailing stop definition) |
| ST6 | BTC+ETH volatility targeting | 3 | 3 | No (vol targeting evidence is equities/multi-asset; crypto only as part of a trend system) |
| ST7 | Trend pullback 1h->15m->1m | 0 | 0 | **SOURCES NOT VERIFIED** |
| ST8 | Session open-range breakout 15m | 4 | 3 | No (ORB evidence is US equities; crypto evidence is on intraday seasonality / momentum, not ORB) |
| ST9 | Relative strength vs BTC | 2 | 2 | No - only indirect; treat as close to **SOURCES NOT VERIFIED** for the exact rule |
| ST10 | VWAP reversion 15m | 2 | 1 | No (15m reversal in crypto measured; VWAP-band fade not tested) |

---

## ST1. BTC 200-day moving-average regime filter

1. **Detzel, Liu, Strauss, Zhou, Zhu - "Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals", Financial Management 50(1), 2021, pp. 107-137.** `EVIDENCE` `[SEARCH ONLY]`
   - URL: https://ideas.repec.org/a/bla/finmgt/v50y2021i1p107-137.html (also https://econpapers.repec.org/RePEc:bla:finmgt:v:50:y:2021:i:1:p:107-137)
   - Rules: ratios of price to moving average used as predictors; trading strategies based on those ratios. Earlier working version tested 5- to 100-day simple moving averages.
   - Market / period: daily Bitcoin returns (working-paper version 2010-2017), plus small/young stocks and dotcom-era NASDAQ stocks.
   - Findings: price-to-MA ratios forecast daily Bitcoin returns in and out of sample; reported alpha and Sharpe gains versus buy-and-hold.
   - Costs / failure modes: per a secondary summary (CXO Advisory, https://www.cxoadvisory.com/currency-trading/timing-bitcoin-with-smas/ `[SEARCH ONLY]`), the working-paper returns were gross, and Bitcoin trading frictions could exceed the breakeven frictions. Note: it tests up to 100-day MAs, not 150-250.
2. **Hudson and Urquhart - "Technical trading and cryptocurrencies", Annals of Operations Research (2019 online / 2021).** `EVIDENCE` `[SEARCH ONLY]` (Springer page fetch timed out; Hull repository returned 403)
   - URL: https://link.springer.com/article/10.1007/s10479-019-03357-1
   - Rules: about 15,000 technical rules from five families (filter rules, moving averages, support/resistance, channel breakouts, on-balance volume).
   - Market / period: Bitcoin and other major cryptocurrencies (exact period not confirmed in this session).
   - Costs: breakeven transaction costs reported as substantially higher than typical crypto costs.
   - Failure mode: **no predictability for Bitcoin in the out-of-sample period**, though predictability remained in other cryptocurrencies. This is a direct warning for a BTC-led MA rule.
3. **Deprez and Frommel - "Are simple technical trading rules profitable in bitcoin markets?", International Review of Economics & Finance 93 (2024), pp. 858-874.** `EVIDENCE` `[SEARCH ONLY]` (page fetch timed out)
   - URL: https://econpapers.repec.org/RePEc:eee:reveco:v:93:y:2024:i:pb:p:858-874
   - Rules: 75,360 rules across six classes; selected portfolios then tested out of sample; accounts for transaction costs and data snooping.
   - Market: bitcoin.
   - Findings: simple rules can beat buy-and-hold out of sample, mainly on a risk-return basis.
   - Failure modes: data mining across tens of thousands of rules is the central risk the authors control for - same problem SINDHU's FDR step addresses.
4. **Ecoinometrics - "trading momentum" Substack post.** `IDEA` `[SEARCH ONLY]`
   - URL: https://ecoinometrics.substack.com/p/ecoinometrics-trading-momentum
   - Rule stated: buy when the daily close crosses above the 200-day MA; liquidate when it closes back below. Author concedes it is probably not the best backtested result. No formal test reported in the snippet. Idea only.

Context (not counted): TradingView post noting BTC spent most of the last two bear markets below the 200-day SMA (https://my.tradingview.com/chart/BTCUSD/3MCR4Z3m-Unveiling-Crypto-Market-Insights-200d-Simple-Moving-Average) - descriptive, `IDEA`.

---

## ST2. Cross-sectional momentum, weekly rebalance

1. **Liu, Tsyvinski, Wu - "Common Risk Factors in Cryptocurrency", NBER WP 25882 (2019); Journal of Finance 77(2), 2022, pp. 1133-1177.** `EVIDENCE` `[OPENED]` (NBER landing page / abstract only)
   - URL: https://www.nber.org/papers/w25882 (PDF: https://www.nber.org/papers/w25882.pdf; SSRN: https://papers.ssrn.com/abstract=3379131)
   - Rules: cryptocurrency versions of stock-market factors; long-short strategies; a three-factor model (market, size, momentum) captures cross-sectional expected returns. Momentum lookback and rebalance details are in the full paper (not read here; the paper is commonly described as using weekly returns).
   - Market / period: cross-section of cryptocurrencies, roughly 2014-2018 (period not confirmed from the page opened).
   - Costs / failure modes: per a secondary summary (Alpha Architect, https://alphaarchitect.com/2022/06/factors-investing-in-cryptocurrency `[SEARCH ONLY]`), returns are gross, shorting many coins is infeasible or costly, and momentum loadings are transient. SINDHU is long-only, so only the long leg is relevant.
2. **Liu and Tsyvinski - "Risks and Returns of Cryptocurrency", Review of Financial Studies 34(6), 2021, pp. 2689-2727 (NBER WP 24877).** `EVIDENCE` `[SEARCH ONLY]`
   - URL: https://www.nber.org/system/files/working_papers/w24877/w24877.pdf (SSRN: https://papers.ssrn.com/abstract=3226806)
   - Findings: significant **time-series** momentum at daily and weekly frequencies for Bitcoin, Ripple and Ethereum; crypto returns driven by crypto-specific factors (attention, network), not traditional factors.
   - Relevance: supports short-horizon persistence, but it is time-series, not the cross-sectional top-K rule.
3. **Gbadebo (2026) - comparison of time-series and cross-sectional crypto momentum, journal hosted at journals.vu.lt (BATP); exact title not confirmed in this session.** `EVIDENCE` `[SEARCH ONLY]`
   - URL: https://www.journals.vu.lt/BATP/lt/article/download/44540/42590/138419
   - Findings (from search summary): time-series momentum outperformed; **cross-sectional momentum showed higher maximum drawdowns**. Failure mode relevant to ST2.

---

## ST3. Mean reversion inside an uptrend (RSI(2))

1. **StockCharts ChartSchool - ConnorsRSI.** `IDEA` (practitioner documentation, no test reported) `[OPENED]`
   - URL: https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/connorsrsi
   - Rules stated: Connors' earlier RSI(2) strategy used oversold/overbought at 10/90 (5/95 for volatile securities); sample scan for "oversold in uptrend" requires close above the 200-day SMA.
   - Market: US equities (daily). Failure mode stated: RSI(2) "still resulted in more false signals than desired". No costs discussed. Note SINDHU uses a 4h EMA(100) filter and 1h RSI(2) - a different timeframe from the original daily equity setting.
2. **Kozlowski, Puleo, Zhou - "Cryptocurrency return reversals", Applied Economics Letters (2020).** `EVIDENCE` `[OPENED]` (abstract page)
   - URL: https://fairfield.elsevierpure.com/en/publications/cryptocurrency-return-reversals/
   - Rules: cross-sectional reversal (buy past losers) at daily, weekly and monthly rebalancing.
   - Market / period: about 200 cryptocurrencies, 2015-2019; effect present in both halves and in high and low implied-volatility regimes.
   - Costs / failure modes: abstract does not address transaction costs; effect strongest in **smaller, less liquid** coins; attributed partly to liquidity provision. SINDHU's top-20 universe is the liquid end, where the effect is likely weaker.
3. **"Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets", International Review of Financial Analysis (2021).** `EVIDENCE` `[SEARCH ONLY]` (fetched page was empty)
   - URL: https://aminer.org/pub/628d19b35aee126c0f369100/up-or-down-short-term-reversal-momentum-and-liquidity-effects-in-cryptocurrency
   - Findings (search summary): daily data on more than 3,600 coins; low prior-day returns outperform, driven by illiquidity; **the largest, most tradeable coins show daily momentum instead of reversal**. Direct failure-mode warning for ST3 on a top-20 universe.
4. **Kellner and Maltritz - "A broad analysis of short-term overreactions in the market for cryptocurrencies", Journal of Economic Studies (2021/2022).** `EVIDENCE` `[SEARCH ONLY]`
   - URL: https://emerald.com/insight/content/doi/10.1108/JES-09-2021-0488/full/pdf (RePEc: https://econpapers.repec.org/RePEc:eme:jespps:jes-09-2021-0488)
   - Findings (search summary): overreactions after large abnormal moves, with a magnitude effect (bigger moves, larger subsequent inefficiency). Costs not confirmed.

Ideas only (not evidence): MQL5 article "Day Trading Larry Connors RSI2 Mean-Reversion Strategies" https://www.mql5.com/en/articles/17636 (rules: RSI2 < 5, close > 200-period MA, exit on close > 5-day SMA); LuxAlgo RSI(2) concept page https://www.luxalgo.com/library/concept/rsi-2/ (states results are sample-specific; no reliable published win rate across markets). Primary source is the Connors & Alvarez book (2008), not opened here.

---

## ST4. Volatility squeeze breakout (4h)

**SOURCES NOT VERIFIED** - no academic, exchange or data-vendor study testing a Bollinger BandWidth squeeze breakout (on crypto or elsewhere) was found. Only practitioner ideas:

1. **StockCharts Insider - "How To Spot a Stock That's Wound Tight and Ready to Break (Part 1)".** `IDEA` `[OPENED]`
   - URL: https://articles.stockcharts.com/article/stockcharts-insider-how-to-spot-a-stock-thats-wound-tight-and-ready-to-break-part-1
   - Rules stated: Bollinger(20, 2); squeeze when BandWidth is near the bottom of its six-month range (scan uses band width / close < 0.04); confirm breakouts with volume or momentum indicators. Market: US stocks/ETFs, daily. **No backtest given.**
   - Failure mode stated: "head fakes" (break one way, reverse the other); without confirmation a breakout is a guess.
2. **FXCM insight - "Bitcoin's low volatility reading may be forewarning a significant move".** `IDEA` `[SEARCH ONLY]`
   - URL: https://www.fxcm.com/au/insights/bitcoins-low-volatility-reading-may-be-forwarning-a-significant-move/
   - Point: squeezes precede volatility expansion but say little about direction. Separate news commentary (Cointelegraph, https://cointelegraph.com/news/bitcoin-bollinger-bands-tightest-in-history-calm-before-the-storm-say-analysts `[SEARCH ONLY]`) quotes a Glassnode researcher arguing narrowing BTC bands partly reflect a structural decline in volatility, with no predictive value.

Indirect evidence: Hudson and Urquhart (see ST1) include a channel-breakout family; it does not test BandWidth squeezes.

---

## ST5. Supertrend / ATR trailing trend (4h)

No peer-reviewed or independent study of Supertrend on crypto was found. Indirect sources:

1. **Zarattini, Pagani, Barbon - "Catching Crypto Trends: A Tactical Approach for Bitcoin and Altcoins", Swiss Finance Institute Research Paper 25-80 (2025).** `EVIDENCE` (working paper) `[OPENED]` (author landing page)
   - URL: https://concretumgroup.com/catching-crypto-trends-a-tactical-approach-for-bitcoin-and-altcoins/ (RePEc: https://ideas.repec.org/p/chf/rpseri/rp2580.html)
   - Rules: ensemble of Donchian-channel trend models with different lookbacks, volatility-based sizing, rotational portfolio of the top 20 most liquid coins, long-only (per search summaries; backtest Jan 2015 - Mar 2025 per CXO / QuantifiedStrategies summaries, `[SEARCH ONLY]`).
   - Results claimed: net Sharpe above 1.5, annualized alpha 10.8 % versus Bitcoin. Fee and slippage assumptions not stated on the page; no failure modes stated on the page.
   - Relevance: supports long-only crypto trend-following on a liquid top-20 universe in general, not Supertrend specifically.
2. **StockCharts mailbag - "What indicator can I use to set a trailing stop loss".** `IDEA` (practitioner documentation) `[SEARCH ONLY]`
   - URL: https://stockcharts.com/articles/mailbag/2014/08/what-indicator-can-i-use-to-set-a-trailing-stop-loss--wvideo.html
   - Rule stated: Chandelier Exit (long) = 22-day high - 3 x ATR(22); an ATR-distance trailing stop. Definition only, no test.

Ideas only: TradingView Supertrend strategy scripts (e.g. https://www.tradingview.com/script/8QXGsO4U/) - self-reported backtests, authors themselves warn of overfitting.

---

## ST6. BTC and ETH volatility-targeted allocation

1. **Moreira and Muir - "Volatility-Managed Portfolios", NBER WP 22208 (2016); Journal of Finance (2017).** `EVIDENCE` `[OPENED]` (NBER abstract)
   - URL: https://www.nber.org/papers/w22208 (published version PDF: https://amoreira2.github.io/alan-moreira.github.io/VolPortfolios_published.pdf `[SEARCH ONLY]`)
   - Rule: scale exposure down when recent realized volatility is high (published version scales by inverse of prior month's realized variance, per search summary).
   - Markets: US equity factors (market, value, momentum, profitability, ROE, investment) and currency carry.
   - Findings: higher Sharpe ratios and alphas. Abstract does not discuss costs or leverage limits. Not crypto.
2. **Harvey, Hoyle, Korgaonkar, Rattray, Sargaison, Van Hemert - "The Impact of Volatility Targeting", Journal of Portfolio Management 45(1), 2018, pp. 14-33.** `EVIDENCE` (asset-manager research, Man Group) `[SEARCH ONLY]`
   - URL: https://scholars.duke.edu/publication/1370354 (summary: https://quantpedia.com/the-impact-of-volatility-targeting-on-equities-bonds-commodities-and-currencies)
   - Findings: Sharpe benefit of volatility targeting appears for **risk assets** (equities, credit), little for bonds, currencies, commodities; volatility targeting reduces the likelihood of extreme negative returns and lowers drawdowns.
   - Relevance: BTC/ETH behave like risk assets, but they were not in this study.
3. **Turnover cost of volatility targeting - arXiv 2212.07288.** `EVIDENCE` (preprint) `[SEARCH ONLY]`
   - URL: https://arxiv.org/pdf/2212.07288
   - Point (search summary): volatility-managed strategies can be costly due to turnover; smoothing the volatility forecast reduces cost. Relevant failure mode: weekly rebalancing of f pays fees and slippage each time.

Crypto-specific: Zarattini et al. (ST5 source 1) use volatility-based sizing inside a crypto trend system. Ideas only: Medium post "Volatility Management for Cryptocurrency HODLers" https://medium.com/coinmonks/whats-vol-got-to-do-with-it-886b57c2d762 (author flags a small sample).

---

## ST7. Trend pullback with multi-timeframe entry (1h -> 15m -> 1m)

**SOURCES NOT VERIFIED.** No academic, exchange or data-vendor study of multi-timeframe moving-average pullback entries was found. Search results were vendor indicators, TradingView scripts and blog guides with self-reported or anecdotal results (for example https://liquidityfinder.com/news/multi-timeframe-moving-average-strategy-how-to-spot-high-probability-pullback-trades-a63dc - `IDEA` `[SEARCH ONLY]`, describes the three-layer method with no test). The spec in ST07.md is used as it stands.

Related, indirect point (not counted as a source for this family): the arXiv 15-minute reversal study under ST10 reports that a gross short-horizon edge of about 1.3 bp per trade is far below a 5 bp round-trip cost. SINDHU's round trip is at least 0.30 % (0.1 % fee x 2 + 0.05 % slippage x 2), so a small-move intraday strategy like ST7 faces a high cost hurdle.

---

## ST8. Session open-range breakout (15m)

1. **Zarattini, Barbon, Aziz - "A Profitable Day Trading Strategy For The U.S. Equity Market", Swiss Finance Institute Research Paper 24-98.** `EVIDENCE` (working paper) `[OPENED]` (IDEAS abstract)
   - URL: https://ideas.repec.org/p/chf/rpseri/rp2498.html
   - Rules: opening range breakout, focus on 5-minute ORB (15, 30, 60 minute versions compared), restricted to "Stocks in Play" (unusually high activity).
   - Market / period: more than 7,000 US stocks, 2016-2023. Results stated after transaction costs (assumptions not on the page).
   - Relevance: equity cash sessions have a real open; crypto trades 24/7, so the "session open" is a convention.
2. **Independent replication - "The opening-range breakout paper, replicated on five indices: gross reproduced, net zero" (MQL5 blog).** `IDEA` (blog, but reports a stated test) `[OPENED]`
   - URL: https://www.mql5.com/en/blogs/post/776235
   - Replicates Zarattini & Aziz "Can Day Trading Really Be Profitable?" (SSRN 4416622) on NQ, SPX, Dow, DAX, FTSE CFDs, 2015-06/2026.
   - Costs / failure modes: gross edge reproduced, **net of spread and slippage no market distinguishable from zero**, four of five negative; negative in 2015-2017; no market significantly positive net in 2021-2026. Labelled IDEA because it is a blog, but it is the clearest cost warning for this family.
3. **Shen, Urquhart, Wang - "Bitcoin intraday time series momentum", Financial Review 57(2), 2022, pp. 319-344.** `EVIDENCE` `[OPENED]` (abstract page)
   - URL: https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/
   - Rule: using volume to define trading time, the first half-hour return predicts the last half-hour return.
   - Findings: economic gains in market timing; strongest when volume or volatility is high and during downturns; driven by liquidity provision. Costs not discussed in the abstract. Supports intraday continuation in BTC, but not an open-range breakout rule.
4. **Wang, Liu, Hsu - intraday periodicity of Bitcoin volume and volatility, Finance Research Letters 34 (2020).** `EVIDENCE` `[SEARCH ONLY]` (fetch failed)
   - URL: https://ideas.repec.org/a/eee/finlet/v34y2020ics1544612319301904.html
   - Findings (search summary): Bitstamp hourly data; volume and volatility highest in European and US stock trading hours; **Asian market openings barely move volume** and affect volatility only slightly. Relevant to the "all three sessions vs London+NY only" grid dimension.

Also found, not counted: Baur, Cahill, Godfrey, Liu, Finance Research Letters 31 (2019) https://econpapers.repec.org/RePEc:eee:finlet:v:31:y:2019:i:c:p:78-92 `[SEARCH ONLY]` - time-of-day return anomalies that **did not persist over time** (failure mode); NYDIG geographic return note https://nydig.com/research/a-look-at-geographic-drivers-of-returns `[SEARCH ONLY]`.

---

## ST9. Relative strength versus BTC

No study testing "coin/BTC ratio breakout" was found. Indirect evidence only; for the exact rule treat as **SOURCES NOT VERIFIED**.

1. **Kakushadze and Yu - "Altcoin-Bitcoin Arbitrage", Bulletin of Applied Economics 6(1), 2019, pp. 87-110 (arXiv 1903.06033).** `EVIDENCE` `[OPENED]` (arXiv abstract)
   - URL: https://arxiv.org/abs/1903.06033
   - Finding: a statistical-arbitrage alpha from "a mean-reversion effect driven by the leading momentum factor" in cryptoasset returns, significant for a subset of coins; liquidity considerations discussed. Note: this points to **mean reversion** in the altcoin-vs-BTC relation, which is the opposite direction of the ST9 hypothesis. Costs and period not on the abstract page.
2. **Liu, Tsyvinski, Wu (see ST2 source 1).** `EVIDENCE` - cross-sectional momentum in crypto; relative strength vs BTC is a related, two-asset form of the same idea. Indirect.

Ideas only: TradingView "Altcoin Strength Ranker - BTC Dominance" (https://vn.tradingview.com/script/iObLvoek/) and "Strength Relative to BTC" scripts; CoinDesk sector-rotation relative-rotation-graph article (https://hotfix.coindesk.com/markets/2024/06/18/xrp-link-eth-stand-out-relative-to-btc-in-sector-rotation-analysis-doge-struggles). No tests.

---

## ST10. VWAP reversion (15m)

1. **Kitron and Wengrowicz - "Short-horizon mean reversion in cryptocurrency markets: a matched cross-market measurement", arXiv 2608.21888 (Aug 2026, preprint, not peer-reviewed).** `EVIDENCE` (preprint) `[OPENED]` (arXiv abstract)
   - URL: https://arxiv.org/abs/2608.21888
   - Rules / method: 15-minute bars; betting against the previous candle; strictly out-of-sample protocol, permutation null, frozen six-month holdout.
   - Market / period: 183 Binance pairs vs 187 US stocks/ETFs; reversal significant in every focal coin-year since 2021.
   - Costs / failure modes: **gross edge peaks near 1.3 bp per trade versus a 5 bp round-trip cost - detectable but not tradable after costs.** SINDHU's minimum round trip is 30 bp, so ST10 needs a much larger per-trade move than the average 15m reversal.
2. **Zarattini and Aziz - "VWAP: The Holy Grail for Day Trading Systems", SSRN 4631351 (2023).** `EVIDENCE` (working paper) `[SEARCH ONLY]`
   - Found via search summary of a QuantConnect reproduction page; the SSRN URL itself was not opened, so it is listed by SSRN ID only: SSRN 4631351.
   - Rule: VWAP **crossover trend-following** on QQQ, 2018-2023 (Sharpe about 2.1 claimed). Relevance: it uses VWAP in the **opposite** sense (trend, not fade); a reminder that the VWAP-band fade has no direct support here.

Indirect: "On the Intraday Behavior of Bitcoin", Ledger (https://ledger.pitt.edu/ojs/ledger/article/view/213) `[SEARCH ONLY]` - negative first-order autocorrelation at 1-4 hour horizons, stronger reversals after larger moves. Not counted as a VWAP source.

Ideas only: StockSharp VWAP reversion / VWAP bounce strategy pages (e.g. https://stocksharp.com/store/strategies.0235_vwap_mean_reversion/) - vendor code, state the method works best in range-bound markets; commentary that fading in strong trends (e.g. BTC 2021) lost money.

---

## Cross-family lessons from the sources (to inform reading of results, not to change rules)

1. Gross edges in the literature are often reported before realistic costs; replications net of spread and slippage frequently go to zero (ST8, ST10).
2. Reversal effects in crypto concentrate in small, illiquid coins; the liquid top coins can show momentum instead (ST3, ST10).
3. Bitcoin-specific out-of-sample predictability from technical rules is contested (ST1, Hudson & Urquhart vs Detzel et al. and Deprez & Frommel).
4. Volatility targeting mostly improves drawdown and tail risk on risk assets, and its turnover costs money (ST6).
5. Large rule searches create false discoveries; every SINDHU grid point is counted in the FDR register (41 new + 44 old = 85).
