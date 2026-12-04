# Round 31 plan: which buy / sell signals survive on the S&P 500, 2006-2026

Written and committed **before** any test in this round was run (2 Dec 2026). Anything decided after seeing
results is added at the bottom as a dated amendment and cannot decide adoption.

## Question

The user wants one calculation that says where a stock is in its cycle (bottom, middle, near the peak, or a long
way to go) and when to buy and sell, using fundamentals, insider buying, institutional holdings, Wyckoff and
the popular indicators. Book claims are not trusted until they hold on our own data. Weak ideas get less
weight; ideas that point the wrong way get none.

## Data

| Item | Source | Point in time? |
|---|---|---|
| Index members | S&P 500 membership by date (fja05680/sp500, from Clenow's "Trading Evolved" list + Wikipedia changes) | Yes: a stock counts only in months it was a member |
| Prices | Yahoo daily from 1999, dividends and splits | Total-return closes. **Delisted tickers are mostly missing** (see Limits) |
| Fundamentals | SEC XBRL company facts, 10-K and 10-Q | Usable from the day after the filing date. Starts about 2009-2011 |
| Insider trades | SEC Insider Transactions Data Sets (Form 4), 2006 Q1 to 2026 Q3 | Usable from the day after the filing date |
| Institutions | SEC Form 13F Data Sets, 2013 Q2 onward; CUSIP to ticker from SEC fails-to-deliver files | Usable from the day after each filing date |
| Old ticker to today's ticker | Issuer CIK in the Form 4 data, matched to the SEC ticker list | |

Not available free and therefore **not tested**: analyst estimate revisions, short interest, options data,
earnings-call text. They stay "unverified" in the document.

## Sample and splits

- One observation per stock per month-end, only for S&P 500 members of that month.
- Signals use data known at that close. Forward returns start at the next day's close-to-close (signal on the
  month-end close, position from the next close), total return.
- **DEV** Jan 2006 - Dec 2017. **VAL** Jan 2018 - Dec 2021. **TEST** Jan 2022 - latest. Fundamentals start when
  XBRL data exist (about 2010); 13F starts Aug 2013.
- TEST is opened once, after the composite and its weights are frozen.
- Disclosure: earlier rounds of this repo already looked at 2012-2026 for momentum, value, quality, Wyckoff and
  breakouts on other stock lists. For those families TEST is not untouched. Insider, 13F, valuation-vs-own-history
  and the cycle-position zones have never been looked at.

## Candidate signals (direction stated in advance: + means "higher is better for future return")

**Price / cycle position**
1. `mom12_1` 12-1 month return (+). 2. `mom6_1` (+). 3. `rev1m` last month's return (−). 4. `hi52` close / 52-week high (+).
5. `lo52` close / 52-week low (−: far above the low is "late"). 6. `dd3y` close / 3-year high (book claim "buy the dip": −).
7. `rng3y` position in the 3-year range, 0 to 1 (+, as momentum; the "buy low" books say −; sign fixed as +).
8. `ext200` close / SMA 200 (+ up to a point; tested for shape). 9. `slope200` 6-month change of SMA 200 (+).
10. `ltrev` return from month −60 to −13 (−, De Bondt-Thaler). 11. `vol252` daily volatility (−). 12. `beta` (−).
13. `maxret` highest daily return of the last month (−).

**Wyckoff / volume / popular indicators**
14. `wy` repo Wyckoff phase: Markup / Accumulation good, Distribution / Markdown bad (+ for 2 > 1 > 3 > 4).
15. `udvol` 50-day up-volume / down-volume (+). 16. `cmf` Chaikin money flow 63 days (+). 17. `obvdiv` 6-month OBV trend minus price trend (+).
18. `voldry` 20-day volume / 250-day volume (−: quiet is good). 19. `rsi14` (tested both ways; pre-set sign +, trend). 20. `macdh` MACD histogram / price (+).
21. `gcross` SMA 50 > SMA 200 (+). 22. `bbpct` Bollinger %B 20 days (−, reversion). 23. `adx` ADX 14 with +DI > −DI (+).
Events (forward return after the event vs all members the same day): Wyckoff spring (new 40-bar low that closes back
inside the range on 1.5x volume), sign of strength (close above the 40-bar high on 1.5x volume), golden cross, death
cross, RSI(14) crossing up through 30, MACD bullish cross below zero, new 52-week high, selling climax (the repo's SC?).

**Fundamentals (trailing 12 months, sector-neutral rank where noted)**
24. `ey` earnings yield (+). 25. `fcfy` free-cash-flow yield (+). 26. `ebitev` EBIT / enterprise value (+). 27. `bp` book / price (+).
28. `sp` sales / price (+). 29. `valz` today's price-to-sales against the stock's own 5-year history (−: cheap vs itself is good).
30. `gpa` gross profit / assets (+). 31. `roic` EBIT / (debt + equity) (+). 32. `opm_chg` operating margin, change y/y (+).
33. `accr` (net income − operating cash flow) / assets (−). 34. `fscore` Piotroski 0-9 (+). 35. `agr` asset growth (−).
36. `nsi` share count growth y/y (−). 37. `lev` debt / assets (−). 38. `altz` Altman Z (+). 39. `revg` revenue growth y/y (+).
40. `epsacc` change in y/y earnings growth, latest quarter (+). 41. `magic` Greenblatt rank (ebitev + roic) (+). 42. `lti_q` the repo's own quality score (+).

**Insiders (Form 4, open-market purchases "P" and sales "S", no option exercises)**
43. `ins_nb6` number of different insiders who bought in the last 6 months (+). 44. `ins_npr6` (buyers − sellers) / (buyers + sellers), 6 months (+).
45. `ins_bval` $ bought in 6 months / market value (+). 46. `ins_sval` $ sold outside 10b5-1 plans in 6 months / market value (−).
47. `ins_ns3` number of different non-plan sellers in 3 months (−).
Events: any purchase; cluster (>= 3 buyers in 30 days); CEO / CFO purchase; purchase >= $1M; purchase after the stock fell
>= 20% from its 52-week high; "opportunistic" buyer (Cohen-Malloy-Pomorski: not a same-calendar-month trader in each of
the previous 3 years); buyer with a good record (>= 3 earlier purchases, >= 60% beat the index over 6 months, known at
the time); cluster sale (>= 5 non-plan sellers in 30 days); large sale (>= 25% of the insider's holding).
**Insider success rate** is reported for every type: share of purchases that beat the equal-weight index over 3, 6
and 12 months, and whether an insider's past record repeats.

**Institutions (13F)**
48. `inst_dn` change in the number of 13F holders, quarter on quarter (+). 49. `inst_dsh` change in total 13F shares / shares outstanding (+).
50. `inst_own` 13F shares / shares outstanding (level; no direction claimed, reported only).

## Tests

**T1. One signal at a time.** Each month, rank members by the signal. Report by DEV / VAL (and TEST only after the freeze):
- Rank correlation (IC) with the next 1-month and 12-month return; t-statistic (12-month uses Newey-West, 12 lags).
- Best fifth minus all members, and best minus worst fifth, annualised.
- **Loss risk**: share of best-fifth stocks that lose more than 20% in the next 12 months, against all members.

**T2. Events.** Average return in excess of all members over 1, 3, 6, 12 months; share that beat; t-statistic with
events grouped by month.

**T3. Verdict per signal (decided on DEV and VAL only):**

| Verdict | Rule | Weight |
|---|---|---|
| **Works** | DEV: IC t >= 2 at 1 or 12 months in the pre-stated direction and best fifth beats all members. VAL: same sign and best fifth beats all members | 1 |
| **Weak** | Same sign in DEV and VAL, but DEV t < 2 | 0.5 |
| **Noise / wrong** | Sign flips between DEV and VAL, or the pre-stated direction is wrong in DEV | 0 |

About 50 signals are tested, so two or three will reach t >= 2 by luck. VAL and then TEST are the guard.

**T4. Composite.** Average of the z-scored signals with the weights above, split into four legs: Value, Quality,
Trend / position, Smart money (insiders + institutions). No weight is tuned beyond the three levels.

**T5. Cycle zones.** Every stock-month gets one label from fixed rules written here:

| Zone | Rule (price leg) | Fundamental leg |
|---|---|---|
| **BOTTOM / base** | close < SMA 200, close <= 75% of the 3-year high, and no new 6-month low in the last 3 months | split by composite: top half = "buyable base", bottom half = "value trap risk" |
| **EARLY advance** | close > SMA 200, SMA 200 rising, and <= 12 months since the close last crossed above the SMA 200 from a >= 25% drawdown | same split |
| **MIDDLE** | close > SMA 200, SMA 200 rising, not EARLY, close <= 125% of SMA 200 | same split |
| **LATE / extended** | close > 125% of SMA 200, or `valz` in its top fifth with close within 5% of the 52-week high | same split |
| **TOP / breaking** | close < SMA 50, close > SMA 200, within 15% of the 52-week high, 50-day down-volume > 1.3x up-volume | |
| **DECLINE** | close < SMA 200 and a new 6-month low within the last 3 months | |

For each zone: average and median 12-month return against all members, share losing > 20%, average further
upside (highest close in the next 24 months) and downside (lowest close in the next 12 months). The zones are
useful only if these differ in DEV **and** VAL **and** TEST in the same order.

**T6. Portfolio, monthly.** Hold the 30 members with the highest composite, equal weight; a holding is replaced only
when it falls out of the top 40% (buffer). 0.10% cost per side. Benchmarks: all covered members equal weight (same
survivor bias, so the fair comparison), SPY, RSP.
Pass: CAGR above the equal-weight benchmark **and** Sharpe >= benchmark **and** max drawdown no more than 3 pts
worse, in DEV+VAL and again in TEST.

**T7. With the current LTI signals** (`tools/audit/eng.py`, 10-position model, next-open fills, 0.10% per side):
- R1: when more BUYs than free places, take the highest composite (now: random).
- R2: BUY only if the composite is in the top 50% of members.
- R3: SELL when the zone is TOP / breaking or LATE with composite in the bottom half ("sell zone").
- R4: extra BUY in BOTTOM / EARLY when the composite is in the top fifth ("buy zone").
Pass (as rounds 10-30): versus the current rules, Sharpe >= baseline, CAGR >= baseline − 0.5 pt, max drawdown no
more than 3 pts worse, in DEV+VAL and in TEST. **Only a pass here leads to a change in the app.**

## Limits known before starting

1. **Missing dead stocks.** Yahoo has no prices for most delisted tickers. Coverage of members by year will be
   reported. Levels of return are overstated; signals that favour cheap, beaten-down or indebted stocks (value,
   bottom zones) are overstated most, because the ones that went to zero are missing.
2. Fundamentals cover about 16 years, 13F about 13 years, not 20.
3. SEC data has gaps and tag changes; a signal is ranked only among stocks that have it.
4. Monthly data cannot judge intraday or few-day trading rules. Those were rounds 28-30.

## Clarifications written before the first run (2 Dec 2026, no result seen yet)

- **Price coverage** (known before any test): 59% of the 2006 members have prices, 70% in 2011, 84% in 2017, 93% in 2022,
  98% in 2026 (`coverage.csv`). 344 of 1,012 membership spells have no prices. This is larger than hoped and limits
  every conclusion about 2006-2012.
- 1 month = 21 trading days, 12 months = 252. A signal month is used only if its forward window ends inside its split.
- Sector-neutral (value minus the month's sector median, sectors from SIC codes): `ey`, `fcfy`, `ebitev`, `bp`, `sp`, `gpa`, `lev`.
  Banks, insurers and REITs get no `ebitev`, `gpa`, `roic`, `accr`, `lev`, `altz`, `opm_chg`, `fcfy`.
- `lti_q` = the indicator's 12 business points on trailing-12-month SEC data (the indicator itself uses annual data).
- Insider $ amounts are divided by market value; before XBRL share counts exist the first reported share count is used.
- Signals with many equal values (most stocks have 0 insider buyers): "best fifth" = stocks strictly above the 80th percentile.
- Zones, when two rules apply: DECLINE, BOTTOM, TOP, LATE, EARLY, MIDDLE in that order; everything else is OTHER.
  "New 6-month low" = lowest close of 126 bars; "rising SMA 200" = above its value 20 bars ago; EARLY's drawdown is
  measured against the 3-year high in the 126 bars before the cross.
- Insiders = officers and directors only (pure 10% holders are funds, not insiders). 10b5-1 plan = the word in a
  footnote, or the checkbox from 2023.
- 13F: original 13F-HR filings made within 50 days of the quarter end; usable 50 days after the quarter end.

## Amendments after DEV and VAL, before TEST (2 Dec 2026)

**Frozen from DEV + VAL** (`verdicts.csv`): 1 signal "Works" (`nsi`, share count shrinking), 12 "Weak" (`rev1m`, `dd3y`,
`obvdiv`, `valz`, `gpa`, `roic`, `accr`, `altz`, `lti_q`, `ins_npr6`, `ins_bval`, `ins_ns3`), 37 "Noise". The verdict
uses the horizon (1 or 12 months) with the higher DEV t-statistic; for the two yes/no signals (`wy`, `gcross`) the IC
alone decides, because a "best fifth" does not exist. Composite legs: Value = `valz`; Quality = `nsi` (1), `gpa`, `roic`,
`accr`, `altz`, `lti_q` (0.5); Trend / position = `rev1m`, `dd3y`, `obvdiv`; Smart money = `ins_npr6`, `ins_bval`, `ins_ns3`.
Composite needs the Quality leg, so T6 starts in 2011.

**A1 (post-hoc, labelled): loss-risk score.** In DEV and VAL no signal predicted return reliably, but five ranked the
risk of a big loss the same way in both: low `vol252`, low `beta`, low `maxret`, high `hi52`, high `rng3y` (best fifth had
>= 2 pts fewer stocks losing > 20% in both splits). Loss-risk score = average percentile rank of the five.
Prediction for TEST: the safest fifth has at least 2 pts fewer > 20% losers than the riskiest fifth has more, i.e.
loss rate safest < all members < riskiest, and the safest fifth earns **less** than all members (as in DEV and VAL).

**A2 (post-hoc, labelled).** T6 is also run without the riskiest fifth, and for the safest 30. These cannot decide adoption.

**Disclosure.** A bug in the first T6 run let the last holding period run to Dec 2026, so one blended 2011-2026
figure per portfolio was printed (composite 14.1% a year, max drawdown −53.7%; equal weight 13.1%, −40.0%). No
TEST-only figure, no TEST signal table and no TEST zone table was seen before this amendment. The bug is fixed.

## After TEST (2 Dec 2026)

- TEST was opened once, with the weights frozen above. T1/T2/T5/T6 results: `results/t1_test.log`, `t2_test.log`, `t5_test.log`.
- A1 prediction (loss-risk order and lower return for the safest fifth) **held** in TEST.
- T6 composite portfolio **failed** in TEST (6.6% vs 9.8% equal weight).
- T7 (run once for both periods, `results/t7.log`): **R2 passed** in 2011-21 and 2022-26; R1, R3, R4 failed.
- **A3 (post-hoc, labelled; cannot change the decision):** R2 re-run with the indicator's SEC quality gate on, per-seed
  win rates and two sub-periods (`t7b.py`), and one leg at a time (`t7c.py`). R2 stayed better with the gate on; single
  legs were not consistent, so the composite stays as pre-registered.
- Engine options added for T7 (off by default, no change to existing results): `xsell`, `xfree` in `tools/audit/eng.py`.

## Round 32 plan: the research score for any stock (written 2 Dec 2026, before any result)

**Question.** Does the R2 filter (BUY / BUY ½ / ADD only when the research score is in the top half) also help on
stocks that are **not** S&P 500 members, when their score is computed the same way and ranked against S&P 500 members?

**Score for any stock (`score_any.py`, the reference for the app's live calculation).** The same signals, frozen
weights and legs as round 31. Each signal of the stock at a month-end is turned into a percentile against the
S&P 500 members of that month-end (direction as in `verdicts.csv`); legs and the composite are built as in `comp.py`;
the composite is then ranked against the members' composites of that month. `gpa` uses the members' sector median of
the month; `obvdiv` uses the members' ranks of `_obvtr` and `_prtr`. Insider and price inputs as in `ins.py` / `sig_px.py`.
Implementation check (not a result): for members, `score_any` must reproduce `panel2.comp_pct` with correlation ≥ 0.97;
if not, the code is fixed before T8 runs.

**Universe.** `tools/audit/u5_candidates.txt` (random draw, seed 20261201, from the SEC ticker list), minus every company
(CIK) that was ever an S&P 500 member in `members.csv`, minus tickers without a CIK: 1,735 tickers. (The committed
`u5_tickers.txt` turned out to hold numbers, not tickers, so the full candidate list is used.) Prices from Yahoo,
fundamentals from SEC companyfacts, insiders from the same Form 4 data sets. Known bias: today's tickers only
(no delisted companies).

**T8.** As T7: current LTI price rules (`tools/audit/eng.py`), 10 positions, next-open fills, 0.10% per side, random
pick when BUYs compete (median of 15 seeds). A BUY is allowed only when the close is ≥ $5 and the 50-day average dollar
volume is ≥ $5M. BASE vs R2 (block when the score is < 0.5; no score = allowed). Periods 2011-02 to 2021-12 and
2022-01 to today. **Pass:** Sharpe ≥ BASE, CAGR ≥ BASE − 0.5 pt, max DD no more than 3 pts worse, in both periods.
Secondary, information only: the same with the SEC quality gate on; share of BUYs with no score; 12-month IC of the score.

**Decision.** Pass → the app's filter blocks buys on any US stock with a score. Fail → for non-members the score is
shown as information only and blocks nothing; members keep the round 31 rule.

### After T8 (2 Dec 2026)
- Implementation check passed before T8 ran: correlation 0.989 with `panel2.comp_pct` (`results/score_any_check.log`).
- T8 run once (`results/t8.log`): BR2 vs B **failed** in 2022-26 (CAGR 5.9% → 0.1%, Sharpe 0.36 → 0.11); passed in
  2011-21. Decision as written: non-members get the score as information only.
- Secondary (information only): QR2 vs Q passed both periods; 27% of BUYs had no score; IC −0.03 / −0.02.
- Disclosure: the quality-gate variant used `qscore.py` without split files for these stocks (share-count points can
  be off after splits); it only affects the information-only rows.

## Round 33 plan: no assumed values for missing data (written 2 Dec 2026, before any result)

**Why.** User requirement: a value that decides BUY / SELL must never be assumed when it is missing; look in other
sources first, otherwise leave the check out. An audit of the code found these assumptions (app, `tools/backtest/qscore.py`
and `tools/sp500/fund.py` alike):
1. total debt missing → 0 (so D/E = 0 counts as "safe"; e.g. RKT, a mortgage lender, showed D/E 0);
2. capex missing → 0 (free cash flow = cash from operations);
3. Piotroski F: a test whose inputs are missing counted as failed (long-term debt missing → 0 in the leverage test);
4. research score: EBIT = pre-tax income + interest expense with missing interest → 0;
5. app: no SPY data → market regime assumed ON;
6. lenders' revenue tag (`RevenuesNetOfInterestExpense`) and some debt / capex tags were not read at all.

**New rule (STRICT).** SEC filing with every standard tag for the item → value derived from the same filing by an
accounting identity (gross profit = revenue − cost, liabilities = assets − equity, EPS = net income / diluted shares) →
(app only) Yahoo annual statements for the same fiscal year → otherwise n/a, and the check leaves the score's
denominator. Debt = SEC total-debt tag, else the sum of the debt items the filing reports, else n/a. Piotroski F needs
all nine tests' inputs, else n/a. EBIT from pre-tax income only when interest expense is reported. No market data
(SPY and the ^GSPC index) → regime unknown → no new buys. Yahoo is not used in the backtests: it has about four years
and no filing dates (not point-in-time), so the backtests test the SEC part of the rule.

**Data.** SEC companyfacts re-downloaded (Dec 2026) for every S&P 500 member CIK and the round 32 U5 CIKs with the
extended tag list (`fetch_facts.py`). LEGACY and STRICT both run on this same new download, so the comparison isolates
the rule.

**T9a (LTI quality gate).** `t9.py`: current LTI rules with the SEC quality gate, 10 positions, next-open fills,
0.10% per side, median of 15 seeds, (i) S&P 500 members while members (as T7b), (ii) U5 non-members with the T8
liquidity rule. Q_LEGACY vs Q_STRICT, 2011-02..2021-12 and 2022-01..today.

**T9b (research score).** `fund.py` STRICT → `panel.py` → `comp.py` with the FROZEN weights / directions of
`verdicts.csv` → T7's BASE vs R2 on members, same two periods.

**Pass rule (as before):** Sharpe ≥ base, CAGR ≥ base − 0.5 pt, max DD no more than 3 pts worse, in both periods.

**Decision (fixed now).**
- STRICT is adopted in the app and the replicas whatever T9a shows: it is a data-correctness requirement, not a
  tuning choice. T9a is reported; if Q_STRICT fails the rule against Q_LEGACY, the 65% threshold is NOT re-tuned in
  this round (that would be fitting) and the user is told.
- T9b: R2 stays ON by default for S&P 500 members only if R2 (STRICT score) passes against BASE in both periods.
  Otherwise R2 is switched OFF by default (information only) and the user decides.
- The app's live score (`score32.js`) and the member distribution file are rebuilt from the STRICT `fund.py`.

### After T9 (2 Dec 2026)
- Data: 2,617 CIKs re-downloaded with the extended tag list (`facts3/`); 404s only for old filers without XBRL.
- **T9b (research score, `results/t7_strict.log`): R2 still passes** with the STRICT score. 2011-21: BASE 12.7% /
  −20.6% / 0.90, R2 14.3% / −19.7% / 0.98 (legacy R2 14.4% / −20.1% / 0.97). 2022-26: BASE 0.9% / −31.7% / 0.14,
  R2 4.5% / −20.2% / 0.38 (legacy 5.1% / −19.0% / 0.40). Decision as written: R2 stays on for members; the app file
  and the member distributions are rebuilt from the STRICT data (JS / Python parity 97-100% same half, 12 members).
- **T9a (quality gate, `results/t9.log`):**
  - S&P 500 members: 2011-21 legacy 13.0% / −19.4% / 0.94 vs STRICT 13.0% / −19.9% / 0.94 (pass);
    2022-26 legacy 6.1% / −18.8% / 0.45 vs STRICT 7.0% / −22.6% / 0.47: **fails the drawdown part** (3.8 pts deeper,
    limit 3), better CAGR and Sharpe.
  - U5 non-members: 2011-21 4.7% / −35.0% / 0.36 → 6.1% / −26.4% / 0.43; 2022-26 2.2% / −25.9% / 0.21 →
    3.5% / −26.3% / 0.28 (pass both). Legacy U5 reproduces T8's Q row exactly (implementation check).
  - STRICT lets more stocks through the gate: buy events members 5,855 → 6,283, U5 6,429 → 7,074 (a check that can't
    be computed now leaves the score instead of counting as failed).
  - Decision as written: STRICT is adopted (data correctness); the 65% threshold is not re-tuned; the members' 2022-26
    drawdown result is reported to the user.
- App check on 83 stocks (information): 42 had at least one historical BUY / SELL date change; mostly banks,
  insurers, asset managers and lenders, whose missing debt used to count as zero.

## Round 34 plan (3 Dec 2026, written BEFORE any run): insider selling = scheduled sales excluded, last 30 days only
Request (user, after MDT): do not count scheduled (10b5-1) insider sales, and count only sales filed in the last 30 days.
Scope (user): the S&P 500 is the research data only; the resulting rule applies to every stock the app scores.
- Today: `ins_ns3` already excludes plan sales (3-month count of distinct sellers); `ins_npr6` (buyers vs sellers, 6 months)
  still counts plan sales; `sval` excludes them (6 months).
- Variants (everything else frozen, weights unchanged): **N30** = `ins_ns3` becomes distinct non-plan sellers filed in the last
  30 days; **R30** = `ins_npr6` uses non-plan sellers only (windows unchanged); **N30R30** = both, plus the sellers in the
  `npr` ratio limited to 30 days (buyers stay 6 months). Control = current definitions.
- Data limit: before 2023 the plan flag comes from footnote text only and can miss plan sales; report the share of flagged
  sales by year. A 30-day window has far fewer events, so also report how many stock-months have any seller.
- Member distributions (quantiles) are rebuilt with the new definitions, then the same R2 test as T7 (DEV 2011-21 and TEST
  2022-26, 10 positions, next-open fills, 0.10% per side) plus the check on 1,474 non-members (T8 set).
- Adoption rule: pass on members in both periods (CAGR and Sharpe not below control, max drawdown no more than 3 pts worse)
  AND not worse than control on the non-member set. If nothing passes, the app keeps the current definitions and the user is told.
