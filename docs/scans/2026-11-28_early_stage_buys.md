# Early-stage, strong-fundamental stocks with a recent BUY (scan of 28 Nov 2026)

How this was made:
- A research agent built a list of 241 younger growth companies: `tools/backtest/tickers/early_stage_candidates_2026-11.csv`.
- `tools/backtest/scan_signals.py` replayed the current indicator defaults (A+G, quality gate from SEC annual data) on each stock up to 27 Nov 2026. 13 stocks had a BUY since 1 Oct 2026 that is still open.
- Four research agents then checked each company's Q3 2026 numbers and news. Their full notes with sources are below.
- Valuations are the agents' own estimates. This is research, not investment advice.

| Ticker | BUY (replay) | Close 27 Nov | Stop / trend-sell level | Gate route | Fundamentals | Early stage? | Take |
|---|---|---|---|---|---|---|---|
| CHYM Chime | 18 Nov @ 32.22 | 33.65 | stop 28.18 | leader | Strong: rev +32% (accelerating), GM 90%, profitable, FCF ~$399M 9M | **Yes** | Best fit |
| ASND Ascendis | 19 Nov @ 255.96 | 279.48 | stop 232.61 | LOW DATA (IFRS filer) | Strong: rev +73%, newly profitable, OCF €189M | **Yes** | Good fit; one-product concentration |
| GKOS Glaukos | 18 Nov @ 233.08 | 264.06 | stop 199.88 | leader | Mixed-strong: sales +58%, GM 85%, breakeven | **Yes** | Rich (~20x sales); iDose Medicare coverage risk |
| SIBN SI-BONE | 30 Oct @ 21.23 | 25.03 | stop 18.89 | leader | Mixed: rev +14.5%, GM 79%, small loss | Yes | Near analyst targets |
| ONC BeOne | 2 Nov @ 361.27 | 419.29 | trend 323.86 / stop 330.28 | leader | Strong: rev +34%, FCF $474M | No (large cap) | Solid, not early stage |
| ARGX argenx | 18 Nov @ 941.25 | 994.54 | stop 856.07 | LOW DATA (IFRS filer) | Strong: sales +54%, net profit $506M | Partly | Binary Phase 3 readout Dec 2026 |
| ELF e.l.f. | 17 Nov @ 111.21 | 112.98 | stop 95.58 | leader | Strong but H2 guide only +7-10% | Partly | Growth slowing |
| SN SharkNinja | 17 Nov @ 220.12 | 236.98 | stop 197.95 | leader | Strong | No (mature) | Rich after 2.5x rally |
| PGNY Progyny | 27 Oct @ 27.72 | 36.41 | stop 26.84 | score 81% | Strong: no debt, buybacks | No (mature) | Already +31% |
| SLDE Slide | 5 Nov @ 24.85 (adj.) | 24.37 | stop 22.20 | leader | Very profitable insurer, hurricane exposure | Partly | Cyclical peak margins |
| BRZE Braze | 19 Nov @ 46.24 | 46.51 | - | leader | Being acquired by Salesforce at $47.50 cash | - | **False signal (takeover)** |
| BOW Bowhead | 14 Oct @ 33.99 | 34.05 | - | leader | Being acquired by American Family at $34.00 cash | - | **False signal (takeover)** |
| PAYO Payoneer | 9 Oct @ 7.14 | 7.19 | - | score 71% | Being acquired by Nuvei at $7.40 cash | - | **False signal (takeover)** |

Notes:
- "LOW DATA" means no US-GAAP data was found in SEC filings, so in the replay the price rules decided. In TradingView the score may differ, so check the Data coverage row.
- Stops: the initial stop (3×ATR, at most 15% below) or the 10×ATR trailing stop, whichever is higher. The trend sell is checked at month-end: close more than 2% below the SMA 200.
- Lesson: stocks under a cash takeover offer creep toward the deal price, and the trend rules read that as a BUY. Ignore BUYs on stocks with a pending cash takeover.


---

# Research A: ONC, ARGX, ASND, GKOS (as of 28 Nov 2026)

How to read this: quarterly figures come from company releases (SEC 6-K/8-K, or press releases mirrored on finviz) unless noted otherwise. I worked out market caps as (share count from the latest release) x (27 Nov close you gave me), so they are approximate. P/S multiples are approximate too. I found no reliable quoted forward P/E for any of the four, so forward P/E is "not verified" throughout.

---

## 1. ONC: BeOne Medicines (formerly BeiGene). BUY 2 Nov @ 361.27, close 419.29 (+16%)

**Business:** A global oncology company, profitable and run from the US, Switzerland and China. Its main product is BRUKINSA (zanubrutinib, a BTK inhibitor for CLL and other B-cell cancers), followed by TEVIMBRA (a PD-1 antibody).
**Growth drivers:** BRUKINSA taking share in the US and EU (US sales passed $1.0B in the quarter). TEVIMBRA label expansions. A pipeline in heme and solid tumors: the BTK degrader tacabrutideg, the BCL2 inhibitor sonrotoclax/BEQALZI, and BGB-B2033 in liver cancer (HCC).

**Latest quarter: Q3 2026 (reported 5 Nov 2026)**
- Total revenue **$1.89B, +34% y/y**. Product revenue $1.855B (+33%). BRUKINSA $1.391B (+33.7%), TEVIMBRA $243M (+27.6%).
- Gross margin on product sales **88% GAAP** (86% a year earlier), 90% adjusted.
- GAAP operating income **$419M** (+157%). Non-GAAP operating income $612M. GAAP net income **$385M** (diluted EPS $3.28 per ADS).
- Operating cash flow $509M. **Free cash flow $474M** (+34%).
- Cash about **$5.87B** vs debt about **$1.07B**, so net cash of about $4.8B.
- Dilution: diluted ADS 117.3M vs 114.5M a year ago, **about +2.4% y/y**.
- FY26 guidance raised: revenue **$6.9–7.0B** (from $6.6–6.8B). GAAP operating income $1.2–1.3B.
- Sources: [SEC 8-K Ex. 99.1](https://www.sec.gov/Archives/edgar/data/0001651308/000162828026070469/exhibit991-q32026earningsr.htm), [10-Q](https://www.sec.gov/Archives/edgar/data/0001651308/000162828026070477/bgne-20260930.htm), [investingnews](https://investingnews.com/beone-medicines-announces-third-quarter-2026-financial-results-and-business-updates/)

**Valuation (approximate, my calculation):** about 113–117M ADS x $419 gives a **market cap of about $48–49B**. That is **about 7x FY26 revenue guidance**. Forward P/E not verified. Normalized Q3 EPS was $3.64 vs a $2.34 consensus ([Earnings Whispers via finviz](https://finviz.com/news/418709/beone-medicines-beats-big-and-raises-guidance-again-as-brukinsa-tops-1-billion-in-the-us-but-the-2027-setup-gets-harder)).

**News and price action:**
- The stock set a 52-week high of $388.66 on 21 Oct and then pulled back to about $370 by 31 Oct ([Investing.com](https://www.investing.com/equities/beigene)). I could not verify a specific reason for the late-October dip; it looks like a pre-earnings pullback. Our BUY on 2 Nov came just before the report.
- After the Q3 beat and guidance raise on 5 Nov, the stock rose about 5.9% in one session to about $400 ([Weiss Ratings](https://weissratings.com/en/instant-news-alerts/beone-medicines-ag-onc-up-5-8-time-to-strike)) and set a new high of $410.71. It closed at $419 on 27 Nov.
- Catalysts: FDA Priority Review for BRUKINSA in the MANGROVE study (first-line mantle cell lymphoma), with data at ASH in Dec 2026. FDA approval of TEVIMBRA in first-line HER2+ gastric cancer. TEVIMBRA approved in Japan. A collaboration with Revolution Medicines.

**Risks:**
- The 2027 setup is harder. The Medicare Part D change turns pricing into a flat-to-slight headwind. Xgeva biosimilar erosion has started, and China volume-based procurement exposure is growing. Q3 included about $50M of US order-timing benefit, and the guidance implies Q4 revenue flat to down vs Q3.
- The tacabrutideg accelerated-approval filing slipped to mid-2027. BRUKINSA concentration is about 74% of revenue.
- China and US geopolitical risk, plus a one-time Q4 tax-valuation-allowance gain that will inflate GAAP EPS.

**Verdict: STRONG fundamentals, but NOT early stage.** It has $7B of revenue, a GAAP profit, about $1.8B+ of annualized FCF and net cash, so it is a high-quality, maturing growth story (34% growth) rather than a young one.

---

## 2. ARGX: argenx. BUY 18 Nov @ 941.25, close 994.54 (+5.7%)

**Business:** An immunology biotech (Netherlands/Belgium) whose franchise is VYVGART / VYVGART Hytrulo (efgartigimod, an FcRn blocker) for generalized myasthenia gravis (gMG) and CIDP.
**Growth drivers:** VYVGART uptake in gMG and CIDP, including in patients who test negative for the usual antibody. New indications: myositis (IMNM sBLA filing by YE26), pediatric gMG (PDUFA Feb 2027), ocular MG, and ITP. Empasiprubart (C2 inhibitor) in MMN and CIDP. FB102 in celiac disease, via the roughly $2.1B Forte acquisition. Its "Vision 2030" plan targets 50k patients and 10 indications.

**Latest quarter: Q3 2026 (reported 22 Oct 2026)**
- Product net sales **$1.721B, +54% y/y** (+13% q/q). Total operating income $1.751B.
- Gross margin **about 90%** (cost of sales $165M; my calculation).
- Operating profit **$486M**. Net profit **$506M** (diluted EPS $7.80). SG&A included about $150M of Forte deal costs.
- Operating cash flow / FCF: **not verified** (not in the release).
- Cash plus current financial assets **$3.7B** (down from $4.4B at YE25 because of the Forte deal). **No financial debt disclosed.**
- Dilution: diluted weighted shares 64.9M vs 66.4M a year ago (**no dilution, about -2%**). Basic shares 62.7M vs 61.4M (+2%).
- Guidance: combined R&D + SG&A of about $4B for 2026. No revenue guidance.
- Note: Investing.com shows "revenue $1.56B, EPS $6.97 vs $7.02" for Q3. That conflicts with the release, so I used the company figures.
- Sources: [SEC 6-K Q3 release](https://www.sec.gov/Archives/edgar/data/0001697862/000169786226000034/a02earningspressreleaseq3.htm), [RTTNews](https://www.rttnews.com/3701869/argenx-q3-net-income-rises-as-vyvgart-sales-increase.aspx), [Quartr](https://quartr.com/events/argenx-se-argx-q3-2026_F9WnuhsK)

**Valuation (approximate):** about 62–63M shares x $995 gives a **market cap of about $62B**. FY26 sales are about $6.2–6.3B (9M $4.53B plus a Q4 at the Q3 level), so **P/S is about 10x**, or about 9x on the Q3 run rate. Forward P/E not verified. Average analyst target about $1,151 ([Investing.com](https://www.investing.com/equities/argenx)).

**News and price action:**
- The 52-week high was $1,072.75 on 2 Sep ([SwingTradeBot](https://swingtradebot.com/equities/ARGX)). The stock fell to about $860–890 around the Q3 report. Analysts (Jefferies) cited higher-than-expected operating expenses and Forte deal costs ([RTTNews](https://www.rttnews.com/3701869/argenx-q3-net-income-rises-as-vyvgart-sales-increase.aspx); price reports conflict between sources).
- 7–11 Nov: the Phase 3 ALKIVIA study met its primary endpoint in myositis (late-breaker at ACR) ([finviz](https://finviz.com/news/418696/argenx-presents-phase-3-alkivia-data-at-acr-convergence-2026-showing-rapid-and-sustained-improvement-with-efgartigimod-in-autoimmune-myositis)). The stock was about $942 on 19 Nov ([AAII](https://www.aaii.com/investingideas/article/555130-why-argenx-se8217s-argx-stock-is-up-541)) and about $986 on 25 Nov. I found no specific news for the late-November move; it looks like positioning before the December readout.
- **Near-term binary event:** Phase 3 EMPASSION (empasiprubart vs IVIg in MMN) topline data in **Dec 2026**.

**Risks:**
- Single-product concentration (efgartigimod is essentially all revenue). Rising competition from other FcRn blockers (nipocalimab, batoclimab) and complement inhibitors in gMG and CIDP.
- Rising operating expenses (about $4B) plus M&A, and the binary pipeline readouts (EMPASSION Dec 2026, ADVANCE-NEXT ITP 1H27).
- The valuation already prices in substantial success at about 10x sales.

**Verdict: STRONG fundamentals, "early stage" only partly fits.** It grows 54% with about a 90% gross margin, a GAAP profit and a debt-free balance sheet, but it is already a $62B, $6B+ revenue franchise. It is a mid-life compounder still in its label-expansion phase, not a young story.

---

## 3. ASND: Ascendis Pharma. BUY 19 Nov @ 255.96, close 279.48 (+9.2%)

**Business:** A Danish rare-endocrine biotech that uses its TransCon long-acting technology. Products: YORVIPATH (palopegteriparatide for hypoparathyroidism), SKYTROFA (weekly growth hormone) and YUVIWEL (navepegritide / TransCon CNP for achondroplasia; US accelerated approval Feb 2026).
**Growth drivers:** The YORVIPATH ramp in the US and EU. The YUVIWEL US launch, with an EU approval decision expected Q4 2026 (positive CHMP opinion, 10-year orphan exclusivity) and a German launch in Q1 2027. Label expansions: hypochondroplasia Phase 3, adults, and a CNP+hGH combination. Long-term targets are €5B revenue by 2030 and €10B by 2035.

**Latest quarter: Q3 2026 (reported 12 Nov 2026), in EUR**
- Total revenue **€370M vs €214M, about +73% y/y**. Product revenue €366M, **+89%**: YORVIPATH €291M (+103%), SKYTROFA €59M, YUVIWEL €16M.
- Gross margin **about 92%** (cost of sales €28M).
- IFRS operating profit **€125M** (34% margin) vs €11M a year ago. Non-IFRS operating profit €156M (42%). IFRS net profit **€74M** vs a €61M loss a year ago.
- **Operating cash flow €189M** in Q3 (€463M over 9 months). FY26 operating cash flow guidance **≥ €600M**.
- Cash **€964M** (YE25: €616M). Borrowings about €448M. The convertible notes (€685M at YE25) show zero at 30 Sep; how they were settled is **not verified**.
- Shares: 66.4M ordinary (including 0.8M treasury); diluted weighted 68.7M. Buybacks of about $459M YTD (a $400M program was authorized 15 Sep), so **net dilution is now roughly flat or negative** (y/y change not verified).
- Sources: [press release via finviz](https://finviz.com/news/421573/ascendis-pharma-reports-third-quarter-2026-financial-results), [Earnings Whispers via finviz](https://finviz.com/news/421902/ascendis-pharma-beats-as-yorvipath-scales-and-margins-jump-but-the-42-margin-flatters-the-run-rate), [Panabee](https://www.panabee.com/news/ascendis-earnings-q3-2026), [TipRanks/TheFly](https://www.tipranks.com/news/the-fly/ascendis-pharma-reports-q3-eps-eur-1-00-vs-eur-0-72-last-year-thefly). Note: TheFly headline shows EPS €1.00, while the release shows €1.08 diluted IFRS; the small difference is not reconciled.

**Valuation (approximate):** about 65.6M shares x $279 gives a **market cap of about $18.3B** (Schwab showed $17.3B at an earlier price). The Q3 annualized revenue run rate is about €1.48B (about $1.7B), so **P/S is about 11x on the run rate**. Trailing P/S is higher, roughly 13–14x, but not verified because I don't have a precise TTM figure. Forward P/E not verified.

**News and price action:**
- 15 Sep: the stock fell 13% to $230 on the day the $400M buyback was announced. The cause was not explained in the source ([RTTNews](https://www.rttnews.com/story.aspx?Id=3691214)). The low was $219.52 on 8 Oct.
- The stock ran up to $259 before the 12 Nov report (the September high was $272.47). Q3 was a beat with a big margin step-up. The stock was about $256 on our 19 Nov BUY date, so the post-earnings reaction was roughly flat, and it then moved up to $279. The CHMP opinion and the 6 Nov orphan-exclusivity news supported it.
- Catalysts: the EC decision on YUVIWEL (Q4 2026), the hypochondroplasia Phase 3 first patient (Q4 2026), and infant achondroplasia data (Q3 2027).

**Risks:**
- Concentration: YORVIPATH is about 79% of product revenue. US new-patient additions are steady at about 1,000 per quarter rather than accelerating, and the company is ending disclosure of this metric.
- The 42% margin was flattered by low Q3 operating expenses (timing and litigation), so it is a "high-water mark". SKYTROFA growth is weak (about +4% over 9 months).
- Competition in achondroplasia: BioMarin's Voxzogo and an oral FGFR3 competitor expected in 2027. The CNP+hGH combination Phase 3 was redesigned after FDA feedback.

**Verdict: STRONG (newly profitable) fundamentals, and "early stage" fits well.** It just turned GAAP-profitable and cash-generative on its first two launches, has a third launch (YUVIWEL) only starting, and is growing about 73–89%, so it is a young commercial growth story.

---

## 4. GKOS: Glaukos. BUY 18 Nov @ 233.08, close 264.06 (+13%)

**Business:** A US ophthalmic medtech and pharma company focused on glaucoma (iStent micro-bypass stents, iDose TR implant that releases travoprost) and corneal health (Photrexa/Epioxa cross-linking for keratoconus).
**Growth drivers:** **iDose TR** (about $76M in Q3; FY26 expected in the low $280Ms, more than double FY25). **Epioxa**, the first FDA-approved epithelium-on keratoconus therapy (WAC $78,500 per treatment). International glaucoma. A new license for the retinal biologic RO-104. Preliminary 2027 sales target of **$1B**.

**Latest quarter: Q3 2026 (reported 28 Oct 2026)**
- Net sales **$211.0M, +58% y/y**: US glaucoma $118.6M (+47%), corneal health $59.0M (+154%), international glaucoma $33.4M (+13%).
- Gross margin **85.2% GAAP** / 87.7% non-GAAP.
- GAAP operating income **$0.8M** (about breakeven). Non-GAAP operating income $27.3M (vs a $9.3M loss a year ago). GAAP net income **$2.0M** (EPS $0.03). Non-GAAP EPS $0.47.
- Operating cash flow / FCF: **not verified**.
- Cash and investments **$339.8M** (up from $289M at Q2). The release says "no debt" apart from a $66.9M finance lease.
- Shares: 59.2M outstanding, 61.2M diluted. Y/y dilution not verified; it has historically been low single digits.
- Guidance: FY26 sales raised to **$775–785M** (from $680–700M). FY27 preliminary **$1B** (about +28%).
- Sources: [press release via finviz](https://finviz.com/news/410546/glaukos-announces-third-quarter-2026-financial-results), [OCBJ](https://www.ocbj.com/healthcare/glaukos-sets-1b-revenue-target-after-record-q3/), [Earnings Whispers](https://www.earningswhispers.com/epsdetails/GKOS/202609), [MarketBeat call highlights](https://www.marketbeat.com/instant-alerts/transcript-glaukos-q3-earnings-call-highlights-2026-10-28/)

**Valuation (approximate):** 59.2M shares x $264 gives a **market cap of about $15.6B** (IBTimes put it at about $12.3B at $218 on 29 Oct). That is **about 20x FY26 sales and about 15.6x the FY27 $1B target**, the richest multiple of the four. P/E is not meaningful on GAAP; forward P/E not verified.

**News and price action:**
- The stock slid into early October (a low of about $146 per Earnings Whispers). It then jumped **20–26% on 29 Oct** after the record Q3, the guidance raise and the $1B 2027 target ([TIKR](https://www.tikr.com/blog/glaukos-soars-26-on-exceptional-quarter-and-1-billion-2027-sales-outlook), [IBTimes](https://www.ibtimes.com.au/glaukos-shares-jump-record-sales-raised-forecast-1877578)). It reached about $239 on 9 Nov, dipped slightly to $233 at our 18 Nov BUY, and closed at $264.
- October news: positive iDose Phase 4 data with cataract surgery, 3-year Epioxa durability data, and the RO-104 license.

**Risks:**
- **The Medicare LCD for iDose:** 5 of 7 MACs issued draft rules (May 2026) that would require patients to fail drops and SLT before Medicare pays. A final decision is due by about May 2027. Management says iDose could be **flat in 2027** under a restrictive outcome.
- Epioxa execution: prior-authorization friction, a J-code reset and strained field support.
- Valuation of about 20x sales with only breakeven GAAP profit leaves little room for misses.

**Verdict: MIXED-to-STRONG, and "early stage" fits.** Growth is excellent (+58%, guide to $1B), gross margin is about 85% and the balance sheet has net cash with no debt. But GAAP profit has only just reached breakeven, FCF is not verified, and the main driver faces a binary Medicare coverage risk, all at a very high multiple.

---

## Summary table

| Ticker | Q3'26 growth y/y | Gross margin | Profit / cash flow | Mkt cap (approx.) | P/S (approx.) | Verdict | Early stage? |
|---|---|---|---|---|---|---|---|
| ONC | +34% ($1.89B) | 88% | GAAP NI $385M; FCF $474M; net cash about $4.8B | about $48B | about 7x FY26 | Strong | No, maturing large-cap |
| ARGX | +54% ($1.72B) | about 90% | GAAP NI $506M; FCF not verified; $3.7B cash, no debt | about $62B | about 10x | Strong | Partly, scaled franchise still expanding |
| ASND | +73% total / +89% product (€370M) | about 92% | IFRS NI €74M (first sustained profits); OCF €189M | about $18B | about 11x run rate | Strong (newly profitable) | Yes |
| GKOS | +58% ($211M) | 85% | GAAP breakeven ($2M); FCF not verified; no debt | about $15.6B | about 20x FY26 | Mixed-to-Strong | Yes |

---

# Research B: ELF, BRZE, CHYM, SN (as of 28 Nov 2026)

Notes: Figures come from company releases or SEC filings unless marked otherwise. Market caps and multiples are **my approximations** (last close 27 Nov × reported diluted share count). They are not quotes from a data vendor. "Not verified" means I could not confirm the figure.

> **CRITICAL: BRZE is under a definitive cash takeover by Salesforce at $47.50/share (announced 20 Oct 2026).** The stock is a merger-arbitrage instrument capped near $47.50. A trend BUY at 46.24 has at most ~2.7% upside to the deal price and real downside if the deal breaks.

---

## 1. ELF (e.l.f. Beauty) — BUY 17 Nov @ 111.21, close 112.98

**Business:** e.l.f. sells mass-market, value-priced cosmetics and skincare (e.l.f. Cosmetics, e.l.f. SKIN, Naturium, Well People, Keys Soulcare) and, since Aug 2025, the prestige brand **rhode**.
**Growth drivers:** rhode's international rollout (Sephora Europe, 19 countries, ~40% of doors so far); a rebound in core e.l.f. units and market share; international expansion; digital channels.

**Latest quarter: Q2 FY2027 (ended 30 Sep 2026, reported 4 Nov 2026)**
| Metric | Value |
|---|---|
| Net sales | $520.8M, **+51% y/y** (US +25%, international +165%); about 35% organic per a Finviz analysis; 31st straight quarter of growth |
| Gross margin | ~71% (up ~160 bps; IEEPA tariff refunds added ~30 bps in Q2 and ~520 bps YTD) |
| Operating income | $52.4M (vs $7.7M) |
| Net income | $30.0M GAAP (vs $3.0M); adj. EPS $1.21 vs ~$0.62 consensus |
| Adj. EBITDA | $123.4M (24% margin), +86% |
| Operating cash flow | $126.3M for the six months (vs $50.6M); quarterly FCF not verified |
| Cash / debt | Cash $350.8M; total debt $826.7M (rhode acquisition debt), so net debt ~$476M |
| Dilution | Diluted shares 60.1M vs 59.6M (+0.8%), which is low |
| FY27 guidance (raised) | Sales +22–24% ($2.003–2.029B); adj. EBITDA $421–427M; adj. EPS $3.82–3.86 |

**Valuation (approx., 27 Nov):** Market cap ~$6.8B (60.1M × $112.98). Fox Business showed $7.06B on 11 Nov. P/S on FY27 guidance is ~3.4x. Forward P/E is ~29x on adj. EPS guidance. Trailing GAAP P/E is ~80x (Fox Business / Simply Wall St).

**News / catalysts (last ~3 months):**
- The 4 Nov Q2 report beat sales by about 10% and adj. EPS by about 2x, and guidance was raised for the second quarter in a row.
- However, the guidance implies only **7–10% growth in H2**, with Q4 below that range. H2 gross margin is guided down as rhode shifts into lower-margin retail, and H2 adj. EBITDA margin is guided to the low teens because ~$52M of tariff refunds and deferred marketing is being reinvested.
- Q2 included an unquantified rhode pipeline fill, and receivables rose $71M in H1 (Finviz analysis). This tempered enthusiasm after the report.
- Price path: $111.50 before earnings, then a close of $117.98 on 13 Nov (52-week high $123.13). It fell back to ~$111 on 17 Nov and recovered to $113. I could not find a specific news cause for the mid-November dip (not verified). It is plausibly profit-taking from extended levels, about 37% above the 200-day moving average.

**Key risks:**
- A sharp H2 growth deceleration, and possible payback of the rhode retailer load-in.
- Margin dependence on tariffs: the YTD margin was flattered by one-off IEEPA refunds, and China-sourced product remains exposed to tariffs.
- Net debt from the rhode deal plus contingent earnout charges; competition in mass beauty.

**Verdict: Strong fundamentals (with an H2 slowdown caveat). "Early stage" fits only partly.** The company has 31 straight quarters of growth, is profitable and cash-generative, and has minimal dilution. But it is a ~$2B-revenue, established brand whose 51% growth is acquisition- and load-in-boosted, with high-single-digit growth guided for H2. It is a mid-stage compounder, not a young growth story.

Sources: [Company 8-K via last10k](https://last10k.com/sec-filings/elf/0001600033-26-000048.htm), [Retail Dive](https://retaildive.com/news/elf-beauty-q2-earnings-sales-growth-innovation-pricing-power/873868), [Digital Commerce 360](https://www.digitalcommerce360.com/2026/11/10/e-l-f-beauty-q2-sales-grow-51-as-it-embraces-digital-platforms/), [Finviz/Earnings Whispers analysis](https://finviz.com/news/416340/elf-beauty-crushes-q2-and-raises-again-but-guidance-implies-a-sharp-second-half-slowdown), [Fox Business quote](https://www.foxbusiness.com/quote?stockTicker=ELF), [Wedbush quote](https://investor.wedbush.com/wedbush/quote?Symbol=NY%3AELF)

---

## 2. BRZE (Braze) — BUY 19 Nov @ 46.24, close 46.51

**Business:** Braze runs a SaaS customer-engagement platform for cross-channel marketing messaging (push, email, SMS, in-app), increasingly AI-driven.
**Growth drivers (pre-deal):** large-customer expansion (customers at $500K+ ARR up 28%), net retention improving to 110%, AI decisioning products, international expansion.

**Latest quarter: Q2 FY2027 (ended 31 Jul 2026, reported 8 Sep 2026).** Q3 FY27 results are due ~8 Dec 2026.
| Metric | Value |
|---|---|
| Revenue | $227.2M, **+26.2% y/y** (subscription $207.7M); beat ~$220M consensus |
| Gross margin | GAAP 66.8% (vs 67.7%); non-GAAP 68.6% |
| Operating income | GAAP **-$18.1M** (vs -$38.8M); non-GAAP +$22.0M |
| Net income | GAAP -$18.9M (-$0.17/share) |
| OCF / FCF | OCF $24.2M; **FCF +$21.7M** (vs $3.5M); H1 FCF $48.5M |
| Cash / debt | Cash + marketable securities $413.9M; no borrowings (finance leases $15.3M) |
| Dilution | Basic weighted shares 111.3M vs 106.8M, **about +4.2% y/y** (heavy stock-based comp) |
| Other | RPO $1.09B; 2,789 customers (+15%); dollar-based net retention 110% (vs 108%) |
| FY27 guidance | Revenue $910–913M (~23% growth); non-GAAP operating income ~$76M |

**Valuation:** **Salesforce agreed to acquire Braze on 20 Oct 2026 for $47.50 cash per share** (~$5.66B enterprise value, roughly a 58% premium). P/S at the deal price is ~6.2x FY27 revenue on an EV basis. Close is expected in Salesforce's FY2028 (starts Feb 2027), subject to a Braze shareholder vote and regulatory approvals.

**News / catalysts:**
- Before the deal, the stock traded around $25–30 in early October. It jumped ~51–58% on 20 Oct on 64.8M shares of volume and has since sat in a $45.3–46.5 arbitrage band.
- The move into our BUY on 19 Nov was spread narrowing, not a trend. The indicator is effectively reading a merger-arb chart.
- Upcoming: Q3 earnings (~8 Dec), the shareholder vote, and regulatory review.

**Key risks:**
- **Capped upside:** at most ~$0.99 (~2.1%) from $46.51 to $47.50, before time value.
- **Deal-break risk:** regulatory or antitrust issues, or a failed vote. On a break, the stock would likely fall back toward the pre-deal ~$30 range (about -35%).
- The standalone business still loses money on a GAAP basis and dilutes ~4% per year.

**Verdict: Mixed standalone fundamentals; not a trend candidate.** It had solid 26% growth, positive FCF, and a debt-free balance sheet, but GAAP losses and ~4% dilution. "Early stage" no longer applies: the equity story ends at $47.50 cash. **Recommend excluding BRZE from the trend-following list** (merger arbitrage only).

Sources: [Business Wire release (via FinancialContent)](https://www.financialcontent.com/article/bizwire-2026-9-8-braze-reports-strong-fiscal-second-quarter-2027-results), [Nasdaq call highlights](https://www.nasdaq.com/articles/braze-q2-earnings-call-highlights), [Salesforce press release](https://salesforce.com/news/press-releases/2026/10/20/salesforce-signs-definitive-agreement-to-acquire-braze), [Motley Fool 20 Oct 2026](https://www.fool.com/investing/2026/10/20/why-braze-stock-skyrocketed-today/), [Benzinga quote/earnings date](https://www.benzinga.com/quote/BRZE/charts), [FinancialContent price history](https://www.financialcontent.com/quote/NQ%3ABRZE/historical)

---

## 3. CHYM (Chime Financial) — BUY 18 Nov @ 32.22, close 33.65

**Business:** Chime is a US consumer fintech (neobank) offering fee-free checking/savings, debit cards, early pay (MyPay), credit-building and small-dollar Instant Loans, through partner banks. It is buying its sponsor bank.
**Growth drivers:** member growth (+20%), platform revenue (MyPay and Instant Loans, +52%), ARPAM growth (+10%), and the pending Stride Bank acquisition (>$100M expected annual after-tax synergies).

**Latest quarter: Q3 2026 (ended 30 Sep 2026, reported 4 Nov 2026)**
| Metric | Value |
|---|---|
| Revenue | $718.0M, **+32% y/y**, accelerating from +25% in Q1 and +27% in Q2 (payments +22%, platform +52%) |
| Gross margin | 90% (vs 87%); transaction margin 74% (vs 69%) |
| Operating income | **+$34.3M** (vs -$64.7M) |
| Net income | **+$43.7M** GAAP, the third straight profitable quarter; adj. EBITDA $137.3M (19% margin) |
| OCF / FCF | 9-month OCF $421.0M; FCF ~$399M by my calculation (OCF minus capex and capitalized software) |
| Cash / debt | Cash $636.7M + marketable securities $546.3M (~$1.18B); $100M warehouse facility draw |
| Dilution | Q3 weighted diluted shares 400.1M vs 371.8M (the 2025 figure reflects post-IPO basic); basic 380.7M vs 371.8M (+2.4%). Buybacks of $222M YTD partly offset stock-based comp |
| Members | 10.9M active (+20%); ARPAM $270 (+10%) |
| Guidance (raised) | FY26 revenue $2.792–2.802B (+28%); Q4 $757–767M (+27–29%); FY adj. EBITDA $519–524M |

**Valuation (approx., 27 Nov):** Market cap ~$12.8B basic or ~$13.5B diluted (380–400M × $33.65). That is ~4.6–4.8x 2026 revenue guidance. EV/adj. EBITDA is ~23x on 2026 guidance. Forward P/E is not verified. The analyst average target is ~$42.5 (StockAnalysis); Goldman raised its target to $43.

**News / catalysts:**
- On 6 Aug, after Q2, the stock rose +20.6%. It peaked at $34.55 on 9 Sep, pulled back to ~$29.9 before Q3, and closed $30.18 after Q3 on 5 Nov.
- Chime agreed to buy Stride Bank (Central Service Corp.) for **$590M cash** (~1.5x tangible book). Close is expected H1 2027, pending OCC/Fed approval. Stride will become Chime Bank, N.A.
- **S&P MidCap 400 inclusion** (late Nov 2026) added index-buying demand, which likely drove the recovery through $32.97 (17 Nov) into our BUY and to ~$33.4–33.65.
- The autumn pullback looks like a post-September-high consolidation, not a fundamental miss. The cause is not verified.

**Key risks:**
- Credit risk in MyPay/Instant Loans as lending scales, sensitive to the consumer cycle and to regulation (CFPB stance on earned-wage access).
- Bank-ownership execution and regulatory approval: becoming a regulated bank holding company brings capital and supervision burdens.
- Interchange dependence (payments are ~62% of revenue) and possible Durbin-related changes; low-income member base.

**Verdict: Strong fundamentals, and "early stage" fits reasonably well.** Chime is only ~1.5 years post-IPO and newly GAAP-profitable, with *accelerating* 32% growth, 90% gross margin, ~$400M of 9-month FCF, a net cash position and modest net dilution. It is a young growth story transitioning to profitability.

Sources: [Chime 8-K Q3 2026 (SEC)](https://www.sec.gov/Archives/edgar/data/0001795586/000179558626000052/ex991q326.htm), [Chime newsroom](https://www.chime.com/newsroom/chime-reports-third-quarter-2026-financial-results/), [Trefis 18 Nov 2026](https://www.trefis.com/articles/626191/why-did-chime-financial-stock-jump/2026-11-18), [StockAnalysis](https://stockanalysis.com/stocks/CHYM), [Benzinga quote](https://www.benzinga.com/quote/CHYM), [Banking Dive (Stride)](https://www.bankingdive.com/news/chime-buys-stride-bank-590m-acquisition-fintech/829857/), [Chime Stride release](https://www.chime.com/newsroom/chime-announces-agreement-to-acquire-stride-bank/)

---

## 4. SN (SharkNinja) — BUY 17 Nov @ 220.12, close 236.98

**Business:** SharkNinja designs and sells small household appliances (Shark vacuums/cleaning and beauty such as FlexStyle; Ninja kitchen products such as air fryers, blenders, Slushi and coffee) globally.
**Growth drivers:** new-category launches (cooking/beverage +37%, beauty/home environment +46%), international expansion (+25%), rapid product innovation, and a shift of manufacturing out of China to mitigate tariffs.

**Latest quarter: Q3 2026 (ended 30 Sep 2026, reported 4 Nov 2026)**
| Metric | Value |
|---|---|
| Net sales | $1,976.4M, **+21.2% y/y** (domestic +19.4%, international +25.2%) |
| Gross margin | GAAP 59.2% (includes $109.6M IEEPA tariff refund); **adjusted 55.9%** (vs 50.3%, +560 bps) |
| Operating income | GAAP $442.9M (+68.5%); adjusted $425.5M (+47.2%) |
| Net income | GAAP $338.4M (+79%); adj. EPS $2.34 vs $1.50 |
| OCF / FCF | 9-month OCF only $107.4M; **9-month FCF ~-$17M** (OCF minus $124.6M capex, my calculation). Q4 is seasonally the cash-generating quarter; full-year FCF is not verified |
| Cash / debt | Cash $487.8M; debt $708.8M (net debt ~$221M), versus ~$1.4B adj. EBITDA, so leverage is low |
| Dilution | Diluted shares 141.5M vs 142.1M (slightly down); $169.7M of buybacks YTD under a $750M authorization |
| FY26 guidance (raised) | Sales +18–19% (~$7.55–7.62B on FY25 $6.40B); adj. EPS $6.65–6.75; adj. EBITDA $1.38–1.39B |

**Valuation (approx., 27 Nov):** Market cap ~$33.5B (141.5M × $236.98). That is ~4.4x 2026 sales and **~35x 2026 adj. EPS**, a rich multiple for an appliance maker. Some aggregator price targets (~$210, StockAnalysis) are below the price and likely stale.

**News / catalysts:**
- Q3 beat and raise on 4 Nov, but the reaction was muted (Finimize: "expectations high"). The 52-week range is ~$83 to ~$225+, with the stock up ~159% in the year to 4 Nov.
- The ~$219 price on 5 Nov, ~$229.5 on 9 Nov, and the dip to ~$220 on 17 Nov look like a market-wide pullback: indices fell sharply around 6 Nov per Mitrade. A stock-specific cause is not verified.
- The recovery to $237 (a new high) came with no specific catalyst found. Heading into holiday season and Q4 (its biggest quarter).
- Remaining IEEPA refunds of ~$35.8M are expected in Q4 (these flatter GAAP results, not adjusted).

**Key risks:**
- **Valuation and expectations:** ~35x earnings after a ~2.5x rally leaves little room for a product miss or slowing growth.
- **Tariffs and consumer discretionary demand:** guidance assumes 10–12.5% minimum tariff rates persist. Appliances are cyclical.
- **Weak YTD cash conversion** (negative 9-month FCF from inventory/receivables build) despite strong earnings; cleaning, the largest category, grew only 4%.

**Verdict: Strong fundamentals; not "early stage".** It has 21% growth at a $7.6B scale, expanding margins, record profits, a buyback and low leverage, which makes it a high-quality growth compounder. But it is a mature, established consumer-hardware franchise, and YTD FCF is weak and seasonal.

Sources: [SharkNinja 8-K Q3 2026 (SEC)](https://www.sec.gov/Archives/edgar/data/0001957132/000195713226000055/exhibit991pressreleaseofsh.htm), [10-Q Q3 2026 (SEC)](https://www.sec.gov/Archives/edgar/data/0001957132/000195713226000056/sharkninja-20260930.htm), [Morningstar/Business Wire](https://www.morningstar.com/news/business-wire/20261104916217/sharkninja-reports-third-quarter-2026-results), [Zacks](https://zacks.com/stock/news/3024792/sn-q3-earnings-beat-estimates-on-margin-gains-2026-outlook-raised), [Finimize](https://finimize.com/content/sn-asset-snapshot), [FY2025 results (Nasdaq)](https://www.nasdaq.com/press-release/sharkninja-reports-fourth-quarter-and-full-year-2025-results-2026-02-11), [Investing.com](https://www.investing.com/equities/sharkninja)

---

## Summary table
| Ticker | Latest Q | Rev growth | Margin / profit | FCF | Dilution | Valuation (approx.) | Fundamentals | Early stage? |
|---|---|---|---|---|---|---|---|---|
| ELF | Q2 FY27 (Sep-26) | +51% (H2 guide +7–10%) | GM ~71%, GAAP profitable | OCF +$126M (H1) | +0.8% | ~$6.8B; ~3.4x sales; ~29x fwd | Strong | Partly (mid-stage) |
| BRZE | Q2 FY27 (Jul-26) | +26% | GM 67%, GAAP op loss -$18M | +$21.7M | +4.2% | Deal $47.50 cash (~$5.66B EV) | Mixed | N/A: being acquired |
| CHYM | Q3 2026 | +32% (accelerating) | GM 90%, GAAP NI +$44M | ~+$399M (9M) | ~+2.4% basic, buybacks | ~$13B; ~4.7x sales | Strong | Yes |
| SN | Q3 2026 | +21% | Adj. GM 55.9%, NI $338M | ~-$17M (9M, seasonal) | -0.4% | ~$33.5B; ~4.4x sales; ~35x fwd | Strong | No (mature) |

---

# Research C: PGNY, SIBN, SLDE (as of 28 Nov 2026)

Prices: closes from stockanalysis.com history pages (fetched 28 Nov 2026). "Computed" means I derived it from reported figures. It is not a quoted metric.

---

## 1. PGNY: Progyny (BUY 27 Oct 2026 @ 27.72, close 27 Nov 36.41, +31%)

**Business:** Progyny sells fertility and family-building benefits to self-insured employers. It runs a curated provider network and bundled "Smart Cycle" plans, and it also sells pharmacy benefits (Progyny Rx).
**Growth drivers:** It wins new employer clients and covered lives (record 2026 selling season: 85+ new clients, 1.3M new lives, near-100% retention). Existing clients expand coverage (about 20% of the base upsold). State IVF mandates help, and some competitors are exiting the market. Progyny Select is a new fully insured product.

**Latest quarter: Q3 2026 (to 30 Sep), reported 4 Nov 2026, after the close.** Source: SEC 8-K Ex.99.1 (sec.gov exhibit991q32026.htm).
| Metric | Q3 2026 | Q3 2025 |
|---|---|---|
| Revenue | $341.3M (+8.9% y/y) | $313.3M |
| — Fertility benefits / Pharmacy | $223.4M (+10.6%) / $117.9M (+5.8%) | |
| Gross profit / margin | $83.7M / 24.5% | $72.8M / 23.2% |
| Operating income | $35.2M (10.3% margin) | $21.5M |
| Net income (diluted EPS) | $26.3M ($0.32) | $13.9M ($0.15) |
| Adj. EBITDA | $58.4M (17.1%) | $55.0M |
| Operating cash flow | $56.6M; TTM $207.2M | $50.7M |
| Cash + marketable securities | $195.6M (down $41.3M q/q because of buybacks) | |
| Debt | None ($200M revolver undrawn) | |
| Diluted shares | 81.2M | 90.2M (**about 10% shrink**, from buybacks: ~11M shares repurchased YTD 2026, ~3M in Q3 for $82.7M; ~$51M left on program) |

- Q3 results against consensus (StockStory): revenue in line (~$340.9M expected) and adj. EPS $0.52 vs $0.51.
- Guidance: Q4 revenue $344.7–364.7M (+8.3–14.6%). FY26 revenue $1.365–1.385B (+5.9–7.5%, or +10–12% excluding a large client lost in 2025), raised at the midpoint. FY26 adj. EPS $2.09–2.13, GAAP EPS $1.30–1.35. 2027 guidance comes in February. Most new lives go live in Q1 2027.

**Valuation (computed, 27 Nov close $36.41):** Market cap is about $2.9B, using the ~79M shares in Q4 guidance. Price/sales is about 2.1x FY26 revenue guidance, P/E is about 17x adj. EPS ($2.11) or about 27x GAAP EPS, and EV/adj. EBITDA is about 11x. StockStory gave a market cap of $2.31B at ~$29.60 before the rally. I did not verify a consensus forward P/E.

**News and why it moved:** The price drifted up from 27.72 (BUY, 27 Oct) to 30.10 into earnings. On **5 Nov it rose +14.2% (to 34.37)**, the day after Q3. The main reasons were the record selling season (1.3M new lives / 85+ clients, which points to stronger 2027 growth), the raised FY midpoint, margin expansion (net income nearly doubled), and the large buyback shrinking the share count. It kept climbing to a 52-week closing high (~37.15 on 16 Nov) and has held ~36. Reports also mention a Truist PT raise and a Canaccord upgrade to Buy (**date not verified**). StockStory described a "muted" first reaction (~$29.60). That conflicts with the +14% close the next day, so I treat it as an early/after-hours print.

**Key risks:**
- Revenue growth is only high single digits in 2026, after a large client loss. The 2027 reacceleration has to show up as new lives launch.
- Low gross margin (~24.5%), because Progyny passes through provider and drug costs. It depends on employer benefit budgets as medical costs rise, and it faces competition from health insurers and other fertility benefit companies.
- Buybacks have used cash: cash fell $41M q/q. Part of the EPS growth comes from the shrinking share count.

**Verdict: Strong fundamentals (profitable, FCF-positive, no debt, shrinking share count), but NOT early stage.** Progyny is a mature, cash-generative mid-cap compounder growing ~9–12%. It is not a young hyper-growth story.

---

## 2. SIBN: SI-BONE (BUY 30 Oct 2026 @ 21.23, close 25.03, +18%)

**Business:** SI-BONE makes medical devices, the iFuse implant family, for sacroiliac-joint fusion and pelvic/sacropelvic fixation and trauma.
**Growth drivers:** U.S. procedure volume grew about 19.5% in Q3, up from ~15% in Q2. Active U.S. physicians are up 16% to 1,770. New products: iFuse Granite / TORQ / Bedrock, and iFuse Granite Onyx (510(k) cleared Sep 2026). New MS-DRG reimbursement from 1 Oct 2026 could raise hospital inpatient payments by up to ~$50k per qualifying procedure. International revenue grew +27%.

**Latest quarter: Q3 2026, reported 2 Nov 2026.** Source: SEC 8-K Ex.99.1 and 10-Q (sec.gov).
| Metric | Q3 2026 | Q3 2025 |
|---|---|---|
| Revenue | $55.7M (+14.5% y/y; US $52.8M +13.9%, Intl $2.9M +27%) | $48.7M |
| Gross margin | 79.3% | 79.8% |
| Operating loss | –$4.4M | –$5.4M |
| Net loss (EPS) | –$3.6M (–$0.08) | –$4.6M (–$0.11) |
| Adj. EBITDA | +$3.0M (excludes ~$5.7M SBC) | +$2.3M |
| Operating cash flow | +$5.9M (Q3); 9M +$4.4M | 9M –$2.4M |
| Free cash flow | 9M –$4.6M (Q3 alone not reported) | 9M –$9.5M |
| Cash + ST investments | $146.3M | |
| Debt | ~$35.7M long-term borrowings | |
| Wtd. shares | 44.9M (**+~4% y/y dilution**) | 43.2M |

- Against consensus: EPS –$0.08 vs –$0.13 (beat). Revenue was ~0.7% above consensus, but down slightly from Q2's $56.0M.
- Guidance: FY26 revenue $231–233M (~15–16% growth) and gross margin ~79% were reaffirmed, not raised. Opex growth guidance was cut to ~10.5% from 12%. Adj. EBITDA is guided positive. The guide implies Q4 growth above 20%.

**Valuation (computed):** Market cap is about $1.1B (~45M shares × $25.03). MarketBeat cited ~$1.08B on 7 Nov. That is about **4.8x FY26 sales** and about 4.5x EV/sales net of ~$110M net cash. It has no GAAP P/E (still loss-making).

**News and why it moved:** The stock reached a 52-week high of ~22.95 on 29 Oct. The BUY bar (30 Oct, 21.23) was a –5.3% day, and it fell another –4.8% on 2 Nov (to 20.22) into the report. **On 3 Nov it jumped +17.6% (to 23.77)** after Q3. Drivers were the EPS beat, procedure volume accelerating to ~19.5%, positive operating cash flow, lower opex guidance, and the Onyx clearance plus DRG reimbursement tailwind. It peaked at ~25.60 (9 Nov) and is now ~25. Needham kept Buy (PT $27, Conviction List) and Truist kept Buy (PT $25). Consensus PT is ~$25 (Benzinga), so the stock trades near target. The CEO sold 75,000 shares on 4 Nov at ~$25.30 (MarketBeat). One Investing.com summary says the stock "fell 7.3%" after earnings. That contradicts the price history and is **not verified**.

**Key risks:**
- Revenue growth stalled at ~14–15% while procedures grew ~19.5%, because a lower-priced mix cut average selling price. Q4 needs >20% growth to meet the held guide. Physician growth and territory productivity growth are slowing.
- Still GAAP loss-making, with negative YTD FCF, ~4%/yr dilution from SBC, insider selling, and management-flagged gross margin pressure in 2027.
- Small company in a niche: exposure to reimbursement and coverage decisions, plus competition in SI-joint fusion (e.g., Globus, Medtronic, PainTEQ-type posterior devices).

**Verdict: Mixed to moderately strong, and early stage fits.** SI-BONE is a young, high-gross-margin medtech near breakeven, with ~15% revenue growth, about 20% procedure growth and a solid balance sheet. It is not yet GAAP profitable or FCF-positive, it dilutes ~4%/yr, and at ~4.8x sales the valuation already prices in reacceleration.

---

## 3. SLDE: Slide Insurance Holdings (BUY 5 Nov 2026 @ 24.85, close 24.37, –2%)

Note on prices: stockanalysis shows an actual 5 Nov close of 26.43. The replay's 24.85 is about 26.43 minus the $1.57 total dividend ($1.50 special + $0.07 regular; record date 23 Nov, payable 30 Nov). So the replay appears to use **dividend-adjusted** prices, and the "–5% day" on 23 Nov is largely the ex-dividend drop.

**Business:** Slide is a tech-enabled Florida-based homeowners and condo property insurer. It grew mainly by taking policies out of Citizens (Florida's state insurer of last resort) and through acquisitions. It IPO'd in June 2025.
**Growth drivers:** Voluntary new business and renewals of policies taken from Citizens, plus expansion beyond Florida: South Carolina, Rhode Island, California E&S, Texas (writing since Oct 2026), and NY/NJ planned. Management expects double-digit growth outside Florida.

**Latest quarter: Q3 2026, reported 27 Oct 2026.** Source: SEC 8-K Ex.99.1 (sec.gov) and Reinsurance News.
| Metric | Q3 2026 | Q3 2025 |
|---|---|---|
| Gross premiums written | $506.6M (+9.3% y/y) | $463.4M |
| Net premiums earned | $333.3M (+37.1%) | $243.1M |
| Total revenue | $361.1M (+35.9%) | $265.7M |
| Net combined ratio | 59.3% (incl. $34.2M cat losses; accident-year ex-cat CR ~54.4%) | 48.5% |
| Loss ratio | 30.4% (accident year ex-cat 25.5%) | 13.7% |
| Net income (diluted EPS) | $138.2M (+24.5%) ($1.09, +37%) | $111.0M ($0.79) |
| ROE | 11.1% quarterly (~44% annualized); 9M 34.2% | |
| Operating cash flow | not disclosed in release (not verified) | |
| Cash + investments | ~$1.55B unrestricted ($700.6M cash + $849.8M investments) | |
| Debt | ~$27.6M LT debt; new $1.07B credit facility | |
| Shares outstanding | 117.3M (vs 123.9M at YE2025; wtd basic 116.8M vs 125.2M), **so shrinking** | |
| Equity / BVPS | $1.30B / ~$11.10 (computed; lower after the ~$184M of dividends) | |

- Against consensus: EPS beat (~$0.82–0.84 consensus). Revenue missed (~$398M expected, –9%, per Earnings Whispers).
- Guidance raised: FY26 GPW $1.90–1.95B and net income $500–520M (from $455–470M). Includes up to $50M of pre-tax Q4 losses from Hurricane Isaias.
- Capital return: $1.50 special + $0.07 regular dividend. No Q3 buyback ($114.1M authorization left). $230.9M repurchased since the IPO.

**Valuation (computed, $24.37):** Market cap is about $2.9B (117.3M shares). That is **about 5.6–5.8x FY26 net income guidance**, about 1.5x FY26 GPW, and about 2.2x book (~2.6x after the dividend). These multiples are very low, as they usually are for Florida cat-exposed insurers with peak-cycle earnings.

**News and why it moved:** The stock fell –2.4% on 27 Oct and **–4.2% on 28 Oct** after Q3. The revenue/GPW growth miss and slowing policy sales outweighed the EPS beat and raised guidance. It drifted lower to ~25.8–26 (unadjusted) through mid-November. The 5 Nov BUY came during this drift. The 23 Nov drop is the ex-dividend date. Consensus PT is ~$24.3 (Benzinga, not verified), roughly at the current price. Quiver reports heavy insider selling: 59 sales and 0 buys in 6 months.

**Key risks:**
- Catastrophe concentration in Florida: one major hurricane season or a reinsurance cost spike can wipe out earnings. Q4 already carries up to $50M from Hurricane Isaias.
- Growth is decelerating: GPW is up only ~9% y/y now, compared with the Citizens-depopulation-fuelled growth of 2024–25. Florida competition and rate adequacy are softening, and growth outside Florida is still small and depends on regulators.
- Peak-cycle margins: a 48–59% combined ratio is far below the industry norm and probably not sustainable. There is also heavy insider selling and a large one-time payout of capital.

**Verdict: Strong current fundamentals (very profitable, ~40% ROE, net cash, shrinking share count, cheap at ~6x earnings), but "early-stage growth" fits only partly.** Slide is a young company (IPO 2025), but it is a cyclical, cat-exposed insurer whose top-line growth has slowed to ~9%. Treat it as a value/cyclical play, not a growth compounder.

---

## Sources
- PGNY Q3 2026 8-K Ex.99.1: https://www.sec.gov/Archives/edgar/data/0001551306/000155130626000163/exhibit991q32026.htm
- PGNY StockStory Q3 deep dive: https://stockstory.org/us/stocks/nasdaq/pgny/news/earnings-call/pgny-q3-2026-deep-dive-new-client-wins-and-margin-expansion-amid-cautious-market-response
- PGNY Kalkine / Zacks coverage: https://kalkine.ca/news/healthcare/can-the-3225-monthly-gain-at-progyny-nasdaqpgny-last-after-its-profit-beat , https://www.zacks.com/stock/news/2807865/progyny-inc-pgny-hits-fresh-high-is-there-still-room-to-run
- SIBN Q3 2026 8-K Ex.99.1: https://www.sec.gov/Archives/edgar/data/0001459839/000145983926000084/exhibit991_q326earningsrel.htm ; 10-Q: https://www.sec.gov/Archives/edgar/data/0001459839/000145983926000086/sibn-20260930.htm
- SIBN Earnings Whispers/Finviz: https://finviz.com/news/413814/si-bone-beats-on-earnings-as-procedure-volume-accelerates-but-flat-revenue-growth-and-a-held-guide-leave-q4-carrying-the-story
- SIBN MarketBeat (insider sale, market cap): https://www.marketbeat.com/instant-alerts/analyst-sibone-nasdaq-sibn-upgraded-at-wall-street-zen-2026-11-07/ ; Needham: https://finance.yahoo.com/news/si-bone-added-conviction-list-122038636.html
- SLDE Q3 2026 8-K Ex.99.1: https://www.sec.gov/Archives/edgar/data/0001886428/000119312526434282/slde-ex99_1.htm
- SLDE Reinsurance News: https://www.reinsurancene.ws/slide-sees-24-5-net-income-growth-in-q326-with-59-3-cor/ ; Earnings Whispers: https://www.earningswhispers.com/article/SLDE/r554 ; Quiver: https://www.quiverquant.com/news/Slide+Insurance+Q3+Revenue+Rises+35.9%25+to+%24361.1+Million
- Price histories: https://stockanalysis.com/stocks/pgny/history/ , https://stockanalysis.com/stocks/sibn/history/ , https://stockanalysis.com/stocks/slde/history/

---

# Research D: BOW and PAYO (as of 28 Nov 2026)

**Headline: both stocks are pending all-cash takeovers.** Their prices are pinned to the deal prices, so the trend-following BUY signals mostly reflect the stocks drifting toward the deal price, not a new trend. Upside is capped at the deal price, or roughly zero if the deal breaks.

| | Indicator BUY | Last close (27 Nov) | Cash deal price | Spread to deal |
|---|---|---|---|---|
| BOW | 33.99 (14 Oct) | 34.05 | $34.00 (American Family) | about -0.1% (trading at or slightly above the deal price) |
| PAYO | 7.14 (9 Oct) | 7.19 | $7.40 (Nuvei) | about +2.9%, close targeted mid-2027 |

---

## BOW: Bowhead Specialty Holdings

**1. Business.** A US specialty P&C insurer, writing mostly on an excess & surplus and specialty basis: casualty, professional liability (D&O, E&O), healthcare liability, plus the "Baleen Specialty" small-account flow business. IPO was in May 2024. Growth drivers have been a hard specialty casualty market, a growing renewal book, and the Baleen build-out (Baleen premiums more than doubled in Q3).

**2. Latest quarter: Q3 2026 (ended 30 Sep 2026)**, from the company 8-K earnings release on SEC.gov:
- Gross written premiums: $256.4M, **+10.8% y/y**. For the first nine months of 2026, GWP was $771.1M, +20.7%. Growth is slowing from roughly 20% toward roughly 10%.
- Net written premiums: $149.9M. Net earned premiums: $150.2M.
- **Combined ratio: 95.9%** (Q3 2025: 95.4%; consensus about 96.2%). The loss ratio rose from 65.9% to 67.3%, and the expense ratio improved from 29.5% to 28.6%. Nine-month combined ratio: 95.7%.
- Net income: $12.9M, -14.7% y/y (diluted EPS $0.38). Adjusted net income: $18.4M, +16% (adjusted EPS $0.54).
- Annualized ROE was 11.2% (adjusted ROE 15.9%). Nine-month ROE was 13.3%.
- Balance sheet: equity $451.1M; book value per share $13.75 (diluted $13.22); debt $146.7M; cash $232.2M plus $40.4M restricted; investments $1.62B, all fixed-maturity available-for-sale securities.
- Shares outstanding: 32.95M. No buyback was disclosed. Operating cash flow was not in the release (**not verified**).
- No earnings call was held because of the pending deal.

**3. Valuation** (my calculations, at $34.05):
- Market cap is about $1.12B (32.95M shares). The deal values the company at about $1.2B.
- P/B is about 2.5x reported book value per share (2.6x diluted).
- P/E is about 19x, using nine-month EPS of $1.33 annualized. This is an estimate; the trailing-twelve-month figure is not verified.
- Price to annualized net earned premiums is about 1.9x.

**4. News and catalysts (last about 3 months):**
- **3 Aug 2026:** American Family Mutual agreed to buy all shares it does not already own (it held about 14.3%) for **$34.00 cash per share**. That is about $1.2B in total and an 11% premium to the 31 Jul close. There is no financing condition. Close is targeted **before the end of 2026**, subject to regulatory and stockholder approval. Leadership (CEO Stephen Sills) and the brand stay. A definitive proxy (DEFM14A) and a Schedule 13E-3 were filed.
- Q3 results in early November were in line on premiums and beat the combined-ratio consensus. Because of the deal, the stock had essentially no reaction.
- I found no November confirmation of the stockholder vote result or of closing (**not verified**).

**5. Key risks:**
- Upside is capped at $34.00 and the stock already trades at about that level. The only remaining payoff is deal completion, which is expected within weeks; after that the stock delists.
- If the deal breaks (regulatory approval or a failed vote), the stock likely falls back toward its pre-deal level of about $30.6, that is $34 divided by 1.11.
- Underlying fundamentals: the loss ratio is creeping up, premium growth is slowing as the specialty casualty cycle softens, and GAAP net income is down y/y.

**6. Verdict: Mixed-to-Strong fundamentals, but "early stage" does not apply as an investment.** It is a young, profitable, growing specialty underwriter: combined ratio around 96%, GWP growth of 11% to 21%, adjusted ROE around 15%. However, the pending $34 cash buyout fixes the stock's value, so the trend BUY at 33.99 is deal-arbitrage noise with no meaningful upside.

**Sources:** [SEC 8-K Q3 2026 release](https://www.sec.gov/Archives/edgar/data/0002002473/000162828026069082/earningsreleaseq32026.htm) · [Reinsurance News Q3](https://www.reinsurancene.ws/bowhead-q326-gwp-rise-10-8-to-256-4m/) · [Insurance Business Q3](https://www.insurancebusinessmag.com/us/news/excess-surplus/bowhead-q3-premiums-rise-10-8-ahead-of-buyout-596100.aspx) · [Webull Q3 vs estimates](https://www.webull.com/news/15859914136708096) · [SEC 8-K deal press release](https://www.sec.gov/Archives/edgar/data/0002002473/000162828026051540/bowheadpressrelease-fina.htm) · [Business Insurance](https://www.businessinsurance.com/american-family-to-buy-bowhead-specialty-for-1-2-billion/) · [Carrier Management](https://www.carriermanagement.com/news/2026/08/03/290705.htm) · [DEFM14A](https://www.sec.gov/Archives/edgar/data/0002002473/000114036126039513/ny20080231x9_defm14a.htm)

---

## PAYO: Payoneer Global

**1. Business.** A cross-border payments and financial platform for SMBs: marketplace sellers, freelancers and B2B exporters, mainly in emerging markets. It handles receiving, holding, converting and paying out funds, plus a card, working capital and merchant checkout. Growth drivers are B2B accounts payable and accounts receivable volume, higher-ARPU SMB customers, and new financial services. A large share of profit comes from interest earned on about $7.5B of customer balances, which shrinks as interest rates fall.

**2. Latest quarter: Q3 2026 (ended 30 Sep 2026)**, from the Payoneer press release:
- Revenue: $276.9M, **+2% y/y**. Revenue excluding interest income: $222.2M, +5%. Interest income: $54.7M, -8%. Revenue **missed** the consensus of about $285M to $287M.
- Volume: $25.3B, +13%. B2B volume: $5.0B, **+59%**. Take rate: 109 bps, down 12 bps.
- Transaction costs were 15.0% of revenue, so the implied transaction margin is about 85%. No GAAP gross margin was reported.
- **Operating income: $25.1M, -31%** (Q3 2025: $36.3M). Net income: $14.9M (Q3 2025: $14.1M); EPS $0.04.
- Adjusted EBITDA: $68.3M, -4%. Excluding interest income it was $13.6M, +16%, meaning the core business without float income is only thinly profitable.
- Cash flow, nine months 2026: operating cash flow $180.4M. My calculation of free cash flow is about $104M: operating cash flow minus $25.5M of PP&E and $50.8M of capitalized software.
- Cash: $362.6M (Dec 2025: $415.5M), plus $7.5B of customer funds, +6%. Debt was not disclosed in the release (**not verified**).
- **Buybacks:** $92.5M in the first nine months. Shares outstanding fell from 348.7M to 340.8M, about -2.3% year to date.
- No guidance was given because of the pending deal.

**3. Valuation** (my calculations, at $7.19):
- Market cap is about $2.45B (340.8M shares). The deal equity value is about $2.75B on a fully diluted basis.
- P/S is about 2.2x Q3 revenue annualized ($1.1B); trailing-twelve-month revenue is not verified.
- P/E is high, roughly 40x to 45x on GAAP EPS of about $0.04 per quarter (**approximate, not verified**). EV/adjusted EBITDA is roughly 7x to 8x on annualized adjusted EBITDA (**approximate**).

**4. News and catalysts:**
- **15 Jun 2026:** Nuvei agreed to buy Payoneer for **$7.40 cash per share**, about $2.75B in equity value, with committed bank financing. The premium is reported as about 10% vs the prior close or about 44% vs the 8 Jun close, depending on the reference date.
- HSR early termination was granted on 28 Jul 2026. Shareholders approved the deal on 14 Sep 2026. Other (non-US) regulatory approvals are pending, and the **targeted close is mid-2027**.
- Q3 results (early November) were a revenue miss, but the stock is pinned to the deal price, so there was little reaction.

**5. Key risks:**
- Upside is capped at $7.40: about 2.9% gross over roughly 6 to 9 months, which is about 4% to 6% annualized. That is not a growth return.
- If the deal breaks (international regulators, financing, or the 2027 timeline), the stock likely reverts to its pre-deal range of about $5 to $6.75, weighed down by stalling revenue.
- Fundamentals: falling interest rates are eroding the high-margin interest income, take-rate compression (-12 bps) offsets volume growth, and GAAP operating income fell 31%.

**6. Verdict: Mixed fundamentals; not "early stage."** Payoneer is a maturing payments platform. Headline revenue growth is only 2% (5% excluding interest), and operating income is falling. Its positives are strong B2B volume growth (+59%), positive free cash flow of about $100M in nine months, and buybacks. The pending $7.40 cash takeover leaves only a small merger-arbitrage spread, so the BUY signal is not a growth-trend entry.

**Sources:** [Payoneer Q3 2026 press release](https://www.payoneer.com/press/payoneer-reports-third-quarter-2026-financial-results/) · [Finviz copy](https://finviz.com/news/416809/payoneer-reports-third-quarter-2026-financial-results) · [EarningsWhispers](https://www.earningswhispers.com/epsdetails/PAYO/202609) · [MarketScale on B2B volume](https://www.marketscale.com/industries/business-services/payoneer-b2b-volume-59-percent-q3-2026-nuvei) · [PYMNTS](https://www.pymnts.com/earnings/2026/payoneer-b2b-volume-surges-59-ahead-of-nuvei-acquisition/) · [Nasdaq on the Nuvei deal](https://www.nasdaq.com/articles/nuvei-acquire-payoneer-275-bln) · [CP24/Reuters](https://www.cp24.com/news/money/2026/06/15/canadas-nuvei-to-buy-payoneer-for-us275-billion-in-cross-border-payments-push/) · [DEFM14A](https://www.sec.gov/Archives/edgar/data/0001845815/000110465926094105/tm2619600-2_defm14a.htm)
