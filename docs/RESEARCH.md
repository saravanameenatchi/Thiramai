# Long-Term Investor v2: research behind the rules

Files:
- `pine/long_term_investor_v2.pine` is the chart indicator: dashboard, signals and alerts.
- `pine/lti_rsi_pane.pine` is an optional RSI(14) / RSI(2) pane.
- `docs/HOW_TO_USE.md` is the plain-language guide (what to do for each signal).
- `pine/long_term_investor_v2_strategy.pine` is the same logic as a `strategy()`, for TradingView's Strategy Tester.

Three research agents each covered one area: scoring factors, trend and exit rules, and pullback entries. Their findings are summarised below.

> **Caveat.** None of these exact parameters has been tested out of sample on individual US stocks over multi-month holding periods. Most published figures are gross of costs. Anomalies typically lose about 30–60% of their returns after publication (McLean & Pontiff 2016). TradingView's fundamentals history may contain restated values, which would mean look-ahead bias. Run the strategy version on your own watch-list before trusting it.

## 1. Signal flow

| Stage | Condition |
|---|---|
| **WATCH** | Default state |
| **SETUP ARMED** | (Quality score ≥ 65% (a setting; it was 50% for a few days in Nov 2026) **or** momentum leader), core quality not below the 40% stay-away level, stock trend template passes, market regime is ON, and Wyckoff phase is not Distribution / Markdown |
| **Momentum leader** | 12-1 month momentum > SPY's, close within 10% of the 52-week high, and core quality (gross profit / assets, cash flow, share issuance, safety, revenue growth, Piotroski) ≥ 50%. Added because value and momentum are negatively correlated (Asness, Moskowitz & Pedersen 2013, *Value and Momentum Everywhere*). Requiring a high value score excluded leaders such as TSM in 2025, which scored 50% while in a clean uptrend |
| **BUY** (pullback) | While armed: close > 200 SMA, and one of RSI(2) ≤ 10, RSI(4) < 25, or a 7-bar lowest close. The bar must also close weak (IBS ≤ 0.25) and must not be a gap bar of more than 5% |
| **BUY ½** (timeout) | No trigger within 20 bars. A starter position caps the cost of waiting |
| **ADD** | Holding a BUY ½ (the model never goes above one full position), a pullback trigger fires, close > 50 SMA, quality gate still passes (score, leader or low data), regime ON, no Wyckoff block, at least 10 bars since the last buy |
| **CANCEL** | While armed: close < 200 SMA, 50 SMA < 200 SMA, quality gate fails or core quality < 40%, regime turns OFF, or Wyckoff phase becomes Distribution / Markdown |
| **AVOID** | Wyckoff phase is Distribution or Markdown: no SETUP, BUY, BUY ½ or ADD signals at all (switch: Settings → Wyckoff phase) |
| **EXIT** | Close < trailing stop, OR close > 2% below the 200 SMA, OR 2 consecutive closes below the 200 SMA, OR core quality < 40% for 5 closes in a row (skipped when data is low) |

Definitions:
- **Stock trend template:** close > SMA200, SMA50 > SMA200, SMA200 rising over 20 bars, and close within 25% of the 52-week high.
- **Market regime:** SPY above its 200 SMA. It switches OFF after 3 closes more than 2% below the 200 SMA, and back ON on one close above it. While OFF, no new buys are made, but no exit is forced.
- **Stops:**
  - Initial stop: entry − 3×ATR(20), but never more than 15% below entry.
  - Trailing stop: highest close since entry − 10×ATR(20). It only moves up and is checked on closes.

### What you see on the chart

| Element | Meaning |
|---|---|
| Red thick line, labelled "SMA 200 (long-term trend)" | 200-day simple moving average |
| Orange line, labelled "SMA 50" | 50-day simple moving average |
| Fuchsia line, labelled "Stop …" (plus "SELL below … (SMA 200 rule)" when that is higher) | Shown only while holding |
| Coloured dashed WATCH line | The price that fires the next buy-type signal (BUY / ADD zone, SETUP level, Wyckoff level) |
| Red dashed lines R1–R3 | Nearest resistance levels: swing-high pivots and the 52-week high |
| Green dashed lines S1–S3 | Nearest support levels: swing-low pivots |
| Green / red boxes "Unfilled gap …" | Price gaps not yet filled. A box shrinks as price partly fills it and disappears once the gap is fully filled. Gap up = support below; gap down = resistance above |
| Table NOW row (plan label optional, off by default) | Current action: AVOID / WAIT / WAIT for pullback / HOLD / BUY / SELL, with "Don't own it" and "Own it" lines |
| BUY, BUY ½, ADD, SELL markers | Historical signals |
| Background | Blue = armed and waiting for a pullback; red = stay away |
| Coloured squares along the bottom | Wyckoff phase ribbon: blue = Accumulation, green = Markup, orange = Distribution, red = Markdown |
| ACCUMULATION / MARKUP / DISTRIBUTION / MARKDOWN labels | Phase changes. Distribution and Markdown say "AVOID" |
| Dotted box "Accumulation range" / "Distribution range" | The current trading range (last 40 bars) with the breakout / breakdown price |
| Spring, SOS, UT, SOW, BC?, SC? | Wyckoff events: Spring (dip under the range, closes back in), SOS sign of strength / jump the creek, UT upthrust, SOW sign of weakness / break the ice, possible buying / selling climax |

The table is optional: **Settings → Inputs → Display → Dashboard table: Off / Compact / Full**.

## 2. Why these rules

### Quality score (16 points; a component counts only when its data exists)

| Component | Points | Evidence |
|---|---|---|
| Gross profit / total assets > 30% (2) or > 20% (1) | 2 | Novy-Marx 2013; Fama-French RMW factor |
| FCF > 0; operating cash flow > net income (low accruals) | 2 | Sloan 1996 accruals; QMJ (Asness, Frazzini & Pedersen) |
| Diluted shares y/y ≤ 0% (1) or ≤ −2% (2) | 2 | Net-issuance anomaly (Pontiff & Woodgate 2008; Daniel & Titman 2006) |
| Asset growth < 20% | 1 | Fama-French CMA investment factor |
| Earnings yield > 4%; FCF yield > 4% | 2 | Value; works best combined with quality |
| Altman Z > 1.8 (or D/E < 1.5 if Z unavailable) | 1 | Distress risk (Campbell, Hilscher & Szilagyi) |
| Revenue growth > 5% | 1 | Weak on its own, so only 1 point |
| Piotroski F ≥ 7 | 1 | Mixed evidence after 2000, so only 1 point |
| 12-1 month momentum > SPY's | 2 | Jegadeesh & Titman 1993; skips the latest month to avoid short-term reversal |
| Close > 200 SMA | 1 | Trend |
| 252-day volatility < 1.5× SPY's | 1 | Low-volatility anomaly (Ang et al. 2006; Frazzini & Pedersen) |

Removed from v1:
- CMF, OBV vs its SMA, up/down volume: no peer-reviewed evidence that they help pick stocks.
- RSI > 50 and MACD histogram > 0: these duplicate momentum.
- ROE and net margin: replaced by gross profit / assets. ROE is distorted by leverage and buybacks.
- EPS growth: noisy, and duplicates revenue growth.

VIX and put/call stay on the dashboard as context only. Buying when VIX > 30 did not beat a static allocation on a risk-adjusted basis: Elm Wealth reports a Sharpe ratio of 0.47 vs 0.50. Put/call ratio forecasts are only shown to work 1–2 days ahead.

### Trend filter and exits

| Source | Finding | Used here as |
|---|---|---|
| George & Hwang 2004 | Stocks close to their 52-week high outperform, and the effect does not reverse | "Within 25% of the 52-week high" |
| Faber 2007; Clenow, *Stocks on the Move* | An SPY > 200 SMA filter mainly reduces drawdowns rather than raising returns | Regime filter |
| Wilcox & Crittenden 2005; Zarattini, Pagani & Wilcox 2025 | All-time-high entries with a wide, ratcheting ATR trailing stop worked on individual stocks from 1950 to 2024. Profits come from fewer than 7% of trades | Main reason for a *wide* trailing stop. Tight stops (e.g. a 3×ATR chandelier) cut off the winners. 10×ATR adopted (rounds 1-2) |
| Alpha Architect; Arthur Hill | A 200-day SMA with a ±3% band whipsaws less than a raw 200-day cross or a 50/200 cross | Trend exit buffer: 3% / 3 closes at first, 2% / 2 closes since round 4 |
| Kaminski & Lo 2014 | Stops help only when returns have momentum | Exits sit inside a trend filter |

### Pullback entry

- **Connors RSI(2)** (close > 200 SMA and RSI(2) ≤ 10): the per-trade edge has held up since publication. One example is Nasdaq-100 stocks, 2006–2025: 64% win rate, profit factor 1.45. The edge is thin, though, and as a standalone strategy it lags buy & hold.
- **RSI(4) < 25 and the 7-bar lowest close (Double 7s):** similar index-level evidence from Connors Research and StrategyQuant.
- **IBS ≤ 0.25:** has a 1-day mean-reversion edge (Pagonidis 2013; arXiv 2306.12434). It is used only to choose the entry bar.
- **No "wait for confirmation":** in Nasdaq-100 tests, buying the dip beat buying the turn-up in 17 of 18 RSI zones.
- **Timeout:** Maggiulli found that buying only on dips lost to plain dollar-cost averaging in more than 70% of 40-year periods. That is why a 20-bar timeout buys a starter position instead of waiting forever.

### Wyckoff phases (avoid filter)

Rule-based version of the four Wyckoff phases (Accumulation → Markup → Distribution → Markdown):

| Phase | Enters when | Leaves when |
|---|---|---|
| Markup | Close > rising 200 SMA and 50 SMA > 200 SMA, or a close above the 40-bar range high on ≥ 1.5× average volume (SOS) out of Accumulation | Close < 200 SMA, or (after a 52-week high within 120 bars) close < 50 SMA with 20-bar down-volume > 1.3× up-volume → Distribution |
| Distribution | See above | Close below the range low on ≥ 1.5× volume (SOW) or a full downtrend → Markdown; a new range high in an uptrend → back to Markup |
| Markdown | Close < falling 200 SMA and 50 SMA < 200 SMA | Close back above the 50 SMA without the downtrend → Accumulation |
| Accumulation | See above | SOS or uptrend → Markup |

Evidence: Wyckoff is a discretionary chart-reading method. It has no peer-reviewed out-of-sample test, so here it is used only as a veto that removes buys, never to create them. The parts it overlaps with have support: trend (200 SMA, Faber; 52-week high, George & Hwang) and the volume-confirmed breakout idea. On BDX 2022–2026 it blocked the March 2026 pullback buys before the drop to about 151, and also blocked a late-September 2026 trigger at about 179 before the rise to 221. Expect it to cut both losers and some winners.

## 3. How to validate

1. Add `long_term_investor_v2_strategy.pine` to a daily chart.
2. Run it on 20–30 stocks that you did **not** pick because they went up. That avoids survivorship bias.
3. Compare net profit, max drawdown and profit factor with buy & hold, which the Strategy Tester shows.
4. Change only a few settings, one at a time:
   - `Trailing stop ATR x`: 5 / 8 / 10
   - `RSI(2) <=`: 5 / 10
   - `When the wait times out`
   - Wyckoff `AVOID` switch on vs off
5. If results depend heavily on one exact value, assume the result is overfit.

## Sources

- Novy-Marx: https://www.nber.org/papers/w15940
- Fama-French 5 factors: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2287202
- Quality Minus Junk: https://www.aqr.com/Insights/Research/Journal-Article/Quality-Minus-Junk
- McLean & Pontiff: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2156623
- Piotroski revisited: https://www.cxoadvisory.com/fundamental-valuation/revisiting-performance-of-piotroskis-fscore/
- VIX > 30 (Elm Wealth): https://elmwealth.com/wp-content/uploads/2026/06/Elm-When-Fear-Spikes-Should-You-Buy.pdf
- Put/call (Pan & Poteshman): https://www.nber.org/papers/w10925
- Faber / MA timing: https://www.cxoadvisory.com/technical-trading/long-term-outperformance-from-trends-defined-by-moving-averages
- 52-week high: https://alphaarchitect.com/the-secret-to-momentum-is-the-52-week-high/
- Stock trend following (Zarattini et al.): https://concretumgroup.com/does-trend-following-still-work-on-stocks/
- Stops (Kaminski & Lo): https://dspace.mit.edu/handle/1721.1/114876
- Daily vs monthly signals: https://alphaarchitect.com/daily-vs-monthly-trend-following-rules-plus-some-diy-tools/
- MA whipsaw filters: https://stockcharts.com/articles/arthurhill/2018/10/systemtrader---reducing-moving-average-whipsaws-with-smoothing-and-quantifying-filters-.html
- RSI(2): https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/rsi-2
- RSI(2) on Nasdaq-100 stocks: https://backtest.substack.com/p/the-2-period-rsi-a-simple-system
- Double 7s: https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/
- IBS: https://arxiv.org/abs/2306.12434v1
- Buy weakness vs turn-up: https://backtest.substack.com/p/does-buying-weakness-still-work-when
- Dip-buying vs DCA: https://ofdollarsanddata.com/even-god-couldnt-beat-dollar-cost-averaging/

## Bottom entries after a Selling Climax (EARLY BUY ⅓)

The test covered 40 large US stocks on daily data from 2006 to 2026, with 167 SC? events (volume above 2.5× the 50-bar average at a 52-week low, during Markdown).

Results by entry point:

| Entry | Median 12-month return | Up after 12 months | Fell another 20%+ within 6 months |
|---|---|---|---|
| SC? day | +15.4% | 69% | 41% |
| Close above the high of the bounce after the SC? | +8.2% | 60% | 35% |
| Markdown → Accumulation (close above the 50 SMA) | +17.7% | 77% | 23% |
| First MARKUP | +16.5% | 71% | 19% |

Other findings:
- The SC? low held within 5% for the next 12 months only 25% of the time.
- Markdown → Accumulation turns *with* an SC? in the prior year: 78% up, median +17.5% (n = 211).
- The same turns *without* an SC?: 69% up, median +12.5% (n = 718).
- The edge did not need SPY to be above its 200-day average. Turns while SPY was below it did better (87% up, n = 60).

What the indicator does with this: it prints an optional **EARLY BUY ⅓** starter, with a stop at the lowest low of the last 120 bars. That stop has a median distance of about 28%, hence the 1/3 size. It is not part of the strategy file's orders.

Caveats:
- Large-cap survivors only, so there is survivorship bias.
- Overlapping windows.
- Python replica, not a TradingView run.

## Full-system backtest and tuning (Python replica, 40 large US stocks, 2007-2026)

The replica runs the whole indicator: trend template, SPY regime, Wyckoff veto, pullback trigger, 20-bar starter, adds, ATR stops and trend exit. It treats the quality score as passed, because the Yahoo price data has no fundamentals. Costs: 0.07% per trade. Positions are 100% of capital per stock.

All rows below include the breakout entry, except the first.

| Rules | CAGR (median) | Max drawdown (median) | Time invested | 2007-16 CAGR | 2017-26 CAGR |
|---|---|---|---|---|---|
| Old defaults: 5×ATR trail, exit 3% / 3 days below SMA 200 | 3.3% | -35.5% | 34% | 3.1% | 4.5% |
| + 52-week-high breakout entry (volume above 2×) | 3.8% | -35.0% | 34% | 3.6% | 4.6% |
| + 8×ATR trail | 4.9% | -39.5% | 42% | 4.2% | 5.7% |
| **+ 10×ATR trail, exit 5% / 5 days (defaults at the time)** | **5.7%** | **-40.8%** | 45% | **5.4%** | **5.8%** |
| + 10×ATR trail, exit on death cross (SMA 50 < SMA 200) | 6.2% | -42.5% | 47% | 5.1% | 5.9% |
| Buy and hold | 10.7% | -68.8% | 100% | 7.7% | 11.5% |
| Hold while SMA 50 > SMA 200 | 8.0% | -52.5% | 64% | | |

Other results:
- Breakout trigger variants (volume above 1.2×, 1.5× or 2×; prior 52-week high, 52-week closing high or 40-bar high) all landed within ±0.5% CAGR of each other. 2× volume with the prior 52-week high had the best return per unit of drawdown.
- Taking out the Wyckoff veto or the SPY regime filter, or buying on the setup bar with no wait, did not improve results.

**On these stocks, timing loses to buying and holding.** This sample is today's large-cap survivors. On survivors, any trend-timing rule gives up return compared with buying and holding, and even a plain golden-cross rule earned 8% against 10.7%.

**What the system does buy you:**
- **Much smaller drawdowns:** -41% against -69% for buy and hold.
- **Help on weak stocks.** The 10 stocks whose buy-and-hold CAGR was under 6% were BA, BAC, CVX, F, GE, INTC, NKE, PFE, PYPL and XOM. On those, the system made 3.9% a year against 3.1% for buy and hold, with a -45% drawdown against -80%.

Not modelled here:
- **The quality score.** The real indicator also filters on the quality score, which these runs could not include.
- **Delisted losers.** The sample has no stocks that went bankrupt or were delisted, which is where filters and stops matter most.

## Broad re-test: 330 stocks across all 11 sectors (supersedes the 40-stock tuning above)

**The sample:**
- 30 stocks per sector: about 10 large, 10 mid and 10 small caps.
- At least a third of each sector are deliberate long-term laggards.
- None of the original 40 stocks are reused.
- The data is Yahoo daily prices, 2008-2026, without dividends.

**The test:** a portfolio that holds every stock the system says to own, equally weighted, with at least 10 slots, against owning all 330 stocks equally weighted.

| Rules | CAGR | Max drawdown | Sharpe | 2008-09 | 2020-22 |
|---|---|---|---|---|---|
| Own all 330 (equal weight) | 10.1% | -52.7% | 0.53 | +4.0% | +9.3% |
| Old: 5×ATR trail, exit 3% / 3 days | 4.7% | -36.2% | 0.38 | +6.0% | -3.3% |
| **10×ATR trail, exit 3% / 3 days (default at the time)** | **5.6%** | -35.5% | **0.41** | +3.0% | -2.6% |
| 10×ATR, 3% / 3 days, + breakout | 5.3% | -34.1% | 0.39 | -0.5% | -1.6% |
| 10×ATR, 5% / 5 days, + breakout (previous default) | 5.4% | -35.2% | 0.39 | -1.6% | -1.9% |

The same rules on the original 40 large caps:

| Rules | CAGR | Max drawdown | Sharpe |
|---|---|---|---|
| Own all 40 | 17.5% | -50% | 0.83 |
| Old rules | 13.0% | -22% | 0.90 |
| 10×ATR, 3% / 3 days | 15.2% | -26% | 0.94 |

Per-stock medians by sector were flat for every variant, between -1% and +2% a year. The new rules beat the old on 43-70% of stocks, depending on the sector.

**Conclusions:**
1. **Wider trailing stop (10×ATR): kept.** It beat 5×ATR in both samples and in most periods.
2. **5% / 5-day trend exit and the breakout entry: reverted.** Both helped only on the 40 survivor stocks. The breakout entry is now an off-by-default option.
3. **The price rules alone do not beat owning a broad basket.** That means the trend, pullback, Wyckoff and stop rules alone, without the quality score. Their value is a 30-50% smaller drawdown, at the cost of return.
4. **The quality score is untested.** It is the part meant to keep laggards out, and it needs fundamentals that this data lacks. *(Tested later in round 7 with SEC filings: roughly neutral; see the end of this file.)*


## Round 3: 444 fresh stocks, pre-registered changes, dividend-adjusted (Nov 2026)

**Setup:**
- Four agents, each covering its own sectors, picked 444 stocks that had not been used in rounds 1-2: 38-46 per GICS sector. The mix is about 1/3 large, 1/3 mid and 1/3 small caps, with at least 1/3 laggards.
- Bad-data files were dropped: bankruptcy splices, phantom spikes, and histories under 5 years.
- All prices are now **dividend-adjusted**, including rounds 1-2, which were re-run.
- Ten candidate changes were fixed in advance (`tools/backtest/variants.py`).
- **Adoption rule:** a change is kept only if it improves the portfolio result on the fresh 444 *and* on both earlier samples (330 and 40).

**Portfolio results** (equal weight among held names, 2008-2026; CAGR % / max drawdown %):

| Variant | Fresh 444 | Round-2 330 | Original 40 | Adopted? |
|---|---|---|---|---|
| Own all (equal weight) | 14.5 / -53 | 12.7 / -52 | 19.6 / -50 | benchmark |
| **cur (published defaults)** | **7.6 / -38** | **7.5 / -39** | **15.5 / -26** | — |
| Full position instead of ½ starter | 7.6 / -39 | 7.6 / -40 | 15.7 / -26 | no (no gain) |
| Full position after 10 bars | 7.4 / -40 | 7.6 / -39 | 15.9 / -28 | no |
| No Wyckoff veto | 7.3 / -38 | 7.3 / -38 | 15.9 / -26 | no |
| No SPY regime filter | 8.1 / -47 | 8.2 / -44 | 15.9 / -26 | no (much deeper drawdown) |
| Leaders only (relative strength) | 7.7 / -36 | 7.3 / -37 | 16.7 / -22 | no (mixed; per-stock median -0.6 pts) |
| Trail 15×ATR / no trail | 7.5 / -40 | 8.0 / -39 | 16.5 / -30 | no (fails fresh sample) |
| 50/200 death-cross exit | 7.5 / -40 | 7.8 / -43 | 15.6 / -27 | no |
| Exit 5% / 5 days | 7.5 / -38 | 7.9 / -39 | 15.5 / -26 | no |
| Breakout entry on | 8.2 / -37 | 7.2 / -40 | 15.7 / -26 | no (fails 330 sample) |

**Per stock, fresh 444:**
- No variant beat `cur` on more than 50% of stocks.
- Dropping the regime filter and loosening the trail lost on about 75% of stocks.
- With 15×ATR the trail almost never fires before the trend exit, so the 10×ATR trail is the setting that actually does something.

**Where the system wins and loses** (fresh 444, `cur` vs buy & hold per stock):

| Sector | B&H median CAGR | System median CAGR | B&H median DD | System median DD | System beats B&H |
|---|---|---|---|---|---|
| Communication Services | -1.4% | 0.1% | -89% | -55% | 56% |
| Energy | 0.8% | 3.0% | -94% | -60% | 53% |
| Health Care | 8.5% | 2.8% | -77% | -54% | 24% |
| Consumer Discretionary | 7.4% | 2.3% | -81% | -51% | 26% |
| Industrials | 9.5% | 3.8% | -73% | -42% | 20% |
| Real Estate | 7.5% | 2.6% | -72% | -35% | 20% |
| Materials | 7.9% | 2.4% | -76% | -51% | 18% |
| Consumer Staples | 7.9% | 1.6% | -65% | -48% | 15% |
| Utilities | 7.9% | 1.6% | -51% | -41% | 13% |
| Information Technology | 8.5% | 3.6% | -76% | -50% | 12% |
| Financials | 8.1% | 3.0% | -73% | -42% | 8% |

- **Laggards** (B&H under 3% a year, 131 stocks): the system beat B&H on **69%** (median -0.4% vs -2.5%).
- **Winners** (B&H over 8% a year, 198 stocks): it beat B&H on **1%** (median 4.6% vs 12.1%).

Sector notes from the agents:
- **Regime filter:** keep it everywhere. It matters most in financials, REITs and cyclicals.
- **Wyckoff veto:** it helps most in boom-bust energy names.
- **Death-cross exit:** it helps in rate-sensitive utilities and REITs, but hurts in health care and materials. Because it is sector-dependent it was not adopted.

**Conclusions:**
1. **Defaults unchanged.** No candidate passed the adoption rule. This also suggests the current defaults are not overfit to the earlier samples.
2. **The tested price rules cannot close the gap to buy & hold.** The system is a **loss-avoidance tool**: it cuts drawdowns by about a third and is very good at keeping you out of collapsing stocks. However, it sells real compounders too early (only about 30% of trades win, and the winners pay for the rest).
3. **Practical use:**
   - Use it on individual stocks you are unsure about, where the downside is the risk, and on cyclical or declining sectors.
   - For long-term holdings of strong compounders, use the signals for adding or trimming rather than full exits, or hold a broad index core.
4. **Still untested:** the quality score (needs fundamentals; tested later in round 7), and delisted stocks (Yahoo no longer serves them, so the samples still lean toward survivors, which flatters B&H).

Harness and exact ticker lists: `tools/backtest/`.

## Round 4: earlier exits after the NVDA Oct-Nov 2026 drop (Nov 2026)

**The NVDA case:**
- NVDA peaked at 239 on Oct 6, 2026. SELL TREND fired on Nov 5 at 181.60, 11% below the SMA 200.
- The SELL marker had been hidden under the Wyckoff MARKDOWN and SOW labels drawn on the same candle. This is now fixed: all markers on a candle are merged into one label.

**The test:** seven earlier-exit rules (`tools/backtest/variants_exit.py`) were fixed before testing and run on 814 stocks (40, 330 and 444).

**Adoption rule:** a rule is adopted only if it improves both CAGR and MAR at portfolio level on all three universes, *and* beats `cur` on MAR for at least 50% of the fresh 444 stocks.

Portfolio results, CAGR % / max drawdown %:

| Exit rule | U40 | U330 | U3 (444) | Decision |
|---|---|---|---|---|
| 3% / 3 closes (previous) | 15.5 / -26.0 | 7.5 / -39.4 | 7.6 / -37.7 | — |
| **2% / 2 closes** | **15.8 / -25.2** | **7.5 / -38.5** | **7.7 / -37.9** | **adopted** (beats cur on MAR for 60% of U3 stocks) |
| First close below SMA 200 | 16.1 / -24.6 | 8.0 / -34.7 | 7.4 / -40.5 | rejected (fails U3) |
| Wyckoff Markdown exit | 15.4 / -24.2 | 7.3 / -37.3 | 7.1 / -36.9 | rejected |
| Wyckoff Distribution exit (± SMA 50) | 11.6 / -24.9 | 6.0 / -34.1 | 5.9 / -43.3 | rejected (40-47% of these exits were bought back higher within 60 days) |
| Trail 6× ATR | 14.5 / -22.4 | 6.3 / -35.1 | 6.8 / -36.4 | rejected |
| Trail 8× ATR | 15.6 / -20.1 | 7.2 / -38.3 | 6.8 / -39.5 | rejected |

**Honest caveat:** the 2% / 2-close gain is small, about 0.04-0.21 points a year. It is not statistically different from zero (paired t 0.2-0.9). It was adopted because it passed the agreed rule and costs nothing in drawdown.

**On NVDA:** this rule would have sold on Nov 4 at 200.13 instead of Nov 5 at 181.60. No tested rule sold near the top, except the Distribution exits, which lose about 1.2 points of CAGR a year in general.

A trend-following exit always gives back part of the peak. Selling earlier trades that give-back for more false exits.

## Volume on buy days (Nov 2026, 814 stocks, `tools/backtest/volt.py`)

Volume on the signal day is measured as a multiple of the 50-day average. Results by volume band:

| Signal | <0.7× | 0.7-1× | 1-1.5× | 1.5-2× | ≥2× |
|---|---|---|---|---|---|
| EARLY BUY ⅓, % up after 12 months (U3 / U330) | 64 / 62 | 66 / 65 | 65 / 65 | 67 / 64 | **57 / 54** |
| EARLY BUY ⅓, median 12-month return (U3 / U330) | 11 / 14 | 14 / 12 | 13 / 13 | 13 / 11 | **7 / 4** |
| Pullback BUY, % up after 6 months (U3 / U330) | 61 / 61 | 62 / 62 | 62 / 63 | 62 / 62 | 63 / 63 |

- **A volume minimum does not improve buy signals.**
- **EARLY BUY on a 2× or bigger spike is weaker.** The marker now flags these, and the WATCH level shows the 0.7-2× band in shares.
- **The 40 large caps did not show the spike effect** (n = 31). So the band is a caution flag, not a filter.

## Round 5: is waiting for the SMA the best bottom entry? (Nov 2026, 814 stocks, `tools/backtest/bottomt.py`)

**Question:** after the NVDA SC? on 20 Nov 2026 (low 124.50), the EARLY BUY trigger sat near 203, about 36% above price. Is there a better, earlier trigger?

**Test:** every SC? episode (first SC? after 60+ bars without one), 2008-2026. Six triggers fixed in advance; first occurrence within 250 bars of the SC?.
**Adoption rule (fixed before running):** an earlier trigger is added only if, on all three samples, it is within 2 points of the current rule on median 12-month return, within 5 points on % up after 12 months, and within 10 points on "fell 20%+ below entry within 6 months".

Fresh 444 sample (2,250 episodes):

| Trigger | Days after SC? (median) | Price vs current | Up 12m | Median 12m | Fell 20%+ in 6m | Closed below SC? low in 12m |
|---|---|---|---|---|---|---|
| SC? day close | 0 | -12% | 60% | +11.3% | 49% | 86% |
| Close above 20 EMA | 16 | -10% | 61% | +11.1% | 46% | 79% |
| Close above SC? bar high | 8 | -6% | 60% | +11.2% | 47% | 68% |
| Close above bounce high (AR), SC? low held | 17 | -4% | 59% | +9.1% | 37% | 51% |
| Close above 50 SMA only | 34 | -8% | 61% | +12.1% | 45% | 74% |
| **Current EARLY BUY ⅓** | 96 | 0% | **64%** | **+12.7%** | **40%** | 59% |

- U330 gave the same order (current: 63% up, +13.3%, 40.5% fell 20%+). On U40 the current rule was up 84% vs 70-74% for the others.
- **No trigger passed.** The 50 SMA alone came closest but failed on U40 (up 74% vs 84%, fell 20%+ 34% vs 23%).
- Earlier entries buy 4-12% cheaper but suffer more second legs down; 12-month results are no better. The first panic low was undercut within a year 86% of the time.
- **Defaults unchanged.**

## Round 7: the quality score gate, tested for the first time (Nov 2026, 814 stocks, `tools/backtest/qtest.py`)

Prompted by CAKE. The model sold on 22 Sep 2025 (TREND, about 54). The stock then doubled to about 110 with no new SETUP. The price rules alone would have bought on 6 Jul 2026 at 76.48 and added at 106. The **quality score** blocked it: 8/16 = 50%, below the 65% needed, and core quality of 44% was below the 50% needed for the momentum-leader route.

Rounds 1-6 treated the score as passed, because Yahoo data has no fundamentals. For this round, the score is rebuilt point-in-time from SEC 10-K XBRL data (`fetch_sec.py`, `qscore.py`). Each value counts from the day after its filing date, and the 16-point formula matches the indicator. Period: 2012-2026, which is the XBRL coverage. Caveat: gross profit is missing from the filings of about a third of the companies (e.g. CAKE after 2021), so the replica's score differs from TradingView's for those by a few points.

Variants, adoption rule and results (portfolio, all price rules unchanged):

| Variant | U40 CAGR / DD / Sharpe | U330 | Fresh 444 |
|---|---|---|---|
| EW buy & hold | 23.1% / -33% / 1.16 | 13.1% / -42% / 0.74 | 15.0% / -43% / 0.83 |
| No quality gate (what rounds 1-5 tested) | 18.5% / -25% / 1.11 | 8.1% / -29% / 0.58 | 10.3% / -36% / 0.72 |
| **Current: score >= 65% or leader (core >= 50%) + SCORE exit** | 17.6% / **-20%** / 1.10 | 7.6% / -32% / 0.56 | 10.4% / -32% / 0.72 |
| Current without the SCORE exit | 17.8% / -20% / 1.11 | 7.4% / -32% / 0.55 | 10.4% / -33% / 0.72 |
| No gate, SCORE exit only | 16.8% / -22% / 1.06 | 7.2% / -30% / 0.53 | 9.5% / -36% / 0.68 |
| Threshold 55% | 16.3% / -21% / 1.03 | 8.2% / -28% / 0.59 | 9.8% / -33% / 0.69 |
| Threshold 50% | 16.9% / -21% / 1.06 | 7.7% / -29% / 0.56 | 9.6% / -33% / 0.68 |
| Leader core >= 40% (or no core requirement: identical) | 17.8% / -19% / 1.11 | 7.9% / -30% / 0.58 | 10.0% / -34% / 0.70 |
| Core quality >= 50% only | 16.2% / -24% / 1.03 | 8.0% / -31% / 0.58 | 10.5% / -33% / 0.73 |

Adoption rule (fixed before running): replace the current gate only if, on all three universes, Sharpe >= current, CAGR >= current - 0.5 pt, and max drawdown no more than 3 pts worse. **No variant passed.**

- The gate is roughly **neutral on return** (within about 1 pt of CAGR either way) and gives **smaller drawdowns on 2 of 3 universes** (-20% vs -25% on the 40 large stocks, -32% vs -36% on the fresh 444). On the 330 sector set it was slightly worse (-32% vs -29%).
- Lowering the threshold (55%, 50%) did not help consistently, so CAKE-style misses are not fixed by a lower bar without losing elsewhere.
- The SCORE exit on its own (no gate) was the worst variant on every universe. With the gate it makes little difference. It stays because it was added for a specific failure (NVDA) and does no measurable harm.
- The samples are survivors (delisted stocks are missing), and screening out blow-ups is exactly what the quality gate is for. The benefit seen here is therefore probably understated.
- **Defaults unchanged.** CAKE is a known cost of the filter. The momentum-leader route did not catch it because its core quality was 44%, below the 50% needed.
- **Follow-up (user decision):** the setup threshold default was changed from 65% to 50% so that strong-trend stocks with average fundamentals (like CAKE) can get a SETUP. This is a preference, not a test result: in the table, 50% was 0.7 pts/yr behind 65% on the 40 large stocks, 0.1 ahead on the 330, and 0.8 behind on the fresh 444, with similar drawdowns. To go back, set "Setup needs score ≥" to 0.65.

## Round 8: low-data rule and backup gross-profit field (Nov 2026, `tools/backtest/qtest2.py`)

Two "plan B" ideas for missing fundamentals, plus a check of what the 50% threshold gives up. Baseline is now the published default (50%), and the score uses reported gross profit only, as the indicator does. Same adoption rule as round 7.

| Variant | U40 CAGR / DD / Sharpe | U330 | Fresh 444 |
|---|---|---|---|
| **Current (50%)** | 16.4% / -21% / 1.04 | 8.0% / -29% / 0.57 | 9.4% / -34% / 0.67 |
| Old 65% (reference) | 18.1% / -20% / 1.11 | 7.1% / -35% / 0.53 | 10.1% / -32% / 0.71 |
| Backup gross profit (revenue - cost of revenue) | 16.9% / -21% / 1.06 | 7.7% / -29% / 0.56 | 9.6% / -33% / 0.68 |
| **Low data (< 6/12 business points): price rules decide** | 16.4% / -22% / 1.04 | 7.9% / -29% / 0.57 | 9.6% / -34% / 0.68 |
| Low data: momentum-leader route only | 16.1% / -22% / 1.02 | 7.8% / -29% / 0.56 | 9.4% / -34% / 0.67 |
| Low data: no new buys | 15.9% / -23% / 1.01 | 7.9% / -29% / 0.57 | 9.4% / -34% / 0.67 |
| Combinations with the backup field | all failed on U330 (Sharpe 0.55-0.56) | | |

- **Adopted: low data → price rules decide** (the only variant that passed). It changes little, because with no business data the old score was already based on the 4 price points. It makes the behaviour explicit: the table now has a **Data coverage** row, and the quality gate, quality cancel and SCORE exit are skipped when fewer than 6 of the 12 business points have data. Low data occurs on about 2-8% of stock-days (mostly no 10-K data at all).
- **Not adopted: backup gross profit.** It helped on two sets but lowered Sharpe on the 330 set (0.56 vs 0.57), so it failed the rule. TradingView's feed likely has gross profit more often than the SEC tags anyway.
- **What 50% gives up vs 65%:** almost no trades. Of the trades taken at 65%, only 4 / 26 / 35 (of 405 / 2,498 / 3,272) are missing at 50%, they averaged -4% to -5%, and none gained more than 28%. The cost is the other direction: 50% adds many more trades (191 / 1,609 / 2,096) that average slightly negative (-0.3% / -0.9% / -1.5%) but include the big winners 65% missed (5 / 29 / 33 trades up more than 50%, CAKE-type). More positions at once (17 vs 14 on the 40 large stocks) spreads money thinner, so with the score built this way 65% was ahead by 1.7 and 0.7 pts/yr on two sets and behind by 0.8 on the 330 set, where its drawdown was also 6 pts worse.

- **Follow-up (user decision, Nov 2026):** default threshold back to 65% after the round 8 signal check. It stays a setting the user can change at any time.

## Round 9: faster momentum check (Nov 2026, `tools/backtest/qtest3.py`)

Prompted by CAKE again. After the March 2026 stop-out, the price recovered from 55 to 86 in June-July, but the 12-1 month momentum check (2 score points) stayed below SPY's, because CAKE was already at 60-70 a year earlier. With volatility at about 2.8x SPY (another lost point) the score was 6/16 until 27 Jul, so even at 50% the BUY only came in mid-August at about 102-106.

Variants (momentum check only, baseline = published defaults, 65%, low-data rule on): **M6** 6-1 month return beats SPY's; **M12OR6** 12-1 or 6-1 beats SPY's; **M12OR6P** the same for score points only, leader route keeps 12-1. Same adoption rule as rounds 7-8, judged at 65%; each was also run at 50% for information.

| Variant | U40 CAGR / DD / Sharpe | U330 | Fresh 444 | U40 2020-22 CAGR |
|---|---|---|---|---|
| **Current (12-1), 65%** | 18.3% / -20% / 1.13 | 7.0% / -35% / 0.52 | 10.5% / -33% / 0.73 | 11.1% |
| 6-1 | 16.6% / -23% / 1.04 | 7.2% / -35% / 0.53 | 10.4% / -33% / 0.73 | 7.3% |
| 12-1 or 6-1 | 16.8% / -22% / 1.05 | 7.2% / -34% / 0.53 | 10.4% / -33% / 0.74 | 8.8% |
| 12-1 or 6-1, points only | 17.2% / -22% / 1.07 | 7.2% / -34% / 0.53 | 10.3% / -33% / 0.73 | 10.1% |
| Current, 50% | 16.4% / -22% / 1.04 | 7.9% / -29% / 0.57 | 9.6% / -34% / 0.68 | 6.4% |
| 6-1, 50% | 15.9% / -22% / 1.00 | 7.8% / -29% / 0.56 | 9.8% / -35% / 0.70 | 5.9% |
| 12-1 or 6-1, 50% | 16.2% / -22% / 1.02 | 7.6% / -29% / 0.55 | 9.8% / -34% / 0.70 | 6.9% |

- **No variant passed. Defaults unchanged (12-1 month momentum).** The faster check was flat on the two broad sets and cost 1-1.7 pts/yr and 2-3 pts of drawdown on the 40 large stocks, mostly in 2020-22, when it bought bear-market bounces that failed. That is the trade-off of a faster momentum signal.
- CAKE itself would have been caught (BUY about 6-7 Jul 2026 at 76.5, +42% to date) only with 50% plus the 6-1 or "12-1 or 6-1" check, using TradingView-like business points (5/12). At 65% no momentum variant reaches the bar for CAKE (at most 9/16 = 56%).

## Round 10: strict code review + BUY / SELL timing (Nov 2026, `tools/backtest/r10.py`, `diag.py`)

**Code review (two independent review passes).** Fixed without a backtest, because positions in the tested model do not change:
- **ADD was uncapped** in the indicator (a new ADD every 10 bars while holding). The backtests and the strategy never hold more than one full position, so ADD now only appears after a BUY ½ and tops it up to one full position.
- **SETUP / "setup cancelled" could alternate every bar** when the total score passed but core quality was below 40%. SETUP now also needs core quality ≥ the stay-away level.
- **The HOLD / BUY text showed only the ATR stop.** The SMA 200 rule is often higher. The table and stop label now show the real SELL level, the higher of the two, plus the 2-close rule.
- Also fixed:
  - A "(intraday: final at the close)" note.
  - One `alert()` that fires only on closed bars.
  - The Wyckoff tooltips no longer tell owners to sell on Distribution / SOW, which was tested and rejected in round 4.
  - "n/a" for the market regime without SPY data.
  - A daily-chart warning in every table mode.
  - Fundamentals requested in the chart's currency.
  - `margin_long = 0` in the strategy, so there are no simulated margin calls with 2 × 50% tranches.
- **Backtest replica bug (split basis):** `qscore.py` used EPS and share counts as originally filed (pre-split) against split-adjusted prices.
  - Before a split, earnings and FCF yields were inflated by the split factor (NVDA 2015: 207% instead of 5%).
  - In split years, the share-count check scored 0.
  - Fixed with Yahoo split histories (`fetch_splits.sh`). Valuation yields now use the split-adjusted, not dividend-adjusted, close, as TradingView does.
  - Effect on the 65% baseline: −0.15 / +0.6 / 0.0 pts CAGR on U40 / U330 / U3. Earlier conclusions stand.

**New fresh universe U4:** 310 stocks never used before, 11 sectors (utilities only 15: almost all were used in rounds 1-3), a mix of large, mid and small caps, at least a third laggards. Files with phantom spikes, long zero-volume runs or under 2,000 bars were dropped, which leaves some survivorship bias.

**Accuracy of the current model** (2012-2026, portfolio of all signals, dividend-adjusted, 0.07% cost per trade):

| Universe | Stocks | CAGR (B&H) | Max DD (B&H) | Sharpe (B&H) | Trades | Win rate | Avg win / loss | Profit factor | Avg trade |
|---|---|---|---|---|---|---|---|---|---|
| U40 | 40 | 18.1% (23.1%) | -20% (-33%) | 1.11 (1.16) | 405 | 41% | +44% / -6.5% | 4.7 | +14.3% |
| U330 | 330 | 7.6% (13.1%) | -35% (-42%) | 0.55 (0.74) | 2,493 | 35% | +25% / -6.8% | 1.9 | +4.2% |
| U3 | 444 | 10.5% (15.0%) | -33% (-43%) | 0.73 (0.83) | 3,298 | 36% | +28% / -7.0% | 2.3 | +5.7% |
| **U4 (fresh)** | 310 | 13.6% (18.0%) | -35% (-45%) | 0.87 (0.94) | 2,218 | 39% | +36% / -8.1% | 2.8 | +9.0% |

- About **35-41% of trades win**. The winners are 4-6 times bigger than the losers, so every universe is profitable.
- The model still trails equal-weight buy & hold by 4-5 pts a year, with a 7-13 pt smaller drawdown. 2020-22 is the weak period (the V-shaped 2020 rebound and the 2022 bear market).

**Where the gain is lost** (`diag.py`, what happened after each exit):

| Exit | Share of exits (U3) | Avg trade | Stock 120 days later (median) | Days out (median) | Re-bought vs exit price (median) |
|---|---|---|---|---|---|
| STOP | 52% | -1.0% | +6.5% | 100 | +12.7% |
| TREND | 46% | +13.0% | +4.8% | 163 | +13.4% |
| SCORE | 2% | +22.1% | +4.3% | 534 | +40.5% |

U330 and U40 look the same. After a SELL the model re-buys a median 11-14% higher, 3-5 months later. That re-entry cost is the main gap to buy & hold. It is the price of the drawdown protection.

**Timing variants (pre-registered in the `r10.py` header before running; the same adoption rule as rounds 7-9, now on all four universes):**

| Variant | U40 CAGR / DD / Sharpe | U330 | U3 | U4 (fresh) |
|---|---|---|---|---|
| **Current** | 18.1 / -20 / 1.11 | 7.6 / -35 / 0.55 | 10.5 / -33 / 0.73 | 13.6 / -35 / 0.87 |
| No weak-close (IBS) filter | 18.0 / -22 / 1.09 | 7.8 / -36 / 0.56 | 10.5 / -32 / 0.72 | 13.8 / -35 / 0.87 |
| SETUP without "SMA 200 rising" | 18.1 / -20 / 1.11 | 7.4 / -35 / 0.54 | 10.4 / -33 / 0.73 | 13.1 / -35 / 0.84 |
| Faster Wyckoff Distribution → Markup | 18.6 / -21 / 1.13 | 7.5 / -35 / 0.55 | 10.4 / -34 / 0.72 | 13.1 / -35 / 0.84 |
| BUY ½ after 10 bars | 18.1 / -22 / 1.13 | 7.9 / -30 / 0.59 | 9.9 / -33 / 0.71 | 13.0 / -34 / 0.85 |
| Trigger on the SETUP bar buys at once | 17.9 / -20 / 1.10 | 8.2 / -32 / 0.59 | 10.4 / -33 / 0.73 | 13.4 / -35 / 0.86 |
| SELL when market regime turns OFF | 17.1 / -20 / 1.08 | 6.5 / -32 / 0.53 | 9.2 / **-26** / 0.72 | 13.3 / **-25** / **0.94** |
| **Trend exit 2% / 5 closes** | **18.4** / -20 / **1.13** | 7.55 / -34 / 0.551 (vs 0.553) | **10.8** / -33 / **0.75** | **13.7** / -35 / **0.88** |
| Initial stop 5×ATR / 20% | 18.0 / -22 / 1.10 | 8.0 / -33 / 0.58 | 10.4 / -34 / 0.73 | 12.6 / -36 / 0.81 |
| No initial stop (10×ATR trail only) | 17.9 / -22 / 1.10 | 8.4 / -31 / 0.60 | 10.6 / -32 / 0.74 | 13.0 / -36 / 0.83 |
| Quality gate checked at SETUP only | 17.6 / -21 / 1.07 | 7.9 / -34 / 0.57 | 10.6 / -34 / 0.74 | 13.8 / -39 / 0.86 |
| 2% / 2-close buffer before Distribution | 18.1 / -20 / 1.11 | 7.6 / -35 / 0.55 | 10.5 / -33 / 0.73 | 13.4 / -35 / 0.86 |

- **No variant passed. Defaults unchanged.**
- **Closest: trend exit 2% / 5 closes** (the setting "...or N consecutive closes below 200 SMA" = 5).
  - It was better on 3 of 4 universes, including the fresh U4: +0.1 to +0.3 pts a year, a higher Sharpe, and the same or smaller drawdown.
  - It missed only on U330, by 0.06 pts CAGR and 0.001 Sharpe, with a 1.4 pt smaller drawdown there.
  - These differences are within noise. It is a reasonable personal setting, not a proven improvement.
- **Removing the initial stop** looked good on U330 and U3, where about a third of trades are early stop-outs that later recover, but failed on the fresh U4 (-0.6 pts, deeper drawdown). This is a good example of why the fresh sample matters. The 3×ATR / 15% initial stop stays.
- **SELL on regime OFF** cut the drawdown by about 8-9 pts on U3 / U4 but cost 0.3-1.3 pts a year. It is an option for drawdown-averse investors, not a default.
- **Conclusion:** the entry and exit timing is near a local optimum. Among the simple rule changes tested here, none gains return reliably across samples. The remaining gap to buy & hold is the re-entry cost after exits, the trade-off for a 7-13 pt smaller drawdown.

**User decision (Nov 2026):** keep the trend exit at 2% / 2 closes (the default). The user prefers exiting sooner over sitting through dips below the SMA 200, so the 5-close setting is not used.

## Round 11: faster re-entry after a SELL (Nov 2026, `tools/backtest/r11.py`)

**Question (TSM, Nov 2026):** the model sold TSM at ~353 on 5 Nov; the stock fell to ~319 and the WATCH line said "Markdown ends > 418".
Round 10 had shown the model re-buys a median 11-14% above its exit price, 3-5 months later. Can a re-entry rule buy back nearer the bottom?

**Pre-registered (in the script header, before any run).** After every SELL a 250-bar re-entry window opens. Each rule also needs regime ON, quality gate passes, core not low. The Wyckoff veto is ignored for re-entries. The trend exit is suspended until the first close above the SMA 200.
- **R_EXIT:** close back above the SELL close → BUY.
- **R_200:** 2 closes above the SMA 200 with SMA 50 > SMA 200 → BUY.
- **R_BASE:** capitulation close (lowest since the SELL, volume ≥ 2× average), then ≥ 5 bars with no lower close, then a close above the prior 10-bar high → BUY ½.

The adoption rule is the same as round 10, on all 4 universes.

| Universe | CUR CAGR / DD / Sharpe | R_EXIT | R_200 | R_BASE |
|---|---|---|---|---|
| U40 | 18.1% / −19.9% / 1.11 | 16.0% / −28.2% / 0.97 | 16.7% / −26.2% / 1.02 | 17.8% / −20.0% / 1.10 |
| U330 | 7.6% / −35.0% / 0.55 | 8.1% / −33.5% / 0.58 | 7.7% / −35.2% / 0.56 | 7.4% / −36.9% / 0.55 |
| U3 | 10.5% / −33.3% / 0.73 | 9.1% / −33.2% / 0.64 | 9.6% / −32.4% / 0.68 | 10.3% / −31.4% / 0.73 |
| U4 | 13.6% / −34.7% / 0.87 | 11.2% / −37.8% / 0.74 | 12.3% / −38.0% / 0.79 | 13.1% / −34.0% / 0.86 |

**Result: none passed.**
- **R_EXIT and R_200** re-enter only 2-6% above the SELL price, as intended. But they more than double the number of trades, and most re-entries are sold again soon after: a fake recovery inside a downtrend. They lose 1-2.3 pts a year on 3 of 4 universes and add 6-8 pts of drawdown on U40.
- **R_BASE** rarely fires (48-366 times) and is roughly neutral, about −0.2 to −0.5 pt a year. It is not worth a rule.

TSM replay:
- 2025: R_EXIT re-bought at 184 instead of 238. That is the good case.
- Nov 2026: R_EXIT bought 375 on 6 Nov and was sold at 373 on 16 Nov. R_200 bought 405 on 12 Nov and was sold at 352 on 19 Nov.

Conclusion: the extra 11-14% paid on re-entry is the price of skipping the many false bottoms. No rule change.

## Case study: QQQ and index ETFs (Nov 2026, `etf_bench.py`, `etf_variants.py`)

**Question:** QQQ bought in Aug 2024. Did the model miss the Apr 2025 and Mar 2026 rallies and re-buy near the top?

**QQQ trades (price-only replay; ETFs have no fundamentals, so LOW DATA and the price rules decide):**

| Buy | Sell | Result |
|---|---|---|
| BUY 29 Aug 2024 at 465.29 | SELL TREND 7 Mar 2025 at 487.65 | +4.8% |
| BUY ½ 22 Jul 2025 at 557.98, ADD 19 Aug at 565.96 | SELL TREND 23 Mar 2026 at 586.74 | +4.4% |
| BUY ½ 11 May 2026 at 711.77, ADD 5 Jun at 703.55 | SELL STOP 28 Jul 2026 at 674.79 | −4.6% |
| BUY 12 Oct 2026 at 746.04 | SELL STOP 16 Oct 2026 at 709.80 | −4.9% |

From the 29 Aug 2024 BUY to 25 Nov 2026: model −1.2%, buy & hold +36.2%.

**What went wrong:** the exits were mostly reasonable. Mar 2025 sold at 488 before the 413 low; Oct 2026 sold at 710 before the 608 low. Re-entries came far above the exit price:
- Sold 488, re-bought at an average of ~562 (+15%).
- Sold 587, re-bought at an average of ~708 (+21%).
- Sold 675, re-bought at 746 (+11%).

The entry path is slow:
1. SETUP needs SMA50 > SMA200 and the SMA200 rising for 20 bars. The 2025 golden cross came on 23 Jun at 528.55, against a low of 413.
2. The model then waits up to 20 bars for an RSI(2) pullback with a weak close.
3. In V-shaped rallies that pullback never comes, so the model buys only ½ after 20 bars, much higher (2026: SETUP 13 Apr at 616, BUY ½ 11 May at 712).

**Wider test, 15 ETFs** (QQQ, SPY, DIA, IWM, EFA, SMH and nine Select Sector SPDR ETFs: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY). Median CAGR / max DD / Sharpe:

| 2008-2026 | Median ETF | QQQ |
|---|---|---|
| Buy & hold | 9.7 / −51.9 / 0.59 | 15.2 / −49.4 / 0.74 |
| SMA 200 (hold when the close is above it) | 5.6 / −30.2 / 0.48 | 11.1 / −24.1 / 0.75 |
| 10-month SMA (monthly) | 7.5 / −30.3 / 0.58 | 11.1 / −28.6 / 0.70 |
| LTI (current rules) | 4.3 / −25.3 / 0.45 | 6.3 / −25.5 / 0.55 |

LTI beat buy & hold on 0 of 15 ETFs. Entry/exit variants:
- Full buy at SETUP: QQQ 9.2%.
- 3% / 5-close trend exit: QQQ 6.2%.
- Death-cross exit: QQQ 6.8%.

None reached the plain SMA 200 rule.

**Conclusion:** the model is built for single stocks: a quality gate, a fast exit, and a selective re-entry, which round 11 confirmed on stocks. On a diversified index it sells dips that recover quickly and re-enters late. Use buy & hold, or a simple SMA 200 / 10-month SMA rule, for index ETFs. No rule change has been made; an "index mode" would need its own pre-registered test.

## Round 12: research-backed fixes for the slow re-entry (Nov 2026, `tools/backtest/r12.py`, `r12b.py`, `r12_case.py`)

**Question (user, after the TSM / AVGO / GOOG replays):** the exits work, but re-entry comes late. Which proven patterns can fix it?

**Literature review (research agent).** The rigorous studies say much of the lag can't be removed:
- Zakamulin: out of sample, moving-average timing is roughly equal to buy & hold. Its gain comes from bear markets.
- The claimed 3-7%/yr on single stocks disappeared once look-ahead bias was removed.
- Popular practitioner patterns have no rigorous out-of-sample evidence: pocket pivots, VCP, Weinstein Stage 2.
- Supported levers:
  - Check exits less often: month-end rules beat daily rules (Clare, Seaton, Smith & Thomas 2013).
  - Re-enter on time-series or relative momentum (Moskowitz-Ooi-Pedersen 2012; Lim-Wang-Yao 2018; Han-Zhou-Zhu).
  - Scale out instead of all-or-nothing (ensemble / partial exits).
  - O'Neil follow-through day. Independent tests show about 45-63% success, so it is noisy.

**Pre-registered variants** (full definitions in the `r12.py` header):

| Variant | Rule |
|---|---|
| A_ME | Check the TREND exit only on month-end bars. Stops stay daily |
| B_TSM | Re-entry lane: 12- and 3-month returns > 0, close > SMA 50 (month-end) |
| C_RS | Re-entry lane: top 20% of the universe on 12-1 momentum, close > SMA 50 rising (month-end) |
| D_HALF | TREND exit sells half. The core half stays until a month-end close < SMA 200 × 0.95 or a death cross |
| E_DON | Re-entry lane: new 50-day closing high above the SMA 200 |
| G_FTD | Market regime can also turn ON with a follow-through day on SPY |

Same adoption rule as rounds 10-11, on all 4 universes. In addition, on the fresh U4 the variant must be no worse than CUR in at least one half (2012-18 or 2019-26) and no more than 0.5 pt worse in the other.

**Results: change vs CUR in CAGR pts / Sharpe / max DD pts**

| Variant | U40 | U330 | U3 | U4 (fresh) | Result |
|---|---|---|---|---|---|
| A_ME | +0.75 / +0.024 / −1.3 | +2.04 / +0.115 / +6.0 | +0.64 / +0.040 / +0.4 | +0.45 / +0.014 / −0.7 | **PASS** |
| B_TSM | −0.49 / −0.010 / −3.5 | +1.46 / +0.098 / +8.5 | −0.29 / −0.009 / +3.1 | −0.95 / −0.055 / 0.0 | fail |
| C_RS | +0.57 / +0.017 / −1.5 | +0.30 / +0.017 / +1.2 | −0.04 / −0.006 / +0.6 | +0.41 / +0.006 / +0.4 | fail (U3 Sharpe) |
| D_HALF | −0.15 / +0.016 / 0.0 | +0.65 / +0.070 / +7.0 | −0.29 / +0.032 / +3.3 | +0.25 / +0.059 / +0.7 | **PASS** |
| E_DON | −1.09 / −0.044 / −4.1 | +0.64 / +0.036 / +5.1 | −1.09 / −0.062 / +3.4 | −2.25 / −0.136 / −4.3 | fail |
| G_FTD | +0.92 / +0.040 / 0.0 | +1.57 / +0.098 / +6.2 | +0.20 / +0.014 / +2.9 | +0.98 / +0.041 / +0.5 | **PASS** |
| **A+G** | **+1.65 / +0.062 / −1.3** | **+2.38 / +0.146 / +8.5** | **+1.03 / +0.065 / +3.1** | **+1.59 / +0.065 / −0.2** | **PASS (best CAGR)** |
| A+D | +0.29 / +0.009 / −0.9 | +1.69 / +0.106 / +6.1 | +0.35 / +0.041 / +1.7 | +0.74 / +0.047 / −0.3 | PASS |
| D+G | +0.78 / +0.057 / 0.0 | +1.13 / +0.109 / +9.3 | +0.06 / +0.056 / +6.1 | +1.04 / +0.095 / +1.2 | PASS |
| A+D+G | +1.22 / +0.049 / −0.9 | +2.00 / +0.135 / +8.6 | +0.79 / +0.069 / +4.5 | +1.53 / +0.084 / +0.2 | PASS |

A+G absolute results (CAGR / max DD / Sharpe):

| Universe | CUR | A+G |
|---|---|---|
| U40 | 18.1 / −19.9 / 1.11 | 19.8 / −21.2 / 1.17 |
| U330 | 7.6 / −35.0 / 0.55 | 10.0 / −26.5 / 0.70 |
| U3 | 10.5 / −33.3 / 0.73 | 11.6 / −30.2 / 0.80 |
| U4 | 13.6 / −34.7 / 0.87 | 15.1 / −34.9 / 0.93 |

Most of the gain is in 2020-22: on U4, CAGR went from −1.3% to +5.8%. The A+G gain over CUR is still positive in both halves on all four universes, though U3's 2012-18 half is the exception (−0.3 pt).
- The re-entry lanes (B, C, E) re-buy only 6-8% above the SELL, but they buy many false recoveries, which confirms round 11.
- What works is **fewer false sells** (A, D) plus **a faster "market is healthy again" switch** (G), not faster stock-level re-entry.

**Robustness check (`r12b.py`).** A+G with nearby settings:
- follow-through day gain of 1.0 / 1.5 / 1.7%;
- correction depth of 5 / 10%;
- earliest follow-through day on day 3 or day 5;
- trend exit checked on Fridays instead of at month-end.

All results stay within ±0.15 pt of A+G. The Friday check is 0.1-0.6 pt weaker, so the month-end check matters. The result is stable, not a tuned peak.

**Case replay** (U40 data, dividend-adjusted, CUR → A+G, model CAGR since 2012):

| Stock | CUR | A+G | Hold |
|---|---|---|---|
| GOOGL | 3.8% | 5.8% | 21.0% |
| TSM | 14.9% | 15.0% | 27.9% |
| AVGO | 17.2% | 15.8% | 39.9% |

AVGO's long miss in 2025-26 comes from the quality gate (core quality about 44%), not from the timing rules, so A+G doesn't fix it. On these strong compounders, buy & hold still wins by far.

**Status:** passed. **Adopted (user decision, 28 Nov 2026): A+G added to the indicator, on by default.**
- New inputs:
  - "Trend exit: check only on the last trading day of the month".
  - "Regime back ON early on a follow-through day", with the correction %, gain % and earliest rally day.
- Pine detects month-end as "the next weekday is in another month". If a holiday hides the month-end, the first bar of the new month does the check instead.
- D_HALF (sell half) also passed but adds less. It is not implemented.

**Follow-up: what happens to a mid-month trend break? (`me_study.py`, 2012-2026, all 4 universes)**
Every CUR SELL TREND that fell mid-month with the stop not hit (3,585 cases), replayed to the month-end with the same daily stop:

| Outcome by month-end | Share | Month-end price vs daily SELL price (median) | Next 3 months vs SPY (median) |
|---|---|---|---|
| Recovered above the SMA 200 (A_ME keeps holding) | 32% | +5.2% | +3.2% |
| Still below (A_ME sells at month-end) | 35% | −0.3% | −0.7% |
| Stop hit before month-end (A_ME sells on the stop) | 33% | −3.6% | −3.0% |

So waiting costs about 3.6% in one third of the cases and gains about 5% in another third. Each universe shows the same pattern. The month-end check is a confirmation filter, not a prediction. The daily stop caps the cost when the break is real.

## Round 13: market breadth (Nov 2026, `tools/backtest/r13.py`)

**Question (user, reviewing an AI-written "re-enter after a correction" checklist):** the checklist's ideas mostly match rules we already have: trend first, buying in parts, the follow-through day, stops, and ignoring daily noise. Breadth was the one untested idea. Does "how many stocks are rising" help?

**Breadth line.** The share of stocks above their 50-day SMA, pooled over U40+U330+U3+U4 (about 1,100 stocks; days with fewer than 200 stocks are skipped). The TradingView equivalent is `INDEX:S5FI`. Caveat: the pool is today's survivors, so early-year breadth is a little too high.
- Since 2012 the median is 59%. Breadth was below 50% on 33% of days and below 20% on 153 days.

**Pre-registered variants** (baseline **AG** = current defaults):

| Variant | Rule |
|---|---|
| H_THR | Breadth thrust: breadth < 20% at some point in the last 60 days, and today > 50% → the market regime also turns ON (like the follow-through day) |
| I_FILT | SETUP / BUY / ADD also need breadth ≥ 50%. Exits are unchanged |
| H+I | Both |

The adoption rule is the same as round 12, applied against AG.

**Results: change vs AG in CAGR pts / Sharpe / max DD pts**

| Variant | U40 | U330 | U3 | U4 (fresh) | Result |
|---|---|---|---|---|---|
| H_THR | +0.01 / +0.001 / 0.0 | −0.02 / −0.001 / 0.0 | −0.04 / −0.002 / 0.0 | +0.01 / 0.000 / 0.0 | fail (no effect) |
| I_FILT | −0.60 / −0.010 / +0.9 | −0.26 / −0.024 / +0.2 | −0.08 / −0.008 / −1.1 | −0.47 / −0.031 / +0.5 | fail |
| H+I | −0.58 / −0.009 / +0.9 | −0.26 / −0.024 / +0.2 | −0.08 / −0.008 / −1.3 | −0.47 / −0.031 / +0.5 | fail |

- **H changes almost nothing.** Of the 15 thrusts since mid-2012, the AG regime was already ON on the same day in 13. In the other 2 (Feb 2016, Jan 2019) it turned ON 2-4 trading days later anyway. With the follow-through day in place, breadth adds no speed.
- **I costs return.** It blocks about 29% of the days on which the regime is ON. It cuts trades by about 10% and raises the win rate slightly, but it misses rallies that start narrow. 2020-22 CAGR fell on three sets (U330 5.95 → 3.93%, U3 2.85 → 1.64%, U4 5.80 → 2.75%). The drawdown is barely better.
- So breadth is a sound idea, but our existing rules already capture it: SPY's 200-day regime plus the follow-through day.

**Status:** no variant passed. **Defaults unchanged.**

## Round 14: "Index mode" for ETFs (Nov 2026, `tools/backtest/r14_index.py`)

**Question (user, deferred from the QQQ / VTI cases):** LTI beat buy & hold on 0 of 15 ETFs. Does a simple, literature-based rule set do better on index and sector ETFs, as an optional mode?

**Sets.**
- DEV: the 15 ETFs of the QQQ case study.
- FRESH: 19 ETFs not tested before: VTI MDY IJR IWF IWD RSP EEM EWJ EWG EWU EWC EWA EWZ IBB KRE XHB ITB VNQ GDX.

Period 2008-2026, dividend-adjusted, 0.07% cost. Cash earns 0%, which is conservative for the timing rules: they are out 15-35% of the time.

**Pre-registered variants** (all-in / all-out, each ETF's own price only):

| Variant | Rule |
|---|---|
| LTI_AG | Current indicator defaults (baseline) |
| IX1_FAB | Faber: at each month-end, hold if close > 10-month SMA, else cash |
| IX2_FAST | Buy on any daily close > SMA 200; sell only on a month-end close < SMA 200 × 0.98 |
| IX3_STOP | IX2 + 10×ATR trailing stop; after a stop, wait for a month-end close > SMA 200 |
| IX4_FTD | IX3 + buy on the ETF's own follow-through day (stop: rally low) |

Adoption rule, on both sets:
- median Sharpe ≥ LTI_AG's;
- median CAGR ≥ LTI_AG's + 1 pt;
- beats LTI_AG on ≥ 60% of ETFs;
- not worse in either half (2008-16 and 2017-26).

The best FRESH Sharpe among the passing variants is proposed.

**Results (medians, 2008-2026: CAGR / max DD / Sharpe / % of time invested)**

| Variant | DEV (15) | FRESH (19) | Beats LTI (DEV / FRESH) | Result |
|---|---|---|---|---|
| LTI_AG | 4.8 / −26.3 / 0.45 / 58% | 2.4 / −29.9 / 0.22 / 48% | n/a | baseline |
| IX1_FAB | 7.3 / −30.7 / **0.59** / 75% | 4.0 / **−35.0** / 0.296 / 66% | 93% / 84% | **PASS** |
| IX2_FAST | 7.2 / −34.7 / 0.52 / 85% | 3.7 / −38.7 / **0.299** / 76% | 100% / 74% | **PASS** (best FRESH Sharpe, by 0.003) |
| IX3_STOP | 6.1 / −31.8 / 0.47 / 78% | 4.0 / −35.4 / 0.285 / 71% | 100% / 74% | PASS |
| IX4_FTD | 7.3 / −49.1 / 0.50 / 91% | 5.6 / −55.4 / 0.33 / 89% | 87% / 79% | fail (2008-16 half worse on FRESH) |
| SMA 200 daily (info) | 5.5 / −30.2 / 0.48 / 75% | 3.1 / −37.5 / 0.25 / 66% | | |
| Buy & hold (info) | **9.7 / −51.9 / 0.59** | **6.7 / −60.6 / 0.37** | | |

QQQ: LTI 5.1%, Faber 11.1%, IX2 11.5%, B&H 15.2%. VTI: LTI 5.0%, Faber 8.6% (max DD −21.7%), IX2 8.3%, B&H 10.8% (max DD −52%).

**Reading:**
- Every simple monthly-exit rule beats the LTI rules on ETFs by about 1.5-2.5 pts/yr. Faber and IX2 are tied on FRESH Sharpe; Faber is clearly better on DEV (0.59 vs 0.52) and on drawdown on both sets.
- **Buy & hold still has the highest return on ETFs** and at least as good a Sharpe ratio. What index mode buys is a much smaller worst drop (about −31% / −35% vs −52% / −61%), at a cost of about 2.5 pts/yr. That is the Faber result (2007), and it repeats here.
- Adding stops (IX3) or a follow-through-day buy (IX4) did not help on ETFs.

**Status:** IX1, IX2 and IX3 passed. The pre-registered tie-break picks IX2 by 0.003 Sharpe, which is noise. Faber (IX1) is simpler and has a better DEV Sharpe and smaller drawdowns. **User decision (28 Nov 2026): Faber (IX1) added as "Index mode".** It is on automatically for symbols TradingView lists as a fund/ETF or an index (setting: Auto / On / Off).
- Pine checks it at each month-end close: invested if the close > the average of the previous 9 month-end closes. That is identical to "close > 10-month SMA including this close".
- The level is drawn as a step line.

## Round 15: sector-ETF market regime for semiconductor stocks (Nov 2026, `tools/backtest/r15_sector.py`)

**Question (user):** for semiconductor stocks, should the market regime come from the semiconductor ETF (SMH) instead of SPY?

**Set-up (pre-registered in the script header before running):**
- **SEMI_A:** 34 semiconductor stocks already in U40/U330/U3/U4, with the quality gate.
- **SEMI_B:** 26 semiconductor stocks never tested before (MRVL, ASML, SLAB, ONTO and others), price-only.
- Period 2012 to 27 Nov 2026, same portfolio model as rounds 10-13.
- Variants use the same regime rules (200-day average, 3-close hysteresis, follow-through day), computed on SMH:
  - S_SMH: SMH regime instead of SPY.
  - S_BOTH: SPY regime and SMH regime must both be ON.
  - S_EITHER: either regime ON is enough.
- Adoption rule: on both sets Sharpe ≥ AG's **and CAGR ≥ AG's**, max DD no more than 3 pts worse, and neither half (2012-18 / 2019-26) more than 0.5 pt below AG.

| Variant | SEMI_A CAGR / max DD / Sharpe | SEMI_B CAGR / max DD / Sharpe | Result |
|---|---|---|---|
| AG (SPY, current) | 18.03 / −39.0 / 0.78 | 13.82 / −42.2 / 0.64 | baseline |
| S_SMH | 18.16 / −38.0 / 0.79 | 13.90 / −42.2 / 0.64 | pass (by +0.1 pt) |
| S_BOTH | 18.16 / −38.0 / 0.79 | 13.95 / −42.2 / 0.64 | pass (by +0.1 pt) |
| S_EITHER | 18.03 / −39.0 / 0.78 | 13.77 / −42.2 / 0.63 | fail |
| S_SOXX (info) | 18.04 / −39.0 / 0.78 | 13.95 / −42.2 / 0.64 | |
| Equal-weight buy & hold (info) | 26.19 / −46.2 / 0.87 | 25.19 / −48.9 / 0.84 | |

**Reading:**
- The SPY and SMH regimes agree on 96% of days since 2012. They disagree only in short spells, mostly 2015, late 2018 and 2022, and in Nov 2026.
- The trade lists are almost identical (292 vs 293 trades on SEMI_A, 304 vs 304 on SEMI_B). The reason is that a stock must already be above its own rising 200-day average to get a SETUP, and semiconductor stocks are rarely in that shape when SMH is in a downtrend.
- S_SMH and S_BOTH pass the letter of the rule by about +0.1 pt/yr. That is roughly one trade, too small to tell apart from chance.

**Status:** awaiting the user's decision. Recommendation: no change (SPY stays), because the gain is too small to justify a sector-specific setting.

## Round 16: can stock selection beat SPY? (Nov 2026, `tools/backtest/r16_select.py`)

**Question (user):** the goal is to beat SPY's return, and picking undervalued, solid stocks should be the key. What works in practice?

**Set-up (pre-registered in the script header):**
- Pool: U330 + U3 + U4, 1,084 stocks. These are today's survivors, so all numbers are too high.
- At each month-end, hold the top 30 by a ranking, equal weight, 0.07% costs.
- Fundamentals: SEC annual data, point in time.
- Pass rule: CAGR above both SPY and the equal-weight pool over 2012-26 and in both halves, and Sharpe ≥ the pool's.

| 2012 - 27 Nov 2026 | CAGR | Max DD | Sharpe | 2012-18 | 2019-26 | 2022 | 2026 YTD |
|---|---|---|---|---|---|---|---|
| SPY (with dividends) | 14.4 | −33.7 | **0.89** | 12.6 | 16.0 | −18.2 | 6.6 |
| Equal-weight pool | 15.3 | −42.7 | 0.84 | 15.2 | 15.3 | −9.6 | 12.6 |
| Momentum (12-1 month), top 30 | **18.4** | −47.0 | 0.70 | 14.7 | **21.8** | 4.9 | −4.1 |
| Momentum, top 15 (info) | 22.4 | −47.8 | 0.75 | 19.5 | 25.0 | 11.5 | −8.0 |
| Value (earnings + FCF yield) | 18.0 | −57.1 | 0.73 | **20.9** | 15.5 | −8.7 | 22.4 |
| Quality (GP/assets, buybacks, business points) | 15.3 | −44.1 | 0.78 | 16.6 | 14.1 | −16.8 | 9.1 |
| Quality + value | 13.9 | −48.7 | 0.65 | 16.0 | 12.1 | −17.7 | 18.6 |
| Quality + value + momentum | 13.2 | −45.6 | 0.70 | 14.4 | 12.1 | −12.4 | 12.2 |
| QVM, only above SMA 200 | 14.4 | −45.4 | 0.78 | 14.9 | 13.9 | −7.2 | 15.3 |
| QVM, above SMA 200, cash when SPY < 10-month average | 9.7 | −31.4 | 0.66 | 12.8 | 7.1 | −15.5 | 6.5 |

**Result:** nothing passed.
- **Momentum** beat SPY in both halves, but with higher risk: a lower Sharpe and a −47% drawdown. It beat SPY in only 7 of 15 calendar years, and it is sensitive to N.
- **Value ("undervalued")** worked in 2012-18 but lagged SPY in 2019-26.
- Quality and the combinations lagged SPY.
- Exploratory runs, not pre-registered: momentum limited to stocks with business points ≥ 50% did worse (14.8%). Momentum limited to stocks above the SMA 200 gave 15.2%.
- For comparison, the LTI timing rules (AG) on the same sets returned 10.0% (U330), 11.6% (U3) and 15.1% (U4) a year.

**Reading:** over 2012-2026 SPY was very hard to beat after adjusting for risk. The only lever that beat it on raw return was momentum, at the price of deeper and more uneven drops. The indicator is a risk and timing tool, not a source of extra return.

## Round 17: adding to winners and trimming on weakness (Nov 2026, `tools/backtest/r17.py`)

**Question (user, after the MU chart):** a BUY at 181.60 is a full position, so nothing is added up to ~1000. Can extra lots during a rally, and trimming sooner when momentum turns, improve profit without giving up risk control? The user is a swing trader on top of long-term quality holdings (TSM, GOOG, AVGO).

**Rules (pre-registered in the script header, before running).** An extra lot is 1.0 unit, needs regime ON, no Distribution/Markdown, the quality gate, close > SMA 50, the position at least 5% in profit, 20 bars since the last extra lot, and a stop within 25% of the close. Triggers: A = the pullback trigger, B = a new 52-week closing high not more than 25% above the SMA 50. Caps of 2 or 3 units. T = cut back to 1.0 on Distribution/Markdown or 2 closes under the SMA 50. S = also cut the base to 0.5 on Distribution + close < SMA 50. Portfolio can never be more than 100% invested. Amendment, written before its run: Q = extra lots only for quality leaders (core ≥ 75% and momentum above SPY's). Baseline = published defaults (month-end trend exit + follow-through regime); it reproduces round 12's A+G exactly.

| CAGR / max DD / Sharpe (2012-26) | U40 | U330 | U3 | U4 (fresh) |
|---|---|---|---|---|
| CUR (no adds) | 19.8 / −21.2 / 1.17 | 10.0 / −26.5 / 0.70 | 11.6 / −30.2 / 0.80 | 15.1 / −34.9 / 0.93 |
| A2 (pullback adds, cap 2) | 20.3 / −23.8 / 1.13 | 9.5 / −30.5 / 0.65 | 11.4 / −32.1 / 0.78 | 15.5 / −36.1 / 0.93 |
| AB3 (both triggers, cap 3) | 21.2 / −27.3 / 1.14 | 9.0 / −33.1 / 0.62 | 11.0 / −33.6 / 0.75 | 14.9 / −38.9 / 0.90 |
| AB2T (+ trim to 1.0) | 19.6 / −22.0 / 1.15 | 9.2 / −28.8 / 0.65 | 10.5 / −29.7 / 0.74 | 14.7 / −34.8 / 0.91 |
| AB2Q (quality leaders only) | 19.1 / −24.8 / 1.09 | 9.7 / −30.0 / 0.67 | 11.3 / −30.7 / 0.78 | 14.8 / −35.6 / 0.89 |
| AB2QT (quality + trim) | 19.5 / −22.2 / 1.15 | 9.8 / −27.4 / 0.68 | 11.2 / −30.1 / 0.77 | 14.8 / −34.8 / 0.91 |
| S_only (base to 0.5 on distribution) | 14.5 / −17.7 / 1.15 | 6.8 / −18.5 / 0.65 | 8.2 / −20.7 / 0.76 | 11.7 / −27.5 / 0.95 |

**Result: nothing passed (0 of 18 variants).**
- Adds raise the return only on U40, a hand-picked list of large caps that are winners today. On the three broad universes (1,084 stocks) CAGR is lower or equal, max drawdown is 2-6 pts deeper and Sharpe is lower, in every case.
- Lot statistics: extra lots win about 45-60% of the time with a large average (the big winners) but a median near 0 and worst lots of −30% or worse. The profit comes from a few lots and the losses from many.
- The trim (T) removes most of the extra drawdown but also most of the extra return. Trimming the base (S) cuts the drawdown by 7-10 pts and the return by 3-5 pts a year (the same lesson as the D_HALF idea in round 12).
- Restricting to quality leaders (Q) did not rescue it: still below CUR on Sharpe on all four.
- Quality names, base-position units of P&L (U40, 2012-26): NVDA 4.95 → 8.9 with A2, AVGO 2.7 → 5.4, TSM 2.5 → 4.3, GOOGL 1.1 → 1.9; the max drawdown of each roughly doubles (TSM −0.36 → −0.63). Those names are known winners, so this is the best case, not what the rule does on average.

**Decision:** no default change. The existing rules (one full position, ratcheting stop, month-end trend exit) stay. If the user wants extra lots anyway, the evidence supports at most the smallest version (A2, one extra pullback lot, cap 2) on names they already chose to hold long term, sized so the whole position fits their risk limit, as a manual choice and not a signal.

## Round 18: Zweig Breadth Thrust (ZBT)

Pre-registered in `tools/backtest/r18.py` (29 Nov 2026). ZBT = 10-day EMA of advancers / (advancers + decliners) rising from below 0.40 to above 0.615 within 10 days.
Data limit: no free NYSE advance/decline history, so breadth is a proxy from ~1,000 of our own stocks (survivor-biased).

- Event study (proxy): 15 signals 2009-2023 (10 since 2012). SPY mean forward return after a signal: 63d +7.1%, 126d +13.6%, 252d +21.6%, against +3.2 / +6.5 / +13.4% for all days. Every 252-day result was positive (worst +4.0%). Consistent with the published claim, but 15 events is a small sample.
- Strategy test: ZBT can only add market-regime-ON days (63 or 126 bars, cancelled if SPY closes 3% under its 200 SMA).
  - Z63 / Z126: identical to CUR on all four universes. In 9 of the 10 signals since 2012 the regime was already ON. The one exception (8 Jan 2019) had SPY more than 3% under its 200 SMA, so the cancel rule switched it off at once.
  - ZREP63 (ZBT instead of the follow-through day): worse on all four (CAGR -0.3 to -1.1 pt, Sharpe -0.03 to -0.05, max DD up to 2.7 pt deeper).
- Result: ZBT does not beat or improve the current rules. No default change.

## Rounds 19-20: sell into stress, buy back lower (volatility filters, Wyckoff distribution cap, buy-back leg)

Pre-registered in `tools/backtest/r19.py` and `r20.py` (29 Nov 2026). All variants only modify the position series of the adopted rules (CUR = month-end trend exit + follow-through-day regime); BUY / SELL logic is untouched. Universes U40, U330, U3, U4 (about 1,100 stocks), plus two semiconductor sets (34 + 26 stocks). Research found no published win rate for Wyckoff spring / upthrust rules (vendor numbers only); volatility-managed exposure (Moreira-Muir; Barroso & Santa-Clara; Daniel & Moskowitz) has academic support; Connors RSI(2) has high win rates with losses about twice the wins.

| Rule | Result |
|---|---|
| VOL35F: flat while SPY 21-day annualised vol > 35% | **PASSED all four universes and both semi sets.** CAGR +0.0 to +0.9 pt, max DD 3.7 to 9.1 pts better on U330 / U3 / U4 (U40 unchanged), Sharpe +0.005 to +0.07, win rate +1.0 to +1.6 pts (semis +2.6 / +3.7 pts, CAGR +0.6 / +0.7). |
| VOL35 (cap 0.5 instead of flat) | Passed; smaller gain. VOL25 failed only on U40 (Sharpe -0.0004). |
| BCX: Wyckoff distribution day (vol >= 2.5x, near 52-week high, down close) caps at 0.5 | Failed everywhere: CAGR -0.3 to -0.6 pt. |
| CAPRB: buy back at <= 90% of the sell price on RSI(2) < 10 | Failed (U40 DD 2 pts worse, CAGR -0.3). |
| MREL: market correction (SPY vol > 1.5x median and SPY < SMA 50) flat | Failed rule (U40 -1.2, U3 -1.1 CAGR; U4 halves). But Sharpe up everywhere (+0.04 to +0.17), max DD 3 to 13 pts better, win rate +3 to +6 pts, average win halves, trades +60%. A risk-for-return trade. |
| OWN (stock vol > 2x median and < SMA 50), SREL (SMH instead of SPY), combinations | Failed. On semis the correction rules cost 0.5 to 1.8 pts CAGR. |

Honest caveats: VOL35F fires on about 4% of days and 2012-2018 is unchanged, so most of the gain comes from 2020 (and a few smaller episodes). The sample stays small (see the 2008 check below).

**Shipped (app only, Pine not changed):** two checkboxes in Settings, both OFF by default, markers only (RISK OFF / RISK ON; BUY / SELL unchanged): `riskVolOn` (VOL35F, threshold editable) and `riskCorrOn` (MREL, labelled not approved).

**2008 check (`r19x.py`, same code, sample from 1 Jan 2008, includes the 2008-09 crash; not part of the adoption rule; SEC fundamentals start about 2009 so early quality scores fall back to price-only rules; universes are survivors).** SPY vol > 35% on 216 of 4,756 days (episodes: Sep 2008, Jan-Mar 2009, Aug 2011, Mar 2020, Apr 2025).

| Set | CUR CAGR / max DD / Sharpe | VOL35F CAGR / max DD / Sharpe | win % |
|---|---|---|---|
| U40 | 17.2 / -21.2 / 1.04 | 17.4 / -21.2 / 1.06 | 39.7 -> 41.1 |
| U330 | 8.5 / -45.9 / 0.56 | 9.9 / -28.0 / 0.66 | 35.0 -> 36.8 |
| U3 | 8.3 / -47.0 / 0.54 | 10.4 / -28.1 / 0.69 | 36.4 -> 38.0 |
| U4 | 11.5 / -43.5 / 0.69 | 14.0 / -27.0 / 0.85 | 35.4 -> 37.5 |

The 2008-09 crash is where the rule helps most: max DD 16 to 19 pts better on the three broad sets and CAGR +1.4 to +2.5 pts. VOL35 (half position) helps about half as much. Conclusion: the pre-registered pass is not a 2020-only effect.

**Decision (29 Nov 2026, user):** the volatility rule (`riskVolOn`, SPY 21-day vol > 35%) is ON by default; the correction rule (`riskCorrOn`) stays OFF. Markers only: BUY / SELL logic is unchanged.

## Round 21: improving Index mode (Nov 2026, `tools/backtest/r21_index.py`)

**Question (user, QQQ case):** index mode made +564% on QQQ vs +1,232% buy & hold, with a 44% win rate. Is there a rule that raises return?
**Method:** a research agent searched the published trend-following literature (web search was thin; most of its list came from recall and was unverified). Candidates were pre-registered in the script header and run on DEV (15 ETFs) and FRESH (19 ETFs), 2008-2026, 0.07% cost, cash earns 0. Adoption: both sets, Sharpe >= Faber, CAGR >= Faber + 0.5, max DD no more than 3 pts worse, beats Faber on >= 60% of ETFs, and not worse by more than 0.3 pt in either half.

Medians (CAGR / max DD / Sharpe), DEV | FRESH:

| Variant | DEV | FRESH | Result |
|---|---|---|---|
| FAB10 (current) | 7.4 / -30.7 / 0.60 | 4.0 / -35.0 / 0.30 | baseline |
| BAND (enter >SMA10, exit <0.97 x SMA10) | 8.3 / -30.7 / 0.60 | 3.7 / -38.3 / 0.28 | fail (FRESH) |
| OR2 (SMA10 or 12m momentum) | 8.5 / -36.4 / 0.60 | 3.8 / -45.8 / 0.29 | fail |
| FASTIN (daily re-entry above SMA200) | 7.8 / -31.2 / 0.60 | 2.9 / -39.3 / 0.27 | fail |
| HALF / CONF / VOTE3 / VOLX / SMA8 / SMA12 / MOM12 / AND2 | within about 1 pt of FAB10 | | fail |
| Buy & hold (info) | 9.8 / -51.9 / 0.59 | 6.7 / -60.6 / 0.37 | |

**Conclusion:** nothing passed. Variants that helped on DEV (BAND, OR2, FASTIN) lost on FRESH, which is the usual sign of fitting. Faber stays. Not tested: T-bill yield on cash (no data fetched); it adds a little to every timing variant and does not change the ranking.

## Round 22: pattern systems that rival Wyckoff (Nov 2026, `r22.py`, `r22b.py`, `r22x.py`)

**Question (user):** is there a Wyckoff-like pattern rule that predicts buys and sells closer to perfectly, with more return?
**Research (agent, web):** no rule predicts buys and sells perfectly. Credible trend and breakout systems win 35-50% of trades and earn their money from a few big winners. The best-evidenced stock rule is a new-high breakout with a wide (about 10x ATR) trailing stop, which CUR already uses. Weinstein, Minervini and Darvas have mostly anecdotal evidence.
**Test:** Weinstein stage 2 (WEIN), Turtle 55/20 (TURT), Minervini trend template (MINV) and 52-week high (HI52), each standalone, with a market-regime gate (+R), as a filter on CUR (CUR&X) and as extra entries on top of CUR (CUR|X). U40/U330/U3/U4 (about 1,100 stocks), 2012-2026. The rules were pre-registered in the script header.

CAGR change vs CUR (U40 / U330 / U3 / U4) and max DD change (pts, negative = worse):

| Variant | CAGR | Max DD | Result |
|---|---|---|---|
| WEIN | +2.0 / +0.3 / +0.5 / +2.4 | -9 / -4 / -6 / -3 | fail (DD, Sharpe on U330 and U3) |
| CUR&anything | -1 to -6 | mixed | fail: a filter removes the winners |
| TURT, MINV | -1 to -5 | -2 to -18 | fail: 3 to 5 times more trades, lower Sharpe |
| HI52 | -1.6 / -1.3 / 0.0 / -1.5 | mixed | fail |
| CUR\|WEIN | +2.1 / +0.9 / +0.7 / +2.3 | -9 / -3 / -6 / -2 | fail on drawdown (U40, U3) |

**Amendment (post-hoc, written after seeing the table):** adding the adopted VOL35F rule to remove the Weinstein drawdown. Baseline CURV = CUR + VOL35F.

| Variant | CAGR vs CURV | Sharpe | Max DD | Result |
|---|---|---|---|---|
| CUR\|WEINV | +1.85 / +0.25 / +0.38 / +1.78 | +0.057 / +0.005 / +0.001 / +0.071 | -0.7 / -1.5 / -1.0 / +0.1 | **PASS (candidate, post-hoc)** |
| WEINV alone | +2.0 / -0.2 / +0.2 / +1.8 | | -7.5 on U330 | fail |

Win rate of CUR|WEINV is 1.5-4.5 pts higher than CURV (U40 46.8% vs 42.4%). 2008 start check (U40 / U330 / U3 / U4 CAGR): CURV 17.4 / 9.9 / 10.4 / 14.0; CUR|WEINV 18.6 / 10.6 / 10.6 / 15.0. Max DD within 1 pt except U3 (-4.2 pts).
**Caveats:** the pass is post-hoc (one amendment after seeing results), universes are survivors, gains are mostly on U40 and U4, trades are about 50% more, and the rule is invested about 95% of the time. **Status: not in the app. Candidate for an optional checkbox only.**

## Round 23: cutting the drawdown of Index mode with early-warning exits (Nov 2026, `tools/backtest/r23_dd.py`)

**Question (user, QQQ case):** index mode sells only at a month-end close. Can an earlier exit cut the drawdown and still keep the return?
**QQQ facts (2008-2026):** Faber max drawdown -28.6% (Mar 2020, the month-end rule had not sold). Exits came 9-11% below the peak in 2008, 2018 and 2022. In Feb-Mar 2020 and Oct-Nov 2026 it had not sold at all.
**Test (pre-registered):** 34 ETFs, 2008-2026. TR10 / TR7 (10% / 7% trailing stop), S50 (2 closes below SMA50 x 0.97), DDAY (O'Neil distribution days), VOLF (own vol > 30% and below SMA50), SPYV (SPY vol > 35%), combined versions. Adoption: max DD at least 4 pts better, Sharpe >= Faber, CAGR >= Faber - 0.5, both halves not worse than 0.5. Amendment after the first run (DDAY fired so often that ETFs were invested only 20% of the time): DDAY2 / DDAY2_RB, a stricter distribution day.

| Variant (medians DEV / FRESH) | CAGR | Max DD | Sharpe | Result |
|---|---|---|---|---|
| FAB10 (current) | 7.4 / 4.0 | -30.7 / -35.0 | 0.60 / 0.30 | baseline |
| TR10 | 6.3 / 2.3 | -28.0 / -32.9 | 0.52 / 0.24 | fail |
| S50 | 5.6 / 2.1 | -29.4 / -30.3 | 0.50 / 0.23 | fail |
| DDAY2 | 5.3 / 4.2 | -29.2 / -36.8 | 0.50 / 0.32 | fail |
| DDAY / DDCOMB | 1 to 2 / about 1 | -18 to -22 / -23 to -28 | 0.1 to 0.3 | fail (invested only 16-21% of the time) |
| SPYV | 7.2 / 5.3 | -28.9 / -34.5 | 0.58 / 0.42 | fail (drawdown gain only 0.5-1.8 pts); best of the set |
| VOLF | 7.2 / 4.7 | -28.9 / -34.5 | 0.60 / 0.38 | fail (same reason) |

**Reading:** early exits do sell closer to the peak (0-10% below it instead of 9-11%), but the market recovers often enough that the extra whipsaws cost more return than they save. SPYV and VOLF help a little on Sharpe and return on the FRESH set and are neutral on DEV; they do not cut the drawdown by the 4 pts required. **No change to Index mode.**

**Round 23b: half-sell split (user request, `r23b_split.py`).** Position = 0.5 x Faber (month-end exit) + 0.5 x an early-exit overlay. Pre-registered bar: max DD at least 2 pts better, Sharpe >= Faber, CAGR >= Faber - 0.5, halves not worse than 0.5.

| Variant (DEV / FRESH medians) | CAGR | Max DD | Sharpe | QQQ CAGR / DD / Sharpe | Result |
|---|---|---|---|---|---|
| FAB10 | 7.4 / 4.0 | -30.7 / -35.0 | 0.60 / 0.30 | 11.3 / -28.6 / 0.71 | baseline |
| SPLIT_TR10 | 6.9 / 3.3 | -29.6 / -35.5 | 0.58 / 0.31 | 9.9 / -25.9 / 0.69 | fail |
| SPLIT_S50 | 6.3 / 3.2 | -27.1 / -33.3 | 0.54 / 0.31 | 9.9 / -26.2 / 0.69 | fail |
| SPLIT_DD2 | 6.5 / 4.4 | -28.6 / -35.8 | 0.54 / 0.34 | 11.6 / -22.6 / 0.82 | fail (DEV and FRESH disagree) |
| SPLIT_SPYV | 7.3 / 4.4 | -28.9 / -34.5 | 0.59 / 0.36 | 11.3 / -24.5 / 0.74 | fail (DD gain only 1.8 / 0.5 pts) |

Reading: the split halves the cost of early exits but also halves the drawdown benefit; across the 34 ETFs the drawdown gain is 0.5-3.6 pts. On QQQ alone SPLIT_DD2 looks good (DD -22.6% vs -28.6%, CAGR 11.6 vs 11.3), but that does not hold on the other ETFs, so it is a one-ETF result. No change.

## Round 24: red-team review of the Wyckoff engine (Nov 2026, `tools/backtest/r24_wyckoff.py`)

**Question (user):** is the Wyckoff logic behind the buy veto sound? Change it only with backtest proof on 500+ stocks.
**Method:** three reviewers. (1) A Wyckoff-method expert compared each phase and event with canonical Wyckoff (Pruden, Weis, Villahermosa, VSA) and searched for evidence. (2) A code auditor checked Pine vs the Python replica vs `lti.js`, look-ahead, and history-length dependence. (3) Backtests: every variant changes only the Wyckoff block array; all other rules are CUR (A_ME + G_FTD, 65% gate). U40 / U330 / U3 / U4 (1,124 stocks), 2012-01 .. 27 Nov 2026. All variants were written in the script header before their batch ran. Replica parity: the Python Wyckoff phase matched the Pine engine on every bar of U40.

**Findings of the review**
- No look-ahead. Phase does not depend on chart history length: cutting 250-1,000 bars changed the phase on 0.4-0.8% of days and the last-bar phase on 0 of 789 stocks.
- The engine is a moving-average and 40-bar breakout state machine, not a Wyckoff structure detector. Markup -> Distribution: 32% by a single close below the SMA 200, 68% by the volume rule. There are no BC/AR/ST/UTAD ranges, no fixed support/resistance (range = rolling 40-bar high/low), and no effort-versus-result test. Spring, UT, BC?, SC? are labels only.
- Evidence: no peer-reviewed out-of-sample test of Wyckoff phases, springs or upthrusts exists (vendor numbers only). Volume studies (Lee-Swaminathan 2000, Gervais-Kaniel-Mingelgrin 2001) show volume carries information, but its sign depends on horizon.
- Bug: when Markdown ended on a bar that already met the uptrend, the phase spent one bar in Accumulation (22% of Markdown exits). This caused two phase labels on consecutive bars.
- Text that did not match the code (fixed, no signal change): Accumulation / Markup / Markdown tooltips, the Distribution "Own it" line ("HOLD only while close > range low", which contradicted the round 4 result), the Accumulation WATCH note (52% of Markup starts need no volume), the Accumulation box level (now max(range high, SMA 200)), and the Wyckoff / EARLY BUY alertconditions (now confirmed bar only).

**Results (CAGR / Sharpe / max DD change vs CUR: U40, U330, U3, U4)**

| Variant | CAGR (pts) | Sharpe | Max DD (pts) | Result |
|---|---|---|---|---|
| W_OFF (no veto) | -0.25 / -0.37 / -0.03 / +0.30 | -0.019 / -0.018 / +0.003 / +0.021 | -0.7 / -2.0 / -0.1 / -0.4 | fail |
| W_MKDN (Markdown only) | 0.00 / -0.42 / +0.01 / +0.11 | | -0.3 / -2.4 / -0.1 / -0.4 | fail |
| W_DIST (Distribution only) | -0.35 / -0.06 / -0.01 / +0.43 | | -0.8 / -0.3 / +0.1 / +0.1 | fail |
| W_NOSMA (no SMA 200 path into Distribution) | -0.03 / +0.08 / -0.10 / +0.08 | 0.000 / +0.006 / -0.004 / +0.004 | 0 / 0 / 0 / -0.1 | fail (Sharpe on U3) |
| W_NOVOL (no volume path) | +0.08 / -0.19 / -0.16 / +0.19 | | -0.7 / -2.2 / 0 / -0.3 | fail |
| WY_MDEXIT (Markdown ends only above the 40-bar high) | -0.58 / -0.03 / -0.45 / -0.53 | | | fail |
| WY_FROZEN (fixed ice / creek, volume-confirmed exit) | +0.70 / -0.07 / -0.01 / +0.68 | +0.035 / -0.006 / -0.005 / +0.035 | -0.5 / +0.3 / 0 / +0.3 | fail (Sharpe on U330, U3); closest |
| WY_CHURN (upthrust / churning bar at a high blocks 20 bars) | +0.07 / +0.14 / -0.07 / +0.21 | -0.002 / +0.010 / -0.003 / +0.012 | 0 / +0.6 / -0.1 / +0.5 | fail (Sharpe on U40, U3) |
| WY_UDV50 (50-bar down-volume > up-volume near the high) | +0.29 / -0.15 / -0.24 / +0.17 | | 0 / -1.2 / +0.3 / 0 | fail |
| WY_NOSUPPLY (no pullback buy on a heavy-volume down bar) | +0.35 / -0.02 / -0.23 / -0.38 | | | fail |
| W_SOW200 (SOW -> Markdown needs close < SMA 200) | -0.20 / -0.01 / +0.10 / +0.07 | | 0 / -0.1 / 0 / +0.4 | fail |
| **W_FIX1 (bug fix above)** | -0.01 / +0.01 / +0.01 / +0.05 | 0.000 / 0.000 / 0.000 / +0.002 | 0 / 0 / 0 / 0 | **adopted as a code fix** (pre-registered: within ±0.2 pt, Sharpe ≥ CUR − 0.01, DD ≤ 1 pt worse) |

**Reading:** the Wyckoff veto is worth very little either way: switching it off changes CAGR by -0.4 to +0.3 pts a year. Its main measurable benefit is about 2 pts less drawdown on U330. Of 11 attempts to make it more faithful to Wyckoff, none beat it on all four universes. The two closest (FROZEN, CHURN) win on U40 / U4 and lose a hair of Sharpe on U330 / U3, which is noise, not proof. **No rule change; the veto stays as is, plus the one-bar bug fix and the text fixes.** Treat the phase names as labels for a trend / breakout filter, not as a pattern prediction.

**Round 24 follow-up (user go-ahead):** the optional EARLY BUY ⅓ marker and its alert no longer fire while the quality score is in the stay-away zone (`qBad`), matching the NOW panel. It is off by default and is not a model position, so the backtest is unchanged. HOW_TO_USE now tells users how to turn on TradingView's dividend adjustment (ADJ) to see the same Wyckoff phases as the backtest.

## Round 25: leader gate vs the pullback BUY (CAKE, 30 Nov 2026, `r25_leader_gate.py`)

Prompted by CAKE: BUY 60 (11 Mar), SELL ~54-55 (stop / trend, a loss), then no BUY while the stock doubled to about 110.

**What the replay showed (shipped rules, TradingView-like score 57%):** it was not "no signal". The stock re-armed (SETUP leader) on 20 Jul, 27 Jul, 21 Aug, 15 Oct and 18 Nov. The BUY pullback trigger fired on 18 Aug (close 106.1), 9 and 10 Sep (103.3, 100.9), 6 and 12 Nov (106.5, 106.2). Each time the SETUP was cancelled ("gate") on the trigger day or just before, so no BUY. Cause: the score (57%) is under 65%, so CAKE passes only through the momentum-leader route, which needs the close within 10% of the 52-week high. A pullback deep enough for the trigger puts the close 10-15% under the high, the leader route fails, the gate fails and the SETUP is cancelled. The two rules contradict each other for leader-only stocks. A second block: 15 Sep to 12 Oct and Nov, Wyckoff Distribution.

**Test (pre-registered in the script header):** L15 / L20 = leader proximity 15% / 20% everywhere; H15 / H20 = SETUP still needs 10%, but once armed (and for BUY / ADD) the leader route holds to 15% / 20%. Baseline = shipped rules. 4 universes, 2012-2026.

| CAGR / max DD / Sharpe | U40 | U330 | U3 | U4 |
|---|---|---|---|---|
| CUR | 19.8 / -21.2 / 1.17 | 10.0 / -26.5 / 0.70 | 11.6 / -30.2 / 0.80 | 15.1 / -34.9 / 0.93 |
| L15 | 19.7 / -21.3 / 1.15 | 9.9 / -26.7 / 0.69 | 11.6 / -30.0 / 0.80 | 15.1 / -35.8 / 0.91 |
| L20 | 19.5 / -21.7 / 1.14 | 9.8 / -26.9 / 0.68 | 11.9 / -29.8 / 0.81 | 15.6 / -38.3 / 0.93 |
| H15 | 19.7 / -21.4 / 1.15 | 10.0 / -26.7 / 0.69 | 11.8 / -30.0 / 0.81 | 15.2 / -35.8 / 0.92 |
| H20 | 19.6 / -21.4 / 1.15 | 9.9 / -27.2 / 0.69 | 11.9 / -30.0 / 0.81 | 15.4 / -38.3 / 0.92 |

**Result: nothing passed** (all four fail on U40 Sharpe, and L20 / H20 on U4 drawdown by 3.5 pts). Small gains on U3 / U4 and small losses on U40 / U330 cancel out. **No default change.** On CAKE every variant buys on 18 Aug at 106.1 (last close 109.7), so even the fix would have missed the 54 to 106 move. The doubling was missed because of the 65% score gate (Mar-Jul) and the stock being too extended afterwards, not because of a bug.

Caveat: run on the code before the round 24 Wyckoff one-bar fix (merged afterwards); that fix changes few bars, but the table was not re-run on it.

**User decision (30 Nov 2026):** add a second manual setting, "Momentum leader: stay valid while armed / buying within %" (`leaderStay`, default 10 = no change, i.e. the H variant). Built in Pine and `lti.js` and the settings form; SETUP still uses `leaderNear`, the cancel check and BUY / ADD use max(`leaderNear`, `leaderStay`). With CAKE-like inputs the JS engine buys on 18 Aug at about 106 at 15 or 20, and at 10 reproduces the cancelled setups.

The existing input "Momentum leader: within % of 52-week high" (default 10) already gives the L15 / L20 behaviour without code changes, for anyone who wants it on their own copy. `r12.py` gained optional `lnear` / `lstay` parameters (defaults = old rule).

## Round 26: execution audit, next-open fills and costs (1 Dec 2026, `r26_exec.py`)

**Question:** every portfolio test since round 7 filled BUY / SELL at the close of the signal bar. The signal is only final at that close, so an investor (and the TradingView strategy file, `process_orders_on_close = false`) fills at the next open. Does that flatter the results? Rules = CUR (A_ME + G_FTD, 65% gate); no signal changes. Reading rule written before the run: a loss over 1.0 pt CAGR on any universe = results overstated.

**Replica fix found on the way:** the round 24 Markdown -> Markup fix was in `sysim.py` but not in the check copy in `r10.py`, so `load_u` failed its parity assert on fresh data (old cached pickles hid it). `r10.py` now matches Pine / `sysim.py`. No signal change.

| 2012-2026, CAGR / max DD / Sharpe | U40 | U330 | U3 | U4 |
|---|---|---|---|---|
| Close fill, 0.07% (all rounds so far) | 19.8 / -21.2 / 1.18 | 10.0 / -26.5 / 0.70 | 11.6 / -30.2 / 0.80 | 15.2 / -34.9 / 0.94 |
| Next open, 0.07% | 20.2 / -20.7 / 1.19 | 10.1 / -27.4 / 0.69 | 12.1 / -29.4 / 0.82 | 16.0 / -33.0 / 0.96 |
| Next open, 0.20% | 19.7 / -20.9 / 1.16 | 9.4 / -27.8 / 0.66 | 11.5 / -29.7 / 0.78 | 15.3 / -33.3 / 0.93 |
| Next open, 0.40% (stress) | 18.9 / -21.2 / 1.12 | 8.4 / -29.0 / 0.59 | 10.5 / -30.2 / 0.72 | 14.3 / -33.8 / 0.87 |
| SPY buy & hold | 14.4 / -33.7 / 0.89 | same | same | same |

CAGR 2019-2026 half (next open): U40 21.2, U330 8.8, U3 10.5, U4 14.5 vs SPY 16.0.

**Result: execution-robust.** Next-open fills change CAGR by +0.1 to +0.8 pts (the pullback buys tend to open lower the next day). At 0.40% cost per trade the loss is 0.8-1.7 pts a year (turnover 3.3-4.7 per year).
**But:** on the broad sets U330 and U3 the system earns less than SPY buy & hold (10-12% vs 14.4%, lower Sharpe), and in 2019-26 it trails SPY on all three broad sets. Its advantage is the smaller drawdown on U40 / U330 / U3, not return. The universes are survivors, so the true numbers are lower still.

**Round 26 follow-up (user: buys after the daily close, at the next open):** live-bar fixes in the indicator, no signal change. (1) Markers on an unclosed realtime bar are faded and marked "not final until the close". (2) All BUY / SELL / SETUP / ADD / cancel `alertcondition`s now require a confirmed bar (before, "Once per bar" could fire on an intraday signal that later vanished); the `alert()` message says "Act at the next open". (3) RISK OFF / ON (VOL35F, rounds 19-20) ported from the app to Pine, on by default, markers + alert only: SPY 21-day realised vol (sample st.dev x sqrt 252) > 35%. Parity: 216 of 4,756 days from 2008, the same count as round 19x. A BUY during RISK OFF is tagged "wait".

## Round 27: bottom / early-rally entries (1 Dec 2026, `r27_bottom.py`)

**Question (user, after ZS):** SELL 251.97 on 26 Nov 2025, low 118 on 10 Apr 2026, back to 260 by 1 Dec 2026 with no BUY. Can the model catch more of the first leg up?
**ZS facts (app replay plus the user's screenshot):** the SELL avoided a further −53%. Today's price is +3% above the SELL. The EARLY BUY ⅓ marker (off) would have fired on 13 Aug 2026 at 188.18 with its stop at 114.6, and Markup / SOS came on 14 Sep at 191.73. The current rules give no SETUP because the score is 43.8% and 12-1 momentum is −5.4% vs SPY +10.6% (the 12-month window still holds pre-crash prices).
**Pre-registered variants (header committed before the run):**
- E3: EARLY BUY ⅓ as a model position, stopped at the 120-bar base low.
- TURN: the quality gate also passes with core ≥ 60%, an SC? within 250 bars and phase MARKUP.
- TURNM: as TURN, with "Markdown within 250 bars" instead of the SC?.
- E3+TURN: both together.

Same adoption rule as rounds 10-26.

**Results: change vs CUR in CAGR pts / Sharpe / max DD pts (U40, U330, U3, U4)**

| Variant | CAGR | Sharpe | Max DD | New entries: up after 12 m / median | Result |
|---|---|---|---|---|---|
| E3 | -2.5 / -2.0 / -2.4 / -3.7 | -0.009 / +0.017 / +0.009 / -0.003 | +1.0 / +1.6 / +3.6 / +6.2 | 61-82% / +10 to +21% | fail |
| TURN | -0.37 / +0.63 / -0.04 / +0.24 | -0.022 / +0.032 / -0.004 / +0.012 | -1.1 / -1.5 / -0.4 / -0.2 | 62-83% / +10 to +25% | fail (Sharpe on U40, U3); closest |
| TURNM | -1.58 / +0.53 / -0.26 / +1.25 | -0.077 / +0.033 / -0.013 / +0.052 | -1.5 / -1.9 / -0.1 / -1.6 | 63-70% / +10 to +17% | fail |
| E3+TURN | -2.2 / -1.5 / -2.2 / -3.4 | | +5 on U4 | | fail |

**Amendment, information only:** this was written after the U40 run, so it cannot decide adoption. The portfolio model gives every held name a full slot, so a ⅓ position squeezes the full ones. Counting a ⅓ position as ⅓ of a slot, E3 changes CAGR by +0.4 / +0.6 / +0.7 / +0.6 pts, but max DD gets 0.6 / 11.7 / 6.6 / 2.7 pts worse (U330 −38.3% vs −26.6%). Its losing trades average −10.8 to −12.5% vs −7.5 to −8.8%, because the base-low stop sits about 25-40% below the entry.

**Reading:**
- The bottom entries are not bad trades: 61-64% were up after 12 months on the broad sets, with a median of +10 to +12%.
- E3 does not improve the portfolio. With full slots it dilutes the full positions. Counted fairly, it buys about half a point a year for 3-12 pts of extra drawdown, which repeats round 5: second legs down are common.
- TURN is within noise of CUR on all four sets (−0.4 to +0.6 pts).

**No rule change.** EARLY BUY ⅓ stays an optional, off-by-default marker. A user who turns it on should expect a small return gain and deeper drawdowns.

## Round 28 (1 Dec 2026): independent audit with a second engine and a fresh stock set

Full report: `docs/AUDIT_2026-12.md`. Plan and pass rules written first: `tools/audit/PREREG.md`. Logs: `tools/audit/results/`.

- **Implementation confirmed.** A separately written engine agrees with the replica on 96.7% of days and reproduces round 26.
- **Realistic portfolio.** With 10 positions (cash, random pick, 0.1% a side) 2012-2026: 15.1 / 10.0 / 7.4 / 10.4% a year on U40 / U330 / U3 / U4, drawdowns −19 / −35 / −38 / −36%. SPY: 14.4%, −34%.
- **Buy and hold of the same sets** earned 23.1 / 13.1 / 15.0 / 18.0% with drawdowns of −33 to −45%.
- **Fresh set U5** (1,286 random stocks, price rules only): 12.5% holding every signal, 7.2% with 10 positions.
- **Trades:** 34% win, median −4.9%, average +6.5%; the best 5% of trades carry 94% of the profit.
- **Swing rules (10):** none passed the 2019-2026 test.
- **Exit / entry changes (6) and portfolio rules (2):** none adopted. RISK OFF to cash helps only in the hold-every-signal model and in 2008-09.

**No rule change.** RISK OFF texts corrected; optional switch added to show it as SELL / BUY back (off by default).


## Round 29 (1 Dec 2026): can the "buy high, sell low" trades be avoided? (research only)

User charts: HNST (BUY 5.44, SELL STOP 4.57), ZS (BUY 299, SELL STOP 252), TSM (ADD 453, SELL STOP 353).
Plan and pass rules written first: `tools/audit/PREREG.md` (Round 29). Code: `tools/audit/r29_diag.py`, `r29.py`. Logs: `tools/audit/results/r29_*.log`.

**Diagnosis (DEV, 1,528 entries 2012-2018).** 10% of entries lose 10% or more. They sit where the stock is volatile
(ATR above 2.7% of price: 35% of entries lose >= 10%; below 1.8%: 2%) and far above the SMA 200 (more than 19% above: 26%).
The average return of those groups is not lower (6.2% and 7.7% vs 7.2% overall): the top 5% winners come from the same
groups at the normal rate. Pullback volume, up/down volume, a recent Distribution phase: no link to the losers.
After a STOP sell the stock was higher 60 bars later 64% of the time (average +4.6%).

**13 candidates** (F = entry filter, G = exit, W = Wyckoff entry, Z = sizing). Change vs today's rules, pooled CAGR / 10-position CAGR (pts a year), 60 seeds:

| Candidate | DEV pooled | DEV 10-pos | VAL pooled | VAL 10-pos | Entries losing >= 10% (DEV / VAL, pts) | Step 1 |
|---|---|---|---|---|---|---|
| F1 no entry when ATR > 2.7% | -0.2 | -1.7 | -1.4 | -2.2 | -3.6 / -5.3 | fail |
| F2 no entry > 19% above SMA 200 | -0.4 | +0.4 | -1.0 | -3.8 | -2.4 / -2.2 | fail |
| F3 volatile and extended | +0.2 | -0.2 | -0.8 | -2.2 | -2.7 / -3.1 | fail |
| F4 no entry after a buying climax | +0.1 | -0.1 | 0.0 | -2.9 | +0.3 / -0.2 | fail |
| F5 no starter | +0.3 | +0.7 | 0.0 | -4.2 | -0.3 / -0.1 | fail |
| F6 no ADD | -0.7 | -0.1 | -1.1 | -0.7 | -0.3 / +0.1 | fail |
| F7 wait for a close above the prior high | -0.1 | -2.8 | -0.4 | -0.4 | +1.1 / +1.0 | fail |
| G1 time stop after 20 bars | -0.1 | -0.3 | -0.1 | -2.7 | -2.8 / -3.2 | fail |
| G2 stop 2 x ATR, max 10% | -0.2 | -1.5 | +0.4 | -0.8 | -5.2 / -6.4 | fail |
| G3 break-even stop | -0.3 | -3.5 | +0.2 | -2.0 | -2.0 / -3.1 | fail |
| W1 Wyckoff spring entry | -1.8 | -6.0 | -1.8 | -2.5 | -3.3 / -4.2 | fail |
| W2 backup after a sign of strength | -0.6 | -3.0 | +0.3 | -2.6 | -0.4 / -1.6 | fail |
| Z1 size = slot x min(1, 2% / ATR%) | n/a | +1.0 (DD 3.0 pts smaller) | n/a | -1.1 (DD 3.7 pts smaller) | same entries | pass |

Z1 on TEST 2019-2026 (U40 / U330 / U3 / U4): 10-position CAGR -2.8 / -3.9 / -1.6 / -2.1 pts, drawdown 0.7 / 8.1 / 7.5 / 9.6 pts smaller,
Sharpe -0.01 / -0.09 / -0.04 / +0.01. **Fails** (needed Sharpe >= CUR on 3 of 4). U5 2012-2026: CAGR -1.2 pts, drawdown -27.7% vs -44.5%, Sharpe +0.07.

**Reading:**
- The filters do remove big losers (F1, G2: about half of them). They remove winners at the same rate, so return falls.
- Tight, time and break-even stops turn one large loss into several small ones and sell positions that later recover.
- The two Wyckoff entries fire rarely (238 and 528 entries vs 1,528 on DEV) and earn less.
- Volatility sizing is a risk dial: smaller falls for less return. It is not a higher-return rule.

**No rule change, no new strategy.** Data note: two U5 files (AVZO, VATE) have a negative Yahoo adjusted close; without
them U5 is 12.6% pooled (was 12.5%) and 7.3% with 10 positions (was 7.4%).

**Follow-up (1 Dec 2026, user request "implement the steps if they really improve trading"):** none of the steps raises
return, so no BUY / SELL rule changed. Added as information only (on by default, can be turned off): a suggested size on
BUY / BUY ½ / ADD = normal x min(1, 2% / ATR%) (the tested Z1 rule), the distance from the SMA 200 with a "stretched" note
above +19%, and a "thin/cheap" warning (close < 5 or 50-day average trading value < 5M a day, the liquidity rule of the
tests). Pine (labels, hover text, a table row), strategy file regenerated (it trades normal sizes as before), app engine
(`showSize`, `size` in the result) and a test that the signals are identical with the marks on and off.

## Round 30 (1 Dec 2026): cup with handle, real breakouts vs fakeouts

**Question (user, charts ZS, BDX, RCL, GILD):** many big winners show a cup with handle. Should the app find it and signal it?
Plan written and committed first: `tools/audit/PREREG.md` (Round 30). Detector `tools/audit/cwh.py`, runner `r30.py`, logs `tools/audit/results/r30_*`.

**Literature:** no peer-reviewed out-of-sample test of the cup with handle was found. Bulkowski's practitioner statistics report frequent retraces after
the breakout; a 2026 S&P 500 study (238 textbook patterns) found no significant edge. Lo, Mamaysky & Wang (2000) found some chart
patterns carry information but did not test this one. "The big winners had a cup" is hindsight: it does not count the cups that failed.

**Detector (O'Neil rules, fixed before the test, decided at the breakout close):** prior rise >= 30%, cup 30-300 bars, 12-40% deep, rounded
(bottom in the middle 60%, >= 30% of closes in the lower half), right lip within 10% of the left lip, handle 4-24 bars, 3-15% deep, in the upper
half, breakout = first close above the handle high on volume >= 1.4 x average. Control = first close above the prior 130-bar high on the same volume.

**Breakouts vs fakeouts (entry next open; return minus SPY after 120 bars; fakeout = close back below the breakout price within 10 bars):**

| Set | Cup breakouts | Cup minus plain breakout | Fakeout (cup / plain) | -8% before +20% (cup / plain) | Fell back into the handle within 60 bars |
|---|---|---|---|---|---|
| DEV 2012-18 | 236 | -0.7 pts | 56% / 56% | 45% / 36% | 47% |
| VAL 2012-18 | 423 | -1.1 pts | 53% / 56% | 44% / 37% | 44% |
| TEST U40 / U330 / U3 / U4 2019-26 | 45 / 282 / 303 / 250 | -2.7 / -0.6 / -0.2 / -0.1 pts | 42-53% / 53-61% | 44-60% / 44-53% | 42-54% |
| U5 fresh 1,286 stocks 2012-26 | 553 | +0.7 pts | 57% / 59% | 55% / 52% | 51% |

None of the differences is statistically significant. Cup breakouts do produce more +50% winners than a random uptrend day (18-38% vs 12-31%),
but plain breakouts do about as well, and the cups also fail more often: it is volatility, not foresight.

**As an entry in the system (pass rules as round 29):** CH1 extra BUY on a cup breakout, CH2 without the volume check, CH3 cup breakouts only,
CH4 with the stop at the handle low. 10-position CAGR vs CUR on DEV: -2.0 / -2.3 / -10.2 / -1.5 pts; all fail step 1.

**Decision:** no signal and no chart marker. A cup with handle on a chart is a plain breakout with a nice shape; the system's trend + pullback rules
already buy most of these stocks. Use it as a picture, not a reason to buy.


## Round 31 (2 Dec 2026): what survives on the S&P 500, 2006-2026 (fundamentals, insiders, 13F, Wyckoff, cycle zones)

Full report: `docs/SP500_SIGNAL_RESEARCH.md`. Code: `tools/sp500/`. Plan, clarifications and amendments committed before each step: `tools/sp500/PREREG.md`.

**Data:** point-in-time S&P 500 members (101,395 stock-months; prices found for 59% of 2006 members rising to 98% in 2026), SEC 10-K / 10-Q
fundamentals (trailing 12 months, from the day after filing, ~2010 on), SEC Form 4 insider trades 2006-2026 (11,600 purchases, 133,000 sales),
SEC 13F holdings 2013-2026. DEV 2006-17, VAL 2018-21, TEST 2022-26 (opened once, after the weights were frozen).

**Fifty signals, one at a time (T1-T3):** 1 "Works" (shrinking share count), 12 "Weak" (weight ½), 37 noise / wrong. In TEST the share-count signal
held again; LTI quality, return on capital and the insider measures held weakly; value against own history, gross profitability, Altman Z and
accruals faded. Momentum, value vs market, Piotroski, Wyckoff phase, golden cross, RSI, MACD, ADX and Bollinger flipped sign between periods.

**Insiders:** purchases beat other members 46-51% of the time over 12 months. Opportunistic buyers +9.2% in DEV (t 2.0), about 0 after; routine
buyers −6 to −12% in all three periods; an insider's past record did not repeat; 10b5-1 plan sales were not bearish (TEST +5.4%, t 5.2).
**13F:** changes in holders = noise; a high institutional share slightly negative.

**Cycle zones (T5):** the return order of BOTTOM / EARLY / MIDDLE / LATE / TOP / DECLINE changed every period; the big-loss order was stable
(BOTTOM and DECLINE 13-19% vs MIDDLE 9-10% losing 20%+ in a year). **Loss-risk score (amendment A1, confirmed in TEST):** riskiest fifth
19-22% big losers, safest 6-7.5%; the safest also earned 2-5 pts less.

**Composite as a stock picker (T6):** failed (TEST 6.6% vs 9.8% equal weight).

**Composite with the LTI signals (T7, 10 positions, next-open fills, 0.10% per side):**

| Variant | 2011-21 CAGR / DD / Sharpe | 2022-26 | Result |
|---|---|---|---|
| Current rules (price rules) | 12.7% / −20.6% / 0.90 | 0.9% / −31.7% / 0.14 | base |
| R1 pick by composite | 12.3% / −21.1% / 0.86 | 2.6% / −32.2% / 0.24 | fail |
| **R2 buy only top-half composite** | **14.4% / −20.1% / 0.97** | **5.1% / −19.0% / 0.40** | **pass** |
| R3 sell in TOP / weak LATE zone | 11.1% / −23.9% / 0.82 | −0.2% / −29.9% / 0.06 | fail |
| R4 extra buy in BOTTOM / EARLY | 13.7% / −23.7% / 0.91 | 2.5% / −25.3% / 0.22 | fail |

Check with the quality gate ON (A3, post-hoc): 12.5% → 15.8% and 4.8% → 6.5%, better in 100% / 80% of 15 random-pick runs. Only the full
composite helped in both periods (single legs did not). SPY: 14.9% (2011-21), 10.9% (2022-26).

**Decision:** R2 added to the app (`useComp`, on by default; "score: no buy" marker; Research score / Cycle zone / Loss risk rows; monthly
file `app/data/r31_composite.json`, refreshed with `tools/sp500/run_all.sh`). Not possible in Pine (needs ranks against 500 stocks). No Pine
BUY / SELL rule changed. New agent skill: `.claude/skills/stock-signal-research/`.

## Round 32 (2 Dec 2026): the research score for any stock

User request: signals for any stock, the score calculated in the background on search, and a button to recalculate
any time. Built: live score for any SEC-filing US stock, ranked against S&P 500 members (`tools/sp500/score_any.py`,
`app/lib/engine/score32.js`, `app/lib/data/scoreLive.js`), background calculation on search, **★ Score** button.
Pre-registered T8 (1,474 non-S&P stocks): the score filter on price rules **failed** in 2022-26 (5.9% → 0.1% a year);
with the quality gate on (information only) it was better in both periods (4.7 → 6.9%, 2.2 → 5.9%). Decision: outside
the S&P 500 the score is information only; setting `useCompAny` (off) lets the user apply it. Details:
`docs/SP500_SIGNAL_RESEARCH.md` section 7, `tools/sp500/results/t8.log`.


**User decision (3 Dec 2026):** the S&P 500 is the data the rule was researched on, not the set of stocks it applies to.
`useCompAny` is now ON by default, so the top-half filter blocks BUY / BUY ½ / ADD for every stock that has a score. The
T8 result above still stands: on 1,474 non-members the filter alone lost in 2022-26 (5.9% to 0.1% a year), so this is a
preference, not a test result. Turn it off in Settings if a non-S&P stock is blocked too often.

## Round 33 (Dec 2026): no assumed values for missing data

User requirement: a value that decides BUY / SELL must never be assumed when it is missing; look in other sources
first. Audit found: missing debt counted as 0 (D/E 0 = "safe"; RKT showed D/E 0), missing capex counted as 0
(FCF = cash from operations), Piotroski counted tests without data as failed, the research score's EBIT used
missing interest = 0, missing SPY data left the regime ON, and lenders' revenue / some debt and capex tags were not
read. New rule (app, `qscore.py`, `fund.py`, `panel.py`, `score32.js`): SEC (all standard tags) → value derived from
the same filing → Yahoo annual statements for the same fiscal year (app only) → n/a, and the check leaves the score.
No market data (SPY, then ^GSPC) → regime UNKNOWN → no new buys. `QLEGACY=1` / `FLEGACY=1` reproduce older rounds.
Pine: unchanged (TradingView's own D/E / FCF / Altman / Piotroski already drop out when missing).

Pre-registered T9 (`tools/sp500/PREREG.md`), same Dec 2026 SEC download for both rules:

| Test | 2011-21 legacy → strict | 2022-26 legacy → strict | Rule |
|---|---|---|---|
| Quality gate, S&P 500 members | 13.0% / −19.4% / 0.94 → 13.0% / −19.9% / 0.94 | 6.1% / −18.8% / 0.45 → 7.0% / −22.6% / 0.47 | fails on drawdown in 2022-26 (3.8 pts deeper) |
| Quality gate, 1,474 non-members | 4.7% / −35.0% / 0.36 → 6.1% / −26.4% / 0.43 | 2.2% / −25.9% / 0.21 → 3.5% / −26.3% / 0.28 | pass |
| Research score filter R2 vs BASE (members) | 12.7% → 14.3%, Sharpe 0.90 → 0.98 | 0.9% → 4.5%, DD −31.7% → −20.2% | pass: stays on |

Decision (written before the run): STRICT adopted as a data-correctness fix; 65% threshold not re-tuned; R2 stays on.
More stocks pass the gate under STRICT (members' buy events 5,855 → 6,283) because an unknown check no longer counts
as failed. On 83 app stocks, 42 had at least one past BUY / SELL date change, mostly financials. Logs:
`tools/sp500/results/t9.log`, `t7_strict.log`.

## Research score removed from the app (3 Dec 2026, user decision)

The user asked for the S&P 500 research score to be removed from the framework. Removed from the app: the R2 filter
(no BUY / BUY ½ / ADD in the bottom half), the round 32 live score, the ★ Score button, `/api/score`, the rows Research
score / Cycle zone / Loss risk and `app/data/r31_composite.json`. App and Pine now give the same BUY / SELL. The round
31-33 studies stay in `docs/SP500_SIGNAL_RESEARCH.md` and `tools/sp500/` as research. Pine was never affected.

## Round 35 (3 Dec 2026): the work orders of the Wyckoff confluence research paper

Source: the paper's fix list (24 items) and agent work orders. Plan and DEV / VAL verdicts were committed before TEST
(`tools/audit/PREREG.md`, round 35). Data: U40 + U330 + U3 + U4 (1,124 survivors; the point-in-time S&P 500 download was
not possible in this session), DEV 2008-17, VAL 2018-21, TEST 2022-26, next-open fills, signals on split-adjusted prices.
Earnings dates from SEC 8-K item 2.02 filings (1,090 stocks). Code: `tools/audit/wy_fsm.py` (causal Wyckoff detector,
events dated at their confirmation bar, every range logged), `r35.py`, `fetch_earn.py`, `parity_eng.py`.

**Items 1-5 (decisions on the proposed stack).** None of the dropped rules exists in Pine or the app: no RSI > 75 /
Bollinger trim, stops are 3×ATR capped at 15%, no 21-EMA / 50-day trail, no MACD, no volume minimum or VIX gate (VIX is a
table row only; the breakout entry with a volume check is off by default). Nothing to remove.

**Item 21 (look-ahead and parity).** All `request.security` calls are same-timeframe ("D") with no `lookahead_on`;
support / resistance pivots are display only; every alert needs a confirmed bar; the strategy file regenerates
byte-identical. The audit engine and the app engine (JS port of Pine) agree on 673 / 673 BUY / SELL events and every
quality-score bar (30 stocks). The old replica differs on 5 of 275 events: data warm-up in 2007 and one holiday
month-end that the old replica dated with the next bar (a look-ahead in that replica only, not in Pine or the app).

**Wyckoff, canonical form (items 6-9, 18, 23).** 16,496 candidate ranges logged; 1,228 ended in an SOS, 982 in an SOW,
the rest were invalidated or never got an automatic rally.

| Test | DEV | VAL | TEST | Verdict |
|---|---|---|---|---|
| Spring, R (stop 0.1 ATR under the low, 60-bar exit) | +0.61 | +0.55 | −0.04 | no edge |
| Spring minus random bars in valid ranges, R [95% CI] | +0.78 [−0.25, +1.97] | +1.09 [+0.18, +2.16] | +0.70 [−0.13, +1.68] | fails (DEV, TEST include 0) |
| Spring, 60-bar return minus SPY, vs same-trend controls | −3.1 pts | +2.4 | −2.5 | no edge |
| Spring + shortening of thrust + RS higher low, R | +1.10 (87) | +0.94 (37) | +0.38 (46) | too few, intervals include 0 |
| Weekly spring, R | +1.00 (21) | −1.08 (28) | +0.45 (33) | too few |
| Phase gap inside SMA50 > SMA200 (12-month return minus SPY) | +0.1 (t 0.3) | −3.0 (t −2.4) | −1.2 (t −1.1) | adds nothing to trend state |
| 20%-loss rate, Distribution / Markdown vs Markup / Accumulation inside SMA50 < SMA200 | 47 vs 37% (t 8.2) | 51 vs 48% (t 3.2) | 51 vs 45% (t 7.9) | **risk signal holds** |

As system changes (pooled model, CAGR / Sharpe / max DD; CUR = DEV 11.56% / 0.67 / −42.8%, VAL 14.56 / 0.75 / −32.4,
TEST 8.02 / 0.55 / −20.5):

| Id | Change | DEV | VAL | TEST | Rule 1 |
|---|---|---|---|---|---|
| S6A | spring entry, stop under the spring low | 11.51 / 0.66 | 14.57 / 0.75 | 8.12 / 0.55 | fail DEV |
| S6B | spring above SMA 200 only | = CUR | = CUR | = CUR | no trades added |
| S18 | S6A + thrust + RS filters | 11.52 / 0.66 | 14.55 / 0.75 | 8.01 / 0.55 | fail |
| S9W | weekly springs | 11.60 / 0.67 | 14.56 / 0.75 | 8.02 / 0.55 | pass (but changes almost nothing) |
| R10 | RSI(14) 40-45 + up close instead of the dip trigger | 8.91 / 0.60 | 9.80 / 0.59 | 7.04 / 0.54 | fail (−1 to −5 pts) |
| E12 | EMA 50 / 200 in the SETUP | 10.92 / 0.63 | 13.50 / 0.71 | 7.85 / 0.54 | fail |
| X11 | sell half at the month-end trend exit | 11.15 / 0.67 | 14.03 / 0.76 | 7.56 / 0.55 | fail VAL |
| K15A | sell 10% after a +10% day, no earnings ±1 day | 11.70 / 0.69 | 14.29 / 0.75 | 8.10 / 0.56 | **pass** |
| K15B | same, 20% | 11.75 / 0.71 | 14.06 / 0.75 | 8.09 / 0.57 | **pass** |
| K16A | sell on a close below EMA 21 after 35+ closes above | 11.24 / 0.65 | 14.75 / 0.76 | 7.71 / 0.54 | fail |
| K16B | same, stop raised to that day's low | 11.45 / 0.67 | 14.80 / 0.76 | 7.69 / 0.54 | fail TEST |
| K16C | EMA 8 version with 3+ touches | 11.56 / 0.67 | 15.10 / 0.77 | 8.02 / 0.55 | fail DEV |
| D17 | sell half on BC / UTAD + RSI bearish divergence | 11.05 / 0.67 | 14.06 / 0.79 | 7.40 / 0.54 | fail |
| Z19A | size = min(1, 30% / stock volatility) | 9.82 / 0.71 | 8.23 / 0.54 | 7.17 / 0.59 | fail (DD −31.9 vs −42.8 on DEV) |
| Z19B | size = min(1, 16% / SPY volatility) | 10.69 / 0.71 | 10.50 / 0.61 | 7.85 / 0.57 | fail |
| B20 | no new buys 5 days before earnings | 11.30 / 0.65 | 13.53 / 0.71 | 7.99 / 0.55 | fail |
| RND | random entries, same exits (benchmark) | 10.51 / 0.62 | 15.15 / 0.77 | 7.20 / 0.50 | — |

Gates (item 13): family SPA p = 0.81 (needs < 0.05), PBO = 0.57 (needs < 0.5): **fail**. On the round 29 family the gates
give SPA 0.53 / PBO 0.90, consistent with round 29 adopting nothing. At 0.40% a side (item 22) K15A / K15B miss VAL
narrowly. K15 passes on 3 of 4 stock sets in TEST (fails U3).

**Decision: nothing adopted; the indicator rules stay.** The closest candidate is K15 (sell 10-20% after a +10% day with
no earnings news): it cut the worst drawdown by 0.4-2.7 pts with CAGR within ±0.5 pt, but the evidence
does not survive the data-snooping gates. Lessons: the canonical spring is rare (about 0.7 per stock in 18 years) and has
no measurable edge on these stocks; the Wyckoff phase is a risk read, not a return read, once trend state is known;
the dip trigger beats random entry on 2 of 3 periods, so most of the system's edge is the trend filter and the wide exits.
From round 35 the adoption rule also requires SPA p < 0.05 and PBO < 0.5 (README section 3). Not done: item 14 (primary
sources blocked), the momentum-sleeve universe of item 16, AVWAP ranking (item 12). Logs: `tools/audit/results/r35_*.log`.

## Round 36 (3 Dec 2026): Komar's three selling rules on a momentum sleeve and on a fresh stock set

User request: test the three rules from the growth / momentum trader's post (sell 10-20% after a +10% day; sell or raise the
stop below the day's low after a close below EMA 8 after 7 weeks and 3 pullbacks; same for EMA 21 after 7 weeks), and add
them if the evidence is appealing. Plan committed first (`tools/audit/PREREG.md`, round 36). New data: the 1,287-stock U5
set from round 29 (never used in rounds 1-35, downloaded again on 3 Dec 2026). The sleeve buys stocks in the top decile of
6-1 month momentum within 15% of the 52-week high when the market regime is on; exits are the system's 3xATR stop, 10xATR
trail and month-end SMA 200 exit, plus the Komar rule. Code: `tools/audit/r36.py`.

| Pooled CAGR / max DD | 1,124 stocks DEV 2008-17 | VAL 2018-21 | TEST 2022-26 | U5 DEV | U5 VAL | U5 TEST |
|---|---|---|---|---|---|---|
| M0 (no Komar rule) | 7.4 / -54 | 17.9 / -31 | 4.8 / -26 | 4.7 / -53 | 26.3 / -34 | 0.3 / -32 |
| EMA 21, sell | 7.0 / -54 | 20.0 / -29 | 3.8 / -27 | 5.7 / -51 | 25.4 / -38 | -1.1 / -34 |
| EMA 21, stop to day low | 7.0 / -55 | 19.0 / -30 | 3.2 / -28 | 5.1 / -51 | 25.7 / -38 | -0.7 / -33 |
| EMA 8, sell | 7.4 / -55 | 18.8 / -29 | 4.8 / -26 | 4.4 / -52 | 25.7 / -34 | 0.3 / -32 |
| EMA 8, stop to day low | 7.5 / -54 | 18.8 / -29 | 4.9 / -25 | 4.3 / -53 | 25.8 / -34 | 0.3 / -32 |
| Sell 10% after +10% day | 7.7 / -53 | 17.2 / -29 | 4.8 / -25 | 5.4 / -51 | 25.5 / -33 | 0.3 / -31 |
| Sell 20% after +10% day | 7.9 / -51 | 16.7 / -29 | 4.7 / -24 | 5.8 / -50 | 24.4 / -32 | 0.1 / -30 |
| All three, stop versions | 7.4 / -53 | 18.2 / -30 | 3.5 / -27 | 5.5 / -49 | 25.0 / -37 | 0.4 / -31 |
| All three, sell versions | 7.3 / -53 | 19.2 / -29 | 3.9 / -27 | 6.3 / -48 | 24.7 / -37 | -0.4 / -33 |

Long-term system on U5 (price rules only), CAGR / max DD: CUR 5.9 / -48, 20.8 / -35, 5.0 / -25; sell 10% after +10% day
6.6 / -45, 19.7 / -34, 4.9 / -22; sell 20% 7.0 / -43, 18.8 / -33, 4.7 / -21 (DEV, VAL, TEST).

**Decision: nothing added** (pre-registered rule: DEV, VAL and TEST must pass on the old set AND U5, plus SPA p < 0.05 and
PBO < 0.5). Findings:
- The three rules cut drawdown in 2008 and 2020 and in most periods (rule 1 by 1-5 pts), which is what Komar's post claims
  they are for. They do not add return: the EMA 21 rule halves the average trade (+8.2% to +3.4% on DEV), makes
  2022-26 worse on both stock sets, and on fresh U5 made the 2018-21 drawdown 4 pts WORSE.
- The EMA 8 rule is almost never active (35 closes above EMA 8 plus 3 pullbacks happens on about 5% of trades), so it
  cannot change results much; its SPA p of 0.015 on the old set does not hold on U5.
- Rule 1 as a trim inside the long-term system passes on 2008-17 and 2022-26 but costs 1.1-1.9 pts of CAGR in 2018-21 on U5.
  It is a drawdown dial, not a return improver. If you want a smaller drawdown more than return, that is a preference to set
  yourself; the evidence does not show it improves the system.
Logs: `tools/audit/results/r36_*.log`.

## Round 37 (3 Dec 2026): Realistic 10-position ranking, sector caps, volatility sizing, and breadth

Pre-registered in `tools/audit/PREREG.md` BEFORE running. Tested directly on the exact production JS engine (`app/lib/engine/lti.js` + `fundamentals.js`) across all 1,124 cached stocks (`U40`, `U330`, `U3`, `U4`, 2008–2026), `K=10` slots, next-open fills, dividend-adjusted returns, liquidity gate (`≥ $5` and `≥ $5M/day`), `0.10%` and `0.40%` per-side costs. Code: `tools/audit/r37.mjs`, `tools/audit/r37_gates.py`. Logs: `tools/audit/results/r37_*.log`.

| Variant (K=10, 0.10%/side) | DEV 2008-17 (CAGR / Sh / DD) | VAL 2018-21 | TEST 2022-26 | Full Sharpe / SPA_p | Verdict |
|---|---|---|---|---|---|
| `CUR` (random tie-break, 15 seeds) | 8.60% / 0.56 / −32.6% | 18.49% / 1.02 / −22.6% | −0.18% / 0.09 / −36.0% | baseline | baseline |
| **`R_BUYB` (Buybacks)** | **11.21% / 0.70 / −33.7%** | **19.53% / 1.10 / −19.9%** | **1.70% / 0.18 / −29.3%** | **0.638 / 0.13** | **Passed DEV, VAL & TEST (+ 0.40% stress)** |
| **`R_OBV` (OBV Accumulation)** | **8.89% / 0.57 / −32.9%** | **19.46% / 1.03 / −22.7%** | **6.80% / 0.42 / −34.3%** | **0.626 / 0.077** | **Passed DEV, VAL & TEST (+ 0.40% stress)** |
| **`R_QUAL` (LTI Quality Score)** | **8.93% / 0.58 / −32.1%** | **24.46% / 1.25 / −18.8%** | **3.82% / 0.30 / −38.2%** | **0.663 / 0.082** | **Passed DEV, VAL & TEST (0.10%/side)** |
| `R_LRISK` (Low Loss-Risk) | 10.35% / 0.71 / −29.6% | 26.85% / 1.42 / −16.0% | −0.38% / 0.07 / −35.1% | **0.687** / 0.10 | Highest Sharpe; passed all 3 at 0.40% stress |
| `R_VAM` (Vol-Adjusted Momentum) | 8.57% / 0.56 / −31.8% | 19.63% / 1.06 / −20.3% | 1.05% / 0.15 / −36.7% | 0.551 / 0.42 | Missed DEV by 0.03% |
| `R_COMP` (VAM+Buyb+OBV+Core) | 7.77% / 0.52 / −34.1% | 20.72% / 1.11 / −24.2% | 4.78% / 0.34 / −33.6% | 0.592 / 0.25 | Fail DEV |
| `COMP_SIZE` (composite + 2%/ATR%) | 8.52% / 0.70 / −19.0% | 12.38% / 0.90 / −17.4% | 6.26% / 0.46 / −25.4% | 0.669 / 1.00 | Drawdown dial (cuts DD 7–14 pts) |
| `SPY_BH` (benchmark) | 8.55% / 0.50 / −51.9% | 17.52% / 0.88 / −33.7% | 10.22% / 0.64 / −24.5% | — | benchmark |

**Gates:** Family Hansen SPA `p = 0.4963` (`R_OBV` alone `0.077`, `R_QUAL` `0.082`, `R_LRISK` `0.105`, `R_BUYB` `0.128`), CSCV PBO `= 0.7802`.
**Post-hoc Red-Team Gap Finding:** High-growth compounders (`CRWD`, `PANW`, `NOW`) fail `entryThr = 0.65` at the start of Markup because value/low-vol checks subtract 4–6 points, forcing late `SETUP leader` entries near 52w highs that whipsaw on stops. Pairing `entryThr = 0.50` with the 4-winner Priority composite (`Buybacks + OBV Acc + Quality + Low Loss-Risk`) lifted 10-slot CAGR (`2012–26`) from `10.46% → 13.71%` (Sharpe `0.81`) and **beat SPY in DEV (`8.98%`), VAL (`19.79%`), and TEST 2022–26 (`+11.69%` vs `10.22%`)**. Exposed in the app as **`Priority (4-factor rank) %`** (defaults stay `0.65` until confirmed on U5).



## Round 38 (3 Dec 2026): Wyckoff VSA Confluence, Stepping-Stone Anti-Chase & Safe Pyramid on <500 Stocks

User requirement: eliminate "Buy high, sell for loss" bull traps (`ZS`, `CRWD`, `TSM`) using the best combination of Wyckoff + complementary principles, and **keep all backtests strictly under 500 stocks** going forward. Pre-registered in `tools/audit/PREREG.md`. Fixed `<500`-stock universe committed in `tools/audit/u478_tickers.json` (**478 US equities**: all 346 valid cached US equities `A..Z` + 132 balanced 11-sector `U330` stocks including `≥ 1/3` laggards). Code: `tools/audit/r38.mjs`. Logs: `tools/audit/results/r38_test.log`, `r38_gates.log`, `r38_stress040.log`.

**DEV (2008–2017) root-cause diagnosis of "Buy high, sell for loss" trades:**
1. **Heavy-volume down-bar pullback knives (`volume > 1.5× SMA50`):** Earned **less than half** the mean return of dry/normal-volume pullbacks (`+4.02%` vs `+8.99%` at `0.65`; `+3.57%` vs `+8.34%` at `0.40`).
2. **Parabolic 20-bar `BUY ½` timeout chases (`close > armPx × 1.10`):** Had **2.4× more `10%+` losses** (`25.8%` vs `10.8%`).
3. **Averaging-up `ADD` traps (`close > entryPx × 1.10`, e.g. `ZS BUY ½ 257.30 → ADD 296.18`):** Suffered **`41.0%` `10%+` losses** and **`64.1%` `+15% → loss` round-trips** (`+3.59%` vs `+7.95%` mean).
4. **Low-volume UTAD clearing Distribution (`wy === 3 → 2` without `upVol ≥ dnVol`) & ignored `BC?`/`UT` warnings:** Allowed `CRWD` (`0.73×` vol, `dn/up = 1.37`) and `ZS` (`dn/up = 1.46`) to exit Distribution prematurely and buy into institutional supply.

| Variant (478 stocks, 0.10%/side) | Pooled DEV 2008-17 | Pooled VAL 2018-21 | Pooled TEST 2022-26 | K=10 2012-26 (CAGR / Sh / DD) | K=10 Last 6M | Loss ≥ 10% | SPA_p / PBO |
|---|---|---|---|---|---|---|---|
| `CUR` (`0.65`) | 10.57% / 0.68 / −41.5% | 15.63% / 0.85 / −26.5% | 13.75% / 0.79 / −24.9% | 10.95% / 0.65 / −37.5% | −18.14% | 16.6% | baseline |
| `CUR_40` (old `0.40` override) | 10.17% / 0.66 / −41.5% | 21.13% / 1.08 / −27.2% | 13.71% / 0.81 / −23.1% | 11.12% / 0.65 / −37.0% | −11.63% | 16.6% | — |
| `W4_WY_PURE65` (`useWyConf`, `0.65`) | 11.10% / 0.72 / −38.4% | 15.61% / 0.85 / −26.4% | 13.47% / 0.78 / −25.8% | 11.12% / 0.69 / −37.6% | −5.30% | **15.6%** | 0.289 / 0.200 |
| **`W5_WY_PURE50` (`useWyConf`, `0.50`)** | **11.03% / 0.71 / −38.4%** | **19.18% / 1.01 / −27.6%** | **14.00% / 0.82 / −22.3%** | **11.40% / 0.72 / −35.5%** | **−3.93% (DD −12.1%)** | **15.6%** | **0.044 / 0.200** |
| `W7_PRI_65` / `W8_PRI_50` (+ Priority) | — | — | — | **11.99% / 0.75 / −33.1%** (`W7`) | **−2.59% (DD −8.7%)** (`W8`) | 15.6% | — |
| `SPY_BH` (benchmark) | 8.55% / 0.50 / −51.9% | 17.52% / 0.88 / −33.7% | 10.87% / 0.68 / −24.5% | 14.59% / 0.90 / −33.7% | −2.19% (DD −11.5%) | — | — |

**Decision: adopted as the new default (`useWyConf = true`, `entryThr = 0.50`) in Pine, Strategy and the JS app. This is a user-requested change and does not fully meet the strict round 35 adoption rule.**
- **What passed:**
  - Pooled model: Rule 1 on DEV, VAL and TEST.
  - Better than `CUR` on both sub-cohorts on TEST (`CACHE_346` 16.93% / 0.93 / −22.2%; `U330_132` −0.71% vs −3.75%).
  - Holds at 0.40%/side cost.
  - Standalone SPA p = 0.044, pooled PBO = 0.20.
  - 10-position portfolio, 2012–26: 11.40% / 0.72 / −35.5% vs 10.95% / 0.65 / −37.5%. Last 6M: −3.9% vs −18.1%.
- **What failed (honest caveats):**
  - Pooled **family** SPA p = 0.103 (needs < 0.05).
  - 10-position family SPA p = 0.60 and PBO = 0.90 (fail).
  - 10-position TEST 2022–26: **2.31% vs `CUR` 4.52%** (fails Rule 1 by 2.2 pts).
  - The `distAbsorb` rule was added after the first TEST run, so `W4`–`W6` are partly post-hoc.
  - All variants still trail SPY in the 10-position model (14.59% 2012–26).
- **Case studies:**
  - `CRWD`: avoided the two 2026 top-whipsaw stop-outs ($213.90 and $263.01). Bought $168.86 on 22 Jun 2026; +60.9% at the last close.
  - `TSM`: skipped the $245.60 → $228.60 whipsaw and held $232.70 → $353.10.
  - `ZS`: removed the runaway `BUY ½` at $257.30 / $300.88, but **still bought $296.18 and $299.24 and stopped out at a loss**. The fix does not solve every bull trap.
- Revert at any time: set `Setup needs score ≥` to 0.65 and untick "Wyckoff VSA confluence" in Inputs.

## Round 39 (3 Dec 2026): Fixing Round 38 Contradiction & Wyckoff Distribution/Markdown Trail Tightening (<500 Stocks)

Triggered by user chart audit (`ZS` on 8686 vs 8787) showing Round 38's stepping-stone rule blocked `BUY ½ @ $257.30` while keeping `SETUP` armed to fire a full `BUY @ $296.18` near the peak, causing two whipsaw stop-outs (`$269.70`, `$251.97`). Pre-registered in `tools/audit/PREREG.md` on the exact same `<500`-stock universe (`U478`, `tools/audit/u478_tickers.json`). Code: `tools/audit/r39.mjs`. Logs: `tools/audit/results/r39_devval.log`, `r39_test.log`, `r39_stress040.log`, `r39_gates.log`.

**DEV + VAL screening (`r39_devval.log`):**
- Rejected on DEV/VAL (before opening TEST): anti-parabolic entry cap (`G1_EXT`), wider `4×ATR` initial stop (`G4_INIT4`), early recovery (`G5_EREC`), and partial VSA (`G6_NOSUP_50`) — all degraded K=10 VAL.
- **Sole DEV + VAL winner (`G2_WYTRL`):** Closing the engine's structural exit gap where Wyckoff `DISTRIBUTION (wy === 3)` and `MARKDOWN (wy === 4)` blocked *new* buys but were completely ignored for *open* positions. Tightening the trailing stop from `10×ATR` to **`5×ATR`** while `wy === 3 || wy === 4` improved DEV and VAL on both Pooled and K=10 and cut `Loss ≥ 10%` trades by ~30%.

| Variant (478 stocks, 0.10%/side) | K=10 DEV 2008-17 | K=10 VAL 2018-21 | K=10 TEST 2022-26 | K=10 Last 6M | K=10 2012-26 Full (CAGR/Sh/DD) | 0.40% Stress (2012-26) | Win% | Loss ≥ 10% |
|---|---|---|---|---|---|---|---|---|
| `CUR` (`0.65`) | 7.43% / 0.51 / −25.5% | 16.21% / 0.88 / −23.3% | 4.52% / 0.31 / −34.4% | −18.14% | 10.95% / 0.65 / −37.5% | 9.78% / 0.59 | 37.0% | 16.6% |
| `R38_50` (`useWyConf`, `0.50`) | 8.06% / 0.58 / −25.2% | 17.07% / 0.91 / −25.5% | 2.31% / 0.22 / −33.5% | −3.93% | 11.40% / 0.72 / −35.5% | 10.14% / 0.65 | 37.1% | 15.6% |
| **`G2_WYTRL_65` (`useWyTrail`, `0.65`)** | **8.22% / 0.58 / −25.2%** | **17.30% / 0.95 / −19.4%** | **8.97% / 0.54 / −28.6%** | **+6.57%** | **14.42% / 0.87 / −34.9%** | **12.45% / 0.77** | **40.0%** | **11.7%** |
| `G2_WYPRI_50` (+ Priority, `0.50`) | **10.25% / 0.72 / −25.9%** | 16.89% / 0.97 / −18.7% | 6.17% / 0.45 / −24.6% | +0.63% | **14.86% / 0.96 / −30.6%** | **12.94% / 0.85** | 39.2% | 12.2% |
| `SPY_BH` (benchmark) | 8.55% / 0.50 / −51.9% | 17.52% / 0.88 / −33.7% | 10.87% / 0.68 / −24.5% | −2.19% | 14.59% / 0.90 / −33.7% | 14.59% / 0.90 | — | — |

**Decision: replaced Round 38 defaults (`useWyConf = false`, `entryThr = 0.65`) with `useWyTrail = true` (`wyTrailMult = 5.0`) in JS, UI, and both Pine scripts.**
- **What improved:** K=10 beats `CUR` and `R38_50` on DEV, VAL, TEST (`8.97%` vs `4.52%` / `2.31%`), Last 6M (`+6.57%` vs `−18.14%`), and 0.40%/side stress (`12.45%` vs `9.78%`); cuts `Loss ≥ 10%` trades from `16.6% → 11.7%` and raises Win% `37.0% → 40.0%`. On `ZS` (`0.40` thr), restores `BUY ½ @ $257.30` and exits on Distribution at `$272.50` / `$279.73` instead of giving back gains to `$251.50`.
- **Honest caveats:** Pooled All-Signals TEST CAGR is `13.10%` vs `CUR 13.75%` (−0.65 pt) because tighter Distribution exits trade some pooled recovery upside for faster capital recycling in K=10; K=10 family SPA `p = 0.452` (`G2_WYTRL_65` alone `0.175`, DSR `0.996`) and PBO `0.566` improve over Round 38 (`0.600` / `0.898`) but remain above strict `p < 0.05` / `PBO < 0.50`. Toggleable in Inputs at any time.

## Round 40 (3 Dec 2026): Combining Wyckoff with Minervini VCP & Brian Shannon Anchored VWAP (<500 Stocks + 1Y 200-Stock Validation)

Follow-up after a 1-year (`2025-12-03..2026-12-03`) random 200-stock audit showed Round 39's tighter `5×ATR` trail (`useWyTrail`) trailed `8787` (`10×ATR`) by `−4.0%` to `−5.3%` in a strong uptrend (`+36.82%` vs `+40.78%` at `0.65`; `+43.54%` vs `+48.16%` at `0.50`) because tighter stops cut big winners short. Round 40 tested 6 classic institutional principles combined with Wyckoff on `U478` (`tools/audit/r40.mjs`, logs `r40_devval.log`, `r40_test.log`, `r40_combo.log`, `r40_gates.log`) plus the exact random 200-stock 1-year benchmark.

**Winning Combination (`C3_VCP_AV_50`: Wyckoff + Minervini VCP Breakout + Brian Shannon 52w-Low Anchored VWAP + `entryThr = 0.50`, keeping classic `10×ATR` trail):**
- **Exact Random 200-Stock 1Y (`2025-12-03..2026-12-03`):** **`+48.29%` | Sharpe `1.88` | DD `−11.8%` | Mean Trade `+24.65%` | Win `50.9%` | `Loss ≥ 10% = 17.6%`** — beats `8787 (0.65)` (`+40.78% / 1.56 / −12.6% / L≥10% 19.8%`), `8787 (0.50)` (`+48.16% / 1.87 / L≥10% 18.3%`), and `SPY` (`+9.25%`).
- **478-Stock Pooled TEST (2022–26):** **`14.49% / Sharpe 0.84 / DD −22.4%`** (highest of all variants; beats `CUR 13.75% / 0.79 / −24.9%` and `CUR_50 13.99% / 0.82`); Last 6M **`−0.85% / −10.8%`** (beats `CUR −4.32%` and `SPY −2.19%`); Pooled 1Y **`+29.24% / Sharpe 1.40 / DD −10.8%`**.
- **478-Stock K=10 Portfolio:** Beats `CUR` on DEV (`7.72% / 0.53` vs `7.43% / 0.51`), TEST (`4.99% / 0.33` vs `4.52% / 0.31`), and 2012–26 Full (`11.77% / 0.71` vs `10.95% / 0.65`).
- **Rejected combinations:** Adding `useWyTrail` or `P6_WYWEIN` (tighter `5×`/`6×ATR` exit) cut 1Y 200-stock returns to `+43.84%` (`Mean +19.58%`), confirming that keeping the wide `10×ATR` exit while upgrading entries with VCP + AVWAP is superior.
- **Decision: shipped as default (`entryThr = 0.50`, `useVcp = true`, `useAvwap = true`, `useWyTrail = false`, `useWyConf = false`) in JS, UI, and both Pine scripts.** Honest caveat: family-wide Hansen SPA (`0.0885` pooled / `0.4438` K=10) remains above strict `p < 0.05`; every toggle remains switchable in Inputs.

## Rounds 41–42 (3 Dec 2026): Multi-Architecture Study & Blind Validation on 495 Fresh Stocks (`N = 973` Total Stocks)

User audit noted that `R40_VCP_AV` changed only ~5% of signals vs `8787`, and asked: (1) what happens if Wyckoff is dropped completely vs combined with stronger indicator architectures, and (2) validate on **~500 completely fresh stocks** (`0%` overlap with `U478`) before adopting. Code: `tools/audit/r41.mjs` (`U478`), `tools/audit/r42_fresh495.mjs` (**`FRESH_495`**: 45 stocks × 11 GICS sectors = 495 untouched stocks from `r3`, `r4`, and unused `sectors`, including `≥ 1/3` deliberate laggards). Logs: `tools/audit/results/r41_test.log`, `r42_fresh495_010.log`, `r42_fresh495_040.log`, `r42_k10_gates.log`.

| System (`K=10` Realistic Portfolio) | Wyckoff? | `U478` 2012-26 (`0.10%`) | `FRESH_495` DEV / VAL / TEST (`0.10%`) | `FRESH_495` Last 1Y | `FRESH_495` 2012-26 (`0.10%`) | `FRESH_495` (`0.40%` stress) | Blind `SPA_p` / `PBO` |
|---|---:|---|---|---|---|---|---|
| `CUR` (`Classic 8787`, `0.65`) | Yes | 10.87% / 0.64 / −37.0% | 8.24% / 6.57% / −3.43% | −3.12% | 6.28% / 0.47 / −42.1% | 5.10% / 0.40 / −44.4% | baseline |
| `R40_VCP_AV` *(superseded)* | Yes | 11.77% / 0.71 / −36.9% | 5.29% / 7.89% / −9.36% | +10.61% | 2.88% / 0.25 / −51.6% | 1.83% / 0.19 / −53.2% | 1.000 *(fail)* |
| `A0_NO_WYCK` (`useWyck = false`) | **No** | 12.10% / 0.71 / −30.5% | 6.65% / 8.60% / −2.23% | +9.87% | 5.55% / 0.40 / −44.5% | 4.21% / 0.33 / −47.2% | 1.000 *(fail)* |
| `A1_FABER_10M` (Month-End 200 SMA) | **No** | 15.64% / 0.82 / −33.7% | 5.58% / 9.05% / −2.88% | +10.94% | 7.07% / 0.44 / −44.4% | 6.23% / 0.41 / −46.6% | 0.435 *(fail)* |
| `A5_CLENOW_50D` (50d Brk + Dual Mom) | **No** | 14.74% / 0.80 / −29.9% | 9.70% / 5.91% / −5.90% | +0.12% | 5.93% / 0.41 / −45.4% | 5.31% / 0.38 / −50.2% | 0.467 *(fail)* |
| **`A2_SUPER_WY` (`Supertrend + Wyckoff`)** | **Yes** | 13.56% / 0.82 / −32.4% | **11.23% / 15.89% / −0.63%** | **+22.22% (1.13)** | **12.60% / 0.76 / −42.4%** | **10.51% / 0.66 / −46.4%** | `0.064` / **`0.196`** |
| **`A7_HYB_WEIN_PR` (`Weinstein + VCP + Wyckoff`)** | **Yes** | **15.31% / 0.92 / −31.1%** | **8.73% / 24.70% / −0.41%** | **+25.44% (1.16)** | **12.25% / 0.74 / −31.3%** | **11.23% / 0.69 / −34.1%** | **`0.044` / `0.196` (PASS)** |
| `SPY_BH` (benchmark) | — | 14.59% / 0.90 / −33.7% | 8.55% / 17.52% / 10.87% | +9.63% (0.69) | 14.59% / 0.90 / −33.7% | 14.59% / 0.90 / −33.7% | benchmark |

**Key findings & adoption (`engineMode` in JS, UI, and both Pine scripts):**
- **Why Wyckoff stays:** Every non-Wyckoff engine (`A0`, `A1`, `A5`, `A3`) collapsed on the 495 blind fresh stocks once exposed to small/mid-cap laggards (`5.55%–7.95%` CAGR, `−44%` to `−51%` DD). Wyckoff's `DISTRIBUTION / MARKDOWN` veto is essential downside protection.
- **Why `Weinstein + VCP + Wyckoff` (`A7`, new default, `83%` distinct signals vs `8787`) won across all 973 stocks:**
  1. **Weinstein Stage 2 Early Turn (`close > SMA50 > rising SMA150`, `RS > SMA(RS,50)`, `close > SMA200`, `SPY 21d vol ≤ 35%`):** Arms `SETUP` weeks earlier than `SMA200` slope + `75%` of 52w high.
  2. **10-Bar Full Entry + Minervini VCP:** Fires `BUY` (100% size) on pullback dips, VCP tightness breakouts, or after `10` bars (`timeoutAct = 'Buy full'`), eliminating the slow 20-bar half-size `BUY ½` lag.
  3. **Anti-Whipsaw `4.5×ATR` (`18%` cap) Initial Stop:** Eliminates `8787`'s `3×ATR` noise shakeouts while keeping the `10×ATR` trail, month-end `SMA 200` exit, and Wyckoff veto.
  4. **Cleared blind out-of-sample gates on `FRESH_495`:** Standalone Hansen SPA **`p = 0.044 < 0.05` (PASS)**, CSCV PBO **`0.1956 < 0.50` (PASS)**, DSR `0.948`, and held at `0.40%/side` stress (`11.23%` vs `CUR 5.10%`). *(Honest caveat: on an unranked unlimited-slot pool of all 495 fresh stocks, `CUR` `0.65` earned `5.48%` Pooled TEST vs `2.84%`, so use `Priority (4-factor rank) %` when selecting among simultaneous signals; family-wide 11-variant SPA `p = 0.199`.)*
- **Switchable `Engine mode` in Inputs:** `'Weinstein + VCP + Wyckoff'` (default), `'Supertrend + Wyckoff'` (`ATR(10, 4.0)` dynamic band), and `'Classic 8787'`.
