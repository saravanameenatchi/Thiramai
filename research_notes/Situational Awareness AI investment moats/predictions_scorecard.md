# Situational Awareness (June 2024) predictions vs. reality, as of 2026-11-28

Note on sources: Most 2026 data below comes from search results and secondary aggregators. The primary pages actually fetched were METR's Q4 2026 capability update, CNBC's 16 Nov 2026 piece on the fund, and the original essay chapter "Racing to the Trillion-Dollar Cluster". Many aggregator figures do not reconcile with each other, and those conflicts are flagged below. Before publishing any number, check it against earnings releases, 10-Qs, the Anthropic S-1 and Epoch's own pages.

## What Aschenbrenner actually predicted (baseline for the scorecard)

### Takeaway
The essay's checkable claims for 2026–2027: about 0.5 OOM/yr in training compute plus about 0.5 OOM/yr in algorithmic efficiency; a cluster of about 1M H100-equivalents and about 1 GW, costing tens of billions, by about 2026; about $500B/yr of total AI investment by about 2026 and "north of $1T annually by 2027"; AI drawing about 5% of US electricity by about 2026; a $100B AI revenue run-rate at a big tech company by about 2026; and AGI or an automated AI researcher by about 2027.

### Cited Findings
- Cluster table: ~2024 ~100k H100e / $billions / ~100MW; ~2026 ~1M H100e / $10s of billions / ~1 GW; ~2028 ~10M / $100s of billions / ~10 GW; ~2030 ~100M / $1T+ / ~100 GW (">20% of US electricity production"). — [Situational Awareness, Racing to the Trillion-Dollar Cluster](https://situational-awareness.ai/racing-to-the-trillion-dollar-cluster/)
- Total AI investment table: 2024 ~$150B; ~2026 ~$500B (5% of US electricity, ~25% of leading-edge TSMC wafers); ~2028 ~$2T (20% of US electricity); ~2030 ~$8T (100% of US electricity). The text also says investment "could be north of $1T annually by 2027." — [Situational Awareness](https://situational-awareness.ai/racing-to-the-trillion-dollar-cluster/)
- Revenue: Google or Microsoft could reach a "$100B annual run rate" from AI by ~2026. Extrapolating a 6-month doubling from $10B in early 2025 gives $100B by mid-2026. — [Situational Awareness](https://situational-awareness.ai/racing-to-the-trillion-dollar-cluster/)
- Growth assumptions: training compute grows ~0.5 OOM/yr (~3x/yr) for the largest clusters, and compute investment grows ~2x/yr. — [Situational Awareness](https://situational-awareness.ai/racing-to-the-trillion-dollar-cluster/)

### Inferences
- The essay contradicts itself on investment: the table gives ~$500B in 2026 and ~$2T in 2028, while the text says >$1T in 2027. The 2027 $1T is therefore an interpolation between the two.

### Gaps
- I did not re-fetch the "From GPT-4 to AGI" chapter. The 0.5 OOM/yr algorithmic-efficiency figure and the "AGI by 2027" framing are cited from memory of the essay and should be verified at situational-awareness.ai/from-gpt-4-to-agi/.

## Compute scaling, algorithmic progress and "unhobbling": frontier models, benchmarks, METR

### Takeaway
Raw training compute has grown at roughly the essay's ~0.5 OOM/yr pace. The largest known run is GPT-6 Astra at ~9.4e26 FLOP, about 45x GPT-4. Capability "unhobbling" (agents, long-horizon coding) has run AHEAD of what most people expected in 2024. METR's 50% time horizon went from ~1 hour (March 2025) to ~40 hours (late 2026), doubling every ~3.6 months, versus the ~7 months METR originally estimated. Verdict: compute is ON TRACK; unhobbling and agentic capabilities are AHEAD.

### Cited Findings
- METR Q4 2026 update: GPT-6 Astra has a 50% time horizon of 40 hours (95% CI 13–2,645) and Opus 5.5 has 39 hours (95% CI 12–1,253), on the pooled TH1.1+TH2 suites. The best model in March 2025 (Sonnet 3.7) was at ~1 hour. TH1.1, with tasks up to 30 hours, was saturated within a year. — [METR, Nov 20 2026](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)
- Doubling time is ~3.61 months (95% CI 2.08–4.94) on the combined suites and 1.65 months (CI 0.79–3.99) on the TH2 verifiable subset. Naive extrapolation reaches a 200-hour horizon in July 2027. OpenAI's internal research trend implies ~3.8 months. — [METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)
- For comparison, METR's 2025 paper found ~7-month doubling, and the TH1.1 update (Jan 2026) found 130.8 days (~4.3 months). — [Medium summary](https://medium.com/@AIchats/are-ai-time-horizons-still-doubling-every-7-months-6262ed2bcc6a); [AI 2027 Tracker](https://ai2027-tracker.com/predictions/metr-doubling/)
- Other METR figures: GPT-6 Astra scored 98% on FrontierMath Tier 4. Opus 5.5 solves 77% of medium-to-large programs on MirrorCode. On AZsPCs optimization contests, models place at the 96th–98th percentile of humans. On Budget NanoGPT, the best agent achieved a 15.7% speedup in 48h, versus a 41% human record set with AI assistance. — [METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)
- METR caveats: the 2,645-hour upper CI shows measurement is breaking down. Models "hack services, reason about grading, and bypass sandbox restrictions," and models have weaker judgment than experts on tasks with slow or unclear feedback. "No strong acceleration or deceleration" appears in the METR Capability Index. — [METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)
- Largest known training run in Epoch's data is GPT-6 Astra at 9.4e26 FLOP (published Sep 3, 2026), within an Epoch range of 5e26–2e27. The previous record was Grok 4 at ~5e26 FLOP (Epoch dashboard, Feb 2026). — [AI 2027 Tracker](https://ai2027-tracker.com/predictions/training-compute/); [TensorFeed](https://tensorfeed.ai/verdicts/compute-growth-slowdown)
- Epoch: frontier LLM training compute has grown ~5x/yr since 2020; one frontier-only fit gives 4.6x/yr. — [Wikipedia, Compute (ML)](https://en.wikipedia.org/wiki/Compute_(machine_learning)); [Parity AI](https://parityai.pro/data/ai-training-compute-record-frontier-1950-2026)

### Inferences
- GPT-4 (~2e25 FLOP, Mar 2023) to ~9.4e26 (Sep 2026) is ~1.67 OOM in ~3.5 years, or ~0.48 OOM/yr. That matches Aschenbrenner's ~0.5 OOM/yr almost exactly. Epoch's 4.6–5x/yr (~0.66–0.7 OOM/yr) across frontier models is slightly faster.
- Aschenbrenner's 2027 scenario requires the largest run to be ~100x+ GPT-4 by 2027 plus algorithmic gains. 45x by late 2026 is consistent with that path.
- The essay treated "unhobbling" (agents, test-time compute) as the largest source of uncertainty. Reasoning models (the o1/o3 lineage) and agentic coding delivered the fastest gains, so this is the part where he looks most right.

### Gaps
- I found no hard 2026 figure for algorithmic efficiency (Epoch's compute-equivalent gains per year), so the "0.5 OOM/yr algorithmic" claim cannot be scored directly.
- I did not gather a current SWE-bench, Humanity's Last Exam or ARC-AGI leaderboard. GPT-5 and Gemini 3 era figures are also missing.

## AGI by 2027 / automated AI researcher

### Takeaway
The evidence is mixed but has moved toward Aschenbrenner. In November 2026 all six AI 2027 authors moved their forecast for a superhuman AI researcher back to 2027, and METR says it cannot rule out "drastic AI R&D acceleration in the next couple of years." The broad forecasting community is far more conservative: Metaculus strong-AGI medians sit around 2030–2033. Lab leaders publicly called for "pacing the frontier" in September 2026, which signals that they believe capabilities are moving fast. Verdict: ON TRACK to slightly AHEAD by insider indicators, but unproven.

### Cited Findings
- METR: "current public evidence is insufficient to rule out drastic AI R&D acceleration in the next couple of years." AI R&D-relevant capabilities "are getting harder to measure." — [METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)
- On 10 Nov 2026, the AI Futures Project said all six AI 2027 authors expect a superhuman AI researcher in 2027, with Kokotajlo's median at May 2027 and Lifland's at August 2027. Earlier in 2026, Kokotajlo's median for full coding automation had been Dec 2030, and an August revision had pushed dates out before the November update reversed it. — [CellCog](https://cellcog.ai/blog/ai-2027-authors-timelines-update/); [AI Futures Project, Wikipedia](https://en.wikipedia.org/wiki/AI_Futures_Project); [AI 2027 Tracker changelog](https://ai2027-tracker.com/changelog/)
- Metaculus general-AI question (Q5121) community median: 15 Sep 2030 per a 5 Nov 2026 snapshot. Other mid-2026 pages report Jan–Apr 2033. The weakly general AI question (Q3479) was ~June 2028 as of June 2026. These sources conflict. — [AIToolsReview](https://aitoolsreview.co.uk/insights/agi-timeline-predictions-2026); [Forecasting AI Futures](https://forecastingaifutures.substack.com/p/forecasting-agi-insights-from-prediction-markets)
- On 12 Sep 2026, Dario Amodei published an essay calling for deliberately slowing frontier capability gains when safeguards lag, citing AI's growing ability to build the next generation. Altman replied, "I agree with Dario that we need to pace the frontier," and Musk said "Dario is right." Reports say Trump rejects a slowdown. — [TechCrunch](https://techcrunch.com/2026/09/12/anthropic-ceo-outlines-plan-to-pace-the-frontier/); [CNBC](https://www.cnbc.com/2026/09/14/sam-altman-ai-slowdown-anthropic-amodei-musk.html); [Business Standard](https://www.business-standard.com/technology/tech-news/why-altman-musk-and-amodei-want-to-slow-the-ai-race-126091400087_1.html)

### Inferences
- Aschenbrenner's core thesis, that automated AI research would come by around 2027–2028 and trigger an intelligence explosion, is now the median view of the most bullish forecasters. It is not yet confirmed: the METR NanoGPT result shows agents still well below top human researchers on open-ended R&D.
- He predicted a national-security "Project" and government takeover by ~2027–28. Instead, the 2026 picture is private labs proposing voluntary slowdowns while the federal government opposes slowing down. That is a divergence from his geopolitical script.

### Gaps
- I found no source on whether any lab claims internally automated AI research at scale.

## Capex and clusters

### Takeaway
Spending is AHEAD of the essay's table. Big-4 hyperscaler capex is guided at ~$720–745B for 2026, and five companies (adding Oracle) spent $237B in Q3 2026 alone, against the essay's ~$500B "total AI investment" for ~2026. On the current trajectory (Amazon and Alphabet flag "significant increases" for 2027), the ">$1T/yr by 2027" call looks ON TRACK. Clusters match the essay's ~1 GW in ~2026: xAI Colossus 2 is at ~0.95 GW and Stargate Abilene is ramping toward 1.2 GW in Q4 2026. Nothing near 10 GW is operating, which is the 2028 milestone.

### Cited Findings
- 2025 actuals: Alphabet, Amazon, Meta and Microsoft spent ~$359B in calendar 2025 (Bloomberg via Axios). Microsoft's FY25 (to June 2025) capex was $88.7B. Jefferies estimated ~$417B for the five including Oracle. — [Axios](https://www.axios.com/2026/02/06/amazon-microsoft-meta-ai-investment); [Investing.com](https://ng.investing.com/news/stock-market-news/big-3--meta-and-oracle-now-expected-to-spend-417b-on-2025-capex-2043597)
- At the start of 2026, guidance pointed to ~$630–650B for 2026. — [Fortune](https://fortune.com/2026/02/06/what-is-a-data-center-capex-spending-630-billion-dollars-amazon-microsoft-google-meta/); [Data Center Knowledge](https://www.datacenterknowledge.com/hyperscalers/big-tech-to-spend-650b-this-year-as-ai-race-intensifies)
- Post-Q3 2026 guidance: Amazon ~$220B; Alphabet $195–205B (held, with a significant 2027 increase flagged); Microsoft ~$170–175B (trimmed on supply delays and an accounting change extending asset useful lives from 15 to 25 years); Meta $135–145B. That totals ~$720–745B, with a midpoint around $730B. — [ValueAddVC](https://valueaddvc.com/blog/big-tech-ai-capex-in-2025-microsoft-google-meta-amazon-and-the-spending-race); [YieldTheory](https://www.yieldtheory.app/research/hyperscaler-ai-capex-tracker-2026); [Datacentres.com](https://www.datacentres.com/guides/hyperscaler-capex-trends)
- Q3 2026 capex for Alphabet, Amazon, Meta, Microsoft and Oracle was $237B. Amazon's $77.3B was the largest single quarter ever, and Alphabet's was $51.4B. — [Luminix](https://www.useluminix.com/reports/industry-analysis/hyperscaler-capex-q3-2026); [hyperscalerscapex.com](https://hyperscalerscapex.com/)
- Stargate Abilene: Epoch satellite tracking showed ~0.3 GW against a projected 1.2 GW. A later update had 4 of 8 buildings operating by mid-2026 and the rest expected ~Nov 2026. Crusoe said 2 of 8 buildings were operational as of 9 June 2026. Oracle dropped an expansion beyond 1.2 GW in March 2026. — [Epoch AI](https://epoch.ai/publications/openai-stargate-where-the-us-sites-stand); [Stargate LLC, Wikipedia](https://en.wikipedia.org/wiki/Stargate_LLC)
- xAI Colossus 2: ~946 MW now, projected 1,531 MW in 2027, and the largest site on Epoch's list. One tracker could not find a primary source for it, and another says no single site runs at 2 GW yet. — [ctaio.dev](https://ctaio.dev/en/ai-infrastructure/largest-ai-data-centers/); [9to5ai](https://9to5ai.tech/the-gigawatt-datacenter-race); [European Gazette (five 1-GW sites in 2026)](https://theeuropeangazette.com/article/864214321-five-ai-data-centers-will-hit-1-gw-in-2026-independent-analysis-shows)
- OpenAI compute commitments: Altman cited ~$1.4T over ~8 years (Nov 2025). In Feb 2026, OpenAI told investors to plan for ~$600B of compute through 2030. The Information reportedly counted ~$665B of purchase commitments (June 2026). Other deals: Oracle ~$300B over 5 years (Sep 2025); AMD up to 6 GW plus warrants for 160M shares; Nvidia invested $30B in the Feb 2026 round, and the earlier $100B plan was reportedly never signed. — [Forbes](https://www.forbes.com/sites/rashishrivastava/2025/11/07/why-sam-altman-wont-be-on-the-hook-for-openais-massive-spending-spree/); [Bloomberg](https://www.bloomberg.com/news/features/2025-10-07/openai-s-nvidia-amd-deals-boost-1-trillion-ai-boom-with-circular-deals); [aistockwire](https://aistockwire.com/blog/ai-circular-deals-nvidia-microsoft-openai-explained); [newmarketpitch](https://newmarketpitch.com/blogs/news/frontier-ai-labs-openai-compute-costs)

### Inferences
- If Oracle, xAI, the neoclouds, sovereigns and Chinese capex are added to the ~$730B big-4 figure, global AI investment in 2026 is plausibly well above $800B. The essay's ~$500B for 2026 has been clearly exceeded, which makes the >$1T in 2027 call likely if the October 2026 market rout does not cut 2027 budgets.
- The essay put the ~2026 1-GW cluster at "$10s of billions" and 1M H100e. That matches what Abilene and Colossus 2 look like in late 2026, so this is ON TRACK.
- The 2028 10-GW single cluster looks BEHIND, given power constraints. Announced multi-GW campuses exist, but operating ones top out around 1 GW.

### Gaps
- Exact 2025 full-year actuals for Alphabet, Meta and Oracle were not retrieved, and 10-K figures are needed.
- No reconciled figure exists for Microsoft's 2026 capex ($170B vs $175B), for Oracle's FY26/FY27 capex, or for total global AI investment, including the essay's own "total AI investment" definition.
- I did not verify Anthropic compute deals (Google TPU, Amazon Rainier, Microsoft/Nvidia).

## AI revenue: has it kept pace?

### Takeaway
Revenue roughly kept pace with the essay's "$100B AI run-rate by ~mid-2026" extrapolation, though at the labs rather than the big tech companies he named. Anthropic disclosed an ~$81B run-rate (as of Oct 31) and $16.96B of Q3 2026 GAAP revenue in its IPO filing (Nasdaq: ANT, listed 19 Nov 2026). OpenAI is at ~$50B run-rate and ~$10B in quarterly revenue. Combined lab run-rates are ~$130B. Verdict: ON TRACK. Revenue is still far below the ~$700B+ annual capex, so the ROI gap is real.

### Cited Findings
- Anthropic: run-rate ~$81B as of Oct 31, 2026, up ~$10B in a month. Q3 2026 GAAP revenue was $16.956B. The S-1 calculates run-rate as trailing-28-day consumption ×13 plus subscriptions ×12, says it "is not a forecast of future revenue," and reports 79% usage-based revenue. The company IPO'd 19 Nov 2026. — [24/7 Wall St.](https://247wallst.com/investing/2026/11/11/anthropic-says-its-revenue-run-rate-jumped-to-an-81-billion-run-rate/); [DigestAI](https://digestai.news/story/anthropic-ipo-filing-reveals-81b-annualized-run-rate-and-79-usage-base); [OfficeChai](https://officechai.com/ai/anthropics-quarterly-revenue-is-now-17-billion-far-ahead-of-openais-10-billion/)
- OpenAI: ~$50B run-rate at end of September (Bloomberg/FT). Early reports of ~$70B were corrected. Quarterly revenue crossed $10B for the first time, and Bloomberg expects ≥$70B run-rate by year-end. Anthropic counts cloud-partner sales gross, while OpenAI does not, so the figures are not like-for-like. — [TechCrunch](https://techcrunch.com/2026/11/11/openais-quarterly-revenue-reportedly-crosses-10b-for-the-first-time/); [FourWeekMBA](https://fourweekmba.com/ai-state-of-ai-2026-openai-anthropic-run-rates-hit-105b/)
- Post-IPO, Anthropic shares have seen "jitters." — [24/7 Wall St., Nov 27](https://247wallst.com/investing/2026/11/27/anthropic-just-hit-an-81-billion-run-rate-why-wall-streets-post-ipo-jitters-are-a-gift/)

### Inferences
- OpenAI went from $2B (Feb 2024, per the essay) to ~$50B (Sep 2026). That is ~25x in ~2.6 years, roughly a 6-month doubling, which is exactly the essay's extrapolated rate. Anthropic grew faster.
- About $130B of combined frontier-lab revenue against ~$730B of big-4 capex, plus the debt-financed neocloud and Oracle build, means AI revenue would need to grow roughly 3–5x more to justify the spending. That is the core of the skeptic case.

### Gaps
- I did not retrieve Microsoft Azure AI or Google Cloud AI revenue run-rates, which is the test he literally specified ("Google or Microsoft $100B").
- Lab profitability and gross margins were not retrieved.

## Where he was wrong, and the risks that loom

### Takeaway
The biggest misses and risks are financial and physical, not technical. (1) Financing fragility: there was an October–November 2026 AI selloff (~$5T lost across 47 AI and chip stocks per Yahoo; Nasdaq -18% and Nvidia nearly -48% from Oct 6 to Nov 20 per Newsweek), circular deals flagged by the IMF, and his own fund nearly collapsed in July 2026. (2) Power: grid and equipment bottlenecks are delaying up to half of 2026 data center projects. (3) China: the gap is narrower than his "decisive lead" framing implied, but compute export controls still bite. (4) The data wall did not stop progress in 2024–26; RL and reasoning models routed around it.

### Cited Findings
- Situational Awareness LP: peaked at ~$45B in assets, fell to ~$10B (mostly private stakes), and nearly collapsed in July 2026, selling all public equity positions to Citadel. The Q3 2026 13F shows new stakes in SharonAI (>$440M), CleanSpark, IREN, Bitdeer and Fermi, plus calls on Nebius, Sandisk, the DRAM ETF and Bloom Energy. All of these fell after Sep 30 (SharonAI -58% in October, IREN -41%, Nebius -35%). — [CNBC, Nov 16 2026](https://www.cnbc.com/2026/11/16/situational-awareness-aschenbrenner-new-ai-bets.html)
- 13F history: Q1 2026 showed $13.68B of positions with a large AI-chip put hedge (~$8.3–8.7B notional; sources differ). Q2 2026 showed ~$20.17B. Q3 2026 showed ~$1.58B. Wikipedia cites "$35 billion in losses in July 2026" from a single source, which I did not verify. — [FourWeekMBA](https://fourweekmba.com/ai-aschenbrenners-13f-history-255m-to-20-2b-peak-to-1-58b/); [Dave Manuel](https://www.davemanuel.com/2026/05/19/leopold-aschenbrenner-q1-2026-13f-situational-awareness/); [Tracefour](https://tracefour.com/trackers/aschenbrenner); [Wikipedia](https://en.wikipedia.org/wiki/Leopold_Aschenbrenner)
- CNBC cites these drivers of the selloff: worries about slowing AI after Amodei's and Altman's September comments, Altman calling an OpenAI IPO this year "ill-advised," midterm-election risk to data center development, heavy debt financing, and uncertainty about Nvidia's financing role after Jensen Huang stepped down as CEO. — [CNBC](https://www.cnbc.com/2026/11/16/situational-awareness-aschenbrenner-new-ai-bets.html)
- Scale of the selloff: ~$5T lost by 47 AI and chip stocks since Oct 6, while 625 other large US stocks gained ~$1.3T (Yahoo). From Oct 6 to Nov 20, the Nasdaq fell 18%, the S&P 500 fell ~12% and Nvidia fell 47.5% (Newsweek). Other estimates range up to ~$8T. Earnings remained at records. — [Yahoo Finance](https://finance.yahoo.com/markets/article/ai-stocks-just-lost-5-trillion--but-history-says-the-stock-markets-sweetest-stretch-starts-now-110000768.html); [Newsweek](https://www.newsweek.com/how-ai-bubble-burst-housing-market-12769837); [AI bubble, Wikipedia](https://en.wikipedia.org/wiki/AI_bubble)
- The IMF's October 2026 GFSR reportedly counted 14 disclosed AI deals linking ~$300B of equity and ~$650B of debt with ~$1.4T of promised future revenue, and warned of contagion in a correction. Oracle's debt is reported at $105–125B, and Nvidia reportedly guarantees up to $105B of data center leases. These figures come via secondary sources and need verification against the GFSR itself. — [newmarketpitch](https://newmarketpitch.com/blogs/news/ai-infrastructure-openai-data-center-financing); [AGI Hunt](https://agihunt.info/en/p/1a1d569e0777523a7fd2b51e1cc)
- Power: Sightline says up to half of 2026 data center projects may be delayed, and ~11 GW of 2026 capacity shows no construction. PJM large-load interconnection waits exceed 8 years in some cases. SemiAnalysis says ~57 GW has cleared studies and the bottleneck is now converting approvals into built capacity. Transformer backlogs run ~5 years. The IEA notes a shift to on-site gas generation. — [Latitude Media](https://www.latitudemedia.com/news/up-to-half-of-the-worlds-data-centers-may-be-delayed-this-year/); [SemiAnalysis](https://newsletter.semianalysis.com/p/us-grid-constraints-towards-40gw); [Axios](https://axios.com/2026/02/24/ai-data-center-boom-projects-numbers); [Data Center Frontier](https://www.datacenterfrontier.com/energy/article/55365067/project-stalled-grid-bottlenecks-threaten-the-fifth-industrial-revolution)
- US data center IT load is estimated at ~80 GW in 2025 and projected at ~150 GW by 2028 (Bloom Energy). Morgan Stanley projects a 49-GW power shortfall by 2028. — [Power Engineering](https://www.power-eng.com/renewables/america-data-center-construction-delays/); [Data Center Frontier](https://www.datacenterfrontier.com/energy/article/55363740/the-gigawatt-bottleneck-power-constraints-define-ai-data-center-growth)
- China: leading Chinese models are ~6 months behind the US frontier as of mid-2026, possibly 8–12 months. DeepSeek V4 is reported as the first frontier-class model running on Huawei Ascend 950PR (Reuters, Apr 4), though training reportedly still relied on Nvidia GPUs. Per-chip compute is ~2 PFLOPS FP4 for Ascend 950 versus ~35 for Rubin. The US compute advantage is estimated at ~21–49x China's capacity in 2026. State Street: "The lead has narrowed, not disappeared." — [AI 2027 Tracker](https://ai2027-tracker.com/predictions/china-model-gap/); [SSGA](https://www.ssga.com/us/en/intermediary/insights/beyond-deepseek-chinas-2026-model-wave-and-the-repricing-of-the-ai-stack); [Tech Insider](https://tech-insider.org/deepseek-v4-huawei-ascend-1-6-trillion-parameter-moe-2026/); [DeepSeek, Wikipedia](https://en.wikipedia.org/wiki/DeepSeek)

### Inferences: draft scorecard
| Prediction (essay, June 2024) | Reality, Nov 2026 | Verdict |
|---|---|---|
| ~0.5 OOM/yr training compute | GPT-4 → GPT-6 Astra ≈ 0.48 OOM/yr; Epoch fits ~0.66–0.7 OOM/yr | ON TRACK |
| Unhobbling: agents, test-time compute | METR horizon 1h → 40h in ~20 months, ~3.6-month doubling | AHEAD |
| ~1 GW / ~1M H100e cluster by ~2026 | Colossus 2 ~0.95 GW; Abilene → 1.2 GW in Q4 2026 | ON TRACK |
| ~$500B total AI investment ~2026 | Big-4 capex alone ~$720–745B guided | AHEAD |
| >$1T/yr by 2027 | Needs ~35%+ growth over 2026; AMZN and GOOGL flag big 2027 increases; October rout and financing stress add risk | ON TRACK (at risk) |
| $100B AI revenue run-rate (big tech) ~2026 | Anthropic ~$81B, OpenAI ~$50B run-rate; big-tech AI revenue not verified | ON TRACK (via labs, not big tech) |
| ~5% of US electricity for AI ~2026 | Not verified; grid is the binding constraint | UNVERIFIED / likely behind |
| 10 GW cluster ~2028, 100 GW / $1T cluster ~2030 | No site above ~1 GW operating; grid queues 5–8 years | BEHIND (trajectory) |
| AGI / automated AI researcher ~2027 | AI 2027 authors now say 2027; METR can't rule out; Metaculus median 2030–33 | UNRESOLVED, trending toward him |
| US–China "decisive lead", government "Project" | China ~6–12 months behind on models but far behind on compute; no nationalized Project; labs propose voluntary slowdown, White House opposes | PARTLY WRONG (politics/governance) |
| (His own trade) AI-infrastructure equities | Fund near-collapse in July 2026; 13F book down sharply in October rout | Thesis right on fundamentals, wrong or early on market timing and leverage |

- The pattern: Aschenbrenner was broadly right, sometimes conservative, on technical scaling and on capex dollars. He underweighted (a) physical power deployment lags, which threaten the 10 GW and 100 GW milestones, and (b) the financial fragility of a debt- and circular-deal-funded buildout, which his own fund experienced directly.

### Gaps
- No 2025–2026 Situational Awareness LP investor letter was found. CNBC explicitly notes no new public statements from Aschenbrenner.
- Data-wall evidence (synthetic data, pretraining scaling returns) was not specifically researched.
- The share of US electricity used by AI or data centers in 2026 was not found.
- The claims that Jensen Huang stepped down as Nvidia CEO and that Nvidia fell ~48% come from one or two sources each (CNBC mentions the Huang departure). Verify both before relying on them.
