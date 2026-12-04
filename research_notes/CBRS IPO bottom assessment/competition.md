# Cerebras (CBRS) Competitive Landscape in AI Compute/Inference (as of 2026-12-01)

Method note: findings come from web search result summaries. Two fetches (futurumgroup.com, nextplatform.com) failed because those hosts are outside the session's allowed network domains, so I relied on search snippets, not full pages. Most vendor benchmark claims are not independently verified. I did not open primary SEC filings, so S-1 figures are secondary.

## 1. Competitor positioning vs. wafer-scale (Nvidia, Groq, AMD, TPU, Trainium, SambaNova, Etched, Tenstorrent, others)

### Takeaway
Nvidia is the main threat. It neutralized the closest architectural rival by licensing Groq's SRAM-based LPU technology and hiring its leadership (Dec 2025), then shipped it as a Vera Rubin decode accelerator (Groq 3 LPX). Hyperscaler custom silicon (TPU, Trainium) and OpenAI's own chip are also eroding Nvidia's share and threaten Cerebras's addressable demand.

### Cited Findings
- Nvidia deal with Groq (announced ~Dec 24-29, 2025) was a non-exclusive license of Groq inference technology plus hiring founder Jonathan Ross, president Sunny Madra and other engineers. CNBC reported $20B in cash. The companies did not disclose terms, and Groq says it continues as an independent company with a cloud business. Tom's Hardware calls it a $20B deal for IP; others stress "license" over "acquisition", and antitrust scrutiny is the main risk — [CTV/Reuters](https://www.ctvnews.ca/business/article/nvidia-to-licence-groq-technology-hire-executives/); [Tom's Hardware](https://www.tomshardware.com/tech-industry/semiconductors/nvidia-confirms-20-billion-groq-deal-to-bolster-ai-inference-dominance); [Axios](https://www.axios.com/2025/12/29/nvidia-groq-inference-chips)
- Nvidia now sells the "Groq 3 LPX" rack: 256 LPUs, 128 GB SRAM, 40 PB/s memory bandwidth per rack. It is positioned as a decode accelerator attached to Vera Rubin NVL72 (Rubin GPUs handle prefill, LPUs generate tokens). Nvidia says it is in full production and that Nebius is the first adopter — [Nvidia blog](https://blogs.nvidia.com/blog/vera-rubin-lpx-spectrum-x-nvlink-fusion/); [Tom's Hardware](https://www.tomshardware.com/tech-industry/semiconductors/nvidias-20-billion-groq-deal-produces-its-first-chip)
- Nvidia claims (vendor projections) that Vera Rubin NVL72 delivers up to 10x more tokens per MW and 1/10 the cost per million tokens vs GB200 NVL72, and up to 35x throughput per MW for trillion-parameter models with LPX — [Nvidia blog](https://blogs.nvidia.com/blog/vera-rubin/); [Tom's Hardware](https://tomshardware.com/tech-industry/semiconductors/nvidia-presents-groq-3-lpx-architecture-and-unveils-its-first-third-party-inference-benchmark)
- Nvidia holds roughly 80-90% of AI accelerator share by industry estimate (another source: ~70%), with custom chips expected to erode it — [CNBC-based roundup via search](https://www.cnbc.com/2026/05/14/cerebras-cbrs-stock-trade-nasdaq-ipo.html); [Tom's Hardware ASIC review, May 2026](https://www.tomshardware.com/tech-industry/semiconductors/custom-ai-asics-examined-from-broadcom-to-mtia)
- Google TPU Ironwood is available to Cloud customers; Anthropic reportedly committed to up to 1M TPUs; Meta reportedly in advanced talks to lease TPUs from 2026 and buy from 2027 — [SemiAnalysis](https://newsletter.semianalysis.com/p/tpuv7-google-takes-a-swing-at-the); [VentureBeat](https://venturebeat.com/infrastructure/google-debuts-ai-chips-with-4x-performance-boost-secures-anthropic-megadeal)
- AWS Trainium: AWS CEO reportedly said over 1M Trainium chips deployed (re:Invent 2025); ~500k Trainium2 for Anthropic's Project Rainier; reported 2 GW Trainium deal with OpenAI — [Digit roundup](https://www.digit.in/features/general/ai-chips-how-google-amazon-microsoft-meta-and-openai-are-challenging-nvidia.html) (secondary, unverified)
- AMD: one analysis says AMD installed share grew from 0% to 6%; MI400/MI450 series coming. I found no source on OpenAI MI450 inference volume — [Tom's Hardware](https://www.tomshardware.com/tech-industry/artificial-intelligence/inside-the-ai-accelerator-arms-race-amd-nvidia-and-hyperscalers-commit-to-annual-releases-through-the-decade)
- OpenAI detailed its own inference accelerator ("Jalapeño") at Hot Chips 2026 — [Digit/Tom's roundup via search](https://www.digit.in/features/general/ai-chips-how-google-amazon-microsoft-meta-and-openai-are-challenging-nvidia.html) (single secondary source; details unverified)
- Etched (Sohu, transformer-only ASIC): $5B valuation at June 2026 launch, later reported $10.3B after a July 23, 2026 Series C; claims 500k tokens/s on Llama 70B (8-chip system claim), no independent benchmarks — [Sacra](https://sacra.com/c/etched/); [Crypto Briefing](https://cryptobriefing.com/etched-raises-800m-challenge-nvidia/); [Jon Peddie](https://www.jonpeddie.com/news/welcome-to-the-club-etched/)
- SambaNova: unveiled SN50 chip (Feb 24, 2026), $350M Series E, collaboration with Intel — [TechPowerUp](https://www.techpowerup.com/346695/sambanova-unveils-sn50-ai-chip-collaborates-with-intel). A "distressed" characterization comes from a low-quality aggregator.
- Tenstorrent: ~$2.6B raised per one scorecard; Qualcomm acquisition talks at $8-10B reported only by a Substack, unverified — [Substack map](https://damnang2.substack.com/p/the-inference-chip-architecture-map)
- Analyst view: Nvidia's Groq unit "is likely Cerebras' fiercest rival, since both attack inference using SRAM instead of HBM" — [Markman Capital substack, via search](https://markmancapitalinsight.substack.com/p/cerebras-cbrs-everything-you-need)
- Cerebras lists cloud providers (Google, Microsoft, Oracle, CoreWeave) as competitors as it shifts to a cloud service model — [CNBC IPO coverage](https://www.cnbc.com/2026/05/14/cerebras-cbrs-stock-trade-nasdaq-ipo.html)

### Inferences
- The Groq license removes the independent SRAM-inference alternative and puts Cerebras's core architectural thesis (SRAM speed) inside Nvidia's CUDA/NVLink/networking distribution. Cerebras's differentiation narrows to wafer-scale integration and its model-serving cloud.
- Nvidia's disaggregated prefill/decode (GPU + LPX) validates Cerebras's thesis but lets customers get "fast tokens" without leaving Nvidia.

### Gaps
- No independent head-to-head of Groq 3 LPX/Vera Rubin vs Cerebras CS-4 found. Rubin and LPX volumes and pricing not found.
- No verified AMD MI450 customer wins in inference; Trainium/TPU inference share not quantified.
- SambaNova, Tenstorrent, Etched traction not independently verified.

## 2. Cerebras speed/cost benchmarks and customer wins

### Takeaway
Cerebras leads on output tokens/sec in third-party (Artificial Analysis) measurements, but most head-to-head claims are vendor-published and from 2025 vs Blackwell, not Rubin. Customer wins are real but extremely concentrated in OpenAI (plus UAE entities), and a Sept 2026 report suggests OpenAI's fastest tier may not run on Cerebras.

### Cited Findings
- Artificial Analysis (May 2025, via Cerebras press release): Llama 4 Maverick 2,522 tok/s on Cerebras vs 1,038 on Nvidia Blackwell, SambaNova 794, Groq 549 — [BusinessWire](https://www.businesswire.com/news/home/20250528123694/en/Cerebras-Beats-NVIDIA-Blackwell-in-Llama-4-Maverick-Inference)
- Cerebras claims 2,700+ tok/s on gpt-oss-120B vs ~900 on B200 (vendor-cited); Baseten reported ~650 tok/s on Blackwell for the same model — [Cerebras blog](https://cerebras.ai/blog/blackwell-vs-cerebras)
- 2026: VentureBeat reports Artificial Analysis measured Cerebras at 981 output tok/s on Kimi K2.6 (no Blackwell in the test) — [VentureBeat](https://venturebeat.com/ai/cerebras-says-its-chips-run-a-trillion-parameter-ai-model-nearly-7-times-faster-than-gpu-clouds). Unconfirmed secondhand claim that CS-4 exceeds 4,400 tok/s on gpt-oss-120B — [tech-insider](https://tech-insider.org/cerebras-cs-4-ai-accelerator-launch-2026/)
- OpenAI deal, Jan 14, 2026: multiyear, up to 750 MW through 2028, reported >$10B (later reported as >$20B); Cerebras builds/leases datacenters and OpenAI pays for cloud inference — [Bloomberg](https://www.bloomberg.com/news/articles/2026-01-14/openai-forges-10-billion-deal-with-cerebras-for-ai-computing); [TechCrunch](https://techcrunch.com/2026/01/14/openai-signs-deal-reportedly-worth-10-billion-for-compute-from-cerebras/)
- Feb 12, 2026: GPT-5.3-Codex-Spark, OpenAI's first production model on Cerebras — [The Register](https://www.theregister.com/2026/02/12/openai_model_cerebras/); Aug 13, 2026: GPT-5.6 Sol "Ultrafast" tier on Cerebras, up to 750 tok/s, up to 14x faster than Standard (vendor/OpenAI figures) — [Cerebras blog](https://cerebras.ai/blog/how-cerebras-serves-gpt-5-6-sol-at-up-to-750-tokens-per-second); [TNW](https://thenextweb.com/news/openais-new-ultrafast-mode-runs-gpt-5-6-sol-14-times-faster-on-cerebras-chips)
- Sept 30, 2026: SemiAnalysis reported OpenAI would run Ultrafast on Nvidia GPUs rather than Cerebras; neither company confirmed; Altman called Cerebras a close partner; stock fell ~9% that day and ~20% over the period — [247WallSt](https://247wallst.com/investing/2026/10/01/cerebras-slipped-below-its-ipo-price-just-as-insiders-filed-to-sell/); [KuCoin](https://www.kucoin.com/blog/bd-cerebras-cbrs-stock-drop-openai-nvidia). Conflict: Cerebras's Aug 13 post says it serves Ultrafast; the later report disputes this. Unresolved.
- Other customers/partners: Microsoft cloud deal signed Oct 2026 (revenue from Q1 2027), Oracle OCI integration planned 2027, AWS referenced — [DCD](https://www.datacenterdynamics.com/en/news/cerebras-secures-microsoft-as-a-customer/); [TNW](https://thenextweb.com/news/cerebras-microsoft-deal-q3-2026-forecast). I found no verified sources on Meta or Mistral wins in this search round.
- Concentration: 2025 revenue ~$510M (+76%); G42 and MBZUAI reportedly 24% and 62% of 2025 revenue (86% combined, both UAE) — [Futurum/secondary summaries via search](https://futurumgroup.com/?p=89005) (not verified against SEC). Earlier S-1 (2024): G42 87% of H1 2024 revenue — [SEC S-1](https://www.sec.gov/Archives/edgar/data/2021728/000162828024041596/cerebras-sx1.htm)
- Q3 2026 (reported Nov 12): GAAP revenue $210.8M (+55%), core revenue $230.9M (+70%), RPO $26.1B (mostly OpenAI; AWS/Oracle/Microsoft not yet in backlog), FY26 core revenue guide $940-960M, revenue to triple in 2027; net loss $161.2M; cloud 67% of GAAP revenue. Some outlets say revenue missed estimates — [Finviz/press release](https://finviz.com/news/422151/cerebras-systems-delivers-record-revenue-in-third-quarter-2026-raises-full-year-outlook); [Value Add VC](https://valueaddvc.com/pulse/cerebras-q3-230-9m-core-revenue-26-1b-rpo-2026); [Crypto Briefing](https://cryptobriefing.com/cerebras-q3-2026-earnings-revenue-miss/)
- Stock: IPO May 14, 2026 at $185, closed day one $311.07; later fell below IPO price (late Sept); one source says $89.68 on Nov 25 (unverified); Q3 report lifted shares ~17% on Nov 12 — [CNBC](https://www.cnbc.com/2026/05/14/cerebras-cbrs-stock-trade-nasdaq-ipo.html); [SiliconANGLE](https://siliconangle.com/2026/11/12/surging-ai-chip-revenue-and-microsoft-deal-boost-cerebras-systems-stock-by-17/)

### Inferences
- Speed leadership is demonstrable vs Blackwell-class GPUs but measured against 2025-era hardware; Rubin+LPX could close the gap. Cost-per-token parity is not evidenced anywhere I found.
- Backlog ($26.1B) is roughly 27x 2026 revenue guidance, so execution (power, datacenters) rather than demand is the near-term constraint, but one customer dominates it.

### Gaps
- No independent cost-per-million-token comparison; no verified Meta or Mistral deal in my sources; AWS deal terms not found.
- Whether Ultrafast is on Cerebras, Nvidia, or both is unresolved.

## 3. Market size, pricing pressure, CUDA/software moat

### Takeaway
Inference market forecasts cluster near $250B by 2030 (CAGR ~19-21%), and Nvidia claims steep token-cost declines, implying pricing pressure. I did not find a sourced quantification of CUDA moat effects on Cerebras specifically.

### Cited Findings
- MarketsandMarkets: AI inference market $106.15B (2025) to $254.98B (2030), 19.2% CAGR; Grand View: $97.24B (2024) to $253.75B (2030); Technavio inference hardware: $67.8B (2025), 20.8% CAGR — [MarketsandMarkets](https://www.marketsandmarkets.com/Market-Reports/ai-inference-market-189921964.html); [Technavio](https://www.technavio.com/report/ai-inference-hardware-market-industry-analysis). Paid research houses, scopes differ.
- Nvidia claims 1/10 cost per million tokens for Vera Rubin vs GB200 — [Nvidia](https://blogs.nvidia.com/blog/vera-rubin/)
- Cerebras core gross margin 41% in Q3 (guided 47-49% Q4; long-term target 60%); one report cites hardware gross margin ~11% — [Finimize](https://finimize.com/content/cerebras-lands-a-microsoft-cloud-deal-but-power-is-tight); June 2026 selloff on margin outlook, CEO called it "misunderstood" — [Invezz](https://invezz.com/in/news/2026/06/24/cerebras-stock-sell-off-ceo-says-margin-forecast-is-misunderstood/)

### Inferences
- Because Cerebras sells tokens as a cloud service, software lock-in is lower (OpenAI-compatible APIs) which cuts against CUDA moat as a barrier but also means low switching costs for Cerebras's customers.

### Gaps
- No sourced CUDA-moat evidence specific to Cerebras; no data on Cerebras $/Mtoken price vs GPU providers.

## 4. Technical and supply risks

### Takeaway
Dependence on TSMC, a power/datacenter buildout that gates revenue, and customer concentration are the key risks; the CFO already guided flat Q4 cloud revenue because capacity is late.

### Cited Findings
- S-1 (2024): TSMC makes all wafers, with no formalized long-term supply or allocation commitments, and TSMC also serves competitors — [SEC S-1](https://www.sec.gov/Archives/edgar/data/2021728/000162828024041596/cerebras-sx1.htm). Need to confirm this carries into the 2026 S-1.
- ~700 gross MW of datacenter capacity under contract for delivery by end of 2027, >75% of 2027 capacity outside the US; contracted MW produce no revenue until built, powered and online; CFO guided relatively flat Q4 cloud revenue on capacity timing — [Finimize](https://finimize.com/content/cerebras-lands-a-microsoft-cloud-deal-but-power-is-tight); [Finimize snapshot](https://finimize.com/content/cbrs-asset-snapshot)
- CS-5 planned for 2027 launch — [Next Platform headline](https://www.nextplatform.com/compute/2026/11/14/cerebras-readies-cs-5-systems-for-2027-launch-as-it-bags-another-hyperscaler/5309932) (page not fetched)
- Lockup: waves of ~19.4M shares between Sept 30 and Oct 28; full expiry no later than Nov 9 — [KuCoin](https://www.kucoin.com/news/flash/cerebras-stock-faces-19-4m-share-unlock-after-record-low)
- UAE exposure adds export-control/CFIUS risk (2024 S-1 discussion of G42) — [Constellation Research](https://www.constellationr.com/insights/news/cerebras-systems-preps-ipo-what-you-need-know)

### Inferences
- Nvidia/Google/AWS can bring capacity online faster, giving Cerebras a time-to-capacity disadvantage that matters as OpenAI hedges across vendors.

### Gaps
- Yield, wafer-scale defect tolerance, per-system cooling/power density figures, and TSMC capacity allocation for 2026-27 not found in sources reached.
- Whether the S-1 includes a long-term TSMC supply agreement not verified.
