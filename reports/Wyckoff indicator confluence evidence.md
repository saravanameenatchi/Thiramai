# Wyckoff + Indicator Confluence for Swing-to-Position Trading: A Research Paper

Dec 3, 2026 · @Sarav

## Abstract

The evidence does not support the proposed Wyckoff + four-indicator confluence stack as written: fewer filters and wider exits beat it. Several parts are untested, redundant or contradicted, and the most direct evidence is your own 33 backtest rounds in this repo.

**What holds up.** A market regime filter (SPY above its 200-day SMA, or a follow-through day), a stock trend template (close > SMA200, SMA50 > SMA200, SMA200 rising), and a short-term dip trigger inside that trend. Wide exits hold up too: a 3×ATR initial stop capped at 15%, a 10×ATR trailing stop, and a 200-day SMA trend exit checked at month-end.

**Where Wyckoff fits.** Not proven either way. The repo's Wyckoff tests used a moving-average/40-bar-breakout proxy, not a range-based detector, so they do not test Wyckoff as chart readers use it. The proxy "spring" entry lowered portfolio CAGR in round 29 but cut drawdown by 6–10 points, a risk-dial profile. Markdown's higher loser rate matches the plain death-cross state almost exactly, so it shows no information beyond the trend filter. A canonical, range-based Wyckoff test is the top open question (Sections 3, 4.4 and 7).

**What is contradicted.** A volume minimum on buys (no effect), 1.5–2×ATR stops (failed round 29), large (25–50%) partial profit-taking at RSI > 75 or the upper Bollinger Band (not directly tested, but the best 5% of trades carry 94% of the profit), and 50-day trailing exits (failed rounds 17, 23, 28).

**What is untested anywhere.** RSI(14) 40–45 pullbacks, MACD as a confirmation filter (its cross signal was noise and it largely repeats the trend filter), anchored VWAP, 50/200 EMA instead of SMA, the 21-EMA trail, weekly MACD exits, VIX 20–25 gates, and a canonical range-based Wyckoff detector. Each can still be tried, but only through a pre-registered test with a point-in-time universe, DEV/VAL/TEST splits and a data-snooping correction.

**Tools.** Free, permissively licensed Python libraries cover almost the whole pipeline. No mature open-source Wyckoff detector exists; it must be custom-built.

**Method.** Five parallel literature and code reviews, one primary-source verification pass, a synthesis of repo rounds 1–33, and an adversarial review by an expert chart reader (Section 7). SSRN and publisher pages were blocked, so academic figures are labelled by how they were checked (Section 8.1).

## Recommended approach and fix list

Recommendation: keep your current Long-Term Investor Dashboard core, drop six parts of the proposed stack, and test Wyckoff properly before using it for buy or sell decisions.

### Recommended approach

1. **Regime:** buy only when SPY is above its 200-day SMA or a follow-through day has fired. Never force-sell on regime OFF; just stop new buys.
2. **Stock trend:** close > SMA200, SMA50 > SMA200, SMA200 rising, within 25% of the 52-week high, 16-point quality score ≥ 65% (or momentum leader, or low data). The S&P 500 research score was removed in Dec 2026 at your request.
3. **Entry:** buy the dip inside that trend (RSI(2) ≤ 10, or RSI(4) < 25, or 7-bar lowest close, with a weak close), at the next open.
4. **Initial stop:** 3×ATR(20) below entry, capped at 15%.
5. **Let winners run:** 10×ATR trailing stop plus the month-end SMA200 trend exit. No large profit-taking trims; a small 10–20% sell-into-strength trim is a test candidate (Section 4.5).
6. **Wyckoff and VIX:** show them on the chart as context only until the tests below pass.
7. **Holding period:** plan for months, not days. The 1–10 day swing version failed its out-of-sample test.
8. **Judge success** on drawdown, MAR and keeping the big winners, not on win rate.

### Fix list

P1 items change what the proposed stack would do with real money; P2 items are tests to run before adding anything; P3 items are lower-priority tests and research checks.

| # | What to fix | Why (evidence) | Priority | Status |
| --- | --- | --- | --- | --- |
| 1 | Remove the 25–50% partial sale at RSI > 75 / upper Bollinger Band | Best 5% of trades carry 94% of profit, so a 25–50% cut removes too much of the right tail; RSI > 70 was not followed by weakness. Not directly tested (round 17 trimmed on weakness) | P1 | Done |
| 2 | Replace the 1.5–2×ATR initial stop with 3×ATR capped at 15% | 2×ATR stop failed round 29; stopped-out stocks were higher 60 bars later 64% of the time | P1 | Done |
| 3 | Remove the 21-EMA and 50-day trailing exits; keep 10×ATR trail + month-end SMA200 exit | 50-day exits failed rounds 17, 23, 28; 10×ATR beat 5/6/8× | P1 | Done |
| 4 | Remove MACD confirmation and the weekly MACD exit | Repeats the trend filter; cross signal was noise (round 31) | P1 | Done |
| 5 | Remove the volume minimum and the VIX > 20–25 gate; keep VIX as display only | Win rates flat across volume bands (round 4); going to cash on high volatility cost 0.2–2.1 pts/yr (round 28) | P1 | Done |
| 6 | Test a canonical Wyckoff spring as an extra entry, stop under the spring low, judged in R per trade | Repo only tested a 40-bar-low proxy; it cut drawdown 6–10 pts (red-team C1, C3) | P2 | Done |
| 7 | Build and run the range-based Wyckoff detector (Section 3.2) outside the uptrend gate, 2006–2026 incl. 2008, 2020, 2022 | Never tested; proxies saw only 2012–2018 (red-team M3) | P2 | Done |
| 8 | Test whether the Wyckoff phase adds anything beyond trend state | Markdown's loser rate matches the death cross (red-team C2) | P2 | Done |
| 9 | Test weekly-bar ranges with daily-bar timing | Never tested; weekly features must be shifted one closed week | P2 | Done |
| 10 | Test RSI(14) 40–45 as a rival to the current dip trigger, not as an extra filter | Untested anywhere; stacked filters cut return | P2 | Done |
| 11 | Build and test "sell half at the trend exit" | Passed round 12, never built | P2 | Done |
| 12 | Test 50/200 EMA vs SMA and anchored VWAP as context | Untested; SMA is the version that passed | P3 | In progress |
| 13 | Add SPA, deflated Sharpe and PBO gates plus a random-entry benchmark to the adoption rule | Repo has no data-snooping correction or formal walk-forward (`README.md:175`) | P3 | Done |
| 14 | Re-check academic figures against primary sources | SSRN and publisher pages were blocked in this session | P3 | Not started |
| 15 | Test Komar rule 1: sell 10–20% after a +10% day with no earnings or news, keep the rest | MAX effect: top-decile one-day spikes underperform by > 1%/month (Bali et al. 2011); no-news spikes reverse (Chan 2003). See 4.5 | P2 | Done |
| 16 | Test Komar rules 2–3 (after ≥ 7 weeks above EMA 8/21, close below → stop under day's low) as a rival to the 10×ATR trail, and in a separate momentum sleeve | Untested; in your position system every faster exit lost. See 4.5 | P3 | Done |
| 17 | Test a UTAD / buying-climax + RSI bearish-divergence exit (your original sell confluence) | Never tested; no credible divergence-exit study found; the repo's Wyckoff distribution exit was a proxy | P2 | Done |
| 18 | Test effort-vs-result (Weis shortening of thrust) and relative-strength higher low as filters on the spring entry | Core Wyckoff ideas never tested; red-team m9 separates RS divergence from momentum | P3 | Done |
| 19 | Test VIX / volatility for position sizing instead of a gate | In-sample gains (Moreira & Muir) fade in real time (Cederburg et al.); repo Z1 cut DD but cost CAGR | P3 | Done |
| 20 | Test an earnings blackout: no new buys within 5 trading days before earnings | Original stack's catalyst check; never tested; gaps break stops | P3 | Done |
| 21 | Audit the Pine scripts for repainting and look-ahead, and check Pine vs Python parity | Any weekly or Wyckoff feature makes look-ahead likely; trust depends on it | P2 | Done |
| 22 | Stress every adopted change at 0.40% costs a side and gap-through-stop fills | Fast exits and trims trade more, so costs decide them | P3 | Done |
| 23 | Complete the detector spec: Phase B minimum length, P&F cause count, weekly frame, evaluation order | Red-team M6 left partly open; needed before items 6–9 | P2 | Done |
| 24 | Sync the repo copy of this paper with this doc | `reports/Wyckoff indicator confluence evidence.md` still has the old round 17 claim and pre-red-team Wyckoff verdict | P1 | Done |

Every P2 and P3 test follows the Section 6 protocol: pre-registered, point-in-time universe, DEV/VAL/TEST, adopted only if it passes on every set.

### Agent work orders

These are written for a future agent: take fix-list items in the order below, follow the shared rules, then set the item's Status dropdown.

**Suggested order:** 24 → 1–5 → 21 → 13 → 23 → 6, 7, 8, 9 → 15, 17, 11 → 10, 16, 18 → 12, 19, 20, 22 → 14.

**Shared rules for every test**

1. Read `.claude/skills/lti-indicator/SKILL.md`, `.claude/skills/stock-signal-research/SKILL.md`, and Sections 3.2, 4 and 6 of this paper first.
2. Write the plan in `tools/audit/PREREG.md` (or `tools/sp500/PREREG.md`) and commit it **before** running anything. List every variant up front.
3. Baseline = the current LTI rules (`tools/audit/eng.py`, `tools/audit/port.py`, `pine/long_term_investor_v2.pine`). Change one thing at a time.
4. Data: point-in-time S&P 500 members 2006–2026 (`tools/sp500/`) plus the U5 breadth set; STRICT missing-data rule; next-open fills; costs 0.07% a side, stressed at 0.40%.
5. Splits: DEV 2006–17, VAL 2018–21, TEST 2022–26; open TEST once; also report 2008, 2020 and 2022 slices.
6. Report CAGR, Sharpe, MAR, max drawdown, expectancy in R, win rate, exposure, share of profit from the top 5% of trades, and trade count with 95% confidence intervals, against a random-entry benchmark with the same exits.
7. Adopt only under the existing rule (Sharpe ≥ base, CAGR ≥ base − 0.5 pt, DD ≤ base + 3 pts on every set) plus SPA p < 0.05 and PBO < 0.5. The user makes the final call.
8. Log the result as a new round in `docs/RESEARCH.md`, update this table's Status, and commit.

| # | How to run it | Done when |
| --- | --- | --- |
| 1–5 | Decisions on the proposed stack, not LTI code changes (LTI already excludes them). Grep `pine/` and `tools/` to confirm none of these rules exists; record each decision with its evidence in `docs/RESEARCH.md` | Decision logged; any stray rule removed |
| 6 | New `tools/audit/wy_fsm.py` implementing Section 3.2. Spring entry at next open after the confirm bar, stop 0.1×ATR under the spring low; run as an extra entry beside the dip trigger and as a stand-alone event study | R per trade, exposure-adjusted return and DD vs baseline with CIs on every split; rule 7 applied |
| 7 | Run `wy_fsm.py` on all members with no SETUP gate; log every trading-range candidate; forward 20/60/120-day returns and 20%-loss rates per event | Event table for DEV/VAL/TEST and the 2008/2020/2022 slices, compared with random ranges |
| 8 | Stratify 12-month excess return and 20%-loss rate by phase **within** each trend state (SMA50 above/below SMA200) | Phase counts as adding information only if the gap survives in TEST at t ≥ 3 |
| 9 | Detect ranges on closed Friday bars shifted one week; time entries on daily bars | Same metrics as 6; look-ahead check passes |
| 10 | Swap the step-4 trigger for an RSI(14) dip into 40–45 followed by an up close; head-to-head vs current trigger | Rule 7 vs current trigger |
| 11 | At the month-end trend exit sell half; hold the rest to the 10×ATR trail or the next trend exit | Rule 7 |
| 12 | Swap SMA50/200 for EMA in SETUP; add anchored VWAP from the last earnings date as a display or ranking feature | Rule 7; AVWAP information coefficient as in round 31 |
| 13 | Add `arch.bootstrap.SPA`, deflated Sharpe, PBO (CSCV) and a random-entry benchmark to `tools/audit/` | Gates reproduce on rounds 28–30 variants |
| 14 | With SSRN or publisher access, check every figure labelled search extract or recollection | Section 8.1 labels updated |
| 15 | Sell 10% (and 20% variant) at next open after a close ≥ +10% vs prior close, excluding ±1 day of earnings (SEC 8-K item 2.02 dates via edgartools) | Rule 7; top-5% profit share reported |
| 16 | After ≥ 35 trading days above EMA 8 (plus ≥ 3 touches) or EMA 21, on a close below: (a) sell, (b) stop under that day's low. Run on members and on a top-decile 6-month-momentum universe | Rule 7 on both universes |
| 17 | Use the detector's UTAD / BC; divergence = price higher high with RSI(14) lower high within 60 bars; sell half, trail the rest | Rule 7; compared with item 11 |
| 18 | Add Weis shortening of thrust and an RS higher low at the spring as filters on item 6 | Improves R per trade without cutting trades by more than half, then rule 7 |
| 19 | Size = slot × min(1, target vol / stock vol), and a VIX-scaled variant; compare with Z1 | Rule 7; DD vs CAGR trade-off reported |
| 20 | Skip new buys within 5 trading days before earnings | Rule 7 |
| 21 | Check every `request.security` in `pine/*.pine` uses `close[1]` with `lookahead_on`; alerts only on confirmed bars; run `tools/sp500/parity_fixtures.py` | Zero look-ahead findings and zero parity mismatches |
| 22 | Rerun baseline and every adopted change at 0.40% a side with gap fills at min(stop, open) | Change still passes rule 7 |
| 23 | Add Phase B minimum length, P&F cause target (pypnf), weekly frame and the event evaluation order to Section 3.2; commit as PREREG | Spec committed before items 6–9 run |
| 24 | Rewrite `reports/Wyckoff indicator confluence evidence.md` from this doc (round 17 correction, red-team fixes, Section 4.5, fix list) | Repo copy matches this doc; committed |

### Results of the work orders (round 35, 3 Dec 2026)

Nothing passed every gate, so the indicator's BUY / SELL rules stay as they are. The S&P 500 research score was removed from the app at your request, so app and TradingView now give the same signals. Full tables: `docs/RESEARCH.md` (round 35), plan and verdicts: `tools/audit/PREREG.md`, logs: `tools/audit/results/r35_*.log`.

Data: 1,124 stocks (U40, U330, U3, U4; survivors only, because the point-in-time S&P 500 download was blocked by Yahoo rate limits). DEV 2008–17, VAL 2018–21, TEST 2022–26 opened once after the DEV / VAL verdicts were committed. Earnings dates from SEC 8-K item 2.02 filings (1,090 stocks).

| Item | Result | Verdict |
| --- | --- | --- |
| 1–5 | None of the dropped rules exists in Pine or the app | Nothing to remove |
| 21 | No look-ahead in Pine; backtest engine and app engine agree on 673 / 673 signals | Pass |
| 6, 7, 23 | Canonical spring: −0.04 R on TEST; vs random range bars +0.78 / +1.09 / +0.70 R, intervals include 0 on DEV and TEST; 16,496 ranges logged | No edge |
| 8 | Inside SMA50 > SMA200 the phase adds no return information (TEST t −1.1); in downtrends Distribution / Markdown has a higher 20%-loss rate on every split (t 3–8) | Risk read only |
| 9, 18 | Weekly springs and the thrust + RS filters: too few events (21–87 per split), intervals include 0 | No edge |
| 10 | RSI(14) 40–45 instead of the dip trigger: −1 to −5 pts a year | Fail |
| 11 | Sell half at the trend exit: fails VAL | Fail |
| 12 | EMA instead of SMA in the SETUP: fails all splits; AVWAP not built | Fail / open |
| 13 | SPA, PBO, deflated Sharpe and random-entry benchmark built; they also reject the round 29 family (SPA 0.53, PBO 0.90) | Added to the adoption rule |
| 15 | Komar rule 1 (sell 10–20% after a +10% day, no earnings): passes DEV, VAL, TEST and 3 of 4 stock sets, drawdown 0.4–2.7 pts smaller | Not supported: fails SPA (p 0.81) and PBO (0.57); on 1,287 fresh stocks it cost 1.1–1.9 pts of CAGR in 2018–21 for 1–5 pts less drawdown |
| 16 | EMA 21 / EMA 8 exits after 7 weeks: fail on TEST (down to −4.1 pts on U40); on a momentum-stock sleeve and on 1,287 fresh stocks (round 36) they cut drawdown in 2008 and 2020 but not return, and the EMA 21 rule was worse in 2022–26 on both sets | Fail |
| 17 | BC / UTAD + RSI divergence, sell half: fails DEV and TEST | Fail |
| 19 | Volatility sizing: drawdown −42.8% → −31.9% on DEV, but CAGR −0.2 to −6.3 pts | Fail |
| 20 | No buys 5 days before earnings: fails all splits | Fail |
| 22 | At 0.40% a side the baseline still holds; Komar rule 1 misses VAL narrowly | Done |
| 24 | Repo copy of this paper synced | Done |

What this means for the framework: keep the trend filter, the dip trigger and the wide exits. Read the Wyckoff phase as a risk warning in downtrends, not as a buy or sell signal. The random-entry benchmark beat the dip trigger on VAL (15.2% vs 14.6%), so most of the edge comes from the trend filter and the exits, not the entry timing.

Still open for the next agent:

- Re-run round 35 on point-in-time S&P 500 members when Yahoo is reachable (removes survivorship bias).
- Re-test Komar rule 1 on a fresh stock set before it becomes an optional setting.
- Item 12 AVWAP ranking and item 14 primary-source check. Round 36 (3 Dec 2026) covered the momentum sleeve and a fresh stock set for Komar's rules: nothing added.

## 1 Background

### 1.1 Wyckoff has verified wording but no numeric thresholds

Wyckoff is a discretionary, top-down method. Its canonical text is shared almost word for word by [StockCharts ChartSchool](https://chartschool.stockcharts.com/table-of-contents/market-analysis/wyckoff-analysis-articles/the-wyckoff-method-a-tutorial) and [Wyckoff Analytics](https://www.wyckoffanalytics.com/wyckoff-method/); both were read directly for this paper.

- **Law of supply and demand:** "When demand is greater than supply, prices rise, and when supply is greater than demand, prices fall."
- **Law of cause and effect:** the cause "can be measured by the horizontal point count in a Point-and-Figure chart"; the effect is the move that follows.
- **Law of effort versus result:** "identifying price-volume convergences and divergences to anticipate potential turning points."

Each schematic runs through five phases. Phase A stops the prior trend, B builds the cause, C tests (typically a spring or UTAD), D trends within the range, and E trends out of it.

| Event | Canonical definition (verified quote or close paraphrase) |
| --- | --- |
| PSY (preliminary supply) | Large interests "begin to unload shares in quantity after a pronounced up-move. Volume expands and price spread widens." |
| BC (buying climax) | "Marked increases in volume and price spread … heavy or urgent buying by the public being filled by professional interests at prices near a top." |
| SC (selling climax) | Mirror of BC: widening spread, panicky public selling absorbed by professionals near a bottom. |
| AR (automatic rally) | Occurs "because intense selling pressure has greatly diminished"; its high defines the top of the trading range (TR). |
| ST (secondary test) | Price "revisits the area of the SC … volume and price spread should be significantly diminished." |
| Spring | "Takes price below the low of the TR and then reverses to close within the TR." **Optional**: Schematic 2 has no spring. |
| SOS (sign of strength) | "A price advance on increasing spread and relatively higher volume." |
| LPS (last point of support) | "The low point of a reaction or pullback after a SOS … on diminished spread and volume." |
| BU / JAC | BU is the "back up" after the SOS "jump across the creek". JAC is not separately defined. |
| UTAD | "The distributional counterpart to the spring." **Optional**. |
| SOW (sign of weakness) | "A down-move to (or slightly past) the lower boundary of the TR, usually on increased spread and volume." |
| LPSY | "A feeble rally on narrow spread" after a SOW. |

Two facts matter for coding. Every event is relative ("increased", "diminished"), and **neither canonical source gives any number** for lookbacks or volume multiples. Springs and UTADs are optional, so a detector that requires them will miss valid ranges.

### 1.2 The proposed stack has eleven rules in four layers

| Layer | Proposed rules |
| --- | --- |
| Regime | Price above 200-day EMA, 50-day EMA rising; VIX context |
| Entry | RSI(14) pulls back to 40–45 and curls up; MACD histogram ticks up; above-average volume; pullback to 21/50-EMA or anchored VWAP |
| Risk | Initial stop 1.5–2×ATR(14) below entry or swing low |
| Exit | Trim 25–50% at RSI > 75 or upper Bollinger Band; trail on 21-EMA, 50-day or 200-day SMA; exit on weekly MACD bearish cross with VIX > 20–25 |
| Wyckoff | Spring or LPS for buys; UTAD or buying climax with RSI divergence for sells |

You already run a related system, the Long-Term Investor Dashboard v2 (Pine v6). It is the baseline any new rule must beat. Its SETUP is close > SMA200, SMA50 > SMA200, SMA200 rising 20 bars, within 25% of the 52-week high, and SPY regime ON or a follow-through day. Its BUY is a short-term dip: RSI(2) ≤ 10, or RSI(4) < 25, or a 7-bar lowest close, with IBS ≤ 0.25. Its SELL uses a 3×ATR(20) stop capped at 15%, a 10×ATR trail, and an SMA200 trend exit at month-end (`.claude/skills/lti-indicator/SKILL.md:24-30`).

## 2 Evidence review per indicator component

Of 16 components, 5 are supported, 3 are contradicted and 8 have never been tested in the form proposed. Grades: **peer-reviewed** (journal or central-bank paper), **practitioner** (vendor, blog, book), **lore** (repeated rule, no test found), **contradicted** (a direct test, usually in your repo, went against it). Academic figures are labelled *secondary* or *search extract* where the primary page could not be opened.

### 2.1 Trend and regime filter: cuts drawdown, not return

At index level, long moving-average filters mainly reduce volatility and drawdown. Faber's rule is a 10-month SMA checked monthly ([CXO](https://www.cxoadvisory.com/strategic-allocation/extension-of-a-quantitative-approach-to-tactical-asset-allocation/), secondary). Zakamulin finds no significant outperformance in the second half of a long sample, though rules do better in bear states ([SSRN 2677212 mirror](https://www.smallake.kr/wp-content/uploads/2016/04/SSRN-id2677212.pdf), search extract). On single stocks, a practitioner golden-cross test on S&P 500 members 2001–2026 returned 7.1% a year vs 9.0% for the index ([MarketInOut](https://www.marketinout.com/blog/golden-cross-backtest-us-canada-uk)).

Your repo agrees. Removing the SPY regime filter in round 3 raised CAGR slightly (7.6% to 8.1%) but deepened max drawdown from −38% to −47% (`docs/RESEARCH.md:255`). In round 12 the follow-through-day switch alone added +1.57 points of CAGR on U330; combined with the month-end trend check it lifted U330 from 7.6% to 10.0%, with drawdown improving from −35.0% to −26.5% (`docs/RESEARCH.md:614-651`). **No EMA version has ever been tested**, so switching SMA to EMA is an untested change to a working rule.

### 2.2 VIX: high readings precede better, not worse, returns

Cboe reports average one-year S&P 500 returns of 23% after VIX > 30 and 33% after VIX > 40, 1990–2021 ([Cboe](https://www.cboe.com/insights/posts/embracing-and-harnessing-volatility-feeling-confident-in-your-strategy/), practitioner). Only 12 fresh VIX > 40 episodes occurred 1990–2026. Volatility-managed portfolios showed a 4.86% market alpha in-sample (Moreira & Muir, [CXO](https://www.cxoadvisory.com/volatility-effects/varying-risk-inversely-with-recentexpected-volatility/), secondary), but real-time versions across 103 strategies generally failed to beat unmanaged ones (Cederburg et al. 2020, search extract). Your repo never backtested VIX. Going to cash on SPY realized volatility > 35% cost 0.2–2.1 points a year in the round 28 audit (`docs/AUDIT_2026-12.md:107-116`). VIX belongs in sizing or display, not as a binary gate.

### 2.3 RSI(14) 40–45 pullback: plausible, untested anywhere

Short-term reversal is real (Jegadeesh 1990; Lehmann 1990) but weak in large caps after 1990 and largely eaten by costs. Connors' RSI(2) has no peer-reviewed test; on SPY its Sharpe fell from 0.97 before publication to 0.68 after ([EmpiricaLab](https://empiricalab.substack.com/p/connors-rsi2-spy), practitioner). The Cardwell/Brown "bull range" behind RSI 40–45 returned **no test at all**. In the repo, RSI(14) crossing up through 30 was noise, with a TEST t-stat of −3.7 (`tools/sp500/results/t2_test.log:7`). Slower confirmation-style entries lost return in round 29. Test RSI(14) 40–45 as a rival trigger, not as an extra filter.

### 2.4 MACD: redundant and noise

MACD is the difference of two EMAs, so it largely repeats price-versus-MA. Chong & Ng found MACD/RSI beat buy-and-hold on the UK FT30 1935–1994, but their 2014 follow-up found the rules "not robust to the choice of market" ([MDPI](https://doi.org/10.3390/jrfm7010001)). Your repo removed MACD from v1 because it duplicated momentum (`docs/RESEARCH.md:75`). In round 31 the bullish cross below zero earned +0.2% / +0.1% / −1.1% 12-month excess return in DEV / VAL / TEST (`docs/SP500_SIGNAL_RESEARCH.md:97`). In one practitioner study of 15,552 RSI(2) backtests, every added filter reduced annual return ([StatOasis](https://statoasis.com/overfit/research/boost-your-rsi2-strategy-for-sp500-by-48-with-this-volume-filter), vendor).

### 2.5 Volume and anchored VWAP: informative, but not as a buy filter

Unusually high volume predicts higher returns over the next month (Gervais, Kaniel & Mingelgrin 2001). High-volume winners reverse sooner (Lee & Swaminathan 2000), which cuts against high-volume breakouts as multi-month conviction. Bulkowski found above-average breakout volume adds about 1.8 points of gain ([thepatternsite](https://www.thepatternsite.com/VolumeStudy.html)). **No academic test of anchored VWAP exists**, and post-earnings drift, its usual anchor rationale, has been absent for large US stocks since about 2006 (Martineau 2022, search extract).

In your repo, six-month win rates on pullback buys were flat across volume bands (61–63%), and EARLY buys on ≥2× volume did worse (`docs/RESEARCH.md:329-341`). Four Wyckoff volume refinements failed in round 24. Only OBV rising faster than price held in all three round 31 periods, at half weight.

### 2.6 Initial stop at 1.5–2×ATR: contradicted

Under a random walk, a stop always lowers expected return; it helps only when returns trend (Kaminski & Lo 2014, search extract). Lo & Remorov report tight stops on single US stocks trail buy-and-hold mainly due to costs (search extract). Round 29's 2×ATR / max 10% stop changed return by −0.2 / −1.5 / +0.4 / −0.8 points and failed. After a STOP sell, the stock was higher 60 bars later 64% of the time. This covers stops on the dip entry only. A tight stop under a structural level, such as a spring low, was never tested, and that is how a Wyckoff trader would use one (`docs/RESEARCH.md:1085-1110`).

### 2.7 Partial profit at RSI > 75 or upper Bollinger: contradicted by the fat right tail

About 4.3% of US firms (1,092 of nearly 26,000) created all net wealth above T-bills 1926–2016 (Bessembinder, [ASU summary](https://knowledge.wpcarey.asu.edu/20181212-research-shows-most-stocks-haven%E2%80%99t-outperformed-treasury-bills), secondary). Bollinger signals decayed: the daily buy-minus-sell spread fell from 0.45% before 1983 to 0.00% after 2001 across 14 indexes ([CXO on Fang, Jacobsen & Qin](https://www.cxoadvisory.com/big-ideas/when-bollinger-bands-snapped/), secondary). Your audit of 7,463 round trips found "the best 5% of trades carry 94% of the profit" (`docs/AUDIT_2026-12.md:68-76`). RSI(14) above 70 was not followed by weakness: excess return was +0.3% in VAL and +3.4% in TEST (t = 1.7), which is noise, not a sell signal. Round 17 tested trims on weakness, not into strength, and none of its 18 add/trim variants passed; selling into strength has never been tested (see 4.5).

### 2.8 Trailing exits: the 200-day survives, faster ones lost

Clare et al. found 3–15% trailing stops added nothing on top of a 200-day rule (search extract). In the repo, 50-day exits failed in rounds 17, 23 and 28; trails of 5, 6 and 8×ATR all lost to 10×ATR. A Friday weekly check was 0.1–0.6 points weaker than month-end. The 21-EMA trail and weekly MACD exit were never tested.

### 2.9 Verdict table

| Component | Evidence grade | Your repo result | Verdict |
| --- | --- | --- | --- |
| Index above 200-day MA | Peer-reviewed (drawdown); return gain fragile | Kept; removing it deepened DD \~9 pts (round 3) | **Supported** (SMA, for risk) |
| Stock trend template 50/200 | Practitioner | SETUP base; loosening failed TEST (round 28) | **Supported** as template, not as a cross |
| EMA instead of SMA | Lore | Never tested | **Unsupported** |
| VIX gate 20–25 | Practitioner; high VIX precedes higher returns | Never tested; vol-to-cash cost 0.2–2.1 pts | **Unsupported**; display only |
| RSI(14) 40–45 | Lore | Never tested | **Unsupported**; test as rival |
| RSI(2)/RSI(4)/7-bar dip + IBS | Peer-reviewed reversal; practitioner RSI(2) | Adopted; swing version failed TEST | **Supported** for position holds |
| MACD confirmation | Peer-reviewed, non-US, not robust | Cross signal noise; never tested as confirmation | **Unsupported; likely redundant** |
| Volume minimum | Peer-reviewed, not as buy filter | Flat across bands; ≥2× worse | **Contradicted** |
| Anchored VWAP | Practitioner | Never tested; no code | **Unsupported** |
| 1.5–2×ATR stop | Theory favours wide stops | 2×ATR failed (round 29) | **Contradicted** |
| Trim at RSI > 75 / upper BB | Contradicted by right tail | Top 5% = 94% of profit; trims into strength never tested | **Unsupported; large trims at odds with the right tail** |
| 21-EMA trail | Lore | Never tested; faster exits lost | **Unsupported** |
| 50-day SMA trail | Practitioner | Failed rounds 17, 23, 28 | **Contradicted** |
| 200-day SMA trend exit | Peer-reviewed (index) | Adopted, month-end check | **Supported** |
| Weekly MACD exit | Lore | Never tested | **Unsupported** |
| Wide 10×ATR trail | Practitioner | Beat 5/6/8×ATR | **Supported** |

## 3 Wyckoff: evidence and objective definitions

### 3.1 No study validates Wyckoff events, and the repo tested proxies, not the method

No peer-reviewed study tests the Wyckoff method or its named events on US equities. The indirect evidence is mixed:

- **Stop runs are real.** Osler's FX order-book work shows stop-loss orders cluster just beyond round numbers and move price further than take-profit orders ([FRBNY SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf), search extract). That gives springs and upthrusts a plausible mechanism, but only shown in currencies.
- **Range breaks decayed.** Trading-range-break rules worked on the Dow 1897–1986 (Brock, Lakonishok & LeBaron 1992, [IDEAS](https://ideas.repec.org/a/bla/jfinan/v47y1992i5p1731-64.html)) but "were not as successful" in 1987–1996 after a data-snooping correction (Sullivan, Timmermann & White 1999, search extract).
- **Patterns carry some information.** Lo, Mamaysky & Wang found automated chart patterns add incremental information on US stocks ([NBER w7613](https://www.nber.org/papers/w7613)).
- **Spring tests are thin.** The only semi-systematic spring test found, on gold, went from +0.23R per trade in-sample to −0.27R out of sample ([MQL5](https://www.mql5.com/en/blogs/post/782618), practitioner).
- **The 99% paper is synthetic.** [arXiv 2403.18839](https://arxiv.org/html/2403.18839v1) reports 99.34% and 99.98% accuracy, but on synthetically generated patterns, with no real-market test or backtest (verified).

Your repo's record is more direct. Its Wyckoff engine is "a moving-average and 40-bar breakout state machine, not a Wyckoff structure detector" (`docs/RESEARCH.md:960`). Within that limit:

| Use | Round | Result | Source |
| --- | --- | --- | --- |
| Veto | 24 | Removing it changed CAGR −0.25 / −0.37 / −0.03 / +0.30 pts; \~2 pts more drawdown on U330 | `docs/RESEARCH.md:953-982` |
| Exit | 4 | Distribution exits cost 1.5–3.9 pts/yr in the round 4 table; 40–47% bought back higher within 60 days | `docs/RESEARCH.md:318-325` |
| Entry | 29 | Proxy spring (W1: low under prior 40-bar low, close back above, inside the uptrend SETUP, stop 3×ATR not under the spring low): CAGR −1.8 / −6.0 / −1.8 / −2.5 pts, but 10-position drawdown 9.5 and 6.3 pts smaller in DEV/VAL. Backup after SOS (W2): −0.6 / −3.0 / +0.3 / −2.6. Only 2012–2018 tested | `docs/RESEARCH.md:1101-1102` |
| Event study | 31 | Spring and SOS noise in all three periods; selling climax rebounds, but 40–56% fell another 20%+ within a year | `docs/SP500_SIGNAL_RESEARCH.md:89-98` |
| Risk | 31 | Markdown had 18.6 / 13.3 / 14.8% 20%+ losers vs 9.2 / 10.5 / 10.4% for Markup, but the plain death-cross state had 17.6 / 13.8 / 14.2%; Distribution 11.4 / 11.8 / 11.6% | `docs/SP500_SIGNAL_RESEARCH.md:80` |

What these tests show is narrower than "Wyckoff failed". **The proxy measured trend state, not range structure.** Markdown's risk signal is matched by the death cross, so it adds nothing yet beyond the trend filter. The spring proxy fired only inside an existing uptrend, ignored volume and range context, used a 3×ATR stop instead of one under the spring low, and was judged on portfolio CAGR with a 10-slot floor that penalises rare triggers through idle cash (\`tools/audit/r29.py:31\`, \`tools/audit/port.py:29-30\`). Round 31's spring event even required 1.5× volume, the opposite of a low-supply spring. The repo has **never tested a canonical range-based detector** (trading range, ST, UTAD, LPS, LPSY) or weekly-bar Wyckoff. The honest verdict is "untested in canonical form", not "failed".

### 3.2 A causal state machine turns events into testable rules

The rules below are a starting specification, not proven settings. Pivot length 6 and the spike thresholds come from public Pine scripts; the 3-bar spring recovery from TradingView spring scripts; other numbers are this paper's defaults. Notation: ATR = ATR(14); RVOL = volume / SMA(volume, 50); spread = high − low; CLV = (close − low) / spread.

| Event | Proposed rule (daily bars, causal) | Parameters to test |
| --- | --- | --- |
| SC | Prior downtrend; close at 50-day low or ≥3×ATR below 20-day high; spread ≥ 2×ATR; RVOL ≥ 2.5; CLV ≥ 0.4 within 2 bars | Spread 1.5–2.5×ATR; RVOL 2.0–3.0 |
| BC | Mirror of SC after an uptrend; CLV ≤ 0.6 | Same grid |
| AR | Highest high 3–15 bars after SC, ≥1.5×ATR above SC low, confirmed pivot. TR top = AR high, bottom = SC low | Window 3–15; pivot k 3–6 |
| Valid TR | Width 1.5×ATR to 25% of price; after ≥15 bars, ≥80% of closes inside the band; containment counted only over bars already seen; invalid after 2 closes > 0.5×ATR outside, checked only after any open 3-bar spring/UT window has closed | Min bars 15–40; containment 70–90% |
| ST | Swing low within 0.5×ATR of SC low; volume ≤ 0.7× SC volume; spread ≤ 0.7× SC spread | Volume ratio 0.5–0.8 |
| Spring | Low below TR bottom by 0.1–1.5×ATR, ≥20 bars into TR; close back inside within ≤3 bars; CLV ≥ 0.4 | Depth band; recovery 1–3 bars |
| Test | Swing low within 10 bars of spring, above spring low, volume ≤ 0.6× spring volume | Window 5–15 |
| SOS | Close above TR top + 0.25×ATR; spread ≥ 1.2×ATR; RVOL ≥ 1.5; close in top third | RVOL 1.2–2.0 |
| LPS / BU | Higher-low pullback after SOS holding above TR midpoint (LPS) or retesting TR top (BU); RVOL < 1.0; retrace ≤ 50% of SOS leg | Retrace 38–62% |
| UTAD | Inside a distribution TR, high above TR top by 0.1–1.5×ATR, close back below within ≤3 bars | Same as spring |
| SOW | Close below TR bottom; spread ≥ 1.2×ATR; RVOL ≥ 1.5 | RVOL 1.2–2.0 |
| LPSY | Weak rally (RVOL < 1, spread < 1×ATR) failing below TR bottom or midpoint | — |
| Effort vs result | Per swing: price move / normalised swing volume; falling ratio over same-direction waves = shortening of thrust (Weis) | Zigzag reversal 1.5–3×ATR |
| Relative strength | Close / SPY above its 50-day average; higher RS low at the spring than at the SC | RS lookback 50–100 |

Three rules keep the detector honest:

1. Date every event at its **confirmation bar**, not the pivot bar, because a pivot with k bars each side is only known k bars later.
2. Log every trading-range candidate, including those that broke down after a "spring", so the test avoids textbook selection bias.
3. Treat springs and UTADs as optional, so a range can reach Phase D without them.

## 4 Proposed integrated framework

The evidence supports a narrow core with wide exits. Wyckoff joins as a set of pre-registered candidate tests, not as adopted rules. "Candidate" means not adopted: the idea goes into the Section 6 queue.

### 4.1 Entry checklist

| Step | Rule | Status | Justification |
| --- | --- | --- | --- |
| 1. Market regime | SPY > 200-day **SMA** (OFF after 3 closes > 2% below), or follow-through day ON | Keep | Round 3: DD −47% without vs −38% with; round 12 FTD +1.57 pts on U330 |
| 2. Stock trend | Close > SMA200; SMA50 > SMA200; SMA200 rising 20 bars; within 25% of 52-week high | Keep | Round 10 rejected dropping "rising"; looser setup failed TEST (round 28) |
| 3. Quality gate | 16-point quality score ≥ 65%, or momentum leader, or low data (S&P 500 research score removed, Dec 2026) | Keep | Rounds 7–9 and 33 (strict missing-data rule); the research-score filter that lifted CAGR 12.7% → 14.3% was removed at your request (`docs/RESEARCH.md:1228`) |
| 4. Dip trigger | RSI(2) ≤ 10, or RSI(4) < 25, or 7-bar lowest close; IBS ≤ 0.25; no gap > 5%; buy next open | Keep | Rounds 3, 10; "buy the dip, not the turn-up" |
| 5. Timeout starter | Buy ½ after 20 bars in SETUP without a trigger | Keep | Round 10 |
| — | Wyckoff phase veto (no buys in Distribution/Markdown) | Display; **candidate** | Its risk signal matches the death cross; test whether it adds anything given trend state |
| — | Canonical spring / LPS entry with stop under the spring low | **Candidate** (top priority) | Never tested in canonical form; proxy cut drawdown 6–10 pts |
| — | RSI(14) 40–45 | **Candidate** rival to step 4 | Untested anywhere |
| — | 50/200 EMA instead of SMA | **Candidate** | Untested |
| — | Anchored VWAP | Display only | Untested; no code |
| — | MACD confirmation | Drop | Repeats the trend filter; cross signal noise |
| — | Volume minimum | Drop | Flat win rates across bands (round 4) |

### 4.2 Exit tiers

| Tier | Rule | Check | Justification |
| --- | --- | --- | --- |
| 0. Initial stop | Entry − 3×ATR(20), capped at 15%; fill at min(stop, open) on gaps | Daily | 2×ATR/10% failed (round 29); no stop failed fresh U4 |
| 1. Trailing stop | Highest close − 10×ATR | Daily | 10× beat 5×, 6×, 8× (rounds 1–4, 28) |
| 2. Trend exit | Close > 2% below SMA200, or 2 closes below | Month-end | Round 12; Friday check 0.1–0.6 pts weaker |
| Candidate | Sell half at the trend exit, hold core half | Month-end | Passed round 12, never built |
| — | Trim at RSI > 75 / upper BB | Drop | Top 5% of trades = 94% of profit; a small no-news trim is a test candidate (4.5) |
| — | 21-EMA / 50-day trail | Drop | 50-day exits failed rounds 17, 23, 28 |
| — | Wyckoff Distribution exit (proxy) | Drop | 1.5–3.9 pts/yr cost (round 4); 40–47% bought back higher |
| — | Weekly MACD / VIX > 20–25 exit | Drop; VIX display only | Untested; vol-to-cash cost 0.2–2.1 pts |

Wide exits have a stated cost: "The 10×ATR trail plus the month-end trend check can let a holding fall 25–30% before a SELL" (`README.md:177`). That is the price of keeping the right tail.

### 4.3 Regime and holding period

Regime ON permits new buys. Regime OFF blocks new buys but does not force sells; forced selling cut drawdown but cost 0.3–1.3 points a year in round 10. Risk-off (SPY 21-day volatility > 35%) is a warning only. For index ETFs, Faber's month-end 10-month SMA beat the stock rules on QQQ in round 14.

The **1-day end of your holding range is not supported**. Swing versions of the dip rule had an edge in DEV (+0.46% a trade, profit factor 1.41) but failed TEST. The median hold in the audit was 62 trading days. Judge the system on drawdown, MAR and the share of profit kept from top trades, not on win rate: it wins 34–41% of trades, with winners 4–6× losers.

### 4.4 The canonical Wyckoff test (from the red-team review)

1. Re-test the spring as an **additional** entry beside the dip trigger, with the stop under the spring low. Judge it in R per trade and return per unit of exposure, with confidence intervals, not only portfolio CAGR.
2. Run the Section 3.2 range detector **outside** the uptrend gate, over 2006–2026 including 2008, 2020 and 2022.
3. Test whether the Wyckoff phase adds information **after conditioning on trend state** (SMA50 vs SMA200).
4. Detect ranges on **weekly** bars and time entries on daily bars, with weekly features shifted one closed week.

### 4.5 External input: Julian Komar's three selling rules

The research partly supports one of the three rules and does not support the other two for your position system. Source: [Julian Komar on X, 2 Dec 2026](https://x.com/BlogJulianKomar/status/2128120768923943021). His stated context: growth and momentum stocks that "can gain 50–100% within a relatively short period", traded mainly when his Market Trend Model is green, held "for weeks or even months".

| Rule (as posted) | Research evidence | Your repo | Verdict for this framework |
| --- | --- | --- | --- |
| 1. Sell into strength: after a +10% day, sell 10–20% | **For:** stocks with the largest one-day return in the past month underperform the lowest decile by more than 1% a month, robust to size, momentum and reversal controls (Bali, Cakici & Whitelaw 2011, [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:99:y:2011:i:2:p:427-446)); a 2022 follow-up finds the post-spike underperformance is general, not only in lottery stocks (Gorman et al., [IDEAS](https://ideas.repec.org/a/now/jnlcfr/104.00000123.html)). Extreme moves **without news** reverse, while moves with news drift on, mainly in small, illiquid stocks (Chan 2003, [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:70:y:2003:i:2:p:223-260)). All abstract-level. **Against:** the right tail. A 10–20% trim caps only a small slice of it, unlike the 25–50% trim in the original stack | Never tested. Round 17 trimmed on weakness, not into strength | **Partly supported; test it.** Small size is the right design. Refine: skip earnings or news gaps, which tend to continue |
| 2. EMA 8 rule: ≥ 7 weeks above EMA 8, ≥ 3 pullbacks to it, then a close below → sell or stop under that day's low | No rigorous test found; practitioner only. Stops add return only when returns trend (Kaminski & Lo 2014), which fits fast momentum names better than your large caps. Tight stops on single stocks generally trail buy-and-hold, mainly through costs, and acting on the close beats acting intraday (Lo & Remorov 2017). A StockCharts momentum-rotation test found trailing stops did not improve results ([Art's Charts](https://articles.stockcharts.com/article/articles-arthurhill-2017-05-systemtrader---trailing-stops-versus-profit-targets-for-a-moving-average-crossover-system/)) | Never tested. Every faster exit lost: 50-day exits (rounds 17, 23, 28), 5–8×ATR trails vs 10×ATR. Stopped-out stocks were higher 60 bars later 64% of the time | **Not supported for the position system.** Round 36 also tested a momentum-stock sleeve: drawdown smaller, return not better, so not supported there either |
| 3. EMA 21 rule: ≥ 7 weeks above EMA 21, then a close below → sell or stop under that day's low | Same as rule 2; practitioner sources call the 21-EMA the "first line of defence" but publish no statistics | Never tested; same analogues as rule 2 | **Not supported for the position system**; round 36 tested a momentum sleeve too: not supported (the EMA 8 rule rarely triggers) |

Three design points are worth keeping even where the rules are not adopted:

1. **Condition the exit on a prior run** (≥ 7 weeks above the average). This is smarter than a plain fast trail, which the repo showed sells recoveries.
2. **"Move the stop under that day's low"** instead of selling at once. This softer exit gives one more day of confirmation, in line with Lo & Remorov's finding that delayed execution beats immediate.
3. **Simple rules you will follow** beat complex ones you won't. That matches your own 33 rounds.

Caveats: the post shows four winning charts, which is selection, not evidence. Komar's universe of 50–100% movers in weeks differs from your large-cap, months-long holds. The tests are fix-list items 15 and 16.

## 5 Free and open-source library stack

Free, permissively licensed Python tools cover the whole pipeline except the Wyckoff detector, which has to be built. Versions and dates were checked live on PyPI on 3 Dec 2026. Prefer the repo's own point-in-time S&P 500 data from round 31 over any free source.

| Category | Pick | License | Latest version | Caveat |
| --- | --- | --- | --- | --- |
| Daily prices | [yfinance](https://pypi.org/project/yfinance/) | Apache-2.0; Yahoo ToS personal use | 1.8.0, Nov 2026 | Unofficial endpoints; delisted names mostly missing |
| Second price source | [pandas-datareader](https://pypi.org/project/pandas-datareader/) (Stooq, FRED for VIX) | BSD-3 | 0.11.1, Jun 2026 | Many readers broken; Stooq and FRED work |
| Keyed EOD backup | [massive](https://pypi.org/project/massive/) (ex-Polygon) | Client MIT; freemium data | 2.12.1, Dec 2026 | Free tier 5 calls/min |
| Point-in-time membership | [fja05680/sp500](https://github.com/fja05680/sp500) | Not verified | GitHub only | Built from Wikipedia; gaps before \~2000 |
| Filings, insiders | [edgartools](https://pypi.org/project/edgartools/) | MIT | 6.5.0, Nov 2026 | SEC fair-access rules |
| Indicators (reference) | [TA-Lib](https://pypi.org/project/TA-Lib/) | BSD-2 | 0.8.3.post1, Nov 2026 | Wilder warm-up periods for RSI/ATR |
| Indicators (pandas) | [pandas-ta-classic](https://pypi.org/project/pandas-ta-classic/) | MIT | 0.9.0, Oct 2026 | Avoid original pandas-ta (beta only, repo 404) |
| Indicators (Polars) | [polars\_ta](https://pypi.org/project/polars-ta/) | MIT | 0.5.18, Oct 2026 | Docs partly in Chinese |
| Incremental scan | [talipp](https://pypi.org/project/talipp/) | MIT | 2.7.0, Sep 2025 | Smaller indicator set |
| Swings / pivots | [scipy.signal.find\_peaks](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.find_peaks.html) | BSD-3 | Active | Peak known only `distance` bars later |
| Change points (ranges) | [ruptures](https://pypi.org/project/ruptures/) | BSD-2 | 1.1.10, Sep 2025 | Offline fit looks ahead; use expanding windows |
| Regime model | [hmmlearn](https://pypi.org/project/hmmlearn/) | BSD | 0.3.3, Oct 2024 | Limited maintenance; use filtered, not smoothed, states |
| Shape search | [stumpy](https://pypi.org/project/stumpy/) | BSD-3 | 1.14.1, Feb 2026 | Finds similar shapes, not causes |
| Point & Figure (cause count) | [pypnf](https://pypi.org/project/pypnf/) | GPL-2 | 0.9, Jun 2026 | Copyleft if distributed |
| Wyckoff detector | None mature; [srl-python-indicators](https://github.com/srlcarlg/srl-python-indicators) for Weis-wave ideas | — | 69 stars | Build custom from the Section 3.2 rules |
| Research sweeps | [vectorbt](https://pypi.org/project/vectorbt/) | Apache-2.0 + Commons Clause | 1.2.2, Nov 2026 | Not OSI open source; weekly/daily alignment manual |
| Portfolio backtest | [zipline-reloaded](https://pypi.org/project/zipline-reloaded/) | Apache-2.0 | 3.2.1, Oct 2026 | Data-bundle learning curve |
| Data-snooping tests | [arch](https://pypi.org/project/arch/) (SPA, StepM, MCS, block bootstrap) | NCSA | 9.0.0, Nov 2026 | — |
| Cross-validation | [skfolio](https://pypi.org/project/skfolio/) (WalkForward, CombinatorialPurgedCV) | BSD-3 | 1.15.10, Dec 2026 | — |
| Deflated Sharpe / PBO | Self-coded from Bailey & López de Prado | — | — | mlfinlab is now paid |
| Signal IC | [alphalens-reloaded](https://pypi.org/project/alphalens-reloaded/) | Apache-2.0 | 0.5.1, Oct 2026 | — |
| Metrics, tearsheets | [quantstats](https://pypi.org/project/quantstats/), [empyrical-reloaded](https://pypi.org/project/empyrical-reloaded/) | Apache-2.0 | 0.0.86; 0.7.3 | quantstats still 0.0.x |
| Chart review | [plotly](https://pypi.org/project/plotly/), TradingView [lightweight-charts](https://github.com/tradingview/lightweight-charts) | MIT; Apache-2.0 | 7.2.0, Nov 2026 | Slow with many bars |
| Storage and scans | [Polars](https://pypi.org/project/polars/) + [DuckDB](https://pypi.org/project/duckdb/) | MIT | 2.2.0; 2.0.1 | DuckDB ASOF JOIN suits point-in-time joins |

Avoid for anything you might share or sell: backtesting.py (AGPL-3.0, single asset), PyBroker (Commons Clause) and backtrader (GPLv3, no release since 2023). On GitHub, the largest "wyckoff" project is an AI screener (WyckoffTradingAgent, 786 stars); none publishes validated event labels. Pine Script stays useful for visual parity checks but cannot run in bulk.

## 6 Validation protocol

A rule is adopted only if it passes every gate below on every data set; you already follow most of them.

1. **Pre-register.** Commit a PREREG file listing every variant and parameter before running. Use a small grid (ATR multiples 2, 3, 4), not a fine sweep. TEST is opened once; post-result changes are dated amendments that cannot decide adoption (`.claude/skills/stock-signal-research/SKILL.md:86-91`).
2. **Point-in-time universe.** S&P 500 members 2006–2026 as of each date, as in round 31, plus the random U5 set of 1,286 SEC tickers as a breadth check. Report membership-days with missing prices. Delisted firms are mostly losers, so today's constituents overstate returns ([Alpha Architect](https://alphaarchitect.com/dealing-with-delistings-a-critical-aspect-for-stock-selection-research/)).
3. **Realistic fills.** Next-open fills; costs of 0.07–0.40% a side; close ≥ $5 and 50-day dollar volume ≥ $5M; stops filled at min(stop, open) on gap-down days.
4. **Three-way split plus combinatorial checks.** Keep DEV 2006–17 / VAL 2018–21 / TEST 2022–26. Add a rolling walk-forward for reporting and combinatorial purged cross-validation with an embargo; a synthetic study found the latter better at preventing false discoveries (Ariana et al., secondary). Report 2008, 2020 and 2022 separately.
5. **Correct for the number of trials.** Run Hansen's SPA test across all pre-registered variants (`arch.bootstrap.SPA`); require p < 0.05. Compute the deflated Sharpe ratio (adjusts for trials, sample length and non-normal returns) and the probability of backtest overfitting (PBO: the chance the in-sample best ranks below the median out of sample); require PBO < 0.5. Harvey, Liu & Zhu argue new factors need t ≈ 3.0 (search extract). As rough arithmetic, t ≥ 3 at a per-trade Sharpe of 0.15 needs about 400 trades.
6. **No look-ahead.** In Pine, request higher-timeframe data as `request.security(sym, "1D", close[1], lookahead = barmerge.lookahead_on)`; `lookahead_on` without `[1]` leaks future bars ([TradingView docs](https://tradingview.com/pine-script-docs/concepts/repainting)). In Python, date pivots, change points and HMM states at their confirmation bar; build weekly features on closed Friday bars, shift one week, then forward-fill to daily.
7. **Right benchmarks.** Compare with buy-and-hold of the same universe, with SPY, and with **random entries using the same exit and holding-time distribution**, which isolates entry skill.
8. **Right metrics.** CAGR, Sharpe, MAR, max drawdown and its duration, profit factor, expectancy in R, win rate, time in market, and the share of profit from the top 1/5/10% of trades. Block-bootstrap the trades and report the 5th-percentile drawdown.
9. **Adoption rule.** Sharpe ≥ baseline, CAGR ≥ baseline − 0.5 pt, max drawdown no more than 3 pts worse, on all universes and both half-periods (`.claude/skills/lti-indicator/SKILL.md:90-92`), plus SPA and PBO. You make the final call; overrides are logged as a user decision.

Expect live results below the backtest. McLean & Pontiff found anomaly returns 26% lower out of sample and 58% lower after publication ([CXO](https://www.cxoadvisory.com/big-ideas/effects-of-market-adaptation/), secondary).

## 7 Red-team review by an expert chart reader

Verdict: **accept with major revisions**, now applied. The reviewer was briefed as a 25-year CMT-level technician trained in the Pruden/Fraser/Weis Wyckoff tradition who also runs systematic backtests. They checked 16 figures against repo logs, code and docs; price data was not in the workspace, so no test was re-run. Full review: `research_notes/Wyckoff indicator confluence evidence/red_team_review.md`.

> "The report's advice for the existing LTI system is sound and well documented … Its Wyckoff verdict is not sound. Every Wyckoff test it cites used a rolling-40-bar proxy, inside an uptrend gate, without a structural stop, scored on portfolio CAGR or 12-month unstopped returns, and in a bull-only period."

| ID | Severity | Finding | Resolution in this paper |
| --- | --- | --- | --- |
| C1 | Critical | The "spring" tested is a strawman: a 40-bar-low undercut inside the uptrend gate, with no range, volume, test or structural stop (`tools/audit/r29.py:31`). Round 31's spring even required 1.5× volume | Fixed: verdict changed to "untested in canonical form" (Abstract, 3.1, 4.1) |
| C2 | Critical | The "risk veto" credits Wyckoff with the trend filter: Markdown 18.6/13.3/14.8% vs death cross 17.6/13.8/14.2% | Fixed: veto moved to display + candidate; conditional test added (4.4 item 3) |
| C3 | Critical | Wrong yardstick: CAGR with a 10-slot floor penalises rare triggers via idle cash; W1 cut drawdown 9.5/6.3 pts, raised win rate, halved the worst trade | Fixed: reported in 3.1; R-based, exposure-adjusted test added (4.4 item 1) |
| M1 | Major | Quality-gate figure was a superseded post-hoc check | Fixed: cites round 33 (12.7% → 14.3%) |
| M2 | Major | FTD credited with the combined result | Fixed: FTD alone +1.57 pts |
| M3 | Major | Spring tests ran only on 2012–2018, never 2008/2020/2022 | Fixed: stated in 3.1; bear slices required (4.4 item 2) |
| M4 | Major | "Tight stops contradicted" generalised beyond the dip entry | Fixed: scoped in 2.6; structural-stop test queued |
| M5 | Major | MACD graded Contradicted without a confirmation test | Fixed: now "Unsupported; likely redundant" |
| M6 | Major | Detector spec: range invalidation conflicts with spring recovery; containment can look ahead; no Phase B duration, P&F cause or weekly frame | Partly fixed: order and causality defined in 3.2; Phase B, P&F and weekly parameters left for the PREREG |
| M7 | Major | Selective reporting: W2 VAL was +0.3; "0.6 to 6.0" wrong; W2's better DEV per-trade average omitted | Fixed: full W1/W2 figures in 3.1 |
| m1–m10 | Minor | Ten figure-precision and labelling points, e.g. RSI > 70 TEST +3.4% has t = 1.7 and VAL +0.3, so it is noise, not support | Applied where the figure appears in this doc |

What the reviewer confirmed holds: keep the 3×/10×ATR exits and the month-end SMA200 exit; drop RSI > 75 trims, 21-EMA/50-day trails, VIX gates and MACD confirmation.

The reviewer's four priority demands are now Section 4.4: a structural-stop spring judged in R, a range detector run outside the uptrend gate through bear markets, a test of phase information beyond trend state, and weekly ranges with daily timing.

## 8 Limitations, conclusion and references

### 8.1 Limitations

- **Source access.** SSRN returned Cloudflare challenge pages on every attempt, and publisher, NBER and most author sites were outside the session's allowed hosts. No academic figure was checked against a primary abstract or PDF.
  - *Verified:* canonical Wyckoff definitions (ChartSchool, Wyckoff Analytics) and the arXiv paper.
  - *Secondary:* McLean–Pontiff, Fang–Jacobsen–Qin, Moreira–Muir, Bessembinder (ASU summary), Faber rule.
  - *Search extract / recollection:* all other journal figures. Several precise numbers were left out for this reason.
- **Repo evidence is strong but not independent.** Free price data with survivorship gaps, overlapping universes, and a Wyckoff proxy rather than a range detector.
- **The detector rules in 3.2 are proposals** with no published validation.
- **Practitioner VIX statistics** rest on few, overlapping episodes.
- **Much academic evidence is index- or futures-level**; single-stock evidence for the same rules is thinner.
- **No test was run for this paper**, as requested. All new ideas are candidates for pre-registered testing.

### 8.2 Conclusion

The confluence idea assumes more agreeing indicators make a better signal. In your data, added price-derived timing filters have mostly removed trades, including the few large winners that carry the system. Quality filters are the exception. The way forward is a narrower checklist with wide exits, plus a proper test of Wyckoff.

Wyckoff has not yet been tested in the form chart readers use: a range-based structure, a spring with a stop under its low, judged in R per trade, through bear markets, ideally on weekly ranges. That test is now fully specified (Sections 3.2, 4.4 and 6) and buildable with free tools (Section 5). The protocol, not the number of indicators, is what will make chart signals trustworthy.

### 8.3 References

**Your repository** (paths relative to the repo root): `docs/RESEARCH.md` (rounds 1–33) · `docs/SP500_SIGNAL_RESEARCH.md` (round 31) · `docs/AUDIT_2026-12.md` (round 28 audit) · `tools/audit/r29.py`, `tools/audit/port.py`, `tools/audit/results/r29_*.log` · `tools/sp500/results/t2_*.log` · `.claude/skills/lti-indicator/SKILL.md` · `.claude/skills/stock-signal-research/SKILL.md` · full notes and draft in `research_notes/Wyckoff indicator confluence evidence/` and `reports/Wyckoff indicator confluence evidence.md`.

**Wyckoff**

- [StockCharts ChartSchool: The Wyckoff Method, a tutorial](https://chartschool.stockcharts.com/table-of-contents/market-analysis/wyckoff-analysis-articles/the-wyckoff-method-a-tutorial)
- [Wyckoff Analytics: The Wyckoff Method](https://www.wyckoffanalytics.com/wyckoff-method/)
- [Pal 2024, LSTM pattern recognition in currency trading (arXiv 2403.18839)](https://arxiv.org/html/2403.18839v1)
- [Osler, FRBNY Staff Report 150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf)
- [Brock, Lakonishok & LeBaron 1992](https://ideas.repec.org/a/bla/jfinan/v47y1992i5p1731-64.html)
- [Lo, Mamaysky & Wang 2000 (NBER w7613)](https://www.nber.org/papers/w7613)
- [MQL5 gold spring test](https://www.mql5.com/en/blogs/post/782618)

**Indicators and exits**

- [CXO: Faber 10-month SMA extension](https://www.cxoadvisory.com/strategic-allocation/extension-of-a-quantitative-approach-to-tactical-asset-allocation/)
- [Zakamulin, SSRN 2677212 (mirror)](https://www.smallake.kr/wp-content/uploads/2016/04/SSRN-id2677212.pdf)
- [MarketInOut golden-cross backtest](https://www.marketinout.com/blog/golden-cross-backtest-us-canada-uk)
- [Cboe on VIX and forward returns](https://www.cboe.com/insights/posts/embracing-and-harnessing-volatility-feeling-confident-in-your-strategy/)
- [CXO: Moreira & Muir](https://www.cxoadvisory.com/volatility-effects/varying-risk-inversely-with-recentexpected-volatility/)
- [EmpiricaLab: Connors RSI(2) on SPY](https://empiricalab.substack.com/p/connors-rsi2-spy)
- [Chong & Ng follow-up (MDPI)](https://doi.org/10.3390/jrfm7010001)
- [StatOasis RSI(2) filter study](https://statoasis.com/overfit/research/boost-your-rsi2-strategy-for-sp500-by-48-with-this-volume-filter)
- [Bulkowski volume study](https://www.thepatternsite.com/VolumeStudy.html)
- [ASU: Bessembinder summary](https://knowledge.wpcarey.asu.edu/20181212-research-shows-most-stocks-haven%E2%80%99t-outperformed-treasury-bills)
- [CXO: Fang, Jacobsen & Qin on Bollinger Bands](https://www.cxoadvisory.com/big-ideas/when-bollinger-bands-snapped/)
- [Kaminski & Lo 2014 (IDEAS)](https://ideas.repec.org/a/eee/finmar/v18y2014icp234-254.html)
- [Odean 1998, disposition effect](https://faculty.haas.berkeley.edu/odean/papers/disposition/disposition.html)

**Validation**

- [White 2000, Reality Check](https://users.ssc.wisc.edu/~bhansen/718/White2000.pdf)
- [Harvey, Liu & Zhu (NBER w20592)](https://nber.org/papers/w20592)
- [Bailey, Borwein, López de Prado & Zhu, PBO](https://escholarship.org/content/qt4w1110bb/qt4w1110bb.pdf)
- [CXO: McLean & Pontiff](https://www.cxoadvisory.com/big-ideas/effects-of-market-adaptation/)
- [Alpha Architect on delistings](https://alphaarchitect.com/dealing-with-delistings-a-critical-aspect-for-stock-selection-research/)
- [TradingView Pine docs: repainting](https://tradingview.com/pine-script-docs/concepts/repainting)

**Libraries:** PyPI and GitHub pages as linked in Section 5.
