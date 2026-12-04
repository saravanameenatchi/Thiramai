# Long-Term Investor Dashboard v2 (LTI v2)

A rule-based system for long-term US stock investing, built as a TradingView Pine v6 indicator (Daily chart). It tells you when a stock is worth buying, when to wait, and when to sell. Every rule was tested on real price history of about 1,100 stocks before it became a default.

The signals are judged on the **daily close**. The intended routine: an alert fires after the close, and you act at the **next open**. Round 26 tested this; it gives the same results as filling at the close.

> Not financial advice. The backtests below use survivor-only stock lists, so real results will be lower. See [Limits](#7-limits-read-before-using-real-money).

---

## 1. Repository map

| Path | What it is |
|---|---|
| `pine/long_term_investor_v2.pine` | **The indicator (source of truth).** Paste it into TradingView's Pine editor |
| `pine/long_term_investor_v2_strategy.pine` | Generated strategy version for TradingView's Strategy Tester (`python3 tools/make_strategy.py`; never edit by hand) |
| `pine/lti_rsi_pane.pine` | Separate RSI pane |
| `app/` | Local TradingView-style web app running a JavaScript port of the indicator (`app/lib/engine/lti.js`) on free Yahoo + SEC EDGAR data, with watchlist scanner and optional Claude AI research tab; see `app/README.md` |
| `docs/HOW_TO_USE.md` | Plain-language guide: what each signal means and what to do |
| `docs/SIGNAL_DERIVATION.md` | Exact formulas, multi-source data verification rules (Yahoo + Stooq, SEC + Yahoo), and real-time Priority % derivation |
| `docs/RESEARCH.md` | Every rule, its sources, and all 37 backtest rounds with full tables |
| `docs/AUDIT_2026-12.md` | Independent audit (round 28): fresh engine, 1,286 new stocks (U5), realistic 10-position portfolio results |
| `docs/SP500_SIGNAL_RESEARCH.md`, `tools/sp500/` | Rounds 31–33: which buy / sell signals survive on point-in-time S&P 500 members 2006–2026 (fundamentals, insiders, 13F, Wyckoff, cycle zones) and the research score (research only: removed from the app in Dec 2026) |
| `tools/backtest/` | Original Python replica of the rules, test scripts (rounds 1–27) and the **cached sample data** |
| `tools/audit/` | Independent audit engine (`eng.py`, `port.py`), causal Wyckoff range detector (`wy_fsm.py`), SPA / PBO data-snooping gates (`r35.py`), and rounds 28–30, 35–36 |
| `docs/scans/`, `reports/`, `research_notes/` | One-off stock scans and research write-ups (including `reports/Wyckoff indicator confluence evidence.md`) |
| `.claude/skills/` | Project context (`lti-indicator`), the audit method (`wyckoff-institutional-quant`) and the signal evidence base (`stock-signal-research`) |

---

## 2. How the application & framework work

The system exists in two parity-checked implementations that produce identical BUY / SELL signals:
1. **TradingView Indicator (`pine/long_term_investor_v2.pine`)** — Pine v6 daily overlay using TradingView's `request.financial` for annual fundamentals and `request.security` for SPY / VIX context.
2. **Local Web App (`app/`)** — Zero-framework Node.js (20+) HTTP server (`127.0.0.1:8686`) serving TradingView's open-source Lightweight Charts. Data pipeline (`app/lib/analyze.js`):
   - **Prices & splits:** Yahoo Finance public chart API (`app/lib/data/yahoo.js`, 15-min disk cache, offline fallback via `LTI_LOCAL_DIR`).
   - **Fundamentals:** SEC EDGAR XBRL `companyfacts` (`app/lib/data/sec.js`, 3-day cache) with Yahoo annual statement fallback (`app/lib/engine/fundamentals.js`, point-in-time from filing date + 1 day, split-rebased, strict missing-data rule where missing items stay `n/a`).
   - **Engine:** Bar-by-bar JavaScript port of the Pine state machine (`app/lib/engine/lti.js`, `app/lib/engine/ta.js`), parity-verified against the Python audit engine (673 / 673 signals identical).
   - **UI & Extras:** Interactive chart + Analysis dashboard + multi-group Watchlist scanner + optional on-demand Claude AI news/catalyst check (`app/lib/ai.js`, not backtested).

```bash
cd app && npm install && npm start   # opens at http://127.0.0.1:8686
```

### Signal state machine

```
WATCH ──(trend + market + quality + Wyckoff OK)──▶ SETUP (armed)
   ▲                                                 │
   │                       pullback on a weak close ─┼─▶ BUY (full)
   │                       no pullback in 20 bars ───┴─▶ BUY ½ ──(next pullback)──▶ ADD (to full)
   │                                                                  │
   └──────────── SELL: stop / SMA 200 trend exit / quality collapse ◀─┘
```

| Step | Rule (current defaults) |
|---|---|
| **Trend template** | Close > SMA 200, SMA 50 > SMA 200, SMA 200 rising over 20 bars, close within 25% of the 52-week high |
| **Market regime** | SPY above its 200-day average (OFF after 3 closes > 2% below), or ON early after an O'Neil follow-through day on SPY (round 12) |
| **Quality gate** | 16-point score ≥ **50%** (Round 38 default; business quality from annual fundamentals + price checks), **or** momentum leader (12-1 month momentum beats SPY, within 10% of the 52-week high, core quality ≥ 50%), **or** low data (price rules decide) |
| **Wyckoff + VSA Confluence** | No buys in Distribution or Markdown; Distribution exits to Markup only when 20-bar up-vol ≥ down-vol; weak-close Buying Climaxes (`BC?`) and Upthrusts (`UT`) trigger a 15-bar entry cooldown unless cleared (`useWyConf`, Round 38) |
| **BUY** | While armed: RSI(2) ≤ 10, RSI(4) < 25 or lowest close of 7 bars, weak close (IBS ≤ 0.25), no gap > 5%, **and** VSA no-supply check (`volume ≤ 1.5× avg` on down days so heavy-volume liquidation bars are skipped until supply dries up) |
| **BUY ½ / ADD** | Stepping-stone `BUY ½` after 20 bars **only** if price consolidated tightly (`≤ armPx + 8%` and `≤ SMA50 + 12%`, else re-anchors without chasing tops). Safe `ADD` tops up to full on a dip above SMA 50 **only** within `+10%` of `entryPx` (`≤ SMA50 + 12%`) |
| **SELL** | Close below the stop (entry − 3×ATR, at most 15% below; then a trailing stop at the highest close − 10×ATR, every day), **or** close > 2% below the SMA 200 / 2 closes below it (**checked at the month-end close only**), **or** core quality < 40% for 5 closes |
| **RISK OFF / ON** | Warning marker only: SPY 21-day volatility above 35% while holding. Mixed evidence (audit, Dec 2026): going to cash helped in 2008-09, but cost 0.2-2.1 pts a year in a 10-position portfolio since 2012 |
| **Index mode** | ETFs and index charts use only the Faber 10-month rule (month-end close above / below the 10-month average) |

**Live trading day:** markers on today's unfinished candle are faded and say "⏳ not final until the close". All alerts fire only on a closed daily bar. Use one alert per stock with "Any alert() function call".

---

## 3. Research method

Every rule change goes through the same process (details in `docs/RESEARCH.md`):

1. **Python replica.** `tools/backtest/sysim.py`, `r10.py` and `r12.py` replay the Pine state machine bar by bar. They have been parity-checked against the Pine engine (e.g. the Wyckoff phase matched on every bar of U40).
2. **Point-in-time fundamentals.** The quality score is rebuilt from SEC 10-K XBRL data. Each value counts only from the day after its filing date, rebased for splits (`qscore.py`).
3. **Pre-registration.** The variants and the pass rule are written into the script header and committed **before** the run. Any change made after seeing results is labelled as an amendment and cannot decide adoption.
4. **Four stock universes, never just one.** A sample that only works on hand-picked winners is rejected.
5. **Portfolio model.** All signals of a universe run at once. Held names get equal weight (minimum 10 slots), with 0.07% cost per trade, from 2012-01-01 to 27 Nov 2026 (rounds 7+; some checks start in 2008).
6. **Adoption rule (rounds 10-27).** On **all four** universes: Sharpe ≥ baseline, CAGR ≥ baseline − 0.5 pt, max drawdown no more than 3 pts worse. On the fresh U4, one half (2012-18 / 2019-26) must be ≥ baseline and the other no more than 0.5 pt below.
7. **Data-snooping gates (round 35+).** A candidate that passes rule 6 must also pass Hansen's SPA test against the baseline over the whole family of variants tried (p < 0.05) and have a probability of backtest overfitting below 0.5 (CSCV, 16 blocks); it is also checked at 0.40% cost a side and against a random-entry benchmark with the same exits (`tools/audit/r35.py`, functions `gates` and `part_b`).
8. **Honest reporting.** When nothing passes, the defaults stay, and that is the most common result.

---

## 4. Sample data (in this repo)

All data is cached in **`tools/backtest/cache/`**. It is private: Yahoo's terms do not allow republishing prices.

| File | Contents |
|---|---|
| `cache/prices_U40.tgz` | 40 large caps + `SPY.json` (Yahoo daily OHLCV, dividend-adjusted on load) |
| `cache/prices_U330.tgz` | 330 stocks, 11 sectors (`sectors/<SECTOR>/*.json`) |
| `cache/prices_U3.tgz` | 444 fresh stocks, 11 sectors (`r3/<SECTOR>/*.json`) |
| `cache/prices_U4.tgz` | 310 fresh stocks, 11 sectors (`r4/<SECTOR>/*.json`), first used in round 10 |
| `cache/sec_fundamentals.tgz` | SEC 10-K XBRL companyfacts for all test stocks (public domain) |
| `cache/splits.tgz` | Split histories (used to rebase SEC per-share data) |
| **`stocks.csv`** | **Catalog of every stock:** ticker, universe, sector, file, first / last date, bars, SEC coverage, splits |
| `tickers/*.txt` | The exact stock lists per round and sector (`round1_40.txt`, `round2_*`, `round3_*`, `round4_*`) |

| Universe | Stocks | Sectors | Period | Median bars (min) | With SEC 10-K |
|---|---|---|---|---|---|
| **U40** | 40 | large caps | 2006-11 to 2026-11 | 5,031 (2,867) | 38 |
| **U330** | 330 | 11 | 2006-11 to 2026-11 | 5,031 (3,497) | 330 |
| **U3** | 444 | 11 | 2006-11 to 2026-11 | 5,031 (1,219) | 440 |
| **U4** | 310 | 11 | 2006-11 to 2026-11 | 5,031 (2,115) | 288 |
| **Total** | **1,124** | | | **5.24 million daily bars** | 1,096 |

**Reproduce any round:**

```bash
bash tools/backtest/fetch_all.sh /tmp/bt
```

```bash
cd /tmp/bt && python3 r26_exec.py U40 U330 U3 U4
```

`fetch_all.sh` unpacks everything in seconds; with `REFRESH=1` it downloads fresh prices instead (~25 min). Each round's script prints its own pass / fail lines. The first run builds `r10_<U>.pkl` caches, which takes a few minutes per universe.

---

## 5. Where the system stands (current rules, 2012-2026)

> **Independent audit, 1 Dec 2026 (`docs/AUDIT_2026-12.md`).** A second engine written from the Pine source reproduced
> the table below. It also showed what the table hides: with **10 positions** instead of every signal, the broad sets
> earn 7-10% a year with 35-44% drawdowns; buying and holding the same stocks earned 2-3 pts more than the system;
> and on 1,286 fresh stocks the system trailed SPY. Ten swing rules and eight "sell earlier / buy earlier" ideas were
> tested and none was adopted. Verdict: paper trading only.

Round 26 tested the current rules with next-open fills, 0.07% cost, and the portfolio model above:

| Universe | CAGR | Max drawdown | Sharpe | CAGR 2019-26 |
|---|---|---|---|---|
| U40 (large caps) | 20.2% | −20.7% | 1.19 | 21.2% |
| U330 | 10.1% | −27.4% | 0.69 | 8.8% |
| U3 | 12.1% | −29.4% | 0.82 | 10.5% |
| U4 | 16.0% | −33.0% | 0.96 | 14.5% |
| **SPY buy & hold** | **14.4%** | **−33.7%** | **0.89** | **16.0%** |

- **Robust to execution:** next-open fills change CAGR by +0.1 to +0.8 pt. At 0.40% cost per trade the loss is 0.8-1.7 pts a year.
- **Not proven to beat SPY on broad lists.** U330 and U3 earn less than SPY, and all three broad sets trail SPY in 2019-26. The clear advantage is the **smaller drawdown**. On hand-picked large caps (U40) it beats SPY on both return and risk.
- Win rate is 35-41%, profit factor 2-5: a few big winners pay for many small losses.

---

## 6. Research log: all 37 rounds

| Round | Question | Outcome |
|---|---|---|
| 1-2 | Exit / trailing-stop tuning (40, then 330 stocks) | **10×ATR trail adopted**; 5% / 5-day exit and breakout entry reverted |
| 3 | 444 fresh stocks, pre-registered changes | No change passed. Beats buy & hold on laggards (69%), rarely on winners |
| 4 | Earlier exits after NVDA | **2% / 2-close trend exit adopted** |
| 5 | Earlier bottom triggers after a Selling Climax | None passed: 4-12% cheaper entries, no better 12-month result; the panic low was broken within a year 86% of the time |
| 7 | Quality gate, first test (SEC data) | ≈ neutral on return, smaller drawdown on 2 of 3 sets |
| 8 | Low-data rule; 50% vs 65% threshold | **Low-data rule adopted**; 65% kept |
| 9 | Faster 6-1 month momentum | Rejected (−1 to −1.7 pts/yr, buys bear-market bounces) |
| 10 | Strict code review + 11 timing variants, fresh U4 | None passed; code fixes only (ADD cap, confirmed alerts, replica split fix) |
| 11 | Faster re-entry after a SELL | None passed; re-entry 2-6% above the SELL doubles whipsaws |
| 12 | Research-backed re-entry fixes | **Adopted: month-end trend exit + follow-through-day regime** (+1.0 to +2.4 pts/yr on all 4 sets, stable to nearby settings) |
| 13 | Breadth thrust / breadth filter | Neither passed |
| 14 | ETFs (34 ETFs, 2008-26) | **Index mode (Faber 10-month) adopted** for ETFs: halves max drawdown vs buy & hold |
| 15 | SMH regime for semiconductors | +0.1 pt only; no change |
| 16 | Stock selection to beat SPY (1,084 stocks) | Nothing passed. Momentum top-30 18.4% but −47% drawdown |
| 17 | Pyramiding and trims | Nothing passed (helps U40 winners only) |
| 18 | Zweig Breadth Thrust | No change |
| 19-20 | Stress filters, buy-back legs | **VOL35F passed** (drawdown −4 to −9 pts, 2008: −16 to −19 pts) → RISK OFF / ON markers |
| 21 | Index-mode variants | None passed |
| 22 | Weinstein / Turtle / Minervini / 52-week high | None passed as pre-registered; Weinstein + VOL35F a post-hoc candidate only |
| 23 | Early-warning exits for Index mode | None passed |
| 24 | Wyckoff red-team (expert + code audit, 12 variants) | None passed; the veto is worth less than ±0.4 pt/yr. One-bar bug fix adopted |
| 25 | Leader gate vs pullback BUY (CAKE) | `leaderStay` setting added (default unchanged) |
| 26 | Execution audit: next-open fills, higher costs | **Robust.** Live-bar fixes shipped (faded provisional markers, confirmed-bar alerts, RISK OFF in Pine). Replica parity bug fixed |
| 27 | Bottom / early-rally entries (ZS): EARLY ⅓ as a position, turnaround quality route | None passed. Bottom buys are decent trades (61-64% up after 12 months) but cost 2-4 pts/yr in the portfolio, or up to 12 pts more drawdown |
| 28 | Independent audit (own engine, fresh 1,286 stocks) | Implementation confirmed; not proven to beat SPY with 10 positions. See `docs/AUDIT_2026-12.md` |
| 29 | "Buy high, sell low" trades: 7 entry filters, 3 exits, 2 Wyckoff entries, volatility sizing | None raised return. Volatility sizing cuts the worst fall 1-10 pts (fresh stocks 16 pts) for 1.2-3.9 pts a year less → shown as an information-only **suggested size** |
| 30 | Cup with handle (ZS, BDX, RCL, GILD charts): O'Neil-rule detector, breakout vs fakeout event study, 4 entry variants | **Not adopted, no marker.** A cup-with-handle breakout did no better than a plain new-high breakout on any set; about half fall back below the breakout price within 10 days. As an extra BUY it lowered 10-position return on DEV (-1.5 to -2.3 pts) |
| 31 | S&P 500 members 2006-2026: 50 signals (fundamentals, insiders, 13F, Wyckoff, indicators), cycle zones, composite score. See `docs/SP500_SIGNAL_RESEARCH.md` | Only buybacks held in all periods; insider buys, 13F and the zones did not predict return (zones predict **risk**). R2 (buy only top-half research score) was adopted in the app, then **removed on 3 Dec 2026 at the user's request** |
| 32 | Live S&P 500 research score extended to any US stock (`score_any.py`), tested on 1,474 non-members | Failed out-of-sample in 2022–26 on price-only rules (0.1% vs 5.9% CAGR); removed from app along with R2 |
| 33 | Strict missing-data rule for fundamentals (`app/lib/engine/fundamentals.js`): SEC + accounting identities + Yahoo fallback, never assume 0 | **Adopted** as a data-correctness fix (missing debt/capex/Piotroski inputs stay `n/a`; SPY missing → regime UNKNOWN) |
| 35 | Wyckoff confluence paper work orders: causal Wyckoff range detector (`tools/audit/wy_fsm.py`), spring / LPS / UTAD event studies in R, phase vs trend state, 16 variants (springs, RSI(14) 40-45, EMA trend, sell half at trend exit, Komar trims and EMA exits, BC/UTAD + divergence exit, volatility sizing, earnings blackout), SPA / PBO gates, Pine look-ahead audit | **Nothing adopted.** Springs: no edge over random range bars (TEST −0.04 R alone). Wyckoff phase adds nothing to trend state for return, only for 20%-loss risk. Closest: sell 10-20% after a +10% day without earnings (passes DEV / VAL / TEST, fails SPA p 0.81 and PBO 0.57). Pine: no look-ahead; engines match 673 / 673 |
| 36 | Komar's three selling rules (sell 10-20% after +10% day, EMA 8 rule, EMA 21 rule) on a momentum-stock sleeve and on the fresh 1,287-stock U5 set | **Nothing added.** The rules cut drawdown in 2008 / 2020 but not return; EMA 21 halves the average winner and was worse in 2022-26 on both sets; rule 1 trim costs 1-2 pts a year in 2018-21 on fresh stocks |
| 37 | Realistic 10-position portfolio selection (1,124 stocks, SEC 10-K + production JS engine): 10 orthogonal tie-breakers, sector caps, volatility sizing, and market breadth + Red-Team audit | **No default BUY/SELL rule changed** (family SPA p 0.50). **Buybacks (`R_BUYB`), OBV Accumulation (`R_OBV`, TEST +6.80%), and Quality (`R_QUAL`)** passed DEV, VAL & TEST (`R_LRISK` highest Sharpe 0.687). Post-hoc Red-Team finding: pairing **`entryThr = 0.50`** + 4-winner **`Priority %`** earned **13.71% CAGR** (2012–26) and **beat SPY in DEV, VAL, and TEST 2022–26 (+11.69% vs 10.22%)** |
| 38 | **<500-stock universe (`U478`, 478 US equities)** — fixing "Buy high, sell for loss" (`ZS`, `CRWD`, `TSM`) with **Wyckoff VSA Confluence** (`vsaNoSupply`, `BC?/UT` cooldown, stepping-stone `BUY ½`, safe `ADD` ≤ +10% cost cap, `upVol >= dnVol` Distribution absorption) + `entryThr = 0.50` (`tools/audit/r38.mjs`) | **Adopted (`W5_WY_PURE50`: `useWyConf = true`, `entryThr = 0.50`).** Passed DEV (`11.03% / 0.71 / −38.4%`), VAL (`19.18% / 1.01 / −27.6%`), and TEST (`14.00% / 0.82 / −22.3%` vs SPY `10.87%`), beat `CUR` and `0.40` on both cohorts and at `0.40%`/side stress, cut `10%+` losses by `1.0 pt`, standalone SPA p = 0.044, pooled PBO = 0.20. **Caveats:** family SPA p = 0.10. In the 10-position model, TEST 2022–26 is worse (2.3% vs 4.5%) and PBO is 0.90. Adopted at the user's request, revertible in Inputs. All future backtests are capped below 500 stocks (`tools/audit/u478_tickers.json`) |

**Recurring lessons:**
- What helped was **fewer false sells** and a **faster "market is healthy" switch**.
- Faster stock-level re-entry and earlier bottom buys did not help: second legs down are common.
- Simple rules held up; added complexity rarely did.

**Case studies:** NVDA (earlier exits), RH (EARLY BUY starters), UNH (stop + trend sell), CAKE (leader gate), TSM (re-entry cost), ZS (missed recovery after a correct SELL: −53% avoided, rebound missed). See `docs/RESEARCH.md` and the skill file.

---

## 7. Limits & known flaws (read before using real money)

- **Survivorship bias.** All four universes (plus U5) are today's listed stocks. Bankrupt and delisted names are missing, so CAGR is overstated. This hurts a long-only stock system most.
- **Portfolio-selection gap (10 positions vs. hold-every-signal).** The app evaluates one ticker at a time and has no cross-sectional ranking or slot allocation when multiple BUYs fire at once. Because 94% of total profit comes from the top 5% of trades (34% win rate, median trade −4.9%), a realistic 10-position portfolio trails SPY on broad universes (7–10% CAGR, −35% to −44% max drawdown).
- **Proxy Wyckoff implementation.** The live Pine/JS Wyckoff module is a moving-average + 40-bar Donchian breakout state machine rather than a canonical range/cause/test detector. Round 24 showed the veto changes CAGR by less than ±0.4 pt/yr, and round 35 showed even a causal range-based Wyckoff detector (`tools/audit/wy_fsm.py`) has no standalone spring edge — its real value is as a **downside risk warning** in Distribution/Markdown.
- **Annual-only fundamental staleness & minor parity quirks.** Both Pine and the app score annual 10-K filings only (up to 12–14 months stale before `SELL SCORE` triggers). In `app/lib/engine/fundamentals.js`, Piotroski's prior-year ROA (`roaP`) uses `P.ta` instead of `PP.ta` to match the Python replica, and Yahoo annual fallback values may reflect restatements.
- **Reused data.** U40, U330 and U3 have been used in many rounds, and U4 since round 10. The strict all-four-universes rule limits overfitting but does not remove it. Since round 35 a time split (DEV 2008-17 / VAL 2018-21 / TEST 2022-26) and SPA / PBO gates are used.
- **Fundamentals in TradingView.** The backtests use SEC filing dates. TradingView's `request.financial` history may include restated values, and it has not been verified when each annual value first appears on the chart. Live signals are not affected.
- **Large drawdowns per position.** The 10×ATR trail plus the month-end trend check can let a holding fall 25-30% before a SELL.
- **AI Research tab mismatch.** `app/lib/ai.js` prompts the LLM as a "swing trader" checking 2–3 weeks of news, whereas the audited LTI system is a multi-month position system (median hold 62 trading days; swing mode failed out-of-sample).
- **The replica is not TradingView.** Parity was checked, but run `pine/long_term_investor_v2_strategy.pine` in TradingView's Strategy Tester on your own watch-list before trusting it.

**Suggested use:**
- Paper-trade next to an SPY position for 6-12 months.
- Use stocks you did not pick because they already went up.
- During RISK OFF, start no new positions. Selling what you hold is optional (mixed evidence).
- Read `docs/AUDIT_2026-12.md` first.
- Size each position so that a 30% fall in one stock is acceptable.
- For a smaller worst fall (at the cost of 1-4 pts a year), use the **suggested size** shown on BUY / BUY ½ / ADD (normal × 2% ÷ ATR%). Skip names marked ⚠ thin/cheap. Keep the stops as they are. See `docs/HOW_TO_USE.md`.
