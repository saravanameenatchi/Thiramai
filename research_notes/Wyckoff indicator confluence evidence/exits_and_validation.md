# Exits, Stop-Losses, Position Management, and Backtest Validation (US equities, swing-to-position)

> **Method note:** In this session, WebFetch could not reach SSRN, davidhbailey.com, dspace.mit.edu or cxoadvisory.com (DNS blocked by the session's network allowlist). Findings below therefore come from **search-result abstracts and summaries** for the URLs cited, not full-text reads. Figures marked "secondary" come from summaries, not the original paper. Items I know from training but could not verify are in **Gaps**, not in Cited Findings.

## 1. Do stop-losses improve returns?

### Takeaway
Theory and evidence agree. A stop-loss only adds expected return when the asset's returns are positively serially correlated (momentum or trend). Under a random walk, the "stopping premium" is always negative. For individual US stocks, tight stops usually trail buy-and-hold, mostly because of transaction costs. Wide stops do better, but in raw return they still usually trail. The strongest positive case is cutting the left tail of momentum portfolios.

### Cited Findings
- Kaminski & Lo, "When Do Stop-Loss Rules Stop Losses?", *Journal of Financial Markets* 18 (2014): 234–254. They model the stop-loss as an overlay and define the "stopping premium" relative to the underlying strategy. Under a random walk (IID returns) the premium is **always negative**. With momentum (positive serial correlation) it **can be positive** — [IDEAS/RePEc](https://ideas.repec.org/a/eee/finmar/v18y2014icp234-254.html); [MIT DSpace](https://dspace.mit.edu/handle/1721.1/114876)
- Kaminski & Lo empirical result (monthly data, Jan 1950–Dec 2004, stock/bond switching): some stop-loss rules add **50–100 bp per month** over buy-and-hold **during stop-out periods**. This figure is from the working-paper/thesis version — [RePEc working paper](https://ideas.repec.org/p/hhs/sifrwp/0063.html)
- Lo & Remorov, "Stop-Loss Strategies with Serial Correlation, Regime Switching, and Transaction Costs", *JFM* 34 (2017): 1–15. They derive closed forms. On a large sample of individual US stocks, **tight stops generally underperform buy-and-hold, mainly because of trading costs**. Stops can beat buy-and-hold only for stocks with sufficiently high serial correlation. Downside-risk reduction is **modest**. **Wide stops beat tight stops** but usually still have lower raw returns than buy-and-hold. **Delayed execution** beats immediate execution in most settings and clearly beats it for tight stops — [EconBiz record](https://econbiz.de/Record/stop-loss-strategies-with-serial-correlation-regime-switching-and-transactions-costs-andrew/10013011284); [MIT DSpace (Remorov thesis)](https://dspace.mit.edu/handle/1721.1/107017)
- Han, Zhou & Zhu, "Taming Momentum Crashes: A Simple Stop-Loss Strategy" (2014 draft, 1926–2011, equal-weighted). A **10% stop** (sell a winner-leg stock once it falls 10% below the month's starting price) cut the momentum strategy's worst monthly loss from **−49.79% to about −11.34%**. Value-weighted: **−65.34% → −23.69%**. Gaps mean the loss is not strictly capped at 10% — [Alpha Architect summary](https://alphaarchitect.com/2016/08/taming-the-momentum-roller-coaster-fact-or-fiction/); [CXO Advisory](https://www.cxoadvisory.com/technical-trading/stop-losses-to-avoid-stock-momentum-crashes/)
- Han/Zhou/Zhu 2016 revision (secondary summary). 10% and 20% stops raise the gross Sharpe ratio (cited as 0.50 and 0.32) and cut the worst monthly loss to −15.4% and −16.79%. About 10–11% of stocks are liquidated per month. Results are **gross of costs**, and commentators flag data-snooping risk in the chosen thresholds — [CXO Advisory](https://www.cxoadvisory.com/technical-trading/stop-losses-to-avoid-stock-momentum-crashes/) (secondary; conflicting specs between versions)
- Clare, Seaton, Smith & Thomas, "Breaking into the Blackbox: Trend Following, Stop Losses and the Frequency of Trading — the case of the S&P 500", *J. Asset Management* 14(3) 2013: 182–194. **"Popular stop loss rules do not add value."** They tested trailing stops of 3%–15% off a 200-day-MA breakout. Simple trend rules (including the 200-day MA) **dominate passive long-only**. The best monthly MA rule was the 200-day: **10.66% return, Sharpe 0.58** (secondary summary) — [City Research Online](https://openaccess.city.ac.uk/id/eprint/17842); [Alpha Architect](https://alphaarchitect.com/trend-following-the-sp-500-some-practical-advice/); [RePEc](https://ideas.repec.org/a/pal/assmgt/v14y2013i3d10.1057_jam.2013.11.html)

### Inferences
- For a swing/position strategy whose edge is momentum or trend (Wyckoff markup), a stop has theoretical support. The best use is a **wide** stop or a **trend-defined exit** (MA/structure), not a tight fixed-% stop.
- The value of a stop comes mostly from **left-tail truncation (drawdown/crash control)**, not higher mean return. Judge stops on MAR/Calmar, max drawdown and worst-trade metrics, not CAGR alone.
- Lo/Remorov's delayed-execution finding supports **close-based (e.g., daily or weekly close) triggers** over intraday touch stops.

### Gaps
- Could not read full texts for exact stopping-premium tables or Lo/Remorov's per-threshold numbers (SSRN/MIT blocked).
- No verified net-of-cost Sharpe for the Han/Zhou/Zhu stop overlay.

## 2. ATR-based stops (Wilder; LeBeau chandelier; Turtle 2N): multiple vs. return/whipsaw

### Takeaway
I found **no peer-reviewed study** that sweeps ATR multiples (1.5x/2x/3x) and measures return versus whipsaw for US equities. The 3x-ATR chandelier default (22-period) is convention. Evidence for any particular multiple is anecdotal or vendor backtests. The research above (wide beats tight once costs are counted) is the best indirect guide.

### Cited Findings
- LeBeau's chandelier default is a 22-period lookback with **3 × ATR**. Sources present this as a design convention, not an optimized value. Larger multiples (e.g., 5) allow more volatility at the cost of a larger give-back — [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/chandelier-exit); [Incredible Charts](https://www.incrediblecharts.com/indicators/chandelier_exits.php)
- The only systematic backtest found is StockCharts (Arthur Hill). An RSI(5) mean-reversion system on SPY/QQQ/IJR, 2000–2016, used a Chandelier(22,1) exit. It does not compare multiples — [StockCharts article](https://articles.stockcharts.com/article/articles-arthurhill-2016-12-systemtrader---testing-a-mean-reverion-system-with-the-chandelier-exit-spy-qqq-ijr---rsi5/)
- A 2026 preprint on ATR trailing stops in NASDAQ-100 momentum strategies warns that choosing the best multiple from a grid invites backtest overfitting (PBO framing) — [Preprints.org](https://www.preprints.org/frontend/manuscript/b8db286b07452ae7019c308413c28e10/download_pub) (not peer-reviewed; content seen only via search snippet)
- Lo & Remorov: wide stops beat tight stops on individual US stocks — [EconBiz](https://econbiz.de/Record/stop-loss-strategies-with-serial-correlation-regime-switching-and-transactions-costs-andrew/10013011284)

### Inferences
- Treat the ATR multiple as a parameter subject to multiple-testing control (Section 6). Test a small pre-registered set (e.g., 2, 3, 4 ATR), not a fine grid, and report all of them.
- With a 1.5–2 ATR daily stop on individual stocks, expect more whipsaw and higher cost drag, consistent with Lo/Remorov's tight-stop result.

### Gaps
- No verified source for the Turtle "2N" stop's performance. Original rules (Faith, *Way of the Turtle*) were not fetched.
- No quantitative whipsaw-rate-vs-multiple study found.

## 3. Trailing MA exits vs. fixed targets; disposition effect; profit-taking and the fat right tail

### Takeaway
Long-horizon single-stock returns are extremely right-skewed. Since 1926 about 4% of US stocks explain all net wealth creation over T-bills, so exits that cap winners (fixed targets, early partials) risk cutting off the few trades that drive results. Selling winners early (the disposition effect) is documented and costly. Trend-following (MA-based) exits on the S&P 500 beat stop-loss overlays in Clare et al.

### Cited Findings
- Bessembinder (2018, *JFE* 129(3): 440–457). Most CRSP common stocks since 1926 have lifetime buy-and-hold returns **below one-month T-bills**. The **best-performing 4% of listed companies explain the entire net gain** of the US market since 1926 — [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:3:p:440-457); [ASU W. P. Carey](https://wpcarey.asu.edu/department-finance/faculty-research/do-stocks-outperform-treasury-bills)
- ASU detail: **1,092 companies (4.3%) of nearly 26,000** stocks accounted for all wealth creation above T-bills, 1926–2016. About **58%** of stocks failed to beat T-bills over their lifetimes — [ASU Knowledge](https://knowledge.wpcarey.asu.edu/20181212-research-shows-most-stocks-haven%E2%80%99t-outperformed-treasury-bills)
- Bessembinder's later global study (64,000+ stocks, 1991–2020): **55.2% of US and 57.4% of non-US stocks** underperform one-month T-bills — via search summary of [ASU page](https://wpcarey.asu.edu/department-finance/faculty-research/do-stocks-outperform-treasury-bills) (secondary attribution)
- Odean (1998, *JF*). Using 10,000 discount-brokerage accounts, individual investors show a significant preference for **selling winners and holding losers**, except in December (tax-loss selling) — [Odean, Berkeley](https://faculty.haas.berkeley.edu/odean/papers/disposition/disposition.html); [CFA Digest](https://rpc.cfainstitute.org/research/cfa-digest/1999/05/are-investors-reluctant-to-realize-their-losses-digest-summary)
- Clare et al. (2013): 200-day MA trend rules dominate passive S&P 500, while added stop-loss rules do not add value — [City Research Online](https://openaccess.city.ac.uk/id/eprint/17842)

### Inferences
- For a position strategy, a **trailing trend exit** (close below 50-day or 10-week MA, or a wide ATR trail) fits the fat right tail better than fixed % targets. Partial profit-taking lowers variance but mechanically caps exposure to the rare multi-baggers.
- Backtests should report the return contribution of the top 1–5% of trades. If removing them kills the edge, the exit rule's treatment of winners is the dominant design decision.

### Gaps
- Odean's quantitative cost figure (excess return of winners sold over losers held, widely cited at about 3.4% over the next year) **could not be verified** from fetched text.
- Shefrin & Statman (1985) not retrieved.
- No head-to-head academic test of 50-day vs. 200-day vs. 10-week MA exits on individual US stocks was found.

## 4. Bearish divergence (RSI/MACD) as an exit

### Takeaway
I found **no credible empirical study of RSI or MACD bearish divergence as an exit signal** in US equities. Evidence on plain MACD/RSI rules is mixed and market-dependent.

### Cited Findings
- Chong, Ng & Liew (MPRA 54149) tested MACD and RSI rules across five OECD markets. MACD(12,26,0) and RSI(21,50) produced significant abnormal returns in Italy (Milan Comit) and Canada (S&P/TSX), which the authors attribute to less-efficient markets. They did not find this robustly in the US — [MPRA paper](https://mpra.ub.uni-muenchen.de/54149/1/MPRA_paper_54149.pdf)
- The only divergence-specific material found was unsourced dataset notes (Hugging Face) with contradictory claims. **Not reliable.**

### Inferences
- Treat divergence exits as an **untested hypothesis**. Validate them against a matched benchmark: the same position with the default trend exit, and a random-time exit with the same holding-time distribution.

### Gaps
- No peer-reviewed divergence event study found. SSRN search was not possible.

## 5. Weekly vs. daily close for exits; volatility-adjusted sizing (risk parity per trade, fixed fractional, Kelly)

### Takeaway
Delayed or less-frequent execution helps tight stops (Lo/Remorov). This indirectly supports close-based or weekly-close exits that reduce whipsaw and cost. Volatility scaling raises factor Sharpe ratios in-sample (Moreira & Muir; Barroso & Santa-Clara), but the out-of-sample and after-cost gains are disputed.

### Cited Findings
- Lo & Remorov (2017): **delayed execution outperforms immediate execution** for most settings, noticeably for tight stops — [EconBiz](https://econbiz.de/Record/stop-loss-strategies-with-serial-correlation-regime-switching-and-transactions-costs-andrew/10013011284)
- Clare et al. examine "the frequency of trading" (daily vs. monthly MA signals) on the S&P 500. The best **monthly** rule was the 200-day (10.66%, Sharpe 0.58) — [Alpha Architect](https://alphaarchitect.com/trend-following-the-sp-500-some-practical-advice/)
- Moreira & Muir (2017, *JF* 72(4): 1611–1644). Portfolios scaled by inverse realized variance produce **large alphas and higher factor Sharpe ratios** — [NBER w22208](https://www.nber.org/papers/w22208)
- Barroso & Santa-Clara (2015) apply the same volatility scaling to momentum (risk-managed momentum). Their headline Sharpe was not confirmed in the search results — [IESE seminar PDF](https://blog.iese.edu/financeseminars/files/2017/09/Barroso.pdf)
- **Critiques:** Cederburg et al. find volatility-management gains are **not achievable out-of-sample** because of estimation error. Barroso & Detzel find they **do not survive transaction costs**. DeMiguel et al. (2024, *JF*) offer a multifactor perspective — [LBS Research Online (DeMiguel et al. 2024)](https://lbsresearch.london.edu/id/eprint/3716/1/The%20Journal%20of%20Finance%20-%202024%20-%20DeMIGUEL%20-%20A%20Multifactor%20Perspective%20on%20Volatility%E2%80%90Managed%20Portfolios.pdf) (critiques cited via its summary)

### Inferences
- **Per-trade risk sizing** (shares = account × risk% ÷ (ATR-multiple × ATR)) equalizes the dollar loss at the stop across trades. It is the trade-level analogue of volatility scaling and is mainly a drawdown and consistency tool. Expect the in-sample Sharpe uplift to shrink out-of-sample.
- Full Kelly is too aggressive given estimation error in win rate and payoff. Fractional (e.g., half) Kelly or a fixed 0.5–1% risk per trade are the common conservative choices (practitioner convention, not verified here).

### Gaps
- No verified weekly-vs-daily-close exit study for individual US stocks.
- No fetched source on Kelly (Kelly 1956 / Thorp) or fixed-fractional evidence.

## 6. Data snooping and multiple testing (White RC, Hansen SPA, HLZ t>3, DSR, PBO/CSCV, CPCV)

### Takeaway
Any strategy picked from many variants (indicator combinations, ATR multiples, MA lengths) must be judged against the number of trials. White's Reality Check and Hansen's SPA test the best rule against the whole universe tried. Harvey/Liu/Zhu argue a new factor needs t > 3.0. The Deflated Sharpe Ratio and PBO/CSCV quantify selection bias. In a 2024 synthetic study, CPCV beat walk-forward at preventing false discoveries.

### Cited Findings
- White (2000), "A Reality Check for Data Snooping", *Econometrica*. A bootstrap test of whether the **best** rule in a full universe beats the benchmark, accounting for the search — [White 2000 PDF (UW–Madison)](https://users.ssc.wisc.edu/~bhansen/718/White2000.pdf)
- Sullivan, Timmermann & White (1999, *JF*) expanded Brock-Lakonishok-LeBaron's 26 rules to a large universe (reported as **7,846 rules**, secondary). They tested about 100 years of DJIA data to measure data-snooping bias — [STW PDF](https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf); 7,846 figure via [arXiv 1504.06397](https://arxiv.org/pdf/1504.06397)
- Hansen (2005, SPA). The Reality Check's power **falls, possibly to zero**, when many poor or irrelevant rules are included. The SPA test fixes this — per summary in [Bajgrowicz & Scaillet PDF](https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Bajgrowicz_Scaillet.pdf)
- Harvey, Liu & Zhu (2016, *RFS* 29(1): 5–68). A newly discovered factor should clear a **t-ratio of about 3.0**, not 2.0 — [NBER w20592](https://nber.org/papers/w20592). Secondary: they catalog **316 factors from 313 papers** — [Federal Reserve FEDS 2019-016](https://www.federalreserve.gov/econres/feds/files/2019016pap.pdf)
- Bailey & López de Prado (2014), "The Deflated Sharpe Ratio", *JPM* 40(5): 94–107. It corrects for **selection bias under multiple testing** and **non-normal returns** (skew/kurtosis) — [SSRN 2460551](https://papers.ssrn.com/abstract=2460551); related Minimum Backtest Length via E[max SR over N trials] — [UW math review](https://sites.math.washington.edu/~morrow/336_18/papers17/akshay.pdf)
- Bailey, Borwein, López de Prado & Zhu, "The Probability of Backtest Overfitting", *J. Computational Finance* (2017). **PBO** is the probability that the in-sample-optimal configuration ranks **below the median out-of-sample**. It is estimated with **combinatorially symmetric cross-validation (CSCV)**, which gives reasonable estimates with small errors — [eScholarship PDF](https://escholarship.org/content/qt4w1110bb/qt4w1110bb.pdf); [Risk.net](https://www.risk.net/node/2471206)
- Ariana, Norouzi Mobarekeh & Seco (SSRN 4778909, c. 2024), synthetic regime-switching data. **CPCV beat K-Fold, Purged K-Fold and especially walk-forward** on lower PBO and a higher DSR statistic. **Walk-forward performed poorly at preventing false discoveries** — [Scribd copy](https://www.scribd.com/document/725401650/SSRN-id4778909)
- Purged/embargoed CV (López de Prado, *Advances in Financial Machine Learning*, 2018). Purging removes training observations whose label horizon overlaps the test set, and an embargo adds a gap after the test set — [Wikipedia: Purged cross-validation](https://en.wikipedia.org/wiki/Purged_cross-validation)

### Inferences
- Log every variant tried. Report the DSR using the true trial count and the PBO from CSCV over the parameter grid. Require t > 3 (or DSR > 0.95) before adopting a rule.
- Walk-forward alone is insufficient as the only validation (single path, high variance). Combine it with CPCV or CSCV.

### Gaps
- Exact DSR and E[max SR] formulas were not retrieved from primary text.

## 7. Survivorship, look-ahead, point-in-time membership, corporate actions, TradingView repainting, costs, gap risk

### Takeaway
Backtests on today's index constituents overstate returns. Use point-in-time constituents with delisting returns. In Pine, `request.security` higher-timeframe calls are the main look-ahead/repaint source. Stops are not guaranteed fills: gaps produce losses beyond the stop.

### Cited Findings
- Delisted firms are usually losers. Dropping them inflates CAGR, and excluding delisters (e.g., 52-week-low stocks) "will seriously bias the results" — [Alpha Architect: dealing with delistings](https://alphaarchitect.com/dealing-with-delistings-a-critical-aspect-for-stock-selection-research/)
- Magnitude examples: survivor-only testing of India's NIFTY Smallcap 250 gave 26.17% vs. 21.23% annualized for the full universe, about 5 points (emerging small caps; larger than expected for US large caps) — [arXiv 2603.19380](https://arxiv.org/pdf/2603.19380). A "1.5–2%/yr" S&P 500 estimate appears only in a retail forum (unverified) — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/21226/would-you-pay-for-cheap-point-in-time-s-amp-p-500-data-survivorship-bias-free/)
- TradingView defines repainting as script behavior that makes historical and realtime results differ. `request.security()` can use **unconfirmed HTF values** on realtime bars. The documented non-repainting pattern is `request.security(sym, "1D", close[1], lookahead = barmerge.lookahead_on)`. Using `lookahead_on` **without** the `[1]` offset gives **look-ahead bias** in history — [TradingView Pine docs: Repainting](https://tradingview.com/pine-script-docs/concepts/repainting); [TradingView support](https://tradingview.com/support/solutions/43000478429-script-or-strategy-gives-different-results-after-refreshing-the-page-repainting)
- Gap risk: Han/Zhou/Zhu's 10% stop produced realized worst losses beyond 10% (−11.34%/−11.36% EW; −23.69% VW) because prices gap between observations — [Alpha Architect](https://alphaarchitect.com/2016/08/taming-the-momentum-roller-coaster-fact-or-fiction/)
- Costs: Lo & Remorov attribute tight-stop underperformance mainly to **transaction costs** — [EconBiz](https://econbiz.de/Record/stop-loss-strategies-with-serial-correlation-regime-switching-and-transactions-costs-andrew/10013011284)

### Inferences
- In a backtest, fill a stop at `min(stop, open)` on gap-down days, not at the stop price. Model slippage of at least several basis points per side for large caps, more for small caps.
- Use split- and dividend-adjusted series for signals, and check that the adjustment doesn't create look-ahead (e.g., back-adjusted prices for price-level thresholds).

### Gaps
- No peer-reviewed survivorship-premium estimate for the S&P 500 constituent universe was found.
- No sourced slippage benchmarks.

## 8. Walk-forward, OOS regimes, Monte Carlo, minimum trades, metrics, benchmarks; post-publication decay

### Takeaway
Published anomaly returns decay after discovery and publication, so expect live performance below backtest. Validate across distinct regimes (2000–02, 2008, 2020, 2022) and against buy-and-hold and random-entry benchmarks with the same exposure.

### Cited Findings
- McLean & Pontiff (2016, *JF* 71(1): 5–32) studied 97 predictors across three periods: the original sample, post-sample pre-publication, and post-publication. Investors appear to learn about mispricing from publications. One summary reports a lower bound on the publication effect of **about 32%** — [RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32); [CFA Digest](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary); [working paper PDF](https://ivey.uwo.ca/media/3775549/pontiff.pdf)
- Walk-forward is weak at preventing false discoveries relative to CPCV — [Ariana et al.](https://www.scribd.com/document/725401650/SSRN-id4778909)
- Clare et al.: the value of trend rules over passive comes largely from **avoiding big drawdowns** — [Alpha Architect: Avoiding the Big Drawdown](https://alphaarchitect.com/wp-content/uploads/2021/08/Avoiding_the_Big_Drawdown_with_Trend-Following_Investment_Strategies.pdf)

### Inferences
- Suggested reporting set: CAGR, Sharpe, Sortino, MAR (CAGR/MaxDD), max DD and duration, profit factor, expectancy per trade (in R-multiples), win rate, average win/loss, % time in market, and **exposure-adjusted return** (CAGR ÷ exposure).
- Compare against (a) buy-and-hold of the same universe, (b) **random entries with the same exit rule, holding-period distribution and exposure** (isolates entry skill), and (c) same entries with naive exits (isolates exit skill).
- Monte Carlo: resample or reshuffle trades (with block bootstrap to keep clustering) to get distributions of max DD and terminal wealth. Report the 5th-percentile outcome.
- Minimum trade counts: there is no universal threshold. With per-trade Sharpe s, the t-stat ≈ s·√N, so reaching t ≥ 3 at per-trade s = 0.15 needs N ≈ 400 trades. Below about 100 trades, results are noise-dominated (standard statistics; not a sourced rule).
- Haircut live expectations by roughly a third relative to backtest (in line with the McLean–Pontiff lower bound) before any further overfitting haircut.

### Gaps
- McLean & Pontiff's widely cited abstract figures (**26% lower out-of-sample, 58% lower post-publication**) **could not be verified** in retrieved text. Only the "about 32% lower bound" appeared. Verify at DOI 10.1111/jofi.12365 before citing.
- No sourced regime-by-regime (2000–02/2008/2020/2022) performance of trend or stop exits was retrieved.
- No academic source on minimum trade counts or random-entry benchmarks was fetched. These recommendations are standard practice, not cited.
- To fetch primary PDFs, papers.ssrn.com, dspace.mit.edu, www.davidhbailey.com and www.cxoadvisory.com must be allowed in the session's network settings.
