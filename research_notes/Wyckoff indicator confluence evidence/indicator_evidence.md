# Empirical evidence for technical-indicator components of a swing-to-position US equity stack

Method note: in this session the hosts papers.ssrn.com, www.nber.org, www.lehigh.edu, www.cxoadvisory.com and bashtage.github.io could not be reached (DNS blocked by the session network). Full-text fetching was abandoned after those failures, so most findings below come from web-search result extracts of the primary papers' abstracts or publisher, author, RePEc and working-paper pages. Figures marked "(secondary)" come from summaries, not from the paper itself. Numbers I recall but could not confirm are listed under Gaps rather than stated as findings.

## 1. Trend/regime filter (200-day MA, 10-month SMA, crosses, TSMOM, BLL/STW, Han-Zhou-Zhu, Zakamulin)

### Takeaway
At the index level, long MA filters (10-month or 200-day) mainly cut volatility and drawdown. They do not raise returns, and the claimed Sharpe gain is fragile: it is concentrated in older data, sensitive to the parameter and the out-of-sample split, and mostly not significant in the post-1987 or second-half samples once data-snooping and costs are accounted for. For individual stocks the evidence base is thin and mostly practitioner work. What exists suggests MA timing on single names (for example the golden cross) underperforms buy-and-hold on return. The academically strongest single-stock trend result is cross-sectional: the Han-Zhou-Zhu trend factor, which uses multi-length MAs to rank stocks, not to time them.

### Cited Findings
- **Faber (10-month SMA).** Hold the S&P 500 when the month-end price is above the 10-month SMA, otherwise cash. Tested on the S&P 500 from 1900, then on other asset classes from 1973 — [Scribd copy of SSRN 962461](https://www.scribd.com/doc/116881446/SSRN-id962461); [Onveston summary](https://onveston.substack.com/p/decades-of-dominance-the-investing).
- Faber split 1901-2008 (secondary, not verified against the paper): US stocks returned about 14.4% annualized with 14.3% volatility when above the MA, versus about 3.0% with 24.2% volatility when below — [Onveston](https://onveston.substack.com/p/decades-of-dominance-the-investing).
- Faber's results are similar for 6-, 8- and 12-month MAs. A 2018 *Journal of Portfolio Management* revisit adds out-of-sample data after 2005 — [Swedroe/ETF.com](https://www.etf.com/sections/index-investor-corner/swedroe-why-financial-trends-persist).
- CXO review (2013): timing beat buy-and-hold on Sharpe for 3- to 12-month MAs, but choosing 10 months may carry material data-snooping bias for US stocks — [CXO Advisory](https://www.cxoadvisory.com/technical-trading/long-term-outperformance-from-trends-defined-by-moving-averages) (search extract; page fetch blocked).
- **Brock, Lakonishok & LeBaron (1992), re-tested by Sullivan, Timmermann & White (1999, *JF* 54(5):1647-1691).** STW expand BLL's 26 rules into a large rule universe applied to 100 years of daily DJIA data and use White's Reality Check bootstrap to adjust for data snooping. They also run BLL's rules on the later 1987-1996 DJIA data — [RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691); [LSE Research Online](https://researchonline.lse.ac.uk/id/eprint/119144); [FMG DP303 PDF](https://www.fmg.ac.uk/sites/default/files/2020-11/dp303.pdf).
- **Zakamulin (real-life performance, *J. Asset Management* 2014).** The reported performance of MA and time-series-momentum timing usually contains a considerable data-mining bias and ignores market frictions. His out-of-sample tests include realistic transaction costs, and the out-of-sample result "depends critically on the choice of a split point" — [Springer](https://link.springer.com/article/10.1057/jam.2014.25); [RePEc](https://econpapers.repec.org/RePEc:pal:assmgt:v:15:y:2014:i:4:d:10.1057_jam.2014.25).
- **Zakamulin ("A Comprehensive Look", 155 years of data).** He finds "no statistically significant evidence that market timing strategies outperformed the market in the second half of our sample". Neither the MA weighting shape nor the out-of-sample estimation scheme improves performance, but the rules "tend to outperform the market in bear states" — [SSRN 2677212 PDF mirror](https://www.smallake.kr/wp-content/uploads/2016/04/SSRN-id2677212.pdf).
- **Han, Zhou & Zhu, "A Trend Factor" (*JFE* 2016, 122(2):352-375).** The factor combines short-, intermediate- and long-horizon MA signals across stocks and goes long the top quintile and short the bottom quintile by expected return. Results (secondary): average return of 1.63% per month, versus 0.79% for short-term reversal, 0.79% for momentum and 0.34% for long-term reversal, over 1930-2014. During the 2008 crisis it earned 0.75% per month while the market lost 2.03% per month — [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:122:y:2016:i:2:p:352-375); [WashU profile](https://profiles.wustl.edu/en/publications/a-trend-factor-any-economic-gains-from-using-information-over-inv/).
- Robustness concern: an Aalto thesis reports the trend factor's 1.69% monthly return falls by more than 0.50% per month once a 1-day skip is imposed. That points to microstructure or short-term-reversal contamination and to implementation cost — [CXO summary via search](https://www.cxoadvisory.com/technical-trading/trend-factor-and-stock-returns).
- **Moskowitz, Ooi & Pedersen (2012, *JFE*), time-series momentum.** Across 58 liquid futures (equity index, currency, commodity, bond), 12-month TSMOM returns are positive for all 58 and significant at 5% for 52. The diversified portfolio's Sharpe is about 1.0 by one secondary estimate (Quantpedia derives 1.31 from a t-stat). The abnormal returns do not appear to be compensation for crash risk — [Pedersen NYU PDF](https://w4.stern.nyu.edu/facdir/lpederse/papers/TimeSeriesMomentum.pdf); [Quantpedia](https://quantpedia.com/strategies/time-series-momentum-effect); [TSMOM slides](https://pages.stern.nyu.edu/~lpederse/papers/TSMOM_Slides.pdf).
- Volatility scaling drives much of the TSMOM alpha: Kim, Tse & Wald find the monthly alpha falls from 1.27% with vol-scaled weights to 0.41% without (secondary) — [Quantpedia](https://quantpedia.com/strategies/time-series-momentum-effect).
- **Neely, Rapach, Tu & Zhou (*Management Science* 2014).** Using 14 technical indicators (MA, momentum, volume-based) on monthly S&P 500 data from 1950:12 to 2011:12, they find statistically and economically significant out-of-sample forecasting of the equity premium. Technical indicators mainly detect the drop in the premium near business-cycle peaks — [St. Louis Fed WP](https://files.stlouisfed.org/files/htdocs/wp/2010/2010-008.pdf); [RePEc](https://econpapers.repec.org/RePEc:inm:ormnsc:v:60:y:2014:i:7:p:1772-1791).
- **Practitioner, index level.** A test of the S&P 500 200-day rule since 1951 found higher risk-adjusted returns but lower price return than buy-and-hold; the gain came from lower volatility and drawdown — [Seeking Alpha](https://seekingalpha.com/article/4020451-s-and-p-500-moving-average-strategies-since-1951-evidence-from-backtesting). StockCharts found 102 of the 200-day crosses on five US indexes over 1994-2018 (more than half) lasted a week or less, i.e. heavy whipsaw — [StockCharts/Arthur Hill](https://articles.stockcharts.com/article/articles-arthurhill-2018-10-systemtrader---testing-and-flirting-with-the-200-day-moving-average/).
- **Practitioner, individual stocks.** A MarketInOut test of the golden cross (50/200) on S&P 500 members over 2001-2026 found 7.1% per year versus 9.0% for an index fund. It calls the cross "a slow trend filter, not a timing tool" — [MarketInOut](https://www.marketinout.com/blog/golden-cross-backtest-us-canada-uk). Stockopedia notes that trading individual shares on the market-index trend incurs transaction costs that "can eat you up" — [Stockopedia](https://stockopedia.com/blog/trend-following-the-uk-stock-market-a-timing-signal-update-965074).

### Inferences
- For a long-only US large-cap book, a 200-day or 10-month filter on the *index* is best justified as drawdown and tail-risk control, not as alpha. Expect lower CAGR in strong bull decades and better outcomes in long bear markets (1929-32, 2000-02, 2008). Zakamulin's "bear states" finding supports this.
- Applying a 200-day filter to *each stock* adds idiosyncratic whipsaw and cost. No peer-reviewed US large-cap study found here shows it improves risk-adjusted returns over buy-and-hold for single names. The cross-sectional use of MAs (Han-Zhou-Zhu) has better academic support than per-stock timing.
- Crossovers (50/200) are a slower, lower-turnover version of the same information as price above the 200-day MA. They do not add new information.

### Gaps
- Not verified (source fetch blocked): STW's exact conclusions. From recall, the best rule's significance survives the Reality Check in the BLL sample but not in the 1987-1996 out-of-sample period or in S&P 500 futures.
- Not verified: Faber's maximum drawdown figures (from recall, roughly -83% buy-and-hold versus roughly -50% timing over 1901-2012 is often quoted).
- No peer-reviewed study was found comparing a 200-day filter on individual US large caps with the same filter on the index. The 50-day-slope filter has no test I could find; it is practitioner lore.
- Moskowitz-Ooi-Pedersen is a futures and index result, not a single-stock result.

## 2. Pullback / mean-reversion entries in an uptrend (RSI(2), RSI(14), short-term reversal, RSI 40-45 "bull range")

### Takeaway
The short-term reversal anomaly is academically established (Jegadeesh 1990 monthly; Lehmann 1990 weekly). It is much weaker in large caps and since 1990, and costs absorb a large share. Some studies still find net profits for large-cap residual or weekly reversal. Connors' RSI(2) has no peer-reviewed test; practitioner replications show a positive but decayed edge on the index and roughly zero net edge across broad single-stock universes. I found no test at all of the Cardwell/Brown RSI "range rules" (RSI holding 40-45 in uptrends). Treat them as untested lore.

### Cited Findings
- Jegadeesh (1990): reversal profits of about 2% per month over 1934-1987 from a prior-month-return strategy. Lehmann (1990): prior-week losers outperform prior-week winners — [Da, Liu & Schaumburg, *Mgmt Sci* 2014, "A Closer Look at the Short-Term Return Reversal"](https://academicweb.nd.edu/~zda/Reversal.pdf); [Huij/Nomura, "Another Look at Trading Costs and Short-Term Reversal Profits"](https://www.nomura.com/events/global-quantitative-equity-conference/resources/upload/joop_huij.pdf).
- Decay and costs: in large US stocks over 1990-2009, several studies find reversal abnormal returns "diminish once transaction costs are taken into account". A standard reversal strategy earns a raw 0.67% per month in a larger-stock sample. Residual (factor-adjusted) reversal limited to large caps after 1990 still yields significant profits net of costs, and some weekly versions earn 30-50 bp per week net — [Huij et al. (EFMA 2011)](https://www.efmaefm.org/0efmameetings/efma%20annual%20meetings/2011-Braga/papers/0259.pdf); [Da et al.](https://academicweb.nd.edu/~zda/Reversal.pdf).
- RSI(2) post-publication on SPY (practitioner, 33 years, with costs): Sharpe fell from 0.97 before Connors' book to 0.68 after, below buy-and-hold's 0.87 over the same years — [EmpiricaLab Substack](https://empiricalab.substack.com/p/connors-rsi2-spy) (non-peer-reviewed).
- RSI(2) on 1,500 US stocks, net of 10 bp per side: optimized in-sample Sharpe 0.35, which does not clear a deflated-Sharpe bar of 0.36, and 0.12 out-of-sample, "eaten by the friction of 8,000 trades" — [Quant4Free](https://quant4free.com/analysis/rsi2-mean-reversion/) (non-peer-reviewed).
- QuantifiedStrategies reports "slight performance decay" over 2015-2025 but a retained edge on the index — [QuantifiedStrategies](https://www.quantifiedstrategies.com/rsi-2-strategy/) (vendor; methodology unclear). Connors' TPS scale-in on Nasdaq futures: 0.78 Sharpe out-of-sample per one replicator — [EdgeLab](https://edgelabtrading.com/blog/connors-rsi2-still-work-nasdaq/) (non-peer-reviewed).
- Across 15,552 SPY and S&P futures backtests, every single extra filter condition tested on RSI(2) reduced annual return — [StatOasis](https://statoasis.com/overfit/research/boost-your-rsi2-strategy-for-sp500-by-48-with-this-volume-filter) (vendor).
- RSI(2) rules as published (buy above the 200-day MA, RSI(2) at 5 or below; exit on a 5-day MA cross) — [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/rsi-2).
- Chong & Ng (2008) tested RSI(14)-type 50-crossover rules on FT30 (see Section 3). That is the closest academic RSI test, and it is not a pullback-in-uptrend design.

### Inferences
- "Buy the dip in an uptrend" is the intersection of two documented effects: a long-horizon trend premium and short-horizon reversal. The academic support for the reversal leg is strongest for liquid large caps on a *residual* (industry/factor-adjusted) basis, not on raw RSI.
- An RSI(14) 40-45 pullback is a slower, smoother cousin of the reversal signal. Expect weaker short-term reversal content than RSI(2) and fewer trades. No independent evidence supports the "bull range" thresholds.

### Gaps
- No peer-reviewed test exists of Connors' RSI(2) or of Cardwell/Brown RSI range rules. Searches returned nothing.
- Recent (2020-2026) academic updates on large-cap reversal decay were not retrieved.

## 3. MACD

### Takeaway
Academic MACD evidence is thin, mostly non-US, and inconsistent across markets. Chong & Ng (2008) found MACD and RSI beat buy-and-hold on FT30 over 1935-1994. A 2014 follow-up by the same authors found the rules "not robust to the choice of market". MACD is mathematically a difference of EMAs, so it is largely redundant with MA-based trend filters, with added lag on the signal line.

### Cited Findings
- Chong & Ng (2008, *Applied Economics Letters*): MACD and RSI rules on FT30 (60 years, July 1935 to January 1994) generate returns above buy-and-hold in most cases — [ResearchGate](https://www.researchgate.net/publication/23546661_Technical_analysis_and_the_London_stock_exchange_Testing_the_MACD_and_RSI_rules_using_the_FT30); [CUHK](https://research.cuhk.edu.hk/en/publications/technical-analysis-and-the-london-stock-exchange-testing-the-macd-2/).
- Chong, Ng & Liew (2014, *JRFM* 7(1)): MACD(12,26,0) and RSI(21,50) produce significant abnormal returns in Milan Comit and S&P/TSX, but "these rules are not robust to the choice of market" — [MDPI/doi](https://doi.org/10.3390/jrfm7010001); [MPRA](https://mpra.ub.uni-muenchen.de/54149/).
- Profitability of MACD and RSI in Australia was tested in a separate paper — [Business Perspectives](https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/6228/imfi_en_2014_04cont_Nor.pdf) (results not extracted).
- Han-Zhou-Zhu's combination of MAs (Section 1) can be viewed as a generalization of MA-difference signals such as MACD — [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:122:y:2016:i:2:p:352-375).

### Inferences
- With a 200-day/50-day MA filter already in place, MACD (12/26 EMA) adds mostly timing at a shorter trend horizon. It largely duplicates price-relative-to-MA information. The tested US evidence for its standalone value is weak.
- Neither 2014 study found cited US large-cap single-stock MACD evidence.

### Gaps
- No peer-reviewed US equity single-stock MACD test with costs was found. MACD's lag versus a plain MA is analytic rather than empirically tested here.

## 4. Volume confirmation (high-volume premium, momentum-volume, OBV, anchored VWAP)

### Takeaway
Volume carries real information in the academic literature. Unusually high volume predicts higher returns over the following month (Gervais-Kaniel-Mingelgrin). Volume conditions momentum: low-volume winners keep trending and high-volume winners reverse sooner (Lee-Swaminathan). Neely et al. include volume (OBV-style) indicators among technical predictors that work out-of-sample for the index. OBV as a standalone stock-picking indicator and anchored VWAP have no peer-reviewed tests that I found. AVWAP is practitioner-only.

### Cited Findings
- Gervais, Kaniel & Mingelgrin (2001, *JF*): stocks with unusually high (low) volume over a day or week tend to appreciate (depreciate) over the following month. This is consistent with a visibility effect and is not explained by return autocorrelation, announcements, market risk or liquidity — [Wiley](https://onlinelibrary.wiley.com/doi/10.1111/0022-1082.00349); [Rodney White Center WP](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9901.pdf).
- Chinese-market replication: a high-minus-low volume portfolio earned 2.08% net cumulative over 30 trading days — [Springer RQFA](https://link.springer.com/article/10.1007/s11156-008-0092-9).
- Lee & Swaminathan (2000, *JF*): past volume predicts the magnitude and persistence of momentum. Momentum reverses over the next five years, and high-volume winners and low-volume losers reverse faster (the "momentum life cycle") — [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/0022-1082.00280); [ScienceDirect follow-up](https://www.sciencedirect.com/science/article/abs/pii/S0927538X07000133).
- Neely et al. (2014): volume-based indicators are among the 14 technical predictors with out-of-sample equity-premium forecasting power on the index — [St. Louis Fed WP](https://files.stlouisfed.org/files/htdocs/wp/2010/2010-008.pdf).

### Inferences
- The Lee-Swaminathan finding cuts against naive "breakout on high volume = confirmation" logic for multi-month holds. High-volume winners are later in the momentum life cycle and reverse sooner. Gervais et al. support a short-horizon (about 1 month) bullish read of a volume spike, especially one not accompanied by extreme price moves.
- Anchored VWAP from earnings dates is a practitioner construct. Its rationale borrows from PEAD (Section 9), which has decayed for large caps.

### Gaps
- Not retrieved: Blume, Easley & O'Hara (1994, *JF*) "Market Statistics and Technical Analysis: The Role of Volume". From recall, it is a theoretical model in which volume conveys information on signal quality, not an empirical trading test.
- No peer-reviewed test of OBV on US single stocks, and no academic test of anchored VWAP, was found. Both are practitioner-only.
- Lee-Swaminathan's exact return spreads were not extracted.

## 5. Bollinger Bands and RSI > 75 overextension as a profit-taking rule

### Takeaway
Bollinger Bands are the clearest documented case of a technical rule decaying with popularity. Fang, Jacobsen & Qin show strong pre-1983 profitability that faded after introduction and "largely disappeared" after the 2001 book, first in the US. Lento et al. find BB rules unprofitable versus buy-and-hold, with contrarian variants better. I found no peer-reviewed test of "sell when RSI > 75" as an exit inside an uptrend. Given the trend and momentum evidence, selling strength early tends to truncate winners.

### Cited Findings
- Fang, Jacobsen & Qin (*JPM* 2017, 43(4):152-159): Bollinger Bands are a natural experiment because they were introduced in 1983. The rule was "extremely profitable" in international markets before introduction; predictive power then decreased and has largely disappeared since the 2001 publication, in the US first — [AUT working paper PDF](https://acfr.aut.ac.nz/__data/assets/pdf_file/0007/29896/100009-Popularity-vs-Profitability-BB-August-Final.pdf); [PM Research](https://pm-research.com/content/iijpracapp/5/4/1.7.full.pdf).
- Lento, Gradojevic & Wright (2007): BB rules "are not profitable" against buy-and-hold, but contrarian BB rules were consistently more profitable — [ResearchGate](https://www.researchgate.net/publication/46527151_Investment_information_content_in_Bollinger_Bands).
- COVID-crash study: BB and trading-range-breakout rules were profitable after costs during the 2020 meltdown. This is a single-regime result — [JRFM 15(5):192](https://doi.org/10.3390/jrfm15050192).
- Taiwan 50 constituents study on BB profitability — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0378437120300078) (results not extracted).

### Inferences
- Upper-band or RSI > 75 exits are mean-reversion signals applied to trend positions. For multi-month holds, the momentum and 52-week-high evidence (Section 7) implies that strength tends to persist at 3-12 month horizons. Overextension exits therefore risk cutting the right tail that drives trend-strategy returns. This is an inference; I found no direct test.

### Gaps
- No peer-reviewed test of RSI > 70/75 as a profit-taking exit on US stocks was found. Treat it as lore.

## 6. VIX as a regime filter; volatility-managed portfolios and critiques

### Takeaway
High VIX predicts *higher* subsequent 12-month S&P 500 returns on average, though with small samples and further drawdowns along the way. Low VIX (below 10) has been followed by weak returns. A "stay out when VIX is high" filter therefore tends to miss rebounds. Moreira & Muir's volatility-scaling (cut exposure after high realized volatility) shows a market alpha of about 4.9% in-sample. Cederburg et al. (2020) show it does not reliably beat unmanaged portfolios out-of-sample across 103 strategies.

### Cited Findings
- Moreira & Muir (*JF* 2017): for the market factor, volatility management gives an alpha of 4.9% (4.86 in the WP table), an appraisal ratio of 0.33, and about a 25% increase in Sharpe (WP: 0.42 to 0.69). Results survive leverage constraints and hold across 20 OECD countries — [published PDF, author site](https://amoreira2.github.io/alan-moreira.github.io/VolPortfolios_published.pdf); [NBER WP PDF](https://www.nber.org/system/files/working_papers/w22208/w22208.pdf) (search extract).
- Cederburg, O'Doherty, Wang & Yan (*JFE* 2020, 138(1):95-117), 103 equity strategies: managed versions outperform in 53 cases and originals in 50. The spanning-regression alphas need ex post optimal weights. Real-time implementable versions "generally earn lower certainty equivalent returns and Sharpe ratios" than unmanaged portfolios, attributed to structural instability — [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117); [Alpha Architect summary](https://alphaarchitect.com/2021/06/17/the-performance-of-volatility-managed-portfolios/).
- Rebuttals: Wang & Yan (2021, *JBF*) find downside-volatility management does better out-of-sample. DeMiguel, Martin-Utrera & Uppal (2024, *JF*) report a conditional multifactor version that outperforms out-of-sample net of costs — [LBS PDF of DeMiguel et al.](https://lbsresearch.london.edu/id/eprint/3716/1/The%20Journal%20of%20Finance%20-%202024%20-%20DeMIGUEL%20-%20A%20Multifactor%20Perspective%20on%20Volatility%E2%80%90Managed%20Portfolios.pdf).
- VIX level versus forward returns (practitioner data, 1990-2026):
  - After a VIX close of 30-40, the S&P 500 averaged +18% over the next year, positive 84% of the time — [ChartingLens](https://chartinglens.com/blog/vix-levels-stock-market-returns).
  - After a VIX of 40 or more, the index was higher a year later 96% of the time, but returns over the next weeks were poor — [JorgAI](https://jorgai.com/blog/vix-explained-what-every-vix-level-has-meant-for-the-sp-500-since-1990).
  - Cboe (1990-2021): average 1-year return of 23% after VIX > 30 and 33% after VIX > 40 — [Cboe](https://www.cboe.com/insights/posts/embracing-and-harnessing-volatility-feeling-confident-in-your-strategy/).
  - VIX below 10 was followed by 5.9% average returns, positive 69.1% of the time. The weakest zone was VIX about 22-26 — [StoneX](https://www.stonex.com/en/insights/the-vix-goldilocks-zone-what-volatility-can-tell-us-about-future-sandp-500-returns/).
  - Only 12 fresh VIX > 40 episodes occurred between 1990 and 2026 — [finlab](https://finlab.finance/en/blog/vix-us-stock-crash-investing-python).
  - Further drawdowns averaging 9.9% followed volatility events within 12 months — [POEMS](https://www.poems.com.sg/stock-research/technical-analysis/sp-500-forward-returns-following-vix-spike-stronger-rebounds-when-above-30/).

### Inferences
- VIX works better as a position-sizing or risk-budget input (vol targeting) than as a binary "no new longs above X" gate. A binary gate is contrary to the forward-return evidence at 12-month horizons. For swing horizons (weeks), high VIX coincides with worse near-term paths, so a gate can reduce drawdown at the cost of missing rebounds.
- Volatility scaling's out-of-sample benefit on the market portfolio alone is contested. Its clearer value is lowering crash exposure for momentum-type strategies (Section 7).

### Gaps
- No peer-reviewed paper on VIX *level* thresholds as a long-only timing filter was retrieved. The VIX-bucket statistics are practitioner-only, with overlapping samples.

## 7. Momentum literature for multi-month holds (Jegadeesh-Titman, 52-week high, momentum crashes)

### Takeaway
Cross-sectional 3-12 month momentum is among the most robust anomalies: about 1% per month in Jegadeesh-Titman over 1965-1989, and as much as 1.49% per month by one citing paper. It is subject to severe, partly forecastable crashes after bear markets when the market rebounds. Dynamic (volatility- and state-aware) momentum roughly doubles Sharpe. 52-week-high proximity is a related anchoring-based signal reported to be stronger than standard momentum. Post-publication decay applies to anomalies generally (McLean-Pontiff: 58% lower returns post-publication, gross of costs).

### Cited Findings
- Jegadeesh & Titman (1993, *JF* 48(1):65-91): NYSE/AMEX stocks over 1965-1989, with significant profits for every 3-12 month relative-strength strategy. The excess is about 1% per month, and up to 1.49% per month by one citing paper — [IDEAS/RePEc](https://ideas.repec.org/a/bla/jfinan/v48y1993i1p65-91.html); [Wharton Knowledge](https://knowledge.wharton.upenn.edu/article/recognizing-an-investing-signal-that-defied-wisdom-and-endured/); [NBER w7159 PDF](https://www.nber.org/system/files/working_papers/w7159/w7159.pdf).
- Daniel & Moskowitz (*JFE* 2016, 122:221-247): momentum returns are negatively skewed, with infrequent but strong and persistent crashes that are partly forecastable (after bear markets, high volatility, market rebounds). An implementable dynamic strategy roughly doubles the alpha and Sharpe of static momentum. The annualized Sharpe is 1.19 in the published version (1.18 in the WP), about four times static US momentum. In Japan, static Sharpe is 0.07 versus 0.42 dynamic — [Kent Daniel PDF](https://www.kentdaniel.net/papers/published/mom12.pdf); [NBER w20439 PDF](https://www.nber.org/system/files/working_papers/w20439/w20439.pdf).
- George & Hwang (2004, *JF*): the continuation linked to nearness to the 52-week high is interpreted as anchoring bias. Portfolios formed on the 52-week-high ratio produced stronger returns than standard momentum sorts (secondary) — [Taylor & Francis citing paper](https://doi.org/10.1080/1351847x.2022.2144401); [J. Empirical Finance 2024 related paper](https://ideas.repec.org/a/eee/empfin/v79y2024ics0927539824000902.html).
- Lee-Swaminathan: momentum reverses at 3-5 year horizons, faster for high-volume winners — [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/0022-1082.00280).
- McLean & Pontiff (2016, *JF*): anomaly returns are 26% lower out-of-sample and 58% lower post-publication, gross of trading costs. A larger replication finds a -51% within-anomaly decline. Jacobs & Müller find the US is the only country with a reliable post-publication decline — [ScienceDirect, Jacobs & Müller](https://www.sciencedirect.com/science/article/abs/pii/S0304405X19301618); [Chen & Zimmermann arXiv](https://arxiv.org/pdf/2209.13623).

### Inferences
- For a "stock above rising MAs near 52-week highs" swing/position stack, the momentum and 52-week-high literature is the strongest academic foundation. The main tail risk is a momentum crash at bear-market turns (2009-type rebounds). Index-level vol scaling or a regime filter is the documented mitigant.

### Gaps
- Not verified (recall only): George-Hwang's roughly 0.45% per month 52-week-high spread and its non-reversal in the long run; the Daniel-Moskowitz 1932 and 2009 crash magnitudes (losers rallying several hundred percent; about -73% to -91% WML losses).
- Momentum decay specifically post-1993 for US large caps was not retrieved.

## 8. Multiple-indicator confluence: added information or just fewer trades?

### Takeaway
The direct evidence is limited. Combining indicators from *different information sets* (technical plus macro) adds out-of-sample forecasting power (Neely et al. 2014). Combining many MA lengths in a forecast-combination framework produces the strong trend factor (Han-Zhou-Zhu). But practitioner tests of stacking filters on a single signal mostly show lower returns, and more rules increase data-snooping exposure (STW, Zakamulin). Correlated price-derived indicators (MA, MACD, RSI, Bollinger) are largely transformations of the same price path. Requiring all to agree mostly cuts trade count and raises overfitting risk.

### Cited Findings
- Neely et al. (2014): technical indicators and macro variables are complementary. Technical indicators capture the premium drop near peaks and macro variables the rise near troughs. Combining both "substantially increases the out-of-sample gains" versus either alone — [St. Louis Fed WP](https://files.stlouisfed.org/files/htdocs/wp/2010/2010-008.pdf).
- Han-Zhou-Zhu: a regression-based combination of MA signals at many horizons yields a factor earning about double momentum's return (secondary figures above) — [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:122:y:2016:i:2:p:352-375).
- Lento & Gradojevic, "The Profitability of Technical Trading Rules: A Combined Signal Approach", tests combining MA cross, filter, BB and trading-range-breakout signals on US and Canadian indices — [Semantic Scholar](https://www.semanticscholar.org/paper/The-Profitability-Of-Technical-Trading-Rules:-A-Lento-Gradojevic/9bebc8445a2b3c9f3c5d7a6cf4edbe26c53696cd) (detailed results not extracted).
- Practitioner: in 15,552 RSI(2) backtests, every added single filter reduced annual return — [StatOasis](https://statoasis.com/overfit/research/boost-your-rsi2-strategy-for-sp500-by-48-with-this-volume-filter).
- STW and Zakamulin: enlarging the rule universe raises data-snooping bias, which must be corrected (Reality Check) before claiming significance — [RePEc STW](https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691); [Springer Zakamulin](https://link.springer.com/article/10.1057/jam.2014.25).

### Inferences
- Confluence across *orthogonal* inputs (price trend, volume, an earnings/fundamental event, market regime) is the configuration with supportive evidence. Confluence across *correlated* price oscillators mainly filters trades and should be judged by out-of-sample, cost-adjusted, deflated-Sharpe tests rather than hit rate.

### Gaps
- I found no peer-reviewed paper that directly measures the marginal information of RSI/MACD/BB once MA trend is conditioned on, in US single stocks. Park & Irwin (2007) survey not retrieved.

## 9. Post-earnings-announcement drift (relevance for anchoring VWAP at earnings)

### Takeaway
PEAD, the classic justification for treating earnings dates as information events, has been non-existent for large US stocks since about 2006 according to Martineau (*Critical Finance Review* 2022). Prices now absorb surprises on the announcement day. Anchoring VWAP at earnings may still mark a meaningful reference price for practitioners, but large-cap drift is not evidence for it.

### Cited Findings
- Martineau, "Rest in Peace Post-Earnings Announcement Drift" (*CFR* 11(3-4):613-646, 2022): PEAD has been non-existent for large stocks since 2006 and has only recently disappeared for microcaps. Prices incorporate earnings surprises on the announcement date — [EconPapers](https://econpapers.repec.org/article/nowjnlcfr/104.00000122.htm); [SSRN abstract via search](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3111607).
- Columbia CEASA paper attributes part of the decline to earnings-news persistence and faster reactions — [Columbia PDF](https://business.columbia.edu/sites/default/files-efs/imce-uploads/CEASA/Events%20Page/PEAD_Declined_over_time.pdf).

### Inferences
- For large caps, the post-announcement *gap and day-1 reaction* likely carry the information. Any edge from a post-earnings anchored VWAP would need to come from support/resistance behaviour, which is untested academically, rather than from drift.

### Gaps
- Other work (e.g., text- or revenue-based surprise measures) finds residual drift. This was not retrieved, so the "PEAD is dead" claim should be read as applying to standard SUE-based drift in large caps.
