# Power and Data-Center Infrastructure: Physical Bottlenecks of the AI Buildout and Listed Moats (as of 2026-11-28)

Context: Aschenbrenner's "Situational Awareness" (June 2024), chapter "Racing to the Trillion-Dollar Cluster", argued that power would be the binding constraint. It projected training clusters of about 1 GW around 2026, about 10 GW around 2028 and about 100 GW around 2030 (more than 20% of US electricity output), and said US electricity generation had grown only about 5% over the previous decade. It named natural gas as the fastest path to that power. — [Situational Awareness, Racing to the Trillion-Dollar Cluster](https://situational-awareness.ai/racing-to-the-trillion-dollar-cluster/). These essay figures come from the essay as I know it; I did not re-fetch the page in this session.

Method note: I used about 15 searches and fetches. Primary sources (SEC 8-Ks and 10-Qs, PJM releases, Wood Mackenzie) are marked where I used them. Many figures come from secondary blogs and aggregators, and I flag those.

## 1. Demand forecasts, interconnection, and equipment chokepoints (turbines, transformers)

### Takeaway
Power is still the binding constraint in late 2026, but the bottleneck is more precisely gas turbines, transformers and switchgear, grid interconnection, and electrical labor, not fuel. Large gas turbines are sold out into 2029–2032 and prices are rising sharply (GE Vernova gas pricing per kW up about 50% in 2026). Forecasts of US data-center load cover a very wide range, which is the main risk to the bull case.

### Cited Findings
**Demand forecasts**
- EPRI (Feb 2026, "Powering Intelligence" update): US data-center peak demand rises from about 21–22 GW in 2024 to 45–94 GW by 2030, or about 380–790 TWh (9–17% of US consumption). EPRI warns that announced MW indicate the pipeline, not near-term peak load. — [EPRI Powering Intelligence 2026](https://esca.epri.com/_astro/2026-02-powering-intelligence-updated-u-s-data-center-scenarios.CqZpC1-r.pdf); [EPRI FAQ](https://restservice.epri.com/publicattachment/96784)
- Grid Strategies (Nov 2025): about 90 GW of 166 GW in forecast US peak-load growth is tied to data centers. Its review of market analyses suggests data-center growth is "unlikely to require much more than 65 GW through 2030". A secondary source says Grid Strategies found utility forecasts overstate credible buildout by about 40%. — [Grid Strategies National Load Growth Report 2025](https://gridstrategiesllc.com/wp-content/uploads/Grid-Strategies-National-Load-Growth-Report-2025.pdf)
- LBNL: a secondary source gives LBNL's 2028 estimate as 325–580 TWh. LBNL's 2030 figures are cited inconsistently across sources. — [devsustainability summary](https://www.devsustainability.com/p/ai-data-center-energy-in-2026)
- Goldman Sachs (via secondary source): US data-center demand of 66 GW by 2027, up from 31 GW in 2025. — [Data Centre Digest](https://datacentredigest.com/from-31-to-66-gigawatts-inside-the-power-demand-curve-that-will-reshape-the-us-grid-by-2027/)

**Grid scarcity pricing (PJM)**
- PJM's 2027/28 Base Residual Auction cleared at the FERC-approved cap of $333.44/MW-day across the whole footprint, a total cost of about $16.4B. Supply fell about 6.6 GW short of the reliability requirement, reported as the first RTO-wide shortfall. Nearly 5,100 MW of the 5,250 MW increase in the peak forecast came from data centers. — [kilowattlogic](https://kilowattlogic.com/news/pjm-2027-2028-capacity-auction-333-mw-day-first-reliability-shortfall); [PJM Dec 2025 release](https://www.pjm.com/-/media/DotCom/about-pjm/newsroom/2025-releases/20251217-pjm-auction-procures-134479-mw-of-generation-resources.pdf)
- PJM's July 2026 auction for 2028/29 cleared at the $325/MW-day cap, procuring 138,318 MW, with a 6,831 MW shortfall against the reliability requirement (primary). — [PJM July 2026 release](https://www.pjm.com/-/media/DotCom/about-pjm/newsroom/2026-releases/20260714-pjm-capacity-auction-procures-138318-mw-of-generation-resources.pdf)
- PJM says it has processed more than 170 GW of generation requests since 2023, with about 30 GW left in the transition queue for 2026. — [PJM capacity explainer citing PJM](https://whatsup.ai/knowledge/pjm-capacity-auction/)

**Gas turbines**
- GE Vernova Q3 2026 (primary 8-K, plus trade press):
  - Gas backlog plus slot reservations rose from 116 GW to 122 GW: firm backlog up from 53 to 64 GW, reservations down from 63 to 58 GW. It targets at least 130 GW by year-end 2026, up from 83 GW at the start of 2026.
  - Power orders were $21.8B, up 178% organically. Total company backlog is $197B, expected to exceed $200B in Q4. 2026 revenue guidance was raised to $46.5–47.5B.
  - — [GEV Q3 8-K](https://www.sec.gov/Archives/edgar/data/0001996810/000199681026000162/gev3q2026form8-k10282026.pdf); [Turbomachinery Mag](https://www.turbomachinerymag.com/view/ge-vernova-q3-2026-gas-power-backlog-122-gw-trench-acquisition); [Gas Turbine World](https://gasturbineworld.com/ge-vernova-gas-contracts-reach-122-gw-as-turbine-prices-climb/)
- GE Vernova pricing power and capacity:
  - Q3 gas orders were priced more than 20% above Q4 2025, and full-year 2026 gas pricing per kW is expected to be about 50% above 2025.
  - Customers are reserving slots as far out as 2032. The 122 GW is about 6 years of output at the current 20 GW/yr run rate, which targets 24 GW in 2028 and 30 GW in 2030.
  - Only about 20% of gas demand is from data centers; about 80% is traditional power.
  - It agreed to buy Trench Group for $9B, bringing about $5B of backlog and a 765 kV plant.
  - — [Gas Turbine World](https://gasturbineworld.com/ge-vernova-gas-contracts-reach-122-gw-as-turbine-prices-climb/)
- Risk flag: slot reservations (58 GW) sit outside reported backlog, with no disclosed dollar value or cancellation terms. A secondary source reports that SoftBank cancelled about 4 GW (range 3–6) of excess turbine reservations, mostly with GEV (attributed to the WSJ, not verified). — [FourWeekMBA](https://fourweekmba.com/ai-softbanks-3-7b-turbine-cut-tests-ge-vernovas-58-gw-slots/)
- Siemens Energy had about 69 GW of firm gas turbine backlog at June 30, 2026 (15 GW booked in the quarter), plus about 26 GW under slot reservations per one outlet. Executives cite lead times of 3+ years. It plans to expand transformer and GIS capacity about 50% by 2030. — [Utility Dive](https://www.utilitydive.com/news/siemens-gas-turbine-backlog-nears-70-gw-as-company-expands-manufacturing/827390/)
- Mitsubishi Heavy's large-frame backlog is about 35 GW, up from 23 GW a year earlier (one estimate says 32 GW). Orders booked now deliver in 2028–2030. — [safeguard.sh summary](https://safeguard.sh/resources/blog/gas-turbine-order-books-2026-ge-vernova-siemens-energy-mitsubishi)
- Ansaldo is re-entering the US gas turbine market because of the crunch, so new suppliers are being drawn in. — [POWER Magazine](https://www.powermag.com/ansaldo-us-gas-turbine-market-equipment-crunch/)

**Transformers and switchgear**
- Wood Mackenzie (Aug 31, 2026) estimates a 2026 shortage of 15% for power transformers and 8% for substations, down from a 30% deficit in its earlier survey. It says the US executive order banning bulk-power equipment from China and certain other countries will worsen the shortage. — [Wood Mackenzie press release](https://www.woodmac.com/press-releases/us-executive-order-banning-chinese-bulk-power-equipment-set-to-worsen-critical-transformer-shortage/)
- Average power-transformer lead time was 128 weeks (WoodMac Q2 2025 survey). GSU transformers exceeded 160 weeks by early 2026 (WoodMac data via Reuters, cited secondhand). — [Industrial Sage](https://www.industrialsage.com/power-transformer-lead-times-us-grid-shortage/)
- Quanta Services named transformers, breakers, poles and copper, ahead of labor, as its main growth constraint. — [The Inference](https://theinference.org/article/quanta-services-63-73-billion-backlog-says-ai-grid-work-is-supply-bound-not-a-demand-cliff)

### Inferences
- The scarcity is in manufacturing capacity: heavy-duty turbines, large power transformers, HV switchgear. Three OEMs (GEV, Siemens Energy, MHI) control most large-frame turbine supply, and they are adding capacity slowly and deliberately (GEV goes from 20 to 30 GW/yr only by 2030). Lead times of 3–6 years plus 20–50% price increases are the clearest evidence of pricing power anywhere in the stack.
- The transformer deficit appears to be easing (WoodMac: 30% to 15%), but tariffs and the China ban hold it up. The turbine moat looks more durable than the transformer moat over a 3–5 year view.
- Most of GEV's gas demand is non-data-center, which cushions it if AI capex slows. Slot reservation cancellations (such as SoftBank's) are the leading indicator to watch.
- Aschenbrenner was right that power is the bottleneck. On scale, mainstream 2030 forecasts of 45–94 GW total US data-center load are below his implied path of a single 100 GW cluster by 2030.

### Gaps
- No primary EIA or LBNL 2026 figures retrieved. The LBNL 2030 range is unverified.
- No current national interconnection queue total (the LBNL "Queued Up" 2026 edition was not retrieved).
- Hitachi Energy transformer backlog and pricing were not found in searches.

## 2. Power generators/IPPs, nuclear/SMR, and gas producers

### Takeaway
Existing nuclear and firm generation in tight markets (PJM, ERCOT) is the scarce asset. Constellation, Vistra and Talen have signed 20-year hyperscaler PPAs at premium prices, yet their stocks traded below prior highs in 2026. Fuel and component suppliers (Cameco, BWXT, Centrus) have real businesses and backlogs. SMR developers (Oklo, NuScale) remain pre-revenue, dilutive options with commercial power around 2028–2030. Gas producers benefit, but on pricing linked to power prices more than on volumes.

### Cited Findings
- Constellation: 20-year Microsoft PPA to restart TMI-1/Crane (about 835 MW, first power targeted 2027, reported at about $16B) and a 20-year Meta PPA for Clinton (about 1,121 MW, signed June 2025). — [Stock Ships](https://stockships.com/nuclear-hyperscaler-stocks-2026/); [Enki AI](https://enkiai.com/nuclear/microsoft-constellation-ai-data-centers/)
- Vistra: 20-year Meta deal (Jan 2026), with size reported inconsistently (about 2.2–2.6 GW). An AWS deal tied to Comanche Peak is reported, but one source disputes that it is a signed nuclear PPA. — [Fool](https://www.fool.com/investing/2026/09/16/vistra-vs-constellation-vs-talen-energy-which-nucl/); [presenc.ai tracker](https://presenc.ai/research/hyperscaler-nuclear-ppa-tracker-2026)
- Talen: restructured Amazon PPA at Susquehanna, up to 1,920 MW through 2042 (other sources say about 960 MW, 17 years, $18B). The FERC interconnection aspects were contested. — [Enki AI](https://enkiai.com/nuclear/microsoft-constellation-ai-data-centers/); [presenc.ai](https://presenc.ai/research/hyperscaler-nuclear-ppa-tracker-2026)
- Estimated PPA pricing is about $90–120/MWh for Comanche Peak and about $65–92/MWh for restructured Susquehanna. CEG, VST, TLN, Oklo, NuScale and X-energy were all "down or materially below prior highs in 2026" despite record deal activity. Meta is the largest nuclear buyer at about 6.6 GW across deals. — [presenc.ai](https://presenc.ai/research/hyperscaler-nuclear-ppa-tracker-2026)
- Nuclear names:
  - Oklo raised about $2.3B through at-the-market issuance in 2026. Its Groves test reactor reached first criticality in August 2026, and it signed a HALEU supply deal with Centrus in June 2026. Stock about $22 in late Nov 2026 (market cap figures conflict).
  - NuScale holds the only NRC SMR design certification. Its 6 GW TVA program is conditional, and the stock is down about 83% from its 52-week high.
  - BWXT backlog is about $8.4–9B, at about 25x 2026 EPS.
  - Cameco's market cap fell from about $50B to about $37B by late July 2026.
  - Centrus is the only US HALEU producer, with about $474M trailing revenue and about $3.6B market cap.
  - — [24/7 Wall St (Nov 23, 2026)](https://247wallst.com/investing/2026/11/23/wall-street-is-watching-ai-stocks-but-this-stock-could-be-a-bigger-nuclear-energy-opportunity/); [Yellowcake Analytics](https://www.yellowcakeanalytics.com/learn/smr-stocks); [DK Street Journal](https://www.dkstreetjournal.com/a-2026-08-03-9e00bb2b); [Fool](https://www.fool.com/investing/2026/08/08/only-2-of-these-5-nuclear-stocks-sell-fuel-today-h/)
- EQT:
  - Its Q2 2026 deal is a 10-year gas supply agreement with the CPV Shay Energy Center (WV), priced against PJM power prices, giving "substantial uplift relative to in-basin pricing".
  - No new data-center supply deal came in Q3 2026. EQT instead agreed to acquire Range Resources (about $13B) to create the largest US gas producer.
  - The Q3 summary says lower gas output and prices cut profit.
  - — [Natural Gas Intel](https://naturalgasintel.com/news/eqt-snags-two-natural-gas-supply-contracts-including-for-massive-44-gw-ai-campus-in-pennsylvania/); [Fortune](https://fortune.com/2026/10/26/eqt-nations-leading-natural-gas-juggernaut-data-center-export-demand-surges/); [EQT 8-K](https://www.sec.gov/Archives/edgar/data/0000033213/000003321326000041/ex9916302026earningsrelease.htm)

### Inferences
- Existing nuclear is a true scarce asset: no new large reactors before the 2030s, and restarts are finite. Contracts lock in 20-year premium pricing, so CEG, VST and TLN have contract-backed moats. Equity upside is limited by regulatory and political pushback on co-location (FERC) and on PJM capacity costs passed to consumers. The PJM price cap explicitly caps merchant upside.
- SMR equities are options, not moats. Oklo's $2.3B ATM shows the dilution model. Centrus (HALEU monopoly) and BWXT (naval and defense reactor monopoly with backlog) have more durable positions than reactor developers.
- Gas is abundant. Producer upside comes from structures linked to power prices and from consolidation (EQT–Range), not from fuel scarcity, so Aschenbrenner's "gas is the fast path" point helps turbine OEMs more than producers.

### Gaps
- Primary-source MW and pricing for the Vistra–Meta and Talen–Amazon deals were not verified.
- NRG data-center deals were not researched (call budget).
- Current Q3 2026 Constellation, Vistra and Talen earnings figures were not retrieved.

## 3. Electrical and cooling equipment (Vertiv, Eaton, Schneider, Hitachi, Quanta, Prysmian, nVent, Modine)

### Takeaway
Demand is still accelerating: Vertiv organic orders up more than 100% year over year in Q3 2026, Eaton data-center orders more than doubled, Quanta backlog about $64B, Schneider raising guidance with a third price increase planned. Grid-side, utility-scale players (Quanta, Hitachi Energy, Prysmian, GEV Electrification) have stickier moats than rack-level power and cooling, which faces more competition and the risk of customers building in-house.

### Cited Findings
- Vertiv Q3 2026:
  - Sales were $4.31B, up 61%, with organic orders up more than 100% year over year.
  - It stopped disclosing backlog and book-to-bill; the last disclosure was Q4 2025, with about $15.0B backlog (up 109%) and about 2.9x book-to-bill.
  - The booking horizon is 12–18 months, and capacity agreements are excluded from backlog. Customer prepayments were about $4.1B, 3.6x a year earlier.
  - — [Fool transcript](https://www.fool.com/earnings/call-transcripts/2026/10/28/vertiv-vrt-q3-2026-earnings-call-transcript/); [Vertiv 8-K Feb 2026](https://www.sec.gov/Archives/edgar/data/1674101/000167410126000006/exhibit991vrt02112026.htm); [StockTitan](https://www.stocktitan.net/articles/vertiv-q3-2026-earnings-customers-prepaid-4-billion); [Capital Lens (disclosure critique)](https://capitallensletter.substack.com/p/stage-gate-vertiv-stopped-reporting)
- Eaton Q3 2026: data-center orders more than doubled year over year and data-center revenue rose about 65%. Electrical orders were up 43% and backlog up 46% (call transcript). — [Fool transcript](https://www.fool.com/earnings/call-transcripts/2026/11/03/eaton-etn-q3-2026-earnings-call-transcript/)
- Quanta Services: backlog about $63.73B at Sept 30, 2026, up 44.9% from Dec 31, 2025, with RPO up 75.7% (primary 10-Q). Electric segment backlog is about $51.9B, up from $32.6B (secondary). 2026 revenue outlook is about $41.3–41.6B (secondary). — [Quanta 10-Q](https://www.sec.gov/Archives/edgar/data/0001050915/000105091526000041/pwr-20260930.htm); [Kalkine](https://kalkine.com/news/earnings/can-usd-64-billion-of-backlog-at-quanta-services-nysepwr-outrun-dycom-nysedy-centuri-nysectri-and-wesco-nysewcc)
- Schneider Electric raised 2026 guidance (adjusted EBITA organic growth reported at 18–21%, up from 14–19%). It reported a record €11.46B quarter, with data-center demand up triple digits and a third price increase planned. Data centers are about 30% of its order book. Sources disagree on whether the €11.46B was Q2 or Q3. — [Euronext/Reuters](https://live.euronext.com/en/financial-news/frances-schneider-electric-raises-2026-guidance-data-centre-demand); [The Inference](https://theinference.org/article/schneider-electric-s-record-11-46-billion-quarter-rides-ai-data-centers-with-a-third-price-rise-planned); [Data Phoenix](https://dataphoenix.info/news/schneider-electric-q3-2026-guidance)
- nVent: organic orders up about 40% in Q1 2026, backlog $2.6B. 2026 guidance raised to 26–28% reported growth and 21–23% organic. — [Yahoo/Zacks](https://finance.yahoo.com/markets/stocks/articles/nvent-stock-outlook-gets-boost-143200298.html)
- Prysmian: a reported €5.5B agreement, with European and North American grid cable capacity described as "full" (thin secondary source). — [SAVRN](https://savrn.com/research/data-center-supply-chain-crisis)
- GE Vernova Electrification: equipment backlog $42.2B, up 60% year over year; Q3 orders $5.4B; book-to-bill about 1.4. — [Gas Turbine World](https://gasturbineworld.com/ge-vernova-gas-contracts-reach-122-gw-as-turbine-prices-climb/)

### Inferences
- Pricing power is visible in three places: Schneider's repeated price increases, Vertiv's prepayments (customers paying upfront to secure supply), and Quanta's position as a supply-bound contractor. Quanta's moat (craft labor plus utility master service agreements) is less exposed to data-center capex cycles because it is tied to utility transmission rate bases.
- Vertiv dropping backlog disclosure lowers visibility. Its short 12–18 month booking horizon means a capex pause would show up in orders faster than at grid or turbine suppliers. Rack-level power and liquid cooling also see more entrants (and Asian suppliers) than HV gear, so this segment is more likely to commoditize than turbines or transformers.

### Gaps
- No 2026 data found for Hitachi Energy or Modine (search returned nothing specific). Prysmian data is thin.
- Eaton's total backlog figure is ambiguous across transcripts.

## 4. Neoclouds and data-center developers: contracted backlog and financing risk

### Takeaway
Neoclouds and miners-turned-hosts hold large contracted backlogs, often backed by investment-grade parties (Microsoft, Google backstops, Amazon guarantees). These businesses are financed with heavy debt and convertibles at roughly 7–11% cost. Their real asset is energized, powered land, not GPUs. This is the most leveraged and least moated layer of the stack.

### Cited Findings
- CoreWeave Q3 2026 (reported Nov 10):
  - Revenue was $3.66B, up 168%. Backlog was $132.5B, up from about $104B the previous quarter, with 4.6 GW of contracted power.
  - Only about 26% (about $34B) of the backlog converts within 24 months, and about 36% is more than 4 years out.
  - Total debt is about $46.9B (one outlet says $47.5B), roughly double end-2025. Weighted cost of debt is 7.9%. Q3 net interest expense was $846M, and the net loss was $709M.
  - Capex was about $9.4B in cash, or about $14.5B including leases. FY26 revenue guidance is $13.0–13.3B.
  - It plans no further unsecured parent-level debt through 2027 at current yields, relying instead on asset-level debt and prepayments.
  - — [sec-api.io (10-Q analysis)](https://sec-api.io/insights/coreweave-crwv-q3-2026-earnings-132-5bn-backlog-4-6-gw-contracted-power-and-46-9bn-of-debt-sec-filing-analysis); [QuantAbundance](https://quantabundance.com/articles/crwv-q3-2026-earnings-recap); [Venture Capital Tracker](https://venturecapitaltracker.com/coreweave-q3-2026-backlog-prepayments-debt)
- Nebius: about $10.0B of convertibles (100% of principal as of June 30 per one tracker; another puts total principal at about $16.5B). It closed $5.75B of convertibles in August 2026 and cites more than $40B of long-term investment-grade contracts. — [FourWeekMBA debt tracker](https://fourweekmba.com/ai-data-center-debt-tracker/); [sec-api.io Nebius](https://sec-api.io/insights/nebius-financial-analysis)
- IREN: about $10.0B of debt principal, 67% of it convertible. It has a $9.7B Microsoft contract and a reported about $3.4B 5-year NVIDIA AI cloud contract. — [FourWeekMBA](https://fourweekmba.com/neocloud-balance-sheets/)
- TeraWulf: $5.7B of principal, 44% convertible. The 2031 convert carries a 10.9% effective rate, and the 2030 secured notes 8.7% effective. Google backstopped the first 5 years of the Fluidstack lease. — [FourWeekMBA](https://fourweekmba.com/ai-neocloud-loan-and-note-rates-iren-8-5-coreweave-9-9/); [Rittenhouse Research](https://rittenhouseresearch.substack.com/p/ai-data-centers-powered-shell-providers)
- Applied Digital: mostly secured notes at 6.75–9.25% coupons, with one customer at 56% of revenue. — [FourWeekMBA](https://fourweekmba.com/ai-data-center-debt-tracker/)
- Cipher:
  - It issued $850M of zero-coupon converts on Oct 16, 2026.
  - Its Barber Lake lease is a 10-year lease to Fluidstack with a Google backstop of up to $1.73B; Google receives about a 5.4% stake. A separate AWS lease carries a full Amazon parent guarantee.
  - — [FourWeekMBA](https://fourweekmba.com/neocloud-balance-sheets/); [Cipher SEC presentation](https://www.sec.gov/Archives/edgar/data/1819989/000181998926000007/cipherdigital_businessup.htm)
- Core Scientific: CoreWeave colocation contract of about $10.2B over 12 years (about 590 MW), billing on 437 MW. — [Rittenhouse Research](https://rittenhouseresearch.substack.com/p/ai-data-centers-powered-shell-providers)
- Galaxy (Helios): Phase I, 133 MW critical IT, delivered to CoreWeave on a 15-year lease. CoreWeave has committed to 526 MW critical IT, the full 800 MW approved gross. Galaxy closed a $1.4B project financing facility. — [FinanceFeeds](https://financefeeds.com/galaxy-helios-phase-i-133mw-coreweave/); [PR Newswire](https://www.prnewswire.com/news-releases/galaxy-closes-1-4-billion-project-financing-facility-to-accelerate-helios-ai-datacenter-development-302530804.html)
- Credit stress commentary: CoreWeave bonds are cited as a signal of leverage risk across neoclouds. — [Lighthouse Canton](https://www.lighthouse-canton.com/insights/dark-clouds-over-neo-clouds/)

### Inferences
- The circularity and concentration risk is high. CoreWeave is both a large tenant (Core Scientific, Galaxy) and a heavily levered borrower, so hosting companies' "contracted backlog" partly depends on CoreWeave's credit. Leases backstopped by Google or guaranteed by Amazon are higher quality than leases to CoreWeave or Fluidstack.
- The durable value for miners-turned-hosts is interconnected power capacity, acquired years ago, that is now scarce given the turbine and transformer lead times above. Once hyperscalers build their own gas or nuclear campuses (around 2028–2030 slots), that scarcity premium could fade. GPU-cloud margins look like commodity rental exposed to GPU obsolescence. Convertibles and 8–11% debt make equity highly sensitive to any delay or capex pause.

### Gaps
- Nebius Q3 2026 results and IREN, Cipher and TeraWulf Q3 backlog figures were not retrieved.
- No GPU rental price index data for late 2026 was gathered.

## 5. Synthesis: where moats are durable vs. commoditizing or overbuilt

### Takeaway
The most durable moats sit where supply is physically capped, takes years to expand, and is concentrated in a few firms: heavy-duty gas turbines (GEV, Siemens Energy, MHI), HV transformers and grid gear (GEV Electrification, Hitachi Energy, Siemens Energy, Prysmian), grid construction labor (Quanta), and existing nuclear plants (CEG, VST, TLN), plus nuclear fuel and components (Cameco, Centrus, BWXT). The weakest are the levered neocloud and hosting layer and pre-revenue SMR developers.

### Cited Findings
- Turbine slots run to 2032, with pricing up about 50% in 2026 and GEV capacity rising only gradually to 30 GW/yr by 2030. — [Gas Turbine World](https://gasturbineworld.com/ge-vernova-gas-contracts-reach-122-gw-as-turbine-prices-climb/)
- The transformer deficit is narrowing (WoodMac: 30% to 15%), but the China equipment ban counteracts that. — [Wood Mackenzie](https://www.woodmac.com/press-releases/us-executive-order-banning-chinese-bulk-power-equipment-set-to-worsen-critical-transformer-shortage/)
- Turbine reservation cancellations (SoftBank about 4 GW, unverified) show soft demand at the speculative edge. — [FourWeekMBA](https://fourweekmba.com/ai-softbanks-3-7b-turbine-cut-tests-ge-vernovas-58-gw-slots/)
- Grid Strategies says utility load forecasts may be overstated by about 40%, and the EPRI range (45–94 GW by 2030) is wide. — [Grid Strategies](https://gridstrategiesllc.com/wp-content/uploads/Grid-Strategies-National-Load-Growth-Report-2025.pdf); [EPRI](https://esca.epri.com/_astro/2026-02-powering-intelligence-updated-u-s-data-center-scenarios.CqZpC1-r.pdf)
- CoreWeave debt is about $47B against $132.5B of backlog, with only about 26% converting within 2 years. — [sec-api.io](https://sec-api.io/insights/coreweave-crwv-q3-2026-earnings-132-5bn-backlog-4-6-gw-contracted-power-and-46-9bn-of-debt-sec-filing-analysis)
- PJM capacity has cleared at its cap twice in a row, a policy-capped scarcity. — [PJM](https://www.pjm.com/-/media/DotCom/about-pjm/newsroom/2026-releases/20260714-pjm-capacity-auction-procures-138318-mw-of-generation-resources.pdf)

### Inferences
- Durable (3–5+ years): GEV, Siemens Energy and MHI gas turbines; GEV Electrification, Hitachi and Siemens grid gear; Quanta; existing-nuclear IPPs on locked 20-year PPAs; Centrus (HALEU) and BWXT. The common features are oligopoly supply, multi-year lead times, documented price increases, and demand that also comes from non-AI utility load, electrification and reshoring.
- Strong but more cyclical: Vertiv, Eaton, Schneider, nVent and Modine (rack and facility power and cooling). Demand is huge, but booking horizons are short (12–18 months), competition is growing, and they are first to feel a capex pause.
- Most fragile: the neocloud and hosting layer (CoreWeave, Nebius, IREN, TeraWulf, Applied Digital, Cipher), because of leverage, customer concentration, and counterparty chains. SMR developers (Oklo, NuScale) are fragile because they are pre-revenue and dilutive. Energized-land scarcity is real today but erodes as new generation lands in 2028–2030.
- Political and regulatory risk is rising for IPPs: PJM price caps, ratepayer backlash, and FERC co-location rules all cap upside even where scarcity is real.
- Overbuild signals to watch: turbine reservation cancellations, Vertiv's order momentum, neocloud credit spreads, and hyperscaler capex guidance.

### Gaps
- No valuation multiples were gathered systematically. Whether the moats are already priced in is not assessed.
- No SemiAnalysis, Bloomberg or Reuters primary articles were retrieved (budget). Several figures rely on secondary aggregators, as flagged.
