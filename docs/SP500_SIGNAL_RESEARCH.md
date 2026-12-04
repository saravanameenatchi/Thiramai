# When to buy and when to sell: what survives on 20 years of S&P 500 data

Round 31, 2 Dec 2026. Code and every table: `tools/sp500/`. Plan written before the tests: `tools/sp500/PREREG.md`.

> Not financial advice. This is a record of what held up on past data and what did not. Read section 9 (limits)
> before using any of it with money.

## 1. The short answer

| Question | What the data says |
|---|---|
| Is there one calculation that says "bottom", "middle" or "peak" **and** which way the price goes next? | **No.** Where a stock sits in its cycle can be described exactly (section 6), but in 2006-2026 that position did not predict the next 12 months in a stable way. It predicts **risk**: stocks in BOTTOM or DECLINE zones were 1.5-2× as likely to lose another 20%+ |
| Which of ~50 popular signals predicted return on S&P 500 stocks? | One held in all three periods: **a shrinking share count** (buybacks). Four others held weakly. Everything else, including momentum, value, Piotroski, Wyckoff phase, golden cross, RSI and MACD, flipped sign between periods |
| Do insider buys work? | **Not in large caps after 2012.** Insider purchases beat the other members only 46-51% of the time over 12 months (a coin flip). "Routine" buyers were consistently **worse** than the index. An insider's past record did not repeat |
| Do institutions (13F) help? | Changes in the number of holders: noise. A **high** institutional share predicted slightly **lower** returns in all three periods |
| What can be used? | Two things passed out-of-sample: **(a)** the composite research score as a **filter** on the existing LTI BUY signals (+1.7 to +3.3 pts a year, smaller drawdown; **now in the app**), **(b)** a **loss-risk score** that sorts stocks by their chance of a 20%+ fall (19% vs 7.5% in 2022-26). Low-risk stocks also earned less, so (b) is a position-size dial, not a buy signal |
| Did anything beat simply holding the index? | **No.** The best version of the LTI system earned 6.5% a year in 2022-26 against 10.9% for SPY, and 15.8% vs 14.9% in 2011-21 |

The most useful finding for a long-term investment firm is the last row. A rule set that beat SPY by a small
margin in 2011-21 and trailed it by 4 points a year in 2022-26 is not an edge you can build an institution on.
Section 8 has the recommendation.

## 2. What was tested, and how

| Item | Detail |
|---|---|
| Stocks | Every company in the S&P 500 at each month-end, Jan 2006 to Nov 2026 (point-in-time membership, 1,012 membership spells) |
| Prices | Yahoo daily, dividends included, **620 companies** found. Coverage of the members: 59% in 2006, 70% in 2011, 84% in 2017, 93% in 2022, 98% in 2026 |
| Fundamentals | SEC XBRL 10-K and 10-Q, trailing 12 months, each value used only from the day **after** it was filed. 612 companies, 37,500 filings, from 2009-2010 |
| Insiders | SEC Form 4, 2006 Q1 to 2026 Q3: 11,600 open-market purchases and 133,000 sales by officers and directors of members |
| Institutions | SEC Form 13F, Q2 2013 to Q2 2026: 3,300-8,800 managers per quarter, used only 50 days after the quarter end (the filing deadline) |
| Sample | 101,395 stock-months |
| Periods | **DEV** 2006-2017 (build), **VAL** 2018-2021 (check), **TEST** 2022-Nov 2026 (opened once, after the weights were frozen) |
| Benchmark | All covered members, equal weight (same survivor bias as the signals); also SPY and RSP |

**The rule for trusting a book claim.** Each signal's direction was written down in advance from the book or paper
it came from. It was then graded on DEV and VAL only:

| Grade | Rule | Weight in the composite |
|---|---|---|
| **Works** | DEV: rank correlation with future return t ≥ 2 in the claimed direction, best fifth beats all members. VAL: same sign, best fifth beats all members | 1 |
| **Weak** | Right direction in DEV and in VAL, but not strong enough for "Works" | ½ |
| **Noise / wrong** | Wrong direction in DEV, or the sign flips in VAL | 0 |

This is how "less weight rather than avoid completely" was implemented: nothing was thrown away by opinion, only
by the data. TEST then checked whether the weights still made sense on years nobody had looked at.

## 3. Signal scorecard: book claims against the data

IC = rank correlation between the signal and the next return, in % (above 0 = the claim worked). TEST was not used
to set weights.

### Fundamentals

| Claim (source) | DEV IC | VAL IC | Weight | TEST IC | Verdict |
|---|---|---|---|---|---|
| Companies that shrink their share count outperform (buyback / net issuance; Pontiff-Woodgate, Fama-French 2008) | +6.3 (t 2.2) | +4.7 | **1** | +4.4 | **Held in all three.** Best fifth +2.1 / +2.1 / +3.4 pts a year over all members |
| The LTI quality score (12 business checks) | +4.5 (t 2.1) | +0.9 | ½ | +3.9 | Held weakly |
| High return on capital (Greenblatt) | +0.8 | +1.9 | ½ | +1.2 | Held weakly |
| Altman Z: safer balance sheet | +0.9 | +2.5 | ½ | −0.1 | Faded in TEST |
| High gross profit / assets (Novy-Marx 2013) | +0.5 | +1.9 | ½ | −0.4 | Faded in TEST |
| Low accruals (Sloan 1996) | +0.1 | +0.5 | ½ | −0.3 | Faded in TEST |
| Cheap against its **own** 5-year price-to-sales | +0.3 | +1.1 | ½ | −2.0 | Reversed in TEST |
| Cheap against the market: earnings / FCF / EBIT-EV / book / sales yield (Graham, Fama-French) | −0.9 to +0.9 | −1.5 to −2.4 | 0 | +0.1 to +1.9 | **Noise.** Cheap stocks lagged badly in 2018-21 and had more 20%+ losers in every period |
| Magic formula (Greenblatt) | +0.1 | −0.3 | 0 | +1.9 | Noise |
| Piotroski F-score ≥ high | +3.8 | −2.6 | 0 | −0.8 | Noise in large caps (the paper was about cheap small stocks) |
| Low asset growth (Cooper-Gulen-Schill) | +4.8 | −5.9 | 0 | −0.7 | Flipped |
| Revenue growth, margin improvement, earnings acceleration (CAN SLIM "C" and "A") | −1.6 to +0.5 | −1.4 to −0.3 | 0 | −0.4 to +0.9 | Flipped. Margin improvement at 12 months: worst in DEV (−4.5, t −3.1), best in TEST (+7.0) |
| Low debt | −0.5 | −1.1 | 0 | +0.8 | Noise |

### Price, trend, Wyckoff and indicators

| Claim | DEV IC | VAL IC | Weight | TEST IC | Verdict |
|---|---|---|---|---|---|
| 12-1 month momentum (Jegadeesh-Titman) | −0.5 | −3.9 | 0 | +2.6 (12 months: +5.4) | **Flipped.** Lost in 2006-21 on S&P members, won in 2022-26. Momentum crashes (2009) dominate DEV |
| Near the 52-week high (George-Hwang) | −1.5 | −1.3 | 0 | +3.9 | Noise for return; **fewer big losers** (see A1) |
| Last month's loser bounces (1-month reversal) | +1.3 | +0.9 | ½ | −0.4 | Faded |
| Buy the dip: far below the 3-year high | +0.3 | +1.0 | ½ | −1.8 | Faded; and 21-24% of these stocks fell another 20% |
| Low volatility / low beta (Baker-Haugen) | +3.0 / +1.3 | −5.3 / −9.3 | 0 | −4.5 / −11.4 | Flipped for return. **Strongly fewer big losers** in all three periods |
| Wyckoff phase (repo engine): Markup / Accumulation good, Distribution / Markdown bad | −0.9 | +0.5 | 0 | +4.1 | Flipped for return. **Markdown had the most 20%+ losers in all three periods** (18.6 / 13.3 / 14.8% vs Markup 9.2 / 10.5 / 10.4%) |
| On-balance volume rising faster than price (accumulation) | +2.0 | +1.4 | ½ | +1.0 | Weak, but held in all three |
| Up-volume / down-volume, Chaikin money flow, volume dry-up | −1.1 to +0.8 | −2.4 to +2.0 | 0 | +1.6 to +5.0 | Noise / flipped |
| Golden cross (50 above 200 SMA) | −0.5 | −0.6 | 0 | +3.3 | Noise for return; the death-cross side had more 20%+ losers in all three (17.6 / 13.8 / 14.2% vs 10.2 / 10.3 / 10.9%) |
| RSI(14), MACD histogram, ADX, Bollinger %B | −2.1 to +3.0 | −0.5 to +2.1 | 0 | −0.5 to +4.5 | Noise; Bollinger "buy the lower band" worked in DEV (t 2.7) and reversed after |
| Long-term losers rebound (De Bondt-Thaler) | +1.3 | −15.5 | 0 | −4.9 | Wrong |

### Pattern and event signals (excess 12-month return over all members, share that beat)

| Event | DEV | VAL | TEST | Verdict |
|---|---|---|---|---|
| Wyckoff spring (new 40-bar low, close back inside, 1.5× volume) | +0.2%, 47% | +1.6%, 48% | −0.3%, 46% | Noise |
| Wyckoff sign of strength (close above the 40-bar high on 1.5× volume) | +0.2%, 46% | −0.5%, 46% | +4.0%, 48% | Noise |
| Selling climax (52-week low on 2.5× volume) | +7.0%, 45% | +14.9%, 55% | +0.8%, 48% | Big average from a few rebounds: 40-56% fell 20%+ below the climax-day close within a year |
| Golden cross / death cross | −0.3% / −0.3% | −0.7% / +0.2% | +0.3% / −2.7% | Noise |
| First new 52-week high in 6 months | −0.9% | +0.7% | +4.1% | Noise |
| RSI(14) crossing up through 30 | +1.1% | 0.0% | −2.2% | Noise |
| MACD bullish cross below zero | +0.2% | +0.1% | −1.1% | Noise |
| Engine enters Markup / Distribution | −0.3% / −0.3% | −2.6% / −2.3% | +0.8% / −1.3% | Noise |

Earlier rounds in this repo found the same for cup-with-handle (round 30), Weinstein / Turtle / Minervini (round 22)
and bottom entries after a climax (rounds 5 and 27).

## 4. Insiders: success rates

Each row is a type of insider event among S&P 500 members. "Beat" = share of events where the stock beat the average
member over the next 12 months. "Extra 20%+ fallers" = how many more percentage points of these stocks fell 20%+
below the filing-day price within a year, compared with all members on the same days.

| Insider event | DEV 2006-17 | VAL 2018-21 | TEST 2022-26 | Verdict |
|---|---|---|---|---|
| Any open-market purchase | +3.6%, beat 47% (n 4,339) | +1.7%, 49% | −1.2%, 48% | Coin flip |
| **Opportunistic** buyer (Cohen-Malloy-Pomorski 2012) | **+9.2%, 51%, t 2.0** | −0.1%, 47% | −1.5%, 50% | Worked in the paper's era, gone after publication |
| **Routine** buyer (same month every year) | −6.1%, 35% | −11.6%, 39% | −11.0%, 29% | **Consistently bad** (small samples: 51-179) |
| CEO / CFO purchase | +1.6%, 48% | +2.2%, 54% | −1.8%, 46% | Noise |
| Purchase of $1 million or more | +0.4%, 46% | +2.4%, 46% | +0.1%, 52% | Noise, and 5 pts more 20%+ fallers |
| Cluster: 3+ insiders buy within 30 days | +1.8%, 44% | +2.2%, 52% | −0.8%, 50% | Noise |
| Purchase after a 20%+ fall from the 52-week high | +8.7%, 48% | +4.6%, 50% | −0.4%, 50% | Big averages from a few rebounds; **8-13 pts more 20%+ fallers** |
| Purchase near the 52-week high | −1.2%, 43% | +0.6%, 54% | −3.6%, 48% | Noise, but far fewer fallers |
| Insider with a good record (3+ earlier buys, 60%+ beat the index) | −5.2%, 40% | +5.5%, 53% | +2.3%, 55% | **Record does not repeat** (DEV reversed) |
| Insider with a bad record | +12.8%, 49% | −1.9%, 45% | −3.3%, 49% | Same |
| Sales outside a 10b5-1 plan | −0.7%, 47% | −0.6%, 49% | +0.7%, 47% | Very mild warning at most |
| Sales under a 10b5-1 plan | +0.2%, 50% | +2.8%, 52% | **+5.4%, 50%, t 5.2** | Not a warning sign; if anything the opposite |
| Cluster sale (5+ non-plan sellers in 30 days) | −0.5% | −1.5% | +2.8% | Noise |
| CEO sells $1M+ outside a plan | −0.4% | −1.8% | +1.8% | Noise |

As monthly ranks, the insider measures (net buyers minus sellers, $ bought / market value, number of non-plan
sellers) were weakly right in DEV and VAL and stayed weakly right in TEST. They carry weight ½ in the composite, and
the insider leg alone did **not** improve the LTI signals (section 7).

Why it differs from the books: the classic insider studies use all US stocks, where small companies dominate and
insiders know much more than the market. In the S&P 500, insider purchases are rare (about 550 a year among 500
companies) and often symbolic. Many arrive after a fall, which also means more risk.

## 5. Institutions (13F)

| Measure | DEV IC (2013-17) | VAL IC | TEST IC | Verdict |
|---|---|---|---|---|
| Change in the number of 13F holders (Chen-Hong-Stein "breadth") | +0.3 | −0.9 | +1.1 | Noise |
| Change in shares held by 13F managers | 0.0 | −0.1 | −1.4 | Noise |
| Share of the company held by 13F managers | −0.7 | +0.5 | −1.8 | Slightly **negative** at 12 months in all three (best fifth −3.3 / −2.7 / −3.5 pts) |

13F data arrives 45 days after each quarter and almost every S&P 500 stock is 70-90% institutionally held, so there
is little room for information. Copying "smart money" is not supported by this data for large caps.

## 6. The cycle calculation: bottom, early, middle, late, top, decline

Each stock gets one zone at each month-end from fixed rules (`tools/sp500/comp.py`):

| Zone | Rule (all on the daily close) |
|---|---|
| **BOTTOM / base** | Below the 200-day average, at most 75% of the 3-year high, no new 6-month low in the last 3 months |
| **EARLY advance** | Above a rising 200-day average, within 12 months of crossing it after a 25%+ drawdown |
| **MIDDLE** | Above a rising 200-day average, at most 25% above it |
| **LATE / extended** | More than 25% above the 200-day average, or expensive against its own 5-year history within 5% of the 52-week high |
| **TOP / breaking** | Below the 50-day but above the 200-day average, within 15% of the 52-week high, down-volume 1.3× up-volume |
| **DECLINE** | Below the 200-day average with a new 6-month low in the last 3 months |

What happened next (12 months; excess over all members / share losing 20%+ / average best rise within 24 months):

| Zone | DEV 2006-17 | VAL 2018-21 | TEST 2022-26 |
|---|---|---|---|
| BOTTOM | −3.2% / **15.7%** / +68% | +5.1% / **17.5%** / +87% | −0.8% / **16.4%** / +55% |
| EARLY | −0.7% / 9.6% / +47% | −3.7% / 13.6% / +57% | +0.4% / 11.1% / +54% |
| MIDDLE | +0.1% / 10.0% / +38% | +1.7% / 8.6% / +45% | −2.1% / 9.1% / +47% |
| LATE | +0.3% / 9.3% / +51% | +0.3% / 6.4% / +53% | +6.1% / 10.9% / +68% |
| TOP | +0.1% / 8.8% / +44% | +2.5% / 6.5% / +56% | +0.6% / 9.3% / +49% |
| DECLINE | +0.9% / **19.3%** / +58% | +0.4% / 12.8% / +70% | −1.0% / 15.1% / +52% |

- **The return order changes every period.** "Buy at the bottom, sell at the top" did not hold: BOTTOM was the
  worst zone in DEV and the best in VAL, and LATE / extended stocks did best in TEST.
- **The risk order is stable.** BOTTOM and DECLINE stocks fell another 20%+ about 1.5-2× as often as MIDDLE stocks,
  in all three periods. They also had the biggest rebounds, which is why the books' anecdotes look convincing.
- Splitting each zone by the composite score did not give a stable order either.

So the zone is shown in the app as **information only**, with this warning.

**Loss-risk score (amendment A1, then confirmed in TEST).** The average rank of five price measures: low volatility,
low beta, small biggest daily jump, close to the 52-week high, high in the 3-year range.

| Fifth | Share losing 20%+ in 12 months (DEV / VAL / TEST) | Excess 12-month return (DEV / VAL / TEST) |
|---|---|---|
| Riskiest | 20.8 / 22.4 / 19.3% | +3.3 / +5.8 / +5.0% |
| Safest | 6.9 / 6.1 / 7.5% | −1.8 / −4.8 / −3.5% |

The prediction written before TEST (safest < all < riskiest for losses, and safest earns less) held. This is the
most reliable calculation in the study, and it measures **risk, not opportunity**. Use it to size positions.

## 7. What changed in the app, and why

The composite score (four legs with the weights above: value, quality, trend / position, insiders) was tested two ways.

**T6, as a stock picker on its own** (top 30 members, monthly): **failed.** In 2011-21 it earned 16.7% a year vs 15.2%
equal weight but with a −54% drawdown; in 2022-26, 6.6% vs 9.8%. In TEST the best fifth did slightly worse than average.

**T7, as a filter on the existing LTI BUY signals** (10 positions, next-open fills, 0.10% per side, buys only while
the stock is a member). Four variants were written down in advance; one passed in both periods:

| Variant (pre-registered) | 2011-21 CAGR / max DD / Sharpe | 2022-26 | Result |
|---|---|---|---|
| Current rules (price rules) | 12.7% / −20.6% / 0.90 | 0.9% / −31.7% / 0.14 | baseline |
| R1: when BUYs compete, take the best composite | 12.3% / −21.1% / 0.86 | 2.6% / −32.2% / 0.24 | failed in 2011-21 |
| **R2: BUY / BUY ½ / ADD only if the composite is in the top half** | **14.4% / −20.1% / 0.97** | **5.1% / −19.0% / 0.40** | **passed both** |
| R3: SELL in the TOP zone, or LATE with a bottom-half composite | 11.1% / −23.9% / 0.82 | −0.2% / −29.9% / 0.06 | failed both: selling early lost again |
| R4: extra BUY in BOTTOM / EARLY with a top-fifth composite | 13.7% / −23.7% / 0.91 | 2.5% / −25.3% / 0.22 | failed in 2011-21 |
| SPY | 14.9% / −33.7% / 0.91 | 10.9% / −24.5% / 0.68 | |

Checks after the pass (labelled post-hoc, not used to decide):
- **With the indicator's own quality gate on** (the real default): 12.5% → **15.8%** a year in 2011-21 and 4.8% →
  **6.5%** in 2022-26, max drawdown 1-2 pts smaller. Better in 100% / 80% of the 15 random-pick runs on CAGR. It held
  in both halves of 2011-21. R2 is not just repeating the quality gate.
- **One leg at a time**: only the full composite helped in both periods. Quality alone had a worse drawdown in
  2022-26; trend alone was worse in 2011-21. The composite was kept exactly as pre-registered.

**In the app** (`app/`): new setting **"Buy only when the research score is in the top half"**, on by default.
- When it blocks a trigger, the chart shows a grey **"score: no buy"** marker. The setup stays armed, and a buy can
  come later when the monthly score improves.
- New table rows: **Research score (S&P 500)** (0-100 with its four legs), **Cycle zone (info)** and **Loss risk (info)**.
- Stocks without a score (ETFs, no SEC filings, or a score older than 45 days) are not filtered. Stocks outside the
  S&P 500 get a live score as information (round 32 below).
- The scores live in `app/data/r31_composite.json`. Refresh it monthly with `bash tools/sp500/run_all.sh <work_dir>`
  (needs sec.gov access). After 45 days without a refresh the filter switches itself off and the row says so.

**Not in the Pine script.** TradingView cannot rank a stock against 500 others. In TradingView, check the app's score
(or the monthly scan list) before acting on a BUY.

### Round 32 (Dec 2026): a score for ANY stock, and a "Score" button

**What was built.** The app now calculates the same research score for any US stock with SEC filings, not only
S&P 500 members. The stock's own signals (buybacks, quality, accruals, Altman Z, valuation vs its own history,
1-month reversal, drawdown, OBV, insider buying / selling) are each ranked against the S&P 500 members of the same
month, with the frozen round 31 weights. Code: `tools/sp500/score_any.py` (reference) and `app/lib/engine/score32.js`.
- Check against the round 31 panel on 60 members: correlation 0.989, same half 97.8% of months, zone 99.6%
  (`results/score_any_check.log`). The app's JavaScript matches the Python within 0.1-0.4 pts (99-100% same half).
- Data per stock: Yahoo prices, SEC 10-K / 10-Q facts, the SEC filing list and every Form 4 of the last 400 days.
  Month-ends older than about 7 months have no insider leg (the score uses the other three legs there).

**T8: does the filter help outside the S&P 500?** Pre-registered before running (`PREREG.md`, round 32). 1,735
randomly drawn US tickers that were never in the S&P 500 (1,474 with enough history), same LTI rules, 10 positions,
next-open fills, 0.10% per side, buys only at $5+ and $5M+ daily dollar volume.

| Variant | 2011-21 CAGR / max DD / Sharpe | 2022-26 | Result |
|---|---|---|---|
| Price rules | 0.4% / −39.2% / 0.12 | 5.9% / −27.2% / 0.36 | baseline |
| **Price rules + score filter (decides)** | 4.5% / −40.7% / 0.33 | **0.1%** / −27.5% / 0.11 | **failed in 2022-26** |
| Quality gate on (the app's default), information only | 4.7% / −35.0% / 0.36 | 2.2% / −25.9% / 0.21 | baseline |
| Quality gate + score filter, information only | 6.9% / −31.5% / 0.48 | 5.9% / −22.6% / 0.39 | better in both periods |

- 27% of the BUY signals on these stocks had no score (no 10-K / 10-Q data or too little history).
- The score did not rank 12-month returns among non-members: IC −0.03 (2011-21) and −0.02 (2022-26), neither
  significant. (The mean top-half minus bottom-half gap is dominated by a few small stocks that rose 10× or more,
  so it is not meaningful.)
- **Decision (as pre-registered): the test that decides failed.** For stocks outside the S&P 500 the score is
  shown as **information only** and blocks nothing. The setting "…also for stocks outside the S&P 500" is off by
  default. The quality-gate version passed both periods, but it was written down as information only, so it cannot
  change the default. It is a reason the user may choose to turn the setting on, not evidence that it works.

**In the app:**
- Search any stock: if there is no recent live score, it is calculated in the background (about 5-60 seconds,
  mostly the insider filings; later runs are faster because filings are cached). The chart reloads when it is done.
- **★ Score** button (toolbar): recalculates now with fresh prices, filings and insider trades, for any stock.
- The row is **Research score (S&P 500)** for members (monthly file, decides the filter) or **Research score (live)**
  for other stocks. Both show **today** (the live value) next to the month-end value. Watchlist scans use the last
  calculated score and do not start new calculations.

### Round 33 (Dec 2026): no assumed values for missing data

The research score and its member distributions were rebuilt with the "no assumed values" rule (missing debt, capex or
interest expense are no longer counted as 0; Piotroski needs all its inputs; extra SEC tags for lenders' revenue,
capex and debt). Frozen weights unchanged. The R2 filter still passes on members: 2011-21 14.3% vs BASE 12.7%
(Sharpe 0.98 vs 0.90), 2022-26 4.5% vs 0.9% (max DD −20.2% vs −31.7%); before the fix it was 14.4% and 5.1%.
Details: `docs/RESEARCH.md` round 33, `tools/sp500/PREREG.md`.

## 8. What this means for a long-term investment firm

1. **The index is the hurdle, and it is hard to clear.** No signal set in this study, or in the 30 rounds before it,
   beat SPY reliably after costs. Every serious study of published anomalies finds the same: returns shrink after
   publication (McLean & Pontiff 2016) and most fail to replicate in large stocks (Fama & French 2008).
2. **What the data supports is risk control, not prediction.** The LTI exits, the Wyckoff Markdown / death-cross
   avoidance, the loss-risk score and the R2 filter all cut losses more reliably than they add return.
3. **Buybacks were the one fundamental that kept working.** A company that steadily reduces its share count is
   returning cash at prices it considers fair. This fits the Berkshire approach and held in all three periods.
4. **Insider buying and 13F copying are not edges in large caps today.** Treat them as context for research, not as
   signals.
5. A practical structure: a core in the index; a satellite of individual stocks picked with the LTI signals, the R2
   filter and size set by loss risk; and an honest yearly comparison of the satellite with the index. If the
   satellite trails for 3 years, the evidence says to shrink it.

## 9. Limits (read before using real money)

- **Missing dead companies.** Yahoo has no prices for most delisted tickers: only 59% of the 2006 members and 84% of
  the 2017 members are covered. Bankruptcies and takeovers are mostly missing. This inflates every return figure and
  flatters "buy the beaten-down stock" rules most.
- **Fundamentals start about 2010 and 13F in 2013**, so the "20 years" applies to prices and insiders only.
- **One test period of 5 years** (2022-26). R2 passed it, but one period is one draw. Paper-trade it.
- **Reused periods.** Earlier rounds of this repo already looked at momentum, value, quality and Wyckoff on
  2012-2026 with other stock lists. Insiders, 13F, valuation against own history and the zones were new.
- **50 signals tested.** About 2-3 reach t ≥ 2 by luck. Only buybacks held in all three periods.
- **Not tested** (no free data): analyst estimate revisions, short interest, options, earnings-call text. They remain
  unverified, not rejected.
- The research score updates **monthly**; an earnings surprise between updates is not in it.
- A bug in the first portfolio run printed one blended 2011-2026 number before TEST; it is disclosed in `PREREG.md`.
  No TEST table was seen before the freeze.

## Sources (claims tested, not trusted)

- McLean & Pontiff, "Does Academic Research Destroy Stock Return Predictability?", Journal of Finance 2016 ([summary](https://rpc.cfainstitute.org/research/cfa-digest/2016/06/does-academic-research-destroy-stock-return-predictability-digest-summary), [RePEc](https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32))
- Cohen, Malloy & Pomorski, "Decoding Inside Information", Journal of Finance 2012 ([NBER](https://www.nber.org/papers/w16454))
- Chen, Hong & Stein, "Breadth of Ownership and Stock Returns", JFE 2002 ([NBER](https://www.nber.org/papers/w8151))
- Cohen, Polk & Silli, "Best Ideas" ([LSE](https://personal.lse.ac.uk/polk/research/BestIdeas.pdf))
- Sullivan, Timmermann & White, "Data-Snooping, Technical Trading Rule Performance, and the Bootstrap", Journal of Finance 1999 ([LSE](https://researchonline.lse.ac.uk/id/eprint/119144))
- Fama & French, "Dissecting Anomalies", Journal of Finance 2008 ([PDF](https://www.johnhcochrane.com/s/fama_french_dissecting_anomalies_JF.pdf))
- Novy-Marx, "The Other Side of Value: The Gross Profitability Premium", JFE 2013
- Also tested from the books: Graham (value), Greenblatt (magic formula), Piotroski (F-score), O'Neil (CAN SLIM),
  Wyckoff (phases, spring, sign of strength, climax), Jegadeesh-Titman (momentum), De Bondt-Thaler (reversal),
  Sloan (accruals), Altman (Z-score), Baker-Haugen (low volatility).
- Index membership: fja05680/sp500 on GitHub (from Clenow, "Trading Evolved"). Filings: SEC EDGAR data sets (public domain).
