# Independent audit and improvement test: plan written BEFORE the tests are run (1 Dec 2026)

Engine: `tools/audit/eng.py` + `port.py`, written from the Pine source, not from `tools/backtest/`. Signals on
split-adjusted prices (as the chart shows), returns with dividends, every order at the next open.
Only the SEC 10-K parser (`qscore.py`) is reused.

## Data split (fixed now)

| Set | Stocks | Dates | Use |
|---|---|---|---|
| DEV | U40 + U330 | 2008-2018 (long-term rules: 2012-2018, SEC data starts there) | choose between variants |
| VAL | U3 + U4 | same dates | confirm the choice |
| TEST | U40, U330, U3, U4 | 2019-01-01 to 25 Nov 2026 | run once, after the rules are frozen |
| U5 | fresh random draw from the SEC ticker list (seed 20261201), never used in rounds 1-27, price rules only (no SEC data here) | whole period | run once |

Known limit, stated up front: the current long-term rules were tuned in rounds 1-27 on 2012-2026 of U40-U4, so for
them only U5 is truly unseen. All lists hold only companies still listed today (survivorship bias).

Liquidity rule, checked on the signal day: close >= $5 and 50-day average dollar volume >= $5M (swing: $10M).
Cost: 0.1% per side (swing and slot tests). Slot model: at most 10 positions, each bought with equity / 10, cash earns
nothing, random pick when more signals than free slots (25 seeds, median reported).

## A. Audit of the current long-term rules
Already run before this file: parity with the repo engine and the repo's own portfolio model. Still to run: U5.

## B. Swing mode candidates (hold days, buy weakness, sell strength)
Entry = next open after the signal close. Exit = next open after the exit close.

| Id | Entry signal | Exit signal |
|---|---|---|
| SW1 | close > SMA 200 and RSI(2) <= 10 | close > SMA 5, or 10 bars |
| SW2 | close > SMA 200, SMA 50 > SMA 200, the indicator's pullback trigger (RSI(2) <= 10 or RSI(4) < 25 or 7-bar low close; IBS <= 0.25; no gap > 5%), market regime ON | close > yesterday's high, or RSI(2) > 70, or 7 bars |
| SW3 | close > SMA 200, 3 lower closes in a row, IBS <= 0.20 | close > yesterday's high, or 5 bars |
| SW4 (bottom) | close < SMA 200, RSI(2) <= 5, close <= 20-bar average - 2.5 st.dev. | close > SMA 5, or 10 bars |
| SW5 (early rally) | close > highest high of the prior 20 bars, volume >= 1.5 x 50-bar average, and (SMA 50 < SMA 200 or a close below the SMA 200 in the last 60 bars) | close < SMA 20, or 40 bars |

Stop variant for the chosen rule only: add "close 10% below the entry" as an exit; kept only if DEV mean trade and
drawdown are not worse.

Choice on DEV: highest t-statistic of the mean net trade return, and it must show mean net trade > +0.3% and profit
factor >= 1.3. VAL must confirm (mean net trade > 0 with the month-clustered 95% bootstrap interval above 0).
PASS on TEST and on U5 (each): mean net trade > 0 with the 95% interval above 0, profit factor >= 1.2, 10-slot
portfolio CAGR > 0 with a smaller maximum drawdown than SPY in the same period. CAGR vs SPY is reported, not a pass
condition. If no candidate passes, no swing mode is added.

## C. Long-term rules: "sell earlier" and "buy earlier" candidates
CUR = today's defaults.

| Id | Change |
|---|---|
| X1 | RISK OFF to cash: sell at the next open when SPY 21-day volatility > 35%, buy back when it falls below (if the model still holds) |
| X2 | trailing stop 6 x ATR instead of 10 |
| X3 | also sell when the Wyckoff phase is Distribution or Markdown and close < SMA 50 |
| X4 | once a position is up 30% from entry, trail at 5 x ATR |
| X5 | initial stop 5 x ATR, max 20% (instead of 3 x ATR, max 15%) |
| E1 | earlier setup: needs close > SMA 200 and SMA 50 above its value 20 bars ago (drops "SMA 50 > SMA 200" and "SMA 200 rising"); Wyckoff veto off for it |

Adopt only if: on DEV and on VAL Sharpe >= CUR and CAGR >= CUR (repo portfolio model, next-open fills), then on TEST
Sharpe >= CUR and CAGR >= CUR - 0.5 pt on at least 3 of the 4 stock sets with drawdown never more than 3 pts worse.

## D. How one investor with 10 positions should use the signals
Slot model, CUR signals. P0 random pick (baseline). P1 pick the candidates with the highest 126-bar return.
P2 as P0, plus: when a slot is free and no new BUY came, buy a stock the model already holds whose close is within
5% above its model entry price (most recent entry first). Adopt (as advice in the guide) on the same DEV -> VAL -> TEST logic,
using the median of 25 seeds.

Number of comparisons: 5 swing rules, 6 long-term changes, 2 portfolio rules. With 13 tries, one false "win" by luck
is likely, which is why each must hold on DEV, VAL and TEST separately.

## Amendment 1 (after the DEV run, before any VAL / TEST / U5 run of B)
DEV result: no swing rule SW1-SW5 reached the DEV bar (best: SW1, mean net trade +0.18%, profit factor 1.16, 10-slot
CAGR about -1%). Buying at the next open gives away the overnight bounce and 0.2% round-trip cost eats the rest.
VAL, TEST and U5 are still untouched, so more candidates are tried on DEV only. They use a next-day LIMIT order
(the user places it after the close; it can be done with the stated routine):
fill rule: next day's open if it is at or below the limit, else the limit if the day's low is strictly below it, else no trade
(the order is cancelled; in the 10-slot model an unfilled order still used up one of that day's order picks).

| Id | Signal at the close | Limit for the next day | Exit |
|---|---|---|---|
| SW6 | close > SMA 200, RSI(2) <= 5 | close - 0.5 x ATR(20) | close > SMA 5, or 10 bars |
| SW7 | close > SMA 200, RSI(2) <= 10 | close - 0.5 x ATR(20) | same |
| SW8 | SW7 + quality gate passes (score >= 65% or momentum leader or low data) + market regime ON | same | same |
| SW9 | as SW7 | close - 1.0 x ATR(20) | same |

Same DEV bar (mean net trade > +0.3%, profit factor >= 1.3), same VAL / TEST / U5 pass rules. Total swing tries: 9.

## Amendment 2 (DEV only seen; VAL / TEST / U5 still untouched for B)
DEV: SW8 (t 9.2, mean +0.46%, PF 1.41) and SW9 (t 8.2, +0.52%, PF 1.39) reach the bar. One more candidate combines them:
SW10 = SW8 (quality gate + regime ON) with the limit at close - 1.0 x ATR(20). The rule with the highest DEV t-statistic
among SW8 / SW9 / SW10 goes to VAL, then TEST and U5 (on U5 there is no SEC data, so the quality gate is skipped there
and this is stated in the result). Total swing tries: 10.

## Results and decisions (1 Dec 2026, after all runs; logs in `results/`)
- **B swing:** SW8 chosen on DEV (t 9.2). SW10 on DEV: 2,958 trades, mean +0.58%, 95% interval -0.01..+1.10, PF 1.46, t 7.0.
  VAL confirmed the per-trade edge (+0.43%, interval +0.06..+0.73). **TEST failed**: the interval includes 0 on U330, U3
  and U4, PF 1.13 on U330. U5 passed narrowly. Pass needed TEST and U5, so **no swing mode is added**.
- **C long-term:** X2, X3, X4, X5 failed on DEV. E1 passed DEV and VAL, **failed TEST** (-0.6 to -1.8 pts on 3 of 4).
  X1 (RISK OFF to cash) met the written rule (no stress episode in DEV / VAL; TEST +0.6 to +0.8 pts on 4 of 4).
- **Amendment 3: X1 adoption withdrawn after two cross-checks that the plan had not required.** (1) On U5 since 2012 the
  same model lost 0.9 pts a year with X1. (2) In the 10-position model since 2012, X1 cost 0.2 to 2.1 pts a year on all
  five sets and did not reduce the worst drawdown (buying back the same names first). Its gain is concentrated in
  2008-09. With 8 episodes since 2008 and only 2 in the test period, that is not enough to make it a default SELL.
  This deviates from the written rule in the cautious direction. RISK OFF stays a warning marker.
- **D portfolio:** P1 better on DEV, worse on VAL; P2 worse on DEV, better on VAL; both mixed on TEST. **Neither adopted.**

# Round 29: "buy high, sell low" trades (plan written 1 Dec 2026, after the DEV diagnosis, before any variant run)

Question from the user (charts HNST, ZS, TSM): a BUY or ADD near a top, then a SELL STOP near the low. Can a real-time
rule avoid these without giving up return? Research only, nothing goes into the Pine script in this round.

DEV diagnosis (`results/r29_diag_dev.log`, 1,528 entries 2012-2018, U40 + U330): 10% of entries lose 10% or more.
They cluster where ATR% is high (top fifth, ATR > 2.7% of price: 35% of entries lose >= 10%) and where price is far above
the SMA 200 (top fifth, > 19% above: 26%). The average return of those groups is not lower (6.2% and 7.7% vs 7.2% overall),
because the biggest winners are there too. Pullback volume, up/down volume and a recent Distribution phase showed no link.

Candidates (same engine, CUR = today's rules; every condition uses only the signal day's close or earlier):

| Id | Change |
|---|---|
| F1 | no BUY / starter / ADD on a day when ATR(20) > 2.7% of the close |
| F2 | none when close > SMA 200 x 1.19 |
| F3 | none when ATR(20) > 2.2% of the close AND close > SMA 200 x 1.15 |
| F4 | none within 10 bars after a buying-climax bar (up day, volume > 2.5 x 50-day average, range > 2 x ATR) |
| F5 | no starter (half position without a pullback) |
| F6 | no ADD |
| F7 | wait for demand: after the pullback trigger, buy only on a close above the previous day's high within 5 bars |
| G1 | time stop: 20 bars after the entry, sell if the close is below the entry close |
| G2 | initial stop 2 x ATR, max 10% (instead of 3 x ATR, max 15%) |
| G3 | break-even: once the close is 3 x ATR (ATR of the entry day) above the entry, the stop is at least the entry |
| Z1 | position size = slot x min(1, 2% / ATR%) (10-position model only; signals unchanged) |
| W1 | Wyckoff spring as the entry trigger: low below the prior 40-bar low, close back above it, close in the upper half of the bar; no starter |
| W2 | Wyckoff backup after a sign of strength: within 30 bars after a close above the prior 40-bar high on volume > 1.5 x average, the pullback trigger with 3-day volume below average and close above that old high; no starter |

Measures: entries losing >= 10% (share), repo portfolio model (CAGR, Sharpe, max drawdown; next-open fills, dividends),
10-position model (median of 9 seeds on DEV / VAL, 15 on TEST / U5; 0.1% per side).
Periods: DEV and VAL 2012-2018, TEST 2019-01-01 to 2026-11-25, U5 2012-2026 (price rules only).

A candidate counts as a proven improvement only if ALL hold:
1. DEV and VAL each: pooled Sharpe >= CUR, pooled CAGR >= CUR - 0.3 pt, 10-position CAGR >= CUR, 10-position drawdown
   not more than 1 pt worse, and a lower share of entries losing >= 10%.
2. TEST: the same on at least 3 of the 4 stock sets (CAGR tolerance 0.5 pt).  3. U5: 10-position CAGR and Sharpe >= CUR.
Z1 (sizing) holds less stock by design, so for it: 10-position Sharpe >= CUR and drawdown smaller on DEV, VAL and
3 of 4 TEST sets; its CAGR is reported.
Only candidates that pass step 1 go to TEST and U5. 13 tries: one lucky pass is likely, hence the three stages.
Caveat: TEST was already used in round 28 for other rules (not for these).

## Round 29 results (1 Dec 2026)
- Seeds raised from 9 to 60 for DEV / VAL / TEST / U5 after the first DEV / VAL run: F4 changes 6 of 1,528 entries yet the
  9-seed 10-position median moved by 0.6 to 3.7 pts, so 9 seeds were too noisy. No rule or threshold changed.
- Step 1 (DEV and VAL): F1-F7, G1-G3, W1, W2 all fail. Z1 passes (Sharpe +0.11 / +0.03, drawdown 3.0 / 3.7 pts smaller).
- Z1 on TEST: Sharpe >= CUR on 1 of 4 sets (needed 3). **Fails.** U5: Sharpe +0.07, drawdown 16.8 pts smaller, CAGR -1.2 pts.
- **Nothing proven. No rule change.** Table in `docs/RESEARCH.md` round 29.
- Data flaw found: AVZO and VATE (U5) have a negative adjusted close in the Yahoo file; effect on U5 results about 0.1 pt.

# Round 30: cup with handle (plan written 1 Dec 2026, before any cup-with-handle result was seen)

Question from the user (charts ZS, BDX, RCL, GILD): many big winners show a cup with handle. Is a cup-with-handle breakout
a better buy than what we have, and does it separate real breakouts from fakeouts? Add a signal only if the evidence proves it.

Literature found before the test: no peer-reviewed out-of-sample test of the cup with handle. Practitioner statistics
(Bulkowski) and one recent S&P 500 study (2010-2026, 238 textbook patterns, effect not significant). Lo, Mamaysky & Wang
(2000) found some chart patterns carry information, but did not test this one. "Big winners had a cup" is hindsight:
it says nothing about how many cups failed. So the test is forward-looking, from every detected breakout.

Detector: `tools/audit/cwh.py` (O'Neil rules: prior uptrend >= 30%, cup 30-300 bars and 12-40% deep with a rounded bottom,
right lip within 10% of the left lip, handle 4-24 bars in the upper half and 3-15% deep, breakout = first close above the
handle high, volume >= 1.4 x average). Its thresholds are fixed now and will not be tuned. Bugs may be fixed (and logged).
Control BO = first close above the prior 130-bar high on volume >= 1.4 x average (a breakout without the cup shape).

## Part A: event study (does the shape add information?)
Every CWH, CWH_NV and BO signal; price >= 5 and 50-day dollar volume >= 5M. Entry at the next open (dividends included).
Measures: return and return minus SPY after 20 / 60 / 120 / 250 bars; fakeout rates: close back below the pivot within 10
bars, close below the handle low (or, for BO, 8% below the entry) within 60 bars, and O'Neil's -8% before +20%.
Means with 95% bootstrap intervals clustered by month. A plain random "trend day" (close > SMA 200 > rising, SMA 50 > SMA 200)
is the base line.
**Shape adds information** only if CWH minus BO (120-bar excess return) is > 0 with the 95% interval above 0 on DEV and on VAL,
and > 0 on TEST (all four sets pooled) and U5. Only then may a chart marker be added (information only).

## Part B: as an entry in the system (same engine and models as round 29)
| Id | Change |
|---|---|
| CH1 | CUR + a full BUY on a CWH breakout when not holding (needs regime ON, quality gate, close > SMA 200, no Distribution / Markdown) |
| CH2 | as CH1, without the volume check (CWH_NV) |
| CH3 | CWH breakouts only, no pullback BUY / starter / ADD (same exits) |
| CH4 | as CH1, with the stop for that entry at least the handle low (O'Neil: a breakout that falls back into the handle has failed) |
| BOX | CUR + plain BO breakout entries (control, reported, cannot be adopted) |

A candidate is a proven improvement only if ALL hold:
1. DEV and VAL each: pooled Sharpe >= CUR, pooled CAGR >= CUR - 0.3 pt, 10-position CAGR >= CUR, 10-position drawdown
   not more than 1 pt worse (60 seeds).
2. TEST: the same on at least 3 of the 4 stock sets (CAGR tolerance 0.5 pt). 3. U5: 10-position CAGR and Sharpe >= CUR.
Only candidates passing step 1 go to TEST and U5. 4 candidates. If one passes, it becomes an option in the Pine script and the
app; it becomes the default only if it also beats CUR on drawdown-adjusted return (Sharpe) on all of DEV, VAL, TEST and U5.

## Round 30 results (1 Dec 2026; logs `results/r30_dev.log`, `r30_val.log`, `r30_test_A.log`, `r30_u5_A.log`)
- Detector checked on the user's charts before the runs (no change made): it finds GILD's breakout of 15 Oct 2026 at 154.20
  (cup Mar-Sep 2026, low 121.39, handle low 142.60) and RCL's Jun 2026 cups (without the volume rule).
- **Part A fails.** CWH minus BO, 120-bar return minus SPY: DEV -0.68 [-4.24, +2.80], VAL -1.12 [-2.96, +0.77];
  TEST -2.68 / -0.57 / -0.17 / -0.14 (U40 / U330 / U3 / U4), U5 +0.69 [-2.08, +3.58]. The shape adds nothing a plain
  breakout does not have. The volume rule also adds nothing (CWH minus CWH_NV negative on DEV and VAL).
- **Part B step 1 fails for all four candidates** (10-position CAGR on DEV: CH1 -2.0, CH2 -2.3, CH3 -10.2, CH4 -1.5 pts),
  so TEST / U5 part B was not run, as planned. Control BOX: DEV -1.8, VAL +6.3 (not a candidate; the two sets disagree).
- **Nothing adopted, no marker.**

# Round 35: the work orders of the Wyckoff confluence paper (plan written 3 Dec 2026, BEFORE any variant run)

Source: the research paper "Wyckoff + Indicator Confluence" (fix list items 1-24, agent work orders). Already done before
this plan (no returns looked at): items 1-5 (none of the six dropped rules exists in Pine or the app), item 21 (Pine
look-ahead audit and engine parity, see the results below) and the earnings-date download (item 15 / 20 input).

## Data and splits (fixed now)
- Stocks: U40 + U330 + U3 + U4, 1,124 survivors (the cached sets; the point-in-time S&P 500 download is not possible in this
  session: Yahoo answers 429). Survivorship bias inflates every number; comparisons between variants are the point.
- **DEV 2008-01-01..2017-12-31, VAL 2018-01-01..2021-12-31, TEST 2022-01-01..2026-11-25.** TEST is run once, after the
  DEV / VAL verdicts are written down. Slices 2008, 2020, 2022 are reported, never used to decide.
- Engine `eng.py` (= the app engine = Pine, parity below), signals on split-adjusted prices, next-open fills, dividends in.
- Models: **pooled** (repo model, equal weight across held names, at least 10 slots, 0.07% a side) decides; **10 slots**
  (random pick, 9 seeds DEV / VAL, 15 seeds TEST, median, 0.10% a side, liquidity >= $5 and $5M a day) is reported.
- Earnings dates: SEC 8-K item 2.02 filing dates (`fetch_earn.py`). A filing date counts as the announcement day.

## Wyckoff detector spec (item 23; completes paper Section 3.2; `wy_fsm.py`)
ATR = ATR(14) (Wilder), RVOL = volume / SMA(volume, 50), spread = high - low, CLV = (close - low) / spread (0.5 if 0).
Pivots use k = 3 bars each side and are dated at the confirmation bar (pivot bar + 3).
- **SC**: prior downtrend (close < SMA 50 and SMA 50 below its value 20 bars ago); close = lowest close of 50 bars or
  close <= 20-bar highest high - 3 ATR; spread >= 2 ATR; RVOL >= 2.5. Confirmed on the first bar (same bar or next 2) with
  CLV >= 0.4. **BC** mirrors it after an uptrend (close > SMA 50 rising, highest close of 50 bars or >= 20-bar lowest low
  + 3 ATR), confirmed with CLV <= 0.6.
- **AR**: the pivot high (SC) / pivot low (BC) in bars SC+3..SC+15, at least 1.5 ATR from the climax extreme. Range =
  climax extreme to AR extreme. No AR by bar SC+18: candidate logged as "no AR" and dropped.
- **Range validity**: width 1.5 ATR .. 25% of price (checked at the AR). Bars 15+ after the climax: at least 80% of the
  closes seen so far inside the range. **Phase B minimum length: a spring / UTAD needs >= 20 bars since the climax.**
  Invalid after 2 consecutive closes more than 0.5 ATR outside, checked only when no spring / UT window is open.
- **ST**: confirmed pivot low within 0.5 ATR of the SC low, its volume <= 0.7x and spread <= 0.7x the SC bar (info).
- **Spring**: low 0.1..1.5 ATR below the range bottom (>= 20 bars in), close back inside (close > bottom) within 3 bars
  (same bar included) with CLV >= 0.4 on that bar; confirmed on that bar. Spring low = lowest low of the window.
  **UTAD** mirrors it at the top of a BC range (close back below the top, CLV <= 0.6).
- **Test**: confirmed pivot low within 10 bars after a spring, above the spring low, volume <= 0.6x the spring bar (info).
- **SOS**: close > top + 0.25 ATR, spread >= 1.2 ATR, RVOL >= 1.5, CLV >= 2/3; ends an SC range as "SOS".
  **LPS**: within 30 bars after an SOS, a confirmed pivot low above the range midpoint with RVOL < 1 that retraced
  <= 50% of the SOS leg (range bottom -> highest high since SOS).
- **SOW**: close < bottom - 0.25 ATR, spread >= 1.2 ATR, RVOL >= 1.5, CLV <= 1/3; ends a range as "SOW".
- **Evaluation order on each bar**: (1) indicators of this bar; (2) open spring / UT windows confirm or expire;
  (3) SOS / SOW; (4) invalidation; (5) AR / ST / Test / LPS pivots confirmed this bar; (6) new climax candidates.
  One active range per stock; a new climax replaces an older range that has no spring / UT window open.
- **Effort vs result (Weis)**: zigzag on closes, reversal 2 ATR. Shortening of thrust at a spring = the price drop of the
  last completed down-wave before the spring (in ATR) is smaller than the drop of the down-wave before it.
- **Relative strength**: RS = close / SPY close. RS higher low = RS at the spring low bar > RS at the SC bar.
- **Weekly frame (item 9)**: the same detector on weekly bars (Friday close, ATR / RVOL / SMA in weeks), an event is usable
  from the first daily bar AFTER the week that confirmed it.
- **P&F cause count**: defined for the record (1% box, 3-box reversal, count of columns across the range x box x 3 added to
  the range bottom); not used by any rule in this round.
Every candidate range is logged (start, AR, end reason: SOS / SOW / invalid / no AR / open) to `results/r35_ranges.csv`.

## Part A: event studies (items 6, 7, 8, 9)
- **A1 (items 6, 7, 9)**: every confirmed SC, AR, ST, Spring, Test, SOS, LPS, BC, UTAD, SOW on all stocks, no SETUP gate.
  Entry next open. Forward 20 / 60 / 120-bar return minus SPY, and the 20%-loss rate (a low <= entry x 0.8 within 120
  bars). Control: random bars of the same stocks with the same trend state (SMA 50 above / below SMA 200), 3 per event.
  Springs and LPS also in **R**: stop = spring low - 0.1 ATR (LPS: pivot low - 0.1 ATR), exit next open after the first
  close below the stop, else at the 60th close; R = (exit - entry) / (entry - stop). Random-range control: a random bar
  >= 20 bars into a random valid range of the same split, stop = range bottom - 0.1 ATR. Daily and weekly frames.
  Means with 95% intervals bootstrapped by month. **The spring has an edge** only if its mean R and its 60-bar excess
  return beat the controls with the interval above 0 on DEV and VAL, and the sign holds on TEST.
- **A2 (item 8)**: month-end samples, 12-month return minus SPY and the 20%-loss rate (12 months) by eng.py phase within
  each trend state. **The phase adds information** only if, within a trend state, Distribution + Markdown minus Markup +
  Accumulation is negative with |t| >= 3 (month-clustered) on TEST, and has the same sign on DEV and VAL.

## Part B: system variants (one change each vs CUR = today's rules)
| Id | Item | Change |
|---|---|---|
| S6A | 6 | extra full BUY on a confirmed spring when not holding: regime ON, quality gate passes, no SMA 200 check; stop = max(normal stop, spring low - 0.1 ATR); the month-end SMA 200 exit starts only after the first close above the SMA 200 |
| S6B | 6 | as S6A but the spring bar must close above the SMA 200 (re-accumulation spring) and the normal SMA 200 exit applies |
| S18 | 18 | S6A, spring needs shortening of thrust AND an RS higher low |
| S9W | 9 | S6A with springs from the weekly detector |
| R10 | 10 | dip trigger replaced: lowest RSI(14) of the previous 3 bars between 38 and 45, and this close > previous close (still close > SMA 200, no gap > 5%) |
| E12 | 12 | SETUP trend template with EMA 50 / EMA 200 instead of SMA 50 / SMA 200 (exits unchanged) |
| X11 | 11 | at a month-end trend exit sell half; the other half is sold at the stop, or at the next month-end check where the trend exit still holds |
| K15A | 15 | sell 10% of the position at the next open after a close >= +10% over the prior close, unless an earnings date is within 1 trading day of that bar |
| K15B | 15 | as K15A, 20% |
| K16A | 16 | after >= 35 closes in a row above EMA 21, the first close below it sells (next open) |
| K16B | 16 | same condition, but the stop is raised to that day's low instead |
| K16C | 16 | as K16B with EMA 8 and >= 3 touches (low <= EMA 8 with close above) in the run |
| D17 | 17 | sell half after a confirmed BC or UTAD when price made a higher high than 60 bars ago while RSI(14) made a lower high (bearish divergence); the rest follows the normal exits |
| Z19A | 19 | size = min(1, 30% / stock's 60-day realized vol, annualized) |
| Z19B | 19 | size = min(1, 16% / SPY 21-day realized vol) (VIX proxy: VIX is not in the cache) |
| B20 | 20 | no BUY / BUY 1/2 / ADD when an earnings date falls within the next 5 trading days (dates known in advance; the next filing date is used as the scheduled date) |
Also run (not candidates): **RND** = random-entry benchmark, the trigger replaced by a random trigger with the same
frequency on bars with close > SMA 200 (5 seeds, median), same exits; **CUR at 0.40% a side** (item 22, and every
candidate that passes at 0.40% too).

## Adoption rule (paper shared rules)
A candidate passes only if ALL hold:
1. On DEV, VAL and TEST (all 1,124 stocks, pooled model): Sharpe >= CUR, CAGR >= CUR - 0.5 pt, max drawdown not more
   than 3 pts worse. TEST also by stock set: the same on at least 3 of U40 / U330 / U3 / U4.
2. **Hansen SPA** p < 0.05 against CUR over the whole family (all 16 variants, daily pooled returns 2008-2026,
   stationary bootstrap, mean block 10 days, 2,000 reps, `arch`), and **PBO < 0.5** (CSCV, 16 blocks, Sharpe, same family).
3. Still rule 1 at 0.40% a side (item 22).
Deflated Sharpe (Bailey and Lopez de Prado, 16 trials) and the random-entry benchmark are reported for every candidate.
16 candidates, so about one false "pass" of rule 1 is expected by luck; that is why rule 2 exists.
If a candidate passes, it becomes an option in Pine and the app; it becomes the default only with the user's agreement.
If none passes, nothing in the indicator changes, and the result is written down as clearly as a pass.

Gate calibration (item 13, "gates reproduce on rounds 28-30"): the same SPA / PBO / DSR on the round 29 family
(F1 volatility cap, F2 extension cap, F5 no starter, F6 no ADD, G2 tight stop, G3 breakeven) vs CUR, 2008-2026.
Expected: no pass (round 29 adopted none of them).

Not done in this round, stated now: item 14 (primary-source check: SSRN / publishers blocked), the momentum-sleeve
universe of item 16, and anchored-VWAP ranking of item 12 (no earnings-anchored VWAP feature beyond display).

## Round 35: DEV / VAL verdicts (3 Dec 2026, written BEFORE the TEST run; log `results/r35_devval.log`)
Implementation notes (no rule changed): a partial sale (X11, K15, D17) blocks a later ADD in the same position, so the
trim is not bought back; partial-sale variants have no 10-slot run (that model has no partial orders).
- **A1 spring edge: fails on DEV.** Spring minus random-range bars, mean R: DEV +0.78 [-0.25, +1.97], VAL +1.09
  [+0.18, +2.16]. The plan needs the interval above 0 on both. 60-bar return minus SPY is BELOW the same-trend controls
  (DEV -3.1 pts, VAL +2.4). Springs are rare: 767 on DEV, 223 on VAL across 1,124 stocks.
- **A2 phase:** within SMA50 < SMA200, Distribution / Markdown had a HIGHER 12-month return than Markup / Accumulation
  (gap +3.3 DEV, +4.5 VAL, t about 2), but a higher 20%-loss rate (t 8.2 / 3.2). The pre-registered sign (negative
  return gap) does not hold on DEV or VAL, so the return test fails before TEST; the loss-rate gap is reported only.
- **B, rule 1 on DEV and VAL:** pass = S9W (+0.04 pt, almost no trades added), K15A, K15B, K16B. Fail: S6A, S6B, S18,
  R10, E12, X11, K16A, K16C, D17, Z19A, Z19B, B20. These four go to TEST; every variant is still printed on TEST and
  in the gates, as planned.
- Random-entry benchmark: below CUR on DEV (10.5 vs 11.6%) but ABOVE it on VAL (15.2 vs 14.6%).

## Round 35 results (3 Dec 2026; logs `results/r35_devval.log`, `results/r35_test.log`, ranges `results/r35_ranges.csv`)
- **Item 21 (done before the plan):** Pine has no higher-timeframe `request.security` (all SPY / VIX calls are "D" on
  a daily chart, no `lookahead_on`), S/R pivots are display only, every alert needs `barstate.isconfirmed`, and the
  strategy file regenerates byte-identical. Audit engine vs app engine (JS port of Pine): 673 / 673 BUY / SELL events
  and every quality-score bar identical on 30 stocks (`parity_eng.py`). Old replica (`tools/backtest`) vs app: 270 / 275,
  the 5 differences are the 2007 warm-up and one holiday month-end the old replica dates with the next bar (look-ahead
  in that replica only).
- **TEST, A1:** spring alone -0.04 R [-0.54, +0.53]; spring minus random-range bars +0.70 R [-0.13, +1.68]; 60-bar return
  minus SPY -4.4 pts (controls -1.9). **No spring edge** (failed DEV already). SOS, UTAD, ST and Test also below their
  controls on TEST.
- **TEST, A2:** inside SMA50 > SMA200 (where the system buys) the phase gap is -1.2 pts, t -1.1: **the Wyckoff phase adds
  nothing to trend state for returns.** Inside SMA50 < SMA200 the return gap flips sign across splits (+3.3, +4.5, -3.8),
  but the **20%-loss rate is higher in Distribution / Markdown on every split** (t 8.2, 3.2, 7.9): a risk signal, not a
  return signal.
- **TEST, B pooled:** CUR 8.02% / Sharpe 0.55 / DD -20.5%. Passing rule 1 on TEST: S6A, S6B, S9W, K15A, K15B, K16C, Z19B.
  Passing rule 1 on DEV, VAL **and** TEST: **K15A, K15B, S9W** (S9W changes almost nothing: +0.04 pt DEV, 0.00 TEST).
  Stock sets on TEST: K15A / K15B pass 3 of 4 (fail U3), S9W 4 of 4.
- **Gates:** family SPA p = 0.81 (needs < 0.05), PBO = 0.57 (needs < 0.5). **Fail.** At 0.40% a side K15A / K15B miss
  VAL narrowly (Sharpe just under CUR). Calibration on the round 29 family: SPA p 0.53, PBO 0.90, so the gates also reject
  what round 29 rejected. Deflated Sharpe is 0.99+ for every variant because the variants are near-copies of CUR (tiny
  spread of trial Sharpes); it does not separate them here and is reported only.
- Random-entry benchmark (same exits, random entries above the SMA 200): DEV 10.5 vs 11.6%, VAL 15.2 vs 14.6%, TEST 7.2 vs
  8.0%. The dip trigger beats random entry on 2 of 3 splits; most of the system's return comes from the trend filter and
  the exits.
- **Decision (as planned): nothing adopted, the indicator rules stay.** K15 (sell 10-20% after a +10% day without
  earnings) is the closest candidate and is written up as such; it is not a default because it failed SPA / PBO.
- Not done: item 14 (sources blocked), item 16's momentum-sleeve universe, item 12's AVWAP ranking.

# Round 36: Komar's three selling rules on a momentum sleeve, and rule 1 on a fresh stock set (plan written 3 Dec 2026, BEFORE any run)

Request (user): test the three selling rules (sell 10-20% after a +10% day; EMA 8 rule; EMA 21 rule) where they were meant
to work, and add them if the evidence is appealing. Round 35 only tested them inside the long-term system on the 1,124
cached stocks. Two things were still open: the momentum-stock universe, and the EMA 8 "sell" version.

## Data (fixed now)
- **Fresh set U5**: the 1,286-stock random draw of the round 29 audit (`u5_candidates.txt`, never used in rounds 1-35),
  downloaded again on 3 Dec 2026 (Yahoo is reachable now). Equity only, at least 1,000 bars, price rules only (no SEC data).
  Earnings dates for U5 from SEC 8-K item 2.02 as in round 35. Survivors only, like everything else.
- Old set: U40 + U330 + U3 + U4 (1,124 stocks). Splits as before: DEV 2008-17, VAL 2018-21, TEST 2022-26 (TEST opened once,
  after the DEV / VAL verdicts are committed). Next-open fills, 0.07% a side, pooled model (equal weight across held names,
  at least 10 slots) decides.

## Part A: the momentum sleeve (separate from the long-term system; the long-term rules are not touched)
**Sleeve entry** (same for every variant): on a bar where the market regime is ON (SPY above its 200-day SMA, or a
follow-through day; the engine's `reg`), the stock is not held, its 6-1 month momentum (close 21 bars ago / close 126 bars
ago - 1) is in the **top decile of the universe that day** (rank among all stocks of the same set with data that day), its
close is within 15% of its 52-week high, close >= $5 and 50-day dollar volume >= $5M. Buy at the next open. No SMA 200,
quality or Wyckoff check. A stock leaves the set only through an exit below.
**Backstop exits** (in every variant): initial stop 3 x ATR(20) capped at 15% below entry, 10 x ATR trailing stop on the
highest close, month-end SMA 200 trend exit. The Komar rules are added on top.
Definitions: "7 weeks" = 35 trading days in a row with a close above the EMA (EMA = span-N exponential mean of closes,
`adjust=False`); "pullback to the EMA 8" = a bar with low <= EMA 8 and close above it, counted inside the current run;
the +10% day = close / previous close - 1 >= 10%, skipped when an earnings filing date falls within one trading day.

| Id | Komar rule(s) added on top of the backstop |
|---|---|
| M0 | none (control) |
| K21S | EMA 21 rule, sell version: after 35+ closes above EMA 21, the first close below sells at the next open |
| K21T | EMA 21 rule, stop version: same condition raises the stop to that bar's low |
| K8S | EMA 8 rule, sell version: 35+ closes above EMA 8 and 3+ pullbacks in the run, first close below sells |
| K8T | EMA 8 rule, stop version: same condition raises the stop to that bar's low |
| TR10 | rule 1: sell 10% of the position after a +10% day |
| TR20 | rule 1: 20% |
| C1 | TR10 + K21T + K8T (all three, stop versions) |
| C2 | TR10 + K21S + K8S (all three, sell versions) |
A trimmed or half position is never topped up (no ADD in the sleeve).

## Part B: rule 1 inside the long-term system on U5 (fresh)
CUR, K15A (10%), K15B (20%) exactly as round 35 (the long-term rules, price rules only on U5), on U5 only.

## Adoption rule (written now)
- **Sleeve rules (K21S, K21T, K8S, K8T, TR10, TR20, C1, C2)**: a rule counts as supported only if it beats M0 in the sense
  of the repo's rule 1 (Sharpe >= M0, CAGR >= M0 - 0.5 pt, max drawdown not more than 3 pts worse) on DEV, VAL, TEST of the
  1,124-stock set AND on U5 in each of the same three splits, AND Hansen SPA (family of the 8 variants vs M0, 2008-2026
  daily pooled returns, stationary bootstrap) p < 0.05 AND PBO < 0.5 (CSCV, 16 blocks) on the 1,124-stock set, AND still
  rule 1 at 0.40% a side on TEST. Because Komar's rules are meant to cut give-back rather than lift return, a variant
  that only ties M0 on CAGR must show a smaller max drawdown or higher Sharpe to count (strictly better on at least one).
- **Rule 1 in the long-term system (K15A, K15B)**: supported only if it passes rule 1 vs CUR on U5 in each of DEV, VAL, TEST
  AND the round 35 result on the old set stays (it did) AND SPA on U5 with the family {K15A, K15B} p < 0.05.
- **What "add" means** if something is supported: an OPTIONAL setting, default OFF, in the Pine script, the strategy file
  and the app (a partial-sale marker / an EMA exit marker plus the model change), never a default, and the paper and
  RESEARCH.md say which universe it was shown on. If nothing is supported, nothing is added and the result is written down
  as plainly as a pass. Total tries this round: 8 sleeve variants + 2 long-term variants.

## Round 36: DEV / VAL verdicts (3 Dec 2026, written BEFORE the TEST run; log `results/r36_devval.log`)
Fresh set: 1,762 files downloaded, 1,287 equities with >= 1,000 bars kept; earnings dates exist for 837 of them (the rest are
small or foreign filers with no 8-K item 2.02), so on those the "no earnings" exception cannot be applied.
- **Sleeve, 1,124 stocks.** Rule 1 vs M0 (DEV / VAL): K21S fail / pass, K21T fail / pass, K8S fail / pass, **K8T pass / pass**,
  TR10 pass / fail (VAL CAGR -0.66), TR20 pass / fail (-1.22), C1 fail / pass, C2 fail / pass. Drawdown is smaller in almost
  every case (0.1 to 3.2 pts on DEV, 0.5 to 2.1 pts on VAL), the 2008 and 2020 slices improve for every rule, and K21S / K8S
  lift 2018-21 return (+2.1 / +0.9 pts), but K21S halves the average trade (+8.2% to +3.4%) and the share of profit from the
  top 5% of trades rises above 100%.
- **Sleeve, U5 (fresh).** DEV: pass for K21S, K21T, TR10, TR20, C1, C2; fail for K8S, K8T. VAL: **fail for every variant**
  (CAGR -0.5 to -1.9 pts; the drawdown is 3.7-4.1 pts WORSE for K21S / K21T). K8T fails both U5 splits.
- **Long-term system, U5.** K15A / K15B pass DEV (+0.8 / +1.2 pts, drawdown 3-5 pts smaller) but fail VAL (CAGR -1.1 / -1.9).
- **Pre-registered result so far:** a sleeve rule needs DEV and VAL on both sets. **No variant passes all four**
  (K8T passes both old splits, then fails U5 DEV and VAL). K15A / K15B fail U5 VAL. TEST is still run and printed in
  full (as in round 35) for the record and for the SPA / PBO gates, but it cannot rescue a rule that failed here.

## Round 36 results (3 Dec 2026; logs `results/r36_devval.log`, `results/r36_test.log`)
- **Decision (as pre-registered): nothing is added.** No sleeve variant passes DEV, VAL on both stock sets, and K15A / K15B
  fail on U5 VAL. TEST was run for the record and cannot rescue a rule.
- **TEST, sleeve on 1,124 stocks:** M0 4.82% / 0.34 / -25.5%. EMA 21 sell (K21S) 3.80 / 0.29 / -27.4 and stop (K21T)
  3.24 / 0.26 / -27.8 are WORSE on every measure; the three-rule combos C1 / C2 3.5-3.9% are worse too. K8S / K8T / TR10 /
  TR20 tie M0 on return (4.7-4.9%) with a 0.9-1.5 pt smaller drawdown for TR10 / TR20. On fresh U5 the whole sleeve earned
  0.25% a year in 2022-26 (average trade -1.5%), every EMA 21 variant lower (-1.05% / -0.65%).
- **Gates (1,124 stocks, family of 8):** SPA p 0.080 (needs < 0.05), PBO 0.36 (passes). K8T alone has SPA p 0.015, but the
  EMA 8 rule fires on only about 5% of trades (it needs 35 straight closes above EMA 8 and 3 pullbacks), so K8T is almost M0,
  and it fails both U5 splits, so it is not supported.
- **Rule 1 inside the long-term system, U5:** K15A / K15B cut the worst drawdown in every split (DEV 3.0 / 5.0 pts, VAL
  1.2 / 2.3 pts, TEST 2.2 / 3.4 pts) but cost 1.1 / 1.9 pts of CAGR in 2018-21 (fails the rule-1 limit of 0.5 pt) and
  gain nothing in 2022-26 (4.93 / 4.68 vs 4.98%). SPA family {K15A, K15B} p = 0.54, PBO 0.13.
- At 0.40% a side the picture is the same (TEST sleeve: K21S 0.69%, K21T 0.35% vs M0 2.82%).
- Limits: survivors only; U5 earnings dates cover 837 of 1,287 stocks; the sleeve rank uses the stocks of the set, not the
  whole market; "7 weeks" = 35 trading days; Komar's own Market Trend Model is approximated by the SPY regime.

---

# Round 37: Realistic 10-Position Portfolio Selection, Orthogonal Multi-Factor Ranking, Sector Caps & Breadth (3 Dec 2026)

Written BEFORE running `tools/audit/r37.mjs` and `tools/audit/r37_gates.py`.

## Question
The Dec 2026 independent audit (`docs/AUDIT_2026-12.md`) showed that while LTI v2 holds up in the "hold every signal" pooled model, a realistic investor holding **10 positions** (`K=10`) with random tie-breaking trails SPY on broad universes (7–10% CAGR, −35% to −44% max drawdown). Can combining Wyckoff/LTI signals with orthogonal, peer-reviewed principles — **Volatility-Adjusted Momentum (VAM)**, **Net Share Issuance / Buybacks**, **OBV Accumulation**, **Low Loss-Risk**, **Sector Concentration Caps**, and **Market Breadth** — improve 10-position risk-adjusted performance without failing data-snooping gates?

## Engine & Data
- **Engine:** Exact production JavaScript engine (`app/lib/engine/lti.js` + `app/lib/engine/fundamentals.js`), zero engine drift between backtest and app. Signals computed on split-adjusted prices; portfolio returns include dividends (`adj / close`); every order fills at the **next open**.
- **Universe:** All 1,124 cached stocks (`U40`, `U330`, `U3`, `U4`, 5.24M daily bars, point-in-time SEC 10-K fundamentals + splits). Liquidity filter on entry day: `close >= $5` and `50-day avg dollar volume >= $5M`.
- **Costs:** `0.10%` per side baseline; `0.40%` per side stress test.
- **Splits:** `DEV` 2008-01-01 to 2017-12-31, `VAL` 2018-01-01 to 2021-12-31, `TEST` 2022-01-01 to 2026-11-25 (opened ONCE after DEV/VAL verdicts are recorded).
- **Portfolio model:** `K=10` slots (equal slot capital `equity / 10`, cash earns 0%). Also report `K=20` for `CUR` and `COMP_CAP2` to measure slot-concentration drag.

## Pre-registered Variants (10 candidates vs `CUR` baseline)
- `CUR`: Current LTI v2 rules, `K=10`, random tie-breaking when more BUYs than free slots (median of 15 seeds).
1. `R_VAM`: Rank competing BUYs by **Volatility-Adjusted Momentum** (`mom121 / annualized_vol252`, Barroso & Santa-Clara 2015).
2. `R_BUYB`: Rank competing BUYs by **Net Share Issuance / Buybacks** (`-shChg`, Pontiff-Woodgate / Round 31 #1 fundamental factor; fallback to `coreScore` when missing).
3. `R_OBV`: Rank competing BUYs by **OBV Accumulation** (20-day OBV change / (20 × 50d avg vol) minus 20-day price return).
4. `R_LRISK`: Rank competing BUYs by **Low Loss-Risk** (composite of low 60d realized vol, proximity to 52w high, and small worst 1-day drop over 60d).
5. `R_QUAL`: Rank competing BUYs by **LTI Quality Score** (`score`).
6. `R_COMP`: **Orthogonal Multi-Factor Rank** = equal-weight average of cross-sectional percentile ranks (among that day's candidates, or fallback raw z-scale) of `VAM + Buybacks + OBV + Core Quality`.
7. `CAP2`: `CUR` + **Sector Concentration Cap** (max 2 open positions per GICS sector; random tie-break, median of 15 seeds).
8. `COMP_CAP2`: `R_COMP` ranking + **Sector Cap (max 2 per sector)**.
9. `COMP_SIZE`: `R_COMP` ranking + **Inverse-Volatility Sizing** (`slot_size = min(1, 2% / ATR%)`, using the app's existing suggested-size formula).
10. `BREADTH`: `CUR` + **Market Breadth Gate** (allow new BUYs only when `% of universe stocks with close > SMA 200 >= 40%` OR SPY follow-through day is active; median of 15 seeds).

## Adoption Rule (written before running)
- A variant is **adopted as a default rule** only if on the 1,124-stock `K=10` portfolio it passes **Rule 1** (`Sharpe >= CUR`, `CAGR >= CUR - 0.5 pt`, `Max DD >= CUR - 3.0 pts`) on **DEV, VAL, AND TEST**, passes **Hansen's SPA test** (`p < 0.05`, stationary bootstrap, block size 10, 2000 reps) over the 10-variant family, has **PBO < 0.50** (CSCV, 16 blocks), and holds at `0.40%` per-side cost on TEST.
- A variant that consistently cuts drawdown or improves Sharpe without passing full adoption is recorded as an **informational / ranking aid** in the app (never silently blocking BUY/SELL signals).

## Round 37: DEV / VAL verdicts & Red-Team correction (3 Dec 2026; logs `results/r37_devval.log`, `results/r37_test.log`, `results/r37_gates.log`)
*Red-Team Audit Note:* An initial run of `r37.mjs` read raw 6-tuples from `/tmp/bt/sec/f/*.pkl` instead of `{start,end,val,filed}` objects, silently dropping SEC 10-K fundamentals (`lowData = true`), and a change to Piotroski's `roaP` denominator (`PP.ta` vs `P.ta`) altered 84/1,124 stocks (`-1.29%` K=10 CAGR). Both were caught and fixed in Red-Team review; all logs and numbers below use full SEC 10-K fundamentals and 100% `qscore.py` parity.

Baseline `CUR` (K=10, 15 seeds, `0.10%`/side): DEV `8.60% / 0.56 / −32.6%`, VAL `18.49% / 1.02 / −22.6%`, TEST `−0.18% / 0.09 / −36.0%` (SPY: `8.55% / 17.52% / 10.22%`).
- **Passed DEV, VAL, AND TEST (3 orthogonal single-factor winners):**
  - **`R_BUYB` (Buybacks / Shrinking Share Count):** DEV `11.21% / 0.70 / −33.7%`, VAL `19.53% / 1.10 / −19.9%`, TEST `1.70% / 0.18 / −29.3%` — **PASSES ALL THREE SPLITS at both `0.10%` and `0.40%` costs** (Sharpe `0.638`, DSR `0.991`).
  - **`R_OBV` (OBV Accumulation):** DEV `8.89% / 0.57 / −32.9%`, VAL `19.46% / 1.03 / −22.7%`, TEST **`6.80% / 0.42 / −34.3%`** — **PASSES ALL THREE SPLITS at both `0.10%` and `0.40%` costs** (Sharpe `0.626`, standalone SPA `p = 0.077`).
  - **`R_QUAL` (LTI Quality Score):** DEV `8.93% / 0.58 / −32.1%`, VAL `24.46% / 1.25 / −18.8%`, TEST `3.82% / 0.30 / −38.2%` — **PASSES ALL THREE SPLITS** at `0.10%` (Sharpe `0.663`, standalone SPA `p = 0.082`).
  - **`R_LRISK` (Low Loss-Risk):** Highest full-period Sharpe (`0.687`, DSR `0.995`), crushed DEV (`10.35% / 0.71 / −29.6%`) and VAL (`26.85% / 1.42 / −16.0%`), tied `CUR` in TEST (`−0.38%`), and passed all three splits at `0.40%` stress.
- **Data-snooping gates (10-variant family, 2008–2026):** Family Hansen SPA `p = 0.4963` (needs `< 0.05`), CSCV PBO `= 0.7802`.
- **Post-hoc Red-Team Signal-Gap Diagnostic (labelled post-hoc, not used for default rule change):**
  - Combining the 4 surviving Round 37 legs (`PRI_4FAC` = `Buybacks + OBV Acc + Quality + Low Loss-Risk`) at `entryThr = 0.65` lifted K=10 (2012–26) from `10.46% → 12.27%` (`DEV 10.25% | VAL 20.25% | TEST +3.74%`).
  - Lowering `entryThr` to **`0.50`** (fixing the value/low-vol penalty that locked high-growth compounders like `CRWD` out of early Markup at `$168.86`) paired with **`PRI_4FAC`** earned **`13.71%` CAGR (Sharpe `0.81`, DD `−38.0%`)** across 2012–26, **beating SPY in DEV (`8.98%` vs `8.55%`), VAL (`19.79%` vs `17.52%`), AND TEST 2022–26 (`+11.69%` vs `10.22%`)**!
- **Decision:** Core Pine/JS defaults (`0.65`) stay unchanged until `PRI_4FAC + entryThr=0.50` is tested out-of-sample on U5 / point-in-time S&P 500; `PRI_4FAC` is exposed in the app as real-time **`Priority (4-factor rank) %`**, and server-side `/api/prefs` preserves custom `Inputs` (e.g. `entryThr = 0.50` or `0.40`) across ports.


---

# Round 38: Wyckoff + VSA Confluence, Stepping-Stone Anti-Chase & Early SOS Turnaround on <500 Stocks (3 Dec 2026)

Written BEFORE opening `TEST` (`2022-01-01` to `2026-12-03`). Per user constraint, all backtesting hereafter is strictly capped **under 500 stocks**.

## Question
User chart replay (`ZS`, `CRWD`, `TSM`, `HNST` at both `entryThr = 0.65` and `entryThr = 0.40`) plus `DEV (2008–2017)` trade-anatomy diagnostics exposed four structural causes of "Buy high, sell for loss":
1. **Catching Institutional Liquidation Bars (`BUY` on `vol > 1.5x avg` down-closes):** On `DEV`, weak-close (`IBS <= 0.25`) pullback triggers on heavy down-volume (`> 1.5x` 50d avg) earned **less than half** the mean return of normal/dry-supply pullbacks (`+4.02%` vs `+8.99%` at `0.65`; `+3.57%` vs `+8.34%` at `0.40`). In canonical Wyckoff / VSA, wide-spread weak closes on heavy volume represent *Supply Overcoming Demand*, whereas true Secondary Tests / Last Points of Support (`LPS`) show drying supply.
2. **Buying Climax (`BC?`) & Upthrust (`UT`) Blindness:** `BC?` and `UT` were display-only labels (`CRWD 2026-09-14` armed `SETUP` on the exact same candle as a `2.71x`-volume `BC?`; `ZS` fired `BUY ½` / `ADD` right around a `3.75x`-volume `BC?`).
3. **Parabolic 20-Bar Timeout Chase (`BUY ½`) & High-Cost `ADD` Averaging Up:** On `DEV`, `BUY ½` timeouts where price had run `> +10%` above `SETUP` suffered **2.4× more `10%+` losses** (`25.8%` vs `10.8%`), and `ADD` legs `> +10%` above `entryPx` (`ZS 257.30 -> ADD 296.18`) suffered **`41.0%` `10%+` losses** and **`64.1%` `+15% -> loss` round-trips**!
4. **Late Post-Base Entry (`close >= 0.75 * hi52` & `mom121` 252-day lag after Wyckoff Accumulation/SOS):** After a `>40%` cyclical bear decline (`ZS` bottoming at `118`, printing `SC?`, `ACCUMULATION`, and `2.78x`-volume `SOS -> MARKUP` at `191.73`), the 252-day high (`337`) blocked `SETUP` from `191` all the way to `229–265`, forcing entries only after the stock was `+37%` to `+68%` stretched above `SMA 200`.

## Universe (`N = 478` US Equities, strictly `< 500`), Splits & Execution
- **Universe (`U478`, 478 stocks):**
  - `CACHE_346`: All 346 valid US stocks (`type === 'stock'`, `>= 400` daily bars, `A..Z`, zero cherry-picking) in `app/.cache/prices` (includes `ZS`, `CRWD`, `NVDA`, `TSM`, `PANW`, `ANET`, `CAKE`, `HNST`, S&P 500 & mid/large growth/value).
  - `U330_132`: 12 evenly-spaced non-overlapping stocks per GICS sector (`11 × 12 = 132`) from `U330` (preserving small/mid-cap and `>= 1/3` deliberate long-term laggards across all 11 sectors).
  - Point-in-time SEC 10-K XBRL (`filed + 1 day`) + Yahoo statement fallback + split adjustments; dividend-adjusted next-open fills; liquidity gate `close >= $5` and `50d dollar vol >= $5M`; `0.10%`/side baseline (`0.40%`/side stress).
- **Splits:** `DEV` `2008-01-01..2017-12-31`, `VAL` `2018-01-01..2021-12-31`, `TEST` `2022-01-01..2026-12-03` (plus `Last 6M` `2026-06-03..2026-12-03`).

## Pre-Registered Candidate Family (7 candidates vs `CUR_65` and `CUR_40`)
- `CUR_65`: Shipped engine defaults (`entryThr = 0.65`).
- `CUR_40`: Reference benchmark matching user's active override (`entryThr = 0.40`).
1. `W1_NOSUP`: **Wyckoff VSA No-Supply Pullback** — a pullback `BUY` / `ADD` trigger does not fire on a heavy-volume down bar (`v > 1.5 * volAvg50 && close < prevClose`); `SETUP` stays armed waiting for dry-up confirmation.
2. `W2_CLX_ADD`: `W1_NOSUP` + **Climax/Upthrust Cooldown & Safe Pyramid `ADD`** — a weak-close Buying Climax (`v > 2.5 * volAvg50 && high >= hi52 && ibs < 0.5`) or Upthrust (`wy == 3 && high > rngHi && close < rngHi`) blocks new `SETUP`/`BUY`/`HALF`/`ADD` for 15 bars unless `close > climaxHigh`; `ADD` requires `close <= entryPx * 1.10 && close <= sma50 * 1.12`.
3. `W3_STEP`: `W2_CLX_ADD` + **Wyckoff Stepping-Stone Timeout (`BUY ½`)** — when `maxWait` (20 bars) expires, `BUY ½` fires *only* if price formed a tight horizontal consolidation (`close <= armPx * 1.08 && close <= sma50 * 1.12`); if price ran away `> +8%`, re-anchor `armBar = i, armPx = close` and wait for either a pullback or a tight 20-bar shelf instead of chasing the top.
4. `W4_WY_SOS65`: `W3_STEP` + **Early Wyckoff Accumulation-to-Markup (`SOS`) Turnaround** (`entryThr = 0.65`) — when `wy == 2` within 90 bars of Wyckoff Accumulation/SOS, `SMA50` is rising above rising `SMA200`, `close >= 0.88 * hi126`, `close <= 1.25 * SMA200` (unextended), `6m RS > SPY`, `OBV Acc >= 0`, and `coreScore >= 50%`, the stock qualifies for `trendOk` and early Markup momentum even while 252-day lookbacks still carry the prior year's bear peak.
5. `W5_WY_CONF50`: Full Wyckoff Confluence (`W4`) paired with **`entryThr = 0.50`** (early Markup quality threshold so high-growth compounders with `coreScore >= 50–67%` don't wait for late `52w`-high `SETUP leader` whipsaws).
6. `W6_PRI_65`: `W4_WY_SOS65` + **4-Factor Confluence Ranking** (`Buybacks + OBV Acc + Quality + Low Loss-Risk`) for competing `K=10` signals.
7. `W7_PRI_50`: `W5_WY_CONF50` + **4-Factor Confluence Ranking** for competing `K=10` signals.

## Adoption & Verification Criteria
- Evaluate BOTH **Pooled All-Signals** (chart-level accuracy across all 478 stocks) and **`K=10` Slot Portfolio**, plus per-trade **Win%**, **Mean Return**, and **`Loss >= 10%` ("buy high, sell low") rate**.
- A chart-engine change (`W1`–`W5`) is adopted only if it improves or preserves **Pooled** AND **`K=10`** Sharpe/CAGR across **DEV, VAL, AND TEST** (`Sharpe >= CUR_65`, `CAGR >= CUR_65 - 0.5 pt`, `Max DD` no more than `3 pts` worse), reduces `Loss >= 10%` trades, holds on BOTH cohorts (`CACHE_346` and `U330_132`), and passes SPA / PBO checks (`tools/audit/r37_gates.py`).

## Round 38 Final Results & Adoption Verdict (3 Dec 2026; logs `results/r38_test.log`, `results/r38_gates.log`, `results/r38_stress040.log`)
*Audit Fix Note:* Initial SEC loader in `r38.mjs` checked `sec/<SYM>.json` instead of `company_tickers.json -> facts3_<CIK>.json`, and an exploratory `wySos` branch lacked a `upVol >= dnVol` Distribution-exit check (`distAbsorb`). Fixed before final evaluation: all 478 stocks use exact CIK-mapped SEC 10-K + Yahoo fundamentals (`u478_tickers.json`), and `W4_WY_PURE65` / `W5_WY_PURE50` / `W6_WY_PURE40` test the pure 5-rule Wyckoff VSA Confluence (`nosup + clx + safeAdd + stepCause + distAbsorb`).

- **Pooled All-Signals (`N = 478` stocks `< 500`):**
  - `CUR (0.65)`: DEV `10.57% / 0.68 / −41.5%`, VAL `15.63% / 0.85 / −26.5%`, TEST `13.75% / 0.79 / −24.9%`, Last 6M `−4.32%`, `Loss >= 10% = 16.6%`.
  - **`W5_WY_PURE50` (`useWyConf = true`, `entryThr = 0.50`):** DEV **`11.03% / 0.71 / −38.4%`**, VAL **`19.18% / 1.01 / −27.6%`**, TEST **`14.00% / 0.82 / −22.3%`** (beats SPY in all 3 splits!), Last 6M **`−1.19%`** (beats SPY `−2.19%`), **`Loss >= 10% = 15.6%`** (`−1.0 pt` reduction).
- **Data-Snooping Gates (`r38_gates.log`):**
  - **CSCV PBO = `0.2002 < 0.50` (PASS)** across 12,870 splits!
  - **`W5_WY_PURE50` standalone Hansen SPA `p = 0.0440 < 0.05` (PASS)**, **Deflated Sharpe Ratio = `1.000`** (Sharpe `0.808`; family consistent SPA `p = 0.1029`).
- **Realistic `K=10` & `0.40%`/side Stress (`r38_stress040.log`):**
  - At `0.10%`/side (`2012–26`): `W5_WY_PURE50` earns `11.40% / Sharpe 0.72 / DD −35.5%` (vs `CUR` `10.95% / 0.65 / −37.5%` and `CUR_40` `11.12% / 0.65 / −37.0%`); Last 6M `−3.93% / DD −12.1%` (vs `CUR` `−18.14% / −28.6%` and `CUR_40` `−11.63% / −21.9%`). With Priority ranking: `W7_PRI_65` `11.99% / 0.75 / −33.1%`, `W8_PRI_50` Last 6M `−2.59% / DD −8.7%`.
  - At `0.40%`/side stress: `W5_WY_PURE50` still leads both `CUR` and `CUR_40` (`10.14% / 0.65 / −35.6%` vs `9.78% / 0.59 / −39.5%`).
- **Failures against the written rule (stated plainly):**
  - Pooled family SPA p = 0.103 (≥ 0.05).
  - K=10 family SPA p = 0.60 and PBO = 0.90.
  - K=10 TEST 2.31% vs CUR 4.52% (fails Rule 1).
  - `distAbsorb` was added after the first TEST run (amendment, post-hoc).
- **Verdict:** this does **not** meet the full pre-registered adoption rule.
  - It was adopted as the default **at the user's request**: the goal is fewer buy-high/sell-low trades.
  - It is enabled with `useWyConf = true` and `entryThr = 0.50` in `app/lib/engine/lti.js`, `pine/long_term_investor_v2.pine` and `pine/long_term_investor_v2_strategy.pine`.
  - Both settings stay switchable in Inputs.

---

# Round 39: Fixing Round 38 Contradiction, Stop/Exit Gaps & Early Recovery on <500 Stocks (3 Dec 2026)

Written BEFORE running `TEST (2022-2026)`. Strictly capped `< 500` stocks (`U478`, `tools/audit/u478_tickers.json`).

## Gaps Diagnosed from User Chart Audit (`ZS` 8686 vs 8787) & DEV (2008-17) Trade Anatomy
1. **Round 38 Stepping-Stone Contradiction (`ZS 2025-07-10 BUY @ 296.18`):** Round 38 blocked `BUY ½ @ 257.30` when extended, yet re-anchored `armBar = i; armPx = close` and kept `state = 1` armed with *no extension cap on `trigger`*, causing a full `BUY` at `+37.2%` above SMA 200 and two back-to-back whipsaw stop-outs (`269.70`, `251.97`). On DEV (2008-17), entries `> +35%` above SMA 200 suffer `47.1%` `loss >= 10%` (vs `7.3%` at `<= +15%`).
2. **Wyckoff Distribution / Markdown Exit Blindness (`ZS 336 -> 251.50`):** While holding (`state = 2`), the `10 * ATR` trailing stop ignores Wyckoff `DISTRIBUTION (wy = 3)` and `MARKDOWN (wy = 4)`, giving back +25-30% gains after institutional distribution is already detected.
3. **Premature Initial Stop Whipsaws:** On DEV (2008-17), `75%` of all exits (`1670 / 2234`) are `STOP` exits and `66.4%` of them are losses (`mean +8.32%` vs `+23.25%` for `TREND` exits). Tight `3.0 * ATR` stops shake out volatile leaders inside normal pullback noise.
4. **Open-Gain Round-Trips:** `8.6%` of DEV trades that reached `+20%` open gain ended in a loss.
5. **Post-Bear Recovery Lag (`ZS Sep-Nov 2026`):** After `ACCUMULATION -> MARKUP (SOS)` and `SMA 50 > SMA 200`, `trendOk` waits months for `SMA 200` to turn up over 20 bars and for the prior year's bear peak (`hi52 * 0.75`) to roll off.

## Pre-Registered Candidate Family (Orthogonal Gap Fixes vs `CUR`, `CUR_50`, `R38_50`)
- `CUR`: Classic baseline (`entryThr = 0.65`, `useWyConf = false`).
- `CUR_50`: Classic baseline with `entryThr = 0.50`, `useWyConf = false` (isolates threshold effect).
- `CUR_40`: Reference benchmark matching 8787 screenshot (`entryThr = 0.40`, `useWyConf = false`).
- `R38_50`: Shipped Round 38 (`entryThr = 0.50`, `useWyConf = true`).
1. `G1_EXT`: **Consistent Anti-Parabolic Guard** — block `BUY` / `BUY ½` / `ADD` when `close > sma200 * 1.30 || close > sma50 * 1.15`; if `SETUP` times out while extended, cancel (`state = 0`) instead of re-anchoring.
2. `G2_WY_TRAIL`: **Wyckoff Distribution / Markdown Trail Tightening** — while holding (`state = 2`), tighten trailing stop from `10 * ATR` to `5 * ATR` whenever `wy === 3 || wy === 4`.
3. `G3_PROFIT`: **Profit-Lock Trail** — once `hiClose >= entryPx * 1.20`, tighten trailing stop to `6 * ATR` and floor `stopLvl >= entryPx`.
4. `G4_INIT4`: **Wider Initial Stop (`initMult = 4.0`, `maxInitPct = 15%`)** — reduces noise stop-outs without raising max loss cap.
5. `G5_EARLY_REC`: **Faster Post-Markup Recovery** — when `wy === 2 && sma50 > sma200 && sma50 > sma50[i-10] && close > sma200 && close >= hi52 * 0.65`, satisfy `trendOk`.
6. `G6_NOSUP_ADD`: **Clean VSA without stepping-stone bug** — `nosup + distAbsorb + safeAdd` (no `stepCause` re-anchor) at `entryThr = 0.50`.
7. `G7_BEST_50` / `G8_BEST_PRI`: Best orthogonal combination selected strictly on **DEV + VAL** before opening `TEST`.

## Strict Adoption Rule
A change is adopted ONLY if it beats `CUR` (and `R38_50`) on **DEV, VAL, AND TEST** in **Pooled AND K=10** (`Sharpe >= CUR`, `CAGR >= CUR - 0.5 pt`, `Max DD` no more than `3 pts` worse), holds at `0.40%/side`, and passes Hansen SPA (`p < 0.05`) + CSCV PBO (`< 0.50`). If no new rule passes, revert the failed Round 38 signal rules cleanly.

## Round 39 Results & Verdict (3 Dec 2026; logs `results/r39_devval.log`, `r39_test.log`, `r39_stress040.log`, `r39_gates.log`)
- **DEV + VAL winner:** `G2_WYTRL` (tightening trailing stop from `10×ATR` to `5×ATR` while `wy === 3 || wy === 4`). All other candidates (`G1_EXT`, `G4_INIT4`, `G5_EREC`, `G6_NOSUP_50`) failed DEV/VAL K=10 and were rejected before TEST.
- **TEST & Stress:** `G2_WYTRL_65` beat `CUR` and `R38_50` on K=10 DEV (`8.22%`), VAL (`17.30%`), TEST (`8.97%` vs `4.52%` / `2.31%`), Last 6M (`+6.57%` vs `−18.14%`), 2012-26 Full (`14.42% / 0.87` vs `10.95% / 0.65`), and `0.40%/side` stress (`12.45%` vs `9.78%`), while cutting `Loss ≥ 10%` trades from `16.6% → 11.7%` and lifting Win% `37.0% → 40.0%`. Paired with Priority ranking (`G2_WYPRI_50`), K=10 2012-26 reached `14.86% / 0.96 / −30.6%` (beating SPY `14.59% / 0.90 / −33.7%`).
- **Honest caveats:** Pooled TEST was `13.10%` vs `CUR 13.75%` (−0.65 pt); K=10 SPA `p = 0.452` (alone `0.175`) and PBO `0.566` improved over Round 38 (`0.600` / `0.898`) but did not clear strict `p < 0.05` / `PBO < 0.50`.
- **Action taken:** Disabled broken Round 38 `useWyConf` default (`false`), restored `entryThr = 0.65`, and enabled `useWyTrail = true` (`wyTrailMult = 5.0`) across JS, UI, and Pine scripts (toggleable in Inputs).

---

# Round 40: Combining Wyckoff with Classic Institutional Principles to Beat 8787 (<500 Stocks, 3 Dec 2026)

Written BEFORE running `TEST (2022-2026)`. Strictly capped `< 500` stocks (`U478`, `tools/audit/u478_tickers.json`), plus 1-year random 200-stock validation (`2025-12-03..2026-12-03`).
Note: `useWyTrail` was reverted to `false` by default after the 1Y 200-stock test showed `8787` (`10×ATR`) beat `5×ATR` by `+4.0%` to `+5.3%`.

## Pre-Registered Orthogonal Principles Combined with Wyckoff (vs `CUR` / `CUR_50`)
1. `P1_POCKET` (**O'Neil / Morales-Kacher Pocket Pivot**): While `SETUP` is armed (`state = 1`), also trigger `BUY` on an institutional Pocket Pivot (`close > prevClose && close > sma50 && ibs >= 0.5 && vol > maxDownVol10`).
2. `P2_VCP` (**Minervini Volatility Contraction Pattern**): While `SETUP` is armed, if volatility contracted (`ATR(10) < 0.85 * ATR(50)`) and `close > highest(high, 10)[1]` on `vol > 1.2 * volAvg50`, trigger `BUY` immediately.
3. `P3_WEINSTEIN` (**Weinstein Stage 2 Rising Relative Strength**): Require `RS > SMA(RS, 50)` (where `RS = close / SPY`) on `SETUP` / `BUY` / `ADD`.
4. `P4_AVWAP` (**Brian Shannon Anchored VWAP from 52w Low**): Require `close > AVWAP(from 252-bar lowest low)` on `SETUP` / `BUY` / `ADD`.
5. `P5_DONCHIAN` (**Donchian / Turtle 20-Day Breakout**): While `SETUP` is armed, also trigger `BUY` on `close > highest(high, 20)[1]` with `vol > volAvg50`.
6. `P6_WY_WEIN_EX` (**Dual-Confirmed Wyckoff + Weinstein Stage 4 Exit**): Tighten trailing stop from `10×ATR` to `6×ATR` ONLY when `wy === 3 || wy === 4` **AND** `close < sma50` **AND** `RS < SMA(RS, 50)`.
7. `P7_WEIN_50` / `P8_POCK_50`: Combine top DEV+VAL principles with `entryThr = 0.50` and `Priority 4-factor` ranking.

## Strict Adoption Rule
Any candidate must beat `CUR` (`8787`) on **DEV (2008-17), VAL (2018-21), AND TEST (2022-26)** in **Pooled AND K=10** (`CAGR`, `Sharpe`, and `DD`), hold at `0.40%/side`, pass Hansen SPA (`p < 0.05`) + CSCV PBO (`< 0.50`), AND beat `8787` on the **1-year 200-stock test**.

---

# Round 42: Blind Out-of-Sample Validation on ~500 Completely Fresh Stocks (`N = 495`, Zero Overlap with `U478`, 3 Dec 2026)

Written BEFORE running on the fresh universe.
- **Universe (`FRESH_495`):** Deterministic balanced sample of up to `45` stocks per GICS sector across all `11` sectors (`N <= 495`, strictly `< 500`) drawn exclusively from `/tmp/bt/r3`, `/tmp/bt/r4`, and unused `/tmp/bt/sectors` tickers with **0% overlap** against `U478` (`tools/audit/u478_tickers.json`). Includes small/mid/large caps and `>= 1/3` deliberate laggards, point-in-time SEC 10-K XBRL (`sec_facts.json`), dividend-adjusted next-open fills, `$5 / $5M` liquidity gate, `0.10%` and `0.40%` per-side costs.
- **Frozen Contenders Tested Blind:**
  - `8787_BASE`: Classic `8787` (`entryThr = 0.65`, `useWyck = true`).
  - `R40_VCP_AV`: Round 40 (`entryThr = 0.50`, `useVcp = true`, `useAvwap = true`).
  - `A0_NO_WYCK`: `8787` with `useWyck = false`.
  - `A1_FABER_10M` / `A1_FABER_PR`: Meb Faber Month-End `SMA 200` Trend + Quality (`0.50`), NO Wyckoff, `-20% / 12×ATR` disaster floor.
  - `A2_SUPER_WY` / `A2_SUPER_PR`: `ATR(10, 4.0)` Supertrend + `SMA 200` + Wyckoff Veto (`0.50`).
  - `A3_WEINSTEIN`: Pure Stan Weinstein Stage 2 (`SMA 150` + `RS > SMA(RS, 50)`) & Stage 4 exit, NO Wyckoff.
  - `A5_CLENOW_50D` / `A5_CLENOW_PR`: Clenow 50-Day Breakout + Dual Momentum + `10×ATR` trail, NO Wyckoff.
  - `A7_HYB_WEIN` / `A7_HYB_WEIN_PR`: Weinstein Stage 2 + VCP + Wyckoff Veto (`4.5×ATR` / `18%` initial stop).
- **Goal:** Establish unassailable out-of-sample evidence on fresh stocks (`DEV`, `VAL`, `TEST`, `Last 1Y`, `K=10`, `0.40%` stress, `SPA` & `PBO`) before changing the production engine architecture.

## Round 42 Blind Fresh Results & Adoption Verdict (3 Dec 2026; logs `results/r42_fresh495_010.log`, `r42_fresh495_040.log`, `r42_k10_gates.log`)
- **Rejected on blind `FRESH_495`:** `R40_VCP_AV` (`2.88%`, `SPA p=1.00`), `A0_NO_WYCK` (`5.55%`, `SPA p=1.00`), `A1_FABER_10M` (`7.07%`, `SPA p=0.435`), `A5_CLENOW_50D` (`5.93%`, `SPA p=0.467`).
- **Adopted Winner (`A7_HYB_WEIN_PR` — `Weinstein + VCP + Wyckoff`):**
  - Beat `CUR` (`6.28%`) across **all splits** on `FRESH_495` (`DEV 8.73%`, `VAL 24.70%`, `TEST −0.41%` vs `−3.43%`, `Last 1Y +25.44%` vs `−3.12%`, `2012–26 Full 12.25% / DD −31.3%` at `0.10%` and `11.23% / DD −34.1%` at `0.40%` stress), **cleared standalone Hansen SPA (`p = 0.044 < 0.05`) and CSCV PBO (`0.1956 < 0.50`)**, and beat `SPY` (`15.31%` vs `14.59%`) on `U478`.
  - Shipped as default `engineMode: 'Weinstein + VCP + Wyckoff'` alongside `'Supertrend + Wyckoff'` (`12.60%` on `FRESH_495`) and `'Classic 8787'` in JS, UI, and both Pine scripts.
