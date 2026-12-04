# Wyckoff Method: Foundations, Empirical Evidence, and Algorithmic Objectification

> **Method note (important for the report writer):** In this session WebFetch could not reach any target host. DNS failed for chartschool.stockcharts.com, arxiv.org, wyckoffanalytics.com and mql5.com, because they are outside the session's allowed network domains. Every finding below therefore comes from **web-search result snippets and summaries**, not from full-text reads. Citations point to the URLs the search returned. Exact numbers should be checked against the originals before publication, especially where flagged "unverified". To fetch them, those hosts must be allowed in the session's network settings.
>
> Evidence labels: **[PEER-REVIEWED]** = journal or central-bank staff research; **[PRACTITIONER]** = books, vendor and education sites, TradingView scripts; **[INFERENCE]** = my own reasoning or proposal.

---

## (a) Wyckoff fundamentals: laws, Composite Operator, schematics, phases, events, P&F counting

### Takeaway
Wyckoff is a discretionary, top-down method. It rests on three laws (supply/demand, cause/effect, effort/result), on reading the "Composite Man" as a stand-in for large operators, and on two schematics (accumulation and distribution). Each schematic runs through five phases (A–E) built from named events. The event definitions are qualitative ("heavy volume", "widening spread", "less selling"), and canonical sources give no numeric thresholds.

### Cited Findings
**Laws and the Composite Man [PRACTITIONER]**
- Cause and effect: the horizontal point-and-figure (P&F) count across a trading range is the "cause", and the later price move is the "effect" — [LuxAlgo P&F cause counting](https://www.luxalgo.com/library/concept/point-and-figure-cause-counting.md); [StockCharts Wyckoff Power Charting, "Point and Figure Magic"](https://alb.stockcharts.com/articles/wyckoff/2016/01/point-and-figure-magic.html).
- The Composite Man is a thinking device for the behaviour of large operators. He attracts the public to buy a stock in which he has accumulated a large line of shares, generating heavy trading that looks like broad participation — [StockCharts ChartSchool Wyckoff tutorial (search summary)](https://chartschool.stockcharts.com/table-of-contents/market-analysis/wyckoff-analysis-articles/the-wyckoff-method-a-tutorial); [SlideShare "The Composite Man"](https://www.slideshare.net/slideshow/the-composite-man-31728845/31728845).
- Effort vs result: none of the snippets gave a canonical textual definition; see the Weis wave material below for the operational version. (Gap.)

**Phases A–E [PRACTITIONER]**
- A table of contents that follows Villahermosa's *The Wyckoff Methodology in Depth* lists Phase A = stopping the previous trend, B = building the cause, C = test, D = trend within the range, E = trend out of the range — [SlideShare copy of Villahermosa book](https://es.slideshare.net/slideshow/the-wyckoff-methodology-in-depth-how-to-trade-financial-markets-logically-trading-and-investing-course-advanced-technical-analysis-book-1-pdf/273391556); full PDF reference [classroomoftraders.com](https://classroomoftraders.com/wp-content/uploads/2024/07/the-wyckoff-methodology-in-depth-how-to-trade-financial-markets-logically-trading-and-investing-course-advanced-technical-analysis-book-1-1.pdf).
- Phase B usually contains multiple STs, plus upthrust-type actions at the top of the trading range (TR). Phase C typically contains the Spring, "the last bear trap before the market starts making higher lows". In Phase E, "the markup is obvious to everyone" — [TradingView education: The Wyckoff Trading Method](https://www.tradingview.com/education/wyckoffmethod); [TradingView "Accumulation: Wyckoff Events"](https://tradingview.com/chart/EURUSD/xBjKhniw-Accumulation-Wyckoff-Events).
- One StockCharts Power Charting article says a Spring *or* an LPS arrives in Phase C as the last test of support before markup. Most other sources put the LPS in Phase D, so placement is inconsistent — [StockCharts "Wyckoff Buy Strategies"](https://my.stockcharts.com/articles/wyckoff/2016/04/wyckoff-buy-strategies.html).

**Accumulation events [PRACTITIONER]** (wording traces to the StockCharts/Wyckoff Analytics tutorial text, which is widely copied)
- **SC (Selling Climax):** "the point at which widening spread and selling pressure usually climaxes and heavy or panicky selling by the public is being absorbed by larger professional interests at or near a bottom" — [CMT Association via IBKR Campus, "Reversal Bar Patterns Part 3: Buying and Selling Climaxes"](https://www.interactivebrokers.com/campus/?p=193900); [TradingView "Wyckoffian logic"](https://tr.tradingview.com/chart/BTCUSD/rzesRoVF-Wyckoffian-logic).
- **AR (Automatic Rally):** driven by institutional demand plus short covering, and "the high of the AR establishes the first resistance boundary of the accumulation range" — same sources.
- **ST (Secondary Test):** "will show less selling than previously and a narrowing of spread and decreased volume, generally stopping at or above the same price level as the SC". Sources disagree on whether a slight undercut is allowed — same sources.
- **Spring:** a dip below TR support that recovers. Wyckoff Analytics says a valid spring cannot close at the day's low, and that "main tails" in the price action are the key identifier — [Wyckoff Analytics, "Identifying Wyckoff Springs with Algorithmic Trading Strategies" (search summary only)](https://www.wyckoffanalytics.com/identifying-wyckoff-springs-with-algorithmic-trading-strategies).
- **SOS (Sign of Strength):** "marches all the way to resistance (and makes a minor new high) on increasing price spread and volume" — [StockCharts Power Charting (Bruce Fraser)](https://alb.stockcharts.com/articles/wyckoff/2015/06/francis-bacon-reveals-the-nature-of-trends.html). An SOS after a spring "validat[es]" the spring — [TradingView chart note](https://in.tradingview.com/chart/BTCUSD/C8X1MaIq-BTC).
- **LPS (Last Point of Support):** a pullback to former resistance, now support, "on diminished spread and volume", forming a higher low — [TradingView education](https://www.tradingview.com/education/wyckoffmethod). This is a user-posted source; not confirmed against StockCharts.
- **BU/JAC (Back-Up / Jump Across the Creek):** no specific snippet retrieved. (Gap.)

**Distribution events [PRACTITIONER]**
- **UTAD:** "similar to a Spring in accumulation, UTAD is the final false breakout above resistance" — [TradingView education](https://www.tradingview.com/education/wyckoffmethod).
- **SOW:** price falls to or below the lower boundary of the distribution TR; grouped with LPSY and UTAD — same source.
- **BC (Buying Climax):** mirror of the SC (wide spread, heavy volume, public buying absorbed by professionals) — [IBKR/CMT climaxes article](https://ibkrcampus.com/?p=193900).
- PSY, UT and LPSY: no detailed definitions retrieved beyond the mirror-image convention. (Gap.)

**Point-and-figure cause counting [PRACTITIONER]**
- Horizontal count: target = count-line price ± (number of columns × box size × reversal). For accumulation the count line is drawn at the LPS, "the final low before the sign of strength" — [MQL5 article 22472 (search summary)](https://www.mql5.com/en/articles/22472); [TradingView "Calculate target by Range Wyckoff PnF"](https://in.tradingview.com/script/LjvwCJk4-Calculate-target-by-Range-Wyckoff-PnF).
- A congestion pattern must form before a horizontal count applies — [StockCharts ChartSchool, P&F horizontal counts](https://chartschool.stockcharts.com/table-of-contents/chart-analysis/point-and-figure-charts/p-and-f-price-objectives/p-and-f-price-objectives-horizontal-counts).
- Bruce Fraser notes that charting websites "almost universally use a VERTICAL count method", which differs from Wyckoff's horizontal count — [StockCharts, "Point and Figure Magic"](https://articles.stockcharts.com/article/articles-wyckoff-2016-01-point-and-figure-magic/); further series: [Why P&F works](https://my.stockcharts.com/articles/wyckoff/2016/12/why-point-and-figure-works.html), [Current P&F counts](https://my.stockcharts.com/articles/wyckoff/2016/05/current-point-and-figure-counts.html).
- A Pearson/FT Press chapter, "Building a Cause: How R.D. Wyckoff Uses Point and Figure Charts to Establish Price Targets", gives the book-length treatment — [O'Reilly listing](https://www.oreilly.com/library/view/technical-analysis-trading/9780132938549/book2_book2_ch06.html).

**Canonical books [PRACTITIONER]**
- Pruden, *The Three Skills of Top Trading* (Wiley, 2007). Chapter 4 is "Wyckoff: The Man, the Method, the Mystique" — [Wiley](https://www.wiley-vch.de/en/areas-interest/finance-economics-law/the-three-skills-of-top-trading-978-0-470-05063-7). Pruden also edited the MTA's *Journal of Technical Analysis* until 2001 — [CMT Association, Issue 56](https://cmtassociation.org/?p=50814).
- Pruden, Fraser and Bogomazov, "The Composite Man's Bull Market Campaign", *Stocks & Commodities* V.32:8 — [Scribd copy](https://www.scribd.com/document/470148016/V32C08822PRUD-pdf).
- Weis, *Trades About to Happen*. Chapters 9–10 give the wave-construction rules, and Weis calls shortening of the thrust "my favorite setup" — [TradingView Weis Wave Close-Extreme script](https://www.tradingview.com/script/5VWIvMO8-Weis-Wave-Close-Extreme/); [Scribd, Weis setups (unverified upload)](https://www.scribd.com/doc/306098308/Setus-Waves).

### Inferences
- [INFERENCE] Every core event is defined comparatively: "heavy" volume relative to recent volume, "narrowing" spread relative to the climax bar, "less selling" relative to the SC. Any algorithm therefore needs normalised measures (volume z-score or volume relative to a moving average, range divided by ATR). The canon does not supply the thresholds.
- [INFERENCE] Phase labels depend on the sequence of events, so a phase cannot be assigned until later events confirm it. This is the root of the hindsight problem in section (d).

### Gaps
- Could not read Wyckoff's original 1931 course text or the full Wyckoff Analytics glossary (the host was blocked). BU/JAC, PSY, UT and LPSY verbatim definitions were not retrieved.
- Pruden's *Journal of Technical Analysis* Wyckoff papers were not located by search.

---

## (b) Empirical evidence on Wyckoff concepts and close relatives

### Takeaway
**No peer-reviewed study tests the Wyckoff method as a whole or its named events (spring, UTAD, SOS) on US equities.** The peer-reviewed evidence is indirect:
- **Support/resistance and stop clustering** (Osler) and **trading-range-break rules** (Brock, Lakonishok & LeBaron 1992) show real micro-mechanisms and in-sample profitability. The trading-range-break edge decays out of sample once data snooping is controlled (Sullivan, Timmermann & White 1999).
- **Algorithmic pattern studies** (Lo, Mamaysky & Wang 2000; Savin, Weller & Zvingelis 2007) find patterns carry *some* conditional information, but stand-alone trading profits are weak.
- **High volume predicts higher subsequent returns** (Gervais, Kaniel & Mingelgrin 2001). This is a continuation effect, not a reversal effect, so it does not directly support "climax = reversal".

### Cited Findings
**Support/resistance and stop-runs [PEER-REVIEWED]**
- Osler, FRBNY Staff Report 125 (2001), later *Journal of Finance* 58(5), 2003: currency take-profit and stop-loss orders cluster, especially at round numbers. Take-profit orders tend to reverse trends and stop-loss orders tend to intensify them. Stop-loss orders cluster just beyond round numbers. The paper used the first available data on individual currency stop-loss and take-profit orders — [FRBNY SR125](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf); [JF 2003 on IDEAS](https://ideas.repec.org/a/bla/jfinan/v58y2003i5p1791-1819.html).
- Osler, FRBNY Staff Report 150: executed stop-loss sell orders cluster just below round numbers, and stop-loss buy orders just above. The price response to stop-loss orders is larger and lasts longer than the response to take-profit orders. This gives a microstructure basis for "stop runs" and the cascade that a spring or upthrust exploits — [FRBNY SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf).
- SR125 cites Osler (2000) on support/resistance levels that firms publish daily for clients. I could not retrieve that paper's content (*Economic Policy Review* 2000, "Support for Resistance") in this session — [FRBNY SR125 html](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.html).
- **Caveat:** all of Osler's evidence comes from FX dealer order books, not US equities.

**Trading-range breakouts [PEER-REVIEWED]**
- Brock, Lakonishok & LeBaron (1992, *JF* 47(5)) tested moving-average and trading-range-break (support/resistance) rules on the DJIA from 1897 to 1986 with bootstrap inference — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v47y1992i5p1731-64.html). A review reports TRB buy signals averaging +0.63% and sell signals −0.24% — [Park & Irwin review, AgMAS 04-04](https://farmdoc.illinois.edu/assets/marketing/agmas/AgMAS04_04.pdf).
- Sullivan, Timmermann & White (1999) applied White's Reality Check. The best rule survives data snooping in 1897–1986, but BLL's rules "were not as successful" in 1987–96. They found no evidence that the best rule outperforms in S&P 500 futures after the snooping adjustment — [STW PDF](https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf); [LSE record](https://researchonline.lse.ac.uk/id/eprint/119144).
- US futures 1985–2004: technical rules are generally unprofitable after data-snooping correction — [farmdoc conf paper](https://farmdoc.illinois.edu/assets/meetings/nccc134/conf_2004/pdf/confp23-04.pdf).
- Emerging markets (Pakistan, 2006–2015): TRB buy mean +0.91% and sell mean −0.18% — [academia.edu](https://www.academia.edu/88037981/The_Predictability_and_profitability_of_Trading_Range_Break_out_Trading_Rules_Evidence_from_Pakistan_Stock_Exchange) (not top-tier peer review).
- A pre-registered 225-cell futures study found opening-range breakouts earn about zero gross and are negative after costs — [ResearchGate](https://www.researchgate.net/publication/414294507_Opening-Range_Breakout_Does_Not_Survive_Trading_Costs_A_Pre-Registered_225-Cell_Study_on_Sixteen_Years_of_Futures_Data) (intraday; preprint quality).

**Algorithmic pattern recognition [PEER-REVIEWED]**
- Lo, Mamaysky & Wang (2000, *JF* 55(4), pp. 1705–1765) used kernel regression to automate pattern detection on many US stocks from 1962 to 1996. Several technical patterns "provide incremental information and may have some practical value". Double tops and bottoms were the most common patterns, and traditional head-and-shoulders "may not be optimal" — [NBER w7613](https://www.nber.org/papers/w7613); [MIT page](https://web.mit.edu/~alo/www/Papers/techanal.html); [CFA Digest summary](https://rpc.cfainstitute.org/-/media/documents/article/cfa-digest/2001/dig-v31-n1-811-pdf.pdf).
- Savin, Weller & Zvingelis (2007, *J. Financial Econometrics* 5(2)) used LMW's algorithm with filters on the S&P 500 and Russell 2000 from 1990 to 1999. They find little support for a stand-alone H&S strategy, but strong predictive power for excess returns: 5–7% per year risk-adjusted in the published version, 7–9% in the working paper — [IDEAS](https://ideas.repec.org/a/oup/jfinec/v5yi2p243-265.html); [Iowa WP](https://www.biz.uiowa.edu/faculty/gsavin/papers/HSrevision_paw_10%2019%2006.pdf).
- Chang & Osler (1999, *Economic Journal*), "Methodical Madness": H&S in FX from 1973 to 1994 produced excess returns for some currencies only — [IDEAS](https://ideas.repec.org/a/ecj/econjl/v109y1999i458p636-61.html).

**Volume [PEER-REVIEWED]**
- Gervais, Kaniel & Mingelgrin (2001, *JF* 56(3)): stocks with unusually high (low) daily or weekly volume tend to appreciate (depreciate) over the following month, attributed to visibility. Autocorrelation, announcements, market risk and liquidity do not explain it — [Wharton WP](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9901.pdf); [Duke page](https://sites.duke.edu/sgervais/?p=64). Kaniel, Ozoguz & Starks (2012) find the premium broadly across developed markets — [NBP summary](https://www.bankikredyt.nbp.pl/content/2017/04/BIK_04_2017_02.pdf).
- [INFERENCE] The high-volume return premium is unconditional on price direction. A selling climax combines extreme volume with a large down move, so the premium neither confirms nor refutes SC reversals. I found no peer-reviewed study of "climactic volume plus wide range" reversals in US stocks.

**Practitioner statistics [PRACTITIONER, not peer-reviewed]**
- Bulkowski volume study: patterns with above-average breakout volume failed to rise 10% in 14% of cases, versus 5% for below-average volume. A high-volume breakout adds only about 1.8 percentage points of gain. His trading quiz, using a 5% failure threshold, says above-average breakout volume helped in 79% of patterns. The results conflict because the failure definitions differ — [thepatternsite.com Volume Study](https://www.thepatternsite.com/VolumeStudy.html); [Trading Quiz](https://www.thepatternsite.com/TradingQuiz.html).
- Spring backtest on gold (XAUUSD 2010–2026, 324 variants): losses on H1 and H4. The best in-sample setting went from +0.23R per trade (2010–17) to −0.27R per trade (2018–26). The daily timeframe produced only 30–55 trades and none was statistically significant — [MQL5 blog 782618 (search summary; unverified)](https://www.mql5.com/en/blogs/post/782618).
- A broker-education claim reports NAS100 H4 springs: 38 setups, 73.7% wins, profit factor 7.27. The sample is tiny and the source has a commercial interest — reported in the same search (source page not identified). Treat as anecdote.
- Failure-rate claims of "50–70% of intraday breakouts fail" are unverified blog content — [fortraders.com](https://fortraders.com/blog/false-breakouts-why-they-happen-how-to-trade).

### Inferences
- [INFERENCE] The strongest peer-reviewed support for spring and upthrust *mechanics* is Osler's finding that stop orders cluster just beyond salient levels and cause cascades. A move through support that sweeps stops and then reverses is a microstructurally plausible event. This does not show that trading it is profitable after costs in US equities.
- [INFERENCE] The TRB literature pattern is: in-sample edge, then decay after publication or after the 1980s. This fits SOS/breakout-style rules too, so out-of-sample and post-2000 testing is essential.

### Gaps
- No peer-reviewed test of springs, UTADs, Weis waves or P&F horizontal counts on US equities was found.
- No rigorous study of "failed breakdown" forward returns in US stocks was found.
- Exact LMW conditional statistics were not retrieved (full text was blocked).

---

## (c) Algorithmic detection of Wyckoff structures

### Takeaway
Algorithmic Wyckoff work is almost entirely practitioner code: TradingView Pine scripts, MQL5 articles and finite-state-machine (FSM) Expert Advisors. There is one arXiv paper (LSTM, FX) of uncertain rigour. Common building blocks:
- pivot or zigzag swing detection;
- range bounds from SC and AR pivots;
- volume and range spikes in units of moving average or ATR;
- a spring rule of the form "breach the pivot low, close back inside within N bars".

Weis-wave implementations aggregate volume per swing and flag shortening of thrust. HMM regime models exist but target bull/bear regimes, not Wyckoff ranges.

### Cited Findings
- arXiv 2403.18839 (2024), "Long Short-Term Memory Pattern Recognition in Currency Trading", focuses on Wyckoff accumulation's trading range and secondary-test phases. It argues for CNNs (spatial) plus LSTMs (temporal). A secondary site attributes it to Pal and claims ">99% accuracy" for ST detection. That figure is unverified: I could not open arXiv — [arXiv](https://arxiv.org/html/2403.18839v1); [JISEM 2024 PDF citing it](https://www.jisem-journal.com/download/60_Wyckoff%20Theory.pdf).
- MQL5, "Automating Classic Market Methods (Part 1): Wyckoff Accumulation and Distribution": an FSM-based Expert Advisor (search summary only; parameters not retrieved) — [MQL5 22628](https://www.mql5.com/en/articles/22628).
- TradingView spring logic: a temporary dip below a pivot low followed by a close back above it, with "recovery must take place within 3 bars". Darwinian's "Buying Climax/Spring" uses a pivot length of 6 bars by default, plus volume and range-spike thresholds. QuantVue makes volume confirmation optional — [Darwinian script](https://in.tradingview.com/script/VC2lJJDY-Buying-Climax-Spring-Darwinian); [QuantVue Wyckoff Springs](https://tradingview.com/script/cI1uqRnB-Wyckoff-Springs-QuantVue); [TradingView wyckofftrading list (Zeiierman Spring & Upthrust Trap)](https://it.tradingview.com/scripts/wyckofftrading).
- Other detectors: "Wyckoff Accumulation/Distribution Detector v3" — [TradingView](https://in.tradingview.com/script/LN3t3Xax-Wyckoff-Accumulation-Distribution-Detector-v3); "WVPO LPS Three-Point Detector" — [TradingView](https://www.tradingview.com/script/FayYOunk/); "Wyckoff Event Detection [Alpha Extract]" — [TradingView search](https://cn.tradingview.com/scripts/search/Wyckoff).
- Weis wave in code: waves are built from closing prices with a reversal threshold, and each wave's cumulative volume is plotted as a histogram. A completed wave is compared with the two prior same-direction waves on volume, price progress and duration. SOT is flagged when price change shrinks across successive waves. The auto-reversal presets come from Weis's ~2011 intraday table — [Weis Wave Close-Extreme](https://www.tradingview.com/script/5VWIvMO8-Weis-Wave-Close-Extreme/); [Weis Wave Max](https://www.tradingview.com/scripts/weiswave).
- A GitHub/Python search returned no Wyckoff spring repos; every result was Pine Script (search result above).
- HMM and regimes: Oelschläger & Adam (arXiv 2007.14874) use hierarchical HMMs on the DAX and S&P 500 because basic HMMs confuse short-term fluctuations with trend changes — [arXiv abs](https://arxiv.org/abs/2007.14874). Nguyen (2018, *IJFS*) uses a 4-state HMM that beats a historical-average forecast for monthly S&P 500 — [RePEc](https://econpapers.repec.org/RePEc:gam:jijfss:v:6:y:2018:i:2:p:36-:d:138097). A 2025 HMM and ensemble regime paper — [AIMS DSFE](https://www.aimspress.com/aimspress-data/dsfe/2025/4/PDF/DSFE-05-04-019.pdf). QuantConnect reports an intraday 3-state HMM with Sharpe 1.9, disputed in the forum by a buy-and-hold comparison — [QuantConnect](https://www.quantconnect.com/research/17900/intraday-application-of-hidden-markov-models/p1).
- Relative strength in code: RS ratio = stock / benchmark, where a rising ratio means outperformance. Wyckoff himself compared raw charts rather than ratio charts — [StockCharts ChartSchool, Wyckoff stock analysis](https://chartschool.stockcharts.com/table-of-contents/market-analysis/wyckoff-analysis-articles/wyckoff-stock-analysis); [FibAlgo Wyckoff Comparative Strength](https://de.tradingview.com/script/vAklWAIP-Wyckoff-Comparative-Strength-FibAlgo/).

### Inferences
- [INFERENCE] No implementation found has published out-of-sample, cost-adjusted results on a US equity universe. The detection logic is reusable, but its value is unproven.
- [INFERENCE] An FSM (SC → AR → ST → Spring/Test → SOS → LPS) is the natural codeable form. It must be run strictly causally (each event confirmed only with data available at that bar) to avoid look-ahead.

### Gaps
- Could not inspect the code or parameters of the MQL5 FSM, the arXiv model, or the Wyckoff Analytics algorithmic-spring article.
- No academic thesis on Wyckoff detection was found.

---

## (d) Critiques, and how practitioners combine Wyckoff with indicators

### Takeaway
The main critiques are:
- subjectivity (variable lookbacks and volume thresholds);
- hindsight labelling (phases are known only once complete);
- selection bias in textbook examples (charts are chosen because they worked);
- weak independent evidence.

Practitioners concede that Wyckoff is discretionary. Practitioner confluence centres on relative strength vs the index (Wyckoff's own emphasis), volume behaviour at springs and tests, and momentum divergence at UTAD and BC.

### Cited Findings
- Critique: identifying ranges and springs requires variable lookbacks and subjective volume thresholds, so backtests overfit noise. The same page claims, without citations, that no top systematic funds use Wyckoff — [evidencefinance.neocities.org/wyckoff](https://evidencefinance.neocities.org/wyckoff) (informal source).
- Practitioners concede the method "does not predict timing or targets". Forcing schematics onto every chart without volume confirmation is a common mistake. Wyckoff is "a discretionary method" — [TradingView "100-Year-Old Edge"](https://www.tradingview.com/chart/GOLD/VrI5R0ab-How-to-Read-Institutional-Manipulation/); [MQL5 blog](https://www.mql5.com/en/blogs/post/782618).
- The only semi-systematic spring test found (gold) failed out of sample (see b) — [MQL5 blog](https://www.mql5.com/en/blogs/post/782618).
- Relative strength: Wyckoff analysed the market first, then bought stocks showing relative strength and shorted those showing relative weakness. Comparisons were made against the market or the industry — [StockCharts Wyckoff stock analysis](https://chartschool.stockcharts.com/table-of-contents/market-analysis/wyckoff-analysis-articles/wyckoff-stock-analysis). Fraser's top-down workflow runs Sector → Industry Group → Stock and blends "Wyckoff analysis and Relative Strength analysis" — [StockCharts "Win the Race with Relative Strength"](https://alb.stockcharts.com/articles/wyckoff/2018/04/win-the-race-with-relative-strength.html); [Sectors, Groups, Stocks](https://my.stockcharts.com/articles/wyckoff/2017/02/sectors-groups-stocks.html); [In Gear with RS](https://my.stockcharts.com/articles/wyckoff/2017/01/in-gear-with-relative-strength.html).
- Relative strength / momentum has independent academic backing as a cross-sectional factor. That literature was outside this search, so no citation is given here (see Gaps).

### Inferences
- [INFERENCE] Market-structure drift since the 1930s works on several fronts:
  - **Volume is fragmented.** Off-exchange and dark-pool volume and ETF creation/redemption flows mean consolidated volume no longer maps cleanly onto "Composite Man" absorption.
  - **HFT changes intraday stop-runs.** It makes them more frequent and faster, which helps intraday spring analogues more than daily or weekly ones.
  - **Index and passive flows move many stocks together.** This weakens single-stock "campaign" interpretations and strengthens the case for measuring relative strength against the index or sector.

  None of this is backed by a source retrieved in this session (see Gaps).
- [INFERENCE] Selection bias: schematic examples in books and on StockCharts are hand-picked successes. A fair test must count every candidate TR, including ones that broke down after a "spring".

### Gaps
- No sourced quantitative evidence was retrieved on RSI divergence at UTAD, or on how dark pools, HFT and ETFs affect Wyckoff signals.
- Academic momentum/RS citations (e.g. Jegadeesh & Titman 1993) were not fetched in this session.

---

## Proposed objective, codeable definitions (daily bars, US equities, swing-to-position)

### Takeaway
Below is a causal FSM specification. Parameters come from the sources above where they exist; the rest are [INFERENCE] defaults to be tuned with walk-forward validation. Notation: ATR = ATR(14); RVOL = volume / SMA(volume, 50); spread = high − low; CLV = (close − low) / (high − low); pivots are confirmed with k bars on each side.

### Cited Findings (parameter provenance)
- Pivot length 6 and range/volume-spike thresholds come from the Darwinian script; the 3-bar recovery window for springs comes from TradingView spring scripts — [Darwinian](https://in.tradingview.com/script/VC2lJJDY-Buying-Climax-Spring-Darwinian); [TradingView wyckoffspring list](https://it.tradingview.com/scripts/wyckoffspring).
- The rule that a spring must not close at the low, with tails being key, comes from Wyckoff Analytics — [Wyckoff Analytics](https://www.wyckoffanalytics.com/identifying-wyckoff-springs-with-algorithmic-trading-strategies).
- SC/BC = widening spread plus heavy volume; ST = narrower spread, lower volume, near the SC price; SOS = rise to resistance on expanding spread and volume; LPS = higher low on diminished spread and volume — sources in section (a).
- P&F horizontal count from the LPS line — [MQL5 22472](https://www.mql5.com/en/articles/22472).

### Inferences (the proposed definitions)
- **Selling Climax (SC):** a bar where all of the following hold:
  - close is at a 50-day low, or the bar is ≥ 3×ATR below the 20-day high (prior downtrend: close < SMA50 and SMA50 slope < 0);
  - spread ≥ 2×ATR;
  - RVOL ≥ 2.5, or volume z-score(50) ≥ 2;
  - preferably CLV ≥ 0.4 (absorption shown by a lower tail), or a CLV ≥ 0.5 bar within the next 2 bars.

  **BC** is the mirror: 50-day high after an uptrend, spread ≥ 2×ATR, RVOL ≥ 2.5, CLV ≤ 0.6.
- **Automatic Rally (AR):** the highest high within 3–15 bars after the SC that is ≥ 1.5×ATR above the SC low (confirmed as a swing-high pivot, k=3). **TR top** = AR high and **TR bottom** = SC low.
- **Trading Range valid:**
  - width (top − bottom) between 1.5×ATR and 25% of price;
  - after ≥ 15 bars, ≥ 80% of closes lie inside [bottom − 0.25×ATR, top + 0.25×ATR];
  - an optional regime check: ADX(14) < 20, or HMM state = "range".

  The TR is invalidated if two consecutive closes lie > 0.5×ATR beyond either bound without the spring/UT logic below.
- **Secondary Test (ST):** a swing low within 0.5×ATR of the SC low (undercut allowed up to 0.5×ATR) with:
  - volume ≤ 0.7× SC volume, or RVOL < 1.2;
  - spread ≤ 0.7× SC spread;
  - ≥ 5 bars after the AR.
- **Spring:**
  - low < TR bottom by between 0.1×ATR and 1.5×ATR, at least 20 bars into the TR;
  - a close back above TR bottom within ≤ 3 bars;
  - the penetration bar's CLV ≥ 0.4 (not closing at the low);
  - optional label by volume: RVOL < 1.0 = "low-supply spring" (preferred, needs no test); RVOL ≥ 1.5 = "high-volume spring" (requires a Test).
- **Test (of spring):** a swing low within 10 bars of the spring that holds above the spring low, with volume ≤ 0.6× spring volume and spread ≤ 1×ATR.
- **SOS:** a close above TR top + 0.25×ATR, or a rally from the spring/test that reaches the TR top, with all of:
  - spread ≥ 1.2×ATR on the thrust bar(s);
  - RVOL ≥ 1.5;
  - close in the top third of the bar.

  A Weis-wave version requires the up-wave's cumulative volume to exceed the prior two down-waves.
- **LPS (and BU):** after the SOS, a pullback that holds above the TR midpoint (Phase D LPS) or retests TR top from above (BU), with:
  - the pullback low ≥ the prior swing low (a higher low);
  - average RVOL < 1.0 and average spread < 1×ATR;
  - a retracement ≤ 50% of the SOS leg.

  Entry trigger: close above the LPS pullback's first-bar high. Set the P&F count line at the LPS.
- **UTAD:** inside a distribution TR (BC → AR down → ST), at least 20 bars in:
  - high > TR top by between 0.1×ATR and 1.5×ATR;
  - a close back below TR top within ≤ 3 bars;
  - the breakout bar's CLV ≤ 0.6.

  Confluence: bearish RSI(14) divergence versus the BC high (price higher, RSI lower). **SOW** = close below TR bottom with spread ≥ 1.2×ATR and RVOL ≥ 1.5. **LPSY** = a weak rally (RVOL < 1, spread < 1×ATR) failing below the TR bottom or midpoint.
- **Relative-strength filter (Wyckoff's emphasis):**
  - RS = close / SPY, or the sector ETF;
  - long setups require RS > SMA(RS, 50) and RS making a higher low at the spring versus the SC;
  - short setups mirror this.
- **Effort vs result:** per swing, compute result/effort = |Δprice| / (cumulative volume / average swing volume). A falling ratio on successive same-direction waves = SOT (Weis).
- **Validation protocol:**
  - point-in-time S&P 500 / Russell 1000 constituents, to avoid survivorship bias;
  - strictly causal event confirmation (pivots lag by k bars);
  - log every TR candidate, not only completed schematics;
  - forward returns at 20, 60 and 120 days versus the benchmark;
  - White Reality Check or deflated Sharpe across parameter grids;
  - pre-2010 vs post-2010 split to test structural decay (per the STW finding).

### Gaps
- None of these thresholds has been validated in a published US-equity study. They are starting points for testing, not proven settings.
