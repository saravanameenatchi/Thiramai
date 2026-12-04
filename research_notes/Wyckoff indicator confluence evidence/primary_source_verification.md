# Primary-source verification of key figures (Wyckoff + indicator evidence review)

Checked 2026-12-03. **What was reachable:** arxiv.org (abstract, HTML full text and PDF of 2403.18839), chartschool.stockcharts.com, www.wyckoffanalytics.com, www.cxoadvisory.com (incl. its WordPress REST API), github (through the `gh` CLI).
**What was blocked:**
- **papers.ssrn.com** returned HTTP 403 every time: a Cloudflare page titled "Just a moment..." or "Content Blocked". It failed on 11 abstract pages, and again on the retry after 30 s. The WebFetch tool could not resolve the host at all.
- **alphaarchitect.com** returned the same Cloudflare "Just a moment..." challenge.
- **quantpedia.com** has no WordPress REST search ("rest_no_route"). Its HTML search was not useful.
- **arXiv** does not host any of the finance papers in claims 1–16 (searches for stop-loss, deflated Sharpe, backtest overfitting, momentum crashes, volatility-managed and the author names found nothing relevant).

**What this means:** none of the academic claims (1–16) could be checked against an SSRN or publisher abstract in this session. Where CXO Advisory has a detailed summary of the paper, it is cited below as SECONDARY corroboration and labelled so. Anything marked "recollection" is the researcher's memory of the abstract. It is NOT verified and should not be quoted as checked. To fully close claims 1–16, the network needs a route to SSRN that is not Cloudflare-challenged, or to the publisher and author sites (onlinelibrary.wiley.com, sciencedirect.com, nber.org, alo.mit.edu, davidhbailey.com, people.duke.edu). Probing those hosts was refused by the session's permission policy.

## Claims 1–16: academic figures (status per claim)

### Takeaway
None of claims 1–16 could be VERIFIED from a primary source, because SSRN and Alpha Architect are behind Cloudflare and the papers are not on arXiv. Secondary CXO Advisory summaries agree with claim 7 (McLean & Pontiff 26%/58%, exactly), claim 12 (Fang, Jacobsen & Qin: Bollinger Band profits gone after 2001) and the headline of claim 9 (Moreira & Muir). Claim 16 needs a wording fix: Faber's rule is a monthly 10-month SMA, and CXO's summary of a 2025 follow-up describes it as a 200-day SMA.

### Cited Findings
- **1. Kaminski & Lo (2014), "When do stop-loss rules stop losses?"**: UNVERIFIABLE. The SSRN abstract 968338 was 403 (Cloudflare) at https://papers.ssrn.com/sol3/papers.cfm?abstract_id=968338. No arXiv copy exists, and CXO search found no summary. (Recollection only: the abstract says stop-loss lowers expected return under a random walk, adds value under momentum/regime switching, and reports +50–100 bp/month during stop-out periods for 1950–2004. This matches the claim but is not verified.)
- **2. Lo & Remorov (2017, J. Financial Markets)**: UNVERIFIABLE. SSRN is blocked and the paper is not on arXiv. The claim's wording ("tight stops underperform buy-and-hold on individual stocks mainly due to costs") should stay unquoted until the abstract is checked.
- **3. Han, Zhou & Zhu, "Taming Momentum Crashes: A Simple Stop-Loss Strategy"**: UNVERIFIABLE. SSRN 2407199 was 403 at https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2407199 and CXO search found no summary. The −49.79%→−11.36% (EW) and −65.34%→−23.69% (VW) figures could not be checked against the primary source.
- **4. Bessembinder (2018, JFE), "Do stocks outperform Treasury bills?"**: UNVERIFIABLE from primary (SSRN 2900447 was 403). CXO has related posts ("Cumulative Outcomes for All U.S. Common Stocks", https://www.cxoadvisory.com/equity-premium/cumulative-outcomes-for-all-u-s-common-stocks/), but the text pulled did not contain the 4% or T-bill statements. (Recollection: "4% of listed companies explain the net wealth creation"; about 42.6% of stocks have lifetime buy-and-hold returns above one-month T-bills, so about 57–58% underperform. Not verified.)
- **5. Harvey, Liu & Zhu (2016, RFS)**: UNVERIFIABLE from primary (SSRN 2249314 was 403). (Recollection: the abstract cites 316 factors and says a new factor needs a t-stat above 3.0. Not verified.)
- **6. Bailey & López de Prado (2014), Deflated Sharpe Ratio**: inputs CORROBORATED (secondary).
  - CXO summary of the July 2014 version: DSR "accounts for both non-normality and data snooping bias". https://www.cxoadvisory.com/big-ideas/sharper-sharpe-ratio/
  - CXO summary of López de Prado: "In addition to return average and standard deviation, DSR considers non-normality of returns, length of the training sample, number of independent trials and intensity of data snooping". https://www.cxoadvisory.com/big-ideas/10-steps-to-becoming-a-better-quant/
  - The exact formula could not be fetched (SSRN 2460551 was 403). The definition of the Probability of Backtest Overfitting (SSRN 2326253) is UNVERIFIABLE (403).
- **7. McLean & Pontiff (2016, JF)**: VERIFIED (secondary; exact match).
  - CXO: "Average gross monthly hedge portfolio return is 0.40% (26% lower than in-sample)" for end-of-sample to publication.
  - CXO: "0.26% (58% lower than in-sample, suggesting a 32% decline due to post-publication trading)" from publication to 2013.
  - CXO also gives 97 predictors, with 12 of 97 failing to reach the claimed significance in-sample.
  - Source: https://www.cxoadvisory.com/big-ideas/effects-of-market-adaptation/. Primary SSRN 2156623 was 403.
- **8. Sullivan, Timmermann & White (1999, JF)**: UNVERIFIABLE. It is a JF paper that is not on SSRN or arXiv, and the publisher host could not be reached. (Recollection: a universe of about 7,846 rules on the DJIA; the best in-sample rule shows no significant out-of-sample performance in 1987–96 once data snooping is accounted for. Not verified.)
- **9a. Moreira & Muir (2017, JF)**: CORROBORATED (secondary). CXO summary:
  - "large gross alphas and boosts gross Sharpe ratios by 50% to 100% over buy-and-hold"
  - market factor "gross annualized alpha 4.86% with beta only 0.6"
  - momentum "12.5%"
  - "Breakeven trading frictions range from 0.56% and 0.84% ... to 1.83%"
  - Source: https://www.cxoadvisory.com/volatility-effects/varying-risk-inversely-with-recentexpected-volatility/
- **9b. Cederburg, O'Doherty, Wang & Yan (2020, JFE)**: UNVERIFIABLE (SSRN blocked, no CXO summary found). The "103 strategies" figure and the claim that real-time versions underperform are unverified here, although they match the researcher's recollection.
- **10. Daniel & Moskowitz (2016, JFE), "Momentum crashes"**: UNVERIFIABLE (SSRN 2371227 was 403). Treat the Sharpe ~1.19 for the dynamic strategy as unverified. (Recollection: the abstract says the dynamic strategy "approximately doubles the alpha and Sharpe ratio of a static momentum strategy". A per-table Sharpe needs the PDF.)
- **11. George & Hwang (2004, JF), 52-week high**: UNVERIFIABLE. The publisher could not be reached and CXO search returned only unrelated 52-week-high posts.
- **12. Fang, Jacobsen & Qin, "Popularity versus Profitability: Evidence from Bollinger Bands"**: CORROBORATED (secondary; August 2014 SSRN version), with a nuance.
  - Volatility-breakout signals on 14 indexes give an average daily buy-minus-sell spread of 0.45% before 1983, 0.30% in 1983–2001, and "0.00%" after 2001. After 2001 the strategy is predictive "for only two indexes".
  - On the S&P 500 it "works well on a net basis for nearly 60 years up to the mid-1980s, but annual returns thereafter are mostly negative".
  - Source: https://www.cxoadvisory.com/big-ideas/when-bollinger-bands-snapped/
  - Nuance: the decay is tied to the 1983 introduction and to the rise in popularity (first US news article in 1993, growth to 2001). It is not strictly "post-publication" of an academic paper.
- **13. Martineau (2022), "Rest in Peace Post-Earnings Announcement Drift"**: UNVERIFIABLE (SSRN 3111607 was 403, no CXO hit).
- **14. Gervais, Kaniel & Mingelgrin (2001); Lee & Swaminathan (2000)**: UNVERIFIABLE. These are JF papers, the publisher could not be reached, and there were no CXO hits.
- **15. Osler (2003, JF), "Currency orders and exchange-rate dynamics"**: UNVERIFIABLE. JF and NY Fed hosts are not on the allowlist.
- **16. Faber (2007), "A Quantitative Approach to Tactical Asset Allocation"**: performance figures UNVERIFIABLE (SSRN 962461 was 403).
  - CXO (summarising Zarattini 2025) describes the strategy as covering 1972–2005, with 20% in each of the S&P 500, MSCI EAFE, US 10-year Treasuries, GSCI and NAREIT, held when each index is above its 200-day SMA and otherwise moved to T-bills. Published in J. Wealth Management in 2007.
  - Source: https://www.cxoadvisory.com/strategic-allocation/extension-of-a-quantitative-approach-to-tactical-asset-allocation/
  - Faber's own paper uses a monthly 10-month SMA. CXO's "200-day" wording is a close daily equivalent, so the review should specify "10-month SMA, checked monthly".

### Inferences
- Claim 7 (26% / 58%) can stay as written. Claim 12 is supported, but should be framed as "decayed after the indicator became popular (post-1983/post-2001)".
- Claims 1, 3, 4, 5, 8, 9b and 10 contain precise numbers that match the researcher's recollection but were not confirmed here. The review should flag them "unverified – from abstract per prior summary" until someone checks them on SSRN.

### Gaps
- Primary SSRN abstracts for every paper: blocked by Cloudflare (403), including on the retry after 30 s.
- JF and JFE publisher pages, NBER, and author PDFs: the hosts are not on the allowlist, and probing them was refused by the session's permission policy.
- The exact DSR formula, the PBO definition, and per-table figures (the Han et al. drawdowns, the Daniel & Moskowitz Sharpe 1.19) need PDF access.

## Claim 17: Canonical Wyckoff definitions (ChartSchool / Wyckoff Analytics)

### Takeaway
VERIFIED. ChartSchool's "The Wyckoff Method: A Tutorial" and the Wyckoff Analytics "Wyckoff Method" page carry near-identical text from the same source. Both define every listed event. The three laws are spelled out explicitly on the Wyckoff Analytics page.

### Cited Findings
Sources: https://chartschool.stockcharts.com/table-of-contents/market-analysis/wyckoff-analysis-articles/the-wyckoff-method-a-tutorial and https://www.wyckoffanalytics.com/wyckoff-method/
- **Three laws** (Wyckoff Analytics):
  - (1) Law of supply and demand: "When demand is greater than supply, prices rise, and when supply is greater than demand, prices fall."
  - (2) Law of cause and effect: "Wyckoff's 'cause' can be measured by the horizontal point count in a Point-and-Figure chart, while the 'effect' is the distance price moves corresponding to the point count."
  - (3) Law of effort versus result: "involves identifying price-volume convergences and divergences to anticipate potential turning points".
- **PSY**: "where large interests begin to unload shares in quantity after a pronounced up-move. Volume expands and price spread widens."
- **BC**: "marked increases in volume and price spread ... heavy or urgent buying by the public being filled by professional interests at prices near a top."
- **AR**: in accumulation, the automatic rally, which "occurs because intense selling pressure has greatly diminished ... The high of this rally will help define the upper boundary of an accumulation TR". In distribution it is the "automatic reaction".
- **ST**: "price revisits the area of the SC to test the supply/demand balance ... volume and price spread should be significantly diminished ... It is common to have multiple STs."
- **Spring**: "takes price below the low of the TR and then reverses to close within the TR". It is not required: "Accumulation Schematic 1 depicts a spring, while Accumulation Schematic 2 shows a TR without a spring". It occurs in Phase C.
- **SOS**: "a price advance on increasing spread and relatively higher volume. Often a SOS takes place after a spring."
- **LPS**: "the low point of a reaction or pullback after a SOS ... a pullback to support that was formerly resistance, on diminished spread and volume." There "may be more than one LPS".
- **BU / JAC**: BU is "back-up", from Robert Evans's metaphor. The SOS is a "jump across the creek" of resistance, and the "back up to the creek" is profit-taking plus a test for supply. JAC is not a separately defined event on either page; it appears only inside the BU entry.
- **UTAD**: "the distributional counterpart to the spring ... provides a definitive test of new demand after a breakout above TR resistance". It is not required: "Distribution Schematic #1 contains a UTAD, while ... #2 does not."
- **SOW**: "a down-move to (or slightly past) the lower boundary of the TR, usually occurring on increased spread and volume."
- **LPSY**: "After testing support on a SOW, a feeble rally on narrow spread ... LPSYs represent exhaustion of demand and the last waves of large operators' distribution before markdown."
- **Phase D**: "advances (SOSs) on widening price spreads and increasing volume, as well as reactions (LPSs) on smaller spreads and diminished volumes".

### Inferences
- Because the spring and the UTAD are explicitly optional, a detector that requires them will miss valid schematics. The definitions are qualitative: no numeric thresholds for "increased volume" or "narrow spread" appear on either page, so any coded thresholds are the implementer's choice.

### Gaps
- Neither page gives quantitative parameters (lookback, volume multiples) for any event.

## Claim 18: arXiv 2403.18839

### Takeaway
The paper is titled "Long Short-Term Memory Pattern Recognition in Currency Trading" (Jai Pal, single author, dated 2024-02-23). It trains CNN/LSTM classifiers on **synthetically generated** swing-point patterns with random "filler" noise and reports near-perfect test accuracy on that synthetic data. It reports no real-market dataset, no out-of-sample test on real prices and no trading backtest. It is not evidence that Wyckoff detection works on real data.

### Cited Findings
- Abstract: the study detects Wyckoff accumulation "phases of trading range and secondary test" using CNNs and LSTMs. "The creation of training data involves the generation of swing points ... and filler points, introducing noise" (https://arxiv.org/abs/2403.18839).
- Full text: "The model designed to identify the trading range phase yielded ... a test loss of 0.0207 and a test accuracy of 99.34%." The secondary-test model achieved "a test loss of 0.0010 and a test accuracy of 99.98%" (https://arxiv.org/html/2403.18839v1).
- Filler points "are randomly inserted between swing points ... to simulate real-world market conditions" (the same HTML). Pseudocode shows patterns built from `pattern1 = [validity, p1, p2]` plus filler.
- The conclusions make profitability claims ("maximize profitability") but report no returns or backtest (same HTML; text search found no backtest or P&L figures).

### Inferences
- The 99%+ accuracy measures how well the models fit the synthetic generator, not how well they detect patterns in real markets. A review should cite it as weak/illustrative only.

### Gaps
- The paper does not state the size of the generated dataset or the train/test split, beyond the reported test metrics.

## Claim 19: GitHub Wyckoff detection implementations

### Takeaway
No rigorous, academically validated Wyckoff detector was found. The most-starred repositories are LLM/agent screeners or indicator packs. Several high-star "wyckoff" hits are crystallography projects (Wyckoff positions) and are unrelated to trading.

### Cited Findings
Source: `gh search repos wyckoff --sort stars`, run 2026-12-03. Stars and last-push dates are as of that day.

| Repository | Stars | Last push | Language | What it is |
|---|---|---|---|---|
| [YoungCan-Wang/WyckoffTradingAgent](https://github.com/YoungCan-Wang/WyckoffTradingAgent) | 786 | 2026-12-03 | Python | "Open-source Wyckoff trading agent and AI stock screener for volume-price analysis, A-share screening, CLI workflows, and MCP tools" |
| [srlcarlg/srl-ctrader-indicators](https://github.com/srlcarlg/srl-ctrader-indicators) | 100 | 2026-09-05 | C# (cTrader) | Order flow, volume/TPO profile, "Weis & Wyckoff System" |
| [srlcarlg/srl-python-indicators](https://github.com/srlcarlg/srl-python-indicators) | 69 | 2026-01-01 | Python | Python port of the same (Weis waves / Wyckoff) |
| [douchunzhou/Wyckoff-Reader](https://github.com/douchunzhou/Wyckoff-Reader) | 67 | 2026-05-26 | Python | No description |
| [mrhustlex/Trading-Masters-Strategies](https://github.com/mrhustlex/Trading-Masters-Strategies) | 33 | 2026-08-17 | Python | yfinance scanners, including a Wyckoff scanner |
| [Ju571nK/ChartNagari](https://github.com/Ju571nK/ChartNagari) | 30 | 2026-11-24 | Go | "ICT/Wyckoff signal detector — 30+ rules, multi-timeframe" |
| [Eesita/Wyckoff-AI-Assistant](https://github.com/Eesita/Wyckoff-AI-Assistant) | 28 | 2025-04-23 | Python | Transformer Q&A assistant |
| [loopofM/wyckoff-indicator](https://github.com/loopofM/wyckoff-indicator) | 10 | 2024-12-14 | Pine | Marks AMD, BC, SC phases |
| [zslava/wyck](https://github.com/zslava/wyck) | 10 | 2018-07-02 | R | Wyckoff trading project |
| [AlexMGalvez/wyckoff-ai-model](https://github.com/AlexMGalvez/wyckoff-ai-model) | 9 | 2023-03-20 | JS | LSTM time-series pattern recognition |

- Unrelated hits that a "wyckoff" search will surface: SymmetryAdvantage/WyckoffTransformer (34★, ICML 2025 crystal generation), httk/wyckoffdiff (30★), RaymondZhurm/WyCryst (29★), WPEM/CGWGAN.

### Inferences
- None of these repositories was found to publish an out-of-sample validation of its event labels against expert annotation, or a costed backtest. The READMEs were not inspected in depth, so this is a negative finding limited to the descriptions.

### Gaps
- The repository code and READMEs were not audited for which events (Spring, UTAD, SOS and so on) they detect algorithmically, or for any validation. PyPI was not searched within the tool budget.
