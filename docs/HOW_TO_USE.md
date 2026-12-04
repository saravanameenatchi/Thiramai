# How to use LTI v2: plain-language guide

Use it on a **daily chart** of a **stock**. Hover the mouse over any label on the chart to see what it means and what to do. When several markers happen on the same candle they are shown in **one** label (one above the candle, one below), each on its own line. A SELL is always listed first and makes the label red. Hover it to read every explanation.

After the model SELLs, the table's "Own it" row says so (date, price, reason) until the next BUY, so the table never tells you to hold a position the model has exited. For alerts, choose "Once per bar close", or create one alert with "Any alert() function call": it fires BUY / BUY ½ / ADD / SELL only on a closed daily bar. During the trading day the NOW cell says "(intraday: final at the close)", because a signal on an unfinished candle can still disappear.

**Daily routine (after the close, buy or sell at the next open):** set one alert on each stock with "Any alert() function call". It fires only after the daily close and says "Act at the next open". Every other alert choice (BUY pullback, SELL / exit, ...) also fires only on a closed bar now. During the day, a marker on today's candle is faded and says "⏳ not final until the close": ignore it until the close. Round 26 test: buying and selling at the next open instead of the close made no difference (+0.1 to +0.8 pts a year). Do not use an intraday broker stop instead of the model's stop: the model sells on a daily CLOSE below the stop, and that is what was tested.

**RISK OFF / RISK ON (market stress, on by default):** while you hold a model position, ⛔ RISK OFF appears when SPY's 21-day volatility goes above 35% a year (Sep 2008, early 2009, Aug 2011, Mar 2020, Apr 2025); ✅ RISK ON when it drops back. Start no new positions until RISK ON; a BUY during RISK OFF is marked "RISK OFF: wait". Selling what you hold at the next open and buying back after RISK ON is optional: the Dec 2026 audit found it helped in 2008-09 but cost 0.2 to 2.1 pts a year in a 10-position portfolio since 2012 (`docs/AUDIT_2026-12.md`). The BUY / SELL markers themselves do not change.

**Tip: dividend adjustment.** The backtests use dividend-adjusted prices. TradingView daily charts are unadjusted by default, which changes the Wyckoff phase on about 5% of days (round 24). To see what the backtest saw, click the **ADJ** button at the bottom right of the chart (or Chart settings → Symbol → Adjust data for dividends).

## 1. Start with the "NOW" box

The **table** (top right) shows what to do **on the last candle**. Hover its **NOW** cell to see the full plan. An optional "NOW: …" label beside the last candle can be turned on (it is off by default). Hover any table cell to see its complete text. You can change these under Settings → Display:
- **NOW label on the chart:** Off / Compact / Full. Full shows the whole plan as text.
- **Table text size:** Tiny / Small / Normal.
- **Wrap table text after N characters:** a lower number makes the table narrower.
- **Table position.**

When there was a recent SC?, a **Bottom watch** row appears. The answer depends on whether you already own the stock:

```
NOW (26 Nov 2026): AVOID
Don't own it -> Do NOT buy (Wyckoff MARKDOWN)
Own it -> SELL: below the SMA 200 rule (119.61)   <- example numbers only
Wyckoff MARKDOWN (AVOID) | Score 50% | RSI14 35.2  RSI2 27.9
```

| NOW says | Don't own it | Own it |
|---|---|---|
| **BUY** | Buy at this close or the next open. Set the stop shown | Add more |
| **BUY ½** | Buy half a position now and the other half on the next ADD | Add more (up to one full position) |
| **ADD / BUY** | A fair first entry | Buy the second half. ADD only appears after a BUY ½: the model never holds more than one full position |
| **HOLD** | Wait for a dip (price shown), unless the phase is AVOID | Keep it. Sell if a daily close is below the stop. The SMA 200 rule (2% under it, or 2+ closes below it) is checked **only at the month-end close** (round 12) |
| **WAIT for pullback (setup armed)** | Buy when a close reaches the price shown, near the day's low | Keep it |
| **WAIT (no buy)** | Do nothing. The reason is shown | Keep it, no adding. Sell if it closes below the SMA 200 sell level |
| **EARLY BUY ⅓ / EARLY ZONE** | Optional: buy **1/3** of a normal position. Sell it if a close is below the base low shown | Hold. Add only on the MARKUP BUY / ADD |
| **AVOID** | Do **not** buy | Follow the "Own it" line: usually sell if below the SMA 200 rule, otherwise hold without adding |
| **SELL** | Do not buy | Sell at this close or the next open |

### WATCH level: the next buy trigger, before it happens

A dashed line ahead of the last candle (and the table row **WATCH (next buy)**) shows the price that would fire the **next** buy-type signal, and the volume to look for. It updates every day.

| Situation | WATCH shows | Volume |
|---|---|---|
| Holding (MARKUP) | ➕ ADD if a close is at or below the line (or RSI(2) ≤ 10), near the day's low, above the 50 SMA, at least 10 bars after the last buy | Any. Pullback results did not depend on volume |
| Setup armed | 🟢 BUY if a close is at or below the line (or RSI(2) ≤ 10). If no dip comes, ◐ BUY ½ after the bars shown | Any |
| Markdown after an SC? | 🌱 EARLY BUY ⅓ on a close above the 50 SMA (above **both** the 50 and 200 SMA once the 50 is below a falling 200) | **0.7×–2× the 50-day average** (shown in shares) |
| Markdown, no SC? yet | ⚓ SC? at a new 52-week low. The start of a bottom, **not a buy** | Over 2.5× average |
| Accumulation | 🚀 SOS on a close above the range high and the 200 SMA | 1.5× average or more |
| Distribution | Back to MARKUP above the range high | No minimum |
| Otherwise | 🔵 SETUP: the level or check still missing (200 SMA, market, quality / leader zone) | No minimum |

**Why the volume band for EARLY BUY, and no minimum for pullbacks?** Test on 814 US stocks, 2008-2026:
- **EARLY BUY:** on reclaim days with 0.7-2× normal volume, about **65%** were up after 12 months (median +13%). Below 0.7×: 63% (+11%). A **2× or bigger spike was weaker: 54-57% (+4-7%)**. These are often news gaps that fade. When volume is outside the band, the marker says "(low vol)" or "(vol spike: caution)". With a spike, consider waiting for a quiet retest of the 50 SMA.
- **Pullback BUY / ADD:** about 61-62% up after 6 months, whatever the volume. A volume minimum would only remove good signals.

Turn the WATCH line off, or change the band, under Settings → Display.

## 2. Wyckoff phases (coloured strip along the bottom)

| Phase | Colour | Meaning | Don't own it | Own it |
|---|---|---|---|---|
| 🟦 **ACCUMULATION** | Indigo | A base is forming after a fall | Wait. No buy yet | Hold; follow the model's stop / SMA 200 SELL. No adding until Markup |
| 🟩 **MARKUP** | Dark green | Uptrend. **The normal phase for BUY / ADD signals** (the optional EARLY BUY ⅓ appears at the end of Markdown) | Buy on the next BUY / BUY ½ | Hold. Add on ADD. Sell on SELL |
| 🟠 **DISTRIBUTION (avoid)** | Orange | Topping. Sellers are heavier than buyers | **Don't buy** | No adding. Follow the model: hold until its SELL. Selling on Distribution itself was tested and lost return |
| 🟥 **MARKDOWN (avoid)** | Crimson | Downtrend below a falling 200-day average, or a Sign of Weakness (close below the 40-bar low on heavy volume, even while the 200-day is still rising) | **Don't buy, not even dips** | You should be out already. If not, sell or use a tight stop |

## 3. Signals on the chart

Every signal has its own colour and icon. When several happen on one candle, each is a separate line in the label (with its icon), and the label takes the colour of the most important one: SELL first above the candle, BUY / ADD first below it.

| Marker | What it means | What to do |
|---|---|---|
| 🔵 **SETUP** (blue) | The stock passed all checks: quality score ≥ 65% (setting "Setup needs score ≥": you can change it any time; 50% gives more signals, including weaker ones) **or** it is a momentum leader ("SETUP leader"), core quality not in the stay-away zone (below 40%), uptrend, market (SPY) OK, and a Wyckoff phase that is not AVOID. **It is not a buy yet** | Get ready. Wait for BUY |
| 🟢 **BUY** (bright green) | A pullback happened during a SETUP: a weak day closing near its low | Buy. Use the stop in the hover text |
| 🟢 **BUY breakout** (bright green, **off by default**) | During a SETUP, the close was above the 52-week high on more than 2× normal volume. Turn it on under Settings → Pullback entry. It didn't improve results across all sectors | Buy. Use the stop in the hover text |
| ◐ **BUY ½** (lime) | No pullback came within 20 bars | Buy half now, the rest on ADD |
| ➕ **ADD breakout** (teal) | A new 52-week high on heavy volume while you hold a BUY ½ (only when the breakout option is on; off by default) | Buy the second half |
| ➕ **ADD** (teal) | A dip while the model holds a BUY ½ and the trend is still up. It never appears once the model holds a full position | Buy the second half, or make a first buy |
| ✖ **setup cancelled** (grey) | The setup was cancelled before a pullback came | Don't buy. Wait for a new SETUP |
| 🔴 **SELL STOP / TREND / SCORE** (red) | Exit. STOP = a close below the stop: the higher of the initial stop (3× ATR below the buy, at most 15% below) and the trailing stop (10× ATR under the highest close). If several reasons hit on the same day, all are shown, e.g. "SELL STOP+TREND". TREND = a close more than 2% below the 200-day average, or 2 closes in a row below it. SCORE = core business quality (profits, cash flow, share count, balance sheet, sales growth, Piotroski) below 40% for 5 closes in a row. It ignores price checks, because price weakness is already covered by STOP and TREND. The same measure drives the red "stay-away" background, AVOID in the table, and cancelling a SETUP. For ETFs and other stocks with LOW DATA (fewer than 6 of 12 business points) the SCORE exit is skipped. To use the old rule, set Settings → Exits → "quality measure" to "Total score" | Sell |

### Suggested size on BUY / BUY ½ / ADD (Dec 2026, information only)

A BUY, BUY ½ or ADD label may end with **size 60%** (chart: a second line; app: "BUY · size 60%"). Hover it for the reason.

- **Suggested size = a normal position × 2% ÷ ATR%**, never more than a normal position. ATR% = the 20-day average daily range as a % of the price. A stock that moves 4% a day gets 50%; one that moves 2% or less gets the full amount.
- **Why:** the trades that are bought high and sold at the stop are mostly volatile stocks (ATR above 2.7%: 35% of those entries lost 10% or more; below 1.8%: 2%). But the big winners come from the same stocks, so skipping them cost return in every test. A smaller size keeps the winners and makes each loss smaller.
- **What it does and does not do (round 29 test, 10 positions):** the worst fall was 1 to 10 pts smaller in 2019-2026 (e.g. −27% instead of −37%) and −28% instead of −44% on 1,286 fresh stocks. The yearly return was **1.2 to 3.9 pts lower**. It is a way to lose less in bad spells, not a way to earn more. Use it if the deeper falls would make you abandon the system.
- The hover text also shows how far the price is above the SMA 200 and flags "stretched" above +19% (more 10%+ losers there). This is information only: avoiding stretched entries lowered returns in the tests.
- **⚠ thin/cheap**: price under 5 or under 5M a day of trading value (50-day average). The tests left such stocks out; spreads and gaps are larger. Skip them or use a small amount.
- **What NOT to do, from the same tests:** don't tighten the stop, don't move it to break-even, don't sell after N days just because the trade is red, and don't wait for an extra "confirmation" day. Each of these lowered returns.
- **Judge the whole position:** a late ADD can lose while the position started at the BUY still makes money (TSM 2025-2026).
- Turn the marks off in Settings → Display → "Show suggested size on BUY / BUY ½ / ADD". The signals are the same either way.

### Wyckoff event markers (information only, never buy signals)

| Marker | Meaning |
|---|---|
| ⚓ **SC?** (navy) | Possible *Selling Climax*: huge volume (more than 2.5× normal) at a 52-week low, i.e. panic selling. Often the **start** of a base, but not a buy. Wait for **EARLY BUY ⅓** or the MARKUP BUY |
| 🌀 **Spring** (light blue) | Price dipped under the base and closed back inside. An early sign that sellers may be exhausted |
| 🚀 **SOS** (olive) | *Sign of Strength*: breakout above the base on heavy volume. Accumulation → Markup |
| 🟣 **BC?** (purple) | Possible *Buying Climax*: huge volume at a 52-week high. Often near a top. Don't chase |
| ⚠ **UT** (amber) | *Upthrust*: a failed breakout above a topping range. Don't buy |
| 🔻 **SOW** (brown) | *Sign of Weakness*: breakdown below the topping range on heavy volume. Distribution → Markdown. No adding; the model sells on its stop / SMA 200 rule |

### Catching the bottom: SC? → EARLY BUY ⅓ → MARKUP BUY (optional, off by default)

**Question:** should you buy the bottom at SC?, or wait for MARKUP?

**Test:** 40 large US stocks from 2006 to 2026, 167 SC? events. The results 12 months after each entry:

| Buy at | Median days after SC? | Price above SC low | Up after 12 months | Median 12-month return | Fell another 20%+ first |
|---|---|---|---|---|---|
| The SC? day | 0 | +2% | 69% | +15% | **41%** |
| Breakout over the bounce high | 15 | +14% | 60% | +8% | 35% |
| **🌱 EARLY BUY ⅓ (cyan): Markdown ends after an SC?** | 75 | +18% | **78%** | **+17.5%** | 23% |
| MARKUP | 164 | +21% | 71% | +16.5% | 19% |

The SC? low held (within 5%) only about **25%** of the time. Panic lows usually get undercut, so buying the SC? day means sitting through big further drops.

**EARLY BUY ⅓** fires when Markdown ends: the first close back above the 50-day average, within 250 bars of an SC?. It had the best results, at about the same price as MARKUP but months earlier.

How to use the three steps:
1. **SC?**: get ready, but don't buy. The NOW box says "Possible bottom forming" and shows the 50 SMA price to watch.
2. **EARLY BUY ⅓**: optional starter of **one-third** of a normal position. Stop: a daily close below the base low (the lowest low of the last 120 bars). The stop is wide (median about 25-28% below), which is why the position is only 1/3.
3. **MARKUP BUY / ADD**: buy the other 2/3.

**Off by default.** Turn it on under Settings → Wyckoff → "Show EARLY BUY ⅓". It never appears while the quality score is in the stay-away zone (below 40%). With it off, the cyan EARLY BUY labels, the EARLY BUY WATCH level and the "Bottom watch" row are hidden; after an SC? you simply wait for MARKUP and a SETUP → BUY. In Markdown the WATCH row then shows "Markdown ends (NOT a buy)": the close that ends Markdown (above the 50 SMA, or above both averages after a death cross with a falling 200). It is an extra marker only and does not change the BUY / SELL logic or the backtest strategy.

### Momentum leader

Fast-growing leaders such as TSM or NVDA look "expensive". They fail the value checks (earnings and FCF yield above 4%), asset growth (heavy investment) and low volatility, so their score stays near 50%. They still qualify for a SETUP when all three of these hold:
1. Their 12-month return (skipping the last month) beats SPY's.
2. Price is within 10% of the 52-week high.
3. The **core** quality checks (profits, cash flow, share count, balance sheet, sales growth, Piotroski) score at least 50%.

**Stay-valid zone (setting):** a pullback deep enough to trigger a BUY often drops the price more than 10% under the high, which used to cancel the setup of a leader (CAKE, Nov 2026). the **Leader zone %** box in the local app's chart toolbar (or Inputs → Quality score; TradingView: the input of the same name) keeps the leader route valid down to that % once a SETUP is armed, and for BUY / ADD. A new SETUP still needs the "within %" above. Default 10 = same as before; the larger of the two numbers applies. Backtests (round 25) found 15 or 20 roughly neutral, so it is your choice.

The table row **Momentum leader** shows Yes or No. Turn it off under Settings → Quality score → "Also allow momentum leaders".

The table row **Data coverage** shows how many of the 12 business points have data. Below 6 it says **LOW DATA**: the score rests on too few checks, so the quality gate and the quality exits are skipped and the price rules alone decide (ETFs, some foreign listings, new listings). Turn this off under Settings → Quality score → "Low data … price rules decide".

### Research score: removed (Dec 2026)

The S&P 500 research score (rounds 31-32) is no longer used by the app. It used to block BUY / BUY ½ / ADD when a stock
ranked in the bottom half of S&P 500 members ("score: no buy", "BLOCKED: research score"). You asked for it to go: the
signals now come only from the indicator's own rules, the same in the app and in TradingView. The study and its results
are kept for reference in `docs/SP500_SIGNAL_RESEARCH.md`.

### Missing data: nothing is assumed (local app, Dec 2026, round 33)

When a figure the score needs is missing, the app does **not** fill in a value. For each item it tries, in order:
1. the company's SEC filing, checking every standard name for that item (for example, lenders report revenue as
   "revenue, net of interest expense");
2. a value worked out from the same filing (gross profit = revenue − cost of revenue, total liabilities = assets −
   equity, EPS = net income ÷ diluted shares);
3. Yahoo Finance's annual statements for the same fiscal year (the table then shows **(Yahoo)** next to the value);
4. otherwise **n/a**: that check is left out of the score. It never counts as 0 and never as a pass.

- Before this, a missing debt figure counted as **zero debt** (RKT, a mortgage lender, showed "D/E 0" = safe), a
  missing capex figure made free cash flow equal operating cash flow, and Piotroski counted tests it could not
  compute as failed. Piotroski now shows "n/a" unless all nine tests can be computed.
- **Market regime:** if SPY data can't be downloaded, the app uses the S&P 500 index (^GSPC). If both are missing,
  the regime row says **UNKNOWN** and no new BUY fires (before, the regime was treated as ON).
- A share count that more than doubles or halves in a year gets a note ("merger or share-class change?"). The figure
  is the company's own, but it can reflect a restructuring rather than dilution (RKT in 2025).
- TradingView: the indicator uses TradingView's own figures (D/E, free cash flow, Altman Z, Piotroski) and already
  leaves out any that are missing, so nothing changes there. Scores can differ from the app when the sources differ.

## 4. Lines and levels

| On chart | Meaning |
|---|---|
| Red thick line, **SMA 200** (tag "SMA 200 (red, long-term)" at the right edge) | Long-term trend. Buy only above it. A **month-end** close more than 2% below it, or 2+ closes in a row below it at month-end, means sell (round 12: a mid-month dip that recovers no longer sells) |
| Orange thin line, **SMA 50** (tag "SMA 50 (orange)" at the right edge) | Medium-term trend. ADD and EARLY BUY need a close above it. When the two lines are within 2%, the tags split above and below and the orange tag says golden or death cross |
| Fuchsia line, **Stop** | Shown while holding: the higher of the initial stop and the 10× ATR trailing stop. A daily close below it means sell. Its label also shows the SMA 200 level that applies at the month-end close |
| Coloured dashed line, **WATCH** | The price that would fire the next buy-type signal (colour = that signal). See "WATCH level" above. Off under Settings → Display |
| **R1–R3** (red dashed) / **S1–S3** (green dashed) | Resistance and support from past swing highs and lows |
| Green / red boxes "Unfilled gap" | Price gaps not yet filled. They often act as support (green) or resistance (red) |

## 5. RSI

- **On the main chart:** RSI(14) and RSI(2) appear in the NOW box and the table.
- **Separate pane:** add `pine/lti_rsi_pane.pine` as a second indicator. It shows RSI(14) in purple, RSI(2) in grey, and a green background when RSI(2) ≤ 10 while price is above its 200-day average (the pullback buy zone).

How to read the two values:
- **RSI(14):**
  - Above 70: overbought, don't chase.
  - Below 30: oversold. Below the 200-day average, that is weakness, not a bargain.
  - Above 50: momentum is up.
- **RSI(2):** a short-term pullback gauge. A value of 10 or lower in an uptrend is the BUY timing.

### Round 12 changes (Nov 2026): month-end trend exit + follow-through day
- **Trend exit at month-end only.** The SMA 200 sell rule is checked only on the last trading day of the month. The stop line still sells on any day. Setting: *Exits → "Trend exit: check only on the last trading day of the month"*.
- **Follow-through day.** After SPY falls 7% or more from its 1-year closing high, a strong up day turns the market regime ON before SPY is back above its 200 SMA. The day must be rally day 4 or later, SPY must close up at least 1.25%, and volume must be higher than the day before. The table then shows "Market regime: ON (follow-through day <date>)". The regime turns OFF again if SPY closes below that rally low. Setting: *Market regime → "Regime back ON early on a follow-through day"*.
- Tested together on 1,124 stocks, 2012-2026: +1.0 to +2.4 pts a year on all 4 stock sets, with a similar or smaller drawdown. Details are in RESEARCH.md, round 12. Both can be switched off.

### Round 14 (Nov 2026): Index mode for ETFs
- On an **ETF or index chart** (e.g. QQQ, SPY, VTI, XLK), the indicator now switches to **Index mode** automatically. The table shows the row "Index mode: ON".
- Only one rule decides, and only on the **last trading day of each month**:
  - month-end close **above** the 10-month level → **BUY** (full position);
  - month-end close **below** it → **SELL** (shown as "SELL 10-MONTH").
- The 10-month level is drawn as a **light-blue step line**. It changes once a month. Nothing happens between month-ends: no stops, no pullback buys, no quality, market or Wyckoff checks.
- Why: tested on 34 ETFs from 2008 to 2026, the stock rules sold dips that recovered and bought back late. The 10-month rule earned about 1.6-2.5 pts a year more, with a better risk-adjusted result.
- Be aware: **plain buy & hold still earned the most** on ETFs (about 2.5 pts a year more). The 10-month rule's benefit is a much smaller worst drop: about −31% to −35%, against −52% to −61% for buy & hold.
- Setting: *Quality score → "Index mode: 10-month average rule"*: Auto (ETFs) / On / Off.

## 6. Important

- **Built for stocks.** ETFs get Index mode (see above). **3× leveraged ETFs like SOXL** lose value over time in choppy markets; no rule here fixes that.
- Signals are judged on the **daily close**. Act at the close or the next open, not intraday.
- This is a rules-based tool, not advice. Check `docs/RESEARCH.md` for the evidence and backtest the strategy version on your own list.


## Sorting the watchlist
In the Watchlist tab, click a column heading: **Symbol, Price, Day, Now, Phase or Score**. First click sorts best/A first (for Price, Day and Score: biggest first; for Now: BUY, ADD, EARLY BUY, setup armed, HOLD, WAIT, AVOID, SELL). Second click reverses it. Third click returns to your own order. Symbols with no data yet always stay at the bottom. Sorting works inside each group, and the app remembers your choice.

In the watchlist, any **BUY, ADD or EARLY BUY** is shown as a glowing purple chip on a purple-tinted row. No other signal uses purple, so it stands out even when HOLD (green) sits next to it.
